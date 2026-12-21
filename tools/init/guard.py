"""init이 파일·훅·원격을 쓰기 전에 정하는 보류와 `--check` 줄 (F-PL-24·F-PL-26 project-start).

판정 함수의 원본은 harness/checks의 hook_guard(기존 훅 충돌)와 push_policy(선택 저장소)다. 수동 install.py와
같은 함수를 쓰므로 init과 install이 서로 다르게 판정하지 않는다.

판단 기준(사람이 읽을 이유):
- 기존 훅과 충돌하는 저장소는 선택 여부와 무관하게 설정·훅·파일을 바꾸지 않는다.
- 선택한 저장소는 원격 쓰기(첫 커밋·dev·기본 branch·보호·셋팅 MR)가 필요하거나 확인할 수 없으면 보류한다.
  이미 활성화한 과제의 --approve 재실행도 같다. 옛 승인 값으로 푸시 예외를 만들 수 없게 하려는 것이다.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "harness/checks"))
import hook_guard  # noqa: E402
import push_policy  # noqa: E402
from hosts import Host, adapter_for, origin_url, split_remote  # noqa: E402
from remote import Context, Repo, read_repo  # noqa: E402

PUSH_SETUP = "선택 저장소는 첫 셋팅(원격 쓰기)을 마친 뒤 선택 목록에 넣는다"


def conflict_holds(repos: list[Path], plugin: Path, config: Path) -> dict[Path, list[str]]:
    hooks = plugin / "harness/hooks"
    found = {}
    for repo in repos:
        reasons = hook_guard.conflicts(repo, hooks, config)
        if reasons:
            found[repo] = reasons
    return found


def remote_reasons(ctx: Context, repo: Path, expected: list[str]) -> list[str]:
    remote = split_remote(origin_url(repo) or "")
    if remote is None:
        return ["origin 없음"]
    state = Repo(repo.name, repo, remote[1], list(expected))
    if not read_repo(ctx, state):
        return ["원격 상태 조회 실패"]
    if state.stages():
        return [f"원격 쓰기 필요: {', '.join(state.stages())} ({PUSH_SETUP})"]
    if push_policy.base_ref(repo) != f"refs/remotes/origin/{state.default}":
        return [f"기본 ref 불일치 (원격 {state.default}) — git fetch origin; git remote set-head origin --auto 뒤 다시"]
    return []


def selected_holds(run: dict, repos: list[Path], expected: dict[Path, list[str]]) -> dict[Path, list[str]]:
    """선택 저장소 중 지금 설치하면 안 되는 것. 호스트 GET만 한다(쓰기 0)."""
    chosen = [repo for repo in repos if repo.name in push_policy.selection(run["settings"])]
    if not chosen:
        return {}
    if not run["origin"]:
        return {repo: ["원격 준비 확인 불가 (문서 저장소 origin 없음)"] for repo in chosen}
    host = adapter_for(run["host"])
    account = host.account() if host.authenticated() else None
    if account is None:
        return {repo: [f"원격 준비 확인 불가 ({host.cli} 인증 없음·오프라인)"] for repo in chosen}
    ctx = Context(host, account, run["settings"]["git"]["group"], run["protected"], Path(), [])
    found = {}
    for repo in chosen:
        reasons = push_policy.readiness(repo, repo.name, run["settings"]) or remote_reasons(ctx, repo, expected.get(repo, []))
        if reasons:
            found[repo] = reasons
    return found


def hold_report(name: str, reasons: list[str]) -> str:
    return f"사람 몫 {name}: 보류 ({'; '.join(reasons)}) — {hook_guard.RECOVERY}"


def selected_lines(host: Host | None, repo: Path) -> list[str]:
    """`--check`: 선택 저장소의 설치 표시와 기준 대조. 로컬 원본은 origin/HEAD, 원격은 호스트 조회."""
    name = repo.name
    try:
        ctx = push_policy.active(repo)
    except push_policy.PolicyError as exc:
        return [f"셋팅 안 됨 {name}: 검증 푸시 {exc.reason}"]
    if ctx is None:
        return [f"셋팅 안 됨 {name}: 검증 푸시 설치 필요 (install.py 재설치)"]
    if host is None:
        return []  # 인증 없음은 기존 `확인 못 함` 줄이 이미 알린다.
    status, default = host.default_branch(push_policy.remote_path(ctx.origin)[1])
    if status != 200 or not default:
        return [f"셋팅 안 됨 {name}: 확인 못 함 (원격 기본 branch 조회 실패)"]
    if ctx.base != f"refs/remotes/origin/{default}":
        return [f"셋팅 안 됨 {name}: 기본 ref 다름 (origin/HEAD {ctx.base.removeprefix('refs/remotes/')}, 원격 {default}) "
                "— git fetch origin; git remote set-head origin --auto 뒤 다시 진단"]
    return []


def check_lines(repos: list[Path], plugin: Path, config: Path, selected: list[str], host: Host | None) -> list[str]:
    lines = []
    for repo, reasons in conflict_holds(repos, plugin, config).items():
        lines.append(f"셋팅 안 됨 {repo.name}: 훅 충돌 ({'; '.join(reasons)})")
    for repo in repos:
        if repo.name in selected:
            lines += selected_lines(host, repo)
    return lines
