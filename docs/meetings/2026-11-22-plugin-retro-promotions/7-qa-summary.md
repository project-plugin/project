# 6~7단계 QA·영역 산출물 요약 회의록

- 참석: 실행자(Sonnet 5.5, runner) head마다 셋. QA 판정(Opus 5.5, 격리 호출) 셋(F-PL-03·06 / F-PL-05·10·12 / F-PL-13). 영역 산출물 작성(Sonnet 5.5). 영역 산출물 반론자(Opus 5.5, 격리 호출). 운영자 절 띄움 실행자(Sonnet 5.5).
- 회차: QA r1 / 산출물 리뷰 r1 / 기준: 시나리오 F-PL-{03,05,06,10,12,13}-qa-retro.md(docs `d3f7177`), 원장 doc#67 AC 판정 표
- 종료 사유: QA r1 결함 0, AC 23개 통과. 산출물 리뷰 minor만이라 반영 뒤 재확인 없음
- 원문: 실행 폴더 `raw/7-qa-{a,b,c}-r1.md`, `raw/7-deliv-challenger-r1.md`(격리 확인: 묶음 밖 호출 0)
- 지적 수: QA 결함 0 · 산출물 minor 10 · 운영자 절 막힌 곳 6
- 판정 head: project!35 `806f382`, !36 `69e388a`, !37 `8c03bb7`(AC마다 그 AC를 맡은 MR head)

## 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |
| --- | --- | --- | --- |
| 1 | 판정 head를 합친 commit이 아니라 MR head마다 (마스터) | Draft 게이트 조건 3(판정 head = MR head) | 원장 MR별 판정 head 셋 `같음` |
| 2 | 구동 측정 AC 0건 (6단계 점검표) | Plugin, 설정 값 없음, PC 로컬 | 원장 구동 방법 줄 |
| 3 | 실행자 zsh 첫 시도가 경로 글자를 바꿈 (실행자 r1) | bash로 다시 돌림, 첫 시도는 `.try1`(일부는 다른 이름으로 남음) | 판정은 다시 돌린 파일로 |
| 4 | #42 issue 사본 출처 (QA r1 확인할 것) | sha256과 GitLab 본문 대조 같음 | 판정 그대로 |
| 5 | 원장에 `merge 뒤 검증`·`반려 이력` 절 빠짐, head 칸 backtick (trace.py 입력 오류) | 템플릿대로 더하고 head 칸은 40자만 | 원장 doc#67 |
| 6 | verify 원출력 파일 이름이 trace.py 형식과 다름 | 같은 내용을 `4-project-<n>-<sha7>.verify.log` 이름으로 복사 | unit-tests 출처 표 |
| 7 | 산출물 minor 10 (반론자 r1): 워크스루 역할 표현, GitLab 주체 확인 위치, `--issue-only` 해당 없음 조건, `--asset` 확장자, Python 3.11, pre-commit 같은 식 표현, issue만 검사 의무, #41 출처 행, 강제 장치 14행, scenario_ctrl exit 2 사유 | 모두 반영, minor만이라 재확인 없음 | doc `90f337d` |
| 8 | 운영자 절 막힌 곳 6 (실행자): 설정 찾기 기준, 시나리오 표 형식, issue 증거 칸 값, size_check exit, 시안 도구 준비, `--asset` 이름 겹침 | 짧은 설명 + 원본 링크로 보충 | doc `90f337d` |

## 산출물 갱신함 / 안 함

- architecture·programs·manual·unit-tests: 갱신함(doc `5b5fe87`, `90f337d`)
- handoff.md: 갱신함(2절 Plugin 행·3절 개정 목록, 흐름은 바뀌지 않음)
- screens: 안 함 — 화면 없는 영역(해당 없음), 이번 diff에 이 영역 화면 없음
- database: 안 함 — DB 없음, 이번 diff에 DB 변경 없음

## 관찰(다음 마일스톤 후보)

- QA 시나리오 F-PL-12 문장 나누기가 `user.toml`을 가름(QA r1 참고). `$NM` 정의 방식이 시나리오 글과 다름. F-PL-13 시나리오에 `shrink.py` 존재 행 없음.
- verify 결과 줄 89 vs AC ID 검사 결과 줄 88(원인 미확인, 판정 영향 없음).
- MB 환산이 `_config.max_file_bytes`와 `pre_commit.py` 두 곳(merge 뒤 한 줄 후속).
