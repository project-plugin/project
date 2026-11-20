---
name: milestone
description: 기능·모델 단위 안건을 마일스톤으로 끝까지 진행하고, 멈춘 마일스톤을 이어서 키(`이어서 <slug>`)로 다시 시작한다. 0 안건 검토 → 1 설계 → 2 원장 작성 → 3 구현 → 4 검수 → 5 MR → 6 구동·검증 → 7 merge 전 QA → 8 merge·산출물 → 9 회고. 사용자가 안건을 주거나 "마일스톤 시작", 원장 작성, 구현 배정, QA, "이어서 <키>"를 말할 때 쓴다. 오타·설정 한 줄 같은 L0 작업에는 쓰지 않는다.
---

# 마일스톤 진행

규칙의 원본은 작업 방식 폴더(workspace에서는 보통 `../project/`)의 `milestone/`이다. 이 스킬은 진입 절차와 목차만 둔다. 규칙은 여기 옮겨 적지 않는다.

## 들어갈 때

1. 과제 설정(`git config project.config`, 없으면 `../docs/project.toml`)과 개인 설정 `~/.config/project/models.toml`을 읽는다.
2. 공통 규칙 [`milestone/README.md`](../../milestone/README.md)를 읽는다. 목차는 그 파일의 [단계 파일](../../milestone/README.md#단계-파일) 절이다.
3. 지금 단계의 단계 파일과, 그 파일 첫 줄 `함께 읽음:`의 파일만 읽는다. 다른 단계 파일은 그 단계에 들어갈 때 읽는다.
4. 인자가 `이어서 <slug>[/<기능 ID>]`이면 새 안건이 아니다. [회차, 멈춤, 이어받기](../../milestone/README.md#회차-멈춤-이어받기)대로 복원하고 보고한 뒤 진행한다.
5. 인자가 요청서(`[docs] briefs` 아래 있는 파일이고 첫 비어 있지 않은 줄이 `# 설계 요청서: `)가 아니고 `이어서`·긴급도 아니면 [brief](../brief/SKILL.md)로 먼저 정규화한다. 저장한 경로가 0단계 ①의 안건이다([0단계](../../milestone/stages/0-intake.md)).
6. 진행 중인 마일스톤이면 기록 0절의 `project` SHA 판본을 읽는다([공통 README](../../milestone/README.md) 첫머리 "전환").

## 단계마다

| 단계 | 파일 | 한두 줄 |
| --- | --- | --- |
| 0 안건 검토 | [stages/0-intake.md](../../milestone/stages/0-intake.md) | `council` 스킬로 단계(L1~L3, 확인 먼저·⚠)를 정해 검토하고 착수안을 올려 컨펌받는다. 문서 issue·branch와 기록을 만든다 |
| 1 설계 | [stages/1-design.md](../../milestone/stages/1-design.md) | 기능 명세(AC 표, QA 시나리오), CP, ADR. 화면이면 시안 연결부터 묻는다. 리뷰 뒤 2단계 요약을 붙여 승인받는다 |
| 2 원장 작성 | [stages/2-ledger.md](../../milestone/stages/2-ledger.md) | 원장·저장소 issue·배정. 승인한 요약과 대조 표를 붙여 보고한다 |
| 3~5 구현·검수·MR | [stages/3-5-build.md](../../milestone/stages/3-5-build.md) | `implementer`가 구현, `runner`가 `verify`, 리뷰어 격리 호출, 마스터가 push·Draft MR |
| 6~7 구동·QA | [stages/6-7-verify.md](../../milestone/stages/6-7-verify.md) | `runner`가 함께 띄워 AC를 재고 시나리오를 돌린다. QA 판정 격리 호출, Draft 게이트 |
| 8~9 merge·회고 | [stages/8-9-close.md](../../milestone/stages/8-9-close.md) | 사용자가 문서 MR 셋 순서로 merge, 인수인계서·영역 산출물 규칙, 회고 승인과 실행 폴더 정리 |

리뷰 지적 응답·재확인·작은 변경은 [review.md](../../milestone/review.md), 요약 회의록은 [council/minutes.md](../../council/minutes.md), 템플릿은 [milestone/templates/](../../milestone/templates/)에 있다.

단계를 건너뛰면 기록에 이유를 적는다.
