함께 읽음: [review.md](../review.md), [parallel.md](../parallel.md), [evidence.md](../../council/evidence.md), [isolation.md](../../council/isolation.md), [minutes.md](../../council/minutes.md), [templates/minutes.md](../../council/templates/minutes.md), [quality-axes.md](../../rules/quality-axes.md)

# 3~5. 구현, 검수, MR

공통 규칙은 [워크 패키지](../README.md)에 있다.

[간소화 경로](../../README.md#호출-예산과-검수)의 구현자는 현재 대화다. 수정 시 지적·계약·실패 출력·변경 경로·원본 링크부터 전달한다. 필수 근거는 생략하지 않는다. 아래 검수의 고정 명령은 별도 실행자 대신 `fixed_verify.py`로 돌릴 수 있다. 시작·끝 SHA와 원출력, 해시, 명령별 종료 코드를 대조한다. 이 증거는 실행자 결과와 같은 조건을 적용한다. 미확인 전제는 기존 실행자 절차로 돌아간다. 새 head에는 검사·독립 코드 리뷰·QA를 다시 적용한다.

## 3. 구현

배정된 구현자가 저장소 issue마다 구현한다. 첫 워크 패키지는 기능 1개·저장소 issue 직렬로 돌린다.

- 시작 전에 마스터가 저장소마다 `git config core.hooksPath`가 하네스를 가리키는지 확인한다(없으면 [설치 스크립트](../../README.md#새-과제에-붙이기)를 다시 돌린다).
- 저장소 issue 하나에 branch 하나: `feature/<issue 번호>-<계정>`([Git 절차](../../rules/git-workflow.md)). 마스터가 branch를 만들어 넘긴다. 같은 저장소에서 동시에 작업하면 worktree를 나눈다.
- 동시 구현 상한과 쌓인 branch는 [병렬](../parallel.md)을 따른다.
- 입력: 저장소 issue(`관점:`이 역할이면 구현 전에 그 역할 체크리스트 행만 점검), 기능 명세(AC 표), 계약. 다른 에이전트의 진행 상황에 기대지 않고 계약대로 만든다. 할 일·멈출 때·하지 않는 것은 [implementer](../../agents/implementer.md)에 있고, 다른 툴에서도 같은 내용을 넘긴다.
- 깊음 기능은 설계의 사례를 테스트로 쓰고 테스트 이름에 AC ID(테스트 식별자 형식)를 넣는다. 사례 데이터는 테스트 코드 안 상수로 두고, **상수에는 합성 값만 쓴다.** 예외: 1단계 AC 사례의 가명화한 실제 출력 줄(출처 있음)은 과제 데이터 규칙 안에서 그대로 상수로 쓴다. 데이터 파일에서 값을 복사하지 않는다. 하네스는 확장자만 보므로 이것은 지시문이며 리뷰어가 본다. 과제에 외부 AI 데이터 처리 규칙이 있으면 따른다.
- 바꿀 경로(`paths`) 밖의 파일을 고쳐야 하면 멈추고 보고한다. `paths`는 마스터가 issue에서 고치고 원장과 기록에 적는다.
- 구현자는 **로컬에서 커밋만** 한다. push, MR, GitLab 댓글은 마스터가 한다. 계약·설계의 의미를 바꿔야 하면 멈추고 0단계로 돌아간다. 하네스가 막으면 우회하지 않는다.

### 구현 보고 (고정 형식)

구현자는 보고 파일을 실행 폴더에 남기고 마스터에게 같은 항목의 요약을 돌려준다.

| 항목 | 내용 |
| --- | --- |
| 상태 | 완료 / 멈춤 / 실패 |
| 멈춘 이유 | 설계 미정 / 계약·설계 의미 변경 / 하네스 / `paths` 밖 파일 / `사용자 넘김 대기`([리뷰 지적 처리](../review.md)) / 없음 |
| branch, head SHA | |
| 기준 설계 커밋 | issue의 `설계@SHA` |
| 관점 점검 | issue `관점:`이 역할이면 그 체크리스트 항목마다 `해당 — <한 일>` / `해당 없음`, `없음`이면 "없음" |
| `verify` | 명령과 exit code (구현자 값. 판정은 4단계 실행자) |
| AC → 테스트 | AC ID마다 테스트 이름 또는 "없음" |
| 바꾼 파일 | 목록, `paths` 밖이면 표시 |
| 설계에 추가한 결정 | |
| 미확인 | 돌리지 않은 것 |

## 4. 검수

MR을 올리기 전에 저장소별로 한다. 시작할 때 마스터가 두 번째 문서 issue·branch를 만든다(있으면 그것을 쓴다). 검수 worktree를 지울 때는 [WT-NFD 절차](../../rules/git-workflow.md#worktree-지우기-wt-nfd)를 따른다. 4단계 이후 요약 회의록은 거기에 커밋한다([요약 회의록과 원문](../../council/minutes.md)).

1. **하네스와 `verify`:** git hook은 커밋 때 돌았다. 마스터가 구현자의 head SHA로 새 worktree(`git worktree add --detach <경로> <SHA>`)를 만들고, 저장소 issue 본문을 `4-<저장소>-<회차>-issue.md`로 받아(MR이 issue 여럿을 닫으면 닫는 issue마다 `4-<저장소>-<회차>-issue-<번호>.md`) [실행자](../../agents/runner.md)에게 넘긴다. 실행자는 거기서 `verify`를 다시 돌려 원출력을 `4-<저장소>-<회차>-<sha7>.verify.log`(UTF-8)로 저장하고, `harness/checks/ac_ids.py --issue <본문> --verify-log <로그>`를 닫는 issue마다 돌려 exit code와 출력을 남긴다. 마스터가 두 exit code를 보고 증거 종류 "테스트"인 AC 행을 AC ID 검사 표와 head SHA로 원장 판정 표에 채운다. AC ID 검사 exit 1·2면 4단계가 끝나지 않는다: exit 1은 같은 branch 3단계(증거 종류가 잘못 적혔으면 마스터가 issue를 고치고 기록), exit 2는 입력을 고쳐 다시. **구현자가 보고한 결과로 판정하지 않는다.**
2. **리뷰:** 마스터가 `git diff $(git merge-base origin/<default_branch> <head>)..<head>`(쌓인 `depends_on`이면 `git diff <depends_on head>..<head>`)를 저장소 밖 파일로 만들고 [리뷰어](../../council/roles/reviewer.md) 1명을 [격리 호출](../../council/isolation.md)로 부른다. 리뷰어는 새 컨텍스트에서 **코드만** 본다: 설계·계약에 맞는가. 구현자의 의도 설명은 넣지 않는다.
   - 비밀값·보호 데이터 경로를 건드리면 [인프라](../../council/roles/infra.md)(자격 증명·비밀값을 바꾸면 필수, 값이 비거나 틀릴 때 멈추는 실패 경로를 명령으로 잰 증거도 확인, [품질 축](../../rules/quality-axes.md) 보안), 데이터 처리·평가를 건드리면 [AI 모델러](../../council/roles/ai-modeler.md)를 1명 더 붙인다(최대 2명).
   - `verify`에서 이미 실패로 나온 것을 다시 지적하지 않는다. 설계 적합성과 함께 구조를 본다(원칙 4절 질문, 영역 v0 구조 절 대조, 심각도는 6절). 스타일·취향 지적은 minor 이하다.
3. **수정:** 구현자가 같은 branch에서 고친다. minor는 구현자가 고칠지 정한다. 응답·재확인·상한은 [리뷰 지적 처리](../review.md)를 따른다. `설계 이의`가 나오면 0단계로 돌아간다. 결함 수정·head 변경 뒤 재진입은 [작은 변경](../review.md#작은-변경)이면 그 절차를 쓴다.

**끝나는 조건:** 최신 head에서 실행자의 `verify` exit 0과 AC ID 검사 exit 0(닫는 issue마다), 리뷰가 [리뷰 지적 처리](../review.md)의 `끝남`(리뷰어 전원 실행됨, 깨끗한 라운드, 요약 회의록 커밋).

## 5. MR

- 마스터가 branch를 push하고 저장소별로 **Draft MR**을 올린다. 대상은 GitLab `default_branch`, GitLab 그룹 마일스톤 `<slug>`, 설명에 `Closes #<저장소 issue>`와 워크 패키지 원장 링크. 담당자와 라벨(유형 + `<기능 ID>`)은 [Git 절차](../../rules/git-workflow.md) 1·5절.
- 설명 첫머리에 `영역 산출물:` 줄을 둔다. `CI`
- "갱신 필요"면 두 번째 문서 issue(라벨 `deliverables`, [영역 산출물](../deliverables.md))를 `영역 산출물: 갱신 필요 — <문서 저장소>#<번호>`로 링크한다. 올리기 전에 본문 파일에 `harness/checks/mr_body.py --file`을 돌린다(MR 파이프라인도 같은 검사를 한다).
- 설명에 변경 내용, 확인한 것 / 확인하지 않은 것, 설계에 추가한 결정, 리뷰 결과 요약, `verify` 결과를 적는다.
- QA를 통과할 때까지 Draft로 둔다. 끝나면 사용자에게 보고만 한다.
