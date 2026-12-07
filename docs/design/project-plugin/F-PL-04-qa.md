# F-PL-04 QA 시나리오

- 상태: `draft` (r4: 명세 r4, 1단계 리뷰 r3 반영)
- 작성: 2026-11-18, QA 역할(Opus 5.5, 직접 읽기). 입력: [F-PL-04.md](F-PL-04.md) r3 5절 AC 표·부록, 영역 설계 [README.md](README.md) CP-6·CP-10·CP-11
- AC 문장 원본은 명세 5절입니다. 이 문서는 AC ID와 절차만 적습니다. 상한 15,000자.
- 다루는 AC: QA 시나리오 AC1~AC6, 구동 측정 AC7.

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정할 project MR head의 worktree(F-PL-03·04·05를 모두 넣은 최종 head), `$B` project `e0bf11a63f66998bc862cce4f8111d4c2bc91062`의 worktree, `$RUN` 실행 폴더(`pwd -P`).
- 명령은 표 밖 코드 블록에 둡니다. 원문 그대로 셸에 넣습니다. 모든 명령 전에 `export LC_ALL=en_US.UTF-8`. 출력 원문은 `$RUN/qa/S<n>.txt`, 도구는 `$RUN/tools/`에 두고 저장소 파일은 고치지 않습니다.
- 도움 함수: `c(){ printf '%s\t%s\t%s\n' "$(grep -cF -- "$2" "$1")" "$1" "$2"; }`(글자 그대로 개수). 개수와 함께 `grep -nF` 줄 원문을 남깁니다. 문장 뜻은 QA가 원문으로 판정합니다.
- 0이나 "없음"을 기대하는 행은 같은 명령으로 양성 대조를 함께 돌립니다. 대조가 기대대로 안 나오면 그 행은 미확인입니다.

## 실행자 절차

### S1 — AC1

```
grep -c '^## 병렬$' $P/milestone/README.md; grep -c '^## 병렬' $P/milestone/README.md
for b in P B; do eval d=\$$b; awk '/^## 병렬/{f=1;next} /^## /{f=0} f' $d/milestone/README.md > $RUN/qa/par-$b.md; done
wc -m $RUN/qa/par-P.md; cat $RUN/qa/par-P.md
for k in '계약' '동시 구현 상한' '추정' 'depends_on:' '한쪽이 디렉터리이고 다른 쪽이 그 아래 경로' '공용 파일' 'glob' \
  '<depends_on head>..<head>' '--name-only' 'merge commit' 'merge 뒤 검증' '7일' 'merge-base' 'Draft 게이트 전' '닫은 issue마다'; do c $RUN/qa/par-P.md "$k"; done
# 대조
grep -c '^## 병렬' $B/milestone/README.md
c $B/milestone/stages/1-design.md 'merge commit'
```

- 기대: `^## 병렬$` 1, `^## 병렬` 1(다른 제목이 섞이지 않음). par-P.md는 ≤2,000자이고 핵심어 15개가 각 ≥1입니다. QA가 전문을 읽어 3.2~3.6과 뜻이 같은지 판정합니다. 볼 것: 상한 2·7일 옆 `추정`, diff 기준 경우별(쌓임/차례·merge됨·없음), 7일은 단계 보고마다와 위 MR Draft 게이트 전에 봄, 재판정 뒤 다시 7일이면 또 재판정, 재판정 범위는 아래 MR이 닫은 issue의 AC 행.
- 대조: `$B` 0, `1-design.md`의 `merge commit` ≥1(e0bf11a 47행).
- 미확인: 대조가 기대와 다름. `^## 병렬` 개수가 2 이상.

### S2 — AC2

```
for f in milestone/stages/2-ledger.md milestone/stages/3-5-build.md milestone/stages/8-9-close.md rules/git-workflow.md; do c $P/$f 'README.md#병렬'; c $B/$f 'README.md#병렬'; done
grep -n -A8 '^2\. \*\*리뷰' $P/milestone/stages/3-5-build.md
git -C $P grep -lF '한쪽이 디렉터리이고' -- '*.md'
# 새 줄 조건: README.md#병렬 + 줄이 든 hunk 머리 출력(삭제 줄 수 = '-N,M'의 M)
for f in milestone/stages/2-ledger.md milestone/stages/3-5-build.md milestone/stages/8-9-close.md rules/git-workflow.md; do
  git -C $P diff -U0 e0bf11a63f66998bc862cce4f8111d4c2bc91062..HEAD -- $f | awk -v f=$f '/^@@/{h=$0;next} /^\+.*README\.md#병렬/{print f"\t"h}'; done
# 양성 대조: 고침 줄(3-5-build e0bf11a 38행)이 든 hunk는 삭제 ≥1
git -C $P diff -U0 e0bf11a63f66998bc862cce4f8111d4c2bc91062..HEAD -- milestone/stages/3-5-build.md | grep '^@@' | grep -E '^@@ -3[0-9](,[0-9]+)? |^@@ -38'
git -C $P grep -lF '7일' -- milestone rules agents skills
# 대조
git -C $B grep -lF '한쪽이 디렉터리이고' -- '*.md'; git -C $B grep -lF '7일' -- milestone rules agents skills
```

- 기대: `$P` 4파일은 각 ≥1입니다. 4단계 2번에 `depends_on` 경우별 분기가 있습니다: 쌓임(조상이고 아래 MR 미merge)이면 `<depends_on head>..<head>`, 차례·아래 merge됨·`없음`이면 `merge-base` 기준, `--is-ancestor` 확인. 이 내용이 문장 또는 `README.md#병렬` 링크로 있습니다. `README.md#병렬` `+` 줄이 든 hunk 머리는 4파일 모두 `@@ -N,0 +…`(삭제 0줄, 기존 줄에 덧붙이지 않은 새 줄)입니다. 4파일 각 hunk가 1개 이상 출력됩니다. 두 `git grep` 결과는 정확히 `milestone/README.md` 한 줄입니다. 결과에 README가 나오는 것 자체가 패턴이 문장을 잡는다는 양성입니다.
- 대조: `$B` 4파일은 각 0이고 두 `git grep`은 빈 결과입니다. hunk 머리 대조: 3-5-build에서 e0bf11a 38행을 덮는 hunk 머리의 `-N,M`에서 M ≥1(삭제가 잡힘. `-38`처럼 `,M`이 없으면 M=1)입니다.
- 미확인: hunk 머리 대조에서 삭제 ≥1인 hunk가 안 나옴(도구가 삭제를 못 읽음). 결과에 README가 없음(패턴이 문장을 못 잡음. AC1 ⑤·⑫와 함께 판정).

### S3 — AC3

```
for b in P B; do eval d=\$$b
  awk '/^## 실행/{f=1;next}/^## /{f=0}f' $d/milestone/templates/repo-issue.md > $RUN/qa/S3-run-$b.md
  c $RUN/qa/S3-run-$b.md 'depends_on:'; c $RUN/qa/S3-run-$b.md 'glob'
  c $d/milestone/stages/2-ledger.md 'depends_on과 merge 순서'; grep -n '원장 완료 조건' $d/milestone/stages/2-ledger.md
done
L=$P/milestone/templates/milestone-ledger.md
for p in '겹침:' '### merge 뒤 검증' '| MR | merge commit SHA (40자) | verify exit | AC ID 검사 exit | 보고 |' '아래만 merge:'; do c $L "$p"; c $B/milestone/templates/feature-ledger.md "$p"; done
grep -nF '아래만 merge:' $L
```

- 기대: `## 실행`에 `depends_on:` 줄(`<저장소 이름>#<번호>` / `없음` 모양)과 glob 금지 문장이 있습니다. 원장 템플릿 4패턴은 각 ≥1이고, `아래만 merge:` 줄에 기한 글자가 없습니다. `2-ledger.md` 원장 완료 조건 줄에 `depends_on`·겹침이 있고 `depends_on과 merge 순서`는 ≥1입니다.
- 대조: `$B`에서는 모두 0입니다.
- 미확인: 대조가 0이 아님.

### S4 — AC4

마스터가 판정자 J1을 `council-isolated`(역할 `qa`, 7단계 QA 판정과 다른 호출)로 1회 부릅니다. 묶음은 `$RUN/qa/par-P.md`(S1) 사본과 아래 질문뿐입니다. 명세·이 문서·판정 칸은 넣지 않습니다. 부르기 전에 실행자가 묶음 검사를 돌립니다.

```
for k in 'src/a/b.py' 'src/ab/' 'src/docs/' 'src/a/b/c.py'; do c $RUN/qa/par-P.md "$k"; done
```

질문: "아래 규칙 문장만 근거로, 사례마다 A와 B의 `paths` 항목이 겹치는지 `겹침` / `겹치지 않음`과 근거 문장 한 줄로 답하라. 1: A `src/a/` B `src/a/b.py` / 2: A `src/a` (파일) B `src/ab/` / 3: A `src/a/` B `src/ab/` / 4: A `verify.py` B `./verify.py` / 5: A `docs/` B `src/docs/` / 6: A `src/` B `src/a/b/c.py`". 답 원문은 `$RUN/qa/S4-J1.md`입니다. 실행자는 답을 표로 옮기기만 합니다.

- 기대: 1 겹침, 2 겹치지 않음, 3 겹치지 않음, 4 겹침, 5 겹치지 않음, 6 겹침(3.4 표와 6/6)입니다. 근거 문장이 모두 par-P.md 안에 있습니다.
- 미확인: par-P.md에 사례와 판정이 있음(묶음 검사 4패턴 중 하나라도 ≥1, 판정자가 베낄 수 있음). 형식이 어긋나 1회 다시 불러도 어긋남. 불일치는 다시 부르지 않습니다(실패 판정 자료).

### S5 — AC5

```
for b in P B; do eval d=\$$b; awk '/^### merge는 사람이/{f=1;next}/^##/{f=0}f' $d/rules/git-workflow.md > $RUN/qa/S5-$b.md
  for p in 'merge commit' 'squash' 'README.md#병렬'; do c $RUN/qa/S5-$b.md "$p"; done; done
```

- 기대: `$P`에서 세 패턴이 각 ≥1이고, 뜻은 쌓인 아래 MR은 merge commit, squash(·rebase) 금지입니다.
- 대조: `$B`에서는 모두 0입니다.
- 미확인: 대조가 0이 아님.

### S6 — AC6

```
for b in $P $B; do c $b/milestone/backlog.md '| 병렬 규칙 |'; grep -c '^| *동시 구현 상한' $b/milestone/backlog.md; done
grep -n '^| *동시 구현 상한' $P/milestone/backlog.md
```

(BRE에서 `|`는 글자 그대로입니다. 역슬래시를 붙이지 않습니다.)

- 기대: `$P`에서 병렬 규칙 0, 동시 구현 상한 1이고, 그 행 다시 볼 조건 칸에 `병렬로 돈 마일스톤 2개`가 있습니다.
- 대조: `$B`에서 1과 0입니다. `$B`의 병렬 규칙 행 안 "동시 구현 상한" 글자는 행 첫 칸이 아니라 세지 않습니다.
- 미확인: 대조가 1·0이 아님.

### S7 — AC7

`$RUN/tools/budget.sh <루트>`(실행자 작성)를 씁니다. 단계 파일 6개(`0-intake`, `1-design`, `2-ledger`, `3-5-build`, `6-7-verify`, `8-9-close`)마다 다음 목록을 만들어 `cat <목록> | wc -m`을 잽니다.
- 목록 = `milestone/README.md` + 단계 파일 + 단계 파일 첫 줄 `함께 읽음:`의 md 링크(단계 파일 위치 기준 상대 경로로 풂, `없음`이면 없음) + `skills/milestone/SKILL.md`.
- 단계마다 목록과 합을 찍습니다.

```
sh $RUN/tools/budget.sh $P; wc -m $P/skills/milestone/SKILL.md
sh $RUN/tools/budget.sh $B
```

- 기대: `$P` 6개 합이 모두 ≤30,000이고 SKILL은 ≤3,500입니다. 이 결과는 F-PL-05 AC13에도 씁니다.
- 대조(측정 보정): `$B` 값이 부록과 같습니다. 27,340 / 26,548 / 11,077 / 24,315 / 21,370 / 26,035.
- 미확인: 대조값이 부록과 다름. 링크가 없는 파일로 풀림.

시나리오 7개, 판정자 호출 1회(J1) + QA 판정 1회.
