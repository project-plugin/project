# 4 project 검수 요약 회의록

## project#35 (F-PL-11)

- 참석: 리뷰어(Opus 5.5 high, 격리 호출, 실행됨 — 밖 r1 0/20·r2 0/11·r3 0/17), 실행자(Sonnet 5.5, verify·AC ID 검사, 실행됨)
- 회차: r1~r3 / 기준: 설계@SHA docs `9edeb03`(F-PL-11, structure, ADR-012)
- 종료 사유: 깨끗한 라운드(r3 새 지적 0, major 남음 0)
- 원문: 실행 폴더에서 정리됨
- 지적 수: blocker 0 · major 2 · minor 8
- 리뷰 대상 커밋: project `415b6d1` → `d14f020` → `20c3530`
- 실행자: r1 verify 0·AC ID 검사 1(`F-PL-11-AC6` 이름 붙은 테스트 없음) → r2·r3 verify 0·AC ID 검사 0(AC5 5·AC6 2·AC12 11)

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |
| --- | --- | --- | --- |
| 1 | `fixed_tag.sh` 설치판 파일이 있는데 못 읽으면 "확인 안 함" exit 0 (major, 리뷰어 r1 #1) | 명세 3.7대로 못 읽으면 `설정 못 읽음` exit 1 | `d14f020`, `test_fixed_tag.py` 대조 경우 |
| 2 | 구현 본문이 바뀌어 설계 사본과 달라짐, AC9 "본문 = fixed_tag.sh" (major, 리뷰어 r2 N1) | 설계 사본을 구현 본문으로 맞춤(뜻 같음, 명세 3.7 "못 읽으면 멈춤") | docs `8319fe1`(doc#61 branch) |
| 3 | AC ID 검사 실패: AC6 테스트 이름 없음 (실행자 r1) | `test_f_pl_11_ac6_*` 추가 | `d14f020` |
| 4 | minor: 원장 템플릿 "유형" 검사 범위, README 상한 문장 범위, AC5(e) 이유 고정, description 여러 줄, AC9 테스트 이름, AC6 docstring | 모두 반영(템플릿·README 문장은 코드 사실대로) | `d14f020`·`20c3530` |
| 5 | 옛 앵커 7종 링크 (minor 미확인, 리뷰어 r1 #5) | 마스터 grep 0(다른 파일·같은 파일 링크 모두) | 고치지 않음 |
| 6 | `trace.py`가 형식 2 밖 원장을 notes에 넘김, schema_error 처리 미확인 (minor, 리뷰어 r1 #7) | issue paths 밖 → 관찰로 기록 | 두 번째 문서 MR 관찰 파일 |

### 설계에 추가한 결정 (구현 중, 마스터)

- paths 추가: `milestone/backlog.md`, `rules/git-workflow.md`, `tools/mockup/README.md`(옮긴 절 링크만)
- `parallel.md`(K5)를 6·7·7 산출물·9 컨텍스트에 더함("빠진 것 0 우선"). structure.md 10절 반영은 이 문서 MR에서

### 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| structure.md 10절에 parallel.md 반영 | 마스터 | doc#61 branch |
| trace.py 관찰 기록 | 마스터 | 관찰 파일(F-PL-11) |

## project#36 (F-PL-12)

- 참석: 리뷰어(Opus 5.5 high, 격리 호출, 실행됨 — 밖 r1 0/12·r2 0/12), 실행자(Sonnet 5.5, verify·AC ID 검사, 실행됨)
- 회차: r1~r2 / 기준: 설계@SHA docs `9edeb03`(F-PL-12, structure)
- 종료 사유: 깨끗한 라운드(r2 blocker·major 0)
- 원문: 실행 폴더에서 정리됨
- 지적 수: blocker 0 · major 1(r1 #1 순서만, 규칙 누락 부분은 반박 받아들임) · minor 8
- 리뷰 대상 커밋: project `0a3985f` → `5f6a566`(아래 #35 `20c3530` 위에 쌓임)
- 실행자: r1 verify 0·AC ID 검사 2(issue 본문 AC11 행 표 구분 오류 — 마스터 몫, 본문 고침) → r2 verify 0(unittest 81)·AC ID 검사 0(F-PL-12-AC6 6)

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |
| --- | --- | --- | --- |
| 1 | intake 스킬에서 요청서 판별 규칙 누락·순서(이어서가 brief 뒤) (major 미확인, 리뷰어 r1 #1) | 규칙은 `0-intake.md:9`에 있음 — 구현자 반박 받아들임(마스터가 처음에 잘못 확정, 출력 잘라 봄). 순서는 고침 | `5f6a566` |
| 2 | "단계를 건너뛰면" 누락, 2~7 고르기 문장 잔존 (major 미확인, r1 #2·#3) | 마스터 grep: README:113 있음, `고르` 0 → 고칠 것 없음 | - |
| 3 | G7 정규식이 공백 백틱·번호 없는 `#note_` 받음 (minor, r1 #4) | 조이고 대조 테스트 | `5f6a566` |
| 4 | minor: 기존 테스트 이유 고정, runner 실행 폴더 설계대로, README 스킬 표 입구 4개(paths 추가) | 반영 | `5f6a566` |
| 5 | 설정 읽기 문장 다섯 스킬 중복 (minor, r1 #7) | 고치지 않음 — README로 모으면 모든 마스터 컨텍스트가 늘어 마스터 8(29,992)이 넘음 | - |
| 6 | README·brief 스킬 brief 행이 아직 milestone 안내 (minor, r2 새 1) | head를 바꾸면 작은 변경 리뷰가 다시 필요 → 같은 쌓인 줄 맨 위 #38 bugfix로 넘김 | project#38 본문 3번 |
| 7 | 4단계는 MR 전이라 실행 폴더 `<MR>` 값 없음 (minor 설계 이의, r2 새 2) | 설계 빈칸 → 관찰 | 관찰 파일 |

### 할 일

| 무엇 | 누가 | 어디 |
| --- | --- | --- |
| README·brief 안내 intake로 | 구현자 | project#38 |
| 실행 폴더 `<MR>` 빈칸 관찰 | 마스터 | 관찰 파일 |

## project#37 (F-PL-13)

- 참석: 리뷰어(Opus 5.5 high, 격리 호출, 실행됨 — 밖 r1 0/13·r2 0/12), 실행자(Sonnet 5.5, verify·AC ID 검사·stage_read, 실행됨)
- 회차: r1~r2 / 기준: 설계@SHA docs `9edeb03`(F-PL-13, structure)
- 종료 사유: 깨끗한 라운드(r2 blocker·major 0)
- 원문: 실행 폴더에서 정리됨
- 지적 수: blocker 0 · major 3 · minor 7
- 리뷰 대상 커밋: project `c7b3d88` → `8dee8a2`(아래 #36 `5f6a566` 위에 쌓임)
- 실행자: r1 verify 0·stage_read 0·AC ID 검사 2(issue 본문에 `해당 없음` 줄 빠짐 — 마스터 몫, 본문 고침) → r2 verify 0(unittest 81)·AC ID 검사 0(해당 없음)·stage_read 0(지적 0, 마스터 8 29,992·designer 7,319)

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |
| --- | --- | --- | --- |
| 1 | ui-mockup `## 점검` 절에 `ux-principles.md` 8번, AC8은 1 (major, 리뷰어 r1 #1) | 머리 문장에만 링크, 목록은 `UX-n` | `8dee8a2` |
| 2 | tone-and-manner에 새 순서를 옮겨 적음(I1) (major, r1 #2) | 스킬 링크 한 줄 | `8dee8a2` |
| 3 | 품질 축 기준을 designer·6-7-verify·원칙에 옮겨 적음(I1) (major, r1 #3) | 축 이름 + quality-axes 링크만 | `8dee8a2` |
| 4 | minor: 3-5-build 인프라 줄 겹침, 시안 틀 README 출처·"원본" 줄, 틀 코드 옛 용어, council README FE 행 | 반영 | `8dee8a2` |
| 5 | v0 옛 절 번호, "한 줄씩" 규칙 소실, 틀 최상위 파일 누락 (minor 미확인, r1 #7·r2 N1·N2) | 마스터 grep으로 모두 결함 아님(quality-axes.md:3에 규칙 있음, 틀은 README+src뿐) | - |

### 설계에 추가한 결정 (구현 중, 마스터)

- paths 추가: `council/roles/frontend.md`, `milestone/templates/design-spec.md`, `templates/tone-and-manner.md`(AC6·AC9, 옛 순서 한 줄)

## project#38 (bugfix)

- 참석: 리뷰어(Sonnet 5.5 high, 격리 호출, 실행됨 — 밖 r1 0/9), 실행자(Sonnet 5.5, verify·AC ID 검사·stage_read·grep, 실행됨)
- 회차: r1 / 기준: issue 본문(bugfix, 기능 명세 없음)
- 종료 사유: 깨끗한 라운드(r1 blocker·major 0)
- 원문: 실행 폴더에서 정리됨
- 지적 수: blocker 0 · major 0 · minor 4
- 리뷰 대상 커밋: project `a86f80a`(아래 #37 `8dee8a2` 위에 쌓임)
- 실행자: verify 0(unittest 83)·stage_read 0·grep 기대대로(README 옛 안내 0, brief `/project:intake` 1)·AC ID 검사 2(issue 본문 AC 칸 백틱 `-`, 표 밖 행 — 마스터 몫, 본문 고침) → 같은 head 다시 0(해당 없음)

### 결정

| # | 쟁점 (심각도, 역할 r<n>) | 결정 (이유) | 처리 (커밋·위치 / 사용자 문구) |
| --- | --- | --- | --- |
| 1 | `install.py` argparse 전환으로 추가 인자·인자 없음 동작 바뀜 (minor, 리뷰어 r1 #1) | 두기 — 저장소 안 호출처(README:46, `_config.py`:42, git-identity:30)는 모두 `install.py <설정>` 꼴 | - |
| 2 | 기존 호출 회귀 테스트 없음 (minor, r1 #2) | 두기 — issue 완료 조건 범위 밖 | - |
| 3 | 형식 오류 테스트가 그 분기를 타는지 (minor 미확인, r1 #3) | verify 로그에서 `test_bugfix_ac_ids_format_message ... ok` | - |
| 4 | issue 표가 빈 줄로 끊김 (minor, r1 #4) | 마스터가 본문 고침 | project#38 본문 |
