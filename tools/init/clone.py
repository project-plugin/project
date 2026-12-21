"""선택 복제 `init.py --workspace <경로> --answers <답> --clone <이름> --clone-url <URL>` (F-PL-26 project-start 3·4절).

CP-31: 셋팅 도구가 하는 Git 쓰기 종류 중 하나다. 사용자가 진단 화면에서 고른 한 건만, 화면에서 확인한 주소와
답 파일의 주소가 같을 때만 복제한다. 자동 생성·자동 반복 복제·자동 훅 설치·원격 쓰기는 없다.

exit 0 = 이 저장소만 준비됨(새로 복제 또는 올바른 기존 복사본 재사용, fetch·pull 없음),
3 = 다른 경로·원격·비저장소가 이미 있음, 1 = 인증 실패·기본 branch 없음·도중 실패·리다이렉트,
2 = 인자·주소·경로 오류.

판단 기준(사람이 읽을 이유):
- 주소는 인증 정보·질의·조각·제어 문자·상위 이동이 없는 HTTPS만, 설정(없으면 답)의 호스트·그룹 경계 안만 받는다.
  로컬 URL 재작성(insteadOf)과 원격 리다이렉트는 다른 대상으로 옮겨 갈 수 있어 지원하지 않는다.
- 기존 대상은 비어 있어도 덮어쓰지 않는다. 같은 실행이 만든 임시 폴더에 받은 뒤 이름만 바꾼다.
- 실패하면 이 실행이 만든 임시 폴더만 지운다. 못 지우면 경로를 알린다. Git 오류 원문은 비밀값을 담을 수 있어
  그대로 내지 않고 종류만 알린다.
"""

from __future__ import annotations

import os
import secrets
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

import push_policy
from common import git
from hosts import split_remote

TEMP_MARK = ".clone-"


class CloneFailed(Exception):
    """exit 1. 이유는 사람이 읽을 종류만."""


class Exists(Exception):
    """exit 3."""


def clone_table(answers: dict, core) -> dict[str, str]:
    table = answers.get("clone", {})
    if not isinstance(table, dict) or not all(isinstance(value, str) for value in table.values()):
        raise core.StartError("답 형식 오류: [clone] (이름 = \"HTTPS 주소\")")
    bad = [name for name in table if not push_policy.folder_ok(name)]
    if bad:
        raise core.StartError("답 형식 오류: [clone] 이름은 작업 공간의 직계 하위 폴더 하나")
    return dict(table)


def boundary(settings: dict, answers: dict, core) -> tuple[str, str]:
    """(호스트, 그룹). 과제 설정이 있으면 그것, 없으면 답 파일의 [git]."""
    source = settings if settings else answers
    git_table = core.settings_table(source, "git")
    host, group = git_table.get("host"), git_table.get("group")
    if not isinstance(host, str) or not host or not isinstance(group, str) or not group or host.startswith("<"):
        raise core.StartError("복제 경계 없음: [git] host·group (과제 설정 또는 답 파일)")
    return host.lower(), group.strip("/")


def check_url(url: str, host: str, group: str, core) -> None:
    if not push_policy.plain_https(url):
        raise core.StartError("주소 거절: 인증 정보·질의·조각·제어 문자·상위 이동이 없는 HTTPS만 지원")
    remote_host, path = push_policy.remote_path(url)
    if remote_host != host or not path.startswith(f"{group}/") or "%" in url:
        raise core.StartError(f"주소 거절: 호스트·그룹 경계 밖 (허용 {host}/{group}/…)")


def rewritten(workspace: Path, url: str) -> bool:
    """로컬 URL 재작성 규칙이 이 주소에 걸리는가(전역·시스템 설정 포함)."""
    result = git(workspace, "config", "--get-regexp", r"^url\..*\.(insteadof|pushinsteadof)$")
    return any(url.startswith(line.split(" ", 1)[1]) for line in result.stdout.splitlines() if " " in line)


def target_path(workspace: Path, name: str, core) -> Path:
    clash = [entry for entry in os.listdir(workspace) if entry.casefold() == name.casefold() and entry != name]
    if clash:
        raise core.StartError(f"경로 거절: 대소문자만 다른 기존 폴더 {clash[0]}")
    target = workspace / name
    if push_policy.linked(target):
        raise core.StartError("경로 거절: 대상이 링크")
    return target


def reuse(target: Path, url: str, core) -> str:
    """기존 대상: 올바른 복사본이면 재사용(fetch·pull 없음), 아니면 Exists."""
    if not core.is_git_repo(target):
        raise Exists("이미 있는 대상이 독립 Git 저장소가 아님 (비어 있어도 덮어쓰지 않음)")
    if push_policy.origin_url(target) != url:
        raise Exists("이미 있는 저장소의 origin이 이 주소와 다름")
    base = push_policy.base_ref(target)
    if push_policy.head_sha(target) is None or base is None:
        raise Exists("이미 있는 저장소에 커밋 또는 기본 ref(origin/HEAD)가 없음")
    return base


def remove_tree(path: Path) -> bool:
    def writable(function, name, _):
        os.chmod(name, stat.S_IWRITE)  # Git pack 파일은 Windows에서 읽기 전용이다.
        function(name)

    try:
        shutil.rmtree(path, onerror=writable)  # Python 3.11 지원: onexc(3.12+) 대신 onerror
    except OSError:
        return False
    return not os.path.lexists(path)


def clone_into(workspace: Path, name: str, url: str) -> Path:
    temporary = workspace / f".{name}{TEMP_MARK}{secrets.token_hex(4)}"
    # 복제 중에는 어떤 훅도 돌리지 않는다(사용자 코드 실행 없음). 큰 저장소도 받게 시간 상한을 두지 않는다.
    with tempfile.TemporaryDirectory(prefix="project-clone-hooks-") as no_hooks:
        try:
            result = subprocess.run(
                ["git", "-c", f"core.hooksPath={no_hooks}", "-c", "http.followRedirects=false",
                 "-c", "protocol.allow=never", "-c", "protocol.https.allow=always",
                 "clone", "--quiet", "--origin", "origin", "--no-recurse-submodules", "--", url, str(temporary)],
                cwd=workspace, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}, stdin=subprocess.DEVNULL,
                capture_output=True, encoding="utf-8", errors="replace", check=False,
            )
        except OSError:
            raise CloneFailed("git 실행 실패", temporary) from None
    if result.returncode or "redirecting to" in result.stderr.lower():
        raise CloneFailed(failure_kind(result.returncode, result.stderr), temporary)
    return temporary


def failure_kind(code: int, stderr: str) -> str:
    lowered = stderr.lower()
    if "redirecting to" in lowered or "redirect" in lowered:
        return "원격 리다이렉트 (다른 대상으로 옮겨 가는 주소는 지원 안 함)"
    if any(word in lowered for word in ("authentication", "could not read username", "403", "401", "permission")):
        return "원격 인증 실패"
    return f"복제 도중 실패 (git exit {code})"


def finish(temporary: Path, target: Path, url: str, core) -> tuple[str, str]:
    if not core.is_git_repo(temporary) or push_policy.origin_url(temporary) != url:
        raise CloneFailed("복제 결과 확인 실패", temporary)
    base = push_policy.base_ref(temporary)
    sha = push_policy.head_sha(temporary)
    if base is None or sha is None:
        raise CloneFailed("원격 기본 branch 없음 (빈 원격이거나 HEAD 없음)", temporary)
    if os.path.lexists(target):
        raise CloneFailed("복제 중 대상 경로가 생김 (덮어쓰지 않음)", temporary)
    try:
        os.rename(temporary, target)
    except OSError:  # Windows 파일 잠금 등. 임시 폴더 정리·안내는 CloneFailed 처리가 한다.
        raise CloneFailed("임시 폴더를 대상 이름으로 바꾸지 못함 (파일 잠금 등)", temporary) from None
    return base, sha


def run(args, core) -> int:
    """init.py가 넘긴 인자와 init 모듈(core)로 한 건을 복제한다."""
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        raise core.StartError("workspace 폴더 없음")
    answers = core.load_toml(args.answers, "답 파일")
    from diagnose import locate, registered  # 진단과 같은 수집기(같은 설정 판정·같은 등록 목록)

    clones = clone_table(answers, core)
    docs, _, settings = locate(workspace, answers, core)
    name, url = args.clone, args.clone_url
    if not push_policy.folder_ok(name) or name not in registered(docs, settings, answers, clones, core):
        raise core.StartError("복제 대상 거절: 등록한 이름(docs·workspace.repos)의 직계 하위 폴더 하나만")
    if clones.get(name) is None or clones[name] != url:
        raise core.StartError("복제 주소 불일치: --clone-url이 답 파일 [clone]의 주소와 다름")
    host, group = boundary(settings, answers, core)
    check_url(url, host, group, core)
    if rewritten(workspace, url):
        raise core.StartError("주소 거절: 로컬 URL 재작성(insteadOf) 규칙이 걸림")
    target = target_path(workspace, name, core)
    return clone_one(workspace, target, name, url, core)


def clone_one(workspace: Path, target: Path, name: str, url: str, core) -> int:
    try:
        if os.path.lexists(target):
            base, sha, verb = reuse(target, url, core), push_policy.head_sha(target), "재사용"
        else:
            base, sha = finish(clone_into(workspace, name, url), target, url, core)
            verb = "복제"
    except Exists as exc:
        print(f"준비 필요 {name}: {exc} → 대상 원격과 폴더를 확인 (이 도구는 고치지 않음)")
        return 3
    except CloneFailed as exc:
        print(f"실패 복제 {name}: {exc.args[0]} (대상 폴더와 원격은 바뀌지 않음)")
        temporary = exc.args[1]
        if os.path.lexists(temporary) and not remove_tree(temporary):
            print(f"남은 임시 경로: {temporary.as_posix()} (이 실행이 만든 폴더, 확인 뒤 사람이 정리)")
        return 1
    remote = split_remote(url)
    print(f"{verb} {name}: {target.as_posix()}")
    print(f"  origin {url} (호스트 {remote[0] if remote else '?'}, 경로 {remote[1] if remote else '?'})")
    print(f"  기본 branch {base.removeprefix('refs/remotes/')}, 첫 커밋 {sha}")
    print("다음: --diagnose로 다시 진단 (이 저장소만 준비됨. 과제 초기화·issue 확인은 따로)")
    return 0
