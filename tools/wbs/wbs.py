#!/usr/bin/env python3
"""계획 파일에서 WBS 엑셀을 만드는 명령."""

from __future__ import annotations

import argparse
import os
import sys
from copy import copy
from itertools import count
from pathlib import Path
from tempfile import NamedTemporaryFile
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

from openpyxl import load_workbook
from openpyxl.utils.cell import coordinate_to_tuple
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl.writer.excel import ExcelWriter

# Allow both python tools/wbs/wbs.py and python -m tools.wbs.wbs.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.plan import config, planfile
from tools.wbs.inputs import InputError, calendar_date, read_layout, read_rows
from tools.wbs.workbook import COLUMN, KEY_HEADER, Group, build_workbook, place_groups


HUMAN_COLUMNS = ("actual_start", "actual_end", "done", "note")
STYLE_FIELDS = ("number_format", "font", "fill", "alignment", "border", "protection", "quotePrefix")


def prior_cells(book) -> dict:
    name = book.defined_names.get(KEY_HEADER)
    destination = next(name.destinations, None) if name is not None else None
    if destination is None:
        raise InputError("이전 파일에 행 키 칸 없음", 1)
    title = destination[0].replace("''", "'")
    if title not in book.sheetnames:
        raise InputError("이전 파일에 행 키 칸 없음", 1)
    sheet = book[title]
    header, column = coordinate_to_tuple(destination[1].replace("$", ""))
    if sheet.cell(header, column).value in (None, ""):
        raise InputError("이전 파일에 행 키 칸 없음", 1)
    cells = {}
    for row in range(header + 1, sheet.max_row + 1):
        key = sheet.cell(row, column).value
        if key not in (None, ""):
            if key in cells:
                raise InputError("이전 파일에 행 키 겹침", 1)
            cells[key] = tuple(sheet[f"{COLUMN[field]}{row}"] for field in HUMAN_COLUMNS)
    return cells


def preserve(book, wbs_name: str, groups: list[Group], path: Path, drop: set[str]) -> int:
    try:
        previous = load_workbook(path)
    except (OSError, BadZipFile, InvalidFileException, ParseError, ValueError, KeyError):
        raise InputError("이전 파일: xlsx 읽기 실패") from None
    try:
        cells = prior_cells(previous)
        new_rows = {
            activity["key"]: row
            for group in groups for row, activity in zip(group.rows, group.activities)
        }
        lost = [key for key, values in cells.items()
                if key not in new_rows and key not in drop
                and any(cell.value not in (None, "") for cell in values)]
        if lost:
            lines = ("보존 못 함: " + str(key).replace("\r", r"\r").replace("\n", r"\n") for key in lost)
            raise InputError("\n".join(lines), 1)
        sheet = book[wbs_name]
        matching = [key for key in new_rows if key in cells]
        for key in matching:
            copy_human_cells(sheet, new_rows[key], cells[key])
        return len(matching)
    finally:
        previous.close()


def copy_human_cells(sheet, row: int, source_cells: tuple) -> None:
    for key, source in zip(HUMAN_COLUMNS, source_cells):
        target = sheet[f"{COLUMN[key]}{row}"]
        target.value = source.value
        target.data_type = source.data_type
        for field in STYLE_FIELDS:
            setattr(target, field, copy(getattr(source, field)))


def save_new(book, out: Path, version: int) -> Path:
    try:
        with NamedTemporaryFile(dir=out, prefix=".wbs-", suffix=".tmp") as temp:
            with ZipFile(temp, "w", ZIP_DEFLATED) as archive:
                # Workbook.save() would replace the plan's modified date with the current time.
                ExcelWriter(book, archive).write_data()
            temp.flush()
            for number in count(1):
                target = out / f"wbs-v{version}-r{number}.xlsx"
                try:
                    os.link(temp.name, target)
                except FileExistsError:
                    continue
                return target
    except OSError:
        raise InputError("출력 폴더: xlsx 저장 실패") from None


def build(args: argparse.Namespace) -> int:
    config.load(args.config)
    plan = planfile.read_plan(args.plan)
    layout = read_layout(args.layout)
    groups = place_groups(read_rows(args.rows, layout, plan))
    if not args.out.is_dir():
        raise InputError("출력 폴더 없음")
    try:
        base = calendar_date(args.base_date) if args.base_date is not None else None
    except ValueError:
        raise InputError("base-date: 날짜 형식") from None
    book = build_workbook(plan, layout, groups, base)
    preserved = 0
    if args.previous is not None:
        preserved = preserve(book, layout["sheets"]["wbs"], groups, args.previous, set(args.drop))
    target = save_new(book, args.out, plan["version"])
    print(f"만듦 {target}")
    print(f"보존 {preserved}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="WBS 엑셀 도구")
    parser.add_argument("--config", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("build")
    command.add_argument("--config", type=Path, default=argparse.SUPPRESS)
    for option in ("plan", "layout", "rows", "out"):
        command.add_argument(f"--{option}", type=Path, required=True)
    command.add_argument("--previous", type=Path)
    command.add_argument("--drop", action="append", default=[])
    command.add_argument("--base-date")
    try:
        return build(parser.parse_args(argv))
    except (InputError, planfile.PlanError) as error:
        print(error)
        return error.code
    except config.ConfigError as error:
        print(error)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
