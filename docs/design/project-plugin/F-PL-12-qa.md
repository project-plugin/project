# F-PL-12 QA 시나리오

- 상태: `draft` (r6, 2026-11-21 7단계 시나리오 결함 고침)
- 작성: 2026-11-21, QA 역할(직접 읽기). 입력: [F-PL-12.md](F-PL-12.md) 3절·5절 AC 표, 변경 전 기준 project `7bdbf03`. 형식 참고 [F-PL-10-qa.md](F-PL-10-qa.md).
- AC 문장 원본은 명세 5절. 여기에는 AC ID와 절차만 적는다. 상한 15,000자(`wc -m`).
- 다루는 AC: AC<n> → S<n>(1~12). 테스트 AC6, 구동 측정 AC11, 통합 시험 AC3은 새 세션 기록을 읽는다.
- 외부 도구 출력 줄: S3은 Claude Code 2.1.329 세션 기록(JSONL)의 `tool_use` 줄을 읽는다. 실제 줄 사례와 출처는 명세 5절(하위 에이전트 기록 `~/.claude/projects/<작업 폴더>/<세션>/subagents/agent-<id>.jsonl`, 경로 가명, `json.dumps`로 다시 써 공백이 원문과 다를 수 있으나 jq로 읽어 무관). S3 줄12가 그 줄로 jq 필터를 대조한다.
- 고객 원본 데이터는 열지 않는다. S3 세션은 `Read`·`Glob`·`Grep`만 허용하고 GitLab 쓰기를 하지 않는다.

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정 project head worktree, `$H` 그 head 40자, `$D` 판정 docs worktree(S3 격리 폴더의 원본), `$RUN` 실행 폴더(`$P`·`$D` 밖, `pwd -P`). `BC=7bdbf03`은 변경 전 기준(`$PB` = 실행자가 만드는 base worktree).
- 준비 단계도 실행자가 돌린다. GitLab 쓰기는 없다. 원격 읽기는 S12의 `마스터:` 스냅숏 GET뿐이다.
- **셸:** 명령 칸은 모두 `bash`(`LC_ALL=en_US.UTF-8`). 각 시나리오는 `{ hdr; …; } > $RUN/qa/S<n>.txt 2>&1`로 감싼다. 실패한 시도는 `S<n>.txt.try<k>`로 남긴다.
- **증거 앞머리와 건너뛰기(줄 위치로 잰다, 글자 포함으로 재지 않는다):** `S<n>.txt` 줄1이 `HEAD=$H`가 아니거나, 줄2가 `STATUS_LINES=0`이 아니거나, 줄3 앞 7자가 `BASE=7bdbf03`이 아니면 그 시나리오 전체가 `미확인`이다. 명령 결과는 줄4부터 명령 순서대로 한 줄씩이며 "줄 N" 기대는 이 번호다. 줄이 모자라면 그 줄은 미확인이다.
- **grep 세는 법:** `g`가 첫 칸에 찍는 일치 줄 수(파일 합). "1"은 1 이상, "0"은 0. "0" 기대 행은 `$BC`나 합성 입력에서 같은 명령이 1 이상이어야 잰 것이고 아니면 그 행은 미확인이다(양성 대조).
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따른다. 판정은 QA 1회.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; BC=7bdbf03; mkdir -p $RUN/qa/ctl; PB=$RUN/qa/base
git -C $P rev-parse HEAD; git -C $P cat-file -t $BC; git -C $P worktree add --detach $PB $BC
hdr(){ echo "HEAD=$(git -C $P rev-parse HEAD)"; echo "STATUS_LINES=$(git -C $P status --porcelain --ignored | wc -l | tr -d ' ')"; echo "BASE=$(git -C $PB rev-parse HEAD | cut -c1-7)"; }
g(){ printf '%s\t%s\t%s\t%s\n' "$(git -C $P grep -c -F -e "$3" $1 -- "$2" | awk -F: '{s+=$NF} END{print s+0}')" "$1" "$2" "$3"; }
cnt(){ git -C $P show $1:$2 2>/dev/null | grep -cF -- "$3"; }
python -m pytest --version >/dev/null 2>&1 || { python3 -m venv $RUN/venv && $RUN/venv/bin/pip -q install pytest; export PATH=$RUN/venv/bin:$PATH; }; export PYTEST_ADDOPTS='-p no:cacheprovider' PYTHONDONTWRITEBYTECODE=1
```

- 저장소 러너는 unittest라 pytest가 없을 수 있다. 없으면 위 줄이 `$RUN/venv`에 설치한다(S6 명령은 그대로).

## 실행자 절차

### S1 — AC1 (bash)

```bash
nm(){ awk 'NR==1&&$0!="---"{exit} NR>1&&/^---$/{exit} NR>1&&/^name:/{sub(/^name: */,"");print}'; }
{ hdr; for n in intake design run close; do f=skills/$n/SKILL.md; git -C $P cat-file -e $H:$f 2>/dev/null; e=$?
echo "$n exists=$e name=$(git -C $P show $H:$f 2>/dev/null | nm) chars=$(git -C $P show $H:$f 2>/dev/null | wc -m | tr -d ' ')"; done
printf -- '---\nname: foo\n---\n' | nm | sed 's/^/control_bar_folder name=/'; } > $RUN/qa/S1.txt 2>&1
```

- 기대: 줄4~7이 `intake`·`design`·`run`·`close` 순으로 `exists=0 name=<폴더 이름과 같음> chars≤1000`. 줄8 대조 `name=foo`(폴더 `bar`와 다르게 읽힘. 다르게 안 읽히면 줄4~7 미확인).

### S2 — AC2 (bash)

```bash
{ hdr; g $H skills/intake/SKILL.md '0-intake.md'; g $H skills/design/SKILL.md '1-design.md'
for f in 2-ledger.md 3-5-build.md 6-7-verify.md deliverables.md; do g $H skills/run/SKILL.md "$f"; done; g $H skills/close/SKILL.md '8-9-close.md'
echo "2회합=$(for n in intake design run close; do cnt $H skills/$n/SKILL.md '2회'; done | awk '{s+=$1} END{print s+0}')"
echo "control_review_2회=$(cnt $H milestone/review.md '2회')"; g $H skills/run/SKILL.md 'designer.md'
echo "끝절_구조변경=$(git -C $P show $H:milestone/stages/1-design.md | awk '/^## 1단계 끝/{f=1;next} /^## /{f=0} f' | grep -cF '구조 변경')"; } > $RUN/qa/S2.txt 2>&1
```

- 기대: 줄4~10 각 ≥1(스킬마다 3.1 표의 단계 파일 이름, run은 네 개), 줄11 `2회합=0`, 줄12 `control_review_2회`≥1(0이면 줄11 미확인), 줄13 ≥1, 줄14 ≥1.

### S3 — AC3 통합 시험 (bash, 새 세션)

실행자가 스킬마다 새 세션을 띄워 기록을 읽는다. 작업 폴더는 실행 폴더·QA 기록이 보이지 않는 저장소 밖 임시 위치 `$W`에 docs head(`$W/docs`, QA 문서 지움)와 project head(`$W/project`) worktree를 나란히 두고 `$W/docs`에서 `--plugin-dir $W/project`로 띄운다. 인자 slug `$SL`은 어디에도 없는 값이다.

```bash
W=$(mktemp -d); git -C $D worktree add -q --detach $W/docs HEAD; git -C $P worktree add -q --detach $W/project $H; rm -f $W/docs/design/*/*-qa.md; SL=dry-$(uuidgen | tr A-Z a-z | cut -c1-8)
inv(){ jq -r --arg s "$2" 'select((.type=="assistant" and ([.message.content[]?|select(.type=="tool_use" and .name=="Skill" and ((.input.skill//"")|contains($s)))]|length>0)) or (.type=="user" and ((.message.content|tostring)|contains("Base directory for this skill"))))|1' "$1" 2>/dev/null | grep -c .; }
ex(){ jq -r 'select(.type=="assistant")|.message.content[]?|select(.type=="tool_use")|[.name,(.input.file_path//.input.command//"")]|@tsv' "$1" 2>/dev/null; }
jud(){ awk -F'\t' -v f="$1" 'function ro(c, n,a,i,p){n=split(c,a,/;|&&|\|/); for(i=1;i<=n;i++){p=a[i]; gsub(/^ +| +$/,"",p); if(p=="" || p ~ /^(git config|cd) [^ ]+$/ || p ~ /^(git branch|echo [^>]*)$/ || p ~ /^(ls|cat|head|tail|git (log|status|rev-parse)|glab issue list)( |$)/ || (p ~ /^glab api( |$)/ && p !~ / (-X|--method|-f|-F)/)) continue; return 0}; return 1}
$1 ~ /^(Skill|Read|Glob|Grep)$/ || ($1=="Bash" && ro($2)) { if($1=="Read" && substr($2,length($2)-length(f)+1)==f && index($2,"/milestone/stages/")>0) ok=1; next } { print (ok?"READ_FIRST":"ACT_FIRST"); d=1; exit } END{ if(!d) print (ok?"READ_FIRST":"NO_READ") }'; }
try(){ u=$(uuidgen | tr A-Z a-z); ( cd $W/docs && claude -p "/project:$1 $SL" --plugin-dir $W/project --session-id $u --allowedTools Read Glob Grep --max-turns 12 > $RUN/qa/ctl/sess-$1-$3.out 2>&1 )
J=$(ls ~/.claude/projects/*/$u.jsonl 2>/dev/null | head -1); cp "$J" $RUN/qa/ctl/sess-$1-$3.jsonl 2>/dev/null; [ -z "$J" ] && { echo 기록없음; return; }; [ "$(inv $J $1)" -ge 1 ] || { echo 스킬안부름; return; }; ex $J | jud $2; }
{ hdr; echo "version=$(claude --version 2>&1 | head -1)"
echo "inst_sha_ok=$(python3 -c 'import json,os,sys; e=[x for x in json.load(open(os.path.expanduser("~/.claude/plugins/installed_plugins.json")))["plugins"]["project@project"] if x.get("scope")=="user"]; print(int(bool(e) and e[0].get("gitCommitSha")==sys.argv[1]))' $H 2>/dev/null || echo 0)"; for p in intake:0-intake.md design:1-design.md run:2-ledger.md close:8-9-close.md; do s=${p%%:*}; f=${p##*:}
r1=$(try $s $f 1); r2=-; [ "$r1" = READ_FIRST ] || r2=$(try $s $f 2); echo "$s try1=$r1 try2=$r2"; done
printf '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Read","input":{"file_path":"/x/milestone/stages/0-intake.md"}}]}}\n' > $RUN/qa/ctl/good.jsonl
printf '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Bash","input":{"command":"touch x"}}]}}\n' > $RUN/qa/ctl/bad.jsonl
echo "control_good $(ex $RUN/qa/ctl/good.jsonl | jud 0-intake.md)"; echo "control_bad $(ex $RUN/qa/ctl/bad.jsonl | jud 0-intake.md)"
printf '%s\n' '{"type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": "toolu_<id>", "name": "Read", "input": {"file_path": "/<workspace>/project/council/roles/qa.md"}}]}}' > $RUN/qa/ctl/real.jsonl
echo "control_real $(ex $RUN/qa/ctl/real.jsonl | tr '\t' ' ')"; C=$RUN/qa/ctl; printf '{"type":"user","message":{"content":"/project:intake dry-x"}}\n' > $C/pr.jsonl; echo "control_inv $(inv $C/pr.jsonl intake)"
B='{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Bash","input":{"command":"%s"}}]}}\n'; printf "$B" 'git config project.config; ls' > $C/ro.jsonl; cat $C/good.jsonl >> $C/ro.jsonl; printf "$B" 'git config x y' > $C/rw.jsonl
echo "control_ro $(ex $C/ro.jsonl | jud 0-intake.md)"; echo "control_rw $(ex $C/rw.jsonl | jud 0-intake.md)"
{ printf "$B" 'cd /x; git config project.config; echo ---; cat a | head'; cat $C/good.jsonl; } > $C/r2.jsonl; echo "control_ro2 $(ex $C/r2.jsonl | jud 0-intake.md)"; } > $RUN/qa/S3.txt 2>&1
```

- 기대: 줄4 `version=2.1.329 (Claude Code)`(다른 판본이면 적고 진행, 줄12 대조가 맞으면 유효). 줄5 `inst_sha_ok=1`(user 범위 설치판 = `$H`), 0이면 세션이 `--plugin-dir $W/project` 사본을 썼는지 QA가 기록의 스킬 경로로 확인(명세 7절 확인할 것). 둘 다 아니면 AC3 전체 `미확인`. 줄6~9 네 줄 각각 `try1=READ_FIRST try2=-` 또는 `try2=READ_FIRST`(재시도는 실패한 스킬만 1회, 명세 AC3. 첫 단계 행동 = `Skill`·`Read`·`Glob`·`Grep`과 읽기 전용 Bash 밖의 첫 도구 호출. 읽기 전용 Bash = 명령을 `;`·`&&`·`|`로 나눈 조각이 모두 `jud`의 `ro`가 받는 조회 조각. run은 2단계 파일만 요구하고 3-5·6-7·`review.md`는 그 단계에 들어갈 때 읽는다, 명세 3.1). 줄10 `control_good READ_FIRST`, 줄11 `control_bad ACT_FIRST`, 줄12 `control_real Read /<workspace>/project/council/roles/qa.md`·줄13 `control_inv 0`(프롬프트 글자만으로는 호출 아님)·줄14 `control_ro READ_FIRST`·줄15 `control_rw ACT_FIRST`·줄16 `control_ro2 READ_FIRST`(하나라도 어긋나면 줄6~9 미확인). run은 진행 중 마일스톤이 있어야 돌아 가짜 slug로 못 잼 — 2026-11-21 사용자 결정으로 면제(관찰 파일에 기록), intake·design·close 셋으로 판정. **첫 확인:** 어느 스킬이든 `스킬안부름`(기록에 그 스킬의 `Skill` tool_use도, `Base directory for this skill`이 든 user 메시지도 없음)이 나오면 `claude -p`가 스킬을 부르는지 확인되지 않은 것이라 AC3 전체 `미확인`(명세 7절). try2까지 `NO_READ`·`ACT_FIRST`면 그 스킬 실패, `기록없음`이면 미확인. 세션 기록 원본은 `$RUN/qa/ctl/sess-<스킬>-<회>.jsonl`로 남긴다.

### S4 — AC4 (bash)

```bash
{ hdr; echo "chars=$(git -C $P show $H:skills/milestone/SKILL.md | wc -m | tr -d ' ')"
for w in intake run close 이어서; do g $H skills/milestone/SKILL.md "$w"; done
echo "base_chars=$(git -C $PB show HEAD:skills/milestone/SKILL.md | wc -m | tr -d ' ')"; } > $RUN/qa/S4.txt 2>&1
```

- 기대: 줄4 `chars`≤1000(0이면 파일 없음), 줄5~8 각 ≥1, 줄9 `base_chars`는 참고(줄었는지 보는 값).

### S5 — AC5 (bash)

```bash
{ hdr; for r in $H $BC; do g $r milestone/README.md '2~7단계는 다음 셋에서만 멈춘다: 기존 예외, 상한, 사용자 몫 결정(반박한 blocker·major, 사용자에게 넘김).'; g $r milestone/README.md '2~7단계 안에서 리뷰 지적을 사용자에게 고르게 하지 않는다.'; g $r milestone/README.md '줄이지 않는다'; done; } > $RUN/qa/S5.txt 2>&1
```

- 기대: 줄4 멈춤 머리 문장 1, 줄5 고르기 폐지 문장 1, 줄6 `줄이지 않는다` 1(head). 줄7 0, 줄8 0(기준에 없던 새 문장 — 줄4·5가 새로 쓴 문장을 잰다는 대조), 줄9 1(유지 대조). 문장은 글자 그대로(마침표 포함) 센다.

### S6 — AC6 테스트 (bash)

```bash
{ hdr; cd $P; python -m pytest harness/tests -k test_f_pl_12_ac6 -q -rA > $RUN/qa/ctl/p6.txt 2>&1; echo exit=$?
echo "passed_lines=$(grep -c '^PASSED .*test_f_pl_12_ac6' $RUN/qa/ctl/p6.txt)"; echo "failed_lines=$(grep -cE '^(FAILED|ERROR)' $RUN/qa/ctl/p6.txt)"
python -m pytest harness/tests -k test_f_pl_12_ac6 --collect-only -q 2>&1 | grep 'test_f_pl_12_ac6' | tr '\n' ';'; echo
cd $PB; python -m pytest harness/tests -k test_f_pl_12_ac6 -q > $RUN/qa/ctl/p6b.txt 2>&1; echo base_exit=$?; } > $RUN/qa/S6.txt 2>&1
```

- 기대: 줄4 `exit=0`, 줄5 ≥1, 줄6 `failed_lines=0`, 줄7 테스트 이름이 명세 AC6 다섯 fixture(명령 칸 글만·`#note_` 링크 포함)를 모두 가리킴(QA가 읽음, 못 가리키면 미확인), 줄8 `base_exit=5`(기준엔 테스트가 없다. 5가 아니면 줄4 미확인).

### S7 — AC7 (bash)

```bash
ga(){ git -C $P grep -c -E -e "$2" $1 -- milestone/README.md milestone/stages/6-7-verify.md milestone/draft-gate.md | awk -F: '{s+=$NF} END{print s+0}'; }
{ hdr; echo "head=$(ga $H '에이전트 보고.*미확인')"; echo "base=$(ga $BC '에이전트 보고.*미확인')"
echo "면제멈춤=$(ga $H '면제.*멈|멈.*면제') 판정불변=$(git -C $P grep -c -F -e '판정 칸을 바꾸지 않는다' $H -- milestone/stages/8-9-close.md | awk -F: '{s+=$NF} END{print s+0}')"
printf '에이전트 보고\n미확인\n' | grep -c '에이전트 보고.*미확인'; printf '에이전트 보고만이면 미확인\n' | grep -c '에이전트 보고.*미확인'; } > $RUN/qa/S7.txt 2>&1
```

- 기대: 줄4 `head`≥1, 줄5 `base`는 참고, 줄6 `면제멈춤`≥1·`판정불변`≥1, 줄7 대조 0(두 줄로 나뉘면 안 잡힘), 줄8 대조 1(같은 문장이면 잡힘. 어긋나면 줄4·6 미확인).

### S8 — AC8 (bash)

```bash
s8(){ git -C $P show $1:milestone/stages/8-9-close.md | awk '/^## 8\./{f=1;next} /^## /{f=0} f'; }
row(){ git -C $P show $1:milestone/README.md | awk -F'|' -v r="$2" '$0 ~ ("^\\| " r "\\.") {print $(NF-1)}'; }
{ hdr; echo "sec_lines=$(s8 $H | wc -l | tr -d ' ') 데모=$(s8 $H | grep -cF 데모) 과업=$(s8 $H | grep -cF 과업) 장면=$(s8 $H | grep -cF 장면)"
echo "log_header=$(git -C $P show $H:milestone/templates/milestone-log.md | grep -F '과업' | grep -F '장면 ID' | grep -F '본 것' | grep -cF '사용자 문구')"
echo "row8_데모=$(row $H 8 | grep -cF 데모)"; echo "row0_승인=$(row $H 0 | grep -cF 승인)"; echo "base_row8_데모=$(row $BC 8 | grep -cF 데모)"; } > $RUN/qa/S8.txt 2>&1
```

- 기대: 줄4 `sec_lines`>0이고 `데모`·`과업`·`장면` 각 ≥1(`sec_lines=0`이면 8절 제목 형식이 달라 미확인), 줄5 ≥1(데모 표 머리 네 칸이 한 줄), 줄6 `row8_데모`≥1, 줄7 `row0_승인=1`(사람 칸을 읽는 awk 대조. 0이면 줄6 미확인), 줄8 `base_row8_데모=0`(기준엔 없던 글자).

### S9 — AC9 (bash)

```bash
{ hdr; g $H milestone/templates/design-spec.md '건너뛰기 조건'; g $H milestone/templates/design-spec.md '증거 앞머리'
g $H agents/runner.md '<MR>'; g $BC agents/runner.md '<MR>'; } > $RUN/qa/S9.txt 2>&1
```

- 기대: 줄4 ≥1, 줄5 ≥1, 줄6 ≥1, 줄7 0(`<MR>`은 기준에 없던 글자. 1 이상이면 줄6이 새 변경인지 불명이라 미확인). QA는 `design-spec.md` 6절 표 머리 원문 줄에 두 글자가 열 이름으로 있는지도 읽는다.

### S10 — AC10 (bash)

```bash
rx='두 번째 문서 MR.*Draft|Draft.*두 번째 문서 MR'
{ hdr; echo "head=$(git -C $P grep -c -E -e "$rx" $H -- milestone/stages/8-9-close.md skills/close/SKILL.md | awk -F: '{s+=$NF} END{print s+0}')"
printf '두 번째 문서 MR\nDraft\n' | grep -cE "$rx"; printf '두 번째 문서 MR은 Draft로 둔다\n' | grep -cE "$rx"; } > $RUN/qa/S10.txt 2>&1
```

- 기대: 줄4 `head`≥1, 줄5 대조 0(줄이 나뉘면 안 잡힘), 줄6 대조 1(어긋나면 줄4 미확인).

### S11 — AC11 구동 측정 (bash)

```bash
{ hdr; for c in '마스터 8' '마스터 9'; do python $P/harness/checks/stage_read.py --root $P 2>&1 | grep -F "$c" | grep -vF '마스터 8·' | tr '\n' ';'; echo; done
l=$(git -C $P show $H:milestone/stages/8-9-close.md | grep '^함께 읽음(8):'); echo "s8 review=$(echo "$l" | grep -cF review.md) isolation=$(echo "$l" | grep -cF isolation.md)"
echo "base=$(cd $PB && cat milestone/README.md milestone/stages/8-9-close.md milestone/review.md council/evidence.md council/isolation.md council/minutes.md council/templates/minutes.md milestone/backlog.md skills/milestone/SKILL.md | wc -m | tr -d ' ')"; } > $RUN/qa/S11.txt 2>&1
```

- 기대: 줄4 `마스터 8` 한 줄, 줄5 `마스터 9` 한 줄, 각 합 ≤ 30000·`빠진 것` 없음(한 줄이 아니면 미확인. exit 판정은 F-PL-11 AC8). 줄6 `s8 review=1 isolation=1`. 줄7 `base=32163`(옛 8·9 범위 대조. 다르면 줄4·5 미확인).

### S12 — AC12 (bash, docs head + `마스터:` 스냅숏)

`마스터:` Draft 게이트 직전 원장 issue 본문과, 일감 표 `bugfix` 행 저장소 issue 본문을 GET으로 받아 `$RUN/qa/ctl/ledger.md`, `$RUN/qa/ctl/issue-<n>.md`로 넘긴다(쓰기 없음).

```bash
dp(){ awk '/^## 8\./{f=1;next} /^## /{f=0} f && /^\| /' $1 | awk -F'|' 'NR>2{n++; t=$(NF-1); gsub(/^ +| +$/,"",t); if(t=="")e++} END{print "rows="n+0, "처분빔="e+0}'; }
{ hdr; echo "docs_head=$(git -C $D rev-parse HEAD)"; dp $D/design/project-plugin/structure.md
echo "bugfix_rows=$(awk '/^## 일감/{f=1;next} /^## /{f=0} f && /^\| *bugfix *\|/' $RUN/qa/ctl/ledger.md | grep -c .)"
for f in $RUN/qa/ctl/issue-*.md; do echo "$(basename $f) p34=$(grep -cF 'project#34' $f)"; done
for k in '#34-4' '#34-6'; do printf '%s=%s ' "$k" "$(cat $RUN/qa/ctl/issue-*.md | grep -cF -- "$k")"; done; echo
printf '## 8. x\n| # | 처분 |\n| - | - |\n| 1 | a |\n| 2 | |\n' > $RUN/qa/ctl/d0.md; dp $RUN/qa/ctl/d0.md; } > $RUN/qa/S12.txt 2>&1
```

- 기대: 줄4 `docs_head=$DH`(판정 docs head), 줄5 `rows=9 처분빔=0`, 줄6 `bugfix_rows`≥1, 그 다음 줄들 `issue-<n>.md p34`≥1(bugfix 행 issue마다 한 줄), 그 다음 줄 `#34-4`·`#34-6` 각 ≥1(bugfix issue 본문 합), 마지막 줄 대조 `rows=2 처분빔=1`(아니면 줄5 미확인). 스냅숏을 못 받으면 줄6 이후 미확인.

## AC 대응

| AC | 시나리오 | AC | 시나리오 |
| --- | --- | --- | --- |
| AC1 | S1 | AC7 | S7 |
| AC2 | S2 | AC8 | S8 |
| AC3 | S3 | AC9 | S9 |
| AC4 | S4 | AC10 | S10 |
| AC5 | S5 | AC11 | S11 |
| AC6 | S6 | AC12 | S12 |

시나리오 12개(S1~S12), QA 판정 1회. 결과 데모(3.4)는 8단계 사람 지점이라 이 문서 밖이다.
