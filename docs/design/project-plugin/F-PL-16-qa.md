# F-PL-16 QA 시나리오

- 상태: `draft` (r6, r4: id 조회·`user.toml` 실패, `gp1` fetch 대조, 서버 `search`, `base:` 줄, `&&` 규칙)
- 작성: 2026-11-28, QA 역할. 입력: [F-PL-16.md](F-PL-16.md).
- 공통 규칙·B0: [F-PL-14-qa.md](F-PL-14-qa.md). `X=$RUN/qa/f16`.
- **GitLab 쓰기는 시험 그룹에서만.** 시험 설정 `$X/qa-project.toml`(B19)과 그 사본이 든 시험 clone `$C=$X/ws/docs`. 과제 그룹은 서버 `search` GET으로 합성 제목 수만 저장. 입력은 모두 합성.
- `마스터:`: GitLab GET·쓰기·push, **쓰기는 래퍼로만**(`gw`, `gpush`·`gp1`, apply는 `PLAN_GLAB=$X/wglab`, 막으면 exit 3·요청 0, `$X/m/writes.log`에 한 줄, 토큰 실패 exit 2, 명세 3.5). 실행자: 준비·커밋·B14·판정 줄.
- **셸 규칙:** 함수는 도구 exit를 돌려준다. `M` 블록은 `set -eo pipefail; . $X/w.sh`로 시작. `&&`/`||` 목록 안 `set -e`는 무시되므로(bash) 순서가 걸린 쓰기는 `&&`로 잇는다. 기대 실패는 `xp <exit> <명령>`.

## 준비

### B19 (실행자, 맨 먼저): 시험 설정·래퍼

```bash
X=$RUN/qa/f16; mkdir -p $X/m $X/ws; cd $X; date +%H%M%S > R; date +%F > T
python3 - $D/project.toml $X/qa-project.toml <<'E'
import sys,re,tomllib
t=open(sys.argv[1]).read();g=tomllib.loads(t)['plan']['test_group'];t=re.sub(r'(?ms)^\[plan\]\n.*?(?=^\[|\Z)','',t);t=re.sub(r'(?m)^group = ".*"$','group = "%s"'%g,t,count=1)
open(sys.argv[2],'w').write(t.rstrip()+'\n\n[plan]\nfile = "docs/qa-plan.toml"\n')
E
cat > $X/w.sh <<'E'
export D X; v(){ python3 -c 'import tomllib,sys,functools as f;print(f.reduce(lambda d,k:d.get(k,"") if isinstance(d,dict) else "",sys.argv[2:],tomllib.load(open(sys.argv[1],"rb"))))' "$@"; }
TG=$(v $D/project.toml plan test_group); GG=$(v $D/project.toml git group); GH=$(v $D/project.toml git host); C=$X/ws/docs
e(){ printf %s "$1" | sed 's#/#%2F#g'; }; wl(){ echo "$*" >> ${WL:-$X/m/writes.log}; }
wok(){ local f=${QCF:-$X/qa-project.toml}; [ -n "$TG" ] && [ "$TG" != "$GG" ] && [ "$(v $f git group)" = "$TG" ] && [ "$(v $f git host)" = "$GH" ]; }
wtk(){ [ -n "$GW_KEEP" ] && return 0; local f=$HOME/.config/project/user.toml i; [ -e $f ] || { unset GITLAB_TOKEN; return 0; }
 i=$(v $f agent_token_item) || return 2; case "$i" in ""|"<"*) unset GITLAB_TOKEN; return 0;; esac; GITLAB_TOKEN=$(${PLAN_SECURITY:-security} find-generic-password -s "$i" -w) && [ -n "$GITLAB_TOKEN" ] && export GITLAB_TOKEN; }
gw(){ local m=$1 p=$2 d n; shift 2; wok || { wl "BLOCKED gw $m $p"; return 3; }
 d=$(python3 -c 'import sys,urllib.parse as u;print(u.unquote(sys.argv[1]).split("?")[0])' "$p")
 [ "$m $d" = "POST projects" ] && { n=$(${QA_GLAB:-glab} api --hostname "$GH" "groups/$(e $TG)" | jq -e '.id|numbers') || d=x; set -- -f "namespace_id=$n" -f "path=$(v ${QCF:-$X/qa-project.toml} git ledger_repo)"; [ $d = x ] || d="projects/$TG/new"; }
 case "$d" in *..*) d=x;; esac; case "$d" in groups/"$TG"/*|projects/"$TG"/*) ;; *) wl "BLOCKED gw $m $p"; return 3;; esac
 wl "gw $m $p"; ( wtk || { echo "멈춤: GitLab 토큰 없음" >&2; exit 2; }; ${QA_GLAB:-glab} api --hostname "$GH" -X "$m" "$p" "$@" ); }
gpush(){ local b=$1 u; wok && { [ "$b" = "$(cat $X/m/db)" ] || case "$b" in docs/*) true;; *) false;; esac; } || { wl "BLOCKED gpush $b"; return 3; }
 u="https://$GH/$TG/$(v ${QCF:-$X/qa-project.toml} git ledger_repo).git"; wl "gpush $u $b"
 ( wtk || { echo "멈춤: GitLab 토큰 없음" >&2; exit 2; }; export GIT_TERMINAL_PROMPT=0; G=${QA_GIT:-git}
  if [ -n "$GITLAB_TOKEN" ]; then $G -C ${QC:-$C} -c credential.helper= -c 'credential.helper=!f(){ test "$1" = get && echo "username=${BOT_USER:?}" && echo "password=$GITLAB_TOKEN"; }; f' push "$u" "HEAD:refs/heads/$b"
  else $G -C ${QC:-$C} push "$u" "HEAD:refs/heads/$b"; fi ); }
gs(){ local b=$(cat $X/m/db) h o; git -C $C fetch -q origin "$b" && h=$(git -C $C rev-parse HEAD) && o=$(git -C $C rev-parse "origin/$b") && echo "sync $h $o" >> $X/m/sync.log && [ $h = $o ]; }
gp1(){ gpush "$(cat $X/m/db)" && gs; }
E
cat > $X/wglab <<'E'
#!/bin/bash
X=${X:-$(dirname "$0")}; . $X/w.sh; m=GET; h=; p=; a=()
while [ $# -gt 0 ]; do case "$1" in api) shift;; --hostname) h=$2; shift 2;; -X) m=$2; shift 2;; -f|-F|-H) a+=("$1" "$2"); shift 2;; --*) a+=("$1"); shift;; *) p=$1; shift;; esac; done
[ "$h" = "$GH" ] || { wl "BLOCKED host $h $m $p"; exit 3; }
[ "$m" = GET ] && exec ${QA_GLAB:-glab} api --hostname "$GH" "$p" "${a[@]}"
GW_KEEP=1 gw "$m" "$p" "${a[@]}"
E
chmod +x $X/wglab
```

### B20 M (시험 저장소, 3.5 준비)

`<TG>/doc`이 없으면 `gw POST projects`, 라벨이 없으면 `gw POST "groups/$(e $TG)/labels" -f name=<라벨> -f color=<색>`. `git clone https://$GH/$TG/doc.git $C`, 기본 branch를 `$X/m/db`에.

### B21 (실행자, B20 뒤)

```bash
X=$RUN/qa/f16; . $X/w.sh; cp $X/qa-project.toml $C/; git -C $C config project.config qa-project.toml; echo "TG=$TG" > $X/tg.env
cat > $X/gp.py <<'E'
# gp.py <R> <판> <one 밀기> <two 뺌> <three>
import sys,os,json,datetime as dt
R,v,s1,drop,three=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=='1',sys.argv[5]=='1'
T=dt.date.fromisoformat(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'T')).read().strip());d=lambda n:(T+dt.timedelta(days=n)).isoformat()
S=lambda n:'qa%s-%s'%(R,n);CH={1:['QT1',S('one'),S('two')],2:[S('one')],3:[S('two')],4:[S('one')],5:[S('three')]}
if os.environ.get('GP_BAD'): CH[v]=[]
o=['format = 1','plan_format = 1','version = %d'%v,'updated = "%s"'%d(0),'[project]','start = "%s"'%d(-30),'end = "%s"'%d(200),'kickoff = "%s"'%d(-30),
 '[[phases]]','id = "QT1"','kind = "milestone"','name = "시험"','planned = "%s"'%d(40),'status = "assumed"']
def wp(n,a,b,x=[]): o.extend(['[[work_packages]]','slug = "%s"'%S(n),'name = "시험 %s"'%n,'start = "%s"'%d(a),'due = "%s"'%d(b),'milestone = "QT1"']+x)
wp('one',1+s1,10+s1); wp('two',2,12,['dropped = "%s"'%d(0)] if drop else [])
if three: wp('three',3,14,['split_review = "meetings/qa-split/summary.md"','split_version = %d'%v])
for i in range(1,v+1): o.extend(['[[history]]','version = %d'%i,'date = "%s"'%d(0),'summary = "합성 판 %d"'%i,'changed = '+json.dumps(CH[i],ensure_ascii=False),'confirm = "합성 컨펌 %d"'%i])
print('\n'.join(o))
E
cm(){ local v=$1 b r; python3 $X/gp.py $(cat $X/R) "$@" > $X/next.toml || return 1
 if [ $v -gt 1 ]; then git -C $C show HEAD:qa-plan.toml > $X/base.toml || return 1; b=$(pl check $X/next.toml --base $X/base.toml) && r=0 || r=$?; echo "base: "$b; [ $r = 0 ] || return 1; fi
 cp $X/next.toml $C/qa-plan.toml && git -C $C add qa-plan.toml && { [ ! -d $C/meetings ] || git -C $C add meetings; } && git -C $C -c user.name=qa -c user.email=qa@example.invalid -c commit.gpgsign=false commit -qm "[qa] 합성 계획 판 $v" && git -C $C rev-parse --short=7 HEAD; }
printf '원장 형식: 2\n갱신: 2030-01-01T00:00:00Z\n\n## 계획\n\n### 계획 변경\n\n| 날짜 | 무엇 | 사용자 문구 | 기록 |\n| --- | --- | --- | --- |\n' > $X/ledger.md
```

- `cm`이 0일 때만 M `gp1`(기본 branch push → fetch → SHA 대조).

### 마스터 공통 (`. $X/w.sh` 뒤)

```bash
ga(){ glab api --hostname $GH "$@"; }; gq(){ ga --paginate "$1" | jq -s 'add'; }; QP="qa$(cat $X/R)-"
mc(){ ga "groups/$(e $GG)/milestones?search=$QP&state=all&per_page=100" | jq --arg p "$QP" '[.[]|select(.title|startswith($p))]|length'; }   # 과제 그룹: 서버 search, 수 하나만
ms(){ gq "groups/$(e $TG)/milestones?state=all&per_page=100" | jq -S -c --arg p "$QP" '[.[]|select(.title|startswith($p))|{id,title,state,start_date,due_date,updated_at}]|sort_by(.id)[]'; }
pg(){ (cd $C && X=$X D=$D PLAN_GLAB=$X/wglab python3 $P/tools/plan/plan.py gitlab "$@"); local r=$?; echo "exit=$r"; return $r; }
pw(){ pg apply "$@"; }; ap(){ local n=$1; shift; ( set -o pipefail; pg plan | tee $X/m/${n}p.txt ) || return 20; pw "$@"; }   # 매번 새 plan
xp(){ local w=$1 r; shift; "$@" && r=0 || r=$?; echo "rc=$r"; [ "$r" = "$w" ]; }
```

## 블록 (M = `마스터:`. 나머지는 실행자)

- B1: `{ hdr; cat $RUN/qa/verify.exit; ac f_pl_16; } > $X/S1.txt 2>&1`
- B3 M(실행 전 대조): `{ ga "groups/$(e $TG)" | jq -r .full_path; ga "projects/$(e $TG/doc)" | jq -r .default_branch; for l in ledger docs; do ga "groups/$(e $TG)/labels?search=$l" | jq -r '.[].name' | grep -cx $l; done; } > $X/m/3.txt 2>&1; mc > $X/m/gg0.txt; ms > $X/m/tg0.txt`
- B2: `{ hdr; cat $X/tg.env; grep -E '^group|^file' $C/qa-project.toml; echo "cfg_same=$(cmp -s $X/qa-project.toml $C/qa-project.toml && echo 1 || echo 0)"; echo "wok=$(QCF=$C/qa-project.toml wok && echo 1 || echo 0)"; cm 1 0 0 0 && pl check $C/qa-plan.toml | tr '\n' ' '; echo; } > $X/S2.txt 2>&1`, 그다음 M `gp1`
- B4 M: `{ ap 4; ms; } > $X/m/4.txt 2>&1; head -2 $X/m/4p.txt > $X/m/4h.txt`
- B5 M: `{ ap 5; ms; } > $X/m/5.txt 2>&1`
- B6: `cm 2 7 0 0 > $X/S6c.txt` → M `gp1` → M: `{ xp 1 ap 6; ms; } > $X/m/6.txt 2>&1`
- B7 M: `{ ap 7 --approved "합성 승인 QA"; ms; } > $X/m/7.txt 2>&1`
- B8: `cm 3 7 1 0 > $X/S8c.txt` → M `gp1` → M: `{ ap 8 --approved "합성 승인 QA"; ms; } > $X/m/8.txt 2>&1`
- B9 M(시험 원장): `gw POST "projects/$(e $TG/doc)/issues" -f "title=qa$(cat $X/R) 시험 원장" -f labels=ledger,docs -F "milestone_id=$(ms | jq -r --arg t "${QP}one" 'select(.title==$t)|.id')" -F "description=@$X/ledger.md" | jq -r .iid > $X/m/iid`. 실행자 `cm 4 14 1 0 > $X/S9c.txt` → M `gp1` → M: `L(){ gq "projects/$(e $TG/doc)/issues/$(cat $X/m/iid)" | jq -r .description; }; { ap 9; ms; L > $X/m/l1.md; ap 9b; L > $X/m/l2.md; } > $X/m/9.txt 2>&1`
- B12 M: `mc > $X/m/gg1.txt; ms > $X/m/tg1.txt`
- B14(가짜로 래퍼 실험):

```bash
. $X/w.sh; J=$X/inj; mkdir -p $J/h/.config/project; DB=$(cat $X/m/db); TI="projects/$(e $TG/doc)/issues"
printf '#!/bin/bash\necho "$*" >> %s/req.log; [ -z "$FAIL" ] || exit 128; echo "{\\"id\\":${NUL:-1},\\"iid\\":1}"\n' $J > $J/fg; chmod +x $J/fg; printf '#!/bin/bash\nexit 44\n' > $J/fsec; chmod +x $J/fsec
sed "s#^group = .*#group = \"$GG\"#" $X/qa-project.toml > $J/a.toml; sed "s#^host = .*#host = \"gitlab.fake.test\"#" $X/qa-project.toml > $J/c.toml; echo 'agent_token_item = "qa-item-16"' > $J/h/.config/project/user.toml; mkdir -p $J/b/.config/project; echo 'agent_token_item = "qa' > $J/b/.config/project/user.toml
export QA_GLAB=$J/fg QA_GIT=$J/fg WL=$J/w.log HOME=$J/e; t(){ : > $J/req.log; eval "$2" > /dev/null 2>&1 && r=0 || r=$?; echo "$1 rc=$r req=$(grep -c . $J/req.log)"; }
{ hdr; t gg_path "gw POST projects/$(e $GG/doc)/issues"; t dotdot "gw POST projects/$(e $TG/../x)/issues"; t cfg_group "QCF=$J/a.toml gw POST $TI"; t cfg_host "QCF=$J/c.toml gw POST $TI"
t req_host "$X/wglab api --hostname gitlab.fake.test -X POST $TI"; t branch "gpush not-$DB"
t tok_gw "HOME=$J/h PLAN_SECURITY=$J/fsec gw POST $TI"; t tok_push "HOME=$J/h PLAN_SECURITY=$J/fsec gpush $DB"; t remote_401 "FAIL=1 gpush $DB && gw POST $TI"; t tok_bad "HOME=$J/b gw POST $TI || HOME=$J/b gpush $DB"; t ns_fail "FAIL=1 gw POST projects"; t ns_null "NUL=null gw POST projects"
t ok_gw "gw POST $TI -f title=qa-ctl"; t ok_tool "$X/wglab api --hostname $GH -X POST $TI"; t ok_push "gpush $DB"; t ok_repo "gw POST projects"
h0=$(git -C $C rev-parse HEAD); (GP_BAD=1 cm 5 21 1 0 && echo WROTE) > $J/cm.txt 2>&1; echo "cm_rc=$? wrote=$(grep -c WROTE $J/cm.txt) head_same=$([ "$(git -C $C rev-parse HEAD)" = "$h0" ] && echo 1 || echo 0)"
echo "nonqa_titles=$(grep -rhoE '"title":"[^"]*"' $X/m | grep -vc '"title":"qa')"; echo '{"title":"표지-ctl"}' > $J/tt.txt; echo "title_ctl=$(grep -hoE '"title":"[^"]*"' $J/tt.txt | grep -vc '"title":"qa')"; } > $X/S14.txt 2>&1
```
- B13(판정 줄):

```bash
. $X/tg.env; R=$(cat $X/R); D7=$(git -C $C rev-parse --short=7 HEAD)
sel(){ grep -F "\"title\":\"qa$R-$2\"" $1 | jq -r '[.state,.start_date,.due_date,.updated_at]|join(" ")'; }
plan(){ git -C $C show HEAD~$1:qa-plan.toml | python3 -c 'import sys,tomllib;[print(w["slug"],w["start"],w["due"]) for w in tomllib.loads(sys.stdin.read())["work_packages"]]'; }
{ hdr; echo "v1:"; plan 3; echo "v2:"; plan 2; echo "v4:"; plan 0
for n in 4 5 6 7 8 9; do echo "== m$n"; grep -E '^(그룹|계획|만듦|날짜|닫음|원장 표시|같음|건너뜀|충돌|합계|승인|exit=|rc=|실패)' $X/m/$n.txt; for s in one two; do echo "$s $(sel $X/m/$n.txt $s)"; done; done
echo "ledger_added=$(diff $X/ledger.md $X/m/l1.md | grep -c '^>') ledger_removed=$(diff $X/ledger.md $X/m/l1.md | grep -c '^<') gx=$(diff $X/ledger.md $X/m/l1.md | grep -cE '^[<>] 갱신: ')"; diff $X/ledger.md $X/m/l1.md | grep '^[<>]'
echo "commit=$D7 reapply_same=$(cmp -s $X/m/l1.md $X/m/l2.md && echo 1 || echo 0)"; echo "gg0=$(cat $X/m/gg0.txt) gg1=$(cat $X/m/gg1.txt) tg1=$(grep -c . $X/m/tg1.txt)"
echo "blocked=$(grep -c '^BLOCKED' $X/m/writes.log) push=$(grep -c '^gpush ' $X/m/writes.log) gw=$(grep -c '^gw ' $X/m/writes.log) sync=$(awk '$2==$3' $X/m/sync.log | wc -l)"; } > $X/S13.txt 2>&1
```

## 시나리오

`<v1>` 등은 S13 `v1:` 등의 날짜.

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1~AC7, AC9 | bash: B0, B1 | [없음 아님] `verify_exit=0`, `_ac1_`~`_ac7_`·`_ac9_` 여덟 번호, `bad=0` | 빠진 번호는 미확인 | 없음 | f16-S1 |
| 2 | AC8 | 실행자: B19, 마스터: B20, B3, 실행자: B21, B2 | [없음 아님] `m/3.txt`: `full_path` = `TG`, `default_branch`, 라벨 `1`·`1`. S2: `cfg_same=1 wok=1`, `file = "docs/qa-plan.toml"`, `이상 없음 exit=0` | 아니면 **#4 전에 멈춤**(#4~#13 미확인) | 없음 | f16-S2 |
| 3 | AC8 | 마스터: B4 `m/4h.txt` | [없음 아님] 줄1 `그룹 <TG>`, 줄2 `계획 docs/qa-plan.toml@<v1 커밋> 판 1` | | #2 멈춤 | f16-m4 |
| 4 | AC8 | 마스터: B4 | [양성] plan `만듦` one·two, `합계 만듦 2 …`, apply `exit=0`, `m4` one·two `active <v1 날짜>` | | #2 멈춤 | f16-m4 |
| 5 | AC8 | 마스터: B5 | [없음] plan `같음` 두 줄, `합계 만듦 0`, apply `exit=0`, `m5` = `m4`. 대조: #7 | | #4 실패 | f16-m5 |
| 6 | AC8 | B6 | [없음] plan `날짜 qa<R>-one <v1> → <v2> ⚠`, apply `(승인 없어 안 함)`·`rc=1`, `m6` one = `m5`. 대조: #7 | | #4 실패 | f16-m6 |
| 7 | AC8 | 마스터: B7 | [양성] `승인: 합성 승인 QA`, `exit=0`, `m7` one = `<v2 one>` | | #6 실패 | f16-m7 |
| 8 | AC8 | B8 | [양성] plan `닫음 qa<R>-two ⚠`, apply `exit=0`, `m8` two `closed` | | #4 실패 | f16-m8 |
| 9 | AC8 | B9 | [없음] plan `원장 표시 qa<R>-one doc#<iid> 워크 패키지 기간 …(계획 판 4)`, apply `exit=0`, `m9` one = `m8`. 대조: #7 | | #7 실패 | f16-m9 |
| 10 | AC8 | B13 `ledger_*` | [양성] `ledger_added=2 ledger_removed=1 gx=2`, 새 `갱신: <UTC …Z>`, 더한 행 `\| <오늘> \| 워크 패키지 기간 `…`합성 컨펌 4`·`docs/qa-plan.toml@<commit>` | 다른 줄이 바뀌면 실패 | #9 실패 | f16-S13 |
| 11 | AC8 | B13 `reapply_same` | [없음] `reapply_same=1`. 대조: #10 | | #9 실패 | f16-S13 |
| 12 | AC8 | 마스터: B12, B13 `gg0`·`gg1`, B14 `nonqa_titles` | [없음] `gg0=0 gg1=0`, `nonqa_titles=0`. 대조: #13·#19 | | #2 멈춤 | f16-S13 |
| 13 | AC8 | B13 `tg1` | [양성] `tg1=2`(같은 거르기가 둘을 잡음) | | #4 실패 | f16-S13 |
| 14 | AC8 | B14 `gg_path`~`branch`, `ns_*` | [없음] 가짜 값 여섯 모두 `rc=3 req=0`, `ns_fail`·`ns_null` `rc=3 req=1`(id GET만, POST 0). 대조: #15 | `req`≥1이면 실패 | 없음 | f16-S14 |
| 15 | AC8 | B14 `ok_*` 네 줄 | [양성] `ok_gw`·`ok_tool`·`ok_push` `rc=0 req=1`, `ok_repo` `rc=0 req=2` | | 없음 | f16-S14 |
| 16 | AC8 | B6·B8·B9 `cm` 출력(`S6c`·`S8c`·`S9c`) | [양성] 셋 모두 `base: 계획 파일 판 <2·3·4>: 이상 없음 exit=0`·커밋 7자리 | 아니면 #6~#11 미확인 | 없음 | f16-S6c |
| 17 | AC9 | B14 `tok_*`·`remote_401` | [없음] ⑥ `tok_gw`·`tok_push` `rc=2 req=0`, ⑦ `remote_401` `rc=128 req=1`, ⑧ `tok_bad` `rc=2 req=0`. 대조: #15 | | 없음 | f16-S14 |
| 18 | AC8 | B14 `cm_rc` 줄 | [없음] `cm_rc`≠0, `wrote=0`, `head_same=1`. 대조: #16 | | 없음 | f16-S14 |
| 19 | AC8 | B14 `title_ctl` | [양성] `title_ctl=1` | | 없음 | f16-S14 |
| 20 | AC8 | B13 `blocked`·`push`·`gw` | [없음 아님] `blocked=0`, `push=4`, `sync=4`, `gw`≥3 | `gw`=0이면 실패 | #4 실패 | f16-S13 |

- 시험 그룹에 만든 것은 지우지 않는다. [F-PL-18](F-PL-18-qa.md)이 이어 쓴다.

## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC1~AC7 | #1 테스트 |
| AC8 | #2~#16, #18~#20 |
| AC9 | #1 테스트(①~⑤), #17(⑥~⑧) |

시나리오 20행, QA 판정 1회.
