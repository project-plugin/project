"""Apply the user's role assignments at project agent entry points (I4, I5, K4)."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


COUNCIL_AGENTS = {"project:council-isolated", "project:council-member"}
ROLES_DIR = Path(__file__).resolve().parents[2] / "council" / "roles"
ROLE_MARKER = re.compile(r"^\[project-role:([a-z][a-z0-9_-]*)\](?:\s|$)")
MODEL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]*")
EFFORTS = {"low", "medium", "high", "xhigh", "max", "minimal", "none"}


@dataclass(frozen=True)
class Assignment:
    tool: str
    model: str
    alias: str | None = None
    effort: str | None = None


def normalize_role(role):
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", role):
        raise ValueError("역할 ID 형식이 잘못됐습니다")
    key = role.replace("-", "_")
    if key == "reviewer":
        return "code_review"
    return key


def known_role(role, roles):
    return role in roles or role in {"code_review", "qa_judge"} or (ROLES_DIR / (role.replace("_", "-") + ".md")).is_file()


def default_config():
    return Path.home() / ".config" / "project" / "models.toml"


def load_roles():
    try:
        import tomllib
    except ImportError:
        raise ValueError("모델 배정을 읽으려면 Python 3.11 이상이 필요합니다") from None
    try:
        with default_config().open("rb") as config:
            roles = tomllib.load(config).get("roles", {})
    except (OSError, ValueError):
        raise ValueError("~/.config/project/models.toml을 읽거나 분석할 수 없습니다") from None
    if not isinstance(roles, dict):
        raise ValueError("models.toml의 [roles]가 테이블이어야 합니다")
    result = {}
    for key, value in roles.items():
        role = normalize_role(key)
        if role in result:
            raise ValueError(f"models.toml에 역할이 중복됩니다 ({role})")
        result[role] = value
    return result


def assignment_for(roles, role):
    if role not in roles:
        return None
    value = roles[role]
    if not isinstance(value, dict):
        raise ValueError(f"models.toml의 역할 지정이 올바르지 않습니다 ({role})")
    tool, model, alias, effort = (value.get(key) for key in ("tool", "model", "alias", "effort"))
    if not isinstance(model, str) or not MODEL_NAME.fullmatch(model):
        raise ValueError(f"models.toml에 유효한 모델 ID가 필요합니다 ({role})")
    if tool not in (None, "claude", "claude-code", "codex"):
        raise ValueError(f"이 검토 명령이 지원하는 tool은 claude-code와 codex입니다 ({role})")
    if alias is not None and (not isinstance(alias, str) or not MODEL_NAME.fullmatch(alias)):
        raise ValueError(f"models.toml의 alias 값이 올바르지 않습니다 ({role})")
    if effort is not None and (not isinstance(effort, str) or effort not in EFFORTS):
        raise ValueError(f"models.toml의 effort 값이 올바르지 않습니다 ({role})")
    return Assignment("claude-code" if tool in {None, "claude", "claude-code"} else tool, model, alias, effort)


def description_role(description, roles):
    marker = ROLE_MARKER.match(description) if isinstance(description, str) else None
    if marker:
        role = normalize_role(marker[1])
        if not known_role(role, roles):
            raise ValueError("project 검토 역할 ID를 확인하세요")
        return role
    if roles or isinstance(description, str) and description.startswith("[project-role:"):
        raise ValueError("description을 [project-role:역할]로 시작하세요 (예: [project-role:challenger])")
    return None


def check_claude_call(event):
    call = event.get("tool_input") if isinstance(event, dict) else None
    if not isinstance(call, dict):
        raise ValueError("Agent 호출 입력을 확인할 수 없습니다")
    agent = call.get("subagent_type")
    if not isinstance(agent, str) or agent not in COUNCIL_AGENTS:
        return
    roles = load_roles()
    role = description_role(call.get("description"), roles)
    assignment = assignment_for(roles, role)
    actual = call.get("model")
    if not isinstance(actual, str) or not actual or actual == "inherit":
        raise ValueError("project Agent 호출에는 model을 명시해야 합니다")
    if assignment is None:
        return
    if assignment.tool != "claude-code":
        raise ValueError(f"{role} 역할은 {assignment.tool}의 {assignment.model}로 지정돼 있습니다. "
                         "council/models.md의 호출 절차를 사용하세요")
    if actual not in {assignment.model, assignment.alias}:
        raise ValueError(f"{role} 역할의 모델 지정과 일치하지 않습니다 ({assignment.alias or assignment.model})")


def claude_hook():
    try:
        check_claude_call(json.load(sys.stdin))
    except ValueError as err:
        reason = str(err)
        if isinstance(err, json.JSONDecodeError):
            reason = "Agent 호출 입력을 해석할 수 없습니다"
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}, ensure_ascii=False))
    return 0


def isolated_cwd(path):
    import bundle

    problems = bundle.Problems()
    # 상위 폴더의 지시나 저장소 문맥이 섞이면 검토자에게 선별한 자료만 전달한다는 전제가 깨진다.
    bundle.check_upward(path, problems)
    if problems.code or any((folder / ".git").exists() for folder in (path, *path.parents)):
        raise ValueError("격리 검토 작업 폴더 위에 Git 또는 툴 지시 파일이 있습니다")
    if not (path / "copies.txt").is_file():
        raise ValueError("격리 검토에는 bundle.py가 생성한 자료 묶음 폴더가 필요합니다")


def codex_args(assignment):
    command = ["codex", "--ask-for-approval", "never", "exec", "--ignore-user-config",
               "--ignore-rules", "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only",
               "-m", assignment.model, "-c", "project_doc_max_bytes=0"]
    if assignment.effort:
        command += ["-c", f'model_reasoning_effort="{assignment.effort}"']
    return command + ["-"]


def record_event(record, **event):
    print(json.dumps(event, ensure_ascii=False), file=record, flush=True)


def check_round(round_id):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}", round_id):
        raise ValueError("회차는 영문, 숫자, 하이픈이나 밑줄로 적습니다")


# 검토 기록은 새 파일로만 만든다. 같은 경로로 재시도할 때 이전 호출의 근거가 사라지는 일을 막는다.
def run_codex(args, role):
    check_round(args.round)
    with args.record.open("x", encoding="utf-8") as record:
        try:
            assignment = resolve(role)
            record_event(record, status="requested", role=role, round=args.round,
                         assignment=asdict(assignment) if assignment else None, fallback=None)
            return execute_codex(args, role, assignment, record)
        except (OSError, ValueError) as err:
            record_event(record, status="not_run", role=role, round=args.round,
                         reason=type(err).__name__, actual_model=None)
            if isinstance(err, OSError):
                raise ValueError("검토 명령을 실행할 수 없습니다. Codex 설치와 입출력 경로를 확인하세요") from None
            raise


def execute_codex(args, role, assignment, record):
    if assignment is None or assignment.tool != "codex":
        raise ValueError(f"{role} 역할에 Codex가 지정돼 있지 않습니다")
    cwd = args.cwd.resolve(strict=True)
    if not cwd.is_dir():
        raise ValueError("--cwd는 디렉터리여야 합니다")
    if role == "challenger" or args.isolated:
        isolated_cwd(cwd)
    exit_code, output_published = codex_result(codex_args(assignment), cwd, args.output)
    if exit_code != 0:
        status = "cli_failed"
    else:
        status = "cli_completed" if output_published else "output_failed"
    record_event(record, status=status, tool="codex", invoked_model=assignment.model,
                 actual_model=None, exit_code=exit_code)
    if status == "output_failed":
        print("검토 응답이 비었거나 출력 경로에 이미 파일이 있습니다", file=sys.stderr)
        return 2
    return exit_code if exit_code >= 0 else 128 - exit_code


def codex_result(command, cwd, output):
    if output is None:
        return subprocess.run(command, cwd=cwd, check=False).returncode, True
    if os.path.lexists(output):
        raise ValueError("이미 사용한 검토 출력 경로입니다")
    with tempfile.NamedTemporaryFile(dir=output.parent) as stream:
        status = subprocess.run(command, cwd=cwd, stdout=stream, check=False).returncode
        if status == 0 and Path(stream.name).stat().st_size:
            try:
                os.link(stream.name, output)
            except OSError:
                return status, False
            return status, True
        return status, False


def resolve(role):
    roles = load_roles()
    if not known_role(role, roles):
        raise ValueError(f"지원하지 않는 역할입니다 ({role})")
    return assignment_for(roles, role)


def resolve_for_call(args, role):
    if args.record is None and args.round is None:
        return resolve(role)
    if args.record is None or args.round is None:
        raise ValueError("--round와 --record를 함께 넘깁니다")
    check_round(args.round)
    with args.record.open("x", encoding="utf-8") as record:
        try:
            assignment = resolve(role)
        except ValueError:
            record_event(record, role=role, round=args.round, status="not_run", reason="invalid_assignment")
            raise
        record_event(record, role=role, round=args.round, status="resolved",
                     assignment=asdict(assignment) if assignment else None)
    return assignment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="verb", required=True)
    sub.add_parser("claude-hook")
    query = sub.add_parser("resolve")
    query.add_argument("role")
    query.add_argument("--round")
    query.add_argument("--record", type=Path)
    run = sub.add_parser("run-codex")
    run.add_argument("role")
    run.add_argument("--cwd", type=Path, required=True)
    run.add_argument("--round", required=True)
    run.add_argument("--record", type=Path, required=True)
    run.add_argument("--output", type=Path)
    run.add_argument("--isolated", action="store_true")
    args = parser.parse_args()
    if args.verb == "claude-hook":
        return claude_hook()
    try:
        role = normalize_role(args.role)
        if args.verb == "run-codex":
            return run_codex(args, role)
        assignment = resolve_for_call(args, role)
        print(json.dumps({"role": role, "assignment": asdict(assignment) if assignment else None},
                         ensure_ascii=False))
        return 0
    except ValueError as err:
        print(err, file=sys.stderr)
    except OSError:
        print("실행 기록을 새로 만들 수 없습니다. 경로와 회차 중복을 확인하세요", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
