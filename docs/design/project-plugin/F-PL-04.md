# F-PL-04 병렬 규칙

- 상태: `draft` (r5: plugin-retro-promote 1단계 — AC3 `## 실행` 범위 명시, 3.1 기록. r4: 1단계 리뷰 r2 반영. r3: 리뷰 r1 반영. r2: 마일스톤 원장 구조, 깊이 깊음)
- 작성: 2026-11-18, kimsj (마스터 Opus 5.5, 영역 project-plugin 담당) / 리뷰: 반론자, QA
- 영역 설계: [project Plugin 설계](README.md)
- 읽는 계약: 없음 (저장소 하나, `project`)
- 변경 예상 지점: CP-10, CP-11, CP-6(분량 예산), CP-2(반려 상한을 그대로 씀)
- ADR: 없음
- 근거: [1차 회의 리포트](../../meetings/2026-11-18-plugin-gate-parallel/report.md) 결정 질문 2·3 합의, 사용자 결정 3·4. [2차 회의 리포트](../../meetings/2026-11-18-plugin-gate-parallel/report-ledger.md) 결정 질문 3·5("원장" 전제를 "기능"으로, 재판정 범위). 쌓인 MR 게이트(갈음 줄)는 [F-PL-03](F-PL-03.md) 3.3.5, 원장 일감 표는 [F-PL-05](F-PL-05.md) 3.3

## 1. 목적

마일스톤 원장 하나에 기능 여럿, 같은 저장소의 issue 여럿, 쌓인 branch(아래 issue head에서 위 issue가 시작)를 함께 돌릴 때 마스터가 단계마다 같은 판단을 하게 한다: 무엇을 동시에 해도 되는가, 겹치면 어떻게 하는가, 쌓인 branch를 어디부터 리뷰하는가, 어떤 순서·방식으로 merge하는가, merge 뒤 기본 branch를 누가 언제 재는가. 계약 저장소 사이 병렬은 지금 규칙(2단계 6번: 계약 확정 전 병렬 금지)을 그대로 둔다.

깊이를 깊음으로 둔다: 겹침 판정이 틀려도("겹치지 않음") 그럴듯해서 두 구현이 같은 파일을 고친 뒤에야 드러난다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 저장소 issue의 `paths`, `depends_on` | issue 본문 줄 | 2단계 마스터 |
| 입력 | 원장 일감 표(`depends_on` 칸), merge 순서 줄 | 원장 본문 | 2단계 마스터 |
| 입력 | 실제 diff 경로 | `git diff --name-only <기준>..<head>` | 4단계 마스터 |
| 출력 | 규칙 문장 | md (공통 README `## 병렬` 절 + 단계 파일 링크) | `project` |
| 출력 | 바뀐 템플릿 | `repo-issue.md`(`depends_on` 줄, `paths` 형식), `milestone-ledger.md`(겹침 줄, merge 뒤 검증 표, 아래만 merge 줄) | `project` |
| 출력 | 원장 기록 | 겹침 판정 결과, 실제 diff 결과, merge 뒤 검증 행, 아래만 merge된 날 | 원장 issue |

## 3. 동작

### 3.1 원본과 자리

- 규칙 문장의 원본은 `milestone/README.md`의 새 절 `## 병렬` 하나다. 단계 파일(2, 3-5, 8-9)과 `rules/git-workflow.md`는 그 절을 `README.md#병렬`로 링크하고, 그 단계에서 할 일을 한 줄로만 적는다. 링크 줄은 파일마다 **새 줄**로 두고 기존 줄에 덧붙이지 않는다(기존 줄의 처리는 [F-PL-05](F-PL-05.md) 부록 A대로 두기 위해). r5 기록: 이 목록이 AC가 요구한 줄 일부를 빠뜨린 일은 [F-PL-03](F-PL-03.md) 3.5 끝 기록. 겹침 정의 문장과 기한(7일) 문장은 README 밖에 두지 않는다(AC2).
- 공통 README는 모든 단계의 읽는 규칙에 들어간다. 0단계 여유가 작아 `## 병렬` 절은 **2,000자 이하**로 쓴다(F-PL-05 3.9, 부록). 넘치면 CP-11(별도 주제 파일로 빼고 필요한 단계의 `함께 읽음`에 넣음)이다.

### 3.2 허용과 상한

- 허용: 원장 하나 안의 기능 여럿, 기능 여럿에 걸친 일감, 같은 저장소의 여러 issue, 쌓인 branch. (전환 중이거나 형식 1 마일스톤이면 원장 여럿도 같은 규칙.)
- **동시 구현 상한:** 마일스톤 전체에서 단계 3(구현)인 일감 2개(`추정`. 실측은 m3의 차례로 쌓은 branch 하나뿐). 원장 일감 표 `단계` 칸이 `3`인 행 수로 센다. 승격 대기에 "동시 구현 상한" 행을 두고 다시 볼 조건은 "병렬로 돈 마일스톤 2개의 회고"로 적는다.
- 3단계 "첫 마일스톤은 … 직렬" 문장은 그대로 둔다(뜻은 F-PL-05 부록 A대로 "기능 1개").

### 3.3 `depends_on`

- 원본은 저장소 issue `## 실행` 절의 한 줄: `depends_on: <저장소 이름>#<번호>[, …]` 또는 `depends_on: 없음`. 쌓인 branch면 위 issue에 아래 issue를 적는다. 원장 일감 표 `depends_on` 칸은 같은 값이다(F-PL-05 3.3).
- 원장 merge 순서 줄은 `depends_on`의 위상 순서와 맞아야 한다(아래가 먼저). 2단계 대조 표에 "depends_on과 merge 순서" 항목, 원장 완료 조건에 "일감마다 `depends_on`(issue와 원장 칸이 같음)"과 "겹침 판정 결과"를 더한다.
- Draft 게이트의 갈음 조건 A5가 issue의 이 줄을 읽는다([F-PL-03](F-PL-03.md) 3.3.5).

### 3.4 경로 겹침 (2단계)

같은 저장소 issue끼리 `paths`를 짝마다 비교한다. 판정은 마스터가 하고 원장 `## 일감` 표 아래 `겹침:` 줄에 짝마다 적는다(`겹침: repo#5·repo#6 겹침 — verify.py` / `겹침: repo#5·repo#7 없음`).

- `paths` 항목은 파일 경로나 디렉터리 경로(끝에 `/`)다. glob(`*`, `?`, `[`)은 쓰지 않는다. 앞의 `./`는 없는 것으로 본다.
- **겹친다** = 두 항목이 같거나, 한쪽이 디렉터리이고 다른 쪽이 그 아래 경로다. README 규칙 문장은 이 글자("한쪽이 디렉터리이고 다른 쪽이 그 아래 경로")를 그대로 쓴다. 공용 파일(`verify.py`, lock 파일, `README.md` 등)도 예외 없이 같은 규칙이다.
- 겹치면 `depends_on`으로 쌓거나 차례로 한다. 겹친 채 따로 동시에 구현하지 않는다.

| 사례 | A | B | 판정 |
| --- | --- | --- | --- |
| 1 | `src/a/` | `src/a/b.py` | 겹침 |
| 2 | `src/a` (파일) | `src/ab/` | 겹치지 않음 |
| 3 | `src/a/` | `src/ab/` | 겹치지 않음 |
| 4 | `verify.py` | `./verify.py` | 겹침 |
| 5 | `docs/` | `src/docs/` | 겹치지 않음 |
| 6 | `src/` | `src/a/b/c.py` | 겹침 |

### 3.5 쌓인 branch (3·4단계)

- 위 issue branch는 아래 issue의 현재 head에서 만든다. 아래 head가 바뀌면 위 branch에 그 head를 들여온다(위 head가 바뀌므로 지금의 head 변경 규칙: 4단계는 바뀐 부분, 6·7단계는 전체).
- **4단계 리뷰 diff 기준(경우별):**
  - **쌓임** — `depends_on` issue의 현재 head가 이 head의 조상(`git merge-base --is-ancestor <depends_on head> <head>` exit 0)이고 그 아래 MR이 아직 merge되지 않음: `git diff <depends_on head>..<head>`.
  - **차례**(조상 아님), **아래가 이미 merge됨**, `depends_on: 없음`: `git diff $(git merge-base origin/<default_branch> <head>)..<head>`.
  - 쌓인 의존은 하나만 허용한다. `depends_on`이 여럿이면 쌓는 것은 하나이고, 나머지 issue는 merge된 뒤에 이 issue를 시작한다(3단계 배정 전에 마스터가 확인).
  - 쌓을 생각이었는데 조상이 아니면 들여오기부터 한다(차례로 바꾸려면 원장에 적는다).
- **실제 diff ⊂ paths:** 4단계에 마스터가 같은 기준으로 `git diff --name-only <기준>..<head>`를 뽑아, 파일마다 3.4 규칙으로 `paths`의 어느 항목 안인지 본다. 밖이 있으면 3단계 "`paths` 밖 파일" 규칙(멈추고 보고, 마스터가 issue `paths`를 고치고 기록)으로 가고, 고친 `paths`로 겹침 판정을 다시 한다. 결과(명령, 밖 파일 수)를 원장에 적는다.
- MR 대상은 위·아래 모두 `default_branch`다.

### 3.6 merge (8단계)

- 순서: 문서 MR → `depends_on` 위상 순서(아래 → 위). 원장 merge 순서 줄 그대로.
- **쌓인 아래 MR은 merge commit으로 merge한다**(squash·rebase 금지). `rules/git-workflow.md` "merge는 사람이"에 한 줄.
- 대상 branch만 움직이고 head가 그대로이면 Draft 게이트를 다시 하지 않는다. 충돌로 대상 branch를 들여오면 head 변경이다.
- **매 merge 뒤 검증:** 사람이 merge할 때마다 마스터가 그 merge commit에서 worktree를 만들어 실행자에게 `verify`와 AC ID 검사를 돌리게 한다. AC ID 검사는 merge된 MR이 닫은 issue마다 그 본문으로 `ac_ids.py`를 한 번씩 돌린다(모두 exit 0이어야 통과, [F-PL-03](F-PL-03.md) 3.2.1). 원장 `### merge 뒤 검증` 표에 적는다: MR, merge commit SHA(40자), `verify` exit, AC ID 검사 exit, 보고 파일.
- 실패하면 마스터는 되돌리지 않는다. bugfix 일감(같은 마일스톤, 원장 일감 표에 행, 사용자 문구와 함께 계획 변경)을 만들고 사용자에게 올린다(예외 "사용자 넘김").
- **아래만 merge된 상태:** 아래 MR만 merge되고 위 MR이 아래 merge(`merged_at`) 뒤 **7일(`추정` 초기값)** 넘게 merge되지 않거나, 위 MR의 기능이 QA 반려 상한(CP-2)에 닿으면, **아래 MR이 닫은 issue의 완료 조건 AC 행**을 그때의 `default_branch` head에서 다시 판정한다: 그 AC의 6단계 측정과 그 AC를 다루는 7단계 시나리오를 돌리고, 판정 행의 head 칸에 새 head를 덧붙여 결과를 적는다. 원장 `## 일감` 표 아래에 `아래만 merge: <저장소 이름>#<번호> <YYYY-MM-DD>` 줄을 두고(이 줄에는 기한을 쓰지 않는다), 마스터는 **단계 보고마다, 그리고 위 MR Draft 게이트 전에** 날짜를 본다. 재판정한 뒤 다시 7일이 지나면 또 재판정한다(그때 기준 날은 마지막 재판정 날이고, 줄의 날짜를 그 날로 고친다). 결과가 실패면 위와 같이 bugfix 일감과 사용자 보고.
- AC ID 하나는 저장소 issue 하나에만 있으므로(F-PL-05 3.3) 다시 잰 결과가 위 MR의 판정 행을 덮어쓰지 않는다.

```mermaid
flowchart TD
  D[문서 MR merge] --> L[아래 MR merge commit] --> V1[merge 뒤 검증: verify + AC ID 검사]
  V1 -->|실패| B[bugfix 일감 + 사용자]
  V1 --> Q{위 MR}
  Q -->|merge| V2[merge 뒤 검증] -->|실패| B
  Q -->|7일 넘음 또는 위 MR 기능 반려 상한| R[아래 MR이 닫은 issue AC 행을 default_branch에서 다시 판정]
  R -->|실패| B
```

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| `paths`에 glob이 있음 | 2단계에서 마스터가 경로로 풀어 적는다. 풀 수 없으면 겹침으로 본다 |
| `depends_on`이 여럿 | 쌓는 것은 하나만. 나머지는 merge된 뒤 시작하고, diff 기준은 쌓은 하나로 정한다(3.5) |
| 차례로 한 의존, 아래가 이미 merge된 위 issue | diff 기준 `merge-base(origin/<default>, head)..head`(3.5). `<아래 head>..<head>`로 재면 기본 branch에 들어온 남의 변경이 섞여 `paths` 밖이 거짓으로 나온다 |
| 쌓인 셋 이상 | 갈음은 한 단계만이라([F-PL-03](F-PL-03.md) A6) 셋째부터는 따로 6·7단계를 돈다 |
| 겹침이 4단계에서 처음 드러남 | 3단계 `paths` 밖 규칙 → 겹침 다시 판정. 동시에 구현 중인 짝이면 나중 쪽을 멈춘다(상태 `멈춤`, 멈춤 사유 칸) |
| 서로 `depends_on` (순환) | 2단계 원장 완료 조건 미달. 나누기를 다시 한다 |
| merge 뒤 검증을 못 돌림 (환경 없음) | "미확인"으로 적고 사용자에게 보고. 다음 merge 전에 돌린다 |
| 기능 ID 없는 일감이 쌓임 | 같은 규칙. 아래만 merge 재판정은 그 issue의 완료 조건 행(확인 방법)을 다시 확인한다 |
| 계약이 걸린 저장소 사이 | 이 규칙 밖. 2단계 6번 그대로 |
| 마지막 merge 뒤 6단계 smoke | 넣지 않는다(합의 밖). 매 merge 뒤 검증으로 대신한다 |

## 5. 완료 조건 (원본)

측정은 7단계 판정 head(project 저장소), 단위는 `wc -m`(UTF-8 로캘). grep은 `grep -cF`(글자 그대로). "0건"을 기대하는 grep은 `e0bf11a`에서 양성이 잡히는 대조를 함께 쓴다.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-04-AC1` | 병렬 절 | `milestone/README.md`에 `## 병렬` 절 하나, 2,000자 이하. CP-10·CP-11. 절 안에 핵심어 15개가 각 1건 이상: ① `계약` ② `동시 구현 상한` ③ `추정` ④ `depends_on:` ⑤ `한쪽이 디렉터리이고 다른 쪽이 그 아래 경로` ⑥ `공용 파일` ⑦ `glob` ⑧ `<depends_on head>..<head>` ⑨ `--name-only` ⑩ `merge commit` ⑪ `merge 뒤 검증` ⑫ `7일` ⑬ `merge-base` ⑭ `Draft 게이트 전` ⑮ `닫은 issue마다`. QA가 절 전문을 읽고 3.2~3.6과 뜻이 같은지 판정 | QA 시나리오 | 절 추출 `awk '/^## 병렬/{f=1;next} /^## /{f=0} f'` 후 `wc -m`, 핵심어별 `grep -cF` |
| `F-PL-04-AC2` | 링크와 원본 하나 | `stages/2-ledger.md`, `stages/3-5-build.md`, `stages/8-9-close.md`, `rules/git-workflow.md`에 `README.md#병렬` 각 1건 이상, 그 줄은 `e0bf11a`에 없던 새 줄(`git diff -U0`의 `+` 줄이고 같은 위치에 `-` 줄 없음). 3-5-build 4단계 2번에 `depends_on` 분기. `git grep -lF '한쪽이 디렉터리이고' -- '*.md'` 결과가 `milestone/README.md` 하나. `git grep -lF '7일' -- milestone rules agents skills`가 `milestone/README.md` 하나(원장 템플릿의 `아래만 merge:` 줄에는 기한이 없음) | QA 시나리오 | 위 명령 그대로 |
| `F-PL-04-AC3` | 템플릿·완료 조건 | `repo-issue.md` `## 실행` 절 안에 `depends_on:` 줄과 `paths` glob 금지 문장 **둘 다**(r5: "`## 실행`에"가 두 항목 모두에 걸림, plugin-gate-parallel 4단계 r3 설계 이의. project `5bf6e95`이 이미 그렇다). `milestone-ledger.md`에 `겹침:` 줄, `### merge 뒤 검증` 표(5열: MR, merge commit SHA (40자), verify exit, AC ID 검사 exit, 보고), `아래만 merge:` 줄 견본. `2-ledger.md` 원장 완료 조건에 `depends_on`·겹침 판정, 대조 표 항목 `depends_on과 merge 순서` | QA 시나리오 | 글자별 `grep -cF` |
| `F-PL-04-AC4` | 겹침 사례 | 3.4 표 사례 1~6을 README 규칙 문장만 보고 판정한 결과가 표와 같음. 판정자는 마스터가 부르는 격리 판정자 1명(7단계 QA 판정과 다른 호출)이고 묶음에는 `## 병렬` 절과 사례의 A·B만 넣는다(판정 칸 없음) | QA 시나리오 | 격리 호출 1회, 6개 판정을 표와 대조 |
| `F-PL-04-AC5` | merge 방식 | `rules/git-workflow.md` "merge는 사람이" 절에 `merge commit`과 `squash` 금지 문장, `README.md#병렬` 링크 | QA 시나리오 | 절 추출 후 `grep -cF` |
| `F-PL-04-AC6` | 승격 대기 | `backlog.md`에서 `| 병렬 규칙 |` 0건, `동시 구현 상한` 행 1건(다시 볼 조건 칸에 `병렬로 돈 마일스톤 2개`) | QA 시나리오 | `grep -cF` (대조: `e0bf11a`에서 `| 병렬 규칙 |` 1) |
| `F-PL-04-AC7` | 분량 예산 | CP-6. 단계 파일 6개(0, 1, 2, 3-5, 6-7, 8-9) 각각 공통 README + 그 단계 파일 + 첫 줄 `함께 읽음` 파일 + `skills/milestone/SKILL.md` 합 30,000자 이하, SKILL 3,500자 이하. F-PL-03·04·05를 모두 넣은 최종 head(F-PL-05 AC13과 같은 측정) | 구동 측정 | 단계마다 `cat <목록> \| wc -m` (F-PL-02 AC1과 같은 목록) |

## 6. QA 시나리오

QA가 `F-PL-04-qa.md`에 쓴다(15,000자 상한). r3 명세에 맞춰 QA가 다시 맞춘다. AC1~AC6을 다룬다.

## 7. 설계 미정

없음. 공용 파일 처리는 1차 합의가 설계에 맡겼고 8절에서 정했다.

## 8. 작성자가 정한 것

- 공용 파일도 예외 없이 겹침으로 본다(예외 목록이 구멍이 되지 않게. 상한 2라 직렬 비용이 작다).
- `paths`에 glob 금지, `./` 무시, 디렉터리는 끝 `/`.
- 동시 구현 상한은 원장 일감 표 `단계` 칸이 `3`인 행 수로 센다.
- 7일은 아래 MR `merged_at`(재판정 뒤에는 마지막 재판정 날)부터 센다. 단계 보고마다와 위 MR Draft 게이트 전에 본다(리뷰 CH11).
- 쌓인 의존은 하나만, diff 기준은 쌓임/차례·아래 merge됨으로 나눈다(리뷰 CH9). 기한 글자는 README에만 두고 원장 줄에는 날짜만.
- 아래만 merge 재판정은 판정 행 head 칸에 새 head를 덧붙인다(F-PL-03 G4의 `, ` 형식).
- 겹침 판정·실제 diff 결과·merge 뒤 검증은 원장에 적는다(진행 중 상태는 원장).
- 마지막 merge 뒤 smoke는 넣지 않는다.

## 부록. 분량 여유 (project@`e0bf11a`)

| 단계 | 지금 합 | 여유 |
| --- | --- | --- |
| 0 | 27,340 | 2,660 |
| 1 | 26,548 | 3,452 |
| 2 | 11,077 | 18,923 |
| 3·4·5 | 24,315 | 5,685 |
| 6·7 | 21,370 | 8,630 |
| 8·9 | 26,035 | 3,965 |

공통 README 7,199 + SKILL 2,008 = 9,207이 모든 단계에 들어간다. `## 병렬` 절 2,000자와 F-PL-03(약 100자), F-PL-05(구조 절은 늘리지 않음, 0-intake 150자 이하)를 더하면 0단계 여유는 약 400~600자다(`추정`). 최종 실측은 AC7.
