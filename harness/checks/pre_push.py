"""pre-push 검사 (F-PL-24 project-start 3절 "푸시", 4절). 표준 입력 전체를 판정한다. 외부 API를 부르지 않는다.

Git이 넘기는 인자: <원격 이름> <주소>. 표준 입력: 보낼 ref마다 `<로컬 ref> <로컬 SHA> <원격 ref> <원격 SHA>`.
Git 2.51.1.windows.1에서 `git push <bare> HEAD:refs/heads/feature/12-demo`로 캡처한 첫 푸시 행:
`HEAD 260d0158… refs/heads/feature/12-demo 0000…`.

판단 기준(사람이 읽을 이유):
- 선택하지 않은 저장소는 종전 규칙 그대로 통과한다. 표시가 없는 구판·미선택 설치본은 설정을 못 읽어도 통과한다.
- 선택한 저장소는 현재 작업 branch 하나를 같은 이름의 origin branch로 보내는 경우만 지원한다. 검증한 SHA,
  계획, 명령, 정책, 작업 상태가 지금과 모두 같을 때만 보낸다. 하나라도 다르면 전송 전에 전체 요청을 거절한다.
- 과거 커밋의 메시지를 소급 검사하지 않는다(커밋 때 commit-msg가 봤다).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import push_policy as policy
from _config import config_path

HEX = re.compile(r"[0-9a-f]+")


def object_length(repo: Path) -> int:
    return 64 if policy.out(repo, "rev-parse", "--show-object-format") == "sha256" else 40


def parse(data: bytes, repo: Path) -> list[list[str]]:
    try:
        lines = data.decode("ascii").splitlines()
    except UnicodeError:
        raise policy.PolicyError("해석할 수 없는 푸시 입력", "현재 branch를 git push origin HEAD:refs/heads/<branch>로 보냄") from None
    rows, length = [], object_length(repo)
    for line in lines:
        fields = line.split(" ")
        if len(fields) != 4 or not all(len(sha) == length and HEX.fullmatch(sha) for sha in fields[1::2]):
            raise policy.PolicyError("해석할 수 없는 푸시 입력 줄", "현재 branch 하나만 보냄")
        rows.append(fields)
    return rows


def zero(sha: str) -> bool:
    return set(sha) == {"0"}


def check_target(ctx: policy.Active, remote: str, url: str, rows: list[list[str]]) -> tuple[str, int, str]:
    """(branch, 번호, 보낼 SHA). 원격 이름과 주소, ref 하나, 같은 이름, 선형 갱신만 허용한다."""
    if remote != "origin":
        raise policy.PolicyError("origin이 아닌 원격으로 보냄 (다른 원격·주소 직접 지정 미지원)", "git push origin <branch>로 보냄")
    if url != ctx.origin:
        raise policy.PolicyError("실제 푸시 주소가 설치 때 origin 주소와 다름 (인증 정보가 든 주소 포함)",
                                 "자격 증명 없는 origin 주소로 되돌리고 명령별 credential helper를 씀")
    if len(rows) != 1:
        raise policy.PolicyError("여러 ref를 한 번에 보냄", "현재 작업 branch 하나만 보냄")
    local_ref, local_sha, remote_ref, remote_sha = rows[0]
    if zero(local_sha):
        raise policy.PolicyError("원격 branch 삭제", "삭제는 이 검사 범위 밖(사람이 호스트에서 처리)")
    branch, number = policy.work_branch(ctx)
    if local_ref not in ("HEAD", f"refs/heads/{branch}") or remote_ref != f"refs/heads/{branch}":
        raise policy.PolicyError("현재 branch를 같은 이름의 origin branch로 보내지 않음 (태그·이름 변경·다른 ref 미지원)",
                                 f"git push origin HEAD:refs/heads/{branch}")
    if local_sha != policy.head_sha(ctx.top):
        raise policy.PolicyError("HEAD가 아닌 커밋을 보냄", "보낼 커밋을 HEAD로 두고 검증한 뒤 다시")
    if not zero(remote_sha) and policy.out(ctx.top, "merge-base", "--is-ancestor", remote_sha, local_sha) is None:
        raise policy.PolicyError("원격 이전 SHA가 알려진 조상이 아님 (비선형 강제 갱신 미지원)", "원격 branch를 받아 이어서 작업")
    return branch, number, local_sha


def check_evidence(ctx: policy.Active, branch: str, number: int, sha: str) -> None:
    state = policy.lock_state(ctx.top)
    if state == "stale":
        raise policy.PolicyError("검증이 중단된 채 남음 (실행 표시)", "다시 검증한 뒤 푸시")
    if state is not None:
        raise policy.PolicyError("검증이 실행 중이거나 실행 표시를 읽을 수 없음", policy.lock_action(ctx.top))
    record = policy.read_json(policy.state_dir(ctx.top) / "result.json")
    relative = record.get("plan") if record else None
    if not isinstance(relative, str) or ctx.command is None:
        raise policy.PolicyError("이 SHA의 검증 기록 없음 (미검증 또는 실패·중단 뒤)", verify_action(ctx))
    try:
        plan = policy.read_plan(ctx, ctx.workspace / relative, number)
    except policy.PolicyError as exc:
        raise policy.PolicyError(f"계획이 지금 유효하지 않음: {exc.reason}", exc.action) from None
    problem = policy.evidence_problem(record, policy.evidence(ctx, branch, sha, plan, ctx.command))
    if problem:
        raise policy.PolicyError(problem, verify_action(ctx))
    if not policy.clean(ctx.top):
        raise policy.PolicyError("작업 트리에 변경 있음 (추적·미추적)", "정리한 뒤 다시 검증")


def verify_action(ctx: policy.Active) -> str:
    return (f"sh <Plugin>/harness/py <Plugin>/harness/verify_push.py --repo {ctx.name} --plan <계획>로 "
            "지금 HEAD를 다시 검증한 뒤 푸시")


def refuse(repo: Path, exc: policy.PolicyError, name: str | None = None) -> int:
    number = policy.branch_number(policy.current_branch(repo))
    sha = policy.head_sha(repo) or "(HEAD 없음)"
    sys.stderr.write(f"[harness] 푸시 거절: {name or repo.name} #{number or '?'} {sha}\n"
                     f"  이유: {exc.reason}\n  다음: {exc.action}\n")
    return 1


def main(argv: list[str]) -> int:
    data = sys.stdin.buffer.read()
    if not data.strip():
        return 0  # 보낼 것이 없다.
    repo = Path(policy.out(Path.cwd(), "rev-parse", "--show-toplevel") or Path.cwd())
    name = None
    try:
        ctx = policy.active(repo)
        if ctx is None:
            policy.inactive_guard(repo, config_path(repo))
            return 0
        name = ctx.name
        branch, number, sha = check_target(ctx, argv[1] if len(argv) > 1 else "", argv[2] if len(argv) > 2 else "",
                                           parse(data, repo))
        check_evidence(ctx, branch, number, sha)
    except policy.PolicyError as exc:
        return refuse(repo, exc, name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
