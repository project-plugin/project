# F-PL-24 새 과제 초기 셋팅 (`/project:init`)

- 상태: `draft`
- 작성: 2026-12-01, 1단계 설계 작성자(backend 관점, Opus 5.5, 워크 패키지 `plugin-init`) / 리뷰: 반론자·QA·테크 리드 r1 반영
- 깊이: 깊음
- 개념: K5(주체와 저장소: Git, 보호 데이터), K7(변경 관리: 3문)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청
- 읽는 계약: 과제 설정 `project.toml`(키 이름만, [견본](../../../templates/project.toml)), GitLab GET(`user`, `groups/<그룹>`, `groups/<그룹>/labels`, `projects/<경로>`), GitLab POST `groups/<그룹>/labels`(승인 뒤, 승인한 값과 같을 때만)
- 변경 예상 지점: CP-28(견본 목록·채울 자리의 원천), CP-29(안내만 하는 단계와 라벨 쓰기 계정), CP-17(그대로: 토큰 값을 쓰거나 출력하지 않음). **CP-22와 다른 점:** CP-22는 봇 항목이 있으면 봇 토큰으로 쓰고 `GitLab 주체:` 줄을 내지만, 이 기능은 봇 항목이 있어도 그 PC의 glab 로그인으로 쓰고 `GitLab 쓰기 계정:` 줄을 낸다(7절 D3 사용자 결정)
- ADR: 없음 (9절 판단, 테크 리드 r1 동의)
- 근거: [요청서](../../briefs/2026-12-01-plugin-init.md) R1~R5, [L2 리포트](../../meetings/2026-12-01-plugin-init/report.md) 지적 묶음 A~I·사용자 결정 표·착수안
- 함께 바뀌는 것: [F-PL-25](README.md#2-기능-목록)(`install.py` 실패 확인·기존 `core.hooksPath` 보존·복원, 매니페스트 0.10.0). 얕음이라 명세 파일이 없고 README 행이 원본이다. 착수안의 "새 기능 명세 2개"와 다른 점이다(사용자가 1단계에서 깊이를 얕음으로 정함)

## 1. 목적

새 과제를 붙이는 사람이 `/project:init` 한 번으로 과제 설정·개인 설정·docs 기본 문서·저장소 지시 파일·hook 연결·유형 라벨까지 깔고, 남은 사람 몫을 표로 받는다. 지금은 README "새 과제에 붙이기" 8단계를 손으로 따르고, docs 문서(지시 파일·작업 지도·git 값 문서)는 견본이 없어 hyunwoo 문서를 베낀다. 베끼면 규칙 사본(I1)과 개인 값(I8)이 공용 문서에 들어간다. 있는 파일을 덮거나 차이를 그대로 출력하면 보호 값이 새어도 아무도 모를 수 있어 깊음이다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | `--workspace <경로>` | 폴더 | 스킬 질문(후보: 스킬을 부른 폴더) |
| 입력 | `--answers <파일>` | TOML(2.1 끝 "답 파일 꼴"). 저장소 밖 임시 폴더, 커밋 안 함 | 스킬이 질문으로 받아 씀 |
| 입력 | Plugin clone | 도구가 든 트리(`tools/init/init.py`의 두 단계 위). `--plugin` 인자는 없앴다(#69) | 스킬이 Plugin clone의 도구를 부름 |
| 입력 | `--report <파일>` | 끝 보고 파일 경로. 부를 때마다 새 경로. 아직 없는 파일이고, 실제 경로가 이번 실행이 만들거나 읽는 경로(workspace 안, `~/.config/project/` 아래 개인 설정, 답 파일)와 겹치지 않아야 함 | 스킬(실행 폴더) |
| 입력 | `--create-labels --approve-group <host>/<group> --approve-account <username> --approve-labels <이름,…>` (선택) | 승인한 대상(호스트+그룹)·계정·라벨 목록 | 스킬이 사람 승인 뒤 넘김(3.7) |
| 입력 | 과제 설정 | `<workspace>/<답 docs>/project.toml` 한 경로만 본다 | 문서 저장소 |
| 입력 | 견본 | `templates/project.toml`·`user.toml`·`models.toml`(있음), `templates/docs/`(docs 기본 문서, 새로), `templates/repo/`(구현 저장소 지시 파일, 새로). **도구와 같은 트리**에서 읽는다 | Plugin clone |
| 입력 | GitLab 읽기 | 2.1 `GitLab 조회` 행 | glab GET |
| 출력 | 만든 파일 | 2.2 | 작업 트리(커밋 안 함), 개인 설정 폴더 |
| 출력 | hook 연결 | `install.py` 호출과 저장소마다 다시 읽은 git 설정 | 저장소 로컬 git 설정 |
| 출력 | 유형 라벨 | `feature`·`bugfix`·`hotfix`·`docs`·`chore` 중 없는 것(승인 뒤) | GitLab 그룹 라벨 |
| 출력 | 끝 보고 | 3.8 줄 형식, stdout와 `--report` 파일(같은 내용) | 도구 |
| 출력 | 규칙 | 헌법 시작 순서 예외 한 줄, README "새 과제에 붙이기"·스킬 표 정리, `skills/init/SKILL.md`, `STRUCTURE.md` 두 곳(3.10) | 구현 |

### 2.1 채울 값과 원천

원천은 넷이다: **설정 키**(이미 있는 `project.toml`), **GitLab 조회**(glab GET), **질문**(스킬이 사람에게 묻고 답 파일에 씀), **위치**(폴더를 보고 계산). 키가 없는 값은 질문으로 받고, 새 키는 만들지 않는다(7절 D1). 질문은 만들 파일이 그 값을 필요로 할 때만 한다. `project.toml`이 있으면 `[project]`~`[git]` 질문은 하지 않는다.

| 값 | 쓰는 곳 | 원천 | 후보·기본 | 없을 때 |
| --- | --- | --- | --- | --- |
| 과제 id·이름 | `project.toml [project] name·title` | 질문 | 없음 | 답 없으면 exit 2 `답 없음: <키>` |
| 문서 저장소 폴더 | `project.toml` 위치, `[docs]` 경로 앞머리 | 질문(답 `docs`, 늘 필요) | workspace에 `docs`가 있으면 `docs` | 답 없음·폴더 없음·Plugin 폴더와 같음 → exit 2 |
| 저장소 목록 | `[workspace] repos` | 질문 | 위치: workspace 자식 중 `.git`이 있는 폴더 | 답 없으면 문서 저장소 하나 |
| Plugin 폴더 | 작업 방식 사본의 원본(2.2), `install.py`, 견본, hook 경로 | 위치: 도구가 든 Plugin clone(workspace 안이든 밖이든) | — | `harness/install.py`·`STRUCTURE.md`가 없거나 도구 모듈이 없음 → exit 2 `Plugin 폴더 아님: …`. git clone이 아님(툴 캐시 사본) → exit 2 `Plugin이 git clone 아님: …` |
| GitLab 호스트·그룹 | `[git] host·group` | 질문 | 위치: 문서 저장소 `git remote get-url origin`(5.1) | 원격 없으면 후보 없이 질문 |
| 그룹이 있는지 | 확인만 | GitLab 조회 `groups/<그룹>` | — | 3.7 |
| 원장 저장소 | `[git] ledger_repo` | 질문 | 위치: 문서 저장소 원격 URL의 마지막 조각(폴더 이름과 다를 수 있음, 5.1) | 답 없으면 exit 2 |
| 작업 지도 경로 | `project.toml [docs] sitemap`(새로 만들 때 `<docs>/SITEMAP.md`. 있는 설정에 키가 없으면 `<docs>/SITEMAP.md`로 봄) | 설정 키 | 견본 | 3.3 |
| 보호 branch·커밋 형식·merge·`[data]`·`[design]` | `project.toml` | 견본 기본값을 보여 주고 질문으로 확인 | 견본 | 견본 그대로 |
| `[verify]`·`[plugin]`·`[domain]` | `project.toml` | 견본 그대로(주석) | — | 사람 몫 행 |
| `[plan]` | `project.toml` | 견본 그대로(`<…>`) | — | 사람 몫 행 `plan 스킬 전에 채움` |
| 커밋 신원 `[git] identity` | `project.toml` | 쓰지 않음(견본처럼 주석) — 개인 값 | — | 사람 몫 행 |
| 담당자 | `~/.config/project/user.toml assignee`만 | 질문 | GitLab 조회 `user`의 `username` | 주석 그대로, 사람 몫 행 |
| 봇 토큰 항목 이름 | `user.toml agent_token_item` | 쓰지 않음 | — | 사람 몫 행(README 봇 토큰 단계 링크) |
| 모델 | `~/.config/project/models.toml` | 견본 그대로 복사 | — | 사람 몫 행 |
| 기본 branch | 끝 보고의 저장소별 branch 안내만(문서에 쓰지 않음, [Git 절차](../../../rules/git-workflow.md#2-기준-branch) "문서에 적힌 branch를 기준으로 삼지 않는다") | GitLab 조회 `projects/<그룹>/<저장소>`의 `default_branch` | — | `미확인` |

**답 파일 꼴:** TOML. 최상위 `docs`(문서 저장소 폴더 이름)와 `assignee`(담당자, 개인 설정에만 씀), 그 밖의 답은 위 표 "쓰는 곳" 칸의 `project.toml` 표·키 이름 그대로(`[project] name·title`, `[workspace] repos`, `[git] host·group·ledger_repo`, 확인한 견본 기본값을 바꿀 때만 `[git] protected_branches` 등). 예:

```toml
docs = "docs"
assignee = "<GitLab username>"
[project]
name = "<과제 id>"
title = "<과제 이름>"
[workspace]
repos = ["docs", "repo-a"]
[git]
host = "<호스트>"
group = "<그룹 경로>"
ledger_repo = "<문서 저장소 이름>"
```

`project.toml`이 이미 있으면 `[project]`·`[workspace]`·`[git]` 답은 읽지 않는다(설정이 원본).

**개인 값은 공용 문서에 넣지 않는다.** 계정·이메일·담당자는 개인 설정 폴더에만 쓰고, docs·구현 저장소의 어떤 파일에도 쓰지 않는다(I8, I6).

### 2.2 만드는 파일

`<P>` = Plugin 폴더 이름, `<D>` = 문서 저장소 폴더 이름, `<W>` = 작업 방식 사본 폴더 `work-method`(#69), `<S>` = `[docs] sitemap`을 문서 저장소 기준 상대 경로로 바꾼 것(새 설정이거나 있는 설정에 키가 없으면 `SITEMAP.md`).

| 파일 | 견본 | 내용 |
| --- | --- | --- |
| `<D>/project.toml` | `templates/project.toml` | 없을 때만. 2.1 값, 견본 주석 줄은 그대로 |
| `<D>/CLAUDE.md` | `templates/docs/CLAUDE.md` | `@` 줄 다섯, 이 순서: `@<W>/AGENTS.md`, `@<W>/git-workflow.md`, `@AGENTS.md`, `@<S>`, `@operations/git-workflow.md`. 단 `<S>`가 문서 저장소 밖이고 그 파일이 없으면 `@<S>` 줄을 넣지 않고(네 줄) 사람 몫 `작업 지도 없음: [docs] sitemap`. 규칙 문장 없음 |
| `<D>/AGENTS.md` | `templates/docs/AGENTS.md` | 첫머리에 `<W>/AGENTS.md`(작업 헌법 사본)를 먼저 읽으라는 줄(Codex·Antigravity), `project.toml` 링크, 제약사항은 키 이름 `[docs] constraints`만(경로 링크 없음 — 새 과제에는 그 경로가 없고 키 값이 바뀌어도 어긋나지 않게), 작업 지도는 `CLAUDE.md`의 `@<S>`와 같은 조건으로 `<S>` 링크, `<사람이 채움>` 절 |
| `<D>/<S>` | `templates/docs/SITEMAP.md` | 표 머리와 `<사람이 채움>` 행. `<S>`가 문서 저장소 밖이면 만들지 않고 사람 몫 |
| `<D>/operations/git-workflow.md` | `templates/docs/operations/git-workflow.md` | git 값 문서(경로는 고정, 키 없음 — D1). R2 네 작업마다 사본 `../<W>/git-workflow.md`의 규칙 절 링크(3.9, Git 신원 원칙은 Plugin GitLab URL) + 과제 값이 든 `project.toml` 키 **이름**. 값은 쓰지 않는다(I1). `branch 전략` 절은 `<사람이 채움>` |
| `<저장소>/CLAUDE.md` | `templates/repo/CLAUDE.md` | `repos` 중 문서 저장소·Plugin 폴더를 뺀 git 저장소마다. `@` 줄 다섯, 이 순서: `@../<D>/<W>/AGENTS.md`, `@../<D>/<W>/git-workflow.md`, `@AGENTS.md`, `@../<D>/AGENTS.md`, `@../<D>/operations/git-workflow.md` |
| `<저장소>/AGENTS.md` | `templates/repo/AGENTS.md` | 첫머리에 `../<D>/<W>/AGENTS.md`·`../<D>/AGENTS.md`를 먼저 읽으라는 줄, `<이 저장소가 하는 일: 사람이 채움>` 절 |
| `<D>/<W>/AGENTS.md`, `<D>/<W>/git-workflow.md` | `<P>/AGENTS.md`, `<P>/rules/git-workflow.md`(견본이 아니라 Plugin 원본) | 작업 방식 사본(#69). 첫 줄 `<!-- 원본: <P>/<원본 경로> (<plugin.json version> @ <Plugin HEAD 12자>). 고치지 않는다. 갱신은 /project:init -->`, 그 아래는 원본 본문. 본문의 상대 링크는 사본에 든 파일이면 사본 안 경로(`rules/git-workflow.md` → `git-workflow.md`), 그 밖은 Plugin GitLab URL(`https://gitlab.am.micube.dev/project-plugin/project/-/blob/dev/<경로>`, 폴더는 `tree`)로 바꾼다. 앵커만 있는 링크·코드 블록은 그대로 |
| `~/.config/project/user.toml`, `models.toml` | `templates/user.toml`·`models.toml` | 없을 때만. 담당자(답이 있을 때). 개인 폴더, 저장소 밖 |

- **지시 파일은 Plugin 경로를 가리키지 않는다(#69).** Plugin은 workspace 밖에 있을 수 있으므로 저장소 `CLAUDE.md`·`AGENTS.md`는 커밋된 사본 `<D>/<W>/`만 불러온다. 동료는 clone만 해도 헌법이 읽히고 툴(Claude Code·Codex 등)에 상관없이 같은 파일을 읽는다. SessionStart hook·`CLAUDE.local.md`는 쓰지 않는다(사용자 결정 2026-12-07).
- **사본 비교와 갱신:** 사본은 첫 줄(원본 판)을 빼고 지금 Plugin 원본으로 만든 본문과 비교한다. 판 줄만 다르면 `건너뜀`, 본문이 다르면 `다름 <D>/<W>/<파일> (견본 절: …)`(3.3과 같은 꼴)이다. 스킬은 이 줄을 보이고 사용자가 고르면 `--update-copy`로 다시 부른다. 그러면 다른 사본만 지금 판으로 덮고 `갱신 <D>/<W>/<파일>` 줄을 낸다(사본이 아닌 파일은 여전히 덮지 않음). 갱신한 사본은 원격에 이미 있으므로 셋팅 MR 대상이 아니고 보통 issue·MR로 올린다.
- **Plugin 폴더에는 과제 파일을 하나도 만들지 않는다.** `repos`에 들어 있으면 hook만 건다(`install.py`).
- 견본의 `<사람이 채움>`만 있는 절은 사람이 채운 뒤에도 차이로 세지 않는다(3.3).
- `[docs]`가 가리키는데 없는 경로(`constraints/`, `design/` 등)는 만들지 않고 사람 몫 행에 적는다. 제약사항·설계는 과제 내용이라 견본이 없다.

## 3. 동작

### 3.1 시작 전제

- `project.toml`이 없어도 시작한다. 질문으로 답 파일을 만들고 `project.toml`부터 만든다(사용자 결정 A "project.toml부터 장치가").
- 헌법 시작 순서 1번 항목 **줄 끝에 이어 붙인다**(새 줄·하위 목록 아님). 문구: **"단, 사용자가 초기 셋팅 스킬(`/project:init`)을 부르면 그 스킬의 셋팅 단계는 과제 설정·`[docs]` 문서가 없어도 진행한다."**(80자, 3.11). 문서 폴더 이름이 `docs`가 아니어서 hook 단계 전까지 시작 순서 1의 두 경로가 비어 있어도, 시작 순서 3의 제약사항이 아직 없어도 스킬은 끝까지 간다. 다른 스킬·단계는 그대로다.
- 사람이 먼저 할 것: Plugin을 이 PC 아무 곳(workspace 밖이어도 됨)에 clone하고 툴에 Plugin으로 설치하는 것(README 1·툴 표). 그 뒤부터 장치 몫이다.
- **스킬은 Plugin clone의 도구를 부른다:** `python3 <P>/tools/init/init.py …`(`<P>` = Plugin clone 경로). 도구는 자기가 든 트리를 Plugin으로 쓴다(#69, 예전 workspace 자식 찾기·`--plugin`은 없앰). 견본·사본 원본·`install.py`가 그 트리에서 나오므로 늘 같은 판이다. 그 트리가 git clone이 아니면(툴 캐시 사본) hook이 Plugin 갱신 때 사라질 곳을 가리키므로 아무것도 만들지 않고 exit 2 `Plugin이 git clone 아님`. hook 경로(`core.hooksPath`)는 저장소 로컬 git 설정이라 이 PC의 Plugin 실제 절대 경로를 쓰고, 커밋되는 파일에는 Plugin 경로가 들어가지 않는다.
- 시작 못 함(exit 2, 만듦 0, `install.py` 호출 0, GitLab 호출 0): 답 `docs` 없음 / 문서 저장소 폴더 없음 / 문서 폴더 = Plugin 폴더 / 문서 폴더가 `[workspace] repos`(있는 설정이면 그 값, 없으면 답)에 없음 → `문서 저장소가 repos에 없음`(hook·`project.config`가 문서 저장소에 걸리지 않아 셋팅 뒤 설정을 못 찾음) / 문서 폴더가 git 저장소가 아님 → `문서 저장소가 git 아님`(같은 이유, r4 반론자#53) / `--report` 파일이 이미 있음 → `보고 파일 있음`(그 파일 바이트 그대로) / `--report`의 실제 경로가 workspace 안이거나 `~/.config/project/` 아래(있든 없든 `user.toml`·`models.toml` 포함)이거나 답 파일과 같음 → `보고 경로 겹침` / `project.toml`을 읽을 수 없음 / 필수 키(`[project] name`, `[workspace] repos`, `[git] host·group·ledger_repo`)가 없음 → `필수 키 없음: <표>.<키>` / 필수 키 값이 견본 `<…>` 그대로 → `견본 값 그대로: <표>.<키>`(키 이름만) / `--create-labels`에 승인 인자 셋(`--approve-group`·`--approve-account`·`--approve-labels`) 중 하나라도 없음.

### 3.2 순서

```mermaid
flowchart TD
  S[/project:init/] --> Q0[질문: workspace·docs·Plugin 후보]
  Q0 --> C{project.toml 있음?}
  C -->|없음| Q[질문 → 답 파일] --> T
  C -->|있음| T[도구 1회차: 답 파일·--report]
  T --> V{시작 못 함? 3.1}
  V -->|예| X[exit 2, 만듦 0]
  V -->|아니오| R[project.toml 없으면 만듦 → 저장소마다 파일 만들기·건너뜀·다름]
  R --> U[개인 설정]
  U --> H[install.py 1회 → 저장소마다 git 설정 다시 읽기]
  H --> G{glab 인증·그룹 GET}
  G -->|인증 없음·404| N[GitLab 행 미확인·사람 몫, 라벨 안 함]
  G -->|403·통신 실패| F[실패 행, exit 1, 라벨 안 함]
  G -->|200| L[승인 원문 세 줄: 계정·그룹·없는 라벨]
  L --> A{사람 승인?}
  A -->|아니오| M[사람 몫: 라벨]
  A -->|예| W[도구 2회차: --create-labels + 승인한 그룹·계정·목록]
  W --> O{다시 계산한 없는 라벨 0개?}
  O -->|예| O0[쓰기 0, exit 0]
  O -->|아니오| K{그룹·계정·목록 = 승인?}
  K -->|다름| Y[쓰기 0, exit 1]
  K -->|같음| Z[없는 것만 POST]
```

- 스킬은 질문·승인을 맡고, 도구(`<P>/tools/init/`)가 파일 생성·비교·`install.py` 호출·GitLab 읽기·끝 보고를 맡는다. 도구는 묻지 않는다(답 파일·인자만 읽음). 같은 입력(`--report` 경로만 새 것)이면 같은 파일 바이트와 같은 끝 보고를 낸다. **보고 파일 경로는 도구를 부를 때마다 새 경로**다(있는 파일이면 exit 2).
- 도구는 **`--create-labels` 없이 부르면 GitLab 쓰기 호출을 하지 않는다.** 쓰기 호출 = glab에 `-X`/`--method`로 GET 밖 메서드를 주거나, `-f`·`-F`·`--field`·`--raw-field`·`--input`을 준 호출(glab은 필드가 있으면 POST가 기본). 도구의 읽기 호출은 이 인자를 하나도 쓰지 않는다. **도구가 하는 쓰기는 `POST groups/<그룹>/labels` 하나뿐이다**(`--create-labels`일 때, 3.7 판정을 통과한 라벨마다 한 번). 그 밖의 경로·메서드로 쓰지 않는다. 승인 뒤 2회차의 파일 단계는 두 번째 실행이라 모두 건너뜀이 된다(3.3).
- `skills/init/SKILL.md`는 질문(workspace·`docs`·Plugin 후보·2.1 `질문` 행)과 아래 다섯 단계 문장을 **이 글자 그대로**(괄호 안 표지 포함) 담는다. 규칙 본문은 옮기지 않고 이 명세의 동작과 규칙 링크만 둔다.
  1. 답 파일을 쓰고 그 경로를 `--answers`로 넘긴다. (표지 `S1`)
  2. Plugin clone 폴더의 도구를 부른다(`--plugin` 인자는 없다). (표지 `S2`)
  3. 1회차 출력의 승인 원문 세 줄(`GitLab 쓰기 계정:`·`GitLab 쓰기 대상:`·`만들 라벨:`)을 사용자에게 그대로 보이고 승인을 묻는다. (표지 `S3`)
  4. 거절이면 2회차를 부르지 않고 끝낸다. (표지 `S4`)
  5. 승인이면 `--create-labels`와 세 승인 인자를 승인 원문 줄의 값 그대로, `--report <새 경로>`와 함께 넘겨 2회차를 부른다. (표지 `S5`)
- **정적 측정의 한계:** AC15는 이 다섯 문장이 SKILL.md에 있는지만 잰다. 실제 대화에서 스킬이 이 순서를 따르는지(답·선택·승인 결과가 실제 호출 인자로 가는지)는 4단계 리뷰어가 SKILL.md를 읽고 판단하고, 도구 쪽 계약은 AC5 ⑦·AC8·AC17이 잰다. r3 반론자#42 — 사용자 2026-12-01 "예외로 3회째 수정 (Recommended)"에서 반박으로 결정. 4단계 리뷰어 확인 항목: 선택한 Plugin·답 파일·승인 결과가 실제 호출 인자로 가는지, 거절 뒤 2회차 호출이 0인지.
- 도구 테스트는 `<P>/harness/tests/test_f_pl_24.py`에 둔다. 과제 설정 `[verify] project` 명령이 이미 돌리는 harness 시험이라 설정은 고치지 않는다(4단계 리뷰 r1 #7, 저장소 issue대로).

### 3.3 있는 파일

- 있는 파일은 덮지 않는다. 견본으로 만들었을 바이트와 비교해 같으면 `건너뜀`, 다르면 `다름`이다.
- `다름` 줄에는 **파일 경로와 견본 쪽 절 이름만** 낸다: 견본의 절(Markdown heading) 중 본문이 다른 것·있는 파일에 없는 것. 있는 파일에만 있는 절은 이름 없이 `견본에 없는 절 <n>개`로 센다. 채운 `<사람이 채움>` 절 안의 하위 heading은 그 절 본문으로 본다(2.2). 있는 파일의 글자(값·줄·절 제목)는 stdout·stderr·`--report` 파일 어디에도 내지 않는다(I8).
- 견본 절 본문이 `<사람이 채움>`뿐이면 그 절은 비교하지 않는다.
- `project.toml`·`user.toml`·`models.toml`이 있으면 비교하지 않고 `건너뜀`이다(설정 원본·개인 파일).
- 작업 지도는 `[docs] sitemap` 키의 자리만 본다(키가 없으면 `<docs>/SITEMAP.md`, 새 설정과 같음). 키 자리 밖에 `SITEMAP.md`를 하나 더 만들지 않는다. 그 자리가 문서 저장소 밖이면 만들지 않고, 그 파일이 없으면 `@<S>` 줄·`<S>` 링크도 넣지 않는다(2.2).

### 3.4 커밋 안 함과 저장소별 보고

- 도구와 스킬은 커밋·push·issue 만들기를 하지 않는다. 만든 파일은 작업 트리의 새 파일로 남는다.
- 끝 보고에 파일을 만든 저장소마다 한 줄: `사람 몫 저장소 <저장소>: 만든 파일 <파일 이름, …> — <필요한 것>`. 필요한 것은 커밋이 있는 저장소면 `issue 1(유형 docs 또는 chore) → branch <유형>/<issue 번호>-<계정> (origin/<default_branch>에서)`, 커밋이 0인 저장소(HEAD 없음)면 `첫 커밋 예외 가능`([Git 절차 예외](../../../rules/git-workflow.md#예외)). `default_branch`를 못 읽으면 그 자리가 `미확인`.

### 3.5 hook 연결

- 파일 단계 뒤 `python3 <P>/harness/install.py <D>/project.toml`을 한 번 부른다.
- 부른 뒤 `repos`의 git 저장소마다 `git config --get core.hooksPath`와 `project.config`를 다시 읽는다. 읽은 값과 기대값(`<P>/harness/hooks`, `<D>/project.toml`)을 **양쪽 모두 실제 경로로 풀어** 비교한다(링크·`..` 차이로 실패하지 않음). 같으면 `연결 <저장소>`, 다르거나 키가 없으면 `실패 <저장소>`.
- **저장소별 판정은 다시 읽은 값으로만** 한다. `install.py` exit는 도구 exit에만 반영한다(0이 아니면 도구 exit 1과 `실패 install.py exit <n>` 한 줄, 저장소 줄은 그대로). `install.py` 출력은 옮기지 않는다.
- 기존 `core.hooksPath` 보존·복원과 설정 명령 실패 확인은 [F-PL-25](README.md#2-기능-목록)가 맡는다.

### 3.6 안내만 하는 것

- CI: 구현 저장소(문서·Plugin 폴더 뺌)의 `.gitlab-ci.yml`에 `ci/mr-body.yml`이 없거나 파일이 없으면 사람 몫 행 `CI: ci/mr-body.yml 머리말대로` + 링크. `.gitlab-ci.yml`은 쓰지 않는다.
- 툴 연결(Codex·Antigravity), 화면 도구 설치, 봇 토큰: 사람 몫 행 + README 해당 단계 링크.

### 3.7 그룹 유형 라벨

- 인증: `glab auth status --hostname <host>` exit ≠ 0이면 GitLab 조회 행 `미확인 (glab 인증 없음)`, 라벨 단계 안 함, 사람 몫 `glab 인증 뒤 다시 부름`.
- 그룹: `groups/<그룹>` GET이 **404일 때만** `미확인 (그룹 없음)`(라벨 단계 안 함, 사람 몫). 403·통신 실패 등 그 밖의 실패는 `실패 그룹 조회`(exit 1, 라벨 단계 안 함). 응답 본문은 출력하지 않는다.
- 있음 판정: `groups/<그룹>/labels?search=<이름>`을 다섯 이름마다 부르고 `name` 완전 일치로 본다. **상위 그룹 라벨도 "있음"이다**(GitLab 기본 `include_ancestor_groups=true`. 하위 그룹에서도 쓸 수 있으니 다시 만들 필요가 없다). 다섯 GET 중 하나라도 실패하면 없는 수를 내지 않고 `실패 라벨 조회`(exit 1, 쓰기 0).
- 쓰기 전에 **승인 원문 세 줄**을 낸다: `GitLab 쓰기 계정: <username>`(그 PC의 glab 로그인으로 읽은 `glab api user`), `GitLab 쓰기 대상: <[git] host>/<[git] group>`, `만들 라벨: <이름, …>`. 스킬은 세 줄을 사람에게 그대로 보이고 승인을 묻는다. 봇 토큰은 쓰지 않는다(7절 D3).
- **승인과 쓰기를 묶는다:** 2회차 `--create-labels --approve-group <host>/<group> --approve-account <username> --approve-labels <이름,…>`. `--approve-labels`는 쉼표로 나누고 이름 앞뒤 공백을 뗀 집합으로 비교한다(빈 이름은 버림). 도구는 대상(`[git] host` + `/` + `[git] group`)·계정·없는 라벨을 다시 읽고 **이 순서로** 판정한다:
  1. 다시 계산한 없는 라벨이 0개 → 승인 비교 없이 쓰기 0, exit 0(이미 다 있음. AC2·AC9 ⑤의 다시 돌림이 이 경로).
  2. 대상(호스트와 그룹을 함께)이 `--approve-group`과 다름 → `승인과 다름: 그룹`, 쓰기 0, exit 1.
  3. 계정이 `--approve-account`와 다름 → `승인과 다름: 계정`, 쓰기 0, exit 1.
  4. 없는 라벨 집합이 `--approve-labels` 집합과 다름 → `승인과 다름: 라벨`, 쓰기 0, exit 1.
  5. 모두 같음 → 없는 것만 [Git 절차 1절](../../../rules/git-workflow.md#1-issue-먼저) 호출 형식으로 `POST groups/<그룹>/labels`.
- 거부하면 2회차를 부르지 않고 사람 몫 라벨 행이 남는다. POST 하나가 실패(glab exit ≠ 0)하면 `실패 라벨 <이름>`, exit 1, 응답 본문은 출력하지 않는다. 색은 구현자가 정하고 "설계에 추가한 결정"에 적는다.

### 3.8 끝 보고

**줄 형식(stdout와 `--report` 파일이 같은 내용):** 파일·라벨 하나에 한 줄이고 줄은 칸 낱말로 시작한다.

```text
만듦 <workspace 기준 경로 또는 ~/.config/project/<파일>>
건너뜀 <경로>
다름 <경로> (견본 절: <절 이름>, …; 견본에 없는 절 <n>개)
갱신 <작업 방식 사본 경로>
만듦 라벨 <이름>
연결 <저장소>
실패 <저장소 | 그룹 조회 | 라벨 조회 | 라벨 <이름>>
사람 몫 <내용>
```

- `만듦`·`건너뜀`·`다름` 낱말은 이 줄들에만 쓴다. 머리·합계·사람 몫·연결·실패 줄에는 쓰지 않는다(그래서 낱말 + `.md`/`.toml` 경로가 든 줄 수 = 그 칸의 파일 수, `만듦 라벨` 줄 수 = 만든 라벨 수). 3.4 줄은 `만든 파일`이라 쓴다.
- `다름`의 절 이름·개수는 같은 줄에 둔다(파일 하나 = 한 줄).
- 사람 몫 내용: 폴더 없음(clone), git 저장소 아님, 견본 그대로 남긴 키, `[docs]`의 없는 경로, CI, 툴 연결, 봇 토큰, 라벨(거부·미확인), 저장소별 issue·branch(3.4).
- `--report` 파일은 부를 때마다 새 경로이고, 아직 없는 파일이며, 이번 실행이 만들거나 읽는 경로(workspace 안, `~/.config/project/` 아래, 답 파일)와 실제 경로가 겹치지 않아야 한다(workspace 파일 목록·`git status`에 섞이지 않고, 기존 파일·개인 설정을 덮지 않고, 개인 설정 자리를 차지하지 않게). 승인 원문 세 줄(3.7)도 stdout와 보고 파일에 함께 쓴다.

도구 exit: 0 = 끝남(사람 몫이 있어도), 1 = 실패 줄 있음 또는 `승인과 다름`, 2 = 시작 못 함(3.1).

### 3.9 규칙은 링크로

- 만든 문서에 Plugin 규칙 본문을 복사하지 않는다. 예외는 작업 방식 사본 `<D>/<W>/`(2.2, #69) 하나이고, 원본 판 줄과 `다름`·`--update-copy`로 어긋남을 드러낸다. docs `CLAUDE.md`가 사본(헌법·Git 절차)과 과제 git 값 문서를 불러오고, git 값 문서는 R2 네 작업마다 원본 절 링크를 둔다: issue → `rules/git-workflow.md#1-issue-먼저`, branch → `#2-기준-branch`·`#3-branch-이름`, 커밋 → `#4-커밋-메시지`, issue 종료 → `#5-mr`(`Closes #`)와 `#merge는-사람이`(merge 뒤 issue 종료 확인) **두 링크 모두**.
- 흐름 코드 블록(`issue 생성 → default branch 확인 → …`)은 견본에 두지 않는다(원본은 `rules/git-workflow.md` 한 곳).

### 3.10 Plugin 쪽 정리

`grep -rn "새-과제에-붙이기\|install\.py" project/ docs/operations/`(dev `ad148d5`, 2026-12-01 작성자 실행)와 `grep -rn "새 과제에 붙이기"` 결과, 그리고 구조 문서:

| 참조처 | 가리키는 것 | 할 일 |
| --- | --- | --- |
| `project/README.md` 38~67행 | 절차 본문 | 1(clone)·툴 표·plugin 설치 → `/project:init`으로 줄임. 견본 복사·라벨·`install.py`·CI 단계 문장은 지우고 스킬 링크. 툴 표와 봇 토큰 단계 본문은 남김 |
| `project/README.md` 스킬 표 | — | `plan`·`init` 행 더함 |
| `project/STRUCTURE.md` 10행 L2 줄 | 층 | `짧은 경로(0~9 밖)` 뒤에 `, 셋팅 스킬(0~9 밖)` 더함(14자) |
| `project/STRUCTURE.md` 확장 지점 `템플릿` 행 | 확장 지점 | `milestone·설계` 뒤에 `·과제 문서(`templates/docs`·`repo`)` 더함(31자). 새 행 대신 기존 행을 넓힘(분량, 3.11). `지킬 것` 칸은 `I1` 그대로 — I6은 넣지 않는다(+4자면 마스터 0 여유 2자, I6은 헌법 "이 폴더를 고칠 때"가 이미 모든 Plugin 파일에 건다) |
| `rules/git-workflow.md` 18행(유형 라벨은 과제를 붙일 때 한 번) | 앵커 | 문장 그대로, 앵커 유지 |
| `rules/git-workflow.md` 95행, `templates/user.toml` 9행 | README "8번"(봇 토큰) | 번호가 바뀌면 새 번호로 고침 |
| `council/isolation.md` 3행, `milestone/README.md` 31행 | 툴 표 | 앵커·툴 표 유지(고칠 것 없음) |
| `milestone/stages/3-5-build.md` 11행 | 설치 스크립트 | 그대로(`install.py`는 남음) |
| `rules/git-identity.md` 30행 | `install.py` 직접 호출 | 그대로 |
| `harness/tests/test_bugfix_38.py` `test_bugfix_install_help` | `install.py --help` | 그대로 통과해야 함 |
| `docs/operations/git-identity.md` 31행 | `install.py` 직접 호출 | 기존 과제 문서라 이번에 고치지 않음(착수안 "안 하는 것") |

**`STRUCTURE.md`에 들어갈 글자는 위 두 행이 원본이다.** 영역 [structure.md](structure.md) 4·5절은 풀어 쓴 설명이라 그 글자를 옮기지 않는다.

`harness/stage_read.toml [files]`에는 새 스킬을 등록하지 않는다(`plan`·`integration-test` 선례, `[files]` 필수 대상은 `rules/`·`council/roles/`뿐).

### 3.11 분량 (늘 읽힘·STRUCTURE)

`python3 project/harness/checks/stage_read.py --root project`(dev `ad148d5`, 2026-12-01 작성자 실행) 결과와 더할 글자:

| 컨텍스트 | 지금 / 상한 | 더함 | 뒤 (추정) |
| --- | --- | --- | --- |
| 늘 읽힘(`AGENTS.md` + `SKILL.md` description) | 3,898 / 4,195 (AGENTS 2,585 + description 10개 1,313) | 헌법 예외 80 + `init` description 약 80 | 약 4,060 |
| 마스터 0 (`STRUCTURE.md` 포함) | 29,949 / 30,000 | STRUCTURE 14 + 31 = 45 | 29,994 |
| 마스터 1 작성·1 끝·9 (`STRUCTURE.md` 포함) | 19,377·18,472·24,340 / 30,000 | 45 | 여유 큼 |
| `STRUCTURE.md` | 2,172 / 2,500 | 45 | 2,217 |

마스터 0의 여유가 6자뿐이다. 구현은 위 글자 수를 넘기지 않는다(넘기면 같은 변경에서 다른 줄을 줄이거나 `예외 필요` → 사용자 승인). `init` description은 약 80자 안으로 쓴다(예: `새 과제 초기 셋팅(설정·docs 기본 문서·지시 파일·hook·유형 라벨). "/project:init" 요청에 쓴다.`).

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| `project.toml` 없음 | 질문 → 생성(3.1) |
| 시작 못 함(3.1 목록) | exit 2, 만듦 0, `install.py` 호출 0, GitLab 호출 0 |
| 툴 캐시 사본의 도구를 부름 | exit 2 `Plugin이 git clone 아님`, 스킬이 Plugin clone 경로를 물어 그 도구로 다시 부름 |
| 도구가 Plugin 폴더 밖 사본에서 불림 | exit 2 `도구와 Plugin 폴더가 다름` |
| `[workspace] repos`의 폴더 없음 | 그 저장소만 사람 몫 `폴더 없음 (clone 필요)`, 나머지 계속. exit 0 |
| 폴더는 있는데 git 저장소 아님 | 파일은 만들지 않고 사람 몫(`install.py`도 건너뜀) |
| Plugin 폴더가 `repos`에 있음 | 과제 파일 만들지 않음, CI 행 없음, hook만(`연결 <P>`) |
| glab 인증 없음 | 3.7. 파일·hook은 계속. exit 0 |
| 그룹 GET 404 / 그 밖의 실패 | `미확인 (그룹 없음)`, exit 0 / `실패 그룹 조회`, exit 1. 둘 다 라벨 단계 안 함 |
| 라벨 GET 하나 실패 | `실패 라벨 조회`, 없는 수 안 냄, 쓰기 0, exit 1 |
| 라벨 승인 거부 | 2회차 없음, 쓰기 0, 사람 몫 행 |
| 2회차에 다시 계산한 없는 라벨 0개 | 승인 비교 없이 쓰기 0, exit 0 |
| 승인과 다시 계산한 값이 다름 | `승인과 다름: 그룹`·`계정`·`라벨`(3.7 순서), 쓰기 0, exit 1 |
| `--report` 파일이 이미 있음 | exit 2 `보고 파일 있음`, 그 파일 그대로 |
| `--report`가 workspace 안·개인 설정 자리·답 파일과 겹침 | exit 2 `보고 경로 겹침` |
| 문서 폴더가 `repos`에 없음 | exit 2 `문서 저장소가 repos에 없음` |
| 있는 설정에 `[docs] sitemap` 키 없음 | `<docs>/SITEMAP.md`로 봄 |
| `[docs] sitemap`이 문서 저장소 밖이고 파일 없음 | 작업 지도 만들지 않음, docs `CLAUDE.md` `@` 줄 넷, 사람 몫 |
| 라벨 POST 실패 | `실패 라벨 <이름>`, exit 1, 응답 본문 없음 |
| `install.py` exit ≠ 0 | 도구 exit 1. 저장소 줄은 다시 읽은 값대로이고, 그와 별도로 `실패 install.py exit <n>` 한 줄을 늘 낸다(저장소 줄이 모두 `연결`이어도 exit 1의 이유가 보고에 남음, r4 반론자#58) |
| 두 번째 실행 | 만듦 0, 모두 건너뜀(같음), 라벨은 없는 것이 없어 POST 0 |
| 있는 파일이 견본과 다름 | 덮지 않음, `다름` + 견본 절 이름만(3.3) |

## 5. 완료 조건 (원본)

`<head>` = `project` 구현 branch head, `<base>` = `ad148d5`. **가짜 workspace** = 실행 폴더 아래 임시 폴더: `docs`(git init, 커밋 0), `repo-a`(git init, 커밋 1, `.gitlab-ci.yml` 없음), `repo-b`(커밋 1, `ci/mr-body.yml`을 include한 `.gitlab-ci.yml`), `project`(→ `<head>` project worktree 링크, `repos`에는 넣지 않음). 가짜 HOME, 가짜 glab(호출 기록, 응답은 5.1 꼴). `--report`는 workspace 밖. 합성 그룹 이름만 쓰고 GitLab 쓰기는 AC9에서만 한다. 테스트 이름은 `test_f_pl_24_ac<n>_*`. **쓰기 호출 수** = 가짜 glab 호출 기록 중 3.2의 쓰기 호출 정의에 맞는 줄 수.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-24-AC1` | 새 workspace에 깔기 | 답 파일(필수 답 + 합성 계정 표식 `ZZACCT`) → exit 0, 만든 파일 = 2.2 표의 13개(`docs/project.toml`, `docs/CLAUDE.md`, `docs/AGENTS.md`, `docs/SITEMAP.md`, `docs/operations/git-workflow.md`, `docs/work-method/AGENTS.md`·`git-workflow.md`, `repo-a`·`repo-b`의 `CLAUDE.md`·`AGENTS.md`, 가짜 HOME의 `user.toml`·`models.toml`)와 정확히 같음(13개 경로 목록 대조. 양식 파일은 없음, ADR-021). `project` 링크 쪽 `git status --porcelain` 줄 수 실행 전후 같음 | 테스트 | `test_f_pl_24_ac1_*` |
| `F-PL-24-AC2` | 두 번째 실행 | AC1 뒤 같은 입력(`--report` 경로만 새 것)으로 다시 → stdout와 `--report` 파일 각각에서 `만듦` 줄 0, `건너뜀` 줄 = AC1 `만듦` 줄 수(13), `다름` 줄 0, 만든 파일 sha256 전부 같음. `--create-labels` + 승인 인자 셋(승인 라벨 다섯, 가짜 glab이 다섯 라벨 있음으로 답할 때) → 3.7 판정 1번으로 쓰기 호출 0, exit 0, `승인과 다름` 0 | 테스트, 구동 측정 | `test_f_pl_24_ac2_*`. 구동: 가짜 workspace에서 `python3 <ws>/project/tools/init/init.py --workspace <ws> --answers <답> --report <ws 밖 파일>` 두 번, stdout과 보고 파일의 3.8 줄 수 |
| `F-PL-24-AC3` | "다름" 보고에 값 원문 없음 | 실행 전 `docs/CLAUDE.md`·`docs/operations/git-workflow.md`에 합성 표식 `ZZMARK7Q`를 본문 한 줄과 절 제목 하나에 넣고 견본 절 하나를 지움 → 두 파일 `다름` 줄 각 1, 지운 견본 절 이름 1, `견본에 없는 절 1개` 1. stdout·stderr·`--report` 파일 **각각**에서 `ZZMARK7Q` 0. **대조:** 같은 파일을 `grep -c ZZMARK7Q` → 2, 두 파일 바이트 실행 전후 같음 | 테스트 | `test_f_pl_24_ac3_*` |
| `F-PL-24-AC4` | `project.toml` 생성과 개인 값 | AC1의 `docs/project.toml`을 `tomllib`로 읽어 답 값과 같음, `merge = "human"`, `[git] identity` 키 없음, `[plan]` 값 `<`로 시작, `[docs] sitemap` = `docs/SITEMAP.md`. `ZZACCT`가 가짜 HOME `user.toml`에 1, workspace 전체(`grep -r`)에 0. 사람 몫에 `[plan]`·`identity`·`models.toml` 행 각 1 | 테스트 | `test_f_pl_24_ac4_*` |
| `F-PL-24-AC5` | 시작 못 함 | 각각 exit 2, 만듦 0, 가짜 `install.py` 호출 0, 가짜 glab 호출 0, workspace 파일 수 전후 같음: ① `project.toml` `[git] host = "<git 호스트>"` → `견본 값 그대로: git.host` 1 ② `project.toml`에 `[git] host` 줄 없음 → `필수 키 없음: git.host` 1 ③ 답 파일에 `ledger_repo` 없음(설정 없음) → `답 없음:` 1 ④ 문서 저장소 폴더 없음 ⑤ 답 `docs = "project"`(Plugin 폴더) → `문서 저장소 = Plugin 폴더` 1 ⑥ `--report`가 workspace 안 ⑦ `--create-labels`에 승인 인자 셋 중 하나(각각 빼 봄)가 없음 ⑧ `--report`가 이미 있는 파일(가짜 HOME의 기존 `user.toml`) → `보고 파일 있음` 1, 그 파일 sha256 전후 같음. 빈 가짜 HOME에서 `--report`가 아직 없는 `~/.config/project/user.toml` → `보고 경로 겹침` 1, 그 경로에 파일 0. `--report`가 답 파일 경로(링크로 감싼 경로 포함) → `보고 경로 겹침` 1 ⑨ 답 `docs = "manual"`(폴더 있음), `repos = ["repo-a"]` → `문서 저장소가 repos에 없음` 1 ⑩ `docs = "manual"`, `repos = ["manual", "repo-a"]`, `manual`에 `.git` 없음 → `문서 저장소가 git 아님` 1 | 테스트 | `test_f_pl_24_ac5_*` |
| `F-PL-24-AC6` | `repos` 폴더 없음 | `repos`에 `missing-x` 더함 → exit 0, 사람 몫 `missing-x` + `폴더 없음` 1, `repo-a` 파일은 만들어짐 | 테스트 | `test_f_pl_24_ac6_*` |
| `F-PL-24-AC7` | glab 인증 없음·그룹 조회 | ① 가짜 glab `auth status` exit 1(5.1) → `미확인 (glab 인증 없음)` 1 이상, `labels` 호출 0, 쓰기 호출 0, 파일은 AC1과 같은 목록, 사람 몫 `glab 인증` 1, exit 0 ② 그룹 GET 404(5.1 꼴) → `미확인 (그룹 없음)` 1, `labels` 호출 0, exit 0 ③ 그룹 GET exit 1 + `403 Forbidden` → `실패 그룹 조회` 1, `labels` 호출 0, exit 1 ④ 라벨 GET 다섯 중 하나 exit 1 → `실패 라벨 조회` 1, `만들 라벨:` 0, 쓰기 호출 0, exit 1 | 테스트 | `test_f_pl_24_ac7_*` |
| `F-PL-24-AC8` | 라벨 승인과 쓰기 묶음 | 가짜 glab: `feature`만 있음, `user` = `zzbot`. ① 인자 없이 → `GitLab 쓰기 계정: zzbot` 1, `GitLab 쓰기 대상: zz.example/<합성 그룹>` 1, `만들 라벨: bugfix, hotfix, docs, chore` 1, 쓰기 호출 0, 사람 몫 라벨 행 1 ② `--create-labels --approve-group zz.example/<합성 그룹> --approve-account zzbot --approve-labels bugfix,hotfix,docs,chore` → 쓰기 호출이 모두 `POST groups/<합성 그룹>/labels`이고 정확히 4(그 넷), `만듦 라벨` 줄 4, exit 0 ③ 같은 승인인데 가짜 `user`가 `zzother` → `승인과 다름: 계정` 1, 쓰기 호출 0, exit 1 ④ 같은 승인인데 `hotfix`도 있음(없는 것 셋) 또는 `feature`도 없음(다섯) → 각 `승인과 다름: 라벨` 1, 쓰기 호출 0, exit 1 ⑤ 같은 승인인데 `project.toml` `[git] group`을 다른 합성 그룹으로 바꿈, 또는 `[git] host`만 `zz2.example`로 바꿈(계정·없는 라벨은 같게) → 각 `승인과 다름: 그룹` 1, 쓰기 호출 0, exit 1 ⑥ 같은 승인인데 다섯 라벨이 모두 있음 → 쓰기 호출 0, exit 0, `승인과 다름` 0(그룹을 바꿔 둔 경우에도 0개 판정이 먼저라 exit 0) ⑦ ②에서 POST 하나가 exit 1 → `실패 라벨 <이름>` 1, exit 1 ⑧ 공백 든 승인 값 `--approve-labels " bugfix, hotfix ,docs,chore "` → ②와 같음(POST 4, exit 0). `--approve-labels "bugfix,hotfix,docs"` → `승인과 다름: 라벨` 1 ⑨ 쓰기 호출 계수 대조: 합성 기록 `api -X POST …`, `api --method PUT …`, `api -f name=x groups/g/labels`, `api groups/g/labels?search=x` → 계수 3 | 테스트 | `test_f_pl_24_ac8_*` |
| `F-PL-24-AC9` | 라벨 실측 | 시험 그룹 `ai-group/shared/plugin-init-test`(7절 D2)를 `[git] group`으로 둔 가짜 workspace에서: ① 측정 전 다섯 이름 GET이 모두 성공하고 있는 수 `k` = 0(상위 그룹 `ai-group/shared`·`ai-group`에 유형 라벨 없음, 5.1). `k` ≠ 0이면 만들기 경로 `미확인` ② 1회차 → `GitLab 쓰기 계정:` 줄 = `glab api user` username, `GitLab 쓰기 대상:` 줄 = `<host>/ai-group/shared/plugin-init-test`, `만들 라벨:` 서로 다른 이름 다섯, 실제 쓰기 0 ③ 사람 승인 뒤 2회차(승인 인자 셋을 원문 줄 그대로) → `만듦 라벨` 줄 5(서로 다른 다섯 이름), exit 0 ④ **바로 뒤** 다섯 이름 GET이 이름마다 성공하고 이름마다 있음 ⑤ 같은 승인 인자로 한 번 더 → 3.7 판정 1번으로 쓰기 0, exit 0. 측정 뒤 마스터는 **이번 측정에서 만든 라벨**(① 측정 전 GET에서 없던 이름 중 이번에 생긴 것)만 지운다. 측정 전부터 있던 라벨은 지우지 않고, 조회 실패가 하나라도 있었으면 아무것도 지우지 않고 사용자 몫으로 올린다(D2 해석, 다음 측정이 k=0에서 시작) | 구동 측정 | 마스터: 승인과 2·3회차(쓰기), 측정 뒤 라벨 삭제. 실행자: 전후 GET `glab api --hostname <host> "groups/<시험 그룹>/labels?search=<이름>"` 다섯 번(①·④) |
| `F-PL-24-AC10` | hook 연결 | AC1 실행에서 `install.py` 호출 1(인자 `docs/project.toml`), `docs`·`repo-a`·`repo-b` 각 `git config --get core.hooksPath`를 실제 경로로 풀면 `<project>/harness/hooks`, `project.config`는 그 설정 경로, `연결 <저장소>` 줄 3(`project`가 링크라 글자는 달라도 연결). `repo-a/.git` 폴더를 `chmod 555`로 두면(5.1 실제 줄) → `실패 repo-a` 1, `연결 repo-a` 0, `연결 docs`·`연결 repo-b` 각 1, exit 1. 가짜 `install.py`가 exit 1이고 저장소 설정값은 이미 맞으면 → `연결` 줄 3, `실패 install.py exit 1` 1, exit 1 | 테스트 | `test_f_pl_24_ac10_*` |
| `F-PL-24-AC11` | 커밋 안 함·저장소별 안내 | 커밋 있는 저장소: `git rev-parse HEAD`와 `git rev-list --all --count` 전후 같음. `docs`(커밋 0): `git rev-parse --verify HEAD`가 전후 모두 exit ≠ 0. 모든 저장소 `git status --porcelain`이 만든 파일의 `??` 줄뿐. 끝 보고: `사람 몫 저장소 repo-a:` 줄에 `CLAUDE.md`·`AGENTS.md`·`issue 1`·`branch <유형>/<issue 번호>-<계정>`·`origin/dev` 각 1, `repo-b` 같음, `사람 몫 저장소 docs:` 줄에 만든 파일 다섯 이름과 `첫 커밋 예외` 1. 가짜 glab `projects/…` 404 → 그 줄 `미확인` | 테스트 | `test_f_pl_24_ac11_*` |
| `F-PL-24-AC12` | 규칙 원본 절까지 따라감 | AC1의 `docs/operations/git-workflow.md`에서 커밋·issue·branch·issue 종료 네 행마다 링크가 있고, 링크를 파일 위치 기준으로 풀면 사본 `docs/work-method/git-workflow.md`가 있고 앵커가 그 파일 heading의 GitLab 슬러그와 같음. 이동한 절에 issue `대상 저장소마다`, branch `<작업 유형>/<issue 번호>-<GitLab 계정명>`, 커밋 `issue 번호 접두어` 각 1 이상. issue 종료 행은 링크 둘: 하나의 절에 `Closes #`, 다른 하나의 절(`merge는 사람이`)에 `issue 종료` 각 1 이상(둘 중 하나만 있으면 불통과). `docs/CLAUDE.md`와 `repo-a/CLAUDE.md`의 `@` 줄이 각각 2.2의 다섯 줄과 글자·순서 같고 모두 실제 파일로 풀림. **작업 지도 밖 사례:** 미리 둔 `docs/project.toml`(필수 키 채움)의 `[docs] sitemap`을 문서 저장소 밖의 없는 파일로 두면 → `docs/CLAUDE.md` `@` 줄 넷(`@<S>` 없음, 나머지 넷은 글자·순서 같고 모두 풀림), `docs/AGENTS.md`에 그 경로 링크 0, 사람 몫 `작업 지도 없음` 1, 문서 저장소 밖에 새 파일 0. 두 경우 모두 `docs/AGENTS.md`의 링크는 모두 풀리고 `[docs] constraints` 글자 1, `constraints/` 경로 링크 0 | 테스트 | `test_f_pl_24_ac12_*` |
| `F-PL-24-AC13` | 규칙·값 복사 없음 | AC1이 만든 docs·저장소 파일(작업 방식 사본 `docs/work-method/` 제외 — AC18)과 `<head>` `rules/*.md`·`AGENTS.md`에서 공백 정리 뒤 30자 이상 같은 줄 0(링크·`@` 줄 제외). `issue 생성 → default branch 확인` 만든 파일 0·`templates/` 0·`rules/git-workflow.md` 1(대조). 답 파일의 host·group 값이 `project.toml` 밖 만든 파일에 0. 지금 과제 값(문서 저장소 `project.toml`의 `[project] name`, `[git] host`, `[git] group` 마지막 조각, `[git] identity` 계정 — 키가 있는 것만)마다 따로: `templates/` grep 0, 같은 값으로 지금 문서 저장소 `operations/git-workflow.md`·`AGENTS.md` grep 1 이상(값마다 대조, 없는 키는 `해당 없음`) | 테스트, QA 시나리오 | `test_f_pl_24_ac13_*`, `grep -rn -F` |
| `F-PL-24-AC14` | CI는 안내만 | 사람 몫 CI 행: `repo-a` 1, `repo-b` 0, `docs` 0, `project` 0. `repo-b/.gitlab-ci.yml` sha256 전후 같음, `repo-a`에 `.gitlab-ci.yml` 0 | 테스트 | `test_f_pl_24_ac14_*` |
| `F-PL-24-AC15` | Plugin 쪽 정리 | `<head>` `AGENTS.md` "시작 순서"의 `1. `로 시작하는 줄(예외를 그 줄 끝에 이어 붙임) 하나에 `project:init` 1, 시작 순서 절의 줄 수는 `<base>`와 같음(`<base>` `project:init` 0, 대조). README `## 새 과제에 붙이기` heading 1(앵커 유지), 그 절에 `/project:init` 1 이상·`project.toml)을 복사` 0(`<base>` 1 — 기준 판 41행 `[templates/project.toml](templates/project.toml)을 복사`, `git show ad148d5:README.md \| grep -c -F` 2026-12-01 확인). README 스킬 표 행의 스킬 이름 집합 = `skills/*/SKILL.md` 폴더 이름 집합(`plan`·`init` 포함). `STRUCTURE.md` L2 줄에 `셋팅 스킬` 1, `템플릿` 행에 `templates/docs` 1(`<base>` 둘 다 0). `rules/git-workflow.md` 95행과 `templates/user.toml` 9행이 가리키는 README 단계 번호의 항목에 `agent_token_item` 1. `skills/init/SKILL.md`에 3.2의 다섯 단계 문장 각각(표지 `S1`~`S5`가 든 줄마다 그 문장 글자 그대로) 1, `--report`·`--approve-group` 각 1 이상. 대화 흐름 자체는 재지 않음(3.2 정적 측정의 한계). `STRUCTURE.md` `템플릿` 행 `지킬 것` 칸 `I1`(`<base>`와 같음). `python3 harness/checks/stage_read.py --root .` exit 0, 늘 읽힘 ≤ 4,195, 마스터 0 ≤ 30,000(3.11). `[verify] project`(harness 시험 `harness/tests/test_f_pl_24.py` 포함) exit 0, `test_bugfix_install_help` 통과 줄 1 | QA 시나리오, 테스트 | `git -C project grep -c -F`, awk 절 자르기, `ls skills/*/SKILL.md`와 표 행 비교, `stage_read.py` 두 판 |
| `F-PL-24-AC16` | Plugin 폴더가 `repos`에 있음 | 가짜 workspace의 `project`를 링크 대신 `git archive <head>`로 푼 **사본 + git init(커밋 1)**으로 두고 `repos = ["docs", "repo-a", "project"]` → 그 사본 도구로 실행: `project`의 `git status --porcelain` 줄 0(새 파일 0), `core.hooksPath`를 풀면 `<사본>/harness/hooks`, `연결 project` 1, 사람 몫 CI 행 중 `project` 0, `사람 몫 저장소 project:` 줄 0 | 테스트 | `test_f_pl_24_ac16_*` |
| `F-PL-24-AC17` | Plugin은 도구 위치(#69) | 시험 workspace에는 Plugin 폴더가 없고 Plugin clone 링크는 workspace 밖에 둔다. ① `init.py`만 복사한 폴더의 도구 → exit 2 `Plugin 폴더 아님` ② `.git` 없이 복사한 Plugin(툴 캐시 사본 꼴)의 도구 → exit 2 `Plugin이 git clone 아님` ③ `--plugin project` → exit 2(stderr `unrecognized arguments: --plugin`), 만듦 0 ④ workspace 밖 clone의 도구 → exit 0, `연결` docs·repo-a·repo-b, 세 저장소 `core.hooksPath`가 절대 경로이고 풀면 `<Plugin>/harness/hooks`, 만든 저장소 파일 어디에도 Plugin 실제 경로·링크 경로·시험 루트 경로 0. ①②는 만듦 0·`install.py` 호출 0·glab 호출 0 | 테스트 | `test_f_pl_24_ac17_*` |
| `F-PL-24-AC18` | 작업 방식 사본(#69) | AC1 뒤 `docs/work-method/AGENTS.md`·`git-workflow.md` 첫 줄이 `<!-- 원본: project/<원본 경로> (<plugin.json version> @ `로 시작하고 본문 줄 수 = 원본 줄 수, 본문의 상대 링크가 모두 풀리고 `https://` 링크는 모두 `https://gitlab.am.micube.dev/project-plugin/project/-/`로 시작(`](git-workflow.md)`·`blob/dev/rules/git-identity.md)`·`tree/dev/council/)` 각 1 이상). 만든 `.md` 파일 전부에 `../project/` 0, `templates/**/*.md`에 `{plugin}` 0. 사본 첫 줄만 다른 판으로 바꾸면 → `건너뜀`. `## 원칙` 절 본문을 바꾸면 → `다름 docs/work-method/AGENTS.md (견본 절: 원칙;` 1, 파일 바이트 그대로 → `--update-copy` → `갱신 docs/work-method/AGENTS.md` 1, `건너뜀 docs/work-method/git-workflow.md` 1, 본문 = 새로 만든 본문 → 다시 돌리면 `건너뜀` | 테스트 | `test_f_pl_24_ac18_*` |

### 5.1 외부 도구 출력 줄

출처: git 2.39.5 (Apple Git-154), glab 1.113.0 (d62881304), macOS, 2026-12-01 작성자(읽기·로컬 임시 저장소)와 마스터(GitLab GET) 실행. 호스트·그룹·계정은 가명(시험 그룹 경로는 7절 사용자 결정 문구). 가짜 glab 응답과 원격 URL 파싱 테스트의 꼴을 이 줄에 맞춘다.

| 쓰는 곳 | 명령 | 실제 줄 |
| --- | --- | --- |
| 호스트·그룹·원장 저장소 후보 | `git -C <문서> remote get-url origin` | `https://<호스트>/<그룹1>/<그룹2>/<그룹3>/doc.git` — 그룹이 세 단이고 저장소 이름(`doc`)이 폴더 이름(`docs`)과 다르다 |
| 인증 없음 | `glab auth status --hostname <호스트>`(인증 안 된 호스트로 재현) | exit 1, stderr `  X <호스트> has not been authenticated with glab; run `glab auth login --hostname <호스트>` to` 다음 줄 `  authenticate.` — 터미널 폭에서 줄이 접히므로 **판정은 exit code로** 하고 글자를 대조하지 않는다 |
| 계정 | `glab api --hostname <호스트> user` | `"username"`은 문자열, `"id"`는 숫자(필드만 확인) |
| 그룹 없음 | `glab api --hostname <호스트> groups/<없는 그룹>` | stdout `{"message":"404 Group Not Found"}`, stderr `glab: 404 Group Not Found (HTTP 404)`, exit 1 — 404 판정은 stderr 끝의 `(HTTP 404)`로만, 그 밖의 exit 1은 실패 |
| 상태 줄(QA) | `glab api -i --hostname <호스트> groups/<없는 그룹>` | 첫 줄 `HTTP/2.0 404 Not Found` — 둘째 칸이 상태 코드(마스터 GET 2026-12-01) |
| 라벨 있음 | `glab api --hostname <호스트> "groups/<그룹>/labels?search=feature"` | `[{"name":"feature","color":"#1f75cb","is_project_label":null, …}]` — `search`는 부분 일치라 `name` 완전 일치로 고른다 |
| 상위 그룹 라벨 | 마스터 GET 2026-12-01 | 유형 라벨 다섯은 과제 그룹에 있고(그룹 자기 라벨 44개), 시험 그룹의 상위 `ai-group/shared`·`ai-group`에는 없음 → 시험 그룹에서 k=0 |
| 기본 branch | `glab api --hostname <호스트> projects/<그룹>%2Fdoc` | `{"default_branch":"dev","path":"doc", …}` |
| hook 확인 | `git -C <저장소> config --get core.hooksPath` | `<HOME>/…/project/harness/hooks`, exit 0. 키가 없으면 출력 없음, exit 1 |
| 설정 쓰기 실패 | `chmod 555 <저장소>/.git && git -C <저장소> config core.hooksPath /x` | stderr `error: could not lock config file .git/config: Permission denied`, exit 255. `.git/config` 파일만 444면 exit 0(실패 안 남, 마스터 실측) |

라벨 POST 응답 본문은 읽지 않는다(glab exit만 봄).

## 6. QA 시나리오

[F-PL-24-qa.md](F-PL-24-qa.md) (F-PL-25 AC1~AC3 포함)

## 7. 설계 미정

| 항목 | 내용 | 물어볼 사람 |
| --- | --- | --- |
| D1 새 `project.toml` 키 | 작성안: **새 키를 만들지 않는다.** 키 없는 값(Plugin 폴더, 원장 저장소 후보, 기본 branch)은 위치·GitLab 조회·질문으로 채우고, docs 문서에는 값을 쓰지 않아(키 이름만) 키가 필요 없다. 후보로 검토한 것: `[workspace] plugin = "<Plugin 폴더>"`(지금은 위치로 찾고 0·2개면 질문 — 키가 있으면 질문이 없어지고 hook·지시 파일 경로가 설정 한 곳에서 나옴), `[git] release_branch`(branch 전략 절을 값으로 — 문장이라 키로 두기 어색해 `<사람이 채움>` 절로 둠). 둘 다 넣지 않는 쪽을 권고 | 사용자 2026-12-01 "둘 다 이대로 (Recommended)" — 새 키 없음 |
| D2 시험 그룹 | `[plan] test_group`(문서 저장소 설정 값)을 2026-12-01 GET하니 `404 Group Not Found`. 과제 그룹 아래 하위 그룹은 상위의 유형 라벨 다섯을 물려받아 k=5가 되어 만들기 경로를 잴 수 없음(QA r1 #1). 재QA마다 k=0이어야 함(QA r1 #2) | 사용자 2026-12-01 "shared 아래 시험 그룹 + 측정 뒤 라벨 지움 (Recommended)" — 시험 그룹 `ai-group/shared/plugin-init-test`(private, 빈 그룹, 마스터가 kimsj로 만들고 남김). 측정 뒤 마스터가 그 그룹에서 만든 라벨 다섯만 지워 다음 측정이 k=0에서 시작. **해석(r3 반론자#37·QA 새#1):** "만든 라벨" = 이번 측정에서 만든 라벨(측정 전 GET에서 없던 이름 중 이번에 생긴 것). 측정 전부터 있던 라벨이나 조회 실패가 있으면 지우지 않고 사용자 몫 |
| D3 라벨 쓰기 계정 | 작성안: 그 PC의 glab 로그인(사람 계정일 수 있음)으로 쓰고 계정 줄을 보여 승인받는다(결정 E). 봇 토큰(`agent_token_item`)이 있어도 쓰지 않음 — 봇(Developer)이 그룹 라벨을 만들 수 있는지 미확인 | 사용자 2026-12-01 "둘 다 이대로 (Recommended)" — glab 로그인 계정, 승인 뒤 |
| 스킬 이름 | 착수안 가칭 `/project:init` | 사용자 2026-12-01 "/project:init (Recommended)" |
| 1단계 리뷰 3회째 수정 | r3 재확인이 수정 상한(2회)을 넘음. 남은 지적: 반론자 #37~#47, 테크 리드 r3 #1~#4, QA r3 새#1 | 사용자 2026-12-01 "예외로 3회째 수정 (Recommended)" — 이번이 마지막 수정. 반론자#42는 반박으로 결정(3.2, 4단계 리뷰어 확인 항목) |
| 구현 중 결정: 라벨 색 | 명세는 유형 라벨 이름만 정했다. 도구는 만들 때 색을 상수로 준다: `feature` `#1f75cb`, `bugfix` `#d73a4a`, `hotfix` `#b60205`, `docs` `#0075ca`, `chore` `#6e7781` | 구현자 결정(코드 상수), 4단계 리뷰 지적 없음(r1은 쓰기 호출 꼴만 확인) |
| 구현 중 결정: glab 환경 | 도구의 glab 하위 명령 환경에서 `GITLAB_TOKEN`·`GITLAB_ACCESS_TOKEN`·`OAUTH_TOKEN`을 지운다. 셸에 쓰기 토큰이 남아 있어도 D3대로 그 PC의 glab 로그인으로만 읽고 쓰게 한다 | 4단계 리뷰 r1 #8(minor) 반영 |
| 구현 중 결정: 기본 branch 조회 | 3.4의 `default_branch`를 읽을 프로젝트 경로는 그 저장소 `origin` 원격의 호스트가 `[git] host`와 같으면 그 원격 경로(`.git` 뺌)를 먼저 쓰고, 원격이 없거나 다른 호스트면 `<[git] group>/<폴더 이름>`이다. 폴더 이름과 GitLab 저장소 이름이 다를 수 있어서다(5.1 `docs`·`doc`) | 4단계 리뷰 r1 #3(minor), 시험 `test_f_pl_24_ac11_default_branch_uses_origin_repository_path` |
| 구현 중 결정: 경로 비교 | git이 돌려준 경로(`rev-parse --show-toplevel`, `config --path --get`)와 기대 경로는 글자가 아니라 같은 파일인지(samefile)로 비교한다. macOS git은 한글 경로를 NFD로 돌려줘 NFC 인자와 글자 비교가 틀렸다(7단계 첫 QA 결함, 반려 1회) | 3단계 수정 `29059d4`, 4단계 리뷰 r3 깨끗, 재QA 통과 |
| 구현 중 결정: 명세 밖 닫히는 쪽 줄 | 명세에 없던 실패 줄 `실패 GitLab 계정 조회`(`user` GET에서 username을 못 읽음, 쓰기 0·exit 1)와 `실패 <파일>`(쓸 자리가 작업 트리 밖·`.git` 안이거나 파일이 아닌 것이 있음, 만들지 않음·exit 1), 시작 못 함(exit 2) 조건 `설정 형식 오류: <표>`·`<표>.<키>`, `설정 경로 오류: workspace.repos`·`docs.sitemap`, `설정 경로 겹침: docs.sitemap`, `Plugin 폴더 없음`, `workspace 폴더 없음`, `답 형식 오류: <표>.<키>`·`assignee`를 더했다. 모두 덜 쓰거나 멈추는 쪽이다 | 4단계 리뷰 r1 #4·r2 #4(minor), project!50 "설계에 추가한 결정" |
| 1단계 리뷰 r4 뒤 | 반론자 r4가 새 지적 #48~#58(대부분 QA 시나리오 B3 스크립트)을 냄 | 사용자 2026-12-01 "명세만 고치고 1단계 끝 (Recommended)" — 명세 #53·#58은 마스터가 고침. 시나리오 지적 #48~#52·#54~#57은 7단계 실행 전 반드시 고침(실제 GitLab 쓰기 B3는 그 수정과 사용자 승인 뒤에만), 기록 1절에 목록 |

## 8. 작성자가 정한 것

- docs 문서에는 `project.toml` 값을 쓰지 않고 키 이름만 쓴다(테크 리드 L2 #2: 채우면 설정의 사본이 되어 I1과 부딪히고 설정이 바뀌면 어긋남). 만든 문서의 바이트는 폴더 위치와 `[docs] sitemap`(그 자리와 파일이 있는지)만으로 정해져 두 번째 실행·차이 비교가 결정적이다. 제약사항은 경로 대신 키 이름 `[docs] constraints`만 적어 이 성질을 지킨다(테크 리드 r2 #2).
- `operations/git-identity.md` 견본은 만들지 않는다. hyunwoo 문서의 내용은 작업자 신원(개인 값)과 clone 목록이고, 착수안의 docs 기본 문서 목록(지시 파일·작업 지도·git 값 문서)에 없다. 신원 원칙은 git 값 문서가 Plugin GitLab URL의 `rules/git-identity.md`로 링크한다(#69: 사본에 넣지 않음).
- 구현 저장소 `CLAUDE.md`는 저장소 작업 지도를 불러오지 않는다(이 기능은 구현 저장소 `SITEMAP.md`를 만들지 않음). 과제 작업 지도는 docs `AGENTS.md`의 링크로 닿는다.
- `다름` 보고는 견본 쪽 절 이름만 낸다. 있는 파일의 절 제목에도 값이 있을 수 있어서다.
- 라벨 승인은 "2회차 + 승인한 대상(호스트+그룹)·계정·목록 인자"로 묶는다(테크 리드 r1 #8, 반론자 r1 #2·r2 #27·r3 #38 호스트 포함). 없는 라벨 0개 판정을 먼저 해 다시 돌림이 exit 0이 되게 했다(반론자 r2 #25). 도구가 묻지 않아 같은 입력이면 같은 결과이고, 두 번째 실행이 파일을 건드리지 않는 성질(AC2)을 그대로 쓴다.
- 작업 방식 사본(#69)은 헌법 `AGENTS.md`와 `rules/git-workflow.md` 둘만 둔다. 헌법이 시작에 읽히고 Git 절차가 커밋·MR마다 쓰이기 때문이다. 나머지 규칙(`rules/git-identity.md`, `council/`, `milestone/` 등)은 사본 안 링크가 Plugin GitLab URL(`dev`)로 가리킨다. 링크를 SHA로 고정하지 않는 것은 Plugin 커밋마다 본문이 달라져 늘 `다름`이 되지 않게 하려는 것이고, 판은 사본 첫 줄에 남는다. 이미 셋팅된 과제에 새 사람이 합류할 때는 따로 길을 두지 않는다: 같은 답 파일로 init을 다시 돌리면 있는 파일은 `건너뜀`이고 hook·`project.config`만 그 사람 clone에 걸린다(원격 일은 이미 되어 계획 줄 0).
- Plugin 폴더는 도구가 든 clone이다(#69, 예전에는 workspace 안 clone을 찾았다). 툴 plugin 설치는 Plugin 사본을 툴 캐시에 두므로, git clone이 아닌 트리에서 불리면 멈춘다. 지시 파일은 사본만 불러와 Plugin 위치에 기대지 않는다.
- 과제 설정 있음 판정은 `<workspace>/<답 docs>/project.toml` 한 경로다(테크 리드 r1 #7). 헌법 찾는 순서는 다른 스킬의 시작 경로이고, 이 스킬은 셋팅 대상 폴더를 답으로 받는다.
- 도구 exit 0/1/2는 하네스 검사들과 같은 뜻으로 맞췄다.
- F-PL-25는 얕음이라 명세 파일 없이 README 행이 원본이다(착수안 "새 기능 명세 2개"와 다름, 1단계 사용자 결정).

## 9. 새 수단 3문과 구조 판단

| 수단 | ① 붙는 ID | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| `skills/init/SKILL.md`(질문·승인 절차) | K5, I4(쓰기 전 사람 승인), I6(과제 값은 설정으로) | 안 됨 — README "새 과제에 붙이기"는 사람이 따르는 안내라 질문·승인·끝 보고를 못 한다. 기존 스킬 중 과제당 한 번 하는 일을 맡는 것이 없다(요청서 P1) | README 절차 문장(견본 복사·라벨·`install.py`·CI 단계)을 지우고 스킬 링크로 합침(3.10). 툴 표·봇 토큰 단계는 스킬이 안내만 하므로 남김 |
| `tools/init/`(생성·비교·보고) + 테스트 | K5, I2(가짜 workspace로 재현), I8(값 원문 출력 0) | 일부 — `install.py`는 그대로 불러 쓴다. 다만 `install.py`는 작업 트리를 건드리지 않는 것이 계약이라(파일 머리말) 파일 생성을 넣지 않는다 | 없음 — 손으로 hyunwoo 문서를 베끼던 일을 갈음할 뿐 지울 Plugin 수단이 없음 |
| `templates/docs/`·`templates/repo/` 견본 | I1(규칙은 링크만, 값 없음), I6 | 안 됨 — `templates/`에 docs 문서 견본이 없다(요청서 3절) | 확장 지점은 새 행 대신 기존 `템플릿` 행을 넓힘(3.10). 원본 역할을 하던 hyunwoo 과제 문서는 그대로 둔다(기존 과제 문서 안 바꿈) |
| 헌법 시작 순서 예외 한 줄 | I6, I4 | 안 됨 — 지금 문장은 설정 없으면 멈춤 | 없음 — 한 줄 덧붙임 |

**구조 판단(ADR 여부):** 넷 다 붙을 불변 조건·개념이 있어(K5, I1·I4·I6·I8) 불변 조건·개념의 추가·삭제·의미 변경이 아니다. STRUCTURE에서 바뀌는 것은 L2 줄(`셋팅 스킬(0~9 밖)`)과 확장 지점 `템플릿` 행(과제 문서 견본)뿐이고(3.10, AC15), 이는 절차·수단 층이다. 영역 설계 5절 "절차·수단만 바꾸는 그 밖의 Plugin 작업 방식 결정은 ADR 대상이 아니다"에 따라 ADR을 쓰지 않는다(테크 리드 r1 동의). 헌법 시작 순서 예외는 I6의 뜻을 바꾸지 않는다 — 설정이 없을 때 다른 데서 과제 값을 읽는 것이 아니라 사람에게 물어 설정을 만드는 것이라서다. 저장소 경계도 그대로다(`install.py` 계약 유지, 쓰기는 작업 트리 새 파일과 개인 폴더, 커밋 없음). 영역 [structure.md](structure.md) 4·5절에 풀어 쓴 설명을 적었다(`STRUCTURE.md`에 들어갈 글자는 3.10이 원본).
