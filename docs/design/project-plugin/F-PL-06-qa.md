# F-PL-06 QA 시나리오

- 상태: `draft` (r4: 7단계 QA D1 Q3① 기대값. r3: 명세 r5에 맞춤)
- 작성: 2026-11-19, QA 역할(Sonnet 5.5, 직접 읽기). 입력: [F-PL-06.md](F-PL-06.md) r5 5절 AC 표·부록 A, 변경 전 기준 규칙 project `5bf6e95`, [F-PL-04.md](F-PL-04.md) AC3, 형식 참고 [F-PL-05-qa.md](F-PL-05-qa.md).
- AC 문장 원본은 명세 5절에 있습니다. 이 문서에는 AC ID와 절차만 적습니다. 상한 15,000자(`wc -m`).
- 다루는 AC: QA 시나리오 AC1~AC8·AC10, 구동 측정 AC9·AC11, 그리고 F-PL-04 AC3(S12). F-PL-03 AC26·AC35는 다루지 않습니다.
- 외부 도구 출력 줄 사례: 없음(이 기능은 규칙 문서 변경).

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정할 project MR head의 worktree, `$H` 그 판정 head(40자), `$D` 문서 저장소 worktree(첫 문서 MR 반영본), `$DB` 문서 저장소 변경 전 rev, `$RUN` 실행 폴더(`pwd -P`). `B=5bf6e95`은 변경 전 기준입니다.
- `마스터:` project·문서 저장소에서 판정 head를 fetch해 둡니다(원격 받기). `$P`·`$D` worktree는 실행자가 만듭니다.
- **실행자가 모든 단계를 돌립니다.** 준비 블록도 실행자 몫입니다(명세 3.6). 저장소 파일은 고치지 않습니다. 판정자 묶음은 목록 대신 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따릅니다.
- **셸:** 모든 명령 블록의 명령 칸은 `bash`입니다. 준비 블록을 돌린 같은 bash 세션에서 각 블록을 `{ … ; } > $RUN/qa/S<n>.txt 2>&1`로 감쌉니다. 실패한 시도의 출력은 지우지 않고 `S<n>.txt.try<n>`으로 남깁니다.
- **판정 head:** `git -C $P rev-parse HEAD`가 `$H`와 같고 `git -C $P status --porcelain --ignored`가 빈 출력일 때만 돌립니다. 다르면 전 시나리오가 미확인입니다. 모든 측정은 `HEAD`와 `$B` 두 rev에 **같은 명령**으로 합니다.
- **grep 세는 법:** `git grep -n -F`의 출력 **줄 수**입니다. "0"은 0줄, "1"은 1줄 이상입니다. 출력 줄은 `rev:파일:줄번호:원문`이고 판정을 위해 원문을 남깁니다. 절 안에서 찾는 경우(`s`)는 그 절만 잘라 같은 방식으로 셉니다.
- **"0" 기대 대조:** "0"을 기대하는 모든 행은 같은 명령을 `$B`에서 돌려 1줄 이상 잡혀야 합니다. 안 잡히면 그 행은 미확인입니다. 예외 둘은 다른 명령으로 대조하고 그 자리에 적습니다: S4 `하네스`, S10 CP-13.
- **diff 읽기:** 새 파일(`--- /dev/null`)과 지운 파일(`+++ /dev/null`)은 `--stat`에도 한 줄로 나오므로 빈 출력이 아니게 됩니다. S4의 `draft_gate.py` stat에서 이 줄이 나오면 실패로 셉니다. `--name-only`도 새 파일·지운 파일을 경로 한 줄로 셉니다.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; B=5bf6e95; mkdir -p $RUN/qa
git -C $P rev-parse HEAD; echo "H=$H"; git -C $P status --porcelain --ignored; git -C $P cat-file -t $B
g(){ git -C $P grep -n -F -e "$3" $1 -- "$2" > $RUN/qa/.t; printf '%s\t%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3"; cat $RUN/qa/.t; }
sec(){ git -C $P show "$1:$2" | awk -v h="$3" 'index($0,h)==1{f=1;match(h,/^#+/);L=RLENGTH;print NR"\t"$0;next} f{if(match($0,/^#+ /)&&RLENGTH-1<=L)exit; print NR"\t"$0}'; }
s(){ sec "$1" "$2" "$3" | grep -F -e "$4" > $RUN/qa/.t; printf '%s\t%s\t%s §%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3" "$4"; cat $RUN/qa/.t; }
```

`sec`는 그 제목의 절을 원래 줄 번호와 함께 자릅니다. 못 찾으면 빈 출력이고 그 행은 미확인입니다.

## 실행자 절차

### S1 — AC1 (bash)

```bash
for r in HEAD $B; do
 g $r milestone/stages/8-9-close.md 'merge할 코드'
 g $r milestone/stages/8-9-close.md 'merge된 코드가 **지금**'
 g $r milestone/stages/8-9-close.md '덮는 구현 MR이 모두 7단계'
 g $r milestone/stages/1-design.md 'merge 뒤 [영역 산출물]'
 g $r milestone/stages/1-design.md 'merge된 코드가 **지금**'
 g $r milestone/templates/area-deliverables.md '<판정 head SHA7>'
 g $r milestone/templates/area-deliverables.md '<merge SHA7>'
done
```

- 기대(HEAD): 1, 0, 1, 0, 0, 1, 0. QA는 `merge할 코드` 줄이 영역 산출물 "무엇인가" 줄이며 판정 head(갈음이면 갈음 head)를 가리키는지 원문으로 판정합니다.
- 대조(`$B`): 0 기대 행(2·4·5·7번째)이 각각 1줄 이상입니다(8-9-close 22행, 1-design 9·65행, area-deliverables 18행).
- 미확인: 대조 네 행 중 하나라도 0.

### S2 — AC2 (bash)

```bash
for r in HEAD $B; do
 s $r rules/git-workflow.md '## 6.' '마일스톤 MR'
 s $r rules/git-workflow.md '## 6.' 'README.md#병렬'
 s $r rules/git-workflow.md '## 6.' 'squash'
 s $r rules/git-workflow.md '## 6.' '쌓인 아래 MR은 merge commit으로 merge한다'
 sec $r rules/git-workflow.md '## 6.'
done
```

- 기대(HEAD): `마일스톤 MR` 1, `README.md#병렬` 1, `squash` 1, 옛 문장 0. QA는 절 원문에서 "마일스톤 MR 전체를 squash·rebase 없이 merge commit으로"라는 뜻을 판정합니다.
- 대조(`$B`): 옛 문장 1(76행).
- 미확인: 대조가 0이거나 절을 못 찾은 경우.

### S3 — AC3 (bash)

```bash
for r in HEAD $B; do
 g $r milestone/stages/8-9-close.md '세 번째 문서 MR'
 g $r milestone/stages/8-9-close.md '두 번째·세 번째 문서 MR'
 g $r milestone/stages/8-9-close.md '같은 branch에 더한'
 g $r milestone/stages/8-9-close.md '8단계 두 번째 문서 MR에'
 g $r milestone/stages/8-9-close.md '기록 8절('
 g $r milestone/stages/1-design.md '세 번째'
 s $r milestone/README.md '## 병렬' '두 번째 문서 MR → 세 번째 문서 MR'
 g $r milestone/templates/milestone-ledger.md '두 번째 문서 MR → 세 번째 문서 MR'
 g $r council/minutes.md '세 번째 문서 branch'
done
```

- 기대(HEAD): 1, 1, 0, 0, 0, 1, 1, 1, 1. QA는 원문에서 다음을 판정합니다.
- 2행이 `**원장을 닫는 조건:**` 줄인가.
- 1-design 줄이 두 번째(요약·산출물)와 세 번째(8·9절·회고)를 나누는가.
- 원장 견본의 줄이 `- merge 순서:` 줄인가. minutes의 줄이 `**커밋 시점:**` 줄인가.
- 대조(`$B`): 0 기대 세 행(3·4·5번째)이 각각 1줄 이상(8-9-close 32·27·29행).
- 미확인: 대조 세 행 중 0, 또는 절을 못 찾은 경우.

### S4 — AC4 (bash)

```bash
for r in HEAD $B; do
 s $r milestone/stages/6-7-verify.md '### Draft 게이트' '영역 산출물 리뷰'
 sec $r milestone/stages/6-7-verify.md '### Draft 게이트' | grep -F '영역 산출물 리뷰' | grep -cF '하네스'
 g $r milestone/review.md '리뷰를 시작한 판정 head'
 g $r milestone/review.md '영역 산출물 리뷰: merge SHA'
 g $r milestone/review.md '영역 산출물 리뷰의 재확인'
 g $r milestone/review.md '8단계 영역 산출물'
 g $r council/isolation.md 'git archive <판정 head>'
 g $r council/isolation.md '<merge SHA>'
done
s $B rules/git-workflow.md '## 2.' '직접 커밋하지 않는다'; s $B rules/git-workflow.md '## 2.' '직접 커밋하지 않는다' | grep -cF '하네스'
echo '--- stat HEAD'; git -C $P diff --stat $B..HEAD -- harness/checks/draft_gate.py; echo '--- end'
c=$(git -C $P log -1 --format=%H $B -- harness/checks/draft_gate.py); echo "ctl=$c"; git -C $P diff --stat $c~1..$c -- harness/checks/draft_gate.py
```

- 기대(HEAD): `영역 산출물 리뷰`(Draft 게이트 절) 1, 그 줄 `하네스` 0, `리뷰를 시작한 판정 head` 1, `영역 산출물 리뷰: merge SHA` 0, `영역 산출물 리뷰의 재확인` 1, `8단계 영역 산출물` 0, `git archive <판정 head>` 1, `<merge SHA>` 0, stat은 `--- stat HEAD`와 `--- end` 사이 빈 출력. QA는 "리뷰 `끝남` 전에는 Draft를 풀지 않는다"는 뜻을 원문으로 판정합니다.
- 대조(`$B`): `영역 산출물 리뷰: merge SHA` 1(32행), `8단계 영역 산출물` 1(72행), `<merge SHA>` 1(26행). `하네스` 세기 대조는 git-workflow 2절 보호 branch 줄에서 1. stat 대조는 마지막 변경 커밋 `ctl`의 stat이 빈 출력이 아님.
- 미확인: 위 대조 중 하나라도 기대와 다른 경우.

### S5 — AC5 (bash, 견본은 QA가 판정)

```bash
for r in HEAD $B; do
 for k in 'git diff --name-only <옛 head> <새 head>' 'merge 순서 줄' 'squash' 'merge 뒤 검증'; do s $r milestone/stages/8-9-close.md '### 영역 산출물' "$k"; done
done
sec HEAD milestone/stages/8-9-close.md '## 8.' > $RUN/qa/S5-close.txt
sec HEAD milestone/README.md '## 병렬' > $RUN/qa/S5-parallel.txt
sec HEAD milestone/stages/6-7-verify.md '### Draft 게이트' > $RUN/qa/S5-draft.txt
git -C $P grep -n -F -e 'merge 순서' -e '아래만 merge' -e '갈음' HEAD -- milestone/templates/milestone-ledger.md > $RUN/qa/S5-ledger.txt
wc -l $RUN/qa/S5-*.txt
```

- 기대(grep): HEAD 네 글자 각 1(`$B` 참고). 미확인: 빈 파일이 있음.

**견본 따라가기 (QA가 위 파일의 줄 번호만으로 합니다):**

합성 사례(가명):
- 저장소 `repo-a`. `F-X-01`은 아래 MR !11(issue #1), `F-X-02`는 위 MR !12(issue #2, `depends_on: repo-a#1`).
- 문서 MR은 `doc!1`(첫), `doc!2`(두 번째), `doc!3`(세 번째). 원장 merge 순서는 `doc!1 → !11 → !12 → doc!2 → doc!3`. 판정 head는 !11 `갈음`(H12), !12 `같음`(H12).
- 둘 다 7단계 통과, 산출물·인수인계서는 H12로 쓰고 리뷰 `끝남` 뒤 Draft를 풀었습니다. 사용자가 `doc!1`과 !11만 merge했습니다(merge commit M11).
- 갈래: (가) M11 뒤 7일 전, (나) 7일 지남 → 아래만 merge 재판정, (다) 대조: !12가 7일 안에 merge됨, (라) squash, (마) merge 전 !12가 `넘김`.

QA가 답할 물음(답마다 근거 줄 번호):
- Q1. (가) 시점에 `doc!2`를 merge할 수 있는가. 시작 사건이 없으니 "덮는 구현 MR이 모두 merge된 뒤"여야 한다.
- Q2. 시작 사건이 하나로 정해지는가: 미merge 행의 결과가 `넘김`·`버림`(QA 반려 상한·사용자 넘김 포함), 또는 "아래만 merge" 재판정 중 먼저 일어난 것.
- Q3. (나)에서 ① 원장 merge 순서 줄이 `doc!1 → !11 → doc!2 → !12 → doc!3`으로 하나로 정해지고 사건이 계획 변경 행에 적히는가. ② 기준 줄 SHA가 M11 하나로 정해지는가(H12·D가 남으면 실패).
- Q4. ③ 재확인: 옛 head = H12, 새 head = M11로 `git diff --name-only`가 정해지는가. 빈 출력이면 기준 줄만, 경로가 있으면 바뀐 절 고침 또는 "안 함 + 이유", 그리고 작은 변경이면 그 절차·아니면 일반 재리뷰로 끝나는 조건이 하나인가. 새 파일·지운 파일 경로도 같은 한 줄로 셉니다.
- Q5. (나)의 `doc!2` merge 시점이 "재확인 `끝남` 뒤" 한 문장으로 적히고, 3.2의 "모두 merge된 뒤(일부만 merge면 3.4)"·원장 닫는 조건(!12 행 결과, `doc!3`)과 모순이 없는가.
- Q6 (라) !11을 squash로 merge(두 번째 문서 MR 전·후): 기준 줄을 고칠 문서 MR이 각각 하나로 정해지는가.
- Q7 (마): !11이 자기 head에서 재판정되고 기준 줄이 그 새 head(H12 아님)로 정해지는가(3.1).

판정:
- **통과:** (나)의 순서 줄·기준 줄·`doc!2` merge 시점이 각각 하나로 정해지고 Q1~Q7이 답 하나와 근거 줄을 가질 때.
- **실패:** 두 가지로 읽히거나 답이 없는 물음이 있을 때. 결함 표에 물음, 두 읽기, 줄 번호를 적습니다.
- **대조 (다):** `doc!2`가 !12 merge 뒤로 하나로 정해져야 합니다. 안 정해지면 규칙 자체의 결함이며 실패입니다.

### S6 — AC6 (bash)

```bash
git -C $P grep -n '^## ' HEAD -- milestone/stages/1-design.md
for r in HEAD $B; do
 s $r milestone/stages/1-design.md '## 완료 조건' '도구 이름·판본·명령'
 s $r milestone/stages/1-design.md '## 완료 조건' '과제 데이터 규칙'
 g $r milestone/stages/3-5-build.md '가명화한 실제 출력 줄'
 g $r milestone/stages/3-5-build.md '합성 값만'
 g $r council/isolation.md '완료 조건 절'
 g $r council/roles/qa.md '출처'
done
```

- 기대(HEAD): 모든 행 1 이상. `가명화한 실제 출력 줄` 줄 번호와 `합성 값만` 줄 중 하나의 차가 ≤ 1. QA는 `완료 조건 절` 줄이 1단계 설계 리뷰 행인지, `출처` 줄이 QA 마일스톤 1단계 행인지 원문으로 판정하고, 완료 조건 절에서 다음도 판정합니다: 대상(이 기능이 만들지 않은 프로그램), 가명화, 출처 없으면 major, 이번에 만드는 도구는 대상 아님.
- 대조: 0 기대 행 없음(`$B` `합성 값만` 1은 명령 확인).
- 미확인: `## 완료 조건`으로 시작하는 절이 없는 경우.

### S7 — AC7 (bash)

```bash
for r in HEAD $B; do
 for k in '실행자가 돌린다' '원격 받기' '마스터:' '셸 이름' '/dev/null' 'isolation.md'; do s $r milestone/stages/1-design.md '## 완료 조건' "$k"; done
 g $r agents/runner.md '.try<n>'
done
```

- 기대(HEAD): 1-design 여섯 행 각 1, `.try<n>` 1. QA는 완료 조건 절 원문에서 다음을 판정합니다: 준비도 실행자가 돌림, 마스터 몫은 GitLab 쓰기와 원격 받기뿐이고 `마스터:`로 표시, 새 파일·지운 파일 세는 법, `isolation.md` 링크가 QA 시나리오 bullet에 있음.
- 대조: 0 기대 행 없음.
- 미확인: 절을 못 찾은 경우.

### S8 — AC8 (bash)

```bash
for r in HEAD $B; do
 echo "== $r"
 sec $r README.md '## 강제 장치' > $RUN/qa/.tbl
 echo "rows=$(grep -cE $'^[0-9]+\t\\|' $RUN/qa/.tbl)"
 grep -F 'review.md#재확인' $RUN/qa/.tbl | tee /dev/stderr | wc -l
 grep -F 'isolation.md#절차' $RUN/qa/.tbl | wc -l
 grep -F 'isolation.md#절차' $RUN/qa/.tbl | awk -F'|' '{print $(NF-1)}' | grep -oE '\([0-9]{4}-[0-9]{2}-[0-9]{2}\)' | wc -l
done
```

- 기대(HEAD): `## 강제 장치` 표 안에서 `review.md#재확인` 행 1개(강제 장치 칸 `없음`, 위반 기록 칸 `plugin-gate-parallel` (2026-11-18)), `isolation.md#절차` 행 1개(날짜 2개). 표 행 수는 `$B`보다 1 많습니다.
- 대조(`$B`): `isolation.md#절차` 행 1개, 날짜 1개(`plugin-diet` (2026-11-17)). `review.md#재확인` 행 0개. 표 행 수 = HEAD − 1.
- 미확인: `$B` 날짜 수가 1이 아니거나 `## 강제 장치` 절을 못 찾은 경우. 표 밖(다른 절)의 같은 글자는 세지 않습니다.

### S9 — AC9 구동 측정 (bash)

```bash
m(){ r=$1; for f in $(git -C $P ls-tree --name-only $r milestone/stages/ | grep '\.md$'); do
l=$(git -C $P show $r:$f | head -1)
fs=$(printf '%s\n' "$l" | grep -o '](\([^)]*\))' | sed -e 's/^](//' -e 's/)$//' -e 's/#.*//' | while read x; do python3 -I -c 'import os,sys;print(os.path.normpath(os.path.join(sys.argv[1],sys.argv[2])))' milestone/stages "$x"; done)
n=$( { git -C $P show $r:milestone/README.md; git -C $P show $r:$f; for x in $fs; do git -C $P show $r:$x || echo "MISSING $x" >&2; done; } | wc -m | tr -d ' ')
printf '%s\t%s\t%s\t[%s]\t%s\n' "$r" "$f" "$n" "$(echo $fs)" "$l"; done
printf '%s\tskills/milestone/SKILL.md\t%s\n' "$r" "$(git -C $P show $r:skills/milestone/SKILL.md | wc -m | tr -d ' ')"
printf '%s\t## 병렬 절\t%s\n' "$r" "$(git -C $P show $r:milestone/README.md | awk 'index($0,"## 병렬")==1{f=1;print;next} f&&/^## /{exit} f' | wc -m | tr -d ' ')"; }
m HEAD; m $B
```

- 기대(HEAD): 단계 파일 행 6개(0-intake, 1-design, 2-ledger, 3-5-build, 6-7-verify, 8-9-close) 각 합계 ≤ 30,000, SKILL ≤ 3,500, `## 병렬` 절 ≤ 2,000. `MISSING` 0, 마지막 칸이 `함께 읽음:`으로 시작(2-ledger는 `없음`이고 링크 0).
- 대조(`$B`): 같은 값이 모두 0보다 크고 `MISSING` 0.
- 실패: 한도를 넘음(사용자 승인 문구가 기록에 없으면). 미확인: `MISSING`이 있거나 행 수가 6이 아니거나 `## 병렬` 절 글자 수가 0인 경우.

### S10 — AC10 부록 A 전부 (bash)

```bash
A(){ while IFS='|' read -r f p e; do
 h=$(git -C $P grep -c -F -e "$p" HEAD -- "$f" | awk -F: '{s+=$NF}END{print s+0}')
 b=$(git -C $P grep -c -F -e "$p" $B -- "$f" | awk -F: '{s+=$NF}END{print s+0}')
 v=NG; [ "$e" = 1 ] && [ "$h" -ge 1 ] && v=ok
 if [ "$e" = 0 ] && [ "$h" = 0 ]; then [ "$b" -ge 1 ] && v=ok || v=UNCONFIRMED; fi
 printf '%s\t%s\t%s\tHEAD=%s\tB=%s\t%s\n' "$e" "$f" "$p" "$h" "$b" "$v"; done; }
A <<'EOF'
milestone/stages/8-9-close.md|7단계 판정 뒤|1
milestone/stages/8-9-close.md|기록 7절|1
milestone/stages/1-design.md|판정 head|1
milestone/stages/3-5-build.md|두 번째 문서 issue·branch|1
rules/git-workflow.md|merge 뒤 그 issue로 산출물을 고친다|0
rules/git-workflow.md|7단계 판정 뒤|1
milestone/README.md|두 번째 문서 MR merge|1
milestone/README.md|두 번째 문서 branch에 산출물 반영·리뷰 끝|0
milestone/templates/milestone-log.md|7단계 판정 head|1
milestone/templates/handoff.md|판정 head|1
templates/project.toml|merge 뒤 바뀐 부분만|0
templates/project.toml|판정 head|1
skills/milestone/SKILL.md|문서 MR 셋|1
EOF
git -C $P grep -n -F '영역 산출물을 고친다' HEAD -- milestone/stages/8-9-close.md | grep -cF '두 번째 문서 MR'
git -C $P grep -n -F '영역 산출물을 고친다' $B -- milestone/stages/8-9-close.md | grep -cF '두 번째 문서 MR'
for r in HEAD $B; do git -C $P grep -n "merge SHA\|merge 뒤\|두 번째 문서\|8단계\|영역 산출물" $r -- . > $RUN/qa/S10-src.$r.txt; wc -l $RUN/qa/S10-src.$r.txt; done
git -C $D grep -n -F '판정 head' HEAD -- design/project-plugin/F-PL-01.md design/project-plugin/README.md
git -C $D grep -n -F 'merge SHA' HEAD -- design/project-plugin/F-PL-01.md
git -C $D grep -n -F 'merge SHA' $DB -- design/project-plugin/F-PL-01.md
git -C $D grep -n -F '구현 MR merge commit)' HEAD -- design/project-plugin/README.md
git -C $D grep -n -F '구현 MR merge commit)' $DB -- design/project-plugin/README.md
```

- 표에는 S1~S8이 재지 않는 부록 A 행만 둡니다. 나머지 행(8-9-close 22·21·15·27·29·32, area-deliverables, 1-design 9·65·52·완료 조건 절, 3-5-build 15, 6-7-verify, git-workflow 76, README 107, milestone-ledger, review, isolation, minutes, qa.md, runner)과 루트 `README.md` 강제 장치 행은 S1~S8 결과를 그대로 AC10 판정에 씁니다(마스터 보충 2026-11-19: 분량 상한 때문에 겹치는 행을 뺌).
- 기대: 표에 `NG`·`UNCONFIRMED` 행이 0개. 0 기대 행은 `$B`에서 1줄 이상(양성 대조). `그대로` 행(3-5-build 37)은 `$B`에서도 1이어야 합니다. `영역 산출물을 고친다` 줄 대조는 HEAD 1 이상, `$B`는 참고입니다.
- 문서 저장소 두 행: F-PL-01의 `판정 head` 두 줄 1 이상, 괄호 밖 `merge SHA`는 HEAD에 0(괄호 안 판본은 QA가 원문으로 가림). 양성 대조는 `$DB`의 같은 명령이 1줄 이상. README CP-13의 `판정 head` 1, `구현 MR merge commit)` 0(`$DB`에는 CP-13 행이 없으므로 같은 명령의 양성 대조는 F-PL-01 행으로 갈음하고, CP-13은 QA가 원문으로 판정).
- **출처 grep 재대조:** `S10-src.HEAD.txt`의 모든 줄이 (a) 부록 A `그대로` 행이거나 (b) 이번 변경이 쓴 새 문장 중 하나인지 QA가 원문으로 판정합니다. 어느 쪽도 아닌 줄은 결함 표에 적습니다(부록 A 밖 수정).
- 미확인: `UNCONFIRMED`가 1개라도 있거나 `$D`·`$DB`를 못 받은 경우.

### S11 — AC11 이 마일스톤 전환 (구동 측정)

Draft 게이트 직전에 돌립니다.

1. (bash) 기록(두 번째 문서 branch)에서 `git grep -n -F '전환: 7단계 판정 뒤부터'` 출력 1줄 이상.
2. (bash) 두 번째 문서 branch `git log --format='%H %cI %s'`에서 영역 산출물 리뷰 요약 커밋의 시각.
3. `마스터:` 원장 본문을 받아 실행 폴더에 둠. 실행자가 Draft 게이트 줄의 해제 시각을 읽음. 요약 커밋 시각 < 해제 시각이면 통과.

- 기대: 1~3 모두 근거 줄이 있음. 미확인: 시각이 없거나 원장을 못 받음(Draft 해제 전이면 "아직 안 돌림").

### S12 — F-PL-04 AC3 (r5) 재판정 (bash)

대상: `milestone/templates/repo-issue.md`의 `## 실행` 절. 두 글자 `depends_on:`, `glob`이 **그 절 안**에 각각 있어야 합니다(r5: "`## 실행`에"가 두 항목에 걸림).

```bash
for r in HEAD $B; do
 s $r milestone/templates/repo-issue.md '## 실행' 'depends_on:'
 s $r milestone/templates/repo-issue.md '## 실행' 'glob'
 g $r milestone/templates/repo-issue.md 'glob'
done
```

- 기대(HEAD): `## 실행` 절 안 `depends_on:` 1 이상, `glob` 1 이상. 같은 파일 전체의 `glob`이 절 안 줄 수와 같아 다른 절에는 없음. QA는 `glob` 줄이 "경로만 쓰고 glob은 쓰지 않는다"는 금지 문장인지 원문으로 판정합니다.
- 대조(`$B`): 같은 값(이미 r5대로, 35·36행). 다르면 미확인.

시나리오 12개, QA 판정 1회.

## 명세 빈칸

시나리오에서 조용히 채우지 않은 것입니다. r1의 빈칸 #1~#6·#8은 명세 r3(AC2·AC4·AC5·AC7·AC8·AC9, 3.4 ②, 3.6, 5절 양성 대조)에서 정해져 닫혔습니다.

| # | AC | 빈칸 | 상태 | 심각도 제안 |
| --- | --- | --- | --- | --- |
| 7 | AC3·AC6 | 1-design 52행의 "나눔", AC6 대상·가명화에 grep 글자 없음 | 열림: QA가 원문으로 판정함 | minor |
