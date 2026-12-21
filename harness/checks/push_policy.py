"""선택 저장소의 커밋·푸시 검증 정책 (F-PL-24 project-start 2·3·4절). 표준 라이브러리만 쓴다.

CP-33: 어느 저장소에 푸시 전 검증을 거는지(선택 목록), 지원하는 브랜치·계획 형식, 재검증 조건의 원본은
이 파일 하나다. install.py, verify_push.py, pre-push, commit-msg, init(--check·--diagnose)가 같은 함수를 쓴다.

판단 기준(사람이 읽을 이유):
- 선택하지 않은 과제는 종전 규칙 그대로다. 설치 표시가 없는 1.x 설치본도 미선택으로 본다.
- 선택하고 설치한 저장소("활성")는 무엇이든 확인이 안 되면 막는다. 설정 파일이 사라지거나, 과제가 바뀌거나,
  목록에서 빠져도 검사가 조용히 꺼지지 않게 하려는 것이다. 해제는 명시적인 재설치나 --remove로만 한다.
- 검증 기록은 작업 트리 전용 Git 관리 폴더에만 둔다. 저장소에 커밋하지 않고, 명령 출력·인증 정보는 넣지 않는다.
- 로컬 훅은 실수를 막는 장치다. 서버 강제나 악의적 변조 방지가 아니다.
"""

from __future__ import annotations

import ctypes
import functools
import hashlib
import json
import os
import re
import stat
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from hook_guard import Unknown, git, local_value, same_path, text

PLUGIN = Path(__file__).resolve().parents[2]
sys.path.append(str(PLUGIN / "tools/init"))
from hosts import adapter_for  # noqa: E402  CP-30: 호스트별 이슈 주소 형식은 어댑터 표에만 있다.
from work_types import TYPES  # noqa: E402  작업 유형 목록의 원본(F-PL-26 3.9)

MARKER_KEY = "project.verifiedPush"
STATE = "project-verify"
NUMBERED = re.compile(rf"(?:{'|'.join(TYPES)})/([1-9][0-9]*)-[^/]+")
IN_PROGRESS = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")
EVIDENCE = ("repo", "origin", "issue", "branch", "sha", "plan", "plan_sha256", "command", "policy", "worktree")
REDIAGNOSE = "init.py --diagnose로 다시 진단하고 install.py로 다시 설치"


class PolicyError(ValueError):
    """정책 거부. 이유와 다음 행동을 함께 낸다(F-PL-24 project-start 2절 결과 표시)."""

    def __init__(self, reason: str, action: str = REDIAGNOSE):
        super().__init__(reason)
        self.reason, self.action = reason, action


def out(repo: Path, *args: str) -> str | None:
    try:
        result = git(repo, *args)
    except Unknown:
        return None
    return None if result.returncode else text(result.stdout).rstrip("\n")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


# ---------------------------------------------------------------- 설정


def load_config(path: Path) -> dict:
    try:
        with path.open("rb") as source:
            return tomllib.load(source)
    except (OSError, ValueError):
        raise PolicyError(f"과제 설정을 읽을 수 없음 ({path.name})") from None


def table(cfg: dict, name: str) -> dict:
    value = cfg.get(name, {})
    return value if isinstance(value, dict) else {}


@functools.cache
def supported_pattern() -> str | None:
    """선택 모드가 지원하는 commit_pattern: 견본(templates/project.toml)의 번호형 값 하나. 원본은 견본뿐이다."""
    try:
        value = table(load_config(PLUGIN / "templates/project.toml"), "git").get("commit_pattern")
    except PolicyError:
        return None
    return value if isinstance(value, str) else None


def pattern_ok(cfg: dict) -> bool:
    pattern = supported_pattern()
    return pattern is not None and table(cfg, "git").get("commit_pattern") == pattern


def selection(cfg: dict) -> list[str]:
    """`[git] verified_push_repos`. 키가 없거나 빈 배열이면 신규 검사는 꺼져 있다. 잘못되면 설정 오류."""
    value = table(cfg, "git").get("verified_push_repos")
    if value is None:
        return []
    action = "project.toml의 [git] verified_push_repos를 workspace.repos 폴더 이름의 고유 목록으로 고친 뒤 다시 진단"
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise PolicyError("설정 오류: [git] verified_push_repos 타입 (문자열 배열이어야 함)", action)
    if len(set(value)) != len(value):
        raise PolicyError("설정 오류: [git] verified_push_repos 중복 이름", action)
    repos = table(cfg, "workspace").get("repos", [])
    unknown = [name for name in value if not isinstance(repos, list) or name not in repos]
    if unknown:
        raise PolicyError(f"설정 오류: [git] verified_push_repos 미등록 이름 {', '.join(unknown)}", action)
    return value


def folder_ok(value: object) -> bool:
    """workspace 직계 하위 폴더 이름 하나(상위 이동·구분자·제어 문자 없음)."""
    return (isinstance(value, str) and value not in ("", ".", "..") and value.isprintable()
            and not {"/", "\\", ":"} & set(value) and Path(value).name == value)


def command_of(cfg: dict, name: str) -> str | None:
    """`[verify].<저장소>`의 단일 실행 명령. 비었거나 여러 줄이면 없음으로 본다."""
    value = table(cfg, "verify").get(name)
    if not isinstance(value, str) or not value.strip() or "\n" in value or "\r" in value:
        return None
    return value


def protected_names(cfg: dict) -> list[str]:
    value = table(cfg, "git").get("protected_branches", [])
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


# ---------------------------------------------------------------- 원격과 기준


def plain_https(url: str | None) -> bool:
    """자격 증명·질의·조각이 없는 HTTPS 주소인가. 선택 모드의 origin은 이것만 지원한다."""
    if not url or not url.isprintable() or any(char.isspace() for char in url):
        return False
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        return False
    segments = parts.path.strip("/").split("/")
    return (parts.scheme == "https" and bool(host) and "@" not in parts.netloc and not parts.query
            and not parts.fragment and "?" not in url and "#" not in url
            and bool(parts.path.strip("/")) and not {".", ".."} & set(segments))


def remote_path(url: str) -> tuple[str, str]:
    parts = urlsplit(url)
    return (parts.hostname or "").lower(), parts.path.strip("/").removesuffix(".git")


def base_ref(repo: Path) -> str | None:
    """로컬 refs/remotes/origin/HEAD가 가리키는 실제 원격 추적 branch. 진단은 이것을 만들지 않는다."""
    ref = out(repo, "symbolic-ref", "-q", "refs/remotes/origin/HEAD")
    if not ref or not ref.startswith("refs/remotes/origin/") or ref.endswith("/HEAD"):
        return None
    return ref if out(repo, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}") else None


def default_mismatch(base: str | None, remote: str) -> str | None:
    """로컬 origin/HEAD와 호스트 기본 branch 대조(설치 전·--check 공통). 다르면 사유."""
    if base == f"refs/remotes/origin/{remote}":
        return None
    local = base.removeprefix("refs/remotes/") if base else "없음"
    return (f"기본 ref 불일치 (로컬 {local}, 원격 {remote}) — "
            "git fetch origin; git remote set-head origin --auto 뒤 다시")


def origin_url(repo: Path) -> str | None:
    # 설정에 적힌 그대로의 주소(insteadOf 재작성 전). 다른 대상으로 바꾸는 재작성은 init이 따로 막는다.
    return out(repo, "config", "--get", "remote.origin.url")


def readiness(repo: Path, name: str, cfg: dict) -> list[str]:
    """선택 저장소 설치 전 로컬 준비 조건. 사유에는 주소 원문을 넣지 않는다(인증 정보가 있을 수 있음)."""
    reasons = []
    if not pattern_ok(cfg):
        reasons.append("commit_pattern이 견본 값과 다름 (선택 모드는 견본의 번호형 패턴만 지원)")
    if command_of(cfg, name) is None:
        reasons.append(f"검증 명령 없음 ([verify].{name} 단일 명령)")
    url = origin_url(repo)
    if not url:
        reasons.append("origin 없음")
    elif not plain_https(url):
        reasons.append("origin이 자격 증명 없는 HTTPS 아님 (SSH·다른 프로토콜은 선택 모드 미지원)")
    elif remote_path(url)[0] != str(table(cfg, "git").get("host", "")).lower():
        reasons.append("origin 호스트가 [git] host와 다름")
    pushes = out(repo, "config", "--get-all", "remote.origin.pushurl")
    if pushes is not None and pushes != url:
        reasons.append("origin push 주소가 fetch 주소와 다름")
    if base_ref(repo) is None:
        reasons.append("기본 ref 없음 (git fetch origin; git remote set-head origin --auto)")
    return reasons


# ---------------------------------------------------------------- 설치 표시와 활성 상태


def marker_value(name: str, config: Path, origin: str, base: str) -> str:
    return canonical({"repo": name, "config": config.as_posix(), "origin": origin, "base": base})


def read_marker(repo: Path) -> dict | None:
    """None = 미선택(표시 없음·`off`). 활성 표시는 설치 때 기록한 저장소·설정·origin·기준이다."""
    raw = local_value(repo, MARKER_KEY)
    if raw is None or raw == "off":
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        data = None
    if not isinstance(data, dict) or not all(isinstance(data.get(key), str) for key in ("repo", "config", "origin", "base")):
        raise PolicyError(f"선택 표시 손상 ({MARKER_KEY})", "install.py로 다시 설치하거나 --remove로 해제")
    return data


@dataclass
class Active:
    top: Path
    name: str
    cfg: dict
    config: Path
    origin: str
    base: str

    @property
    def workspace(self) -> Path:
        return self.config.parent.parent

    @property
    def command(self) -> str | None:
        return command_of(self.cfg, self.name)

    def issue_url(self, number: int) -> str:
        host, path = remote_path(self.origin)
        return adapter_for(host).issue_url(path, number)

    def policy(self) -> str:
        data = {"repo": self.name, "origin": self.origin, "base": self.base, "pattern": supported_pattern(),
                "protected": sorted(protected_names(self.cfg)), "config": self.config.as_posix()}
        return digest(canonical(data).encode())


def configured_path(repo: Path) -> Path | None:
    value = local_value(repo, "project.config", "--path")
    top = out(repo, "rev-parse", "--show-toplevel")
    return Path(top or repo) / value if value else None


def active(repo: Path, for_push: bool = True) -> Active | None:
    """활성 저장소의 확인된 상태. 미선택이면 None, 활성인데 확인이 안 되면 PolicyError."""
    try:
        marker = read_marker(repo)
        if marker is None:
            return None
        config = configured_path(repo)
    except Unknown:
        raise PolicyError("Git 설정을 읽을 수 없음") from None
    if config is None or not same_path(config, Path(marker["config"])):
        raise PolicyError("과제 설정이 설치 때와 다름 (project.config 없음 또는 다른 과제)")
    cfg = load_config(config)
    if marker["repo"] not in selection(cfg):
        raise PolicyError("선택 해제됨 (설치 표시는 켜져 있음)", "install.py로 다시 설치하거나 --remove로 명시적으로 해제")
    if not pattern_ok(cfg):
        raise PolicyError("commit_pattern이 견본 값과 다름 (선택 모드 미지원)")
    ctx = Active(Path(out(repo, "rev-parse", "--show-toplevel") or repo), marker["repo"], cfg, Path(marker["config"]),
                 marker["origin"], marker["base"])
    if for_push:
        check_place(ctx)
        check_origin(ctx, marker)
        if base_ref(ctx.top) != ctx.base:
            raise PolicyError("기준 불일치 (refs/remotes/origin/HEAD가 설치 때와 다르거나 없음)",
                              "원격을 확인하고 git fetch origin; git remote set-head origin --auto 뒤 다시 진단·설치")
    return ctx


def check_place(ctx: Active) -> None:
    registered = ctx.workspace / ctx.name
    if not same_path(registered, ctx.top):
        raise PolicyError("등록 경로 밖 작업 트리", f"등록된 작업 트리 {registered.as_posix()}에서 이 branch를 검증·푸시")


def check_origin(ctx: Active, marker: dict) -> None:
    url = origin_url(ctx.top)
    if url != marker["origin"] or not plain_https(url):
        raise PolicyError("origin이 설치 때와 다름 (자격 증명 없는 같은 HTTPS 주소만 지원)")
    pushes = out(ctx.top, "config", "--get-all", "remote.origin.pushurl")
    if pushes is not None and pushes != url:
        raise PolicyError("origin push 주소가 설치 때 주소와 다름")


def registered_name(cfg: dict, config: Path, repo: Path) -> str | None:
    workspace = config.parent.parent
    common = out(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    places = [Path(out(repo, "rev-parse", "--show-toplevel") or repo)]
    if common:
        places.append(Path(common).parent)
    repos = table(cfg, "workspace").get("repos", [])
    for name in repos if isinstance(repos, list) else []:
        if isinstance(name, str) and any(same_path(workspace / name, place) for place in places):
            return name
    return None


def inactive_guard(repo: Path, config: Path | None) -> None:
    """미선택 설치본. 설정을 못 읽으면 새 검사만 건너뛴다. 읽었는데 새로 선택됐거나 목록이 틀리면 거부한다."""
    if config is None:
        return
    try:
        cfg = load_config(config)
    except PolicyError:
        return
    names = selection(cfg)
    name = registered_name(cfg, config, repo)
    if name is not None and name in names:
        raise PolicyError("새로 선택된 저장소: 재설치 전까지 검사 보류 중",
                          "install.py로 다시 설치한 뒤 verify_push.py로 검증")


# ---------------------------------------------------------------- 브랜치와 작업 상태


def current_branch(repo: Path) -> str | None:
    return out(repo, "symbolic-ref", "-q", "--short", "HEAD")


def head_sha(repo: Path) -> str | None:
    return out(repo, "rev-parse", "--verify", "-q", "HEAD^{commit}")


def branch_number(branch: str | None) -> int | None:
    match = NUMBERED.fullmatch(branch or "")
    return int(match[1]) if match else None


def in_progress(repo: Path) -> bool:
    """실제로 진행 중인 merge·rebase·cherry-pick·revert인가(메시지 문자열이 아니라 Git 상태로 본다)."""
    git_dir = out(repo, "rev-parse", "--absolute-git-dir")
    return bool(git_dir) and any((Path(git_dir) / name).exists() for name in IN_PROGRESS)


def work_branch(ctx: Active) -> tuple[str, int]:
    branch = current_branch(ctx.top)
    if branch is None or head_sha(ctx.top) is None:
        raise PolicyError("HEAD 없음 또는 detached (일반 작업으로 승인하지 않음)", "작업 branch <유형>/<issue 번호>-<계정>에서 다시")
    number = branch_number(branch)
    if number is None:
        raise PolicyError(f"branch {branch}에 양의 issue 번호 없음", "작업 branch <유형>/<issue 번호>-<계정>에서 다시")
    if branch in {*protected_names(ctx.cfg), ctx.base.removeprefix("refs/remotes/origin/")}:
        raise PolicyError(f"기본·보호 branch {branch}", "작업 branch에서 다시")
    return branch, number


def clean(repo: Path) -> bool:
    status = out(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    return status == ""


# ---------------------------------------------------------------- 계획


def placeholder(value: str) -> bool:
    """빈 값, TODO·TBD, `<…>` 자리표시자, URL이나 링크 하나뿐인 값."""
    value = value.strip()
    return (not value or value.casefold() in ("todo", "tbd") or (value.startswith("<") and value.endswith(">"))
            or re.fullmatch(r"[a-zA-Z][a-zA-Z0-9+.-]*://\S+", value) is not None
            or re.fullmatch(r"!?\[[^\]]*\]\([^)]*\)", value) is not None)


def linked(path: Path) -> bool:
    return path.is_symlink() or getattr(os.path, "isjunction", lambda _: False)(path)


def plan_location(ctx: Active, path: Path) -> tuple[str, Path]:
    """(workspace 기준 상대 경로, 절대 경로). 현재 과제 등록 저장소 안의 일반 파일만, 링크 경유는 거부."""
    workspace = Path(os.path.abspath(ctx.workspace))
    absolute = Path(os.path.abspath(path))
    try:
        relative = absolute.relative_to(workspace)
    except ValueError:
        raise PolicyError("계획이 과제 작업 공간 밖", "등록 저장소 안의 계획 파일을 지정") from None
    repos = table(ctx.cfg, "workspace").get("repos", [])
    if len(relative.parts) < 2 or relative.parts[0] not in repos or ".git" in {p.lower() for p in relative.parts}:
        raise PolicyError("계획이 등록 저장소 밖", "등록 저장소 안의 계획 파일을 지정")
    if any(linked(workspace.joinpath(*relative.parts[:index])) for index in range(1, len(relative.parts) + 1)):
        raise PolicyError("계획 경로가 링크를 거침", "링크가 아닌 실제 계획 파일을 지정")
    try:
        mode = os.lstat(absolute).st_mode
    except OSError:
        raise PolicyError("계획 파일 없음", "계획 파일 경로를 확인") from None
    if not stat.S_ISREG(mode):
        raise PolicyError("계획이 일반 파일 아님", "일반 파일을 지정")
    return relative.as_posix(), absolute


def plan_bytes(ctx: Active, path: Path) -> tuple[str, bytes]:
    relative, absolute = plan_location(ctx, path)
    from pre_commit import data_rules, protected_rule  # 보호 데이터 규칙의 원본(pre-commit과 같은 함수)

    globs, allow = data_rules(ctx.cfg)
    if protected_rule(["/".join(relative.split("/")[1:])], globs or [], allow or []):
        raise PolicyError("계획이 보호 데이터 파일", "보호 규칙에 맞지 않는 Markdown 계획을 지정")
    return relative, absolute.read_bytes()


def plan_block(data: bytes, expected: str) -> None:
    """이 저장소·번호의 작업 블록이 정확히 하나, 바로 뒤 두 줄이 `목표: …`, `검증: …`인지."""
    try:
        lines = data.decode("utf-8").removeprefix("\ufeff").splitlines()
    except UnicodeError:
        raise PolicyError("계획이 UTF-8 아님", "UTF-8로 저장") from None
    hits = [index for index, line in enumerate(lines) if line.strip() == expected]
    if not hits:
        raise PolicyError(f"계획에 이 작업 블록 없음 ({expected})", "계획에 이 issue 주소 줄과 목표·검증 두 줄을 둠")
    if len(hits) > 1:
        raise PolicyError(f"계획에 같은 작업 블록 중복 ({expected})", "작업 블록을 하나만 둠")
    index = hits[0]
    for offset, label in ((1, "목표"), (2, "검증")):
        line = lines[index + offset].strip() if index + offset < len(lines) else ""
        if not line.startswith(f"{label}:") or placeholder(line[len(label) + 1:]):
            raise PolicyError(f"계획 {label} 줄이 없거나 비었거나 자리표시자", f"issue 주소 바로 다음에 `{label}: …`를 실제 내용으로 씀")


@dataclass
class Plan:
    relative: str
    sha256: str
    url: str


def read_plan(ctx: Active, path: Path, number: int) -> Plan:
    relative, data = plan_bytes(ctx, path)
    url = ctx.issue_url(number)
    plan_block(data, url)
    return Plan(relative, digest(data), url)


# ---------------------------------------------------------------- 기록(작업 트리 전용 Git 관리 영역)


def state_dir(repo: Path) -> Path:
    git_dir = out(repo, "rev-parse", "--absolute-git-dir")
    if not git_dir:
        raise PolicyError("Git 관리 폴더를 찾을 수 없음")
    return Path(git_dir) / STATE


def command_id(command: str) -> str:
    return digest(command.encode("utf-8"))


def worktree_id(repo: Path) -> str:
    return os.path.normcase(os.path.realpath(repo))


def approval_key(ctx: Active, command: str) -> str:
    """승인 범위: 이 작업 트리, 원격, 저장소, 정책, 명령."""
    return digest(canonical([worktree_id(ctx.top), ctx.origin, ctx.name, ctx.policy(), command_id(command)]).encode())


def read_json(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def approved(ctx: Active) -> bool:
    command = ctx.command
    record = read_json(state_dir(ctx.top) / "approval.json")
    return command is not None and record is not None and record.get("key") == approval_key(ctx, command)


def evidence(ctx: Active, branch: str, sha: str, plan: Plan, command: str) -> dict:
    return {"repo": ctx.name, "origin": ctx.origin, "issue": plan.url, "branch": branch, "sha": sha,
            "plan": plan.relative, "plan_sha256": plan.sha256, "command": command_id(command),
            "policy": ctx.policy(), "worktree": worktree_id(ctx.top)}


def evidence_problem(record: dict | None, expected: dict) -> str | None:
    """같은 범위의 마지막 성공이 지금 대상과 같은가. 다르면 사람이 읽을 이유."""
    if record is None:
        return "검증 기록 없음 (미검증 또는 실패·중단 뒤)"
    if record.get("exit") != 0 or not all(key in record for key in EVIDENCE):
        return "검증 기록이 불완전함"
    labels = {"sha": "대상 SHA", "plan_sha256": "계획 내용", "plan": "계획 위치", "command": "검증 명령",
              "policy": "검증 정책", "worktree": "작업 트리", "branch": "branch", "issue": "issue", "origin": "origin"}
    for key in EVIDENCE:
        if record.get(key) != expected[key]:
            return f"검증 기록과 다름: {labels.get(key, key)}"
    return None


def pid_alive(pid: int) -> bool:
    """프로세스가 살아 있는가. Windows에서 os.kill은 프로세스를 끝내므로 쓰지 않는다."""
    if os.name == "nt":
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return ctypes.get_last_error() == 5  # 접근 거부면 살아 있다고 본다(안전한 쪽)
        code = ctypes.c_ulong()
        ok = kernel.GetExitCodeProcess(handle, ctypes.byref(code))
        kernel.CloseHandle(handle)
        return not ok or code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def lock_state(repo: Path) -> str | None:
    """None, `running`(기록된 프로세스가 살아 있음), `stale`(그 프로세스가 끝남), `unknown`(비었거나 깨짐)."""
    path = state_dir(repo) / "lock"
    record = read_json(path)
    if record is None and not path.exists():
        return None
    pid = record.get("pid") if record else None
    if not isinstance(pid, int) or pid <= 0:
        return "unknown"  # 기록 전 중단 등. 자동으로 지우지 않고 사람이 확인한다.
    return "running" if pid_alive(pid) else "stale"


def lock_action(repo: Path) -> str:
    """실행 표시가 남아 거부될 때의 복구 안내(PID 재사용·내용 손상은 자동 판정하지 않음)."""
    return (f"먼저 시작한 검증이 끝난 뒤 다시 실행. 실행 중인 검증이 없는데 계속 거부되면 "
            f"{(state_dir(repo) / 'lock').as_posix()}를 확인해 지운 뒤 다시 검증 (자동 삭제 안 함)")
