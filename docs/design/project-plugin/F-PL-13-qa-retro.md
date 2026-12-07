# F-PL-13 QA 시나리오: plugin-retro-promotions 개정

- 다루는 명세 절: [F-PL-13.md](F-PL-13.md) 9절 "plugin-retro-promotions 개정 (2026-11-22)"의 완료 조건 표(AC13~AC19).
- 대상: `project` 저장소 7단계 판정 head `<head>`(`$H`), 대조 base `45d3195`(`$B`). 저장소 경로 `<project>`(`$P`, 판정 head worktree).
- 측정 규칙: `g <ref> <글자> <경로…>`와 `sec <ref> <경로> <제목> <글자>`가 첫 칸에 찍는 일치 줄 수(`sec`은 `hd=<제목 수> n=<절 안 줄 수>`)로 세고, 표의 `1`은 정확히 1줄, `1 이상`은 그 이상까지 맞습니다. 외부 도구 출력 줄 사례는 해당하지 않습니다.

## 공통 규칙

- 변수: `$P`, `$H`(40자), `$RUN`(실행 폴더, `$P` 밖, `pwd -P`), `$PB`(base worktree `$RUN/base`, `git -C $P worktree add $RUN/base 45d3195`로 실행자가 만듦), `마스터:` `$D`(문서 저장소 worktree)와 `$NM`(`tools/mockup/node_modules`를 가진 본 저장소 사본 경로). 준비(worktree 만들기, verify 돌리기, 합성 파일 만들기)는 실행자가 하고 `$P` 파일은 고치지 않습니다. `마스터:`로 표시한 것만 마스터 몫입니다.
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
- 도우미(`fm`은 frontmatter 안 `tools` 줄 검사, `hdrN`은 node 경로를 앞머리에 찍음, 합성 시안 폴더 `$S`(PNG는 `shoot.py`가 만듦)와 PNG 2장을 Pillow로 미리 만든 `$T`, 점 검사와 `png-raw`↔`png` 비교 스크립트, 임시 파일은 모두 `$RUN` 안). node·playwright·Chrome·Pillow가 없으면 그 행은 `미확인`이고 이유를 `R<행>.txt`에 적습니다.

```bash
fm(){ git -C $P show "$1:$2" > $RUN/qa/.s; awk '/^---$/{c++;next} c==1&&/^tools:/&&/Write/&&/Bash/{n++} END{print "tools_wb="n+0}' $RUN/qa/.s; }
hdrN(){ hdr; echo "NODE=$(command -v node)"; }
S=$RUN/qa/s19; T=$RUN/qa/s11; mkdir -p $S/src $S/png $T/src $T/png
printf '<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="tokens.css">\n<body style="margin:0;background:linear-gradient(90deg,#f33,#33f,#3f3,#fc0)"><h1>합성 시안 화면 확인용 본문 글자입니다 하나 둘 셋</h1>\n<div style="position:absolute;left:600px;top:600px;width:8px;height:8px;background:var(--c-ok)"></div>\n' > $S/src/index.html
printf ':root { --c-ok: #22a06b; }\n' > $S/src/tokens.css
cp $S/src/index.html $S/src/tokens.css $T/src/
printf '{"output":"deck.pptx","viewport":[1440,900],"screens":["S-001","S-002"],"slides":[{"type":"screen","image":"S-001","title":"a"},{"type":"screen","image":"S-002","title":"b"}]}' > $S/src/deck.json
cp $S/src/deck.json $T/src/deck.json
python3 -c "from PIL import Image; [Image.new('RGB',(64,40),(34,160,107)).save('$T/png/S-00%d.png'%i) for i in (1,2)]"
cat > $RUN/qa/dot.py <<'X'
import sys,os
from PIL import Image
for f in sorted(os.listdir(sys.argv[1])):
    im=Image.open(sys.argv[1]+'/'+f).convert('RGB'); s=im.width//1440; a=600*s; b=608*s
    px=[im.getpixel((x,y)) for x in range(a,b) for y in range(a,b)]
    print(f,'width=%d dot=%d ok=%d'%(im.width,len(px),sum(p==(34,160,107) for p in px)))
X
cat > $RUN/qa/cmp.py <<'X'
import sys,pathlib
from PIL import Image
v=pathlib.Path(sys.argv[1]); n=k=files=0; same=1
for r in sorted((v/'png-raw').glob('*.png')):
    c=v/'png'/r.name
    if not c.is_file(): same=0; continue
    a=Image.open(r).convert('RGB'); b=Image.open(c).convert('RGB'); files+=1
    if a.size!=b.size: same=0; continue
    for pa,pc in zip(a.getdata(),b.getdata()):
        if pa==(154,230,0): n+=1; k+=(pc==pa)
print('files=%d size_same=%d raw_px=%d kept=%d'%(files,same,n,k))
X
```
- 테스트 AC: `마스터:` 저장소 issue 완료 조건 본문 사본을 `$RUN/issue.md`로 넘깁니다. 실행자가 `$P`에서 project verify 명령(`project.toml`의 `project =` 줄 그대로)을 돌려 원출력을 `$RUN/verify.log`, exit code를 `$RUN/verify.exit`(`exit=<n>` 한 줄)에 저장합니다. 판정 순서: 그 테스트 이름 결과 줄이 `FAIL`·`ERROR`면 verify exit와 상관없이 실패, 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인`, 결과 줄이 빠졌으면 `미확인`입니다.

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `F-PL-13-AC13` | bash: `if git -C $P cat-file -e $H:agents/designer.md; then echo exists=yes; else echo exists=no; fi; fm $H agents/designer.md; g $H 'glab' agents/designer.md; g $H '워크스루' agents/designer.md; g $H 'walkthrough' agents/designer.md; g $H '지시문' agents/designer.md` | [양성] `exists=yes`, `tools_wb=1`, `glab` 칸 1, `지시문` 칸 1, `워크스루` 칸과 `walkthrough` 칸 중 하나 이상이 1 이상(둘 중 하나면 통과) | `exists=yes`가 아니면 실패(새 파일 빠짐). `tools_wb`가 1이 아니거나 칸이 기대와 다르면 그 글자만 실패 | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 2 | `F-PL-13-AC13` | bash: `g $B 'glab' agents/designer.md; g $B '워크스루' agents/designer.md; g $B 'walkthrough' agents/designer.md; g $B '지시문' agents/designer.md` | [없음] base에서 네 칸 모두 0; 대조: #1 | 1 이상이면 대조 규칙 위반으로 실패 | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 3 | `F-PL-13-AC13` | bash: `g $H 'designer.md' milestone/README.md; g $H 'agents/designer.md' skills/ui-mockup/SKILL.md` | [양성] 두 칸 첫 칸이 모두 1 | 칸이 1이 아니면 그 글자만 실패(고치지 않음) | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 4 | `F-PL-13-AC13` | bash: `g $B 'designer.md' milestone/README.md; g $B 'agents/designer.md' skills/ui-mockup/SKILL.md` | [없음] base에서 두 칸 모두 0; 대조: #3 | 1 이상이면 대조 규칙 위반으로 실패 | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 5 | `F-PL-13-AC14` | bash: `if git -C $P cat-file -e $H:council/roles/walkthrough.md; then echo exists=yes; else echo exists=no; fi; git -C $P show $H:council/roles/walkthrough.md > $RUN/qa/wt.md; sed -n 1p $RUN/qa/wt.md; g $H '워크스루' council/isolation.md; g $H 'walkthrough' agents/council-isolated.md; g $H 'walkthrough.md' skills/ui-mockup/SKILL.md; python3 $P/harness/checks/stage_read.py --root $P > $RUN/qa/R5.out 2>&1; echo exit=$?; grep -c '역할 walkthrough' $RUN/qa/R5.out` | [양성] `exists=yes`; 첫 줄이 `함께 읽음:`으로 시작; `isolation.md` 칸 2 이상, 나머지 두 칸 1; `exit=0`이고 마지막 수 1 | `exists=yes`가 아니면 실패(새 파일 빠짐). 첫 줄이 다르거나 칸이 기대와 다르면 그 글자만 실패. 마지막 수가 1이 아니면 실패 | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 6 | `F-PL-13-AC14` | bash: `g $B '워크스루' council/isolation.md; g $B 'walkthrough' agents/council-isolated.md; g $B 'walkthrough.md' skills/ui-mockup/SKILL.md` | [없음] base에서 세 칸 모두 0; 대조: #5 | 1 이상이면 대조 규칙 위반으로 실패 | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 7 | `F-PL-13-AC14` | bash: `python3 $RUN/base/harness/checks/stage_read.py --root $RUN/base > $RUN/qa/R7.out 2>&1; grep -c '역할 designer' $RUN/qa/R7.out; grep '역할 designer' $RUN/qa/R7.out` | [base] base `45d3195`에서 같은 명령의 `역할 designer` 줄 수 1(`[stage-read] 역할 designer: <자수>자 / 상한 <상한> — …` 형식) | 1이 아니면 #8가 `미확인` | `$RUN/base`를 못 만들면 `미확인` | 줄1~3(공통) |
| 8 | `F-PL-13-AC14` | bash: `grep -c '역할 walkthrough' $RUN/qa/R7.out` | [없음] base 출력의 `역할 walkthrough` 줄 수 0; 대조: #7 | 1 이상이면 대조 규칙 위반으로 실패 | #7가 `미확인`이면 `미확인` | 줄1~3(공통) |
| 9 | `F-PL-13-AC15` | bash: `g $B '5MB' tools/mockup/shoot.py` | [base] base `shoot.py`에서 첫 칸 1 이상 | 첫 칸이 0이면 #10가 `미확인` | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 10 | `F-PL-13-AC15` | bash: `g $H '5MB' 'tools/mockup/*.py' 'tools/mockup/*.js'` | [없음] 첫 칸 0; 대조: #9 | 1 이상이면 실패(코드에 값이 남음) | #9가 `미확인`이면 `미확인` | 줄1~3(공통) |
| 11 | `F-PL-13-AC15` | bash: `NODE=$(command -v node); if git -C $P cat-file -e $H:tools/mockup/size_check.py; then echo exists=yes; else echo exists=no; fi; cd $RUN/qa; for mb in 0.001 50; do printf '[data]\nmax_file_mb = %s\n' $mb > cfg-$mb.toml; GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=project.config GIT_CONFIG_VALUE_0=$RUN/qa/cfg-$mb.toml NODE_PATH=$NM/tools/mockup/node_modules $NODE $P/tools/mockup/build-deck.js $T > out-$mb.txt 2>&1; echo mb=$mb exit=$?; done; grep -c '화면 수를 줄이거나' out-0.001.txt` | `exists=yes`; `mb=0.001 exit=1`, `mb=50 exit=0`, 마지막 수(안내 문구 `deck.json의 화면 수를 줄이거나 시안 버전을 나눈다` 줄)가 1 이상 | `exists=yes`가 아니면 실패(새 파일 빠짐). `0.001`에서 exit가 1이 아니거나 안내 문구가 빠졌으면 실패. `50`에서 exit가 0이 아니면 실패 | `command -v node`가 비면 `미확인`. `$NM`·`$T` 폴더가 빠졌으면 `미확인` | 줄1~4(공통+`NODE=<node 경로>`) |
| 12 | `F-PL-13-AC16` | bash: `grep -n 'test_f_pl_13_ac16_shrink_keeps_tokens' $RUN/verify.log; cat $RUN/verify.exit` | `test_f_pl_13_ac16_shrink_keeps_tokens` 결과 줄 1줄이고 줄 끝 `ok`; `verify.exit`는 `exit=0` | 결과 줄이 `FAIL`·`ERROR`로 끝나면 verify exit와 상관없이 실패. 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인` | 결과 줄이 빠졌거나 `verify.log`·`verify.exit` 파일이 빠졌으면 `미확인` | 줄1~3(공통) |
| 13 | `F-PL-13-AC17` | bash: `grep -n 'test_f_pl_13_ac17_size_check' $RUN/verify.log; cat $RUN/verify.exit` | `test_f_pl_13_ac17_size_check` 결과 줄 1줄이고 줄 끝 `ok`; `verify.exit`는 `exit=0` | 결과 줄이 `FAIL`·`ERROR`로 끝나면 verify exit와 상관없이 실패. 줄 끝이 `skipped`이거나 `ok`인데 `exit=0`이 아니면 `미확인` | 결과 줄이 빠졌거나 `verify.log`·`verify.exit` 파일이 빠졌으면 `미확인` | 줄1~3(공통) |
| 14 | `F-PL-13-AC16`·`F-PL-13-AC17` | bash: `python3 $P/harness/checks/ac_ids.py --issue $RUN/issue.md --verify-log $RUN/verify.log; echo exit=$?` | `exit=0`, 출력의 테스트 AC 표에서 AC16·AC17 행이 모두 `있음` | exit 1(결과를 못 찾은 AC)이면 그 AC 실패, 단 그 AC의 테스트 결과 줄이 `skipped`면 출력과 상관없이 그 AC는 `미확인`(실패 아님). exit 2(issue 형식)이면 전부 `미확인` | `issue.md`·`verify.log`가 빠졌으면 `미확인` | 줄1~3(공통) |
| 15 | `F-PL-13-AC18` | bash: `g $H '패널 안 배치' milestone/stages/6-7-verify.md` | [양성] 첫 칸 1 | 1이 아니면 실패(고치지 않음) | 파일이 읽히지 않으면(`$H`·저장소 읽기 실패) `미확인` | 줄1~3(공통) |
| 16 | `F-PL-13-AC18` | bash: `g $B '패널 안 배치' milestone/stages/6-7-verify.md` | [없음] base 첫 칸 0; 대조: #15 | 1 이상이면 대조 규칙 위반으로 실패 | base ref를 읽을 수 없으면 `미확인` | 줄1~3(공통) |
| 17 | `F-PL-13-AC19` | bash: `NODE=$(command -v node); cd $RUN/qa; printf '[data]\nmax_file_mb = 50\n' > cfg-50.toml; python3 $P/tools/mockup/shoot.py $S > s19.out 2>&1; echo exit=$?; python3 dot.py $S/png; GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=project.config GIT_CONFIG_VALUE_0=$RUN/qa/cfg-50.toml NODE_PATH=$NM/tools/mockup/node_modules $NODE $P/tools/mockup/build-deck.js $S > s19b.out 2>&1; echo exit=$?` | `exit=0`(shoot), PNG 두 줄 모두 `width=2880`이고 `ok=` 값이 `dot=` 값과 같음(점 픽셀이 모두 (34,160,107)), 이어서 `exit=0`(build-deck, `max_file_mb = 50`) | 첫 `exit`가 0이 아니거나 `width`가 2880이 아니거나 `ok`가 `dot`보다 작으면 실패. build-deck exit가 0이 아니면 실패 | playwright·Chrome·Pillow·node가 없으면 `미확인`(실행 환경 없음, 이유를 `R<행>.txt`에 적음). | 줄1~4(공통+`NODE=<node 경로>`) |
| 18 | `F-PL-13-AC19` | bash: `cp -R $D/design/project-flow/mockups/v6 $RUN/qa/v6; cd $RUN/qa; python3 $P/tools/mockup/shoot.py --raw $RUN/qa/v6 > v6.out 2>&1; echo exit=$?; grep -c '보존 색 [0-9]*개:.*#9ae600' v6.out; python3 cmp.py $RUN/qa/v6` | `exit=0`, `보존 색 <n>개:` 줄 중 `#9ae600`이 든 줄 수 1 이상, `files=`가 1 이상이고 `size_same=1`이며 `raw_px=<N> kept=<N>`의 두 값이 같음(화면마다 `png-raw`에서 `#9ae600`이던 픽셀이 `png`에서 같음). 모든 화면에 그 색이 한 픽셀도 안 나와 `raw_px`가 비면 기록만(통과 기준 아님) | `exit`가 0이 아니거나 `#9ae600` 줄 수가 모자라거나 `files`가 1보다 적거나(`--raw` 저장 안 함) `kept`가 `raw_px`보다 작으면 실패 | `$D`·v6 폴더를 못 읽거나 playwright·Chrome·Pillow가 없으면 `미확인`(실행 환경 없음, 이유를 `R<행>.txt`에 적음). `size_same=0`이면 `미확인` | 줄1~5(공통+`DHEAD=$DH`, `DSTATUS_LINES=0`) |
