# 기본 디자인 시스템: ModuOps

화면 시안·톤앤매너를 만들 때 기본으로 쓰는 디자인 시스템이다. 우리 제품군(ModuOps)의 디자인 토큰을 복사해 두었다. 과제 고유 값이 아니라 우리가 들고 다니는 기준이다.

| 파일 | 내용 |
| --- | --- |
| [tokens.css](tokens.css) | ModuOps 디자인 토큰 원본 복사본 (CSS 변수). **고치지 않는다** |
| [mockup/](mockup/) | 이 토큰을 쓰는 시안 틀. `ui-mockup` 스킬이 새 시안을 시작할 때 `templates/mockup/` 대신 복사한다 |

- 원본: `moduops/modu/modu-platform-ui` `src/styles/tokens.css`, branch `dev`, 커밋 `035a1a0` (2026-08-27). 원본 첫머리에 "Source of truth: Figma Page 1"이라고 적혀 있다.
- 복사: 2026-11-15. 원본이 바뀌면 이 파일을 통째로 바꾸고 위 커밋을 고친다. 일부만 고치지 않는다.
- "토큰"은 여기서 모두 **디자인 토큰**(CSS 변수)을 뜻한다. GitLab 접근 토큰과 관계없다.

## 언제 쓰나

| 과제 | 기준 |
| --- | --- |
| 우리 제품·내부 도구 (톤앤매너 없음) | 이 디자인 시스템으로 톤앤매너를 만든다 |
| 고객 CI·홈페이지 기준이 있는 과제 | 고객 기준이 우선이다. 이 디자인 시스템은 쓰지 않거나 부품 규칙만 빌린다 |
| 과제 설정 `[design] system`이 있음 | 그 값을 따른다 (`"moduops"` 또는 `"none"`) |

## 톤앤매너 만들기

[templates/tone-and-manner.md](../../tone-and-manner.md) 틀에 아래 기본 매핑을 채워 과제 `[docs] design`/`<화면 저장소>/tone-and-manner.md`로 만든다. 새 색이나 새 토큰은 만들지 않는다. 톤앤매너가 정하는 것은 토큰 값이 아니라 **그 화면에서 무엇을 어떤 의미로 쓰는가**다.

### 기본 매핑

| 쓰임 | 토큰 | 메모 |
| --- | --- | --- |
| 선택·포커스 | `--surface-brand` (teal-500), `--border-focus` | 브랜드 색은 상태 색으로 쓰지 않는다 |
| 주요 버튼·링크 | `--button-primary-surface`, `--text-brand` (teal-600) | 주요 버튼은 한 화면에 하나 |
| 선택된 행·hover | `--surface-brand-mild` / `--surface-brand-subtle` | |
| 글자 | `--text-primary` / `--text-secondary` / `--text-tertiary` / `--text-inactive` | 제목·본문 / 보조 / 비강조 / 비활성 |
| 바탕·선 | `--surface-primary` / `--surface-secondary`, `--border-primary` | 카드 / 페이지 바탕 |
| 통과·정상 | `success` (lime) | ✓ |
| 진행 중 | `info` (sky) | ● |
| 주의·사람 대기 | `caution` (amber) | ! |
| 실패·멈춤 | `warning` (**red**) | ✕ — 이름 주의: ModuOps에서 `warning`은 빨강, `caution`이 주황이다 |
| 미확인·값 없음 | `inactive` (mist) | – , 빗금. 0이나 정상으로 그리지 않는다 |
| 주체·범주 구분 | `--surface-extension-01~05` / `--text-extension-01~05` | 상태가 아닌 구분(사람·에이전트 역할 등) |
| 크기·비율 막대 | Teal 한 계열 + Mist 단계 | 상태 색을 쓰지 않는다 |
| 글꼴 | `--font-sans` Pretendard, `--font-mono` JetBrains Mono | 숫자는 고정폭 숫자 |
| 형태 | `--radius-lg` 12 카드, `--radius-md` 8 입력, `--shadow-sm` 하나 | 사이드바 248, 상단 바 60 |

- 배지는 컴포넌트 층 토큰 `--badge-*`(200 배경 + 700 글자), 넓은 바탕은 `--surface-*`(100)를 쓴다.
- `--timeline-operating/fault/stopped`는 장비 운영 상태용이다. 다른 의미로 쓰지 않는다.
- 다크 모드 값은 토큰에 없다. 밝은 화면만 만든다.
- 검토용 PPT의 표지·챕터 슬라이드는 짙은 Teal(`#00786f`) 바탕에 옅은 민트(`#cbfbf1`) 강조로 만든다(시안 틀 `deck.json`).

## 확인하지 못한 것

- Figma 원본과 대조하지 않았다. 컴포넌트 모양(배지, 카드, 사이드바)은 Figma가 원본이다.
