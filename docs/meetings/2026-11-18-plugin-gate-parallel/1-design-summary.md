# 1 설계 리뷰 plugin-gate-parallel 요약 회의록

- 작성자: 설계 작성(Opus 5.5, 명세·ADR), QA 시나리오 작성(Opus 5.5)
- 리뷰어: 반론자(Opus 5.5, 격리 호출, 밖 읽기 r1 0 · r2 0 · r3 0 · r4 0), QA(Opus 5.5, 직접 읽기)
- 회차: r1(a1a608f) → 고침 1 → r2(a61730e) → 고침 2 → r3(6606608) → 고침 3(상한 예외) → r4(8925536) → 고침 4(상한 예외) → r5(d7f67d1, QA만)
- 리뷰 대상: `design/project-plugin/` F-PL-03·04·05 명세와 QA 시나리오, README(CP-7~12), `adr/ADR-008`
- 기준: [report.md](report.md), [report-ledger.md](report-ledger.md), 기록 0절 착수안 r2와 사용자 결정
- 원문: 실행 폴더 `raw/1-*`(9단계에 정리)
- 지적 수(지적 단위, 역할별로 셈, 재확인의 같은 지적은 한 번): blocker 0 · major 27 · minor 다수 · `설계 이의` 0
- 마스터 결함: r2 재확인을 r1 리뷰어를 이어서 불렀고 반론자 묶음에 응답 표를 넣음(review.md "재확인": 새 컨텍스트, 지적만). r2는 참고로만 쓰고 r3부터 새 컨텍스트·지적만으로 재확인

## 결정

| # | 지적 (심각도, 역할 회차) | 결정 | 처리 |
| --- | --- | --- | --- |
| 1 | F-PL-05-qa S4 ⓒ 기대값 미정 (major, 반론자 r1 #1) | exit 2(유형 불일치), ⓓ exit 1 | 고침 1, r2·r3·r4 해소 |
| 2 | 같음 (major, QA r1 #11) | #1과 같음 | 같음 |
| 3 | 원장 형식 판별이 템플릿 머리 주석·`대체됨:`과 어긋남 (major, 반론자 r1 #2) | HTML 주석 밖 첫 비어 있지 않은 줄, `대체됨:`은 주석 밖 줄 맨 앞만, AC32 | 고침 1, 해소 |
| 4 | 출력 머리 harness·입력 경로 ↔ `--from-snapshot` 바이트 같음 (major, 반론자 r1 #3) | 실행마다 달라지는 값은 stderr, 비교는 stdout | 고침 1, 해소 |
| 5 | 마스터가 glab·원장 저장소를 고를 수 있음 (major, 반론자 r1 #4) | glab 실경로·판본, `ledgers_source` 기록, 막지 못함을 한계로 | 고침 1, 해소 |
| 6 | G8이 판정 head = MR head보다 약함 (major, 반론자 r1 #5) | 판정 행 head 칸에 이 MR head, AC13 사례 | 고침 1, 해소 |
| 7 | `Closes` 첫 번째만 읽음 (major, 반론자 r1 #6) | 모두 읽고 AC 합집합, AC29 | 고침 1, 해소 |
| 8 | AC25 자기 검사가 2열 issue로 통과 불가 (major, 반론자 r1 #7) | 이 마일스톤 project issue 완료 조건은 3열(규칙 예외) | 사용자 "예외 둠 (권장)", 고침 1·2, 해소 |
| 9 | 같음 (major, QA r1 #5) | #8과 같음 | 같음 |
| 10 | QA S3 ② 채우기 단계 빠짐·규칙 반대 (major, 반론자 r1 #8) | AC22대로 빠진 행 추가·`통과`로 채움·filled-rows | 고침 1, 해소 |
| 11 | 같음 (major, QA r1 #2) | #10과 같음 | 같음 |
| 12 | F-PL-04 diff 기준이 여러 의존·차례·merge된 아래 MR에 없음 (major, 반론자 r1 #9) | 쌓임 / merge-base 경우별, 쌓인 의존 하나 | 고침 1, 해소 |
| 13 | F-PL-05 AC12 ② 경로 제한 없음·목록에 새 파일 없음 (major, 반론자 r1 #10) | `-- '*.md' '*.json'`, 부록 A에 0-intake·milestone-ledger | 고침 1, 해소 |
| 14 | 같음 (major, QA r1 #9) | #13과 같음 | 같음 |
| 15 | QA 시나리오가 실행자에게 진짜 glab 받기를 시킴 (major, QA r1 #1) | 마스터 준비 M / 실행자 절차 S 분리 | 고침 1, 해소 |
| 16 | AC22 전제 4개 미확인 (major 미확인, QA r1 #3) | 마스터 glab 확인(!5·!6 sha, dev, success, Closes, 원장 표) → 전제 문장 | 마스터 확인, 해소 |
| 17 | CP-12 열 머리 글자 읽기를 재는 AC 없음 (major, QA r1 #6) | AC33 | 고침 1, 해소 |
| 18 | 부록 A 3-5-build 38 "그대로" ↔ F-PL-03 AC24 모순 (major, QA r1 #8) | 38행 고침, 그대로 줄 측정·겹침 대조 | 고침 1, 해소 |
| 19 | 표 안 명령 `\|` (major, QA r1 #12) | 명령을 코드 블록으로 | 고침 1, 해소 |
| 20 | 닫는 issue 여럿인데 AC ID 검사는 하나만 (major, 반론자 r2 N1) | 닫는 issue마다 `ac_ids.py`; r3에서 QA 시나리오 미반영으로 `새 형태로 남음` → 시나리오 반영 | 고침 2·3, r4 해소 |
| 21 | `--ledgers-in` 생략 시 원장 저장소 출처 없음 (major, QA r2 N1) | `[git] ledger_repo`, 없으면 exit 2 | 사용자 "project.toml에 새 키 (권장)", 고침 2, 해소 |
| 22 | QA S4가 r4 패턴(stderr·ledger_repo·닫는 issue마다)을 안 잼 (major, 반론자 r3 X1) | S4 루프에 4개, 대조 `$B` 0(마스터 확인) | 사용자 "응 한번 더 고치면 되겠다.", 고침 3, 해소 |
| 23 | 같음 (major, QA r3 N1) | #22와 같음 | 같음 |
| 24 | AC22 측정이 문서 MR merge(8단계)에 기댐 (major, 반론자 r3 X2) | 마스터가 `--ledgers-in <group>/doc`을 줌 | 고침 3, 해소 |
| 25 | F-PL-04-qa S1 핵심어 ⑮ 빠짐 (major, QA r3 N2) | 15개 | 고침 3, 해소 |
| 26 | F-PL-04-qa S2 AC2 "새 줄" 미측정 (major, QA r3 N3) | `diff -U0` hunk 삭제 0줄 + 양성 대조 | 고침 3, 해소 |
| 27 | `--clone` 필수/선택 엇갈림, F-PL-05-qa S4 (major, QA r4 N1) | 선택 인자, 갈음 줄 있는데 없으면 exit 2, AC16 | 사용자 "선택 인자로, 네 번째 수정 (권장)", 고침 4, r5 해소 |

minor: 반론자 r1 3건(7일 확인 시점·`미확인` 1건 확인·AC 추가는 일반 재리뷰)과 QA r1 14건·r2 4건은 모두 고침. r3 X3(`[git] group` 키 미확인)은 마스터 확인(docs/project.toml, templates/project.toml 43행)으로 해소.

## 끝남

- r4 반론자: 이전 blocker·major 모두 해소, 새 지적 없음. r5 QA(이번 고침 범위): r4 N1 해소, 새 지적 없음 → 1단계 리뷰 `끝남`(2026-11-18).
- 남은 minor(고치지 않음): F-PL-03 3.3.1 "갈음 줄이 있으면"의 범위(원장 전체 / 이 MR 행) 풀이 두 가지(QA r5 참고) — 7단계 AC 판정에는 영향 없음, 3단계 구현 때 "이 MR 행이 `갈음`일 때"로 읽음. F-PL-04 AC6 기준 칸의 코드 안 `|`가 표 칸을 나눔(표시 문제).

## 보충: project 저장소 lint (1단계 끝 승인 때 사용자 "이번에 lint 더함")

- 보충 aa4949f(F-PL-03 3.1·3.5·AC34·S6, ruff 0.17.5 `C901` ≤ 10, 대상 `harness/`·`tools/`), 리뷰 반론자(격리, 밖 읽기 0·0) + QA(직접), r1 → 고침 1(175b2d2) → r2 → 고침 2(2874e4f, QA만) → r3 QA 깨끗 → 끝남
- 지적 수: blocker 0 · major 6 · minor 묶음 2

| # | 지적 (심각도, 역할 회차) | 결정 | 처리 |
| --- | --- | --- | --- |
| S1 | 실행자 `uvx`가 패키지 색인(원격)에 닿음 (major 미확인, 반론자 r1 #1) | 마스터 M5 캐시, 실행자 `uvx --offline … --no-cache`, 원격에 패키지 색인 포함. 마스터 확인 `uvx --offline ruff@0.17.5 --version` exit 0 | 고침 1, r2 해소 |
| S2 | 같음 (major, QA r1 #2) | S1과 같음 | 같음 |
| S3 | 대조 `grep -c C901` 줄 수 (major 미확인, 반론자 r1 #2) | 마스터 확인 1줄. 그래도 `--output-format concise` + `c11.py:.*C901` | 고침 1, 해소 |
| S4 | lint가 `[verify] project`에 들어갔는지 재는 AC 없음 (major, QA r1 #1) | AC34에 project.toml 문자열 같음, docs/project.toml에 키 추가(이 MR) | 고침 1, 해소 |
| S5 | S4 시나리오에 `ruff.toml` 행 없음 (major, QA r1 #3) | S4 루프 2줄 + `test -f $B/ruff.toml` | 고침 1, 해소 |
| S6 | S1(AC11) 실행자가 project-flow verify.py로 패키지 색인에 닿음 (major 미확인, QA r2 N1) | verify는 마스터 준비 M1, 실행자는 로그로 `ac_ids.py`만 | 고침 2, r3 해소 |

minor: AC24 `C901` ≥1, AC34 측정은 S6 코드 블록 하나, AC25에 lint 포함, 3.2.3 안내에 lint 실패, `--no-cache`, S6 사본 새로 만들기, 포맷 검사 후속은 9단계 회고 후보, 상태 줄 r4 — 모두 고침.
