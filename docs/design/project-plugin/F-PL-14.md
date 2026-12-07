# F-PL-14 계획 파일과 계획 스킬 (만들기·갱신·워크 패키지 분리)

- 상태: `draft`
- 작성: 2026-11-28, 1단계 설계 작성자(Opus 5.5, 마일스톤 `planning-layer`) / 리뷰: 반론자·테크 리드·QA·인프라 (사용자 결정 2026-11-28) / 갱신: 2026-11-28 (1단계 리뷰 r1 반영: 초안·확정 검사, 계획 도구 공통 절을 F-PL-16에서 옮김, AC8·AC9 더함. 리뷰 r2 반영: 열린 항목 대상 줄, 분리 기록 판 줄·새 기록 대조, `pm_login_user`. 리뷰 r3 반영: `칸 project.`·`열린 항목 질문 바뀜` 줄, `dropped` 지우기 금지·`split_version` = 그 판. r4: 납품 바뀐 slug는 서랍 수정을 할 일에, `dropped` 바꿈 금지)
- 깊이: 깊음
- 개념: K3(상태: 계획 파일), K1(결정 지점: 분리 검토·컨펌)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청이라 과제 정의서에 넣지 않음 (요청서 R1·R3·R7·R10·R12 대응)
- 읽는 계약: [계획 파일](../../contracts/plan.md) 전체, [schedule](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/contracts/schedule.md) format 1
- 변경 예상 지점: CP-20, CP-23
- ADR: [ADR-016](../../adr/ADR-016-project-plugin-planning-layer.md) 결정 1·3·4·7
- 근거: [0단계 리포트](../../meetings/2026-11-28-planning-layer/report.md) 착수안 ①·③, [계획 변경 리포트](../../meetings/2026-11-28-project-layer/report.md) 결론 1·범위 나누기 ①

## 1. 목적

사용자가 마스터 플랜을 말하면 마스터가 계획 파일 한 판을 만들고, 날짜가 바뀌거나 마일스톤이 더해지·빠지면 지난 판과의 **변경 목록**을 먼저 보여 컨펌받은 뒤 다음 판을 문서 MR로 올린다. 프로젝트 마일스톤 구간을 워크 패키지로 나눌 때는 단계 고르기 규칙대로 검토하고 그 기록을 계획 파일 행에 잇는다. 틀리면(판 이력 누락, 변경 목록에서 빠진 행, 없는 마일스톤을 가리키는 워크 패키지) 뒤 WBS·GitLab·PM이 그럴듯하게 어긋나므로 깊음이다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 마스터 플랜 | 대화(덩어리·날짜·확정/가정), 사용자가 주는 문서 | 사용자 |
| 입력 | 지금 판 | 계획 파일, 기본 branch | 과제 설정 `[plan] file` |
| 출력 | 다음 판 | 계획 파일([계약](../../contracts/plan.md)) | 문서 저장소 MR |
| 출력 | 검사 결과 | `plan.py check [--draft]` 표준 출력 줄 `<키>: <사유>`, exit 0/1/2 | 계획 도구 |
| 출력 | 변경 목록 | `plan.py diff` 표준 출력(3.3) | 계획 도구 |
| 출력 | 분리 검토 기록 | `[docs] meetings`/`<YYYY-MM-DD>-split-<마일스톤 id 소문자>/` 요약 | 마스터 |
| 출력 | 규칙·스킬·견본 | `project/milestone/plan.md`(규칙 원본), `project/skills/plan/SKILL.md`(입구, 링크만), `project/milestone/templates/plan.toml`(합성 견본) | 구현 |
| 출력 | 설정 견본 키 | `project/templates/project.toml`에 `[plan]` 표와 `file`·`pm_url`·`pm_project_id`·`test_group`(주석: 도구는 읽지 않음, 시험 설정을 만들 때 사람이 봄, [F-PL-16](F-PL-16.md) 3.5), `project/templates/user.toml`에 `pm_login_item`·`pm_login_user`([F-PL-17](F-PL-17.md) 3.5). 값은 견본 `<…>` | 구현 |
| 설정 | 과제 설정 키 | `[plan] file`(workspace 기준 경로, hyunwoo `docs/schedule.toml`, 3.6) | `project.toml` |

### 새 수단 3문

[ADR-016](../../adr/ADR-016-project-plugin-planning-layer.md) 3문 표의 첫 세 행이 원본이다.

## 3. 동작

### 3.1 흐름

```mermaid
flowchart TD
  U[사용자: 마스터 플랜 / 갱신 요청] --> D[마스터: 다음 판 초안]
  D --> C{plan.py check --draft --base 지금 판}
  C -->|exit 1·2| D
  C -->|exit 0| L[plan.py diff 지금 판 다음 판 → 변경 목록]
  L --> K{사용자 컨펌}
  K -->|고침| D
  K -->|컨펌| F[history 마지막 행 confirm에 컨펌 문구]
  F --> FC{plan.py check --base 지금 판 · 확정}
  FC -->|exit 1·2| D
  FC -->|exit 0| M[커밋 → 문서 MR]
  M --> G[사람 merge]
  G --> W[WBS 새 파일 F-PL-15]
  G --> S{워크 패키지 분리가 필요한 구간?}
  S -->|예| R[분리 검토 3.4 → 행·split_review → 다음 판]
  S -->|아니오| A[GitLab 반영 안 F-PL-16 → PM 연결 F-PL-17]
  R --> A
```

- 처음 만들 때는 `--base` 없이 검사하고 변경 목록은 "판 0 → 1"과 모든 행의 `더함` 줄이다.
- 초안은 `confirm`이 없는 채로 **초안 검사**(`--draft`)와 변경 목록까지 간다(컨펌 문구를 미리 받거나 임시 문구를 넣지 않는다). 컨펌 전에는 계획 파일을 커밋하지 않는다. 컨펌 문구는 그 판 `history` 마지막 행 `confirm`에 글자 그대로 넣고 **확정 검사**(`--draft` 없음)가 exit 0일 때만 커밋한다([계약](../../contracts/plan.md) 3절).
- merge 뒤 할 일 목록을 사용자에게 보인다: WBS 새 판, GitLab 반영 안, PM 연결, project-management 손 마일스톤 날짜 고칠 것(`pm_milestone_id`가 있고 유효 날짜가 바뀐 마일스톤 id 목록. 손 마일스톤 날짜는 사람이 고친다, D2), PM 서랍에서 연결 고칠 것(`워크 패키지 납품` 줄이 나온 slug 목록. 이미 연결 행이 있으면 `pm-link`는 `다름 <slug> 손 연결 유지`만 내고 쓰지 않으므로 사람이 서랍에서 새 납품 마일스톤으로 고친다, [F-PL-17](F-PL-17.md) 3.2).

### 3.2 검사 (`plan.py check <파일> [--base <직전 판 파일>] [--draft]`)

- [계약](../../contracts/plan.md) 3절 규칙 전부. `--draft`는 마지막 `history` 행의 `confirm`만 요구하지 않는다(초안 검사). 바깥에 쓰는 하위 명령(F-PL-16·17·18)은 늘 확정 검사를 쓴다.
- format 1 규칙의 사유 글자는 project-flow 파서(`FormatError`)와 같고, 거부 여부도 같아야 한다(AC9). 계획 도구는 오류를 모두 보이고 project-flow는 첫 하나만 보이는 차이는 둔다(계약 3절).
- 출력: 오류마다 한 줄 `<키>: <사유>`, 줄 순서는 파일 안 행 순서. `--base`·`diff`의 직전 판 파일 오류는 앞에 `<그 파일 경로>: `를 붙인다(4단계 결정). 오류가 없으면 `계획 파일 판 <version>: 이상 없음` 한 줄.
- exit: 0 이상 없음, 1 규칙 위반만, 2 형식 오류가 하나라도(파일 없음·TOML 문법·`format`·`plan_format`·모르는 키·크기).

### 3.3 변경 목록 (`plan.py diff <직전 판> <다음 판>`)

- 행 키로 짝짓는다(순서만 바뀐 것은 줄 없음). 출력은 아래 순서이고, 같은 종류 안에서는 다음 판의 행 순서(뺀 행은 직전 판 순서)다. 같은 입력이면 출력 바이트가 같다.

| 순서 | 줄 형식 |
| --- | --- |
| 1 | `판 <직전 version> → <다음 version>` |
| 2 | `마일스톤 더함 <id> <name> <유효 날짜> <status>` / `외부 일정 더함 <id> <name> <유효 날짜>` |
| 3 | `마일스톤 뺌 <id> (걸린 워크 패키지: <slug>, … 또는 없음)` / `외부 일정 뺌 <id>` |
| 4 | `마일스톤 날짜 <id> <직전 유효> → <다음 유효>` (외부 일정은 `외부 일정 날짜`) |
| 5 | `워크 패키지 더함 <slug> <start>~<due> <milestone>` |
| 6 | `워크 패키지 날짜 <slug> <start>~<due> → <start>~<due>` |
| 7 | `워크 패키지 납품 <slug> <직전 milestone> → <다음 milestone>` |
| 8 | `워크 패키지 뺌 <slug> <dropped>` (`dropped`가 새로 생김) |
| 9 | `공통 구간 더함|뺌|바뀜 <id>` |
| 10 | `열린 항목 더함 <id> <kind> <question>` / `열린 항목 닫음 <id>` / `열린 항목 <id> 대상 <직전 rows> → <다음 rows>`(같은 `id`의 `rows`만 바뀜. rows는 `, `로 이은 글자, 빈 배열은 `계획 전체`. 받아 쓰기 조건 3·5([F-PL-18](F-PL-18.md))가 바뀌므로 컨펌 목록에 보인다. `open.id`는 행 키가 아니라 `changed`에는 넣지 않음, 계약 3절) / `열린 항목 <id> 질문 바뀜 <직전 question> → <다음 question>`(같은 `id`의 `question`만 바뀜) |
| 11 | `칸 <행 키>.<칸> <직전 값> → <다음 값>` (위에 없는 칸, 값이 없으면 `-`) / `칸 project.<칸> <직전 값> → <다음 값>`(`[project]` 표 `start`·`end`·`kickoff`·`name` 등. 행 키가 아니라 `changed`에는 넣지 않음) |

- 마일스톤 날짜가 바뀌면 그 마일스톤을 기준으로 하는 공통 구간 id를 `마일스톤 날짜` 줄 끝에 `(공통 구간: <id>, …)`로 붙인다.
- exit: 0 출력함, 2 두 파일 중 하나라도 검사 exit 2.

### 3.4 워크 패키지 분리 (규칙 원본 `milestone/plan.md`)

- 대상: 계획 파일에서 워크 패키지가 없는 프로젝트 마일스톤 구간, 또는 사용자가 다시 나누라고 한 구간.
- 마스터가 분리 안(워크 패키지 행: slug·이름·기간·납품 마일스톤·산출물 코드)을 만들고 검토 단계를 [단계 고르기](../../../council/README.md#단계-고르기)대로 고른다. 규칙 원본(`milestone/plan.md`)에는 아래 네 조건을 **한 줄에 하나씩**, 그 줄에 단계 표기 하나만 둔다(AC5가 줄 단위로 대조):
  - 열린 새 결정이 있으면 L3
  - 사용자가 확정한 분리 안이면 L2
  - 범위·순서·기간만 나누면 L1
  - 사용자가 "회의 해"라고 하면 L3
- 고른 단계와 이유를 한 줄로 밝힌다.
- L3 인원은 마스터 제외 4명: 반론자·테크 리드·기획 + 그 구간의 쟁점 역할 1명(구현이면 BE·FE, 도메인이면 도메인 전문가). 5명 이상은 지금 규칙대로 사전 확인. 새 역할은 만들지 않는다.
- 검토 요약은 분리 검토 기록 폴더에 남긴다. 기록에는 줄 `판 <split_version>`(그 분리를 반영할 판 번호, 줄 전체), 줄 `워크 패키지: <slug>, …`(그 분리로 정한 slug 전부)와 검토한 질문 목록(번호·질문·결론)이 있다([F-PL-18](F-PL-18.md) 조건 2가 이 두 줄을 대조). 결론이 안 난 것은 계획 파일 `[[open]]` 행(`kind` 결정·확인)으로 옮긴다.
- 컨펌 뒤 워크 패키지 행에 `split_review`(기록 경로)·`split_version`(그 판 번호)을 넣어 3.1대로 다음 판을 올린다. 같은 워크 패키지를 다시 나누면 새 기록 폴더를 만들고 `split_review`·`split_version`을 함께 바꾼다(판 번호만 바꾸면 `check --base` exit 1, 계약 3절).
- **같은 질문을 두 번 안 연다.** 분리 기록에서 결론 난 질문은 0단계에서 다시 열지 않는다. 분리 때 안 보이던 새 결정만 그 질문만 다시 연다([F-PL-18](F-PL-18.md)).
- 미리 GitLab에 만드는 범위는 다음 프로젝트 마일스톤까지다([F-PL-16](F-PL-16.md) 3.2). 그 뒤 구간은 분리하지 않아도 되고, 분리해도 계획 파일 행으로만 둔다.

### 3.5 스킬과 분량

- `plan`은 0~9 밖의 사용자 호출 스킬이다("계획 만들어", "계획 갱신", "워크 패키지 나눠", "/project:plan"). 입구 스킬 본문 ≤ 1,000자, 절차 원본은 `milestone/plan.md` 하나이고 스킬은 링크만 둔다(I1).
- 계획 스킬은 원장·기록을 만들지 않는다. GitLab 쓰기는 [F-PL-16](F-PL-16.md)·[F-PL-17](F-PL-17.md) 순서에서만 한다.

### 3.6 계획 도구 공통 (설정·경로·GitLab 호출, F-PL-15~18도 같음)

- 과제 설정: `--config <project.toml>`, 없으면 [작업 헌법](../../../AGENTS.md) 시작 순서(지금 폴더 저장소의 `git config project.config`, 없으면 `../docs/project.toml`). 못 찾으면 exit 2 `과제 설정 없음`. `[plan] file`이 없으면 exit 2 `계획 파일 설정 없음`.
- 문서 저장소 = 그 설정 파일이 든 git 저장소(`git rev-parse --show-toplevel`). `[plan] file`·`[docs]` 경로는 workspace 기준(`docs/schedule.toml`)이므로 첫 경로 조각(문서 저장소 폴더)을 빼고 문서 저장소 안 경로로 읽는다.
- 대상: 호스트 `[git] host`, 그룹 `[git] group`, 원장 저장소 `<group>/<[git] ledger_repo>`(기본 branch도 이 저장소에서 받음). GitLab을 읽는 하위 명령의 출력 첫 줄은 `그룹 <group>`이다.
- GitLab 요청은 모두 `glab api --hostname <host> [-X <메서드>] <경로> [-f …]`로 보내고, 목록 GET은 `--paginate`로 모든 쪽을 받는다(F-PL-16 4절). 실행 파일은 환경 변수 `PLAN_GLAB`(기본 `glab`)로 바꿀 수 있다. 테스트는 요청(메서드·경로·본문·`GITLAB_TOKEN` 유무)을 기록하고 합성 JSON을 내는 가짜 glab을 둔다(형식 출처는 F-PL-16 2절 출력 줄).
- 이 절이 원본이다. F-PL-16 3.0, F-PL-17·18은 이 절을 가리킨다.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 과제 설정에 `[plan] file` 없음 | 계획 도구 exit 2 `계획 파일 설정 없음`, 스킬은 키를 더하자고 사용자에게 묻는다 |
| 지금 판이 없음(처음) | `--base` 없이 검사, 변경 목록 판 0 → 1 |
| 마일스톤을 뺐는데 워크 패키지가 그 마일스톤을 가리킴 | 검사 exit 1. 다른 마일스톤에 다시 잇거나 `dropped`를 넣는 안을 사용자에게 보인다 |
| 워크 패키지 납품 마일스톤이 당겨져 `due`가 마일스톤 뒤가 됨 | 검사 exit 1. 행 날짜를 고치는 안을 보인다 |
| 컨펌 문구 없음 | 초안 검사(`--draft`)는 통과, 확정 검사는 exit 1 `history[<v>].confirm: 없음` → 커밋하지 않음 |
| 워크 패키지에 `dropped`를 넣음 | 그 행은 납품 마일스톤 대조(있는 id, `due ≤` 유효 날짜)에서 빠진다(계약 3절). 그래서 뺀 마일스톤을 가리켜도 exit 0 |
| 지금 판이 기본 branch에 없고 열린 계획 MR이 있음 | 새 판을 만들지 않고 그 MR을 먼저 merge하거나 닫자고 묻는다 |

## 5. 완료 조건 (원본)

`<head>` = `project` 구현 branch head, `<base>` = `345b6ed`. 합성 계획 파일 A(산출물 코드·공통 구간·열린 항목 있음, 마일스톤 3·외부 일정 2·워크 패키지 4)와 B(산출물 코드·공통 구간 없음, 마일스톤 2·워크 패키지 3, 이름·id가 A와 겹치지 않음)는 `tools/plan/tests/fixtures/`에 둔다. 값은 모두 합성이다.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-14-AC1` | 검사 통과·project-flow 호환 (CP-20) | A·B에 `plan.py check` exit 0, 출력 `계획 파일 판 <n>: 이상 없음` 1줄. 같은 두 파일을 project-flow `project_flow.schedule.parse`(project-flow `dev` head)가 예외 없이 받고 돌려준 상위 일정 수 = 파일의 `phases` 행 수 | 테스트 + 구동 측정 | `test_f_pl_14_ac1_*`; 6단계: `cd project-flow/server && uv run python -c "from project_flow.schedule import parse; import sys; print(len(parse(open(sys.argv[1],'rb').read())['phases']))" <A>` (`parse`는 `FormatError`를 내거나 `{"project", "phases"}`를 돌려준다, project-flow `a86669b` `server/src/project_flow/schedule.py` 98행) |
| `F-PL-14-AC2` | 규칙 위반 | A를 하나씩 고친 사례마다 exit와 줄이 같다: slug 겹침 → 1 `work_packages[<slug>].slug: 겹침`, slug 형식 → 1, 워크 패키지 `milestone`이 외부 일정 id → 1, `start > due` → 1, `due`가 마일스톤 유효 날짜 뒤 → 1 `…due 마일스톤 뒤`, 공통 구간이 없는 마일스톤 → 1, `open.rows`에 없는 키 → 1, `phases` `id` 없음 → 1, 외부 일정에 `pm_milestone_id` → 1, `split_review`만 있음 → 1, `dropped` 있는 워크 패키지의 `milestone`이 없는 id이거나 `due`가 마일스톤 뒤 → 0(대조 제외), 같은 사례에서 `dropped`를 뺌 → 1, `plan_format` 없음 → 2 `plan_format: 없음`, `plan_format = 2` → 2, 모르는 키 → 2, 64KiB 넘음 → 2 `파일 크기`, 위반 셋을 한 파일에 → 줄 3개(파일 행 순서) | 테스트 | `test_f_pl_14_ac2_*` |
| `F-PL-14-AC3` | 직전 판 비교 | A를 base로 한 다음 판들: 마일스톤 하나의 `adjusted`와 워크 패키지 하나의 `due`를 바꾸고 `history.changed = [그 마일스톤 id, 그 slug]` → 0. 그 slug를 뺌 → 1, 칸이 안 바뀐 행(그 마일스톤을 기준으로 하는 공통 구간 id)을 더 적음 → 1(계약 3절: 그 행 자신의 칸이 다른 행만), `version` +2 → 1, 워크 패키지 행 삭제 → 1 `work_packages[<slug>]: 행 삭제 금지`, 행 순서만 바꾸고 `changed = []` → 0, 열린 항목 하나를 지우고 `changed = []` → 0, 같은 사례에 그 `open.id`를 `changed`에 넣음 → 1, 직전 판 `history` 행 하나의 `changed`를 고침 → 1 `history[<v>]: 지난 판 이력 바뀜`, 직전 판 `history` 행 하나를 지움 → 1, 분리 기록이 있던 워크 패키지의 `due`와 `split_version`(= 그 판 `version`)만 올림(`split_review` 그대로, `changed`에 그 slug) → 1, 오류 줄은 `work_packages[<slug>].split_review 새 기록 없음` 하나, 같은 사례에서 `split_review`도 새 경로로 바꿈 → 0, `split_version`을 그 판 `version`보다 작게 새로 넣음 → 1 `work_packages[<slug>].split_version 판 아님`, 직전 판에 있던 `dropped`를 지움 → 1 `work_packages[<slug>].dropped 지울 수 없음`, 그 `dropped` 날짜만 바꿈 → 1 `work_packages[<slug>].dropped 바꿀 수 없음` | 테스트 | `test_f_pl_14_ac3_*` |
| `F-PL-14-AC4` | 변경 목록 | A → A′(마일스톤 하나 날짜 이동·하나 더함·하나 뺌(걸린 워크 패키지 1)·워크 패키지 날짜 변경·더함·`dropped`·열린 항목 닫음·이름 칸 변경)의 출력이 테스트에 적은 기대 줄과 글자·순서까지 같다(3.3 표 11종 중 해당 줄). 같은 명령 두 번의 출력 바이트가 같다. B → B′(날짜만)는 `판` 줄 + `마일스톤 날짜` 줄뿐이고 `공통 구간` 글자 0. A의 열린 항목 하나의 `rows`만 `[<slug a>]`에서 `[<slug b>]`로 바꾼 사본(`changed = []`) → `판` 줄 + `열린 항목 <id> 대상 <slug a> → <slug b>` 한 줄뿐(`칸` 줄 0), 같은 사본의 `check --base A` exit 0. `project.end`만 늘린 사본(`changed = []`) → `판` 줄 + `칸 project.end <a> → <b>` 한 줄, 열린 항목 하나의 `question`만 바꾼 사본(`changed = []`) → `판` 줄 + `열린 항목 <id> 질문 바뀜 <a> → <b>` 한 줄, 둘 다 `check --base A` exit 0 | 테스트 | `test_f_pl_14_ac4_*` |
| `F-PL-14-AC5` | 분리 규칙·같은 질문 문장 (CP-23) | `milestone/plan.md`에서 네 조건 글자가 든 줄마다 그 줄의 단계 표기(`L1`·`L2`·`L3`) 집합이 정확히 하나이고 대응이 맞다: `열린 새 결정` → `L3`, `확정한 분리 안` → `L2`, `범위·순서·기간` → `L1`, `회의 해` → `L3`(대조: 두 조건의 단계를 맞바꾼 사본은 같은 셈에서 어긋남), `같은 질문을 두 번 안 연다`·`4명`·`split_review` 각 1 이상. `project/` 전체에 `회의를 두 번 안 연다` 0. `skills/plan/SKILL.md`에 `milestone/plan.md` 링크가 정확히 1(I1, 원본 하나), 본문 ≤ 1,000자. 수 기준은 `grep -c`(줄 수) | QA 시나리오 | `git -C project grep -c -F '<글자>' <head> -- <파일>`, 줄마다 `grep -oE 'L[1-3]'`, `wc -m` |
| `F-PL-14-AC6` | 분량 예산·구조 문장 | `<head>`에서 `python3 harness/checks/stage_read.py --root .` exit 0. `STRUCTURE.md`의 I7 행에 `계획 파일`·`원장`·`plan.py check`(잴 방법 칸), K3 행에 `계획 파일`, 층 블록의 `L2 ` 줄에 `계획 스킬` 각 1 이상. `<base>`에서 I7 행 `계획 파일` 0, `L2 ` 줄 `계획 스킬` 0(대조) | QA 시나리오 | `stage_read.py`, `grep -n '^| I7\|^| K3\|^L2 ' STRUCTURE.md` |
| `F-PL-14-AC7` | 견본은 합성·과제 값 없음 | `milestone/templates/plan.toml`이 `plan.py check` exit 0. `templates/project.toml`에 `[plan]`·`file =`·`pm_url =`·`pm_project_id =`·`test_group =`, `templates/user.toml`에 `pm_login_item =`·`pm_login_user =` 각 1 이상(2절 견본 키). `project/` 전체에 `git grep -n '감리\|TD[0-9]\|AD[0-9]' <head> -- .` 0줄. 대조: 같은 명령을 문서 저장소 head에 돌리면 1줄 이상 | QA 시나리오 | 명령 그대로 |
| `F-PL-14-AC8` | 초안 검사 → 변경 목록 → 확정 검사 순서 | A를 base로 한 다음 판 초안(마지막 `history` 행에 `confirm` 없음): `check --draft --base A` exit 0, 같은 파일 `diff A <초안>` exit 0이고 변경 줄이 있음, `check --base A`(확정) exit 1과 `history[<v>].confirm: 없음` 한 줄. 같은 초안에 `confirm = "합성 컨펌"`을 넣으면 확정 검사 exit 0. 마지막 행이 아닌 행의 `confirm`이 없으면 `--draft`도 exit 1 | 테스트 | `test_f_pl_14_ac8_*` |
| `F-PL-14-AC9` | format 1 위반 거부가 project-flow와 같음 (CP-20) | 계획 키가 든 합성 파일에 [F-PF-03](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/77de2b0/design/project-flow/F-PF-03.md) S-bad ①~⑬ 꼴 위반(① `format = 2` ② `project.start` 없음 ③ 따옴표 없는 날짜 ④ kickoff 범위 밖 ⑤ `phases[2].planned` 없음 ⑥ TOML 문법 ⑦ 70KiB ⑧ end < start ⑨ 없는 날짜 ⑩ `name = ""` ⑪ ①+② ⑫ `format = "1"` ⑬ `phases`가 표 하나)을 하나씩 넣은 13개 파일마다 `plan.py check` exit 2이고 project-flow `parse`가 `FormatError`를 낸다. 대조: 위반 없는 원본은 `check` exit 0, `parse` 통과(AC1) | 테스트 + 구동 측정 | `test_f_pl_14_ac9_*`(검사 쪽); 6단계: 같은 13개 파일을 AC1 명령의 `parse`에 넣어 13개 모두 예외. 작성자 확인: F-PL-14-qa B11 꼴 13개 파일에 project-flow `a86669b`(`dev`) `parse`가 순서대로 `FormatError` `형식 버전 2`·`project.start 없음`·`project.end 날짜 형식`·`project.kickoff 범위`·`phases[2].planned 없음`·`TOML 문법`·`파일 크기`·`project.end 범위`·`project.start 날짜 형식`·`phases[1].name 값`·`형식 버전 2`·`format 형식`·`phases 형식`(2026-11-28, `uv run --offline`) |

## 6. QA 시나리오

QA가 따로 쓴다(`F-PL-14-qa.md`).

## 7. 설계 미정

없음. 정한 것(사용자 결정 2026-11-28 질문 창):

| 항목 | 결정 | 문구 |
| --- | --- | --- |
| 현우 계획 파일 첫 판 시점 | 이번 마일스톤은 합성 입력(A·B)으로만 시험한다. 현우 `schedule.toml`에 계획 키를 더하는 첫 판은 새 마스터 플랜 확정 뒤 계획 스킬로 만든다(기록의 할 일). 그래서 F-PL-14-AC1은 합성 파일로만 재고, 이번 문서 MR은 `schedule.toml`을 고치지 않는다 | "새 마스터 플랜 뒤 (Recommended)" |

## 8. 작성자가 정한 것

계획 파일 = 기존 `schedule.toml`에 키를 더함(ADR-016 결정 3), `plan_format`을 따로 둠, 고정 행 키 형식, 워크 패키지 행은 빼지 않고 `dropped`, `due ≤` 납품 마일스톤 유효 날짜를 규칙 위반으로 봄(`dropped` 행은 뺌), 분리 기록 폴더 이름 `<날짜>-split-<마일스톤 id 소문자>`, 도구 하나(`plan.py`)에 하위 명령, 초안·확정 검사를 `--draft` 하나로 가름, `history` 덧붙이기만(지난 행 바꾸면 exit 1, 앞 행 자르기 없음), 계획 도구 공통 절(3.6)을 이 기능에 둠(먼저 구현되므로).

남는 것(리뷰 r2 T9, 기록만): 끝난 워크 패키지(GitLab 마일스톤 닫힘·당김)도 `dropped`가 없으면 납품 마일스톤 대조(있는 id, `due ≤` 유효 날짜)를 받는다. 계획 파일에는 완료 상태가 없으므로(완료는 GitLab·원장의 사실) 이번에는 면제하지 않는다. 그래서 납품 마일스톤을 빼거나 당기면 끝난 행도 계획 파일에서 고쳐야 한다(`changed`에 그 slug. PM 연결은 `pm-link`가 다시 잇지 않고 `다름 <slug> 손 연결 유지`만 내므로 할 일 목록대로 사람이 서랍에서 고침). GitLab·원장으로는 번지지 않는다([F-PL-16](F-PL-16.md) 3.3 행 11 `끝남`, 쓰기 0).
