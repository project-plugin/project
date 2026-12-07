# 안건서: Agent Plugin 연동 프로젝트 관리 대시보드

- 날짜: 2026-11-15
- 관련 마일스톤·issue: 마일스톤 0단계 안건 검토 (slug 미정, 컨펌 뒤 정함)

## 안건

`project` Plugin(마일스톤·회의체·하네스)으로 진행하는 개발 과정을 사람이 한눈에 보고 승인할 수 있는 프로젝트 관리 대시보드를 새 저장소로 만들려고 한다. 사용자 요청 원문은 `request.md`다. 사용자는 정리된 요구 중 "이상한 건 걸러 들으라"고 했고, 핵심은 "우리가 쓰는 plugin의 마일스톤과 연동되어 현황을 보고 싶다"이다. 이번 회의는 구현이 아니라 구조와 첫 버전 범위를 정한다.

## 결정 질문

1. **연동 구조:** 진행 상태의 원천(source of truth)과 작업 실행 주체를 어디에 두는가? 예: (가) Plugin이 이미 남기는 GitLab·파일을 원천으로 두고 대시보드는 그것을 읽고 사람 승인 등 일부만 되돌려 쓴다 / (나) 대시보드 DB가 원천이고 Plugin이 API로 상태를 보고한다 / (다) 대시보드 서버가 에이전트를 직접(헤드리스로) 실행한다 / 조합이나 다른 안. 요청의 "양방향 연동"을 어디까지 할지 포함.
2. **기반과 기술 스택:** 기존 `project-management` 앱을 확장 / 포크 / 새 앱(그 UI 키트·토큰만 차용) / 다른 안 중 무엇으로 하고, FE·BE·DB·실시간 갱신 방식은 무엇으로 하는가? 여러 과제 재사용(플랫폼 공통 + 과제 데이터 분리) 요구를 어떻게 만족하는가?
3. **첫 버전 범위와 순서:** 요청 1~8 중 첫 버전에 넣을 것과 뒤로 미룰 것, 빼야 할 것은? 사용자의 "상위 마일스톤"(일정 단계)과 Plugin의 "마일스톤"(기능 작업 단위)을 어떤 관계로 둘지, 사람 승인 지점, 이 대시보드 개발 자체를 Plugin의 첫 마일스톤으로 돌릴지 포함.

## 범위

- 다루는 것: 연동 구조, 기반·스택, 데이터 원천과 분리, 첫 버전 범위·순서, 승인 지점, 리스크
- 다루지 않는 것: 화면 상세 정의·시안(1단계 설계에서 톤앤매너 → 화면 흐름 → 화면 정의 → 시안), API 필드 단위 명세, 코드 구현, Plugin 변경(사용자 승인 전 금지)

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 요청 원문 | `docs/meetings/2026-11-15-agent-pm-dashboard/request.md` | 전원 |
| 확인한 사실(출처 포함 조회 결과) | `docs/meetings/2026-11-15-agent-pm-dashboard/facts.md` | 전원 |
| Plugin 원본 | `project/README.md`, `project/AGENTS.md`, `project/milestone/README.md`, `project/milestone/templates/`, `project/council/README.md`, `project/skills/*/SKILL.md`, `project/agents/*.md`, `project/rules/git-workflow.md`, `project/harness/` | 전원 |
| 과제 설정 예 | `docs/project.toml`, `docs/operations/git-workflow.md` | 테크 리드, BE |
| 기존 앱 | `D:\Project\moduops\project-management` (README, AGENTS.md, server/, src/, docs/) | 전원 |
| 디자인 토큰 | `C:\Users\d4r6j\AppData\Local\Temp\claude\41f2e0deb2a291be\30bb6bd7-bdbf-4b17-9080-196171fb266b\scratchpad\tokens.css` (modu-platform-ui dev) | 테크 리드 |

## 단계와 구성

- 단계: L3 회의 — 새 저장소·새 구성 요소를 두고, 연동 구조·기반·스택에 대안이 여럿 열려 있다. 사용자가 여러 Agent 설계 회의를 명시적으로 요청했다.
- 예상 비용: 1단계 4회 호출 + 반박(논리 쟁점 있을 때 관련 멤버만, 최대 2라운드) + 이견 확인

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2·L3 상시 | high 상단 (fable, high) — 마스터(opus)와 다른 모델 |
| 테크 리드 | 연동 구조, 저장소 경계, 재사용 구조, 기반 선택 | high (opus, xhigh) |
| BE | 상태 동기화, 이벤트·큐, DB·데이터 분리, GitLab 연동, 인증 | mid 상단 (opus, medium) |
| 기획 | 첫 버전 범위, 상위 마일스톤과 Plugin 마일스톤 관계, 승인 흐름, 요구 걸러내기 | mid 상단 (opus, medium) |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| FE | FE 기반은 회사 디자인 시스템(React·토큰, facts D1·D2·C8)이 크게 정한다. 스택 비교는 테크 리드가 맡고, 화면은 1단계 설계에서 FE 리뷰로 다룬다 |
| 인프라 | 배포는 기존 앱 패턴(facts C7)이 있다. 테크 리드가 리스크로 다루고, 운영 배포 결정 때 부른다 |
| QA | 1단계에서 AC·QA 시나리오를 쓸 때 부른다 |
| AI 모델러, 도메인 전문가 | ML·현장 도메인 안건이 아니다 |
