"""과제 설정에 적힌 저장소마다 하네스를 건다.

    python <Plugin clone>/harness/install.py docs/project.toml          # 걸기
    python <Plugin clone>/harness/install.py docs/project.toml --remove # 풀기

workspace는 project.toml이 든 폴더의 상위 폴더다. 저장소 로컬 git 설정만 바꾸고
작업 트리는 건드리지 않는다. exit 0 = 모두 연결·해제, 1 = 보류·실패가 하나라도 있음.

판단 기준(F-PL-24 project-start 3절, 사람이 읽을 이유):
- 먼저 모든 저장소를 한꺼번에 검사하고 나서 쓴다. 기존 훅(기본 .git/hooks, 전역·로컬·worktree의 다른 경로,
  구판이 보관한 다른 경로, 다른 과제 설정)과 겹치면 그 저장소는 아무것도 바꾸지 않고 보류한다.
  예전 설치기는 경로를 보관만 해서 설치 중에 이전 pre-push의 거부가 사라졌다. 이것을 막는 것이 목적이다.
- `[git] verified_push_repos`로 고른 저장소는 로컬 준비 조건과 호스트의 기본 branch를 대조한 뒤에만 켠다.
  오프라인이면 보류한다. 다른 저장소는 종전 규칙대로 걸리고 미선택 표시(`off`)만 남긴다.
- 같은 설치를 반복하면 값이 같은 키는 다시 쓰지 않는다. 도중에 실패하면 이번에 바꾼 키를 되돌리고,
  되돌림까지 실패하면 남은 키와 수동 복구 명령을 알린다.
- --remove는 현재 값의 소유자가 이 플러그인임을 확인한 뒤 플러그인이 바꾼 키만 되돌린다.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

HOOKS = (Path(__file__).parent / "hooks").resolve()
sys.path.append(str(Path(__file__).resolve().parent / "checks"))
import hook_guard  # noqa: E402  CP-31·CP-33: 충돌 판정의 원본
import push_policy  # noqa: E402  CP-33: 선택 판정의 원본

HOOKS_KEY = hook_guard.HOOKS_KEY
PREVIOUS_HOOKS_KEY = hook_guard.PREVIOUS_HOOKS_KEY
PROJECT_CONFIG_KEY = hook_guard.PROJECT_CONFIG_KEY
MARKER_KEY = push_policy.MARKER_KEY
OWN_KEYS = (HOOKS_KEY, PREVIOUS_HOOKS_KEY, PROJECT_CONFIG_KEY, MARKER_KEY)

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


class Hold(Exception):
    """보류: 이 저장소에는 아무것도 쓰지 않는다."""

    def __init__(self, reasons: list[str]):
        super().__init__("; ".join(reasons))
        self.reasons = reasons


class RestoreFailed(Exception):
    def __init__(self, keys: list[str], code: int):
        super().__init__(", ".join(keys))
        self.keys, self.code = keys, code


def git_config(repo: Path, *args: str, missing: int = 0) -> bytes | None:
    # Git on macOS otherwise normalizes path arguments, including values being restored.
    command = ["git", "-C", str(repo), "-c", "core.precomposeunicode=false", "config", "--local", *args]
    result = subprocess.run(command, stdout=subprocess.PIPE, check=False)
    if result.returncode:
        if result.returncode == missing:
            return None
        raise subprocess.CalledProcessError(result.returncode, command)
    return result.stdout


def read_config(repo: Path, key: str, *options: str) -> str | None:
    value = git_config(repo, "--null", *options, "--get", key, missing=1)
    return None if value is None else os.fsdecode(value.removesuffix(b"\0"))


def is_our_hooks(path: Path) -> bool:
    return hook_guard.same_path(path, HOOKS)


def set_value(repo: Path, key: str, value: str | None) -> None:
    if value is None:
        git_config(repo, "--unset-all", key, missing=5)
    else:
        git_config(repo, key, value)


def apply(repo: Path, wanted: dict[str, str | None]) -> None:
    """값이 다른 키만 쓴다. 실패하면 이번에 바꾼 키를 처음 값으로 되돌린다."""
    before = {key: read_config(repo, key) for key in wanted}
    changed = []
    try:
        for key, value in wanted.items():
            if before[key] != value:
                changed.append(key)
                set_value(repo, key, value)
    except subprocess.CalledProcessError as exc:
        left = []
        for key in reversed(changed):
            try:
                # 쓰기에 실패한 키는 바뀌지 않았을 수 있다. 지금 값이 처음과 같으면 건드리지 않는다.
                if read_config(repo, key) != before[key]:
                    set_value(repo, key, before[key])
            except subprocess.CalledProcessError:
                left.append(key)
        if left:
            raise RestoreFailed(sorted(left), exc.returncode) from None
        raise


def manual_restore(repo: Path, keys: list[str], before: dict[str, str | None]) -> list[str]:
    lines = []
    for key in keys:
        value = before.get(key)
        tail = f"--unset-all {key}" if value is None else f"{key} {shlex.quote(value)}"
        lines.append(f"git -C {shlex.quote(repo.as_posix())} config --local {tail}")
    return lines


def host_default(cfg: dict, origin: str) -> str | None:
    """선택 저장소 설치 전 호스트 조회(CP-30 어댑터). 오프라인·인증 없음·실패는 None."""
    from hosts import adapter_for  # tools/init/hosts.py — push_policy가 경로를 더했다.

    host, path = push_policy.remote_path(origin)
    adapter = adapter_for(host)
    if not adapter.authenticated():
        return None
    status, branch = adapter.default_branch(path)
    return branch if status == 200 else None


def selected_values(repo: Path, name: str, cfg: dict, config: Path) -> str:
    reasons = push_policy.readiness(repo, name, cfg)
    if reasons:
        raise Hold(reasons)
    origin = push_policy.origin_url(repo) or ""
    base = push_policy.base_ref(repo) or ""
    remote = host_default(cfg, origin)
    if remote is None:
        raise Hold(["호스트에서 기본 branch를 확인하지 못함 (오프라인·인증 없음·조회 실패)"])
    mismatch = push_policy.default_mismatch(base, remote)
    if mismatch:
        raise Hold([mismatch])
    return push_policy.marker_value(name, config, origin, base)


def plan_install(repo: Path, name: str, cfg: dict, config: Path, selected: list[str]) -> dict[str, str | None]:
    """설치할 값. 보류면 Hold. 아직 아무것도 쓰지 않는다."""
    reasons = hook_guard.conflicts(repo, HOOKS, config)
    if reasons:
        raise Hold(reasons)
    marker = selected_values(repo, name, cfg, config) if name in selected else "off"
    current = read_config(repo, HOOKS_KEY)
    wanted: dict[str, str | None] = {}
    # 최초 설치 전의 경로만 보관한다(JSON null = 원래 없었음). 재설치 때 덮어쓰면 제거 후에도 이 하네스가 남는다.
    if read_config(repo, PREVIOUS_HOOKS_KEY) is None and (current is None or not is_our_hooks(repo / current)):
        wanted[PREVIOUS_HOOKS_KEY] = json.dumps(current)
    wanted.update({HOOKS_KEY: HOOKS.as_posix(), PROJECT_CONFIG_KEY: config.as_posix(), MARKER_KEY: marker})
    return wanted


def plan_remove(repo: Path, config: Path) -> dict[str, str | None]:
    """되돌릴 값. 현재 값이 이 플러그인 것인지 확인되지 않으면 Hold(수동 복구 대상)."""
    current = read_config(repo, HOOKS_KEY)
    saved = read_config(repo, PREVIOUS_HOOKS_KEY)
    if current is not None and not is_our_hooks(repo / current):
        raise Hold([f"현재 훅 경로 {current}의 소유자가 이 플러그인이 아님 (설치 뒤 바뀜)"])
    try:
        previous = json.loads(saved) if saved is not None else None
    except ValueError:
        raise Hold([f"{PREVIOUS_HOOKS_KEY} 값이 잘못됨 (원래 값 증거 불완전)"]) from None
    if not (previous is None or isinstance(previous, str)):
        raise Hold([f"{PREVIOUS_HOOKS_KEY} 값이 잘못됨 (원래 값 증거 불완전)"])
    if current is None and saved is not None:
        raise Hold(["훅 경로가 설치 뒤 지워짐 (보관한 원래 값을 되돌릴 근거 부족)"])
    configured = read_config(repo, PROJECT_CONFIG_KEY, "--path")
    if configured is not None and not hook_guard.same_path(repo / configured, config):
        raise Hold(["project.config가 다른 과제를 가리킴"])
    return {HOOKS_KEY: previous if current is not None else None, PROJECT_CONFIG_KEY: None,
            PREVIOUS_HOOKS_KEY: None, MARKER_KEY: None}


def print_hold(name: str, reasons: list[str]) -> None:
    print("\n".join(hook_guard.hold_lines(name, reasons)))


def run(repo: Path, name: str, wanted: dict[str, str | None], remove: bool) -> bool:
    before = {key: read_config(repo, key) for key in wanted}
    try:
        apply(repo, wanted)
    except RestoreFailed as exc:
        print(f"실패: {name} (git config exit {exc.code}); 되돌림 실패: {', '.join(exc.keys)}")
        for line in manual_restore(repo, exc.keys, before):
            print(f"  수동 복구: {line}")
        return False
    except subprocess.CalledProcessError as exc:
        print(f"실패: {name} (git config exit {exc.returncode}); 이번에 바꾼 설정은 되돌림")
        return False
    print(f"해제: {name}" if remove else f"연결: {name} -> {HOOKS.as_posix()}")
    return True


def targets(cfg: dict, workspace: Path, only: list[str] | None = None) -> list[tuple[str, Path]]:
    found = []
    repos = cfg.get("workspace", {}).get("repos", [])
    for name in dict.fromkeys(repos if isinstance(repos, list) else []):
        if only is not None and name not in only:
            continue  # init이 보류한 저장소: 아무것도 바꾸지 않는다.
        repo = workspace / name
        if not (repo / ".git").exists():
            print(f"건너뜀: {repo} (git 저장소 아님)")
            continue
        found.append((name, repo))
    return found


def preflight(found: list[tuple[str, Path]], cfg: dict, config: Path, remove: bool) -> list:
    """모든 저장소를 먼저 판정한다(일괄 선검사). (이름, 경로, 값 또는 보류 사유)."""
    selected = [] if remove else push_policy.selection(cfg)
    plans = []
    for name, repo in found:
        try:
            wanted = plan_remove(repo, config) if remove else plan_install(repo, name, cfg, config, selected)
        except Hold as hold:
            wanted = hold.reasons
        except (subprocess.CalledProcessError, hook_guard.Unknown):
            wanted = ["확인 못 함 (git 설정 읽기 실패)"]
        plans.append((name, repo, wanted))
    return plans


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="install.py",
        description="과제 설정(project.toml)에 적힌 저장소마다 하네스(git hook)를 걸거나 푼다.",
    )
    parser.add_argument("config", help="과제 설정 파일 경로 (예: docs/project.toml)")
    parser.add_argument("--remove", action="store_true", help="걸지 않고 풀기")
    parser.add_argument("--only", action="append", metavar="NAME", help="이 저장소만 (init이 보류한 저장소를 뺄 때)")
    args = parser.parse_args()
    config = Path(args.config).resolve()
    try:
        with config.open("rb") as f:
            cfg = tomllib.load(f)
        plans = preflight(targets(cfg, config.parent.parent, args.only), cfg, config, args.remove)
    except push_policy.PolicyError as exc:
        print(f"설정 오류: {exc.reason} — 아무 저장소도 바꾸지 않음. 다음: {exc.action}")
        return 1
    except (OSError, ValueError) as exc:
        print(f"실패: 과제 설정을 읽을 수 없음 ({config.name}: {type(exc).__name__})")
        return 1
    status = 0
    for name, repo, wanted in plans:
        if isinstance(wanted, list):
            print_hold(name, wanted)
            status = 1
            continue
        if not args.remove and wanted[MARKER_KEY] != "off":
            # 활성화 전에 알린다(F-PL-24 project-start 4절).
            print(f"안내: {name} 검증·푸시는 등록 경로 {repo.as_posix()}의 작업 트리에서만 (다른 위치의 worktree는 거절)")
        if not run(repo, name, wanted, args.remove):
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
