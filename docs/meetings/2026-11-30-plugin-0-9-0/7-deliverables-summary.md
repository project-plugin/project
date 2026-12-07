# 7단계 영역 산출물 리뷰 요약 (plugin-0-9-0, project-plugin)

- 참석: 반론자(Fable 5.2, 격리 호출, 실행됨) r1~r3, 같은 묶음·같은 대화 재확인. 실행자(Sonnet 5.5) — `manual.md` 운영자 절을 README 준비 7번대로 한 번 띄움
- 회차: r1~r3 / 기준: [영역 산출물 규칙](../../../milestone/deliverables.md), 판정 head project `2dc8a3d`(!48, 아래 !45·!46·!47은 갈음), 이전 기준 `c6dcf0a`
- 종료 사유: r3 `끝남`(blocker·major·미확인 0, 남은 문구 minor 1건은 고침)
- 원문: 실행 폴더 `s7r2/deliv-review.md`(r1~r3), 실행자 `s7r2/launch.txt`·`launch2.txt`
- 지적 수: blocker 0 · major 5(r1) + 미확인 major 1(r2) · minor 10(r1) + 2(r2·r3) · 실행자 빠진 안내 1
- 리뷰 대상 커밋: `775b33d` → `bfec788` → `229d83e` → 문구·안내 커밋
- 실행자: head 2dc8a3d, `screen_qa.py` 최상위·하위 명령 `--help` exit 0, 합성 빈 페이지 `first-screen` exit 0(결과 줄 1, 서버 내린 뒤 포트 0). `--overlay` 없이 돌린 첫 시도는 exit 2(마스터 지시 오류, 매뉴얼에 필수 인자 안내가 없어 더함)

## 결정

| # | 쟁점 (심각도, r<n>) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | 관찰 줄이 `--out` 파일이라고 적음 — 실제는 표준 출력, `errors.raw.txt` 빠짐 (major, r1) | 고침 | `bfec788` |
| 2 | Draft 게이트 그림이 G1~G13, 문서 MR 받기 없음 (major, r1) / 노드 괄호 따옴표 (미확인 major, r2) | 고침 | `bfec788`, `229d83e` |
| 3 | worktree 주체 옛 서술, 띄우기 조건을 화면 MR로만 한정 (major, r1) | 고침 — 실행자가 만들고 지움, 마스터는 잔여 0 확인 | `bfec788` |
| 4 | 환경 제약 판정 빠짐 (major, r1) | 고침 — 화면 QA 5절 링크 | `bfec788` |
| 5 | 흡수한 issue 처리 빠짐 (major, r1) / 안내가 붙는 곳 (minor, r2) | 고침 | `bfec788`, `229d83e` |
| 6 | unit-tests에 F-PL-20 AC3·AC6 행 없음 (minor 미확인, r1) | 고치지 않음 — issue #52에서 두 AC 증거 종류가 `구동 측정` | — |
| 7 | Draft 대상, 짧은 경로 읽는 것, exit 2 행, 입력 준비, 옮겨 적은 명령, 용어 풀이, 넘김 서술, 매니페스트 판(0.8.0), 흐름 노드 (minor, r1) | 고침 | `bfec788` |
| 8 | 변경 이력 조사 (minor, r3), `first-screen` `--overlay` 필수 안내 (실행자) | 고침 | 문구·안내 커밋 |

## 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| GitLab 미리보기에서 programs.md "Draft 게이트 한 번 돌리기" 그림이 그려지는지 확인(렌더 도구를 이 환경에서 못 돌림) | 마스터 | 두 번째 문서 MR 미리보기 |
