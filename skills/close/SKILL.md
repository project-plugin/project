---
name: close
description: 워크 패키지 8~9단계 입구. Draft 해제 뒤 사용자 merge(결과 데모 포함)와 회고를 진행한다. "/project:close"일 때 쓴다.
---

# 8~9. merge·회고 입구

지도 사용 과제에서 병합 뒤 [변경 근거와 회고](../ontology/flow.md)를 갱신한다. 승인한 회고만 넣고 재실행 차이를 확인한다.

진입 절차와 단계 파일 링크만 둔다. 규칙은 단계 파일에 있다(옮겨 적지 않음).

1. 과제 설정(`git config project.config`, 없으면 `../docs/project.toml`)과 `~/.config/project/models.toml`을 읽는다.
2. [README](../../milestone/README.md)와 [8-9-close.md](../../milestone/stages/8-9-close.md)를 읽고, 8은 `함께 읽음(8):`, 9는 `함께 읽음(9):` 줄 파일만 읽는다. 진행 중인 워크 패키지면 기록 0절 `project` SHA 판본으로 읽는다(README "전환").
3. merge를 부탁하기 전에 8절대로 원장 merge 순서와 문서 MR의 Draft 상태를 확인하고, merge 지점에서 결과 데모를 보여 준다.
4. 인자가 `이어서 <slug>`면 README "이어받기"대로 복원해 보고하고, 8·9가 아니면 `milestone` 표의 스킬로 넘긴다.
