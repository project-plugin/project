---
name: ui-mockup
description: 화면 시안을 HTML로 만들고 PNG와 검토용 PPT로 뽑는다. 사용자가 화면 시안·목업·화면 PNG·시안 PPT를 만들거나 고치거나 "시안 다시 뽑아줘"라고 할 때 쓴다. 화면을 PPT 도형으로 직접 그리지 않는다.
---

# 화면 시안

순서와 시안 규칙의 원본은 이 스킬, 점검 질문은 [UX 기준서](../../rules/ux-principles.md), 도구 설명은 `tools/mockup/README.md`다. 시안은 [디자이너](../../council/roles/designer.md)가 만든다(시안을 만들거나 고칠 때 부름). workspace에서는 보통 `../project/`에 있다.

## 원칙

- 화면은 HTML·CSS로 만들고 PNG로 뽑는다. PPT에는 화면 PNG(왼쪽)와 설명(오른쪽)만 둔다.
- 순서는 사용자·과업 → 흐름 → 화면 정의 → 시안 → 과업 워크스루 → 사람 확인이다. 정의서 전에 만드는 시안은 탐색용이라고 버전 README에 적고 다음 버전에서 맞춘다.
- 시안은 과제 설정 `[docs] design`의 `<화면 저장소>/mockups/v<n>/`에 둔다. 이전 버전은 고치지 않는다.
- 장면 ID `S-<세 자리>`: 장면 하나가 PNG 하나(`?s=<장면 ID>`)다. 원본은 버전 README의 장면 표(틀 `templates/mockup/README.md`)이고 AC 기준 칸과 QA 시나리오가 같은 ID를 쓴다. 7단계는 구동 화면을 같은 ID로 캡처해 대조한다.
- 표시 값은 합성 값만 쓴다. 분포(대부분 정상, 일부 주의·경고, 값 없음)와 길이(긴 이름, 빈 값, 많은 행)를 현실처럼 두고, 고객 원본 값(제품명, 품번, 로트, 실제 결과)은 넣지 않는다. 과제의 가명 규칙을 따른다. README에 `값 출처: 합성`과 생성 규칙 한 줄을 적는다.

## 새 시안

마스터는 입력(시안 버전 폴더 경로, 화면 설계, 화면 정의서)만 넘기고 [designer](../../agents/designer.md) 에이전트를 부른다. 1~4번(사용자·과업, 흐름, 화면 정의를 README 절에 쓰기, 시안)과 다시 뽑기·점검은 디자이너가 하고, 5번 워크스루와 6번 사람 확인은 마스터가 부르거나 한다.

1. **사용자·과업:** 누가 어떤 상황에서 무엇을 끝내려는지를 README 절에 쓴다. 과업은 하나씩 따로 쓴다.
2. **흐름:** 과업마다 장면 순서(`S-001 → S-002`)를 README 절에 쓴다. 정상 흐름과 값 없음·지연·실패 분기를 함께 둔다.
3. **화면 정의:** 화면 정의서(있으면)를 읽고 README에 링크한다. 없으면 탐색용이라고 적는다.
4. **시안:** 아래 순서로 만든다.
   1. 과제 설정을 읽고 톤앤매너를 정한다. `[design] system`이 `"moduops"`면 공용 톤앤매너 `templates/design-systems/moduops/tone-and-manner.md`를 그대로 쓰고(과제에 복사하지 않음. 과제 값은 `<화면 저장소>/README.md`의 "과제 덧붙임"에 적고 읽는다. 공용 항목 변경은 그 문서 10절), `"none"`이면 과제 `[docs] design`/`<화면 저장소>/tone-and-manner.md`를 쓴다(없으면 `templates/tone-and-manner.md` 틀로 먼저 만들자고 제안). 키도 톤앤매너도 없으면 `"moduops"`를 제안한다.
   2. 이전 버전이 있으면 그 폴더를 복사한다. 없으면 시안 틀의 `src/`(ModuOps면 `templates/design-systems/moduops/mockup/src/`, 아니면 `templates/mockup/src/`)와 README(어느 틀이든 `templates/mockup/README.md`)를 `v<n>/`으로 복사한다.
   3. `src/app.css` 맨 위 `:root` 값을 톤앤매너 값으로 바꾼다(ModuOps 틀은 이미 토큰 값이다. 토큰 파일과 다른 값을 넣지 않는다). 정해지지 않은 값(과제 기준 톤앤매너의 미정 항목, 공용 톤앤매너 11절의 정할 것, 10절의 변경 대기 항목)은 임시값임을 README "설계 미정"에 적는다. 공용 톤앤매너의 초안 항목은 기본값으로 그대로 쓴다.
   4. `src/app.js`에 장면을 하나씩 쓴다. 정상 흐름과 함께 상태·예외 장면(값 없음, 지연, 실패)을 만든다.
   5. 다시 뽑기(아래)를 실행하고 PNG를 직접 연다. `src/deck.json`을 쓴다: 표지, 챕터 구분, 장면마다 설명 3개(시작 상태 / 화면 조작 / 결과와 다음 단계), 부록(설계 미정). 발표자 노트에 근거 문서를 적는다.
   6. README에 장면 표, 이전 버전과 달라진 점, 설계 미정을 적는다.
5. **과업 워크스루:** 디자이너가 끝나면 마스터가 [walkthrough.md](../../council/roles/walkthrough.md) 역할로 격리 호출한다(묶음은 [격리 호출](../../council/isolation.md) 표). 결과를 README 워크스루 표에 옮기는 것은 마스터다. 막히면 시안을 고치거나 `설계 미정`에 적는다.
6. **사람 확인:** 점검(아래)을 마친 뒤 PNG 폴더와 PPT 경로를 사용자에게 보여 주고 확인을 받는다. 1단계는 이 스킬을 부르기 전에 기존 시안 연결부터 묻고(`milestone/stages/1-design.md#화면-설계`), 확인 뒤에 워크 패키지로 돌아간다. 2~7단계(run)에서 불렸으면 멈추지 않고 PNG·PPT 경로를 결과에 두어 8단계 merge 데모에서 사람이 확인한다.

## 다시 뽑기

```bash
python <project>/tools/mockup/shoot.py <버전 폴더>
node   <project>/tools/mockup/build-deck.js <버전 폴더>
```

준비물이 없으면 `tools/mockup/README.md`의 "준비"를 안내한다. `shoot.py`가 실패하면 우회하지 말고 오류(스크립트 오류, 빈 화면)를 고친다.

## 점검

PNG와 PPT를 열어 본 뒤에만 완료로 보고한다. 장면마다 아래를 [UX 기준서](../../rules/ux-principles.md)의 질문과 점검대로 답하고 결과를 `UX-<n>` ID로 적는다.

- UX-1
- UX-2
- UX-3
- UX-4
- UX-5
- UX-6
- UX-7
