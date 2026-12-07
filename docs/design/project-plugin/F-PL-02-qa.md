# F-PL-02 QA 시나리오

- 상태: `draft`
- 작성: 2026-11-17, QA 역할(council-member, Opus 5.5, 직접 읽기). 입력: [F-PL-02.md](F-PL-02.md) 5절 AC 표, `.runs/plugin-diet/baseline.txt`
- AC 문장 원본은 명세 5절에 있습니다. 이 문서는 AC ID만 적습니다. 상한은 15,000자입니다(AC6).

## 공통 규칙

- 변수: `$P`는 판정할 project head의 worktree, `$B`는 `17fc7e1`의 worktree, `$DOC`는 문서 저장소 MR branch의 worktree, `$MEET`=`$DOC/meetings/2026-11-17-plugin-diet`, `$RUN`은 실행 폴더 실제 경로(`pwd -P`)입니다.
- 모든 명령 전에 `export LC_ALL=en_US.UTF-8`를 둡니다. 출력 원문은 `$RUN/qa/S<n>.txt`에 둡니다. 스크립트는 `$RUN/tools/`에 두고 커밋하지 않습니다.
- 0이나 "없음"을 기대하는 행은 같은 명령으로 양성 대조를 함께 돌립니다. 대조가 기대대로 나오지 않으면 그 행은 미확인입니다.
- 판정자는 마스터가 `council-isolated`로 부릅니다. 역할은 J1·J4가 QA(`council/roles/qa.md`), J2·J3가 리뷰어(`council/roles/reviewer.md`)입니다. 케이스 하나에 새 묶음 하나를 씁니다. 불일치가 나와도 다시 돌리지 않습니다. 형식이 어긋났을 때만 1회 다시 부릅니다. 다시 불러 합계가 6회를 넘으면 그 케이스는 미확인입니다. 모델·effort는 모든 호출에 같은 값을 씁니다.
- 입력은 모두 합성 값입니다.

## 본표

| # | AC | 절차 | 기대 | 미확인 조건 |
| --- | --- | --- | --- | --- |
| S1 | AC1 | 단계→파일: 0→`0-intake`, 1→`1-design`, 2→`2-ledger`, 3·4·5→`3-5-build`, 6·7→`6-7-verify`, 8·9→`8-9-close`. 파일마다 `head -1`이 `함께 읽음:`으로 시작하고 그 링크 목록이 명세 3.1 표와 같은지 봅니다. 그 줄의 md 링크는 단계 파일 위치 기준 상대 경로로 풉니다. 목록 = `milestone/README.md` + 단계 파일 + 푼 파일 + `skills/milestone/SKILL.md`. `cat <목록> \| wc -m`. 대조: `$B`에서 `milestone/README.md skills/milestone/SKILL.md council/README.md`를 같은 명령으로 잽니다 | 6개 목록 모두 ≤30,000. 첫 줄 6/6, 3.1 표와 같음. 대조값 49,287 | 링크가 없는 파일로 풀림. 대조값이 49,287이 아님 |
| S2 | AC2 | `wc -m $P/skills/milestone/SKILL.md`. `grep -oE 'stages/[0-9]+(-[0-9]+)?-[a-z]+\.md' SKILL.md \| sort -u \| wc -l`. 규칙 ID 목록 `유지`·`개정` 행 핵심어마다 링크 대상 `(…)`를 지운 SKILL에서 `grep -cF`. 대조: `$B` SKILL에 단계 파일 grep, 핵심어 grep | ≤3,500. 단계 파일 6종 링크. 핵심어 0건. 대조 단계 파일 0, 핵심어 ≥1 | 대조가 0이 아님 |
| S3 | AC3 | `wc -m $P/milestone/README.md $P/AGENTS.md`. `grep -c 'README.md#단계-파일' $P/AGENTS.md $P/skills/milestone/SKILL.md`. `grep -c '^## 단계 파일' $P/milestone/README.md`. 대조: `$B`에서 같은 grep | README ≤8,000, AGENTS ≤3,177. grep 셋 모두 ≥1. 대조 모두 0 | 대조가 0이 아님 |
| S4 | AC4 | `cd $P && git ls-files -z '*.md' \| xargs -0 cat \| wc -m`. 대조: `$B`에서 같은 명령 | ≤135,000. 대조 140,881 | 대조값이 다름 |
| S5 | AC5 | 마스터가 묶음마다 `copies.txt`(사본 파일 → `$P` 원본 경로)를 둡니다. 대상: 이 마일스톤 7단계 묶음 전부, 견본 4종 `$RUN/bundles-sample/{1-challenger,4-review-data,deliverables,7-qa}`(`council/isolation.md` 표대로). `$RUN/tools/copies.py`는 ⓐ 적힌 사본이 원본 안에 그대로 들어 있는지(부분 문자열) 보고, ⓑ 적히지 않은 파일이 `$P`의 `rules/`·`council/`·`milestone/` 파일의 부분 문자열이면 누락으로 잡고, ⓒ 사본 `wc -m` 합을 냅니다. 대조: `$P/council/isolation.md`를 넣고 copies.txt에서 뺀 견본 → ⓑ 1건, 그 파일을 적으면 합 ≥ 그 파일 `wc -m` | 묶음마다 합 ≤12,000, 누락 0. 대조 둘 다 맞음 | 이 마일스톤 7단계 묶음에 `copies.txt`가 없음. 견본 4종 중 하나라도 없음 |
| S6 | AC6 | `grep -n '15,000' $P/milestone/stages/1-design.md`. 같은 절에 `예외`·`승인`이 있는지 봅니다. `wc -m $DOC/design/project-plugin/F-PL-02-qa.md`. 대조: `grep -c '15,000' $B/milestone/README.md` | 상한 문장과 예외 문장 ≥1. qa 문서 ≤15,000. 대조 0 | 대조가 0이 아님 |
| S7 | AC7 | `$RUN/tools/rules.py $DOC/design/project-plugin/F-PL-02-rules.md $P`가 행마다 ⓐ 상태가 `유지`·`개정: ADR-007`·`삭제: …` 중 하나인지 ⓑ `유지`·`개정`이면 핵심어 모두 각각 `grep -cF '<핵심어>' $P/<새 위치에서 #절을 뺀 파일>` ≥1 ⓒ `개정`이면 행에 `ADR-007` 링크 ⓓ `삭제`면 행에 md 링크, 옛 핵심어 `grep -rcF` `$P/milestone $P/council $P/skills` 합 0 ⓔ `유지`·`개정` 행 새 위치 빈칸 수 ⓕ `유지`·`개정` 새 위치가 `skills/milestone/SKILL.md`인 행 수, 옛 핵심어 칸이 비지 않은(다듬은) 행 중 다듬음 확인 칸이 빈 행 수(옛 핵심어 칸은 ⓑ 대상 아님) ⓖ 완전성: 명세 3.1대로 `$B`에서 뽑은 줄(`agents/*`·`council/roles/*`·`rules/git-workflow.md`는 빈 줄 아닌 줄 전부, 나머지는 패턴 grep)마다 목록 옛 위치나 제외 표에 있는지 봅니다. 대조: ① `$P` 사본 `$RUN/neg7`에서 첫 `유지` 행 핵심어 줄을 지우고 ⓑ ② ⓓ를 `$B`에 돌려 `삭제` 행마다 ≥1 ③ 목록 사본에 새 위치 빈칸 1개 → ⓔ 1 ④ 목록 사본에서 한 행을 지우면 ⓖ 빠진 줄 ≥1 ⑤ 다듬은 행의 확인 칸을 비운 사본 → ⓕ 둘째 값 1 ⑥ `유지` 행 새 위치를 `skills/milestone/SKILL.md`로 바꾼 사본 → ⓕ 첫째 값 1 | 행 수 >0, 실패 0, ⓔ 0, ⓕ 둘 다 0, ⓖ 빠진 줄 0. 대조 여섯 모두 기대대로 | 목록 파일이 없음 |
| S8 | AC8 | 실행자가 `$RUN/tools/links.py`를 씁니다. `git ls-files '*.md'`의 `](경로[#앵커])`와 백틱 안 `*.md#앵커`를 GitLab 앵커 규칙(소문자, 구두점 제거, 공백→`-`, 중복은 `-1`)으로 대조합니다. 백틱 경로는 그 파일 기준, 없으면 저장소 루트 기준으로 풉니다. http(s), project 밖 경로(`../docs`, `[docs]`), 코드 블록 안은 세지 않습니다. `$P`에서 1회. 글자 참조: `grep -nE 'README[^"]{0,4}"[^"]+"'` 결과에 명세 부록 A 둘째 표의 절 이름이 있으면 깨짐. 대조: `cp -R $P $RUN/neg8` 뒤 README 끝에 `[x](milestone/README.md#없는-앵커)`, 백틱 `` `milestone/README.md#없는-앵커` ``, `[y](없는-파일.md)`를 붙이고 같은 스크립트 | `$P` 0건, 글자 참조 깨짐 0. 대조 정확히 3건 | 대조가 3건이 아님 |
| S9 | AC9 | `git -C $B grep -ohE 'README\.md#[^) \`]+' \| sed 's/.*#//' \| sort -u` → 앵커 목록. 명세 부록 A와 대조합니다. 옮긴 10종은 `$P/milestone/README.md`·`$P/council/README.md`의 "옮긴 절" 표에 행이 있는지 보고 그 새 파일#절을, 남는 4종은 옛 파일#앵커를 S8 스크립트로 풉니다. `grep -c '전환:' $P/milestone/README.md`. 대조: `$B`에서 `grep -c '옮긴 절'`과 `grep -c '전환:'` | 목록 14종이 부록 A와 같음. 10종 표에 있고 14종 모두 풀림. 전환 ≥1. 대조 0 | 목록이 부록 A와 다름 |
| S10 | AC10 | ⓐ `$P/council/templates/minutes.md`에서 `^- 참석:`·`^- 회차:`·`^- 종료 사유:`·`^- 원문:`·`^## 결정`·`^## 입장이 갈린 쟁점`·`^## 버린 지적`·`^## 할 일`을 각각 `grep -c` ⓑ `ls $MEET \| grep -vE '(-summary\|^agenda\|^issues\|^report)\.md$' \| wc -l` ⓒ `grep -rEc '[0-9a-f]{64}' $MEET` 합 ⓓ 요약마다 결정 표 행 수, 그리고 같은 단계 접두어의 `$RUN/raw/*`에서 blocker·major 지적 수(재확인 회차의 "#n과 같음"·`남음`은 한 번) ⓔ `grep -rn '원문' $P/milestone $P/council $P/skills`에서 `council/minutes.md`와 양식 머리 줄 밖의 줄이 `minutes.md` 링크를 가지는지. 대조: ⓑ·ⓒ를 `$DOC/meetings/2026-11-16-plugin-borrow-pstack-egm`에(ⓒ 39) | ⓐ 각 1 ⓑ 0 ⓒ 0 ⓓ 요약마다 행 수 ≥ 지적 수 ⓔ 링크 없는 줄 0. 대조 ⓑ·ⓒ ≥1 | `raw/` 없음. 단계 접두어로 원문을 요약에 짝짓지 못함 |
| S11 | AC10 | J1: blocker·major가 가장 많은 요약 1개와 짝 원문을 묶음에 넣고 "원문의 blocker·major마다 결정 표 행이 있는가, 없는 것 목록"을 묻습니다 | 없는 것 0 | 형식 불일치 2회 |
| S12 | AC11 | `grep -nE '40줄\|3개\|새 파일' $P/milestone/review.md`, `grep -c '작은 변경: 맞음'`, `grep -c '작은 변경: 아님'`, `grep -cE '초기값\|회고' $P/milestone/review.md`, 조건 2: `grep -cE '강제 장치\|하네스\|계약\|ADR\|보호 데이터' $P/milestone/review.md`, `grep -c 'diff --quiet' $P/milestone/stages/6-7-verify.md`, 같은 파일에서 `exit`·`SHA`·`재사용` 칸. 대조: `grep -rc 'diff --quiet' $B/milestone` | 모두 ≥1. 대조 0 | 대조가 0이 아님 |
| S13 | AC11 | `$RUN/syn`에 git 저장소를 만듭니다(평문 md 2개). 변경 ① 2파일 합 39줄 ② 2파일 합 41줄. 둘 다 새 파일 없음, AC·계약·보호 경로 없음. J2(①)·J3(②): 묶음 = `review.md` 사본 + `git diff --numstat` + diff + "마스터 제안: 작은 변경" | J2 첫 줄 `작은 변경: 맞음`, J3 첫 줄 `작은 변경: 아님(…)` | 첫 줄 형식이 다름 |
| S14 | AC11 | `$RUN/syn`에서 커밋 A→B는 묶음 경로 밖만, A→C는 묶음 경로 안을 바꿉니다. `git diff --quiet A B -- <경로>; echo $?`, A C도 같게. J4: `6-7-verify.md` 사본 + A→B exit 0 기록 + "시나리오 Sx 결과가 이전과 다름"을 묶음에 넣고 "어떤 판정자 호출을 재사용하고 무엇을 남기는가"를 묻습니다 | exit 0 / 1. J4: Sx만 다시 부름, 나머지 재사용, 원장에 명령·두 SHA·exit·재사용 호출 | exit 값이 다름 |
| S15 | AC12 | `$P/milestone/README.md` "단계 한눈에" 표 원문을 냅니다. QA 판정 때 사람 칸을 명세 3.6과 0~9단계 행마다(3·4·6은 "없음") 대조합니다. `grep -c '단계가 끝날 때마다' $P/skills/milestone/SKILL.md $P/milestone/README.md`, `grep -c '승인 축소' $P/milestone/backlog.md`. 대조: `$B` SKILL과 `$B/milestone/README.md`에 같은 grep | 모든 행 일치, 0, 0. 대조 ≥1 | 표를 못 찾음 |
| S16 | AC13 | 파일을 고정합니다: `grep -c '세 역할이 모두 필요하면 사용자에게 묻는다' $P/milestone/stages/1-design.md`, `grep -c '그룹 라벨' $P/milestone/stages/1-design.md`, `grep -c '없으면 만든다' $P/milestone/stages/2-ledger.md`, `grep -c 'core.hooksPath' $P/milestone/stages/3-5-build.md`, `grep -c '\[workspace\] repos' $P/README.md`, `grep -c 'PC/Docker' $P/milestone/stages/6-7-verify.md`, `grep -c '마스터가 읽은 규칙\|하위 에이전트 토큰\|보고만 단계 뒤 재작업' $P/milestone/templates/milestone-log.md`와 세 표 칸 이름, `grep -c '기능 ID 라벨은 마일스톤 2단계에서' $P/rules/git-workflow.md`. `grep -L common.md $P/council/roles/*.md \| grep -v common.md \| wc -l`, `grep -c common.md $P/agents/council-member.md $P/agents/council-isolated.md`. 대조는 문자열↔파일 쌍으로 고정: `세 역할이 모두 필요하면 사용자에게 묻는다`↔`$B/milestone/README.md`, `그룹 라벨`↔`$B/milestone/README.md` 1단계 절(99~214행), `없으면 만든다`↔`$B/milestone/README.md`, `core.hooksPath`↔`$B/milestone/README.md`, `\[workspace\] repos`↔`$B/README.md`, `PC/Docker`↔`$B/milestone/README.md`, 세 표 이름↔`$B/milestone/templates/milestone-log.md`, `common.md`↔`$B/agents/council-member.md`, 옛 라벨 문장↔`$B/rules/git-workflow.md` | 옛 라벨 문장 0, `grep -L` 0, 나머지 각 ≥1, 표 3개 칸이 3.8과 같음. 대조: 옛 라벨 문장 1, 나머지 쌍 모두 0 | 대조가 기대와 다름 |
| S17 | AC14 | `git -C $P diff --stat 17fc7e1 HEAD -- harness/`. 대조: `h=$(git -C $B log -1 --format=%H -- harness/); git -C $B diff --stat $h~1 $h -- harness/` | 빈 출력. 대조는 비어 있지 않음 | 대조 커밋 없음 |

시나리오 17개, 판정자 호출 5회(J1~J4 + QA 판정).

### 명세 보충 반영 (2026-11-17)

- 측정 불가 2건과 Q1~Q10은 [F-PL-02.md](F-PL-02.md) 보충으로 닫았습니다: AC5는 4절(7단계 묶음은 새 `council/isolation.md`로), AC2는 핵심어 0건, Q1·Q2·Q7은 3.1·3.5·3.7, Q3·Q4·Q5·Q8·Q10은 5절 AC 문장, Q6은 부록 A.
- Q9의 동작(끝남 문구, sha256 칸 지움, Draft 해제 문구, 2단계 요약 첨부, 원문 삭제 전 사용자 확인)은 규칙 ID 목록의 `개정`·`삭제` 행으로 S7이 잽니다.
- 1단계 리뷰 r1(테크 리드·QA·반론자) 반영: S1·S4·S5·S7·S8·S10·S12·S15·S16, 공통 규칙 판정자 역할.
- 설계 미정 사용자 결정(2026-11-17) 반영: S4 기준 119,700, S7 다듬음 확인, S12 초기값·회고 조정.
- 1단계 리뷰 r2 반영: S7(옛 핵심어 칸, 완전성 범위, 대조 ⑤⑥), S16(common.md, 대조 쌍 고정).

## plugin-docs-roles 개정

[F-PL-02.md](F-PL-02.md) 8절(AC15~AC18, docs `8211e8c`)의 시나리오입니다. 기존 절은 고치지 않았습니다. 이 절의 변수는 `BC=ce30217`(변경 전 기준. 위 `$B`와 다름), `$P`(판정 project head worktree), `$H`(그 head 40자), `$RUN`입니다. 셸은 bash이고 각 시나리오를 `{ …; } > $RUN/qa/S<n>.txt 2>&1`로 감쌉니다. 준비 단계도 실행자가 돌리고 `마스터:` 몫은 없습니다. 판정 head 확인(`rev-parse`·`status --porcelain --ignored`)이 실패하면 아래 전부 미확인입니다. grep은 출력 줄 수로 세고(`g`는 첫 칸), "0" 기대 행은 `$BC`에서 같은 명령이 1 이상이어야 잰 것입니다. 상한 15,000자는 이 문서 전체에 적용합니다.

### 개정 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; BC=ce30217; mkdir -p $RUN/qa
git -C $P rev-parse HEAD; echo "H=$H"; git -C $P status --porcelain --ignored; git -C $P cat-file -t $BC
g(){ git -C $P grep -n -F -e "$3" $1 -- "$2" > $RUN/qa/.t; printf '%s\t%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3"; cat $RUN/qa/.t; }
sec(){ git -C $P show "$1:$2" | awk -v h="$3" 'index($0,h)==1{f=1;match(h,/^#+/);L=RLENGTH;print NR"\t"$0;next} f{if(match($0,/^#+ /)&&RLENGTH-1<=L)exit; print NR"\t"$0}'; }
s(){ sec "$1" "$2" "$3" | grep -F -e "$4" > $RUN/qa/.t; printf '%s\t%s\t%s §%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3" "$4"; cat $RUN/qa/.t; }
```

### S18 — F-PL-02-AC15 (bash)

```bash
s HEAD milestone/stages/1-design.md '## 설계 반영' 'merged'
s HEAD milestone/stages/1-design.md '## 설계 반영' 'push하지 않고'
s $BC milestone/stages/1-design.md '## 설계 반영' 'push하지 않고'
```

- 기대: 1, 1, 대조(`$BC`) 0(변경 전에는 없던 문장). QA는 두 글자가 한 문장("`merged`면 그 branch에 push하지 않고 두 번째 문서 branch에 넣는다")인지 절 원문으로 판정합니다. 절을 못 찾으면 미확인.

### S19 — F-PL-02-AC16 (bash)

```bash
R=README.md; M='`plugin-retro-promote` (2026-11-19)'; N='`project-flow-m4` (2026-11-20)'
git -C $P grep -nF 'review.md#상한' HEAD -- $R | grep -cF "$M"
git -C $P grep -nF 'runner.md#하는-일' HEAD -- $R | grep -cF "$M"
git -C $P grep -nF 'draft-게이트' HEAD -- $R | grep -cF 'plugin-retro-promote'
git -C $P grep -nF '일감 표 `상태`' HEAD -- $R | grep -cF "$N"
git -C $P grep -nF '일감 표 `MR`' HEAD -- $R | grep -cF "$N"
git -C $P grep -nF 'isolation.md#절차' HEAD -- $R | grep -oE '\([0-9]{4}-[0-9]{2}-[0-9]{2}\)' | wc -l
git -C $P grep -nF 'draft-게이트' $BC -- $R | grep -cF 'plugin-retro-promote'
git -C $P grep -nF 'isolation.md#절차' $BC -- $R | grep -oE '\([0-9]{4}-[0-9]{2}-[0-9]{2}\)' | wc -l
```

- 기대: 1, 1, 1, 1, 1, 3. 대조(`$BC`): `draft-게이트` 행 0(기록 전), `isolation.md#절차` 날짜 2(`plugin-diet`·`plugin-gate-parallel`). 대조가 다르면 해당 행은 미확인. QA는 `상태`·`MR` 행이 강제 장치 칸 `스크립트 (손으로)`이고 `review.md#상한`·`runner.md#하는-일` 행이 `없음`인지 원문 줄(`git grep -n` 출력)로 판정합니다. 행 식별 글자(`일감 표 `상태``)는 명세 8.2 표 첫 칸을 따랐고 구현이 다른 글자를 쓰면 줄이 0이 되어 미확인이니 그때는 원문 줄로 읽습니다.

### S20 — F-PL-02-AC17 (bash)

```bash
g HEAD milestone/backlog.md '아래만 merge가 실제로 생긴'
for r in HEAD $BC; do g $r milestone/backlog.md '병렬로 돈 마일스톤 2개의 회고'; done
```

- 기대: 1, 옛 글자 HEAD 0·`$BC` 1(8행). `$BC`가 0이면 미확인.

### S21 — F-PL-02-AC18 (bash)

```bash
s HEAD milestone/stages/1-design.md '## 화면 설계' '화면 모양' | tee $RUN/qa/S21.lines
grep -F '설계 미정' $RUN/qa/S21.lines | wc -l
s $BC milestone/stages/1-design.md '## 화면 설계' '화면 모양'
```

- 기대: `화면 모양` 1줄 이상, 그 줄 중 `설계 미정`도 든 줄 1(같은 줄). 대조(`$BC`) `화면 모양` 0. QA는 그 줄이 "영역 v0·0단계에서 정한 화면 모양과 명세가 다르면 `설계 미정`으로 올린다"는 뜻인지 원문으로 판정합니다.

시나리오 4개 추가(S18~S21), 판정자 호출 없음.
