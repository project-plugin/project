# 설계 요청서: 규칙은 프로젝트 group의 docs 저장소 하나에, Plugin도 개인 group으로 나눔

- 작성: 2026-12-08, kimsj (작성 에이전트 Opus 5.5)
- 넘기는 법: `/project:council docs/briefs/2026-12-08-plugin-group-layout.md` (지금 Plugin 저장소에는 워크 패키지가 없음. 이 요청이 끝나면 Plugin도 워크 패키지를 쓰게 됨)
- 과제 설정: `docs/project.toml`
- 앞선 요청서: [2026-12-08-plugin-evaluation.md](2026-12-08-plugin-evaluation.md), 회의 [report.md](../meetings/2026-12-08-plugin-evaluation/report.md)

## 0. 요청 원문

(평가 회의 뒤 대화. 사용자 말만 옮김)

> 플러그인을 배포할 때, docs 나 이런건 필요 없지 않을까 싶기도 하고. 크흠..

> 이렇게 하자. 우리가 정해야할 규칙 이런건, 사실 각 레포 안에 들어가는 docs 가 아니라, group 단위로 넣는걸로 하자. 이거 이야기 좀 해봐야 겠는데.. 지금 project 플러그인도 사실 group 으로 만들어서.

> 응 맞아. Gitlab 은 group 단위 / github 은 orgnization 단위. 이렇게 두는게 맞고, 각 레포는 하나의 docs 레포를 보는게 맞아. 안그러면 각 레포별 규칙/규약을 다 설정 해야해. 맞아. 잠깐만 group 단위라는게 https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo 이렇게 까지 들어간 각 프로젝트별 group 인거야. 즉, ai-group 혹은 ai-intelligent 그룹이 아니라 hyunwoo 그룹에 들어가야하는거야.

> 아 설계 문서들을 넣을지 부분도 각자 플러그인마다 다른거 같다. 음..

> plugin group 는 개인 group 으로 하고, (1) 로 하자. orgnization 은 일단 github 은 나만 사용할 꺼니까, 1 depth 면 되.

("(1)"은 작성 에이전트가 낸 선택지 ① "전부 docs 저장소로 옮김: 배포 저장소에는 사용 안내(README)만"이다.)

(이름 후보를 본 뒤)

> 아냐 지금처럼 project 로 쓰자. project-plugin 그룹으로 가고, kimsj 개인 그룹으로 만들어. 그게 맞을듯.

고친 이력:
- 2026-12-08 Plugin 이름은 `project` 그대로 둔다(이름 변경 안 함). Plugin group 이름은 `project-plugin`, 사용자(kimsj) 개인 소유로 만든다 → R4·R6, 7절 정할 것 1 답
- 2026-12-08 저장소별 issue·MR 양식은 깔지 않음(사용자 "후자야") → R10
- 2026-12-08 사용자 "응 3으로 해. … 현우쪽 doc 에 plugin 관련 경로가 들어가 있는거면 이제 빼야 하긴해. … 이젠 플러그인만 설치하고 각 레포에 맞게 구성한 다음 진행하는 편이 좋겠어." → docs 이력은 ③(마지막 상태 복사 + 원본 위치 링크), R7·R8 추가, 저장소별 양식 질문을 7절에 추가
- 2026-12-08 사용자 "project, docs로 하고 kimsj/project는 이전해. 레포가 2개인거야." → 마스터가 실행: `kimsj/project`(id 1060)를 `project-plugin/project`로 이전(옛 경로 리다이렉트 확인), 빈 `project-plugin/docs`(id 1239, private) 생성, 로컬 `origin`을 새 주소로 바꿈. docs 내용 이동·코드의 옛 주소 정리는 아직 안 함

## 1. 요약

규칙·규약·제약은 저장소마다 두지 않고, **프로젝트별 맨 아래 group**(GitLab, 예: `ai-group/ai-intelligent/hyunwoo`) 또는 **organization**(GitHub, 1단계) 안의 **docs 저장소 하나**에 둡니다. 같은 group의 모든 저장소는 그 docs 저장소를 봅니다. project Plugin도 같은 구조를 따릅니다. 사용자 개인 group 안에 배포용 Plugin 저장소와 docs 저장소를 따로 두고, 지금 Plugin 저장소 `docs/`에 있는 것은 **전부** docs 저장소로 옮깁니다. 배포 저장소에는 사용 안내(README)만 남깁니다.

## 2. 배경과 목표

- 배경: 평가 회의(2026-12-08)에서 Plugin 자신의 변경 경로가 고객 과제와 달라 길 안내가 어긋난 것이 blocker로 나왔습니다. 배포할 Plugin 저장소에 작업 기록 271개 파일이 들어 있다는 문제도 나왔습니다.
- 최종 목표: 고객 과제와 Plugin이 같은 구조(group 하나 = docs 저장소 하나 + 구현 저장소들)를 갖고, Plugin 배포본에는 설계·회의·기록이 없습니다.

## 3. 현재 상황

| 확인한 사실 | 출처 |
| --- | --- |
| 고객 과제는 이미 group당 docs 저장소 하나 구조다. init이 docs 저장소에 `project.toml`·`work-method/` 사본을 깔고, 구현 저장소의 `CLAUDE.md`는 그 사본을 불러오기만 한다. 각 저장소의 `git config project.config`가 docs 저장소의 `project.toml`을 가리킨다 | `skills/init/SKILL.md`, `tools/init/init.py` 39~43행, 커밋 `b1364a7` |
| `[git] group`에는 맨 아래 group 전체 경로가 들어간다(예: hyunwoo 과제 기록 주소 `ai-group/ai-intelligent/hyunwoo/doc`) | `docs/design/project-plugin/observations.md` 증거 위치 열 |
| Plugin은 2026-12-07(#68)에 docs를 Plugin 저장소 안 `docs/`로 옮겼다. `[git] group = "kimsj"`, 저장소 하나, 설정은 `docs/project.toml`이다 | 커밋 `e1df7b4`, `docs/README.md`, `docs/project.toml` |
| Plugin `docs/`는 271개 파일이다: meetings 170, design 69, plans 11, briefs 9, adr 7, contracts 2 (+ project.toml·README·SITEMAP) | `find docs -type f` 2026-12-08 |
| 비교한 플러그인은 모두 사용 안내를 배포 저장소에 둔다. 설계 문서는 EGM(`docs/designs/`)·Spec Kit(`design/`)은 넣고 pstack(`docs/guide/`만)·BMAD는 넣지 않는다. 회의록·실행 기록을 배포 저장소에 둔 곳은 없다 | 2026-12-08 clone(`plugin-facts.md` 조사 때) |
| Plugin 하네스·도구·테스트 중 `docs/project.toml`·`docs/design`·`"docs"`를 글자로 쓰는 파일이 15개 있다(`harness/install.py`, `_config.py`, `fixed_tag.sh`, `tools/init/init.py`, `tools/plan/config.py`, 테스트 여럿) | grep 2026-12-08 |
| 평가 회의 후속 A(길 안내 수정)는 로컬에만 있고 올리지 않았다. 그 안의 "이 Plugin 자체를 고친다" 행과 `docs/README.md` 두 줄은 이 요청에 따라 바뀐다 | `git status`, 리포트 후속 작업 A |

| `kimsj`는 GitLab에서 group이 아니라 사용자 공간이다(`kind: user`). 지금 Plugin 원격은 `kimsj/project` | `glab api namespaces/kimsj` 2026-12-08, `git remote get-url origin` |

추정:
- `추정` 사용자 공간 아래에는 하위 group을 만들 수 없어 `kimsj/project-plugin` 같은 group 경로는 안 된다. 그래서 `project-plugin`은 최상위 group(소유자 kimsj)으로 만들어야 한다. 사내 GitLab이 최상위 group 생성을 막아 두었는지는 확인하지 않았다. 워크 패키지는 group 마일스톤을 쓰므로(`milestone/README.md` 구조 표) 사용자 공간에 저장소 둘만 두는 방식은 맞지 않는다.
- `추정` 위 15개 파일의 상당수는 고객 배치(`../docs/project.toml` 기본값 등)를 가리키는 것이라 Plugin 분리와 무관하다. 파일마다 확인이 필요하다.

### 기존 문서와 다른 점

| 기존 문서 | 이번 요청 | 정리할 곳 |
| --- | --- | --- |
| #68(`e1df7b4`), `docs/README.md` "Plugin에는 마일스톤·워크 패키지가 없다" | Plugin도 group의 docs 저장소를 쓰고 워크 패키지를 씀 | `docs/README.md`(옮겨 갈 docs 저장소의 README), ADR |
| 평가 리포트 결정 질문 3 결론 ① "council + issue → MR" | Plugin이 일반 과제 구조가 되면 일반 절차(init·워크 패키지)를 그대로 씀 | 평가 리포트 |
| 평가 리포트 후속 A의 Plugin 행·`docs/README.md` 두 줄 | 이 요청이 정해지면 빼거나 바꿈 | 후속 A |

## 4. 요구

| ID | 요구 | 원문 근거 |
| --- | --- | --- |
| R1 | 규칙·규약·제약은 저장소마다 두지 않고 group 단위 docs 저장소 하나에 둔다. 같은 group의 각 저장소는 그 docs 저장소 하나를 본다 | "각 레포는 하나의 docs 레포를 보는게 맞아. 안그러면 각 레포별 규칙/규약을 다 설정 해야해" |
| R2 | 단위는 GitLab은 **프로젝트별 맨 아래 group**(예: `ai-group/ai-intelligent/hyunwoo`)이다. 상위 group이 아니다 | "ai-group 혹은 ai-intelligent 그룹이 아니라 hyunwoo 그룹에 들어가야하는거야" |
| R3 | GitHub는 organization 단위이고 1단계면 된다(사용자 혼자 씀) | "orgnization 은 일단 github 은 나만 사용할 꺼니까, 1 depth 면 되" |
| R4 | project Plugin도 group으로 만든다. 사용자 개인 group에 둔다 | "project 플러그인도 사실 group 으로 만들어서", "plugin group 는 개인 group 으로 하고" |
| R5 | Plugin 배포 저장소에는 docs를 두지 않는다. 지금 `docs/`는 전부 docs 저장소로 옮기고 배포 저장소에는 사용 안내(README)만 남긴다 | "배포할 때, docs 나 이런건 필요 없지", "(1) 로 하자" |
| R7 | hyunwoo doc 저장소에 남은 Plugin 관련 경로는 뺀다 | "현우쪽 doc 에 plugin 관련 경로가 들어가 있는거면 이제 빼야 하긴해" |
| R8 | 앞으로는 Plugin만 설치하고, 각 과제(group)에 맞게 구성한 다음 진행한다 | "이젠 플러그인만 설치하고 각 레포에 맞게 구성한 다음 진행하는 편이 좋겠어" |
| R9 | docs를 옮길 때 git 이력은 다시 쓰지 않는다. 마지막 상태를 복사하고 원본 위치(hyunwoo doc `77de2b0` 이전, `project-plugin/project` 이동 직전 커밋)를 README에 링크한다 | "응 3으로 해" |
| R10 | init은 구현 저장소마다 issue·MR 양식(`.gitlab/…`·`.github/…`)을 깔지 않는다. issue·MR은 늘 마스터가 Plugin 원본 양식으로 만든다. 저장소에는 규칙 연결 파일(`CLAUDE.md`·`AGENTS.md`)만 둔다 | "후자야" (질문: 사람이 웹 화면에서 issue·MR을 직접 여는 일이 있나 / 늘 AI가 만드나) |
| R6 | Plugin 이름은 `project` 그대로 둔다. Plugin group 이름은 `project-plugin`이고 kimsj 개인 소유다 | "지금처럼 project 로 쓰자. project-plugin 그룹으로 가고, kimsj 개인 그룹으로 만들어" |

## 5. 제안

작성 에이전트 의견입니다. 사용자가 말한 것이 아니므로 0단계 단계 판단에서 "사용자가 만들어 온 안"으로 치지 않습니다. 받는 쪽이 채택 여부를 판단합니다.

| ID | 제안 | 근거 |
| --- | --- | --- |
| P1 | 옮긴 뒤 Plugin group에 init을 그대로 돌려 셋팅한다(docs 저장소 = 새 저장소, 구현 저장소 = Plugin 저장소). 그러면 Plugin 전용 예외가 없어진다 | R1·R4, 평가 회의 쟁점 1 |
| P2 | docs 저장소로 옮길 때 git 이력을 가져갈지 정한다(이력 보존 이동 vs 마지막 상태 복사 + 원본 커밋 링크). #68은 옮길 때 원본 커밋(`77de2b0`)을 링크하는 방식을 썼다 | `docs/README.md` "옮겨 온 내력" |
| P3 | 회의 폴더의 멤버 원문(예: `2026-11-16` 폴더의 원문 수십 개)은 지금 규칙("회의 폴더에는 요약만 커밋")과 다르다. 옮기면서 그대로 둘지 정한다 | `council/minutes.md` 원문 절, `docs/meetings/2026-11-16-plugin-borrow-pstack-egm/` |
| P4 | 후속 A는 Plugin 행과 `docs/README.md` 두 줄을 빼고 먼저 올린다(입구 표·brief 넘기는 법은 이 요청과 무관하게 맞음) | 리포트 후속 A, 3절 마지막 행 |

## 6. 지킬 원칙과 기준

| 문서 | 이 요청에서 특히 볼 점 |
| --- | --- |
| [STRUCTURE.md](../../STRUCTURE.md) I6·I1 | Plugin 폴더에 과제 고유 값을 넣지 않음, 원본은 한 곳에만 |
| [AGENTS.md](../../AGENTS.md) "이 폴더를 고칠 때" | 과제 고유 값(저장소 주소, 계정)은 Plugin이 아니라 `project.toml`에 |
| [rules/engineering-principles.md](../../rules/engineering-principles.md) 8절 ADR | 저장소 경계 변경이라 ADR 대상 |
| [council/README.md](../../council/README.md) ⚠ 승인 | 저장소 생성·파일 대량 이동·원격 셋팅은 되돌리기 어려움 |

## 7. 정할 것과 확인할 것

| 구분 | 질문 | 누가 | 영향 |
| --- | --- | --- | --- |
| 정할 것 | ~~Plugin group 경로~~ → `project-plugin`, kimsj 개인 소유(R6). 남은 것: 두 저장소 이름은? (예: `project`·`docs`) | 사용자 | 설치 경로, `[git] group`, 원격 URL(`PLUGIN_URL` 등) |
| ~~정할 것~~ | ~~docs git 이력~~ → R9(③ 복사 + 원본 링크) | - | - |
| ~~정할 것~~ → R10 (깔지 않음) | init이 저장소마다 까는 issue·MR 양식(`.gitlab/issue_templates/*.md`, `merge_request_templates/default.md`)을 계속 깝니까? 사내 GitLab은 17.3.7 CE라 group 단위 양식(`file_template_project_id`)이 없어, GitLab 화면에서 양식을 고르려면 저장소마다 있어야 한다. 반면 issue·MR은 마스터가 쓰므로 Plugin 원본 양식을 직접 쓰면 저장소마다 둘 필요가 없다 | 사용자 | init이 구현 저장소에 쓰는 파일, `tools/init/hosts.py` forms |
| ~~정할 것~~ | ~~저장소 이전 여부~~ → 이전함(`project-plugin/project`), docs 저장소 `project-plugin/docs` 만듦 | - | 남은 일: 코드·문서의 옛 주소(`tools/init/init.py` `PLUGIN_URL`, `docs/project.toml` `[git] group`, 고객 과제 `work-method/` 사본 링크) 정리 |
| ~~확인할 것~~ | ~~최상위 group 생성 가능 여부~~ → 2026-12-08 사용자 지시("너가 만들수 있잖아 만들어")로 마스터가 만듦: `project-plugin`(id 1855, private, 저장소 없음) | - | R6 |
| 확인할 것 | GitHub organization 1단계에서 init·게이트가 지금 구조로 도는가 | 받는 쪽 | R3 |
| 확인할 것 | `docs/`를 글자로 쓰는 하네스·도구·테스트 15개 파일 중 Plugin 분리로 바뀌어야 하는 것 | 받는 쪽 | 구현 범위 |

## 8. 받는 쪽에 드리는 요청

1. 현재 상황과 관련 문서를 먼저 확인하고, 사실이 다르면 알려 주세요.
2. 요구 R1~R5를 모두 만족하는 방향을 제안해 주세요. 제안 P는 채택 여부와 이유를 밝혀 주세요.
3. 정할 것은 선택지와 각각의 영향을 정리해 사용자에게 물어 주세요.
4. 되돌리기 어려운 단계(저장소 생성·이동, 원격 셋팅)는 영향 목록을 보이고 ⚠ 승인을 받아 주세요.

## 9. 워크 패키지 참고

| 항목 | 내용 |
| --- | --- |
| slug 후보 | `plugin-group-layout` |
| 범위 후보 | 다루는 것: Plugin group·docs 저장소 분리, docs 이동, Plugin 쪽 경로 참조 정리, Plugin group init / 다루지 않는 것: 고객 과제 구조 변경(이미 R1 구조), 외부 공개 |
| 산출물 후보 | ADR, 새 docs 저장소, Plugin 저장소 README(사용 안내) |
| 관련 영역·저장소 | project(Plugin), 새 Plugin docs 저장소 |
| 화면 여부 | 없음 |
| 기존 시안 | 없음 |
| 새로 정할 것 | 저장소 경계 변경(Plugin 저장소 ↔ docs 저장소), #68 결정 되돌림 |
