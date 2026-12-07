# 4 project 요약 회의록

## project#44 (F-PL-14)

- 참석: 리뷰어(Fable 5.2 high, 격리 호출, 실행됨) r1·r2·r3 각각 새 컨텍스트. 실행자(Sonnet 5.5, `verify`·`ac_ids.py`) 회차마다
- 회차: r1~r3 / 기준: issue project#44, F-PL-14·`contracts/plan.md`·`contracts/schedule.md` (`설계@SHA` `e0d107d`)
- 종료 사유: 깨끗한 라운드(r3, 작은 변경: 맞음, 지적 없음)
- 원문: 실행 폴더 `raw/4-reviewer-r{1,2,3}-*.md`
- 지적 수: blocker 0 · major 0 · minor 11 (r1 8 중 설계 이의 2·미확인 1, r2 새 지적 3)
- 리뷰 대상 커밋: `abbb975` → `fc65220` → `cc3dda5`
- 실행자: `cc3dda5`에서 `verify` exit 0, `ac_ids.py` exit 0(테스트 AC 6개)

### 결정

blocker·major 없음. minor 묶음:

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | `--base` 비교가 자체 오류 때 건너뜀 (minor, 리뷰어 r1) | 고침 (계약 3절 "오류는 모두 한 줄씩") | `fc65220` |
| 2 | L3 인원 문장에 쟁점 역할 예·"새 역할 없음" 빠짐 (minor, r1) | 고침 (F-PL-14 3.4) | `fc65220` |
| 3 | 키 없는 사유 글자 `파일: 크기` (minor 설계 이의, r1) | 고침 — schedule 계약 글자 `파일 크기`·`TOML 문법`·`파일 없음` | `fc65220` |
| 4 | 직전 판 `split_review` 없음에서 KeyError (minor 회귀, r2) | 고침 | `cc3dda5` |
| 5 | `diff`가 두 파일 오류를 구분 안 함 (minor, r2) | 고침 — `check`와 같은 `<경로>: ` 접두 | `cc3dda5` |
| 6 | `<경로>: <키>: <사유>` 꼴이 설계에 없음 (minor, r2) | 받아들임 | 설계 3.2에 한 줄 — 할 일 |
| 7 | `[project] name`이 계약 2절에 없음 (minor 설계 이의, r1) | 코드 그대로(F-PL-14 3.3이 정함) | 계약 2절에 한 줄 — 할 일 |
| 8 | `check`·`diff`의 설정 찾기, AC ID 없는 보조 테스트 3개, 첫 판 `diff <다음 판>` (minor, r1) | 기록만 (AC1·AC7 전제, `ac_ids` 통과, 3.1 판 0 → 1) | — |
| 9 | `project.config` 상대 경로 기준 (미확인, r1) | 확인함: 작업 헌법은 기준을 정하지 않음, 이 PC 값은 절대 경로 | — |

### 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| F-PL-14 3.2에 직전 판 오류 `<경로>: ` 접두 꼴, 계약 plan.md 2절에 `project.name`(선택) | 마스터 | 두 번째 문서 branch, 7단계 판정 전 |

## project#45 (F-PL-15)

- 참석: 리뷰어(Fable 5.2 high, 격리 호출, 실행됨) r1·r2 각각 새 컨텍스트. 실행자(Sonnet 5.5) 회차마다
- 회차: r1~r2 / 기준: issue project#45, F-PL-15(`설계@SHA` `e0d107d` → `ba2d42c` → `0b77f37`), `contracts/plan.md`
- 종료 사유: 깨끗한 라운드(r2)
- 원문: 실행 폴더 `raw/4-reviewer-r{1,2}-*.md`
- 지적 수: blocker 1 · major 1 · minor 6
- 리뷰 대상 커밋: `d2ccc1a` → `39e1eb8` (아래 branch `cc3dda5` 위)
- 실행자: `39e1eb8`에서 `verify` exit 0(WBS 14개, LibreOffice 26.8.1.1, openpyxl 3.1.5), `ac_ids.py` exit 0(AC 9개)
- 3단계: 구현자 첫 호출이 `progress` 계 행 집계식 없음으로 멈춤(설계 미정) → 마스터가 일수 가중으로 정함 `ba2d42c`. Codex 샌드박스 안에서는 LibreOffice가 뜨지 않아 구현자 `verify`가 exit 1, 판정은 샌드박스 밖 실행자

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | master 첫 달에 `project.start`가 들어감 (blocker, 리뷰어 r1) | 반박 — 설계 문구가 모호. "모든 계획 시작"은 사업 시작 포함(끝 달 `project.end`와 대칭, 머리가 사업 기간). 설계를 명확히, 코드 그대로. r2 해소 | `0b77f37` |
| 2 | 설계에 없는 `--config`·`계획 파일 설정 없음` (major, r1) | 고침 — 설계 명령 그대로 | `39e1eb8` |
| 3 | minor 묶음: 가정 표시 빈칸(설계 문구), 이름 겹침 대소문자(고침), 칸 글자 상수 두 곳(CP-21 때), AC4 fixture(확인함: `adjusted` 줄), `verify` 포맷 검사(회고), 단계 이름 겹침 exit 1 vs 시트 2(기록만) | — | `0b77f37`, `39e1eb8` |

### 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| F-PL-15 4절에 "과제·단계 이름 겹침(대소문자 무시) → exit 1" 한 줄 | 마스터 | 두 번째 문서 branch, 7단계 판정 전 |
| `verify`에 포맷 검사(`ruff format --check`) | 회고 | 기록 9절 |

## project#46 (F-PL-16·F-PL-18)

- 참석: 리뷰어(Fable 5.2 high, 격리 호출, 실행됨) r1·r2·r3, 인프라(Codex gpt-6.2-sol medium, 격리 호출, 실행됨 — 토큰 경로) r1·r2, 각각 새 컨텍스트. 실행자(Sonnet 5.5) 회차마다
- 회차: r1~r3 / 기준: issue project#46, F-PL-16·F-PL-18(`설계@SHA` `e0d107d`, F-PL-18 2절 `c1449d5`), F-PL-14 3.6
- 종료 사유: 깨끗한 라운드(r3, 수정 2회째 뒤)
- 원문: 실행 폴더 `raw/4-{reviewer,infra}-r*-*.md`
- 지적 수: blocker 0 · major 6(리뷰어 2·인프라 3·r2 새 1) · minor 8
- 리뷰 대상 커밋: `75d46bd` → `7d37a2b` → `bec2963` (아래 branch `cc3dda5` 위)
- 실행자: `bec2963`에서 `verify` exit 0, `ac_ids.py` exit 0(AC 10개), `stage_read.py` exit 0(마스터 0: 29993/30000)

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | `0-intake.md` 기존 규칙 문장을 줄여 다시 씀(규칙 5개 빠짐) (major, 리뷰어 r1) | 고침 — 기존 문장 그대로 되살림 | `7d37a2b` |
| 2 | 기본 branch 판을 `check`와 다른 길로 검사, 글자도 다름 (major, 리뷰어 r1) | 고침 — 임시 파일로 `planfile.read_plan`(check와 같은 길) | `7d37a2b` |
| 3 | 끊어진 심볼릭 링크 `user.toml` → 사람 로그인 쓰기 (major, 인프라 r1) | 고침 — 없을 때만 설정 없음, 그 밖 읽기 실패 exit 2·쓰기 0 | `7d37a2b` |
| 4 | 실패 예외 체인에 토큰 든 stderr가 남음 (major, 인프라 r1) | 고침 — except 밖에서 raise | `7d37a2b` |
| 5 | NUL 든 항목 이름에서 처리 안 된 `ValueError` (major, 인프라 r1) | 고침 — exit 2·쓰기 0 | `7d37a2b` |
| 6 | 되살리며 새 절이 한 줄로 줄어 받아 쓰기 처리 ①~⑧ 빠짐 (major, 리뷰어 r2) | 고침 — 0단계 분량 예산 548자 초과라 절차 원문은 `milestone/plan.md` `## 워크 패키지 받아 쓰기 (0단계)`, 0단계 절은 AC3 낱말+링크. 기존 0단계 문장은 줄이지 않음. issue `paths`에 `milestone/plan.md` 더함, F-PL-18 2절 문구 `c1449d5`. r3 해소 | `bec2963` |
| 7 | minor 묶음: 원장 주석 줄 경계(고침), `__context__`에서 실패 코드 꺼냄(CP-22 때), 갱신 줄 자리(템플릿과 같음), 합성 계획 꼴(기록만), `verify` 포맷 검사(회고), 확정 검사 exit 2 멈춤(설계 한 줄), 앵커(확인함) | — | `7d37a2b`, `bec2963` |

### 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| F-PL-18 4절에 "확정 검사 exit 2 → 그룹 마일스톤 생성 전에 멈춰 올림" 한 줄 | 마스터 | 두 번째 문서 branch, 7단계 판정 전 |
| `config.glab_api` 실패 코드를 예외 속성으로(`__context__` 추측 없애기) | 다음 CP-22 작업 | 회고 후보 |

## project#47 (F-PL-17)

- 참석: 리뷰어(Fable 5.2 high, 격리 호출, 실행됨) r1·r2·r3(r3은 리뷰어+인프라 관점), 인프라(Codex gpt-6.2-sol medium, 격리 호출, 실행됨 — PM 비밀번호·세션 쿠키 경로) r1·r2, 각각 새 컨텍스트. 실행자(Sonnet 5.5) 회차마다
- 회차: r1~r3 / 기준: issue project#47, F-PL-17, `contracts/pm-link.md`
- 종료 사유: 깨끗한 라운드(r3, 수정 2회째 뒤)
- 원문: 실행 폴더 `raw/4-{reviewer,infra}-r*-*.md`
- 지적 수: blocker 2(인프라 r1) · major 3(r2: 리뷰어 1·인프라 2) · minor 11
- 리뷰 대상 커밋: `dc753f9` → `4c1d57f` → `df6139d`, #46 `bec2963` 위로 다시 쌓아 `513ffd2`
- 실행자: `df6139d`에서 `verify` exit 0(67건), `ac_ids.py` exit 0(AC 10개). 다시 쌓은 `513ffd2`에서 마스터가 같은 명령 exit 0, `stage_read.py` exit 0

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | `localhost`가 비루프백으로 풀려도 연결 (blocker, 인프라 r1) | 고침 — 이름 풀이 결과가 모두 루프백일 때만, 확인한 IP로 연결. 아니면 키체인 전 exit 2. F-PL-17 3.6 한 줄 `eeb15ca` | `4c1d57f` |
| 2 | 바뀐 세션 쿠키가 오류 글자에 남을 수 있음 (blocker, 인프라 r1) | 고침 — 받은 쿠키 값을 모두 기억해 가림 | `4c1d57f` |
| 3 | logout 요청: r1에 더했더니 비로컬 3xx 뒤 "요청 0"(3.6)을 깸, logout 3xx 판정 빠짐 (major, 리뷰어·인프라 r2) | 고침 — logout을 보내지 않음(3.3은 허용 상한, 세션은 PM이 만료). F-PL-17 3.3·계약 1절에서 뺌 `eeb15ca` | `df6139d` |
| 4 | minor 묶음: 프록시·리다이렉트 연결 0 테스트, 시도한 비밀번호 누출 검사(고침), `tasks`·`milestones` 칸 형식(fork `server/db.mjs` 확인 → 닫음), 멈춤 테스트 보강(고침), 테스트 이름 AC ID(기록만) | — | `4c1d57f`, `df6139d` |

### 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| 로컬 fork에 기록 프록시로 요청 수·누출, `sqlite3` 앞뒤 비교(AC2·5·7·8) | 실행자 | 6단계 |

## project#48 (F-PL-19)

- 참석: 리뷰어(Fable 5.2 high, 격리 호출, 실행됨) r1·r2, 각각 새 컨텍스트. 실행자(Sonnet 5.5) 회차마다. 인프라 없음(비밀값·네트워크 경로 안 건드림)
- 회차: r1~r2 / 기준: issue project#48, F-PL-19
- 종료 사유: 깨끗한 라운드(r2, 수정 1회 뒤)
- 원문: 실행 폴더 `raw/4-reviewer-r*-*.md`
- 지적 수: blocker 1 · major 5 · minor 4
- 리뷰 대상 커밋: `2d0919c` → #47 `513ffd2` 위로 다시 쌓아 `029aa8a`
- 실행자: `029aa8a`에서 `verify` exit 0, AC1·AC2 QA 명령 통과, `stage_read.py` 마스터 0 30,058/30,000 → 사용자 예외 승인 뒤 `--limit-approved` exit 0

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | `tools/mockup/README.md` 변경이 AC1과 어긋남, AC1·AC2 충돌 (blocker, 리뷰어 r1) | 고침(설계) — 마스터가 `paths`에 더한 탓. F-PL-19 AC2 대상에서 `harness/`·`tools/` 뺌 doc `4623871`, 변경 되돌림 | `029aa8a` |
| 2 | 분량을 맞추려 `0-intake.md` 규칙 문장을 줄여 다시 씀(확인 주체·멈춤 조건·`<slug>` 뜻) (major ×3, 리뷰어 r1) | 고침 — 원문으로 되돌리고 낱말만 | `029aa8a` |
| 3 | `plan.md` id 뜻 바뀜 (major, 리뷰어 r1) | 고침 — "마일스톤 id"(남기는 낱말) | `029aa8a` |
| 4 | 템플릿 열 이름을 하네스가 읽는지 (major 미확인, 리뷰어 r1) | 확인함 — `git grep` 0줄 | — |
| 5 | 분량 예산 58자 초과 | 사용자 승인 "58자 예외 승인 (권장)" | 기록 3~4절 |
| 6 | minor: 조사, 줄인 문장 2곳(되돌림), 점검표 "대상" 낱말(기록만) | — | `029aa8a` |
