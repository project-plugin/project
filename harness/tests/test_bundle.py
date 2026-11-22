"""bundle 검사 테스트 (F-PL-03 9.2). 실행: python -m unittest discover -s harness/tests -v

폴더·파일·글은 모두 합성 값이다. project 저장소와 과제 설정 위치는 임시 폴더 트리로 바꿔 끼운다(`_config`를 patch).
"""

from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))

import _config  # noqa: E402
import bundle  # noqa: E402
import pre_commit  # noqa: E402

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

    def png(self, path: Path, size: int = 32) -> Path:
        """합성 PNG(서명 8바이트 + 채움 바이트). 실제 이미지가 아니다."""
        path.parent.mkdir(parents=True, exist_ok=True)
        head = b"\x89PNG\r\n\x1a\n"
        with path.open("wb") as f:
            f.write(head[:size])
            if size > len(head):
                f.seek(size - 1)
                f.write(b"\x00")
        return path

    def test_f_pl_03_ac44_bundle_asset(self) -> None:
        config = self.workspace / "docs" / "project.toml"
        config.write_text('[data]\nprotected_globs = ["*.jpg", "secret/*"]\n', encoding="utf-8")
        rule = self.write(self.repo / "rules" / "a.md", "규칙 하나\n")
        first, second = self.png(self.src / "scene-1.png", 40), self.png(self.src / "img" / "scene-2.png", 77)
        code, plain = self.run_bundle("--out", str(self.outside / "plain"), "--rule", str(rule))
        self.assertEqual(code, 0, plain)
        out = self.outside / "assets"
        code, stdout = self.run_bundle("--out", str(out), "--rule", str(rule), "--asset", str(first), "--asset", str(second))
        self.assertEqual(code, 0, stdout)
        for source in (first, second):
            self.assertEqual((out / source.name).read_bytes(), source.read_bytes())
        rows = (out / "copies.txt").read_text(encoding="utf-8").splitlines()
        assets = [r.split("\t") for r in rows if r.endswith("\t자산")]
        self.assertEqual(assets, [[first.name, str(first), "40", "자산"], [second.name, str(second), "77", "자산"]])
        plain_rows = (self.outside / "plain" / "copies.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[-1], plain_rows[-1])  # 규칙 사본 합 변화 0
        self.assertIn("자산 2개", stdout)
        # 확장자·읽기 실패
        jpg = self.src / "scene.jpg"
        jpg.write_bytes(b"\xff\xd8\xff")
        for name, (path, text) in {".jpg": (jpg, "--asset은 .png만 받습니다"),
                                   "읽기 실패": (self.src / "none.png", "파일을 읽을 수 없습니다")}.items():
            with self.subTest(case=name):
                code, stdout = self.run_bundle("--out", str(self.outside / "bad"), "--asset", str(path))
                self.assertEqual(code, 2, stdout)
                self.assertIn(text, stdout)
                self.assertNotIn("보호 데이터입니다", stdout)  # 확장자에서 걸림(설정의 `*.jpg` 때문이 아님)
                self.assertFalse((self.outside / "bad").exists())
        # 장수 상한 40, 합 상한 20,971,520바이트
        many = [self.png(self.src / "many" / f"s{n:02d}.png", 8) for n in range(41)]
        args = [a for path in many for a in ("--asset", str(path))]
        self.assertEqual(self.run_bundle("--out", str(self.outside / "n40"), *args[:80])[0], 0)
        code, stdout = self.run_bundle("--out", str(self.outside / "n41"), *args)
        self.assertEqual(code, 1, stdout)
        self.assertIn("41장", stdout)
        self.assertFalse((self.outside / "n41").exists())
        big = self.png(self.src / "big" / "big.png", bundle.ASSET_BYTES_LIMIT)
        one = self.png(self.src / "big" / "one.png", 1)
        self.assertEqual(bundle.ASSET_BYTES_LIMIT, 20971520)
        self.assertEqual(self.run_bundle("--out", str(self.outside / "b0"), "--asset", str(big))[0], 0)
        code, stdout = self.run_bundle("--out", str(self.outside / "b1"), "--asset", str(big), "--asset", str(one))
        self.assertEqual(code, 1, stdout)
        self.assertIn("20971521바이트", stdout)
        # 보호 데이터 경로
        secret = self.png(self.src / "secret" / "site.png")
        code, stdout = self.run_bundle("--out", str(self.outside / "sec"), "--asset", str(secret))
        self.assertEqual(code, 2, stdout)
        self.assertIn("`secret/*`", stdout)
        self.assertFalse((self.outside / "sec").exists())
        # allow_globs 예외는 자산에 쓰지 않는다(F-PL-03 10.3 보충): 뒤쪽 부분 경로가 allow에 맞아도 보호 경로면 2
        config.write_text('[data]\nprotected_globs = ["sources/*"]\nallow_globs = ["docs/*"]\n', encoding="utf-8")
        nested = self.png(self.src / "sources" / "docs" / "site.png")
        code, stdout = self.run_bundle("--out", str(self.outside / "allow"), "--asset", str(nested))
        self.assertEqual(code, 2, stdout)
        self.assertIn("`sources/*`", stdout)
        self.assertFalse((self.outside / "allow").exists())
        tails = pre_commit.base_paths(nested)  # 대조: 같은 후보에 allow를 넘기면 `docs/site.png`가 맞아 빠진다(r2 결함)
        self.assertIsNone(pre_commit.protected_rule(tails, ["sources/*"], ["docs/*"]))
        # 과제 설정 키 없음 / 설정 못 찾음
        config.write_text("[git]\n", encoding="utf-8")
        code, stdout = self.run_bundle("--out", str(self.outside / "nokey"), "--asset", str(first))
        self.assertEqual(code, 2, stdout)
        self.assertIn("protected_globs", stdout)
        material = self.write(self.src / "m.md", "자료\n")
        code, stdout = self.run_bundle("--out", str(self.outside / "nokey-file"), "--file", str(material))
        self.assertEqual(code, 0, stdout)  # 키가 없어도 --file만이면 지금과 같음
        with mock.patch.object(_config, "config_path", lambda: None):
            code, stdout = self.run_bundle("--out", str(self.outside / "nocfg"), "--asset", str(first))
            self.assertEqual(code, 2, stdout)
            self.assertIn("과제 설정(project.toml)을 찾지 못해 보호 데이터 여부를 알 수 없습니다", stdout)
            code, file_only = self.run_bundle("--out", str(self.outside / "nocfg"), "--file", str(self.src / "m.md"))
            self.assertEqual(code, 2, file_only)  # 지금과 같음: workspace를 알 수 없어 2 (9.2 단계 1)
            self.assertIn("workspace 위치를 알 수 없습니다", file_only)
            self.assertNotIn("보호 데이터", file_only)
        self.assertFalse((self.outside / "nocfg").exists())
        # 이름 겹침: 자산 이름이 --file 사본과 같으면 지금 규칙대로 2
        config.write_text('[data]\nprotected_globs = []\n', encoding="utf-8")
        same = self.write(self.src / "other" / first.name, "글 자료\n")
        code, stdout = self.run_bundle("--out", str(self.outside / "dup"), "--file", str(same), "--asset", str(first))
        self.assertEqual(code, 2, stdout)
        self.assertIn("묶음 안 이름이 겹칩니다", stdout)
        self.assertFalse((self.outside / "dup").exists())

    def test_f_pl_03_protected_rule_shared_with_pre_commit(self) -> None:
        # 보호 데이터 규칙은 pre_commit.py 하나(4단계 리뷰 r1). 커밋 검사 쪽 뜻(저장소 기준 경로나 파일 이름, 대소문자 무시,
        # allow_globs 예외)이 그대로인지와, 자산은 뒤쪽 부분 경로를 모두 기준 경로로 보는지(더 넓게 막음) 본다. 규칙은 합성 값.
        rules = pre_commit.data_rules({"data": {"protected_globs": ["*.csv", "sources/*"], "allow_globs": ["keep.csv"]}})
        self.assertEqual(rules, (["*.csv", "sources/*"], ["keep.csv"]))
        for path, want in {"a/B.CSV": "*.csv", "sources/x.png": "sources/*", "lib/sources/x.png": None,
                           "a/keep.csv": None, "a/x.png": None}.items():
            with self.subTest(commit=path):
                self.assertEqual(pre_commit.protected_rule([path], *rules), want)
        tails = pre_commit.base_paths(Path("/w/lib/sources/x.png"))
        self.assertEqual(tails, ["/w/lib/sources/x.png", "w/lib/sources/x.png", "lib/sources/x.png", "sources/x.png", "x.png"])
        self.assertEqual(pre_commit.protected_rule(tails, *rules), "sources/*")
        for cfg in ({}, {"data": {}}, {"data": {"protected_globs": "*.csv"}}, {"data": {"protected_globs": [1]}}):
            with self.subTest(cfg=cfg):
                self.assertIsNone(pre_commit.data_rules(cfg)[0])
        self.assertEqual(pre_commit.data_rules({"data": {"protected_globs": [], "allow_globs": "*"}}), ([], None))
        self.assertEqual(pre_commit.data_rules({"data": {"protected_globs": []}}), ([], []))
        # 커밋 검사 끝까지: 합성 저장소에서 pre_commit.py를 돌려 막는 것과 통과하는 것이 이전 뜻과 같다
        repo = self.root / "commit-repo"
        config = self.write(self.root / "commit.toml",
                            '[git]\nprotected_branches = []\n[data]\nprotected_globs = ["*.csv", "sources/*"]\n'
                            'allow_globs = ["keep.csv"]\nmax_file_mb = 1\n')
        git = ["git", "-C", str(repo), "-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid"]
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(git + ["config", "project.config", str(config)], check=True)
        for files, want in {("a.csv",): 1, ("sources/x.txt",): 1, ("lib/sources/x.txt", "keep.csv", "b.md"): 0}.items():
            with self.subTest(staged=files):
                subprocess.run(git + ["rm", "-q", "-r", "--cached", "--ignore-unmatch", "."], check=True)
                for name in files:
                    self.write(repo / name, "합성\n")
                subprocess.run(git + ["add", *files], check=True)
                result = subprocess.run([sys.executable, str(CHECKS / "pre_commit.py")], cwd=repo,
                                        capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, want, result.stderr)
                self.assertEqual("보호 데이터" in result.stderr, bool(want), result.stderr)
        # 설정 값이 문자열 목록이 아니면 두 키 모두 같은 형식의 메시지로 막는다(exit 1). 대조: 위 셋째 사례는 같은 stage로 0
        for key, data in {"protected_globs": 'protected_globs = "*.csv"\nallow_globs = []\n',
                          "allow_globs": 'protected_globs = ["*.csv"]\nallow_globs = "*"\n'}.items():
            with self.subTest(bad_setting=key):
                config.write_text(f"[git]\nprotected_branches = []\n[data]\n{data}", encoding="utf-8")
                result = subprocess.run([sys.executable, str(CHECKS / "pre_commit.py")], cwd=repo,
                                        capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(f"과제 설정 `[data] {key}`가 문자열 목록이 아닙니다.", result.stderr)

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
