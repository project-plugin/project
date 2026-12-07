# 계약: PM 연결 (Plugin 계획 도구 → project-management API)

- 상태: `draft` (planning-layer 1단계, 2026-11-28, 1단계 리뷰 r1 T4·T14로 신설, r2 반영: 쿠키 이름 출처, 사용자 이름 설정, PATCH 직전 다시 읽기, 형식 다름 줄. r3 반영: 연결 행이 없을 때만 PATCH)
- 작성: 2026-11-28, 1단계 설계 작성자(Opus 5.5) / 결정 근거: [0단계 리포트](../meetings/2026-11-28-planning-layer/report.md) 착수안 ④-2·D1, [ADR-016](../adr/ADR-016-project-plugin-planning-layer.md) 결정 6, [ADR-015](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/adr/ADR-015-project-management-two-layer-milestones.md) 결정 3
- 쓰는 쪽(제공): project-management fork(API 서버). 원문은 [F-PM-06](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/design/project-management/F-PM-06.md) 2·3.2·3.3·3.6절이고, 이 계약은 Plugin이 **읽고 쓰는 부분만** 옮겨 고정한다
- 읽는 쪽: Plugin 계획 도구 `plan.py pm-link`([F-PL-17](../design/project-plugin/F-PL-17.md)). 다른 하위 명령은 PM을 부르지 않는다
- 기준 판: project-management fork `e744956`(로컬 실행). PM은 fork에만 있고 운영에 반영하지 않았다. 이번 마일스톤은 작업 PC에서 띄운 fork(`localhost`·`127.0.0.1`·`::1`)에만 보낸다(F-PL-17 3.6)
- 변경 예상 지점: [CP-24](../design/project-plugin/README.md#3-변경-예상-지점)

## 1. 요청 (이 넷뿐)

| 요청 | 본문·쿼리 | 응답 중 읽는 것 | 출처 |
| --- | --- | --- | --- |
| `POST /api/auth/login` | JSON `{"username": <문자열>, "password": <문자열>}`(username = `user.toml` `pm_login_user` 값, password = 키체인 `pm_login_item` 항목 값) | 200이면 세션 쿠키(이름 `project_manager_session`). 401·429는 멈춤 | project-management [QA 도구](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/design/project-management/qa-tools.md) `pwck`(같은 본문으로 로그인), F-PL-17 3.5. 쿠키 이름: fork `e744956`(`e744956d81902ef7b3f78d648b0ebec16d5c4d36`) `server/auth.mjs` 11행 `const SESSION_COOKIE = 'project_manager_session';` — `git -C ../project-management show e744956:server/auth.mjs`, 2026-11-28 작성자 확인 |
| `GET /api/bootstrap?project_id=<id>` | 세션 쿠키 | 2절 키 | F-PM-06 2·3.2절 |
| `PATCH /api/work-package-links/<gitlab_milestone_id>?project_id=<id>` | 세션 쿠키, JSON `{"task_id": <문자열>, "milestone_id": <문자열>\|null, "work_group_id": <문자열>\|null}`(세 키 모두) | 응답 코드와 `error` 글자(3절) | F-PM-06 3.3절 |

- 인증 모드: `AUTH_MODE=password`인 PM만이다. `off`·`local` 모드와 세션 확인 요청은 이 계약 밖이다(F-PL-17 8절).
- Plugin은 3xx를 따르지 않는다(F-PL-17 3.6).
- Plugin은 그 워크 패키지의 **연결 행이 없을 때만** PATCH한다(만들기, `work_group_id: null`). 연결 행이 있으면 마일스톤이 달라도 쓰지 않는다(사람이 고른 것, F-PL-17 3.2). PATCH 바로 앞에 bootstrap을 다시 읽어 행이 여전히 없을 때만 보내고 `task_id`는 그 응답의 값이다(F-PL-17 3.3).

## 2. bootstrap에서 읽는 키

| 키 | 읽는 칸 | 뜻 |
| --- | --- | --- |
| `tasks[]` | `id`, `external_source`, `parent_id`, `gitlab_milestone_id` | 워크 패키지 = `external_source = "gitlab"`, `parent_id`가 `null`, `gitlab_milestone_id` 있음(F-PM-06 2절 판정) |
| `milestones[]` | `id`, `external_source` | 손 마일스톤 = `external_source`가 `null` |
| `work_package_links[]` | `gitlab_milestone_id`(정수), `milestone_id`(문자열\|null), `work_group_id`(문자열\|null), `updated_at`(ISO 8601) | 지금 연결(F-PM-06 3.2절) |

- 다른 키는 읽지 않는다. 세 키 중 하나라도 없거나 배열이 아니거나 읽는 칸의 형식이 다르면 Plugin은 `PM 읽기 실패 형식 <키>`로 멈춘다(exit 1, PATCH 0, F-PL-17 4절·AC10). "연결 행 없음"으로 읽지 않는다.
- 형식 예(합성 값): `{"gitlab_milestone_id":101,"milestone_id":"44eee02b-0000-4000-8000-000000000001","work_group_id":null,"updated_at":"2026-11-27T16:25:59.060Z"}`. 실제 응답 줄과 출처는 F-PL-17 2절.

## 3. 연결 PATCH 응답

| 코드 | 경우 (F-PM-06 3.3 순서) | Plugin |
| --- | --- | --- |
| 200 | 만들거나 맞춤. 값이 지금과 같으면 행을 바꾸지 않음(`updated_at` 그대로). Plugin은 만들기에만 씀 | `연결` |
| 400 | 연결 값이 올바르지 않음, 프로젝트 없음, `GitLab 연동이 없는 프로젝트입니다.`, 워크 패키지 없음, 프로젝트 마일스톤 없음, 기능 그룹 없음 | `실패 <slug> 400 <error>`(연동 없음이면 첫 400에서 멈춤) |
| 403 | 권한 없음(`password` 모드 guest: `조회 전용 계정에서는 변경할 수 없습니다.`) | `실패 <slug> 403 …` |
| 409 | `task_id`가 지금 행 id와 다름(`화면이 오래되었습니다. 새로 고친 뒤 다시 고르세요.`) | bootstrap 다시 읽고, 연결 행이 여전히 없으면 한 번 다시 |

- 두 값 모두 `null`인 PATCH는 연결을 지운다(F-PM-06 3.3 ⑨). Plugin은 보내지 않는다.

## 4. 바꾸는 법

- PM 쪽이 1~3절의 요청·키·코드·뜻을 바꾸면(운영 반영 포함) 이 계약을 먼저 고치고, 같은 변경에서 Plugin `pm-link` 하위 명령과 그 테스트를 고친다. 계획 도구의 다른 하위 명령은 고치지 않는다(T14: `pm-link`는 하위 명령·테스트를 따로 둔다).
- 기준 판(`e744956`)을 바꾸면 이 머리의 기준 판 줄을 고치고 F-PL-17 AC를 그 판에서 다시 잰다.
- 원격 PM(운영 주소) 허용은 이 계약이 아니라 별도 결정이다(F-PL-17 8절).
