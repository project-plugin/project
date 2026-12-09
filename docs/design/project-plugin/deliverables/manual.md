# project Plugin 매뉴얼

- 기준: 2026-11-21, project@a86f80a (!31, !32, !33, !34. 쌓인 MR의 판정 head), 2026-11-24, project@806f382 (!35), project@69e388a (!36), project@8c03bb7 (!37), 2026-11-29, project@029aa8a (!39, !41, !42, !43. 쌓인 맨 위 판정 head), project@39e1eb8 (!40), 2026-12-01, project@2dc8a3d (!45, !46, !47, !48. 쌓인 맨 위 판정 head 2dc8a3d8c33e8ce8142dd55c65c29313068198c4), 2026-12-02, project@29059d4 (!49, !50. 쌓인 맨 위 판정 head 29059d4f1bf02e2fc3ee41b9d0ee95edb06dc94a), 2026-12-07, project@301dde2 (!51. 판정 head 301dde28fcdfa9e7143c3cf5c7cb96ef8740323f), 2026-12-07, project@e410250 (!54. 판정 head e4102502f7687cf3679d1e68353705bd19fe95f5)

## 1. 사용자

사용자는 과제를 진행하는 사람이다. 마스터(AI 세션)가 규칙대로 일하고, 사용자는 승인할 때와 막혔을 때만 개입한다. 기능마다 하는 일과 보이는 결과, 값이 없거나 실패하거나 느릴 때 할 일을 적는다. 기능 ID가 있는 것만 적고, F-PL-01 이전부터 있던 구성은 [아키텍처 설계서](architecture.md) 2절에 있다. 기능별 merge 기록은 [프로그램 설계서](programs.md) `변경 이력`이 원본이다.

| 기능 ID | 기능 | 사용자가 하는 일 → 보이는 결과 | 기능 명세 |
| --- | --- | --- | --- |
| F-PL-01 | 검증 장치 | 마스터가 리뷰·검증·QA 판정을 부른다 → 결과마다 같은 규칙으로 처리가 정해진다. 지적은 근거가 있어야 남고, 단계는 `끝남` / `끝나지 않음` / `사용자에게` 중 하나로 판정된다. 기록에 격리 여부와 측정값이 남는다 (원문을 회의 폴더에 커밋하던 것은 F-PL-02가 요약 회의록으로 바꿈) | [F-PL-01](../F-PL-01.md) (완료 조건 5절, QA 시나리오 [F-PL-01-qa](../F-PL-01-qa.md)) |
| F-PL-02 | Plugin 다이어트 | 마스터가 마일스톤 단계에 들어간다 → 그 단계 규칙만 읽는다(공통 README + 단계 파일 + 함께 읽음 + SKILL.md). 판정자 묶음에는 역할 파일과 필요한 절만 들어가고, 회의 폴더에는 원문 대신 요약 회의록이 남는다. 작은 변경·재QA에서 같은 호출을 되풀이하지 않고, 사람 승인은 다섯 지점(0단계, 1단계 끝, merge, 9단계, 예외)이다 | [F-PL-02](../F-PL-02.md) (AC 표, QA 시나리오 [F-PL-02-qa](../F-PL-02-qa.md), 규칙 ID 목록 [F-PL-02-rules](../F-PL-02-rules.md)) |
| F-PL-03 | 검사 스크립트 | 실행자가 AC ID 검사를, 마스터가 Draft 해제 전에 Draft 게이트를 돌린다 → exit 0 통과 / 1 조건 안 맞음 / 2 입력·형식 오류. 쌓인 MR의 조상은 `depends_on` 사슬을 따라 찾고, 저장소 issue는 2단계에서 올리기 전에 형식만 따로 검사해 exit 0을 확인한다(의무) | [F-PL-03](../F-PL-03.md) (QA [F-PL-03-qa](../F-PL-03-qa.md)) |
| F-PL-04 | 병렬 규칙 | 마스터가 issue 여럿을 함께 돌린다 → 겹치면 쌓거나 차례로, merge마다 다시 검증 | [F-PL-04](../F-PL-04.md) (QA [F-PL-04-qa](../F-PL-04-qa.md)) |
| F-PL-05 | 마일스톤 원장 | 마스터가 0단계 컨펌 직후 원장을 하나 만든다 → 계획·일감·AC 판정이 한 issue에 모인다. 이어서 키는 `<slug>`. 0단계에서 일정(시작·마감)을 컨펌하면 그 날짜가 그룹 마일스톤에 들어가고 바뀌면 계획 변경 표에 행이 남는다 | [F-PL-05](../F-PL-05.md) (QA [F-PL-05-qa](../F-PL-05-qa.md)), [ADR-008](../../../adr/ADR-008-project-plugin-glab-read-and-ledger-format.md) |
| F-PL-06 | merge 전 산출물·시나리오 작성 규칙 | 덮는 구현 MR이 7단계를 통과한다 → 마스터가 판정 head로 영역 산출물·인수인계서를 쓰고 리뷰를 끝낸 뒤 구현 MR의 Draft를 푼다(두 번째 문서 MR의 Draft는 구현 MR이 모두 merge된 뒤 푼다. Draft가 아니면 게이트 G15가 실패한다). 사람은 코드와 산출물을 함께 보고 merge한다. 문서 MR은 셋(첫·두 번째·세 번째). QA 시나리오의 "없음"을 기대하는 행은 기대 결과 칸 표지와 대조 행 번호를 달아야 검사를 지난다 | [F-PL-06](../F-PL-06.md) (QA [F-PL-06-qa](../F-PL-06-qa.md)) |
| F-PL-07 | 산출물 문서 구조 | 마스터가 7단계 판정 뒤 영역 산출물을 6종으로 쓰고, 세 번째 문서 MR에서 요구사항 추적표를 만든다 → 영역마다 `<영역>/deliverables/`에 문서 6종이 있고(해당 없는 문서도 파일은 둔다), 기준 줄에 판정 head가 적힌다. 추적표는 AC마다 한 행이고 손으로 고치지 않는다 | [F-PL-07](../F-PL-07.md) (QA [F-PL-07-qa](../F-PL-07-qa.md)), [ADR-010](../../../adr/ADR-010-project-plugin-deliverables-split.md) |
| F-PL-08 | 통합 테스트 스킬 | 사용자가 개발을 마친 뒤 `/project:integration-test`를 직접 부른다 → 여러 영역을 함께 띄워 요구사항 단위로 시험하고 결과가 `integration-tests.md`에 절 하나로 남는다. 마일스톤은 부르지 않는다 | [F-PL-08](../F-PL-08.md) (QA [F-PL-08-qa](../F-PL-08-qa.md)) |
| F-PL-09 | 0단계 입력 brief 선행 | 사용자가 요청서가 아닌 말로 입구 `intake`를 부른다 → 마스터가 먼저 설계 요청서 초안을 보여 주고 사용자가 확인하면 저장한 요청서로 0단계에 들어간다. 거부하면 원문 그대로 받는다 | [F-PL-09](../F-PL-09.md) (QA [F-PL-09-qa](../F-PL-09-qa.md)) |
| F-PL-10 | 에이전트 토큰·구현자 관점 | 사용자가 키체인에 봇 토큰 항목을 한 번 넣는다 → 0단계에서 마스터가 봇의 권한을 읽어 확인하고, 통과하면 GitLab 쓰기·push를 봇 토큰으로 보낸다(보호 branch merge·push는 서버가 거부). 못 꺼내면 멈추고 사용자에게 올린다. issue에 `관점:`이 있으면 구현자가 그 역할 체크리스트로 자기 점검한 결과를 보고에 적는다. head가 바뀌면 6단계 실행자는 새 worktree로 다시 시험하고, 하위 에이전트는 자기가 띄운 프로세스만 내린다 | [F-PL-10](../F-PL-10.md) (QA [F-PL-10-qa](../F-PL-10-qa.md)), [ADR-011](../../../adr/ADR-011-project-plugin-agent-token.md) |
| F-PL-11 | 구조와 변경 관리 | 마스터가 0단계 첫머리에 판 고정을 대조하고, Plugin 규칙을 바꾸면 읽는 양 검사를 돌린다 → 고정한 판과 다르면 멈추고 사용자에게 묻는다. 어긴 지시문은 관찰 파일에 한 행씩 남고, 규칙을 더할 때 붙는 불변 조건·개념 ID를 적는다 | [F-PL-11](../F-PL-11.md) (QA [F-PL-11-qa](../F-PL-11-qa.md)), [ADR-012](../../../adr/ADR-012-project-plugin-structure.md) |
| F-PL-12 | 진행 방식: 입구 스킬, 멈추지 않는 실행, 결과 데모 | 사용자가 `/project:intake`로 안건을 넣고, 1단계 끝 승인 뒤 `/project:run`, Draft 해제 뒤 `/project:close`로 넘어간다 → 2~7단계는 예외·상한·사용자 몫에서만 멈추고, merge 때 마스터가 과업을 따라 결과를 보여 준다. 단계가 끝날 때마다 누적 비용을 착수안의 비용 상한과 견주고, 넘으면 멈춰 사용자에게 계속 여부와 새 상한을 묻는다 | [F-PL-12](../F-PL-12.md) (QA [F-PL-12-qa](../F-PL-12-qa.md)) |
| F-PL-13 | 품질 축, 제품 뼈대, UX | 시안이 필요하면 마스터가 디자이너를 불러 사용자·과업부터 시안, 과업 워크스루까지 만든다 → 장면 ID로 AC·QA·구동 화면이 이어지고, 품질은 축마다 "무엇으로 쟀나 / `미측정`"으로 기록된다. 영역 v0에 구조 절이 생긴다. 시안은 디자이너 에이전트가 만들고 과업 워크스루는 다른 역할이 하며, 시안 PNG를 줄여도 토큰 색은 그대로이고 PPT가 크기 상한을 넘으면 만든 직후 알려 준다 | [F-PL-13](../F-PL-13.md) (QA [F-PL-13-qa](../F-PL-13-qa.md)) |
| F-PL-14 | 계획 파일·계획 스킬 | 사용자가 마스터 플랜(과제 전체 일정 원안)을 주고 `/project:plan`("계획 만들어", "계획 갱신")을 부른다 → 마스터가 계획 파일 다음 판 초안을 쓰고 검사(`plan.py check --draft`)한 뒤 바뀐 칸 목록(`plan.py diff`)을 보여 준다. 사용자가 컨펌하면 그 문구가 판 이력에 남고 문서 MR이 올라간다(merge는 사람). 워크 패키지를 나눌 때는 분리 검토 기록이 남고, 결론 난 질문은 0단계에서 다시 열지 않는다 | [F-PL-14](../F-PL-14.md) (QA [F-PL-14-qa](../F-PL-14-qa.md)), [계획 파일 계약](../../../contracts/plan.md), [ADR-016](../../../adr/ADR-016-project-plugin-planning-layer.md) |
| F-PL-15 | WBS 엑셀 도구 | 계획 판이 merge되면 마스터가 `wbs.py build`를 돌린다 → 출력 폴더에 `wbs-v<판>-r<회차>.xlsx` 새 파일이 생긴다(이전 파일은 그대로). `--previous`로 이전 WBS를 주면 사람이 적은 실적·완료율·비고가 같은 행으로 옮겨진다. 수식 값은 엑셀이나 LibreOffice로 열 때 계산된다 | [F-PL-15](../F-PL-15.md) (QA [F-PL-15-qa](../F-PL-15-qa.md)) |
| F-PL-16 | 워크 패키지 GitLab 반영 | 계획 판이 merge되면 마스터가 반영 안(`plan.py gitlab plan`)을 보여 주고 `apply`로 쓴다 → 다음 프로젝트 마일스톤까지의 워크 패키지가 GitLab 그룹 마일스톤으로 생긴다. 아직 당기지 않은 것(0단계에 넣지 않아 원장이 없는 것)의 날짜 변경·닫기는 사용자 승인 문구가 있을 때만 쓰고(⚠), 이미 당긴 것은 GitLab 날짜를 그대로 두고 그 원장 계획 변경 표에 행이 남는다. 다시 돌려도 같은 결과다 | [F-PL-16](../F-PL-16.md) (QA [F-PL-16-qa](../F-PL-16-qa.md)) |
| F-PL-17 | PM 자동 연결 | 그룹 마일스톤이 생기고 PM 사본이 동기화되면 마스터가 `plan.py pm-link`를 돌린다 → 연결이 없는 워크 패키지만 계획의 프로젝트 마일스톤에 연결되고, 사람이 손으로 바꾼 연결은 그대로 둔다. 이 판은 로컬에 띄운 PM 사본에만 연결하고, 주소가 로컬이 아니면 요청 없이 멈춘다 | [F-PL-17](../F-PL-17.md) (QA [F-PL-17-qa](../F-PL-17-qa.md)), [PM 연결 계약](../../../contracts/pm-link.md) |
| F-PL-18 | 0단계 받아 쓰기 | 사용자가 워크 패키지 slug로 `/project:intake <slug>`를 부른다 → 마스터가 `plan.py takeover <slug>` 판정 여덟 줄을 기록에 남기고, `예`면 설계 요청서 없이 L1 검토와 착수안(계획 행의 기간·산출물)으로 컨펌을 받는다. 이미 있는 그룹 마일스톤은 새로 만들지 않고 설명에 원장 링크만 넣는다. `아니오`면 아니오인 조건의 질문만 다시 연다 | [F-PL-18](../F-PL-18.md) (QA [F-PL-18-qa](../F-PL-18-qa.md)) |
| F-PL-19 | 보이는 낱말 "워크 패키지" | 규칙·스킬 문서를 읽는다 → 실행 단위가 "워크 패키지"로 보인다. 폴더·스킬 이름(`milestone`, `/project:milestone`), `slug`, GitLab 객체 이름(그룹 마일스톤), 계획 파일의 "프로젝트 마일스톤"은 그대로다 | [F-PL-19](../F-PL-19.md) (QA [F-PL-19-qa](../F-PL-19-qa.md)) |
| F-PL-20 | 화면 QA 직접 조작 | 6단계 구동에서 실행자가 그 head의 worktree를 직접 만들어 앱을 띄우고(화면 여부와 무관), 화면이 있는 MR이면 브라우저로 조작해 잰다 → 사람이 지시하지 않아도 첫 화면의 오류와 화면 조합(스크롤 위치, 창 폭, 헤드리스·헤드풀 등)별 관찰이 줄과 PNG로 남고, 사용자 폴더·서버는 건드리지 않는다. 사용자는 권한 창 같은 사람 개입이 필요하면 알림을 받는다. 0·1단계 마스터는 README·시나리오의 환경 제약(영문 사본, 빌드 결과 대체 등)을 `제품 결함`/`환경 밖`으로 판정해 기록 표에 적고, 제품 결함이면 bugfix issue를 먼저 연다([5절](../../../../milestone/screen-qa.md#5-환경-제약-판정)). 규칙은 [화면 QA](../../../../milestone/screen-qa.md) | [F-PL-20](../F-PL-20.md) |
| F-PL-21 | 흐름 밖 merge 전 QA 짧은 경로 | 마스터가 워크 패키지 밖에서 구현 저장소 MR을 열면 → 고치기 전 QA 시나리오가 issue 댓글로 먼저 올라가고, 실행·코드 리뷰·QA 판정을 거친 뒤 MR 본문 다섯 줄 블록이 게이트를 통과해야 Draft가 풀린다. 긴급(hotfix)은 merge 뒤 같은 확인을 하고, 남아 있으면 다음 일을 시작하지 못한다. 규칙은 [짧은 경로](../../../../milestone/short-path.md) | [F-PL-21](../F-PL-21.md) |
| F-PL-22 | 원장 쓰기 전 검사·문서 MR 시점 확인 | 마스터가 원장을 쓰기 직전 → 본문 파일을 오프라인으로 검사해 틀린 칸(상태 값, 판정 head, MR 칸)을 알려 주고 고칠 때까지 쓰지 않는다. 7단계 게이트는 첫 문서 MR이 두 번째 문서 MR보다 먼저 있는지도 본다. 기존 issue를 새 issue가 흡수하면 새 issue 본문 `## 실행`에 `흡수: <저장소 이름>#<번호>`를 적고 MR `Closes`에는 새 issue만 넣으며, 흡수한 issue는 merge 뒤 닫는다 | [F-PL-22](../F-PL-22.md) |
| F-PL-23 | 분량 줄이기 | 이번 판에서 반영된 것은 마스터 컨텍스트 분량 줄이기다(규칙 읽는 양이 상한 안으로) | [F-PL-23](../F-PL-23.md) |
| F-PL-24 | 새 과제 초기 셋팅 | 사용자가 Plugin을 이 PC 아무 곳(workspace 밖이어도 됨)에 clone하고 툴에 설치한 뒤 `/project:init`을 부른다 → 마스터가 폴더와(과제 설정이 없으면) 과제 값을 묻고 셋팅 도구를 돌린다. 과제 설정·개인 설정·문서 저장소 기본 문서(지시 파일, 작업 지도, git 값 문서, 작업 방식 사본 `work-method/`)·구현 저장소 지시 파일 중 없는 것만 생기고, 있는 파일은 그대로 두며 견본과 다르면 그 파일과 견본 절 이름만 알려 준다(파일 내용은 보이지 않음). 저장소마다 hook이 걸린다. 원격 쓰기와 커밋은 F-PL-26이 이어받는다 | [F-PL-24](../F-PL-24.md) (QA [F-PL-24-qa](../F-PL-24-qa.md)) |
| F-PL-25 | `install.py` 결함·매니페스트 판 | 하네스를 다시 걸거나 푼다 → 저장소에 원래 있던 로컬 hook 경로(`core.hooksPath`)가 풀 때 돌아오고(원래 없었으면 풀린 뒤에도 없음), git 설정을 못 쓴 저장소는 `실패:` 줄과 exit 1로 알린다(다른 저장소는 계속 걸림). Plugin 매니페스트 판은 0.10.0 | [영역 설계 F-PL-25 행](../README.md#2-기능-목록) (명세 파일 없음, QA [F-PL-24-qa](../F-PL-24-qa.md)) |
| F-PL-26 | 과제 체계 셋팅(호스트 자동 판정, 원격 쓰기, 셋팅 검사) | 사용자가 `/project:init`을 부른다 → 도구가 문서 저장소 `origin`으로 GitHub·GitLab을 정하고(묻지 않음) 저장소에 지시 파일을 만든다(이슈·MR 양식은 깔지 않음, ADR-021). 원격에 할 일(없는 유형 라벨, 첫 커밋, `dev`, 기본 branch를 `dev`로, 보호 branch, 셋팅 MR)이 있으면 쓰기 계획과 `승인 값:` 한 줄을 보이고, 승인하면 `--approve <값>`으로 그 일만 한다(merge는 사람이 한다). 다시 계산한 값이 다르면 `승인과 다름`으로 쓰기 0이다. 셋팅 뒤 `init.py --workspace <workspace> --check`가 `셋팅 됨`(exit 0) 또는 `셋팅 안 됨 <저장소>: …` 줄(exit 3)을 알려 주고, 워크 패키지 입구 스킬은 exit 0이 아니면 그 줄과 `/project:init`을 안내하고 멈춘다. 커밋할 때 branch 이름이 `<유형>/<issue 번호>-<계정>`이 아니면 막힌다 | [F-PL-26](../F-PL-26.md) (QA [F-PL-26-qa](../F-PL-26-qa.md)) |

F-PL-01이 지금 코드에 더한 것(위치는 F-PL-02 뒤 기준). 규칙 문장의 원본은 링크한 절이다.

| 무엇 | 쉬운 말 | 원본 |
| --- | --- | --- |
| 지적의 근거 | blocker·major 지적은 위치·인용 또는 명령·기대 결과가 있어야 한다. 마스터는 지적을 버리지 않고, 근거 칸이 비었거나 인용이 틀린 행만 한 번 다시 돌린다 | [council/evidence.md](../../../../council/evidence.md) |
| 응답과 재확인 | 지적마다 고침 / 반박 / 사용자에게 넘김 / 기록만으로 답한다. 고친 뒤 새 컨텍스트가 한 번 다시 본다. 깨끗한 라운드 한 번이면 끝난다 | [milestone/review.md](../../../../milestone/review.md) |
| 실행 안 됨 | 출력 없음, 오류, 시간 초과, 역할 파일 못 찾음, 형식 불일치는 0건이 아니다. 한 번 다시 부르고, 그래도 안 되면 사용자에게 올린다 | [council/isolation.md "실행 안 됨"](../../../../council/isolation.md#실행-안-됨) |
| 대조 시험 | "없음" 관찰은 같은 방법으로 양성을 잡은 기록이 있어야 통과다 | [6-7-verify.md "7. QA"](../../../../milestone/stages/6-7-verify.md#7-qa) |
| 강제 장치 표시 | 규칙 뒤 `하네스`·`CI`·`도구 구성` 표시로 기계가 막는 규칙을 구분한다. 어겨진 지시문은 관찰 파일에 한 행씩 쓴다(F-PL-11부터, 그 전에는 표에 위반 기록을 쌓았다) | [README.md "강제 장치"](../../../../README.md#강제-장치), [AGENTS.md](../../../../AGENTS.md) 표시 규약 |
| 격리 호출 | 반론자, 4단계 리뷰어, 7단계 QA 판정은 workspace 밖 자료 묶음만 읽고 판단한다 | [council/isolation.md](../../../../council/isolation.md) |
| 원문 보존 | 판단 역할 원문을 지시문과 함께 고치지 않고 남긴다. F-PL-02부터 위치는 실행 폴더 `raw/`(회의 폴더 아님) | [council/minutes.md "원문"](../../../../council/minutes.md#원문) |
| 검토 역할 모델 | 검토 역할은 마스터와 같은 모델이어도 된다. 교차 리뷰는 선택이고 측정 칸에 남긴다 | [council/models.md "규칙"](../../../../council/models.md#규칙) |
| 기록 칸 | 기록 템플릿에 호출 표(호출 방식, 상태), 측정 칸, "어긴 지시문" 표 | [milestone-log.md](../../../../milestone/templates/milestone-log.md) |

F-PL-02가 지금 코드에 더한 것. 옮긴 규칙 문장 300행의 전·후 위치는 [F-PL-02-rules](../F-PL-02-rules.md)에 있다.

| 무엇 | 쉬운 말 | 원본 |
| --- | --- | --- |
| 단계 파일 | 마일스톤 README를 공통 규칙 + 단계 파일 6개로 나눴다. 단계마다 `함께 읽음:` 줄로 같이 읽을 파일을 정한다(F-PL-12에서 단계 파일 표에 입구 스킬 칸이 생기고, 옛 앵커 "옮긴 절" 표는 지워졌다) | [milestone/README.md "단계 파일"](../../../../milestone/README.md#단계-파일) |
| 분량 예산 | 마스터 컨텍스트, 늘 읽힘(`AGENTS.md` + 모든 `SKILL.md` `description`), 입구 스킬 하나, 역할 컨텍스트·격리 묶음 규칙 사본, QA 시나리오 기능 하나마다 상한이 있다(수치는 원본 한 곳). 넘으면 나누고 → 중복을 줄이고 → 그래도 넘으면 사용자 승인 | [마일스톤 README 분량 예산](../../../../milestone/README.md), [ADR-007](../../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |
| 판정자 묶음 축소 | 격리 묶음에 역할 파일, `roles/common.md`, 근거 정의, 제약사항, 데이터 규칙 요약과 필요한 절만 넣는다(`git archive`는 필요한 경로만) | [council/isolation.md "절차"](../../../../council/isolation.md#절차) |
| 요약 회의록 | 회의 폴더에는 단계마다 요약 하나(결정 표에 blocker·major 한 행씩, 버린 지적, 할 일). 원문은 `raw/`, 회고 승인 뒤 `.runs/<slug>/` 전체 삭제 | [council/minutes.md](../../../../council/minutes.md), [양식](../../../../council/templates/minutes.md) |
| 작은 변경 | 크기 조건과 내용 조건을 모두 채운 diff는 리뷰어 1명 1회로 재리뷰를 줄인다(1단계 보충, 4단계 재진입, 영역 산출물 재확인). 판정은 리뷰어가 확인한다 | [milestone/review.md "작은 변경"](../../../../milestone/review.md#작은-변경) |
| 재QA 판정자 재사용 | head가 바뀌면 시나리오는 **전체** 다시 돌리고, 묶음 원본 diff가 비면 결과가 같은 시나리오의 판정자 호출을 다시 쓴다. 다시 부르는 단위는 시나리오. Draft 해제 뒤 head 변경에도 같다 | [6-7-verify.md "재QA 판정자 재사용"](../../../../milestone/stages/6-7-verify.md#재qa-판정자-재사용) |
| 승인 축소 | 사람 승인은 0단계, 1단계 끝(2단계 요약 첨부), merge, 9단계, 예외. 2·5·7단계 끝은 보고만. 1단계 리뷰어 최대 2명 | [milestone/README.md "단계 한눈에"](../../../../milestone/README.md#단계-한눈에) |
| 작은 보충 | 저장소 추가 때 hook 설치, 6단계 측정 준비 점검표, v0 때 기능 ID 라벨 | [저장소 README](../../../../README.md#새-과제에-붙이기) 3(`/project:init`이 hook을 건다. 저장소를 더하면 `harness/install.py`를 다시), 6-7-verify, 1-design |
| 측정 칸 | 기록 템플릿에 "마스터가 읽은 규칙", "하위 에이전트 토큰", "보고만 단계 뒤 재작업" 표 | [milestone-log.md](../../../../milestone/templates/milestone-log.md) |

F-PL-03~05가 지금 코드에 더한 것:

| 무엇 | 쉬운 말 | 원본 |
| --- | --- | --- |
| AC ID 검사 | 증거에 `테스트`가 든 AC마다 `verify` 결과 줄(pytest·unittest `-v`, Playwright `list`)에 `test_<AC ID 소문자, -는 _>`(예: `test_f_pl_03_ac1`) 통과 줄이 있고 실패 줄이 없어야 한다. 테스트 AC가 0개면 issue에 `AC ID 검사: 해당 없음 — <이유>` 줄 | `ac_ids.py` 머리말, [3-5-build](../../../../milestone/stages/3-5-build.md#4-검수) |
| 병렬 | 동시 구현 상한, `depends_on`, 경로 겹침, 쌓인 branch, merge 순서·merge 뒤 검증, 아래만 merge된 뒤 7일 재판정 | [milestone/parallel.md](../../../../milestone/parallel.md) |
| 마일스톤 원장 | `원장 형식: 2`, 계획·일감·AC 판정·MR별 판정 head·면제 절. issue에 `확인 방법` 열과 `depends_on:` 줄 | [milestone-ledger.md](../../../../milestone/templates/milestone-ledger.md), [repo-issue.md](../../../../milestone/templates/repo-issue.md) |
| AC ID 검사 입력 오류 | 표에 필수 열이 여럿 빠지면 빠진 열을 한 오류 줄에 모두 적고 다른 입력 검사는 계속한다(F-PL-03 r5, project!26) | [F-PL-03](../F-PL-03.md) 3.1 |

F-PL-06이 지금 코드에 더한 것:

| 무엇 | 쉬운 말 | 원본 |
| --- | --- | --- |
| merge 전 영역 산출물 | 산출물은 merge할 코드(7단계 판정 head)의 설명이다. 덮는 MR이 모두 7단계를 통과하면 마스터가 쓰고 반론자 리뷰를 끝낸 뒤 구현 MR의 Draft를 푼다(두 번째 문서 MR은 구현 MR merge 뒤, 지시문). head가 바뀌거나 일부만 merge되거나 squash로 merge되면 처리 표대로 | [deliverables.md](../../../../milestone/deliverables.md) |
| 문서 MR 셋 | 첫 번째(설계·기록 0~2절) → 구현 MR → 두 번째(4~7단계 요약·기록 3~7절·산출물·인수인계서) → 세 번째(기록 8·9절·회고). 마일스톤 MR은 모두 merge commit | [deliverables.md](../../../../milestone/deliverables.md), [git-workflow.md 6절](../../../../rules/git-workflow.md) |
| 외부 도구 출력 줄 | 만들지 않은 프로그램의 출력을 읽는 기능은 1단계 AC 사례에 가명화한 실제 출력 줄과 출처(도구·판본·명령)를 둔다. 과제 데이터 규칙이 먼저 | [1-design.md "완료 조건과 QA 시나리오"](../../../../milestone/stages/1-design.md) |
| QA 시나리오 작성법 | 준비도 실행자(GitLab 쓰기·원격 받기만 마스터, `마스터:` 표시), 명령 칸에 셸 이름, diff의 `/dev/null` 세는 법, 판정자 묶음은 격리 규칙 링크, 실패 출력은 `.try<n>`로 남김 | 같은 절, [agents/runner.md](../../../../agents/runner.md) |

F-PL-03 개정(project!28)과 F-PL-07~10이 지금 코드에 더한 것:

| 무엇 | 쉬운 말 | 원본 |
| --- | --- | --- |
| 격리 자료 묶음 만들기 | 마스터가 `bundle.py`에 규칙 사본(`--rule`, 제목 글자를 붙이면 그 절만)과 그 밖 자료(`--file`)를 넘기면 새 폴더에 복사하고 사본 목록 `copies.txt`를 만든다. 폴더 위쪽에 툴 지시 파일이 있거나, 빈 규칙 사본이 있거나, 규칙 사본 합이 12,000자를 넘으면(사용자 승인 문구가 없으면) 만들지 않고 exit 1. 무엇을 넣을지는 정하지 않는다 | [council/isolation.md "절차"](../../../../council/isolation.md#절차), `bundle.py` 머리말 |
| 일감 표 값 검사 | Draft 게이트가 원장 `## 일감` 표 모든 행의 `상태`·`MR` 칸을 본다. 어긋나면 행 번호와 함께 exit 2. F-PL-11부터 값 목록은 원장 템플릿의 스키마 블록에서 읽는다(아래 "원장 스키마") | `draft_gate.py` 머리말, [milestone-ledger.md](../../../../milestone/templates/milestone-ledger.md) |
| 면제 선택지 | 사용자에게 면제를 물을 때 면제할 수 있는 조건(`미확인`·빈 판정, blocker·major 아님)을 함께 보인다. `실패` 행에는 면제 선택지를 내지 않는다 | [draft-gate.md](../../../../milestone/draft-gate.md) |
| 1단계 순환 AC 금지 | Draft 해제 뒤에야 잴 수 있는 AC는 1단계 설계에서 QA 리뷰가 blocker로 올린다 | [council/roles/qa.md](../../../../council/roles/qa.md), [1-design.md](../../../../milestone/stages/1-design.md) |
| 강제 장치 표 행 | 격리 묶음 만들기와 일감 표 칸 검사가 표에 들어갔다. F-PL-11에서 표는 강제 장치가 있는 13행만 남고(지시문 행·위반 기록 칸은 관찰 파일로), 일감 표 두 칸 행은 "원장 스키마" 한 행으로 합쳐졌다. plugin-retro-promotions에서 QA 시나리오 대조 짝 검사(`scenario_ctrl.py`) 행이 더해져 지금은 14행이다 | [README.md "강제 장치"](../../../../README.md#강제-장치) |
| 산출물 두 부류와 6종 | 요구 쪽(과제 하나, 5종)과 구현 결과 쪽(영역 하나, 6종)으로 나눴다. 6종은 판정 head 코드가 하는 일이다. 문서마다 바뀐 것만 고치고 변경 이력은 그 문서 맨 아래에 둔다. 영역의 merge 기록은 `programs.md` 변경 이력이 원본이다 | [deliverables.md](../../../../milestone/deliverables.md), [템플릿](../../../../milestone/templates/deliverables-area.md) |
| 요구사항 ID | `REQ-<세 자리>`를 과제 하나에 일련번호로 쓴다. 기능과의 대응은 기능 명세 머리 줄 `- 요구사항:` 하나가 원본이다 | [milestone/README.md ID 규칙](../../../../milestone/README.md), [design-spec.md](../../../../milestone/templates/design-spec.md) |
| 추적표 만들기 | `trace.py build`가 기능 명세 AC 표, QA 시나리오, 원장, merge commit 속 테스트 이름을 이어 AC마다 한 행을 만든다. `--out`이면 문서의 표지 사이만 고치고, `--check`는 만든 표와 파일을 대조한다(같으면 0, 다르면 1) | `trace.py` 머리말, [deliverables.md](../../../../milestone/deliverables.md) |
| 단위 테스트 행 | `trace.py unit-tests`가 "테스트" AC마다 한 행(AC ID, 테스트 이름, 기준 SHA, 재현 명령, 결과 줄, 결과)을 만든다. 셈은 `ac_ids.py` 함수를 그대로 쓴다. 원출력이 그 SHA에서 받은 것인지 파일 이름과 원장으로 묶고, 안 묶이면 모든 행이 `미확인`이다 | `trace.py` 머리말, [deliverables.md "단위 테스트 행"](../../../../milestone/deliverables.md) |
| 산출물 리뷰 묶음 | 영역 산출물 리뷰에는 이번에 바뀐 산출물 문서와 그 diff, 코드 diff를 넣고, 1단계 설계 리뷰에는 바뀐 요구 쪽 문서와 diff를 넣는다 | [council/isolation.md](../../../../council/isolation.md) |
| 통합 테스트 | `integration-test` 스킬은 사용자가 직접 부를 때만 돈다(`disable-model-invocation`). 시나리오마다 `IT-<n>`, 요구사항 ID, 판정 `통과`/`실패`/`미확인`. 증거 위치가 없으면 `미확인`이고 코드를 읽어 판정하지 않는다. 기록 8절 `통합 테스트:` 줄에 링크하고 안 했으면 `미실시`다 | [skills/integration-test/SKILL.md](../../../../skills/integration-test/SKILL.md) |
| 0단계 brief 선행 | 인자가 요청서(`[docs] briefs` 아래 파일, 첫 줄 `# 설계 요청서: `)가 아니고 `이어서`·긴급도 아니면 `brief` 진행 1~5로 요청서를 먼저 만든다. 사용자 확인·거부 문구는 기록 0절 `안건` 줄에 적는다 | [0-intake.md](../../../../milestone/stages/0-intake.md), [skills/intake/SKILL.md](../../../../skills/intake/SKILL.md) |
| GitLab 주체 확인 | 0단계 컨펌 뒤 문서 issue를 만들기 전에 마스터가 키체인 항목 이름 설정, 봇의 `access_level`(30 이하), 사람 계정과 다른 username, 보호 branch의 merge·push 40 이상을 읽어 확인한다. 설정이 없으면 사람 계정으로 하고 서버 강제는 없다고 기록 0절에 적는다 | [Git 절차 6절](../../../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명)(절차 원본), [milestone/README.md "주체와 권한"](../../../../milestone/README.md#주체와-권한)(연결 한 줄) |
| 구현자 관점 점검 | issue `## 실행`의 `관점:`이 역할이면 구현자가 구현 전에 그 역할 파일의 체크리스트 행만 읽고 항목마다 이 issue에 해당하는지 보고의 `관점 점검` 행에 한 줄씩 적는다. `없음`이면 점검하지 않는다 | [agents/implementer.md](../../../../agents/implementer.md), [2-ledger.md](../../../../milestone/stages/2-ledger.md) |

F-PL-11~13과 bugfix(project!31~!34)가 지금 코드에 더한 것:

| 무엇 | 쉬운 말 | 원본 |
| --- | --- | --- |
| 구조 문서 | 층(헌법·개념·절차·수단), 불변 조건 I1~I8, 개념 K1~K7, 확장 지점을 한 파일에 둔다. 규칙·검사·역할·문서를 더하기 전에 ① 붙는 ID ② 있는 것으로 되나 ③ 지우거나 합칠 것을 채우고, 하나라도 비면 더하지 않는다 | [STRUCTURE.md](../../../../STRUCTURE.md), [AGENTS.md](../../../../AGENTS.md) 원칙 6 |
| 관찰 파일 | 어긴 지시문·한 번 실수는 규칙이 아니라 관찰 파일에 한 행(분류 4종, 증거 위치, 판)으로 남긴다. 승격은 회고에서 사람이 3문을 채운 것만 고른다 | [observation.md](../../../../milestone/templates/observation.md), [8-9-close.md](../../../../milestone/stages/8-9-close.md) |
| 판 고정 대조 | 0단계 첫머리에 `fixed_tag.sh`가 `[plugin] fixed_tag` 태그, Plugin clone HEAD, Claude Code 설치판을 비교한다. 다르면 예외로 멈춘다. 설정이 없으면 고정하지 않는다 | [0-intake.md](../../../../milestone/stages/0-intake.md), `fixed_tag.sh` 머리말 |
| 읽는 양 검사 | `stage_read.py`가 컨텍스트마다 빠진 것·안 쓰는 것·중복·분량을 잰다. 규칙을 빼서 분량을 맞추지 않는다(빠진 것 0이 먼저) | [milestone/README.md "단계 파일"](../../../../milestone/README.md#단계-파일), `stage_read.py` 머리말 |
| 원장 스키마 | 원장 칸 값 목록(유형, 상태, MR, 관계, 판정)과 열 이름은 원장 템플릿 머리 주석의 `스키마 <형식 번호>:` 블록 하나가 원본이다. 값을 바꾸면 형식 번호를 올린다. Draft 게이트가 이 블록으로 검사한다 | [milestone-ledger.md](../../../../milestone/templates/milestone-ledger.md) |
| 입구 스킬과 멈춤 | 단계 구간마다 입구 스킬(`intake`·`design`·`run`·`close`)이 있고, 마스터는 그 구간 파일만 읽는다. 2~7단계는 예외·상한·사용자 몫에서만 멈추고, 멈추면 사유 하나와 물을 것을 보고한다. 다시 시작은 `/project:run 이어서 <slug>` | [milestone/README.md "단계 한눈에"](../../../../milestone/README.md#단계-한눈에) |
| 결과 데모 | merge 지점에서 마스터가 과업 하나 이상을 장면 ID(화면이 없으면 명령과 출력)로 보여 주고 기록 데모 표에 남긴다. 판정은 바꾸지 않는다 | [8-9-close.md "8. merge"](../../../../milestone/stages/8-9-close.md#8-merge) |
| G7 증거 칸 | 원장 AC 판정 표의 `통과` 행은 재현 명령 칸에 백틱 코드, 측정값 칸에 링크(`http` 또는 `#note_`)가 있어야 Draft 게이트를 지난다. 에이전트 보고 문장뿐이면 `미확인` | [draft-gate.md](../../../../milestone/draft-gate.md) |
| QA 시나리오 쓰기와 판정 | 시나리오를 쓰는 QA는 쓰기 도구가 있는 하위 에이전트에 `qa` 역할 파일을 넘겨 부르고, 판정하는 QA는 읽기 전용 에이전트로 부른다 | [1-design.md](../../../../milestone/stages/1-design.md) |
| 품질 축 | 기능 적합성·사용성·유지보수성·신뢰성·성능·보안. 잴 수단이 없으면 `미측정`이고 통과로 세지 않는다. 축별 결과는 7단계 기록에 한 줄씩. 자격 증명·비밀값을 바꾸면 인프라 관점 리뷰어와 실패 경로 측정이 붙는다 | [rules/quality-axes.md](../../../../rules/quality-axes.md) |
| UX 기준서와 디자이너 | 시안을 만들거나 고칠 때 디자이너를 부른다. 순서는 사용자·과업 → 흐름 → 화면 정의 → 시안 → 과업 워크스루(다른 하위 에이전트) → 사람 확인. 장면마다 `UX-1`~`UX-7`로 점검하고, 시안 값은 합성 값만 쓴다 | [council/roles/designer.md](../../../../council/roles/designer.md), [rules/ux-principles.md](../../../../rules/ux-principles.md), [skills/ui-mockup](../../../../skills/ui-mockup/SKILL.md) |
| 장면 ID | 시안 장면 하나에 `S-<세 자리>` 하나. AC 기준 칸과 QA 시나리오가 같은 ID를 쓰고, 7단계는 구동 화면을 같은 ID로 캡처해 대조한다(다르면 결함 또는 `설계 미정`, 못 찍으면 `미확인`) | [6-7-verify.md "7. QA"](../../../../milestone/stages/6-7-verify.md#7-qa), [시안 틀 README](../../../../templates/mockup/README.md) |
| v0 구조 절 | 영역 v0 3절에 계층·경계·허용하는 의존 방향을 쓴다. 벗어나는 변경은 ADR이 먼저이고, 없으면 major. 구조 자동 검사(금지 의존·순환)는 구현 저장소 `verify`에 둔다(없으면 `미측정`) | [design-v0.md](../../../../milestone/templates/design-v0.md), [engineering-principles.md](../../../../rules/engineering-principles.md) |

plugin-retro-promotions(project!35·!36·!37)가 지금 코드에 더한 것:

| 무엇 | 쉬운 말 | 원본 |
| --- | --- | --- |
| Draft 게이트 A5 사슬 | 쌓인 MR의 자손이 닫는 issue에서 `depends_on:`을 같은 저장소 안에서 적힌 순서로 따라가 조상 MR이 닫는 issue에 닿으면 통과한다(깊이 20까지, 중간 issue를 손으로 더 적지 않아도 됨). 따라가다 스냅숏에 없는 issue를 만나면 exit 2로 다시 받으라고 한다 | [F-PL-03](../F-PL-03.md) 10.1 |
| issue만 검사 | `ac_ids.py --issue <파일> --issue-only`는 저장소 issue 완료 조건 표와 `해당 없음` 줄 규칙만 본다. 마스터가 issue를 올리기 전에 돌려 exit 0을 확인한다(`--verify-log`와 함께 주면 exit 2) | [F-PL-03](../F-PL-03.md) 10.2, [2-ledger.md](../../../../milestone/stages/2-ledger.md) |
| 격리 묶음 이미지 자산 | `bundle.py --asset <PNG>`로 시안 장면 PNG를 묶음에 그대로 복사한다(7단계 QA 판정, 과업 워크스루). 글자 수에 넣지 않고 `copies.txt` 분류 칸이 `자산`이다. 원본이 보호 데이터 규칙에 걸리면 복사하지 않는다 | [F-PL-03](../F-PL-03.md) 10.3, [council/isolation.md](../../../../council/isolation.md) |
| QA 시나리오 "없음" 표지 | 시나리오 표 기대 결과 칸 첫머리에 `[없음]`(같은 칸에 `대조: #<행>`), `[양성]`, `[base]`, `[없음 아님]` 중 하나를 단다. `scenario_ctrl.py`가 대조 짝이 없거나 표지 없이 "없음"·`0`을 기대한 행을 찾아낸다. 대조가 실제로 양성을 잡는지는 QA 리뷰어가 본다 | [F-PL-06](../F-PL-06.md) 9, [1-design.md](../../../../milestone/stages/1-design.md) |
| 일정과 날짜 고정 | 착수안에 일정(시작·마감)과 비용 상한을 적고 사용자가 컨펌한다. 그룹 마일스톤 `start_date`·`due_date`는 그 값에서 바꾸지 않고, 바뀌면 원장 계획 변경 표에 행을 더한다 | [F-PL-05](../F-PL-05.md) 9, [0-intake.md](../../../../milestone/stages/0-intake.md) |
| 비용 상한 대조 | 기록 비용 표에 단계가 끝날 때마다 비용과 누적, 적용한 상한을 적는다. 누적이 상한을 넘으면 예외 `비용 상한 초과`로 멈추고, 계속하려면 새 상한을 정해 계획 변경 표에 행을 더한다. 값은 툴이 보여 주는 누적 비용, 없으면 토큰 × 정가 `추정` | [F-PL-12](../F-PL-12.md) 9.1, [milestone-log.md](../../../../milestone/templates/milestone-log.md) |
| 새 worktree와 프로세스 | head가 바뀌면 6단계에서 실행자가 새 head의 worktree를 직접 만들고(마스터는 원격 fetch와 head SHA·로컬 저장소 전달), 끝나면 실행 폴더 목록에 적은 worktree만 지운다(마스터는 잔여 0개를 확인). 띄우기 조건은 화면 여부와 무관하다. 구현자·실행자·디자이너는 자기가 띄운 프로세스(PID와 자식)만 내리고 이름이나 패턴으로 내리지 않는다 | [F-PL-10](../F-PL-10.md) 9, [6-7-verify.md](../../../../milestone/stages/6-7-verify.md) |
| 디자이너 에이전트와 워크스루 | 마스터가 시안 버전 폴더 경로·화면 설계를 넘겨 `designer` 에이전트를 부르면 그 폴더 안에서만 시안을 만들고 PNG·PPT를 뽑는다(범위는 지시문이고 도구가 막지는 못함). 끝나면 마스터가 `walkthrough` 역할을 격리 호출로 불러 과업마다 장면 경로를 가 보고 막힌 곳을 받는다 | [F-PL-13](../F-PL-13.md) 9.1, [agents/designer.md](../../../../agents/designer.md), [roles/walkthrough.md](../../../../council/roles/walkthrough.md) |
| 시안 색 보존 줄이기 | 시안 PNG를 256색으로 줄일 때 시안 CSS의 `--이름: #rrggbb` 토큰 색은 같은 RGB로 남긴다. 화면마다 보존한 색 개수를 한 줄 찍고, 줄이기 전 PNG가 필요하면 `shoot.py --raw`로 `png-raw/`에 따로 받는다 | [F-PL-13](../F-PL-13.md) 9.2, [tools/mockup/README.md](../../../../tools/mockup/README.md) |
| 시안 PPT 크기 확인 | `build-deck.js`가 PPT를 쓴 직후 `size_check.py`로 과제 설정 `[data] max_file_mb`와 견준다. 넘으면 exit 1과 안내로, 커밋 때 pre-commit에서야 걸리는 일을 미리 알게 한다 | [F-PL-13](../F-PL-13.md) 9.2 |
| 겹쳐 뜨는 패널 장면 대조 | 7단계 장면 대조에서 옆에서 열리는 패널·대화상자·팝오버가 열린 장면은 패널 안 배치(절 순서, 정렬, 고정 문구 위치)도 시안과 대조한다 | [F-PL-13](../F-PL-13.md) 9.3, [6-7-verify.md](../../../../milestone/stages/6-7-verify.md) |

상태·예외. 판정 규칙의 원본은 위 링크이고, 여기에는 기록에 보이는 표시와 할 일만 둔다:

| 경우 | 기록에 보이는 것 | 사용자가 할 일 |
| --- | --- | --- |
| 근거 칸이 비었거나 인용이 틀린 지적이 다시 돌려도 그대로 | 그 행에 `근거 미달`. blocker·major면 마스터가 한 줄씩 올린다 | 그 지적을 결론 낸다. 답하기 전까지 결론 안 남 |
| 확인할 수 없는 동작 주장 | 지적 상태 `미확인`, 확인 방법(명령·기대 출력) | 마스터·실행자 확인 결과가 전제를 부정하고 blocker·major면 결론을 낸다 |
| 반박·넘김한 blocker·major | 단계 `끝나지 않음`(사유 `사용자 대기`). 구현 보고 "멈춘 이유" `사용자 넘김 대기` | 결론을 낸다. "넘겨"로 답하면 그 문구가 사용자 결정으로 남는다 |
| 판단 역할 호출이 재시도 뒤에도 실패 | `실행 안 됨: <이유>`, 단계 `사용자에게` | 다시 부를지, 다른 방법으로 볼지 정한다 |
| 격리 호출이 자료 묶음 밖을 봄 | 결과에 `격리 깨짐`, 그 결과의 지적은 쓰지 않음. 두 번째면 단계 `사용자에게` | 원인을 보고 다시 부를지 정한다 |
| 툴 표의 격리 값이 `미확인`인 툴로 부름 | 결과에 `격리 미확인`. 단계를 막지는 않음 | 그 툴의 툴 확인 시험을 돌릴지 정한다 |
| 같은 대상에서 blocker·major를 두 번 고친 뒤에도 깨끗하지 않음, 또는 고친 지적이 두 번째로 다시 열림(churn) | 단계 `사용자에게` | 계속할지, 범위를 바꿀지 정한다 |
| 2단계 원장이 승인한 2단계 요약과 다름 | 기록 2절 대조 표에 "다름", 예외로 올림. 마스터 혼자 "같음"으로 닫지 않음 | 다른 항목을 예외로 승인할지 정한다 |
| 단계 규칙·SKILL·격리 묶음·QA 시나리오가 분량 예산을 넘음 | 예외로 올림, 승인 문구를 기록 | 넘기는 것을 승인하거나 줄이게 한다 |
| 재확인 전에 실행 폴더 `raw/`가 사라짐 | 요약 결정 표 행을 이전 지적으로 넣고 "원문 없음, 요약으로 재확인" | 없음 |
| 7단계 QA 판정이 `실행 안 됨`이거나 두 번째 `격리 깨짐` | Draft 게이트 통과 안 함, 마스터가 사용자에게 올림 | 판정을 다시 부를지, 다른 방법으로 볼지 정한다 |
| AC ID 검사·Draft 게이트 exit 1·2 | 4단계 안 끝남 / Draft 유지(형식 1 원장도 exit 2). merge 뒤 실패는 bugfix 일감 | 없음(마스터가 exit 1은 3단계로, exit 2는 입력을 고침. 형식 1 원장이면 전환 규칙대로 옛 게이트를 손으로 본다). merge 뒤 실패면 bugfix를 볼지 정한다 |
| `bundle.py`가 exit 1 (위쪽에 툴 지시 파일, 빈 규칙 사본, 규칙 사본 합 12,000자 초과) | 만든 폴더를 지우고 어느 파일인지 출력. 상한 초과는 사용자 승인 문구 없이는 통과하지 않음 | 다른 위치에 만들거나 사본을 줄인다. 상한을 넘기려면 사용자 승인 문구를 `--limit-approved`로 준다 |
| `bundle.py`가 exit 2 (`--out` 폴더가 비어 있지 않음, `--out`이 저장소·workspace 안, 입력 파일을 읽을 수 없거나 UTF-8이 아님, `--file`이 `rules/`·`council/`·`milestone/` 아래 파일(`--rule`로 넘겨야 함), 없는 제목, 묶음 안 이름 겹침, 과제 설정 없음, 인자 오류) | 폴더를 만들지 않거나 지움 | 없음(마스터가 입력을 고침) |
| `scenario_ctrl.py`가 exit 1 (`[없음]` 행에 `대조: #n`이 없거나 가리킨 행이 `[양성]`·`[base]`가 아님, 표지 없는 행에 "없음"·`0`) | 걸린 행마다 `<파일>:<줄> #<행> <이유>` 한 줄 | 없음(마스터·QA가 표지와 대조 행을 고친다) |
| `scenario_ctrl.py`가 exit 2 (파일을 못 읽음, UTF-8 아님, `기대 결과` 표 없음, 그 표에 구분 줄이나 `#` 열이 없음, 행 번호가 겹치거나 정수가 아님) | 입력 오류 줄 | 없음(마스터가 입력을 고친다) |
| `bundle.py --asset`이 exit 1(40장 또는 합 20,971,520바이트 초과)이나 exit 2(확장자가 `.png`가 아님(내용은 보지 않음), 묶음 안 이름이 겹침, 보호 데이터 규칙에 걸림, 과제 설정·`[data] protected_globs` 못 읽음) | 만든 폴더를 지우거나 만들지 않음 | 없음(마스터가 자산을 줄이거나 합성 값 PNG로 바꾼다) |
| Draft 게이트 A5가 `스냅숏에 issue #<n> 없음, 다시 받으세요` 또는 `depends_on 사슬이 깊이 상한 20을 넘습니다`로 exit 2 | Draft 유지 | 없음(마스터가 스냅숏을 다시 받거나 사슬을 줄인다) |
| 누적 비용이 착수안 비용 상한을 넘음 | 기록 비용 표 메모에 멈춤과 사용자 문구, 단계 `사용자에게`(예외 `비용 상한 초과`) | 계속할지, 새 상한을 얼마로 할지 정한다. 새 상한 없이 "계속"이면 다음 경계에서 다시 멈춘다 |
| 시안 PPT가 `size_check.py`에서 exit 1 (넘음) 또는 exit 2 (파일·설정을 못 읽음, `max_file_mb`가 숫자가 아님, Python 3.11 미만) | exit 1은 파일 크기와 상한 안내, exit 2는 사유 한 줄. 설정이나 `[data] max_file_mb`가 없거나 0이면 "크기 비교 안 함"이고 exit 0 | 없음(exit 1은 디자이너·마스터가 화면 수나 PNG를 줄여 다시 만들고, exit 2는 설정 위치와 Python 버전을 확인한다) |
| Draft 게이트가 `일감 표 <행>행: 상태 칸은 … 중 하나입니다 … (원장 스키마)` 또는 `MR 칸은 … 형식입니다 … (원장 스키마)`로 exit 2 | Draft 유지 | 없음(마스터가 원장 일감 표 그 칸을 고침) |
| Draft 게이트가 `스키마 <n> 블록 …` 또는 `` 원장 템플릿에 `스키마 <n>:` 블록이 없습니다 (원장 스키마) ``로 exit 2 | Draft 유지 | 없음(`project` 판이 원장 형식 번호와 맞는지 마스터가 본다) |
| Draft 게이트가 `` `<AC ID>`: 통과인데 … (G7) ``로 exit 1 | Draft 유지 | 없음(마스터가 원장 판정 표에 코드 표기·링크를 채우거나, 증거가 보고 문장뿐이면 `미확인`으로 고친다) |
| 0단계 `fixed_tag.sh`가 exit 1 (`다름`·`태그 없음`·`설치판 어긋남`·`설정 못 읽음`) | 예외로 멈춤 | 고정한 판으로 맞출지, 고정을 바꿀지 정한다 |
| 2~7단계에서 멈춤 | 멈춤 사유 하나(예외, 상한, 사용자 몫)와 물을 것 | 답한 뒤 `/project:run 이어서 <slug>` |
| `trace.py build`가 exit 2 (입력 못 읽음, 원장 필수 절·열 없음, 같은 명세에 같은 AC ID 두 행, `--out`인데 표지 줄 없음) | 표를 만들지 않음 | 없음(마스터가 입력을 고침) |
| `trace.py build --out <문서> --check`가 exit 1 | 만든 표와 문서 표가 다름, 다른 첫 행이 출력됨 | 없음(마스터가 `--out`으로 다시 만든다) |
| `trace.py unit-tests`의 행이 `미확인` (원출력 없음, 파일 이름 SHA7과 `--sha`가 다름, 원장에 그 SHA 없음) | 모든 행 `미확인`, 테스트 이름·결과 줄은 `-`, exit 1 | 없음(실행자가 그 SHA의 worktree에서 다시 받는다) |
| 키체인에서 봇 토큰을 못 꺼냄(항목 없음, 거부, 빈 값), 봇 `access_level` 40 이상, 봇 username이 사람 계정과 같음, 마일스톤 중간 401 | GitLab 쓰기·push를 하지 않고 단계 `사용자에게`. 사람 계정으로 대신 진행하지 않음 | 토큰이나 권한을 고치거나, 사람 계정으로 하라고 직접 말한다(그 문구가 기록 0절에 남음) |
| 요청서가 아닌 안건으로 `intake`(또는 `milestone`)를 부름 | `brief` 초안을 먼저 보여 줌 | 초안을 확인하거나 "그냥 진행"으로 거부한다 |
| `plan.py check`가 exit 1 (규칙 위반) 또는 2 (형식·크기·읽기 오류) | 오류마다 한 줄 `<키>: <사유>`(직전 판 파일 오류는 앞에 그 경로) | 없음(마스터가 초안을 고친다). 컨펌 문구 없는 확정 검사 `history[<v>].confirm: 없음`이면 컨펌을 먼저 받는다 |
| `plan.py gitlab apply`에 `날짜`·`닫음` 행이 있는데 승인 문구가 없음 | 그 행에 `(승인 없어 안 함)`, exit 1 | 날짜 변경·닫기를 승인하면 그 문구가 `--approved`로 들어가고 끝에 `승인:` 줄이 남는다 |
| `plan.py gitlab apply`가 `충돌`, `실패 <slug> <코드>`, 또는 `멈춤: GitLab 쓰기 거부 401`·`403`·`GitLab 토큰 없음` | `충돌` 행은 그 워크 패키지만 건너뛰고 나머지 쓰기는 계속, 끝에 exit 1. `실패`(exit 1)와 `멈춤`(exit 2)은 그 자리에서 쓰기를 멈춘다([F-PL-16](../F-PL-16.md) 3.4, 멈춤 사유는 4절) | 같은 제목 그룹 마일스톤이 여럿이면 하나만 남길지 정한다. 토큰·권한 문제면 고쳐 준다 |
| `plan.py pm-link`가 `멈춤: PM 주소가 로컬 호스트가 아님`·`PM 로그인 실패` | exit 2, PM에 쓰지 않음 | `[plan] pm_url`(로컬 사본 주소)이나 키체인 PM 로그인 항목을 고친다 |
| `plan.py pm-link` 결과에 `사본 없음` | 기다리는 동안 PM 사본에 그룹 마일스톤이 동기화되지 않음, exit 1 | PM 동기화를 확인한 뒤 다시 돌린다 |
| `plan.py takeover`가 `받아 쓰기: 아니오 (조건 …)` | exit 1, 조건마다 이유 한 줄 | 아니오인 조건의 질문만 검토한다. `이미 당김`이면 `이어서 <slug>`, `GitLab 날짜 다름`이면 날짜 맞추기를 승인할지 정한다 |
| `plan.py takeover`가 exit 2 (설정 없음·계획 오류) 또는 3 (GitLab 읽기 실패) | `[plan] file` 없음이면 기존 0단계대로, 그 밖에는 그룹 마일스톤을 만들기 전에 멈춤 | 설정이나 GitLab 로그인을 고친다 |
| `wbs.py build`가 exit 1·2 | 한 줄 사유(틀·활동 행·계획 오류, `출력 폴더 없음` 등), 파일을 만들지 않음 | 없음(마스터가 입력을 고친다) |
| `wbs.py build --previous`가 `보존 못 함: <key>` 줄과 exit 1 | 이전 WBS에서 사람이 적은 칸(실적·완료율·비고)이 있는 행이 새 활동 행 목록에 없음. 파일을 만들지 않음 | 그 행의 사람 기록을 버릴지 정한다. 버리면 마스터가 `--drop <key>`를 주어 다시 만들고, 남기려면 활동 행에 그 key를 되살린다 |
| `init.py`가 한 줄과 exit 2(`답 없음: …`, `필수 키 없음: …`, `견본 값 그대로: …`, `설정 형식 오류: …`, `문서 저장소가 repos에 없음`, `문서 저장소가 git 아님`, `문서 저장소에 구현 파일: <항목, …>`, `호스트 다름: 설정 <a>, origin <b>`, `protected_branches에 dev 없음`, `보고 파일 있음`, `보고 경로 겹침`, `Plugin 폴더 아님: …`, `Plugin이 git clone 아님: …`, `과제 설정 없음`(`--check`), `--check는 쓰기 인자와 함께 쓸 수 없음`, 없는 인자(옛 `--create-labels`·`--approve-*`) 등) | 아무 파일도 만들지 않고 hook·호스트 호출도 없음 | 그 줄대로 고친다(보고 경로는 늘 아직 없는 새 경로). 구현 파일이 걸리면 문서 저장소에서 구현 파일을 분리하고, 호스트 다름이면 `[git] host`를 `origin` 호스트에 맞추고, `dev`가 없으면 `[git] protected_branches`에 `dev`를 넣는다(견본 기본값은 `main`·`dev`). `Plugin이 git clone 아님`이면 툴 캐시가 아니라 Plugin clone의 도구를 부른다 |
| 끝 보고에 `다름 <파일> (견본 절: …; 견본에 없는 절 <n>개)` | 있는 파일을 덮지 않음. 파일 내용은 보고에 나오지 않음 | 견본과 맞출지 그대로 둘지 정한다(맞추려면 손으로 고침) |
| 끝 보고에 `GitLab 조회 미확인 (glab 인증 없음)`·`GitHub 조회 미확인 (gh 인증 없음)`·`GitLab 조회 미확인 (그룹 없음)`, 또는 `사람 몫 <저장소>: origin 없음` | 원격 계획·쓰기를 건너뜀(남은 일은 `사람 몫 …` 줄). 이 줄만으로는 exit 0이지만, 같은 보고에 다른 실패 줄(예: `실패 install.py exit <n>`, `실패 <저장소>`)이 있으면 exit 1 | 호스트 CLI(`gh`·`glab`) 로그인이나 `[git] group`, 문서 저장소 `origin`을 확인하고 다시 부른다 |
| 끝 보고에 쓰기 계획(`<호스트> 쓰기 계정:`·`<호스트> 쓰기 대상:`에 `만들 라벨:`·`첫 커밋:`·`dev 만들기:`·`기본 branch:`·`보호 branch:`·`셋팅 MR:` 줄)과 `승인 값: <12자>` | 1회차(`--approve` 없음)도 원격을 읽어 계획을 내고 쓰기·커밋은 0이다. 계정·대상 줄밖에 계획 줄이 없으면 `승인 값`도 승인 질문도 2회차도 없다(된 것은 계획에 안 듦) | 계획 줄을 그대로 보고 승인하면 2회차를 `--approve <승인 값>`으로 부른다. 거절하면 2회차 없이 끝나고 원격 일은 사람 몫으로 남는다. 알고 두는 한계: GitLab 라벨은 이름마다 검색 첫 응답(한 페이지)에서만 이름이 똑같은 것을 찾는다. 이름이 똑같은 라벨이 다음 페이지에 있으면 이미 있는 라벨이 `만들 라벨:`에 오르고 그 POST가 `실패 라벨 <그룹>`으로 끝난다(저장소 단계는 계속). 승인 호출의 다시 조회가 달라지면 `승인과 다름`이다(쓰기 0)(GitHub은 쪽 넘김 전부 읽음) |
| 셋팅 도구가 exit 1(`승인과 다름`, `실패 그룹 조회`·`실패 라벨 조회`·`실패 <호스트> 계정 조회`·`실패 조회 <저장소>`·`실패 보호 <저장소>`·`실패 라벨 <그룹\|저장소>`·`실패 <첫 커밋\|branch\|기본 branch\|보호\|issue\|커밋\|push\|MR> <저장소>`, `실패 install.py exit <n>`, `실패 <파일>`) | exit 1이어도 그 전에 만든 파일·hook 연결과 이미 쓴 원격 일(라벨, 첫 커밋, `dev` 등)은 남는다. `승인과 다름`이면 쓰기 0. 한 저장소의 단계가 실패하면 그 저장소의 나머지는 하지 않고 `사람 몫 <저장소>: <남은 단계>`가 나오며 다른 저장소는 계속한다. 기본 branch를 바꾸기 전에 `이전 값 …`과 `사람 몫 되돌리기 …`(되돌리는 명령 한 줄, 도구는 실행하지 않음)가 보고에 남는다. 새 `project.toml`을 못 만들면 `실패 새 project.toml 확인` 뒤 바로 끝난다 | 승인한 뒤 설정·로그인·원격 상태가 바뀌었는지, 그 저장소의 git 설정·권한을 확인하고 1회차부터 다시 부른다. 다시 돌리면 된 것은 계획에서 빠지고 남은 일만 이어 한다 |
| 끝 보고에 `사람 몫 보호 <저장소>: 호스트가 거부 (403)` | 그 저장소의 보호는 계획에서 빠짐(예: GitHub 무료 private 저장소). 다른 단계는 한다 | 호스트 설정에서 사람이 보호하거나 플랜을 바꾼다. `--check`는 보호를 보지 않는다 |
| 끝 보고에 `사람 몫 <저장소>: 작업 트리 정리 뒤 다시 부름 (<n>건)[ 지금 branch <이름>]` | 셋팅 커밋·push·MR을 하지 않음(라벨·`dev`·기본 branch·보호·셋팅 issue는 이미 함). `<n>`은 셋팅 대상 파일 밖의 변경 수 | 그 변경을 커밋하거나 치우고 보호 branch나 셋팅 branch로 옮긴 뒤 다시 부른다 |
| `init.py --workspace <workspace> --check`가 `셋팅 안 됨 <저장소>: …`(`문서 저장소에 구현 파일`, `hook 연결`, `기본 branch <이름>`, `dev에 없음 <파일, …>`, `셋팅 MR merge 전 !<n>`(GitHub `#<n>`), `폴더 없음`, `확인 못 함 (origin 없음\|<gh\|glab> 인증 없음)`)과 exit 3 | 읽기만 하고 아무것도 쓰지 않음. 워크 패키지 입구 스킬은 그 줄과 `/project:init`을 안내하고 멈춤 | 줄대로 `/project:init`을 다시 돌려 셋팅 MR을 만들고 사람이 merge한 뒤 `--check`가 exit 0인지 본다. exit 2는 시작 못 함(과제 설정 없음·여럿, 설정 오류, 호스트 다름, 쓰기 인자를 함께 줌)이다 |
| 커밋이 `branch 이름이 규칙과 다름: <이름> (형식 <유형>/<issue 번호>-<계정>)`으로 막힘 (exit 1) | 커밋 거부(pre-commit). 계정 칸은 비교하지 않고, 첫 커밋·detached HEAD·merge 등 진행 중이면 검사하지 않음 | `git branch -m <유형>/<issue 번호>-<계정>`으로 바꾼다(유형은 feature·bugfix·hotfix·docs·chore) |
| hook이나 `fixed_tag.sh`가 `Python 3.11 이상을 찾지 못함`(exit 127)으로 멈춤 | `python3`·`python`·`py -3` 모두 `tomllib`를 못 불러옴. hook이면 커밋을 막음 | Python 3.11 이상을 설치해 셋 중 하나로 부를 수 있게 한다 |
| `install.py`가 `실패: <저장소> (git config exit <n>)` 또는 `(project.previousHooksPath 값이 잘못됨)` | 그 저장소만 건너뛰고 나머지는 계속, 끝에 exit 1 | 그 저장소 `.git`의 쓰기 권한이나 로컬 git 설정을 확인하고 다시 돌린다 |

## 2. 운영자

실행 앱이 없어 "띄우기"는 툴 연결과 하네스 설치다.

| 하려는 것 | 방법 |
| --- | --- |
| 새 과제에 붙이기 | [저장소 README](../../../../README.md#새-과제에-붙이기) "새 과제에 붙이기" 1~4(5번 봇 토큰은 선택, 아래 행). **먼저 준비할 것:** ① workspace 바로 아래 문서 저장소 폴더가 git 저장소로 있어야 하고(clone 또는 `git init`, 빈 일반 폴더는 안 됨) 과제 설정이 이미 있으면 그 `[workspace] repos`에 들어 있어야 한다(새로 만들 때 답에서 `repos`를 빼면 문서 저장소 하나로 채우고, 답에 목록을 주면 문서 저장소를 넣어야 한다). 아니면 셋팅 도구가 `문서 저장소 폴더 없음`·`문서 저장소가 git 아님`·`문서 저장소가 repos에 없음`으로 exit 2(1절 상태·예외 표). ② Python 3.11 이상(`tomllib`, 실행기 `harness/py`가 `python3`·`python`·`py -3` 순으로 찾고 없으면 `Python 3.11 이상을 찾지 못함`). ③ 문서 저장소는 문서만 둔다(구현 파일이 있으면 `문서 저장소에 구현 파일: …`으로 exit 2). 원격 셋팅은 문서 저장소 `origin`이 있고 그 호스트 CLI(`github.com`이면 `gh`, 그 밖은 `glab`)에 로그인돼 있을 때 한다(없으면 사람 몫). 그다음 `project/` clone(이 PC 아무 곳, workspace 밖이어도 됨) → 툴 표대로 그 clone을 툴에 Plugin으로 설치 → `/project:init`(과제 설정·개인 설정·기본 문서·지시 파일·hook, 승인하면 원격 셋팅까지, 아래 행) → (필요하면) 화면 시안·QA 도구 준비. CI include·툴 연결·봇 토큰은 셋팅 끝 보고의 사람 몫 줄이 README와 `ci/mr-body.yml` 머리말로 안내한다 |
| Plugin 루트 | Plugin은 workspace 옆(`../project/`)에 있다고 가정하지 않는다. 마스터는 입구 스킬 기준 폴더(Claude Code `Base directory for this skill`)의 두 단계 위를 Plugin 루트 `<P>`로 쓰고, 하위 에이전트(구현자·실행자·디자이너·회의체 멤버)를 부를 때 프롬프트에 `Plugin 루트: <P>`를 넣는다. 에이전트는 그 경로 아래 역할·단계 파일을 읽는다. git이 필요한 도구(`fixed_tag.sh`, `install.py`, init 셋팅)는 Plugin clone의 것을 부르고, 스크립트는 자기 파일 위치로 Plugin을 찾는다([공통 README](../../../../milestone/README.md#주체와-권한)) |
| 초기 셋팅 돌리기 | [`skills/init/SKILL.md`](../../../../skills/init/SKILL.md)를 따른다. 마스터가 답 파일(저장소 밖 임시 TOML, 커밋 안 함)을 쓰고 Plugin clone의 `tools/init/init.py`를 `sh <Plugin>/harness/py`로 부른다(명령 꼴은 SKILL.md, 인자는 `--help`). 도구는 자기가 든 clone을 Plugin으로 쓰고(`--plugin` 없음), 툴 캐시의 Plugin 사본에서 부르면 `Plugin이 git clone 아님`으로 멈춘다. hook 경로는 저장소 로컬 git 설정이라 그 PC의 Plugin 절대 경로이고, 커밋되는 파일에는 Plugin 경로가 없다. 보고 파일은 부를 때마다 아직 없는 새 경로(workspace·`~/.config/project`·Plugin 밖)다. 원격 쓰기는 그 PC의 호스트 CLI 로그인(`gh`·`glab`)으로 하고 봇 토큰은 쓰지 않는다(셸의 `GITLAB_TOKEN`·`GH_TOKEN` 등은 도구가 빼고 부름). **두 회차:** 1회차(`--approve` 없음)는 파일·hook만 만들고 원격을 읽어 쓰기 계획과 `승인 값:`을 낸다(원격 쓰기·커밋 0). 계획을 사용자에게 그대로 보이고 승인하면 같은 답 파일로 `--approve <승인 값>` 2회차를 부른다. 2회차는 원격 `dev`(없으면 기본 branch)에 없는 셋팅 대상 파일(이번에 `만듦`이거나 견본과 같아 `건너뜀`인 파일)을 셋팅 branch `chore/<issue 번호>-<계정>`에 커밋·push하고 issue·MR까지 만든다(첫 커밋이 없는 저장소는 `main`에 첫 커밋). merge는 사람이 한다. 끝나면 작업 폴더는 셋팅 branch에 있고(`사람 몫 <저장소>: 셋팅 MR merge 뒤 dev로 돌아감`), merge한 뒤 `--check`로 확인한다. 다시 돌리면 있는 파일은 `건너뜀`이고 견본과 다른 파일은 `다름`이 그대로 남으며(원격 셋팅 대상에서는 빠짐), 이미 된 원격 일은 계획에 안 든다. 첫 보고에는 `[plan]` 자리 표시자(`사람 몫 [plan] plan 스킬 전에 채움`)와 주석으로 둔 `[git] identity`(`사람 몫 [git] identity 확인`)도 사람 몫 줄로 남는다. **작업 방식 사본:** 저장소 `CLAUDE.md`는 Plugin 폴더가 아니라 문서 저장소에 커밋되는 사본 `work-method/AGENTS.md`·`work-method/git-workflow.md`를 `@`로 불러온다(문서 저장소 안은 `@work-method/…`, 구현 저장소는 `@../<docs>/work-method/…`). 그래서 Plugin이 workspace 밖에 있어도, 동료가 clone만 해도 헌법이 읽힌다. 사본 첫 줄에 원본 Plugin 판(`plugin.json` version과 HEAD 12자)이 있고, 사본 안의 Plugin 내부 링크는 Plugin GitLab URL(`dev`)로 바뀌어 있다. Plugin 헌법이 바뀐 뒤 다시 돌리면 `다름 <docs>/work-method/<파일> (견본 절: …)`이 나오고(판 줄만 다르면 `건너뜀`), 사용자가 고르면 `--update-copy`로 다시 불러 `갱신 <docs>/work-method/<파일>`로 덮는다. 갱신한 사본은 보통 issue·MR로 올린다. 이미 셋팅된 과제에 새 사람이 합류할 때도 같은 답 파일로 init을 돌린다(있는 파일은 `건너뜀`, hook·`project.config`만 걸림) |
| plugin 설치 | README 툴 표의 "스킬·역할" 칸. Claude Code는 로컬 폴더를 marketplace로 더한 뒤 `project` plugin을 설치한다. Codex는 `.codex-plugin/plugin.json`으로 설치한다(README에 매니페스트 미검증이라고 적혀 있다). Antigravity는 plugin 설치가 아니라 저장소 `.agents/skills`를 `../project/skills`로 연결한다. 툴별 plugin 형식은 자주 바뀌므로 설치할 때 툴 문서로 다시 확인한다(README 툴 표 아래 문장) |
| plugin 갱신 | Plugin clone을 pull한 뒤(과제의 `work-method/` 사본은 따로 `/project:init`으로 갱신, 위 행) 툴에서 새 세션을 열고 새 판본이 읽혔는지 확인한다. 이 판본이면 Plugin clone에 `STRUCTURE.md`, `harness/checks/stage_read.py`·`fixed_tag.sh`, `skills/intake/SKILL.md`가 있다. 새 판본이면 `tools/screen-qa/screen_qa.py`, `milestone/short-path.md`, `milestone/screen-qa.md`도 있다. 그다음 판본이면 `skills/init/SKILL.md`, `tools/init/init.py`도 있고 매니페스트 `version`이 0.10.0이다(그 앞 판은 0.8.0). 이 판(F-PL-26)이면 `harness/py`, `tools/init/hosts.py`·`remote.py`·`check.py`, `templates/repo/forms/`도 있고 매니페스트 `version`이 0.11.0이다. 매니페스트 `version`이 0.12.0이면 Plugin clone이 workspace 밖에 있어도 되고(#69), init이 저장소에 양식을 깔지 않는다(ADR-021). 0.11.0은 #69 전후 판이 같은 번호라 판 번호만으로는 구별되지 않는다. 판이 오른 뒤 `/plugin` 업데이트가 새 내용을 가져오는지는 미확인. 과제 설정에 `[plugin] fixed_tag`가 있으면 0단계 `fixed_tag.sh`가 Claude Code 설치판의 `skills`·`agents`를 태그 판과 비교하므로, 설치판이 옛 판이면 `설치판 어긋남`으로 멈춘다. 옛 판본이면 Claude Code `/plugin`에서 `project` 마켓플레이스·plugin을 업데이트하고 세션을 다시 연다. Codex·Antigravity 갱신 동작은 미확인. **이 판으로 갱신하면** 셋팅이 덜 된 과제(원격 `dev`에 지시 파일이 없거나 기본 branch가 `dev`가 아닌 저장소)는 입구 스킬이 `--check`로 멈춘다(의도한 동작, 보호는 보지 않음). 순서: Plugin 갱신 → `/project:init`(있는 파일은 `건너뜀`. 계획에는 아직 안 된 것만: 없는 유형 라벨, `dev` 만들기, 기본 branch를 `dev`로 바꾸기, 보호, 셋팅 MR) → 승인 → 셋팅 MR을 사람이 merge → `--check` exit 0 → 워크 패키지 시작. 진행 중인 마일스톤은 기록 0절의 `project` SHA로 끝까지 가고, 원하면 다음 단계 경계부터 바꾸고 `전환: <단계>부터 <SHA>`를 적는다([공통 README](../../../../milestone/README.md) 첫머리) |
| 툴별 격리 수단·관찰 | README [툴 표](../../../../README.md#새-과제에-붙이기)가 원본(관찰, 격리 값). 새 툴·새 버전이면 [툴 확인 시험](../../../../council/tool-check.md) |
| 설정 | 과제 설정 `project.toml`(경로는 저장소 `git config project.config`, 없으면 `../docs/project.toml`). 개인 설정 `~/.config/project/user.toml`(담당자, 봇 토큰 키체인 항목 이름)·`models.toml`(등급별 모델). 견본은 `templates/`. Draft 게이트는 `[git] host`·`group`·`ledger_repo`(견본은 자리표시자)를 읽는다. `[data] protected_globs`·`allow_globs`·`max_file_mb`는 pre-commit과 함께 `bundle.py --asset`(`protected_globs`만, `allow_globs` 예외는 쓰지 않음)과 시안 도구 `size_check.py`(`max_file_mb`)도 읽는다. 새 키(선택): `[docs] observations`(관찰 파일 위치. 없으면 처음 쓸 때 마스터가 묻는다), `[plugin] fixed_tag`(판 고정 태그 이름. 없으면 고정하지 않음), `[plan]`(`file` 계획 파일 workspace 기준 경로, `pm_url` 로컬 PM 주소, `pm_project_id`, `test_group`은 사람만 봄. 값 자리는 [templates/project.toml](../../../../templates/project.toml) 견본). 계획 도구 `gitlab`·`pm-link`·`takeover`와 `--config`를 준 `check`·`diff`는 과제 설정에 `[plan] file` 값이 있어야 하고, 없거나 견본 자리표시자 그대로면 `계획 파일 설정 없음`으로 exit 2다. `--config` 없는 `check`·`diff`는 설정을 읽지 않고 넘겨받은 파일만 본다. 검증(아래 행)은 과제 설정 `[verify]`의 project 값에 계획 도구 테스트가 들어 있어야 돈다. 개인 설정 `user.toml`에 PM 로그인 키체인 항목 이름 `pm_login_item`과 사용자 이름 `pm_login_user`(선택, 비밀번호는 키체인에만). 새 과제에서는 셋팅 스킬이 과제 설정(없을 때 답으로)과 개인 설정 두 파일(없을 때 견본으로)을 만든다 |
| 과제 설정 찾기 (검사 스크립트·시안 도구 공통) | 대상 저장소(git)의 `git config project.config`, 없으면 그 저장소 옆 `../docs/project.toml`이다. 못 찾으면 찾아본 경로를 오류 메시지에 보인다. 저장소 밖에서 돌리면 설정을 못 찾아 `bundle.py --asset`은 exit 2, `size_check.py`·`build-deck.js`는 "크기 비교 안 함"으로 exit 0이다(검사가 돈 것이 아님) |
| 검사 스크립트 돌리기 | `harness/checks/ac_ids.py`·`draft_gate.py`·`bundle.py`·`trace.py`·`stage_read.py`·`fixed_tag.sh`·`scenario_ctrl.py` 머리말의 사용법. `ac_ids.py --issue-only`는 verify 출력 없이 issue만 검사한다. `scenario_ctrl.py <시나리오 파일>...`은 1단계 QA 시나리오를 쓴 뒤 돌린다. 입력은 UTF-8 Markdown 파일이고, 머리에 `#` 열(파일 안에서 겹치지 않는 정수)과 `기대 결과` 열이 있는 표만 본다. 기대 결과 칸 첫머리에 표지 `[없음]`(같은 칸에 `대조: #<행>`)·`[양성]`·`[base]`·`[없음 아님]` 중 하나를 단다([F-PL-06](../F-PL-06.md) 9.1). `--issue-only`의 issue 형식: 완료 조건 첫 표의 열이 `AC ID`·`이 저장소의 증거`·`확인 방법`이고 증거 칸 값은 `테스트`·`구동 측정`·`QA 시나리오`를 ` + `로 이은 것이며(메모는 ` — ` 뒤), `AC ID 검사: 해당 없음 — <이유>` 줄은 테스트 AC가 0개일 때만 둔다([F-PL-03](../F-PL-03.md) 10.2). Draft 게이트는 같은 `project` 판의 원장 템플릿(스키마 블록)을 읽는다 |
| 화면 QA 도구 돌리기 | 준비(Python Playwright, 설치된 Chrome)는 [README 준비 4번](../../../../README.md#새-과제에-붙이기)을 따른다. 실행자가 `tools/screen-qa/screen_qa.py`의 하위 명령 `first-screen`·`combos`·`observe`를 돌린다(인자는 `--help`와 [화면 QA 3·4절](../../../../milestone/screen-qa.md#3-첫-화면)). `first-screen`은 `--out`·`--url`과 함께 `--overlay <그 앱의 오류 오버레이 CSS 선택자>`가 필수다(없으면 exit 2, 선택자는 QA 시나리오 `### 로그인`·첫 화면 행에 적은 것). 관찰 줄은 표준 출력으로 나오니 실행자가 받아 실행 폴더(`<workspace>/.runs/<slug>/…`)에 남기고, 도구가 `--out`에 만드는 파일은 PNG·`combos.txt`·`errors.raw.txt`(오류 메시지 원문, 판정 묶음에 넣지 않음)다. 시험 관리자 로그인이 필요하면 환경 변수 `SCREEN_QA_USER`·`SCREEN_QA_PASSWORD`로만 넘긴다(값은 어디에도 적지 않음). 기본은 헤드리스이고, 허용 주소는 로컬 루프백뿐이다 |
| 흐름 밖 짧은 경로 쓰기 | 워크 패키지 밖에서 마스터가 연 구현 저장소 MR마다 [짧은 경로](../../../../milestone/short-path.md) 1~6을 따른다. 마지막 6번의 게이트 `draft_gate.py --short-path`(명령은 그 절)가 exit 0이어야 Draft를 푼다. `project` 폴더에서 돌리고 과제 설정(또는 `--host`·`--ledgers-in`)이 있어야 한다. hotfix는 merge 뒤 사후 QA를 같은 게이트로 확인한다 |
| 원장 쓰기 전 검사 | `draft_gate.py --ledger-file`(명령과 `--issue` 사용은 [draft-gate.md](../../../../milestone/draft-gate.md))이 exit 0일 때만 원장에 쓴다. `project` 폴더에서 돌리고, `--issue`로 주는 저장소 issue 본문 파일은 첫 줄에 `<저장소 이름>#<번호>`가 있어야 한다(없으면 exit 2). GitLab 없이 돌고, 실패하면 줄마다 고칠 칸이 나온다 |
| 계획 도구 돌리기 | `python3 tools/plan/plan.py [--config <project.toml>] <하위 명령> …`(Python 3.11 이상, 표준 라이브러리). **어디서 돌리나:** 과제 설정은 지금 폴더가 든 git 저장소의 `git config project.config`, 없으면 그 저장소 옆 `../docs/project.toml`에서 찾는다. 이 행의 명령은 `project` 폴더 안에서 돌리는 꼴이다(하네스를 건 저장소라 설정을 찾는다). [계획 규칙](../../../../milestone/plan.md)은 `check`·`diff`를 workspace 루트 기준 `project/tools/plan/plan.py`로 적고 나머지는 `plan.py`로만 적는다. workspace 루트에서 `gitlab`·`pm-link`·`takeover`를 돌리면 아래처럼 `--config`가 필요하다. workspace 루트처럼 git 저장소가 아닌 곳에서는 지금 폴더 옆을 찾아 `과제 설정 없음`(exit 2)이 나오므로 `--config <문서 저장소>/project.toml`을 준다. 하위 명령: `check <파일> [--draft] [--base <직전 판>]`(검사, `--draft`는 컨펌 문구 없는 초안, `--base`는 직전 판과 비교), `diff [<옛 판>] <새 판>`(변경 목록, 하나면 판 0부터), `gitlab plan`·`gitlab apply`(mode 필수. `apply`의 `--approved "<사용자 문구>"`는 날짜·닫기 승인, `--token-item`은 쓰기 토큰 키체인 항목, 둘 다 `--today`로 기준 날짜를 바꿈. [F-PL-16](../F-PL-16.md) 3.3·3.4), `pm-link`(`--login-user`·`--login-item`은 `user.toml` 값 대신, `--wait-seconds`는 PM 동기화 기다림. [F-PL-17](../F-PL-17.md)), `takeover <slug>`([F-PL-18](../F-PL-18.md)). 언제 무엇을 돌리는지는 [계획 규칙](../../../../milestone/plan.md). `gitlab`·`pm-link`·`takeover`는 문서 저장소 로컬 clone의 `origin/<기본 branch>` 판을 읽으므로 먼저 `git fetch`한다(그 판에 계획 파일이 있어야 함). GitLab 쓰기(`gitlab apply`)는 마스터만, 봇 토큰 항목이 있으면 그 호출에만 준다. **견본:** 계획 파일 견본은 [milestone/templates/plan.toml](../../../../milestone/templates/plan.toml), 형식은 [계획 파일 계약](../../../contracts/plan.md). 테스트 fixture `tools/plan/tests/fixtures/a.toml`·`b.toml`은 서로 다른 두 계획이라 이어진 판이 아니다(`check b --base a`는 exit 1이 정상) |
| WBS 엑셀 만들기 | `project` 폴더에서 `uvx --with openpyxl==3.1.5 python tools/wbs/wbs.py build --plan <계획 파일> --layout <WBS 틀> --rows <활동 행> --out <출력 폴더> [--previous <이전 xlsx>] [--drop <key>]… [--base-date YYYY-MM-DD]`. openpyxl이 시스템 Python에 없으면 `uvx` 없이 `python3`로는 `ModuleNotFoundError`(exit 1). 입력 형식(WBS 틀 `layout_format`, 활동 행 `rows_format`)과 옵션 뜻(`--drop`은 보존 못 한 행의 사람 기록을 버림, `--base-date`는 기준 날짜)은 [F-PL-15](../F-PL-15.md) 2절·3.6이 원본이고, 합성 견본은 `tools/wbs/tests/fixtures/`(`a-layout.toml`·`a-rows.toml` 등)에 있다. 출력은 `--out` 폴더에 `wbs-v<계획 판>-r<회차>.xlsx`로 새로 생기고 있는 이름은 건너뛴다(덮지 않음). 활동 행 목록과 만든 xlsx는 과제 입력·산출물이라 저장소에 커밋하지 않는다. 수식 값 확인과 `tools/wbs` 테스트에는 LibreOffice(`soffice`)가 필요하다 |
| 판 고정 | 회고 승인 뒤 `project` commit에 태그를 달고 그 이름을 `[plugin] fixed_tag`에 적는다(견본 주석). 0단계 첫머리에 과제 저장소(또는 workspace 루트)에서 `bash <Plugin clone>/harness/checks/fixed_tag.sh`(#69: Plugin clone은 스크립트 위치에서, 과제 설정은 지금 폴더의 `git config project.config`, 없으면 `docs/project.toml`)를 돌린다(Python 3.11 이상). 사용법은 [`fixed_tag.sh` 머리말](../../../../harness/checks/fixed_tag.sh) |
| 읽는 양 검사 | Plugin 규칙 파일을 바꾸면 마스터가 `stage_read.py --root <project 폴더>`를 돌린다. 컨텍스트·파일 → 개념 대조는 `harness/stage_read.toml`, 개념의 원본은 `STRUCTURE.md`. 단계 파일 머리 `함께 읽음` 줄이나 `rules/`·`council/roles/` 파일을 바꾸면 `.toml`도 함께 고친다 |
| 하네스 설치·해제 | 새 과제는 `/project:init`이 건다. 저장소를 더했거나 다시 걸 때는 `harness/install.py`에 `project.toml` 경로를 넘긴다. 해제는 `--remove`, 사용법은 `--help`. 걸 때 저장소 로컬 `core.hooksPath`에 다른 값이 있으면 `project.previousHooksPath`에 한 번 남기고(두 번 걸어도 처음 값 유지), 해제 때 그 값으로 되돌리고 저장 키를 지운다. 원래 값이 없었으면 걸려 있는 동안 저장 키 값이 `null`이고("원래 값 없음" 표지), 해제 뒤 `core.hooksPath` 키도 없다. **해제는 `[workspace] repos`의 저장소 전체를 돈다.** 저장 키가 없는 저장소(아직 하네스를 안 건 저장소, 0.10.0 전에 건 저장소)는 지금 로컬 `core.hooksPath`를 지운다. 그 저장소가 원래 쓰던 자기 hook 경로가 있었다면 그것도 지워지므로, 하네스를 걸지 않은 저장소를 `repos`에 더한 채 해제하지 않는다. 전역 git 설정은 읽지도 바꾸지도 않는다. git 설정을 못 쓴 저장소는 `실패:` 줄, 끝에 exit 1. 알고 두는 한계: 0.10.0 전에 건 저장소를 다른 Plugin 사본으로 다시 걸면 예전 사본의 하네스 경로가 이전 값으로 남아 해제 뒤 그 경로로 돌아간다. 예전 사본에서 먼저 `--remove`한다 |
| CI 연결 | [ci/mr-body.yml](../../../../ci/mr-body.yml) 머리말: include, 변수 `PROJECT_PLUGIN_PATH`·`PROJECT_PLUGIN_REF`·`PROJECT_CI_RUNNER_TAG`, Maintainer 준비 3가지 |
| 비밀값 | 이 저장소에는 없다. CI는 GitLab이 주는 `CI_JOB_TOKEN`만 쓴다. Draft 게이트는 마스터의 glab 로그인(`[git] host`)을 쓴다. 봇 토큰은 키체인에만 있고 마스터가 쓰기 명령 하나마다 꺼낸다(파일·본문·로그·보고에 쓰지 않음) |
| 검증 | 과제 설정 [project.toml](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/project.toml) `[verify]`의 project 항목(lint `harness`·`tools` + `harness/tests` 단위 테스트, 폴더가 있으면 `tools/plan/tests`(표준 라이브러리)와 `tools/wbs/tests`(`uvx --offline --with openpyxl==3.1.5`, LibreOffice 필요). harness 테스트: `test_bundle.py`, `test_trace.py`, `test_draft_gate.py`, `test_stage_read.py`, `test_fixed_tag.py`, `test_scenario_ctrl.py`, `test_mockup.py`, `test_bugfix_38.py`, `test_f_pl_24.py`(초기 셋팅, 가짜 glab·임시 workspace), `test_f_pl_25.py`(하네스 설치 보존·복원) 등). lint는 uv와 ruff 0.17.5 캐시가 필요하다(`--offline`. 처음이면 온라인에서 `uvx ruff@0.17.5 --version`). 규칙 문서의 반영 확인은 [F-PL-01-qa](../F-PL-01-qa.md)의 문서 대조(부록 A·H)와 [F-PL-02-qa](../F-PL-02-qa.md)(분량 `wc -m`, 규칙 ID 목록 대조)다. 규칙을 옮기거나 지우면 [F-PL-02-rules](../F-PL-02-rules.md)의 행을 같이 고친다 |
| 격리 자료 묶음 만들기 | 마스터가 `bundle.py --out <새 폴더>`에 `--rule`·`--file`·`--asset`(시안 장면 PNG, 필요하면)·`--limit-approved`(필요하면)를 넘긴다. 사용법과 exit는 [`bundle.py` 머리말](../../../../harness/checks/bundle.py), 무엇을 넣을지는 [council/isolation.md](../../../../council/isolation.md) 표. **새 폴더는 위쪽 경로 어디에도 `.claude`·`CLAUDE.md`·`AGENTS.md` 같은 지시 파일이 없는 곳**이어야 한다. 홈 아래는 대개 걸리므로 `/private/tmp` 같은 홈 밖을 쓴다. 제목에 공백이 있으면 따옴표로 감싼다(`--rule "<파일>#<제목>"`) |
| 추적표·단위 테스트 행 만들기 | `trace.py build`(추적표. `--out <문서>`로 표지 사이를 고치고 `--out <문서> --check`로 대조한다. `--out` 없이 `--check`만 쓰면 exit 2)와 `trace.py unit-tests`(단위 테스트 행). 입력과 exit는 [`trace.py` 머리말](../../../../harness/checks/trace.py). `unit-tests`의 `[verify]` 링크는 스크립트가 만들지 않으므로 문서에 붙일 때 손으로 더한다 |
| 시안 PNG·PPT 만들기 | 디자이너가 시안 버전 폴더에서 `shoot.py [--raw] <버전 폴더>`로 PNG를, `build-deck.js <버전 폴더>`로 PPT를 뽑는다(끝에서 `size_check.py`가 크기를 견줌). 쓰는 법은 [tools/mockup/README.md](../../../../tools/mockup/README.md). 줄이기에 Pillow가 필요하고 없으면 줄이지 않고 안내만 한다. 크기 확인은 `python3`(3.11 이상, `tomllib`)가 필요하다. 설치(`pip install`, `npm install`을 어디서 하는지, Playwright 브라우저)는 [tools/mockup/README.md](../../../../tools/mockup/README.md) "준비"를 따른다. `size_check.py` exit: 설정·`max_file_mb`가 없거나 0이면 0("크기 비교 안 함"), 넘으면 1, 파일·설정을 못 읽음·TOML 오류·값이 숫자가 아님·대상이 폴더·Python 3.11 미만이면 2 |
| 봇 토큰 넣기 (선택, macOS) | 앞단계부터 순서대로 한다. ① GitLab에서 그룹(또는 대상 저장소 모두)에 봇 계정을 Developer(30)로 둔다(그룹 액세스 토큰이면 만들 때 역할을 Developer로 고른다). ② 토큰 범위는 `api`다(glab에 필요). 이 과제 봇 토큰은 범위 `api`·`read_repository`·`write_repository`, 그룹 권한 30으로 확인했다(2026-11-20, 봇 토큰 `GET personal_access_tokens/self`·`projects/:id`). 봇 토큰으로 실제 push가 되는지는 `미확인`. ③ 만료일을 정해 둔다(만료되면 `glab api`가 401이고 마일스톤 중간이면 쓰기가 멈춘다). ④ 키체인에 항목을 넣는다: [README "새 과제에 붙이기" 5번](../../../../README.md#새-과제에-붙이기). **별도 터미널 앱**에서 넣고(Claude Code `!`에는 TTY가 없어 빈 값이 저장됨), 항목 이름만 `~/.config/project/user.toml`의 `agent_token_item`에 적는다. 확인은 값 없이 접두사 일치(1/0)와 길이만 본다. ⑤ 0단계에서 마스터가 `glab api user`와 `access_level` 30 이하 등을 읽어 확인한다([F-PL-10 3.2](../F-PL-10.md#32-0단계-확인과-기록)). 쓰는 법은 [Git 절차 6절](../../../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명) |
| 통합 테스트 | 개발을 마친 뒤 사용자가 `/project:integration-test`로 직접 부른다. 범위·SHA를 확인하고 실행자가 띄워 시험한 뒤 결과를 문서 issue·MR로 올린다 |

자주 나는 문제:

| 증상 | 원인 | 할 일 |
| --- | --- | --- |
| 커밋이나 검사가 `과제 설정을 찾지 못함 (찾아본 경로: …)`으로 막힘 | 그 저장소에 `project.config`가 없고 `../docs/project.toml`도 없음(메시지의 경로가 찾아본 곳) | `harness/install.py`로 다시 건다. 설정 파일이 깨졌으면 `과제 설정을 읽을 수 없음 (경로: 사유)`로 나오니 그 파일을 고친다 |
| 커밋이 `[harness] ...`로 막힘 (branch, 신원, 파일, 메시지) | 하네스 검사에 걸림 | 메시지의 사유를 고친다. `--no-verify`로 우회하지 않는다([AGENTS.md](../../../../AGENTS.md) 원칙 1) |
| `install.py`가 `건너뜀: ... (git 저장소 아님)` | `[workspace] repos`의 폴더가 workspace에 없거나 git 저장소가 아님 | 그 저장소를 clone한 뒤 다시 돌린다 |
| MR 파이프라인 잡이 pending에 머묾 | runner가 태그 없는 잡을 받지 않음 | `PROJECT_CI_RUNNER_TAG`를 준다 |
| 줄이 있는데 검사가 실패하고 메시지 끝에 `CI 변수는 MR 설명 앞 2700자만 담습니다` 안내 | 설명이 길어 CI 변수가 잘렸고, 줄이 앞 2700자 밖에 있음 | 줄을 설명 첫머리로 옮긴다 |
| 줄이 있는데 `[mr-body] ... 줄이 없습니다`로 실패 | 줄이 코드 블록, HTML 주석, 인용(`>`) 안에 있어 검사에서 빠짐 | 줄을 그 밖으로 꺼낸다 |
| 잡이 `[mr-body] PROJECT_PLUGIN_PATH가 없습니다`로 끝남 (exit 2) | 구현 저장소 CI 변수 `PROJECT_PLUGIN_PATH`를 주지 않음 | `ci/mr-body.yml` 머리말대로 변수를 준다 |
| 잡이 이 저장소 clone에서 실패 | 이 저장소의 Job token permissions에 구현 저장소를 허용하지 않음 | Maintainer가 `ci/mr-body.yml` 머리말의 준비를 한다 |
| MR 설명을 고쳤는데 검사가 그대로 실패 | 이전 잡 Retry는 옛 설명을 검사함 | MR 화면에서 새 파이프라인을 돌린다 |
| `영역 산출물: 갱신 필요 — #21`이 실패 | 맨 `#21`은 구현 저장소 issue로 읽힘 | 문서 저장소까지 적는다(예: `doc#21`) |
| 격리 호출 결과에 `격리 깨짐` | 하위 에이전트가 자료 묶음 밖 경로를 보거나, 파일 도구를 경로 인자 없이 부름 | 새 자료 묶음으로 한 번 다시 부른다. 대조에서 빼는 도구는 툴 표 "호출 기록 위치" 칸에 적힌 것뿐이다 |
| 격리 호출에 작업 폴더 경로나 MCP 지시문이 보임 | 툴이 시작 때 넣는 것이라 막지 못함 | 정상이다. 툴 표 "못 막음" 칸 |
| 옛 링크(`milestone/README.md#draft-게이트`, `#병렬`, `stages/8-9-close.md#영역-산출물`, `council/isolation.md#툴-확인-시험` 등)가 없는 절을 가리킴 | F-PL-02·F-PL-12에서 규칙을 단계 파일·주제 파일로 옮겼고, "옮긴 절" 표는 F-PL-12에서 지웠다 | `milestone/draft-gate.md`, `parallel.md`, `deliverables.md`, `council/tool-check.md` 등 같은 제목의 파일을 찾는다. 단계 파일 목록은 `milestone/README.md` "단계 파일" 표 |
| `[ac-ids] 입력 오류: verify 출력: 결과 줄이 없습니다` | 테스트마다 결과 줄을 찍지 않거나 lint 실패로 테스트가 안 돎 | 러너를 `-v`(Playwright `list`)로, lint부터 고친다 |
| `uvx --offline`이 "network was disabled"로 실패 | ruff 0.17.5 캐시 없음, 또는 openpyxl 3.1.5 캐시 없음(`tools/wbs` 테스트) | 검증 행의 명령으로 받아 둔다. openpyxl은 온라인에서 `uvx --with openpyxl==3.1.5 python -c 'import openpyxl'` |
| `tools/wbs` 테스트가 `soffice is required …`로 실패 | LibreOffice가 없음 | LibreOffice를 설치해 `soffice`가 PATH에 있게 한다 |
| 계획 도구가 `기본 branch 판 없음 refs/remotes/origin/<branch>` | 문서 저장소 로컬 clone에 원격 기본 branch를 받지 않음 | 문서 저장소에서 `git fetch origin`을 한다 |
| `[ac-ids] 입력 오류: issue: 테스트 AC가 0개입니다` | 테스트 AC가 없는 issue에 해당 없음 줄이 없음 | 마스터가 issue에 `AC ID 검사: 해당 없음 — <이유>` 줄을 둔다 |
| `[draft-gate] 입력 오류:` `ledger_repo를 채우세요` / `glab을 찾지 못했습니다` / `glab 호출 실패` | 설정 없음, glab 없음·미로그인·권한 없음 | 채우거나 `glab auth login --hostname <[git] host>` |
| `[draft-gate]`가 `(G14)`·`(G15)`로 실패 | 문서 저장소에 첫 문서 MR이 없거나 두 번째 문서 MR(라벨 `deliverables`)이 하나가 아니거나 Draft가 아니거나, 첫 문서 MR이 더 늦게 만들어짐 | 메시지의 마일스톤 이름을 문서 MR에 걸고 라벨을 확인한다. 만든 순서는 바꿀 수 없으므로 사용자에게 올린다 |
| `draft_gate.py --short-path`가 `(S1)`~`(S5)`로 실패 (exit 1) | 블록이 없거나 줄 형식·시나리오 댓글 시각(첫 커밋·push보다 늦음)·판정 head·MR head 파이프라인이 success 아님·코드 리뷰 head·QA 판정이 맞지 않음 | 메시지 끝 번호의 줄을 고친다. head가 바뀌었으면 Draft로 돌리고 실행부터 다시 한다 |
| `draft_gate.py --short-path`가 exit 2 | 입력·조회 오류: 원장이 걸린 MR(`워크 패키지 MR — --short-path를 쓰지 않습니다`), merge됐는데 `hotfix` 라벨이 없음, MR 설명에 `Closes #<n>` 없음, source branch push 이벤트 없음, 문서 저장소 MR, 과제 설정이나 `--host`·`--ledgers-in` 없음 | 메시지대로 입력을 고친다. 원장이 걸린 MR이면 짧은 경로가 아니라 워크 패키지로 진행한다 |
| `[draft-gate]` 판정에서 issue 완료 조건 표 오류 뒤에 `흡수한 issue면 Closes에서 빼고 merge 뒤 닫습니다 (2단계)`가 붙음 | MR `Closes`에 흡수한 옛 issue(완료 조건 표 없음)가 들어 있음 | 새 issue 본문 `## 실행`에 `흡수: <저장소 이름>#<번호>`를 적고, MR의 `Closes`에는 새 issue만 넣는다. 흡수한 issue는 merge 뒤 마스터가 닫는다 |
| `screen_qa.py first-screen`이 exit 1 | 오버레이, 콘솔·예외, 허용 밖 HTTP 오류 중 하나가 있거나 로그인 실패 | `오류 …` 줄의 번호와 자리를 보고 마스터가 `errors.raw.txt`를 본다. 제품 결함이면 bugfix issue를 연다 |
| `screen_qa.py`가 exit 2 | 입력(시나리오 절·기준 줄·환경 변수 없음), 구동, 화면 이동 오류. 해당 항목은 미확인 | 메시지대로 시나리오·환경 변수를 고치고 다시 돌린다 |
| `screen_qa.py combos`가 상한 초과로 exit 1 | 같은 `기준:` 화면 절의 조합이 쌍 전부로도 64를 넘음 | 사용자에게 올려 조합을 줄인다 |
| `bundle.py --file`이 UTF-8이 아닌 파일을 받음 | 바이트 그대로 복사되고 크기는 바이트로 적힘(분류 `파일(UTF-8 아님)`). 글자 수 상한에는 안 셈 | 안내다 |
| `[draft-gate] 이 MR 행이 갈음입니다 ... --clone` | 쌓인 MR이라 조상 관계를 잼 | 로컬 clone을 fetch하고 `--clone`을 준다 |
| 단계 규칙이 분량 예산을 넘음 | 규칙을 더하다 단계 하나에 읽는 양이 마스터 상한([분량 예산](../../../../milestone/README.md))을 넘음 | 그 변경에서 사용자 승인(예외)을 받고 문구를 기록하거나, 함께 읽음 파일을 줄인다 |
| `bundle.py`가 위쪽 지시 파일 때문에 멈춤 | 새 폴더나 위쪽 경로에 `CLAUDE.md`, `AGENTS.md` 같은 지시 파일이나 `.claude/`가 있음 | 그런 파일이 없는 위치에 새 폴더를 만든다 |
| `bundle.py`가 규칙 사본 합이 12,000자를 넘는다고 멈춤 | 넣은 규칙 사본이 많음 | 필요한 절만 `--rule <파일>#<제목 글자>`로 넣거나 사용자 승인 문구를 받아 `--limit-approved`로 준다 |
| `[draft-gate] 일감 표 <행>행: 상태 칸은 … 중 하나입니다 (…) (원장 스키마)` | 원장 일감 표 `상태` 칸이 스키마 블록 값 밖 | 메시지의 허용 값으로 고친다 |
| `[draft-gate] … (원장 스키마)`에 `블록이 없습니다`·`줄이 없습니다`·`게이트 동작 값 … 과 다릅니다` | 원장 `원장 형식:` 번호의 스키마 블록이 템플릿에 없거나, 템플릿 블록이 깨짐 | 원장 형식 번호와 `project` 판을 맞춘다. 템플릿 값을 바꿨으면 형식 번호를 올리고 블록을 더한다(옛 블록은 고치지 않음) |
| `판 고정: 다름 <태그>` / `태그 없음 <태그>` | Plugin clone HEAD가 고정한 태그가 아니거나, 그 태그를 받지 않음 | `git -C <Plugin clone> fetch --tags` 뒤 태그로 맞추거나, 고정을 바꿀지 사용자가 정한다 |
| `판 고정: 설치판 어긋남 <태그>` | Claude Code에 설치된 `project` plugin의 `skills`·`agents`가 태그 판과 다름 | Claude Code에서 plugin을 갱신하고 세션을 다시 연 뒤 다시 돌린다 |
| `판 고정: 설정 못 읽음 …` | `project.toml`을 못 찾거나 깨짐, 또는 `~/.claude/plugins/installed_plugins.json`이 깨짐 | workspace 루트에서 돌렸는지, 두 파일을 확인한다 |
| `[stage-read]` exit 1 `빠진 것`·`안 쓰는 것`·`중복`·`개념 없음`·`예외 필요` | 컨텍스트에 개념의 원본 파일이 빠졌거나, 개념이 안 겹치는 파일·40자 이상 같은 줄이 있거나, `rules/`·`council/roles/` 파일이 `stage_read.toml` `[files]`에 개념 없이 있거나(`개념 없음`), 분량이 예산을 넘음 | `함께 읽음` 줄·`stage_read.toml`(`[files]` 포함)을 고친다. 분량은 나누기 → 중복 줄이기 → 사용자 승인 문구를 `--limit-approved`로 |
| `[stage-read]` exit 2 (`없는 파일`, 표·설정 형식) | 목록의 파일이 없거나 `stage_read.toml` [contexts]와 단계 파일 표가 다르거나, README 분량 예산 줄·`STRUCTURE.md` 개념 표 형식이 틀림 | 메시지의 파일·행을 고친다 |
| `[ac-ids] 입력 오류: … AC ID 칸은 백틱으로 감싼 AC ID 하나 또는 … 형식 F-<영역>-<번호>-AC<n> …` | issue 완료 조건 표의 AC ID 칸 형식이 틀림 | 메시지의 형식(백틱으로 감싼 `F-<영역>-<번호>-AC<n>`)으로 고친다 |
| `[trace] 요구사항 정의서 없음`, `[trace] 형식 밖 원장 무시: <파일>` | 요구사항 정의서가 아직 없거나 형식 1 원장을 넘김 | 안내다. 요구사항 칸은 `-`이고 exit 0이다 |
| `scenario_ctrl.py`가 `[없음]` 행을 걸러 냄 | 대조 행 번호가 없거나, 가리킨 행이 `[양성]`·`[base]`가 아님 | 기대 결과 칸에 `대조: #<행>`을 적고 가리킨 행에 표지를 단다. "없음" 관찰이 아니면 `[없음 아님]` |
| `ac_ids.py --issue-only`가 exit 2 | issue 완료 조건 표 형식이 틀림, 테스트 AC가 0개인데 `AC ID 검사: 해당 없음 — <이유>` 줄이 없거나 이유가 없음, 테스트 AC가 있는데 그 줄이 있음, 또는 `--verify-log`를 함께 줌 | 메시지대로 issue를 고친다. `--verify-log`는 빼고 돌린다. 형식은 위 "검사 스크립트 돌리기" 행 |
| 시안 PPT를 만든 직후 `size_check.py`가 exit 1 | PPT가 `[data] max_file_mb`를 넘음 | 화면 수나 PNG를 줄여 다시 만든다 |
| 시안 PPT를 만든 직후 `size_check.py`가 exit 2 | 파일·`project.toml`을 못 읽음, TOML 오류, 대상이 폴더, `max_file_mb`가 숫자가 아님, 또는 Python이 3.11 미만(`tomllib` 없음) | 사유 한 줄대로 고친다. 설정이 아예 없으면 exit 0("크기 비교 안 함")이라 이 줄이 나오지 않는다 |
| 키체인에서 꺼낸 토큰이 비어 GitLab 쓰기가 멈춤 | Claude Code `!`로 `security add-generic-password`를 돌려 빈 값이 저장됨 | `security add-generic-password`에 `-U`를 붙여 별도 터미널 앱에서 다시 넣는다(같은 이름이 있으면 `-U` 없이는 "already exists"로 실패하고, `-U`는 빈 항목을 덮어쓴다. 2026-11-20 macOS에서 확인) |
| push가 `멈춤: 토큰 없음·https 아님·push 실패`로 끝남 | 원격이 https가 아니거나 토큰이 비었음 | 원격 주소 형태와 토큰을 확인한다. 저장소·전역 git 설정은 바꾸지 않는다 |

## 변경 이력

| 날짜 | 변경 | 고친 절 | MR |
| --- | --- | --- | --- |
| 2026-12-09 | plugin 갱신 구별: 매니페스트 0.12.0(#69·ADR-021 판) | 2 | project#72 |
| 2026-12-07 | plugin 갱신 구별: 매니페스트 0.11.0 | 2 | project!54 (판정 head e410250) |
| 2026-12-07 | F-PL-24 행의 원격 쓰기·커밋 문장을 F-PL-26으로 넘기고 F-PL-26 행(호스트 자동 판정, 승인 값 하나, `--check`, branch 이름 검사)을 더함. 상태·예외(셋팅 도구 exit 2·1 줄 바꿈, 호스트 미확인, 쓰기 계획·승인 값, 보호 403, 작업 트리 정리, `--check` exit 3, branch 이름, Python 실행기), 운영자 새 과제에 붙이기·초기 셋팅 돌리기(두 회차, 커밋은 도구가 함)·plugin 갱신(기존 과제 적용 순서) | 기준, 1, 2 | project!51 (판정 head 301dde2) |
| 2026-12-02 | 산출물 리뷰 r1 반영: 새 과제 사전 준비(문서 git 저장소·`repos`·Python 3.11), 커밋할 파일은 첫 보고에서, 회차별 `건너뜀`·`다름`, 사람 몫 `[plan]`·`identity` 줄, 승인 원문은 첫 실행에도 나옴, exit 0·1 설명 바로잡음(남는 파일·라벨, 일부 실패, `실패 새 project.toml 확인` 뒤 끝남), 해제 범위와 `null` 표지, 라벨 검색 첫 페이지 한계 | 1, 2 | project!49, !50 (판정 head 29059d4, !49는 갈음) |
| 2026-12-02 | F-PL-24·25 기능 행(새 과제 초기 셋팅, `install.py` 결함·매니페스트 판)과 상태·예외 6행(셋팅 도구 exit 2·1, `다름`, GitLab 미확인, 승인 원문, `install.py` 실패), 운영자 새 과제에 붙이기(README 1~4)·초기 셋팅 돌리기·하네스 설치·해제(이전 hook 경로 보존·복원)·설정·검증 테스트, plugin 갱신 구별 파일·매니페스트 0.10.0, README 번호(화면 도구 4번, 봇 토큰 5번) | 기준, 1, 2 | project!49, !50 (판정 head 29059d4, !49는 갈음) |
| 2026-12-01 | F-PL-20~23 기능 행(화면 QA 직접 조작, 흐름 밖 짧은 경로, 원장 쓰기 전 검사·문서 MR 시점, 분량 줄이기), 운영자 화면 QA 도구·짧은 경로·원장 쓰기 전 검사 행, 과제 설정 못 찾을 때 메시지, 환경 제약 판정, 흡수한 issue, 새 worktree 주체(실행자가 만들고 지움), merge 전 Draft 해제 대상, 플러그인 갱신 구별 파일·매니페스트 버전 0.8.0, 자주 나는 문제(과제 설정 메시지, G14·G15, S1~S5와 exit 2, 흡수 안내, `screen_qa.py` exit 1·2·조합 상한, 비UTF-8 `--file`) | 기준, 1, 2 | project!45, !46, !47, !48 (판정 head 2dc8a3d) |
| 2026-11-29 | F-PL-14~19 기능 행(계획 파일·계획 스킬, WBS 엑셀 도구, GitLab 반영, PM 연결, 0단계 받아 쓰기, 보이는 낱말 "워크 패키지")과 상태·예외, 운영자 설정 `[plan]`·PM 로그인 항목, 계획 도구·WBS 돌리기, 검증에 `tools/plan`·`tools/wbs` 테스트, 자주 나는 문제 3행 | 기준, 1, 2 | project!39~!43 (판정 head 029aa8a, !40은 39e1eb8) |
| 2026-11-24 | plugin-retro-promotions "더한 것" 표(A5 사슬, `--issue-only`, `--asset`, QA 시나리오 표지, 일정·날짜 고정, 비용 상한, 새 worktree·프로세스, 디자이너·워크스루, 색 보존·PPT 크기 확인, 패널 장면 대조), 기능 행 보충, 상태·예외 6행, 운영자 검사 스크립트·격리 묶음·설정·검증·시안 PNG·PPT 행, 자주 나는 문제 4행, 리뷰 r1 반영(설정 찾기, 시나리오·issue 입력 형식, 크기 확인 exit, 강제 장치 14행) | 기준, 1, 2 | project!35, project!36, project!37 (판정 head 806f382, 69e388a, 8c03bb7) |
| 2026-11-21 | F-PL-11~13 기능 행과 "더한 것" 표, 상태·예외(원장 스키마, G7, 판 고정, 2~7단계 멈춤), 운영자 설정 새 키(`[docs] observations`, `[plugin] fixed_tag`), 판 고정·읽는 양 검사 행, plugin 갱신 구별 파일, 검증 테스트 목록, 자주 나는 문제(옛 링크, 원장 스키마, 판 고정, `stage_read`, AC ID 형식). 옮긴 규칙 파일로 링크 고침 | 기준, 1, 2 | project!31~!34 (판정 head a86f80a) |
| 2026-11-20 | 옛 deliverables.md에서 옮김. 기능 표와 상태·예외는 1절로, 띄우기와 운영은 2절로 옮기고 F-PL-07~10, F-PL-03 개정분(격리 묶음 만들기, 일감 표 값 검사), 봇 토큰·키체인, 구현자 관점, 통합 테스트, 0단계 brief 선행을 더함 | 기준, 1, 2 | project!28, project!29, project!30 (판정 head 0dd6191, 879b5f1, 7d5a1e9) |
