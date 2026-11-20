"""trace 테스트 (F-PL-07 3.5·3.6). 실행: python -m unittest discover -s harness/tests -v

입력은 모두 합성 값이다(기능 ID `F-ZZ-01` 등, 과제 고유 값 없음). git 저장소는 테스트가 임시 폴더에 만든다.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))

import ac_ids  # noqa: E402
import draft_gate  # noqa: E402

# 표준 라이브러리 `trace`와 이름이 겹치므로 파일 경로로 불러온다.
_SPEC = importlib.util.spec_from_file_location("trace_check", CHECKS / "trace.py")
trace = importlib.util.module_from_spec(_SPEC)
sys.modules["trace_check"] = trace
_SPEC.loader.exec_module(trace)

HEAD_A = "a" * 40
HEAD_B = "b" * 40
SHA_C = "c0ffee" + "1" * 34
SHA_D = "d00d00" + "2" * 34

SPEC_1 = """# F-ZZ-01 합성 기능

- 상태: `draft`
- 요구사항: REQ-001

## 5. 완료 조건

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-ZZ-01-AC1` | 가 | 가 | 테스트 | `test_f_zz_01_ac1_ok` |
| `F-ZZ-01-AC2` | 나 | 나 | QA 시나리오 | 시나리오 |

## 9. 개정

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-ZZ-01-AC3` | 다 | 다 | 테스트 + 구동 측정 | 합성 |
"""

QA_1 = """# F-ZZ-01 QA 시나리오

### S1 — AC1

### S2 — F-ZZ-02 AC1

### S3 — AC2~AC3

### S4 — 제목에 AC가 없음
"""

SPEC_2 = """# F-ZZ-02 합성 기능

- 상태: `draft`

## 5. 완료 조건

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-ZZ-02-AC1` | 가 | 가 | QA 시나리오 | 시나리오 |
| `F-ZZ-02-AC2` | 나 | 나 | 테스트 | 합성 |

## 6. QA 시나리오

| # | 다루는 AC ID |
| --- | --- |
| S5 | `F-ZZ-02-AC1` |
"""

REQUIREMENTS = """# 요구사항 정의서

| 요구사항 ID | 구분 (기능 / 비기능) | 요구 (한 줄) | 출처 | 상태 (유효 / 바뀜 → REQ-<n> / 삭제) |
| --- | --- | --- | --- | --- |
| REQ-001 | 기능 | 합성 | 합성 | 유효 |
| REQ-002 | 기능 | 합성 | 합성 | 유효 |
| REQ-003 | 기능 | 합성 | 합성 | 삭제 |
"""

TEST_FILE = "def test_f_zz_01_ac1_ok():\n    pass\n"

EXPECTED = [
    "| 요구사항 ID | 기능 ID | AC ID | 증거 종류 | 테스트 이름 | QA 시나리오 | 판정 | 판정 head | 통합 테스트 |",
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    "| REQ-001 | F-ZZ-01 | `F-ZZ-01-AC1` | 테스트 | test_f_zz_01_ac1_ok | S1 | 통과 | aaaaaaa |  |",
    "| REQ-001 | F-ZZ-01 | `F-ZZ-01-AC2` | QA 시나리오 | - | S3 | 미확인 | - |  |",
    "| REQ-001 | F-ZZ-01 | `F-ZZ-01-AC3` | 테스트 + 구동 측정 | 없음 | S3 | 실패 | aaaaaaa, bbbbbbb |  |",
    "| - | F-ZZ-02 | `F-ZZ-02-AC1` | QA 시나리오 | - | S5, F-ZZ-01 S2 | 미확인 | - |  |",
    "| - | F-ZZ-02 | `F-ZZ-02-AC2` | 테스트 | 없음 | - | 미확인 | - |  |",
    "",
    "연결 기능 없음: REQ-002",
]


def ledger(updated: str = "2026-01-02T00:00:00Z", verdicts: list[tuple[str, str, str]] | None = None,
           merges: list[tuple[str, str]] | None = None, heads: list[tuple[str, str, str]] | None = None,
           fmt: bool = True, merge_section: bool = True) -> str:
    """형식 2 원장 본문(합성). verdicts: (AC ID, head 칸, 판정)."""
    if verdicts is None:
        verdicts = [("F-ZZ-01-AC1", f"`{HEAD_A}`", "통과"), ("F-ZZ-01-AC3", f"{HEAD_A}, `{HEAD_B}`", "실패")]  # 백틱 SHA 행 포함
    merges = [("!1", SHA_C)] if merges is None else merges
    heads = [("project", "!1", HEAD_A)] if heads is None else heads
    parts = ["원장 형식: 2\n" if fmt else "", f"갱신: {updated}\n\n## 계획\n\n- 목표: 합성\n\n## 일감\n\n",
             "| 유형 | 기능 ID | 저장소 issue | MR | 상태 |\n| --- | --- | --- | --- | --- |\n",
             "| feature | F-ZZ-01 | project#1 | !1 | merge |\n\n## AC 판정 표 (정본)\n\n",
             "| AC ID | 증거 종류 | 재현 명령 또는 시나리오 | 측정값·결과 (증거 링크) | 판정한 head SHA | 판정 |\n",
             "| --- | --- | --- | --- | --- | --- |\n"]
    parts += [f"| `{a}` | 테스트 | 합성 | 합성 | {h} | {v} |\n" for a, h, v in verdicts]
    parts.append("\n### MR별 판정 head\n\n| 저장소 | MR | 판정한 head (40자) | 관계 |\n| --- | --- | --- | --- |\n")
    parts += [f"| {r} | {m} | {h} | 같음 |\n" for r, m, h in heads]
    parts.append("\n### 면제\n\n면제: 없음\n")
    if merge_section:
        parts.append("\n### merge 뒤 검증\n\n| MR | merge commit SHA (40자) | verify exit | AC ID 검사 exit | 보고 |\n")
        parts.append("| --- | --- | --- | --- | --- |\n")
        parts += [f"| {m} | {s} | 0 | 0 | 합성 |\n" for m, s in merges]
    return "".join(parts)


def git(cwd: Path, *args: str) -> str:
    run = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                         cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=True)
    return run.stdout.strip()


def run_trace(args: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = trace.main(args)
    return code, out.getvalue(), err.getvalue()


class Workspace:
    """합성 design·원장·git 저장소를 임시 폴더에 둔다."""

    def __init__(self, root: Path, requirements: bool = True) -> None:
        self.root = root
        self.design = root / "design"
        area = self.design / "zz"
        area.mkdir(parents=True)
        (area / "F-ZZ-01.md").write_text(SPEC_1, encoding="utf-8")
        (area / "F-ZZ-01-qa.md").write_text(QA_1, encoding="utf-8")
        (area / "F-ZZ-02.md").write_text(SPEC_2, encoding="utf-8")
        (area / "F-ZZ-1.md").write_text(SPEC_2.replace("ZZ-02", "ZZ-09"), encoding="utf-8")  # 이름 형식 밖
        if requirements:
            (self.design / "deliverables").mkdir()
            (self.design / "deliverables" / "requirements.md").write_text(REQUIREMENTS, encoding="utf-8")
        self.clone = root / "clone"
        self.clone.mkdir()
        git(self.clone, "init", "-q")
        (self.clone / "test_x.py").write_text(TEST_FILE, encoding="utf-8")
        git(self.clone, "add", ".")
        git(self.clone, "commit", "-q", "-m", "합성")
        self.merge_sha = git(self.clone, "rev-parse", "HEAD")

    def ledger_file(self, name: str = "ledger.md", **kwargs) -> str:
        kwargs.setdefault("merges", [("!1", f"`{self.merge_sha}`")])  # 백틱 SHA
        path = self.root / name
        path.write_text(ledger(**kwargs), encoding="utf-8")
        return str(path)

    def build(self, *ledgers: str, clone: bool = True, extra: list[str] | None = None) -> tuple[int, str, str]:
        args = ["build", "--design", str(self.design), "--ledger", *ledgers]
        if clone:
            args += ["--clone", f"project={self.clone}"]
        return run_trace(args + (extra or []))


def table_lines(stdout: str) -> list[str]:
    return [line for line in stdout.splitlines() if not line.startswith(trace.PREFIX)]


def row(stdout: str, ac_id: str) -> list[str]:
    line = next(line for line in stdout.splitlines() if f"| `{ac_id}` |" in line)
    return [c.strip() for c in line.strip().strip("|").split("|")]


class TraceBuildTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(Path(self.tmp.name))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_f_pl_07_ac9_build_table(self) -> None:
        code, out, err = self.ws.build(self.ws.ledger_file())
        self.assertEqual(code, 0, err)
        self.assertEqual(table_lines(out), EXPECTED)
        self.assertEqual(out.splitlines()[-1], trace.LIMIT)
        self.assertIn("F-ZZ-01-qa.md:9: 시나리오 제목에서 AC를 읽지 못했습니다", err)
        self.assertNotIn("F-ZZ-09", out)
        again = self.ws.build(self.ws.ledger_file())
        self.assertEqual(again[1], out)  # 같은 입력이면 같은 출력

    def test_f_pl_07_ac9_later_ledger_wins(self) -> None:
        old = self.ws.ledger_file("old.md", updated="2026-01-01T00:00:00Z",
                                  verdicts=[("F-ZZ-01-AC1", HEAD_B, "실패")])
        new = self.ws.ledger_file("new.md", updated="2026-01-03T00:00:00Z")
        for order in ((new, old), (old, new)):
            code, out, _ = self.ws.build(*order)
            self.assertEqual(code, 0)
            self.assertEqual(row(out, "F-ZZ-01-AC1")[6:8], ["통과", "aaaaaaa"])

    def test_f_pl_07_ac10_missing_inputs(self) -> None:
        code, out, _ = self.ws.build(self.ws.ledger_file(merges=[]))
        self.assertEqual((code, row(out, "F-ZZ-01-AC1")[4]), (0, "미확인"))
        code, out, _ = self.ws.build(self.ws.ledger_file(), clone=False)
        self.assertEqual((code, row(out, "F-ZZ-01-AC1")[4]), (0, "미확인"))
        code, out, _ = self.ws.build(self.ws.ledger_file(merges=[("!1", "1234567")]))
        self.assertEqual(row(out, "F-ZZ-01-AC1")[4], "미확인")
        code, out, _ = self.ws.build(self.ws.ledger_file(verdicts=[]))
        self.assertEqual((code, row(out, "F-ZZ-01-AC1")[6:8]), (0, ["미확인", "-"]))

    def test_f_pl_07_ac10_format_one_ledger_ignored(self) -> None:
        path = self.ws.ledger_file("old.md", fmt=False)
        code, out, err = self.ws.build(path)
        self.assertEqual(code, 0)
        self.assertIn(f"형식 밖 원장 무시: {path}", err)
        self.assertEqual(row(out, "F-ZZ-01-AC1")[6:8], ["미확인", "-"])

    def test_f_pl_07_ac10_no_requirements(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace(Path(tmp), requirements=False)
            code, out, err = ws.build(ws.ledger_file())
        self.assertEqual(code, 0)
        self.assertIn("요구사항 정의서 없음", err)
        self.assertNotIn("연결 기능 없음", out)
        rows = [line for line in table_lines(out) if "| F-ZZ-" in line]
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(line.startswith("| - | ") for line in rows))

    def test_f_pl_07_ac10_missing_merge_section(self) -> None:
        code, _, err = self.ws.build(self.ws.ledger_file(merge_section=False))
        self.assertEqual(code, 2)
        self.assertIn("`### merge 뒤 검증` 절이 없습니다", err)

    def test_f_pl_07_ac11_check_modes(self) -> None:
        led = self.ws.ledger_file()
        out_file = self.ws.root / "traceability.md"
        out_file.write_text(f"# 추적표\n\n{trace.BEGIN}\n{trace.END}\n\n끝\n", encoding="utf-8")
        code, _, err = self.ws.build(led, extra=["--out", str(out_file)])
        self.assertEqual(code, 0, err)
        written = out_file.read_text(encoding="utf-8")
        self.assertIn("\n".join(EXPECTED), written)
        self.assertTrue(written.endswith(f"{trace.END}\n\n끝\n"))
        code, _, _ = self.ws.build(led, extra=["--out", str(out_file), "--check"])
        self.assertEqual(code, 0)
        out_file.write_text(written.replace("| S1 | 통과 |", "| S1 | 실패 |"), encoding="utf-8")
        code, out, _ = self.ws.build(led, extra=["--out", str(out_file), "--check"])
        self.assertEqual(code, 1)
        self.assertIn(f"만든 표: {EXPECTED[2]}", out)
        self.assertIn("| S1 | 실패 |", out)
        out_file.write_text("# 추적표\n\n표지 없음\n", encoding="utf-8")
        code, _, err = self.ws.build(led, extra=["--out", str(out_file), "--check"])
        self.assertEqual(code, 2)
        self.assertIn("표지 줄", err)

    def test_f_pl_07_ac11_duplicate_ac_in_spec(self) -> None:
        spec = self.ws.design / "zz" / "F-ZZ-02.md"
        spec.write_text(SPEC_2 + "\n## 9. 개정\n\n| AC ID | 증거 종류 |\n| --- | --- |\n| `F-ZZ-02-AC2` | 테스트 |\n",
                        encoding="utf-8")
        code, _, err = self.ws.build(self.ws.ledger_file())
        self.assertEqual(code, 2)
        self.assertIn("같은 명세에 `F-ZZ-02-AC2` 행이 둘 있습니다", err)


# 3.6 출력 줄 사례(unittest -v, Python 3.14.7, `python3 -B -m unittest discover -s harness/tests -v`, project@ce30217)
UNITTEST_SAMPLE = ("test_f_pl_03_ac1_all_test_acs_passed (test_ac_ids.AcIdsTest.test_f_pl_03_ac1_all_test_acs_passed)"
                   " ... ok")

ISSUE = """## 할 일

합성 issue

## 완료 조건

| AC ID | 이 저장소의 증거 | 확인 방법 |
| --- | --- | --- |
| `F-PL-03-AC1` | 테스트 | 합성 |
| `F-ZZ-01-AC2` | 테스트 | 합성 |
| `F-ZZ-01-AC3` | 테스트 + 구동 측정 | 합성 |
| `F-ZZ-01-AC4` | QA 시나리오 | 합성 |
| `F-ZZ-01-AC5` | 테스트 | 합성 |

## 작업 범위

- 합성
"""

LOG = "\n".join([
    UNITTEST_SAMPLE,
    "test_f_zz_01_ac2_one (test_x.T.test_f_zz_01_ac2_one) ... ok",
    "test_f_zz_01_ac2_two (test_x.T.test_f_zz_01_ac2_two) ... FAIL",
    "test_f_zz_01_ac3_skip (test_x.T.test_f_zz_01_ac3_skip) ... skipped '합성'",
    "test_f_zz_01_ac3_ok (test_x.T.test_f_zz_01_ac3_ok) ... ok",
    "",
    "Ran 5 tests in 0.010s",
])


class TraceUnitTestsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> str:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def unit(self, issue: str, log_name: str | None, log: str, sha: str = HEAD_A, **ledger_kwargs) -> tuple[int, str, str]:
        issue_path = self.write("issue.md", issue)
        log_path = self.write(log_name, log) if log_name else str(self.root / "없는.verify.log")
        led = self.write("ledger.md", ledger(**ledger_kwargs))
        return run_trace(["unit-tests", "--issue", issue_path, "--verify-log", log_path, "--sha", sha,
                          "--repo", "x", "--ledger", led])

    def test_f_pl_07_ac12_same_counts_as_ac_ids(self) -> None:
        issue_path, log_path = self.write("issue.md", ISSUE), self.write("v.log", LOG)
        _, ac_out, _ = run_trace_ac_ids(issue_path, log_path)
        code, out, _ = self.unit(ISSUE, f"4-x-1-{HEAD_A[:7]}.verify.log", LOG, heads=[("x", "!1", HEAD_A)])
        self.assertEqual(code, 1)
        expected = {}
        for line in ac_out.splitlines():
            if line.startswith("| `"):
                cells = [c.strip() for c in line.strip("|").split("|")]
                expected[cells[0]] = (f"{cells[1]} / {cells[2]} / {cells[3]}", cells[4])
        got = {r[0]: (r[4], r[5]) for r in (row_cells(line) for line in out.splitlines() if line.startswith("| `"))}
        self.assertEqual(len(expected), 4)
        self.assertEqual(got, expected)
        self.assertEqual(got["`F-PL-03-AC1`"], ("1 / 0 / 0", "있음"))
        ws = Workspace(self.root / "ws")
        led_path = ws.ledger_file()
        board = draft_gate.Board(draft_gate.read_ledger(
            {"description": Path(led_path).read_text(encoding="utf-8"), "project": "p", "iid": 1}))
        draft_gate.read_verdicts(board)
        self.assertEqual(len(board.verdicts), 2)
        _, build_out, _ = ws.build(led_path)
        for ac_id, verdict in board.verdicts.items():
            heads = ", ".join(h.strip().strip("`")[:7] for h in verdict["판정한 head SHA"].split(", "))
            self.assertEqual(row(build_out, ac_id)[6:8], [verdict["판정"], heads])

    def test_f_pl_07_ac12_integration_kind_same_in_both(self) -> None:
        """증거 종류 칸 글자에 `테스트`가 들어 있어도 종류가 `통합 테스트`(메모)면 두 명령 모두 테스트 AC로 세지 않는다."""
        kind = "QA 시나리오 — 통합 테스트"
        ws = Workspace(self.root / "ws")
        spec = ws.design / "zz" / "F-ZZ-02.md"
        spec.write_text(SPEC_2.replace("| `F-ZZ-02-AC1` | 가 | 가 | QA 시나리오 |", f"| `F-ZZ-02-AC1` | 가 | 가 | {kind} |"),
                        encoding="utf-8")
        _, build_out, _ = ws.build(ws.ledger_file())
        self.assertEqual(row(build_out, "F-ZZ-02-AC1")[3:5], [kind, "-"])
        issue = ISSUE.replace("| `F-ZZ-01-AC4` | QA 시나리오 | 합성 |", f"| `F-ZZ-01-AC4` | {kind} | 합성 |")
        code, out, _ = self.unit(issue, f"4-x-1-{HEAD_A[:7]}.verify.log", LOG, heads=[("x", "!1", HEAD_A)])
        self.assertEqual(code, 1)
        self.assertNotIn("F-ZZ-01-AC4", out)
        self.assertEqual(sum(line.startswith("| `") for line in out.splitlines()), 4)

    def test_f_pl_07_ac13_unit_rows_provenance(self) -> None:
        issue = ISSUE.replace("| `F-ZZ-01-AC2` | 테스트 | 합성 |\n| `F-ZZ-01-AC3` | 테스트 + 구동 측정 | 합성 |\n", "")
        issue = issue.replace("| `F-ZZ-01-AC5` | 테스트 | 합성 |\n", "| `F-ZZ-01-AC6` | 테스트 | 합성 |\n")
        name = f"4-x-1-{HEAD_A[:7]}.verify.log"
        heads = [("x", "!1", HEAD_A)]
        code, out, _ = self.unit(issue, name, UNITTEST_SAMPLE, heads=heads)
        rows = [row_cells(line) for line in out.splitlines() if line.startswith("| `")]
        command = f"verify(x) @ {HEAD_A[:7]}"
        self.assertEqual(rows, [
            ["`F-PL-03-AC1`", "test_f_pl_03_ac1_all_test_acs_passed", HEAD_A, command, "1 / 0 / 0", "있음"],
            ["`F-ZZ-01-AC6`", "-", HEAD_A, command, "0 / 0 / 0", "없음"],
        ])
        self.assertEqual(code, 1)
        self.assertIn("| AC ID | 테스트 이름 | 기준 SHA | 재현 명령 | 결과 줄 | 결과 |", out)
        both = UNITTEST_SAMPLE + "\ntest_f_zz_01_ac6_ok (test_x.T.test_f_zz_01_ac6_ok) ... ok"
        self.assertEqual(self.unit(issue, name, both, heads=heads)[0], 0)
        for bad_name, bad_heads in ((f"4-x-1-{HEAD_B[:7]}.verify.log", heads), (name, [("x", "!1", HEAD_B)]),
                                    (name, [("y", "!1", HEAD_A)])):
            code, out, err = self.unit(issue, bad_name, both, heads=bad_heads)
            self.assertEqual(code, 1)
            results = [row_cells(line)[5] for line in out.splitlines() if line.startswith("| `")]
            self.assertEqual(results, ["미확인", "미확인"])
            self.assertIn("출처 안 묶임", err)
        merge_name = f"8-x-{SHA_D[:7]}.verify.log"
        code, out, _ = self.unit(issue, merge_name, both, sha=SHA_D, heads=heads, merges=[("!1", SHA_D)])
        self.assertEqual(code, 0)
        self.assertIn(f"| {SHA_D} | verify(x) @ {SHA_D[:7]} | 1 / 0 / 0 | 있음 |", out)

    def test_f_pl_07_ac14_missing_log_unconfirmed(self) -> None:
        code, out, err = self.unit(ISSUE, None, "", heads=[("x", "!1", HEAD_A)])
        self.assertEqual(code, 1)
        results = [row_cells(line)[5] for line in out.splitlines() if line.startswith("| `")]
        self.assertEqual(results, ["미확인"] * 4)
        self.assertIn("원출력 없음", err)

    def test_trace_unit_tests_format_errors_exit_2(self) -> None:
        self.assertEqual(self.unit("## 할 일\n", None, "", heads=[("x", "!1", HEAD_A)])[0], 2)
        self.assertEqual(self.unit(ISSUE, None, "", fmt=False)[0], 2)


def row_cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def run_trace_ac_ids(issue_path: str, log_path: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ac_ids.main(["--issue", issue_path, "--verify-log", log_path])
    return code, out.getvalue(), err.getvalue()


if __name__ == "__main__":
    unittest.main()
