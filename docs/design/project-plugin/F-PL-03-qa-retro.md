# F-PL-03 QA 시나리오: plugin-retro-promotions 개정

- 다루는 명세 절: [F-PL-03.md](F-PL-03.md) 10절 "plugin-retro-promotions 개정 (2026-11-22)"의 완료 조건 표(AC41~AC45).
- 대상: `project` 저장소 7단계 판정 head `<head>`(`$H`), 대조 base `45d3195`(`$B`). 저장소 경로 `<project>`(`$P`, 판정 head worktree).
- 측정 규칙: `g <ref> <글자> <경로…>`와 `sec <ref> <경로> <제목> <글자>`가 첫 칸에 찍는 일치 줄 수(`sec`은 `hd=<제목 수> n=<절 안 줄 수>`)로 세고, 표의 `1`은 정확히 1줄, `1 이상`은 그 이상까지 맞습니다. 외부 도구 출력 줄 사례는 해당하지 않습니다.

## 공통 규칙

- 변수: `$P`, `$H`(40자), `$RUN`(실행 폴더, `$P` 밖, `pwd -P`). 준비(worktree 만들기, verify 돌리기, 합성 파일 만들기)는 실행자가 하고 `$P` 파일은 고치지 않습니다. `마스터:`로 표시한 것만 마스터 몫입니다.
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
- 테스트 AC: `마스터:` 저장소 issue 완료 조건 본문 사본을 `$RUN/issue.md`로 넘깁니다. 실행자가 `$P`에서 project verify 명령(`project.toml`의 `project =` 줄 그대로)을 돌려 원출력을 `$RUN/verify.log`, exit code를 `$RUN/verify.exit`(`exit=<n>` 한 줄)에 저장합니다. 판정 순서: 그 테스트 이름 결과 줄이 `FAIL`·`ERROR`면 verify exit와 상관없이 실패, 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인`, 결과 줄이 빠졌으면 `미확인`입니다.

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `F-PL-03-AC41` | bash: `grep -n 'test_f_pl_03_ac41_a5_chain' $RUN/verify.log; cat $RUN/verify.exit` | `test_f_pl_03_ac41_a5_chain` 결과 줄 1줄이고 줄 끝 `ok`; `verify.exit`는 `exit=0` | 결과 줄이 `FAIL`·`ERROR`로 끝나면 verify exit와 상관없이 실패. 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인` | 결과 줄이 빠졌거나 `verify.log`·`verify.exit` 파일이 빠졌으면 `미확인` | 줄1~3(공통) |
| 2 | `F-PL-03-AC42` | bash: `grep -n 'test_f_pl_03_ac42_chain_fetch' $RUN/verify.log; cat $RUN/verify.exit` | `test_f_pl_03_ac42_chain_fetch` 결과 줄 1줄이고 줄 끝 `ok`; `verify.exit`는 `exit=0` | 결과 줄이 `FAIL`·`ERROR`로 끝나면 verify exit와 상관없이 실패. 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인` | 결과 줄이 빠졌거나 `verify.log`·`verify.exit` 파일이 빠졌으면 `미확인` | 줄1~3(공통) |
| 3 | `F-PL-03-AC43` | bash: `grep -n 'test_f_pl_03_ac43_issue_only' $RUN/verify.log; cat $RUN/verify.exit` | `test_f_pl_03_ac43_issue_only` 결과 줄 1줄이고 줄 끝 `ok`; `verify.exit`는 `exit=0` | 결과 줄이 `FAIL`·`ERROR`로 끝나면 verify exit와 상관없이 실패. 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인` | 결과 줄이 빠졌거나 `verify.log`·`verify.exit` 파일이 빠졌으면 `미확인` | 줄1~3(공통) |
| 4 | `F-PL-03-AC44` | bash: `grep -n 'test_f_pl_03_ac44_bundle_asset' $RUN/verify.log; cat $RUN/verify.exit` | `test_f_pl_03_ac44_bundle_asset` 결과 줄 1줄이고 줄 끝 `ok`; `verify.exit`는 `exit=0` | 결과 줄이 `FAIL`·`ERROR`로 끝나면 verify exit와 상관없이 실패. 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인` | 결과 줄이 빠졌거나 `verify.log`·`verify.exit` 파일이 빠졌으면 `미확인` | 줄1~3(공통) |
| 5 | `F-PL-03-AC41`~`F-PL-03-AC44` | bash: `python3 $P/harness/checks/ac_ids.py --issue $RUN/issue.md --verify-log $RUN/verify.log; echo exit=$?` | `exit=0`, 출력의 테스트 AC 표에서 AC41~AC44 행이 모두 `있음` | exit 1(결과를 못 찾은 AC)이면 그 AC 실패, 단 그 AC의 테스트 결과 줄이 `skipped`면 출력과 상관없이 그 AC는 `미확인`(실패 아님). exit 2(issue 형식)이면 전부 `미확인` | `issue.md`·`verify.log`가 빠졌으면 `미확인` | 줄1~3(공통) |
| 6 | `F-PL-03-AC45` | bash: `g $H '--issue-only' milestone/stages/2-ledger.md; g $H '--asset' council/isolation.md` | [양성] `2-ledger.md` 칸 1, `isolation.md` 칸 3(찍힌 세 줄이 절차 2번, 7단계 QA 판정 행, 과업 워크스루 행, 줄 머리 칸 이름이 출력에 보임) | 칸이 기대와 다르면 그 글자만 실패(고치지 않음). 세 줄이 다른 행이면 실패 | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 7 | `F-PL-03-AC45` | bash: `g $B '--issue-only' milestone/stages/2-ledger.md; g $B '--asset' council/isolation.md` | [없음] base에서 두 칸 모두 0; 대조: #6 | 1 이상이면 대조 규칙 위반으로 실패 | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
