# Markdown으로 관리하는 코드 지식

목표는 업무 질문으로 시작해서 이유와 코드 변경을 찾고, 거꾸로 함수나 커밋에서 어떤 판단이 영향을 받는지 찾는 것이다. 화면과 데이터베이스를 따로 만들지 않는다. 일정과 검수 상태는 기존 PM에서, 이슈·승인과 전체 diff는 GitLab에서 관리한다.

## 새 과제 표준 템플릿

문서 폴더 이름이 `git.ledger_repo`와 일치하는지 확인한다. 사용자가 새 위키를 요청하면 `init`으로 만든 문서 저장소의 `project.toml`을 사용한다. 이미 위키가 있다면 그 구조와 독자 범위를 먼저 확인한다. 새 파일의 기본 보안 등급은 internal이다. 더 좁은 범위가 필요하면 발행 전에 조정한다. 조회와 일반 초기화에서는 위키를 쓰지 않는다.

1. Plugin 복제본에서 문서 저장소의 설정 경로를 `CFG`로 정하고 `python3 tools/ontology/starter.py --config "$CFG"`로 대상 파일을 안내한다.
2. 사용자 요청이 해당 경로의 생성을 포함할 때만 같은 명령에 `--apply`를 붙인다. [견본](../../templates/ontology/)은 로컬에서만 읽는다. 비어 있지 않은 wiki는 통째로 보존한다. 기존 그래프 설정은 교체하지 않는다. 기존 위키에 빠진 부분을 보완할 때는 필요한 견본만 골라 읽고 별도 요청 범위에서 수정한다.
3. `uv run --no-project tools/ontology/wiki.py check --config "$CFG" --wiki "$(dirname "$CFG")/wiki"`를 실행한다. 팀에는 생성한 노트와 그래프 설정만 제안하고 개인 화면 배치나 캐시는 커밋하지 않는다.
4. Obsidian에서 문서 저장소 폴더를 보관함으로 연다. 시작점은 `wiki/업무 지도.md`다. 코드 지도에는 실제 API·함수·클래스와 데이터 구조를, 화면 검증에는 재현 조건·캡처를 연결한다. 승인 범위는 첫 마일스톤의 제안 상태로 시작한다. 회고는 검증 결과나 인수인계 근거가 생겼을 때만 채운다.

그래프는 wiki와 issues 폴더로 범위를 제한한다. 기본 색은 기능 초록, 변경 주황, 결정 보라, 검증과 회고 파랑, 이슈 빨강이다. 한 작업은 해당 노트의 로컬 그래프 깊이 1부터 읽는다. 기존 그래프를 쓰는 경우 [색상과 필터](../../templates/ontology/graph.json)를 참고한다.

### 변경을 연결할 때

`wiki.py evidence`에 `--note "짧은 변경 제목"`을 더하면 실제 변경 행과 고정 링크가 담긴 Markdown 초안을 표준 출력으로 받는다. 파일을 쓰지 않는다. 시험은 미확인으로 시작한다.

- 먼저 `find`로 SHA, 함수명과 이슈를 검색한다. 같은 변경 위치가 이미 있으면 그 노트를 사용한다. 새 노트는 짧은 제목으로 만들고 실제 업무 문서와 업무 지도에서 연결한다.
- 본문에 변경 이유, 처리 경로, 반례를 채운다. 확인한 함수·클래스는 `symbols`, 이슈와 MR 번호는 `issue`와 `mr`로 넣는다. 이슈 원본 링크를 남기고 보관함에 이슈 노트가 있는 경우에만 상대 링크를 추가한다. 서로 다른 저장소의 같은 번호를 섞지 않는다.
- 검증한 경우에만 `verification`을 바꾸고 시험한 SHA와 결과를 기록한다. 오프라인 검토가 필요하면 독자 범위를 확인한 뒤 허용된 변경 부분만 상대 경로로 연결한다. 테스트 성공을 사람의 승인으로 기록하지 않는다.

## 적용 범위

기존 위키의 한 폴더(예를 들어 engineering/)에 아래 형식의 노트만 둔다. 기존 출처·업무·요구 문서는 그대로 참조한다. 볼트 안의 상대 Markdown 링크를 우선한다. 링크 대상의 공백은 %20으로 적는다. 같은 내용을 양쪽에 반복하지 말고 한쪽에서 링크하면 Obsidian 백링크로 돌아올 수 있다. 사람이 읽는 파일명과 검색용 별칭을 쓰고 바뀌지 않는 ID를 따로 둔다.

| 언제 | 유형 | 독자가 찾는 것 |
|---|---|---|
| 동작을 설명하거나 수정할 때 | feature | 질문 하나, 짧은 답, 흐름과 예외, 변경·명세 링크 |
| 중요한 대안 중 하나를 선택했을 때 | decision | 맥락, 선택, 대안, 결과, 누가 언제 결정했는지와 근거. 기존 ADR이 있으면 링크로 대체 |
| 변경 배경이 없으면 후속 수정이 위험할 때 | change | 원인, 영향, 핵심 변경 행, 이슈·MR·커밋, 반례와 검증 근거 |

단순한 포맷 변경이나 함수 하나마다 페이지를 만들지 않는다. 한 MR에 여러 저장소가 걸친 기능은 기능 노트 하나에서 저장소별 변경을 연결한다. 같은 변경의 키는 repo, commit, file, line이다. 같은 키를 다시 읽으면 기존 노트를 확인하고 사실이 달라진 경우에만 수정한다.

## 속성 v1

[검사 스키마](../../tools/ontology/note.schema.json)는 중첩 객체를 쓰지 않는다. 공통 필수는 id, type, title, updated(YYYY-MM-DD), security(internal 또는 restricted) 다섯 개다. aliases에는 업무 용어와 이전 이름을, symbols에는 실제 API·함수·클래스를 넣는다. 기존 태그와 프로젝트별 단순 속성을 허용한다. 관계는 본문에 이유를 붙여 링크한다.

```markdown
---
id: report-dates
type: feature
title: 보고서의 날짜는 왜 하루 차이가 날까?
updated: 2026-12-20
security: internal
aliases: [조회 기간, 일별 보고서]
symbols: [report_range]
---

# 보고서의 날짜는 왜 하루 차이가 날까?

첫 문단은 사용자가 보는 동작과 예외를 설명한다.

## 판단 근거
업무 기준 문서의 해당 단락과 담당자가 확정한 범위를 연결한다.

## 변경과 검증
주요 변경 노트와 결과를 확인할 수 있는 테스트를 연결한다.
```

decision에는 status(proposed, accepted, rejected, superseded)가 필요하다. 실제 승인 증거 없이 accepted로 바꾸지 않는다. change에는 repo, commit, parent, file, line, verification을 더한다. issue와 mr은 확인한 경우만 양의 정수로 기록한다. 커밋은 가지 이름 대신 SHA 40자, line은 변경 후 파일의 1부터 시작하는 핵심 행이다. verification은 source(소스만 확인), passed, failed, unknown 중 하나다. 시험의 결과를 쓰면 대상 SHA, 명령, 조건과 측정 범위를 본문에 남긴다. 승인과 실행 성공은 별개다.

## 읽기와 검사

아래는 플러그인 복제본에서 실행하는 예다. Python 3.11 이상과 uv가 필요하다. 도구는 Git이나 Markdown을 수정하지 않는다. 최초 실행 때 uv가 스크립트의 라이브러리를 준비한다. 기존 조회 CLI와 별도로 Windows에서도 실행할 수 있다.

```sh
uv run --no-project tools/ontology/wiki.py find --wiki "<코드 노트 폴더>" "report_range"
uv run --no-project tools/ontology/wiki.py evidence --config "<project.toml>" --repo app --commit <SHA> --file src/report.py --line 42
uv run --no-project tools/ontology/wiki.py check --config "<project.toml>" --wiki "<코드 노트 폴더>"
```

- find는 지정한 단일 폴더의 Markdown만 읽고 제목·별칭·심볼·저장소#이슈·저장소!MR, 다른 속성, 본문 순으로 찾는다. 원문을 출력하지 않는다. 접근이 허용된 내부 폴더만 지정한다. security는 분류 속성이며 접근 제어 수단이 아니다.
- evidence는 기본 복제본의 HEAD에 포함된 단일 부모 커밋과 실제 추가·수정 행을 검증한다. GitLab 경로는 설정의 host/group/repo로 구성하므로 프로젝트 경로와 폴더 이름이 같은지 원격에서 확인한다. 변경 전 대응 행이 없으면 이전 파일만 가리키며 신설 파일은 이전 링크가 없다. 이름 변경의 과거 경로, 삭제 전용, 병합·루트 커밋은 자동 추정하지 않는다. 해당 경우는 원본 diff를 직접 확인한다.
- check는 코드 노트의 속성, 단순 상대 Markdown 링크의 대상 파일, Git 변경 행과 고정 링크를 검사한다. 같은 폴더 안에 ID가 다르더라도 같은 변경 위치(repo, commit, file, line)가 두 번 나오면 검사와 검색을 멈춘다. 기존 노트에 근거를 합친 뒤 다시 검사한다. 본문 의미, 앵커, 원격 권한과 실행 여부는 따로 확인한다. 전체 이슈 번호나 함수명을 추정해 채우지 않는다.

추가 속성은 문자열, 숫자, 참·거짓, 문자열 목록과 날짜를 쓴다. 값이 없는 선택 속성은 생략한다. 날짜는 YYYY-MM-DD로 읽는다.

## 위키를 갱신할 때

1. 조회 요청은 읽기만 한다. 쓰기를 요청받으면 독자 범위를 확인하고 기존 노트와 중복을 찾는다. 원본 데이터와 자격 증명, 전체 소스는 복사하지 않는다.
2. 업무와 직접 연결된 근거가 없으면 후보로 적고 담당자의 판단을 기다린다. 의사결정 변경은 이전 사유를 보존하고 대체 근거를 연결한다.
3. 변경 노트에는 evidence의 속성과 링크를 그대로 넣고, 대표 변경 행이 왜 중요한지 한 문장으로 쓴다. 커밋 전체와 MR 전체의 범위를 구분한다. 이전 관계는 고정하고 새 변경을 연결한다.
4. 생성·수정한 노트만 색인과 기록에 반영한다. check 뒤 사람이 읽고 판단할 미확인 항목, 직접 실행한 시험, 변경한 파일을 구분해 보고한다. 기존 위키에 다른 필드 계약이 있으면 새 폴더에만 이 형식을 적용한다.

### 사람의 판단을 기록할 때

명시적인 기록 요청과 쓰기 승인 뒤 마일스톤별 기존 결정 노트를 선택한다. 노트에 연결할 ADR·기능·변경 링크와 기존 속성은 유지한다. PM 설정이나 전용 라벨은 필요 없다. GitLab에서 사용자가 직접 만든 일반 이슈의 URL, 상태와 마일스톤은 변경하지 않는다.

[decision_note.py](../../harness/checks/decision_note.py)는 로컬 파일만 다룬다. 저장소와 이슈의 현재 읽기 권한, 원본과 노트의 독자 범위, 근거 유효성을 호출 직전에 다시 확인한다. 확인하지 못하면 쓰지 않는다. 아래는 합성 입력이다. source는 채팅 응답의 고유 근거 ID다. 같은 응답을 다시 처리해도 한 건만 남는다. 후속 결정은 새 source와 이전 결정의 앵커 ID(64자, decision- 뒤)를 previous로 준다.

```json
{"requested":true,"approved":true,"recorded":"2026-01-10T03:00:00Z","events":[{
 "host":"gitlab.example.invalid","repo":"team/docs","milestone":"release-1","type":"merge_requests","number":"7",
 "head":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","source":"reply-1","decision":"설계 확인","date":"2026-01-10",
 "question":"어떤 범위까지 확인했나요?","answer":"설계를 읽었습니다","scope":"설계 초안","result":"구현 승인 대기",
 "readable":true,"audience_ok":true,"current":true}]}
```

`python3 harness/checks/decision_note.py decisions.json --note "결정.md"`로 먼저 대조한다. 확인한 노트에 쓸 때만 `--apply`를 추가한다. 응답은 필요한 짧은 부분만 옮긴다. 일반 이슈는 type을 issues로 둔다. 과거 결정은 당시의 근거이며 현재 승인으로 재사용하지 않는다. 병합 여부는 실제 호스트 이벤트를 확인한다.
