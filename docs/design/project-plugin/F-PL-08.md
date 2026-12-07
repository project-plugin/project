# F-PL-08 통합 테스트 스킬

- 상태: `draft`
- 작성: 2026-11-20, kimsj (작성자: project-plugin 영역 담당, 마스터가 맡김) / 리뷰: (1단계 리뷰어)
- 영역 설계: [project Plugin 설계](README.md)
- 깊이: 얕음 (틀리면 바로 보임: 스킬이 불리는지, 결과 문서가 생기는지)
- 읽는 계약: 없음
- 변경 예상 지점: CP-15(추적표 통합 테스트 칸)
- ADR: 없음
- 근거: [L3 리포트](../../meetings/2026-11-20-plugin-docs-roles/report.md) 착수안 범위 ③, [요청서](../../briefs/2026-11-20-plugin-retro-m4-docs.md) R9

## 1. 목적

사용자가 개발을 다 마친 뒤 직접 불러 여러 영역을 함께 띄워 시험한다. 마일스톤은 지금처럼 단위 테스트(4단계)와 기능 단위 구동·QA(6·7단계)만 한다(R9 "이슈단위 혹은 마일스톤 단위로 끝날 때마다 통합 테스트를 할꺼잖아").

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 사용자 호출과 범위(말) | 대화 | 사용자 |
| 입력 | 대상 저장소·SHA, 요구사항 정의서, 띄우는 법 | Markdown, git | `[workspace] repos`, `[docs] design`/`deliverables/requirements.md`, 영역 `manual.md` |
| 출력 | 통합 테스트 결과 문서 | `[docs] design`/`deliverables/integration-tests.md` | 이 스킬만 고침 |

## 3. 동작

- 파일: `skills/integration-test/SKILL.md`. 머리에 `disable-model-invocation: true`(Claude Code가 스스로 부르지 않게. `추정`: Claude Code 스킬 머리 키. 3단계 구현자가 툴 문서로 확인하고, 없으면 설명 문구 "사용자가 직접 부를 때만"만 둔다 — 지시문). 설명에 "사용자가 개발을 다 마친 뒤 직접 부를 때만 쓴다. 마일스톤 안에서 부르지 않는다".
- 마일스톤·issue 단계 파일, `skills/milestone/SKILL.md`, 에이전트 파일은 이 스킬을 부르지 않는다(AC1로 잼).
- 진행: 범위 확인 → 시나리오 작성(요구사항 ID를 다룸) → 실행자([runner](../../../agents/runner.md))가 띄우고 돌림 → 판정 → 결과 문서에 실행 한 절 더함.
- **판정 규칙은 7단계 QA와 같다:** 시나리오마다 증거 위치(출력·스크린샷·재현 명령·SHA) 없으면 `미확인`. "없음" 관찰은 양성 대조 기록이 있어야 한다([6-7-verify.md](../../../milestone/stages/6-7-verify.md#7-qa) "없음" 관찰). 코드를 읽어 판정하지 않는다.
- **결과 문서:** 실행마다 절 하나 `## <YYYY-MM-DD> <범위 한 줄>`. 머리에 환경 표(저장소 · SHA 40자 · 띄운 방식), 그 아래 시나리오 표 `시나리오 ID (IT-<n>) / 다루는 요구사항 ID / 절차 / 기대 / 관찰 / 증거 위치 / 판정 (통과 / 실패 / 미확인)`. 단위 테스트(`unit-tests.md`)와 섞지 않는다. 결과 문서는 문서 issue·MR로 올린다([Git 절차](../../../rules/git-workflow.md)).
- **마일스톤 기록:** `milestone-log.md` 8절에 `통합 테스트: 미실시 / <결과 문서 절 링크>` 줄. `미실시`는 통과가 아니다. 마일스톤 닫는 조건에 넣지 않는다.
- README 스킬 표에 한 행.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 마일스톤 진행 중 사용자가 부름 | 진행 중 마일스톤 MR은 대상에서 빼고 merge된 SHA만 쓴다고 알린 뒤 진행 |
| 띄우지 못한 영역 | 그 시나리오 `미확인` |
| 결함 발견 | 결과 표에 적고 원인 저장소 bugfix issue는 사용자에게 물은 뒤 만든다 |

## 5. 완료 조건 (원본)

grep은 최종 head project 저장소. "0" 기대는 각 행의 양성 대조로 잰다.

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-08-AC1` | 마일스톤에서 부르지 않음 | `git grep -nE 'skills/integration-test\|/(project:)?integration-test([^s]\|$)' -- milestone/ agents/ skills/milestone/ skills/council/ skills/brief/` → 0줄(`integration-tests.md` 결과 문서 이름은 걸리지 않음) | QA 시나리오 | grep. 양성 대조: 저장소 밖 파일 두 줄 `/project:integration-test 불러`·`skills/integration-test/SKILL.md` → 2, `integration-tests.md` 한 줄 → 0 |
| `F-PL-08-AC2` | 사용자 호출만 | `skills/integration-test/SKILL.md` 머리에 `name: integration-test` 1, 설명에 `직접 부를 때만` 1. `disable-model-invocation: true` 1 또는 구현 보고 "설계에 추가한 결정"에 확인 결과 | QA 시나리오 | grep |
| `F-PL-08-AC3` | 판정 규칙·결과 문서 | SKILL.md에 `integration-tests.md` 1, `미확인` 1, `양성` 1, `unit-tests.md` 1(섞지 않음 문장), `IT-` 1 | QA 시나리오 | grep |
| `F-PL-08-AC4` | 기록 칸 | `milestone-log.md`에 `통합 테스트: 미실시` 1. 루트 `README.md` 스킬 표에 `integration-test` 1 | QA 시나리오 | grep |

## 6. QA 시나리오

QA 시나리오: [F-PL-08-qa.md](F-PL-08-qa.md).

## 7. 설계 미정

없음.

## 8. 작성자가 정한 것

- 스킬 이름 `integration-test`, 결과 문서 `design/deliverables/integration-tests.md`(과제 단위, 두 부류 밖), 시나리오 ID `IT-<n>`.
- `disable-model-invocation`이 없으면 설명 문구만(지시문).
- 기록 8절 줄, 닫는 조건에 넣지 않음.
