# F-PL-10 에이전트 토큰과 구현자 관점 체크리스트

- 상태: `draft` (r2: 1단계 r1 지적 반영)
- 작성: 2026-11-20, kimsj (작성자: project-plugin 영역 담당, 마스터가 맡김) / 리뷰: (1단계 리뷰어)
- 깊이: 깊음
- 영역 설계: [project Plugin 설계](README.md)
- 읽는 계약: 없음. 읽는 외부 출력: `glab api user`, `glab api projects/<id>/members/all/<user id>`, `glab api projects/<id>/protected_branches`, `git credential fill`
- 변경 예상 지점: CP-17(새: GitLab 쓰기 자격 증명, CP-9에서 나눔), CP-16(새: 관점 역할 목록)
- ADR: [ADR-011](../../adr/ADR-011-project-plugin-agent-token.md)
- 근거: [L3 리포트](../../meetings/2026-11-20-plugin-docs-roles/report.md) 결정 질문 2, 사용자 결정 4, [0단계 요약](../../meetings/2026-11-20-plugin-docs-roles/0-summary.md) 결정 5, [요청서](../../briefs/2026-11-20-plugin-retro-m4-docs.md) R10~R12

## 1. 목적

- **토큰:** 사람은 지금 로그인 그대로 쓰고, 마스터의 GitLab 쓰기·push만 봇(Developer) 토큰으로 보낸다. 서버가 막는 것과 지시문을 나눠 적어 넘겨 쓰지 않는다.
- **관점:** 구현자 하나 구조를 두고, issue 성격에 맞는 역할 체크리스트로 구현 전 자기 점검을 하게 한다(R10). 에이전트는 늘리지 않는다(R11: QA 실행은 runner, 판정은 qa 격리 호출 그대로).

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 키체인 항목 이름 | `~/.config/project/user.toml` `agent_token_item` | 사용자 |
| 입력 | 봇 토큰 | macOS 키체인 일반 암호 | 사용자가 한 번 넣음 |
| 입력 | 저장소 issue `관점:` 줄 | `관점: <역할>` / `관점: 없음` | 마스터, 2단계 |
| 출력 | 기록 0절 `GitLab 주체: glab <계정> / push <계정>` | 한 줄 | 마스터 |
| 출력 | 구현 보고 `관점 점검` | 체크리스트 항목마다 한 줄 | 구현자 |

## 3. 동작

### 3.1 설정과 꺼내기

- `templates/user.toml`에 주석과 키 `# agent_token_item = "<키체인 항목 이름>"` — 항목 **이름만**. 토큰 값은 어떤 파일에도 쓰지 않는다.
- 사용자가 한 번 넣는 명령. `-w`를 맨 끝에 값 없이 두면 `security`가 값을 두 번 물어 셸 기록에 남지 않는다.

```bash
security add-generic-password -a "$USER" -s <항목 이름> -w
```

- 꺼내기 출력은 토큰 한 줄뿐이다(합성 줄, 값 비공개: `glpat-XXXXXXXXXXXXXXXXXXXX`). 출력을 파일·로그에 남기지 않는다.
- 마스터는 GitLab 쓰기 명령마다 그 명령에만 토큰을 준다. `export`하지 않으므로 같은 셸의 하위 에이전트에게 넘어가지 않는다. 명령 글자에는 `$(…)`만 남는다.

```bash
GITLAB_TOKEN="$(security find-generic-password -s <항목 이름> -w)" glab api --hostname <[git] host> -X POST ...
```

- push는 그 명령에만 자격 증명을 준다. 저장소·전역 git 설정은 바꾸지 않는다. `-c credential.helper=`로 앞 helper를 끄고 환경 변수만 읽는 helper를 둔다. 토큰이 비면 helper가 아무것도 내지 않는다.

```bash
GITLAB_TOKEN="$(security find-generic-password -s <항목 이름> -w)" git -c credential.helper= \
  -c 'credential.helper=!f() { test "$1" = get && test -n "$GITLAB_TOKEN" && echo "username=<봇 username>" && echo "password=$GITLAB_TOKEN"; }; f' \
  push origin <branch>
```

- helper 확인(네트워크 없음, git 2.39.5, 2026-11-20 이 PC에서 돌림): `printf 'protocol=https\nhost=h\n\n' | GITLAB_TOKEN=FAKE git -c credential.helper= -c '<위 helper>' credential fill` → `username=bot_x`, `password=FAKE` 줄, exit 0. 토큰 없이 `GIT_TERMINAL_PROMPT=0` → `fatal: could not read Username for 'https://h': terminal prompts disabled`, exit 128.
- 확인한 사실(이 PC project 저장소): `git config --show-origin --get-all credential.helper` → 시스템 `osxkeychain`, `.git/config` 빈 값, `.git/config` `!glab auth git-credential`. `glab auth status`(glab 1.113.0) → `✓ Logged in to <host> as <사람 계정> (keyring)`.
- `추정`: `GITLAB_TOKEN`일 때 `glab auth git-credential`의 동작은 확인 안 함. 위 push 명령은 glab helper를 쓰지 않아 이 추정에 기대지 않는다.

### 3.2 0단계 확인과 기록

0단계 컨펌 뒤(문서 issue를 만들기 전) 마스터가 확인하고 기록 0절에 적는다. 모두 `마스터:`(원격 GET).

1. `user.toml`에 `agent_token_item`이 없거나 견본 `<…>` 그대로 → 봇 토큰 안 씀. `GitLab 주체: glab <사람 계정> / push <사람 계정> (봇 토큰 설정 없음)`. 3.3 "서버가 강제" 줄은 적용되지 않는다.
2. 항목 이름이 있음 → 꺼내서 봇 토큰으로 `glab api user`의 `username`·`id`, 과제 저장소마다 `members/all/<id>`의 `access_level`과 `protected_branches`를 읽는다. 출력 줄 사례(glab 1.113.0, 2026-11-20): `glab api user`(사람 계정으로) → `"username":"<사람 계정>"`. `glab api projects/<project>/members/all?per_page=100`(봇 행) → `"access_level":30`. `glab api projects/<project>/protected_branches` → `"merge_access_levels":[{"id":<n>,"access_level":40,"access_level_description":"Maintainers"}]`.
3. 봇 `access_level`이 모든 저장소에서 30 이하, username이 사람 계정과 다름, `[git] protected_branches`의 branch마다 merge·push가 모두 40 이상 → `GitLab 주체: glab <봇 username> / push <봇 username>`. 이 마일스톤의 GitLab 쓰기와 push는 모두 봇 토큰으로 한다. 보호 branch가 40 미만이면 기록에 적고 3.3 "서버가 강제" 줄은 그 branch에 적용되지 않는다고 사용자에게 알린다.
4. **멈춤:** 항목 이름은 있는데 꺼낼 수 없음(항목 없음, 키체인 거부, 빈 값, macOS가 아님), `glab api user` 실패, `access_level` 40 이상, username이 사람 계정과 같음 → GitLab 쓰기·push를 하지 않고 사용자에게 올린다. **사람 계정으로 대신 진행하지 않는다.** 사용자가 이 마일스톤을 사람 계정으로 하라고 말하면 그 문구를 기록 0절과 사람 개입 표에 적고 1번 줄로 쓴다.
5. 마일스톤 중간에 꺼내기가 실패하면 그 쓰기를 멈추고 4번과 같다.

- 읽기(GET)는 사람 로그인으로 해도 된다(Draft 게이트 받기 포함). 쓰기만 봇이다.
- 담당자는 지금처럼 `user.toml` `assignee`(사람).

### 3.3 서버가 강제하는 것과 못 하는 것

확인한 사실: 세 저장소(`project`, `doc`, `project-flow`) 보호 branch는 `main`·`dev`이고 merge·push 40(Maintainer).

| 구분 | 내용 | 규칙 문장 자리 |
| --- | --- | --- |
| 서버가 강제 (봇 토큰 요청만) | **보호 branch(`main`·`dev`)** merge·직접 push 거부(봇 30 < 40) | `rules/git-workflow.md` 6절 "merge는 사람이", 루트 `README.md` 강제 장치 표 `서버` 행 |
| 서버가 강제 (봇 토큰 요청만) | 봇이 쓴 issue·댓글·MR·push의 GitLab 작성자는 봇 | `6-7-verify.md` Draft 게이트 2 끝 문장 |
| 지시문 | 보호되지 않은 branch(작업 branch·문서 branch) 사이 merge는 봇도 할 수 있다. "에이전트는 merge하지 않는다"는 그 branch에서는 지시문 | `rules/git-workflow.md` 6절 |
| 지시문 | 같은 PC에 사람 로그인(glab keyring)이 남아 있다. 구현자·실행자, `GITLAB_TOKEN` 없이 부른 마스터 명령은 사람 계정(Owner)으로 쓰고 merge할 수 있다. "GitLab 쓰기는 마스터만", "마스터는 봇 토큰으로" 둘 다 지시문 | `milestone/README.md` 주체와 권한, `rules/git-workflow.md` 6절 |
| 지시문 | 사람 계정 작성물이 사람이 쓴 것이라는 보장은 없다. 면제·갈음 문구는 대화에서 받은 문구가 원본 | Draft 게이트 2 |

- Draft 게이트 2 끝 문장: "봇 토큰으로 쓰는 동안 에이전트가 쓴 것은 작성자가 봇으로 보인다. 사람 계정 작성물이 사람이 쓴 것이라는 보장은 없으므로 면제 문구는 대화에서 받은 그대로 적는다. 봇 토큰 설정이 없으면 GitLab 작성자로 구분되지 않는다."
- 위반이 보이는 곳: 기록 0절이 봇인데 원장·MR·push 이벤트 작성자가 사람 계정인 쓰기.
- `milestone/README.md` 주체와 권한 "발급 여부는 첫 마일스톤 3단계 전에" → 3.2. `rules/git-workflow.md` 6절 "자격 증명이 생기면 … 강제한다" → 위 표 요약 + 링크.
- `milestone-log.md` 0절 `에이전트 전용 자격 증명: …` → `GitLab 주체: glab <계정> / push <계정> (봇 토큰 설정 없음 / 사람 계정 진행: "<사용자 문구>")`.
- `milestone/backlog.md` "에이전트 전용 자격 증명" 행을 지운다(사용자 결정 4).

### 3.4 구현자 관점 체크리스트

- 2단계에 마스터가 저장소 issue `## 실행`에 `관점: <역할>` 한 줄. 값: `backend` / `frontend` / `infra` / `ai-modeler` / `data-analyst` 중 하나 또는 `없음`. `qa`·`challenger`·`reviewer`(와 목록 밖 역할)는 넣지 않는다. `repo-issue.md`와 `2-ledger.md`에 문장.
- 구현자([implementer](../../../agents/implementer.md))는 `관점:`이 역할이면 `<Plugin 루트>/council/roles/<역할>.md`(#69: 마스터가 준 Plugin 루트)의 **체크리스트 행만** 읽고 구현 전에 항목마다 이 issue에 해당하는지 점검한다. 역할 파일의 책임·막을 수 있는 범위·출력은 따르지 않는다.
- 구현 보고 고정 형식(`3-5-build.md`)에 `관점 점검` 행: 항목마다 `해당 — <한 일>` / `해당 없음`.
- 역할 파일에는 `관점`·구현 지시 문구를 더하지 않는다. `council/roles/`의 이번 변경은 [F-PL-06](F-PL-06.md) 8.1의 `qa.md` 체크리스트 한 항목뿐이다. 그 항목은 기존 체크리스트 행에 더해지므로 검사는 더한 낱말 단위(AC10).
- 스택 지식은 [common.md](../../../council/roles/common.md) "스택 지식" 그대로(마스터가 스킬을 함께 넘김).
- 4단계 리뷰어 묶음은 그대로다.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| Windows·Linux 작업자 | 꺼낼 수 없음 → 3.2-4 멈춤(그 OS 꺼내기는 CP-17) |
| 봇 토큰 만료 | `glab api` 401 → 3.2-5 |
| 봇에 없는 권한(그룹 라벨 만들기 등) 거부 | 그 쓰기를 멈추고 사용자에게. 사람 계정으로 대신하지 않음 |
| issue 성격이 두 역할에 걸침 | 주된 하나만 |
| `관점:` 줄 없음(이 규칙 전 issue) | `없음`으로 봄 |

## 5. 완료 조건 (원본)

grep은 최종 head project 저장소 `git grep -n -F '<글자>' -- <파일>`. "0" 기대는 `ce30217`에서 1 이상(대조). 토큰 값은 어떤 증거 파일에도 남기지 않는다.

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-10-AC1` | 설정 항목 이름만 | `templates/user.toml`에 `agent_token_item` 1. `git grep -nE 'glpat-' -- templates/` 0 | QA 시나리오 | grep (양성: 저장소 밖 임시 파일 `glpat-` 한 줄 → 1) |
| `F-PL-10-AC2` | 명령 형식 | `rules/git-workflow.md`에 `security find-generic-password` 1, `GITLAB_TOKEN=` 1, `-c credential.helper=` 1, `test -n "$GITLAB_TOKEN"` 1. project 전체 `export GITLAB_TOKEN` 0 | QA 시나리오 | grep |
| `F-PL-10-AC3` | 사용자 한 번 명령 | 루트 `README.md`에서 `grep -nE 'security add-generic-password' \| grep -cE -- '-w`?$\|-w$'` → 1(`-w`가 줄 끝, 뒤에 값 없음) | QA 시나리오 | `grep -nE` + 파이프 두 단계 |
| `F-PL-10-AC4` | 멈춤 규칙 | `milestone/README.md`에 `사람 계정으로 대신 진행하지 않는다` 1, `access_level` 1, `protected_branches` 1. 옛 `발급 여부는 **첫 마일스톤 3단계 전에**` 0(대조) | QA 시나리오 | grep |
| `F-PL-10-AC5` | 강제·지시문 나눔 | `rules/git-workflow.md`에 `보호 branch` 1, `지시문` 1. 옛 `에이전트 전용 자격 증명(Developer 권한)이 생기면 서버 보호 설정으로 강제한다` 0(대조). 루트 `README.md` 강제 장치 표: `grep -n 'merge는-사람이' README.md \| grep -cF '\| 서버 \|'` → 1 | QA 시나리오 | grep + 파이프 |
| `F-PL-10-AC6` | Draft 게이트 2 | `6-7-verify.md`에 `작성자가 봇으로` 1. 옛 `에이전트와 사용자가 같은 계정을 쓰는 동안은 GitLab 작성자로 구분되지 않는다` 0(대조) | QA 시나리오 | grep |
| `F-PL-10-AC7` | 기록·승격 대기 | `milestone-log.md`에 `GitLab 주체: glab` 1, `에이전트 전용 자격 증명:` 0(대조). `milestone/backlog.md`에 `에이전트 전용 자격 증명` 0(대조) | QA 시나리오 | grep |
| `F-PL-10-AC8` | 관점 줄 | `repo-issue.md`에 `관점:` 1, `2-ledger.md`에 `관점:` 1, 두 파일 합쳐 `qa`·`challenger`·`reviewer` 각 1(넘기지 않음 문장) | QA 시나리오 | grep |
| `F-PL-10-AC9` | 구현자 점검 | `agents/implementer.md`에 `관점:` 1, `체크리스트 행만` 1. `3-5-build.md`에 `관점 점검` 1 | QA 시나리오 | grep |
| `F-PL-10-AC10` | 늘리지 않음 | `git diff --name-only ce30217..<head> -- council/roles/` → `council/roles/qa.md` 한 줄. 더한 낱말(`--word-diff=porcelain`의 `+` 줄)에 `관점`·`구현` 0(체크리스트가 표 한 행이라 항목을 더하면 기존 줄이 바뀌므로 줄 단위가 아니라 낱말 단위로 잼. 기준 ce30217 `qa.md`의 `구현`은 10행 입력 행 하나). `git ls-tree --name-only <head> agents/` 줄 수 = ce30217 줄 수 | QA 시나리오 | `git diff --word-diff=porcelain ce30217..<head> -- council/roles/ \| grep '^+' \| grep -v '^+++' \| grep -cE '관점\|구현'` → `0`, ls-tree `\| wc -l` 대조 |
| `F-PL-10-AC11` | 이 PC 봇 토큰 동작 | 3단계 전, 봇 토큰으로: `glab api user` username ≠ 사람 계정, 세 저장소 `access_level` ≤ 30, `protected_branches` `main`·`dev` merge·push 40. 토큰을 넣지 않았으면 기록 0절 `(봇 토큰 설정 없음)`이고 이 AC는 `미확인`(면제 대상) | 구동 측정 | `마스터:` 3.2 명령(원격 GET만). 실행 폴더엔 username·숫자만 |
| `F-PL-10-AC12` | push helper | 실행자가 `rules/git-workflow.md`의 helper 글자를 그대로 넣어 `printf 'protocol=https\nhost=h\n\n' \| GITLAB_TOKEN=FAKE git -c credential.helper= -c '<helper>' credential fill` → `username=<봇 username 자리 값>`·`password=FAKE` 줄, exit 0. 양성 대조: `env -u GITLAB_TOKEN GIT_TERMINAL_PROMPT=0`로 같은 명령 → `password=` 줄 0, exit ≠ 0 | 구동 측정 | 위 두 명령(bash, 네트워크 없음), 출력과 exit code |

## 6. QA 시나리오

QA 시나리오: [F-PL-10-qa.md](F-PL-10-qa.md).

## 7. 설계 미정

없음.

## 8. 작성자가 정한 것

키 `agent_token_item`, 꺼내기는 macOS `security`만, 못 꺼내면 멈춤(사람 계정 대신은 사용자 문구가 있을 때만), push는 glab helper를 끄고 환경 변수 helper(토큰 빈 값이면 아무것도 안 냄), username은 `glab api user`의 봇 username, 읽기는 사람 로그인 허용, 0단계 확인 셋(`access_level` ≤ 30, username ≠ 사람, 보호 branch ≥ 40), 관점 값 5개 + `없음`, 승격 대기 행 삭제.

## 9. plugin-retro-promotions 개정 (2026-11-22)

[project#39](https://gitlab.am.micube.dev/kimsj/project/-/issues/39) 댓글 2(R9·R12)와 [0단계 L2 리포트](../../meetings/2026-11-22-plugin-retro-promotions/report.md) 결정 7·10(제안 P1 채택)으로 고친다. 기준 커밋은 `project` `45d3195`.

| 개정 | 위치 | 근거 |
| --- | --- | --- |
| ① head가 바뀌면 새 worktree (R9) | 9.1, AC13 | project-flow-m5 재QA 3 거짓 실패 1건: head를 바꾼 뒤 옛 빌드 산출물로 시험 |
| ② 자기가 띄운 프로세스만 내림 (R12) | 9.2, AC14 | 구현자 프롬프트에 매번 덧붙임. 실행자·디자이너도 셸로 프로세스를 띄움 |

### 새 수단 3문

| 수단 | ① 붙는 I·K | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| head마다 새 worktree | K4, I2 | 실행자 시작 검사(ignore 파일 있으면 모두 미확인)는 이미 있음. 마스터 인계 문장을 고쳐 됨. 실행자 "그대로" 규칙은 그대로 | 없음 — 6·7단계 문장 한 구절 |
| 프로세스 줄 | K5 | 에이전트 파일 "하지 않는 것"에 한 줄 | 마스터가 프롬프트마다 덧붙이던 문장이 없어짐 |

### 9.1 새 worktree (①)

- `6-7-verify.md` 6단계 worktree 문장: "head가 바뀌면 새 head의 worktree를 새로 만들어 넘긴다. 옛 worktree를 checkout으로 바꿔 쓰지 않는다. 빌드는 그 worktree에서 시나리오의 빌드 명령으로 한다. 옛 worktree는 새 실행 보고를 받은 뒤 마스터가 지운다."
- 실행자는 바꾸지 않는다. 옛 산출물이 남은 worktree를 받으면 지금 시작 검사가 결과를 모두 "미확인"으로 만든다.

### 9.2 프로세스 (②)

- `agents/implementer.md`·`runner.md`·`designer.md`의 "하지 않는 것"에 한 줄: "프로세스는 자기가 띄운 것(그 PID와 자식)만 내린다. 이름이나 패턴으로 내리지 않는다(`pkill`, `killall`, `taskkill /IM`, `Stop-Process -Name`, `kill $(pgrep …)`)."
- 명령 목록은 예시다. 기준은 "자기가 띄운 것"이다(관찰: 명령 목록 방식은 빈틈이 생김). 자식까지 내리려면 띄울 때 프로세스 그룹을 따로 두고 그 그룹을 내린다.

### 9.3 완료 조건 (이번 개정)

grep으로 "1 이상"이나 "1"을 기대하는 글자는 `45d3195`에서 0이다(대조).

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-10-AC13` | 새 worktree | `6-7-verify.md`에 `새로 만들어 넘긴다` 1, `checkout으로 바꿔 쓰지 않는다` 1, `옛 worktree는` 1 | QA 시나리오 | grep |
| `F-PL-10-AC14` | 프로세스 줄 | `agents/implementer.md`·`runner.md`·`designer.md` 각각의 `## 하지 않는 것` 절(다음 `## ` 전)에 `자기가 띄운 것` 1, `pkill` 1 | QA 시나리오 | grep |

작성자가 정한 것: 고칠 곳은 마스터 인계(실행자 규칙 그대로), 옛 worktree는 마스터가 지움, 기준은 자기가 띄운 것(자식 포함)·명령은 예시.

- QA 시나리오(이번 개정 AC13~14): [F-PL-10-qa-retro.md](F-PL-10-qa-retro.md)
