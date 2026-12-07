# F-PL-19 보이는 낱말 "워크 패키지"

- 상태: `draft`
- 작성: 2026-11-28, 1단계 설계 작성자(Opus 5.5, 마일스톤 `planning-layer`) / 리뷰: 반론자·테크 리드·QA·인프라 (사용자 결정 2026-11-28)
- 깊이: 얕음 (틀리면 글자로 바로 보임. AC는 경계만)
- 갱신: 2026-11-28 (1단계 리뷰 r1 반영: 기능 ID로 씀, AC2 제외 목록·펜스 블록·형식 줄 내용 대조)
- 개념: K7(변경 관리: 분량 예산)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청이라 과제 정의서에 넣지 않음 (요청서 R5 대응)
- 읽는 계약: 원장 형식 2(바꾸지 않음)
- 변경 예상 지점: 없음
- ADR: [ADR-016](../../adr/ADR-016-project-plugin-planning-layer.md) 결정 2

## 흐름 속 위치와 입출력

- 위치: planning-layer 구현의 **마지막 `project` MR**(별도 커밋·MR). branch는 merge 순서상 바로 앞 구현 branch(F-PL-17 issue의 branch) head 위에 쌓는다([F-PL-04](F-PL-04.md) 쌓인 branch). 그래서 앞 구현이 더하는 md([F-PL-14](F-PL-14.md)의 `milestone/plan.md`·`skills/plan/SKILL.md`, [F-PL-18](F-PL-18.md)의 `0-intake.md` 받아 쓰기 절)도 바꿀 대상이 되고, AC는 그것을 포함한 head에서 잰다. 앞 branch가 리뷰 수정으로 바뀌면 이 branch를 그 head 위로 다시 쌓고 AC2를 다시 잰다.
- 입력: `project/`의 `*.md` 문서. 출력: Plugin 실행 단위를 가리키는 "마일스톤"을 "워크 패키지"로 바꾼 문서.
- 바꾸지 않는 것: 파일·폴더·스킬 이름과 경로(`milestone/`, `skills/milestone`, `milestone-ledger.md` 등), 식별자·키(`<slug>`, 이어서 키, 라벨 `ledger`), `plans/` 경로, GitLab 객체 이름("그룹 마일스톤", "GitLab 마일스톤"), 사용자가 정한 "프로젝트 마일스톤"과 그 뜻으로 쓴 "납품 마일스톤"·"손 마일스톤"(project-management)·"마일스톤 행"·"마일스톤 id"(계획 파일 `phases` 행), 펜스 코드 블록(```` ``` ```` 사이 줄) 안 글자, 코드·테스트 파일(`*.py`, `*.sh`, `*.toml`)과 그 안의 글자(하네스·project-flow가 읽는 원장 글자 `원장 형식: `·`## 일감`·표 열 이름 포함).

## 완료 조건 (원본)

`<head>` = 이 MR head, `<prev>` = 이 MR의 첫 커밋 부모.

| AC ID | 조건 | 기준 | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-19-AC1` | 바꾼 범위 | `git diff --name-only <prev>..<head>`가 모두 `*.md`이고 `harness/`·`tools/` 아래 0줄(새 파일 `--- /dev/null`·지운 파일 0) | QA 시나리오 | `git diff --name-only`, `git diff --diff-filter=AD --name-only` |
| `F-PL-19-AC2` | 남은 "마일스톤" | `<head>`의 `project/` `*.md`(`harness/`·`tools/` 아래는 AC1이 막으므로 뺌, 4단계 결정 2026-11-29)에서 펜스 코드 블록 안 줄을 빼고, 줄마다 백틱 한 쌍 안 글자와 `프로젝트 마일스톤`·`그룹 마일스톤`·`GitLab 마일스톤`·`납품 마일스톤`·`손 마일스톤`·`마일스톤 행`·`마일스톤 id`를 지운 뒤에도 `마일스톤`이 남는 줄 0. `원장 형식: `이 든 줄과 `## 일감`이 든 줄의 **내용**(줄 글자를 정렬한 목록)이 `<prev>`와 같다(대조: 한 줄의 `원장 형식: 2`를 `3`으로 바꾼 사본은 다름). `워크 패키지` ≥ 1(`<prev>`보다 많음) | QA 시나리오 | 파일마다 `git show <head>:<파일>`을 awk로 펜스 블록을 건너뛰고 sed로 지운 뒤 `grep -c '마일스톤'`, 형식 줄은 `git grep -h -F` 정렬 목록 비교(QA 시나리오가 셸 꼴을 정함) |
| `F-PL-19-AC3` | 분량·verify | `<head>`에서 `stage_read.py` exit 0, `[verify] project` exit 0. "워크 패키지"가 "마일스톤"보다 길어 분량 예산을 넘으면 [분량 예산](../../../milestone/README.md#단계-파일) ①②③ 순서(③은 사용자 승인, 기록) | QA 시나리오 | 명령 그대로 |
