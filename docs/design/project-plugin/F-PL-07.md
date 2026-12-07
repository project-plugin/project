# F-PL-07 산출물 문서 구조

- 상태: `draft` (r3: 1단계 r1·r2 반영, 사용자 결정 "템플릿·규칙만 (권장)")
- 작성: 2026-11-20, kimsj (작성자: project-plugin 영역 담당, 마스터가 맡김) / 리뷰: (1단계 리뷰어)
- 깊이: 깊음
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음. 과제 요구사항 정의서는 다음 본 과제 마일스톤 1단계에서 처음 쓰고, Plugin 요구(요청서 R1~R15)는 과제 정의서에 넣지 않는다(사용자 결정 2026-11-20)
- 읽는 계약: 없음 (저장소 하나, `project`). 읽는 입력: 기능 명세 AC 표, 원장 본문 형식 2([F-PL-05](F-PL-05.md) 3.2·3.3), 구현 저장소 커밋, `verify` 출력
- 변경 예상 지점: CP-12(읽는 쪽 추가), CP-13(개정), CP-14·CP-15(새)
- ADR: [ADR-010](../../adr/ADR-010-project-plugin-deliverables-split.md)
- 근거: [L3 리포트](../../meetings/2026-11-20-plugin-docs-roles/report.md) 결정 질문 1·3, [0단계 요약](../../meetings/2026-11-20-plugin-docs-roles/0-summary.md) 결정 1~3·7~11, [요청서](../../briefs/2026-11-20-plugin-retro-m4-docs.md) R5~R8

## 1. 목적

종류별 문서를 처음 보는 사람이 읽고, 과제 양식은 저장소 밖에서 이 Markdown으로 만든다(R6). 마일스톤은 바뀐 문서만 고친다. 그림 3종은 판정 head와 맞는다(R8).

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 기능 명세, 판정 head·merge commit(git), 판정 head `verify` 원출력 + issue 본문(실행 폴더), 원장 본문(`마스터:` GET) | Markdown, git, 텍스트 | 문서 저장소, 원장 |
| 출력 | 템플릿 두 파일, 규칙 변경, `harness/checks/trace.py`, 영역마다 구현 결과 쪽 6종 | Markdown, Python | project 저장소, 두 번째 문서 MR |

## 3. 동작

### 3.1 두 부류와 위치

| 부류 | 단위·위치 | 문서 (파일) | 기준 | 고치는 때 |
| --- | --- | --- | --- | --- |
| 요구 쪽 | 과제 하나, `[docs] design`/`deliverables/` | 업무 분석서 `business-analysis.md`, 요구사항 정의서 `requirements.md`, 기능 대비표 `function-comparison.md`, 개선 업무 설계서 `improved-process.md`, 요구사항 추적표 `traceability.md` | 설계(무엇을, 왜) | 추적표 밖 4종: 1단계 첫 문서 MR(3.3). 추적표: 세 번째 문서 MR |
| 구현 결과 쪽 | 영역 하나, `[docs] design`/`<영역>/deliverables/` | 아키텍처 설계서 `architecture.md`, 화면 설계서 `screens.md`, 프로그램 설계서 `programs.md`, 데이터베이스 설계서 `database.md`, 매뉴얼 `manual.md`, 단위 테스트 `unit-tests.md` | 7단계 판정 head 코드 | 두 번째 문서 MR([영역 산출물](../../../milestone/stages/8-9-close.md#영역-산출물) 때 그대로) |

- 새 `project.toml` 키는 두지 않는다. 영역 이름 `deliverables`는 쓰지 않는다(폴더가 겹침).
- 요구 쪽 실제 문서는 그 과제의 첫 마일스톤 1단계에서 처음 만든다. 이 마일스톤은 템플릿과 규칙만 둔다(3.9).
- `deliverables/integration-tests.md`는 [F-PL-08](F-PL-08.md) 스킬만 고친다.
- 내보낸 판(HTML·hwpx·PDF)은 저장소 밖이다.
- **단위:** 기능 대비표는 과제 단위(행이 기능 ID, 여러 영역을 한 표에서). 매뉴얼은 영역 단위(띄우는 법·화면이 영역마다 다르고 merge된 코드를 설명).

### 3.2 문서마다 담는 것

원본이 따로 있으면 링크만 둔다(AC → 기능 명세, 입출력 → `[docs] contracts`, CP·기능 목록 → 영역 v0, 명령 → 저장소 README·`[verify]`, 기능↔요구사항 대응 → 명세 머리 줄).

| 문서 | 담는 것 (절 제목) | 옮겨 적지 않는 것 |
| --- | --- | --- |
| 업무 분석서 | 현행 업무 요약. 시스템 현황은 영역 `architecture.md` 링크 | 제약사항 본문, 고객 원본 값 |
| 요구사항 정의서 | 표 `요구사항 ID / 구분 (기능 / 비기능) / 요구 (한 줄) / 출처 (요청서 R·리포트 링크) / 상태 (유효 / 바뀜 → REQ-<n> / 삭제)` | AC, 기능 ID |
| 기능 대비표 | 표 `기능 ID (명세 링크) / 구분 (재활용 / 추가 / 변경 / 삭제) / 근거 (결정·리포트 링크) / 마일스톤` | 기능 이름·내용, 요구사항 ID(추적표가 만듦) |
| 개선 업무 설계서 | 바뀐 업무 흐름(Mermaid flowchart), 업무별 절차 한 줄 | 영역 v0 흐름 |
| 요구사항 추적표 | `trace.py`가 만든 표만(3.6) | — |
| 아키텍처 설계서 | `## 1. 이것은 무엇인가`(용어), `## 2. 구성도`(Mermaid flowchart + 구성 요소 표), `## 3. 외부와 주고받는 것`(설정 이름) | 비밀값·접속 정보 |
| 화면 설계서 | `## 1. 메뉴 구조`, `## 2. 화면별 항목`, `## 3. 바뀐 화면`(전/후) | 화면 정의서·시안 |
| 프로그램 설계서 | `## 1. 기능 목록`(영역 v0 기능 목록 링크 한 줄), `## 2. 내부 구조`(Mermaid classDiagram, 모듈 단위), `## 3. 흐름`(Mermaid sequenceDiagram, 분기는 flowchart), `## 4. 인터페이스`(계약 링크) | 함수 단위 구조, 기능 표 |
| 데이터베이스 설계서 | `## 1. 테이블` | 계약 ER |
| 매뉴얼 | `## 1. 사용자`(기능별 할 일, 값 없음·실패·지연 때 할 일), `## 2. 운영자`(띄우기 링크+한 줄, 설정 이름, 검증, 자주 나는 문제) | 설치 명령 |
| 단위 테스트 | `## 결과`(3.5 표) | `verify` 원출력 |

- **문서 머리:** 요구 쪽 `- 갱신: <YYYY-MM-DD>, <slug> (<MR>)`. 구현 결과 쪽 지금 기준 줄 `- 기준: <YYYY-MM-DD>, <저장소>@<판정 head SHA7> (<MR>)[, …]`.
- **해당 없음:** 머리 줄 아래 본문이 `해당 없음 — <이유 한 줄>` 한 줄. 파일은 둔다.
- **이어받는 규칙:** 6종 모두 원본 하나·값 금지·하나로 관리(버전 사본 금지, 바뀐 절만 제자리, 맨 아래 `## 변경 이력` 표). 요구 쪽도 하나로 관리·변경 이력은 같다. 영역의 merge 기록은 `programs.md` 변경 이력이 원본이고 인수인계서는 그 문서를 링크한다.
- 템플릿: `milestone/templates/deliverables-requirements.md`(요구 쪽 5종 뼈대), `milestone/templates/deliverables-area.md`(6종 뼈대, 위 절 제목 그대로). `area-deliverables.md`는 지운다.

### 3.3 요구 쪽 갱신 시점: 1단계 첫 문서 MR

정한 값: **1단계 첫 문서 MR에서 마스터가 바뀐 요구 쪽 문서만 고친다**(추적표 제외). 이유: REQ와 명세 `요구사항:` 줄이 같은 MR에 들어가 어긋날 때가 없고(8단계면 1~8단계 동안 명세가 없는 REQ를 가리킴), 1단계 리뷰어가 설계와 함께 본다(산출물 리뷰는 코드 대조라 요구를 볼 사람이 없음).

- AC가 바뀌어도 요구 쪽은 고치지 않는다. 요구가 바뀌면 0단계.
- 첫 문서 MR이 merge된 뒤 고쳐야 하면 두 번째 문서 MR에 넣는다([F-PL-02](F-PL-02.md) 8.1).

### 3.4 요구사항 ID

- 형식 `REQ-<세 자리>`, 과제 하나에 일련번호. 정하는 곳은 요구사항 정의서. 공통 README "ID 규칙" 표에 행.
- 기능과는 여럿 대 여럿. 대응의 원본은 **기능 명세 머리 줄** `- 요구사항: REQ-001, REQ-004` 하나(design-spec 템플릿에 더함). 정의서·기능 대비표는 기능↔REQ를 적지 않는다.
- 마스터가 1단계에 요청서 `R<n>`마다 기존 REQ를 고르거나 새 번호를 준다. 작업 방식(Plugin) 영역 요청은 과제 정의서에 넣지 않고 명세 머리 줄은 `채우지 않음 — <이유>`.
- 이 규칙 전 명세는 되돌려 고치지 않는다(추적표 요구사항 칸 `-`).

### 3.5 단위 테스트 결과 행

| 열 | 값 |
| --- | --- |
| AC ID | 그 영역 issue의 증거 종류 "테스트" AC |
| 테스트 이름 | 그 AC 결과 줄의 테스트 이름, `, ` |
| 기준 SHA | 판정 head 40자(예외 아래) |
| 재현 명령 | `verify(<저장소>) @ <SHA7>` + `[verify]` 링크 |
| 결과 줄 | `<통과> / <실패> / <뺀 것>` |
| 결과 | `있음` / `없음` / `실패` / `미확인` |

- 두 번째 문서 MR에서 `trace.py unit-tests`로 만든다. 셈은 `ac_ids.py`의 `parse_issue_table`·`result_lines`·`count_results`·`evaluate` 결과를 그대로 쓴다(새로 세지 않음).
- **출처 묶기:** 원출력은 실행자가 그 SHA의 worktree에서 `<verify 명령> > <파일> 2>&1`로 받은 것만 쓴다(stdout+stderr). 파일 이름 끝 SHA7(4단계 `4-<저장소>-<회차>-<sha7>.verify.log`, merge 뒤 `8-<저장소>-<sha7>.verify.log`)이 `--sha` 앞 7자와 같고, `--ledger` 원장의 `### MR별 판정 head` 표(예외면 `### merge 뒤 검증` 표)에 `--repo`의 그 40자 SHA가 있어야 한다. 하나라도 아니면 모든 행 `미확인`.
- **예외:** 일부만 merge·squash면 CP-13·[F-PL-06](F-PL-06.md) 3.4처럼 merge commit SHA를 기준 SHA로 쓰고 merge 뒤 검증 원출력을 쓴다.
- **마스터 값 검사:** 붙이기 전에 기준 SHA = 원장 SHA, 결과 줄 = 같은 원출력의 AC ID 검사 stdout 표를 대조. 다르면 다시 돌린다.
- AC 하나에 행 하나. 다시 재면 행을 바꾼다. 삭제된 기능의 행은 지운다.
- **원문 삭제 경계:** 원출력·AC ID 검사 출력은 원문이라 9단계에 지운다([원문 삭제](../../../council/minutes.md#원문-삭제)). 결과 행은 산출물이다. 회고 승인 표에 "단위 테스트 행이 두 번째 문서 MR에 있음" 한 줄.

### 3.6 추적표 생성 스크립트 (`harness/checks/trace.py`)

```
python <project>/harness/checks/trace.py build --design <[docs] design> --ledger <원장 본문 파일>... \
    [--clone <저장소 이름>=<로컬 clone>...] [--out <traceability.md>] [--check]
python <project>/harness/checks/trace.py unit-tests --issue <issue 본문> --verify-log <원출력> \
    --sha <40자> --repo <저장소 이름> --ledger <원장 본문 파일>
```

- 표준 라이브러리, 외부 프로그램은 `git`만. **재사용**(함수 안 import): `ac_ids.py`의 표·절 읽기와 결과 세기 함수(`split_cells`·`section_table`·`decode`·`name_key`·`count_results`·`evaluate` 등), `draft_gate.py`의 `ledger_format`·`read_ledger`·`read_verdicts`. `draft_gate.read_board` 전체는 쓰지 않는다(표 오류가 추적표를 막지 않게).
- **입력은 9단계에 지워지지 않는 것만:** ① 기능 명세 `<design>/<영역>/F-<영역>-<번호>.md`(이름이 정확히 이 형식): 머리 줄 `- 요구사항:`(첫 `##` 전, 주석 밖)과 파일 안 모든 표 중 `AC ID`·`증거 종류` 열이 있는 표의 행(개정 절 포함) ② `<기능 ID>-qa.md`의 `### S<n> — ` 제목, 명세 `## 6. QA 시나리오` 표의 `#`·`다루는 AC ID` ③ `--ledger` 원장 ④ 구현 저장소 merge commit 테스트 이름: `git -C <clone> grep -h -o -E 'test_f_[a-z]{2,4}_[0-9]{2,}_ac[0-9]+[A-Za-z0-9_]*' <merge SHA> --`. merge commit을 clone에 받아 두는 것은 `마스터:`(원격 받기). 실행 폴더 파일은 읽지 않는다.
- 출력 줄 사례(git 2.39.5, 위 명령, project@`ce30217`, `-- harness/tests`): `test_f_pl_03_ac1_all_test_acs_passed`.
- 시나리오 제목의 AC: 전체 AC ID는 그대로, `AC<n>`은 그 파일의 기능, 바로 앞에 기능 ID(`F-PL-04 AC3`)가 있으면 그 기능, `AC<a>~AC<b>`는 펼침. 못 읽은 제목은 stderr에 줄 번호.

**원장에서 읽는 절 (CP-12 읽는 쪽에 더함):**

| 절 | 열 | 없을 때 |
| --- | --- | --- |
| 형식 줄 | `원장 형식: 2` | 형식 2 아님 → stderr `형식 밖 원장 무시: <파일>`, 판정에 안 씀(exit 0 유지) |
| `## 일감` | 저장소 issue, MR | exit 2 |
| `## AC 판정 표 (정본)` | AC ID, 판정, 판정한 head SHA | exit 2 |
| `### merge 뒤 검증` | MR, merge commit SHA (40자) | 절 없음 exit 2, 행 0개는 정상(테스트 칸 `미확인`) |
| `### MR별 판정 head` | 저장소, MR, 판정한 head (40자) | `unit-tests`만 읽음. 없음 exit 2 |

원장 형식은 읽기만 하므로 [F-PL-05](F-PL-05.md)는 개정하지 않는다.

**표 (`build` stdout, `--out`이면 파일의 `<!-- trace:begin -->`~`<!-- trace:end -->` 사이만 바꿈):**

```
| 요구사항 ID | 기능 ID | AC ID | 증거 종류 | 테스트 이름 | QA 시나리오 | 판정 | 판정 head | 통합 테스트 |
```

| 칸 | 값 |
| --- | --- |
| 요구사항 ID | 명세 머리 줄 REQ, 없거나 `채우지 않음`이면 `-` |
| 테스트 이름 | 증거에 `테스트` 없음 `-`. 있으면 merge commit에서 그 AC의 이름(정렬, `, `). merge 뒤 검증 행·clone·SHA가 없으면 `미확인`, 0개면 `없음` |
| QA 시나리오 | `S<n>`(다른 기능 파일이면 `<기능 ID> S<n>`), 없으면 `-` |
| 판정 · 판정 head | 판정 표 값과 head 앞 7자. 행 없음 `미확인` · `-`. 원장 여럿이면 `갱신:`이 늦은 원장 |
| 통합 테스트 | 늘 빈 칸(이번 판, CP-15) |

- 행은 AC 하나에 하나, 기능 ID·AC 번호 순. 같은 입력이면 같은 출력.
- **요구사항 정의서가 없을 때(이번 과제의 지금 상태):** 요구사항 칸은 모두 `-`, 표는 기능 ID → AC → 테스트·시나리오·판정 행만. stderr `요구사항 정의서 없음`. exit에 영향 없음. 정의서가 있으면 표 아래 `연결 기능 없음: REQ-<n>, …`(유효 행 중 어느 명세도 가리키지 않는 것).
- 한계 문장(출력 끝): `[trace] 이 표는 ID를 잇기만 한다. 테스트가 AC를 제대로 재는지는 보지 않는다.`

| 하위 명령 | exit 0 | exit 1 | exit 2 |
| --- | --- | --- | --- |
| `build` | 표를 만듦(`--out`이면 씀) | — | 입력을 읽을 수 없음, 형식 2 원장 필수 절·열 없음, 같은 명세에 같은 AC ID 두 행 |
| `build --check` | 만든 표 = 파일 표지 사이 | 다름(다른 첫 행을 찍음) | 위 + 표지 줄 없음 |
| `unit-tests` | 모든 행 `있음` | `없음`·`실패`·`미확인` 행 있음(행은 찍음). 원출력 없음·출처 안 묶임도 여기 | issue 표·원장 형식 오류 |

`unit-tests` 출력 줄 사례(unittest `-v`, Python 3.14.7, `python3 -B -m unittest discover -s harness/tests -v`, project@`ce30217`): `test_f_pl_03_ac1_all_test_acs_passed (test_ac_ids.AcIdsTest.test_f_pl_03_ac1_all_test_acs_passed) ... ok`.

### 3.7 산출물 리뷰 묶음

[격리 호출](../../../council/isolation.md) "영역 산출물 리뷰" 행: 산출물 문서 → **이번에 바뀐 산출물 문서와 그 diff**. 1단계 설계 리뷰 행에 "바뀐 요구 쪽 문서와 diff"를 더한다.

### 3.8 규칙·템플릿·링크 갱신

| 파일 | 바꿈 |
| --- | --- |
| `milestone/stages/8-9-close.md` `### 영역 산출물` | 3.1~3.5. 세 번째 문서 MR 줄에 "`trace.py build --out`, `--check` exit 0"(3.6) |
| `milestone/stages/1-design.md` 9행·`## 산출물`·`## 설계 반영` | `deliverables/` 두 부류, 요구 쪽은 첫 문서 MR(3.3) |
| `milestone/templates/` | `deliverables-requirements.md`·`deliverables-area.md` 새로, `area-deliverables.md` 지움, `design-spec.md` 머리 `- 요구사항:`, `handoff.md` 산출물 열 → `<영역>/deliverables/`, `milestone-log.md` 7절 산출물 줄 → 문서별 |
| `milestone/README.md` ID 규칙 | `REQ-<번호>` 행 |
| `council/isolation.md` | 3.7 |
| `council/minutes.md` 원문 삭제 | 3.5 경계 한 줄 |
| `harness/checks/trace.py`, `harness/tests/test_trace.py` | 새로 |
| `harness/checks/mr_body.py`·`ci/` | 바꾸지 않음(`영역 산출물:` 줄·라벨 `deliverables` 이름 유지) |

- 분량: 바뀐 단계 파일마다 공통 README "분량 예산" 절의 값(단계 하나에 읽는 규칙 30,000자, `skills/milestone/SKILL.md` 3,500자) 안(AC18).
- 문서 저장소(두 번째 문서 MR): `handoff.md` 8·47·48·52행, `SITEMAP.md` project-plugin 산출물 링크, `README.md` 25행 근처.

### 3.9 옮기기와 전환

**project-plugin (이번, 두 번째 문서 MR):** 아래대로 옮기고 `design/project-plugin/deliverables.md`를 지운다.

| 옛 절 | 새 문서 · 절 제목 글자 |
| --- | --- |
| 기준 줄 | 6종 각 `- 기준:` |
| 1 이것은 무엇인가(용어) | `architecture.md` · `## 1. 이것은 무엇인가` |
| 2 구성도 | `architecture.md` · `## 2. 구성도` |
| 3 기능 정의: 기능 표 | `programs.md` · `## 1. 기능 목록`(v0 링크) + merge 기록은 `## 변경 이력` |
| 3 기능 정의: 상태·예외와 할 일 | `manual.md` · `## 1. 사용자` |
| 4 내부 구조 | `programs.md` · `## 2. 내부 구조` |
| 5 흐름 | `programs.md` · `## 3. 흐름`(sequenceDiagram 새로 + 옛 flowchart) |
| 6 띄우기와 운영 | `manual.md` · `## 2. 운영자` |
| 7 변경 이력 | `programs.md` · `## 변경 이력`(옛 행 그대로, merge 기록 원본 3.2), 다른 5종 첫 행 `옛 deliverables.md에서 옮김` |
| (없음) | `screens.md` `해당 없음 — 화면이 없다(문서·스크립트)`, `database.md` `해당 없음 — 데이터베이스가 없다`, `unit-tests.md` · `## 결과` |

**요구 쪽 (이번은 템플릿·규칙만):** 실제 5종은 다음 본 과제 마일스톤 1단계에서 처음 쓴다. Plugin 요구(R1~R15)는 과제 정의서에 넣지 않는다. 이번 세 번째 문서 MR은 `traceability.md`를 만들지 않고, 실행자가 `build`를 `--out` 없이 돌린 결과만 기록 8절에 남긴다(AC17은 그 전 자리에서 잼).

**project-flow (다음):** 이 규칙 전에 만든 영역은 옛 `<영역>/deliverables.md` 하나를 둘 수 있다. 옮기기 전 merge 갱신은 옛 파일에. 그 영역을 건드리는 다음 마일스톤의 두 번째 문서 MR에서 옮기고 옛 파일을 지운다. 이번 8단계에 마스터가 `deliverables` issue("project-flow 산출물을 새 구조로 옮김")를 만든다.

**이 마일스톤:** 기록 0절 SHA(`ce30217`) 규칙으로 가고, 산출물만 이 구조로 쓴다(기록에 `전환: 두 번째 문서 MR 산출물부터`). AC15·AC16·AC17은 7단계 QA 판정 뒤, 산출물 리뷰 전에 잰다(Draft 해제 전이라 게이트 순환 아님, [F-PL-06](F-PL-06.md) 8.1).

- **판정 주체:** 실행자가 명령과 출력을 남김 → QA 판정자가 추가 판정(격리 호출, 이 세 AC만) → 마스터가 원장 판정 표 행에 적음. 측정값 칸에 두 번째 문서 branch head 40자를 적고, 판정한 head 칸은 MR별 판정 head(게이트 G8)다.
- 산출물 리뷰로 문서 branch head가 바뀌면 AC15·AC16·AC17만 다시 잰다.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 덮는 MR이 문서 하나만 바꿈 | 그 문서만 고침 |
| 테스트 데이터 문자열에 실제 AC 이름 | 찍힘(한계) |

## 5. 완료 조건 (원본)

grep은 최종 head project 저장소 `git grep -n -F '<글자>' -- <파일>`. "0"은 줄 0개, "1"은 1개 이상. "0" 기대는 `ce30217`에서 같은 명령이 1 이상이어야 잰 것으로 본다(`대조`).

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-07-AC1` | 두 부류·위치 | `8-9-close.md`: `<영역>/deliverables/` 1, `[docs] design`/`deliverables/` 1, `영역마다 처음 보는 사람이 읽고 이해할 수 있는 산출물 문서를 **하나**` 0(대조) | QA 시나리오 | grep |
| `F-PL-07-AC2` | 갱신 시점 | `1-design.md`에 `요구 쪽` 1, `첫 문서 MR` 1. `8-9-close.md`에 `trace.py` 1 | QA 시나리오 | grep |
| `F-PL-07-AC3` | 템플릿 | `deliverables-requirements.md`에 5종 파일 이름 각 1, `deliverables-area.md`에 6종 파일 이름 각 1·3.2 절 제목 글자 각 1, 두 파일에 `해당 없음 — ` 1. `area-deliverables.md` 없음 | QA 시나리오 | `ls`, grep |
| `F-PL-07-AC4` | 과제 고유 값 없음 | 양식 번호 형식 `SF-<영문 2자><숫자>`(참고 목록 19종에서 확인). ① `git diff -U0 ce30217..<head>` `+` 줄에서 `grep -cE 'SF-[A-Z]{2}[0-9]'` 0, `grep -cF 스마트공장` 0 ② 바뀐 파일(`git diff --name-only ce30217..<head>`)의 표 머리 줄(다음 줄이 `\| ---`)에서 칸 글자가 정확히 `필수`·`선택`·`양식번호`·`양식 번호`인 칸 0. 양성 대조: 저장소 밖 파일(`SF-AD1 스마트공장` 한 줄 + 머리 `\| 산출물 \| 필수 \|` 표)에서 각 1 | QA 시나리오 | ① `git diff -U0 ce30217..<head> \| grep '^+' \| grep -cE '<패턴>'` → `0` ② `awk 'p~/^\|/ && /^\| *:?-/{print p} {p=$0}' <파일들> \| tr '\|' '\n' \| sed 's/^ *//;s/ *$//' \| grep -cxE '필수\|선택\|양식 ?번호'` → `0` |
| `F-PL-07-AC5` | 요구사항 ID | `milestone/README.md`에 `REQ-<번호>` 1, `design-spec.md`에 `- 요구사항:` 1 | QA 시나리오 | grep |
| `F-PL-07-AC6` | 단위 테스트 행·원문 경계 | `8-9-close.md`에 `마스터 값 검사` 1, `2>&1` 1, `merge commit SHA` 1. `council/minutes.md`에 `단위 테스트` 1, `.runs/<slug>/` **전체** 줄 그대로 1 | QA 시나리오 | grep |
| `F-PL-07-AC7` | 리뷰 묶음 | `isolation.md`에 `이번에 바뀐` 1(영역 산출물 리뷰 행), `요구 쪽` 1(1단계 설계 리뷰 행) | QA 시나리오 | `grep -n '^\| 영역 산출물 리뷰' isolation.md \| grep -cF '이번에 바뀐'` → `1`, 같은 방식 |
| `F-PL-07-AC8` | 전환·링크 | `git grep -n 'deliverables\.md' <head> -- .` 줄이 모두 `8-9-close.md` 전환 문장(`옛 <영역>/deliverables.md`)뿐. `handoff.md` 템플릿에 `<영역>/deliverables/` 1. `mr_body.py`·`ci/` diff 0 | QA 시나리오 | grep, `git diff --stat ce30217..<head> -- harness/checks/mr_body.py ci/` 빈 출력 |
| `F-PL-07-AC9` | 추적표 생성 | 합성 design(명세 2개: 하나는 `## 9. 개정` 절 AC 표, 머리 `- 요구사항: REQ-001` / 없음), `requirements.md`(REQ-001·REQ-002 유효), qa 파일(`### S1 — AC1`, `### S2 — F-ZZ-02 AC1`, `### S3 — AC2~AC3`), 형식 2 원장, 테스트가 만든 git 저장소(merge commit에 `def test_f_zz_01_ac1_ok`) → 3.6 칸 값이 글자 그대로, `연결 기능 없음: REQ-002` | 테스트 | `test_f_pl_07_ac9_build_table` |
| `F-PL-07-AC10` | 입력 없음 | merge 뒤 검증 행 0 → 테스트 칸 `미확인`. clone 없음 → `미확인`. 판정 행 없음 → `미확인`·`-`. 형식 1 원장 → stderr `형식 밖 원장 무시`, exit 0. `requirements.md` 없음 → 요구사항 칸 모두 `-`, `연결 기능 없음` 줄 없음, stderr `요구사항 정의서 없음`, exit 0. 형식 2 원장에 `### merge 뒤 검증` 절 없음 → exit 2 | 테스트 | `test_f_pl_07_ac10_missing_inputs` |
| `F-PL-07-AC11` | `--check` | 같은 입력 → 0. 한 칸 바꾼 파일 → 1과 그 행. 표지 줄 없음 → 2. 같은 명세 같은 AC ID 두 행 → 2 | 테스트 | `test_f_pl_07_ac11_check_modes` |
| `F-PL-07-AC12` | 재사용 결과 같음 | 같은 issue 본문·원출력(3.6 사례 줄 포함)에 대해 `unit-tests` 행의 결과 줄 셈·결과 = `ac_ids.py` stdout 표의 통과/실패/뺀 것/결과(행마다). 같은 원장으로 `trace.py`가 읽은 판정 = `draft_gate.read_verdicts` 결과 | 테스트 | `test_f_pl_07_ac12_same_counts_as_ac_ids` |
| `F-PL-07-AC13` | 단위 테스트 행·출처 | 원출력 파일 `4-x-1-<sha7>.verify.log`, `--sha` 앞 7자 같음, 원장 MR별 판정 head에 그 SHA → 행 2개(한 AC `있음`·`1 / 0 / 0`, 다른 AC `없음`), exit 1. 둘 다 있으면 0. 파일 이름 SHA7 다름 또는 원장에 SHA 없음 → 모든 행 `미확인`, exit 1. merge 뒤 검증 표 SHA + `8-x-<sha7>` 파일 → 출처 묶임 | 테스트 | `test_f_pl_07_ac13_unit_rows_provenance` |
| `F-PL-07-AC14` | 원출력 없음 | `--verify-log` 없는 경로 → 모든 행 `미확인`, exit 1 | 테스트 | `test_f_pl_07_ac14_missing_log_unconfirmed` |
| `F-PL-07-AC15` | project-plugin 옮김 | 두 번째 문서 branch head에서 아래 "AC15 패턴 표"가 모두 기대대로. `design/project-plugin/deliverables.md` 없음. 요구 쪽 5종은 대상 아님 | 구동 측정 | 실행자 `git -C <doc> grep -c -F '<패턴>' <head> -- <파일>`, `git ls-tree <head> -- <경로>` |
| `F-PL-07-AC16` | R8 그림·기준 | 같은 head: `architecture.md` `## 2. 구성도` 절 안 mermaid 블록의 `flowchart` ≥ 1, `programs.md` mermaid 블록의 `classDiagram` ≥ 1·`sequenceDiagram` ≥ 1. 해당 없음 아닌 문서마다 기준 줄 `<저장소>@<SHA7>`이 행마다 원장 `### MR별 판정 head`의 같은 저장소 행 40자 앞 7자와 같고, 그 표의 이 영역 MR이 모두 기준 줄에 있음. 양성 대조: 저장소 밖 파일의 ```` ```text ```` 블록 안 `classDiagram` → 0, ```` ```mermaid ```` 블록 안 → 1 | 구동 측정 | `awk '/^## /{s=($0=="## 2. 구성도")} /^```mermaid/{m=1;next} /^```/{m=0} s&&m&&/^[[:space:]]*flowchart/{n++} END{print n+0}' architecture.md`(programs는 `s=1`), `grep -m1 '^- 기준:' <파일> \| grep -oE '[a-z0-9-]+@[0-9a-f]{7}'` 행마다 원장 본문 파일과 대조 |
| `F-PL-07-AC17` | 실제 입력 추적표 | 7단계 판정 뒤, 마스터가 받은 이 마일스톤 원장 본문 파일 `L`과 두 번째 문서 branch head의 `design/`으로 판정 head worktree에서 `trace.py build`(`--out` 없음) → exit 0. ① 표 행 수 = `F-[A-Z][A-Z]*-[0-9][0-9].md` 명세에서 `증거 종류` 열이 있는 표의 서로 다른 AC ID 수(trace.py 읽는 범위와 같음) ② 원장 판정 표에 있는 AC마다 표의 판정 칸 = 원장 판정 칸, 다른 행 0 | 구동 측정 | 아래 "AC17 명령" |
| `F-PL-07-AC18` | 분량 예산 | 공통 README "분량 예산" 절 값: 바뀐 단계마다 `milestone/README.md + 단계 파일 + 함께 읽음` `wc -m` ≤ 30,000, `skills/milestone/SKILL.md` ≤ 3,500 | 구동 측정 | `cat <목록> \| LC_ALL=en_US.UTF-8 wc -m` 단계마다 |

AC17 명령 (bash, `D`=두 번째 문서 branch worktree, `L`=원장 본문 파일):

```bash
python harness/checks/trace.py build --design "$D/design" --ledger "$L" > t.md; echo "exit=$?"
grep -cE '^\| [^|]+ \| F-[A-Z]{2,4}-[0-9]{2,} \|' t.md  # 행 수
awk '/^\|/{if(!t){t=1;ok=($0~/증거 종류/);next}} !/^\|/{t=0} t&&ok&&match($0,/^\| `F-[A-Z]+-[0-9]+-AC[0-9]+`/){print substr($0,RSTART+3,RLENGTH-4)}' \
  "$D"/design/*/F-[A-Z][A-Z]*-[0-9][0-9].md | sort -u | wc -l  # 기대 행 수
awk -F'|' '$4~/AC[0-9]/{gsub(/[` ]/,"",$4);gsub(/ /,"",$8);print $4,$8}' t.md | sort > t.txt
awk -F'|' '/^## AC 판정 표/{f=1;next} /^#/{f=0} f&&$2~/AC[0-9]/{gsub(/[` ]/,"",$2);gsub(/ /,"",$7);print $2,$7}' "$L" | sort > l.txt
join l.txt t.txt | awk '$2!=$3' | wc -l  # 0
```

AC15 패턴 표 (두 번째 문서 branch head, `design/project-plugin/deliverables/` 아래):

| 파일 | 패턴 (`grep -c -F`) | 기대 |
| --- | --- | --- |
| `architecture.md` | `## 1. 이것은 무엇인가` · `## 2. 구성도` · `## 변경 이력` · `옛 deliverables.md에서 옮김` · `- 기준:` | 각 1 |
| `programs.md` | `## 1. 기능 목록` · `## 2. 내부 구조` · `## 3. 흐름` · `## 변경 이력` · `project!22 → 17fc7e1`(옛 첫 이력 행) · `- 기준:` | 각 ≥ 1 |
| `manual.md` | `## 1. 사용자` · `## 2. 운영자` · `옛 deliverables.md에서 옮김` | 각 ≥ 1 |
| `screens.md` | `해당 없음 — ` | 1 |
| `database.md` | `해당 없음 — ` | 1 |
| `unit-tests.md` | `## 결과` · `\| AC ID \| 테스트 이름 \| 기준 SHA \|` | 각 1 |

## 6. QA 시나리오

QA 시나리오: [F-PL-07-qa.md](F-PL-07-qa.md).

## 7. 설계 미정

없음.

## 8. 작성자가 정한 것

3.1~3.6의 "정한 값"·이름·칸 규칙 전부.
