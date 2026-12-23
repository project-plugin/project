# project

**1.4.0 업무 지도** · [요청·결정에서 구현과 검증까지 연결하기](skills/ontology/flow.md). 등록한 저장소의 고정 판본을 읽어 Markdown과 Obsidian 지도를 생성하고 같은 업무를 양방향으로 찾습니다.

**project**는 Claude Code와 Codex에서 코드 조사, 기능 개발, 리뷰와 테스트를 돕는 플러그인입니다. 여러 저장소에 걸친 문제도 한 번에 조사할 수 있습니다.

> 목록에는 120건인데 내려받은 파일에는 118건이야. 빠진 두 건의 원인만 찾아줘. 코드는 아직 고치지 마.

이렇게 요청하면 목록과 파일에 적용된 필터를 비교해 대화로 답합니다. 원인이 확인되면 같은 대화에서 수정 범위를 정하고, 두 결과에 같은 항목이 담기는지 검증까지 맡길 수 있습니다.

- **시작하기** [설치](#새-과제에-붙이기) · [스킬 목록](#스킬-목록) · [요청 예시](#목표로-시작하기)
- **작업하기** [구현과 리뷰](#구현과-리뷰-진행-방식) · [설정과 이슈 조회](#설정-사용처와-이슈-근거-확인하기) · [실행 계획](#로컬에서-계획-확인하기)
- **참고 자료** [설치 환경과 Git 설정](#설치-환경과-git-설정) · [강제 장치](#강제-장치) · [플러그인 개발](#플러그인-개발-참고-자료)

## 새 과제에 붙이기

플러그인을 처음 연결한다면 **3번까지** 진행하세요. 4번과 5번은 필요할 때만 설정하세요.

1. **이 저장소를 복제합니다.** `project/`는 과제 폴더 밖에 두어도 됩니다.
2. **사용할 도구에 플러그인을 설치합니다.**

   **Claude Code**에서 두 명령을 차례로 실행합니다. 첫 명령에 복제한 폴더의 절대 경로를 넣으세요.

   1. `/plugin marketplace add <project 폴더의 절대 경로>`
   2. `/plugin install project@project`

   **Codex**용 [플러그인 매니페스트](.codex-plugin/plugin.json)는 복제한 폴더에 있습니다. Codex 설치 절차는 아직 검증하지 않았습니다.

3. **과제 폴더에서 [`/project:init`](skills/init/SKILL.md)을 실행합니다.** 작업 폴더와 문서 저장소를 지정하면 로컬 설정과 Git 훅이 준비됩니다. 원격 변경은 계정과 변경 계획을 확인한 뒤 승인하세요. 마지막 보고에서 **사람 몫**을 확인합니다.
4. **화면 시안이나 QA가 필요하면** 플러그인 환경에서 `pip install playwright`를 실행합니다. [시안 제작](tools/mockup/README.md)에는 `tools/mockup/`에서 `npm install`도 실행합니다. [화면 QA](milestone/screen-qa.md)에는 설치된 Chrome을 사용합니다.
5. **GitLab 봇을 쓰려면** [macOS 키체인에 토큰을 저장](#gitlab-봇-토큰을-키체인에-등록하는-방법)하고 `~/.config/project/user.toml`의 `agent_token_item`에 항목 이름만 적습니다.

[과제 폴더와 Git 훅 확인](#과제-폴더-구성과-git-훅-확인) · [도구별 지시 파일과 리뷰 격리](#도구별-지시-파일과-리뷰-격리-확인-결과)

### 스킬 목록

목표를 말하면 [`sessions`](skills/sessions/SKILL.md)가 다음에 쓸 스킬을 고릅니다. 직접 지정하려면 스킬 이름 앞에 `/project:`를 붙이세요.

설치 후 `sessions`나 `ontology`가 보이지 않으면 사용 중인 도구의 매니페스트([Claude Code](.claude-plugin/plugin.json) 또는 [Codex](.codex-plugin/plugin.json))에서 설치본과 복제한 저장소의 `version`을 비교하세요.

| 스킬 | 언제 쓰나요? |
| --- | --- |
| `init` | 새 과제를 설정하거나 `--check`로 설정을 점검할 때 |
| `sessions` | 요청에 맞는 작업과 검증 방법을 고를 때 |
| `ontology` | 설정·이슈·함수의 근거를 찾거나 [Markdown 위키](skills/ontology/wiki.md)에 변경 이유와 Git diff를 연결할 때 |
| `brief` | 막연한 요청을 문서와 코드에 근거한 설계 요청서로 정리할 때 |
| `plan` | 계획 파일을 점검하고 GitLab과 로컬 PM 도구를 연결할 때 |
| `council` | 제안한 안을 검증하거나 여러 대안을 논의할 때 |
| `ui-mockup` | 화면 시안을 HTML, PNG, 검토용 PPT로 만들 때 |
| `intake` | 안건을 검토하고 착수안을 확인받을 때 (0단계) |
| `design` | 기능 명세, 완료 조건, QA 시나리오를 작성하고 승인받을 때 (1단계) |
| `run` | 일감을 등록하고 구현, 검수, MR 작성, 검증과 QA를 진행할 때 (2~7단계) |
| `close` | 결과 시연, 병합, 인수인계와 회고를 진행할 때 (8~9단계) |
| `milestone` | 중단한 작업을 `이어서 <slug>`로 복원할 때 |
| `integration-test` | 개발이 끝난 뒤 여러 영역을 함께 구동하고 결과를 `integration-tests.md`에 남길 때 |

통합 테스트는 사용자가 직접 요청할 때 실행합니다. 워크 패키지에 자동으로 포함되지는 않습니다.

## 목표로 시작하기

화면 목록과 다운로드 결과가 다를 때처럼, 해결할 문제와 맡길 범위를 함께 말해 주세요.

### 원인만 조사하기

> 화면과 다운로드에서 적용하는 필터를 비교해 줘. 지금은 분석만 해 줘.

화면과 다운로드의 필터 차이를 설명합니다. 파일과 이슈는 그대로 둡니다.

### 관련 설정과 테스트 찾기

> 빈 값 처리 설정을 어디서 읽어? app#12에서 추가한 테스트가 지금도 남아 있어?

설정을 읽는 코드와 현재 남아 있는 테스트를 찾습니다. 실행 기록이 있다면 어느 커밋에서 나온 결과인지도 알려 줍니다. [설정 사용처와 이슈 조회 방법](#설정-사용처와-이슈-근거-확인하기)

### 규칙을 함께 정하기

> 필터가 비어 있으면 전체를 보여 줄지, 결과를 비울지 같이 정하자.

두 선택이 화면과 다운로드에 미치는 영향을 설명하고 결정을 기다립니다. “시안만 만들어 줘”라고 요청하면 검토용 시안까지 만듭니다.

### 승인한 설계 구현하기

> 승인한 필터 규칙을 적용하고, 목록과 파일에 같은 ID가 들어가는지 검증해 줘.

현재 단계와 승인 기록을 확인합니다. 공통 필터가 준비되면 독립적인 작업을 나눠 진행할 수 있습니다. 마지막에는 같은 커밋에서 양쪽의 ID를 대조합니다.

### 중단한 작업 이어가기

> 어제 하던 필터 작업 이어서 해 줘.

기록과 실제 작업 폴더를 대조합니다. 후보가 하나면 남은 작업부터 이어갑니다. 여러 개면 선택지를 보여 주고, 없으면 단서를 묻습니다. 진행 중인 워크 패키지는 시작할 때 고정한 플러그인 버전으로 마칩니다.

### 명령으로 바로 시작하기

스킬이 자동으로 선택되지 않으면 요청 앞에 `/project:sessions`를 붙이세요. 사용할 스킬을 알고 있다면 아래처럼 직접 부를 수 있습니다.

```text
/project:sessions 목록과 파일의 필터 차이를 분석만 해 줘.
/project:intake 빈 값 처리 규칙을 통일하고 양쪽의 ID를 비교해 줘.
/project:run 승인한 설계대로 구현하고 검증해 줘.
/project:milestone 이어서 <slug>
```

`<slug>`는 작업을 식별하는 이름입니다. 예시에 인용된 명령은 실행하지 않습니다. 서로 다른 대상에 대한 요청은 각각 처리하고, 한 대상에 대한 지시가 충돌하면 먼저 확인합니다.

## 구현과 리뷰 진행 방식

1. **착수와 설계** — 변경 범위를 정해 착수안을 승인받습니다. 이어서 완료 조건과 검증 방법을 담은 설계를 작성하고 승인을 받습니다.
2. **구현과 검증** — 승인한 범위에서 코드를 수정하고 완료 조건에 맞춰 테스트를 실행합니다.
3. **리뷰와 QA** — 작성자와 분리된 세션에서 코드와 검증 결과를 검토합니다. 수정이 필요하면 고친 커밋을 기준으로 다시 확인합니다.
4. **병합** — 검증 결과가 갖춰지면 사람이 변경 내역을 확인하고 병합합니다.

검토 역할마다 사용할 도구와 모델은 [개인 설정 예시](templates/models.toml)를 참고해 `~/.config/project/models.toml`의 `[roles]`에 지정할 수 있습니다. 예를 들어 `code_review`에 모델을 지정하면 첫 코드 리뷰와 수정 후 재검토에 같은 배정을 적용합니다. 배정이 없는 역할만 [모델 등급](council/models.md)에 따라 선택합니다.

### 요청부터 병합까지 흐름도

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

### council과 milestone

어떤 결정을 내려야 할 때는 [회의체(council)](council/README.md)를 사용합니다. 하나의 기능을 설계부터 병합과 회고까지 관리하는 작업 단위는 [워크 패키지(milestone)](milestone/README.md#단계-파일)입니다. 워크 패키지를 시작할 때 필요한 검토 수준을 정합니다.

| 지금 필요한 일 | 시작하는 방법 |
| --- | --- |
| 막연한 요구를 요청서로 정리 | `/project:brief` |
| 대안을 비교하거나 제안한 안을 검증 | `/project:council <안건>` |
| 요청서나 설계 문서로 개발 시작 | `/project:intake <문서>` |
| 화면 시안만 제작 | `/project:ui-mockup` |
| 워크 패키지 밖에서 수정 한 건을 검증 | 변경 전에 [짧은 경로](milestone/short-path.md) 확인 |
| 멈춘 작업 복원 | `/project:milestone 이어서 <slug>` |

### 검토 단계와 사람이 결정할 일

핵심 사실이 불분명하면 먼저 확인합니다. 그다음 [검토 단계](council/README.md#단계-고르기)를 고릅니다.

- **L0 실행** — 오타나 링크처럼 판단 없이 고칠 수 있으면 [Git 절차](rules/git-workflow.md)를 따릅니다.
- **L1 검토** — 이미 승인한 안의 범위와 착수 조건을 확인합니다.
- **L2 검증** — 새로 정할 사항에 대해 사람이 제시한 안을 검증하고 지적을 표로 정리합니다.
- **L3 회의** — 방향이 열려 있으면 대안을 비교하고 회의 결과를 요약합니다. 최종 결정은 사람이 내립니다.

[회의](council/meeting.md)에는 읽기 전용 `council-member`와 반론자 `council-isolated`가 참여합니다. 구현은 `implementer`, 실행과 측정은 `runner`, 시안은 `designer`가 맡습니다.

사람은 착수안과 설계, 병합, 회고, 예외를 결정합니다. 데이터 삭제, 인프라 변경, 고객에게 전달할 산출물처럼 되돌리기 어렵거나 비용이 큰 작업은 어느 단계에서든 먼저 사람의 승인을 받습니다. “알아서 해 줘”라는 요청으로 필수 승인을 생략할 수 없습니다.

## 설정 사용처와 이슈 근거 확인하기

새 과제에서는 [Obsidian 표준 위키](skills/ontology/wiki.md#새-과제-표준-템플릿)를 선택할 수 있습니다. 생성 요청 후 문서 저장소를 보관함으로 열고 `wiki/업무 지도.md`에서 시작하세요. 기본 초기화와 Git 작업은 위키를 자동 갱신하지 않습니다.

[`ontology`](skills/ontology/SKILL.md)는 과제 설정의 `workspace.repos`에 등록된 저장소를 조회합니다. 매번 현재 파일을 읽으므로 별도 색인이 필요 없습니다.

```text
/project:ontology 새 과제 표준 위키 만들어 줘
/project:ontology data.protected_globs를 어디서 읽고 검사에 어떻게 써?
/project:ontology app#12를 닫은 MR과 수정 전후의 테스트 근거를 찾아줘.
```

첫 요청은 설정을 읽는 Python 파일과 행을 찾습니다. 두 번째 요청은 GitLab 읽기 권한을 확인하고 이슈, 병합 요청(MR), 커밋과 테스트 기록을 대조합니다. **과거에 통과했는지, 지금도 테스트가 있는지, 다시 실행했는지**를 구분합니다. 조회 중에는 테스트를 실행하지 않습니다.

결과를 문서에 남기려면 기록할 문서를 지정하세요. 쓰기 승인과 문서의 독자 범위를 확인한 뒤 확인된 사실과 미확인 항목을 나눠 기록합니다.

### 터미널에서 직접 조회하기

1. 과제의 작업 저장소 루트에서 `git config --path --get project.config`를 실행합니다. 값이 없을 때만 같은 루트 기준으로 `../docs/project.toml`을 확인합니다.
2. 상대 경로는 작업 저장소 루트를 기준으로 절대 경로로 바꿉니다. 아래 `CFG`에 그 경로를 넣습니다.
3. 플러그인 루트에서 Python 3.11 이상으로 실행합니다. 형제 폴더 밖에 있는 등록 저장소는 매번 같은 `--repo NAME=절대경로`를 추가합니다.

```sh
CFG="/absolute/path/to/docs/project.toml"
python3 tools/ontology/cli.py scan --config "$CFG" --json
python3 tools/ontology/cli.py impact --config "$CFG" --key data.protected_globs --json
python3 tools/ontology/cli.py history --config "$CFG" --issue 'app#12' --json
```

- `scan`은 전체 사용처를, `impact`는 지정한 설정 키의 사용처를 찾습니다.
- `history`는 지정한 저장소의 현재 경로에 남은 행을 추적합니다. `app#12`와 `lib#12`를 구분합니다. 이름 변경 전 경로와 삭제된 참조는 추적 범위에서 빠집니다.

### 조회 결과 읽기와 누락 원인 확인

| 표시 | 의미 |
| --- | --- |
| `confirmed` | 고정된 커밋에서 설정을 직접 읽는 코드가 확인됨 |
| `provisional` | 설정이나 사용 파일이 작업 중이라 현재 파일 기준으로만 확인됨 |
| `candidate` | 함수 인자처럼 출처나 이슈 연결을 추가로 확인해야 함 |
| `unknown` | 근거를 확정할 수 없음 |
| `unavailable` | 등록 경로와 읽기 권한부터 확인해야 함 |

#### 작업 중인 파일

설정 선언과 사용처의 HEAD를 확인하세요. 설정이나 사용 파일이 HEAD와 다르면 해당 관계에 과거 커밋과 이슈를 연결하지 않습니다. `history`에서 `working_excluded`가 참이면 작업 중인 관계가 빠진 결과입니다.

#### 사용처가 비어 있을 때

사본이나 여러 변수명을 거쳐 값이 바뀌는지 확인하세요. 예를 들어 얕은 사본에서 꺼낸 값에 `+=`를 쓰면 참조가 누락될 수 있습니다. 상대 경로는 저장소 루트 기준이며 실행 시 작업 위치는 미확인입니다. 실제 동작과 이슈 연결은 별도로 대조합니다. 완료 조건(AC)은 [추적표](milestone/deliverables.md)에서 확인합니다.

#### 연결된 작업 트리

`.git`이 파일이거나 `commondir`가 있으면 조회를 보류합니다. 등록한 기본 체크아웃에서 다시 확인하세요. 연결된 작업 트리에만 있는 변경은 결과에서 빠집니다.

#### Git 설정과 보호 규칙

- 미추적 Python 파일에는 Git 제외 규칙을 적용합니다. `core.excludesFile`은 저장소 안에서 읽을 수 있는 일반 파일만 사용합니다. 선택 파일인 `.git/info/exclude`는 없어도 됩니다.
- 필요한 제외 규칙을 읽을 수 없거나 보호 대상이면 전체 조회를 보류합니다. Git 참조나 객체 파일이 보호 대상인 경우도 같습니다.
- 로컬 Git 설정에 `include`, `includeIf`, `core.worktree`, `mailmap.blob` 또는 외부 객체 저장소가 있어도 조회를 보류합니다. 보호 설정을 유지하고 허용된 범위에서 확인하세요.

## 로컬에서 계획 확인하기

플러그인 루트에서 Python 3.11 이상으로 아래 예시를 실행하면 세 일감 중 지금 시작할 수 있는 일을 확인할 수 있습니다.

```sh
python3 tools/sessions/cli.py plan tools/sessions/tasks.json --ledger tools/sessions/ledger.md
```

`demo#1`과 `demo#2`는 바로 시작할 수 있고, `demo#3`은 선행 작업이 끝날 때까지 기다립니다. 이미 승인한 고위험 변경인 `demo#2`에는 강화 검증이 붙습니다. [입력 예시](tools/sessions/tasks.json)를 복사해 두 번째 경로를 `ui/export/`로 바꾸면 첫 번째 경로와 겹쳐 대기합니다.

### 세션 도구 입력

`python3 tools/sessions/cli.py <모드> <입력.json>`은 읽기 전용입니다. 실제 도구 호출, 작업 트리 준비와 원장 갱신은 [주 세션](skills/sessions/SKILL.md)이 맡습니다. 원장은 일감별 진행 상태와 검증 결과를 모은 기록입니다.

#### 다섯 가지 모드와 종료 코드

- **entry** — [자연어 해석 규약](skills/sessions/SKILL.md)에 따라 작성한 목표와 진행 방식으로 다음 스킬, 답변, 대기 또는 L0 절차를 고릅니다. 파일 대신 `-`를 주면 표준 입력을 읽습니다.
- **route** — `{"purpose":"work","needs":["backend","frontend"]}`이면 한 세션에서 두 체크리스트를 읽습니다. 대안 탐색용 Fork는 `alternative`와 `copy_allowed:true`일 때만 허용합니다.
- **plan** — `--ledger <원장.md>`와 실행 시점 입력으로 시작 가능한 일감을 계산합니다. 원장 전체의 형식 검사는 [Draft 게이트](milestone/draft-gate.md)에서 합니다.
- **review** — 리뷰 후보를 고르고, 호출 후에는 같은 입력에 `evidence`를 추가해 판정 대상과 대조합니다.
- **compare** — 같은 조건에서 실행 방식에 따른 시간과 비용 차이를 계산합니다.

종료 코드 0은 계산 성공을 뜻합니다. 작업 승인과 테스트 결과는 따로 확인하세요. `review` 미통과는 1, 입력 오류는 2입니다.

#### plan 입력과 대기 조건

원장의 `## 일감` 표에서 단계, 상태, 결과와 의존성을 읽습니다. [입력 파일](tools/sessions/tasks.json)에는 일감별로 다음 값을 넣습니다.

- `paths` — 저장소 루트 기준 상대 경로
- `resources` — 원장 실행 메모의 공유 자원 이름. 같은 DB나 포트는 저장소가 달라도 같은 이름을 씁니다. 빈 배열은 공유 자원이 없음을 확인했다는 뜻입니다. 생략하면 직렬로 실행합니다.
- `approval` — 승인 원문 또는 기존 근거의 참조. 없으면 대기합니다.
- `risk` — 일반 변경은 `normal`, 고위험 변경은 `high`
- `state` — `idle`(미실행 또는 종료), `running`(실행 중), `unknown`(소유 불명), `interrupted`(환경 중단 후 종료 확인), `failed`(검증 실패)

첫 패키지와 복구는 `parallel:false`로 실행합니다. 중단된 일감부터 복구합니다. 검증에 실패했거나 검수부터 병합 직전까지 미완료인 일감과 경로 또는 자원이 겹치면 계속 기다립니다. 의존성이 순환하거나 누락되면 입력을 고친 뒤 다시 계산합니다.

#### review 입력 예시와 격리 확인

아래 이름은 예시입니다. `allowed`에는 개인 설정에서 허용한 모델을, `available`에는 실제로 쓸 수 있는 모델을 넣습니다. 이 예시는 작성 모델을 후보에서 제외합니다.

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

`exclude`는 `none`, `model`, `family` 중 하나입니다. `family`를 선택하면 `families`에 모델별 계열 이름도 넣습니다. `isolated`는 [격리 호출](council/isolation.md)의 자료와 호출 경로를 직접 확인한 뒤 적습니다. JSON만으로 격리 여부와 증거의 진위를 확인할 수 없습니다.

#### compare로 작업 시간 비교하기

같은 기준 커밋, 요구사항, 모델과 예산으로 실행 방식을 비교합니다.

- A는 현행 방식 재실행, B는 단일 세션, C는 B에 독립 검증을 추가한 경우입니다.
- Cprime은 일감별 세션을 직렬로, D는 같은 일감을 병렬로 실행합니다.

```json
{"B":{"minutes":10},"C":{"minutes":13},"Cprime":{"minutes":14},"D":{"minutes":8}}
```

이 예시에서 독립 검증은 3분, 세션 분리는 1분이 더 걸립니다. 병렬 실행은 직렬 실행보다 6분 짧습니다.

`minutes`, `tokens`, `retries`, `interventions`, `defects`는 뒤 그룹에서 앞 그룹의 값을 뺍니다. 누락한 값은 미측정입니다. 완료 조건 충족 여부와 중대 결함 누락도 따로 확인합니다. B는 폐쇄 실험 전용이며 운영 검증 절차는 생략할 수 없습니다.

## 설치 환경과 Git 설정

### GitLab 봇 토큰을 키체인에 등록하는 방법

Developer 권한의 봇 토큰을 준비합니다. **별도 터미널 앱**에서 아래 명령을 실행하세요. Claude Code의 `!`에서는 입력을 받을 수 없어 빈 값이 저장될 수 있습니다.

```bash
ITEM="project-gitlab-bot"
security add-generic-password -a "$USER" -s "$ITEM" -w
```

`-w` 뒤에 값을 붙이지 않으면 토큰을 두 번 묻습니다. 같은 터미널에서 아래 명령으로 접두사 일치 여부(1 또는 0)와 길이만 확인할 수 있습니다.

```bash
security find-generic-password -s "$ITEM" -w |
  awk '{print (substr($0,1,6)=="glpat-"), length($0)}'
```

위 예시의 항목 이름은 `project-gitlab-bot`입니다. [GitLab 쓰기 자격 증명](rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명)에서 계정과 권한 확인 절차를 볼 수 있습니다.

### 과제 폴더 구성과 Git 훅 확인

플러그인은 여러 과제에 공통으로 쓰는 작업 절차를 담습니다. 과제마다 달라지는 설정과 요구사항은 각 과제의 문서 저장소에서 관리합니다.

```text
<과제 폴더>/
├── docs/
│   ├── project.toml    # 함께 작업할 저장소와 검증 명령
│   └── work-method/    # 초기 설정 때 복사한 공통 규칙
├── app/                # 구현 저장소 예시
└── lib/                # 구현 저장소 예시
```

작업 저장소에서 아래 명령으로 설정 파일과 Git 훅 경로를 확인합니다.

```sh
git config --path --get project.config
git config --path --get core.hooksPath
```

훅 경로가 플러그인의 `harness/hooks`를 가리키지 않으면 플러그인 루트에서 [설치 스크립트](harness/install.py)를 다시 실행합니다. 아래 경로는 과제 설정 파일의 절대 경로로 바꾸세요.

```sh
python3 harness/install.py "/absolute/path/to/docs/project.toml"
```

설치 스크립트는 모든 저장소를 먼저 검사한 뒤에 씁니다. 기존 훅과 겹치는 저장소에는 아무것도 바꾸지 않고 `보류: <저장소> (사유)`와 복구 순서를 출력한 뒤 exit 1로 끝납니다. 겹치는 경우는 `.git/hooks`의 훅 파일(`*.sample` 제외), 이 플러그인 밖을 가리키는 `core.hooksPath`(빈 값·전역 설정 포함), 구판이 보관한 다른 경로, 다른 과제의 `project.config`입니다. 기존 훅을 자동으로 바꾸거나 지우지 않으므로 원래 훅의 차단은 그대로 남습니다. 관리자가 기존 훅을 정리한 뒤 다시 설치하세요. `--remove`는 현재 훅 경로가 이 플러그인 것일 때만 원래 값을 되돌립니다. `/project:init`과 `init.py --check`도 같은 판정을 씁니다. 쓰기 전에 상태만 보려면 `init.py --workspace <과제 폴더> --diagnose`를 실행합니다(읽기만 하고 원격은 조회하지 않음).

### 도구별 지시 파일과 리뷰 격리 확인 결과

초기 설정은 문서 저장소에 `work-method/AGENTS.md`를 둡니다. Claude Code에서는 저장소의 `CLAUDE.md`가 이 파일을 `@`로 불러옵니다. Codex에서는 저장소의 `AGENTS.md` 첫머리에서 이 파일을 먼저 읽도록 안내합니다.

| 도구 | 지시 파일 이름 |
| --- | --- |
| Claude Code | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/` |
| Codex | `AGENTS.md` |

Claude Code로 파일을 읽으면 해당 폴더와 상위 폴더의 `CLAUDE.md`가 함께 들어옵니다. 출력 원문은 하위 에이전트 대화 기록의 마지막 응답입니다. Codex의 출력 원문 위치는 아직 정하지 않았습니다.

| 도구 | 격리 | 못 막음 |
| --- | --- | --- |
| Claude Code | 확인함(2.1.326 (Claude Code), 툴 확인 시험) | 작업 경로 등 환경 정보, MCP 서버 지시문 |
| Codex | 미확인 | 환경 정보, MCP 지시문 (추정) |

[격리 수단과 호출 기록 위치](council/isolation.md#툴별-수단) · [툴 확인 시험](council/tool-check.md)

## 강제 장치

커밋이 거부되면 **Git 훅**, 병합 요청이 막히면 **CI와 서버**, 검토 호출이 거절되면 **모델 배정**을 확인하세요. 수동 검사는 담당자가 해당 단계에서 직접 실행합니다.

개념 번호(K1~K7)는 [구조 문서](STRUCTURE.md)를 따릅니다. 강제 장치가 없는 지시문을 어긴 경우에는 [작업 헌법](AGENTS.md) 원칙 6에 따라 관찰 파일에 기록합니다.

### Git 훅이 커밋을 거부할 때

거부 메시지에서 규칙을 확인하고 과제의 `project.toml`과 대조하세요.

| 규칙 | 개념 | 강제 장치 | 시점 |
| --- | --- | --- | --- |
| [보호 branch 직접 커밋 금지](rules/git-workflow.md#2-기준-branch) | K5 | `하네스` | pre-commit |
| [커밋 메시지 형식](rules/git-workflow.md#4-커밋-메시지) | K5 | `하네스` | commit-msg |
| [커밋 신원 일치](rules/git-workflow.md#4-커밋-메시지) | K5 | `하네스` | pre-commit |
| [보호 데이터 파일(확장자·경로) stage 금지](rules/git-workflow.md#4-커밋-메시지) | K5 | `하네스` | pre-commit |
| 큰 파일 커밋 금지 | K5 | `하네스` | pre-commit |
| [branch 이름 형식](rules/git-workflow.md#3-branch-이름) | K5 | `하네스` | pre-commit |
| [검증 푸시 저장소의 커밋 번호 = branch 번호](rules/git-workflow.md#검증-푸시-선택-저장소) | K5 | `하네스` | commit-msg |
| [검증 푸시: 합격 기록이 있는 HEAD만 같은 이름 origin branch로](rules/git-workflow.md#검증-푸시-선택-저장소) | K5 | `하네스` | pre-push |

- `[git]`의 `protected_branches`, `commit_pattern`, `identity`가 보호 브랜치, 메시지, 신원을 정합니다.
- `[data]`의 `protected_globs`와 `max_file_mb`가 보호 파일과 크기 제한을 정합니다.
- `[git] verified_push_repos`에 넣고 다시 설치한 저장소만 검증 푸시 규칙을 따릅니다. 푸시 전에 `harness/verify_push.py --repo <저장소> --plan <계획>`으로 검증합니다. 로컬 훅이 막는 규칙이며 서버에서 강제하지는 않습니다.
- 브랜치 이름은 [Git 절차](rules/git-workflow.md#3-branch-이름)에서 확인합니다.

### CI와 서버에서 병합 요청이나 push를 거부할 때

- **[MR 설명의 영역 산출물 줄](milestone/stages/3-5-build.md#5-mr) · K3** — [CI 템플릿](ci/mr-body.yml)을 사용하는 구현 저장소에서는 이 줄을 MR 파이프라인에서 검사합니다. 실패한 작업의 로그를 확인하세요.
- **[보호 브랜치 병합 권한](rules/git-workflow.md#merge는-사람이) · K5** — 마스터가 봇 토큰으로 쓰거나 push할 때 적용되는 서버 제한입니다. `user.toml`의 `agent_token_item`, GitLab 거부 응답과 기록 0절의 GitLab 주체를 실제 작성자와 대조하세요.

### Claude Code에서 검토 호출이 거절될 때

[검토 호출 모델 검사](council/models.md#검토-역할-호출) · K4 — Claude Code의 [PreToolUse 훅](hooks/hooks.json)은 `project:council-member`와 `project:council-isolated`가 실행되기 전에 배정을 확인합니다. `[roles]`를 설정했다면 호출에 역할 표시가 있는지, 요청한 도구와 모델이 해당 역할의 배정과 일치하는지 확인하세요.

### 단계별 수동 검사와 오류 확인

검사 스크립트는 [harness/checks](harness/checks/)에 있습니다.

#### 착수와 설계

- [판 고정 대조](milestone/stages/0-intake.md#0-안건-검토-확정) · K7 — 0단계 시작 때 마스터가 `fixed_tag.sh`로 `[plugin] fixed_tag`를 확인합니다. 종료 코드 1이면 판 차이, 태그 누락, 설치판 불일치 또는 설정 읽기 오류를 확인합니다.
- [QA 시나리오 대조](milestone/stages/1-design.md#완료-조건과-qa-시나리오) · K4 — 1단계에서 시나리오 작성 후 마스터가 `scenario_ctrl.py`로 ‘없음’ 표시와 대조 짝을 검사합니다. 종료 코드 1이면 해당 행을 확인합니다. 다양한 문구와 대조의 실효성은 사람이 확인합니다.

#### 검토와 테스트

- [격리 자료 준비](council/isolation.md#절차) · K4 — 마스터가 격리 호출용 묶음을 만들 때 `bundle.py`로 단계에 필요한 자료만 복사하고 규칙 사본 목록과 개수를 대조합니다.
- [완료 조건별 테스트](milestone/stages/3-5-build.md#4-검수) · K4 — 4단계 실행자와 병합 후 검증 담당자가 `ac_ids.py`로 `[verify]`의 테스트와 AC ID를 대조합니다. 종료 코드 1 또는 2이면 검사 출력을 확인합니다.
- [규칙 파일 분량과 누락](milestone/README.md#단계-파일) · K7 — 플러그인 규칙을 바꾸면 구동 측정 때 마스터가 `stage_read.py`를 실행합니다. 종료 코드 1이면 빠진 것, 안 쓰는 것, 중복과 분량 예외를 확인합니다. 종료 코드 2는 입력 오류입니다.

#### 7단계 종료 후 Draft 해제 직전

- [Draft 게이트](milestone/draft-gate.md#draft-게이트) · K4 — 마스터가 `draft_gate.py`로 `[git]`의 `host`, `group`, `ledger_repo`를 사용해 검사합니다. 종료 코드 1 또는 2이면 출력과 원장 Draft 게이트 줄의 스냅숏 SHA-256을 확인합니다. 면제 대상은 미확인 또는 빈 판정뿐입니다.
- [원장 스키마](milestone/templates/milestone-ledger.md) · K3 — 같은 검사에서 템플릿 머리말의 형식별 스키마를 적용합니다. `일감` 표의 열과 유형·상태·MR, `MR별 판정 head`의 관계, `AC 판정 표 (정본)`의 열과 판정을 확인합니다. 종료 코드 2이면 메시지의 허용 값을 확인합니다.

## 플러그인 개발 참고 자료

- [작업 헌법](AGENTS.md) · [워크 패키지](milestone/README.md) · [구조와 확장 지점](STRUCTURE.md) · [Git 절차](rules/git-workflow.md) · [커밋 신원](rules/git-identity.md)
- [설계·구현·리뷰 원칙](rules/engineering-principles.md) · [데이터 분석과 AI 평가 원칙](rules/data-ai-principles.md)
- [플러그인 설계와 결정 기록](https://gitlab.am.micube.dev/project-plugin/docs) · [문서 저장소 분리 결정](https://gitlab.am.micube.dev/project-plugin/docs/-/blob/dev/adr/ADR-021-plugin-group-docs-repo.md)

플러그인 자체를 수정할 때 Git 훅과 검증 명령은 문서 저장소의 `project.toml`을 사용합니다. 경로는 `git config project.config`로 확인하세요.

## 호출 예산과 검수

워크 패키지 안에서 반복 실행을 줄일 때 사용한다. 기본은 기존 절차다. 원장이 없는 [짧은 경로](milestone/short-path.md)와 hotfix는 그대로 둔다.

### 언제 간소화할 수 있나

마스터가 아래 입력을 대조하고 선택 이유를 기록 0절에 남긴다. **구현 저장소 하나, 기존 기준으로 양성·음성 재현 가능, 변경 영향이 분명하고 명령과 결과가 고정된 경우**에만 착수 때 사람에게 간소화를 제안한다. 새 깊음 기능, 별도 산출물 검토, 화면 관찰이나 아래 위험이 있으면 기존 절차다. 입력이 모호하거나 작업 중 달라져도 기존 절차로 돌아간다.

승인한 경로에서는 현재 대화에서 설계·시나리오 작성, 구현과 수정을 이어간다. 고정 명령을 하네스가 실행한다. 첫 통과 시 별도 역할은 격리된 코드 리뷰와 최종 QA 각 1회가 목표다. 착수·설계 끝·병합·회고·예외의 사람 승인, 실제 증거와 Draft 게이트는 유지한다. 수정본의 [직접 확인](milestone/stages/1-design.md#설계-수정본-재확인)은 사람이 판단한다. 모델 호출 수로 품질이나 총비용을 추정하지 않는다.

### 호출 전 대조

플러그인 루트에서 `python3 harness/checks/review_cost.py <작업> <입력.json>`을 실행한다. 입력은 실행 폴더에서 기존 기록을 읽어 만든다. 이 도구는 읽기 전용이다. 종료 코드 0도 승인을 뜻하지 않는다. 최상위 `status`가 보류·미확인·비교 불가이면 1, 잘못된 입력은 2다. `usage`는 단계별 집계, `transfer`는 전송량 계산이 끝나면 0일 수 있다. 누락된 금액은 단계별 출력과 `transfer`의 `cost.status`에서 따로 확인한다.

**결정 기록 QA**는 `python3 -m unittest discover -s harness/tests -k f_pl_27_ac11 -v`로 실행한다. 출력의 `DECISION_QA_OUT=` 뒤가 이번 실행의 임시 폴더다. 경로를 미리 지정하려면 빈 폴더를 환경 변수 `DECISION_QA_OUT`에 넣는다. 기존 사례는 덮어쓰지 않는다. 합성 자료만 남으며 실제 위키는 건드리지 않는다.

설계의 절차 B는 이 폴더 아래 각 사례의 `source`, `before`, `after`를 비교한다. 먼저 `control`에서 표식 세 개를 확인하고 PM 유무는 `pm`·`no-pm`, 요청·승인 부재는 `requested`·`approved`, 권한은 `readable`·`audience_ok`, 대화 전문은 `transcript`에서 확인한다.

**scope** 예시. 위험 항목을 빼면 기본 경로로 보낸다.

```json
{"package":true,"one_repo":true,"existing_criteria":true,"positive_and_negative":true,
 "fixed_commands":true,"replayable":true,"impact_known":true,
 "contract":false,"auth":false,"migration":false,"shared_hook":false,
 "approval":false,"draft":false,"architecture":false,"screen":false,"deliverable":false}
```

**budget** 예시. 상한 2회에서 1회 사용, 다음 1회, 그 뒤 필수 1회이므로 실행 전에 보류한다. 마스터 한 명이 병렬 묶음 전체를 대조하고 기록에 미리 예약한 뒤 시작한다. 다른 작업의 상한을 가져오지 않는다.

```json
{"limit":2,"runs":[{"id":"design-1","phase":"after","kind":"model"}],
 "reserved":[],"next":["review-1"],"remaining":["qa-1"]}
```

- 시작할 때마다 고유 ID를 발급한다. 실행 후 실패·시간 초과와 재시도도 각각 1회다. 내부 턴, 주 대화, 시작 전 설정 실패, 셸 명령은 별도로 집계한다. 같은 실행 결과의 재수집은 중복 제외한다. 시작하지 않은 예약 취소만 반환한다. 재개 시 시작·예약 기록이 불완전하면 복원 전까지 호출하지 않는다.
- `usage`에는 같은 runs를 준다. phase는 before/after, kind는 model/main/shell/preflight다. 각 행에는 duration_ms와 turns, usd, inputTokens, cacheCreationInputTokens, cacheReadInputTokens, outputTokens 중 확인된 값만 적는다. Claude Code는 선별한 완료 레코드를 result에 줄 수 있다. 추론량을 출력에 다시 더하지 않는다. 민감한 원문이나 인증값은 제외한다.
- `reviewers`는 roles, affected, unresolved 역할 목록과 evidence_unchanged(기존 검토 근거 유지), shared_change(공통 규칙·계약·승인·훅 변경), identical(동일 판본과 입력), implementation_changed로 필요한 역할을 고른다. 새 구현 head에서 검수도 다시 실행한다.
- `independence`는 head, author/reviewer/qa의 각 id·context·head와 두 판정자의 isolated·evidence를 대조한다. control로 양성 대조를, screen이 참이면 observed·capture로 실제 관찰과 캡처를 확인한다. 도구 접근 기록과 원출력을 사람이 별도로 대조한다.
- `compare`의 baseline/current에는 동일 change·tests, 검출한 defects 목록, measured, currency(USD), main·before·after별 금액 배열, duration_ms, retries를 쓴다. 도구가 제공한 범위가 다르거나 중복을 제거할 수 없으면 measured를 false로 둔다. 주 대화가 빠지면 전체 절감은 미확인이다. 달러는 반올림 전 합산 후 소수 넷째 자리로 표시한다. 비용·시간·재시도는 따로 비교한다.
- `transfer`의 full/reduced는 finding, contract, failure, paths, source를 포함한 문자열 값의 자료 묶음이다. reread는 다시 읽은 문자열 목록, missed는 주요 결함 누락 여부다. 재조회한 바이트도 포함한다. tokens는 제공된 측정만 적는다. 총비용을 비교하려면 baseline/current도 필요하다.

### 사람이 재확인한 범위

**recheck**는 지적별 기록을 대조한다. 사람이 명시한 묶음의 ID를 개별 결정으로 옮긴다. 해소 의사가 명확한 원문을 대조한 경우에만 explicit을 true로 적는다. 아래 입력은 일부만 확인한 예시다. record에는 판단 당시의 target·findings·groups 사본도 모두 필요하다. 문서·근거·역할·규칙이 바뀌면 과거 결정을 옮기지 않는다. 사용자 문구의 진위, 근거의 유효성과 비용 승인은 이 도구로 확인할 수 없다.

```json
{"stage":"design","first_review":true,"blockers":[],"unknowns":[],"new_scope":false,"author":"author",
 "target":{"repo":"group/docs","mr":"7","rules":"v1","evidence":"report-1","base":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","head":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"},
 "findings":["C1","Q2"],"groups":{"A":["C1"],"B":["Q2"]},
 "record":{"human":true,"explicit":true,"reviewer":"person","source":"message-2","quote":"A 해소, B 보류","decisions":{"C1":"해소","Q2":"보류"},
 "target":{"repo":"group/docs","mr":"7","rules":"v1","evidence":"report-1","base":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","head":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"},
 "findings":["C1","Q2"],"groups":{"A":["C1"],"B":["Q2"]}}}
```

### 고정 명령 검수

Bash 환경에서 승인된 설정과 승인 당시 명령 사본을 대조한다. 신뢰할 수 있는 설정만 사용한다. 승인받은 커밋을 별도 작업 트리에 준비하고 모든 닫는 이슈마다 `--issue`를 반복한다. 아래 환경 변수는 승인한 범위로 채운다. 원격 이슈나 모델 응답을 셸 명령으로 실행하지 않는다.

```bash
python3 harness/checks/fixed_verify.py --root "$TREE" --head "$HEAD_SHA" \
  --config "$CONFIG" --repo "$REPO" --approved "$APPROVED_COMMAND_FILE" \
  --timeout "$SECONDS_LIMIT" --issue "$ISSUE_FILE" --out "$NEW_RUN_DIR"
```

`--out`은 작업 트리 밖의 새 폴더다. verify와 이슈별 AC 검사 전체에 하나의 제한 시간을 적용한다. 제한이 없거나 명령·head·출력이 다르면 미확인이다. 자동 재시도는 없다. 실패는 1, 미확인은 2다. 환경과 근거를 복구한 뒤 새 실행 ID를 쓴다. 같은 인자에 `--inspect`를 붙이면 재실행 없이 출력 해시와 상태를 대조한다. 원장에는 실행 ID, 시각, head, 원출력과 evidence.json의 고정 링크를 남긴다. 해시는 파일 변경 대조용이다. 실행 주체의 독립성과 증거 내용은 따로 확인한다.
