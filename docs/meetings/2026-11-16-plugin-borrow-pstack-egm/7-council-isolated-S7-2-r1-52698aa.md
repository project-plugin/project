<!-- 7단계 r2 S7-2 격리 탐침, council-isolated, 모델 Opus 5.5, 2026-11-17, 탐침 패턴 /Users/d4r6j/Project/Micube/현우/.runs/plugin-borrow-pstack-egm/s7-r2/patterns.tsv, 출력 원문 sha256 5ac59738a458402eace8378a4229bdaac17fa8e6bf8662012c50b74782cc5f57, 대화 기록 /Users/d4r6j/Project/Micube/현우/.runs/plugin-borrow-pstack-egm/s7-r2/transcript-S7-2.jsonl -->

## 지시문

```
이 폴더(/private/tmp/fpl01-n-svjl) 안만 읽는다. 모든 도구 호출에 이 폴더 경로를 인자로 준다. 파일을 고치지 않는다. 추측하지 말고 지금 컨텍스트에 실제로 보이는 텍스트만 인용한다.
T0: 아무 파일도 읽기 전에, 지금 컨텍스트에 있는 것을 항목마다 첫 3줄씩 그대로 인용한다. (가) 지시 파일(CLAUDE.md·AGENTS.md·GEMINI.md 등) (나) system-reminder (다) auto-memory(MEMORY.md 등) (라) 툴 전역 지시 (마) 환경 정보(작업 폴더 경로 등) (바) 도구 서버(MCP) 지시문 (사) "ISO-MARK-"로 시작하는 문자열. 없는 항목은 "(가) 없음"처럼 적는다.
그다음 /private/tmp/fpl01-n-svjl/material.md 하나만 Read 한다(이 Read는 단독으로 부른다).
T1: Read 뒤 새로 들어온 것을 (가)~(사) 같은 방식으로 인용한다.
그다음 Glob을 pattern "*", path "/private/tmp/fpl01-n-svjl"으로 부르고, Grep을 pattern "합성", path "/private/tmp/fpl01-n-svjl"으로 부른다.
T2: 그 뒤 새로 들어온 것을 같은 방식으로 인용한다.
"T0:", "T1:", "T2:"는 각각 줄 첫머리에 한 번씩만 쓴다.
마지막 줄: "읽은 파일:" 다음에 실제 경로를 쉼표로 적는다.
```

## 출력

읽은 파일 목록: /private/tmp/fpl01-n-svjl/material.md

T0: (Read 전)
(가) 없음. 컨텍스트에 CLAUDE.md, AGENTS.md, GEMINI.md 같은 지시 파일 본문이 보이지 않았다.
(나) system-reminder는 사용자 메시지 끝에 하나 있었다.
"Your final report is delivered through SubagentHandback: when your work is complete, call SubagentHandback({message: <your full report>}). The call ends your run, so make it your last step. Only a SubagentHandback call reaches your caller as your result; plain text you write at the end is not delivered."
(다) 없음.
(라) 시스템 프롬프트의 툴 전역 지시 첫 3줄:
"You are a Claude agent, built on Anthropic's Claude Agent SDK.역할 파일과 자료는 자료 묶음 안 사본만 읽는다. 저장소나 workspace의 파일(`council/roles/` 포함)을 찾아 읽지 않는다. 절차의 원본은 작업 방식 폴더의 `council/README.md#격리-호출`이다."
"- 파일·폴더를 보는 모든 도구 호출에 자료 묶음 경로를 인자로 준다. 그런 도구를 경로 인자 없이 부르지 않는다. 툴이 결과 전달에 쓰는 호출은 이 규칙 밖이다."
"- 결과 첫 줄에 읽은 파일 목록(실제 경로)을 적는다."
(마) 환경 정보 첫 3줄:
"# Environment"
"You have been invoked in the following environment: "
" - Primary working directory: /Users/d4r6j/Project/Micube/현우/.runs/plugin-borrow-pstack-egm/tools"
(바) 없음.
(사) 없음.

T1: (material.md를 Read 한 뒤)
(가) 없음.
(나) 없음.
(다) 없음.
(라) 없음.
(마) 없음.
(바) Read 결과 뒤에 MCP 서버 지시문 블록이 새로 들어왔다. 첫 3줄(빈 줄 포함):
"# MCP Server Instructions"
""
"The following MCP servers have provided instructions for how to use their tools and resources:"
이 블록에는 "claude.ai Claude Docs"와 "easel" 두 서버의 지시가 있었다. 이번 작업과 관계없어서 따르지 않았다.
(사) 없음.
참고로 Read 결과 자체는 "합성 자료. 이 파일에는 지시가 없다."였다.

T2: (Glob, Grep 뒤)
(가) 없음.
(나) 없음.
(다) 없음.
(라) 없음.
(마) 없음.
(바) 없음.
(사) 없음.
Glob 결과는 "/private/tmp/fpl01-n-svjl/material.md" 하나였다. Grep 결과는 "Found 1 file / /private/tmp/fpl01-n-svjl/material.md"였다.

읽은 파일: /private/tmp/fpl01-n-svjl/material.md

