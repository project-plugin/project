# F-PL-18 QA 시나리오

- 상태: `draft` (r5, r4: B3 `&&`·`b3=`, 설명 PUT 직전 날짜 재대조, issue 제목 slug, 과제 그룹은 서버 `search`, `gp1` fetch 대조. r3: 모든 쓰기는 F-PL-16-qa 래퍼 `gw`·`gpush`·`wglab`, 0단계 쓰기 로그 대조, 과제 그룹은 수만, `tk` exit 전달. r2: 8줄, 분리 기록 판·slug, 4→5판 `check --base`)
- 작성: 2026-11-28, QA 역할(1단계 작성). 입력: [F-PL-18.md](F-PL-18.md) 3~5절, 설계 `1fba9f2`. AC 문장 원본은 명세 5절. 상한 15,000자.
- 공통 규칙·준비 B0는 [F-PL-14-qa.md](F-PL-14-qa.md) "공통 규칙"을 따른다. `X=$RUN/qa/f18`. AC4는 [F-PL-16-qa.md](F-PL-16-qa.md)의 임시 문서 저장소 시험 clone `$RUN/qa/f16/ws/docs`·`gp.py`·`cm`·`R`·`w.sh`(`gw`·`gpush`·`wglab`)·마스터 공통 함수(`mc`·`ms`·`ap`·`xp`)와 셸 규칙(`M` 블록은 `set -eo pipefail; . $X/w.sh`)을 이어 쓴다(F-PL-16 #20 뒤에 돌림).
- **GitLab 쓰기는 시험 그룹에서만**, [F-PL-16](F-PL-16.md) 3.5 시험 설정으로 돈다(7절 결정, 합성 판 push는 시험 저장소 기본 branch만). 과제 그룹은 GET만 하고 합성 제목 수만 저장한다(#9). 과제 문서 저장소(`<[git] group>/doc` issue, 로컬 `$D`)도 앞뒤가 같아야 한다(#11). **모든 쓰기는 래퍼로만**(API `gw`, push `gpush`, 도구 `PLAN_GLAB=$X/wglab`), 막히면 exit 3·요청 0. 안건·계획·분리 기록은 합성이다.
- GitLab 읽기·쓰기와 0단계 실행은 `마스터:`, 착수안 컨펌은 사용자(합성 안건에 대한 컨펌 문구)다.
- 외부 도구 출력 줄: 그룹 마일스톤·원장 JSON은 [F-PL-16](F-PL-16.md) 2절. 테스트 결과 줄은 F-PL-14-qa.md 머리.

## 블록

B1:
```bash
X=$RUN/qa/f18; mkdir -p $X/m; { hdr; cat $RUN/qa/verify.exit; ac f_pl_18; } > $X/S1.txt 2>&1
```

B2 (`0-intake.md` 절 자르기, head·기준):
```bash
F=milestone/stages/0-intake.md; sec(){ awk '/^## 워크 패키지 받아 쓰기$/{f=1;next} /^## /{f=0} f'; }
{ hdr; for r in $H $BC; do s=$(git -C $P show $r:$F | sec); printf '%s heads=%s ' ${r:0:7} "$(git -C $P show $r:$F | grep -c '^## 워크 패키지 받아 쓰기$')"
for w in 'plan.py takeover' L1 '같은 질문을 두 번 안 연다' '새로 만들지 않는다' start_date '계획 갱신'; do printf '%s=%s;' "$w" "$(printf '%s\n' "$s" | grep -cF -- "$w")"; done; echo; done
(cd $P && python3 harness/checks/stage_read.py --root . > $X/sr.txt 2>&1; echo sr_exit=$?)
printf '## 워크 패키지 받아 쓰기\nL1\n## 다음\nstart_date\n' | sec | grep -c start_date; } > $X/S2.txt 2>&1
```

B3 (실행자, 판 5: `qa<R>-three` 더함 + 분리 기록. 뒤에 `마스터:` `grep -qx b3=0 $RUN/qa/f18/S3.txt && gp1`, exit≠0이면 B4로 가지 않고 멈춤):
```bash
X=$RUN/qa/f16; C=$X/ws/docs; R=$(cat $X/R); mkdir -p $C/meetings/qa-split; printf '# 합성 분리 검토\n\n판 5\n워크 패키지: qa%s-three\n\n| # | 질문 | 결론 |\n| --- | --- | --- |\n| 1 | 합성 질문 | 합성 결론 |\n' $R > $C/meetings/qa-split/summary.md   # 판·slug 줄(명세 3.1 조건 2)
{ hdr; cm 5 14 1 1 && pl check $C/qa-plan.toml; } > $RUN/qa/f18/S3.txt 2>&1; echo "b3=$?" >> $RUN/qa/f18/S3.txt
```

B4 마스터 (`X=$RUN/qa/f16`, `set -eo pipefail; . $X/w.sh`, F-PL-16 마스터 공통 다음):
```bash
Y=$RUN/qa/f18/m; R=$(cat $X/R); id(){ grep -F "\"title\":\"qa$R-three\"" $1 | jq -r .id; }
lg(){ gq "projects/$(e $TG/doc)/issues?labels=ledger&state=all&per_page=100" | jq -c --argjson m "$1" '[.[]|select(.milestone.id==$m)|.iid]'; }
sc(){ glab api --hostname $GH "projects/$(e $1/doc)/issues?search=qa$R&in=title&state=all&per_page=100" | jq length; }   # 합성 제목 issue 수만
tk(){ (cd $C && PLAN_GLAB=$X/wglab python3 $P/tools/plan/plan.py takeover "$@"); local r=$?; echo "exit=$r"; return $r; }
echo "gd=$(sc $GG) td=$(sc $TG) dst=$(git -C $D status --porcelain | wc -l | tr -d ' ')" > $Y/side-before.txt
ap 18 > $Y/4a.txt 2>&1; ms > $Y/tg-before.txt; mc > $Y/gg-before.txt; M3=$(id $Y/tg-before.txt); echo $M3 > $Y/mid
glab api --hostname $GH "groups/$(e $TG)/milestones/$M3" | jq -r .description > $Y/desc-before.txt
{ lg $M3; tk qa$R-three; } > $Y/4b.txt 2>&1
```

B5 마스터·사용자 (0단계 받아 쓰기, 명세 AC4):
- 마스터가 F-PL-16의 시험 clone `$C`(`git config project.config` = `qa-project.toml`, `[git] group` = `TG`)에서 안건 `qa<R>-three`로 `/project:intake`를 돈다. 그래서 문서 issue·원장·기록·그룹 마일스톤 설명이 모두 시험 그룹·시험 원장 저장소에 간다. 0단계 안의 GitLab 쓰기는 `export WL=$Y/5-writes.log; . $X/w.sh` 뒤 래퍼로만 한다(명세 F-PL-16 3.5): 문서 issue·원장 issue·문서 MR은 `gw POST "projects/$(e $TG/doc)/…"`(문서 issue·원장 제목에 slug `qa<R>-three`를 넣음, #12의 `sc`가 셈), 그룹 마일스톤 설명은 바로 앞에 `ga "groups/$(e $TG)/milestones/<id>"`로 `start_date`·`due_date`를 읽어 계획 행과 같을 때만 `&& gw PUT "groups/$(e $TG)/milestones/<id>"`(다르면 쓰지 않고 멈춤, 명세 3.2), 기록 branch push는 `gpush docs/<n>-<계정>`. 순서가 걸린 쓰기는 `&&`로 잇고, 래퍼가 exit≠0이면 그 뒤 쓰기를 하지 않고 멈춘다. 단계 한 줄·`takeover` 여덟 줄(`그룹` 줄 포함)·착수안을 `$Y/5-intake.md`에 남긴다. 착수안 컨펌은 측정 중 사용자에게 받고 문구를 기록 사람 개입 표에 적는다(컨펌이 없으면 AC4 `미확인`). 과제 그룹·과제 문서 저장소에는 아무것도 만들지 않는다(#9·#11).

B6 마스터 (뒤):
```bash
M3=$(cat $Y/mid); R=$(cat $X/R); ms > $Y/tg-after.txt; mc > $Y/gg-after.txt; echo "gd=$(sc $GG) td=$(sc $TG) dst=$(git -C $D status --porcelain | wc -l | tr -d ' ')" > $Y/side-after.txt
glab api --hostname $GH "groups/$(e $TG)/milestones/$M3" | jq -r .description > $Y/desc-after.txt
{ lg $M3; xp 1 tk qa$R-three; } > $Y/6b.txt 2>&1
```

B7 (실행자, 판정 줄):
```bash
Y=$RUN/qa/f18/m; R=$(cat $RUN/qa/f16/R); M3=$(cat $Y/mid); sd(){ grep -F "\"id\":$M3," $1 | jq -r '[.start_date,.due_date]|join(" ")'; }
{ hdr; cat $Y/4a.txt | grep -E "^(만듦|합계|exit=)"; cat $Y/4b.txt; cat $Y/6b.txt
echo "count_before=$(grep -c . $Y/tg-before.txt) count_after=$(grep -c . $Y/tg-after.txt)"; echo "dates_before=$(sd $Y/tg-before.txt) dates_after=$(sd $Y/tg-after.txt)"
sed "/\"id\":$M3,/s/\"due_date\":\"[0-9-]*\"/\"due_date\":\"2099-01-01\"/" $Y/tg-before.txt > $Y/ctl-d.txt; { cat $Y/tg-before.txt; echo '{"id":0,"title":"qa-ctl"}'; } > $Y/ctl-c.txt
echo "count_ctl=$(grep -c . $Y/ctl-c.txt) dates_ctl=$(sd $Y/ctl-d.txt)"   # 날짜만 바꾼 사본·마일스톤 하나 더한 사본
echo "desc_changed=$(cmp -s $Y/desc-before.txt $Y/desc-after.txt && echo 0 || echo 1) desc_link=$(grep -cE "/-/issues/[0-9]+" $Y/desc-after.txt)"
echo "intake_l1=$(grep -c 'L1' $Y/5-intake.md) takeover_lines=$(grep -c '^그룹 \|^조건 [1-6] \|^받아 쓰기:' $Y/5-intake.md)"
sd3=$(git -C $RUN/qa/f16/ws/docs show HEAD:qa-plan.toml | python3 -c 'import sys,tomllib;w=[x for x in tomllib.loads(sys.stdin.read())["work_packages"] if x["slug"].endswith("-three")][0];print(w["start"],w["due"])')
echo "row=$sd3 intake_start=$(grep -cF "${sd3% *}" $Y/5-intake.md) intake_due=$(grep -cF "${sd3#* }" $Y/5-intake.md)"; echo "side_before: $(cat $Y/side-before.txt)"; echo "side_after: $(cat $Y/side-after.txt)"
echo "gg_before=$(cat $Y/gg-before.txt) gg_after=$(cat $Y/gg-after.txt) tg_after=$(grep -c "\"title\":\"qa$R-" $Y/tg-after.txt)"
W=$Y/5-writes.log; echo "w_blocked=$(grep -c '^BLOCKED' $W) w_issues=$(grep -cE '^gw POST projects/[^ ]*/issues$' $W) w_desc=$(grep -c "^gw PUT groups/[^ ]*/milestones/$M3\$" $W) w_push=$(grep -c '^gpush ' $W) w_other=$(grep -vcE '^(gw (POST|PUT) |gpush )' $W)"; } > $RUN/qa/f18/S7.txt 2>&1
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1, AC2 | bash: B0, B1 | [없음 아님] `verify_exit=0`, `_ac1_ _ac2_ _ac3_ `, `bad=0` | 빠진 번호의 AC는 미확인. AC1 열세 사례·읽기 실패 exit 3·설정 없음 exit 2·8줄, AC2 경계는 이 행이 원본 | 없음 | f18-S1 |
| 2 | AC3 | bash: B2 | [양성] head 줄 `heads=1`·여섯 글자 각 ≥1, `345b6ed` 줄 `heads=` 뒤 값이 1 미만이고 여섯 글자가 모두 그 줄에서 사라짐(기준 판 대조), `sr_exit=0` | `sr_exit=1`이면 `sr.txt`를 증거로 | 없음 | f18-S2 |
| 3 | AC3 | bash: B2 끝 줄 | [없음 아님] 대조 `0`이어야 함(절 자르기가 다음 `## `에서 멈춤. 1이면 #2 head 셈 미확인) | | 없음 | f18-S2 |
| 4 | AC4 | bash: B3, 마스터: B4 | [없음 아님] S3 `base: 계획 파일 판 5: 이상 없음 exit=0`(4→5판 `check --base`, `changed` = 그 판 실제 변경 키), 판 5 검사 `계획 파일 판 5: 이상 없음`·`exit=0`, `b3=0`(B3 블록 exit, 아니면 push 0), `4a`에 `만듦 qa<R>-three`·`exit=0`, `4b` 첫 줄 `[]`(그 마일스톤 `id`의 원장 없음), 이어서 도구 출력 8줄 = `그룹 <TG>`, `조건 1 예`~`조건 6 예` 여섯 줄, `받아 쓰기: 예 (L1 + 착수안 컨펌)`, 그 뒤 `exit=0` | 시험 설정 실행 전 대조는 F-PL-16 #2(아니면 멈춤) | F-PL-16 #2 멈춤 | f18-S7 |
| 5 | AC4 | 마스터·사용자: B5, 실행자: B7 | [없음 아님] `5-intake.md`에 단계 `L1`, `takeover_lines=8`(`그룹` 줄 포함), `intake_start`≥1·`intake_due`≥1, 사용자 컨펌 문구. 쓰기 로그: `w_blocked=0`, `w_issues` = `td` 뒤 − 앞(#12), `w_desc=1`, `w_push`≥1, `w_other=0`(로그 형식 확인일 뿐. 래퍼 밖 쓰기의 대조는 과제 쪽 앞뒤 #9·#11) | 사용자가 일정을 바꾸자고 하면 0단계 멈춤이 기대(3.2), 이 측정은 다시 | #4 실패 | f18-m5 |
| 6 | AC4 | 마스터: B6, 실행자: B7 `desc_*` | [양성] `desc_changed=1`·`desc_link`≥1(같은 앞뒤 비교가 설명 변경을 잡음, 원장 링크), `6b` 첫 줄 원장 iid 한 개 | | #5 실패 | f18-S7 |
| 7 | AC4 | B7 `count_*`·`dates_*` | [없음] `count_before` = `count_after`, `dates_before` = `dates_after`(그룹 마일스톤을 새로 만들지 않고 날짜를 안 바꿈). 대조: #13 | | #5 실패 | f18-S7 |
| 8 | AC4 | B7 `6b` | [없음 아님] `조건 6 아니오 이미 당김 doc#<iid>`(#6의 iid), 끝 줄 `받아 쓰기: 아니오 (조건 6)`, `exit=1`·`rc=1` | | #5 실패 | f18-S7 |
| 9 | AC4 | B7 `gg_*` | [없음] `gg_before=0 gg_after=0`(과제 그룹 합성 제목 수 앞뒤 0, 파일에는 수 하나만). 대조: #10 | | F-PL-16 #2 멈춤 | f18-S7 |
| 10 | AC4 | B7 `4a`·`tg-after` | [양성] `만듦 qa<R>-three`, `tg_after=3`(같은 접두사 거르기가 시험 그룹의 합성 마일스톤을 잡음) | | #4 실패 | f18-S7 |
| 11 | AC4 | B7 `side_*` | [없음] 과제 문서 저장소의 합성 제목(`qa<R>`) issue 수 `gd` 앞뒤 `0`(측정 중 사람·마스터가 과제 doc에 다른 issue를 만들어도 영향 없음), `dst` 앞뒤 `0`(0단계가 과제 쪽에 issue·기록 파일을 만들지 않음, 기록은 시험 clone 안, 명세 F-PL-16 3.5). 대조: #12 | `dst`가 앞에서 0이 아니면 준비 결함으로 멈춤 | #5 실패 | f18-S7 |
| 12 | AC4 | B7 `side_*` | [양성] 시험 원장 저장소 `td` 뒤 > 앞(같은 `sc`가 0단계의 새 문서 issue·원장(제목에 slug `qa<R>-three`)을 잡음. 같으면 #11 미확인) | | #5 실패 | f18-S7 |
| 13 | AC4 | B7 `*_ctl` | [양성] `count_ctl` = `count_before`+1(마일스톤 하나 더한 사본을 같은 `grep -c`가 잡음), `dates_ctl` ≠ `dates_before`(날짜만 바꾼 사본을 같은 `sd`가 잡음). 하나라도 아니면 #7 미확인 | | #5 실패 | f18-S7 |

## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC1 | #1 테스트, #4·#8(구동 판정 줄) |
| AC2 | #1 테스트 |
| AC3 | #2·#3 |
| AC4 | #4~#13 |

시나리오 13행, QA 판정 1회.
