# 기본 디자인 시스템: ModuOps

화면 시안·톤앤매너를 만들 때 기본으로 쓰는 디자인 시스템이다. 우리 제품군(ModuOps)의 디자인 토큰을 복사해 두었다. 과제 고유 값이 아니라 우리가 들고 다니는 기준이다.

| 파일 | 내용 |
| --- | --- |
| [tokens.css](tokens.css) | ModuOps 디자인 토큰 원본 복사본 (CSS 변수). **고치지 않는다** |
| [tone-and-manner.md](tone-and-manner.md) | **공용 톤앤매너.** `[design] system = "moduops"`인 과제가 복사하지 않고 그대로 쓴다 |
| [mockup/](mockup/) | 이 토큰을 쓰는 시안 틀. `ui-mockup` 스킬이 새 시안을 시작할 때 `templates/mockup/` 대신 복사한다 |

- 원본: `moduops/modu/modu-platform-ui` `src/styles/tokens.css`, branch `dev`, 커밋 `035a1a0584f36bc5abc3064e9a672ebf1d3a13f9` (2026-08-27, 원본에서 존재 확인 2026-11-21). 원본 첫머리에 "Source of truth: Figma Page 1"이라고 적혀 있다.
- 복사: 2026-11-15. 원본이 바뀌면 이 파일을 통째로 바꾸고 위 커밋을 고친다. 일부만 고치지 않는다.
- "토큰"은 여기서 모두 **디자인 토큰**(CSS 변수)을 뜻한다. GitLab 접근 토큰과 관계없다.

## 언제 쓰나

| 과제 | 기준 |
| --- | --- |
| `[design] system = "moduops"` (견본 기본값) | [공용 톤앤매너](tone-and-manner.md)를 그대로 쓴다. 과제 화면 설계에는 링크와 "과제 덧붙임"(용어, 단위, 기준 시각·갱신 방식 값)만 적는다 |
| `[design] system = "none"` (고객 CI 등 과제 기준) | 과제마다 [templates/tone-and-manner.md](../../tone-and-manner.md) 틀로 만든다. 이 디자인 시스템은 쓰지 않거나 부품 규칙만 빌린다 |
| 키가 없음 | 톤앤매너가 없으면 `"moduops"`를 제안한다 |

## 톤앤매너

매핑(어떤 토큰을 어떤 의미로 쓰는가)의 원본은 [tone-and-manner.md](tone-and-manner.md) 하나다. 이 README에는 매핑을 다시 적지 않는다. 새 색이나 새 토큰을 만들지 않는다. 과제에서 덮어쓰지 않고, 바꿔야 하면 이 저장소에서 고친다(공용 톤앤매너 10절).

## 부품 이름

시안은 HTML 부품판을 유지하고 부품 이름만 원본과 맞춘다. 원본 문서는 복사하지 않는다. 원본 `src/components/ui/`(위 커밋에서 파일 이름 확인) 이름과 우리 시안 클래스의 대응(파일 이름만 대조했고 컴포넌트 모양은 열어 보지 않음):

| 우리 이름 (시안 클래스) | 원본 이름 |
| --- | --- |
| 배지 (`.chip`) | `Badge` |
| 카드 (`.card`) | `Card` |
| 표 (`.t`) | `Table` |
| 버튼 (`.btn`) | `Button` |
| 빈 상태 (`.empty`) | `EmptyState` |
| 페이지 머리 (`.head`) | `PageHeader` |
| 이동 경로 (`.crumb`) | `Breadcrumb` |
| 고정폭 글자 (`.mono`) | `Mono` |
| 사이드바 (`.side`) | 미확인 (`src/components/layout/Layout.tsx` 안인지 열어 보지 않음) |

원본을 읽을 수 없는 환경에서는 위 커밋을 `미확인`으로 두고 우리 이름만 쓴다.

## 확인하지 못한 것

- Figma 원본과 대조하지 않았다. 컴포넌트 모양(배지, 카드, 사이드바)은 Figma가 원본이다.
