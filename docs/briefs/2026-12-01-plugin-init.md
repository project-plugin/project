# 설계 요청서: Plugin 초기 개발 셋팅 (새 과제에 규칙·규약을 깔아 주는 장치)

- 작성: 2026-12-01, 마스터 위임 작성 에이전트(Claude Sonnet 5.5, kimsj 대화)
- 넘기는 법: `/project:intake docs/briefs/2026-12-01-plugin-init.md`
- 과제 설정: `docs/project.toml`

## 0. 요청 원문

> (2026-12-01, plugin-0-9-0 진행 중 질문) 0.9.0 플러그인에 settings 들어가? 초기 개발 셋팅 해주는거?
>
> 예를 들자면 뭐랄까.. commit 메시지는 어떻게 보내고, 이슈는 어떻게 만들고, 이슈 만든다음 branch 는 어떻게 따고, issue 끝나면 뭐 그런 규칙 규약들
>
> 그럼 docs 에 들어있어야 하잖아. 그건 누가 만들어줘?
>
> 응 다음 후보로 적어 둬. 아 이거 필요한데 ㅋㅋㅋㅋㅋ
>
> (2026-12-01, plugin-0-9-0 닫은 뒤) 응 다음 시작해.

고친 이력:

## 1. 요약

새 과제를 시작할 때 "commit 메시지는 이렇게, issue는 이렇게 만들고, branch는 이렇게 따고, issue가 끝나면 이렇게" 같은 개발 규칙·규약이 과제 문서 저장소(docs)에 들어 있어야 합니다. 지금은 규칙 본문이 Plugin `rules/`에 있고, 과제 값 문서는 사람이 README 8단계를 손으로 따라 만듭니다. 이 셋팅을 해 주는 장치(스킬 등)를 Plugin에 만들어 달라는 요청입니다.

## 2. 배경과 목표

- 배경: 0.9.0 작업 중 사용자가 "초기 개발 셋팅은 누가 만들어 주나"를 물었고, 다음 Plugin 후보로 적어 두라고 한 뒤 0.9.0을 닫고 시작하라고 했습니다(원문).
- 최종 목표: 새 과제에서 commit·issue·branch·issue 종료 후 규칙 규약이 과제 docs에 들어가 있고, 그것을 만들어 주는 장치가 있습니다(원문 2~3번째 말).

## 3. 현재 상황

| 확인한 사실 | 출처 |
| --- | --- |
| "새 과제에 붙이기" 8단계가 전부 수동 안내다: project clone, `project.toml` 견본 복사, `user.toml`·`models.toml`, 그룹 유형 라벨 5개, `install.py`, 툴 연결, `.gitlab-ci.yml`, 도구 설치, (선택) 봇 토큰 | `project/README.md` "새 과제에 붙이기" |
| 자동인 것은 `install.py`뿐이다. `[workspace] repos` 저장소마다 `core.hooksPath`·`project.config`를 건다(git 저장소가 아니면 건너뜀, `--remove` 지원) | `project/harness/install.py` |
| 견본은 `project.toml`, `user.toml`, `models.toml`, `tone-and-manner.md`, `design-systems/`, `mockup/`이다. 과제 docs 문서(CLAUDE.md, AGENTS.md, SITEMAP.md, operations/*)의 견본은 없다 | `project/templates/` 목록 |
| 유형 라벨 `feature`·`bugfix`·`hotfix`·`docs`·`chore`는 그룹 라벨이며, 없는 이름을 넘기면 프로젝트 라벨이 새로 생기므로 먼저 만든다. 만드는 호출 형식이 규칙에 있다 | `project/rules/git-workflow.md` 1절 |
| 구현 저장소는 `.gitlab-ci.yml`에서 `ci/mr-body.yml`을 불러온다. 필요한 변수는 `PROJECT_PLUGIN_PATH`, `PROJECT_PLUGIN_REF`, `PROJECT_CI_RUNNER_TAG`다 | `project/ci/mr-body.yml` 머리말 |
| 과제 git 값 문서가 이미 있다: 호스트·그룹·기본 branch·branch 예·커밋 예·마일스톤·원장·merge. 규칙 본문은 링크만 한다 | `docs/operations/git-workflow.md` |
| 신원 값·clone 방법 문서가 있다 | `docs/operations/git-identity.md` |
| docs `CLAUDE.md`는 11줄이고 `@../project/AGENTS.md`, `@../project/rules/git-workflow.md`, `@AGENTS.md`, `@SITEMAP.md`, `@operations/git-workflow.md`를 불러온다. 구현 저장소(project-flow)의 `CLAUDE.md`는 같은 틀에 `@../docs/AGENTS.md`, `@../docs/operations/git-workflow.md`를 더한다 | `docs/CLAUDE.md`, `project-flow/CLAUDE.md` |
| 저장소별 지시 파일 현황: ax-model·ax-server·ax-ui·ontology·project-flow는 `AGENTS.md`+`CLAUDE.md`. project-management는 `AGENTS.md`만. project는 `AGENTS.md`만. `.gitlab-ci.yml`은 project-flow에만 있다 | 각 저장소 폴더 목록 |
| 이 과제 설정의 `[git] commit_pattern`, `identity`, `protected_branches`, `ledger_repo`와 `[verify]`, `[data] protected_globs`는 사람이 채운 값이다 | `docs/project.toml` |
| 스킬 목록은 intake, design, run, close, milestone, council, plan, ui-mockup, brief, integration-test이며 초기 셋팅 스킬은 없다 | `project/skills/`, `project/README.md` 스킬 표 |
| 확장 지점에 "과제 설정 키: 키 추가, Plugin은 키만 읽음(I6)"이 있다 | `project/STRUCTURE.md` 확장 지점 |
| 마스터가 같은 날 후보로 적어 둔 정리(가칭 `/project:init`, 건너뛰기·차이 보고)가 있다. 사용자 말이 아니다 | `.runs/plugin-feedback.md` "2026-12-01 다음 Plugin 후보: 초기 셋팅 스킬" |
| 매니페스트 버전 표기는 `plugin.json`에 `0.8.0`이다(README는 0.9.0이라 불린다) | `project/.claude-plugin/plugin.json` |

추정:
- `추정` 과제 docs 문서 견본이 없는 이유는 지금까지 과제가 하나(hyunwoo)라 필요가 없었기 때문입니다(견본 목록에서 확인, 이유는 미확인).
- plugin-0-9-0 회고 후보 9건은 `docs/plans/kimsj-2026-11-30-plugin-0-9-0.md` 9절 표에 있습니다(doc!74 merge `a9ab4cf`, 결정 "적기만"). 그중 ⑧이 이 요청입니다. follow-up project#54는 열려 있고 제목은 "화면 QA 잘린 영역 보임 계산과 기준 줄 백틱"입니다(AC7 칸반 조합 4·8 면제의 후속, AC11 precomposeunicode 전제 한 줄 덧붙임). (마스터가 0단계에서 확인해 고침)

### 기존 문서와 다른 점

| 기존 문서 | 이번 요청 | 정리할 곳 |
| --- | --- | --- |
| README "새 과제에 붙이기"는 사람이 8단계를 따르는 절차로 쓰였다 | 만들어 주는 장치를 요청한다 | `project/README.md`(안내를 장치 호출로 바꿀지) |
| `.runs/plugin-feedback.md` 정리는 "라벨·CLAUDE.md·.gitlab-ci.yml·docs 기본 문서를 한 번에"로 범위를 잡았다 | 사용자 원문 요구는 "규칙 규약이 docs에 들어가게 하는 것과 그걸 만드는 장치"까지다 | 0단계에서 범위를 다시 정함(P로 내림) |
| `docs/operations/git-workflow.md`에 "issue 끝난 뒤" 절차는 값 표의 "merge: 사람이 GitLab에서"뿐이고, 규칙 본문은 Plugin 쪽이다 | 원문은 "issue 끝나면"까지 docs에 있어야 한다고 본다 | 규칙을 docs에 복사할지 링크로 둘지는 정할 것 1 |

## 4. 요구

사용자가 말한 것입니다. 받는 쪽이 지켜야 합니다.

| ID | 요구 | 원문 근거 |
| --- | --- | --- |
| R1 | 새 과제의 초기 개발 셋팅을 다룬다 | "초기 개발 셋팅 해주는거?" |
| R2 | 개발 규칙·규약이 다뤄야 할 내용에 commit 메시지 보내는 법, issue 만드는 법, issue 만든 뒤 branch 따는 법, issue가 끝난 뒤 처리가 들어간다 ("그런 것들"이므로 이 밖에도 있을 수 있다) | "commit 메시지는…, 이슈는…, branch 는…, issue 끝나면 뭐 그런 규칙 규약들" |
| R3 | 그 규칙·규약이 과제 docs에 들어 있어야 한다 | "그럼 docs 에 들어있어야 하잖아" |
| R4 | 그것을 만들어 주는 장치가 있어야 한다(사람이 손으로 만드는 것에 맡기지 않는다) | "그건 누가 만들어줘?" |
| R5 | 이 일을 다음 Plugin 작업으로 시작한다 | "응 다음 시작해." |

## 5. 제안

작성 에이전트가 덧붙인 의견입니다. 사용자가 말한 것이 아니므로 워크 패키지 0단계의 단계 판단에서 "사용자가 만들어 온 안"으로 치지 않습니다. 0단계 검토자에게는 0절(원문)과 4절(요구)만 넘겨도 됩니다. 받는 쪽이 채택 여부를 판단합니다.

| ID | 제안 | 근거 |
| --- | --- | --- |
| P1 | 장치 형태는 사용자가 부르는 스킬(가칭 `/project:init`)로 한다 | 마스터 정리, 기존 스킬 중 겹치는 것이 없음(`skills/` 목록). 워크 패키지 단계가 아니라 과제당 한 번 하는 일 |
| P2 | 과제 docs 기본 문서(`CLAUDE.md`, `AGENTS.md`, `SITEMAP.md`, `operations/git-workflow.md`, `operations/git-identity.md`)의 견본을 `templates/`에 둔다. 값은 `project.toml`에서 채운다 | 견본이 없고 hyunwoo가 유일한 예(3절). 값이 이미 `[git]`에 있어 중복 입력이 없음 |
| P3 | `operations/git-workflow.md` 견본은 commit·issue·branch·종료 후를 한 장 흐름으로 보여 주고, 규칙 본문은 Plugin `rules/git-workflow.md`로 링크한다(복사하지 않음) | hyunwoo 문서가 이미 그 방식(3절), 원칙은 링크(`rules/engineering-principles.md`, I1 중복 금지 추정) |
| P4 | 이미 있는 파일은 덮지 않고 건너뛰며, 견본과의 차이만 보고한다 | 마스터 정리. 새 과제 중간에도 다시 부를 수 있게 함 |
| P5 | 장치가 `install.py` 호출, `user.toml`·`models.toml` 견본 복사, 그룹 유형 라벨 5개 생성(없을 때만), 저장소별 `CLAUDE.md`·`AGENTS.md` 생성, 구현 저장소 `.gitlab-ci.yml` 안내를 순서대로 맡는다 | README 8단계 중 수동 부분(3절). 원문 R1의 "초기 개발 셋팅"을 넓게 읽은 것이므로 범위는 정할 것 |
| P6 | GitLab 쓰기(라벨 만들기)는 하기 전에 만들 목록을 보여 주고 승인받는다 | 규칙에서 GitLab 쓰기는 마스터만 하고 사람 계정으로 하면 사람 작성물과 구분이 안 됨(`rules/git-workflow.md` 6절) |
| P7 | 작업 끝에 "무엇을 만들었고 무엇을 건너뛰었고 무엇이 사람 몫으로 남았는지" 표를 보고한다 | 마스터 정리의 "차이만 보고" |
| P8 | `.gitlab-ci.yml` 쓰기와 봇 토큰 키체인 단계는 장치가 대신하지 않고 안내만 한다 | 토큰 값을 어떤 파일에도 쓰지 않고 `!`로 넣을 수 없는 제약(README 8단계), CI는 runner 태그·ref 같은 이 GitLab 값이 필요 |

## 6. 지킬 원칙과 기준

| 문서 | 이 요청에서 특히 볼 점 |
| --- | --- |
| [Plugin 헌법](../../AGENTS.md)과 [STRUCTURE.md](../../STRUCTURE.md) | 새 수단이 가리킬 불변 조건·개념이 있는지, 3문(더하기 전 질문) |
| [엔지니어링 원칙](../../rules/engineering-principles.md) | 규칙을 한 곳에만 두기(견본이 규칙을 복사하지 않게), 구조 변경이면 ADR |
| [Git 작업 절차](../../rules/git-workflow.md) | 1절 라벨, 6절 누가 무엇을 쓰는지, 새 장치가 이 절차를 어기지 않기 |
| [Git 신원 원칙](../../rules/git-identity.md) | 신원 값 문서 견본에 개인 정보가 들어가지 않게 |
| [프로젝트 제약사항](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/constraints/project-constraints.md) | 비밀값·고객 데이터 금지. 견본·예시 값에 고객 값 없음 |
| [현재 hyunwoo git 규칙](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/operations/git-workflow.md) | 견본의 기준 예시 |

## 7. 정할 것과 확인할 것

| 구분 | 질문 | 누가 | 영향 |
| --- | --- | --- | --- |
| 정할 것 | 개발 규칙 본문을 과제 docs에 복사해 넣을까요, 아니면 값만 두고 Plugin 규칙을 링크할까요? (원문 "docs에 들어있어야")  | 사용자 | 규칙이 바뀔 때 과제 문서도 고쳐야 하는지, 단독으로 읽히는지 |
| 정할 것 | 대상은 새 과제만입니까, 이미 있는 과제를 견본과 맞춰 보는 점검도 합니까? | 사용자 | 건너뛰기·차이 보고의 크기, hyunwoo에 적용할지 |
| 정할 것 | 장치가 GitLab에 쓰는 것(그룹 라벨 만들기)을 해도 됩니까? 한다면 어느 계정으로, 사람이 먼저 목록을 승인합니까? | 사용자 | 라벨 단계 자동화 여부, 규칙 6절 |
| 정할 것 | 질문하며 진행합니까, 설정 파일 하나로 비대화형으로 돌립니까? | 사용자 | 스킬 모양, 시험 방법 |
| 정할 것 | 셋팅 범위는 docs 문서까지입니까, `install.py`·라벨·저장소 지시 파일·CI까지 포함합니까? | 사용자 | P5·P8의 채택 범위 |
| 정할 것 | follow-up project#54와 plugin-0-9-0 회고 후보 9건을 이번에 같이 합니까, 따로 둡니까? | 사용자 | 작업량·비용 상한 |
| 확인함 | follow-up project#54와 9절 후보 9건의 내용 | 마스터(0단계) | 4절에 적음(9절 표, project#54 제목) |
| 확인함 | `plugin.json` 0.8.0과 README 0.9.0 표기 | 마스터(0단계) | plugin-0-9-0 명세(F-PL-20~23)에 매니페스트 버전 올림이 없어 dev `ad148d5`에서도 0.8.0. 이번에 올릴지는 1단계 몫 |

## 8. 받는 쪽에 드리는 요청

1. 위 현재 상황과 관련 문서를 먼저 확인하고, 사실이 다르면 알려 주세요.
2. 요구(R)를 모두 만족하는 방향을 제안해 주세요. 제안(P)은 채택 여부와 이유를 밝혀 주세요.
3. 정할 것은 선택지와 각각의 영향을 정리해 사용자에게 물어 주세요.
4. 어떤 파일을 만들지, 스킬 이름, 있는 것을 건너뛰는 방식은 먼저 분석하고 제안해 주세요. 새 과제를 가정한 시험 방법(가짜 workspace)도 함께 제안해 주세요.

## 9. 워크 패키지 참고

범위, 산출물, slug, 단계는 워크 패키지 0단계가 착수안에서 다시 정합니다. 아래는 참고용입니다.

| 항목 | 내용 |
| --- | --- |
| slug 후보 | `plugin-init` |
| 범위 후보 | 다루는 것: 과제 docs 규칙·규약 문서 견본, 만들어 주는 장치, README 안내 갱신. 다루지 않는 것: 구현 저장소 코드, 봇 토큰 값 |
| 산출물 후보 | 스킬 `project/skills/init/`(가칭), `project/templates/` 견본, README 갱신 |
| 관련 영역·저장소 | project(Plugin), docs(시험·기준 예시) |
| 화면 여부 | 없음 |
| 기존 시안 | 없음 |
| 새로 정할 것 | 새 스킬·견본 추가가 구조 변경(ADR)인지는 3문으로 0단계에서 판단 |
