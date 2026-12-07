# F-PL-19 QA 시나리오 (얕음)

- 상태: `draft` (7단계: AC2 셈에서 `harness/`·`tools/` 뺌 — 명세 4단계 결정과 맞춤, r4, 리뷰 r2 반영: #1 양성 대조를 같은 셈으로(`tools/` 비-md 파일만 바꾼 사본))
- 작성: 2026-11-28, QA 역할(1단계 작성). 입력: [F-PL-19.md](F-PL-19.md), 설계 `1fba9f2`. 공통 규칙·B0는 [F-PL-14-qa.md](F-PL-14-qa.md). 여기서 `$H`는 이 MR head, `PV`는 이 MR 첫 커밋의 부모 = 바로 앞 구현 branch(F-PL-17 issue branch) head(명세 위치, 마스터가 넘김). `X=$RUN/qa/f19`. 셸 `bash`. GitLab 쓰기 없음.
- **AC2 셸 꼴(명세가 QA에 맡김):** `*.md` 파일(`harness/`·`tools/` 아래는 뺌, 명세 AC2 4단계 결정)마다 펜스 코드 블록(```` ``` ```` 줄 사이) 안 줄을 빼고, 줄에서 백틱 한 쌍 안 글자와 `프로젝트`·`그룹`·`GitLab`·`납품`·`손` + ` 마일스톤`, `마일스톤 행`·`마일스톤 id`를 지운 뒤에도 `마일스톤`이 남는 줄 수. 형식 줄은 `원장 형식: `·`## 일감`이 든 줄 글자를 정렬한 목록의 sha로 비교한다.

```bash
X=$RUN/qa/f19; mkdir -p $X
left(){ for f in $(git -C $P grep -l '마일스톤' $1 -- '*.md' ':!harness/' ':!tools/' | sed "s#^$1:##"); do git -C $P show $1:$f | awk '/^ *```/{b=!b;next} !b'; done | sed -E 's/`[^`]*`//g; s/(프로젝트|그룹|GitLab|납품|손) 마일스톤//g; s/마일스톤 (행|id)//g' | grep -c '마일스톤'; }
cnt(){ git -C $P grep -h -F -e "$2" $1 -- '*.md' | wc -l | tr -d ' '; }
fl(){ git -C $P grep -h -F -e '원장 형식: ' -e '## 일감' $1 -- '*.md' | sort | shasum | cut -c1-12; }
flc(){ git -C $P grep -h -F -e '원장 형식: ' -e '## 일감' $1 -- '*.md' | awk '!d && sub(/원장 형식: 2/,"원장 형식: 3"){d=1} 1' | sort | shasum | cut -c1-12; }
{ hdr; echo "names_not_md=$(git -C $P diff --name-only --no-renames $PV..$H | grep -vc '\.md$') under_ht=$(git -C $P diff --name-only --no-renames $PV..$H | grep -cE '^(harness|tools)/')"
echo "added_deleted=$(git -C $P diff --name-only --no-renames --diff-filter=AD $PV..$H | wc -l | tr -d ' ') ctl_added_deleted=$(git -C $P diff --name-only --no-renames --diff-filter=AD $BC..$PV | wc -l | tr -d ' ')"
echo "left_head=$(left $H) left_prev=$(left $PV)"
echo "fl_prev=$(fl $PV) fl_head=$(fl $H) fl_ctl=$(flc $PV)"; echo "wp prev=$(cnt $PV '워크 패키지') head=$(cnt $H '워크 패키지')"
(cd $P && python3 harness/checks/stage_read.py --root . > $X/sr.txt 2>&1; echo sr_exit=$?); cat $RUN/qa/verify.exit; } > $X/S1.txt 2>&1
```

대조 사본(#9, `$H`에서 `tools/` 아래 md 아닌 파일 하나만 한 줄 더한 커밋, `$P`는 고치지 않음):

```bash
git clone -q $P $X/cp && git -C $X/cp checkout -q $H && f=$(git -C $X/cp ls-files 'tools/*' | grep -v '\.md$' | head -1) && echo '# qa' >> "$X/cp/$f" && git -C $X/cp -c user.name=qa -c user.email=qa@example.invalid -c commit.gpgsign=false commit -qam qa-ctl
{ hdr; echo "ctl_file=$f ctl_not_md=$(git -C $X/cp diff --name-only --no-renames $H..HEAD | grep -vc '\.md$') ctl_ht=$(git -C $X/cp diff --name-only --no-renames $H..HEAD | grep -cE '^(harness|tools)/')"; } > $X/S9.txt 2>&1
```

- diff 세는 법: `--name-only --no-renames`는 새 파일·지운 파일을 경로 한 줄로 세고, `--diff-filter=AD`는 새 파일(`--- /dev/null`)과 지운 파일(`+++ /dev/null`)만 센다.
- `[verify] project`는 B0가 이 MR head에서 돌린 결과다.

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1 | bash: 위 블록 줄4 | [없음] `names_not_md=0`, `under_ht=0`. 대조: #9 | | 없음 | f19-S1 |
| 2 | AC1 | bash: 위 블록 줄5 앞 | [없음] `added_deleted=0`. 대조: #3 | | 없음 | f19-S1 |
| 3 | AC1 | bash: 위 블록 줄5 뒤 | [양성] `ctl_added_deleted`≥1(같은 필터가 planning-layer 앞 MR의 새 파일을 잡음) | `PV`가 앞 구현 branch head가 아니면(쌓지 않음) #1~#6 미확인. 앞 branch가 바뀌어 다시 쌓았으면 새 `PV`로 다시 잰다 | 없음 | f19-S1 |
| 4 | AC2 | bash: 위 블록 줄6 | [없음] `left_head=0`(펜스 블록 안 줄은 셈에서 뺌). 대조: #5 | 남은 줄은 `git grep -n` 원문으로 QA가 확인(백틱 한 쌍이 여러 줄에 걸친 경우만) | 없음 | f19-S1 |
| 5 | AC2 | bash: 위 블록 줄6 | [양성] `left_prev`≥1(같은 셈이 바꾸기 전 판에서 잡음) | | 없음 | f19-S1 |
| 6 | AC2 | bash: 위 블록 줄7·줄8 | [없음 아님] `fl_prev` = `fl_head`(형식 줄 내용 같음), `wp` head > prev | | 없음 | f19-S1 |
| 7 | AC3 | bash: 위 블록 끝 두 줄 | [없음 아님] `sr_exit=0`, `verify_exit=0` | `sr_exit=1`이고 상한 초과면 분량 예산 ①②③(③은 사용자 승인 문구 기록)을 기록에서 확인 | 없음 | f19-S1 |
| 8 | AC2 | bash: 위 블록 줄7 | [양성] `fl_ctl` ≠ `fl_prev`(`원장 형식: 2` 한 줄을 `3`으로 바꾼 사본을 같은 sha가 잡음. 같으면 #6 미확인) | | 없음 | f19-S1 |
| 9 | AC1 | bash: 대조 사본 블록 | [양성] `ctl_not_md=1`, `ctl_ht=1`(`tools/`의 md 아닌 파일 하나만 바꾼 커밋을 #1과 같은 `diff --name-only --no-renames` 셈이 잡음. 0이면 #1 미확인) | `ctl_file`이 비면(`tools/`에 md 아닌 파일 없음) #1 미확인 | 없음 | f19-S9 |

## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC1 | #1~#3, #9 |
| AC2 | #4~#6, #8 |
| AC3 | #7 |
