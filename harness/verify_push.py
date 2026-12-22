"""선택 저장소의 푸시 전 검증 (F-PL-24 project-start 3절 "커밋과 검증").

    python <Plugin>/harness/verify_push.py --repo <저장소> --plan <계획 Markdown> [--approve-command '<명령>']

작업 공간 루트나 대상 저장소 안에서 폴더 이름으로 지정한다. 계획 경로는 실행 위치 기준이다.
exit 0 = 성공, 1 = 정책 거부·검증 실패, 2 = 인자 오류·승인 필요.

판단 기준(사람이 읽을 이유):
- 실행하는 것은 사람이 확인한 `[verify].<저장소>` 명령 하나뿐이다. 계획 본문이나 푸시 훅은 명령을 실행하지 않는다.
  처음과 명령이 바뀐 뒤에는 화면에 보인 명령 원문을 `--approve-command`로 다시 넘겨야 실행한다.
- 실행 직전에 이전 합격을 지운다. 실패·중단하면 같은 SHA라도 다시 검증해야 푸시할 수 있다.
- 먼저 실행권을 얻은 검증만 결과를 쓴다. 실행 중에는 다른 검증과 푸시를 거부한다.
- 결과는 작업 트리 전용 Git 관리 폴더에만 남긴다. 명령 출력과 인증 정보는 기록하지 않는다.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent / "checks"))
import push_policy as policy  # noqa: E402  CP-33: 검증 조건의 원본
from hook_guard import same_path  # noqa: E402

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


class ArgError(Exception):
    """인자 오류(exit 2)."""


class NeedApproval(Exception):
    """승인 필요·불일치(exit 2)."""


def locate(name: str, cwd: Path) -> Path:
    """대상 저장소의 작업 트리. 등록한 작업 트리 안에서는 그 트리만, 작업 공간 루트에서는 등록한 폴더를 쓴다."""
    top = policy.out(cwd, "rev-parse", "--show-toplevel")
    if top is None:
        repo = cwd / name
        if not policy.folder_ok(name) or policy.out(repo, "rev-parse", "--show-toplevel") is None:
            raise ArgError(f"작업 공간 루트에 저장소 폴더 {name} 없음")
        if not same_path(Path(policy.out(repo, "rev-parse", "--show-toplevel")), repo):
            raise ArgError(f"{name}은 독립 Git 저장소가 아님")
        return repo
    top_path = Path(top)
    config = policy.configured_path(top_path)
    if config is not None and config.is_file():
        cfg = policy.load_config(config)
        here = policy.registered_name(cfg, config, top_path)
        if here is not None and here != name and same_path(config.parent.parent / here, top_path):
            raise ArgError(f"지금 위치는 {here} 저장소 (--repo {here} 또는 작업 공간 루트에서 실행)")
    return top_path


def approval(ctx: policy.Active, command: str, requested: str | None) -> None:
    folder = policy.state_dir(ctx.top)
    record = folder / "approval.json"
    shown = f"명령 `{command}`, 실행 위치 {ctx.top.as_posix()}"
    if requested is not None:
        if requested != command:
            raise NeedApproval(f"승인할 명령이 현재 설정과 다름. 현재 설정: {shown}")
        if not policy.approved(ctx):
            # 승인 대상이 바뀌면 이전 성공도 무효다.
            (folder / "result.json").unlink(missing_ok=True)
            folder.mkdir(parents=True, exist_ok=True)
            write_json(record, {"key": policy.approval_key(ctx, command), "time": now()})
        return
    if not policy.approved(ctx):
        (folder / "result.json").unlink(missing_ok=True)
        raise NeedApproval(f"검증 명령 승인 필요: {shown}. 확인했으면 --approve-command '{command}'를 더해 다시 실행")


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def write_json(path: Path, data: dict) -> None:
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    os.replace(temporary, path)


def acquire(ctx: policy.Active) -> Path:
    folder = policy.state_dir(ctx.top)
    folder.mkdir(parents=True, exist_ok=True)
    lock = folder / "lock"
    state = policy.lock_state(ctx.top)
    if state == "stale":
        # 중단된 실행: 그 프로세스가 끝난 것을 확인했으므로 표시만 지우고 새로 실행한다.
        print(f"[verify] 중단된 이전 검증의 실행 표시를 정리함 ({lock.as_posix()})")
        lock.unlink(missing_ok=True)
    elif state == "unknown":
        raise policy.PolicyError("검증 실행 표시를 읽을 수 없음 (비었거나 깨짐)", policy.lock_action(ctx.top))
    try:
        handle = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise policy.PolicyError("다른 검증이 실행 중", policy.lock_action(ctx.top)) from None
    with os.fdopen(handle, "w", encoding="utf-8") as target:
        json.dump({"pid": os.getpid(), "time": now()}, target)
    return lock


def snapshot(ctx: policy.Active, plan_path: Path) -> tuple:
    """실행 전후에 같아야 하는 것: HEAD, branch, 계획, 설정, 작업 트리."""
    try:
        plan = plan_path.read_bytes()
        config = ctx.config.read_bytes()
    except OSError:
        return ("읽기 실패",)
    return (policy.head_sha(ctx.top), policy.current_branch(ctx.top), policy.digest(plan), policy.digest(config),
            policy.clean(ctx.top))


def prepare(ctx: policy.Active, plan_path: Path) -> tuple[str, int, policy.Plan]:
    branch, number = policy.work_branch(ctx)
    plan = policy.read_plan(ctx, plan_path, number)
    if not policy.clean(ctx.top):
        raise policy.PolicyError("작업 트리에 변경 있음 (추적·미추적)", "커밋하거나 정리한 뒤 다시 검증")
    return branch, number, plan


def execute(ctx: policy.Active, command: str, plan_path: Path, expected: dict, lock: Path) -> int:
    folder = policy.state_dir(ctx.top)
    (folder / "result.json").unlink(missing_ok=True)  # 실행 직전에 이전 합격을 무효화한다.
    before = snapshot(ctx, plan_path)
    print(f"[verify] 실행: {command} (위치 {ctx.top.as_posix()})", flush=True)
    try:
        code = subprocess.run(["sh", "-c", command], cwd=ctx.top, stdin=subprocess.DEVNULL, check=False).returncode
    except OSError:
        code = 127
    after = snapshot(ctx, plan_path)
    if code != 0:
        raise policy.PolicyError(f"검증 명령 exit {code}", "고친 뒤 다시 검증 (이 SHA의 이전 합격은 무효)")
    if before != after:
        raise policy.PolicyError("실행 중 HEAD·branch·계획·설정·작업 트리가 바뀜", "변경을 정리하고 다시 검증")
    record = policy.read_json(lock)
    if not record or record.get("pid") != os.getpid():
        raise policy.PolicyError("실행권을 잃음 (다른 실행이 표시를 바꿈)", "다시 검증")
    write_json(folder / "result.json", {**expected, "exit": 0, "time": now()})
    return 0


def verify(args: argparse.Namespace) -> int:
    top = locate(args.repo, Path.cwd())
    ctx = policy.active(top)
    if ctx is None:
        raise policy.PolicyError(f"{args.repo}는 선택·설치된 검증 저장소가 아님",
                                 "[git] verified_push_repos에 넣고 install.py로 설치한 뒤 다시")
    if ctx.name != args.repo:
        raise ArgError(f"--repo {args.repo}와 이 작업 트리의 저장소 {ctx.name}가 다름")
    command = ctx.command
    if command is None:
        raise policy.PolicyError(f"검증 명령 없음 ([verify].{ctx.name})", "project.toml에 단일 명령을 적고 다시 진단")
    sha = policy.head_sha(ctx.top) or "(HEAD 없음)"
    number = policy.branch_number(policy.current_branch(ctx.top))
    print(f"[verify] 대상: {ctx.name} #{number or '?'} {sha}")
    approval(ctx, command, args.approve_command)
    branch, number, plan = prepare(ctx, Path(args.plan))
    print(f"[verify] 계획 {plan.relative}, issue {plan.url}")
    lock = acquire(ctx)
    try:
        expected = policy.evidence(ctx, branch, sha, plan, command)
        execute(ctx, command, ctx.workspace / plan.relative, expected, lock)
    finally:
        record = policy.read_json(lock)
        if record and record.get("pid") == os.getpid():
            lock.unlink(missing_ok=True)
    print(f"[verify] 성공: {ctx.name} #{number} {sha}. 이 SHA를 같은 이름의 origin branch로 푸시할 수 있음")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="verify_push.py", description="선택 저장소의 검증 명령을 실행하고 푸시 증거를 남긴다.")
    parser.add_argument("--repo", required=True, help="workspace.repos의 폴더 이름")
    parser.add_argument("--plan", required=True, help="작업 블록이 든 계획 Markdown (실행 위치 기준)")
    parser.add_argument("--approve-command", help="화면에 보인 검증 명령 원문 (첫 실행·명령 변경 때)")
    args = parser.parse_args()
    try:
        return verify(args)
    except (ArgError, NeedApproval) as exc:
        print(f"[verify] {exc}", file=sys.stderr)
        return 2
    except policy.PolicyError as exc:
        print(f"[verify] 거부: {args.repo}: {exc.reason}\n  다음: {exc.action}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
