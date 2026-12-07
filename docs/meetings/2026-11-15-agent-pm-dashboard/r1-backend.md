# 독립 의견: BE

- 회의: 2026-11-15-agent-pm-dashboard
- 모델·effort: opus, medium

| 결정 질문 | 입장 | 근거 (출처) | 전제 (사실이라고 가정한 것) | 우려 (심각도) |
| --- | --- | --- | --- | --- |
| 1 | **(가)를 택한다.** 진행 상태의 원천은 GitLab(그룹 마일스톤, `ledger` issue, 저장소 issue, MR와 Draft 여부)과 문서 저장소의 `docs/plans`로 둔다. 대시보드 DB는 이 원천을 다시 읽어 언제든 새로 만들 수 있는 **조회용 사본**만 갖는다. 대시보드가 직접 원천이 되는 데이터는 GitLab에 없는 것으로 한정한다: 사용자 연결, 감사 로그, 알림 상태. 되돌려 쓰는 것은 사람 승인(0·2단계 컨펌, 면제)뿐이다. 승인은 **사람의 OAuth 신원으로 원장 issue에 댓글이나 라벨로 남기고**, 마스터는 그것을 읽어 처리한다. (나)와 (다)는 반대한다. | A2: 실행 주체는 사람이 연 세션이고 상주 프로세스가 없다. A6: 이어받기 때 git·GitLab 실제 상태를 사실로 본다. milestone/README "구조": 진행 중 상태는 원장, 결과는 기록. "주체와 권한": GitLab 쓰기는 마스터만. B3: 에이전트 토큰은 Developer, 사람은 Owner | 사람 OAuth 토큰으로 issue 댓글과 라벨을 쓸 수 있다(`api` scope 필요, `추정`). 마스터는 세션을 시작하거나 이어받을 때 원장 댓글을 읽는다 | **blocker** 두 가지. ① 원장 상태는 사람이 읽는 Markdown 표다(feature-ledger.md). 이 표를 긁어 파싱하면 계약이 없는 것과 같아, 형식이 조금만 달라져도 진행률이 조용히 틀린다. 기계가 읽을 상태 블록이나 scoped label 계약이 먼저 있어야 하고, 이는 Plugin 템플릿을 바꾸는 일이라 사람 승인이 필요하다. ② (나)는 세션이 끊기면 보고가 빠져 GitLab과 DB가 어긋나는데, 이를 맞추는 규칙이 A6과 충돌한다. (다)는 셸과 토큰을 가진 서버가 사람 세션 밖에서 에이전트를 돌리게 되어 A2·A5의 권한 모델을 깨므로 blocker로 본다 |
| 2 | **새 앱으로 만든다.** 기존 앱에서는 UI 키트와 토큰, `auth.mjs`의 local 모드 패턴만 가져온다. BE는 Node, DB는 SQLite(WAL)로 한다. 단, 마이그레이션은 버전 번호를 매긴 파일로 하고 `ensureColumn` 방식은 쓰지 않는다. 세션은 DB에 저장한다. 이벤트 전달은 **폴링을 기본**으로 한다(그룹 issue·MR의 `updated_after` 조회). webhook은 GitLab에서 대시보드 서버로 접속이 되는지 확인된 뒤에 가속용으로 덧붙인다. 화면 갱신은 SSE로 한다. 여러 과제는 인스턴스 하나에 과제 레지스트리를 두어 분리한다(과제별로 `project.toml`의 `[git] group`과 문서 저장소를 등록). 모든 테이블에 `project_id`를 두고 API 경로에도 과제를 명시한다 | C2: 원시 SQL 2,089줄, `ensureColumn`. C3: 상태 4개가 네 곳에 고정. C5: 실시간 없음, 메모리 세션, GitLab 연동 없음. `gitlab-login-assessment.md`: 전역 `active_project_id` 때문에 쓰기 대상이 바뀌는 위험. A8: 과제 값은 `project.toml`에 있다 | 대시보드 서버는 사내 GitLab API에 접근할 수 있다(`추정`). 규모는 사용자 1명(B4), 과제 몇 개 수준이다 | major: 기존 앱을 확장하면 고정 4상태, 전역 활성 과제, 메모리 세션을 모두 고쳐야 해서 새로 만드는 것보다 비싸다(`추정`). minor: 그룹 webhook은 상위 라이선스 기능일 수 있다(`추정`, 미확인). 그래서 폴링이 기본이어야 한다 |
| 3 | **첫 버전은 읽기 전용 관찰판**으로 한다. 과제와 마일스톤 목록, 원장별 저장소 상태·회차·AC 판정 집계, MR의 Draft/Ready, 사람 대기 지점(규칙으로 계산), 최근 활동, 로그인(개발은 local, 운영 OAuth는 설계만)을 넣는다. 둘째 버전에서는 승인 되쓰기(위 1의 방식)와 지연·장기 대기 알림을 넣는다. 다음은 뺀다: 대시보드가 에이전트를 실행하는 기능, Master AI의 자동 배정, 자체 Archive와 휴지통(GitLab에서 닫은 issue가 곧 보관이다), merge 자동 종료(이미 `Closes #`가 한다). 상위 마일스톤(일정)은 GitLab 그룹 마일스톤에 섞지 않는다. 문서 저장소의 일정 파일을 원천으로 두고 대시보드는 읽기만 한다. Plugin 마일스톤은 날짜를 기준으로 일정 단계에 붙인다. **대시보드 개발을 Plugin의 첫 마일스톤으로 돌리는 데 찬성한다.** 그 1단계에서 원장 상태 계약을 확정해 실데이터를 만든다 | A4: 두 "마일스톤"은 다른 층이다. A7: 마일스톤을 돌린 적이 없어 실데이터가 0이다. milestone/README 2단계: Plugin 마일스톤은 GitLab 그룹 마일스톤 `<slug>`. 승격 대기 표 "계약 스키마·합성 픽스처". issues.md "GitLab lifecycle 확장 전 결정할 사항" 6개 미정 | 상위 일정 날짜의 연도는 2027년이다(facts E, `추정`) | major: 실데이터 없이 파서를 템플릿에만 맞춰 설계하면 첫 실제 원장에서 어긋난다. minor: 첫 마일스톤은 원장 1개를 직렬로 돌리므로, 관찰판이 보여 줄 내용이 처음에는 적다 |

## 그 밖의 우려

| # | 심각도 | 대상 | 내용 | 근거 |
| --- | --- | --- | --- | --- |
| 1 | major | `.runs` 읽기 | 실행 보고 원문은 저장소 밖 로컬 폴더에 있고, 마스터가 보호 값과 비밀값을 확인하기 **전**의 파일이다. 대시보드가 이 폴더를 직접 감시하면 확인을 거치지 않은 값이 화면에 나오고, 서버가 같은 PC에 있어야만 동작한다. 증거는 마스터가 원장 댓글로 올린 것만 읽는다 | milestone/README "주체와 권한" 마지막 항목, runner.md |
| 2 | blocker | 토큰 보관 | 사람의 Owner PAT를 서버 설정에 저장하지 않는다. 읽기 동기화는 에이전트 Developer 토큰 또는 별도 읽기 전용 토큰으로 하고, 사람 쓰기는 로그인 세션의 OAuth 토큰으로만 한다. 토큰은 환경 변수나 비밀 저장소에 두고 로그와 응답에 남기지 않는다 | B3, git-workflow.md 7절, 메모리의 에이전트 토큰 위치 |
| 3 | major | 동기화 오류 처리 | 폴링이 실패하거나 rate limit에 걸리면 마지막 성공 시각과 "오래된 데이터" 표시를 화면에 낸다. 재시도는 백오프로 한다. 원천과 사본이 어긋나면 GitLab이 이긴다(전체 재수집으로 복구) | A6 |
| 4 | major | 감사 로그 | 대시보드에서 일어나는 쓰기(승인, 면제, 로그인, 권한 변경)는 행위자의 OAuth 신원, 대상 issue IID, GitLab 응답 note id와 함께 추가만 하는 테이블에 남긴다. 사람(OAuth kimsj)과 마스터(에이전트 토큰)가 작성자로 구분돼야 면제 출처가 증명된다 | milestone/README Draft 게이트 2 "같은 계정이면 구분되지 않는다" |
| 5 | minor | 중복 실행 | (가)에서는 대시보드가 실행하지 않으므로 중복 실행 방지는 마스터 세션 쪽 문제다. 승인 댓글은 마스터가 중복 처리하지 않도록 note id 기준으로 한 번만 소비하는 규칙이 필요하다(Plugin 쪽 결정) | A2 |
| 6 | minor | 인증 | 임시 비밀번호 `1234`는 `AUTH_MODE=local`이고 개발 환경일 때만 허용한다. 운영 모드에서 기본 비밀번호로 로그인되면 기동을 거부한다. 운영 OAuth는 기존 검토서의 OIDC와 PKCE 방식을 따른다 | request.md §4, gitlab-login-assessment.md |
| 7 | minor | 보관·복원 | 원천이 GitLab과 문서 저장소라 대시보드 백업 범위는 작다(감사 로그, 사용자 연결, 설정). 과제 보관은 레지스트리 플래그와 동기화 중지로 처리하고, 복원은 다시 등록한 뒤 재수집하면 된다 | A3, A8 |

## 확인한 범위

- 읽은 것: 역할 파일 backend.md, opinion.md, 같은 회의 폴더의 agenda.md·request.md·facts.md, `project/milestone/README.md` 전체, `templates/feature-ledger.md`, `skills/milestone/SKILL.md`(grep), `agents/*.md`(tools, `.runs`, GitLab 관련 grep), `rules/git-workflow.md`, `docs/project.toml`. 기존 앱은 `server/auth.mjs` 전체, `server/db.mjs`·`domain.mjs`(마이그레이션, 트랜잭션, 백업 버전 grep), `docs/features/issues.md`, `docs/plans/gitlab-login-assessment.md`, `docs/plans/gitlab-admin-request.md`를 읽었다.
- 읽지 않은 것: `server/index.mjs` 본문, `repo-issue.md`, `milestone-log.md`. 판단에 쓴 C5(실시간 없음) 등은 facts.md의 보고에 기댄다.
- GitLab API는 조회하지 않았다. webhook 도달성, 그룹 webhook의 라이선스 조건, OAuth scope별 쓰기 가능 범위는 모두 미확인(`추정`)이다.
