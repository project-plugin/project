"""계획 파일 읽기, 검사, 변경 목록 (contracts/plan.md 형식 1)."""

from __future__ import annotations

import argparse
import re
import tomllib
from dataclasses import dataclass
from datetime import date
from pathlib import Path, PurePosixPath

if __package__:
    from . import config
else:
    import config


MAX_BYTES = 64 * 1024
DATE_TEXT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
ROW_ID = re.compile(r"[A-Z][A-Z0-9-]{0,15}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+){1,3}")
ROW_KEYS = {"phases": "id", "work_packages": "slug", "segments": "id"}
TABLE_KEYS = {
    "project": {"start", "end", "kickoff", "name"},
    "phases": {"id", "kind", "name", "planned", "adjusted", "status", "pm_milestone_id"},
    "work_packages": {
        "slug", "name", "start", "due", "milestone", "deliverables",
        "split_review", "split_version", "dropped",
    },
    "segments": {"id", "milestone", "before", "after"},
    "open": {"id", "kind", "rows", "question", "asked"},
    "history": {"version", "date", "summary", "changed", "confirm"},
}
ROOT_KEYS = TABLE_KEYS.keys() | {"format", "plan_format", "version", "updated"}


@dataclass(frozen=True)
class Diagnostic:
    key: str | None
    reason: str
    code: int = 1

    def __str__(self) -> str:
        if self.key is None:
            return self.reason
        key = self.key.replace("\r", r"\r").replace("\n", r"\n")
        return f"{key}: {self.reason}"


class PlanError(Exception):
    def __init__(self, diagnostics: list[Diagnostic]):
        self.diagnostics = diagnostics
        self.code = max(error.code for error in diagnostics)
        super().__init__("\n".join(map(str, diagnostics)))


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _strings(value: object) -> bool:
    return isinstance(value, list) and all(_nonempty(item) for item in value)


def _integer(value: object, minimum: int = 1) -> bool:
    return type(value) is int and value >= minimum


def _date(value: object) -> date | None:
    if isinstance(value, str) and DATE_TEXT.fullmatch(value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def _display(value: object) -> str:
    if value is None:
        return "-"
    return str(value).replace("\r", r"\r").replace("\n", r"\n")


def _tables(data: dict, table: str) -> list[dict]:
    value = data.get(table)
    if isinstance(value, list):
        return [row for row in value if isinstance(row, dict)]
    return []


def indexed_rows(data: dict, table: str) -> dict[str, dict]:
    """파일의 행 순서를 유지하는 키 → 행 표. 열린 항목은 별도로 색인한다."""
    field = "id" if table == "open" else ROW_KEYS[table]
    return {
        row[field]: row for row in _tables(data, table) if _nonempty(row.get(field))
    }


def effective_date(phase: dict) -> str | None:
    return phase.get("adjusted", phase.get("planned"))


def _read(path: str | Path) -> dict:
    try:
        with Path(path).open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
    except FileNotFoundError:
        raise PlanError([Diagnostic(None, "파일 없음", 2)]) from None
    except OSError:
        raise PlanError([Diagnostic("파일", "읽기 실패", 2)]) from None
    if len(raw) > MAX_BYTES:
        raise PlanError([Diagnostic(None, "파일 크기", 2)])
    try:
        return tomllib.loads(raw.decode("utf-8"))
    except (UnicodeError, tomllib.TOMLDecodeError):
        raise PlanError([Diagnostic(None, "TOML 문법", 2)]) from None


def read_plan(path: str | Path, *, draft: bool = False) -> dict:
    """파일을 읽고 검사한다. 기본은 확정 검사이며 실패하면 PlanError."""
    data, errors = _inspect(path, draft=draft)
    if errors:
        raise PlanError(errors)
    assert data is not None
    return data


def _date_field(row: dict, field: str, key: str, errors: list, *,
                code: int = 1, optional: bool = False) -> date | None:
    if field not in row:
        if not optional:
            errors.append(Diagnostic(f"{key}.{field}", "없음", code))
        return None
    value = _date(row[field])
    if value is None:
        errors.append(Diagnostic(f"{key}.{field}", "날짜 형식", code))
    return value


def _field(row: dict, field: str, key: str, valid, errors: list, *,
           code: int = 1, optional: bool = False) -> None:
    if field not in row:
        if not optional:
            errors.append(Diagnostic(f"{key}.{field}", "없음", code))
    elif not valid(row[field]):
        errors.append(Diagnostic(f"{key}.{field}", "값", code))


def _name(value: object) -> bool:
    return _nonempty(value) and len(value) <= 40


def _unknown(row: dict, known, key: str, errors: list) -> None:
    errors.extend(Diagnostic(f"{key}.{field}", "모르는 키", 2) for field in row if field not in known)


def _project(row: object, errors: list) -> None:
    if not isinstance(row, dict):
        errors.append(Diagnostic("project", "형식", 2))
        return
    start = _date_field(row, "start", "project", errors, code=2)
    end = _date_field(row, "end", "project", errors, code=2)
    if start and end and start > end:
        errors.append(Diagnostic("project.end", "범위", 2))
    kickoff = _date_field(row, "kickoff", "project", errors, code=2, optional=True)
    if kickoff and start and end and not start <= kickoff <= end:
        errors.append(Diagnostic("project.kickoff", "범위", 2))
    _field(row, "name", "project", _nonempty, errors, optional=True)
    _unknown(row, TABLE_KEYS["project"], "project", errors)


def _phase(row: dict, key: str, number: int, errors: list) -> None:
    schedule_key = f"phases[{number}]"
    _field(row, "name", schedule_key, _name, errors, code=2)
    _date_field(row, "planned", schedule_key, errors, code=2)
    _date_field(row, "adjusted", schedule_key, errors, code=2, optional=True)
    _field(row, "kind", key, lambda value: value in ("milestone", "external"), errors)
    if row.get("kind") == "milestone":
        _field(row, "status", key, lambda value: value in ("confirmed", "assumed"), errors)
        _field(row, "pm_milestone_id", key, _nonempty, errors, optional=True)
    elif row.get("kind") == "external":
        for field in ("status", "pm_milestone_id"):
            if field in row:
                errors.append(Diagnostic(f"{key}.{field}", "외부 일정에 사용할 수 없음"))


def _split(row: dict, key: str, version: object, errors: list) -> None:
    if "split_review" not in row and "split_version" not in row:
        return
    _field(row, "split_review", key, _relative_path, errors)
    _field(
        row, "split_version", key,
        lambda value: _integer(value) and (not _integer(version) or value <= version), errors,
    )


def _relative_path(value: object) -> bool:
    if not _nonempty(value) or "\\" in value or "\0" in value:
        return False
    path = PurePosixPath(value)
    return bool(path.parts) and not path.is_absolute() and ".." not in path.parts


def _milestone(row: dict, key: str, milestones: dict, errors: list) -> dict:
    target = row.get("milestone")
    _field(row, "milestone", key, _nonempty, errors)
    if _nonempty(target):
        if target in milestones:
            return milestones[target]
        errors.append(Diagnostic(f"{key}.milestone", "프로젝트 마일스톤 없음"))
    return {}


def _work_package(row: dict, key: str, milestones: dict, version: object, errors: list) -> None:
    _field(row, "name", key, _name, errors)
    start = _date_field(row, "start", key, errors)
    due = _date_field(row, "due", key, errors)
    if start and due and start > due:
        errors.append(Diagnostic(f"{key}.due", "시작일 앞"))
    if "dropped" in row:
        _date_field(row, "dropped", key, errors)
        _field(row, "milestone", key, _nonempty, errors)
    else:
        milestone = _milestone(row, key, milestones, errors)
        deadline = _date(effective_date(milestone))
        if due and deadline and due > deadline:
            errors.append(Diagnostic(f"{key}.due", "마일스톤 뒤"))
    _field(row, "deliverables", key, _strings, errors, optional=True)
    _split(row, key, version, errors)


def _segment(row: dict, key: str, milestones: dict, errors: list) -> None:
    _milestone(row, key, milestones, errors)
    for field in ("before", "after"):
        _field(row, field, key, lambda value: _integer(value, 0), errors)


def _open(row: dict, key: str, row_keys: set, errors: list) -> None:
    _field(row, "kind", key, lambda value: value in ("결정", "확인"), errors)
    _field(row, "rows", key, _strings, errors)
    if _strings(row.get("rows")):
        for target in row["rows"]:
            if target not in row_keys:
                errors.append(Diagnostic(f"{key}.rows", f"행 없음 {_display(target)}"))
    _field(row, "question", key, _nonempty, errors)
    _date_field(row, "asked", key, errors)


def _history(row: dict, key: str, previous: dict, draft: bool, errors: list) -> None:
    _field(row, "version", key, _integer, errors)
    version = row.get("version")
    prior = previous.get("version")
    if _integer(prior) and _integer(version) and version != prior + 1:
        errors.append(Diagnostic(f"{key}.version", "직전 판 다음이 아님"))
    _date_field(row, "date", key, errors)
    _field(row, "summary", key, _nonempty, errors)
    _field(row, "changed", key, _strings, errors)
    value = row.get("confirm")
    if draft and (value is None or isinstance(value, str) and not value.strip()):
        return
    if value == "" or isinstance(value, str) and not value.strip():
        errors.append(Diagnostic(f"{key}.confirm", "없음"))
    else:
        _field(row, "confirm", key, _nonempty, errors)


def _row_key(row: dict, table: str, number: int, seen: set, errors: list) -> str:
    field = ROW_KEYS.get(table, "id")
    value = row.get(field)
    key = f"{table}[{value if _nonempty(value) else number}]"
    pattern = SLUG if field == "slug" else ROW_ID if table != "open" else None
    _field(
        row, field, key,
        lambda item: _nonempty(item) and (pattern is None or pattern.fullmatch(item)), errors,
    )
    if _nonempty(value):
        if value in seen:
            errors.append(Diagnostic(f"{key}.{field}", "겹침"))
        seen.add(value)
    return key


def _array(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(row, dict) for row in value)


def _validate_tables(data: dict, errors: list, draft: bool) -> None:
    fixed_rows = {key for table in ROW_KEYS for key in indexed_rows(data, table)}
    milestones = {
        key: row for key, row in indexed_rows(data, "phases").items()
        if row.get("kind") == "milestone"
    }
    seen = set()
    open_ids = set()
    version = data.get("version")
    validators = {
        "phases": lambda row, key, number: _phase(row, key, number, errors),
        "work_packages": lambda row, key, _: _work_package(row, key, milestones, version, errors),
        "segments": lambda row, key, _: _segment(row, key, milestones, errors),
        "open": lambda row, key, _: _open(row, key, fixed_rows, errors),
    }
    for table in dict.fromkeys([*data, "project", "history"]):
        if table == "project":
            _project(data.get("project", {}), errors)
            continue
        if table == "history":
            _validate_history(data, errors, draft)
            continue
        if table not in validators:
            continue
        value = data[table]
        if not _array(value):
            errors.append(Diagnostic(table, "형식", 2 if table == "phases" else 1))
        if isinstance(value, list):
            for number, row in enumerate(value, 1):
                if isinstance(row, dict):
                    key = _row_key(row, table, number, open_ids if table == "open" else seen, errors)
                    validators[table](row, key, number)
                    _unknown(row, TABLE_KEYS[table], key, errors)


def _validate_history(data: dict, errors: list, draft: bool) -> None:
    value = data.get("history")
    if not isinstance(value, list) or not value:
        errors.append(Diagnostic("history", "한 행 이상 필요"))
        return
    if not _array(value):
        errors.append(Diagnostic("history", "형식"))
    previous = {}
    for number, row in enumerate(value, 1):
        if not isinstance(row, dict):
            previous = {}
            continue
        version = row.get("version")
        key = f"history[{version if _integer(version) else number}]"
        _history(row, key, previous, draft and number == len(value), errors)
        _unknown(row, TABLE_KEYS["history"], key, errors)
        previous = row
    if previous and data.get("version") != previous.get("version"):
        errors.append(Diagnostic("version", "마지막 이력과 다름"))


def _schedule_format(data: dict, errors: list) -> None:
    if "format" not in data:
        errors.append(Diagnostic("format", "없음", 2))
    elif type(data["format"]) is not int:
        errors.append(Diagnostic("format", "형식", 2))
    elif data["format"] != 1:
        errors.append(Diagnostic("format", f"형식 버전 {data['format']}", 2))


def validate_plan(data: dict, *, draft: bool = False) -> list[Diagnostic]:
    errors = []
    _schedule_format(data, errors)

    # CP-20: 계획 키와 판 규칙은 plan_format으로 가른다. 일정 format은 그대로 둔다.
    if "plan_format" not in data:
        errors.append(Diagnostic("plan_format", "없음", 2))
    elif type(data["plan_format"]) is not int or data["plan_format"] != 1:
        errors.append(Diagnostic("plan_format", _display(data["plan_format"]), 2))

    if not _integer(data.get("version")):
        errors.append(Diagnostic("version", "양의 정수 필요"))
    if _date(data.get("updated")) is None:
        errors.append(Diagnostic("updated", "날짜 형식" if "updated" in data else "없음"))

    errors.extend(Diagnostic(key, "모르는 키", 2) for key in data if key not in ROOT_KEYS)
    _validate_tables(data, errors, draft)
    return errors


def _changed_keys(base: dict, current: dict) -> set[str] | None:
    changed = set()
    for table in ROW_KEYS:
        old_rows, new_rows = base.get(table, []), current.get(table, [])
        if not (_array(old_rows) and _array(new_rows)):
            return None
        before = indexed_rows(base, table)
        after = indexed_rows(current, table)
        if len(before) != len(old_rows) or len(after) != len(new_rows):
            return None
        changed.update(key for key in before.keys() | after.keys() if before.get(key) != after.get(key))
    return changed


def _work_package_change(row: dict, old: dict, slug: str, version: object, errors: list) -> None:
    key = f"work_packages[{slug}]"
    # CP-23: 다시 분리한 판은 새 검토 기록과 함께 받아 쓰기의 근거가 된다.
    if row.get("split_version") != old.get("split_version"):
        if "split_version" in old and row.get("split_review") == old.get("split_review"):
            errors.append(Diagnostic(f"{key}.split_review", "새 기록 없음"))
        if _integer(version) and row.get("split_version") != version:
            errors.append(Diagnostic(f"{key}.split_version", "판 아님"))
    if "dropped" in old and row.get("dropped") != old["dropped"]:
        reason = "바꿀 수 없음" if "dropped" in row else "지울 수 없음"
        errors.append(Diagnostic(f"{key}.dropped", reason))


def validate_base(base: dict, current: dict) -> list[Diagnostic]:
    """읽은 두 판에서 비교에 필요한 값이 있는 규칙을 검사한다."""
    errors = []
    version, prior_version = current.get("version"), base.get("version")
    if _integer(version) and _integer(prior_version) and version != prior_version + 1:
        errors.append(Diagnostic("version", "직전 판 다음이 아님"))

    previous = indexed_rows(base, "work_packages")
    packages = indexed_rows(current, "work_packages")
    for slug, row in packages.items():
        _work_package_change(row, previous.get(slug, {}), slug, version, errors)
    current_packages = current.get("work_packages", [])
    # 중복되거나 잘못된 키는 색인에서 행을 누락시킬 수 있다. 모든 행이 식별될 때만 이전 판과 삭제 여부를 비교한다.
    if _array(current_packages) and len(packages) == len(current_packages):
        for slug in previous:
            if slug not in packages:
                errors.append(Diagnostic(f"work_packages[{slug}]", "행 삭제 금지"))

    _compare_history(base, current, errors)
    return errors


def _compare_history(base: dict, current: dict, errors: list) -> None:
    previous, history = base.get("history"), current.get("history")
    if not isinstance(history, list):
        return
    if isinstance(previous, list):
        for number, row in enumerate(previous, 1):
            if isinstance(row, dict) and row not in history[number - 1:number]:
                version = row.get("version")
                key = f"history[{version if _integer(version) else number}]"
                errors.append(Diagnostic(key, "지난 판 이력 바뀜"))
    if not history or not isinstance(history[-1], dict):
        return
    last = history[-1]
    changed = last.get("changed")
    expected = _changed_keys(base, current)
    if expected is None or not _strings(changed):
        return
    recorded = set(changed)
    version = last.get("version")
    key = f"history[{version if _integer(version) else len(history)}].changed"
    for difference, reason in ((expected - recorded, "빠짐"), (recorded - expected, "더 적음")):
        if difference:
            keys = ", ".join(map(_display, sorted(difference)))
            errors.append(Diagnostic(key, f"{reason} {keys}"))


def _phase_label(row: dict) -> str:
    return "외부 일정" if row.get("kind") == "external" else "마일스톤"


def _phase_changes(base: dict, current: dict) -> list[str]:
    before = indexed_rows(base, "phases")
    after = indexed_rows(current, "phases")
    added, removed, dates = [], [], []
    for key, row in after.items():
        label = _phase_label(row)
        day = effective_date(row)
        if key not in before:
            status = f" {_display(row.get('status'))}" if label == "마일스톤" else ""
            added.append(f"{label} 더함 {key} {_display(row.get('name'))} {_display(day)}{status}")
        elif effective_date(before[key]) != day:
            extra = _linked_segments(current, key) if label == "마일스톤" else ""
            dates.append(f"{label} 날짜 {key} {_display(effective_date(before[key]))} → {_display(day)}{extra}")
    old_packages = indexed_rows(base, "work_packages")
    for key, row in before.items():
        if key in after:
            continue
        if _phase_label(row) == "외부 일정":
            removed.append(f"외부 일정 뺌 {key}")
        else:
            slugs = [slug for slug, wp in old_packages.items() if wp.get("milestone") == key]
            removed.append(f"마일스톤 뺌 {key} (걸린 워크 패키지: {', '.join(slugs) or '없음'})")
    return added + removed + dates


def _linked_segments(current: dict, milestone: str) -> str:
    segments = [
        key for key, row in indexed_rows(current, "segments").items()
        if row.get("milestone") == milestone
    ]
    return f" (공통 구간: {', '.join(segments)})" if segments else ""


def _period(row: dict) -> str:
    return f"{_display(row.get('start'))}~{_display(row.get('due'))}"


def _package_changes(base: dict, current: dict) -> list[str]:
    previous = indexed_rows(base, "work_packages")
    added, dates, deliveries, dropped = [], [], [], []
    for key, row in indexed_rows(current, "work_packages").items():
        old = previous.get(key)
        target = _display(row.get("milestone"))
        if old is None:
            added.append(f"워크 패키지 더함 {key} {_period(row)} {target}")
            continue
        if _period(old) != _period(row):
            dates.append(f"워크 패키지 날짜 {key} {_period(old)} → {_period(row)}")
        if old.get("milestone") != row.get("milestone"):
            deliveries.append(f"워크 패키지 납품 {key} {_display(old.get('milestone'))} → {target}")
        if "dropped" not in old and "dropped" in row:
            dropped.append(f"워크 패키지 뺌 {key} {_display(row['dropped'])}")
    return added + dates + deliveries + dropped


def _segment_changes(base: dict, current: dict) -> list[str]:
    before = indexed_rows(base, "segments")
    after = indexed_rows(current, "segments")
    added = [f"공통 구간 더함 {key}" for key in after if key not in before]
    removed = [f"공통 구간 뺌 {key}" for key in before if key not in after]
    changed = [f"공통 구간 바뀜 {key}" for key in after if key in before and before[key] != after[key]]
    return added + removed + changed


def _targets(value: object) -> str:
    if value == []:
        return "계획 전체"
    if isinstance(value, list):
        return ", ".join(map(_display, value))
    return _display(value)


def _open_changes(base: dict, current: dict) -> list[str]:
    before = indexed_rows(base, "open")
    after = indexed_rows(current, "open")
    added, removed, targets, questions = [], [], [], []
    for key, row in after.items():
        old = before.get(key)
        if old is None:
            added.append(f"열린 항목 더함 {key} {_display(row.get('kind'))} {_display(row.get('question'))}")
            continue
        if old.get("rows") != row.get("rows"):
            targets.append(f"열린 항목 {key} 대상 {_targets(old.get('rows'))} → {_targets(row.get('rows'))}")
        if old.get("question") != row.get("question"):
            questions.append(
                f"열린 항목 {key} 질문 바뀜 {_display(old.get('question'))} → {_display(row.get('question'))}"
            )
    removed.extend(f"열린 항목 닫음 {key}" for key in before if key not in after)
    return added + removed + targets + questions


def _fields(key: str, old: dict, row: dict, covered: set) -> list[str]:
    return [
        f"칸 {key}.{field} {_display(old.get(field))} → {_display(row.get(field))}"
        for field in dict.fromkeys([*row, *old])
        if field not in covered and old.get(field) != row.get(field)
    ]


def _phase_date_fields(old: dict, row: dict) -> set:
    if effective_date(old) == effective_date(row):
        return set()
    # 변경 목록의 유효 날짜에 드러난 칸만 중복 출력을 생략한다.
    return {"adjusted"} if "adjusted" in row or "adjusted" in old else {"planned"}


def _field_changes(base: dict, current: dict) -> list[str]:
    lines = []
    if base:
        lines.extend(_fields("project", base.get("project", {}), current.get("project", {}), set()))
    covered_fields = {"work_packages": {"start", "due", "milestone"}, "open": {"rows", "question"}}
    for table in current:
        if table not in ("phases", "work_packages", "open"):
            continue
        before = indexed_rows(base, table)
        for key, row in indexed_rows(current, table).items():
            if key not in before:
                continue
            old = before[key]
            covered = covered_fields.get(table, set())
            if table == "phases":
                covered = _phase_date_fields(old, row)
            if table == "work_packages" and "dropped" not in old:
                covered = covered | {"dropped"}
            lines.extend(_fields(key, old, row, covered))
    return lines


def diff_lines(base: dict, current: dict) -> list[str]:
    """검사에서 형식 오류가 없는 두 판으로 변경 목록을 만든다."""
    return [
        f"판 {_display(base.get('version', 0))} → {_display(current.get('version'))}",
        *_phase_changes(base, current),
        *_package_changes(base, current),
        *_segment_changes(base, current),
        *_open_changes(base, current),
        *_field_changes(base, current),
    ]


def _command_parser(command: str, config_path: str | None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=f"plan.py {command}")
    parser.add_argument("--config", default=config_path, help="과제 설정 파일")
    return parser


def _inspect(path: str | Path, *, draft: bool = False) -> tuple[dict | None, list[Diagnostic]]:
    try:
        data = _read(path)
    except PlanError as error:
        return None, error.diagnostics
    return data, validate_plan(data, draft=draft)


def check(argv: list[str], *, config_path: str | None = None) -> int:
    parser = _command_parser("check", config_path)
    parser.add_argument("file", type=Path, metavar="파일")
    parser.add_argument("--base", type=Path, metavar="직전판")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args(argv)
    if args.config is not None:
        config.load(args.config)
    data, errors = _inspect(args.file, draft=args.draft)
    if args.base is not None:
        base, prior_errors = _inspect(args.base)
        errors.extend(Diagnostic(str(args.base), str(error), error.code) for error in prior_errors)
        if base is not None and data is not None:
            errors.extend(validate_base(base, data))
    if errors:
        print(*errors, sep="\n")
        return max(error.code for error in errors)
    assert data is not None
    print(f"계획 파일 판 {data['version']}: 이상 없음")
    return 0


def diff(argv: list[str], *, config_path: str | None = None) -> int:
    parser = _command_parser("diff", config_path)
    parser.add_argument("files", type=Path, nargs="+", metavar="판")
    args = parser.parse_args(argv)
    if len(args.files) > 2:
        parser.error("초판 파일 하나 또는 직전 판과 다음 판 파일 둘을 지정하세요")
    if args.config is not None:
        config.load(args.config)
    current, errors = _inspect(args.files[-1], draft=True)
    base, prior_errors = _inspect(args.files[0]) if len(args.files) == 2 else ({}, [])
    format_errors = [
        Diagnostic(str(args.files[0]), str(error), error.code) for error in prior_errors if error.code == 2
    ]
    format_errors.extend(error for error in errors if error.code == 2)
    if format_errors:
        print(*format_errors, sep="\n")
        return 2
    print(*diff_lines(base or {}, current or {}), sep="\n")
    return 0
