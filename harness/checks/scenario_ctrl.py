"""QA 시나리오 대조 짝 검사 (F-PL-06 9.2). 표준 라이브러리만 쓴다.

1단계 QA 시나리오 작성 뒤 마스터가 손으로 돌린다(git hook·CI 아님). 결과는 1단계 QA 리뷰어 입력에 넣는다.

    python3 <project>/harness/checks/scenario_ctrl.py <시나리오 파일>...

- Markdown 표 중 머리에 `기대 결과` 열이 있는 표만 본다. 행 번호는 첫 열 `#` 값(파일 안에서 겹치지 않는 정수).
- 기대 결과 칸 첫머리 표지: `[없음]`(같은 칸에 `대조: #<행>` 하나 이상), `[양성]`, `[base]`, `[없음 아님]`.
- exit 1(파일마다 걸린 행): `[없음]` 행에 `대조: #n`이 없거나, 가리킨 행이 없거나 `[양성]`·`[base]`가 아님.
  표지 없는 행의 기대 결과에 `없음`·`없다`가 있거나 낱말로 선 숫자 `0`이 있음(바로 앞 `exit`·`exit `·`exit=`은 뺌).
- exit 2: 파일을 못 읽음, UTF-8 아님, `기대 결과` 표가 하나도 없음, 한 파일 안 행 번호 겹침(또는 정수 아님).
  여러 파일이면 가장 큰 exit. exit 0: 그 밖.
- 출력: 걸린 행마다 `<파일>:<줄> #<행> <이유>` 한 줄, 끝에 한계 문장.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

LIMIT = "이 검사는 표지와 짝만 본다. 대조 절차가 실제로 양성을 잡는지는 보지 않는다."
EXPECTED = "기대 결과"
NUMBER = "#"
# 표지 (F-PL-06 9.1). 기대 결과 칸 첫머리.
NONE, POSITIVE, BASE, NOT_NONE = "[없음]", "[양성]", "[base]", "[없음 아님]"
MARKS = (NOT_NONE, NONE, POSITIVE, BASE)
CONTROLS = (POSITIVE, BASE)
CONTROL_REF = re.compile(r"대조: #(\d+(?:, #\d+)*)")
NONE_WORDS = ("없음", "없다")
# 낱말로 선 `0`: 바로 앞이 숫자·로마자·`.`·`#`가 아니고, 바로 뒤가 숫자·`.`가 아님. 바로 앞 `exit `·`exit=`은 뺌.
# (바로 앞 `exit`는 로마자 `t`라 첫 조건에서 이미 빠진다.)
STANDALONE_ZERO = re.compile(r"(?<![0-9A-Za-z.#])(?<!exit )(?<!exit=)0(?![0-9.])")
FENCE = re.compile(r"^\s*(```|~~~)")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
SEPARATOR = re.compile(r"^:?-+:?$")


@dataclass
class Row:
    number: int
    line: int  # 1부터
    expected: str

    @property
    def mark(self) -> str | None:
        return next((m for m in MARKS if self.expected.startswith(m)), None)


@dataclass
class Result:
    code: int = 0
    lines: list[str] = field(default_factory=list)


def split_cells(line: str) -> list[str]:
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def visible_lines(text: str) -> list[str]:
    """HTML 주석과 울타리 코드 블록 안을 빈 줄로 바꾼 줄 목록. 줄 번호는 원문과 같다."""
    lines = HTML_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text).split("\n")
    fence = False
    for i, line in enumerate(lines):
        if FENCE.match(line):
            fence, lines[i] = not fence, ""
        elif fence:
            lines[i] = ""
    return lines


def is_table_start(lines: list[str], i: int) -> bool:
    return (i + 1 < len(lines) and lines[i].lstrip().startswith("|") and lines[i + 1].lstrip().startswith("|")
            and all(SEPARATOR.match(c) for c in split_cells(lines[i + 1])))


def read_rows(lines: list[str]) -> tuple[list[tuple[str, int, str]], int]:
    """머리에 `기대 결과`가 있는 모든 표의 행 (첫 열 칸, 줄 번호, 기대 결과 칸)과 그런 표의 수."""
    rows, tables, i = [], 0, 0
    while i < len(lines):
        if not is_table_start(lines, i):
            i += 1
            continue
        header, j = split_cells(lines[i]), i + 2
        column = header.index(EXPECTED) if EXPECTED in header else None
        tables += column is not None
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            cells = split_cells(lines[j])
            if column is not None:
                rows.append((cells[0], j + 1, cells[column] if column < len(cells) else ""))
            j += 1
        i = j
    return rows, tables


def parse_file(text: str, name: str) -> tuple[dict[int, Row], list[str]]:
    """(행 번호 → 행, 입력 오류)."""
    raw, tables = read_rows(visible_lines(text))
    if not tables:
        return {}, [f"{name}: 입력 오류: `{EXPECTED}` 표가 없습니다"]
    rows: dict[int, Row] = {}
    errors = []
    for cell, line, expected in raw:
        if not re.fullmatch(r"\d+", cell):
            errors.append(f"{name}:{line} 입력 오류: 행 번호(`{NUMBER}` 열)가 정수가 아닙니다 (`{cell}`)")
        elif int(cell) in rows:
            errors.append(f"{name}:{line} 입력 오류: 행 번호 #{cell}이 {rows[int(cell)].line}줄과 겹칩니다")
        else:
            rows[int(cell)] = Row(int(cell), line, expected)
    return rows, errors


def none_row_problem(row: Row, rows: dict[int, Row]) -> str | None:
    refs = [int(n) for m in CONTROL_REF.finditer(row.expected) for n in re.findall(r"\d+", m.group(1))]
    if not refs:
        return f"`{NONE}` 행에 `대조: #<행>`이 없습니다"
    bad = [f"#{n}" for n in refs if n not in rows or rows[n].mark not in CONTROLS]
    if bad:
        return f"대조 {', '.join(bad)}가 없는 행이거나 `{POSITIVE}`·`{BASE}` 행이 아닙니다"
    return None


def unmarked_problem(row: Row) -> str | None:
    words = [w for w in NONE_WORDS if w in row.expected]
    reasons = [f"표지 없이 `{w}`" for w in words]
    if STANDALONE_ZERO.search(row.expected):
        reasons.append("표지 없이 낱말로 선 `0`")
    return "; ".join(reasons) + f" (없음 기대면 `{NONE}`과 `대조: #<행>`, 아니면 `{NOT_NONE}`)" if reasons else None


def check_file(name: str) -> Result:
    try:
        text = Path(name).read_bytes().decode("utf-8-sig")
    except OSError:
        return Result(2, [f"{name}: 입력 오류: 파일을 읽을 수 없습니다"])
    except UnicodeDecodeError:
        return Result(2, [f"{name}: 입력 오류: UTF-8이 아닙니다 (UTF-8로 저장하세요)"])
    rows, errors = parse_file(text.replace("\r\n", "\n").replace("\r", "\n"), name)
    if errors:
        return Result(2, errors)
    result = Result()
    for row in sorted(rows.values(), key=lambda r: r.line):
        mark = row.mark
        problem = none_row_problem(row, rows) if mark == NONE else unmarked_problem(row) if mark is None else None
        if problem:
            result.code = 1
            result.lines.append(f"{name}:{row.line} #{row.number} {problem}")
    return result


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # 인자 오류도 exit 2와 한계 문장으로 끝낸다
        print(f"입력 오류: {message}")
        print(LIMIT)
        sys.exit(2)


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", metavar="시나리오 파일")
    args = parser.parse_args(argv)
    code = 0
    for name in args.files:
        result = check_file(name)
        code = max(code, result.code)
        if result.lines:
            print("\n".join(result.lines))
    print(LIMIT)
    return code


if __name__ == "__main__":
    sys.exit(main())
