# Plugin 새 과제 초기 셋팅 (plugin-init)

<!-- 파일 이름: [docs] plans/<user>-<YYYY-MM-DD>-<slug>.md (날짜는 0단계 컨펌일). 판단 역할의 출력은 회의 폴더 요약 회의록(규칙 원본: 작업 방식 council/minutes.md)으로 링크한다. -->

- 상태: `completed`
- GitLab 마일스톤: `plugin-init` / 작성자: kimsj
- 바뀐 설계 문서: (1단계) / 회의 폴더: `meetings/2026-12-01-plugin-init/`
- 돌린 작업 방식: `project` 커밋 `ad148d50e132e9420abf87d2b8fc230ad90c98b6`

## 0. 안건 검토

- 안건: [설계 요청서](../briefs/2026-12-01-plugin-init.md) — brief로 만듦, 사용자 확인 2026-12-01 "이대로 진행 (Recommended)"(고친 점 없음). 범위 "init만 (Recommended)"
- 단계: L2 검증 — 사용자가 요구(R1~R5)를 정한 요청서, 새 스킬·견본(구성 요소 신설)이 새로 정할 것이라 반론자 포함. 선례: plugin-0-9-0 0단계 L2
- 사용자가 단계를 바꿨나: 아니오 / 진행 중 올림: 없음
- GitLab 주체: glab kimsj / push kimsj (봇 토큰 설정 없음 — `~/.config/project/user.toml`에 `agent_token_item` 없음, 서버 강제 미적용)
- 판 고정 대조: `fixed_tag.sh` "판 고정: 없음" exit 0. 받아 쓰기: `plan.py takeover plugin-init` "아니오 (조건 1, 6)". hotfix 사후 QA: project·doc 저장소에 merge된 hotfix MR 없음
- 회의 리포트 (L2), 착수안: [report.md](../meetings/2026-12-01-plugin-init/report.md) (지적 묶음 A~I, 사용자 결정 표, 착수안)
- 사용자 컨펌: 2026-12-01 "컨펌 (Recommended)", 고친 점 없음, 일정 2026-12-01 ~ 2026-12-04, 비용 상한 $130
- 원장: doc#100, 문서 issue doc#99, branch `docs/99-kimsj`, 그룹 마일스톤 86

검토 결과는 요약 회의록 링크(L1이면 지적·결정·이유 표). 기각한 반론도 이유와 함께 남긴다.

- 버린 지적: 반론자 버린 지적 표 2건(봇 라벨 생성 실패 단정, 매니페스트·CI 값 오류 단정 — 근거 못 댐). 기각한 지적 없음(모두 처리안에 반영)

### 환경 제약 판정

| 환경 제약·출처 | 판정 (제품 결함 / 환경 밖) | 근거 | bugfix issue |
| --- | --- | --- | --- |

## 1. 설계

- 설계 문서: [F-PL-24](../design/project-plugin/F-PL-24.md), F-PL-25는 [영역 README](../design/project-plugin/README.md) 행(얕음) / 작성자 Opus 5.5(명세), Opus 5.5(QA 시나리오, qa 역할) / 리뷰어 반론자 Codex gpt-6.2-astra high(격리), QA Opus 5.5, 테크 리드 Fable 5.2(직접 읽기)
- 기능 ID와 깊이:

| 기능 ID | 깊이 | 설계 문서 | 테스트 이름에 ID 사용 |
| --- | --- | --- | --- |
| F-PL-24 | 깊음 | design/project-plugin/F-PL-24.md | 예 (`test_f_pl_24_acN_*`) |
| F-PL-25 | 얕음 | design/project-plugin/README.md F-PL-25 행 | 예 (`test_f_pl_25_acN_*`) |

- AC 표·QA 시나리오: [F-PL-24 5절](../design/project-plugin/F-PL-24.md), [F-PL-24-qa.md](../design/project-plugin/F-PL-24-qa.md) (QA 측정 가능성 확인: 예, 시나리오 `wc -m` 15,000 — 상한 안)
- 설계 미정 (사용자에게 물은 것): 명세 7절 — 스킬 이름 "/project:init (Recommended)", 리뷰어 "셋 다 넣음 (Recommended)", 시험 그룹 "shared 아래 시험 그룹 + 측정 뒤 라벨 지움 (Recommended)", 새 키·라벨 계정 "둘 다 이대로 (Recommended)", 3회째 수정 "예외로 3회째 수정 (Recommended)", r4 뒤 "명세만 고치고 1단계 끝 (Recommended)" / 설계에 추가한 결정: [요약 회의록](../meetings/2026-12-01-plugin-init/1-summary.md) "바뀐 큰 결정"
- 변경 예상 지점: CP-28(툴 늘어남·키), CP-29(승인 묶기·쓰기 하나) / ADR: 대상 없음(테크 리드 동의, 명세 9절)
- 갈린 판단과 마스터 권고: 없음(리뷰어 사이 구조 판단 갈림 없음)
- 리뷰 기준: 0단계 착수안 컨펌 2026-12-01 "컨펌 (Recommended)". 1단계 안에서 다시 컨펌받은 것 없음
- 실제로 부른 모델: 위 리뷰어·작성자 그대로(한 모델로만 돌리지 않음)
- 요약 회의록: [1-summary.md](../meetings/2026-12-01-plugin-init/1-summary.md)
- 1단계 끝 승인: 2026-12-01 "승인, #17도 이대로 (Recommended)" — 아래 "2단계 요약"(반론자 #17: marketplace.json은 version 키 없음 확인만, 사용자 수락). 승인 질문에 "불변 조건·개념은 바뀝니다"로 잘못 적음 — 바른 문장은 "바뀌지 않습니다"(STRUCTURE 두 곳 글자 추가뿐, ADR 대상 없음), 사용자에게 바로잡아 알림

### 7단계 실행 전 반드시 고칠 것 (사용자 2026-12-01 "명세만 고치고 1단계 끝 (Recommended)")

QA 시나리오 B3 스크립트(실제 GitLab 쓰기): 반론자 r4 #48 래퍼 호스트 검사, #49 생성 직후 조회 실패면 정리 안 함, #50 배열 원소에 `name` 없으면 E, #51 승인 이름 앞뒤 공백만 떼기(안쪽 공백 보존), #52 `username` 없으면 E, #55 plugin.json 최상위 `version`을 JSON으로 확인, #56 분리형 `--field` 처리, minor #54 `mv` 양성 대조, #57 `rf` 집계 실패 E. 고친 시나리오는 QA 재확인 1회 뒤 실행하고, B3 실제 쓰기는 그 뒤 사용자 승인. 15,000자를 넘으면 분량 예외를 함께 묻는다.

### QA 시나리오의 환경 제약

| 환경 제약·출처 | 판정 (제품 결함 / 환경 밖) | 근거 | bugfix issue |
| --- | --- | --- | --- |
| 실제 GitLab 라벨 만들기(AC9)는 시험 그룹 `ai-group/shared/plugin-init-test`에서만 | 환경 밖(시험 범위 제한) | D2 사용자 결정, 상위 그룹 라벨 k=0 마스터 GET | — |

호출:

| 호출 (`raw/` 파일 이름) | 역할 | 모델·effort | 호출 방식 | 상태 |
| --- | --- | --- | --- | --- |
| 1-challenger-r1-try1.* | 반론자 | gpt-6.2-astra high | 격리: bundle-d1-challenger | 실행 안 됨(stdin 대기, 중단 후 재시도) |
| 1-challenger-r1.md | 반론자 | gpt-6.2-astra high | 격리: bundle-d1-challenger | 실행됨 |
| 1-qa-r1.md | qa | Opus 5.5 | 직접 읽기 | 실행됨 |
| 1-tech-lead-r1.md | tech-lead | Fable 5.2 | 직접 읽기 | 실행됨 |
| 1-challenger-r2-badprompt.* | 반론자 | gpt-6.2-astra high | 격리: bundle-d1-challenger-r2 | 실행 안 됨(프롬프트 글자 깨짐, 중단 후 재시도) |
| 1-challenger-r2.md | 반론자 | gpt-6.2-astra high | 격리: bundle-d1-challenger-r2 | 실행됨 |
| 1-qa-r2.md | qa | Opus 5.5 | 직접 읽기 | 실행됨 |
| 1-tech-lead-r2.md | tech-lead | Fable 5.2 | 직접 읽기 | 실행됨 |
| 1-challenger-r3.md | 반론자 | gpt-6.2-astra high | 격리: bundle-d1-challenger-r3 | 실행됨 |
| 1-qa-r3.md | qa | Opus 5.5 | 직접 읽기 | 실행됨 |
| 1-tech-lead-r3.md | tech-lead | Fable 5.2 | 직접 읽기 | 실행됨 |
| 1-challenger-r4.md | 반론자 | gpt-6.2-astra high | 격리: bundle-d1-challenger-r4 | 실행됨 |
| 1-scenario_ctrl-r{1..4}.txt | 검사 | — | 마스터 실행 | 모두 exit 0 |

지적 처리: blocker·major 60건은 [요약 회의록 결정 표](../meetings/2026-12-01-plugin-init/1-summary.md#결정-표-blockermajor-한-행씩)가 정본(지적마다 한 행). minor는 r2·r3 테크 리드 각 3·4건, QA r2·r3 각 3·1건 모두 고침, 반론자 #47 고침, #54·#57은 위 "7단계 전" 목록.

- 상한: 이 기준(0단계 컨펌)에서 blocker·major 고친 회차 3회(r1·r2·r3, 3회째는 사용자 예외). r4 뒤 재확인 없음(사용자 결정). churn: 반론자 #3·#9·#26·#28 계열이 두 번 이상 새 형태로 다시 열림 — 사용자에게 올림(2026-12-01 두 번 물음)

### 2단계 요약 (1단계 끝 승인 대상)

- 원장: doc#100(형식 2), 일감 표에 아래 둘
- verify: `[verify] project`(ruff C901 ≤ 10 + harness 단위 시험) 그대로
- 모델: 구현 Codex gpt-6.2-sol(codex exec) 둘 다(A는 도구·스킬·견본으로 무게 큼, B는 작지만 경계 사례 많음). 리뷰어 Fable 5.2, 실행자 Sonnet 5.5, QA 판정 격리
- 겹침: A의 hook 연결 판정이 B의 `install.py` 동작(보존·복원·exit)에 기댐 → B 먼저, A가 B 위에서(병렬 없음)

| 일감 | 기능·AC | CP | 바꿀 경로(주) | depends_on |
| --- | --- | --- | --- | --- |
| B | F-PL-25 AC1~3 | — | `harness/install.py`, `harness/tests/test_f_pl_25_*.py`, `.claude-plugin/plugin.json`·두 번째 매니페스트(0.10.0) | 없음 |
| A | F-PL-24 AC1~17 | CP-28·29 | `tools/init/init.py`(새)·시험, `skills/init/SKILL.md`(새, S1~S5), `templates/docs/`·`templates/repo/`(새), `AGENTS.md`(시작 순서 1 예외), `STRUCTURE.md`(두 곳, 3.10 글자), `README.md`(절차 줄임·스킬 표), `rules/git-workflow.md`·`templates/user.toml`(README 번호) | B |

- merge 순서: 첫 문서 MR(doc#99) → B → A → 두 번째 문서 MR(4단계 시작 때 만듦) → 세 번째 문서 MR
- 6·7단계: 가짜 glab·임시 workspace로 구동(AC1~8·10~17), AC9만 시험 그룹 실제 GitLab(위 "7단계 실행 전" 목록을 고치고 사용자 승인 뒤)
- 설계@SHA: 1단계 끝 승인 기록 커밋

## 2. 워크 패키지 원장

진행 중 상태는 원장 issue(doc#100)에 있다. 2단계 보고 때 일감 표를 옮기고, 워크 패키지를 닫을 때 원장 일감 표 최종본으로 바꾼다.

| 유형 | 기능 ID | 저장소 issue | depends_on | 에이전트 | branch | MR | 단계 | 회차 | 상태 | 멈춤 사유 | 결과 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| feature | F-PL-25 | project#55 | 없음 | infra, Codex gpt-6.2-sol | feature/55-kimsj | !49 | 8 | 1 / 2 / 1 | merge | - | merge |
| feature | F-PL-24 | project#56 | project#55 | backend, Codex gpt-6.2-sol | feature/56-kimsj | !50 | 8 | 2 / 3 / 2 | merge | - | merge |

- 최종본(2026-12-02, 원장 doc#100 일감 표). AC ID를 테스트 이름에 씀: `test_f_pl_24_ac<n>_*`·`test_f_pl_25_ac<n>_*`(AC9는 구동 측정이라 시험 없음).

- 계약 확인: 해당 없음(저장소 하나, `project`)
- 원장 검사: `draft_gate.py --ledger-file <원장> --issue <project#55 사본> --issue <project#56 사본>` exit 0(2026-12-01). AC 판정 표 20행은 2단계 자리(판정 `미확인`, head는 기준 dev `ad148d5`)
- 기능 ID 라벨: F-PL-24·F-PL-25 그룹 라벨을 2026-12-01 만듦(doc!77·project#55·#56에 닮)
- 구현 모델 이유: 둘 다 Codex sol — A는 도구·스킬·견본으로 무게 큼, B는 작지만 경계 사례(보존·복원·실패 exit)가 많음
- 승인한 2단계 요약과 대조:

| 항목 | 요약 | 결과 | 같음/다름 |
| --- | --- | --- | --- |
| 일감 | B F-PL-25, A F-PL-24 | project#55(B)·#56(A) | 같음 |
| AC | B AC1~3, A AC1~17 | issue 완료 조건 표 같음, `ac_ids.py --issue-only` 둘 exit 0 | 같음 |
| AC ID가 두 issue에 걸침 | 0 | 0 | 같음 |
| depends_on과 merge 순서 | B → A, 첫 문서 MR 먼저 | #56 depends_on #55, merge doc!77 → #55 MR → #56 MR → 두 번째·세 번째 문서 MR | 같음 |
| 설계@SHA | 1단계 끝 승인 기록 커밋 | `74c5f6f0801278fd33b59180ddcefe3717dabe8e` | 같음 |
| verify·복잡도 | `[verify] project` | 같음(ruff C901 ≤ 10, 테스트는 `harness/tests/`에 둬 verify가 돎) | 같음 |
| 모델 | 둘 다 Codex sol | 같음 | 같음 |
| 바꿀 경로 | 요약 표 | B: 시험 파일 이름 `harness/tests/test_f_pl_25.py`, 두 번째 매니페스트 = `.codex-plugin/plugin.json`. A: `tools/init/`(디렉터리), 시험 `harness/tests/test_f_pl_24.py` | 같음(요약의 "시험"·"두 번째 매니페스트"를 실제 경로로 적음) |

## 3~4. 구현과 검수

- 하네스 결과 (저장소별, 4단계 실행자 `[verify] project`, 출처 `.runs/plugin-init/s4/4-project5*-verify.exit`·`*.verify.log`·`*-ac_ids.txt`·`*-stage_read.txt`): 저장소 `project` 하나. 쌓은 순서대로(project#56 branch는 #55 head `c33fcd9`를 merge한 `215d377`에서 이어짐).

| 일감 | 리뷰 뒤 head | verify exit | AC ID 검사 exit | 비고 |
| --- | --- | --- | --- | --- |
| project#55 F-PL-25 | `62e6ac0` → `c33fcd9` | 0 (시험 221) → 0 (시험 222) | 0 (테스트 AC 3개) | 구현 Codex gpt-6.2-sol |
| project#56 F-PL-24 | `215d377` → `2b5a40e` → `29059d4`(7단계 결함 수정 뒤) | 0 (248) → 0 (250) → 0 (251) | 0 (테스트 AC 16개) 세 번 | 구현 Codex gpt-6.2-sol, `stage_read.py` exit 0 세 번(지적 0건) |

- 요약 회의록: [4-project-summary](../meetings/2026-12-01-plugin-init/4-project-summary.md)
- 결과: project#55 r1 major 1·minor 2 → r2 깨끗(`끝남`), verify exit 0, Draft MR !49. project#56 r1 major 1(중복)·minor 7 → r2 깨끗(`끝남`), Draft MR !50. 7단계 첫 QA 반려 뒤 수정(`29059d4`) 리뷰 r3 깨끗(blocker·major 0, minor 4 기록), verify exit 0(시험 251)

호출 (리뷰어 Fable 5.2, 격리 호출, 도구 호출은 자기 보고. 원문은 `.runs/plugin-init/s4/raw/`, 구현 보고는 `s4/4-project5*-r1-fix-report.md`·`s7/7-project56-q1-fix-report.md`):

| 호출 (파일 이름) | 저장소 | 설계@SHA | 역할 | 모델 | 호출 방식 | 상태 |
| --- | --- | --- | --- | --- | --- | --- |
| `4-project55-review-r1.md` | project | `74c5f6f` | 리뷰어 | Fable 5.2 | 격리 | 실행됨 |
| `4-project55-review-r2.md` | project | `74c5f6f` | 리뷰어 | Fable 5.2 | 격리 | 실행됨 |
| `4-project56-review-r1.md` | project | `74c5f6f` | 리뷰어 | Fable 5.2 | 격리 | 실행됨 |
| `4-project56-review-r2.md` | project | `74c5f6f` | 리뷰어 | Fable 5.2 | 격리 | 실행됨 |
| `4-project56-review-r3.md` | project | `74c5f6f` | 리뷰어(7단계 결함 수정) | Fable 5.2 | 격리: scratchpad `bundle-r56-3` | 실행됨 |

지적 처리 (blocker·major 전부, minor는 묶음. 자세한 결정은 요약 회의록):

| # | 심각도 | 지적 (호출 #) | 응답 | 커밋·위치 | 기준 | 같음 표시 | 사용자 결정 문구 | 결론 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | major | #55 기존 `core.hooksPath`를 전역 포함 유효 값으로 읽어 로컬에 복원(r1 #1) | 고침(로컬만 읽음, 시험 `test_f_pl_25_ac2_global_value_not_copied_to_local`) | `c33fcd9` | F-PL-25 행 "저장소 로컬 git 설정" | r2 해소 | - | 끝남 |
| 2 | major | #56 작업 지도 기본 경로·구현 저장소 판정이 검증·쓰기·CI 안내에 중복(r1 #1) | 고침(한 함수씩으로 모음) | `2b5a40e` | 엔지니어링 원칙(중복) | r2 해소 | - | 끝남 |
| 3 | minor | #55 r1 2건·r2 1건 | 고침 1(root면 AC1 시험 건너뜀), 기록만 2(`core.precomposeunicode=false`는 바이트 그대로 복원하려는 구현 결정, Windows `os.getuid()` — verify는 macOS) | `c33fcd9` | - | - | - | 끝남 |
| 4 | minor | #56 r1 7건·r2 3건 | 고침 4(#2·#5·#6·#8), 시험만 1(#3), 기록만 2(#4·#7), r2 N1~N3 기록·해당 없음. 명세 문구(#2 → 3.3, #7 → 3.2·AC15)와 설계에 추가한 결정(#3·#4·#8)은 두 번째 문서 MR에서 [F-PL-24](../design/project-plugin/F-PL-24.md) 3.2·3.3·7절에 맞춤 | `2b5a40e` | - | - | - | 끝남 |
| 5 | minor | #56 r3 4건(수정을 지키는 시험이 `connect_hooks` 쪽엔 없음, 인자끼리 경로 문자열 비교가 남음, 하드링크 `project.config`도 연결로 봄, macOS 밖에서는 새 시험이 결함을 못 잼) | 기록만 | `29059d4` | - | - | - | 끝남 |

## 5~7. MR, 구동·검증, QA

MR: project!49(#55 F-PL-25)·!50(#56 F-PL-24) 모두 Draft. 쌓인 순서 !49 ← !50이고, 6단계 구동과 7단계 QA는 쌓인 맨 위 !50 head에서 한 번에 돌림(원장 `### MR별 판정 head`: !49 `29059d4` 갈음, !50 `29059d4` 같음). 실행자 Sonnet 5.5, QA 판정 격리 호출. 재QA 판정 원문 `.runs/plugin-init/s7b/raw-7-qa-judge.md`.

7단계 전 QA 시나리오 고침(1단계 "7단계 실행 전 반드시 고칠 것"): 반론자 r4 #48~#57을 고친 뒤 QA 재확인 3회. r2에서 수정 상한을 넘어 사용자 결정 2026-12-01 "허용 목록으로 3회째 수정"·분량 17,000자 예외(상한 15,000자), r3에서 blocker·major 해소, minor M1은 마스터가 고침([요약 회의록](../meetings/2026-12-01-plugin-init/4-project-summary.md) 마지막 절). B3 실제 GitLab 쓰기는 그 뒤 사용자 승인 2026-12-01 "승인, 그룹은 남김".

| 기능 ID | AC ID 또는 시나리오 # | 실행 방법 (명령) | 결과 | 판정 |
| --- | --- | --- | --- | --- |
| F-PL-25 | AC1·AC2·AC3 | `[verify] project` + `ac_ids.py --issue --verify-log`(4단계 실행자, `c33fcd9`, 판정 head `29059d4`의 verify에서도 같은 시험 통과) | 테스트 1·5·1개 통과, verify exit 0, AC ID 검사 exit 0 | 통과 |
| F-PL-25 | AC3, qa #14·#15·#17 | F-PL-24-qa.md B4(`29059d4`) | 두 매니페스트 0.10.0, 기준 판 0 | 통과 |
| F-PL-24 | AC1~AC8·AC10~AC17 | 같은 verify + AC ID 검사(`29059d4`, 4단계 r3) | 테스트 AC 16개 통과, verify exit 0(시험 251), AC ID 검사·`stage_read.py` exit 0 | 통과 |
| F-PL-24 | AC1·AC2·AC4, qa #1~#5 | F-PL-24-qa.md B1·B2(가짜 glab·임시 workspace) | 첫 QA(s7, `2b5a40e`)에서 한글(NFC) workspace 경로에 `문서 저장소가 git 아님` exit 2 → 수정 뒤 재QA(s7b, `29059d4`) 만든 파일 11/11, 두 번째 실행 만듦 0·건너뜀 11 | 통과 (1회 반려 → 재QA) |
| F-PL-24 | AC8·AC9, qa #6~#11 | F-PL-24-qa.md B3, 시험 그룹 실제 GitLab(재QA s7b, 사용자 승인 뒤) | 시험 그룹을 private으로 만들고 남김, 측정 전 k=0, 승인 원문 세 줄 → 2회차 라벨 5 만듦 → 같은 승인으로 다시 돌려 쓰기 0 → 이번에 만든 라벨만 지움(k_end=0) | 통과 |
| F-PL-24 | AC13, qa #12·#13 | F-PL-24-qa.md B4 grep(`29059d4`) | 과제 값이 견본·만든 파일에 0, 대조 양성 | 통과 |
| F-PL-24 | AC15, qa #14~#17 | F-PL-24-qa.md B4(`29059d4`, 기준 판 `ad148d5` 대조) | 헌법 예외 한 줄·README·STRUCTURE·SKILL.md 다섯 문장 기대대로, 기준 판 0 | 통과 |

재QA 결론: 시나리오 17행 모두 통과, AC 20개 모두 통과, 결함 0·미확인 0.

반려 (원장 반려 이력 요약, 회고에서 원인 분류를 본다):

| 기능 ID | 회차 | 원인 분류 | 돌아간 곳 | 처리 |
| --- | --- | --- | --- | --- |
| F-PL-24 | 1 | 구현 결함 (blocker): `is_git_repo`가 `git rev-parse --show-toplevel`(macOS NFD)과 경로를 글자로 비교 | 3단계(project#56 같은 branch) | `29059d4`에서 같은 파일 비교(samefile)로 고치고 시험 추가 → 4단계 r3 깨끗(minor 4 기록) → verify exit 0(시험 251) → 재QA(s7b) 17행·AC 20 통과, 결함 0 |

- 재QA 판정자 재사용 (명령, 두 SHA, exit code, 재사용한 호출): head가 `2b5a40e` → `29059d4`로 바뀌어 시나리오 전체를 새 head에서 다시 돌림(s7b, verify exit 0). QA 판정은 새 묶음(scratchpad `bundle-q7`)으로 다시 부름(재사용 없음)
- 비용 상한: 2026-12-02 $130 → $160 사용자 승인
- minor follow-up (사용자 허락): 없음. follow-up 후보(사용자 허락 전): 셋팅 도구의 라벨 검색이 이름마다 첫 페이지만 봄 — 이름이 똑같은 라벨이 다음 페이지에 있으면 있는 라벨을 만들 라벨에 올림(승인 호출 재조회에서도 안 보이면 POST 실패 줄, 일부만 보이면 `승인과 다름`, 모두 보이면 보고 줄 없음)(산출물 리뷰 r1 #7, 코드는 고치지 않고 산출물 3종에 알고 두는 한계로 적음) / 확인한 것: AC 20개 판정 통과(실패 0·미확인 0·면제 없음), B3 실제 라벨 만들기·지우기 / 확인하지 않은 것: macOS 밖 실행(리뷰 r3 #4), 실제 대화에서 스킬이 다섯 단계를 따르는지(AC15 정적 측정의 한계, 4단계 리뷰어가 SKILL.md로 확인), 하드링크 `project.config`(리뷰 r3 #3, 기록만)
- 영역 산출물 (건드린 영역마다, 7단계 판정 head 기준, 두 번째 문서 MR): project-plugin — `architecture`(기준, 1, 2, 3)·`programs`(기준, 2, 3, 4)·`manual`(기준, 1, 2)·`unit-tests`(기준, 결과: `trace.py unit-tests` 행 19개, 두 issue 모두 exit 0) 갱신함, `screens`·`database` 안 함(이 영역에 화면·데이터베이스가 없고 이번 diff에도 없음). 인수인계서 `handoff.md` 갱신함(갱신 줄, 2절 그림·Plugin 행, 3절, 4절). 기능 명세 [F-PL-24](../design/project-plugin/F-PL-24.md) 3.2·3.3·AC15·7절을 구현에 맞춤. 리뷰 결과: 반론자 Codex gpt-6.2-astra 격리 호출(scratchpad `bundle-del1`, 원문 `.runs/plugin-init/s7b/raw-del-challenger-r1.md`) r1 blocker 1·major 6·minor 5, 버린 지적 4. 처리는 아래 표. `manual.md` 운영자 절 바뀜 → 실행자 띄움 결과: 2026-12-02 실행자(Sonnet 5.5)가 `29059d4`로 manual 2절대로 가짜 workspace·HOME·가짜 glab에서 돌림. init 1회차 exit 0(파일 만듦·hook 연결·승인 원문 세 줄), 2회차 모두 건너뜀, 같은 보고 경로는 `보고 파일 있음` exit 2, `install.py` 걸기·풀기 exit 0, 기존 `core.hooksPath` 보존·복원 확인. 막힌 곳 없음. Plugin 설치(README 2번)·화면 도구·봇 토큰은 미확인. 관찰(승인 원문 세 줄은 `--create-labels` 없이도 첫 실행에 나옴, `[plan]` 자리 표시자와 `[git] identity` 주석은 사람 몫 줄로 남음, 걸려 있는 동안 저장 키 `null`은 원래 값 없음 표지)은 manual에 반영. 증거 `.runs/plugin-init/s7b/man/`

산출물 리뷰 r1 지적 처리:

| # | 심각도 | 지적 | 응답 | 고친 곳 | 결론 |
| --- | --- | --- | --- | --- | --- |
| 1 | blocker | 인수인계서 제목·첫 문단·그림에 고객사 이름과 그룹명 | 기각(마스터) — 이 MR 전부터 있던 표기이고, 이 문서 저장소가 그 과제 자신의 문서이며 과제 `AGENTS.md`도 같은 이름을 쓴다. 데이터 규칙이 막는 것은 제품명·품번·로트 같은 원본 값이다 | 변경 없음 | 닫음 |
| 2 | major | `--remove` 범위: `repos` 전체를 돌고 저장 키 없는 저장소는 지금 로컬 `core.hooksPath`를 지움 | 고침(코드 동작 + 저장 키 `null` = 원래 값 없음 표지) | manual 2절 하네스 설치·해제 | 고침 |
| 3 | major | 첫 절차에 문서 git 저장소·`repos`·Python 3.11 준비 빠짐 | 고침(셋팅 시작 못 함 메시지와 이음) | manual 2절 새 과제에 붙이기 | 고침 |
| 4 | major | 2회차 보고는 커밋 안내가 빠지고 `다름`은 남음 | 고침(커밋할 파일은 첫 보고에서) | programs 2절 초기 셋팅 도구·3절 설명, manual 2절 초기 셋팅 돌리기 | 고침 |
| 5 | major | exit 0·1 설명이 코드와 다름 | 고침(다른 실패가 있으면 exit 1, exit 1이어도 파일·일부 라벨 남음, `실패 새 project.toml 확인` 뒤 끝남, `만듦 라벨`·`실패 라벨` 함께) | manual 1절 상태·예외 두 행 | 고침 |
| 6 | major | 사람 승인(스킬)과 도구 검사 구별 안 됨 | 고침(도구는 승인 인자 셋을 지금 조회와 비교만, 라벨은 집합 비교·순서 무관, 첫 보고 상태 안 봄) | architecture 1절 단락·용어 | 고침 |
| 7 | major | 라벨 검색이 첫 페이지만 봄 | 알고 두는 한계로 적음, 코드는 그대로(위 follow-up 후보) | architecture 2·3절, programs 2·3절, manual 1절 | 고침(문서) |
| 8 | minor | "기본 문서 넷"에 작업 지도 조건 | 고침 | architecture 1·2절, programs 2절 | 고침 |
| 9 | minor | 시퀀스 그림에 라벨 0개 분기 없음 | 고침(`GET user`는 없는 라벨이 있을 때만, 0개면 승인·2회차 없음) | programs 3절 | 고침 |
| 10 | minor | 단위 테스트 결과 열 범례 없음 | 고침(`통과 / 실패 / 뺀 것`, `있음`·`실패`·`없음`·`미확인`) | unit-tests 결과 | 고침 |
| 11 | minor | 운영자 절 따라 셋팅한 결과 미확인 | 실행자 결과로 채움(위) | 이 기록 | 고침 |
| 12 | minor | Mermaid 결정 노드 `--`로 시작 | 고침(따옴표로 감쌈, 기존 `C{--raw?}` 포함) | programs 3절 | 고침 |
- project!49 (#55 F-PL-25): 산출물 갱신함 — 하네스 설치의 이전 hook 경로 보존·복원과 실패 exit, 매니페스트 0.10.0(`architecture` 2·3, `programs` 2·3·4, `manual` 1·2, `unit-tests` 결과 3행)
- project!50 (#56 F-PL-24): 산출물 갱신함 — 셋팅 스킬·도구·과제 문서 견본·헌법 예외·README 절차(`architecture` 1·2·3, `programs` 2·3·4, `manual` 1·2, `unit-tests` 결과 16행, 인수인계서). `screens`·`database`는 안 함 — 화면·데이터베이스 없음

- 산출물 리뷰 r2~r4: r2 #4 새 형태·새 minor 3 → 고침, r3 상한 → 사용자 2026-12-02 "예외로 3회째 수정" → r4 `끝남`(요약 `meetings/2026-12-01-plugin-init/7-deliverables-summary.md`). 비용 상한 2026-12-02 "상한 $160으로 올리고 계속".

## 8. merge

- merge한 사람·날짜, 순서: 사용자 2026-12-02, doc!77 → project!49(merge commit 54c31dd) → project!50(112511c) → doc!79(05d316f). 모두 merge commit(squash 아님), issue project#55·#56·doc#99·#102 닫힘, source branch 삭제 확인 / 인수인계서: 갱신함(doc!79)
- merge 뒤 검증: project 112511c에서 `[verify] project` exit 0(harness 164·plan 73·wbs 14), `ac_ids.py` project#55 exit 0(AC 3)·#56 exit 0(AC 16). 54c31dd 조상 확인 exit 0. 원장 `### merge 뒤 검증`
- 통합 테스트: 미실시

결과 데모 (merge 지점 안, 판정 칸을 바꾸지 않음):

| 과업 | 장면 ID | 본 것 | 사용자 문구 |
| --- | --- | --- | --- |
| 새 과제 초기 셋팅 한 번에(명세 1절) | 화면 없음 — 명령과 출력 | 판정 head 29059d4, 가짜 workspace·가짜 glab에서 `init.py` 1회차 exit 0(기본 문서 5·지시 파일 2·개인 설정 2 만듦, hook 연결 2, 승인 원문 세 줄, 사람 몫 줄), 2회차 9개 `건너뜀`. 실제 GitLab B3 결과(라벨 5 만들고 재실행 쓰기 0, 만든 것만 지움) | "응 doc 77, project 49/50 머지 진행했어" |

## 측정

사람 개입:

| 시점 (단계) | 무엇 | 요청한 때 | 답한 때 (대기) |
| --- | --- | --- | --- |
| 0 | 착수안 컨펌 "컨펌 (Recommended)" | 12-01 | 12-01 |
| 1 | 리뷰 상한 예외 "예외로 3회째 수정", "명세만 고치고 1단계 끝", 1단계 끝 승인 "승인, #17도 이대로" | 12-01 | 12-01 |
| 2→3 | "시작!" | 12-01 | 12-01 |
| 7 전 | QA 시나리오 상한 예외 "허용 목록으로 3회째 수정", 분량 "17,000자까지 허용" | 12-01 | 12-01 |
| 7 | ⚠ 실제 GitLab 쓰기 "승인, 그룹은 남김" | 12-01 | 12-01 |
| 7 끝 | 비용 상한 "상한 $160으로 올리고 계속" | 12-02 | 12-02 |
| 산출물 | 리뷰 상한 예외 "예외로 3회째 수정" | 12-02 | 12-02 |
| Draft 게이트 | 갈음 "갈음 승인, Draft 해제" | 12-02 | 12-02 |
| 8 | merge doc!77·project!49·!50, doc!79 | 12-02 | 12-02 |
| 9 | 회고 승격 4건 선택, 원문 휴지통 | 12-02 | 12-02 |

| 저장소 issue | 구현 실행 / 리뷰 수정 / QA 반려 | 멈춤 (사유, 바꿀 경로 밖 포함) |
| --- | --- | --- |
| project#55 | 1 / 1 / 0 | 없음 |
| project#56 | 1 / 1 / 1(구현 결함: 한글 NFD 경로) | 없음 |

리뷰 회차와 종료 사유:

| 리뷰 대상 | 기준 | 회차 (blocker·major를 고친 회차) | 작은 변경 | 종료 사유 |
| --- | --- | --- | --- | --- |
| 1단계 설계 | 설계 v0·명세 | 4 (3) | 해당 없음 | 사용자 결정(3회째 예외 뒤 "명세만 고치고 1단계 끝") |
| 7단계 전 QA 시나리오 고침 | F-PL-24-qa.md | 3 (2) | 아님 | 사용자 결정(3회째 예외) 뒤 깨끗한 라운드(minor M1 마스터 고침) |
| 4단계 project#55 | F-PL-25 행 | 2 (1) | 해당 없음 | 깨끗한 라운드 |
| 4단계 project#56 | F-PL-24 | 2 (1) + QA 결함 수정분 1 | 해당 없음 | 깨끗한 라운드 |
| 영역 산출물 | 판정 head 29059d4 | 4 (3) | 아님 | 사용자 결정(3회째 예외) 뒤 깨끗한 라운드 |

- 버린 지적: 산출물 r1 #1 blocker(고객 식별 표기) 기각 — 기존 과제 자신의 표기, 반론자 r2 "반박할 근거 없음". 반론자가 스스로 버린 지적은 원문 표에 있음.
- 사용자에게 넘긴 지적: 위 사람 개입 표의 상한 예외 3건.

호출별 모델과 격리:

| 호출 | 모델·effort | 채택된 지적 수 | 호출 방식 | 격리 |
| --- | --- | --- | --- | --- |
| 1단계·산출물 반론자 | Codex gpt-6.2-astra high | 산출물 15(기각 1) | `codex exec -s read-only` | 묶음 bundle-del1~4, 규칙 사본 4,134~7,626자 |
| 4단계 리뷰어 | Fable 5.2 | #55 3, #56 8+3+4(minor) | council-isolated | 묶음 bundle-r55-*, bundle-r56-1~3 |
| QA 시나리오 재확인 | Opus 5.5 | Q1·Q2·N1·N2·M1 | 직접 읽기 | — |
| 7단계 QA 판정 | Opus 5.5 | 0(결함 없음) | council-isolated | bundle-q7(코드 없음) |
| 구현 | Codex gpt-6.2-sol medium | — | `codex exec -s workspace-write` | — |
| 실행자 | Sonnet 5.5 | — | runner | — |
| 산출물 작성 보조 | Opus 5.5 | — | general-purpose | — |

마스터가 읽은 규칙: 단계 파일 3-5-build·6-7-verify·deliverables·draft-gate·8-9-close(기록 0절 SHA ad148d5 판본). `wc -m` 합은 재지 않음.

하위 에이전트 토큰: 툴 표시값 합 약 2.3M(산출물 작성 보조 약 0.63M, 리뷰어·QA 각 35~120k, 실행자 각 16~50k). Codex 호출 토큰은 Codex 쪽 기록.

보고만 단계 뒤 재작업:

| 단계 (2·5·7) | 뒤에서 발견한 이상 | 발견 단계 | 재작업 |
| --- | --- | --- | --- |
| 5 | Draft MR !50 head가 7단계 결함 수정으로 바뀜 | 7 | 3→4(바뀐 부분)→6·7 전체 |

놓친 결함:

| 결함 | 심각도 | 찾은 단계·사람 | 놓친 리뷰·QA | 그 범위에 있었나 |
| --- | --- | --- | --- | --- |
| 한글(NFC) workspace에서 `문서 저장소가 git 아님` | blocker | 7단계 QA 실행(실행자) | 4단계 리뷰 r1·r2, 단위 시험(ASCII 임시 경로) | 있었음(경로 비교 코드가 diff 안) |

어긴 지시문: 없음 — 확인한 범위: 커밋 메시지 형식(하네스가 막은 `merge:` 1건은 고쳐 다시 커밋, 우회 없음), push·merge 주체, 실제 GitLab 쓰기 승인, 토큰 출력 검사(게시 전 `glpat-` 0).

## 비용

| 단계 | 마스터 모델 (effort) | 하위 에이전트 (역할: 모델) | 비용 (`추정`) | 누적 | 상한 칸 | 메모 |
| --- | --- | --- | --- | --- | --- | --- |
| 0~2 | Opus 5.5 | 반론자: Codex astra, 테크 리드·리뷰: Fable, QA: Opus | 약 $70 | 약 $70 | $130 | |
| 3~5 | Opus 5.5 | 구현: Codex sol, 리뷰어: Fable, 실행자: Sonnet | 약 $20 | 약 $90 | $130 | |
| 6~7 | Opus 5.5 | 실행자: Sonnet, QA: Opus, 시나리오: Opus | 약 $20 | 약 $110 | $130 | 상한 접근 → 사용자 "상한 $160으로 올리고 계속"(원장 계획 변경) |
| 7 산출물·8 | Opus 5.5 | 작성 보조: Opus, 반론자: Codex astra, 실행자: Sonnet | 약 $25 | 약 $135 | $160 | |
| 9 | Opus 5.5 | — | 약 $3 | 약 $138 | $160 | |

## 9. 회고와 승격

- 승격 대기에서 조건이 찬 항목: 없음(이번에 확인한 범위에서)
- 검사 승격 후보: 4단계 리뷰 표 "검사 승격 후보: 없음"
- 원문 삭제: 실행 폴더 `.runs/plugin-init` 파일 2,493개·17M, 요약 회의록 `1-summary`·`4-project-summary`·`7-deliverables-summary`에 결정 표가 있음. 사용자 2026-12-02 "휴지통으로 옮김 (Recommended)" → `~/.Trash/runs-plugin-init-20261202`
- 마스터 기본 모델: Opus 유지. 산출물 작성 보조(Opus, 약 0.63M 토큰)가 가장 컸다 — 다음엔 산출물 첫 판을 마스터가 직접 쓰거나 Sonnet으로 내리는 것을 검토.

| 후보 | 승격 대상 | 결정 |
| --- | --- | --- |
| git 출력 경로는 같은 파일 판정으로 비교, 경로 도구 시험에 한글 workspace | 하네스 또는 구현자 규칙 | 승격 — project#57 (사용자 선택) |
| 실제 외부 쓰기 차단 래퍼는 허용 목록으로 | 과제 문서(QA 시나리오 작성법) | 승격 — project#58 (사용자 선택) |
| 3-5-build.md 깨진 링크 | bugfix | project#59 (사용자 선택) |
| init 라벨 검색 첫 페이지만 | follow-up | project#60 (사용자 선택) |
