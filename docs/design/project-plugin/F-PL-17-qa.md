# F-PL-17 QA 시나리오

- 상태: `draft` (r7: 6단계 — 가짜 glab curl `--noproxy`(합성 `http_proxy`를 타서 무효였음), r6, r4: 프록시 `ProxyHandler({})`·합성 `http_proxy` 대조. r3: 연결 행 있으면 PATCH 안 함(101은 계획 마일스톤으로 미리 이음), 요청 수는 기록 프록시, 누출은 실행 중 생긴 파일만 + 같은 범위 양성, guest 계정, AC11. r2: `--login-user`, AC9·AC10)
- 작성: 2026-11-28, QA 역할(1단계 작성). 입력: [F-PL-17.md](F-PL-17.md) 2~5·7절, 설계 `1fba9f2`. AC 문장 원본은 명세 5절. 상한 15,000자.
- 공통 규칙·준비 B0는 [F-PL-14-qa.md](F-PL-14-qa.md) "공통 규칙"을 따른다. `X=$RUN/qa/f17`.
- **PM은 작업 PC에서 직접 띄운 fork `e744956`(`127.0.0.1`)만**(사용자 지시 3.6). 공용 PM `192.168.25.46`에는 읽기·쓰기 모두 하지 않는다(#8). GitLab은 가짜 GitLab(데이터 K)만 쓰고 실제 GitLab 요청은 없다. 비밀번호는 합성 `pm-test-password-0001`(틀린 값 `pm-test-password-0002`), 키체인 항목 `qa-pm-login-17`은 실행자가 만들고 끝에 지운다.
- PM 준비는 [QA 도구](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/design/project-management/qa-tools.md) 1절(`<N>`=7, 채움 0, `/tmp/pm-qa-07`, `HEAD=e744956`)과 [F-PM-04](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/design/project-management/F-PM-04.md) 6.1 K 도구(`kinit`·`kv`·`wl`)를 그대로 쓴다. `node_modules`가 없으면 `마스터:` `npm ci`.
- 외부 도구 출력 줄(`.work_package_links` JSON)은 명세 2절. 테스트 결과 줄은 F-PL-14-qa.md 머리.

## 준비 B30 (bash, 실행자, B0 다음)

- 도구는 `--config $X/d/project.toml`(임시 문서 저장소 `$X/d`, 기본 branch 판 = 로컬 ref `origin/main`, F-PL-14 3.6)과 `--login-user qa-linker --login-item qa-pm-login-17`로 돌린다(실제 `user.toml`을 읽지 않음. 사용자 이름은 값, 비밀번호만 키체인, 명세 3.5). GitLab 호출은 `PLAN_GLAB=$X/fglab`(가짜 glab): 그룹 마일스톤 경로는 데이터 K 가짜 GitLab에 그대로 묻고, 원장 저장소 경로는 `{"default_branch":"main"}`을 낸다. 실제 GitLab 요청은 없다.
- **세션 쿠키를 파일에 두지 않는다**(명세 3.5). QA는 PM 세션을 쓰지 않는다: 연결은 앱 DB(`q`, 연결 표 = bootstrap `.work_package_links`)로 읽고, 로그인 확인은 쿠키 저장 없이 응답 코드만 본다. 준비의 `j` 호출은 `AUTH_MODE=off`로 띄운 동안이라 세션이 없다.
- 계획 쌍(AC7 준비): `wp-a`(101) → `PA`(= `M1`), `wp-b`(102) → `PB`(= `M2`), `wp-c`(103) → `PC`(`pm_milestone_id` 없음). 데이터 K의 손 마일스톤 넷 중 `M3`·`M4`를 API로 지워(`DELETE`, 명세 AC7과 같음) 손 마일스톤 2로 맞춘다. `wp-a`는 계획 마일스톤 `M1` + 기능 그룹 `G1`로 연결 PATCH로 미리 잇는다(사람이 이은 행, 명세 AC7 "같은 PATCH").
- **요청 수는 기록 프록시로 잰다**(fork는 요청 기록을 남기지 않음): `$X/px.py`(표준 라이브러리)가 `127.0.0.1:$XP`에서 fork로 넘기고 메서드·경로·코드만 `$W/px.log`에 쓴다(본문·헤더·쿼리 없음, 3xx는 따르지 않고 그대로 넘김, 환경 프록시 끔 `ProxyHandler({})`). 도구 `pm_url`은 프록시 주소다. 프록시와 도구는 합성 `http_proxy`(`192.0.2.10:3128`, 닿지 않는 문서용 주소)를 둔 채로 띄운다: 환경 프록시를 쓰면 요청이 실패하므로 #3 `px 401`·#5 성공이 두 구간 모두 루프백이라는 대조다.
- fork 비밀번호 모드는 편집·guest 계정이 모두 있어야 뜬다: guest는 합성 `qa-guest`/`pm-guest-password-0001`.

```bash
PJ=$P; X=$RUN/qa/f17; mkdir -p $X/d; . /tmp/pm-qa-tools/env.sh; . /tmp/pm-qa-tools/k.sh
kinit; up $SYNC; link '"demo/group"'; kv; T="?project_id=$PID"
for m in 'M3 중간보고' 'M4 완료보고'; do j DELETE "/api/milestones/$(q "select id from milestones where name='$m'")$T"; done
j PATCH "/api/work-package-links/101$T" "{\"task_id\":\"$(q "select id from tasks where external_source='gitlab' and parent_id is null and gitlab_milestone_id=101")\",\"milestone_id\":\"$M1\",\"work_group_id\":\"$G1\"}"
down; AUTH=password up $SYNC EDITOR_USERNAME=qa-linker EDITOR_PASSWORD=pm-test-password-0001 GUEST_USERNAME=qa-guest GUEST_PASSWORD=pm-guest-password-0001; sleep 2
cat > $X/px.py <<'E'
import sys,http.server,urllib.request as U,urllib.error as E   # px.py <포트> <대상> <기록>: 메서드·경로·코드만 기록
N=type('N',(U.HTTPRedirectHandler,),{'redirect_request':lambda *a:None});O=U.build_opener(U.ProxyHandler({}),N);T,L=sys.argv[2],sys.argv[3]
class H(http.server.BaseHTTPRequestHandler):
    def x(s):
        n=int(s.headers.get('Content-Length') or 0);b=s.rfile.read(n) if n else None
        try: r=O.open(U.Request(T+s.path,data=b,method=s.command,headers={k:v for k,v in s.headers.items() if k.lower() not in('host','content-length','connection')}),timeout=30);c=r.status
        except E.HTTPError as e: r=e;c=e.code
        d=r.read();open(L,'a').write('%s %s %d\n'%(s.command,s.path.split('?')[0],c));s.send_response(c)
        for k,v in r.headers.items():
            if k.lower() not in('transfer-encoding','connection','content-length'): s.send_header(k,v)
        s.send_header('Content-Length',str(len(d)));s.end_headers();s.wfile.write(d)
    do_GET=do_POST=do_PATCH=do_DELETE=do_PUT=x
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),H).serve_forever()
E
XP=$((APORT+1000)); A0=http://127.0.0.1:$XP; HP=http://192.0.2.10:3128; nohup env http_proxy=$HP HTTP_PROXY=$HP python3 $X/px.py $XP $A $W/px.log > /dev/null 2>&1 & echo $! > $X/px.pid; sleep 1
cf(){ printf '[git]\nhost = "gitlab.example.test"\ngroup = "demo/group"\nledger_repo = "doc"\n[plan]\nfile = "d/plan.toml"\npm_url = "%s"\npm_project_id = "%s"\n' "$1" "$PID" > $X/d/$2; }
cat > $X/fglab <<E2
#!/bin/bash
p=""; while [ \$# -gt 0 ]; do case "\$1" in --hostname|-X|-f|-F|-H) shift 2;; --*) shift;; api) shift;; *) p="\$1"; shift;; esac; done
case "\$p" in projects/*) echo '{"default_branch":"main"}';; *) curl -s --noproxy '*' -H "PRIVATE-TOKEN: \$(cat $W/g/token)" "http://127.0.0.1:$FPORT/api/v4/\$p";; esac
E2
chmod +x $X/fglab
cf "http://127.0.0.1:$XP" project.toml; cf "http://192.0.2.10:4173" r1.toml; cf "http://pm.example.test" r2.toml; cf "http://192.0.2.10:4173" r3.toml; echo 'pm_allow_remote = true' >> $X/d/r3.toml
python3 - $M1 $M2 > $X/d/plan.toml <<'E'
import sys
o=['format = 1','plan_format = 1','version = 1','updated = "2026-11-27"','[project]','start = "2026-11-01"','end = "2027-12-31"','kickoff = "2026-11-02"']
for i,m in (('PA',sys.argv[1]),('PB',sys.argv[2]),('PC',None)):
    o+=['[[phases]]','id = "%s"'%i,'kind = "milestone"','name = "합성 %s"'%i,'planned = "2027-06-30"','status = "assumed"']+(['pm_milestone_id = "%s"'%m] if m else [])
for s,p in (('wp-a','PA'),('wp-b','PB'),('wp-c','PC')): o+=['[[work_packages]]','slug = "%s"'%s,'name = "합성 %s"'%s,'start = "2026-11-20"','due = "2026-12-20"','milestone = "%s"'%p]
o+=['[[history]]','version = 1','date = "2026-11-27"','summary = "합성"','changed = ["PA"]','confirm = "합성 컨펌"']
print('\n'.join(o))
E
git -C $X/d init -q; git -C $X/d config project.config project.toml; git -C $X/d add -A; git -C $X/d -c user.name=qa -c user.email=qa@example.invalid -c commit.gpgsign=false commit -qm plan
git -C $X/d update-ref refs/remotes/origin/main HEAD
kc(){ security add-generic-password -U -a qa-linker -s qa-pm-login-17 -w "$1"; }
pk(){ (cd $X/d && http_proxy=$HP HTTP_PROXY=$HP PLAN_GLAB=$X/fglab python3 $PJ/tools/plan/plan.py pm-link --config $X/d/${CF:-project.toml} --login-user qa-linker --login-item qa-pm-login-17 --wait-seconds 0 "$@"); echo "exit=$?"; }
lc(){ curl -s -o /dev/null -w "$1 %{http_code}\n" -H 'Content-Type: application/json' -d "{\"username\":\"$1\",\"password\":\"$2\"}" $A/api/auth/login; }   # 쿠키 저장 없음, 프록시 밖
lt(){ q "select gitlab_milestone_id,milestone_id,ifnull(work_group_id,'null'),updated_at from work_package_links where project_id='$PID' order by 1"; }
tri(){ lt | cut -d'|' -f1-3 | tr '\n' ' '; echo; }; pn(){ grep -c . $W/px.log 2>/dev/null || echo 0; }; pc(){ grep -c '^PATCH /api/work-package-links/' $W/px.log; }
RT="$X $W/srv.log $W/px.log $W/g $(ls $W/*.db* $W/pm.db* 2>/dev/null)"   # 실행 중 생긴 파일만(fork 소스 $W/app·QA 도구 스크립트 뺌)
lx(){ grep -rcE 'pm-test-password-000[12]|project_manager_session' $RT 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}'; }
```

## 블록

- B1: `{ hdr; cat $RUN/qa/verify.exit; ac f_pl_17; } > $X/S1.txt 2>&1`
- B2: `{ hdr; echo "pre_leak=$(lx)"; kc pm-test-password-0001; security find-generic-password -s qa-pm-login-17 -w | grep -c '^pm-test-password-0001$'; $X/fglab api --hostname gitlab.example.test "groups/demo%2Fgroup/milestones?state=all" | jq -c '[.[]|[.id,.title]]'; } > $X/S2.txt 2>&1`
- B3: `{ hdr; grep '^pm_url' $X/d/project.toml; echo "M1=$M1 M2=$M2 G1=$G1"; lc qa-linker pm-test-password-0001; lc qa-guest pm-guest-password-0001; curl -s -o /dev/null -w "px %{http_code}\n" $A0/api/bootstrap; lt; q "select count(*) from milestones where external_source is null"; q "select count(*) from tasks where external_source='gitlab' and parent_id is null and gitlab_milestone_id in (101,102,103)"; } > $X/S3.txt 2>&1`
- B4: `{ hdr; kc pm-test-password-0002; wl > $X/w0; n0=$(pn); pk; wl > $X/w1; echo "dc=$(diff $X/w0 $X/w1 | grep -c '^[<>]') dreq=$(( $(pn) - n0 ))"; tail -n +$((n0+1)) $W/px.log; } > $X/S4.txt 2>&1`
- B5: `{ hdr; kc pm-test-password-0001; lt > $X/b0; p0=$(pc); pk; lt > $X/b1; echo "dpatch=$(( $(pc) - p0 ))"; grep '^PATCH' $W/px.log | tail -1; tri; echo "b_same=$(cmp -s $X/b0 $X/b1 && echo 1 || echo 0)"; } > $X/S5.txt 2>&1`
- B6: `{ hdr; lt > $X/b2; p0=$(pc); pk; lt > $X/b3; echo "dpatch=$(( $(pc) - p0 ))"; echo "b_same=$(cmp -s $X/b2 $X/b3 && echo 1 || echo 0)"; } > $X/S6.txt 2>&1`
- B7: `{ hdr; for c in r1 r2 r3; do s=$(date +%s); wl > $X/w2; CF=$c.toml pk; wl > $X/w3; echo "sec=$(( $(date +%s) - s )) dc=$(diff $X/w2 $X/w3 | grep -c '^[<>]')"; done; } > $X/S7.txt 2>&1`
- B8 (끝, 실행자): 

```bash
{ hdr; echo "real=$(grep -rc '192.168.25.46' $RT 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}')"
echo "leak=$(lx)"; kill $(cat $X/px.pid)   # 측정 뒤 같은 범위($X)에 표식을 넣어 같은 셈으로 다시 셈
printf 'pm_url = "http://192.168.25.46:4173"\npm-test-password-0001\nproject_manager_session\n' > $X/zz-ctl.txt
echo "ctl=$(grep -rc '192.168.25.46' $RT 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}') leak_ctl=$(lx)"
security delete-generic-password -s qa-pm-login-17 > /dev/null; echo "kc_deleted=$?"; down; fakestop; } > $RUN/qa/f17-S8.txt 2>&1
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1~AC6, AC8~AC11 | bash: B0, B1 | [없음 아님] `verify_exit=0`, `_ac1_`~`_ac6_`·`_ac8_`~`_ac11_` 열 번호, `bad=0` | 빠진 번호의 AC는 테스트 부분 미확인. AC1 네 사례(만들기 1·손 연결 유지)·AC3·AC4 409·AC5 ①②④~⑦·AC6·AC8·AC9 ①~④·AC10·AC11(GitLab 읽기 실패 PM 요청 0, 첫 줄)은 이 행이 원본 | 없음 | f17-S1 |
| 2 | AC5, AC7 | bash: B30, B2 | [양성] `pre_leak=0`(실행 전 임시 폴더·로그에 표식 없음), `1`(합성 키체인 항목을 꺼냄), 가짜 glab이 `[[101,"wp-a"],[102,"wp-b"],[103,"wp-c"]]` | 어긋나면 #4~#7 미확인 | 없음 | f17-S2 |
| 3 | AC7, AC8 | bash: B3 | [없음 아님] `pm_url = "http://127.0.0.1:<XP>"`(기록 프록시, 로컬 호스트), 세 id 비어 있지 않음, `qa-linker 200`·`qa-guest 200`(두 계정으로 뜸), `px 401`(프록시가 fork로 넘김), 연결 `101\|<M1>\|<G1>\|…` 1행, 손 마일스톤 `2`, 사본 워크 패키지 `3`(동기화가 101~103을 넣음) | 사본 `3`이 아니면 동기화를 기다려 다시(#4~#6을 돌리지 않음). 호스트가 로컬이 아니면 **측정하지 않고 멈춤**(AC8) | 없음 | f17-S3 |
| 4 | AC5 | bash: B4 | [없음] `멈춤: PM 로그인 실패 401`, `exit=2`, `dc=0`, `dreq=1`이고 그 한 줄이 `POST /api/auth/login 401`(로그인 1·뒤 요청 0, 프록시 기록). 대조: #5 | ①②④~⑦은 #1 테스트 | #2 `0` | f17-S4 |
| 5 | AC5, AC7 | bash: B5 | [양성] 첫 줄 `그룹 demo/group`, `같음 wp-a`·`연결 wp-b → PB`·`연결 안 함 wp-c pm_milestone_id 없음`, `합계 연결 1 같음 1 손 연결 유지 0 …`, `exit=0`, `dpatch=1`이고 마지막 PATCH 줄이 `PATCH /api/work-package-links/102 200`(같은 셈이 PATCH를 잡음, 101로는 0), `tri` = `101\|<M1>\|<G1> 102\|<M2>\|null `(계획 쌍 2개, 사람이 이은 101 그대로), `b_same=0` | 줄 순서는 계획 행 순서 | #2 `0` | f17-S5 |
| 6 | AC2 | bash: B6 | [없음] `같음 wp-a`·`같음 wp-b`, `exit=0`, `dpatch=0`, `b_same=1`(연결 표가 `updated_at`까지 같음). 대조: #5 | | #5 실패 | f17-S6 |
| 7 | AC8 | bash: B7 | [없음 아님] 세 경우 모두 `멈춤: PM 주소가 로컬 호스트가 아님 192.0.2.10`(둘째는 `pm.example.test`, 셋째는 `pm_allow_remote = true`를 더해도 같음), `exit=2`, `sec`≤5(연결 시도 없이 바로 멈춤), `dc=0` | `sec`>5면 요청을 보낸 것으로 보고 실패 | 없음 | f17-S7 |
| 8 | AC8 | bash: B8 `real` | [없음] `real=0`(실행 중 생긴 파일 `RT`에 공용 PM 주소 없음). 대조: #9 | | 없음 | f17-S8 |
| 9 | AC8 | bash: B8 `ctl` | [양성] `ctl=1`(측정 뒤 같은 범위에 넣은 표식을 같은 셈이 잡음) | | 없음 | f17-S8 |
| 10 | AC5 | bash: B8 `leak` | [없음] `leak=0`(`RT` = 실행 폴더·서버 로그·프록시 기록·가짜 GitLab 폴더·DB. fork 소스는 쿠키 이름이 코드에 있어 뺌. #2 `pre_leak=0`과 함께 전후 0). 대조: #11 | 맞는 줄이 있으면 파일·줄 번호를 증거로 실패 | #2 `0` | f17-S8 |
| 11 | AC5 | bash: B8 `leak_ctl` | [양성] `leak_ctl=2`(측정 뒤 같은 범위에 넣은 두 표식 줄을 같은 `lx`가 잡음), `kc_deleted=0` | | 없음 | f17-S8 |


## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC1 | #1 테스트 |
| AC2 | #1 테스트, #6(실제 fork) |
| AC3 | #1 테스트 |
| AC4 | #1 테스트 |
| AC5 | #1 테스트(①②④~⑦·`username`), #2(준비·실행 전 누출), #4(③ 실제 fork, 프록시 요청 수), #5(대조), #10·#11 |
| AC6 | #1 테스트 |
| AC7 | #3·#5(실제 fork, 쌍 집합·사람이 이은 행 유지) |
| AC8 | #1 테스트, #3(호스트 확인), #7, #8·#9 |
| AC9 | #1 테스트 |
| AC10 | #1 테스트 |
| AC11 | #1 테스트, #5(첫 줄) |

시나리오 11행, QA 판정 1회.
