# project Plugin 문서 색인

Plugin 자신의 설계·결정·기록을 둔다. 고객 과제 문서는 여기에 두지 않는다. 고객 과제는 자기 문서 저장소를 쓴다.

에이전트는 [SITEMAP.md](SITEMAP.md)에서 요청별 최소 경로를 고른다. Plugin이 지금 하는 일은 코드와 [산출물 6종](design/project-plugin/deliverables/architecture.md)으로 확인한다.

## 이 저장소의 과제 설정

- Plugin 자신을 고칠 때 hook과 verify는 [project.toml](project.toml)을 읽는다(`git config project.config` = `docs/project.toml`).
- Plugin에는 마일스톤·워크 패키지가 없다. 워크 패키지는 Plugin을 쓰는 고객 과제 안에만 있다. 그래서 원장·계획 파일·판 고정 키를 두지 않는다.
- 변경은 issue → branch → MR 순서다([Git 절차](../rules/git-workflow.md)). MR은 사람이 merge한다.
- 규칙 파일을 바꾸면 MR 전에 `[verify]`와 [강제 장치 표](../README.md#강제-장치)의 `stage_read.py` 검사를 돌려 결과를 MR 설명에 적는다. 어디서 시작할지는 [README](../README.md)의 입구 표를 본다.
- 고객 과제의 설정 견본은 [templates/project.toml](../templates/project.toml)이다. 이 파일과 섞지 않는다.

## 폴더

| 폴더 | 담는 것 |
| --- | --- |
| [design/project-plugin/](design/project-plugin/README.md) | Plugin 설계: 기능 명세 F-PL-01~26, QA 시나리오, [구조](design/project-plugin/structure.md), [관찰](design/project-plugin/observations.md), [시험 계획](design/project-plugin/test-plan.md), [산출물 6종](design/project-plugin/deliverables/architecture.md) |
| [adr/](adr/) | Plugin 구조 결정(ADR). 번호는 옮기기 전 번호를 그대로 쓴다 |
| [contracts/](contracts/) | [계획 파일](contracts/plan.md), [PM 연결](contracts/pm-link.md) |
| [briefs/](briefs/) | Plugin 설계 요청서 |
| [plans/](plans/) | Plugin 변경 기록. 진행 당시 고객 과제(현우) 안에서 돌린 기록이다 |
| [meetings/](meetings/) | Plugin 안건의 회의록·리포트 |

## 옮겨 온 내력

- 2026-12-07 현우 문서 저장소([doc](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc))에서 옮겼다. 옮기기 전 마지막 상태는 doc `77de2b0`이다.
- 상대 링크는 새 위치에 맞게 고쳤다. 현우에만 남은 문서는 현우 GitLab 주소로, 현우에서 지운 문서(project-flow)는 `77de2b0` 고정 주소로 가리킨다.
- 기록(plans·meetings·briefs) 본문은 고치지 않았다. 옛 그룹 주소 링크만 새 주소로 바꿨다. 그 전부터 깨진 링크 일부는 그대로 있다.
