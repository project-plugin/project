"""추적표 만들기: 기능 명세·QA 시나리오·원장·merge commit을 이어 AC마다 한 행을 만든다 (F-PL-07 3.5·3.6).

손으로 돌리는 스크립트(git hook·CI 아님). 표준 라이브러리만 쓰고 외부 프로그램은 `git`만 부른다.

    python <project>/harness/checks/trace.py build --design <[docs] design> --ledger <원장 본문 파일>... \
        [--clone <저장소 이름>=<로컬 clone>...] [--out <traceability.md>] [--check]
    python <project>/harness/checks/trace.py unit-tests --issue <issue 본문> --verify-log <원출력> \
        --sha <40자> --repo <저장소 이름> --ledger <원장 본문 파일>

- `build`: 9단계에 지워지지 않는 입력만 읽는다(명세, `<기능 ID>-qa.md`, 원장 본문, merge commit). 실행 폴더는 읽지 않는다.
  exit 0 = 표를 만듦(`--out`이면 표지 사이를 고침), 2 = 입력을 읽을 수 없음·형식 2 원장 필수 절·열 없음·같은 명세에 같은 AC ID 두 행.
  `--check`: 0 = 만든 표와 파일 표지 사이가 같음, 1 = 다름(다른 첫 행을 찍음), 2 = 위 + 표지 줄 없음.
- `unit-tests`: 단위 테스트 결과 행. 셈은 `ac_ids.py` 함수를 그대로 쓴다.
  exit 0 = 모든 행 `있음`, 1 = `없음`·`실패`·`미확인` 행이 있음(원출력 없음·출처 안 묶임 포함), 2 = issue 표·원장 형식 오류.
- 이 표는 ID를 잇기만 한다. 테스트가 AC를 제대로 재는지는 보지 않는다.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

PREFIX = "[trace]"
LIMIT = f"{PREFIX} 이 표는 ID를 잇기만 한다. 테스트가 AC를 제대로 재는지는 보지 않는다."

# CP-14: 산출물 문서 종류·위치. 명세는 `<design>/<영역>/F-<영역>-<번호>.md`, 정의서는 `<design>/deliverables/requirements.md`.
SPEC_NAME = re.compile(r"^(F-[A-Z]{2,4}-\d{2,})\.md$")
REQUIREMENTS = Path("deliverables") / "requirements.md"
REQ_ID = re.compile(r"REQ-\d{3}")
NOT_FILLED = "채우지 않음"

# CP-15: 추적표 입력·칸. 통합 테스트 칸은 이번 판에서 늘 빈 칸이다.
HEADER = ["요구사항 ID", "기능 ID", "AC ID", "증거 종류", "테스트 이름", "QA 시나리오", "판정", "판정 head", "통합 테스트"]
UNIT_HEADER = ["AC ID", "테스트 이름", "기준 SHA", "재현 명령", "결과 줄", "결과"]
TEST_GREP = r"test_f_[a-z]{2,4}_[0-9]{2,}_ac[0-9]+[A-Za-z0-9_]*"
BEGIN, END = "<!-- trace:begin -->", "<!-- trace:end -->"

QA_HEADING = re.compile(r"^### S(\d+) — (.*)$")
QA_SECTION = "## 6. QA 시나리오"
AC_REF = re.compile(r"(?<![A-Za-z0-9-])(?:(F-[A-Z]{2,4}-\d{2,})[- ])?AC(\d+)(?:~AC(\d+))?(?!\d)")
SCENARIO_CELL = re.compile(r"^S?(\d+)$")

# CP-12: 원장 본문 형식 2에서 읽는 절. 열은 이름으로 찾는다.
MERGE_HEADING = "### merge 뒤 검증"
WORK_READ = ["저장소 issue", "MR"]
JUDGE_READ = ["AC ID", "판정", "판정한 head SHA"]
MERGE_READ = ["MR", "merge commit SHA"]
HEADS_READ = ["저장소", "MR", "판정한 head"]
SHA40 = re.compile(r"^[0-9a-f]{40}$")
LOG_STAGE4 = re.compile(r"^4-.+-\d+-([0-9a-f]{7})\.verify\.log$")
LOG_STAGE8 = re.compile(r"^8-.+-([0-9a-f]{7})\.verify\.log$")


class TraceError(Exception):
    """입력을 읽을 수 없거나 형식이 틀림 (exit 2)."""


def _lib():
    """표·입력 글자 읽기와 결과 세기는 `ac_ids.py`의 것을 쓴다(최상위 import는 표준 라이브러리만)."""
    import ac_ids

    return ac_ids


def _gate():
    """원장 형식 줄·판정 표 읽기는 `draft_gate.py`의 것을 쓴다. `read_board` 전체는 쓰지 않는다."""
    import draft_gate

    return draft_gate


# ---------------------------------------------------------------- 입력 글자와 표

def read_text(path: Path, label: str) -> str:
    lib = _lib()
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise TraceError(f"{label} 파일을 읽을 수 없습니다: {path}") from exc
    try:
        return lib.decode(data)
    except lib.InputError as exc:
        raise TraceError(f"{label} {path}: {exc}") from exc


def is_row(line: str) -> bool:
    return line.lstrip().startswith("|")


def is_separator(line: str) -> bool:
    lib = _lib()
    return is_row(line) and all(lib.SEPARATOR.match(c) for c in lib.split_cells(line))


def tables(lines: list[str]) -> list[tuple[list[str], list[tuple[int, list[str]]]]]:
    """모든 Markdown 표: (머리 칸, [(줄 번호, 칸)…]). 머리 다음 줄이 구분 줄인 것만 표다."""
    split_cells = _lib().split_cells
    found, i = [], 0
    while i + 1 < len(lines):
        if is_row(lines[i]) and (i == 0 or not is_row(lines[i - 1])) and is_separator(lines[i + 1]):
            j, rows = i + 2, []
            while j < len(lines) and is_row(lines[j]):
                rows.append((j + 1, split_cells(lines[j])))
                j += 1
            found.append((split_cells(lines[i]), rows))
            i = j
        else:
            i += 1
    return found


def plain(text: str) -> str:
    """칸 값의 앞뒤 공백·백틱을 벗긴다(SHA·저장소·REQ 칸 공통)."""
    return text.strip().strip("`")


def counts_as_test(kinds: list[str] | None) -> bool:
    """증거 종류에 `테스트`가 있나. 종류 나누기는 `ac_ids.parse_kinds`, build·unit-tests가 이 함수 하나를 쓴다."""
    return bool(kinds) and "테스트" in kinds


def cell(cells: list[str], index: int) -> str:
    return cells[index] if index < len(cells) else ""


def columns(header: list[str], names: list[str]) -> list[int] | None:
    index = [_lib().column_index(header, n) for n in names]
    return None if None in index else index


# ---------------------------------------------------------------- 기능 명세와 QA 시나리오

@dataclass
class AcEntry:
    feature: str
    ac_id: str
    kinds: str
    reqs: str
    scenarios: set[tuple[str, int]] = field(default_factory=set)  # (시나리오가 있는 기능 ID, 번호)

    @property
    def has_test(self) -> bool:
        return counts_as_test(_lib().parse_kinds(self.kinds))


def feature_key(feature: str) -> tuple[str, int]:
    _, area, number = feature.split("-")
    return area, int(number)


def ac_number(ac_id: str) -> int:
    return int(ac_id.rsplit("-AC", 1)[1])


def spec_files(design: Path) -> list[tuple[str, Path]]:
    if not design.is_dir():
        raise TraceError(f"--design 폴더를 읽을 수 없습니다: {design}")
    found = [(m.group(1), p) for p in design.glob("*/*.md") if (m := SPEC_NAME.match(p.name))]
    return sorted(found, key=lambda f: (feature_key(f[0]), str(f[1])))


def requirement_cell(text: str) -> str:
    """첫 `##` 전, HTML 주석 밖의 `- 요구사항:` 줄. 없거나 `채우지 않음`이면 `-`."""
    for line in _lib().visible_lines(text):
        if line.startswith("## "):
            break
        if line.startswith("- 요구사항:"):
            value = line.split(":", 1)[1].strip()
            ids = list(dict.fromkeys(REQ_ID.findall(value)))
            return ", ".join(ids) if ids and not value.startswith(NOT_FILLED) else "-"
    return "-"


def ac_rows(lines: list[str], path: Path) -> list[tuple[str, str]]:
    """`AC ID`·`증거 종류` 열이 있는 모든 표(개정 절 포함)의 (AC ID, 증거 종류)."""
    ac_cell = _lib().AC_ID_CELL
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for header, rows in tables(lines):
        index = columns(header, ["AC ID", "증거 종류"])
        if index is None:
            continue
        for number, cells in rows:
            match = ac_cell.match(cell(cells, index[0]))
            if not match:
                continue
            if match.group(1) in seen:
                raise TraceError(f"{path}:{number}: 같은 명세에 `{match.group(1)}` 행이 둘 있습니다")
            seen.add(match.group(1))
            found.append((match.group(1), cell(cells, index[1])))
    return found


def ac_refs(text: str, own: str) -> list[str]:
    """`F-XX-01-AC1`, `F-XX-01 AC1`, `AC1`(이 파일의 기능), `AC2~AC4`(펼침)."""
    found = []
    for match in AC_REF.finditer(text):
        feature = match.group(1) or own
        first = int(match.group(2))
        last = int(match.group(3) or first)
        found += [f"{feature}-AC{n}" for n in range(first, last + 1)]
    return found


def qa_file_refs(feature: str, path: Path, notes: list[str]) -> list[tuple[str, int]]:
    """`<기능 ID>-qa.md`의 `### S<n> — ` 제목. 못 읽은 제목은 stderr에 줄 번호."""
    if not path.is_file():
        return []
    found = []
    for number, line in enumerate(read_text(path, "QA 시나리오").split("\n"), 1):
        match = QA_HEADING.match(line)
        if not match:
            continue
        refs = ac_refs(match.group(2), feature)
        if not refs:
            notes.append(f"{path}:{number}: 시나리오 제목에서 AC를 읽지 못했습니다")
        found += [(ac_id, int(match.group(1))) for ac_id in refs]
    return found


def spec_qa_refs(feature: str, lines: list[str]) -> list[tuple[str, int]]:
    """명세 `## 6. QA 시나리오` 표의 `#`·`다루는 AC ID`."""
    span = _lib().section_range(lines, QA_SECTION)
    if span is None:
        return []
    found = []
    for header, rows in tables(lines[span[0]:span[1]]):
        index = columns(header, ["#", "다루는 AC ID"])
        if index is None:
            continue
        for _, cells in rows:
            match = SCENARIO_CELL.match(cell(cells, index[0]))
            if match:
                found += [(a, int(match.group(1))) for a in ac_refs(cell(cells, index[1]), feature)]
    return found


def read_specs(design: Path, notes: list[str]) -> tuple[list[AcEntry], dict[str, set[tuple[str, int]]]]:
    entries: list[AcEntry] = []
    scenarios: dict[str, set[tuple[str, int]]] = {}
    for feature, path in spec_files(design):
        text = read_text(path, "기능 명세")
        lines = text.split("\n")
        reqs = requirement_cell(text)
        entries += [AcEntry(feature, a, k, reqs) for a, k in ac_rows(lines, path)]
        refs = qa_file_refs(feature, path.with_name(f"{feature}-qa.md"), notes) + spec_qa_refs(feature, lines)
        for ac_id, n in refs:
            scenarios.setdefault(ac_id, set()).add((feature, n))
    return entries, scenarios


def scenario_cell(entry: AcEntry) -> str:
    """`S<n>`(다른 기능 파일이면 `<기능 ID> S<n>`). 이 기능 것 먼저, 번호 순."""
    order = sorted(entry.scenarios, key=lambda s: (s[0] != entry.feature, s[0], s[1]))
    cells = [f"S{n}" if f == entry.feature else f"{f} S{n}" for f, n in order]
    return ", ".join(cells) or "-"


def requirement_ids(design: Path, notes: list[str]) -> list[str] | None:
    """요구사항 정의서의 유효 REQ. 정의서가 없으면 None."""
    path = design / REQUIREMENTS
    if not path.is_file():
        notes.append("요구사항 정의서 없음")
        return None
    for header, rows in tables(read_text(path, "요구사항 정의서").split("\n")):
        index = columns(header, ["요구사항 ID", "상태"])
        if index is not None:
            return [plain(cell(c, index[0])) for _, c in rows if cell(c, index[1]) == "유효"]
    raise TraceError(f"{path}: `요구사항 ID`·`상태` 열이 있는 표가 없습니다")


# ---------------------------------------------------------------- 원장 (CP-12 읽는 쪽)

@dataclass
class LedgerInfo:
    path: str
    order: tuple[str, int]  # (`갱신:` 값, 인자 순서). 늦은 것이 뒤
    verdicts: dict[str, dict]
    mr_repos: dict[str, set[str]]
    merges: list[tuple[str, str]]
    heads: list[dict] = field(default_factory=list)


def need_table(lines: list[str], heading: str, names: list[str], path: str):
    lib = _lib()
    try:
        return lib.section_table(lines, heading, names)
    except lib.InputError as exc:
        raise TraceError(f"원장 {path}: {exc}") from exc


def updated(lines: list[str]) -> str:
    return next((line[len("갱신:"):].strip() for line in lines if line.startswith("갱신:")), "")


def mr_repos(rows: list[dict], repo_key: str) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for row in rows:
        repo = plain(row[repo_key]).split("#", 1)[0]
        if row["MR"].startswith("!") and repo:
            found.setdefault(row["MR"], set()).add(repo)
    return found


def merge_rows(lines: list[str], path: str) -> list[tuple[str, str]]:
    """`### merge 뒤 검증` 표. 절이 없으면 exit 2, 행 0개(또는 표 없음)는 정상."""
    lib = _lib()
    span = lib.section_range(lines, MERGE_HEADING)
    if span is None:
        raise TraceError(f"원장 {path}: `{MERGE_HEADING}` 절이 없습니다")
    if not any(is_row(line) for line in lines[span[0]:span[1]]):
        return []
    try:
        table = lib.first_table(lines, span[0], span[1], MERGE_READ)
    except lib.InputError as exc:
        raise TraceError(f"원장 {path}: `{MERGE_HEADING}` {exc}") from exc
    return [(r["MR"], plain(r["merge commit SHA"])) for r in table.rows]


def load_ledger(path: str, index: int, notes: list[str], with_heads: bool = False) -> LedgerInfo | None:
    """형식 2 원장. 형식 2가 아니면 None(stderr에 적고 판정에 안 씀)."""
    gate = _gate()
    text = read_text(Path(path), "--ledger")
    ledger = gate.read_ledger({"description": text, "project": path, "iid": ""})
    if ledger.fmt != 2:
        notes.append(f"형식 밖 원장 무시: {path}")
        return None
    work = need_table(ledger.lines, gate.WORK_HEADING, WORK_READ, path)
    need_table(ledger.lines, gate.JUDGE_HEADING, JUDGE_READ, path)
    heads = need_table(ledger.lines, gate.MR_HEADING, HEADS_READ, path).rows if with_heads else []
    board = gate.Board(ledger)
    gate.read_verdicts(board)
    notes.extend(f"원장 {path}: {p}" for p in board.problems)
    repos = mr_repos(work.rows, "저장소 issue")
    for mr, names in mr_repos(heads, "저장소").items():
        repos.setdefault(mr, set()).update(names)
    return LedgerInfo(path, (updated(ledger.lines), index), board.verdicts, repos,
                      merge_rows(ledger.lines, path), heads)


def load_ledgers(paths: list[str], notes: list[str]) -> list[LedgerInfo]:
    found = [info for i, p in enumerate(paths) if (info := load_ledger(p, i, notes))]
    return sorted(found, key=lambda info: info.order)


def owner(ledgers: list[LedgerInfo], ac_id: str) -> LedgerInfo | None:
    """판정 표에 그 AC가 있는 원장 중 `갱신:`이 가장 늦은 것."""
    return next((info for info in reversed(ledgers) if ac_id in info.verdicts), None)


# ---------------------------------------------------------------- merge commit의 테스트 이름

def grep_names(clone: str | None, sha: str, cache: dict) -> list[str] | None:
    """None = 읽지 못함(clone 없음, SHA 형식, git 실패)."""
    if not clone or not SHA40.match(sha):
        return None
    if (clone, sha) not in cache:
        try:
            run = subprocess.run(["git", "-C", clone, "grep", "-h", "-o", "-E", TEST_GREP, sha, "--"],
                                 capture_output=True, text=True, encoding="utf-8")
            cache[(clone, sha)] = run.stdout.split() if run.returncode in (0, 1) else None
        except OSError:
            cache[(clone, sha)] = None
    return cache[(clone, sha)]


def merge_names(info: LedgerInfo, clones: dict[str, str], cache: dict) -> list[str] | None:
    """원장 merge 뒤 검증 행의 merge commit에 든 테스트 이름. 하나라도 못 읽으면 None."""
    names: list[str] = []
    read = False
    for mr, sha in info.merges:
        for repo in sorted(info.mr_repos.get(mr, ())):
            got = grep_names(clones.get(repo), sha, cache)
            if got is None:
                return None
            names += got
            read = True
    return names if read else None


def test_cell(entry: AcEntry, info: LedgerInfo | None, clones: dict[str, str], cache: dict) -> str:
    """info = 테스트 이름을 읽는 원장(판정 행과 무관하게 `갱신:`이 가장 늦은 형식 2 원장)."""
    if not entry.has_test:
        return "-"
    names = merge_names(info, clones, cache) if info else None
    if names is None:
        return "미확인"
    pattern = re.compile(rf"test_{_lib().name_key(entry.ac_id)}(?!\d)")
    found = sorted({n for n in names if pattern.match(n)})
    return ", ".join(found) or "없음"


def verdict_cells(info: LedgerInfo | None, ac_id: str) -> tuple[str, str]:
    row = info.verdicts.get(ac_id) if info else None
    if row is None:
        return "미확인", "-"
    heads = [plain(s)[:7] for s in row["판정한 head SHA"].split(", ") if plain(s)]
    return row["판정"], ", ".join(heads) or "-"


# ---------------------------------------------------------------- build

def render(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def parse_clones(values: list[str]) -> dict[str, str]:
    clones = {}
    for value in values:
        name, sep, path = value.partition("=")
        if not sep or not name or not path:
            raise TraceError(f"--clone은 `<저장소 이름>=<로컬 clone>`입니다 (`{value}`)")
        clones[name] = path
    return clones


def build_block(args: argparse.Namespace, notes: list[str]) -> list[str]:
    design = Path(args.design)
    entries, scenarios = read_specs(design, notes)
    valid = requirement_ids(design, notes)
    ledgers = load_ledgers(args.ledger, notes)
    clones, cache = parse_clones(args.clone or []), {}
    latest = ledgers[-1] if ledgers else None
    lines = [render(HEADER), render(["---"] * len(HEADER))]
    for entry in sorted(entries, key=lambda e: (feature_key(e.feature), ac_number(e.ac_id))):
        entry.scenarios = scenarios.get(entry.ac_id, set())
        info = owner(ledgers, entry.ac_id)
        verdict, head = verdict_cells(info, entry.ac_id)
        reqs = entry.reqs if valid is not None else "-"
        lines.append(render([reqs, entry.feature, f"`{entry.ac_id}`", entry.kinds,
                             test_cell(entry, latest, clones, cache), scenario_cell(entry), verdict, head, ""]))
    if valid is not None:
        linked = {r for e in entries for r in REQ_ID.findall(e.reqs)}
        orphan = [r for r in valid if r not in linked]
        lines += ["", f"연결 기능 없음: {', '.join(orphan) or '없음'}"]
    return lines


def marker_span(lines: list[str], path: str) -> tuple[int, int]:
    begin = next((i for i, line in enumerate(lines) if line.strip() == BEGIN), None)
    end = next((i for i, line in enumerate(lines) if line.strip() == END), None)
    if begin is None or end is None or end < begin:
        raise TraceError(f"{path}: 표지 줄 `{BEGIN}`·`{END}`이 없습니다")
    return begin, end


def strip_blank(lines: list[str]) -> list[str]:
    start, end = 0, len(lines)
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return lines[start:end]


def check_block(block: list[str], current: list[str]) -> tuple[int, list[str]]:
    current = strip_blank(current)
    if block == current:
        return 0, [f"{PREFIX} 같음: 만든 표와 파일 표지 사이"]
    i = next((i for i, (a, b) in enumerate(zip(block, current)) if a != b), min(len(block), len(current)))
    made = block[i] if i < len(block) else "(없음)"
    found = current[i] if i < len(current) else "(없음)"
    return 1, [f"{PREFIX} 다름: 다른 첫 행", f"만든 표: {made}", f"파일: {found}"]


def run_build(args: argparse.Namespace, notes: list[str]) -> tuple[int, list[str]]:
    if args.check and not args.out:
        raise TraceError("--check는 --out과 함께 씁니다")
    block = build_block(args, notes)
    if not args.out:
        return 0, block + [LIMIT]
    text = read_text(Path(args.out), "--out")
    lines = text.split("\n")
    begin, end = marker_span(lines, args.out)
    if args.check:
        code, out = check_block(block, lines[begin + 1:end])
        return code, out + [LIMIT]
    new = lines[:begin + 1] + block + lines[end:]
    Path(args.out).write_text("\n".join(new), encoding="utf-8")
    return 0, [f"{PREFIX} 고침: {args.out} 표지 사이", LIMIT]


# ---------------------------------------------------------------- unit-tests

def read_log(path: str, notes: list[str]) -> str | None:
    try:
        return read_text(Path(path), "--verify-log")
    except TraceError as exc:
        notes.append(f"원출력 없음: {exc}")
        return None


def provenance(path: str, sha: str, repo: str, info: LedgerInfo) -> bool:
    """파일 이름 끝 SHA7 = `--sha` 앞 7자, 원장에 `--repo`의 그 40자 SHA (4단계 MR별 판정 head, 8단계 merge 뒤 검증)."""
    name = Path(path).name
    # 파일명에 붙은 짧은 SHA는 단서일 뿐이다. 검토 시점의 head와 병합 후 커밋을 나눠 원장의 전체 SHA를 확인한다.
    stage4, stage8 = LOG_STAGE4.match(name), LOG_STAGE8.match(name)
    if stage4:
        return stage4.group(1) == sha[:7] and any(
            r["저장소"] == repo and plain(r["판정한 head"]) == sha for r in info.heads)
    if stage8:
        return stage8.group(1) == sha[:7] and any(
            s == sha and repo in info.mr_repos.get(mr, ()) for mr, s in info.merges)
    return False


def result_names(ac_id: str, results: list) -> str:
    key = _lib().name_key(ac_id)
    pattern = re.compile(rf"(?<![A-Za-z0-9_])test_{key}(?!\d)[A-Za-z0-9_]*")
    names = sorted({m.group(0) for r in results for m in pattern.finditer(r.text)})
    return ", ".join(names) or "-"


def unit_rows(counted: list[str], listed: list[str], log_text: str | None, sha: str, repo: str) -> list[list[str]]:
    lib = _lib()
    command = f"verify({repo}) @ {sha[:7]}"
    if log_text is None:
        return [[f"`{a}`", "-", sha, command, "-", "미확인"] for a in counted]
    results = lib.result_lines(log_text)
    counts, _ = lib.count_results(counted, listed, results)
    return [[f"`{a}`", result_names(a, results), sha, command,
             f"{c.passed} / {c.failed} / {c.excluded}", c.verdict] for a, c in zip(counted, counts)]


def run_unit_tests(args: argparse.Namespace, notes: list[str]) -> tuple[int, list[str]]:
    lib = _lib()
    if not SHA40.match(args.sha):
        raise TraceError("--sha는 40자 소문자 SHA입니다")
    table = lib.parse_issue_table(read_text(Path(args.issue), "--issue"))
    if table.problems:
        raise TraceError("issue " + "; ".join(table.problems))
    info = load_ledger(args.ledger, 0, notes, with_heads=True)
    if info is None:
        raise TraceError(f"원장 {args.ledger}: 원장 형식 2가 아닙니다")
    counted = [r.ac_id for r in table.rows if r.ac_id != "-" and counts_as_test(r.kinds)]
    log_text = read_log(args.verify_log, notes)
    bound = log_text is not None and provenance(args.verify_log, args.sha, args.repo, info)
    if log_text is not None and not bound:
        notes.append(f"출처 안 묶임: 파일 이름 SHA7·`--sha`·원장 `{args.repo}` SHA가 맞지 않습니다 ({args.verify_log})")
    rows = unit_rows(counted, table.ac_ids, log_text if bound else None, args.sha, args.repo)
    code = 0 if bound and all(r[-1] == "있음" for r in rows) else 1
    out = [render(UNIT_HEADER), render(["---"] * len(UNIT_HEADER))] + [render(r) for r in rows]
    return code, out + [LIMIT]


# ---------------------------------------------------------------- 실행

def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="추적표")
    build.add_argument("--design", required=True, help="[docs] design 폴더")
    build.add_argument("--ledger", required=True, nargs="+", action="extend", help="원장 본문 파일")
    build.add_argument("--clone", nargs="+", action="extend", help="<저장소 이름>=<로컬 clone>")
    build.add_argument("--out", help="traceability.md (표지 사이만 고침)")
    build.add_argument("--check", action="store_true", help="고치지 않고 파일 표와 대조")
    unit = sub.add_parser("unit-tests", help="단위 테스트 결과 행")
    unit.add_argument("--issue", required=True, help="저장소 issue 본문 파일")
    unit.add_argument("--verify-log", required=True, help="verify 원출력 (stdout+stderr)")
    unit.add_argument("--sha", required=True, help="기준 SHA 40자")
    unit.add_argument("--repo", required=True, help="저장소 이름")
    unit.add_argument("--ledger", required=True, help="원장 본문 파일")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    notes: list[str] = []
    try:
        code, out = (run_build if args.command == "build" else run_unit_tests)(args, notes)
    except TraceError as exc:
        notes.append(f"입력 오류: {exc}")
        code, out = 2, [LIMIT]
    for note in notes:
        print(f"{PREFIX} {note}", file=sys.stderr)
    print("\n".join(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
