# 독립 의견: 테크 리드

- 회의: 2026-11-15-agent-pm-dashboard
- 모델·effort: opus, xhigh

| 결정 질문 | 입장 | 근거 (출처) | 전제 (사실이라고 가정한 것) | 우려 (심각도) |
| --- | --- | --- | --- | --- |
| 1 | **(가) 진행 상태의 원천은 GitLab과 문서 저장소 파일에 둔다. 대시보드는 그것을 읽어 만든 캐시이고, 언제든 다시 만들 수 있다.** 작업은 지금처럼 사람이 연 세션의 마스터가 실행한다.<br>"양방향"은 이렇게 나눈다. v1은 GitLab에 쓰지 않고, 할 일은 GitLab 화면으로 연결만 한다. v2는 "사람 승인"만 사람 본인의 GitLab 계정으로 note나 label을 남기는 방식으로 되돌려 쓴다. 원장 본문과 상태 칸은 대시보드가 쓰지 않는다. | (가) Plugin은 이미 상태를 GitLab과 파일에 남긴다(facts A3). 이어받기 규칙도 "어긋나면 git·GitLab 실제 상태가 사실"이다(A6, milestone/README "회차, 멈춤, 이어받기"). 원천이 하나로 남고, Plugin을 고치지 않으며, 대시보드를 지워도 잃는 기록이 없다.<br>(나) 대시보드 DB를 원천으로 두는 안은 기각한다. Plugin은 서버 없는 파일 묶음이라(A1) 상태 보고 API를 넣으려면 Plugin을 고쳐야 한다. 그러면 GitLab 원장과 대시보드 DB에 두 번 기록하게 되어 서로 어긋난다. Plugin이 서버가 켜져 있어야만 돌아가게 되어 "들고 다니는 작업 방식"(project/README)도 깨진다.<br>(다) 대시보드 서버가 헤드리스로 실행하는 안도 기각한다. 마스터는 사람이 연 세션이고(A2), 면제는 대화에서 받는다는 규칙(milestone/README Draft 게이트 2)과 충돌한다. 셸을 가진 에이전트와 자격 증명이 서버에 놓인다. 외부 AI에게 데이터를 넘겨도 되는지도 아직 정하지 않았다(docs/AGENTS.md "고객 데이터"). | 마스터는 에이전트 토큰 계정으로 GitLab에 쓰므로, 사람이 쓴 것과 작성자로 구분된다(B3). 마스터가 실제로 그 토큰을 쓰는지는 `추정`이다. | **major**: Plugin 템플릿이 대시보드의 입력이 되면서 문서 없는 계약이 생긴다. 원장 본문의 Markdown 표, 제목 `[F-..]`, 라벨 `ledger`, 마일스톤 제목 = slug가 그 대상이다. 계약 문서 없이 Plugin 회고에서 템플릿을 고치면 대시보드가 틀린 상태를 조용히 보여 준다. 대시보드 문서의 `contracts/`에 읽는 필드와 합성 예시 데이터를 두고(승격 대기 "계약 스키마·합성 픽스처"), 파싱에 실패하면 "알 수 없음"으로 표시한다. 추측으로 채우지 않는다. |
| 2 | **새 앱으로 만든다. 기존 앱에서는 UI 키트, 토큰, 토큰 검사 스크립트만 가져온다.** FE와 BE를 한 저장소에 두고 TypeScript 한 언어로 쓴다.<br>FE: React + Vite + TS + Tailwind 4. `modu-platform-ui`의 고정 커밋에서 `components/ui`, `tokens.css`, `check-tokens`를 복사한다.<br>BE: Node 24 + TS + 경량 프레임워크. Fastify와 Hono 중 1단계에서 BE가 고른다.<br>DB: SQLite. 플랫폼 DB(사용자, 과제 등록)와 과제별 캐시 파일을 나눈다.<br>실시간: 서버가 GitLab을 주기적으로 조회하고(`updated_after`), 브라우저에는 SSE로 보낸다. webhook은 나중에 붙인다.<br>위치: hyunwoo 그룹 밖의 중립 그룹에 문서 저장소와 앱 저장소 2개를 두고, 자체 `project.toml`을 쓴다.<br>여러 과제 재사용: 과제를 등록할 때 그 과제 문서 저장소의 `project.toml` 위치와 읽기 토큰의 참조만 저장한다. 대시보드는 같은 `project.toml`을 GitLab API로 읽어 그룹, 저장소, plans 경로를 얻으므로 과제 설정을 복사하지 않는다. 보관은 동기화를 멈추고 캐시 파일을 남기는 것이고, 복원은 다시 동기화하는 것이다. 기록의 원본은 GitLab과 문서 저장소에 남는다. | 확장은 기각한다. 칸반 상태 4개가 상수, DB CHECK, domain, CSS 네 곳에 고정돼 있다(C3). 활성 프로젝트가 전역 값 하나다(project-management `docs/plans/gitlab-login-assessment.md`). 도메인이 사람 PM 중심(M/M, 간트, C4)이고 범위가 "단일 PC"로 선언돼 있다(C9). 여기에 Plugin 단계 0~9를 넣으면 다른 팀 제품의 데이터 의미를 바꾸게 되어 저장소 경계를 넘는다.<br>포크도 기각한다. App.tsx 914줄, db.mjs 2,089줄의 원시 SQL 같은 부채(C1, C2)를 그대로 안고 원본과 갈라진다.<br>새 앱을 고른 이유: 실제로 필요한 것은 키트와 토큰뿐이고(C8, D1), 기존 앱도 같은 방식으로 고정 커밋에서 복사했다(`docs/context/design-system-source.md`).<br>BE를 Node 내장 `http`로 쓰면 라우팅과 검증을 손으로 다시 만들어야 한다(C2). Python은 1인 과제(B4)에 언어를 둘로 늘린다.<br>캐시는 다시 만들 수 있으므로 SQLite로 충분하다. 나중에 PostgreSQL로 바꿔도 다시 동기화하면 끝나서 되돌리기 쉽다. 과제마다 파일을 나누면 "완전 분리"와 보관이 파일 단위로 끝난다.<br>WebSocket은 서버에서 브라우저로만 가는 갱신에 비해 과하다. webhook은 GitLab 서버에서 대시보드로 접속이 되는지 확인하지 않았고, 그룹 webhook은 상위 등급 기능이다(`추정`: Premium).<br>FE와 BE가 한 저장소에 있으면 둘 사이 API가 저장소 간 계약이 되지 않는다(milestone/README 2단계 6). 계약은 GitLab 읽기 규칙 하나만 남는다.<br>hyunwoo 그룹은 고객 과제 그룹이고(B1), 에이전트 토큰의 범위도 그 그룹이다(B3). | 사용자는 1명이다(B4). 서버는 기존 앱처럼 1대다(C7). 다른 과제도 같은 Plugin 규칙(`project.toml`, `ledger` 라벨)을 쓴다. | **major**: 앱을 hyunwoo 그룹이나 hyunwoo `[workspace] repos`에 넣으면 "플랫폼 공통 + 과제 데이터 분리" 요구와 정면으로 충돌한다. 나중에 옮기면 issue·MR 링크와 번호 참조가 깨지므로 되돌리기 어렵다. 저장소 위치는 ⚠ 사람 승인으로 정한다. |
| 3 | **v1은 읽기 전용 관찰 도구로 만든다.** 포함: 과제 등록, GitLab 동기화(그룹 마일스톤, 원장 issue, 저장소 issue, MR의 Draft·merge 상태), 마일스톤 → 원장 → 저장소 issue·MR 트리, 단계 칸반(보기 전용, 드래그 없음), 승인 대기 목록, 상위 일정 단계 타임라인. 승인 대기는 merge 대기나 Draft 해제 대기처럼 GitLab의 정해진 칸(상태, 라벨, Draft 여부)만으로 알 수 있는 것만 넣는다. 실행은 로컬에서만 한다(127.0.0.1, 개발 계정).<br>v2: 사람 승인 되쓰기(0·2단계 컨펌, 면제, 회고 승인)와 그것을 Plugin이 읽게 하는 변경, 안건 접수 issue 생성, 지연·승인 장기화 알림, GitLab OAuth, 서버 배포.<br>빼거나 미룬다: 서버 헤드리스 실행, 대시보드 자체 issue·마일스톤 관리(GitLab과 중복), 버그 재분배 로직(마스터의 결함 분류와 중복), GitHub, Git 계정별 보드(1인 과제), 실시간 Agent 모니터링(관찰할 수단이 없음).<br>층 관계: 상위 일정 단계는 과제 문서 저장소의 파일 1개에 연도를 넣어 둔다. Plugin 마일스톤은 GitLab 마일스톤의 마감일로 일정 단계 하나에 묶는다(여러 개 → 하나). 대시보드 DB에는 두지 않는다.<br>순서: 이 대시보드를 Plugin 첫 마일스톤으로 돌리되, 중립 그룹의 자체 과제로 돌린다. 그러면 Plugin을 새 과제에 붙이는 방법(A8)도 함께 검증된다. M1은 뼈대 + 동기화 + 읽기 화면 1개로 작게 잘라 첫 회고를 빨리 받는다. | 마일스톤은 아직 한 번도 돌리지 않았다(A7). 원장 형식은 첫 마일스톤 뒤 회고에서 다듬기로 돼 있다(milestone/README 머리).<br>칸반 드래그는 "원장 본문·댓글은 모두 마스터가 쓴다"(milestone/README 구조 표)와 충돌한다.<br>0·2단계 컨펌은 대화에서 받으므로 GitLab 정해진 칸에 흔적이 없다. 그래서 v1에서는 알아낼 수 없다(A5).<br>`.runs/`는 작업 PC에만 있어서 서버가 읽을 수 없다(A3). 증거는 원장 댓글로 올린 것만 보여 준다.<br>Plugin 마일스톤은 기능 단위이고 상위 일정은 과제 일정이라 층이 다르다(A4). 일정을 파일에 두면 원천이 계속 GitLab과 파일 하나로 유지된다. | 마스터가 2단계에서 GitLab 마일스톤 마감일을 채운다. 지금 규칙에는 없으므로 `추정`이고, Plugin을 조금 고치거나 대시보드에서 손으로 연결해야 한다. 상위 일정의 연도는 2027년이다(facts E, `추정`). | **major**: 첫 회고에서 원장 형식이 바뀔 것이 예정돼 있다. v1이 원장 본문 Markdown 파싱에 기대면 다시 만들어야 하므로, v1은 GitLab의 정해진 칸(상태, 라벨, 마일스톤, Draft 여부)만 읽는다. |

## 그 밖의 우려

| # | 심각도 | 대상 | 내용 | 근거 |
| --- | --- | --- | --- | --- |
| 1 | major | GitLab 자격 증명 | 대시보드가 에이전트 토큰(Developer, 쓰기 가능)을 같이 쓰면, 대시보드가 쓴 것과 에이전트가 쓴 것이 구분되지 않는다. "GitLab 쓰기는 마스터만" 원칙도 깨진다. v1은 과제마다 `read_api` 토큰을 따로 쓰고, v2의 되쓰기는 사람의 OAuth 토큰으로 한다. 토큰은 DB와 저장소 밖에 둔다. | B3, milestone/README "주체와 권한", rules/git-workflow 6절 |
| 2 | major | 문서 없는 계약 관리 | Plugin(`project/`)은 대시보드가 자기 규칙을 읽는다는 사실을 모른다. Plugin 쪽에 "이 규칙은 대시보드 계약"이라고 표시할지 정해야 한다. 이것은 Plugin 변경이라 사용자 승인이 필요하다. 계약의 판본은 마일스톤 기록 0절에 적힌 `project` 커밋 SHA로 구분할 수 있다. | milestone-log 템플릿 머리, A10 |
| 3 | minor | 실시간 기대 | "작업 중 Agent"는 마스터가 GitLab에 쓸 때만 보인다. 화면 문구는 "실행 중"이 아니라 "마지막 GitLab 기록"으로 쓴다. `.runs/`를 지켜보는 수집기는 v3 후보다. | A1, A2 |
| 4 | minor | 개발 계정 `1234` | 문서 규칙에만 맡기지 않는다. 개발 모드에서 127.0.0.1(루프백)이 아닌 주소로 띄우면 서버가 기동을 거부하도록 코드로 막는다. | request §4, 헌법 원칙 6 |
| 5 | minor | UI 키트 동기화 | `modu-platform-ui` 커밋을 고정하고, 토큰은 고치지 않으며, `check-tokens`를 함께 복사한다. Figma와 일치하는지 확인하지 못한 것(D3)은 v1을 막지 않는다. | C8, D1, project-management AGENTS.md |
| 6 | minor | 일정 경합 | 대시보드 M1이 hyunwoo 제품 마일스톤보다 먼저 가면 4/1 단위테스트 시작(2027년 `추정`)과 일정이 겹친다. 우선순위는 사용자가 정한다. | request §1, E |
| 7 | minor | `project` 저장소 위치 | 공통 Plugin 자체도 hyunwoo 그룹에 있다. 중립 그룹을 만들면 Plugin도 옮길지 나중에 판단한다(이번 범위 밖). | B1 |
| 8 | minor | 기존 앱 경계 | `moduops/modu/project-management`는 다른 그룹의 제품이므로 고치지 않고 참조만 한다. | C9 |

## 확인한 범위

- 읽은 것: 역할 파일과 의견 형식, agenda·request·facts.
- Plugin: README, AGENTS, milestone/README와 템플릿(feature-ledger, milestone-log, repo-issue), council/README, models.md, skills(milestone, council), agents(implementer, runner), harness `_config.py`·`install.py`, rules/git-workflow.
- 과제 설정: `docs/project.toml`, `docs/operations/git-workflow.md`.
- 기존 앱: README, AGENTS.md, package.json, `server/db.mjs`(테이블 정의와 CHECK 제약), `server/index.mjs` 앞부분, `docs/features/issues.md`, `docs/operations/production-deployment.md`, `docs/plans/gitlab-login-assessment.md`, `docs/context/design-system-source.md`.
- 디자인: `tokens.css` 앞부분.
- 하지 않은 것: 앱 실행, GitLab API 조회. 그래서 GitLab 등급(그룹 webhook 지원 여부), GitLab에서 대시보드로의 접속 가능 여부, 마스터가 실제로 에이전트 토큰을 쓰는지는 확인하지 못했다.
- `modu-platform-ui`의 `package.json`과 `global.css`는 직접 읽지 않았고 facts D2를 따랐다. `templates/project.toml`과 `council/meeting.md`는 읽지 않았다.

참고 경로:
- `D:\Project\hyunwoo\project\milestone\README.md`
- `D:\Project\hyunwoo\project\milestone\templates\feature-ledger.md`
- `D:\Project\moduops\project-management\docs\plans\gitlab-login-assessment.md`
- `D:\Project\moduops\project-management\server\db.mjs`
