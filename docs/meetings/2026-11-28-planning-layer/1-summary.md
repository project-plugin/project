# planning-layer 1단계 설계 리뷰 요약 회의록

- 대상: 계획 층 기능 F-PL-14~19, 계약 `contracts/plan.md`·`contracts/pm-link.md`(새), ADR-016, 영역 설계 CP-20~24
- 기준: 0단계 착수안 "응 컨펌!"(2026-11-28) + 계획 변경 L3 리포트([report](../2026-11-28-project-layer/report.md))
- 리뷰어: 반론자 Codex gpt-6.2-astra high(격리), 테크 리드 Fable 5.2 high, QA Opus 5.5, 인프라 Codex gpt-6.2-sol medium(직접 읽기). 작성자 Opus 5.5
- 원문: 실행 폴더 `.runs/planning-layer/raw/1-*-r{1..4}.md`, 응답표 `.runs/planning-layer/1-review-r{1..4}-responses.md`(저장소 밖)

## 회차

| 회차 | blocker·major | 처리 | 커밋 |
| --- | --- | --- | --- |
| r1 | b8·m21 | 모두 고침(G1~G25). 마스터 결정: 봇 토큰 항목이 없으면 Git 절차대로 사람 로그인, 있는데 못 꺼내면 멈춤 | 3302754 |
| r2 | b5·m9 | 모두 고침(H1~H15) | 1ccadfe |
| r3 | b3·m11, churn(시험 그룹 대조·실패 전달) | 상한 → 사용자 "한 번 더 고침 (Recommended)". 구조로 막음: 쓰기 래퍼 `gw`·`gpush`(대조 값 = 요청 값), 셸 함수 exit 전달, 과제 그룹은 개수만 | 8504529 |
| r4 | b1·m9(테크 리드 깨끗) | 사용자 "고치고 승인 요청 (Recommended)" — 마스터가 L1~L16 고치고 재확인 없이 종료. PM 연결 경쟁 창(C17)은 사용자 "감수 (Recommended)" | (이 커밋) |

## 바뀐 큰 결정 (리뷰에서)

- 공용 PM 원격 허용 키(`pm_allow_remote`) 삭제: 이번 마일스톤은 로컬 PM만, 리다이렉트·환경 프록시 안 따름
- `pm-link`는 기존 연결 행을 바꾸지 않는다(만들기만). 납품이 바뀐 워크 패키지는 사람이 서랍에서 고칠 것 목록
- 계획 파일: 초안 검사(`--draft`)와 확정 검사 구분, 지난 `history`·`dropped` 덧붙이기만, `split_version` 바꾸면 새 분리 기록
- 당긴 워크 패키지 기준 기간 = 원장 마지막 `워크 패키지 기간` 행(되돌림도 기록)
- `takeover`: 조건 6에 GitLab 날짜 같음, GitLab 읽기 실패 exit 3
- WBS: 빈 값 기대 셀은 주소 집합, 상태 낱말·신호등 글자는 틀 `[labels]`

## 남은 위험 (재확인 안 된 것)

- r4 수정(L1~L16)은 리뷰어 재확인을 받지 않았다(사용자 결정). QA 셸 조각은 작성자가 가짜 도구로 돌려 확인했고, 실제 plan.py·https 원격은 미확인 → 6·7단계 실행에서 확인
- PM 연결 경쟁 창: 감수, 운영 PM 반영 전 다시 봄
- T9(minor): 끝난 워크 패키지도 납품 마일스톤 대조를 받음 — 기록만
