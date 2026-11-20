# 마일스톤

안건 하나를 끝까지 가져가 닫는 작업 단위다. 단계마다 누가 하는지, 무엇을 입력받는지, 언제 끝나는지, 무엇을 남기는지를 정한다. 이 파일은 공통 규칙과 목차이고, 단계 규칙은 [단계 파일](#단계-파일)에 있다.

**L0 작업(판단이 필요 없는 수정: 오타, 링크, 설정 한 줄, 정해진 스펙의 테스트 추가)은 마일스톤을 쓰지 않는다.** [Git 절차](../rules/git-workflow.md)만 따른다. 단계는 [회의체](../council/README.md#단계-고르기) 기준이다.

**전환:** 진행 중인 마일스톤은 기록 0절에 적은 `project` SHA의 규칙으로 끝까지 간다(`git show <SHA>:<경로>`). 사용자가 원하면 다음 단계 경계부터 새 규칙으로 바꾸고 기록에 `전환: <단계>부터 <SHA>`를 적는다. 지난 산출물은 다시 만들지 않는다.

## 구조

```
마일스톤      GitLab 그룹 마일스톤 <slug>  +  [docs] plans/<user>-<YYYY-MM-DD>-<slug>.md (기록)
 └─ 마일스톤 원장  문서 저장소의 issue, 마일스톤 하나에 하나 (계획·상태판)
     └─ 저장소 issue  구현 저장소마다 하나 (작업 지시서) → branch → MR
```

| 층 | 어디에 | 무엇을 | 누가 쓰나 |
| --- | --- | --- | --- |
| 마일스톤 | GitLab 그룹 마일스톤 (`[git] group`) | 원장·저장소 issue를 묶어 진행률을 보여 준다 | 마스터, 0단계 |
| 마일스톤 기록 | `[docs] plans`/`<user>-<YYYY-MM-DD>-<slug>.md` | 단계별 결과와 판단, 측정값 | 마스터, 단계가 끝날 때 |
| 마일스톤 원장 | 과제 설정이 있는 문서 저장소의 issue (라벨 `ledger`) | 계획, 일감 표(배정·MR·단계·회차·상태), **AC 판정 표(정본)** | **본문·댓글 모두 마스터** |
| 저장소 issue | 구현 저장소마다 | 작업 지시서([템플릿](templates/repo-issue.md)) | 마스터 |

- 이름: `<user>`는 GitLab 계정명(`glab api user`의 `username`), `<YYYY-MM-DD>`는 0단계 컨펌일, `<slug>`는 영어 소문자·숫자·하이픈 2~4단어. GitLab 마일스톤 제목은 `<slug>`, 원장 제목은 `[<slug>] <한 줄 목표>`([템플릿](templates/milestone-ledger.md)).
- **원장은 계획과 진행 중 상태, 기록은 판단·근거·측정, 문서 issue는 설계·기록을 올리는 문서 MR 몫이다.** 닫을 때 원장 최종 상태를 기록에 옮긴다.

## 주체와 권한

| 주체 | 하는 일 | 도구 | GitLab·원격 |
| --- | --- | --- | --- |
| 사람 | 착수안·1단계 끝 승인, 설계 미정·판정 값 결정, 면제, ⚠ 승인, **merge**, 회고 승인 | GitLab | merge |
| 마스터 | 분해·배정·결과 회수, 리뷰용 diff, Draft 해제(게이트), 기록, 요약 회의록, 인수인계서 | 전부 | **issue·댓글·라벨·MR·Draft 해제·push를 혼자 한다** |
| 판단 역할 (반론자·4단계 리뷰어·7단계 QA 판정은 [격리 호출](../council/isolation.md), 그 밖은 직접 읽기. 툴별 에이전트는 [툴 표](../README.md#새-과제에-붙이기)) | 검토, 코드 리뷰(마스터가 준 diff 파일), QA 판정 | 읽기 전용 | 없음 |
| 구현자 ([implementer](../agents/implementer.md)) | 저장소 issue 하나 구현, 로컬 커밋, 보고 파일 | 편집 + 셸 | **없음** (push·glab 쓰지 않음) |
| 실행자 ([runner](../agents/runner.md)) | `verify`, 6단계 구동·측정, 7단계 시나리오 실행, 증거 수집 | 읽기 + 셸, 편집 없음 | **없음** |

- GitLab에 닿는 주체를 마스터 하나로 두는 것은 **지시문**이다. 서버가 막는 것은 봇 토큰 요청의 보호 branch merge·push뿐이다([Git 절차](../rules/git-workflow.md#6-누가-무엇을)). 같은 PC에 사람 로그인이 남아 있어 구현자·실행자와 `GITLAB_TOKEN` 없이 부른 마스터 명령은 사람 계정으로 쓸 수 있다. 실행자의 "편집 없음"도 지시문이고, 실행 전후 `git status` 확인은 보조 수단이다.
- **GitLab 주체 확인:** 0단계 컨펌 뒤 문서 issue를 만들기 전에 마스터가 한다(읽기 GET은 사람 로그인으로 해도 된다). `user.toml`에 `agent_token_item`이 없거나 견본 `<…>` 그대로면 봇 토큰을 쓰지 않는다: 기록 0절 `GitLab 주체: glab <사람 계정> / push <사람 계정> (봇 토큰 설정 없음)`, 서버 강제는 적용되지 않는다. 항목 이름이 있으면 꺼내 그 토큰으로 `glab api user`의 username·id, 저장소마다 `members/all/<id>`의 `access_level`과 `protected_branches`를 읽는다. 봇 `access_level`이 모든 저장소에서 30 이하이고 username이 사람 계정과 다르고 `[git] protected_branches`마다 merge·push가 40 이상이면 이 마일스톤의 GitLab 쓰기·push는 모두 봇 토큰으로 하고(명령은 [Git 절차](../rules/git-workflow.md#6-누가-무엇을)) `GitLab 주체: glab <봇> / push <봇>`을 적는다. 보호 branch가 40 미만이면 기록에 적고 그 branch에는 서버 강제가 없다고 사용자에게 알린다.
- **멈춤:** 항목 이름은 있는데 꺼낼 수 없음(항목 없음, 키체인 거부, 빈 값, macOS 아님), `glab api user` 실패, `access_level` 40 이상, username이 사람 계정과 같음, 마일스톤 중간에 꺼내기 실패(401 포함)면 GitLab 쓰기·push를 하지 않고 사용자에게 올린다. **사람 계정으로 대신 진행하지 않는다.** 사용자가 사람 계정으로 하라고 말하면 그 문구를 기록 0절과 사람 개입 표에 적고 설정 없음 줄로 쓴다.
- 판단 역할의 출력은 [요약 회의록과 원문](../council/minutes.md)대로 남긴다(회의 폴더에는 요약만 커밋한다). 구현자는 로컬 커밋까지, 실행자는 실행과 보고 파일까지만 한다. 구현자·실행자 보고는 실행 폴더(`<workspace>/.runs/<slug>/`)에 `<단계>-<저장소>-<회차>-<head SHA 7자리>.md`로 남기고 마스터에게는 요약만 돌려준다. 원장 댓글에 올리기 전에 **마스터가 보고 파일을 읽고** 보호 데이터 값·비밀값(토큰, 환경 변수)이 없는지 확인한 뒤 파일째 올린다([Git 절차](../rules/git-workflow.md) 7절 `@file`). 하네스는 GitLab 댓글을 검사하지 않는다. 증거는 원장 댓글로 올린 것을 링크한다.
- 하위 에이전트를 부를 때 모델을 **반드시 지정**한다(`~/.config/project/models.toml`, [모델 등급](../council/models.md)).

## 단계 한눈에

| 단계 | 담당 | 하는 일 | 끝나는 조건 | 사람 |
| --- | --- | --- | --- | --- |
| 0. 안건 검토 | 마스터 + 검토자 | 검토 결과 + 착수안 | 사용자 컨펌 | **승인** |
| 1. 설계 | 작성자 1 + 리뷰어 최대 2 | 기능 명세, CP, ADR, AC 표, QA 시나리오, 2단계 요약 | 리뷰 `끝남`(요약 회의록 커밋), AC ID 확정, 결과에 영향 주는 `설계 미정` 0, 1단계 끝 승인 | **승인** (2단계 요약 첨부) |
| 2. 원장 작성 | 마스터 | 원장, 저장소 issue, 배정 | 원장 완료 조건 | 보고만 (요약 항목별 대조, 다르면 예외) |
| 3. 구현 | 구현자 | 설계대로 구현, 로컬 커밋 | 고정 형식 보고 | 없음 |
| 4. 검수 | 실행자 → 리뷰어 | `verify`, AC ID 검사, 코드 리뷰, 수정 | `verify` exit 0 + AC ID 검사 exit 0 + 리뷰 `끝남` | 없음 |
| 5. MR | 마스터 | push, Draft MR | MR 있음 | 보고만 |
| 6. 구동·검증 | 실행자 | 기능의 branch를 함께 띄워 AC를 잰다 | AC 표에 증거 | 없음 |
| 7. QA | 실행자 + QA 판정 | 시나리오 실행, 판정 | [Draft 게이트](stages/6-7-verify.md#draft-게이트) 충족 → 마스터가 Draft 해제 | 보고만 (면제는 예외) |
| 8. merge | **사용자** | 원장 순서대로 merge | merge, 두 번째 문서 MR merge | **merge** (diff 검토) |
| 9. 회고 | 사용자 + 마스터 | 측정값으로 승격·조정 | 기록 `completed` | **승인** (원문 삭제 확인 포함, [minutes.md](../council/minutes.md#원문-삭제)) |

- 사람 승인은 0단계, 1단계 끝, merge, 9단계 회고, 예외 다섯 지점이고 줄이지 않는다. **예외:** 설계 미정, ⚠ 승인, 면제, 사용자 넘김, 상한 초과, 0단계로 되돌아감, 분량 예산 초과, 승인한 2단계 요약과 결과가 다름. "다름"은 마스터 혼자 "같음"으로 닫지 않는다.
- QA는 **merge 전에** 한다. merge 후 결함은 bugfix issue가 되기 때문이다.
- 4·6·7단계는 **구현자 자기 보고만으로 닫히지 않는다.** 구현자 보고는 실행자·리뷰어·QA가 다시 확인한다. 실행자 보고도 에이전트 보고이며 기계 판정이 아니다.

## 단계 파일

단계 하나를 진행할 때 이 파일, 그 단계 파일, 그 파일 첫 줄 `함께 읽음:`의 파일만 읽는다.

| 단계 | 파일 | 함께 읽음 |
| --- | --- | --- |
| 0 | [stages/0-intake.md](stages/0-intake.md) | 회의체 README, meeting, evidence, isolation, minutes, 요약 양식 |
| 1 | [stages/1-design.md](stages/1-design.md) | review, evidence, isolation, minutes, 요약 양식 |
| 2 | [stages/2-ledger.md](stages/2-ledger.md) | 없음 |
| 3·4·5 | [stages/3-5-build.md](stages/3-5-build.md) | 1단계와 같음 |
| 6·7 | [stages/6-7-verify.md](stages/6-7-verify.md) | evidence, isolation, minutes, 요약 양식 |
| 8·9 | [stages/8-9-close.md](stages/8-9-close.md) | 1단계와 같음 + backlog |

주제 파일: [review.md](review.md)(리뷰 지적 처리, 작은 변경), [backlog.md](backlog.md)(승격 대기), [요약 회의록과 원문](../council/minutes.md).

**분량 예산** (`wc -m`): 단계 하나에 읽는 규칙 30,000자, `skills/milestone/SKILL.md` 3,500자, [격리 묶음](../council/isolation.md) 규칙 사본 12,000자, QA 시나리오 기능 하나 15,000자. 넘기려면 그 변경에서 사용자 승인(예외)을 받고 문구를 기록한다.

## ID 규칙

| 대상 | 형식 | 예 | 정하는 곳 |
| --- | --- | --- | --- |
| 기능 | `F-<영역>-<번호>` | `F-UI-01` | 영역 v0의 기능 목록 |
| 완료 조건 (AC) | `<기능 ID>-AC<n>` | `F-UI-01-AC2` | 기능 명세의 AC 표 |
| 테스트 식별자 | 소문자, `-`→`_` | `test_f_ui_01_ac2_<설명>` | 구현 |
| 요구사항 | `REQ-<번호>` (세 자리, 과제 하나에 일련번호) | `REQ-001` | 과제 요구사항 정의서(`deliverables/requirements.md`). 기능과의 대응은 기능 명세 머리 `- 요구사항:` |

- `<영역>`은 대문자 영문 2~4자다. 영역 v0에서 한 번 정하고 바꾸지 않는다. 착수안부터 회고까지 같은 ID를 쓴다.
- **완료 조건의 원본은 기능 명세의 AC 표 하나다.** 원장·저장소 issue·QA 시나리오는 AC ID와 링크만 적고 문장을 복사하지 않는다. AC가 바뀌면 기능 명세만 고친다.
- 기록에 ID를 실제로 썼는지 적는다. AC ID 검사는 `harness/checks/ac_ids.py`(4단계)다.

## 회차, 멈춤, 이어받기

- 원장 일감 표에 **회차**(구현 실행 수, 리뷰 수정 수, QA 반려 수)와 단계·상태를 둔다. 상태 `멈춤`이면 멈춤 사유 칸을 채운다.
- 기존 상한을 쓴다: 리뷰 blocker·major 수정 2회(세는 법은 [리뷰 지적 처리](review.md)), QA 반려 2회. 넘으면 사용자에게 올린다. 새 상한 수치는 회차 기록을 본 뒤 회고에서 정한다.
- **이어서 키**: `<slug>`. 따로 발급하지 않고 원장 계획 절에 적는다. 옛 키 `<slug>/<기능 ID>`도 받는다: `<slug>`로 원장을 찾고 일감 표에서 그 기능 ID 행부터 보여 준다.
  - `/project:milestone 이어서 <키>`면 마스터는 아래 순서로 상태를 복원하고, **복원한 상태(단계, 저장소별 회차·상태, 멈춤 사유, 기다리는 사람 확인)와 다음 할 일을 먼저 보고한 뒤** 진행한다.
  - 멈춤 사유가 사람 몫(설계 미정 답, ⚠ 승인, 컨펌, 상한 초과)이면 그 질문부터 다시 묻는다. 키는 사람 확인을 건너뛰는 승인이 아니다. 사람 확인 지점은 건너뛰지 않는다.
  - `<slug>`로 원장이 0개면 진행하지 않고 비슷한 이름을 보여 준다. 형식 1 원장(기능별, 이 변경 전 마일스톤)이 여럿이면 열린 원장을 표로 보여 주고 고르게 한다.
- **이어받기**: ① 기록과 문서 MR branch의 plans ② 원장 본문(일감 표·AC 판정 표) ③ 저장소 issue의 branch head와 MR 상태 ④ 실행 폴더의 마지막 보고를 읽는다. 어긋나면 git·GitLab의 실제 상태를 사실로 보고 원장을 고친다.

## 병렬

원장 하나 안의 기능 여럿, 같은 저장소의 issue 여럿, 쌓인 branch(아래 issue head에서 위 issue를 시작)를 함께 돌리는 규칙이다. 계약이 걸린 저장소 사이는 이 절 밖이다(2단계 6번).

- **동시 구현 상한:** 마일스톤 전체에서 원장 일감 표 `단계`가 `3`인 행 2개(`추정`, [승격 대기](backlog.md)).
- **`depends_on`:** 저장소 issue `## 실행`에 `depends_on: <저장소 이름>#<번호>[, …]` 또는 `depends_on: 없음`. 쌓으면 위 issue에 아래 issue를 적는다. 원장 일감 표 칸도 같은 값이고 merge 순서는 그 위상 순서(아래 먼저)다. 쌓는 의존은 하나만, 나머지는 merge된 뒤 시작한다.
- **경로 겹침 (2단계):** 같은 저장소 issue끼리 `paths`를 짝마다 비교해 원장 `겹침:` 줄에 적는다. `paths` 항목은 파일이나 디렉터리(끝 `/`) 경로이고 glob은 쓰지 않으며 앞의 `./`는 없는 것으로 본다. 두 항목이 같거나 한쪽이 디렉터리이고 다른 쪽이 그 아래 경로면 겹친다. 공용 파일(`verify.py`, lock 파일, `README.md` 등)도 같다. 겹치면 `depends_on`으로 쌓거나 차례로 하고 따로 동시에 구현하지 않는다.
- **쌓인 branch (3·4단계):** 위 branch는 아래 issue의 현재 head에서 만들고 아래 head가 바뀌면 들여온다(head 변경). 4단계 리뷰 diff는 `depends_on` head가 이 head의 조상(`git merge-base --is-ancestor`)이고 아래 MR이 merge 전이면 `git diff <depends_on head>..<head>`, 아니면 `merge-base(origin/<default_branch>, head)..head`다. 같은 기준의 `git diff --name-only`가 모두 `paths` 안인지 보고 원장에 적는다(밖이면 3단계 `paths` 밖 규칙, 겹침 다시 판정).
- **merge (8단계):** 첫 문서 MR → `depends_on` 순서 → 두 번째 문서 MR → 세 번째 문서 MR. 마일스톤 MR은 모두 merge commit으로 merge한다. 쌓인 MR은 Draft 게이트의 갈음 줄로 판정 head를 채운다.
- **merge 뒤 검증:** merge마다 마스터가 merge commit worktree에서 실행자에게 `verify`와 AC ID 검사(merge된 MR이 닫은 issue마다)를 돌리게 하고 원장 `### merge 뒤 검증` 표에 적는다. 실패하면 되돌리지 않고 bugfix 일감을 만들어 사용자에게 올린다.
- **아래만 merge:** 위 MR이 아래 merge(`merged_at`, 재판정 뒤에는 마지막 재판정 날) 뒤 7일(`추정`) 넘게 merge되지 않거나 위 기능이 QA 반려 상한에 닿으면, 아래 MR이 닫은 issue의 AC 행을 그때 `default_branch` head에서 다시 판정하고(6단계 측정, 7단계 시나리오) head 칸에 새 head를 덧붙인다. 마스터는 단계 보고마다, 그리고 위 MR Draft 게이트 전에 원장 `아래만 merge:` 줄의 날짜를 본다.

## 기록

- 기록은 [구조](#구조)의 이름으로 [템플릿](templates/milestone-log.md)을 따른다. 0단계 회의는 `[docs] meetings`에 남기고 링크한다.
- 측정값은 기록에 그때그때 적는다. 단계가 끝날 때 비용 표도 적는다.
- 한 단계가 막히면 다음 단계로 넘어가지 않고 막힌 이유를 적는다. 단계를 건너뛰면 이유를 적는다.

## 옮긴 절

밖에서 이 파일의 옛 앵커로 들어왔으면 이 표로 찾는다.

| 옛 앵커 | 새 위치 |
| --- | --- |
| `리뷰-지적-처리응답과-재확인` | [review.md](review.md#리뷰-지적-처리응답과-재확인) |
| `리뷰-원문-보존` | [council/minutes.md](../council/minutes.md#요약-회의록과-원문) (절 이름 바뀜) |
| `draft-게이트` | [stages/6-7-verify.md](stages/6-7-verify.md#draft-게이트) |
| `7-qa` | [stages/6-7-verify.md](stages/6-7-verify.md#7-qa) |
| `결함이-나왔을-때` | [stages/6-7-verify.md](stages/6-7-verify.md#결함이-나왔을-때) |
| `5-mr` | [stages/3-5-build.md](stages/3-5-build.md#5-mr) |
| `화면-설계` | [stages/1-design.md](stages/1-design.md#화면-설계) |
| `영역-산출물` | [stages/8-9-close.md](stages/8-9-close.md#영역-산출물) |
| `승격-대기` | [backlog.md](backlog.md#승격-대기) |
| `설계-반영`, `구현-보고-고정-형식`, 그 밖의 단계 절 | 단계 파일의 같은 제목 ([단계 파일](#단계-파일)) |

### 리뷰 지적 처리(응답과 재확인)

[review.md](review.md)로 옮겼다.

### 화면 설계

[stages/1-design.md](stages/1-design.md#화면-설계)로 옮겼다.
