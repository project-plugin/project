# F-PL-06 QA 시나리오: plugin-docs-roles 개정

- 상태: `draft`
- 작성: 2026-11-20, QA 역할(Sonnet 5.5, 직접 읽기). 입력: [F-PL-06.md](F-PL-06.md) 8절 AC12~AC14(docs `8211e8c`), 변경 전 기준 project `ce30217`. 기존 시나리오는 [F-PL-06-qa.md](F-PL-06-qa.md)(14,990자라 이 절을 따로 둠).
- AC 문장 원본은 명세 8.3에 있습니다. 상한 15,000자(`wc -m`).
- 다루는 AC: QA 시나리오 AC12~AC14(S13~S15, 기존 S12 다음 번호). 테스트 AC는 없습니다.
- 외부 도구 출력 줄 사례: 없음(규칙 문서 글자만 읽음).

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정 project head worktree, `$H` 그 head(40자), `$RUN` 실행 폴더(`pwd -P`). `BC=ce30217`은 변경 전 기준입니다(기존 문서의 `$B`와 다름).
- 준비 단계도 실행자가 돌립니다. `마스터:` 몫은 없습니다. 셸은 bash이고 각 시나리오를 `{ …; } > $RUN/qa/S<n>.txt 2>&1`로 감쌉니다. 실패한 시도는 `S<n>.txt.try<n>`으로 남깁니다.
- 판정 head 확인(`rev-parse`가 `$H`와 같고 `status --porcelain --ignored`가 빈 출력)이 실패하면 전부 미확인입니다. 저장소 파일은 고치지 않습니다.
- grep은 출력 줄 수로 세고(`g`·`s`의 첫 칸), "0" 기대 행은 `$BC`에서 같은 명령이 1 이상이어야 잰 것입니다. 안 나오면 그 행은 미확인입니다. 이 문서의 시나리오는 diff를 읽지 않습니다.
- 판정자 묶음은 목록 없이 [격리 호출](../../../council/isolation.md) 표(공통 행 포함)를 따릅니다. 판정은 QA 1회입니다.

### 준비 (bash)

```bash
export LC_ALL=en_US.UTF-8; BC=ce30217; mkdir -p $RUN/qa
git -C $P rev-parse HEAD; echo "H=$H"; git -C $P status --porcelain --ignored; git -C $P cat-file -t $BC
g(){ git -C $P grep -n -F -e "$3" $1 -- "$2" > $RUN/qa/.t; printf '%s\t%s\t%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3"; cat $RUN/qa/.t; }
sec(){ git -C $P show "$1:$2" | awk -v h="$3" 'index($0,h)==1{f=1;match(h,/^#+/);L=RLENGTH;print NR"\t"$0;next} f{if(match($0,/^#+ /)&&RLENGTH-1<=L)exit; print NR"\t"$0}'; }
s(){ sec "$1" "$2" "$3" | grep -F -e "$4" > $RUN/qa/.t; printf '%s\t%s\t%s §%s\t%s\n' "$(wc -l < $RUN/qa/.t | tr -d ' ')" "$1" "$2" "$3" "$4"; cat $RUN/qa/.t; }
```

## 실행자 절차

### S13 — F-PL-06-AC12 (bash)

```bash
s HEAD milestone/stages/1-design.md '## 완료 조건과 QA 시나리오' 'Draft 해제 뒤에야 잴 수 있는 AC'
s HEAD milestone/stages/1-design.md '## 완료 조건과 QA 시나리오' '할 일'
g HEAD council/roles/qa.md 'Draft 해제 뒤'
g $BC council/roles/qa.md 'Draft 해제 뒤'
```

- 기대: 1, 1, 1, 대조(`$BC`) 0(변경 전에는 없던 항목). 대조가 1 이상이면 `qa.md` 행은 미확인. QA는 `할 일` 줄이 "그런 확인은 기록의 할 일로 둔다"는 뜻이고 `Draft 해제 뒤에야 잴 수 있는 AC` 줄이 금지 문장(해제 시각·merge·문서 MR merge·merge 뒤 검증)인지, `qa.md` 줄이 체크리스트 항목인지 원문으로 판정합니다.

### S14 — F-PL-06-AC13 (bash)

```bash
s HEAD milestone/stages/6-7-verify.md '### Draft 게이트' '면제할 수 있는 조건'
s HEAD milestone/stages/6-7-verify.md '### Draft 게이트' '`실패` 행에는 면제 선택지를 내지 않는다'
s $BC milestone/stages/6-7-verify.md '### Draft 게이트' '면제할 수 있는 조건'
```

- 기대: 1, 1, 대조 0. 절을 못 찾으면(첫 칸 0이고 `sec` 출력도 빔) 미확인. QA는 두 글자가 같은 문단에서 "면제할 수 있는 조건은 `미확인`·빈 판정이고 blocker·major가 아님"과 "`실패` 행에는 선택지를 내지 않음"을 말하는지 원문으로 판정합니다.

### S15 — F-PL-06-AC14 (bash)

```bash
s HEAD milestone/stages/1-design.md '## 설계 반영' '부록 A'
s HEAD milestone/stages/1-design.md '## 설계 반영' '글자 그대로 같게'
s $BC milestone/stages/1-design.md '## 설계 반영' '글자 그대로 같게'
```

- 기대: 1, 1, 대조 0. QA는 두 글자가 "1단계 보충" 뒤 같은 문장(부록 A에 행을 더하면 같은 보충에서 시나리오에 그 행의 확인 grep을 더하고, 출처 재대조 문구는 AC 문구와 글자 그대로 같게 쓴다)인지 원문으로 판정합니다.

시나리오 3개(S13~S15), QA 판정 1회.
