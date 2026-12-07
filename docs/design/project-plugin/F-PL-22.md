# F-PL-22 원장 쓰기 전 검사·문서 MR 시점 확인

- 상태: `draft`
- 작성: 2026-11-30, 1단계 설계 작성자(Opus 5.5, 워크 패키지 `plugin-0-9-0`) / 리뷰: (1단계 리뷰어 — 마스터가 정함)
- 깊이: 깊음
- 개념: K3(원장 형식), K4(Draft 게이트)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청이라 과제 정의서에 넣지 않음 (요청서 R6 대응)
- 읽는 계약: 원장 형식 2(원장 템플릿 스키마 블록, [ADR-008](../../adr/ADR-008-project-plugin-glab-read-and-ledger-format.md)), GitLab MR·issue GET
- 변경 예상 지점: CP-8(게이트 입력), CP-9(GitLab 읽기: 문서 저장소 MR 목록, 스냅숏 판 2 — 3.6), CP-12(그대로: 형식 번호 안 올림, 원장 줄을 새로 읽지 않음)
- ADR: 없음 (원장 형식 2 그대로)
- 근거: project#43 1·2(사본 `l2-src/project-43.md`), `.runs/plugin-feedback.md` 132~135행(project-flow-m4), 147~148행(pm-gitlab-plugin), pm-kanban-milestones 회고 ①②, planning-layer 회고 ②, [L2 리포트](../../meetings/2026-11-30-plugin-0-9-0/report.md) 지적 G("#43 완료 조건이 사라지지 않게")

이 명세가 묶는 항목: #43-1 = PK① = M4-cell(3.1), PK②(3.2), #43-2 = PL②(3.3), M4-cfg + PG-cwd(3.4), M4-absorb(3.5).

## 1. 목적

원장 칸 형식 실수(head 백틱, 상태 `진행`, MR `project-flow!8`)가 세 워크 패키지에서 반복됐고 7단계 Draft 게이트 첫 실행에서야 잡혔다. 문서 MR 시점 어김도 네 번이다. 원장을 쓸 때마다 오프라인으로 칸을 검사하고, 게이트가 문서 MR 둘을 보게 한다. 형식이 틀린 원장은 project-flow 단계 보드에서 `미확인`으로 보이는데 원인을 알기 어렵고, 문서 MR 누락은 merge 순서가 깨진 뒤에야 보여 깊음이다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 원장 본문 파일 | PUT하려는 본문(Markdown) | 마스터 |
| 입력 | 저장소 issue 본문 파일(선택) | 완료 조건 표가 있는 issue 본문 | 마스터가 GET해 저장 |
| 입력 | 문서 저장소 MR 목록 | `projects/<문서 저장소>/merge_requests?milestone=<slug>&state=all` | GitLab GET(게이트 받기) |
| 출력 | 오프라인 검사 | `draft_gate.py --ledger-file <파일> [--issue <파일>]...` stdout, exit 0/1/2 | 하네스 |
| 출력 | 게이트 새 조건 | G14·G15 줄 | 하네스 |
| 출력 | 설정 오류 줄 | 3.4 | 하네스 공통(`_config.py`) |
| 출력 | 규칙 | 원장 템플릿 머리 주석, `milestone/README.md` 원장 쓰기 줄, `stages/2-ledger.md`, `draft-gate.md`, `deliverables.md`(Draft 두 문장, 두 번째 문서 issue·MR 라벨 `deliverables`), `rules/git-workflow.md` 1절 라벨 줄 | 구현 |

## 3. 동작

### 3.1 원장 쓰기 전 오프라인 검사 (#43-1)

- `draft_gate.py --ledger-file <본문 파일>`: glab·git을 부르지 않는다. 과제 설정도 읽지 않는다(원장 저장소 경로가 필요 없음).
- 검사: 지금 게이트가 원장 본문에 하는 것 중 MR·issue 없이 할 수 있는 것 전부 — 형식 줄(`원장 형식: <n>`이 HTML 주석 밖 첫 줄, 다음 줄 `갱신: `), 그 번호의 스키마 블록(검사 ID `원장 스키마`): `## 일감` 표 열·유형·상태·MR 칸 값, `### MR별 판정 head` 관계 값과 head 40자(백틱 없음), `## AC 판정 표 (정본)` 열·판정 값·head 칸(40자, `, ` 이음), 필수 절. 그리고 `통과` 행 증거 칸(G7).
- 같은 원장 본문이면 오프라인 검사가 내는 `원장 스키마`·형식 줄과 G7 줄은 게이트(`--from-snapshot`)가 그 원장에 내는 줄과 글자 그대로 같다(검사 함수를 하나로 둠).
- exit: 0 = 맞음, 2 = 형식 오류(지금 게이트처럼 원장 형식 오류는 2), 1 = 형식은 맞고 G7 또는 3.2 조건이 어긋남. 둘 다 있으면 2.
- **언제:** 마스터가 원장 본문을 PUT하기 전마다(0단계 생성, 2단계 채우기, 단계 진행마다). 원장 쓰기 규칙(기준 판에서 이 글자는 원장 템플릿 `milestone/templates/milestone-ledger.md` 머리 주석의 한 줄 "쓰기 직전에 본문을 다시 받아 … 쓴 뒤 다시 받아 … 대조"에만 있음, README에는 없음 — 확인 2026-11-30 `git show c6dcf0a`)의 그 줄 "쓰기 직전" 다음에 이 검사 exit 0을 넣는다. exit ≠ 0이면 PUT하지 않고 고친다.
- **템플릿:** 머리 주석의 head 칸 설명에 "40자, 백틱 없이"를 넣고, 상태·MR 칸 설명에 "값 목록 밖 낱말(예: `진행`)·저장소 이름 붙은 MR(예: `<저장소>!8`)은 형식 오류"를 넣는다. 스키마 블록 값은 바꾸지 않는다(형식 번호 그대로).

### 3.2 2단계 끝 스키마 검사 (PK②)

- 2단계 원장 완료 조건에 `draft_gate.py --ledger-file <원장> --issue <저장소 issue 파일>...` exit 0을 넣는다.
- `--issue`를 주면 더 본다: 각 issue 완료 조건 표의 AC ID가 원장 AC 판정 표에 행으로 있음(없으면 `AC 행 없음 <AC ID> (<issue 파일>)`, exit 1), 원장 일감 표 `저장소 issue` 칸에 그 issue가 있음(issue 파일 머리의 `<저장소>#<번호>`로 대조, 없으면 exit 1). issue 파일 형식이 틀리면 exit 2(`ac_ids.py --issue-only`와 같은 표 읽기).
- 2단계에서 판정 칸은 비어 있으므로 빈 판정은 오류가 아니다(지금 게이트도 빈 판정은 형식 오류가 아니라 조건 2).

### 3.3 문서 MR 시점 확인 (#43-2, G14·G15)

#43 완료 조건 그대로: "Draft 게이트가 원장의 문서 issue에 첫 문서 MR이 있는지, 두 번째 문서 MR이 구현 MR merge 전 Draft인지 봄".

- 받기 단계에서 구현 MR의 그룹 마일스톤 `<slug>`(게이트가 이미 받는 MR 응답의 `milestone.title`, 원장 제목 `[<slug>]`과 같음)로 문서 저장소 MR 목록을 GET해 스냅숏 `doc_mrs`에 넣는다(스냅숏 판 2, 3.6). 원장 본문의 다른 줄(계획 절 `링크:` 등)은 읽지 않는다 — 원장→게이트 계약은 `## 일감` 표와 스키마 블록 그대로(ADR-008, CP-12).
- **G14 첫 문서 MR:** 목록 중 라벨 `deliverables`가 **없고**, `state`가 `opened` 또는 `merged`이고, `created_at`이 G15가 찾은 두 번째 문서 MR의 `created_at` **이하**인 MR이 1개 이상. 없으면 exit 1 `첫 문서 MR 없음 (마일스톤 <slug>, 문서 저장소, 두 번째 문서 MR보다 먼저 만든 것) (G14)`. G15가 실패해 두 번째 문서 MR이 정해지지 않으면 G14는 `G14 판정 못 함 (G15 실패) (G14)` 한 줄로 exit 1. 근거: 세 번째 문서 MR은 8단계(구현 merge 뒤)에, 두 번째 문서 MR은 늦어도 4단계 시작에 만들므로 세 번째는 늘 두 번째보다 늦다. 첫 문서 MR은 두 번째와 같은 때나 그 앞에 만든다(실제 planning-layer: 첫 doc!60 03:35:53 ≤ 두 번째 !61 03:35:54 < 세 번째 !62 04:03:15, 5.1). 그래서 두 번째 문서 MR 시각 하나로 첫·세 번째가 갈리고, 원장 줄·제목 글자·구현 MR 시각에 기대지 않는다. 시각은 GitLab 서버 값. #43의 "원장의 문서 issue에 첫 문서 MR"은 "그 워크 패키지 마일스톤에 걸리고 두 번째 문서 MR보다 늦지 않게 만든 문서 MR"로 읽는다.
- **G15 두 번째 문서 MR:** 목록 중 라벨 `deliverables`인 MR이 정확히 1개이고 `state = opened`, `draft = true`. 없음·여럿·merged·closed·Draft 아님은 각각 exit 1 줄(`(G15)`).
- **라벨 규칙(이번에 더함):** 마스터가 4단계 시작 때 두 번째 문서 issue·MR을 만들 때 둘 다에 라벨 `docs`와 `deliverables`를 단다. 첫 문서 MR과 세 번째 문서 MR에는 `deliverables`를 달지 않는다. 원본은 `deliverables.md` "순서와 닫는 조건"(두 번째 문서 MR을 만드는 문장)이고, `rules/git-workflow.md` 1절 라벨 줄의 `deliverables` 설명에 "워크 패키지의 두 번째 문서 issue·MR"을 더한다. G15 실패 줄에는 `두 번째 문서 MR에 라벨 deliverables가 있는지 보세요`를 붙인다.
- **둘은 다른 MR:** G14는 라벨 `deliverables`가 없는 MR만, G15는 있는 MR만 세므로 한 MR이 둘을 함께 채우지 못한다. MR 하나만 있으면 G14나 G15 하나가 반드시 실패한다. 세 번째 문서 MR(라벨 없음, 두 번째보다 늦게 만듦)은 G14를 채우지 못한다.
- G14·G15는 게이트를 돌리는 때(7단계 끝, Draft 해제 직전)의 상태를 본다. 구현 MR은 그때 merge 전이다.
- 따라서 `deliverables.md` "순서와 닫는 조건"의 기준 판 문장 "덮는 구현 MR이 7단계를 통과하면 마스터가 판정 head로 산출물·인수인계서를 쓰고 리뷰를 끝낸 뒤 Draft를 푼다([Draft 게이트](draft-gate.md))"를 두 문장으로 바꾼다. 기준 판 문장은 어느 MR의 Draft인지 글자로 정하지 않아 두 가지로 읽혔다(구현 MR의 Draft / 두 번째 문서 MR의 Draft). 바꾼 뒤:
  - "덮는 구현 MR이 7단계를 통과하면 마스터가 판정 head로 산출물·인수인계서를 쓰고 리뷰를 끝낸다. **구현 MR의 Draft**는 [Draft 게이트](draft-gate.md) exit 0 뒤 마스터가 푼다."
  - "**두 번째 문서 MR의 Draft는** 덮는 구현 MR이 모두 merge된 뒤 마스터가 푼다."
  - 옛 글자 "리뷰를 끝낸 뒤 Draft를 푼다"는 `<head>` 그 절에 남기지 않는다.
- 문서 MR에 그룹 마일스톤이 안 걸려 있으면 목록에 없으므로 G14·G15가 실패한다(지금 규칙 "워크 패키지에 속한 MR은 같은 그룹 마일스톤"을 함께 잡음). 실패 줄에 `문서 MR에 마일스톤 <slug>가 걸렸는지 보세요`를 붙인다.
- 스냅숏 판 1을 `--from-snapshot`으로 다시 판정하면 G14·G15는 `G14·G15 판정 안 함 (스냅숏 판 1)` 한 줄을 내고 exit에 영향을 주지 않는다. 그 밖 줄은 지금과 같다.
- `--short-path`([F-PL-21](F-PL-21.md))에는 걸지 않는다.

### 3.4 과제 설정 못 찾음 메시지 (M4-cfg + PG-cwd)

설정을 찾는 곳은 `_config.config_path`(`git config project.config` → `<저장소 뿌리>/../docs/project.toml`) 그대로다. 찾는 방법은 바꾸지 않고 메시지만 가른다.

| 경우 | 메시지 (하네스 공통) |
| --- | --- |
| 설정 파일을 못 찾음 | `과제 설정을 찾지 못함 (찾아본 경로: <후보 1>, <후보 2>). 문서 저장소나 구현 저장소 안에서 돌리거나 git config project.config를 설정하세요` |
| 찾았는데 키가 비었음 | 지금 문장 + ` (설정 파일: <경로>)` (예: `project.toml \`[git] ledger_repo\`를 채우세요 … (설정 파일: <경로>)`) |
| 찾았는데 TOML 오류 | `과제 설정을 읽을 수 없음 (<경로>: <파서 메시지>)` |

- 적용: `draft_gate.py`(받기), `bundle.py`(workspace·보호 경로), `ac_ids.py`·`trace.py`·`pre_commit.py` 중 설정을 읽는 곳 모두. exit 코드는 스크립트마다 지금 값 그대로.
- 찾아본 경로는 실행마다 달라지므로 stderr로 찍는다(bundle·게이트 stdout 규칙 유지).

### 3.5 흡수한 기존 issue (M4-absorb)

- 2단계 규칙 한 줄: 기존 issue를 새 저장소 issue에 흡수하면 새 issue 본문 `## 실행`에 `흡수: <저장소 이름>#<번호>[, …]` 줄을 두고, MR `Closes`에는 새 issue만 넣는다. 흡수한 issue는 merge 뒤 마스터가 새 issue·MR 링크 댓글과 함께 닫는다.
- 게이트: MR이 닫는 issue에 완료 조건 표가 없어 exit 2를 낼 때 그 줄 뒤에 `흡수한 issue면 Closes에서 빼고 merge 뒤 닫습니다 (2단계)`를 붙인다. exit는 2 그대로.

### 3.6 스냅숏 판 2 (이 판의 두 기능이 함께 쓰는 형식, 원본은 여기)

| 키 | 원장 모드 | 짧은 경로 모드([F-PL-21](F-PL-21.md)) |
| --- | --- | --- |
| `snapshot_version` | `2` | `2` |
| `mode` | `"ledger"` | `"short-path"` |
| 판 1 키 `ledgers`·`related_mrs`·`issues`·`ancestry`·`calls` | 판 1과 같은 뜻 | `ledgers`는 빈 목록(원장 없음 확인 결과), 나머지는 판 1과 같은 뜻 |
| `doc_mrs` | 문서 저장소 마일스톤 MR 목록(3.3), MR마다 `iid`·`state`·`draft`·`labels`·`milestone.title`·`created_at` | 빈 목록 |
| `short_path` | `null` | `{ "mr": {…}, "issue_notes": […], "mr_notes": […], "commits": […], "push_events": […], "push_pages": <n> }`. `issue_notes`(닫는 issue 댓글 전 쪽)와 `mr_notes`(MR 댓글 전 쪽)는 따로 두고 각 원소는 `id`·`created_at`·`updated_at`·`system`, `mr_notes` 원소에는 더해 `head_line`(본문에서 정규식 `^리뷰 head: [0-9a-f]{40}$`에 맞는 첫 줄의 40자, 없으면 `null`). 댓글 본문 자체는 넣지 않는다. `push_events` 원소는 `created_at`·`push_data.ref`·`push_data.ref_type`. F-PL-21 3.4가 읽는 것은 이 키뿐이다 |

- 판 1 스냅숏은 지금처럼 다시 판정된다(G14·G15는 3.3의 "판정 안 함" 한 줄). 판 2에 키가 하나라도 없거나 `mode`와 명령 인자(`--short-path` 유무)가 어긋나면 exit 2.
- 같은 스냅숏이면 같은 stdout(CP-9 그대로). 키를 더하면 판 번호를 올리고 이 표를 고친다.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| `--ledger-file`과 `--mr`을 함께 줌 | exit 2 (한 번에 하나) |
| 원장 형식 1 본문 | 지금 게이트처럼 exit 2(옛 형식) |
| 문서 MR 목록 GET 실패 | 받기 실패, exit 2, 스냅숏 없음(지금 규칙) |
| 원장 계획 절 `링크:` 줄이 없거나 다르게 쓰인 형식 2 원장 | G14·G15에 영향 없음(그 줄을 읽지 않음). `<base>`와 같은 exit |
| 두 번째 문서 MR을 아직 안 만든 7단계 | G15 exit 1 — 규칙상 4단계 시작 때 만들어야 함 |
| 두 번째 문서 MR에 라벨 `deliverables`가 없음(라벨 규칙 전에 만든 MR, 다는 것을 잊음) | G15 exit 1(`없음`) + 라벨 안내 줄. 마스터가 라벨을 달고(GitLab 쓰기) 게이트를 다시 받는다. 이번 워크 패키지(`plugin-0-9-0`)처럼 규칙이 merge되기 전 4단계를 시작한 워크 패키지도 마스터가 직접 단다 |
| 첫 문서 MR이 없고 세 번째 문서 MR(라벨 없음)만 있음 | 세 번째는 두 번째보다 늦게 만들어 G14 exit 1 |
| 첫·두 번째 문서 MR을 같은 때 만듦(planning-layer처럼 1초 차, 같은 초) | `이하` 비교라 G14 통과 |
| 첫 문서 MR을 구현 MR보다 늦게 만듦(planning-layer: 구현 project!39~43 00:41~02:16, 첫 문서 doc!60 03:35) | G14는 구현 MR 시각을 보지 않아 이것만으로 실패하지 않음. 문서 MR을 구현보다 먼저 만드는지는 이번 검사 범위가 아님(#43 문장은 "있는지") |
| 라벨이 없던 지난 워크 패키지 원장을 다시 판정 | planning-layer를 판 2로 다시 받으면: 문서 MR 셋 모두 `["docs"]`라 G15 exit 1 `없음`(라벨 안내), G14는 `판정 못 함 (G15 실패)`. 두 번째 doc!61에 라벨을 달았다고 치면 G14는 doc!60(03:35:53 ≤ 03:35:54)로 통과, doc!62는 늦어서 세지 않음. 옛 스냅숏(판 1)을 `--from-snapshot`으로 다시 판정하면 G14·G15는 `판정 안 함 (스냅숏 판 1)` 한 줄, exit·나머지 stdout은 그대로(결과가 바뀌지 않음). 새 게이트로 다시 **받으면**(판 2) 라벨이 없어 G15 exit 1이 난다. 닫힌 워크 패키지는 다시 받지 않는다(재판정은 저장한 스냅숏으로만) |
| 일부만 merge(deliverables.md 표 행) 뒤 남은 구현 MR의 게이트 | 두 번째 문서 MR이 이미 merge됐거나 Draft가 풀렸으면 G15 exit 1. 마스터는 사용자에게 올린다(일부만 merge는 이미 사용자에게 올리는 경로). 이번에 면제·갈음 규칙을 더하지 않음 |

## 5. 완료 조건 (원본)

`<head>` = `project` 구현 branch head, `<base>` = `c6dcf0a`. 테스트는 원장 템플릿으로 만든 합성 원장, 합성 스냅숏, 가짜 glab(호출 기록)을 쓴다.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-22-AC1` | 오프라인 검사 | 템플릿 기반 맞는 원장 → exit 0. 사례마다 하나씩 깸 → exit 2와 그 칸 줄: head 칸 `` `<40자>` ``(백틱), 상태 `진행`, MR `project-flow!8`, 판정 `통과?`, 형식 줄 없음, 관계 `같다`. `통과` 행 측정값 칸에 링크 없음 → exit 1(G7). 실행 중 가짜 glab·git 호출 0. 같은 원장을 담은 스냅숏의 `--from-snapshot` 출력과 `원장 스키마`·G7 줄이 글자 그대로 같음 | 테스트 | `test_f_pl_22_ac1_*` |
| `F-PL-22-AC2` | 원장 쓰기 규칙·템플릿 | `<head>` 원장 템플릿 머리 주석에 `백틱 없이` 1 이상, `milestone/README.md`와 `stages/2-ledger.md`에 `--ledger-file` 각 1 이상. **순서(이 한 줄만):** 원장 템플릿 머리 주석에서 "쓰기 직전에 본문을 다시 받아"가 든 줄(정확히 1줄이어야 함, 0이나 2 이상이면 순서 `미확인`) **전체**에서 `--ledger-file`의 첫 바이트 위치가 그 문단 안 모든 PUT 낱말(`-X PUT`·`PUT`)의 위치보다 앞서고, 같은 문단에 `exit`·`0이 아니면`·`PUT하지 않` 각 1 이상(앞줄에 PUT을 두고 뒷줄에 검사를 적은 글, 실패 뒤 PUT을 허용하는 글은 불통과). README·`2-ledger.md`는 순서를 재지 않는다(3.2의 완료 조건 한 줄만 받음). `<base>` 셋 모두 `--ledger-file` 0(대조). 템플릿 스키마 블록이 `<base>`와 바이트 같음(형식 번호 그대로) | QA 시나리오 | `git -C project grep -c -F`, `grep -F`로 그 줄을 잘라 `grep -b -o`로 낱말 바이트 위치 비교, `git diff <base> <head>`로 스키마 블록 줄 비교 |
| `F-PL-22-AC3` | 2단계 끝 검사 | `--issue` 둘(AC 3·2개) + 원장에 AC 5행·일감 2행 → exit 0. AC 한 행 뺌 → exit 1 `AC 행 없음 <AC ID>`. 일감 표에 issue 하나 없음 → exit 1. issue 파일 완료 조건 표 머리 틀림 → exit 2. 판정 칸 전부 빈 원장 → exit 0 | 테스트 | `test_f_pl_22_ac3_*` |
| `F-PL-22-AC4` | G14·G15·스냅숏 판 2 | 스냅숏 판 2(꼴은 5.1 실제 줄과 같음): 첫 문서 MR(라벨 `deliverables` 없음, opened) + `deliverables` MR(opened, draft) → G14·G15 줄 0. 첫 문서 MR이 merged여도 G14 줄 0. 첫 문서 MR 없음 → exit 1 `(G14)`. **세 번째가 자리를 채우는 반례:** Draft인 `deliverables` MR + 라벨 `docs`이고 `created_at`이 그 `deliverables` MR보다 늦은 MR만 → exit 1 `(G14)`. 같은 목록에서 그 MR의 `created_at`을 `deliverables` MR과 같은 값으로 → G14 줄 0(같은 초 대조), 1초 앞으로 → G14 줄 0. 5.1 planning-layer 시각 그대로(첫 03:35:53, 두 번째 03:35:54에 `deliverables` 라벨을 단 것으로, 세 번째 04:03:15)인 목록 → G14·G15 줄 0, 첫 문서 MR을 빼면 → G14 exit 1. `deliverables` MR 없음 → `G14 판정 못 함 (G15 실패)` 1줄. **MR 하나만:** `deliverables` 라벨·opened·draft MR 하나뿐 → exit 1 `(G14)`. `deliverables` MR 없음 / 2개 / merged / `draft=false` → 각 exit 1 `(G15)`. 5.1 꼴 그대로 라벨이 모두 `["docs"]`인 목록(세 MR) → exit 1, `(G15)` 줄(라벨 안내 포함) 1, `G14 판정 못 함 (G15 실패) (G14)` 1(3.3대로, 이 목록의 G14 줄은 이 한 줄뿐). 원장에 계획 절 `링크:` 줄이 없는 형식 2 원장 → G14·G15 결과 같음, 그 밖 stdout은 `<base>`와 같음. 받기의 문서 MR 요청은 GET 하나(`milestone=<slug>&state=all`). 판 2에서 `mode` 키 뺌 → exit 2. 스냅숏 판 1 → `G14·G15 판정 안 함 (스냅숏 판 1)` 1줄, exit와 나머지 stdout은 `<base>` 게이트와 같음(대조) | 테스트 | `test_f_pl_22_ac4_*` |
| `F-PL-22-AC5` | 설정 메시지 | git 저장소 밖 임시 폴더에서 `draft_gate.py --mr x!1 --out <d>` → stderr에 `과제 설정을 찾지 못함 (찾아본 경로:` 1, `ledger_repo를 채우세요` 0. 설정은 있고 `[git] ledger_repo = ""` → `(설정 파일: <경로>)`가 붙은 줄. 중복 키 설정 → `과제 설정을 읽을 수 없음 (`. workspace 뿌리에서 `bundle.py --out <d> --file x` → `찾아본 경로:` 1. 각 exit는 `<base>`와 같음 | 테스트 | `test_f_pl_22_ac5_*` |
| `F-PL-22-AC6` | 흡수한 issue | `<head>` `stages/2-ledger.md`에 `흡수:`·`Closes`·`merge 뒤` 각 1 이상(`<base>` `흡수:` 0, 대조). 완료 조건 표 없는 issue를 닫는 MR 스냅숏 → exit 2, `흡수한 issue면 Closes에서 빼고` 줄 1 | 테스트 | `test_f_pl_22_ac6_*`, `git -C project grep -c -F` |
| `F-PL-22-AC7` | Draft 문장이 어느 MR인지 갈림 | `<head>` `milestone/deliverables.md` "순서와 닫는 조건" 절에 `두 번째 문서 MR의 Draft는`으로 시작하는 문장이 1이고 그 문장에 `구현 MR이 모두 merge된 뒤`·`푼다`가 있음, `구현 MR의 Draft` 1 이상, 같은 절에 `deliverables` 라벨을 두 번째 문서 issue·MR에 단다는 문장(`두 번째 문서`·`deliverables` 같은 문장) 1 이상, `rules/git-workflow.md` 1절에 `두 번째 문서` 1 이상(`<base>` 0), 옛 글자 `리뷰를 끝낸 뒤 Draft를 푼다` 0. `<base>` 그 절: `리뷰를 끝낸 뒤 Draft를 푼다` 1(양성 대조), `두 번째 문서 MR의 Draft` 0 | QA 시나리오 | awk 절 자르기 + `grep -c -F` 세 낱말 |

### 5.1 외부 도구 출력 줄 (G14·G15가 새로 읽는 GitLab 응답)

출처: glab 1.113.0 (d62881304), GitLab 17.3.7(`glab api version`), 2026-11-30 마스터 GET. 작성자는 GitLab을 부르지 않았다. AC4 합성 스냅숏의 꼴을 이 줄에 맞춘다.

| 쓰는 곳 | 명령 | 실제 줄(필요한 필드만) |
| --- | --- | --- |
| G14 시각 | 같은 명령(문서 저장소), 구현 저장소 `glab api "projects/<project id>/merge_requests?milestone=planning-layer&state=all"` | 문서 doc!60(첫) `"created_at": "2026-11-29T03:35:53…"`, !61(두 번째) `03:35:54`, !62(세 번째) `04:03:15`. 구현 project!39 `00:41:31`, !40 `01:00:15`, !41 `01:08:18`, !42 `01:22:07`, !43 `02:16:20`(모두 2026-11-29, +09:00) |
| G14·G15 | `glab api "projects/<문서 저장소 id>/merge_requests?milestone=planning-layer&state=all&per_page=100"` | 세 줄 모두 `{"iid": 62\|61\|60, "state": "merged", "draft": false, "work_in_progress": false, "labels": ["docs"], "milestone": {"title": "planning-layer"}}` |
| G15 Draft | 같은 저장소의 열린 Draft 문서 MR | `{"iid": 69, "state": "opened", "draft": true, "labels": ["docs"]}` |

이 줄에서 정한 것: **지난 워크 패키지의 두 번째·세 번째 문서 MR에는 `deliverables` 라벨이 없다**(세 MR 모두 `["docs"]`). 지금 규칙은 라벨 `deliverables`를 워크 패키지 밖 영역 산출물 issue에만 단다. 그래서 G15가 라벨로 찾으려면 라벨을 다는 규칙이 있어야 한다(3.3 "라벨 규칙"). `draft`가 Draft 여부의 필드다(`work_in_progress`는 같은 값, 읽지 않음).

## 6. QA 시나리오

QA가 따로 쓴다(`F-PL-22-qa.md`).

## 7. 설계 미정

없음(물을 것이 없었음. 사용자 결정 2026-11-30 "전부 권고안대로"로 작성안 유지). G15의 "Draft"는 #43 완료 조건 글자 그대로 읽었다(8절).

## 8. 작성자가 정한 것

- 오프라인 검사는 새 스크립트가 아니라 `draft_gate.py --ledger-file`로 둔다(같은 검사 함수, 같은 줄).
- 원장 형식 번호를 올리지 않는다. 첫·두 번째 문서 MR 모두 원장 줄을 읽지 않고 그룹 마일스톤 + 라벨 `deliverables` 유무로 찾는다(r1 테크 리드 #2: 계획 절 `링크:` 줄을 기계가 읽으면 계약이 넓어짐).
- (r1) `deliverables.md`의 "리뷰를 끝낸 뒤 Draft를 푼다"를 구현 MR / 두 번째 문서 MR 두 문장으로 갈랐다.
- (r1) 스냅숏 판 2 키 목록을 3.6 한 곳에 두고 F-PL-21이 링크한다.
- (r2) G14는 라벨 `deliverables`가 없고 두 번째 문서 MR보다 늦지 않게 만든 문서 MR로 찾는다(라벨만으로는 세 번째 문서 MR이 첫 자리를 채움, 반론자 r2 #23). 버린 안: ① 구현 MR보다 먼저 만든 문서 MR — 실제 planning-layer에서 첫 문서 MR이 구현 MR보다 약 1시간 늦게 만들어져(5.1) 정상이던 워크 패키지가 실패하고, 살리려면 "첫 문서 MR은 1단계 끝 전에 만든다"는 새 규칙과 지난 워크 패키지 처리까지 필요함 ② MR 본문 `Closes #<문서 issue>` 대조 — 문서 issue 번호를 원장 `링크:` 줄에서 읽어야 함 ③ `created_at` 최솟값 하나 — 첫 문서 MR이 없으면 세 번째가 최솟값이 됨.
- (r3) G14를 문서 issue로 더 좁히지 않는다(반론자 r3 #23 버림): 워크 패키지에 속한 MR은 같은 그룹 마일스톤이고 마일스톤은 워크 패키지마다 하나라, 그 마일스톤의 라벨 없는 문서 MR은 그 워크 패키지의 문서 MR이다. 다른 일의 MR에 마일스톤을 잘못 단 것은 마일스톤 규칙 어김이지 #43의 "첫 문서 MR 있는지"가 아니다. 문서 issue 번호로 좁히려면 원장 `링크:` 줄을 읽거나(테크 리드 r1 #2로 버림) 두 번째 문서 MR과 branch가 달라(문서 issue가 다름) 맞출 값이 없다.
- (r3) 짧은 경로 스냅숏에서 `gate_user`·작성자 필드를 뺐다(F-PL-21 사람 MR 갈래 삭제).
- (r2) 짧은 경로 스냅숏은 issue 댓글과 MR 댓글을 따로 두고, MR 댓글은 본문 대신 `리뷰 head:` 줄 값만 둔다.
- (r1, GitLab 실제 줄) 지난 두 번째 문서 MR에 `deliverables` 라벨이 없어서, 두 번째 문서 issue·MR에 라벨을 다는 규칙을 더했다. 라벨 대신 제목 글자로 찾는 안은 제목 형식이 정해져 있지 않아 버렸다.
- G15 "Draft"를 글자 그대로 읽었고, 그 결과 두 번째 문서 MR Draft는 구현 MR이 모두 merge된 뒤 푼다는 줄을 `deliverables.md`에 더했다. #43 문장을 "있기만 하면 됨"으로 읽으면 G15의 `draft = true` 조건과 AC7이 빠진다.
- 설정 찾는 방법은 바꾸지 않고 메시지만 가른다(PG-cwd: workspace 뿌리에서 `./docs/project.toml`을 찾게 바꾸는 것은 하지 않음).
- 스냅숏 판 1은 G14·G15를 판정하지 않고 다시 판정할 수 있게 둔다.

## 9. 새 수단 3문

| 수단 | ① 붙는 ID | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| `--ledger-file` 모드 | K3, I7·I5 | 게이트의 원장 스키마 검사를 그대로 쓰고 받기만 뺌(새 스크립트 아님) | 없음 — 손 대조(마스터가 칸 눈으로 봄)를 이것으로 갈음 |
| G14·G15 | K4, I2 | 게이트 조건에 둘을 더함(새 스크립트 아님). 지시문(1-design "설계 반영")만으로는 네 번 어김 | 없음 |
| 설정 메시지 | K5, I6 | `_config.py` 한 곳을 고침 | 없음 — 스크립트별 다른 문장을 공통 문장으로 합침 |
| 흡수 줄 | K3, I7 | 2단계 규칙 한 줄 + 게이트 메시지(검사 늘리지 않음) | 없음 |
- (r4 QA N6) 순서 검사 대상을 README 문단에서 원장 템플릿 머리 주석의 "쓰기 직전에 본문을 다시 받아" 줄로 옮겼다. 기준 판 README에는 그 글자가 없고(`git show c6dcf0a:milestone/README.md` 0건) 템플릿 6행에만 있다. 잘라 본 결과: 기준 판 `pa_n=1 ord=0`, 함정 글 `ord=0`, 바른 글 `ord=1`.
