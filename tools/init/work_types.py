"""Work types: the one source for init type labels and the branch name check (F-PL-26 3.9).

As a script this is the branch name check that harness/hooks/pre-commit runs after pre_commit.py,
so a protected branch has already been refused when this runs.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

# Type label name -> color. The same names are the branch work types.
TYPES = {
    "feature": "#1f75cb",
    "bugfix": "#d73a4a",
    "hotfix": "#b60205",
    "docs": "#0075ca",
    "chore": "#6e7781",
}
BRANCH = re.compile(rf"({'|'.join(TYPES)})/[0-9]+-[^/]+")
IN_PROGRESS = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", check=False)


def branch_to_check() -> str | None:
    """The current branch name, or None when the check does not apply."""
    if git("rev-parse", "--verify", "-q", "HEAD").returncode:
        return None  # first commit
    branch = git("symbolic-ref", "--short", "-q", "HEAD")
    if branch.returncode:
        return None  # detached HEAD
    git_dir = Path(git("rev-parse", "--git-dir").stdout.strip())
    # 병합이나 리베이스를 마무리하는 도중에는 새 작업 브랜치의 이름 규칙을 적용하지 않는다.
    if any((git_dir / name).exists() for name in IN_PROGRESS):
        return None
    return branch.stdout.strip()


def main() -> int:
    name = branch_to_check()
    if name is None or BRANCH.fullmatch(name):
        return 0
    sys.stderr.buffer.write(f"branch 이름이 규칙과 다름: {name} (형식 <유형>/<issue 번호>-<계정>)\n".encode())
    return 1


if __name__ == "__main__":
    sys.exit(main())
