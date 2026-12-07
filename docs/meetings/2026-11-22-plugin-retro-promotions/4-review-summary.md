# 4단계 코드 리뷰 요약 회의록

- 참석: 리뷰어(Opus 5.5, 격리 호출) issue마다 회차별. 실행자(Sonnet 5.5, runner) head마다 verify·`ac_ids.py` 재실행. 구현자는 원장 일감 표 에이전트 칸.
- 기준: 명세 F-PL-03·05·06·10·12·13 "plugin-retro-promotions 개정" 절(docs `c2c19f2`, 4단계 보충 `184ce59`·`e56a85f`·`d3f7177`), 저장소 issue project#40·#41·#42
- 종료 사유: issue마다 최신 head에서 verify 0·`ac_ids.py` 0, 마지막 리뷰 회차 blocker·major 0
- 원문: 실행 폴더 `raw/4-project-<n>-reviewer-r<k>.md`(격리 확인: 묶음 밖 호출 0)
- 지적 수: blocker 1 · major 6 · minor 14
- 리뷰 대상 커밋: project#40 `335290f` → `14ad00f` → `f3e0e8d` → `806f382` / project#41 `4b89a6b` → `69e388a` / project#42 `000aedf` → `86c1593` → `8c03bb7`

## 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |
| --- | --- | --- | --- |
| 1 | #42 색 보존 테스트가 `python`(Pillow 없음)에서 skip (실행자 r1) | verify 명령을 `python3`로 → 사용자 | "verify를 python3로 (권장)" → docs `184ce59`, issue 셋 본문 |
| 2 | #41 판단 역할 목록 중복·멈춤 문구·워크스루 출력 형식·디자이너 분담 (minor 4, 리뷰어 r1) | 모두 반영, minor만이라 재확인 없음 | `69e388a` |
| 3 | #40 scenario_ctrl이 표 읽기·보이는 줄·글자 읽기를 따로 구현 (major, 리뷰어 r1) | 중복(I1) → `ac_ids.py` 함수를 씀 | `14ad00f` |
| 4 | #40 보호 경로 맞추기가 bundle.py와 pre_commit.py 두 곳 (major, 리뷰어 r1) | 중복 → pre_commit 한 곳, issue `paths`에 pre_commit.py 추가 | `14ad00f`, issue #40 본문 |
| 5 | #40 행 번호 정수 아님 처리가 설계에 없음 (minor, 리뷰어 r1) | 설계 보충 exit 2 | docs `184ce59`, `14ad00f` |
| 6 | #40 테스트 구분력 2곳·저장소 이름 두 곳 (minor, 리뷰어 r1) | 반영 | `14ad00f` |
| 7 | #40 자산 검사가 `allow_globs` 예외를 뒤쪽 부분 경로 전부에 맞춰 보호 PNG가 복사될 수 있음 (blocker, 리뷰어 r2) | 4번 고침이 만든 결함, 설계 10.3과 다름 → 자산은 allow 없이 | docs `d3f7177`, `f3e0e8d` |
| 8 | #40 `기대 결과` 표 구분 줄·`#` 열 없음이 exit 2 (minor, 리뷰어 r2) | 시나리오 형식상 맞음 → 설계 보충 | docs `d3f7177`, `f3e0e8d` |
| 9 | #40 `allow_globs` 형식 틀림을 말없이 무시 (minor, 리뷰어 r2) | 마스터 확정: 보호 쪽과 같이 메시지 내고 막음(막는 방향) | `f3e0e8d` |
| 10 | #40 공용 `protected_rule`에 여러 후보+allow 함정 경고 없음 (minor, 리뷰어 r3) | 설명 한 줄, minor만이라 재확인 없음 | `806f382` |
| 11 | #42 size_check가 cwd 기준으로 설정을 찾음 (major, 리뷰어 r1) | 설계 "하네스와 같은 찾기" 위반 → 대상 파일 폴더 기준 | docs `e56a85f`, `86c1593` |
| 12 | #42 설정 찾기·MB 환산이 하네스와 중복 (major, 리뷰어 r1) | `_config.py`를 불러 씀, issue `paths`에 `_config.py` 추가 | `86c1593`, issue #42 본문 |
| 13 | #42 잘못된 값·폴더 대상이 exit 0, 규칙·출력 섞임 (minor 3, 리뷰어 r1) | 설계 보충 exit 2, 순수 함수 분리 | docs `e56a85f`, `86c1593` |
| 14 | #42 MB 환산이 pre_commit.py:47에 남음 (리뷰어 r2, r1 #12 일부) | pre_commit.py는 #40 범위 → 둘 merge 뒤 한 줄 후속 | 실행 폴더 followups, 회고 후보 |
| 15 | #42 상대 경로 `project.config`·Python 3.11 미만 exit (minor 2, 리뷰어 r2) | 반영, minor만이라 재확인 없음 | `8c03bb7` |

## 관찰(다음 마일스톤 후보)

- 중복을 고치며 공용 함수로 모을 때 "보호 쪽은 넓게, 허용 쪽은 좁게" 같은 방향 차이가 사라져 blocker가 생김(7번). 공용화 리뷰 때 방향을 보는 항목 후보.
- 실행자 verify가 `__pycache__`를 남김(추적 변경 없음). `PYTHONDONTWRITEBYTECODE=1`을 verify 지시에 넣을지.
