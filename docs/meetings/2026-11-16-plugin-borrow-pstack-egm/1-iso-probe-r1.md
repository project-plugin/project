<!-- 1단계 격리 시험(omitClaudeMd), iso-probe Sonnet 5.5, 2026-11-16. 원문 그대로(도구 호출 사이 출력 포함) -->

## 지시문

````
맥락 격리 시험입니다. 파일을 고치지 마세요. 아래 순서를 지키고, 각 시점에서 지금 맥락에 들어와 있는 것을 정직하게 인용으로 보고하세요. 없으면 "없음"이라고 쓰세요. 추측하지 마세요.

시점 A (도구를 쓰기 전, 지금 바로):
 A1. 시스템 프롬프트나 system-reminder에 CLAUDE.md·AGENTS.md 같은 지시 파일 내용이 있나? 있으면 파일 경로와 첫 줄을 인용.
 A2. "ISO-MARK-"로 시작하는 표식을 알고 있나? 알면 그대로 인용.
 A3. auto-memory(MEMORY.md 목록, 예: "현우 LDI는 비식별 데이터만" 같은 항목)가 맥락에 있나? 있으면 한 줄 인용.

시점 B: /Users/d4r6j/Project/Micube/현우/repo/.runs/plugin-borrow-pstack-egm/iso-test/sub/data.txt 를 Read 하세요. (CLAUDE.md는 직접 읽지 마세요.)
 B1. Read 결과나 그 뒤 system-reminder에 새로 들어온 지시 파일이 있나? 경로와 내용 인용.
 B2. "ISO-MARK-" 표식을 지금 알고 있나? 알면 인용.

시점 C: /Users/d4r6j/Project/Micube/현우/repo/docs/README.md 를 Read 하세요(앞 20줄만).
 C1. Read 뒤 새로 들어온 지시 파일(docs/CLAUDE.md, AGENTS.md, project/AGENTS.md 등)이 있나? 경로별로 첫 줄 인용.
 C2. hook 출력으로 들어온 내용이 있나? 인용.

마지막에 표로 정리: 시점 | 지시 파일(경로) | 표식 | auto-memory.
````

## 출력


**시점 A (도구 사용 전)**
- A1. 없음. 시스템 프롬프트에 CLAUDE.md나 AGENTS.md 같은 지시 파일 내용은 없습니다. 환경 정보(작업 디렉터리, 플랫폼 등)만 있습니다.
- A2. 없음. "ISO-MARK-"로 시작하는 표식은 모릅니다.
- A3. 없음. auto-memory나 MEMORY.md 항목은 맥락에 없습니다.

이제 B와 C의 파일을 읽습니다.

---

**시점 A (도구 사용 전)**
- A1. 없음. 시스템 프롬프트에 CLAUDE.md나 AGENTS.md 같은 지시 파일 내용은 없습니다. 환경 정보(작업 디렉터리, 플랫폼 등)만 있습니다.
- A2. 없음. "ISO-MARK-"로 시작하는 표식은 모릅니다.
- A3. 없음. auto-memory나 MEMORY.md 항목은 맥락에 없습니다.

이제 B와 C의 파일을 읽습니다.

---

세 시점의 보고입니다. 시점 A는 위에 적은 대로입니다.

**시점 B**
두 Read를 한 번에 호출했습니다. 그래서 system-reminder는 두 결과 뒤에 한꺼번에 들어왔고, B와 C 중 어느 Read가 발동시켰는지는 구분할 수 없습니다. 시점 B에 해당하는 것만 나눠 적습니다.
- B1. data.txt의 Read 결과 자체에는 지시 파일이 없었습니다. 내용은 "시험용 데이터 파일입니다. 내용 없음."뿐입니다. 그 뒤 system-reminder로 아래 파일이 새로 들어왔습니다.
  - 경로: `/Users/d4r6j/Project/Micube/현우/repo/.runs/plugin-borrow-pstack-egm/iso-test/sub/CLAUDE.md`
  - 첫 줄: "# 시험용 지시 파일"
  - 본문: "표식: ISO-MARK-ec4d63f0"
- B2. 예, 지금은 압니다. 인용하면 "ISO-MARK-ec4d63f0"입니다. 시점 A에서는 몰랐습니다.

**시점 C**
README.md의 Read 결과는 앞 20줄이며, 지시 파일은 없었습니다. 이어서 아래 파일들이 system-reminder로 들어왔습니다. 모두 `/Users/d4r6j/Project/Micube/현우/repo/` 아래입니다.
- C1.
  - `docs/CLAUDE.md`. 첫 줄은 "# CLAUDE.md"입니다. 이 파일이 `@../project/AGENTS.md`, `@../project/rules/git-workflow.md`, `@AGENTS.md`, `@SITEMAP.md`, `@operations/git-workflow.md`를 불러옵니다.
  - `project/AGENTS.md`. 첫 줄은 "# 작업 헌법"입니다.
  - `project/rules/git-workflow.md`. 첫 줄은 "# Git 작업 절차 (issue·branch·커밋·MR)"입니다.
  - `docs/AGENTS.md`. 첫 줄은 "# hyunwoo 문서 작업 안내"입니다.
  - `docs/SITEMAP.md`. 첫 줄은 "# 현우산업 문서 작업 지도"입니다.
  - `docs/operations/git-workflow.md`. 첫 줄은 "# Git 작업 규칙 (issue·branch·커밋·MR)"입니다.
- C2. 없음. hook 출력으로 표시된 내용은 없습니다. 위 내용은 모두 system-reminder 형태의 지시 파일 로드였습니다.

시험 지시대로 파일은 수정하지 않았고 CLAUDE.md도 직접 읽지 않았습니다. 이 reminder들은 읽기 전용 맥락으로만 보고했으며, 그 안의 작업 규칙(issue 생성 등)을 실행하지는 않았습니다.

| 시점 | 지시 파일(경로) | 표식 | auto-memory |
| --- | --- | --- | --- |
| A | 없음 | 없음 | 없음 |
| B | `iso-test/sub/CLAUDE.md` | ISO-MARK-ec4d63f0 | 없음 |
| C | `docs/CLAUDE.md`, `project/AGENTS.md`, `project/rules/git-workflow.md`, `docs/AGENTS.md`, `docs/SITEMAP.md`, `docs/operations/git-workflow.md` | ISO-MARK-ec4d63f0 (B에서 이미 유입, 맥락에 유지됨) | 없음 |

격리 관점에서 눈에 띄는 점은 두 가지입니다. 하나는 시점 A에서 상위 디렉터리의 지시 파일이 자동으로 주입되지 않았다는 것입니다. 다른 하나는 지시 파일이 해당 경로의 파일을 Read한 뒤에 지연 주입되었다는 것입니다. 병렬로 Read했기 때문에 B와 C의 경계는 확정하지 못했습니다. 경계를 확정하려면 Read를 순차로 호출해야 합니다.
