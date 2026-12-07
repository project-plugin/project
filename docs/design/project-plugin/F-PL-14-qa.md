# F-PL-14 QA 시나리오

- 상태: `draft` (r5, r3: B11 예외 종류·사유, `pl` exit. r2: `pm_login_user`. r1: AC8·AC9, AC5 줄 대응, AC6 L2, AC7 견본 키, `$PF` head)
- 작성: 2026-11-28, QA 역할(1단계 작성). 입력: [F-PL-14.md](F-PL-14.md) 3~5절, [계획 파일 계약](../../contracts/plan.md), 설계 `1fba9f2`. AC 문장 원본은 명세 5절, 여기는 ID와 절차만. 상한 15,000자.
- 값은 모두 합성이다(아래 Q 파일, 저장소 픽스처). 현우 `schedule.toml`·고객 원본은 열지 않는다. GitLab 쓰기·원격 받기는 없다.
- 외부 도구 출력 줄(테스트 결과 읽기): `test_f_pl_14_ac1_ok (test_x.T.test_f_pl_14_ac1_ok) ... ok`, `test_f_pl_15_ac1_sk (test_x.T.test_f_pl_15_ac1_sk) ... skipped 'no soffice'` — 출처: Python 3.14.7 `python3 -m unittest discover -s t -v`(합성 테스트 두 개), 2026-11-28 QA 실행.

## 공통 규칙 (F-PL-15~19 QA 시나리오도 따름)

- 변수(마스터가 넘김): `$P` project 판정 head worktree, `$H` 그 head 40자, `$D` 문서 저장소 첫 문서 branch worktree, `$DH` 그 head, `$PF` project-flow `dev` head worktree, `$RUN` 실행 폴더(`$P`·`$D` 밖). `BC=345b6ed`(project 기준). head가 로컬에 없으면 `마스터:` fetch 뒤 실행자가 worktree를 만든다.
- **셸:** 명령 칸은 모두 `bash`(`LC_ALL=en_US.UTF-8`). 아래 블록 B<n>을 한 호출로 돌리고, 출력은 `$X/S<n>.txt`(기능마다 `X=$RUN/qa/f<번호>`). 실패한 시도는 `S<n>.txt.try<k>`로 남긴다.
- **증거 앞머리:** `S<n>.txt` 줄1 `HEAD=$H`, 줄2 `STATUS_LINES=0`, 줄3 `BASE=345b6ed`가 아니면 그 행 전체가 미확인이다. 결과는 줄4부터 명령 순서대로.
- **셈:** `g`는 일치 줄 수 합. 기대 "≥1"은 1 이상. "0" 기대 행은 같은 표의 `대조` 행이 1 이상이어야 잰 것이다(아니면 미확인).
- **테스트 행:** `ac <접두>`는 `[verify] project`(문서 저장소 `$D/project.toml`, 첫 문서 MR에서 `tools/plan`·`tools/wbs`를 더함) 출력에서 `... ok`로 끝난 `test_<접두>_ac<n>_` 번호와 `FAIL`·`ERROR`·`skipped`·`expected failure`·`unexpected success` 줄 수(`bad`)를 센다. docstring 때문에 이름과 `... ok`가 다른 줄이면 그 번호는 미확인으로 적고 QA가 원문을 본다.
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표("7단계 QA 판정" 행과 공통 행)를 따른다.
- Draft 해제 뒤에야 재는 단계는 없다.

### 준비 B0 (bash, 기능 공통, 한 번)

```bash
export LC_ALL=en_US.UTF-8; BC=345b6ed; Q=$RUN/qa/q; mkdir -p $Q
git -C $P rev-parse HEAD; git -C $P cat-file -t $BC
hdr(){ echo "HEAD=$(git -C ${1:-$P} rev-parse HEAD)"; echo "STATUS_LINES=$(git -C ${1:-$P} status --porcelain | wc -l | tr -d ' ')"; echo "BASE=$BC"; }
pl(){ (cd $P && python3 tools/plan/plan.py "$@"); local r=$?; echo "exit=$r"; return $r; }
g(){ git -C ${4:-$P} grep -c -F -e "$3" $1 -- "$2" | awk -F: '{s+=$NF} END{print s+0}'; }
sig(){ python3 -c 'import tomllib,sys
for f in sys.argv[1:]:
 d=tomllib.load(open(f,"rb"));p=d.get("phases",[]);w=d.get("work_packages",[]);k=lambda x:sum(r.get("kind")==x for r in p)
 print(f,"m=%d x=%d wp=%d seg=%d del=%d open=%d v=%s"%(k("milestone"),k("external"),len(w),len(d.get("segments",[])),sum("deliverables" in r for r in w),len(d.get("open",[])),d.get("version")))' "$@"; }
pfp(){ (cd $PF/server && uv run --offline python -c 'import sys,tomllib
from project_flow.schedule import parse
b=open(sys.argv[1],"rb").read()
try: print("parse",len(parse(b)["phases"]),len(tomllib.loads(b.decode())["phases"]))
except Exception as e: print("raise",type(e).__name__,e)' "$1"); }
mk(){ python3 -c 'import sys;t=open(sys.argv[1]).read();exec(sys.argv[3]);open(sys.argv[2],"w").write(t)' $Q/Q.toml "$1" "$2"; }
hist(){ printf '\n[[history]]\nversion = %s\ndate = "2031-03-09"\nsummary = "합성"\nchanged = %s\n' "$2" "$3" >> "$1"; [ "${4-x}" = "" ] || echo 'confirm = "합성 컨펌"' >> "$1"; }
V=$(python3 -c 'import tomllib,sys;print(tomllib.load(open(sys.argv[1],"rb"))["verify"]["project"])' $D/project.toml); echo "$V"
(cd $P && bash -c "$V") > $RUN/qa/verify.txt 2>&1; echo verify_exit=$? > $RUN/qa/verify.exit
ac(){ grep -E "^test_$1_ac[0-9]+_[A-Za-z0-9_]* \(.*\) \.\.\. ok$" $RUN/qa/verify.txt | grep -oE "_ac[0-9]+_" | sort -u | tr '\n' ' '; echo; echo "bad=$(grep -cE "^test_$1_ac[0-9]+_.* \.\.\. (FAIL|ERROR|skipped|expected failure|unexpected success)" $RUN/qa/verify.txt)"; }
cat > $Q/Q.toml <<'E'
format = 1
plan_format = 1
version = 2
updated = "2031-03-02"
[project]
start = "2031-01-06"
end = "2031-12-31"
kickoff = "2031-01-13"
[[phases]]
id = "QM1"
kind = "milestone"
name = "큐 첫 보고"
planned = "2031-04-11"
status = "confirmed"
[[phases]]
id = "QM2"
kind = "milestone"
name = "큐 끝 보고"
planned = "2031-09-19"
status = "assumed"
[[phases]]
id = "QX1"
kind = "external"
name = "큐 외부 점검"
planned = "2031-06-02"
[[work_packages]]
slug = "qa-one-pack"
name = "큐 하나"
start = "2031-01-13"
due = "2031-03-28"
milestone = "QM1"
[[work_packages]]
slug = "qa-two-pack"
name = "큐 둘"
start = "2031-04-14"
due = "2031-08-29"
milestone = "QM2"
[[segments]]
id = "QS1"
milestone = "QM1"
before = 5
after = 5
[[open]]
id = "QO1"
kind = "확인"
rows = ["qa-two-pack"]
question = "큐 둘 범위 확인"
asked = "2031-03-02"
[[history]]
version = 1
date = "2031-03-01"
summary = "첫 판"
changed = ["QM1", "QM2", "QX1", "qa-one-pack", "qa-two-pack", "QS1"]
confirm = "합성 컨펌 하나"
[[history]]
version = 2
date = "2031-03-02"
summary = "열린 항목"
changed = []
confirm = "합성 컨펌 둘"
E
X=$RUN/qa/f14; mkdir -p $X
```

- `uv run --offline`이 의존성이 없다고 멈추면 `마스터:` `(cd $PF/server && uv sync)` 뒤 다시 돌린다.

## 블록

B1:
```bash
{ hdr; cat $RUN/qa/verify.exit; ac f_pl_14; } > $X/S1.txt 2>&1
```

B2·B3 (`F`는 픽스처, `f2`는 Q의 `format = 2` 사본):
```bash
F=$(git -C $P ls-tree -r --name-only $H tools/plan/tests/fixtures/ | grep '\.toml$' | sed "s#^#$P/#")
{ hdr; git -C $PF rev-parse HEAD; sig $F; for f in $F $Q/Q.toml; do echo "== $f"; pl check $f | tr '\n' ' '; echo; pfp $f; done; } > $X/S2.txt 2>&1
mk $X/f2.toml 't=t.replace("format = 1","format = 2",1)'; { hdr; pfp $X/f2.toml; pl check $X/f2.toml | tr '\n' ' '; echo; } > $X/S3.txt 2>&1
```

B4:
```bash
mk $X/a.toml 't=t.replace("slug = \"qa-two-pack\"","slug = \"qa-one-pack\"")'
mk $X/b.toml 't=t.replace("plan_format = 1\n","")'
mk $X/c.toml 't=t.replace("version = 2\n","version = 2\nzzz = 1\n",1)'
mk $X/d.toml 't=t+"# "+"x"*70000+"\n"'
mk $X/e.toml 't=t.replace("due = \"2031-03-28\"","due = \"2031-04-30\"").replace("milestone = \"QM1\"\nbefore","milestone = \"QM9\"\nbefore").replace("rows = [\"qa-two-pack\"]","rows = [\"nope-row\"]")'
{ hdr; for c in a b c d e; do echo "== $c"; pl check $X/$c.toml; done; } > $X/S4.txt 2>&1
```

B5 (`N`: 판 3으로):
```bash
N='t=t.replace("version = 2\n","version = 3\n",1)'; R2='.replace("name = \"큐 둘\"","name = \"큐 둘째\"")'
mk $X/n1.toml "$N$R2"; hist $X/n1.toml 3 '["qa-two-pack"]'
mk $X/n2.toml "$N$R2"; hist $X/n2.toml 3 '[]'
mk $X/n3.toml "$N$R2"; hist $X/n3.toml 3 '["qa-two-pack", "QX1"]'
mk $X/n4.toml 't=t.replace("version = 2\n","version = 4\n",1)'; hist $X/n4.toml 3 '[]'; hist $X/n4.toml 4 '[]'
mk $X/n5.toml "$N"'
a=t.index("[[work_packages]]\nslug = \"qa-two-pack\"");b=t.index("[[segments]]");t=t[:a]+t[b:]
t=t.replace("rows = [\"qa-two-pack\"]","rows = []")'; hist $X/n5.toml 3 '["qa-two-pack"]'
mk $X/n6.toml "$N"'
a=t.index("[[phases]]");b=t.index("[[work_packages]]");p=t[a:b].split("[[phases]]\n")[1:];t=t[:a]+"".join("[[phases]]\n"+x for x in p[::-1])+t[b:]'; hist $X/n6.toml 3 '[]'
mk $X/n7.toml "$N$R2"'.replace("changed = [\"QM1\", \"QM2\", \"QX1\", \"qa-one-pack\", \"qa-two-pack\", \"QS1\"]","changed = [\"QM1\"]")'; hist $X/n7.toml 3 '["qa-two-pack"]'
{ hdr; for c in n1 n2 n3 n4 n5 n6 n7; do echo "== $c"; pl check $X/$c.toml --base $Q/Q.toml; done; } > $X/S5.txt 2>&1
```

B6 (Q → Q3: QM1 `adjusted`, 워크 패키지 더함, 열린 항목 닫음, 이름 칸):
```bash
mk $X/q3.toml "$N$R2"'.replace("planned = \"2031-04-11\"","planned = \"2031-04-11\"\nadjusted = \"2031-04-25\"")
a=t.index("[[open]]");b=t.index("[[history]]");t=t[:a]+"[[work_packages]]\nslug = \"qa-three-pack\"\nname = \"큐 셋\"\nstart = \"2031-05-05\"\ndue = \"2031-09-12\"\nmilestone = \"QM2\"\n"+t[b:]'
hist $X/q3.toml 3 '["QM1", "qa-two-pack", "qa-three-pack"]'
printf '판 2 → 3\n마일스톤 날짜 QM1 2031-04-11 → 2031-04-25 (공통 구간: QS1)\n워크 패키지 더함 qa-three-pack 2031-05-05~2031-09-12 QM2\n열린 항목 닫음 QO1\n칸 qa-two-pack.name 큐 둘 → 큐 둘째\nexit=0\n' > $X/exp.txt
{ hdr; pl check $X/q3.toml --base $Q/Q.toml | tr '\n' ' '; echo; pl diff $Q/Q.toml $X/q3.toml > $X/d1.txt; pl diff $Q/Q.toml $X/q3.toml > $X/d2.txt
cmp -s $X/d1.txt $X/d2.txt; echo same=$?; diff $X/exp.txt $X/d1.txt; echo exp_diff=$?; pl diff $Q/Q.toml $Q/Q.toml | tr '\n' ' '; echo; } > $X/S6.txt 2>&1
```

B7:
```bash
PM=milestone/plan.md; SK=skills/plan/SKILL.md; git -C $P show $H:$PM > $X/pm.md
lv(){ for w in '열린 새 결정' '확정한 분리 안' '범위·순서·기간' '회의 해'; do printf '%s=%s;' "$w" "$(grep -F "$w" $1 | grep -oE 'L[1-3]' | sort -u | tr -d '\n')"; done; echo; }
sed -e '/열린 새 결정/s/L3/LX/' -e '/범위·순서·기간/s/L1/L3/' -e '/열린 새 결정/s/LX/L1/' $X/pm.md > $X/sw.md
{ hdr; for w in '열린 새 결정' '확정한 분리 안' '범위·순서·기간' '회의 해' '같은 질문을 두 번 안 연다' '4명' 'split_review'; do printf '%s=%s;' "$w" "$(g $H $PM "$w")"; done; echo
lv $X/pm.md; lv $X/sw.md
echo "skill_link=$(git -C $P show $H:$SK | grep -cF 'milestone/plan.md') body=$(git -C $P show $H:$SK | awk 'NR==1&&/^---$/{f=1;next} f&&/^---$/{f=0;next} !f' | wc -m | tr -d ' ')"
echo "project=$(g $H . '회의를 두 번 안 연다')"; echo "docs=$(g $DH . '회의를 두 번 안 연다' $D)"; } > $X/S7.txt 2>&1
```

B8:
```bash
{ hdr; (cd $P && python3 harness/checks/stage_read.py --root . > $X/sr.txt 2>&1; echo sr_exit=$?)
for r in $H $BC; do git -C $P show $r:STRUCTURE.md > $X/st.md; i=$(grep '^| I7 ' $X/st.md); k=$(grep '^| K3 ' $X/st.md); l=$(grep '^L2 ' $X/st.md)
echo "${r:0:7} I7계획=$(echo "$i" | grep -cF '계획 파일') I7원장=$(echo "$i" | grep -cF 원장) I7검사=$(echo "$i" | grep -cF 'plan.py check') K3계획=$(echo "$k" | grep -cF '계획 파일') L2=$(echo "$l" | grep -cF '계획 스킬')"; done; } > $X/S8.txt 2>&1
```

B9:
```bash
{ hdr; pl check $P/milestone/templates/plan.toml | tr '\n' ' '; echo
for w in '[plan]' 'file =' 'pm_url =' 'pm_project_id =' 'test_group ='; do printf '%s=%s;' "$w" "$(g $H templates/project.toml "$w")"; done; echo "pm_login_item=$(g $H templates/user.toml 'pm_login_item =') pm_login_user=$(g $H templates/user.toml 'pm_login_user =')"
echo "project=$(git -C $P grep -n '감리\|TD[0-9]\|AD[0-9]' $H -- . | wc -l | tr -d ' ')"; echo "docs=$(git -C $D grep -n '감리\|TD[0-9]\|AD[0-9]' $DH -- . | wc -l | tr -d ' ')"; } > $X/S9.txt 2>&1
```

B10 (AC8: 확정 문구 없는 초안 → 초안 검사·diff·확정 검사):
```bash
mk $X/dr.toml "$N$R2"; hist $X/dr.toml 3 '["qa-two-pack"]' ''; cp $X/dr.toml $X/dc.toml; echo 'confirm = "합성 컨펌"' >> $X/dc.toml
{ hdr; for a in '--draft' ''; do pl check $X/dr.toml --base $Q/Q.toml $a | tr '\n' ' '; echo; done; pl diff $Q/Q.toml $X/dr.toml | tr '\n' ' '; echo; pl check $X/dc.toml --base $Q/Q.toml | tr '\n' ' '; echo; } > $X/S10.txt 2>&1
```

B11 (AC9: S-bad 꼴 13개를 Q에 넣어 검사·project-flow `parse`):
```bash
i=0; while IFS= read -r c; do i=$((i+1)); mk $X/s$i.toml "$c"; done <<'E'
t=t.replace("format = 1","format = 2",1)
t=t.replace('start = "2031-01-06"\n',"",1)
t=t.replace('end = "2031-12-31"','end = 2031-12-31')
t=t.replace('kickoff = "2031-01-13"','kickoff = "2032-02-01"')
t=t.replace('planned = "2031-09-19"\n',"")
t=t+"zz = [\n"
t=t+"# "+"x"*70000+"\n"
t=t.replace('end = "2031-12-31"','end = "2030-12-31"')
t=t.replace('start = "2031-01-06"','start = "2031-02-30"')
t=t.replace('name = "큐 첫 보고"','name = ""')
t=t.replace("format = 1","format = 2",1).replace('start = "2031-01-06"\n',"",1)
t=t.replace("format = 1",'format = "1"',1)
a=t.index("[[phases]]");b=t.index("[[work_packages]]");t=t[:a]+'[phases]\nname = "큐"\nplanned = "2031-04-11"\n'+t[b:]
E
{ hdr; for i in $(seq 1 13); do echo "s$i $(pl check $X/s$i.toml | tail -1) $(pfp $X/s$i.toml)"; done; } > $X/S11.txt 2>&1
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1~AC4, AC8, AC9 | bash: B0, B1 | [없음 아님] 줄4 `verify_exit=0`, 줄5 `_ac1_ _ac2_ _ac3_ _ac4_ _ac8_ _ac9_ `, 줄6 `bad=0` | 빠진 번호의 AC는 테스트 부분 미확인. AC2·AC3 사례 전부(`dropped` 대조 제외, `open.id`, 지난 판 이력), AC4 A→A′·B→B′, AC8 마지막 아닌 행 `confirm` 없음은 이 행이 원본 | 없음 | f14-S1 |
| 2 | AC1 | bash: B2 앞 줄 | [없음 아님] `sig` 줄에 `m=3 x=2 wp=4`이고 `seg`·`del`·`open` 각 ≥1인 파일(A) 하나, `m=2 x=` 뒤 값이 `0`이 아니어도 되되 `wp=3 seg=0 del=0`인 파일(B) 하나. A·B·Q 각각 `계획 파일 판 <v>: 이상 없음 exit=0`(v = `sig`의 `v`, 줄은 그 한 줄뿐), `parse <n> <n>`(두 수 같음, 예외 줄 `raise` 없음) | A·B를 못 고르면 AC1 미확인. 줄4(`$PF` head)가 `마스터:` `git -C $PF ls-remote origin dev` SHA와 다르면 미확인 | 없음 | f14-S2 |
| 3 | AC1 | bash: B2 뒤 줄 | [양성] `raise FormatError 형식 버전 2`(같은 `pfp`가 형식 오류를 잡음. `parse`로 끝나면 #2의 "예외 없이" 미확인), 계획 검사 exit=2 | | 없음 | f14-S3 |
| 4 | AC2 | bash: B4 | [양성] a: exit=1, `work_packages[qa-one-pack].slug: 겹침` 1줄(뒤따르는 `open[QO1].rows` 줄은 허용). b: exit=2, `plan_format: 없음`. c: exit=2, `zzz`와 `모르는 키`가 든 줄. d: exit=2, `파일 크기`가 든 줄. e: exit=1, 정확히 3줄이 `work_packages[qa-one-pack].due`(`마일스톤 뒤` 포함) → `segments[QS1].milestone` → `open[QO1].rows` 순서 | 줄 순서가 다르면 실패(파일 행 순서, 3.2) | 없음 | f14-S4 |
| 5 | AC3 | bash: B5 | [양성] n1 exit=0·`계획 파일 판 3: 이상 없음`, n2(바뀐 행을 `changed`에서 뺌) exit=1, n3(칸이 안 바뀐 `QX1`을 더 적음, 계약 3절 "그 행 자신의 칸") exit=1, n4(`version` +2) exit=1, n5 exit=1·`work_packages[qa-two-pack]: 행 삭제 금지` 줄, n6(행 순서만) exit=0, n7(지난 판 `history` v1 `changed` 고침) exit=1·`history[1]: 지난 판 이력 바뀜` 줄 | exit=1 사례에 오류 줄이 하나도 없으면 실패 | 없음 | f14-S5 |
| 6 | AC4 | bash: B6 | [양성] 검사 exit=0, `same=0`(두 번 바이트 같음), `exp_diff=0`(`exp.txt` 다섯 줄 + `exit=0`과 글자·순서까지 같음) | `exp_diff=1`이면 차이 줄을 증거로, 3.3 표 형식과 대조해 QA 판정 | 없음 | f14-S6 |
| 7 | AC4 | bash: B6 마지막 줄 | [없음] 같은 판끼리 diff는 `판 2 → 2 exit=0`뿐(변경 줄 없음). 대조: #6 | | #6 실패 | f14-S6 |
| 8 | AC5 | bash: B7 줄4~줄7 | [없음 아님] 일곱 글자 각 ≥1(줄 수), 줄5 `열린 새 결정=L3;확정한 분리 안=L2;범위·순서·기간=L1;회의 해=L3;`(값마다 정확히 한 단계), 줄6(L1·L3를 맞바꾼 사본 `sw.md`) ≠ 줄5(같은 `lv`가 맞바꿈을 잡음, 같으면 단계 대응 미확인), `skill_link=1`(정확히 1), `body`(머리 `---` 묶음 뺀 본문) ≤1000 | 머리 묶음이 없으면 전체 글자로 잼 | 없음 | f14-S7 |
| 9 | AC5 | bash: B7 끝에서 둘째 줄 | [없음] `project=0`. 대조: #10 | | 없음 | f14-S7 |
| 10 | AC5 | bash: B7 끝 줄 | [양성] `docs`≥1(같은 `g`가 그 글자를 잡음) | | 없음 | f14-S7 |
| 11 | AC6 | bash: B8 | [양성] `sr_exit=0`, head 줄 `I7계획`·`I7원장`·`I7검사`·`K3계획`·`L2` 각 ≥1, `345b6ed` 줄 `I7계획=0`·`L2=0`(기준 판 대조, 같은 명령이 head에서 1 이상) | `sr_exit=1`이면 `sr.txt`를 증거로 | 없음 | f14-S8 |
| 12 | AC7 | bash: B9 줄4·줄5 | [없음 아님] `계획 파일 판 <n>: 이상 없음 exit=0`, 견본 키 다섯과 `pm_login_item`·`pm_login_user` 각 ≥1 | | 없음 | f14-S9 |
| 13 | AC7 | bash: B9 끝에서 둘째 줄 | [없음] `project=0`. 대조: #14 | | 없음 | f14-S9 |
| 14 | AC7 | bash: B9 끝 줄 | [양성] `docs`≥1(같은 grep이 문서 저장소에서 잡음) | | 없음 | f14-S9 |
| 15 | AC8 | bash: B10 | [양성] 줄4 `--draft` `이상 없음 exit=0`, 줄5 확정 `history[3].confirm: 없음`과 `exit=1`, 줄6 `판 2 → 3`·`칸 qa-two-pack.name …`·`exit=0`, 줄7 `이상 없음 exit=0` | 줄4가 exit≠0이면 순서가 막힘(실패) | 없음 | f14-S10 |
| 16 | AC9 | bash: B11 | [양성] `s1`~`s13` 열세 줄 모두 `exit=2 raise FormatError <사유>`이고 사유가 순서대로 명세 AC9 작성자 확인 열세 글자(계획 검사·project-flow 둘 다 거부). 대조: #2 Q 줄 `exit=0`·`parse` | `FormatError` 밖 예외(`TypeError` 등)나 사유가 다르면 그 줄 실패(파서 결함이지 거부가 아님), 그 파일을 증거로 | #2 미확인 | f14-S11 |

## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC1 | #1 테스트, #2(구동: 검사·project-flow `parse`), #3(대조) |
| AC2 | #1 테스트, #4(합성 Q 다섯 사례) |
| AC3 | #1 테스트, #5 |
| AC4 | #1 테스트, #6·#7 |
| AC5 | #8~#10 |
| AC6 | #11 |
| AC7 | #12~#14 |
| AC8 | #1 테스트, #15 |
| AC9 | #1 테스트, #16(구동: project-flow `parse`), #2(대조) |

시나리오 16행, QA 판정 1회.
