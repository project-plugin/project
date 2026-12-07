# 계약: 계획 파일 (계획 층 일정 원본)

- 상태: `draft` (planning-layer 1단계, 2026-11-28, 1단계 리뷰 r1 반영)
- 작성: 2026-11-28, 1단계 설계 작성자(Opus 5.5) / 결정 근거: [0단계 리포트](../meetings/2026-11-28-planning-layer/report.md) 착수안 ①·D3·D5·D6, [계획 변경 리포트](../meetings/2026-11-28-project-layer/report.md) 범위 나누기 ①, [ADR-016](../adr/ADR-016-project-plugin-planning-layer.md)
- 쓰는 쪽: 마스터가 계획 스킬로 고치고([F-PL-14](../design/project-plugin/F-PL-14.md)) 문서 저장소 MR로만 바꾼다. merge는 사람이 한다
- 읽는 쪽: project-flow [F-PF-03](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/77de2b0/design/project-flow/F-PF-03.md)(format 1 부분만, [schedule 계약](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/contracts/schedule.md)), Plugin 계획 도구(`project/tools/plan/`, [F-PL-14](../design/project-plugin/F-PL-14.md)·[F-PL-16](../design/project-plugin/F-PL-16.md)·[F-PL-17](../design/project-plugin/F-PL-17.md)·[F-PL-18](../design/project-plugin/F-PL-18.md)), WBS 도구(`project/tools/wbs/`, [F-PL-15](../design/project-plugin/F-PL-15.md))
- 위치: 과제 설정 `[plan] file`이 가리키는 문서 저장소 파일 하나. hyunwoo는 기존 [`schedule.toml`](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/schedule.toml)에 계획 키를 더한다(파일을 새로 두지 않음, 일정 원본 한 곳)

## 1. 관계

계획 파일은 [schedule 계약](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/contracts/schedule.md) format 1 파일에 **계획 층 키를 더한 것**이다. 같은 파일을 두 소비자가 각자 형식 번호로 읽는다.

| 소비자 | 읽는 키 | 형식 번호 | 모르는 키 |
| --- | --- | --- | --- |
| project-flow 일정 파서 (`project_flow.schedule.parse`) | `format`, `project`, `phases[].name·planned·adjusted` | `format = 1` | 무시(schedule 계약 2절) |
| Plugin 계획·WBS 도구 | 전부 | `plan_format = 1` | 형식 오류(exit 2) |

- `format`은 1 그대로 둔다. 계획 키는 project-flow가 무시하는 키이므로 project-flow를 고치지 않는다(호환 판단은 [ADR-016](../adr/ADR-016-project-plugin-planning-layer.md) 결과 절). `format`을 2로 올리면 project-flow가 `형식 버전 2`로 일정 행을 그리지 않으므로 올리지 않는다.
- `phases`의 뜻이 넓어진다: 지금은 상위 일정(외부 일정)만 있었고, 계획 층에서는 프로젝트 마일스톤(`kind = "milestone"`)과 외부 일정(`kind = "external"`)이 함께 든다. project-flow 화면에는 둘 다 상위 일정 마름모로 나온다(보이는 마름모 수가 늘 뿐, 파서·화면 코드 변경 없음).
- WBS 엑셀, GitLab 그룹 마일스톤의 `start_date`·`due_date`, project-management 손 마일스톤은 이 파일에서 뽑거나 맞추는 **사본**이다. 서로 다르면 기본 branch의 이 파일이 맞다.
- 예외(당긴 워크 패키지): 원장이 생긴(당긴) 워크 패키지의 GitLab `start_date`·`due_date`는 컨펌 당시 값으로 남고 계획 도구가 고치지 않는다(0단계 규칙). 그 기간도 이 파일이 맞고, 그 원장 `### 계획 변경` 첫 표의 마지막 `워크 패키지 기간` 행이 지금 계획 기간을 가리킨다(계획 기간이 바뀔 때마다 한 행, 이전 값으로 되돌려도 한 행, [F-PL-16](../design/project-plugin/F-PL-16.md) 3.3·3.4). 그래서 GitLab 날짜를 읽는 화면(project-flow 일정, PM 간트)은 당긴 워크 패키지에 컨펌 당시 기간을 보인다.
- WBS 활동 행 목록과 WBS 틀·휴일은 이 파일에 넣지 않는다([F-PL-15](../design/project-plugin/F-PL-15.md) 2절. 활동 행 목록은 커밋하지 않음, D6).

## 2. 형식

UTF-8 TOML. 날짜는 따옴표 친 `"YYYY-MM-DD"`(Asia/Seoul 달력일). 아래 값은 합성이다.

```toml
format = 1                       # schedule 계약. 1 그대로
plan_format = 1                  # 필수(계획 층). 이 계약의 형식 번호
version = 4                      # 필수. 계획 판 번호, 1부터. 계획 갱신 MR마다 1 올린다
updated = "2030-02-10"           # 필수. 이 판을 만든 날

[project]                        # schedule 계약 그대로
start = "2030-01-01"
end = "2030-12-31"
kickoff = "2030-02-04"
name = "합성 사업"                # 선택. 비면 exit 1 `project.name: 값`(F-PL-14 3.3, WBS 머리)

[[phases]]
id = "PM1"                       # 필수(계획 층). 고정 행 키
kind = "milestone"               # 필수(계획 층). "milestone" | "external"
name = "첫 보고"                  # schedule 계약 그대로 (40자 이하)
planned = "2030-03-15"
adjusted = "2030-03-29"          # 선택. schedule 계약 그대로
status = "assumed"               # milestone이면 필수. "confirmed"(확정) | "assumed"(가정)
pm_milestone_id = "c0ffee00-0000-4000-8000-000000000001"   # 선택, milestone만. project-management 손 마일스톤 id (연결 쌍)

[[work_packages]]
slug = "alpha-data-intake"       # 필수. 고정 행 키 = GitLab 그룹 마일스톤 제목
name = "알파 데이터 받기"           # 필수. 한글 이름 1~40자
start = "2030-02-04"             # 필수
due = "2030-03-08"               # 필수. start 이상
milestone = "PM1"                # 필수. 납품 프로젝트 마일스톤 id
deliverables = ["DOC-A", "DOC-B"]  # 선택 칸. 산출물 코드
split_review = "meetings/2030-02-01-split-pm1/summary.md"   # 선택. 분리 검토 기록(문서 저장소 루트 기준 경로)
split_version = 3                # split_review가 있으면 필수. 분리를 반영한 판 번호. 기록 파일에 줄 `판 3`과 `워크 패키지: ` 줄(쉼표 목록에 이 slug)이 있어야 받아 쓰기 조건 2가 예(F-PL-18 3.1)
dropped = "2030-02-10"           # 선택. 계획에서 뺀 날

[[segments]]                     # 선택 칸. 공통 구간 규칙 (0개 이상)
id = "SEG-1"                     # 필수. 고정 행 키
milestone = "PM1"                # 필수. 기준 프로젝트 마일스톤 id
before = 9                       # 필수. 기준일 앞 평일 수(0 이상)
after = 10                       # 필수. 기준일 뒤 평일 수(0 이상)

[[open]]                         # 열린 결정·확인 (0개 이상)
id = "O-1"                       # 필수. 파일 안 유일
kind = "결정"                     # 필수. "결정" | "확인"
rows = ["alpha-data-intake"]     # 필수. 걸린 행 키(phases.id·work_packages.slug·segments.id). 빈 배열 = 계획 전체
question = "알파 데이터 받는 날을 누가 정하나"   # 필수
asked = "2030-02-10"             # 필수

[[history]]                      # 판 이력 (1개 이상)
version = 4                      # 필수
date = "2030-02-10"              # 필수
summary = "PM1 2주 미룸"           # 필수
changed = ["PM1", "SEG-1", "alpha-data-intake"]   # 필수. 직전 판과 비교해 그 행 자신의 칸 값이 다른 행 키 + 더한·뺀 행 키(3절)
confirm = "응 그렇게 바꿔"          # 확정 검사에서 필수. 사용자 컨펌 문구 그대로. 초안 검사(`--draft`)에서는 마지막 행만 없거나 빈 값이어도 된다(3절)
```

## 3. 규칙

`<키>`는 `phases[<id>].<칸>`, `work_packages[<slug>].<칸>`처럼 행 키로 쓴다(키가 없으면 1부터 번호).

| 항목 | 규칙 | 어기면 |
| --- | --- | --- |
| schedule 계약 | format 1 규칙 전부(2절 표, 크기 64KiB 포함) | schedule 계약 문구로 exit 2 |
| `plan_format` | 정수 1 | 없으면 `plan_format 없음`, 다른 값 `plan_format <값>` (exit 2) |
| 모르는 키 | 최상위·각 표에 2절 밖 키 | `<키> 모르는 키` (exit 2) |
| `version` | 양의 정수, `history` 마지막 행 `version`과 같음 | exit 1 |
| 고정 행 키 | `phases.id`·`segments.id`: `^[A-Z][A-Z0-9-]{0,15}$`. `slug`: `^[a-z0-9]+(-[a-z0-9]+){1,3}$`(Plugin slug 규칙과 같음). 세 표를 합쳐 파일 안 유일 | exit 1 |
| `kind` | `milestone`·`external` 중 하나 | exit 1 |
| `status` | `milestone`이면 필수, `confirmed`·`assumed`. `external`이면 없음 | exit 1 |
| `pm_milestone_id` | `milestone`에만, 빈 값 아닌 문자열 | exit 1 |
| 유효 날짜 | 행의 유효 날짜 = `adjusted`가 있으면 그것, 없으면 `planned` | — |
| `work_packages.milestone` | 있는 `kind = "milestone"` 행 id. `dropped`가 있는 행은 대조하지 않는다 | exit 1 |
| `work_packages` 날짜 | `start ≤ due`. `due ≤` 납품 마일스톤 유효 날짜(`dropped`가 있는 행은 이 대조를 하지 않는다) | exit 1 (`<키>.due 마일스톤 뒤`) |
| `deliverables` | 선택. 있으면 빈 값 아닌 문자열 배열(값 목록은 과제 값, 도구는 뜻을 모름) | exit 1 |
| `split_review`·`split_version` | 둘 다 있거나 둘 다 없음. `split_version ≤ version` | exit 1 |
| `dropped` | 선택. 날짜 | exit 1 |
| `segments.milestone` | 있는 `kind = "milestone"` 행 id. `before`·`after`는 0 이상 정수 | exit 1 |
| `open.rows` | 있는 행 키만 | exit 1 |
| `history` | `version`이 1씩 늘어남, 마지막 행 = `version` | exit 1 |
| `history.confirm` | 확정 검사(`check`): 모든 행에 빈 값 아닌 문자열. 초안 검사(`check --draft`): 마지막 행만 없거나 빈 값이어도 됨, 그 앞 행은 확정 검사와 같음 | exit 1 (`history[<version>].confirm 없음`) |

- 검사는 둘이다. **초안 검사**(`check --draft`)는 사용자에게 변경 목록을 보이기 전에 쓰고 마지막 `history` 행의 `confirm`을 요구하지 않는다. **확정 검사**(`check`, `--draft` 없음)는 컨펌 문구를 넣은 뒤 커밋·문서 MR 전에, 그리고 바깥에 쓰는 도구(GitLab 반영·PM 연결·받아 쓰기 판정)가 읽을 때 쓴다. 두 검사의 다른 규칙은 같다.
- 직전 판과 비교(`--base <직전 판 파일>`):
  - `version` = 직전 `version` + 1.
  - 직전 판의 `history` 행은 다음 판에서 지우거나 고치지 않는다(덧붙이기만). 다음 판의 앞 행들이 직전 판 `history` 행 전부와 칸까지 같지 않으면 exit 1(`history[<version>] 지난 판 이력 바뀜`). 그래서 지난 판 `changed`에서 slug를 지워 분리 뒤 변경을 감출 수 없다.
  - 마지막 `history.changed`(집합) = 직전 판과 비교해 **그 행 자신의** 칸 값이 하나라도 다른 행 키 + 더한 행 키 + 뺀 행 키. 이 집합과 정확히 같아야 한다(빠진 키도, 더 적은 키도 exit 1). 다른 행이 바뀌어 영향만 받은 행(예: 날짜가 바뀐 마일스톤을 가리키는 공통 구간·워크 패키지)은 넣지 않는다. 행 순서만 바뀐 것은 다름이 아니다. 행 키는 `phases.id`·`work_packages.slug`·`segments.id`뿐이고 `open.id`는 행 키가 아니다: 열린 항목을 더하거나 지우거나 `rows`·`question`을 바꿔도, `[project]` 표 칸을 바꿔도 `changed`에 넣지 않고(변경 목록에는 `열린 항목 …`·`칸 project.…` 줄로 보임, [F-PL-14](../design/project-plugin/F-PL-14.md) 3.3), 넣으면 더 적은 키로 exit 1.
  - 직전 판에 `split_version`이 있던 워크 패키지에서 `split_version`이 바뀌면 `split_review` 경로도 직전 판과 달라야 한다(분리를 다시 했으면 새 기록). 경로가 같으면 exit 1(`work_packages[<slug>].split_review 새 기록 없음`). 그래서 기간을 바꾸면서 판 번호만 올려 지난 검토 기록으로 받아 쓰기 조건 4를 통과시킬 수 없다.
  - `split_version`이 새로 생기거나 직전 판과 다르면 그 값 = 이번 `version`이어야 한다(분리를 반영하는 판). 아니면 exit 1(`work_packages[<slug>].split_version 판 아님`).
  - 직전 판에 `dropped`가 있던 워크 패키지에서 `dropped`를 지우거나 바꾸지 않는다(되살리려면 새 slug 행). 지우면 exit 1(`work_packages[<slug>].dropped 지울 수 없음`), 값을 바꾸면 exit 1(`work_packages[<slug>].dropped 바꿀 수 없음`). 그래서 원장 `계획에서 뺌` 행이 사실과 어긋나지 않는다([F-PL-16](../design/project-plugin/F-PL-16.md) 3.3).
  - `work_packages` 행은 빼지 않는다(빼려면 `dropped`). 직전 판의 slug가 없으면 exit 1(`work_packages[<slug>] 행 삭제 금지`).
  - `phases`·`segments` 행은 뺄 수 있다. 뺀 마일스톤을 가리키는 행이 남으면 위 표대로 exit 1.
- 오류는 모두 한 줄씩 보인다(`<키>: <사유>`). exit 2가 하나라도 있으면 exit 2, 아니면 exit 1, 없으면 0. format 1 규칙의 사유 글자는 schedule 계약(project-flow `FormatError` 사유)과 같다. 다만 project-flow는 첫 오류 하나만 보이고 계획 도구는 모두 보인다. 두 쪽이 같아야 하는 것은 **거부 여부**다(format 1 위반이면 둘 다 거부, [F-PL-14](../design/project-plugin/F-PL-14.md) AC9).
- 파일은 줄지 않는다(워크 패키지 행 삭제 금지, `history` 덧붙이기만). `history` 앞 행 자르기는 `plan_format = 1`에서 허용하지 않는다. 64KiB에 가까워지면 `plan_format`을 올려 자르는 규칙을 정한다(CP-20, 지난 판은 Git에 있음).
- 비밀값·고객 원본 값을 넣지 않는다. 이름·날짜·코드·경로만.

## 4. 바꾸는 법

- 마스터가 계획 스킬로 변경 목록 → 사용자 컨펌 → 문서 MR을 만든다. 날짜가 바뀌면 `planned`는 두고 `adjusted`를 쓴다(schedule 계약 3절 그대로). 계획 자체가 공식으로 바뀌면 `planned`를 고친다.
- 계획 도구 중 GitLab·project-management에 쓰는 것은 **기본 branch에 merge된 판**만 읽는다([F-PL-16](../design/project-plugin/F-PL-16.md) 3.1).
- 의미를 바꾸는 변경(키 이름, 필수 여부, 날짜 해석)은 `plan_format`을 올리고 계획 도구와 함께 고친다. format 1 키의 뜻은 바꾸지 않는다(바꾸려면 schedule 계약 3절대로 0단계).
