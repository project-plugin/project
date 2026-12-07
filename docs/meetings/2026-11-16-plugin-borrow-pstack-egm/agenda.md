# 안건서: 외부 플러그인 비교에서 나온 project Plugin 검증 장치 반영

- 날짜: 2026-11-16
- 관련 마일스톤·issue: 마일스톤 `plugin-borrow-pstack-egm` 0단계(후보 slug). 설계 요청서 [docs/briefs/2026-11-16-plugin-borrow-pstack-egm.md](../../briefs/2026-11-16-plugin-borrow-pstack-egm.md)

## 안건

project Plugin(`repo/project`, dev `a71f741`)에 요청서 4절 R2~R7을 반영하는 방법을 정한다. 대상은 실행자 대조 시험 근거(R2), 반론자 지적의 재현 근거와 버린 지적 목록(R3), 재확인 종료 판정(R4), 규칙과 강제 장치 짝짓기(R5), 구현자의 리뷰 지적 응답 분류(R6), council-member 맥락 격리와 "실행 안 됨" 표시(R7)다.

사용자가 이미 정한 제약(요청서 R4·R6·R8·R9):
- 사람 컨펌·승인 지점을 줄이지 않는다. 승인 축소는 다루지 않는다.
- 리뷰 blocker·major 수정 상한은 지금처럼 2회다.
- 사람 개입을 늘리는 장치(지적을 사용자에게 넘김)는 넣고, 운영하면서 줄인다.
- 토큰·비용 최적화는 이번 범위가 아니다.

## 결정 질문

1. R3: 반론자(읽기 전용) 지적의 "재현 근거"를 무엇으로 인정하고 누가 만드는가? 근거가 없는 지적은 어떻게 처리하고, 버린 지적 목록은 어디에 남겨 사람이 보게 하는가? (예: 실행 근거만 / `파일:줄` 같은 정적 근거도 / 심각도별로 다르게, runner 짝 / 반론자 권한 변경 / 마스터)
2. R4·R6: 재확인 종료 판정(깨끗한 라운드면 끝, 결론 난 지적은 다시 열지 않음, 고친 지적이 다시 나오면 다시 엶, churn이면 사용자)과 지적 응답 분류(반박 / 사용자에게 넘김 / 고침 / 기록만)를 어느 검토에 적용하고(L2 검증, L3 반박, 마일스톤 1단계 설계 리뷰, 4단계 코드 리뷰, 영역 산출물 리뷰), 어느 문서에 두는가? 응답하는 쪽은 누구인가(구현자, 마스터, 작성 에이전트)?
3. R2·R5·R7: 규칙과 강제 장치 짝짓기, 맥락 격리, "실행 안 됨" 표시를 어떤 형태로 둘 것인가? 특히 툴 중립 규칙(`AGENTS.md`, `council/`)과 Claude Code 전용 설정(`agents/*.md` frontmatter 등)의 경계는 어디인가?

## 범위

- 다루는 것: R2~R7 반영 방법(위치, 형태, 주체, 적용 대상)
- 다루지 않는 것: 승인 축소, 리뷰·QA 상한 수치 변경, 토큰·비용 최적화, project-flow 앱, 과제 문서

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 설계 요청서 (0절 원문, 3절 현재 상황, 4절 요구. 5절 제안은 작성 에이전트 의견이라 사용자 안이 아님) | `docs/briefs/2026-11-16-plugin-borrow-pstack-egm.md` | 전원 |
| 작업 헌법 | `project/AGENTS.md` | 전원 |
| 회의체·회의 절차·역할 | `project/council/README.md`, `project/council/meeting.md`, `project/council/roles/` | 전원 |
| 마일스톤 절차 (1·4·6·7단계, 회차, 승격 대기) | `project/milestone/README.md` | 전원 |
| 에이전트 정의 | `project/agents/council-member.md`, `implementer.md`, `runner.md` | 전원 |
| 엔지니어링 원칙 (심각도 6절, 판단 9절) | `project/rules/engineering-principles.md` | 테크 리드, 반론자 |
| 하네스 | `project/harness/` | 테크 리드 |
| M1 기록 (리뷰 지적 수, QA 쪽 오류, 측정 누락, 회고) | `docs/plans/kimsj-2026-11-15-project-flow-m1.md` | 전원 |
| pstack 원문 (`skills/interrogate`, `skills/poteto-mode/SKILL.md`, `skills/correct`, `docs/guide/06-verify-and-ship.md`, `docs/harness/claude-code.md`) | 스크래치 clone `ext/cursor-plugins/pstack/` | 전원 |
| EGM 원문 (`skills/egm-review-loop`, `skills/egm-resolve`, `agents/synthesizer.md`, `docs/claude.md`, `docs/harnesses.md`) | 스크래치 clone `ext/egm/` | 전원 |
| 확인 사실: Claude Code 2.1.325, council-member 시험 호출 결과 | 이 안건서 아래 "확인 사실" | 전원 |

## 확인 사실

- 이 PC의 Claude Code 버전: 2.1.325 (2026-11-16 `claude --version`). EGM `docs/claude.md`는 `omitClaudeMd`에 2.1.271 이상이 필요하다고 적었다.
- council-member 시험 호출(CLAUDE.md 로드 여부, 2026-11-16, Haiku, 마스터 작업 폴더 `repo/project`, 자기 보고): CLAUDE.md·AGENTS.md에서 온 블록은 **없음**("작업 헌법"·"hyunwoo 문서 작업 안내"·"현우산업 문서 작업 지도" 모두 아니오). 사용자 **auto-memory(`MEMORY.md`, 과제 합의 4줄)는 들어 있음**. 자기 보고 1회이고 작업 폴더가 `repo/docs`(CLAUDE.md 있음)일 때는 시험하지 않았다.

## 단계와 구성

- 단계: L3 회의 — 새로 정할 것(지적 응답 분류 신설, 반론자 출력 의미 변경, 재확인 종료 판정 신설)이 있고, 사용자는 항목과 제약만 정했으며 반영 방법은 열려 있어 대안이 둘 이상이다(council/README.md 판단 신호 L3).
- 예상 비용: 독립 의견 3회, 반박은 논리 쟁점이 있을 때 관련 멤버만 최대 2라운드, 이견 확인 0~2회

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2·L3 상시 | high (Fable high) |
| 테크 리드 | 규칙·역할·에이전트 구조, 툴 중립 경계, 하네스(R5·R7) | high (Opus xhigh) |
| QA | 검증·판정 흐름, 재현 근거와 "실행 안 됨"(R2·R3·R7), 측정 | high (Opus xhigh) |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| 기획 | 범위와 우선순위는 사용자가 정했다 |
| BE·FE·인프라·AI 모델러·도메인 전문가·데이터 도메인·데이터 분석 | 제품 코드·데이터를 바꾸지 않는다 |
| 리뷰어 | 4단계 코드 리뷰 역할. 이번 변경의 영향은 QA와 테크 리드가 본다 |
