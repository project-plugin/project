# 1 설계 리뷰 요약 회의록

- 참석: 반론자(Opus 5.5, 격리 호출, 4회 모두 실행됨·묶음 밖 읽기 0), QA(r1 Opus 5.5, r2~r4 Sonnet 5.5, 직접 읽기, 모두 실행됨)
- 회차: r1~r4 / 기준: 착수안 컨펌 2026-11-19(네 선택지 권장안), 1단계 안 사용자 결정 넷(아래)
- 종료 사유: r4 깨끗한 라운드(blocker·major 0, `미확인` 0 — r4 반론자 미확인 둘은 마스터 확인으로 닫음). 수정 3회: 상한 2회를 넘어 사용자 "예외로 3회째 고침 (권장)", r4는 사용자 "고친 곳만 재확인 (권장)"
- 원문: 실행 폴더 `raw/1-challenger-r1~r4.md`, `raw/1-qa-r1~r4.md`, 시나리오 작성 `raw/1-qa-scenario-r1·r2.md`
- 지적 수: r1 blocker 0 · major 15 · minor 9(반 10·QA 5 major) → r2 major 1(반 N2) · minor 8 → r3 major 1(반 C1) · minor 2 → r4 major 0 · minor 1(D1)
- 리뷰 대상 커밋: 59bb600(r1) → 5345fca·e17311b(r2) → 517ef84·8281926(r3) → 2b3bea0(r4) / 마지막 1dc560f(D1 문구)

## 결정

| # | 쟁점 (심각도, 회차) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | 준비 주체: 실행자는 원격에 닿지 않음 (major, 반 r1 #2) | 마스터 몫 = GitLab 쓰기 + 원격 받기(clone·fetch·패키지 캐시), 로컬 worktree는 실행자 | 사용자 "마스터는 원격 받기도 (권장)", F-PL-06 3.6 |
| 2 | 이 마일스톤 자기 적용 (major, 반 r1 #8) | 7단계 판정 뒤 새 규칙으로 전환, AC11 | 사용자 "7단계 판정 뒤 전환 (권장)", 4절 |
| 3 | 결정과 다른 점: 일부 merge·squash면 merge commit SHA, 강제 장치 행은 첫 위반 때, 반 r1 #10 전제 틀림 | 그대로 | 사용자 "셋 다 그대로 승인 (권장)", 7절 |
| 4 | ac_ids "모두 출력" 범위 (major, QA r1 #3) | 빠진 열은 한 줄에 모두, 입력 오류면 판정 안 함, draft_gate.py 파일 안 바꿈 | 사용자 "빠진 열은 한 줄에 모두 (권장)", F-PL-03 3.1·AC35 |
| 5 | 부록 A 행을 재는 AC 없음 (major, QA r1 #1·반 #3) | AC10(모든 행 + 출처 grep 재대조) | 고침 |
| 6 | 여러 MR 덮을 때·head 묶음 (major·minor, 반 r1 #1·r2 N1) | 남은 MR 모두 7단계 뒤 한 번, 묶음은 MR마다 | 고침 |
| 7 | 일부 merge 순서 줄·squash 행·갱신함/안 함 때 (major, QA #2·#5, 반 #4) | 3.4 ①②③, squash 행, 기록 7절 끝 | 고침 |
| 8 | merge 전 넘김 시 먼저 통과한 MR이 묶임 (major, 반 r2 N2) | 뺀 MR은 산출물·순서 줄에서 빼고 남은 MR로 | 고침 |
| 9 | 쌓인 아래 MR 갈음 head에 뺀 MR 코드 (major, 반 r3 C1) | 자기 head로 7단계 재판정, 행은 관계 `같음` | 고침(3회째, 사용자 승인) |
| 10 | 출처 기준이 격리 리뷰어에 안 닿음·과제 데이터 규칙 (major, 반 r1 #6·#7) | isolation 1단계 행·qa.md에 더함, 과제 데이터 규칙 먼저 | 고침 |

minor: diff 실패 exit 처리, AC26 허용 목록·양성 대조, AC35 입력 바이트, `## 병렬` 2,000자, 시나리오 셈법·BSD grep·Q6·Q7, 0 기대 예외 둘 표시 — 모두 고침. r4 반론자 D1(갈음 줄 지운 뒤 Draft 게이트 조건 3): `draft_gate.py` 412~426행이 MR별 표 `관계` 칸으로 가르는 것을 확인해 3.1에 "관계 `같음`"을 적음.

## 알려진 빈칸 (r4 반론자 후보, 이번에 막지 않음)

사용자 지적(2026-11-19 "근데 지금 각 단계마다 조건이 너무 늘어나고 있는데.. 원래 이렇게 설계되는거야? 플러그인이?")에 따라 드문 경우는 문장으로 막지 않고 적어 둔다: 재판정 때 구동 측정 AC도 다시 재는지, 원장 head 칸 덧붙임/바꿈 차이, Draft 해제 뒤 넘김의 갈래, 첫 문서 MR merge가 "merge됨"에 드는지, 아래 MR이 넘김되고 위 MR이 남는 반대 경우. 조건이 늘어나는 구조는 회고 승격 후보로 올린다. 사용자 결정(2026-11-19 "지금부터 운영으로 써 봄 (권장)"): 규칙 파일은 그대로 두고 남은 단계와 project-flow M4를 **사람 개입 운영**(지적은 사용자가 골라 고침, 고친 곳만 재확인, 상한이면 바로 사람, 단계 경계 짧은 확인)으로 돌린 뒤 M4 측정과 함께 플러그인에 넣을지 정한다.

## 2단계 요약

| 일감 | 저장소 issue | AC | CP | 설계@SHA | verify | 복잡도 상한 | 바꿀 경로 | 에이전트·모델 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 규칙 문장 (F-PL-06) | project#29 (본문을 지시서로 고침, 라벨 `docs`·`F-PL-06`) | F-PL-06-AC1~AC10, F-PL-04-AC3(재판정) | CP-13·CP-6·CP-4 | doc@1dc560f | `uvx --offline ruff@0.17.5 check --no-cache harness tools && python -m unittest discover -s harness/tests -v` | C901 ≤ 10(ruff.toml) | F-PL-06 부록 A의 project 파일 | implementer Opus 5.5 |
| ac_ids 입력 오류·import (F-PL-03) | project#28 (본문을 지시서로 고침, 라벨 `bugfix`·`F-PL-03`) | F-PL-03-AC26·AC35 | CP-7 | doc@1dc560f | 같음 | 같음 | `harness/checks/ac_ids.py`, `harness/tests/test_ac_ids.py` | implementer Sonnet 5.5 |

- depends_on 없음(경로 안 겹침), 동시 구현. #28-1은 첫 문서 MR(docs `project.toml`), #28-2는 안 고침.
- 계약: 없음(저장소 하나). merge 순서: `doc#46 첫 문서 MR → project#29·#28 MR(순서 무관) → 두 번째 문서 MR → 세 번째 문서 MR`.
- AC11은 마스터 구동 측정(7단계 뒤 전환).
