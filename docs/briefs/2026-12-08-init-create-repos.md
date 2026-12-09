# 설계 요청서: init이 group·저장소가 없으면 승인받고 만들고 clone까지 한다

- 작성: 2026-12-08, kimsj (작성 에이전트 Opus 5.5)
- 넘기는 법: `/project:council docs/briefs/2026-12-08-init-create-repos.md` (Plugin 워크 패키지는 group 분리 착수안 5 뒤에 쓸 수 있음. 그 전이면 council L2 → issue → MR)
- 과제 설정: `docs/project.toml`
- 앞선 문서: [group 분리 요청서](2026-12-08-plugin-group-layout.md), [ADR-021](../adr/ADR-021-plugin-group-docs-repo.md), [ADR-020](../adr/ADR-020-plugin-host-adapter-and-setup-writes.md)

## 0. 요청 원문

> 자 이부분에 대해서 생각해보자. project plugin 은 지금은 레포에 넣지만, 설치만 되면되. 그럼 내가 group 에서 init 을 누르면 docs 의 새로운 레포를 만들어야 하나? 아니면 내가 docs 레포를 만들고 init 을 만들어야 하나.. 내가 어떤 작업을 하려고 프로젝트를 만든 다음 거기에 초기 설정을 잡고 싶은데 어떻게 해야 할지 모르겠네..

(작성 에이전트가 지금 순서(사람이 group·저장소 생성과 clone → init)와 중간안(없으면 init이 쓰기 계획에 넣고, 승인하면 만들고 clone까지)을 보인 뒤)

> 너가 권장하는 걸로 만들어보자. 지금 방법론을 말하는거라..

(정할 것 질문 뒤)

> 아니 init 이 group 까지 만들지마. 사람이 만들어야지.

> docs 저장소만 만들고, 관련 계약 등 초기 셋팅만 넣어줘. 다음 예를 들어 moduops 보면 같은 경우, context 가 docs 가 될꺼고, 그 docs 를 각 레포가 참조해서 볼 수 있게 해야지. 보면 내가 순서를 만들면 group 를 만들고, docs 를 init 으로 만들었어. 그 다음 다른 레포를 만들게 될 때, docs 를 참고해서 개발 규칙을 따르자고 한다면 되는거지?

> 응 열어놔. (질문: 연결 방법은 `/project:init` 재호출인가, 공개 범위는 private인가 → 확인 질문 답: "사내 공개(internal)")

> (2026-12-09, Plugin clone이 PC 어딘가에 하나 있어야 한다는 설명에) 이상한게, 다른 플러그인들은 clone 까지 안해도 되잖아. / R1 → "(a) hook 방식을 바꿔야지." / "clone 하지 말고, 플러그인 업뎃이 되어야 하는데"

고친 이력:
- 2026-12-09 Plugin clone 없이 툴 설치·업데이트만으로 init·hook이 동작해야 한다. hook 방식을 바꾼다 → R11, 3절 "기존 문서와 다른 점" clone 행
- 2026-12-08 나중에 만든 코드 저장소는 `/project:init` 재호출("새 저장소 연결")로 docs에 붙인다. 새 docs 저장소 공개 범위는 사내 공개(internal) → R9·R10
- 2026-12-08 init이 만드는 저장소는 docs 저장소 하나. docs에 계약 등 초기 셋팅을 넣음. 나중에 만드는 코드 저장소가 docs를 참조하게 연결 → R6~R8, 7절 범위 질문 답
- 2026-12-08 group은 사람이 만든다. init은 group을 만들지 않는다 → R5, P2 수정, 7절 group 질문 답

## 1. 요약

지금 init은 group·저장소를 만들지 않고 clone도 하지 않습니다. 사람이 GitLab에서 group과 docs·구현 저장소를 만들고 workspace에 clone한 뒤에야 init을 부를 수 있습니다. 처음 쓰는 사람은 이 순서를 모릅니다. init이 **group·docs 저장소(와 구현 저장소)가 없으면 쓰기 계획에 넣고, 사람이 승인하면 만들고 workspace에 clone까지** 하도록 바꿉니다. 승인은 지금의 계획 → 승인 값 → 실행 절차를 그대로 씁니다.

## 2. 배경과 목표

- 배경: Plugin group(`project-plugin`)을 셋팅하면서 사용자가 "프로젝트를 만든 다음 초기 설정을 어떻게 잡아야 할지 모르겠다"고 했습니다. 방법론(새 과제 시작 순서)의 빈 곳입니다.
- 최종 목표: Plugin만 설치된 상태에서, 빈 workspace 폴더에서 `/project:init` 한 번(질문 답 → 계획 승인)으로 group·저장소·clone·체계 셋팅까지 끝납니다(ADR-021 결정 1·R8의 "Plugin 설치 → 과제 group에 맞게 구성 → 진행").

## 3. 현재 상황

| 확인한 사실 | 출처 |
| --- | --- |
| init은 저장소를 만들지 않는다고 정했다: "저장소 생성은 하지 않음" | `docs/adr/ADR-020-plugin-host-adapter-and-setup-writes.md` 결과 절 |
| 문서 저장소 폴더가 없거나 git이 아니면 시작하지 않는다(exit 2 `문서 저장소 폴더 없음`·`문서 저장소가 git 아님`). 구현 저장소 폴더가 없으면 `사람 몫 <이름>: 폴더 없음 (clone 필요)` | `tools/init/init.py:183`, `:584`, `:439-441` |
| 스킬은 workspace와 문서 저장소 폴더를 먼저 묻고, 호스트는 문서 저장소 `origin`으로 정한다(묻지 않음) | `skills/init/SKILL.md:8`, `:25` |
| 원격 쓰기(라벨·첫 커밋·`dev`·기본 branch·보호·셋팅 issue/MR)는 1회차에 계획 줄과 `승인 값:`을 내고, 2회차 `--approve <값>`이 다시 계산한 값과 같을 때만 실행한다 | `docs/design/project-plugin/F-PL-26.md` 3.3·3.4 |
| 호스트 차이는 어댑터 표(`tools/init/hosts.py` `GitLab`·`GitHub`) 안에만 둔다 | F-PL-26 3.1, ADR-020 결정 1 |
| 2026-12-08 마스터가 GitLab API로 group(`POST groups`)과 저장소(`POST projects`, `namespace_id`)를 만들었다. 사용자 계정(kimsj)으로 최상위 group 생성이 됐다 | group 분리 요청서 고친 이력, `project-plugin`(id 1855), `project-plugin/docs`(id 1239) |
| GitLab 사용자 공간(`kimsj`)은 group이 아니라 하위 group·group 마일스톤이 없다 | `glab api namespaces/kimsj` → `kind: user` |

추정:
- `추정` GitHub는 REST API로 organization을 만들 수 없다(웹에서만, GHES 관리자 API 제외). 저장소는 `POST orgs/<org>/repos`·`POST user/repos`로 만들 수 있다. 확인 필요.
- `추정` GitLab 하위 group 생성(`POST groups`, `parent_id`)은 상위 group에서 Maintainer 이상 권한이 필요하고, 사내 GitLab 설정에 따라 최상위 group 생성이 막힐 수 있다.

### 기존 문서와 다른 점

| 기존 문서 | 이번 요청 | 정리할 곳 |
| --- | --- | --- |
| ADR-020 결과 "저장소 생성은 하지 않음", 되돌리는 비용 근거 | 승인 뒤 group·저장소를 만듦 | 새 ADR 또는 ADR-020 개정 |
| F-PL-26 시작 조건: 문서 저장소 폴더 없음 → exit 2 | 없으면 계획에 넣음 | F-PL-26(또는 새 명세) |
| init 도구는 자기가 든 폴더가 git clone이 아니면 `Plugin이 git clone 아님`으로 멈추고, 저장소마다 `core.hooksPath`가 `<Plugin clone>/harness/hooks`를 가리킨다(툴 캐시 사본을 가리키면 업데이트 때 경로가 바뀌어 hook이 깨진다는 이유, `tools/init/init.py:72-78`, `skills/init/SKILL.md:10`, `README.md:53`) | clone 없이 설치·업데이트만으로 init·hook이 동작(R11) | F-PL-24·25·26, hook 설치 방식, README 설치 안내 |
| 스킬: 호스트는 문서 저장소 `origin`으로 정함 | 저장소가 없으면 `origin`도 없음 → 호스트·group을 다른 곳에서 얻어야 함 | `skills/init/SKILL.md`, F-PL-26 3.1 |

## 4. 요구

| ID | 요구 | 원문 근거 |
| --- | --- | --- |
| R1 | Plugin은 설치만 되어 있으면 된다. 새 과제를 시작할 때 Plugin 저장소를 과제 workspace에 둘 필요가 없다 | "project plugin 은 지금은 레포에 넣지만, 설치만 되면되" |
| R2 | 새 과제를 만든 다음 초기 설정을 잡는 방법이 분명해야 한다. 사람이 docs 저장소를 먼저 만들어야 하는지 init이 만드는지 헷갈리지 않아야 한다 | "docs 의 새로운 레포를 만들어야 하나? 아니면 내가 docs 레포를 만들고 init 을 만들어야 하나", "어떻게 해야 할지 모르겠네" |
| R3 | 작성 에이전트 권장안으로 만든다: (사람이 만든 group 안에) docs 저장소(와 구현 저장소)가 없으면 init이 쓰기 계획에 넣고, 승인하면 만들고 clone까지 한다 | "너가 권장하는 걸로 만들어보자" |
| R4 | 이것은 방법론(새 과제 시작 순서) 변경으로 다룬다 | "지금 방법론을 말하는거라.." |
| R6 | init이 만드는 저장소는 docs 저장소 하나다. 코드 저장소는 만들지 않는다 | "docs 저장소만 만들고" |
| R7 | 새 docs 저장소에 계약 등 초기 셋팅을 넣는다(규칙 사본만이 아니라 과제 문서 뼈대) | "관련 계약 등 초기 셋팅만 넣어줘" |
| R8 | 순서는 ① 사람이 group 생성 ② init으로 docs 생성·셋팅 ③ 나중에 코드 저장소를 만들면 그 저장소가 docs를 참조해 개발 규칙을 따른다. 예: ModuOps는 `context` 저장소가 docs 역할 | "group 를 만들고, docs 를 init 으로 만들었어. 그 다음 다른 레포를 만들게 될 때, docs 를 참고해서 개발 규칙을 따르자고 한다면 되는거지?", "moduops … context 가 docs 가 될꺼고" |
| R9 | 나중에 만든 코드 저장소는 `/project:init`을 다시 불러 docs에 연결한다(`[workspace] repos` 추가, 연결 파일, hook) | "응" (연결 방법 질문에) |
| R10 | init이 만드는 docs 저장소의 공개 범위는 사내 공개(GitLab `internal`)다. GitHub에는 internal이 없어 private | "열어놔" → 확인 답 "사내 공개(internal)" |
| R5 | init은 group을 만들지 않는다. group은 사람이 만든다. init이 만드는 것은 그 group 안의 저장소뿐이다 | "init 이 group 까지 만들지마. 사람이 만들어야지" |
| R11 | Plugin clone이 PC 어디에도 없어도 된다. 툴에 Plugin을 설치하고 툴의 Plugin 업데이트로 새 판을 받는 것만으로 init과 git hook이 동작해야 한다. 이를 위해 hook을 두는 방식을 바꾼다 | "다른 플러그인들은 clone 까지 안해도 되잖아", "(a) hook 방식을 바꿔야지", "clone 하지 말고, 플러그인 업뎃이 되어야 하는데" |

## 5. 제안

작성 에이전트 의견입니다. 사용자가 말한 것이 아니므로 0단계 단계 판단에서 "사용자가 만들어 온 안"으로 치지 않습니다. 받는 쪽이 채택 여부를 판단합니다.

| ID | 제안 | 근거 |
| --- | --- | --- |
| P1 | 저장소가 없을 때 호스트·group은 질문 답(`[git] host`·`group`)에서 얻는다. 지금은 `origin`으로 판정하므로, `origin`이 생긴 뒤(clone 뒤)에는 기존 판정과 대조한다 | F-PL-26 3.1, 3절 다른 점 3행 |
| P2 | 생성 대상은 사람이 만든 group 안에서 `[workspace] repos` 중 없는 저장소로 한정한다. group이 없으면 `사람 몫 group 만들기`로 멈춘다 | ADR-021 결정 1, 3절 추정 2 |
| P3 | GitHub는 organization을 만들지 않고(사람 몫), 저장소 생성만 계획에 넣는다 | 3절 추정 1, R3(group 단위) |
| P4 | 새로 만드는 docs 저장소는 빈 저장소로 만들고(공개 범위는 R10), 첫 커밋·`dev`·보호는 지금 3.4 순서(빈 저장소 첫 커밋 경로, F-PL-26 AC8)를 그대로 탄다 | F-PL-26 3.4·AC8 |
| P5 | 생성·clone은 2회차 쓰기 순서의 맨 앞에 두고, 생성 실패 시 그 저장소의 나머지 쓰기 0(지금 실패 전파 규칙) | F-PL-26 AC12 |
| P6 | README "새 과제에 붙이기"를 "빈 폴더에서 `/project:init`"으로 줄이고, 이미 만든 저장소가 있으면 그대로 쓰는 길을 함께 적는다 | R2 |

## 6. 지킬 원칙과 기준

| 문서 | 이 요청에서 특히 볼 점 |
| --- | --- |
| [AGENTS.md](../../AGENTS.md) 원칙 3 | 저장소 생성은 되돌리기 어려움 → ⚠ 사람 승인(계획에 보이고 승인 값으로 묶음) |
| [ADR-020](../adr/ADR-020-plugin-host-adapter-and-setup-writes.md) | "저장소 생성 안 함" 결정을 바꾸는 이유와 되돌리는 비용을 새 ADR에 |
| [F-PL-26](../design/project-plugin/F-PL-26.md) 3.1·3.3·3.4·3.6 | 어댑터 표 안에만 호스트 차이, 승인 값 계산, 쓰기 순서, 다시 돌리기 |
| [rules/engineering-principles.md](../../rules/engineering-principles.md) 8절 | 계약 의미 변경 → ADR |

## 7. 정할 것과 확인할 것

| 구분 | 질문 | 누가 | 영향 |
| --- | --- | --- | --- |
| ~~정할 것~~ | ~~생성 범위~~ → R6: docs 저장소만 | - | - |
| ~~정할 것~~ | ~~group 생성~~ → R5: 사람이 만듦 | - | - |
| ~~정할 것~~ | ~~공개 범위~~ → R10: internal | - | - |
| ~~정할 것~~ → R9 | 나중에 만든 코드 저장소를 docs에 붙이는 방법: `/project:init`을 다시 불러 "새 저장소 연결"(`[workspace] repos`에 추가 + `CLAUDE.md`·`AGENTS.md` + hook)로 할지, 다른 방법인지 | 사용자 | R8 ③의 실제 절차 |
| 확인할 것 | 지금 init은 docs에 `CLAUDE.md`·`AGENTS.md`·`SITEMAP.md`·`operations/git-workflow.md`·`work-method/`만 쓰고, `[docs]`의 constraints·design·contracts·adr 등 폴더는 만들지 않는다(없는 경로는 사람 몫 줄) | 받는 쪽 | R7 범위 |
| 확인할 것 | GitHub API로 organization을 만들 수 있는가 | 받는 쪽(GitHub 문서) | P3 |
| 확인할 것 | 사내 GitLab에서 하위 group 생성에 필요한 권한, 최상위 group 생성 제한 여부 | 받는 쪽(GitLab 문서·관리자 설정) | P2 |

## 8. 받는 쪽에 드리는 요청

1. 위 현재 상황과 관련 문서를 먼저 확인하고, 사실이 다르면 알려 주세요.
2. 요구 R1~R4를 모두 만족하는 방향을 제안해 주세요. 제안 P는 채택 여부와 이유를 밝혀 주세요.
3. 정할 것은 선택지와 각각의 영향을 정리해 사용자에게 물어 주세요.
4. group 분리 착수안 5(Plugin group init)를 이 기능 전에 지금 init으로 할지, 이 기능을 만든 뒤 그것으로 할지 순서 의견도 주세요.

## 9. 워크 패키지 참고

| 항목 | 내용 |
| --- | --- |
| slug 후보 | `init-create-repos` |
| 범위 후보 | 다루는 것: init 시작 조건·질문·쓰기 계획에 group·저장소 생성과 clone 추가, 어댑터 표, 명세·ADR·README / 다루지 않는 것: GitHub organization 생성, 상위 group 생성, 저장소 삭제 |
| 산출물 후보 | 새 ADR, F-PL-26 개정(또는 새 F-PL), `tools/init/`, 테스트, README "새 과제에 붙이기" |
| 관련 영역·저장소 | project(Plugin) |
| 화면 여부 | 없음 |
| 기존 시안 | 없음 |
| 새로 정할 것 | init 계약 의미 변경(저장소 생성), ADR-020 결정 일부 되돌림 |
