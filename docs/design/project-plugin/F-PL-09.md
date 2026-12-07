# F-PL-09 0단계 입력 brief 선행

- 상태: `draft`
- 작성: 2026-11-20, kimsj (작성자: project-plugin 영역 담당, 마스터가 맡김) / 리뷰: (1단계 리뷰어)
- 영역 설계: [project Plugin 설계](README.md)
- 깊이: 얕음
- 읽는 계약: 없음
- 변경 예상 지점: 없음
- ADR: 없음
- 알려진 빈칸: 경계 사례(4절)는 QA 시나리오에서 다룬다.
- 근거: [L3 리포트](../../meetings/2026-11-20-plugin-docs-roles/report.md) 착수안 범위 ⑤, [0단계 요약](../../meetings/2026-11-20-plugin-docs-roles/0-summary.md) 쟁점 13, [요청서](../../briefs/2026-11-20-plugin-retro-m4-docs.md) R14

## 1. 목적

사용자가 대충 말해도 0단계 ① 전에 요청서로 정규화한다(R14 "내가 대충 말해도 안건 넘기기전 brief 스킬 불러서 한번 정규화").

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | milestone 스킬 인자 | 글 또는 파일 경로 | 사용자 |
| 출력 | 요청서 파일 → 0단계 ①의 안건 | `[docs] briefs`/`<YYYY-MM-DD>-<slug>.md` | brief 스킬 |

## 3. 동작

**요청서 판정(기계 기준):** 인자가 ① 있는 파일의 경로이고 ② 그 파일이 `[docs] briefs` 아래에 있고 ③ 첫 비어 있지 않은 줄이 `# 설계 요청서: `로 시작하면 요청서다(brief [template.md](../../../skills/brief/template.md) 머리 줄). 셋 중 하나라도 아니면 요청서가 아니다.

```mermaid
flowchart TD
  A[milestone 인자] --> B{이어서 키?}
  B -->|예| R[이어받기, 이 기능 밖]
  B -->|아니오| C{요청서 판정}
  C -->|요청서| D[0단계 ①]
  C -->|아님| E{긴급?}
  E -->|예| D
  E -->|아니오| F[brief 1~5: 초안 보여 주고 확인]
  F --> G[저장] --> D
```

- 제외: `이어서 <slug>`, 긴급([단계 고르기](../../../council/README.md#단계-고르기), 사용자가 운영 장애라고 말함). L0은 마일스톤을 쓰지 않으므로 해당 없음.
- brief를 milestone에서 부르면 진행 5(초안 확인)를 건너뛰지 않는다. 사용자가 고친 점은 "고친 이력"에. 저장 뒤 진행 7(안내) 대신 저장한 경로를 0단계 ①에 안건으로 넘긴다(진행 7 문장: "milestone이 불렀으면 저장한 경로를 0단계 ①에 넘긴다"). 사용자 확인 문구를 기록 0절 "안건" 줄에 적는다.
- 고칠 곳: `milestone/stages/0-intake.md` ① 앞 한 줄, `skills/milestone/SKILL.md` "들어갈 때"에 한 단계, `skills/brief/SKILL.md` 진행 7에 "milestone이 불렀으면 경로를 넘김" 한 줄, 루트 `README.md` 스킬 표 brief 행.
- brief 제안(P)은 지금처럼 "사용자가 만들어 온 안"으로 치지 않는다(단계 판단 L2 근거 아님).

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 경로가 briefs 밖의 요청서 모양 파일 | 요청서 아님 → brief로 옮겨 정규화(원문은 그 파일) |
| 사용자가 brief를 거부("그냥 진행") | 진행하지 않고 다시 묻지 않음: 원문을 안건으로 받고 기록 0절에 사용자 문구 |
| brief 저장 이름이 이미 있음 | brief 규칙대로 묻는다 |

## 5. 완료 조건 (원본)

grep은 최종 head project 저장소 `git grep -n -F '<글자>' -- <파일>`. "0" 기대는 `ce30217`에서 1 이상(대조).

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-09-AC1` | 0단계 문장 | `0-intake.md`에 `# 설계 요청서: ` 1, `brief` 1, `이어서` 1, `긴급` 1 | QA 시나리오 | grep |
| `F-PL-09-AC2` | milestone 스킬 | `skills/milestone/SKILL.md`에 `brief` 1, `# 설계 요청서: ` 1. `wc -m` ≤ 3,500(공통 `milestone/README.md` "분량 예산" 절의 `skills/milestone/SKILL.md` 값) | QA 시나리오 | grep, `wc -m` |
| `F-PL-09-AC3` | brief 스킬 | `skills/brief/SKILL.md`에서 `grep -nE '^7\. ' \| grep -cF 'milestone'` → 1(진행 7 줄에 milestone 호출 문장). `grep -cF '경로를 0단계'` → 1 | QA 시나리오 | `grep -nE` + 파이프 두 단계 |
| `F-PL-09-AC4` | README 스킬 표 | 루트 `README.md` brief 행에 `0단계` 1. 옛 글자 `마일스톤에는 사용자가 직접 넘긴다` 0(대조) | QA 시나리오 | grep |

## 6. QA 시나리오

QA 시나리오: [F-PL-09-qa.md](F-PL-09-qa.md).

## 7. 설계 미정

없음.

## 8. 작성자가 정한 것

- 판정 기준 셋(경로 있음·briefs 아래·머리 줄), 긴급 제외, brief 거부 시 원문으로 진행.
