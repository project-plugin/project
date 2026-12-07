# 1단계 설계 리뷰 요약 — plugin-init-layout (F-PL-26)

- 날짜: 2026-12-05 / 대상: `design/project-plugin/F-PL-26.md`, `F-PL-26-qa.md`, `adr/ADR-020-…`, README F-PL-26·CP-30·CP-31 행
- 리뷰어: QA(claude-opus-5-5, 직접 읽기), 테크 리드(claude-opus-5-5, 직접 읽기). 반론자 대신 — 깊음(QA 필수)·ADR(테크 리드 필수), 최대 2명
- QA 시나리오 작성: QA(claude-sonnet-5-5, 쓰기 도구), r0~r3
- 원문: 실행 폴더 `raw/`

| 회차 | QA | 테크 리드 |
| --- | --- | --- |
| r1 | blocker 2·major 12·minor 5 | blocker 1·major 6·minor 5 |
| r2 | major 2·minor 1 | minor 1 |
| r3 | major 1 | — (끝남) |
| r4 | minor 1 → 끝남 | — |

## 주요 지적과 처리 (모두 고침)

| 지적 | 처리 |
| --- | --- |
| Plugin 저장소가 쓰기 대상에 듦 (TL r1 blocker) | 쓰기 대상 = repos − Plugin, AC18(f) |
| 1·2회차 계획이 같아질 수 없음 (TL r1) | 셋팅 대상 파일 = 원격 기준 branch 트리에 없는 견본 같은 파일, 계획 번호는 기존 또는 `새로`, AC5 |
| 부분 실패 뒤 다시 돌리기 불가 (TL r1, QA r1) | 3.5 상태 표, AC10 b~d |
| hook 계정 ↔ init 계정 출처 다름 (TL r1, QA r1) | hook은 형식만, 계정 칸 비교 안 함 |
| 보호 403이면 다시 돌릴 때마다 계획 생김 (QA r1 blocker) | 보호 판정을 GET(계획 때)으로, AC10(f)·AC11 |
| `이전 값` 선행 측정 수단 없음 (QA r1 blocker) | 보고 파일 즉시 덧붙임 + 가짜 CLI `report_lines` |
| C1 세 곳 중복 (TL r1) | milestone/README 한 곳 |
| 기존 과제 이전 경로 없음 (TL r1) | 3.12, ADR 결과 |
| 경계 사례가 AC 밖 (QA r1) | AC1·2·3·7·8·11·12·14·15·18에 넣음, AC19 회귀 |

## 남긴 minor

- QA r4: AC19가 `approvals` 밖 도우미·모듈 수준 변경을 잡지 못함 — 4단계 리뷰어가 diff로 확인.
