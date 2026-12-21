# Git 작업 절차 (issue·branch·커밋·MR)

과제의 모든 저장소에서 코드·문서·설정을 바꿀 때 따르는 순서다. GitLab·GitHub 공통이다. 호스트별 명령은 [호스트 명령](#호스트-명령) 표. 호스트, 그룹, 보호 branch, 커밋 형식 같은 과제 값은 과제 설정 `project.toml`의 `[git]`에서 읽는다. 커밋 신원은 [Git 신원 원칙](git-identity.md)을 따른다.

```text
issue 생성 → default branch 확인 → 작업 branch → [#n] 커밋 → push → MR (Draft 가능) → 사람 review·merge
```

`하네스`로 표시한 항목은 `../harness/`의 git hook이 막는다. 나머지는 에이전트와 사람이 지킨다.

## 1. issue 먼저

- 다음 작업용 issue를 만들기 전에 해당 저장소의 [hotfix 사후 QA](../milestone/short-path.md#hotfix-사후-qa)를 확인한다.
- 변경 전에 **대상 저장소마다** issue를 만든다. 여러 저장소를 함께 바꾸면 저장소마다 issue를 따로 두고 서로 링크한다.
- issue에는 목적, 범위, 완료 조건을 적는다. 워크 패키지 issue는 완료 조건 문장 대신 AC ID와 기능 명세 링크를 적는다.
- [워크 패키지](../milestone/README.md)에 속한 일이면 GitLab 그룹 마일스톤(`<slug>`)을 걸고, 워크 패키지 원장 issue 링크를 적는다.
- **담당자(Assignee)를 사람으로 지정한다.** 담당자는 개인 설정 `~/.config/project/user.toml`의 `assignee`(GitLab username, 견본 [templates/user.toml](../templates/user.toml))다. 값이 없거나 견본의 `<...>` 그대로면: 사람이 자기 계정으로 만들 때는 그 계정을 담당자로 하고, 에이전트가 만들 때는 멈추고 사용자에게 묻는다(에이전트 계정을 담당자로 두지 않는다). 사람마다 다른 값이라 공용 과제 설정(`project.toml`)에 두지 않는다(두면 받은 사람 모두 같은 담당자가 된다). 예전 과제 설정에 `[git] assignee`가 남아 있으면 읽지 않고, 지우는 문서 issue를 만든다. MR 담당자는 그 MR이 닫을 issue의 담당자를 따른다. 실제 작업한 에이전트(역할·모델)는 담당자가 아니라 원장·보고에 적는다.
- **라벨을 단다.** 유형 라벨 하나(`feature`, `bugfix`, `hotfix`, `docs`, `chore`. 3절 branch 작업 유형과 같은 값)와, 워크 패키지 일감이면 기능 ID 라벨(예: `F-AB-01`)을 단다. 원장에는 `ledger`를 더한다. 영역 산출물 issue와 워크 패키지의 두 번째 문서 issue·MR에는 `deliverables`를 더한다. 진행 단계(`qa`, `blocked` 등)는 라벨로 두지 않는다(GitLab 상태와 원장에 있다). 라벨은 GitLab에서 과제 설정 `[git] group`의 **그룹 라벨**, GitHub에서 저장소 라벨이다. 없는 이름을 issue·MR에 넘기면 호스트가 라벨을 새로 만들어 버리므로, 달기 전에 표의 "라벨 읽기"로 있는지 보고, 없으면 "라벨 만들기"로 먼저 만든다. 유형 라벨 5개는 과제를 붙일 때 한 번([README](../README.md#새-과제에-붙이기)), 기능 ID 라벨은 v0 기능 목록에 ID를 넣을 때 마스터가 만든다(워크 패키지 2단계에서도 없으면 만든다).
- 호스트 CLI(표의 "인증 확인") 인증이나 issue 생성이 안 되면 branch 생성과 커밋을 하지 않고 막힌 이유를 보고한다.

## 2. 기준 branch

작업 기준과 MR 대상은 호스트의 현재 기본 branch(표의 "기본 branch 읽기")다. 기본 branch는 `dev`다(init이 만든다). 기준은 여전히 원격에서 읽은 기본 branch다. 로컬 `origin/HEAD`나 문서에 적힌 branch를 기준으로 삼지 않는다.

```bash
git fetch origin
git switch -c <branch> origin/<기본 branch>
```

- `[git] protected_branches`에는 직접 커밋하지 않는다. `하네스`
- 사용자 지시나 저장소 정책으로 다른 대상을 쓰면, 그 근거를 MR 설명에 적는다.

## 3. branch 이름

`<작업 유형>/<issue 번호>-<GitLab 계정명>`

| 작업 유형 | 용도 | 예 |
| --- | --- | --- |
| `feature` | 새 기능·모델 구현 | `feature/12-<계정>` |
| `bugfix` | 결함 수정 | `bugfix/15-<계정>` |
| `hotfix` | 운영 중 긴급 수정 | `hotfix/16-<계정>` |
| `docs` | 문서만 변경 | `docs/1-<계정>` |
| `chore` | 설정·의존성·저장소 관리 | `chore/20-<계정>` |

GitLab 계정명은 표의 "계정" 값이다(GitHub에서는 GitHub 계정명). 형식은 pre-commit이 막는다. `하네스` 계정 칸은 비교하지 않는다(지시문).

### Worktree 지우기 (WT-NFD)

1. 이번 실행 폴더의 `worktrees.txt`에 적힌 경로마다 `git worktree list --porcelain`의 `worktree ` 뒤 경로와 NFC 정규화한 값을 대조한다. 일치하는 줄을 고를 때만 정규화한다.
2. 그 줄의 경로 글자 그대로를 한 인자로 `git -c core.precomposeunicode=false worktree remove "<경로>"`에 넘긴다. macOS Git의 기본 NFC 변환 때문에 NFD 경로는 기본 설정으로 지우지 못할 수 있다. `--force`와 저장소 전체 `git worktree prune`은 쓰지 않는다.
3. 같은 방법으로 목록 경로의 잔여 수를 적는다. 0개가 아니거나 삭제에 실패하면 보고한다. 목록 밖 경로는 삭제 대상이나 잔여 수에 넣지 않는다.

## 4. 커밋 메시지

모든 커밋은 issue 번호 접두어로 시작한다. 형식은 `[git] commit_pattern`이다. `하네스`

```text
[#12] feat: 헤드 목표 출력 일 중앙값 집계 추가
```

- 접두어 뒤는 `feat`, `fix`, `docs`, `chore`, `refactor`, `test` 중 하나와 한 줄 요약.
- 커밋 전후 author·committer가 [Git 신원 원칙](git-identity.md)과 같은지 확인한다. `하네스`(`[git] identity`)
- 보호 데이터가 stage되지 않았는지 `git diff --cached --stat`으로 확인한다. `하네스`(`[data]`)

### 검증 푸시 (선택 저장소)

`[git] verified_push_repos`에 넣고 `install.py`로 다시 설치한 저장소만 해당한다. 나머지 저장소는 위 규칙 그대로다. 로컬 훅이 막는 것이고 서버가 막는 것은 아니다. 고른 저장소는 등록 경로(`<workspace>/<저장소>`)의 작업 트리에서만 검증·푸시한다. 다른 위치에 만든 worktree의 푸시는 거절되므로 그 branch는 등록된 작업 트리에서 검증한다.

1. 작업 branch는 `<유형>/<issue 번호>-<계정>`이다. 커밋 첫 줄의 `[#N]`은 branch 번호와 같아야 한다. HEAD 없음이나 detached 상태의 커밋은 받지 않는다. `Merge`·`Revert` 예외는 Git이 실제로 merge·rebase·cherry-pick·revert를 진행 중일 때만 쓴다. `하네스`(commit-msg)
2. 계획 Markdown에는 issue 주소 한 줄을 두고, 바로 다음 두 줄에 `목표: …`와 `검증: …`을 실제 내용으로 쓴다. 블록은 저장소·번호마다 하나다.
3. 작업 트리를 깨끗이 한 뒤 `sh <Plugin>/harness/py <Plugin>/harness/verify_push.py --repo <저장소> --plan <계획>`을 실행한다. 처음이거나 `[verify].<저장소>` 명령이 바뀌었으면 exit 2와 함께 명령·실행 위치가 나온다. 확인했으면 `--approve-command '<그 명령>'`을 더해 다시 실행한다. exit 0이면 지금 HEAD의 합격 기록이 남고, 실패·중단하면 그 SHA의 이전 합격은 무효가 된다.
4. `git push origin HEAD:refs/heads/<현재 branch>`로 보낸다. 받는 쪽은 origin(설치 때와 같은 자격 증명 없는 HTTPS 주소)이고 ref는 현재 branch 하나다. 새 branch이거나 fast-forward여야 하며, 합격 기록과 SHA·계획·명령·작업 트리가 모두 일치해야 한다. 커밋·계획·명령을 바꾸면 3부터 다시 한다. `하네스`(pre-push)
5. 자격 증명은 origin 주소에 넣지 않는다. 명령별 credential helper를 쓴다(6절 "마스터의 GitLab 쓰기 자격 증명").

## 5. MR

- 마스터가 여는 워크 패키지 밖 구현 저장소 MR은 [짧은 경로](../milestone/short-path.md)로 QA를 거친다.
- GitHub에서는 MR을 PR로 읽는다(표의 "MR 만들기"). 대상은 2절의 기본 branch. 설명에 `Closes #<issue 번호>`를 넣어 merge 시 issue가 닫히게 한다.
- 만들 때 merge 후 source branch 삭제(`remove_source_branch`)를 켜고, 담당자와 라벨을 1절대로 단다(issue와 같은 값).
- 워크 패키지에 속한 MR은 같은 그룹 마일스톤을 걸고 설명에 워크 패키지 원장 링크를 넣는다. QA를 통과할 때까지 Draft로 둔다. Draft는 마스터가 [Draft 게이트](../milestone/draft-gate.md)를 확인하고 푼다. 푼 뒤 head가 바뀌면 다시 Draft로 돌린다.
- 아직 검토할 상태가 아니면 Draft로 올린다.
- 설명에는 변경 내용, 확인한 것, 확인하지 않은 것을 나눠 적는다.
- 구현 저장소 MR은 설명에 "영역 산출물: 갱신 필요 / 필요 없음 + 이유"를 적는다(기준은 [영역 산출물](../milestone/deliverables.md) "언제 고치나"). "갱신 필요"면 문서 저장소 issue(라벨 `deliverables`)를 만들어 MR에 링크한다. 만드는 주체는 워크 패키지 안은 마스터(두 번째 문서 issue로 대신), 밖은 MR을 만든 사람이나 에이전트다. 산출물은 워크 패키지 안이면 7단계 판정 뒤 Draft 해제 전에, 밖이면 merge된 뒤 그 issue로 고친다. "필요 없음"은 다음 워크 패키지 0단계에서 마스터가 diff와 대조한다. 줄 형식은 `영역 산출물: 갱신 필요 — <문서 저장소>#<번호>` 또는 `영역 산출물: 필요 없음 — <이유>`이고, 설명 첫머리 가까이 한 줄로 둔다(CI 변수는 설명 앞 2700자만 담는다). [harness/checks/mr_body.py](../harness/checks/mr_body.py)가 검사한다. 구현 저장소는 `.gitlab-ci.yml`에 [ci/mr-body.yml](../ci/mr-body.yml)을 불러 MR 파이프라인에서 검사하고(툴과 무관하게 막는다), MR을 올리는 쪽은 올리기 전에 같은 스크립트를 본문 파일에 돌린다. 설명을 고친 뒤에는 MR 파이프라인을 새로 돌린다(이전 잡 Retry는 옛 설명을 본다).

## 6. 누가 무엇을

- 워크 패키지에서 push, MR 생성, issue·댓글·라벨 쓰기, Draft 해제는 **마스터만** 한다. 구현자는 로컬 커밋까지, 실행자는 실행과 보고 파일까지만 한다([워크 패키지 주체와 권한](../milestone/README.md#주체와-권한)). 이 구분은 지시문이고, 서버가 막는 것은 아래 표의 첫 행뿐이다(`서버`). 첫 행의 조건은 표에 있다.

| 구분 | 내용 |
| --- | --- |
| 서버가 강제 (봇 토큰 요청만) | **보호 branch**(`[git] protected_branches`, merge·push가 40 미만인 branch는 뺀다)의 merge·직접 push 거부(봇 Developer 30 < 40). 봇이 쓴 issue·댓글·MR·push의 GitLab 작성자는 봇 |
| 지시문 | 보호되지 않은 branch(작업·문서 branch) 사이 merge는 봇도 할 수 있다. "에이전트는 merge하지 않는다"는 그 branch에서는 지시문이다 |
| 지시문 | 같은 PC에 사람 로그인(glab keyring)이 남아 있다. 구현자·실행자, `GITLAB_TOKEN` 없이 부른 마스터 명령은 사람 계정(Owner)으로 쓰고 merge할 수 있다. "GitLab 쓰기는 마스터만", "마스터는 봇 토큰으로" 둘 다 지시문이다 |
| 지시문 | 사람 계정 작성물이 사람이 쓴 것이라는 보장은 없다([Draft 게이트](../milestone/draft-gate.md) 2) |
| 지시문 | 토큰 읽기: 키체인 항목은 같은 사용자의 다른 셸에서 프롬프트 없이 읽힐 수 있다(미확인). 꺼내는 것은 마스터만 한다 |
| 지시문 | 비보호 branch force-push·삭제, MR approve: Developer도 할 수 있어 서버가 막지 않는다(미확인) |

위 첫 행은 `user.toml`에 `agent_token_item`이 있고 [0단계 확인](#마스터의-gitlab-쓰기-자격-증명)을 통과한 워크 패키지에서만 적용된다.

### 마스터의 GitLab 쓰기 자격 증명

- **GitLab 주체 확인:** 0단계 컨펌 뒤 문서 issue를 만들기 전에 마스터가 한다(읽기 GET은 사람 로그인으로 해도 된다). `user.toml`에 `agent_token_item`이 없거나 견본 `<…>` 그대로면 봇 토큰을 쓰지 않는다: 기록 0절 `GitLab 주체: glab <사람 계정> / push <사람 계정> (봇 토큰 설정 없음)`, 서버 강제는 적용되지 않는다. 항목 이름이 있으면 꺼내 그 토큰으로 `glab api user`의 username·id, 저장소마다 `members/all/<id>`의 `access_level`과 `protected_branches`를 읽는다. 봇 `access_level`이 모든 저장소에서 30 이하이고 username이 사람 계정과 다르고 `[git] protected_branches`마다 merge·push가 40 이상이면 이 워크 패키지의 GitLab 쓰기·push는 모두 봇 토큰으로 하고(명령은 [Git 절차](#마스터의-gitlab-쓰기-자격-증명)) `GitLab 주체: glab <봇> / push <봇>`을 적는다. 보호 branch가 40 미만이면 기록에 적고 그 branch에는 서버 강제가 없다고 사용자에게 알린다.

토큰 값은 키체인에만 두고 파일·본문·로그·보고에 쓰지 않는다. 항목 이름은 `user.toml`의 `agent_token_item`이고 넣는 법은 [README](../README.md#새-과제에-붙이기) 5번이다. 마스터는 쓰기 명령마다 그 명령에만 토큰을 준다. 셸 환경에 올리지 않으므로 같은 셸의 하위 에이전트에게 넘어가지 않는다. 키체인에서 못 꺼내면 [멈춤](../milestone/README.md#주체와-권한)이다.

빈 `GITLAB_TOKEN`이면 glab이 사람 로그인을 쓴다(확인 2026-11-20). 그래서 꺼낸 값이 비면 뒤 명령이 돌지 않게 `&&`로 잇는다. **확인과 사용은 같은 명령 호출 안에서 한다**(셸 변수는 호출 사이에 남지 않을 수 있다). 괄호(하위 셸)라 `t`가 밖에 남지 않는다. 실패하면 멈춤 메시지와 0이 아닌 코드로 끝난다. `exit`은 쓰지 않는다(대화형 창이 닫힘).

```bash
( t=$(security find-generic-password -s <항목 이름> -w) && test -n "$t" && GITLAB_TOKEN="$t" glab api --hostname <[git] host> -X POST ... ) || { echo "멈춤: 토큰 없음·쓰기 실패" >&2; false; }
```

push는 그 명령에만 자격 증명을 준다. 저장소·전역 git 설정은 바꾸지 않는다. `-c credential.helper=`로 앞 helper를 끄고 환경 변수만 읽는 helper를 둔다. 토큰이 비면 helper는 아무것도 내지 않는다. push는 원격이 https일 때만 helper를 탄다. 원격이 https가 아니면 멈추고(아래 `grep -q`), `GIT_TERMINAL_PROMPT=0`으로 묻지 않게 한다. 토큰 확인·https 확인·push를 한 호출에 둔다.

```bash
( t=$(security find-generic-password -s <항목 이름> -w) && test -n "$t" && git remote get-url --push origin | grep -q '^https:' && \
GITLAB_TOKEN="$t" GIT_TERMINAL_PROMPT=0 git -c credential.helper= \
  -c 'credential.helper=!f() { test "$1" = get && test -n "$GITLAB_TOKEN" && echo "username=<봇 username>" && echo "password=$GITLAB_TOKEN"; }; f' \
  push origin <branch> ) || { echo "멈춤: 토큰 없음·https 아님·push 실패" >&2; false; }
```

`<봇 username>`은 `glab api user`의 `username`이다. 읽기(GET)는 사람 로그인으로 해도 된다. GitLab에 보고·댓글을 올리기 전에 본문 파일에 `grep -n 'glpat-'`을 돌려 0줄인지 보고, 0줄이 아니면 올리지 않고 멈춘다.

### merge는 사람이

- 에이전트는 `glab mr merge`, merge API, auto-merge, 기본 branch 직접 push로 병합하지 않는다. 보호 branch는 봇 토큰 요청이면 서버가 거부한다(`서버`, 6절 표 첫 행 조건). 그 밖의 branch는 지시문이다.
- merge 권한자가 diff와 설명을 보고 GitLab에서 직접 merge한다.
- 워크 패키지 MR(문서·구현, 쌓인 아래 MR 포함)은 모두 merge commit으로 merge한다(squash·rebase 금지, [병렬](../milestone/parallel.md)).
- merge 후 issue 종료와 원격 source branch 삭제를 확인한다.

## 7. issue·MR 본문 입력

Markdown 본문을 셸 인자로 직접 넣지 않는다. backtick, `$()`, 따옴표, 줄바꿈이 셸에서 바뀔 수 있다. 본문 파일은 Plugin 원본 양식(`templates/repo/forms/`: issue `feature.md`·`bugfix.md`·`chore.md`, MR `merge_request.md`)을 복사해 시작한다. 저장소에는 양식 파일을 두지 않고, 예전 양식이 남아 있어도 쓰지 않는다. 등록은 표의 "issue 만들기"·"MR 만들기"에 `-f "title=<제목>"`과 본문 파일 `-F "<본문 칸>=@issue.md"`(GitLab `description`, GitHub `body`)를 넘긴다.

제목은 `-f`(문자열 그대로)로 넘긴다. `-F`는 값을 JSON으로 해석하므로 `[#1] ...`처럼 `[`로 시작하는 제목이 오류가 난다. 본문 파일(`@file`)과 `true` 같은 값만 `-F`로 넘긴다.

라벨은 `-f "labels=<라벨1>,<라벨2>"`로 넘긴다. GitLab 담당자는 사용자 id로 넘긴다(`-F "assignee_id=<id>"`. `assignee_ids`는 glab에서 배열로 넘어가지 않아 무시된다, id는 `glab api "users?username=<username>"`). GitHub은 `-f "assignees[]=<계정>"`. 등록 직후 같은 issue·MR을 다시 조회해 저장된 본문이 원본 파일과 같은지, 담당자와 라벨이 들어갔는지 확인한다. Windows에서는 콘솔 인코딩 때문에 비교가 틀리게 나올 수 있으므로 응답을 파일로 받아 UTF-8로 비교한다(`python -X utf8`). 토큰이나 비밀값은 본문 파일·명령줄·로그에 남기지 않는다.

## 호스트 명령

호스트는 문서 저장소 `origin` URL로 정한다(`github.com`이면 GitHub, 그 밖은 GitLab). `<h>` = `[git] host`, `<g>` = `[git] group`, `<p>` = 저장소 경로(GitLab은 `/`를 `%2F`로), `<o>/<r>` = GitHub 소유자/저장소.

| 칸 | GitLab (`glab`) | GitHub (`gh`) |
| --- | --- | --- |
| 인증 확인 | `glab auth status --hostname <h>` | `gh auth status --hostname github.com` |
| 계정 | `glab api --hostname <h> user` → `username` | `gh api user` → `login` |
| 라벨 읽기 | `glab api --hostname <h> "groups/<g>/labels?search=<라벨>"` | `gh api --paginate "repos/<o>/<r>/labels?per_page=100"` |
| 라벨 만들기 | `glab api --hostname <h> -X POST groups/<g>/labels -f name=<라벨> -f color=<#색>` | `gh api -X POST repos/<o>/<r>/labels -f name=<라벨> -f color=<색>` |
| 기본 branch 읽기 | `glab api --hostname <h> projects/<p>` → `default_branch` | `gh api repos/<o>/<r>` → `default_branch` |
| issue 만들기 | `glab api --hostname <h> -X POST projects/<p>/issues` | `gh api -X POST repos/<o>/<r>/issues` |
| MR 만들기 | `glab api --hostname <h> -X POST projects/<p>/merge_requests` | `gh api -X POST repos/<o>/<r>/pulls` (PR) |
| 쓰기 대상(승인 줄) | `<h>/<g>` | `github.com/<g>`(소유자) |
| 트리 읽기 | `glab api --hostname <h> --paginate "projects/<p>/repository/tree?ref=<b>&recursive=true"` | `gh api "repos/<o>/<r>/git/trees/<b>?recursive=1"` |
| dev 만들기 | `glab api --hostname <h> -X POST projects/<p>/repository/branches -f branch=dev -f ref=<SHA>` | `gh api -X POST repos/<o>/<r>/git/refs -f ref=refs/heads/dev -f sha=<SHA>` |
| 보호 읽기 | `glab api --hostname <h> projects/<p>/protected_branches/<b>` | `gh api repos/<o>/<r>/branches/<b>/protection` |
| 보호 | `glab api --hostname <h> -X POST projects/<p>/protected_branches -f name=<b> -f push_access_level=40 -f merge_access_level=40` | `gh api -X PUT repos/<o>/<r>/branches/<b>/protection` (PR 필수, 승인 0, `enforce_admins=true`, 나머지 null) |
| 기본 branch 바꾸기 | `glab api --hostname <h> -X PUT projects/<p> -f default_branch=dev` | `gh api -X PATCH repos/<o>/<r> -f default_branch=dev` |

## GitHub에서 지원하지 않는 것

아래 절차는 GitHub 과제에서 사람 몫이다: MR 본문 CI 검사(`ci/mr-body.yml`), 봇 토큰 서버 강제(6절), 그룹 마일스톤(GitHub은 저장소 마일스톤), Draft 게이트 원장 조회(`draft_gate.py`의 GitLab API).

## 예외

저장소를 새로 만들 때의 첫 커밋(README, AGENTS, .gitignore 등)은 issue 없이 기본 branch에 push할 수 있다. 하네스도 첫 커밋은 검사에서 뺀다. 그 이후 변경은 모두 이 절차를 따른다.
