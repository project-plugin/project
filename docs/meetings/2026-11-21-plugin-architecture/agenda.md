# 안건서: Plugin 구조 잡기 — 구조, 진행 방식, 품질·뼈대·UX

- 날짜: 2026-11-21
- 관련 마일스톤·issue: 마일스톤 후보 `plugin-architecture`, 요청서 `docs/briefs/2026-11-21-plugin-architecture.md`, 입력 자료 project#34(회고 승격 8건)

## 안건

Plugin(작업 방식 저장소 `project`)은 초안에서 출발해, Plugin으로 Plugin을 고치고 시험 과제(project-flow)로 시험하며 다듬어 왔습니다. 사용자는 이 과정에서 규칙·검사가 경우마다 덧붙어 Plugin이 "구조를 세우는 도구"가 아니라 "땜빵 도구"가 되어 간다고 봅니다. 이번 일의 목적은 Plugin의 구조를 잡는 것입니다. 그 안에서 진행 방식(단계·스킬, 사람 개입, Plugin을 고치는 주기), 품질, 제품 아키텍처 뼈대, UX/UI 보강을 한 번에 다룹니다(요청서 R1~R10). UX/UI 보강은 사용자가 이번 범위에 넣기로 정했습니다(R10).

## 결정 질문

1. **Plugin 구조:** Plugin을 무엇으로 구조화합니까(핵심 개념, 계층, 불변 조건, 확장 지점 등 무엇을 둘지와 어디에 적을지)? 새 규칙·검사가 경우마다 늘어나지 않게 하는 장치는 무엇입니까(헌법 원칙 6 "증류"·회고 승격·강제 장치 표를 어떻게 바꿀지)?
2. **진행 방식:** 단계(0~9)와 스킬을 어떻게 묶습니까(요청서 R5: 안건·설계는 스킬, 원장~QA 한 번에, 회고는 merge 뒤 후처리)? 2~7을 한 번에 돌릴 때 멈추는 조건과 사람 지점, 그리고 Plugin을 고치는 주기(R8: 설계 → 판 고정 → 시험·관찰 → 분류해 한 번에 고침)는 어떻게 정합니까?
3. **품질·뼈대·UX:** 품질(R6), 제품 아키텍처 뼈대(R7), UX/UI 보강(R9·R10)을 1번 구조의 어디에 어떻게 붙입니까? 각각 누가, 어느 단계에서, 무엇으로 확인합니까?

## 범위

- 다루는 것: 위 결정 질문. 이번 마일스톤에서 할 일의 범위와 순서
- 다루지 않는 것: project-flow 기능 개발(판 고정 뒤 시험 마일스톤에서), 원본 디자인 시스템(`modu-platform-ui`) 수정, 과제 고유 값을 Plugin에 넣는 것

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 설계 요청서 | `docs/briefs/2026-11-21-plugin-architecture.md` | 전원 (반론자는 0·3·4절만) |
| 헌법, Plugin README(강제 장치 표) | `project/AGENTS.md`, `project/README.md` | 테크 리드, 기획, 반론자 |
| 마일스톤 공통 규칙·단계 파일·리뷰 처리 | `project/milestone/README.md`, `project/milestone/stages/*`, `project/milestone/review.md` | 테크 리드, 기획, QA |
| 엔지니어링 원칙 | `project/rules/engineering-principles.md` | 테크 리드, FE |
| Plugin 영역 설계 | `docs/design/project-plugin/README.md` (기능 명세 F-PL-01~10은 필요한 곳만) | 테크 리드, QA |
| 화면 쪽 규칙 | `project/skills/ui-mockup/SKILL.md`, `project/council/roles/frontend.md`, `project/templates/design-systems/moduops/`, `project/milestone/stages/1-design.md` "화면 설계" | FE, QA |
| 회고 승격 대기·관찰 | `.runs/plugin-architecture/ref/project-34.md`, `ref/plugin-feedback.md`, `project/milestone/backlog.md` | 기획, 테크 리드 |
| 직전 마일스톤 측정·비용 | `docs/plans/kimsj-2026-11-20-plugin-docs-roles.md` 측정·비용 절, `docs/plans/kimsj-2026-11-20-project-flow-m4.md` 비용 절 | 기획 |
| 사내 앱 참고(ModuOps project-management, 원본 디자인 시스템) | `.runs/plugin-architecture/ref/pm-*.md`, `ref/mpu-FigmaMake-Prompt_v3.md` | FE |
| 시험 과제 시안 | `docs/design/project-flow/mockups/` | FE |

## 단계와 구성

- 단계: L3 회의 — 새로 정할 것이 열려 있고 대안이 여럿입니다. Plugin 구조 신설, 단계·스킬 구조 변경, 헌법 원칙 변경 가능성, 회의체 역할 신설이 걸립니다. 사용자는 방향(R1~R10)을 정했지만 구체적인 안을 가져오지 않았습니다.
- 예상 비용: 독립 의견 5회, 반박이 있으면 관련 멤버만 최대 2라운드. 약 $12~20 `추정`

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L3 상시 | high (Opus 5.5 xhigh) — 격리 호출 |
| 테크 리드 | Plugin 구조(개념·계층·불변 조건), 하네스, 제품 아키텍처 뼈대 | high (Opus 5.5 xhigh) |
| 기획 | 범위·순서·비용, 진행 방식(사람 지점, 고치는 주기), 승격 방식 | mid (Sonnet 5.5 medium) |
| QA | 품질 축을 잴 수 있나, 실행 한 번에서 검증·멈춤 조건, 시험 계획 | mid (Sonnet 5.5 medium) |
| FE | UX/UI 보강(디자이너 역할 분리 대상), 시안·목업 스킬, 사용성 확인 | mid (Sonnet 5.5 medium) |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| BE | 서버·계약 변경 없음. 제품 뼈대는 테크 리드가 봄 |
| 인프라 | 배포·장비 변경 없음 |
| AI 모델러·도메인 전문가·데이터 도메인·데이터 분석 | 데이터·모델·공정 사실 없음 |
| 리뷰어 | 회의가 아니라 4단계 역할 |

## 데이터 규칙 요약 (전원에게)

- 고객 원본 데이터(xlsx·csv·parquet·hwp·hwpx·사진·영상)는 열지 않습니다. 이 안건에는 고객 데이터가 없습니다.
- Plugin(`project`)에는 과제 고유 값(저장소 주소, 계정, 고객사 이름, 데이터 경로, 도메인 용어)을 넣지 않는다는 헌법 규칙이 있습니다.
- 비밀값·토큰을 출력에 쓰지 않습니다. 사내 앱 화면 캡처에는 사람 이름이 보여 넘기지 않습니다.
