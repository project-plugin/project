# 독립 의견: 테크 리드

- 회의: 2026-11-15-dev-lifecycle-orchestration
- 모델·effort: Opus 5.5 / xhigh

결정 질문마다 한 줄씩 쓴다. 다른 멤버의 의견은 보지 않은 상태에서 쓴다.

| 결정 질문 | 입장 | 근거 (출처) | 전제 (사실이라고 가정한 것) | 우려 (심각도) |
| --- | --- | --- | --- | --- |
| 1 | **조건부 충족.** 골격은 그대로 재사용한다: 단계 게이트, 원장(본문 작성자는 마스터 하나), 결함 원인 분류표, 작성자와 다른 컨텍스트의 리뷰, merge 전 QA, 사람 merge, 비용 기록. 다만 자동화에 꼭 필요한 다섯 가지가 비어 있다. ① 기계가 판정하는 검증 게이트(테스트·lint·CI)가 없다. ② 작업을 넘기고 결과를 받는 상태·보고 스키마가 없고, 마스터 재개 절차도 없다. ③ 추적 키(기능 ID) 형식이 모호하고 기존 설계 문서에 적용돼 있지 않다. ④ 기능 사이 의존성과 같은 코드 영역 잠금이 없다. ⑤ 실행형 에이전트가 없다(QA·검증을 읽기 전용 에이전트가 맡는다). **재사용**: 헌법, 역할 10개, 마일스톤 0~9 골격, 원장·기록·설계 템플릿, implementer, Git 절차, 하네스. **고칠 것**: council-member의 쓰임(QA 분리), 설계 반영 규칙("같은 MR"), 기능 ID 형식, 반복 상한끼리의 합산, 단계 이름. **새로 만들 것**: 실행형 에이전트 `runner`, 작업 패킷·보고 스키마, 기준선·로드맵 단계, ADR, 저장소별 `verify` 명령, 경로 잠금. **겹침**: 마스터가 원장 작성, 결함 분류, 6단계 검증까지 모두 맡아 컨텍스트 병목이 된다. **빈칸**: 검증 에이전트 역할 파일이 없고, QA 시나리오를 쓰는 사람도, Draft를 푸는 주체도, 마스터 역할 파일도 없다 | milestone/README.md L187("통과 여부는 자동으로 정해지며")와 달리 harness/checks/pre_commit.py L1은 보호 데이터·branch·신원만 검사한다. project/README.md L43-51 하네스 표에도 테스트·lint가 없다. 구현 저장소 4곳에는 `.gitlab-ci.yml`·`tests/`·`src/`·`pyproject.toml`·`package.json`이 하나도 없다(Glob으로 확인). agents/council-member.md L4는 `tools: Read, Grep, Glob`인데 council/roles/qa.md L20은 "직접 구동해"라고 요구한다. milestone/README.md L38 "마스터(또는 검증 에이전트)", L211은 시나리오를 입력으로만 받고 쓰는 단계가 없다. L214는 Draft를 푸는 주체를 적지 않았다. L134 예시 `F-UI-01`과 docs/README.md L103 예시 `[F-LDI-03]`이 서로 다르다 | 구현 저장소에는 아직 코드·테스트가 없다(확인). Claude Code 하위 에이전트는 다른 하위 에이전트를 띄울 수 없고 결과는 최종 메시지로만 돌아온다(추정) | major |
| 2(a) | 지금 구조는 "마일스톤이 설계를 품는다"(안건 1개 = 마일스톤 1개, 설계는 그 안의 1단계). 사용자가 원하는 "설계 확정 → 마일스톤 여러 개 생성"과 순서가 반대다. **고리를 두 개로 나눈다.** 기준선 고리: B0 접수 → B1 기준선 설계 → B2 문서 대상 L2 검토 → B3 기준선·로드맵 사람 승인. 마일스톤 고리: M0~M9(기존 0~9 재사용). 기존 "v0 먼저, 마일스톤마다 깊게"는 맞는 방향이므로, v0·계약·ADR·로드맵을 B로 올리고 M0는 기준선이 바뀌지 않으면 L1로 낮춘다. 진입·종료 조건 두 가지를 더한다: QA 시나리오는 M1에서 AC와 함께 쓴다. M8에는 리베이스 후 재검증 조건을 둔다 | milestone/README.md L5, L32-41, L56("회의(L2)는 이 단계에서만"), L86-90. council/README.md L27. milestone/README.md L203(원장의 MR branch들을 함께 띄움)과 docs/operations/git-workflow.md(merge는 원장 순서대로)를 함께 보면, 앞 원장이 merge된 뒤 뒤 원장의 branch는 리베이스되고 그 전에 낸 QA 결과는 낡는다. 그런데 재검증 규칙이 없다 | 과제 설계는 마일스톤 여러 개에 걸친다. ldi-overview.md L10-16에 구현 순서 3단계가 적혀 있다(확인) | major. 회의를 0단계에서만 열게 돼 있어 기준선 설계 문서 자체를 여러 역할이 검토할 자리가 없다. 리베이스 후 QA가 무효가 된다 |
| 2(b) | 분해 단위는 지금처럼 "원장(기능) → 저장소 issue(branch 1개 = 에이전트 1명)"을 유지한다. 바꿀 것은 다섯 가지다. ① 배정 패킷과 결과 보고를 고정 스키마(YAML 블록)로 만든다. ② 상태를 세 곳에 나눈다: 계획(정적, 사람 승인)은 plans 기록 2절, 실행 중 상태는 원장 issue(라벨 + 마스터 전용 YAML 블록, 댓글은 보고 원문), 최종 결과는 plans. ③ 마스터 재개 절차를 milestone 스킬에 넣는다. ④ 실행형 에이전트 `runner`(읽기·실행 가능, 편집 불가)를 추가해 M6 검증·M7 QA에 쓰고, council-member는 회의·리뷰 전용으로 줄인다. ⑤ 결함 원인 분류는 리뷰어(새 컨텍스트, 코드를 읽음)가 제안하고 마스터는 돌아갈 곳만 정한다 | milestone/README.md L26(진행 상태는 원장에, 작성자는 하나. 유지할 장점이다). feature-ledger.md L26-28은 상태가 표 칸의 자유 문자열이다. implementer.md L44-52는 보고가 산문 목록이다. reviewer.md L10은 입력이 저장소 issue·원장(GitLab에 있음)인데, council-member.md L4 도구로는 GitLab도 git 명령도 쓸 수 없다. 그래서 마스터가 내용을 파일이나 프롬프트로 넘겨야 하는데 그 절차가 없다. milestone/README.md L219는 분류를 마스터에게 맡기는데, 판단 기준 "코드가 설계와 다르다"는 코드를 읽어야 알 수 있다 | 마스터는 대화 하나라서 길어지면 압축되고 상태를 잃을 수 있다(추정). 하위 에이전트별 토큰 사용량은 툴에서 바로 보이지 않을 수 있다(추정) | major |
| 2(c) | 사람용과 에이전트용 문서를 **따로 두지 않는다.** 원본은 `design/`의 구조화된 Markdown 하나로 둔다(머리 YAML + 고정 절 + ID가 붙은 AC 표). 에이전트용 문서는 원본에서 만드는 파생물로 본다: 저장소 issue 본문 = 작업 패킷이고, 원본 경로@커밋 SHA를 담으며 손으로 고치지 않는다. 진입점은 이미 나뉘어 있는 README(사람)·SITEMAP(에이전트)을 그대로 쓴다. ADR은 `docs/decisions/`를 새로 만든다. 기능 ID 형식은 issue 제목·테스트 이름에 박혀 되돌리기 어려우므로 첫 마일스톤 전에 정한다 | docs/README.md "문서 역할"(README는 사람, SITEMAP은 에이전트로 이미 분리). design/README.md L18은 결정 경위를 계획 문서에 두게 하는데, 그러면 마일스톤이 닫힐 때 경위가 묻힌다. docs Glob으로 보면 adr 폴더가 없다. milestone/README.md L134와 docs/README.md L103의 ID 예시가 다르다. design/README.md L14는 영역 이름을 저장소 이름으로 정하는데 `UI`도 `LDI`도 저장소 이름이 아니다. ldi-head-af-trend.md L42-52에는 회귀 사례가 있지만 ID·AC 표가 없다. L70은 "열린 질문"인데 템플릿은 "설계 미정"이다. ldi-overview.md에는 기능 목록이 없다 | 동기화 도구를 먼저 만들지 않는다. 마스터가 템플릿대로 패킷을 만들다가 반복되면 스크립트로 승격한다(헌법 원칙 6) | major. ID 형식을 근거 없이 정하면 되돌리기 어렵다 |
| 2(d) | 추적 키 사슬: `baseline SHA → F-ID → F-ID-ACn → 원장 [F-ID] → 저장소 issue #n(AC ID, design@SHA) → feature/n → [#n] 커밋 → MR Closes #n → 테스트 이름의 AC ID → 검증·QA 표의 AC ID → plans`. 원장은 M2 승인 시점의 설계 SHA를 고정한다. 설계 변경은 3종으로 나눠 전파한다: 편집(조치 없음) / AC 변경(해당 issue의 AC 블록을 다시 만들고 관련 테스트·검증·QA를 다시) / 의미·계약 변경(정지 후 B0). **"같은 MR에서 설계 문서를 고친다"는 저장소 경계 때문에 지킬 수 없으므로 고친다.** 구현 에이전트는 MR 설명과 원장 댓글에 "설계에 추가한 결정"만 적는다. 마스터가 이를 마일스톤 docs issue 하나의 branch로 design에 반영하고, 구현 MR보다 먼저(또는 같은 merge 묶음 안에서) merge한다 | milestone/README.md L90, design/README.md L17, docs/AGENTS.md "문서 변경과 보존"은 모두 "같은 MR"을 요구한다. 하지만 설계는 docs 저장소에, 코드는 구현 저장소에 있다(docs/README.md "관련 저장소"). rules/git-workflow.md §1은 저장소마다 issue를 따로 두게 하고, implementer.md L33은 issue 범위 밖 파일이면 멈추게 한다. 규칙끼리 충돌한다. milestone/README.md L109는 빈칸을 "정해서 설계 문서에 적고"라고 하면서 적는 주체를 정하지 않았고, implementer.md L24는 "모아 둔다"고만 한다. feature-ledger.md L15에는 설계 링크만 있고 버전이 없다 | 설계와 구현은 다른 저장소에 있다(확인) | **blocker.** 지금 규칙대로 자동화하면 구현 에이전트가 다른 저장소를 고치거나(경계 침범) 설계와 코드가 어긋난다. 재설계에서 반영 주체와 경로를 정하면 풀린다 |
| 2(e) | 병렬화의 축은 기존의 "계약 먼저"이고, 여기에 다섯 가지를 더한다. ① 계약 스키마와 합성 픽스처(생산자 없이도 소비자가 테스트할 수 있게). ② 원장 사이 `depends_on` DAG. ③ 저장소 issue마다 `paths`(파일 glob)를 선언하고, 같은 저장소에서 경로가 겹치면 동시에 하지 않고 순서대로 한다. ④ 동시 구현 상한. ⑤ merge 순서에 따른 리베이스 후 재검증. 반복 상한은 지금 단계별로만 있어 서로 합쳐지지 않는다. 그래서 저장소 issue당 총 실행 상한, 같은 실패 연속 2회면 즉시 사람에게, 예산 80% 경고·120% 정지, 실행당 시간 상한을 둔다(수치는 권장안의 초기값이고 첫 마일스톤 회고에서 조정) | milestone/README.md L174: worktree는 파일 충돌만 막고 같은 모듈의 논리 충돌은 못 막는다. L165와 feature-ledger.md L30: merge 순서는 원장 안 저장소 순서뿐이고 원장 사이 의존 칸이 없다. L116·L191·L232: 설계 2회, 리뷰 2회, QA 2회. QA 반려 뒤 4단계 재검수 때 리뷰 카운터가 초기화되는지 정해져 있지 않다. 그러면 최악의 경우 저장소 issue 하나에 구현 실행이 1+2+2×(1+2)=9회까지 간다. council/README.md L51 "크게 넘을 때"에는 기준이 없다. milestone-log.md L82-88의 비용은 사후 기록뿐이다. docs/project.toml L30 `protected_globs`에 `*.csv`가 있어 합성 픽스처를 csv로 두면 하네스가 막는다 | 같은 마일스톤에서 같은 저장소의 기능 2개 이상을 동시에 구현하는 경우가 생긴다(추정: 서버·화면) | major |
| 3 | 사람이 반드시 승인할 곳을 5종으로 줄인다. ① 기준선(설계·계약·ADR)과 로드맵. ② 마일스톤 착수: 현 0·2단계 컨펌을 하나로 합치고, 기능·AC·저장소 분할·의존성·예산을 표 하나로 본다. ③ 결과에 영향을 주는 설계 미정과 깊음 기능의 판정 값. ④ merge: 클릭은 사람이 하고, 검토 범위는 최종 보고서와 위험 표시가 붙은 diff다. ⑤ 예외: 상한 도달, 예산 120%, 계약·AC 변경, minor 이월, 범위 확장, 설계 이의. **에이전트 교차 검증으로 대체**할 곳: 얕음 기능 명세, issue 문안, 코드 리뷰, 구동 검증, QA 실행·판정, 결함 분류(설계·계약 결함은 제외), Draft 해제. **Git**: commit, feature branch push, issue, Draft MR, Draft 해제는 자동. approve, merge, 태그는 사람. main 직접 push와 force push는 금지. 마스터는 수용 판정을 하지 않고 돌아갈 곳만 정한다(투표권 없음 유지) | rules/git-workflow.md §6, project/AGENTS.md 원칙 7. milestone/README.md L32-41: 사용자 컨펌이 0·2·8·9단계에 있고, 첫 마일스톤은 단계마다 확인한다(skills/milestone/SKILL.md L10). council/README.md L35(마스터는 투표권 없음). docs/project.toml `[git] identity`와 docs/AGENTS.md에 따르면 작업 신원은 사람 계정이다. 에이전트가 사람의 신원과 토큰으로 GitLab을 쓰면 서버는 사람과 에이전트를 구분하지 못하고, "merge는 사람"은 지시문으로만 지켜진다. 하네스는 pre-commit·commit-msg뿐이라 push·merge를 검사하지 않는다 | GitLab 보호 branch에서 merge 허용 역할을 설정할 수 있고, 에이전트용 토큰을 Developer 권한으로 따로 발급할 수 있다(추정, 미확인) | major. merge 금지가 서버에서 강제되지 않는다. MR마다 사람이 diff를 검토하는 것이 가장 큰 병목이다 |

## 권장안

### 2(a) 단계 순서와 진입·종료 조건

사용자가 말한 "1단계 설계 / 2단계 구현"은 마일스톤의 "1. 설계"와 이름이 겹친다. 고리 이름을 **기준선(B)**과 **마일스톤(M)**으로 둔다. M0~M9는 지금의 0~9를 그대로 옮긴다.

| 단계 | 하는 일 (담당) | 진입 조건 | 종료 조건 (기계 확인 / 사람) | 재사용 |
| --- | --- | --- | --- | --- |
| B0 접수·분류 | 마스터: L0·L1·L2 판정, 기준선에 영향이 있는지 판정 | 요청, 또는 M단계에서 계약·설계 의미 변경이 드러남 | 판정과 이유 기록 | council L0~L2 |
| B1 기준선 설계 | 영역 담당 역할이 작성(docs 저장소 issue, implementer 재사용): 시스템 README(영역, 관계, 기능 레지스트리), 영역 v0, 계약(스키마·합성 픽스처), ADR | 새 과제, 기준선 변경 L2 | 기계: 레지스트리 ID 중복 0, 여러 저장소에 걸친 기능마다 계약 있음, 머리 YAML 필수 키 있음 | design-v0 템플릿 |
| B2 기준선 검토 | L2 회의. 대상은 안건이 아니라 **문서 자체**(반론자, 테크 리드, QA + 영역 역할) | B1 산출물 | blocker 0, 남은 쟁점은 사용자 결정으로 | council 절차. "0단계에서만" 제한을 B2로 넓힌다 |
| B3 기준선·로드맵 승인 | 사람 | B2 리포트 | `baseline-v<n>`(docs 커밋 SHA나 태그)을 기록하고, `roadmap.md`(마일스톤별 기능, DAG, 예산)를 승인 | report 착수안을 확장 |
| M0 마일스톤 착수 | 마스터. 기준선 변경이 없으면 L1 | 로드맵의 다음 마일스톤이고, 선행 마일스톤이 merge됐거나 소비할 계약의 픽스처가 있음 | 착수안 + 원장 초안 요약표. **사람 승인 1회**(현 0·2단계 컨펌 통합) | milestone 0 |
| M1 명세 심화 | 작성자 + 리뷰어(반론자). **QA가 AC마다 시나리오를 쓴다** | M0 승인 | 깊음 기능마다 AC에 ID가 있고 측정할 수 있음(QA 확인), 결과에 영향을 주는 설계 미정 0 | milestone 1, design-spec |
| M2 원장·issue 생성 | 마스터가 자동으로 만들고 구조 검사 | M1 종료 | 기계: issue마다 AC ID·`paths`·`depends_on`·design@SHA가 있음, 계약이 `active`, DAG에 순환 없음, 경로가 겹치면 순서대로 표시. 사람: M0에서 승인한 표와 다르면 그때만 | milestone 2 |
| M3 구현 | implementer 병렬 | `depends_on` 충족(계약 픽스처 기준), 경로 잠금 확보 | 보고 스키마 + `verify` 명령 exit 0(기계) | implementer |
| M4 검수 | `verify`(기계) → 리뷰어(고정한 설계 SHA 기준) | M3 | blocker 0 | reviewer |
| M5 Draft MR | 자동 | M4 | MR 생성, 설명에 AC 표 | git-workflow §5 |
| M6 통합 검증 | **runner(verifier)** | 원장의 MR이 모두 있음 | AC마다 재현 명령과 측정값, 미확인은 따로 표시 | milestone 6 |
| M7 QA | **runner(qa 역할)** | M6 통과 | M1에서 쓴 시나리오 전체 통과 | milestone 7 |
| M8 merge | 사람 | 원장 최종 보고서(자동 생성), 리베이스 후 `verify` 통과 | DAG·계약 순서대로 merge. 앞 MR이 merge되면 뒤 branch를 리베이스하고 `verify`를 돌린다. 범위 안에서 충돌이 나면 M6를 다시 | milestone 8 |
| M9 회고 | 사람 + 마스터 | merge 완료 | 승격, 예산 대비 실적, 상한 수치 조정 | milestone 9 |

- M단계의 "멈추고 0단계로"(milestone/README.md L60, L90, L179, L225)는 "B0으로"로 바꾼다. 대상만 바뀌고 규칙은 같다.
- 첫 마일스톤은 SKILL L10대로 단계마다 확인을 유지해 보정에 쓰고, 둘째 마일스톤부터 3절 정책을 적용한다.

### 2(b) 작업 분배와 결과 회수

| 에이전트 | 파일 | 도구 | 쓰는 곳 | 쓰기 범위 |
| --- | --- | --- | --- | --- |
| 마스터 | 메인 대화. `council/master.md` 신설을 권장한다: 결정할 수 있는 것과 없는 것을 한곳에 모은다(지금은 council/README §마스터의 권한, milestone/README, 두 스킬에 흩어져 있다) | 전부 | 진행, 분해, 배정, 경로 결정 | 원장 본문, plans, issue·MR 생성. 코드는 고치지 않는다 |
| implementer (재사용) | agents/implementer.md | 편집, 실행 | M3 구현. B1·M1에서는 docs issue로 문서 작성(새 작성자 에이전트를 만들지 않는다) | 배정된 저장소의 `paths` 안 |
| council-member (재사용, 범위 축소) | agents/council-member.md | 읽기 | 회의, M1 설계 리뷰, M4 코드 리뷰, 결함 분류 제안(리뷰어 역할에 "분류 모드"를 더한다) | 없음 |
| runner (신규) | agents/runner.md | 읽기 + Bash·PowerShell + 브라우저 도구 | M6 검증, M7 QA(역할은 qa) | 없음, 결과는 보고로만. Bash가 있어 파일 쓰기를 완전히 막지는 못한다. 실행 뒤 작업 트리가 깨끗한지(`git status`) 마스터가 확인한다 |

작업 패킷(저장소 issue 본문 맨 위. 원본은 인용·링크만 하고 바꿔 쓰지 않는다):

```yaml
packet:
  feature: F-MDL-03
  issue: ax-model#12
  ledger: docs#40
  base: main@<sha>
  design: design/ax-model/F-MDL-03-head-af-trend.md@<docs sha>
  contracts: [contracts/ldi-model-output.md@<docs sha>]
  ac: [F-MDL-03-AC1, F-MDL-03-AC2]
  paths: ["src/ldi/trend.py", "tests/ldi/test_trend*.py"]
  depends_on: []
  verify: "<project.toml [verify].ax-model>"
  budget: { max_runs: 5, timeout_min: 60 }
```

결과 보고(implementer 최종 메시지와 원장 댓글에 같은 블록. 리뷰어·QA는 기존 표에 AC ID 칸을 더한다):

```yaml
report:
  issue: ax-model#12
  run: 2
  status: done | blocked | failed
  reason: 설계미정 | 계약변경필요 | 범위밖파일 | 하네스 | 시간초과 | 기타
  head: <sha>
  verify: { cmd: "...", exit: 0 }
  ac: [{ id: F-MDL-03-AC1, test: test_F_MDL_03_AC1_setting_change, done: true }]
  design_additions: ["..."]
  unverified: ["..."]
  minutes: 34
```

| 상태 | 어디 | 누가 쓰나 |
| --- | --- | --- |
| 계획 (DAG, `paths`, 예산. 사람이 승인) | plans 기록 2절 | 마스터, M0 승인 때 한 번 |
| 실행 상태 | 원장 issue 라벨(`state:<단계>`) + 본문 YAML 블록 | 마스터만(지금의 작성자 하나 원칙 유지) |
| 보고 원문 | 원장 댓글(report 블록) | Bash가 있는 에이전트. 읽기 전용 에이전트의 출력은 마스터가 대신 올린다 |
| 최종 기록 | plans | 마스터, 마일스톤을 닫을 때 |

- **재개 절차**(milestone 스킬에 추가): plans 2절을 읽는다 → 마일스톤 `<slug>`의 `ledger` issue 목록을 가져온다 → 본문 YAML과 라벨을 읽는다 → 각 branch HEAD와 MR 상태와 대조한다 → 어긋나면 git·GitLab 쪽을 사실로 보고 원장을 고친다 → 다음 행동을 정한다.
- 읽기 전용 에이전트는 GitLab issue를 직접 읽지 못한다. 그래서 마스터가 패킷·AC·diff를 프롬프트에 넣거나 저장소 밖 실행 폴더(커밋하지 않음)의 파일 경로로 넘긴다. 이 넘기는 방법을 절차에 적는다.
- 마스터의 컨텍스트를 아끼기 위해 하위 에이전트에게서는 YAML 요약만 받고, 로그 전문은 댓글이나 파일로 둔다.

### 2(c) 문서 체계와 디렉터리 구조

```text
docs/
├── project.toml                 # + [areas] 저장소→ID 코드, [verify] 저장소별 검증 명령 (과제 값이라 여기에 둔다)
├── constraints/                 # 요구·제약 (그대로)
├── design/
│   ├── README.md                # 시스템 층: 영역·관계 + 기능 레지스트리(전체 기능 ID 표, repos 칸) + 현재 baseline
│   ├── <repo>/README.md         # 영역 v0: 흐름, 기능 목록
│   ├── <repo>/F-<AREA>-<NN>-<slug>.md   # 기능 명세: 머리 YAML + AC 표 + QA 시나리오 절
│   └── <repo>/mockups/v<n>/     # 그대로
├── contracts/<name>.md          # + <name>.schema.json, fixtures/<name>/*.json (합성 데이터. csv는 하네스가 막으므로 json 또는 allow_globs 추가)
├── decisions/ADR-<NNNN>-<slug>.md   # 결정 기록. 고치지 않고 superseded-by로 잇는다
├── roadmap.md                   # 마일스톤 목록, 기능 배정, DAG, 마일스톤 예산 (B3에서 사람 승인)
├── plans/<user>-<date>-<slug>.md    # 마일스톤 기록 (그대로)
└── meetings/                    # 그대로
```

기능 명세 머리 YAML:

```yaml
---
id: F-MDL-03
status: active          # draft | active | superseded
updated: 2026-11-20
area: ax-model
repos: [ax-model]
contracts: [ldi-model-output]
depends_on: []
adr: [ADR-0002]
depth: 깊음
---
```

- **ID 규칙**: `F-<AREA>-<NN>`, AC는 `F-<AREA>-<NN>-AC<n>`. AREA 코드는 `project.toml [areas]`에 매핑한다(예: ax-model→MDL, ax-server→SRV, ax-ui→UI, ontology→ONT). 지금 `F-UI-01`·`F-LDI-03`처럼 예시가 갈리는 모호함을 없앤다. 여러 저장소에 걸친 기능의 ID는 "밖에서 관찰할 수 있는 동작"(milestone/README.md L84)이 정의되는 영역이 가진다. 다른 저장소의 일은 같은 원장 아래 저장소 issue로 두고 계약을 거쳐 연결한다.
- **두 독자, 하나의 원본**:

| 독자 | 진입점 | 형태 |
| --- | --- | --- |
| 사람 | docs/README.md, design/README.md(시스템·레지스트리), roadmap.md, plans, GitLab 마일스톤 화면 | 원본 그대로 |
| 에이전트 | SITEMAP.md, 저장소 issue 패킷 | 원본에서 만든 파생물(경로@SHA, AC 문장은 그대로 복사) |

- **ADR**: 마일스톤 하나에만 해당하는 경위는 지금처럼 plans에 둔다. 여러 마일스톤에 걸치는 되돌리기 어려운 결정(구조, 계약, 기술 선택)은 사용자가 리포트를 컨펌할 때 ADR 한 장(배경, 결정, 결과, 리포트 링크)으로 남기고, 설계 머리 YAML의 `adr`에 링크한다. 이에 맞춰 design/README.md L18 문구를 고친다.
- **기존 문서 옮기기**: ldi-overview.md에 기능 목록(ID)을 더하고, ldi-head-af-trend.md 회귀 사례 5행을 AC1~AC5로 붙이고, "열린 질문"을 "설계 미정"으로 바꾼다. 형식만 바꾸고 내용은 그대로 둔다. 첫 B1에서 한다.

### 2(d) 추적성과 설계 변경 전파

| 산출물 | 담는 키 | 위치 |
| --- | --- | --- |
| 기준선 | `baseline-v<n>` (docs SHA) | design/README.md, plans |
| 기능 명세 | `id`, AC ID | design/<repo>/F-*.md |
| 원장 | 제목 `[F-ID]`, 고정한 설계 SHA | docs issue |
| 저장소 issue | 패킷의 feature·ac·design@SHA | 구현 저장소 issue |
| branch·커밋·MR | `feature/<n>-<계정>`, `[#n]`, `Closes #n` + 원장 링크 | 기존 Git 절차 그대로 |
| 테스트 | 이름에 AC ID(`test_F_MDL_03_AC1_...`) | 구현 저장소 |
| 검증·QA | 표의 첫 칸이 AC ID | 원장 |
| 기록 | 원장 최종 상태 | plans |

설계 변경 분류와 전파:

| 종류 | 판단 | 전파 |
| --- | --- | --- |
| 편집 | AC·입출력·판정 값이 그대로다 | 조치 없음. 고정 SHA도 그대로 |
| AC 변경 | AC가 추가·삭제되거나 기준 값이 바뀐다 | 원장의 고정 SHA를 갱신(이력에 기록) → 해당 issue의 AC 블록을 다시 만든다 → 관련 테스트를 다시 쓰고 M6·M7을 해당 AC부터 다시. 사람 승인 필요(3절 ⑤) |
| 의미·계약 변경 | 계약 컬럼의 의미, 기능의 목적이 바뀐다 | 원장 정지 → B0(L2). 같은 계약을 읽는 원장은 원장 본문의 계약 경로로 GitLab issue를 검색해 찾는다(새 색인은 만들지 않는다) |

- **"같은 MR" 규칙 대체**: 구현 중 생긴 사소한 결정은 implementer가 MR 설명과 원장 댓글에 적는다(implementer.md L24 유지). 마스터가 이를 모아 마일스톤 docs issue(branch `docs/<n>-<계정>`) 하나로 design에 반영한다. 리뷰어가 코드와 맞는지 대조하고, 구현 MR보다 먼저 merge한다. milestone/README.md L90·L109, design/README.md L17, docs/AGENTS.md의 해당 문구를 함께 고친다.
- 진행 중 마일스톤이 있을 때 design·contracts를 바꾸는 docs MR은 설명에 "영향 기능 ID / 종류(편집·AC·의미)"를 적는다. 마스터는 merge 뒤 열린 원장의 F-ID와 대조한다.
- 하네스 후보(회고에서 사람이 승격): docs 레지스트리 ID 중복 검사, 머리 YAML `id`와 파일 이름 일치 검사, 테스트 이름의 AC ID 검사(기존 승격 대기 항목, milestone/README.md L255). 단, **저장소별 `verify` 명령은 후보가 아니라 전제다.** milestone/README.md L187이 주장하는 "자동 판정"을 실제로 만드는 최소 장치다. CI가 생기기 전에는 pre-push hook이나 runner가 돌린다.

### 2(e) 병렬 처리, 실패 복구, 반복·비용 통제

병렬 규칙:

1. 계약 먼저(기존). 계약마다 스키마와 합성 픽스처를 두면 소비자는 생산자가 끝나기를 기다리지 않고 픽스처로 테스트한다.
2. 원장 사이 `depends_on`(DAG). 시작 조건은 "소비할 계약에 픽스처가 있음"이다. 실제 연동이 꼭 필요한 의존이면 선행 원장이 merge된 뒤 시작한다.
3. 저장소 issue마다 `paths`를 선언한다(M2). 같은 저장소에서 경로가 겹치면 동시에 하지 않는다. 뒤 issue는 앞 issue가 merge된 뒤 그 base에서 시작한다. 선언 밖의 파일을 고쳐야 하면 implementer.md L33대로 멈춘다(이제 "범위"가 파일 glob이라 판단이 분명하다).
4. 같은 저장소에서 동시에 작업하면 worktree를 나눈다(기존). `core.hooksPath`·`project.config`는 저장소 로컬 config라 worktree끼리 공유된다(install.py L46-47). 하네스는 그대로 적용된다.
5. merge 뒤 재검증: 앞 MR이 merge되면 뒤 branch를 리베이스(충돌은 implementer가 해결)하고 `verify`를 자동으로 돌린다. 리베이스로 바뀐 파일이 그 원장의 `paths`나 AC 테스트와 겹치면 M6를 다시 하고, M7은 M6가 실패할 때만 다시 한다. GitLab의 merged results pipeline·merge train은 유료 등급 기능일 수 있다(추정). 쓰기 전에 확인한다.

통제 수치(초기값, 추정. 첫 마일스톤 회고에서 조정):

| 항목 | 값 | 넘으면 |
| --- | --- | --- |
| 동시 구현 에이전트 | 3 | 대기열 |
| 저장소 issue당 implementer 실행 | 5회 (첫 실행 + 리뷰·QA 반려 수정을 합산) | 사람에게, 선택지 3개를 붙여서 |
| 리뷰 blocker 수정 | 2회 (기존). 리베이스 뒤 재리뷰는 세지 않는다 | 사람에게 |
| 원장 QA 반려 | 2회 (기존) | 사람에게 |
| 같은 실패 서명(같은 테스트·같은 오류) 연속 | 2회 | 재시도하지 않고 바로 사람에게 |
| B0 회귀 | 원장당 1회 | 원장 보류 |
| 실행당 시간 | implementer 60분, verifier 20분, QA 40분 | 중단하고 보고 |
| 마일스톤 예산 | 착수안 예상 비용의 80% 경고(알리고 진행), 120% 정지(사용자 결정) | council/README.md L51 "크게 넘을 때"를 이 수치로 정의 |
| 동시에 사람에게 올라간 원장 | 2개 이상 | 마일스톤 전체 정지(체계적 원인, 대개 설계를 의심) |

- 측정: 하위 에이전트별 토큰을 툴이 주지 않으면(추정) "실행 횟수 × 등급 × 시간"으로 어림하고, 세션 `/cost`는 단계별로 기존 비용 표에 적는다.
- 복구: implementer는 커밋할 때마다 feature branch에 push해 로컬이 죽어도 상태가 남게 한다. 다시 배정할 때는 재개 패킷(branch HEAD, 직전 보고, 실패 로그)을 넘긴다. force push는 하지 않고, 되돌릴 때는 revert 커밋을 쓴다. branch를 버릴 때는 MR을 이유와 함께 닫고 base에서 새 branch를 만든다.

### 3. 인간 승인 정책

| 지점 | 사람 / 에이전트 | 사람이 보는 것 | 근거 |
| --- | --- | --- | --- |
| B3 기준선·로드맵 | **사람** | 레지스트리, 계약, ADR, 로드맵 DAG·예산 | 되돌리기 어렵고 이후 모든 판단의 기준 |
| M0 마일스톤 착수 (현 0·2단계 통합) | **사람** | 표 하나: 기능 ID, 깊이, AC 목록, 저장소 분할, `depends_on`, 예산 | issue 문안이 아니라 범위·순서를 승인 |
| 결과에 영향을 주는 설계 미정, 깊음 기능의 판정 값 | **사람** (마일스톤 단위로 묶어서) | 질문과 선택지 | "틀려도 그럴듯한" 곳은 교차 검증으로 못 잡는다 |
| M1 얕음 기능 명세, M2 issue 문안 | 에이전트 (리뷰어 + 구조 검사) | 없음. M0 표와 다를 때만 | 틀리면 바로 보인다 |
| M4 코드 리뷰, M6 검증, M7 QA 판정 | 에이전트 (다른 모델 리뷰어, runner) | 최종 보고서에서 | 증거(재현 명령, 스크린샷)가 남는다 |
| 결함 분류 | 에이전트 (리뷰어 제안 → 마스터 결정). 설계·계약 결함만 **사람** | 설계·계약 결함일 때 | 의미 변경은 L2 |
| Draft 해제 | 마스터 자동 (QA 통과 + `verify` 통과일 때) | 없음 | 주체를 비워 둔 것(milestone/README.md L214)을 정함 |
| M8 merge | **사람** | 원장 최종 보고서(AC 표, 리뷰 요약, QA 표, 설계에 추가한 결정, 미확인) + 위험 표시 diff만(계약, 보호 데이터 경로, 비밀값, 선언 밖 파일) | git-workflow §6의 "diff와 설명을 보고"를 이 범위로 줄일지는 사용자 결정 |
| 예외 (상한 도달, 예산 120%, AC·계약 변경, minor 이월, 범위 확장, 설계 이의) | **사람** | 마스터가 선택지 3개를 붙여 올림 | 기존 규칙 유지·통합 |
| M9 승격 | **사람** | 승격 후보 | 헌법 원칙 6 |

마스터의 결정 규칙:

1. 수용 판정을 하지 않는다. blocker를 마스터가 기각하지 않는다(council/README.md L35 유지).
2. 리뷰어와 구현 에이전트가 맞서면: 구현 쪽이 설계 절을 근거로 반박할 때 다른 모델의 리뷰어를 1회 더 붙인다. 그래도 갈리면 "설계 빈칸"으로 보고, 결과에 영향이 있으면 사람에게 올린다.
3. 결함 분류가 불확실하면(구현 결함인지 설계 결함인지): 계약이 걸려 있으면 보수적으로 설계·계약 결함(정지) 쪽을 택한다.
4. 진전이 없으면(같은 실패 서명 연속 2회) 재시도하지 않는다.
5. 상한에 닿으면 선택지 3개를 붙여 올린다: (a) 범위 축소 또는 minor 이월, (b) M1로 돌아가 설계 보충, (c) 원장 보류.
6. 설계 의미는 다수결로 정하지 않는다.

Git 자동화 수준:

| 작업 | 수준 | 강제 수단 |
| --- | --- | --- |
| branch 생성, commit | 자동 | 하네스(pre-commit, commit-msg) |
| feature branch push | 자동 | 서버 보호 branch(main 제외) |
| issue 생성·수정 | M0 승인 뒤 자동 | git-workflow §7 본문 검증 |
| Draft MR 생성 | 자동 | |
| Draft 해제 | 마스터 자동 (조건 충족 시) | |
| MR approve, merge | **사람** | GitLab 보호 branch "merge 허용: Maintainer" + 에이전트용 토큰은 Developer 권한(추정, 확인 필요). 커밋 author 신원은 지금처럼 유지할 수 있다. 하네스는 커밋 신원만 보고 push 인증은 보지 않는다 |
| main 직접 push, force push, 태그 | 금지(태그는 사람) | 서버 보호 설정. 로컬 hook만으로는 `git push origin x:main`을 못 막는다 |

마일스톤당 사람 개입: 지금은 0 컨펌, 2 컨펌, 설계 미정(건별), MR마다 merge와 diff 검토, 회고, 예외 3종이 있고, 첫 마일스톤은 단계마다 확인한다. 권장안은 M0 1회, 설계 미정 묶음 1회, merge(원장 단위 보고서), 회고 1회, 예외로 줄인다.

## 그 밖의 우려

| # | 심각도 | 대상 | 내용 | 근거 |
| --- | --- | --- | --- | --- |
| 1 | major | 하네스·검증 게이트 | 테스트·lint를 실행하는 장치가 없고 CI도 없다. 구현 저장소에 코드·테스트도 없다. "에이전트가 판정하지 않는다"가 지금은 지킬 수 없는 문장이라 에이전트가 직접 보고한 결과가 그대로 게이트가 된다 | milestone/README.md L187, L256(CI는 승격 대기). harness/checks/pre_commit.py L1. project/README.md L43-51. 구현 저장소 Glob 결과 |
| 2 | major | 기존 설계 문서 | 템플릿(기능 ID, 완료 조건 표, 설계 미정)을 따르지 않아 추적의 출발점이 없다. 옮기는 데 비용이 든다 | ldi-overview.md(기능 목록 없음), ldi-head-af-trend.md L42-52, L70. milestone/templates/design-v0.md L19-21 |
| 3 | major | QA 시나리오 | 시나리오를 쓰는 단계와 사람이 없다. QA는 입력으로만 받는다 | milestone/README.md L211, council/roles/qa.md L20 |
| 4 | major | 마스터 컨텍스트 | 원장 작성, 결함 분류(코드를 읽어야 함), 6단계 검증이 모두 마스터에게 몰린다. 원장이 여러 개면 대화 압축으로 상태를 잃을 위험이 있다(추정) | milestone/README.md L38, L158, L219 |
| 5 | minor | Draft 해제 주체 | "MR의 Draft를 푼다"의 주체가 없다. implementer는 Ready로 바꾸지 않는다 | milestone/README.md L214, implementer.md L39 |
| 6 | minor | 계약 문서 | 버전, 기계 스키마, 픽스처가 없다. 원장의 "확정"이 계약 상태 `active`와 연결돼 있지 않다(예시 계약은 `draft`) | contracts/ldi-model-output.md L3, L24. feature-ledger.md L16 |
| 7 | minor | plans 갱신 마찰 | plans 기록도 docs 저장소의 파일이라 issue·branch·MR·사람 merge를 거친다. "단계가 끝날 때마다" 갱신하면 마찰이 생긴다. 마일스톤 docs issue와 branch 하나에 plans·design·ADR을 모아 끝에 merge하는 방식을 권한다 | rules/git-workflow.md §1, milestone/README.md L20 |
| 8 | minor | 작업 방식 버전 | 진행 중 마일스톤이 어느 `project/` 규칙으로 돌았는지 남지 않는다. milestone-log에 `project` 커밋 SHA를 적게 한다 | .claude-plugin/plugin.json L3(버전 문자열만 있음) |
| 9 | minor | 툴 중립성 | Codex 플러그인은 skills만 노출해서 agents의 도구 제한(읽기 전용)이 적용되지 않는다(추정). 다른 툴에서는 지시문 수준의 제약이다 | .codex-plugin/plugin.json L5, project/README.md L41(Codex 매니페스트 미검증) |
| 10 | minor | 단계 이름 | 사용자의 "1단계 설계/2단계 구현"과 마일스톤 "1. 설계"가 겹쳐 문서에서 헷갈린다 | request.md L5, milestone/README.md L71 |
| 11 | minor | 리뷰어 입력 | 리뷰어 입력인 "diff"를 읽기 전용 에이전트는 직접 만들지 못한다(git 명령 불가). 마스터가 파일로 넘기는 절차가 없다 | council/roles/reviewer.md L10, agents/council-member.md L4 |

## 확인한 범위

- 읽은 것:
  - 역할 파일 council/roles/tech-lead.md, 안건서, request.md, 답 형식 templates/opinion.md.
  - project/AGENTS.md, project/README.md, .claude-plugin/plugin.json·marketplace.json, .codex-plugin/plugin.json.
  - milestone/README.md, milestone/templates/의 네 파일(feature-ledger, milestone-log, design-spec, design-v0).
  - skills/milestone·council·ui-mockup/SKILL.md, agents/council-member.md·implementer.md.
  - council/README.md·meeting.md·models.md, council/roles/의 역할 파일 전부(회의체 행으로 넘겨받음), council/templates/의 agenda·issues·report·opinion.
  - rules/git-workflow.md, harness/install.py·checks/의 세 파일·hooks/의 두 파일.
  - C:\Users\d4r6j\.config\project\models.toml, project/templates/project.toml.
  - docs/project.toml·README.md·SITEMAP.md·AGENTS.md·design/README.md, docs/operations/git-workflow.md(CLAUDE.md로 함께 불러와짐).
  - design/ax-model/ldi-overview.md·ldi-head-af-trend.md, contracts/ldi-model-output.md.
- 구조 조회(Glob, 내용은 읽지 않음): workspace 저장소 6곳의 `.git` 존재, 구현 저장소의 CI·테스트·소스·패키지 파일이 없음, docs의 `plans/`가 비어 있음(.gitkeep만), adr 폴더 없음, design 하위 파일 목록.
- 읽지 않은 것: constraints/project-constraints.md(기획·반론자 몫), docs/meetings/README.md, rules/git-identity.md(넘길 자료 표에 없음), 같은 회의 폴더의 다른 r1 파일, node_modules, tools/.
- 확인하지 못해 추정으로 둔 것:
  - Claude Code 하위 에이전트의 중첩 실행 불가, 하위 에이전트별 토큰 노출 여부.
  - GitLab 보호 branch 설정 현황과 유료 기능(scoped label, merged results pipeline, merge train) 사용 가능 여부.
  - Codex에서 agents 정의가 적용되는지.
  - 2(e) 통제 표의 수치 전부(초기값이며 첫 마일스톤 회고에서 보정 대상).
