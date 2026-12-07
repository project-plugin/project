# F-PL-26 과제 체계 셋팅 (init 확장: 호스트 자동 판정·저장소 쓰기·셋팅 검사)

- 상태: `draft`
- 작성: 2026-12-05, 1단계 설계 작성자(마스터 Opus 5.5, 워크 패키지 `plugin-init-layout`) / 리뷰: QA·테크 리드 (r0)
- 깊이: 깊음
- 개념: K5(주체와 저장소: Git, 보호 데이터), K7(변경 관리)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청
- 읽는 계약: 과제 설정 `project.toml`(키 이름만, 새 키 없음), GitLab API(`user`, `groups/<그룹>`, `groups/<그룹>/labels`, `projects/<경로>`, `projects/<id>/protected_branches`, `projects/<id>/repository/branches`, `projects/<id>/issues`, `projects/<id>/merge_requests`), GitHub REST(`user`, `repos/<o>/<r>`, `repos/<o>/<r>/labels`, `repos/<o>/<r>/branches/<b>/protection`, `repos/<o>/<r>/git/refs`, `repos/<o>/<r>/issues`, `repos/<o>/<r>/pulls`)
- 변경 예상 지점: CP-30(새), CP-31(새), CP-29(뜻 바뀜: "안내만"에서 셋팅 커밋·원격 설정이 빠짐), CP-28(견본 목록에 양식 추가), CP-17(그대로)
- ADR: [ADR-020](../../adr/ADR-020-plugin-host-adapter-and-setup-writes.md)
- 근거: [요청서](../../briefs/2026-12-05-plugin-init-layout.md) R1~R5, [L2 리포트](../../meetings/2026-12-05-plugin-init-layout/report.md) 지적 묶음 A~K·5절 사용자 결정
- 고치는 기존 명세: [F-PL-24](F-PL-24.md)의 다음 결정은 이 명세가 갈음한다. 그 밖의 F-PL-24 동작(질문·답 파일, 있는 파일 비교 3.3, `install.py` 호출 3.5, 끝 보고 줄 형식 3.8, 토큰 미출력)은 그대로다.

| F-PL-24 | 갈음하는 이 명세 절 |
| --- | --- |
| 2.1 "기본 branch: 끝 보고 안내만" | 3.5 |
| 3.2 "도구가 하는 쓰기는 `POST groups/<그룹>/labels` 하나뿐", 3.4 "커밋·push·issue 안 함", AC11 | 3.4·3.5·3.6 |
| 3.7 승인 세 인자(`--approve-group`·`--approve-account`·`--approve-labels`)와 SKILL.md S3·S5 문장, AC15 | 3.3 |
| GitLab만(glab) | 3.1 |

## 1. 목적

새 과제(또는 체계가 덜 깔린 과제)를 붙이는 사람이 `/project:init` 한 번으로 hyunwoo 작업 공간과 같은 체계를 얻는다: 별도 문서 저장소, 저장소마다 AGENTS.md·CLAUDE.md, 이슈·MR 양식, 기본 branch `dev`와 보호 branch, branch 이름 검사, 그리고 이 산출물이 **커밋되어 MR로 올라간 상태**. 체계가 덜 된 과제에서는 워크 패키지 스킬이 시작하지 않는다. GitHub과 GitLab은 원격 URL로 자동 판정하고 사람이 고르지 않는다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | F-PL-24 2절 입력 전부 | 같음 | 같음 |
| 입력 | `--approve <승인 값>` (선택) | 16진 12자. 1회차가 낸 `승인 값:` 줄의 값 | 스킬이 사람 승인 뒤 넘김(3.3). F-PL-24의 `--create-labels`·`--approve-*`는 없앤다 |
| 입력 | `--check` (선택) | 플래그. 다른 쓰기 인자와 함께 쓰면 exit 2 | 워크 패키지 입구 스킬(3.8) |
| 입력 | 호스트 | 문서 저장소 `git remote get-url origin`의 호스트 | 위치(3.1) |
| 출력 | F-PL-24 2.2 파일 + 양식 파일 | 3.2 | 작업 트리 → 셋팅 커밋 |
| 출력 | 원격 쓰기 | 라벨, `dev` branch, 기본 branch, 보호 branch, 셋팅 issue·branch·MR(PR), 첫 커밋 push | 3.4~3.6, 승인 뒤만 |
| 출력 | 끝 보고 | F-PL-24 3.8 줄 형식 + 3.7의 새 줄 | stdout와 `--report` |
| 출력 | hook | pre-commit에 branch 이름 검사 | 3.9 |
| 출력 | 규칙 | `rules/git-workflow.md` 호스트 공통화, `README.md` 강제 장치 표(STRUCTURE I5가 가리킴), 입구 스킬 3개 셋팅 검사 문장, Python 실행기 | 3.9~3.11 |

## 3. 동작

### 3.1 호스트 판정과 어댑터

- 호스트 = 문서 저장소 `origin` URL의 호스트 이름(`https://<host>/…`, `git@<host>:…`, `ssh://git@<host>[:port]/…`). 소문자로 비교한다.
- `github.com` → **GitHub 어댑터**(`gh`). 그 밖의 호스트 → **GitLab 어댑터**(`glab`). GitHub Enterprise(github.com이 아닌 GitHub)는 지원하지 않는다(GitLab으로 시도하다 인증·조회 실패 줄로 끝난다. 7절 없음, 4절 행).
- `[git] host`가 판정한 호스트와 다르면 시작하지 않는다: exit 2 `호스트 다름: 설정 <a>, origin <b>`. `origin`이 없으면 F-PL-24대로 `[git] host` 답을 쓰고 원격 쓰기 단계는 모두 `사람 몫`(3.7)으로 남는다.
- 새 설정 키는 만들지 않는다(F-PL-24 D1 유지).
- 어댑터가 하는 일과 호스트별 차이(밖에서 관찰되는 것만):

| 일 | GitLab | GitHub |
| --- | --- | --- |
| 계정 | `glab api user` → `username` | `gh api user` → `login` |
| 쓰기 대상(승인 줄) | `<host>/<[git] group>` | `github.com/<[git] group>`(소유자) |
| 유형 라벨 | 그룹 라벨 `groups/<그룹>/labels`(상위 그룹 라벨도 있음으로 봄) | **저장소마다** `repos/<o>/<r>/labels`(`[workspace] repos` 전부, 쪽 넘김 전부 읽음) |
| 양식 폴더 | `.gitlab/issue_templates/{feature,bugfix,chore}.md`, `.gitlab/merge_request_templates/default.md` | `.github/ISSUE_TEMPLATE/{feature,bugfix,chore}.md`, `.github/pull_request_template.md` |
| 보호 | `POST projects/<id>/protected_branches` `push_access_level=40`, `merge_access_level=40` | `PUT repos/<o>/<r>/branches/<b>/protection` (PR 필수 `required_approving_review_count=0`, `enforce_admins=true`, 나머지 null) |
| 트리 읽기 | `GET projects/<id>/repository/tree?ref=<b>&recursive=true` (쪽 넘김 전부) | `GET repos/<o>/<r>/git/trees/<b>?recursive=1` |
| dev 만들기 | `POST projects/<id>/repository/branches` `branch=dev`, `ref=<SHA>` | `POST repos/<o>/<r>/git/refs` `ref=refs/heads/dev`, `sha=<SHA>` |
| 보호 읽기 | `GET projects/<id>/protected_branches/<b>` | `GET repos/<o>/<r>/branches/<b>/protection` |
| 기본 branch 바꾸기 | `PUT projects/<id>` `default_branch=dev` | `PATCH repos/<o>/<r>` `default_branch=dev` |
| issue | `POST projects/<id>/issues` | `POST repos/<o>/<r>/issues` |
| MR | `POST projects/<id>/merge_requests` (MR) | `POST repos/<o>/<r>/pulls` (PR) |
| 인증 없음 판정 | `glab auth status --hostname <host>` exit ≠ 0 | `gh auth status --hostname github.com` exit ≠ 0 |

- 끝 보고와 승인 줄에서 호스트 이름 낱말은 `GitLab`/`GitHub`이고, MR은 GitHub에서 `PR`로 쓴다. 그 밖의 줄 형식은 같다.

### 3.2 문서 저장소 분리와 양식

- **문서 저장소 판정(새 시작 못 함 조건):** 문서 저장소의 추적 파일(`git ls-files`, 커밋 0이면 빈 목록) 최상위 항목이 아래 허용 집합 밖이면 exit 2 `문서 저장소에 구현 파일: <항목, …>`(최대 5개, 이름 순, 넘으면 `외 <n>개`).
  - 허용 집합: `project.toml`, `AGENTS.md`, `CLAUDE.md`, `SITEMAP.md`, `README.md`, `.gitignore`, `.gitattributes`, `.gitlab`, `.github`, `.gitlab-ci.yml`, `work-method`(작업 방식 사본, F-PL-24 2.2·#69), 과제 설정 `[docs]` 값들의 최상위 폴더·파일 이름(`<docs>/` 앞머리를 뗀 첫 조각), 과제 설정의 다른 표 문자열 값 중 `<docs>/`로 시작하는 것(예: `[plan] file`)의 같은 조각, 새로 만들 때는 견본 `[docs]` 기본값의 같은 조각.
  - 예: digital-world(문서 저장소 = 코드 저장소)는 `unity`, `tools` 등이 걸려 exit 2.
- **양식:** 쓰기 대상 저장소(3.3)마다(문서 저장소 포함) 3.1 표의 양식 파일 4개를 F-PL-24 3.3 규칙(없으면 만듦, 있으면 `건너뜀`/`다름`)으로 둔다. 원본은 `<P>/templates/repo/forms/`(issue 3개, MR 1개, 호스트와 무관한 같은 본문)이다. 각 파일 첫 줄은 `<!-- 원본: <Plugin 이름(plugin.json name)>/templates/repo/forms/<파일> @ <Plugin HEAD 40자> -->`(#69: clone 폴더 이름·경로는 쓰지 않음)이고 비교에서 이 줄은 뺀다.
  - MR 양식 본문에는 `Closes #`, `영역 산출물:` 줄, `설계에 추가한 결정` 절이 있다(문장 원본은 `rules/git-workflow.md` 5절, 양식은 그 절을 링크하고 칸만 둔다).
  - issue 양식은 `milestone/templates/repo-issue.md`의 절 제목을 그대로 쓴다(feature). bugfix·chore는 그 부분집합이다.
- `rules/git-workflow.md` 7절: 에이전트가 issue·MR 본문 파일을 만들 때 **그 저장소의 양식 파일을 복사해 시작**한다(양식이 없으면 지금처럼 템플릿에서).

### 3.3 승인 하나로 묶기

**쓰기 대상 저장소** = `[workspace] repos`에서 Plugin 저장소를 뺀 것. Plugin 저장소에는 파일·git·원격 쓰기를 하지 않고 `--check`도 보지 않는다(F-PL-24 hook 연결만 그대로).

**셋팅 대상 파일**(저장소마다) = F-PL-24 2.2의 그 저장소 파일과 3.2 양식 중, 작업 트리에 있고 견본과 같으며(이번 실행의 `만듦` 또는 `건너뜀`) **원격 기준 branch**(원격에 `dev`가 있으면 `dev`, 없으면 원격 기본 branch)의 트리에 없는 파일. 원격 트리는 호스트 GET으로 읽는다(3.1 표 "트리 읽기"). 원격 기준 branch가 없으면(빈 원격: 404, GitHub git data 읽기 `git/ref`·`git/trees`는 409) 빈 트리로 본다. 그 밖의 GET 409는 404로 보지 않는다. 실행이 몇 번째인지와 무관하다. `다름` 파일은 대상이 아니다.

1회차(`--approve` 없음)는 파일 만들기와 hook 연결(F-PL-24 3.5)만 하고 원격 쓰기 0, 커밋·ref 쓰기 0이다. 그리고 **쓰기 계획**을 낸다:

```text
<호스트> 쓰기 계정: <계정>
<호스트> 쓰기 대상: <대상>
만들 라벨: <저장소 또는 그룹>: <이름, …>
첫 커밋: <저장소>: main에 파일 <n>개
dev 만들기: <저장소>: <원격 기본 branch>@<SHA 12자>
기본 branch: <저장소>: <현재> → dev
보호 branch: <저장소>: <이름, …>
셋팅 MR: <저장소>: issue <#번호|새로> → <branch|새로> → <MR !번호|PR #번호|새로> (→ dev), 파일 <n>개
승인 값: <12자>
```

- 각 종류 줄은 해당할 때만 낸다: 라벨은 없는 것이 있을 때(GitLab 그룹 한 줄, GitHub 저장소마다 한 줄), 첫 커밋은 로컬 HEAD 없는 저장소, dev 만들기는 원격에 `dev`가 없을 때(첫 커밋 저장소는 `<원격 기본 branch>@<SHA>` 대신 `첫 커밋`), 기본 branch는 원격 기본이 `dev`가 아닐 때, 보호는 3.4 보호 판정이 `보호 안 됨`인 `[git] protected_branches`가 있을 때, 셋팅 MR은 셋팅 대상 파일이 있거나 열린 셋팅 issue(3.6)가 있을 때.
- 셋팅 MR 줄의 `<#번호|새로>` 등은 1회차에 읽은 기존 issue·branch·MR이면 그 번호·이름, 없으면 글자 `새로`다. 
- 줄 순서는 위 순서, 같은 종류 안에서는 `[workspace] repos` 순서다. 괄호 주석·꾸밈 공백은 없다(위 블록이 줄 글자 그대로).
- `승인 값` = 계획 줄들(`승인 값` 줄 제외)을 `\n`으로 이은 UTF-8 바이트(끝 줄바꿈 없음)의 SHA-256 앞 12자(소문자 16진).
- 계정·대상 줄 밖에 계획 줄이 없으면 `승인 값` 줄도 없고 원격 쓰기 0, exit 0.
- 스킬 문장(SKILL.md, 이 글자 그대로, F-PL-24의 S3·S5를 갈음):
  3. 1회차 출력의 쓰기 계획 줄(`쓰기 계정:`부터 `승인 값:`까지)을 사용자에게 그대로 보이고 승인을 묻는다. (표지 `S3`)
  5. 승인이면 `--approve <승인 값>`과 `--report <새 경로>`를 넘겨 2회차를 부른다. (표지 `S5`)
- 2회차(`--approve <v>`)는 같은 규칙으로 계획을 다시 계산한다(1회차가 만든 파일은 이제 `건너뜀`이지만 셋팅 대상 정의상 같은 집합). 다시 계산한 값이 `<v>`와 다르면 `승인과 다름`, 원격·커밋·ref 쓰기 0, exit 1. 같으면 3.4 순서로 쓴다.

### 3.4 쓰기 순서 (2회차)

```mermaid
flowchart TD
  A[승인 값 같음] --> L[라벨: GitLab 그룹 한 번 / GitHub 저장소마다]
  L --> R[쓰기 대상 저장소마다]
  R --> F{로컬 HEAD 없음?}
  F -->|예| FC[로컬 branch를 main으로 → 셋팅 대상 파일 첫 커밋 → push origin main]
  F -->|아니오| D
  FC --> D{원격 dev 있음?}
  D -->|없음| DC[원격 기본 branch head에서 dev 만들기]
  D -->|있음| B
  DC --> B{원격 기본 = dev?}
  B -->|아니오| BV[이전 값·되돌리기 줄] --> BC[기본 branch → dev]
  B -->|예| P
  BC --> P[보호 안 됨인 protected_branches 보호]
  P --> M{셋팅 대상 파일 또는 열린 셋팅 issue?}
  M -->|예| I[3.5 셋팅 MR]
  M -->|아니오| E[끝]
  I --> E
```

- **보호 판정**(1회차·2회차 같음): branch마다 호스트 보호 GET(3.1 표). 200 → `보호됨`(값 비교 안 함), 404 → `보호 안 됨`, 403 → `호스트가 거부` → 계획 줄 없음, 끝 보고 `사람 몫 보호 <저장소>: 호스트가 거부 (403)`(GitHub 무료 private, 5.1). 그 밖 → `실패 보호 <저장소>`. 2회차 보호 쓰기가 409면(계획과 쓰기 사이에 호스트가 보호함, 예: GitLab이 빈 저장소 첫 push 때 기본 branch를 보호) `보호됨`으로 보고 `건너뜀 보호 <저장소> <branch>: 이미 보호됨` 줄을 낸 뒤 다음 branch로 간다(값 비교 안 함, 7단계 QA D30).
- 라벨 단계가 실패하면 `실패 라벨 <그룹|저장소>` 한 줄, 저장소 단계는 계속한다. 한 저장소의 단계가 `실패`면 그 저장소의 다음 단계는 하지 않고 `사람 몫 <저장소>: <남은 단계, …>`을 낸다. 다른 저장소는 계속한다.
- 첫 커밋: [Git 절차 예외](../../../rules/git-workflow.md#예외)대로 issue 없이 메시지 `chore: 과제 체계 첫 커밋 (init)`. 로컬 branch 이름이 `main`이 아니면(예: `init.defaultBranch=master`) 커밋 전에 `main`으로 바꾼다. 첫 커밋 저장소는 셋팅 MR을 만들지 않는다(파일이 이미 `main`·`dev`에 있음). push가 거부되면 `실패 첫 커밋 <저장소>`, dev 이후 단계 안 함.
- 셋팅 커밋 메시지 `[#<n>] chore: 과제 체계 셋팅 (init)`. 커밋 신원은 그 저장소 git 설정 그대로다. hook이 막으면 `실패 커밋 <저장소>`와 hook stderr 첫 줄, push·MR 안 함.
- MR 본문은 양식(3.2)을 복사해 `Closes #<n>`과 셋팅 대상 파일 목록을 채운다. Draft가 아니다. **merge 호출은 하지 않는다**(사람이 한다).
- 끝 보고 파일(`--report`)은 줄이 생길 때마다 바로 덧붙여 쓴다(쓰기 호출 시점에 그때까지의 줄이 파일에 있음).

### 3.5 셋팅 MR (저장소 하나)

관찰되는 결과만 정한다(git 명령 순서는 구현 세부):

| 상태 (3.6에서 읽음) | 결과 |
| --- | --- |
| 열린 셋팅 issue 없음 | issue `[init] 과제 체계 셋팅`을 만든다 → 번호 `<n>` |
| 셋팅 branch(`chore/<n>-<계정>`)가 로컬·원격 모두 없음 | 원격 `dev` head에서 만든다 |
| 셋팅 branch가 로컬에만 있음(지난 push 실패) | 그 branch를 쓴다 |
| 셋팅 branch에 셋팅 대상 파일이 없음 | 셋팅 대상 파일만 담은 커밋 하나를 더한다 |
| 원격 셋팅 branch가 로컬보다 뒤 | push |
| 열린 셋팅 MR 없음 | MR(PR)을 `dev`로 만든다 |
| 열린 셋팅 MR 있음 | `건너뜀 MR <저장소> !<n>`(GitHub `#<n>`) |

- **작업 트리 조건:** 셋팅 커밋을 더해야 할 때만 본다. 작업 폴더의 지금 branch가 `[git] protected_branches`의 한 branch(원격 기본 branch를 이번 실행이나 지난 실행이 바꿨어도 같음)이거나 셋팅 branch이고, `git status --porcelain --untracked-files=all`이 셋팅 대상 파일의 `??` 줄뿐이어야 한다. 아니면 커밋하지 않고 `사람 몫 <저장소>: 작업 트리 정리 뒤 다시 부름 (<n>건)`(`<n>` = 대상 밖 줄 수)을 내고, branch가 맞지 않으면 줄 끝에 ` 지금 branch <이름>`을 붙인다(detached HEAD면 `지금 branch 없음`). (7단계 QA 반려 2, 사용자 결정 2026-12-07 "명세 보충 후 바로 고침") 이 경우에도 앞 단계(라벨·dev·기본 branch·보호)는 이미 했다.
- 끝나면 작업 폴더는 셋팅 branch에 있다(`사람 몫 <저장소>: 셋팅 MR merge 뒤 dev로 돌아감`).
- `<계정>` = 3.1 호스트 계정.

### 3.6 다시 돌리기

| 읽는 것 | 판정 |
| --- | --- |
| 라벨·dev·기본 branch·보호 | 원격 조회. 된 것은 계획 줄 없음 |
| 셋팅 issue | 열린 issue 중 제목이 `[init] 과제 체계 셋팅`이고 작성자가 계정인 것(여럿이면 번호가 가장 작은 것) |
| 셋팅 branch | 로컬 `chore/<n>-<계정>`, 원격 같은 이름 |
| 셋팅 MR | 원천 branch가 셋팅 branch인 열린 MR(PR) |
| 파일 | 셋팅 대상 정의(3.3) |

- 셋팅 MR이 merge되면(파일이 `dev`에 있음) 셋팅 대상 파일 0 → 계획에 셋팅 MR 줄이 없다(그 issue는 MR의 `Closes`로 닫힘).
- 모든 것이 된 과제를 다시 돌리면 `만듦` 줄 0, 계획 줄 0, 원격·커밋·ref 쓰기 0, exit 0. `호스트가 거부`인 보호는 계획에 들지 않으므로 이 조건을 막지 않는다.

### 3.7 끝 보고에 더하는 줄

F-PL-24 3.8 줄 형식에 다음을 더한다. `만듦`·`건너뜀` 낱말은 파일 줄과 아래 `만듦 <종류>`·`건너뜀 MR`·`건너뜀 보호` 줄에만 쓴다.

```text
만듦 라벨 <그룹|저장소> <이름>
만듦 첫 커밋 <저장소> <SHA 12자>
만듦 branch <저장소> dev
바꿈 기본 branch <저장소> <이전> → dev
만듦 보호 <저장소> <branch>
만듦 issue <저장소> #<n>
만듦 커밋 <저장소> <SHA 12자>
만듦 MR <저장소> !<n>            (GitHub: 만듦 PR <저장소> #<n>)
건너뜀 MR <저장소> !<n>          (GitHub: 건너뜀 PR <저장소> #<n>)
이전 값 <저장소>: 기본 branch <이름>; 보호 <이름, …|없음>
사람 몫 되돌리기 <저장소>: <명령>
실패 <라벨|첫 커밋|branch|기본 branch|보호|issue|커밋|push|MR> <저장소|그룹>
실패 조회 <저장소>
건너뜀 보호 <저장소> <branch>: 이미 보호됨
사람 몫 보호 <저장소>: 호스트가 거부 (403)
```

- `이전 값`·`사람 몫 되돌리기` 줄은 그 저장소의 기본 branch를 바꾸는 호출 **전에** 보고 파일에 있다. 되돌리기 명령은 그 호스트 CLI 한 줄(`api` 하위 명령, `;`로 이음)로, 기본 branch를 이전 값으로 돌리고 이번에 건 보호를 푼다. 도구는 실행하지 않는다. 명령은 계획 때 만들므로 2회차에 409로 건너뛴 branch의 보호 해제도 들어 있다(그 보호는 첫 push 전에는 없었다).
- 응답 본문·토큰은 출력하지 않는다(CP-17).

### 3.8 셋팅 검사 `--check`

읽기만 한다(로컬 git 읽기, `git ls-remote`, 호스트 GET. fetch·ref 쓰기 없음). 쓰기 대상 저장소마다 보고 어긋나면 그 줄을 낸다:

| 검사 | 어긋남 줄 |
| --- | --- |
| 문서 저장소 판정(3.2) | `셋팅 안 됨 <docs>: 문서 저장소에 구현 파일` |
| `core.hooksPath` = `<P>/harness/hooks`, `project.config` = 과제 설정 | `셋팅 안 됨 <저장소>: hook 연결` |
| 원격 기본 branch(`git ls-remote --symref origin HEAD`) = `dev` | `셋팅 안 됨 <저장소>: 기본 branch <이름>` |
| 원격 `dev` 트리(호스트 GET)에 F-PL-24 2.2의 그 저장소 파일과 양식 4개 | `셋팅 안 됨 <저장소>: dev에 없음 <파일, …>` |
| 열린 셋팅 MR(3.6) | `셋팅 안 됨 <저장소>: 셋팅 MR merge 전 !<n>` |
| 저장소 폴더 없음 | `셋팅 안 됨 <저장소>: 폴더 없음` |
| `origin` 없음, 호스트 CLI 인증 없음 | `셋팅 안 됨 <저장소>: 확인 못 함 (origin 없음\|<gh\|glab> 인증 없음)` |

- 모두 맞으면 `셋팅 됨` 한 줄. exit: 0 = 셋팅 됨, 3 = 셋팅 안 됨, 2 = 시작 못 함(과제 설정 없음, `--check`와 `--approve`를 함께 줌).
- 보호는 검사하지 않는다(3.4 `호스트가 거부`).
- **입구 검사 원본(한 곳):** `milestone/README.md` "단계 한눈에" 앞에 이 문장(글자 그대로, 표지 `C1`): `` 워크 패키지 입구 스킬은 시작할 때 `sh <P>/harness/py <P>/tools/init/init.py --workspace <workspace> --check`를 돌리고, exit 0이 아니면 그 줄과 `/project:init`을 안내하고 멈춘다. (표지 `C1`) `` 입구 스킬(`intake`·`design`·`run`)은 이미 README를 읽으므로 문장을 옮기지 않는다.

### 3.9 branch 이름 검사 (hook)

- pre-commit이 지금 branch 이름을 본다. 형식: `^(feature|bugfix|hotfix|docs|chore)/[0-9]+-[^/]+$`. 계정 칸은 비교하지 않는다(호스트마다 계정이 다르고, `user.toml`은 사람마다 하나라서).
- 검사하지 않는 경우: HEAD 없음(첫 커밋), detached HEAD, `.git/MERGE_HEAD`·`CHERRY_PICK_HEAD`·`REVERT_HEAD`·`rebase-merge/`·`rebase-apply/`가 있음, 보호 branch(기존 보호 branch 검사가 먼저 막음).
- 어긋나면 exit 1, stderr 한 줄 `branch 이름이 규칙과 다름: <이름> (형식 <유형>/<issue 번호>-<계정>)`.
- 유형 목록의 원본은 하나다(init 라벨 목록과 같은 모듈). `rules/git-workflow.md` 3절은 형식 강제 표시를 `하네스`로 바꾸고 계정 칸은 지시문으로 남긴다.
- `README.md` 강제 장치 표(STRUCTURE I5가 가리키는 표)에 행 하나: `branch 이름 형식 | pre-commit | 하네스`.

### 3.10 Python 실행기

- `<P>/harness/py`는 POSIX sh 스크립트(git 파일 모드 `100755`)다. `python3`, `python`, `py -3` 순으로 `-c "import sys, tomllib"`를 **실행해 보고** exit 0인 첫 것으로 인자를 넘겨 실행한다. 모두 실패면 exit 127, stderr `Python 3.11 이상을 찾지 못함`.
- hook 두 개와 `harness/checks/fixed_tag.sh`는 이 실행기를 쓴다. 에이전트가 부르는 곳(init 스킬 호출 줄, C1)은 `sh <P>/harness/py …`로 쓴다(Windows Git Bash·macOS·Linux sh에서 같음). 그 밖의 `python3` 호출 위치는 바꾸지 않는다.

### 3.11 git-workflow 호스트 공통화

- 머리말 "GitLab 기준이다" → "GitLab·GitHub 공통이다. 호스트별 명령은 [호스트 명령](#호스트-명령) 표". 1·3·5·7절의 glab 명령을 표의 칸 이름으로 바꾸고, 표에 3.1 일마다 GitLab·GitHub 명령을 한 줄씩 둔다.
- **GitHub에서 지원하지 않는 것**(절 하나): MR 본문 CI 검사(`ci/mr-body.yml`), 봇 토큰 서버 강제(6절), 그룹 마일스톤(GitHub은 저장소 마일스톤), Draft 게이트 원장 조회(`draft_gate.py`의 GitLab API). 이 절차는 GitHub 과제에서 사람 몫이다.
- 2절 기준 branch: "기본 branch는 `dev`다(init이 만든다). 기준은 여전히 원격에서 읽은 기본 branch다."

### 3.12 기존 과제 적용 순서

- 이 기능이 든 Plugin으로 갱신하면 C1 때문에 셋팅이 덜 된 과제(예: 양식이 없는 hyunwoo 저장소들)는 입구 스킬이 멈춘다. 이것은 의도한 동작이다(R3).
- 기존 과제의 순서: Plugin 갱신 → `/project:init`(파일은 `건너뜀`, 양식·dev·보호만 계획) → 승인 → 셋팅 MR merge(사람) → `--check` exit 0 → 워크 패키지 시작. hyunwoo는 이 워크 패키지 8단계 merge 뒤 이 순서를 밟는다(기록 할 일).

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| `origin` 없음 | 그 저장소 원격 쓰기 계획 0, `사람 몫 <저장소>: origin 없음`, 파일은 만듦, exit 0 |
| 호스트 CLI 인증 없음 | 계정·대상 줄 대신 `<호스트> 조회 미확인 (<gh\|glab> 인증 없음)`, 원격 쓰기 0, 사람 몫, exit 0 |
| GitHub Enterprise | 지원하지 않음. 재지 않는다 |
| `--approve` 값이 다름 | `승인과 다름`, 쓰기 0, exit 1 → 스킬은 1회차부터 다시 |
| `[git] protected_branches`에 `dev` 없음 | exit 2 `protected_branches에 dev 없음` |
| 원격 기본 branch 바꾸기 403 | `실패 기본 branch <저장소>`, 그 저장소 보호·셋팅 MR 안 함, exit 1 |
| 작업 트리에 대상 밖 변경 | 3.5 사람 몫, 앞 단계는 함 |
| 셋팅 branch push 거부 | `실패 push <저장소>`, MR 안 함, 로컬 커밋 남김. 다시 돌리면 3.5 "로컬에만 있음" 행 |
| MR POST 실패 | `실패 MR <저장소>`. 다시 돌리면 3.5 "열린 셋팅 MR 없음" 행 |
| `--check`와 `--approve`를 함께 | exit 2 |
| Plugin 저장소가 `repos`에 있음 | 쓰기·검사 대상 아님(hook 연결만) |

## 5. 완료 조건 (원본)

테스트는 `<P>/harness/tests/test_f_pl_26.py`. 호스트 CLI는 시험용 가짜 `gh`·`glab`(PATH 앞 스크립트)로 잰다. 가짜 CLI는 받은 인자를 로그에 한 줄씩 남기고, 쓰기 호출마다 그 시점 `--report` 파일의 줄 수(`report_lines=<n>`)와 bare origin의 branch 목록을 같은 줄에 남긴다. 저장소의 `origin`은 임시 bare 저장소다.

- **원격 쓰기 호출** = 가짜 CLI 로그 줄 중 `auth status`가 아니고, (`api`가 아닌 하위 명령) 또는 (`api`이고 `-X`/`--method` 값이 GET이 아님) 또는 (`api`이고 `-X GET`이 없고 `-f`·`-F`·`--field`·`--raw-field`·`--input`이 있음). 도구는 `api`와 `auth status` 밖의 하위 명령을 쓰지 않는다.
- **커밋·ref 쓰기 0** = 저장소마다 전후 `git rev-parse HEAD`, `git for-each-ref`가 같고 bare origin의 `git for-each-ref`가 같음.
- **merge 호출** = 로그 줄에 `/merge` 경로(`merge_requests/<n>/merge`, `pulls/<n>/merge`)나 `pr merge`·`mr merge`가 있음.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-26-AC1` | 호스트 판정 | origin URL 6가지(`https://github.com/o/r.git`, `git@github.com:o/r.git`, `ssh://git@github.com/o/r`, 같은 셋의 GitLab 호스트)와 `https://GitHub.com/o/r.git`: GitHub 넷은 `gh`만, GitLab 셋은 `glab`만 호출. `[git] host` ≠ origin 호스트면 exit 2 `호스트 다름` | 테스트 | `test_f_pl_26_ac1_*` |
| `F-PL-26-AC2` | 문서 저장소 판정 | 추적 파일 `unity/a.cs` → exit 2 `문서 저장소에 구현 파일: unity`, 만듦 0. 구현 항목 6개(`a`~`f`) → `…: a, b, c, d, e 외 1개`. 허용 집합만 → 시작. 커밋 0 → 시작 | 테스트 | `test_f_pl_26_ac2_*` |
| `F-PL-26-AC3` | 양식 설치 | GitHub 판정: 쓰기 대상 저장소마다 `.github/ISSUE_TEMPLATE/{feature,bugfix,chore}.md`·`.github/pull_request_template.md` 만듦, GitLab: `.gitlab/…` 4개. 첫 줄 원본 표지 형식, 표지 줄 뺀 본문이 원본과 바이트 같음, MR 양식에 `Closes #`·`영역 산출물:`. 내용이 다른 양식이 이미 있으면 `다름` 줄, 파일 바이트 그대로 | 테스트 | `test_f_pl_26_ac3_*` |
| `F-PL-26-AC4` | 1회차 쓰기 0 | `--approve` 없이: 원격 쓰기 호출 0, 커밋·ref 쓰기 0, 계획 줄과 `승인 값:` 12자 | 테스트 | `test_f_pl_26_ac4_*` |
| `F-PL-26-AC5` | 승인 값 | 승인 값 = 3.3 정의로 계산한 값(`printf '%s'`). 1회차 → 바로 2회차 → `승인과 다름` 없음(셋팅 MR 만듦). 1회차 뒤 가짜 원격에 라벨 하나 추가 → 같은 값으로 2회차: `승인과 다름`, 원격 쓰기 0, 커밋·ref 쓰기 0, exit 1 | 테스트 | `test_f_pl_26_ac5_*` |
| `F-PL-26-AC6` | 쓰기 순서 | 커밋 있는 저장소 2개(GitLab·GitHub 각각): 로그 순서 = 라벨 → dev 만들기 → 기본 branch → 보호 → issue → MR. MR 줄의 bare origin 목록에 `chore/<n>-<계정>` 있음(push 선행). MR 대상 `dev`, 본문 `Closes #<n>`, merge 호출 0. GitLab 라벨 POST는 저장소 수와 무관하게 없는 라벨마다 한 번 | 테스트 | `test_f_pl_26_ac6_*` |
| `F-PL-26-AC7` | 셋팅 커밋 | 실제 Plugin hook 연결 상태: 커밋 exit 0, 메시지 `[#<n>] chore: 과제 체계 셋팅 (init)`, branch `chore/<n>-<계정>`, 커밋 파일 = 셋팅 대상 파일(개인 설정 없음), 작업 폴더 branch = 셋팅 branch. `user.toml` assignee ≠ 호스트 계정이어도 같음. 커밋을 막는 가짜 hook(exit 1, stderr `막음`) → `실패 커밋 <저장소>`·`막음`, push·MR 0 | 테스트 | `test_f_pl_26_ac7_*` |
| `F-PL-26-AC8` | 첫 커밋 저장소 | 커밋 0(`init.defaultBranch=master`): 원격 `main`에 첫 커밋(메시지 `chore: 과제 체계 첫 커밋 (init)`) → dev가 그 SHA → 기본 branch dev, 셋팅 issue·MR 0. bare가 push를 거부(hook) → `실패 첫 커밋`, dev·기본 branch 호출 0 | 테스트 | `test_f_pl_26_ac8_*` |
| `F-PL-26-AC9` | 작업 트리 조건 | 대상 밖 수정 파일 1건 → 커밋 0, issue는 만들어도 커밋·MR 0, 줄 `사람 몫 <저장소>: 작업 트리 정리 뒤 다시 부름 (1건)`, 같은 실행의 라벨·dev·기본 branch 호출은 있음. 다른 저장소는 셋팅 MR 만듦. 새 폴더 `.github/`만 생긴 깨끗한 저장소 → 커밋함 | 테스트 | `test_f_pl_26_ac9_*` |
| `F-PL-26-AC10` | 다시 돌리기 | (a) 2회차 직후(merge 전) 1회차: 계획 줄은 계정·대상과 `셋팅 MR:` 한 줄뿐(기존 issue·branch·MR 번호, `새로` 0), 원격 쓰기 0. (b) 로컬·원격 셋팅 branch(대상 파일 커밋됨)와 열린 MR이 있음: issue·MR 만들기 0, 커밋 0, `건너뜀 MR`. (c) MR POST 실패 뒤 다시: issue 만들기 0, MR 만듦 1. (d) push 거부 뒤(로컬 branch만) 거부 풀고 다시: push 뒤 MR 만듦 1. (e) MR merge(가짜 원격 dev에 파일)·모두 된 상태: `만듦` 0, 계획 0, exit 0. (f) 보호 GET 403인 상태로 (e): 계획 0 | 테스트 | `test_f_pl_26_ac10_*` |
| `F-PL-26-AC11` | 보호 거부·이전 값·되돌리기 | 보호 GET 403(5.1 줄) → 계획에 보호 줄 없음, `사람 몫 보호 … (403)`, 셋팅 MR 만듦, exit 0. 보호 PUT/POST 500 → `실패 보호`, 셋팅 MR 0, exit 1. 빈 GitLab 문서 저장소에서 첫 push가 `main`을 보호한 뒤 `main` 보호 POST 409 → `건너뜀 보호 docs main: 이미 보호됨`, `dev` 보호 POST, `실패` 줄 0. GitHub 보호 GET 409 → `실패 보호`. 기본 branch 쓰기 로그 줄의 `report_lines` 시점까지 보고 파일에 `이전 값`·`사람 몫 되돌리기` 줄 있음. 되돌리기 명령을 가짜 CLI 환경에서 실행 → 로그에 기본 branch=이전 값 쓰기, 이번에 건 보호 해제 호출 | 테스트 | `test_f_pl_26_ac11_*` |
| `F-PL-26-AC12` | 실패 전파 | 저장소 3개 중 첫째의 issue POST 실패 → 첫째 커밋·push·MR 0, `실패 issue`, 둘째·셋째 MR 만듦, exit 1. 마지막 저장소 실패도 같음. 가짜 응답 본문 표지(`BODYMARK`)가 stdout·보고 파일에 없음 | 테스트 | `test_f_pl_26_ac12_*` |
| `F-PL-26-AC13` | `--check` | 3.8 표 6행마다 하나씩 만든 가짜 workspace에서 그 줄 + exit 3, 모두 맞으면 `셋팅 됨` exit 0. 로컬 `origin/dev`가 옛 상태여도 원격 트리 기준 판정. 원격 쓰기 0, 커밋·ref 쓰기 0 | 테스트 | `test_f_pl_26_ac13_*` |
| `F-PL-26-AC14` | branch 이름 hook | 임시 저장소 커밋: `mr-x/foo` → exit 1·3.9 줄, `feature/12-kim` → 0, `feature/12-kim/x` → 1, `chore/3-anyone` → 0, `Feature/12-kim` → 1, detached HEAD·rebase 중·첫 커밋 → 0 | 테스트 | `test_f_pl_26_ac14_*` |
| `F-PL-26-AC15` | Python 실행기 | PATH에 exit 9만 내는 가짜 `python3`, `import tomllib`에 실패하는 가짜 `python`(3.10 흉내), `py`는 첫 인자 `-3`을 떼고 실제 Python에 넘기는 스크립트: `sh harness/py -c "print(1)"` 출력 `1`. 그 환경에서 hook: 규칙 branch 빈 커밋 exit 0, `mr-x/foo` exit 1·3.9 줄. 셋 다 실패면 exit 127과 3.10 줄. `git ls-files -s harness/py` 모드 `100755` | 테스트 | `test_f_pl_26_ac15_*` |
| `F-PL-26-AC16` | 규칙 문장 | SKILL.md에 S3·S5 새 문장(글자 그대로), `--approve-group` 0. `milestone/README.md`에 C1 문장 1회, 다른 파일에 C1 문장 0. git-workflow에 `호스트 명령` 절·`GitHub에서 지원하지 않는 것` 절, "GitLab 기준이다" 0. README 강제 장치 표에 branch 이름 형식 행. `sh harness/py harness/checks/stage_read.py --root .` exit 0, `중복:` 줄 0 | 테스트 | `test_f_pl_26_ac16_*` |
| `F-PL-26-AC17` | 실제 호스트 | 호스트마다 새 저장소 2개(문서용 커밋 0, 구현용 README 커밋 1개). GitLab은 시험 그룹, GitHub은 사용자 무료 계정 private. 저장소 만들기·지우기·merge는 사용자 승인 뒤 마스터(GitHub 쓰기 포함 — 승인 문구를 기록). 1회차 → 승인 → 2회차 → `--check` exit 3(`셋팅 MR merge 전`) → 셋팅 MR merge → `--check` exit 0 → 다시 돌림 원격 쓰기 0. GitHub 보호는 `사람 몫 보호 … (403)`. 원격 쓰기는 PATH 앞 기록용 래퍼(실행자가 `$RUN`에 만듦, 인자를 로그에 남기고 실제 CLI로 넘김) 로그로 잰다 | QA 시나리오 | `F-PL-26-qa.md` |
| `F-PL-26-AC18` | 4절 경계 | (a) `origin` 없음: 원격 쓰기 0, `사람 몫 <저장소>: origin 없음`, exit 0. (b) 가짜 `auth status` exit 1: `조회 미확인 (<gh\|glab> 인증 없음)`, 원격 쓰기 0, exit 0. (c) `protected_branches = ["main"]`: exit 2 `protected_branches에 dev 없음`. (d) `--check --approve x`: exit 2. (e) 기본 branch 쓰기 403: `실패 기본 branch`, 그 저장소 보호·셋팅 MR 0, exit 1. (f) Plugin 저장소가 `repos`에 있음: Plugin 저장소로 가는 원격 쓰기 0, 그 저장소 커밋·ref 쓰기 0, 양식 만듦 0 | 테스트 | `test_f_pl_26_ac18_*` |
| `F-PL-26-AC19` | F-PL-24 회귀 | `sh harness/py -m unittest harness.tests.test_f_pl_24` exit 0. 갈음된 F-PL-24 AC11("커밋 안 함")·AC15(S3·S5 옛 문장) 테스트는 이 명세 AC4·AC16 기준으로 바뀌고, 그 밖의 F-PL-24 테스트는 고치지 않음(`git diff -W <dev merge-base> -- harness/tests/test_f_pl_24.py`에서 바뀐 줄(`+`·`-`)을 담은 `def test_*` 이름 집합 ⊆ 허용 목록: `test_f_pl_24_ac2_repeat_and_all_labels_present`, `test_f_pl_24_ac5_reject_incomplete_approval`, `test_f_pl_24_ac7_label_read_error_does_not_propose_writes`, `test_f_pl_24_ac8_approval_and_posts`, `test_f_pl_24_ac8_reject_changed_approval_inputs`, `test_f_pl_24_ac11_no_commits_and_repo_specific_advice`, `test_f_pl_24_ac11_default_branch_uses_origin_repository_path`, `test_f_pl_24_ac15_plugin_documentation_and_budgets`. 승인 인자를 만드는 도우미 함수(`approvals`), 모듈 상수 `EXPECTED_FILES`(3.2 양식 경로 추가), 새 도우미 `bare_origin`, `harness/tests/.gitattributes`(`*.py diff=python`)도 바꿀 수 있다). 테스트 결과 줄은 `test_f_pl_26_ac19_*`(F-PL-24 묶음을 `sh harness/py`로 돌림) | 테스트 | `test_f_pl_24` 전체, 4단계 리뷰어가 diff 확인 |

### 5.1 외부 도구 출력 줄

| 도구 | 줄 (가명) | 출처 |
| --- | --- | --- |
| gh | `gh: Upgrade to GitHub Pro or make this repository public to enable this feature. (HTTP 403)` | gh 2.102.0, `gh api repos/<o>/<r>/branches/main/protection` (무료 계정 private 저장소, 2026-12-05) |
| gh | `{"admin":true,"default_branch":"main","private":true}` | gh 2.102.0, `gh api repos/<o>/<r> --jq '{private,default_branch,admin:.permissions.admin}'` |
| glab | 보호 목록 원소 `name`·`push_access_levels[0].access_level`·`merge_access_levels[0].access_level` = `main 40 40`, `dev 40 40` | glab 1.123.0, `glab api projects/<id>/protected_branches` (hyunwoo 문서 저장소, 2026-12-05) |

## 6. QA 시나리오

[F-PL-26-qa.md](F-PL-26-qa.md) (QA 작성).

## 7. 설계 미정

| 항목 | 내용 | 물어볼 사람 |
| --- | --- | --- |
| 없음 | — | — |

## 8. 작성자가 정한 것

| 결정 | 이유 |
| --- | --- |
| 승인은 계획 해시 하나(`--approve`) | 쓰기 종류가 7가지로 늘어 인자별 비교가 늘어남. 계획 줄을 그대로 보이고 같은 계획만 쓰게 하면 종류가 늘어도 같은 규칙(CP-31) |
| 보호 수준: GitLab push·merge 40, GitHub PR 필수 + `enforce_admins` | hyunwoo 문서 저장소의 현재 값(5.1)과 같게. GitHub `enforce_admins`는 1인 과제에서 사람 로그인 직접 push도 막음(L2 F) |
| 셋팅 커밋은 작업 폴더에서, 깨끗할 때만 | 임시 worktree는 만든 파일이 작업 폴더에 미추적으로 남아 merge 뒤 충돌. 깨끗할 때만 하면 동작이 단순하고 관찰됨 |
| 보호 403은 실패가 아님 | GitHub 무료 private 저장소에서 늘 나는 값(5.1). 실패로 두면 그 과제는 셋팅을 끝낼 수 없음. R4는 hook·`--check`가 맡음 |
| `--check`에 보호를 넣지 않음 | 위와 같은 이유 |
| 보호 403은 GET(계획 때) 판정 | 다시 돌릴 때마다 같은 보호 계획이 생겨 "다 된 과제 쓰기 0"이 깨지는 것을 막음(QA r1 #2) |
| hook은 branch 형식만, 계정 칸은 안 봄 | 호스트마다 계정이 다르고 `user.toml`은 사람마다 하나라 init 자신의 커밋·봇 branch가 막힘(테크 리드 r1 #4) |
| 셋팅 대상 파일을 원격 기준 branch 트리로 정의 | 1·2회차 계획이 같아야 승인 값이 맞음(테크 리드 r1 #2), 부분 실패 뒤 다시 돌리기 가능(#3) |
| C1 원본은 milestone/README 한 곳 | I1, stage_read 중복 검사(테크 리드 r1 #6) |

## 9. 새 수단 3문과 구조 판단

| 질문 | 답 |
| --- | --- |
| 기존 수단으로 안 되나 | F-PL-24는 커밋·원격 쓰기를 하지 않기로 정했고, 그 빈자리가 digital-world에서 체계 붕괴로 드러남(요청서 3절) |
| 무엇을 늘리나 | 호스트 어댑터 1개(GitHub), 원격 쓰기 종류 6개, hook 검사 1개, 검사 모드 1개, 실행기 1개 |
| 무엇을 줄이나 | F-PL-24 승인 인자 3개 → 1개. README "새 과제에 붙이기"의 손 단계(기본 branch·보호·첫 커밋 안내) |

**구조 판단:** K5 "누가 무엇을 쓰나"의 뜻이 바뀐다(셋팅 도구가 승인 뒤 원격 저장소 설정·issue·MR·커밋을 쓴다). 호스트가 GitLab 하나에서 둘로 늘어 절차 원본이 호스트 공통이 된다. 그래서 [ADR-020](../../adr/ADR-020-plugin-host-adapter-and-setup-writes.md)을 쓴다. 불변 조건 추가는 없다(merge는 사람, 토큰 미출력 그대로).
