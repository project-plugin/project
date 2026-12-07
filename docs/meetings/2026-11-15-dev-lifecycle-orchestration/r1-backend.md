# 독립 의견: BE (이번 회의에서는 구현 에이전트 관점)

- 회의: 2026-11-15-dev-lifecycle-orchestration
- 모델·effort: Opus 5.5 / medium

결정 질문마다 한 줄씩 쓴다. 다른 멤버의 의견은 보지 않은 상태에서 썼다.

| 결정 질문 | 입장 | 근거 (출처) | 전제 (사실이라고 가정한 것) | 우려 (심각도) |
| --- | --- | --- | --- | --- |
| 1 | **조건부 충족.** 단계 골격(0~9), 기능 원장, implementer의 멈춤 규칙, 리뷰어·QA 입력 격리, QA 원인 분류표는 그대로 쓴다. 다만 구현 에이전트가 **받는 입력**(저장소 issue 템플릿이 없다), **돌려주는 보고**(자유 형식), **재작업 때 받는 입력**(정의 없음)이 비어 있다. 지금 상태로는 "issue 본문만 읽고 작업"할 수 없다. 조건: (1) 저장소 issue(작업 지시서) 템플릿 신설, (2) 구현 보고를 구조화된 형식으로, (3) 재작업 입력 묶음 정의, (4) "하네스=테스트·lint"라는 문서상 주장과 실제 하네스를 맞춘다 | 저장소 issue 내용은 `milestone/README.md:162`에 한 줄로만 있고, `milestone/templates/`에는 design-v0·design-spec·feature-ledger·milestone-log만 있음(저장소 issue 템플릿 없음). `milestone/README.md:163` "issue 본문만 읽고 작업할 수 있게 쓴다"를 받쳐 줄 형식이 없음. `agents/implementer.md:25`와 `milestone/README.md:187`은 하네스가 "hook·테스트·lint"라고 하지만, 실제 검사는 `harness/checks/pre_commit.py`·`commit_msg.py`의 5가지(보호 데이터, 큰 파일, 보호 branch, 신원, 메시지 형식)뿐임(`project/README.md:43-51`) | 구현 저장소에 테스트·lint 실행 체계가 아직 없다(추정. 구현 저장소는 읽지 않았다) | **major**: 구현 에이전트가 "하네스 통과"라고 보고해도 테스트·lint는 검증되지 않은 상태. 원칙 2(미확인을 통과로 쓰지 않는다)와 부딪힌다 |
| 1 (책임 중복·공백) | 구현 배정의 "역할(AI 모델러·BE·FE)"이 implementer와 겹치는데 뜻이 정해져 있지 않다. 역할 파일은 회의용이고 출력이 opinion.md라서, 구현자에게 그대로 넘기면 형식이 충돌한다. 역할 파일은 구현자의 **자기 점검 체크리스트로만** 쓴다고 정하자. 리뷰어는 diff를 받는다고 돼 있지만 council-member에는 Bash가 없어 `git diff`를 직접 돌릴 수 없다. 그러니 diff를 누가 어디에 만들어 넘기는지가 비어 있다 | `milestone/README.md:163`(역할과 모델 등급을 원장에 적는다), `council/roles/backend.md:12`(출력이 독립 의견), `agents/council-member.md:4`(`tools: Read, Grep, Glob`), `council/roles/reviewer.md:10`(입력: diff) | 리뷰어를 council-member로 부른다(`council-member.md:3`에 reviewer가 들어 있음) | **major**: 리뷰 입력을 만드는 사람이 정해지지 않아 4단계가 시작되지 않거나, 마스터가 그때그때 다르게 만든다 |
| 2(a) | 순서는 유지한다. 다만 **3단계 진입 조건을 기계적으로 확인할 수 있게** 강화한다. 해당 기능의 `설계 미정` 0건, 계약 `확정`과 샘플 데이터 존재, 저장소 issue마다 쓰기 범위(파일·디렉터리) 선언과 겹침 없음, 테스트 실행 명령 존재. 순서 변경 제안 하나: 3단계가 끝나면 branch를 **바로 push**하고 Draft MR을 연다. 그러면 4단계 리뷰어가 MR diff를 입력으로 받을 수 있고, 로컬 worktree 손실 위험도 사라진다. 지금은 리뷰가 끝난 뒤인 5단계에서야 MR이 생긴다 | 현재 설계 예시가 3단계 진입 조건을 못 넘는다. `docs/design/ax-model/ldi-head-af-trend.md:25` "레시피 키로 정규화한다(구현 시 확인)", `:34` "PELT(또는 CUSUM)"은 결과에 영향을 주는 선택인데 구현자에게 넘어가 있다. `:70-73` "열린 질문"은 `설계 미정` 표 형식이 아니다. 계약 `docs/contracts/ldi-model-output.md:3`은 상태가 `draft`다(`milestone/README.md:164`에 따르면 병렬 시작 불가). 순서: `milestone/README.md:183-197` | 이 예시 문서는 design-spec 템플릿 이전에 쓴 것이다(추정. 머리에 기능 ID가 없다) | **major**: 진입 조건이 사람 눈에만 기대면, 구현자는 시작하자마자 빈칸 규칙(`implementer.md:24,30`)으로 멈춘다. 결국 병렬 구현이 직렬 질의응답이 된다 |
| 2(b) | **마스터만 GitLab에 쓴다.** 구현자는 로컬에서 구조화된 보고를 돌려주고, 원장 댓글·issue·MR은 마스터가 보고를 받아 기록한다. 분해 단위는 "저장소 issue 1개 = 구현자 1회 실행 = branch 1개 = 쓰기 범위 1개"로 한다. 상태는 원장(GitLab)에 두고, 구현자의 보고 원문은 회수용으로 `[docs] plans` 옆에 파일로 남긴다(GitLab 장애 때도 이어받을 수 있게) | 지금은 구현자가 원장에 직접 댓글을 단다(`implementer.md:26`, `milestone/README.md:181`). git 절차상 glab이 실패하면 branch·커밋을 하지 말아야 한다(`rules/git-workflow.md` 1절). 그러면 GitLab 인증 하나가 병렬 구현자 전부를 멈춘다. 본문 입력의 인코딩 함정(같은 문서 7절)도 구현자마다 반복된다. 진행 중에 원장 멈춤을 확인하라는 규칙(`milestone/README.md:179`)은 한 번 실행하고 끝나는 서브에이전트가 지킬 수 없다(실행 중에 원장을 다시 읽는 계기가 없다) | 서브에이전트는 실행 중에 외부 상태를 폴링하지 않는다(추정. 툴 동작 기준) | **major**: 쓰는 주체가 여럿이라 실패 지점이 늘어난다. 멈춤 전파 규칙은 사실상 작동하지 않는다 |
| 2(c) | 공통 원본은 **기능 명세(design-spec)** 하나로 둔다. 완료 조건에 ID(`AC-F-<영역>-<번호>-<n>`)를 붙여 명세 §5에만 쓰고, 원장·저장소 issue는 ID와 링크로만 참조한다(복사 금지). 계약은 사람이 읽는 md 옆에 **기계 검증용 스키마와 샘플 파일**을 두고, md 표와 스키마가 같은지는 하네스로 검사한다. 저장소 issue(작업 지시서)는 Agent-readable 문서이고, 명세·계약 기준 커밋을 고정해 적는다 | 지금은 완료 조건이 세 곳에 따로 쓰인다. `design-spec.md:33-36`(§5), `feature-ledger.md:18-22`, 저장소 issue(`milestone/README.md:162`). 구현자는 어느 것이 기준인지 알 수 없고, 서로 달라지면 리뷰어·QA와 다른 기준으로 일하게 된다. 계약 `ldi-model-output.md:10-17`에는 컬럼 이름과 설명만 있고 타입·단위·허용값 형식(예: `date` 형식, `score` 범위, `side` 값)이 없다. 계약 템플릿도 없다(`milestone/templates/` 목록) | 스키마 형식(JSON Schema 등)은 스택 결정이라 범위 밖이다. 원칙만 정한다 | **blocker**(병렬 구현 한정): 생산자와 소비자 구현자가 각자 계약 md를 해석하면 계약 불일치가 6단계 통합 구동에서야 드러난다. BE 역할 기준으로 계약 불일치 위험은 blocker다 |
| 2(d) | 추적 사슬은 `기능 ID → AC ID → 테스트 이름 → 커밋 본문 trailer → MR → 원장 판정`으로 둔다. 구현자 보고에 **읽은 설계·계약의 docs 커밋 해시**를 적게 한다. 설계가 바뀌면 마스터가 그 해시보다 오래된 기준으로 진행 중인 issue를 찾아 재검토 대상으로 표시한다. 커밋 신원이 모두 사람 계정으로 강제되므로, 어느 에이전트·모델이 썼는지는 커밋 본문 trailer(`Agent:`, `Refs: F-…, AC-…`)로 남긴다 | 테스트 이름에는 기능 ID만 넣는다(`milestone/README.md:177`, `implementer.md:23`). 그래서 AC 단위로는 어느 테스트가 무엇을 증명하는지 알 수 없다. `commit_msg.py:21-28`은 첫 줄만 검사하므로 본문 trailer와 충돌하지 않는다. `pre_commit.py:38-42`가 신원을 `[git] identity` 하나로 강제한다(`docs/project.toml:24`). 그래서 에이전트 작업과 사람 작업이 커밋으로 구분되지 않는다 | 설계 문서는 docs 저장소의 git 이력으로 버전이 관리된다(`docs/design/README.md:3,17`) | **major**: 설계 변경을 전파할 기준점(어느 버전으로 구현했는가)이 없다 |
| 2(e) | (1) **쓰기 범위 선언**: 저장소 issue에 소유 경로와 읽기 전용 공유 경로를 적는다. 같은 저장소의 issue끼리 쓰기 범위가 겹치면 병렬로 하지 않고, 공유 모듈을 먼저 만드는 선행 issue로 떼어 직렬로 둔다. (2) **worktree 위치**를 정한다. 구현자 지시가 `../project/` 상대 경로에 기대므로(`implementer.md:7`), worktree 경로와 project·docs 절대 경로를 입력 묶음에 넣는다. (3) **rebase 규칙**: 같은 저장소에서 앞 MR이 merge되면 뒤 branch는 rebase하고 테스트를 다시 돌린다. 충돌을 해결하면서 코드가 바뀌었으면 리뷰를 다시 받는다(바뀐 부분만). 원장 QA는 전체를 다시 돈다. (4) **재작업 상한**: issue당 구현 실행은 첫 실행 포함 3회(리뷰 blocker 수정 2회와 맞춤). 같은 지적이 두 번 되풀이되면 회차가 남아 있어도 바로 사용자에게 올린다. (5) **예산**: issue마다 턴·토큰·시간 상한을 둔다. 넘으면 부분 결과와 `budget_exceeded` 상태로 돌려준다 | worktree 규칙은 "나눈다" 한 줄뿐이다(`milestone/README.md:174`, `implementer.md:16`). merge 순서는 저장소 사이 순서만 다룬다(`milestone/README.md:165`). 같은 저장소 안의 순서나 rebase 뒤 재검증은 정의가 없다. 계약상 세 모델이 같은 산출 테이블에 쓰므로(`ldi-model-output.md:8,21`), trend·monitor·alignment issue가 공용 출력 모듈을 함께 고칠 가능성이 크다(추정). 상한은 blocker 수정 2회(`:191`)와 QA 반려 2회(`:232`)만 있고, major 지적이나 비용·시간 상한은 없다 | git worktree는 `.git/config`를 공유하므로 `core.hooksPath`·`project.config`도 worktree에서 그대로 적용된다(추정. `extensions.worktreeConfig`를 쓰지 않을 때. 실행해서 확인하지 않음) | **major**: 같은 저장소 안의 충돌은 지금 구조에서 사람이 merge할 때야 드러나고, rebase 뒤의 코드는 리뷰·QA를 거치지 않은 상태가 된다 |
| 3 | 사람이 반드시 승인할 곳: 0단계 착수안, 1단계의 `설계 미정` 해소와 AC 확정, 2단계에서는 **issue 본문 하나하나가 아니라** "기능·AC·저장소 분해·쓰기 범위·merge 순서" 요약표, 8단계 merge, 상한 초과 판단. 에이전트 교차 검증으로 대신할 곳: 3~7단계 안의 재작업 반복(리뷰→수정, QA 결함 중 구현 결함 분류). Git: 기능 branch에 커밋·push하고 Draft MR을 만드는 것까지는 자동(마스터가 단일 주체), Draft 해제는 QA 통과 뒤 마스터, merge는 사람. 구현자와 리뷰어가 맞설 때는 구현자가 설계 근거를 달아 `지적 이의`를 낼 수 있게 하고, 마스터가 설계 문구로 판정한다. 설계 문구로 판정할 수 없으면 `설계 미정`으로 사람에게 올린다 | 2단계 컨펌(`milestone/README.md:34,166`) 대상이 "원장 전체"라서, 사람이 issue 본문까지 읽게 되면 병목이 된다. 구현자에게는 리뷰 지적에 반박할 출력이 없다(`implementer.md:44-52`에 이의 항목 없음). 그래서 틀린 지적도 받아들여 고치거나, 회차를 다 써서 사람에게 올라간다. merge 금지는 규칙만 있고 하네스는 push를 막지 않는다(hook은 pre-commit·commit-msg 두 개뿐: `harness/hooks/`, `install.py:46`). `--no-verify`도 규칙으로만 막는다 | GitLab 서버에 `main` 보호 설정이 걸려 있다(추정. 서버 설정은 확인하지 않음) | **major**: 반박 경로가 없어 무한 수정 루프로 가거나 사람에게 불필요하게 올라간다. push·merge 통제가 서버 보호 설정에만 기대는데, 그 설정은 미확인이다 |

## 권장안

### 1. 구현 에이전트가 받아야 할 입력 (저장소 issue = 작업 지시서, Agent-readable)

`milestone/templates/repo-issue.md`를 새로 만든다. 마스터가 채우고, 구현자는 이 본문과 거기서 링크한 파일만 읽는다. 필드는 다음과 같다.

| 필드 | 내용 | 없으면 생기는 일 |
| --- | --- | --- |
| 식별 | 저장소, issue 번호, 기능 ID, 원장 링크, branch 이름, worktree 절대 경로 | 상대 경로 `../project`가 worktree 위치에 따라 깨진다 |
| 기준 버전 | 기능 명세·계약 경로와 **docs 커밋 해시** | 설계 변경을 전파할 수 없다 |
| 맡는 AC | `AC-F-…-n` ID 목록(본문 복사 금지, 명세 §5 링크) | 기준이 세 곳으로 갈라진다 |
| 쓰기 범위 | 고쳐도 되는 경로 glob / 읽기만 하는 공유 경로 / 건드리면 안 되는 경로 | "issue 범위 밖 파일"(`implementer.md:33`)이라는 멈춤 조건을 판정할 수 없다 |
| 선행·후행 | 이 issue가 기대는 issue, 계약 산출물(생산자 쪽이면 샘플 출력 파일을 만들 의무) | 소비자 쪽이 가짜 입력을 각자 만든다 |
| 실행 방법 | 설치, 테스트, lint, 구동 명령. 통과 기준(exit code) | "테스트 통과"를 보고할 근거가 없다 |
| 테스트 데이터 정책 | 사례 테스트에 쓸 데이터 형태와 위치. 커밋할 수 있는 형식 | `docs/project.toml:29-34`가 `*.csv`·`*.parquet`을 저장소 어디서든 막는다(`allow_globs = []`). 설계 사례(`ldi-head-af-trend.md:44-52`)를 회귀 테스트로 만들 fixture를 CSV로 커밋하려 하면 하네스에 막히고, 구현자는 "고칠 수 없는 하네스 차단"으로 멈춘다 |
| 확정된 결정 | 이 issue에 적용되는 `설계에 추가한 결정`, `설계 미정` 0건 확인 | 시작하자마자 멈춘다 |
| 예산 | 최대 턴·토큰·시간, 모델 등급 | 끝없이 돈다 |
| 자기 점검 | 해당 역할 파일(backend.md 등)의 체크리스트를 **점검용으로만** 쓴다고 명시 | 역할 파일의 출력 형식(opinion.md)과 충돌한다 |

### 2. 결과 보고 형식

`implementer.md:44-52`의 자유 형식 목록을 아래 고정 형식으로 바꾼다. 마스터가 그대로 읽어 원장 표를 갱신할 수 있게 한다.

- `status`: `done` / `stopped` / `budget_exceeded`
- `stop_reason`(멈췄을 때): `design_undecided` / `contract_change` / `harness_blocked` / `out_of_scope_write` / `review_dispute`. 근거(파일:줄, 설계 절)를 함께 적는다.
- `base`: branch, 시작 커밋, 마지막 커밋, docs 기준 해시
- AC 표: `AC ID | 구현 여부 | 증명 테스트 이름 | 실행 명령 | 결과(통과/실패/미확인)`
- 실제로 돌린 명령과 exit code. 돌리지 않은 것은 `미확인`.
- 바꾼 파일 목록과 쓰기 범위 밖 여부(마스터가 diff와 기계적으로 비교한다)
- 설계에 추가한 결정
- 6단계용 구동 방법(재현 명령). 지금은 마스터가 원장의 "구동 방법"을 채우지만(`feature-ledger.md:35`), 가장 잘 아는 쪽은 구현자다.
- 리뷰 지적별 처리(재작업 때): `지적 # | 수정함 / 이의(근거) | 커밋`

### 3. 병렬 작업 충돌 방지

1. **분해 규칙**: 2단계에서 같은 저장소 issue들의 쓰기 범위를 서로 겹치지 않게 나눈다. 겹치면 공유 부분(예: 공용 산출 테이블 기록 모듈, 추정)을 선행 issue로 떼어 먼저 merge한다. 원장의 merge 순서에 **저장소 안 순서**도 적는다.
2. **기계 검사**: 구현자 보고의 바뀐 파일 목록을 issue의 쓰기 범위와 비교한다. 처음에는 마스터가 하고, 반복되면 하네스로 승격한다(pre-commit에서 branch 이름 → issue → 허용 경로).
3. **worktree**: 위치 규칙을 하나로 정한다(예: workspace 바로 아래의 형제 폴더). 경로는 입력 묶음에 절대 경로로 넣는다. hook·`project.config`가 worktree에서도 적용되는지는 첫 마일스톤 시작 전에 한 번 실행해서 확인한다(지금은 추정).
4. **계약 선행**: 생산자 issue는 계약 스키마에 맞는 샘플 출력을 산출물로 내야 한다. 소비자 issue는 그 샘플(또는 2단계에서 마스터가 만든 샘플)로 테스트한다. 계약이 `draft`면 병렬로 시작하지 않는 기존 규칙(`milestone/README.md:164`)은 유지한다.
5. **rebase 뒤 재검증**: 앞 MR이 merge되면 뒤 branch는 rebase하고 테스트를 다시 돌린다. 충돌을 해결하면서 코드가 바뀌었으면 그 부분만 다시 리뷰한다. 원장 QA는 다시 돈다. 이 규칙이 없으면 사람이 merge하는 것은 리뷰·QA를 받지 않은 코드다.

### 4. 재작업 루프에서 막히는 지점

| # | 막히는 지점 | 근거 | 제안 |
| --- | --- | --- | --- |
| 1 | 재작업 때 구현자가 새 컨텍스트로 뜨면 무엇을 받는지 정의가 없다 | `implementer.md:3` "같은 branch에서 고친다"만 있음 | 재작업 입력 묶음 = 원래 작업 지시서 + 이전 보고 + 리뷰 표(또는 QA 결함과 마스터의 원인 분류) + 현재 branch 끝 커밋 |
| 2 | 리뷰어가 회차마다 새 컨텍스트에서 다시 보면, 처음 보는 새 지적이 계속 나와 끝나지 않을 수 있다 | `milestone/README.md:188,191`. 재리뷰 범위는 QA 반려 경로에만 "바뀐 부분"으로 적혀 있음(`:223`) | 재리뷰는 이전 지적이 풀렸는지 + 지난 리뷰 뒤의 diff만 본다. 그 밖의 새 지적은 새 코드의 blocker만 받는다 |
| 3 | 구현자가 지적에 반박할 수 없다 | `implementer.md` 보고 형식에 이의 항목 없음 | `review_dispute`를 둔다. 마스터가 설계 문구로 판정하고, 판정할 수 없으면 `설계 미정`으로 사람에게 올린다 |
| 4 | major 지적에는 상한이 없다 | `milestone/README.md:191`은 blocker만 다룸 | issue당 구현 실행 상한 3회를 심각도와 상관없이 적용한다 |
| 5 | 리뷰 입력인 diff를 만드는 주체가 없다. 리뷰어 에이전트는 git을 돌릴 수 없다 | `council-member.md:4` | 3단계가 끝나면 push하고 Draft MR을 연다. 마스터가 MR diff(또는 `git diff base..head` 결과 파일)를 리뷰어에게 넘긴다 |
| 6 | 하네스에 테스트·lint가 없는데 "하네스 통과"가 4단계 첫 관문이다 | `project/README.md:43-51` vs `milestone/README.md:187` | 저장소별 테스트·lint 명령을 작업 지시서에 적는다. 마스터가 구현자와 별도로 한 번 더 실행해 판정한다(구현자 자기 판정 금지 원칙과 맞춤). CI가 생기면 CI로 넘긴다(승격 대기 항목) |
| 7 | 한 저장소 issue에서 `설계 미정`으로 멈추면 0·1단계로 돌아가는 동안 다른 병렬 구현자에게 알릴 방법이 없다 | `milestone/README.md:179` | 멈춤 전파는 마스터 책임으로 바꾼다. 같은 계약·명세를 쓰는 진행 중 실행을 마스터가 멈추거나 끝난 뒤 보류로 표시한다 |
| 8 | QA 결함이 "구현 결함"으로 분류돼 돌아와도 구현자는 QA 원문만 받으면 원인 위치를 모른다(QA는 코드를 보지 않음) | `milestone/README.md:215,219` | 마스터가 분류할 때 "어느 AC, 어느 계약 필드" 수준까지 좁혀 재작업 입력에 넣는다 |

## 그 밖의 우려

| # | 심각도 | 대상 | 내용 | 근거 |
| --- | --- | --- | --- | --- |
| 1 | major | 하네스·테스트 데이터 | 보호 데이터 glob이 테스트 fixture(CSV 등)까지 막아서, 설계 사례 회귀 테스트를 커밋할 경로가 없다. 비식별 합성 fixture를 허용할 경로(`allow_globs`)나 코드 내장 fixture 규칙이 필요하다. 다만 이것은 과제 설정 값이라 설계 결정은 사람이 한다 | `docs/project.toml:29-35`, `pre_commit.py:45-53`, `ldi-head-af-trend.md:44` |
| 2 | major | MR 주체 모호 | 5단계는 MR을 "구현 에이전트"가 올린다고 하고, implementer는 "마스터 지시로"라고 한다. 누가 push하고 MR을 만드는지 하나로 정해야 한다. 마스터 단일 주체를 권한다 | `milestone/README.md:35,193-195`, `implementer.md:39` |
| 3 | major | 비용 통제 | 구현자 단위 예산(턴·토큰·시간)이 없다. 비용 표는 단계별 사후 기록뿐이다 | `milestone-log.md:82-88`, `skills/milestone/SKILL.md:46` |
| 4 | minor | 커밋 신원 | 모든 에이전트 커밋이 사람 신원으로 강제돼서, 작성 주체를 추적할 수 없다. 본문 trailer로 보완한다(첫 줄 검사와 충돌 없음) | `pre_commit.py:38-42`, `commit_msg.py:26-27` |
| 5 | minor | 계약 템플릿 부재 | 계약 문서 형식(타입·단위·허용값·버전·확정 여부·샘플)이 템플릿으로 없다. 그래서 "확정"을 판정할 기준이 없다 | `milestone/templates/` 목록, `ldi-model-output.md` |
| 6 | minor | 설계 결과물 위치 | 회귀 시험 결과를 `reports/`에 기록한다고 돼 있는데, 어느 저장소의 어느 경로인지와 구현자의 일인지가 불분명하다 | `ldi-head-af-trend.md:44` |

## 확인한 범위

- 읽은 것: 역할 파일 `project/council/roles/backend.md`, 안건서·요청 원문(`docs/meetings/2026-11-15-dev-lifecycle-orchestration/agenda.md`, `request.md`), 의견 형식 `council/templates/opinion.md`, `project/AGENTS.md`, `project/README.md`, `.claude-plugin/plugin.json`, `milestone/README.md`, `milestone/templates/`(design-v0, design-spec, feature-ledger, milestone-log), `skills/milestone/SKILL.md`, `skills/council/SKILL.md`, `agents/implementer.md`, `agents/council-member.md`, `council/roles/reviewer.md`, `council/roles/qa.md`, `rules/git-workflow.md`(세션 컨텍스트로 받음), `harness/`(install.py, checks/_config.py·pre_commit.py·commit_msg.py, hooks/pre-commit), `docs/project.toml`, `docs/design/README.md`, `docs/design/ax-model/ldi-head-af-trend.md`, `docs/contracts/ldi-model-output.md`.
- 읽지 않은 것: `ldi-overview.md`, `docs/README.md`, `.codex-plugin/`, `skills/ui-mockup/SKILL.md`, `harness/hooks/commit-msg`(pre-commit과 같은 구조라고 추정), 구현 저장소(ax-model 등)의 실제 테스트·lint 체계, GitLab 서버의 보호 branch 설정, 다른 r1-* 파일.
- 실행하지 않은 것: worktree에서 hook·`project.config`가 적용되는지(위에서 추정으로 표시함), glab 동작.
