# 7 QA project plugin-gate-parallel 요약 회의록

- 대상: project!25, head `322dcba`(1회차) → `d2aa76c`(재QA). 원장 doc#42·43·44
- 실행: runner Sonnet 5.5 medium(시나리오), general-purpose(마스터 준비 M1~M5, GitLab GET만). 판정: qa 격리 호출 Opus 5.5(밖 읽기 0), 판정자 J1 Sonnet 5.5(밖 읽기 0)
- 원문: 실행 폴더 `7/`, `7b/`, `raw/7-qa-r1·r2`, `raw/7-J1`, `raw/1sup-reviewer-r1·r2`, `raw/4-reviewer-r3·r4`(9단계에 정리)

## 결정

| # | 지적 (심각도, 회차) | 결정 | 처리 |
| --- | --- | --- | --- |
| 1 | F-PL-03-AC11 실패: `ac_ids.py`가 프로젝트 칸 없는 Playwright 줄(`  ✓  54 f-pf-05.spec.ts:189:1 › …`)을 못 셈 (blocker, QA r1) | 설계 빈칸 → 1단계 보충 → 3단계 | 사용자 "설계 빈칸, 명세 먼저 (권장)". 명세 보충 `a262c90`, 리뷰 r1 major 2·minor 2 → `99e1498`, r2 해소·minor 1 → `44630a5`. 코드 `a94c104`·`3dccc7b` |
| 2 | F-PL-04-AC3 실패: glob 금지 문장이 `## 실행`이 아닌 `## 작업 범위` (minor, QA r1) | 구현 결함 → 3단계 | `a94c104`, 4단계 r3 minor(가리킴 말) → `d2aa76c` |
| 3 | 4단계 r3 설계 이의: AC3 "`## 실행`에"의 범위가 두 가지로 읽힘 | 후속(9단계) | 이번 MR 막지 않음 |
| 4 | QA r2: 26개 통과, 결함 0 | Draft 해제 | 손으로 게이트 확인 |

관찰(결함 아님, 9단계): 원래 issue 본문 입력 오류 사유가 1건만 찍힘(명세 3.1 "모두 출력"과 대조 필요), S12 awk `ev/null`, `S8-d.md` 덮어씀, 결과 줄 32≠Ran 33(stderr 끼어듦), `__pycache__` ignored 항목, 게이트 stdout `유형 -` 표시.
