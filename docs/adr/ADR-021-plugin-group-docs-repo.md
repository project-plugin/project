# ADR-021 규칙은 프로젝트 group의 docs 저장소 하나에 두고, Plugin도 개인 group(`project-plugin`)으로 나눈다

- 상태: `accepted`
- 날짜: 2026-12-08 / 결정: 사용자 (요청서 R1~R10, L2 리포트 D1~D6) / 작성: 마스터
- 근거 자료: [요청서](../briefs/2026-12-08-plugin-group-layout.md), [L2 리포트](../meetings/2026-12-08-plugin-group-layout/report.md), [평가 리포트](../meetings/2026-12-08-plugin-evaluation/report.md)
- 영향 받는 설계: [F-PL-26](../design/project-plugin/F-PL-26.md) 3.2·3.8·3.12·AC3, [F-PL-24](../design/project-plugin/F-PL-24.md) AC1, `rules/git-workflow.md` 7절
- 되돌리는 결정: #68(2026-12-07, Plugin 문서를 Plugin 저장소 `docs/`로 옮김)

## 맥락

- 고객 과제는 이미 group당 docs 저장소 하나 구조다(init이 `project.toml`·`work-method/` 사본을 docs에 깔고, 구현 저장소의 `CLAUDE.md`·`AGENTS.md`는 사본을 불러오기만 함).
- Plugin은 #68로 설계·회의·기록 271개 파일을 배포 저장소 안에 두었다. 비교한 플러그인 중 회의록·실행 기록을 배포 저장소에 둔 곳은 없다(평가 리포트). Plugin만 "워크 패키지 없음" 예외가 생겨 입구 안내가 어긋났다.
- init은 쓰기 대상 저장소(문서 저장소 포함)마다 issue·MR 양식 4개를 깔았다. 사내 GitLab은 17.3.7 CE라 group 단위 양식이 없다. issue·MR은 마스터가 쓰므로 저장소 사본은 갱신되지 않는 사본일 뿐이었다.

## 결정

1. 규칙·규약·제약은 **프로젝트별 맨 아래 GitLab group**(예: `<상위>/<하위>/hyunwoo`) 또는 **GitHub organization**(1단계) 안의 docs 저장소 하나에 둔다. 같은 group의 저장소는 그 docs 저장소 하나를 본다(R1~R3).
2. Plugin도 같은 구조를 따른다: 최상위 group `project-plugin`(소유자 kimsj, private) 아래 배포 저장소 `project`와 docs 저장소 `docs`. Plugin 이름은 `project` 그대로(R4·R6). `kimsj/project`는 이전했다(2026-12-08).
3. Plugin 배포 저장소에는 사용 안내(README)만 남기고 `docs/`는 전부 docs 저장소로 옮긴다. git 이력은 다시 쓰지 않고 마지막 상태를 복사하며, 원본 위치(hyunwoo doc `77de2b0` 이전, `project`에서 `docs/`를 지우는 MR 직전 `dev` 커밋. 실제 SHA는 이동 때 채움)를 README에 링크한다(R5·R9).
4. Plugin도 원장·워크 패키지를 쓴다(`ledger_repo = "docs"`, D1). init은 Plugin 저장소에 hook 연결만 하는 예외를 유지한다. Plugin 루트 `AGENTS.md`가 헌법 원본이라 연결 파일로 바꿀 수 없다(D2, F-PL-26 3.3).
5. init은 저장소마다 issue·MR 양식을 깔지 않고 `--check`도 찾지 않는다. 마스터는 Plugin 원본 `templates/repo/forms/`에서 본문을 만든다. 기존 과제에 깔린 양식은 과제별 MR로 지운다(R10, D3). hyunwoo doc의 Plugin 잔존 경로도 그때 뺀다(R7). 앞으로 과제는 Plugin을 설치하고 group에 맞게 init으로 구성한 뒤 진행한다(R8).
6. 빈 docs 저장소는 `project.toml`만 둔 상태로 init(첫 커밋·dev·보호)을 돌린 뒤, 옮길 문서는 issue → MR로 넣는다(D5). docs 안에서 Plugin 파일을 가리키는 상대 링크는 살아 있는 문서(README·SITEMAP·design)만 Plugin `dev` 주소로 고치고 기록은 그대로 둔다(D4).
7. `PLUGIN_URL`은 값만 새 주소로 바꾼다. Plugin에 저장소 주소가 박혀 있는 문제는 docs 저장소로 옮긴 뒤 관찰 파일에 남긴다(D6).

## 검토한 대안

| 대안 | 장점 | 단점 | 고르지 않은 이유 |
| --- | --- | --- | --- |
| GitLab group 기능(위키, group 양식)에 규칙을 둠 | 저장소 하나 덜 씀 | CE에 group 양식 없음, 툴이 위키를 지시 파일로 읽지 않음 | 사용자 확인: docs 저장소 하나 |
| 설계는 배포 저장소에 남기고 기록만 옮김(EGM·Spec Kit 방식) | 외부 사용자가 설계를 읽기 쉬움 | Plugin만 다른 규칙이 남음 | 사용자 결정 ①(전부 옮김), 외부 공개는 범위 밖 |
| docs 이력을 `filter-repo`로 옮김 | 새 저장소에서 `git log`로 이력이 보임 | SHA가 바뀌어 기존 링크와 어긋남, 이 저장소 이력은 4커밋뿐 | 사용자 결정 ③ |
| 개인 공간 `kimsj` 아래 저장소 둘 | group을 만들지 않음 | 사용자 공간은 group이 아니라 group 마일스톤 없음 | 워크 패키지가 group 마일스톤을 씀 |
| 저장소마다 양식 유지 | GitLab 웹 화면에서 양식 고름 | 갱신 안 되는 사본, `--check`·셋팅 MR 부담 | 사용자: issue·MR은 늘 AI가 만듦 |

## 결과

- 좋아지는 것: 배포본이 가벼워지고 내부 기록이 빠짐. Plugin도 고객 과제와 같은 절차(init·워크 패키지)를 씀. 구현 저장소에 들어가는 파일이 연결 파일 둘로 줄어듦.
- 감수하는 것: Plugin 변경 하나가 두 저장소(코드는 `project`, 설계·기록은 `docs`)에 걸침. 옮긴 기록 속 `#n`은 `project` issue 번호라 docs 저장소에서는 다른 issue를 가리킴. 이미 깔린 고객 과제 사본·양식은 과제별로 정리해야 함.
- 되돌리는 비용: 중간 — group·저장소 이전은 GitLab에서 되돌릴 수 있고, 문서 복사는 원본이 남아 있음.
- 다시 볼 조건: GitLab을 group 양식이 되는 판으로 올릴 때, 사람이 웹 화면에서 issue를 여는 흐름이 생길 때, Plugin을 외부에 공개할 때.
