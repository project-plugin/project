"""구현 저장소 MR 본문의 "영역 산출물" 줄 검사 (Git 절차 5절). 표준 라이브러리만 쓴다.

MR 본문은 커밋이 아니라 git hook이 볼 수 없다. 그래서 두 곳에서 돌린다.

- GitLab CI: MR 파이프라인에서 `CI_MERGE_REQUEST_DESCRIPTION`을 검사한다(`ci/mr-body.yml`). 툴과 무관하게 막는다.
- 손으로: 마스터나 사람이 MR을 올리기 전에 본문 파일을 검사한다.

    python <project>/harness/checks/mr_body.py --file mr.md

통과하는 줄 (앞의 `- `·`* `·`**` 는 있어도 된다):

    영역 산출물: 갱신 필요 — doc#21
    영역 산출물: 필요 없음 — <이유>

- "갱신 필요"는 산출물을 고칠 문서 issue 링크(`<저장소>#<번호>`, `#<번호>`, issue URL)가 있어야 한다.
- "필요 없음"은 이유가 있어야 한다.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

LINE = re.compile(r"^[\s>*_\-]*영역 산출물[*_\s]*[:：][*_\s]*(갱신 필요|필요 없음)(.*)$", re.MULTILINE)
ISSUE_REF = re.compile(r"(?:[\w.\-/]*#\d+)|(?:/-/issues/\d+)")
SEPARATORS = " \t-—–:,()·*_"


def check(body: str) -> str | None:
    """문제가 없으면 None, 있으면 사유 한 줄."""
    matches = LINE.findall(body or "")
    if not matches:
        return "MR 본문에 '영역 산출물: 갱신 필요 — <문서 issue>' 또는 '영역 산출물: 필요 없음 — <이유>' 줄이 없습니다"
    if len(matches) > 1:
        return "'영역 산출물' 줄이 둘 이상입니다. 하나만 둡니다"
    kind, rest = matches[0]
    rest = rest.strip(SEPARATORS)
    if kind == "갱신 필요" and not ISSUE_REF.search(rest):
        return "'영역 산출물: 갱신 필요' 뒤에 산출물을 고칠 문서 issue 링크(예: doc#21)가 없습니다"
    if kind == "필요 없음" and not rest:
        return "'영역 산출물: 필요 없음' 뒤에 이유가 없습니다"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--file", help="MR 본문 파일. 없으면 환경 변수 CI_MERGE_REQUEST_DESCRIPTION")
    args = parser.parse_args(argv)
    if args.file:
        body = Path(args.file).read_text(encoding="utf-8")
    elif "CI_MERGE_REQUEST_DESCRIPTION" in os.environ:
        body = os.environ["CI_MERGE_REQUEST_DESCRIPTION"]
    else:
        print("[mr-body] 검사할 본문이 없습니다 (--file 또는 CI_MERGE_REQUEST_DESCRIPTION)", file=sys.stderr)
        return 2
    reason = check(body)
    if reason:
        print(f"[mr-body] {reason}", file=sys.stderr)
        return 1
    print("[mr-body] 영역 산출물 줄 확인")
    return 0


if __name__ == "__main__":
    sys.exit(main())
