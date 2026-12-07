# F-PL-16 워크 패키지 GitLab 반영 (만들기·날짜 조정·닫기·원장 표시)

- 상태: `draft`
- 작성: 2026-11-28, 1단계 설계 작성자(Opus 5.5, 마일스톤 `planning-layer`) / 리뷰: 반론자·테크 리드·QA·인프라 (사용자 결정 2026-11-28) / 갱신: 2026-11-28 (1단계 리뷰 r1 반영: 반영 안 표 겹침 없앰·끝남·원장에 있음, `갱신:` 줄, 쓰기 토큰·AC9, 쓰기 직전 시험 그룹 대조, 공통 절은 F-PL-14 3.6. 리뷰 r2 반영: 당긴 것의 비교 기준 = 원장 마지막 기간 행, plan exit, 쓰기 직전 대조에 호스트·0단계 쓰기. 리뷰 r3 반영: 시험 쓰기는 래퍼 `gw`·`gpush`(대조와 요청이 같은 함수·같은 값). r4: 그룹 id 조회 실패 exit 3, `user.toml` 해석 실패 exit 2, push 뒤 fetch·SHA 대조, 과제 그룹은 서버 `search`로만 읽음, 읽기 실패 AC, 계획 경로 = `[plan] file` 값)
- 깊이: 깊음
- 개념: K5(주체: 마스터만 GitLab 쓰기), K3(사본: GitLab 날짜), K1(⚠ 승인)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청이라 과제 정의서에 넣지 않음 (요청서 R3·R4·R7·R12 대응)
- 읽는 계약: [계획 파일](../../contracts/plan.md) `version`·`history`·`phases`·`work_packages`. GitLab REST API v4(그룹 마일스톤, 문서 저장소 issue), 원장 형식 2 `### 계획 변경` 표(`project/milestone/templates/milestone-ledger.md`)
- 변경 예상 지점: CP-22, CP-12(원장 형식 2 `### 계획 변경`·`갱신:` 줄을 읽고 씀)
- ADR: [ADR-016](../../adr/ADR-016-project-plugin-planning-layer.md) 결정 2·6
- 근거: [0단계 리포트](../../meetings/2026-11-28-planning-layer/report.md) 결정 질문 2·착수안 ④, 사용자 D3 "다음 마일스톤까지", D5 "원장 표시만"

## 1. 목적

계획 파일이 merge되면 마스터가 그 판대로 GitLab 그룹 마일스톤(= 워크 패키지)을 만들고, 날짜가 바뀌거나 행을 뺐을 때 **당기지 않은 것만** GitLab 날짜를 고치거나 닫는다(⚠ 승인). 이미 당긴 것은 GitLab을 건드리지 않고 그 원장 계획 변경 표에 한 행만 더한다. 끊긴 뒤 다시 돌려도 중복이 생기지 않아야 한다. 틀리면 진행 중인 마일스톤의 기한이 몰래 바뀌거나 같은 이름 마일스톤이 둘 생기므로 깊음이다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 계획 파일 | 문서 저장소 `origin/<default_branch>`의 `[plan] file`(`git show`) | 마스터가 먼저 `git fetch` |
| 입력 | 기본 branch | `GET projects/<그룹>%2F<[git] ledger_repo>` `default_branch` | GitLab |
| 입력 | 그룹 마일스톤 | `GET groups/<그룹>/milestones?state=all&per_page=100`(`--paginate`, 모든 쪽) | GitLab |
| 입력 | 원장 | `GET projects/<그룹>%2F<ledger_repo>/issues?labels=ledger&state=all&per_page=100`(`--paginate`, 모든 쪽)의 `iid`·`milestone.id`·`description` | GitLab |
| 입력 | 오늘 | Asia/Seoul 달력일, 테스트는 `--today` | — |
| 설정 | 과제 설정·대상 그룹 | [F-PL-14](F-PL-14.md) 3.6. 대상 그룹 = 읽은 설정의 `[git] group`. 시험은 시험 설정으로 돌린다(3.5) | `project.toml` |
| 입력 | 쓰기 토큰 | `--token-item <이름>`, 없으면 `$HOME/.config/project/user.toml`의 `agent_token_item`. 꺼내기는 `security find-generic-password -s <이름> -w`(실행 파일은 환경 변수 `PLAN_SECURITY`, 기본 `security`) | 키체인(3.4, 값은 도구 안에서만) |
| 출력 | 반영 안 | `plan.py gitlab plan` 표준 출력(3.3) | 계획 도구 |
| 출력 | GitLab 쓰기 | `POST groups/<그룹>/milestones`, `PUT groups/<그룹>/milestones/<id>`(`start_date`·`due_date` 또는 `state_event=close`), `PUT projects/<…>/issues/<iid>`(`description`) | `plan.py gitlab apply`. 토큰은 도구가 꺼내 그 쓰기 glab 호출의 환경 변수 `GITLAB_TOKEN`에만 준다([Git 절차](../../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명)와 같은 뜻: 그 명령에만, 비면 쓰지 않음) |

외부 도구 출력 줄(**형식 출처로만** 쓴다. 테스트 입력은 이 줄과 키·형식만 같고 id·제목·시각·URL 값은 모두 합성으로 만든다):
- 그룹 마일스톤: `[{"id":74,"iid":15,"group_id":1522,"title":"planning-layer","description":"원장: https://gitlab.example.test/demo/group/doc/-/issues/80","state":"active","created_at":"2026-11-28T19:40:55.329+09:00","updated_at":"2026-11-28T19:41:18.678+09:00","due_date":"2026-12-11","start_date":"2026-11-28","expired":false,"web_url":"https://gitlab.example.test/groups/demo/group/-/milestones/15"}]` — 출처: glab 1.113.0 `glab api "groups/<그룹>/milestones?title=planning-layer"`, 2026-11-28 작성자 실행(호스트·그룹 경로만 가명).
- 원장 찾기(필드만 뽑음): `[{"iid": 80, "state": "opened", "labels": ["docs", "ledger"], "milestone": {"id": 74, "title": "planning-layer"}}]` — 출처: glab 1.113.0 `glab api "projects/<그룹>%2Fdoc/issues?milestone=planning-layer&labels=ledger&state=all"`을 `iid`·`state`·`labels`·`milestone.id`·`milestone.title`만 남겨 뽑음, 2026-11-28 작성자 실행.
- 쪽 나누기: `In --paginate mode, all pages of results are requested sequentially until no more pages of results remain.` — 출처: glab 1.113.0 `glab api --help`, 2026-11-28 작성자 실행. 도구는 응답 머리(`X-Next-Page`)를 직접 읽지 않고 `--paginate`에 맡긴다.

## 3. 동작

### 3.0 설정과 GitLab 호출

[F-PL-14](F-PL-14.md) 3.6(계획 도구 공통)을 따른다. 출력 첫 줄은 `그룹 <group>`이다.

### 3.1 읽는 판

- 계획 파일은 기본 branch에 merge된 판만 읽는다: `default_branch`를 GitLab에서 받고 문서 저장소 로컬의 `origin/<default_branch>`에서 `git show`로 읽는다. 작업 폴더 파일·다른 branch는 읽지 않는다. 읽은 커밋 7자리를 출력 둘째 줄(첫 줄 `그룹 <group>` 다음)에 보인다(`계획 <경로>@<7자리> 판 <version>`). `<경로>`는 과제 설정 `[plan] file` 값 그대로(workspace 기준, 예 `docs/schedule.toml`)이고 원장 행 `<경로>@<7자리>`도 같은 값이다.
- 그 판이 `plan.py check` exit 0이 아니면 exit 2, GitLab에 아무것도 쓰지 않는다.

### 3.2 범위와 당김

- **다음 프로젝트 마일스톤** = `kind = "milestone"` 행 중 유효 날짜 ≥ 오늘인 가장 이른 것. 없으면 마지막 마일스톤.
- **범위 안** = `dropped`가 없고 납품 마일스톤 유효 날짜 ≤ 다음 프로젝트 마일스톤 유효 날짜인 워크 패키지.
- **GitLab 짝** = 그룹 마일스톤 중 `title` = slug(대소문자 그대로)인 것. 둘 이상이면 충돌.
- **당김** = 그 그룹 마일스톤 `id`를 `milestone.id`로 가진 원장(라벨 `ledger`, 상태 무관)이 1개 이상. 2개 이상이면 충돌.

### 3.3 반영 안 (`plan.py gitlab plan`)

계획 파일 행 순서대로 워크 패키지마다 한 줄(첫 줄 `그룹 <group>`, 둘째 줄 `계획 …`, 3.1 다음). 마지막 줄은 `합계 만듦 <a> 날짜 <b> 닫음 <c> 원장 표시 <d> 같음 <e> 건너뜀 <f> 충돌 <g>`(`같음`은 뒤 글자가 붙은 줄도 셈). exit: 0 = 안을 다 냄(충돌·⚠ 줄이 있어도 0, 그 셈은 apply exit), 1 = GitLab 읽기 실패(4절), 2 = 계획 파일·설정 오류(3.1).

행은 서로 겹치지 않는다(GitLab 짝 상태 × 당김 × 계획 행으로 한 행만 맞음). "날짜 같음" = GitLab `start_date`·`due_date`가 계획 행 `start`·`due`와 둘 다 같음(당기지 않은 것, 행 5·6). 당긴 것(행 8~10)은 GitLab 날짜가 아니라 **기준 기간**과 비교한다: 기준 기간 = 그 원장 `### 계획 변경` 첫 표에서 `무엇`이 `워크 패키지 기간 `으로 시작하는 **마지막** 행의 `→` 뒤 기간, 그런 행이 없으면 GitLab `start_date`~`due_date`. "기간 같음" = 계획 행 `start`~`due` = 기준 기간. "뺌 행 있음" = 첫 표에 `무엇`이 `워크 패키지 계획에서 뺌`인 행이 있음(끝의 ` (계획 판 <v>)`는 빼고 비교). 그래서 계획이 B→C→B로 바뀌면 마지막 B도 새 행으로 남고(기준 기간 C ≠ B), 같은 판을 다시 돌리면 기준 기간 = 계획이라 더하지 않는다. 날짜와 상관없이 판만 올린 다음 판도 더하지 않는다.

| # | GitLab 짝 | 당김 | 계획 행 | 줄 |
| --- | --- | --- | --- | --- |
| 1 | 둘 이상 / 하나인데 원장 둘 이상 | — | — | `충돌 <slug> 같은 제목 <n>개` / `충돌 <slug> 원장 <n>개` |
| 2 | 없음 | — | 범위 안, `dropped` 없음 | `만듦 <slug> <start>~<due>` |
| 3 | 없음 | — | 범위 밖, `dropped` 없음 | `건너뜀 <slug> 다음 마일스톤 뒤` |
| 4 | 없음 | — | `dropped` | `건너뜀 <slug> 뺀 행` |
| 5 | 열림 | 아니오 | 날짜 같음, `dropped` 없음 | `같음 <slug>` |
| 6 | 열림 | 아니오 | 날짜 다름, `dropped` 없음 | `날짜 <slug> <GitLab start>~<due> → <start>~<due> ⚠` |
| 7 | 열림 | 아니오 | `dropped` | `닫음 <slug> ⚠` |
| 8 | 열림 | 예 | `dropped` 없음, 기간 같음 | 기준 기간이 원장 행에서 왔으면 `같음 <slug> 원장에 있음`, GitLab 날짜에서 왔으면 `같음 <slug>` |
| 9 | 열림 | 예 | `dropped` 없음·기간 다름, 또는 `dropped`·뺌 행 없음 | `원장 표시 <slug> <ledger_repo>#<iid> <무엇>` (무엇 = `워크 패키지 기간 <기준 start>~<기준 due> → <start>~<due> (계획 판 <v>)` 또는 `워크 패키지 계획에서 뺌 (계획 판 <v>)`) |
| 10 | 열림 | 예 | `dropped`, 뺌 행 있음 | `같음 <slug> 원장에 있음` |
| 11 | 닫힘 | 예 | 무엇이든(날짜 같음·다름, `dropped` 유무) | `같음 <slug> 끝남` (정상 완료: 9단계가 닫음. 쓰기 0, 충돌 아님) |
| 12 | 닫힘 | 아니오 | `dropped` | `같음 <slug>` (이미 닫음) |
| 13 | 닫힘 | 아니오 | `dropped` 없음 | `충돌 <slug> 닫힌 마일스톤` (원장 없이 닫힘) |

- 범위 밖이어도 GitLab 짝이 이미 있으면 표대로 다룬다(만들기만 범위로 거름).
- 계획 파일에 없는 제목의 그룹 마일스톤은 보지 않는다(줄 없음).
- plan은 GET만 한다.

### 3.4 반영 (`plan.py gitlab apply [--approved "<사용자 문구>"]`)

- 3.3과 같은 판·같은 GitLab 읽기로 안을 다시 만든 뒤 행 순서대로 쓴다:
  - `만듦`: `POST` `title`=slug, `start_date`, `due_date`, `description` = `<name>` 줄과 `계획: <경로> 판 <version>` 줄.
  - `날짜`·`닫음`(⚠): `--approved`가 비어 있지 않을 때만 `PUT`. 없으면 쓰지 않고 그 줄 끝에 `(승인 없어 안 함)`.
  - `원장 표시`: 원장 템플릿(`project/milestone/templates/milestone-ledger.md`) 쓰기 규칙대로 한다. ① 쓰기 직전에 그 원장을 다시 받는다(`GET projects/<…>/issues/<iid>`). ② `원장 형식:` 줄이 `2`가 아니면 쓰지 않는다(4절). ③ 그 본문의 `### 계획 변경` 절 첫 표 끝에 행 `| <오늘> | <무엇> | <그 판 history.confirm> | <경로>@<커밋 7자리> |`를 더하고, `갱신:` 줄 값을 지금 UTC(`YYYY-MM-DDTHH:MM:SSZ`)로 바꾼다. 그 밖 줄은 바꾸지 않는다. ④ `PUT` 뒤 다시 받아 보낸 본문과 대조한다. 다르면 `실패 <slug> 원장 대조`, exit 1(다시 돌리면 ①부터). ①에서 다시 받은 본문으로 3.3 기준 기간·뺌 행을 다시 셈해 행 8·10이 되면(이미 더해짐) 쓰지 않는다. **그 그룹 마일스톤에는 쓰지 않는다**(날짜·상태 그대로, 0단계 규칙 "GitLab start·due는 바꾸지 않는다"와 같음).
  - `같음`·`건너뜀`·`충돌`: 쓰지 않음.
- **쓰기 토큰:** 쓸 줄(`만듦`·승인 받은 `날짜`·`닫음`·`원장 표시`)이 하나라도 있으면 첫 쓰기 전에 2절 쓰기 토큰을 한 번 꺼내 쓰기 glab 호출의 환경 변수 `GITLAB_TOKEN`에만 준다(읽기 GET 호출에는 주지 않음, 셸 환경·파일·출력에 두지 않음). 항목 이름이 **없으면**(`--token-item`도 `agent_token_item`도 없거나 견본 `<…>` 그대로) 봇 토큰 설정 없는 과제로 보고 사람 로그인(glab 로그인)으로 쓴다: 첫 쓰기 전에 `GitLab 주체: glab 로그인 (봇 토큰 설정 없음)` 줄을 내고, 쓰기 호출 환경에서 `GITLAB_TOKEN`을 지운다([Git 절차](../../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명) "`agent_token_item`이 없으면 봇 토큰을 쓰지 않는다"와 같음). 항목 이름이 **있는데** 꺼내기 실패·빈 값 → 쓰기 호출 0, exit 2 `멈춤: GitLab 토큰 없음`(빈 값이면 glab이 사람 로그인으로 넘어가므로 그 경우 `GITLAB_TOKEN` 없는 쓰기 호출을 하지 않는다). 쓰기 응답 401·403 → 그 자리에서 멈추고 `멈춤: GitLab 쓰기 거부 <코드>`, exit 2, 뒤 쓰기 0, 사람 로그인·다른 수단으로 다시 하지 않음.
- 쓰기 하나가 그 밖의 2xx 아닌 응답이면 그 자리에서 멈추고 `실패 <slug> <HTTP 코드>`, exit 1. 다시 돌리면 3.3이 이미 된 것을 `같음`으로 보므로 남은 것만 쓴다.
- `--approved` 문구는 출력 끝 `승인: <문구>` 한 줄로 보인다(마스터가 기록 사람 개입 표에 옮김).
- exit: 0 = 모든 줄 처리(승인 없어 안 한 것·충돌 0), 1 = 승인 없어 안 함·충돌·실패 중 하나라도, 2 = 계획 파일·설정 오류·토큰 없음·쓰기 거부(401·403).
- 워크 패키지를 지우지 않는다(GitLab 마일스톤 DELETE 없음).

### 3.5 시험 그룹에서 재기 (AC8, F-PL-18 AC4)

- hyunwoo 설정 `[plan] test_group` = 사용자가 만든 시험용 하위 그룹 경로(만든 뒤 사용자가 알려 줌). 실제 GitLab 측정은 이 그룹에서만 하고 과제 그룹(`[git] group`)에는 쓰지 않는다.
- 시험 설정: 시험 문서 저장소 `<test_group>/<[git] ledger_repo>`의 로컬 clone 안에 둔 `project.toml`. `[git] group` = `test_group`, `host`·`ledger_repo`·`[plan] file`·`[docs]`는 같은 꼴, `[plan] test_group`은 두지 않는다. 그 clone에 `git config project.config <그 파일>`을 두고 그 clone에서 도구(와 F-PL-18 AC4의 0단계)를 돌린다.
- 경로가 풀리는 곳: 시험 clone 폴더 이름은 `docs`로 둔다(`<실행 폴더>/ws/docs`). 그래서 workspace = `<실행 폴더>/ws`이고 `[plan] file`·`[docs]`의 workspace 기준 경로(`docs/plans/`, `docs/meetings/` 등, F-PL-14 3.6)는 모두 시험 clone 안으로 풀린다. F-PL-18 AC4의 0단계가 만드는 기록·회의 폴더도 시험 clone 안에 생기고 과제 문서 저장소에는 생기지 않는다(F-PL-18 QA가 과제 쪽 앞뒤를 대조).
- 실행 전 대조(실행자, 한 번): 시험 설정 `[git] group` = hyunwoo `[plan] test_group`이고 ≠ hyunwoo `[git] group`, `GET groups/<test_group>` 200, 원장 저장소 GET 200, 그룹 라벨 `ledger`·`docs`가 시험 그룹에서 보임. 하나라도 아니면 측정하지 않고 멈춰 사용자에게 올린다.
- **시험 쓰기 래퍼(`마스터:`, 쓰기마다. 대조와 요청이 같은 함수·같은 값):** 시험 측정의 GitLab 쓰기는 모두 아래 둘을 거친다. 대조할 값과 요청에 쓰는 값을 따로 받지 않으므로 둘이 갈라질 수 없다. 래퍼가 막으면 exit ≠ 0, 요청 0이고, 쓰기마다(막은 것 포함) 쓰기 로그에 한 줄을 남긴다. 래퍼 밖 GitLab 쓰기·push는 하지 않는다.
  - 공통 대조: 시험 설정(시험 clone의 그 파일. clone 전 준비 쓰기는 같은 내용의 원본) `[git] group` = `test_group` ≠ hyunwoo `[git] group`, 시험 설정 `[git] host` = hyunwoo `[git] host`.
  - `gw <METHOD> <api 경로> [glab 인자…]`: 경로를 URL 디코드해 `groups/<test_group>/` 또는 `projects/<test_group>/`로 시작하고 `..`가 없음을 대조한 뒤, 같은 함수 안에서 그 경로 그대로 `glab api --hostname <hyunwoo [git] host> -X <METHOD>`를 부른다. 저장소 만들기(`POST projects`)만은 래퍼가 `namespace_id`(= `test_group`의 id)·`path`(= `ledger_repo`)를 스스로 채우고 호출자 인자를 쓰지 않는다. id 조회가 실패하거나 값이 비거나 숫자가 아니면(`null` 포함) exit 3, POST 0.
  - `gpush <branch>`: 원격을 origin에서 읽지 않고 `https://<hyunwoo host>/<test_group>/<ledger_repo>.git`을 만들어 그 URL로 직접 push한다. branch = 실행 전 대조에서 받은 시험 원장 저장소 `default_branch`(합성 계획 판) 또는 `docs/`로 시작(0단계 기록 branch). 기본 branch push 뒤에는 시험 clone에서 `git fetch origin` 하고 `HEAD` = `origin/<default_branch>` SHA인지 대조한다(도구는 fetch한 ref를 읽으므로, 다르면 그 판 측정을 하지 않음).
  - `gitlab apply`: 도구의 쓰기도 `PLAN_GLAB`(F-PL-14 3.6)을 래퍼 실행 파일로 두어 요청마다 `gw`와 같은 대조를 거친다(GET은 호스트만 대조, 쓰기 토큰은 도구가 준 것 그대로). 바로 앞 `gitlab plan`이 exit 0일 때만 apply로 가고(`set -o pipefail`), apply를 다시 돌릴 때마다 plan도 새로 돌린다.
  - 토큰: [Git 절차](../../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명) 꼴. `user.toml`이 없거나 `agent_token_item`이 없거나 견본 `<…>`이면 사람 로그인. `user.toml`이 있는데 읽기·TOML 해석이 실패하거나, 항목이 있는데 못 꺼내면 exit 2·요청 0(실패를 "설정 없음"으로 읽지 않음).
  - 0단계 쓰기(F-PL-18 AC4): `/project:intake`가 시험 clone에서 하는 GitLab 쓰기(문서 issue·원장 issue·문서 MR, 그룹 마일스톤 `description` PUT)와 기록 branch push도 마스터가 `gw`·`gpush`로 한다.
  - 셸 함수 규칙(QA): 함수는 마지막 명령의 exit를 돌려준다(`echo "exit=$?"`로 덮지 않음). 쓰기가 있는 블록은 `set -eo pipefail`이라 하나가 실패하면 뒤 단계가 돌지 않는다. `&&`·`||` 목록 안에서는 `set -e`가 무시되므로(bash 매뉴얼) 순서가 걸린 쓰기는 `&&`로 잇는다.
  - 라벨이 시험 그룹에서 안 보일 때만 `마스터:`가 [Git 절차](../../../rules/git-workflow.md) 1절대로 `gw`로 만든다(`[git] group`의 하위 그룹이면 물려받아 만들지 않음).
- 준비(`마스터:`, 7절 결정): 시험 원장 저장소와 라벨은 마스터가 만들고, 합성 계획 판은 시험 저장소 기본 branch에 마스터가 직접 push한다(시험 저장소 한정). 과제 저장소에는 이 예외가 없다. 준비 쓰기(라벨·저장소·push)도 래퍼로 하고 토큰은 위 꼴이다. 지금 이 과제는 봇 토큰 설정이 없으므로(사람 로그인) 준비 쓰기는 glab 로그인·사람 git 자격 증명으로 한다(주체 줄은 3.4와 같은 `GitLab 주체: glab 로그인 (봇 토큰 설정 없음)`).

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 원장 `원장 형식:` 줄이 `2`가 아님(형식 1 원장 등) | 절이 있어도 쓰지 않음. `원장 표시` 줄 끝 `(원장 형식 <n>, 안 함)`, exit 1 |
| 원장 형식 2인데 본문에 `### 계획 변경` 절이 없음 | `원장 표시` 줄 끝 `(계획 변경 절 없음, 안 함)`, exit 1 |
| GitLab 읽기 실패(401·5xx·시간 초과) | 아무것도 쓰지 않고 exit 1 `GitLab 읽기 실패 <요청> <코드>` |
| 목록이 100개 넘음 | `glab api --paginate`로 모든 쪽을 받음(2절 출처 줄) |
| 쓰기 토큰 항목이 있는데 빈 값·꺼내기 실패 | 쓰기 0, exit 2 `멈춤: GitLab 토큰 없음`(3.4) |
| 쓰기 401·403 | 그 자리에서 exit 2 `멈춤: GitLab 쓰기 거부 <코드>`, 뒤 쓰기 0(3.4) |
| 오늘이 모든 마일스톤 뒤 | 다음 프로젝트 마일스톤 = 마지막 마일스톤 |
| 사용자가 GitLab에서 날짜를 손으로 바꿈(당기지 않은 것) | 계획과 다르면 `날짜 … ⚠`로 계획 값으로 되돌리는 안이 나옴(원본은 계획 파일) |

## 5. 완료 조건 (원본)

테스트는 가짜 GitLab(요청 메서드·경로·본문·`GITLAB_TOKEN` 유무를 기록, 응답은 2절 출력 줄과 키·형식만 같은 합성 JSON. 값은 모두 합성), 가짜 키체인(`PLAN_SECURITY`, 합성 토큰 `qa-gitlab-token-0001`을 냄, `HOME`은 임시 폴더)과 합성 계획 파일(F-PL-14 A 기반, 마일스톤 3·워크 패키지 6)을 쓴다. 문서 저장소는 테스트가 만든 임시 git 저장소(`origin/main`). `--today`는 고정.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-16-AC1` | 반영 안 (CP-22) | 3.3 표 행마다 한 사례 이상을 담은 GitLab 상태에서 `gitlab plan` 출력이 테스트의 기대 줄과 글자·순서까지 같고 합계 줄이 맞다. 다음 마일스톤 뒤 워크 패키지는 `건너뜀`. 행 11 사례는 날짜 같음·날짜 다름 둘(둘 다 `같음 <slug> 끝남`, 그 워크 패키지 쓰기 0, exit에 영향 없음), 행 12·13은 각각 하나. 요청은 모두 GET. 가짜 GitLab이 마일스톤 목록 GET에 500 → exit 1, 줄 `GitLab 읽기 실패 groups/<그룹>/milestones 500`, 워크 패키지 줄·합계 줄 0. 가짜 GitLab 응답은 2절 출력 줄과 키·형식이 같은 합성 값이다(실제 값을 쓰지 않음) | 테스트 | `test_f_pl_16_ac1_*` |
| `F-PL-16-AC2` | 만들기와 다시 돌림 | GitLab 짝 없음 + 범위 안 3개 → `apply`의 쓰기 요청 = `POST groups/<그룹>/milestones` 3개(본문 `title`·`start_date`·`due_date`가 계획 값), 그 밖 쓰기 0. 바로 다시 `plan` → 그 3개 `같음`, 다시 `apply` → 쓰기 0 | 테스트 | `test_f_pl_16_ac2_*` |
| `F-PL-16-AC3` | 끊긴 뒤 중복 0 | 가짜 GitLab이 둘째 `POST`에 500 → exit 1, `실패 <slug> 500`, 셋째 POST 없음. 응답을 정상으로 돌리고 다시 `apply` → POST 2개(둘째·셋째)만. 끝에 제목마다 그룹 마일스톤 1개. `apply`가 안을 다시 만들며 읽는 원장 목록 GET에 401 → exit 1 `GitLab 읽기 실패 projects/<…>/issues 401`, 쓰기 요청 0(쓰기 401의 exit 2와 다름, 3.4) | 테스트 | `test_f_pl_16_ac3_*` |
| `F-PL-16-AC4` | 당기지 않은 것만 날짜·닫기, ⚠ 승인 | 당기지 않은 워크 패키지 날짜 변경 1·`dropped` 1, 당긴 것 날짜 변경 1. `--approved` 없이 `apply` → `PUT …/milestones/<id>` 0, 두 줄 끝 `(승인 없어 안 함)`, exit 1. `--approved "응 바꿔"` → `PUT` 2개(하나는 `start_date`·`due_date`만, 하나는 `state_event=close`만), 당긴 것의 마일스톤 id로 가는 `PUT` 0, 출력 끝 `승인: 응 바꿔`, exit 0 | 테스트 | `test_f_pl_16_ac4_*` |
| `F-PL-16-AC5` | 당긴 것은 원장 표시만 | AC4의 당긴 워크 패키지: PUT 직전 그 원장 GET 1개, 원장 `PUT` 1개, PUT 뒤 GET 1개. 보낸 본문과 원래 본문의 차이 = `### 계획 변경` 첫 표 끝에 더한 한 행(날짜·`무엇`·그 판 `history.confirm`·`<경로>@<7자리>`) + `갱신:` 줄 값만 바뀜(`^갱신: \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$`), 그 밖 줄 변화 0. PUT 뒤 GET이 보낸 본문과 다르게 오면 `실패 <slug> 원장 대조`, exit 1. 다시 `plan` → `같음 <slug> 원장에 있음`, 다시 `apply` → 원장 `PUT` 0. 날짜는 그대로 두고 판만 올린 다음 판에서도 `같음 <slug> 원장에 있음`. 되돌림(GitLab 기한 A 고정, 계획을 B→C→B 세 판으로): 판마다 원장 `PUT` 1개, 셋째 판의 더한 행 `무엇` = `워크 패키지 기간 <C> → <B> (계획 판 <v>)`(기준 기간 = 마지막 행의 C), 셋째 판을 다시 `apply` → 원장 `PUT` 0·`같음 <slug> 원장에 있음`. 계획을 A(GitLab 값)로 되돌린 판도 행 1(`<직전 기준> → <A>`). 원장에 기간 행이 없고 계획 = GitLab 날짜 → `같음 <slug>`(PUT 0). `원장 형식: 1`인 원장 → `(원장 형식 1, 안 함)`, PUT 0, exit 1. 당긴 것 + `dropped` → `무엇` = `워크 패키지 계획에서 뺌 (계획 판 <v>)`, 닫기 요청 0. 원장 본문에 그 절이 없으면 `(계획 변경 절 없음, 안 함)`, exit 1 | 테스트 | `test_f_pl_16_ac5_*` |
| `F-PL-16-AC6` | merge된 판만 | 임시 저장소 작업 폴더의 계획 파일을 고치고(커밋 안 함) 다른 branch에 다른 판을 커밋해도 `plan` 둘째 줄(`계획 …`)의 커밋 7자리 = `origin/main` 커밋, 출력이 `origin/main` 판 기준. `origin/main` 판이 검사 exit 1이면 `apply` exit 2, 쓰기 0 | 테스트 | `test_f_pl_16_ac6_*` |
| `F-PL-16-AC7` | 충돌 | 같은 제목 둘·원장 없이 닫힌 마일스톤(`dropped` 없음, 3.3 행 13)·원장 둘 사례마다 `충돌 …` 줄, 그 워크 패키지 쓰기 0, `apply` exit 1(`plan`은 같은 줄을 내고 exit 0, 3.3). 다른 워크 패키지의 쓰기는 진행 | 테스트 | `test_f_pl_16_ac7_*` |
| `F-PL-16-AC8` | 실제 GitLab (시험 그룹만) | 3.5 시험 설정으로만 잰다(실행 전 대조가 아니면 멈춤). 모든 쓰기(라벨·저장소·push·`apply`·시험 원장 issue)는 3.5 래퍼로만 하고 쓰기 로그에 남는다. 래퍼 대조(가짜 glab·git이 요청을 기록): 과제 그룹 경로, `..` 경로, 시험 설정 그룹 = 과제 그룹, 시험 설정 호스트 = 다른 호스트, 요청 호스트 = 다른 호스트(`PLAN_GLAB` 래퍼), 기본 branch·`docs/*` 밖 branch를 주면 래퍼 exit ≠ 0·요청 0. 저장소 만들기에서 그룹 id 조회 실패·`null` → exit 3, POST 0. 시험 그룹 경로·기본 branch면 요청 1(양성). 기본 branch push마다 `HEAD` = fetch한 `origin/<기본 branch>`. 도구 출력 첫 줄 `그룹 <test_group>`, 둘째 줄 `계획 …`. 과제 그룹 쓰기 0: 측정 앞뒤 과제 그룹 `milestones?search=qa<R>&state=all`(서버 쪽 거르기, 합성 접두사 밖 행은 받지 않음)에서 이번 합성 slug 접두사 제목인 마일스톤 수가 0(측정 중 사람이 과제 그룹의 다른 마일스톤을 바꿔도 영향 없음). 과제 그룹 응답은 파이프 안에서 그 수만 세어 숫자 하나만 남기고 제목·날짜·id를 파일에 쓰지 않는다. 6단계 실행자: 합성 계획(워크 패키지 2) → 마스터가 `apply` → `glab api groups/<시험 그룹>/milestones?state=all`의 그 제목 2개가 계획 날짜와 같음. 다시 `plan` → 둘 다 `같음`. 날짜 바꾼 판 + `--approved` → GitLab 날짜가 새 값. `dropped` 판 → `state` = `closed`. 시험 원장 issue(라벨 `ledger`, 그 마일스톤)를 하나 달고 날짜를 바꾼 판 → 그 마일스톤 날짜 그대로, 원장 본문 행 1 | 구동 측정 | 6단계 실행자 읽기 + `마스터:` 쓰기, `glab api` 앞뒤 대조 |
| `F-PL-16-AC9` | 쓰기 토큰 실패 경로 (보안 축) | 쓸 줄이 있는 상태에서 ② 가짜 키체인이 빈 값 ③ 가짜 키체인 exit 1 각각: exit 2 `멈춤: GitLab 토큰 없음`, 쓰기 호출 0. ① 항목 이름 없음(부모 환경에 `GITLAB_TOKEN=qa-gitlab-token-0001`을 둠): `GitLab 주체: glab 로그인 (봇 토큰 설정 없음)` 줄 1, 쓰기 호출 환경의 `GITLAB_TOKEN` 0, 키체인 호출 0. ④ 가짜 GitLab이 그 토큰에 첫 POST 401 → exit 2 `멈춤: GitLab 쓰기 거부 401`, 뒤 쓰기 호출 0. ⑤ 같은 사례 403 → `… 403`, 뒤 쓰기 0. ②~⑤ 모두 `GITLAB_TOKEN` 없는(사람 로그인으로 가는) 쓰기 호출 0, ①~⑤ 모두 읽기 GET 호출에 `GITLAB_TOKEN` 0. 표준 출력·오류·테스트 임시 폴더 파일에 `qa-gitlab-token-0001` 0건. 대조: 정상 토큰이면 쓰기 호출마다 `GITLAB_TOKEN` = 그 값, exit 0. push 경로(3.5 `gpush`, 도구 밖): ⑥ 항목 이름이 있는데 가짜 키체인 조회 실패 → exit 2, push 호출 0 ⑦ 원격이 인증 거부(가짜 git exit 128) → `gpush` exit ≠ 0이고 `&&`로 이은 뒤 쓰기 0 ⑧ `user.toml`이 TOML 문법 오류 → `gw`·`gpush` exit 2, 요청·push 0(사람 로그인으로 가지 않음) | 테스트 + QA 시나리오 | `test_f_pl_16_ac9_*`(①~⑤), ⑥~⑧은 F-PL-16 QA 래퍼 실험(가짜 키체인·git) |

## 6. QA 시나리오

QA가 따로 쓴다(`F-PL-16-qa.md`).

## 7. 설계 미정

없음.

정한 것(사용자 결정 2026-11-28 질문 창):

| 항목 | 결정 | 문구 |
| --- | --- | --- |
| 시험 원장 저장소와 합성 계획 판 | ① 사용자가 시험용 하위 그룹을 만들면 그 안에 마스터가 kimsj 계정으로 원장 저장소 `<test_group>/<ledger_repo>`와 그룹 라벨(`ledger`·`docs`, 물려받지 않을 때)을 만든다(`마스터:` 준비 단계). ② 합성 계획 판(첫 판·날짜 변경 판·`dropped` 판)은 **시험 저장소 기본 branch에 한해** 마스터가 직접 push한다. 과제 저장소는 지금 규칙(문서 MR, 사람 merge) 그대로 | "마스터가 만듦 (Recommended)", "시험 저장소만 직접 push (Recommended)" |
| 실제 GitLab 시험 그룹 | 사용자가 시험용 하위 그룹을 만든다(경로는 만든 뒤 사용자가 알려 줌). 경로는 과제 설정 `[plan] test_group`에 두고 측정은 그 그룹을 `[git] group`으로 둔 시험 설정으로 돌린다(3.5). AC8·[F-PL-18](F-PL-18.md) AC4는 그 그룹에서만 잰다. 과제 그룹에는 쓰지 않는다(AC8 앞뒤 대조). 키가 없거나 그룹이 없으면 그 AC 실행 전 멈춤(예외 `설계 미정`이 아니라 준비 미비로 사용자에게 올림) | "시험용 하위 그룹 (Recommended)" |

## 8. 작성자가 정한 것

짝 = 제목(계획 파일에 GitLab id를 적지 않음), 당김 = 원장 issue의 마일스톤, 범위 = 납품 마일스톤 유효 날짜 ≤ 다음 마일스톤, 만들기·원장 표시는 계획 컨펌으로 충분하고 날짜·닫기만 `--approved`, 실패 시 즉시 멈춤, 마일스톤 설명 두 줄, 닫히고 당긴 것은 `끝남`(계획 날짜가 달라도 쓰지 않음), 원장 행 같음 비교에서 판 번호를 뺌, 당긴 것은 원장 마지막 `워크 패키지 기간` 행(없으면 GitLab 날짜)을 기준 기간으로 비교(되돌림도 새 행, 리뷰 r2 H5·T N3), `gitlab plan` exit는 충돌이 있어도 0(쓰기 판정은 apply), 쓰기 토큰을 도구가 꺼냄(`agent_token_item`이 없으면 Git 절차대로 사람 로그인, 있는데 못 꺼내면 멈춤 — 마스터 결정 r1), 시험 clone 폴더 이름 `docs`, 시험 쓰기는 래퍼 둘(`gw`·`gpush`)로만 하고 대조와 요청을 같은 함수·같은 값으로 묶음(리뷰 r3 K1, 마스터 결정: 따로 넘긴 대조 값과 요청이 갈라지던 문제를 구조로 막음).
