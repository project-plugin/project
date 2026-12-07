# 설계 요청서: 외부 플러그인(pstack·EGM) 비교에서 나온 project Plugin 개선

- 작성: 2026-11-16, kimsj (작성 에이전트 Opus 5.5)
- 넘기는 법: `/project:milestone docs/briefs/2026-11-16-plugin-borrow-pstack-egm.md`
- 과제 설정: `docs/project.toml`

## 0. 요청 원문

> 우리 project 플러그인 있잖아. 좀더 써보고 project-flow 라도 하나 만들어보고 다른 plugin 과 비교하고 싶었는데. 비교할 플러그인은
> 1. https://github.com/cursor/plugins/tree/main/pstack
> 2. https://github.com/google/elephant-goldfish-model
> 이거야.

(비교 결과를 보여 준 뒤, "빌려올 것 가운데 고른 것으로 Plugin 안건을 만들어 드릴게요"라는 제안에 대한 답)

> 응 그렇게 해줘.

(초안을 본 뒤)

> 생각보다 사람 개입을 안시킬려는 방향이네..
>
> 1. 아냐 5는 아예 빼버려 일단 승인 축소는 다루지마.
> 2. 3도 마찬가지로 지금처럼 2회로 둬.
> 3. 나머지 오히려 늘리는건 해보자. 하면서 줄여나가던가 하자.
> 4. 상관 없음은 해도되고 안해도 그만이면 하자.
>
> 나중에 하면서 토큰 최적화를 들어갈꺼야. 지금은 그걸 할 단계가 아니라, 단계 잡아야해.

고친 이력:
- 2026-11-16 승인 축소 기준(초안 R6) 삭제. 승인 축소는 이 안건에서 다루지 않는다
- 2026-11-16 수렴 규칙(R4)은 기존 상한 "수정 2회"를 유지하고 종료 판정만 다룬다
- 2026-11-16 사람 개입을 늘리는 항목(지적 응답의 사용자 넘김)은 넣고, 운영하면서 줄인다
- 2026-11-16 사람 개입과 무관한 항목(R2·R3·R5·R7)은 모두 넣는다. R2는 근거 문구를 더한다
- 2026-11-16 사람 컨펌·승인 지점을 줄이지 않는다, 토큰·비용 최적화는 이번 범위 밖(R8·R9 추가)

## 1. 요약

project-flow M1을 project Plugin으로 진행한 뒤, 외부 플러그인 두 개(Cursor `pstack`, Google `elephant-goldfish-model`(이하 EGM))와 비교했습니다. 비교에서 M1에서 실제로 겪은 문제(지적 소음, 재확인 종료 기준 없음, 측정 누락 등)에 맞는 장치 6개를 Plugin 규칙·역할·에이전트에 넣습니다. **사람 컨펌·승인 지점은 줄이지 않습니다.** 이번 개선은 그 사이를 채우는 에이전트 검증의 품질과, 사람에게 넘길 것을 넘기는 장치만 다룹니다. 지금은 단계를 잡는 때이고, 토큰·비용 최적화는 운영하면서 나중에 합니다.

## 2. 배경과 목표

- 배경: M1 회고(2026-11-16)에서 승인 축소는 "그대로 한 번 더"로 보류했고, 실행자 측정 스크립트 결함으로 QA 쪽 오류가 1회 났으며, "GitLab 화면으로 답하지 못한 질문"은 측정이 누락됐습니다. 외부 플러그인은 같은 문제를 다른 방식으로 다룹니다.
- 최종 목표: 4절의 장치가 Plugin(`repo/project`)의 규칙·역할·에이전트에 반영되어, 다음 마일스톤(project-flow M2 등)부터 적용됩니다. 사람 개입이 늘어나는 부분은 해 보면서 줄여 나갑니다.

## 3. 현재 상황

| 확인한 사실 | 출처 |
| --- | --- |
| 실행자 대조 시험은 이미 들어가 있다: 직접 만든 측정 도구는 쓰기 전에 알려진 양성 하나를 잡아 보이고, 못 잡으면 "미확인" | `project/agents/runner.md` 하는 일 2a, 커밋 `9ad1114`·`eed8d83`(#20) |
| 반론자 출력 표에 "근거"·"확인 방법" 칸이 있다. 재현(실행) 근거를 요구하거나, 근거 없는 지적을 따로 버리는 목록은 없다. "근거 없는 반론"은 하지 않는 것에 있다 | `project/council/roles/challenger.md` |
| council-member(반론자 포함)는 `tools: Read, Grep, Glob`로 읽기 전용이다. 실행은 runner만 한다 | `project/agents/council-member.md`, `project/agents/runner.md` |
| L3 반박은 최대 2라운드, L2는 반박 라운드 없음. 재확인(수정 뒤 다시 검토)이 언제 끝나는지 기준은 없다 | `project/council/meeting.md` 9·50·70행 |
| 리뷰(1·4단계) blocker·major 수정은 2회까지, 넘으면 사용자에게. 영역 산출물 리뷰도 수정 2회 | `project/milestone/README.md` 349·364행 |
| 증류 원칙: 코드로 검사할 수 있으면 하네스, 판단 절차면 스킬, 과제에만 해당하면 과제 문서. 규칙마다 강제 장치를 짝짓는 표는 없다 | `project/AGENTS.md` 원칙 6 |
| 승인 축소는 승격 대기에 있고, 다시 꺼낼 조건은 "두 번째 마일스톤 회고"다. M1 회고 사용자 말: "줄이면 안될것 같긴해. 확인 절차를 좀 더 해보고나서" | `project/milestone/README.md` 승격 대기, `docs/plans/kimsj-2026-11-15-project-flow-m1.md` 9절 |
| implementer는 "4단계 리뷰 지적을 받으면 같은 branch에서 고친다". 지적을 반박·사용자에게 넘김·기록만으로 나누는 규칙은 없다. 기각한 반론은 이유와 함께 기록한다(원칙 5) | `project/agents/implementer.md` description·40행, `project/AGENTS.md` 원칙 5 |
| 리뷰는 작성자와 다른 컨텍스트에서 한다(원칙 4). council-member 정의에 CLAUDE.md 차단 설정은 없다 | `project/AGENTS.md` 원칙 4, `project/agents/council-member.md` |
| 리뷰어가 실패했을 때 "지적 0건"과 구분해 적는 규칙은 찾지 못했다(`not run`·실패한 리뷰 grep 0건). runner에는 돌리지 못한 항목을 "미확인"으로 적는 규칙이 있다 | `project/` grep, `project/agents/runner.md` |
| M1 측정: 1단계 1차 리뷰 blocker 1·major 15, 2차 major 1. 하위 에이전트 토큰 0단계 약 0.70M, 1단계 약 1.2M. "GitLab 화면으로 답하지 못한 질문" 확인 횟수 0(측정 누락) | `docs/plans/kimsj-2026-11-15-project-flow-m1.md` 1절·측정·비용 |
| pstack: `interrogate`는 실행 명령·출력이 없는 지적을 버리고 버린 목록을 남긴다. "a check you've never seen fail proves nothing". `/correct`는 반복 실수를 architecture → type → lint → test → 문서 순으로 구조화한다. 되돌릴 수 있는 일은 사람에게 묻지 않는다("Never Block on the Human") | `cursor/plugins` `pstack/skills/interrogate`, `pstack/skills/poteto-mode/SKILL.md`, `pstack/docs/guide/08-principles.md` (2026-11-16 clone) |
| EGM: 재확인은 깨끗한 라운드 2연속이면 끝, 최대 5라운드, 결론 난(settled) 지적은 다시 안 열고 고친(fixed) 지적이 다시 나오면 다시 엶, churn이면 사용자에게. 실패한 리뷰어는 `not run`(0건 아님). 지적 응답은 CONTEST(리뷰어가 읽을 수 있는 증거)/ESCALATE/PROPOSE FIX/DECLINE, "리뷰어를 만족시키려고 맥락을 덧붙이지 않는다". Goldfish 에이전트는 `omitClaudeMd: true` | `google/elephant-goldfish-model` `skills/egm-review-loop/TEST.md`, `skills/egm-resolve`, `docs/claude.md` (2026-11-16 clone) |

추정:
- `추정` council-member가 지금 workspace의 CLAUDE.md(`docs/CLAUDE.md`, `project-flow/CLAUDE.md`)를 읽은 상태로 시작한다. Claude Code 하위 에이전트의 기본 동작을 근거로 본 것이고, 실제로 확인하지 않았다.
- `추정` `omitClaudeMd`는 Claude Code 2.1.271 이상에서만 된다(EGM `docs/claude.md`). 이 PC의 Claude Code 버전과 Codex 쪽 대응 수단은 확인하지 않았다.

### 기존 문서와 다른 점

| 기존 문서 | 이번 요청 | 정리할 곳 |
| --- | --- | --- |
| 실행자 대조 시험은 #20에서 이미 반영 | R2 "대조 시험 근거 보강" | `agents/runner.md` 2a (근거 문구만 더한다) |

참고: EGM 수렴 규칙의 상한(5라운드)은 들여오지 않습니다. 기존 상한 "수정 2회"(`milestone/README.md` 364행)를 그대로 둡니다(R4). 승인 축소(승격 대기)는 이 안건에서 다루지 않습니다(R8).

## 4. 요구

사용자가 말한 것입니다. 받는 쪽이 지켜야 합니다. R2~R7은 비교 결과 "빌려올 것" 표의 항목 중 사용자가 넣기로 한 것입니다.

| ID | 요구 | 원문 근거 |
| --- | --- | --- |
| R1 | pstack·EGM 비교에서 "빌려올 것"으로 고른 항목(R2~R7)으로 project Plugin 개선 안건을 진행한다 | "응 그렇게 해줘.", "상관 없음은 해도되고 안해도 그만이면 하자." |
| R2 | 실행자 대조 시험의 근거 보강: 실패하는 걸 본 적 없는 검사는 아무것도 증명하지 않는다. 규칙은 이미 있으므로 근거 문구를 더한다 | 비교 표 1행, "상관 없음은 … 하자" |
| R3 | 반론자 지적에 재현 근거를 요구하고, 근거 없는 지적은 버린 목록으로 따로 남긴다 | 비교 표 2행, "상관 없음은 … 하자" |
| R4 | L2·L3 재확인의 종료 판정: 깨끗한 라운드면 끝, 결론 난 지적은 다시 열지 않고 고친 지적이 다시 나오면 다시 연다, churn이면 사용자에게. **상한은 지금처럼 수정 2회로 둔다** | "3도 마찬가지로 지금처럼 2회로 둬." |
| R5 | 규칙과 강제 장치를 짝짓고, 강제 장치가 없는 규칙이 반복 위반되면 구조로 승격한다 | 비교 표 4행, "상관 없음은 … 하자" |
| R6 | 구현자가 리뷰 지적에 답하는 규칙: 반박은 리뷰어가 읽을 수 있는 증거로, 리뷰어 밖의 지식이 필요하면 **사용자에게 넘김**, 고침, 기록만. 리뷰어를 만족시키려고 맥락을 덧붙이지 않는다. 사람 개입이 늘어나는 것을 받아들이고, 운영하면서 줄인다 | "나머지 오히려 늘리는건 해보자. 하면서 줄여나가던가 하자." |
| R7 | council-member 맥락 격리 점검(CLAUDE.md를 읽는지, `omitClaudeMd`), 실패한 리뷰어는 0건이 아니라 "실행 안 됨"으로 적는다 | 비교 표 7행, "상관 없음은 … 하자" |
| R8 | **사람 컨펌·승인 지점을 줄이지 않는다. 승인 축소는 이 안건에서 다루지 않는다** (승격 대기 항목 그대로) | "5는 아예 빼버려 일단 승인 축소는 다루지마.", "생각보다 사람 개입을 안시킬려는 방향이네.." |
| R9 | 토큰·비용 최적화는 이번 범위가 아니다. 지금은 단계를 잡는다 | "나중에 하면서 토큰 최적화를 들어갈꺼야. 지금은 그걸 할 단계가 아니라, 단계 잡아야해." |

## 5. 제안

작성 에이전트가 덧붙인 의견입니다. 사용자가 말한 것이 아니므로 마일스톤 0단계의 단계 판단에서 "사용자가 만들어 온 안"으로 치지 않습니다. 0단계 검토자에게는 0절(원문)과 4절(요구)만 넘겨도 됩니다. 받는 쪽이 채택 여부를 판단합니다.

| ID | 제안 | 근거 |
| --- | --- | --- |
| P1 | R3의 재현 근거는 반론자가 직접 실행하지 않고 "확인 방법"을 runner가 돌리는 짝으로 설계한다 | 반론자는 읽기 전용(3절) |
| P2 | pstack의 "계획하지 않는다"·"Never Block on the Human", EGM의 매번 최대 강도 리뷰는 들여오지 않는다 | AC 표·사람 컨펌 방식과 충돌(R8) |
| P3 | R7의 CLAUDE.md 로드 여부는 규칙을 쓰기 전에 시험 호출로 먼저 확인한다 | 3절 추정 |
| P4 | R6으로 사용자에게 넘긴 지적 수를 마일스톤 기록 측정 표에 적어, 나중에 줄일 근거로 쓴다 | R6 "하면서 줄여나가던가" |

## 6. 지킬 원칙과 기준

| 문서 | 이 요청에서 특히 볼 점 |
| --- | --- |
| [project/AGENTS.md](../../AGENTS.md) | 원칙 3(검토 단계), 4(다른 컨텍스트 리뷰), 6(증류: 하네스/스킬/과제 문서), "이 폴더를 고칠 때"(과제 고유 값 금지) |
| [council/README.md](../../council/README.md), [meeting.md](../../council/meeting.md) | 단계 고르기, L2 반박 없음·L3 최대 2라운드와 새 수렴 규칙의 관계 |
| [milestone/README.md](../../milestone/README.md) | 회차와 상한, 승격 대기(승인 축소), 4단계 리뷰 |
| [rules/engineering-principles.md](../../rules/engineering-principles.md) | 규칙을 늘릴 때 과한 구조가 되지 않는지 |
| [rules/git-workflow.md](../../rules/git-workflow.md) | Plugin 변경은 issue·MR, 담당자·라벨, merge는 사람 |

## 7. 정할 것과 확인할 것

| 구분 | 질문 | 누가 | 영향 |
| --- | --- | --- | --- |
| 확인할 것 | council-member가 지금 CLAUDE.md를 읽는지, `omitClaudeMd`가 이 PC의 Claude Code에서 되는지 | 마스터(시험 호출) | R8 방법 |
| 확인할 것 | Codex 등 다른 툴에서 맥락 격리를 같은 수준으로 할 수단이 있는지 | 마스터 | 툴 중립 규칙(AGENTS.md)과 맞출지 |

## 8. 받는 쪽에 드리는 요청

1. 위 현재 상황과 관련 문서를 먼저 확인하고, 사실이 다르면 알려 주세요.
2. 요구(R)를 모두 만족하는 방향을 제안해 주세요. 제안(P)은 채택 여부와 이유를 밝혀 주세요.
3. 정할 것은 선택지와 각각의 영향을 정리해 사용자에게 물어 주세요.
4. 항목마다 어디에 넣을지(하네스 / 규칙 / 역할 / 에이전트 / 버림)를 원칙 6 기준으로 먼저 분류해 주세요. 외부 플러그인 원문을 근거로 쓸 때는 경로를 밝혀 주세요.

## 9. 마일스톤 참고

범위, 산출물, slug, 단계는 마일스톤 0단계가 착수안에서 다시 정합니다. 아래는 참고용입니다.

| 항목 | 내용 |
| --- | --- |
| slug 후보 | `plugin-borrow-pstack-egm` |
| 범위 후보 | 다루는 것: R2~R7의 Plugin 규칙·역할·에이전트 반영 / 다루지 않는 것: 승인 축소, 리뷰 상한 변경, 토큰·비용 최적화, project-flow 앱 변경, 과제 문서 변경 |
| 산출물 후보 | `project/` 문서 변경(`council/`, `milestone/README.md`, `agents/*.md`, `council/roles/challenger.md`), Plugin 버전 올림 |
| 관련 영역·저장소 | `project` (Plugin) |
| 화면 여부 | 없음 |
| 기존 시안 | 없음 |
| 새로 정할 것 | 재확인 종료 판정 신설(상한은 그대로), 지적 응답 분류 신설(사용자 넘김 포함), 반론자 출력 의미 변경 |
