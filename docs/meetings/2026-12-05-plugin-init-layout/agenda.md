# 안건서: init 한 번으로 과제 체계가 깔리게 (plugin-init-layout)

- 날짜: 2026-12-05
- 관련 워크 패키지·issue: (0단계, 아직 없음). 근거 요청서 [2026-12-05-plugin-init-layout](../../briefs/2026-12-05-plugin-init-layout.md)

## 안건

`/project:init`(F-PL-24)을 돌린 GitHub 과제에서 문서가 코드 저장소 main 작업 폴더에 미커밋으로 남고, branch가 규칙 밖 이름으로 생기고, 이슈·MR 양식이 저장소에 없었다. 사용자 요구(요청서 4절 R1~R5)를 만족하려면 init과 그 주변 규칙·하네스를 어떻게 바꿔야 하는지, 요청서 5절 제안 P1~P8 각각에 결함이 있는지 검증한다.

## 결정 질문

1. 요청서 P1~P8 중 R1~R5를 만족하는 데 결함(빠짐·충돌·과잉)이 있는 것은 무엇인가?
2. 이 변경은 F-PL-24 수정으로 충분한가, 새 기능·ADR(불변 조건·개념 변경)이 필요한가?
3. 원격 설정(기본·보호 branch, 저장소 생성)과 GitHub 지원에서 승인·권한·되돌리기 위험은 무엇인가?

## 범위

- 다루는 것: init 도구·스킬, 과제 문서 견본(`templates/docs`·`templates/repo`), hook, Git 절차, 다른 스킬의 셋팅 점검
- 다루지 않는 것: digital-world 재셋팅 실행(이 워크 패키지 뒤), CI 템플릿 내용

## 원본 자료

| 자료 | 경로 | 넘길 역할 |
| --- | --- | --- |
| 요청서 | `briefs/2026-12-05-plugin-init-layout.md` | 둘 다 |
| 현 init 명세 | `design/project-plugin/F-PL-24.md` | 둘 다 |
| init 스킬·도구 | `project/skills/init/SKILL.md`, `project/tools/init/init.py` | 둘 다 |
| Git 절차 | `project/rules/git-workflow.md` | 둘 다 |
| 구조 | `project/STRUCTURE.md` | 둘 다 |
| hook | `project/harness/hooks/` | 테크 리드 |

## 단계와 구성

- 단계: L2 검증 — 사용자가 방향(R1~R5)과 순서를 정했고, 안건 검토 단계를 L2(반론자 + 테크 리드)로 하자는 마스터 제안에 "응 시작해"로 답함. 대안 다툼이 나오면 L3로 올릴지 묻는다.
- 예상 비용: 호출 2회(high)

| 참석 역할 | 부른 이유 | 등급 (모델 + effort) |
| --- | --- | --- |
| 반론자 | L2·L3 상시 | high (claude-fable-5-2, high) |
| 테크 리드 | 구조(STRUCTURE·불변 조건)·도구·hook·Git 절차 변경 | high (claude-opus-5-5, xhigh) |

| 부르지 않은 역할 | 이유 |
| --- | --- |
| QA | 0단계는 결함 검증. QA 시나리오는 1단계에서 |
| infra | 원격 설정은 테크 리드 범위로 충분 |
