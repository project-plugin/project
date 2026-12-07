# planning-layer — 계획 층: 마스터 플랜에서 WBS·워크 패키지까지

<!-- 파일 이름: [docs] plans/<user>-<YYYY-MM-DD>-<slug>.md (날짜는 0단계 컨펌일). 판단 역할의 출력은 회의 폴더 요약 회의록(규칙 원본: 작업 방식 council/minutes.md)으로 링크한다. -->

- 상태: `completed`
- GitLab 마일스톤: `planning-layer` (그룹 id 74, 2026-11-28 ~ 2026-12-11) / 작성자: kimsj
- 바뀐 설계 문서: (1단계) / 회의 폴더: [meetings/2026-11-28-planning-layer](../meetings/2026-11-28-planning-layer/)
- 돌린 작업 방식: `project` 커밋 `345b6ed` (`345b6eda375221729ad4d2281959ddb1b18e99c8`, 판 고정 `없음`)

## 0. 안건 검토

- 안건: [briefs/2026-11-28-planning-layer.md](../briefs/2026-11-28-planning-layer.md) (사용자가 요청서를 `/project:intake`로 넘김. 초안 확인 중 고친 점: 과제 기간·마일스톤 갱신 요구 R12 더함)
- 단계: L3 회의 — 이유: Plugin 작업 단위·구조 변경, 일정 원본 위치, 워크 패키지 연결 경로가 새로 정할 것이고 대안이 여럿. 요청서는 에이전트 작성이라 사용자 안(L2)으로 치지 않음
- 사용자가 단계를 바꿨나: 아니오 / 진행 중 올림: 없음
- Plugin 멈춤 해제: 2026-11-28 사용자 "응 그 조건으로 풀고 요청서 써줘" (범위 계획 층만, 회고 승격은 적기만, 비용 상한, 승격 대기 6건·project#43 남은 2건 제외)
- GitLab 주체: glab kimsj / push kimsj (봇 토큰 설정 없음: `user.toml`에 `agent_token_item` 없음)
- 회의 리포트 (L2·L3), 착수안: [report.md](../meetings/2026-11-28-planning-layer/report.md) (쟁점표 [issues.md](../meetings/2026-11-28-planning-layer/issues.md))
- 사용자 결정 (질문 창 2026-11-28): PM 범위 "자동 연결까지", 미리 생성 "다음 마일스톤까지 (Recommended)", WBS 다음 판 "대화로 먼저 (Recommended)", 비용 "$150, 12/11 마감"
- 사용자 컨펌: 2026-11-28 "응 컨펌!" (기본값 D5 원장 표시만·D6 활동 행 목록 커밋 안 함·D7 slug 표시 감수 그대로), 일정 2026-11-28 ~ 2026-12-11, 비용 상한 $150

- 계획 변경 (2026-11-28, 1단계 전): 사용자가 산출물(아키텍처 drawio·프로그램 설계서 pptx)까지의 순서·역할을 물어 L3 회의 [2026-11-28-project-layer](../meetings/2026-11-28-project-layer/report.md)를 열었다(반론자 Codex astra·테크 리드 Fable·기획 Opus·BE Codex sol, 회의 중 사용자 원문 "꼭 현우 산업이 아니야 … 나만의 일반화된 구조" 반영). 사용자 결정: "상황 따라 (Recommended)", "안 만듦 (Recommended)", "둘로 나눔 (Recommended)". 원장 doc#80 계획 변경 행. 예상 $124 → $130~135, 상한·마감 그대로

검토 결과는 요약 회의록 링크(L1이면 지적·결정·이유 표). 기각한 반론도 이유와 함께 남긴다.

## 1. 설계

- 설계 문서: [F-PL-14](../design/project-plugin/F-PL-14.md)~[F-PL-19](../design/project-plugin/F-PL-19.md), [계획 파일 계약](../contracts/plan.md), [PM 연결 계약](../contracts/pm-link.md) / 작성자: 설계 작성자 Opus 5.5 / 리뷰어 (역할, 모델·effort): 반론자 Codex gpt-6.2-astra high(격리), 테크 리드 Fable 5.2 high, QA Opus 5.5 — 세 역할 모두 해당(ADR·깊음 AC), 사용자 "3명 다 (Recommended)" (2026-11-28 질문 창). 인프라 Codex gpt-6.2-sol medium(직접 읽기, 자격 증명 실패 경로) — 사용자 "인프라 더함 (Recommended)"
- 기능 ID와 깊이:

| 기능 ID | 깊이 | 설계 문서 | 테스트 이름에 ID 사용 |
| --- | --- | --- | --- |
| F-PL-14 | 깊음 | 계획 파일·검사·차이 | 예 |
| F-PL-15 | 깊음 | WBS 엑셀 | 예 |
| F-PL-16 | 깊음 | GitLab 반영 | 예 |
| F-PL-17 | 깊음 | PM 자동 연결 | 예 |
| F-PL-18 | 깊음 | 0단계 받아 쓰기 | 예 |
| F-PL-19 | 얕음 | 보이는 낱말 | 예 |

- AC 표·QA 시나리오: 각 명세 5절, `F-PL-1x-qa.md` (AC 45개, QA 측정 가능성 확인: 예, `wc -m` 14738/11117/14989/11823/9077/4012)
- 설계 미정 (사용자에게 물은 것): 9건 사용자 결정(README) + 리뷰 중 "한 번 더 고침"·"고치고 승인 요청"·"감수" / 설계에 추가한 결정: 1-summary.md "바뀐 큰 결정"
- 변경 예상 지점: CP-20~24(CP-12에 F-PL-16 더함) / ADR: [ADR-016](../adr/ADR-016-project-plugin-planning-layer.md)(I7·K3·L2 개정, ADR-012 개정 링크)
- 갈린 판단과 마스터 권고 (지금 비용 / 예상 변경 비용 / 결정):
- 리뷰 기준 (착수안 컨펌 날짜·문구. 1단계 안에서 다시 컨펌받았으면 그 날짜·문구): 0단계 착수안 "응 컨펌!"(2026-11-28) + 계획 변경 2026-11-28(L3 리포트 `meetings/2026-11-28-project-layer/report.md`)
- 실제로 부른 모델 (한 모델로만 돌렸으면 그렇다고 적는다): 작성 Opus 5.5, 반론자 gpt-6.2-astra high, 테크 리드 Fable 5.2 high, QA Opus 5.5, 인프라 gpt-6.2-sol medium
- 요약 회의록: [1-summary.md](../meetings/2026-11-28-planning-layer/1-summary.md)
- 1단계 끝 승인: 2026-11-28, "승인, 2단계로 (Recommended)"(질문 창, 구조 변경 ADR-016 I7·K3·L2 개정 포함을 알림), 2단계 요약: 실행 폴더 `.runs/planning-layer/stage2-split.md`(#0·A~E, AC 45)

호출 (리뷰·QA 시나리오 작성·다시 돌림·재시도·시험 호출마다 한 행):

| 호출 (`raw/` 파일 이름) | 역할 | 모델·effort | 호출 방식 (격리: 묶음 경로 / 직접 읽기) | 상태 (실행됨 / 실행 안 됨 / 격리 깨짐) |
| --- | --- | --- | --- | --- |
| `1-challenger-r1` | 반론자 | Codex gpt-6.2-astra high | 격리: scratchpad/bundle-1-challenger | 실행됨 |
| `1-tech-lead-r1` | 테크 리드 | Fable 5.2 high | 직접 읽기 | 실행됨 |
| `1-qa-r1` | QA | Opus 5.5 | 직접 읽기 | 실행됨 |
| `1-infra-r1` | 인프라 | Codex gpt-6.2-sol medium | 직접 읽기 | 실행됨 |
| `1-*-r2` (네 역할 재확인) | 같음 | 같음 | 반론자 격리 bundle-1-challenger-r2, 나머지 직접 읽기 | 실행됨 |
| `1-*-r3` (네 역할 재확인) | 같음 | 같음 | 반론자 격리 bundle-1-challenger-r3, 나머지 직접 읽기 | 실행됨 |
| `1-*-r4` (네 역할 재확인) | 같음 | 같음 | 반론자 격리 bundle-1-challenger-r4, 나머지 직접 읽기 | 실행됨 |

지적 처리 ([리뷰 지적 처리](../review.md)):

| # | 심각도 | 지적 (호출 #) | 응답 (고침 / 반박 / 넘김 / 기록만) | 커밋·위치 | 기준 | 같음 표시 | 사용자 결정 문구 | 결론 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

회차 요약 (지적·응답 원문은 실행 폴더 `.runs/planning-layer/1-review-r{1,2,3}-responses.md`, `raw/1-*-r*.md`):

| 회차 | blocker·major | 응답 | 커밋 | 결론 |
| --- | --- | --- | --- | --- |
| r1 | 반론자 b6·m6, 테크 리드 b1·m5, QA m5, 인프라 b1·m5 | 모두 고침(G1~G25). 마스터 결정: 봇 토큰 항목 없으면 사람 로그인(Git 절차) | 3302754 | 수정 1회 |
| r2 | 반론자 b5·m4(재오픈 2), 테크 리드 m1, QA 0, 인프라 m4 | 모두 고침(H1~H15) | 1ccadfe | 수정 2회 |
| r3 | 반론자 b3·m4, 테크 리드 m1, QA m1, 인프라 m5(재오픈 4) | 상한 도달·churn(시험 그룹 대조, 실패 전달) → 사용자 결정 "한 번 더 고침 (Recommended)"(2026-11-28 질문 창), 구조로 막음(K1~K13) | 8504529 | 상한 예외 1회 |
| r4 | 반론자 b1·m5(남음 5), 테크 리드 0(깨끗), QA m1, 인프라 m3 | 사용자 결정 "고치고 승인 요청 (Recommended)"(재확인 없음), PM 연결 경쟁 창 "감수 (Recommended)"(2026-11-28 질문 창). 마스터 고침 L1~L16 | 이 커밋 | 종료: 사용자 결정 |

## 2. 마일스톤 원장

진행 중 상태는 원장 issue(<문서 저장소>#n)에 있다. 2단계 보고 때 일감 표를 옮기고, 마일스톤을 닫을 때 원장 일감 표 최종본으로 바꾼다.

| 유형 | 기능 ID | 저장소 issue | depends_on | 에이전트 | branch | MR | 단계 | 회차 | 상태 | 멈춤 사유 | 결과 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| feature | F-PL-14 | project#44 | 없음 | 구현자, Codex gpt-6.2-sol high | `feature/44-kimsj` | !39 | 8 | 1 / 2 / 0 | merge | - | 완료 |
| feature | F-PL-15 | project#45 | project#44 | 구현자, Codex gpt-6.2-sol high | `feature/45-kimsj` | !40 | 8 | 1 / 1 / 0 | merge | - | 완료 |
| feature | F-PL-16, F-PL-18 | project#46 | project#44 | 구현자, Codex gpt-6.2-sol high | `feature/46-kimsj` | !41 | 8 | 1 / 2 / 0 | merge | - | 완료 |
| feature | F-PL-17 | project#47 | project#46 | 구현자, Codex gpt-6.2-sol medium | `feature/47-kimsj` | !42 | 8 | 3 / 2 / 0 | merge | - | 완료 |
| feature | F-PL-19 | project#48 | project#47 | 구현자, Codex gpt-6.2-sol low | `feature/48-kimsj` | !43 | 8 | 2 / 1 / 0 | merge | - | 완료 |

- 원장: doc#80 (2026-11-28 채움). 저장소 issue: project#44~#48. 모듈 파일 이름(`config.py`·`planfile.py`·`gitlab_cmd.py`·`takeover.py`·`pmlink.py`)은 마스터가 작성자 제안대로 확정 일감 표는 2026-11-29 원장 최종본. AC ID는 테스트 이름에 씀(`test_f_pl_<nn>_ac<n>_*`, 8단계 `ac_ids.py` exit 0)
- 계약 확인: [계획 파일 계약](../contracts/plan.md), [PM 연결 계약](../contracts/pm-link.md) — 1단계 끝 커밋 `e0d107d`에 확정
- 승인한 2단계 요약과 대조 (항목별 같음 / 다름, 다르면 사용자 승인 문구):

| 항목 | 요약 (1단계 끝 승인) | 결과 (원장·issue) | 같음/다름 |
| --- | --- | --- | --- |
| 일감 | #0 문서 MR, A F-PL-14, B F-PL-15, C F-PL-16+18, D F-PL-17, E F-PL-19 | project#44 A, #45 B, #46 C, #47 D, #48 E, #0은 문서 MR(doc#79 branch) | 같음 |
| AC 수 | 9/9/13/11/3 = 45 | 같음(각 issue 완료 조건 표, ac_ids exit 0) | 같음 |
| depends_on과 merge 순서 | A ← B·C, C ← D ← E; #0 → A → B → C → D → E → 둘째 → 셋째 | issue `depends_on:` 줄 = 원장 칸 | 같음 |
| AC ID가 두 issue에 걸침 | 0 | 0 | 같음 |
| 구현 모델 | Codex sol high/high/high/medium/low | 원장 에이전트 칸 같음 | 같음 |


## 3~4. 구현과 검수

- 2026-11-29 project#45 구현자 멈춤(설계 미정): `progress` 계 행 집계식 없음. 마스터 결정 = 전 과제 되풀이 아닌 활동의 계획 일수 가중 평균(R2를 넓힌 것, 과제 평균·활동 수 가중보다 R2와 일관), 분모 0이면 빈 값(목록 ③에 더함). 커밋 `ba2d42c`, project#45 issue·원장 F-PL-15 `설계@SHA` → `ba2d42c`. 다른 issue는 `e0d107d` 그대로(F-PL-15만 바뀜)

- 2026-11-29 project#48 분량 예산 초과(예외): "마스터 0" 30,058자 / 상한 30,000(58자 초과, 낱말 약 60곳이 한 글자씩 늘어남, 규칙 문장 줄임 0). ① 하네스 설정 변경이라 issue 범위 밖, ② 같은 목록 안 겹치는 멈춤 규칙(council/README 93행·0-intake 23행) 합쳐도 약 30자. 사용자 승인 문구 "58자 예외 승인 (권장)"(질문 창). `stage_read.py --limit-approved` exit 0, head `029aa8a`

- 하네스 결과 (저장소별), 요약 회의록 링크, 호출 표와 지적 처리 표(1절 형식에 저장소·`설계@SHA` 칸을 더함):

## 5~7. MR, 구동·검증, QA

| 기능 ID | AC ID 또는 시나리오 # | 실행 방법 (명령) | 결과 | 판정 |
| --- | --- | --- | --- | --- |
| F-PL-14 | AC1~9, qa #1~#16 | 실행자 C, F-PL-14-qa 블록 그대로(project 029aa8a, project-flow a86669b) | #11 `sr_exit=1`(#48 58자), 513ffd2에서 다시 재니 `sr_exit=0`. 나머지 기대 일치. `ls-remote origin dev` = a86669b(마스터) | 통과 (AC6은 513ffd2 기준, 029aa8a는 승인 예외) |
| F-PL-15 | AC1~9, qa #1~#10 | 실행자 D, F-PL-15-qa(project 39e1eb8). 첫 실행은 `xq.py` 병합 셀 오류로 #3~#5·#10 미확인 → 시나리오 고침(5df262f) 뒤 전체 재실행 | `err=0 exp=11 miss=0 extra=0`, `_xlfn` 뺀 사본 `err=56`, 뒤바꾼 사본 `miss=1 extra=1`, 과제 값 grep `project=0`(39e1eb8) | 통과 |
| F-PL-16 | AC1~9, qa #1~#20 | #1은 7단계 실행자 C, #2~#20은 6단계 시험 그룹 실측(같은 head 029aa8a, 시나리오 바뀌지 않음) | 기대 일치 | 통과 |
| F-PL-17 | AC1~11, qa #1~#11 | 실행자 C, F-PL-17-qa r7(로컬 fork e744956) | 기대 일치. 첫 판 시나리오 가짜 glab이 합성 프록시를 탐 → `curl --noproxy` 고침(247ba42) | 통과 |
| F-PL-18 | AC1~4, qa #1~#13 | #1~#3 실행자 C, #4~#13 6단계 시험 그룹 | #2 `sr_exit=1`(위와 같음), 513ffd2에서 `sr_exit=0`. #1 번호 줄에 `_ac3_` 더 있음 → 시나리오 표기 고침(0959649) | 통과 (AC3은 513ffd2 기준) |
| F-PL-19 | AC1~3, qa #1~#9 | 실행자 C(prev 513ffd2, head 029aa8a) | 첫 실행 `left_head=1`(`tools/mockup/README.md`) — 시나리오 셈이 명세 4단계 결정(harness/·tools/ 뺌)과 어긋남 → 고침(cf1ed46) 뒤 `left_head=0`. #7 `sr_exit=1`은 AC3 예외 경로(사용자 승인), 승인 문구 붙인 실행 `sr_exit=0` | 통과 |

반려 (원장 반려 이력 요약, 회고에서 원인 분류를 본다):

| 기능 ID | 회차 | 원인 분류 | 돌아간 곳 | 처리 |
| --- | --- | --- | --- | --- |

- 재QA 판정자 재사용 (명령, 두 SHA, exit code, 재사용한 호출): 재사용 없음. 첫 판정(격리 Fable, `raw/7-qa-r1.md`) 미확인 9·실패 2 → 해소 자료(ls-remote, 39e1eb8 grep, 513ffd2 분량 측정, 승인 문구 실행, 명세 AC 원문)를 더해 새 격리 판정자가 그 11건만 재판정(`raw/7-qa-r2.md`) → 모두 통과. 029aa8a의 분량 초과를 `F-PL-14-AC6`·`F-PL-18-AC3`에도 같은 승인 예외로 봄 — 사용자 2026-11-29 "같은 예외로 봄 (권장)"
- minor follow-up (사용자 허락): / 확인한 것: / 확인하지 않은 것:
- 영역 산출물 (건드린 영역마다, 7단계 판정 head 기준, 두 번째 문서 MR): project-plugin — `architecture`(기준·1·2·3)·`programs`(기준·2·3·4)·`manual`(기준·1·2, 운영자 절 바뀜 → 실행자 띄움 `s7/manual-run/7-manual-run.md`, 빠진 안내 9건 고침)·`unit-tests`(기준·결과, `trace.py unit-tests` 35행, 원출력 `4-project48-2-029aa8a`·`4-project45-2-39e1eb8`) 갱신함. `screens`·`database` 안 함: 이 영역에 화면·데이터베이스 없음(계획 상태는 TOML 파일). 인수인계서 2·3·4절 갱신함. 리뷰: 격리 반론자 Fable r1 major 1·minor 6 → r2 minor 3 → r3 minor 2(상한, 사용자 "3회째 고침 허용 (권장)") → r4 깨끗한 라운드(`26e5cda`), 요약 `meetings/2026-11-28-planning-layer/7-deliverables-summary.md`(docs81). 실행자 10(project README 새 과제에 붙이기에 plan·wbs 없음)은 범위 밖 넘김. 영역, 문서별(`architecture`·`screens`·`programs`·`database`·`manual`·`unit-tests`) 갱신함(고친 절) / 안 함 + 이유, 리뷰 결과, `manual.md` 운영자 절 바뀜 → 실행자 띄움 결과

## 8. merge

- merge한 사람·날짜, 순서: 사용자(kimsj) 2026-11-29 03:39~03:40(KST), doc!60 → project!39 → !40 → !41 → !42 → !43 → doc!61, 모두 merge commit(5e2da2b, 6a38c5b, 3403228, 1b2c53a, 5a6f9df, ffde96f, 26f94c4). issue project#44~#48·doc#79·doc#81 닫힘, source branch 모두 지워짐 / 인수인계서: 갱신함(doc!61, 2·3·4절)
- merge 뒤 검증(8단계 실행자 `s8/8-runner.md`): merge commit 다섯 모두 `[verify] project` exit 0(마지막 ffde96f: harness 91·plan 73·wbs 14), `ac_ids.py` exit 0(테스트 AC 6·9·10·10, #48은 테스트 AC 없음). 합친 상태 ffde96f에서 처음 잼: 과제 값 grep 0건, `stage_read` exit 1(#48 58자) → 승인 문구 붙여 exit 0. 원장 `### merge 뒤 검증`
- 요구사항 추적표: 해당 없음 — 이 과제 문서 저장소에 요구 쪽 산출물(`traceability.md`)이 아직 없어 `trace.py build --out` 대상이 없음(pm-gitlab-plugin과 같음)
- 통합 테스트: 미실시 (사용자가 부른 통합 테스트 스킬 없음. `미실시`는 통과가 아니고 닫는 조건이 아님)

결과 데모 (merge 지점 안, [8단계](../stages/8-9-close.md#8-merge). 판정 칸을 바꾸지 않음):

| 과업 | 장면 ID | 본 것 | 사용자 문구 |
| --- | --- | --- | --- |
| 계획 파일 초안 검사(F-PL-14) | 명령: `python3 tools/plan/plan.py check milestone/templates/plan.toml --draft` (ffde96f) | exit 0, `계획 파일 판 1: 이상 없음` (`s8/8-extra-plan_check.txt`) | 보고로 보여 드림 |
| WBS 엑셀 만들기(F-PL-15) | 명령: `uvx --offline --with openpyxl==3.1.5 python -I tools/wbs/wbs.py build`(합성 견본 a, `--base-date 2032-01-22`) | exit 0, `wbs-v2-r1.xlsx` 시트 4개(원형 37×19, 활동 50×37, 실적 6×9, 쉼표 3×4) (`s8/8-extra-wbs-demo.txt`·`-read.txt`) | 보고로 보여 드림 |
| GitLab 반영·받아 쓰기·PM 연결(F-PL-16~18) | 6단계 시험 그룹·로컬 fork 실측을 데모로 갈음(같은 코드, merge 뒤 바뀐 것 없음) | `s6/qa/f16/S13.txt`, `s6/qa/f18/S7.txt`, `s7/qa/f17/S5.txt` | 보고로 보여 드림 |

## 측정

회고에서 상한 수치·단계 판단 신호·승인 지점을 정하는 근거다.

사람 개입 (설계 미정 답, 시안 연결·확인, 면제, ⚠ 승인, 승인 지점, merge, 예외):

| 시점 (단계) | 무엇 | 요청한 때 | 답한 때 (대기) |
| --- | --- | --- | --- |
| 4단계 project#48 | 분량 예산 예외 58자 → 승인 | 2026-11-29 | 2026-11-29 (같은 대화) |
| 6단계 시험 그룹 | 하위 그룹 경로 `ai-group/shared/hyunwoo/plan-test` 결정("응 일단 그 경로로 해.") | 2026-11-29 | 2026-11-29 |
| 6단계 F-PL-18 AC4 | 합성 안건 qa022513-three 착수안 컨펌 "컨펌 (권장)" | 2026-11-29 | 2026-11-29 (질문 창) |
| 7단계 비용 상한 | 상한 $150 → $230 "응 시작해" | 2026-11-29 | 2026-11-29 |
| 7단계 영역 산출물 리뷰 | 상한(수정 2회) 닿음 → "3회째 고침 허용 (권장)" | 2026-11-29 | 2026-11-29 (질문 창) |
| 7단계 QA | 029aa8a 분량 초과를 F-PL-14-AC6·F-PL-18-AC3에도 승인 예외로 "같은 예외로 봄 (권장)" | 2026-11-29 | 2026-11-29 (질문 창) |
| Draft 게이트 | !39·!41·!42 갈음(029aa8a 판정) "갈음 승인 (권장)" | 2026-11-29 | 2026-11-29 (질문 창) |

| 저장소 issue | 구현 실행 / 리뷰 수정 / QA 반려 | 멈춤 (사유, 바꿀 경로 밖 포함) |
| --- | --- | --- |

리뷰 회차와 종료 사유 (1단계 설계 리뷰, L1 재확인, 4단계 리뷰, 영역 산출물 리뷰마다 한 행):

| 리뷰 대상 | 기준 | 회차 (blocker·major를 고친 회차) | 작은 변경 (맞음 / 아님 / 해당 없음) | 종료 사유 (깨끗한 라운드 / 상한 / churn / 실행 안 됨 / 사용자 결정) |
| --- | --- | --- | --- | --- |
| 7단계 영역 산출물 (project-plugin) | deliverables.md, 판정 head 029aa8a·39e1eb8 | r1~r4 (major r1 고침) | r3·r4 맞음 | 깨끗한 라운드(r4), r3 상한 → 사용자 결정 |
| 7단계 QA 판정 | F-PL-14~19 QA 시나리오 | r1(미확인 9·실패 2) → r2 재판정 11건 통과 | 해당 없음 | 모두 통과 |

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

놓친 결함 (이후 단계·사람이 찾은 결함 중 그 리뷰 범위에 있던 것, merge 전 diff에서 사람이 찾은 것 포함):

| 결함 | 심각도 | 찾은 단계·사람 | 놓친 리뷰·QA | 그 범위에 있었나 |
| --- | --- | --- | --- | --- |

어긴 지시문 (필수. 0건이면 "없음 + 확인한 범위". 회고에서 관찰 파일(`[docs] observations`, [양식](observation.md))로 옮긴다):

- 1·4단계: 첫 문서 MR(1단계 끝)·두 번째 문서 MR(4단계 시작)을 만들지 않고 7단계 끝 Draft 게이트 때 doc!60·doc!61로 만듦(pm-kanban-milestones에 이어 두 번째) → 관찰 행
- 4·7단계: 쌓인 아래 MR head로 적은 테스트 AC 행(G8)·측정값 칸 링크 없음(G7) 45행을 Draft 게이트 검사에서 처음 고침 → 관찰 행(설계 빈칸)
- 8단계: 실행자에게 `ac_ids.py` 입력(issue 본문 파일)을 주지 않아 한 번 헛돎 — 마스터 지시 실수, 다시 줘서 exit 0
- 확인한 범위: 이 기록, 원장 doc#80 갱신 이력, 실행 폴더 `s4`~`s8`

| 지시문 (파일#절) | 어긴 곳 (단계, 기록 위치) | 무엇을 어겼나 |
| --- | --- | --- |

## 비용

단계가 끝날 때 이 표에 그 단계 비용과 누적을 적고 착수안 비용 상한과 대조한다. 누적이 상한을 넘으면 멈춘다(예외 `비용 상한 초과`). 회고에서 마스터 기본 모델과 L3 전환을 정하는 근거이기도 하다.

- 경계(표의 행): `0, 1, 2, 3~5, 6~7, 8, 9`.
- 값: 툴이 누적 비용을 보여 주면 그 값, 없으면 대화 기록 토큰 × 정가로 추정하고 `추정`이라고 적는다.
- 멈춘 뒤 사용자가 계속하라고 하면 새 상한을 함께 정하고 원장 계획 변경 표에 행(무엇: `비용 상한 <옛 값> → <새 값>`, 사용자 문구)을 더한다. 다음 경계부터 새 상한과 대조한다. 새 상한 없이 "계속"이면 다음 경계에서 다시 멈춘다.

| 단계 | 마스터 모델 (effort) | 하위 에이전트 (역할: 모델) | 비용 (툴 표시값 / `추정`) | 누적 | 상한 칸 | 메모 (멈춤이면 사용자 문구) |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Opus 5.5 (high) | 테크 리드: Fable 5.2 high, 기획: Opus 5.5 medium, BE: Codex sol→astra, 반론자: Codex astra | `추정` $14 (하위 Fable 172k·Opus 125k 토큰, 마스터 요청서·자료 추출·회의 정리) | `추정` $14 | $150 | |
| 0 (계획 변경 회의) | Opus 5.5 (high) | 테크 리드: Fable 5.2 high, 기획: Opus 5.5 medium(반박 xhigh), BE: Codex sol, 반론자: Codex astra ×2 | `추정` $18 | `추정` $32 | $150 | |
| 1 | Opus 5.5 (high) | 리뷰어·QA: Fable 5.2 high, 인프라·반론자: Codex | `추정` $64 (Opus 55.5·Fable 8.6, Codex 제외) | `추정` $96 | $150 | |
| 2 | Opus 5.5 (high) | 없음 | `추정` $4 | `추정` $100 | $150 | |
| 3~5 | Opus 5.5 (high) | 구현: Codex sol, 리뷰어: Fable 5.2 high, 인프라: Codex sol, 실행자: Sonnet 5.5 | `추정` $32 (Fable 16.1·Opus 15.2·Sonnet 0.8, Codex 제외) | `추정` $132 | $150 | |
| 6 (7 전, 중간 대조) | Opus 5.5 (high) | 실행자: Sonnet 5.5 ×2, L1 기획: Sonnet 5.5 | `추정` $6.4 | `추정` $138 | $150 | 7단계(QA 시나리오 6기능·판정·영역 산출물)에서 상한을 넘을 것이 확실해 7단계 전에 사용자에게 올림 |
| 7 | Opus 5.5 (high) | 실행자: Sonnet 5.5 ×2, QA 판정: Fable 5.2 high ×2 | `추정` $10 (Fable 4.9·Opus 4.2·Sonnet 1.2) | `추정` $148 | $230 | 시나리오 결함 3건 고친 뒤 재실행 포함 |
| 7 (뒤: 영역 산출물·Draft 게이트) | Opus 5.5 (high) | 반론자: Fable 5.2 high ×4, 실행자: Sonnet 5.5, 산출물 초안: Opus 포크 | `추정` $16.3 | `추정` $164.3 | $230 | |
| 8 | Opus 5.5 (high) | 실행자: Sonnet 5.5 | `추정` $1.5 | `추정` $165.8 | $230 | Codex 제외 |

## 9. 회고와 승격

- [승격 대기](../backlog.md)에서 조건이 찬 항목: 없음 — 6건 모두 조건 안 참(동시 구현 상한: 쌓인 MR은 있었으나 겹침·아래만 merge 없음, 통제 수치: 워크 패키지를 당겨 돈 첫 회고는 아직). 사용자 조건(2026-11-28 "계획 층"만 해제)에 따라 이번 회고 승격은 적기만 한다
- 검사 승격 후보 (4단계 리뷰 표 아래 모은 것): ① QA 시나리오 쪽 오류 3건(7단계: 가짜 glab 프록시, xq.py 병합 셀, 4단계 명세 고침과 시나리오 셈 어긋남) → 시나리오 작성법(4단계에서 명세를 고치면 QA 시나리오 같은 절 대조, 시나리오 도구는 1단계 리뷰 때 한 번 실행) ② 문서 MR 제때 안 만듦 2회째(관찰 행) → `draft_gate.py`가 문서 MR 둘이 있는지 봄 ③ 쌓인 MR 테스트 행 head·측정값 링크(관찰 행) → 4단계 원장 쓰기 규칙에 갈음 예정 행 안내 ④ 문서 저장소 hook에 `project.toml` 파싱 검사 없음(2e00bb8 중복 키 통과) → 하네스 ⑤ `design/project-management/qa-tools.md` fakestop이 `pkill -f` → 과제 문서(PID로) ⑥ Codex 샌드박스에서 soffice 불가 → 구현 보고에 "환경 때문에 못 돈 것" 칸
- 원문 삭제: 요약 목록, 실행 폴더 파일 수·크기, 요약별 원문 blocker·major 지적 수 / 결정 표 행 수, 사용자 승인 문구: 요약 `1-summary.md`·`4-project-summary.md`·`7-deliverables-summary.md`, 실행 폴더 `.runs/planning-layer` 26MB·원문 `raw/` 95개, 사용자 2026-11-29 "지움 (권장)" → 이 MR merge 뒤 지움. 시험 그룹 plan-test: 사용자 "지움 (권장)" → 2026-11-29 삭제 요청(202 Accepted)
- 마스터 기본 모델: Opus 5.5 유지(누적 `추정` $165.8 / 상한 $230, 리뷰·QA 판정은 Fable). L3 전환 없음

| 후보 | 승격 대상 (하네스 / 스킬 / 과제 문서 / 버림) | 결정 |
| --- | --- | --- |
| ① QA 시나리오 작성법 | 단계 규칙(6-7·1단계) | 적기만 — 사용자 2026-11-29 "①②③ 마일스톤 절차 3건, ④ project.toml 파싱 hook, ⑤ qa-tools pkill, ⑥ Codex 샌드박스 칸" (11-28 조건: 다음 Plugin 작업 자동 생성 안 함, `.runs/plugin-feedback.md`) |
| ② 문서 MR 존재 확인 | 하네스(draft_gate.py) | 적기만 — 사용자 2026-11-29 "①②③ 마일스톤 절차 3건, ④ project.toml 파싱 hook, ⑤ qa-tools pkill, ⑥ Codex 샌드박스 칸" (11-28 조건: 다음 Plugin 작업 자동 생성 안 함, `.runs/plugin-feedback.md`) |
| ③ 쌓인 MR 테스트 행 안내 | 단계 규칙(4단계 원장 쓰기) | 적기만 — 사용자 2026-11-29 "①②③ 마일스톤 절차 3건, ④ project.toml 파싱 hook, ⑤ qa-tools pkill, ⑥ Codex 샌드박스 칸" (11-28 조건: 다음 Plugin 작업 자동 생성 안 함, `.runs/plugin-feedback.md`) |
| ④ project.toml 파싱 hook | 하네스(문서 저장소 hook) | 적기만 — 사용자 2026-11-29 "①②③ 마일스톤 절차 3건, ④ project.toml 파싱 hook, ⑤ qa-tools pkill, ⑥ Codex 샌드박스 칸" (11-28 조건: 다음 Plugin 작업 자동 생성 안 함, `.runs/plugin-feedback.md`) |
| ⑤ qa-tools pkill | 과제 문서(project-management qa-tools) | 적기만 — 사용자 2026-11-29 "①②③ 마일스톤 절차 3건, ④ project.toml 파싱 hook, ⑤ qa-tools pkill, ⑥ Codex 샌드박스 칸" (11-28 조건: 다음 Plugin 작업 자동 생성 안 함, `.runs/plugin-feedback.md`) |
| ⑥ Codex 샌드박스 칸 | 구현자 역할·보고 양식 | 적기만 — 사용자 2026-11-29 "①②③ 마일스톤 절차 3건, ④ project.toml 파싱 hook, ⑤ qa-tools pkill, ⑥ Codex 샌드박스 칸" (11-28 조건: 다음 Plugin 작업 자동 생성 안 함, `.runs/plugin-feedback.md`) |
