---
name: design
description: 워크 패키지 1단계 입구. 착수안 컨펌 뒤 기능 명세·AC 표·QA 시나리오를 쓰고 리뷰해 1단계 끝 승인을 받는다. "/project:design"일 때 쓴다.
---

# 1. 설계 입구

지도 사용 과제는 [설계 인계](../ontology/flow.md)에 업무·도메인·기능과 AC를 연결한다. 구현 예정과 확인된 코드를 구분한다.

진입 절차와 단계 파일 링크만 둔다. 규칙은 단계 파일에 있다(옮겨 적지 않음).

1. 과제 설정(`git config project.config`, 없으면 `../docs/project.toml`)과 `~/.config/project/models.toml`을 읽는다.
2. [README](../../milestone/README.md)와 [1-design.md](../../milestone/stages/1-design.md)를 읽고, 지금 구간(작성·리뷰·끝)의 `함께 읽음(<구간>):` 줄 파일만 읽는다. 진행 중인 워크 패키지면 기록 0절 `project` SHA 판본으로 읽는다(README "전환").
3. 시안을 만들거나 고치면 [디자이너](../../council/roles/designer.md)를 하위 에이전트로 부른다.
4. 인자가 `이어서 <slug>`면 README "이어받기"대로 복원해 보고하고, 1이 아니면 `milestone` 표의 스킬로 넘긴다.
5. 1단계 끝 승인을 받으면 `/project:run`으로 2단계에 들어간다.
