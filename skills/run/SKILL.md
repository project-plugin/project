---
name: run
description: 워크 패키지 2~7단계 입구. 1단계 끝 승인 뒤 원장·구현·검수·MR·구동·QA를 멈춤 조건에서만 멈추며 돌린다. "/project:run", "이어서 <slug>"일 때 쓴다.
---

# 2~7. 실행 입구

1. 과제 설정(`git config project.config`, 없으면 `../docs/project.toml`)과 `~/.config/project/models.toml`을 읽는다.
2. [README](../../milestone/README.md)를 읽는다. 멈춤은 그 "단계 한눈에" 아래 목록에서만이다. 진행 중이면 기록 0절 `project` SHA 판본으로 읽는다(README "전환").
3. 2단계부터 단계에 들어갈 때 그 단계 파일과 머리 `함께 읽음:` 줄의 파일만 읽는다: [2-ledger.md](../../milestone/stages/2-ledger.md) → [3-5-build.md](../../milestone/stages/3-5-build.md) → [6-7-verify.md](../../milestone/stages/6-7-verify.md) → 7단계 판정 뒤 [deliverables.md](../../milestone/deliverables.md).
   - 2단계 이후 실행 배정·복구는 [sessions](../sessions/SKILL.md)를 적용한다.
4. 시안을 만들거나 고치면 디자이너를 부른다. 호출 조건은 [designer.md](../../council/roles/designer.md).
5. 인자가 `이어서 <slug>`면 README "이어받기"대로 복원해 보고하고, 2~7이 아니면 `milestone` 표의 스킬로 넘긴다.
6. Draft 게이트를 지나 Draft를 풀면 `/project:close`로 8단계에 들어간다.
