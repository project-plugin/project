# 4단계 project#65 요약 회의록

- 참석: 리뷰어(claude-opus-5-5, 격리 호출, 실행됨) r1~r3, 실행자(claude-sonnet-5-5, verify) r1~r3
- 회차: r1~r3 / 기준: 설계@f28666b, issue project#65
- 종료 사유: 깨끗한 라운드 (r2 끝남, r3 작은 변경 재확인 끝남)
- 원문: 실행 폴더에서 정리됨
- 지적 수: blocker 0 · major 7 · minor 13 · nit 2 (r1 major 7·minor 6·nit 2, r2 minor 4·nit 1, r3 minor 1)
- 리뷰 대상 커밋: 68a0174 → e40b03a → ef8ebf0
- verify: r1 exit 1(검사 환경: 상위 docs 없음, ruff 캐시 없음), r2 exit 1(WSL에 soffice 없음, 기준선 같음, 사용자가 설치), r3 exit 0. AC ID 검사 r3 exit 0 (테스트 AC 18개)

## 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |
| --- | --- | --- | --- |
| 1 | `--check`가 `--approve`하고만 exit 2 (major, 리뷰어 r1) | 고침 (2절 "다른 쓰기 인자와 함께 쓰면 exit 2") | 714125d, AC18(d) |
| 2 | 문서 저장소 origin 없음일 때 origin 있는 대상의 사람 몫 줄 없음 (major, r1) | 고침 (3.1 "원격 쓰기 단계는 모두 사람 몫"), r2 minor로 HEAD 있는 저장소는 `첫 커밋` 뺌 | 714125d, ef8ebf0 |
| 3 | hook 연결 규칙·셋팅 branch 이름 중복 (major, r1) | 고침 (원칙 중복) | 714125d `common.hooks_connected`·`setup_branch` |
| 4 | git-workflow 호스트 명령 표가 3.1 일을 한 행으로 묶음 (major, r1) | 고침 (3.11 "일마다 한 줄") | e40b03a |
| 5 | 강제 장치 행이 STRUCTURE가 아니라 README (major, r1) | 반박 (STRUCTURE에 표 없음, I5가 README 강제 장치 표를 가리킴), 명세 문구 정정은 이 문서 MR | 리뷰어 r2 받아들임 |
| 6 | GitHub 빈 저장소 읽기 409 (major 미확인, r1) | 고침, r2에서 git data 읽기로 좁힘 (보호 GET 409는 `실패 보호`) | 714125d, ef8ebf0, 명세 3.3 정정은 이 문서 MR |
| 7 | milestone/README 사실 문장을 링크로 넘김 (major 미확인, r1) | 바꾸지 않음 (git-workflow 6절 표에 두 사실 있음) | 리뷰어 r2 받아들임 |
| 8 | minor·nit (줄인 문장 복원, 추가 줄 기록, AC9 gh 사례, STAGES 표, AC19 실행기, 문구) | 고침 또는 기록만 (줄 2개는 분량 예산으로 표가 같은 뜻을 가짐) | 714125d·e40b03a·ef8ebf0 |

## 버린 지적

| 지적 | 이유 |
| --- | --- |
| r3 minor: 보호 GET 409 사례가 AC8 테스트 안에 있음 | 동작 영향 없음, 구현자 판단으로 그대로 둠(기록만) |

## 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| 명세 정정: 강제 장치 표 위치(README), 3.3 GitHub 409, AC19 허용 목록(`EXPECTED_FILES`·`bare_origin`·`.gitattributes`), 3.7·3.8 추가 줄 | 마스터 | 이 문서 MR(doc#119) |
