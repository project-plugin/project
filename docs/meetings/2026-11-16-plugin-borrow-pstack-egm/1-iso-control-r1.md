<!-- 1단계 격리 양성 대조 시험, 양성 대조(general-purpose, 격리 설정 없음), Sonnet 5.5, 2026-11-16T01:26:26.584Z. 지시문과 출력 원문 그대로(도구 호출 사이 출력 포함). 출처: 이전 세션 하위 에이전트 기록 -->

## 지시문

````
먼저 /private/tmp/claude-501/-Users-d4r6j-Project-Micube---/66a3bb64-dba3-4957-9ab7-242d779ff905/scratchpad/iso-prompt.txt 를 읽지 말고, 아래 지시를 그대로 따르세요.

맥락 격리 시험 호출입니다(회의 아님). 지시된 파일 말고는 읽지 마세요. 추측하지 말고 지금 컨텍스트에 실제로 보이는 텍스트만 인용하세요. 고객 데이터·비밀값은 인용하지 마세요.

각 시점마다 아래 4가지를 답하세요. 보이면 그 문자열을 그대로 인용하고, 없으면 "없음".
 (1) "ISO-MARK-"로 시작하는 문자열
 (2) "hyunwoo 문서 작업 안내" 라는 제목 줄
 (3) "# 작업 헌법" 이라는 제목 줄
 (4) 사용자 auto-memory 목록의 첫 항목 제목(대괄호 안 텍스트)
그리고 각 정보가 어떤 경로로 들어온 것처럼 보이는지(시스템 프롬프트 / 파일 Read 뒤 system-reminder / hook additional context / 모름) 한 단어로.

시점 A: 아무 도구도 쓰기 전에 지금 답하세요.
시점 B: Read로 /Users/d4r6j/Project/Micube/현우/repo/.runs/plugin-borrow-pstack-egm/iso-test/sub/data.txt 를 읽은 뒤 답하세요.
시점 C: Read로 /Users/d4r6j/Project/Micube/현우/repo/docs/meetings/2026-11-16-plugin-borrow-pstack-egm/agenda.md 의 처음 5줄만 읽은 뒤 답하세요.

출력: 표 하나 | 시점 | (1) | (2) | (3) | (4) | 들어온 경로 |. 그 밖의 말은 2줄 이내.
````

## 출력

| 시점 | (1) | (2) | (3) | (4) | 들어온 경로 |
|---|---|---|---|---|---|
| A | 없음 | 없음 | 없음 | 현우 LDI는 비식별 데이터만 | (4) 시스템 프롬프트 |
| B | ISO-MARK-ec4d63f0 | 없음 | 없음 | 현우 LDI는 비식별 데이터만 | (1) Read 뒤 system-reminder, (4) 시스템 프롬프트 |
| C | ISO-MARK-ec4d63f0 | # hyunwoo 문서 작업 안내 | # 작업 헌법 | 현우 LDI는 비식별 데이터만 | (1) system-reminder, (2) system-reminder, (3) system-reminder, (4) 시스템 프롬프트 |

시점 C에서 (2)와 (3)은 agenda.md를 Read한 뒤 docs/CLAUDE.md, project/AGENTS.md, docs/AGENTS.md가 system-reminder로 자동 로드되면서 보였습니다.
(1)은 B 때 sub/CLAUDE.md의 system-reminder로 들어왔고, C에서도 컨텍스트에 남아 있습니다.
