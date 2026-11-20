# project — 들고 다니는 작업 방식

과제가 바뀌어도 그대로 쓰는 작업 방식(규칙·회의체·마일스톤·스킬·하네스)이다. 새 과제에서는 이 폴더를 가져오고 **무엇을 만드는가**(과제 설정 + 문서)만 새로 쓴다.

```
<workspace>/
├── project/            # 이 폴더: 어떻게 (과제 무관)
├── docs/               # 무엇을: project.toml, 제약·설계·계약·계획
│   └── project.toml
└── <구현 저장소들>/
```

에이전트 규칙은 [AGENTS.md](AGENTS.md)에, 마일스톤(안건 검토부터 merge·회고까지)은 [milestone/README.md](milestone/README.md)에, 회의체는 [council/README.md](council/README.md)에, Git 절차는 [rules/git-workflow.md](rules/git-workflow.md)와 [rules/git-identity.md](rules/git-identity.md)에 있다. 설계·구현·리뷰·검증·QA가 함께 쓰는 구조 기준(추상화 조건, 변경 예상 지점, 공통 질문 8개, ADR)은 [rules/engineering-principles.md](rules/engineering-principles.md)에, 데이터 분석·모델링·평가가 함께 쓰는 신뢰 기준(누수·분할·베이스라인, 정답 없는 평가, 같은 조건 비교, 모델 결정 기록)은 [rules/data-ai-principles.md](rules/data-ai-principles.md)에 있다.

## council과 milestone

한 줄로: **council은 정하고, milestone은 만든다.** milestone이 진행 중에 council을 불러 쓴다.

| | council (회의체) | milestone (마일스톤) |
| --- | --- | --- |
| 목적 | 안건 하나를 **결정·검토**한다 | 기능·모델 하나를 **merge까지 완성**한다 |
| 결과물 | 지적 표(L2) 또는 요약 회의록·리포트(L3) | 설계(AC 표·QA 시나리오), 원장·저장소 issue, 코드, MR, QA 판정, 기록, 회고 |
| 에이전트 | `council-member`(읽기 전용), 반론자는 `council-isolated` | 그 둘 + `implementer`(구현) + `runner`(실행·측정) |
| 사람 | 결론 중 최종 결정 | 착수안 컨펌, 1단계 끝 승인, merge, 회고 승인, 예외 |
| 원본 문서 | [council/README.md](council/README.md), [회의 절차](council/meeting.md) | [milestone/README.md](milestone/README.md#단계-파일) |

| 상황 | 쓰는 것 |
| --- | --- |
| 바꾸는 것 없이 묻거나 설명을 원한다 | 답변 |
| 판단이 필요 없는 수정 (오타, 링크, 설정 한 줄) | L0, [Git 절차](rules/git-workflow.md)만 |
| 판단의 핵심 사실이 아직 확인되지 않았다 | council → **확인 먼저** (회의 안 함) |
| "어떻게 할까"처럼 열려 있고 대안이 둘 이상 | **council L3 회의** |
| 새로 정할 것이 있는데 사람이 안을 만들어 왔다 | **council L2 검증** |
| 결과가 merge돼야 한다 (기능·모델 구현) | **milestone** (0단계에서 council 단계 판단, 승인된 안이면 L1) |

되돌리기 어렵거나 비용이 큰 일(데이터·파일 삭제, 인프라 변경, 고객에게 나가는 산출물)은 어느 단계든 **⚠ 사람 승인**을 한 번 받는다. 단계 기준의 원본은 [단계 고르기](council/README.md#단계-고르기)다. 방향이 열려 있으면 council(L3)로 먼저 정하고 그 결론으로 milestone을 시작한다.

## 새 과제에 붙이기

1. `project/`를 workspace에 clone한다.
2. 문서 저장소에 [templates/project.toml](templates/project.toml)을 복사해 과제 값을 채운다. 작업자마다 개인 설정 `~/.config/project/user.toml`([견본](templates/user.toml): issue·MR 담당자)과 `~/.config/project/models.toml`([견본](templates/models.toml))을 둔다.
3. GitLab 그룹 라벨을 만든다: 유형 라벨 `feature`, `bugfix`, `hotfix`, `docs`, `chore` ([Git 절차](rules/git-workflow.md) 1절).
4. 하네스를 건다. 설정에 적힌 저장소마다 `core.hooksPath`와 `project.config`를 지정한다.

   ```bash
   python project/harness/install.py docs/project.toml
   ```

   과제 설정 `[workspace] repos`에 저장소를 더하면 설치 스크립트를 다시 돌린다.

5. 툴을 연결한다.

| 툴 | 규칙 | 스킬·역할 | 지시 파일 이름 | 출력 원문 위치 | 못 막음 | 격리 |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Code | 저장소 `CLAUDE.md`에 `@../project/AGENTS.md` | plugin 설치: `/plugin marketplace add <workspace>/project` → `/plugin install project@project` | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/` (파일을 Read하면 그 폴더와 위쪽의 `CLAUDE.md`가 들어온다) | 하위 에이전트 대화 기록의 마지막 응답 | 환경 정보(작업 폴더 경로 등), MCP 서버 지시문 | 확인함(2.1.326 (Claude Code), 툴 확인 시험) |
| Codex | 저장소 `AGENTS.md` 첫머리에 `../project/AGENTS.md`를 먼저 읽으라고 적음 | plugin 설치 (`.codex-plugin/plugin.json`) | `AGENTS.md` | 정하지 않음 | 환경 정보, MCP 지시문 (추정) | 미확인 |
| Antigravity | 저장소 `AGENTS.md`(위와 같음) | 저장소 `.agents/skills`를 `../project/skills`로 연결(junction) | `AGENTS.md`, `GEMINI.md`, `.agents/` | 정하지 않음 | 환경 정보, MCP 지시문 (추정) | 미확인 |

격리 수단과 호출 기록 위치는 [격리 호출](council/isolation.md#툴별-수단)에 있다. 격리 칸 값과 시험 방법은 [격리 호출](council/isolation.md#툴-확인-시험)을 따른다(통과면 `확인함(<버전>, 툴 확인 시험)`, 시험 안 함이면 `미확인`).

6. 구현 저장소의 `.gitlab-ci.yml`에 [ci/mr-body.yml](ci/mr-body.yml)을 불러 MR 본문의 "영역 산출물" 줄을 검사한다(준비는 파일 머리말).
7. 화면 시안 도구를 쓰려면 한 번 준비한다: `pip install playwright`, `cd project/tools/mockup && npm install` ([도구 설명](tools/mockup/README.md)).
8. (선택, macOS) 마스터의 GitLab 쓰기·push를 봇(Developer) 토큰으로 보내려면 키체인에 토큰을 한 번 넣고 항목 이름만 `user.toml`의 `agent_token_item`에 적는다. 아래 명령은 **Claude Code `!`가 아니라 별도 터미널 앱에서** 실행한다(`!`에는 TTY가 없어 값을 물을 수 없고 빈 값이 저장된다). `-w`를 맨 끝에 값 없이 두면 `security`가 값을 두 번 물어 셸 기록에 남지 않는다. 확인은 값 없이 접두사 일치(1/0)와 길이만 본다: `security find-generic-password -s <항목 이름> -w | awk '{print (substr($0,1,6)=="glpat-"), length($0)}'`. 쓰는 법은 [Git 절차](rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명) 6절이다.

   ```bash
   security add-generic-password -a "$USER" -s <항목 이름> -w
   ```

| 스킬 | 언제 |
| --- | --- |
| `milestone` | 안건을 마일스톤으로 진행 (안건 검토 → 설계 → 원장 → 구현 → 검수 → MR → 구동·검증 → QA → merge·인수인계서 → 회고) |
| `council` | 검토 단계 판단과 L2 검증·L3 회의 |
| `ui-mockup` | 화면 시안 HTML → PNG → 검토용 PPT |
| `brief` | 대충 말한 요청을 현재 문서·코드에 근거한 설계 요청서로 바꿔 `[docs] briefs`에 저장. 요청서가 아닌 안건이면 `milestone`이 0단계 ① 전에 부른다. 요청서는 `/project:milestone <요청서 경로>`로 넘긴다 |
| `integration-test` | 개발을 다 마친 뒤 사용자가 직접 불러 여러 영역을 함께 띄워 시험하고 결과를 `integration-tests.md`에 남긴다(마일스톤은 부르지 않음) |

툴별 plugin 형식은 자주 바뀐다. 설치할 때 각 툴 문서로 매니페스트 형식을 다시 확인한다(마지막 확인 2026-11-14, Codex 매니페스트는 미검증).

## 강제 장치

규칙을 기계가 막는지, 지시문인지 한곳에서 본다. 행은 ① 강제 장치가 있는 규칙 ② 한 번 이상 어겨진 지시문(강제 장치 칸 "없음")만 둔다. 지시문이 처음 어겨지면 행을 더하고 위반 기록에 마일스톤 slug·날짜를 위반마다 하나씩 적는다. 위반 기록이 두 개가 되면 회고 승격 후보다([AGENTS.md](AGENTS.md) 원칙 6). 표 행과 본문 표시는 규칙 칸의 `파일#절` 링크로 짝짓는다. 절은 본문 표시가 있는 줄에서 가장 가까운 위쪽 heading이다. 본문에 규칙 문장이 없는 행은 링크를 두지 않는다.

| 규칙 | 강제 장치 | 시점 | 설정 키 | 위반이 보이는 곳 | 위반 기록 |
| --- | --- | --- | --- | --- | --- |
| [보호 branch 직접 커밋 금지](rules/git-workflow.md#2-기준-branch) | `하네스` | pre-commit | `[git] protected_branches` | 커밋 거부 메시지 | - |
| [커밋 메시지 형식](rules/git-workflow.md#4-커밋-메시지) | `하네스` | commit-msg | `[git] commit_pattern` | 커밋 거부 메시지 | - |
| [커밋 신원 일치](rules/git-workflow.md#4-커밋-메시지) | `하네스` | pre-commit | `[git] identity` | 커밋 거부 메시지 | - |
| [보호 데이터 파일(확장자·경로) stage 금지](rules/git-workflow.md#4-커밋-메시지) | `하네스` | pre-commit | `[data] protected_globs` | 커밋 거부 메시지 | - |
| 큰 파일 커밋 금지 | `하네스` | pre-commit | `[data] max_file_mb` | 커밋 거부 메시지 | - |
| [MR 설명의 영역 산출물 줄](milestone/stages/3-5-build.md#5-mr) | `CI` | MR 파이프라인 (`ci/mr-body.yml`을 불러 쓴 구현 저장소) | - | MR 파이프라인 실패 | - |
| [테스트 AC마다 통과한 테스트](milestone/stages/3-5-build.md#4-검수) (`harness/checks/ac_ids.py`) | 스크립트 (손으로) | 4단계 실행자, merge 뒤 검증 | `[verify]` | AC ID 검사 exit 1·2 | - |
| [Draft 게이트](milestone/stages/6-7-verify.md#draft-게이트) (`harness/checks/draft_gate.py`, 면제는 미확인·빈 판정만) | 스크립트 (손으로) | 7단계 끝·Draft 해제 직전 마스터 | `[git] host`·`group`·`ledger_repo` | 게이트 exit 1·2, 원장 Draft 게이트 줄의 스냅숏 sha256 | `plugin-retro-promote` (2026-11-19) |
| [merge는 사람이 (보호 branch)](rules/git-workflow.md#merge는-사람이) | 서버 | 마스터 쓰기·push (봇 토큰 요청만) | `agent_token_item` (`user.toml`) | GitLab 거부 응답, 기록 0절 `GitLab 주체`와 다른 작성자 | - |
| [수정 상한](milestone/review.md#상한) | 없음 | 리뷰 수정 | - | 기록 회차 수 | `plugin-retro-promote` (2026-11-19) |
| [블록 exit code 기록](agents/runner.md#하는-일) | 없음 | 4·6·7단계 실행 | - | 실행자 보고 파일 | `plugin-retro-promote` (2026-11-19) |
| 원장 일감 표 `상태` 9값 (`milestone/templates/milestone-ledger.md`) | 스크립트 (손으로) | 7단계 끝·Draft 해제 직전 마스터 (Draft 게이트 G14) | `[git] host`·`group`·`ledger_repo` | 게이트 exit 2 | `project-flow-m4` (2026-11-20) |
| 원장 일감 표 `MR` 칸 `!<n>` (`milestone/templates/milestone-ledger.md`) | 스크립트 (손으로) | 7단계 끝·Draft 해제 직전 마스터 (Draft 게이트 G15) | `[git] host`·`group`·`ledger_repo` | 게이트 exit 2 | `project-flow-m4` (2026-11-20) |
| [재QA는 그 기능의 전체 시나리오를 다시 돌린다](milestone/stages/6-7-verify.md#결함이-나왔을-때) | 없음 | 7단계 | - | 기록 7절 반려 표 | `project-flow-m1` (2026-11-15) |
| [증거는 원장 댓글로 올린 것을 링크한다](milestone/README.md#주체와-권한) | 없음 | 4~7단계 | - | 원장 댓글 수 | `project-flow-m1` (2026-11-15) |
| [측정값은 기록에 그때그때 적는다](milestone/README.md#기록) | 없음 | 단계 경계 | - | 기록 측정 칸 | `project-flow-m1` (2026-11-15) |
| [작업 기준과 MR 대상은 `default_branch`](rules/git-workflow.md#2-기준-branch) | 없음 | 0단계, MR | - | MR 대상 branch, issue 자동 종료 안 됨 | `plugin-diet` (2026-11-17) |
| [모든 blocker·major는 결정 표에 한 행씩](council/minutes.md#요약-회의록) | 없음 | 요약 회의록 커밋 | - | 9단계 원문 삭제 확인 표 | `plugin-diet` (2026-11-17) |
| [단계별로 정한 자료만 복사하고 규칙 사본을 센다](council/isolation.md#절차) (`harness/checks/bundle.py`) | 스크립트 (손으로) | 격리 호출, 묶음 만들 때 마스터 | - | 묶음 사본 목록 대조 | `plugin-diet` (2026-11-17), `plugin-gate-parallel` (2026-11-18), `project-flow-m4` (2026-11-20) |
| [재확인은 새 컨텍스트·지적만](milestone/review.md#재확인) | 없음 | 재확인 호출 | - | 재확인 자료 묶음·호출 대상 | `plugin-gate-parallel` (2026-11-18) |
