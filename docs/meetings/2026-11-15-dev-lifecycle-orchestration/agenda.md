# 안건서: Master AI 주도 개발 생명주기 — 현재 플러그인 구조 검토와 재설계

- 날짜: 2026-11-15
- 관련 마일스톤·issue: 없음 (작업 방식 자체에 대한 0단계 검토). 사용자 요청 원문은 같은 폴더의 [request.md](request.md)다.

## 안건

사용자의 목표는 **Master AI가 소프트웨어 개발 전체 생명주기를 오케스트레이션하고, 인간은 주요 의사결정과 승인에만 개입하는 자동화된 개발 프로세스**다. 사용자가 생각나는 대로 나열한 흐름(설계·아키텍처 검토 → 마일스톤·기능 이슈 → 문서 체계 → 구현·검증 자동화 → 실제 환경 QA → 최종 승인·merge → 인간 개입 최소화)은 확정된 순서가 아니다. 소프트웨어 엔지니어링 관점에서 가장 적절한 순서와 구조로 재설계해야 한다.

현재 `project/` 저장소에는 이 목표를 향한 플러그인이 있다: 헌법, 회의체(역할 10개), 마일스톤 절차(0 안건 검토 → 1 설계 → 2 원장 작성 → 3 병렬 구현 → 4 검수 → 5 MR → 6 구동·검증 → 7 merge 전 QA → 8 merge → 9 회고), 템플릿(기록·기능 원장·설계 v0·기능 명세), 에이전트(`council-member`, `implementer`), 스킬(`milestone`, `council`, `ui-mockup`), git hook 하네스, 모델 등급 설정. 사용자는 이것을 "1단계 설계, 2단계 구현"으로 나눠 만들었다. 이 구조가 목표를 충족하는지 **한 흐름으로** 검토하고, 부족하면 기존 구조를 최대한 재사용하는 개선안을 낸다.

**이번 회의는 설계 검토다. 구현하거나 파일을 바꾸지 않는다.**

## 결정 질문

1. **현재 플러그인은 목표를 충족하는가?** 충족 / 조건부 충족(조건 명시) / 부족(무엇이 빠졌는가). 재사용할 것, 고칠 것, 새로 만들 것을 구분한다. 역할·에이전트별 책임이 겹치거나 비는 곳을 짚는다.
2. **목표 프로세스는 어떤 구조여야 하는가?** 다음 항목마다 권장안과 그 근거를 낸다.
   - (a) 단계 순서와 단계별 진입·종료 조건
   - (b) Master AI와 하위 에이전트 사이의 작업 분배와 결과 회수 (분해, 배정, 보고 형식, 상태 보관 위치)
   - (c) Human-readable / Agent-readable 문서 체계: 공통 원본 또는 동기화 방식, 디렉터리 구조. `design`을 중심으로 기능 정의·아키텍처·ADR·마일스톤·이슈·테스트가 연결되는 구조
   - (d) 설계 → 마일스톤 → 기능 이슈 → 구현 → 검증 → QA → merge의 추적성, 설계 변경 시 전파 방법
   - (e) 병렬 처리(의존성, 같은 코드 영역 동시 수정 방지), 실패 복구, 재작업, 무한 루프 방지, 재시도·비용·토큰·시간 통제
3. **인간 승인 정책은 어떠해야 하는가?** 인간이 반드시 승인할 지점, 에이전트 교차 검증으로 대체할 수 있는 지점, 마일스톤·이슈 생성 때 인간 검토 범위, 에이전트 사이 충돌·반복 실패 때 Master의 결정 규칙, push·MR 생성·merge 같은 Git 작업의 자동화 수준.

## 범위

- 다루는 것: `project/` 플러그인 전체(헌법, 회의체, 마일스톤, 템플릿, 에이전트, 스킬, 하네스, 모델 설정), 그것이 과제 문서(`docs/`)와 연결되는 방식, 위 결정 질문의 권장안
- 다루지 않는 것: 현우산업 과제의 설계·계약 내용 자체(LDI 모델 판정 기준 등), 특정 기술 스택 선택(ax-server·ax-ui 스택), 실제 구현·파일 변경

## 원본 자료

경로는 모두 절대 경로다. 멤버는 읽기만 한다. `node_modules`는 읽지 않는다.

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 사용자 요청 원문 | `D:\Project\hyunwoo\docs\meetings\2026-11-15-dev-lifecycle-orchestration\request.md` | 전원 |
| 헌법과 플러그인 구성 | `D:\Project\hyunwoo\project\AGENTS.md`, `README.md`, `.claude-plugin\`, `.codex-plugin\` | 전원 |
| 마일스톤 절차와 템플릿 | `D:\Project\hyunwoo\project\milestone\README.md`, `milestone\templates\` | 전원 |
| 스킬 | `D:\Project\hyunwoo\project\skills\*\SKILL.md` | 전원 |
| 에이전트 | `D:\Project\hyunwoo\project\agents\council-member.md`, `implementer.md` | 전원 |
| 회의체 | `D:\Project\hyunwoo\project\council\README.md`, `meeting.md`, `models.md`, `roles\`, `templates\` | 기획, 테크 리드, 반론자 |
| 리뷰어·QA 역할 | `D:\Project\hyunwoo\project\council\roles\reviewer.md`, `qa.md` | BE, QA |
| Git 절차 | `D:\Project\hyunwoo\project\rules\git-workflow.md` | 전원 |
| 하네스 | `D:\Project\hyunwoo\project\harness\` | 테크 리드, BE, 반론자 |
| 사용자 모델 설정 | `C:\Users\d4r6j\.config\project\models.toml` | 기획, 테크 리드, 반론자 |
| 과제 설정과 문서 체계 (사용 예) | `D:\Project\hyunwoo\docs\project.toml`, `docs\README.md`, `docs\SITEMAP.md`, `docs\design\README.md` | 전원 |
| 설계·계약 예시 (문서 형식 판단용, 내용은 범위 밖) | `D:\Project\hyunwoo\docs\design\ax-model\ldi-overview.md`, `ldi-head-af-trend.md`, `D:\Project\hyunwoo\docs\contracts\ldi-model-output.md` | 테크 리드, BE, QA, 반론자 |
| 과제 제약사항 | `D:\Project\hyunwoo\docs\constraints\project-constraints.md` | 기획, 반론자 |

## 단계와 구성

- 단계: L2 — 조건 1(작업 방식 설계 문서 변경 가능성), 조건 2(되돌리기 어려운 프로세스 구조 결정), 조건 3(project·docs·구현 저장소 전체에 걸침), 조건 5(사용자 요청)
- 마스터: Opus 5.5 / high (사용자 결정: 첫 마일스톤까지 Opus로 비용 측정)
- 예상 비용: 독립 의견 5회 + 반박·확인 4~8회. 약 150만 토큰. 5명이라 사용자 확인을 받았다(2026-11-15, "추천으로 진행").

| 참석 역할 | 부른 이유 (사용자가 요청한 관점) | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2 상시. 검토 역할이라 마스터와 다른 모델 | high 상단 (Fable 5.2 / high) |
| 테크 리드 | 아키텍처 리뷰 담당: 구조, 저장소 경계, 문서·추적성 구조, 병렬·충돌 방지 | high 하단 (Opus 5.5 / xhigh) |
| 기획 | 설계 담당: 목표·범위·우선순위, 프로세스의 가치, 인간 승인 범위와 병목 | mid (Sonnet 5.5 / medium) |
| BE | 구현 담당: 명단에 "구현 담당" 역할이 없어 가장 가까운 BE가 **구현 에이전트 관점**으로 참여. 이슈를 받아 구현·재작업하는 쪽의 병목과 제약 | mid 상단 (Opus 5.5 / medium) |
| QA | QA·검증 담당: 완료 조건·검증 기준의 측정 가능성, 실제 환경 QA, 회귀, 반려 루프 | mid (Sonnet 5.5 / medium) |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| AI 모델러 | 과제 모델 내용을 다루지 않는다 |
| FE | 화면 스택이 미정이고, 화면 QA는 QA가 본다 |
| 인프라 | Git 자동화 수준·비용 통제는 테크 리드·기획·반론자가 본다. 실행 환경 구축은 범위 밖이다 |
| 도메인 전문가 | 현우산업 도메인 사실을 다루지 않는다 |
