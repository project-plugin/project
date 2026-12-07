# F-PL-17 project-management 워크 패키지 자동 연결

- 상태: `draft`
- 작성: 2026-11-28, 1단계 설계 작성자(Opus 5.5, 마일스톤 `planning-layer`) / 리뷰: 반론자·테크 리드·QA·인프라 (사용자 결정 2026-11-28) / 갱신: 2026-11-28 (1단계 리뷰 r1 반영: `pm_allow_remote` 지움·리다이렉트, `AUTH_MODE=off` 경로 뺌, 자격 증명 실패 사례 더함, 읽는 계약을 `contracts/pm-link.md`로. 리뷰 r2 반영: PATCH 직전 bootstrap 다시 읽기, bootstrap 형식 다름 멈춤, 사용자 이름 `pm_login_user`. 리뷰 r3 반영: 연결 행이 있으면 PATCH 안 함(만들기만), GitLab 읽기 먼저·실패 멈춤, 첫 줄 `그룹`. r4: 순서 한 줄·AC8 glab 0, 남는 창 감수 사용자 결정)
- 깊이: 깊음
- 개념: K5(주체·자격 증명), K3(사본 확인)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청이라 과제 정의서에 넣지 않음 (요청서 R6 대응)
- 읽는 계약: [계획 파일](../../contracts/plan.md) `phases[].pm_milestone_id`·`work_packages[].milestone`, [PM 연결](../../contracts/pm-link.md)(project-management 로그인·bootstrap·연결 API, 원문 [F-PM-06](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/design/project-management/F-PM-06.md) 2·3.3절, 기준 fork `e744956`)
- 변경 예상 지점: CP-22, CP-24(PM API·bootstrap 형식)
- ADR: [ADR-016](../../adr/ADR-016-project-plugin-planning-layer.md) 결정 6, [ADR-015](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/adr/ADR-015-project-management-two-layer-milestones.md) 결정 3(그대로)
- 근거: [0단계 리포트](../../meetings/2026-11-28-planning-layer/report.md) 착수안 ④-2, 사용자 D1 "자동 연결까지"

## 1. 목적

워크 패키지를 GitLab에 만든 뒤 project-management 사본에 들어온 것을 확인하고, 계획 파일에 적힌 쌍(워크 패키지 → 납품 프로젝트 마일스톤 → `pm_milestone_id`)대로 기존 연결 API로 잇는다. 연결 행이 없는 것만 만들고, 이미 연결 행이 있는 것(사람이 서랍에서 고른 것)은 쓰지 않고 다르면 줄로만 알린다. PM 서버 코드는 바꾸지 않는다. 틀린 마일스톤에 잇거나 사람이 서랍에서 고른 기능 그룹을 지우면 화면 진행이 그럴듯하게 틀리므로 깊음이다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 계획 파일 | 기본 branch 판([F-PL-16](F-PL-16.md) 3.1과 같은 읽기) | 문서 저장소 |
| 입력 | PM 위치 | 과제 설정 `[plan] pm_url`(예: `http://127.0.0.1:4173`), `pm_project_id`(앱 프로젝트 id). 로컬 호스트 밖 주소는 이번 마일스톤에 허용하는 키가 없다(3.6) | `project.toml` |
| 입력 | PM 로그인 | 사용자 이름 = 개인 설정 `~/.config/project/user.toml`의 `pm_login_user`(값 그대로, 비밀 아님), 비밀번호 = 키체인 항목(이름은 같은 파일의 `pm_login_item`)의 값(3.5). 연결 쓰기 전용 별도 계정(7절) | 사용자 몫(마스터는 값을 보지 않음) |
| 입력 | 사본·연결 | `GET /api/bootstrap?project_id=<id>`의 `tasks`(워크 패키지 판정: `external_source = "gitlab"`, `parent_id` 없음, `gitlab_milestone_id` 있음), `milestones`(`external_source`가 `null`인 손 행), `work_package_links`(읽는 키는 [PM 연결 계약](../../contracts/pm-link.md) 2절) | PM |
| 입력 | GitLab 짝 | 워크 패키지 slug → 그룹 마일스톤 `id`(F-PL-16 3.2 GitLab 짝, GET). 설정·호출은 [F-PL-14](F-PL-14.md) 3.6(`--config`, `PLAN_GLAB`). 테스트·6단계는 가짜 glab이 PM의 가짜 GitLab과 같은 마일스톤 목록을 낸다 | GitLab |
| 출력 | 연결 쓰기 | `PATCH /api/work-package-links/<gitlab id>?project_id=<id>` 본문 `{"task_id","milestone_id","work_group_id": null}`. **연결 행이 없을 때(만들기)만** 보낸다(3.3) | PM |
| 출력 | 표준 출력 | 첫 줄 `그룹 <group>`([F-PL-14](F-PL-14.md) 3.6), 워크 패키지마다 한 줄(3.3), 끝 줄 `합계 …` | — |

외부 도구 출력 줄(연결 키를 읽는 **형식 출처로만** 쓴다. 테스트 입력은 이 줄과 키·형식만 같고 id·시각 값은 모두 합성으로 만든다):
- `[{"gitlab_milestone_id":101,"milestone_id":"44eee02b-0000-4000-8000-000000000001","work_group_id":"6e4ae897-0000-4000-8000-000000000002","updated_at":"2026-11-27T16:25:59.046Z"},{"gitlab_milestone_id":103,"milestone_id":"03c80fbf-0000-4000-8000-000000000003","work_group_id":null,"updated_at":"2026-11-27T16:25:59.060Z"}]` — 출처: project-management fork `e744956` 로컬 실행, `GET /api/bootstrap` 응답의 `.work_package_links`(jq `-c`), pm-kanban-milestones 8단계 데모 기록(실행 폴더 `8-demo/link-api-output.txt`, 2026-11-27). id 뒷부분만 가명.

## 3. 동작

### 3.1 순서

순서는 **설정·로컬 호스트 대조(`PM 설정 없음`·로컬 호스트 아님·로그인 정보 없음, exit 2) → GitLab GET → 키체인 → 로그인 → bootstrap·PATCH**다. 그래서 설정 오류는 GitLab 실패와 겹쳐도 exit 2이고 glab 호출 0이다.

```mermaid
sequenceDiagram
  participant M as 마스터(plan.py pm-link)
  participant K as 키체인
  participant G as GitLab
  participant P as project-management
  M->>M: 설정·로컬 호스트·로그인 정보 대조 (아니면 exit 2, 요청 0)
  M->>G: GET 그룹 마일스톤 (slug → id, 실패하면 PM 요청 0으로 멈춤)
  M->>K: pm_login_item 비밀번호 꺼냄 (그 명령 안에서만, 사용자 이름은 pm_login_user)
  M->>P: POST /api/auth/login
  P-->>M: 200 + 세션 쿠키 (401·429·3xx 비로컬이면 멈춤)
  loop 사본에 들어올 때까지 (상한 3.4)
    M->>P: GET /api/bootstrap
  end
  M->>P: GET /api/bootstrap (PATCH 직전 다시 읽음, 3.3)
  M->>P: PATCH /api/work-package-links/<id> (연결 행 없을 때만, 만들기)
  P-->>M: 200 / 409 / 400
```

### 3.2 대상과 쌍

- 대상 = `dropped` 없는 워크 패키지 중 GitLab 짝이 있는 것.
- 목표 `milestone_id` = 그 워크 패키지 `milestone`이 가리키는 마일스톤 행의 `pm_milestone_id`. 없으면 연결하지 않는다(`연결 안 함`). 이 쌍만이 "승인한 쌍"이다(계획 파일은 컨펌·MR merge를 거친 것).
- 연결 행이 이미 있으면(마일스톤이 목표와 달라도) 도구는 쓰지 않는다: 그 행의 마일스톤·기능 그룹은 사람이 고른 것으로 보고 `다름 <slug> 손 연결 유지` 줄만 낸다(사람이 서랍에서 고침). 그래서 사람이 고른 기능 그룹을 덮는 쓰기 경로가 없다.
- 보내는 `work_group_id` = `null`(행이 없을 때만 보내므로). 도구는 기능 그룹을 고르지 않는다.
- `task_id` = 같은 다시 읽은 bootstrap의 그 워크 패키지 행 `id`.
- `pm_milestone_id`가 bootstrap 손 마일스톤에 없으면 연결하지 않는다(`대상 마일스톤 없음`).

### 3.3 줄과 쓰기

| 경우 | 줄 | 쓰기 |
| --- | --- | --- |
| 지금 연결의 `milestone_id`가 목표와 같음 | `같음 <slug>` | 없음 |
| 연결 행이 있고 `milestone_id`가 목표와 다름(`null` 포함) | `다름 <slug> 손 연결 유지` | 없음 |
| 연결 행 없음 | `연결 <slug> → <phase id>` | PATCH 1(만들기) |
| `pm_milestone_id` 없음 | `연결 안 함 <slug> pm_milestone_id 없음` | 없음 |
| 손 마일스톤에 없음 | `대상 마일스톤 없음 <slug> <pm_milestone_id>` | 없음 |
| 사본에 없음(상한 뒤) | `사본 없음 <slug>` | 없음 |
| PATCH 409 | bootstrap을 한 번 다시 읽고 표를 다시 고름(여전히 행 없음이면 한 번 다시 보냄, 행이 생겼으면 `같음`·`다름 … 손 연결 유지`). 또 409면 `실패 <slug> 409` | 최대 2 |
| PATCH 400·403·5xx | `실패 <slug> <코드> <응답 error 글자>` | 1 |

- **PATCH 직전 다시 읽기:** 표에서 `연결 행 없음`(PATCH 1)이 된 워크 패키지마다 PATCH 바로 앞에 `GET /api/bootstrap`을 한 번 더 하고, 그 응답으로 `task_id`·지금 연결을 다시 읽어 이 표를 다시 고른다(그 사이 사람이 연결 행을 만들었으면 `같음` 또는 `다름 … 손 연결 유지`·PATCH 0, 워크 패키지 행이 없으면 `사본 없음`). 보내는 `task_id`는 이 응답의 값이다. 다시 읽기가 실패하거나 형식이 다르면 4절대로 멈춘다(PATCH 0).
- 마지막 줄 `합계 연결 <a> 같음 <b> 손 연결 유지 <h> 연결 안 함 <c> 대상 마일스톤 없음 <d> 사본 없음 <e> 실패 <f>`.
- exit: 0 = 실패·사본 없음·대상 마일스톤 없음 0(`손 연결 유지`는 exit에 영향 없음), 1 = 그 중 하나라도 또는 `PM 읽기 실패`(형식 다름 포함)·`GitLab 읽기 실패`(4절), 2 = 설정·계획 파일 오류·로컬 호스트 아님·로그인 정보 없음·로그인 실패.
- 연결을 지우지 않는다(두 값 `null` PATCH 없음). 계획에서 쌍이 없어져도 기존 연결은 그대로 두고 `연결 안 함`으로만 보인다.
- PM에 보내는 요청은 `POST /api/auth/login`, `GET /api/bootstrap`, `PATCH /api/work-package-links/*`뿐이다. logout은 보내지 않는다(세션은 PM이 만료, 비로컬 3xx 뒤 요청 0과 부딪치지 않게 — 4단계 결정 2026-11-29)(인증 모드를 묻는 요청은 없음, 3.5).

### 3.4 사본 기다리기

- PM 동기화는 10분마다 돈다(fork `e744956` `server/gitlab-sync.mjs` `SYNC_INTERVAL_MS = 10 * 60 * 1000`). 수동 동기화 API는 없다.
- 대상 중 사본에 없는 것이 있으면 60초마다 bootstrap을 다시 읽고, 처음 읽은 때부터 15분이 지나면 남은 것을 `사본 없음`으로 둔다(`--wait-seconds`로 상한을 바꿀 수 있음, 테스트는 0). 사본에 있는 것은 기다리지 않고 먼저 쓴다.

### 3.5 자격 증명

- 사용자 이름: `--login-user <이름>`이 있으면 그것, 없으면 `$HOME/.config/project/user.toml`의 `pm_login_user`(비밀이 아니라 설정 값). 로그인 본문 `username`에 그대로 넣는다.
- 비밀번호 항목 이름: `--login-item <이름>`이 있으면 그것, 없으면 같은 파일의 `pm_login_item`. 꺼내기는 `security find-generic-password -s <이름> -w`(`-w`는 비밀번호만 낸다. 계정 속성은 읽지 않음)이고, 실행 파일은 환경 변수 `PLAN_SECURITY`(기본 `security`)로 바꿀 수 있다. 테스트는 `HOME`을 임시 폴더로, `PLAN_SECURITY`를 합성 값을 내는 가짜로 두어 실제 키체인·`user.toml`을 읽지 않는다.
- 비밀번호는 키체인에만 둔다. 마스터는 [Git 절차](../../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명)와 같은 꼴(하위 셸, 꺼낸 값이 비면 뒤 명령이 돌지 않음)로 그 명령에만 준다. 도구는 비밀번호·세션 쿠키를 표준 출력·오류·파일에 쓰지 않는다.
- 사용자 이름 없음·빈 값·견본 `<…>` 그대로 → 키체인을 열기 전에 PM 요청 0, exit 2 `멈춤: PM 로그인 정보 없음`. 항목 이름 없음·꺼내기 실패(`PLAN_SECURITY` exit ≠ 0)·빈 값 → PM 요청 0, exit 2 같은 줄. 로그인 401·429 → 뒤 요청 0(PATCH 0), exit 2 `멈춤: PM 로그인 실패 <코드>`. 사람 계정·다른 수단으로 대신하지 않는다.
- 인증 모드: 이번 범위는 `AUTH_MODE=password`인 PM만이다. 도구는 늘 로그인부터 하고, 로그인이 200이 아니면 위대로 멈춘다(`AUTH_MODE=off` 판정 경로와 세션 확인 요청은 두지 않음).

### 3.6 로컬 PM만 (사용자 지시 2026-11-28)

- 사용자 지시: "192.168.25.46 에 넣으면 안되. 일단 fork 뜬 상황이니까, 로컬에서 직접 올려서 테스트 진행해야해."
- 이번 마일스톤의 모든 PM 요청(테스트·6단계·7단계 측정·데모)은 **작업 PC에서 직접 띄운 PM fork**(`localhost`·`127.0.0.1`·`::1`)에만 보낸다. 공용 PM(`192.168.25.46`)에는 읽기·쓰기 모두 하지 않는다.
- 도구 대조: `pm_url`의 호스트가 `localhost`·`127.0.0.1`·`::1`이 아니면 **늘**, 키체인을 열거나 요청을 보내기 전에 exit 2 `멈춤: PM 주소가 로컬 호스트가 아님 <호스트>`. 이 대조를 끄는 설정 키는 없다. `localhost`는 이름 풀이 결과가 모두 루프백일 때만 진행하고 그 IP로 붙는다(4단계 결정). PM HTTP 클라이언트는 환경 프록시(`http_proxy`·`HTTP_PROXY`·`ALL_PROXY` 등)를 쓰지 않는다(`urllib`이면 `build_opener(ProxyHandler({}), …)`). 그래서 URL이 루프백이면 실제 연결 대상도 루프백이다.
- 리다이렉트: 도구는 3xx를 자동으로 따르지 않는다. 응답이 3xx이고 `Location` 호스트가 로컬 호스트 밖이면 따르지 않고 뒤 요청 0, exit 2 `멈춤: PM 주소가 로컬 호스트가 아님 <호스트>`. 로컬 호스트로 가는 3xx도 따르지 않고 exit 1 `PM 읽기 실패 3xx`(이번 fork는 이 네 요청에 3xx를 내지 않음, `추정`).
- 원격 PM 허용(운영 주소, 허용 키)은 PM 운영 반영 뒤 별도 결정이다(8절, 7절 결정 그대로).

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| `[plan] pm_url`·`pm_project_id` 없음 | 요청 0, exit 2 `PM 설정 없음` |
| GitLab 그룹 마일스톤 GET 실패(401·5xx·시간 초과) | exit 1 `GitLab 읽기 실패 <요청> <코드>`. GitLab 읽기는 키체인·PM 요청보다 먼저 하므로 키체인 호출 0·PM 요청 0·PATCH 0(짝 0개로 읽고 exit 0으로 끝내지 않음) |
| PM이 꺼져 있음(연결 거부·시간 초과 20초) | exit 1 `PM 읽기 실패`, PATCH 0 |
| bootstrap 응답에 `tasks`·`milestones`·`work_package_links` 중 하나라도 없거나 배열이 아님, 또는 읽는 칸([PM 연결 계약](../../contracts/pm-link.md) 2절)의 형식이 다름(처음 읽기·기다리기·PATCH 직전 다시 읽기 모두) | exit 1 `PM 읽기 실패 형식 <키>`, PATCH 0(그 뒤 쓰기도 0). "연결 행 없음"으로 읽고 `null` PATCH를 보내지 않는다 |
| 프로젝트 연동 칸이 비어 있음(PATCH 400 `GitLab 연동이 없는 프로젝트입니다.`) | `실패 <slug> 400 …`, 나머지도 같은 사유로 실패하므로 첫 400에서 멈춤 |
| 워크 패키지가 PM 프로젝트의 그룹과 다른 그룹 | 사본에 없으므로 `사본 없음` |

## 5. 완료 조건 (원본)

테스트는 가짜 PM(요청 기록, bootstrap·PATCH 응답은 2절 줄 형식의 합성 JSON)과 가짜 GitLab을 쓴다. 6단계는 project-management fork `e744956`을 작업 PC에서 직접 띄우고(`127.0.0.1`, 공용 PM `192.168.25.46` 사용 금지, 3.6)(`AUTH_MODE=password`, 가짜 GitLab, [F-PM-06](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/design/project-management/F-PM-06.md) 6.1 준비와 같은 방식) 잰다. 비밀번호는 합성 값 `pm-test-password-0001`.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-17-AC1` | 승인한 쌍만 (CP-22) | 워크 패키지 4(쌍 있음·연결 없음 1, 쌍 있음·다른 마일스톤에 연결 + 기능 그룹 있음 1, `pm_milestone_id` 없는 마일스톤 1, 손 마일스톤에 없는 id 1) → PATCH 1개(첫째, 만들기): 본문 `milestone_id` = 계획 `pm_milestone_id`, `task_id` = bootstrap 행 id, `work_group_id` = `null`. 둘째는 `다름 <slug> 손 연결 유지`, 그 gitlab id로 가는 PATCH 0(기존 마일스톤·기능 그룹 그대로). 나머지 둘은 `연결 안 함`·`대상 마일스톤 없음` 줄, exit 1. 출력 첫 줄 `그룹 <group>`, 끝 줄 `합계 연결 1 같음 0 손 연결 유지 1 …`. 가짜 PM 응답은 2절 출력 줄과 키·형식이 같은 합성 값이다(실제 값을 쓰지 않음) | 테스트 | `test_f_pl_17_ac1_*` |
| `F-PL-17-AC2` | 다시 돌리면 같은 결과 | AC1 뒤 다시 돌리면 PATCH 0, 첫째는 `같음`, 둘째는 다시 `다름 <slug> 손 연결 유지`. 6단계: 두 번째 실행 앞뒤 앱 DB 연결 표(`work_package_links`, bootstrap `.work_package_links`와 같은 행, F-PM-06 3.2)의 `gitlab_milestone_id`·`milestone_id`·`work_group_id`·`updated_at`가 같다(QA는 세션 없이 DB로 읽음) | 테스트 + 구동 측정 | `test_f_pl_17_ac2_*`, 6단계 실행자 `sqlite3` 비교 |
| `F-PL-17-AC3` | 사본 기다리기 | 대상 3(모두 연결 행 없음) 중 1이 사본에 없음, `--wait-seconds 0` → 있는 2는 PATCH, 없는 1은 `사본 없음`, exit 1. 가짜 PM이 가짜 시계 60초 뒤 읽기부터 그 행을 내면(`--wait-seconds 120`. PATCH 직전 다시 읽기는 처음 읽은 시각과 같은 가짜 시각이라 그 행이 없음) 세 번째 PATCH가 생기고 exit 0 | 테스트 | `test_f_pl_17_ac3_*` |
| `F-PL-17-AC4` | 409 한 번만 다시 | 첫 PATCH 409 → bootstrap 다시 읽고 새 `task_id`로 PATCH 1번 더, 200이면 `연결`. 두 번 다 409면 `실패 <slug> 409`, 그 slug PATCH 정확히 2 | 테스트 | `test_f_pl_17_ac4_*` |
| `F-PL-17-AC5` | 자격 증명 실패 경로 (보안 축) | ① 항목 이름 없음 ② 꺼낸 값 빈 문자열 ③ 틀린 비밀번호(로그인 401) ④ 키체인 조회 실패(가짜 `PLAN_SECURITY` exit 44) ⑤ 로그인 429 ⑥ `pm_login_user` 없음 ⑦ `pm_login_user = ""` 각각: exit 2, `멈춤: PM 로그인 정보 없음`(①②④⑥⑦)·`멈춤: PM 로그인 실패 401`(③)·`… 429`(⑤). PATCH 0과 요청 수는 가짜 PM **요청 기록**으로 잰다: ①②④⑥⑦ PM 요청 0(⑥⑦은 가짜 `PLAN_SECURITY` 호출도 0), ③⑤ 로그인 1개 뒤 요청 0. 일곱 경우 표준 출력·오류·임시 폴더 파일에 `pm-test-password-0001`·`project_manager_session` 0건. 대조: 맞는 비밀번호면 exit 0·PATCH ≥ 1이고 로그인 요청 본문 `username` = `user.toml`(임시 `HOME`)의 합성 `pm_login_user` 값, `password` = 가짜 `PLAN_SECURITY`가 낸 합성 값 | 테스트 + 구동 측정 | `test_f_pl_17_ac5_*`; 6단계 실행자가 실제 fork(`AUTH_MODE=password`)에 ③과 대조를 돌리고, 요청 수는 fork 앞에 둔 QA 전용 기록 프록시(표준 라이브러리, `127.0.0.1`, 메서드·경로만 기록)로 잰다: ③ 로그인 1·뒤 요청 0, 대조(만들기 사례) PATCH ≥ 1. 누출은 실행 중 생긴 파일(도구 출력·서버 로그·DB·프록시 기록·실행 폴더)만 `grep -rc`(fork 소스 `$W/app`은 쿠키 이름이 코드에 있으므로 뺌), 같은 범위에 합성 표식을 넣으면 ≥ 1(양성) |
| `F-PL-17-AC6` | 요청 범위 | AC1·AC2 실행의 PM 요청 기록에서 메서드·경로가 3.3 마지막 문단 넷 밖인 것 0, 연결을 지우는 PATCH(두 값 `null`) 0 | 테스트 | `test_f_pl_17_ac6_*` |
| `F-PL-17-AC8` | 로컬 PM만 (3.6) | `pm_url` = `http://192.0.2.10:4173`(문서용 예약 주소)·`http://pm.example.test` → exit 2 `멈춤: PM 주소가 로컬 호스트가 아님 <호스트>`, 키체인 꺼내기 0, 가짜 glab(`PLAN_GLAB`) 호출 0, 가짜 PM·네트워크 요청 0. 설정 파일 `[plan]`에 `pm_allow_remote = true`를 더해도 출력·exit·요청 수가 같다(도구가 읽지 않는 키). 가짜 PM(`127.0.0.1`)이 로그인에 `302`·`Location: http://192.0.2.10:4173/api/auth/login`을 내면 exit 2 같은 줄, 비로컬 주소로의 요청 0, 로그인 뒤 요청 0. `http_proxy`·`HTTP_PROXY`를 합성 비로컬 주소(`http://192.0.2.10:3128`)로 둔 환경에서도 요청은 가짜 PM(`127.0.0.1`)에 그대로 가고 그 주소로의 연결 0. `http://127.0.0.1:<포트>`·`http://localhost:<포트>`는 진행(대조). 6단계·7단계: 실행 전 `[plan] pm_url` 호스트가 로컬 호스트인지 확인하고 아니면 측정하지 않고 멈춤, 실행 기록(도구 출력·PM 요청 기록)에 `192.168.25.46` 0건 | 테스트 + 구동 측정 | `test_f_pl_17_ac8_*`; 6단계 실행자 `grep -rc '192.168.25.46'` |
| `F-PL-17-AC7` | 실제 fork에서 화면 연결 | 6단계 준비(실행자): 로컬 fork(127.0.0.1, `AUTH_MODE=password`, 연결 쓰기 계정은 합성)에 프로젝트 1·가짜 GitLab 그룹 연동, 가짜 GitLab 그룹 마일스톤 3(합성 slug), 데이터 K의 손 마일스톤 넷 중 둘을 API로 지워(`DELETE /api/milestones/:id`, `AUTH_MODE=off`로 띄운 준비 단계) 손 마일스톤 2로 맞추고 남은 두 id를 기록해, 그 두 id를 합성 계획 파일 마일스톤 둘의 `pm_milestone_id`에 넣는다(셋째 워크 패키지의 납품 마일스톤에는 `pm_milestone_id` 없음). 동기화가 워크 패키지 3을 사본에 넣은 뒤, 첫째 워크 패키지를 그 계획 마일스톤과 기능 그룹 1로 서랍(또는 같은 PATCH)에서 미리 잇는다(사람이 이은 행). 측정: 실행 뒤 첫째 `같음`, 둘째 `연결 … `(만들기 PATCH 1), 연결 표(앱 DB `work_package_links`, AC2와 같은 읽기)의 `[gitlab_milestone_id, milestone_id]` 집합 = 계획 쌍 2개와 같다. 셋째는 연결 행 없음. 미리 이은 기능 그룹 1개는 실행 뒤 그대로 | 구동 측정 | 6단계 실행자, `sqlite3` |
| `F-PL-17-AC9` | 사람이 고른 연결 보존 (연결 행이 있으면 안 씀) | 가짜 PM: ① 연결 행이 다른 마일스톤 + 기능 그룹 `G1` → `다름 <slug> 손 연결 유지`, 그 gitlab id로 가는 PATCH 0, 가짜 PM 연결 상태 그대로(`G1`). ② 첫 bootstrap에 연결 행 없음, PATCH 직전 다시 읽기에서 사람이 만든 행(다른 마일스톤 + `G2`)이 보임 → 요청 기록에서 마지막 요청이 그 `GET /api/bootstrap`, PATCH 0, `다름 … 손 연결 유지`, 상태 `G2`. ③ 같은 꼴에서 다시 읽은 행이 목표 마일스톤 → `같음`, PATCH 0. ④ 연결 행 없음이 다시 읽기에서도 그대로 → PATCH 1, 본문 `work_group_id` = `null`. 남는 창(다시 읽기~PATCH 사이에 사람이 행을 만듦)은 8절대로 감수하고 재지 않는다 | 테스트 | `test_f_pl_17_ac9_*` |
| `F-PL-17-AC10` | bootstrap 형식 다름 (CP-24) | 가짜 PM bootstrap에서 ① `work_package_links` 키를 뺌 ② `work_package_links`가 객체 ③ `tasks` 키를 뺌 ④ `milestones` 키를 뺌 ⑤ 연결 행 `gitlab_milestone_id`가 문자열 각각: exit 1, `PM 읽기 실패 형식 <키>` 줄, PATCH 0(요청 기록), `null` 본문 PATCH 0. ⑥ 처음 읽기는 정상이고 PATCH 직전 다시 읽기만 ①꼴 → exit 1, PATCH 0. 대조: 같은 가짜 PM의 정상 응답이면 exit 0·PATCH ≥ 1 | 테스트 | `test_f_pl_17_ac10_*` |
| `F-PL-17-AC11` | GitLab 읽기 실패·첫 줄 | 가짜 glab이 그룹 마일스톤 GET에 500 → exit 1, 줄 `GitLab 읽기 실패 groups/<그룹>/milestones 500`, 가짜 `PLAN_SECURITY` 호출 0, 가짜 PM 요청 0(요청 기록), PATCH 0. 정상 실행(AC1)의 출력 첫 줄 = `그룹 <group>` | 테스트 | `test_f_pl_17_ac11_*` |

## 6. QA 시나리오

QA가 따로 쓴다(`F-PL-17-qa.md`).

## 7. 설계 미정

없음. 정한 것(사용자 결정 2026-11-28 질문 창):

| 항목 | 결정 | 문구 |
| --- | --- | --- |
| 실제로 연결할 PM 인스턴스 | 이번 AC는 로컬 fork(`e744956`)로만 잰다. 현우의 `[plan] pm_url`·`pm_project_id` 값은 PM 운영 반영 뒤 정한다(기록의 할 일). 이번 문서 MR은 두 키를 비워 두거나 넣지 않는다 | "운영 반영 뒤 (Recommended)" |
| PM 로그인 계정 | 연결 쓰기 전용 별도 계정. 사용자가 계정을 만들어 키체인에 넣고 항목 이름만 `user.toml` `pm_login_item`에 적는다(리뷰 r2 H11로 사용자 이름은 같은 파일 `pm_login_user`에 값으로 적음. `-w`는 비밀번호만 내므로). 마스터는 값을 보지 않는다(3.5대로 그 명령에만 줌) | "별도 계정 (Recommended)" |

## 8. 작성자가 정한 것

쌍은 `pm_milestone_id`를 계획 파일에 적어 정함(이름 대조 없음), 연결 행이 있으면 쓰지 않음(만들기만, 기능 그룹은 늘 `null`로 만들고 사람이 고름), 연결 지우기 없음, 기다리기 60초 간격·15분 상한, 409 한 번 다시, 키체인 항목 이름·사용자 이름은 개인 설정(비밀번호만 키체인), 3xx는 따르지 않음, PATCH 직전 bootstrap 다시 읽기, bootstrap 형식이 다르면 멈춤.

연결 행이 있으면 도구는 쓰지 않으므로(리뷰 r3 K8, 마스터 결정) 사람이 고른 마일스톤·기능 그룹을 덮는 경로는 없다. 남는 창은 PATCH 직전 다시 읽기에서 행이 없었는데 PATCH까지의 짧은 사이에 사람이 같은 워크 패키지의 행을 막 만든 경우뿐이고, 그때 만들기 PATCH가 그 행을 계획 마일스톤·`null` 기능 그룹으로 바꿀 수 있다. PM API에 "없을 때만 만들기" 조건부 쓰기가 없고(409는 `task_id`가 다를 때만이라 같은 워크 패키지의 새 행을 막지 못함) 이번 범위는 로컬 fork 단일 사용자라 **감수한다(사용자 2026-11-28 "감수 (Recommended)", 리뷰 r4 C17)**. 운영 PM 반영 전에 다시 보고, 여러 사람이 쓰게 되면 PM 쪽 조건부 쓰기를 별도로 정한다.

원격 PM 허용은 이번 마일스톤에 두지 않는다(리뷰 r1 C2·I5, 마스터 결정). 운영 반영 뒤 원격 주소를 쓰려면 허용 수단(설정 키·주소 목록 등)을 별도 결정으로 정하고 이 절과 3.6·AC8을 고친다. `AUTH_MODE=off`·`local` PM 지원도 같은 때 다시 본다.
