"""pre-commit 검사: 보호 데이터, 큰 파일, 보호 branch, 커밋 신원."""

from __future__ import annotations

import fnmatch
import sys
from pathlib import PurePosixPath

from _config import fail, git, load


def staged_files() -> list[str]:
    out = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    return [p for p in out.split("\0") if p]


def matches(path: str, pattern: str) -> bool:
    p = PurePosixPath(path)
    return (
        fnmatch.fnmatch(path.lower(), pattern.lower())
        or fnmatch.fnmatch(p.name.lower(), pattern.lower())
    )


def main() -> None:
    cfg = load()
    data = cfg.get("data", {})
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
    globs = data.get("protected_globs", [])
    allow = data.get("allow_globs", [])
    max_bytes = int(float(data.get("max_file_mb", 0)) * 1024 * 1024)
    for path in staged_files():
        if any(matches(path, a) for a in allow):
            continue
        hit = next((g for g in globs if matches(path, g)), None)
        if hit:
            problems.append(f"보호 데이터 `{path}` (규칙 `{hit}`)")
            continue
        if max_bytes:
            size = int(git("cat-file", "-s", f":{path}") or 0)
            if size > max_bytes:
                problems.append(f"큰 파일 `{path}` ({size / 1024 / 1024:.1f}MB > {data['max_file_mb']}MB)")

    if problems:
        fail("커밋을 막았습니다.\n  - " + "\n  - ".join(problems))
    sys.exit(0)


if __name__ == "__main__":
    main()
