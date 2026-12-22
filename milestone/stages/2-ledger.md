함께 읽음: [parallel.md](../parallel.md)

# 2. 원장 작성

1단계 끝에 승인한 2단계 요약대로 기능을 저장소별 일감으로 나누고 누가 할지 정한다. 마스터가 한다. 공통 규칙은 [워크 패키지](../README.md)에 있다.

1. GitLab 그룹 마일스톤 `<slug>`는 0단계에 만들었다(없으면 기록 0절의 날짜로 `start_date`·`due_date`를 넣어 만든다. 기록 0절에 날짜가 없으면 만들지 않고 사용자에게 묻는다).
2. 기능 ID마다 그룹 라벨 `<기능 ID>`가 없으면 만든다. **0단계에 만든 원장을 채운다:** 일감 표의 나머지 칸과 AC 판정 표([템플릿](../templates/milestone-ledger.md)). 원장에는 기능 ID 라벨을 달지 않고, 0단계 문서 issue·MR과 이 워크 패키지의 저장소 issue·MR에 `<기능 ID>` 라벨을 단다. 기능 ID가 없는 일감(회고 follow-up 등)은 유형 라벨만 단다.
3. 기능이 건드리는 **구현 저장소마다 issue**를 [작업 지시서 템플릿](../templates/repo-issue.md)으로 만든다: AC ID와 기능 명세 링크(문장 복사 금지), 변경 예상 지점 ID, `설계@SHA`, `verify` 명령과 복잡도 상한, 바꿀 경로(`paths`), `depends_on:` 줄, 예상 회차(기록용), 워크 패키지 원장 링크. 같은 그룹 마일스톤을 걸고 원장 일감 표에 행으로 넣는다. **issue 본문만 읽고 작업할 수 있게 쓴다.** 올리기 전에 본문 파일로 `harness/checks/ac_ids.py --issue <파일> --issue-only`를 돌려 exit 0을 확인한다(exit 2는 형식 오류).
   - 기존 issue를 흡수하면 새 issue 본문 `## 실행`에 `흡수: <저장소 이름>#<번호>[, …]`를 적는다. MR의 `Closes`에는 새 issue만 넣는다. 흡수한 issue는 merge 뒤 마스터가 새 issue·MR 링크 댓글과 함께 닫는다.
4. 저장소 issue마다 **구현 에이전트를 배정**한다. 승인한 간소화 경로는 현재 대화를 구현자로 기록하고 추가 구현 모델을 부르지 않는다. 아래 배정 규칙은 별도 구현자에 적용한다. 역할(예: [AI 모델러](../../council/roles/ai-modeler.md), [BE](../../council/roles/backend.md), [FE](../../council/roles/frontend.md))과 모델 등급(기본 mid 상단, [models.md](../../council/models.md))을 원장 일감 표에 적는다. Claude Code에서는 [implementer](../../agents/implementer.md)를 쓰고 모델을 반드시 지정한다.
   - issue `## 실행`에 `관점: <역할>` 한 줄을 적는다. 값은 `backend` / `frontend` / `infra` / `ai-modeler` / `data-analyst` 중 issue 성격에 맞는 주된 하나 또는 `없음`이다(`qa`·`challenger`·`reviewer`와 목록 밖 역할은 구현자에게 넘기지 않는다). 구현자는 그 역할 파일의 체크리스트 행만 점검에 쓴다.
5. **`verify`를 확인한다.** 저장소마다 테스트·lint(컨테이너 파일이 있으면 compose 검사·Dockerfile lint도)·포맷 검사·복잡도 상한을 한 번에 돌리는 명령이 과제 설정 `[verify]`에 있어야 하고, 테스트마다 이름과 결과를 한 줄씩 출력해야 한다(AC ID 검사가 읽는다, [엔지니어링 원칙](../../rules/engineering-principles.md) 5절). 상한값은 마스터가 issue에 적는다. 없으면 `verify` 칸에 "이 issue에서 만든다(후보 명령)"를 적고 범위에 넣는다. 이때는 4단계 전에 마스터가 명령을 확정해 issue와 문서 MR의 `[verify]`에 적고, 리뷰어가 그 명령이 테스트·lint와 AC 테스트를 모두 도는지 본다(통과할 구현자가 관문을 정하지 않게).
6. **계약을 확인한다.** 기능이 저장소 2개 이상에 걸치면 저장소 사이 입출력이 `[docs] contracts`에 확정돼 있어야 한다. 계약을 새로 만들거나 의미를 바꿔야 하면 병렬로 시작하지 않고 0단계로 돌아간다.
   - 계약이 걸리지 않은 병렬(경로 겹침, `depends_on`, 동시 구현 상한)은 [병렬](../parallel.md)대로 판정해 원장에 적는다.
7. merge 순서를 적는다. 문서 MR이 먼저, 그다음 계약을 만드는 쪽이다(예: 문서 → 모델 → 서버 → 화면).
8. 기록 2절을 채우고 사용자에게 **보고만** 한다. 보고에 승인한 2단계 요약과의 요약 항목별 대조 표(항목, 요약, 결과, 같음/다름)를 붙인다. 항목에 `depends_on과 merge 순서`, "AC ID가 두 issue에 걸침: 0"을 넣는다(걸치면 1단계로 돌아가 AC를 나눈다). 다른 항목이 있으면 예외로 사용자 승인을 받는다. 마스터 혼자 "같음"으로 닫지 않는다.

**원장 완료 조건:** 일감 표에 일감마다 행이 있고 저장소 issue가 모두 있고, 각 issue에 AC ID·변경 예상 지점 ID(또는 "없음")·설계@SHA·`verify`(또는 "이 issue에서 만든다")와 복잡도 상한·바꿀 경로가 있고, 일감마다 `depends_on`(issue와 원장 칸이 같음), 겹침 판정 결과, AC ID가 두 issue에 걸친 것 0, AC 0행은 `bugfix`·`chore`만(`AC ID 검사: 해당 없음` 줄), 에이전트가 배정됐고, 계약이 확정됐고, merge 순서가 적혀 있다. 각 저장소 issue 본문 사본의 첫 줄에 `<저장소 이름>#<번호>`를 적고, `harness/checks/draft_gate.py --ledger-file <원장> --issue <저장소 issue 파일>...`의 exit 0을 확인한다. 원장에 쓰기 전 반복해서 대조한다.
