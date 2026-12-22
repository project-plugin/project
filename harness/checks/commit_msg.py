"""commit-msg 검사: 첫 줄이 과제 설정 [git] commit_pattern을 따르는지.

선택 저장소(F-PL-24 project-start 3절 "커밋과 검증" 1·2)는 더 엄격하다:
작업 branch `<유형>/<양의 번호>-<계정>`에서 commit_pattern과 `[#<branch 번호>] ` 접두어를 모두 만족해야 한다.
HEAD 없음·detached는 일반 작업으로 승인하지 않는다. 실제로 진행 중인 merge·rebase·cherry-pick·revert만
종전 예외를 쓰고, 일반 메시지의 `Merge `·`Revert ` 문자열은 예외가 아니다(번호 검사를 피하는 길이 되므로).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import push_policy as policy
from _config import fail, git, load

ALWAYS_ALLOWED = ("Merge ", "Revert ")


def first_line(path: str) -> str:
    # Git 편집기가 붙인 안내문과 빈 줄을 건너뛰어 사용자가 쓴 첫 줄에만 형식 규칙을 적용한다.
    lines = [
        line
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    return lines[0] if lines else ""


def selected_rule(ctx: policy.Active, first: str) -> None:
    repo = ctx.top
    branch = policy.current_branch(repo)
    if policy.head_sha(repo) is None or branch is None:
        fail(f"선택 저장소 {ctx.name}: HEAD 없음 또는 detached에서는 일반 커밋을 받지 않습니다. "
             "작업 branch <유형>/<issue 번호>-<계정>에서 커밋하세요.")
    number = policy.branch_number(branch)
    if number is None:
        fail(f"선택 저장소 {ctx.name}: branch `{branch}`에 양의 issue 번호가 없습니다.")
    if not first.startswith(f"[#{number}] ") or not re.match(policy.supported_pattern(), first):
        fail(f"선택 저장소 {ctx.name}: 커밋 메시지 첫 줄 `{first}`은 `[#{number}] <유형>: <요약>`이어야 합니다 "
             f"(branch {branch}의 번호와 같아야 함).")


def main() -> None:
    cfg = load()
    first = first_line(sys.argv[1])
    repo = Path(git("rev-parse", "--show-toplevel") or ".")
    try:
        ctx = policy.active(repo, for_push=False)
    except policy.PolicyError as exc:
        fail(f"선택 저장소 확인 실패: {exc.reason}. 다음: {exc.action}")
    if ctx is not None and not policy.in_progress(repo):
        selected_rule(ctx, first)
        sys.exit(0)
    pattern = cfg.get("git", {}).get("commit_pattern")
    if not pattern:
        sys.exit(0)
    # 저장소 첫 커밋은 예외
    if not git("rev-parse", "--verify", "-q", "HEAD"):
        sys.exit(0)
    if first.startswith(ALWAYS_ALLOWED) or re.match(pattern, first):
        sys.exit(0)
    fail(f"커밋 메시지 첫 줄 `{first}`이 형식 `{pattern}`과 맞지 않습니다.")


if __name__ == "__main__":
    main()
