# project Plugin 아키텍처 설계서

- 기준: 2026-11-21, project@a86f80a (!31, !32, !33, !34. 쌓인 MR의 판정 head), 2026-11-24, project@806f382 (!35), project@69e388a (!36), project@8c03bb7 (!37), 2026-11-29, project@029aa8a (!39, !41, !42, !43. 쌓인 맨 위 판정 head), project@39e1eb8 (!40), 2026-12-01, project@2dc8a3d (!45, !46, !47, !48. 쌓인 맨 위 판정 head 2dc8a3d8c33e8ce8142dd55c65c29313068198c4), 2026-12-02, project@29059d4 (!49, !50. 쌓인 맨 위 판정 head 29059d4f1bf02e2fc3ee41b9d0ee95edb06dc94a), 2026-12-07, project@301dde2 (!51. 판정 head 301dde28fcdfa9e7143c3cf5c7cb96ef8740323f), 2026-12-07, project@e410250 (!54. 판정 head e4102502f7687cf3679d1e68353705bd19fe95f5)

## 1. 이것은 무엇인가

`project` 저장소는 과제가 바뀌어도 그대로 쓰는 **작업 방식**이다. 규칙 문서, 회의체, 마일스톤 절차, 스킬, 에이전트 파일, git hook(하네스), CI 템플릿이 들어 있다. 이 PC 아무 곳(과제 workspace 밖이어도 됨)에 clone해 AI 툴에 연결한다. 과제 저장소는 Plugin 경로를 담지 않고, `/project:init`이 문서 저장소에 깐 작업 방식 사본(`work-method/`)을 불러온다. Claude Code와 Codex는 plugin으로 설치하고, Antigravity는 스킬 폴더를 연결한다([매뉴얼](manual.md) 2절). 과제마다 다른 값(무엇을 만드는가)은 문서 저장소의 `project.toml`과 그 파일이 가리키는 문서에 있고, 이 저장소에는 넣지 않는다.

이 저장소에는 서버나 화면 같은 실행 앱이 없다. 대부분은 사람과 AI가 읽고 따르는 문서다. 기계가 직접 막는 것은 하네스(git hook)와 CI(MR 본문 검사) 둘뿐이고, 서버가 하는 것은 봇 토큰으로 쓸 때 보호 branch(merge·push가 40 미만인 branch는 뺀다)의 merge·직접 push 거부와, 그 토큰으로 쓴 issue·댓글·MR·push의 GitLab 작성자가 봇으로 남는 것이다([Git 절차 6절](../../../../rules/git-workflow.md#6-누가-무엇을) 표 첫 행). 검사 스크립트 일곱(AC ID 검사, Draft 게이트, 격리 묶음 만들기, 추적표·단위 테스트 행 만들기, 읽는 양 검사, 판 고정 대조, QA 시나리오 대조 짝 검사)은 손으로 돌린다. 저장소의 뼈대(층, 불변 조건, 개념, 확장 지점)는 [STRUCTURE.md](../../../../STRUCTURE.md)에 있다.

0~9 밖에는 **계획 층**이 있다. 사용자가 부르는 계획 스킬(`plan`)이 마스터 플랜을 문서 저장소의 계획 파일 다음 판으로 옮기고, 마스터가 손으로 돌리는 두 도구가 그 판을 쓴다. 계획 도구(`tools/plan/plan.py`)는 계획 파일 검사·변경 목록, GitLab 그룹 마일스톤(= 워크 패키지) 반영, 로컬 project-management 사본 연결, 0단계 받아 쓰기 판정을 한다. WBS 엑셀 도구(`tools/wbs/wbs.py`)는 계획 파일과 과제의 WBS 틀·활동 행으로 엑셀 새 파일을 만든다. 두 도구에는 과제 값이 없고, 과제마다 다른 값은 과제 설정 `[plan]`과 문서 저장소 입력 파일에 있다. 실행 단위의 보이는 이름은 "워크 패키지"다(옛 이름 마일스톤. 폴더·스킬 이름 `milestone`, `slug`, GitLab 객체 이름 "그룹 마일스톤"은 그대로).

0~9 밖에는 **셋팅 스킬**(`init`, 사용자가 `/project:init`으로 부름)도 있다. 새 과제에 한 번 쓰고, 셋팅이 덜 된 과제를 채울 때도 쓴다. 스킬이 workspace·문서 저장소 폴더와(과제 설정이 없으면) 과제 설정 값을 묻고 답 파일에 담아, Plugin clone의 초기 셋팅 도구(`tools/init/init.py`와 모듈 다섯)를 `harness/py`로 부른다. 도구는 묻지 않고 답 파일과 인자만 읽는다. 호스트는 문서 저장소 `origin` URL로 자동 판정한다(`github.com`이면 GitHub·`gh`, 그 밖은 GitLab·`glab`). 1회차는 과제 설정 `project.toml`(없을 때)·개인 설정·문서 저장소 기본 문서(지시 파일 둘, git 값 문서, 작업 지도는 `[docs] sitemap`이 문서 저장소 안일 때만)·구현 저장소 지시 파일을 견본(`templates/`)으로 만들고(이슈·MR 양식은 깔지 않음, ADR-021), 문서 저장소 `work-method/`에 Plugin 헌법·Git 절차 사본(첫 줄에 원본 판, 내부 링크는 Plugin GitLab URL)을 깐다(있는 파일은 덮지 않음, 사본만 `--update-copy`로 덮음). 저장소 `CLAUDE.md`는 Plugin 경로가 아니라 이 사본을 불러온다 하네스 설치 스크립트를 부른 뒤, 원격을 읽어 쓰기 계획과 승인 값(계획 줄 SHA-256 앞 12자)을 낸다. 스킬이 계획을 사용자에게 그대로 보이고, 승인이면 `--approve <승인 값>`으로 2회차를 부른다. 도구는 계획을 다시 계산해 승인 값과 같을 때만 원격 쓰기(없는 유형 라벨, 첫 커밋, `dev`, 기본 branch를 `dev`로, 보호 branch, 셋팅 issue·branch·커밋·push·MR)를 정해진 순서로 하고, merge는 사람이 한다. `--check`는 읽기만 해 셋팅이 됐는지 줄로 알리고(exit 0 셋팅 됨 / 3 안 됨 / 2 시작 못 함), 워크 패키지 입구 스킬이 시작할 때 돌려 exit 0이 아니면 멈춘다. 헌법 시작 순서 1번에 이 스킬만은 과제 설정 없이 진행한다는 예외가 붙어 있다.

- 쓰는 사람: 과제를 진행하는 사용자와, 사용자가 연 AI 대화 세션(마스터).
- 범위 밖: 과제 내용(설계·계약·코드), 과제 고유 값(저장소 주소, 계정, 고객사 이름, 데이터 경로), GitLab 서버 권한 설정. "GitLab에는 마스터만 쓴다"는 서버가 막지 않는 지시문이다. 서버가 하는 범위는 같은 표 첫 행뿐이다.
- 용어:
  - **마스터**: 사용자와 직접 대화하는 AI 세션. GitLab 쓰기와 push를 혼자 하고, 하위 에이전트를 부른다
  - **워크 패키지**(옛 이름 마일스톤): 안건 하나를 0~9단계(0 안건 검토, 1 설계, 2 원장, 3 구현, 4 검수, 5 MR, 6 구동·검증, 7 QA, 8 merge, 9 회고)로 끝까지 가져가는 작업 단위. **원장**은 워크 패키지 하나에 하나 두는 문서 저장소 issue로, 계획·일감 표·AC 판정 표(정본)를 담는다(옛 판은 기능마다 원장인 형식 1). GitLab에서는 워크 패키지 하나가 그룹 마일스톤 하나다
  - **계획 층·계획 파일**: 0~9 밖에서 마스터 플랜 → 워크 패키지 분리 → 워크 패키지 당기기를 다루는 층. 계획 상태의 원본은 문서 저장소의 계획 파일(TOML, 경로는 과제 설정 `[plan] file`) 하나이고, 판마다 이력과 사용자 컨펌 문구를 담는다. 형식은 [계획 파일 계약](../../../contracts/plan.md)
  - **마스터 플랜**: 사용자가 주는 과제 전체 일정 원안(공식 일정, 외부 일정, 단계와 범위). 계획 스킬이 이것을 계획 파일 판으로 옮긴다
  - **당기기·당긴 워크 패키지**: 계획 파일의 워크 패키지 하나를 0단계에 넣어 0~9로 돌리기 시작하는 것. GitLab에서 그 그룹 마일스톤에 원장(라벨 `ledger` issue)이 생기면 "당긴" 것이고, 원장이 없으면 "당기지 않은" 것이다. 계획 도구는 당기지 않은 것만 GitLab 날짜를 바꾸거나 닫는다
  - **프로젝트 마일스톤**: 계획 파일의 공식 일정 행(착수·중간·납품 같은 날짜). GitLab의 그룹 마일스톤이 아니다. 워크 패키지는 프로젝트 마일스톤 하나에 납품으로 묶인다
  - **WBS**(작업 분해 구조): 단계·활동·기간·실적을 표로 둔 엑셀 일정표. WBS 엑셀 도구가 계획 파일로 새 파일을 만들고, 사람이 적은 실적·완료율·비고는 행 키로 옮겨 담는다
  - **PM**(project-management): 과제 일정·칸반 화면. 이 판은 로컬에 띄운 사본(fork)에만 연결한다. 연결 형식은 [PM 연결 계약](../../../contracts/pm-link.md)
  - **받아 쓰기**: 0단계에서 안건이 워크 패키지 slug일 때 계획 행과 분리 검토 기록을 그대로 착수안에 쓰는 것. 조건 6개를 `plan.py takeover`가 판정한다("같은 질문을 두 번 안 연다")
  - **회의체(council)**: 검토 단계(L0 실행, L1 검토, L2 검증, L3 회의)를 고르고 역할(반론자, QA, 테크 리드 등)을 불러 검토하는 절차
  - **판단 역할**: 반론자, 리뷰어, QA 판정처럼 결과를 판단하는 하위 에이전트. 구현자(implementer), 실행자(runner), 디자이너(designer)는 판단 역할이 아니다
  - **격리 호출**: 판단 역할을 작성자 쪽 맥락(과제 작업 규칙, 사용자 메모리) 없이 부르는 방식. 저장소와 workspace 밖의 **자료 묶음** 폴더에 필요한 자료만 복사해 넘긴다. 묶음은 `bundle.py`로 만든다
  - **하네스**: 구현 저장소에 거는 git hook과 검사 스크립트. 툴과 관계없이 커밋을 막는다
  - **강제 장치**: 규칙을 기계(하네스, CI, 서버, 툴 설정)가 막는지 표시하는 것. 표시가 없으면 지시문이다
  - **slug**: 워크 패키지 이름. 영어 소문자·숫자·하이픈 2~4단어. GitLab 마일스톤 제목과 실행 폴더 이름에 쓴다
  - **쌓인 branch·갈음**: 아래 issue의 head에서 위 issue branch를 시작한 것이 쌓인 branch다. 갈음은 쌓인 아래 MR을 위 MR head에서 판정했다고 원장 `### MR별 판정 head` 표에 적는 관계이고, 줄 형식의 원본은 [원장 템플릿](../../../../milestone/templates/milestone-ledger.md)이다
  - **판정 head·덮는 구현 MR**: 판정 head는 7단계 QA 판정을 받은 MR head(갈음이면 갈음 head)다. 덮는 구현 MR은 이 산출물이 설명하는 구현 MR이다. 마일스톤에서는 산출물을 판정 head로 쓰고 리뷰한 뒤 Draft를 푼다
  - **첫·두 번째·세 번째 문서 MR**: 마일스톤의 문서 MR 셋. 첫 번째는 설계·기록 0~2절(구현 MR보다 먼저 merge)과 바뀐 요구 쪽 문서, 두 번째는 4~7단계 요약·기록 3~7절·영역 산출물·인수인계서(구현 MR 뒤), 세 번째는 기록 8·9절·회고·요구사항 추적표(마지막, 마일스톤을 닫음)
  - **요구 쪽·구현 결과 쪽 산출물**: 요구 쪽은 과제 하나에 5종(업무 분석서, 요구사항 정의서, 기능 대비표, 개선 업무 설계서, 요구사항 추적표). 구현 결과 쪽은 영역 하나에 6종(이 폴더의 문서들)
  - **AC**(완료 조건): 기능 명세에 적는 측정 가능한 조건. ID는 `<기능 ID>-AC<n>`
  - **Draft 게이트**: 7단계 QA가 끝난 뒤 마스터가 MR의 Draft를 풀 수 있는 조건. 조건의 원본은 [milestone/draft-gate.md](../../../../milestone/draft-gate.md)이다
  - **단계 파일**: 마일스톤 규칙을 단계별로 나눈 파일(`milestone/stages/` 6개). 영역 산출물·Draft 게이트·병렬은 단계 파일이 `함께 읽음`으로 부르는 주제 파일(`milestone/deliverables.md` 등)이고, 7단계 판정 뒤 산출물 리뷰는 단계 표의 `7 산출물` 행(`파일` 칸이 `deliverables.md`)으로 따로 센다. 마스터는 공통 README, 지금 단계 파일, 그 머리 `함께 읽음:` 줄의 파일, 그 단계의 입구 스킬만 읽는다. 이 마스터 컨텍스트와 늘 읽힘(`AGENTS.md`와 모든 `SKILL.md`의 `description`처럼 어느 단계든 툴이 늘 싣는 글)은 각자 상한과 비교한다
  - **입구 스킬**: 마일스톤 단계 구간마다 하나인 스킬. `intake`(0), `design`(1), `run`(2~7), `close`(8·9). `milestone` 스킬은 멈춘 마일스톤을 복원해 입구로 넘기기만 한다
  - **불변 조건·개념**: `STRUCTURE.md`의 I1~I8(깨지면 안 되는 것)과 K1~K7(다루는 것). 규칙·검사·역할을 더할 때 붙는 ID를 적는다(헌법 원칙 6의 "늘리기 전 3문")
  - **화면 QA·짧은 경로**: 화면 QA는 6단계 구동에서 실행자가 head의 worktree에 앱을 띄우는 조건(화면 여부와 무관하게 적용)과, 화면이 있는 MR에서 브라우저로 조작해 재는 첫 화면·조합 관찰을 합쳐 부르는 말이다. 짧은 경로는 워크 패키지(0~9) 밖에서 마스터가 연 구현 저장소 MR이 merge 전에 거치는 QA·코드 리뷰 절차다
  - **화면 QA 낱말**: 오버레이는 화면 위에 덮여 보이는 오류 표시 요소(첫 화면 검사에서 CSS 선택자로 지정), 로컬 루프백은 내 컴퓨터 안에서만 닿는 주소(`localhost`·`127.0.0.1`·`::1`), 헤드리스·헤드풀은 창 없이·창을 띄워 브라우저를 도는 방식, 쌍 전부는 모든 축 값과 두 축의 값 짝을 한 번 이상 포함하게 고른 조합, LISTEN PID는 그 포트를 받고 있는 프로세스 번호, 같은 경로 성질의 worktree는 사용자와 같은 꼴(한글·공백 포함 등)의 경로에 만든 작업 복사본이다. WT-NFD는 macOS가 한글 경로를 바꿔 저장해 worktree가 안 지워지는 문제를 피하는 지우기 절차([Git 절차](../../../../rules/git-workflow.md#worktree-지우기-wt-nfd))다
  - **관찰 파일**: 어긴 지시문·한 번 실수를 한 행씩 남기는 과제 문서. 위치는 과제 설정 `[docs] observations`. 예전에 강제 장치 표에 쌓던 위반 기록이 여기로 옮겨 왔다
  - **판 고정**: 회고 승인 뒤 `project` 저장소 commit에 태그를 달고, 과제 설정 `[plugin] fixed_tag`로 그 판만 쓰게 하는 것. 0단계 첫머리에 `fixed_tag.sh`로 대조한다
  - **품질 축**: 기능 적합성·사용성·유지보수성·신뢰성·성능·보안. 축마다 잴 수단이 있고, 없으면 `미측정`이다. 원본은 `rules/quality-axes.md`
  - **장면 ID**: 시안의 장면 하나(PNG 하나)를 가리키는 `S-<세 자리>`. AC 기준 칸, QA 시나리오, 7단계 구동 화면 캡처가 같은 ID를 쓴다
  - **요약 회의록**: 판단 역할 원문을 마스터가 줄여 회의 폴더에 커밋한 것(원문은 `raw/`, 회고 승인 뒤 삭제)
  - **작은 변경**: 재리뷰를 줄이는 diff. 조건은 [review.md](../../../../milestone/review.md#작은-변경)
  - **verify**: 구현 저장소마다 테스트·lint를 한 번에 돌리는 명령. 과제 설정 `[verify]`에 적는다
  - **GitLab 주체**: 마스터가 GitLab에 쓸 때 쓰는 계정. 키체인에 봇 토큰 항목 이름이 설정돼 있고 0단계 확인을 통과하면 봇, 아니면 사람 계정이다
  - **관점**: 저장소 issue `## 실행`의 `관점:` 줄. 구현자가 구현 전에 점검할 역할(backend, frontend, infra, ai-modeler, data-analyst)이다
  - **답 파일·끝 보고·사람 몫**: 답 파일은 셋팅 스킬이 사용자 답을 담아 도구에 넘기는 저장소 밖 임시 TOML이다(커밋하지 않음). 끝 보고는 도구가 표준 출력과 `--report` 새 파일에 같은 글로 내는 줄 목록이다(`만듦`·`건너뜀`·`다름`·`연결`·`실패`·`사람 몫` 등). 사람 몫은 도구가 하지 않고 사람에게 남긴 일(만든 파일의 커밋·issue·branch, CI 연결, 툴 연결, 봇 토큰 등)이다
  - **승인 원문 세 줄**: 라벨을 쓰기 전 도구가 내는 `GitLab 쓰기 계정:`·`GitLab 쓰기 대상:`·`만들 라벨:` 줄. 사람 승인은 스킬이 받는다. 승인하면 스킬이 그 값 그대로 두 번째 호출 인자(`--approve-group`·`--approve-account`·`--approve-labels`)로 넘긴다. 도구는 첫 보고 상태를 보지 않고, 그 인자를 지금 다시 조회한 대상(호스트/그룹)·계정·없는 라벨과 비교해 하나라도 다르면 쓰지 않는다. 라벨은 쉼표로 나누고 앞뒤 공백을 뗀 집합으로 비교하므로 순서는 상관없다
  - **`<사람이 채움>` 절**: 견본에서 본문이 `<사람이 채움>`뿐인 절. 사람이 채운 뒤에도 견본과의 차이로 세지 않는다
  - **`doc!25`, `doc#21`, `project!22`**: GitLab 표기. 앞은 저장소 이름(`doc`는 문서 저장소, `project`는 이 저장소), `!n`은 MR, `#n`은 issue 번호

## 2. 구성도

```mermaid
flowchart LR
  U[사용자] --> T["AI 툴<br/>Claude Code, Codex, Antigravity"]
  T -->|"plugin 설치, 스킬 폴더 연결"| P["project 저장소<br/>규칙, 스킬, 에이전트"]
  T --> M[마스터 세션]
  U -.->|"직접 부름"| IT["스킬 integration-test<br/>통합 테스트"]
  IT -->|부름| A1
  IT -->|"결과 절 하나"| D
  M -->|읽음| D[("문서 저장소<br/>project.toml, 설계, 기록, deliverables")]
  M -->|"직접 읽기로 부름"| A0["회의 멤버 등<br/>직접 읽기 판단 역할"]
  M -->|부름| A1["구현자, 실행자<br/>구현자는 관점 체크리스트 점검"]
  M -->|"시안 일이 있을 때 부름"| DS["디자이너<br/>시안 버전 폴더만 씀"]
  DS -->|"shoot.py, build-deck.js"| MK["시안 도구<br/>색 보존 줄이기, PPT 크기 확인"]
  MK -.->|"[data] max_file_mb 읽음"| D
  A1 -->|"6·7단계 화면, 사용자 폴더 안 건드림"| SQ["tools/screen-qa<br/>screen_qa.py"]
  SQ -->|"Playwright로 열기, 로컬 루프백만"| CH[("설치된 Chrome<br/>임시 프로필")]
  SQ -->|"PNG, combos.txt, errors.raw.txt"| R
  M -->|"워크 패키지 밖 MR"| SP["짧은 경로<br/>milestone/short-path.md"]
  SP -->|"격리 호출: 코드 리뷰·QA 판정"| B
  SP -->|"--short-path"| DG
  M -->|"bundle.py로 만든 자료 묶음"| B[("자료 묶음 폴더<br/>workspace 밖")]
  B --> A2["판단 역할<br/>격리 호출"]
  B --> WT["과업 워크스루 역할<br/>작성 역할, 판단하지 않음<br/>출력은 evidence.md 표 밖"]
  WT -->|"과업별 표"| M
  A1 -->|보고 원문| R[("실행 폴더<br/>.runs/slug")]
  A0 -->|판단 원문| M
  A2 -->|판단 원문| M
  M -->|"요약 회의록을 회의 폴더에 커밋"| D
  M -->|"판단 원문 raw"| R
  M -->|"issue, 댓글, MR, push"| G[(GitLab)]
  KC[("macOS 키체인<br/>봇 토큰 항목")] -.->|"쓰기 명령마다 꺼냄, 마스터만"| M
  H["하네스<br/>git hook"] -->|"커밋 검사, branch 이름 포함"| I[구현 저장소들]
  C["CI 템플릿<br/>ci/mr-body.yml"] -->|MR 본문 검사| G
  D -.->|project.toml| H
  A1 -->|"4단계, merge 뒤"| AC["ac_ids.py<br/>손으로"]
  M -->|"저장소 issue 올리기 전 --issue-only"| AC
  M -->|"7단계 끝, 원장 쓰기 전 --ledger-file"| DG["draft_gate.py<br/>손으로"]
  DG -->|"glab api GET: MR, issue, 원장, 문서 MR 목록, 짧은 경로의 댓글·MR 커밋·push 이벤트·원장 목록"| G
  DG -->|스냅숏 JSON| R
  DG -->|"표 읽기, 판정 읽기"| AC
  M -->|"묶음 만들 때"| BU["bundle.py<br/>손으로"]
  BU --> B
  BU -.->|"--asset 보호 데이터 규칙 읽음"| H
  M -->|"1단계 QA 시나리오 작성 뒤"| SC["scenario_ctrl.py<br/>손으로"]
  SC -->|"표 읽기"| AC
  M -->|"두 번째, 세 번째 문서 MR"| TR["trace.py<br/>손으로"]
  A1 -->|"단위 테스트 원출력"| TR
  TR -->|"AC 셈, 판정 읽기"| AC
  TR -->|"원장 판정 읽기"| DG
  TR -->|"추적표, 단위 테스트 행"| D
  DG -->|"원장 스키마 블록 읽기"| LT[("원장 템플릿<br/>milestone-ledger.md")]
  M -->|"Plugin 규칙 파일을 바꿀 때"| SR["stage_read.py<br/>손으로"]
  SR -->|"목록·개념 대조"| ST[("STRUCTURE.md,<br/>stage_read.toml")]
  M -->|"0단계 첫머리"| FT["fixed_tag.sh<br/>손으로"]
  U -.->|"직접 부름"| PS["스킬 plan<br/>계획 만들기·갱신·분리"]
  PS --> PT["plan.py<br/>check, diff, gitlab, pm-link, takeover"]
  M -->|"0단계 받아 쓰기"| PT
  PT -->|"계획 파일 읽기, 기본 branch 판"| D
  PT -->|"glab api: 그룹 마일스톤 만들기·날짜·닫기 ⚠, 원장 계획 변경 행"| G
  PT -->|"HTTP 로그인·연결, 로컬 호스트만"| PM[("로컬 project-management 사본")]
  KC -.->|"PM 로그인 비밀번호"| PT
  M -->|"계획 판 merge 뒤"| WB["wbs.py build<br/>손으로"]
  WB -->|"계획 파일, WBS 틀, 활동 행, 이전 WBS 읽기"| D
  WB -->|"새 xlsx"| XO[("출력 폴더<br/>저장소 밖")]
  FT -->|"태그·설치판 대조"| P
  U -.->|"직접 부름"| IS["스킬 init<br/>새 과제 초기 셋팅, 0~9 밖"]
  IS -->|"답 파일, 1회차·승인 값으로 2회차"| IN["tools/init<br/>init.py 외 모듈 다섯: 호스트 판정, 견본, 쓰기 계획·승인, --check"]
  M -->|"워크 패키지 시작 때 --check"| IN
  IN -.->|"견본 읽기"| P
  IN -->|"project.toml(없을 때), 기본 문서 셋, 작업 지도는 문서 저장소 안일 때만"| D
  IN -->|"CLAUDE.md, AGENTS.md(없을 때)"| I
  IN -->|"승인 값이 같을 때만 첫 커밋, 셋팅 branch 커밋·push, merge 안 함"| I
  IN -->|"같은 쓰기"| D
  IN -->|"user.toml, models.toml(없을 때)"| PC[("개인 설정<br/>~/.config/project")]
  IN -->|"설치 스크립트 한 번, git 설정 다시 읽기"| H
  IN -->|"glab 로그인으로 GET, 승인 값이 같을 때만 라벨·dev·기본 branch·보호·issue·MR 쓰기"| G
  IN -->|"gh 로그인으로 같은 일, github.com 과제"| GH[(GitHub)]
```

| 구성 요소 | 하는 일 | 기술 | 위치 (project 저장소 경로) |
| --- | --- | --- | --- |
| 작업 헌법 | 시작 순서(1번 끝에 셋팅 스킬 예외: `/project:init`의 셋팅 단계는 과제 설정·`[docs]` 문서 없이 진행), 우선순위, 원칙 7개(6번은 늘리기 전 3문), 표시 규약, 폴더 안내. 모든 툴이 먼저 읽는다 | Markdown | `AGENTS.md` |
| 구조 문서 | 층(L0 헌법 ~ L3 수단, L2에 계획 스킬·셋팅 스킬), 불변 조건 I1~I8(I7: 상태는 층마다 한 곳, 계획 층은 계획 파일), 개념 K1~K7과 원본 파일, 확장 지점(`템플릿` 행은 과제 문서 견본 `templates/docs`·`repo`도 덮음) | Markdown | `STRUCTURE.md` |
| 작업 규칙 | Git 절차(GitLab·GitHub 공통, 호스트 명령 표와 GitHub에서 지원하지 않는 것)·신원, 마스터의 GitLab 쓰기 자격 증명과 0단계 GitLab 주체 확인 절차(`git-workflow.md` 6절, 키체인 토큰 꺼내기·push), 엔지니어링 원칙(구조 기준, 구조 자동 검사 자리, 변경 예상 지점, ADR), 데이터·AI 원칙, 품질 축 표, UX 기준서(`UX-1`~`UX-7`) | Markdown | `rules/` |
| 회의체 | 검토 단계 고르기, 역할 13개(디자이너는 회의 멤버가 아니고 시안을 만들거나 고칠 때 부름, 공통 규칙은 `roles/common.md`)와 과업 워크스루 역할 `walkthrough`(회의 멤버도 판단 역할도 아닌 작성 역할로 막힌 곳을 낼 뿐 판정하지 않고, 시안을 고친 뒤 격리 호출로만 부름), 지적의 근거, 격리 호출, 툴 확인 시험, 요약 회의록과 원문, 회의 절차, 모델 등급, 회의·요약 템플릿 | Markdown | `council/` |
| 마일스톤 | 공통 README(주체·권한은 한 줄 연결만이고 GitLab 주체 확인 절차는 `rules/git-workflow.md` 6절, 입구 스킬의 셋팅 검사 문장(`--check`), 단계 한눈에와 2~7단계 멈춤 목록, 단계 파일 표와 입구 스킬, 분량 예산, ID, 회차·이어받기), 단계 파일 6개, 주제 파일(영역 산출물, Draft 게이트, 병렬, 리뷰 지적 처리·작은 변경, 승격 대기), 기록·마일스톤 원장(스키마 블록)·설계·인수인계서·관찰 템플릿 | Markdown | `milestone/` |
| 계획 규칙 | 계획 만들기·갱신 순서(초안 → 검사 → 변경 목록 → 컨펌 → 문서 MR), 워크 패키지 분리 검토 단계 기준(CP-23)과 검토 기록, 0단계 받아 쓰기 절차. 계획 파일 견본 | Markdown, TOML | `milestone/plan.md`, `milestone/templates/plan.toml`, `skills/plan/SKILL.md` |
| 산출물 템플릿 | 요구 쪽 5종 뼈대(`deliverables-requirements.md`)와 구현 결과 쪽 6종 뼈대(`deliverables-area.md`). 영역 산출물 규칙의 원본은 `milestone/deliverables.md` | Markdown | `milestone/templates/` |
| 스킬 | 입구 넷 `intake`(0단계, 요청서가 아니면 `brief` 먼저. 안건이 워크 패키지 slug면 받아 쓰기 판정 먼저)·`design`(1단계)·`run`(2~7단계)·`close`(8·9단계, 결과 데모), `milestone`(멈춘 마일스톤 복원과 입구 안내만), `council`, `brief`(설계 요청서), `ui-mockup`(화면 시안, 사용자·과업 → 흐름 → 화면 정의 → 시안 → 과업 워크스루 → 사람 확인), `integration-test`(사용자가 직접 불러 여러 영역을 함께 시험, 워크 패키지는 부르지 않음), `plan`(사용자가 직접 부르는 계획 만들기·갱신·워크 패키지 분리, 0~9 밖), `init`(사용자가 직접 부르는 새 과제 초기 셋팅, 0~9 밖: 질문 → 답 파일 → 도구 1회차 → 쓰기 계획·승인 값 승인 → `--approve`로 2회차). 절차 원본을 가리키는 진입점 | `SKILL.md` 표준 | `skills/` |
| 에이전트 파일 | Claude Code용 얇은 에이전트 5개: `council-member`, `council-isolated`, `implementer`, `runner`, `designer`(시안 버전 폴더 안에서만 쓰고 시안 도구를 돌림, 이 범위는 지시문). 모델은 적지 않는다. 구현자·실행자·디자이너는 자기가 띄운 프로세스만 내린다 | Markdown 머리말 | `agents/` |
| 하네스 | pre-commit(보호 branch, 커밋 신원, 보호 데이터 파일, 큰 파일, 그 뒤 branch 이름 형식 `<유형>/<issue 번호>-<계정>`(계정 칸은 안 봄, 유형 목록은 init 라벨과 같은 `tools/init/work_types.py`, 첫 커밋·detached HEAD·merge 등 진행 중은 안 봄). 보호 데이터 규칙 읽기·경로 맞추기는 `pre_commit.py` 한 곳이고 `bundle.py --asset`도 쓴다), commit-msg(커밋 메시지 형식). hook 둘과 `fixed_tag.sh`는 Python 3.11 이상 실행기 `harness/py`(`python3`, `python`, `py -3` 순으로 `tomllib`를 불러 보고 되는 첫 것, 없으면 exit 127)로 Python을 부른다. 저장소마다 거는 설치 스크립트(`--help`로 사용법. 걸 때 저장소 로컬 `core.hooksPath`의 이전 값을 `project.previousHooksPath`에 한 번만 남기고 `--remove` 때 그 값으로 되돌림. git 설정 명령이 실패한 저장소는 `실패:` 줄을 내고 나머지는 계속, 끝에 exit 1) | Python 표준 라이브러리, sh | `harness/` |
| MR 본문 검사 | 구현 저장소 MR 설명의 "영역 산출물" 줄 검사. CI와 손으로 돌린다 | Python 표준 라이브러리, GitLab CI | `harness/checks/mr_body.py`, `ci/mr-body.yml` |
| 검사 스크립트 (손으로) | AC ID 검사(실행자. `--issue-only`면 issue 형식만 보고 마스터가 issue 올리기 전에도 돌림), Draft 게이트(마스터. 원장 본문을 원장 템플릿의 스키마 블록으로 검사, `통과` 행 증거 칸 G7, 문서 MR 순서 G14·G15, 쌓인 MR의 조상은 `depends_on` 사슬을 따라 찾음. `--ledger-file`은 원장을 쓰기 전 오프라인 검사, `--short-path`는 워크 패키지 밖 MR의 짧은 경로 판정), 격리 자료 묶음 만들기(마스터. 이미지 자산 `--asset`), QA 시나리오 대조 짝 검사(마스터, 1단계 QA 시나리오 작성 뒤), 추적표·단위 테스트 행 만들기(마스터·실행자), 읽는 양 검사(마스터, 컨텍스트마다 빠진 것·안 쓰는 것·중복·분량), 판 고정 대조(마스터, 0단계 첫머리). hook·CI 아님. lint는 C901 하나 | Python 표준 라이브러리, bash, glab, git, ruff | `harness/checks/ac_ids.py`·`draft_gate.py`·`bundle.py`·`trace.py`·`stage_read.py`·`fixed_tag.sh`·`scenario_ctrl.py`, `harness/stage_read.toml`, `ruff.toml` |
| 계획 도구 (손으로) | `plan.py` 하위 명령 다섯: `check`(계획 파일 검사, `--draft`·`--base`), `diff`(두 판의 변경 목록), `gitlab plan`·`gitlab apply`(merge된 계획 판으로 그룹 마일스톤 만들기, 당기지 않은 것만 날짜·닫기는 `--approved` 승인 문구가 있을 때, 당긴 것은 원장 계획 변경 행), `pm-link`(로컬 PM 사본의 워크 패키지 연결이 없을 때만 만듦), `takeover <slug>`(0단계 받아 쓰기 조건 6개 판정). 과제 값은 과제 설정에서만 읽는다 | Python 표준 라이브러리, glab, git, macOS `security` | `tools/plan/` (`plan.py`, `config.py`, `planfile.py`, `gitlab_cmd.py`, `pmlink.py`, `takeover.py`) |
| WBS 엑셀 도구 (손으로) | `wbs.py build`: 계획 파일 + WBS 틀(시트 이름·자리) + 활동 행 → 네 역할 시트 xlsx 새 파일(`wbs-v<판>-r<회차>.xlsx`, 덮지 않음). `--previous`면 이전 WBS에서 사람이 적은 실적·완료율·비고를 행 키로 옮긴다. 수식 값 계산은 엑셀이나 LibreOffice가 연다 | Python, openpyxl 3.1.5 | `tools/wbs/` (`wbs.py`, `inputs.py`, `workbook.py`) |
| 초기 셋팅 도구 (셋팅 스킬이 부름) | `init.py`(흐름), `hosts.py`(호스트 판정·어댑터 `GitLab`·`GitHub`), `remote.py`(쓰기 계획·승인 값·쓰기 순서), `check.py`(`--check`), `work_types.py`(유형 목록, branch 이름 검사), `common.py`(git·호스트 CLI 호출). 답 파일·`--plugin`·`--report`(부를 때마다 새 경로)를 받아 시작 조건(필수 키·견본 값, 문서 저장소에 구현 파일, 설정 호스트와 `origin` 호스트 다름, `protected_branches`에 `dev` 없음 등)을 검사(어긋나면 exit 2, 만듦 0) → `project.toml`(없을 때) → 저장소마다 견본 문서(작업 지도는 `[docs] sitemap`이 문서 저장소 안일 때만)(있으면 `건너뜀`, 다르면 `다름`과 견본 절 이름만) → 개인 설정 → 하네스 설치 스크립트 한 번과 저장소마다 git 설정 다시 읽기 → 호스트 인증·계정·라벨·저장소 상태 GET → 쓰기 계획 줄과 `승인 값:` 줄. `--approve`가 다시 계산한 값과 같을 때만 라벨 → 저장소마다 첫 커밋(로컬 커밋이 없을 때, 이 저장소는 셋팅 MR 없음) → `dev` → 기본 branch → 보호 → 셋팅 MR(계획 때 커밋이 있던 저장소만, issue → branch·커밋·push → MR) 순서로 쓰고, 한 저장소의 단계가 실패하면 그 저장소의 나머지는 `사람 몫`으로 남긴다. 이미 된 것은 계획 줄이 없다. exit 0 / 1(`실패`·`승인과 다름` 줄이 있음) / 2(시작 못 함). `--check`는 쓰기 인자 없이 로컬 git 읽기·`git ls-remote`·호스트 GET만 한다. 묻지 않고 merge 호출·응답 본문·토큰 출력이 없다. 도구 자기 트리와 고른 Plugin 폴더가 다르면 멈춘다. 알고 두는 한계: GitLab 라벨은 이름마다 `labels?search=<이름>` 첫 응답(한 페이지)에서만 이름이 똑같은 것을 찾는다(GitHub은 쪽 넘김 전부 읽음). 이름이 똑같은 라벨이 다음 페이지에 있으면 있는 라벨을 만들 라벨에 올리고 그 POST가 `실패 라벨 <그룹>` 줄로 끝나며(저장소 단계는 계속), 승인 호출의 다시 조회가 달라지면 `승인과 다름`이다(쓰기 0) | Python 표준 라이브러리, git, glab, gh | `tools/init/` (`init.py`, `hosts.py`, `remote.py`, `check.py`, `work_types.py`, `common.py`), `skills/init/SKILL.md` |
| 화면 QA 도구 (손으로, 실행자) | `screen_qa.py` 하위 명령 셋: `first-screen`(첫 화면 오버레이·콘솔·예외·HTTP 오류), `combos`(시나리오 화면 조합 표에서 전수 또는 쌍 전부로 조합 고르기, 상한 64), `observe`(조합마다 새 페이지로 조작·관찰). `scenario.py`가 시나리오의 조합 표·로그인 표를 읽고 `combinations.py`가 조합을 고른다. 실행마다 임시 프로필, 기본은 헤드리스, 사용자 Chrome에는 붙지 않는다. 열 주소는 로컬 루프백뿐이고 사용자 폴더·서버는 건드리지 않는다. 띄우기·덮어쓰기 허용 목록·종료 절차는 `milestone/screen-qa.md` | Python Playwright(설치된 Chrome) | `tools/screen-qa/` (`screen_qa.py`, `scenario.py`, `combinations.py`), `milestone/screen-qa.md` |
| 짧은 경로 | 워크 패키지 밖에서 마스터가 연 구현 저장소 MR의 merge 전 QA 절차. 시나리오 먼저 → 실행 → 코드 리뷰·QA 판정(격리 호출) → MR 본문 블록 → `draft_gate.py --short-path`. hotfix는 merge 뒤 사후 QA | Markdown | `milestone/short-path.md`, `council/isolation.md` |
| 화면 시안 도구 | 시안 HTML → PNG(256색으로 줄이되 시안 CSS의 토큰 색은 그대로 둠) → 검토용 PPT. PPT를 쓴 직후 과제 설정의 파일 크기 상한과 견줌 | Playwright(Python), Pillow, Node.js | `tools/mockup/` (`shoot.py`, `shrink.py`, `build-deck.js`, `size_check.py`) |
| 견본 | `project.toml`(`[plugin] fixed_tag`, `[docs] observations`, `[plan]` 자리 포함, `[git] protected_branches` 기본 `main`·`dev`), 개인 설정 `user.toml`(담당자, 봇 토큰 키체인 항목 이름, PM 로그인 키체인 항목 이름·사용자 이름)·`models.toml`, 톤앤매너, 시안 틀(사용자·과업, 흐름, 장면 표, 과업 워크스루 절), ModuOps 디자인 시스템, 과제 문서 견본 `templates/docs/`(지시 파일 `CLAUDE.md`·`AGENTS.md`, 작업 지도 `SITEMAP.md`, git 값 문서 `operations/git-workflow.md`)·`templates/repo/`(구현 저장소 `CLAUDE.md`·`AGENTS.md`, `forms/`의 이슈 양식 셋·MR 양식은 마스터가 issue·MR 본문과 셋팅 MR 본문의 원본으로 씀, 저장소에는 복사하지 않음(ADR-021)). 과제 문서 견본에는 값 없이 키 이름·Plugin 규칙 절 링크·`<사람이 채움>` 절만 있다 | TOML, Markdown, HTML·CSS | `templates/` |
| plugin 매니페스트 | 툴이 plugin으로 읽는 이름·버전(0.12.0). Codex 매니페스트는 `skills/`만 가리킨다 | JSON | `.claude-plugin/`, `.codex-plugin/` |

## 3. 외부와 주고받는 것

읽는 곳·쓰는 곳과 설정 이름만 둔다. 비밀값·접속 정보는 쓰지 않는다.

| 상대 | 주고받는 것 | 설정 이름 | 계약 |
| --- | --- | --- | --- |
| 과제 설정 | 읽음. 저장소의 `git config project.config`, 없으면 `../docs/project.toml`. 셋팅 도구는 `<workspace>/<문서 폴더>/project.toml` 한 경로만 보고, 없으면 답 파일과 견본으로 새로 만든다(있으면 덮지 않음). `--check`는 workspace 자식 중 `[workspace] repos`에 자기 폴더가 든 `project.toml` 하나를 찾는다 | `project.config`, `[git]`, `[workspace]`, `[docs]`(`observations` 포함), `[verify]`, `[data]`(`protected_globs`, `allow_globs`, `max_file_mb`), `[plugin] fixed_tag`, `[plan]`(`file`, `pm_url`, `pm_project_id`. `test_group`은 도구가 읽지 않음) | 없음 |
| 계획 파일 | `plan.py check`·`diff`·`wbs.py`는 넘겨받은 파일을 읽는다. `gitlab`·`pm-link`·`takeover`는 문서 저장소 로컬 clone의 `origin/<기본 branch>` 판을 git으로 읽는다(merge된 판만, 64KiB 이하) | `[plan] file` | [계획 파일 계약](../../../contracts/plan.md) |
| WBS 입력·출력 | 읽음: WBS 틀(시트 이름·자리), 활동 행 목록(커밋하지 않는 과제 입력), 이전 WBS. 씀: `--out` 폴더에 새 xlsx 하나(이전 파일은 덮지 않음) | `wbs.py build --plan --layout --rows --out [--previous]` | [F-PL-15](../F-PL-15.md) |
| project-management (로컬 사본) | `pm-link`가 로그인 → 과제 상태 읽기 → 워크 패키지 연결이 없을 때만 연결 PATCH. 로컬 호스트(루프백 주소)가 아니면 요청 전에 멈추고, 리다이렉트는 따라가지 않는다 | `[plan] pm_url`·`pm_project_id`, `user.toml`의 `pm_login_user`·`pm_login_item`(키체인 항목 이름만) | [PM 연결 계약](../../../contracts/pm-link.md) |
| Claude Code 설치 기록 | `fixed_tag.sh`가 읽기만 함. `project@project` user 항목의 설치 폴더를 태그 판의 `skills`·`agents`와 비교 | `~/.claude/plugins/installed_plugins.json` | 없음 |
| 개인 설정 | 읽음. 담당자와 등급별 모델. 셋팅 도구는 두 파일이 없을 때만 견본으로 만든다(`assignee` 답이 있으면 그 줄만 채움) | `~/.config/project/user.toml`의 `assignee`·`agent_token_item`, `models.toml` | 없음 |
| macOS 키체인 | 마스터가 GitLab 쓰기·push 명령마다 봇 토큰 한 번 꺼냄. 비어 있거나 못 꺼내면 멈춤(사람 계정으로 대신하지 않음). `plan.py gitlab apply`는 같은 항목(또는 `--token-item`)을 그 쓰기 호출 환경에만 주고, 항목 설정이 없으면 glab 로그인으로 쓴다. `pm-link`는 PM 로그인 비밀번호를 한 번 꺼낸다 | `agent_token_item`, `pm_login_item`(항목 이름만) | 없음 |
| GitLab | 읽기는 `glab api` GET(Draft 게이트의 MR·issue·원장·문서 MR 목록, 짧은 경로의 issue·MR 댓글·MR 커밋·push 이벤트·원장 목록, 0단계 주체 확인, 계획 도구의 그룹 마일스톤·원장 읽기). 쓰기는 마스터만(계획 도구 `gitlab apply`: 그룹 마일스톤 POST·PUT, 원장 설명 PUT). 셋팅 도구는 `glab auth status`와 GET `user`·`groups/<그룹>`·`groups/<그룹>/labels?search=<이름>`·`projects/<경로>`(기본 branch, `dev`, 보호, 트리, 셋팅 issue·MR)를 읽고, 쓰기는 승인 값이 같을 때만 라벨 POST, `dev` branch 만들기, 기본 branch 바꾸기, 보호, 셋팅 issue·MR POST다(merge 호출 없음). 그 PC의 glab 로그인으로 하고 하위 명령 환경에서 `GITLAB_TOKEN`·`GITLAB_ACCESS_TOKEN`·`OAUTH_TOKEN`을 뺀다(봇 토큰 안 씀). 라벨 검색은 첫 페이지만 본다(2절 초기 셋팅 도구 행의 알고 두는 한계) | `[git] host`·`group`·`ledger_repo`, 환경 변수 `GITLAB_TOKEN`(쓰기 명령 하나에만) | 없음 |
| GitHub | 문서 저장소 `origin`이 `github.com`일 때만(GitHub Enterprise는 지원 안 함, GitLab으로 시도함). 셋팅 도구가 `gh auth status --hostname github.com`과 GET `user`·`repos/<o>/<r>`·`repos/<o>/<r>/labels`(저장소마다, 쪽 넘김 전부)·`git/trees`·`branches/<b>/protection`·`issues`·`pulls`를 읽고, 쓰기는 GitLab과 같은 종류를 승인 값이 같을 때만 한다(라벨·`git/refs`로 `dev`·`PATCH` 기본 branch·`PUT` 보호·issue·PR POST). 그 PC의 gh 로그인으로 하고 하위 명령 환경에서 `GH_TOKEN`·`GITHUB_TOKEN`을 뺀다. 이 판은 GitHub 과제의 MR 본문 CI 검사, 봇 토큰 서버 강제, 그룹 마일스톤, Draft 게이트 원장 조회를 지원하지 않는다 | `[git] host`(`github.com`)·`group`(소유자) | 없음 |
| 로컬 git | 하네스 설치는 저장소 로컬 git 설정(`core.hooksPath`, `project.config`, 이전 hook 경로를 남기는 `project.previousHooksPath`)만 바꾼다. 셋팅 도구는 `git rev-parse`·`git config --get`·`git remote get-url origin`·`git ls-remote`로 읽고 저장소 작업 트리에 새 파일을 만든다. 승인 값이 같을 때만 첫 커밋·셋팅 branch 커밋·push(`git add`·`commit`·`switch`·`fetch`·`push`, 셋팅 대상 파일만)를 하고 merge는 하지 않는다. `trace.py`는 merge commit을 `git`으로 읽는다. `fixed_tag.sh`는 자기 위치의 Plugin clone에서 태그·HEAD를 읽고 `git archive`로 태그 판을 임시 폴더에 푼다 | `--clone <저장소>=<로컬 clone>`, `project.previousHooksPath` | 없음 |
| 실행 폴더 | Draft 게이트가 `--out` 폴더에 스냅숏 JSON을 새로 만든다. 화면 QA 도구의 관찰 줄은 표준 출력으로 나오고 실행자가 받아 실행 폴더에 남긴다. 도구가 `--out` 폴더에 만드는 파일은 PNG·`combos.txt`·`errors.raw.txt`(오류 메시지 원문, 판정 묶음에 넣지 않음)다(시험 관리자 이름·비밀번호는 환경 변수 `SCREEN_QA_USER`·`SCREEN_QA_PASSWORD`로만 받고 파일에 남기지 않음). 격리 묶음은 저장소·workspace 밖 새 폴더에 `bundle.py --out`으로 만든다. 시안 도구는 넘겨받은 시안 폴더에 PNG·PPT를 만들고(`--raw`면 줄이기 전 PNG도 `png-raw/`에), 크기 상한은 과제 설정에서 읽기만 한다 | `.runs/<slug>/`, `--out`, `[data] max_file_mb` | 없음 |
| 셋팅 답·보고 | 읽음: 답 파일(`--answers`, 저장소 밖 TOML). 씀: `--report` 새 파일 하나(workspace·`~/.config/project`·Plugin 밖, 이미 있으면 exit 2) | `init.py --workspace --answers --report [--plugin] [--approve <승인 값>]`, `init.py --workspace --check`(파일을 쓰지 않음) | [F-PL-24](../F-PL-24.md), [F-PL-26](../F-PL-26.md) |
| CI | MR 본문 검사는 GitLab이 주는 `CI_JOB_TOKEN`으로 이 저장소를 clone한다. 그 밖의 CI 변수는 이름만 [ci/mr-body.yml](../../../../ci/mr-body.yml) 머리말에 있다 | `PROJECT_PLUGIN_PATH`, `PROJECT_PLUGIN_REF`, `PROJECT_CI_RUNNER_TAG` | 없음 |

## 변경 이력

| 날짜 | 변경 | 고친 절 | MR |
| --- | --- | --- | --- |
| 2026-12-09 | 매니페스트 0.12.0 | 2 | project#72 |
| 2026-12-07 | 셋팅 도구 문서 저장소 판정이 `[docs]` 밖 설정 경로(`[plan] file` 등)도 허용, 매니페스트 0.11.0 | 2 | project!54 (판정 head e410250) |
| 2026-12-07 | 셋팅 도구가 호스트(GitHub·GitLab)를 `origin`으로 자동 판정하고 승인 값 하나로 원격 쓰기(라벨·첫 커밋·`dev`·기본 branch·보호·셋팅 MR)를 하며 `--check`를 더함(`tools/init`이 한 파일에서 모듈 여섯으로), 이슈·MR 양식 견본, pre-commit branch 이름 검사, Python 실행기 `harness/py`, Git 절차 호스트 공통, 입구 스킬의 셋팅 검사 문장, 견본 `protected_branches`에 `dev`, 구성도·외부 상대(GitHub 추가) | 기준, 1, 2, 3 | project!51 (판정 head 301dde2) |
| 2026-12-02 | 셋팅 스킬 `init`과 초기 셋팅 도구 `tools/init/init.py`, 과제 문서 견본 `templates/docs`·`repo`, 헌법 시작 순서 예외, 구조 문서 L2·`템플릿` 행, 하네스 설치의 이전 hook 경로 보존·복원과 실패 exit, 외부 상대(셋팅 답·보고, GitLab 라벨 쓰기, 과제 설정·개인 설정 만들기), 용어, 매니페스트 0.10.0. 산출물 리뷰 r1 반영(승인은 스킬 절차·도구는 인자 비교만, 라벨 검색 첫 페이지 한계, 작업 지도 조건) | 기준, 1, 2, 3 | project!49, !50 (판정 head 29059d4, !49는 갈음) |
| 2026-12-01 | 화면 QA 도구 `tools/screen-qa/`와 규칙 `milestone/screen-qa.md`(Playwright, 설치된 Chrome), 흐름 밖 짧은 경로 `milestone/short-path.md`와 격리 호출 묶음 두 행, Draft 게이트의 `--short-path`·`--ledger-file`·문서 MR 확인, 용어(화면 QA·짧은 경로·낱말 풀이), 외부 상대, 매니페스트 버전 0.8.0, 화면 QA 도구 출력 파일 | 기준, 1, 2, 3 | project!45, !46, !47, !48 (판정 head 2dc8a3d) |
| 2026-11-29 | 계획 층: 계획 규칙·스킬 `plan`, 계획 도구 `tools/plan`(검사·변경 목록·GitLab 반영·PM 연결·받아 쓰기 판정), WBS 엑셀 도구 `tools/wbs`, 0단계 받아 쓰기, 견본 `[plan]`·PM 로그인 항목, 보이는 낱말 "워크 패키지", 용어 | 기준, 1, 2, 3 | project!39~!43 (판정 head 029aa8a, !40은 39e1eb8) |
| 2026-11-24 | 디자이너 에이전트 `designer`와 과업 워크스루 역할, QA 시나리오 대조 짝 검사 `scenario_ctrl.py`(검사 스크립트 일곱), `ac_ids.py --issue-only`, `bundle.py --asset`과 보호 데이터 규칙 공용화, Draft 게이트 A5 사슬, 시안 도구 `shrink.py`·`size_check.py`(색 보존, PPT 크기 확인), 용어 | 기준, 1, 2, 3 | project!35, project!36, project!37 (판정 head 806f382, 69e388a, 8c03bb7. 리뷰 r1 반영) |
| 2026-11-21 | 구조 문서 `STRUCTURE.md`, 검사 `stage_read.py`·`stage_read.toml`·`fixed_tag.sh`, Draft 게이트가 원장 스키마를 템플릿에서 읽음, 입구 스킬 넷과 `milestone` 축소, 주제 파일 재배치(영역 산출물·Draft 게이트·병렬·툴 확인 시험), 관찰 파일, 품질 축·UX 기준서·디자이너 역할, 용어 | 기준, 1, 2, 3 | project!31~!34 (판정 head a86f80a) |
| 2026-11-20 | 옛 deliverables.md에서 옮김. 새 스크립트(`bundle.py`, `trace.py`), 스킬 `integration-test`, 키체인 토큰 경로, 구현자 관점 점검, 산출물 템플릿을 구성도에 반영 | 기준, 1, 2, 3 | project!28, project!29, project!30 (판정 head 0dd6191, 879b5f1, 7d5a1e9) |
