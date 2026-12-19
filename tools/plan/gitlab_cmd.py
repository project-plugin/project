"""계획 기본 branch 판을 GitLab 그룹 마일스톤과 대조하고 반영한다."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
import tomllib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

if __package__:
    from . import config, planfile
else:
    import config
    import planfile


class GitLabReadError(Exception):
    def __init__(self, path: str, reason: str = "응답 형식"):
        super().__init__(f"GitLab 읽기 실패 {path.split('?')[0]} {reason}")


class ApplyError(Exception):
    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


def _glab_failure(error: config.ConfigError) -> str:
    # 공용 호출이 숨긴 예외에서 코드만 얻는다. 응답 원문은 표시하지 않는다.
    cause = error.__context__
    if isinstance(cause, subprocess.CalledProcessError):
        stderr = cause.stderr or ""
        status = re.search(r"(?:\(HTTP ([1-5][0-9]{2})\)|^(?:glab: )?HTTP ([1-5][0-9]{2}))\s*$",
                           stderr, re.MULTILINE)
        if status:
            return status[1] or status[2]
        if re.search(r"timed?\s*out|timeout|deadline exceeded", stderr, re.IGNORECASE):
            return "시간 초과"
    if isinstance(cause, subprocess.TimeoutExpired):
        return "시간 초과"
    return "알 수 없음"


def _read_api(settings: config.ProjectConfig, path: str, *, paginate: bool = False) -> str:
    env = dict(os.environ)
    env.pop("GITLAB_TOKEN", None)
    try:
        return config.glab_api(settings, path, paginate=paginate, env=env)
    except config.ConfigError as error:
        if error.__context__ is None:
            raise
        raise GitLabReadError(path, _glab_failure(error)) from None


def _read_object(settings: config.ProjectConfig, path: str) -> dict:
    try:
        value = json.loads(_read_api(settings, path))
    except ValueError:
        raise GitLabReadError(path) from None
    if not isinstance(value, dict):
        raise GitLabReadError(path)
    return value


def _read_pages(settings: config.ProjectConfig, path: str) -> list[dict]:
    remaining = _read_api(settings, path, paginate=True).lstrip()
    if not remaining:
        raise GitLabReadError(path)
    decode = json.JSONDecoder().raw_decode
    rows = []
    while remaining:
        try:
            page, end = decode(remaining)
        except ValueError:
            raise GitLabReadError(path) from None
        if not isinstance(page, list) or not all(isinstance(row, dict) for row in page):
            raise GitLabReadError(path)
        rows.extend(page)
        remaining = remaining[end:].lstrip()
    return rows


def _group_milestones_path(settings: config.ProjectConfig) -> str:
    return f"groups/{quote(settings.group, safe='')}/milestones"


def _project_path(settings: config.ProjectConfig) -> str:
    return f"projects/{quote(settings.ledger_project, safe='')}"


def _group_milestones(settings: config.ProjectConfig) -> dict[str, list[dict]]:
    path = _group_milestones_path(settings) + "?state=all&per_page=100"
    matches = defaultdict(list)
    for row in _read_pages(settings, path):
        if not isinstance(row.get("title"), str) or type(row.get("id")) is not int:
            raise GitLabReadError(path)
        matches[row["title"]].append(row)
    return matches


def read_milestone_ids(settings: config.ProjectConfig) -> dict[str, int]:
    """그룹 마일스톤 제목(slug) → id. 같은 제목이 여럿이면 충돌로 거부한다."""
    result = {}
    for slug, rows in _group_milestones(settings).items():
        if len(rows) != 1:
            raise config.ConfigError(f"충돌 {slug} 같은 제목 {len(rows)}개")
        result[slug] = rows[0]["id"]
    return result


def _ledgers(settings: config.ProjectConfig) -> dict[int, list[dict]]:
    path = _project_path(settings) + "/issues?labels=ledger&state=all&per_page=100"
    matches = defaultdict(list)
    for row in _read_pages(settings, path):
        milestone = row.get("milestone")
        if milestone is None:
            continue
        if not isinstance(milestone, dict) or type(milestone.get("id")) is not int:
            raise GitLabReadError(path)
        if type(row.get("iid")) is not int:
            raise GitLabReadError(path)
        matches[milestone["id"]].append(row)
    return matches


@dataclass(frozen=True)
class GitLabState:
    milestones: dict[str, list[dict]]
    ledgers: dict[int, list[dict]]


def read_state(settings: config.ProjectConfig) -> GitLabState:
    milestones = _group_milestones(settings)
    for rows in milestones.values():
        if any(row.get("state") not in ("active", "closed") for row in rows):
            raise GitLabReadError(_group_milestones_path(settings))
    return GitLabState(milestones, _ledgers(settings))


@dataclass(frozen=True)
class MergedPlan:
    sha: str
    path: str
    data: dict

    @property
    def source(self) -> str:
        return f"{self.path}@{self.sha[:7]}"

    @property
    def version(self) -> int:
        return self.data["version"]


def _local_git(settings: config.ProjectConfig, *args: str) -> bytes | None:
    try:
        return subprocess.run(
            ["git", "-C", str(settings.docs_root), *args],
            capture_output=True, check=True,
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def merged_file(settings: config.ProjectConfig, sha: str, path: str) -> bytes | None:
    return _local_git(settings, "show", f"{sha}:{path}")


def _parse_plan(raw: bytes | None) -> dict:
    try:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.toml"
            if raw is not None:
                path.write_bytes(raw)
            return planfile.read_plan(path)
    except planfile.PlanError as error:
        raise config.ConfigError(str(error)) from None
    except OSError:
        raise config.ConfigError("파일: 읽기 실패") from None


def read_merged_plan(settings: config.ProjectConfig) -> MergedPlan:
    path = _project_path(settings)
    branch = _read_object(settings, path).get("default_branch")
    if not isinstance(branch, str) or not branch.strip() or "\0" in branch:
        raise GitLabReadError(path)
    ref = f"refs/remotes/origin/{branch}"
    # 편집 중인 계획이 원격 일정에 섞이지 않도록 로컬에 마지막으로 가져온 기본 브랜치의 SHA로 판을 고정한다.
    raw_sha = _local_git(settings, "show-ref", "--verify", "--hash", ref)
    if raw_sha is None:
        raise config.ConfigError(f"기본 branch 판 없음 {ref}")
    sha = raw_sha.decode("ascii").strip()
    raw = merged_file(settings, sha, settings.plan_relative.as_posix())
    return MergedPlan(sha, settings.data["plan"]["file"], _parse_plan(raw))


def period(row: dict, start: str = "start", due: str = "due") -> str:
    return f"{row.get(start) or '-'}~{row.get(due) or '-'}"


def _milestone_scope(plan: MergedPlan, today: str) -> set[str]:
    # CP-22: 만들기는 다음 프로젝트 마일스톤까지다.
    dates = {
        row["id"]: planfile.effective_date(row)
        for row in plan.data.get("phases", ())
        if row["kind"] == "milestone"
    }
    if not dates:
        return set()
    limit = min((day for day in dates.values() if day >= today), default=max(dates.values()))
    return {key for key, day in dates.items() if day <= limit}


_LEDGER_COLUMNS = ("날짜", "무엇", "사용자 문구", "기록")
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_VERSION_SUFFIX = re.compile(r" \(계획 판 \d+\)$")
_REMOVED = "워크 패키지 계획에서 뺌"
_PERIOD = "워크 패키지 기간 "


def _cells(line: str) -> list[str]:
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        return []
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def _table_header(lines: list[str], section: int) -> int | None:
    for index in range(section + 1, len(lines) - 1):
        if re.match(r"#{1,3}\s", lines[index]):
            break
        heading = _cells(lines[index])
        divider = _cells(lines[index + 1])
        if heading and len(heading) == len(divider) and all(
            re.fullmatch(r":?-{3,}:?", cell) for cell in divider
        ):
            return index
    return None


@dataclass(frozen=True)
class ChangeTable:
    columns: list[str]
    rows: list[list[str]]
    end: int


def _mask_comment(match: re.Match[str]) -> str:
    comment = match[0]
    return "".join(
        " " * len(content) + line[len(content):]
        for content, line in zip(comment.splitlines(), comment.splitlines(keepends=True))
    )


class LedgerBody:
    # CP-12: 원장 형식 2의 계획 변경 첫 표와 갱신 줄만 읽고 쓴다.
    def __init__(self, description: str):
        self.lines = description.splitlines(keepends=True)
        self.visible = _COMMENT.sub(_mask_comment, description).splitlines()
        self.first = next((i for i, line in enumerate(self.visible) if line.strip()), None)
        self.section = next(
            (i for i, line in enumerate(self.visible) if line.rstrip() == "### 계획 변경"),
            None,
        )

    def format_number(self) -> str:
        first = self.visible[self.first].strip() if self.first is not None else ""
        match = re.fullmatch(r"원장 형식:\s*(\d+)", first)
        return match[1] if match else ("알 수 없음" if first.startswith("원장 형식:") else "1")

    def table(self) -> ChangeTable | None:
        if self.section is None or (header := _table_header(self.visible, self.section)) is None:
            return None
        columns = _cells(self.visible[header])
        rows = []
        end = header + 2
        while end < len(self.visible) and (cells := _cells(self.visible[end])):
            rows.append(cells)
            end += 1
        return ChangeTable(columns, rows, end)

    def change_kinds(self) -> list[str]:
        table = self.table()
        if table is None or table.columns.count("무엇") != 1:
            return []
        index = table.columns.index("무엇")
        return [_VERSION_SUFFIX.sub("", row[index]) for row in table.rows if index < len(row)]

    def append(self, values: tuple[str, str, str, str]) -> str:
        table = self.table()
        if table is None or any(table.columns.count(name) != 1 for name in _LEDGER_COLUMNS):
            raise ValueError("계획 변경 표 형식")
        assert self.first is not None
        update_index = self.first + 1
        if update_index >= len(self.visible):
            raise ValueError("갱신 줄 없음")
        update = re.fullmatch(r"갱신:[ \t]+(\S+)[ \t]*", self.visible[update_index])
        if not update:
            raise ValueError("갱신 줄 없음")
        columns = dict(zip(_LEDGER_COLUMNS, values))
        row = "| " + " | ".join(_markdown_cell(columns.get(name, "")) for name in table.columns) + " |"
        lines = self.lines.copy()
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        line = lines[update_index]
        start, stop = update.span(1)
        lines[update_index] = line[:start] + now + line[stop:]
        prior = lines[table.end - 1]
        ending = "\r\n" if prior.endswith("\r\n") else "\n"
        if not prior.endswith("\n"):
            lines[table.end - 1] += ending
        lines.insert(table.end, row + (ending if prior.endswith("\n") else ""))
        return "".join(lines)


def _markdown_cell(value: str) -> str:
    return (
        value.replace("\\", "\\\\").replace("|", r"\|")
        .replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")
    )


def _ledger_change(
    body: LedgerBody, package: dict, milestone: dict, version: int,
) -> tuple[str, bool]:
    changes = body.change_kinds()
    if "dropped" in package:
        if _REMOVED in changes:
            return "", True
        return f"{_REMOVED} (계획 판 {version})", False
    baseline = next(
        (change.partition(" → ")[2] for change in reversed(changes)
         if change.startswith(_PERIOD) and " → " in change),
        "",
    )
    old = baseline or period(milestone, "start_date", "due_date")
    new = period(package)
    if old == new:
        return "", bool(baseline)
    return f"{_PERIOD}{old} → {new} (계획 판 {version})", False


@dataclass(frozen=True)
class Action:
    kind: str
    slug: str
    detail: str = ""
    fields: tuple[str, ...] = ()
    milestone: dict | None = None
    ledger_iid: int | None = None

    def line(self) -> str:
        return f"{self.kind} {self.slug}" + (f" {self.detail}" if self.detail else "")


def _date_fields(package: dict) -> tuple[str, str]:
    return f"start_date={package['start']}", f"due_date={package['due']}"


def _new_action(package: dict, plan: MergedPlan, scope: set[str]) -> Action:
    slug = package["slug"]
    if "dropped" in package:
        return Action("건너뜀", slug, "뺀 행")
    if package["milestone"] not in scope:
        return Action("건너뜀", slug, "다음 마일스톤 뒤")
    fields = (
        f"title={slug}", *_date_fields(package),
        f"description={package['name']}\n계획: {plan.path} 판 {plan.version}",
    )
    return Action("만듦", slug, period(package), fields)


def _existing_action(
    package: dict, milestone: dict, ledger: dict | None, plan: MergedPlan, ledger_repo: str,
) -> Action:
    slug = package["slug"]
    dropped = "dropped" in package
    if milestone.get("state") == "closed":
        if ledger is not None:
            return Action("같음", slug, "끝남")
        return Action("같음", slug) if dropped else Action("충돌", slug, "닫힌 마일스톤")
    if ledger is not None:
        body = _ledger_body(ledger, f"issues/{ledger['iid']}")
        change, recorded = _ledger_change(body, package, milestone, plan.version)
        if change:
            detail = f"{ledger_repo}#{ledger['iid']} {change}"
            return Action("원장 표시", slug, detail, milestone=milestone, ledger_iid=ledger["iid"])
        return Action("같음", slug, "원장에 있음" if recorded else "")
    if dropped:
        return Action("닫음", slug, "⚠", ("state_event=close",), milestone)
    old, new = period(milestone, "start_date", "due_date"), period(package)
    if old == new:
        return Action("같음", slug)
    return Action("날짜", slug, f"{old} → {new} ⚠", _date_fields(package), milestone)


def _plan_actions(
    settings: config.ProjectConfig, plan: MergedPlan, state: GitLabState, today: str,
) -> list[Action]:
    scope = _milestone_scope(plan, today)
    ledger_repo = settings.ledger_project.rsplit("/", 1)[1]
    actions = []
    for package in plan.data.get("work_packages", ()):
        slug = package["slug"]
        matches = state.milestones.get(slug, [])
        if len(matches) > 1:
            action = Action("충돌", slug, f"같은 제목 {len(matches)}개")
        elif not matches:
            action = _new_action(package, plan, scope)
        else:
            milestone = matches[0]
            ledgers = state.ledgers.get(milestone["id"], [])
            action = (
                Action("충돌", slug, f"원장 {len(ledgers)}개") if len(ledgers) > 1 else
                _existing_action(package, milestone, ledgers[0] if ledgers else None, plan, ledger_repo)
            )
        actions.append(action)
    return actions


def _show_summary(actions: list[Action]) -> None:
    counts = Counter(action.kind for action in actions)
    labels = ("만듦", "날짜", "닫음", "원장 표시", "같음", "건너뜀", "충돌")
    print("합계", " ".join(f"{label} {counts[label]}" for label in labels))


def _item_name(value: str) -> str:
    item = value.strip()
    return "" if item.startswith("<") and item.endswith(">") else item


def _token_item(explicit: str | None) -> str:
    if item := _item_name(explicit or ""):
        return item
    path = Path.home() / ".config" / "project" / "user.toml"
    try:
        try:
            path.lstat()  # 끊어진 링크도 설정 경로가 있는 경우다.
        except FileNotFoundError:
            return ""
        with path.open("rb") as stream:
            configured = tomllib.load(stream).get("agent_token_item", "")
    except (OSError, tomllib.TOMLDecodeError, UnicodeError):
        raise config.ConfigError("쓰기 토큰 설정 읽기 실패") from None
    if not isinstance(configured, str):
        raise config.ConfigError("쓰기 토큰 설정 읽기 실패")
    return _item_name(configured)


def _write_environment(explicit: str | None) -> dict[str, str]:
    # CP-22: 쓰기 주체의 자격 증명은 해당 glab 호출 환경에만 둔다.
    env = dict(os.environ)
    env.pop("GITLAB_TOKEN", None)
    item = _token_item(explicit)
    if not item:
        print("GitLab 주체: glab 로그인 (봇 토큰 설정 없음)")
        return env
    try:
        token = subprocess.run(
            [env.get("PLAN_SECURITY") or "security", "find-generic-password", "-s", item, "-w"],
            env=env, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout.strip()
    except (OSError, ValueError, subprocess.SubprocessError):
        token = ""
    if not token or "\0" in token:
        raise ApplyError("멈춤: GitLab 토큰 없음", 2)
    env["GITLAB_TOKEN"] = token
    return env


def _write(
    settings: config.ProjectConfig, slug: str, env: dict[str, str],
    path: str, fields: tuple[str, ...], method: str = "PUT",
) -> None:
    try:
        config.glab_api(settings, path, method=method, fields=fields, env=env)
    except config.ConfigError as error:
        reason = _glab_failure(error)
    else:
        return
    if reason in {"401", "403"}:
        raise ApplyError(f"멈춤: GitLab 쓰기 거부 {reason}", 2)
    raise ApplyError(f"실패 {slug} {reason}")


def _ledger_body(record: dict, path: str) -> LedgerBody:
    description = record.get("description")
    if description is not None and not isinstance(description, str):
        raise GitLabReadError(path)
    return LedgerBody(description or "")


def _apply_ledger(
    settings: config.ProjectConfig, plan: MergedPlan, action: Action, package: dict,
    today: str, env: dict[str, str],
) -> bool:
    assert action.milestone is not None and action.ledger_iid is not None
    path = f"{_project_path(settings)}/issues/{action.ledger_iid}"
    body = _ledger_body(_read_object(settings, path), path)
    number = body.format_number()
    if number != "2":
        print(f"{action.line()} (원장 형식 {number}, 안 함)")
        return False
    if body.section is None:
        print(f"{action.line()} (계획 변경 절 없음, 안 함)")
        return False
    change, recorded = _ledger_change(body, package, action.milestone, plan.version)
    if not change:
        print(Action("같음", action.slug, "원장에 있음" if recorded else "").line())
        return True
    try:
        description = body.append((today, change, plan.data["history"][-1]["confirm"], plan.source))
    except ValueError as error:
        print(f"{action.line()} ({error}, 안 함)")
        return False
    repo = settings.ledger_project.rsplit("/", 1)[1]
    print(f"원장 표시 {action.slug} {repo}#{action.ledger_iid} {change}")
    _write(settings, action.slug, env, path, (f"description={description}",))
    if _read_object(settings, path).get("description") != description:
        raise ApplyError(f"실패 {action.slug} 원장 대조")
    return True


def _needs_write(action: Action, approved: bool) -> bool:
    return action.kind in {"만듦", "원장 표시"} or (approved and action.kind in {"날짜", "닫음"})


def _apply(
    settings: config.ProjectConfig, plan: MergedPlan, actions: list[Action],
    today: str, approved: bool, token_item: str | None,
) -> int:
    # 생성과 원장 표시는 바로 쓸 수 있다. 기존 날짜 변경과 마감만 남았다면 승인 전에는 쓰기 토큰도 읽지 않는다.
    env = _write_environment(token_item) if any(_needs_write(a, approved) for a in actions) else {}
    path = _group_milestones_path(settings)
    failed = False
    for action, package in zip(actions, plan.data.get("work_packages", ())):
        if action.kind == "원장 표시":
            if not _apply_ledger(settings, plan, action, package, today, env):
                failed = True
            continue
        if action.kind in {"날짜", "닫음"} and not approved:
            print(f"{action.line()} (승인 없어 안 함)")
            failed = True
            continue
        print(action.line())
        if action.kind == "충돌":
            failed = True
        elif action.kind == "만듦":
            _write(settings, action.slug, env, path, action.fields, method="POST")
        elif action.milestone is not None:
            _write(settings, action.slug, env, f"{path}/{action.milestone['id']}", action.fields)
    return int(failed)


def run(argv: list[str], *, config_path: str | None = None) -> int:
    parser = argparse.ArgumentParser(prog="plan.py gitlab")
    parser.add_argument("--config", default=config_path)
    subparsers = parser.add_subparsers(dest="mode", required=True)
    for mode in ("plan", "apply"):
        sub = subparsers.add_parser(mode)
        sub.add_argument("--config", default=argparse.SUPPRESS)
        sub.add_argument("--today", type=date.fromisoformat)
        if mode == "apply":
            sub.add_argument("--approved")
            sub.add_argument("--token-item")
    args = parser.parse_args(argv)
    settings = config.load(args.config)
    print(settings.group_header())
    today = (args.today or datetime.now(ZoneInfo("Asia/Seoul")).date()).isoformat()
    try:
        plan = read_merged_plan(settings)
        print(f"계획 {plan.source} 판 {plan.version}")
        actions = _plan_actions(settings, plan, read_state(settings), today)
        if args.mode == "plan":
            print(*(action.line() for action in actions), sep="\n", end="\n" if actions else "")
            _show_summary(actions)
            return 0
        return _apply_with_approval(settings, plan, actions, today, args)
    except GitLabReadError as error:
        print(error)
        return 1


def _apply_with_approval(
    settings: config.ProjectConfig, plan: MergedPlan, actions: list[Action],
    today: str, args: argparse.Namespace,
) -> int:
    approved = bool(args.approved and args.approved.strip())
    try:
        return _apply(settings, plan, actions, today, approved, args.token_item)
    except (ApplyError, config.ConfigError, GitLabReadError) as error:
        print(error)
        if isinstance(error, ApplyError):
            return error.code
        return 2 if isinstance(error, config.ConfigError) else 1
    finally:
        if approved:
            statement = args.approved.replace("\r", r"\r").replace("\n", r"\n")
            print(f"승인: {statement}")
