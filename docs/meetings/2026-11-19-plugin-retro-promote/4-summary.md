# 4 검수 요약 회의록

- 참석: 리뷰어(격리 호출). project#28 r1 Sonnet 5.5, project#29 r1 Opus 5.5·r2 Sonnet 5.5(작은 변경). 실행자 Sonnet 5.5. 모두 실행됨, 묶음 밖 읽기 0
- 운영: 사람 개입 운영(사용자 2026-11-19 "지금부터 운영으로 써 봄 (권장)") — minor는 사용자가 골라 고침, 재확인은 고친 곳만
- 원문: 실행 폴더 `raw/4-reviewer-28-r1.md`, `raw/4-reviewer-29-r1·r2.md`, `raw/4-runner-28-r1.md`, `raw/4-runner-29-r1·r2.md`

## project#28 (bugfix/28-kimsj, head 133c989)

- 실행자: `verify` exit 0(34개), AC ID 검사 exit 0(F-PL-03-AC26·AC35 통과)
- 리뷰 r1: 지적 없음 → 깨끗한 라운드, 끝남. MR project!26(Draft)

## project#29 (docs/29-kimsj, head 71ed1e2 → 249d932)

- 실행자 r1·r2: `verify` exit 0(33개), AC ID 검사 exit 0(해당 없음)
- 리뷰 r1: blocker·major 0, minor 4

| # | 지적 | 결정 | 처리 |
| --- | --- | --- | --- |
| 1 | 8-9-close 28·30행 "8단계"가 새 규칙과 어긋남, 부록 A 밖 | 고침 | 명세 부록 A에 행 추가(doc 3ae302e, 설계@SHA 갱신), 249d932 |
| 2 | minutes.md "그 branch" 모호 | 고침 | 249d932 |
| 3 | 기록 템플릿 8절 인수인계서 갱신함/안 함 줄 | 알려진 빈칸 | - |
| 4 | qa.md "리뷰어면" 조건(명세에 없음) | 고침 | 249d932 |

- 사용자 결정: "1·2·3 고침, 4는 빈칸 (권장)"
- 리뷰 r2(작은 변경: 맞음, 3파일 8줄): #1·#2·#4 해소, 새 지적 없음 → 끝남. MR project!27(Draft)
- 구현자가 넘긴 점: 부록 A 출처 grep에 걸리지만 목록에 없는 기존 줄 21개(이름만 쓰는 줄) — 7단계 QA S10이 원문으로 판정
