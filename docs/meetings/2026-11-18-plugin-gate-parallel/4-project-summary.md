# 4 검수 project plugin-gate-parallel 요약 회의록

- 저장소 issue: project#27 (F-PL-03·04·05), branch `feature/27-kimsj`
- 구현자: implementer, Opus 5.5 medium (회차 1 `cb84eb5`, 리뷰 수정 1 `322dcba`)
- 실행자: runner, Sonnet 5.5 medium — verify(`uvx --offline ruff@0.17.5 check --no-cache harness tools && python -m unittest discover -s harness/tests -v`) 1회차 `cb84eb5` exit 0, 2회차 `322dcba` exit 0(33 테스트), `ac_ids.py` exit 0(테스트 AC 28개 모두 있음). 원장 doc#42 판정 표에 28행 통과(`322dcba`), 증거 댓글
- 리뷰어: reviewer, Opus 5.5, 격리 호출(밖 읽기 r1 0 · r2 0) — r1(`cb84eb5`) blocker 0 · major 0 · minor 7 · 설계 이의 2 → r2(`322dcba`, 새 컨텍스트) 고친 5건 해소, 새 지적 0 → 끝남
- 원문: 실행 폴더 `raw/4-reviewer-r1·r2`, `4-project-1·2-runner.md`(9단계에 정리)

## 결정

| # | 지적 (심각도, 회차) | 결정 | 처리 |
| --- | --- | --- | --- |
| 1 | 설계 이의 1: AC26이 최상위 import를 표준 라이브러리·`_config`로만 허용해 `draft_gate.py`가 `ac_ids`를 함수 안에서 불러옴 (r1) | 0단계로 돌아가지 않고 후속(9단계 회고) | 사용자 "후속으로 기록, 진행 (권장)" |
| 2 | 설계 이의 2: 고칠 줄 목록(F-PL-03 3.5·F-PL-04 3.1·F-PL-05 부록 A)이 AC가 요구하는 줄(2-ledger 1·8번, 3-5-build 4단계 2번, milestone-log 2절 표)을 다 못 담음 (r1) | 같음 | 사용자 같은 결정 |

minor: #1 자리표시자 정규식 한 곳으로, #4 실패 경로에도 입력 sha256 머리 줄, #5 AC13 원장 둘 사례 메시지 특정, #6 AC16 A2 받기 모드 사례, #7 받기 예외 메시지 — 사용자 "지금 고침 (권장)", r2 해소. #2는 설계 이의 1과 같음. #3(`--clone`은 이 MR 행이 `갈음`일 때만)은 1단계 읽기대로 두고 설계에 추가한 결정으로 기록.

## 설계에 추가한 결정 (구현자 보고)

공용 표 읽기·issue 표 규칙은 `ac_ids.py` 한 곳(draft_gate는 함수 안 import), 열 머리 `<열 이름> (<설명>)` 꼴도 같은 열, G8은 head 칸이 있을 때만, 유형 불일치는 판정 AC 0일 때만, `--clone`은 이 MR 행이 `갈음`일 때만, Playwright `[프로젝트]` 없어도 받음, 인자 오류 머리 줄은 각 플래그 첫 값, `README.md#병렬` 링크는 순수 삽입 자리. 원문 `3-project-27-report-1·2.md`.
