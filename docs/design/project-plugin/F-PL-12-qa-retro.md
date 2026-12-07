# F-PL-12 QA 시나리오: plugin-retro-promotions 개정

- 다루는 명세 절: [F-PL-12.md](F-PL-12.md) 9절 "plugin-retro-promotions 개정 (2026-11-22)"의 완료 조건 표(AC13~AC16).
- 대상: `project` 저장소 7단계 판정 head `<head>`(`$H`), 대조 base `45d3195`(`$B`). 저장소 경로 `<project>`(`$P`, 판정 head worktree).
- 측정 규칙: `g <ref> <글자> <경로…>`와 `sec <ref> <경로> <제목> <글자>`가 첫 칸에 찍는 일치 줄 수(`sec`은 `hd=<제목 수> n=<절 안 줄 수>`)로 세고, 표의 `1`은 정확히 1줄, `1 이상`은 그 이상까지 맞습니다. 외부 도구 출력 줄 사례는 해당하지 않습니다.

## 공통 규칙

- 변수: `$P`, `$H`(40자), `$RUN`(실행 폴더, `$P` 밖, `pwd -P`), `$PB`(base worktree `$RUN/base`, `git -C $P worktree add $RUN/base 45d3195`로 실행자가 만듦). 준비(worktree 만들기, verify 돌리기, 합성 파일 만들기)는 실행자가 하고 `$P` 파일은 고치지 않습니다. `마스터:`로 표시한 것만 마스터 몫입니다.
- 셸은 `bash`, 파이썬은 `python3`입니다. 각 행은 `{ hdr; …; } > $RUN/qa/R<행>.txt 2>&1`로 감쌉니다(`$D`가 있는 행은 `hdrD`). 실패한 시도는 `R<행>.txt.try<k>`로 남깁니다.
- 증거 앞머리(줄 위치로 잼): 줄1 `HEAD=$H`, 줄2 `STATUS_LINES=0`, 줄3 앞 7자 `BASE=45d3195`. `$D`가 있는 행은 줄4 `DHEAD=$DH`, 줄5 `DSTATUS_LINES=0`도 맞아야 합니다. 어긋나면 그 행은 `미확인`입니다. 결과는 그 아래 명령 순서이고 모자라는 줄은 `미확인`입니다.
- 표지([F-PL-06 9.1](F-PL-06.md)): 없음·0을 기대하는 행은 기대 결과 첫머리 `[없음]`과 `; 대조: #<행>`, 가리킨 행은 `[양성]`이나 `[base]`입니다. 대조 행이 돌지 못하면 가리키는 쪽도 `미확인`입니다.
- 대조 규칙: 명세의 grep `1`·`1 이상` 기대 글자는 `45d3195`에서 0이어야 합니다. 그 글자마다 base 행(`[없음]`)을 두고 대조는 같은 글자의 head 행(`[양성]`)입니다. base 값이 0이 아니면 실패입니다.
- 판정 기준: head에서 첫 칸이 기대보다 모자라거나(고치지 않음) 이번에 새로 만드는 파일(`agents/designer.md`, `council/roles/walkthrough.md`, `tools/mockup/size_check.py`·`shrink.py`, `harness/checks/scenario_ctrl.py`)이 `$H`에 빠졌으면 실패이고, `sec`의 `hd`가 1이 아니어도 실패입니다. `미확인`은 `$H`·저장소 자체를 못 읽을 때, 증거 앞머리가 어긋날 때, 테스트 결과 줄이 `skipped`이거나 `ok`인데 verify가 `exit=0`이 아니거나 결과 줄이 빠졌을 때, 실행 환경(node·playwright·Chrome·Pillow)이 빠졌을 때, 대조 행이 `미확인`일 때뿐입니다.
- 위치 조건("어느 절 안")은 `sec` 출력(`hd=1`이고 찍힌 줄이 그 절 안)으로만 판정합니다. 파일 전체 grep으로 위치를 주장하지 않습니다.
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따릅니다. 판정은 QA 1회.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 RUFF_NO_CACHE=true; B=45d3195; mkdir -p $RUN/qa
hdr(){ echo "HEAD=$(git -C $P rev-parse HEAD)"; echo "STATUS_LINES=$(git -C $P status --porcelain --ignored | wc -l | tr -d ' ')"; echo "BASE=$(git -C $P rev-parse $B)"; }
hdrD(){ hdr; echo "DHEAD=$(git -C $D rev-parse HEAD)"; echo "DSTATUS_LINES=$(git -C $D status --porcelain | wc -l | tr -d ' ')"; }
g(){ r=$1; p=$2; shift 2; git -C $P grep -n -F -e "$p" $r -- "$@" > $RUN/qa/.t; printf '%s\t%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$r" "$*" "$p"; cat $RUN/qa/.t; }
sec(){ git -C $P show "$1:$2" > $RUN/qa/.s 2>/dev/null; awk -v h="$3" -v k="$4" 'BEGIN{match(h,/^#+/);L=RLENGTH} index($0,h)==1{f=1;d++;next} f&&match($0,/^#+ /)&&RLENGTH-1<=L{f=0} f&&index($0,k){print NR"\t"$0;c++} END{print "hd="d+0" n="c+0}' $RUN/qa/.s > $RUN/qa/.t; printf '%s\t%s\t%s §%s\t%s\n' "$(tail -n 1 $RUN/qa/.t)" "$1" "$2" "$3" "$4"; sed '$d' $RUN/qa/.t; }
```
- 분량·이동 도우미(`mx`는 마스터 컨텍스트 행의 자수 30000 초과 줄 수, `val`은 그 줄의 자수 값, `moved`는 base README "GitLab 주체 확인" 항목에서 링크 대상 `](…)`만 지우고 마침표로 나눈 문장이 인자 파일(`rules/git-workflow.md`, 같은 링크 처리)에 그대로 있는지 셈):

```bash
mx(){ grep '^\[stage-read\] 마스터' "$1" > $RUN/qa/.m; sed -E 's/.*: ([0-9]+)자 \/ 상한 ([0-9]+).*/\1 \2/' $RUN/qa/.m > $RUN/qa/.n; awk '{n++; if($1>30000) o++} END{print "rows="n+0" over="o+0}' $RUN/qa/.n; }
val(){ grep "^\[stage-read\] 마스터 $2:" "$1" > $RUN/qa/.v; sed -E 's/.*: ([0-9]+)자 \/ 상한.*/\1/' $RUN/qa/.v; }
moved(){ git -C $P show $B:milestone/README.md > $RUN/qa/rb.md; grep 'GitLab 주체 확인' $RUN/qa/rb.md > $RUN/qa/item.raw; sed -E -e 's/^- //' -e 's/\]\([^)]*\)/]/g' $RUN/qa/item.raw > $RUN/qa/item.cl; tr '.' '\n' < $RUN/qa/item.cl | sed -E -e 's/^ +//' -e 's/ +$//' | grep -v '^$' > $RUN/qa/sent.txt; sed -E 's/\]\([^)]*\)/]/g' "$1" > $RUN/qa/cand.txt; m=0; while IFS= read -r l; do grep -qF -e "$l" $RUN/qa/cand.txt || m=$((m+1)); done < $RUN/qa/sent.txt; echo "sentences=$(wc -l < $RUN/qa/sent.txt | tr -d ' ') missing=$m"; }
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `F-PL-12-AC13` | bash: `g $H '비용 상한 초과' milestone/README.md; g $H '비용 상한' milestone/stages/0-intake.md` | [양성] 첫 칸: `README.md`의 `비용 상한 초과` 1, `0-intake.md`의 `비용 상한` 1 이상 | 칸이 기대보다 적으면 그 글자만 실패(고치지 않음) | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 2 | `F-PL-12-AC13` | bash: `g $B '비용 상한 초과' milestone/README.md; g $B '비용 상한' milestone/stages/0-intake.md` | [없음] base에서 두 칸 모두 0; 대조: #1 | 1 이상이면 대조 규칙 위반으로 실패 | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 3 | `F-PL-12-AC14` | bash: `for k in '누적' '상한 칸' '대화 기록' '0, 1, 2, 3~5, 6~7, 8, 9' '비용 상한 <옛 값> → <새 값>' '비용 상한 초과'; do sec $H milestone/templates/milestone-log.md '## 비용' "$k"; done` | [양성] 여섯 줄 모두 `hd=1`; `누적` 줄 `n=1` 이상, 나머지 다섯 줄 `n=1`(`상한 칸`은 열 이름 글자 그대로) | `hd`가 1이 아니면 실패. `n`이 기대보다 적으면 그 글자만 실패(고치지 않음) | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 4 | `F-PL-12-AC14` | bash: `for k in '누적' '상한 칸' '대화 기록' '0, 1, 2, 3~5, 6~7, 8, 9' '비용 상한 <옛 값> → <새 값>' '비용 상한 초과'; do sec $B milestone/templates/milestone-log.md '## 비용' "$k"; done` | [없음] base 비용 절(`hd=1`)에서 여섯 줄의 `n` 모두 0; 대조: #3 | `n`이 1 이상이면 실패. `hd`가 1이 아니면 대조 불가라 `미확인` | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 5 | `F-PL-12-AC15` | bash: `printf '[stage-read] 마스터 X: 30001자 / 상한 30000\n' > $RUN/qa/syn.txt; mx $RUN/qa/syn.txt` | [양성] 같은 파서가 합성 줄을 `rows=1 over=1`로 셈 | 다른 값이면 #6가 `미확인` | 합성 파일을 못 만들면 `미확인` | 줄1~3(공통) |
| 6 | `F-PL-12-AC15` | bash: `python3 $RUN/base/harness/checks/stage_read.py --root $RUN/base > $RUN/qa/R6.out 2>&1; mx $RUN/qa/R6.out; val $RUN/qa/R6.out 8` | [base] base `45d3195` 실제 출력(`[stage-read] 마스터 8: 29992자 / 상한 30000 — …`)에서 같은 파서가 `rows=11 over=0`, `val`이 29992 | 다른 값이면 파서 대조 실패이고 #7가 `미확인` | `$RUN/base`를 못 만들면 `미확인` | 줄1~3(공통) |
| 7 | `F-PL-12-AC15` | bash: `python3 $P/harness/checks/stage_read.py --root $P > $RUN/qa/R7.out 2>&1; echo exit=$?; mx $RUN/qa/R7.out; grep '늘 읽힘' $RUN/qa/R7.out` | [없음] `exit=0`이고 `over=0`(마스터 행에서 30000을 넘는 줄 수 0), `rows=`는 1 이상; 같은 출력의 `늘 읽힘` 줄 자수 ≤ 4195; 대조: #5, #6 | `over`가 1 이상이거나 `늘 읽힘` 자수가 4195를 넘으면 실패. `rows=`가 1보다 적으면 실패. 대조 행(#5·#6)이 `미확인`이면 `미확인` | `stage_read.py`가 안 돌면 `미확인` | 줄1~3(공통) |
| 8 | `F-PL-12-AC16` | bash: `g $B 'agent_token_item' milestone/README.md` | [base] base 첫 칸 1 이상 | 첫 칸이 0이면 #9가 `미확인` | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 9 | `F-PL-12-AC16` | bash: `g $H 'agent_token_item' milestone/README.md` | [없음] head 첫 칸 0; 대조: #8 | 1 이상이면 실패(옮기지 않음) | #8가 `미확인`이면 `미확인` | 줄1~3(공통) |
| 10 | `F-PL-12-AC16` | bash: `g $H '마일스톤 끝까지 기준' milestone/README.md; g $H 'GitLab 주체 확인' milestone/stages/0-intake.md` | [양성] 두 칸 첫 칸이 모두 1 | 칸이 1이 아니면 그 글자만 실패(고치지 않음) | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 11 | `F-PL-12-AC16` | bash: `g $B '마일스톤 끝까지 기준' milestone/README.md; g $B 'GitLab 주체 확인' milestone/stages/0-intake.md` | [없음] base에서 두 칸 모두 0; 대조: #10 | 1 이상이면 대조 규칙 위반으로 실패 | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 12 | `F-PL-12-AC16` | bash: `moved $RUN/qa/empty.add; sed '$d' $RUN/qa/sent.txt > $RUN/qa/syn-del.txt; moved $RUN/qa/syn-del.txt` | [양성] 문장 하나를 지운 합성 사본에서 두 번째 출력이 `sentences=`가 2 이상이고 `missing=1` | `missing`이 1이 아니면 #14가 `미확인` | `sentences`가 2보다 적으면 `미확인`(항목 줄을 못 찾음) | 줄1~3(공통) |
| 13 | `F-PL-12-AC16` | bash: `moved $RUN/qa/empty.add; sed -E 's/\]\(([^)]*)\)/](X)/g' $RUN/qa/item.raw > $RUN/qa/syn-link.txt; moved $RUN/qa/syn-link.txt` | [없음] 링크 대상만 바꾼 합성 사본에서 `missing=0`; 대조: #12 | `missing`이 1 이상이면 링크 처리가 틀려 #14도 `미확인` | #12이 `미확인`이면 `미확인` | 줄1~3(공통) |
| 14 | `F-PL-12-AC16` | bash: `git -C $P show $H:rules/git-workflow.md > $RUN/qa/gw-head.md; moved $RUN/qa/gw-head.md` | [없음] `sentences=`가 1 이상이고 `missing=0`(base README 항목의 각 문장이 head `rules/git-workflow.md`에 같은 처리로 그대로 있음, 링크만 다른 사본은 #13이 통과로 보임); 대조: #12 | `missing`이 1 이상이면 실패(옮긴 글이 빠짐). `sentences`가 1보다 적으면 실패. 대조 행(#12)이 `미확인`이면 `미확인` | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
