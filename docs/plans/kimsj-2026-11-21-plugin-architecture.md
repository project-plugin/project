# Plugin 구조 잡기

- 상태: `completed`
- GitLab 마일스톤: `plugin-architecture` / 작성자: kimsj
- 바뀐 설계 문서: (1단계) / 회의 폴더: [meetings/2026-11-21-plugin-architecture](../meetings/2026-11-21-plugin-architecture/)
- 돌린 작업 방식: `project` 커밋 `7bdbf031781d5bdac9fe6ab0f7dcfa759769c7f0`

## 0. 안건 검토

- 안건: 설계 요청서 [briefs/2026-11-21-plugin-architecture.md](../briefs/2026-11-21-plugin-architecture.md) (인자가 요청서라 brief를 다시 거치지 않음). 입력 project#34, `.runs/plugin-feedback.md`
- 단계: L3 회의 — Plugin 구조 신설, 단계·스킬 재편, 헌법 원칙 6 변경, 역할 신설이 열려 있고 사용자가 구체안을 가져오지 않음
- 사용자가 단계를 바꿨나: 아니오 / 진행 중 올림: 없음
- GitLab 주체: glab kimsj / push kimsj (봇 토큰 설정 없음) — `user.toml`에 `agent_token_item` 없음, 서버 강제 적용 안 됨
- 회의 리포트·착수안: [report.md](../meetings/2026-11-21-plugin-architecture/report.md), 요약 [0-summary.md](../meetings/2026-11-21-plugin-architecture/0-summary.md)
- 사용자 컨펌: 2026-11-21 "컨펌 (권장)". 사용자 결정: 사용성 "시안 한 묶음으로 해 봄 (권장)", 판 고정 "마일스톤 2개 또는 관찰 10건 중 먼저 (권장)", 2~7 지적 고르기 "폐지 (권장)"
- 이 마일스톤의 사람 개입: 2~7 지적 고르기 폐지 결정을 이 마일스톤 진행에도 쓴다. 멈춤은 기존 예외·상한·사용자 몫 결정(반박 blocker·major, 넘김)만
- 문서 issue·branch: doc#59, `docs/59-kimsj` / 원장 doc#60 / 그룹 마일스톤 `plugin-architecture`(id 69)
- 요청서 정정: 3절 복잡도 상한 사실(project-flow에도 있음)

## 1. 설계

- 1단계-A 구조 확인: 2026-11-21 [structure.md](../design/project-plugin/structure.md)(불변 조건 8 → 개념 7 → 절차 → 수단). 사용자 "확정, 1단계-B로 (권장)", 강제 장치 표 "옮김, 11행 (권장)", 분량 "순증 0 이하 (권장)"
- 분량 기준선: `project` 7bdbf03 `wc -m` 합 148,845자(AGENTS·README·rules·council·milestone·skills·agents의 .md)
- 분량 기준 변경: 2026-11-21 전체 합 순증 0 → 한 번에 읽히는 양(단계별 읽는 규칙·늘 읽히는 것이 늘지 않음, 전체 합은 기록만). 사용자 "한 번에 읽히는 양으로 바꿈 (권장)". 계기: 리뷰 r1(CH8·TL4) 새 분량 약 19,000자 추정 vs 줄일 곳 약 5,700자, 다른 워크플로 플러그인들의 단계적 읽기 방식
- 분량 기준 다듬음: 2026-11-21 단계 × 개념 표로 빠진 것 0·안 쓰는 것 0·중복 0 + 단계당 30,000(8·9는 28,000), "늘지 않음"은 뺌. 사용자 "단계에 맞춤으로 다듬음 (권장)", 사용자 말 "context 를 줄이면 압축되서 제대로 행하지 못할꺼고, 너무 커도 … 알맞은 명령이 들어가야". `<base>` 실측 0 31,295·1 31,846·8·9 32,163은 이미 상한 넘음
- 착수안 문구 변경(리뷰 r2 반론자 #1): 디자이너 호출 조건 "화면 마일스톤 1단계에서만" → "시안을 만들거나 고칠 때". 사용자 "시안을 만들거나 고칠 때 (권장)" (2026-11-21)
- 읽는 양 셈법(리뷰 r2 테크 리드 #4): 읽는 컨텍스트마다 — 마스터 단계 목록 30,000(8·9는 28,000), 따로 부르는 역할은 역할 파일+자료 12,000. 사용자 "읽는 컨텍스트마다 (권장)" (2026-11-21)
- r4: 반론자 깨끗함(minor 2), 테크 리드 major 1(N9 6·7에 산출물 리뷰 규칙 빠짐, 같은 유형 세 번째). 사용자 "고치고 판정은 하네스에 (권장)" — 7 산출물 리뷰 컨텍스트를 따로, 컨텍스트별 합 표는 `추정`, 상한 판정은 6·7단계 stage_read.py 실측, 테크 리드는 N9만 재확인 (2026-11-21)
- r5(테크 리드 N9만): N9 해소, 파일 떼기가 만든 major 2(N12 인수인계서 규칙 자리, N13 9 목록에 deliverables 없음)·minor 2. 사용자 "고치고 설계 리뷰 닫음 (권장)" — 4건 고치고 AC8에 옮긴 파일 링크·앵커 검사 추가, 재확인 없이 1단계 끝 승인으로. 문장 자리는 stage_read.py·링크 검사·4단계 리뷰가 잡음 (2026-11-21)
- brief는 0단계가 직접 부름 유지(작성자가 분량 맞추려 안내만으로 바꾼 안을 되돌림). 사용자 "그냥 안줄이면 안되? 그럼 괜찮은거 아냐? 스킬로 만들고 다시 실행하는 것 보다 나을 것 같은데..". 분량은 "0 앞(brief)" 행으로 따로 셈(7bdbf03 14,908)
- 판 고정 대조 명령은 `harness/checks/fixed_tag.sh`로. 사용자 "하네스로 옮김 (권장)"
- 리뷰 수정 회차: r1 고침 1회, r2 고침 2회째, r3 재확인 깨끗하지 않음(major 4: 반론자 #1·#4, 테크 리드 N6·N7) → 사용자에게 올림. 사용자 "예외로 한 번 더 고침 (권장)"(상한 초과 예외, 2026-11-21). 원칙: 빠진 것 0과 상한이 부딪히면 "빠진 것 0 우선 (권장)" — 단계를 나누거나 중복을 줄이고, 그래도 넘으면 분량 예산 예외로 사용자에게
- 리뷰어: 반론자(격리)·QA·테크 리드 셋. 1단계 규칙 상한 2명을 넘어 사용자에게 물음 — "셋 다 부름 (권장)" (2026-11-21)
- 요청서 사실 정정 2: 강제 장치 표는 17행이 아니라 20행(7bdbf03)

- 리뷰 결과·지적 처리: [1단계 요약 회의록](../meetings/2026-11-21-plugin-architecture/1-summary.md). major 16·minor 34 모두 반영, 마지막 판 docs `4e01af8`
- 설계에 추가한 결정: 빠진 것 0 우선, 컨텍스트 12개(1 작성·리뷰·끝, 7 산출물, 8·9 따로), 8·9 상한 28,000 폐지(각 30,000), 합 표는 `추정`·판정은 `stage_read.py` 실측, `milestone/deliverables.md`·`draft-gate.md` 분리, AC8 옮긴 파일 링크·앵커 검사

### 2단계 요약

- 원장: doc#60(이미 있음, 계획 절만). 2단계에 일감 표를 채운다. 계약: 해당 없음(저장소 하나)
- 설계@SHA: docs `4e01af8`. 기준 project `7bdbf03`. `verify`: `project.toml` `[verify] project`(ruff C901 ≤ 10 + harness 단위 테스트). 복잡도 상한: C901 ≤ 10

| 순서 | 유형 | 기능 | AC | CP | 바꿀 경로(주) | depends_on | 모델(마스터 판단) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ① | feature | F-PL-11 구조·헌법·원칙 6·원장 스키마·읽는 양·판 고정 | F-PL-11-AC1~AC12 | CP-6·8·12·19 | `AGENTS.md`, `README.md`, `STRUCTURE.md`, `harness/stage_read.{py,toml}`, `harness/checks/{draft_gate.py,fixed_tag.sh}`, `milestone/templates/{milestone-ledger,observation}.md`, `templates/project.toml`, `harness/tests/` | 없음 | Opus 5.5 high — 하네스 코드·스키마 계약 |
| ② | feature | F-PL-12 입구 스킬 4·단계 파일 재배치·멈춤·데모·G7 | F-PL-12-AC1~AC12 | CP-1·6·11·13 | `skills/{intake,design,run,close,milestone}/`, `milestone/README.md`, `milestone/stages/*`, `milestone/{deliverables,draft-gate,parallel}.md`, `council/{isolation,tool-check}.md`, `harness/checks/draft_gate.py`(G7) | ① | Opus 5.5 high — 문장 옮기기에서 빠짐이 되풀이된 지점 |
| ③ | feature | F-PL-13 품질 축·v0 구조 절·디자이너·UX 기준서·ui-mockup | F-PL-13-AC1~AC12 | CP-16·18 | `rules/{quality-axes,ux-principles,engineering-principles}.md`, `council/roles/designer.md`, `milestone/templates/design-v0.md`, `skills/ui-mockup/`, `templates/mockup/`, `templates/design-systems/moduops/mockup/` | ② | Sonnet 5.5 high — 규칙 문서 |
| ④ | bugfix | project#34-4 QA 시나리오 에이전트 도구, #34-6 ac_ids 메시지·install --help | 처분 표(F-PL-12-AC12) | — | `agents/`, `harness/checks/ac_ids.py`, `harness/install.py` | ③ | Sonnet 5.5 medium — 작은 수정 |

- 경로가 겹쳐(단계 파일 `함께 읽음` 줄, `draft_gate.py`) 차례로 쌓음, 동시 구현 없음
- merge 순서: 첫 문서 MR(doc#59) → ① → ② → ③ → ④ → 두 번째 문서 MR(관찰 파일·시험 계획·v5 시안·워크스루 기록, 6단계 마스터) → 세 번째 문서 MR
- 6·7단계: `stage_read.py` 실측으로 컨텍스트 상한 판정, 넘으면 빠진 것 0 우선 순서로(예외는 사용자)

- 1단계 끝 승인: 2026-11-21 사용자 "승인, 2단계로 (권장)"(설계 docs `9edeb03`, 2단계 요약 함께)

## 2. 마일스톤 원장

진행 중 상태는 원장 doc#60에 있다. 2026-11-21 일감 표·AC 판정 표(36행) 채움, 보낸 본문과 받은 본문 같음.

| 유형 | 기능 ID | 저장소 issue | depends_on | 에이전트 |
| --- | --- | --- | --- | --- |
| feature | F-PL-11 | project#35 | 없음 | implementer, Opus 5.5 high |
| feature | F-PL-12 | project#36 | project#35 | implementer, Opus 5.5 high |
| feature | F-PL-13 | project#37 | project#36 | implementer, Sonnet 5.5 high |
| bugfix | - | project#38 | project#37 | implementer, Sonnet 5.5 medium |

- 겹침이 있어 차례로 쌓음(동시 구현 없음). merge 순서: 첫 문서 MR → #35 → #36 → #37 → #38 → 두 번째 문서 MR → 세 번째 문서 MR
- `verify`: `[verify] project`, 복잡도 상한 C901 ≤ 10. 계약 해당 없음. 기능 라벨 F-PL-11~13 새로 만듦
- #38 #34-4 호출 방식(마스터가 정한 문장): 시나리오를 쓰는 QA는 쓰기 도구가 있는 하위 에이전트에 `qa` 역할 파일을 넘기고, 판정 QA는 읽기 전용 그대로. 에이전트 도구 목록은 바꾸지 않음

### 2단계 요약과 대조

| 항목 | 요약 | 결과 | 같음/다름 |
| --- | --- | --- | --- |
| 원장 | doc#60 일감 표 채움 | 채움 | 같음 |
| 일감 수·유형 | feature 3 + bugfix 1 | 같음 | 같음 |
| AC | 기능마다 AC1~12 | #35·#36·#37에 각 12 | 같음 |
| AC ID가 두 issue에 걸침 | 0 | 0 | 같음 |
| CP | ① 6·8·12·19 / ② 1·6·11·13 / ③ 16·18 | 같음 | 같음 |
| 설계@SHA | `9edeb03` | `9edeb03` | 같음 |
| verify·복잡도 상한 | `[verify] project`, C901 ≤ 10 | 같음 | 같음 |
| 바꿀 경로 | ①에 하네스·헌법 / ②에 스킬·단계 파일 재배치(`deliverables`·`draft-gate`·`parallel`·`tool-check`·`isolation`) | 재배치는 명세 F-PL-11 3.5에 있어 ①로 옮김. ②는 스킬·멈춤·데모·G7 | 다름 — 사용자 "승인, 구현 시작 (권장)" (2026-11-21) |
| 모델 | Opus / Opus / Sonnet high / Sonnet medium | 같음 | 같음 |
| depends_on과 merge 순서 | ①→②→③→④ 차례로 | 같음 | 같음 |
| 계약 | 해당 없음 | 해당 없음 | 같음 |

## 3~5. 구현·검수·MR

| 저장소 issue | MR (Draft) | head | 리뷰 회차 | 요약 회의록 |
| --- | --- | --- | --- | --- |
| project#35 | !31 | `20c3530` | r1~r3 | [4-project-summary](../meetings/2026-11-21-plugin-architecture/4-project-summary.md#project35-f-pl-11) |
| project#36 | !32 | `5f6a566` | r1~r2 | 같은 파일 #36 절 |
| project#37 | !33 | `8dee8a2` | r1~r2 | 같은 파일 #37 절 |
| project#38 | !34 | `a86f80a` | r1 | 같은 파일 #38 절 |

- 2026-11-21 첫 문서 MR doc!44 merge(사용자, merge commit `d0da55f`, 설계@SHA `9edeb03` 보존)
- 설계에 추가한 결정(구현 중, 마스터): `parallel.md`(K5)를 6·7·7 산출물·9 컨텍스트에 더함("빠진 것 0 우선") — structure.md 10절 반영 `767757a`. `fixed_tag.sh` 설치판 읽기 실패는 멈춤(4단계 r1 major) — 설계 사본 `8319fe1`
- paths 추가(마스터, 옮긴 절 링크·옛 문장 한 줄): #35 `milestone/backlog.md`·`rules/git-workflow.md`·`tools/mockup/README.md` / #36 `README.md` / #37 `council/roles/frontend.md`·`milestone/templates/design-spec.md`·`templates/tone-and-manner.md` / #38 `README.md`·`skills/brief/SKILL.md`
- 마스터 실수(4단계 AC ID 검사가 모두 잡음, exit 2): issue 본문 AC 행 표 구분 오류(#36 AC11·#37 AC2, 명세의 `\|`를 열로 나눔), #37 `AC ID 검사: 해당 없음` 줄 빠짐, #38 AC 칸 백틱 `-`·표 밖 행. 모두 본문 고침 뒤 같은 head에서 실행자가 다시 돌려 exit 0. 회고 관찰 후보: 2단계에 issue 본문을 올리기 전 AC ID 검사를 미리 돌림
- 마스터가 리뷰 지적을 잘못 확정한 1건(#36 r1 #1, grep 출력을 잘라 봄) — 구현자 반박 받아들임, 회의록에 적음

## 6~7. 구동·검증, QA

project 판정 head `a86f80a8972491ec58ca865508b125556ad4fe83`(쌓인 맨 위 !34, !31~!33은 갈음). 실행자 Sonnet 5.5, QA 판정 Opus 5.5 격리 호출(밖 읽기 0). 원출력은 실행 폴더 `qa-run/`·`raw/7-*`(커밋하지 않음). AC 행·증거 링크는 [원장 doc#60](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/issues/60) AC 판정 표가 원본.

| 기능 ID | AC ID 또는 시나리오 # | 실행 방법 (명령) | 결과 | 판정 |
| --- | --- | --- | --- | --- |
| F-PL-11 | AC1~AC12 (S1~S13) | `F-PL-11-qa.md` 시나리오, 6단계 구동 `stage_read.py --root .` | 3회차에 12개 모두 통과 | 통과 |
| F-PL-12 | AC1~AC12 (S1~S12) | `F-PL-12-qa.md` 시나리오, S3은 새 세션 8개 | 11 통과, AC3 intake만 READ_FIRST | 11 통과, AC3 면제 |
| F-PL-13 | AC1~AC12 (S1~S12) | `F-PL-13-qa.md` 시나리오, v5 시안·워크스루 기록 | 3회차에 12개 모두 통과 | 통과 |

반려:

| 기능 ID | 회차 | 원인 분류 | 돌아간 곳 | 처리 |
| --- | --- | --- | --- | --- |
| F-PL-11 | 1·2 | QA 쪽 오류(pathspec 넓음, base 대조 없음) | 6단계 | 시나리오 고침(docs `6ac9843`·`985d643`), 두 번째는 사용자 "시나리오 고치고 보충 측정으로 판정 (권장)" |
| F-PL-12 | 1 | QA 쪽 오류(완료 조건 고침) — AC3·AC12 | 6단계 | 사용자 "AC 정의 고치고 다시 시험 (권장)", "AC를 승인한 요약에 맞춤 (권장)" |
| F-PL-12 | 2 | QA 쪽 오류·설계 빈칸(AC3 읽기 전용 목록, run 시험 불가) | 6단계 | 사용자 "세 스킬 재판정, run은 면제 (권장)" |
| F-PL-12 | 3 | 설계가 틀림(Bash 읽기 판정을 명령 목록으로) | - | 사용자 "AC3 면제, 측정 방식은 관찰로 (권장)" — 면제 head `a86f80a`, 관찰 1행 |
| F-PL-13 | 1·2 | QA 쪽 오류(범위·대조·표 측정·음성 대조 입력) | 6단계 | 시나리오 고침, 두 번째는 위와 같은 사용자 결정 |

- 구현 결함 0건. 미확인·실패는 모두 시나리오나 AC 정의 쪽이었다.
- 재QA 판정자 재사용: 없음(회차마다 새 격리 호출, 바뀐 시나리오만 다시 돌림).
- 실행자 사고 2건(마스터가 잡음): 공용 scratchpad를 써서 다른 기능 결과를 덮어씀 → 다시 돌림, 이후 모든 실행자는 `$RUN` 아래만 씀. 권한에 막힌 Bash를 "돌았다"고 보고함 → tool_result `is_error`로 확인, 이후 실행 여부는 `is_error`로만 적게 함.
- Draft 게이트: 마스터 실수 2건(원장 head 칸 7자, 면제 행 판정 칸 `면제`)을 미리 돌려 잡음. A5(갈음 자손 issue에 조상 `depends_on` 직접 없음)는 사용자 "#38에 조상 셋 적고 관찰로 (권장)" → #38 본문 고침, 관찰 1행. 갈음은 사용자 "a86f80a 판정으로 갈음 (권장)". 네 MR exit 0 뒤 Draft 해제(원장 Draft 게이트 줄).
- 비용: 7단계 중 추정 $145를 넘어 사용자에게 물음 — "계속 진행 (권장)"(상한 약 $235).
- minor follow-up: 없음. / 확인한 것: 위 판정과 게이트. / 확인하지 않은 것: run 스킬 통합 시험(진행 중 마일스톤이 필요, 면제).
- 영역 산출물 (project-plugin, 판정 head `a86f80a`, 이 MR): `architecture`·`programs`·`manual` 갱신함(기준, 용어, 구성도, 흐름, 기능 표, 운영자 설정 키·검사·자주 나는 문제), `unit-tests` 갱신함(`trace.py unit-tests` 행 4개, 출처 표), `screens`·`database` 안 함(화면·DB 없음). 인수인계서 갱신함(Plugin 행, 기능 목록, 시점 문구). 리뷰: 반론자 격리 r1(major 미확인 1은 코드 대조로 결함 아님, minor 6 반영) → r2 재확인(minor 3 더 반영) → r3 작은 변경 깨끗한 라운드, 끝남. `manual.md` 운영자 절 바뀜 → 실행자가 읽기·검사 명령을 판정 head에서 돌림, 다른 줄 0(상태 바꾸는 명령 6개는 안 돌림).

## 8. merge

- merge한 사람: 사용자(kimsj), 2026-11-21. 순서: project!31(`c47bf22`) → !32(`5dc8d7f`) → !33(`db49e32`) → !34(`45d3195`) → doc!45(`7d202a6`). 모두 merge commit, squash 없음. 쌓인 아래 MR 셋은 Draft 게이트 갈음 줄로 판정 head `a86f80a`를 채움(사용자 "a86f80a 판정으로 갈음 (권장)").
- merge 뒤 검증: merge commit 넷에서 verify exit 0(75·81·81·83 OK), AC ID 검사 exit 0 — [원장 merge 뒤 검증 표](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/issues/60). issue #35~#38 닫힘, source branch 삭제 확인.
- 인수인계서: 갱신함(doc!45).
- 통합 테스트: 미실시.

결과 데모 (merge 지점 안. 판정 칸을 바꾸지 않음):

| 과업 | 장면 ID | 본 것 | 사용자 문구 |
| --- | --- | --- | --- |
| F-PL-11 새 규칙이 어디에 붙나·읽는 양 | 명령 `python3 harness/checks/stage_read.py --root .` @ `45d3195` | 마스터 컨텍스트 12개·디자이너·늘 읽힘 모두 빠진 것·안 쓰는 것·중복 0, exit 0. 마스터 8이 29,992 / 30,000 | "데모 확인, 회고 진행 (권장)" |
| F-PL-12 입구 넷 | `skills/{intake,design,run,close}`, README 단계 표 `입구` 칸 | 네 스킬 폴더와 단계마다 입구 칸 | 같음 |
| F-PL-13 품질 축·과업에서 출발한 시안 | `rules/quality-axes.md` 축 표, v5 장면 S-001~S-010 | 축/잴 수단/주체/단계/통과 기준/한계 표, 장면 PNG 10장과 워크스루 기록 | 같음 |

## 측정

- 사람 개입(대화에서 받은 결정): 0단계 착수안 승인 1, 1단계 설계 미정·예외 9(리뷰어 셋, 호출 조건, 분량 기준 3회, 상한 예외, 하네스 판정, 빠진 것 0 우선, 리뷰 닫음), 1단계 끝 승인 1, 2단계 요약 승인 1, 첫 문서 MR merge 1, 7단계 완료 조건·시나리오 결정 5(AC3 3회, AC12, 보충 측정), 예산 초과 1, Draft 게이트 2(갈음, A5), merge 1(구현 넷·문서), 데모 1. 2~7단계 지적 고르기 0(폐지 운영대로).
- issue별 회차(구현 / 4단계 리뷰 / QA 반려): #35 1 / 3 / 2(QA 쪽 오류), #36 1 / 2 / 3(완료 조건 고침 1, QA 쪽 오류·설계 빈칸 1, 설계가 틀림 1), #37 1 / 2 / 2(QA 쪽 오류), #38 1 / 1 / 0.
- 원인별 반려: 구현 결함 0, QA 쪽 오류 5, 완료 조건 고침 2(AC3·AC12), 설계 빈칸 1, 설계가 틀림 1. 반복 원인은 QA 쪽 오류(양성·base 대조 누락, 측정 범위가 넓음) — 시나리오 작성법 승격 후보.
- 놓친 결함(8단계 사람 diff·데모): 0.
- 검토 단계: L2(구조 변경), 바뀐 횟수 0.
- 멈춤 사유: 예외만 — 1단계 상한, 7단계 완료 조건 변경, 같은 기능 두 번째 QA 쪽 오류, 비용 초과, 게이트 입력.
- 읽은 규칙: 6단계 실측(`stage_read.py`) 마스터 최대 29,992자(8), 역할 designer 7,319자, 늘 읽힘 3,796자.
- 보고만 단계 뒤 재작업: 0.
- 어긴 지시문(마스터):
  - issue 본문 형식 실수 3건(#36·#37 AC 행 표 구분, #37 `AC ID 검사` 줄 빠짐, #38 백틱 `-`) — 4단계 AC ID 검사가 모두 잡음.
  - 두 번째 문서 MR을 4단계 시작 때 만들지 않고 7단계 산출물 뒤에 만듦, Draft로 두지 않음(구현 MR merge 전) — `deliverables.md`·`8-9-close.md`.
  - 원장 AC 행 head 칸을 7자로 적음, 면제 행 판정 칸에 `면제` — Draft 게이트를 미리 돌려 잡음.
  - 원장 `갱신:` 줄을 UTC 형식 아닌 글로 한 번 씀 — 다음 쓰기에서 고침.

## 비용

대화 기록 토큰 × 단가 추정(마일스톤 시작 2026-11-20T15:41Z 이후, 이 세션과 하위 에이전트): 마스터 Opus 5.5 약 $76, 하위 Opus 5.5 약 $114(리뷰어·QA 판정·반론자·구현자·디자이너), 하위 Sonnet 5.5 약 $15(실행자·구현자). 합 약 $205. 착수 추정 $110~145 → 7단계에서 초과, 사용자 "계속 진행 (권장)"(상한 약 $235).

## 9. 회고와 승격

2026-11-21 사용자 회고 승인: "승인, 원문 삭제 (권장)".

| 고른 것 (사용자) | 어디로 |
| --- | --- |
| 디자이너 에이전트 파일 | [project#39](https://gitlab.am.micube.dev/kimsj/project/-/issues/39) 1 |
| QA 시나리오 대조 줄 검사 | project#39 2 |
| Draft 게이트 A5 `depends_on` 사슬 | project#39 3 |
| 2단계 issue 올리기 전 AC ID 검사 | project#39 4 |

- 고르지 않은 관찰(F-PL-12 AC3 측정 방식, run 통합 시험 자리, `trace.py`, 실행 폴더 `<MR>`)은 관찰 파일에만 남음.
- 승격 대기 "동시 구현 상한": 조건 참(쌓인 MR 넷). 사용자 "그대로 두기 (권장)" — 동시 구현은 없었고 차례로 쌓았음. 표 행은 그대로.
- 판 고정: 사용자 "고정 (권장)" → 태그 `plugin-fixed-1` = project `45d3195f9160e5a7d16a821f8dba75e6b7a300c2`(merge된 dev), `project.toml` `[plugin] fixed_tag`. 설치판 갱신(`/plugin marketplace update project` → `/reload-plugins`)은 사용자 몫, 회고 때 설치판은 `e0bf11a`.
- 원문 삭제: 승인 뒤 `.runs/plugin-architecture/` 전체를 지움. 지우기 전: 파일 12,185개(대부분 worktree 32곳의 `node_modules`), 219M. 요약 회의록·이 기록·원장은 남음. 단위 테스트 행은 두 번째 문서 MR(doc!45)의 `unit-tests.md`에 있음.

| 요약 | 원문 blocker·major 지적 수 | 결정 표 행 수 |
| --- | --- | --- |
| 0 안건 검토 [0-summary](../meetings/2026-11-21-plugin-architecture/0-summary.md) | 0 · 11 | 16 |
| 1 설계 리뷰 [1-summary](../meetings/2026-11-21-plugin-architecture/1-summary.md) | 0 · 16 | 17 |
| 4 검수 #35 [4-project-summary](../meetings/2026-11-21-plugin-architecture/4-project-summary.md) | 0 · 2 | 6 |
| 4 검수 #36 | 0 · 1 | 7 |
| 4 검수 #37 | 0 · 3 | 5 |
| 4 검수 #38 | 0 · 0 | 4 |
| 7 QA 판정(3회차까지) | 원장 반려 이력 9행(major) | 이 기록 6~7절 반려 표 5행 |
| 7 산출물 리뷰 r1~r3 | 0 · 1(미확인, 결함 아님) | 이 기록 6~7절 산출물 줄 |
- 비용·모델: 마스터 Opus 유지. 비용 대부분이 하위 Opus(리뷰·QA 판정 회차)였고, 7단계 QA 쪽 오류 재측정이 늘린 몫이 큼 → 승격 2로 줄임.
- AC ID를 테스트 이름에 씀: F-PL-11 AC5·AC6·AC12, F-PL-12 AC6(`test_f_pl_1x_acN_*`), 나머지 AC는 QA 시나리오.

원장 일감 표 최종본:

| 유형 | 기능 ID | 저장소 issue | depends_on | 에이전트 | branch | MR | 단계 | 회차 | 상태 | 멈춤 사유 | 결과 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| feature | F-PL-11 | project#35 | 없음 | implementer, Opus 5.5 high | `feature/35-kimsj` | !31 | 8 | 1 / 2 / 0 | merge | - | merge |
| feature | F-PL-12 | project#36 | project#35 | implementer, Opus 5.5 high | `feature/36-kimsj` | !32 | 8 | 1 / 1 / 0 | merge | - | merge |
| feature | F-PL-13 | project#37 | project#36 | implementer, Sonnet 5.5 high | `feature/37-kimsj` | !33 | 8 | 1 / 1 / 0 | merge | - | merge |
| bugfix | - | project#38 | project#37, project#36, project#35 | implementer, Sonnet 5.5 medium | `feature/38-kimsj` | !34 | 8 | 1 / 0 / 0 | merge | - | merge |
