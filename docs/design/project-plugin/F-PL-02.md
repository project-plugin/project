# F-PL-02 Plugin 다이어트

- 상태: `draft` (plugin-docs-roles 1단계: 8절 개정 2026-11-20)
- 작성: 2026-11-17, kimsj (마스터 Opus 5.5) / 리뷰: 테크 리드, QA
- 영역 설계: [project Plugin 설계](README.md)
- 읽는 계약: 없음 (저장소 하나, `project`)
- 변경 예상 지점: CP-1, CP-4, CP-6
- ADR: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md)
- 근거: [기록](../../plans/kimsj-2026-11-17-plugin-diet.md) 0절, 기준 실측 `.runs/plugin-diet/baseline.txt`(project@`17fc7e1`, `wc -m`), project#23·#24. 숫자 근거는 [부록 B](#부록-b-기준값-근거)

## 0. 착수안과 달라진 점

| 착수안·초안 | 이 명세 | 근거 |
| --- | --- | --- |
| 초안 "md 총량 30% 감소" | 총량 15% 감소(AC4). 줄일 곳을 범위에 더한다(3.9) | 사용자 2026-11-17 "총량 −15%도 목표 (권장)" |
| 초안 "판정자 묶음 40KB" | 묶음 안 규칙 사본 12,000자(AC5) + QA 시나리오 15,000자(AC6) | L1 #5 |

## 1. 목적

마스터는 단계 하나를 진행할 때 그 단계 규칙만 읽는다. 판정자는 역할 파일과 필요한 절만 받는다. 회의 폴더에는 요약만 남긴다. 작은 변경과 재QA에서 같은 호출을 되풀이하지 않는다. 사람 승인은 0단계, 1단계 끝, merge, 9단계 회고, 예외로 줄인다(ADR-007). **강제 장치·상한·권한·게이트 규칙은 하나도 잃지 않는다.**

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 지금 규칙 | md, project@`17fc7e1` | `project` |
| 입력 | 규칙 ID 목록 | 표 (3.1) | 2단계 마스터 |
| 출력 | 나눈·줄인 규칙 파일 | md, `wc -m` | `project` |
| 출력 | 요약 회의록 | md, 양식 3.3 | 회의 폴더 |
| 출력 | 측정 칸 | 기록 템플릿 표 3개 | `milestone-log.md` |

## 3. 동작

### 3.1 진입점 쪼개기 (범위 1)

| 새 파일 | 옛 위치 (17fc7e1) |
| --- | --- |
| `milestone/README.md` (공통·목차) | 머리말, 구조, 주체와 권한, 단계 한눈에, ID 규칙, 회차·멈춤·이어받기, 기록 + "단계 파일" 표 + "옮긴 절" 표 |
| `milestone/stages/0-intake.md` | 0. 안건 검토 |
| `milestone/stages/1-design.md` | 1. 설계 (압축, 3.9) |
| `milestone/stages/2-ledger.md` | 2. 원장 작성 |
| `milestone/stages/3-5-build.md` | 3. 구현, 4. 검수, 5. MR |
| `milestone/stages/6-7-verify.md` | 6. 구동·검증, 7. QA |
| `milestone/stages/8-9-close.md` | 8. merge, 영역 산출물, 9. 회고 |
| `milestone/review.md` | 리뷰 지적 처리 + 작은 변경(3.4) |
| `milestone/backlog.md` | 승격 대기 |
| `council/README.md` | 역할, 마스터의 권한, 단계 고르기, 조정 |
| `council/minutes.md` | 리뷰 원문 보존 → 요약 회의록과 원문. **원문·요약 규칙의 원본** |
| `council/templates/minutes.md` | (새) 요약 회의록 양식 |
| `council/meeting.md` | 기록 절만: 원문 파일은 `raw/`로, 회의 폴더는 3.3대로 |
| `council/evidence.md` | 지적의 근거 |
| `council/isolation.md` | 격리 호출 (중복 압축, 3.9) |
| `council/roles/common.md` | (새) 역할 파일 12개의 공통 문단. 역할 파일마다 첫 줄에 `common.md` 링크 |
| `agents/council-member.md`·`council-isolated.md` | 역할 파일과 함께 `common.md`(묶음에서는 사본)를 읽게 고침 |

- 원문·요약을 말하는 다른 곳(공통 README, 단계 파일, `council/README.md`, SKILL, 기록 템플릿)은 `council/minutes.md` 링크만 둔다.
- 단계 파일 첫 줄은 `함께 읽음:`이다. 아래 파일을 쉼표로 나눈 md 링크로 적는다(단계 파일 기준 상대 경로). 합계 추정은 부록 B.

| 단계 파일 | 함께 읽음 |
| --- | --- |
| 0-intake | `council/README.md`, `meeting.md`, `evidence.md`, `isolation.md`, `minutes.md`, `templates/minutes.md` |
| 1-design | `review.md`, `evidence.md`, `isolation.md`, `minutes.md`, `templates/minutes.md` |
| 2-ledger | 없음 |
| 3-5-build | 1-design과 같음 |
| 6-7-verify | `evidence.md`, `isolation.md`, `minutes.md`, `templates/minutes.md` |
| 8-9-close | 1-design과 같음 + `backlog.md` |

- 목차는 공통 README의 `## 단계 파일` 절이다. SKILL과 `AGENTS.md`는 `milestone/README.md#단계-파일`을 링크한다. SKILL은 진입 절차, 단계마다 한두 줄, 단계 파일 링크만 둔다.
- project 안 옛 앵커 14종(부록 A)과 절 이름 글자 참조(부록 A 둘째 표)는 새 위치로 고친다. 옮긴 앵커 10종은 "옮긴 절" 표에 행을 둔다.
- **규칙 ID 목록:** 문서 저장소 `design/project-plugin/F-PL-02-rules.md`. 2단계에서 마스터가 만든다. 출처는 이번에 고치는 `17fc7e1`의 md 전부다(`AGENTS.md`, `milestone/**`, `council/**`(역할 파일 포함), `skills/*/SKILL.md`, `rules/git-workflow.md`, 3.9의 파일).
  - 강제 장치·상한·권한·게이트·승인 문장마다 한 행. 칸: `RULE-<nnn>`, 종류, 옛 위치(파일:줄), 핵심어(새 위치 문장의 3어절 이상 연속 문자열 1~3개), 옛 핵심어, 새 위치, 상태(`유지` / `개정: ADR-007` / `삭제: <근거>`), 다듬음 확인.
  - **다듬은 문장:** 뜻은 그대로 두고 문장만 줄이면 `유지`로 두고, 핵심어 칸은 새 문장에서 뽑고 옛 문장의 핵심어는 "옛 핵심어" 칸에 둔다(grep 대상 아님). 다듬은 행 = 옛 핵심어 칸이 비지 않은 행. 4단계 리뷰어가 옛·새 문장의 뜻이 같은지 보고 "다듬음 확인"에 회차를 적는다.
  - 규칙 아닌 줄은 "제외" 표(파일:줄, 이유). 핵심어는 적힌 것이 **모두** 새 위치에 있어야 한다. `삭제` 행 새 위치는 `-`. `유지`·`개정` 행의 새 위치는 SKILL이 아니다.
  - 구현자 작업 지시서에 넣는다. 새 위치는 구현자 보고로 받아 마스터가 채운다.
- **완전성 검사:** 4단계에서 실행자가 뽑는다. `agents/*`, `council/roles/*`, `rules/git-workflow.md`는 비어 있지 않은 줄 전부, 나머지 출처 파일은 `git grep -nE '`하네스`|`CI`|도구 구성\(|상한|승인|컨펌|사용자에게|마스터만|merge|Draft|끝나는 조건|반드시|않는다|blocker|막을 수 있는|하지 말' 17fc7e1`에 걸린 줄이다. 뽑은 줄마다 목록 옛 위치나 제외 표에 있어야 한다. 빠진 줄은 4단계 리뷰어가 지적한다.
- 이번에 바꾸는 규칙도 `개정`(sha256 칸·해시 규칙은 `삭제`) 행으로 넣고 새 문장에서 핵심어를 뽑는다: `끝남`의 "요약 회의록 커밋", 원문 삭제 전 사용자 확인과 기록, Draft 해제 "1단계 끝 승인", 2단계 요약 첨부. 별도 AC 없이 AC7로 잰다.

### 3.2 판정자 묶음 축소 (범위 2)

- `council/isolation.md` 묶음 "공통" = 역할 파일 + `roles/common.md` + `evidence.md` + 과제 제약사항 + 데이터 규칙 요약. README 전체 사본은 넣지 않는다.
- 원칙 문서(`rules/*`)는 역할 파일이 가리키는 절만 넣는다. 검토 대상이 Plugin 규칙이면 시나리오가 다루는 파일만 넣는다.
- **규칙 사본** = 묶음 안 파일 중 `rules/`·`council/`·`milestone/`에서 복사한 것. 검토 대상(diff, 명세, 시나리오, 실행 결과)은 세지 않는다.
- `1-design.md`에 QA 시나리오 상한을 둔다: 기능 하나 15,000자. 넘기려면 사용자 승인(예외).

### 3.3 요약 회의록과 원문 (범위 3)

- 원본은 `council/minutes.md`. 판단 역할 원문은 `<workspace>/.runs/<slug>/raw/`에 옛 이름 그대로 둔다. 재확인 입력도 여기서 가져온다.
- 회의 폴더에는 요약만 커밋한다: `<단계>[-<저장소>]-summary.md`, 한 파일이 그 단계의 모든 회차. L3는 `agenda.md`·`issues.md`·`report.md` + 요약.
- 원문 sha256은 남기지 않는다(기록 sha256 칸·해시 규칙 지움). 마스터가 요약을 쓰고, 보호 값·비밀값·개인 정보가 없는지 본다.
- **모든 blocker·major는 결정 표에 한 행씩.** 세는 단위는 지적이고, 재확인 회차의 같은 지적("#n과 같음", `남음`)은 한 번. minor는 묶어도 된다. 7단계는 원장 AC 판정 표가 정본이고, 요약 결정 표에는 판정의 blocker·major와 반려·미확인·면제·격리 깨짐을 둔다.
- `끝남`의 "원문 커밋"은 "요약 회의록 커밋"으로 바꾼다.
- **원문 삭제:** 9단계 회고 승인 때 마스터가 요약 목록, 실행 폴더 파일 수·크기, "요약별 원문 blocker·major 지적 수 / 결정 표 행 수" 표를 보여 준다. 사용자는 이 표로 요약 충실도를 본다(사용자 "너무 요약이 축소되고 있다면 좀 올릴께"). 다음 마일스톤부터 이 표가 사용자 확인 수단이다. 이 마일스톤은 J1 내용 대조(AC10)를 더한다. 지우기 전에 파일 수·크기·요약 목록을 기록 9절에 남기고, 승인 뒤 `.runs/<slug>/` **전체**를 지운다(사용자 ".runs/<slug>/ 전체 (권장)").

양식(`council/templates/minutes.md`). 녹취·라운드별 핑퐁은 쓰지 않는다.

```
# <단계> <대상> 요약 회의록
- 참석: <역할>(<모델·effort>, 격리 호출|직접 읽기, 실행됨|실행 안 됨: <이유>) …
- 회차: r1~r<n> / 기준: <기준>
- 종료 사유: 깨끗한 라운드 | 상한 | churn | 실행 안 됨 | 사용자 결정
- 원문: 실행 폴더에서 정리됨
- 지적 수: blocker <n> · major <n> · minor <n> / 리뷰 대상 커밋: <SHA> (선택)

## 결정
| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |

## 입장이 갈린 쟁점
| 쟁점 | <역할 A> 한 줄 | <역할 B> 한 줄 | 정리 |

## 버린 지적
| 지적 (역할 r<n>) | 이유 |

## 할 일
| 무엇 | 누가 | 어디 |
```

### 3.4 변경 크기에 맞춘 절차 (범위 4)

**작은 변경** = 둘 다 만족하는 diff:

1. `git diff --numstat` 추가+삭제 합 40줄 이하, 파일 3개 이하, 새 파일 없음
2. 강제 장치·상한·권한·게이트·승인 문장, `하네스`·`CI` 표시 문장, AC 기준값, 계약, 변경 예상 지점 표, ADR, 비밀값·보호 데이터 경로를 건드리지 않음

- 40줄·3파일은 초기값이다(사용자 "40줄·3파일 (권장)"). 회고에서 측정을 보고 조정한다는 문장을 같이 둔다.
- 적용: 1단계 보충(기준이 바뀌지 않는 것)의 재리뷰, 결함 수정·head 변경 뒤 4단계 재진입.
- 효과: 리뷰어 1명이 1회 본다. 깨끗한 라운드면 끝. blocker·major가 나오면 `review.md` 일반 절차.
- **판정 주체:** 마스터가 numstat과 함께 제안하고, 리뷰어가 출력 첫 줄에 `작은 변경: 맞음` 또는 `작은 변경: 아님(<이유>)`을 쓴다. 아님이면 일반 절차로 다시 부른다. 갈리면 리뷰어 답을 따른다.

**재QA 판정자 재사용** (#24-1):

```
git -C <저장소> diff --quiet <판정 head> <새 head> -- <묶음 원본 경로…>
```

- 묶음 원본이 있는 저장소마다 돌려 모두 exit 0이면 판정자 결과를 재사용한다. exit 1이면 판정자도 다시 부른다.
- 실행자 시나리오는 새 head에서 **전체** 다시 돌린다. 결과가 이전과 다른 시나리오는 판정자를 다시 부른다.
- 원장에 명령, 두 SHA, exit code, 재사용한 호출을 적는다.

### 3.5 1단계 리뷰어 최대 2명 (범위 5, #24-2)

`1-design.md` "작성자와 리뷰어"에 둔다. 세 역할이 모두 필요하면 사용자에게 묻는다(반론자를 빼려면 사용자 승인. 4단계 리뷰 r1 #1로 고침). 하나만 필요하면 반론자 + 그 하나다.

### 3.6 승인 지점 (범위 6, ADR-007)

| 지점 | 지금 (17fc7e1) | 바뀐 뒤 |
| --- | --- | --- |
| 0단계 착수안 | 승인 | 승인 |
| 1단계 끝 | 설계 미정 답 (+단계 확인) | **승인**. 2단계 요약 첨부: 원장, issue마다 AC ID·CP ID·설계@SHA·verify·복잡도 상한·바꿀 경로·배정·모델, 계약 확정, merge 순서 |
| 2단계 끝 | 승인 | 보고만. 요약 항목별 대조 표를 붙이고, 다르면 예외 |
| 3·4·6단계 끝 | 없음 (+첫 마일스톤 단계 확인) | 없음 |
| 5단계 끝 | 단계 확인 | 보고만 |
| 7단계 끝 | 면제만 | 보고만 (면제는 예외) |
| 8단계 merge | merge, diff 검토 | 그대로 |
| 9단계 회고 | 승인 | **승인** (원문 삭제 확인 포함) |
| 예외 | — | 설계 미정, ⚠ 승인, 면제, 사용자 넘김, 상한 초과, 0단계로 되돌아감, 분량 예산 초과, 승인한 2단계 요약과 결과가 다름 |

- 줄이지 않는 지점은 0단계, 1단계 끝, merge, 9단계 회고, 예외 다섯이다. "다름"은 마스터 혼자 "같음"으로 닫지 않는다.
- 문서 MR Draft 해제 조건 "2단계 컨펌" → "1단계 끝 승인".
- 지운다: 승격 대기 "승인 축소" 행, SKILL "단계가 끝날 때마다 사용자에게 한 줄로 확인", README "첫 마일스톤은 단계가 끝날 때마다 사용자에게 확인".

### 3.7 작은 보충 (범위 7, #23-2·3·4)

- hook: `[workspace] repos`에 저장소를 더하면 설치 스크립트를 다시 돌린다(루트 `README.md` "새 과제에 붙이기"). 3단계 전에 `git config core.hooksPath`를 확인한다(`3-5-build.md`).
- 6단계 점검표(`6-7-verify.md`): 실행자에게 넘기기 전 마스터가 ① 명세 2절 설정 값 ② 대상(저장소·head SHA·마일스톤 등) ③ 실행 방식(PC/Docker)을 한 줄씩 대조해 기록한다.
- 기능 ID 라벨: v0 기능 목록에 ID를 넣을 때 그룹 라벨을 만든다(`1-design.md`). `2-ledger.md`는 "없으면 만든다". `rules/git-workflow.md` 1절 "기능 ID 라벨은 마일스톤 2단계에서"도 고친다.

### 3.8 측정 칸 (범위 8)

`milestone-log.md` 측정 절에 표 3개를 더한다.

| 표 | 칸 |
| --- | --- |
| 마스터가 읽은 규칙 | 단계, 읽은 파일, `wc -m` 합 |
| 하위 에이전트 토큰 | 호출(요약 #·원문 이름), 역할, 모델, 토큰(툴 표시값) |
| 보고만 단계 뒤 재작업 | 단계(2·5·7), 뒤에서 발견한 이상, 발견 단계, 재작업 |

셋째 표는 ADR-007 다시 볼 조건의 근거다.

### 3.9 총량 줄이기 (사용자 결정 2026-11-17)

뜻은 그대로 두고 중복·반복 문장을 줄인다. 대상과 추정은 부록 B: 격리 호출 절차의 중복, 1단계 절 압축, 역할 파일 공통 문단을 `roles/common.md`로, 템플릿 중복, 그리고 같은 종류의 중복이 있는 `skills/council`, 루트 `README.md` 흐름 절, `agents/implementer.md`·`runner.md`, `rules/git-workflow.md`, 다른 단계 절. 줄인 문장은 3.1 "다듬은 문장" 규칙으로 잰다.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 진행 중 마일스톤을 이 변경 뒤에 이어받음 | 기록 0절 SHA의 규칙으로 끝까지 간다(`git show <SHA>:<경로>`). 사용자가 원하면 다음 단계 경계부터 바꾸고 `전환: <단계>부터 <SHA>`를 기록한다. 지난 산출물은 다시 만들지 않는다 |
| 이 마일스톤(plugin-diet) | `17fc7e1`로 돈다. 예외 둘: 원문 보존은 사용자 결정대로 지금부터 새 규칙. 7단계 격리 묶음은 판정 head의 새 `council/isolation.md` 표대로 만든다(AC5) |
| project 밖 옛 앵커 | 고치지 않는다. "옮긴 절" 표로 찾게 한다 |
| 재확인 전에 `raw/`가 사라짐 | 요약 결정 표 행을 이전 지적으로 넣고 "원문 없음, 요약으로 재확인"을 기록한다 |
| 분량 예산을 넘기는 변경 | 그 MR에서 사용자 승인(예외), 문구 기록 |
| 총량 기준 미달 (추정 순감소 19,000 < 필요 21,181, 부록 B) | 구현 뒤 실측이 119,700을 넘으면 규칙을 깎지 않는다. 예외로 사용자에게 올려 기준을 그대로 둘지 고칠지 묻는다 |

## 5. 완료 조건 (원본)

측정은 7단계 판정 head, 단위는 `wc -m`(UTF-8 로캘). 근거는 부록 B.

| AC ID | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- |
| `F-PL-02-AC1` | 단계 파일 6개 각각: `함께 읽음:` 줄이 3.1 표와 같고, 공통 README + 단계 파일 + 함께 읽음 + `skills/milestone/SKILL.md` 합 30,000자 이하 | 구동 측정 | `cat <목록> \| wc -m` |
| `F-PL-02-AC2` | `skills/milestone/SKILL.md` 3,500자 이하, 단계 파일 6종 링크, 목록 `유지`·`개정` 행 핵심어 0건(링크 대상 `(…)` 안은 뺌) | 구동 측정 | `wc -m`, `grep -cF` |
| `F-PL-02-AC3` | 공통 README 8,000자 이하, `## 단계 파일` 절 있음. `AGENTS.md` 3,177자 이하. AGENTS·SKILL이 `milestone/README.md#단계-파일` 링크 | 구동 측정 | `wc -m`, `grep -c` |
| `F-PL-02-AC4` | project `git ls-files '*.md'` 합 135,000자 이하(처음 119,700에서 고침. 사용자 결정(2026-11-17, 구현 실측 134,190 미달 예외): "기준을 실측으로 고침 (권장)") | 구동 측정 | `git ls-files -z '*.md' \| xargs -0 cat \| wc -m` |
| `F-PL-02-AC5` | 격리 묶음마다 규칙 사본(3.2) 합 12,000자 이하 | 구동 측정 | 이 마일스톤 7단계 묶음 전부(4절) + 견본 4종(1단계 반론자, 4단계 리뷰(데이터 코드), 영역 산출물, 7단계 QA)의 사본 `wc -m` 합 |
| `F-PL-02-AC6` | `1-design.md`에 QA 시나리오 상한(15,000자)과 예외 문장. `F-PL-02-qa.md` 15,000자 이하 | QA 시나리오 | grep, `wc -m`(문서 MR branch head) |
| `F-PL-02-AC7` | 목록 모든 행: `유지`·`개정`은 새 위치(SKILL 아님)에서 핵심어 모두 각 1건 이상, 다듬은 행은 다듬음 확인 칸 채움, `개정`은 ADR-007 링크, `삭제`는 근거 링크 + 옛 핵심어가 `milestone/`·`council/`·`skills/`에서 0건. `유지`·`개정` 새 위치 빈칸 0. 완전성 검사 빠진 줄 0 | QA 시나리오 | 행마다 `grep -cF`, 완전성 grep 줄과 목록 대조 |
| `F-PL-02-AC8` | 링크·앵커 깨짐 0건. 부록 A 둘째 표 절 이름이 `README` 글자 참조로 남은 곳 0건. 양성 대조: 없는 앵커 링크·백틱 앵커·없는 파일 링크를 하나씩 넣으면 3건 | 구동 측정 | 실행자 1회 스크립트(커밋 안 함): `git ls-files '*.md'`의 `](경로[#앵커])`와 백틱 `*.md#앵커`를 GitLab 앵커 규칙으로 대조. 백틱은 그 파일 기준, 없으면 저장소 루트 기준. http(s), project 밖 경로, 코드 블록 안은 뺀다. 글자 참조는 `grep -nE 'README[^"]{0,4}"[^"]+"'` |
| `F-PL-02-AC9` | 두 README에 "옮긴 절" 표. 부록 A 14종 모두 풀림(옮긴 10종은 표의 새 위치로, 남는 4종은 같은 파일 제목). 전환 문장(4절)이 공통 README에 | QA 시나리오 | 표·앵커 대조 |
| `F-PL-02-AC10` | 양식이 3.3 머리 4줄·절 4개를 갖춤. 이 마일스톤 회의 폴더에 원문 파일(`*-summary.md`·`agenda.md`·`issues.md`·`report.md` 밖) 0, 64자 해시값 0. 요약마다 결정 표 행 수 ≥ `raw/` blocker·major 지적 수. J1 내용 대조: 원문 blocker·major마다 결정 표 행이 있는가, 없는 것 0. `council/minutes.md` 밖의 "원문" 규칙 줄은 `minutes.md` 링크를 가짐(양식 머리 줄 제외) | QA 시나리오 | `ls`, `grep -rEc '[0-9a-f]{64}'`, 지적 셈, J1(S11), `grep -rn 원문` |
| `F-PL-02-AC11` | 작은 변경 정의(두 조건·초기값·회고 조정)·판정 주체가 `review.md`에, 재QA 재사용 명령·기록 칸이 `6-7-verify.md`에 | QA 시나리오 | grep, 합성 diff 39줄 / 41줄 판정 대조 |
| `F-PL-02-AC12` | 공통 README "단계 한눈에" 사람 칸이 3.6과 같음(0~9단계). SKILL·공통 README에 "단계가 끝날 때마다" 0, 승격 대기 "승인 축소" 0 | QA 시나리오 | 표 대조, `grep -c` |
| `F-PL-02-AC13` | 3.5, 3.7 세 가지, 3.8 표 3개가 각 절에 적은 파일에 있음. `rules/git-workflow.md`의 "기능 ID 라벨은 마일스톤 2단계에서" 0. `grep -L common.md council/roles/*.md`(common.md 제외) 0건, 두 에이전트 파일에 `common.md` ≥1 | QA 시나리오 | grep |
| `F-PL-02-AC14` | `harness/` 변경 0 | 구동 측정 | `git diff --stat 17fc7e1 <head> -- harness/` 빈 출력 |

## 6. QA 시나리오

QA가 [F-PL-02-qa.md](F-PL-02-qa.md)에 쓴다(AC6 상한).

## 7. 설계 미정

없음. 지울 범위·작은 변경 수치·총량 기준은 사용자 결정 2026-11-17로 닫았다(3.3, 3.4, AC4).

## 부록 A. 옛 앵커 14종 (project@`17fc7e1`)

`git -C <project> grep -ohE 'README\.md#[^) \`]+' 17fc7e1 -- '*.md'`: 75회, 14종(baseline.txt의 68은 줄 수).

| 앵커 | 횟수 | 옛 파일 | 새 위치 |
| --- | --- | --- | --- |
| `지적의-근거` | 19 | council/README.md | `council/evidence.md` |
| `격리-호출` | 18 | council/README.md | `council/isolation.md` |
| `리뷰-지적-처리응답과-재확인` | 10 | milestone/README.md | `milestone/review.md` |
| `리뷰-원문-보존` | 8 | milestone/README.md | `council/minutes.md` (절 이름 바뀜) |
| `draft-게이트` | 1 | milestone/README.md | `stages/6-7-verify.md` |
| `7-qa` | 1 | milestone/README.md | `stages/6-7-verify.md` |
| `결함이-나왔을-때` | 1 | milestone/README.md | `stages/6-7-verify.md` |
| `5-mr` | 1 | milestone/README.md | `stages/3-5-build.md` |
| `화면-설계` | 1 | milestone/README.md | `stages/1-design.md` |
| `영역-산출물` | 1 | milestone/README.md | `stages/8-9-close.md` |
| `단계-고르기` | 5 | council/README.md | 그대로 |
| `주체와-권한` | 2 | milestone/README.md | 그대로 |
| `강제-장치` | 4 | README.md (루트) | 그대로 |
| `새-과제에-붙이기` | 3 | README.md (루트) | 그대로 |

절 이름 글자 참조(`git grep -nE 'README[^"]{0,4}"[^"]+"' 17fc7e1`) 가운데 옮기는 절:

| 절 이름 | 쓰는 곳 | 새 파일 |
| --- | --- | --- |
| 구현 보고 (고정 형식) | `milestone/templates/repo-issue.md` | `stages/3-5-build.md` |
| 영역 산출물 | `templates/area-deliverables.md`, `handoff.md`, `skills/milestone/SKILL.md` | `stages/8-9-close.md` |
| 승격 대기 | `templates/milestone-log.md` | `milestone/backlog.md` |
| 화면 설계 | `skills/milestone/SKILL.md`, `skills/ui-mockup/SKILL.md` | `stages/1-design.md` |

`단계 고르기`·`회차, 멈춤, 이어받기`는 남는 절, `설계 미정`은 시안 README라 대상 밖.

## 부록 B. 기준값 근거

추정은 17fc7e1 절 크기(baseline.txt)에 늘어날 문장을 더해 셈했다.

| AC | 기준값 근거 |
| --- | --- |
| AC1 | 공통 README 7,600 + SKILL 3,500에 더해: 0단계 1,400 + 함께 읽음 16,650 = 29,150(최대), 1단계 4,700 + 11,050 = 26,850, 2단계 1,900 = 13,000, 3-5 3,250 + 11,050 = 25,400, 6-7 4,000 + 7,400 = 22,500, 8-9 3,950 + 12,250 = 27,300. 지금 1단계 49,287(README 30,640 + SKILL 8,198 + council README 10,449) |
| AC2 | 8,198 → 3,500(57% 감소). 규칙은 단계 파일로 옮겨 AC7과 겹치지 않음 |
| AC3 | 공통 절 합 5,857 + 단계 파일·옮긴 절 표·전환 문장 약 1,750 |
| AC4 | 필요한 순감소 21,181. 줄어듦: SKILL 4,700, 끝난 문장 1,200, 격리 호출 중복 1,200, 1단계 압축 1,900(6,183 → 4,300), 역할 공통 문단 2,700(13,155 → 9,500 + common 900), 템플릿 2,300(milestone-log 4,396 → 2,800 외), skills/council 1,400, 루트 README 흐름 절 2,500, agents 2개 1,500, 다른 단계 절 2,500, meeting.md 800, git-workflow 800 = 23,500. 늘어남: 새 파일 머리·표·함께 읽음·새 규칙 약 4,500. 순감소 = 23,500 − 4,500 = 19,000(13.5%) → 121,881, 기준보다 약 2,200 큼. 머리말을 줄여 늘어남이 2,500이면 21,000(14.9%)이고 그래도 181 모자람. 모자라면 4절 "총량 기준 미달" |
| AC5 | 지금 S2 묶음 사본 약 46,600. 견본: 1단계 반론자 = 역할 + common 900 + evidence 1,700 + 원칙 3·4절 2,130 ≈ 5,500. 4단계 리뷰(데이터) = 역할 + common + evidence + 원칙 2·4·5·6절 6,079 + 데이터·AI 11·12절 약 2,000 ≈ 11,800(최대). 영역 산출물 ≈ 3,500. 7단계 QA ≈ 3,800 |
| AC6 | F-PL-01-qa.md 67,272자가 QA 판정 묶음의 가장 큰 몫 |
| AC7 | L1 #4, 테크 리드 r1 #3 |

## 8. plugin-docs-roles 개정 (2026-11-20)

[project#30](https://gitlab.am.micube.dev/kimsj/project/-/issues/30) 본문 3·4·5와 댓글 8(사용자가 고른 승격)로 고친다. 근거: [L3 리포트](../../meetings/2026-11-20-plugin-docs-roles/report.md) 착수안 범위 ①. grep은 최종 head project 저장소 `git grep -n -F`, "0" 기대는 `ce30217`에서 1 이상(대조).

| 개정 | 위치 | 근거 |
| --- | --- | --- |
| ③ push 전 MR 상태 확인 | `1-design.md` 설계 반영, AC15 | plugin-retro-promote: 첫 문서 MR merge 뒤 같은 branch에 push해 지워진 원격 branch가 되살아남 |
| ④ 강제 장치 표 위반 기록 옮김 | 루트 `README.md` 강제 장치 표, AC16 | project#30 "어긴 지시문" 두 표 |
| ⑤ 승격 대기 `동시 구현 상한` 조건 | `milestone/backlog.md`, AC17 | 사용자 "그대로 두고 다시 미룸 (권장)"(2026-11-20) |
| ⑧ 화면 모양이 다르면 설계 미정 | `1-design.md` 화면 설계, AC18 | project-flow M4: F-PF-04가 계획한 칸반과 달리 행 표로 굳음, 1단계 리뷰 3회가 못 잡음 |

### 8.1 push 전 MR 상태 (③)

- 문장(`1-design.md` 설계 반영): "문서 branch에 push하기 전에 그 branch의 MR `state`를 본다(`glab api projects/<id>/merge_requests/<iid>`). `merged`면 그 branch에 push하지 않고 두 번째 문서 branch에 넣는다(없으면 만든다). 세 번째 문서 branch도 같다." 
- 외부 출력 줄 사례(glab 1.113.0, `glab api projects/<doc>/merge_requests?state=merged&per_page=1`, 2026-11-20): `"state":"merged"`. `opened`일 때만 push한다.

### 8.2 위반 기록 (④)

project#30 표 그대로 옮긴다. 날짜는 마일스톤 0단계 날짜(지금 표와 같은 방식).

| 강제 장치 표 행 (규칙 칸 링크) | 처리 | 위반 기록에 더함 |
| --- | --- | --- |
| [Draft 게이트](../../../milestone/stages/6-7-verify.md#draft-게이트) (면제는 미확인·빈 판정만) | 있는 행 | `plugin-retro-promote` (2026-11-19) |
| [수정 상한](../../../milestone/review.md#상한) | 새 행, 강제 장치 `없음`, 시점 리뷰 수정 | `plugin-retro-promote` (2026-11-19) |
| [블록 exit code 기록](../../../agents/runner.md#하는-일) | 새 행, `없음`, 시점 4·6·7단계 실행 | `plugin-retro-promote` (2026-11-19) |
| 원장 일감 표 `상태` 9값 (`milestone/templates/milestone-ledger.md`, 본문 heading 없음 → 링크 없음) | 새 행, 강제 장치 `스크립트 (손으로)`(F-PL-03 G14) | `project-flow-m4` (2026-11-20) |
| 원장 일감 표 `MR` 칸 `!<n>` (같음) | 새 행, `스크립트 (손으로)`(G15) | `project-flow-m4` (2026-11-20) |
| [단계별로 정한 자료만 복사하고 규칙 사본을 센다](../../../council/isolation.md#절차) | 있는 행, 강제 장치 `스크립트 (손으로)`(F-PL-03 9.2) | `project-flow-m4` (2026-11-20) → 기록 3개 |

- M4 표의 넷째 줄(Draft 게이트를 저장소 밖에서 실행, head 칸 백틱)은 원문이 "규칙 아님, 기록만"이라 옮기지 않는다.
- 기록 두 개 이상: `isolation.md#절차` 행(3개)은 다음 회고 승격 후보다. 이번 F-PL-03 9.2가 그 승격이다.

### 8.3 승격 대기와 화면 모양 (⑤·⑧)

- `backlog.md` `동시 구현 상한` 다시 꺼낼 조건: "병렬로 돈 마일스톤 2개의 회고" → "겹침이나 아래만 merge가 실제로 생긴 마일스톤 회고".
- `1-design.md` 화면 설계: "영역 v0나 0단계 회의에서 정한 화면 모양(예: 칸반)과 명세의 화면 모양이 다르면 `설계 미정`으로 사용자에게 올린다." 1단계 리뷰어(반론자·QA)는 영역 v0·0단계 리포트와 대조한다.

### 8.4 완료 조건 (이번 개정)

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-02-AC15` | push 전 MR 상태 | `1-design.md` 설계 반영 절에 `merged` 1, `push하지 않고` 1 | QA 시나리오 | grep |
| `F-PL-02-AC16` | 위반 기록 | 루트 `README.md` 강제 장치 표: `review.md#상한` 행 1·`runner.md#하는-일` 행 1(위반 기록 `plugin-retro-promote` (2026-11-19)), `draft-게이트` 행에 `plugin-retro-promote` 1, `상태` 9값 행·`MR` 칸 행 각 1(`project-flow-m4` (2026-11-20)), `isolation.md#절차` 행에 날짜 3개 | QA 시나리오 | 표 행 grep |
| `F-PL-02-AC17` | 동시 구현 상한 조건 | `backlog.md`에 `아래만 merge가 실제로 생긴` 1, `병렬로 돈 마일스톤 2개의 회고` 0(대조) | QA 시나리오 | grep |
| `F-PL-02-AC18` | 화면 모양 | `1-design.md` 화면 설계 절에 `화면 모양` 1, `설계 미정` 1(같은 줄) | QA 시나리오 | grep |

작성자가 정한 것: 문서 branch 셋 모두 push 전 확인, 일감 표 두 행을 따로 둠, M4 넷째 줄은 옮기지 않음.
