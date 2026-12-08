# 과제 Git 설정

과제 값은 [project.toml](../project.toml)에서 읽는다.

| 작업 | 작업 방식 규칙 | 과제 설정 키 |
| --- | --- | --- |
| issue | [issue 먼저](../work-method/git-workflow.md#1-issue-먼저) | `[git] host`, `[git] group`, `[git] ledger_repo` |
| branch | [기준 branch](../work-method/git-workflow.md#2-기준-branch), [branch 이름](../work-method/git-workflow.md#3-branch-이름) | `[git] protected_branches` |
| 커밋 | [커밋 메시지](../work-method/git-workflow.md#4-커밋-메시지), [Git 신원 원칙](https://gitlab.am.micube.dev/project-plugin/project/-/blob/dev/rules/git-identity.md) | `[git] commit_pattern`, `[git] identity` |
| issue 종료 | [MR](../work-method/git-workflow.md#5-mr), [merge는 사람이](../work-method/git-workflow.md#merge는-사람이) | `[git] merge` |

## branch 전략

<사람이 채움>
