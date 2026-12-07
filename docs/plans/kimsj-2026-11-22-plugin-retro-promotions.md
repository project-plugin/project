# Plugin 회고 승격 12건 (plugin-retro-promotions)

- 상태: `completed`
- GitLab 마일스톤: `plugin-retro-promotions` (2026-11-22 ~ 2026-11-24) / 작성자: kimsj
- 바뀐 설계 문서: (1단계) / 회의 폴더: [meetings/2026-11-22-plugin-retro-promotions/](../meetings/2026-11-22-plugin-retro-promotions/)
- 돌린 작업 방식: `project` 커밋 `45d3195` (plugin-fixed-1, 판 고정 대조 "같음")

## 0. 안건 검토

- 안건: [project#39](https://gitlab.am.micube.dev/kimsj/project/-/issues/39) → 요청서 [briefs/2026-11-22-plugin-retro-promotions.md](../briefs/2026-11-22-plugin-retro-promotions.md). 사용자 "project#39 Plugin 마일스톤 시작해", 요청서 확인 "이대로 진행 (권장)"
- 단계: L2 검증 — 이유: 사용자가 회고에서 승격 목록을 확정해 가져옴. 디자이너 에이전트 신설·날짜·비용 절차 신설이 새로 정할 것
- 사용자가 단계를 바꿨나: 아니오 / 진행 중 올림: 없음
- GitLab 주체: glab kimsj / push kimsj (봇 토큰 설정 없음, `user.toml`에 `agent_token_item` 없음)
- 회의 리포트 (L2): [report.md](../meetings/2026-11-22-plugin-retro-promotions/report.md)
- 사용자 컨펌: 2026-11-22 "컨펌 (권장)". 함께 정함: 범위 "한 마일스톤에 모두 (권장)", 비용 상한 "$150", R8 "색 보존 줄이기 (권장)", R10 "일반화해 Plugin에 (권장)", due_date "2026-11-24 (권장)"

### 착수안

- 결론: blocker 0, 대안 다툼 없음 → L3로 올리지 않음. ADR은 1단계 3문 표에서 R1·R11 붙는 개념을 보고 다시 판단(테크 리드 "필요 없음", 반론자 "가능성 남음")
- 범위: R1~R12 / 안 하는 것: 승격 대기 "동시 구현 상한", project#39 "관찰로만 남긴 것" 4건

| 기능 (개정) | 깊이 | 담는 요구 |
| --- | --- | --- |
| F-PL-03 검사 스크립트 | 깊음 | R3 A5 사슬, R4 issue만 검사, R7 bundle 이미지 자산(isolation 표 포함) |
| F-PL-06 시나리오 작성 | 깊음 | R2 대조 줄 표기와 검사 |
| F-PL-13 품질 축·UX | 깊음 | R1 디자이너 에이전트·워크스루 호출, R8 shoot.py 색 보존 줄이기, R10 장면 대조 겹침 패널 내부 배치 |
| F-PL-05 원장 | 얕음 | R5·R6 날짜(착수안에 날짜·컨펌, 원장 형식 번호 그대로) |
| F-PL-12 진행 방식 | 얕음 | R11 단계 경계 비용 대조·넘으면 멈춤(예외) |
| F-PL-10 에이전트 | 얕음 | R9, R12(구현자·실행자·디자이너) |

- 완료 조건 초안과 검증: `verify`(ruff·harness 단위 테스트), `stage_read.py` 분량 exit 0, draft_gate 사슬 스냅숏 사례(순환·조회 실패·다른 저장소), ac_ids issue만 검사로 지난 형식 실수 3건 재현, bundle 이미지 자산 시험, 시나리오 대조 줄 검사를 기존 QA 시나리오에 돌려 손으로 센 수와 대조, 합성 시안 shoot.py → PPT ≤ `[data] max_file_mb`·토큰 색 유지, 디자이너 에이전트 툴 확인 시험
- 진행 순서: 1단계 명세 개정 6건·3문 표·분량 나누기 계획 → 리뷰(반론자 격리·QA) → 2단계 project 저장소 issue 2~3개
- 예상 비용: 약 $130 (추정), 상한 $150. 단계 경계마다 누적 추정 대조(R11 손 적용)
- 마일스톤: `plugin-retro-promotions`

검토 결과: [report.md](../meetings/2026-11-22-plugin-retro-promotions/report.md) 결정 표 11행.

## 1. 설계

- 설계 문서: `design/project-plugin/F-PL-{03,05,06,10,12,13}.md` 끝 "plugin-retro-promotions 개정" 절 / 작성자 마스터(Opus 5.5) / 리뷰어 반론자(Fable 5.2 high, 격리), QA(Opus 5.5 medium, 직접)
- 기능 ID와 깊이:

| 기능 ID | 깊이 | 설계 문서 | 테스트 이름에 ID 사용 |
| --- | --- | --- | --- |
| F-PL-03 | 깊음 | [F-PL-03 10절](../design/project-plugin/F-PL-03.md) | 예 |
| F-PL-06 | 깊음 | [F-PL-06 9절](../design/project-plugin/F-PL-06.md) | 예 |
| F-PL-13 | 깊음 | [F-PL-13 9절](../design/project-plugin/F-PL-13.md) | 예 |
| F-PL-05 | 얕음 | [F-PL-05 9절](../design/project-plugin/F-PL-05.md) | 해당 없음 (grep만) |
| F-PL-12 | 얕음 | [F-PL-12 9절](../design/project-plugin/F-PL-12.md) | 해당 없음 (grep·명령) |
| F-PL-10 | 얕음 | [F-PL-10 9절](../design/project-plugin/F-PL-10.md) | 해당 없음 (grep) |

- AC 표·QA 시나리오: 각 명세 AC 표, `F-PL-*-qa-retro.md` 여섯 (QA 측정 가능성 확인: 예, `wc -m` 5,504 / 4,895 / 7,676 / 4,099 / 7,808 / 12,230)
- 설계 미정 (사용자에게 물은 것): 리뷰 상한 넘음 → "한 번 더 고침 (권장)", 디자이너 툴 확인 시험 → "시험 빼고 지시문으로 (권장)" (2026-11-22) / 설계에 추가한 결정: R8 크기 확인은 PPT 파일·`size_check.py`, 비용 절차는 기록 템플릿, GitLab 주체 확인 항목을 Git 절차 6절로 옮김, `shrink.py` 분리, `shoot.py --raw`
- 변경 예상 지점: 없음 / ADR: 대상 없음 (I·K 추가·삭제·뜻 변경 없음, F-PL-12·13 개정 절)
- 갈린 판단과 마스터 권고: 지난 시나리오 손셈(N8) 기록만 — 지금 비용 0 / 예상 변경 비용 작음 / 기록만
- 리뷰 기준: 착수안 컨펌 2026-11-22 "컨펌 (권장)"
- 실제로 부른 모델: Fable 5.2(반론자), Opus 5.5(QA·마스터), Sonnet 5.5(시나리오 작성)
- 요약 회의록: [1-summary.md](../meetings/2026-11-22-plugin-retro-promotions/1-summary.md)
- 1단계 끝 승인: 2026-11-22 "이대로 승인 (권장)"(r4 반영판 재확인 없이), 2단계 요약 [2-plan.md](../meetings/2026-11-22-plugin-retro-promotions/2-plan.md)

호출:

| 호출 (`raw/` 파일 이름) | 역할 | 모델·effort | 호출 방식 | 상태 |
| --- | --- | --- | --- | --- |
| 1-qa-scenario-r1.md | QA 시나리오 작성 | Sonnet 5.5 | 직접 읽기(같은 컨텍스트로 r1~r4 고침) | 실행됨 |
| 1-challenger-r1.md | 반론자 | Fable 5.2 high | 격리: bundles/1-challenger-r1 | 실행됨 |
| 1-qa-r1.md | QA | Opus 5.5 medium | 직접 읽기 | 실행됨 |
| 1-challenger-r2.md | 반론자 | Fable 5.2 high | 격리: bundles/1-challenger-r2 | 실행됨 |
| 1-qa-r2.md | QA | Opus 5.5 medium | 직접 읽기 | 실행됨 |
| 1-challenger-r3.md | 반론자 | Fable 5.2 high | 격리: bundles/1-challenger-r3 | 실행됨 |
| 1-qa-r3.md | QA | Opus 5.5 medium | 직접 읽기 | 실행됨 (깨끗, minor 1) |
| 1-challenger-r4.md | 반론자 | Fable 5.2 high | 격리: bundles/1-challenger-r4 | 실행됨 |

격리 확인: 반론자 네 호출 모두 tool_use 입력에 묶음 경로가 있음(밖 0).

지적 처리: 결정은 [1-summary.md](../meetings/2026-11-22-plugin-retro-promotions/1-summary.md) 결정 표가 원본. 고침 회차 r1·r2(상한 2) → r3 상한 넘음, 사용자 "한 번 더 고침 (권장)" → r4 major 2(P1·Q1) 고침 `bdc2f44`, 재확인은 1단계 끝 승인에서 사용자가 정함.

## 2. 마일스톤 원장

진행 중 상태는 원장 issue(<문서 저장소>#n)에 있다. 2단계 보고 때 일감 표를 옮기고, 마일스톤을 닫을 때 원장 일감 표 최종본으로 바꾼다.

최종본(원장 doc#67, 2026-11-24). AC ID를 테스트 이름에 씀: F-PL-03·06·13 예(`test_f_pl_<nn>_ac<n>_*`), 나머지는 QA 시나리오 AC라 해당 없음.

| 유형 | 기능 ID | 저장소 issue | depends_on | 에이전트 | branch | MR | 단계 | 회차 | 상태 | 멈춤 사유 | 결과 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| feature | F-PL-03, F-PL-06 | project#40 | 없음 | backend, Opus 5.5 | `feature/40-kimsj` | !35 | 8 | 4 / 3 / 0 | merge | - | 완료 |
| feature | F-PL-03, F-PL-05, F-PL-06, F-PL-10, F-PL-12, F-PL-13 | project#41 | 없음 | 없음, Opus 5.5 | `feature/41-kimsj` | !36 | 8 | 2 / 1 / 0 | merge | - | 완료 |
| feature | F-PL-13 | project#42 | 없음 | frontend, Sonnet 5.5 | `feature/42-kimsj` | !37 | 8 | 3 / 2 / 0 | merge | - | 완료 |

- 원장: doc#67 (일감 표·AC 판정 표 23행 채움, 본문 대조 같음). 저장소 issue 본문 AC 표 형식: `ac_ids.py` 합성 verify 로그로 #40·#42 형식 오류 없음(결과 없음은 구현 전이라 정상), #41 `해당 없음` exit 0
- 계약 확인: 해당 없음(한 저장소)
- 승인한 2단계 요약과 대조:

| 항목 | 요약 | 결과 | 같음/다름 |
| --- | --- | --- | --- |
| 저장소 issue 수 | 셋 (a·b·c) | project#40·#41·#42 | 같음 |
| 구현자 모델 | a Opus, b Opus, c Sonnet | 같음 | 같음 |
| AC 배정 | F-PL-06-AC17은 (b) | (a) project#40 — scenario_ctrl.py를 실제 시나리오에 돌리는 AC라 스크립트 issue에 둠 | 다름 — 사용자 2026-11-22 "옮긴 대로 진행 (권장)" |
| 경로 겹침 | 없음 | 없음(테스트 파일을 issue마다 나눔) | 같음 |
| depends_on과 merge 순서 | 없음, a → b → c | 없음, doc#66 → #40 → #41 → #42 | 같음 |
| AC ID가 두 issue에 걸침 | 0 | 0 | 같음 |


## 3~4. 구현과 검수

- 하네스 결과 (저장소별), 요약 회의록 링크, 호출 표와 지적 처리 표(1절 형식에 저장소·`설계@SHA` 칸을 더함):

- 하네스 결과: project 저장소 verify(`uvx --offline ruff@0.17.5 check …` + `python3 -m unittest`, 사용자 결정으로 `python3`) — #40 r4 `806f382` exit 0, #41 r2 `69e388a` exit 0, #42 r3 `8c03bb7` exit 0. AC ID 검사 #40·#42 exit 0, #41 테스트 AC 없음
- 요약 회의록: [4단계 코드 리뷰 요약](../meetings/2026-11-22-plugin-retro-promotions/4-review-summary.md) (두 번째 문서 MR)
- 리뷰 회차: #40 리뷰어 r1~r3(Opus 격리), r2 blocker(`allow_globs`가 보호 자산을 엶 → 명세 보충 `d3f7177`·코드 `f3e0e8d`) 뒤 r3 깨끗함 / #41 r1 major 1 → r2 깨끗함 / #42 r1 major·r2 minor → r3 깨끗함. 모두 상한 안
- 명세 보충(4단계): `184ce59`(F-PL-06 행 번호 정수 아님 exit 2), `e56a85f`(F-PL-13 size_check 설정 찾기), `d3f7177`(F-PL-03 자산 allow 예외 없음, F-PL-06 표 형식 오류)

## 5~7. MR, 구동·검증, QA

| 기능 ID | AC ID 또는 시나리오 # | 실행 방법 (명령) | 결과 | 판정 |
| --- | --- | --- | --- | --- |
| F-PL-03·06 | AC41~44·06-AC16 (테스트) | 4단계 verify r4 (`806f382`) | 각 ok, ac_ids exit 0 | 통과 |
| F-PL-03·06 | 03-AC45, 06-AC15·17 | QA 시나리오 `F-PL-03/06-qa-retro.md` (`69e388a`·`806f382`) | QA r1 판정 a (격리) | 통과 |
| F-PL-05·10·12 | 05-AC14·15, 10-AC13·14, 12-AC13~16 | QA 시나리오 (`69e388a`) | QA r1 판정 b (격리) | 통과 |
| F-PL-13 | AC13~15·18·19 | QA 시나리오 (`69e388a`·`8c03bb7`) | QA r1 판정 c (격리) | 통과 |
| F-PL-13 | AC16·17 (테스트) | 4단계 verify r3 (`8c03bb7`) | 각 ok, ac_ids exit 0 | 통과 |

- 구동 측정 AC 0건. 원장 doc#67 AC 판정 표 23행 통과, [6~7단계 요약](../meetings/2026-11-22-plugin-retro-promotions/7-qa-summary.md)

반려 (원장 반려 이력 요약, 회고에서 원인 분류를 본다):

| 기능 ID | 회차 | 원인 분류 | 돌아간 곳 | 처리 |
| --- | --- | --- | --- | --- |

반려 없음(QA r1 결함 0).

- 재QA 판정자 재사용 (명령, 두 SHA, exit code, 재사용한 호출): 해당 없음(재QA 없음)
- minor follow-up (사용자 허락): 없음. merge 뒤 후속 한 줄(MB 환산 식 `_config.max_file_bytes`·`pre_commit.py` 두 곳, 실행 폴더 followups.md) / 확인한 것: Draft 게이트 세 MR exit 0(2026-11-24, 원장 #note_74333), Draft 해제 / 확인하지 않은 것: 매뉴얼 운영자 절 중 Draft 게이트 A5·`--clone`·비용 상한 행(GitLab 입력 필요, 미확인)
- 영역 산출물 (건드린 영역마다, 7단계 판정 head 기준, 두 번째 문서 MR): 영역, 문서별(`architecture`·`screens`·`programs`·`database`·`manual`·`unit-tests`) 갱신함(고친 절) / 안 함 + 이유, 리뷰 결과, `manual.md` 운영자 절 바뀜 → 실행자 띄움 결과
  - project-plugin (doc!51, `5b5fe87`·`90f337d`): architecture 갱신함(구성도·회의체·마일스톤·작업 규칙 행) / programs 갱신함(모듈 표·그림 셋·비용 대조) / manual 갱신함(기능 행·더한 것 표·상태·예외·운영자 절) / unit-tests 갱신함(trace 7행·출처 #40~#42) / screens 안 함 — 화면 없는 영역, diff에 이 영역 화면 없음 / database 안 함 — DB 없음
  - 리뷰: 반론자 r1(Opus 격리, 밖 호출 0) minor 10, 반영 뒤 재확인 없음(minor만) → 끝남
  - 운영자 절 실행자 띄움: 6행 돌림, 막힌 곳 6(설정 찾기 기준·시나리오 표 형식·issue 증거 칸·size_check exit·시안 준비·`--asset` 이름 겹침) → 매뉴얼에 보충(`90f337d`). 인수인계서 갱신함(2절 Plugin 행·3절 개정 목록)

## 8. merge

- merge한 사람·날짜, 순서: 사용자 2026-11-24 10:04~10:18 KST, doc!50(`5bcbe8e`) → project!35(`25622f4`) → !36(`a9a0ec0`) → !37(`934092d`) → doc!51(`63180c3`), 모두 merge commit. issue project#40·#41·#42·doc#66·doc#68 닫힘, source branch 지워짐
- merge 뒤 검증(실행자 Sonnet 5.5, merge commit마다): `25622f4` verify 0(89)·AC ID 0, `a9a0ec0` verify 0(89)·AC ID 0, `934092d` verify 0(91)·AC ID 0. 원장 `### merge 뒤 검증` 표, 보고 #note_74398
- 인수인계서: 갱신함(doc!51)
- 통합 테스트: 미실시

결과 데모 (merge 지점 안, [8단계](../stages/8-9-close.md#8-merge). 판정 칸을 바꾸지 않음):

| 과업 | 장면 ID | 본 것 | 사용자 문구 |
| --- | --- | --- | --- |
| QA 시나리오 "없음" 행 대조 짝 검사 (F-PL-06) | 화면 없음 — `scenario_ctrl.py` 합성 표 셋 (`806f382`) | 정상 exit 0, 표지 없는 `없다`·틀린 대조 짝 exit 1(걸린 행 출력), 행 번호 겹침 exit 2 | — |
| 저장소 issue 올리기 전 형식 검사 (F-PL-03) | 화면 없음 — `ac_ids.py --issue-only` 합성 issue 넷 | 테스트 AC 1개 exit 0, 해당 없음 줄 exit 0, 줄 빠짐·표 형식 틀림 exit 2 | — |
| 시안 PPT와 크기 확인 (F-PL-13) | 화면 없음 — `build-deck.js` 합성 시안 (`8c03bb7`) | PPT 만든 뒤 크기 확인, 설정을 못 찾으면 "크기 비교 안 함" | — |

데모는 merge를 부탁할 때(merge 전) 보임.
## 측정

회고에서 상한 수치·단계 판단 신호·승인 지점을 정하는 근거다.

사람 개입 (설계 미정 답, 시안 연결·확인, 면제, ⚠ 승인, 승인 지점, merge, 예외):

| 시점 (단계) | 무엇 | 요청한 때 | 답한 때 (대기) |
| --- | --- | --- | --- |
| 0 | 요청서 초안·범위·비용 상한 | 11-22 11:02 | 11:59 (57분) |
| 0 | R8·R10·일정·착수안 컨펌 | 11-22 12:16 | 12:31 (15분) |
| 1 | 리뷰 상한 넘음(한 번 더 고침)·디자이너 툴 시험 뺌 | 11-22 13:38 | 13:38 (0분) |
| 1 끝 | 1단계 끝 승인 | 11-22 14:00 | 14:24 (24분) |
| 2 | AC17 배정 다름(옮긴 대로) | 11-22 14:28 | 14:44 (16분) |
| 4 | verify를 python3로(AC16 skip) | 11-22 15:02 | 15:04 (2분) |
| 6~7 | 6~7 들어감 | 11-22 약 15:25 | 11-24 00:16 (사용자 자리 비움) |
| 7 | 산출물·Draft 게이트 진행 | 11-24 00:23 | 00:24 (1분) |
| 8 | merge 넷 | 11-24 약 00:45 | 01:04~01:05 (약 20분) |
| 8 | doc!51 merge | 11-24 약 01:08 | 01:18 (약 10분) |

(시각 UTC, 대화 기록의 질문 창·사용자 말 기준)

| 저장소 issue | 구현 실행 / 리뷰 수정 / QA 반려 | 멈춤 (사유, 바꿀 경로 밖 포함) |
| --- | --- | --- |
| project#40 | 1 / 3 / 0 | 없음 (r2 blocker로 명세 보충 `d3f7177`) |
| project#41 | 1 / 1 / 0 | 없음 |
| project#42 | 1 / 2 / 0 | AC16 skip → 사용자(verify python3) |

리뷰 회차와 종료 사유 (1단계 설계 리뷰, L1 재확인, 4단계 리뷰, 영역 산출물 리뷰마다 한 행):

| 리뷰 대상 | 기준 | 회차 (blocker·major를 고친 회차) | 작은 변경 (맞음 / 아님 / 해당 없음) | 종료 사유 (깨끗한 라운드 / 상한 / churn / 실행 안 됨 / 사용자 결정) |
| --- | --- | --- | --- | --- |
| 0단계 L2 검증 | 요청서 R1~R12 | r1 (반론자 Fable·테크 리드 Opus) | 해당 없음 | 착수안 컨펌 |
| 1단계 설계 | 명세 6·시나리오 6 | r1~r4 (major r1·r2·r4) | 아님 | 상한 넘음 → 사용자 "한 번 더 고침", r4 뒤 1단계 끝 승인(재확인 없이) |
| 4단계 #40 | 명세·verify `806f382` | r1~r3 (major r1, blocker r2) | 아님 | 상한 안 깨끗한 라운드(r3) |
| 4단계 #41 | 명세 `69e388a` | r1~r2 (major r1) | 아님 | 깨끗한 라운드 |
| 4단계 #42 | 명세·verify `8c03bb7` | r1~r3 (major r1) | 아님 | 깨끗한 라운드 |
| 7단계 QA | AC 23, 시나리오 6 | r1 | 해당 없음 | 깨끗한 판정 |
| 영역 산출물 | 판정 head 셋 | r1 (minor만) | 해당 없음 | minor만이라 재확인 없음 |

- 지적 수: 0단계 blocker 0·major 19·minor 14, 1단계 blocker 0·major 26, 4단계 blocker 1·major 6·minor 14, 7단계 결함 0·산출물 minor 10. 버린 지적은 각 요약 회의록 "버린 지적" 표
- 사용자에게 넘긴 지적: 1단계 상한 넘음(r3 major 2), 위 사람 개입 표
- 격리 호출: 반론자·4단계 리뷰어·QA 판정·산출물 반론자 모두 `bundle.py` 자료 묶음(스크래치패드 `bundles/`), `saveraw.py`로 tool_use 입력의 묶음 밖 경로 0(호출 기록 대조). 4단계 리뷰 묶음 하나는 규칙 사본 13,736자로 `bundle.py`가 막아 `review.md`를 빼고 다시 만듦
- 마스터가 읽은 규칙 `wc -m`: 미측정
- 하위 에이전트 토큰: 비용 표에 단계별 합으로 적음(호출별 표는 미작성)

- 지적 수: 버린 지적(사유별), `근거 미달`, 입력 파일을 일부만 읽은 호출(도구 호출 기록으로 잴 수 있을 때).
- 사용자에게 넘긴 지적: 지적, 종류(넘김 / 근거 미달 / 미확인 반증 / 같음 확인), 넘긴 때, 답한 때, 사용자 결정 문구.

호출별 모델과 격리 (한 모델로만 돌렸으면 "모델별 비교 없음"):

| 호출 | 모델·effort | 채택된 지적 수 | 호출 방식 | 격리 호출이면: 자료 묶음 경로, 위쪽 경로 검사 결과, 대조 방법 (호출 기록 / 자기 보고), 규칙 사본 `wc -m` |
| --- | --- | --- | --- | --- |

마스터가 읽은 규칙:

| 단계 | 읽은 파일 | `wc -m` 합 |
| --- | --- | --- |

하위 에이전트 토큰:

| 호출 (요약 #·원문 이름) | 역할 | 모델 | 토큰 (툴 표시값) |
| --- | --- | --- | --- |

보고만 단계 뒤 재작업 (ADR-007 다시 볼 조건):

| 단계 (2·5·7) | 뒤에서 발견한 이상 | 발견 단계 | 재작업 |
| --- | --- | --- | --- |
| 7 | 원장 일감 표 상태 `Draft MR (head …)`·MR `project!35` (스키마 밖), AC 행 측정값 칸에 증거 링크 없음(G7 23행) | 7 Draft 게이트 첫 실행 exit 2 | 원장 칸 고침, 증거 댓글 넷 올려 링크 |
| 7 | 원장 head 칸 백틱, `merge 뒤 검증` 절 빠짐, verify 로그 이름 형식 | 7 `trace.py unit-tests` 입력 오류 | 원장 고침, 로그 사본 이름 맞춤 |

놓친 결함 (이후 단계·사람이 찾은 결함 중 그 리뷰 범위에 있던 것, merge 전 diff에서 사람이 찾은 것 포함):

| 결함 | 심각도 | 찾은 단계·사람 | 놓친 리뷰·QA | 그 범위에 있었나 |
| --- | --- | --- | --- | --- |
| #40 `allow_globs` 예외가 `--asset` 보호 자산을 엶 | blocker | 4단계 리뷰 r2 | 1단계 설계 리뷰(명세에 예외 범위 없음) | 예 — 명세 빈칸, `d3f7177` 보충 |

그 밖: merge 전 사람 diff·데모에서 찾은 결함 0(2026-11-24 기준)

어긴 지시문 (필수. 0건이면 "없음 + 확인한 범위". 회고에서 관찰 파일(`[docs] observations`, [양식](observation.md))로 옮긴다):

| 지시문 (파일#절) | 어긴 곳 (단계, 기록 위치) | 무엇을 어겼나 |
| --- | --- | --- |
| milestone/stages/1-design.md "문서 MR은 1단계 리뷰가 끝남이 되고 1단계 끝 승인을 받으면 마스터가 Draft를 푼다" | 1 끝~7, doc!50 | 첫 문서 MR을 1단계 끝 승인 뒤 만들지 않고 7단계 뒤(Draft 해제 직전)에 만듦. merge 순서는 지켜짐 |
| milestone/templates/milestone-ledger.md 스키마 2 (일감 상태·MR 칸) | 5~7, 원장 doc#67 | 상태 칸에 `Draft MR (head …)`, MR 칸에 `project!35`. Draft 게이트가 잡음 |
| F-PL-12 3.3 G7 (통과 행 측정값 칸에 링크) | 4~7, 원장 doc#67 | 23행 모두 실행 폴더 파일 이름만 적고 링크 없음. Draft 게이트가 잡음 |
| milestone/templates/milestone-ledger.md (head 칸 40자, `merge 뒤 검증`·`반려 이력` 절) | 7, 원장 doc#67 | head 칸 백틱, 두 절 빠짐. `trace.py`가 잡음 |

## 비용

단계가 끝날 때 적는다(회고에서 마스터 기본 모델과 L3 전환을 정하는 근거).

토큰 × 정가로 낸 추정(툴 표시값 아님, 대화 기록 `usage` 합. Opus $5/$25 per MTok, 캐시 쓰기 1.25배·읽기 0.1배. Fable 단가는 확인하지 못해 Opus 단가로 셈, `추정`):

| 단계 | 마스터 모델 (effort) | 하위 에이전트 (역할: 모델) | 비용 (추정) | 메모 |
| --- | --- | --- | --- | --- |
| 0 | Opus 5.5 (high) | 반론자: Fable 약 $2, 테크 리드: Opus 약 $7 | 약 $14 | 누적 약 $14 / 상한 $150 (R11 손 적용, 0단계 끝 대조) |
| 1 | Opus 5.5 (high) | 반론자 r1~r4: Fable 약 $15, QA r1~r3: Opus 약 $7, 시나리오 작성: Sonnet(Opus 단가 셈) 약 $12 | 약 $46 | 누적 약 $60 / 상한 $150. 예상($130)보다 1단계가 큼: 리뷰 4회차 |
| 2~5 | Opus 5.5 (high) | 구현: Opus·Sonnet, 리뷰어: Opus 격리, 실행자: Sonnet (하위 합 약 $24) | 약 $35 | 누적 약 $95 / 상한 $150 |
| 6~7 | Opus 5.5 (high) | 실행자: Sonnet, QA 판정: Opus 격리, 산출물 작성: Sonnet, 반론자: Opus 격리 (하위 합 약 $8) | 약 $19 | 누적 약 $114 / 상한 $150. 6~7 경계 대조 넘지 않음 |
| 8~9 | Opus 5.5 (high) | merge 뒤 검증 실행자: Sonnet | 약 $3 | 누적 약 $117 / 상한 $150. 예상 $130보다 작음 |

## 9. 회고와 승격

- [승격 대기](../backlog.md)에서 조건이 찬 항목: 없음("동시 구현 상한"은 겹침·아래만 merge가 없어 조건 안 참)
- 마스터 기본 모델: Opus 5.5 유지(사용자 "Opus 5.5 유지 (권장)"). L3 전환 없음
- 비용: 약 $117, 상한 $150·예상 $130 안. 큰 몫은 1단계 리뷰 4회차(약 $58)
- 검사 승격 후보 (4단계 리뷰 표 아래 모은 것): MB 환산 한 곳(#42 리뷰 r2)
- 원문 삭제(사용자 2026-11-24 "승인, 지움 (권장)"): 실행 폴더 `.runs/plugin-retro-promotions/` 파일 941개·49MB(원문 20개), 격리 자료 묶음 15개. 단위 테스트 행은 doc!51 `unit-tests.md`

| 요약 | 원문 blocker·major 지적 수 | 결정 표 행 수 |
| --- | --- | --- |
| [report.md](../meetings/2026-11-22-plugin-retro-promotions/report.md) (0단계 L2) | blocker 0 · major 19 | 11 |
| [1-summary.md](../meetings/2026-11-22-plugin-retro-promotions/1-summary.md) | blocker 0 · major 26 | 14 |
| [4-review-summary.md](../meetings/2026-11-22-plugin-retro-promotions/4-review-summary.md) | blocker 1 · major 6 | 15 |
| [7-qa-summary.md](../meetings/2026-11-22-plugin-retro-promotions/7-qa-summary.md) | 0 · 0 (산출물 minor 10) | 8 |

| 후보 | 승격 대상 (하네스 / 스킬 / 과제 문서 / 버림) | 결정 |
| --- | --- | --- |
| 원장 쓰기 전 칸 검사(스키마 2 오프라인 검사, PUT 전마다) | 하네스 | 승격 |
| 문서 MR 시점 확인(첫 문서 MR 있음, 두 번째 Draft) | 하네스 `draft_gate.py` | 승격 |
| 실행자 명령은 bash로 | 지시문 `agents/runner.md` | 승격 |
| MB 환산 한 곳(`pre_commit.py` → `_config.max_file_bytes`) | 하네스 | 승격 |

사용자 문구(2026-11-24): "실행자 명령은 bash로, 문서 MR 시점 확인, 원장 쓰기 전 칸 검사, MB 환산 한 곳으로". 승격은 다음 Plugin 마일스톤(project#43)에서 한다.
