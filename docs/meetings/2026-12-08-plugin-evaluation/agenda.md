# 안건서: project Plugin 평가 — 구성 방향, 분량, Plugin 자신의 변경 경로

- 날짜: 2026-12-08
- 관련 워크 패키지·issue: 없음 (Plugin 저장소에는 워크 패키지가 없음, `docs/README.md`). 요청서 [2026-12-08-plugin-evaluation.md](../../briefs/2026-12-08-plugin-evaluation.md)

## 안건

project Plugin(0.11.0)을 개발 workflow에서 많이 쓰는 다른 플러그인(pstack·EGM 포함)과 Claude Code 내장 스킬(`code-review`·`simplify`·`security-review`·`ship`·`steward` 등)에 견줘 평가한다. 비교는 실측 없이 기능 정의로 한다. 사용자는 처음에는 사내 팀원이고, 외부 공개 사용자도 포함된다. 사용자 사이에는 "필요한 것만 골라 쓰기"와 "하나로 처음부터 끝까지" 두 입장이 있다. 요청자는 Plugin이 덩어리만 커졌는지 우려한다. 크면 컨텍스트·토큰 비용이 늘고, 너무 줄이면 환각이 는다고 본다. Plugin의 원래 목적은 요청자가 편하려는 것이었다.

## 결정 질문

1. Plugin의 구성 방향은 무엇이어야 하는가? ① 지금처럼 하나로 처음부터 끝까지 ② 스킬을 떼어 필요한 것만 골라 쓰게 ③ 기본 흐름은 끝까지 두되 주요 스킬을 단독으로도 쓸 수 있게 ④ 그 밖
2. 규칙 분량을 어떻게 할 것인가? ① 지금 유지 ② 참고 자료 A(요청서 0절) 1·2단계처럼 주장을 분류해, 코드로 강제할 수 있는 것은 하네스·CI로 옮기고 산문을 줄임 ③ 그 밖. 줄인다면 어디까지 줄여도 되고, 줄였을 때 어떤 위험(환각·규칙 누락)이 생기는가
3. 워크 패키지가 없는 Plugin 자신의 변경에 검토를 어떻게 붙일 것인가? ① council + issue → MR로 충분 ② Plugin용 가벼운 절차를 새로 둠 ③ Plugin에도 워크 패키지를 다시 씀

**결정 질문 밖의 요청 (모든 멤버):** "그 밖의 우려" 표 아래에 **장단점·사용상 문제점** 표를 하나 더 낸다. 열은 `구분(장점/단점/사용상 문제점) | 비교 대상(외부 플러그인 이름 / 내장 스킬 이름 / 없음) | 사용자(사내 / 외부 / 둘 다) | 내용 | 근거(위치·인용)`이다. 근거를 못 대면 `추정`으로 표시한다.

## 범위

- 다루는 것: 비교 평가(기능 정의), 장단점, 사용상 문제점, 분량 판단, 구성 방향, Plugin 변경 경로
- 다루지 않는 것: 실측(토큰·품질을 실제로 돌려 재기), 참고 자료 A 3단계(블라인드 제거 평가) 실행, 규칙 수정 자체

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 요청서 발췌 (0~4·6·7절, 작성 에이전트 제안 5절 제외) | `.runs/plugin-evaluation/materials/brief-excerpt.md` | 전원 |
| 외부 플러그인 기능 정의 (조사 자료, 출처 URL 포함) | `.runs/plugin-evaluation/materials/plugin-facts.md` | 전원 |
| 내장 스킬 기능 정의 | `.runs/plugin-evaluation/materials/builtin-skills.md` | 전원 |
| 분량 측정 (`stage_read` 출력, 전체 글자 수) | `.runs/plugin-evaluation/materials/stage-read.md` | 전원 |
| 관찰 파일 (어긴 지시문 기록) | `docs/design/project-plugin/observations.md` | 전원 |
| Plugin 본체 | 저장소 전체 (`README.md`, `AGENTS.md`, `STRUCTURE.md`, `milestone/`, `council/`, `rules/`, `skills/`, `agents/`, `harness/`) | 테크 리드·기획 (직접 읽기). 반론자는 묶음 안 사본만 |
| 이전 비교 회의 | `docs/meetings/2026-11-16-plugin-borrow-pstack-egm/report.md` | 테크 리드·기획 |

## 단계와 구성

- 단계: L3 회의. 결정 질문 셋이 모두 열린 질문이고 대안이 둘 이상이다. 사용자가 만들어 온 안이 없다(council/README.md 판단 신호 L3).
- 예상 비용: 독립 의견 3회와 조사 1회. 반박이 나면 최대 2라운드를 더한다. 하위 에이전트 합계는 약 1~1.5M 토큰(`추정`, 이전 L3 0단계 기록 기준)이다.

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2·L3 상시. 격리 호출 | high (gpt-6.2-astra, codex, high) |
| 테크 리드 | 구조·분량·강제 장치(하네스 vs 지시문), Plugin 변경 경로 | high (claude-fable-5-2, high) |
| 기획 | 누구를 위한 것인가(사내·외부, 두 입장), 원래 목적 "편하려고"와 범위, 더 작게 낼 수 있나 | mid (claude-opus-5-5, medium) |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| QA | 이번 회의는 완료 조건을 정하지 않고, 실측도 범위 밖이다 |
| AI 모델러·데이터 도메인·데이터 분석·도메인 전문가 | 데이터·모델·공정 사실이 결론에 걸리지 않는다 |
| BE·FE·인프라 | 서버·화면·배포 구현을 다루지 않는다 |
