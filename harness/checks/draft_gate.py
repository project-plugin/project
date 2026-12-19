"""Draft 게이트 확인: MR이 닫는 issue의 AC 행이 원장에서 모두 통과이고 판정 head가 MR head와 맞는지 본다.

7단계 끝과 Draft 해제 직전에 마스터가 돌린다(손으로 돌리는 스크립트, git hook·CI 아님). 표준 라이브러리만 쓴다.

    # 받기 + 판정: glab api GET으로 MR·닫는 issue·원장 후보를 받아 스냅숏으로 저장하고, 그 파일로 판정한다
    python <project>/harness/checks/draft_gate.py --mr <저장소 경로>!<iid> --out <실행 폴더> \
        [--clone <MR 저장소 로컬 clone>] [--ledgers-in <문서 저장소 GitLab 경로>] [--host <GitLab 호스트>]
    # 스냅숏으로 다시 판정 (glab·git을 부르지 않는다)
    python <project>/harness/checks/draft_gate.py --from-snapshot <스냅숏 파일>
    # 짧은 경로 받기와 재판정에는 각각 --short-path를 함께 준다
    # 원장 쓰기 전 오프라인 검사
    python <project>/harness/checks/draft_gate.py --ledger-file <원장 본문 파일> [--issue <저장소 issue 파일>]...

- 원장 저장소 경로는 과제 설정 `[git] group`/`[git] ledger_repo`, `--ledgers-in`을 주면 그 값.
- 이 MR 행이 `갈음`이면 `--clone`이 있어야 한다(조상 관계를 두 MR의 현재 head로 잰다). 스크립트는 fetch하지 않는다.
- exit 0 = 통과, 1 = 조건이 하나 이상 안 맞음, 2 = 입력을 읽을 수 없거나 형식이 틀림(glab 실패 포함, 이때 스냅숏 없음).
- stdout은 스냅숏에서 온 값만 담는다. 같은 스냅숏이면 받기와 `--from-snapshot`의 stdout이 바이트 단위로 같다.
- A5는 자손 MR이 닫는 issue에서 같은 저장소의 `depends_on:` 사슬을 너비 우선으로 따라간다(깊이 상한 20, F-PL-03 10.1).
  받기는 같은 순서로 사슬 중간 issue를 받아 스냅숏 `issues`에 넣는다.
- 원장 본문 형식은 원장 템플릿(`milestone/templates/milestone-ledger.md`) 머리 주석의 형식 번호별 스키마 블록(F-PL-11 3.4,
  형식 2의 뜻은 F-PL-05 3.2·3.3), 판정 조건은 F-PL-03 3.3.5와 9.1(G1~G13, M1·M2, A1~A6. G7 증거 칸은 F-PL-12 3.3)과 `원장 스키마`다.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import _config

PREFIX = "[draft-gate]"
LIMIT = f"{PREFIX} 이 검사는 형식과 head 일치만 본다. 증거 내용·링크, 사용자 문구의 진위는 보지 않는다."
SNAPSHOT_VERSION = 2
SNAPSHOT_KEYS = ("fetched_at", "host", "harness", "glab", "ledgers_source", "mr", "default_branch",
                 "ledgers", "related_mrs", "issues", "ancestry", "calls")
SNAPSHOT_V2_KEYS = (*SNAPSHOT_KEYS, "mode", "doc_mrs", "short_path")
DOC_LABEL = "deliverables"
ABSORBED_HINT = "흡수한 issue면 Closes에서 빼고 merge 뒤 닫습니다 (2단계)"
SHA40 = re.compile(r"^[0-9a-f]{40}$")
HEADS_CELL = re.compile(r"^[0-9a-f]{40}(, [0-9a-f]{40})*$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
QUOTED = re.compile(r'^"(.*)"$')
CLOSES = re.compile(r"\bCloses #(\d+)", re.IGNORECASE)
# 동작을 가르는 값: 코드가 이 값으로 갈라 판정한다. 원장 스키마 블록의 값과 다르면 exit 2 (ADR-012 결정 5).
RELATIONS = ("같음", "갈음")
SAME, SUB = RELATIONS
JUDGED = ("통과", "실패", "미확인")
VERDICTS = (*JUDGED, "")

# CP-8, CP-12: 원장의 제목·줄. 값 목록과 열 이름은 원장 템플릿의 형식 번호별 스키마 블록이 원본이다(아래 Schema).
FORMAT_LINE = "원장 형식: "
FORMAT_NUMBER = re.compile(r"[0-9]+")
REPLACED_LINE = "대체됨: "
WORK_HEADING = "## 일감"
OLD_WORK_HEADING = "## 저장소별 일감"
OLD_WORK_COLUMNS = ["저장소", "MR"]
JUDGE_HEADING = "## AC 판정 표 (정본)"
MR_HEADING = "### MR별 판정 head"
MR_COLUMNS = ["저장소", "MR", "판정한 head", "관계"]
WAIVER_HEADING = "### 면제"
WAIVER_COLUMNS = ["AC ID", "면제한 head", "날짜", "사용자 문구"]
NO_WAIVER = "면제: 없음"
SUB_LINE = re.compile(
    r'^갈음: !(\d+) head ([0-9a-f]{40}) ⊂ !(\d+) head ([0-9a-f]{40}) — 사용자 (\d{4}-\d{2}-\d{2}) "(.*)"$'
)
SUB_LOOSE = re.compile(r"^갈음:\s*!(\d+)\b.*?⊂\s*!(\d+)")
DEPENDS_ON = re.compile(r"^(?:[-*] )?depends_on:(.*)$")
DEPENDS_ITEM = re.compile(r"^([^\s#]+)#(\d+)$")
ISSUE_FILE_HEAD = re.compile(r"(?:#{1,6}\s+)?([^\s#]+#\d+)")
# A5 사슬 깊이 상한(F-PL-03 10.1). 자손 MR이 닫는 issue = 깊이 0, 조상 issue는 깊이 20까지 닿을 수 있다.
CHAIN_DEPTH = 20
# G7 증거 칸(F-PL-12 3.3): `통과` 행의 재현 명령 칸에 코드 표기, 측정값 칸에 링크. 링크가 가리키는 곳은 보지 않는다.
CODE_SPAN = re.compile(r"`[^`\s][^`]*`")
EVIDENCE_LINK = re.compile(r"https?://\S+|#note_\d+")


# CP-8, CP-12: 원장 스키마 블록. 템플릿 머리 HTML 주석 안 `스키마 <형식 번호>:` 줄 아래 한 줄 =
# `<절 제목> | <열> | <값 / 값 …>`(열 이름 목록은 열 칸 `열 이름`) 또는 `<절 제목> | <열> | 형식 <정규식>`.
TEMPLATE = Path(__file__).resolve().parents[2] / "milestone" / "templates" / "milestone-ledger.md"
SCHEMA_HEAD = re.compile(r"^스키마 ([0-9]+):$")
SCHEMA_LINE = re.compile(r"^(#{2,3} .+?) \| (.+?) \| (.+)$")
COLUMN_NAMES = "열 이름"
PATTERN_PREFIX = "형식 "
SCHEMA_KEYS = ((WORK_HEADING, COLUMN_NAMES), (WORK_HEADING, "유형"), (WORK_HEADING, "상태"), (WORK_HEADING, "MR"),
               (MR_HEADING, "관계"), (JUDGE_HEADING, COLUMN_NAMES), (JUDGE_HEADING, "판정"))
# 코드가 칸을 읽는 열. 스키마 블록의 열 이름 목록에 있어야 한다.
CODE_COLUMNS = {WORK_HEADING: ("유형", "저장소 issue", "MR", "상태"),
                JUDGE_HEADING: ("AC ID", "재현 명령 또는 시나리오", "측정값·결과", "판정한 head SHA", "판정")}
SCHEMA_CHECK = "원장 스키마"


def _lib():
    """공용 규칙(입력 글자, Markdown 표, issue 완료 조건 표)은 같은 폴더 `ac_ids.py`에 하나만 둔다.

    F-PL-03-AC26은 최상위 import를 표준 라이브러리와 `_config`로 제한하므로 함수 안에서 불러온다.
    `ac_ids.py`도 표준 라이브러리만 쓴다(같은 테스트가 잰다).
    """
    import ac_ids

    return ac_ids


# ---------------------------------------------------------------- 판정 결과

@dataclass
class Finding:
    code: int  # 1 판정 실패, 2 형식 오류
    text: str
    ledger: str | None = None


@dataclass
class Verdict:
    issue_line: str = ""
    ledger_lines: dict[str, str] = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    boards: list = field(default_factory=list)  # 고른 형식 2 이상 원장 (Board)
    wanted: list[str] = field(default_factory=list)  # 판정 AC 합집합 S

    @property
    def code(self) -> int:
        return max((f.code for f in self.findings), default=0)

    def add(self, code: int, text: str, ledger: str | None = None) -> None:
        self.findings.append(Finding(code, text, ledger))


# ---------------------------------------------------------------- 원장 스키마 (CP-8, CP-12)

@dataclass
class Schema:
    work_columns: list[str]
    types: tuple[str, ...]
    states: tuple[str, ...]
    mr_cell: re.Pattern
    judge_columns: list[str]


def read_schemas(path: Path) -> dict[int, dict[tuple[str, str], str]] | str:
    """원장 템플릿 머리 HTML 주석 안의 스키마 블록(형식 번호 → (절 제목, 열) → 값 칸). 읽을 수 없으면 오류 글."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return f"원장 템플릿을 읽을 수 없습니다 ({type(exc).__name__}) ({SCHEMA_CHECK})"
    match = re.match(r"\s*<!--(.*?)-->", text, re.DOTALL)
    blocks: dict[int, dict[tuple[str, str], str]] = {}
    current = None
    for line in (match.group(1) if match else "").split("\n"):
        head, entry = SCHEMA_HEAD.match(line.strip()), SCHEMA_LINE.match(line.strip())
        if head:
            current = blocks.setdefault(int(head.group(1)), {})
        elif entry and current is not None:
            current[(entry.group(1), entry.group(2))] = entry.group(3).strip()
        else:
            current = None
    return blocks


def schema_values(block: dict[tuple[str, str], str], key: tuple[str, str]) -> tuple[str, ...]:
    return tuple(v.strip() for v in block[key].split(" / "))


def build_schema(blocks: dict | str, fmt: int) -> Schema:
    """형식 번호의 스키마 블록을 읽는다. 블록이 없거나 빠진 줄, 동작 값·코드 열과 어긋나면 InputError(exit 2)."""
    lib = _lib()
    block = {} if isinstance(blocks, str) else blocks.get(fmt, {})
    if isinstance(blocks, str) or not block:
        raise lib.InputError(blocks if isinstance(blocks, str)
                             else f"원장 템플릿에 `스키마 {fmt}:` 블록이 없습니다 ({SCHEMA_CHECK})")
    missing = [f"`{s} | {c}`" for s, c in SCHEMA_KEYS if (s, c) not in block]
    if missing:
        raise lib.InputError(f"스키마 {fmt} 블록에 {', '.join(missing)} 줄이 없습니다 ({SCHEMA_CHECK})")
    for key, wanted in (((MR_HEADING, "관계"), RELATIONS), ((JUDGE_HEADING, "판정"), JUDGED)):
        if set(schema_values(block, key)) != set(wanted):
            raise lib.InputError(f"스키마 {fmt} `{key[0]} | {key[1]}` 값 {block[key]}이 게이트 동작 값 "
                                 f"{' / '.join(wanted)}과 다릅니다 ({SCHEMA_CHECK})")
    for heading, used in CODE_COLUMNS.items():
        absent = [c for c in used if c not in schema_values(block, (heading, COLUMN_NAMES))]
        if absent:
            raise lib.InputError(f"스키마 {fmt} `{heading}` 열 이름에 {', '.join(absent)}이 없습니다 ({SCHEMA_CHECK})")
    return Schema(list(schema_values(block, (WORK_HEADING, COLUMN_NAMES))), schema_values(block, (WORK_HEADING, "유형")),
                  schema_values(block, (WORK_HEADING, "상태")), mr_pattern(block[(WORK_HEADING, "MR")], fmt),
                  list(schema_values(block, (JUDGE_HEADING, COLUMN_NAMES))))


def mr_pattern(cell: str, fmt: int) -> re.Pattern:
    try:
        if not cell.startswith(PATTERN_PREFIX):
            raise re.error("형식 글자 없음")
        return re.compile(cell.removeprefix(PATTERN_PREFIX))
    except re.error as exc:
        raise _lib().InputError(f"스키마 {fmt} `{WORK_HEADING} | MR` 줄은 `형식 <정규식>`입니다 ({SCHEMA_CHECK})") from exc


# ---------------------------------------------------------------- 원장 읽기 (형식, 대체, 이 MR과의 관계)

@dataclass
class Ledger:
    key: str
    lines: list[str]
    fmt: int | None = None  # None = 형식 줄 오류
    replaced: bool = False
    work: object = None  # ac_ids.Table (형식 2 이상 `## 일감`, 형식 1 `## 저장소별 일감`)
    error: str | None = None
    schema: Schema | None = None  # 형식 2 이상
    schema_error: str | None = None


def ledger_format(lines: list[str]) -> int | None:
    """HTML 주석 밖의 첫 비어 있지 않은 줄 (CP-12). 형식 줄이 없으면 1, 번호가 2 이상의 정수가 아니면 None."""
    for line in lines:
        text = line.strip()
        if not text:
            continue
        if not text.startswith(FORMAT_LINE):
            return 1
        number = text.removeprefix(FORMAT_LINE)
        return int(number) if FORMAT_NUMBER.fullmatch(number) and int(number) >= 2 else None
    return 1


def read_ledger(entry: dict, schemas: dict | str | None = None) -> Ledger:
    """`schemas`가 없으면 원장 템플릿(TEMPLATE)에서 읽는다(trace.py가 그렇게 부른다)."""
    lib = _lib()
    lines = lib.visible_lines(lib.normalize(entry["description"] or ""))
    ledger = Ledger(f"{entry['project']}#{entry['iid']}", lines)
    ledger.replaced = any(line.startswith(REPLACED_LINE) for line in lines)
    ledger.fmt = ledger_format(lines)
    if ledger.replaced or ledger.fmt is None:
        return ledger
    heading, columns = OLD_WORK_HEADING, OLD_WORK_COLUMNS
    if ledger.fmt >= 2:
        try:
            ledger.schema = build_schema(read_schemas(TEMPLATE) if schemas is None else schemas, ledger.fmt)
        except lib.InputError as exc:
            ledger.schema_error = str(exc)
            return ledger
        heading, columns = WORK_HEADING, ledger.schema.work_columns
    try:
        ledger.work = lib.section_table(lines, heading, columns)
    except lib.InputError as exc:
        ledger.error = str(exc)
    return ledger


def mr_rows(ledger: Ledger) -> list[dict]:
    """`### MR별 판정 head` 표의 행. 읽을 수 없으면 빈 목록(형식 검사는 판정 절에서)."""
    lib = _lib()
    try:
        return lib.section_table(ledger.lines, MR_HEADING, MR_COLUMNS).rows
    except lib.InputError:
        return []


def is_related(ledger: Ledger, repo: str, iid: int) -> bool:
    mr = f"!{iid}"
    if ledger.fmt == 1:
        return any(r["저장소"] == repo and r["MR"] == mr for r in ledger.work.rows)
    in_work = any(r["저장소 issue"].split("#", 1)[0] == repo and r["MR"] == mr for r in ledger.work.rows)
    return in_work or any(r["저장소"] == repo and r["MR"] == mr for r in mr_rows(ledger))


# ---------------------------------------------------------------- 판정 절 (G1~G4, G9, G12, G13, A1)

@dataclass
class Waiver:
    head: str


@dataclass
class Board:
    ledger: Ledger
    verdicts: dict[str, dict] = field(default_factory=dict)
    mr_rows: list[dict] = field(default_factory=list)
    waivers: dict[str, list[Waiver]] = field(default_factory=dict)
    subs: dict[int, re.Match] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)

    @property
    def heads(self) -> set[str]:
        return {r["판정한 head"] for r in self.mr_rows}


def read_board(ledger: Ledger, legacy: bool = False) -> Board:
    board = Board(ledger)
    if not legacy:
        lines = iter(ledger.lines)
        next((line for line in lines if line.strip()), "")
        if not next(lines, "").startswith("갱신: "):
            board.problems.append(f"`{FORMAT_LINE}` 다음 줄은 `갱신: `로 시작합니다 ({SCHEMA_CHECK})")
    read_work_cells(board, legacy)
    read_verdicts(board)
    read_mr_rows(board)
    read_waivers(board)
    return board


def read_work_cells(board: Board, legacy: bool) -> None:
    """원장 스키마: `## 일감` 표 모든 행의 칸 값(형식 번호의 스키마 블록). 어긋나면 형식 오류(2)."""
    table, schema = board.ledger.work, board.ledger.schema
    for row, line in zip(table.rows, table.line_numbers):
        if not legacy and row["유형"] not in schema.types:
            board.problems.append(f"일감 표 {line}행: 유형 칸은 {' / '.join(schema.types)} 중 하나입니다 "
                                  f"(`{row['유형']}`) ({SCHEMA_CHECK})")
        if row["상태"] not in schema.states:
            board.problems.append(f"일감 표 {line}행: 상태 칸은 {' / '.join(schema.states)} 중 하나입니다 "
                                  f"(`{row['상태']}`) ({SCHEMA_CHECK})")
        if not schema.mr_cell.fullmatch(row["MR"]):
            board.problems.append(f"일감 표 {line}행: MR 칸은 `{schema.mr_cell.pattern}` 형식입니다 "
                                  f"(`{row['MR']}`) ({SCHEMA_CHECK})")


def read_verdicts(board: Board) -> None:
    lib = _lib()
    if board.ledger.schema is None:
        board.problems.append(board.ledger.schema_error or f"원장 형식 {board.ledger.fmt}의 스키마가 없습니다 ({SCHEMA_CHECK})")
        return
    try:
        table = lib.section_table(board.ledger.lines, JUDGE_HEADING, board.ledger.schema.judge_columns)
    except lib.InputError as exc:
        board.problems.append(str(exc))
        return
    for row, line in zip(table.rows, table.line_numbers):
        match = lib.AC_ID_CELL.match(row["AC ID"])
        if not match:
            board.problems.append(f"판정 표 {line}행: AC ID 칸은 백틱 AC ID 하나입니다(범위·묶음 금지) (`{row['AC ID']}`)")
            continue
        ac_id = match.group(1)
        if ac_id in board.verdicts:
            board.problems.append(f"판정 표 {line}행: `{ac_id}`가 두 행에 있습니다")
        if row["판정"] not in VERDICTS:
            board.problems.append(f"판정 표 {line}행: 판정 칸은 통과 / 실패 / 미확인 / 빈 칸입니다 (`{row['판정']}`)")
        if row["판정한 head SHA"] and not HEADS_CELL.match(row["판정한 head SHA"]):
            board.problems.append(f"판정 표 {line}행: head 칸은 40자 소문자 SHA를 `, `로 잇습니다")
        board.verdicts.setdefault(ac_id, dict(row, line=line))


def read_mr_rows(board: Board) -> None:
    lib = _lib()
    lines = board.ledger.lines
    try:
        table = lib.section_table(lines, MR_HEADING, MR_COLUMNS)
    except lib.InputError as exc:
        board.problems.append(str(exc))
        return
    for row, line in zip(table.rows, table.line_numbers):
        if row["관계"] not in RELATIONS:
            board.problems.append(f"MR별 표 {line}행: 관계 칸은 {' / '.join(RELATIONS)} 중 하나입니다 "
                                  f"(`{row['관계']}`) ({SCHEMA_CHECK})")
        elif re.fullmatch(r"!\d+", row["MR"]) and SHA40.match(row["판정한 head"]):
            board.mr_rows.append(row)
        else:
            board.problems.append(f"MR별 표 {line}행: MR `!<iid>`, head 40자, 관계 `같음` / `갈음`입니다")
    end = lib.section_range(lines, MR_HEADING)[1]
    for number in range(table.end, end):
        read_sub_line(board, lines[number], number + 1)


def read_sub_line(board: Board, line: str, number: int) -> None:
    text = line.strip().removeprefix("- ")
    if not text.startswith("갈음:"):
        return
    match = SUB_LINE.match(text)
    if not match or not match.group(6).strip() or _lib().PLACEHOLDER.match(match.group(6)):
        board.problems.append(f"{number}행: 갈음 줄 형식이 아닙니다")
        return
    ancestor = int(match.group(1))
    if ancestor in board.subs:
        board.problems.append(f"{number}행: !{ancestor}의 갈음 줄이 둘 이상입니다")
    board.subs.setdefault(ancestor, match)


def read_waivers(board: Board) -> None:
    lib = _lib()
    lines = board.ledger.lines
    found = lib.section_range(lines, WAIVER_HEADING)
    if found is None:
        board.problems.append(f"`{WAIVER_HEADING}` 절이 없습니다")
        return
    has_table = any(line.lstrip().startswith("|") for line in lines[found[0]:found[1]])
    if not has_table:
        if not any(line.strip() == NO_WAIVER for line in lines[found[0]:found[1]]):
            board.problems.append(f"`{WAIVER_HEADING}` 절에 면제 표도 `{NO_WAIVER}` 줄도 없습니다")
        return
    try:
        table = lib.first_table(lines, found[0], found[1], WAIVER_COLUMNS)
    except lib.InputError as exc:
        board.problems.append(f"`{WAIVER_HEADING}` {exc}")
        return
    for row, line in zip(table.rows, table.line_numbers):
        read_waiver(board, row, line)


def valid_date(text: str) -> bool:
    if not DATE.match(text):
        return False
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def valid_phrase(text: str) -> bool:
    match = QUOTED.match(text)
    return bool(match and match.group(1).strip() and not _lib().PLACEHOLDER.match(match.group(1)))


def read_waiver(board: Board, row: dict, line: int) -> None:
    match = _lib().AC_ID_CELL.match(row["AC ID"])
    ok = match and SHA40.match(row["면제한 head"]) and valid_date(row["날짜"]) and valid_phrase(row["사용자 문구"])
    if not ok:
        board.problems.append(
            f"면제 표 {line}행: AC ID 하나, 면제한 head 40자, 날짜 YYYY-MM-DD, 사용자 문구 \"…\"(자리표시자 아님)입니다"
        )
        return
    ac_id = match.group(1)
    if ac_id not in board.verdicts:
        board.problems.append(f"면제 표 {line}행: `{ac_id}`가 판정 표에 없습니다")
        return
    board.waivers.setdefault(ac_id, []).append(Waiver(row["면제한 head"]))


# ---------------------------------------------------------------- MR 판정

def repo_name(project: str) -> str:
    """GitLab 경로의 마지막 부분(저장소 이름). 받기와 판정이 같은 값을 쓴다."""
    return project.rsplit("/", 1)[-1]


@dataclass
class Context:
    snap: dict
    ledgers: list[Ledger]

    @property
    def repo(self) -> str:
        return repo_name(self.snap["mr"]["project"])

    @property
    def legacy(self) -> bool:
        return "snapshot_version" not in self.snap


def closing_issues(description: str) -> list[int]:
    lib = _lib()
    text = "\n".join(lib.visible_lines(lib.normalize(description or "")))
    found: list[int] = []
    for n in (int(m.group(1)) for m in CLOSES.finditer(text)):
        if n not in found:
            found.append(n)
    return found


def judge_mr(ctx: Context, mr: dict, descendant: bool = False) -> Verdict:
    verdict = Verdict()
    closes = closing_issues(mr["description"])
    if not closes:
        verdict.add(1, "MR 설명에 `Closes #<n>`이 없습니다(닫는 issue 없음)")
    # 닫을 이슈가 요구하는 AC를 먼저 모은다. 원장에 적힌 행만 검사하면 누락된 AC가 통과할 수 있다.
    wanted = collect_acs(ctx, closes, verdict)
    check_mr_conditions(ctx, mr, verdict)
    boards = select_ledgers(ctx, mr, verdict)
    heads = judgment_heads(ctx, mr, boards, verdict)
    check_relations(ctx, mr, boards, heads, verdict, descendant)
    check_rows(wanted, boards, heads, verdict, ctx.legacy)
    if not wanted:
        check_types(ctx, closes, boards, verdict)
    verdict.issue_line = issue_line(ctx, closes, boards, len(wanted))
    verdict.boards, verdict.wanted = boards, wanted
    return verdict


def collect_acs(ctx: Context, closes: list[int], verdict: Verdict) -> list[str]:
    """닫는 issue 모두의 완료 조건 AC 합집합 S(증거 종류 전부, `-` 행 제외)."""
    wanted: list[str] = []
    for n in closes:
        issue = ctx.snap["issues"].get(str(n))
        if issue is None:
            verdict.add(2, f"스냅숏에 issue #{n}이 없습니다")
            continue
        lib = _lib()
        body = lib.normalize(issue["description"] or "")
        table = lib.parse_issue_table(body)
        if not ctx.legacy and table.problems:
            section = lib.section_range(lib.visible_lines(body), lib.ISSUE_HEADING)
            if section is None or table.problems == [f"`{lib.ISSUE_HEADING}` 표가 없습니다"]:
                table.problems[0] += f" — {ABSORBED_HINT}"
        for problem in table.problems:
            verdict.add(2, f"issue {ctx.repo}#{n} {problem}")
        wanted += [a for a in table.ac_ids if a not in wanted]
    return wanted


def check_mr_conditions(ctx: Context, mr: dict, verdict: Verdict) -> None:
    if mr["target_branch"] != ctx.snap["default_branch"]:
        verdict.add(1, f"대상 branch {mr['target_branch']} ≠ 기본 branch {ctx.snap['default_branch']} (M1)")
    pipeline = mr["head_pipeline"]
    if pipeline and (pipeline["sha"] != mr["sha"] or pipeline["status"] != "success"):
        verdict.add(1, f"파이프라인 {pipeline['status']} head {pipeline['sha']} (M2: MR head에서 success여야 함)")
    if not mr["milestone"]:
        verdict.add(1, "MR에 마일스톤이 없습니다")


def select_ledgers(ctx: Context, mr: dict, verdict: Verdict) -> list[Board]:
    """MR → 원장 모으기 (F-PL-03 3.3.4). 고른 형식 2 이상 원장의 판정 절을 돌려준다."""
    boards = []
    for ledger in ctx.ledgers:
        if ledger.replaced:
            verdict.ledger_lines[ledger.key] = f"{PREFIX} 원장 {ledger.key}: 대체됨, 제외"
        elif ledger_input_ok(ledger, verdict, ctx.legacy) and is_related(ledger, ctx.repo, mr["iid"]):
            boards += select_one(ledger, verdict, ctx.legacy)
    if not boards and not any(f.ledger for f in verdict.findings):
        verdict.add(1, "이 MR이 걸린 원장이 없습니다")
    return boards


def ledger_input_ok(ledger: Ledger, verdict: Verdict, legacy: bool) -> bool:
    if ledger.fmt is None:
        summary, error = ": 형식 줄 오류", f"`{FORMAT_LINE}` 줄의 번호가 2 이상의 정수가 아닙니다"
    elif not legacy and ledger.fmt == 1 and ledger.error:
        summary, error = ": 형식 줄 오류", f"`{FORMAT_LINE}` 줄이 없습니다 (옛 형식)"
    elif ledger.schema_error:
        summary, error = f" (형식 {ledger.fmt}): {SCHEMA_CHECK} 오류", ledger.schema_error
    elif ledger.error:
        summary, error = f" (형식 {ledger.fmt}): 일감 표 오류", f"{ledger.error} (이 MR과의 관계를 정할 수 없음)"
    else:
        return True
    verdict.ledger_lines[ledger.key] = f"{PREFIX} 원장 {ledger.key}{summary}"
    verdict.add(2, error, ledger.key)
    return False


def select_one(ledger: Ledger, verdict: Verdict, legacy: bool = False) -> list[Board]:
    if ledger.fmt == 1:
        verdict.ledger_lines[ledger.key] = f"{PREFIX} 원장 {ledger.key} (형식 1): 옛 형식"
        verdict.add(2, "형식 1 원장이 판정 대상입니다(진행 중 마일스톤은 전환 규칙대로 옛 게이트)", ledger.key)
        return []
    board = read_board(ledger, legacy)
    verdict.ledger_lines[ledger.key] = ""  # 자리만 잡고 출력 때 채운다(원장 순서 유지)
    for problem in board.problems:
        verdict.add(2, problem, ledger.key)
    if not legacy:
        for ac_id, row in board.verdicts.items():
            if row["판정"] == "통과":
                check_evidence(ac_id, row, ledger.key, verdict)
    return [board]


def this_mr_row(ctx: Context, mr: dict, board: Board) -> dict | None:
    rows = [r for r in board.mr_rows if r["저장소"] == ctx.repo and r["MR"] == f"!{mr['iid']}"]
    return rows[0] if rows else None


def judgment_heads(ctx: Context, mr: dict, boards: list[Board], verdict: Verdict) -> dict[str, str | None]:
    """원장마다 이 MR의 판정 head (MR별 표). 원장이 여럿이면 모두 같아야 한다(G10)."""
    heads: dict[str, str | None] = {}
    for board in boards:
        row = this_mr_row(ctx, mr, board)
        heads[board.ledger.key] = row["판정한 head"] if row else None
        if row is None:
            verdict.add(1, f"`{MR_HEADING}` 표에 !{mr['iid']} 행이 없습니다", board.ledger.key)
    if len({h for h in heads.values() if h}) > 1:
        verdict.add(1, f"원장마다 !{mr['iid']}의 판정 head가 다릅니다 (G10)")
    return heads


def check_relations(ctx: Context, mr: dict, boards: list[Board], heads: dict, verdict: Verdict,
                    descendant: bool) -> None:
    for board in boards:
        row = this_mr_row(ctx, mr, board)
        if row is None:
            continue
        key = board.ledger.key
        if row["관계"] == SAME and row["판정한 head"] != mr["sha"]:
            verdict.add(1, f"관계 같음인데 판정 head {row['판정한 head']} ≠ MR head {mr['sha']} (G10)", key)
        elif row["관계"] == SUB and descendant:
            verdict.add(1, "자손 MR도 갈음입니다(갈음은 한 단계만, A6)", key)
        elif row["관계"] == SUB:
            check_substitution(ctx, mr, board, heads[key], verdict)


def check_substitution(ctx: Context, mr: dict, board: Board, head: str, verdict: Verdict) -> None:
    """갈음 조건 A1~A6. 조상 = 이 MR, 두 head는 두 MR의 현재 head다 (CP-8)."""
    key = board.ledger.key
    line = board.subs.get(mr["iid"])
    if line is None:
        verdict.add(2, f"!{mr['iid']}의 갈음 줄이 없습니다 (A1)", key)
        return
    ancestor_sha, child_iid, child_sha = line.group(2), int(line.group(3)), line.group(4)
    if ancestor_sha != mr["sha"]:
        verdict.add(1, f"갈음 줄의 조상 SHA {ancestor_sha} ≠ 조상 head {mr['sha']} (A2)", key)
    child = ctx.snap["related_mrs"].get(str(child_iid))
    if child is None:
        verdict.add(2, f"자손 MR !{child_iid}이 스냅숏에 없습니다", key)
        return
    if not (child_sha == child["sha"] == head):
        verdict.add(1, f"갈음 줄의 자손 SHA {child_sha}, 자손 head {child['sha']}, 판정 head {head}가 같지 않습니다 (A3)", key)
    check_ancestry(ctx, mr, child, verdict, key)
    check_chain(ctx, mr, child, verdict, key)
    result = judge_mr(ctx, child, descendant=True)
    if result.code:
        detail = "; ".join(f.text for f in result.findings)
        verdict.add(result.code, f"자손 !{child_iid}이 같은 스냅숏 판정을 통과하지 못합니다 (A6): {detail}", key)


def check_ancestry(ctx: Context, mr: dict, child: dict, verdict: Verdict, key: str) -> None:
    # 측정 기록이 빠진 경우(입력 오류)와 Git에서 조상 관계가 성립하지 않은 경우(검사 실패)를 구분한다.
    pairs = [a for a in ctx.snap["ancestry"] if a["ancestor"] == mr["sha"] and a["descendant"] == child["sha"]]
    if not pairs:
        verdict.add(2, f"스냅숏 ancestry에 ({mr['sha']}, {child['sha']}) 짝이 없습니다", key)
    elif pairs[0]["exit"] != 0:
        verdict.add(1, f"조상 head {mr['sha']}가 자손 head {child['sha']}의 조상이 아닙니다 (A4)", key)


def check_chain(ctx: Context, mr: dict, child: dict, verdict: Verdict, key: str) -> None:
    """A5: 자손이 닫는 issue에서 `depends_on:` 사슬을 따라 조상이 닫는 issue에 닿는가 (F-PL-03 10.1)."""
    chain = follow_chain(ctx.repo, closing_issues(child["description"]), set(closing_issues(mr["description"])),
                         ctx.snap["issues"].get)
    if chain.missing is not None:
        verdict.add(2, f"스냅숏에 issue #{chain.missing} 없음, 다시 받으세요 (A5)", key)
    elif chain.too_deep and not chain.reached:
        verdict.add(2, f"`depends_on` 사슬이 깊이 상한 {CHAIN_DEPTH}을 넘습니다 (A5)", key)
    elif not chain.reached:
        verdict.add(1, f"자손 !{child['iid']}이 닫는 issue에 `depends_on: {ctx.repo}#<조상 issue>`가 없습니다 (A5)", key)


@dataclass
class Chain:
    reached: bool = False
    missing: int | None = None  # 따라가다 만난, 찾을 수 없는 issue
    too_deep: bool = False  # 깊이 상한 밖으로 더 따라가야 하는 항목이 있었음


def depends_items(repo: str, issue: dict) -> list[int]:
    """issue 본문 `depends_on:` 줄의 같은 저장소 항목(적힌 순서). 다른 저장소 항목과 형식 밖 글은 뺀다."""
    lib, found = _lib(), []
    for line in lib.visible_lines(lib.normalize(issue.get("description") or "")):
        match = DEPENDS_ON.match(line.strip())
        items = [DEPENDS_ITEM.match(item.strip()) for item in match.group(1).split(",")] if match else []
        found += [int(m.group(2)) for m in items if m and m.group(1) == repo]
    return found


def follow_chain(repo: str, starts: list[int], targets: set[int], lookup) -> Chain:
    """번호 순 `starts`(깊이 0)에서 너비 우선. `targets`에 닿으면 바로 멈춘다. 본 issue는 다시 보지 않는다.

    `lookup("<번호>")`은 issue 객체 또는 None(없음). 받기는 여기서 GET하고, 판정은 스냅숏에서 찾는다(같은 순서).
    """
    queue, seen, too_deep = deque((n, 0) for n in sorted(starts)), set(starts), False
    while queue:
        number, depth = queue.popleft()
        issue = lookup(str(number))
        if issue is None:
            return Chain(missing=number)
        for item in depends_items(repo, issue):
            if item in targets:
                return Chain(reached=True)
            if item in seen:
                continue
            seen.add(item)
            if depth + 1 >= CHAIN_DEPTH:  # 조상이 아닌 깊이 20 항목: 더 따라가려면 깊이 21이 필요하다
                too_deep = True
                continue
            queue.append((item, depth + 1))
    return Chain(too_deep=too_deep)


def check_rows(wanted: list[str], boards: list[Board], heads: dict, verdict: Verdict, legacy: bool) -> None:
    """판정 행: S의 AC마다 고른 원장 전체에서 정확히 하나 (G5~G8)."""
    for ac_id in wanted:
        found = [b for b in boards if ac_id in b.verdicts]
        if not found:
            verdict.add(1, f"`{ac_id}`: 판정 행이 없습니다")
        elif len(found) > 1:
            verdict.add(2, f"`{ac_id}`: 판정 행이 원장 {', '.join(b.ledger.key for b in found)}에 둘 이상입니다")
        elif heads.get(found[0].ledger.key):
            check_row(ac_id, found[0], heads[found[0].ledger.key], verdict, legacy)


def check_row(ac_id: str, board: Board, head: str, verdict: Verdict, legacy: bool) -> None:
    row, key = board.verdicts[ac_id], board.ledger.key
    value = row["판정"]
    if value == "실패":
        verdict.add(1, f"`{ac_id}`: 판정 실패 (G5)", key)
    elif value in ("미확인", "") and not any(w.head == head for w in board.waivers.get(ac_id, [])):
        old = " (면제한 head가 판정 head와 다름)" if board.waivers.get(ac_id) else ""
        verdict.add(1, f"`{ac_id}`: {value or '빈 판정'}이고 판정 head {head}의 면제가 없습니다{old} (G6)", key)
    elif legacy and value == "통과":
        check_evidence(ac_id, row, key, verdict)
    cell = row["판정한 head SHA"]
    if not HEADS_CELL.match(cell):
        return
    shas = cell.split(", ")
    for sha in shas:
        if sha not in board.heads:
            verdict.add(1, f"`{ac_id}`: head {sha}가 MR별 판정 head 표에 없습니다 (G8)", key)
    if head not in shas:
        verdict.add(1, f"`{ac_id}`: head 칸에 이 MR의 판정 head {head}가 없습니다 (G8)", key)


def check_evidence(ac_id: str, row: dict, key: str, verdict: Verdict) -> None:
    """`통과` 행의 증거 칸 (G7): 빈 칸, 재현 명령 칸의 코드 표기, 측정값 칸의 링크(`http`·`#note_`)."""
    for column in ("재현 명령 또는 시나리오", "측정값·결과", "판정한 head SHA"):
        if not row[column]:
            verdict.add(1, f"`{ac_id}`: 통과인데 {column} 칸이 비었습니다 (G7)", key)
    command, result = row["재현 명령 또는 시나리오"], row["측정값·결과"]
    if command and not CODE_SPAN.search(command):
        verdict.add(1, f"`{ac_id}`: 통과인데 재현 명령 또는 시나리오 칸에 코드 표기(백틱)가 없습니다 (G7)", key)
    if result and not EVIDENCE_LINK.search(result):
        verdict.add(1, f"`{ac_id}`: 통과인데 측정값·결과 칸에 링크(`http`·`#note_`)가 없습니다 (G7)", key)


def issue_type(ctx: Context, n: int, boards: list[Board]) -> tuple[str | None, str | None]:
    """(유형, 형식 문제). 원장 `## 일감` 표의 이 issue 행이 먼저, 없으면 issue 라벨."""
    issue = ctx.snap["issues"].get(str(n)) or {"labels": []}
    types = {kind for b in boards for kind in b.ledger.schema.types}  # 고른 원장 스키마 블록의 `유형` 값
    from_table = {r["유형"] for b in boards for r in b.ledger.work.rows if r["저장소 issue"] == f"{ctx.repo}#{n}"}
    from_labels = {label for label in issue["labels"] if label in types}
    if len(from_table) > 1 or len(from_labels) > 1:
        return None, f"issue {ctx.repo}#{n}의 유형이 둘 이상입니다"
    table, label = next(iter(from_table), None), next(iter(from_labels), None)
    if table is not None and table not in types:
        return None, f"issue {ctx.repo}#{n}의 일감 표 유형 `{table}`가 값 목록 밖입니다"
    if table and label and table != label:
        return None, f"issue {ctx.repo}#{n}의 일감 표 유형 {table}와 issue 라벨 {label}이 다릅니다"
    return table or label, None


def check_types(ctx: Context, closes: list[int], boards: list[Board], verdict: Verdict) -> None:
    """판정 행이 0개면 닫는 issue가 모두 bugfix·chore일 때만 통과."""
    for n in closes:
        kind, problem = issue_type(ctx, n, boards)
        if problem:
            verdict.add(2, problem)
        elif kind is None:
            verdict.add(1, f"issue {ctx.repo}#{n}의 유형을 알 수 없습니다(일감 표 행도 유형 라벨도 없음)")
        elif kind == "feature":
            verdict.add(1, f"판정 AC가 0개인데 issue {ctx.repo}#{n}의 유형이 feature입니다")


def issue_line(ctx: Context, closes: list[int], boards: list[Board], count: int) -> str:
    if not closes:
        return f"{PREFIX} 닫는 issue 없음"
    names = ", ".join(f"{ctx.repo}#{n}" for n in closes)
    kinds = "·".join(issue_type(ctx, n, boards)[0] or "-" for n in closes)
    return f"{PREFIX} 닫는 issue {names} 유형 {kinds}, 판정 AC {count}개"


# ---------------------------------------------------------------- 출력

def header(snap: dict, file_sha: str) -> list[str]:
    mr, glab, source = snap["mr"], snap["glab"], snap["ledgers_source"]
    pipeline = mr["head_pipeline"]["status"] if mr["head_pipeline"] else "없음"
    return [
        f"{PREFIX} MR {mr['project']}!{mr['iid']} head {mr['sha']} 대상 {mr['target_branch']} "
        f"(기본 {snap['default_branch']}) 상태 {mr['state']} draft {'true' if mr['draft'] else 'false'} "
        f"파이프라인 {pipeline}",
        f"{PREFIX} 스냅숏 sha256 {file_sha} 받은 시각 {snap['fetched_at']} 받을 때 harness {snap['harness']}",
        f"{PREFIX} glab {glab['path']} ({glab['version']}) / 원장 저장소 {source['project']} ({source['from']})",
    ]


def ledger_summary(ctx: Context, mr: dict, board: Board, wanted: set[str]) -> str:
    row = this_mr_row(ctx, mr, board)
    rows = sum(a in wanted for a in board.verdicts)
    waived = sum(a in wanted for a in board.waivers)
    return (f"{PREFIX} 원장 {board.ledger.key} (형식 {board.ledger.fmt}): 판정 행 {rows}, 면제 {waived}, "
            f"관계 {row['관계'] if row else '없음'}")


def check_doc_mrs(snap: dict, verdict: Verdict) -> None:
    """CP-9: 그룹 마일스톤에서 받은 문서 MR 목록으로 G14·G15를 판정한다."""
    milestone = snap["mr"]["milestone"] or {}
    slug = milestone.get("title") or "없음"
    docs = snap["doc_mrs"]
    second = [mr for mr in docs if DOC_LABEL in mr["labels"]]
    hint = f"문서 MR에 마일스톤 {slug}가 걸렸는지 보세요"
    reason = second_doc_problem(second)
    if reason:
        verdict.add(1, "G14 판정 못 함 (G15 실패) (G14)")
        verdict.add(1, f"두 번째 문서 MR {reason}. 두 번째 문서 MR에 라벨 deliverables가 있는지 보세요. {hint} (G15)")
        return
    deadline = doc_mr_created_at(second[0])
    if not any(DOC_LABEL not in mr["labels"] and mr["state"] in ("opened", "merged")
               and doc_mr_created_at(mr) <= deadline for mr in docs):
        verdict.add(1, f"첫 문서 MR 없음 (마일스톤 {slug}, 문서 저장소, 두 번째 문서 MR보다 먼저 만든 것). {hint} (G14)")


def doc_mr_created_at(mr: dict) -> datetime:
    try:
        created_at = datetime.fromisoformat(mr["created_at"].replace("Z", "+00:00"))
        if created_at.utcoffset() is None:
            raise ValueError("시간대 없음")
        return created_at
    except (ValueError, AttributeError) as exc:
        raise _lib().InputError(f"문서 MR !{mr['iid']}의 created_at 형식이 틀렸습니다") from exc


def second_doc_problem(second: list[dict]) -> str | None:
    if not second:
        return "없음"
    if len(second) != 1:
        return f"여럿 ({len(second)})"
    mr = second[0]
    if mr["state"] != "opened":
        return f"!{mr['iid']} 상태 {mr['state']} (opened여야 함)"
    if mr["draft"] is not True:
        return f"!{mr['iid']} Draft 아님"
    return None


def render(snap: dict, file_sha: str) -> tuple[int, list[str]]:
    schemas = read_schemas(TEMPLATE)
    ctx = Context(snap, [read_ledger(entry, schemas) for entry in snap["ledgers"]])
    mr = snap["mr"]
    verdict = judge_mr(ctx, mr)
    if not ctx.legacy:
        check_doc_mrs(snap, verdict)
    for board in verdict.boards:
        verdict.ledger_lines[board.ledger.key] = ledger_summary(ctx, mr, board, set(verdict.wanted))
    out = header(snap, file_sha) + [verdict.issue_line]
    out += [f"  - {f.text}" for f in verdict.findings if f.ledger is None]
    for key, line in verdict.ledger_lines.items():
        out.append(line)
        out += [f"  - {f.text}" for f in verdict.findings if f.ledger == key]
    if ctx.legacy:
        out.append(f"{PREFIX} G14·G15 판정 안 함 (스냅숏 판 1)")
    return verdict.code, out + [result_line(verdict), LIMIT]


def result_line(verdict: Verdict) -> str:
    if verdict.code == 2:
        return f"{PREFIX} 결과: 입력 오류 {sum(f.code == 2 for f in verdict.findings)}건"
    if verdict.code == 1:
        return f"{PREFIX} 결과: 실패 {len(verdict.findings)}건"
    return f"{PREFIX} 결과: 통과"


# ---------------------------------------------------------------- 짧은 경로 판정 (CP-8, CP-27)

SHORT_HEADING = "## merge 전 QA (짧은 경로)"
HOTFIX_HEADING = "## merge 뒤 QA (hotfix)"
NOTE_LINK = r"#note_([0-9]+)"
REVIEW_HEAD_LINE = re.compile(r"^리뷰 head: ([0-9a-f]{40})$", re.MULTILINE)
SHORT_FIELDS = {
    "판정 head": r"([0-9a-f]{40})",
    "시나리오": rf"(?:https?://[^\s#]+)?{NOTE_LINK}",
    "실행": None,
    "코드 리뷰": rf"끝남 — ([0-9a-f]{{40}}), [^,\s][^,]*, 격리, r[1-9][0-9]*, {NOTE_LINK}",
    "QA 판정": rf"({'|'.join(JUDGED)}) — {NOTE_LINK}",
}


def short_block(description: str, heading: str) -> dict[str, list[str]] | None:
    lib = _lib()
    lines = lib.blank_fences(lib.visible_lines(lib.normalize(description)))
    titles = [i for i, line in enumerate(lines) if line.rstrip() == heading]
    if len(titles) != 1:
        return None
    block = {name: [] for name in SHORT_FIELDS}
    for line in lines[titles[0] + 1:]:
        if line.startswith("## "):
            break
        name, sep, value = line.removeprefix("- ").partition(": ")
        if line.startswith("- ") and sep and name in block:
            block[name].append(value.rstrip())
    return block


def read_short_fields(block: dict[str, list[str]], verdict: Verdict) -> dict[str, tuple]:
    valid, invalid = {}, []
    for name, pattern in SHORT_FIELDS.items():
        values = block[name]
        if len(values) == 1:
            value = values[0]
            if pattern is None and CODE_SPAN.search(value) and EVIDENCE_LINK.search(CODE_SPAN.sub("", value)):
                valid[name] = ()
            elif pattern is not None and (match := re.fullmatch(pattern, value)):
                valid[name] = match.groups()
        if name not in valid:
            invalid.append(name)
    if "코드 리뷰" in invalid:
        invalid.remove("코드 리뷰")
        verdict.add(1, "코드 리뷰 줄 형식이 맞지 않습니다 (S5)")
    if invalid:
        verdict.add(1, f"짧은 경로 블록의 줄 형식이 맞지 않습니다: {', '.join(invalid)} (S1)")
    return valid


def short_date(value: str) -> datetime:
    try:
        stamp = datetime.fromisoformat(value)
        if stamp.utcoffset() is not None:
            return stamp
    except ValueError:
        pass
    raise _lib().InputError("짧은 경로 시각은 시간대가 있는 ISO 8601 형식이어야 합니다")


def first_push(short: dict) -> datetime:
    branch = short["mr"]["source_branch"]
    if not isinstance(branch, str) or not branch:
        raise _lib().InputError("MR source_branch가 없습니다")
    stamps = [short_date(event["created_at"]) for event in short["push_events"]
              if (data := event["push_data"]) and data["ref"] == branch and data["ref_type"] == "branch"]
    if not stamps:
        raise _lib().InputError("MR source branch의 push 이벤트가 없습니다")
    return min(stamps)


def user_note(notes: list[dict], link_id: str) -> dict | None:
    note_id = int(link_id)
    return next((note for note in notes if note["id"] == note_id and note["system"] is False), None)


def check_short_scenario(short: dict, link_id: str, push: datetime, verdict: Verdict) -> None:
    note = user_note(short["issue_notes"], link_id)
    if note is None:
        verdict.add(1, "시나리오는 닫는 issue의 일반 댓글이어야 합니다 (S3)")
    else:
        updated = short_date(note["updated_at"])
        committed = min(short_date(commit["committed_date"]) for commit in short["commits"])
        if updated >= min(committed, push):
            verdict.add(1, "시나리오 댓글 갱신 시각이 첫 커밋과 첫 push보다 앞서야 합니다 (S3)")


def check_short_head(mr: dict, expected: str, head: str | None, verdict: Verdict) -> None:
    pipeline = mr["head_pipeline"]
    if not isinstance(expected, str) or not SHA40.fullmatch(expected):
        raise _lib().InputError("MR의 판정 기준 SHA가 없습니다")
    if head is not None and head != expected:
        verdict.add(1, "판정 head가 MR의 판정 기준 SHA와 일치하지 않습니다 (S4)")
    elif pipeline is not None and pipeline["status"] != "success":
        verdict.add(1, "MR head 파이프라인 상태가 success가 아닙니다 (S4)")


def check_short_review(short: dict, review: tuple[str, str], head: str | None, verdict: Verdict) -> None:
    # 리뷰 후 코드가 바뀔 수 있다. 리뷰 대상 SHA와 댓글이 가리키는 SHA를 판정 대상과 대조한다.
    review_head, link_id = review
    if head is not None and review_head != head:
        verdict.add(1, "코드 리뷰 줄의 리뷰 head가 판정 head와 일치하지 않습니다 (S5)")
        return
    note = user_note(short["mr_notes"], link_id)
    if note is None:
        verdict.add(1, "리뷰 링크가 가리키는 MR 일반 댓글이 없습니다 (S5)")
    elif note["head_line"] is None:
        verdict.add(1, "리뷰 MR 댓글에 유효한 리뷰 head 줄이 없습니다 (S5)")
    elif note["head_line"] != review_head:
        verdict.add(1, "리뷰 MR 댓글의 리뷰 head가 코드 리뷰 줄의 head와 일치하지 않습니다 (S5)")


def short_hotfix(mr: dict, details: dict) -> bool:
    merged = mr["state"] == "merged"
    labels = details["labels"]
    if not isinstance(labels, list):
        raise _lib().InputError("MR labels가 배열이 아닙니다")
    if merged and "hotfix" not in labels:
        raise _lib().InputError("merge된 MR — hotfix가 아니면 짧은 경로로 판정하지 않습니다")
    return merged


def render_short_path(snap: dict, file_sha: str) -> tuple[int, list[str]]:
    mr, short = snap["mr"], snap["short_path"]
    verdict = Verdict()
    if not closing_issues(mr["description"]):
        raise _lib().InputError("MR 설명에 `Closes #<n>`이 없습니다(닫는 issue 없음)")
    hotfix = short_hotfix(mr, short["mr"])
    push = None if hotfix else first_push(short)
    if not hotfix and not short["commits"]:
        raise _lib().InputError("MR 커밋이 없습니다")
    heading = HOTFIX_HEADING if hotfix else SHORT_HEADING
    block = short_block(mr["description"], heading)
    if block is None:
        verdict.add(1, f"`{heading}` 블록이 하나 있어야 합니다 (S1)")
    else:
        check_short_block(mr, short, block, push, hotfix, verdict)
    return verdict.code, header(snap, file_sha) + [
        *(f"  - {finding.text}" for finding in verdict.findings), result_line(verdict), LIMIT,
    ]


def check_short_block(mr: dict, short: dict, block: dict, push: datetime | None, hotfix: bool,
                      verdict: Verdict) -> None:
    fields = read_short_fields(block, verdict)
    head, = fields.get("판정 head", (None,))
    if "QA 판정" in fields and fields["QA 판정"][0] != "통과":
        verdict.add(1, "QA 판정이 통과가 아닙니다 (S2)")
    if push is not None and "시나리오" in fields:
        check_short_scenario(short, fields["시나리오"][0], push, verdict)
    expected = short["mr"]["merge_commit_sha"] if hotfix else mr["sha"]
    check_short_head(mr, expected, head, verdict)
    if "코드 리뷰" in fields:
        check_short_review(short, fields["코드 리뷰"], head, verdict)


# ---------------------------------------------------------------- 스냅숏 (CP-9)

def load_snapshot(path: Path, short_path: bool = False) -> tuple[dict, str]:
    lib = _lib()
    try:
        data = path.read_bytes()
        snap = json.loads(data.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise lib.InputError(f"스냅숏을 읽을 수 없습니다 ({type(exc).__name__})") from exc
    keys = snapshot_keys(snap)
    missing = [k for k in keys if k not in snap]
    if missing:
        raise lib.InputError(f"스냅숏 키가 빠졌습니다: {', '.join(missing)}")
    check_snapshot_mode(snap, keys, short_path)
    changed = [f"원장 {e['project']}#{e['iid']}" for e in snap["ledgers"] if body_sha(e) != e["sha256"]]
    changed += [f"issue #{k}" for k, e in snap["issues"].items() if body_sha(e) != e["sha256"]]
    if changed:
        raise lib.InputError(f"스냅숏 본문이 받은 뒤 바뀜: {', '.join(changed)}")
    return snap, hashlib.sha256(data).hexdigest()


def check_snapshot_mode(snap: dict, keys: tuple[str, ...], short_path: bool) -> None:
    if short_path:
        if keys != SNAPSHOT_V2_KEYS or snap["mode"] != "short-path" or not isinstance(snap["short_path"], dict):
            raise _lib().InputError("스냅숏의 모드가 짧은 경로 모드와 맞지 않습니다")
        if snap["ledgers"] or snap["doc_mrs"]:
            raise _lib().InputError("짧은 경로 스냅숏의 ledgers와 doc_mrs는 빈 목록이어야 합니다")
        for key in ("mr", "issue_notes", "mr_notes", "commits", "push_events", "push_pages"):
            if key not in snap["short_path"]:
                raise _lib().InputError(f"스냅숏 키가 빠졌습니다: short_path.{key}")
    elif keys == SNAPSHOT_V2_KEYS and (snap["mode"] != "ledger" or snap["short_path"] is not None):
        raise _lib().InputError("스냅숏의 모드가 원장 모드와 맞지 않습니다")


# CP-9: 스냅숏 판별 필수 키를 고른다.
def snapshot_keys(snap: object) -> tuple[str, ...]:
    if isinstance(snap, dict):
        if "snapshot_version" not in snap and snap.get("version") == 1:
            return SNAPSHOT_KEYS
        if snap.get("snapshot_version") == SNAPSHOT_VERSION:
            return SNAPSHOT_V2_KEYS
    raise _lib().InputError(f"스냅숏 판이 1 또는 {SNAPSHOT_VERSION}이 아닙니다")


def body_sha(entry: dict) -> str:
    return hashlib.sha256((entry["description"] or "").encode("utf-8")).hexdigest()


class Glab:
    """glab api GET만 부른다. 쓰기 인자(-X, -f, -F 등)는 쓰지 않는다 (CP-9)."""

    def __init__(self, host: str, calls: list[str]) -> None:
        found = shutil.which("glab")
        if not found:
            raise _lib().InputError("glab을 찾지 못했습니다")
        self.path, self.host, self.calls = os.path.realpath(found), host, calls
        lines = self._run(["--version"], "glab --version").splitlines()
        self.version = lines[0].strip() if lines else ""

    def _run(self, args: list[str], label: str) -> str:
        self.calls.append(" ".join(["glab", *args]))
        try:
            result = subprocess.run([self.path, *args], capture_output=True, text=True, encoding="utf-8")
        except OSError as exc:
            raise _lib().InputError(f"glab 호출 실패: {label}") from exc
        if result.returncode != 0:
            raise _lib().InputError(f"glab 호출 실패 (exit {result.returncode}): {label}")
        return result.stdout

    def get(self, path: str, paginate: bool = False):
        args = ["api", "--hostname", self.host, *(["--paginate"] if paginate else []), path]
        values = json_values(self._run(args, path))
        if values is None or (not paginate and len(values) != 1):
            raise _lib().InputError(f"glab 응답이 JSON이 아닙니다: {path}")
        if paginate:
            return [item for page in values for item in (page if isinstance(page, list) else [page])]
        return values[0]

    def get_with_headers(self, path: str) -> tuple[str, str]:
        response = self._run(["api", "--hostname", self.host, "-i", path], path)
        headers, _, body = response.partition("\n\n")
        return headers, body


def json_values(text: str) -> list | None:
    """JSON 값 하나 이상(`--paginate`는 쪽마다 배열을 이어 찍는다)."""
    decoder, values, i = json.JSONDecoder(), [], 0
    while True:
        while i < len(text) and text[i].isspace():
            i += 1
        if i >= len(text):
            return values or None
        try:
            value, i = decoder.raw_decode(text, i)
        except json.JSONDecodeError:
            return None
        values.append(value)


def pick_mr(raw: dict, project: str) -> dict:
    milestone, pipeline = raw.get("milestone"), raw.get("head_pipeline")
    return {
        "project": project, "iid": raw["iid"], "sha": raw.get("sha"), "target_branch": raw.get("target_branch"),
        "state": raw.get("state"), "draft": bool(raw.get("draft")),
        "milestone": {"title": milestone.get("title")} if milestone else None,
        "description": raw.get("description") or "",
        "head_pipeline": {"sha": pipeline.get("sha"), "status": pipeline.get("status")} if pipeline else None,
        "merged_at": raw.get("merged_at"),
    }


def pick_issue(raw: dict) -> dict:
    description = raw.get("description") or ""
    return {"iid": raw["iid"], "labels": list(raw.get("labels") or []), "description": description,
            "sha256": hashlib.sha256(description.encode("utf-8")).hexdigest()}


def pick_ledger(raw: dict, project: str) -> dict:
    entry = {"project": project, "iid": raw["iid"], "title": raw.get("title"), "state": raw.get("state")}
    return entry | pick_issue(raw)


@dataclass
class FetchArgs:
    mr: str
    out: Path
    clone: str | None
    ledgers_in: str | None
    host: str | None


def config_values(path: Path) -> dict:
    try:
        with path.open("rb") as f:
            return tomllib.load(f).get("git", {})
    except (OSError, tomllib.TOMLDecodeError) as exc:
        print(f"{PREFIX} {_config.read_error(path, exc)}", file=sys.stderr)
        raise _lib().InputError("과제 설정(project.toml)을 읽을 수 없습니다") from exc


def filled(value: object) -> str | None:
    return value if isinstance(value, str) and value and not _lib().PLACEHOLDER.match(value) else None


def resolve_sources(args: FetchArgs) -> tuple[str, dict]:
    """(호스트, 원장 저장소 출처). glab을 부르기 전에 정한다."""
    path = _config.config_path()
    if path is None and not (args.host and args.ledgers_in):
        print(f"{PREFIX} {_config.missing_message()}", file=sys.stderr)
        raise _lib().InputError("과제 설정(project.toml)을 찾지 못했습니다")
    git_cfg = config_values(path) if path else {}
    source_hint = f" (설정 파일: {path.absolute()})" if path else ""
    host = args.host or filled(git_cfg.get("host"))
    if not host:
        raise _lib().InputError(f"GitLab 호스트가 없습니다. --host를 주거나 project.toml `[git] host`를 채우세요{source_hint}")
    if args.ledgers_in:
        return host, {"project": args.ledgers_in, "from": "--ledgers-in"}
    group, repo = filled(git_cfg.get("group")), filled(git_cfg.get("ledger_repo"))
    if not (group and repo):
        raise _lib().InputError("project.toml `[git] ledger_repo`를 채우세요 (경로 = [git] group/ledger_repo)" + source_hint)
    return host, {"project": f"{group}/{repo}", "from": "설정 [git] ledger_repo"}


def fetch(args: FetchArgs) -> Path:
    """GitLab에서 받아 스냅숏을 저장하고 경로를 돌려준다. 실패하면 InputError(스냅숏 없음)."""
    lib = _lib()
    match = re.fullmatch(r"(.+)!(\d+)", args.mr)
    if not match:
        raise lib.InputError("--mr은 <저장소 경로>!<iid> 형식입니다")
    project, iid = match.group(1), int(match.group(2))
    host, source = resolve_sources(args)
    calls: list[str] = []
    glab = Glab(host, calls)
    enc = quote(project, safe="")
    default_branch = glab.get(f"projects/{enc}").get("default_branch")
    mr = pick_mr(glab.get(f"projects/{enc}/merge_requests/{iid}"), project)
    issues = {str(n): pick_issue(glab.get(f"projects/{enc}/issues/{n}")) for n in closing_issues(mr["description"])}
    ledgers = fetch_ledgers(glab, source["project"], mr)
    related, ancestry = fetch_substitutes(glab, args, project, mr, ledgers, issues, calls)
    doc_mrs = fetch_doc_mrs(glab, source["project"], mr)
    snap = {
        "snapshot_version": SNAPSHOT_VERSION, "mode": "ledger", "doc_mrs": doc_mrs, "short_path": None,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "host": host, "harness": lib.harness_version(), "glab": {"path": glab.path, "version": glab.version},
        "ledgers_source": source, "mr": mr, "default_branch": default_branch, "ledgers": ledgers,
        "related_mrs": related, "issues": issues, "ancestry": ancestry, "calls": calls,
    }
    return write_snapshot(args.out, repo_name(project), iid, snap)


# CP-9: 짧은 경로에서만 읽는 GitLab 자료를 스냅숏 판 2에 넣는다.
def fetch_short_path(args: FetchArgs) -> Path:
    lib = _lib()
    match = re.fullmatch(r"(.+)!(\d+)", args.mr)
    if not match:
        raise lib.InputError("--mr은 <저장소 경로>!<iid> 형식입니다")
    project, iid = match.group(1), int(match.group(2))
    host, source = resolve_sources(args)
    if "/" not in project and source["from"] != "--ledgers-in":
        project = f"{source['project'].rsplit('/', 1)[0]}/{project}"
    if project == source["project"]:
        raise lib.InputError("문서 저장소 MR에는 --short-path를 쓰지 않습니다")
    calls: list[str] = []
    glab = Glab(host, calls)
    project_path = f"projects/{quote(project, safe='')}"
    mr_path = f"{project_path}/merge_requests/{iid}"
    raw = glab.get(mr_path)
    mr = pick_mr(raw, project)
    if raw["head_pipeline"] is not None and mr["head_pipeline"] is None:
        raise lib.InputError("MR head_pipeline을 읽을 수 없습니다")
    closes = closing_issues(mr["description"])
    reject_short_ledger(glab, source["project"], mr, closes)
    details = {key: raw[key] for key in ("source_branch", "labels", "merge_commit_sha")}
    hotfix = short_hotfix(mr, details)
    issue_paths = {str(n): f"{project_path}/issues/{n}" for n in closes}
    issues = {key: pick_issue(glab.get(path)) for key, path in issue_paths.items()}
    short = fetch_short_evidence(glab, project_path, mr_path, issue_paths, details, hotfix)
    snap = {
        "snapshot_version": SNAPSHOT_VERSION, "mode": "short-path", "doc_mrs": [], "short_path": short,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "host": host, "harness": lib.harness_version(), "glab": {"path": glab.path, "version": glab.version},
        "ledgers_source": source, "mr": mr, "default_branch": glab.get(project_path).get("default_branch"),
        "ledgers": [], "related_mrs": {}, "issues": issues, "ancestry": [], "calls": calls,
    }
    return write_snapshot(args.out, repo_name(project), iid, snap)


def reject_short_ledger(glab: Glab, ledger_project: str, mr: dict, closes: list[int]) -> None:
    if not closes:
        raise _lib().InputError("MR 설명에 `Closes #<n>`이 없습니다(닫는 issue 없음)")
    repo = repo_name(mr["project"])
    refs = {f"{repo}#{n}" for n in closes}
    path = f"projects/{quote(ledger_project, safe='')}/issues?labels=ledger&state=all&per_page=100"
    schemas = read_schemas(TEMPLATE)
    for raw in glab.get(path, paginate=True):
        body = raw.get("description")
        if not isinstance(body, str) or not body.strip():
            continue
        ledger = read_ledger(pick_ledger(raw, ledger_project), schemas)
        if ledger.work is None:
            continue
        if any(row.get("저장소 issue") in refs for row in ledger.work.rows) or is_related(ledger, repo, mr["iid"]):
            raise _lib().InputError("워크 패키지 MR — --short-path를 쓰지 않습니다")


def pick_note(raw: dict) -> dict:
    return {key: raw[key] for key in ("id", "created_at", "updated_at", "system")}


def pick_review_note(raw: dict) -> dict:
    match = REVIEW_HEAD_LINE.search(_lib().normalize(raw["body"]))
    return pick_note(raw) | {"head_line": match.group(1) if match else None}


def fetch_short_evidence(glab: Glab, project_path: str, mr_path: str, issue_paths: dict,
                         details: dict, hotfix: bool) -> dict:
    query = "sort=asc&per_page=100"
    issue_notes = [
        pick_note(note) for key, path in issue_paths.items()
        for note in glab.get(f"{path}/notes?{query}", paginate=True)
        if note.get("noteable_iid", int(key)) == int(key)
    ]
    mr_notes = [pick_review_note(note) for note in glab.get(f"{mr_path}/notes?{query}", paginate=True)]
    commits = [{"committed_date": commit["committed_date"]} for commit in
               glab.get(f"{mr_path}/commits?per_page=100", paginate=True)]
    events, pages = ([], 0) if hotfix else fetch_push_events(glab, project_path)
    return {"mr": details, "issue_notes": issue_notes, "mr_notes": mr_notes, "commits": commits,
            "push_events": events, "push_pages": pages}


def fetch_push_events(glab: Glab, project_path: str) -> tuple[list[dict], int]:
    path = f"{project_path}/events?action=pushed&sort=asc&per_page=100"
    page, pages, events = "1", set(), []
    while page:
        if not re.fullmatch(r"[1-9][0-9]*", page) or page in pages:
            raise _lib().InputError("push 이벤트 응답의 X-Next-Page가 잘못됐습니다")
        pages.add(page)
        headers, body = glab.get_with_headers(f"{path}&page={page}")
        next_page = re.search(r"^X-Next-Page:[ \t]*([^\n]*)$", headers, re.MULTILINE | re.IGNORECASE)
        values = json_values(body)
        if next_page is None or values is None or len(values) != 1 or not isinstance(values[0], list):
            raise _lib().InputError("push 이벤트 응답의 머리 또는 JSON 배열을 읽을 수 없습니다")
        events.extend(pick_push_event(raw) for raw in values[0])
        page = next_page.group(1).strip()
    return events, len(pages)


def pick_push_event(raw: dict) -> dict:
    data = raw.get("push_data")
    return {"created_at": raw["created_at"],
            "push_data": {key: data.get(key) for key in ("ref", "ref_type")} if data else None}


def fetch_ledgers(glab: Glab, ledger_project: str, mr: dict) -> list[dict]:
    if not mr["milestone"]:
        return []
    path = (f"projects/{quote(ledger_project, safe='')}/issues?labels=ledger"
            f"&milestone={quote(mr['milestone']['title'] or '', safe='')}&state=all&per_page=100")
    return [pick_ledger(raw, ledger_project) for raw in glab.get(path, paginate=True)]


# CP-9: 문서 저장소의 마일스톤 MR 목록을 받는다.
def fetch_doc_mrs(glab: Glab, ledger_project: str, mr: dict) -> list[dict]:
    if not mr["milestone"]:
        return []
    slug = quote(mr["milestone"]["title"] or "", safe="")
    page_size = 100
    path = f"projects/{quote(ledger_project, safe='')}/merge_requests?milestone={slug}&state=all&per_page={page_size}"
    raw_mrs = glab.get(path)
    if not isinstance(raw_mrs, list):
        raise _lib().InputError(f"문서 MR 목록이 배열이 아닙니다: {path}")
    if len(raw_mrs) == page_size:
        raise _lib().InputError(f"문서 MR 목록이 {page_size}개여서 다음 페이지가 있을 수 있습니다")
    return [pick_doc_mr(raw) for raw in raw_mrs]


def pick_doc_mr(raw: dict) -> dict:
    milestone = raw["milestone"]
    return {**{key: raw[key] for key in ("iid", "state", "draft", "labels", "created_at")},
            "milestone": {"title": milestone["title"]} if milestone else None}


def substitute_children(ledgers: list[dict], repo: str, iid: int) -> tuple[bool, list[int]]:
    """(이 MR 행이 `갈음`인 원장이 있는가, 그 원장 갈음 줄의 자손 iid)."""
    is_sub, children, schemas = False, [], read_schemas(TEMPLATE)
    for ledger in (read_ledger(e, schemas) for e in ledgers):
        if ledger.replaced or ledger.schema is None:
            continue
        if any(r["저장소"] == repo and r["MR"] == f"!{iid}" and r["관계"] == "갈음" for r in mr_rows(ledger)):
            is_sub = True
            for line in ledger.lines:
                match = SUB_LOOSE.match(line.strip().removeprefix("- "))
                if match and int(match.group(1)) == iid and int(match.group(2)) not in children:
                    children.append(int(match.group(2)))
    return is_sub, children


def fetch_substitutes(glab: Glab, args: FetchArgs, project: str, mr: dict, ledgers: list[dict],
                      issues: dict, calls: list[str]) -> tuple[dict, list[dict]]:
    is_sub, children = substitute_children(ledgers, repo_name(project), mr["iid"])
    if not is_sub:
        return {}, []
    if not args.clone:
        raise _lib().InputError("이 MR 행이 갈음입니다. 조상 관계를 재려면 --clone <MR 저장소 로컬 clone>을 주세요")
    enc, related, ancestry = quote(project, safe=""), {}, []
    for child_iid in children:
        child = pick_mr(glab.get(f"projects/{enc}/merge_requests/{child_iid}"), project)
        related[str(child_iid)] = child
        for n in closing_issues(child["description"]):
            issues.setdefault(str(n), pick_issue(glab.get(f"projects/{enc}/issues/{n}")))
        fetch_chain(glab, enc, repo_name(project), mr, child, issues)
        ancestry.append(measure_ancestry(args.clone, mr["sha"], child["sha"], calls))
    return related, ancestry


def fetch_chain(glab: Glab, enc: str, repo: str, mr: dict, child: dict, issues: dict) -> None:
    """A5 사슬 중간 issue를 판정과 같은 순서로 받아 `issues`에 넣는다. 이미 있는 issue는 다시 받지 않는다."""
    def lookup(key: str) -> dict:
        if key not in issues:
            issues[key] = pick_issue(glab.get(f"projects/{enc}/issues/{key}"))
        return issues[key]

    follow_chain(repo, closing_issues(child["description"]), set(closing_issues(mr["description"])), lookup)


def run_git(clone: str, args: list[str], calls: list[str]) -> int:
    calls.append(" ".join(["git", "-C", clone, *args]))
    try:
        return subprocess.run(["git", "-C", clone, *args], capture_output=True).returncode
    except OSError as exc:
        raise _lib().InputError("git을 부를 수 없습니다") from exc


def measure_ancestry(clone: str, ancestor: str, descendant: str, calls: list[str]) -> dict:
    for sha in (ancestor, descendant):
        if run_git(clone, ["cat-file", "-e", f"{sha}^{{commit}}"], calls) != 0:
            raise _lib().InputError(f"clone에 현재 head {sha}가 없습니다. `git fetch` 뒤 다시 돌리세요")
    code = run_git(clone, ["merge-base", "--is-ancestor", ancestor, descendant], calls)
    if code not in (0, 1):
        raise _lib().InputError(f"git merge-base가 실패했습니다 (exit {code})")
    return {"ancestor": ancestor, "descendant": descendant, "exit": code}


def write_snapshot(out: Path, repo: str, iid: int, snap: dict) -> Path:
    stamp = snap["fetched_at"].replace("-", "").replace(":", "")
    path = out / f"gate-{repo}-{iid}-{stamp}.json"
    try:
        out.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as f:
            f.write(json.dumps(snap, ensure_ascii=False, indent=2) + "\n")
    except FileExistsError as exc:
        raise _lib().InputError(f"같은 이름의 스냅숏이 있습니다(덮어쓰지 않음): {path.name}") from exc
    except OSError as exc:
        raise _lib().InputError("스냅숏을 저장할 수 없습니다") from exc
    return path


# ---------------------------------------------------------------- 실행

def first_visible_line(text: str) -> str:
    return next((line.strip() for line in _lib().visible_lines(text) if line.strip()), "")


def read_body(path: str) -> str:
    lib = _lib()
    try:
        return lib.decode(Path(path).read_bytes())
    except (OSError, lib.InputError) as exc:
        raise lib.InputError(f"{path}: {exc}") from exc


# CP-8: 저장소 issue 파일 머리의 저장소#번호와 기존 완료 조건 표로 원장 일감·AC 행을 대조한다.
def check_issue_file(path: str, board: Board, verdict: Verdict) -> None:
    lib = _lib()
    try:
        text = read_body(path)
    except lib.InputError as exc:
        verdict.add(2, str(exc))
        return
    problems: list[str] = []
    issue = lib.check_issue(text, problems)
    match = ISSUE_FILE_HEAD.fullmatch(first_visible_line(text))
    if not match:
        problems.append("첫 줄에 `<저장소>#<번호>`가 없습니다")
    if problems:
        for problem in problems:
            verdict.add(2, f"{path}: {problem}")
        return
    for ac_id in issue.table.ac_ids:
        if ac_id not in board.verdicts:
            verdict.add(1, f"AC 행 없음 {ac_id} ({path})")
    ref = match.group(1)
    if not any(row["저장소 issue"] == ref for row in board.ledger.work.rows):
        verdict.add(1, f"일감 행 없음 {ref} ({path})")


# CP-8: 원장 본문 파일에 게이트와 같은 입력 규칙을 적용한다.
def check_ledger_file(path: str, issues: list[str]) -> int:
    try:
        body = read_body(path)
    except _lib().InputError as exc:
        return fail_input(str(exc))
    ledger = read_ledger({"description": body, "project": "", "iid": ""})
    verdict = Verdict()
    if ledger.replaced:
        print(f"{PREFIX} 대체된 원장, 검사 제외")
    elif ledger_input_ok(ledger, verdict, False):
        for board in select_one(ledger, verdict):
            for issue in issues:
                check_issue_file(issue, board, verdict)
    for finding in verdict.findings:
        print(f"  - {finding.text}")
    print(result_line(verdict))
    print(LIMIT)
    return verdict.code


def snapshot_header(path: str | None) -> str | None:
    """읽을 수 있는 스냅숏이면 stdout 머리의 파일 sha256 줄."""
    data = _lib().read_or_none(path)
    return None if data is None else f"{PREFIX} 스냅숏 sha256 {hashlib.sha256(data).hexdigest()}"


def fail_input(message: str, header: str | None = None) -> int:
    if header:
        print(header)
    print(f"{PREFIX} 입력 오류: {message}")
    print(f"{PREFIX} 결과: 입력 오류 1건")
    print(LIMIT)
    return 2


class _Parser(argparse.ArgumentParser):
    header: str | None = None

    def error(self, message: str) -> None:  # 인자 오류도 exit 2와 한계 문장으로 끝낸다
        sys.exit(fail_input(message, self.header))


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = _Parser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--mr", help="<저장소 경로>!<iid>")
    parser.add_argument("--out", help="스냅숏을 둘 실행 폴더")
    parser.add_argument("--clone", help="MR 저장소 로컬 clone (이 MR 행이 갈음일 때)")
    parser.add_argument("--ledgers-in", help="원장 저장소 GitLab 경로 (과제 설정 [git] ledger_repo를 덮음)")
    parser.add_argument("--host", help="GitLab 호스트 (없으면 과제 설정 [git] host)")
    mode.add_argument("--from-snapshot", help="저장한 스냅숏 파일로 다시 판정")
    mode.add_argument("--ledger-file", help="쓸 원장 본문 파일을 검사")
    parser.add_argument("--short-path", action="store_true", help="merge 전 QA 또는 hotfix 짧은 경로 판정")
    parser.add_argument("--issue", action="append", default=[], help="원장과 대조할 저장소 issue 파일")
    parser.header = snapshot_header(_lib().argv_value(sys.argv[1:] if argv is None else argv, "--from-snapshot"))
    args = parser.parse_args(argv)
    if args.mr and not args.out:
        parser.error("--mr과 --out을 함께 줍니다")
    if args.issue and not args.ledger_file:
        parser.error("--issue는 --ledger-file과 함께 줍니다")
    if args.short_path and args.ledger_file:
        parser.error("--short-path는 --mr 또는 --from-snapshot과 함께 줍니다")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.ledger_file is not None:
        return check_ledger_file(args.ledger_file, args.issue)
    lib = _lib()
    receive = fetch_short_path if args.short_path else fetch
    try:
        path = Path(args.from_snapshot) if args.from_snapshot else receive(
            FetchArgs(args.mr, Path(args.out), args.clone, args.ledgers_in, args.host))
    except (lib.InputError, KeyError, TypeError, AttributeError) as exc:
        print(f"{PREFIX} 스냅숏 파일 없음 / 실행 harness {lib.harness_version()}", file=sys.stderr)
        reason = (str(exc) if isinstance(exc, lib.InputError)
                  else f"GitLab 응답 형식이 틀렸습니다 ({type(exc).__name__}: {exc})")
        return fail_input(reason)
    print(f"{PREFIX} 스냅숏 파일 {path} / 실행 harness {lib.harness_version()}", file=sys.stderr)
    try:
        # 실시간 조회도 저장한 스냅숏을 다시 읽어 판정한다. 원격 상태가 달라져도 같은 입력으로 판정을 재현할 수 있다.
        snap, file_sha = load_snapshot(path, args.short_path)
        judge = render_short_path if args.short_path else render
        code, out = judge(snap, file_sha)
    except lib.InputError as exc:
        return fail_input(str(exc), snapshot_header(str(path)))
    except (KeyError, TypeError, AttributeError) as exc:
        return fail_input(f"스냅숏 형식이 틀렸습니다 ({type(exc).__name__}: {exc})", snapshot_header(str(path)))
    print("\n".join(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
