"""commit-msg 검사: 첫 줄이 과제 설정 [git] commit_pattern을 따르는지."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from _config import fail, git, load

ALWAYS_ALLOWED = ("Merge ", "Revert ")


def main() -> None:
    pattern = load().get("git", {}).get("commit_pattern")
    if not pattern:
        sys.exit(0)
    # 저장소 첫 커밋은 예외
    if not git("rev-parse", "--verify", "-q", "HEAD"):
        sys.exit(0)
    # Git 편집기가 붙인 안내문과 빈 줄을 건너뛰어 사용자가 쓴 첫 줄에만 형식 규칙을 적용한다.
    lines = [
        line
        for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    first = lines[0] if lines else ""
    if first.startswith(ALWAYS_ALLOWED) or re.match(pattern, first):
        sys.exit(0)
    fail(f"커밋 메시지 첫 줄 `{first}`이 형식 `{pattern}`과 맞지 않습니다.")


if __name__ == "__main__":
    main()
