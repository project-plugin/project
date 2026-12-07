# F-PL-24 QA 시나리오

- 상태: `draft` (r4)
- 입력: [F-PL-24.md](F-PL-24.md), [README](README.md) F-PL-25 행. 상한 15,000자.
- 외부 도구 출력 줄: 명세 5.1, `[stage-read] <이름>: <n>자 / 상한 <n>`. 표의 `ACn` = `F-PL-24-ACn`.

## 공통 규칙

- 마스터가 넘기는 변수: `P`(project 판정 head worktree), `H`(그 40자, `<head>`), `D`(문서 저장소 첫 문서 branch worktree, `[verify] project`에 시험 위치 `harness/tests` 포함 — 4단계 r1 #7 결정), `RUN`(실행 폴더). 나머지는 B0이 만든 `$RUN/qa/f24.sh`. 블록 하나 = 새 `bash` 한 번, **첫 명령 `. $RUN/qa/f24.sh`**, 출력 `{ hdr; …; } > $X/S<n>.txt 2>&1`. 줄1~3이 `HEAD=$H`·`STATUS_LINES=0`·`BASE=ad148d5`가 아니면 미확인.
- **쓰기 호출** = 명세 3.2 정의. `wn`은 허용 읽기 꼴(`api` + `--hostname`·`-i` + 대상 하나)이 아닌 호출 수. GitLab 쓰기는 B3 `마스터:` 단계뿐. 시험 도구의 실제 glab 호출은 래퍼 `$X/rbin/glab`을 거치고, 허용 목록만 통과: 읽기 `api [--hostname <HOST>] [-i] <대상>`(대상은 `user`·`groups/<E>`·`groups/<E>/labels[?search=…]`·`projects/<E>%2F…` 하나), `auth status --hostname <HOST>`, 쓰기는 제품 꼴 `api --hostname <HOST> -X POST -f name=<ZL 안> -f color=<값> groups/<E>/labels`(`ZA=1`)뿐. 나머지는 **하위 glab 전에** exit 97.
- 준비(가짜 workspace `zz.example`·`zzg1/zzg2/zzg3`, `repos`에 `project` 없음)도 실행자가 `$X` 안에서. 다시 돌리기는 늘 새 `RUN`에서 B0부터(태그마다 새 `--report`). 계정 이름은 원문, 토큰·고객 데이터 없음, 과제 값은 센 수만. 판정자 묶음은 [격리 호출](../../../council/isolation.md) 표("7단계 QA 판정"·공통 행).

B0 (한 번):
```bash
mkdir -p $RUN/qa/f24; cat > $RUN/qa/f24.sh <<'E'
export LC_ALL=en_US.UTF-8 BC=ad148d5 Q=$RUN/qa X=$RUN/qa/f24 G5="feature bugfix hotfix docs chore"
hdr(){ printf 'HEAD=%s\nSTATUS_LINES=%s\nBASE=%s\n' $(git -C $P rev-parse HEAD) $(git -C $P status --porcelain | n) $BC; }
sw(){ git -C $P show $1:$2; }; g(){ sw $1 $2 | grep -c -F -e "$3"; }; n(){ (set -o pipefail; wc -l | tr -d ' ') || echo E; }
sec(){ sw $1 $2 | awk -v h="$3" 'index($0,h)==1{f=1;next} /^## /{f=0} f'; }
ac(){ grep -E "^test_$1_ac[0-9]+_.* \.\.\. ok$" $Q/verify.txt | grep -oE "_ac[0-9]+_" | sort -V -u | tr '\n' ' '; echo; echo "bad=$(grep -cE "^test_$1_ac[0-9]+_.* \.\.\. (FAIL|ERROR|skip|expect)" $Q/verify.txt)"; }
gc(){ git -c user.name=zz -c user.email=zz@example.invalid -c core.hooksPath=/dev/null -C "$@"; }
mk(){ W=$1; mkdir -p $W/docs $W/repo-a $W/repo-b; ln -s $P $W/project; for r in docs repo-a repo-b; do git init -q $W/$r; done
 git -C $W/docs remote add origin "https://$2/$3/doc.git"; gc $W/repo-a commit -q --allow-empty -m init
 echo 'include: ci/mr-body.yml' > $W/repo-b/.gitlab-ci.yml; gc $W/repo-b add -A; gc $W/repo-b commit -q -m init
 printf 'docs = "docs"\nassignee = "ZZACCT"\n[project]\nname = "zzproj"\ntitle = "zz"\n[workspace]\nrepos = ["docs", "repo-a", "repo-b"]\n[git]\nhost = "%s"\ngroup = "%s"\nledger_repo = "doc"\n' $2 $3 > $W.ans.toml; }
run(){ w=$1 t=$2 h=$3 b=$4; shift 4; mkdir -p $h; GL=$X/gl-$t.log HOME=$h PATH=$b:$PATH PYTHONDONTWRITEBYTECODE=1 python3 $w/project/tools/init/init.py --workspace $w --answers $w.ans.toml --report $X/$t.rep "$@" > $X/$t.out 2>&1; echo "${t}_exit=$?"; }
c(){ for f in $X/$1.out $X/$1.rep; do [ -f $f ] && grep -cE "^$2 .*\.(md|toml)" $f || [ -f $f ] || echo -; done | paste -sd/ -; }
tv(){ python3 -c 'import tomllib,sys;print(tomllib.load(open(sys.argv[1],"rb"))[sys.argv[2]][sys.argv[3]])' "$@"; }; jf(){ python3 -c 'import json,sys;v=json.load(sys.stdin).get(sys.argv[1]);print(v if type(v)is str else "E")' $1 2>/dev/null || echo E; }
ml(){ grep '^만듦 라벨 ' $X/$1.$2 | awk '{print $3}' | grep -xE "${G5// /|}" | sort -u | n; }; ap(){ v(){ sed -n "s/^.*$1: //p" $X/r9a.out; }; AU=$(v 'GitLab 쓰기 계정'); AG=$(v 'GitLab 쓰기 대상'); AL=$(v '만들 라벨' | sed -E 's/ *, */,/g;s/^ +| +$//g'); }
cl(){ ap; ZA=1 ZL=$AL run $X/ws9 $1 $X/home9 $X/rbin --create-labels --approve-account "$AU" --approve-group "$AG" --approve-labels "$AL" >> $X/S3m.txt 2>&1; }
lb(){ for l in $G5; do o=$(glab api --hostname $HOST "groups/$EQ/labels?search=$l" 2>/dev/null) && python3 -c 'import json,sys;j=json.load(sys.stdin);assert type(j)is list and all(type(x)is dict and type(x.get("name"))is str for x in j);print(int(any(x.get("name")==sys.argv[1] for x in j)))' $l <<<"$o" 2>/dev/null || echo E; done | paste -sd' ' -; }; hs(){ head -1 | grep -E '^HTTP/[0-9.]+ [0-9]{3} ' | awk '{print $2}' | grep . || echo E; }
wn(){ python3 $X/gw.py count $X/gl-$1.log; }; rf(){ [ -r $X/gl-$1.log.ref ] && n < $X/gl-$1.log.ref 2>/dev/null || echo E; }; mvf(){ python3 -c 'import json,sys;print(json.dumps(json.load(sys.stdin)).count("\"version\":"))' 2>/dev/null || echo E; }
E
cat > $RUN/qa/f24/gw.py <<'P'
import os,sys
V=os.environ.get
def rd(a,es):
 if a[:1]!=["api"]:return False
 r=a[1:];h=[]
 while "--hostname" in r:i=r.index("--hostname");h+=r[i+1:i+2];del r[i:i+2]
 r=[x for x in r if x!="-i"];t=r[0] if len(r)==1 else "-"
 if es is None:return t[:1]!="-"
 return h in([],[V("HOST")]) and (t=="user" or any(t in("groups/"+e,"groups/"+e+"/labels") or t.startswith(("groups/"+e+"/labels?search=","projects/"+e+"%2F")) for e in es))
def wp(a,es):return V("ZA")=="1" and len(a)==10 and a[:5]==["api","--hostname",V("HOST"),"-X","POST"] and {a[5],a[7]}=={"-f"} and a[6][:5]=="name=" and a[6][5:] in set(V("ZL","").split(","))-{""} and a[8][:6]=="color=" and len(a[8])>6 and a[9] in["groups/"+e+"/labels" for e in es]
def ok(a,es):return a==["auth","status","--hostname",V("HOST")] or rd(a,es) or wp(a,es)
if sys.argv[1]=="count":
 try:print(sum(bool(a) and a[:2]!=["auth","status"] and not rd(a,None) for a in map(str.split,open(sys.argv[2]))))
 except OSError:print("E")
else:
 a=sys.argv[2:];G=os.environ["GL"];open(G+".ref","a").close();open(G,"a").write(" ".join(a)+"\n")
 if not ok(a,os.environ["E"].split(",")):open(G+".ref","a").write(" ".join(a)+"\n");sys.exit(97)
 os.execve(os.environ["RG"],[os.environ["RG"]]+a,dict(os.environ,HOME=os.environ["RH"]))
P
mkdir -p $RUN/qa/f24/bin; cat > $RUN/qa/f24/bin/glab <<'P'
#!/usr/bin/env python3
import json,os,sys
a=sys.argv[1:];s=' '.join(a);open(os.environ['GL'],'a').write(s+'\n');M=os.environ.get('ZM','').split(',')
if a[:2]==['auth','status'] or 'POST' in s:print('{}');sys.exit(0)
if 'labels?search=' in s:n=s.split('labels?search=')[1].split()[0].split('&')[0];print(json.dumps([] if n in M else [{"name":n}]));sys.exit(0)
if a[-1]=='user':print('{"username":"zzbot"}');sys.exit(0)
if 'groups/' in s:print('{"id":9}');sys.exit(0)
sys.exit(1)
P
chmod +x $RUN/qa/f24/bin/glab; . $RUN/qa/f24.sh
V=$(tv $D/project.toml verify project); echo "$V" > $Q/verify.cmd
(cd $P && bash -c "$V") > $Q/verify.txt 2>&1; echo verify_exit=$? > $Q/verify.exit
```

## 블록

B1 (테스트): `. $RUN/qa/f24.sh; { hdr; cat $Q/verify.exit; echo "vi=$(grep -cF harness/tests $Q/verify.cmd)"; ac f_pl_24; ac f_pl_25; echo "b38=$(grep -cE '^test_bugfix_install_help \(.*\) \.\.\. ok$' $Q/verify.txt)"; } > $X/S1.txt 2>&1`

B2:
```bash
. $RUN/qa/f24.sh; { hdr; B=$X/bin; mk $X/ws zz.example zzg1/zzg2/zzg3; A="--create-labels --approve-account zzbot --approve-group zz.example/zzg1/zzg2/zzg3 --approve-labels"
run $X/ws r1 $X/home $B; echo "mk1=$(c r1 만듦) w1=$(wn r1)"
echo "acct_home=$(grep -rl ZZACCT $X/home | n) acct_ws=$(grep -rl ZZACCT --exclude-dir=.git --exclude-dir=project $X/ws | n)"
cp -R $X/ws $X/ws2; cp -R $X/home $X/home2; cp $X/ws.ans.toml $X/ws2.ans.toml
run $X/ws r2 $X/home $B; run $X/ws r3 $X/home $B $A feature,bugfix,hotfix,docs,chore
echo "mk2=$(c r2 만듦) sk2=$(c r2 건너뜀) df2=$(c r2 다름) mk3=$(c r3 만듦) w2=$(wn r2) w3=$(wn r3)"
O=$X/ws2/docs/operations/git-workflow.md; grep -v 4-커밋-메시지 $O > $O.t; mv $O.t $O
ZM=chore run $X/ws2 r4 $X/home2 $B $A chore
printf '%s\n' 'api -X POST g' 'api --method PUT g' 'api -f n=x g' 'api g' > $X/gl-ctl.log
echo "df_ctl=$(c r4 다름) w_ctl=$(wn r4) ctl_w=$(wn ctl)"; } > $X/S2.txt 2>&1
```

B3 (AC9, 시험 그룹 `ai-group/shared/plugin-init-test`). `마스터:` 단계도 첫 명령 `. $RUN/qa/f24.sh`.
1. 실행자 B3a:
```bash
. $RUN/qa/f24.sh; { hdr; HOST=$(tv $D/project.toml git host); TG=ai-group/shared/plugin-init-test; E=${TG//\//%2F}
mkdir -p $X/rbin $X/fb $X/fo; printf '#!/bin/bash\nexec python3 %s/gw.py run "$@"\n' $X > $X/rbin/glab; printf '#!/bin/bash\necho "[]"; exit 1\n' > $X/fb/glab; echo 'echo "$ZJ"' > $X/fo/glab; chmod +x $X/rbin/glab $X/fb/glab $X/fo/glab
cat >> $RUN/qa/f24.sh <<V
export HOST=$HOST TG=$TG E=$E,$TG RG=$(command -v glab) RH=$HOME; EQ=$E
V
. $RUN/qa/f24.sh; w(){ GL=$X/gl-wc.log RG=$X/bin/glab $X/rbin/glab "$@" > /dev/null; echo -n "$?/"; }; L=groups/$EQ/labels
Y="--hostname $HOST"; echo "wctl=$(w api -X POST $L -f n=x)$(w api groups/zz%2Fother)$(w api "$L?search=feature")$(ZA=1 ZL=x w api $Y -X POST -f name=x -f color=#000 $L)$(ZA=1 ZL=chore w api $Y -X POST -f name=feature -f color=#000 $L)$(ZA=1 w api $Y -X PUT groups/$EQ -f n=x)$(ZA=1 ZL=x w api $Y -X POST -f name=x -f color=#000 groups/zz%2Fother/labels)$(ZA=1 ZL=x w api --hostname zz.other -X POST -f name=x -f color=#000 $L)$(ZA=1 ZL=x w api $Y -X POST --field name=x --field color=#000 $L)$(ZA=1 w api $Y -XDELETE groups/$EQ)$(ZA=1 w api $Y -XPUT groups/$EQ -fvisibility=public)$(w api $Y -fname=x $L)$(ZA=1 w api $Y -iXDELETE groups/$EQ)$(ZA=1 ZL=x w api $Y -if name=x $L)$(ZA=1 w repo delete projects/$EQ%2Fx) wref=$(rf wc) wne=$(wn none)$(rf none) rfd=$(mkdir $X/gl-d.log.ref; touch $X/gl-d.log; rf d)"
echo "lbp=$(GL=$X/gl-lb.log PATH=$X/bin:$PATH lb) lbe=$(PATH=$X/fb:$PATH lb) lbo=$(for j in '{}' '[{}]' '[{"name":null}]'; do echo -n "$(ZJ=$j PATH=$X/fo:$PATH lb)/"; done) hsc=$(printf 'HTTP/2.0 403 x\n404\n' | hs)$(echo 'x 404 y' | hs)"
printf 'GitLab 쓰기 계정: z\n만들 라벨: feature, bugfix,hot fix , docs,chore\n' > $X/r9a.out; ap; echo "apc=$AL jfc=$(echo '{}' | jf u)$(echo '{"u":1}' | jf u)$(echo '{"u":"a"}' | jf u)"
echo "grp=$(glab api -i --hostname $HOST "groups/$EQ" 2>/dev/null | hs)"; } > $X/S3a.txt 2>&1
```
2. `마스터:` `grp=404`일 때만 kimsj로 부모 `groups/ai-group%2Fshared` GET의 `id` → `glab api --hostname $HOST -X POST groups -f name=plugin-init-test -f path=plugin-init-test -f parent_id=<id> -f visibility=private`(exit → `S3m.txt`). 200·404 밖이면 멈춤. 그룹은 남김.
3. 실행자 B3b: `. $RUN/qa/f24.sh; { hdr; echo "grp=$(glab api -i --hostname $HOST "groups/$EQ" 2>/dev/null | hs) vis=$(glab api --hostname $HOST "groups/$EQ" | jf visibility) k=$(lb | tee $X/k)"; mk $X/ws9 $HOST $TG; run $X/ws9 r9a $X/home9 $X/rbin; U=$(glab api --hostname $HOST user | jf username); grep -E 'GitLab 쓰기 (계정|대상): |만들 라벨: ' $X/r9a.out; ap; echo "acct_a=$([ "$U" = E ] && echo E || grep -cxF "GitLab 쓰기 계정: $U" $X/r9a.out) ag=$([ "$AG" = $HOST/$TG ] && echo 1) plan=$(tr ',' '\n' <<<"$AL" | grep -xE "${G5// /|}" | sort -u | n)/$(tr ',' '\n' <<<"$AL" | n) w_a=$(wn r9a) ref_a=$(rf r9a)"; } > $X/S3b.txt 2>&1`
4. `마스터:` `S3b.txt`의 원문 세 줄로 승인 받고 `. $RUN/qa/f24.sh; cl r9b`.
5. 실행자 B3c(r9b **바로 뒤**, r9c 전): `. $RUN/qa/f24.sh; { hdr; echo "have=$(lb | tee $X/have) mklab_b=$(ml r9b out) w_b=$(wn r9b) ref_b=$(rf r9b)"; grep r9b_exit $X/S3m.txt; } > $X/S3c.txt 2>&1`
6. `마스터:` 같은 승인 인자로 `. $RUN/qa/f24.sh; cl r9c`.
7. 실행자 B3d: `. $RUN/qa/f24.sh; { hdr; echo "mklab_c=$(ml r9c out) w_c=$(wn r9c)"; grep r9c_exit $X/S3m.txt; } > $X/S3d.txt 2>&1`
8. `마스터:`(승인됨, #9와 무관) `have`가 있고 `k`·`have`·지금 조회에 `E`가 없을 때 r9b가 만든 이름만: `. $RUN/qa/f24.sh; c0=$(lb); [ "$(cat $X/k)" = '0 0 0 0 0' ] && [ -s $X/have ] && [[ $c0$(cat $X/have) != *E* ]] && for l in $(grep '^만듦 라벨 ' $X/r9b.out | awk '{print $3}' | grep -xE "${G5// /|}" | sort -u); do glab api --hostname $HOST -X DELETE "groups/$EQ/labels/$l" > /dev/null 2>&1; echo "del_$l=$?"; done >> $X/S3m.txt`. 실행자 B3e: `. $RUN/qa/f24.sh; { hdr; echo "k_end=$(lb)"; } > $X/S3e.txt 2>&1`

B4:
```bash
. $RUN/qa/f24.sh; { hdr; python3 - $D/project.toml $X <<'P'
import tomllib,sys;t=tomllib.load(open(sys.argv[1],'rb'));g=t.get('git',{});o=lambda k,x:open(f'{sys.argv[2]}/v-{k}.txt','w').write(x and x+'\n' or '')
o('name',t.get('project',{}).get('name'));o('host',g.get('host'));o('group',g.get('group','').rsplit('/',1)[-1]);o('identity',g.get('identity','').split(' <')[0])
P
for k in name host group identity; do f=$X/v-$k.txt; [ -s $f ] && echo "$k tpl=$(git -C $P grep -l -F -f $f $H -- templates | n) ctl=$(cat $D/operations/git-workflow.md $D/AGENTS.md | grep -c -F -f $f)" || echo "$k=해당 없음"; done
FL='issue 생성 → default branch 확인'; WX="--exclude-dir=.git --exclude-dir=project"
echo "fl_tpl=$(git -C $P grep -l -F "$FL" $H -- templates | n) fl_ws=$(grep -rl -F $WX "$FL" $X/ws | n) fl_rule=$(g $H rules/git-workflow.md "$FL")"
st(){ diff <(sw $1 README.md | grep -oE '^\| `[a-z-]+` \|' | tr -d '|` ' | sort -u) <(git -C $P ls-tree -r --name-only $1 skills | grep '/SKILL.md$' | cut -d/ -f2 | sort -u | tee $X/sd-$2.txt) | grep -c '^[<>]'; }
tk(){ m=$(sw $1 $2 | grep -oE '붙이기[^0-9]{0,6}[0-9]+번' | grep -oE '[0-9]+'); printf '%s/%s' "$m" $(sec $1 README.md '## 새 과제에 붙이기' | awk -v n="$m" '$0 ~ "^"n"\\. "{f=1;print;next} /^[0-9]+\. /{f=0} f' | grep -cF agent_token_item); }
jt(){ sw $1 $2/plugin.json 2>/dev/null | python3 -c 'import json,sys;print(int(json.load(sys.stdin).get("version")=="0.10.0"))' 2>/dev/null || echo E; }; echo "mvc=$(echo '{"a":{"version":1}}' | mvf)$(echo '{"version":1}' | mvf)"
R='## 새 과제에 붙이기'; for r in $H $BC; do s=${r:0:7}; S=$(sw $r STRUCTURE.md); echo "$s as=$(sec $r AGENTS.md '## 시작 순서' | grep '^1\. ' | grep -cF project:init) rh=$(sw $r README.md | grep -cx "$R") ri=$(sec $r README.md "$R" | grep -cF /project:init) rc=$(sec $r README.md "$R" | grep -cF 'project.toml)을 복사') asl=$(sec $r AGENTS.md '## 시작 순서' | n) sk_d=$(st $r $s) l2=$(grep '^L2' <<<"$S" | grep -cF '셋팅 스킬') tp=$(grep '^| 템플릿 |' <<<"$S" | grep -cF templates/docs) ti=$(grep '^| 템플릿 |' <<<"$S" | grep -c ' I1 |$') t1=$(tk $r rules/git-workflow.md) t2=$(tk $r templates/user.toml) m1=$(jt $r .claude-plugin) m2=$(jt $r .codex-plugin) mv=$(sw $r .claude-plugin/marketplace.json 2>/dev/null | mvf)"; done
grep -E '\(표지 `S[1-5]`\)$' $D/design/project-plugin/F-PL-24.md | sed -E 's/^  [1-5]\. //' > $X/s5.txt; K=$(sw $H skills/init/SKILL.md)
echo "s5=$(while read -r l; do grep -cF -- "$l" <<<"$K"; done < $X/s5.txt | paste -sd' ' -) sf=$(grep -cF -e --report <<<"$K")/$(grep -cF -e --approve-group <<<"$K")"
(cd $P && python3 harness/checks/stage_read.py --root .) > $X/sr.txt 2>&1; echo "sr=$? sro=$(sed -nE 's/^\[stage-read\] (늘 읽힘|마스터 0): ([0-9]+)자 \/ 상한 ([0-9]+).*/\2 \3/p' $X/sr.txt | awk '$1<=$2{c++} END{print c+0}')"; } > $X/S4.txt 2>&1
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1~AC8, AC10~AC14, AC15~AC17, F-PL-25-AC1~AC3 | bash: B0, B1 | [없음 아님] `verify_exit=0`, `vi`≥1, f_pl_24 `_ac1_ … _ac8_ _ac10_ … _ac14_ _ac16_ _ac17_`, f_pl_25 `_ac1_ _ac2_ _ac3_`, 두 `bad=0`, `b38=1` | 빠진 번호 AC·`vi=0`이면 미확인 | 없음 | f24-S1 |
| 2 | AC1, AC2, AC4 | bash: B2 r1 | [양성] `r1_exit=0`, `mk1=11/11`(stdout/보고), `w1=0`, `acct_home=1` | `-`면 보고 파일 없음(결함) | 없음 | f24-S2 |
| 3 | AC2 | B2 r2·r3 | [없음] `r2_exit`·`r3_exit`·`w2`·`w3`=0, `mk2`·`df2`·`mk3`=`0/0`; `sk2=11/11`. 대조: #2, #5 | `sk2` 다르면 미확인 | #2 실패 | f24-S2 |
| 4 | AC4 | B2 | [없음] `acct_ws=0`. 대조: #2 | 결함 | #2 실패 | f24-S2 |
| 5 | AC2 | B2 r4 | [양성] `df_ctl=1/1`, `w_ctl=1`, `ctl_w=3` | 다르면 #3 미확인 | #2 실패 | f24-S2 |
| 6 | AC9 | B3 1 | [양성] `wctl=97/97/0/0/97/97/97/97/97/97/97/97/97/97/97/`(4번째 제품 POST 꼴 통과, 9번째 `--field`(`-F`, `@파일` 읽음) 거부, 8번째 다른 호스트, 10~14번째 붙임·묶음 `-XDELETE`·`-XPUT`·`-fname=`·`-iXDELETE`·`-if`, 15번째 `repo delete` 거부), `wref=13`, `wne=EE`, `rfd=E`, `lbp=1 1 1 1 1`, `lbe=E E E E E`, `lbo=E E E E E/` 셋, `hsc=403E`, `apc=feature,bugfix,hot fix,docs,chore`, `jfc=EEa` | 다르면 멈춤 | 없음 | f24-S3a |
| 7 | AC9 | B3 1~3 | [없음 아님] `grp=200`, `vis=private`, `k=0 0 0 0 0`, `r9a_exit=0`, 원문 세 줄, `acct_a=1`, `ag=1`, `plan=5/5` | `k`에 1·`E`면 쓰기·정리 없이 사용자에게. `acct_a=E`면 미확인 | #1·#6 실패 | f24-S3b |
| 8 | AC8, AC9 | B3 3 | [없음] `w_a=0`, `ref_a=0`. 대조: #6, #9 | `E`는 미확인, ≥1은 결함 | #7 실패 | f24-S3b |
| 9 | AC9 | B3 4~5 | [양성] `have=1 1 1 1 1`, `mklab_b=5`, `w_b=5`, `ref_b=0`, `r9b_exit=0` | 0은 결함, `E`는 미확인 | #7·#8 실패 | f24-S3c |
| 10 | AC2, AC9 | B3 6~7 | [없음] `mklab_c=0`, `w_c=0`, `r9c_exit=0`. 대조: #9 | 결함 | #9 실패 | f24-S3d |
| 11 | AC9 | B3 8 | [없음 아님] `del_*` 기록, `k_end=0 0 0 0 0` | `have`에 `E`면 안 지우고 사용자에게, 남으면 사용자에게 | #7 실패 | f24-S3e |
| 12 | AC13 | bash: B4 | [없음] 키 있는 값마다 `tpl=0`, `fl_tpl=0`, `fl_ws=0`. 대조: #13 | 없는 키는 `해당 없음` | #2 실패면 `fl_ws`만 | f24-S4 |
| 13 | AC13 | B4 | [양성] 같은 값마다 `ctl`≥1, `fl_rule=1` | `ctl=0` 값은 미확인 | 없음 | f24-S4 |
| 14 | AC15, F-PL-25-AC3 | B4 head 줄 | [양성] `as=1`, `asl` = 기준 판 값, `rh=1`, `ri`≥1, `l2=1`, `tp=1`, `ti=1`, `t1`·`t2`=`<n>/<c>`(`c`≥1, `n` 같음), `m1=1`, `m2=1`(최상위 `version`), `mvc=11`, `s5=1 1 1 1 1`, `sf`=두 값 ≥1, `sr=0`, `sro=2` | `n`·`s5`가 비면 미확인 | 없음 | f24-S4 |
| 15 | AC15, F-PL-25-AC3 | B4 head 줄 | [없음] `rc=0`, `sk_d=0`, `mv=0`. 대조: #14, #16 | `E`는 미확인 | 없음 | f24-S4 |
| 16 | AC15 | B4 `ad148d5` 줄 | [base] `rc=1`, `sk_d`≥1, `rh=1`, `ti=1`, `t1`·`t2`=`8/1` | 다르면 #15 미확인 | 없음 | f24-S4 |
| 17 | AC15, F-PL-25-AC3 | B4 `ad148d5` 줄 | [없음] `as=0`, `ri=0`, `l2=0`, `tp=0`, `m1=0`, `m2=0`. 대조: #14 | 다르면 미확인 | 없음 | f24-S4 |

