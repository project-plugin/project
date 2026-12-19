"""AC ID 검사: 저장소 issue의 테스트 AC마다 통과한 테스트 결과 줄이 있는지 센다. 표준 라이브러리만 쓴다.

마일스톤 4단계와 merge 뒤 검증에서 실행자가 돌린다(손으로 돌리는 스크립트, git hook 아님).

    python <project>/harness/checks/ac_ids.py --issue <저장소 issue 본문 파일> --verify-log <verify 출력 파일>
    # issue만 검사 (저장소 issue를 올리기 전, F-PL-03 10.2): 완료 조건 표와 `해당 없음` 줄 규칙만 본다
    python <project>/harness/checks/ac_ids.py --issue <저장소 issue 본문 파일> --issue-only

- issue `## 완료 조건`의 첫 표(열 `AC ID`, `이 저장소의 증거`, `확인 방법`)에서 증거 종류에 `테스트`가 든 AC만 센다.
- `verify` 출력에서 pytest `-v`, unittest `-v`, Playwright `list` 결과 줄만 읽고,
  `test_<AC ID 소문자, -→_>` 이름(뒤가 숫자가 아님)으로 AC를 찾는다.
- exit 0 = 모든 테스트 AC에 통과 줄이 있고 실패 줄이 없다, 1 = 아닌 AC가 있다, 2 = 입력을 읽을 수 없거나 형식이 틀리다.
- 테스트 AC가 0개면 issue에 `AC ID 검사: 해당 없음 — <이유>` 줄이 있어야 exit 0이다.
- `--issue-only`: exit 0 = 형식 맞음(테스트 AC 목록 표, 또는 `해당 없음`), 2 = issue 형식 오류(문구는 전체 모드와 같다).
  exit 1은 쓰지 않는다. `--verify-log`를 함께 주면 exit 2.

Markdown 표 읽기, 입력 글자 읽기, issue 완료 조건 표 규칙은 `draft_gate.py`도 이 파일의 것을 쓴다.
Markdown 표 읽기와 입력 글자 읽기는 `scenario_ctrl.py`도 쓴다.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

PREFIX = "[ac-ids]"
LIMIT = f"{PREFIX} 이 검사는 테스트 이름과 결과 줄만 센다. 테스트가 AC를 제대로 재는지는 보지 않는다."
ISSUE_ONLY_LIMIT = f"{PREFIX} 이 검사는 issue 완료 조건 표의 형식만 본다. 테스트 결과 줄은 보지 않는다."

# ---------------------------------------------------------------- 입력 글자 (두 스크립트 공통)

ANSI = re.compile(r"\x1b\[[0-9;]*m")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
FENCE = re.compile(r"^\s*(```|~~~)")


class InputError(Exception):
    """입력을 읽을 수 없거나 형식이 틀림 (exit 2)."""


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize(text: str) -> str:
    """CRLF·CR을 LF로 바꾸고 ANSI 색 코드를 지운다."""
    return ANSI.sub("", text.replace("\r\n", "\n").replace("\r", "\n"))


def decode(data: bytes, utf16: bool = True) -> str:
    """UTF-8(BOM 허용)과 BOM이 있는 UTF-16만 받는다. `utf16=False`면 UTF-8만(F-PL-06 9.2 시나리오 파일)."""
    try:
        if utf16 and data.startswith((b"\xff\xfe", b"\xfe\xff")):
            text = data.decode("utf-16")
        else:
            text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        reason = "UTF-8도 BOM이 있는 UTF-16도 아닙니다" if utf16 else "UTF-8이 아닙니다"
        raise InputError(f"{reason}. UTF-8로 저장하세요") from exc
    return normalize(text)


def visible_lines(text: str) -> list[str]:
    """HTML 주석 안을 지운 줄 목록. 줄 번호는 원문과 같다."""
    return HTML_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text).split("\n")


def blank_fences(lines: list[str]) -> list[str]:
    """울타리 코드 블록(```·~~~) 줄과 그 안을 빈 줄로 바꾼다. 줄 번호는 그대로다."""
    out, fence = [], False
    for line in lines:
        is_fence = bool(FENCE.match(line))
        out.append("" if fence or is_fence else line)
        fence = fence != is_fence
    return out


# ---------------------------------------------------------------- Markdown 표 (두 스크립트 공통)

HEADING = re.compile(r"^#{1,6} ")
SEPARATOR = re.compile(r"^:?-+:?$")


@dataclass
class Table:
    rows: list[dict[str, str]]
    line_numbers: list[int]  # 1부터, 행마다
    end: int  # 표 다음 줄의 인덱스(0부터)


def split_cells(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def section_range(lines: list[str], heading: str) -> tuple[int, int] | None:
    """제목 줄이 정확히 `heading`인 절의 (첫 줄, 끝) 인덱스. 다음 제목(수준 무관)에서 끝난다."""
    for i, line in enumerate(lines):
        if line.rstrip() == heading:
            end = i + 1
            while end < len(lines) and not HEADING.match(lines[end]):
                end += 1
            return i + 1, end
    return None


def column_index(header: list[str], name: str) -> int | None:
    """머리 글자로 열을 찾는다. 칸 글자가 같거나 `<이름> (<설명>)`이면 그 열이다 (CP-12)."""
    for i, cell in enumerate(header):
        if cell == name or cell.startswith(name + " ("):
            return i
    return None


def first_table(lines: list[str], start: int, end: int, columns: list[str]) -> Table:
    """[start, end) 안의 첫 표를 열 이름으로 읽는다. 순서는 보지 않고 모르는 열은 무시한다 (CP-12)."""
    i = start
    while i < end and not lines[i].lstrip().startswith("|"):
        i += 1
    if i + 1 >= end or not lines[i + 1].lstrip().startswith("|"):
        raise InputError("표가 없습니다")
    header = split_cells(lines[i])
    if not all(SEPARATOR.match(c) for c in split_cells(lines[i + 1])):
        raise InputError(f"{i + 2}행: 표 머리 아래 구분 줄이 없습니다")
    index = {name: column_index(header, name) for name in columns}
    missing = [f"`{name}`" for name, found in index.items() if found is None]
    if missing:  # 빠진 열은 한 줄에 모두 적는다 (F-PL-03 3.1, AC35)
        raise InputError(f"{i + 1}행: 표에 열 {', '.join(missing)}이 없습니다")
    rows, numbers = [], []
    j = i + 2
    while j < end and lines[j].lstrip().startswith("|"):
        cells = split_cells(lines[j])
        rows.append({n: cells[k] if k < len(cells) else "" for n, k in index.items()})
        numbers.append(j + 1)
        j += 1
    return Table(rows, numbers, j)


def tables_with(lines: list[str], key: str, columns: list[str]) -> list[Table]:
    """머리에 `key` 열이 있는 모든 표를 `columns`로 읽는다(머리 글자로 찾음, CP-12). 형식이 틀리면 InputError."""
    found, i = [], 0
    while i < len(lines):
        if not lines[i].lstrip().startswith("|"):
            i += 1
        elif column_index(split_cells(lines[i]), key) is None:
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                i += 1
        else:
            found.append(first_table(lines, i, len(lines), columns))
            i = found[-1].end
    return found


def section_table(lines: list[str], heading: str, columns: list[str]) -> Table:
    found = section_range(lines, heading)
    if found is None:
        raise InputError(f"`{heading}` 절이 없습니다")
    try:
        return first_table(lines, found[0], found[1], columns)
    except InputError as exc:
        raise InputError(f"`{heading}` {exc}") from exc


# ---------------------------------------------------------------- issue 완료 조건 표 (두 스크립트 공통, CP-8)

AC_ID = r"F-[A-Z]{2,4}-\d{2,}-AC\d+"
AC_ID_CELL = re.compile(rf"^`({AC_ID})`$")
KINDS = ("테스트", "구동 측정", "QA 시나리오")
ISSUE_HEADING = "## 완료 조건"
ISSUE_COLUMNS = ["AC ID", "이 저장소의 증거", "확인 방법"]
NOT_APPLICABLE = re.compile(r"^(?:[-*] )?AC ID 검사: 해당 없음(.*)$")
PLACEHOLDER = re.compile(r"^<[^<>]*>$")


@dataclass
class AcRow:
    ac_id: str  # "-"이면 기능 ID 없는 조건 행
    kinds: list[str]
    line: int
    method: str = ""  # 확인 방법 칸


@dataclass
class IssueTable:
    rows: list[AcRow] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    @property
    def ac_ids(self) -> list[str]:
        return [r.ac_id for r in self.rows if r.ac_id != "-"]


def parse_kinds(cell: str) -> list[str] | None:
    """`<종류>[ + <종류>…][ — <메모>]`. 틀리면 None."""
    kinds = cell.split(" — ", 1)[0].split(" + ")
    return kinds if all(k in KINDS for k in kinds) else None


def check_row(row: dict[str, str], line: int, seen: set[str]) -> tuple[AcRow | None, list[str]]:
    problems = []
    cell = row["AC ID"]
    match = AC_ID_CELL.match(cell)
    ac_id = match.group(1) if match else ("-" if cell == "-" else "")
    if not ac_id:
        problems.append(f"{line}행: AC ID 칸은 백틱으로 감싼 AC ID 하나 또는 `-`입니다. "
            f"형식 `F-<영역>-<번호>-AC<n>`, 예 `F-AB-01-AC1` (`{cell}`)")
    elif ac_id != "-" and ac_id in seen:
        problems.append(f"{line}행: `{ac_id}`가 두 행에 있습니다")
    kinds = parse_kinds(row["이 저장소의 증거"])
    if kinds is None:
        problems.append(
            f"{line}행: 증거 칸은 `테스트` / `구동 측정` / `QA 시나리오`를 ` + `로 잇고 메모는 ` — ` 뒤에 씁니다"
        )
    if ac_id == "-" and not row["확인 방법"]:
        problems.append(f"{line}행: `-` 행은 확인 방법 칸을 채웁니다")
    if problems:
        return None, problems
    seen.add(ac_id)
    return AcRow(ac_id, kinds or [], line, row["확인 방법"]), []


def parse_issue_table(text: str) -> IssueTable:
    """issue 본문의 `## 완료 조건` 첫 표 (F-PL-03 3.2.2)."""
    result = IssueTable()
    if not text.strip():
        result.problems.append("빈 파일입니다")
        return result
    try:
        table = section_table(visible_lines(text), ISSUE_HEADING, ISSUE_COLUMNS)
    except InputError as exc:
        result.problems.append(str(exc))
        return result
    if not table.rows:
        result.problems.append(f"`{ISSUE_HEADING}` 표에 행이 없습니다")
    seen: set[str] = set()
    for row, line in zip(table.rows, table.line_numbers):
        ac_row, problems = check_row(row, line, seen)
        result.problems.extend(problems)
        if ac_row:
            result.rows.append(ac_row)
    return result


def not_applicable(text: str) -> tuple[str | None, str | None]:
    """(`해당 없음` 이유, 문제). 줄이 없으면 (None, None)."""
    for number, line in enumerate(visible_lines(text), 1):
        match = NOT_APPLICABLE.match(line.strip())
        if not match:
            continue
        rest = match.group(1)
        reason = rest[3:].strip() if rest.startswith(" — ") else ""
        if not reason or PLACEHOLDER.match(reason):
            return None, f"{number}행: `AC ID 검사: 해당 없음 — <이유>` 줄에 이유가 없습니다"
        return reason, None
    return None, None


# ---------------------------------------------------------------- verify 출력의 결과 줄 (CP-7)

PASS, FAIL, EXCLUDED = "pass", "fail", "excluded"
PYTEST_RESULTS = {"PASSED": PASS, "FAILED": FAIL, "ERROR": FAIL, "SKIPPED": EXCLUDED, "XFAIL": EXCLUDED, "XPASS": EXCLUDED}
_PYTEST_WORD = "|".join(PYTEST_RESULTS)
PYTEST_LINE = re.compile(rf"^\S+::.*? ({_PYTEST_WORD})(?: \(.*\))?(?: +\[ *\d+%\])?\s*$")
PYTEST_SUMMARY = re.compile(rf"^({_PYTEST_WORD}) \S+::\S")
UNITTEST_HEAD = re.compile(r"^\w+ \([\w.]+\)(?: \.\.\. (.*))?$")
UNITTEST_TAIL = re.compile(r" \.\.\. (.*)$")
PLAYWRIGHT_LINE = re.compile(r"^\s*(✓|ok|✘|x|-)\s+\d+\s+(?:\[[^\]]*\]\s+›\s+)?\S+:\d+:\d+\s+›\s+.+$")
PLAYWRIGHT_RESULTS = {"✓": PASS, "ok": PASS, "✘": FAIL, "x": FAIL, "-": EXCLUDED}
TEST_NAME = re.compile(r"(?<![A-Za-z0-9_])test_f_([a-z]{2,4})_(\d{2,})_ac(\d+)(?!\d)")


@dataclass
class ResultLine:
    fmt: str  # pytest / unittest / playwright
    outcome: str
    text: str


def unittest_outcome(word: str) -> str | None:
    word = word.strip()
    if word == "ok":
        return PASS
    if word in ("FAIL", "ERROR"):
        return FAIL
    if word.startswith("skipped") or word in ("expected failure", "unexpected success"):
        return EXCLUDED
    return None


def match_line(lines: list[str], i: int) -> ResultLine | None:
    line = lines[i]
    for pattern in (PYTEST_LINE, PYTEST_SUMMARY):
        m = pattern.match(line)
        if m:
            return ResultLine("pytest", PYTEST_RESULTS[m.group(1)], line)
    m = UNITTEST_HEAD.match(line)
    if m:
        tail = m.group(1)
        if tail is None and i + 1 < len(lines):
            nxt = UNITTEST_TAIL.search(lines[i + 1])  # docstring이 있는 두 줄 형식
            tail = nxt.group(1) if nxt else None
        outcome = unittest_outcome(tail) if tail is not None else None
        return ResultLine("unittest", outcome, line) if outcome else None
    m = PLAYWRIGHT_LINE.match(line)
    if m:
        return ResultLine("playwright", PLAYWRIGHT_RESULTS[m.group(1)], line)
    return None


def result_lines(text: str) -> list[ResultLine]:
    lines = text.split("\n")
    return [r for r in (match_line(lines, i) for i in range(len(lines))) if r]


def name_key(ac_id: str) -> str:
    return ac_id.lower().replace("-", "_")


def line_keys(text: str) -> dict[str, str]:
    """결과 줄에 든 AC (키 → AC ID). 같은 AC가 두 번 나와도 하나."""
    found = {}
    for m in TEST_NAME.finditer(text):
        area, number, n = m.groups()
        found[f"f_{area}_{number}_ac{n}"] = f"F-{area.upper()}-{number}-AC{n}"
    return found


# ---------------------------------------------------------------- 판정

@dataclass
class Count:
    passed: int = 0
    failed: int = 0
    excluded: int = 0

    @property
    def verdict(self) -> str:
        if self.failed:
            return "실패"
        return "있음" if self.passed else "없음"


def count_results(counted: list[str], listed: list[str], results: list[ResultLine]) -> tuple[list[Count], dict[str, int]]:
    """(센 AC별 건수, 목록 밖 AC별 줄 수). 목록 밖은 issue 표 어디에도 없는 AC다."""
    keys = [name_key(a) for a in counted]
    # 목록에는 있지만 이번 집계에서 뺀 AC도 있다. 이 항목을 명세 밖 테스트로 잘못 보고하지 않도록 구분한다.
    listed_keys = {name_key(a) for a in listed}
    counts = {k: Count() for k in keys}
    outside: dict[str, int] = {}
    for result in results:
        for key, ac_id in line_keys(result.text).items():
            if key in counts:
                c = counts[key]
                c.passed += result.outcome == PASS
                c.failed += result.outcome == FAIL
                c.excluded += result.outcome == EXCLUDED
            elif key not in listed_keys:
                outside[ac_id] = outside.get(ac_id, 0) + 1
    return [counts[k] for k in keys], outside


# ---------------------------------------------------------------- 실행

@dataclass
class Inputs:
    issue: bytes | None
    log: bytes | None
    problems: list[str] = field(default_factory=list)


def read_inputs(issue_path: str | None, log_path: str | None, issue_only: bool = False) -> Inputs:
    inputs = Inputs(None, None)
    wanted = (("--issue", issue_path, "issue"),) + (() if issue_only else (("--verify-log", log_path, "log"),))
    for label, path, attr in wanted:
        if not path:
            inputs.problems.append(f"{label} 인자가 없습니다")
            continue
        try:
            setattr(inputs, attr, Path(path).read_bytes())
        except OSError:
            inputs.problems.append(f"{label} 파일을 읽을 수 없습니다")
    return inputs


def decoded(data: bytes | None, label: str, problems: list[str]) -> str | None:
    if data is None:
        return None
    try:
        return decode(data)
    except InputError as exc:
        problems.append(f"{label}: {exc}")
        return None


def header_line(issue: bytes | None, log: bytes | None) -> str:
    """stdout 머리: 두 입력의 sha256 (읽지 못한 입력은 `없음`)."""
    return (f"{PREFIX} issue sha256 {sha256_hex(issue) if issue is not None else '없음'}"
            f" / verify 출력 sha256 {sha256_hex(log) if log is not None else '없음'}")


def issue_header(issue: bytes | None) -> str:
    """`--issue-only` stdout 머리: issue sha256 (읽지 못하면 `없음`)."""
    return f"{PREFIX} issue sha256 {sha256_hex(issue) if issue is not None else '없음'}"


def argv_value(argv: list[str], flag: str) -> str | None:
    """인자 목록에서 `flag`의 첫 값 (`--x v`, `--x=v`). 인자 오류 때 머리 줄을 찍으려고 쓴다."""
    for i, arg in enumerate(argv):
        if arg == flag and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith(flag + "="):
            return arg[len(flag) + 1:]
    return None


def read_or_none(path: str | None) -> bytes | None:
    if not path:
        return None
    try:
        return Path(path).read_bytes()
    except OSError:
        return None


@dataclass
class IssueCheck:
    table: IssueTable
    counted: list[AcRow]  # 센 행(테스트 AC)
    reason: str | None  # `해당 없음` 이유
    problems: list[str]


def check_issue(issue_text: str | None, problems: list[str]) -> IssueCheck:
    """3.2.2 AC 목록 읽기와 `해당 없음` 줄 규칙. 문제는 `problems`에 더한다(전체 모드와 issue만 모드가 같은 문구)."""
    table = parse_issue_table(issue_text) if issue_text is not None else IssueTable()
    problems.extend(f"issue {p}" for p in table.problems)
    counted = [r for r in table.rows if r.ac_id != "-" and "테스트" in r.kinds]
    reason, na_problem = not_applicable(issue_text or "")
    if na_problem:
        problems.append(f"issue {na_problem}")
    if reason is not None and counted:
        problems.append("issue: 테스트 AC가 있는데 `AC ID 검사: 해당 없음` 줄이 있습니다")
    if issue_text is not None and not table.problems and not counted and reason is None:
        problems.append("issue: 테스트 AC가 0개입니다. 없으면 `AC ID 검사: 해당 없음 — <이유>` 줄을 둡니다")
    return IssueCheck(table, counted, reason, problems)


def evaluate(inputs: Inputs) -> tuple[int, list[str]]:
    """stdout 줄과 exit code. 입출력 없이 바이트만 본다."""
    out = [header_line(inputs.issue, inputs.log)]
    problems = list(inputs.problems)
    issue_text = decoded(inputs.issue, "issue", problems)
    check = check_issue(issue_text, problems)
    if issue_text is not None and not problems and check.reason is not None and not check.counted:
        return 0, out + [f"{PREFIX} 결과: 해당 없음 — {check.reason}", LIMIT]
    counted = [r.ac_id for r in check.counted]
    return judge(out, problems, decoded(inputs.log, "verify 출력", problems), check.table, counted)


def evaluate_issue_only(inputs: Inputs) -> tuple[int, list[str]]:
    """`--issue-only` (F-PL-03 10.2): exit 0 / 2만 쓴다."""
    out = [issue_header(inputs.issue)]
    problems = list(inputs.problems)
    check = check_issue(decoded(inputs.issue, "issue", problems), problems)
    if problems:
        out += [f"{PREFIX} 입력 오류: {p}" for p in problems]
        return 2, out + [f"{PREFIX} 결과: 입력 오류 {len(problems)}건", ISSUE_ONLY_LIMIT]
    if not check.counted:
        return 0, out + [f"{PREFIX} 결과: 해당 없음 — {check.reason}", ISSUE_ONLY_LIMIT]
    out += ["| AC ID | 확인 방법 |", "| --- | --- |"]
    out += [f"| `{r.ac_id}` | {r.method} |" for r in check.counted]
    return 0, out + [f"{PREFIX} 결과: 형식 맞음 — 테스트 AC {len(check.counted)}개", ISSUE_ONLY_LIMIT]


def judge(out: list[str], problems: list[str], log_text: str | None, table: IssueTable, counted: list[str]) -> tuple[int, list[str]]:
    results = result_lines(log_text) if log_text is not None else []
    if log_text is not None:
        by_fmt = {f: sum(r.fmt == f for r in results) for f in ("pytest", "unittest", "playwright")}
        out.append(
            f"{PREFIX} 결과 줄 {len(results)}개 "
            f"(pytest {by_fmt['pytest']}, unittest {by_fmt['unittest']}, playwright {by_fmt['playwright']})"
        )
        if not results:
            problems.append(
                "verify 출력: 결과 줄이 없습니다. verify가 테스트마다 이름과 결과를 한 줄씩 찍는지, "
                "verify 앞 단계(lint) 실패로 테스트가 안 돌았는지 확인하세요"
            )
    if problems:
        out += [f"{PREFIX} 입력 오류: {p}" for p in problems]
        return 2, out + [f"{PREFIX} 결과: 입력 오류 {len(problems)}건", LIMIT]
    counts, outside = count_results(counted, table.ac_ids, results)
    out += ["| AC ID | 통과 | 실패 | 뺀 것 | 결과 |", "| --- | --- | --- | --- | --- |"]
    out += [f"| `{a}` | {c.passed} | {c.failed} | {c.excluded} | {c.verdict} |" for a, c in zip(counted, counts)]
    if outside:
        out.append(f"{PREFIX} 목록 밖 AC 테스트: " + ", ".join(f"`{a}` {n}줄" for a, n in outside.items()))
    missing = sum(c.verdict == "없음" for c in counts)
    failed = sum(c.verdict == "실패" for c in counts)
    if missing or failed:
        out.append(f"{PREFIX} 결과: 실패 — 없음 {missing}, 실패 {failed} / 테스트 AC {len(counted)}개")
        return 1, out + [LIMIT]
    return 0, out + [f"{PREFIX} 결과: 통과 — 테스트 AC {len(counted)}개", LIMIT]


def harness_version() -> str:
    """실행 중인 harness의 project HEAD 40자. `harness/` 아래 커밋 안 된 수정이 있으면 `(+수정)`."""
    harness_dir = Path(__file__).resolve().parent.parent
    try:
        head = subprocess.run(["git", "-C", str(harness_dir), "rev-parse", "HEAD"],
                              capture_output=True, text=True, encoding="utf-8")
        status = subprocess.run(["git", "-C", str(harness_dir), "status", "--porcelain", "--", "."],
                                capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return "알 수 없음"
    sha = head.stdout.strip()
    if head.returncode != 0 or not re.fullmatch(r"[0-9a-f]{40}", sha):
        return "알 수 없음"
    return sha + (" (+수정)" if status.returncode == 0 and status.stdout.strip() else "")


class _Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None) -> None:
        if getattr(namespace, self.dest) is not None:
            parser.error(f"{option_string}는 하나만 받습니다(닫는 issue마다 따로 돌립니다)")
        setattr(namespace, self.dest, values)


class _Parser(argparse.ArgumentParser):
    header: str | None = None  # 인자 오류 때도 읽을 수 있는 입력의 sha256 머리 줄을 먼저 찍는다
    limit: str = LIMIT

    def error(self, message: str) -> None:  # 인자 오류도 exit 2와 한계 문장으로 끝낸다
        if self.header:
            print(self.header)
        print(f"{PREFIX} 입력 오류: {message}")
        print(f"{PREFIX} 결과: 입력 오류 1건")
        print(self.limit)
        sys.exit(2)


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(description=__doc__.splitlines()[0])
    parser.add_argument("--issue", action=_Once, help="저장소 issue 본문 파일 (하나)")
    parser.add_argument("--verify-log", action=_Once, help="verify 원출력 파일 (stdout+stderr, UTF-8)")
    parser.add_argument("--issue-only", action="store_true", help="issue 완료 조건 표 형식만 본다 (--verify-log 없이)")
    given = sys.argv[1:] if argv is None else argv
    issue_bytes = read_or_none(argv_value(given, "--issue"))
    if "--issue-only" in given:
        parser.header, parser.limit = issue_header(issue_bytes), ISSUE_ONLY_LIMIT
    else:
        parser.header = header_line(issue_bytes, read_or_none(argv_value(given, "--verify-log")))
    args = parser.parse_args(argv)
    if args.issue_only and args.verify_log is not None:
        parser.error("--issue-only는 --verify-log를 받지 않습니다")
    if args.issue_only:
        print(f"{PREFIX} issue {args.issue} / issue만 검사 / harness {harness_version()}", file=sys.stderr)
        code, out = evaluate_issue_only(read_inputs(args.issue, None, issue_only=True))
    else:
        print(f"{PREFIX} issue {args.issue} / verify 출력 {args.verify_log} / harness {harness_version()}",
              file=sys.stderr)
        code, out = evaluate(read_inputs(args.issue, args.verify_log))
    print("\n".join(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
