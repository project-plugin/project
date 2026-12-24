---
name: milestone
description: 멈춘 워크 패키지를 `이어서 <slug>`로 복원해 지금 단계의 입구 스킬로 넘긴다. 새 안건은 intake로 넘긴다.
---

# 워크 패키지 복원·안내

지도에서 업무명으로 찾을 때는 [작업 키 조회](../ontology/flow.md)로 과제와 원장을 대조한다. 중복이면 선택 뒤 기존 slug로 이어간다.

입구는 네 스킬(`intake`·`design`·`run`·`close`)이고 규칙의 원본은 `milestone/`이다. 이 스킬은 복원과 안내만 둔다.

1. 과제 설정(`git config project.config`, 없으면 `../docs/project.toml`)과 `~/.config/project/models.toml`, [README](../../milestone/README.md)를 읽는다.
2. 인자가 `이어서 <slug>[/<기능 ID>]`면 README "이어받기"대로 복원해 보고한다. [sessions](../sessions/SKILL.md)에서 재개를 요청한 경우에는 여기서 멈추고 단계와 승인 근거만 주 세션에 돌려준다. 직접 호출이면 아래 표의 스킬로 넘긴다.
3. 인자가 안건·요청서면(`/project:milestone <요청서>`) `intake`로 넘긴다. 2~7단계 일을 부르면 `run`으로 넘긴다.

| 지금 단계 | 스킬 |
| --- | --- |
| 0 앞·0 | `intake` (요청서가 아니면 먼저 `brief`) |
| 1 | `design` |
| 2~7 | `run` |
| 8·9 | `close` |

각 스킬은 단계 파일과 그 머리 `함께 읽음:`·`함께 읽음(<구간>):` 줄의 파일만 읽게 한다.
