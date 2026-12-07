# F-PL-05 QA 시나리오

- 상태: `draft` (r3: 명세 r4, 1단계 리뷰 r3 반영)
- 작성: 2026-11-18, QA 역할(Opus 5.5, 직접 읽기). 입력: [F-PL-05.md](F-PL-05.md) 5절 AC 표·부록 A, [F-PL-03.md](F-PL-03.md) 3.3(게이트가 읽는 형식), [ADR-008](../../adr/ADR-008-project-plugin-glab-read-and-ledger-format.md)
- AC 문장 원본은 명세 5절입니다. 이 문서는 AC ID와 절차만 적습니다. 상한 15,000자.
- 다루는 AC: QA 시나리오 AC1~AC5·AC7~AC12, 구동 측정 AC6·AC13.

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정할 project MR head의 worktree(F-PL-03·04·05를 모두 넣은 최종 head), `$B` project `e0bf11a63f66998bc862cce4f8111d4c2bc91062`의 worktree, `$RUN` 실행 폴더(`pwd -P`), `$DOC` 이 문서 branch merge 뒤 문서 저장소 worktree(부록 A를 읽음).
- 줄임: `L=$P/milestone/templates/milestone-ledger.md`, `R=$P/milestone/templates/repo-issue.md`, `ST=$P/milestone/stages`, `BL=$B/milestone/templates/feature-ledger.md`, `GATE="python $P/harness/checks/draft_gate.py"`, 도움 함수 `c(){ printf '%s\t%s\t%s\n' "$(grep -cF -- "$2" "$1")" "$1" "$2"; }`.
- 명령은 표 밖 코드 블록에 둡니다. 원문 그대로 셸에 넣습니다. 모든 명령 전에 `export LC_ALL=en_US.UTF-8`. 출력 원문은 `$RUN/qa/S<n>.txt`, 합성 입력·도구·가짜 glab은 `$RUN/` 아래에만 두고 저장소 파일은 고치지 않습니다.
- 개수와 함께 `grep -nF` 줄 원문을 남깁니다. 문장 뜻은 QA가 원문으로 판정합니다.
- 0이나 "없음"을 기대하는 행은 같은 명령으로 양성 대조를 함께 돌립니다. 대조가 기대대로 안 나오면 그 행은 미확인입니다. 견본 원장·스냅숏은 합성 값만 씁니다.

## 실행자 절차

### S1 — AC1

```
test -e $L; echo "new=$?"; test -e $P/milestone/templates/feature-ledger.md; echo "old=$?"
awk '/<!--/{c=1} c{if(/-->/)c=0; next} NF{print; if(++n==2)exit}' $L
grep -nE '^#{2,3} ' $L
for h in '## 계획' '### 기능' '### 계획 변경' '## 일감' '## AC 판정 표 (정본)' '### MR별 판정 head' '### 면제' '### Draft 게이트' '### merge 뒤 검증' '### 반려 이력'; do printf '%s\t%s\n' "$(grep -cxF -- "$h" $L)" "$h"; done
# 대조
test -e $B/milestone/templates/milestone-ledger.md; echo "new=$?"; test -e $BL; echo "old=$?"
```

- 기대: new=0, old=1입니다. 주석 밖 첫 두 줄은 `원장 형식: 2`와 `갱신:`으로 시작하는 줄입니다. 제목 10개가 위 순서(줄 번호 오름차순)이고 각 1입니다.
- 대조: new=1, old=0입니다.
- 미확인: 대조가 기대와 다름.

### S2 — AC2

```
awk '/^## 일감$/{f=1;next}/^## /{f=0}f' $L | grep -m1 '^|' > $RUN/qa/S2-head.txt; cat $RUN/qa/S2-head.txt
for k in 유형 '기능 ID' '저장소 issue' depends_on 에이전트 branch MR 단계 회차 상태 '멈춤 사유' 결과; do c $RUN/qa/S2-head.txt "| $k |"; done
for f in L BL; do eval d=\$$f; sed -n '/<!--/,/-->/p' $d > $RUN/qa/S2-cmt-$f.txt
  for k in '대기 / 구현 / 검수 / MR / 구동 / QA / Ready / merge / 멈춤' '`0`~`9`' '<구현> / <리뷰 수정> / <QA 반려>' '완료' \
    '넘김 → <slug> <저장소 이름>#<번호> — "<사용자 문구>"' '버림 — "<사용자 문구>"' '열 이름으로 찾음' '순서와 모르는 열은 무시' '형식 번호를 올린다'; do
    c $RUN/qa/S2-cmt-$f.txt "$k"; done; done
grep -nF '대기 / 구현' $BL
```

- 기대: 열 12개가 각 1입니다. L 주석에서 9개 글자가 각 ≥1입니다. 단계 `0`~`9`는 백틱 없이 적혔으면 `grep -nF '0'~'9'` 줄 원문으로 QA가 판정합니다.
- 대조: `$B` feature-ledger 주석에서 문장 셋과 회차 형식은 0입니다. 상태 값 줄은 명세대로 `$B`에도 1인데, 주석 밖 일감 표 칸에 있으므로 마지막 grep으로 확인합니다.
- 미확인: 머리 줄을 못 찾음. 대조의 문장 셋이 0이 아님.

### S3 — AC3

```
c $L '| 기능 ID | 깊이 | 명세 | 설계@SHA | 계약 |'; c $L '깊음'; c $L '얕음'
awk '/^### 계획 변경$/{f=1;next}/^#/{f=0}f' $L | grep -m1 '^|' | grep -cF '사용자 문구'
c $L '사용자 문구 칸이 빈 변경은 범위 변경으로 인정하지 않는다'
```

- 기대: 각 ≥1입니다.
- 미확인: 계획 변경 표를 못 찾음.

### S4 — AC4

명세 AC4대로 견본 원장과 합성 응답은 QA가 정한 값으로 실행 폴더에 만들고, 실행자가 가짜 glab(GitLab에 닿지 않음) 받기와 `--from-snapshot`을 돌립니다(F-PL-03 3.3.1).

합성 값:
- 마일스톤 `qa-m`, 기본 branch `main`, 저장소 `grp/repo-a`·`grp/repo-b`, 문서 `grp/doc`, 원장 iid 1. head `H1`~`H4`는 `1`·`2`·`3`·`4`를 40번 반복한 값입니다.
- 일감 4개(유형, 기능 ID, MR, 닫는 issue, issue 라벨, 완료 조건 AC):
  - ① feature, `F-AB-01`, repo-a !11, `Closes #1`, `feature`, `F-AB-01-AC1`·`AC2`
  - ② feature, `F-AB-02, F-AB-03`, repo-a !12, `Closes #2`, `feature`, `F-AB-02-AC1`·`F-AB-03-AC1`
  - ③ feature, `F-AB-03`, repo-b !21, `Closes #3`, `feature`, `F-AB-03-AC2`
  - ④ bugfix, `-`, repo-b !22, `Closes #4`, `bugfix`, AC ID `-` 행 하나(`구동 측정`, 확인 방법 `python check.py`)와 `AC ID 검사: 해당 없음 — 문서만 바꿈`
- depends_on은 모두 `없음`입니다. issue 본문은 3열 완료 조건 표와 `## 실행` 절 `depends_on: 없음`입니다.

견본 원장 `$RUN/s4/ledger.md`는 L을 머리 주석째 복사하고 제목·절 순서는 두고 칸만 채웁니다.
- 기능 표 3행, 일감 표 4행(위 값, 단계 `7`, 회차 `1 / 0 / 0`, 상태 `QA`, 멈춤 사유 `-`, 결과 빈 칸).
- 판정 표는 AC 5행입니다. 각 `통과`, 재현·측정 채움, head는 그 AC가 든 일감의 MR head입니다.
- MR별 표 4행은 `repo-a !11 H1`, `repo-a !12 H2`, `repo-b !21 H3`, `repo-b !22 H4`이고 모두 `같음`입니다. `면제: 없음`.
- L과의 `diff -u`를 남깁니다.

변형은 세 가지입니다.
- `ledger-b.md`: MR별 `!22` 행만 지움.
- `ledger-c.md`: 일감 ④ 유형만 `feature`(issue #4 라벨 `bugfix` 그대로).
- `ledger-d.md`와 `QA_ISSUE4_LABEL=feature`: 유형과 라벨 둘 다 `feature`.

가짜 glab `$RUN/s4/fake/glab`(`#!/usr/bin/env python3`, 실행 권한)은 인자를 `$RUN/s4/glab-args.log`에 덧붙이고 다음처럼 답합니다.
- 인자가 `--version`·`version`이면 `glab version qa-fake` 한 줄.
- 경로가 `merge_requests/<n>`이면 MR JSON(`iid`, `sha`, `target_branch` `main`, `state` `opened`, `draft` true, `milestone.title` `qa-m`, `description` `Closes #<k>`, `head_pipeline` null, `merged_at` null).
- 경로가 `issues?`를 담으면 원장 배열(`iid` 1, `title` `[qa-m] 합성`, `state` `opened`, `labels` `["ledger","docs"]`, `description` = `$QA_LEDGER` 파일).
- 경로가 `/issues/<k>`면 issue JSON(`iid`, `labels`, `description`). #4 라벨은 `$QA_ISSUE4_LABEL`(없으면 `bugfix`).
- 그 밖 `projects/…`면 `{"default_branch":"main","path":"repo-a"}`(경로에 `repo-b`가 있으면 `repo-b`).

```
run(){ QA_LEDGER=$RUN/s4/$1 PATH=$RUN/s4/fake:$PATH $GATE --mr "$2" --ledgers-in grp/doc --out $RUN/s4/g-$3 --host gitlab.example.invalid > $RUN/s4/$3.recv.out 2> $RUN/s4/$3.recv.err; echo "$3 exit=$?"; }
run ledger.md 'grp/repo-a!11' a11; run ledger.md 'grp/repo-a!12' a12; run ledger.md 'grp/repo-b!21' b21; run ledger.md 'grp/repo-b!22' b22
run ledger-b.md 'grp/repo-b!22' vb; run ledger-c.md 'grp/repo-b!22' vc; QA_ISSUE4_LABEL=feature run ledger-d.md 'grp/repo-b!22' vd
for t in a11 a12 b21 b22 vb vc vd; do s=$(ls $RUN/s4/g-$t/*.json); $GATE --from-snapshot $s > $RUN/s4/$t.replay.out 2>/dev/null; echo "$t replay=$?"; cmp $RUN/s4/$t.recv.out $RUN/s4/$t.replay.out; done
grep -cE '(^| )(-X|--method|-f|-F|--field|--raw-field|--input)( |$)' $RUN/s4/glab-args.log
```

- 기대: a11·a12·b21·b22는 받기·재판정 모두 exit 0입니다. 닫는 issue 줄은 !11 판정 AC 2, !12 2, !21 1, !22 유형 bugfix·판정 AC 0입니다. 원장 출처 `--ledgers-in`, glab 판본 `glab version qa-fake`가 stdout에 있습니다.
- 기대 변형: vb exit 1(MR별 표에 이 MR 없음), vc exit 2(유형 불일치), vd exit 1(판정 행 0개 feature)입니다.
- 기대 공통: 모든 `cmp`가 차이 없음이고 금지 인자는 0입니다.
- 대조: ledger.md가 exit 0인 것이 vb·vc·vd의 대조입니다.
- 미확인: diff에 칸 채움 밖 변경(제목·절 순서·주석)이 있음. a11~b22 중 하나라도 exit 0이 아니면 변형 행은 미확인입니다.

### S5 — AC5

```
for b in $P $B; do c $b/milestone/stages/0-intake.md 'milestone-ledger.md'; wc -m $b/milestone/stages/0-intake.md; c $b/milestone/stages/2-ledger.md '0단계에 만든 원장을 채운다'; done
sed -n '/<!--/,/-->/p' $L > $RUN/qa/S5-cmt.txt; for k in '0단계 컨펌 직후' '그룹 마일스톤' 'Closes'; do c $RUN/qa/S5-cmt.txt "$k"; done
```

- 기대: `$P`의 0-intake 링크 1, `wc -m` 차 ≤150(`$B` 1,386), 2-ledger ≥1입니다. 주석 3개는 각 ≥1이고, 순서(문서 issue → 그룹 마일스톤(설명은 원장 링크) → 원장(계획 절) → 기록)와 "문서 MR `Closes`에 원장 번호를 넣지 않음"을 QA가 원문으로 판정합니다.
- 대조: `$B`에서 0, 0입니다.
- 미확인: 대조가 0이 아님.

### S6 — AC6

```
for b in P B; do eval d=\$$b; awk '/^## 구조/{f=1;print;next}/^## /{f=0}f' $d/milestone/README.md > $RUN/qa/S6-$b.md; wc -m $RUN/qa/S6-$b.md
  for k in '기능 ID 하나에 하나' '마일스톤 하나에 하나' '[<slug>] <한 줄 목표>' '기록' '문서 issue'; do c $RUN/qa/S6-$b.md "$k"; done; done
```

- 기대: `$P` ≤929, `기능 ID 하나에 하나` 0, `마일스톤 하나에 하나` 1, 원장 제목 ≥1입니다. 세 산출물 몫 문장은 QA가 원문으로 판정합니다.
- 대조: `$B` 929, 1, 0.
- 미확인: 대조값이 929·1·0이 아님.

### S7 — AC7

```
for b in $P $B; do for k in '원장 단위로' '기능 단위로' '기능의 전체 시나리오' '같은 기능의 QA 반려' '다른 기능도 멈출지' '이번 기능은' '같은 기능에서'; do c $b/milestone/stages/6-7-verify.md "$k"; done
  c $b/council/roles/qa.md '원장 전체 시나리오'; c $b/README.md '원장 전체 시나리오'; done
```

- 기대(`$P`): `원장 단위로` 0, `기능 단위로` ≥1, 핵심어 5개 각 1, qa.md·README 각 0.
- 대조(`$B`): `원장 단위로` 1, 핵심어 5개 0, qa.md·README 각 1.
- 미확인: 대조가 기대와 다름.

### S8 — AC8

```
for b in $P $B; do r=$b/milestone/templates/repo-issue.md; c $r '| AC ID | 이 저장소의 증거 | 확인 방법 |'; c $r 'AC ID 검사: 해당 없음 — <이유>'; c $r 'bugfix·chore만'
  awk '/^## 설계 반영/{f=1;next}/^## /{f=0}f' $b/milestone/stages/1-design.md > $RUN/qa/S8-d.md; c $RUN/qa/S8-d.md '기능 안 버그'; c $RUN/qa/S8-d.md '1단계 보충'; done
```

- 기대: `$P`에서 각 ≥1. 대조: `$B`에서 모두 0. 미확인: 대조가 0이 아님.

### S9 — AC9

```
for b in $P $B; do c $b/milestone/stages/2-ledger.md '두 issue에 걸침'; done; grep -nF '1단계' $ST/2-ledger.md
```

- 기대: `$P` ≥1이고, 걸치면 1단계에서 AC를 나눈다는 문장이 있습니다(원문). 대조: `$B` 0. 미확인: 대조가 0이 아님.

### S10 — AC10

```
for k in '두 번째 문서 MR' '결과' '닫'; do grep -nF "$k" $ST/8-9-close.md; done
for b in $P $B; do c $b/milestone/stages/8-9-close.md '원장의 저장소 issue가 모두 닫히면 원장을 닫는다'; done
sed -n '/<!--/,/-->/p' $L > $RUN/qa/S10-cmt.txt; for k in '대체됨:' 'ledger' '다시 받'; do c $RUN/qa/S10-cmt.txt "$k"; done
```

- 기대: 3.7 세 조건(결과 전부, issue 닫힘, 두 번째 문서 MR merge)이 원문에 있고 옛 문장은 0입니다. 주석에 라벨 뗌·`대체됨:` 줄, 쓰기 전 다시 받고 쓴 뒤 대조가 있습니다.
- 대조: 옛 문장 `$B` 1.
- 미확인: 대조가 1이 아님.

### S11 — AC11

```
for b in $P $B; do awk 'NR==1&&/^---$/{f=1;next} f&&/^---$/{exit} f' $b/skills/milestone/SKILL.md | grep '^description:' | grep -cF '이어서 <slug>[/<기능 ID>]'; done
grep -nF '<slug>/<기능 ID>' $P/milestone/README.md $P/skills/milestone/SKILL.md
grep -nF '일감 표에서' $P/milestone/README.md $P/skills/milestone/SKILL.md
wc -m $P/skills/milestone/SKILL.md
```

- 기대: `$P` description 줄 0입니다. `<slug>/<기능 ID>` 줄은 모두 "옛 키도 받는다" 문맥입니다(QA 원문 판정. description 밖 줄은 문맥만 봄). "일감 표에서 그 기능 ID 행부터" 뜻의 문장이 ≥1이고 SKILL ≤3,500입니다.
- 대조: `$B` description 줄 1.
- 미확인: 대조가 1이 아님.

### S12 — AC12

`$RUN/tools/appA.py`(실행자 작성)가 `$DOC/design/project-plugin/F-PL-05.md` 부록 A 표의 project 행(문서 저장소 행 제외)을 읽습니다.
- 파일 칸에 파일이 여럿이면 줄 칸과 순서대로 짝짓습니다. `README.md (루트)`는 `README.md`입니다.
- `(새 줄)`·`(새 파일)` 행은 ①에서 뺍니다.
- ① 남은 (파일, 줄)마다 `git -C $B show HEAD:<파일>`의 그 줄 원문을 꺼냅니다(빈 줄·표 구분 줄 제외). 그리고 `git -C $P show HEAD:<파일> | grep -cxF -- '<원문>'`을 셉니다. 옮겨 새로 씀은 `feature-ledger.md` 자리에서 셉니다(파일이 없으면 0).
- 겹침 대조: "그대로" 행의 원문이 다른 기능이 0으로 만드는 글자를 담는지 봅니다. 글자는 `테스트를 못 찾은 AC는`, `하네스 검사는 [승격 대기]`, `기능 ID 하네스 검사`, `Draft 게이트 검사`, `| 병렬 규칙 |`, `원장 단위로`, `원장 전체 시나리오`, `원장의 저장소 issue가 모두 닫히면`, `기능 ID 하나에 하나`, `이어서 <slug>[/<기능 ID>]`입니다.
- 출력: 행마다 파일·줄·처리·셈과 기대 맞음/어긋남, 겹침 행 수.

```
python3 $RUN/tools/appA.py $DOC/design/project-plugin/F-PL-05.md $B $P > $RUN/qa/S12-1.txt
python3 $RUN/tools/appA.py $DOC/design/project-plugin/F-PL-05.md $B $B > $RUN/qa/S12-1-ctl.txt   # 대조: head 대신 e0bf11a
git -C $P diff -U0 e0bf11a63f66998bc862cce4f8111d4c2bc91062..HEAD -- '*.md' '*.json' | grep -E '^(\+\+\+|[+-].*원장)' > $RUN/qa/S12-2-raw.txt
awk '/^\+\+\+ /{f=substr($2,3);next} f{print f}' $RUN/qa/S12-2-raw.txt | sort -u > $RUN/qa/S12-2-files.txt
# S12-2-files.txt를 부록 A project 파일 칸(새 줄·새 파일 행 포함) 목록과 대조: 목록 밖 / 목록 안으로 나눠 적음
```

- 기대 ①: 고침·지움·바꿔 씀·옮겨 새로 씀 줄은 모두 0이고, 그대로 줄은 모두 ≥1이며, 겹침 0입니다.
- 기대 ②: 목록 밖 파일 0이고, 목록 안 파일 ≥1(양성)과 그 목록이 있습니다.
- 대조: `S12-1-ctl.txt`에서 고침류 줄이 모두 ≥1(도구가 원문 줄을 찾음)입니다. 그대로 줄 ≥1. 겹침 대조 도구가 잡는지는 `3-5-build.md` 38행(고침 행) 원문에 같은 검사를 돌려 1건이 나오는 것으로 보입니다.
- 미확인: 대조에서 고침류 줄이 0으로 나옴(줄 번호·원문 추출 오류). 부록 A 표를 못 읽음.

### S13 — AC13

[F-PL-04-qa.md](F-PL-04-qa.md) S7과 같은 스크립트·같은 head로 잽니다. 같은 실행이면 그 결과를 이 AC 증거로 함께 씁니다.

- 기대: 단계 6개 합이 각 ≤30,000입니다.
- 대조: `$B`의 부록 값 6개와 일치합니다.
- 미확인: F-PL-04 S7의 미확인 조건과 같습니다.

시나리오 13개. 판정자 호출 없음(QA 판정 1회).
