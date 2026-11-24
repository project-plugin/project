# 화면 시안 도구

화면 시안 원본(HTML)을 PNG로 뽑고, PNG와 내용 파일로 검토용 PPT를 만든다. 화면은 PPT로 그리지 않는다. PPT에는 화면 PNG와 설명만 둔다.

절차와 규칙은 [마일스톤 1단계의 화면 설계](../../milestone/stages/1-design.md#화면-설계)와 `ui-mockup` 스킬에 있다.

## 준비 (한 번)

```bash
pip install playwright pillow   # Chrome이 없으면: playwright install chromium
cd <project>/tools/mockup && npm install
```

글꼴은 시안이 쓰는 글꼴(예: Pretendard)이 설치되어 있어야 같은 모양으로 나온다.

## 사용

시안 버전 폴더(`<docs design>/<화면 저장소>/mockups/v<n>/`) 하나를 넘긴다.

```bash
python <project>/tools/mockup/shoot.py [--raw] <버전 폴더>   # src/index.html → png/*.png
node   <project>/tools/mockup/build-deck.js <버전 폴더>      # png/ + src/deck.json → <output>.pptx, 끝에서 크기 확인
python <project>/tools/mockup/size_check.py <파일>           # 파일 크기를 과제 설정 [data] max_file_mb와 견줌
```

- `shoot.py`는 화면에 스크립트 오류가 있거나 화면이 비어 있으면 그 화면을 저장하지 않고 실패로 끝난다.
- `shoot.py`는 PNG를 256색(디더링 없음)으로 줄여 저장한다. 화면이 20장을 넘어도 PPT가 저장소 크기 제한 안에 들게 하려는 것이다. Pillow가 없으면 줄이지 않고 안내만 한다.
- 줄이는 일은 `shrink.py`가 한다(playwright 없이 import됨). `src/*.css`의 사용자 정의 속성(`--이름: #rrggbb`·`#rgb`, 주석 안은 뺌) 중 원본 PNG에 있는 색은 팔레트 앞자리에 고정해 같은 RGB로 남긴다. 화면마다 `보존 색 <n>개: #aaaaaa,…` 또는 `보존 색 없음` 한 줄을 찍는다. 보존 색이 256개를 넘으면 많이 쓰인 순으로 256개만 고정하고 `보존 색 <n>개 중 256개만 고정`을 찍는다.
- `shoot.py --raw`는 줄이기 전 PNG를 `<버전>/png-raw/<화면 ID>.png`에도 저장한다(색 보존 대조용, 기본은 끔).
- `size_check.py`는 설정 찾기와 MB 환산을 하네스(`harness/checks/_config.py`)와 같은 코드로 한다(`git config project.config`, 없으면 `../docs/project.toml`, git은 대상 파일이 있는 폴더 기준). 파일이 상한 이하면 exit 0, 넘으면 exit 1과 안내, 파일·설정을 못 읽거나 값이 숫자가 아니면 exit 2다. 설정이나 `[data] max_file_mb`가 없거나 0이면 비교하지 않고 그렇다고 찍은 뒤 exit 0이다. `build-deck.js`는 PPT를 쓴 뒤 이것을 `python3`로 불러 exit 코드를 그대로 돌려준다(`python3`를 못 띄우면 exit 2).
- `screen` 장은 화면을 크게 둔다: 화면 9.5 × 5.9인치 안에 맞춤, 오른쪽 설명(제목 12pt, 내용 9.5pt), 머리(제목 17pt, 부제 10pt). 흰 바탕에서 경계가 보이도록 화면 틀은 테두리 `CBD2D4`, 그림자 22%·번짐 14pt다.
- `build-deck.js`는 ZIP 폴더 항목을 지우고 쓴다(클라우드 저장소에서 열리지 않는 문제 방지).

## 버전 폴더

```text
v<n>/
  README.md         화면 목록, 가정, 설계 미정
  src/index.html    ?s=<화면 ID> 로 화면 하나를 연다
  src/app.js        화면 그리기
  src/app.css       모양. 맨 위 :root 값이 톤앤매너 값
  src/deck.json     PPT 내용
  png/              shoot.py 결과
  png-raw/          shoot.py --raw 결과(줄이기 전)
  <output>.pptx     build-deck.js 결과
```

새 시안은 [templates/mockup](../../templates/mockup/)을 복사해 시작한다.

## deck.json

| 필드 | 내용 |
| --- | --- |
| `title`, `author`, `footer` | 문서 속성, 바닥글 |
| `output` | PPT 파일 이름 |
| `viewport` | 화면 크기 `[1440, 900]` (PNG는 2배 해상도) |
| `screens` | (선택) 뽑을 화면 ID. 없으면 `screen` 슬라이드의 `image` |
| `theme.font`, `theme.colors` | 글꼴, 색(`primary`, `ink`, `text`, `sub`, `muted`, `line`, `panel`). 표지·챕터 슬라이드: 바탕 `dark`, 글자 `darkText`·`darkSub`, 번호·사각형 `darkAccent`(기본 `primary`), 바닥글 `darkFoot`. 바탕을 톤앤매너 브랜드 색으로 바꿀 때는 `darkAccent`를 바탕과 구분되는 색으로 준다 |
| `slides` | 슬라이드 목록. 모두 `notes`(발표자 노트)를 받을 수 있다 |

| `type` | 필드 |
| --- | --- |
| `cover` | `title`, `subtitle`, `line`, `note` |
| `contents` | `kicker`, `title`, `subtitle`, `rows: [[번호, 제목, 쪽]]` |
| `divider` | `num`, `title`, `desc`, `items` |
| `screen` | `image`(화면 ID), `kicker`, `title`, `subtitle`, `callouts: [[제목, 설명]] ×3`, `caption`(장에 그리지 않고 발표자 노트에 붙인다) |
| `flow` | `columns: [[{id, title, desc, main, to: [id]}]]`, `panel: {title, bullets}` |
| `swatches` | `colors: [[색, 이름, 값]]`, `chipsTitle`, `chips: [[글자, 배경, 글자색]]`, `bullets`, `panel: [[글, 크기, 굵게]]` |
| `table` | `columns: [[이름, 폭(인치)]]`, `rows`, `footnote` |

`screen` 슬라이드의 설명 3개는 기본으로 "시작 상태 / 화면 조작 / 결과와 다음 단계"를 쓴다.
