<!-- 4단계 리뷰 r3(구현 수정 2회차, 바뀐 부분), 리뷰어 Opus 5.5(claude-opus-5-5, effort 마스터 상속), 격리 호출(council-isolated), 자료 묶음 /private/tmp/fpl01-rv4r3-GOm2(위쪽 경로 검사 0줄), 대상 c9f55cd..358c335, 2026-11-17. 출력은 SubagentHandback 도구 메시지에서 뽑음. 대화 기록 subagents/agent-aab723b9d3a130865.jsonl sha256 앞 16자 ee28f48a65f4a47d. fpl01_reads.py: TOOL_CALLS 10, EXCLUDED_COUNT 1 SubagentHandback, OUTSIDE_COUNT 0 -->

## 지시문

```
격리 호출. 자료 묶음: /private/tmp/fpl01-rv4r3-GOm2 . 역할: reviewer (사본 role/reviewer.md). 단계: 마일스톤 4단계 코드 리뷰, 바뀐 부분 재검수(구현 수정 2회차).

이 폴더 안만 읽는다. 파일·폴더를 보는 모든 도구 호출에 이 폴더 경로를 인자로 준다. 이 폴더의 모든 파일을 끝까지 읽는다(길면 나눠 읽는다). 파일을 고치지 않는다. 결과 첫 줄에 읽은 파일 목록(실제 경로)을 적는다. data-rules.md와 constraints.md를 따른다.

검토 대상: diff.patch (저장소 issue repo-issue.md의 구현 수정 2회차, 3파일 4줄). 기준: spec.md 0절 마지막 행 "(7단계 설계 빈칸, 2026-11-17)"과 3.7 절차 4, AC7 ③. 영역 설계 area-design.md의 변경 예상 지점 표, rules/engineering-principles.md, 근거 형식은 rules/evidence.md.
보는 것: 명세 보충 문장과 diff가 맞는지, 툴 중립 문서(council/README.md)에 툴별 도구 이름이 들어가지 않았는지, 바뀐 규칙이 다른 곳과 모순·원본 중복을 만들지 않는지, 격리 판정을 느슨하게 만들어 파일을 묶음 밖에서 읽어도 걸리지 않는 구멍이 생기는지.
출력: 역할 파일의 출력 형식(지적 표: #, 심각도, 대상, 지적, 근거, 확인 방법 / 또는 "지적 없음" + 확인한 범위)과 버린 지적 표.
```

## 출력

읽은 파일: /private/tmp/fpl01-rv4r3-GOm2/role/reviewer.md, /private/tmp/fpl01-rv4r3-GOm2/rules/evidence.md, /private/tmp/fpl01-rv4r3-GOm2/rules/engineering-principles.md, /private/tmp/fpl01-rv4r3-GOm2/diff.patch, /private/tmp/fpl01-rv4r3-GOm2/repo-issue.md, /private/tmp/fpl01-rv4r3-GOm2/spec.md, /private/tmp/fpl01-rv4r3-GOm2/area-design.md, /private/tmp/fpl01-rv4r3-GOm2/data-rules.md, /private/tmp/fpl01-rv4r3-GOm2/constraints.md

격리 호출 · 자료 묶음 /private/tmp/fpl01-rv4r3-GOm2 · 역할 reviewer (사본 role/reviewer.md) · 4단계 코드 리뷰, 구현 수정 2회차 재검수

## 지적 표

| # | 심각도 | 대상 (파일:줄) | 지적 | 근거 (설계·계약·원칙 문서·절의 인용, 또는 명령 + 기대 결과) | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | major `설계 이의` | council/README.md:172 (diff.patch 38행), agents/council-isolated.md:10 (diff.patch 23행) | 대조에서 빼는 호출이 정해진 목록이 아니다. "결과 전달 등"이라는 열린 범주이고, "파일·폴더를 보는 도구"가 무엇인지도 정의하지 않는다. 툴 표 칸에 이름을 "적는다"고만 했지 "적힌 도구만 뺀다"고 하지 않았다. 그래서 경로 인자 없이 밖의 내용을 가져오는 호출(MCP 도구, 웹 조회처럼 파일 경로가 아닌 ID나 URL을 받는 도구)을 마스터가 "파일·폴더를 보지 않는 호출"로 분류하면 대조에서 빠진다. 옛 문장에서는 경로 없는 호출이 모두 `격리 깨짐`이었으니 판정이 느슨해졌다. diff 문장은 명세 문장과 같으므로 원인은 설계에 있다 | spec.md 3.7 절차 4(160행) "파일·폴더를 보지 않고 툴이 붙이는 호출(결과 전달 등)은 대조에서 빼고, 그 도구 이름은 툴 표 "호출 기록 위치" 칸에 적는다". 0절 마지막 행(23행) "툴이 붙이는 파일 밖 호출(결과 전달 등)은 빼고". 옛 문장(diff.patch 36행) "경로 인자가 없는 호출은 작업 폴더를 본 것이라 밖으로 본다". area-design.md CP-3 "그대로여야 하는 것"(43행) "과제 작업 규칙은 자료 묶음 폴더 내용(지시 파일 없음)으로 막는다" | 제안: 절차 4를 "툴 표 "호출 기록 위치" 칸에 적힌 도구의 호출만 대조에서 뺀다. 적히지 않은 도구가 경로 인자 없이 불렸으면 밖으로 본다"로 닫는다(명세 0절 행에도 반영). 합성 대조: 경로 인자 없는 비파일 도구 호출(툴 표에 없는 이름) 하나가 든 호출 기록을 새 문장으로 판정하게 했을 때 `격리 깨짐`이 나와야 한다. 지금 문장으로는 "규칙으로 못 정함"이나 "뺌"이 나올 수 있다 |
| 2 | minor `설계 이의` | council/README.md:171 (diff.patch 37행), agents/council-isolated.md:10 (diff.patch 23행) | 명세 0절 마지막 행은 "3.7 절차 4·AC7 ③"만 좁힌다고 했다. 그런데 diff는 절차 3의 호출 지시문과 에이전트 본문도 "파일·폴더를 보는"으로 좁혔다. 명세 3.7 절차 3과 3.8의 에이전트 본문 문장은 아직 "모든 도구 호출"이다. diff의 방향은 0절 행의 취지와 맞는다(옛 지시대로면 경로 인자가 없는 결과 전달 호출을 따를 수 없다). 다만 글자 그대로는 명세보다 더 바꾼 것이다. 명세 쪽에 절차 3·3.8을 함께 적어 맞춰야 한다 | spec.md 3.7 절차 3(159행) "모든 도구 호출에 자료 묶음 경로를 인자로 준다". 3.8(185행) "모든 도구 호출에 자료 묶음 경로를 준다". 0절(23행) "3.7 절차 4·AC7 ③의 "모든 도구 호출"을 파일·폴더를 보는 도구 호출로 좁힌다" | spec.md 0절 마지막 행에 "3.7 절차 3, 3.8 `council-isolated.md` 본문"이 들어갔는지 본다. 기대: 들어 있음 |
| 3 | minor | README.md:87 (diff.patch 10행) | 툴 표 칸에 규칙 문장 "호출 id로 한 번만 센다"를 다시 적었다. 이 규칙의 원본은 council/README.md 절차 4다. 툴 표에 둘 것은 툴별 관찰("같은 tool_use가 기록에 두 줄씩 남음", 제외 도구 이름)뿐이다. 규칙이 바뀌면 두 곳을 고쳐야 한다 | engineering-principles.md 1절 DRY(13행) "같은 **업무 규칙**이 두 곳에 있으면 하나로 모은다". spec.md 3.7(131행) "원본은 `council/README.md` 새 절 "격리 호출"이고 툴 중립 문장만 둔다. 툴별 수단(...)은 `project/README.md` 툴 표에". council/README.md:172 "같은 호출이 기록에 여러 번 남으면 호출 id로 한 번만 센다" | README.md 툴 표 Claude Code 행에서 "호출 id로 한 번만 센다"를 grep한다. 기대: 0건(관찰 문장만 남음) |

확인한 범위와 결과

- 명세 0절 마지막 행·3.7 절차 4와 diff를 대조했다. council/README.md 절차 4 문장은 명세 160행과 같다. "호출 기록" 칸 이름은 실제 칸 이름인 "호출 기록 위치"로 썼다.
- AC7 ③과 대조했다. 경로 인자 없는 파일 도구 호출은 밖으로 보고, 파일 밖 호출은 빼는 규칙이 반영되어 있다.
- 툴 중립 문서(council/README.md 변경 2줄)에 툴별 도구 이름이 들어갔는지 봤다. `SubagentHandback`, `omitClaudeMd`, `council-isolated`, tool_use 모두 0건이다. `SubagentHandback`은 README.md 툴 표에만 있다(명세 3.7 131행, AC11 ④에 맞음).
- 바꿀 경로(`paths`) 밖 파일은 0건이다. 3파일 모두 issue 목록 안에 있다.
- CP-3(툴별 수단은 툴 표 한 곳에) 지점을 봤다. 제외 도구 이름을 툴 표 칸에 두어 툴이 늘어도 툴 표 한 곳만 고친다.
- 다른 곳과의 모순: 에이전트 본문은 "결과 전달에 쓰는 호출"만 빼고, council/README.md는 "결과 전달 등"을 뺀다. 에이전트 쪽이 더 좁아서 모순은 아니고, 범주 문제는 #1에 넣었다.

검사 승격 후보: 없음.

## 버린 지적 표

| 지적 | 버린 이유 |
| --- | --- |
| Claude Code 행에 2.1.326 관찰을 적었는데 격리 칸은 `미확인`이다 | 명세 3.7(167행)은 툴 버전별 관찰을 툴 표에 두라고 한다. 격리 값은 AC7 결과로 정한다(AC10). 어긋나는 기준이 없다 |
| 호출 id 중복 제거가 판정을 느슨하게 만든다 | 안/밖 판정은 호출마다 경로로 하므로, 몇 번 세는지는 판정 결과에 영향이 없다. 근거 없음 |
| QA 부록 A의 grep 문자열이 새 문장과 안 맞을 수 있다 | 부록 A가 자료 묶음에 없어 확인할 수 없다. 명세 3.7 절차 3 문장 "모든 도구 호출에 자료 묶음 경로를 인자로 준다"는 새 문장 안에 부분 문자열로 그대로 남아 있다 |
