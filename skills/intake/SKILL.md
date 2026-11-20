---
name: intake
description: 마일스톤 0단계 입구. 안건이나 요청서를 받아 검토하고 착수안 컨펌을 받는다. "마일스톤 시작", "/project:intake"일 때 쓴다.
---

# 0. 안건 검토 입구

진입 절차와 단계 파일 링크만 둔다. 규칙은 단계 파일에 있다(옮겨 적지 않음).

1. 과제 설정(`git config project.config`, 없으면 `../docs/project.toml`)과 `~/.config/project/models.toml`을 읽는다.
2. [README](../../milestone/README.md)와 [0-intake.md](../../milestone/stages/0-intake.md), 그 머리 `함께 읽음:` 줄의 파일만 읽는다. 진행 중인 마일스톤이면 기록 0절 `project` SHA 판본으로 읽는다(README "전환").
3. 인자가 요청서가 아니면 0단계 "① 앞"대로 [brief](../brief/SKILL.md)부터 한다.
4. 인자가 `이어서 <slug>`면 README "이어받기"대로 복원해 보고하고, 지금 단계가 0이 아니면 [milestone](../milestone/SKILL.md) 표의 스킬로 넘긴다.
5. 컨펌을 받으면 `/project:design`으로 1단계에 들어간다.
