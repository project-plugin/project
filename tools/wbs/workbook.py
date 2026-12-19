"""계획과 활동 행에서 네 역할 시트와 동적 수식 범위를 만든다."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter, quote_sheetname
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName

from tools.plan.planfile import effective_date

from .inputs import COLUMNS, DAY, DATE_FORMAT, LIGHTS, ROLES


COLUMN = {key: get_column_letter(index) for index, key in enumerate(COLUMNS, 1)}
KEY_HEADER = "_wbs_key_header"
HEADER = 6
BASE = "$B$4"
WEEK = 7 * DAY
NUMBER = "0.00"
BAR_COLORS = ("D9D9D9", "4472C4", "9DC3E6", "FFF2CC")
LIGHT_COLORS = ("C6EFCE", "FFEB9C", "FFC7CE")

# CP-21: 이번 판의 신호등 경계와 입력 실적률 선택지.
LIGHT_THRESHOLDS = (-5, -15)
DONE_VALUES = (0, 50, 100)


@dataclass(frozen=True)
class Group:
    info: dict
    activities: list[dict]
    header: int

    @property
    def rows(self) -> range:
        return range(self.header + 1, self.header + 1 + len(self.activities))

    @property
    def has_regular(self) -> bool:
        return any(not activity.get("repeat") for activity in self.activities)


def place_groups(rows: list[tuple[dict, list[dict]]]) -> list[Group]:
    groups = []
    header = HEADER + 1
    for info, activities in rows:
        groups.append(Group(info, activities, header))
        header += len(activities) + 1
    return groups


def text_cells(sheet, row: int, values, *, start: int = 1) -> None:
    for column, value in enumerate(values, start):
        if value is not None:
            cell = sheet.cell(row, column, value)
            if isinstance(value, str):
                cell.data_type = "s"


def formula_text(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def criterion(value: str) -> str:
    # Excel이 이름에 든 *와 ?를 와일드카드로 해석하면 다른 작업도 합산된다. 이스케이프 문자 ~부터 처리한다.
    escaped = value.replace("~", "~~").replace("*", "~*").replace("?", "~?")
    return formula_text("=" + escaped)


def columns_range(key: str, rows: range, sheet=None) -> str:
    col = COLUMN[key]
    prefix = "" if sheet is None else quote_sheetname(sheet.title) + "!"
    return f"{prefix}${col}${rows.start}:${col}${rows.stop - 1}"


def ref(sheet, address: str) -> str:
    return f"{quote_sheetname(sheet.title)}!{address}"


def fill(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def stripe(sheet, row: int, cols: int, color: str = "DCE6F1") -> None:
    for column in range(1, cols + 1):
        cell = sheet.cell(row, column)
        cell.fill = fill(color)
        cell.font = Font(bold=True)


def date_columns(sheet, row: int, *cols: str) -> None:
    for col in cols:
        sheet[f"{col}{row}"].number_format = DATE_FORMAT


def progress_values(empty: str, planned: str, actual: str, plan_cell: str,
                    actual_cell: str, diff_cell: str, labels: dict) -> tuple[str, ...]:
    green, yellow, red = (formula_text(labels[key]) for key in LIGHTS)
    upper, lower = LIGHT_THRESHOLDS
    return (
        f'=IF({empty},"",{planned})',
        f'=IF({empty},"",{actual})',
        f'=IF({empty},"",{actual_cell}-{plan_cell})',
        f'=IF({empty},"",IF({diff_cell}>={upper},{green},IF({diff_cell}>={lower},{yellow},{red})))',
    )


def summary_format(sheet, row: int, light: str, labels: dict, *, weight: str | None = None) -> None:
    if weight is not None:
        address = f"{weight}{row}"
        sheet.conditional_formatting.add(
            address, FormulaRule(formula=[f"ABS({address}-100)>1E-9"], fill=fill(LIGHT_COLORS[2]))
        )
    address = f"{light}{row}"
    for key, color in zip(LIGHTS, LIGHT_COLORS):
        sheet.conditional_formatting.add(
            address, FormulaRule(formula=[f"{address}={formula_text(labels[key])}"], fill=fill(color))
        )


def dates_in(groups: list[Group], key: str) -> list[date]:
    return [
        activity[key] for group in groups for activity in group.activities
        if activity[key] is not None
    ]


def weeks_in(groups: list[Group]) -> list[date]:
    starts = dates_in(groups, "start")
    if not starts:
        return []
    first = min(starts)
    monday = first - first.weekday() * DAY
    last = max(dates_in(groups, "end"))
    return [monday + offset * WEEK for offset in range((last - monday) // WEEK + 1)]


def months_in(plan: dict, groups: list[Group]) -> list[date]:
    project = plan["project"]
    phase_dates = [date.fromisoformat(effective_date(phase)) for phase in plan.get("phases", [])]
    first = min([date.fromisoformat(project["start"]), *dates_in(groups, "start"), *phase_dates])
    last = max([date.fromisoformat(project["end"]), *dates_in(groups, "end"), *phase_dates])
    count = (last.year - first.year) * 12 + last.month - first.month + 1
    return [
        date(first.year + (first.month - 1 + n) // 12, (first.month - 1 + n) % 12 + 1, 1)
        for n in range(count)
    ]


def draw_holidays(sheet, holidays: list[dict]) -> str:
    text_cells(sheet, 1, ("날짜", "요일", "이름", "구분"))
    stripe(sheet, 1, 4)
    for row, holiday in enumerate(holidays, 2):
        text_cells(sheet, row, (holiday["date"], None, holiday["name"], holiday["kind"]))
        sheet[f"B{row}"] = f'=TEXT(A{row},"ddd")'
        date_columns(sheet, row, "A")
    sheet.column_dimensions["A"].width = 14
    sheet.column_dimensions["C"].width = 24
    return f",{ref(sheet, f'$A$2:$A${len(holidays) + 1}')}" if holidays else ""


def draw_wbs_head(sheet, layout: dict, plan: dict, weeks: list[date], base: date | None) -> None:
    sheet.merge_cells("A1:S1")
    text_cells(sheet, 1, (layout["title"],))
    sheet["A1"].font = Font(bold=True, size=16)
    sheet.merge_cells("A2:S2")
    text_cells(sheet, 2, (layout["period_note"],))
    kickoff = plan["project"].get("kickoff")
    text_cells(sheet, 3, ("착수일", date.fromisoformat(kickoff) if kickoff else None))
    text_cells(sheet, 4, ("기준일", base))
    if base is None:
        sheet["B4"] = "=TODAY()"
    date_columns(sheet, 3, "B")
    date_columns(sheet, 4, "B")
    sheet.merge_cells("A5:S5")
    done = layout["labels"]["done"]
    text_cells(sheet, 5, (f"계획 일수는 평일 기준이며, 실적 날짜·{done}·비고는 직접 입력합니다.",))
    text_cells(sheet, HEADER, [layout["labels"][key] for key in COLUMNS] + weeks)
    stripe(sheet, HEADER, len(COLUMNS) + len(weeks))
    for col, width in zip(COLUMN.values(), (11, 18, 20, 32, 20, 14, 12, 14, 14, 12,
                                            12, 14, 14, 12, 18, 14, 28, 16, 20)):
        sheet.column_dimensions[col].width = width
    for index in range(len(COLUMNS) + 1, len(COLUMNS) + len(weeks) + 1):
        sheet.cell(HEADER, index).number_format = "mm-dd"
        sheet.column_dimensions[get_column_letter(index)].width = 8
    sheet.column_dimensions[COLUMN["key"]].hidden = True
    sheet.freeze_panes = f"E{HEADER + 1}"
    sheet.parent.defined_names.add(
        DefinedName(KEY_HEADER, attr_text=ref(sheet, f'${COLUMN["key"]}${HEADER}'))
    )


def draw_activity(sheet, row: int, number: str, activity: dict, group: Group,
                  holidays: str, states: dict) -> None:
    text_cells(sheet, row, (
        number, activity["stage"], activity["group"], activity["activity"], activity.get("deliverables"),
        activity["owner"], activity.get("repeat"), activity["start"], activity["end"],
    ))
    text_cells(sheet, row, (activity["key"], activity.get("wp")), start=len(COLUMNS) - 1)
    repeated = f'G{row}<>""'
    start, end = f"H{row}", f"I{row}"
    days = f"J{row}"
    total = columns_range("plan_days", group.rows)
    sheet[days] = f'=IF({repeated},"",MAX(NETWORKDAYS({start},{end}{holidays}),1))'
    sheet[f"K{row}"] = f'=IF({repeated},"",{days}/SUM({total})*100)'
    sheet[f"P{row}"] = (
        f'=IF({repeated},"",IF({BASE}<{start},0,IF({BASE}>={end},100,'
        f'NETWORKDAYS({start},{BASE}{holidays})/{days}*100)))'
    )
    sheet[f"O{row}"] = activity_status(row, repeated, states)
    date_columns(sheet, row, "H", "I", "L", "M")
    for col in "KNP":
        sheet[f"{col}{row}"].number_format = NUMBER


def activity_status(row: int, repeated: str, states: dict) -> str:
    conditions = (
        (repeated, "repeat"), (f"N{row}=100", "done"), (f"{BASE}>I{row}", "late"),
        (f"N{row}=50", "draft"), (f'L{row}<>""', "doing"),
        (f"{BASE}>=H{row}", "start_late"),
    )
    expression = formula_text(states["waiting"])
    for condition, key in reversed(conditions):
        expression = f"IF({condition},{formula_text(states[key])},{expression})"
    return "=" + expression


def gantt_format(sheet, rows: range, weeks: list[date]) -> None:
    if not weeks:
        return
    row = rows.start
    first = get_column_letter(len(COLUMNS) + 1)
    last = get_column_letter(len(COLUMNS) + len(weeks))
    week = f"{first}${HEADER}"
    end = f'IF($M{row}="",{BASE},$M{row})'
    area = f"{first}{row}:{last}{rows.stop - 1}"
    formulas = (
        f'$G{row}<>""',
        f'AND(ISNUMBER($L{row}),{end}>=$L{row},$L{row}<={week}+6,{end}>={week})',
        f'AND(ISNUMBER($H{row}),$H{row}<={week}+6,$I{row}>={week})',
        f'AND({week}<={BASE},{BASE}<={week}+6)',
    )
    for formula, color in zip(formulas, BAR_COLORS):
        sheet.conditional_formatting.add(
            area, FormulaRule(formula=[formula], fill=fill(color), stopIfTrue=True)
        )


def group_dates(sheet, group: Group) -> None:
    if group.has_regular:
        repeat = columns_range("repeat", group.rows)
        for key, function in (("plan_start", "MINIFS"), ("plan_end", "MAXIFS")):
            sheet[f"{COLUMN[key]}{group.header}"] = (
                f'=_xlfn.{function}({columns_range(key, group.rows)},{repeat},"")'
            )


def weighted(rows: range, weight: str, value: str, sheet=None) -> str:
    if not rows:
        return "0"
    return f"SUMPRODUCT({columns_range(weight, rows, sheet)},{columns_range(value, rows, sheet)})"


def draw_group(sheet, group: Group, number: int, lights: dict, width: int) -> None:
    row, rows = group.header, group.rows
    text_cells(sheet, row, (number, None, group.info["name"]))
    group_dates(sheet, group)
    for key in ("plan_days", "weight"):
        sheet[f"{COLUMN[key]}{row}"] = f"=SUM({columns_range(key, rows)})" if rows else 0
    formulas = progress_values(
        f"J{row}=0", f'{weighted(rows, "weight", "plan_progress")}/100',
        f'{weighted(rows, "weight", "done")}/100', f"P{row}", f"N{row}", f"Q{row}", lights,
    )
    for col, formula in zip("PNQO", formulas):
        sheet[f"{col}{row}"] = formula
    date_columns(sheet, row, "H", "I")
    for col in "KNPQ":
        sheet[f"{col}{row}"].number_format = NUMBER
    stripe(sheet, row, width)
    summary_format(sheet, row, "O", lights, weight="K")


def draw_wbs(sheet, layout: dict, plan: dict, groups: list[Group], holidays: str,
             base: date | None) -> None:
    weeks = weeks_in(groups)
    draw_wbs_head(sheet, layout, plan, weeks, base)
    done_list = formula_text(",".join(map(str, DONE_VALUES)))
    validation = DataValidation(type="list", formula1=done_list, allow_blank=True, showErrorMessage=True)
    for number, group in enumerate(groups, 1):
        draw_group(sheet, group, number, layout["labels"]["light"], len(COLUMNS) + len(weeks))
        if not group.rows:
            continue
        for index, (row, activity) in enumerate(zip(group.rows, group.activities), 1):
            draw_activity(sheet, row, f"{number}.{index}", activity, group, holidays, layout["labels"]["state"])
        gantt_format(sheet, group.rows, weeks)
        validation.add(columns_range("done", group.rows).replace("$", ""))
    if validation.sqref:
        sheet.add_data_validation(validation)


def activities_range(groups: list[Group]) -> range:
    populated = [group.rows for group in groups if group.rows]
    return range(populated[0].start, populated[-1].stop) if populated else range(0)


def stage_lines(sheet, row: int, groups: list[Group], stages: list[str], wbs) -> None:
    rows = activities_range(groups)
    for group in groups:
        header = group.header
        sheet[f"B{row}"] = "=" + ref(wbs, f"C{header}")
        if group.has_regular:
            for column, source in zip("CDEF", "HIPN"):
                sheet[f"{column}{row}"] = "=" + ref(wbs, f"{source}{header}")
        date_columns(sheet, row, "C", "D")
        for col in "EF":
            sheet[f"{col}{row}"].number_format = NUMBER
        stripe(sheet, row, sheet.max_column)
        row += 1
        present = {activity["stage"] for activity in group.activities}
        for stage in stages:
            if stage in present:
                draw_stage(sheet, row, group.info["name"], stage, rows, wbs)
                row += 1


def draw_stage(sheet, row: int, group: str, stage: str, rows: range, wbs) -> None:
    text_cells(sheet, row, (stage,), start=2)
    criteria = ",".join((
        columns_range("group", rows, wbs), criterion(group),
        columns_range("stage", rows, wbs), criterion(stage),
        columns_range("repeat", rows, wbs), '""',
    ))
    for col, key, function in (("C", "plan_start", "MINIFS"), ("D", "plan_end", "MAXIFS")):
        span = columns_range(key, rows, wbs)
        sheet[f"{col}{row}"] = f'=IF(COUNTIFS({criteria})=0,"",_xlfn.{function}({span},{criteria}))'
    date_columns(sheet, row, "C", "D")


def draw_phase(sheet, row: int, phase: dict, label: str, months: list[date]) -> None:
    day = date.fromisoformat(effective_date(phase))
    name = phase["name"]
    if phase.get("status") == "assumed":
        name = f"{name} {label}"
    text_cells(sheet, row, (phase["id"], name, day))
    date_columns(sheet, row, "C")
    col = months.index(day.replace(day=1)) + 7
    sheet.cell(row, col, "◆")


def draw_master(sheet, layout: dict, plan: dict, groups: list[Group], wbs) -> None:
    sheet.merge_cells("A1:F1")
    sheet.merge_cells("A2:F2")
    text_cells(sheet, 1, (layout["title"],))
    sheet["A1"].font = Font(bold=True, size=16)
    text_cells(sheet, 2, (layout["period_note"],))
    text_cells(sheet, 3, ("기준일",))
    sheet["B3"] = "=" + ref(wbs, BASE)
    date_columns(sheet, 3, "B")
    months = months_in(plan, groups)
    labels = layout["labels"]
    text_cells(sheet, 4, ("ID", "이름", labels["plan_start"], labels["plan_end"],
                          labels["plan_progress"], "실적 진척", *months))
    for index, width in enumerate((16, 30, 14, 14, 14, 14, *([10] * len(months))), 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
        if index >= 7:
            sheet.cell(4, index).number_format = "yyyy-mm"
    stripe(sheet, 4, sheet.max_column)
    row = 5
    for section, kind in (("milestones", "milestone"), ("groups", None), ("externals", "external")):
        text_cells(sheet, row, (layout["sections"][section],))
        stripe(sheet, row, sheet.max_column)
        row += 1
        if kind is None:
            stage_lines(sheet, row, groups, layout["stages"], wbs)
            row = sheet.max_row + 1
            continue
        for phase in plan.get("phases", []):
            if phase["kind"] == kind:
                draw_phase(sheet, row, phase, labels["assumed"], months)
                row += 1
    sheet.freeze_panes = "G5"


def group_progress(sheet, row: int, group: Group, wbs, lights: dict) -> None:
    text_cells(sheet, row, (None, group.info["summary"]))
    source = group.header
    sheet[f"A{row}"] = "=" + ref(wbs, f"C{source}")
    sheet[f"D{row}"] = "=" + ref(wbs, f"K{source}")
    if group.rows:
        days = columns_range("plan_days", group.rows, wbs)
        done = columns_range("done", group.rows, wbs)
        end = columns_range("plan_end", group.rows, wbs)
        sheet[f"C{row}"] = f"=COUNT({days})"
        expired = f'{days},">0",{end},"<"&{ref(wbs, BASE)}'
        sheet[f"I{row}"] = f"=COUNTIFS({expired})-COUNTIFS({expired},{done},100)"
    else:
        sheet[f"C{row}"] = sheet[f"I{row}"] = 0
    for col, result in zip("EFGH", "PNQO"):
        address = ref(wbs, f"{result}{source}")
        sheet[f"{col}{row}"] = f'=IF(C{row}=0,"",{address})'
    for col in "DEFG":
        sheet[f"{col}{row}"].number_format = NUMBER
    summary_format(sheet, row, "H", lights, weight="D")


def total_progress(sheet, row: int, groups: list[Group], wbs, lights: dict) -> None:
    text_cells(sheet, row, ("계",))
    for col in "CDI":
        sheet[f"{col}{row}"] = f"=SUM({col}2:{col}{row - 1})" if groups else 0
    rows = activities_range(groups)
    denominator = "0"
    numerators = ["0", "0"]
    if rows:
        keys = columns_range("key", rows, wbs)
        days = columns_range("plan_days", rows, wbs)
        denominator = f'SUMIF({keys},"<>",{days})'
        numerators = [
            f'SUMPRODUCT(--({keys}<>""),{days},{columns_range(key, rows, wbs)})'
            for key in ("plan_progress", "done")
        ]
    formulas = progress_values(
        f"{denominator}=0", *(f"{value}/{denominator}" for value in numerators),
        f"E{row}", f"F{row}", f"G{row}", lights,
    )
    for col, formula in zip("EFGH", formulas):
        sheet[f"{col}{row}"] = formula
    for col in "DEFG":
        sheet[f"{col}{row}"].number_format = NUMBER
    stripe(sheet, row, 9)
    summary_format(sheet, row, "H", lights)


def draw_progress(sheet, groups: list[Group], wbs, labels: dict) -> None:
    lights = labels["light"]
    late = labels["state"]["late"]
    text_cells(sheet, 1, ("과제", "요약", "활동 수", "가중치 합", "계획 진척", "실적 진척",
                          "차이", "신호등", f"{late} 활동 수"))
    stripe(sheet, 1, 9)
    for col, width in zip("ABCDEFGHI", (24, 36, 12, 14, 14, 14, 12, 16, 16)):
        sheet.column_dimensions[col].width = width
    for row, group in enumerate(groups, 2):
        group_progress(sheet, row, group, wbs, lights)
    total_progress(sheet, len(groups) + 2, groups, wbs, lights)
    sheet.freeze_panes = "C2"


def build_workbook(plan: dict, layout: dict, groups: list[Group], base: date | None) -> Workbook:
    book = Workbook()
    book.remove(book.active)
    master, wbs, progress, holidays = (book.create_sheet(layout["sheets"][role]) for role in ROLES)
    updated = datetime.combine(date.fromisoformat(plan["updated"]), time())
    book.properties.created = book.properties.modified = updated
    holiday_ref = draw_holidays(holidays, layout["holidays"])
    draw_wbs(wbs, layout, plan, groups, holiday_ref, base)
    draw_master(master, layout, plan, groups, wbs)
    draw_progress(progress, groups, wbs, layout["labels"])
    return book
