# ADR-011 마스터의 GitLab 쓰기·push만 키체인의 봇(Developer) 토큰으로 바꿔 쓴다

- 상태: `proposed`
- 날짜: 2026-11-20 / 결정: 사용자 (사용자 결정 4 "내가 해야 하나? 설정에 두고, 스위칭 하면서 사용할 수 있지 않아?", 착수안 컨펌 "컨펌, 1단계로 (권장)") / 작성: 마스터(1단계 작성자 위임)
- 근거 자료: [L3 리포트](../meetings/2026-11-20-plugin-docs-roles/report.md) 결정 질문 2·사용자 결정 4, [0단계 요약](../meetings/2026-11-20-plugin-docs-roles/0-summary.md) 결정 5
- 영향 받는 설계: [project Plugin 설계](../design/project-plugin/README.md) CP-17, [F-PL-10](../design/project-plugin/F-PL-10.md). 관련: [ADR-008](ADR-008-project-plugin-glab-read-and-ledger-format.md)(GitLab 읽기)
- 검토: 1단계 리뷰

엔지니어링 원칙 8절 "외부 연동 방식"(GitLab 자격 증명)에 걸친다.

## 맥락

- 이 PC glab은 사람 계정(그룹 Owner)으로 keyring에 로그인돼 있고, git push 자격 증명 helper도 `glab auth git-credential`이다(확인 2026-11-20).
- "GitLab 쓰기는 마스터만", "에이전트는 merge하지 않는다"는 지금 지시문이다. 그룹에 Developer(30) 봇이 있다.
- 세 저장소 보호 branch `main`·`dev`는 merge·push 40이다(확인). Developer 토큰 요청은 보호 branch에서 서버가 거부한다.
- `추정`: 봇이 사용자가 말한 agent-developer다(이름으로 확인 못 함, 0단계 확인에서 username으로 잼).

## 결정

1. 사람은 지금 로그인을 그대로 쓴다. 마스터의 GitLab 쓰기와 push만 봇 토큰으로 보낸다.
2. 토큰은 macOS 키체인에 두고 개인 설정 `user.toml`에는 항목 이름(`agent_token_item`)만 둔다. 명령마다 `GITLAB_TOKEN="$(security …)"`로 그 명령에만 주고, push는 그 명령에만 환경 변수 helper를 준다(glab helper 끔).
3. 항목 이름이 있는데 꺼낼 수 없거나 권한이 30을 넘으면 멈춘다. 사람 계정으로 대신 진행하는 것은 사용자 문구가 있을 때만이다.
4. 규칙에는 서버가 막는 것(보호 branch merge·push, 봇 작성자)과 지시문(보호 안 된 branch, 같은 PC의 사람 로그인)을 나눠 적는다.

## 검토한 대안

| 대안 | 장점 | 단점 | 고르지 않은 이유 |
| --- | --- | --- | --- |
| glab을 봇 토큰으로 다시 로그인 | 명령이 바뀌지 않음 | 사람 작업도 봇으로 가고, 사람이 merge하려면 다시 로그인. 브리프 범위에서 "glab 재로그인(사용자 직접)"은 뺐음 | 사용자 결정 4 "설정에 두고, 스위칭" |
| CI 변수(GitLab CI 잡이 쓰기) | 토큰이 PC에 없음 | 마스터 쓰기가 대부분 대화 중 즉시 쓰기라 잡으로 옮길 수 없음, CI/CD는 승격 대기 | 0단계에서 검토하지 않음(지금 수단 없음) |
| 파일 저장(`~/.config/project/` 등에 토큰 값) | OS 무관 | 평문 토큰이 파일에 남고 백업·동기화로 퍼질 수 있음, "토큰을 파일에 쓰지 않음" 규칙과 충돌 | 사용자 결정 4 "키체인 보관, 개인 설정에는 항목 이름만" |
| 키체인 + 명령마다 주기 (채택) | 값이 파일·명령 글자에 안 남음, 사람·봇 구분 | macOS만, 명령이 길어짐, 같은 PC 사람 로그인은 못 막음 | — |

## 결과

- 좋아지는 것: 봇 토큰 요청의 보호 branch merge·push가 서버에서 막힘, GitLab 작성자로 에이전트 쓰기가 보임.
- 감수하는 것: 다른 OS는 아직 멈춤, 같은 셸의 하위 에이전트가 사람 로그인으로 쓰는 것은 못 막음(지시문).
- 되돌리는 비용: 낮음 — `agent_token_item`을 지우면 지금처럼 사람 계정.
- 다시 볼 조건: 다른 OS 작업자가 생길 때, CI/CD가 들어올 때, 사람 계정 쓰기 위반이 기록될 때.
