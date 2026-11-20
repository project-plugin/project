"""bundle 검사 테스트 (F-PL-03 9.2). 실행: python -m unittest discover -s harness/tests -v

폴더·파일·글은 모두 합성 값이다. project 저장소와 과제 설정 위치는 임시 폴더 트리로 바꿔 끼운다(`_config`를 patch).
"""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))

import _config  # noqa: E402
import bundle  # noqa: E402

SECTION_DOC = "# 제목\n\n## 절차\n본문\n### 하위\n하위 본문\n## 다음\n다음 본문\n"
SECTION_ONLY = "## 절차\n본문\n### 하위\n하위 본문\n"


class BundleTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        self.workspace = self.root / "ws"
        self.repo = self.workspace / "project"
        for folder in ("rules", "council", "milestone"):
            (self.repo / folder).mkdir(parents=True)
        (self.workspace / "docs").mkdir()
        (self.workspace / "docs" / "project.toml").write_text("", encoding="utf-8")
        self.src = self.root / "src"  # 저장소 밖 자료 위치
        self.src.mkdir()
        self.outside = self.root / "outside"  # workspace 밖, 묶음을 만드는 곳
        self.outside.mkdir()
        for name, value in (("repo_root", lambda: self.repo), ("config_path", lambda: self.workspace / "docs" / "project.toml")):
            patcher = mock.patch.object(_config, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="")
        return path

    def run_bundle(self, *args: str) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = bundle.main(list(args))
        return code, out.getvalue()

    def test_f_pl_03_ac37_bundle_ok(self) -> None:
        whole = self.write(self.repo / "rules" / "a.md", "규칙 하나\n둘째 줄\n")
        section = self.write(self.repo / "council" / "b.md", SECTION_DOC)
        material = self.write(self.src / "AGENTS.md", "자료 본문 한글 abc\r\n")
        out = self.outside / "bundle"
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(whole), "--rule", f"{section}#절차",
                                       "--file", str(material))
        self.assertEqual(code, 0, stdout)
        self.assertTrue((out / "AGENTS.md.copy").is_file())
        self.assertFalse((out / "AGENTS.md").exists())
        self.assertEqual((out / "a.md").read_text(encoding="utf-8"), "규칙 하나\n둘째 줄\n")
        self.assertEqual((out / "b.md").read_text(encoding="utf-8", newline=""), SECTION_ONLY)
        rows = (out / "copies.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(rows), 4, rows)
        for row in rows[:3]:
            name, origin, chars, kind = row.split("\t")
            copy = (out / name).read_bytes().decode("utf-8")
            self.assertEqual(int(chars), len(copy), row)  # `wc -m`과 같은 UTF-8 글자 수
            self.assertIn(kind, ("규칙 사본", "자료"))
        self.assertEqual([r.split("\t")[3] for r in rows[:3]], ["규칙 사본", "규칙 사본", "자료"])
        self.assertEqual(rows[3], f"규칙 사본 합 {len(SECTION_ONLY) + len('규칙 하나' + chr(10) + '둘째 줄' + chr(10))}자")
        self.assertEqual(stdout.splitlines()[-1], bundle.LIMIT)
        self.assertNotIn(str(out), stdout)  # stdout에는 실행마다 달라지는 경로를 넣지 않는다

    def test_f_pl_03_ac38_empty_and_limit(self) -> None:
        # M4 경우: 제목 수준을 틀려 자른 절이 제목뿐(빈 사본)
        wrong = self.write(self.repo / "rules" / "wrong.md", "## 절차\n## 다음\n내용\n")
        out = self.outside / "empty"
        code, stdout = self.run_bundle("--out", str(out), "--rule", f"{wrong}#절차")
        self.assertEqual(code, 1, stdout)
        self.assertIn("빈 규칙 사본", stdout)
        self.assertFalse(out.exists())
        zero = self.write(self.repo / "rules" / "zero.md", "")
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(zero))
        self.assertEqual(code, 1, stdout)
        self.assertFalse(out.exists())
        blank = self.write(self.repo / "rules" / "blank.md", " \n\t\n")  # 공백뿐인 통째 파일
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(blank))
        self.assertEqual(code, 1, stdout)
        self.assertFalse(out.exists())
        # 상한: 12,000자는 통과, 12,001자는 실패, 승인 문구가 있으면 통과하고 기록
        exact = self.write(self.repo / "rules" / "exact.md", "가" * 12000)
        self.assertEqual(self.run_bundle("--out", str(self.outside / "exact"), "--rule", str(exact))[0], 0)
        big = self.write(self.repo / "rules" / "big.md", "가" * 12001)
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(big))
        self.assertEqual(code, 1, stdout)
        self.assertIn("12001", stdout)
        self.assertFalse(out.exists())
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(big), "--limit-approved", "예외")
        self.assertEqual(code, 0, stdout)
        rows = (out / "copies.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[-2:], ["규칙 사본 합 12001자", '상한 예외: "예외"'])
        # 자료는 상한에 세지 않는다
        material = self.write(self.src / "m.md", "가" * 13000)
        self.assertEqual(self.run_bundle("--out", str(self.outside / "mat"), "--file", str(material))[0], 0)

    def test_f_pl_03_ac39_upward_and_location(self) -> None:
        rule = self.write(self.repo / "rules" / "a.md", "규칙\n")
        parent = self.outside / "has-claude"
        self.write(parent / "CLAUDE.md", "합성 지시 파일\n")
        out = parent / "inner" / "bundle"
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(rule))
        self.assertEqual(code, 1, stdout)
        self.assertIn(str(parent / "CLAUDE.md"), stdout)
        self.assertFalse(out.exists())
        # 위쪽의 지시 디렉터리도 본다
        (self.outside / "dir-claude" / ".claude").mkdir(parents=True)
        code, stdout = self.run_bundle("--out", str(self.outside / "dir-claude" / "b"), "--rule", str(rule))
        self.assertEqual(code, 1, stdout)
        self.assertIn(".claude", stdout)
        # 저장소 안·workspace 안은 exit 2
        for inside in (self.repo / "bundle-out", self.workspace / "bundle-out"):
            with self.subTest(out=str(inside)):
                code, stdout = self.run_bundle("--out", str(inside), "--rule", str(rule))
                self.assertEqual(code, 2, stdout)
                self.assertFalse(inside.exists())
        # 비지 않은 폴더는 exit 2이고 안의 것을 건드리지 않는다
        full = self.write(self.outside / "full" / "keep.txt", "있던 것")
        code, stdout = self.run_bundle("--out", str(full.parent), "--rule", str(rule))
        self.assertEqual(code, 2, stdout)
        self.assertEqual(full.read_text(encoding="utf-8"), "있던 것")
        # 링크를 풀어 저장소 안이면 exit 2
        link = self.outside / "link"
        link.symlink_to(self.repo, target_is_directory=True)
        self.assertEqual(self.run_bundle("--out", str(link / "bundle"), "--rule", str(rule))[0], 2)
        # 빈 폴더는 받는다
        empty = self.outside / "empty-ok"
        empty.mkdir()
        self.assertEqual(self.run_bundle("--out", str(empty), "--rule", str(rule))[0], 0)

    def test_f_pl_03_ac40_misfiled_rule(self) -> None:
        for folder in ("council", "rules", "milestone"):
            with self.subTest(folder=folder):
                misfiled = self.write(self.repo / folder / "x.md", "규칙 본문\n")
                out = self.outside / f"misfiled-{folder}"
                code, stdout = self.run_bundle("--out", str(out), "--file", str(misfiled))
                self.assertEqual(code, 2, stdout)
                self.assertIn("--rule", stdout)
                self.assertFalse(out.exists())
        elsewhere = self.write(self.repo / "README.md", "저장소 루트 파일은 규칙 폴더가 아니다\n")
        self.assertEqual(self.run_bundle("--out", str(self.outside / "root-ok"), "--file", str(elsewhere))[0], 0)

    def test_f_pl_03_bundle_input_errors(self) -> None:
        rule = self.write(self.repo / "rules" / "a.md", "규칙\n")
        out = self.outside / "errs"
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(self.repo / "rules" / "none.md"))
        self.assertEqual(code, 2, stdout)
        code, stdout = self.run_bundle("--out", str(out), "--rule", f"{rule}#없는 제목")
        self.assertEqual(code, 2, stdout)
        self.assertIn("없는 제목", stdout)
        broken = self.src / "broken.md"
        broken.write_bytes(b"\x80\x81")
        code, stdout = self.run_bundle("--out", str(out), "--file", str(broken))
        self.assertEqual(code, 2, stdout)
        self.assertIn("UTF-8", stdout)
        other = self.write(self.src / "a.md", "다른 a\n")  # 묶음 안 이름 겹침
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(rule), "--file", str(other))
        self.assertEqual(code, 2, stdout)
        self.assertFalse(out.exists())
        # 형식 오류와 조건 어긋남이 같이 있으면 2이고 둘 다 찍는다
        zero = self.write(self.repo / "rules" / "zero.md", "")
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(zero), "--rule", str(self.repo / "rules" / "none.md"))
        self.assertEqual(code, 2, stdout)
        self.assertIn("빈 규칙 사본", stdout)
        self.assertIn("결과: 입력 오류 1건", stdout)
        self.assertEqual(stdout.splitlines()[-1], bundle.LIMIT)

    def test_f_pl_03_bundle_missing_out_arg(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            code, stdout = self.run_bundle_exit()
        self.assertEqual(code, 2)
        self.assertEqual(stdout.splitlines()[-1], bundle.LIMIT)

    def run_bundle_exit(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as raised:
            bundle.main([])
        return raised.exception.code, out.getvalue()


if __name__ == "__main__":
    unittest.main()
