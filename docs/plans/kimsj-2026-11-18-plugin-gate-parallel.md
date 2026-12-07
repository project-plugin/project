# plugin-gate-parallel (Plugin 승격 반영: 검사 스크립트·병렬 규칙)

- 상태: `completed` (2026-11-18, 두 번째 문서 MR merge로 마일스톤 닫음)
- GitLab 마일스톤: `plugin-gate-parallel` / 작성자: kimsj
- 바뀐 설계 문서: `design/project-plugin/` F-PL-03·04·05(+QA), README CP-7~12, `adr/ADR-008`, `project.toml` `[git] ledger_repo`·`[verify] project` / 회의 폴더: [meetings/2026-11-18-plugin-gate-parallel/](../meetings/2026-11-18-plugin-gate-parallel/)
- 돌린 작업 방식: `project` 커밋 `e0bf11a`
- 문서 issue: doc#41, branch `docs/41-kimsj`

## 0. 안건 검토

- 안건: [project-flow-m3 기록](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/77de2b0/plans/kimsj-2026-11-17-project-flow-m3.md) 9절 사용자 결정(2026-11-18) 3건 반영 — 기능 ID(AC ID) 검사를 4단계 runner에, Draft 게이트 확인 스크립트, 병렬 규칙 전체(depends_on, 경로 겹침 직렬화, 동시 구현 상한, 리베이스 뒤 재검증, 쌓인 MR 판정 갈음과 merge 순서). [plugin-diet 기록](kimsj-2026-11-17-plugin-diet.md) 9절의 "결정 없음" 정정
- 단계: L3 회의 — 이유: 하네스 구성 요소 둘을 새로 두고(검사 스크립트), 병렬 규칙은 열린 결정이 여럿(새로 정할 것)
- 사용자가 단계를 바꿨나: 아니오 / 진행 중 올림: 없음
- 에이전트 전용 자격 증명: 발급 안 함(앞 마일스톤과 같음)
- 회의 리포트·착수안: [report.md](../meetings/2026-11-18-plugin-gate-parallel/report.md), 요약 [0-intake-summary.md](../meetings/2026-11-18-plugin-gate-parallel/0-intake-summary.md)
- 사용자 컨펌: 2026-11-18 "응 시작해" (고친 점 없음)

사용자 결정(대화 문구 그대로):
- 시작: "응 여기서는 플러그인 마일스톤 에이전트라서 시작해"
- AC 검사 범위: "여기서 말하는 AC 가 뭐야?" → 설명 뒤 "응 권장안대로 하자. \"테스트\" 인 AC 만으로"
- Draft 게이트 입력: "스크립트가 직접 읽기 (권장)"
- 갈음 결정 받는 때: "게이트 때 두 SHA와 (권장)"
- ①만 merge된 상태: "7일·반려 상한이면 재판정 (권장)"

사실 확인(마스터, 2026-11-18): 세 저장소 merge_method `merge`·squash `default_off`, project-flow !6 target `dev`, project-flow `verify.py` `pytest -v`.

착수안(컨펌판): [리포트 착수안 절](../meetings/2026-11-18-plugin-gate-parallel/report.md#착수안) 그대로.
- 설계 대상: F-PL-03 검사 스크립트(AC ID 검사, Draft 게이트 확인, 원장 템플릿) 깊음, F-PL-04 병렬 규칙 보통, 영역 v0 CP 보충. ADR은 1단계에서 판단
- 안 하는 것: CI, 계약 저장소 사이 병렬, 증거 내용 검증
- 예상 비용: 약 $40~60(추정, plugin-diet 실적 약 $51 기준)

| 호출 (`raw/`) | 역할 | 모델·effort | 호출 방식 | 상태 | 토큰 |
| --- | --- | --- | --- | --- | --- |
| r1-tech-lead | 테크 리드 | Opus 5.5 high | 직접 읽기 | 실행됨 | 63k |
| r1-qa | QA | Opus 5.5 high | 직접 읽기 | 실행됨 | 45k |
| r1-challenger | 반론자 | Opus 5.5 high | 격리 호출(규칙 사본 11,903자) | 실행됨, 밖 읽기 0 | 49k |
| confirm-tech-lead / -qa / -challenger | 같음 | 같음 | 같음(반론자 밖 읽기 0) | 실행됨 | 이어서 호출 |

### 0단계 복귀 (2026-11-18): 마일스톤 원장 구조

1단계 설계 중 원장 단위를 두고 사용자 생각과 지금 규칙이 다름을 확인하고 0단계로 돌아갔다(1단계 설계 초안 F-PL-03·04, QA 시나리오는 커밋 전 작업 트리에 둠).

사용자 결정(문구 그대로):
- 1단계 설계 미정: 테스트 AC 0개 issue "issue에 '해당 없음' 줄 (권장)", 면제 "SHA에 묶음 (권장)", ADR "짧은 ADR 씀 (권장)", 1단계 리뷰어 "반론자 + QA (권장)"
- 원장 단위: "아까 물어본거긴한데, 마일스톤 원장은 하나인데 기능 여러개 일수 있잖아. 포괄적인 원장이면.." → "그럼 잠깐 나랑 생각했던게 다르네.. 마일스톤으로 큰 원장이 있고, 그 안에 기능/버그 이슈를 생각했거든.. 크흠.." → "moduops 의 context 에서 보자면, context 는 전체를 보고, 그와 연관된 이슈/버그/개선 을 하나로 묶는 느낌이거든. 사실 큰 계획을 볼 필요가 있을 것 같아. 1번으로 하자."
- 마스터 안: "내가 볼땐 맞는거 같은데, 이게 맞는 방향으로 보이거든, project-flow 쪽과 연동 될때도 그렇고 ㅎㅎ 그레 회의 한번 들어보고 가자. 너희들의 생각도 좀 필요해." → L3 2차
- 착수안 r2 컨펌: "내가 말한 부분과 일치하는게 맞네. 원장 하나에 이슈 여러개 붙여서 추적 가능하게 하는거."

- 회의 리포트: [report-ledger.md](../meetings/2026-11-18-plugin-gate-parallel/report-ledger.md), 요약 [0-intake-summary.md](../meetings/2026-11-18-plugin-gate-parallel/0-intake-summary.md) 2차 절
- 착수안 r2: F-PL-03 깊음(판정 행 고르기 고침), F-PL-04 깊음("원장"→"기능"), F-PL-05 마일스톤 원장 깊음(새), 짧은 ADR(GitLab 읽기 + 원장 형식 계약), 문서 저장소 원장 언급 4파일. 안 하는 것: CI, project-flow 코드(후속 issue, M4 0단계), 계약 저장소 사이 병렬
- 이 마일스톤은 `e0bf11a` 규칙: 원장 3개(F-PL-03·04·05), project issue 하나·MR 하나가 셋에 걸림, 옛 게이트(손 확인)
- 예상 비용: 약 $70~100(추정). 하위 에이전트 누적 약 100만 토큰(회의 2회 약 45만, 설계 초안 24만, QA 시나리오 14만)

## 1. 설계

- 산출물(docs `docs/41-kimsj` d7f67d1): `design/project-plugin/` F-PL-03(AC 33: 테스트 28·구동 측정 3·QA 시나리오 2), F-PL-04(AC 7), F-PL-05(AC 13), 각 QA 시나리오(10,112 / 6,488 / 10,914자), README CP-7~12, `adr/ADR-008`(proposed).
- 리뷰: 반론자(격리) + QA(직접), r1~r5, blocker 0 · major 27 · `설계 이의` 0 → 끝남. 결정 표는 [요약 회의록](../meetings/2026-11-18-plugin-gate-parallel/1-design-summary.md).
- 설계에 추가한 결정: stdout은 스냅숏 값만(실행마다 달라지는 값은 stderr), glab 실경로·판본·원장 출처 기록, `Closes` 모두 읽고 AC 합집합, 닫는 issue마다 `ac_ids.py`, `[git] ledger_repo`(없으면 exit 2), `--clone`은 갈음 줄 있을 때만, 4단계 diff 기준 쌓임/merge-base 경우별, 7일 확인 시점(단계 보고마다·위 MR Draft 게이트 전), 원장 형식 판별은 HTML 주석 밖 첫 줄.

### 1단계 사용자 결정 (2026-11-18)

| 물음 | 사용자 답(그대로) |
| --- | --- |
| Draft 게이트가 원장을 읽을 GitLab 저장소(QA r2 N1) | "project.toml에 새 키 (권장)" — `[git] ledger_repo`, 없으면 exit 2 |
| 이 마일스톤 project issue 완료 조건만 새 3열 형식(e0bf11a 규칙 예외, F-PL-03-AC25, QA r2 N5) | "예외 둠 (권장)" |
| 리뷰 수정 상한(2회) 뒤 재확인 r3에 major 남음(QA 시나리오 r4 미반영, AC22 측정 시점) — 세 번째 수정(상한 예외) | "응 한번 더 고치면 되겠다." |
| 재확인 r4 QA major 1건(`--clone` 필수/선택 엇갈림) — 네 번째 수정 | "선택 인자로, 네 번째 수정 (권장)" |
| 1단계 끝 승인 | "승인 (권장)" |
| project 저장소 복잡도 상한(lint 없음) | "이번에 lint 더함" — 마스터 안: project-flow와 같은 ruff 0.17.5, `C901` max-complexity 10, 대상 `harness/`·`tools/`(지금 코드 위반 0, 마스터 확인). AC 추가라 설계 보충 + 일반 재리뷰 뒤 2단계 |

### 마스터 결함

- 1단계 리뷰 r2 재확인을 r1 리뷰어를 이어서 불렀고 반론자 자료에 응답 표를 넣었다(review.md "재확인": 새 컨텍스트, 지적만). r2 결과는 참고로만 쓰고, r2 지적 반영 뒤 새 컨텍스트 리뷰어가 r1·r2 지적만 받아 다시 재확인한다.


## 2. 원장 작성

- 원장(`e0bf11a` 형식, 기능마다): doc#42 F-PL-03, doc#43 F-PL-04, doc#44 F-PL-05 — 라벨 `ledger`·`docs`·기능 ID, 마일스톤 `plugin-gate-parallel`, 담당자 kimsj
- 저장소 issue: project#27 (세 기능 함께, 라벨 `feature`·F-PL-03·04·05). 완료 조건 54행(새 3열 형식, AC25 예외), 설계@`2874e4f`, CP-7~12, paths, verify, 복잡도 상한 C901 ≤ 10
- 배정: implementer, Opus 5.5 medium(mid 상단). 실행자 Sonnet 5.5 medium. 4단계 리뷰어 격리 호출
- verify: 과제 설정 `[verify] project` = `uvx --offline ruff@0.17.5 check --no-cache harness tools && python -m unittest discover -s harness/tests -v` (doc!33)
- 계약: 해당 없음(저장소 1개)
- merge 순서: doc!33 → project#27 MR → 두 번째 문서 MR

### 승인한 2단계 요약과 대조

| 항목 | 요약 | 결과 | 같음/다름 |
| --- | --- | --- | --- |
| 원장 | 기능마다 3개(F-PL-03·04·05) | doc#42·43·44 | 같음 |
| project issue | 1개, 세 기능, 3열 완료 조건 | project#27, 54행 3열 | 같음 |
| AC ID | F-PL-03 33·F-PL-04 7·F-PL-05 13 | F-PL-03 34·F-PL-04 7·F-PL-05 13 | 다름 — lint 보충 AC34(사용자 결정 "이번에 lint 더함") |
| CP ID | CP-7~12 | CP-7~12 | 같음 |
| 설계@SHA | `d7f67d1` | `2874e4f` | 다름 — lint 보충과 그 리뷰 고침 |
| verify | `python -m unittest discover -s harness/tests -v` | ruff C901 + unittest (위) | 다름 — lint 보충 |
| 복잡도 상한 | 없음 — lint 없음(승인 때 질문) | C901 ≤ 10 (`ruff.toml`) | 다름 — 사용자 "이번에 lint 더함" |
| 바꿀 경로 | 요약 목록 | 요약 목록 + `ruff.toml`, `AGENTS.md`, `.claude-plugin/marketplace.json`(F-PL-05 부록 A에 이미 있던 것) | 다름 — 추가 |
| 배정·모델 | implementer Opus 5.5 medium, runner Sonnet 5.5 medium | 같음 | 같음 |
| 계약 | 해당 없음 | 해당 없음 | 같음 |
| merge 순서 | 문서 → project → 두 번째 문서 | 같음 | 같음 |

- 다른 항목 예외: 사용자 "예외 승인, 3단계로 (권장)" (2026-11-18)

## 3~4. 구현과 검수

- 저장소 issue project#27, branch `feature/27-kimsj`, 설계@`2874e4f`(QA 반려 뒤 보충 `a262c90`·`99e1498`·`44630a5`). 구현 implementer Opus 5.5 medium, 실행자 runner Sonnet 5.5 medium, 리뷰어 격리 호출 Opus 5.5(작은 변경 재확인은 Sonnet 5.5)
- 하네스: 커밋 hook 막힘 없음. project 저장소에 `core.hooksPath`가 없어 마스터가 손으로 설정(install.py는 `[workspace] repos`만 다룸, 회고 항목)
- 요약 회의록: [4-project-summary.md](../meetings/2026-11-18-plugin-gate-parallel/4-project-summary.md), 재진입은 [7-qa-summary.md](../meetings/2026-11-18-plugin-gate-parallel/7-qa-summary.md)

| head | 무엇 | verify (실행자) | AC ID 검사 | 리뷰 |
| --- | --- | --- | --- | --- |
| `cb84eb5` | 구현 1회 | exit 0 | — | r1: blocker 0·major 0·minor 7·설계 이의 2 |
| `322dcba` | 리뷰 minor 5건 | exit 0, 33 테스트 | exit 0, 테스트 AC 28개 | r2(새 컨텍스트): 해소, 새 지적 0 → 끝남 |
| `3dccc7b` | QA 반려 1 수정(Playwright 정규식·AC6 테스트, glob 문장 위치) | exit 0 | exit 0 | r3: 작은 변경 아님(강제 장치), blocker·major 0, minor 1, 설계 이의 1 |
| `d2aa76c` | r3 minor(템플릿 29행 가리킴 말) | exit 0, 33 테스트 | exit 0 | r4: 작은 변경 맞음, 해소 → 끝남 |

사용자 결정(그대로):

| 물음 | 답 |
| --- | --- |
| 4단계 r1 설계 이의 2건(AC26 import 허용 범위, 고칠 줄 목록이 AC 요구 줄을 다 못 담음) — 규칙상 0단계 | "후속으로 기록, 진행 (권장)" |
| 4단계 r1 minor 5건(#1·#4·#5·#6·#7) | "지금 고침 (권장)" |

- r1 minor #2는 설계 이의 1과 같음(후속), #3(`--clone`은 이 MR 행이 `갈음`일 때만)은 1단계 읽기대로 두고 설계에 추가한 결정으로 기록. r3 설계 이의(F-PL-04-AC3 "`## 실행`에"가 `paths` 문장에도 걸리는지)는 9절 후속.

## 5~7. MR, 구동·검증, QA

- MR project!25(Draft, 2026-11-18 생성, `영역 산출물: 갱신 필요 — doc#45`, `mr_body.py` 통과). 실행 폴더 `7`(1회차, head `322dcba`), `7b`(재QA, head `d2aa76c`)
- 마스터 준비 M1~M5: 보조 에이전트(general-purpose, GitLab GET만)가 대신 돌림. 처음 M2를 zsh로 돌려 exit 127(스냅숏 없음), 그 출력을 지우고 bash로 다시 — 보안 경고(기록 변조)가 붙어 마스터가 명령 전체를 확인, 쓰기·다른 삭제 없음. 재QA는 실패 시도도 지우지 않게 지시
- project-flow #5 verify r1 exit 1(자체 시간 경계 테스트 `10.999852 >= 11`, 다른 QA와 같은 기계에서 동시 실행), 마스터가 1회 다시 돌려 exit 0(r1 로그 보존)

| 기능 ID | AC | 실행 | 1회차 (`322dcba`) | 재QA (`d2aa76c`) |
| --- | --- | --- | --- | --- |
| F-PL-03 | AC11 (S1) | m3 issue·verify 로그로 `ac_ids.py` | 실패 — #6 v2 exit 1, Playwright 줄 0 | 통과 |
| F-PL-03 | AC22~25·34 (S2~S6) | 진짜·중계 glab 받기, replay, grep, verify, C901 대조 | 통과 | 통과 |
| F-PL-04 | AC1~2·4~7 (S1~S2·S4~S7) | grep·분량·판정자 J1 | 통과 | 통과 |
| F-PL-04 | AC3 (S3) | grep | 실패 — glob 문장이 `## 작업 범위` | 통과 |
| F-PL-05 | AC1~13 (S1~S13) | grep·분량·견본 원장 게이트·부록 A 대조 | 통과 | 통과 |

반려:

| 기능 ID | 회차 | 원인 분류 | 돌아간 곳 | 처리 |
| --- | --- | --- | --- | --- |
| F-PL-03 | 1 | 설계 빈칸 — 3.2.3 형식 표가 프로젝트 칸 없을 때 `› `도 빠지는지 안 정함 | 1단계 보충(리뷰 r1 major 2 → r2 해소, minor 1 반영) → 3단계 | 사용자 "설계 빈칸, 명세 먼저 (권장)" |
| F-PL-04 | 1 | 구현 결함 — AC3이 지정한 `## 실행`과 다른 절 | 3단계 | merge 전 고침 |

- 판정자 J1(F-PL-04 S4): 1차 호출이 "역할 파일 없음"으로 실행 안 됨(시나리오 묶음 규칙이 격리 공통 묶음과 어긋남, plugin-feedback 기록) → 공통 파일을 더해 다시 불러 6/6. 재QA는 `git diff --quiet 322dcba d2aa76c -- milestone/README.md` exit 0, `par-P.md` cmp 같음 → 재사용
- QA 판정자: 재QA 때 묶음 원본(명세 F-PL-03)이 바뀌어 다시 부름(26개 전체, 지난 판정은 묶음에서 뺌). 결과 26개 통과, 결함 0
- Draft 게이트(손으로, 2026-11-18): 원장 세 개 모든 행 통과 + 증거, 미확인 0, 판정 head = MR head `d2aa76c`, MR 파이프라인 없음 → 마스터가 Draft 해제
- minor follow-up: 없음. 확인하지 않은 것: Windows에서 가짜 glab 테스트(`추정`: 실패)

## 8. merge

- 사용자, 2026-11-18. doc!33 → dev `6b544bc`(17:03), project!25 → dev `5bf6e95`(17:04), 모두 merge commit. doc#41·project#27 자동 닫힘, 원격 branch 삭제 확인. 원장 doc#42·43·44 닫음
- 인수인계서: 갱신함(doc#45) — 3절 project-plugin 완료 기능 행(F-PL-01~05), 39행 구성(검사 스크립트), 11행 갱신 줄. 4절 흐름은 Plugin 흐름을 다루지 않아 안 고침
- 영역 산출물 project-plugin: 갱신함(기준, 1~7절, doc#45). 리뷰 반론자 격리 r1 major 2·minor 8 → 모두 고침 → r2(새 컨텍스트, 지적만) 해소·새 blocker·major 0, minor 3 고침 → 끝남. 6절 바뀜 → 실행자가 dev `5bf6e95`에서 검증 명령 exit 0, 빈 캐시 증상·`--help`·새 문제 행 3개 문구 일치(설정을 바꾸는 행·진짜 GitLab 닿는 행은 안 돌림). README·AGENTS·operations/git-workflow·SITEMAP의 "기능 원장" 표기를 마일스톤 원장으로

## 측정

사람 개입(이번 대화, 사용자 문구는 1~5절):

| 단계 | 무엇 | 횟수 |
| --- | --- | --- |
| 0 | 착수안·L3 2차 | 2 |
| 1 | 설계 미정·상한 예외·lint 추가·1단계 승인 | 6 |
| 2 | 대조 예외 승인 | 1 |
| 4 | 설계 이의 후속, minor 지금 고침 | 2 |
| 7 | QA 반려 분류(설계 빈칸) | 1 |
| 8 | merge(doc!33·project!25), 산출물 순서 지적·합의 | 2 |
| 9 | 승격 선택·원문 삭제 | 1 |

| 저장소 issue | 구현 실행 / 리뷰 수정 / QA 반려 | 멈춤 |
| --- | --- | --- |
| project#27 | 2 / 2 / 1 | 없음 |

| 리뷰 대상 | 기준 | 회차 | 작은 변경 | 종료 사유 |
| --- | --- | --- | --- | --- |
| 1단계 설계 | 명세 r1~r4 | 4 (major 27 고침) | 해당 없음 | 깨끗한 라운드(상한 2 넘김은 사용자 승인) |
| 1단계 lint 보충 | AC34 | 2 (major 6) | 아님 | 깨끗한 라운드 |
| 4단계 project | `cb84eb5`→`322dcba` | 2 | 해당 없음 | 깨끗한 라운드 |
| 1단계 보충(QA 반려) | F-PL-03 3.2.3·AC6 | 2 (major 2) | 아님(AC 기준값) | 깨끗한 라운드 |
| 4단계 재진입 | `322dcba`→`3dccc7b`→`d2aa76c` | 2 | 아님(강제 장치) / 맞음 | 깨끗한 라운드 |
| 영역 산출물 | doc#45 | 2 (major 2) | 해당 없음 | 깨끗한 라운드 |

- 놓친 결함: F-PL-03-AC11(Playwright 프로젝트 칸 없는 줄, blocker) — 1단계 리뷰·4단계 리뷰·단위 테스트가 놓침(모두 합성 입력, 그 범위에 있었음). 7단계 QA가 실제 m3 로그로 잡음 → 승격 "형식 인식 AC에 실제 출력"
- 어긴 지시문: ① review.md 재확인(새 컨텍스트·지적만) — 1단계 r2에서 r1 리뷰어 재사용·응답 표 동봉(마스터, 1절). ② isolation.md 공통 묶음 — F-PL-04-qa S4 J1 묶음 규칙이 어긋나 첫 호출 실행 안 됨(시나리오 결함, 다시 부름). 확인한 범위: 이 기록 0~8절, 원장 반려 이력, plugin-feedback
- 보조 에이전트 보안 경고 1건(마스터 준비 대행이 실패한 시도 출력 삭제) — 마스터 확인, 쓰기·다른 삭제 없음
- 호출 모델: 마스터 Opus 5.5. 리뷰·QA 판정 격리 Opus 5.5, 작은 변경 재확인·J1 Sonnet 5.5, 구현 Opus 5.5 medium, 실행 Sonnet 5.5. 격리 호출 밖 읽기 모두 0(호출 기록 대조, `iso_check.py`). 모델별 비교 없음

## 비용

`추정`: 대화 기록 usage(message.id 중복 제거) × 단가(Opus 5.5 $4/$20, 캐시 읽기 $0.20, Sonnet 5.5 $2/$10/$0.10), 단계 경계는 커밋·MR 시각.

| 단계 | 마스터 모델 | 하위 에이전트 | 비용 | 메모 |
| --- | --- | --- | --- | --- |
| 0 | Opus 5.5 | L3 회의 Opus | $19.1 | L3 2차 포함 |
| 1 | Opus 5.5 | 반론자·QA Opus | $40.3 | 리뷰 4라운드 + lint 보충 |
| 2 | Opus 5.5 | — | $1.2 | |
| 3~5 | Opus 5.5 | implementer Opus, runner·리뷰어 | $16.3 | |
| 6~7 | Opus 5.5 | runner Sonnet, QA Opus, 준비 대행 | $17.6 | 반려 1 재작업 포함 |
| 8 | Opus 5.5 | 산출물 초안·반론자 Opus, runner Sonnet | $10.1 | |
| 합 | | | $104.6 | |

## 9. 회고와 승격

- 승인: 사용자 2026-11-18. 승격(사용자가 고름: "산출물 merge 전으로, 형식 인식 AC에 실제 출력, QA 시나리오 작성법, project follow-up issue"):
  - 다음 Plugin 마일스톤 안건 project#29 — ① 영역 산출물을 merge 전으로(사용자 "그래 그렇게 해야지.") ② 형식 인식 AC에 실제 출력 줄 사례 ③ QA 시나리오 작성법(판정자 공통 묶음, bash 명시, 실패 출력 보존, `/dev/null` 처리)
  - project#28(bugfix) — install.py hooksPath, milestone SKILL 본문 옛 이어서 키, ac_ids 입력 오류 모두 출력(3.1), 설계 이의 3건(AC26 import·고칠 줄 목록·AC3 범위)
- project-flow#9 — 원장 형식 2 읽기, M4 0단계 안건(project-flow#7과 함께)
- 승격 대기 조건: 병렬 상한 2·7일(`추정`)은 병렬로 돈 마일스톤 2개 회고에서 다시 봄(이번은 병렬 아님)
- 원장 최종 상태: doc#42·43·44 닫힘, 모든 AC 통과(head `d2aa76c`). AC ID를 테스트 이름에 씀: 예(테스트 AC 28개 `test_f_pl_03_acN_*`, `ac_ids.py` 통과)
- 원문 삭제: 사용자 "지움 (권장)" — 실행 폴더 `raw/`·`7/`·`7b/`·`8/`, 임시 자료 묶음·worktree 삭제(이 커밋 뒤)
