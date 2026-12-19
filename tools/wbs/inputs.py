"""WBS 틀·활동 행을 검사하고, 계획 파일의 공통 구간을 날짜로 펼친다."""

from __future__ import annotations

import re
import tomllib
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

from tools.plan import planfile


# CP-21: 틀에서 읽는 값과 엔진이 정한 칸 구성의 경계.
COLUMNS = (
    "wbs번호", "stage", "group", "activity", "deliverables", "owner", "repeat",
    "plan_start", "plan_end", "plan_days", "weight", "actual_start", "actual_end",
    "done", "status", "plan_progress", "note", "key", "work_package",
)
ROLES = ("master", "wbs", "progress", "holidays")
STATES = ("repeat", "done", "late", "draft", "doing", "start_late", "waiting")
LIGHTS = ("green", "yellow", "red")
SECTIONS = ("milestones", "groups", "externals")
DAY = timedelta(days=1)
DATE_FORMAT = "yyyy-mm-dd"


class InputError(Exception):
    def __init__(self, message: str, code: int = 2):
        super().__init__(message)
        self.code = code


def calendar_date(value: object) -> date:
    if type(value) is date:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return date.fromisoformat(value)
    raise ValueError("YYYY-MM-DD")


def read_toml(path: Path, version: str) -> dict:
    try:
        with path.open("rb") as stream:
            data = tomllib.load(stream)
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        raise InputError(f"{path}: TOML 읽기 실패") from None
    if type(data.get(version)) is not int or data[version] != 1:
        raise InputError(f"{version}: 정수 1 필요")
    return data


def valid_text(value: object) -> bool:
    return (
        isinstance(value, str) and len(value) <= 32767
        and ILLEGAL_CHARACTERS_RE.search(value) is None
    )


def strings(table: dict, required: tuple[str, ...], location: str,
            optional: tuple[str, ...] = ()) -> None:
    for key in required + optional:
        value = table.get(key, "" if key in optional else None)
        if not valid_text(value):
            raise InputError(f"{location}.{key}: 문자열 필요")


def array(data: dict, key: str) -> list[dict]:
    rows = data.get(key, [])
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise InputError(f"{key}: 표 배열 필요")
    return rows


def read_layout(path: Path) -> dict:
    layout = read_toml(path, "layout_format")
    strings(layout, ("title", "period_note"), "layout")
    for path_parts, keys in (
        (("sheets",), ROLES),
        (("labels",), (*COLUMNS, "assumed")),
        (("labels", "state"), STATES),
        (("labels", "light"), LIGHTS),
        (("sections",), SECTIONS),
    ):
        table = layout
        for part in path_parts:
            table = table.get(part)
            if not isinstance(table, dict):
                raise InputError(f"{'.'.join(path_parts)}: 표 필요")
        strings(table, keys, ".".join(path_parts))
    validate_layout_names(layout)
    layout["holidays"] = read_holidays(layout)
    return layout


def validate_layout_names(layout: dict) -> None:
    names = [layout["sheets"][role] for role in ROLES]
    if any(not name.strip() or len(name) > 31 or re.search(r'[\\/*?:\[\]]', name)
           or name.startswith("'") or name.endswith("'") for name in names):
        raise InputError("sheets: 엑셀 시트 이름 형식")
    if len({name.casefold() for name in names}) != len(names):
        raise InputError("sheets: 시트 이름 겹침")
    stages = layout.get("stages")
    if not isinstance(stages, list) or not stages:
        raise InputError("stages: 단계 이름 배열 필요")
    if any(not valid_text(stage) or not stage.strip() for stage in stages):
        raise InputError("stages: 단계 이름 필요")
    if len({stage.casefold() for stage in stages}) != len(stages):
        raise InputError("stages: 단계 이름 겹침", 1)
    if not layout["labels"]["key"].strip():
        raise InputError("labels.key: 행 키 머리 글자 필요")


def read_holidays(layout: dict) -> list[dict]:
    holidays = array(layout, "holidays")
    for index, holiday in enumerate(holidays, 1):
        location = f"holidays[{index}]"
        strings(holiday, ("name", "kind"), location)
        try:
            holiday["date"] = calendar_date(holiday.get("date"))
        except ValueError:
            raise InputError(f"{location}.date: 날짜 형식") from None
    return holidays


def working_day(day: date, holidays: set[date]) -> bool:
    return day.weekday() < 5 and day not in holidays


def shift_workdays(day: date, count: int, step: timedelta, holidays: set[date]) -> date:
    for _ in range(count):
        day += step
        while not working_day(day, holidays):
            day += step
    return day


def segment_dates(segment: dict, phases: dict, holidays: set[date]) -> tuple[date, date]:
    pivot = calendar_date(planfile.effective_date(phases[segment["milestone"]]))
    # 기준일이 휴일이면 직전 근무일을 기준점으로 삼고, 그날부터 앞뒤 근무일 수를 센다.
    while not working_day(pivot, holidays):
        pivot -= DAY
    return (
        shift_workdays(pivot, segment["before"], -DAY, holidays),
        shift_workdays(pivot, segment["after"], DAY, holidays),
    )


def explicit_dates(row: dict) -> tuple[date | None, date | None]:
    if "start" not in row and "end" not in row:
        if row.get("repeat"):
            return None, None
        raise InputError("start: 날짜 또는 공통 구간 필요", 1)
    dates = []
    for key in ("start", "end"):
        if key not in row:
            raise InputError(f"{key}: 시작·끝 모두 필요", 1)
        try:
            dates.append(calendar_date(row[key]))
        except ValueError:
            raise InputError(f"{key}: 날짜 형식") from None
    start, end = dates
    if end < start:
        raise InputError("end: 시작보다 빠름", 1)
    return start, end


def resolve_rows(data: dict, layout: dict, plan: dict) -> dict[str, list[dict]]:
    grouped = defaultdict(list)
    seen = set()
    errors = []
    lookups = {
        "group": {group["name"] for group in data["groups"]},
        "stage": set(layout["stages"]),
        "segment": planfile.indexed_rows(plan, "segments"),
        "wp": planfile.indexed_rows(plan, "work_packages"),
    }
    for index, row in enumerate(data["rows"], 1):
        try:
            validate_row(row, lookups, seen)
            grouped[row["group"]].append(row)
        except InputError as error:
            key = str(row.get("key", index)).replace("\r", r"\r").replace("\n", r"\n")
            errors.append(InputError(f"rows[{key}].{error}", error.code))
    if errors:
        raise InputError("\n".join(map(str, errors)), max(error.code for error in errors))
    resolve_segments(grouped, lookups["segment"], plan, layout)
    return grouped


def validate_row(row: dict, lookups: dict, seen: set) -> None:
    required = ("key", "group", "stage", "activity", "owner")
    optional = ("deliverables", "repeat", "segment", "wp")
    for key in required + optional:
        if not valid_text(row.get(key, "" if key in optional else None)):
            raise InputError(f"{key}: 문자열 필요")
    if not row["key"].strip():
        raise InputError("key: 빈 행 키", 1)
    if row["key"] in seen:
        raise InputError("key: 겹침", 1)
    seen.add(row["key"])
    for key, allowed in lookups.items():
        if key in row and row[key] not in allowed:
            raise InputError(f"{key}: 목록에 없음", 1)
    if "segment" not in row:
        row["start"], row["end"] = explicit_dates(row)
    elif "start" in row or "end" in row:
        raise InputError("segment: 시작·끝과 함께 쓸 수 없음", 1)


def resolve_segments(grouped: dict, segments: dict, plan: dict, layout: dict) -> None:
    phases = planfile.indexed_rows(plan, "phases")
    holidays = {holiday["date"] for holiday in layout["holidays"]}
    dates = {}
    for rows in grouped.values():
        for row in rows:
            if "segment" in row:
                key = row["segment"]
                if key not in dates:
                    try:
                        dates[key] = segment_dates(segments[key], phases, holidays)
                    except OverflowError:
                        raise InputError(f"rows[{row['key']}].segment: 날짜 범위", 1) from None
                row["start"], row["end"] = dates[key]


def read_rows(path: Path, layout: dict, plan: dict) -> list[tuple[dict, list[dict]]]:
    data = read_toml(path, "rows_format")
    data["groups"] = array(data, "groups")
    data["rows"] = array(data, "rows")
    seen = set()
    for index, group in enumerate(data["groups"], 1):
        strings(group, ("name", "summary"), f"groups[{index}]")
        name = group["name"]
        folded_name = name.casefold()
        if not name.strip() or folded_name in seen:
            raise InputError(f"groups[{index}].name: 비어 있거나 겹침", 1)
        seen.add(folded_name)
    grouped = resolve_rows(data, layout, plan)
    return [(group, grouped[group["name"]]) for group in data["groups"]]
