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
| 결과물 | 지적 표(L2) 또는 회의록·리포트(L3): 결론, 기각한 반론과 이유, 사람이 정할 질문 | 설계(AC 표·QA 시나리오), 기능 원장·저장소 issue, 코드, MR, QA 판정, 마일스톤 기록, 회고 |
| 코드 변경 | 없음 | 있음 |
| 에이전트 | `council-member`(역할별, 읽기 전용), 반론자는 `council-isolated`(격리 호출) | `council-member` + `council-isolated`(반론자·4단계 리뷰어·7단계 QA 판정, 격리 호출) + `implementer`(구현) + `runner`(실행·측정) |
| 사람 | 결론 중 최종 결정 | 착수안 컨펌, 원장 컨펌, merge, 회고 승격 |
| 원본 문서 | [council/README.md](council/README.md), [회의 절차](council/meeting.md) | [milestone/README.md](milestone/README.md) |

### council 흐름

```text
안건 → 단계 고르기 ─┬─ 답변 / L0 / L1 ──→ 회의 없이 진행 (L1은 역할 1~2명 검토)
                    ├─ 확인 먼저 ───────→ 물어볼 목록만 넘김 → 답이 오면 다시 단계 고르기
                    ├─ L2 검증 ─────────→ 반론자 + 관련 역할 1명이 가져온 안의 결함만 찾음 → 지적 표
                    └─ L3 회의 ─────────→ 필요한 역할 소집(반론자 포함) → 독립 의견 → 쟁점 추출 → 반박(최대 2라운드) → 회의록·리포트
                                           → 사람이 결정
```

역할은 기획·테크 리드·AI 모델러·BE·FE·인프라·QA·도메인 전문가·데이터 도메인·데이터 분석·반론자 중 안건에 필요한 만큼만 부른다. 반론자는 근거와 심각도(blocker/major/minor)로만 반론하고, 기각된 반론도 이유와 함께 남는다.

### milestone 흐름

```text
0 안건 검토 (council 단계 판단) → 착수안 ─────── ★ 컨펌
1 설계: 기능 명세, AC 표, QA 시나리오 (반론자·QA 리뷰)
2 원장 작성: GitLab 마일스톤·원장 issue·저장소 작업 지시서 ── ★ 컨펌
3 구현 (implementer, 로컬 커밋까지)
4 검수 (runner가 verify 재실행 + 다른 컨텍스트의 리뷰어)
5 Draft MR (push·MR은 마스터만)
6 구동·검증 (runner가 AC 측정)
7 merge 전 QA (runner 실행, QA 판정 → Draft 게이트)
8 merge ──────────────────────────────────── ★ 사람이
9 회고: 측정값으로 하네스·스킬·과제 문서 승격 ─ ★ 승인
```

### 언제 무엇을 쓰나

| 상황 | 쓰는 것 | 예 (일반) |
| --- | --- | --- |
| 바꾸는 것 없이 묻거나 설명을 원한다 | 둘 다 아님 (답변) | 사용법·차이 질문 |
| 판단이 필요 없는 수정 | 둘 다 아님 (L0, [Git 절차](rules/git-workflow.md)만) | 오타, 링크, 설정 한 줄, 기본 branch 변경 반영 |
| 판단의 핵심 사실이 아직 확인되지 않았다 | council → **확인 먼저** (회의 안 함) | 데이터를 받아 봐야 아는 것, 현장·외부 답변이 필요한 것 |
| "어떻게 할까"처럼 열려 있고 대안이 둘 이상 | **council L3 회의** | 기능을 어느 저장소에 둘지, 기술 스택, 저장소 경계 변경 |
| 새로 정할 것이 있는데 사람이 안을 만들어 왔다 | **council L2 검증** | 직접 쓴 설계·화면 정의·API 초안, 다른 곳에서 한 분석 |
| 계약 신설·의미 변경, 제약 문서·판정 기준 변경 | council L2 또는 L3 | 저장소 사이 입출력 형식 신설 |
| 결과가 merge돼야 한다 (기능·모델 구현) | **milestone** (0단계에서 council 자동 호출) | 서버 뼈대, 모델 구현, 화면 기능 |
| 승인된 설계·계약 **안에서** 구현만 한다 | milestone (0단계가 L1로 가볍게 지남) | council 결론을 그대로 구현 |

되돌리기 어렵거나 비용이 큰 일(데이터·파일 삭제, 인프라 변경, 고객에게 나가는 산출물)은 어느 단계든 **⚠ 사람 승인**을 한 번 받는다. 단계 기준의 원본은 [단계 고르기](council/README.md#단계-고르기)다.

**흔한 순서:** 방향이 열려 있으면 council(L3)로 먼저 정하고, 그 결론을 안건으로 milestone을 시작한다. 승인된 안이므로 0단계는 L1이다. 애매하면 `council`에 안건을 그냥 넘긴다. 스킬이 먼저 단계를 판단하고, L0이나 확인 먼저면 회의를 열지 않는다.

## 새 과제에 붙이기

1. `project/`를 workspace에 clone한다.
2. 문서 저장소에 [templates/project.toml](templates/project.toml)을 복사해 과제 값을 채운다. 작업자마다 개인 설정 `~/.config/project/user.toml`([견본](templates/user.toml): issue·MR 담당자)과 `~/.config/project/models.toml`([견본](templates/models.toml))을 둔다.
3. GitLab 그룹 라벨을 만든다: 유형 라벨 `feature`, `bugfix`, `hotfix`, `docs`, `chore` ([Git 절차](rules/git-workflow.md) 1절).
4. 하네스를 건다. 설정에 적힌 저장소마다 `core.hooksPath`와 `project.config`를 지정한다.

   ```bash
   python project/harness/install.py docs/project.toml
   ```

5. 툴을 연결한다.

| 툴 | 규칙 | 스킬·역할 | 격리 수단 | 지시 파일 이름 | 호출 기록 위치 | 출력 원문 위치 | 못 막음 | 격리 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Code | 저장소 `CLAUDE.md`에 `@../project/AGENTS.md` | plugin 설치: `/plugin marketplace add <workspace>/project` → `/plugin install project@project` | 자료 묶음 폴더 + `council-isolated` 에이전트(`omitClaudeMd: true`로 auto-memory를 끔, 읽기 전용 도구) | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/` (파일을 Read하면 그 폴더와 위쪽의 `CLAUDE.md`가 들어온다) | 하위 에이전트 대화 기록 `~/.claude/projects/<작업 폴더>/<세션>/subagents/agent-<id>.jsonl` (2.1.325에서 확인). 같은 tool_use가 기록에 두 줄씩 남음. 대조에서 빼는 도구 목록: `SubagentHandback`(결과 전달, 2.1.326에서 확인) | 같은 대화 기록의 마지막 응답 | 환경 정보(작업 폴더 경로 등), MCP 서버 지시문 | 확인함(2.1.326 (Claude Code), 툴 확인 시험) |
| Codex | 저장소 `AGENTS.md` 첫머리에 `../project/AGENTS.md`를 먼저 읽으라고 적음 | plugin 설치 (`.codex-plugin/plugin.json`) | 자료 묶음 폴더 (툴별 설정은 정하지 않음) | `AGENTS.md` | 정하지 않음 | 정하지 않음 | 환경 정보, MCP 지시문 (추정) | 미확인 |
| Antigravity | 저장소 `AGENTS.md`(위와 같음) | 저장소 `.agents/skills`를 `../project/skills`로 연결(junction) | 자료 묶음 폴더 (툴별 설정은 정하지 않음) | `AGENTS.md`, `GEMINI.md`, `.agents/` | 정하지 않음 | 정하지 않음 | 환경 정보, MCP 지시문 (추정) | 미확인 |

격리 칸 값과 시험 방법은 [격리 호출](council/README.md#격리-호출) "툴 확인 시험"을 따른다(통과면 `확인함(<버전>, 툴 확인 시험)`, 시험 안 함이면 `미확인`).

6. 구현 저장소의 `.gitlab-ci.yml`에 [ci/mr-body.yml](ci/mr-body.yml)을 불러 MR 본문의 "영역 산출물" 줄을 검사한다(준비는 파일 머리말).
7. 화면 시안 도구를 쓰려면 한 번 준비한다: `pip install playwright`, `cd project/tools/mockup && npm install` ([도구 설명](tools/mockup/README.md)).

| 스킬 | 언제 |
| --- | --- |
| `milestone` | 안건을 마일스톤으로 진행 (안건 검토 → 설계 → 원장 → 구현 → 검수 → MR → 구동·검증 → QA → merge·인수인계서 → 회고) |
| `council` | 검토 단계 판단과 L2 검증·L3 회의 |
| `ui-mockup` | 화면 시안 HTML → PNG → 검토용 PPT |
| `brief` | 대충 말한 요청을 현재 문서·코드에 근거한 설계 요청서로 바꿔 `[docs] briefs`에 저장. 마일스톤에는 사용자가 직접 넘긴다(`/project:milestone <요청서 경로>`) |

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
| [MR 설명의 영역 산출물 줄](milestone/README.md#5-mr) | `CI` | MR 파이프라인 (`ci/mr-body.yml`을 불러 쓴 구현 저장소) | - | MR 파이프라인 실패 | - |
| [재QA는 원장 전체 시나리오를 다시 돌린다](milestone/README.md#결함이-나왔을-때) | 없음 | 7단계 | - | 기록 7절 반려 표 | `project-flow-m1` (2026-11-15) |
| [증거는 원장 댓글로 올린 것을 링크한다](milestone/README.md#주체와-권한) | 없음 | 4~7단계 | - | 원장 댓글 수 | `project-flow-m1` (2026-11-15) |
| [측정값은 기록에 그때그때 적는다](skills/milestone/SKILL.md#공통) | 없음 | 단계 경계 | - | 기록 측정 칸 | `project-flow-m1` (2026-11-15) |
