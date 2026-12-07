# F-PL-03 검사 스크립트 (AC ID 검사, Draft 게이트 확인)

- 상태: `draft` (plugin-docs-roles 1단계: 9절 개정 2026-11-20) (r5: plugin-retro-promote 1단계 — AC26 import 범위·양성 대조, 입력 오류 모두 출력 AC35(빠진 열 한 줄), 3.5 표 기록. r4: 1단계 리뷰 r2~r4 반영, lint 보충. 7단계 QA 반려 1 보충: 3.2.3 Playwright 형식·AC6)
- 작성: 2026-11-18, kimsj (마스터 Opus 5.5, 영역 project-plugin 담당) / 리뷰: 반론자, QA
- 영역 설계: [project Plugin 설계](README.md)
- 읽는 계약: 없음 (저장소 하나, `project`). 읽는 입력은 GitLab REST API v4 응답(glab 읽기), 원장 본문 형식 2([F-PL-05](F-PL-05.md) 3.2·3.3), 구현 저장소 `verify` 출력
- 변경 예상 지점: CP-7, CP-8, CP-9, CP-12 (CP-6은 분량 예산으로 [F-PL-05](F-PL-05.md) AC13에서 잰다)
- ADR: [ADR-008](../../adr/ADR-008-project-plugin-glab-read-and-ledger-format.md)
- 근거: [1차 회의 리포트](../../meetings/2026-11-18-plugin-gate-parallel/report.md)(결정 질문별 합의, 사용자 결정 4건), [2차 회의 리포트](../../meetings/2026-11-18-plugin-gate-parallel/report-ledger.md) 결정 질문 3, [기록](../../plans/kimsj-2026-11-18-plugin-gate-parallel.md) 0절 "0단계 복귀"(설계 미정 답), m3 기록(원장 doc#35·doc#36)

## 0. 정해진 것과 이 명세의 자리

| 정해진 것 (사용자 결정 2026-11-18, 합의) | 이 명세 |
| --- | --- |
| AC ID 검사는 그 저장소 issue의 증거 종류 "테스트" AC만 센다 | 3.2 |
| 테스트 AC 0개 issue: issue에 `AC ID 검사: 해당 없음 — <이유>` 줄이 있으면 exit 0 | 3.2.2 |
| Draft 게이트 스크립트가 glab 읽기로 원장·MR·issue를 직접 받아 스냅숏으로 저장하고 그 파일로만 판정 | 3.3 |
| 갈음 줄 = 두 head SHA 40자 + 날짜 + 사용자 문구, 두 head가 확정된 뒤(게이트 때) 받음 | 3.3.5 |
| 면제는 head SHA(40자)에 묶고 판정 head와 대조 | 3.3.5 G6·G12 |
| 원장 모으기 유지(대체 원장 제외), 판정 행 = MR이 닫는 issue 완료 조건 AC(증거 종류 전부), 범위·묶음 행 금지·순서 무관, AC 0행은 bugfix·chore만, MR별 판정 head 표 행 필수 | 3.3.4·3.3.5 |
| 자리 `harness/checks/`, 테스트 `harness/tests/`, 표준 라이브러리, exit 0/1/2, skip·xfail 제외, 번호 경계, 빈 목록·형식 오류 exit 2, SHA 40자 | 3.1~3.4 |
| 손으로 돌리는 스크립트다. 강제 장치 표 표시는 `하네스`가 아니다. CI는 하지 않는다. 증거 내용은 검증하지 않는다 | 3.5, 4절 |

원장 본문 형식(절, 일감 표 열)은 [F-PL-05](F-PL-05.md)가 원본이다. 이 명세는 스크립트가 그중 무엇을 어떻게 읽는지만 적는다. ①만 merge된 상태, 매 merge 뒤 검증, 쌓인 branch 규칙은 [F-PL-04](F-PL-04.md)다.

## 1. 목적

- **AC ID 검사:** 4단계에서 실행자가 돌린다. 마스터는 "이 저장소 issue가 테스트로 재겠다고 한 AC마다 통과한 테스트가 1건 이상 있다"를 exit code로 판단한다. 빠지면 4단계가 끝나지 않는다.
- **Draft 게이트 확인:** 7단계 끝과 Draft 해제 직전에 마스터가 돌린다. 마스터가 고른 파일이 아니라 스크립트가 GitLab에서 직접 받은 원장·MR·issue로 "이 MR이 닫는 issue의 AC 행이 모두 통과, 빈 칸 0(면제 제외), 판정 head = MR head(또는 유효한 갈음)"를 확인한다. 통과해야 Draft를 푼다. 원장 하나에 기능 여럿이 있어도 늦게 가는 다른 기능의 빈 행이 이 MR을 막지 않는다.
- 둘 다 **형식과 SHA 일치만** 본다. 증거가 맞는지, 테스트가 AC를 제대로 재는지, 사용자 문구가 진짜인지는 보지 않는다. 출력 마지막 줄에 이 한계를 늘 적는다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 저장소 issue 본문 | Markdown 파일(issue description 원문) | 마스터가 `glab api`로 받아 실행 폴더에 둠 |
| 입력 | `verify` 원출력 | 텍스트 파일(stdout+stderr), UTF-8 | 실행자가 4단계에 저장 |
| 입력 | MR, MR이 닫는 issue, 원장 issue, 갈음 관련 MR·issue, 저장소 기본 branch | GitLab REST v4 JSON | `draft_gate.py`가 `glab api` GET으로 직접 |
| 입력 | 조상 관계 | `git merge-base --is-ancestor` exit code | `draft_gate.py`가 로컬 clone(`--clone`, 갈음 줄이 있을 때만)에서 |
| 출력 | 판정 출력 | stdout 텍스트(3.2.5, 3.3.7) | 두 스크립트 |
| 출력 | exit code | 0 통과 / 1 판정 실패 / 2 입력·형식 오류 | 두 스크립트 |
| 출력 | 게이트 스냅숏 | JSON 파일(3.3.3) | `draft_gate.py` |
| 출력 | 바뀐 템플릿 | `repo-issue.md` 완료 조건 표, 원장 템플릿 판정 절([F-PL-05](F-PL-05.md)의 `milestone-ledger.md`) | 3.4 |

## 3. 동작

### 3.1 공통

- 파일: `harness/checks/ac_ids.py`, `harness/checks/draft_gate.py`. 테스트: `harness/tests/test_ac_ids.py`, `harness/tests/test_draft_gate.py`(실행: `python -m unittest discover -s harness/tests -v`). 시험 입력은 테스트 코드 안 상수나 `harness/tests/` 아래 합성 파일이다. 과제 고유 값(그룹 경로, 호스트, 실제 SHA)은 넣지 않는다.
- **lint(새로 더함, 사용자 결정 2026-11-18 "이번에 lint 더함"):** project 저장소 루트에 `ruff.toml`(새 파일)을 둔다. `[lint] select = ["C901"]`, `[lint.mccabe] max-complexity = 10`(project-flow server·fake-gitlab과 같은 값). 대상은 `harness/`와 `tools/`. 도구는 project-flow와 같은 ruff 0.17.5, 명령 `uvx --offline ruff@0.17.5 check --no-cache harness tools`(실행자는 원격·패키지 색인에 닿지 않으므로 마스터가 미리 `uvx ruff@0.17.5 --version`으로 캐시하고 실행자는 오프라인으로 돌린다). 이 저장소의 `verify`(과제 설정 `[verify] project`, 첫 문서 MR에서 더함)는 `uvx --offline ruff@0.17.5 check --no-cache harness tools && python -m unittest discover -s harness/tests -v`이고, issue의 복잡도 상한은 "C901 ≤ 10(ruff.toml)"이다(AC34).
- Python 표준 라이브러리만 쓴다(`_config.py`와 같은 3.11 이상). 외부 프로그램은 `git`, `glab`(게이트의 받기 단계)만 부른다.
- **exit code:** 0 = 모든 조건 통과. 1 = 입력은 읽었고 조건이 하나 이상 안 맞음. 2 = 입력을 읽을 수 없거나 형식이 틀림. 형식 오류와 판정 실패가 같이 있으면 2다. 입력 오류는 모두 출력한다. 표에 필수 열이 여럿 빠지면 빠진 열을 **한 오류 줄에 모두** 적고(두 스크립트 공통, 표 읽는 함수에서. `draft_gate.py` 파일은 바꾸지 않는다) 그 표의 행 검사는 하지 않는다(행을 읽을 수 없음). 다른 입력(`verify` 출력, 다른 표)의 입력 검사는 계속하고 그 문제도 함께 출력한다(`draft_gate.py`는 빠진 열 줄 말고는 입력 오류 수가 지금 그대로). 입력 오류가 하나라도 있으면 판정(조건 맞음/안 맞음)은 하지 않고 exit 2다(지금 동작, r5 사용자 결정 2026-11-19 "빠진 열은 한 줄에 모두 (권장)", AC35).
- **stdout과 stderr:** stdout에는 실행마다 달라지는 값(실행 중 harness, 입력 파일 경로)을 넣지 않는다. 그 값은 stderr로 찍는다. 같은 입력이면 stdout이 같다는 비교 범위는 stdout뿐이다.
- **stdout 머리:** 입력의 sha256(64자). `draft_gate.py`는 여기에 스냅숏에 저장된 값(받을 때의 harness, glab 실경로·판본, 원장 저장소 출처)을 찍는다(3.3.7).
- **stderr 머리:** 입력 파일 경로, 실행 중 harness 판본 `harness <project HEAD 40자>`(`harness/` 아래 커밋 안 된 수정이 있으면 `(+수정)`, git이 없으면 `알 수 없음`).
- **출력 끝:** 한계 문장 한 줄을 exit code와 상관없이 늘 찍는다.
- 입력 텍스트는 UTF-8(BOM 허용)과 BOM이 있는 UTF-16을 받는다. 그 밖은 exit 2와 "UTF-8로 저장하세요" 안내다. CRLF·CR은 LF로, ANSI 색 코드(`ESC[...m`)는 지우고 읽는다.
- **Markdown 표 읽기(두 스크립트 공통):** 제목 줄 다음의 첫 표. 칸은 `\|`가 아닌 `|`로 나누고 앞뒤 공백을 지운다. HTML 주석(`<!-- -->`) 안은 읽지 않는다. 열은 머리 글자로 찾는다(순서 무관, 모르는 열 무시, CP-12, AC33).

### 3.2 AC ID 검사 (`ac_ids.py`)

#### 3.2.1 명령

```
python <project>/harness/checks/ac_ids.py --issue <저장소 issue 본문 파일> --verify-log <verify 출력 파일>
```

인자가 빠지거나 파일이 없으면 exit 2. `--issue`는 하나만 받는다. MR이 issue 여럿을 닫으면 닫는 issue마다 한 번씩 돌리고, 모두 exit 0이어야 통과다(4단계, merge 뒤 검증).

#### 3.2.2 AC 목록 읽기

- issue 본문에서 제목이 정확히 `## 완료 조건`인 절의 첫 표를 읽는다. 절이나 표가 없으면 exit 2.
- 열 `AC ID`, `이 저장소의 증거`, `확인 방법`이 모두 있어야 한다(없으면 exit 2).
- **AC ID 칸:** 백틱으로 감싼 AC ID **하나**(`F-<대문자 2~4자>-<숫자 2자 이상>-AC<숫자>`), 또는 `-`(기능 ID 없는 조건 행, [F-PL-05](F-PL-05.md) 3.4). 범위(`AC1`~`AC24`), 여러 ID, 설명 글이 섞이면 exit 2. 같은 AC ID가 두 행이면 exit 2.
- **증거 칸:** `<종류>[ + <종류>…][ — <메모>]`. 종류는 `테스트`, `구동 측정`, `QA 시나리오`. 다른 글자로 시작하거나 종류 뒤에 ` — ` 없이 글이 붙으면 exit 2.
- **확인 방법 칸:** `-` 행은 비어 있으면 exit 2. AC 행은 비어도 된다.
- 표에 행이 하나도 없으면 exit 2.
- **센다:** AC ID가 있고 종류에 `테스트`가 들어 있는 행. `-` 행은 세지 않는다.
- **해당 없음 줄:** 본문에 `AC ID 검사: 해당 없음 — <이유>` 줄(이유가 비지 않고 `<…>` 자리표시자가 아님)이 있으면:
  - 센 행이 0개 → 결과 줄 찾기를 하지 않고 exit 0, 출력 `[ac-ids] 결과: 해당 없음 — <이유>`.
  - 센 행이 1개 이상 → exit 2(테스트 AC가 있는데 해당 없음이라고 함).
- 해당 없음 줄이 없고 센 행이 0개면 exit 2(빈 목록).
- 회귀("기존 테스트 그대로 통과")는 표 밖 문장으로 둔다. `verify` exit 0이 그것을 잰다.

#### 3.2.3 `verify` 출력에서 결과 줄 찾기

아래 형식의 줄만 결과 줄로 본다. 그 밖의 줄(수집 메시지, 트레이스백, 실패 머리 `____ test_… ____`, 요약)은 이름이 있어도 세지 않는다.

표에서 바깥 `[…]` 묶음은 생략할 수 있다는 뜻이고, `<프로젝트>`·`<매개변수>`·`nn%`를 감싼 대괄호는 출력 글자 그대로다.

| 형식 | 결과 줄 | 통과 | 실패 | 셈에서 뺌 |
| --- | --- | --- | --- | --- |
| pytest `-v` | `<경로>::<이름>[[<매개변수>]] <결과>[ [ nn%]]`, 또는 요약 줄 `<결과> <경로>::<이름>…` | `PASSED` | `FAILED`, `ERROR` | `SKIPPED`, `XFAIL`, `XPASS` |
| unittest `-v` | `<이름> (<점 경로>) ... <결과>`. docstring이 있으면 `<이름> (<점 경로>)` 줄 다음 줄 끝의 ` ... <결과>`와 짝짓는다 | `ok` | `FAIL`, `ERROR` | `skipped …`, `expected failure`, `unexpected success` |
| Playwright `list` reporter | `<표시> <번호> [[<프로젝트>] › ]<파일>:<줄>:<칸> › … <제목>[ (<시간>)]`. 프로젝트 칸이 없으면 그 뒤 `› `도 없다(`✓  1 a.spec.ts:3:5 › 제목`) | `✓`, `ok` | `✘`, `x` (재시도 줄 포함) | `-` |

- 결과 줄을 하나도 못 찾으면 exit 2("verify가 테스트마다 이름과 결과를 한 줄씩 찍는지, verify 앞 단계(lint) 실패로 테스트가 안 돌았는지 확인하세요").
- Playwright 줄은 앞 공백을 허용하고, `<표시>`·`<번호>`·`›` 앞뒤 공백은 1개 이상이다(`  ✓  54 f-pf-05.spec.ts:189:1 › test_… (6.4s)`).
- 다른 형식이 필요하면 CP-7이다. 표에 없는 형식은 결과 줄로 보지 않는다.

#### 3.2.4 대응과 판정

- AC ID를 소문자로, `-`를 `_`로 바꾼 `test_f_<영역>_<번호>_ac<n>`을 결과 줄에서 찾는다. 앞은 줄 시작이거나 영문자·숫자·`_`가 아닌 글자, 뒤는 숫자가 아닌 글자이거나 줄 끝. 그래서 `test_f_pl_03_ac1`, `…_ac1_empty`, `…_ac1[x]`는 AC1이고 `…_ac12`, `…_ac10_x`는 AC1이 아니다.
- 결과 줄 하나는 그 줄에 들어 있는 AC마다 1건이다(unittest 줄에 이름이 두 번 나와도 1건).
- AC마다 통과·실패·뺀 것 건수. **있음** = 통과 ≥ 1이고 실패 0. **실패** = 실패 ≥ 1. **없음** = 그 밖(skip만 포함).
- 모든 센 AC가 "있음"이면 exit 0, 하나라도 "없음"·"실패"면 exit 1.
- 결과 줄에 있지만 issue 목록에 없는 AC ID는 "목록 밖" 정보 줄로 찍고 exit code에 넣지 않는다.

#### 3.2.5 출력

```
[ac-ids] issue sha256 <64자> / verify 출력 sha256 <64자>
[ac-ids] 결과 줄 213개 (pytest 180, unittest 0, playwright 33)
| AC ID | 통과 | 실패 | 뺀 것 | 결과 |
| --- | --- | --- | --- | --- |
| `F-AB-01-AC1` | 2 | 0 | 0 | 있음 |
| `F-AB-01-AC4` | 0 | 0 | 1 | 없음 |
[ac-ids] 목록 밖 AC 테스트: `F-AB-02-AC3` 1줄
[ac-ids] 결과: 실패 — 없음 1, 실패 0 / 테스트 AC 2개
[ac-ids] 이 검사는 테스트 이름과 결과 줄만 센다. 테스트가 AC를 제대로 재는지는 보지 않는다.
```

AC 표에는 센 AC(3.2.2, 테스트 AC)만 행으로 둔다. exit 2면 표 대신 `[ac-ids] 입력 오류: <줄> <사유>`를 문제마다 찍는다. 해당 없음이면 둘째 줄부터 표 없이 결과 줄과 한계 문장. 행 순서는 issue 표 순서다. stderr에는 `[ac-ids] issue <경로> / verify 출력 <경로> / harness <40자>`를 찍는다.

### 3.3 Draft 게이트 확인 (`draft_gate.py`)

#### 3.3.1 명령

```
# 받기 + 판정
python <project>/harness/checks/draft_gate.py --mr <저장소 경로>!<iid> --out <실행 폴더> [--clone <MR 저장소 로컬 clone>] [--ledgers-in <문서 저장소 GitLab 경로>] [--host <GitLab 호스트>]
# 스냅숏으로 다시 판정 (glab·git을 부르지 않음)
python <project>/harness/checks/draft_gate.py --from-snapshot <스냅숏 파일>
```

- `--host`가 없으면 과제 설정 `[git] host`(`_config.py`와 같은 방법). 둘 다 없으면 exit 2.
- 원장 저장소의 GitLab 경로는 과제 설정 `[git] ledger_repo`(문서 저장소 이름, 예 `doc`)에서 읽는다. 경로 = `[git] group` + `/` + `ledger_repo`. 키가 없고 `--ledgers-in`도 없으면 glab을 부르기 전에 exit 2("project.toml `[git] ledger_repo`를 채우세요"). `--ledgers-in`을 주면 그 값을 쓴다. 어느 쪽인지(`설정 [git] ledger_repo` / `--ledgers-in`)를 스냅숏과 stdout에 남긴다(사용자 결정 2026-11-18 "project.toml에 새 키 (권장)").
- 갈음 줄이 있으면 `--clone`이 필요하다. 갈음 줄이 있는데 `--clone`이 없으면 exit 2(안내 문구). 갈음 줄이 없으면 읽지 않는다. 조상 관계 확인에 쓰는 **두 MR의 현재 head**가 clone에 없으면 exit 2("`git fetch` 뒤 다시"). 스크립트는 fetch하지 않는다.
- 받기 모드는 스냅숏을 먼저 저장하고, 저장한 파일을 읽어 판정한다. 같은 스냅숏으로 `--from-snapshot`을 돌리면 stdout이 **바이트 단위로 같다**.
- 진짜 glab, 그리고 진짜 glab에 넘기는 중계로 돌리는 받기 모드는 마스터만 돌린다. 가짜 glab(합성 응답, GitLab에 닿지 않음)으로 돌리는 받기 모드는 실행자도 돌릴 수 있다. 실행자는 그 밖에는 마스터가 실행 폴더에 둔 스냅숏으로 `--from-snapshot`만 돌린다.

#### 3.3.2 GitLab 읽기

`glab api --hostname <host> <경로>`만 부른다. `-X`/`--method`, `-f`/`-F`/`--field`/`--raw-field`/`--input`은 쓰지 않는다(모두 GET). 그 밖의 glab 호출은 처음 한 번 `glab --version`뿐이다. 부른 glab의 실경로(PATH에서 찾은 파일의 실제 경로)와 `glab --version` 첫 줄을 스냅숏에 남긴다.

| 무엇 | 경로 | 쓰는 필드 |
| --- | --- | --- |
| MR 저장소 | `projects/<경로>` | `default_branch`, `path` |
| MR | `projects/<경로>/merge_requests/<iid>` | `sha`, `target_branch`, `state`, `draft`, `milestone.title`, `description`, `head_pipeline.sha·status`, `merged_at` |
| MR이 닫는 issue | `projects/<경로>/issues/<n>` (MR 설명의 `Closes #<n>` **모두**) | `iid`, `labels`, `description` |
| 원장 후보 | `projects/<문서 저장소>/issues?labels=ledger&milestone=<MR 마일스톤 제목>&state=all&per_page=100` (모든 쪽, `--paginate`) | `iid`, `title`, `state`, `labels`, `description` |
| 갈음이 있을 때 | 자손 MR과 그 MR이 닫는 issue | 위 MR·issue 필드 |

- MR 설명에 `Closes #<n>`이 없으면 exit 1(닫는 issue 없음). 여럿이면 모두 받는다(3.3.5에서 AC 집합은 합집합). issue를 받지 못하면 아래 glab 실패와 같다.
- glab이 없거나, exit code가 0이 아니거나, JSON이 아니면 exit 2이고 스냅숏을 남기지 않는다. 출력에 실패한 호출(경로)을 적고 토큰·헤더는 적지 않는다.

#### 3.3.3 스냅숏

- 파일: `<out>/gate-<저장소 이름>-<iid>-<UTC YYYYMMDDTHHMMSSZ>.json`. 같은 이름이 있으면 exit 2(덮어쓰지 않음).
- 내용(`version: 1`, 최상위 키):

| 키 | 값 |
| --- | --- |
| `fetched_at`, `host`, `harness` | 문자열 (`harness`는 받을 때의 판본) |
| `glab` | `path`(실경로), `version`(`glab --version` 첫 줄) |
| `ledgers_source` | `project`(원장 저장소 GitLab 경로), `from`(`설정 [git] ledger_repo` / `--ledgers-in`) |
| `mr` | 3.3.2 MR 필드 + `project`(경로), `iid` |
| `default_branch` | 문자열 |
| `ledgers` | 후보 원장 배열: `project`, `iid`, `title`, `state`, `labels`, `description`, `sha256`(description UTF-8의 sha256) |
| `related_mrs` | `"<iid>"` → MR 필드 객체 (갈음 자손 MR) |
| `issues` | `"<iid>"` → `iid`, `labels`, `description`, `sha256` (게이트 MR과 자손 MR이 닫는 issue 모두) |
| `ancestry` | 배열: `ancestor`(40자), `descendant`(40자), `exit`(정수). 두 MR의 **현재 head**로 잰 값 |
| `calls` | 부른 glab·git 명령 문자열 배열 (`glab --version` 포함) |

- `--from-snapshot`은 이 파일만 읽는다. 조상 관계는 `ancestry`에서 (조상 MR 현재 head, 자손 MR 현재 head) 짝을 찾아 쓴다. 짝이 없으면 exit 2.
- 다시 읽을 때 `ledgers`·`issues`의 `description` sha256을 다시 계산한다. 적힌 `sha256`과 다르면 exit 2("스냅숏 본문이 받은 뒤 바뀜"). 파일이 없거나 JSON이 아니거나 `version`이 1이 아니거나 키가 빠져도 exit 2.
- stdout 머리에 스냅숏 파일 sha256을 찍는다(파일 경로는 stderr). 마스터는 원장 Draft 게이트 줄에 이 값을 적는다.

#### 3.3.4 판정할 원장 고르기 (MR → 원장 모으기)

- MR에 마일스톤이 없으면 exit 1.
- **형식:** HTML 주석 밖의 첫 비어 있지 않은 줄이 `원장 형식: 2`면 형식 2, 그 줄이 `원장 형식: `으로 시작하지 않으면 형식 1. `원장 형식: <2 아닌 숫자>`면 exit 2. 템플릿 머리 주석을 그대로 복사한 원장도 형식 2로 판별된다(AC32).
- **대체 원장 제외:** `대체됨: ` 줄은 HTML 주석 밖에서 줄 맨 앞일 때만 센다. 후보 본문에 그런 줄이 있으면 고르지 않고 출력에 `원장 <경로>#<n>: 대체됨, 제외` 줄을 찍는다(라벨을 떼지 않은 실수를 드러냄).
- **이 MR이 걸린 원장:** 형식 2는 `## 일감` 표에서 `저장소 issue` 칸의 저장소 이름이 MR 저장소 이름(경로 마지막 부분)이고 `MR` 칸이 `!<iid>`인 행, 또는 `### MR별 판정 head` 표의 이 MR 행이 있으면 고른다. 형식 1은 `## 저장소별 일감` 표(저장소 칸 + MR 칸)로 같은 것을 본다.
- 후보가 형식 2인데 `## 일감` 표를 읽을 수 없거나(제목·표·필수 열 없음), 형식 1인데 `## 저장소별 일감` 표가 없으면 이 MR과의 관계를 정할 수 없으므로 exit 2. 형식 1 후보가 이 MR과 관계없으면 무시한다.
- **고른 원장 중 형식 1이 있으면 exit 2**(옛 형식, 진행 중 마일스톤은 전환 규칙대로 옛 게이트).
- 고른 원장이 0개면 exit 1. 고른 원장마다 `### MR별 판정 head` 표에 이 MR 행이 있어야 한다(없으면 exit 1).
- 원장이 하나면 하나만, 여럿이면 모두 모은다(같은 판정).

#### 3.3.5 판정 조건

**판정 행 고르기.** MR이 닫는 issue(설명의 `Closes #<n>` 모두)마다 `## 완료 조건` 표에서 AC ID가 있는 행의 AC ID를 모아 합집합 S(증거 종류 전부, `-` 행 제외)를 만든다. issue 표 형식은 3.2.2와 같고 틀리면 exit 2. 고른 원장들의 판정 표에서 AC ID 칸이 S의 원소와 같은 행이 판정 행이다. 행 순서는 보지 않는다.

- S의 AC마다 판정 행이 고른 원장 전체에서 **정확히 하나**: 0개면 exit 1(판정 행 없음), 2개 이상이면 exit 2.
- **S가 비었을 때:** 이 MR이 닫는 issue의 일감 유형이 모두 `bugfix`·`chore`일 때만 허용한다(아니면 exit 1). 유형은 issue마다 형식 2 원장 `## 일감` 표의 이 issue 행 `유형` 칸에서 읽고, 행이 없으면 issue 라벨(`bugfix`·`chore`·`feature`)에서 읽는다. 둘 다 있고 다르면 exit 2, 둘 다 없으면 exit 1.

원장 전체에 거는 형식 조건과 판정 행에만 거는 조건:

| # | 조건 | 범위 | 어긋나면 |
| --- | --- | --- | --- |
| G1 | `## AC 판정 표 (정본)`의 첫 표에 열 AC ID, 증거 종류, 재현 명령 또는 시나리오, 측정값·결과, 판정한 head SHA, 판정 | 고른 원장 전체 | 2 |
| G2 | AC ID 칸은 백틱 AC ID **하나**(범위·묶음·설명 글 금지). 한 원장 안 같은 AC ID 두 행 금지 | 전체 | 2 |
| G3 | 판정 칸이 `통과` / `실패` / `미확인` / 빈 칸 중 하나(`통과(면제)` 같은 변형은 형식 오류) | 전체 | 2 |
| G4 | head 칸이 빈 칸이거나 40자 소문자 16진수 SHA를 `, `로 이은 것 | 전체 | 2 |
| G5 | `실패`가 아님 | 판정 행 | 1 |
| G6 | `미확인`·빈 판정이면 면제 표에 같은 AC ID 행이 있고 그 행의 면제한 head = 이 MR의 판정 head(MR별 표) | 판정 행 | 1 (옛 head 면제도 1) |
| G7 | `통과`면 재현 명령·측정값·head 칸이 비지 않음 | 판정 행 | 1 |
| G8 | head 칸의 SHA가 모두 그 원장 MR별 판정 head 표의 판정 head 중 하나이고, 판정 행(S)의 head 칸에 이 MR의 판정 head가 들어 있어야 한다 | 판정 행 | 1 (행 AC ID와 SHA를 찍음) |
| G9 | MR별 판정 head 표: 열 저장소, MR, 판정한 head (40자), 관계. MR 칸 `!<iid>`, head 40자, 관계 `같음` / `갈음` | 전체 | 2 |
| G10 | 이 MR 행이 `같음`이면 판정 head = MR 현재 head(`sha`). 원장이 여럿이면 모든 원장의 이 MR 행이 같은 판정 head | 이 MR 행 | 1 |
| G11 | 이 MR 행이 `갈음`이면 갈음 조건 A1~A6 | 이 MR 행 | 1 (줄 형식은 2) |
| G12 | `### 면제` 표: 열 AC ID, 면제한 head (40자), 날짜, 사용자 문구. head 40자, 날짜 `YYYY-MM-DD`, 문구는 `"…"` 안이 비지 않고 `<…>` 자리표시자가 아님. 표 대신 `면제: 없음` 한 줄도 됨. 절이 없으면 형식 오류 | 전체 | 2 |
| G13 | 면제 행의 AC ID가 그 원장 판정 표의 어느 행과 같음 | 전체 | 2 |

MR 자체 조건:

| # | 조건 | 어긋나면 |
| --- | --- | --- |
| M1 | `target_branch` = 저장소 `default_branch` | 1 |
| M2 | `head_pipeline`이 없거나, 있으면 `sha` = MR head이고 `status` = `success` | 1 |

**갈음 조건.** 원장의 `### MR별 판정 head` 표 바로 아래에 이 MR(조상)마다 갈음 줄이 하나 있어야 한다.

```
갈음: !<조상 iid> head <40자> ⊂ !<자손 iid> head <40자> — 사용자 <YYYY-MM-DD> "<문구>"
```

여기서 **조상 head = 조상 MR의 현재 head, 자손 head = 자손 MR의 현재 head**(스냅숏 `mr.sha`, `related_mrs.<iid>.sha`)다. 줄에 적힌 두 SHA는 이 값과 대조만 하고 git에 넘기지 않는다.

| # | 조건 |
| --- | --- |
| A1 | 줄 형식이 위와 같다(아니면 exit 2). 같은 조상 MR의 갈음 줄이 한 원장에 둘 이상이면 exit 2 |
| A2 | 줄의 조상 SHA = 조상 head |
| A3 | 줄의 자손 SHA = 자손 head = 이 원장 MR별 표의 이 MR 판정 head |
| A4 | `git -C <clone> merge-base --is-ancestor <조상 head> <자손 head>` exit 0 (줄 SHA가 틀려도 이 확인은 현재 head로 한다. 그래서 줄 SHA 한 글자 오류는 exit 2가 아니라 A2의 exit 1) |
| A5 | 자손 MR이 닫는 issue 중 하나의 본문 `depends_on:` 줄에 `<저장소 이름>#<조상 MR이 닫는 issue 번호>`가 있다 |
| A6 | 자손 MR이 같은 스냅숏으로 이 스크립트의 판정을 통과한다(자손 MR이 닫는 issue의 판정 행, 자손 자신의 MR별 행 `같음`). 자손도 `갈음`이면 실패(갈음은 한 단계만) |

- 조상 MR의 판정 행은 조상이 닫는 issue의 AC 행이고, 그 행들의 head 칸은 자손 head다(G8: 조상 행의 판정 head가 자손 head이므로).
- 사용자 문구가 실제 사용자 말인지는 보지 않는다. 결정은 두 head가 확정된 뒤 받는다. 어느 쪽 head든 바뀌면 A2·A3에서 걸리므로 다시 받는다.

#### 3.3.6 흐름

```mermaid
flowchart TD
  S{모드} -->|받기| F[glab --version, GET: MR, 저장소, 닫는 issue 모두, 원장 후보, 갈음 자손 MR·issue / git 조상 관계는 현재 head로]
  F -->|glab 실패| E2[exit 2, 스냅숏 없음]
  F --> W[스냅숏 저장] --> R[스냅숏 읽기, 본문 sha256 대조]
  S -->|--from-snapshot| R
  R -->|형식·sha256 오류| E2b[exit 2]
  R --> P[원장 모으기: 대체됨 제외, 일감 표·MR별 표에 이 MR]
  P -->|형식 1이 골라짐| E2b
  P -->|0개 / MR별 표에 이 MR 없음| E1[exit 1]
  P --> T[판정 행 = 닫는 issue 모두의 AC 합집합. 비면 유형 bugfix·chore만]
  T --> M[M1·M2, G1~G13]
  M -->|관계 갈음| A[A1~A6, 자손 MR을 같은 규칙으로]
  M -->|관계 같음| C{모든 조건}
  A --> C
  C -->|형식 오류| E2c[exit 2]
  C -->|조건 어긋남| E1b[exit 1]
  C -->|모두 맞음| OK[exit 0 → 마스터가 Draft 해제]
```

#### 3.3.7 출력

```
[draft-gate] MR group/repo!6 head <40자> 대상 dev (기본 dev) 상태 opened draft true 파이프라인 success
[draft-gate] 스냅숏 sha256 <64자> 받은 시각 2026-11-18T01:30:00Z 받을 때 harness <40자>
[draft-gate] glab <실경로> (<glab --version 첫 줄>) / 원장 저장소 group/doc (설정 [git] ledger_repo)
[draft-gate] 닫는 issue repo#6 유형 feature, 판정 AC 17개
[draft-gate] 원장 group/doc#40 (형식 2): 판정 행 17, 면제 0, 관계 같음
  - `F-AB-01-AC16`: head <40자>가 MR별 판정 head 표에 없음
[draft-gate] 원장 group/doc#33: 대체됨, 제외
[draft-gate] 결과: 실패 1건
[draft-gate] 이 검사는 형식과 head 일치만 본다. 증거 내용·링크, 사용자 문구의 진위는 보지 않는다.
```

- 위 stdout의 값은 모두 스냅숏에서 온다. 그래서 받기와 `--from-snapshot`의 stdout이 바이트 단위로 같다. stderr에는 `[draft-gate] 스냅숏 파일 <경로> / 실행 harness <40자>`를 찍는다(받기와 재판정이 다를 수 있는 값).
- 닫는 issue가 여럿이면 `닫는 issue repo#6, repo#7 유형 feature·feature, 판정 AC <합집합 수>개`.
- 받은 시각의 head를 적는다. 마스터는 **Draft 해제 직전에 다시 돌린다**(3.5).
- 결과 줄은 `통과` / `실패 <n>건` / `입력 오류 <n>건`.

### 3.4 템플릿 변경

**원장 템플릿 판정 절**(원본 [F-PL-05](F-PL-05.md) 3.2. 이 기능은 아래 칸을 정한다):

- 판정 표 열은 지금 그대로. 설명: "AC ID 칸에 AC ID 하나(범위·묶음 행 금지, 행 순서 무관). 판정한 head SHA는 40자, 저장소 여럿을 함께 띄운 행은 `, `로 잇는다. 판정 칸은 `통과` / `실패` / `미확인`만."
- `### MR별 판정 head`: `| 저장소 | MR | 판정한 head (40자) | 관계 |`. 원장 일감 표의 MR마다 한 행(기능 ID 없는 일감 MR 포함). 갈음 행이 있으면 표 아래 갈음 줄.
- `### 면제`: `| AC ID | 면제한 head (40자) | 날짜 | 사용자 문구 |`, 없으면 `면제: 없음`. blocker·major 면제 불가 문장은 둔다.
- `### Draft 게이트`: MR마다 `` - [ ] !<n> `draft_gate.py` exit 0 — 확인한 head, 스냅숏 파일·sha256, 날짜 → 마스터가 Draft 해제. 이후 head가 바뀌면 다시 Draft ``.
- 제목 글자는 스크립트가 찾는 값이다. 바꾸면 CP-8·CP-12(형식 번호 올림).

**저장소 issue 템플릿(`repo-issue.md`) "완료 조건" 절:** 표 머리 `| AC ID | 이 저장소의 증거 | 확인 방법 |`. 설명: "AC ID 칸에 AC ID 하나 또는 `-`(기능 ID 없는 조건, bugfix·chore만, 확인 방법 필수). 증거 칸은 `테스트` / `구동 측정` / `QA 시나리오`를 ` + `로 잇고 메모는 ` — ` 뒤에. 회귀는 표 밖에. 테스트 AC가 없으면 `AC ID 검사: 해당 없음 — <이유>` 줄(2단계에 마스터가 적음). AC ID 하나는 issue 하나에만. AC ID 검사(`harness/checks/ac_ids.py`)와 Draft 게이트가 이 표를 읽는다."

### 3.5 규칙 문장 (어디에 무엇을 요구하는가)

| 파일 | 요구하는 것 | 확인 패턴 (최종 head, `grep -cF`) |
| --- | --- | --- |
| `milestone/stages/3-5-build.md` 4. 검수 1번 | 마스터가 issue 본문을 `4-<저장소>-<회차>-issue.md`로 받아 넘김. 실행자가 `verify` 원출력을 `4-<저장소>-<회차>-<sha7>.verify.log`(UTF-8)로 저장하고 `ac_ids.py`를 돌림. MR이 issue 여럿을 닫으면 닫는 issue마다 본문 파일(`4-<저장소>-<회차>-issue-<번호>.md`)을 넘기고 `ac_ids.py`를 issue마다 돌림(모두 exit 0). "테스트를 못 찾은 AC는 미확인"을 "AC ID 검사 exit 1·2면 4단계가 끝나지 않는다. exit 1은 같은 branch 3단계(증거 종류가 잘못 적혔으면 마스터가 issue를 고치고 기록), exit 2는 입력을 고쳐 다시"로 바꿈 | `ac_ids.py` ≥1, `.verify.log` ≥1, `닫는 issue마다` ≥1, `테스트를 못 찾은 AC는` 0 |
| 같은 파일 4단계 끝나는 조건, 공통 README "단계 한눈에" 4단계 | "`verify` exit 0"에 "AC ID 검사 exit 0"을 더함 | `AC ID 검사 exit 0` 각 ≥1 |
| `agents/runner.md` 하는 일 3·보고 | 4단계와 merge 뒤 검증: `verify` 원출력 전체를 파일로, 넘겨받은 `ac_ids.py` 명령(닫는 issue마다 하나)을 그대로 돌려 exit code와 stdout·stderr 전체를 보고에. 판정하지 않음 | `ac_ids.py` ≥1, `원출력` ≥1, `닫는 issue마다` ≥1, `stderr` ≥1 |
| `ruff.toml` (새 파일, 저장소 루트) | `[lint] select = ["C901"]`, `[lint.mccabe] max-complexity = 10` (3.1) | `C901` ≥1(주석에 나올 수 있음), `max-complexity = 10` 1 |
| `templates/project.toml` `[git]` | `ledger_repo = "<문서 저장소 이름>"`과 주석 "Draft 게이트가 원장을 받을 문서 저장소. 경로 = group/ledger_repo". 이 과제 `docs/project.toml`의 같은 키는 첫 문서 MR(이 설계 MR, `[verify]`와 함께)에서 더한다 | `ledger_repo` ≥1 |
| `milestone/stages/6-7-verify.md` Draft 게이트 | 조건 1·2를 "MR이 닫는 issue의 완료 조건 AC 행"으로. 그 뒤에 "마스터는 7단계 끝과 Draft 해제 직전에 `draft_gate.py`를 돌리고 exit 0일 때만 푼다. 출력은 원장 댓글에 파일째, 스냅숏 파일·sha256은 원장 Draft 게이트 줄에. 스크립트는 형식과 head 일치만 본다." 쌓인 MR은 갈음 줄로만 조건 3을 채움. 면제는 head에 묶음 | `draft_gate.py` ≥1, `MR이 닫는 issue` ≥1, `해제 직전` ≥1, `갈음 줄` ≥1, `면제한 head` ≥1 |
| `rules/engineering-principles.md` 5절, `milestone/stages/2-ledger.md` 5번 | `verify` 요구 사항에 "테스트마다 이름과 결과를 한 줄씩 출력" | `이름과 결과를 한 줄씩` 각 ≥1 |
| 루트 `README.md` 강제 장치 표 | 두 행, 강제 장치 칸 `스크립트 (손으로)`, 시점 "4단계 실행자" / "7단계 끝·Draft 해제 직전 마스터" | `ac_ids.py` ≥1, `draft_gate.py` ≥1, `스크립트 (손으로)` 2 |
| 공통 README "ID 규칙" | "하네스 검사는 승격 대기에 있다" → "AC ID 검사는 `harness/checks/ac_ids.py`(4단계)" | `하네스 검사는 [승격 대기]` 0 |
| `milestone/backlog.md` | "기능 ID 하네스 검사", "Draft 게이트 검사" 행 지움 | 두 항목 이름 각 0 |

QA는 grep에 걸린 줄 원문을 읽고 뜻을 판정한다(패턴은 찾는 수단).

r5 기록(plugin-gate-parallel 4단계 설계 이의 2, 사용자 "1·3 고침, 2 그대로, 4 이번에 (권장)"): 이 표와 F-PL-04 3.1·F-PL-05 부록 A는 AC가 요구하는 줄 일부(`2-ledger.md` 1·8번, `3-5-build.md` 4단계 2번, `milestone-log.md` 2절 표)를 행으로 갖지 않았다. 구현은 AC대로 그 줄을 고쳤다(project `5bf6e95`). 끝난 마일스톤의 범위 판정은 바꾸지 않고 이 기록만 남긴다. 앞으로 고칠 곳 목록에 "AC가 요구하는 줄은 모두 이 목록에 있다"를 적는다([F-PL-06](F-PL-06.md) 부록 A 머리말).

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 테스트 AC 0개 issue에 해당 없음 줄 | `ac_ids.py` exit 0 "해당 없음". 줄이 없으면 exit 2 |
| skip만 있는 AC, ac1 없이 ac12만 | 그 AC "없음", exit 1 |
| `verify`가 요약만 찍음 | exit 2. 저장소 verify를 고친다(2단계 5번) |
| 원장 하나에 기능 A·B, B는 아직 빈 판정 | A의 MR은 A가 닫는 issue의 AC 행만 보므로 B의 빈 행은 막지 않는다 |
| AC ID 하나가 두 issue에 걸림 | 규칙상 없어야 한다(F-PL-05 3.3). 두 MR 모두 같은 행을 보고, 행 head가 두 MR 판정 head 중 하나면 통과한다(막지 못함, 2단계 대조로 막음) |
| 기능 ID 없는 bugfix MR | 판정 행 0, 유형 bugfix면 MR별 행·M1·M2만으로 판정. MR별 행이 없으면 exit 1 |
| 옛 형식 원장(형식 1)이 판정 대상 | exit 2. 진행 중 마일스톤은 기록 0절 SHA 규칙대로 옛 게이트 |
| 같은 마일스톤의 무관한 형식 1 원장 | 무시 |
| 대체된 원장이 라벨을 단 채 남음 | `대체됨:` 줄이 있으면 제외. 줄도 없으면 후보로 읽힌다(마스터가 대체 처리를 고친다) |
| 판정 행이 같은 저장소의 다른 MR head로만 판정됨 | G8로 exit 1(이 MR 판정 head가 칸에 있어야 함) |
| 판정 행 head 칸에 이 MR head와 다른 저장소 MR head가 함께 있음 | 통과한다(여러 저장소를 함께 띄운 행. 행↔저장소 대응은 보지 않음, 한계) |
| 마스터가 PATH 앞에 다른 `glab`을 두거나 `--ledgers-in`으로 다른 원장 저장소를 줌 | 막지 못한다. 스냅숏·stdout의 glab 실경로·판본, 원장 저장소 출처로 기록에만 드러난다 |
| MR이 issue 여럿을 닫음 | 게이트는 모든 닫는 issue의 AC 합집합을 판정한다. 4단계와 merge 뒤 검증의 AC ID 검사는 닫는 issue마다 `ac_ids.py`를 한 번씩 돌리고 모두 exit 0이어야 한다 |
| 과제 설정에 `[git] ledger_repo` 없음 | `--ledgers-in`이 없으면 exit 2. 이 기능이 `templates/project.toml` 견본 `[git]`에 `ledger_repo`를 더하고(project MR), 이 과제 `docs/project.toml`에도 더한다(첫 문서 MR = 이 설계 MR, `[verify]`와 함께. `_config.py`는 모르는 키를 검사하지 않으므로 project merge 전에 넣어도 된다) |
| 사용자 문구가 지어낸 것 | 형식이 맞으면 통과. 출력 한계 문장과 기록 사람 개입 표 대조(지시문) |
| 스크립트를 건너뛰고 Draft를 풂 | 막지 못한다. 원장 Draft 게이트 줄에 스냅숏 sha256이 없으면 보인다 |
| 스냅숏 본문을 고친 뒤 `--from-snapshot` | 본문 sha256 대조로 exit 2. 파일 전체 sha256도 원장 줄과 달라 보인다 |
| glab 인증 만료·네트워크 실패 | exit 2, 스냅숏 없음 |
| clone에 두 MR 현재 head 없음 | exit 2 ("`git fetch` 뒤 다시") |
| 갈음 줄이 있는데 `--clone` 없음 | exit 2(안내 문구). 갈음 줄이 없으면 `--clone`은 없어도 된다 |
| MR이 이미 merge됨 | 상태를 출력에 적고 같은 규칙으로 판정 |

## 5. 완료 조건 (원본)

테스트는 `harness/tests/`의 합성 입력, 측정은 7단계 판정 head에서. 구동 측정 AC의 m3 기록은 작업 방식 기록이라 비식별 처리가 필요 없고, 실행 폴더에서만 쓰고 project 저장소에 넣지 않는다. r1에서 번호를 바꾸지 않았고 r2에서 AC27~AC31, r3에서 AC32·AC33을 더했다. r4는 기존 AC에 사례를 더했고, lint 보충으로 AC34를 더했다. 7단계 QA 반려(F-PL-03-AC11) 보충으로 3.2.3 Playwright 프로젝트 칸 생략·공백 규칙과 AC6 사례를 더했다(사용자 결정 2026-11-18). 기준 칸 맨 앞의 CP ID는 그 AC가 영역 설계의 "그대로여야 하는 것"을 잰다는 뜻이다.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-03-AC1` | AC 검사 정상 | 테스트 AC 2개, pytest `-v` 출력에 각각 `PASSED` 1줄 이상 → exit 0, 표 2행 모두 "있음" | 테스트 | `test_f_pl_03_ac1_all_test_acs_passed` |
| `F-PL-03-AC2` | 증거 종류 범위 | `구동 측정`·`QA 시나리오`만인 행은 테스트가 없어도 셈 밖(다른 테스트 AC가 있으면 exit 0). `테스트 + QA 시나리오` 행은 센다(테스트 없으면 exit 1). `-` 행은 세지 않음 | 테스트 | `test_f_pl_03_ac2_only_test_evidence_counted` |
| `F-PL-03-AC3` | 번호 경계 | CP-7. 목록 AC1, 출력에 `…_ac12_x PASSED`·`…_ac10 PASSED`만 → AC1 없음, exit 1. `…_ac1 PASSED`, `…_ac1_x PASSED`, `…_ac1[p] PASSED` 각각은 AC1 있음 | 테스트 | `test_f_pl_03_ac3_number_boundary` |
| `F-PL-03-AC4` | skip·xfail 제외 | CP-7. AC의 줄이 pytest `SKIPPED`/`XFAIL`/`XPASS`, unittest `skipped 'r'`/`expected failure`/`unexpected success`, Playwright `-`뿐이면 각각 exit 1, 뺀 것 칸 ≥ 1 | 테스트 | `test_f_pl_03_ac4_skip_xfail_not_counted` |
| `F-PL-03-AC5` | 실패 줄 | 같은 AC에 `PASSED` 1줄 + `FAILED` 1줄 → "실패", exit 1. Playwright 재시도 `✘` 뒤 `✓`도 "실패" | 테스트 | `test_f_pl_03_ac5_any_failure_fails_ac` |
| `F-PL-03-AC6` | 세 형식 인식 | CP-7. 3.2.3 표의 형식마다 통과 줄 하나로 exit 0. unittest docstring 두 줄 형식 포함. Playwright는 프로젝트 칸이 있는 줄과 없는 줄을 서로 다른 AC로 하나씩 두고 둘 다 "있음", 둘째 줄 `playwright 2`. 없는 줄은 앞 공백·시간을 포함한 `  ✓  54 x.spec.ts:189:1 › test_… (6.4s)` 형태. 트레이스백·실패 머리 줄의 이름은 세지 않음 | 테스트 | `test_f_pl_03_ac6_three_formats` |
| `F-PL-03-AC7` | issue 형식 오류 | CP-8. 각각 exit 2: `## 완료 조건` 없음, 표 없음, 행 0개, `확인 방법` 열 없음(옛 2열 표), 테스트 AC 0개이고 해당 없음 줄 없음, AC ID 칸 범위(`AC1`~`AC3`), 칸에 ID 둘, 같은 ID 두 행, 증거 칸 `테스트 회귀`, `-` 행 확인 방법 빈 칸, 빈 파일 | 테스트 | `test_f_pl_03_ac7_issue_format_errors` |
| `F-PL-03-AC8` | verify 출력 입력 | CP-7. 결과 줄 0개(pytest `-q` 출력) exit 2. cp949 바이트 exit 2와 안내 문구. UTF-16 BOM·UTF-8 BOM·CRLF·ANSI 색 코드가 섞인 같은 내용은 일반 UTF-8과 같은 결과 | 테스트 | `test_f_pl_03_ac8_log_encoding_and_empty` |
| `F-PL-03-AC9` | AC 검사 출력 | stdout: 3.2.5 머리(두 sha256 64자, 경로·harness 없음), 형식별 결과 줄 수, AC 표(센 AC만, issue 순서. `구동 측정`만인 AC는 행 없음), 목록 밖 줄(있을 때만), 결과 줄, 한계 문장이 exit 0·1·2 모두에서 찍힘. stderr: 두 입력 경로와 harness | 테스트 | `test_f_pl_03_ac9_ac_output_format` |
| `F-PL-03-AC10` | 다른 issue 몫 | ① issue 목록(AC1~AC3) + ② 테스트만 있는 출력 → exit 1, 목록 밖 줄에 ② AC | 테스트 | `test_f_pl_03_ac10_other_issue_tests` |
| `F-PL-03-AC11` | m3 재현 (AC 검사) | project-flow `f1c3341a2f86284a8a4872a7dd8ea5bd9cd97f91`(#5)과 `3945b72d89a1b403c762e5069da0f963e80205f8`(#6)에서 마스터가 `python verify.py > log 2>&1`을 돌려 verify 로그와 exit를 실행 폴더에 둔다(패키지 색인에 닿을 수 있음). 실행자는 그 로그로 `ac_ids.py`만 돌린다. issue 본문은 원래 것과 고친 것 모두 마스터가 실행 폴더에 둔다(실행자는 만들거나 고치지 않는다). 전제(마스터 확인 2026-11-18): 두 SHA 모두 `test_f_pf_01_ac16`(`tools/fake-gitlab`)이 있고 3945b72에 `test_f_pf_05_ac10`(`ui/e2e`)이 있으며, verify가 fake-gitlab pytest와 Playwright를 돈다. 원래 issue 본문 → 각각 exit 2. 3.4 형식(3열)으로 고친 본문 → 각각 exit 0. 고친 본문: #5 = F-PF-01-AC25·AC26·AC27 테스트(AC16은 #6에만, AC 하나 issue 하나) / #6 = F-PF-05-AC1~AC11·AC13·AC14, F-PF-01-AC5·AC16, F-PF-02-AC1·AC2·AC4 테스트, F-PF-05-AC12 구동 측정. 확인 방법 칸은 `test_<id 소문자>_*`. 두 verify 모두 exit 0일 때만 판정(아니면 미확인) | 구동 측정 | `python harness/checks/ac_ids.py --issue <run>/m3-5-issue{,-v2}.md --verify-log <run>/m3-5.verify.log` (#6도 같게) |
| `F-PL-03-AC12` | 게이트 정상 (같음) | 형식 2 원장 1개, 닫는 issue AC 3개의 판정 행 모두 `통과`·빈 칸 없음, head 칸 = MR head, MR별 표 `같음`, `면제: 없음`, 대상 = 기본, 파이프라인 success → exit 0. stdout 머리(MR, head 40자, 스냅숏 sha256, 받은 시각, 받을 때 harness, glab 실경로·판본, 원장 저장소 출처 `설정 [git] ledger_repo`(경로 = `[git] group`/`ledger_repo`), 닫는 issue·유형·판정 AC 수)와 한계 문장. `--ledgers-in`을 주면 출처가 `--ledgers-in` | 테스트 | `test_f_pl_03_ac12_gate_pass_same_head` |
| `F-PL-03-AC13` | head 불일치 | CP-8. 각각 exit 1: 판정 행 head가 MR별 표에 없음(출력에 AC ID와 SHA), 판정 행 head가 같은 저장소 다른 MR(MR별 표에 있음)의 판정 head뿐이고 이 MR 판정 head가 없음(G8), `같음`인데 판정 head ≠ MR head, 원장 둘의 이 MR 행 판정 head가 다름. 각각 exit 2: head 칸 7자 SHA, 대문자 SHA. exit 0: 판정 행 head 칸이 `<이 MR head>, <다른 저장소 MR head>` | 테스트 | `test_f_pl_03_ac13_head_mismatch` |
| `F-PL-03-AC14` | 판정 칸 | 판정 행에서 exit 1: `실패`, 면제 없는 `미확인`, 면제 없는 빈 판정, `통과` 행의 빈 측정값 칸. exit 0: 면제 표에 있고 면제한 head = 판정 head인 `미확인`. exit 2: `통과(면제)`, 판정 표에 `판정` 열 없음 | 테스트 | `test_f_pl_03_ac14_judgement_cells` |
| `F-PL-03-AC15` | 면제 형식과 head | CP-8. 각각 exit 2: 날짜 `2026/11/18`, 빈 문구 `""`, 문구 `"<문구>"`, 면제한 head 7자, 면제 AC ID가 판정 표 어느 행과도 다름, 면제 절 없음. exit 1: 면제한 head ≠ 판정 head(옛 head 면제) | 테스트 | `test_f_pl_03_ac15_waiver_format_and_head` |
| `F-PL-03-AC16` | 갈음 | CP-8. 조상 MR이 유효한 갈음(A1~A6) → exit 0. 각각 exit 1: 줄의 조상 SHA 1글자 다름(A2. clone에 없는 SHA여도 exit 2가 아님), 줄의 자손 SHA ≠ 자손 MR head(A3), 현재 head 둘의 조상 관계 exit 1(A4), 자손 issue에 `depends_on` 없음(A5), 자손이 자기 판정에서 실패(A6), 자손도 `갈음`(A6). 각각 exit 2: 갈음 줄 없음, `—` 대신 `-`, SHA 39자, 같은 조상 갈음 줄 둘, clone에 현재 head 없음(받기 모드), 갈음 줄 있음 + `--clone` 없음(받기 모드, 안내 문구). 갈음 줄 없음 + `--clone` 없음 → `--clone` 때문에 실패하지 않고 다른 조건대로(모두 맞으면 exit 0) | 테스트 | `test_f_pl_03_ac16_substitution` |
| `F-PL-03-AC17` | MR → 원장 모으기 | 마일스톤 원장 3개(형식 2): A는 MR별 표에 이 MR, B는 일감 표에만 이 MR(MR별 표에 없음), C는 무관 → exit 1, 출력에 B. B를 고치면 exit 0이고 C는 출력에 없음. 마일스톤 없음 exit 1, 고른 원장 0개 exit 1, 후보 원장(형식 2)에 `## 일감` 표 없음 exit 2 | 테스트 | `test_f_pl_03_ac17_mr_to_ledgers` |
| `F-PL-03-AC18` | MR 조건 | 대상 ≠ 기본 exit 1. 파이프라인 `failed`·`running` exit 1, 파이프라인 sha ≠ head exit 1, 파이프라인 없음은 통과 | 테스트 | `test_f_pl_03_ac18_target_and_pipeline` |
| `F-PL-03-AC19` | 스냅숏 | CP-9. 가짜 glab(합성 JSON)으로 받기 → 3.3.3 키를 가진 파일 1개. `glab.path`는 가짜 glab의 실경로, `glab.version`은 가짜가 돌려준 첫 줄, `ledgers_source.from`은 `설정 [git] ledger_repo`(`--ledgers-in`을 주면 그 값). 그 파일로 `--from-snapshot` → stdout 바이트 같음(비교 범위는 stdout, stderr의 경로·실행 harness는 다를 수 있음), exit 같음, glab·git 호출 0회(가짜 glab 호출 기록, PATH에서 git 빼도 stdout 같음). 같은 이름 파일이 있으면 exit 2 | 테스트 | `test_f_pl_03_ac19_snapshot_replay_identical` |
| `F-PL-03-AC20` | glab 실패·읽기 전용 | CP-9. 과제 설정에 `[git] ledger_repo`가 없고 `--ledgers-in`도 없음 → exit 2, 안내 문구, 가짜 glab 호출 0회. 각각 exit 2이고 스냅숏 파일 0개: glab 없음, glab exit 1, JSON 아님. 모든 사례에서 가짜 glab이 받은 인자에 `-X`·`--method`·`-f`·`-F`·`--field`·`--raw-field`·`--input` 0회, `--version` 1회를 빼면 첫 인자 `api` | 테스트 | `test_f_pl_03_ac20_glab_failure_and_get_only` |
| `F-PL-03-AC21` | 원장 형식 오류 | CP-8. 각각 exit 2: `## AC 판정 표 (정본)` 없음, `### MR별 판정 head` 없음, MR별 표 관계 `자손`, 판정 표 AC ID 칸 범위 행(`F-AB-01-AC1`~`AC3`), 묶음 행(`F-AB-01-AC5` 외), `원장 형식: 3`. 형식 오류와 G5 실패가 같이 있으면 exit 2이고 둘 다 출력 | 테스트 | `test_f_pl_03_ac21_ledger_format_errors` |
| `F-PL-03-AC22` | m3 재현 (게이트) | 이 AC가 재는 것은 게이트 판정 논리(m3 구조: MR 둘·원장 둘·갈음)이고 m3의 판정 결과가 아니다. 전제(마스터 확인 2026-11-18): !5 `sha` f1c3341a2f86284a8a4872a7dd8ea5bd9cd97f91, !6 `sha` 3945b72d89a1b403c762e5069da0f963e80205f8, 둘 다 대상 dev(= 기본), head_pipeline이 같은 sha에서 success, 설명 `Closes #5`/`Closes #6`, 마일스톤 `project-flow-m3`. doc#35·doc#36에 `## 저장소별 일감` 표(저장소 칸 `project-flow`, MR 칸 `!5`/`!6`)가 있다. 받기 ①②③에서 마스터가 `--ledgers-in <[git] group>/doc`을 준다(7단계 판정 head에서 재고 첫 문서 MR merge를 기다리지 않음). 기대 원장 출처는 `--ledgers-in`. 키가 없을 때의 동작은 AC20(테스트)이 잰다. ① 진짜 glab 받기 모드로 project-flow !5·!6, 문서 저장소 원장(마일스톤 `project-flow-m3`) → doc#35·doc#36이 출력에 나오고(!5는 #35, !6은 둘 다) 각각 exit 2(형식 1 원장이 판정 대상). ② **가짜 glab 중계:** 실행 폴더에 `glab` 이름의 스크립트를 PATH 앞에 둔다. 원장 후보 목록 호출, #5·#6 issue 호출에는 고친 JSON 파일을 돌려주고 그 밖의 호출은 진짜 glab에 그대로 넘긴다. 고친 JSON의 원장 본문은 실행 폴더에서 만드는 **합성 본문**이다: doc#35·doc#36을 형식 2로(머리 두 줄, `## 일감` 표는 doc#35에 #5 !5·#6 !6 행, doc#36 일감 표는 #6 행만), m3 판정 행을 옮기되 각 issue AC마다 한 행(범위·묶음 행은 AC마다 나눔), #6(·#5)이 닫는 AC 중 원본에 행이 없거나 결과가 `통과`가 아닌 것은 `통과`로 채우고 채운 행 목록(AC ID, 원래 값)을 보고에 남긴다. head 칸 `3945b72d89a1b403c762e5069da0f963e80205f8`, doc#35 MR별: !5 `3945b72…` 갈음·!6 `3945b72…` 같음, doc#36 MR별: !6 `3945b72…` 같음, doc#35 갈음 줄 `갈음: !5 head f1c3341a2f86284a8a4872a7dd8ea5bd9cd97f91 ⊂ !6 head 3945b72d89a1b403c762e5069da0f963e80205f8 — 사용자 2026-11-18 "1번으로 하자"`, `면제: 없음`. #5·#6 본문은 AC11의 고친 완료 조건 + #6에 `depends_on: project-flow#5`. 받기 모드로 스냅숏을 만들고(조상 관계는 진짜 clone) !5·!6 각각 exit 0, 같은 스냅숏 `--from-snapshot`도 각각 exit 0. ③ 중계 파일에서 갈음 줄 조상 SHA 마지막 글자만 바꿔 다시 받으면 !5 exit 1(A2) | 구동 측정 | 받기 모드(진짜 glab·가짜 중계 모두)는 **마스터**가 돌린다: ① `draft_gate.py --mr <project-flow 경로>!5 --clone <project-flow> --out <run>/g1 --ledgers-in <[git] group>/doc` (!6도), ②③ 같은 명령을 `PATH=<run>/fake:$PATH`로. 마스터는 스냅숏과 고친 JSON·원래 응답의 `diff`, 채운 행 목록을 실행 폴더에 둔다. **실행자**는 GitLab에 닿지 않고 그 스냅숏마다 `draft_gate.py --from-snapshot <스냅숏>`만 돌려 exit code·stdout을 남기고, 마스터 받기 stdout과 바이트 단위로 같은지 `cmp`로 잰다(비교 범위는 stdout, stderr는 비교하지 않음) |
| `F-PL-03-AC23` | 템플릿 | 원장 템플릿 판정 절에 3.4의 MR별 판정 head 표 4열, 면제 표 4열과 `면제: 없음`, 갈음 줄 형식, SHA 40자·범위 행 금지 문장, Draft 게이트 줄. 저장소 issue 템플릿 완료 조건 3열 머리와 설명(해당 없음 줄, `-` 행). 채운 견본으로 게이트 통과는 [F-PL-05](F-PL-05.md) AC4가 잰다 | QA 시나리오 | 3.4 글자 `grep -cF` |
| `F-PL-03-AC24` | 규칙 문장 | 3.5 표의 확인 패턴이 모두 기대 건수(닫는 issue마다 `ac_ids.py`를 돌린다는 3-5-build·runner의 `닫는 issue마다`, runner `stderr`, 견본 `ledger_repo` 포함), QA가 걸린 줄 원문의 뜻을 판정 | QA 시나리오 | 3.5 표 패턴 (대조: `e0bf11a`에서 반대 결과) |
| `F-PL-03-AC25` | 하네스 테스트 전체 | `verify`(3.1 문자열: lint `uvx --offline ruff@0.17.5 check --no-cache harness tools` 뒤 `python -m unittest discover -s harness/tests -v`) exit 0, 기존 `test_mr_body.py` 포함. 그 출력과 이 마일스톤 project issue(하나) 본문으로 `ac_ids.py` exit 0 (자기 검사). 이 마일스톤 project issue 완료 조건은 3.4 형식(3열, AC 하나씩)으로 쓴다(2단계 지시, `e0bf11a` 규칙의 예외)(사용자 결정 2026-11-18 "예외 둠 (권장)") | 구동 측정 | 실행자 4·6단계 명령(lint 포함 verify) 그대로. issue 본문은 마스터가 받아 실행 폴더에 둔다 |
| `F-PL-03-AC26` | 표준 라이브러리만 | 두 스크립트의 **모든** import(최상위와 함수 안, `ast.walk`로 찾음)가 `sys.stdlib_module_names` 또는 허용 목록 `{"_config", "ac_ids"}`(정확히 이 둘, 폴더 전체 아님). 양성 대조: `draft_gate.py`에서 찾은 import에 함수 안 `ac_ids`가 들어 있다. r5: 최상위만 보던 기준을 넓힘(plugin-gate-parallel 4단계 설계 이의 1, `draft_gate.py`의 함수 안 `import ac_ids`) | 테스트 | `test_f_pl_03_ac26_stdlib_only` |
| `F-PL-03-AC27` | 해당 없음 줄 | 테스트 AC 0개(`-` 행만 또는 구동 측정 AC만) + `AC ID 검사: 해당 없음 — 문서만 바꿈` → exit 0, 결과 줄 `해당 없음`, verify 출력이 비어 있어도 같음. 각각 exit 2: 테스트 AC가 있는데 해당 없음 줄, 이유 빈 칸, 이유 `<이유>` | 테스트 | `test_f_pl_03_ac27_not_applicable_line` |
| `F-PL-03-AC28` | 원장 하나, 기능 여럿 | 형식 2 원장 1개에 기능 A(issue a, AC 3개 모두 통과)·기능 B(issue b, AC 2개 빈 판정): MR a exit 0, MR b exit 1(B 빈 판정). 판정 표 행 순서를 섞어도 같은 결과 | 테스트 | `test_f_pl_03_ac28_one_ledger_rows_by_issue` |
| `F-PL-03-AC29` | 판정 행 고르기 | 각각 exit 1: 닫는 issue의 AC 하나에 판정 행 없음, MR 설명에 `Closes` 없음, 판정 행 0개인 `feature` MR. exit 2: 같은 AC 판정 행이 두 원장에 하나씩, 일감 표 유형 `chore`·issue 라벨 `feature`로 다름. MR 설명에 `Closes #a`·`Closes #b` 둘: #b의 AC 하나가 빈 판정이면 exit 1(출력에 그 AC), 둘의 AC가 모두 통과면 exit 0이고 판정 AC 수 = 합집합 수. exit 0: 판정 행 0개 `bugfix` MR(일감 표 유형), 판정 행 0개 `chore` MR(일감 표 행 없음, issue 라벨) | 테스트 | `test_f_pl_03_ac29_rows_from_closing_issue` |
| `F-PL-03-AC30` | 대체·옛 형식 | CP-12. 주석 밖 줄 맨 앞에 `대체됨:` 줄이 있는 후보는 제외(출력 줄, exit에 영향 없음). HTML 주석 안이나 줄 중간의 `대체됨:`은 제외하지 않음. 같은 마일스톤의 무관한 형식 1 원장은 무시하고 exit 0. 판정 대상인 형식 1 원장은 exit 2 | 테스트 | `test_f_pl_03_ac30_replaced_and_format1` |
| `F-PL-03-AC31` | 스냅숏 본문 대조 | CP-9. 스냅숏의 원장 본문 한 글자만 바꾸고 `--from-snapshot` → exit 2, 출력에 바뀐 원장. issue 본문도 같음 | 테스트 | `test_f_pl_03_ac31_snapshot_body_hash` |
| `F-PL-03-AC32` | 머리 주석 복사 원장 | CP-12. 원장 템플릿처럼 본문이 HTML 주석(여러 줄, 안에 `대체됨: ` 설명과 `원장 형식: 2` 예시 포함)으로 시작하고 HTML 주석 밖의 첫 비어 있지 않은 줄이 `원장 형식: 2`인 원장 → 형식 2로 판별, 대체 제외 안 됨, 모든 행 통과면 exit 0. HTML 주석 밖의 첫 비어 있지 않은 줄이 `원장 형식: 3` → exit 2. 주석 밖에 `원장 형식:` 줄이 없고 주석 안에만 있음 → 형식 1 | 테스트 | `test_f_pl_03_ac32_header_comment_copied` |
| `F-PL-03-AC33` | 열은 머리 글자로 | CP-12. 같은 내용에서 열 순서만 섞고 모르는 열(`비고`)을 더한 세 표 — 원장 `## 일감` 표, 판정 표, issue 완료 조건 표(게이트와 `ac_ids.py` 둘 다) — 가 원래 표와 같은 exit와 같은 stdout. 필수 열 하나를 지우면 exit 2 | 테스트 | `test_f_pl_03_ac33_columns_by_header` |
| `F-PL-03-AC34` | lint 복잡도 상한 | `ruff.toml`의 select가 `C901`, max-complexity 10이고 `uvx --offline ruff@0.17.5 check --no-cache harness tools` exit 0. 과제 설정 `[verify] project`(문서 branch 판본 `docs/project.toml`)가 3.1 문자열과 같은 글자. 대조: 복잡도 11 함수를 담은 임시 파일을 `$RUN` 사본에 넣으면 `--output-format concise` 출력에서 `c11.py:.*C901` 줄 1건, exit 1 | 구동 측정 | [F-PL-03-qa.md](F-PL-03-qa.md) S6 명령(정규식과 명령은 S6 코드 블록 하나에만 둔다) |
| `F-PL-03-AC35` | 입력 오류 모두 출력 | 완료 조건 표에 열 `이 저장소의 증거`·`확인 방법` 둘 다 없고 `verify` 출력이 BOM 없이 UTF-8로 풀리지 않는 바이트(`b"\x80"`)인 입력 → exit 2, 입력 오류 줄 2개(빠진 열 줄 하나에 두 열 이름이 모두 있음, verify 출력 하나), 결과 줄 `입력 오류 2건`, 판정 줄 없음. 열 하나만 빠지면 그 열 이름 한 줄. `draft_gate.py`로 같은 판정 표(열 둘 빠짐)를 읽으면 그 오류 줄에도 두 열 이름이 모두 있다 | 테스트 | `test_f_pl_03_ac35_all_input_errors` |

## 6. QA 시나리오

QA가 `F-PL-03-qa.md`에 쓴다(15,000자 상한). r4 명세에 맞춰 QA가 다시 맞춘다. 증거 종류가 QA 시나리오·구동 측정인 AC11·AC22·AC23·AC24·AC25·AC34를 다루고, "0건"을 기대하는 grep은 `e0bf11a`에서 양성이 잡히는 대조를 함께 쓴다.

## 7. 설계 미정

없음. r1의 두 건은 사용자 결정(기록 0절 "0단계 복귀")으로 닫았다: 테스트 AC 0개 issue는 해당 없음 줄(3.2.2, AC27), 면제는 head SHA에 묶음(G6·G12, AC15).

## 8. 작성자가 정한 것

- lint 규칙은 `C901` 하나만 넣는다. 마스터 확인(2026-11-18): 지금 코드는 C901 위반 0이고, 기본 규칙을 켜면 E501(줄 길이)만 23건이라 이번 범위(복잡도 상한)를 넘는 일괄 수정을 피했다. 포맷 검사 등 다른 규칙은 후속이다. 원칙 5절의 `verify` 범위(테스트·lint·포맷 검사·복잡도 상한)와 다르므로 9단계 회고 후보로 기록한다.

- 파일 이름 `ac_ids.py`·`draft_gate.py`, 스냅숏 이름과 덮어쓰지 않음, `version: 1`, 스냅숏 키 구조(3.3.3).
- 증거 칸 `테스트 + QA 시나리오`는 테스트 AC로 센다.
- 인식하는 출력 형식 셋(pytest `-v`, unittest `-v`, Playwright `list`).
- 같은 AC에 실패 줄이 하나라도 있으면 "실패"(flaky 포함).
- UTF-16 BOM 입력 허용, ANSI 색 코드 지움.
- 저장소 issue 본문은 마스터가 받아 실행자에게 넘긴다(실행자는 GitLab에 닿지 않는다). 진짜 glab 받기는 마스터, 가짜 glab(합성) 받기와 `--from-snapshot`은 실행자도 돌린다(3.3.1).
- 실행마다 달라지는 값(입력 경로, 실행 harness)은 stderr, 스냅숏에서 온 값은 stdout(리뷰 CH3).
- glab 실경로·판본과 원장 저장소 출처를 스냅숏·stdout에 남기고, `--ledgers-in`은 설정 `[git] ledger_repo`를 덮는 선택 인자로 바꿈(리뷰 CH4, QA-N1, 사용자 결정). 이 과제 `docs/project.toml` 키는 첫 문서 MR(`[verify]`와 함께)에서 더한다.
- MR의 `Closes`를 모두 읽어 AC 합집합을 판정(리뷰 CH6. exit 2로 막는 안 대신, 닫는 issue를 빠뜨리지 않는 쪽).
- AC22 ②의 합성 원장은 m3 판정 행을 옮기고 빠지거나 `통과`가 아닌 행을 `통과`로 채운다(재는 것은 판정 논리, 채운 행은 보고에 남김).
- 조상 관계는 두 MR의 현재 head로 잰다(줄 SHA는 대조만, QA 지적 #2).
- 스냅숏을 다시 읽을 때 본문 sha256이 다르면 exit 2(QA 지적 #4).
- 대체 원장은 주석 밖 줄 맨 앞의 `대체됨:` 줄로도 제외(라벨을 떼지 않은 실수 대비).
- 일감 유형은 원장 일감 표가 먼저, 없으면 issue 라벨.
- 원장이 여럿이면 이 MR 행의 판정 head가 모두 같아야 한다(G10).
- 판정 행 중복은 형식 오류(exit 2), 판정 행 없음은 판정 실패(exit 1).
- 갈음은 한 단계만. 파이프라인은 없으면 통과, 있으면 head가 같고 `success`일 때만. MR 상태는 판정에 넣지 않는다.
- issue 표의 `-` 행은 AC ID 검사·게이트 모두 판정하지 않는다(확인 방법은 리뷰와 7단계에서 사람이 본다).

## 9. plugin-docs-roles 개정 (2026-11-20)

[project#30](https://gitlab.am.micube.dev/kimsj/project/-/issues/30) 댓글 6·7(project-flow M4 회고, 사용자 "① 원장 칸 검사 (권장), ② 격리 묶음 스크립트 (권장)")로 더한다. 근거: [L3 리포트](../../meetings/2026-11-20-plugin-docs-roles/report.md) 착수안 범위 ①. 3.1 공통 규칙(exit 0/1/2, 표준 라이브러리, stdout·stderr, 한계 문장)을 그대로 따른다.

| 개정 | 위치 | 근거 |
| --- | --- | --- |
| ① `draft_gate.py`가 고른 원장의 `## 일감` 표 `상태`·`MR` 칸을 검사(G14·G15) | 3.3.5 표 끝, AC36 | M4 원장 doc#51 `진행`, `project-flow!8`이 게이트를 통과 |
| ② 격리 묶음 만들기 `harness/checks/bundle.py` | 9.2(새), AC37~AC40 | M4 산출물 리뷰 r1 규칙 사본 빈 묶음(강제 장치 표 위반 3번째) |

### 9.1 원장 일감 표 값 (G14·G15)

| # | 조건 | 범위 | 어긋나면 |
| --- | --- | --- | --- |
| G14 | `## 일감` 표 `상태` 칸이 `대기`·`구현`·`검수`·`MR`·`구동`·`QA`·`Ready`·`merge`·`멈춤` 중 하나 | 고른 원장 전체, 모든 행 | 2 (행 번호·값을 찍음) |
| G15 | `## 일감` 표 `MR` 칸이 `-` 또는 `!<숫자>` | 같음 | 2 |

- 값 목록의 원본은 [F-PL-05](F-PL-05.md) 3.3과 원장 템플릿 머리 주석이다. 목록을 바꾸면 CP-12(형식 번호).
- 형식 오류라 판정 전에 exit 2다(3.1). 다른 입력 오류와 함께 모두 출력한다.
- 원장 템플릿 머리 주석에 "`draft_gate.py`가 상태·MR 칸을 검사한다" 한 줄.

### 9.2 격리 묶음 만들기 (`bundle.py`)

```
python <project>/harness/checks/bundle.py --out <새 폴더> \
    [--rule <파일>[#<제목 글자>]]... [--file <파일>]... [--limit-approved "<사용자 문구>"]
```

| 단계 | 동작 | 어긋나면 |
| --- | --- | --- |
| 1 폴더 | `--out`의 실제 경로(링크 풂)가 없거나 빈 폴더. `_config.repo_root()`와 과제 설정 위치 폴더의 부모(workspace) 밖 | 2 |
| 2 위쪽 지시 파일 | 그 폴더와 위쪽 모든 폴더에 `CLAUDE.md`·`CLAUDE.local.md`·`AGENTS.md`·`GEMINI.md`·`.agents/`·`.claude/` 없음 | 1 (찾은 경로) |
| 3 복사 | `--rule`·`--file`을 폴더에 복사. 이름이 지시 파일 이름과 같으면 `.copy`를 붙임. `#<제목 글자>`가 있으면 그 글자로 끝나는 제목 줄부터 같은 수준 이상의 다음 제목 전까지만 | 파일 없음·제목 없음 2 |
| 4 분류 | `--file` 원본이 project 저장소 `rules/`·`council/`·`milestone/` 아래면 규칙 사본인데 잘못 넘긴 것 | 2 |
| 5 빈 사본 | 규칙 사본(`--rule`) 하나라도 본문이 공백뿐(통째 파일은 전체, 절은 제목 줄 아래. 절은 제목 줄이 사본에 들어가 `wc -m` 0이 될 수 없음, 구현 중 정함 project#31) | 1 |
| 6 상한 | 규칙 사본 합 > 12,000자이고 `--limit-approved` 없음 | 1 |
| 7 목록 | 폴더에 `copies.txt`: 줄마다 `<묶음 안 이름>\t<원본 경로>\t<글자 수>\t<규칙 사본 / 자료>`, 끝줄 `규칙 사본 합 <n>자`, 승인 문구가 있으면 `상한 예외: "<문구>"` | — |

- exit 1·2면 만든 폴더를 지운다(반쯤 찬 묶음을 쓰지 않음). 글자 수는 `wc -m`과 같게 UTF-8 글자로 센다.
- `git archive`로 풀어 넣는 판정 head 파일(영역 산출물 리뷰)은 마스터가 먼저 임시 폴더에 풀고 `--rule`로 넘긴다(규칙 사본으로 셈, [isolation.md](../../../council/isolation.md) 절차 2).
- 규칙 문장: `isolation.md` 절차 1·2에 "묶음은 `harness/checks/bundle.py`로 만든다(위쪽 검사·사본 목록·상한)". 루트 `README.md` 강제 장치 표 "단계별로 정한 자료만 복사하고 규칙 사본을 센다" 행 강제 장치 칸 `스크립트 (손으로)`. `milestone/backlog.md` "격리 묶음 사본 목록 자동 생성·상한 검사" 행 지움.
- 묶음에 무엇을 넣을지는 스크립트가 정하지 않는다(isolation.md 표가 원본, 마스터가 고름). 한계 문장: `[bundle] 이 스크립트는 복사·글자 수·위쪽 지시 파일만 본다. 무엇을 넣었는지 맞는지는 보지 않는다.`

### 9.3 완료 조건 (이번 개정)

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-03-AC36` | 일감 표 값 | 합성 형식 2 원장, 다른 조건은 통과: 상태 `진행` → exit 2와 행 번호·`진행`. MR `project-flow!8` → exit 2. 둘 다 → 입력 오류 줄 2개. 상태 `멈춤`·MR `-`·`!12` → 통과(exit 0). 9값 각각 통과 | 테스트 | `test_f_pl_03_ac36_work_table_values` |
| `F-PL-03-AC37` | 묶음 정상 | 임시 폴더 아래 `--out`, 규칙 2개(하나는 `#<제목>`으로 절만) + 자료 1개(`AGENTS.md` 이름) → exit 0, `AGENTS.md.copy`, `copies.txt` 줄 3개 + 합 줄, 글자 수 = 파일 `wc -m`과 같음 | 테스트 | `test_f_pl_03_ac37_bundle_ok` |
| `F-PL-03-AC38` | 빈 사본·상한 | 제목 수준을 틀려 잘라낸 절이 빈 규칙 사본(M4 경우) → exit 1, 폴더 없음. 규칙 합 12,001자 → exit 1. 같은 입력 + `--limit-approved "예외"` → exit 0, `copies.txt`에 `상한 예외: "예외"` | 테스트 | `test_f_pl_03_ac38_empty_and_limit` |
| `F-PL-03-AC39` | 위쪽 지시 파일·위치 | 부모 폴더에 `CLAUDE.md`를 둔 임시 트리 → exit 1과 그 경로. `--out`이 저장소 안 → exit 2. 비지 않은 폴더 → exit 2 | 테스트 | `test_f_pl_03_ac39_upward_and_location` |
| `F-PL-03-AC40` | 분류·규칙 문장 | `--file`로 `council/` 아래 파일 → exit 2. `isolation.md`에 `bundle.py` 1, 루트 `README.md` 강제 장치 표 `isolation.md#절차` 행에 `스크립트 (손으로)` 1, `backlog.md`에 `사본 목록 자동 생성` 0(대조 `ce30217` 1) | 테스트 + QA 시나리오 | `test_f_pl_03_ac40_misfiled_rule`, grep |

작성자가 정한 것: G14·G15는 exit 2(형식), 스크립트 이름 `bundle.py`·자리 `harness/checks/`, 실패 때 폴더 삭제, `--limit-approved`, `--file`로 규칙을 넘기면 exit 2.

## 10. plugin-retro-promotions 개정 (2026-11-22)

[project#39](https://gitlab.am.micube.dev/kimsj/project/-/issues/39) 회고 승격으로 고친다. 근거: 요청서 `briefs/2026-11-22-plugin-retro-promotions.md` R3·R4·R7, [0단계 L2 리포트](../../meetings/2026-11-22-plugin-retro-promotions/report.md) 결정 11. 기준 커밋은 `project` `45d3195`.

| 개정 | 위치 | 근거 |
| --- | --- | --- |
| ① A5가 `depends_on` 사슬을 따라감 (R3) | 10.1, AC41·AC42 | 쌓인 MR 넷 갈음(plugin-architecture #38), project-flow-m5 !9(#13에 #11을 손으로 더함) |
| ② issue만 검사 (R4) | 10.2, AC43 | issue 본문 형식 실수 3건이 4단계에서야 잡힘(관찰 plugin-architecture 행) |
| ③ 격리 묶음 이미지 자산 (R7) | 10.3, AC44·AC45 | 장면 PNG를 마스터가 손으로 복사하고 `copies-png.txt`를 따로 씀(project-flow-m5) |

### 새 수단 3문

| 수단 | ① 붙는 I·K | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| A5 사슬 | K4, I2 | 기존 A5를 넓힘(검사 ID 그대로) | 없음 — 손으로 조상을 여럿 적던 우회가 필요 없어짐 |
| `ac_ids.py --issue-only` | K4, I2 | 같은 스크립트의 issue 읽기(3.2.2)를 그대로 씀. 새 스크립트를 두지 않음 | 없음 — 형식 기준은 한 곳(3.2.2) |
| `bundle.py --asset` | K4, I3 | `--file`은 UTF-8 글자 수를 세는 자료라 이미지를 넣으면 `copies.txt` 크기 칸 뜻이 바뀜. 인자를 나눔 | 마스터가 손으로 쓰던 `copies-png.txt`가 없어짐 |

### 10.1 A5 사슬 (①)

- 3.3.5 A5를 고친다: 자손 MR이 닫는 issue(번호 순)에서 시작해 같은 저장소의 `depends_on:` 항목을 적힌 순서대로 너비 우선으로 따라간다. 조상 MR이 닫는 issue에 닿는 즉시 A5를 만족하고 멈춘다. 직접 적은 경우(첫 단계에서 닿음)는 중간 issue를 보지 않고 만족한다.
- 받기(3.3.2): 갈음 줄이 있을 때 같은 순서로 따라가며 중간 issue를 같은 저장소에서 받아 스냅숏 `issues`에 넣는다. 조상 issue에 닿으면 더 받지 않는다. 다른 저장소 항목은 따라가지 않는다(A5는 같은 저장소의 쌓인 MR만 본다). 이미 본 issue는 다시 받지 않는다(순환이면 거기서 멈춤, 오류 아님). 깊이 상한 20(자손이 닫는 issue = 깊이 0), 21이 필요하면 exit 2.
- 판정: 따라갈 곳이 다 떨어졌는데 조상 issue에 닿지 않으면 exit 1 (A5, 지금 문구). 따라가다 스냅숏에 없는 issue를 만나면 exit 2 ("스냅숏에 issue #n 없음, 다시 받으세요"). 받기 중 GET 실패는 지금 받기 실패와 같이 exit 2.
- 스냅숏 version은 그대로 1(키를 더하지 않고 `issues`에 행이 늘 뿐). 같은 스냅숏이면 받기와 `--from-snapshot`의 stdout이 바이트 단위로 같다는 조건(3.3.3)은 사슬 사례에도 그대로다.
- 외부 도구 출력 줄(받기가 읽는 issue GET 응답, 합성 값으로 형식만 맞춤): `{"iid": 2, "project_id": 1000, "description": "depends_on: r#1\n", "state": "opened"}` — 출처: glab 1.113.0 `glab api projects/<id>/issues/<n>`(실제 응답의 키 이름·자료형, 값은 합성).

### 10.2 issue만 검사 (②)

- `ac_ids.py --issue <파일> --issue-only`: 3.2.2 AC 목록 읽기와 `AC ID 검사: 해당 없음` 줄 규칙만 돌린다. `--verify-log`는 받지 않는다(함께 주면 exit 2).
- exit 0 = 형식 맞음(테스트 AC 목록을 표로 찍음, 또는 `해당 없음`), 2 = issue 형식 오류(전체 모드와 같은 문구). exit 1은 쓰지 않는다(판정할 결과 줄이 없음).
- `2-ledger.md` 3번: 저장소 issue를 올리기 전에 본문 파일로 이 명령을 돌려 exit 0을 확인한다.

### 10.3 격리 묶음 이미지 자산 (③)

- `bundle.py --asset <파일>`(여러 번): 확장자 `.png`만(R7은 장면 PNG), 바이트 그대로 복사한다. 글자 수를 세지 않고 규칙 사본 합에도 넣지 않는다. `copies.txt`에 다른 행과 같은 칸(이름, 원본 경로, 크기, 분류)으로 적고 크기 칸은 바이트, 분류 칸은 `자산`이다.
- 상한: 장수 40, 합 20MB = 20,971,520바이트(작성자가 데이터 없이 정한 값). 40장·20,971,520바이트 정확히는 통과, 넘으면 exit 1. 그 밖 확장자·읽기 실패는 exit 2. 원본 경로가 과제 설정 `[data] protected_globs`에 걸리면 복사하지 않고 exit 2(`allow_globs` 예외는 자산에 쓰지 않는다. 맞추기 함수는 pre-commit 것을 같이 쓴다, 4단계 리뷰 보충)(현장 사진 같은 보호 이미지가 격리 묶음으로 나가지 않게). 과제 설정을 못 찾거나 키가 없으면 보호 여부를 모르므로 `--asset`이 있을 때만 exit 2(막는 쪽). 이름 겹침·위쪽 지시 파일 검사는 다른 자료와 같다.
- `council/isolation.md`: 절차 2번 문장(`--rule`·`--file`로 넘김)에 `--asset`(PNG). 표의 7단계 QA 판정 행에 "시안 장면 PNG(합성 값, `--asset`)", 과업 워크스루 행([F-PL-13](F-PL-13.md) 9.1)에 장면 PNG `--asset`(넣는 것의 원본은 그 표 하나).

### 10.4 완료 조건 (이번 개정)

grep으로 "1 이상"이나 "1"을 기대하는 글자는 `45d3195`에서 0이다(대조). 시나리오는 이 규칙을 따른다.

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-03-AC41` | A5 사슬 판정 | 합성 스냅숏: 자손 #3 `depends_on: r#2`, #2 `depends_on: r#1`, 조상이 #1을 닫음 → exit 0. 사슬 끊김(#2에 줄 없음) → exit 1 (A5). 순환(#2 → #3 → #2, #1에 닿지 않음) → exit 1. 다른 저장소 항목만(`other#1`) → exit 1. 사슬 중간 #2가 스냅숏에 없음 → exit 2. 직접 여럿 적음(#3 `depends_on: r#2, r#1`, `issues`에 #2 없음) → exit 0(첫 단계에서 닿음). 깊이 20에서 닿음 → exit 0. 같은 스냅숏 두 번 → stdout 바이트 같음 | 테스트 | `test_f_pl_03_ac41_a5_chain` |
| `F-PL-03-AC42` | 사슬 받기 | 가짜 glab(10.1 출력 줄 형식): 갈음 줄 있음 → 사슬 중간 issue GET이 issue마다 한 번(순환에서도 한 번), 조상에 닿은 뒤 GET 0, 다른 저장소 issue GET 0, 깊이 21 필요 → exit 2, 중간 GET 실패 → exit 2. 받기 stdout과 그 스냅숏 `--from-snapshot` stdout 바이트 같음 | 테스트 | `test_f_pl_03_ac42_chain_fetch` |
| `F-PL-03-AC43` | issue만 검사 | 관찰 plugin-architecture 행의 실수 셋을 넣은 합성 본문(AC 행 표 구분 깨짐, 테스트 AC 0인데 `AC ID 검사` 줄 없음, AC ID 안 백틱 `-`) → 각각 exit 2이고 문구가 전체 모드와 같음. 형식 맞는 본문 → exit 0. `AC ID 검사: 해당 없음 — <이유>` 본문 → exit 0. `--verify-log`를 함께 줌 → exit 2 | 테스트 | `test_f_pl_03_ac43_issue_only` |
| `F-PL-03-AC44` | 이미지 자산 | `--asset` PNG 둘 → 바이트 같은 사본, `copies.txt` 분류 `자산` 행 2(원본 경로 칸 있음), 규칙 사본 합 변화 0. `.jpg` → exit 2. 읽기 실패 → exit 2. 40장 → exit 0, 41장 → exit 1. 합 정확히 20,971,520바이트 → exit 0, 20,971,521 → exit 1. 합성 과제 설정 `protected_globs`에 걸리는 경로의 PNG → exit 2, 사본 없음. 설정 못 찾음 + `--asset` → exit 2, 설정에 `protected_globs` 키 없음 + `--asset` → exit 2, 설정 못 찾음 + `--file`만 → 지금과 같음. 자산 이름이 `--file` 사본과 겹침 → 지금 이름 겹침 규칙과 같은 exit | 테스트 | `test_f_pl_03_ac44_bundle_asset` |
| `F-PL-03-AC45` | 규칙 문장 | `2-ledger.md`에 `--issue-only` 1. `council/isolation.md`에 `--asset` 3(절차 2번, 7단계 QA 판정 행, 과업 워크스루 행) | QA 시나리오 | grep |

작성자가 정한 것: 사슬은 같은 저장소만·너비 우선·닿으면 멈춤, 깊이 상한 20, 스냅숏 version 유지, `--issue-only`는 exit 0/2만, 자산은 PNG만·상한 40장·20MB.

- QA 시나리오(이번 개정 AC41~45): [F-PL-03-qa-retro.md](F-PL-03-qa-retro.md)
