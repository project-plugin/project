# F-PL-10 QA 시나리오

- 상태: `draft`
- 작성: 2026-11-20, QA 역할(Sonnet 5.5, 직접 읽기). 입력: [F-PL-10.md](F-PL-10.md) 5절 AC 표·3.2·3절 helper 줄(docs `8211e8c`), 변경 전 기준 project `ce30217`. 형식 참고 [F-PL-06-qa.md](F-PL-06-qa.md).
- AC 문장 원본은 명세 5절에 있습니다. 이 문서에는 AC ID와 절차만 적습니다. 상한 15,000자(`wc -m`).
- 다루는 AC: QA 시나리오 AC1~AC10(S1~S10), 구동 측정 AC11·AC12(S11·S12). 테스트 AC는 없습니다.
- 외부 도구 출력 줄 사례: 명세 3.2의 glab 1.113.0 줄(`"access_level":30` 등)과 3절의 git 2.39.5 줄(`credential fill`)이 출처입니다. S11은 값을 읽기만 하고, S12 기대 줄은 `username=`·`password=` 형식입니다.
- **토큰 값은 어떤 증거 파일에도 남기지 않습니다.** S11 파일에는 username·숫자만, S12는 `FAKE` 값만 씁니다.

## 공통 규칙

- 변수(마스터가 넘김): `$P` 판정 project head worktree, `$H` 그 head(40자), `$RUN` 실행 폴더(`pwd -P`). `BC=ce30217`은 변경 전 기준입니다.
- 준비 단계도 실행자가 돌립니다. `마스터:` 표시는 S11의 봇 토큰 GET(원격 읽기)뿐입니다. `$P`는 마스터가 받아 둔 로컬 저장소의 worktree입니다.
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
g HEAD templates/user.toml 'agent_token_item'
git -C $P grep -nE 'glpat-' HEAD -- templates/ | wc -l
printf 'token = "glpat-AAAA"\n' > $RUN/qa/ctl/pos1.txt; grep -cE 'glpat-' $RUN/qa/ctl/pos1.txt
```

- 기대: 1, 0, 대조 1(0이 아니면 둘째 행 미확인).

### S2 — AC2 (bash)

```bash
for n in 'security find-generic-password' 'GITLAB_TOKEN=' '-c credential.helper=' 'test -n "$GITLAB_TOKEN"'; do g HEAD rules/git-workflow.md "$n"; done
git -C $P grep -nF 'export GITLAB_TOKEN' HEAD | wc -l
printf 'export GITLAB_TOKEN=x\n' | grep -cF 'export GITLAB_TOKEN'
```

- 기대: 1, 1, 1, 1, 0(저장소 전체), 대조 1.

### S3 — AC3 (bash)

```bash
git -C $P grep -nE 'security add-generic-password' HEAD -- README.md | grep -cE -- '-w`?$|-w$'
for l in 'security add-generic-password -a u -s s -w' 'security add-generic-password -a u -s s -w`' 'security add-generic-password -a u -s s -w 값'; do printf '%s\n' "$l" | grep -nE 'security add-generic-password' | grep -cE -- '-w`?$|-w$'; done
```

- 기대: 1. 대조 1, 1, 0(`-w`로 끝나면 센다. `-w 값`으로 끝나면 가려진다). 대조가 다르면 첫 행은 미확인. QA는 해당 줄에 `-w` 뒤에 값이 없음을 원문으로 확인합니다.

### S4 — AC4 (bash)

```bash
for n in '사람 계정으로 대신 진행하지 않는다' 'access_level' 'protected_branches'; do g HEAD milestone/README.md "$n"; done
for r in HEAD $BC; do g $r milestone/README.md '발급 여부는 **첫 마일스톤 3단계 전에**'; done
```

- 기대: 1, 1, 1, 옛 문장 HEAD 0, `$BC` 1 이상(아니면 미확인).

### S5 — AC5 (bash)

```bash
OLD='에이전트 전용 자격 증명(Developer 권한)이 생기면 서버 보호 설정으로 강제한다'
for n in '보호 branch' '지시문'; do g HEAD rules/git-workflow.md "$n"; done
for r in HEAD $BC; do g $r rules/git-workflow.md "$OLD"; done
git -C $P grep -n 'merge는-사람이' HEAD -- README.md | grep -cF '| 서버 |'
printf 'a merge는-사람이 | 서버 |\n' | grep -n 'merge는-사람이' | grep -cF '| 서버 |'
printf 'a merge는-사람이 | 지시문 |\n' | grep -n 'merge는-사람이' | grep -cF '| 서버 |'
```

- 기대: 1, 1, 옛 문장 HEAD 0·`$BC` 1 이상, README 1, 대조 1·0.

### S6 — AC6 (bash)

```bash
g HEAD milestone/stages/6-7-verify.md '작성자가 봇으로'
for r in HEAD $BC; do g $r milestone/stages/6-7-verify.md '에이전트와 사용자가 같은 계정을 쓰는 동안은 GitLab 작성자로 구분되지 않는다'; done
```

- 기대: 1, 옛 문장 HEAD 0·`$BC` 1 이상.

### S7 — AC7 (bash)

```bash
g HEAD milestone/templates/milestone-log.md 'GitLab 주체: glab'
for r in HEAD $BC; do g $r milestone/templates/milestone-log.md '에이전트 전용 자격 증명:'; g $r milestone/backlog.md '에이전트 전용 자격 증명'; done
```

- 기대: 1, 그리고 `milestone-log.md`·`backlog.md`의 옛 글자가 HEAD 0·`$BC` 각 1 이상. `$BC`가 0인 행은 미확인.

### S8 — AC8 (bash)

```bash
R=milestone/templates/repo-issue.md; L=milestone/stages/2-ledger.md
g HEAD $R '관점:'; g HEAD $L '관점:'
for n in qa challenger reviewer; do git -C $P grep -n -F -e "$n" HEAD -- $R $L | grep -F '관점' | wc -l; done
git -C $P grep -n -F '관점' HEAD -- $R $L | cut -c1-300
```

- 기대: 1, 1, 그리고 `관점`이 든 줄에서 `qa`·`challenger`·`reviewer` 각 1 이상. QA는 `관점` 줄 원문이 "이 역할 관점은 구현자에게 넘기지 않는다" 뜻인지 판정합니다. 세 이름이 다른 줄에 나뉘어 있으면 줄 수가 0이 되니 원문 줄로 판정합니다.

### S9 — AC9 (bash)

```bash
g HEAD agents/implementer.md '관점:'; g HEAD agents/implementer.md '체크리스트 행만'
g HEAD milestone/stages/3-5-build.md '관점 점검'
```

- 기대: 1, 1, 1.

### S10 — AC10 (bash)

```bash
cd $P; git diff --name-only $BC..$H -- council/roles/
git diff --word-diff=porcelain $BC..$H -- council/roles/ | grep '^+' | grep -v '^+++' | grep -cE '관점|구현'
git ls-tree --name-only $H agents/ | wc -l; git ls-tree --name-only $BC agents/ | wc -l
T=$(mktemp -d); git -C $T init -q; printf '| 항목 | 내용 |\n| 입력 | 안건서 |\n' > $T/qa.md; git -C $T add qa.md
git -C $T -c user.name=qa -c user.email=qa@example.invalid -c commit.gpgsign=false commit -qm a
printf '| 항목 | 내용 관점 |\n| 입력 | 안건서 |\n' > $T/qa.md
git -C $T diff --word-diff=porcelain HEAD -- qa.md | grep '^+' | grep -v '^+++' | grep -cE '관점|구현'
```

- 기대: `council/roles/qa.md` 한 줄(`--name-only`는 새·지운 파일도 한 줄이라 다른 파일이 하나라도 나오면 실패). 낱말 단위 `+` 줄 0. `agents/` 줄 수 `$H` = `$BC`. 대조(임시 저장소에 낱말 `관점` 추가) 1. 대조가 1이 아니면 둘째 행은 미확인. 줄 단위 diff는 표 한 행 수정이 기존 줄을 바꾸므로 쓰지 않습니다.

### S11 — AC11 구동 측정 (bash)

`마스터:` 3단계 전, 봇 토큰으로 3.2 2번의 읽기(GET)만 하고 `$RUN/qa/S11.in`에 아래 줄만 남깁니다(토큰·헤더 금지): `human=<사람 계정>`, `bot=<username> id=<번호>`, 저장소마다 `repo=<이름> access_level=<번호>`, 보호 branch마다 `branch=<이름> push=<번호> merge=<번호>`. 항목 이름을 `user.toml`에 넣지 않았으면 `(봇 토큰 설정 없음)` 한 줄만 둡니다(기록 0절도 같은 글자).

```bash
cd $RUN/qa; cat S11.in
grep -cF '(봇 토큰 설정 없음)' S11.in
awk '/^human=/{sub(/^human=/,"");h=$0} /^bot=/{split($1,a,"=");b=a[2]} END{print (b!=""&&b!=h)?"username 다름":"username 같음/없음"}' S11.in
awk '/access_level=/{split($0,a,"access_level=");if(a[2]+0>30)bad++;n++} END{print "repo", n+0, "초과", bad+0}' S11.in
awk '/^branch=/{n++; for(i=1;i<=NF;i++){split($i,k,"=");if((k[1]=="push"||k[1]=="merge")&&k[2]+0!=40)bad++}} END{print "branch", n+0, "40아님", bad+0}' S11.in
grep -ciE 'glpat|token=|authorization' S11.in
```

- 기대: `(봇 토큰 설정 없음)` 0, `username 다름`, repo 줄 ≥1(과제 저장소 수와 같음, 초과 0), branch 줄 ≥2(`main`·`dev`, 40아님 0), 토큰 글자 줄 0. 설정 없음 줄이 1이면 이 AC는 `미확인`이고 면제 대상입니다(통과로 쓰지 않음). `S11.in`이 없으면 미확인.
- 대조: `printf 'bot=x id=1\nhuman=x\n'`를 같은 awk로 읽어 `username 같음/없음`이 나오는지 한 번 확인합니다.

### S12 — AC12 구동 측정 (bash)

```bash
cd $RUN/qa
HELPER=$(git -C $P show HEAD:rules/git-workflow.md | grep -oE "credential\.helper=!f\(\).*; f" | sed 's/<봇 username>/botfake/'); echo "$HELPER" | wc -l
printf 'protocol=https\nhost=h\n\n' | GITLAB_TOKEN=FAKE git -c credential.helper= -c "$HELPER" credential fill > o1.txt; echo "exit=${PIPESTATUS[1]}"
grep -c '^username=botfake$' o1.txt; grep -c '^password=FAKE$' o1.txt
printf 'protocol=https\nhost=h\n\n' | env -u GITLAB_TOKEN GIT_TERMINAL_PROMPT=0 git -c credential.helper= -c "$HELPER" credential fill > o2.txt 2> e2.txt; echo "exit=${PIPESTATUS[1]}"
grep -c '^password=' o2.txt; cat e2.txt
```

- 기대: helper 줄 수 1(규칙 파일에서 뽑힘), `exit=0`, `username=botfake` 1, `password=FAKE` 1. 양성 대조: 토큰 없음 `exit`≠0(git 2.39.5 기준 128), `password=` 0줄, `e2.txt`에 `terminal prompts disabled`. 뽑기가 0줄이거나 대조 exit이 0이면 미확인(`<봇 username>` 자리 글자가 규칙 파일에서 달라졌으면 그 글자로 바꿔 다시). 토큰 값은 `FAKE`뿐입니다.

시나리오 12개(S1~S12), QA 판정 1회.
