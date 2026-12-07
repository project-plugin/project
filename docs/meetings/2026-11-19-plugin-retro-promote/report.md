# L2 검증 리포트: plugin-retro-promote

- 대상: project#29(승격 3건), project#28(bugfix 4건) / 기준 규칙 project dev `5bf6e95`
- 참석: 반론자(Opus 5.5, 격리 호출, 실행됨, 밖 읽기 0), 테크 리드(Opus 5.5, 직접 읽기, 실행됨)
- 지적: 반론자 blocker 1·major 10·minor 2 / 테크 리드 major 7·minor 4 (+ 표 밖 2)
- 마스터 확인(evidence `미확인` 없음, 인용 대조): 3-5-build:15 합성 값 규칙, 8-9-close:22 정의, review.md:32·72 merge SHA, 규칙 안 "대행" 0건, F-PL-03:52 "모두 출력", README:93 옛 키 받음 — 모두 인용대로. 세 저장소 merge_method `merge`, squash `default_off`(MR마다 고를 수 있음)

## 지적 (묶음, 원문 번호)

| 묶음 | 심각도 | 지적 | 원문 |
| --- | --- | --- | --- |
| A ① 산출물 정의 | major | "merge된 코드가 지금 하는 일"(8-9-close:22, 1-design:9·65)과 정면 충돌, MR이 merge 안 되면 없는 코드를 설명 | 반 1, 테 2 |
| B ① 어느 MR·순서 | major | 산출물이 든 두 번째 문서 MR에 회고·9절이 함께 있고 그 merge가 마일스톤을 닫음. 회고는 merge 뒤 측정을 씀 → "함께 merge" 불가. 문서 MR 먼저(README:107)와 순서 충돌, 두 저장소는 원자 merge 불가 | 반 2, 테 1·2 |
| C ① 기준 SHA | major | merge 뒤 SHA 교체 주체·MR 없음, squash면 head가 dev 조상 아님, 사이에 다른 merge | 반 3, 테 4 |
| D ① merge SHA 묶인 규칙 | major | review.md:32 상한 기준, isolation.md:26 `git archive <merge SHA>`, F-PL-01 명세, README:53 8단계 끝, git-workflow:66, minutes:22, 템플릿 등 고칠 곳 | 반 4, 테 6 |
| E ① head 변경·부분 merge | major | Draft 해제 뒤 head 변경, 8단계 결함 3단계 복귀, 아래만 merge, 기능 일부만 merge, merge 뒤 검증 실패 | 반 5·6, 테 5 |
| F ① 강제 | major | "Draft 게이트 전에"를 게이트 3조건·`draft_gate.py`가 안 봄. 조건 추가면 F-PL-03 개정, 아니면 지시문 + 강제 장치 표 | 반 5, 테 3 |
| G ② 합성 값 규칙 | **blocker**(반)·major(테) | 실제 출력 줄을 테스트 상수로 → 3-5-build:15 "상수에는 합성 값만"과 충돌, 경로·호스트·계정·고객 값 섞일 수 있음, 도구 판본 칸 없음 | 반 7, 테 7 |
| H ② 잴 수 있나 | major | 적용 대상 기준 없음, 리뷰어가 실제 줄인지 확인할 출처(명령·판본) 요구 없음 | 반 8 |
| I ③ 마스터 준비 대행 | major | 규칙에 없는 대행을 전제(실행은 실행자, 6-7:19) → 주체와 권한 새로 정할 것. 시나리오 작성법에 둘 일이 아님 | 반 9·10, 테 8 |
| J ③ 원본 중복 | minor | 판정자 공통 묶음은 isolation.md에 이미 있음 → 강제 장치 위반 기록이 맞음. bash 명시는 툴 중립과 맞춰야 | 테 9, 반 10 |
| K ②③ 분량 | minor | 시나리오 15,000자 상한 | 반 11 |
| L #28-4 | major | 설계 이의 3건은 AC 기준·명세 의미 변경 → bugfix 아님, F-PL-05 부록 A 확대는 소급 | 반 12, 테 10 |
| M #28-1 | major(반)·minor(테) | install.py는 계약대로 repos만 건다. 설정 한 줄(project를 repos에)과 스크립트 계약 변경 중 정해야 | 반 13, 테 11 |
| N #28-2 | (표 밖) | SKILL.md:15 옛 키는 README:93이 받는 키라 남은 글자가 아님 | 테 |
| O #28-3 | (표 밖) | F-PL-03:52 "모두 출력"이 명세 → ac_ids 1건 출력은 구현 결함. 열 없을 때 어디까지 검사할지는 빈칸 | 테 |

## 버린 지적 (반론자)

6건: 묶음표 excerpt라 공통 행 여부 불명, Windows bash, 마일스톤 밖 merge 시점 갈림, 원자 merge(→ B에 포함), ac_ids exit 2 문구, ② 이번에 만드는 도구 출력. 기록만.

## 사용자 결정

사용자, 2026-11-18~19 (선택지 답 그대로):

| 물음 | 답 |
| --- | --- |
| ① 모양 (A~F) | "판정 head 기준·MR 셋 (권장)" — 산출물·인수인계서는 7단계 판정 head로 쓰고 Draft 게이트 전에 리뷰 끝냄(지시문 + 강제 장치 표), 기준 줄=판정 head(그 MR squash 금지, merge 뒤 SHA 교체 없음), merge 순서 첫 문서 MR → 코드 MR → 두 번째 문서 MR(산출물), 회고·9절은 세 번째 문서 MR이 마일스톤을 닫음, head 변경 시 산출물 재확인, 코드 MR 일부만 merge면 그만큼 고쳐 재확인 |
| ② 실제 줄 (G·H) | "가명화 예외로 (권장)" — 대상은 외부 도구 출력을 읽는 기능, 경로·호스트·계정·보호 데이터 값은 가명, 도구 이름·판본·명령을 출처로, 3단계 합성 값 규칙에 예외 명시, 1단계 리뷰어가 출처 칸 확인 |
| ③ 대행 (I·J) | "대행 없앰 (권장)" — 시나리오 준비도 실행자(실패 출력 보존은 실행자 규칙), 마스터 몫은 GitLab 쓰기만, 판정자 묶음은 격리 규칙 링크 + 강제 장치 표 위반 기록, 시나리오 명령 칸에 셸 이름 |
| #28 (L·M·N·O) | "1·3 고침, 2 그대로, 4 이번에 (권장)" — 1: docs `project.toml` `[workspace] repos`에 `project`, 3: ac_ids 오류 모두 출력(경계는 1단계), 2: 옛 키 유효라 안 고침, 4: 설계 이의 3건을 이번 1단계 명세 개정으로 반론자 리뷰 |
| K (분량) | 따로 묻지 않음 — 1단계 문안 뒤 `wc -m`으로 재고 넘으면 예외로 올림 |

## 착수안

- slug `plugin-retro-promote`, 예상 비용 $40~60(`추정`)
- 하는 것: 위 결정대로 project 규칙(milestone stages·review·isolation·git-workflow·templates·README 강제 장치 표)·`harness/checks/ac_ids.py`, `design/project-plugin/` 명세 개정, docs `project.toml` 한 줄
- 안 하는 것: Draft 게이트 스크립트 조건 추가, 옛 이어서 키 삭제, project-flow 코드, 분량·비용 줄이기(project-flow M4 측정 뒤)
- 설계 대상: 1단계에서 기능 ID·깊이를 정함(후보 F-PL-01 산출물 값, F-PL-03 ac_ids·AC26, F-PL-04 AC3, F-PL-05 부록 A, ①②③이 걸리는 마일스톤 규칙 명세)
- 검증: ac_ids 테스트(모든 오류 출력), 규칙 문안 grep 대조, 이번 마일스톤 자체를 새 산출물 순서로 돌려 봄(7단계 판정 head로 산출물 리뷰)
- 순서: 1단계 설계·반론자 리뷰 → 2단계 원장 → 3~7단계 project 일감 → 8단계 merge(문서 MR 셋) → 9단계 회고
