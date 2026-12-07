# 확인한 사실 (마스터, 2026-11-15)

결론이나 선호가 아니라 회의 전에 확인한 사실만 적는다. 출처를 함께 둔다.

## A. project Plugin (실행 엔진 후보)

| # | 사실 | 출처 |
| --- | --- | --- |
| A1 | Plugin은 스킬 3개(`council`, `milestone`, `ui-mockup`)와 에이전트 정의 3개(`council-member`, `implementer`, `runner`), git hook 하네스, 템플릿으로 이루어진 **파일 묶음**이다. 상주 프로세스·서버·API는 없다 | `project/README.md`, `project/AGENTS.md`, `project/skills/`, `project/agents/` |
| A2 | 실행 주체는 사람이 연 Claude Code(또는 Codex) **대화 세션의 메인 모델 = 마스터**다. 하위 에이전트는 마스터가 세션 안에서 부른다. 세션 밖에서 스스로 깨어나는 구조는 없다 | `project/milestone/README.md` "주체와 권한", `council/models.md` |
| A3 | 마일스톤 상태는 이미 **GitLab과 파일**에 남게 설계돼 있다: GitLab 그룹 마일스톤(`<slug>`), 문서 저장소의 기능 원장 issue(라벨 `ledger`, 본문에 상태·회차·AC 판정 표), 구현 저장소 issue(작업 지시서), Draft MR, `docs/plans/<user>-<날짜>-<slug>.md` 기록, `<workspace>/.runs/<slug>/<단계>-<저장소>-<회차>-<SHA7>.md` 실행 보고, `docs/meetings/` 회의록 | `project/milestone/README.md` "구조", 스킬 "공통" |
| A4 | Plugin의 "마일스톤"은 **기능·모델 단위 작업 묶음**(0 안건 검토 ~ 9 회고)이다. 사용자 요청의 "상위 마일스톤"(4/1 단위테스트 시작 ~ 8/20 완료보고서)은 **과제 일정 단계**로, 같은 단어지만 다른 층이다 | `project/milestone/README.md`, `request.md` §1 |
| A5 | 사람 개입 지점(현재 규칙): 0단계 착수안 컨펌, 2단계 원장 컨펌, 7단계 면제, 8단계 merge(사람만), 9단계 회고 승격. GitLab 쓰기·push는 마스터만, 구현자·실행자는 GitLab 권한 없음 | `project/milestone/README.md` "단계 한눈에", "주체와 권한" |
| A6 | 이어받기 규칙: 끊기면 기록 → 원장 본문 → branch head·MR 상태 → 실행 폴더 순으로 복원하고, 어긋나면 **git·GitLab 실제 상태를 사실**로 본다 | `project/milestone/README.md` "회차, 멈춤, 이어받기" |
| A7 | **아직 마일스톤을 한 번도 돌리지 않았다.** hyunwoo 그룹에 GitLab 마일스톤 0개, `ledger` 라벨 issue 0개, 그룹 라벨 0개, `docs/plans`에는 README만 있다 | GitLab API 조회(그룹 1522, 프로젝트 1056), `docs/plans/` |
| A8 | Plugin은 과제 값을 갖지 않고 과제 설정 `project.toml`(문서 저장소)에서 읽는다. 새 과제는 `project/`를 가져오고 `project.toml`과 문서만 새로 쓴다 | `project/README.md` "새 과제에 붙이기", `docs/project.toml` |
| A9 | 하네스(git hook)는 툴과 무관하게 보호 데이터·큰 파일·보호 branch 직접 커밋·커밋 신원·커밋 메시지 형식을 막는다 | `project/README.md` "하네스가 지금 막는 것" |
| A10 | Plugin 설치는 로컬 폴더 marketplace에서 캐시로 복사하는 방식이다. 내용이 바뀌면 `/plugin marketplace update` 후 다시 불러와야 한다 | `~/.claude/plugins/installed_plugins.json` (2026-11-15 확인) |

## B. GitLab

| # | 사실 | 출처 |
| --- | --- | --- |
| B1 | 호스트 `gitlab.am.micube.dev`(사내 self-managed). hyunwoo 그룹(`ai-group/shared/hyunwoo`, id 1522)에 저장소 6개(project, doc, ax-model, ax-server, ax-ui, ontology) | GitLab API |
| B2 | 2026-11-15부터 6개 저장소 기본 branch `dev`, `main`·`dev` 모두 보호(push·merge Maintainer, force push 금지). 1차 버전 끝나면 dev → main | GitLab API, `docs/operations/git-workflow.md` |
| B3 | 에이전트 전용 그룹 access token(Developer, 2027-11-14 만료)이 있다. 이 토큰으로는 보호 branch push·merge가 서버에서 막힌다. 사람 계정 `kimsj`는 그룹 Owner | 사용자 결정 U1=A(2026-11-15), GitLab API |
| B4 | GitLab 사용자명 `kimsj`. 사용자는 과제에서 혼자 일한다(팀원 없음) | `HANDOFF.md` HANDOFF 2 |

## C. 기존 앱 `moduops/modu/project-management` (로컬 `D:\Project\moduops\project-management`, main `fd3e615`, 2026-10-06)

탐색 에이전트가 읽고 보고한 내용이다(앱은 실행하지 않음). 세부는 저장소를 직접 볼 것.

| # | 사실 | 출처 |
| --- | --- | --- |
| C1 | 간트 기본 + 칸반 전환 프로젝트 관리 웹앱. React 18 + Vite 6 + TypeScript + Tailwind 4, Radix 일부, 상태 라이브러리 없음(`src/App.tsx` 914줄에 상태 집중), 라우팅 수작업 | `package.json`, `src/App.tsx` |
| C2 | 백엔드는 프레임워크 없이 Node 내장 `http`(`server/index.mjs` 523줄), DB는 Node 내장 `node:sqlite` + 원시 SQL(`server/db.mjs` 2,089줄), 마이그레이션은 `CREATE IF NOT EXISTS` + `ensureColumn` | `server/` |
| C3 | 칸반 상태는 `todo / in_progress / review / done` **고정 4개**(상수, DB CHECK, domain, CSS 네 곳) | `src/constants.ts`, `server/db.mjs` |
| C4 | 데이터: project(보관 `is_archived`), members(전역), accounts, work_groups, tasks(부모·자식 1단계, 담당 1명, 계획·실제 일정, GitLab placeholder 필드), milestones(날짜 표식, 작업과 연결 없음), project_memberships(계획 M/M), project_access(pm/pl/member/viewer), issues, backup JSON v9 | `server/db.mjs` `migrate()` |
| C5 | 실시간 없음(SSE·WebSocket·폴링 없음), GitLab 연동 코드 없음(URL 수동 연결, 동기화 정책 6개 미정이라고 문서에 적힘), API 토큰·서비스 계정 인증 없음(세션 쿠키만), 세션은 메모리(재시작 시 소멸) | `server/`, `docs/features/issues.md` |
| C6 | 인증: `AUTH_MODE` off/password/local, local은 DB 계정·관리자 승인·비밀번호 해시·로그인 제한 | `server/auth.mjs` |
| C7 | 배포: Node 24 컨테이너(Containerfile), systemd 유닛으로 docker run, CI 파일 없음 | `Containerfile`, `deploy/` |
| C8 | UI 키트 약 45개 컴포넌트를 `modu-platform-ui`(dev 고정 커밋)에서 복사해 둠, `scripts/check-tokens.mjs`로 토큰 하드코딩 금지 검사. AGENTS.md 규칙: 의미 토큰만, px·hex 하드코딩 금지 | `src/components/ui/`, `AGENTS.md` |
| C9 | 제품 범위 선언(AGENTS.md): "단일 PC 로컬 멀티 프로젝트 웹앱, 칸반 기본·간트 보조, 부모·자식 1단계" | `AGENTS.md` |
| C10 | 저장소 어디에도 "projectflow"라는 이름은 없다 | 전체 grep |

## D. 디자인

| # | 사실 | 출처 |
| --- | --- | --- |
| D1 | `modu-platform-ui` `src/styles/tokens.css`(dev, 마지막 변경 2026-08-27) 첫머리: "Source of truth: Figma Page 1 … When Figma updates, update ONLY this file." 브랜드 Teal, 중립 Mist, 상태 lime/amber/red/sky, 확장 5색, 의미 토큰(surface/text/border/badge/button/timeline/code), Pretendard·JetBrains Mono, 간격·반경·크기 토큰 | GitLab API로 받은 파일 |
| D2 | `modu-platform-ui`는 React + MUI 7 + Radix + Emotion + Tailwind 계열, `global.css`가 tokens를 shadcn식 변수(`--primary` 등)로 연결 | `package.json`, `src/styles/global.css` |
| D3 | Figma 파일은 이번 세션에서 열지 못했다(읽는 도구 없음, Chrome 확장 미연결). Figma와 tokens.css의 일치는 **미확인** | 세션 기록 |

## E. 날짜

- 오늘 2026-11-15. 상위 마일스톤 날짜(4/1 ~ 8/20)에는 연도가 없다. 2027년으로 **추정**(미확인).
