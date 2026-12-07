# L2 검증 안건서: Plugin 새 과제 초기 셋팅 설계 요청서

- 날짜: 2026-12-01
- 관련 워크 패키지: `plugin-init`(가칭, 0단계)
- 단계: L2 검증 — 사용자가 요구(R1~R5)를 정한 요청서이고 2026-12-01 "이대로 진행 (Recommended)"으로 초안을 확인함. 새 스킬·견본(구성 요소 신설)이 "새로 정할 것"이라 반론자 포함. 요청서 5절 제안(P)은 작성 에이전트 의견이라 사용자 안이 아님
- 범위 사용자 결정: "init만 (Recommended)" — follow-up project#54와 plugin-0-9-0 회고 후보는 뺌, `plugin.json` 버전 표기만 같이

## 검증 대상

`docs/briefs/2026-12-01-plugin-init.md` (미커밋)

## 확인할 질문

1. 요청서 3~4절 "현재 상황"의 사실이 원본(Plugin README "새 과제에 붙이기", `harness/install.py`, `templates/`, 과제 docs의 지시·git 문서)과 맞는가? 빠졌거나 틀린 사실이 있는가?
2. 요구 R1~R5를 만족하려 할 때 기존 규칙(작업 헌법 원칙 6 3문, `rules/git-workflow.md`가 규칙 본문의 원본, Plugin 폴더에 과제 고유 값 금지, GitLab 쓰기·사람 계정)과 부딪히는 결함이나 요청서가 놓친 위험이 있는가?
3. 7절 "정할 것"에 빠진 결정이나, 답하기 어렵게 적힌 질문이 있는가?

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 요청서 | `docs/briefs/2026-12-01-plugin-init.md` | 둘 다 |
| Plugin README (새 과제에 붙이기 절) | `project/README.md` | 둘 다 |
| 설치 스크립트 | `project/harness/install.py` | 둘 다 |
| 견본 | `project/templates/` | 둘 다 |
| Git 작업 절차 | `project/rules/git-workflow.md` | 둘 다 |
| 작업 헌법·구조 | `project/AGENTS.md`, `project/STRUCTURE.md` | 둘 다 |
| 과제 예시 | `docs/CLAUDE.md`, `docs/AGENTS.md`, `docs/SITEMAP.md`, `docs/operations/git-workflow.md`, `docs/operations/git-identity.md`, `docs/project.toml` | 둘 다 |
| 과제 제약사항 | `docs/constraints/project-constraints.md` | 반론자 |

## 단계와 구성

- 예상 비용: 호출 2회(+재시도 1회 여유)

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2 상시, 격리 호출 | Codex gpt-6.2-astra high |
| 테크 리드 | 스킬·견본·harness를 어디에 붙이는지(구조·확장 지점) | Claude Fable 5.2 high, 직접 읽기 |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| 기획 | 요구는 사용자가 정함, 사용 흐름은 1단계 설계 리뷰에서 |
| QA | 화면 없음, 검증 방법은 1단계 QA 시나리오 리뷰에서 |
| 도메인·데이터·AI·FE·BE·인프라 | Plugin 작업 방식 안건이라 해당 없음 |
