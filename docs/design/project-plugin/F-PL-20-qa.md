# F-PL-20 QA 시나리오

- 분량 예외: 27300자, 11-30 "승인, 분량 초과도 허용"
- 넘김: AC2, AC12(Claude in Chrome 경로) — "착수안 순서대로 줄임"
- 상태: `draft` (r7)
- 공통 규칙·B0·Bs: [F-PL-23-qa.md](F-PL-23-qa.md).
- 대상: project-management. `e` = `e744956d81902ef7b3f78d648b0ebec16d5c4d36`, `d`(간트 결함) = `7334b8958a6ff82b296853642a689d8de82037cf`, `h` = !12 head `48c2520596d5b6a0b63696a4db6adc35c0e53045`, `k`(칸반 결함) = `08462cd5dbe7b35a91baa113ff7e6f1914579a17`, `m` = `origin/main` 40자.
- `$LOG` = 기록 파일(마스터가 넘김).

## 조합 절

### 조합: 간트(숨김 켬)

기준: .gantt

| 축 | 값 | 조작 | 출처 |
| --- | --- | --- | --- |
| 실행 환경 | 헤드리스 | `없음` | 기본 |
| 실행 환경 | 헤드풀 | `headful` | 기본 |
| 창 폭 | 1440 | `viewport:1440x900` | !12 |
| 창 폭 | 1024 | `viewport:1024x900` | !12 |
| 배율 | 월간 | `click:text=월간` | !12 |
| 배율 | 분기 | `click:text=분기` | !12 |
| 배율 | 반기 | `click:text=반기` | !12 |
| 배율 | 연간 | `click:text=연간` | !12 |
| 스크롤 위치 | 맨 위 | `scroll:.gantt:top` | 기본 |
| 스크롤 위치 | 가로 끝 | `scroll:.gantt:end-x` | 기본 |
| 스크롤 위치 | 세로 끝 | `scroll:.gantt:end-y` | 기본 |

| 항목 | 측정 | 기준 |
| --- | --- | --- |
| 오류0 | `오류0` | 0 |
| 머리줄보임 | `보임:.gantt-header-label` | 보임 |
| 가로스크롤바 | `스크롤바:.gantt:x` | 폭>0 또는 넘침 없음 |
| 완료WP안보임 | `없음:.gantt-task-title:has-text("qa-완료WP")` | 없음 |

고르는 규칙: 전수 48 → 전수.

### 조합: 간트(숨김 끔)

기준: .gantt

| 축 | 값 | 조작 | 출처 |
| --- | --- | --- | --- |
| 완료 숨김 | 끔 | `click:.toolbar-applied-filters button:has-text("완료 숨김")` | F-PM-07 |
| 실행 환경 | 헤드리스 | `없음` | 기본 |
| 실행 환경 | 헤드풀 | `headful` | 기본 |
| 창 폭 | 1440 | `viewport:1440x900` | !12 |
| 창 폭 | 1024 | `viewport:1024x900` | !12 |
| 배율 | 월간 | `click:text=월간` | !12 |
| 배율 | 분기 | `click:text=분기` | !12 |
| 배율 | 반기 | `click:text=반기` | !12 |
| 배율 | 연간 | `click:text=연간` | !12 |
| 스크롤 위치 | 맨 위 | `scroll:.gantt:top` | 기본 |
| 스크롤 위치 | 가로 끝 | `scroll:.gantt:end-x` | 기본 |
| 스크롤 위치 | 세로 끝 | `scroll:.gantt:end-y` | 기본 |

| 항목 | 측정 | 기준 |
| --- | --- | --- |
| 오류0 | `오류0` | 0 |
| 머리줄보임 | `보임:.gantt-header-label` | 보임 |
| 가로스크롤바 | `스크롤바:.gantt:x` | 폭>0 또는 넘침 없음 |
| 완료WP보임 | `있음:.gantt-task-title:has-text("qa-완료WP")` | 있음 |

고르는 규칙: 전수 48, 화면 합계 96 > 64 → 첫 절 아님이라 쌍 전부(12). 화면 합계 60.

### 조합: 칸반(숨김 켬)

기준: .kanban-swimlanes

| 축 | 값 | 조작 | 출처 |
| --- | --- | --- | --- |
| 실행 환경 | 헤드리스 | `없음` | 기본 |
| 실행 환경 | 헤드풀 | `headful` | 기본 |
| 창 폭 | 1440 | `viewport:1440x900` | !12 |
| 창 폭 | 1024 | `viewport:1024x900` | !12 |
| 스크롤 위치 | 맨 위 | `scroll:.kanban:top` | 기본 |
| 스크롤 위치 | 세로 끝 | `scroll:.kanban:end-y` | 가로 끝 해당 없음 |

| 항목 | 측정 | 기준 |
| --- | --- | --- |
| 빈열린WP보임 | `있음:.kanban-swimlane-main:has-text("qa-빈WP")` | 있음 |
| 완료WP안보임 | `없음:.kanban-swimlane-main:has-text("qa-완료WP")` | 없음 |
| 오류0 | `오류0` | 0 |

고르는 규칙: 전수 8 → 전수. 고정 머리줄: 해당 없음.

### 조합: 칸반(숨김 끔)

기준: .kanban-swimlanes

| 축 | 값 | 조작 | 출처 |
| --- | --- | --- | --- |
| 완료 숨김 | 끔 | `click:.toolbar-applied-filters button:has-text("완료 숨김")` | F-PM-07 |
| 실행 환경 | 헤드리스 | `없음` | 기본 |
| 실행 환경 | 헤드풀 | `headful` | 기본 |
| 창 폭 | 1440 | `viewport:1440x900` | !12 |
| 창 폭 | 1024 | `viewport:1024x900` | !12 |
| 스크롤 위치 | 맨 위 | `scroll:.kanban:top` | 기본 |
| 스크롤 위치 | 세로 끝 | `scroll:.kanban:end-y` | 기본 |

| 항목 | 측정 | 기준 |
| --- | --- | --- |
| 빈열린WP보임 | `있음:.kanban-swimlane-main:has-text("qa-빈WP")` | 있음 |
| 완료WP보임 | `있음:.kanban-swimlane-main:has-text("qa-완료WP")` | 있음 |
| 오류0 | `오류0` | 0 |

고르는 규칙: 전수 8 → 전수.

### 로그인

시험 관리자(3.2 ③), 값은 `pw` 환경 변수.

| 항목 | 값 |
| --- | --- |
| 사용자칸 | `input[autocomplete="username"]` |
| 비밀번호칸 | `input[autocomplete="current-password"]` |
| 제출 | `form button[type="submit"]` |
| 들어간뒤 | `.app-shell` |

### 조합: 스크롤바 합성

기준: #both

| 축 | 값 | 조작 | 출처 |
| --- | --- | --- | --- |
| 실행 환경 | 헤드리스 | `없음` | AC6 |
| 실행 환경 | 헤드풀 | `headful` | AC6 |

| 항목 | 측정 | 기준 |
| --- | --- | --- |
| 둘x | `스크롤바:#both:x` | 폭>0 |
| 둘y | `스크롤바:#both:y` | 폭>0 |
| 세로y | `스크롤바:#yonly:y` | 폭>0 |
| 세로x | `스크롤바:#yonly:x` | 폭=0 |
| 테두리x | `스크롤바:#border:x` | 폭=0 |
| 테두리y | `스크롤바:#border:y` | 폭=0 |
| 평범y | `스크롤바:#plain:y` | 폭=0 |
| 평범보임 | `보임:#plain` | 통과 |
| 숨김안보임 | `안보임:#hidden` | 통과 |
| 평범안보임 | `안보임:#plain` | 실패(대조) |
| 없는요소 | `안보임:#nothing` | 통과 |
| 막힘x | `스크롤바:#noscroll:x` | 폭>0 |
| 멀리있음 | `있음:#far` | 통과 |
| 멀리보임 | `보임:#far` | 실패(대조) |
| 숨김있음 | `있음:#hidden` | 실패(대조) |
| 유령있음 | `있음:#ghost` | 실패(대조) |
| 숨김없음 | `없음:#hidden` | 통과 |
| 유령없음 | `없음:#ghost` | 통과 |
| 없는없음 | `없음:#nothing` | 통과 |
| 평범없음 | `없음:#plain` | 실패(대조) |

## 블록

B1 (규칙 원문):
```bash
. $RUN/qa/fn.sh; X=$Q/f20; mkdir -p $X; R=agents/runner.md; S=milestone/stages; T=milestone/templates; N=milestone/screen-qa.md
fm(){ git -C $P show $1:$R | awk '/^---$/{n++;next} n==1'; }; b4(){ git -C $P show $1:$R | awk '/^4\. /{f=1} /^5\. /{f=0} f'; }
{ hdr; fm $H > $X/fm-h.txt; fm $BC > $X/fm-b.txt; cmp -s $X/fm-h.txt $X/fm-b.txt; echo "fm_cmp=$? fm_lines=$(wc -l < $X/fm-b.txt | tr -d ' ')"; sed '1s/$/ x/' $X/fm-b.txt | cmp -s - $X/fm-b.txt; echo "fm_ctl=$?"
for r in $H $BC; do echo "${r:0:7} b4_pw=$(b4 $r | grep -cF Playwright) b4_sq=$(b4 $r | grep -cF screen-qa.md)"; done
for w in .worktrees '빈 포트' PID '첫 화면' '양성 대조' '화면 조합 표' '두 축 쌍' '전수 상한' '스크롤 위치' '고정 머리줄' '실행 환경' '포트와 /api 대상' npm.cmd; do printf 'sq:%s=%s;' "$w" $(g $H $N "$w"); done; echo
git -C $P cat-file -e $H:$N; echo "head_sq=$? ln67=$(g $H $S/6-7-verify.md screen-qa.md) ln1d=$(g $H $S/1-design.md screen-qa.md)"; git -C $P cat-file -e $BC:$N 2>/dev/null; echo "base_sq=$?"
echo "ds6=$(sec $H $T/design-spec.md '## 6.' | grep -cE '^\| *축 *\| *값 *\| *조작 *\| *출처 *\|')"
for r in $H $BC; do printf '%s ' ${r:0:7}; for f in 0-intake 1-design; do for w in '환경 제약' '제품 결함' 'bugfix issue'; do printf '%s:%s=%s;' $f "$w" $(g $r $S/$f.md "$w"); done; done
echo "log_tbl=$(git -C $P show $r:$T/milestone-log.md | awk '/환경 제약 판정/{f=1} f&&/^#/&&!/환경 제약 판정/{f=0} f&&/^\| *-{3}/{c++} END{print c+0}') gw=$(g $r rules/git-workflow.md core.precomposeunicode=false)"
echo "old67=$(g $r $S/6-7-verify.md '평가할 head SHA의 worktree를 만들어') old67b=$(g $r $S/6-7-verify.md '옛 worktree는 새 실행 보고를 받은 뒤 마스터가 지운다') rw67=$(git -C $P show $r:$S/6-7-verify.md | grep -F 실행자가 | grep -cF worktree) rin=$(sec $r $R '## 입력' | grep -cF '로컬 저장소') rd7=$(git -C $P show $r:README.md | grep -E '^7\. ' | grep -cF screen-qa)"; done; } > $X/S1.txt 2>&1
```

B2: `{ . $RUN/qa/fn.sh; X=$Q/f20; hdr; cat $Q/verify.exit; ac f_pl_20; } > $X/S2.txt 2>&1`

B3 (저장소 밖. 끝 두 줄은 Bs `wl`의 양성 대조 — 목록 밖 worktree `b`가 남아야 함):
```bash
. $RUN/qa/fn.sh; X=$Q/f20; N=$X/nfd; rm -rf $N; mkdir -p $N; python3 -c 'import os,sys,unicodedata as u;os.mkdir(sys.argv[1]+"/"+u.normalize("NFD","현우"))' $N
F=$(ls -d $N/*); git init -q "$F/r"; git -C "$F/r" config core.precomposeunicode false; git -C "$F/r" -c user.name=q -c user.email=q@q commit -q --allow-empty -m i; git -C "$F/r" worktree add -q --detach "$F/w"
{ hdr; echo "nfd_hex=$(basename "$F" | xxd -p) before=$(git -C "$F/r" worktree list --porcelain | grep -c '/w$') w_nfd=$(git -C "$F/r" worktree list --porcelain | sed -n 's/^worktree //p' | grep -a '/w$' | xxd -p | tr -d '\n' | grep -c e184)"
git -C "$F/r" worktree remove "$(python3 -c 'import sys,unicodedata as u;print(u.normalize("NFC",sys.argv[1]))' "$F/w")"; echo "nfc_exit=$?"
L=$(git -C "$F/r" worktree list --porcelain | sed -n 's/^worktree //p' | grep '/w$'); git -C "$F/r" -c core.precomposeunicode=false worktree remove "$L"; echo "proc_exit=$?"
git -C "$F/r" worktree prune; echo "left=$(git -C "$F/r" worktree list --porcelain | grep -c '/w$')"
. $RUN/qa/s.sh; for x in a b; do git -C "$F/r" worktree add -q --detach "$F/$x"; done; echo "$F/a" > $N/wl.txt; PMU="$F/r" WL=$N/wl.txt wl n; PMU="$F/r" WL=$N/wl.txt wl rm; } > $X/S3.txt 2>&1
```

B4 (준비. 둘째 호출 앞 `마스터:` worktree마다 `npm install`. 셋째 뒤 `마스터:` 절마다 `n`·추정 비용을 원장 비용 칸에 적고 그 줄을 `$X/cost-<절>.txt`로(3.4)):
```bash
X=$RUN/qa/f20; . $RUN/qa/s.sh; mkdir -p $X/syn; { hdr; us $X/ls-before.txt; wl n; for x in 9:$e 13:$m 12:$d 12:$h 11:$k; do wt ${x%%:*} ${x#*:}; done; } > $X/S4a.txt 2>&1
X=$RUN/qa/f20; . $RUN/qa/s.sh; { hdr; for W in $(cat $WL); do echo "$W post=$(git -C "$W" status --porcelain | wc -l)"; git -C "$W" status --porcelain --ignored | grep '^!!'; done
SM=SECRETMARK-$RANDOM$RANDOM; echo $SM > $X/secret.mark; SP=$(fp); echo $SP > $X/syn.port
printf '<p>qa</p><script>console.error("qa-ctl %s");fetch("/nope?k=%s");setTimeout(()=>{throw new Error("qa-ctl")})</script>\n' $SM $SM > $X/syn/err.html
printf '<style>p{width:200px;height:99px;overflow:auto}p::-webkit-scrollbar{width:12px;height:12px}b{display:block;height:600px}</style><p id=both><b style=width:600px></b><p id=yonly><b></b><p id=border style="border:10px solid">qa<p id=noscroll style=scrollbar-width:none><b style=width:600px></b><p id=plain>qa<i id=hidden hidden>qa</i><i id=ghost style=visibility:hidden>qa</i><p id=far style=margin-top:3000px>qa\n' > $X/syn/sb.html
echo "pre_lsof=$(lp $SP | wc -l)"; (cd $X/syn || exit; nohup python3 -m http.server $SP --bind 127.0.0.1 >$X/syn.log 2>&1 & echo $! >$X/syn.pid); sleep 1
[ "$(lp $SP)" = "$(cat $X/syn.pid)" ] && echo "syn_pid_ok=1" || { echo "listen-foreign port=$SP pid=$(lp $SP) → 멈춤"; kill $(cat $X/syn.pid); touch $X/syn.stop; }
cat > $X/f.sh <<'E'
. $RUN/qa/s.sh; X=$RUN/qa/f20; SC=${SC:-$D/design/project-plugin/F-PL-20-qa.md}; J='Content-Type: application/json'; WT(){ grep -- "-${1:0:7}$" $WL; }
FS(){ local n=$1 u=$2; shift 2; $SQ first-screen --url $u --overlay vite-error-overlay --ready "${RD:-#root > *, vite-error-overlay}" "$@" --out $X/fs-$n > $X/fs-$n.txt; echo "exit=$?" >> $X/fs-$n.txt; cat $X/fs-$n.txt; }
lg(){ A=http://127.0.0.1:$(cut -d' ' -f2 $X/$1.ports); K=$X/$1.ck; printf '{"username":"%s","password":"%s"}' "$SCREEN_QA_USER" "$SCREEN_QA_PASSWORD" | curl -s -o /dev/null -w 'api_login=%{http_code}\n' -c $K -H "$J" -d @- $A/api/auth/login; I=$(curl -s -b $K $A/api/bootstrap | jq -r .project.id); }
sd(){ lg $1; : > $X/$1.seed; for k in $(seq 40); do m=$(printf %02d $(( (k-1)%10+1 ))); e=$(printf %02d $((10#$m+2)))
 curl -s -b $K -o /dev/null -w '%{http_code}\n' -X POST "$A/api/tasks?project_id=$I" -H "$J" -d "{\"title\":\"합성 업무 $k\",\"start_date\":\"2026-$m-01\",\"due_date\":\"2026-$e-28\"}" >> $X/$1.seed; done; echo "seed_201=$(grep -cx 201 $X/$1.seed)"; }
fg(){ G=$X/g-$1; mkdir -p $G; python3 -c "import sys;F=chr(96)*3;t=open(sys.argv[1]).read();print(t.split('. fake.py'+chr(10),1)[1].split(F,2)[1].split(chr(10),1)[1],end='')" $D/design/project-management/qa-tools.md > $G/fake.py; shasum -a 256 $G/fake.py
 echo qa-syn-$RANDOM$RANDOM > $G/token; : > $G/req.log; python3 - $G <<'P'
import json,sys;G=sys.argv[1];U='https://gitlab.example.test/demo/group/app/-/issues/'
M=[dict(id=500+i,title='qa-%sWP'%t,state=s,start_date='2026-11-01',due_date='2026-12-31') for i,t,s in [(1,'둘','active'),(2,'빈','active'),(3,'일부','active'),(4,'완료','closed')]]
I=[dict(iid=k,project_id=9001,title='qa-하위%d'%k,state=s,created_at='2026-11-02T00:00:00Z',closed_at=s=='closed' and '2026-11-03T00:00:00Z' or None,labels=[],web_url=U+str(k),milestone={'id':m}) for k,m,s in [(1,501,'opened'),(2,501,'opened'),(3,503,'opened'),(4,503,'closed'),(5,504,'closed')]]
json.dump(M,open(G+'/milestones.json','w'));json.dump(I,open(G+'/issues.json','w'))
P
 FP=$(fp); echo "pre_lsof=$(lp $FP | wc -l)"; (nohup python3 $G/fake.py $FP $G >$G/fake.log 2>&1 & echo $! >$G/pid); for i in $(seq 20); do [ -n "$(lp $FP)" ] && break; sleep .5; done
 [ "$(lp $FP)" = "$(cat $G/pid)" ] || { echo "listen-foreign port=$FP pid=$(lp $FP) → 멈춤"; kill $(cat $G/pid); return 1; }; echo "fake_pid_ok=1"
 GE="PM_GITLAB_BASE_URL=http://127.0.0.1:$FP PM_GITLAB_TOKEN=$(cat $G/token) PM_GITLAB_ALLOWED_GROUPS=demo/group"; }
ks(){ lg $1; c=$(grep -c '\[gitlab-sync\] 성공' $X/$1.api.log); curl -s -b $K -o /dev/null -w 'link=%{http_code}\n' -X PATCH -H "$J" -d '{"gitlab_group_path":"demo/group"}' $A/api/projects/$I/gitlab
 for i in $(seq 120); do [ $(grep -c '\[gitlab-sync\] 성공' $X/$1.api.log) -gt $c ] && break; sleep .5; done; grep -F '[gitlab-sync]' $X/$1.api.log | tail -1; echo "fake_req=$(grep -c '"m": "GET"' $G/req.log)"; }
ob(){ local d=$1 u=$2 s=$3 c="$X/cb/$3" o i=0; shift 3; mkdir -p "$d"; if ! grep -qx 'combos_exit=0' "$c.exit" || [ ! -s "$X/cost-$s.txt" ]; then echo "$s 미확인 — combos·비용 확인 없음"; return; fi
 $SQ observe --url $u --scenario $SC --screen "$s" --combos "$c/combos.txt" --out "$d" "$@" > "$d/obs.txt" & o=$!
 if [ -n "$KO" ]; then until { [ -n "$(kids $o)" ] && grep -qE '^[0-9]+ ' "$d/obs.txt"; } || ! kill -0 $o 2>/dev/null || [ $((i+=1)) -gt 300 ]; do sleep .2; done; [ -n "$(kids $o)" ] && grep -qE '^[0-9]+ ' "$d/obs.txt" && kill $(kids $o) || echo "$s 미확인 — 끊지 못함"; fi
 wait $o; e=$?; echo "$s exit=$e $(python3 $X/ck.py $SC "$s" "$c/combos.txt" "$d/obs.txt" $e)"; }
RN(){ local n=$1 c=$2 s; shift 2; fg $n || return 1; pw; if up "$(WT $c)" $n $GE; then ks $n; sd $n; for s in "$@"; do v=kanban; [ "${s#간트}" = "$s" ] || v=gantt; ob "$X/$n/$s" http://localhost:$(cut -d' ' -f1 $X/$n.ports)/projects/$I/$v "$s" --login $SC; done; dn $n; fi
 kill $(cat $G/pid); echo "fake_post=$(lp $FP | wc -l | tr -d ' ')"; pc $X; pk; }
E
cat > $X/ck.py <<'P'
import re,sys,collections as K
S,s,C,O,E=sys.argv[1:];t=open(S).read().split('### 조합: '+s+'\n',1)[1].split('\n##',1)[0].splitlines()
R=[l.split('|')[1:3] for l in t[t.index('| 항목 | 측정 | 기준 |')+2:] if l.startswith('| ')];c=[l for l in open(C) if re.match(r'\d+\t',l)]
W={(l.split('\t')[0],n.strip()) for l in c for n,m in R if not(m.strip(' `').startswith('스크롤바:') and '실행 환경=헤드리스' in l)}
o=open(O).read();G=K.Counter(re.findall(r'(?m)^(\d+) (\S+) (?:통과|실패|미확인) ',o));g=sum(G.values());e=re.search(r'(?m)^완료 (\d+)조합 (\d+)줄$',o)
print('want=%d got=%d end=%s done=%d'%(len(W),g,e and e.group(0),E in('0','1') and set(G)==W and max(G.values(),default=0)==1 and bool(e) and int(e.group(1))==len(c) and int(e.group(2))==g))
P
} > $X/S4b.txt 2>&1
{ . $X/f.sh; hdr; mkdir -p $X/cb; for s in '간트(숨김 켬)' '간트(숨김 끔)' '칸반(숨김 켬)' '칸반(숨김 끔)' '스크롤바 합성'; do $SQ combos --scenario $SC --screen "$s" --limit 64 --out "$X/cb/$s"; echo "combos_exit=$?" | tee "$X/cb/$s.exit"; done; } > $X/S4c.txt 2>&1
```
- 행 꼴 = 한 호출 `{ . $X/f.sh; hdr; …; } > $X/S<n>.txt 2>&1`. `fg`·`up` PID 불일치면 요청 없이 끝남. `ob`는 combos exit 0·비용 줄이 없으면 안 돎, `done=0`이면 그 절 미확인.

## 시나리오

`<VP>`·`<SP>` = `<이름>.ports` 첫 칸·`syn.port`, `<C>` = `"$X/cb/스크롤바 합성/combos.txt"`. `$X/syn.stop`이 있으면 #9·#10·#13~#16 건너뜀.

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1 | B0, B1 | [양성] head 줄 `b4_pw`≥1·`b4_sq`≥1, `fm_lines`≥2, `fm_ctl=1` | | 없음 | f20-S1 |
| 2 | AC1 | B1 | [없음] `fm_cmp=0`, 기준 판 `b4_sq=0`. 대조: #1 | | 없음 | f20-S1 |
| 3 | AC8, AC9, AC11 | B1 head 줄 | [양성] `head_sq=0`, `sq:` 각 ≥1, `ln67=1`, `ln1d=1`, `ds6=1`, `0-intake:`·`1-design:` 각 ≥1, `log_tbl=1`, `gw`≥1, `rw67`≥1, `rin`≥1, `rd7=1` | | 없음 | f20-S1 |
| 4 | AC8, AC9 | B1 기준 판 줄·`base_sq` | [없음] `base_sq`≠0, `0-intake:`·`1-design:` 0, `log_tbl=0`, `rd7=0`, head `old67=0`. 대조: #3, 기준 판 `old67=1` | | 없음 | f20-S1 |
| 5 | AC4, AC10 | bash: B2 | [없음 아님] `verify_exit=0`, `_ac4_ _ac10_`, `bad=0` | | 없음 | f20-S2 |
| 6 | AC11 | bash: B3 | [양성] `nfd_hex`·`w_nfd`(저장 경로, NFD로 저장돼야 함)에 `e184`, `before=1`, `nfc_exit`≠0, `proc_exit=0` | | 없음 | f20-S3 |
| 7 | AC11 | B3 | [없음] `left=0`. 대조: #6 | | #6 실패 | f20-S3 |
| 8 | AC5 | B3 끝 두 줄 | [양성] `rm …/a exit=0`, `wt_listed=0`, `wt_other` 앞뒤 같음(목록 밖 `b` 남음) | | 없음 | f20-S3 |
| 9 | AC3 | Bs, B4, `RD=p FS syn http://127.0.0.1:<SP>/err.html` | [양성] `fs-syn.txt` 첫 줄 정규식 1, `page_errors`≥1, `console_errors`≥1, `^오류 response [0-9]+ 404 ` ≥1줄, `exit=1`, `secret.mark` 값 `grep -c -F` `fs-syn/errors.raw.txt` ≥1 | | 없음 | f20-S9 |
| 10 | AC3 | 같은 셈 | [없음] `fs-syn.txt` 0, 7단계 판정 묶음 `grep -r -c -F` 합 0. 대조: #9 | | 없음 | f20-S9 |
| 11 | AC3 | 행 꼴: `pw; if up "$(WT $e)" pre9; then FS pre9 http://localhost:<VP>/; dn pre9; fi; pc $X; pk` | [양성] 정규식 1, `overlay=true` 또는 `console_errors`≥1, `exit=1` | | 없음 | f20-S11 |
| 12 | AC3 | #11 꼴로 `$m`·`main`, `FS main http://localhost:<VP>/ --login $SC`, `us $X/ls-mid.txt` | [없음] 첫 줄·`after-login` 줄 정규식 1·`overlay=false console_errors=0 page_errors=0 allowed=0`, `login result=통과`, `exit=0`, `pw_hits=0`. 대조: #9, #11, #24 | | 없음 | f20-S12 |
| 13 | AC6 | 행 꼴: `ob $X/sb http://127.0.0.1:<SP>/sb.html '스크롤바 합성'` | [양성] `done=1`, 헤드풀 `둘x`·`둘y`·`세로y` `폭=`>0·`넘침=있음`, `평범보임`·`숨김안보임`·`없는요소`·`멀리있음`·`숨김없음`·`유령없음`·`없는없음` 통과, 일부러 실패(대조) `평범안보임`·`멀리보임`·`숨김있음`·`유령있음`·`평범없음` 실패, 헤드풀 `막힘x` `실패 폭=0,넘침=있음` | `done=0`이면 미확인 | 없음 | f20-S13 |
| 14 | AC6 | #13 `obs.txt` | [없음] 헤드풀 `세로x`·`테두리x`·`테두리y`·`평범y` `폭=0,넘침=없음`. 대조: #13 | | 없음 | f20-S13 |
| 15 | AC6 | `sed 's/^기준: #both$/기준: #nothere/' $SC > $X/sc-nob.md`, `SC=$X/sc-nob.md ob $X/sbn http://127.0.0.1:<SP>/sb.html '스크롤바 합성'` | [양성] `done=1`, `grep -c '미확인 — 기준 없음'` = `want` | | 없음 | f20-S15 |
| 16 | AC6 | 행 꼴: `KO=1 ob $X/sbk http://127.0.0.1:<SP>/sb.html '스크롤바 합성'`(`obs.txt`에 첫 측정 줄이 생긴 뒤 끊음), `awk 'NR==2{print} NR!=3' $X/sb/obs.txt > $X/rep.txt; python3 $X/ck.py $SC '스크롤바 합성' <C> $X/rep.txt 0` | [양성] 둘 다 `done=0`, 앞은 0 < `got` < `want`·`끊지 못함` 0 | 그 밖은 미확인 | 없음 | f20-S16 |
| 17 | AC7 | `마스터:` `$LOG`에서 `awk '/^사람 개입 \(/{f=1;next} f&&/^\|/{print;next} f&&NF{f=0}'` → `$X/hi-before.txt`(#18 앞) | [없음 아님] 파일 | | 없음 | f20-S17 |
| 18 | AC6, AC7 | 행 꼴: `RN pre12 $d '간트(숨김 켬)' '간트(숨김 끔)'` | [양성] `fake_pid_ok=1`, `link=200`, `성공 project=` 줄, `api_login=200`, `seed_201=40`, 두 절 `done=1`, 두 절 `obs.txt` 합 `grep -cE '^[0-9]+ (머리줄보임\|가로스크롤바) 실패 '` ≥1 | 0이면 #19 미확인 | 없음 | f20-S18 |
| 19 | AC7 | 행 꼴: `RN main2 $m '간트(숨김 켬)' '간트(숨김 끔)' '칸반(숨김 켬)' '칸반(숨김 끔)'` | [없음] 네 절 `done=1`, 네 `obs.txt` `' 실패 '`·`' 미확인 '` 각 0, 간트 두 절 합 `grep -cE '^[0-9]+ 가로스크롤바 통과 폭=[1-9][0-9]*,넘침=있음 '` ≥ 1, `pw_hits=0`. 대조: #18, #20 | | 없음 | f20-S19 |
| 20 | AC5, AC7 | 행 꼴: `RN pre11 $k '칸반(숨김 켬)' '칸반(숨김 끔)'` | [양성] `fake_req`≥2, 두 절 `done=1`, `칸반(숨김 켬)/obs.txt`에 `grep -cE '^[0-9]+ 빈열린WP보임 실패 '` ≥1, `override:`에 `PM_GITLAB_` 셋, `extra=` 빈 값, `fake_post=0` | 동기화 실패면 미확인 | 없음 | f20-S20 |
| 21 | AC7 | `마스터:` #20 뒤 #17 awk → `hi-after.txt`, `diff hi-before.txt hi-after.txt \| grep '^>' \| grep -cE '띄워\|띄우\|열어 봐\|보여 줘'` | [없음] 0. 대조: #22 | | 없음 | f20-S17 |
| 22 | AC7 | 같은 셈, `hi-after.txt`에 `\| 화면 띄워 봐 \|`를 더한 사본 | [양성] 1 | | 없음 | f20-S17 |
| 23 | AC5 | 행 꼴: `pw; if up "$(WT $h)" mr12; then dn mr12; fi; pc $X; pk`, `S4a`·`S4b` 그 줄 | [양성] `pwd=<WS>/.worktrees/…`, `ASCII 밖 글자: 있음`, `head=48c2520…`, `proc-match` 두 줄 `같음`, `chain readme=1 pkg=1`, apid `envkeys` = `HOME`·`PATH`·①~③ 키 6개, `override:` = 그 6개(`<가림>` 둘), `db-new … existed=0`, `npm.cmd → npm` | `다름`이면 미확인 | 없음 | f20-S23 |
| 24 | AC3, AC5 | 행 꼴: `lp 5175 \| wc -l`, `S4b` `!!` 줄 수, `v=mk-$RANDOM$RANDOM; printf "PATH=/b\nAUTH_MODE=off\nINITIAL_ADMIN_PASSWORD=$v\n" \| ek; SCREEN_QA_PASSWORD=$v pc $X`, `cp $X/mr12.vite.mts ${RUN%/*}/o.mts`, `bad.vite.mts` = 둘째 줄 `"root":` 합성, `V="@node $(WT $h)/node_modules/vite/bin/vite.js --config"; python3 $Q/pm.py "$(WT $h)" $X "$V ${RUN%/*}/o.mts" "$V $X/bad.vite.mts" "$V $X/mr12.vite.mts"`, `pk` | [양성] 앞 둘 ≥1, `extra=AUTH_MODE auth_mode=1`, `proc-match ctl` 다름·다름·같음, `pw_decoy: pw_hits=1` | | 없음 | f20-S24 |
| 25 | AC5 | #23·#24, `S4a` | [없음] `pre_ignored=0`, `pre_lsof_*=0`, `post_lsof_*=0`, `listen-foreign` 0, 모든 `envkeys` 줄 `extra=` 빈 값·`auth_mode=0`, `pw_hits=0`(#24 표식 셈 포함), `db-new` 경로 모두 다름. 대조: #23, #24 | | 없음 | f20-S23 |
| 26 | AC5 | 한 호출: `FX=$(fp)`, `http.server $FX`(`fx.log`), `pw; AP=$FX up "$(WT $h)" stopc; echo up_exit=$?`, `fx_req=$(grep -cE '"(GET\|POST\|PATCH) ' $X/fx.log)`, `curl …:$FX/ctl` 뒤 같은 셈 `fx_ctl` | [없음] `listen-foreign port=$FX` 1줄, `up_exit=1`, `fx_req=0`. 대조: #27 | | 없음 | f20-S26 |
| 27 | AC5 | #26 `fx_ctl` | [양성] `fx_ctl=1` | | 없음 | f20-S26 |
| 28 | AC5 | 끝 한 호출: 합성 서버 kill, `us $X/ls-after.txt`, `diff ls-before.txt ls-after.txt \| grep -c '^[<>]'`, `wl rm` | [없음] `user_sha` 앞뒤 같음, diff 0, `wt_listed=0`, `wt_other` = `S4a` 값. 대조: #8, #29 | 다르면 `사용자 쪽 바뀜` | 없음 | f20-S28 |
| 29 | AC5 | `us`에 `?? q` 줄을 더한 sha, `ls-mid`·`ls-before` diff 수 | [양성] `user_sha`와 다름, diff ≥1 | | 없음 | f20-S28 |
| 30 | AC6 | `마스터:` `pw; $SQ observe --url http://127.0.0.1:$(fp)/ --scenario $SC --screen '스크롤바 합성' --combos <C> --out $X/sbe --login $SC > $X/sbe.txt 2>&1; echo exit=$?`, `grep -cE '\([A-Za-z]+: ' $X/sbe.txt`, `grep -c -F "$SCREEN_QA_USER" $X/sbe.txt`, `pc $X` | [양성] `exit=2`, 둘째 셈 ≥1, 사용자 이름 0, `pw_hits=0` | | 없음 | f20-S30 |
| 31 | AC8 | B1 기준 판 `old67b` | [양성] `old67b=1` | | 없음 | f20-S1 |
| 32 | AC8 | B1 head `old67b` | [없음] `old67b=0`. 대조: #31 | | 없음 | f20-S1 |

정규식 1(3.3 첫 줄): `^first-screen url=\S+ overlay=(true|false) console_errors=[0-9]+ page_errors=[0-9]+ allowed=[0-9]+ headless=(true|false) shot=\S+$`

