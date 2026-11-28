함께 읽음(8): [deliverables.md](../deliverables.md), [review.md](../review.md), [parallel.md](../parallel.md), [evidence.md](../../council/evidence.md), [isolation.md](../../council/isolation.md), [minutes.md](../../council/minutes.md), [templates/minutes.md](../../council/templates/minutes.md)
함께 읽음(9): [deliverables.md](../deliverables.md), [parallel.md](../parallel.md), [minutes.md](../../council/minutes.md), [templates/minutes.md](../../council/templates/minutes.md), [backlog.md](../backlog.md), [STRUCTURE.md](../../STRUCTURE.md), [templates/observation.md](../templates/observation.md)

# 8~9. merge, 회고

공통 규칙은 [워크 패키지](../README.md)에 있다.

## 8. merge

- **사용자가** 원장에 적힌 순서대로 GitLab에서 merge한다. 에이전트는 merge하지 않는다([Git 절차](../../rules/git-workflow.md) 6절). 첫 워크 패키지는 diff 전체를 사람이 본다.
- 두 번째 문서 MR은 구현 MR이 모두 merge되기 전까지 Draft로 둔다.
- **결과 데모:** merge 지점 안에서 마스터가 과업(명세 1절에서 고른 1개 이상)과 그 과업을 따라가는 장면 ID(화면이 없으면 명령과 출력)로 결과를 보여 주고 기록 데모 표에 남긴다. 띄울 수 없으면 산출물·명령 출력으로 보여 주고 `본 것` 칸에 적는다. 데모는 판정 칸을 바꾸지 않는다.
- 사람이 diff나 데모에서 결함을 찾으면 [결함이 나왔을 때](6-7-verify.md#결함이-나왔을-때) 표대로 처리하고 QA 반려 회차로 센다. 기록의 "놓친 결함" 표에도 적는다.
- merge 후 저장소 issue가 닫히고 source branch가 지워졌는지 확인한다.
- 쌓인 아래 MR의 merge 방식, merge 뒤 검증, 아래만 merge된 상태는 [병렬](../parallel.md)을 따른다.
- **인수인계서·영역 산출물을 고친다:** [영역 산출물](../deliverables.md)대로 7단계 판정 뒤 두 번째 문서 MR에 넣는다.
- **원장을 닫는 조건:** 일감 표의 모든 행에 결과가 있고, 저장소 issue가 있는 행은 그 issue가 닫혔고, 두 번째·세 번째 문서 MR이 merge됐다. 그 뒤 GitLab 마일스톤을 닫는다. 남은 follow-up은 결과 `넘김`(사용자 문구)으로 적는다.

## 9. 회고

- 사용자와 마스터가 승격할 것을 고른다(헌법 원칙 6). [승격 대기](../backlog.md)에서 조건이 찬 항목은 사용자가 묻기 전에 꺼낸다.
- 기록의 측정 칸을 보여 준다: 사람 개입 횟수·대기, issue별 회차, 원인별 반려, 놓친 결함, 고른 검토 단계와 바뀐 횟수, 멈춤 사유, 읽은 규칙·토큰, 보고만 단계 뒤 재작업. 승격 후보를 사용자에게 고르게 한다. QA 반려 원인이 반복되면 승격 후보다(구현 결함 → 하네스·테스트, 설계 빈칸 → 설계 템플릿, QA 쪽 오류 → 시나리오 작성법).
- 이번 기록의 "어긴 지시문"은 관찰 파일(과제 설정 `[docs] observations`, [양식](../templates/observation.md))에 쓰고, 승격 후보는 3문([헌법](../../AGENTS.md) 원칙 6)을 채운 것만 고른다. 승격 여부는 사람이 정한다.
- 비용 표를 보고 마스터 기본 모델과 회의(L3) 때 전환 여부를 정한다([모델 등급](../../council/models.md)).
- 회고 승인 때 [원문 삭제](../../council/minutes.md#원문-삭제) 확인을 함께 받는다.
- 원장 일감 표 최종본을 기록 2절로 옮기고 AC ID를 테스트 이름에 썼는지 적은 뒤 기록을 `completed`로 닫는다.
