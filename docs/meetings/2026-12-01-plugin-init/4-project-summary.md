# plugin-init 4단계 코드 리뷰 요약 회의록 (project)

- 기준: 설계@74c5f6f, 저장소 issue project#55·#56
- 리뷰어: Fable 5.2(격리 묶음, reviewer). 실행자: Sonnet 5.5(sandbox 밖 verify·AC ID 검사)
- 원문: 실행 폴더 `.runs/plugin-init/s4/raw/4-project55-review-r*.md`(저장소 밖)

## project#55 (F-PL-25)

| 회차 | head | verify / AC ID 검사 | 리뷰 | 처리 |
| --- | --- | --- | --- | --- |
| r1 | 62e6ac0 | exit 0(시험 221) / exit 0 | major 1·minor 2 | major·minor #3 고침, minor #2 기록만 |
| r2 | c33fcd9 | exit 0(시험 222) / exit 0 | 이전 #1·#3 해소, #2 남음(minor), 새 minor 1 | 깨끗한 라운드 → `끝남` |

### 결정 표

| 지적 | 심각도 | 요지 | 응답 | 커밋 | 결론 |
| --- | --- | --- | --- | --- | --- |
| r1 #1 | major | 기존 `core.hooksPath`를 유효 값(전역 포함)으로 읽어 로컬에 복원 — 전역 값이 로컬로 옮겨짐 | 고침(로컬만 읽음, 시험 `test_f_pl_25_ac2_global_value_not_copied_to_local`) | c33fcd9 | r2 해소 |

minor: r1 #2 `core.precomposeunicode=false`(기존 값을 바이트 그대로 복원하려는 구현 결정) — 기록만. r1 #3 root면 AC1 시험 건너뜀 — 고침. r2 새 #1 `os.getuid()`는 Windows에 없음 — 기록만(`[verify] project`는 macOS에서만 돎).

## project#56 (F-PL-24)

쌓인 branch: project#55 head c33fcd9를 merge(215d377)한 뒤 리뷰 diff는 `c33fcd9..`.

| 회차 | head | verify / AC ID / stage_read | 리뷰 | 처리 |
| --- | --- | --- | --- | --- |
| r1 | 215d377 | exit 0(시험 248) / exit 0(AC 16) / exit 0 | major 1·minor 7 | major·minor #2·#5·#6·#8 고침, #3 시험만, #4·#7 기록만 |
| r2 | 2b5a40e | exit 0(시험 250) / exit 0(AC 16) / exit 0 | 이전 해소 6·남음 1(#7)·새 형태 1(#4, minor), 새 minor 3 | 깨끗한 라운드 → `끝남` |

### 결정 표

| 지적 | 심각도 | 요지 | 응답 | 커밋 | 결론 |
| --- | --- | --- | --- | --- | --- |
| r1 #1 | major | 작업 지도 기본 경로·구현 저장소 판정이 검증·쓰기·CI 안내에 중복 | 고침(`sitemap_path()`, `implementation_repos()`) | 2b5a40e | r2 해소 |

minor 기록: r1 #2 채운 `<사람이 채움>` 절의 하위 heading은 그 절 본문(명세 2.2 우선, 3.3 문구는 산출물 단계에서 맞춤 — r2 N1). r1 #3 origin 원격 경로 우선(설계에 추가한 결정, 시험 더함; scp 꼴·다른 호스트 갈래 시험 없음 — r2 N3). r1 #4·r2 #4 설계 밖 실패 줄·시작 못 함 조건(모두 닫히는 쪽) — MR "설계에 추가한 결정"에 적음. r1 #7 시험 위치는 issue대로 `harness/tests/`, 명세 3.2·AC15 문구는 산출물 단계에서 고침. r1 #8 glab 환경에서 토큰 변수 셋 제거. r2 N2 견본에 채울 자리 뒤 더 깊은 heading 없음(마스터 grep 확인) — 해당 없음.

## 7단계 전 QA 시나리오 고침(두 번째 문서 MR)

1단계 r4 반론자 #48~#57을 고친 뒤 QA 재확인 3회: r1 이전 9건 해소·새 blocker Q1(붙임 표기 쓰기 통과)·minor Q2 → r2 Q2 해소, Q1 새 형태(N1 묶음 표기, blocker)·N2 minor → 수정 상한을 넘겨 사용자 결정(2026-12-01 "허용 목록으로 3회째 수정", 분량 17,000자 예외) → r3 N1·N2 해소, minor M1(`--field`=`-F` 허용) 마스터 고침(쓰기 꼴 `-f`만, 9번째 대조 기대 97).
