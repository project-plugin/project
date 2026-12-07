# F-PL-13 QA 시나리오

- 상태: `draft` (r5, 7단계 시나리오 고침)
- 작성: 2026-11-21, QA 역할(직접 읽기). 입력: [F-PL-13.md](F-PL-13.md) 3·5절, 기준 `7bdbf03`. AC 문장 원본은 명세 5절, 여기는 ID와 절차만. 상한 15,000자.
- 다루는 AC: AC<n> → S<n>(1~12), 모두 QA 시나리오.
- 외부 도구 출력 줄: S12는 하위 에이전트 기록 JSONL `tool_use` 줄을 읽는다. 실제 줄·출처·판본·jq 필터는 [F-PL-12](F-PL-12.md) 5절. `shoot.py`는 종료 코드만 본다.
- 고객 원본 데이터는 열지 않는다. 시안 값은 합성 값이다(S12가 `값 출처: 합성`을 잰다).

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정 project head worktree, `$H` 그 head 40자, `$D` 판정 docs branch head worktree(두 번째 문서 branch), `$DH` 그 head, `$DB` = 명세 3.7 `<docs base>`(마스터가 넘김), `$RUN` 실행 폴더(`$P`·`$D` 밖, `pwd -P`), `$RAW` = `.runs/<slug>/raw`(명세 3.7). `BC=7bdbf03`은 project 기준(`$PB` = 실행자가 만드는 base worktree).
- 준비 단계도 실행자가 돌린다. GitLab 쓰기는 없다. 원격 읽기는 S11 앞 `마스터:` 단계의 GET 하나이고 실행자는 그 결과 파일만 읽는다.
- **셸:** 명령 칸은 모두 `bash`(`LC_ALL=en_US.UTF-8`). 각 시나리오는 `{ hdr <dir>; …; } > $RUN/qa/S<n>.txt 2>&1`로 감싼다. 실패한 시도는 `S<n>.txt.try<k>`로 남긴다.
- **증거 앞머리와 건너뛰기(줄 위치로 잰다):** `S<n>.txt` 줄1이 `HEAD=<기준 head>`가 아니거나(project 시나리오 `$H`, S12 `$DH`), 줄2가 `STATUS_LINES=0`이 아니거나, 줄3 앞 7자가 `BASE=7bdbf03`이 아니면 그 시나리오 전체가 `미확인`이다. 결과는 줄4부터 명령 순서대로 한 줄씩이고 모자라는 줄은 미확인이다.
- **grep 세는 법:** `g`가 첫 칸에 찍는 일치 줄 수(파일 합). "1"은 1 이상, "0"은 0. "0" 기대 행은 `$BC`나 합성 입력에서 같은 명령이 1 이상이어야 잰 것이다(양성 대조, 아니면 미확인).
- **diff 세는 법:** `--name-only --no-renames`는 새 파일·지운 파일을 경로 한 줄로, `--diff-filter=A`는 새 파일만 센다.
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따른다. 판정은 QA 1회.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; BC=7bdbf03; mkdir -p $RUN/qa/ctl; PB=$RUN/qa/base; E=rules/quality-axes.md; EP=rules/engineering-principles.md
git -C $P rev-parse HEAD; git -C $P cat-file -t $BC; git -C $P worktree add --detach $PB $BC
hdr(){ echo "HEAD=$(git -C $1 rev-parse HEAD)"; echo "STATUS_LINES=$(git -C $1 status --porcelain --ignored | wc -l | tr -d ' ')"; echo "BASE=$(git -C $PB rev-parse HEAD | cut -c1-7)"; }
g(){ printf '%s\t%s\t%s\t%s\n' "$(git -C $P grep -c -F -e "$3" $1 -- "$2" | awk -F: '{s+=$NF} END{print s+0}')" "$1" "$2" "$3"; }
sx(){ git -C $P show $1:$2 2>/dev/null; }
sec(){ awk -v h="$1" '$0 ~ h {f=1; print; next} /^## /{f=0} f'; }
```

## 실행자 절차

### S1 — AC1 (bash)

```bash
ax(){ for a in '기능 적합성' 사용성 유지보수성 신뢰성 성능 보안; do printf '%s=%s;' "$a" "$(sx $1 $E | grep -cE "^\| $a \|")"; done; echo; }
{ hdr $P; ax $H; ax $BC; g $H $E '미측정'; g $H $E '해당 없음'; g $H $E '통과로 세지 않'
echo "chars=$(sx $H $E | wc -m | tr -d ' ')"; g $H $EP 'quality-axes.md'; } > $RUN/qa/S1.txt 2>&1
```

- 기대: 줄4 여섯 축 모두 `=1`(표 행 첫 칸으로 셈), 줄5 대조 모두 0(기준엔 파일 없음), 줄6 ≥3, 줄7 ≥1, 줄8 ≥1, 줄9 `chars` 1~2000, 줄10 ≥1.

### S2 — AC2 (bash)

```bash
{ hdr $P; r=$(sx $H $E | grep '^| 보안'); echo "rows=$(echo "$r" | grep -c .)"; echo "인프라=$(echo "$r" | grep -cF 인프라) 실패경로=$(echo "$r" | grep -cF '실패 경로') 링크=$(echo "$r" | grep -cF 1-design.md)$(echo "$r" | grep -cF 3-5-build.md)"
for f in 1-design 3-5-build; do echo "$f $(sx $H milestone/stages/$f.md | grep -F 인프라 | grep -cF '실패 경로') base=$(sx $BC milestone/stages/$f.md | grep -F 인프라 | grep -cF '실패 경로')"; done
printf '| 보안 | 인프라 |\n' | grep '^| 보안' | grep -cF '실패 경로'; } > $RUN/qa/S2.txt 2>&1
```

- 기대: 줄4 `rows=1`, 줄5 `인프라=1 실패경로=1 링크=11`, 줄6·7 앞 값 ≥1·`base=0`(새 줄), 줄8 대조 0(`실패 경로` 없는 행. 1이면 줄5 미확인).

### S3 — AC3 (bash)

```bash
V=milestone/templates/design-v0.md
{ hdr $P; echo "heads=$(sx $H $V | grep -c '^## .*구조')"; s=$(sx $H $V | sec '^## .*구조'); echo "계층=$(echo "$s" | grep -cF 계층) 경계=$(echo "$s" | grep -cF 경계) 의존방향=$(echo "$s" | grep -cF '의존 방향') ADR=$(echo "$s" | grep -cF ADR)"
echo "base_heads=$(sx $BC $V | grep -c '^## .*구조')"; c=$(printf '## 구조\n계층\n## 다음\n경계\n' | sec '^## .*구조'); echo "control 계층=$(echo "$c" | grep -cF 계층) 경계=$(echo "$c" | grep -cF 경계)"; } > $RUN/qa/S3.txt 2>&1
```

- 기대: 줄4 `heads=1`, 줄5 네 낱말 각 ≥1, 줄6 `base_heads=0`, 줄7 `control 계층=1 경계=0`(절 끝에서 자름. 다르면 줄5 미확인).

### S4 — AC4 (bash)

```bash
s6(){ sx $1 $EP | awk '/^## 6[.]/{f=1;next} /^## /{f=0} f&&/^### /{c=($0 ~ /^### 코드 리뷰/)} f&&c'; }
{ hdr $P; echo "sec_lines=$(s6 $H | wc -l | tr -d ' ') 경계넘는의존=$(s6 $H | grep -cF '경계 넘는 의존') 구조절이탈=$(s6 $H | grep -cF '구조 절 이탈')"
echo "base sec_lines=$(s6 $BC | wc -l | tr -d ' ') 경계넘는의존=$(s6 $BC | grep -cF '경계 넘는 의존') 구조절이탈=$(s6 $BC | grep -cF '구조 절 이탈')"
d(){ sx $1 milestone/stages/1-design.md | sec '^## 작성자와 리뷰어' | grep -F '구조 절 이탈' | grep -cF ADR; }; echo "design=$(d $H) base=$(d $BC)"; } > $RUN/qa/S4.txt 2>&1
```

- 기대: 줄4 `sec_lines`>0(6절 코드 리뷰 소절, 0이면 미확인)·두 낱말 각 ≥1, 줄5 `sec_lines`>0·두 낱말 0(대조), 줄6 `design`≥1·`base=0`.

### S5 — AC5 (bash)

```bash
{ hdr $P; echo "added=$(git -C $P diff --name-only --diff-filter=A --no-renames $BC..$H -- harness/checks/ | grep -vxE 'harness/checks/(stage_read[.]py|fixed_tag[.]sh)' | wc -l | tr -d ' ')"
T=$(mktemp -d $RUN/qa/ctl/ck.XXXX); git init -q $T; mkdir -p $T/harness/checks; : > $T/harness/checks/.keep; git -C $T add -A; git -C $T -c user.name=qa -c user.email=qa@example.invalid -c commit.gpgsign=false commit -qm a
: > $T/harness/checks/x.py; git -C $T add -A; git -C $T -c user.name=qa -c user.email=qa@example.invalid -c commit.gpgsign=false commit -qm b
echo "control_added=$(git -C $T diff --name-only --diff-filter=A --no-renames HEAD~1..HEAD -- harness/checks/ | wc -l | tr -d ' ')"
echo "toml_comment=$(sx $H templates/project.toml | grep -c '^ *#.*구조 검사')"; } > $RUN/qa/S5.txt 2>&1
```

- 기대: 줄4 `added=0`(F-PL-11의 두 파일은 뺌), 줄5 `control_added=1`(같은 명령이 새 파일을 잡음. 0이면 줄4 미확인), 줄6 `toml_comment`≥1.

### S6 — AC6 (bash)

```bash
R=council/roles/designer.md
{ hdr $P; git -C $P cat-file -e $H:$R 2>/dev/null; echo exists=$?; g $H $R '호출 조건'; g $H $R '시안을 만들거나 고칠 때'
l=$(sx $H $R | head -1); echo "line1 함께=$(echo "$l" | grep -c '^함께 읽음:') ux=$(echo "$l" | grep -cF ux-principles.md) qa=$(echo "$l" | grep -cF quality-axes.md) mock=$(echo "$l" | grep -cF ui-mockup)"; g $H milestone/stages/1-design.md 'designer.md'
g $H council/roles/frontend.md '별도 디자이너 역할이 생기기 전까지'; g $BC council/roles/frontend.md '별도 디자이너 역할이 생기기 전까지'; g $H council/README.md 'designer'; } > $RUN/qa/S6.txt 2>&1
```

- 기대: 줄4 `exists=0`, 줄5·6 ≥1, 줄7 넷 모두 1, 줄8 ≥1, 줄9 0, 줄10 ≥1(대조. 0이면 줄9 미확인), 줄11 ≥1.

### S7 — AC7 (bash)

```bash
A='사용자·과업 → 흐름 → 화면 정의 → 시안 → 과업 워크스루 → 사람 확인'; O='톤앤매너 → 화면 흐름 → 화면 정의 → 시안'
{ hdr $P; g $H skills/ui-mockup/SKILL.md "$A"; g $H skills/ui-mockup/SKILL.md "$O"; g $H milestone/stages/1-design.md "$O"
g $BC skills/ui-mockup/SKILL.md "$O"; g $BC milestone/stages/1-design.md "$O"; } > $RUN/qa/S7.txt 2>&1
```

- 기대: 줄4 ≥1, 줄5·6 0, 줄7·8 합 ≥1(대조. 0이면 줄5·6 미확인).

### S8 — AC8 (bash)

```bash
U=rules/ux-principles.md; PAIRS='1:색만 2:0이나 정상 3:기준 시각 4:상태 색 5:단위 6:넘치거나 7:설계에 없는 동작'
ck(){ awk '/^## 점검/{f=1;next} /^## /{f=0} f&&/^- /{n++; if($0 !~ /UX-[1-7]/)b++} f&&/ux-principles[.]md/{l++} END{print "items="n+0, "noID="b+0, "link="l+0}'; }
row(){ f=$1; echo "$PAIRS" | sed 's/ \([0-9]\):/\n\1:/g' | while IFS=: read n w; do printf 'UX-%s=%s;' $n "$(grep -E "^\| *UX-$n *\|" $f | grep -cF -- "$w")"; done; echo; }
{ hdr $P; sx $H $U > $RUN/qa/ctl/ux.md; echo "chars=$(wc -m < $RUN/qa/ctl/ux.md | tr -d ' ')"; echo "header=$(grep '^|' $RUN/qa/ctl/ux.md | grep -F '대응 장면' | grep -cF '점검')"
echo "rows $(row $RUN/qa/ctl/ux.md)"; echo "skill $(sx $H skills/ui-mockup/SKILL.md | ck)"; echo "base $(sx $BC skills/ui-mockup/SKILL.md | ck)"
m(){ r=$(grep '^|.*사내' $1); echo "사내행=$(echo "$r" | grep -c .) 후보없음=$(echo "$r" | grep . | grep -vcF 후보)"; }; m $RUN/qa/ctl/ux.md
printf '| UX-1 | 색만으로 |\n| UX-2 | 빈 값 |\n' > $RUN/qa/ctl/ux0.md; echo "control $(row $RUN/qa/ctl/ux0.md)"
m <(printf '| 사내 |\n'); m <(printf '| 사내 후보 |\n'); } > $RUN/qa/S8.txt 2>&1
```

- 기대: 줄4 `chars`≤3000(0이면 파일 없음), 줄5 `header`≥1, 줄6 `UX-1`~`UX-7` 각 1(그 ID 행에 짝 글자, 명세 3.5), 줄7 `noID=0`·`link`≥1(점검 절 목록 줄이 모두 `UX-<n>`, 흔한 낱말로 재지 않음), 줄8 대조 `items=7 noID=7`(아니면 줄7 미확인), 줄9 `후보없음=0`(`사내행=0`이면 해당 없음), 줄10 대조 `UX-1=1;UX-2=0;`·나머지 0(아니면 줄6 미확인), 줄11 `사내행=1 후보없음=1`·줄12 `사내행=1 후보없음=0`(아니면 줄9 미확인).

### S9 — AC9 (bash)

```bash
T1=templates/mockup/README.md; T2=templates/design-systems/moduops/mockup/README.md
{ hdr $P; echo "T1 장면ID머리=$(sx $H $T1 | grep '^|' | grep -cF '장면 ID')"
echo "T2 exists=$(git -C $P cat-file -e $H:$T2 2>/dev/null && echo 1 || echo 0) link=$(sx $H $T2 | grep -cF 'templates/mockup/README.md') 장면ID=$(sx $H $T2 | grep -cF '장면 ID')"
g $H milestone/templates/design-spec.md '장면 ID'
echo "verify=$(git -C $P grep -c -E -e '장면.*대조|대조.*장면' $H -- milestone/stages/6-7-verify.md | awk -F: '{s+=$NF} END{print s+0}')"
printf '장면\n대조\n' | grep -cE '장면.*대조|대조.*장면'; sx $H $T1 | grep -cF '장면 ID'; } > $RUN/qa/S9.txt 2>&1
```

- 기대: 줄4 ≥1, 줄5 `exists=1 link`≥1 `장면ID=0`(원본은 T1 하나. 상대 경로 링크면 QA가 T1을 가리키는지 적음), 줄6 ≥1, 줄7 `verify`≥1, 줄8 대조 0, 줄9 ≥1(줄5 `장면ID=0` 대조).

### S10 — AC10 (bash)

```bash
{ hdr $P; echo "T1 값출처=$(sx $H $T1 | grep -cF '값 출처: 합성')"; g $H skills/ui-mockup/SKILL.md '분포'; g $H skills/ui-mockup/SKILL.md '길이'
g $BC skills/ui-mockup/SKILL.md '분포'; g $BC skills/ui-mockup/SKILL.md '길이'; } > $RUN/qa/S10.txt 2>&1
```

- 기대(`T1`은 S9): 줄4 ≥1, 줄5·6 ≥1, 줄7·8 0(1 이상이면 줄5·6 미확인).

### S11 — AC11 (bash)

```bash
M=templates/design-systems/moduops/README.md
# 마스터: 실행자 블록 전에 아래를 돌려 결과 세 파일을 실행자에게 넘긴다(GET, 쓰기 없음).
# S=$(git -C $P show $H:$M | grep -oE '[0-9a-f]{40}' | head -1); O=$(git -C $P show $H:$M | grep -oE '`[a-z0-9._-]+(/[a-z0-9._-]+)+`' | head -1 | tr -d '`' | sed 's#/#%2F#g')
# glab api --hostname <[git] host> "projects/$O/repository/commits/$S" > $RUN/qa/ctl/orig.json 2> $RUN/qa/ctl/orig.err; echo $? > $RUN/qa/ctl/orig.exit
t2(){ awk '/^## 부품 이름/{s=1;next} s&&!h&&/^#/{exit} s&&!h&&/^\|/{h=NR;hl=$0;next} h&&NR==h+1{sep=($0 ~ /^\| *-+/)?1:0;next} h&&sep&&/^\|/{n++;next} h&&sep{exit} END{print "구분선=" sep+0, "데이터행=" n+0, "머리=" hl}'; }
{ hdr $P; echo "sha40=$(sx $H $M | grep -cE '[0-9a-f]{40}')"; sx $H $M | t2; echo "base_sha40=$(sx $BC $M | grep -cE '[0-9a-f]{40}')"
printf 'a %s\n' 0123456789012345678901234567890123456789 | grep -cE '[0-9a-f]{40}'; printf 'a %s\n' 012345678901234567890123456789012345678 | grep -cE '[0-9a-f]{40}'
S=$(sx $H $M | grep -oE '[0-9a-f]{40}' | head -1); echo "orig_exit=$(cat $RUN/qa/ctl/orig.exit 2>/dev/null || echo 없음) id_match=$(grep -cF "\"id\":\"$S\"" $RUN/qa/ctl/orig.json 2>/dev/null) err404=$(grep -c '404' $RUN/qa/ctl/orig.err 2>/dev/null)"
printf '## 부품 이름\n## 딴\n| a |\n| - |\n| c |\n' | t2; } > $RUN/qa/S11.txt 2>&1
```

- 기대: 줄4 `sha40`≥1, 줄5 `구분선=1`·`데이터행`≥1(제목 아래 첫 표), 줄6 참고, 줄7 대조 1, 줄8 대조 0(39자. 어긋나면 줄4 미확인). 줄9: `orig_exit=0`·`id_match=1`이면 원본 일치 통과, `err404=1`이면 실패(원본에 없는 SHA), 그 밖(`없음`·권한·네트워크·경로 못 뽑음)은 원본 일치 부분 `미확인`, 판정서에 "형식만 확인"(통과로 적지 않음, 명세 AC11). 원본 경로는 README의 첫 `` `그룹/…/저장소` `` 글자. 줄10 대조 `구분선=0 데이터행=0`(아니면 줄5 미확인).

### S12 — AC12 (bash, docs 두 번째 문서 branch head)

```bash
V=$D/design/project-flow/mockups/v5; W=$V/README.md
ex(){ jq -r 'select(.type=="assistant")|.message.content[]?|select(.type=="tool_use" and .name=="Read")|.input.file_path//""' "$1" 2>/dev/null; }
wr(){ jq -r 'select(.type=="assistant")|.message.content[]?|select(.type=="tool_use" and .name=="Write")|.input.file_path//""' "$1" 2>/dev/null; }
wk(){ n=0; for f in "$@"; do m=$(grep '^시안 기록:' "$f" | grep -oE '/[^ `]*[.]jsonl' | head -1); j=$(grep '^워크스루 기록:' "$f" | grep -oE '/[^ `]*[.]jsonl' | head -1); [ -f "$m" ] && [ "$(wr "$m" | grep -c '/mockups/v5/')" -ge 1 ] || continue; case "$j" in */subagents/agent-*) [ -f "$j" ] && [ "$j" != "$m" ] && n=$((n+$(ex "$j" | grep -c '/mockups/v5/')));; esac; done; echo $n; }
wt(){ awk -F'|' '/^\|/ && /막힌 곳/ && !h {h=1; for(i=1;i<=NF;i++){t=$i;gsub(/^ +| +$/,"",t); if(t=="과업")k=i; if(t=="장면 ID")c=i; if(t=="막힌 곳")b=i; if(t=="결과")r=i}; next} h==1 && /^\| *-/ {h=2; next} h==2 && !/^\|/ {h=3} h==2 && /^\|/ {n++; if($c !~ /S-[0-9][0-9][0-9]/)e++; split(k" "c" "b" "r,q," "); for(j=1;j<=4;j++){y=$(q[j]);gsub(/^ +| +$/,"",y); if(y=="")v++}; x=$k;gsub(/^ +| +$/,"",x); if(x!="")s[x]=1; next} h==2 {exit} END{for(i in s)m++; print "rows="n+0, "과업="m+0, "장면없음="e+0, "빈칸="v+0, "cols="k+0","c+0","b+0","r+0}'; }
{ hdr $D; [ -f $W ] && echo readme=1 || echo readme=0
for w in 사용자 흐름 '화면 정의' 장면 워크스루 '설계 미정'; do printf '%s=%s;' "$w" "$(grep '^#' $W | grep -cF -- "$w")"; done; echo
echo "heads=$(grep '^#' $W | grep -cE '사용자|흐름|화면 정의|장면|워크스루|설계 미정')"
sc=$(grep -oE '^\| *S-[0-9]{3} *\|' $W | tr -d '| ' | sort -u | wc -l | tr -d ' '); echo "scenes=$sc"; echo "png=$(find $V -name '*.png' | wc -l | tr -d ' ')"; echo "pptx=$(find $V -name '*.pptx' | wc -l | tr -d ' ')"
wt < $W; echo "synthetic=$(grep -cF '값 출처: 합성' $W)"
T='| 과업 | 장면 ID | 막힌 곳 | 결과 |\n| - | - | - | - |\n| a | S-001→S-002 | 없음 | ok |\n| b | | 없음 | |\n'; printf "$T" | wt
mkdir -p $RUN/qa/shoot; rm -rf $RUN/qa/shoot/v5; cp -R $V $RUN/qa/shoot/v5; (cd $P && python tools/mockup/shoot.py $RUN/qa/shoot/v5 > $RUN/qa/ctl/shoot.txt 2>&1; echo shoot_exit=$?)
(cd $P && python tools/mockup/shoot.py $RUN/qa/shoot/none > /dev/null 2>&1; echo control_shoot_exit=$?)
OLD="design/project-flow/mockups/v0 design/project-flow/mockups/v1 design/project-flow/mockups/v2 design/project-flow/mockups/v3 design/project-flow/mockups/v4"
: > $RUN/qa/ctl/walk0.md; M=$(grep -h '^시안 기록:' $RAW/walkthrough-*.md 2>/dev/null | grep -oE '/[^ `]*[.]jsonl' | head -1)
C=$RUN/qa/ctl; printf '시안 기록: %s\n워크스루 기록: %s\n' "$M" "$M" > $C/walk1.md; printf '워크스루 기록: %s\n' "$M" > $C/walk2.md;
D2=$(mktemp -d $C/sub.XXXX)/subagents; mkdir -p $D2; printf '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Read","input":{"file_path":"/x/mockups/v5/a.html"}}]}}\n' > $D2/agent-nw.jsonl; printf '시안 기록: %s\n워크스루 기록: %s\n' $D2/agent-nw.jsonl "$M" > $C/walk3.md
echo "walk=$(ls $RAW/walkthrough-*.md 2>/dev/null | wc -l | tr -d ' ') v5_reads=$(wk $RAW/walkthrough-*.md) control_empty=$(wk $C/walk0.md) control_same=$(wk $C/walk1.md) control_no_m=$(wk $C/walk2.md) control_no_write=$(wk $C/walk3.md)"
echo "old_diff=$(git -C $D diff --name-only --no-renames $DB..$DH -- $OLD | wc -l | tr -d ' ')"; echo "control_v5_diff=$(git -C $D diff --name-only --no-renames $DB..$DH -- design/project-flow/mockups/v5 | wc -l | tr -d ' ')"; printf "$T\n| x |\n| y |\n" | wt; } > $RUN/qa/S12.txt 2>&1
```

- 기대: 줄1이 `HEAD=$DH`. 줄4 `readme=1`. 줄5 여섯 낱말 각 ≥1. 줄6 `heads`≥6(제목 한 줄이 두 낱말을 겸하면 QA가 원문으로 판정). 줄7 `scenes`≥5. 줄8 `png`가 `scenes`와 같음. 줄9 `pptx=1`. 줄10 `rows`≥2·`과업`≥2·`장면없음=0`·`빈칸=0`(필수 칸 넷)·`cols` 넷 모두 ≠0. 줄11 `synthetic`≥1. 줄12 대조 `rows=2 과업=2 장면없음=1 빈칸=2`(아니면 줄10 미확인). 줄13 `shoot_exit=0`(줄14 `control_shoot_exit`≠0이어야 믿음, 준비물 누락 오류면 미확인). 줄15 `walk`≥1·`v5_reads`≥1(워크스루 기록이 `/subagents/agent-` 경로이고 시안 기록과 다르며 `/mockups/v5/` Read가 있음, 명세 3.7)·음성 대조 `control_empty`·`control_same`(같은 시안 기록 경로)·`control_no_m`(시안 기록 없음)·`control_no_write`(시안 기록에 Read만) 모두 0(아니면 `v5_reads` 미확인). 경로·파일이 없으면 `v5_reads=0`이라 실패. 줄16 `old_diff=0`, 줄17 `control_v5_diff`≥1(0이면 줄16 미확인). 줄18 대조(표 둘) 줄12와 같음(아니면 줄10 미확인).

## AC 대응

| AC | 시나리오 | AC | 시나리오 |
| --- | --- | --- | --- |
| AC1 | S1 | AC7 | S7 |
| AC2 | S2 | AC8 | S8 |
| AC3 | S3 | AC9 | S9 |
| AC4 | S4 | AC10 | S10 |
| AC5 | S5 | AC11 | S11 |
| AC6 | S6 | AC12 | S12 |

시나리오 12개(S1~S12), QA 판정 1회.
