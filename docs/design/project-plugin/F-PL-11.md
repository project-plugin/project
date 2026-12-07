# F-PL-11 구조와 변경 관리

- 상태: `draft` (r5: 1단계 r4 지적 반영)
- 작성: 2026-11-21, kimsj (작성자: 1단계 작성자, 테크 리드 관점) / 리뷰:
- 깊이: 깊음
- 개념: K7(변경 관리), K3(원장 스키마)
- 영역 설계: [project Plugin 설계](README.md), 확정 구조 [structure.md](structure.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청
- 읽는 계약: 원장 본문 형식([ADR-008](../../adr/ADR-008-project-plugin-glab-read-and-ledger-format.md)), 과제 설정 `project.toml`
- 변경 예상 지점: CP-6, CP-8, CP-12, CP-19(새)
- ADR: [ADR-012](../../adr/ADR-012-project-plugin-structure.md)
- 근거: [0단계 요약](../../meetings/2026-11-21-plugin-architecture/0-summary.md) 결정 1~3·6·13, 사용자 결정 2026-11-21(컨텍스트마다)

## 1. 목적

새 규칙은 "어디에 붙나"로 판단하고, 한 번 실수는 관찰로, 시험 중엔 판을 고정한다.

## 2. 입력과 출력

| 구분 | 항목 | 위치 | 누가·언제 |
| --- | --- | --- | --- |
| 출력 | 구조 문서, 하네스 데이터 | `project/STRUCTURE.md`, `harness/stage_read.toml` | 구현 ① |
| 출력 | 관찰 양식 | `milestone/templates/observation.md` | 구현 ① |
| 출력 | 관찰 파일, 시험 계획 | `[docs] observations`(이 과제 `design/project-plugin/observations.md`), 같은 폴더 `test-plan.md` | 마스터, 6단계 두 번째 문서 branch |

### 새 수단 3문

| 수단 | ① 붙는 I·K | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| `STRUCTURE.md` | I1~I8, K1~K7 | 아니오(구조 절 없음) | AGENTS "이 폴더 구성" 표 → 링크 |
| 관찰 양식·파일 | K7, I7 | 표 위반 기록 열 | 그 열과 지시문 8행 |
| 원장 스키마 블록 | K3, I1 | 템플릿 머리 주석 | 코드의 값 목록, G14·G15 |
| 판 고정 키·`fixed_tag.sh` | K7, I7 | 아니오 | 없음 — 새 단계(시험) 자리 |
| `stage_read.py`·`.toml` | K7, I1 | `bundle.py`는 묶음 복사용(글자 세기·`RULE_LIMIT`만 씀) | 분량 손 측정, QA 측정 스크립트 |

## 3. 동작

### 3.1 구조 문서

- `STRUCTURE.md`(사람이 읽음): 네 층, 층 규칙, I1~I8(잴 방법), K1~K7(붙는 I·원본 파일 = 규칙이 있는 파일), 확장 지점(structure.md 5절), 3문은 AGENTS 원칙 6 링크. 2,500자 이하.
- `harness/stage_read.toml`(하네스만 읽음): 파일 → 개념, 컨텍스트 → 개념(structure.md 10절). 일하는 에이전트는 읽지 않는 하네스 입력이라 읽는 양에 세지 않는다.

### 3.2 헌법 원칙 6 개정

- 본문을 "늘리기 전 3문"으로: ① 붙는 불변 조건·개념 ID ② 있는 것으로 되나 ③ 지우거나 합칠 것("없음 + 이유"). 하나라도 비면 더하지 않는다. 붙을 곳이 없으면 구조 변경 → ADR.
- 27행 "…행을 두고 위반 기록…" → "지시문이 어겨지면 관찰 파일에 한 행을 쓴다. 승격은 사람이 회고에서 3문을 채운 것만 고른다"(I4).
- `8-9-close.md` 9절 "위반 기록에 옮기고" 문장 → "어긴 지시문은 관찰 파일에 쓰고, 승격 후보는 3문을 채운 것만".

### 3.3 강제 장치 표와 관찰 파일

- 강제 장치 표는 강제 장치가 있는 행만(7절 20 → 11, + `stage_read.py`·`fixed_tag.sh` = 13). 12·13은 "원장 스키마 검사" 한 행. `개념` 열(K ID) 추가, `위반 기록` 열 삭제.
- `README.md` 81행 머리 문단 "② 한 번 이상 어겨진 지시문…승격 후보다" → "행은 강제 장치가 있는 규칙만 둔다. 어겨진 지시문은 관찰 파일에 쓴다(AGENTS 원칙 6)".
- 관찰 파일로 옮김: 지운 지시문 8행의 위반 기록 8건 + 남는 행(Draft 게이트 1, G14 1, G15 1, bundle.py 3) 6건 = 14행, `옮김` 표시. `milestone-log.md` "위반 기록으로 옮긴다" → "관찰 파일로".
- 필수 칸: 마일스톤, 단계, 분류, 증거 위치, 인용한 설계 위치, 분류 근거, 날짜, 판(태그 또는 `옮김`). 분류 4종: `설계대로 안 됨` / `설계 빈칸` / `설계가 틀림` / `한 번 실수`.

### 3.4 원장 검사를 템플릿 스키마로

- `draft_gate.py` 안에서 한다. 스키마 블록: 원장 템플릿 머리 HTML 주석 안 `스키마 <형식 번호>:` 줄 아래, 한 줄 = `<절 제목> | <열> | <값 / 값 …>` 또는 `… | 형식 <정규식>`. 형식 번호마다 블록 하나.
- 범위: `## 일감` 표 열 이름·`유형`·`상태`·`MR`, `### MR별 판정 head` `관계`, `## AC 판정 표 (정본)` 열 이름·`판정`.
- 값 목록을 바꾸면 형식 번호를 올리고 블록을 더한다(ADR-008). 게이트는 `원장 형식:` 번호로 블록을 고르고, 없으면 exit 2.
- 동작을 가르는 값(`관계` 같음·갈음, `판정` 통과·실패·미확인)은 코드에 두고, 블록 값과 어긋나면 exit 2.
- G14·G15는 검사 ID `원장 스키마` 하나로. 어긋나면 exit 2, 메시지에 허용 값(project#34-7).

### 3.5 분량: 읽는 컨텍스트마다 (사용자 결정 2026-11-21)

- **빠진 것 0이 상한보다 앞선다**(사용자 "빠진 것 0 우선"): 필요한 규칙을 빼서 상한을 맞추지 않는다. 넘으면 ① 컨텍스트를 나누고 ② 그 목록 안 중복을 줄이고 ③ 그래도 넘으면 분량 예산 예외(사용자 승인).
- 줄일 곳(절·실측 자수)·컨텍스트별 목록·합은 [structure.md](structure.md) 9·10절. 합은 손셈 `추정`이고 확정값이 아니다. 상한 판정은 구현 뒤 `stage_read.py` 실측(AC8, 6·7단계)으로 하고, 넘으면 위 순서대로.
- 읽는 목록 원본은 단계 파일 머리 `함께 읽음:` 줄. 한 단계 파일이 컨텍스트 여럿이면 `함께 읽음(<구간>):` 줄마다 하나(1 `작성`·`리뷰`·`끝`, 8-9 `8`·`9`). 7단계 판정 뒤 영역 산출물 리뷰는 단계 파일 `milestone/deliverables.md`의 `7 산출물`. README 단계 파일 표는 `| 단계 | 파일 | 입구 |`(0단계 ① 앞 `brief`는 `0 앞` 행). 상한 수치(30,000·늘 읽힘 4,195·입구 스킬 1,000)는 README 분량 예산 한 곳, 규칙 사본 상한은 `isolation.md` 링크(README `12,000` 지움).
- `harness/checks/stage_read.py --root <project 폴더>`(필수) `[--limit-approved <사용자 문구>]`. 마스터(README + 단계 파일 + `함께 읽음` 줄 + `입구`)와 `.toml` 역할(역할 파일 + `함께 읽음:`) 컨텍스트를 잰다. 표·`.toml`·분량 예산을 못 읽으면 exit 2.
  - 빠진 것: 컨텍스트 개념마다 `STRUCTURE.md` K 원본이 목록(조건부 빼고)에 없으면 exit 1 `빠진 것`.
  - 안 쓰는 것: 목록 파일(조건부 포함)의 `.toml` 붙는 개념이 컨텍스트 개념에 없으면 exit 1. `rules/`·`council/roles/` 파일마다 개념 ≥ 1.
  - 중복: 목록 안 두 파일에 같은 줄(structure.md 9절, 40자 이상)이면 exit 1.
  - 상한(조건부 포함, 마스터 분량 예산·역할 `bundle.RULE_LIMIT`·늘 읽힘): 넘으면 exit 1 `예외 필요: <컨텍스트> <초과 자수>`. `--limit-approved`가 있으면 0으로 두고 그 문구를 찍는다.
- 조건부 파일은 `함께 읽음` 줄 `조건부:` 뒤(지금 없음).
- 재배치: README `## 병렬` → `milestone/parallel.md`, `## 옮긴 절` 삭제, `isolation.md` `## 툴 확인 시험` → `council/tool-check.md`, `6-7-verify.md` `### Draft 게이트` → `milestone/draft-gate.md`, `8-9-close.md` `### 영역 산출물`·인수인계서 두 줄 → `milestone/deliverables.md`. 옛 앵커 링크와 옮긴 파일 안 상대 링크·앵커는 새 위치로.

### 3.6 ADR 대상 확대

`engineering-principles.md` 8절 대상에 "Plugin 불변 조건·개념(`STRUCTURE.md`)의 추가·삭제·의미 변경".

### 3.7 판 고정

- 고정 판 = 회고 승인 뒤 merge commit의 태그 `plugin-fixed-<n>`, 이름은 과제 설정 `[plugin] fixed_tag`.
- 0단계 첫머리에 과제 저장소(또는 workspace 루트)에서 `bash <Plugin clone>/harness/checks/fixed_tag.sh`(#69: Plugin clone은 스크립트 위치에서, 과제 설정은 지금 폴더의 `git config project.config`, 없으면 `docs/project.toml`). 본문은 [fixed_tag.sh](fixed_tag.sh)(1단계 설계 때 글자, 지금 본문의 원본은 `harness/checks/fixed_tag.sh`, Python ≥ 3.11). 설치판(`installed_plugins.json` `plugins["project@project"]` 중 `scope`가 `user`인 항목의 `installPath`, 키는 2026-11-21 실제 파일로 확인)이 있으면 `skills`·`agents`를 태그 tree와 비교한다.
- exit 1(`다름`·`태그 없음`·`설치판 어긋남`·`설정 못 읽음`)이면 멈춤(예외), `없음`·`같음`은 0.
- 고정 중엔 blocker(재현 명령이 있고 시험을 못 이어감)만 수정 MR 하나로 고치고 태그 번호를 올린다(같은 고정 기간).
- 고정 끝 = 시험 마일스톤 2개 완료 또는 관찰 10건 중 먼저. 둘 다 고정 기간 첫 태그(`test-plan.md` `고정 판` 절) 이후로 세고 blocker 수정으로 0이 되지 않는다. 관찰은 새 행만(`옮김` 제외), 과제가 여럿이면 합.

### 3.8 시험 계획 문서

- `test-plan.md` `##` 제목 7개(글자 그대로): `고정 판` / `시작 대조` / `blocker 예외` / `고정 끝` / `관찰 양식과 분류` / `시험 마일스톤 고르기`(화면·여러 저장소·쌓인 MR·데이터 날짜 출처) / `시험 뒤 항목`(분류별 건수, 3문 거친 추가 수, 분량 변화).

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 분류가 갈림 | 근거 칸에 두 안, 고정 끝에 사람이 고름 |
| `[docs] observations` 없음 | 사용자에게 물어 설정에 넣음 |
| 고정 중 blocker 아닌 결함 | 관찰 한 행 |
| 컨텍스트 상한 넘음 | 3.5 순서(나누기 → 중복 줄이기 → 예외) |

## 5. 완료 조건 (원본)

`<head>` = 쌓인 구현 MR 맨 위 head, `<base>` = `7bdbf03`, `<docs head>` = 두 번째 문서 branch head. grep은 `git grep -c -F`. "0" 기대는 `<base>`에서 1 이상(대조).

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-11-AC1` | 구조 문서 | `STRUCTURE.md` ≤ 2,500자, `I1`~`I8`·`K1`~`K7` 각 1 이상, K 행마다 `I[1-8]`·원본 칸 경로. 확장 지점 `템플릿`·`rules 기준서` 행. `stage_read.toml` 컨텍스트 12(마스터 11 + `designer`) | QA 시나리오 | `wc -m`, grep, awk |
| `F-PL-11-AC2` | 원칙 6·회고 칸 | `AGENTS.md`에 `붙는 불변 조건`·`있는 것으로 되나`·`지우거나 합칠` 각 1, `행을 두고 위반 기록`·`위반 기록이 두 개가 되면` 0. `8-9-close.md`에 `3문` 1, `위반 기록에 옮기고` 0 | QA 시나리오 | grep |
| `F-PL-11-AC3` | 강제 장치 표 13행 | 데이터 행 13, `없음` 0, 행마다 `K[1-7]`, 머리 `위반 기록` 0. README `한 번 이상 어겨진 지시문` 0. `milestone-log.md` `위반 기록으로 옮긴다` 0·`관찰 파일` 1 | QA 시나리오 | 표 행 셈, grep |
| `F-PL-11-AC4` | 관찰 양식·파일 | `observation.md`에 필수 칸 8개·분류 4종. `<docs head>` 관찰 파일 `옮김` 행 = 14, 행마다 분류 4종 중 하나·근거 | QA 시나리오 | grep, 표 행 셈 |
| `F-PL-11-AC5` | 원장 스키마 | exit: (a) 템플릿 사본에 `스키마 3` 블록(상태 값 하나 더함) → 형식 3 원장 0, 같은 값 형식 2 원장 2 (b) 블록 `관계` 값에 `X` → 2 (c) 스키마 블록 없음 → 2 (d) 관계 칸 잘못된 값 → 2, 메시지에 `같음`·`갈음` (e) 모르는 열·열 순서 바꿈 → 0, 형식 줄 없음 → 2(CP-12) | 테스트 | `test_f_pl_11_ac5_*` |
| `F-PL-11-AC6` | 값 원본 하나 | `draft_gate.py`에 `"Ready", "merge"`·`G14`·`G15` 0. `git diff --name-only --diff-filter=A <base>..<head> -- harness/checks/`가 `fixed_tag.sh`·`stage_read.py` 두 줄. `harness/tests` exit 0 | 테스트 | grep, git diff, pytest |
| `F-PL-11-AC7` | ADR 대상 | `engineering-principles.md` 8절에 `불변 조건`·`STRUCTURE.md` 각 1 | QA 시나리오 | grep |
| `F-PL-11-AC8` | 컨텍스트마다 | `stage_read.py --root <head>` exit 0(열두 컨텍스트 세 검사 0·상한 안, 늘 읽힘 ≤ 4,195), `--root <base>` exit 2. 2단계 합 = 네 파일 `wc -m`(대조). README 단계 파일 표 머리 `입구` 1·`함께 읽음` 0, `30,000`·`4,195` 각 1, `12,000` 0. 옛 앵커 `README.md#병렬`·`README.md#화면-설계`·`README.md#리뷰-지적-처리응답과-재확인`·`isolation.md#툴-확인-시험`·`6-7-verify.md#draft-게이트`·`8-9-close.md#영역-산출물` 0. `deliverables.md`·`draft-gate.md`의 상대 링크·앵커가 모두 풀림(링크 검사 도구가 없어 시나리오 명령) | 구동 측정 | 하네스 출력·exit, grep |
| `F-PL-11-AC9` | 판 고정 대조 | `0-intake.md`에 `fixed_tag.sh` 1, 본문 = [fixed_tag.sh](fixed_tag.sh). 임시 workspace(`HOME` 바꿈) 여섯 경우: 설치판 없음 → `같음` 0 / 설치판 같음 → `같음` 0 / 설치판 파일 하나 다름 → `설치판 어긋남` 1 / 커밋 하나 더 → `다름` 1 / 키 없음 → `없음` 0 / 없는 태그 → `태그 없음` 1 | 구동 측정 | 각 경우 출력·exit |
| `F-PL-11-AC10` | 시험 계획 (CP-19) | `test-plan.md` `##` 제목 7개 각 1, `2개`·`10건`·`재현 명령`·`첫 태그`·`옮김` 각 1 이상, 분류 4종 각 1 | QA 시나리오 | `<docs head>` grep |
| `F-PL-11-AC11` | 설정 키 | `templates/project.toml`에 주석 `fixed_tag`·`observations` 각 1. `<docs head>` `project.toml` `[docs]`에 `observations` 1 | QA 시나리오 | grep |
| `F-PL-11-AC12` | 검사 fixture | `--root <임시>`(`0 앞`·`1 작성·리뷰·끝`·`7 산출물`·`8`·`9` 포함): 정상 0 / 원본 파일이 목록에 없음 1 `빠진 것` / 원본이 조건부에만 1 / 개념에 안 붙는 파일 1 / 같은 40자 줄 1 / 마스터 상한 넘음 1 `예외 필요` / 같은 경우 `--limit-approved` 0 / 조건부를 더하면 넘음 1 / 역할 상한 넘음 1 / `rules/` 파일에 개념 없음 1 / `.toml` 없음 2 | 테스트 | `test_f_pl_11_ac12_*` |

## 6. QA 시나리오

QA가 쓴다: [F-PL-11-qa.md](F-PL-11-qa.md).

## 7. 설계 미정

없음.

## 8. 작성자가 정한 것

두 설정 키·태그 이름, 스키마 블록 줄 형식, `개념` 열, 중복 재는 법, 줄일 곳·재배치, `--root`, `fixed_tag.sh`.
