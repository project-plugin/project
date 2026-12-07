# 7단계 영역 산출물 리뷰 요약 (planning-layer, project-plugin)

- 참석: 반론자(Fable 5.2 high, 격리 호출, 실행됨) r1~r4, 각각 새 컨텍스트. 실행자(Sonnet 5.5) — `manual.md` 운영자 절을 처음 보는 사람처럼 한 번 띄움
- 회차: r1~r4 / 기준: [영역 산출물 규칙](../../../milestone/deliverables.md), 판정 head project `029aa8a`(!39·!41·!42·!43)·`39e1eb8`(!40), 이전 기준 `345b6ed`
- 종료 사유: 깨끗한 라운드(r4, 수정 3회째 뒤). r3에서 상한(수정 2회)에 닿아 사용자에게 올림 — 사용자 2026-11-29 "3회째 고침 허용 (권장)"
- 원문: 실행 폴더 `raw/7-deliv-r*-*.md`, 실행자 `s7/manual-run/7-manual-run.md`, 응답 `s7/7-deliv-r1-responses.md`
- 지적 수: blocker 0 · major 1(r1) · minor 11(r1 6, r2 3, r3 2) · 실행자 빠진 안내 10
- 리뷰 대상 커밋: `7d7eff2` → `368926b` → `20df67a` → `26e5cda`
- 실행자: 029aa8a `[verify]` exit 0(91건), plan 테스트 73건, 39e1eb8 WBS 테스트 14건 exit 0, `plan.py check`·`diff`, WBS 엑셀 만들기(r1·`--previous` r2) 모두 exit 0. GitLab·PM·키체인 단계는 돌리지 않음

## 결정

| # | 쟁점 (심각도, r<n>) | 결정 (이유) | 처리 |
| --- | --- | --- | --- |
| 1 | workspace 루트에서 `--config` 없이 돌리면 `gitlab`·`pm-link`·`takeover`가 설정을 못 찾음 (major, r1; 실행자 3·7) | 고침 — 설정 찾는 순서, `과제 설정 없음`(exit 2), `--config` 필요한 때를 매뉴얼에. r2·r3에서 명령 자리 서술을 두 번 더 다듬음 | `368926b`, `20df67a`, `26e5cda` |
| 2 | `보존 못 함`·`--drop`·`--base-date` 빠짐, `충돌`·`실패` 멈춤 구분, `[plan] file` exit 2 범위, `config.py` 읽는 절, 용어 풀이(마스터 플랜·당기기), 기준 줄 SHA 길이 (minor, r1) | 고침 | `368926b` |
| 3 | 하위 명령 인자·mode, 견본 위치, WBS 입력 형식·출력 이름·uvx (실행자 4~9) | 고침 — 이름과 한 줄 뜻, 원본은 명세 링크 | `368926b` |
| 4 | `[verify]`·`[plan]` 값이 지금 dev 설정에 없음 (실행자 1·2) | 매뉴얼에 필요 조건만. 첫 문서 MR(`project.toml` `[plan] file`·`[verify]` 테스트 경로, 마스터가 docs79에서 확인)이 먼저 merge되면 풀림 | `368926b` |
| 5 | project README "새 과제에 붙이기"에 plan·wbs 없음 (실행자 10) | 넘김 — project 저장소 README라 산출물 범위 밖 | 회고 후보 |
| 6 | `docs_path` 서술·링크 절 번호·명령 자리 (minor, r2), 같은 표 다른 행과 어긋남·스킬 언급 (minor, r3) | 고침 | `20df67a`, `26e5cda` |

## 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| !39~!43 merge 뒤 head에서 `[verify] project`·과제 값 grep(#45와 합친 상태는 잰 적 없음) | 실행자 | 8단계 |
| project README에 plan·wbs 도구 안내 | 마스터 | 회고 후보 |
