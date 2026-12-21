"""기존 훅 충돌 판정 (F-PL-24 project-start 3절 "기존 훅과 재실행"). 표준 라이브러리만 쓴다.

수동 install.py, init 설치, `init.py --check`, `--diagnose`가 모두 이 함수 하나로 판정한다.
CP-31·CP-33: 다른 도구가 관리하는 훅을 이 플러그인이 대신 실행하거나 교체하지 않는다. 판정이 서지 않으면
"확인 못 함"으로 보류한다(안전한 쪽). 사유 문자열에는 저장소 이름·설정 출처·경로·훅 이름만 넣고
훅 내용이나 설정 값 원문(비밀값일 수 있는 것)은 넣지 않는다.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

# Git이 실행하는 훅 이름(githooks(5)). 이 이름의 파일이 기본 훅 폴더에 있으면 실행될 수 있는 훅으로 본다.
HOOK_NAMES = frozenset((
    "applypatch-msg", "pre-applypatch", "post-applypatch", "pre-commit", "pre-merge-commit",
    "prepare-commit-msg", "commit-msg", "post-commit", "pre-rebase", "post-checkout", "post-merge",
    "pre-push", "pre-receive", "update", "proc-receive", "post-receive", "post-update",
    "reference-transaction", "push-to-checkout", "pre-auto-gc", "post-rewrite", "sendemail-validate",
    "fsmonitor-watchman", "p4-changelist", "p4-prepare-changelist", "p4-post-changelist", "p4-pre-submit",
    "post-index-change",
))
HOOKS_KEY = "core.hooksPath"
PREVIOUS_HOOKS_KEY = "project.previousHooksPath"
PROJECT_CONFIG_KEY = "project.config"
RECOVERY = (
    "복구 순서: ① 기존 훅의 검사 책임과 공존 여부를 관리자가 검토 ② 충돌 해소(도구는 자동 교체·삭제하지 않음) "
    "③ --diagnose로 다시 진단 ④ install.py 재설치 ⑤ init.py --check exit 0 확인. "
    "설치된 구판은 소유가 확인되면 install.py --remove로 원래 값을 되돌릴 수 있다(충돌이 남으면 계속 보류)"
)


class Unknown(Exception):
    """판정할 수 없음. 보류 사유가 된다."""


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    # 진단·검사는 읽기만 한다. GIT_OPTIONAL_LOCKS=0이면 status 같은 명령도 index를 다시 쓰지 않는다.
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    try:
        return subprocess.run(
            ["git", "-C", str(repo), "-c", "core.precomposeunicode=false", *args],
            stdin=subprocess.DEVNULL, capture_output=True, env=env, check=False,
        )
    except OSError as exc:
        raise Unknown("git 실행 실패") from exc


def text(data: bytes) -> str:
    return os.fsdecode(data)


def same_path(first: Path, second: Path) -> bool:
    """같은 실제 경로인가. 링크·대소문자·NFC/NFD 표기가 달라도 같은 폴더면 참."""
    try:
        if os.path.normcase(os.path.realpath(first)) == os.path.normcase(os.path.realpath(second)):
            return True
        return first.samefile(second)
    except OSError:
        return False


def toplevel(repo: Path) -> Path:
    result = git(repo, "rev-parse", "--path-format=absolute", "--show-toplevel", "--git-common-dir")
    lines = text(result.stdout).splitlines()
    if result.returncode or len(lines) != 2:
        raise Unknown("Git 작업 트리 아님")
    return Path(lines[0])


def common_dir(repo: Path) -> Path:
    result = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if result.returncode:
        raise Unknown("Git 관리 폴더 확인 실패")
    return Path(text(result.stdout).strip())


def effective_hooks(repo: Path) -> tuple[str, str, str] | None:
    """(설정 출처 scope, 출처 파일, 값) — Git이 실제로 쓰는 마지막 core.hooksPath. 없으면 None."""
    result = git(repo, "config", "--show-scope", "--show-origin", "-z", "--get-all", HOOKS_KEY)
    if result.returncode == 1 and not result.stdout:
        return None
    if result.returncode:
        raise Unknown("core.hooksPath 읽기 실패")
    fields = text(result.stdout).split("\0")
    if len(fields) < 4 or (len(fields) - 1) % 3:
        raise Unknown("core.hooksPath 출처 해석 실패")
    scope, origin, value = fields[-4:-1]
    return scope, origin, value


def expanded_hooks(repo: Path) -> str:
    result = git(repo, "config", "--path", "--get", HOOKS_KEY)
    if result.returncode:
        raise Unknown("core.hooksPath 경로 확장 실패")
    return text(result.stdout).rstrip("\n")


def local_value(repo: Path, key: str, *options: str) -> str | None:
    result = git(repo, "config", "--local", *options, "--get", key)
    if result.returncode == 1:
        return None
    if result.returncode:
        raise Unknown(f"{key} 읽기 실패")
    return text(result.stdout).rstrip("\n")


def default_hook_names(repo: Path) -> list[str]:
    """기본 훅 폴더(<git-common-dir>/hooks)에서 실행될 수 있는 훅 이름. `*.sample`은 빈 기본 경로로 본다."""
    hooks = common_dir(repo) / "hooks"
    if hooks.is_symlink() or getattr(os.path, "isjunction", lambda _: False)(hooks):
        raise Unknown("기본 훅 폴더가 링크")
    if not hooks.exists():
        return []
    try:
        entries = sorted(os.listdir(hooks))
    except OSError as exc:
        raise Unknown("기본 훅 폴더 읽기 실패") from exc
    # Git for Windows는 `<이름>.exe`도 훅으로 실행한다.
    return [entry for entry in entries if entry in HOOK_NAMES or entry.removesuffix(".exe") in HOOK_NAMES]


def hooks_path_reasons(repo: Path, top: Path, plugin_hooks: Path) -> tuple[list[str], bool]:
    """(사유, 이 플러그인 경로가 유효한가). 플러그인 이외의 명시적 경로는 비어 있어도 충돌이다."""
    found = effective_hooks(repo)
    if found is None:
        return [], False
    scope, origin, raw = found
    value = expanded_hooks(repo) if raw else ""
    if value and same_path(top / value, plugin_hooks):
        return [], True
    shown = raw if raw else "(빈 값)"
    return [f"훅 경로 {shown} (출처 {scope} {origin})"], False


def previous_reasons(repo: Path, plugin_hooks: Path) -> list[str]:
    """구판이 보관한 이전 경로. 다른 경로를 보관했으면 그 훅이 가려져 있었다는 뜻이다."""
    saved = local_value(repo, PREVIOUS_HOOKS_KEY)
    if saved is None:
        return []
    try:
        previous = json.loads(saved)
    except ValueError:
        return [f"보관한 이전 경로 손상 ({PREVIOUS_HOOKS_KEY})"]
    if previous is None:
        return []
    if isinstance(previous, str) and previous and same_path(Path(previous), plugin_hooks):
        return []
    if isinstance(previous, str):
        return [f"보관한 이전 경로 {previous or '(빈 값)'} ({PREVIOUS_HOOKS_KEY})"]
    return [f"보관한 이전 경로 손상 ({PREVIOUS_HOOKS_KEY})"]


def project_reasons(repo: Path, top: Path, config: Path | None) -> list[str]:
    configured = local_value(repo, PROJECT_CONFIG_KEY, "--path")
    if configured is None or config is None:
        return []
    target = top / configured
    if same_path(target, config) or os.path.normcase(os.path.abspath(target)) == os.path.normcase(os.path.abspath(config)):
        return []
    return [f"다른 과제 설정 project.config {configured}"]


def conflicts(repo: Path, plugin_hooks: Path, config: Path | None) -> list[str]:
    """보류 사유 목록. 빈 목록이면 이 플러그인 훅을 걸어도 기존 검사를 잃지 않는다."""
    try:
        top = toplevel(repo)
        reasons, ours = hooks_path_reasons(repo, top, plugin_hooks)
        names = default_hook_names(repo)
        if names:
            # 다른 경로가 걸려 있으면 기본 훅은 이미 가려져 있다. 우리 경로를 걸어도 마찬가지로 가려진다.
            reasons.append(f"{'가려진 ' if ours or reasons else ''}기본 훅 {', '.join(names)} (.git/hooks)")
        reasons += previous_reasons(repo, plugin_hooks)
        reasons += project_reasons(repo, top, config)
    except Unknown as exc:
        return [f"확인 못 함 ({exc})"]
    return reasons


def hold_lines(name: str, reasons: list[str]) -> list[str]:
    """사람이 읽을 보류 안내. 내용·비밀값 없이 저장소, 출처, 경로, 훅 이름, 복구 순서만."""
    return [f"보류: {name} ({'; '.join(reasons)})", f"  {RECOVERY}"]
