# F-PL-11 QA 시나리오

- 상태: `draft` (r6, 2026-11-21 7단계 시나리오 결함 고침)
- 작성: 2026-11-21, QA 역할(직접 읽기). 입력: [F-PL-11.md](F-PL-11.md) 5절 AC 표·3절, 변경 전 기준 project `7bdbf03`. 형식 참고 [F-PL-10-qa.md](F-PL-10-qa.md).
- AC 문장 원본은 명세 5절. 여기에는 AC ID와 절차만 적는다. 상한 15,000자(`wc -m`).
- 다루는 AC는 끝의 AC 대응 표. 외부 프로그램 출력 형식은 읽지 않는다(pytest 출력은 사람이 읽음).
- 고객 원본 데이터는 열지 않는다. 합성 파일은 `$RUN/qa/ctl/`에만 둔다.

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정 project head worktree, `$H` 그 head 40자, `$D` 판정 docs branch head worktree, `$DH` 그 head, `$RUN` 실행 폴더(`$P`·`$D` 밖, `pwd -P`). `BC=7bdbf03`은 변경 전 기준(`$PB` = 실행자가 만드는 base worktree).
- 준비 단계도 실행자가 돌린다. 이 기능에는 GitLab 쓰기·원격 받기가 없어 `마스터:` 단계가 없다.
- **셸:** 명령 칸은 모두 `bash`(`LC_ALL=en_US.UTF-8`). 각 시나리오는 `{ hdr <dir>; …; } > $RUN/qa/S<n>.txt 2>&1`로 감싼다. 실패한 시도는 `S<n>.txt.try<k>`로 남긴다.
- **증거 앞머리와 건너뛰기(줄 위치로 잰다):** `S<n>.txt`의 줄1이 `HEAD=<기준 head>`가 아니거나(project 시나리오 `$H`, docs 시나리오 `$DH`), 줄2가 `STATUS_LINES=0`이 아니거나, 줄3 앞 7자가 `BASE=7bdbf03`이 아니면 그 시나리오 전체가 `미확인`이다. 명령 결과는 줄4부터 명령 순서대로 한 줄씩이며, 아래 "줄 N" 기대는 이 줄 번호다. 줄 수가 모자라면 그 줄은 `미확인`이다.
- **grep 세는 법:** `g`가 첫 칸에 찍는 일치 줄 수(파일 합). "1"은 1 이상, "0"은 0. "0" 기대 행은 `$BC`나 합성 파일에서 같은 명령이 1 이상이어야 잰 것이고, 아니면 그 행은 미확인이다(양성 대조).
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따른다. 판정은 QA 1회.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; BC=7bdbf03; mkdir -p $RUN/qa/ctl; PB=$RUN/qa/base
git -C $P rev-parse HEAD; git -C $P cat-file -t $BC; git -C $P worktree add --detach $PB $BC
hdr(){ echo "HEAD=$(git -C $1 rev-parse HEAD)"; echo "STATUS_LINES=$(git -C $1 status --porcelain --ignored | wc -l | tr -d ' ')"; echo "BASE=$(git -C $PB rev-parse HEAD | cut -c1-7)"; }
g(){ printf '%s\t%s\t%s\t%s\n' "$(git -C $P grep -c -F -e "$3" $1 -- "$2" | awk -F: '{s+=$NF} END{print s+0}')" "$1" "$2" "$3"; }
cat > $RUN/qa/ctl/k.awk <<'EOF'
BEGIN{FS="|"}
/원본/ && !c {for(i=1;i<=NF;i++){x=$i;gsub(/^ +| +$/,"",x); if(x ~ /^원본/)c=i}}
{x=$2;gsub(/^ +| +$/,"",x)}
x ~ /^K[1-7]$/ {n++; if($0 !~ /I[1-8]/)a++; if($c !~ /[a-z]+\/|\.md/)b++}
END{print "krows="n+0, "noI="a+0, "noPath="b+0, "col="c+0}
EOF
```

## 실행자 절차

### S1 — AC1 (bash)

```bash
{ hdr $P; S=$RUN/qa/ctl/ST.md; git -C $P show $H:STRUCTURE.md > $S 2>/dev/null
echo "chars=$(wc -m < $S | tr -d ' ')"
echo "missing=$(for i in 1 2 3 4 5 6 7 8; do grep -q "I$i" $S || printf 'I%s ' $i; done; for k in 1 2 3 4 5 6 7; do grep -q "K$k" $S || printf 'K%s ' $k; done)"
awk -f $RUN/qa/ctl/k.awk $S; printf '| 개념 | 불변 | 원본 |\n| K1 | I1 | 없음 |\n| K2 | 없음 | a/b.md |\n' | awk -f $RUN/qa/ctl/k.awk
git -C $P cat-file -e $BC:STRUCTURE.md 2>/dev/null && echo base_has=1 || echo base_has=0
echo "ext 템플릿=$(grep '^|' $S | grep -cF '| 템플릿') rules기준서=$(grep '^|' $S | grep -cF 'rules 기준서')"
git -C $P show $H:harness/stage_read.toml | python3 -c 'import sys,tomllib; c=tomllib.loads(sys.stdin.read()).get("contexts",{}); print("contexts=%d designer=%d" % (len(c), "designer" in c))'; } > $RUN/qa/S1.txt 2>&1
```

- 기대: 줄4 `chars` ≤ 2500(0이면 파일 없음), 줄5 `missing=`(빈 값), 줄6 `krows=7 noI=0 noPath=0`·`col`≠0, 줄7 대조 `krows=2 noI=1 noPath=1`(아니면 줄6 미확인), 줄8 `base_has=0`, 줄9 둘 다 ≥1, 줄10 `contexts=12 designer=1`(오류 줄이면 미확인).

### S2 — AC2 (bash)

```bash
{ hdr $P; for w in '붙는 불변 조건' '있는 것으로 되나' '지우거나 합칠'; do g $H AGENTS.md "$w"; done
g $H AGENTS.md '위반 기록이 두 개가 되면'; g $BC AGENTS.md '위반 기록이 두 개가 되면'; g $H AGENTS.md '행을 두고 위반 기록'; g $BC AGENTS.md '행을 두고 위반 기록'
g $H milestone/stages/8-9-close.md '3문'; g $BC milestone/stages/8-9-close.md '3문'; } > $RUN/qa/S2.txt 2>&1
```

- 기대: 줄4~6 각 ≥1, 줄7 0·줄8 ≥1(대조), 줄9 0·줄10 ≥1(대조), 줄11 ≥1, 줄12 0(새 글자 대조). 대조가 어긋나면 짝 줄 미확인. `위반 기록에 옮기고` 0은 S3.

### S3 — AC3 (bash)

```bash
cat > $RUN/qa/ctl/t.awk <<'EOF'
BEGIN{FS="|"}
NR==1{for(i=1;i<=NF;i++){t=$i;gsub(/^ +| +$/,"",t); if(t=="강제 장치")c=i; if(t ~ /위반 기록/)v++}}
NR>2{n++; t=$c; gsub(/^ +| +$/,"",t); if(t=="없음")no++; if($0 !~ /K[1-7]/)nk++}
END{print "rows="n+0, "없음="no+0, "K없는행="nk+0, "위반기록머리="v+0, "col="c+0}
EOF
sec(){ git -C $P show $1:README.md | awk '/^## 강제 장치/{f=1;next} /^## /{f=0} f&&/^\| /'; }
{ hdr $P; sec $H | awk -f $RUN/qa/ctl/t.awk; sec $BC | awk -f $RUN/qa/ctl/t.awk
g $H README.md '위반 기록에 옮기고'; g $H milestone/stages/8-9-close.md '위반 기록에 옮기고'
g $BC README.md '위반 기록에 옮기고'; g $BC milestone/stages/8-9-close.md '위반 기록에 옮기고'
g $H milestone/templates/milestone-log.md '위반 기록으로 옮긴다'; g $BC milestone/templates/milestone-log.md '위반 기록으로 옮긴다'; g $H milestone/templates/milestone-log.md '관찰 파일'
g $H README.md '한 번 이상 어겨진 지시문'; g $BC README.md '한 번 이상 어겨진 지시문'; } > $RUN/qa/S3.txt 2>&1
```

- 기대: 줄4 `rows=13 없음=0 K없는행=0 위반기록머리=0`·`col`≠0. 줄5 대조 `rows=20 없음=8`(아니면 줄4 미확인). 줄6·7 0, 줄8·9 합 ≥1(대조). 줄10 0, 줄11 ≥1(대조), 줄12 ≥1. 줄13 0, 줄14 ≥1(대조).

### S4 — AC4 관찰 양식 (bash)

```bash
chk(){ for w in 마일스톤 단계 분류 '증거 위치' '인용한 설계 위치' '분류 근거' 날짜 판 '설계대로 안 됨' '설계 빈칸' '설계가 틀림' '한 번 실수'; do grep -qF -- "$w" "$1" || printf '%s;' "$w"; done; echo; }
{ hdr $P; git -C $P show $H:milestone/templates/observation.md > $RUN/qa/ctl/obs.md 2>/dev/null
echo "missing=$(chk $RUN/qa/ctl/obs.md)"; printf '마일스톤 단계 날짜\n' > $RUN/qa/ctl/obs0.md; echo "control=$(chk $RUN/qa/ctl/obs0.md)"; } > $RUN/qa/S4.txt 2>&1
```

- 기대: 줄4 `missing=`(빈 값), 줄5 대조에 `분류;`·`분류 근거;` 등이 나옴(안 나오면 줄4 미확인). 템플릿이 없으면 줄4가 12개 전부라 실패.

### S5 — AC4 관찰 파일 (bash, docs head)

```bash
cat > $RUN/qa/ctl/o.awk <<'EOF'
BEGIN{FS="|"}
NR==1{for(i=1;i<=NF;i++){t=$i;gsub(/^ +| +$/,"",t); if(t=="분류")a=i; if(t=="분류 근거")b=i}}
NR>2{n++; if($0 ~ /옮김/)m++; x=$a;gsub(/^ +| +$/,"",x); if(x!="설계대로 안 됨"&&x!="설계 빈칸"&&x!="설계가 틀림"&&x!="한 번 실수")bad++; y=$b;gsub(/^ +| +$/,"",y); if(y=="")e++}
END{print "rows="n+0, "옮김="m+0, "분류밖="bad+0, "근거빔="e+0, "cols="a+0","b+0}
EOF
{ hdr $D; grep '^| ' $D/design/project-plugin/observations.md | awk -f $RUN/qa/ctl/o.awk
printf '| 분류 | 분류 근거 | 판 |\n| - | - | - |\n| 설계 빈칸 | 있음 | 옮김 |\n| 기타 | | t |\n' | awk -f $RUN/qa/ctl/o.awk; } > $RUN/qa/S5.txt 2>&1
```

- 기대: 줄1 `HEAD=$DH`. 줄4 `옮김=14`·`rows`≥14·`분류밖=0 근거빔=0`·`cols`≠0. 줄5 대조 `rows=2 옮김=1 분류밖=1 근거빔=1`(아니면 줄4 미확인).

### S6 — AC5 테스트 (bash)

```bash
{ hdr $P; cd $P; python -m pytest harness/tests -k test_f_pl_11_ac5 -q -rA > $RUN/qa/ctl/p5.txt 2>&1; echo exit=$?
echo "passed_lines=$(grep -c '^PASSED .*test_f_pl_11_ac5' $RUN/qa/ctl/p5.txt)"; echo "failed_lines=$(grep -cE '^(FAILED|ERROR)' $RUN/qa/ctl/p5.txt)"
python -m pytest harness/tests -k test_f_pl_11_ac5 --collect-only -q 2>&1 | grep 'test_f_pl_11_ac5' | tr '\n' ';'; echo
cd $PB; python -m pytest harness/tests -k test_f_pl_11_ac5 -q > $RUN/qa/ctl/p5b.txt 2>&1; echo base_exit=$?; } > $RUN/qa/S6.txt 2>&1
```

- 기대: 줄4 `exit=0`, 줄5 `passed_lines`≥1, 줄6 `failed_lines=0`, 줄7 테스트 이름이 명세 AC5 (a)~(e)를 모두 가리킴(QA가 읽음, 못 가리키면 미확인), 줄8 `base_exit=5`(선택 0건 대조. 아니면 줄4 미확인).

### S7 — AC6 테스트 (bash)

```bash
{ hdr $P; g $H harness/checks/draft_gate.py '"Ready", "merge"'; g $BC harness/checks/draft_gate.py '"Ready", "merge"'
g $H harness/checks/draft_gate.py 'G14'; g $H harness/checks/draft_gate.py 'G15'; g $BC harness/checks/draft_gate.py 'G14'; g $BC harness/checks/draft_gate.py 'G15'
echo "new_checks=$(git -C $P diff --name-only --no-renames --diff-filter=A $BC..$H -- harness/checks/ | tr '\n' ' ')"
cd $P; python -m pytest harness/tests -q > $RUN/qa/ctl/pall.txt 2>&1; echo exit=$?; tail -n1 $RUN/qa/ctl/pall.txt
printf 'def test_x():\n    assert 0\n' > $RUN/qa/ctl/test_fail.py; cd $RUN/qa/ctl; python -m pytest -q test_fail.py > /dev/null 2>&1; echo control_exit=$?; } > $RUN/qa/S7.txt 2>&1
```

- 기대: 줄4 0, 줄5 ≥1(대조), 줄6 0, 줄7 0, 줄8 ≥1, 줄9 ≥1(대조), 줄10 `new_checks=`에 `harness/checks/fixed_tag.sh`·`harness/checks/stage_read.py` 두 개만, 줄11 `exit=0`, 줄12 `N passed` 꼴(실패·오류 글자 없음), 줄13 `control_exit=1`(exit 수집이 실패를 잡음. 0이면 줄11 미확인).

### S8 — AC7 (bash)

```bash
s8(){ git -C $P show $1:rules/engineering-principles.md | awk '/^## 8\./{f=1;next} /^## /{f=0} f'; }
{ hdr $P; echo "sec_lines=$(s8 $H | wc -l | tr -d ' ')"; echo "불변조건=$(s8 $H | grep -cF '불변 조건')"; echo "STRUCTURE=$(s8 $H | grep -cF 'STRUCTURE.md')"
echo "base_sec_lines=$(s8 $BC | wc -l | tr -d ' ')"; echo "base_불변조건=$(s8 $BC | grep -cF '불변 조건')"; } > $RUN/qa/S8.txt 2>&1
```

- 기대: 줄4 `sec_lines`>0(0이면 8절 제목 형식이 달라 미확인), 줄5 ≥1, 줄6 ≥1, 줄7 >0(추출이 되는 대조), 줄8은 참고(0이면 새 글자).

### S9 — AC8 구동 측정 (bash)

```bash
{ hdr $P; SR=$P/harness/checks/stage_read.py; python $SR --root $P > $RUN/qa/ctl/sr.txt 2>&1; echo "head_exit=$?"; tr '\n' ';' < $RUN/qa/ctl/sr.txt; echo
python $SR --root $PB > /dev/null 2>&1; echo "base_exit=$?"
echo "wc_stage2=$(cd $P && cat milestone/README.md milestone/stages/2-ledger.md milestone/parallel.md skills/run/SKILL.md | wc -m | tr -d ' ')"
R=milestone/README.md; echo "입구=$(git -C $P show $H:$R | grep -E '^\| *단계 *\|' | grep -cF '입구') 함께읽음열=$(git -C $P show $H:$R | grep -E '^\| *단계 *\|' | grep -cF '함께 읽음')"
echo "base_입구=$(git -C $P show $BC:$R | grep -E '^\| *단계 *\|' | grep -cF '입구') base_함께읽음열=$(git -C $P show $BC:$R | grep -E '^\| *단계 *\|' | grep -cF '함께 읽음')"
for w in '30,000' '4,195' '12,000'; do g $H $R "$w"; done; g $BC $R '12,000'
A=('README.md#병렬' 'README.md#화면-설계' 'README.md#리뷰-지적-처리응답과-재확인' 'isolation.md#툴-확인-시험' '6-7-verify.md#draft-게이트' '8-9-close.md#영역-산출물'); for w in "${A[@]}"; do g $H . "$w"; done; for w in "${A[@]}"; do g $BC . "$w"; done
lk(){ python3 - "$1" "$2" <<'PY'
import os,re,sys
root,rel=sys.argv[1],sys.argv[2]; bad=0
def slugs(f):
    return {re.sub(r'[^\w\- ]','',h.strip().lower()).replace(' ','-') for h in re.findall(r'^#+ (.*)$',open(f).read(),re.M)}
src=os.path.join(root,rel)
for t in re.findall(r'\]\(([^)\s]+)\)',open(src).read()):
    if t.startswith('http'): continue
    p,_,a=t.partition('#'); f=os.path.normpath(os.path.join(os.path.dirname(src),p)) if p else src
    if not os.path.exists(f) or (a and f.endswith('.md') and a not in slugs(f)): bad+=1
print(rel,"bad=%d"%bad)
PY
}; for f in milestone/deliverables.md milestone/draft-gate.md; do lk $P $f; done; mkdir -p $RUN/qa/ctl/lk; printf '[a](없음.md) [b](#없는-앵커)\n' > $RUN/qa/ctl/lk/x.md; lk $RUN/qa/ctl lk/x.md; } > $RUN/qa/S9.txt 2>&1
```

- `$P`는 쌓인 구현 MR 맨 위 head다(아래 MR head면 미확인). 루트는 `--root`로만 준다(명세 3.5).
- 기대: 줄4 `head_exit=0`. 줄5 열두 컨텍스트 줄(마스터 11: `0 앞`·`0`·`1 작성`·`1 리뷰`·`1 끝`·`2`·`3·4·5`·`6·7`·`7 산출물`·`8`·`9`, + `designer`)이 모두 세 검사 0, 마스터 합 ≤ 30000(설계 표의 `추정`이 아니라 이 실측으로 판정), `예외 필요` 없음(있으면 원칙대로, 승인 문구가 찍혔으면 그 문구를 판정서에), 늘 읽힘 ≤ 4195. 줄6 `base_exit=2`(`.toml` 없음). 줄7이 줄5 2단계 합과 같음(합 대조, 다르면 줄5 합 미확인). 줄8 `입구=1 함께읽음열=0`. 줄9 대조: base `함께읽음열` ≥1(아니면 줄8 `함께읽음열` 미확인). 줄10·11 ≥1, 줄12 0, 줄13 ≥1(대조). 줄14~19 0, 줄20~25 각 ≥1(같은 순서 짝 대조, 0인 줄의 짝 head 줄 미확인). 줄26·27 `bad=0`(옮긴 두 파일의 상대 링크·앵커가 풀림), 줄28 대조 `bad=2`(아니면 줄26·27 미확인). 검출 동작 대조는 S13.

### S10 — AC9 구동 측정 (bash)

```bash
{ hdr $P; F=$RUN/qa/ctl/ft.sh; git -C $P show $H:harness/checks/fixed_tag.sh > $F 2>/dev/null; grep -v '^#' $D/design/project-plugin/fixed_tag.sh > $RUN/qa/ctl/spec.sh
echo "lines=$(grep -vc '^#' $F) same_as_spec=$(grep -v '^#' $F | cmp -s - $RUN/qa/ctl/spec.sh && echo 1 || echo 0)"; g $H milestone/stages/0-intake.md 'fixed_tag.sh'
q(){ git -C $T/project -c user.name=qa -c user.email=qa@example.invalid -c commit.gpgsign=false "$@"; }
mk(){ T=$(mktemp -d $RUN/qa/ctl/fx.XXXX); mkdir -p $T/docs $T/home $T/project/skills/a $T/project/agents; git init -q $T/project; echo x > $T/project/skills/a/SKILL.md; echo y > $T/project/agents/r.md; q add -A; q commit -q -m a; q tag plugin-fixed-1; printf "$1" > $T/docs/project.toml; }
inst(){ mkdir -p $T/home/.claude/plugins $T/inst; cp -R $T/project/skills $T/project/agents $T/inst/; printf '{"plugins":{"project@project":[{"scope":"user","installPath":"%s"}]}}' $T/inst > $T/home/.claude/plugins/installed_plugins.json; }
run(){ (cd $T && HOME=$T/home bash $F > o.txt 2>&1; echo "$1 exit=$? out=$(cat o.txt)"); }
K='[plugin]\nfixed_tag = "plugin-fixed-1"\n'
mk "$K"; run 설치판없음
mk "$K"; inst; run 설치판같음
mk "$K"; inst; echo z > $T/inst/agents/r.md; run 설치판다름
mk "$K"; q commit -q --allow-empty -m b; run 다른경우
mk '[project]\n'; run 키없음
mk '[plugin]\nfixed_tag = "plugin-fixed-9"\n'; run 태그없음; } > $RUN/qa/S10.txt 2>&1
```

- 기대: 줄4 `lines`≥1·`same_as_spec=1`(주석 줄 빼고 docs `fixed_tag.sh`와 같음. `lines=0`이면 줄6~11 미확인), 줄5 ≥1. 줄6 `exit=0`·`설치판 확인 안 함`, 줄7 `exit=0`·`설치판 같음`, 줄8 `exit=1`·`설치판 어긋남`, 줄9 `exit=1`·`판 고정: 다름`, 줄10 `exit=0`·`판 고정: 없음`, 줄11 `exit=1`·`판 고정: 태그 없음`(여섯 경우가 서로 반증). `HOME`은 임시 폴더라 실제 설치판을 읽지 않는다.

### S11 — AC10 (bash, docs head)

```bash
F=$D/design/project-plugin/test-plan.md
hk(){ for w in '고정 판' '시작 대조' 'blocker 예외' '고정 끝' '관찰 양식과 분류' '시험 마일스톤 고르기' '시험 뒤 항목'; do printf '%s=%s;' "$w" "$(grep -E '^## ' $1 | grep -cF -- "$w")"; done; echo; }
cn(){ for w in '2개' '10건' '재현 명령' '첫 태그' '옮김' '설계대로 안 됨' '설계 빈칸' '설계가 틀림' '한 번 실수'; do printf '%s=%s;' "$w" "$(grep -cF -- "$w" $1)"; done; echo; }
{ hdr $D; hk $F; cn $F; printf '## 고정 판\n' > $RUN/qa/ctl/tp0.md; hk $RUN/qa/ctl/tp0.md; } > $RUN/qa/S11.txt 2>&1
```

- 기대: 줄1 `HEAD=$DH`. 줄4 제목 7개 각 ≥1, 줄5 아홉 값 모두 ≥1, 줄6 `고정 판=1`·나머지 0(대조, 아니면 줄4 미확인).

### S12 — AC11 (bash)

```bash
{ hdr $P; for k in fixed_tag observations; do echo "$k head=$(git -C $P show $H:templates/project.toml | grep -c "^ *#.*$k") base=$(git -C $P show $BC:templates/project.toml | grep -c "^ *#.*$k")"; done
echo "docs_obs=$(awk '/^\[docs\]/{f=1;next} /^\[/{f=0} f && /^ *observations *=/' $D/project.toml | grep -c .)"
printf '[git]\nobservations = "x"\n[docs]\nplans = "y"\n' | awk '/^\[docs\]/{f=1;next} /^\[/{f=0} f && /^ *observations *=/' | grep -c .; } > $RUN/qa/S12.txt 2>&1
```

- 기대: 줄4 `fixed_tag head`≥1·`base=0`, 줄5 `observations head`≥1·`base=0`, 줄6 `docs_obs=1`, 줄7 대조 0(1이면 줄6 미확인). 줄6은 `$D` 파일(준비 때 `$DH` 확인).

### S13 — AC12 테스트 (bash)

```bash
{ hdr $P; cd $P; python -m pytest harness/tests -k test_f_pl_11_ac12 -q -rA > $RUN/qa/ctl/p12.txt 2>&1; echo exit=$?
echo "passed_lines=$(grep -c '^PASSED .*test_f_pl_11_ac12' $RUN/qa/ctl/p12.txt)"; python -m pytest harness/tests -k test_f_pl_11_ac12 --collect-only -q 2>&1 | grep 'test_f_pl_11_ac12' | tr '\n' ';'; echo
cd $PB; python -m pytest harness/tests -k test_f_pl_11_ac12 -q > /dev/null 2>&1; echo base_exit=$?; } > $RUN/qa/S13.txt 2>&1
```

- 기대: 줄4 `exit=0`, 줄5 ≥1, 줄6 이름이 명세 AC12 열한 경우를 모두 가리킴(`예외 필요`·`--limit-approved` 0·조건부 두 경우·역할 상한·`rules/` 개념 없음 포함, 아니면 미확인), 줄7 `base_exit=5`(선택 0건 대조).

## AC 대응

| AC | 시나리오 | AC | 시나리오 |
| --- | --- | --- | --- |
| AC1 | S1 | AC6 | S7 |
| AC2 | S2 | AC7 | S8 |
| AC3 | S3 | AC8 | S9 |
| AC4 | S4, S5 | AC9 | S10 |
| AC5 | S6 | AC10 | S11 |
| AC11 | S12 | AC12 | S13 |

시나리오 13개(S1~S13), QA 판정 1회.
