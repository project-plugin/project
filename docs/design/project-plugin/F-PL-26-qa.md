# F-PL-26 QA 시나리오

- 상태: `draft` (r1)
- 입력: [F-PL-26.md](F-PL-26.md). 상한 15,000자. 행 `#`는 1~16이 AC1~AC16과 같고, 17~19는 AC17, 20은 AC18, 21은 AC19, 22~24는 대조 행.
- 외부 도구 출력 줄: 명세 5.1(gh 403 줄, glab 보호 목록 원소). 표의 `ACn` = `F-PL-26-ACn`.

## 공통 규칙

- 마스터가 넘기는 변수: `P`(project 판정 head worktree), `H`(그 40자), `RUN`(실행 폴더). 블록 하나 = 새 `bash` 한 번, 출력은 `$RUN/qa/S<#>.txt`, 첫 3줄은 `HEAD=$H`, `STATUS_LINES=0`, `BASE=<기준 SHA>`이고 아니면 미확인. Python은 늘 `sh $P/harness/py`로 부른다(Windows 스토어 `python3` 자리표시자 회피).
- `사람:`·`마스터:` 단계가 든 행(17~20)의 증거: 사람·마스터는 파일을 만들지 않는다. 마스터는 승인 문구를 `$RUN/qa/S<#>.approve.txt`에 적고, 실행자가 그 단계 뒤 같은 `S<#>.txt`를 쓴다. 첫 3줄 규칙은 그대로이고 그 아래에 래퍼 로그 경로(`$RUN/qa/wrap/<gh|glab>.log`)와 줄 수를 적는다. 승인 문구 파일이 없으면 그 행은 미확인.
- 테스트 실행(B0, 한 번): `bash`: `cd $P && sh harness/py -m unittest -v harness.tests.test_f_pl_26 > $RUN/qa/t26.txt 2>&1; echo exit=$? >> $RUN/qa/t26.txt`. "AC n 테스트" = `grep -E "test_f_pl_26_ac<n>_.* \.\.\. ok$" $RUN/qa/t26.txt`가 하나 이상, 같은 `ac<n>_`의 `FAIL|ERROR|skip`이 0.
- 정의는 명세 5절 머리 그대로: 원격 쓰기 호출(`auth status` 제외, `api` 밖 하위 명령 포함, `-X GET` 제외), 커밋·ref 쓰기 0(저장소 전후 `rev-parse HEAD`·`for-each-ref`, bare origin `for-each-ref` 같음), merge 호출 패턴. 가짜 CLI는 쓰기 줄마다 `report_lines=<n>`과 bare origin branch 목록을 남김(`$RUN/qa/fake/<gh|glab>.log`).
- 토큰·응답 본문은 증거에 싣지 않는다. 계정·호스트는 가명(`<o>`, `<gitlab-host>`, `<시험 그룹>`). 다시 돌리기는 새 `RUN`에서 B0부터.
- 판정자 묶음은 [격리 호출](../../../council/isolation.md) 표("7단계 QA 판정"·공통 행).

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1 | `bash`: AC1 테스트 확인. 조회: origin 7가지 workspace마다 가짜 `gh`·`glab` 로그 줄 수 | [양성] `https://`·`git@`·`ssh://` GitHub 3가지와 `https://GitHub.com/o/r.git`에서 gh 로그 ≥1·glab 0, GitLab 3가지는 반대 | `[git] host`≠origin 호스트 → exit 2 `호스트 다름: 설정 <a>, origin <b>` | 없음 | 3줄, 호스트 7행 |
| 2 | AC2 | `bash`: AC2 테스트 확인. 조회: 추적 파일에 `unity/a.cs`가 있는 임시 문서 저장소에 `sh $P/harness/py $P/tools/init/init.py --workspace $W; echo $?` | exit 2, `문서 저장소에 구현 파일: unity`, `만듦` 줄 수 확인 | 구현 항목 6개 `a`~`f` → `…: a, b, c, d, e 외 1개`. 허용 집합만·커밋 0 → 시작함 | 없음 | 출력, exit |
| 3 | AC3 | `bash`: AC3 테스트 확인. 조회: GitHub·GitLab workspace의 양식 4개 `ls`, `head -1`, 표지 줄 뺀 본문을 `$P/templates/repo/forms/`와 `cmp` | GitHub `.github/…`, GitLab `.gitlab/…` 4개(쓰기 대상 저장소마다). 표지 `<!-- 원본: … @ <40자> -->`, `cmp` 같음, MR 양식에 `Closes #`·`영역 산출물:` | 다른 내용의 양식이 이미 있으면 `다름` 줄, 파일 바이트 그대로 | 없음 | 목록, `cmp` exit |
| 4 | AC4 | `bash`: AC4 테스트 확인. 조회: 1회차 전후 커밋·ref 쓰기 0 항목(저장소 `rev-parse HEAD`·`for-each-ref`, bare origin `for-each-ref`)과 가짜 로그의 원격 쓰기 호출 수 | [없음] 대조: #6. 원격 쓰기 0, 위 항목 전후 같음, 계획 줄과 `승인 값: ` 뒤 12자 | 계획 줄이 없으면 `승인 값` 줄도 없고 exit 0 | 없음 | 전후 값, 쓰기 수 |
| 5 | AC5 | `bash`: AC5 테스트 확인. 조회: 계획 줄을 `printf '%s'`로 이어 `sha256sum \| cut -c1-12`와 `승인 값` 비교. 1회차 바로 2회차. 1회차 뒤 가짜 원격 라벨 추가 후 같은 값으로 2회차 | [없음] 대조: #6. 해시 일치. 바로 2회차는 `승인과 다름` 줄 수 0, 셋팅 MR 만듦 | [없음] 대조: #6. 라벨 추가 뒤: `승인과 다름`, exit 1, 원격 쓰기 0, 커밋·ref 쓰기 0. 값 한 글자 틀려도 같음 | 없음 | 해시 두 값, exit |
| 6 | AC6 | `bash`: AC6 테스트 확인. 조회: GitLab·GitHub 각각 로그 줄 번호(라벨·branches·protect·PATCH·PUT·issues·merge_requests·pulls), MR/PR POST 줄의 bare origin branch 목록 | [양성] 쓰기 호출이 ≥1줄 잡힘. 순서 라벨 → dev → 기본 branch → 보호 → issue → MR(PR), MR 줄 목록에 `chore/<n>-<계정>`(push 선행). MR 대상 `dev`, 본문 `Closes #<n>`. merge 호출 패턴 줄은 [없음] 대조: #22 로 0 | GitLab 라벨 POST는 없는 라벨마다 한 번(저장소 수 무관) | 없음 | 줄 번호 표 |
| 7 | AC7 | `bash`: AC7 테스트 확인. 조회: 셋팅 branch `git log -1 --format=%s`·`git show --name-only`·`git branch --show-current`, assignee를 계정과 다르게 둔 case, 막는 가짜 hook(exit 1, stderr `막음`) case | [없음] 대조: #6. 커밋 exit 0, 메시지 `[#<n>] chore: 과제 체계 셋팅 (init)`, branch `chore/<n>-<계정>`, 파일 = 셋팅 대상 파일(개인 설정 없음), assignee≠계정도 같음 | 막는 hook → `실패 커밋 <저장소>`와 `막음`. 이때 push·MR 호출은 [없음] 대조: #6 로 0 | 없음 | 로그 1줄, 파일 목록 |
| 8 | AC8 | `bash`: AC8 테스트 확인. 조회: `init.defaultBranch=master` 커밋 0 저장소 2회차, bare `for-each-ref`, 로그 순서 | [없음] 대조: #6. 원격 `main`에 메시지 `chore: 과제 체계 첫 커밋 (init)`, dev가 그 SHA, 기본 branch dev, issue·MR 호출은 [없음] 대조: #6 로 0 | bare가 push 거부(hook) → `실패 첫 커밋`, dev·기본 branch 호출 [없음] 대조: #6 로 0 | 없음 | SHA 2값, 순서 |
| 9 | AC9 | `bash`: AC9 테스트 확인. 조회: 저장소 A에 대상 밖 수정 1건, B는 깨끗, C는 새 폴더 `.github/`만 있음. 2회차 후 각 `git log`·출력 | [없음] 대조: #6. A: 커밋 [없음] 대조: #6 로 0, `사람 몫 A: 작업 트리 정리 뒤 다시 부름 (1건)`, 라벨·dev·기본 branch 호출은 있음. B: 셋팅 MR 만듦. C: 커밋함 | 대상 밖 2건이면 `(2건)` | 없음 | A·B·C 줄 |
| 10 | AC10 | `bash`: AC10 테스트 확인(a~f). 조회: 상태 a~f마다 계획 줄 수, `만듦` 줄 수, 쓰기 수, exit | [없음] 대조: #6. (a) 2회차 직후 1회차: 출력은 계정·대상 줄과 `셋팅 MR:` 한 줄(기존 issue·branch·MR 번호, `새로` 0)이고 원격 쓰기 0 [없음] 대조: #6. (b) `건너뜀 MR`, issue·MR·커밋 새로 0. (c) MR POST 실패 뒤: issue 0, MR 1. (d) push 거부 뒤: push 후 MR 1. (e)(f) `만듦` 0·계획 0·exit 0 | (f)는 보호 GET 403 상태에서도 계획 0 | 없음 | 상태 a~f 6행 |
| 11 | AC11 | `bash`: AC11 테스트 확인. 조회: 보호 GET에 `gh: Upgrade to GitHub Pro or make this repository public to enable this feature. (HTTP 403)`, 보호 쓰기 500 case, 기본 branch 쓰기 로그 줄의 `report_lines`와 보고 파일 앞 줄, 되돌리기 명령을 가짜 환경에서 실행한 로그 | [없음] 대조: #6. 403: 계획에 보호 줄 없음, `사람 몫 보호 <저장소>: 호스트가 거부 (403)`, 셋팅 MR 만듦, exit 0. `이전 값`·`사람 몫 되돌리기`가 기본 branch 쓰기 줄의 `report_lines` 안. 되돌리기 실행 → 이전 기본 branch 쓰기·보호 해제 호출 로그 | 500 → `실패 보호`, 셋팅 MR 0, exit 1 | 없음 | 줄 번호, exit |
| 12 | AC12 | `bash`: AC12 테스트 확인. 조회: 저장소 3개, 첫째(그 뒤 마지막) issue POST 실패, 응답 표지 `BODYMARK`를 stdout·보고 파일에서 `grep -c` | [없음] 대조: #6. `실패 issue <저장소>`, 그 저장소 커밋·push·MR 0, 나머지 MR 만듦, exit 1. `BODYMARK` 0은 [없음] 대조: #23 | 마지막 저장소 실패도 같음 | 없음 | 줄, grep 수 |
| 13 | AC13 | `bash`: AC13 테스트 확인. 조회: 3.8 표 6행마다 만든 workspace에서 `--check; echo $?`, 로컬 `origin/dev`가 옛 상태인 case, 모두 맞는 case | [없음] 대조: #6. 각 줄 + exit 3, 모두 맞으면 `셋팅 됨` exit 0, 옛 `origin/dev`여도 원격 트리 기준. 원격 쓰기·커밋·ref 쓰기 0은 [없음] 대조: #6 | 과제 설정 없음 → exit 2. 보호 없어도 `셋팅 됨` | 없음 | 7행 |
| 14 | AC14 | `bash`: AC14 테스트 확인. 조회: 임시 저장소에 실제 hook 연결, branch마다 `git commit --allow-empty -m x; echo $?` | [없음 아님] `mr-x/foo` exit 1 + `branch 이름이 규칙과 다름: mr-x/foo (형식 <유형>/<issue 번호>-<계정>)`. `feature/12-kim` 0, `chore/3-anyone` 0 | `feature/12-kim/x` 1, `Feature/12-kim` 1. detached·rebase 중·첫 커밋 exit 0은 [없음 아님](검사 건너뜀 사례라 막힘 없음이 아니라 통과) | 없음 | branch별 exit 표 |
| 15 | AC15 | `bash`: AC15 테스트 확인. 조회: PATH 앞에 exit 9 가짜 `python3`, 3.10 흉내 가짜 `python`(`import tomllib` 실패), `py`는 첫 인자 `-3`을 떼고 실제 Python에 넘기는 스크립트로. `sh $P/harness/py -c "print(1)"`, hook 커밋, 모두 실패 PATH, `git -C $P ls-files -s harness/py` | 출력 `1`, hook: 규칙 branch exit 0, `mr-x/foo` exit 1. 모드 `100755`. 모두 실패 → exit 127, stderr `Python 3.11 이상을 찾지 못함` | 3.10만 있는 PATH → 127 | 없음 | 출력, 모드 |
| 16 | AC16 | `bash`: AC16 테스트 확인. 조회: `grep -rF` S3·S5·C1 문장 파일 목록, `grep -c "approve-group"`, `sh $P/harness/py $P/harness/checks/stage_read.py --root $P; echo $?` | [없음] 대조: #6. S3·S5 글자 그대로, C1은 `milestone/README.md` 한 곳. stage_read exit 0. `--approve-group`·"GitLab 기준이다"·다른 파일 C1 0은 [없음] 대조: #24 | `중복:` 줄 0도 같은 대조 | 없음 | 파일 목록, exit |
| 17 | AC17 | `마스터:` `<시험 그룹>`에 새 저장소 2개(문서용 커밋 0, 구현용 README 커밋 1개), 사용자 승인 문구를 `S17.approve.txt`에 기록. 실행자: `$RUN/qa/wrap`에 기록용 `glab` 래퍼, `sh $P/harness/py $P/tools/init/init.py` 1회차 → 쓰기 계획 확인 → `--approve` 2회차 → `--check` | [없음] 대조: #6. 1회차 쓰기 래퍼 로그 [없음] 대조: #6. 2회차: 라벨(그룹), 첫 커밋(문서용), dev, 기본 branch dev, 보호, 구현용 issue·MR. `--check` exit 3 `셋팅 MR merge 전` | 1·2회차 사이 라벨 추가 → `승인과 다름`. 구현용에 수정 파일 → `사람 몫 … 작업 트리 정리` | 시험 그룹·승인 문구 없음 | 3줄, 래퍼 로그 경로, 줄 수 |
| 18 | AC17 | `마스터:` GitHub 무료 사용자 계정 `<o>`에 private 저장소 2개(같은 구성), 사용자 승인 문구 기록. 래퍼 `gh`. 17과 같은 순서 | 17과 같음, 라벨은 저장소마다. 보호는 `사람 몫 보호 <저장소>: 호스트가 거부 (403)`, 셋팅 PR 만듦, merge 전 `--check` exit 3 | 보호가 성공하면 플랜 가정 위반으로 판정 실패 | 시험 계정·승인 문구 없음 | 17과 같음 |
| 19 | AC17 | `사람:` 17·18의 셋팅 MR·PR merge(`마스터:` 아님). 실행자: `--check` → 같은 인자 1회차 → 같은 `--approve` 2회차(래퍼 로그) | [없음] 대조: #6. merge 뒤 `--check` exit 0 `셋팅 됨`. 다시 돌림: `만듦` 줄 수, 계획 줄 수, 래퍼 로그 쓰기 호출 수 모두 0은 [없음] 대조: #6 | merge 전 다시 돌려도 새 MR 호출 [없음] 대조: #6 로 0. 보호 403 저장소도 `셋팅 됨` | 17·18 미완 | 3줄, 래퍼 로그 줄 수 |
| 20 | AC18 | `bash`: AC18 테스트 확인(a~f). 조회: (a) origin 없음 (b) `auth status` exit 1 (c) `protected_branches = ["main"]` (d) `--check --approve x` (e) 기본 branch 쓰기 403 (f) `repos`에 Plugin 저장소, 각각 출력·exit·쓰기 수·커밋·ref 쓰기 | [없음] 대조: #6. (a) `사람 몫 <저장소>: origin 없음` exit 0. (b) `조회 미확인 (<gh\|glab> 인증 없음)` exit 0. (c) exit 2 `protected_branches에 dev 없음`. (d) exit 2. (e) `실패 기본 branch`, exit 1. (f) Plugin 저장소로 가는 원격·커밋·ref 쓰기와 양식 만듦은 [없음] 대조: #6 | (a)(b)(c)(d)는 원격 쓰기 [없음] 대조: #6 | 없음 | 6행, exit |
| 21 | AC19 | `bash`: `cd $P && sh harness/py -m unittest harness.tests.test_f_pl_24 > $RUN/qa/t24.txt 2>&1; echo exit=$?`, 바뀐 테스트 `git diff -W $(git merge-base HEAD origin/dev) -- harness/tests/test_f_pl_24.py`에서 hunk가 든 `def test_*` 이름 집합 | exit 0. 그 집합 ⊆ 명세 AC19 허용 목록(이름 8개, 글자 그대로) | 목록 밖 이름이 있으면 판정 실패 | 없음 | exit, diff 줄 |
| 22 | AC6 | `bash`: merge 패턴(`/merge` 경로, `pr merge`, `mr merge`)을 가짜 로그 3줄(`merge_requests/7/merge`, `pulls/7/merge`, `pr merge 7`)에 `grep -cE` | [양성] 3줄 모두 잡힘(3) | 없음 | 없음 | 수 |
| 23 | AC12 | `bash`: 응답 파일의 `BODYMARK`를 응답 파일과 가짜 CLI stdout 원본에서 `grep -c` | [양성] 1 이상 | 없음 | 없음 | 수 |
| 24 | AC16 | `bash`: C1 문장을 임시 `$RUN/qa/dup/`의 파일 둘에 복사해 `stage_read.py --root`를 돌림 | [양성] `중복:` 줄 ≥1 | 없음 | 없음 | 줄 |

## 작성 중 발견

| # | 항목 | 내용 |
| --- | --- | --- |
| 1 | AC17 래퍼 | 실행자가 `$RUN`에 만드는 래퍼가 `gh`·`glab`을 실제 호스트로 넘기므로 쓰기는 호스트에서 일어남. 승인 문구 기록 형식(파일 위치)은 시나리오가 정함 |
| 2 | AC17 순서 | 행 19는 `사람:` merge 뒤에만 가능해 행 17·18 뒤. Draft 해제 뒤 금지에는 안 걸림 |
| 3 | AC17 GitHub 플랜 | 무료 계정이 아니면 보호가 성공해 기대와 어긋남. 시험 계정 플랜을 7단계 전에 확인해야 함 |
| 4 | AC19 기준 | 공통 3줄의 `BASE`를 dev merge-base로 읽음. 허용 목록의 "승인 인자 테스트" 함수 이름은 명세에 없어 판정자가 목록과 대조해야 함 |
