# ADR-008 project Plugin 하네스 스크립트가 GitLab을 읽고, 마일스톤 원장 본문 형식을 저장소 사이 입력으로 고정한다

- 상태: `proposed`
- 날짜: 2026-11-18 / 결정: 사용자 (0단계 착수안 r2 컨펌, 설계 미정 답 "짧은 ADR 씀 (권장)", 결정 문구는 기록 0절) / 작성: 마스터
- 근거 자료: [1차 회의 리포트](../meetings/2026-11-18-plugin-gate-parallel/report.md)(사용자 결정 2), [2차 회의 리포트](../meetings/2026-11-18-plugin-gate-parallel/report-ledger.md)(결정 질문 4), [기록](../plans/kimsj-2026-11-18-plugin-gate-parallel.md) 0절
- 영향 받는 설계: [project Plugin 설계](../design/project-plugin/README.md) CP-8·CP-9·CP-12, [F-PL-03](../design/project-plugin/F-PL-03.md), [F-PL-05](../design/project-plugin/F-PL-05.md). 후속: [project-flow 설계](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/77de2b0/design/project-flow/README.md) CP-3·CP-7, [ADR-001](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/77de2b0/adr/ADR-001-project-flow-read-only.md)
- 검토: 1단계 리뷰(반론자, QA)

ADR-007처럼 짧게 남긴다. 엔지니어링 원칙 8절의 "외부 연동 방식"과 "저장소 경계"에 걸치는 두 결정이다.

## 맥락

- 지금 하네스(`harness/`)는 git hook과 손으로 돌리는 본문 검사뿐이고 GitLab을 읽지 않는다. Draft 게이트 확인은 지금까지 마스터가 원장을 보고 손으로 했다.
- 원장은 기능 ID마다 하나였고 본문은 사람이 읽는 글이었다. project-flow 대시보드는 원장의 라벨·제목만 읽고 본문은 읽지 않는다(ADR-001, F-PF-01 AC17).
- 마일스톤 원장 하나로 바꾸면서(F-PL-05) 일감 표에 단계·회차·상태를 두고, Draft 게이트 스크립트와 project-flow(M4)가 그 표를 읽는다.

## 결정

1. **하네스 스크립트의 GitLab 읽기.** `harness/checks/draft_gate.py`는 `glab api` GET으로 MR·MR이 닫는 issue·원장 후보를 직접 받아 스냅숏 파일로 저장하고, 그 파일로만 판정한다. 쓰기 호출(`-X`, 필드 인자)은 쓰지 않는다. 스냅숏으로 다시 돌리면 같은 stdout이 나온다. 스냅숏과 stdout에 glab 실경로·판본과 원장 저장소 출처를 남긴다. 원장 저장소 GitLab 경로는 과제 설정 `[git] ledger_repo`(경로 = `[git] group`/`ledger_repo`)에서 읽고, 키가 없으면 exit 2, `--ledgers-in`을 주면 그 값을 쓴다(사용자 결정 2026-11-18 "project.toml에 새 키 (권장)"). 견본 `templates/project.toml`에는 project MR에서, 이 과제 `docs/project.toml`에는 첫 문서 MR(`[verify]`와 함께)에서 키를 더한다. 사용자 결정: "스크립트가 직접 읽기 (권장)".
2. **원장 본문 형식 계약.** 마일스톤 원장 본문은 HTML 주석 밖의 첫 비어 있지 않은 줄이 `원장 형식: <번호>`(지금 2)이고, 그다음 줄이 `갱신: <UTC ISO>`다(템플릿 머리 주석을 복사해 둔 원장도 같은 규칙). 대체된 원장의 `대체됨: ` 줄은 HTML 주석 밖에서 줄 맨 앞일 때만 센다. `## 일감` 표가 기계용 계약이다: 열은 머리 글자로 찾고 순서는 보지 않으며 모르는 열은 무시한다. 열 이름·값 목록·절 제목·줄 형식을 바꾸면 형식 번호를 올린다. 읽는 쪽은 형식 번호로 갈라 읽는다(형식 1 = 이 변경 전 기능별 원장). 원본 정의는 [F-PL-05](../design/project-plugin/F-PL-05.md) 3.2·3.3이다.
3. project-flow 쪽 변경(본문 읽기는 ADR-001 개정, 키 정규식, 단계 보드 단위, 형식 분기)은 이번에 하지 않고 project-flow 후속 issue(M4 0단계 안건)로 넘긴다.

## 검토한 대안

| 대안 | 장점 | 단점 | 고르지 않은 이유 |
| --- | --- | --- | --- |
| 게이트 입력: 마스터가 내려받은 파일만 (테크 리드 안) | 하네스에 네트워크·자격 증명이 없음 | 마스터가 고르거나 고친 파일을 스크립트가 보게 되어 독립 확인이 안 됨 | 사용자 결정 2 |
| 게이트 입력: glab 읽기 + 스냅숏 (채택) | 마스터가 입력 파일을 고를 수 없음(glab 바꿔치기·`--ledgers-in`은 막지 못하고 기록으로 드러남), 스냅숏으로 다시 돌림 | 하네스 안에 glab 호출이 생김, glab 인증이 있어야 함 | — |
| 상태 칸: 별도 기계용 블록(JSON 등) | 파싱이 쉬움 | 일감 표와 같은 상태를 두 곳에 적어 어긋남 | 2차 회의 합의 |
| 상태 칸: 일감 표를 계약으로 + 형식 번호 (채택) | 정본 하나, 사람과 기계가 같은 표를 봄 | 표 형식을 바꿀 때마다 번호를 올리고 읽는 쪽을 맞춰야 함 | — |
| 상태 칸: 이번엔 안 넣고 project-flow M4 때 | 이번 범위가 작음 | 템플릿을 두 번 바꾸고 전환도 두 번 | 2차 회의 합의 |

## 결과

- 좋아지는 것: Draft 게이트 확인을 마스터가 아닌 스크립트가 하고 다시 돌릴 수 있다. project-flow가 원장 본문을 읽을 때 기댈 형식이 생긴다.
- 나빠지는 것: 게이트를 돌리려면 glab 인증과 네트워크가 있어야 한다(없으면 exit 2, 판정하지 않음). 원장 템플릿을 고칠 때 형식 번호와 project-flow를 함께 생각해야 한다.
- 다시 볼 조건: CI·에이전트 전용 자격 증명이 들어올 때(CP-9. 쓰기 자격 증명은 [ADR-011](ADR-011-project-plugin-agent-token.md)로 정함, 읽기는 이 ADR 그대로), project-flow가 형식 2를 읽기 시작할 때(CP-12).
