# Plugin 구조 초안 (1단계-A, 사용자 확인용)

- 기준: `project` 7bdbf03, 착수안(meetings/2026-11-21-plugin-architecture/report.md)
- 이 초안이 확인되면 1단계-B에서 명세 F-PL-11~13과 ADR로 쓰고, 구현 ①에서 `project/STRUCTURE.md`(불변 조건·개념, 짧게)로 옮긴다. 근거·대안·매핑은 `docs/design/project-plugin/`에 둔다.
- 새로 지어내지 않았다. 지금 파일에 흩어진 원칙을 거꾸로 읽어 묶었다. 출처를 칸마다 단다.

## 1. 네 층

```
L0 헌법      불변 조건 I1~I8 + 우선순위        "무엇이 깨지면 안 되나"
 └ L1 개념   K1~K7 (각각 불변 조건에 붙음)       "무엇을 다루나"
    └ L2 절차  단계 0~9, 스킬 4개(입구)          "언제 어떤 순서로"
       └ L3 수단 역할·에이전트·하네스·템플릿·도구  "무엇으로"
```

- 아래 층은 위 층을 가리킨다. 수단은 개념 하나 이상을, 개념은 불변 조건 하나 이상을 가리킨다. 가리킬 곳이 없는 수단·규칙은 둘 수 없다.
- 위 층을 바꾸는 것(불변 조건·개념의 추가·삭제·의미 변경)은 구조 변경이고 ADR을 쓴다(지금은 ADR 대상 밖: project-plugin README 89행).

## 2. 불변 조건 (L0)

| ID | 불변 조건 | 지금 출처 |
| --- | --- | --- |
| I1 | **원본은 하나.** 같은 기준 문장·값은 한 곳에만 두고 나머지는 링크한다 | milestone README "완료 조건의 원본은 AC 표 하나", 원칙 문서 "기준 문장은 여기에만" |
| I2 | **통과는 증거로만.** 재현 가능한 증거(명령·결과·판정 head)가 없으면 `미확인`이다. 에이전트 보고만으로는 닫지 않는다 | 헌법 원칙 2, milestone README "자기 보고만으로 닫히지 않는다" |
| I3 | **쓴 쪽과 판정하는 쪽은 다른 컨텍스트다** | 헌법 원칙 4, 격리 호출 |
| I4 | **결정은 사람이 한다.** 새로 정할 것·예외·merge·승격은 사람, 에이전트는 권고한다 | 헌법 원칙 3, 사람 지점 |
| I5 | **강제와 지시문을 구분하고, 강제는 우회하지 않는다** | 헌법 원칙 1, 표시 규약 |
| I6 | **Plugin은 과제와 무관하다.** 과제 값은 설정 키로 읽는다 | 헌법 "이 폴더를 고칠 때" |
| I7 | **상태는 원장 한 곳, 판단·근거는 기록에. 모든 판정은 head SHA와 증거 링크로 거슬러 갈 수 있다** | milestone README 구조 표 |
| I8 | **보호 데이터·비밀값은 커밋·본문·출력에 나가지 않는다** | git-workflow 6절, 과제 `[data]` |

## 3. 개념 (L1)

| ID | 개념 | 붙는 불변 조건 | 원본 (지금) | 잴 방법 |
| --- | --- | --- | --- | --- |
| K1 | **결정 지점**: 검토 단계(L0~L3·확인 먼저·⚠), 착수안, 사람 지점(0·1끝·merge+데모·9), 멈춤(예외 목록) | I4, I3 | council/README, milestone README "단계 한눈에" | 지시문(미측정) + 기록 사람 개입 표 |
| K2 | **설계**: 영역 v0(구조 절 새로), 기능 명세, AC, CP, ADR | I1, I2 | 1-design, 엔지니어링 원칙 | AC ID 검사(하네스), 1단계 리뷰 |
| K3 | **상태**: 원장(계획·일감·AC 판정 정본), 기록 | I7, I1 | 원장 템플릿, milestone README 기록 | Draft 게이트(원장 템플릿을 스키마로) |
| K4 | **판정**: 증거, 실행자·리뷰어·QA, 리뷰 루프(응답·재확인·상한), Draft 게이트 | I2, I3 | evidence, review, 3-5·6-7 | draft_gate, ac_ids, 격리 대조 |
| K5 | **주체와 저장소**: 누가 무엇을 쓰나, Git 절차·신원, 보호 데이터 | I4, I5, I8, I6 | git-workflow, README 주체와 권한 | 하네스(hook), 서버(봇 토큰), CI |
| K6 | **품질 축**: 축 / 잴 수단 / 주체 / 단계 / 통과 기준 / 한계. 기능 적합성·사용성·유지보수성은 재는 법, 신뢰성·성능·보안은 `미측정` | I2 | 새로 (흩어진 것: AC, 복잡도 상한, ui-mockup 점검) | 축 표 자체, 미측정은 통과로 세지 않음 |
| K7 | **변경 관리**: 관찰·분류 4종, 판 고정, 늘리기 전 3문, ADR, 분량 예산 | I1, I6 | 새로 + 헌법 원칙 6, 분량 예산 | `wc -m` 전후, 매핑 안 된 행 수, 관찰 파일 |

## 4. 절차 (L2)

단계 0~9는 그대로이고 단계 파일이 원본이다. 스킬은 입구다(스킬에 규칙을 옮겨 적지 않는다).

| 스킬 (입구) | 단계 | 사람 |
| --- | --- | --- |
| intake | 0 | 착수안 컨펌 |
| design | 1 (시안을 만들거나 고칠 때 디자이너 하위 에이전트) | 1단계 끝 승인(구조 변경이면 승인 요약에 표시) |
| run | 2~7, 멈추지 않음. 멈춤 = 예외 목록·상한·사용자 몫 결정(반박 blocker·major, 넘김) | 멈출 때만 |
| close | 8~9 (merge 뒤 검증, 회고, 마지막 문서 MR) | merge(결과 데모 포함), 회고 승인 |

0~9 밖 사용자 호출 스킬: `plan`(계획 층, [ADR-016](../../adr/ADR-016-project-plugin-planning-layer.md)), `integration-test`, `init`(새 과제 초기 셋팅, [F-PL-24](F-PL-24.md), 2026-12-01 plugin-init). `STRUCTURE.md` L2 줄에 `셋팅 스킬(0~9 밖)`을 더한다(글자 원본은 F-PL-24 3.10). 절차 층 변경이라 ADR 대상 아님(F-PL-24 9절).

## 5. 확장 지점 (L3를 늘리는 정해진 자리)

| 자리 | 늘리는 법 | 지켜야 할 것 |
| --- | --- | --- |
| 과제 설정 키 (`project.toml`) | 키 추가, Plugin은 키만 읽음 | I6 |
| 툴 표 | 새 툴·버전 행, 툴 확인 시험 | I3 |
| 역할 파일 | 새 관점, **호출 조건 필수**(언제만 부르나), 첫 줄 `함께 읽음:` | I3, 분량 |
| 디자인 시스템 폴더 | `templates/design-systems/<이름>/` | 원본은 링크+SHA(I1) |
| 구현 저장소 검사 규칙 | 복잡도·구조 검사 규칙 파일은 구현 저장소, Plugin은 자리만 | I6 |
| 하네스 검사 | 개념 하나를 가리키는 검사. 원장 검사는 템플릿 스키마(형식 번호별)를 읽어 칸마다 코드를 더하지 않음 | I5 |
| 템플릿 | milestone·설계·과제 문서(`templates/docs`·`repo`) 템플릿의 절·칸. 같은 절은 한 템플릿에만 | I1 |
| rules 기준서 | 엔지니어링·UX 원칙처럼 판단 기준의 원본. 필요한 단계에서만 읽힘 | I1, 분량 |

위 `템플릿` 행의 과제 문서 부분은 plugin-init(F-PL-24)에서 더한다. `STRUCTURE.md`에 들어갈 글자는 [F-PL-24 3.10](F-PL-24.md#310-plugin-쪽-정리)이 원본이고 이 절은 풀어 쓴 설명이다: 과제 문서 견본(`templates/docs/`·`templates/repo/`)에는 규칙 본문·과제 값·개인 값 없이 링크와 키 이름만 둔다. `지킬 것` 칸에는 I6을 넣지 않는다(헌법 "이 폴더를 고칠 때"가 모든 Plugin 파일에 이미 걸고, 마스터 0 분량 여유가 6자뿐, F-PL-24 3.11).

## 6. 늘어남을 막는 규칙 (원칙 6 개정안)

새 규칙·검사·역할을 더하기 전에 세 칸을 채운다. 하나라도 비면 더하지 않는다.

1. **어느 불변 조건·개념에 붙나** (ID). 없으면 구조 변경 → ADR.
2. **있는 것으로 되나** (되면 더하지 않고 그것을 고친다).
3. **지우거나 합칠 것** (없으면 "없음 + 이유").

- 한 번 실수는 규칙이 아니라 **관찰**로 남긴다. 관찰은 4종: 설계대로 안 됨 / 설계 빈칸 / 설계대로 됐는데 설계가 틀림 / 한 번 실수. 필수 칸: 마일스톤, 단계, 증거 위치, 인용한 설계 위치, 분류 근거.
- 판 고정 중(시험 마일스톤 2개 또는 관찰 10건 중 먼저)에는 blocker만 고치고, 고정이 끝나면 관찰을 분류해 한 번에 고친다.
- 승격은 여전히 사람이 회고에서 고른다(I4).

## 7. 강제 장치 표 20행 매핑과 정리안

요청서의 "17행"은 틀렸다(7bdbf03에서 20행).

| # | 행 | 개념 | 강제 | 정리안 |
| --- | --- | --- | --- | --- |
| 1 | 보호 branch 직접 커밋 금지 | K5 | 하네스 | 유지 |
| 2 | 커밋 메시지 형식 | K5 | 하네스 | 유지 |
| 3 | 커밋 신원 일치 | K5 | 하네스 | 유지 |
| 4 | 보호 데이터 stage 금지 | K5 (I8) | 하네스 | 유지 |
| 5 | 큰 파일 커밋 금지 | K5 (I8) | 하네스 | 유지 |
| 6 | MR 설명 영역 산출물 줄 | K3 | CI | 유지 |
| 7 | 테스트 AC마다 통과한 테스트 | K4 | 스크립트 | 유지 |
| 8 | Draft 게이트 | K4 | 스크립트 | 유지 |
| 9 | merge는 사람이(보호 branch) | K5 (I4) | 서버 | 유지 |
| 10 | 수정 상한 | K4 | 없음 | 관찰로 옮김 |
| 11 | 블록 exit code 기록 | K4 | 없음 | 관찰로 옮김 |
| 12 | 원장 상태 9값 (G14) | K3 | 스크립트 | 13과 합쳐 "원장 스키마 검사" 한 행 |
| 13 | 원장 MR 칸 (G15) | K3 | 스크립트 | 12와 합침 |
| 14 | 재QA는 전체 시나리오 | K4 | 없음 | 관찰로 옮김 |
| 15 | 증거는 원장 댓글 링크 | K3 (I7) | 없음 | 관찰로 옮김 |
| 16 | 측정값은 그때그때 기록 | K3 | 없음 | 관찰로 옮김 |
| 17 | 작업 기준·MR 대상은 default_branch | K5 | 없음 | 관찰로 옮김 |
| 18 | blocker·major는 결정 표에 한 행씩 | K4 | 없음 | 관찰로 옮김 |
| 19 | 자료 묶음 만들기 (bundle.py) | K4 (I3) | 스크립트 | 유지 |
| 20 | 재확인은 새 컨텍스트·지적만 | K4 (I3) | 없음 | 관찰로 옮김 |

- 개념에 매핑 안 된 행: 0.
- 정리하면 표는 **강제 장치가 있는 11행**만 남는다(20 → 11, 새 하네스 `stage_read.py`·`fixed_tag.sh`를 더해 13, F-PL-11 3.3). 지시문 위반 8행은 위반 기록과 함께 관찰 파일로 간다. 표는 "무엇을 기계가 막나"만 보여 준다.

## 8. project#34 처분 표

| # | 항목 | 분류 | 처분 |
| --- | --- | --- | --- |
| 1 | QA 시나리오 작성법(건너뛰기 조건, 증거 앞머리) | 설계 빈칸 | K4에 붙임 — 시나리오 템플릿 칸으로(규칙 문장 추가 아님) |
| 2 | 동시 실행자 실행 폴더 분리 | 설계 빈칸 | K4에 붙임 — runner 한 줄 교체 |
| 3 | 두 번째 문서 MR은 구현 MR merge 전까지 Draft | 설계대로 됐는데 설계가 틀림 | K1에 붙임 — close·run 스킬의 merge 순서 확인으로 흡수 |
| 4 | QA 시나리오 쓰는 에이전트 도구 | 설계 빈칸 | bugfix(에이전트 도구 범위) |
| 5 | 8·9단계 규칙 분량 | — | K7 — close 스킬·단계 파일 재배치로 해소 |
| 6 | ac_ids 오류 메시지·install --help | 한 번 실수(도구) | bugfix |
| 7 | 원장 관계 칸 안내 | 설계 빈칸 | K3에 붙임 — 원장 스키마로 흡수 |
| 8 | 비밀값 규칙은 인프라 관점 + 실패 경로 실측 | 설계 빈칸 | K6 보안 축의 잴 수단으로 붙임 |
| 대기 | 동시 구현 상한 | — | 그대로 대기 |

버림 0건. 8건이 모두 개념에 붙거나 bugfix로 간다.

## 9. 분량 기준 (읽는 컨텍스트마다)

사용자 결정(2026-11-21, 세 번 다듬음 → "단계에 맞춤" → "읽는 컨텍스트마다"): 그 일에 알맞은 규칙만 읽는다. 양은 **읽는 컨텍스트마다** 센다. 전체 합 순증 0과 "단계 합이 늘지 않음"은 버렸다.

**빠진 것 0이 상한보다 앞선다**(사용자 "빠진 것 0 우선", 2026-11-21): 필요한 규칙을 목록에서 빼서 상한을 맞추지 않는다. 넘으면 ① 컨텍스트를 나누고 ② 그 목록 안 중복을 줄이고 ③ 그래도 넘으면 분량 예산 예외(사용자 승인).

- **마스터 컨텍스트** = 마일스톤 README + 단계 파일 + 그 머리 `함께 읽음` 줄 + README 단계 파일 표 `입구` 열 스킬. 한 단계 파일 안 일이 둘로 갈리면 `함께 읽음(<구간>):` 줄마다 한 컨텍스트다: 1단계 `작성`(명세 쓰기, 구조·품질 축 판단)·`리뷰`(리뷰 루프·격리 호출)·`끝`(승인 요약·구조 변경 표시), 8-9 `8`(merge·merge 뒤 검증·산출물 갱신)과 `9`(회고·마지막 문서 MR). 영역 산출물 리뷰는 7단계 판정 뒤 `7 산출물`(단계 파일 `ms/deliverables.md`). `0 앞` 행은 파일 칸 `skills/brief/template.md`, 입구 `brief`. 상한 30,000(입구 스킬 1,000은 네 입구·`milestone`만).
- 8·9의 28,000은 버린다: 8·9가 한 컨텍스트로 29,963에 닿아 둔 여유였는데, 나누면 그 까닭이 없다. 8과 9 모두 상한 원본 하나(30,000)를 쓴다.
- **역할 컨텍스트**(따로 부르는 디자이너 등) = 역할 파일 + 그 첫 줄 `함께 읽음:`(넘기는 규칙 사본). 상한은 [격리 호출](../../../council/isolation.md) 규칙 사본 상한(원본 그 파일 하나, 수치를 옮겨 적지 않음).
- 읽는 목록의 원본은 단계 파일·역할 파일 머리 `함께 읽음` 줄이다. README 단계 파일 표는 단계 파일 링크와 `입구` 열만 둔다. 상한 수치(30,000·늘 읽힘 4,195·입구 스킬 1,000)는 마일스톤 README 분량 예산 한 곳.
- 컨텍스트마다 빠진 것 0(쓰는 개념의 원본 파일이 목록에 있음), 안 쓰는 것 0(목록 파일마다 붙는 개념이 그 컨텍스트 개념에 있음), 중복 0(공백 정규화 40자 이상 같은 줄, 표 머리·구분 줄·링크만인 줄·`함께 읽음:` 줄 제외).
- **조건부 파일**: `함께 읽음:` 줄 `조건부:` 뒤에 적는다. 원본으로 치지 않고(빠진 것 판정에서 원본이 조건부에만 있으면 1), 안 쓰는 것·중복 검사에 넣고, 상한 합에 더한다. 지금 마스터·역할 목록에 조건부 파일은 없다. `brief`는 0단계 ① 앞에 마스터가 부르지만 순서가 따로라 `0 앞` 컨텍스트로 센다(사용자 결정 2026-11-21). 디자이너 파일은 역할 컨텍스트.
- 늘 읽힘(`AGENTS.md` + 모든 `SKILL.md` `description`) 4,195 이하. 전체 합 157,868(7bdbf03)은 기록에만.
- 하네스 `stage_read.py`가 잰다([F-PL-11](F-PL-11.md) 3.5). 빠진 것은 exit 1 `빠진 것`, 상한 초과는 exit 1 `예외 필요`(승인 문구가 있으면 0).

### 줄일 곳 (마스터 컨텍스트)

자수: `실측` = 7bdbf03 절 `wc -m`(제목 줄부터 다음 같은 급 제목 전까지), `추정` = 새로 쓸 문장, `상한` = 그 파일 상한. 모든 단계에 드는 것:

| 바꿈 | 빼는 것 (절·문장 묶음) | − | + |
| --- | --- | --- | --- |
| 입구 | `milestone` SKILL 전체 2,200(실측) → 입구 스킬 하나 | 2,200 | 1,000 상한 |
| `ms/README.md` | `## 병렬` 1,636(실측) → `ms/parallel.md`(2·3·4·5·8·9가 읽음) | 1,636 | — |
| `ms/README.md` | `## 옮긴 절`과 그 아래 두 `###` 848(실측) 삭제. 옛 앵커 링크(engineering-principles 82행, tools/mockup README 5행)는 새 위치로 | 848 | — |
| `ms/README.md` | `## 단계 파일` 903(실측): `함께 읽음` 열을 `입구` 열로, 분량 예산에 수치·역할 컨텍스트 | — | 100 추정 |
| `ms/README.md` | 멈춤 머리 문장·고르기 폐지 문장(F-PL-12 3.2), 8행 `데모`(F-PL-12 AC8) | — | 155 추정 |
| `co/isolation.md` | `## 툴 확인 시험` 591(실측) → `co/tool-check.md`(새 툴일 때만, 어느 목록에도 없음) | 591 | — |
| 단계 파일 | `6-7-verify.md` `### Draft 게이트` → `ms/draft-gate.md`, `8-9-close.md` `### 영역 산출물`과 8절 인수인계서 두 줄 → `ms/deliverables.md`(옛 앵커 링크는 새 위치로, 한 단계 올라가니 옮긴 파일 안 상대 링크·파일 안 앵커도 고침) | — | — |

→ README 9,956 → 7,727(추정), isolation 4,238 → 3,647. 컨텍스트마다 합은 **손셈 `추정`**이다(입구 스킬·`STRUCTURE.md`·`quality-axes.md`는 상한 값, 새 문장은 어림). 설계 확정값이 아니다. 상한 판정은 구현 뒤 `stage_read.py` 실측(6·7단계, F-PL-11 AC8)으로 하고, 넘으면 위 원칙(나누기 → 중복 줄이기 → 예외)대로 한다:

| 단계 | `<base>` 실측 | 그 단계만 바꿈 | 합 `추정` |
| --- | --- | --- | --- |
| 0 앞(brief) | 14,908(README 9,956 + brief SKILL 3,337 + template 1,615) | 공통 README 줄임만. brief 파일은 그대로 | 12,679 |
| 0 | 31,295 | `0-intake.md` ① 앞 문장 그대로, 판 고정 한 줄 +80. `co/README.md` `## 옮긴 절` −160(실측). `STRUCTURE.md` +2,500(상한) | 29,695 |
| 1 작성 | 31,846(1단계 전체) | `1-design.md` 7,500 → 7,353: `## 화면 설계` 1,197(실측) → 800(첫 문단은 디자이너 호출·스킬 링크로, 톤앤매너·시안 폴더 문장은 `ui-mockup`으로, 기존 시안 연결 남김), 리뷰어 고르기 #34-8 한 줄 +90, 구조 절 이탈 major +80, 1단계 끝 구조 변경 표시 +80. 목록: README·`1-design.md`·`STRUCTURE.md` 2,500·`quality-axes.md` 2,000·`design` 1,000 | 20,580 |
| 1 리뷰 | 〃 | 목록: README·`1-design.md`·`review.md` 3,492·evidence 1,707·isolation 3,647·minutes 2,073·요약 양식 680·`design` 1,000 | 27,679 |
| 1 끝 | 〃 | 1단계 끝 승인 요약과 구조 변경 표시. 목록: README·`1-design.md`·`STRUCTURE.md` 2,500·`design` 1,000. 리뷰 목록에 넣으면 30,179라 원칙 ①로 나눔 | 18,580 |
| 2 | 14,577 | `parallel.md` +1,676 | 12,824 |
| 3·4·5 | 28,327 | `parallel.md` +1,676, 리뷰어 고르기 #34-8 한 줄 +90, `quality-axes.md` +2,000(K6, 4단계 유지보수성) | 28,073 |
| 6·7 | 25,486 | `6-7-verify.md` 4,632 → 3,678(장면 대조·미확인·면제 +250, `### Draft 게이트` 1,204(실측) → `ms/draft-gate.md`). 목록: README·`6-7-verify.md`·`draft-gate.md` 1,264·evidence·isolation·minutes·요약 양식·`quality-axes.md` 2,000·`run` 1,000 | 23,776 |
| 7 산출물 | (6·7·8·9에 흩어짐) | 7단계 판정 뒤·Draft 해제 전 영역 산출물 리뷰와 Draft 게이트. 단계 파일 = `ms/deliverables.md`(`8-9-close.md` `### 영역 산출물` 5,107 + 8절 인수인계서·"아래 규칙대로" 두 줄 324(실측) + 머리 60). 목록: README·`deliverables.md` 5,494·`draft-gate.md` 1,264·`review.md` 3,492·evidence 1,707·isolation 3,647·minutes 2,073·요약 양식 680·`run` 1,000 | 27,084 |
| 8 | 32,163(8·9 전체) | `8-9-close.md` 6,875 → 1,704(3문·데모·판정 칸·문서 MR Draft +260, 영역 산출물 절 −5,107, 인수인계서 두 줄 −324). 목록: README·`8-9-close.md`·`deliverables.md` 5,494(merge 뒤 산출물 경우 표)·`review.md` 3,492·evidence 1,707·isolation 3,647·minutes 2,073·요약 양식 680·`parallel.md` 1,676·`close` 1,000. Draft 게이트는 7 산출물에서 돌고 8은 돌리지 않아 `draft-gate.md` 없음 | 29,200 |
| 9 | 〃 | 목록: README·`8-9-close.md` 1,704·`deliverables.md` 5,494(추적표 `trace.py build`·`--check`, 원출력 9단계 삭제)·minutes·요약 양식·`backlog.md` 942·`STRUCTURE.md` 2,500·`templates/observation.md` 600·`close` 1,000 | 22,720 |
| 늘 읽힘 | 4,195 | AGENTS `## 이 폴더 구성` 1,142(실측) → `STRUCTURE.md` 링크 400, `milestone` description 252 → 100, 입구 description 4×150 | 3,903 |

역할 컨텍스트 디자이너(추정): `designer.md` 1,000 + `co/roles/common.md` 1,032(실측) + `ux-principles.md` 3,000(상한) + `quality-axes.md` 2,000(상한) + `ui-mockup` 2,800(점검 7항목 −388, 순서·장면·합성·톤앤매너·폴더 문장 +1,000) = 9,832.

## 10. 단계 × 개념

구현 ①에서 둘로 나눈다. 이 절은 설계 근거로 남는다.

- `project/STRUCTURE.md`(사람이 읽음, 2,500자 이하): 네 층, I1~I8, K1~K7(붙는 I·**원본 파일**), 층 규칙, 확장 지점, 3문은 AGENTS 원칙 6 링크. 0·1 작성·1 끝·9 마스터 목록에 든다.
- `project/harness/stage_read.toml`(하네스만 읽음): 파일 → 개념, 컨텍스트 → 개념. 읽는 양에 세지 않는다: 일을 하는 에이전트는 읽지 않고 `stage_read.py`의 입력이다(시험 fixture와 같은 자리). 사람이 볼 뜻은 `STRUCTURE.md`에 있다.

경로는 `project/` 기준, `ms/` = `milestone/`, `co/` = `council/`.

K 원본(규칙이 있는 파일, `STRUCTURE.md` K 표 원본 칸): K1 `ms/README.md`(단계 한눈에·멈춤) · K2 `ms/stages/1-design.md` · K3 `ms/README.md`(구조·기록) · K4 `co/evidence.md` · K5 `ms/README.md`(주체와 권한) · K6 `rules/quality-axes.md` · K7 `STRUCTURE.md`.

| 컨텍스트 | 쓰는 개념 | 읽는 목록 (README 빼고) |
| --- | --- | --- |
| 마스터 0 앞 | K1 | `skills/brief/SKILL.md`, `skills/brief/template.md` |
| 마스터 0 | K1, K3, K4, K7 | `0-intake.md`, `co/README.md`, `co/meeting.md`, `co/evidence.md`, `co/isolation.md`, `co/minutes.md`, `co/templates/minutes.md`, `STRUCTURE.md`, `skills/intake/SKILL.md` |
| 마스터 1 작성 | K1, K2, K6, K7 | `1-design.md`, `STRUCTURE.md`, `rules/quality-axes.md`, `skills/design/SKILL.md` |
| 마스터 1 리뷰 | K1, K2, K3, K4 | `1-design.md`, `ms/review.md`, `co/evidence.md`, `co/isolation.md`, `co/minutes.md`, `co/templates/minutes.md`, `skills/design/SKILL.md` |
| 마스터 1 끝 | K1, K2, K7 | `1-design.md`, `STRUCTURE.md`, `skills/design/SKILL.md` |
| 마스터 2 | K3, K5 | `2-ledger.md`, `ms/parallel.md`, `skills/run/SKILL.md` |
| 마스터 3·4·5 | K3, K4, K5, K6 | `3-5-build.md`, `ms/review.md`, `ms/parallel.md`, `co/evidence.md`, `co/isolation.md`, `co/minutes.md`, `co/templates/minutes.md`, `rules/quality-axes.md`, `skills/run/SKILL.md` |
| 마스터 6·7 | K3, K4, K5, K6 | `6-7-verify.md`, `ms/draft-gate.md`, `ms/parallel.md`, `co/evidence.md`, `co/isolation.md`, `co/minutes.md`, `co/templates/minutes.md`, `rules/quality-axes.md`, `skills/run/SKILL.md` |
| 마스터 7 산출물 | K3, K4, K5 | `ms/deliverables.md`, `ms/draft-gate.md`, `ms/review.md`, `ms/parallel.md`, `co/evidence.md`, `co/isolation.md`, `co/minutes.md`, `co/templates/minutes.md`, `skills/run/SKILL.md` |
| 마스터 8 | K1, K3, K4, K5 | `8-9-close.md`, `ms/deliverables.md`, `ms/review.md`, `ms/parallel.md`, `co/evidence.md`, `co/isolation.md`, `co/minutes.md`, `co/templates/minutes.md`, `skills/close/SKILL.md` |
| 마스터 9 | K1, K3, K5, K7 | `8-9-close.md`, `ms/deliverables.md`, `ms/parallel.md`, `co/minutes.md`, `co/templates/minutes.md`, `ms/backlog.md`, `STRUCTURE.md`, `ms/templates/observation.md`, `skills/close/SKILL.md` |
| designer | K6 | `co/roles/designer.md`, `co/roles/common.md`, `rules/ux-principles.md`, `rules/quality-axes.md`, `skills/ui-mockup/SKILL.md` |

구현 중 추가(2026-11-21, 마스터, "빠진 것 0 우선"): `ms/parallel.md`(K5)를 6·7·7 산출물·9에 더함 — "아래 MR merge 날짜 확인"이 그 컨텍스트에서 쓰임. 실측은 `stage_read.py`(구현 head) 기준.

파일 → 개념(안 쓰는 것 판정, `stage_read.toml`):

| 개념 | 붙는 파일 |
| --- | --- |
| K1 | `ms/README.md`, `0-intake.md`, `1-design.md`, `8-9-close.md`, `co/README.md`, `co/meeting.md`, `skills/{intake,brief,council,milestone,design,close}/SKILL.md`, `skills/brief/template.md` |
| K2 | `1-design.md`, `skills/design/SKILL.md`, `skills/ui-mockup/SKILL.md`, `rules/engineering-principles.md`, `rules/data-ai-principles.md` |
| K3 | `ms/README.md`, `2-ledger.md`, `8-9-close.md`, `ms/deliverables.md`, `ms/draft-gate.md`, `co/minutes.md`, `co/templates/minutes.md`, `skills/run/SKILL.md` |
| K4 | `ms/README.md`, `ms/review.md`, `3-5-build.md`, `6-7-verify.md`, `8-9-close.md`, `ms/deliverables.md`, `ms/draft-gate.md`, `co/evidence.md`, `co/isolation.md`, `co/tool-check.md`, `skills/run/SKILL.md`, `co/roles/{common,reviewer,qa,challenger}.md` |
| K5 | `ms/README.md`, `ms/parallel.md`, `3-5-build.md`, `rules/{git-workflow,git-identity}.md`, 그 밖의 `co/roles/*.md` |
| K6 | `1-design.md`, `3-5-build.md`, `6-7-verify.md`, `rules/quality-axes.md`, `rules/ux-principles.md`, `co/roles/designer.md`, `co/roles/common.md`, `skills/ui-mockup/SKILL.md` |
| K7 | `0-intake.md`, `8-9-close.md`, `ms/backlog.md`, `ms/templates/observation.md`, `STRUCTURE.md`, `skills/close/SKILL.md` |

- `rules/`·`co/roles/`의 파일마다 붙는 개념이 있어야 한다(없으면 `stage_read.py` exit 1).
- 영역 산출물 리뷰(격리 호출·리뷰 루프)는 7단계 판정 뒤·Draft 해제 전(`6-7-verify.md` 51행)이라 `7 산출물`이 `review.md`·`isolation.md`·`draft-gate.md`를 읽는다. 8도 merge 뒤 산출물 갱신 재확인(경우 표)에 `review.md`·`isolation.md`를 읽는다. 9에는 리뷰 루프·격리 호출이 없다.
- K6은 1 작성(축별 AC를 쓸 때)·3·4·5(4단계 유지보수성)·6·7·디자이너가 쓴다. #34-8(자격 증명·비밀값 변경이면 인프라 관점 리뷰어 + 실패 경로 실측 AC)은 리뷰어 고르기 규칙이라 `1-design.md` `## 작성자와 리뷰어`와 `3-5-build.md` 리뷰어 고르기에 한 줄씩 두고, `quality-axes.md` 보안 행은 그 두 줄을 가리킨다.
