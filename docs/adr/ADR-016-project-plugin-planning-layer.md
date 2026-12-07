# ADR-016 계획 층을 0~9단계 밖 사용자 호출 스킬로 두고, 워크 패키지 = GitLab 그룹 마일스톤 = Plugin 실행 단위, 계획 상태는 계획 파일 한 곳

- 상태: `proposed`
- 날짜: 2026-11-28 / 결정: 사용자 (0단계 착수안 컨펌 2026-11-28 "응 컨펌!", 계획 변경 U1~U4 "상황 따라"·"안 만듦"·"둘로 나눔", accepted는 1단계 끝 승인) / 작성: 마스터(초안은 1단계 설계 작성자)
- 근거 자료: [0단계 리포트](../meetings/2026-11-28-planning-layer/report.md)(결정 질문 1~3, D1~D7, 착수안), [계획 변경 리포트](../meetings/2026-11-28-project-layer/report.md)(일반 구조, 세 겹, 분리 단계 규칙, 받아 쓰기 조건), [요청서](../briefs/2026-11-28-planning-layer.md) R1~R12, [기록](../plans/kimsj-2026-11-28-planning-layer.md) 0절
- 영향 받는 설계: [project Plugin 설계](../design/project-plugin/README.md) 0·2·3절, [F-PL-14](../design/project-plugin/F-PL-14.md)~[F-PL-19](../design/project-plugin/F-PL-19.md), [계획 파일 계약](../contracts/plan.md), [PM 연결 계약](../contracts/pm-link.md)(1단계 리뷰 r1로 신설), [schedule 계약](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/contracts/schedule.md)(키 더함, format 그대로), [ADR-006](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/77de2b0/adr/ADR-006-project-flow-schedule-source.md)(그대로, 같은 파일), [ADR-012](ADR-012-project-plugin-structure.md)(I7·K3·L2 문장 개정), [ADR-015](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/adr/ADR-015-project-management-two-layer-milestones.md)(그대로, 연결 API를 마스터가 부름)

## 맥락

- 사용자가 프로젝트 마일스톤(마스터 플랜)을 정하고, 그 사이를 워크 패키지로 나눠 하나씩 당겨 Plugin 0~9로 돌리려 한다(R1·R3·R5·R8). 날짜는 매번 바뀌고 덩어리가 더해지거나 빠진다(R7·R12).
- 확인한 사실: Plugin 실행 단위("마일스톤")는 GitLab 그룹 마일스톤·원장 issue·기록 `plans/`와 1:1이다(`project/milestone/README.md` 구조 절). 일정 값은 네 곳(WBS 엑셀, `schedule.toml`, 제약사항·위키, project-management DB)에 따로 있다(요청서 3절). project-management는 워크 패키지 → 프로젝트 마일스톤 연결 API(`PATCH /api/work-package-links/:gitlabMilestoneId`, [F-PM-06](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/design/project-management/F-PM-06.md) 3.3)와 10분 동기화(`server/gitlab-sync.mjs` `SYNC_INTERVAL_MS`, fork `e744956`)가 있다. project-flow 일정 파서는 schedule 파일의 모르는 키를 무시한다([schedule 계약](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/contracts/schedule.md) 2절).
- 지금 불변 조건 I7은 "상태는 원장 한 곳"이다(`project/STRUCTURE.md` `345b6ed`). 계획 층의 상태(워크 패키지 목록·날짜·판)는 원장이 생기기 전에 있으므로 이 문장에 붙을 곳이 없다.
- 사용자 원문 5: "꼭 현우 산업이 아니야 … 나만의 일반화된 구조". 과제 종류 값(단계 이름·산출물 코드)이 Plugin에 굳으면 안 된다.

## 결정

1. **세 층.** ① 마스터 플랜(사용자와 대화, 회의 없음) → ② 워크 패키지 분리(검토 단계는 [단계 고르기](../../council/README.md#단계-고르기) 규칙대로, 회의체를 쓰는 한 자리) → ③ 워크 패키지를 당겨 0~9. ①·②는 0~9 밖의 **사용자 호출 스킬**(`plan`)과 계획 도구이고, 0단계는 "있으면 받아 쓰기"만 더한다([F-PL-18](../design/project-plugin/F-PL-18.md)).
2. **단위.** 프로젝트 마일스톤 1 : N 워크 패키지. 워크 패키지 = GitLab 그룹 마일스톤(제목 = slug) = Plugin 실행 단위(원장·기록 하나). 원장·기록은 당긴 뒤에만 만든다.
3. **계획 상태는 계획 파일 한 곳.** 문서 저장소의 계획 파일(MR로만 바뀜, `version`·`history`로 판 이력, [계약](../contracts/plan.md))이 프로젝트 층의 상태다. 판단 근거는 분리 검토 기록과 ADR이다. 프로젝트 층에 원장을 새로 두지 않는다. WBS 엑셀·GitLab 날짜·project-management 손 마일스톤은 사본이다. hyunwoo는 기존 `schedule.toml`에 계획 키를 더해 원본을 한 파일로 둔다(format 1 그대로).
4. **"같은 질문을 두 번 안 연다."** 분리 때 검토한 질문은 0단계에서 다시 열지 않는다. 분리 때 안 보이던 새 결정만 그 질문만 다시 연다.
5. **일반 구조와 과제 값 분리.** `project/`에는 절차·계획 파일 스키마 견본·도구 엔진만 둔다. 시트·칸·단계 이름, 산출물 코드, 공통 구간 규칙은 입력(과제 값, 문서 저장소)이고, 산출물 코드·공통 구간은 계획 파일의 선택 칸이다. 과제 종류별 묶음(`project/templates/<묶음>/`)은 다음 마일스톤에서 정한다.
6. **바깥 쓰기.** GitLab 그룹 마일스톤은 "다음 프로젝트 마일스톤까지"만 미리 만든다(D3). 당기지 않은 것만 날짜를 바꾸거나 닫고(⚠ 승인), 당긴 것은 그 원장 계획 변경 표에 표시만 한다(D5). project-management 연결은 마스터가 기존 연결 API로, 계획 파일에 적힌 쌍만 쓴다(D1). 쓰는 주체는 마스터 하나(I4·I5 그대로).
7. **구조 문장 개정(ADR-012 대상).** I7을 "상태는 층마다 한 곳(계획 층 = 계획 파일, 워크 패키지 = 원장), 판정은 head SHA와 증거 링크로 거슬러 간다"로, K3을 "상태: 계획 파일, 원장, 기록"으로, L2를 "단계 0~9, 입구 스킬, 계획 스킬(0~9 밖)"로 고친다.

### 늘리기 전 3문

| 더하는 것 | ① 붙는 I·K | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| 계획 스킬·규칙 (`skills/plan`, `milestone/plan.md`) | K1, K3, I4 | 아니오. 0단계는 안건 하나를 받아 마일스톤 하나를 여는 절차라 여러 워크 패키지와 판 이력을 다루지 않는다 | 없음 — 새 층. 0단계에 계획 문장을 넣지 않고 받아 쓰기 한 절만 둔다 |
| 계획 파일 (계약·견본) | K3, I7, I1 | 일부. `schedule.toml`이 있어 그 파일에 키를 더한다(파일을 늘리지 않음) | 일정 원본 네 곳 → 한 곳(나머지는 사본) |
| 계획 도구 (`tools/plan/`: 검사·차이·GitLab 반영·PM 연결·받아 쓰기 판정) | K3, K5, I2, I5 | 아니오. 하네스 검사(`harness/checks/`)는 커밋·MR 판정용이고 바깥 쓰기를 하지 않는다 | 없음 — 손으로 하던 GitLab 생성·연결을 대신함 |
| WBS 도구 (`tools/wbs/`) | K3, I6, I2 | 아니오. 11/25 엑셀은 대화로 만들었고 반복 절차가 없다(요청서 3절 `추정`) | 없음 — 손 작업을 대신함 |
| I7·K3 문장 개정 | I7, K3 | 개정이 곧 "있는 것을 고친다" | 새 불변 조건·개념을 더하지 않음 |

## 검토한 대안

| 대안 | 장점 | 단점 | 고르지 않은 이유 |
| --- | --- | --- | --- |
| 계획을 0단계 안에 넣음 | 스킬이 늘지 않음 | 0단계가 여러 워크 패키지·판 이력을 다루게 되고, 분량 예산이 0단계 마스터 목록에 몰림 | 회의 4:0(0단계 리포트 결정 질문 1) |
| 일정 원본을 project-management에 (요청서 P4) | 사람이 입력하는 곳, 간트가 있음 | PM이 fork에만 있고(운영 반영 안 함) 이력이 Git에 없음 | 회의 4:0 반대 |
| 워크 패키지 → 프로젝트 마일스톤 연결을 GitLab 설명 한 줄로 (P3) | Plugin이 PM에 안 씀 | PM 동기화가 설명을 읽지 않아 PM 변경 필요, ADR-015 개정 | 회의 4:0 반대 |
| 연결을 서랍에서 손으로 (D1 ①) | PM 쓰기 경로 없음 | 워크 패키지마다 손이 듦 | 사용자 D1 "자동 연결까지" |
| 별도 계획 파일(`plan.toml`)을 두고 `schedule.toml`은 뽑는 사본 | 소비자가 섞이지 않음 | 일정 날짜가 두 파일에 있음(I1), 뽑기 도구가 하나 더 | 검토하지 않음(0단계 회의에서 다루지 않음, 1단계 작성자 판단): 같은 파일에 키를 더해도 project-flow가 무시함(schedule 계약 2절) |
| schedule 계약 `format`을 2로 올려 계획 키를 정식으로 | 형식 번호 하나 | project-flow가 `형식 버전 2`로 일정 행을 그리지 않음 → project-flow를 함께 고쳐야 함 | 검토하지 않음(0단계 회의에서 다루지 않음, 1단계 작성자 판단): 범위 밖(project-flow 저장소 변경 없음) |
| 새 불변 조건 I9 "계획 상태는 계획 파일" | I7을 건드리지 않음 | "상태는 한 곳"이 두 문장으로 갈림 | 검토하지 않음(0단계 회의에서 다루지 않음, 1단계 작성자 판단, 1단계 테크 리드 리뷰 r1이 타당하다고 봄): I7을 층마다로 고치는 것이 3문 ②(있는 것을 고침) |
| 분리 때 늘 L3 회의 | 회의 규칙 단순 | 확정 안·기간만 나눌 때도 비용 | 사용자 U1 "상황 따라" |

## 결과

- 좋아지는 것: 날짜가 바뀌면 계획 파일 MR 하나에서 WBS·GitLab이 같은 판으로 따라가고, PM은 연결이 없는 워크 패키지만 자동으로 잇는다(이미 이은 연결의 납품 변경은 merge 뒤 할 일 목록대로 사람이 서랍에서 고침, [F-PL-17](../design/project-plugin/F-PL-17.md) 3.2). 지난 판과의 차이가 `history`와 Git에 남는다. 0단계가 분리 때 정한 것을 다시 열지 않는다.
- 감수하는 것: project-flow 일정 화면에 프로젝트 마일스톤 마름모가 함께 나온다(파서·화면 코드 변경 없음, 마름모 수만 늚). 계획 키는 project-flow가 검사하지 않으므로 계획 키 형식은 계획 도구 검사로만 막힌다. 계획 파일이 64KiB를 넘으면 project-flow가 형식 오류를 낸다(계획 도구가 같은 상한을 검사). PM 연결에 사람 로그인 자격 증명이 필요하다([F-PL-17](../design/project-plugin/F-PL-17.md) 3.5). GitLab 마일스톤 닫기·날짜 변경은 되돌리기 어렵다(⚠ 승인).
- 기존 소비자 호환: project-flow `project_flow.schedule.parse`는 `format = 1`과 format 1 키만 읽고 나머지를 무시하므로 계획 키가 든 파일을 그대로 받는다. 이것을 합성 계획 파일로 잰다([F-PL-14](../design/project-plugin/F-PL-14.md) AC1). ADR-006(일정 원천 = 문서 저장소 파일 하나, 파일 API 읽기)은 바뀌지 않는다. 원장 형식 2와 그 읽는 쪽(project-flow `ledger.py`, `draft_gate.py`)은 바뀌지 않는다([F-PL-19](../design/project-plugin/F-PL-19.md) AC2).
- 되돌리는 비용: 중간. 계획 키와 스킬·도구는 지워도 project-flow·0~9가 그대로 돈다. 이미 만든 GitLab 그룹 마일스톤과 PM 연결 행은 남는다(닫거나 서랍에서 해제).
- 다시 볼 조건: 여러 워크 패키지를 동시에 돌리게 됨, WBS 활동 행을 PM 업무로 넣음(D2, 행 키 칸), 과제 종류별 묶음을 넣음(다음 마일스톤), project-flow가 계획 키를 읽어야 함(그때 format 2).
