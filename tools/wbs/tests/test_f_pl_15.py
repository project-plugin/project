"""F-PL-15 명세의 합성 입력과 독립 워크북 검사."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import copy, deepcopy
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side

FIXTURES = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).resolve().parents[3]
CLI = ROOT / "tools/wbs/wbs.py"
PLAN_FIXTURES = ROOT / "tools/plan/tests/fixtures"
BASE = {"a": date(2032, 1, 22), "b": date(2034, 1, 24)}
OLD_SEGMENT = date(2032, 4, 16), date(2032, 4, 26)
NEW_SEGMENT = date(2032, 4, 29), date(2032, 5, 10)
PEOPLE = "LMNQ"
STYLES = ("number_format", "font", "fill", "alignment", "border", "protection", "quotePrefix")
DAY = timedelta(days=1)


def toml(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def dump_rows(data, path):
    lines = ["rows_format = 1"]
    for table in ("groups", "rows"):
        for row in data[table]:
            lines.append(f"\n[[{table}]]")
            lines.extend(f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in row.items())
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def activity_rows(sheet):
    return {cell.value: cell.row for cell in sheet["R"][6:] if cell.value is not None}


def group_rows(sheet):
    return {row[2].value: row[0].row for row in sheet.iter_rows(min_row=7) if type(row[0].value) is int}


def calendar(value):
    return value.date() if isinstance(value, datetime) else value


def planned(row):
    if "segment" in row:
        return OLD_SEGMENT
    return tuple(date.fromisoformat(row[key]) if key in row else None for key in ("start", "end"))


def row_metrics(row, base, holidays, actual_start, done):
    if row.get("repeat"):
        return None, None, "repeat"
    start, end = planned(row)
    days = max(working_days(start, end, holidays), 1)
    if base < start:
        progress = 0
    elif base >= end:
        progress = 100
    else:
        progress = working_days(start, base, holidays) / days * 100
    if done == 100:
        state = "done"
    elif base > end:
        state = "late"
    elif done == 50:
        state = "draft"
    elif actual_start:
        state = "doing"
    elif base >= start:
        state = "start_late"
    else:
        state = "waiting"
    return days, progress, state


def working_days(start, end, holidays):
    days = (start + n * DAY for n in range((end - start).days + 1))
    return sum(day.weekday() < 5 and day not in holidays for day in days)


def light_for(difference):
    if difference >= -5:
        return "green"
    return "yellow" if difference >= -15 else "red"


def cell_snapshot(cell):
    return (cell.value, cell.data_type, *(copy(getattr(cell, attr)) for attr in STYLES))


def book_snapshot(book):
    return [
        (
            [tuple(cell_snapshot(cell) for cell in row) for row in sheet.rows],
            sorted(map(str, sheet.merged_cells.ranges)),
            [(key, dim.width, dim.hidden) for key, dim in sheet.column_dimensions.items()],
            [(str(item.sqref), sheet.conditional_formatting[item]) for item in sheet.conditional_formatting],
            sheet.data_validations.dataValidation,
        )
        for sheet in book.worksheets
    ]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def span_refs(formula):
    return set(re.findall(r"\$([A-Z]+)\$(\d+):\$[A-Z]+\$(\d+)", formula))


class WbsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def inputs(self, side):
        return toml(FIXTURES / f"{side}-layout.toml"), toml(FIXTURES / f"{side}-rows.toml")

    def command(self, side, out, *, rows=None, plan=None, layout=None, previous=None,
                drop=(), base=None):
        cmd = [
            sys.executable, str(CLI), "build",
            "--plan", str(plan or PLAN_FIXTURES / f"{side}.toml"),
            "--layout", str(layout or FIXTURES / f"{side}-layout.toml"),
            "--rows", str(rows or FIXTURES / f"{side}-rows.toml"), "--out", str(out),
            "--base-date", (base or BASE[side]).isoformat(),
        ]
        if previous is not None:
            cmd.extend(("--previous", str(previous)))
        for key in drop:
            cmd.extend(("--drop", key))
        return cmd

    def run_build(self, side, out, **options):
        return subprocess.run(self.command(side, out, **options), cwd=self.root, capture_output=True,
                              text=True, encoding="utf-8", timeout=30)

    def make(self, side, out, **kwargs):
        out.mkdir(exist_ok=True)
        result = self.run_build(side, out, **kwargs)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        made, preserved = result.stdout.splitlines()
        self.assertTrue(made.startswith("만듦 "), made)
        self.assertRegex(preserved, r"^보존 \d+$")
        target = Path(made.removeprefix("만듦 "))
        self.assertTrue(target.is_file())
        return target

    def recalculate(self, source):
        executable = shutil.which("soffice")
        self.assertIsNotNone(executable, "soffice is required to recalculate WBS formulas")
        out = Path(tempfile.mkdtemp(dir=self.root))
        profile = (self.root / "calc-profile").as_uri()
        result = subprocess.run(
            [executable, f"-env:UserInstallation={profile}", "--headless", "--calc",
             "--convert-to", "xlsx", "--outdir", str(out), str(source)],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[:1600])
        target = out / source.name
        self.assertTrue(target.is_file(), result.stdout + result.stderr)
        return load_workbook(target, data_only=True)

    def assert_no_errors(self, book):
        errors = {(sheet.title, cell.coordinate, cell.value) for sheet in book.worksheets
                  for row in sheet.rows for cell in row if cell.data_type == "e"}
        self.assertEqual(errors, set())

    def expected_blank_formulas(self, formulas, values, layout, data):
        master, wbs, progress, _ = formulas.worksheets
        numbered_rows = activity_rows(wbs)
        expected = {(wbs.title, f"{col}{numbered_rows[row['key']]}")
                    for row in data["rows"] if row.get("repeat") for col in "JKP"}
        current_group = None
        groups = {row["name"] for row in data["groups"]}
        regular = Counter(row["group"] for row in data["rows"] if not row.get("repeat"))
        regular_stage = {(row["group"], row["stage"]) for row in data["rows"] if not row.get("repeat")}
        for line in values[master.title].iter_rows(min_row=5):
            name = line[1].value
            if name in groups:
                current_group = name
            if name in layout["stages"] and (current_group, name) not in regular_stage:
                expected.update((master.title, f"{col}{line[1].row}") for col in "CD")
        for name, row in group_rows(wbs).items():
            if not regular[name]:
                expected.update((wbs.title, f"{col}{row}") for col in "NOPQ")
        for row, group in enumerate(data["groups"], 2):
            if not regular[group["name"]]:
                expected.update((progress.title, f"{col}{row}") for col in "EFGH")
        if not regular:
            expected.update((progress.title, f"{col}{progress.max_row}") for col in "EFGH")
        return expected

    def check_blanks(self, raw, calc, layout, data):
        actual = {(sheet.title, cell.coordinate) for sheet in raw.worksheets
                  for row in sheet.rows for cell in row
                  if cell.data_type == "f" and calc[sheet.title][cell.coordinate].value is None}
        self.assertEqual(actual, self.expected_blank_formulas(raw, calc, layout, data))

    def test_f_pl_15_ac1_four_sheets_and_recalculated_cells(self):
        for side in ("a", "b"):
            with self.subTest(side=side):
                layout, data = self.inputs(side)
                target = self.make(side, self.root / side)
                self.assertEqual(list(target.parent.iterdir()), [target])
                raw, calc = load_workbook(target), self.recalculate(target)
                self.assertEqual(raw.sheetnames, list(layout["sheets"].values()))
                self.assert_no_errors(calc)
                self.check_blanks(raw, calc, layout, data)
                wbs = calc.worksheets[1]
                numbered_rows = activity_rows(wbs)
                for row in data["rows"]:
                    self.assertEqual(wbs[f"S{numbered_rows[row['key']]}"].value, row.get("wp"))
                if side == "a":
                    self.assertEqual(wbs[f"J{numbered_rows['a-01']}"].value, 1)
                    self.assertIsInstance(wbs[f"K{numbered_rows['a-01']}"].value, (float, int))
                starts, ends = zip(*(planned(row) for row in data["rows"]))
                first = min(day for day in starts if day is not None)
                last = max(day for day in ends if day is not None)
                self.assertEqual(calendar(wbs["T6"].value), first - first.weekday() * DAY)
                self.assertEqual(calendar(wbs.cell(6, wbs.max_column).value), last - last.weekday() * DAY)

    def test_f_pl_15_ac1_repeat_only_groups_and_missing_prefix_control(self):
        layout, data = self.inputs("a")
        repeat = next(row for row in data["rows"] if row.get("repeat"))
        data["groups"].append({"name": "합성 추가", "summary": "합성"})
        data["rows"].append(dict(repeat, key="repeat-only", group="합성 추가"))
        for case in ("mixed", "all"):
            with self.subTest(case=case):
                if case == "all":
                    data["rows"] = [row for row in data["rows"] if row.get("repeat")]
                rows = dump_rows(data, self.root / f"{case}.toml")
                target = self.make("a", self.root / case, rows=rows)
                raw, calc = load_workbook(target), self.recalculate(target)
                self.assert_no_errors(calc)
                self.check_blanks(raw, calc, layout, data)
                progress = calc.worksheets[2]
                self.assertEqual(progress[f"D{progress.max_row - 1}"].value, 0)
                if case == "all":
                    self.assertEqual([progress[f"{col}{progress.max_row}"].value for col in "CDI"], [0, 0, 0])
        original = self.make("a", self.root / "prefix")
        broken = load_workbook(original)
        for sheet in broken.worksheets:
            for row in sheet.rows:
                for cell in row:
                    if cell.data_type == "f":
                        cell.value = cell.value.replace("_xlfn.", "")
        modified = self.root / "missing-prefix.xlsx"
        broken.save(modified)
        calc = self.recalculate(modified)
        self.assertTrue(any(cell.value == "#NAME?" for sheet in calc.worksheets for row in sheet.rows for cell in row))

    def test_f_pl_15_ac2_rule_values_and_signal_boundaries(self):
        for side in ("a", "b"):
            with self.subTest(side=side):
                layout, data = self.inputs(side)
                target = self.make(side, self.root / side)
                raw = load_workbook(target)
                wbs = raw.worksheets[1]
                numbered_rows = activity_rows(wbs)
                people = self.add_status_inputs(wbs, data, BASE[side])
                group_start = next(iter(group_rows(wbs).values()))
                light = wbs[f"O{group_start}"].value
                boundary = raw.create_sheet("boundary")
                for idx, delta in enumerate((-5, -5.01, -15, -15.01), 1):
                    boundary[f"A{idx}"] = delta
                    boundary[f"B{idx}"] = light.replace(f"J{group_start}=0", "FALSE").replace(f"Q{group_start}", f"A{idx}")
                example = self.root / f"{side}-edited.xlsx"
                raw.save(example)
                calc = self.recalculate(example)
                values = calc.worksheets[1]
                holidays = {date.fromisoformat(item["date"]) for item in layout["holidays"]}
                metrics = {row["key"]: row_metrics(row, BASE[side], holidays, *people.get(row["key"], (None, None)))
                           for row in data["rows"]}
                totals = Counter()
                for row in data["rows"]:
                    totals[row["group"]] += metrics[row["key"]][0] or 0
                for row in data["rows"]:
                    key = row["key"]
                    actual_row = numbered_rows[key]
                    days, progress, state = metrics[key]
                    weight = None if days is None else days / totals[row["group"]] * 100
                    self.assertEqual(values[f"J{actual_row}"].value, days)
                    self.assertEqual(values[f"O{actual_row}"].value, layout["labels"]["state"][state])
                    self.assert_optional_number(values[f"P{actual_row}"].value, progress)
                    self.assert_optional_number(values[f"K{actual_row}"].value, weight)
                for group in group_rows(values).values():
                    self.assertAlmostEqual(values[f"K{group}"].value, 100, delta=1e-9)
                self.assertEqual(set(state for _, _, state in metrics.values()), set(layout["labels"]["state"]))
                labels = layout["labels"]["light"]
                self.assertEqual([calc["boundary"][f"B{idx}"].value for idx in range(1, 5)],
                                 [labels[k] for k in ("green", "yellow", "yellow", "red")])

    def add_status_inputs(self, wbs, data, base):
        numbered = activity_rows(wbs)
        active = [row["key"] for row in data["rows"] if not row.get("repeat") and planned(row)[0] <= base <= planned(row)[1]]
        expired = [row["key"] for row in data["rows"] if not row.get("repeat") and planned(row)[1] < base]
        self.assertGreaterEqual(len(active), 3)
        self.assertGreaterEqual(len(expired), 2)
        people = {expired[0]: (base, 100), expired[1]: (base, 50), active[0]: (base, 50),
                  active[1]: (base, None), active[2]: (None, 0)}
        for key, (start, done) in people.items():
            wbs[f"L{numbered[key]}"] = start
            wbs[f"N{numbered[key]}"] = done
        return people

    def assert_optional_number(self, value, expected):
        if expected is None:
            self.assertIsNone(value)
        else:
            self.assertAlmostEqual(value, expected, delta=1e-9)

    def test_f_pl_15_ac3_master_group_and_stage_min_max(self):
        for side in ("a", "b"):
            with self.subTest(side=side):
                layout, data = self.inputs(side)
                target = self.make(side, self.root / side)
                master, wbs, _, holidays = self.recalculate(target).worksheets
                by_group = {g["name"]: [row for row in data["rows"] if row["group"] == g["name"]]
                            for g in data["groups"]}
                expected = []
                for group, rows in by_group.items():
                    expected.append(self.master_expectation(group, rows))
                    for stage in layout["stages"]:
                        matching = [row for row in rows if row["stage"] == stage]
                        if matching:
                            expected.append(self.master_expectation(stage, matching))
                self.assertEqual(self.master_lines(master, layout), expected)
                self.assertEqual(calendar(master["B3"].value), BASE[side])
                self.assertEqual(calendar(wbs["B3"].value), date(2032, 1, 5) if side == "a" else None)
                self.assert_master_phases(master, layout, side)
                self.assertEqual(holidays.max_row, len(layout["holidays"]) + 1)
                self.assertTrue(all(holidays[f"B{row}"].value for row in range(2, holidays.max_row + 1)))

    def assert_master_phases(self, master, layout, side):
        plan = toml(PLAN_FIXTURES / f"{side}.toml")
        by_id = {row[0].value: row for row in master.iter_rows(min_row=5)}
        for phase in plan["phases"]:
            line = by_id[phase["id"]]
            day = date.fromisoformat(phase.get("adjusted", phase["planned"]))
            suffix = " " + layout["labels"]["assumed"] if phase.get("status") == "assumed" else ""
            self.assertEqual(line[1].value, phase["name"] + suffix)
            self.assertEqual(calendar(line[2].value), day)
            diamonds = [calendar(master.cell(4, cell.column).value) for cell in line[6:] if cell.value == "◆"]
            self.assertEqual(diamonds, [day.replace(day=1)])
        first = date(2031, 12, 1) if side == "a" else date(2034, 1, 1)
        self.assertEqual(calendar(master["G4"].value), first)
        self.assertEqual(calendar(master.cell(4, master.max_column).value),
                         date.fromisoformat(plan["project"]["end"]).replace(day=1))

    @staticmethod
    def master_expectation(name, rows):
        regular = [planned(row) for row in rows if not row.get("repeat")]
        return name, min((span[0] for span in regular), default=None), max((span[1] for span in regular), default=None)

    @staticmethod
    def master_lines(master, layout):
        sections = {cell.value: cell.row for cell in master["A"]}
        return [(row[1].value, calendar(row[2].value), calendar(row[3].value))
                for row in master.iter_rows(min_row=sections[layout["sections"]["groups"]] + 1,
                                            max_row=sections[layout["sections"]["externals"]] - 1)]

    def test_f_pl_15_ac4_segment_adjustment_and_saturday(self):
        _, data = self.inputs("a")
        original = self.make("a", self.root / "original")
        before = load_workbook(original).worksheets[1]
        changed = []
        original_plan = (PLAN_FIXTURES / "a.toml").read_text(encoding="utf-8")
        for adjusted in ("2032-05-09", "2032-05-08"):
            with self.subTest(adjusted=adjusted):
                plan_path = self.root / f"{adjusted}.toml"
                plan_path.write_text(original_plan.replace("2032-04-25", adjusted), encoding="utf-8")
                output = self.make("a", self.root / adjusted, plan=plan_path)
                after = load_workbook(output).worksheets[1]
                changed.append(output)
                keys = activity_rows(after)
                self.assertEqual(sum("segment" in row for row in data["rows"]), 4)
                for row in data["rows"]:
                    index = keys[row["key"]]
                    before_plan = tuple(calendar(before[f"{col}{index}"].value) for col in "HI")
                    after_plan = tuple(calendar(after[f"{col}{index}"].value) for col in "HI")
                    if "segment" in row:
                        self.assertEqual(before_plan, OLD_SEGMENT)
                        self.assertEqual(after_plan, NEW_SEGMENT)
                    else:
                        self.assertEqual(after_plan, before_plan)
        self.make("b", self.root / "no-segments")
        for output, expected in [(original, OLD_SEGMENT), *((path, NEW_SEGMENT) for path in changed)]:
            with self.subTest(recalculation=output.parent.name):
                calc = self.recalculate(output)
                self.assert_no_errors(calc)
                wbs = calc.worksheets[1]
                keys = activity_rows(wbs)
                for row in data["rows"]:
                    if "segment" in row:
                        index = keys[row["key"]]
                        self.assertEqual(tuple(calendar(wbs[f"{col}{index}"].value) for col in "HI"), expected)

    def test_f_pl_15_ac5_ranges_after_additions_and_deletions(self):
        layout, data = self.inputs("a")
        example = self.make("a", self.root / "old")
        data["rows"] = [row for index, row in enumerate(data["rows"]) if index not in (1, 12)]
        first, second, third = (deepcopy(data["rows"][0]) for _ in range(3))
        first["key"], second["key"], third["key"] = "added-middle", "added-end", "added-new"
        third["group"] = "합성 다섯째"
        data["groups"].append({"name": third["group"], "summary": "합성"})
        data["rows"].insert(3, first)
        data["rows"].insert(10, second)
        data["rows"].append(third)
        rows = dump_rows(data, self.root / "rows.toml")
        target = self.make("a", self.root / "new", rows=rows, previous=example)
        self.assert_ranges(load_workbook(target), data)
        calc = self.recalculate(target)
        self.assert_no_errors(calc)
        self.assert_rollup(calc, layout, data, "a")

    def assert_ranges(self, raw, data):
        master, wbs, progress, _ = raw.worksheets
        rows = activity_rows(wbs)
        groups = group_rows(wbs)
        expected_order = [item["key"] for group in data["groups"] for item in data["rows"]
                          if item["group"] == group["name"]]
        self.assertEqual(list(rows), expected_order)
        for group, header in groups.items():
            indices = [rows[item["key"]] for item in data["rows"] if item["group"] == group]
            lines = ((wbs, header, "HIJKNOPQ"), (progress, list(groups).index(group) + 2, "CI"))
            for sheet, row, columns in lines:
                for column in columns:
                    formula = sheet[f"{column}{row}"].value
                    for _, start, end in span_refs(formula or ""):
                        self.assertEqual((int(start), int(end)), (min(indices), max(indices)), formula)
            self.assertEqual(span_refs(wbs[f"J{header}"].value), {("J", str(min(indices)), str(max(indices)))})
            self.assertEqual(span_refs(wbs[f"K{header}"].value), {("K", str(min(indices)), str(max(indices)))})
        self.assert_global_refs(master, progress, min(rows.values()), max(rows.values()))
        self.assert_activity_formats(wbs, rows.values(), groups.values())

    def assert_global_refs(self, master, progress, first, last):
        for sheet, columns in ((master, "CD"), (progress, "EF")):
            lines = [cell.value for column in columns for cell in sheet[column]
                     if cell.data_type == "f" and span_refs(cell.value)]
            self.assertTrue(lines)
            for formula in lines:
                for _, start, end in span_refs(formula):
                    self.assertEqual((int(start), int(end)), (first, last), formula)

    def assert_activity_formats(self, sheet, rows, group_headers):
        gantt = Counter()
        summaries = set()
        for item in sheet.conditional_formatting:
            for area in item.sqref.ranges:
                covered = [(row, col) for row in range(area.min_row, area.max_row + 1)
                           for col in range(area.min_col, area.max_col + 1)]
                if area.min_col >= 20:
                    gantt.update({cell: len(sheet.conditional_formatting[item]) for cell in covered})
                else:
                    summaries.update(covered)
        self.assertEqual(gantt, Counter({(row, col): 4 for row in rows for col in range(20, sheet.max_column + 1)}))
        self.assertEqual(summaries, {(row, col) for row in group_headers for col in (11, 15)})
        validation = sheet.data_validations.dataValidation
        self.assertEqual(len(validation), 1)
        self.assertEqual((validation[0].type, validation[0].formula1), ("list", '"0,50,100"'))
        validated = {(row, col) for area in validation[0].sqref.ranges
                     for row in range(area.min_row, area.max_row + 1) for col in range(area.min_col, area.max_col + 1)}
        self.assertEqual(validated, {(row, 14) for row in rows})

    def contribution(self, activities, holidays, base, people):
        regular = []
        for activity in activities:
            actual_start, _, done, _ = people.get(activity["key"], (None, None, None, None))
            days, planned_value, state = row_metrics(activity, base, holidays, actual_start, done)
            if days is not None:
                regular.append((days, planned_value, done or 0, state))
        days = sum(row[0] for row in regular)
        return (len(regular), days, sum(row[0] * row[1] for row in regular),
                sum(row[0] * row[2] for row in regular), sum(row[3] == "late" for row in regular))

    def assert_rollup(self, calc, layout, data, side, people=None):
        master, _, progress, _ = calc.worksheets
        groups = [group["name"] for group in data["groups"]]
        self.assertEqual(progress.max_row, len(groups) + 2)
        self.assertEqual([progress[f"A{row}"].value for row in range(2, progress.max_row)], groups)
        self.assertEqual([line[0] for line in self.master_lines(master, layout) if line[0] in groups], groups)
        holidays = {date.fromisoformat(item["date"]) for item in layout["holidays"]}
        contributions = []
        for idx, group in enumerate(groups, 2):
            activities = [row for row in data["rows"] if row["group"] == group]
            counts = self.contribution(activities, holidays, BASE[side], people or {})
            contributions.append(counts)
            self.assertEqual(progress[f"B{idx}"].value, data["groups"][idx - 2]["summary"])
            self.assert_progress_values(progress, idx, counts, 100, layout["labels"]["light"])
        totals = tuple(map(sum, zip(*contributions)))
        self.assert_progress_values(progress, progress.max_row, totals, len(groups) * 100, layout["labels"]["light"])

    def assert_progress_values(self, sheet, row, counts, weight, lights):
        count, days, plan, actual, late = counts
        plan, actual = plan / days, actual / days
        difference = actual - plan
        for col, value in zip("CDEFGI", (count, weight, plan, actual, difference, late)):
            self.assertAlmostEqual(sheet[f"{col}{row}"].value, value, delta=1e-9)
        self.assertEqual(sheet[f"H{row}"].value, lights[light_for(difference)])

    def test_f_pl_15_ac6_repeatable_properties_and_unchanged_previous(self):
        for side in ("a", "b"):
            with self.subTest(side=side):
                out = self.root / side
                first, second = self.make(side, out), self.make(side, out)
                plan = toml(PLAN_FIXTURES / f"{side}.toml")
                self.assertEqual(first.name, f"wbs-v{plan['version']}-r1.xlsx")
                self.assertEqual(second.name, f"wbs-v{plan['version']}-r2.xlsx")
                digest_before = digest(first)
                third = self.make(side, out, previous=first)
                self.assertEqual(digest(first), digest_before)
                self.assertEqual(third.name, f"wbs-v{plan['version']}-r3.xlsx")
                first_book, second_book = load_workbook(first), load_workbook(second)
                self.assertEqual(book_snapshot(first_book), book_snapshot(second_book))
                self.assertEqual(first_book.properties.created, datetime.fromisoformat(plan["updated"]))
                self.assertEqual(first_book.properties.modified, datetime.fromisoformat(plan["updated"]))
                self.assertTrue(first_book.worksheets[1].column_dimensions["R"].hidden)

    def test_f_pl_15_ac6_concurrent_builds_fill_available_revisions(self):
        out = self.root / "race"
        first = self.make("b", out)
        occupied = out / "wbs-v1-r3.xlsx"
        shutil.copyfile(first, occupied)
        prior_hashes = digest(first), digest(occupied)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [pool.submit(self.run_build, "b", out) for _ in range(2)]
        self.assertEqual([run.result().returncode for run in results], [0, 0])
        self.assertEqual({file.name for file in out.iterdir()}, {f"wbs-v1-r{i}.xlsx" for i in range(1, 5)})
        self.assertEqual((digest(first), digest(occupied)), prior_hashes)

    def edit_people(self, source, target, keys):
        edited = load_workbook(source)
        wbs = edited.worksheets[1]
        numbered = activity_rows(wbs)
        snapshots = {}
        values = {}
        for index, key in enumerate(keys, 1):
            row = numbered[key]
            started = datetime(2034, 1, 15) + index * DAY
            values[key] = (started, started + DAY, (0, 50, 100)[index % 3], f"합성 #{index}")
            for col, value, fmt in zip(PEOPLE, values[key], ("yyyy/m/d", "dd-mmm", "0.0", "@")):
                cell = wbs[f"{col}{row}"]
                cell.value = value
                cell.number_format = fmt
                cell.font = Font(bold=True, color="FF117733")
                cell.fill = PatternFill("solid", fgColor="AABBDD")
                cell.alignment = Alignment(horizontal="center")
                cell.border = Border(bottom=Side(style="thin", color="000000"))
                cell.protection = Protection(locked=False)
            snapshots[key] = [cell_snapshot(wbs[f"{col}{row}"]) for col in PEOPLE]
        edited.save(target)
        return snapshots, values

    def check_people(self, path, snapshots):
        wbs = load_workbook(path).worksheets[1]
        numbered = activity_rows(wbs)
        self.assertTrue(snapshots.keys() <= numbered.keys())
        for key, row in numbered.items():
            cells = [wbs[f"{col}{row}"] for col in PEOPLE]
            if key in snapshots:
                self.assertEqual([cell_snapshot(cell) for cell in cells], snapshots[key])
            else:
                self.assertEqual([cell.value for cell in cells], [None] * 4)

    def test_f_pl_15_ac7_preserves_keyed_people_fields_and_rejects_unapproved_loss(self):
        _, data = self.inputs("a")
        original = self.make("a", self.root / "initial")
        prior = self.root / "edited.xlsx"
        keys = [row["key"] for row in data["rows"][:10]]
        snapshots, _ = self.edit_people(original, prior, keys)
        original_hash = digest(prior)
        data["rows"][0].update(start="2032-02-05", end="2032-02-06")
        data["rows"][1], data["rows"][2] = data["rows"][2], data["rows"][1]
        data["rows"].insert(0, dict(data["rows"][0], key="inserted"))
        rows = dump_rows(data, self.root / "rows.toml")
        remade = self.make("a", self.root / "remade", rows=rows, previous=prior)
        self.check_people(remade, snapshots)
        wbs = load_workbook(remade).worksheets[1]
        self.assertEqual(calendar(wbs[f"H{activity_rows(wbs)[keys[0]]}"].value), date(2032, 2, 5))
        self.assertNotEqual(activity_rows(wbs)[keys[1]], activity_rows(load_workbook(prior).worksheets[1])[keys[1]])
        removed = keys[:2]
        data["rows"] = [row for row in data["rows"] if row["key"] not in removed]
        dump_rows(data, rows)
        out = self.root / "removed"
        out.mkdir()
        result = self.run_build("a", out, rows=rows, previous=prior)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [f"보존 못 함: {key}" for key in removed])
        self.assertEqual(list(out.iterdir()), [])
        allowed = self.make("a", out, rows=rows, previous=prior, drop=removed)
        self.check_people(allowed, {key: values for key, values in snapshots.items() if key not in removed})
        self.assertEqual(digest(prior), original_hash)

    def test_f_pl_15_ac7_prior_workbook_without_key_column(self):
        prior = self.root / "no-key.xlsx"
        Workbook().save(prior)
        out = self.root / "out"
        out.mkdir()
        result = self.run_build("a", out, previous=prior)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(), ["이전 파일에 행 키 칸 없음"])
        self.assertEqual(list(out.iterdir()), [])

    def test_f_pl_15_ac8_second_layout_five_groups_with_preservation(self):
        layout, data = self.inputs("b")
        initial = self.make("b", self.root / "initial")
        keys = [row["key"] for row in data["rows"][:5]]
        prior = self.root / "edited-b.xlsx"
        snapshots, people = self.edit_people(initial, prior, keys)
        data["rows"][1], data["rows"][2] = data["rows"][2], data["rows"][1]
        for number, span in ((4, ("2034-01-10", "2034-01-15")), (5, ("2034-04-01", "2034-04-24"))):
            name = f"합성 수조 {number}"
            data["groups"].append({"name": name, "summary": f"요약 {number}"})
            for index in range(2):
                source = data["rows"][index]
                data["rows"].append(dict(source, key=f"new-{number}-{index}", group=name,
                                         start=span[0], end=span[1]))
        rows = dump_rows(data, self.root / "rows-b.toml")
        target = self.make("b", self.root / "new", rows=rows, previous=prior)
        self.check_people(target, snapshots)
        self.assert_ranges(load_workbook(target), data)
        calc = self.recalculate(target)
        self.assert_no_errors(calc)
        self.assert_rollup(calc, layout, data, "b", people)
        self.assert_only_layout_words(calc, layout)

    def assert_only_layout_words(self, calc, layout):
        a, _ = self.inputs("a")
        wbs, progress = calc.worksheets[1:3]
        states = set(layout["labels"]["state"].values())
        lights = set(layout["labels"]["light"].values())
        activity_states = {wbs[f"O{row}"].value for row in activity_rows(wbs).values()}
        summary_lights = {cell.value for cell in progress["H"][1:]}
        summary_lights.update(wbs[f"O{row}"].value for row in group_rows(wbs).values())
        self.assertTrue(activity_states <= states)
        self.assertTrue(summary_lights <= lights)
        self.assertFalse(activity_states.intersection(a["labels"]["state"].values()))
        self.assertFalse(summary_lights.intersection(a["labels"]["light"].values()))

    def test_f_pl_15_ac9_invalid_rows_and_plan_are_rejected(self):
        _, source = self.inputs("a")
        out = self.root / "blocked"
        out.mkdir()
        key = source["rows"][0]["key"]
        cases = (
            ("group", {"group": "unknown"}, ()), ("stage", {"stage": "unknown"}, ()),
            ("segment", {"segment": "unknown"}, ("start", "end")),
            ("wp", {"wp": "unknown-wp"}, ()), ("key", {}, ()),
            ("segment", {"segment": "N-SEG"}, ()), ("start", {}, ("start", "end")),
        )
        for field, updates, remove in cases:
            with self.subTest(field=field, updates=updates):
                data = deepcopy(source)
                changed = data["rows"][0]
                changed.update(updates)
                for field_to_remove in remove:
                    del changed[field_to_remove]
                if field == "key":
                    data["rows"].append(dict(changed))
                rows = dump_rows(data, self.root / "invalid.toml")
                result = self.run_build("a", out, rows=rows)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertEqual(len(result.stdout.splitlines()), 1)
                self.assertTrue(result.stdout.startswith(f"rows[{key}].{field}: "), result.stdout)
                self.assertEqual(list(out.iterdir()), [])
        bad_plan = self.root / "bad-plan.toml"
        text = (PLAN_FIXTURES / "a.toml").read_text(encoding="utf-8")
        bad_plan.write_text(text.replace("plan_format = 1\n", ""), encoding="utf-8")
        result = self.run_build("a", out, plan=bad_plan)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout.splitlines(), ["plan_format: 없음"])
        self.assertEqual(list(out.iterdir()), [])

    def test_f_pl_15_ac9_missing_out(self):
        result = self.run_build("b", self.root / "missing")
        self.assertEqual((result.returncode, result.stdout.strip()), (2, "출력 폴더 없음"))

    def test_f_pl_15_ac9_casefolded_group_and_stage_names_are_rejected(self):
        out = self.root / "blocked"
        out.mkdir()
        _, data = self.inputs("a")
        data["groups"][0]["name"] = "Ab"
        data["groups"][1]["name"] = "aB"
        rows = dump_rows(data, self.root / "duplicate-groups.toml")
        layout = self.root / "duplicate-stages.toml"
        text = (FIXTURES / "a-layout.toml").read_text(encoding="utf-8")
        layout.write_text(
            re.sub(r"^stages = .*", 'stages = ["Ab", "aB"]', text, flags=re.MULTILINE),
            encoding="utf-8",
        )
        cases = (
            ({"rows": rows}, "groups[2].name: 비어 있거나 겹침"),
            ({"layout": layout}, "stages: 단계 이름 겹침"),
        )
        for options, message in cases:
            with self.subTest(message=message):
                result = self.run_build("a", out, **options)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertEqual(result.stdout.splitlines(), [message])
                self.assertEqual(list(out.iterdir()), [])
