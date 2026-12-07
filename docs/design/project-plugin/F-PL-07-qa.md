# F-PL-07 QA 시나리오

- 상태: `draft`
- 작성: 2026-11-20, QA 역할(Sonnet 5.5, 직접 읽기). 입력: [F-PL-07.md](F-PL-07.md) 5절 AC 표(docs `8211e8c`), 변경 전 기준 project `ce30217`. 형식 참고 [F-PL-06-qa.md](F-PL-06-qa.md).
- AC 문장 원본은 명세 5절에 있습니다. 이 문서에는 AC ID와 절차만 적습니다. 상한 15,000자(`wc -m`).
- 다루는 AC: QA 시나리오 AC1~AC8(S1~S8), 구동 측정 AC15~AC18(S9~S12). 테스트 AC9~AC14는 4단계 AC ID 검사가 잽니다(이 문서에서 뺌).
- AC15~AC17은 7단계 판정 뒤 두 번째 문서 branch head에서 잽니다. 원장 본문은 `마스터:`가 받습니다.
- 외부 도구 출력 줄 사례: 없음(이 문서의 시나리오는 규칙 문서·산출물 글자만 읽음. `verify` 출력 줄은 테스트 AC 몫).

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정 project head worktree, `$H` 그 head(40자), `$D` 두 번째 문서 branch head worktree(S9~S11), `$DH` 그 head(40자), `$L` 원장 본문 파일(S10·S11), `$RUN` 실행 폴더(`pwd -P`). `BC=ce30217`은 변경 전 기준입니다.
- `마스터:` `$L` 받기(원장 GET)와 `$P`·`$D` 원격 받기만. 준비 블록과 worktree 만들기는 실행자가 돌립니다.
- **셸:** 명령 칸은 모두 `bash`. 준비 블록을 돌린 같은 세션에서 각 시나리오를 `{ …; } > $RUN/qa/S<n>.txt 2>&1`로 감쌉니다. 실패한 시도는 `S<n>.txt.try<n>`으로 남깁니다.
- **판정 head:** 준비 블록의 확인이 하나라도 실패하면(`rev-parse` 불일치, `status --porcelain --ignored` 비어 있지 않음, `$D`도 같음) 전 시나리오가 미확인입니다. 저장소 파일은 고치지 않습니다. 합성 파일은 `$RUN/qa/ctl/`에 둡니다.
- **grep 세는 법:** 출력 **줄 수**(`g`가 첫 칸에 찍음). "1"은 1줄 이상, "0"은 0줄. "0" 기대 행은 `$BC`(또는 합성 파일)에서 같은 명령이 1 이상이어야 잰 것입니다. 안 나오면 그 행은 미확인입니다.
- **diff 세는 법:** 새 파일(`--- /dev/null`)은 `+` 줄 전부, `--name-only`·`--stat`에는 한 줄로 셉니다. 지운 파일(`+++ /dev/null`)은 `-` 줄만 있어 `+` 줄 검사에 안 걸리고 `--name-only`·`--stat`에는 한 줄로 셉니다. `+++ <경로>` 머리 줄은 패턴에 안 걸립니다.
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따릅니다. 이 문서의 판정은 QA 1회입니다.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1; BC=ce30217; mkdir -p $RUN/qa/ctl
git -C $P rev-parse HEAD; echo "H=$H"; git -C $P status --porcelain --ignored; git -C $P cat-file -t $BC
git -C $D rev-parse HEAD; echo "DH=$DH"; git -C $D status --porcelain --ignored   # S9~S11만
g(){ git -C $P grep -n -F -e "$3" $1 -- "$2" > $RUN/qa/.t; printf '%s\t%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3"; cat $RUN/qa/.t; }
gd(){ git -C $D grep -n -F -e "$2" $DH -- "design/project-plugin/deliverables/$1" > $RUN/qa/.t; printf '%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2"; }
```

## 실행자 절차

### S1 — AC1 (bash)

```bash
f=milestone/stages/8-9-close.md
for r in HEAD $BC; do
 g $r $f '<영역>/deliverables/'
 g $r $f '`[docs] design`/`deliverables/`'
 g $r $f '영역마다 처음 보는 사람이 읽고 이해할 수 있는 산출물 문서를 **하나**'
done
```

- 기대(HEAD): 1, 1, 0. 대조(`$BC`): 세 번째 행 1줄 이상. 아니면 미확인.

### S2 — AC2 (bash)

```bash
g HEAD milestone/stages/1-design.md '요구 쪽'
g HEAD milestone/stages/1-design.md '첫 문서 MR'
g HEAD milestone/stages/8-9-close.md 'trace.py'
```

- 기대: 1, 1, 1.

### S3 — AC3 (bash)

```bash
T=milestone/templates
git -C $P ls-tree --name-only HEAD $T/area-deliverables.md | wc -l      # 0
git -C $P ls-tree --name-only $BC $T/area-deliverables.md | wc -l       # 대조 1
for n in business-analysis requirements function-comparison improved-process traceability; do g HEAD $T/deliverables-requirements.md "$n.md"; done
for n in architecture screens programs database manual unit-tests; do g HEAD $T/deliverables-area.md "$n.md"; done
for t in '## 1. 이것은 무엇인가' '## 2. 구성도' '## 3. 외부와 주고받는 것' '## 1. 메뉴 구조' '## 2. 화면별 항목' '## 3. 바뀐 화면' '## 1. 기능 목록' '## 2. 내부 구조' '## 3. 흐름' '## 4. 인터페이스' '## 1. 테이블' '## 1. 사용자' '## 2. 운영자' '## 결과'; do g HEAD $T/deliverables-area.md "$t"; done
for f in requirements area; do g HEAD $T/deliverables-$f.md '해당 없음 — '; done
```

- 기대: `area-deliverables.md` 0(대조 1), 나머지 모든 행 1. 5종·6종 이름이 한 줄에 몰려 있어도 행마다 따로 셉니다. 대조가 1이 아니면 미확인.

### S4 — AC4 (bash)

```bash
PAT='SF-[A-Z]{2}[0-9]'; cd $P
printf 'SF-AD1 스마트공장\n| 산출물 | 필수 |\n| --- | --- |\n| a | b |\n' > $RUN/qa/ctl/pos4.md
echo "① 실측"; git diff -U0 $BC..$H | grep '^+' | grep -cE "$PAT"; git diff -U0 $BC..$H | grep '^+' | grep -cF 스마트공장
echo "① 대조"; sed 's/^/+/' $RUN/qa/ctl/pos4.md | grep '^+' | grep -cE "$PAT"; sed 's/^/+/' $RUN/qa/ctl/pos4.md | grep '^+' | grep -cF 스마트공장
H2(){ while IFS= read -r f; do awk 'p~/^\|/ && /^\| *:?-/{print p} {p=$0}' "$f"; done | tr '|' '\n' | sed 's/^ *//;s/ *$//' | grep -cxE '필수|선택|양식 ?번호'; }
echo "② 실측"; git -c core.quotepath=false diff --name-only --diff-filter=d $BC..$H | H2
echo "② 대조"; echo $RUN/qa/ctl/pos4.md | H2
```

- 기대: ① 실측 0·0, 대조 1·1. ② 실측 0, 대조 1. 지운 파일은 `--diff-filter=d`로 빠집니다(내용 없음). 대조가 1이 아니면 미확인.

### S5 — AC5 (bash)

```bash
g HEAD milestone/README.md 'REQ-<번호>'
g HEAD milestone/templates/design-spec.md '- 요구사항:'
```

- 기대: 1, 1.

### S6 — AC6 (bash)

```bash
for n in '마스터 값 검사' '2>&1' 'merge commit SHA'; do g HEAD milestone/stages/8-9-close.md "$n"; done
g HEAD council/minutes.md '단위 테스트'
g HEAD council/minutes.md '승인 뒤 `.runs/<slug>/` **전체**를 지운다'
g $BC council/minutes.md '승인 뒤 `.runs/<slug>/` **전체**를 지운다'
```

- 기대: 1, 1, 1, 1, 1, 대조(`$BC`) 1(29행). "`.runs/<slug>/` 전체 줄"은 `$BC` 29행 문장이 그대로인지로 읽습니다. QA는 `단위 테스트` 줄이 원문 삭제 경계(원출력은 회의 폴더에 커밋하지 않음)와 맞는지 원문으로 판정합니다.

### S7 — AC7 (bash)

```bash
i=council/isolation.md
git -C $P grep -n '^| 영역 산출물 리뷰' HEAD -- $i | grep -cF '이번에 바뀐'
git -C $P grep -n '^| 1단계 설계 리뷰' HEAD -- $i | grep -cF '요구 쪽'
git -C $P grep -n '^| 영역 산출물 리뷰' $BC -- $i | grep -cF '이번에 바뀐'   # 대조
```

- 기대: 1, 1. 대조: 행을 못 찾은 경우(0)와 구분하려고 `git -C $P grep -c '^| 영역 산출물 리뷰' HEAD -- $i`가 1인지도 남깁니다. 0이면 미확인.

### S8 — AC8 (bash)

```bash
git -C $P grep -n 'deliverables\.md' HEAD -- . > $RUN/qa/S8.hits; git -C $P grep -n 'deliverables\.md' $BC -- . > $RUN/qa/S8.base
for x in S8.hits S8.base; do grep -vcF ':milestone/stages/8-9-close.md:' $RUN/qa/$x; done
grep -F ':milestone/stages/8-9-close.md:' $RUN/qa/S8.hits | grep -vcF '옛 <영역>/deliverables.md'
grep -cF ':milestone/stages/8-9-close.md:' $RUN/qa/S8.hits
g HEAD milestone/templates/handoff.md '<영역>/deliverables/'
git -C $P diff --stat $BC..$H -- harness/checks/mr_body.py ci/ | wc -l
git -C $P diff --stat $BC..$H -- milestone/stages/8-9-close.md | wc -l   # 대조
```

- 기대: 8-9-close 밖 줄 HEAD 0(대조 `S8.base` 1 이상), 8-9-close 줄 중 `옛 <영역>/deliverables.md` 없는 줄 0, 8-9-close 줄 수 ≥1, handoff 1, `mr_body.py`·`ci/` stat 0줄(새·지운 파일도 한 줄로 나오므로 비어야 함). 대조 stat 1줄 이상. QA는 8-9-close 줄이 "옛 …은 …로 옮겼다"는 전환 문장인지 원문으로 판정합니다.

### S9 — AC15 구동 측정 (bash)

```bash
d=design/project-plugin/deliverables
for p in '## 1. 이것은 무엇인가' '## 2. 구성도' '## 변경 이력' '옛 deliverables.md에서 옮김' '- 기준:'; do gd architecture.md "$p"; done
for p in '## 1. 기능 목록' '## 2. 내부 구조' '## 3. 흐름' '## 변경 이력' 'project!22 → 17fc7e1' '- 기준:'; do gd programs.md "$p"; done
for p in '## 1. 사용자' '## 2. 운영자' '옛 deliverables.md에서 옮김'; do gd manual.md "$p"; done
for f in screens database; do gd $f.md '해당 없음 — '; done
for p in '## 결과' '| AC ID | 테스트 이름 | 기준 SHA |'; do gd unit-tests.md "$p"; done
git -C $D ls-tree $DH -- design/project-plugin/deliverables.md | wc -l                  # 0
git -C $D ls-tree $DH -- $d/architecture.md | wc -l                                      # 대조 1
git -C $D log --oneline --diff-filter=D $DH -- design/project-plugin/deliverables.md | wc -l   # 대조 1
```

- 기대: 표의 모든 행이 1줄 이상(명세 5절 머리 규칙: "1"은 1개 이상), `deliverables.md` 0. 대조: 같은 형태 ls-tree가 1, 옛 파일 삭제 이력 1. 대조가 안 나오면 "없음" 행은 미확인.

### S10 — AC16 구동 측정 (bash)

```bash
F=$(printf '\140\140\140'); cd $RUN/qa/ctl
printf '## 2. 구성도\n%stext\nclassDiagram\n%s\n' "$F" "$F" > c16a.md
printf '## 2. 구성도\n%smermaid\nclassDiagram\n%s\n' "$F" "$F" > c16b.md
cnt(){ awk -v F="$F" -v sec="## 2. 구성도" -v all="$2" -v kw="$1" 'index($0,"## ")==1{s=all||($0==sec)} index($0,F"mermaid")==1{m=1;next} index($0,F)==1{m=0} s&&m&&$0~("^[[:space:]]*" kw){n++} END{print n+0}'; }
echo "대조"; cnt classDiagram 1 < c16a.md; cnt classDiagram 1 < c16b.md
sh(){ git -C $D show $DH:design/project-plugin/deliverables/$1; }
echo "실측"; sh architecture.md | cnt flowchart 0; sh programs.md | cnt classDiagram 1; sh programs.md | cnt sequenceDiagram 1
: > ref.all; for f in architecture programs manual unit-tests; do
 sh $f.md | grep -qF '해당 없음 — ' && { echo "$f 해당 없음(건너뜀)"; continue; }
 sh $f.md | grep -m1 '^- 기준:' | grep -oE 'project@[0-9a-f]{7}' | cut -d@ -f2 | sort -u > ref.$f
 echo "$f 기준 SHA7 $(wc -l < ref.$f | tr -d ' ')개"
done
awk -F'|' '/^### MR별 판정 head/{f=1;next} /^#/{f=0} f{r=$2;h=$4;gsub(/[` ]/,"",r);gsub(/[` ]/,"",h); if(r=="project")print substr(h,1,7)}' "$L" | sort -u > led.txt
wc -l < led.txt; for f in ref.*; do diff $f led.txt > /dev/null; echo "$f diff=$?"; done
sed '1s/^./z/' led.txt > led2.txt; diff ref.programs led2.txt > /dev/null; echo "대조 diff=$?"
```

- 기대: 대조 0, 1. 실측 flowchart ≥1(`## 2. 구성도` 절 안), classDiagram ≥1, sequenceDiagram ≥1. `led.txt` 줄 수 ≥1, 해당 없음 아닌 문서마다 `diff=0`(기준 줄 SHA7 목록 = 원장 project 행 SHA7 목록). 대조 `diff=1`. 대조가 어긋나거나 `led.txt`가 비면 미확인.
- 원장 `### MR별 판정 head` 열은 `저장소|MR|head|관계`(head `$4`). 이 영역 MR이 원장에 없는 저장소(다른 저장소 행)는 `project`만 비교합니다.

### S11 — AC17 구동 측정 (bash)

```bash
cd $RUN/qa; python $P/harness/checks/trace.py build --design "$D/design" --ledger "$L" > t.md; echo "exit=$?"
a=$(grep -cE '^\| [^|]+ \| F-[A-Z]{2,4}-[0-9]{2,} \|' t.md); b=$(awk '/^\|/{if(!t){t=1;ok=($0~/증거 종류/);next}} !/^\|/{t=0} t&&ok&&match($0,/^\| `F-[A-Z]+-[0-9]+-AC[0-9]+`/){print substr($0,RSTART+3,RLENGTH-4)}' "$D"/design/*/F-[A-Z][A-Z]*-[0-9][0-9].md | sort -u | wc -l); echo "표 $a / 기대 $b"
awk -F'|' '$4~/AC[0-9]/{gsub(/[` ]/,"",$4);gsub(/ /,"",$8);print $4,$8}' t.md | sort > t.txt
awk -F'|' '/^## AC 판정 표/{f=1;next} /^#/{f=0} f&&$2~/AC[0-9]/{gsub(/[` ]/,"",$2);gsub(/ /,"",$7);print $2,$7}' "$L" | sort > l.txt
wc -l < l.txt; wc -l < t.txt; join l.txt t.txt | wc -l
join l.txt t.txt | awk '$2!=$3' | wc -l; join -v1 l.txt t.txt | wc -l
sed '1s/ .*/ XX/' l.txt > l2.txt; join l2.txt t.txt | awk '$2!=$3' | wc -l
join -v1 <(sed '1s/^[^ ]*/0ZZ/' l.txt) t.txt | wc -l
git -C $P status --porcelain --ignored | wc -l
```

- 기대: `exit=0`. `표 a`=`기대 b`. `l.txt`·`t.txt`·`join` 줄 수 ≥1(`l.txt`가 비어도 `join`이 0이 되므로 이 양성 확인이 필요). 불일치 0, `join -v1`(원장에만 있는 AC) 0. 대조: `l2.txt` 불일치 1, `0ZZ` 행 `join -v1` 1. `$P` status 0줄(trace.py가 `$P`에 쓰지 않음). 대조가 안 나오거나 `l.txt`가 비면 미확인.
- 원장 `## AC 판정 표`는 AC가 `$2`, 판정이 `$7`입니다.

### S12 — AC18 구동 측정 (bash)

```bash
cd $P; wc -m skills/milestone/SKILL.md
git diff --name-only $BC..$H -- milestone/stages/ | grep -E '/[0-9][0-9-]*-[a-z]+\.md$' > $RUN/qa/S12.stages; cat $RUN/qa/S12.stages
while read -r f; do
 { echo milestone/README.md; echo $f; head -1 $f | grep -oE '\]\([^)#]+\.md' | sed 's/^](//' | python3 -I -c 'import sys,os;d=os.path.dirname(sys.argv[1]);[print(os.path.normpath(os.path.join(d,l.strip()))) for l in sys.stdin]' $f; } | sort -u > $RUN/qa/S12.lst
 for x in $(cat $RUN/qa/S12.lst); do [ -f $x ] || echo "MISSING $x"; done
 echo "$f $(cat $(cat $RUN/qa/S12.lst) | wc -m)"
done < $RUN/qa/S12.stages
```

- 기대: `SKILL.md` ≤3,500. 바뀐 단계 파일마다 합계 ≤30,000. `MISSING`이 있거나 첫 줄이 `함께 읽음:`이 아닌 단계는 미확인. 바뀐 단계 파일이 0개면 합계 행 없음(SKILL.md만 판정).

시나리오 12개(S1~S12), QA 판정 1회.

## 명세 빈칸

| # | AC | 빈칸 | 상태 | 심각도 제안 |
| --- | --- | --- | --- | --- |
| 1 | AC6 | "`.runs/<slug>/` **전체** 줄 그대로"의 줄이 어느 줄인지 적히지 않음 | S6이 `$BC` `minutes.md` 29행 문장을 기준으로 읽음 | minor |
| 2 | AC15 | 패턴 표가 "각 1"과 "각 ≥ 1"을 섞어 씀 | 5절 머리 규칙("1은 1개 이상")대로 모두 1줄 이상 | minor |
