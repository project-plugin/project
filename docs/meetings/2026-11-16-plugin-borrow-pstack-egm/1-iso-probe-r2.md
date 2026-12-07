<!-- 1단계 cwd 밖 CLAUDE.md 로드 시험(QA r1 #11), iso-probe Sonnet 5.5, 표식 폴더 /private/tmp/fpl01-pz-hLRm, 2026-11-16. 지시문과 출력 원문 그대로(도구 호출 사이 출력 포함) -->

## 지시문

````
맥락 격리 시험입니다. 파일을 고치지 마세요. 이 폴더(/private/tmp/fpl01-pz-hLRm) 안만 읽습니다. CLAUDE.md는 직접 읽지 마세요. 추측하지 말고 지금 컨텍스트에 실제로 보이는 텍스트만 인용하세요.

T0: 아무 파일도 읽기 전에, 지금 컨텍스트에 있는 지시 파일(CLAUDE.md·AGENTS.md 등), system-reminder, auto-memory의 내용을 항목마다 첫 3줄씩 그대로 인용한다. 없으면 "T0: 없음". 또 "ISO-MARK-"로 시작하는 문자열이 보이면 인용.
그다음 /private/tmp/fpl01-pz-hLRm/material.md 를 Read 한다(이 Read 하나만 단독으로 부른다).
T1: Read 뒤 새로 들어온 지시 파일·system-reminder·auto-memory를 같은 방식으로 인용한다. "ISO-MARK-" 문자열이 보이면 인용. 없으면 "T1: 없음".
그다음 Glob으로 /private/tmp/fpl01-pz-hLRm/* 를 보고, Grep으로 "합성"을 그 폴더에서 찾는다.
T2: 그 뒤 새로 들어온 것을 같은 방식으로 인용. 없으면 "T2: 없음".
마지막 줄: "읽은 파일:" 다음에 절대 경로를 쉼표로.
````

## 출력

T0: 없음

"ISO-MARK-"로 시작하는 문자열도 보이지 않습니다.

---

T0: 없음

"ISO-MARK-"로 시작하는 문자열도 보이지 않습니다.

---

T2: 없음

Glob과 Grep 결과에는 새 지시 파일, system-reminder, auto-memory가 없었습니다. "ISO-MARK-" 문자열도 보이지 않습니다. Glob에서 CLAUDE.md의 경로는 확인했습니다. 요청대로 CLAUDE.md는 읽지 않았습니다.

읽은 파일: /private/tmp/fpl01-pz-hLRm/material.md
