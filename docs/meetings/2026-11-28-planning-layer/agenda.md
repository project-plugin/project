# 안건서: 계획 층 — 마스터 플랜에서 WBS·워크 패키지까지

- 날짜: 2026-11-28
- 관련 마일스톤·issue: 없음(0단계). 요청서 [briefs/2026-11-28-planning-layer.md](../../briefs/2026-11-28-planning-layer.md)

## 안건

사용자가 마스터 플랜(프로젝트 마일스톤 덩어리와 날짜)과 사업계획서·필요 문서를 주면 WBS 엑셀과 project-management 일정이 나오고, 마일스톤 사이에 워크 패키지(= GitLab 그룹 마일스톤)가 만들어져 연결되고, 사용자가 워크 패키지를 기간에 맞게 하나씩 당겨 Plugin(0~9단계)으로 돌리는 흐름을 어떻게 만들지 정한다. 날짜·과제 기간은 자주 바뀌고 마일스톤이 더해지거나 빠질 수 있으며, 그때마다 사용자 요청으로 갱신한다(요청서 R1~R12).

## 결정 질문

1. **단위와 구조:** 프로젝트 마일스톤 / 워크 패키지 / Plugin 실행 단위의 관계를 어떻게 두고, 계획 층(마스터 플랜 → WBS → 워크 패키지 → 갱신)을 Plugin 구조(단계·스킬·상태 위치) 어디에 붙이나? Plugin의 "마일스톤" 이름은 어디까지 바꾸나?
2. **원본과 연결:** 일정(마스터 플랜·WBS 계획)의 원본을 어디에 두고, 워크 패키지 ↔ 프로젝트 마일스톤 연결을 어떤 경로로 만들고 유지하나? 마스터 플랜이 바뀌면(날짜 이동·마일스톤 추가/삭제) 무엇이 어떤 순서로 갱신되나?
3. **WBS 생성과 이번 범위:** WBS 엑셀을 지금(2026-11-25 판)처럼 만드는 일에서 틀로 고정할 부분과 매번 판단할 부분은 무엇이고, 이번 작업에 무엇을 넣고 무엇을 다음으로 미루나(엑셀만 / project-management 입력 / 고객 양식 산출물 R9)?

## 범위

- 다루는 것: 위 세 질문. 요청서 4절 R1~R12.
- 다루지 않는 것: 고객 양식 산출물(TD2·TD4) 내보내기의 세부 설계, Plugin 승격 대기 6건, project#43 남은 2건, 실제 마스터 플랜 날짜 값.

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 요청서 0~4절·7절 (5절 제안은 반론자 제외) | `docs/briefs/2026-11-28-planning-layer.md` | 전원 (반론자는 0~4·6·7절) |
| WBS 엑셀 구조 추출 | `.runs/planning-layer/material/wbs-structure.md` | 전원 |
| 원하는 설계 문서 예 목차 | `.runs/planning-layer/material/deliverable-examples.md` | 기획, 테크 리드, 반론자 |
| 일정 계약·값 | `docs/contracts/schedule.md`, `docs/schedule.toml` | 전원 |
| project-management 설계 | `docs/design/project-management/README.md`, `F-PM-04.md`, `F-PM-06.md`, `docs/adr/ADR-014-…`, `ADR-015-…` | 테크 리드, BE, 반론자 |
| project-management 코드 | `project-management/server/gitlab-sync.mjs`, `gitlab-mapping.mjs`, `db.mjs`, `index.mjs` | BE, 테크 리드 |
| Plugin 구조 | `project/milestone/README.md`, `project/STRUCTURE.md`, `project/milestone/stages/0-intake.md` | 테크 리드, 반론자, 기획 |
| 제약사항·데이터 규칙 | `docs/constraints/project-constraints.md`, `docs/project.toml` `[data]` | 전원 |

## 단계와 구성

- 단계: L3 회의 — 새로 정할 것(Plugin 작업 단위·구조 변경, 일정 원본 위치, 워크 패키지 연결 경로)이 있고 각각 대안이 둘 이상이다. 사용자는 방향(R1~R12)을 줬지만 구조 안을 가져온 것은 아니다(요청서는 에이전트 작성).
- 예상 비용: 독립 의견 4회 + 쟁점 반박 최대 2라운드(관련 멤버만) + 이견 확인. 약 $15~25 `추정`.

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2·L3 상시 | high (Codex gpt-6.2-astra high, 격리 호출) |
| 테크 리드 | Plugin·project-management·GitLab 사이 경계, 구조 변경·ADR | high (Fable 5.2 high, 직접 읽기) |
| 기획 | 사용자 흐름(당겨 쓰기), 범위·우선순위, 감리 일정 영향 | mid (Opus 5.5 medium, 직접 읽기) |
| BE | project-management 동기화·연결·GitLab 마일스톤 생성/수정의 구현 가능성 | mid (Codex gpt-6.2-sol medium, 직접 읽기) |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| 도메인 전문가 | 공정 사실이 쟁점이 아님 |
| 데이터 도메인·데이터 분석·AI 모델러 | 데이터·모델 결과가 걸리지 않음 |
| QA | 완료 조건 측정은 1단계 QA 시나리오에서 봄 |
| FE | 화면 변경(간트 이름 겹침, 연결 표시)이 작고 결정 질문에 걸리지 않음 |
| 인프라 | 배포·환경 변경 없음 |
