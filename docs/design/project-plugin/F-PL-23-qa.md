# F-PL-23 QA 시나리오

- 넘김: AC1~AC9 — "착수안 순서대로 줄임"
- 상태: `draft` (r6: 재확인 r3 — `ek` 이름만 파이프, `pm.py` 따옴표 키. r5: 재확인 r2 반영 — prune 없앰, `env -i`·`ek`, `pm.py` `--config` 규칙, hdr 순서, B3 mkdir. r4: AC12만 남김. r3: 리뷰 r1 반영 — 공통 Bs `wl`·멈춤·새 DB·`proc-match`·`pk`, 머리 규칙. r2: AC12 분량, 공통 Bs)
- 작성: 2026-11-30, QA 역할(1단계 작성). 입력: [F-PL-23.md](F-PL-23.md) 2~4절, 착수안 묶음 D. AC 문장 원본은 명세 4절(AC10·AC11은 기각으로 지움). 상한 15,000자.
- 외부 도구 출력 줄: `stage_read.py` 출력 줄 `[stage-read] <이름>: <n>자 / 상한 <n>`(B3 `ov`가 읽음). 테스트 결과 줄은 [F-PL-14-qa.md](F-PL-14-qa.md) 머리.
- 아래 "공통 규칙"·B0·Bs는 이 워크 패키지 네 기능(F-PL-20~23) QA 시나리오가 함께 쓴다(분량은 쓰는 기능에 더함, 공통 규칙 끝 줄).

## 공통 규칙 (F-PL-20~23 QA 시나리오가 따름)

- 변수(마스터가 넘김): `$P` project 판정 head worktree, `$H` 그 40자, `$D` 문서 저장소 첫 문서 branch worktree, `$RUN` 실행 폴더. `BC=c6dcf0a`. `WS` = `$D`의 상위(workspace), `PMU=$WS/project-management`(**사용자 폴더**: `git -C $PMU`로 `status --porcelain`·`rev-parse`·`worktree add/list/remove/prune`만. 예외 둘 — `마스터:` `fetch`, F-PL-21 시험 branch 하나의 `worktree add -b`와 끝의 `branch -D`. 그 안에서 다른 명령을 돌리지 않음).
- **셸:** 명령 칸은 모두 `bash`(`LC_ALL=en_US.UTF-8`). 한 행(또는 블록 B<n>) = bash 호출 한 번, 출력은 `. fn.sh`(또는 `s.sh`)를 읽은 **뒤** `{ hdr; …; } > $X/S<n>.txt 2>&1`(`X=$RUN/qa/f<번호>`, 띄우는 행도 같음). 실패한 시도는 `S<n>.txt.try<k>`. `S<n>.txt` 줄1~3이 `HEAD=$H`·`STATUS_LINES=0`·`BASE=c6dcf0a`(project 판정 head 기준)가 아니면 그 행 미확인. 도구 출력의 첫 줄 정규식은 도구 출력 파일(`fs-<이름>.txt` 등)의 첫 줄에 건다.
- **셈:** `g <판> <파일> <글자>` = 그 판 파일의 일치 줄 수. "0" 기대 행은 표의 `대조` 행이 같은 함수로 양성을 잡아야 잰 것.
- **테스트 행:** `ac <접두>` = `[verify] project` 출력에서 `... ok`로 끝난 `test_<접두>_ac<n>_` 번호와 `bad`(FAIL·ERROR·skipped 등 줄 수).
- **diff:** 이 시나리오들은 `git diff` 출력을 세지 않는다(절·블록을 잘라 `cmp`). GitLab MR diff(F-PL-21)는 항목마다 `new_path`로 세고, 새 파일(`new_file`)·지운 파일(`deleted_file`, 이때 `old_path`)도 한 항목이다.
- GitLab 읽기·쓰기, `npm install`(패키지 색인), `fetch`는 `마스터:`. 판정자 묶음은 [격리 호출](../../../council/isolation.md) 표("7단계 QA 판정" 행과 공통 행). Draft 해제 뒤에야 재는 단계는 없다.
- **분량:** 공통 규칙·B0·Bs 글자는 그것을 쓰는 기능 분량에 더한다(F-PL-20·21은 셋 다, F-PL-22·23은 공통 규칙·B0).

B0 (기능 공통, 한 번):
```bash
export LC_ALL=en_US.UTF-8 BC=c6dcf0a; WS=$(cd $D/.. && pwd -P); Q=$RUN/qa; mkdir -p $Q
hdr(){ echo "HEAD=$(git -C $P rev-parse HEAD)"; echo "STATUS_LINES=$(git -C $P status --porcelain | wc -l | tr -d ' ')"; echo "BASE=$BC"; }
g(){ git -C $P show $1:$2 | grep -c -F -e "$3"; }
sec(){ git -C $P show $1:$2 | awk -v h="$3" 'index($0,h)==1{f=1;next} /^## /{f=0} f'; }
V=$(python3 -c 'import tomllib,sys;print(tomllib.load(open(sys.argv[1],"rb"))["verify"]["project"])' $D/project.toml)
(cd $P && bash -c "$V") > $Q/verify.txt 2>&1; echo verify_exit=$? > $Q/verify.exit
ac(){ grep -E "^test_$1_ac[0-9]+_[A-Za-z0-9_]* \(.*\) \.\.\. ok$" $Q/verify.txt | grep -oE "_ac[0-9]+_" | sort -u | tr '\n' ' '; echo; echo "bad=$(grep -cE "^test_$1_ac[0-9]+_.* \.\.\. (FAIL|ERROR|skipped|expected failure|unexpected success)" $Q/verify.txt)"; }
declare -f hdr g sec ac > $Q/fn.sh; echo "export BC=$BC WS=$WS Q=$Q" >> $Q/fn.sh   # 뒤 블록은 첫 줄 `. $RUN/qa/fn.sh`
```

Bs (`$RUN/qa/s.sh`·`$Q/pm.py`, F-PL-20·21이 씀. [F-PL-20](F-PL-20.md) 3.2 명령을 `env -i`(PATH·HOME) 위 허용 넷 ①~④(④ = 셋째 인자부터 `PM_GITLAB_*`)로 띄우고, `envkeys`·`extra=`·`auth_mode=`·`override:`·`proc-match`는 `ps`에서 뽑음, `ek`는 이름만 파이프로 — 값은 파일에 안 씀):
```bash
. $RUN/qa/fn.sh; cat > $Q/pm.py <<'P'
import json,os,re,subprocess as s,sys
W,X=sys.argv[1:3];d=open(W+'/scripts/dev.mjs').read();v=os.path.join(W,'node_modules/vite/bin/vite.js');R=os.path.realpath
E=[[v if a=='viteCli' else a.strip("'\"") for a in re.split(r',\s*',m.strip())] for m in re.findall(r'spawn\(process\.execPath,\s*\[([^\]]*)\]',d)]
print('chain readme=%d pkg=%d'%(open(W+'/README.md').read().count('npm.cmd run dev'),'scripts/dev.mjs' in json.load(open(W+'/package.json'))['scripts']['dev']))
def ok(c):
 try:k=set(re.findall(r'(?<![\w/])["\']?([A-Za-z_]\w*)["\']?\s*:',open(c).read().split('\n',1)[1]))
 except (OSError,IndexError):return 0
 return R(c).startswith(R(X)+'/') and k<={'server','port','strictPort','proxy','http'}
for p in sys.argv[3:]:
 a=p[1:].split() if p[0]=='@' else s.run(['ps','-o','args=','-p',p],capture_output=True,text=True).stdout.split();b=a[1:]
 if b[-2:-1]==['--config']:b=b[:-2] if ok(b[-1]) else b
 print('proc-match',p if p[0]!='@' else 'ctl','같음' if b in E else '다름',' '.join(a))
P
cat > $RUN/qa/s.sh <<'E'
. $RUN/qa/fn.sh; X=${X:-$Q/f20}; WL=$X/worktrees.txt; PMU=$WS/project-management; SQ="python3 $P/tools/screen-qa/screen_qa.py"
fp(){ python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])'; }
us(){ echo "user_sha=$(git -C $PMU status --porcelain | shasum -a 256 | cut -c1-16)"; lsof -nP -iTCP -sTCP:LISTEN | awk 'NR>1{print $2,$9}' | sort -u > $1; }
wt(){ W=$WS/.worktrees/project-management$1-${2:0:7}; git -C $PMU worktree add -q --detach "$W" $2 && echo "$W" >> $WL; echo "wt=$W head=$(git -C "$W" rev-parse HEAD) pre_ignored=$(git -C "$W" status --porcelain --ignored | wc -l | tr -d ' ')"; }
wl(){ python3 - "$PMU" "$WL" $1 <<'P'
import subprocess as s,sys,unicodedata as u
r,f,m=sys.argv[1:];n=lambda x:u.normalize('NFC',x)
try:L={n(l.strip()) for l in open(f) if l.strip()}
except OSError:L=set()
g=lambda:[l[9:] for l in s.run(['git','-C',r,'worktree','list','--porcelain'],capture_output=True,text=True).stdout.splitlines() if l.startswith('worktree ')]
if m=='rm':
 for x in g():
  if n(x) in L:print('rm',x,'exit=%d'%s.run(['git','-C',r,'-c','core.precomposeunicode=false','worktree','remove',x]).returncode)
a=g();print('wt_listed=%d wt_other=%d'%(sum(n(x) in L for x in a),sum(n(x) not in L for x in a)))
P
}
kids(){ ps -A -o pid=,ppid= | awk -v p=$1 '$2==p{print $1}'; }
lp(){ lsof -nP -iTCP:$1 -sTCP:LISTEN -t; }
ek(){ local k; k=$(grep -E '^[A-Za-z_][A-Za-z0-9_]*=' | cut -d= -f1 | sort -u); echo "envkeys: $(echo $k)"; echo "extra=$(echo "$k" | grep -vE '^(PATH|HOME|PORT|ALLOWED_ORIGINS|INITIAL_ADMIN_(NAME|USERNAME|PASSWORD)|PROJECT_MANAGER_DB|PM_GITLAB_(BASE_URL|TOKEN|ALLOWED_GROUPS))$' | paste -sd, -) auth_mode=$(echo "$k" | grep -cx AUTH_MODE)"; }
up(){ local W=$1 n=$2 VP=${VP:-$(fp)} AP=${AP:-$(fp)} DB=$X/$2-$(date +%s)-$RANDOM.db p c l k=0; shift 2; echo "$VP $AP" > $X/$n.ports
 echo "pwd=$(cd "$W" && pwd -P)"; (cd "$W" && pwd -P) | LC_ALL=C grep -q '[^ -~]' && echo 'ASCII 밖 글자: 있음' || echo 'ASCII 밖 글자: 없음'
 for p in $VP $AP; do c=$(lp $p | wc -l | tr -d ' '); echo "pre_lsof_$p=$c"; [ $c = 0 ] || { echo "listen-foreign port=$p pid=$(lp $p | head -1) → 멈춤"; return 1; }; done
 test -e $DB && c=1 || c=0; echo "db-new path=$DB existed=$c"; echo 'npm.cmd → npm'; O="http://localhost:$VP,http://127.0.0.1:$VP"
 printf "import b from '%s/vite.config.ts'\nexport default {...b,server:{...b.server,port:$VP,strictPort:true,proxy:{'/api':'http://127.0.0.1:$AP'}}}\n" "$W" > $X/$n.vite.mts
 (cd "$W" || exit; nohup env -i PATH="$PATH" HOME="$HOME" "$@" PORT=$AP ALLOWED_ORIGINS=$O INITIAL_ADMIN_NAME=QA INITIAL_ADMIN_USERNAME="$SCREEN_QA_USER" INITIAL_ADMIN_PASSWORD="$SCREEN_QA_PASSWORD" PROJECT_MANAGER_DB=$DB node --disable-warning=ExperimentalWarning --watch server/index.mjs >$X/$n.api.log 2>&1 & echo $! >$X/$n.apid)
 (cd "$W" || exit; nohup env -i PATH="$PATH" HOME="$HOME" node "$W/node_modules/vite/bin/vite.js" --config $X/$n.vite.mts >$X/$n.vite.log 2>&1 & echo $! >$X/$n.vpid)
 for i in $(seq 60); do [ -n "$(lp $VP)" ] && [ -n "$(lp $AP)" ] && break; sleep .5; done
 L=$({ cat $X/$n.vpid $X/$n.apid; kids $(cat $X/$n.vpid); kids $(cat $X/$n.apid); })
 for p in $VP $AP; do echo "listen_$p=$(echo $(lp $p))"; [ -n "$(lp $p)" ] || { echo "not-listening port=$p"; k=1; }; for l in $(lp $p); do echo "$L" | grep -qx $l || { echo "listen-foreign port=$p pid=$l → 멈춤"; k=1; }; done; done
 [ $k = 0 ] || { dn $n; return 1; }
 for p in $(cat $X/$n.apid $X/$n.vpid); do printf '%s ' $p; ps eww -o command= -p $p | tr ' ' '\n' | ek; done
 echo "override: $(ps eww -o command= -p $(cat $X/$n.apid) | tr ' ' '\n' | grep -E '^[A-Za-z_][A-Za-z0-9_]*=' | grep -vE '^(PATH|HOME)=' | awk -F= '$1~/^INITIAL_ADMIN_(USERNAME|PASSWORD)$/{$0=$1"=<가림>"}1' | tr '\n' ' ')vite=port:$VP,/api:$AP"
 python3 $Q/pm.py "$W" $X $(cat $X/$n.apid $X/$n.vpid); }
dn(){ local f p; for f in vpid apid; do p=$(cat $X/$1.$f); kill $(kids $p) $p 2>/dev/null; done; rm -f $X/$1.ck; sleep 2; for p in $(cat $X/$1.ports); do echo "post_lsof_$p=$(lp $p | wc -l | tr -d ' ')"; done; }
pw(){ export SCREEN_QA_USER=qa$(python3 -c 'import secrets;print(secrets.token_hex(4))') SCREEN_QA_PASSWORD=$(python3 -c 'import secrets;print(secrets.token_urlsafe(18))'); }
pc(){ [ -d "$1" ] || { echo "pw_dir_missing"; return; }; echo "pw_hits=$(grep -r -c -F -- "$SCREEN_QA_PASSWORD" "$1" | awk -F: '{s+=$NF} END{print s+0}')"; }
pk(){ local d=$X/pwctl v=decoy-$RANDOM$RANDOM; mkdir -p $d; echo "$v" > $d/a; echo "pw_decoy: $(SCREEN_QA_PASSWORD=$v pc $d)"; }
E
```
- 내리는 것은 띄운 PID와 자식만. `up` 멈춤(`listen-foreign`·`not-listening`)은 exit 1, 그 포트 요청 없음. `wl rm`은 목록 경로만 `remove`(NFC 대조, `--force`·저장소 전체 `prune` 없음, admin은 `remove`가 지움).

## 블록

B3 (분량, AC12. F-PL-20 AC8·F-PL-21 AC1의 분량 줄도 이것):
```bash
. $RUN/qa/fn.sh; X=$Q/f23; mkdir -p $X; ov(){ grep -E '^\[stage-read\] (마스터 |역할 |늘 읽힘)' | grep -oE '[0-9]+자 / 상한 [0-9]+' | awk '{sub(/자/,"",$1); if($1+0>$4+0)o++} END{print "lines="NR" over="o+0}'; }
{ hdr; (cd $P && python3 harness/checks/stage_read.py --root . > $X/sr-head.txt 2>&1; echo "sr_head=$?"); ov < $X/sr-head.txt; echo "fail=$(grep -c '결과: 실패' $X/sr-head.txt)"
git -C $P worktree add -q --detach $X/base $BC && (cd $X/base && python3 harness/checks/stage_read.py --root . > $X/sr-base.txt 2>&1; echo "sr_base=$?"); git -C $P worktree remove --force $X/base
echo "inc=$(git -C $P grep -n -E '^함께 읽음.*(screen-qa|short-path)\.md' $H -- milestone council skills | wc -l | tr -d ' ')"
echo "ctl_over=$(printf '[stage-read] 마스터 0: 30058자 / 상한 30000\n' | ov) ctl_inc=$(printf '함께 읽음: [s](screen-qa.md)\n' | grep -cE '^함께 읽음.*(screen-qa|short-path)\.md')"; } > $X/S3.txt 2>&1
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC12 | bash: B3 | [없음] `sr_head=0`, `lines`≥14·`over=0`, `fail=0`. 대조: #2 | `sr_head=1`이면 `sr-head.txt`의 넘친 줄을 결함 증거로 | 없음 | f23-S3 |
| 2 | AC12 | B3 `ctl_over`·`ctl_inc` | [양성] `ctl_over`의 `over=1`, `ctl_inc=1`(같은 `ov`·grep이 넘침·`함께 읽음` 줄을 잡음) | 하나라도 아니면 #1·#3 미확인 | 없음 | f23-S3 |
| 3 | AC12 | B3 `inc` | [없음] `inc=0`(`screen-qa.md`·`short-path.md`가 어떤 `함께 읽음` 줄에도 없음). 대조: #2 | | 없음 | f23-S3 |
| 4 | AC12 | B3 `sr_base` | [없음 아님] 출발점 기록만(작성 때 `1`, 마스터 0 30,058 > 30,000). 판정에 쓰지 않음 | | 없음 | f23-S3 |

## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC12 | #1~#4 |

AC1~AC9는 넘김, AC10·AC11은 명세에서 기각. 시나리오 4행, QA 판정 1회.
