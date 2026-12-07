# F-PL-09 QA 시나리오

- 상태: `draft`
- 작성: 2026-11-20, QA 역할(Sonnet 5.5, 직접 읽기). 입력: [F-PL-09.md](F-PL-09.md) 5절 AC 표(docs `8211e8c`), 변경 전 기준 project `ce30217`. 형식 참고 [F-PL-06-qa.md](F-PL-06-qa.md).
- AC 문장 원본은 명세 5절에 있습니다. 이 문서에는 AC ID와 절차만 적습니다. 상한 15,000자(`wc -m`).
- 다루는 AC: QA 시나리오 AC1~AC4(S1~S4). 테스트 AC는 없습니다.
- 외부 도구 출력 줄 사례: 없음(규칙 문서 글자만 읽음).
- **명세 빈칸(minor 제안):** 거부 경로("그냥 진행"이라며 요청서를 만들지 않으려는 말)는 AC에 grep할 글자가 없습니다. S1은 `0-intake.md` 원문에서 QA가 그 경로가 적혔는지 읽어 판정하고, 적혀 있지 않으면 지적으로 올립니다. 명세 3절 흐름도에서 요청서가 아니고 긴급도 아니면 brief 1~5로 가는 것까지만 정해져 있습니다.

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정 project head worktree, `$H` 그 head(40자), `$RUN` 실행 폴더(`pwd -P`). `BC=ce30217`은 변경 전 기준입니다.
- 준비 단계도 실행자가 돌립니다. 이 문서에는 `마스터:` 몫이 없습니다(GitLab 쓰기·원격 받기 없음. `$P`는 마스터가 받아 둔 로컬 저장소의 worktree).
- **셸:** 명령 칸은 모두 `bash`. 준비 블록을 돌린 같은 세션에서 각 시나리오를 `{ …; } > $RUN/qa/S<n>.txt 2>&1`로 감쌉니다. 실패한 시도는 `S<n>.txt.try<n>`으로 남깁니다.
- **판정 head:** 준비 블록의 `rev-parse`가 `$H`와 다르거나 `status --porcelain --ignored`가 비어 있지 않으면 전 시나리오가 미확인입니다. 저장소 파일은 고치지 않습니다. 합성 파일은 `$RUN/qa/ctl/`에 둡니다.
- **grep 세는 법:** 출력 **줄 수**(`g`가 첫 칸에 찍음). "1"은 1줄 이상, "0"은 0줄. "0" 기대 행은 `$BC`나 합성 파일에서 같은 명령이 1 이상이어야 잰 것이고, 안 나오면 그 행은 미확인입니다.
- **diff 세는 법:** 새 파일(`--- /dev/null`)·지운 파일(`+++ /dev/null`)은 `--name-only`·`--stat`에 경로 한 줄로 셉니다. `+` 줄 검사는 새 파일 내용 전부를 세고 지운 파일은 세지 않습니다.
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따릅니다. 판정은 QA 1회입니다.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; BC=ce30217; mkdir -p $RUN/qa/ctl
git -C $P rev-parse HEAD; echo "H=$H"; git -C $P status --porcelain --ignored; git -C $P cat-file -t $BC
g(){ git -C $P grep -n -F -e "$3" $1 -- "$2" > $RUN/qa/.t; printf '%s\t%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3"; cat $RUN/qa/.t; }
```

## 실행자 절차

### S1 — AC1 (bash)

```bash
f=milestone/stages/0-intake.md
for n in '# 설계 요청서: ' 'brief' '이어서' '긴급'; do g HEAD $f "$n"; done
git -C $P grep -n -E 'brief|요청서' HEAD -- $f | cut -c1-300
mkdir -p $RUN/qa/ctl/briefs $RUN/qa/ctl/other; BR=$(cd $RUN/qa/ctl/briefs && pwd -P)
printf '# 설계 요청서: 밖\n' > $RUN/qa/ctl/other/a.md
printf '# 요청서: 틀림\n' > $BR/b.md
printf '\n  \n# 설계 요청서: 빈 줄 뒤\n' > $BR/c.md
printf '# 설계 요청서: 실제 모양\n- 작성: x\n' > $BR/e.md
isbrief(){ [ -f "$1" ] || return 1; case "$(cd "$(dirname "$1")" && pwd -P)/" in "$BR"/*) ;; *) return 1;; esac
 case "$(grep -m1 -v '^[[:space:]]*$' "$1")" in '# 설계 요청서: '*) return 0;; *) return 1;; esac; }
for x in $RUN/qa/ctl/other/a.md $BR/b.md $BR/c.md $BR/d-없음.md $BR/e.md; do isbrief $x; r=$?; echo "$(basename $x) $r"; done
```

- 기대: `# 설계 요청서: `·`brief`·`이어서`·`긴급` 각 1. 합성 5개의 기준 함수 결과(`$?`, 0이 요청서): `a.md` 1(briefs 밖), `b.md` 1(첫 줄 불일치), `c.md` 0(빈 줄 뒤 정상 머리), `d-없음.md` 1(없는 경로), `e.md` 0(briefs 안 요청서 모양). 이 값이 다르면 기준 함수가 틀린 것이라 미확인.
- QA 판정(원문): `0-intake.md`에 (a) 세 조건(있는 파일, `[docs] briefs` 아래, 첫 비어 있지 않은 줄이 `# 설계 요청서: `로 시작)이 모두 적혔고 위 다섯 결과와 모순되지 않는다 (b) 제외 문장(`이어서 <slug>`, 긴급)이 있다 (c) 거부 경로 문장(요청서를 만들지 않겠다는 사용자 응답을 어떻게 다루는지)이 있다. (c)가 없으면 위 명세 빈칸으로 올립니다. (a)·(b)가 없으면 AC1 실패입니다.

### S2 — AC2 (bash)

```bash
g HEAD skills/milestone/SKILL.md 'brief'; g HEAD skills/milestone/SKILL.md '# 설계 요청서: '
git -C $P show HEAD:skills/milestone/SKILL.md | wc -m
git -C $P show $BC:skills/milestone/SKILL.md | wc -m
```

- 기대: 1, 1, `wc -m` ≤3,500. 마지막 줄은 변경 전 글자 수를 남기는 참고값입니다(판정 아님).

### S3 — AC3 (bash)

```bash
git -C $P grep -nE '^7\. ' HEAD -- skills/brief/SKILL.md | grep -cF 'milestone'
g HEAD skills/brief/SKILL.md '경로를 0단계'
printf '7. a milestone b\n8. milestone\n' | grep -nE '^7\. ' | grep -cF 'milestone'
printf '7. a\n8. milestone\n' | grep -nE '^7\. ' | grep -cF 'milestone'
```

- 기대: 1, 1, 대조 1·0(진행 7 줄만 센다). 대조가 1·0이 아니면 첫 행은 미확인. QA는 진행 7 줄이 "milestone이 불렀으면 저장한 경로를 0단계 ①에 넘긴다"인지 원문으로 판정합니다.

### S4 — AC4 (bash)

```bash
git -C $P grep -nE '^\|.*brief' HEAD -- README.md | grep -cF '0단계'
g HEAD README.md '마일스톤에는 사용자가 직접 넘긴다'
g $BC README.md '마일스톤에는 사용자가 직접 넘긴다'
```

- 기대: 1, 0. 대조(`$BC`) 1 이상. 아니면 둘째 행은 미확인.

시나리오 4개(S1~S4), QA 판정 1회.
