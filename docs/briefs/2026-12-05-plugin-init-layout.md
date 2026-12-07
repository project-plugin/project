# 설계 요청서: init 한 번으로 과제 체계(저장소 구성·지시 파일·Git 규칙)가 깔리게

- 작성: 2026-12-05, 마스터(Claude Opus 5.5)
- 넘기는 법: `/project:intake <이 파일 경로>`
- 과제 설정: `D:/Project/hyunwoo/docs/project.toml` (영역: `design/project-plugin/`)

## 0. 요청 원문

> 커밋 방법과 이슈 템플릿, MR 템플릿 이런것들 만들려고 plugin project 의 init 을 만들게 된건데;;;;;;;;

> 우리 moduops 쪽과 hyunwoo 쪽 한번 봐주라. project plugin 의 init 을 만들때 그런 구성으로 깔아놓고 만들고 싶어. 즉, 프로젝트에 대한 초기 셋팅을 하고 그게 agents.md 건 claude.md 건 셋팅 된 다음. 그게 안되면 init 에 대한 의미도 없고, 지금처럼 main 에 막 들어가고, branch 도 막 이상하게 만들고 체계가 아예 없어지잖아.

> hyunwoo/project 을 수정하자. 그 수정이 끝나면 플러그인 업데이트 하고 init 으로 셋팅 다시한 다음 브팬치의 작업 형식을 바꾸는걸로 하자.

고친 이력:
- (없음)

## 1. 요약

`/project:init`을 돌린 과제(digital-world)에 체계가 깔리지 않았습니다. 문서가 코드 저장소 main 작업 폴더에 미커밋으로 남고, 브랜치는 규칙과 다른 이름으로 만들어지고, 이슈·MR 양식은 저장소에 없습니다. init 한 번으로 hyunwoo 작업 공간 같은 구성(Plugin·문서 저장소·구현 저장소, 저장소마다 지시 파일, 커밋·브랜치·이슈·MR 규칙)이 깔리고, 깔리지 않으면 작업이 진행되지 않게 해 주세요. 끝나면 Plugin을 갱신하고 digital-world를 다시 셋팅합니다.

## 2. 배경과 목표

- 배경: init(F-PL-24)은 파일을 쓰고 hook·라벨을 연결하는 데서 멈춥니다(커밋 안 함, 기본 branch는 보고만). digital-world에서 그 빈자리가 그대로 드러났습니다(3절).
- 최종 목표: init 뒤에는 과제의 저장소 구성·AGENTS.md·CLAUDE.md·커밋·브랜치·이슈·MR 규칙이 갖춰져 있고, 그 체계 밖(main 직접 작업, 규칙에 없는 branch)으로 작업이 새지 않는다.

## 3. 현재 상황

| 확인한 사실 | 출처 |
| --- | --- |
| init은 만든 파일을 작업 트리에 두고 커밋하지 않는다 | `design/project-plugin/F-PL-24.md` 2절 출력 "만든 파일: 작업 트리(커밋 안 함)" |
| init은 기본 branch를 끝 보고에 안내만 하고 바꾸지 않는다 | F-PL-24 2.1 "기본 branch" 행 |
| 문서 저장소 폴더는 질문으로 받고, Plugin 폴더와 같을 때만 거부한다 | F-PL-24 2.1 "문서 저장소 폴더" 행 |
| init 쓰기 대상은 GitLab(glab)이고, GitHub은 라벨만 다룬다 | `project/tools/init/init.py` `gitlab()`·`github()`, `default_branch()` |
| digital-world: 문서 저장소 = 코드 저장소(`[workspace] repos = ["digital-world"]`, `ledger_repo = "digital-world"`) | `D:/Project/d4r6j/digital-world/project.toml` |
| digital-world: `project.toml`·AGENTS.md·CLAUDE.md·SITEMAP.md·design·meetings·plans·adr·operations가 main 작업 폴더에 미추적 | `git -C D:/Project/d4r6j/digital-world status` (2026-12-05) |
| digital-world: `operations/git-workflow.md` "branch 전략"이 `<사람이 채움>` | 같은 파일 |
| digital-world: branch는 `main`만, 작업 branch는 `mr-d4r6j/...`(규칙 `<유형>/<issue>-<계정>`과 다름) | `git branch -a`, `project/rules/git-workflow.md` 3절 |
| digital-world: 저장소에 이슈·MR 양식 없음. hook은 커밋 메시지만 검사(보호 branch 직접 커밋·branch 이름은 안 막음) | 저장소 파일 목록, `project/harness/hooks/` |
| hyunwoo: workspace에 `project/`·`docs/`(별도 저장소, `project.toml`)·구현 저장소, 저장소마다 AGENTS.md·CLAUDE.md(`@` 불러오기만)·SITEMAP.md, 모든 저장소 `core.hooksPath`·`project.config` 연결, 기본 branch `dev` | `D:/Project/hyunwoo/*` |
| moduops(Plugin 전 체계): workspace 루트 CLAUDE.md, `context/` 저장소(정책·계약·원장)와 preflight 스크립트, `project-management/.gitlab/issue_templates/` | `D:/Project/moduops/*` |
| Windows에서 `python3`이 스토어 자리표시자라 `harness/checks/fixed_tag.sh`가 "설정 못 읽음"으로 멈춤(`python`은 정상) | 2026-12-05 실행 |
| Plugin backlog에 같은 주제 미커밋 행: "GitHub·GitLab 공통 과제 초기 설정 — `project:setup` 후보" | `project/milestone/backlog.md` 작업 트리(2026-11-29) |
| digital-world 작업 branch 이름은 Orca 작업 폴더가 기본으로 붙인 것을 마스터가 확인 없이 씀 | 이번 대화 |

추정:
- `추정` digital-world init 때 문서 저장소 질문에 코드 저장소 폴더를 답했고, 도구가 그대로 받았다(거부 조건이 Plugin 폴더뿐이라서).

### 기존 문서와 다른 점

| 기존 문서 | 이번 요청 | 정리할 곳 |
| --- | --- | --- |
| F-PL-24: 만든 파일은 커밋하지 않음 | 셋팅이 된 다음에 작업(미커밋으로 남지 않게) | F-PL-24 또는 새 기능 명세 |
| F-PL-24: 기본 branch는 안내만, `rules/git-workflow.md` 2절 "문서에 적힌 branch를 기준으로 삼지 않는다" | branch가 체계 밖으로 새지 않게 | F-PL-24, `rules/git-workflow.md` |
| F-PL-24: GitLab 중심 | GitHub 과제(digital-world)도 다시 셋팅 | F-PL-24, `init.py` |

## 4. 요구

사용자가 말한 것입니다. 받는 쪽이 지켜야 합니다.

| ID | 요구 | 원문 근거 |
| --- | --- | --- |
| R1 | init이 커밋 방법·이슈 양식·MR 양식을 셋팅한다 | "커밋 방법과 이슈 템플릿, MR 템플릿 이런것들 만들려고 … init 을 만들게 된건데" |
| R2 | init이 hyunwoo·moduops 같은 구성으로 과제를 깐다 | "moduops 쪽과 hyunwoo 쪽 … 그런 구성으로 깔아놓고" |
| R3 | 과제 초기 셋팅과 AGENTS.md·CLAUDE.md 셋팅이 먼저 되고, 그 다음에 작업한다 | "초기 셋팅을 하고 그게 agents.md 건 claude.md 건 셋팅 된 다음" |
| R4 | 셋팅이 안 된 채로는 main에 바로 들어가거나 규칙 밖 branch가 생기지 않는다 | "지금처럼 main 에 막 들어가고, branch 도 막 이상하게 만들고 체계가 아예 없어지잖아" |
| R5 | 순서: hyunwoo/project 수정 → Plugin 갱신 → digital-world를 init으로 다시 셋팅 → 진행 중 branch를 규칙 형식으로 바꿈 | "hyunwoo/project 을 수정하자 … 브팬치의 작업 형식을 바꾸는걸로" |

## 5. 제안

작성 에이전트가 덧붙인 의견입니다. 사용자가 말한 것이 아니므로 워크 패키지 0단계의 단계 판단에서 "사용자가 만들어 온 안"으로 치지 않습니다. 0단계 검토자에게는 0절(원문)과 4절(요구)만 넘겨도 됩니다. 받는 쪽이 채택 여부를 판단합니다.

| ID | 제안 | 근거 |
| --- | --- | --- |
| P1 | 문서 저장소가 구현 저장소와 같으면 거부하고, 없으면 새 저장소를 만들게 안내한다 | 3절 digital-world·hyunwoo 비교 |
| P2 | init 산출물을 셋팅 issue·branch·MR로 올린다(merge는 사람) | R3, 3절 미추적 파일 |
| P3 | branch 전략을 질문으로 받아 채우고, 승인 뒤 `dev` 생성·기본 branch·보호 branch를 설정한다(GitHub·GitLab) | R4, hyunwoo 기본 `dev` |
| P4 | 이슈·MR 양식을 `.gitlab/` 또는 `.github/`에 설치한다(원본은 Plugin 템플릿) | R1, moduops `issue_templates` |
| P5 | hook에 보호 branch 직접 커밋 금지·branch 이름 검사를 더한다 | R4, 3절 hook 범위 |
| P6 | 다른 스킬 시작 때 셋팅 상태를 점검하고, 덜 됐으면 init으로 돌려보낸다 | R3·R4 |
| P7 | 하네스가 `python3` 대신 동작하는 Python을 찾는다(Windows) | 3절 `fixed_tag.sh` |
| P8 | 작업 폴더 도구(Orca 등)가 붙이는 branch 이름과 규칙이 다르면 마스터가 바꾼 뒤 시작한다(지시문 또는 P5 검사) | 3절 `mr-d4r6j/...` |

## 6. 지킬 원칙과 기준

| 문서 | 이 요청에서 특히 볼 점 |
| --- | --- |
| [작업 헌법](../../AGENTS.md) | 원칙 6(늘리기 전 3문), I6(과제 값은 설정 키로) |
| [STRUCTURE.md](../../STRUCTURE.md) | 셋팅 스킬은 0~9 밖. 불변 조건 추가면 ADR |
| [Git 작업 절차](../../rules/git-workflow.md) | 2절 기준 branch, 3절 branch 이름, merge는 사람 |
| [F-PL-24](../design/project-plugin/F-PL-24.md) | 바꿀 결정(커밋 안 함, branch 안내만)과 그대로 둘 것(승인 묶기 CP-29, 토큰 미출력 CP-17) |

## 7. 정할 것과 확인할 것

| 구분 | 질문 | 누가 | 영향 |
| --- | --- | --- | --- |
| 정할 것 | 1인 과제(digital-world)도 `dev`를 두나, 아니면 branch 전략을 질문으로 고르게 하나 | 사용자 | P3 범위, digital-world 재셋팅 |
| 정할 것 | digital-world 문서 저장소를 새 GitHub 저장소로 만드나 | 사용자 | P1, 원격 저장소 생성(⚠ 승인) |
| 정할 것 | 원격 설정(기본·보호 branch)을 init이 바꾸나, 명령만 안내하나 | 사용자 | P3, 승인 지점 |
| 정할 것 | init 강화로 할지(F-PL-24 수정), 별도 `project:setup`으로 나눌지 | 사용자 | 설계 대상, backlog 행 |
| 확인할 것 | GitHub에서 기본 branch·보호 규칙을 바꿀 권한이 쓰는 계정에 있는가 | 사용자 | P3 |

## 8. 받는 쪽에 드리는 요청

1. 위 현재 상황과 관련 문서를 먼저 확인하고, 사실이 다르면 알려 주세요.
2. 요구(R)를 모두 만족하는 방향을 제안해 주세요. 제안(P)은 채택 여부와 이유를 밝혀 주세요.
3. 정할 것은 선택지와 각각의 영향을 정리해 사용자에게 물어 주세요.
4. digital-world 재셋팅(R5)은 이 워크 패키지가 끝난 뒤의 작업으로 두고, 그때 필요한 순서를 착수안에 적어 주세요.

## 9. 워크 패키지 참고

범위, 산출물, slug, 단계는 워크 패키지 0단계가 착수안에서 다시 정합니다. 아래는 참고용입니다.

- slug 후보: `plugin-init-layout`
- 관련 기능: F-PL-24, F-PL-25, backlog "GitHub·GitLab 공통 과제 초기 설정"
