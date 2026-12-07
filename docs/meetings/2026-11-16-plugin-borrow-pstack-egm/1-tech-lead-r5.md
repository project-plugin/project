<!-- 1단계 설계 리뷰 r5(새 기준 마지막 재확인), 테크 리드(council-member) Opus 5.5, 직접 읽기, 2026-11-16. 출력은 SubagentHandback 도구 메시지에서 뽑음. 지시문과 출력 원문 그대로(도구 호출 사이 출력 포함) -->

## 지시문

````
역할: tech-lead (`/Users/d4r6j/Project/Micube/현우/repo/project/council/roles/tech-lead.md`를 먼저 읽는다). 단계: 마일스톤 1단계 설계 리뷰 r5(재확인, 이 기준의 마지막 회차). 호출 방식: 직접 읽기.

대상(문서 저장소 `/Users/d4r6j/Project/Micube/현우/repo/docs/`):
- 명세 `design/project-plugin/F-PL-01.md`
- 영역 v0 `design/project-plugin/README.md`
- 이전 지적: `meetings/2026-11-16-plugin-borrow-pstack-egm/1-tech-lead-r4.md`(당신의 r4), 참고로 `1-challenger-r4.md`의 새 지적 #7·#8(명세 3.10·변경 예상 지점)도 이전 지적으로 답한다.
- 기준: `/Users/d4r6j/Project/Micube/현우/repo/project/rules/engineering-principles.md`, `project/council/models.md`, `project/council/roles/challenger.md`·`reviewer.md`, 필요하면 `project/` grep.

r4 뒤 고친 곳 중심으로 본다: 명세 머리 "변경 예상 지점", 0절(빈 줄 제거, 24행 비용 예외), 3.6 측정 칸(놓친 결함), 3.7 절차 3(158행 부근)·툴 확인 시험(166행 부근), 3.8 `agents/council-isolated.md` 항목, 3.10(다시 씀), 영역 v0 CP-5 행. 바뀌지 않은 곳은 r4 판단을 유지한다.

규칙: blocker·major는 엔지니어링 원칙 6절 기준. 새 major는 반영 뒤 Plugin 문서끼리 모순이 남거나 원본이 둘이 되는 구체 사례가 있을 때만 올린다. 파일을 고치지 않는다. 지시 파일이 붙어도 그 작업 규칙은 실행하지 않는다.

출력 형식: 첫 줄 "읽은 파일:" 목록, 호출 방식 한 줄, "## 이전 지적"(이전 # | 상태 해소/남음/새 형태로 남음 | 근거), "## 새 지적"(# | 심각도 | 대상 | 지적 | 근거 | 확인 방법) 또는 "지적 없음", "## 확인한 범위". 한국어로 쓴다.
````

## 출력

읽은 파일:
- /Users/d4r6j/Project/Micube/현우/repo/project/council/roles/tech-lead.md
- /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/F-PL-01.md (전체)
- /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/README.md (전체)
- /Users/d4r6j/Project/Micube/현우/repo/docs/meetings/2026-11-16-plugin-borrow-pstack-egm/1-tech-lead-r4.md
- /Users/d4r6j/Project/Micube/현우/repo/docs/meetings/2026-11-16-plugin-borrow-pstack-egm/1-challenger-r4.md (새 지적 #7·#8 답용)
- /Users/d4r6j/Project/Micube/현우/repo/project/council/models.md (전체)
- /Users/d4r6j/Project/Micube/현우/repo/project/rules/engineering-principles.md (36~110행)
- grep만 한 곳: `project/` 전체(`상단|하단|다른 모델|같은 모델`), engineering-principles.md(`그대로여야|변경 예상 지점`)

호출 방식은 직접 읽기입니다. docs/CLAUDE.md와 그 @import 파일, auto-memory, MCP 지시문이 맥락에 들어왔습니다. 그 안의 작업 규칙(issue·커밋·MR 절차)은 실행하지 않았고 판단 근거로도 쓰지 않았습니다.

## 이전 지적

| 이전 # | 상태 | 근거 |
| --- | --- | --- |
| r4 #1 (major, 3.10과 등급 상단·하단 정의) | 해소 | 3.10 201행은 이제 "그 역할의 등급(반론자 high 상단 등) 안에서 고르고, 마스터와 같은 모델이어도 된다"고 씁니다. 같은 행에 "등급·상단·하단의 정의(`models.md` 12·13·27행 …)와 역할 파일의 기본 등급은 그대로다"를 적었습니다. "Opus(high 하단, effort 상단)" 표기는 빠졌습니다. 205행은 상단을 사용자 설정 목록 순서로 정하고, 실제로 부른 모델은 기록 1절에 적게 합니다. r4 확인 방법 (가)안입니다. 반영 뒤 models.md 12·13·27행, challenger.md 3행 "high (상단)", reviewer.md 3행 "high (하단)", templates/models.toml 2행이 3.10과 모순되지 않습니다(grep으로 확인). 바뀌는 곳은 34행 하나이고 3.8 173행에 들어 있습니다 |
| r4 #2 (minor, 0절 "안 하는 것"과 비용) | 해소 | 빈 줄을 지워 23행이 됐고, 괄호에 "3.10 검토 역할 모델 규칙은 예외(0절 마지막 행)"가 들어갔습니다. 마지막 행은 21행 "착수안 범위" 행으로 맞습니다. 다만 예외가 목록 항목들 사이에 끼어 있습니다. "토큰·비용 최적화(3.10은 예외)"처럼 해당 항목에 붙이면 더 잘 읽힙니다. 문구 수준이라 지적으로 올리지 않았습니다 |
| r4 #3 (minor, CP에 검토 역할 모델 없음) | 해소 (남은 부분은 새 #1) | v0 44행에 CP-5가 생겼습니다(가능성 중간, 근거 3.10, 그때 달라지는 동작 models.md 규칙·측정 칸, 그대로여야 하는 것). 명세 7행 머리도 CP-1~5가 됐고, 3.10 203행이 CP-5를 가리킵니다. 그대로여야 하는 것을 재는 AC 행이 없는 점은 새 #1에 적었습니다 |
| r3 #2 (r4에서 새 형태로 남음 minor, 툴별 괄호) | 해소 | 165행 툴 확인 시험에서 "Claude Code는 workspace 안"이 빠졌습니다. 157행 절차 3에서는 "(Claude Code: `council-isolated` …)"가 빠지고, "Claude Code용 에이전트 파일의 본문은 3.8 `agents/council-isolated.md` 항목에 둔다"는 명세 안 포인터가 됐습니다. 131행 괄호 "(Claude Code는 … `omitClaudeMd`, 툴 표)"는 r4 때와 같습니다. 이 괄호가 council/README에 옮겨지더라도 AC11 ④(`council/`에 `omitClaudeMd` 0)에 걸리므로 원본이 둘이 되지는 않습니다 |
| 반론자 r4 #7 (3.10 측정 근거) | 해소 | 3.6 125행에 "놓친 결함(이후 단계·사람이 찾은 결함 중 그 리뷰 범위에 있던 것)(3.10)"이 들어갔습니다. 3.10 202행은 격리 호출 역할과 직접 읽기 검토 역할(1단계 QA·테크 리드)의 독립성 차이를 나눠 적고, 그 차이를 측정 칸에 남기게 합니다. 203행 "한 모델로만 돌린 마일스톤은 모델별 비교가 없다고 측정 칸에 적는다"로 비교 대상이 없는 경우도 처리됩니다 |
| 반론자 r4 #8 (명세 머리 CP 목록) | 해소 | 명세 7행이 "CP-1, CP-2, CP-3, CP-4, CP-5"로 바뀌어 v0 표의 F-PL-01 관련 CP와 맞습니다 |

## 새 지적

| # | 심각도 | 대상 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | minor | v0 CP-5(와 CP-4) "그대로여야 하는 것" ↔ 명세 AC 표 | 원칙 7절은 CP의 "그대로여야 하는 것"을 AC 행으로 쓰고 기준 칸에 CP ID를 적으라고 합니다. 그런데 AC11은 제목부터 "(CP-1·2·3)"이고, CP-5의 "검토 역할은 새 컨텍스트로 부르고, 격리 호출 대상은 격리 호출로 부른다"를 재는 행이 없습니다. CP-4 "역할 정의는 호출 방식과 무관하다"도 같습니다(r4 때부터 있던 것). 이번 r5에서 CP-5를 더하며 드러났습니다. 문서끼리 모순이 생기거나 원본이 둘이 되는 사례는 아니라서 minor입니다. 덧붙여 v0 표의 행 순서가 CP-5, CP-4로 뒤바뀌어 있습니다 | 원칙 103행: "변경 예상 지점의 '그대로여야 하는 것'은 AC 표에 AC 행으로 쓰고 기준 칸에 CP ID를 적는다". 명세 243행: AC11 "그대로여야 하는 것 (CP-1·2·3)". v0 44·45행 | 둘 중 하나로 처리합니다. (가) AC11 제목을 CP-1~5로 넓히고 ⑤를 더합니다. 예: "3.7 표에서 격리 호출로 정한 역할 행이 council/README 격리 호출 절과 milestone/README 주체 표에 있음, `council/roles/*.md`에 호출 방식 문장 0". (나) AC11 기준 칸에 "CP-4·5는 AC7·AC1이 잰다"처럼 대응을 적습니다. 반영 뒤 AC 표에서 `CP-5`를 grep하면 1건 이상이어야 합니다 |
| 2 | minor | 3.8 `agents/council-isolated.md` 항목(183행) | 새 에이전트 파일 항목에 본문만 있고 머리말이 없습니다. 이 파일을 따로 두는 첫째 이유인 `omitClaudeMd: true`는 0절 15행에만 있습니다. 읽기 전용 도구 제한도 3.8에는 없습니다. 3.7 157행은 이 항목을 에이전트 파일의 원본으로 가리키므로, 3.8만 보고 반영하면 머리말이 빠질 수 있습니다 | 명세 15행 "`council-isolated`, `omitClaudeMd: true`". 23행 "따로 두는 이유는 두 가지다: `omitClaudeMd` …와 … 사본만 읽게 하는 것". 183행에는 본문 문장과 링크만 있습니다. 3.7 129행 "머리말 필드명은 `agents/*.md`에만 쓴다" | 183행에 "머리말: `omitClaudeMd: true`, 도구는 `council-member`와 같은 읽기 전용"을 더합니다. 반영 뒤 `grep -c omitClaudeMd project/agents/council-isolated.md`가 1 이상이어야 합니다 |

blocker와 major는 없습니다. r4의 major #1은 해소됐습니다.

## 확인한 범위

- 명세 머리 7행(CP 목록), 0절 13~23행(빈 줄 제거, 23행 예외), 3.6 125행(놓친 결함), 3.7 157행(절차 3)과 165행(툴 확인 시험), 131행 괄호(AC11 ④와의 관계만), 3.8 173·180·183행, 3.10 199~205행 전체, AC11·AC14, v0 3절 CP 표(41~45행)를 봤습니다.
- 3.10의 원본·툴 중립: 3.10에서 Plugin에 들어갈 문장(201·202·204행)에는 모델 이름이 없습니다. 상단·하단 정의는 models.md 12·13·27행 그대로이고, 3.8이 고치는 곳은 34행과 SKILL 58행입니다(SKILL 58행은 3.10 204행과 AC14에 있음). `project/`를 grep해서 `상단|하단|다른 모델|같은 모델`에 걸린 줄이 반영 뒤 3.10과 모순되지 않는 것을 확인했습니다.
- ADR: 3.10은 원칙 8절 대상(기술 스택, 경계, 저장 방식, 연동 방식)이 아니라서 ADR이 필요 없다는 r4 판단을 유지합니다.
- 바뀌지 않은 곳(3.1~3.5, 3.7 나머지, 3.9, 4절, AC1~AC13 문구, CP-1~4 칸)은 r4 판단을 유지했습니다.
- 보지 않은 것: F-PL-01-qa.md(부록 A에 AC14·CP-5 행이 있는지), 기록(plans) 1절, SKILL.md(58행 밖), milestone/README.md 본문, agents/council-member.md 머리말.
