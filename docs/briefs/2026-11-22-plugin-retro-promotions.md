# 설계 요청서: Plugin 회고 승격 묶음 (project#39)

- 작성: 2026-11-22, 마스터(Opus 5.5)
- 넘기는 법: `/project:milestone docs/briefs/2026-11-22-plugin-retro-promotions.md`
- 과제 설정: `docs/project.toml`

## 0. 요청 원문

> project#39 Plugin 마일스톤 시작해

요구 항목의 원문은 [project#39](https://gitlab.am.micube.dev/kimsj/project/-/issues/39)입니다. 본문 표 4건은 plugin-architecture 회고(2026-11-21)에서 사용자가 고른 것입니다. 댓글 1(2건)은 project-flow-m5 0단계 L3 회의 후속이고, 댓글 2(7건)는 project-flow-m5 회고(2026-11-22)에서 사용자가 고른 것입니다.

고친 이력:
- 2026-11-22 마스터: L2 검증에서 원문(project-flow-m5 기록 9절)과 다르게 옮긴 R11(누적 추정·넘으면 멈춤)·R12(자기 PID만 kill)를 원문대로 고침. 관찰 파일 사실은 origin/dev 기준(project-flow-m5 4행)

## 1. 요약

지난 두 마일스톤 회고에서 사용자가 승격하기로 고른 Plugin 고칠 거리를 한 마일스톤에서 처리합니다. 항목은 12건입니다. 원래 13건이었는데 "Draft 게이트 A5 사슬"이 두 회고에 겹칩니다. 크게 네 갈래입니다.
- 검사 스크립트: draft_gate·ac_ids·bundle·QA 시나리오 대조 줄
- 에이전트 파일: designer 신설, runner·implementer 보강
- 단계 절차: 마일스톤 날짜, 비용 상한
- 시안 도구: shoot.py

## 2. 배경과 목표

- 배경: 같은 실수가 지시문만으로는 되풀이됐습니다. 마스터가 손으로 메운 곳도 관찰 파일에 남았습니다(`docs/design/project-plugin/observations.md` plugin-architecture·project-flow-m5 행).
- 최종 목표: 아래 R1~R12가 모두 Plugin(`project` 저장소)에 반영되어, 다음 마일스톤부터 그 실수가 검사로 막히거나 절차로 정해져 있게 합니다.

## 3. 현재 상황

| 확인한 사실 | 출처 |
| --- | --- |
| Draft 게이트 A5는 자손 MR이 닫는 issue의 `depends_on`에 바로 위 조상만 있는지 봅니다. 사슬을 따라가지 않습니다 | `harness/checks/draft_gate.py:564-580` |
| 디자이너는 역할 파일만 있고 띄울 에이전트 파일이 없습니다(`agents/`에는 council-isolated·council-member·implementer·runner) | `council/roles/designer.md`, `agents/` |
| bundle.py 인자는 `--out`·`--rule`·`--file`·`--limit-approved`뿐입니다. 이미지 자료를 넣는 인자가 없습니다 | `harness/checks/bundle.py:241-244` |
| shoot.py는 PNG를 256색, 디더링 없이 줄입니다. 끄는 방법이 없습니다. 이유는 PPT 5MB 상한입니다 | `tools/mockup/shoot.py:9,32` |
| "없음" 관찰에 양성 대조를 요구하는 규칙은 문장으로만 있습니다. 시나리오의 `0` 기대 줄을 검사하는 스크립트는 없습니다 | `milestone/stages/6-7-verify.md:26`, `council/roles/qa.md:11` |
| 2단계 저장소 issue는 AC ID 형식을 4단계 `ac_ids.py`에서야 검사합니다 | `milestone/stages/2-ledger.md:9`, `harness/checks/ac_ids.py` |
| runner·implementer 에이전트 파일에 빌드 산출물을 새로 만들라는 줄도, pkill·killall 금지 줄도 없습니다 | `agents/runner.md`, `agents/implementer.md` (grep 0건) |
| 0단계는 "그룹 마일스톤을 만든다"고만 적혀 있습니다. 날짜 규칙이 없습니다 | `milestone/stages/0-intake.md:22`, `milestone/templates/milestone-ledger.md:4` |
| 비용은 착수안 "예상 비용"과 원장 칸에만 있습니다. 단계 경계에서 상한과 비교하는 절차가 없습니다 | `milestone/stages/0-intake.md:31`, `milestone/templates/milestone-ledger.md:35` |
| 판 고정은 `plugin-fixed-1`(`45d3195`)이고, origin/dev head와 같습니다 | `fixed_tag.sh` 결과 "같음" |

추정:
- `추정` "QA 장면 대조 서랍 내부 배치 축"은 격리 QA 판정의 화면 대조 기준(isolation 묶음·QA 시나리오 작성법)에 붙을 것으로 봅니다. 정확한 자리는 확인하지 못했습니다.

### 기존 문서와 다른 점

| 기존 문서 | 이번 요청 | 정리할 곳 |
| --- | --- | --- |
| `shoot.py`: 256색 줄이기는 PPT 5MB 상한 때문 | 색 보존 또는 끄기 | 5MB 상한을 어떻게 지킬지 함께 정해야 합니다 |

## 4. 요구

| ID | 요구 | 원문 근거 |
| --- | --- | --- |
| R1 | 디자이너 에이전트 파일. 시안 쓰기와 `shoot.py`·`build-deck.js` 실행 권한을 줍니다. 과업 워크스루는 다른 읽기 전용 에이전트가 합니다 | #39 표 1 |
| R2 | QA 시나리오 대조 줄 검사. `0` 기대 줄마다 양성·base 대조 줄이 있어야 합니다 | #39 표 2 |
| R3 | Draft 게이트 A5가 `depends_on` 사슬을 따라갑니다 | #39 표 3, 댓글 2 |
| R4 | 2단계에서 저장소 issue를 올리기 전에 AC ID 형식을 검사합니다 | #39 표 4 |
| R5 | 0단계에 그룹 마일스톤 `start_date`·`due_date`를 넣는 절차 | #39 댓글 1 항목 5 |
| R6 | `due_date` 고정 규칙. 0단계 값을 고정하고, 바뀐 날은 원장 계획 변경 표에 적습니다 | #39 댓글 1 항목 6 |
| R7 | `bundle.py --asset`. 장면 PNG를 격리 묶음에 넣습니다 | #39 댓글 2 |
| R8 | 시안 PNG를 줄일 때 색을 보존하거나 줄이기를 끕니다. PPT 5MB 상한 문제도 함께 풉니다 | #39 댓글 2 |
| R9 | 실행자는 head가 바뀐 뒤 빌드 산출물을 새로 만듭니다 | #39 댓글 2 |
| R10 | QA 장면 대조에 서랍 내부 배치 축을 둡니다 | #39 댓글 2 |
| R11 | 단계 경계마다 비용 상한을 누적 추정과 대조하고, 넘으면 멈춥니다 | #39 댓글 2 |
| R12 | 구현자에게 "자기 PID만 kill, pkill·killall 금지"를 넣습니다 | #39 댓글 2 |

## 5. 제안

이 절은 작성 에이전트가 덧붙인 의견입니다. 사용자가 말한 것이 아니므로 마일스톤 0단계의 단계 판단에서 "사용자가 만들어 온 안"으로 치지 않습니다. 0단계 검토자에게는 0절(원문)과 4절(요구)만 넘겨도 됩니다. 받는 쪽이 채택 여부를 판단합니다.

| ID | 제안 | 근거 |
| --- | --- | --- |
| P1 | pkill·killall 금지를 runner에도 넣습니다 | runner도 셸로 서버를 띄우고 내립니다. 금지 이유가 같습니다 |
| P2 | R9·R12·R5·R6·R11처럼 문장만 바뀌는 항목은 얕은 깊이로, 스크립트가 바뀌는 R2·R3·R4·R7·R8은 깊은 깊이로 나눕니다 | 분량과 비용을 줄이려는 것입니다(지난 M5 약 $447) |

## 6. 지킬 원칙과 기준

| 문서 | 이 요청에서 특히 볼 점 |
| --- | --- |
| [AGENTS.md](../../AGENTS.md) | Plugin에 과제 고유 값을 넣지 않습니다 |
| [milestone/README.md](../../milestone/README.md) "분량 예산" | 문장을 더해도 늘 읽힘·입구 스킬 예산 안에 있어야 합니다 |
| [engineering-principles.md](../../rules/engineering-principles.md) | 검사 스크립트 복잡도 상한(ruff C901 ≤ 10)과 단위 테스트를 지킵니다 |
| [council/isolation.md](../../council/isolation.md) | `bundle.py --asset`도 격리 묶음 규칙(사본·상한)을 지켜야 합니다 |

## 7. 정할 것과 확인할 것

| 구분 | 질문 | 누가 | 영향 |
| --- | --- | --- | --- |
| 정할 것 | 12건을 한 마일스톤에 모두 넣을까요, 둘로 나눌까요(검사 스크립트 / 문장·도구)? | 사용자 | 범위, 비용, 기간 |
| 정할 것 | 이 마일스톤의 비용 상한을 얼마로 할까요? | 사용자 | R11을 이번 마일스톤에서 바로 씁니다 |
| 정할 것 | R8에서 5MB 상한을 지키는 방법은 무엇으로 할까요? 화면 수 나누기, PPT만 줄이기 등 | 사용자(1단계) | shoot.py·build-deck.js 설계 |

## 8. 받는 쪽에 드리는 요청

1. 위 현재 상황과 관련 문서를 먼저 확인하고, 사실이 다르면 알려 주세요.
2. 요구(R)를 모두 만족하는 방향을 제안해 주세요. 제안(P)은 채택 여부와 이유를 밝혀 주세요.
3. 정할 것은 선택지와 각각의 영향을 정리해 사용자에게 물어 주세요.
4. 기존 기능 명세(F-PL-01~13)에 붙일지, 새 기능 ID를 낼지 먼저 분석해 주세요.

## 9. 마일스톤 참고

범위, 산출물, slug, 단계는 마일스톤 0단계가 착수안에서 다시 정합니다. 아래는 참고용입니다.

| 항목 | 내용 |
| --- | --- |
| slug 후보 | `plugin-retro-promotions` |
| 범위 후보 | 다루는 것: R1~R12 / 다루지 않는 것: 승격 대기 "동시 구현 상한"(사용자가 대기 유지로 정함), #39 "관찰로만 남긴 것" 4건 |
| 산출물 후보 | `design/project-plugin/` 명세 갱신, `project` 저장소 harness·agents·milestone·tools 변경, 영역 산출물 6종 갱신 |
| 관련 영역·저장소 | PL / `project`, `docs` |
| 화면 여부 | 없음 |
| 기존 시안 | 없음 |
| 새로 정할 것 | 디자이너 에이전트 신설(에이전트 구성 변경), 마일스톤 날짜·비용 대조 절차 신설 |
