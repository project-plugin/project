# 안건서: 프로젝트 층과 산출물(아키텍처 drawio·프로그램 설계서 pptx) 작성 순서·역할

- 날짜: 2026-11-28
- 관련 마일스톤·issue: planning-layer (원장 doc#80, 문서 issue doc#79). 0단계 착수안 컨펌 뒤 사용자가 범위 확대를 물어 연 회의

## 안건

사용자는 지금 Plugin(0~9단계, 단위 = 워크 패키지) 위에 프로젝트 층을 두려 한다: ① 마스터 플랜(프로젝트 마일스톤) ② 마일스톤을 워크 패키지로 분리 ③ 워크 패키지 안에서 워크(기능·이슈)를 만들어 지금 단계로 진행. 회의체는 ②에 쓰고 두 번 열지 않기를 원한다. 기본 템플릿(WBS 엑셀, 아키텍처 md+drawio, 프로그램 설계서 pptx)을 저장해 두고 Plugin을 쓰면서 하나씩 채우기를 원한다. drawio·pptx를 누가 쓰는지(역할), 회의체 인원, Codex·Fable 배정도 정해야 한다. 사용자 원문은 `user-requests-project-layer.md`.

## 결정 질문

1. **구조와 회의 횟수:** 프로젝트 층(마스터 플랜 → 워크 패키지 분리 → 일정 갱신)을 워크 패키지 층(0~9) 위에 어떻게 두나? 회의체를 프로젝트 층에서 한 번 열면 워크 패키지 0단계는 무엇으로 시작하고(받아 쓰는 조건), 어떤 경우에 다시 회의를 여나? 프로젝트 층의 기록(원장·기록 문서)은 무엇인가?
2. **산출물과 역할:** 템플릿 3종을 어디 두고(작업 방식 저장소 / 과제 문서), 어느 층·단계가 어느 칸을 채우나? 아키텍처 drawio와 프로그램 설계서 pptx는 누가 쓰나 — 새 역할이 필요한가, 필요하면 책임·입력·막을 범위와 맡을 모델(Codex / Fable / Opus 등)은? 사람이 PowerPoint에서 고친 파일과 다시 생성하는 것의 관계는?
3. **회의체 인원·모델 배정과 범위 나누기:** 프로젝트 층 회의의 적정 인원과 역할별 Codex·Fable·Opus 배정 원칙은? 이 일을 planning-layer 하나로 할지, 마일스톤 둘로 나눌지(비용·일정·검토 단위 기준)?

## 범위

- 다루는 것: 층 구조, 회의 횟수와 받아 쓰기 조건, 템플릿 위치와 채우는 시점, drawio·pptx 작성 주체와 역할, 회의체 인원, 모델·툴 배정, 마일스톤 나누기
- 다루지 않는 것: drawio·pptx 생성 도구의 구현 방법 세부, 현우 과제 내용(아키텍처 자체), 고객 원본 데이터, 이미 컨펌한 착수안의 D1~D7 결정 뒤집기(필요하면 우려로만)

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 사용자 원문·확인한 사실 | `.runs/planning-layer/material/user-requests-project-layer.md` | 전원 |
| WBS 작업 규칙 7개 | `.runs/planning-layer/material/wbs-20261128-lessons.md` | 전원 |
| 원하는 산출물 목차 | `.runs/planning-layer/material/deliverable-examples.md` | 전원 |
| 첫 회의 리포트·착수안 | `meetings/2026-11-28-planning-layer/report.md` | 전원 |
| 요청서 | `briefs/2026-11-28-planning-layer.md` | 기획·테크 리드·BE |
| 회의체 README (역할 표·인원·단계) | `project/council/README.md` | 전원 |
| 모델 등급·역할 배정 | `project/council/models.md`, `~/.config/project/models.toml`(사본) | 전원 |
| 디자이너·테크 리드 역할 | `project/council/roles/designer.md`, `tech-lead.md` | 전원 |
| 마일스톤 단계 개요 | `project/milestone/README.md` | 전원 |
| 영역 산출물 | `project/milestone/deliverables.md` | 전원 |
| 데이터 규칙 요약 | `.runs/planning-layer/material/data-rules.md` | 전원 |

## 단계와 구성

- 단계: L3 회의 — "어떻게 할까"이고 대안이 여럿(새 역할 / 기존 역할+도구 / 디자이너 확장 등), 역할 신설·구조 변경은 새로 정할 것. 사용자 안은 방향(1~4)뿐이라 L2가 아님
- 예상 비용: 독립 의견 4건 + 반박 0~2건 + 확인, `추정` $20~30

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2·L3 상시 | high, Codex gpt-6.2-astra high (격리) |
| 테크 리드 | 층 구조·저장소 경계·산출물 원본 위치 | high, Fable 5.2 high |
| 기획 | 사용자 흐름(마스터 플랜→워크 패키지→채우기), 범위·일정·비용 | mid, Opus 5.5 medium |
| BE | 생성 도구(drawio XML·pptx·xlsx) 구현 가능성, Codex 구현 모델 관점 | mid, Codex gpt-6.2-sol medium |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| 디자이너 | 회의 멤버가 아님(council README). PPT 출력 경험은 원본 자료(역할 파일)로 넘김 |
| QA | 측정 가능한 완료 조건은 1단계 설계 몫. 이번은 구조·역할 결정 |
| 도메인 전문가·데이터 도메인·데이터 분석·AI 모델러 | 공정·데이터·모델 결론이 걸리지 않음 |
| FE·인프라 | 화면·배포 변경 없음 |

## 회의 중 추가 (2026-11-28)

독립 의견 진행 중 사용자 원문 5가 도착했다(`user-requests-project-layer.md` 5). 프로젝트 층·템플릿·역할은 현우(공공 과제·감리) 전용이 아니라 게임 등 다른 종류의 프로젝트에도 쓰는 일반 구조여야 한다. 테크 리드·기획에게는 진행 중 전달했고, Codex 멤버(반론자·BE)는 1단계가 이미 시작돼 2단계 쟁점에서 반영한다.
