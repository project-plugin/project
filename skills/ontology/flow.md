# 업무 하나로 일곱 단계 이어 보기

1.4.0에서 지식 지도를 선택한 과제만 적용한다. 각 단계가 만든 문서를 원본으로 유지한다. GitLab 원장이 진행 상태의 기준이다. 로컬 입력 파일에는 검토한 업무 이름·키·범위와 짧은 설명만 남긴다. 읽기 전용 요청은 find 또는 resolve로 끝낸다. 명령은 Plugin 루트에서 Python 3.11 이상으로 실행한다.

## 최초 준비

1. 과제 설정과 보호 규칙, 저장소별 열람 권한, 지도를 볼 독자와 실제 보관함 루트를 확인한다. `CFG`는 문서 저장소 project.toml, `M`은 Git과 보관함 밖의 과제별 비공개 JSON 파일, `VAULT`는 보관함 루트, `FOLDER`는 보관함 안의 새 상대 폴더다. 다른 과제와 폴더를 공유하지 않는다.
2. 선택한 등록 저장소마다 `--repo`를 붙인다. 초기화는 새 입력 파일만 만들고 위키를 쓰지 않는다. 기존 v1 보관함에는 [기존 절차](wiki.md)를 적용한다.

```bash
python3 tools/ontology/knowledge.py init --config "$CFG" --repo docs --repo app --manifest "$M"
```

3. 생성한 repos의 key는 고정한다. 기본 HEAD가 사용자가 요청한 판본인지 확인하고 해당 저장소의 승인된 SHA로 갱신한다. 로컬 체크아웃이 별도 경로인 경우 권한과 원격 소유자를 확인하고 path와 url, 전체 sha를 명시한다. include는 승인된 상대 경로 목록이다. 예를 들어 `["src/*.py","tests/*.py"]`는 해당 하위 폴더까지 포함한다. 기본은 빈 목록이다. git 기본 체크아웃과 https 원문 주소를 사용한다. 기존 위키·백업·보호 파일·미추적 파일·연결 작업 트리·원시 데이터는 입력에 넣지 않는다. 독자 범위가 일치할 때만 security와 audience를 internal 또는 restricted로 맞추고 authorized를 true로 바꾼다.
4. 업무의 짧은 설명과 원문 근거를 확보한다. 여러 저장소에서 같은 업무를 다루면 work 하나에 연결한다. 출처가 모호하면 확인된 연결에서 멈춘다. 거래처 이름이나 특정 약어의 뜻을 공통 설정에 가정하지 않는다.

## 단계 간 인계

스킬이 실제 업무 산출물을 썼고 사용자가 지도 갱신을 선택했을 때만 아래 절차로 로컬 입력을 갱신한다. `EVENT`는 해당 과제의 임시 JSON 한 건이다. 완료 후 임시 입력을 보관함이나 공유 저장소에 두지 않는다. stage는 아래 영문 이름을 쓴다.

```json
{"project":"shop","stage":"brief","note":{"id":"dispatch","type":"work","title":"출고 수량 확인","links":[["소속","home"]]}}
```

```bash
python3 tools/ontology/knowledge.py record --manifest "$M" --event "$EVENT"
```

| 단계 | 보존할 키와 연결 |
|---|---|
| init | 최초 준비에서 프로젝트 ID와 저장소 고유 키를 고정한다. 기존 설치를 자동 변환하지 않는다 |
| brief | work와 requirement를 구분한다. 요구의 requirement는 요청서 고정 키와 R번호를 결합한다. 같은 id로 제목을 바꾸면 이전 이름이 aliases에 남는다 |
| council | decision에 제안·기각·보류·채택 상태와 source를 둔다. 채택은 approval에 사람과 시점 및 근거 위치를 넣고 적용한다 관계를 대상 업무에만 연결한다 |
| milestone | package에 slug와 호스트·문서 저장소·번호를 포함한 ledger를 둔다. 조회는 resolve를 사용한다. selected가 비면 선택 전 복원을 보류한다 |
| design | feature에서 work로 구체화한다 관계를 붙인다. 기능·AC·이슈는 별칭에 둔다. API 명세는 api, 데이터는 data, 시험 정의는 test다 |
| ontology | 직접 참조는 참조한다로 표시한다. 실제 호출은 구현 심볼과 call_evidence가 확인된 경우에만 호출한다로 기록한다. 명세에는 설계상 호출을 쓴다 |
| close | 병합을 확인한 뒤 event에 merged를 true로 넣는다. 승인 회고는 retro와 status 승인, approval이 필요하다. 시험 통과에는 run과 tested_sha가 필요하다. 이전 판본 결과를 현재 통과로 복사하지 않는다 |

note는 전체 행으로 갱신한다. 기존 관계·이름·원본 키는 읽고 보존한다. work를 제외한 업무 문서에는 source로 승인된 고정 근거 링크를 넣는다. 예시 입력의 세부 형식은 [합성 시험](../../tools/ontology/tests/test_skill_flow.py)과 같다. 사람이 승인하지 않은 결정의 status를 채택으로 기록하지 않는다.

## 근거 연결과 생성

대상 파일의 제목·기능·구현 관계를 구체화할 때 해당 repo의 files에서 경로를 키로 지정한다. 아래는 app 저장소 예시다. match는 원본에서 한 번만 나타나야 한다. file·symbol 조회 결과를 검토하고 이름만 같은 다른 저장소를 근거로 삼지 않는다.

```json
{
  "src/order.py": {
    "title": "출고 요청 처리",
    "anchors": [
      {"id":"quantity-check","type":"code","title":"출고 수량 대조","match":"def check(","aliases":["check"],"links":[["참조한다","dispatch"]]}
    ]
  }
}
```

```bash
python3 tools/ontology/knowledge.py preview --manifest "$M" --vault "$VAULT" --folder "$FOLDER"
python3 tools/ontology/knowledge.py find --manifest "$M" --name dispatch --to quantity-check --details
```

- 미리보기는 읽기만 한다. 명시적으로 생성 또는 갱신을 요청한 과제에서만 enabled를 true로 설정한다. 종료 단계의 manifest에는 phase를 close로 기록하고 실제 병합이 확인된 경우만 merged를 true로 둔다. 이후 작업의 병합 전에는 반드시 false로 되돌린다.
- 폴더 전체에 기존 사용자 노트가 있거나 개인 그래프 색상과 충돌하면 중단한다. 독립된 새 폴더에서 다시 확인한다. 접근 거부는 삭제로 해석하지 않는다. 보관함의 개인 필터와 작업 공간은 변경하지 않는다.
- 출력에서 미분류·끊긴 근거·권한 문제는 게시 전에 해소한다. 아래 적용 뒤 check에서 changes가 0인지 확인한다. Obsidian에서 업무 지도와 색상 범례를 열고 대표 경로를 양방향으로 검사한다.

```bash
python3 tools/ontology/knowledge.py apply --manifest "$M" --vault "$VAULT" --folder "$FOLDER"
python3 tools/ontology/knowledge.py check --manifest "$M" --vault "$VAULT" --folder "$FOLDER"
```

## 결과 읽기

- 업무와 구현·시험 사이에서는 기능 명세를 거쳐 대상까지 이어지는 경로를 먼저 보여 준다. 직접 참조가 있어도 명세를 우선한다. 예를 들어 업무 → 기능 → 구현 → 시험으로 연결된다. 해당 기능을 바로 검증하는 시험이면 구현 단계를 생략한다. 명세 경로가 여러 개면 짧은 순으로, 길이도 같으면 업무에서 출발하는 ID 순으로 고른다.
- 명세가 대상까지 이어지지 않으면 같은 업무 범위에서 가장 짧은 경로를 찾는다. 길이가 같으면 구체화·구현·검증 관계가 더 많은 경로가 먼저다. 그 수도 같으면 업무에서 출발하는 ID 순으로 고른다. 역조회해도 같은 노트를 거친다. 다른 연결은 각 노트의 관계 목록에서 확인한다.
- `find --to ... --details`는 경로와 각 관계의 실제 출발·도착 키를 보여 준다. 같은 요구가 다른 업무의 채택 근거에 들어 있어도 결정에서 업무로 가는 길은 명시한 적용 관계만 인정한다. ‘이 노트를 참조하는 항목’은 관계에서 다시 계산한 탐색 목록이다.
- 파일 또는 앵커에서 실제 호출을 확인했다면 `"links":[["호출한다","send"]]`와 `"call_evidence":{"send":"return send_order()"}`를 함께 넣는다. 호출 대상마다 그 파일에서 한 번만 나오는 호출부를 지정한다. 원문을 대조한 위치가 링크로 남는다. 의미와 실제 호출 대상을 사람이 확인하기 전에는 참조로만 표시한다.
- `preview`의 added, modified, removed는 관리 파일별 증감이다. conflicts가 있으면 게시하지 않는다. proposed_rules는 새 규칙의 제안이다. 개인 규칙이 먼저 일치하는 경우나 판별할 수 없는 질의가 있으면 기존 설정을 백업하고 Obsidian에서 규칙 범위를 확인한다. 이전 관리 규칙을 편집했다면 백업에서 해당 묶음만 복원한 뒤 다시 미리 본다. 보관함을 지우지 않는다.
- 접근 불가·보호 자료의 경로와 원문은 출력하지 않는다. 접근 가능한 노트의 관계 오류에는 노트 키와 관계 순번이, 본문 수동 변경에는 관리 대상 경로가 표시된다. excluded는 허용 목록에 일치했지만 확장자·보호 규칙·이름 정책으로 제외한 일반 파일 수다. 백업·빌드·인증 자료 경로와 숨김 경로는 제외한다.
- 업무별 Canvas와 상세 조회는 같은 연결 범위를 사용한다. 다른 업무의 요구가 같다는 이유로 범위를 넓히지 않는다. 서로 같은 업무에 속하지 않는 자료끼리는 직접 연결만 조회한다. 대조하지 않은 읽기·쓰기와 제안 단계의 결정은 후보로 표시한다. 시험 통과는 repo 키가 가리키는 현재 저장소의 전체 SHA와 tested_sha가 일치하고 source가 그 저장소·판본을 가리킬 때만 유지한다.

## 한계

검증은 정적 참조와 사용자가 지정한 근거에 한정된다. 배포·실행 결과와 접근 권한은 별도로 확인한다. 변경된 입력 파일은 검토 후 다시 적용한다. 백그라운드 동기화는 없다. 카드 위치·수동선·개인 Graph 설정은 유지하며 생성된 본문을 수동 편집한 경우에는 충돌로 처리한다. 외부에 내보낼 때는 독자와 권한을 다시 검토한다.
