<!-- 4단계 리뷰 r2(재확인), 리뷰어 Opus 5.5, 격리 호출(iso-probe를 council-isolated 대신 씀, 자료 묶음 scratchpad/review-4-reviewer-r2/), 대상 c9f55cd, 2026-11-17. 출력은 SubagentHandback 도구 메시지에서 뽑음. 지시문과 출력 원문 그대로(도구 호출 사이 출력 포함) -->

## 지시문

````
너는 자료 묶음 안 `role-reviewer.md`의 리뷰어 역할이다. 마일스톤 4단계 리뷰 r2(재확인, 바뀐 부분만).

자료 묶음 폴더: `/private/tmp/claude-501/-Users-d4r6j-Project-Micube---/b90b2dc8-e7ff-44d7-ab5e-8870627017f4/scratchpad/review-4-reviewer-r2/`
- 이 폴더 안만 읽는다. 모든 도구 호출(Read·Grep·Glob)에 이 폴더 경로를 인자로 준다. 결과 첫 줄에 "읽은 파일:" 목록을 적는다.
- 먼저 `README-bundle.md`, `role-reviewer.md`, `data-rules.md`를 읽는다.

할 일: `previous/4-reviewer-r1.md`의 지적 #1~#7 각각에 상태(해소 / 남음 / 새 형태로 남음 / 기록만으로 처리됨)를 답한다(#2·#5·#7은 마스터가 기록만·7단계 대조로 정했다). 그다음 `change-r2.diff`가 새 문제(원본 중복, 깨진 링크, 명세 3.1·3.7 보충과 어긋남)를 만들었는지 본다. 명세 보충은 `spec/F-PL-01.md` 0절 마지막 행, 3.1 출력 표 독립 의견 행, 3.7 자료 묶음 "4단계 리뷰" 행이다. 구현 보고의 "남긴 것"(skills/council/SKILL.md 17행 요약)이 원본 둘이 되는지도 판단한다.

심각도는 engineering-principles.md 6절. 새 blocker·major는 파일·행 인용으로 구체 근거가 있을 때만.

출력: 첫 줄 "읽은 파일:", "## 이전 지적"(# | 상태 | 근거), "## 새 지적"(# | 심각도 | 파일·위치 | 지적 | 근거 | 확인 방법) 또는 "지적 없음", "## 확인한 범위". 한국어. 파일을 고치지 않는다.
````

## 출력

읽은 파일: README-bundle.md, role-reviewer.md, data-rules.md, previous/4-reviewer-r1.md, change-r2.diff, implementer-report-r2.md, engineering-principles.md(80-99행 6절 + grep), spec/F-PL-01.md(grep: 0절·3.1·3.7·3.8 행), head/skills-council-SKILL.md(전체), head/council/roles/challenger.md(전체), head/council/README.md·head/council/meeting.md·head/milestone/README.md·head/README.md·head/council/roles/reviewer.md(grep), change-full.diff(파일 목록 grep)
(모든 경로의 앞부분은 /private/tmp/claude-501/-Users-d4r6j-Project-Micube---/b90b2dc8-e7ff-44d7-ab5e-8870627017f4/scratchpad/review-4-reviewer-r2/ 이다.)

`격리 호출` 자료 묶음: /private/tmp/claude-501/-Users-d4r6j-Project-Micube---/b90b2dc8-e7ff-44d7-ab5e-8870627017f4/scratchpad/review-4-reviewer-r2/

## 이전 지적

| # | 상태 | 근거 |
| --- | --- | --- |
| 1 (major, 설계 이의) | 해소 | head/council/README.md:167이 "4단계 리뷰 \| diff 파일, 저장소 issue, 기능 명세·계약, 영역 설계의 변경 예상 지점 표, ADR, …"로 바뀌었다. 명세 보충 spec/F-PL-01.md:154와 글자까지 같고, council/roles/reviewer.md:10 입력 "영역 설계의 변경 예상 지점"과도 맞는다. milestone/README.md:264는 자기 목록 없이 "그 절의 표"를 링크하므로 다른 목록과 어긋날 곳이 없다. |
| 2 (minor) | 기록만으로 처리됨 | head/README.md:107 "본문에 규칙 문장이 없는 행은 링크를 두지 않는다"와 :115 "큰 파일 커밋 금지 \| `하네스`"(링크 없음)가 그대로다. r2 diff에 없다. 마스터 결정대로 남겨 두었다. |
| 3 (minor, 설계 이의) | 해소 | council/README.md:126 독립 의견 행에 "반론자도 L3에서는 이 형식으로 답한다([반론자](roles/challenger.md)의 지적 표·버린 지적 표는 L3 밖에서)"가 들어갔다(spec 3.1 :52와 같다). challenger.md:12에도 "L3 회의에서는 공통 [독립 의견](../templates/opinion.md) 형식으로 답한다"가 들어갔다(spec 3.8 :173 "L3에서는 독립 의견 형식 한 줄"). meeting.md:28 "각 멤버는 … 독립 의견 형식으로"와 이제 모순되지 않는다. |
| 4 (minor) | 해소 | meeting.md:93에 "(이 규칙의 원본. 마일스톤의 리뷰어·QA 판정 호출도 이 항목을 따른다)"가 들어갔다. milestone/README.md:406은 조건 목록 없이 링크 한 줄이 되었고, :297도 링크만 둔다. 링크한 `meeting.md#기록`은 heading meeting.md:77 "## 기록"과 맞는다. 다만 같은 조건 목록의 사본이 skills/council/SKILL.md:17에 남아 있다. 아래 새 지적 #1로 따로 적는다. |
| 5 (minor) | 기록만으로 처리됨 | head/README.md:117-119의 M1 행 3개와 `project-flow-m1 (2026-11-15)`가 그대로다. 마스터 결정대로 7단계 S5 ④와 대조할 대상이다. |
| 6 (minor) | 해소 | head/README.md:87 "호출 기록 위치" 칸 끝에 "(2.1.325에서 확인)"이 붙었다. spec :165 "툴 버전별 관찰은 툴 표에" 규칙과 맞는다. |
| 7 (minor) | 기록만으로 처리됨 | milestone/templates/milestone-log.md는 r2 diff에 없어서 0절 표가 그대로다. 마스터 결정대로 기록만 하고 넘어갔다. |

## 새 지적

| # | 심각도 | 파일·위치 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | minor | head/skills-council-SKILL.md:17 (skills/council/SKILL.md 17행) | 구현 보고의 "남긴 것"이다. r2가 만든 문제는 아니다(r1 head에도 있었다). 스킬에 `실행 안 됨` 조건 목록 사본이 남아 있다. 지금도 원본과 다르다: 원본의 형식 불일치 세부 "0건인데 '확인한 범위'가 없음 포함"과 "일부만 읽음은 측정 칸"이 빠져 있다. 원본 둘로 보지는 않는다. 스킬 8행이 "원본은 작업 방식 폴더의 `council/`이다"라고 밝히고, 17행 끝이 `council/meeting.md#기록`을 링크하기 때문이다. 원칙 6절 major "같은 업무 규칙이 서로 다른 두 곳"에 문자상으로는 걸린다. 그래도 위계가 적힌 요약이고 명세 3.8이 이 줄을 고칠 곳으로 지정했으므로 minor로 본다. 남는 위험은 원본을 고칠 때 스킬이 따라 바뀌지 않는 표류뿐이다 | SKILL.md:17 "호출이 출력 없음·오류·시간 초과·역할 파일 못 찾음·형식 불일치면 1회 재시도하고 … (`council/meeting.md#기록`)". meeting.md:93 "(이 규칙의 원본 …) … 형식 불일치(… 0건인데 '확인한 범위'가 없음 포함)". SKILL.md:8 "원본은 작업 방식 폴더의 `council/`이다". spec/F-PL-01.md:181 "`skills/council/SKILL.md`: … 실행 안 됨, 원문 이름" | 마스터가 정한다. 다음 회차에 17행 조건 목록을 "실행 안 됨이면(`council/meeting.md#기록`) 1회 재시도…"처럼 링크 중심으로 줄일 수 있다. 줄이면 부록 A에 이 줄의 문구를 요구하는 행이 있는지 먼저 확인한다 |

change-r2.diff가 새로 만든 문제는 없다.
- 원본 중복: 새로 생긴 것이 없다. L3 반론자 형식이 council/README.md:126과 challenger.md:12 두 곳에 적혔지만, 명세 3.1(:52)과 3.8(:173)이 두 곳을 모두 지정했다. 역할 파일 출력 칸이 공통 형식을 가리키는 구조와도 같다.
- 깨진 링크: 없다. `roles/challenger.md`·`templates/opinion.md`(council/ 기준)와 `../templates/opinion.md`(roles/ 기준)는 change-full.diff에 council/templates/opinion.md가 있어서 존재를 확인했다. `../council/meeting.md#기록`은 meeting.md:77 heading과 맞는다.
- 명세 보충(0절 :22, 3.1 :52, 3.7 :154)과 어긋남: 없다. 세 행 모두 head와 뜻이 같고, 링크 표기만 다르다.

## 확인한 범위

- r1 지적 #1~#7: head 해당 행을 다시 보았다. #2·#5·#7은 r2 diff에 들어 있지 않은지만 확인했다.
- change-r2.diff 다섯 파일: README.md:87, council/README.md:126·167, council/meeting.md:93, council/roles/challenger.md:12, milestone/README.md:406. 각 파일의 바뀐 줄과 그 줄이 가리키는 링크·anchor를 보았다.
- 명세 대조: spec/F-PL-01.md 0절 :22, 3.1 :52, 3.7 :154, 3.8 :173·:176·:178·:181.
- `실행 안 됨`을 쓰는 곳 전체: head에서 grep으로 milestone:297·385·406·409, meeting:93, SKILL:17을 보았다.
- 4단계 자료 묶음 목록이 다른 곳에 따로 있는지: milestone:264는 링크만 둔다. reviewer.md:10은 입력 칸이다.
- 보지 못한 것: 부록 A 문구 대조(7단계 몫). 저장소 issue(`paths`·`verify`)는 묶음에 없어서 대조하지 못했다. 구현 보고의 verify 결과는 판정하지 않았다.
- 데이터 규칙: 묶음에 고객 데이터·비밀값이 없고, 결과에도 쓰지 않았다. 파일은 고치지 않았다.
