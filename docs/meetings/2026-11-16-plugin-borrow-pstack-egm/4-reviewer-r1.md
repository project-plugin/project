<!-- 4단계 리뷰 r1, 리뷰어 Opus 5.5, 격리 호출(iso-probe를 council-isolated 대신 씀, 자료 묶음 scratchpad/review-4-reviewer-r1/), 대상 project feature/22-kimsj 9e0bbc5, 2026-11-16. 출력은 SubagentHandback 도구 메시지에서 뽑음. 지시문과 출력 원문 그대로(도구 호출 사이 출력 포함) -->

## 지시문

````
너는 자료 묶음 안 `role-reviewer.md`의 리뷰어 역할이다. 마일스톤 4단계 리뷰 r1.

자료 묶음 폴더: `/private/tmp/claude-501/-Users-d4r6j-Project-Micube---/b90b2dc8-e7ff-44d7-ab5e-8870627017f4/scratchpad/review-4-reviewer-r1/`
- 이 폴더 안만 읽는다. 모든 도구 호출(Read·Grep·Glob)에 이 폴더 경로를 인자로 준다. 결과 첫 줄에 "읽은 파일:" 목록을 적는다.
- 먼저 `README-bundle.md`, `role-reviewer.md`, `data-rules.md`를 읽는다.

할 일: `change.diff`(head 판본은 `head/`)가 기능 명세 `spec/F-PL-01.md`(특히 3.1~3.10, 3.8 고칠 곳, 5절 AC)에 맞게 반영됐는지, 구조 기준(`engineering-principles.md` 4·6절: 원본 한 곳·링크, 툴 중립, 과제 고유 값 없음)을 지키는지 본다. `implementer-report.md`의 "설계에 추가한 결정"이 명세 범위 안인지, 명세와 어긋나는지 판단한다. 부록 A 문구 대조는 7단계에서 기계로 재니, 문구 하나하나보다 빠진 규칙·모순·원본 중복·잘못된 링크를 찾는다.

심각도는 engineering-principles.md 6절 기준. blocker·major는 "반영 판본을 따르면 절차가 틀리게 돈다/원본이 둘이 된다/명세의 규칙이 빠졌다"는 구체 근거(파일·행 인용)가 있을 때만.

출력: 첫 줄 "읽은 파일:", "## 지적"(# | 심각도 | 파일·위치 | 지적 | 근거(인용) | 확인 방법) 또는 "지적 없음", "## 확인한 범위". 한국어. 파일을 고치지 않는다.
````

## 출력

Let me view README diff to see the old harness table.

---

Let me view README diff to see the old harness table.

---

읽은 파일: README-bundle.md, role-reviewer.md, data-rules.md, constraints.md, engineering-principles.md, implementer-report.md, spec/F-PL-01.md, spec/F-PL-01-qa.md(부록 H, S9·S10·A7.16·A8.7·A9.5 행 grep), change.diff(README·agents·meeting·models·challenger 부분과 삭제 줄 grep), head/council/README.md, head/council/meeting.md, head/council/models.md, head/council/roles/challenger.md, head/council/roles/qa.md, head/council/roles/*.md(출력 칸 grep), head/council/roles/reviewer.md(입력 줄 grep), head/council/templates/opinion.md, head/council/templates/report.md, head/milestone/README.md(전체), head/milestone/templates/milestone-log.md, head/skills/milestone/SKILL.md, head/skills/council/SKILL.md, head/agents/council-isolated.md, head/agents/council-member.md, head/agents/implementer.md, head/agents/runner.md, head/README.md, head/AGENTS.md.copy
(모든 경로의 앞부분은 /private/tmp/claude-501/-Users-d4r6j-Project-Micube---/b90b2dc8-e7ff-44d7-ab5e-8870627017f4/scratchpad/review-4-reviewer-r1/ 이다.)

`격리 호출` 자료 묶음: /private/tmp/claude-501/-Users-d4r6j-Project-Micube---/b90b2dc8-e7ff-44d7-ab5e-8870627017f4/scratchpad/review-4-reviewer-r1/

## 지적

| # | 심각도 | 파일·위치 | 지적 | 근거 (인용) | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | major (`설계 이의`) | head/council/README.md:167 (자료 묶음 표 "4단계 리뷰" 행) | 4단계 리뷰 자료 묶음에 영역 설계(변경 예상 지점 표)가 없다. 그런데 이 표가 넣는 것의 유일한 원본이라고 적혀 있다. 이 판본대로 묶음을 만들면 리뷰어는 CP ID만 받고 가능성(높음·중간)과 "그대로여야 하는 것"을 보지 못한다. 그러면 6절 "흐름 변경" major와 2절 조건 A를 판정할 수 없다. 명세 3.7 표(F-PL-01.md:153)도 같아서 구현자가 옮긴 결과는 맞다. 그래서 설계 이의로 올린다 | council/README.md:159 "넣는 것의 원본은 아래 표 하나다", :167 "4단계 리뷰 \| diff 파일, 저장소 issue, 기능 명세·계약, ADR, 엔지니어링 원칙". council/roles/reviewer.md:10 입력 "저장소 issue(AC ID, 변경 예상 지점 ID, `verify`), 기능 명세의 AC 표, 영역 설계의 변경 예상 지점". engineering-principles.md:42 "영역 v0 표가 원본이고 기능 명세와 저장소 issue는 ID만 가리킨다". milestone/README.md:119 "4단계 리뷰어는 이 표로 구조를 본다" | `grep -n '영역 설계' head/council/README.md`를 돌리면 1단계 행(166)에만 나오고 4단계 행(167)에는 0이다. reviewer.md:10과 한 줄씩 대조한다 |
| 2 | minor | head/README.md:107 마지막 문장, :115 | 명세에 없는 규칙을 더했다: "본문에 규칙 문장이 없는 행은 링크를 두지 않는다"(설계에 추가한 결정 2). AC9는 "강제 장치 칸이 '없음'이 아닌 행 ↔ 본문 표시 … 짝 없는 것 0"이다. 그런데 "큰 파일 커밋 금지" 행은 `하네스`인데 짝(링크·본문 표시)이 없다. 부록 H 스크립트는 링크 단위로 세기 때문에 `UNMATCHED 0`이 나온다. AC9 문장대로 읽으면 짝 없는 행이 1개다 | F-PL-01.md:120 "표 행과 본문 표시는 규칙 칸의 `파일#절` 링크로 짝짓는다", :241 "짝 없는 것 0". README.md:115 "\| 큰 파일 커밋 금지 \| `하네스` \|"(링크 없음). head 전체에서 `큰 파일\|max_file_mb`는 README.md:115 한 곳뿐이다 | 마스터가 정한다: 예외 규칙을 설계에 반영하거나, 다음 문서 MR에서 `rules/git-workflow.md`에 규칙 문장과 `하네스` 표시를 두고 링크한다. 그 뒤 S9를 다시 돈다 |
| 3 | minor (`설계 이의`) | head/council/roles/challenger.md:12, head/council/README.md:125-126, head/council/meeting.md:28·93 | L3 회의에서 반론자 출력 형식이 두 갈래다. 지적의 근거 표는 L3를 "독립 의견"으로만 두고, meeting.md는 모든 멤버가 독립 의견으로 답하라고 한다. challenger.md는 "지적 표와 버린 지적 표만"이라고 한다. council-isolated.md:12는 역할 파일의 출력 형식을 그대로 따르라고 한다. 이 충돌은 기준 판본에도 있었다(반론 표 vs 독립 의견). 이번에 형식 불일치가 `실행 안 됨`(재시도 뒤 사용자에게)으로 이어지게 되어 판정이 갈릴 수 있다. 명세 3.1 표도 L3에 반론자 형식을 정하지 않았다 | council/README.md:125 지적 표의 쓰는 곳 "마일스톤 1단계·4단계·영역 산출물 리뷰, L1 검토·재확인, L2 검증"(L3 없음), :126 "독립 의견 \| L3 회의". meeting.md:28 "각 멤버는 결정 질문마다 [독립 의견 형식]으로 답한다". challenger.md:12 "아래 지적 표와 버린 지적 표만". meeting.md:93 "형식 불일치(… 출력 표의 형식이 아님 …) … 1회 재시도" | 설계에서 L3 반론자 형식을 정한다. 지적 표로 정하면 3.1 표의 쓰는 곳에 "L3 반론자"를 넣는다 |
| 4 | minor | head/milestone/README.md:406, head/council/meeting.md:93 | `실행 안 됨` 규칙(조건 다섯, 1회 재시도, 0건으로 세지 않음)이 두 곳에 조건 목록째 들어 있다. 어느 쪽이 원본인지 적혀 있지 않다. 두 곳이 이미 다르다: meeting.md에만 형식 불일치 세부("0건인데 확인한 범위 없음 포함")와 "일부만 읽음은 측정 칸" 문장이 있다. 마일스톤 쪽 판단 역할(4단계 리뷰어, 7단계 QA 판정)은 회의 절차의 "기록" 절을 링크로 따라가야 한다 | milestone/README.md:406 "리뷰어 호출이 출력 없음, 오류, 시간 초과, 역할 파일을 못 찾음, 형식 불일치면 1회 재시도한다 … ([회의 절차](../council/meeting.md#기록))". meeting.md:93은 같은 목록에 세부가 더 있다. 원칙 1절 DRY "같은 업무 규칙이 두 곳에 있으면 하나로 모은다" | 한쪽을 원본으로 두고 다른 쪽은 링크 한 줄로 줄인다(예: council/README.md "지적의 근거" 옆에 두거나 meeting.md를 원본으로 명시). milestone:297 문장도 함께 본다 |
| 5 | minor | head/README.md:117-119 (M1 행 3개) | 명세는 "AC5 ④로 확인한" 어긴 지시문을 넣으라고 한다. 그런데 AC5 ④를 재기 전에 기대값으로 채웠다(결정 1). ③행 "측정값은 기록에 그때그때 적는다(skills/milestone/SKILL.md#공통)"는 M1 162행(과제 기록 안 규칙)을 Plugin 지시문에 맞춘 추정이다. 위반 날짜 `2026-11-15`도 기록 파일 이름 날짜(0단계 컨펌일)라서 실제 위반 날짜인지 확인되지 않았다 | F-PL-01.md:118 "이번 반영 때 AC5 ④로 확인한 M1의 어긴 지시문을 첫 행들로 넣는다(위반 기록 `project-flow-m1`)". implementer-report.md:52 "③은 M1 162행이 그 마일스톤 기록 안에 정한 측정 규칙을 어긴 것이라, Plugin 쪽에서 가장 가까운 지시문을 골랐다" | 7단계 S5 ④ 판정 결과와 세 행을 대조한다. 다르면 고친다(head가 바뀌면 4단계는 바뀐 부분만 다시 본다) |
| 6 | minor | head/README.md:87 "호출 기록 위치" 칸 | Claude Code 호출 기록 경로는 특정 버전에서 본 관찰인데 버전이 없다. 명세는 툴 버전별 관찰을 툴 표에 두라고 한다. 버전이 없으면 툴이 바뀐 뒤 이 경로가 맞는지 판단할 수 없다 | F-PL-01.md:165 "툴 버전별 관찰은 툴 표와 그 과제의 기록에만 둔다". implementer-report.md:55 "이 PC에서 본 경로 구조(… 2.1.325)로 적었다". README.md:87에는 버전이 없다 | `grep -n '2\.1\.' head/README.md`를 돌리면 0이다. 칸에 "(<버전>에서 확인)"을 더할지 정한다 |
| 7 | minor | head/milestone/templates/milestone-log.md:23-25 (0절 표), head/milestone/README.md:396 | 상한 기준이 "L1: 검토 대상 문서 판본(기록의 검토 표에 SHA)"인데, 기록 템플릿에 L1 검토 표의 SHA·기준 칸이 없다. 0절 표의 결정 칸은 옛 "채택 / 기각 / 보류"라서, 3.2 적용 대상인 L1 재확인의 응답 분류(고침/반박/넘김/기록만)와 "마스터는 본표 행을 버리지 않는다"와 어긋난다. 명세 3.8의 milestone-log 항목에는 0절이 없어서 범위 밖일 수 있다 | milestone/README.md:396 "L1: 검토 대상 문서 판본(기록의 검토 표에 SHA)". milestone-log.md:23 "\| # \| 심각도 \| 대상 \| 반론·지적과 근거 \| 결정 \| 이유 \|", :25 "채택 / 기각 / 보류". council/README.md:134 "마스터는 본표 행을 버리지 않는다" | 0절 표에 SHA(기준)와 응답 분류 칸을 둘지 마스터가 정한다. 범위 밖이면 기록만 한다 |

## 설계에 추가한 결정 판단 (implementer-report.md "설계에 추가한 결정")

- 1 (M1 행 내용): 범위 안이다. 다만 AC5 ④보다 먼저 채운 추정이 섞여 있다. 위 #5.
- 2 (링크 없는 강제 장치 행): 명세 3.5·AC9에 없는 예외 규칙을 Plugin 본문(README.md:107)에 넣었다. 위 #2.
- 3 (`CI` 표시를 milestone/README.md:276에 둠): `paths` 제약 안에서 짝을 맞춘 것이라 범위 안이다. 다만 규칙 원래 문장(구현자 말로는 git-workflow 5절)에는 표시가 없고 사본 문장에만 있다. 다음에 git-workflow를 고칠 때 옮길 후보로 기록해 둔다.
- 4 (Claude Code 격리 `미확인`): 명세 3.7 "시험 안 함 → `미확인`"과 맞는다. AC7이 통과하면 7단계 전에 head가 바뀌므로 4단계 바뀐 부분 재리뷰가 필요하다(milestone/README.md:307). 버전 누락은 위 #6.
- 5 (기존 툴 표에 칸 추가, `README.md#새-과제에-붙이기` 링크): 범위 안이다. anchor가 heading "새 과제에 붙이기"와 맞는다.
- 6 (`7-<에이전트 이름>-S4a-…`): 명세 3.9 예시와 AC11 ④가 서로 충돌하는데 AC 쪽으로 풀었다. 타당하다. 설계 반영 때 3.9 예시를 고칠 대상으로 남긴다.
- 7 (meetings/README.md 문장을 일반화): 헌법 "과제 고유 값 넣지 않음"에 맞는다. A9.5의 "7단계 판정 전"(milestone/README.md:440)도 있다.
- 8·9·10: 범위 안이다. 9는 3.1(근거 빔·인용 없음 → 다시 돌림)과 3.3(형식 불일치 → 실행 안 됨)을 맞게 나눴다(models.md:37).

## 확인한 범위

- 3.1: council/README.md "지적의 근거" 절(출력 표 3종, 근거 두 형태, 미확인, 버린 지적, 기계 기준 ①②, 다시 돌림 모델, 근거 미달, 미확인 전제 확인). roles 12개 출력 칸 링크와 0건 형식. challenger 버린 지적 표와 "하지 않는 것" 문장. models.md:37 링크. opinion.md 확인 방법 칸·0건 형식. meeting.md:28·71 L2 지적 표.
- 3.2: milestone/README.md 새 절(응답 4분류, 재확인 입력·답, 같은 지적, churn, 상한 기준 5종, 깨끗한 라운드, 단계 판정 3종, mermaid). 옛 상한 문장(47·50·158·166·268·270·351·449, SKILL "2회까지"·"blocker·major 0")이 없어지고 링크로 바뀐 것을 삭제 줄 grep으로 봤다. engineering-principles 6절 문장. implementer "사용자 넘김 대기". 구현 보고 멈춘 이유.
- 3.3: meeting.md 기록 절, report.md 참석 표 상태 칸, 1·4단계·산출물 끝나는 조건의 "리뷰어 전원 실행됨", 7단계 QA 판정 처리(milestone:297, SKILL:65), retry 이름.
- 3.4: milestone:299 두 문장, runner 2a 링크(#7-qa).
- 3.5: AGENTS 표시 규약·원칙 6, README 강제 장치 표(칸 6개, M1 행), 9절 회고 bullet, milestone-log 어긴 지시문 필수 표.
- 3.6: milestone-log 측정 절 칸 전부.
- 3.7: council/README 격리 호출 절(보장/못 막음, 역할 표, 절차 1~4, 자료 묶음 표, 직접 읽기, 툴 확인 시험, 격리 미확인), 툴 표 칸 6개와 값, council-isolated.md 머리말(`tools: Read, Grep, Glob`, `omitClaudeMd: true`, model 없음)과 본문, meeting.md 0절, milestone 34·165·264·296·351행, SKILL 40·58·65·81행, skills/council 3·6.
- 3.9: milestone "리뷰 원문 보존" 절과 그 절로 가는 링크(council/README:67·191, meeting:75·92, skills 2곳), 두 번째 문서 issue를 4단계 시작 때 만드는 것(milestone:159·261·277·334, SKILL:29·60).
- 3.10: models.md:34-36, SKILL:58.
- 툴 중립(AC11 ④): council/·milestone/·rules/·AGENTS에서 `omitClaudeMd` 0, council/·milestone/·rules/에서 `council-isolated` 0을 눈으로 확인했다. council-member.md는 diff 대상에 없다(AC11 ①).
- anchor 대조: `#리뷰-지적-처리응답과-재확인`, `#리뷰-원문-보존`, `#격리-호출`, `#지적의-근거`, `#강제-장치`, `#새-과제에-붙이기`, `#5-mr`, `#7-qa`, `#0-소집`, `#기록`, `#공통`, `#결함이-나왔을-때`, `#주체와-권한` 모두 heading과 맞는다.
- 확인하지 못한 것: rules/git-workflow.md가 묶음에 없어서 강제 장치 표의 `#2-기준-branch`·`#4-커밋-메시지` 링크 4개가 본문 표시 줄(기준 판본 30·49·56·57행)과 뜻까지 맞는지(특히 "보호 데이터 파일 stage 금지"가 4절에 있는지)는 보지 못했다. 저장소 issue(AC ID·CP ID·paths·verify)가 묶음에 없어서 `paths` 밖 파일과 `verify` 범위는 대조하지 못했다. 부록 A 문구 대조는 지시대로 하지 않았다(7단계).
- 데이터 규칙: 이 묶음에 고객 데이터·비밀값이 없고, 결과에도 쓰지 않았다.
