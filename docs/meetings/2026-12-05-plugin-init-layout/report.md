# 리포트: init 한 번으로 과제 체계가 깔리게 (plugin-init-layout)

- 날짜: 2026-12-05 / 단계: L2 검증 (반론자 격리 호출 claude-fable-5-2 high, 테크 리드 직접 읽기 claude-opus-5-5)
- 안건서: [agenda.md](agenda.md) / 요청서: [2026-12-05-plugin-init-layout](../../briefs/2026-12-05-plugin-init-layout.md)
- 원문: 실행 폴더 `raw/` (반론자 지적 19건, 테크 리드 지적 14건)

## 1. 사실 확인 (요청서 정정)

| 요청서 3절 | 확인 결과 | 출처 |
| --- | --- | --- |
| "GitHub은 라벨만 다룬다" | **틀림.** 커밋된 init.py(112511c)에 GitHub 경로 없음. GitHub 지원은 `D:/Project/d4r6j/project` 사본의 미커밋 변경(init.py +78/-11, `harness/tests/test_init_github.py` 98줄, 2026-12-03)에만 있음 | 두 검토자 grep, `git -C D:/Project/d4r6j/project diff --stat` |
| "hook은 커밋 메시지만 검사" | **틀림.** pre-commit이 보호 branch 직접 커밋을 이미 막음(`has_head and branch in protected_branches`). digital-world 문제는 hook이 아니라 미커밋·규칙 밖 branch 이름 | `harness/checks/pre_commit.py` 100~103행 |

## 2. 지적 묶음 (blocker·major)

| 묶음 | 내용 | 출처 |
| --- | --- | --- |
| A. GitHub 지원 | 절차 원본(`git-workflow.md`)이 GitLab 전용(glab 명령, 계정명, MR 본문 CI, 봇 토큰 서버 강제). init만 고치면 R5가 성립하지 않음. 정식 지원은 K5 의미 변경 → ADR. 호스트를 가를 원천(키 또는 원격 URL)이 D1 "새 키 없음"과 부딪힘 | 반론자 1·2·19, 테크 리드 2·3 |
| B. 커밋·MR까지 (P2) | F-PL-24 3.2 "쓰기는 라벨 하나", 3.4·AC11 "커밋 안 함", CP-29를 뒤집음. 순서(라벨→dev→issue→branch→커밋→push→MR), MR 주체, init 자신의 커밋이 hook(`[#n]`·신원)에 막히는 문제, 다시 돌릴 때 중복 issue·MR | 반론자 3, 테크 리드 4·5 |
| C. 새 저장소 첫 커밋 | 커밋 0 저장소는 branch·MR 대상이 없고 `dev`도 못 만듦. 현 "첫 커밋 예외"(기본 branch 직접)와 R4의 관계를 정해야 함 | 반론자 4 |
| D. 문서 저장소 분리 (P1) | "구현 저장소와 같음" 판정식이 없음(저장소 하나 구성이 지금 기본값). 기존 문서 파일·원장 issue 이력 이전 경로 없음 | 반론자 5·6, 테크 리드 9 |
| E. branch 전략·원격 설정 (P3) | 채운 값을 둘 곳 없음(견본은 값 안 씀, D1). 원격 쓰기마다 승인 묶기·되돌리기(바꾸기 전 값 보존) 정의 없음. 권한(GitHub admin, private 무료 저장소 보호 지원 `미확인`), 저장소 생성은 되돌리기 어려움 | 반론자 7·8·10, 테크 리드 8 |
| F. 강제의 한계 (R4) | hook은 init 뒤에만 돈다. 셋팅 전 상태는 서버 보호로만 막힘. 그런데 서버 보호도 사람 로그인으로는 우회됨(1인 과제). 안내만 하면 R4는 지시문으로 남음 | 반론자 9·12, 테크 리드 7 |
| G. branch 이름 검사 (P5) | 생성 시점 hook 없음 → 커밋·push 때 검사. 형식·계정 원천 키 없음(I6), detached·rebase·첫 커밋 경우, 기존 과제가 한꺼번에 막힐 위험. 강제 추가면 STRUCTURE 강제 장치 표 행 | 반론자 14, 테크 리드 6 |
| H. 양식 (P4) | 에이전트는 API로 본문을 올려 양식을 안 탐 → 양식만 깔면 R1이 형식만 통과. 양식과 MR 본문 규칙이 두 곳(I1) | 반론자 11, 테크 리드 10 |
| I. 셋팅 점검 (P6) | "셋팅 됨" 기계 판정 정의 없음. 늘 읽힘 분량 여유 거의 없음 → `init.py --check` + 헌법 한 줄로 줄이는 편 | 반론자 15, 테크 리드 11 |
| J. python3 (P7) | 하네스만이 아니라 init 스킬 호출 줄·명세가 `python3`. 실행해 보는 검사로 `python3`→`python`→`py -3` 선택 | 반론자 17, 테크 리드 13 |
| K. 구조 판단 | F-PL-24 9절 "ADR 없음"은 "커밋 없음" 전제였음. B·E 채택 시 다시 판단. init과 별도 `setup`으로 나누면 입구 중복 → init에 두는 편 | 반론자 16, 테크 리드 14 |

minor: P8은 G가 들어가면 중복이고 issue → rename 순서 필요(반론자 18, 테크 리드 12).

## 3. 사용자가 정할 것

| # | 질문 | 선택지와 영향 |
| --- | --- | --- |
| Q1 | GitHub을 어디까지 | (a) 정식 지원: `git-workflow.md` 호스트별 절차, gh 경로, ADR 필요 — 크다 / (b) init·hook·양식만 GitHub 대응, 나머지 절차는 "GitHub 미지원" 목록 명시, ADR 없음 |
| Q2 | 호스트 구분 원천 | (a) 원격 URL로 판정(새 키 없음, D1 유지) / (b) `[git] provider` 새 키(D1 번복) |
| Q3 | init이 커밋·MR까지 | (a) 한다: 셋팅 issue→branch→MR, 승인 묶기 확장, F-PL-24 계약 변경 / (b) 안 한다: 대신 `init.py --check`가 미커밋·미merge면 "셋팅 안 됨"으로 다른 스킬을 막음 |
| Q4 | 원격 설정(dev·기본·보호 branch) | (a) init이 승인 뒤 직접(되돌리기 값 보존) / (b) 명령만 안내 — R4는 지시문으로 남음 |
| Q5 | branch 전략 | (a) 늘 `dev`(hyunwoo와 같게) / (b) 질문으로 고름(값 둘 키 필요, D1 번복) |
| Q6 | branch 이름 검사 hook | (a) 넣는다(형식은 git-workflow 고정, 계정은 개인 설정 `assignee`) / (b) 안 넣고 지시문만 |
| Q7 | digital-world 문서 저장소 | 새 GitHub 저장소(예: `digital-world-docs`)를 만들까 — 원격 생성 ⚠ 승인 |

## 4. 착수안 (컨펌 대상)

- 워크 패키지: `plugin-init-layout`, 과제 hyunwoo(문서 저장소 `docs`, 구현 저장소 `project`), 깊이 깊음
- 설계: F-PL-24 개정(+ F-PL-25 hook), `rules/git-workflow.md`, STRUCTURE 강제 장치 표. Q1(a)·Q3(a)·Q4(a) 중 하나라도 고르면 ADR 1건
- 먼저 할 것: `D:/Project/d4r6j/project` 미커밋 GitHub 변경을 출처로 확인하고 이 워크 패키지에 흡수할지 정함(지우지 않음)
- 완료 조건(초안): ① 문서 저장소=구현 저장소 거부 ② AGENTS.md·CLAUDE.md·SITEMAP·양식 설치 ③ Q3·Q4 결정대로 셋팅이 커밋·원격까지 끝나거나 `--check`가 막음 ④ Q6이면 branch 이름 검사 ⑤ Windows에서 init·하네스가 `python3` 없이 동작 ⑥ 가짜 workspace(GitLab·GitHub)에서 두 번 돌려 중복 없음
- 이 워크 패키지 뒤(R5): Plugin 갱신 → digital-world issue 생성 → 문서 저장소 분리·이전(design·meetings·plans 등, a6a989a 회의 기록 포함) → init 재실행 → 진행 branch `mr-d4r6j/ch1-motion-interaction`을 `feature/6-d4r6j`로 rename(PR #5·작업 폴더 영향 확인)

## 5. 사용자 결정 (2026-12-05)

| # | 결정 | 원문 |
| --- | --- | --- |
| Q1·Q2 | 호스트는 원격 URL로 자동 판정, 흐름 하나 + 호스트별 얇은 어댑터(GitLab·GitHub). 절차 의미는 같게, ADR 1건 | "github/gitlab 셋팅 해주는걸 … 알아서 지원해줄 수 있어?" → 마스터 안 |
| 대상 | 수정은 `D:/Project/hyunwoo/project`(계속 갱신해 온 Plugin)에 한다. `D:/Project/d4r6j/project` 미커밋 GitHub 작업은 출발점으로 옮겨 온다 | "hyunwoo 안에 있는 project 가 계속 업데이트 한 프로젝트 플러그인이야. 거기에 해주면 되고" |
| 이식성 | 안정화 뒤 hyunwoo에서 빼서 독립 Plugin으로 쓴다 → Plugin 코드·견본에 hyunwoo 전용 값(그룹·호스트·저장소 이름)을 넣지 않는다 | "어느정도 안정화 기간이 된대면 hyunwoo 에서 빼서 따로 project plugin 으로 사용할꺼야" |
| Q3~Q6 | 추천안으로 진행(커밋·MR까지, 원격 설정 승인 뒤 직접, 늘 `dev`, branch 이름 hook) — 사용자가 다르게 정하지 않음, 1단계 끝 승인에서 다시 확인 | — |
| Q7 | R5(이 워크 패키지 뒤)에서 승인받음 | — |
