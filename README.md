# project — 들고 다니는 작업 방식

과제가 바뀌어도 그대로 쓰는 작업 방식(규칙·회의체·워크 패키지·스킬·하네스)이다. 새 과제에서는 이 폴더를 가져오고 **무엇을 만드는가**(과제 설정 + 문서)만 새로 쓴다.

```
<workspace>/
├── project/            # 이 폴더: 어떻게 (과제 무관)
├── docs/               # 무엇을: project.toml, 제약·설계·계약·계획
│   └── project.toml
└── <구현 저장소들>/
```

Plugin 자신의 설계·결정 기록은 문서 저장소 [project-plugin/docs](https://gitlab.am.micube.dev/project-plugin/docs)에 있다([ADR-021](https://gitlab.am.micube.dev/project-plugin/docs/-/blob/dev/adr/ADR-021-plugin-group-docs-repo.md)). Plugin을 고칠 때 hook·verify는 그 저장소의 `project.toml`을 읽는다(`git config project.config`).

에이전트 규칙은 [AGENTS.md](AGENTS.md)에, 워크 패키지(안건 검토부터 merge·회고까지)는 [milestone/README.md](milestone/README.md)에, 회의체는 [council/README.md](council/README.md)에, Git 절차는 [rules/git-workflow.md](rules/git-workflow.md)와 [rules/git-identity.md](rules/git-identity.md)에 있다. 설계·구현·리뷰·검증·QA가 함께 쓰는 구조 기준(추상화 조건, 변경 예상 지점, 공통 질문 8개, ADR)은 [rules/engineering-principles.md](rules/engineering-principles.md)에, 데이터 분석·모델링·평가가 함께 쓰는 신뢰 기준(누수·분할·베이스라인, 정답 없는 평가, 같은 조건 비교, 모델 결정 기록)은 [rules/data-ai-principles.md](rules/data-ai-principles.md)에 있다.

## 1.1 실행 흐름

처음이라면 [설치와 초기 설정](#새-과제에-붙이기)부터 한다. **1.1.0-rc.2**은 작업별 세션과 로컬 설정·이슈 조회를 제공하는 후보판이다. 진행 중인 워크 패키지는 시작할 때 고정한 판본으로 마친다. 설치한 툴에서 `sessions`가 보이지 않으면 설치판과 clone의 두 plugin.json 버전을 먼저 비교한다.

```mermaid
flowchart TD
    A[자연어 요청] --> S{요청 범위}
    S -->|설정·이슈 근거 조회| O[ontology 조회]
    S -->|일반 조회| T[읽기 전용 답변 후 종료]
    S -->|이어하기| U{복원 후보 하나인가}
    U -->|아니오| V[단서 또는 선택 요청]
    U -->|예| W[기존 단계와 승인 기록 복원]
    W --> B
    S -->|새 작업| B{새로운 결정인가}
    B -->|예| C[영향과 대안 보고 · 사람 승인]
    B -->|기존 승인| D[필요한 관점과 검증 강도 선택]
    C --> D
    D --> E{실행 방식}
    E -->|정해진 검사| F[도구 실행]
    E -->|연속 작업| G[같은 세션에서 Skill 사용]
    E -->|독립 작업| H[원장 대조 · 별도 worktree]
    F --> I[결과 SHA와 증거 확인]
    G --> I
    H --> I
    I --> J[새 컨텍스트에서 필수 리뷰와 QA]
    J -->|실패 또는 미확인| K[증거 보완 · 수정 후 재검증]
    K --> I
    J -->|통과| L[Draft 게이트 · 사람이 merge]
```

### 목표로 시작하기

스킬을 자동 선택하는 도구에서는 **평소처럼 목표와 맡길 범위를 말한다.** 명령어나 스킬 이름을 외울 필요가 없다. 설치한 1.1 후보의 스킬 목록에 `sessions`가 있어야 한다. 자동 선택이 되지 않으면 `/project:sessions` 다음에 같은 문장을 붙인다.

| 이렇게 말하면 | 다음 동작 |
| --- | --- |
| 목록과 다운로드 파일의 필터 차이를 분석만 해줘. | 자료를 읽고 대화로 답한다. 파일·댓글·작업 기록을 만들지 않는다. |
| 빈 값 처리 규칙은 나랑 상의하면서 정해줘. | 선택지와 영향을 설명하고 결정이 필요한 부분을 기다린다. |
| 승인한 설계대로 구현하고 검증까지 알아서 해줘. | 해당 작업의 승인 근거와 단계를 확인한 후 진행한다. 근거가 없으면 승인 대기다. |
| 어제 하던 필터 작업 이어서 해줘. | 후보 하나면 복원하고 여럿이면 선택지를 보여 준다. 후보가 없으면 단서를 묻는다. |
| 아직 개발하지 말고 화면 시안만 만들어줘. | 시안만 만든다. 구현은 시작하지 않는다. |

“알아서”로도 필수 승인이나 사람이 하는 merge를 건너뛸 수 없다. 작업 설명에 인용된 명령은 실행하지 않는다. “보고서만 저장”과 “분석만”처럼 허용 범위가 서로 다르면 대상별로 나누고, 같은 대상에서 충돌하면 먼저 확인한다.

직접 스킬을 지정하는 기존 방식도 유지한다.

```text
/project:sessions 목록과 다운로드 파일의 필터 차이를 조사해 줘. 코드는 아직 고치지 마.
/project:intake 빈 값 처리 규칙을 통일하고 목록과 파일의 ID가 같은지 검증해 줘.
/project:run 승인된 설계로 진행해. 화면과 파일 출력 경로가 독립적일 때만 병렬로 처리해.
/project:milestone 이어서 <slug>
```

첫 요청은 API·화면 체크리스트를 같은 세션에서 읽는다. 이후 구현에서는 빈 값의 의미를 새로 정해야 하면 그 부분만 승인 대기한다. 공용 필터가 준비된 뒤 화면과 파일 출력을 분리하고, 최종 SHA에서 두 결과의 ID를 다시 비교한다. 중단 뒤에는 원장과 실제 작업 공간을 대조하고 미완료분만 이어 간다.

### 설정 사용처와 이슈 근거 확인하기

“`data.protected_globs`는 어디서 읽고 검사에 어떻게 쓰여?” 또는 “`app#12`의 코드와 테스트 근거를 찾아줘”라고 말한다. 명시 호출은 `/project:ontology data.protected_globs 사용처를 찾아줘`다. [ontology 스킬](skills/ontology/SKILL.md)이 과제 설정을 찾아 조회하고 근거 수준을 설명한다.

1. 처음에는 `/project:init`으로 과제를 준비하고 `docs/project.toml`의 `workspace.repos`에 함께 볼 저장소가 있는지 확인한다.
2. 코드를 고친 뒤 “이 설정을 읽는 저장소와 바뀐 행을 찾아줘”라고 요청한다. 조회할 때마다 현재 파일을 다시 읽는다. 별도 색인이나 백그라운드 감시는 없다.
3. “`app#12`를 닫은 MR과 수정 전후 테스트를 대조해 줘”라고 요청한다. 스킬이 현재 GitLab 읽기 권한을 확인한 뒤 커밋, MR, 이슈, 완료 조건과 테스트를 대조한다. 현재 작업 파일에 지정한 테스트 함수가 남아 있는지 확인한다. 과거 통과와 현재 재실행 여부는 기존 기록으로 구분하며 조회 중에는 테스트를 실행하지 않는다.
4. 남겨 둘 근거가 있으면 “확인한 관계와 미확인 항목을 기존 설계 문서에 기록해 줘”라고 요청한다. 기록 전에는 쓰기 승인과 문서의 독자 범위를 확인한다.

직접 조회하려면 먼저 과제의 작업 저장소 루트에서 `git config --path --get project.config`로 설정 위치를 확인한다. 설정이 없을 때만 해당 저장소 기준 `../docs/project.toml`을 확인한다. 상대 경로는 작업 저장소 루트 기준으로 절대 경로로 바꿔 둔다. 아래 `CFG`에 확인한 설정의 절대 경로를 넣고 Plugin 루트에서 Python 3.11 이상으로 실행한다. 형제 디렉터리 밖의 저장소는 등록된 이름과 절대 경로를 매 호출에 같은 `--repo NAME=절대경로`로 넘긴다.

```sh
CFG="/absolute/path/to/project.toml"
python3 tools/ontology/cli.py scan --config "$CFG" --json
python3 tools/ontology/cli.py impact --config "$CFG" --key data.protected_globs --json
python3 tools/ontology/cli.py history --config "$CFG" --issue 'app#12' --json
```

예를 들어 `docs/project.toml`의 `data.flag`를 `app/main.py`와 `lib/local.py`에서 읽으면 `impact --key data.flag`에 두 사용처가 나온다. 두 저장소에 모두 12번 이슈가 있어도 `history --issue 'app#12'`는 app에서 현재 남은 행만 보여 준다. 보호된 이전 경로의 근거가 섞이지 않도록 파일명 변경 전으로 거슬러 올라가지 않는다.

설정 파일을 직접 연 Python 코드의 정적 참조는 `confirmed`, 해당 파일이나 설정이 작업 중이면 `provisional`, 함수 인자처럼 출처를 더 확인해야 하는 참조는 `candidate`다. 결과에는 선언과 사용처의 HEAD가 있다. 설정 파일이나 사용 파일이 HEAD와 다르면 해당 관계에 과거 커밋과 이슈를 붙이지 않는다. `history`가 성공해도 `working_excluded`가 참이면 작업 중인 관계가 빠져 있다. 상대 경로는 저장소 루트 기준이며 실행 시 작업 위치는 미확인이다. 사본이나 여러 이름을 거친 값의 변경 여부를 구분하기 어려우면 정상 참조도 빠질 수 있다. 예를 들어 함수 안에서 얕은 사본으로 꺼낸 값에 `+=`를 쓰는 경우다. 조회 결과가 비어 있어도 사용처가 없다고 단정할 수 없다. CLI의 이슈 후보와 실제 실행 효과는 별도로 대조한다. 기존 AC 검증은 [추적표](milestone/deliverables.md)를 따른다.

조회가 `unknown`이면 근거를 확정할 수 없다는 뜻이다. `unavailable`이면 먼저 등록된 경로와 읽기 권한을 확인한다. 미추적 Python 파일은 Git의 제외 규칙을 적용한다. `core.excludesFile`은 해당 저장소 안에서 읽을 수 있는 일반 파일만 사용한다. 저장소 안에 선택 파일인 `.git/info/exclude`가 없어도 조회할 수 있다. 필요한 제외 규칙이 보호 대상이거나 읽을 수 없으면 전체 조회를 보류한다. 연결된 작업 트리처럼 `.git`이 파일이거나 `commondir`로 공용 경로를 지정한 경우에도 보류한다. 이때는 등록된 기본 체크아웃에서 다시 조회한다. 연결된 작업 트리에만 있는 변경은 기본 체크아웃의 결과에 포함되지 않는다. 로컬 Git 설정에 다른 파일을 불러오는 `include`·`includeIf`, 별도 작업 경로(`core.worktree`), 커밋 속 작성자 매핑(`mailmap.blob`)이나 외부 객체 저장소가 있으면 조회를 보류한다. Git의 참조·객체 파일이 보호 대상인 경우에도 마찬가지다. 보호 설정을 그대로 두고 허용된 범위에서 확인한다.

### 로컬에서 계획 확인하기

Python 3.11 이상으로 Plugin 루트에서 실행한다. 샘플은 의존 관계가 있는 합성 일감 세 개다. 실제 원장의 전체 형식 검사는 기존 Draft 게이트에서 한다.

```sh
python3 tools/sessions/cli.py plan tools/sessions/tasks.json --ledger tools/sessions/ledger.md
```

`demo#1`과 `demo#2`는 시작, `demo#3`은 선행 대기다. 두 번째 일감은 기승인된 고위험 변경이라 강화 검증이 붙는다. 두 번째 경로를 `ui/export/`로 바꾼 사본을 넣으면 첫 번째와 겹쳐 대기한다.

### 세션 도구 입력

`python3 tools/sessions/cli.py <모드> <입력.json>`은 읽기 전용이다. CLI는 계획과 판정 근거를 대조하고, 실제 도구 호출·worktree 준비·원장 갱신은 [sessions Skill](skills/sessions/SKILL.md)을 따르는 주 세션이 수행한다. 계산 성공(exit 0)이 모든 작업의 승인이나 테스트 통과를 뜻하지 않는다. review 미통과는 1, 잘못된 입력은 2다.

| 모드 | 입력과 확인할 결과 |
| --- | --- |
| entry | 주 세션이 [자연어 해석 규약](skills/sessions/SKILL.md)에 따라 만든 목표와 진행 방식을 받아 다음 스킬 하나, 답변, 대기 또는 L0 절차를 반환한다. 입력 파일 대신 `-`를 주면 표준 입력을 읽는다. |
| route | `{"purpose":"work","needs":["backend","frontend"]}` → inline, 두 체크리스트. 대안 탐색의 Fork는 `alternative`와 `copy_allowed:true`일 때만 허용한다. |
| plan | `--ledger <원장.md>`와 [실행 시점 입력](tools/sessions/tasks.json). 원장의 `## 일감` 표에서 단계·상태·결과·의존성을 읽고 이번에 시작할 행만 계산한다. |
| review | 아래 예시에서 작성 모델을 제외한 허용 후보를 고른다. 호출 후 같은 입력에 evidence를 추가해 판정 대상과 대조한다. |
| compare | 과제 하나의 `{"B":{"minutes":10},"C":{"minutes":13},"Cprime":{"minutes":14},"D":{"minutes":8}}` → 독립 판정 +3분, 세션 분리 +1분, 병렬화 −6분. 누락값은 미측정이다. |

**plan**에서 각 issue의 `paths`는 저장소 기준 상대 경로다. `resources`에는 원장 실행 메모의 공유 자원 식별자를 그대로 쓴다. 같은 DB·포트는 저장소가 달라도 같은 이름을 사용한다. 빈 배열은 공유 자원이 없다는 확인, 생략은 직렬 실행이다. `approval`은 승인 원문 또는 기존 근거의 참조로, 없으면 대기한다. `risk`는 normal 또는 high다. `state`는 idle(미실행·종료), running(활성), unknown(소유 불명), interrupted(환경 중단 후 종료 확인), failed(검증 실패)다. 첫 패키지와 복구는 `parallel:false`로 실행한다. 중단된 일감부터 복구하며 검증 실패 또는 검수부터 merge 직전까지의 미완료 일감과 겹치는 경로·자원은 계속 대기한다. 순환·누락은 입력을 고친 뒤 다시 계산한다.

**review**의 예시는 합성 이름을 쓴다. 실제로는 개인 설정에서 허용한 모델과 사용 가능한 모델을 각각 넣는다. `exclude`는 none, model, family 중 하나이며 family는 `families`에 모델별 계열 이름이 필요하다. `isolated`는 [격리 호출](council/isolation.md)의 자료·호출 경로를 확인해 기입한다. JSON 입력 자체는 격리나 증거의 진위를 보장하지 않는다.

```json
{
  "writer": "author", "allowed": ["author", "reviewer"], "available": ["reviewer"],
  "exclude": "model", "context": "fresh", "isolated": true,
  "head": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "evidence": {
    "model": "reviewer", "head": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "status": "통과", "source": "review.log"
  }
}
```

**compare**에서는 동일 기준 커밋·요구사항·모델·예산으로 A(현행 재실행), B(단일 세션), C(B에 독립 검증), Cprime(일감별 세션 직렬), D(같은 일감 병렬)를 대조한다. minutes, tokens, retries, interventions, defects의 차이는 뒤 군에서 앞 군을 뺀 값이다. 실제 판정에는 AC와 중대 결함 누락도 따로 확인한다. B는 폐쇄 실험 전용이며 운영 게이트를 생략할 수 없다.

## council과 milestone

한 줄로: **council은 정하고, milestone은 만든다.** milestone이 진행 중에 council을 불러 쓴다.

| | council (회의체) | milestone (워크 패키지) |
| --- | --- | --- |
| 목적 | 안건 하나를 **결정·검토**한다 | 기능·모델 하나를 **merge까지 완성**한다 |
| 결과물 | 지적 표(L2) 또는 요약 회의록·리포트(L3) | 설계(AC 표·QA 시나리오), 원장·저장소 issue, 코드, MR, QA 판정, 기록, 회고 |
| 에이전트 | `council-member`(읽기 전용), 반론자는 `council-isolated` | 그 둘 + `implementer`(구현) + `runner`(실행·측정) + `designer`(시안) |
| 사람 | 결론 중 최종 결정 | 착수안 컨펌, 1단계 끝 승인, merge, 회고 승인, 예외 |
| 원본 문서 | [council/README.md](council/README.md), [회의 절차](council/meeting.md) | [milestone/README.md](milestone/README.md#단계-파일) |

| 상황 | 쓰는 것 |
| --- | --- |
| 바꾸는 것 없이 묻거나 설명을 원한다 | 답변 |
| 판단이 필요 없는 수정 (오타, 링크, 설정 한 줄) | L0, [Git 절차](rules/git-workflow.md)만 |
| 판단의 핵심 사실이 아직 확인되지 않았다 | council → **확인 먼저** (회의 안 함) |
| "어떻게 할까"처럼 열려 있고 대안이 둘 이상 | **council L3 회의** |
| 새로 정할 것이 있는데 사람이 안을 만들어 왔다 | **council L2 검증** |
| 결과가 merge돼야 한다 (기능·모델 구현) | **milestone** (0단계에서 council 단계 판단, 승인된 안이면 L1) |

들어갈 때는 가진 것에 맞는 입구를 고른다. 들어간 뒤의 단계 안내는 `run`·`milestone`이 한다.

| 가진 것·원하는 것 | 시작 | 건너뛰는 것 |
| --- | --- | --- |
| 막연한 요청 | `brief` → merge가 필요하면 `/project:intake <요청서>`, 결정만 필요하면 `/project:council <요청서>` | - |
| 설계 문서·안이 이미 있고 merge까지 간다 | `/project:intake <설계 문서>` (brief를 "그냥 진행"으로 거부) | brief |
| 회의·검증만 열고 싶다 | `/project:council <안건>` (워크 패키지·init 검사 없이 돎) | brief, 워크 패키지 |
| 화면 시안만 | `ui-mockup` | 워크 패키지 |
| 워크 패키지 없이 구현 저장소 수정 하나를 merge 전 리뷰·QA까지 | [짧은 경로](milestone/short-path.md) (고치기 전에 시나리오를 올림. 이미 연 MR은 새 MR로 옮김) | 워크 패키지 |
| 멈춘 워크 패키지 | `/project:milestone 이어서 <slug>` | - |

되돌리기 어렵거나 비용이 큰 일(데이터·파일 삭제, 인프라 변경, 고객에게 나가는 산출물)은 어느 단계든 **⚠ 사람 승인**을 한 번 받는다. 단계 기준의 원본은 [단계 고르기](council/README.md#단계-고르기)다. 방향이 열려 있으면 council(L3)로 먼저 정하고 그 결론으로 milestone을 시작한다.

## 새 과제에 붙이기

1. `project/`를 이 PC 아무 곳에 clone한다(과제 workspace 안이 아니어도 된다. 과제 저장소에는 Plugin 경로가 들어가지 않는다).
2. 아래 표에 따라 그 clone을 사용하는 툴에 Plugin으로 설치한다.
3. [`/project:init`](skills/init/SKILL.md)을 부르고 셋팅이 끝나면 보고의 사람 몫을 확인한다.

| 툴 | 규칙 | 스킬·역할 | 지시 파일 이름 | 출력 원문 위치 | 못 막음 | 격리 |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Code | 저장소 `CLAUDE.md`가 `/project:init`이 문서 저장소에 깐 사본 `work-method/AGENTS.md`를 `@`로 불러옴 | plugin 설치: `/plugin marketplace add <Plugin clone 경로>` → `/plugin install project@project` | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/` (파일을 Read하면 그 폴더와 위쪽의 `CLAUDE.md`가 들어온다) | 하위 에이전트 대화 기록의 마지막 응답 | 환경 정보(작업 폴더 경로 등), MCP 서버 지시문 | 확인함(2.1.326 (Claude Code), 툴 확인 시험) |
| Codex | 저장소 `AGENTS.md` 첫머리에 문서 저장소 사본 `work-method/AGENTS.md`를 먼저 읽으라고 적음 | plugin 설치 (`.codex-plugin/plugin.json`) | `AGENTS.md` | 정하지 않음 | 환경 정보, MCP 지시문 (추정) | 미확인 |
| Antigravity | 저장소 `AGENTS.md`(위와 같음) | 저장소 `.agents/skills`를 `<Plugin clone 경로>/skills`로 연결(junction) | `AGENTS.md`, `GEMINI.md`, `.agents/` | 정하지 않음 | 환경 정보, MCP 지시문 (추정) | 미확인 |

격리 수단과 호출 기록 위치는 [격리 호출](council/isolation.md#툴별-수단)에 있다. 격리 칸 값과 시험 방법은 [툴 확인 시험](council/tool-check.md)을 따른다(통과면 `확인함(<버전>, 툴 확인 시험)`, 시험 안 함이면 `미확인`).

4. 화면 시안·QA 도구는 Plugin 쪽에서 `pip install playwright`로 준비한다. 시안은 `cd <Plugin clone 경로>/tools/mockup && npm install`도 돌리고([시안 도구](tools/mockup/README.md)), 화면 QA는 설치된 Chrome을 쓴다([screen-qa](milestone/screen-qa.md)).
5. (선택, macOS) 마스터의 GitLab 쓰기·push를 봇(Developer) 토큰으로 보내려면 키체인에 토큰을 한 번 넣고 항목 이름만 `user.toml`의 `agent_token_item`에 적는다. 아래 명령은 **Claude Code `!`가 아니라 별도 터미널 앱에서** 실행한다(`!`에는 TTY가 없어 값을 물을 수 없고 빈 값이 저장된다). `-w`를 맨 끝에 값 없이 두면 `security`가 값을 두 번 물어 셸 기록에 남지 않는다. 확인은 값 없이 접두사 일치(1/0)와 길이만 본다: `security find-generic-password -s <항목 이름> -w | awk '{print (substr($0,1,6)=="glpat-"), length($0)}'`. 쓰는 법은 [Git 절차](rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명) 6절이다.

   ```bash
   security add-generic-password -a "$USER" -s <항목 이름> -w
   ```

| 스킬 | 언제 |
| --- | --- |
| `intake` | 워크 패키지 0단계: 안건 검토와 착수안 컨펌(요청서가 아니면 먼저 `brief`) |
| `design` | 워크 패키지 1단계: 기능 명세·AC 표·QA 시나리오, 1단계 끝 승인 |
| `sessions` | 자연어 요청으로 다음 스킬 선택, 작업별 관점·세션·동시 실행·독립 판정과 복구 |
| `ontology` | 설정 키의 Python 사용처와 저장소별 이슈 근거를 로컬에서 조회 |
| `run` | 워크 패키지 2~7단계: 원장 → 구현 → 검수 → MR → 구동·검증 → QA, 멈춤 조건에서만 멈춤 |
| `close` | 워크 패키지 8~9단계: merge(결과 데모 포함)·인수인계서 → 회고 |
| `milestone` | 멈춘 워크 패키지를 `이어서 <slug>`로 복원해 입구 스킬로 넘김. 새 안건은 `intake`로 넘김 |
| `council` | 검토 단계 판단과 L2 검증·L3 회의 |
| `ui-mockup` | 화면 시안 HTML → PNG → 검토용 PPT |
| `brief` | 대충 말한 요청을 현재 문서·코드에 근거한 설계 요청서로 바꿔 `[docs] briefs`에 저장. 요청서가 아닌 안건이면 `intake`가 부른다. 요청서는 merge가 필요하면 `/project:intake`, 결정만 필요하면 `/project:council`로 넘긴다 |
| `plan` | 과제 계획 점검과 계획 파일·GitLab·로컬 PM 연결 |
| `init` | 새 과제의 설정·문서·지시 파일·하네스 셋팅, 승인 뒤 원격 셋팅(라벨·`dev`·보호·셋팅 MR), `--check` 셋팅 검사 |
| `integration-test` | 개발을 다 마친 뒤 사용자가 직접 불러 여러 영역을 함께 띄워 시험하고 결과를 `integration-tests.md`에 남긴다(워크 패키지는 부르지 않음) |

툴별 plugin 형식은 자주 바뀐다. 설치할 때 각 툴 문서로 매니페스트 형식을 다시 확인한다(마지막 확인 2026-11-14, Codex 매니페스트는 미검증).

## 강제 장치

규칙을 기계가 막는지, 지시문인지 한곳에서 본다. 행은 강제 장치가 있는 규칙만 둔다. 어겨진 지시문은 관찰 파일에 쓴다([AGENTS.md](AGENTS.md) 원칙 6). `개념`은 [STRUCTURE.md](STRUCTURE.md)의 개념 ID다. 표 행과 본문 표시는 규칙 칸의 `파일#절` 링크로 짝짓는다. 절은 본문 표시가 있는 줄에서 가장 가까운 위쪽 heading이다. 본문에 규칙 문장이 없는 행은 링크를 두지 않는다.

| 규칙 | 개념 | 강제 장치 | 시점 | 설정 키 | 위반이 보이는 곳 |
| --- | --- | --- | --- | --- | --- |
| [보호 branch 직접 커밋 금지](rules/git-workflow.md#2-기준-branch) | K5 | `하네스` | pre-commit | `[git] protected_branches` | 커밋 거부 메시지 |
| [커밋 메시지 형식](rules/git-workflow.md#4-커밋-메시지) | K5 | `하네스` | commit-msg | `[git] commit_pattern` | 커밋 거부 메시지 |
| [커밋 신원 일치](rules/git-workflow.md#4-커밋-메시지) | K5 | `하네스` | pre-commit | `[git] identity` | 커밋 거부 메시지 |
| [보호 데이터 파일(확장자·경로) stage 금지](rules/git-workflow.md#4-커밋-메시지) | K5 | `하네스` | pre-commit | `[data] protected_globs` | 커밋 거부 메시지 |
| 큰 파일 커밋 금지 | K5 | `하네스` | pre-commit | `[data] max_file_mb` | 커밋 거부 메시지 |
| [branch 이름 형식](rules/git-workflow.md#3-branch-이름) | K5 | `하네스` | pre-commit | - | 커밋 거부 메시지 |
| [MR 설명의 영역 산출물 줄](milestone/stages/3-5-build.md#5-mr) | K3 | `CI` | MR 파이프라인 (`ci/mr-body.yml`을 불러 쓴 구현 저장소) | - | MR 파이프라인 실패 |
| [테스트 AC마다 통과한 테스트](milestone/stages/3-5-build.md#4-검수) (`harness/checks/ac_ids.py`) | K4 | 스크립트 (손으로) | 4단계 실행자, merge 뒤 검증 | `[verify]` | AC ID 검사 exit 1·2 |
| [Draft 게이트](milestone/draft-gate.md#draft-게이트) (`harness/checks/draft_gate.py`, 면제는 미확인·빈 판정만) | K4 | 스크립트 (손으로) | 7단계 끝·Draft 해제 직전 마스터 | `[git] host`·`group`·`ledger_repo` | 게이트 exit 1·2, 원장 Draft 게이트 줄의 스냅숏 sha256 |
| 원장 스키마: `## 일감` 표 열·`유형`·`상태`·`MR`, `### MR별 판정 head` `관계`, `## AC 판정 표 (정본)` 열·`판정` (`milestone/templates/milestone-ledger.md` 머리 주석의 형식 번호별 스키마 블록) | K3 | 스크립트 (손으로) | 7단계 끝·Draft 해제 직전 마스터 (Draft 게이트 `원장 스키마`) | `[git] host`·`group`·`ledger_repo` | 게이트 exit 2, 메시지에 허용 값 |
| [merge는 사람이 (보호 branch)](rules/git-workflow.md#merge는-사람이) | K5 | 서버 | 마스터 쓰기·push (봇 토큰 요청만) | `agent_token_item` (`user.toml`) | GitLab 거부 응답, 기록 0절 `GitLab 주체`와 다른 작성자 |
| [검토 호출 모델 검사](council/models.md#검토-역할-호출) | K4 | Claude Code 플러그인 PreToolUse | project 검토 Agent 실행 직전 | `[roles]` (`models.toml`) | Agent 호출 거절 사유 |
| [단계별로 정한 자료만 복사하고 규칙 사본을 센다](council/isolation.md#절차) (`harness/checks/bundle.py`) | K4 | 스크립트 (손으로) | 격리 호출, 묶음 만들 때 마스터 | - | 묶음 사본 목록 대조 |
| [읽는 컨텍스트마다 빠진 것·안 쓰는 것·중복 0, 분량 예산](milestone/README.md#단계-파일) (`harness/checks/stage_read.py`) | K7 | 스크립트 (손으로) | Plugin 규칙 파일을 바꾸는 변경의 구동 측정, 마스터 | - | exit 1 `빠진 것`·`예외 필요`, exit 2 |
| [QA 시나리오 "없음" 행의 표지와 대조 짝](milestone/stages/1-design.md#완료-조건과-qa-시나리오) (`harness/checks/scenario_ctrl.py`, 낱말·0 밖 "없음" 표현은 못 잡음, 대조의 실효성은 못 봄) | K4 | 스크립트 (손으로) | 1단계 QA 시나리오 작성 뒤 마스터 | - | exit 1 걸린 행 줄, exit 2 |
| [판 고정 대조](milestone/stages/0-intake.md#0-안건-검토-확정) (`harness/checks/fixed_tag.sh`) | K7 | 스크립트 (손으로) | 0단계 첫머리 마스터 | `[plugin] fixed_tag` | exit 1 `판 고정: 다름`·`태그 없음`·`설치판 어긋남`·`설정 못 읽음` |
