# F-PL-22 QA 시나리오

- 상태: `draft` (r6: `pa`는 템플릿 "쓰기 직전에" 줄. r5: "쓰기 직전에" 문단. r4: README 문단 하나)
- 작성: 2026-11-30, QA 역할(1단계 작성). 입력: [F-PL-22.md](F-PL-22.md) 2~5절, 착수안 묶음 C, L2 리포트 지적 G. AC 문장 원본은 명세 5절. 상한 15,000자.
- 공통 규칙·B0은 [F-PL-23-qa.md](F-PL-23-qa.md) "공통 규칙". `X=$RUN/qa/f22`. GitLab 쓰기 없음(테스트는 합성 원장·합성 스냅숏·가짜 glab).
- 외부 도구 출력 줄: 테스트 결과 줄은 [F-PL-14-qa.md](F-PL-14-qa.md) 머리. GitLab MR 목록 JSON은 테스트 픽스처(합성)라 이 시나리오가 직접 읽지 않는다.
- 원장 템플릿 파일은 `milestone/templates/milestone-ledger.md`(명세의 "원장 템플릿"). 스키마 블록 = `스키마 <n>:` 줄부터 머리 주석 끝 `-->` 앞까지.

## 블록

B1 (규칙 원문):
```bash
. $RUN/qa/fn.sh; X=$Q/f22; mkdir -p $X; S=milestone/stages; L=milestone/templates/milestone-ledger.md; M=milestone/deliverables.md; GW=rules/git-workflow.md
hd(){ git -C $P show $1:$L | awk '/^-->$/{exit} 1'; }; blk(){ git -C $P show $1:$L | awk '/^스키마 /{f=1} /^-->$/{f=0} f'; }
sl(){ grep -F '**순서와 닫는 조건:**' | awk '{gsub(/\. /,".\n")}1' | sed 's/^ *//'; }
sn(){ f=$X/sn-${1:0:7}.txt; git -C $P show $1:$M | sl > $f; printf '%s/%s/%s od=%s im=%s lb=%s' $(grep -c '^두 번째 문서 MR의 Draft는' $f) $(grep '^두 번째 문서 MR의 Draft는' $f | grep -F '구현 MR이 모두 merge된 뒤' | grep -cF '푼다') $(grep -cF '두 번째 문서 MR의 Draft' $f) $(grep -cF '리뷰를 끝낸 뒤 Draft를 푼다' $f) $(grep -cF '구현 MR의 Draft' $f) $(grep -F '두 번째 문서' $f | grep -cF deliverables); }
o(){ a=$(grep -b -o -F -e '--ledger-file' $1 | head -1 | cut -d: -f1); b=$(grep -b -o -F PUT $1 | head -1 | cut -d: -f1); printf 'ord=%s ex=%s nz=%s np=%s' $([ -n "$a" ] && [ -n "$b" ] && [ $a -lt $b ] && echo 1 || echo 0) $(grep -cF exit $1) $(grep -cF '0이 아니면' $1) $(grep -cF 'PUT하지 않' $1); }
pq(){ cat > $1.all; printf 'pa_n=%s ' $(grep -c -F '쓰기 직전에 본문을 다시 받아' $1.all); grep -F '쓰기 직전에 본문을 다시 받아' $1.all | head -1 > $1; o $1; }
pa(){ git -C $P show $1:milestone/templates/milestone-ledger.md | pq $X/pa-${1:0:7}.txt; }
{ hdr; for r in $H $BC; do printf '%s btk=%s rd=%s l2=%s ab=%s cl=%s mg=%s gw=%s sn=%s %s\n' ${r:0:7} $(hd $r | grep -cF '백틱 없이') $(g $r milestone/README.md --ledger-file) $(g $r $S/2-ledger.md --ledger-file) \
 $(g $r $S/2-ledger.md '흡수:') $(g $r $S/2-ledger.md Closes) $(g $r $S/2-ledger.md 'merge 뒤') $(git -C $P show $r:$GW | awk '/^## 1\./{f=1;next} /^## /{f=0} f' | grep -cF '두 번째 문서') "$(sn $r)" "$(pa $r)"; done
blk $H > $X/blk-h.txt; blk $BC > $X/blk-b.txt; echo "blk_lines=$(wc -l < $X/blk-b.txt | tr -d ' ')"; cmp -s $X/blk-h.txt $X/blk-b.txt; echo "schema_cmp=$?"
sed '2s/$/ \/ 진행/' $X/blk-b.txt > $X/blk-ctl.txt; cmp -s $X/blk-ctl.txt $X/blk-b.txt; echo "schema_ctl=$?"
printf -- '- **순서와 닫는 조건:** 가. 두 번째 문서 MR의 Draft는 덮는 구현 MR이 모두 merge된 뒤 마스터가 푼다. 나.\n' > $X/ctl.md; echo "ctl_sn=$(sl < $X/ctl.md | grep '^두 번째 문서 MR의 Draft는' | grep -F '구현 MR이 모두 merge된 뒤' | grep -cF '푼다')"
printf -- '- 예: --ledger-file 로 검사, exit 0이 아니면 PUT하지 않는다.\n- 원장 쓰기: 쓰기 직전에 본문을 다시 받아 -X PUT 한 뒤 --ledger-file 검사, exit 0이 아니면 PUT하지 않는다.\n' | { echo "ctl_ord=$(pq $X/ctl-ord.txt)"; }; } > $X/S1.txt 2>&1
```

B2: `{ . $RUN/qa/fn.sh; X=$Q/f22; hdr; cat $Q/verify.exit; ac f_pl_22; } > $X/S2.txt 2>&1`

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1, AC3, AC4, AC5, AC6 | bash: B0, B2 | [없음 아님] `verify_exit=0`, `_ac1_ _ac3_ _ac4_ _ac5_ _ac6_`, `bad=0` | 빠진 번호의 AC는 미확인. 사례(백틱 head·`진행`·`project-flow!8`·`통과?`·형식 줄 없음·`같다` exit 2, G7 exit 1, glab·git 호출 0, `--from-snapshot`과 같은 줄 / AC 행 없음·일감 없음 exit 1·issue 머리 틀림 exit 2·빈 판정 exit 0 / G14·G15 각 사례(`["docs"]`만이면 `(G15)` 1줄·`판정 못 함` 1줄)·GET 하나·스냅숏 판 1 / 설정 메시지 셋·exit `<base>`와 같음 / 흡수 안내 줄)는 테스트가 원본 | 없음 | f22-S2 |
| 2 | AC2, AC6, AC7 | bash: B1 head 줄 | [양성] `btk`≥1, `rd`≥1, `l2`≥1, `ab`≥1, `cl`≥1, `mg`≥1, `gw`≥1, `sn=1/1/<n>`(`<n>`≥1), `od=0`, `im`≥1, `lb`≥1, `pa_n=1`, `ord=1`·`ex`≥1·`nz`≥1·`np`≥1(원장 템플릿의 "쓰기 직전에 본문을 다시 받아" 줄 전체) | `pa_n=0`이면 `ord` 미확인 | 없음 | f22-S1 |
| 3 | AC2, AC6, AC7 | B1 `c6dcf0a` 줄 | [없음] `btk=0`, `rd=0`, `l2=0`, `ab=0`, `gw=0`, `ord=0`. 대조: #2, #8 | | 없음 | f22-S1 |
| 4 | AC7 | B1 `c6dcf0a` 줄 `sn` | [base] `od=1`(옛 글자 `리뷰를 끝낸 뒤 Draft를 푼다` 기준 판 1 — 같은 셈의 양성 대조), `sn` 셋째 값 `0` `[없음]` 대조: #2, #7 | 기준 판의 "사람은 … merge된 뒤 두 번째 문서 MR을 merge한다"는 이 글자에 걸리지 않음(명세 AC7) | 없음 | f22-S1 |
| 5 | AC2 | B1 `blk_lines`·`schema_cmp` | [없음 아님] `blk_lines`≥7(블록이 잘림), `schema_cmp=0`(head 블록 = 기준 판 블록 바이트 같음) | `blk_lines=0`이면 자르기 실패로 미확인 | 없음 | f22-S1 |
| 6 | AC2 | B1 `schema_ctl` | [양성] `schema_ctl=1`(값 하나를 더한 사본을 같은 `cmp`가 다름으로 잡음. 0이면 #5 미확인) | | 없음 | f22-S1 |
| 7 | AC7 | B1 `ctl_sn`(합성 문장) | [양성] `ctl_sn=1`(같은 자르기·셈이 양성을 잡음) | | 없음 | f22-S1 |
| 8 | AC2 | B1 `ctl_ord`(앞 문단에 바른 `--ledger-file` 예, 원장 쓰기 문단은 PUT 먼저인 두 문단 합성 글, 같은 `pq`) | [양성] `pa_n=1 ord=0`(`ord=1`이면 #2의 `ord` 미확인) | | 없음 | f22-S1 |

## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC1 | #1 테스트 |
| AC2 | #2·#3, #5·#6, #8 |
| AC3 | #1 테스트 |
| AC4 | #1 테스트 |
| AC5 | #1 테스트 |
| AC6 | #1 테스트, #2·#3 |
| AC7 | #2·#3, #4, #7 |

시나리오 8행, QA 판정 1회. 구동 측정 AC 없음(모두 테스트·규칙 원문).
