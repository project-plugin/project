# F-PL-21 흐름 밖 merge 전 QA 짧은 경로

- 상태: `draft`
- 작성: 2026-11-30, 1단계 설계 작성자(Opus 5.5, 워크 패키지 `plugin-0-9-0`) / 리뷰: (1단계 리뷰어 — 마스터가 정함)
- 깊이: 깊음
- 개념: K4(판정: 실행자·리뷰어·QA, Draft 게이트), K1(멈춤: 미확인·호출 실패면 Draft 유지), K5(GitLab 쓰기는 마스터)
- 영역 설계: [project Plugin 설계](README.md)
- 요구사항: 채우지 않음 — 작업 방식(Plugin) 영역 요청이라 과제 정의서에 넣지 않음 (요청서 R4 대응, R1·R5는 [F-PL-20](F-PL-20.md)을 씀)
- 읽는 계약: 없음 (GitLab MR·issue·notes·commits GET)
- 변경 예상 지점: CP-27(짧은 경로 대상·MR 본문 블록 형식), CP-4(격리 호출 역할 범위 넓힘), CP-8·CP-9(게이트 입력·GitLab 읽기)
- ADR: 없음 (D6: 짧은 경로 블록은 판정 증거, I7 그대로)
- 근거: [L2 리포트](../../meetings/2026-11-30-plugin-0-9-0/report.md) 지적 C, 사용자 결정 C "+ 코드 리뷰(Fable)까지", 착수안 묶음 B. 사례: project-management !11·!12(마스터가 흐름 밖에서 고치고 일부만 재 "확인 끝" 보고)

## 1. 목적

워크 패키지(0~9) 밖에서 구현 저장소 코드를 고치는 MR도 merge 전에 QA를 거치게 한다. 지금은 원장이 없어 Draft 게이트가 걸리지 않고, 고친 마스터가 스스로 일부만 재고 끝낸다. 짧은 경로는 원장 없이 "쓴 쪽과 판정하는 쪽이 다르다(I3)"와 "통과는 재현 가능한 증거로만(I2)"을 지키게 한다. 틀려도 MR이 그럴듯하게 "확인함"으로 보여 깊음이다.

## 2. 입력과 출력

| 구분 | 항목 | 형식 | 출처 |
| --- | --- | --- | --- |
| 입력 | 대상 issue | 구현 저장소 issue(유형 `bugfix`·`feature`·`chore`·`hotfix`) | GitLab |
| 입력 | 짧은 시나리오 | 시나리오 표(F-PL-06 표지 규칙 그대로) + 화면이면 조합 표([F-PL-20](F-PL-20.md) 3.4) | QA 역할(쓰기 도구 하위 에이전트) |
| 입력 | MR head | 40자 | GitLab |
| 출력 | 시나리오 기록 | 대상 issue 댓글(마스터가 올림), 파일은 실행 폴더 `<workspace>/.runs/<저장소>-<issue>/` | 마스터 |
| 출력 | 실행 증거 | 실행 폴더(F-PL-20 증거 그대로) | 실행자 |
| 출력 | 코드 리뷰·QA 판정 원문 | 실행 폴더 `raw/` | 격리 호출 |
| 출력 | 통과 기록 | MR 본문 `## merge 전 QA (짧은 경로)` 블록(3.3) | 마스터 |
| 출력 | 게이트 | `draft_gate.py --mr <저장소>!<iid> --short-path --out <실행 폴더>` exit 0/1/2(3.4) | 하네스 |
| 출력 | 규칙 | `milestone/short-path.md`(새 파일), `rules/git-workflow.md` 5절 한 줄 링크, `milestone/README.md` 링크 한 줄, `council/isolation.md` 호출 방식 표·묶음 표에 짧은 경로 행(묶음 구성 원본은 여기, `short-path.md`는 링크), `milestone/stages/0-intake.md`와 `rules/git-workflow.md` 1절(issue 만들기)에 hotfix 사후 QA 확인 한 줄·링크(3.5), `STRUCTURE.md` L2 줄에 "짧은 경로(0~9 밖)" | 구현 |

## 3. 동작

### 3.1 대상

| MR | 짧은 경로 |
| --- | --- |
| 구현 저장소(과제 설정 `[workspace] repos`에서 문서 저장소를 뺀 것) MR이고 마스터가 연 것, 워크 패키지에 속하지 않음 | merge 전 필수(화면 여부·파일 종류 무관). `.md`만 바뀐 MR도 대상이다: Plugin 규칙 파일처럼 `.md`가 동작인 저장소가 있고, README 실행 절은 F-PL-20이 실행 명령으로 읽는다. 화면·명령이 없는 바뀜이면 시나리오는 "명령·기대 출력" 한두 행으로 짧다 |
| 워크 패키지 MR(원장이 닫는 issue를 담음) | 대상 아님(0~9 그대로). 게이트는 `--short-path`를 거부(3.4) |
| 라벨 `hotfix` | merge 먼저 허용, merge 뒤 같은 절차(3.5) |
| 사람이 연 MR | 대상 아님(짧은 경로 대상은 마스터가 처음부터 연 MR만, 사용자 결정 2026-11-30 "사람 MR 빼기"). 마스터가 그 일을 맡으면 새 issue·branch·MR로 옮겨 그 MR에서 3.2 순서 그대로 한다(원래 MR을 닫을지는 사람 몫). 에이전트가 맡지 않은 사람 MR은 Plugin 흐름 밖(merge는 사람 몫, 헌법 원칙 7) |
| 문서 저장소 MR | 대상 아님 |

### 3.2 순서

```mermaid
sequenceDiagram
  participant M as 마스터(고치는 쪽)
  participant Q as QA 역할(시나리오)
  participant R as 실행자
  participant V as 코드 리뷰(격리, 리뷰어 등급)
  participant J as QA 판정(격리)
  M->>Q: issue 본문(재현 정보), 화면 정의서·설계 링크
  Q-->>M: 짧은 시나리오 + 조합 표
  M->>M: issue 댓글로 올림 (고치기 전)
  M->>M: 고침 → Draft MR
  M->>R: MR head worktree, 시나리오
  R-->>M: 실행 증거
  M->>V: 묶음(diff, issue, 시나리오)
  V-->>M: 지적 → 리뷰 지적 처리 → 끝남
  M->>J: 묶음(시나리오, issue, 실행 결과)
  J-->>M: 판정
  M->>M: MR 본문 블록 → draft_gate --short-path → exit 0이면 Draft 해제
```

1. **시나리오 먼저:** 고치기 전에 마스터가 QA 역할(쓰기 도구 하위 에이전트에 `qa` 역할 파일)을 불러 짧은 시나리오를 받는다. 고치는 마스터·구현자는 시나리오를 쓰지 않는다. 시나리오는 issue 재현 절차, 고칠 동작, 회귀가 걱정되는 이웃 동작, 화면이면 조합 표를 담는다. "없음" 행은 양성 대조를 함께 쓰고 마스터가 `scenario_ctrl.py`를 돌린다. 마스터가 시나리오를 issue 댓글로 올린다. 마스터는 이 댓글을 올린 **뒤에** 고치는 첫 커밋을 만들고 branch를 처음 push한다. 댓글 시각이 첫 커밋 시각과 그 branch의 첫 push 시각보다 모두 앞서야 한다(3.4 S3).
2. **고침:** 마스터 또는 구현자. MR은 Draft로 연다.
3. **실행:** 실행자가 MR head에서 F-PL-20 조건(같은 경로 성질 worktree, 빈 포트, 첫 화면, 조합)으로 시나리오를 그대로 돌린다. 화면이 없으면 명령·기대 출력.
4. **코드 리뷰:** 격리 호출(`council-isolated`), 모델은 리뷰어 등급([모델 등급](../../../council/models.md)) 안에서 마스터가 고르고, 부른 모델을 블록 `코드 리뷰` 줄의 `<모델>`과 기록에 적는다(모델 고르기 개념 그대로, 역할→모델 직접 연결을 새로 두지 않음). 이 과제에서 Fable을 고르는 것은 사용자 결정 C "코드 리뷰(Fable)까지"이고 기록에 남긴다. Plugin 파일에는 모델 이름을 쓰지 않는다. 묶음 구성은 [격리 호출](../../../council/isolation.md)의 짧은 경로 행(이번에 더함: "4단계 리뷰" 행에서 기능 명세·CP 표 대신 issue 본문·시나리오). 리뷰 원문 머리에 `리뷰 head: <40자>`(한 줄, 그 글자 그대로)와 `모델: <부른 모델>`을 적고, 마스터가 원문을 MR 댓글로 올린다(게이트가 그 댓글 본문의 `리뷰 head:` 줄을 읽음, S5). 지적 처리·재확인·상한·끝나는 조건은 [리뷰 지적 처리](../../../milestone/review.md) 그대로. blocker·major를 고치면 head가 바뀌므로 3을 새 head에서 다시 한다.
5. **QA 판정:** 격리 호출, 묶음은 "7단계 QA 판정" 행에서 AC 표 대신 issue 본문. 결과는 시나리오 행별 `통과`/`실패`/`미확인`과 전체 판정 하나.
6. **기록과 Draft:** 마스터가 MR 본문에 3.3 블록을 쓰고 게이트를 돌린다. exit 0일 때만 Draft를 푼다. 실패 결함은 같은 branch에서 고치고 3부터(재QA는 시나리오 전체, 판정자 재사용은 [재QA 판정자 재사용](../../../milestone/stages/6-7-verify.md#재qa-판정자-재사용)과 같은 규칙).

### 3.3 MR 본문 블록

````
## merge 전 QA (짧은 경로)

- 판정 head: <40자>
- 시나리오: <issue 댓글 링크 …#note_<id>>
- 실행: `<실행 보고 파일 경로>` <측정값 링크 http… 또는 #note_>
- 코드 리뷰: 끝남 — <리뷰 head 40자>, <모델>, 격리, r<n>, <리뷰 원문 MR 댓글 #note_<id>>
- QA 판정: 통과 | 실패 | 미확인 — <판정 원문 MR 댓글 #note_<id>>
````

- 줄 이름은 위 글자 그대로, 블록은 `## merge 전 QA (짧은 경로)` 제목 아래 다음 `## `까지.
- 판정·리뷰 원문은 마스터가 MR 댓글로 파일째 올리고 그 `#note_<id>` 링크만 쓴다(`http…` 파일 링크 등 다른 꼴은 받지 않음: `코드 리뷰` 줄이면 `(S5)`, `QA 판정` 줄이면 `(S1)`).
- 면제 줄은 없다. 사용자 결정 C "미확인·호출 실패면 Draft 유지"대로 짧은 경로는 `통과`만 Draft를 푼다(원장 흐름의 면제 규칙을 가져오지 않음). `미확인`을 풀려면 다시 돌려 `통과`를 받거나, 사용자가 워크 패키지로 옮기라고 한다.

### 3.4 원장 없이 Draft 게이트를 대신하는 조건

`draft_gate.py --short-path`는 원장 대신 MR 본문 블록을 읽는다. GET만 한다(MR, 닫는 issue, 그 issue notes 전 쪽, MR notes 전 쪽, MR commits 전 쪽, 저장소 push 이벤트 전 쪽, 파이프라인). 받은 것은 스냅숏 판 2의 짧은 경로 모드로 저장한다(키 목록은 [F-PL-22](F-PL-22.md) 3.6 한 곳).

| 원래 조건 ([Draft 게이트](../../../milestone/draft-gate.md)) | 짧은 경로 검사 ID | 내용 |
| --- | --- | --- |
| 1. AC 행 통과 + 증거 | S1 | 블록이 있고 5줄이 모두 형식대로. `실행` 줄에 코드 표기 1 이상과 링크 |
| | S2 | `QA 판정` = `통과`. `실패`·`미확인`이면 1(면제 없음) |
| 2. 미확인 0 | S2 | 위와 같음 |
| 3. head 일치·파이프라인 | S4 | `판정 head` = MR 현재 `sha`, `head_pipeline`이 `null`이 아니면 `status = "success"`(`null`이면 이 부분 건너뜀, 5.1) |
| (새) 쓴 쪽 ≠ 판정 쪽 | S5 | `코드 리뷰` 줄이 형식대로이고 줄의 `리뷰 head` = `판정 head`. 리뷰 원문 링크가 `#note_<id>` 꼴이고(아니면 1) 그 id가 스냅숏 `mr_notes`에 있고 `system=false`이며, 그 댓글 본문의 `리뷰 head:` 줄(스냅숏 `head_line`) 값 = `판정 head`(이전 head의 리뷰 댓글을 이으면 1) |
| (새) 시나리오 먼저 | S3 | `시나리오` 링크의 note `updated_at`(고치면 바뀜, 안 고쳤으면 `created_at`과 같음) < ① MR 커밋 중 가장 이른 `committed_date` ② 그 MR source branch의 가장 이른 push 이벤트 `created_at`(`projects/<id>/events?action=pushed&sort=asc`를 `X-Next-Page`가 빌 때까지 모두 받고, `push_data.ref_type = "branch"`·`push_data.ref` = `source_branch`(접두 없음)인 것의 최솟값, 서버 시각이라 로컬 시계에 안 흔들림). ①도 커밋 목록 순서가 아니라 최솟값(5.1). 둘 다 만족해야 함. note가 그 MR이 닫는 issue의 것(`issue_notes`)이고 `system=false`. push 이벤트를 못 찾으면(이벤트 보관 기간 밖 등) exit 2. |

- exit 0 = S1~S5 모두 맞음, 1 = 하나 이상 어긋남. 어긋난 조건마다 한 줄이고 꼴은 `<사유> (S<n>)`(줄 끝이 `(S1)`~`(S5)`, 원장 게이트의 `(G<n>)`와 같은 꼴). 통과한 조건은 줄을 내지 않는다. exit 2 = 입력을 못 읽음·glab 실패, MR이 닫는 issue가 원장 일감 표에 있음(`워크 패키지 MR — --short-path를 쓰지 않습니다`), 닫는 issue 없음, merged MR인데 라벨 `hotfix`가 없음(`merge된 MR — hotfix가 아니면 짧은 경로로 판정하지 않습니다`).
- `--short-path` 없이 원장이 없는 MR은 지금 동작 그대로(바꾸지 않음). 원장이 없는 것을 짧은 경로로 조용히 읽지 않는다.
- 스냅숏 판 2(짧은 경로 모드)를 `--from-snapshot`으로 다시 판정하면 같은 stdout을 낸다. 한계 문장 규칙은 지금 게이트와 같다.
- 모델 이름은 검사하지 않는다(과제·툴 무관). 리뷰어 등급 모델 사용은 `short-path.md` 규칙(지시문)이고 기록은 블록 줄과 리뷰 원문 머리에 남는다. 블록에 적은 모델이 실제로 불렸는지는 AC5가 호출 기록으로 잰다.

### 3.5 hotfix

- 라벨 `hotfix` MR은 시나리오 먼저(3.2-1)를 생략할 수 있고 merge를 먼저 할 수 있다(사람 결정).
- merge 뒤 같은 절차 3~5를 merge commit에서 돌리고, 제목 `## merge 뒤 QA (hotfix)` 블록을 MR 본문에 쓴다(줄은 3.3과 같고 `판정 head` = merge commit). `draft_gate.py --short-path`는 merged MR이고 라벨 `hotfix`가 있을 때만 이 블록을 읽고 S3를 빼고 S4의 비교 대상을 `merge_commit_sha`로 한다. 라벨 없는 merged MR은 exit 2(3.4).
- 실패면 bugfix issue를 열고 사용자에게 올린다.
- 기한(D4): 그 저장소에서 다음 issue나 워크 패키지를 시작하기 전에 사후 QA를 끝낸다. 마스터는 그 저장소의 다음 작업(0단계·issue 만들기) 전에 — 확인 줄은 `0-intake.md`와 Git 절차 1절(issue 만들기)에 링크로 둠 — merge된 `hotfix` MR에 `## merge 뒤 QA (hotfix)` 블록과 게이트 exit 0이 있는지 보고, 없으면 먼저 끝낸다.

## 4. 경계와 예외

| 상황 | 동작 |
| --- | --- |
| 코드 리뷰·QA 판정 호출이 재시도 뒤에도 `실행 안 됨`, 두 번째 `격리 깨짐` | 블록을 쓰지 않거나 `QA 판정: 미확인`. 게이트 exit 1, Draft 유지, 사용자에게 올림 |
| 실행자가 못 돌린 행 | 그 행 `미확인` → 전체 판정 `미확인`, Draft 유지(면제 없음) |
| 시나리오 없이 이미 고침(커밋이 댓글보다 먼저) | S3 실패. 마스터는 시나리오를 받아 올리고, 사용자에게 "시나리오 먼저 어김"을 알림. 면제 대상 아님(S3는 형식·순서 조건) — 사용자가 계속하라고 하면 새 issue·branch로 다시 시작 |
| head 바뀜(리뷰 수정 등) | 3부터 다시. Draft 해제 뒤 바뀌면 다시 Draft(게이트 조건 3과 같음) |
| 저장소에 파이프라인 없음(`head_pipeline: null`) | S4의 파이프라인 부분 생략(지금 게이트와 같음) |

## 5. 완료 조건 (원본)

`<head>` = `project` 구현 branch head, `<base>` = `c6dcf0a`. 게이트 테스트는 지금 `draft_gate.py` 테스트처럼 합성 스냅숏을 쓴다.

| AC ID | 조건 | 기준 (수치·사례) | 증거 종류 | 측정 방법 |
| --- | --- | --- | --- | --- |
| `F-PL-21-AC1` | 규칙 원문 | `<head>` `milestone/short-path.md`에 `고치기 전`·`QA 역할`·`실행자`·`코드 리뷰`·`리뷰어 등급`·`격리 호출`·`## merge 전 QA (짧은 경로)`·`Draft`·`hotfix`·`--short-path` 각 1 이상. `rules/git-workflow.md` 5절과 `milestone/README.md`에 `short-path.md` 링크 각 1. `<head>` `council/isolation.md`에 `짧은 경로` 1 이상, `0-intake.md`에 `hotfix` 1 이상, `STRUCTURE.md` L2 줄에 `짧은 경로` 1. Plugin 전체에 `Fable` 0(모델 이름 없음). `<base>`에 `short-path.md` 없음, isolation.md `짧은 경로` 0(대조). 분량은 [F-PL-23](F-PL-23.md) AC12와 같은 측정(`<head>` exit 0, 기준 판은 이미 실패하므로 대조로 쓰지 않음). `short-path.md`는 마스터 단계 컨텍스트(`함께 읽음` 줄)에 넣지 않음(링크만) | QA 시나리오 | `git -C project grep -c -F`, `git cat-file -e` |
| `F-PL-21-AC2` | 게이트 통과·실패 | 합성 스냅숏의 GitLab 응답 꼴은 5.1 실제 줄과 같은 키·값 꼴. 블록 5줄 모두 맞고 head 같고 리뷰 head = 판정 head, note `updated_at` < 첫 커밋 `committed_date`이고 < 첫 push 이벤트 → exit 0, stdout에 `S1`~`S5` 실패 줄 0. 사례마다 하나씩 깸: 블록 없음(S1), `실행` 줄 링크 없음(S1), `QA 판정: 실패`(S2), `QA 판정: 미확인`(S2, 블록에 옛 꼴 `면제:` 줄을 더해도 1), note `created_at` > 첫 커밋(S3), note `created_at`은 앞이지만 `updated_at`이 첫 커밋 뒤(고친 댓글, S3), 커밋 시각은 note 뒤지만 첫 push 이벤트가 note 앞(S3), 가장 이른 push 이벤트가 둘째 쪽에만 있음(첫 쪽만 읽으면 통과하는 사례, S3 → 1), push 이벤트 없음(exit 2), note가 다른 issue(S3), `system=true` note(S3), 판정 head ≠ MR head(S4), 파이프라인 실패(S4), `head_pipeline: null`(S4 줄 0, 대조), `refs/heads/` 접두를 붙인 `ref`만 있는 이벤트(그 branch 이벤트 없음 → exit 2), 커밋 목록이 최신 먼저인데 첫 줄만 읽으면 통과하는 사례(S3 → 1), `코드 리뷰` 줄 없음(S5), 리뷰 head ≠ 판정 head(S5), 리뷰 링크 note id가 `mr_notes`에 없음(issue 댓글 id를 이음, S5), 리뷰 댓글의 `head_line`이 이전 head(블록 줄은 현재 head, S5), 리뷰 원문 링크가 `http…` 꼴(note 아님, S5), QA 판정 원문 링크가 `http…` 꼴(S1) → 각 exit 1, 줄 끝이 그 `(S<n>)`인 줄 1(정규식 `\(S[1-5]\)$`로 셈). 통과 사례의 그 정규식 줄 0 | 테스트 | `test_f_pl_21_ac2_*` |
| `F-PL-21-AC3` | 원장 MR·입력 오류·스냅숏 | 닫는 issue가 원장 일감 표에 있는 MR에 `--short-path` → exit 2, `워크 패키지 MR` 줄. 닫는 issue 없음 → exit 2. `--short-path` 없이 원장 없는 MR → `<base>`와 같은 exit·stdout(대조). glab 요청은 모두 GET. AC2 통과 사례, S3 실패 사례, S5 실패 사례(리뷰 note가 `mr_notes`에 없음), S5 실패 사례(`head_line`이 이전 head)의 스냅숏을 `--from-snapshot`으로 다시 판정 → 각 stdout이 처음과 바이트 같음. 스냅숏 `mode`가 `short-path`인데 `--short-path` 없이 주면 exit 2 | 테스트 | `test_f_pl_21_ac3_*` |
| `F-PL-21-AC4` | hotfix | merged `hotfix` MR, `## merge 뒤 QA (hotfix)` 블록, 판정 head = `merge_commit_sha` → exit 0, S3 줄 없음. 판정 head = 옛 MR head → exit 1(S4). 같은 MR에 `## merge 전 QA` 블록만 → exit 1(S1). 첫 사례에서 라벨 `hotfix`만 뺌 → exit 2, `hotfix가 아니면` 줄 1 | 테스트 | `test_f_pl_21_ac4_*` |
| `F-PL-21-AC5` | 실제로 한 번 | 6단계, project-management에 시험용 합성 수정 issue·MR 하나(D5)를 만들어 3.2 순서로 돌림(판정 뒤 merge하지 않고 닫고 branch 삭제, `마스터:` 쓰기): 순서: 마스터가 시나리오 댓글을 올린 뒤 첫 커밋·첫 push. 측정: 시나리오 댓글 `updated_at` < 첫 커밋 `committed_date`, < 첫 push 이벤트 `created_at`(전 쪽 받음), QA 판정 전 게이트 exit 1이고 그때 MR `draft=true`, 끝에 블록 5줄, 게이트 exit 0, 코드 리뷰·QA 판정 원문 머리에 `격리 호출`과 묶음 경로, 리뷰 원문 `리뷰 head` = 판정 head, 리뷰 호출 기록(하위 에이전트 jsonl)의 `message.model` = 블록 `코드 리뷰` 줄의 `<모델>` 값. **격리 경로 대조:** 호출 기록에서 tool_use만 뽑아 id 중복을 지운 뒤 `input`의 모든 문자열 값 중 `/`로 시작하는 것을 경로로 보고, 비교 전에 경로와 묶음 경로를 문자열로 정규화(`os.path.normpath`: `..`·`.`·겹친 `/`를 풂, 파일 시스템은 보지 않음)한 뒤 묶음 경로 + `/`로 시작하거나 묶음 경로와 같으면 안(이름이 묶음 이름으로 시작하는 이웃 폴더는 밖), 경로 꼴 값이 없거나 상대 경로뿐인 호출(도구 종류 무관, Bash 포함. 툴이 붙이는 결과 전달 호출은 격리 호출 표대로 뺌)은 `미확인`. 밖 0·`미확인` 0. 이 측정의 대조: 합성 기록(안 1, 이웃 폴더 1, 다른 인자 이름의 밖 경로 1, `<묶음>/../이웃파일` 1)에 같은 셈 → 밖 3 | 구동 측정 | `glab api` GET(MR·notes·commits·events), 게이트 출력, 하위 에이전트 jsonl `jq` 추출 대조(이름 `grep -c` 금지) |

### 5.1 외부 도구 출력 줄 (게이트가 새로 읽는 GitLab 응답)

1단계 규칙 "외부 도구 출력 줄"대로 AC2 합성 스냅숏의 꼴을 이 실제 응답에 맞춘다. 출처는 모든 줄 같음: glab 1.113.0 (d62881304), GitLab 17.3.7(`glab api version`), 2026-11-30 마스터 GET, 계정명만 `<계정>`으로 가림. 작성자는 GitLab을 부르지 않았다.

| 쓰는 곳 | 명령 | 실제 줄(필요한 필드만) |
| --- | --- | --- |
| S3 note (사람 댓글) | `glab api "projects/<id>/issues/<iid>/notes?sort=asc&per_page=100"` (문서 저장소 issue로 받음, PM issue엔 댓글 없음) | `{"id": 78959, "noteable_iid": 88, "noteable_type": "Issue", "created_at": "2026-11-30T13:22:45.406+09:00", "updated_at": "2026-11-30T13:22:45.406+09:00", "system": false}` |
| S3 note (system) | 같은 응답 | `{"id": 78638, "noteable_iid": 88, "noteable_type": "Issue", "created_at": "2026-11-30T09:11:55.047+09:00", "updated_at": "2026-11-30T09:11:55.054+09:00", "system": true}` |
| S3 commit | `glab api "projects/<PM id>/merge_requests/12/commits?per_page=2"` | `{"id": "48c2520596d5b6a0b63696a4db6adc35c0e53045", "committed_date": "2026-11-30T12:28:53.000+09:00", "created_at": "2026-11-30T12:28:53.000+09:00"}` (둘째 줄 `907ac3a…` 12:22:47 — 최신이 먼저 옴) |
| S3 push | `glab api -i "projects/<PM id>/events?action=pushed&sort=asc&per_page=2"` | 머리 `X-Next-Page: 2`, `X-Page: 1`, `X-Total: 47`, `X-Total-Pages: 24`. 본문 `{"action_name": "pushed new", "created_at": "2026-11-25T17:39:11.757+09:00", "push_data": {"ref": "feature/1-<계정>", "ref_type": "branch", "action": "created"}}` |
| S4·S5·hotfix | `glab api "projects/<PM id>/merge_requests/12"` | `{"iid": 12, "sha": "48c2520596d5b6a0b63696a4db6adc35c0e53045", "merge_commit_sha": "c6170a8ec79e2c10aded854d51a1bb412bccc6dc", "state": "merged", "draft": false, "labels": ["bugfix"]}`, `"head_pipeline": null`(CI 없는 저장소) |

**r2에서 더 읽게 된 필드(같은 출처, 2026-11-30 마스터 GET).** r3에서 사람 MR 갈래를 지워 MR 작성자·push 작성자·`glab api user` 줄은 쓰지 않으므로 뺐다.

| 쓰는 곳 | 명령 | 실제 줄(필요한 필드만) |
| --- | --- | --- |
| S5 MR 댓글 | `glab api "projects/<project id>/merge_requests/22/notes?sort=asc&per_page=100"` | `{"id": 69310, "noteable_iid": 22, "noteable_type": "MergeRequest", "created_at": "2026-11-17T17:31:17.835+09:00", "updated_at": "2026-11-17T17:31:17.835+09:00", "system": false}` |
| S5 MR 댓글(system) | 같은 응답 | `{"id": 69080, "noteable_type": "MergeRequest", "created_at": "2026-11-17T14:23:35.812+09:00", "updated_at": "2026-11-17T14:23:35.820+09:00", "system": true}` |

- PM·문서 저장소 MR에는 비system 댓글이 없어 `project` 저장소 MR에서 받았다. 댓글 본문의 `리뷰 head: <40자>` 줄은 이번에 만드는 흐름(3.2-4)이 쓰는 형식이라 외부 도구 출력 줄 규칙의 대상이 아니다. 시험은 그 형식으로 만든 합성 본문을 쓴다.

이 줄에서 정한 것(위 3.4에 반영):

- **note:** system note는 고치지 않아도 `updated_at`이 `created_at`보다 몇 ms 늦다(받은 34개 중 27개가 다르고 모두 system, 비system 7개는 같음). 그래서 S3는 `system=false`인 note만 보고, 비교값은 `updated_at`이다. "고쳤는지"를 `updated_at ≠ created_at`로 따로 판정하지 않는다.
- **commit:** 목록은 최신이 먼저 온다. "가장 이른 `committed_date`"는 순서가 아니라 모든 쪽의 최솟값으로 구한다.
- **push:** `push_data.ref`는 `refs/heads/` 접두 없이 branch 이름 그대로다. `ref_type = "branch"`이고 `ref` = MR `source_branch`인 이벤트 중 `created_at` 최솟값이 첫 push다(새 branch 첫 push는 보통 `action_name` "pushed new", `push_data.action` "created"이지만 판정은 최솟값으로 하고 이 낱말에 기대지 않음). 쪽은 `X-Next-Page`가 빌 때까지 받는다.
- **파이프라인:** `head_pipeline`이 `null`이면 "파이프라인 없음"이고 S4의 파이프라인 부분을 건너뛴다. 값이 있으면 `head_pipeline.status = "success"`만 통과.

## 6. QA 시나리오

QA가 따로 쓴다(`F-PL-21-qa.md`).

## 7. 설계 미정

없음(사용자 결정 2026-11-30로 닫음).

| 항목 | 결정 | 사용자 문구 |
| --- | --- | --- |
| D4 hotfix 사후 QA 기한 | 다음 작업 전: 그 저장소에서 다음 issue·워크 패키지를 시작하기 전 사후 QA 끝(3.5) | "다음 작업 전" |
| D5 AC5를 어느 MR로 재나 | ② 시험용 합성 수정 MR(project-management, merge하지 않고 닫음, branch 삭제) | "전부 권고안대로" |
| D6 I7 해석 | ① 짧은 경로 블록은 판정 증거(head·링크로 거슬러 감). 흐름 밖 수정의 상태는 GitLab issue·MR 자체. I7 그대로, ADR 없음 | "판정 증거로 봄" |

## 8. 작성자가 정한 것

- 시나리오 기록을 issue 댓글로 둔다(원장·문서 저장소가 없으므로). 시각 비교로 "고치기 전"을 잰다(S3). 커밋 시각은 로컬 시계라 첫 push 이벤트(서버 시각)도 함께 본다.
- 게이트는 새 스크립트가 아니라 `draft_gate.py`의 `--short-path` 모드로 한다. 플래그 없이 원장 없는 MR은 지금처럼 exit 1(`이 MR이 걸린 원장이 없습니다`, 조용히 짧은 경로로 읽지 않음).
- 모델 이름은 하네스가 검사하지 않는다(I6).
- S3 위반은 면제 대상이 아니다.
- (r1) 대상에서 `.md`만 바뀐 MR 예외를 지웠다(규칙 `.md`가 동작인 저장소가 있음). 사람 MR은 마스터가 받으면 새 MR로 만든다.
- (r1) 면제 줄을 지웠다. 사용자 결정 C "미확인·호출 실패면 Draft 유지"를 글자 그대로 따름.
- (r1) S3는 note `updated_at`과 push 이벤트 전 쪽으로 잰다. S5는 리뷰 head·리뷰 원문 링크까지 본다. 라벨 없는 merged MR은 exit 2.
- (r1) 스냅숏 판 2 키 목록은 F-PL-22 3.6 한 곳에 둔다. 격리 묶음 구성 원본은 `council/isolation.md`.
- (r2) 모델은 리뷰어 등급 안에서 마스터가 고르고 블록·기록에 적는다(`models.toml`에 역할별 키가 없음, 테크 리드 r2 N2). 이 과제의 Fable은 사용자 결정 C.
- (r3, 사용자 결정 2026-11-30 "사람 MR 빼기") r2의 사람 MR 갈래(작성자 ≠ 게이트 계정, S3 사람 MR 분기, `gate_user`)를 지웠다. 대상은 마스터가 처음부터 연 MR만이고, 사람 MR을 맡으면 새 issue·branch·MR로 옮긴다(r1 안). 계정으로 사람·마스터를 가르는 비교가 없어져, 게이트를 어느 계정으로 받든 결과가 같다(테크 리드 r3 N3, 반론자 r3 #7·#34의 뿌리).
- (r3) 리뷰·판정 원문 링크는 `#note_<id>` 하나로 좁혔다(테크 리드 r3 N4).
- (r2) S5는 리뷰 댓글 본문의 `리뷰 head:` 줄을 판정 head와 대조한다. 스냅숏에는 본문 대신 그 줄 값만 둔다(F-PL-22 3.6, 본문에 있을 수 있는 긴 글·비밀값을 스냅숏에 남기지 않음).
- (r2) 실패 줄 꼴은 `… (S<n>)`로 고정.

## 9. 새 수단 3문

| 수단 | ① 붙는 ID | ② 있는 것으로 되나 | ③ 지우거나 합칠 것 |
| --- | --- | --- | --- |
| `milestone/short-path.md` | K4, I2·I3 | 워크 패키지 0~9를 그대로 돌리면 원장·문서 MR 셋·회고까지 붙어 한 줄 수정에 무거움. 단계 파일 6-7·review·isolation을 링크로 다시 씀 | 없음 — 이유: 흐름 밖 수정 규칙이 지금 어디에도 없음(요청서 3절 "기존 문서와 다른 점") |
| `draft_gate.py --short-path` | K4, I2·I5 | 새 스크립트 대신 게이트에 모드를 더함(받기·스냅숏·한계 문장 재사용) | 없음 |
