# F-PL-03 QA 시나리오

- 상태: `draft` (r4: 명세 r4, 1단계 리뷰 r3 반영)
- 작성: 2026-11-18, QA 역할(Opus 5.5, 직접 읽기). 입력: [F-PL-03.md](F-PL-03.md) r4 5절 AC 표, 영역 설계 [README.md](README.md) CP-7~9·CP-12
- AC 문장 원본은 명세 5절입니다. 이 문서는 AC ID와 절차만 적습니다. 상한 15,000자.
- 다루는 AC: QA 시나리오 AC23·AC24, 구동 측정 AC11·AC22·AC25·AC34. 테스트 AC(AC1~10, 12~21, 26~33)는 4단계 AC ID 검사가 잽니다. 채운 견본 원장의 게이트 통과는 [F-PL-05-qa.md](F-PL-05-qa.md) S4가 잽니다.

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정할 project MR head의 worktree, `$B` project `e0bf11a63f66998bc862cce4f8111d4c2bc91062`의 worktree, `$RUN` 실행 폴더(`pwd -P`), `$PF` project-flow 로컬 clone(아래 두 SHA가 있는 것), `$PF5`·`$PF6` 두 SHA의 worktree, `$D` 문서 저장소 branch(이 설계 MR) worktree. 마스터 준비에만 `$PFP`(project-flow 저장소 경로)와 `$G`(과제 설정 `[git] group`)를 씁니다. 실제 값은 이 문서에 적지 않습니다.
- 줄임: `S5=f1c3341a2f86284a8a4872a7dd8ea5bd9cd97f91`, `S6=3945b72d89a1b403c762e5069da0f963e80205f8`, `GATE="python $P/harness/checks/draft_gate.py"`, `ACID="python $P/harness/checks/ac_ids.py"`.
- 명령은 표 밖 코드 블록에 둡니다. 원문 그대로 셸에 넣습니다. 모든 명령 전에 `export LC_ALL=en_US.UTF-8`. 명령마다 `; echo "exit=$?"`. stdout과 stderr는 따로 받습니다(`> X.out 2> X.err`). 같은 입력의 비교 범위는 stdout뿐입니다(명세 3.1).
- 실행자는 GitLab·원격에 닿지 않습니다. 진짜 glab과 진짜에 넘기는 중계를 쓰는 받기는 **마스터 준비**(M로 시작)이고, 실행자 절차(S)는 `--from-snapshot`, `cmp`, 로컬 git, 합성 입력만 씁니다. 원격에는 패키지 색인도 들어갑니다. 패키지는 마스터가 M에서 캐시하고 실행자는 오프라인(`uvx --offline … --no-cache`)으로 돌립니다. 실행자는 저장소 파일을 고치지 않고, 끝나면 `git -C $P status --porcelain`이 시작 때와 같은지 남깁니다.
- 0이나 "없음"을 기대하는 행은 같은 명령으로 양성 대조를 함께 돌립니다. 대조가 기대대로 안 나오면 그 행은 미확인입니다. 토큰·헤더가 출력에 찍히면 지우고 지웠다고 적습니다.

## 마스터 준비

**M1 (AC11 입력).** 원래 issue 본문 `$RUN/m3-5-issue.md`·`m3-6-issue.md`와 고친 본문 `m3-5-issue-v2.md`·`m3-6-issue-v2.md`를 둡니다. 고친 본문은 원래 본문에서 `## 완료 조건` 첫 표만 바꿉니다. 표 머리는 `| AC ID | 이 저장소의 증거 | 확인 방법 |`, 행마다 백틱 AC ID 하나, 확인 방법 칸 `test_<AC ID 소문자, -→_>_*`.
- #5: `F-PF-01-AC25`·`AC26`·`AC27` 모두 `테스트`.
- #6: `F-PF-05-AC1`~`AC11`·`AC13`·`AC14`, `F-PF-01-AC5`·`AC16`, `F-PF-02-AC1`·`AC2`·`AC4`는 `테스트`, `F-PF-05-AC12`는 `구동 측정`. 원래·고친 본문의 `diff -u`를 `m3-issue.diff`에 둡니다.
- verify 로그(project-flow `verify.py`는 uv·npm·Playwright를 써 패키지 색인에 닿을 수 있어 마스터가 돌림): exit code를 `$RUN/m3-verify-exit.txt`에 적습니다.

```
cd $PF5 && python verify.py > $RUN/m3-5.verify.log 2>&1; echo "5 exit=$?"
cd $PF6 && python verify.py > $RUN/m3-6.verify.log 2>&1; echo "6 exit=$?"
```

**M2 (AC22 ①).** 진짜 glab으로 받습니다. 받기 stdout을 스냅숏 옆에 `<스냅숏>.recv.out`으로 둡니다.

```
$GATE --mr "$PFP"'!5' --clone $PF --ledgers-in "$G/doc" --out $RUN/m3/g1 > $RUN/m3/g1-5.recv.out 2> $RUN/m3/g1-5.recv.err; echo "exit=$?"
$GATE --mr "$PFP"'!6' --clone $PF --ledgers-in "$G/doc" --out $RUN/m3/g1 > $RUN/m3/g1-6.recv.out 2> $RUN/m3/g1-6.recv.err; echo "exit=$?"
```

**M3 (AC22 ② 입력).** 원래 응답(원장 후보 목록, project-flow issue 5·6)을 `glab api` GET으로 받아 `$RUN/m3/orig/`에 둡니다. 합성 본문은 AC22 문장대로 만듭니다.
- doc#35·doc#36 description을 형식 2로 바꿉니다. 첫 두 줄은 `원장 형식: 2`, `갱신: 2026-11-18T00:00:00Z`입니다.
- `## 일감` 표 머리는 F-PL-05 3.3의 12열입니다. doc#35에는 #5(`feature`, `F-PF-01`, `project-flow#5`, depends_on `없음`, MR `!5`)와 #6(`feature`, `F-PF-01, F-PF-02, F-PF-05`, `project-flow#6`, depends_on `project-flow#5`, MR `!6`) 두 행을 둡니다. doc#36은 #6 행만 둡니다. 행마다 단계 `7`, 회차 `1 / 0 / 0`, 상태 `QA`, 멈춤 사유 `-`, 결과 빈 칸, 에이전트·branch는 `-`입니다.
- 판정 표에는 #5·#6 AC 합집합(M1 v2 기준 22개)만 AC마다 한 행으로 둡니다. m3 원래 행을 옮기되 범위·묶음 행은 AC마다 나눕니다. #5의 AC 행은 doc#35에, #6의 AC 행은 원래 그 행이 있던 원장에 둡니다(없던 행은 doc#35). 같은 AC가 두 원장에 들어가지 않게 합니다.
- 원본에 행이 없거나 판정이 `통과`가 아닌 AC는 판정을 `통과`로 채웁니다. 재현·측정 칸이 비면 `m3 원래 값: <원문 또는 없음>`을 넣습니다. head 칸은 모두 `S6`입니다.
- `### MR별 판정 head`(머리 `| 저장소 | MR | 판정한 head (40자) | 관계 |`)는 doc#35에 `| project-flow | !5 | S6 | 갈음 |`, `| project-flow | !6 | S6 | 같음 |`를 두고, 표 바로 아래에 `갈음: !5 head S5 ⊂ !6 head S6 — 사용자 2026-11-18 "1번으로 하자"`를 둡니다. doc#36에는 `| project-flow | !6 | S6 | 같음 |`만 둡니다. 두 원장 모두 `### 면제` 아래 `면제: 없음`입니다.
- 채운 행 목록 `$RUN/m3/filled-rows.md`에 AC ID, 원래 값(`없음` 포함), 둔 원장을 적습니다.
- issue 5·6 description은 완료 조건 표를 M1 v2 표로 바꾸고, #6 `## 실행` 절에 `depends_on: project-flow#5` 한 줄을 더합니다.
- 결과는 `ledgers-v2.json`, `issue5-v2.json`, `issue6-v2.json`입니다. 원래와의 `diff -u`를 `m3-v2.diff`에 둡니다.

**M4 (AC22 ②③ 받기).** 중계 `$RUN/fake/glab`(`#!/usr/bin/env python3`)은 받은 인자를 `$RUN/m3/glab-args.log`에 한 줄씩 덧붙입니다. 경로 인자가 `issues?labels=ledger`를 담으면 `$QA_LEDGERS` 파일을, project-flow의 `/issues/5`·`/issues/6`으로 끝나면 `issue5-v2.json`·`issue6-v2.json`을 내고 exit 0입니다. 그 밖은 `$REAL_GLAB`에 같은 인자로 넘깁니다. ③용 `ledgers-v3.json`은 v2를 `json`으로 읽고 써서 doc#35 갈음 줄 `!5 head S5`의 마지막 글자 `1`만 `0`으로 바꾼 것입니다.

```
REAL_GLAB=$(command -v glab); export REAL_GLAB
QA_LEDGERS=$RUN/m3/ledgers-v2.json PATH=$RUN/fake:$PATH $GATE --mr "$PFP"'!5' --clone $PF --ledgers-in "$G/doc" --out $RUN/m3/g2 > $RUN/m3/g2-5.recv.out 2> $RUN/m3/g2-5.recv.err; echo "exit=$?"
QA_LEDGERS=$RUN/m3/ledgers-v2.json PATH=$RUN/fake:$PATH $GATE --mr "$PFP"'!6' --clone $PF --ledgers-in "$G/doc" --out $RUN/m3/g2 > $RUN/m3/g2-6.recv.out 2> $RUN/m3/g2-6.recv.err; echo "exit=$?"
QA_LEDGERS=$RUN/m3/ledgers-v3.json PATH=$RUN/fake:$PATH $GATE --mr "$PFP"'!5' --clone $PF --ledgers-in "$G/doc" --out $RUN/m3/g3 > $RUN/m3/g3-5.recv.out 2> $RUN/m3/g3-5.recv.err; echo "exit=$?"
```

마스터는 받기의 exit code를 `$RUN/m3/recv-exit.txt`에 적습니다.

**M5 (ruff 캐시, S5·S6).** 마스터가 실행자와 같은 사용자·HOME에서 한 번 돌립니다.

```
uvx ruff@0.17.5 --version; echo "exit=$?"
```

## 실행자 절차

### S1 — AC11

```
cat $RUN/m3-verify-exit.txt
for n in 5 6; do for v in "" "-v2"; do
  $ACID --issue $RUN/m3-$n-issue$v.md --verify-log $RUN/m3-$n.verify.log > $RUN/qa/S1-$n$v.out 2> $RUN/qa/S1-$n$v.err; echo "$n$v exit=$?"
done; done
```

- 기대: `m3-verify-exit.txt`의 두 verify가 exit 0입니다(M1). 원래 본문은 각각 exit 2이고, stdout `입력 오류:` 줄에 사유(옛 2열 표·범위·설명 섞임)가 나옵니다. v2는 각각 exit 0이고, AC 표가 #5 3행·#6 18행(`F-PF-05-AC12`는 센 AC가 아니라 행 없음)이며 모두 "있음"입니다. stdout에 경로가 없고, stderr에 두 경로와 harness가 있고, 한계 문장이 찍힙니다. `m3-issue.diff`는 완료 조건 표 안만 바뀝니다.
- 미확인: verify가 0이 아님(명세: 판정 안 함). M1 파일(본문·verify 로그·exit)이 없음.

### S2 — AC22 ①②③

```
for s in $RUN/m3/g1/*.json $RUN/m3/g2/*.json $RUN/m3/g3/*.json; do
  $GATE --from-snapshot "$s" > "$s.replay.out" 2> "$s.replay.err"; echo "$s exit=$?"
done
# 각 스냅숏의 replay.out과 마스터의 같은 MR recv.out(g1-5, g1-6, g2-5, g2-6, g3-5)을 짝지어 cmp
git -C $PF merge-base --is-ancestor f1c3341a2f86284a8a4872a7dd8ea5bd9cd97f91 3945b72d89a1b403c762e5069da0f963e80205f8; echo "exit=$?"
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['ancestry'], d.get('ledgers_source'), d.get('glab'))" <g2의 !5 스냅숏>
grep -cE '(^| )(-X|--method|-f|-F|--field|--raw-field|--input)( |$)' $RUN/m3/glab-args.log
cat $RUN/m3/filled-rows.md
```

- 기대 g1: !5·!6 각각 exit 2입니다. 원장 줄은 !5가 doc#35, !6이 doc#35·doc#36이고, 사유는 형식 1 원장이 판정 대상이라는 것입니다.
- 기대 g2: !5·!6 각각 exit 0입니다. !5는 닫는 issue #5·판정 AC 3개, doc#35 관계 갈음. !6은 판정 AC 19개(증거 종류 전부), doc#35·doc#36 관계 같음.
- 기대 g3: !5 exit 1이고, doc#35에 조상 SHA ≠ 조상 head(A2) 줄이 나옵니다(exit 2 "SHA 없음"이 아님).
- 기대 공통: 모든 `cmp`가 차이 없음이고, replay exit = `recv-exit.txt` 값입니다. merge-base exit 0, 스냅숏 `ancestry`에 (S5, S6, exit 0)이 있고, 원장 출처는 `--ledgers-in`입니다. 금지 인자 grep은 0입니다. filled-rows는 표 형식(AC ID, 원래 값, 원장)입니다.
- 대조: g3의 대조는 g2 !5 exit 0입니다. 금지 인자 grep이 도구로서 잡는지는 `echo 'api -X POST x' | grep -cE …` 같은 패턴으로 1이 나오는지 보입니다.
- 미확인: 마스터 준비 파일(스냅숏, recv.out, recv-exit, filled-rows, 두 diff)이 하나라도 없음. g2 !5가 exit 0이 아님(g3 대조 없음).

### S3 — AC23

```
L=$P/milestone/templates/milestone-ledger.md; R=$P/milestone/templates/repo-issue.md
for p in '| 저장소 | MR | 판정한 head (40자) | 관계 |' '| AC ID | 면제한 head (40자) | 날짜 | 사용자 문구 |' '면제: 없음' \
  '갈음: !<조상 iid> head <40자> ⊂ !<자손 iid> head <40자> — 사용자 <YYYY-MM-DD> "<문구>"' '40자' '범위·묶음 행 금지' \
  '`draft_gate.py` exit 0' '- 면제 (사용자' '- [ ] 모든 행 통과 + 증거'; do printf '%s\t%s\n' "$(grep -cF -- "$p" $L)" "$p"; done
for p in '| AC ID | 이 저장소의 증거 | 확인 방법 |' 'AC ID 검사: 해당 없음 — <이유>' 'bugfix·chore만'; do printf '%s\t%s\n' "$(grep -cF -- "$p" $R)" "$p"; done
# 대조: 같은 두 루프를 L=$B/milestone/templates/feature-ledger.md, R=$B/milestone/templates/repo-issue.md로
```

- 기대: L의 앞 7개 패턴은 각 ≥1, 마지막 2개(옛 면제 줄, 옛 Draft 체크)는 0입니다. R의 3개는 각 ≥1입니다. QA가 걸린 줄 원문(`grep -nF`)으로 설명 문장(AC ID 하나, `-` 행은 확인 방법 필수)을 판정합니다.
- 대조: 표 머리 셋·갈음 줄·Draft 줄은 0, 옛 줄 2개는 각 1입니다.
- 미확인: 대조의 옛 줄이 1이 아님.

### S4 — AC24

```
c(){ printf '%s\t%s\t%s\n' "$(grep -cF -- "$2" "$1")" "$1" "$2"; }
for b in $P $B; do
  c $b/milestone/stages/3-5-build.md 'ac_ids.py'; c $b/milestone/stages/3-5-build.md '.verify.log'; c $b/milestone/stages/3-5-build.md '테스트를 못 찾은 AC는'
  c $b/milestone/stages/3-5-build.md 'AC ID 검사 exit 0'; c $b/milestone/README.md 'AC ID 검사 exit 0'
  c $b/agents/runner.md 'ac_ids.py'; c $b/agents/runner.md '원출력'
  for p in 'draft_gate.py' 'MR이 닫는 issue' '해제 직전' '갈음 줄' '면제한 head'; do c $b/milestone/stages/6-7-verify.md "$p"; done
  c $b/rules/engineering-principles.md '이름과 결과를 한 줄씩'; c $b/milestone/stages/2-ledger.md '이름과 결과를 한 줄씩'
  c $b/README.md 'ac_ids.py'; c $b/README.md 'draft_gate.py'; c $b/README.md '스크립트 (손으로)'
  c $b/milestone/README.md '하네스 검사는 [승격 대기]'; c $b/milestone/backlog.md '기능 ID 하네스 검사'; c $b/milestone/backlog.md 'Draft 게이트 검사'
  c $b/milestone/stages/3-5-build.md '닫는 issue마다'; c $b/agents/runner.md '닫는 issue마다'; c $b/agents/runner.md 'stderr'; c $b/templates/project.toml 'ledger_repo'
  c $b/ruff.toml 'C901'; c $b/ruff.toml 'max-complexity = 10'
done
test -f $B/ruff.toml; echo "exit=$?"
```

패턴마다 `grep -nF` 줄 원문도 남깁니다.

- 기대(`$P`): `테스트를 못 찾은 AC는`·`하네스 검사는 [승격 대기]`·backlog 두 이름은 0, `스크립트 (손으로)`는 2, `max-complexity = 10`은 1, 나머지(`C901` 포함)는 각 ≥1입니다. 강제 장치 표 두 행의 강제 장치 칸이 `` `하네스` ``가 아니고 시점이 3.5와 같습니다(줄 원문).
- 대조(`$B`): 0을 기대한 4개가 각 1이고, `스크립트 (손으로)`는 0입니다. r4에 더한 4개(3-5-build·runner의 `닫는 issue마다`, runner의 `stderr`, `templates/project.toml`의 `ledger_repo`)는 각 0입니다. `$B`에는 `ruff.toml`이 없어 `test -f`가 exit 1입니다(`$B`의 `ruff.toml` 두 줄은 grep 오류로 셈 없음).
- 미확인: 대조 4개 중 하나라도 0. 문장 뜻은 QA가 줄 원문으로 판정합니다.

### S5 — AC25

마스터가 이 마일스톤 project issue(하나, 3.4 형식 3열) 본문을 `$RUN/4-project-<회차>-issue.md`로 둡니다.

```
cd $P && ( uvx --offline ruff@0.17.5 check --no-cache harness tools && python -m unittest discover -s harness/tests -v ) > $RUN/qa/S5-unittest.log 2>&1; echo "exit=$?"
grep -c 'test_mr_body' $RUN/qa/S5-unittest.log
$ACID --issue $RUN/4-project-<회차>-issue.md --verify-log $RUN/qa/S5-unittest.log > $RUN/qa/S5.out 2> $RUN/qa/S5.err; echo "exit=$?"
grep -v 'test_f_pl_03_ac1_' $RUN/qa/S5-unittest.log > $RUN/qa/S5-noac1.log
$ACID --issue $RUN/4-project-<회차>-issue.md --verify-log $RUN/qa/S5-noac1.log > $RUN/qa/S5-noac1.out 2> $RUN/qa/S5-noac1.err; echo "exit=$?"
```

- 기대: verify(lint 뒤 unittest, 명세 3.1) exit 0, `test_mr_body` ≥1입니다. ac_ids는 exit 0이고, unittest 결과 줄 수 >0, issue 표의 테스트 AC가 모두 "있음"입니다. stdout 머리에 sha256 두 개(경로 없음)가 있고, stderr의 `harness <40자>`가 `$P` HEAD이며 `(+수정)`이 없습니다.
- 대조: noac1은 exit 1이고 `F-PL-03-AC1`이 없음입니다.
- 미확인: issue 본문 파일이 없음. 본문 완료 조건이 3열이 아님(2단계 지시 미이행, 판정은 QA).

### S6 — AC34

```
grep -nE '^(select|max-complexity)' $P/ruff.toml
grep -nF 'uvx --offline ruff@0.17.5 check --no-cache harness tools && python -m unittest discover -s harness/tests -v' $D/project.toml
cd $P && uvx --offline ruff@0.17.5 check --no-cache harness tools > $RUN/qa/S6.out 2>&1; echo "exit=$?"
rm -rf $RUN/qa/S6-copy; mkdir -p $RUN/qa
cp -R $P $RUN/qa/S6-copy && cat > $RUN/qa/S6-copy/harness/c11.py <<'PY'
def f(x):
    if x == 1: return 1
    if x == 2: return 2
    if x == 3: return 3
    if x == 4: return 4
    if x == 5: return 5
    if x == 6: return 6
    if x == 7: return 7
    if x == 8: return 8
    if x == 9: return 9
    if x == 10: return 10
    return 0
PY
cd $RUN/qa/S6-copy && uvx --offline ruff@0.17.5 check --no-cache --output-format concise harness tools > $RUN/qa/S6-c11.out 2>&1; echo "exit=$?"
grep -c 'c11.py:.*C901' $RUN/qa/S6-c11.out
```

- 기대: `select = ["C901"]`, `max-complexity = 10` 각 1줄. `$D/project.toml`의 `project = ` 줄이 명세 3.1 verify 문자열과 같은 글자로 1줄. `$P` 명령 exit 0입니다.
- 대조: 사본 exit 1, `c11.py:.*C901` 1줄(`f`, 복잡도 11)입니다. 대조가 안 나오면 미확인입니다.
- 미확인: 오프라인 실행 실패(캐시 없음, M5 미이행. 마스터에게 보고).

시나리오 6개(S1~S6)와 마스터 준비 5개(M1~M5). 판정자 호출 없음(QA 판정 1회).

## 메모

- M3·M4는 m3 작업 방식 기록이라 비식별 처리가 필요 없고 실행 폴더에만 둡니다(명세 5절).
- M3의 에이전트·branch 칸 `-`는 게이트가 읽지 않는 칸입니다.

## plugin-docs-roles 개정

[F-PL-03.md](F-PL-03.md) 9절(docs `8211e8c`)의 시나리오입니다. 기존 절은 고치지 않았습니다. 이 절의 변수는 `BC=ce30217`(변경 전 기준. 위 `$B`와 다름), `$P`(판정 project head worktree), `$H`(그 head 40자), `$RUN`입니다. 셸은 bash이고 각 시나리오를 `{ …; } > $RUN/qa/S<n>.txt 2>&1`로 감쌉니다. 준비 단계도 실행자가 돌리고 `마스터:` 몫은 없습니다. 판정 head 확인이 실패하면 전부 미확인입니다. grep은 출력 줄 수로 세고, "0" 기대 행은 `$BC`에서 같은 명령이 1 이상이어야 잰 것입니다. 이 절이 다루는 것은 AC40의 grep 부분뿐입니다(AC36~AC39와 AC40의 `--file` 오분류 exit 2는 테스트가 잼).

### 개정 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; BC=ce30217; mkdir -p $RUN/qa
git -C $P rev-parse HEAD; echo "H=$H"; git -C $P status --porcelain --ignored; git -C $P cat-file -t $BC
g(){ git -C $P grep -n -F -e "$3" $1 -- "$2" > $RUN/qa/.t; printf '%s\t%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3"; cat $RUN/qa/.t; }
sec(){ git -C $P show "$1:$2" | awk -v h="$3" 'index($0,h)==1{f=1;match(h,/^#+/);L=RLENGTH;print NR"\t"$0;next} f{if(match($0,/^#+ /)&&RLENGTH-1<=L)exit; print NR"\t"$0}'; }
s(){ sec "$1" "$2" "$3" | grep -F -e "$4" > $RUN/qa/.t; printf '%s\t%s\t%s §%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3" "$4"; cat $RUN/qa/.t; }
```

### S7 — F-PL-03-AC40 grep 부분 (bash)

```bash
g HEAD council/isolation.md 'bundle.py'
git -C $P grep -nF 'isolation.md#절차' HEAD -- README.md | grep -cF '스크립트 (손으로)'
git -C $P grep -nF 'isolation.md#절차' $BC -- README.md | grep -cF '스크립트 (손으로)'
for r in HEAD $BC; do g $r milestone/backlog.md '사본 목록 자동 생성'; done
```

- 기대: 1, 1, 대조(`$BC`) 행 0(변경 전 강제 장치 칸은 `없음`), `backlog.md` 옛 글자 HEAD 0·`$BC` 1(13행). 대조가 다르면 해당 행은 미확인. QA는 `isolation.md`의 `bundle.py` 줄이 "묶음은 `harness/checks/bundle.py`로 만든다(위쪽 검사·사본 목록·상한)" 뜻인지 원문으로 판정합니다.

시나리오 1개 추가(S7), 판정자 호출 없음.
