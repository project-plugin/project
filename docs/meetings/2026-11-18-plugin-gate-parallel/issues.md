# 쟁점표: Plugin 승격 반영 — 기능 ID 검사, Draft 게이트 확인 스크립트, 병렬 규칙

1단계 원문: 실행 폴더 `raw/r1-tech-lead.md`, `raw/r1-qa.md`, `raw/r1-challenger.md`. 셋 다 실행됨. 반론자 격리 대조 밖 읽기 0.

## 입장 표

| 결정 질문 | 테크 리드 | QA | 반론자 |
| --- | --- | --- | --- |
| 1 스크립트 입력·자리 | `harness/checks/` 표준 라이브러리, 파일만 입력(GitLab 접속 없음). AC 검사 = verify 원출력 + 저장소 issue의 "테스트" AC. 게이트 = 마스터가 내려받은 원장 본문들 + MR head. 판정 표에 "MR별 판정 head" 표 필요 | `harness/checks/`, exit 0/1/2. AC 검사 = 저장소 issue AC 목록 + 기계가 읽는 테스트 결과, skip 제외, 단어 경계. 게이트 = **스크립트가 glab 읽기로 직접 받아 스냅숏·해시 저장 후 그 파일로 판정**. 판정 표에 MR 칸, SHA 40자 | 방향 수용. 범위(원장 전체 아님), "1건"의 뜻(skip), **마스터가 고른 파일이면 독립 확인 안 됨**, 원장↔MR 1:1 가정 깨짐 — major 4 |
| 2 병렬 규칙 | 원본은 milestone README 새 절. depends_on은 저장소 issue. paths 접두어 비교, 겹치면 쌓거나 차례로. 동시 구현 상한 2(추정). 쌓인 branch 4단계 diff 기준 `<depends_on head>..<head>`, 구현 MR도 merge commit | depends_on은 issue 고정 칸. paths glob 비교 + **4단계에서 실제 diff ⊂ paths 확인**. 상한 2. merge 뒤 기본 branch verify 기록 칸 | 선언 paths만으로는 막는 수단 없음(major), merge 뒤 실패 경로 없음(major), 초기값은 추정+재검토 조건, 공용 파일 처리 미정 |
| 3 쌓인 MR | 갈음 = 조상 관계 + depends_on + ② 게이트 통과 + 결정 문구. **결정은 2단계 계획 때 받아도 됨**(head 바뀌면 다시). ② 대상은 default_branch. 매 merge 뒤 verify, 마지막에 smoke. ①만 merge되고 ②가 7일 넘게 안 들어가거나 반려 상한이면 ① 6·7 다시 | 갈음 다섯 조건, **갈음 줄에 두 SHA 40자 + 날짜·문구 고정 형식**. merge commit, 매 merge 뒤 verify. **자손을 바로 merge하지 않으면 그 head에서 다시 판정** | 조상 관계만으로는 ① 단독 main 상태를 못 막음(major). **결정 문구는 SHA 둘과 묶여야**(major). 게이트는 MR→원장들 방향(major) |

## 쟁점

| # | 결정 질문 | 내용 | 관련 역할 | 종류 | 처리 |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | AC ID 검사 범위: 사용자 결정 문구는 "원장 AC ID마다"인데 세 멤버 모두 "그 저장소 issue의 증거 종류 '테스트' AC"로 좁혀야 한다고 봄(원장 전체면 구동 측정·QA 행, 다른 저장소 몫 때문에 거짓 실패) | 전원 | 가치(사용자 결정의 범위 확인) | 사용자 결정 |
| 2 | 1 | Draft 게이트 입력: 마스터가 내려받은 파일(TL) vs 스크립트가 glab 읽기로 직접 받아 스냅숏(QA). 반론자는 마스터가 고른 파일이면 독립 확인이 깨진다(major). 전제는 같음(같은 계정이라 원장 내용 자체는 어차피 마스터가 씀). 우선순위가 다름: 하네스에 네트워크·자격 증명을 두지 않는 단순함 vs 입력 독립성 | TL, QA, CH | 가치 | 사용자 결정 |
| 3 | 3 | 갈음 사용자 결정 받는 때: 2단계 계획 때 한 번(TL, 사람 개입 적음, SHA 없음) vs 게이트 때 두 SHA와 묶어서(QA·CH, head 바뀐 뒤 옛 결정 통과 막음) | TL, QA, CH | 가치 | 사용자 결정 |
| 4 | 3 | ①만 merge되고 ②가 안 들어간 상태: 7일·반려 상한이면 ① 6·7 다시(TL) vs 바로 merge 안 하면 다시 판정(QA) | TL, QA | 가치(기한) | 사용자 결정 |
| 5 | 1·3 | 판정 표가 행↔MR을 구분 못 함(TL·QA·CH major) | 전원 | 합의 | 원장 템플릿에 MR별 판정 head 표, SHA 40자, 면제 표 |
| 6 | 1 | AC 검사 실패 경로: skip·xfail 제외, 번호 경계, 빈 목록, 형식 오류 exit 2(QA·CH major) | 전원 | 합의 | 설계에 고정, harness/tests 사례 |
| 7 | 2 | 선언 paths와 실제 diff(CH·QA major) | 전원 | 합의 | 4단계에 실제 diff ⊂ paths 확인 |
| 8 | 2·3 | merge 뒤 기본 branch 검증 없음(전원 major) | 전원 | 합의 | 매 merge 뒤 verify(+AC 검사), 원장 기록 칸 |
| 9 | 2 | 쌓인 branch 4단계 diff 기준(TL major) | TL | 합의(이견 없음) | `<depends_on head>..<head>` |
| 10 | 2·3 | 구현 MR merge 방식 규칙 없음(TL major, QA·CH 미확인 3-A·#2) | 전원 | 사실 + 합의 | 확인됨(아래). 쌓인 아래 MR은 merge commit 규칙으로 둠 |
| 11 | 1 | verify 출력에 테스트 이름이 찍히나(전원 미확인) | 전원 | 사실 | 확인됨(아래). verify 요구 사항에 "테스트 이름별 결과" 추가 |

## 사실 확인

| 쟁점 # | 확인 방법 | 결과 | 출처 |
| --- | --- | --- | --- |
| 10 | `glab api projects/:id` (project-flow, project, doc) | 셋 다 `merge_method: merge`, `squash_option: default_off`, default_branch `dev` | 2026-11-18 조회 |
| 10 | `glab api projects/:id/merge_requests/6` (project-flow) | !6 target `dev`(① branch 아님) | 같음 |
| 11 | project-flow `verify.py` 40~41행 | `pytest -v`: "테스트마다 이름과 결과를 한 줄씩 낸다" | project-flow@bd5638a |

## 진행 메모

- 논리 쟁점 없음(이견은 모두 우선순위 차이 = 가치 쟁점) → 반박 라운드 없이 4단계 정리로 감. 이견 확인은 이견을 낸 멤버(TL, QA, CH)에게.
