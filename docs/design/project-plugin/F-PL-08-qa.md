# F-PL-08 QA 시나리오

- 상태: `draft`
- 작성: 2026-11-20, QA 역할(Sonnet 5.5, 직접 읽기). 입력: [F-PL-08.md](F-PL-08.md) 5절 AC 표(docs `8211e8c`), 변경 전 기준 project `ce30217`. 형식 참고 [F-PL-06-qa.md](F-PL-06-qa.md).
- AC 문장 원본은 명세 5절에 있습니다. 이 문서에는 AC ID와 절차만 적습니다. 상한 15,000자(`wc -m`).
- 다루는 AC: QA 시나리오 AC1~AC4(S1~S4). 테스트 AC는 없습니다.
- 외부 도구 출력 줄 사례: 없음(규칙·스킬 문서 글자만 읽음).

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
RE='skills/integration-test|/(project:)?integration-test([^s]|$)'
git -C $P grep -nE "$RE" HEAD -- milestone/ agents/ skills/milestone/ skills/council/ skills/brief/ | wc -l
git -C $P ls-tree -d --name-only HEAD milestone agents skills/milestone skills/council skills/brief | wc -l
printf '/project:integration-test 불러\nskills/integration-test/SKILL.md\n' > $RUN/qa/ctl/pos1.txt
printf 'deliverables/integration-tests.md 결과 문서\n' > $RUN/qa/ctl/neg1.txt
grep -cE "$RE" $RUN/qa/ctl/pos1.txt; grep -cE "$RE" $RUN/qa/ctl/neg1.txt
```

- 기대: 0줄, 경로 5개(`ls-tree`가 5줄이라 경로가 빈 것이 아님), 양성 대조 2, `integration-tests.md` 줄 0. 대조가 2·0이 아니거나 `ls-tree`가 5가 아니면 미확인.

### S2 — AC2 (bash)

```bash
fm(){ git -C $P show HEAD:skills/integration-test/SKILL.md | awk 'NR==1&&/^---$/{f=1;next} f&&/^---$/{exit} f'; }
fm | grep -cF 'name: integration-test'; fm | grep -cF '직접 부를 때만'; fm | grep -cF 'disable-model-invocation: true'
```

- 기대: 1, 1, 그리고 셋째가 1. 셋째가 0이면 실행자는 마스터가 넘긴 구현 보고 `$RUN/impl-report.md`에서 `disable-model-invocation`이 있는 줄(`설계에 추가한 결정`)을 남기고, QA가 확인 결과가 적혔는지 원문으로 판정합니다. 보고가 없으면 미확인. 머리(첫 `---` 두 줄 사이)가 없으면 전부 미확인.

### S3 — AC3 (bash)

```bash
for n in 'integration-tests.md' '미확인' '양성' 'unit-tests.md' 'IT-'; do g HEAD skills/integration-test/SKILL.md "$n"; done
```

- 기대: 모두 1. QA는 `unit-tests.md` 줄이 "섞지 않는다"는 뜻의 문장인지, `미확인`·`양성` 줄이 증거 없음·"없음" 관찰 규칙을 말하는지 원문으로 판정합니다.

### S4 — AC4 (bash)

```bash
g HEAD milestone/templates/milestone-log.md '통합 테스트: 미실시'
git -C $P grep -nE '^\|.*integration-test' HEAD -- README.md | wc -l
```

- 기대: 1, 1 이상. QA는 README 줄이 스킬 표의 행인지(`|`로 시작) 원문으로 판정합니다.

시나리오 4개(S1~S4), QA 판정 1회.
