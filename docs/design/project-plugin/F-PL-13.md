# F-PL-13 품질 축, 제품 뼈대, UX

- 상태: `draft` (r4: 1단계 r3 지적 반영)
- 작성: 2026-11-21, kimsj (작성자: 1단계 작성자, 테크 리드 관점) / 리뷰:
- 깊이: 깊음
- 개념: K6(품질 축), K2(설계: 구조 절·화면 설계)
- 영역 설계: [project Plugin 설계](README.md), 확정 구조 [structure.md](structure.md) K6·5절
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청
- 읽는 계약: 없음. 읽는 입력: `[design] system` 디자인 시스템 폴더, 원본 디자인 시스템 문서(링크+SHA만)
- 변경 예상 지점: CP-16, CP-18(새)
- ADR: [ADR-012](../../adr/ADR-012-project-plugin-structure.md)
- 근거: [0단계 요약](../../meetings/2026-11-21-plugin-architecture/0-summary.md) 결정 8~11·16, 사용자 결정 1 "시안 한 묶음으로 해 봄"·2026-11-21(호출 조건, 컨텍스트마다), 요청서 R6·R7·R9·R10, project#34-8

## 1. 목적

설계자·리뷰어·QA가 품질을 축별로 "무엇으로 쟀나 / 못 쟀나"로 말한다(수단 없으면 `미측정`, 통과 아님, I2). 제품은 영역 설계 구조 절 위에서 바뀌고, 벗어나면 ADR이 먼저다. 시안은 사용자·과업에서 출발해 과업 워크스루를 거쳐 사람에게 간다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 출력 | 품질 축 표 | 축 / 잴 수단 / 주체 / 단계 / 통과 기준 / 한계 | `rules/quality-axes.md`(K6 원본, 2,000자 이하) |
| 출력 | 영역 v0 구조 절 | 계층·경계·의존 방향 | `milestone/templates/design-v0.md` |
| 출력 | 디자이너 관점 역할 | 역할 파일 + 호출 조건 + 첫 줄 `함께 읽음:` | `council/roles/designer.md` |
| 출력 | UX 원칙 기준서 | 질문 목록 표 | `rules/ux-principles.md` |
| 출력 | 개정 `ui-mockup` | 6단계 순서, 장면 표 | `skills/ui-mockup/SKILL.md`, 시안 틀 README |
| 출력 | 시험 시안 한 묶음 | `mockups/v5/` | docs `design/project-flow/mockups/v5/` |

### 새 수단 3문

| 수단 | ① 붙는 I·K | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| 품질 축 표 | K6, I2 | 아니오(흩어짐). engineering-principles 절이면 5,599자를 다 읽음 | 흩어진 문장은 축 이름 링크로 |
| v0 구조 절 | K2, I1 | CP 표(바뀔 것만, 뼈대 없음) | 없음 — 템플릿 절 하나 |
| 디자이너 관점 | K6, I3 | FE 역할(작성=검토가 됨) | `frontend.md` 화면 문장 |
| UX 원칙 기준서 | K6, I1 | `ui-mockup` 점검 7항목 | 그 7항목(스킬에서 지움) |
| 장면 ID | K2, I1 | 화면 ID(장면·상태 구분 없음) | 없음 — 시안 README 표 칸 |

## 3. 동작

### 3.1 품질 축 표

| 축 | 잴 수단 | 주체 | 단계 | 통과 기준 | 한계 |
| --- | --- | --- | --- | --- | --- |
| 기능 적합성 | AC 표, AC ID 검사, 구동 측정, QA 시나리오 | 실행자·QA | 4·6·7 | AC 행 전부 `통과` | AC에 없는 동작은 안 잼 |
| 사용성 | 과업 워크스루, 구동 화면 ↔ 시안 장면 대조(7), UX 기준서 점검 | 디자이너 관점·QA | 시안 때·7 | 워크스루 막힘 0 또는 사람이 받은 막힘, 장면 불일치 0 | 실사용자 시험 아님. **화면 없는 마일스톤은 꺼짐(`해당 없음`)** |
| 유지보수성 | 복잡도 상한(`verify`), 구조 절 대조, 4단계 구조 major | 실행자·리뷰어 | 1·4 | `verify` exit 0, 구조 major 0 | 구조 자동 검사는 구현 저장소에 규칙이 있을 때만 |
| 신뢰성 | — | — | — | `미측정` | 자리만 |
| 성능 | — | — | — | `미측정` | 자리만 |
| 보안 | 자격 증명·비밀값 변경이면 인프라 관점 리뷰어 + 실패 경로 실측(값이 비거나 틀릴 때 멈추는지 명령으로). 규칙은 `1-design.md`·`3-5-build.md` 리뷰어 고르기 한 줄씩(이 행은 링크) | 인프라 관점·실행자 | 1·6 | 실패 경로 AC `통과` | 그 밖의 보안은 `미측정` |

- 축 표(`rules/quality-axes.md`)가 원본이다. engineering-principles·역할·스킬은 축 이름과 그 파일 링크로만 가리킨다(I1). 1 작성·3·4·5·6·7 마스터 목록과 디자이너 컨텍스트가 읽는다([structure.md](structure.md) 10절).
- 명세 AC 표에 축 이름을 적는 칸은 두지 않는다(분량). 축별 통과는 7단계 기록에 한 줄씩.

### 3.2 제품 뼈대

- 영역 v0 템플릿에 `구조` 절: 계층, 모듈 경계, 의존 방향(허용 방향 한 줄씩). 확장 지점은 CP에 근거가 있을 때만.
- 구조 절을 벗어나는 변경은 ADR을 먼저 쓴다. 1단계 major "구조 절 이탈인데 ADR 없음"은 `1-design.md` `## 작성자와 리뷰어`에 한 줄.
- 4단계 코드 리뷰 major에 "경계 넘는 의존·구조 절 이탈"(engineering-principles 6절).
- 구조 자동 검사(금지 의존·순환)는 복잡도 상한과 같은 틀: 규칙 파일은 구현 저장소, `verify`가 돈다. Plugin에는 자리(5절 문장, `project.toml` 견본 주석)만 두고 검사 코드를 두지 않는다(I6).

### 3.3 디자이너 관점 역할

- 호출 조건: **시안을 만들거나 고칠 때.** 단계와 무관하고, 시안 일이 없으면 부르지 않는다.
- 마스터가 하위 에이전트로 부른다. 디자이너 컨텍스트 = `designer.md` + 첫 줄 `함께 읽음:`(`common.md`, `rules/ux-principles.md`, `rules/quality-axes.md`, `skills/ui-mockup/SKILL.md`). `common.md`·`ux-principles.md`·`ui-mockup`은 마스터 목록에 넣지 않는다(`quality-axes.md`는 마스터 목록에도 있음, [structure.md](structure.md) 10절, 상한은 격리 규칙 사본 상한).
- 가는 길: 1단계는 `1-design.md` 화면 설계 절, 2~7(6단계 시험 시안 등)은 run 스킬이 `designer.md` 호출 조건을 링크한다(F-PL-12 3.1).
- 맡는 것: 사용자·과업 정의, 흐름, 시안(`ui-mockup`), 과업 워크스루, UX 기준서 점검. 워크스루는 시안을 만든 하위 에이전트와 다른 하위 에이전트가 한다(I3).
- FE와 나눔: FE는 계약·상태 표현·구현 가능성·컴포넌트 구조. `frontend.md`의 "별도 디자이너 역할이 생기기 전까지 UX/UI도 맡는다"는 지운다.

### 3.4 ui-mockup 순서

사용자·과업 → 흐름 → 화면 정의 → 시안 → 과업 워크스루 → 사람 확인.

- 순서의 원본은 스킬 하나. `1-design.md` 화면 설계 절은 디자이너 호출(`designer.md`)과 스킬 링크만 두고 순서를 옮겨 적지 않는다(기존 시안 연결 문단은 남김).
- 장면 ID `S-<세 자리>`: 시안 README 장면 표가 원본. AC 기준 칸과 QA 시나리오가 같은 ID를 쓴다.
- 시안 README 절의 원본은 `templates/mockup/README.md` 하나. `templates/design-systems/moduops/mockup/README.md`(새로 둠)는 그 파일 링크 한 줄만(I1).
- 시안 README 필수 절: 사용자·과업, 흐름, 화면 정의 링크, 장면 표(장면 ID·과업·화면 상태·값 출처), 과업 워크스루 표(과업·장면 경로·막힌 곳·결과), 설계 미정.
- 시안 값은 합성 값: 현실적 분포·길이(긴 이름, 빈 값, 많은 행), 고객 원본 값 금지. README `값 출처: 합성`과 생성 규칙 한 줄.
- 7단계: 구동 화면을 같은 장면 ID로 캡처해 시안 장면과 대조한다. 다르면 결함 또는 `설계 미정`.

### 3.5 UX 원칙 기준서

- 우리 말로 쓴 질문 목록. 항목마다 ID(`UX-<n>`), 질문, 대응 장면, 점검, 출처. 3,000자 이하. 기준서는 디자이너 컨텍스트에서만 읽힌다(3.3).
- 외부 출처는 링크만, 사내 앱 패턴은 `후보`로만.
- 지금 `ui-mockup` 점검 7항목을 `UX-1`~`UX-7`로 옮긴다(I1). 스킬 `## 점검` 절 목록 줄은 `UX-<n>` ID와 기준서 링크로만 쓴다. 항목과 판별 글자: UX-1 `색만`, UX-2 `0이나 정상`, UX-3 `기준 시각`, UX-4 `상태 색`, UX-5 `단위`, UX-6 `넘치거나`, UX-7 `설계에 없는 동작`.

### 3.6 디자인 시스템

- 시안은 HTML 부품판을 유지한다. 부품 이름만 원본과 맞춘다(부품 이름 표: 우리 이름 = 원본 이름).
- 원본 문서는 복사하지 않는다. 디자인 시스템 README에 원본 링크와 커밋 40자. 원본을 읽을 수 있으면 그 커밋이 원본에 있는지 확인하고, 못 읽으면 `미확인`으로 둔다.

### 3.7 시험 시안 한 묶음 (사용자 결정 1)

- 판정 head 판의 개정 `ui-mockup`으로 project-flow 시안을 `v5/`에 만든다(이전 버전 안 고침). 시안을 만드는 일이라 3.3 호출 조건대로 6단계에 마스터가 디자이너 하위 에이전트를 불러 만들게 한다.
- 과업 워크스루는 다른 디자이너 하위 에이전트. 근거는 자기 보고가 아니라 호출 기록이다: `.runs/<slug>/raw/walkthrough-<n>.md`(커밋하지 않음, 원문 규칙)에 `시안 기록: <jsonl>`·`워크스루 기록: <jsonl>` 두 줄. 통과 = 시안 기록 파일이 있고 그 안에 `v5/` 파일을 만든 Write ≥ 1, 워크스루 기록은 `/subagents/agent-` 경로이고 시안 기록과 다르며 그 안에 `v5/` 파일 Read ≥ 1(F-PL-12 AC3 필터).
- `v5/README.md`에는 워크스루 요약 표(과업·장면 ID·막힌 곳·결과)만. 폴더는 두 번째 문서 MR.
- `<docs base>` = 측정 때 `git -C <docs> merge-base <docs head> origin/<default_branch>`(fetch 뒤), 마스터가 기록 7절에 적는다.
- 사람 확인은 8단계 merge 데모(F-PL-12 3.4), run은 멈추지 않는다.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 화면 없는 마일스톤 | 시안 일이 없으면 디자이너 안 부름, 사용성 축 `해당 없음` |
| 축의 잴 수단 없음 | `미측정`, 통과로 세지 않고 기록 |
| 기존 시안을 연결함 | "기존 시안 연결" 그대로, 워크스루는 새 버전에서만 |
| 워크스루에서 막힘 | 시안을 고치거나 README `설계 미정`, 사람 확인 때 보임 |
| 원본 디자인 시스템 읽기 권한 없음 | 링크+SHA `미확인`, 부품 이름 표는 우리 이름만 |
| 구현 저장소에 구조 검사 규칙 없음 | 유지보수성 축의 구조 자동 검사 `미측정` |

## 5. 완료 조건 (원본)

`<head>` = `project` 구현 branch head, `<base>` = `7bdbf03`. grep은 `git -C project grep -c -F '<글자>' <ref> -- <파일>`. "0" 기대는 `<base>`에서 1 이상(대조). AC12는 docs 문서 branch head.

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-13-AC1` | 품질 축 표 (CP-18) | `rules/quality-axes.md` ≤ 2,000자, 축 6개 이름, `미측정` ≥ 3, `해당 없음` ≥ 1, `통과로 세지 않` 1. `engineering-principles.md`에 `quality-axes.md` 1 | QA 시나리오 | `wc -m`, grep |
| `F-PL-13-AC2` | 보안 축 수단 | `quality-axes.md` 보안 행에 `인프라`·`실패 경로`·`1-design.md`·`3-5-build.md`. 그 두 파일에 `인프라`와 `실패 경로`가 한 줄에 각 1 | QA 시나리오 | `grep -n '^\| 보안'` |
| `F-PL-13-AC3` | v0 구조 절 | `design-v0.md`에 `구조` 든 `##` 1, 그 절에 `계층`·`경계`·`의존 방향`·`ADR` | QA 시나리오 | grep |
| `F-PL-13-AC4` | 구조 major | 원칙 6절 코드 리뷰 major에 `경계 넘는 의존`·`구조 절 이탈`. `1-design.md` `## 작성자와 리뷰어`에 `구조 절 이탈`과 `ADR`이 한 줄에 1 | QA 시나리오 | grep |
| `F-PL-13-AC5` | 검사는 자리만 | `git diff --name-only --diff-filter=A <base>..<head> -- harness/checks/`에서 `fixed_tag.sh`·`stage_read.py`(F-PL-11) 밖 0줄, `templates/project.toml` 구조 검사 주석 1 | QA 시나리오 | git diff, grep |
| `F-PL-13-AC6` | 디자이너 역할 | `council/roles/designer.md`에 `호출 조건`·`시안을 만들거나 고칠 때`, 첫 줄 `함께 읽음:`에 `ux-principles.md`·`quality-axes.md`·`ui-mockup`. `1-design.md`에 `designer.md` 1. `frontend.md`에 `별도 디자이너 역할이 생기기 전까지` 0. `council/README.md`에 `designer` | QA 시나리오 | grep |
| `F-PL-13-AC7` | 목업 순서 | 스킬에 `사용자·과업 → 흐름 → 화면 정의 → 시안 → 과업 워크스루 → 사람 확인` 1, 옛 순서 글자 스킬·`1-design.md` 합 0 | QA 시나리오 | grep |
| `F-PL-13-AC8` | UX 기준서 | `rules/ux-principles.md` ≤ 3,000자, 표 머리 `대응 장면`·`점검`. `UX-1`~`UX-7` 행마다 3.5의 짝 글자 1. 스킬 `## 점검` 절(다음 `## `까지)의 `- ` 줄 중 `UX-[1-7]` 없는 줄 0, `<base>` 7(대조), 그 절에 `ux-principles.md` 1. 사내 앱 출처 행마다 `후보` | QA 시나리오 | `wc -m`, 행별 grep, awk |
| `F-PL-13-AC9` | 장면 ID 공용 | `templates/mockup/README.md` 장면 표 머리 `장면 ID`. `templates/design-systems/moduops/mockup/README.md`에 `templates/mockup/README.md` 링크 1·`장면 ID` 0. `design-spec.md` `장면 ID`, `6-7-verify.md` 장면 대조 문장 | QA 시나리오 | grep |
| `F-PL-13-AC10` | 합성 값 | `templates/mockup/README.md`에 `값 출처: 합성`, 스킬에 `분포`·`길이` | QA 시나리오 | grep |
| `F-PL-13-AC11` | 원본 링크+SHA | ModuOps README에 40자 16진 SHA ≥ 1, `부품 이름` 표. 원본을 읽을 수 있으면 GET 200 통과·404 실패, 못 읽으면 이 부분 `미확인`(형식만 통과로 적지 않음) | QA 시나리오 | grep, `마스터:` `glab api projects/<원본>/repository/commits/<SHA>` |
| `F-PL-13-AC12` | 시험 시안 묶음 | `v5/`: README 필수 절 6개, 장면 ≥ 5, PNG = 장면 수, PPT 1, `값 출처: 합성`, 워크스루 표 과업 ≥ 2·필수 칸(과업·장면 ID·막힌 곳·결과) 빈 칸 0, `shoot.py` exit 0, v0~v4 diff 0(`<docs base>`). `.runs/<slug>/raw/walkthrough-*.md` ≥ 1, 3.7 통과 조건. 음성 대조: 빈 파일, 같은 경로, 시안 기록 없음, 시안 기록에 Write 없음 | QA 시나리오 | `ls`, grep, awk, `shoot.py`, `git diff --name-only`, jq(F-PL-12 AC3 필터) |

## 6. QA 시나리오

[QA 시나리오](F-PL-13-qa.md)

## 7. 설계 미정

| 항목 | 내용 | 물어볼 사람 |
| --- | --- | --- |
| 구동 화면 캡처 수단 | 7단계 장면 대조에 쓸 도구(`shoot.py`를 띄운 URL에 쓰나) 미확인. 이번엔 제품 화면 구동이 없어 결과 영향 없음 | 마스터 |
| 원본 디자인 시스템 최신 차이 | 원본 dev(2026-11-19)와 우리 토큰(`035a1a0`) 차이 미확인. 토큰 갱신은 범위 밖, 결과 영향 없음 | ModuOps 담당 |

## 8. 작성자가 정한 것

품질 축 원본은 `rules/quality-axes.md`, UX 기준서는 `rules/`, `UX-<n>` ID, 장면 ID `S-<세 자리>`, 시험 시안 `v5/`·6단계·두 번째 문서 MR, 워크스루 근거는 `.runs/<slug>/raw/`, 사람 확인은 merge 데모, 장면 ≥ 5·과업 ≥ 2.

## 9. plugin-retro-promotions 개정 (2026-11-22)

[project#39](https://gitlab.am.micube.dev/kimsj/project/-/issues/39) 표 1과 댓글 2로 고친다. 근거: 요청서 R1·R8·R10, [0단계 L2 리포트](../../meetings/2026-11-22-plugin-retro-promotions/report.md) 결정 4·6·8(사용자: R8 "색 보존 줄이기 (권장)", R10 "일반화해 Plugin에 (권장)"). 기준 커밋은 `project` `45d3195`.

| 개정 | 위치 | 근거 |
| --- | --- | --- |
| ① 디자이너 에이전트와 워크스루 역할 (R1) | 9.1, AC13~AC15 | 역할 파일만 있고 띄울 에이전트가 없어 v5·v6을 일반 하위 에이전트로 부름. `council-member` 역할 목록에 designer 없음(관찰 plugin-architecture 행) |
| ② 색 보존 줄이기와 PPT 크기 확인 (R8) | 9.2, AC15~AC17, AC19 | 256색 MEDIANCUT이 작은 초록 점을 주황으로 바꿈(project-flow-m5 시안). 줄이는 이유인 PPT 크기 상한은 커밋 때 pre-commit에서야 드러남 |
| ③ 겹쳐 뜨는 패널 안 배치도 장면 대조 (R10) | 9.3, AC18 | 재QA 두 번 패널 틀 차이를 '일치'로 넘김(project-flow-m5) |

### 새 수단 3문

| 수단 | ① 붙는 I·K | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| `agents/designer.md` | K5, K6 | `implementer`는 저장소 issue 하나·`paths`·로컬 커밋 전제라 시안 폴더 일과 맞지 않음. `council-member`는 읽기 전용 | 없음 — 역할(`council/roles/designer.md`)은 그대로, 에이전트는 얇은 진입점 |
| `council/roles/walkthrough.md` | K4, K6, I3 | `council-isolated`는 역할 파일이 있어야 부름. 워크스루 관점은 디자이너 체크리스트 한 항목뿐 | `ui-mockup` 5번의 워크스루 문장을 이 역할 파일 링크로 줄임 |
| 색 보존 줄이기 (`tools/mockup/shrink.py`) | K6 | 지금 `shrink()`를 고쳐 새 모듈로 옮김(playwright 없이 시험하려고) | `shoot.py`의 `shrink()` 정의가 없어지고 새 모듈을 부름 |
| `tools/mockup/size_check.py` (PPT 크기 확인) | K5(보호 데이터·큰 파일), I6 | pre-commit 크기 검사는 커밋 때만 돈다. 시안 도구 끝에서 같은 설정 키(`[data] max_file_mb`)로 미리 본다 | 없음 — 상한 값은 과제 설정 하나, pre-commit과 같은 키 |
| 패널 안 배치 대조 | K6, I2 | `6-7-verify.md` 장면 대조 문장에 한 구절 | 없음 |

구조: 디자이너는 K5 주체 표의 행 하나와 L3 수단(에이전트 파일)을 더한다. I·K의 추가·삭제·뜻 변경이 아니라서 ADR 대상이 아니다(`STRUCTURE.md` "불변 조건·개념의 추가·삭제·의미 변경은 구조 변경", [ADR-012](../../adr/ADR-012-project-plugin-structure.md)).

### 9.1 디자이너 에이전트와 워크스루 (①)

- `agents/designer.md`(frontmatter `tools: Read, Grep, Glob, Edit, Write, Bash, PowerShell`): `council/roles/designer.md`와 `ui-mockup`을 읽고 따른다. 입력은 마스터가 넘긴 시안 버전 폴더 경로·화면 설계·정의서뿐이다.
  - 쓰는 곳: 넘겨받은 시안 버전 폴더 안만. 실행: `shoot.py`·`build-deck.js`·시안 확인용 로컬 브라우저. 이 범위는 **지시문**이다: 도구 구성은 `Bash`를 통째로 주므로 명령 단위로 막지 못한다. 이 사실을 에이전트 파일에 적는다.
  - 착수안의 "디자이너 에이전트 툴 확인 시험"(도구 구성이 실제로 주어지는지 띄워 보기)은 1단계에서 자동 실행이 막혀(권한 분류기가 `claude -p` 권한 우회 실행을 거부) 시험 방법을 정하지 못했다. 시험을 뺄지, 사용자가 직접 띄워 볼지는 1단계 끝 승인에서 사용자가 정한다(기록 1절).
  - 하지 않는 것: 커밋·push·GitLab 쓰기(glab), 버전 폴더 밖 쓰기, 자기 시안의 과업 워크스루.
  - 프로세스는 [F-PL-10](F-PL-10.md) 9.2 줄을 따른다.
- `council/roles/walkthrough.md`: 시안 파일(HTML·JS·장면 PNG)과 README의 사용자·과업·흐름 절만 받고 과업마다 장면 경로를 끝까지 가 본다. 출력은 과업별 표(과업, 장면 경로, 막힌 곳, 근거 장면 ID). 판단 역할의 출력 형식(`council/evidence.md` 표) 밖의 작성 역할 출력이라고 역할 파일에 적는다. 시안을 고치지 않는다.
- 부르는 법: 디자이너가 끝나면 마스터가 `council-isolated`로 부른다. 묶음은 `council/isolation.md` 표의 과업 워크스루 행이 원본이다: 역할 파일, `common.md`, 시안 HTML·JS(`--file`), README에서 사용자·과업·흐름 절만 잘라 낸 파일(앞선 워크스루 표는 넣지 않음, `--file`), 장면 PNG(`--asset`, [F-PL-03](F-PL-03.md) 10.3). 하위 에이전트가 다른 하위 에이전트를 부르지 않는다. 결과를 시안 README 워크스루 표에 옮기는 것은 마스터다.
- 반영 위치(각각 AC13·AC14에서 잼):
  - `milestone/README.md` 주체와 권한 표: 디자이너 행(`designer.md` 링크, 시안 버전 폴더 쓰기·시안 도구 실행 / 편집 + 셸 / GitLab 없음).
  - `council/isolation.md`: "어느 역할에 쓰나"에 과업 워크스루, 넣는 것 표에 과업 워크스루 행.
  - `council/README.md` 역할 표에는 넣지 않는다(회의 멤버가 아님, 마스터 0 분량 [F-PL-12](F-PL-12.md) 9.2).
  - `agents/council-isolated.md` 설명의 역할 목록에 `walkthrough`. `agents/council-member.md`는 바꾸지 않는다(디자이너는 자기 에이전트로 부르고 회의 멤버가 아님).
  - `ui-mockup` 4번: 시안은 `agents/designer.md`로. 1~3번(사용자·과업, 흐름, 화면 정의를 README 절에 쓰기)도 디자이너가 한다(마스터는 입력만 넘김). 5번: 워크스루는 마스터가 `walkthrough.md` 역할로 격리 호출.
  - `harness/stage_read.toml`: `[roles]`와 파일→개념에 walkthrough.

### 9.2 색 보존 줄이기와 PPT 크기 (②)

- 보존 색: 버전 폴더 `src/*.css`에서 사용자 정의 속성(`--<이름>:`) 값으로 적힌 `#rrggbb`·`#rgb` 리터럴(주석 안은 뺌) 중 원본 PNG에 있는 색. `var()`·`rgb()` 값은 보지 않는다(`var()`가 가리키는 끝 토큰이 리터럴이면 이미 잡힘).
  - 형식 근거: ModuOps 틀 `project` `45d3195` `templates/design-systems/moduops/mockup/src/app.css:5` `--surface-brand: #00bba7;`. 결함이 난 시안(project-flow v6, 문서 저장소 `design/project-flow/mockups/v6/src/tokens.css`)은 `--color-lime-*`를 hex 리터럴로 두고(68행부터), 성공 색 토큰은 `var()`로 그 리터럴을 가리킨다(226행 `--border-success: var(--color-lime-400);`, 184·205행 성공 면·글 색도 같은 방식). 그래서 성공 색은 끝 토큰 리터럴로 잡힌다. 초록 점이 이 토큰을 쓰는지는 AC19 v6 사례로 잰다.
- `shrink()`:
  - 원본 PNG의 색 수가 256 이하면 그 색 그대로 팔레트를 만든다(무손실).
  - 넘으면 팔레트 앞자리에 보존 색을 고정하고(보존 색이 256을 넘으면 원본에 많이 쓰인 순으로 256개, 횟수가 같으면 RGB 값이 작은 순. `보존 색 <n>개 중 256개만 고정` 한 줄 찍음) 남은 자리를 많이 쓰인 색 순으로 채운다. 디더링은 하지 않는다.
  - `src/*.css`가 없거나 보존 색이 0개면 지금처럼 줄이고 "보존 색 없음" 한 줄을 찍는다.
  - 보존 색이 있으면 실행마다 한 줄 `보존 색 <n>개: #aaaaaa,#bbbbbb,…`(소문자 6자리 hex, 쉼표, 공백 없음)을 찍는다.
  - `shoot.py --raw`: 줄이기 전 PNG를 `<버전>/png-raw/<화면 ID>.png`에도 저장한다(색 보존 대조용, 기본은 끔).
  - `shrink()`는 새 모듈 `tools/mockup/shrink.py`로 옮긴다(playwright 없이 import됨). `shoot.py`는 그것을 불러 쓴다. Pillow가 없으면 `shoot.py`는 지금처럼 줄이지 않고 넘어가고, 테스트는 skip하며 사유 줄을 찍는다(그때 AC16은 결과 줄이 `ok`가 아니라서 `미확인`).
- 색 보존의 뜻: 보존 색 각각에 대해, 원본에서 그 RGB였던 픽셀이 줄인 PNG에서도 같은 RGB다.
- PPT 크기: `tools/mockup/size_check.py <파일>`이 파일 바이트를 과제 설정 `[data] max_file_mb`와 비교한다(설정 찾기와 MB 환산은 하네스 `harness/checks/_config.py`·pre-commit과 같은 코드를 쓴다: `git config project.config`, 없으면 `../docs/project.toml`. git은 대상 파일이 있는 폴더 기준으로 돈다(커밋할 저장소의 설정, 4단계 리뷰 보충)).
  - 같거나 작으면 exit 0, 넘으면 exit 1과 "deck.json의 화면 수를 줄이거나 시안 버전을 나눈다" 안내. 대상 파일을 못 읽으면 exit 2.
  - 설정 파일을 못 찾거나 키가 없으면 비교하지 않고 그렇다고 한 줄 찍고 exit 0. 값이 숫자가 아니거나 설정 파일을 읽지 못하면 exit 2(pre-commit도 막으므로 통과로 보이지 않게). 대상이 폴더이거나 읽을 수 없으면 exit 2.
  - `build-deck.js`는 PPT를 쓴 뒤 `python3`로 이 스크립트를 불러 exit를 그대로 돌려준다. `python3`를 띄우지 못하면 exit 2와 그 사유 줄.
  - 5MB 같은 값은 코드에 두지 않는다.

### 9.3 겹쳐 뜨는 패널 안 배치 (③)

- `6-7-verify.md` 장면 대조 문장에 더한다: "겹쳐 뜨는 패널(옆에서 열리는 패널·대화상자·팝오버)이 열린 장면은 패널 안 배치(절 순서, 정렬, 고정 문구 위치)도 대조한다."
- 같은 뜻을 `council/roles/qa.md`에 따로 적지 않는다(I1, 판정 기준의 원본은 `6-7-verify.md`).

### 9.4 완료 조건 (이번 개정)

grep으로 "1 이상"이나 "1"을 기대하는 글자는 `45d3195`에서 0이다(대조).

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-13-AC13` | 디자이너 에이전트 | `agents/designer.md`: frontmatter `tools` 줄에 `Write`·`Bash` 1, `glab` 1, `워크스루` 또는 `walkthrough` 1 이상, `지시문` 1. `milestone/README.md`에 `designer.md` 1. `ui-mockup` SKILL에 `agents/designer.md` 1 | QA 시나리오 | grep |
| `F-PL-13-AC14` | 워크스루 역할과 호출 | `council/roles/walkthrough.md` 첫 줄이 `함께 읽음:`으로 시작. `council/isolation.md`에 `워크스루` 2 이상. `agents/council-isolated.md`에 `walkthrough` 1. `ui-mockup` SKILL에 `walkthrough.md` 1. `stage_read.py --root .` 출력에 `역할 walkthrough` 줄 1, exit 0 | QA 시나리오 | grep, 명령 |
| `F-PL-13-AC15` | 도구 연결 | 합성 시안 폴더(화면 PNG 2장, `deck.json`)와 합성 과제 설정에서 `node build-deck.js`: `max_file_mb = 0.001` → exit 1과 안내 문구, `max_file_mb = 50` → exit 0. `tools/mockup/*.py`·`*.js`에 `5MB` 0(대조: `45d3195`의 `shoot.py`에서 1 이상) | QA 시나리오 | 명령, grep |
| `F-PL-13-AC16` | 색 보존 | 합성 PNG(배경 그라데이션으로 색 300개 이상 + `#22a06b` 8×8 점, `src/tokens.css`에 `--c-ok: #22a06b;`): 줄인 뒤 점 64픽셀이 모두 (34,160,107), 팔레트 ≤ 256. `#rgb` 표기 토큰도 같음. 한 줄에 선언 셋과 줄 끝 주석(`--a: #111111; --b: #22a06b; --c: #333333; /* #444444 */`) → 셋 모두 보존 색, 주석 안은 아님. 주석 안 hex는 보존 색 아님. 색 256개 PNG → 모든 픽셀 RGB가 원본과 같음, 257개 → 보존 경로(팔레트 ≤ 256). `src/*.css` 없음 → `보존 색 없음` 줄, 줄이기는 함. css에 원본에 없는 hex만 → `보존 색 없음` 줄. 보존 색 257개(원본 색 300개 이상, 사용 횟수가 모두 다름) → `보존 색 257개 중 256개만 고정` 줄 1, 팔레트 ≤ 256, 가장 적게 쓰인 보존 색 하나가 빠짐. `shoot.py`를 playwright 없이 import하지 않고 `shrink.py`만 import | 테스트 | `test_f_pl_13_ac16_shrink_keeps_tokens` |
| `F-PL-13-AC17` | PPT 크기 확인 | 합성 과제 설정 `max_file_mb = 0.001`(1048바이트): 1048바이트 파일 → exit 0, 1049바이트 → exit 1과 안내 문구. 키 없음 → 비교 안 함 줄, exit 0. 설정 파일 못 찾음 → 비교 안 함 줄, exit 0. 파일 없음 → exit 2 | 테스트 | `test_f_pl_13_ac17_size_check` |
| `F-PL-13-AC18` | 패널 안 배치 | `6-7-verify.md`에 `패널 안 배치` 1 | QA 시나리오 | grep |
| `F-PL-13-AC19` | 합성 시안 → PNG → PPT | 합성 시안 버전 폴더(`src/index.html`이 화면마다 배경 그라데이션과 `#22a06b` 점을 그림, `src/tokens.css`에 `--c-ok: #22a06b;`, `src/deck.json` 화면 2)에서 `python3 tools/mockup/shoot.py <폴더>` exit 0 → 각 `png/<화면 ID>.png`에서 원본이 `#22a06b`인 점 픽셀이 모두 (34,160,107). 이어서 `node tools/mockup/build-deck.js <폴더>` exit 0(합성 과제 설정 `max_file_mb = 50`). 문서 저장소 project-flow v6 시안 폴더 사본에서 `shoot.py --raw` → `보존 색 <n>개:` 줄에 `#9ae600` 있음, 화면마다 `png-raw`에서 `#9ae600`이던 픽셀이 `png`에서 모두 같음(그 색이 모든 화면에 0픽셀이면 기록만, 통과 기준 아님) | QA 시나리오 | 명령 |

작성자가 정한 것: 디자이너는 커밋하지 않음(시안 커밋은 마스터), 명령 범위는 지시문, 워크스루는 격리 호출·마스터가 부름, 보존 색은 `src/*.css` 사용자 정의 속성 hex 리터럴, 크기 확인은 PPT 파일·같은 설정 키.

- QA 시나리오(이번 개정 AC13~19): [F-PL-13-qa-retro.md](F-PL-13-qa-retro.md)
