"""구현 저장소 MR 본문의 "영역 산출물" 줄 검사 (Git 절차 5절). 표준 라이브러리만 쓴다.

MR 본문은 커밋이 아니라 git hook이 볼 수 없다. 그래서 두 곳에서 돌린다.

- GitLab CI: MR 파이프라인에서 `CI_MERGE_REQUEST_DESCRIPTION`을 검사한다(`ci/mr-body.yml`). 툴과 무관하게 막는다.
- 손으로: 마스터나 사람이 MR을 올리기 전에 본문 파일을 검사한다.

    python <project>/harness/checks/mr_body.py --file mr.md

통과하는 줄. 한 줄로 쓰고, 본문 **첫머리 가까이** 둔다(CI 변수는 MR 설명 앞 2700자만 담는다).
앞의 `- `·`* `·`**`는 있어도 된다.

    영역 산출물: 갱신 필요 — doc#21
    영역 산출물: 필요 없음 — <이유>

- "갱신 필요"는 산출물을 고칠 문서 저장소 issue를 저장소까지 적은 참조(`doc#21`, `group/doc#21`, issue URL)로 가리킨다.
  맨 `#21`은 MR이 있는 구현 저장소의 issue로 읽히므로 받지 않는다.
- "필요 없음"은 이유가 있어야 한다. `<이유>`처럼 견본 자리표시자를 그대로 두면 실패다.
- 울타리 코드 블록(``` 또는 ~~~), HTML 주석, 인용(`>`) 안의 줄은 보지 않는다(들여쓴 코드 블록은 센다).
- CI에서는 참조가 MR이 있는 구현 저장소 자신(`CI_PROJECT_PATH`)을 가리키면 실패다.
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

LINE = re.compile(r"^[ \t*_\-]*영역 산출물[*_ \t]*[:：][*_ \t]*(갱신 필요|필요 없음)(.*)$", re.MULTILINE)
ISSUE_REF = re.compile(
    r"(?:(?<![\w#/.\-])([A-Za-z0-9][A-Za-z0-9_.\-]*(?:/[A-Za-z0-9][A-Za-z0-9_.\-]*)*)#\d+)"
    r"|(?:https?://[^/\s]+/((?:[^/\s]+/)*[^/\s]+)/-/issues/\d+)"
)
PLACEHOLDER = re.compile(r"<[^<>]+>")
SEPARATORS = " \t-—–:,()·*_"
CODE_BLOCK = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.MULTILINE | re.DOTALL)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
QUOTE = re.compile(r"^[ \t]*>.*$", re.MULTILINE)
TRUNCATED_NOTE = " (CI 변수는 MR 설명 앞 2700자만 담습니다. 줄을 설명 첫머리로 옮기세요)"


def visible(body: str) -> str:
    """줄바꿈을 맞추고 코드 블록·HTML 주석·인용을 뺀다."""
    text = (body or "").replace("\r\n", "\n").replace("\r", "\n")
    for pattern in (CODE_BLOCK, HTML_COMMENT, QUOTE):
        text = pattern.sub("", text)
    return text


def check(body: str) -> str | None:
    """문제가 없으면 None, 있으면 사유 한 줄."""
    # 견본이나 인용 속 문구까지 세면 작성자가 실제로 내린 결정이 빠지거나 두 번 집계될 수 있다.
    matches = LINE.findall(visible(body))
    if not matches:
        return "MR 본문에 '영역 산출물: 갱신 필요 — <문서 issue>' 또는 '영역 산출물: 필요 없음 — <이유>' 줄이 없습니다"
    if len(matches) > 1:
        return "'영역 산출물' 줄이 둘 이상입니다. 하나만 둡니다"
    kind, rest = matches[0]
    rest = rest.strip().strip(SEPARATORS)
    if PLACEHOLDER.fullmatch(rest):
        return "'영역 산출물' 줄에 견본 자리표시자가 그대로 있습니다"
    if kind == "갱신 필요":
        ref = ISSUE_REF.search(rest)
        if not ref:
            return "'영역 산출물: 갱신 필요' 뒤에 문서 저장소 issue를 저장소까지 적은 참조(예: doc#21)가 없습니다"
        target = ref.group(1) or ref.group(2) or ""
        own = os.environ.get("CI_PROJECT_PATH", "")
        if own and target in (own, own.rsplit("/", 1)[-1]):
            return "'영역 산출물: 갱신 필요'의 참조가 이 구현 저장소의 issue입니다. 문서 저장소 issue를 적습니다"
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
        if not args.file and os.environ.get("CI_MERGE_REQUEST_DESCRIPTION_IS_TRUNCATED") == "true":
            reason += TRUNCATED_NOTE
        print(f"[mr-body] {reason}", file=sys.stderr)
        return 1
    print("[mr-body] 영역 산출물 줄 확인")
    return 0


if __name__ == "__main__":
    sys.exit(main())
