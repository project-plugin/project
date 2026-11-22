"""ac_ids 검사 테스트 (F-PL-03 3.2). 실행: python -m unittest discover -s harness/tests -v

입력은 모두 합성 값이다(기능 ID `F-AB-01` 등, 과제 고유 값 없음).
"""

from __future__ import annotations

import ast
import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))

import ac_ids  # noqa: E402
import draft_gate  # noqa: E402

TABLE_HEAD = "| AC ID | 이 저장소의 증거 | 확인 방법 |\n| --- | --- | --- |\n"


def issue(*rows: tuple[str, str, str], extra: str = "", head: str = TABLE_HEAD) -> str:
    body = "".join(f"| {a} | {b} | {c} |\n" for a, b, c in rows)
    return f"## 할 일\n\n합성 issue\n\n## 완료 조건\n\n{head}{body}\n## 작업 범위\n\n- 합성\n{extra}"


def t(n: int, kind: str = "테스트", feature: str = "F-AB-01") -> tuple[str, str, str]:
    return f"`{feature}-AC{n}`", kind, f"test_{feature.lower().replace('-', '_')}_ac{n}_*"


def pytest_line(name: str, result: str = "PASSED") -> str:
    return f"tests/test_x.py::{name} {result} [ 50%]"


def run(issue_text: str | bytes, log: str | bytes) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        issue_path, log_path = Path(tmp, "issue.md"), Path(tmp, "verify.log")
        issue_path.write_bytes(issue_text if isinstance(issue_text, bytes) else issue_text.encode("utf-8"))
        log_path.write_bytes(log if isinstance(log, bytes) else log.encode("utf-8"))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ac_ids.main(["--issue", str(issue_path), "--verify-log", str(log_path)])
        return code, out.getvalue(), err.getvalue()


def table_row(stdout: str, ac_id: str) -> str:
    return next((line for line in stdout.splitlines() if line.startswith(f"| `{ac_id}` ")), "")


def without_sha(stdout: str) -> str:
    return "\n".join(line for line in stdout.splitlines() if "sha256" not in line)


class AcIdsTest(unittest.TestCase):
    def test_f_pl_03_ac1_all_test_acs_passed(self) -> None:
        log = "\n".join([pytest_line("test_f_ab_01_ac1_x"), pytest_line("test_f_ab_01_ac2_y")])
        code, out, _ = run(issue(t(1), t(2)), log)
        self.assertEqual(code, 0, out)
        self.assertTrue(table_row(out, "F-AB-01-AC1").endswith("| 1 | 0 | 0 | 있음 |"))
        self.assertTrue(table_row(out, "F-AB-01-AC2").endswith("| 1 | 0 | 0 | 있음 |"))

    def test_f_pl_03_ac2_only_test_evidence_counted(self) -> None:
        rows = (t(1), t(2, "구동 측정"), t(3, "QA 시나리오"), ("-", "QA 시나리오", "README 확인"))
        code, out, _ = run(issue(*rows), pytest_line("test_f_ab_01_ac1"))
        self.assertEqual(code, 0, out)
        self.assertEqual(table_row(out, "F-AB-01-AC2"), "")
        code, out, _ = run(issue(*rows, t(4, "테스트 + QA 시나리오")), pytest_line("test_f_ab_01_ac1"))
        self.assertEqual(code, 1, out)
        self.assertTrue(table_row(out, "F-AB-01-AC4").endswith("없음 |"))

    def test_f_pl_03_ac3_number_boundary(self) -> None:
        log = "\n".join([pytest_line("test_f_ab_01_ac12_x"), pytest_line("test_f_ab_01_ac10")])
        code, out, _ = run(issue(t(1)), log)
        self.assertEqual(code, 1, out)
        self.assertTrue(table_row(out, "F-AB-01-AC1").endswith("| 0 | 0 | 0 | 없음 |"))
        for name in ("test_f_ab_01_ac1", "test_f_ab_01_ac1_x", "test_f_ab_01_ac1[p]"):
            with self.subTest(name=name):
                code, out, _ = run(issue(t(1)), pytest_line(name))
                self.assertEqual(code, 0, out)

    def test_f_pl_03_ac4_skip_xfail_not_counted(self) -> None:
        logs = [pytest_line("test_f_ab_01_ac1", r) for r in ("SKIPPED", "XFAIL", "XPASS")]
        logs += [f"test_f_ab_01_ac1 (m.T.test_f_ab_01_ac1) ... {r}"
                 for r in ("skipped 'r'", "expected failure", "unexpected success")]
        logs.append("  -  1 [chromium] › a.spec.ts:3:5 › test_f_ab_01_ac1 works")
        for log in logs:
            with self.subTest(log=log):
                code, out, _ = run(issue(t(1)), log)
                self.assertEqual(code, 1, out)
                self.assertTrue(table_row(out, "F-AB-01-AC1").endswith("| 0 | 0 | 1 | 없음 |"), out)

    def test_f_pl_03_ac5_any_failure_fails_ac(self) -> None:
        log = "\n".join([pytest_line("test_f_ab_01_ac1_a"), pytest_line("test_f_ab_01_ac1_b", "FAILED")])
        code, out, _ = run(issue(t(1)), log)
        self.assertEqual(code, 1, out)
        self.assertTrue(table_row(out, "F-AB-01-AC1").endswith("| 1 | 1 | 0 | 실패 |"))
        log = "\n".join([
            "  ✘  1 [chromium] › a.spec.ts:3:5 › test_f_ab_01_ac1 works (1.0s)",
            "  ✓  2 [chromium] › a.spec.ts:3:5 › test_f_ab_01_ac1 works (retry #1) (1.0s)",
        ])
        code, out, _ = run(issue(t(1)), log)
        self.assertEqual(code, 1, out)
        self.assertIn("실패 1", out)

    def test_f_pl_03_ac6_three_formats(self) -> None:
        for log in (
            "harness/tests/test_a.py::TestA::test_f_ab_01_ac1_x PASSED                [100%]",
            "PASSED tests/test_a.py::test_f_ab_01_ac1_x",
            "test_f_ab_01_ac1_x (test_a.T.test_f_ab_01_ac1_x) ... ok",
            "test_f_ab_01_ac1_x (test_a.T.test_f_ab_01_ac1_x)\n합성 docstring 첫 줄 ... ok",
            "  ✓  1 [chromium] › e2e/a.spec.ts:10:3 › 묶음 › test_f_ab_01_ac1 화면 (2.1s)",
            "  ok 1 [chromium] › e2e/a.spec.ts:10:3 › test_f_ab_01_ac1 화면 (2.1s)",
        ):
            with self.subTest(log=log):
                code, out, _ = run(issue(t(1)), log)
                self.assertEqual(code, 0, out)
        playwright = "\n".join([
            "  ✓  1 [chromium] › e2e/a.spec.ts:10:3 › test_f_ab_01_ac1 화면 (2.1s)",
            "  ✓  54 x.spec.ts:189:1 › test_f_ab_01_ac2_head (6.4s)",
        ])
        code, out, _ = run(issue(t(1), t(2)), playwright)
        self.assertEqual(code, 0, out)
        self.assertIn("playwright 2)", out.split("\n")[1], out)
        for n in (1, 2):
            self.assertTrue(table_row(out, f"F-AB-01-AC{n}").endswith("| 있음 |"), out)
        noise = "\n".join([
            "_____________ test_f_ab_01_ac1_x _____________",
            '  File "tests/test_a.py", line 3, in test_f_ab_01_ac1_x',
            "tests/test_a.py::test_f_ab_01_ac1_x",
            pytest_line("test_f_ab_01_ac2"),
        ])
        code, out, _ = run(issue(t(1), t(2)), noise)
        self.assertEqual(code, 1, out)
        self.assertTrue(table_row(out, "F-AB-01-AC1").endswith("| 0 | 0 | 0 | 없음 |"), out)

    def test_f_pl_03_ac7_issue_format_errors(self) -> None:
        log = pytest_line("test_f_ab_01_ac1")
        cases = {
            "완료 조건 없음": "## 할 일\n\n합성\n",
            "표 없음": "## 완료 조건\n\n표가 없다\n\n## 작업 범위\n",
            "행 0개": issue(),
            "확인 방법 열 없음": issue(t(1), head="| AC ID | 이 저장소의 증거 |\n| --- | --- |\n"),
            "테스트 AC 0개, 해당 없음 줄 없음": issue(t(1, "구동 측정")),
            "범위": issue(("`F-AB-01-AC1`~`AC3`", "테스트", "")),
            "ID 둘": issue(("`F-AB-01-AC1`, `F-AB-01-AC2`", "테스트", "")),
            "같은 ID 두 행": issue(t(1), t(1)),
            "증거 칸": issue(("`F-AB-01-AC1`", "테스트 회귀", "")),
            "- 행 확인 방법 빈 칸": issue(t(1), ("-", "QA 시나리오", "")),
            "빈 파일": "",
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                code, out, _ = run(text, log)
                self.assertEqual(code, 2, out)
                self.assertIn("입력 오류:", out)
        for argv in (["--issue", "없는-파일.md", "--verify-log", "없는-로그.log"], ["--issue", "a", "--issue", "b"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit) as raised:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    sys.exit(ac_ids.main(argv))
            self.assertEqual(raised.exception.code, 2)

    def test_f_pl_03_ac8_log_encoding_and_empty(self) -> None:
        code, out, _ = run(issue(t(1)), "..                                   [100%]\n2 passed in 0.01s\n")
        self.assertEqual(code, 2, out)
        self.assertIn("결과 줄이 없습니다", out)
        code, out, _ = run(issue(t(1)), "합성 로그\n".encode("cp949") + pytest_line("test_f_ab_01_ac1").encode())
        self.assertEqual(code, 2, out)
        self.assertIn("UTF-8로 저장하세요", out)
        plain = "\n".join(["수집 중", pytest_line("test_f_ab_01_ac1"), pytest_line("test_f_ab_01_ac2", "FAILED")])
        expected = run(issue(t(1), t(2)), plain)
        colored = plain.replace("PASSED", "\x1b[32mPASSED\x1b[0m").replace("FAILED", "\x1b[31mFAILED\x1b[0m")
        variants = {
            "UTF-16 BOM": b"\xff\xfe" + plain.encode("utf-16-le"),
            "UTF-8 BOM": b"\xef\xbb\xbf" + plain.encode("utf-8"),
            "CRLF": plain.replace("\n", "\r\n").encode("utf-8"),
            "ANSI": colored.encode("utf-8"),
        }
        for name, data in variants.items():
            with self.subTest(variant=name):
                code, out, _ = run(issue(t(1), t(2)), data)
                self.assertEqual(code, expected[0])
                self.assertEqual(without_sha(out), without_sha(expected[1]))

    def test_f_pl_03_ac9_ac_output_format(self) -> None:
        head = re.compile(r"^\[ac-ids\] issue sha256 [0-9a-f]{64} / verify 출력 sha256 [0-9a-f]{64}$")
        rows = (t(1), t(2, "구동 측정"), t(3))
        log = "\n".join([pytest_line("test_f_ab_01_ac3"), pytest_line("test_f_ab_01_ac1"),
                         "test_f_ab_02_ac9 (m.T.test_f_ab_02_ac9) ... ok"])
        code, out, err = run(issue(*rows), log)
        lines = out.splitlines()
        self.assertEqual(code, 0, out)
        self.assertRegex(lines[0], head)
        self.assertEqual(lines[1], "[ac-ids] 결과 줄 3개 (pytest 2, unittest 1, playwright 0)")
        self.assertEqual(lines[2], "| AC ID | 통과 | 실패 | 뺀 것 | 결과 |")
        self.assertEqual([line.split(" | ")[0] for line in lines[4:6]], ["| `F-AB-01-AC1`", "| `F-AB-01-AC3`"])
        self.assertEqual(lines[6], "[ac-ids] 목록 밖 AC 테스트: `F-AB-02-AC9` 1줄")
        self.assertEqual(lines[7], "[ac-ids] 결과: 통과 — 테스트 AC 2개")
        self.assertEqual(lines[-1], ac_ids.LIMIT)
        self.assertNotIn("issue.md", out)
        self.assertNotIn("harness", out)
        self.assertIn("issue.md", err)
        self.assertIn("verify.log", err)
        self.assertRegex(err, r"harness ([0-9a-f]{40}|알 수 없음)")
        code, out, _ = run(issue(t(1)), pytest_line("test_f_ab_01_ac1", "FAILED"))
        self.assertEqual(code, 1)
        self.assertNotIn("목록 밖", out)
        self.assertRegex(out.splitlines()[0], head)
        self.assertEqual(out.splitlines()[-2], "[ac-ids] 결과: 실패 — 없음 0, 실패 1 / 테스트 AC 1개")
        self.assertEqual(out.splitlines()[-1], ac_ids.LIMIT)
        code, out, _ = run(issue(t(1), t(1)), pytest_line("test_f_ab_01_ac1"))
        self.assertEqual(code, 2)
        self.assertRegex(out.splitlines()[0], head)
        self.assertNotIn("| AC ID |", out)
        self.assertRegex(out.splitlines()[-2], r"^\[ac-ids\] 결과: 입력 오류 \d+건$")
        self.assertEqual(out.splitlines()[-1], ac_ids.LIMIT)
        with tempfile.TemporaryDirectory() as tmp:  # 인자 오류(--issue 두 번)여도 읽을 수 있는 입력이면 머리 줄
            issue_path, log_path = Path(tmp, "issue.md"), Path(tmp, "verify.log")
            issue_path.write_text(issue(t(1)), encoding="utf-8")
            log_path.write_text(pytest_line("test_f_ab_01_ac1"), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit) as raised:
                ac_ids.main(["--issue", str(issue_path), "--issue", str(issue_path), "--verify-log", str(log_path)])
            self.assertEqual(raised.exception.code, 2)
            lines = out.getvalue().splitlines()
            self.assertRegex(lines[0], head)
            self.assertRegex(lines[-2], r"^\[ac-ids\] 결과: 입력 오류 \d+건$")
            self.assertEqual(lines[-1], ac_ids.LIMIT)

    def test_f_pl_03_ac10_other_issue_tests(self) -> None:
        log = "\n".join(pytest_line(f"test_f_ab_02_ac{n}") for n in (1, 2))
        code, out, _ = run(issue(t(1), t(2), t(3)), log)
        self.assertEqual(code, 1, out)
        self.assertIn("[ac-ids] 목록 밖 AC 테스트: `F-AB-02-AC1` 1줄, `F-AB-02-AC2` 1줄", out)

    def test_f_pl_03_ac26_stdlib_only(self) -> None:
        allowed = {"_config", "ac_ids"}
        found: dict[str, list[tuple[str, bool]]] = {}
        for name in ("ac_ids.py", "draft_gate.py"):
            tree = ast.parse((CHECKS / name).read_text(encoding="utf-8"))
            toplevel = {id(n) for n in tree.body}
            found[name] = [(m, id(n) in toplevel) for n in ast.walk(tree) for m in all_imports(n)]
            with self.subTest(script=name):
                self.assertEqual(sorted({m for m, _ in found[name]
                                         if m not in sys.stdlib_module_names and m not in allowed}), [])
        # 양성 대조: 허용 목록이 실제로 걸리는 import(함수 안 `ac_ids`)를 찾아냈는지
        self.assertIn(("ac_ids", False), found["draft_gate.py"])
        self.assertIn(("_config", True), found["draft_gate.py"])

    def test_f_pl_03_ac35_all_input_errors(self) -> None:
        both = "| AC ID | 비고 |\n| --- | --- |\n| `F-AB-01-AC1` | 합성 |\n"
        one = "| AC ID | 이 저장소의 증거 | 비고 |\n| --- | --- | --- |\n| `F-AB-01-AC1` | 테스트 | 합성 |\n"
        code, out, _ = run(f"## 완료 조건\n\n{both}", b"\x80")
        errors = [x for x in out.splitlines() if x.startswith("[ac-ids] 입력 오류:")]
        self.assertEqual(code, 2, out)
        self.assertEqual(len(errors), 2, out)
        self.assertEqual([e for e in errors if "`이 저장소의 증거`" in e and "`확인 방법`" in e], errors[:1])
        self.assertTrue(errors[1].startswith("[ac-ids] 입력 오류: verify 출력:"), out)
        self.assertIn("[ac-ids] 결과: 입력 오류 2건", out)
        self.assertNotIn("통과", out)
        self.assertNotIn("| AC ID |", out)
        code, out, _ = run(f"## 완료 조건\n\n{one}", pytest_line("test_f_ab_01_ac1"))
        errors = [x for x in out.splitlines() if x.startswith("[ac-ids] 입력 오류:")]
        self.assertEqual(code, 2, out)
        self.assertEqual(len(errors), 1, out)
        self.assertIn("`확인 방법`", errors[0])
        self.assertNotIn("`이 저장소의 증거`", errors[0])
        # draft_gate도 같은 표 읽기 함수를 쓴다: 판정 표 열 둘 빠짐 → 한 줄에 두 열 이름
        lines = f"## AC 판정 표 (정본)\n\n{both}".split("\n")
        schema = draft_gate.build_schema(draft_gate.read_schemas(draft_gate.TEMPLATE), 2)  # 판정 표 열은 원장 스키마 블록
        board = draft_gate.Board(draft_gate.Ledger("합성", lines, fmt=2, schema=schema))
        draft_gate.read_verdicts(board)
        self.assertEqual(len(board.problems), 1, board.problems)
        self.assertTrue(all(f"`{c}`" in board.problems[0] for c in ("증거 종류", "판정")), board.problems)

    def test_f_pl_03_ac27_not_applicable_line(self) -> None:
        line = "\nAC ID 검사: 해당 없음 — 문서만 바꿈\n"
        for rows in ((("-", "QA 시나리오", "README 확인"),), (t(1, "구동 측정"),)):
            for log in ("", pytest_line("test_f_ab_09_ac1")):
                with self.subTest(rows=rows, log=log):
                    code, out, _ = run(issue(*rows, extra=line), log)
                    self.assertEqual(code, 0, out)
                    self.assertEqual(out.splitlines()[1], "[ac-ids] 결과: 해당 없음 — 문서만 바꿈")
                    self.assertEqual(out.splitlines()[-1], ac_ids.LIMIT)
        for name, text in {
            "테스트 AC가 있는데 해당 없음": issue(t(1), extra=line),
            "이유 빈 칸": issue(t(1, "구동 측정"), extra="\nAC ID 검사: 해당 없음 — \n"),
            "이유 자리표시자": issue(t(1, "구동 측정"), extra="\nAC ID 검사: 해당 없음 — <이유>\n"),
        }.items():
            with self.subTest(case=name):
                code, out, _ = run(text, pytest_line("test_f_ab_01_ac1"))
                self.assertEqual(code, 2, out)

    def test_f_pl_03_ac33_columns_by_header_issue(self) -> None:
        log = "\n".join([pytest_line("test_f_ab_01_ac1"), pytest_line("test_f_ab_01_ac2", "FAILED")])
        rows = [t(1), t(2), t(3, "구동 측정")]
        base = run(issue(*rows), log)
        head = "| 확인 방법 | 비고 | AC ID | 이 저장소의 증거 |\n| --- | --- | --- | --- |\n"
        body = "".join(f"| {c} | 합성 | {a} | {b} |\n" for a, b, c in rows)
        shuffled = run(f"## 완료 조건\n\n{head}{body}", log)
        self.assertEqual(shuffled[0], base[0])
        self.assertEqual(without_sha(shuffled[1]), without_sha(base[1]))
        head = "| 비고 | AC ID | 이 저장소의 증거 |\n| --- | --- | --- |\n"
        body = "".join(f"| 합성 | {a} | {b} |\n" for a, b, _ in rows)
        self.assertEqual(run(f"## 완료 조건\n\n{head}{body}", log)[0], 2)

    def test_f_pl_03_ac43_issue_only(self) -> None:
        # issue만 검사 (F-PL-03 10.2). 관찰 plugin-architecture 행의 실수 셋을 넣은 합성 본문.
        log = pytest_line("test_f_ab_01_ac1")
        mistakes = {
            "AC 행 표 구분 깨짐(칸 사이 | 빠짐)": issue(t(2)).replace("| 테스트 | test_f_ab_01_ac2_* |",
                                                                "| 테스트 test_f_ab_01_ac2_* |"),
            "AC 행 표 구분 깨짐(구분 줄)": issue(t(1), head=TABLE_HEAD.replace("| --- | --- | --- |", "| AC 행 |")),
            "테스트 AC 0인데 AC ID 검사 줄 없음": issue(t(1, "QA 시나리오"), ("-", "QA 시나리오", "README 확인")),
            "AC ID 안 백틱 -": issue(t(1), ("`-`", "QA 시나리오", "README 확인")),
        }
        for name, text in mistakes.items():
            with self.subTest(case=name):
                code, out = run_issue_only(text)
                self.assertEqual(code, 2, out)
                errors = [x for x in out.splitlines() if x.startswith("[ac-ids] 입력 오류:")]
                full = [x for x in run(text, log)[1].splitlines() if x.startswith("[ac-ids] 입력 오류:")]
                self.assertTrue(errors, out)
                self.assertEqual(errors, full)  # 문구가 전체 모드와 같다
                self.assertEqual(out.splitlines()[-1], ac_ids.ISSUE_ONLY_LIMIT)
        code, out = run_issue_only(issue(t(1), t(2, "구동 측정"), t(3, "테스트 + QA 시나리오")))
        self.assertEqual(code, 0, out)
        lines = out.splitlines()
        self.assertRegex(lines[0], r"^\[ac-ids\] issue sha256 [0-9a-f]{64}$")
        self.assertEqual(lines[1:5], ["| AC ID | 확인 방법 |", "| --- | --- |",
                                      "| `F-AB-01-AC1` | test_f_ab_01_ac1_* |", "| `F-AB-01-AC3` | test_f_ab_01_ac3_* |"])
        self.assertEqual(lines[5], "[ac-ids] 결과: 형식 맞음 — 테스트 AC 2개")
        code, out = run_issue_only(issue(("-", "QA 시나리오", "README 확인"), extra="\nAC ID 검사: 해당 없음 — 합성 이유\n"))
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines()[1], "[ac-ids] 결과: 해당 없음 — 합성 이유")
        code, out = run_issue_only(issue(t(1)), with_log=log)
        self.assertEqual(code, 2, out)
        self.assertIn("--verify-log", out)
        self.assertEqual(out.splitlines()[-1], ac_ids.ISSUE_ONLY_LIMIT)


def run_issue_only(issue_text: str, with_log: str | None = None) -> tuple[int, str]:
    """`--issue-only`로 돌린다. `with_log`가 있으면 `--verify-log`도 함께 준다(인자 오류는 SystemExit)."""
    with tempfile.TemporaryDirectory() as tmp:
        issue_path, log_path = Path(tmp, "issue.md"), Path(tmp, "verify.log")
        issue_path.write_text(issue_text, encoding="utf-8")
        args = ["--issue", str(issue_path), "--issue-only"]
        if with_log is not None:
            log_path.write_text(with_log, encoding="utf-8")
            args += ["--verify-log", str(log_path)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                code = ac_ids.main(args)
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue()


def all_imports(node: ast.AST) -> list[str]:
    """노드 하나가 import면 불러온 모듈의 최상위 이름 목록."""
    if isinstance(node, ast.Import):
        return [a.name.split(".")[0] for a in node.names]
    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
        return [node.module.split(".")[0]]
    return []


if __name__ == "__main__":
    unittest.main()
