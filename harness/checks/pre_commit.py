"""pre-commit 검사: 보호 데이터, 큰 파일, 보호 branch, 커밋 신원.

무엇이 보호 데이터인지 정하는 규칙(과제 설정 `[data]` 읽기, 경로 맞추기)은 이 파일에 하나만 둔다.
`bundle.py --asset`(F-PL-03 10.3)도 이 규칙을 쓴다.
"""

from __future__ import annotations

import fnmatch
import sys
from pathlib import Path, PurePosixPath

from _config import fail, git, load, max_file_bytes


def staged_files() -> list[str]:
    # 부분 스테이징을 지원하려면 커밋에 들어갈 경로만 검사해야 한다. 삭제된 파일에는 검사할 내용이 없다.
    out = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    return [p for p in out.split("\0") if p]


# ---------------------------------------------------------------- 보호 데이터 규칙 (pre-commit, bundle.py 공통)

def matches(path: str, pattern: str) -> bool:
    """`path`(기준 경로)나 그 파일 이름이 규칙에 맞는가. 대소문자 무시."""
    p = PurePosixPath(path)
    return (
        fnmatch.fnmatch(path.lower(), pattern.lower())
        or fnmatch.fnmatch(p.name.lower(), pattern.lower())
    )


def _globs(value: object) -> list[str] | None:
    return value if isinstance(value, list) and all(isinstance(g, str) for g in value) else None


def data_rules(cfg: dict) -> tuple[list[str] | None, list[str] | None]:
    """과제 설정의 (`[data] protected_globs`, `allow_globs`). 문자열 목록이 아니면 None.

    protected_globs는 키가 없어도 None, allow_globs는 키가 없으면 빈 목록(허용 없음).
    """
    data = cfg.get("data")
    data = data if isinstance(data, dict) else {}
    return _globs(data.get("protected_globs")), _globs(data.get("allow_globs", []))


def allowed(paths: list[str], allow: list[str]) -> bool:
    return any(matches(p, a) for p in paths for a in allow)


def protected_rule(paths: list[str], globs: list[str], allow: list[str]) -> str | None:
    """기준 경로 후보 `paths` 중 하나라도 보호 규칙에 맞으면 그 규칙. allow_globs에 맞으면 보호 아님(None).

    후보가 여럿(`base_paths`)이면 allow를 넘기지 않는다 — 허용은 여는 방향이라 뒤쪽 부분 경로에 맞으면 보호 경로가 빠진다.
    """
    if allowed(paths, allow):
        return None
    return next((g for g in globs for p in paths if matches(p, g)), None)


def base_paths(path: Path) -> list[str]:
    """저장소 밖 파일의 기준 경로 후보. 어느 폴더가 기준(저장소 루트)인지 모르므로 뒤쪽 부분 경로를 모두 본다.

    `/a/b/c.png` → `/a/b/c.png`, `a/b/c.png`, `b/c.png`, `c.png`. 커밋 검사(저장소 기준 경로 하나)보다 넓게 막는다.
    """
    parts = path.as_posix().split("/")
    return ["/".join(parts[i:]) for i in range(len(parts)) if "/".join(parts[i:])]


# ---------------------------------------------------------------- pre-commit


def check_files(cfg: dict, problems: list[str]) -> None:
    """stage된 파일의 보호 데이터·큰 파일."""
    data = cfg.get("data", {})
    globs, allow = data_rules(cfg)
    for key, value in (("protected_globs", globs), ("allow_globs", allow)):
        if value is None and key in data:
            problems.append(f"과제 설정 `[data] {key}`가 문자열 목록이 아닙니다.")
    globs, allow = globs or [], allow or []
    max_bytes = max_file_bytes(data)
    for path in staged_files():
        if allowed([path], allow):
            continue
        hit = protected_rule([path], globs, allow)
        if hit:
            problems.append(f"보호 데이터 `{path}` (규칙 `{hit}`)")
            continue
        if max_bytes:
            # ':경로'는 Git 인덱스의 파일이다. git add 이후에 더 편집한 내용은 크기에 포함하지 않는다.
            size = int(git("cat-file", "-s", f":{path}") or 0)
            if size > max_bytes:
                problems.append(f"큰 파일 `{path}` ({size / 1024 / 1024:.1f}MB > {data['max_file_mb']}MB)")


def main() -> None:
    cfg = load()
    git_cfg = cfg.get("git", {})
    problems: list[str] = []
    has_head = bool(git("rev-parse", "--verify", "-q", "HEAD"))

    # 보호 branch (저장소 첫 커밋은 예외)
    branch = git("symbolic-ref", "--short", "-q", "HEAD")
    if has_head and branch in git_cfg.get("protected_branches", []):
        problems.append(f"보호 branch `{branch}`에 직접 커밋할 수 없습니다. 작업 branch를 만드세요.")

    # 커밋 신원
    identity = git_cfg.get("identity")
    if identity:
        actual = f"{git('config', 'user.name')} <{git('config', 'user.email')}>"
        if actual != identity:
            problems.append(f"커밋 신원이 `{actual}`입니다. 과제 설정은 `{identity}`입니다.")

    # 보호 데이터·큰 파일
    check_files(cfg, problems)

    if problems:
        fail("커밋을 막았습니다.\n  - " + "\n  - ".join(problems))
    sys.exit(0)


if __name__ == "__main__":
    main()
