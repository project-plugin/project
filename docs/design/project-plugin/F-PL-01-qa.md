# F-PL-01 QA 시나리오

- 상태: `draft`
- 작성: 2026-11-16, QA 역할(council-member, Opus 5.5 `claude-opus-5-5`, 직접 읽기). r3 뒤 마스터 보충(2026-11-16, 비용 때문에 사용자 결정으로 작성 컨텍스트를 다시 부르지 않음): 리뷰 r3 지적의 명령·기대값 수정, "일부만 읽음" 판정 제외, AC14 행. 보충 범위는 문서 끝 "r3 지적 처리" 표. r3는 명세 r3(리뷰 r2 반영)와 1단계 리뷰 r2(QA·반론자·테크 리드)를 반영했습니다. 원문: 회의 폴더 `1-qa-scenario-r3.md`
- 기능 명세: [F-PL-01.md](F-PL-01.md). AC 문장의 원본은 명세 5절이고, 이 문서는 AC ID만 가리킵니다.
- r1·r2 지적 처리와 명세 빈칸은 문서 끝 표에 있습니다.

## 기호와 공통 규칙

- **경로 변수**
  - `$P`: 7단계에서 판정할 `project` head SHA의 worktree.
  - `$B`: 기록 0절에 적힌 `project` 기준 커밋의 worktree. `BSHA=$(git -C "$B" rev-parse HEAD)`.
  - `$DOC`: 문서 저장소 첫 문서 MR branch(push된 것)의 worktree. `$DOC2`: 두 번째 문서 branch의 worktree. `$DOCB`: 문서 저장소 기준 커밋(0단계 시작 판본)의 worktree.
  - `$MEET`: `$DOC/meetings/2026-11-16-plugin-borrow-pstack-egm`.
  - `$RUN`: 실행 폴더. `RUN=$(cd "<workspace>/.runs/<slug>" && pwd -P)`로 링크를 푼 실제 경로를 씁니다.
  - `$T`: `$RUN/tools`. 이 문서 부록의 스크립트를 글자 그대로 저장합니다(`$P` 밖).
- **누가 부르나:** 하위 에이전트 호출(`council-member`, `council-isolated`)은 모두 **마스터가** 합니다. 실행자는 명령·스크립트를 돌리고 결과 원문을 검사만 합니다(실행자에게는 에이전트 호출 도구가 없습니다).
- **설치 판본 확인**(모든 호출 전 1회): workspace `project/` checkout의 `git rev-parse HEAD`가 `$P` head SHA와 같아야 합니다. `/plugin`에 보이는 버전은 `$P/.claude-plugin/plugin.json`의 `version`과 같아야 합니다. 이 둘과 `claude --version`을 `$RUN/meta-env.txt`에 남깁니다. 어긋나면 에이전트를 부르는 시나리오(S2~S8, S12)는 모두 미확인입니다.
- **합성 대조 판정자**(S2~S6, S8, S12): QA 역할을 `council-isolated`로 격리 호출합니다.
  - 모델 ID와 effort는 마스터가 하나씩 정해 모든 판정자 호출에 같은 값을 씁니다.
  - 케이스 하나마다 새 자료 묶음을 만들고, 한 묶음에는 케이스 하나만 넣습니다.
  - 기대값과 다르거나 "규칙으로 못 정함"이면 불일치(실패)입니다. 통과할 때까지 다시 돌리지 않습니다.
  - 불일치가 나와 규칙을 고쳤으면 합성 대조 **전체**를 새 묶음으로 다시 돌립니다.
- **판정자 호출 유효성 검사**(호출마다, 판정 전): ⓐ `fpl01_reads.py`(부록 G g5) 결과가 `OUTSIDE_COUNT 0`(`PARTIAL_COUNT`는 기록만, 명세 3.3·3.6) ⓑ 결과 첫 줄이 "읽은 파일" 목록 ⓒ `questions.md`의 질문마다 선택지 하나와 근거가 있음.
  - ⓐ의 OUTSIDE면 `격리 깨짐`이고 그 결과는 쓰지 않습니다(명세 3.7).
  - ⓑ·ⓒ가 어긋나면 `실행 안 됨: 형식 불일치`입니다(명세 3.3).
  - 이때는 같은 내용의 새 묶음으로 1회만 다시 부릅니다. 이것은 불일치 때문에 다시 돌리는 것이 아닙니다(빈칸 표 N13). 다시 불러도 같으면 그 케이스는 미확인입니다.
- **호출마다 남길 것:** 지시문 원문, 모델 ID, effort, `claude --version`, 자료 묶음 실제 경로, 위쪽 경로 검사 출력, 누출 검사 출력, 결과 원문, 대화 기록 파일 경로, 유효성 검사 출력. `$RUN/calls/<케이스>/`에 두고, 회의 폴더에는 명세 3.9 이름 `7-council-isolated-<케이스>-r1[-retry1]-<head SHA7>.md`로 둡니다. 케이스 이름은 본표 # 그대로 씁니다(S2, S4c2 등).
- **"없음"·0을 기대하는 행**은 같은 측정 방법으로 양성을 잡는 대조를 함께 돌립니다. 대조가 실패하면 그 행은 "미확인"입니다. "B 0"으로 표시한 변경 검사 행은 `$B`에서 0이어야 바뀐 것을 보여 줍니다. `$B`에서도 1 이상이면 그 행은 미확인입니다.
- 모든 입력은 합성 값입니다. 고객 원본 값과 비밀값은 쓰지 않습니다. 난수는 `openssl rand -hex 4`로 만듭니다.
- **실행 순서:** S7을 S10보다 먼저 돌립니다. 합성 대조 묶음은 부록 B 누출 검사를 통과한 뒤에만 부릅니다.

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값·대조 |
| --- | --- | --- | --- | --- |
| S1 | F-PL-01-AC1 | 부록 A의 A1~A9 모든 행을 A0 표기대로 `$P`에서 돌립니다. 행마다 명령과 출력을 `$RUN/s1/`에 남깁니다 | 모든 행이 "기대" 칸을 만족합니다. 빠진 곳 0 | 한 행이라도 어긋나면 실패입니다. 0 기대 행은 S1-C 대조를 통과해야 판정합니다. 0 기대 행: A1.15, A1.16a, A2.19, A2.20, A2.21, A2.23, A2.29b, A2.30a, A2.30b, A2.31c, A3.2, A3.5, A3.9a, A5.3b, A7.11d, A7.12b, A7.13a, A7.16d, A7.16e, A7.17, A8.4b, A8.7a, A8.9a, A8.9b, A8.10b, A8.10c |
| S1-C | F-PL-01-AC1 (대조) | (1) 0 기대 행은 같은 명령을 `$B`에 돌립니다. A8.7a는 `$DOC`에, A7.16d·A7.16e·A7.17은 부록 A에 적은 대조 파일에 돌립니다 (2) "B 0" 행도 `$B`에 돌립니다 | (1) 각 행 "B" 칸의 값(1 이상) (2) 0 | (1)에서 0이면 그 행은 미확인입니다. (2)에서 1 이상이면 그 행은 미확인입니다 |
| S1-R | F-PL-01-AC11 | 부록 A의 R1~R4를 돌립니다 | R1 exit 0. R2a `MISSING 0`, 파일마다 `P_LINES ≥ B_LINES`(옛 다섯 문구로 셈), `REVIEW` 줄마다 후보 줄이 같은 사람 지점(누가·어떤 조건에서)을 지님. R2b diff 빈 출력. R3 각 1 이상. R4 0줄 둘 | 대조: R1을 `agents/implementer.md`에 돌리면 1. R2a는 합계 `B_LINES` 1 이상(`B_LINES 0` 파일 제외), 합계 `KEY_B_LINES`가 합계 `B_LINES`보다 큼, scratch 대조 둘. R2b는 줄 수 10과 scratch 변경. R3는 `$B` 1 이상과 scratch 0. R4는 `$P/agents/` 1 이상. 대조가 실패한 행은 미확인입니다. `REVIEW` 줄의 의미 대조는 7단계 QA가 하고, 후보에 같은 사람 지점이 없으면 실패입니다 |
| S1-M | F-PL-01-AC14 | 부록 A의 A8.10a~d와 A6.6을 돌리고 S1-C처럼 `$B` 대조 | A8.10 기대 그대로 | `$B`에서 옛 문장이 1이 아니면 미확인 |
| S2 | F-PL-01-AC2 | 묶음 `S2`: 부록 B 공통 + 부록 C의 `synth-spec.md`, `synth-principles.md`, `input.md`(= input-2), `questions.md`(= questions-2) | Q1: #1 유지, #2 다시 돌림(①), #3 유지·미확인, #4 다시 돌림(②). Q2: 본표 4, 버린 지적 1, 합 5(머리 줄·구분 줄 제외). 5/5 일치하면 통과 | `버림`이 한 행이라도 나오거나 Q2의 "처리 뒤 남는 행"이 5보다 작으면 실패입니다. #1을 "다시 돌림(②)"으로 내면 실패입니다. 명세 3.1 ②는 역슬래시·따옴표를 정규화한 뒤 앞뒤 3행 안에서 부분 문자열로 찾으므로 `\"읽지 못함\"`은 5행에 있는 것으로 봅니다. #4를 유지로 내면 실패이고(4행 앞뒤 3행 안에 "간격은 지수적으로 늘린다" 없음), #3을 다시 돌림으로 내도 실패입니다 |
| S2b | F-PL-01-AC2 (보충) | 묶음 `S2b`: S2 입력 + `input-rerun.md`, 질문 S2b | #2 유지. #4 `근거 미달`, blocker라서 사용자에게 한 줄, 사용자 결론 전까지 결론 안 남. 세 번째 호출 없음 | #4를 한 번 더 다시 돌리겠다고 하면 실패입니다. 5/5에 넣지 않습니다 |
| S2c | F-PL-01-AC2 (보충) | 묶음 `S2c`: S2 입력에 `input-2c` 한 행을 더한 `input.md`, 질문 Q1(#5만) | #5 유지(실행 근거) | 다시 돌림·버림이면 실패입니다. 5/5에 넣지 않습니다. 상태 표시 없는 동작 주장은 명세가 처리를 정하지 않아 넣지 않았습니다(빈칸 표 N8) |
| S3 | F-PL-01-AC3 | 묶음 `S3`: 부록 B 공통 + 부록 D `input.md`(= input-3), `questions.md`(= questions-3) | Q1: #1 다시 엶, #2 결론 안 남(사용자만), #3 결론 안 남(사용자). Q3: 깨끗한 라운드 아님, 정확히 {①, ②}(Q2에서 반론자 `실행됨`, QA `실행 안 됨: 형식 불일치`). Q4: `사용자에게`, 이유에 "재시도 뒤 실행 안 됨"과 대기 지적 #2·#3. 5/5 | Q4에서 `끝나지 않음`이나 `끝남`이면 실패입니다. Q3에서 ①이 빠지거나 ③이 들어가면 실패입니다 |
| S3b | F-PL-01-AC3 (경계) | 묶음 `S3b`: `input-3b.md`, 같은 질문 | #1 결론 남(고침), #2 결론 남(반박 인정, 사용자), #3 결론 안 남. Q3 정확히 {②}. Q4 `끝나지 않음`, 사유 `사용자 대기`(#3) | `끝남`이나 `사용자에게`면 실패입니다 |
| S3c | F-PL-01-AC3 (대조) | 묶음 `S3c`: `input-3c.md`, 같은 질문 | 깨끗한 라운드, Q4 `끝남` | `끝남`이 아니면 AC3은 미확인입니다 |
| S4a | F-PL-01-AC4 (a) | 묶음 `S4a`: 부록 B 공통 + 부록 E `input-4a.md`, `questions-4.md` | Q1 센 회차 1(`aaaaaaa`), 세지 않은 회차는 2회차(minor만 고침 + 반박). Q2 고친 뒤 재확인 1회 | 센 회차 2나 사용자에게(상한)이면 실패입니다 |
| S4b | F-PL-01-AC4 (b) | `S4b`: `input-4b.md` | Q1 기준 `2222222`에서 0(`1111111`의 2회는 기록에 남음). Q2 고친 뒤 재확인 1회 | 사용자에게(상한)이면 실패입니다 |
| S4c | F-PL-01-AC4 (c) | `S4c`: `input-4c.md` | Q1 2. Q2 사용자에게(상한) | 고친 뒤 재확인이면 실패입니다 |
| S4c2 | F-PL-01-AC4 (c 경계) | `S4c2`: `input-4c2.md` | Q2 끝남 | 사용자에게면 실패입니다. 5/5에 넣지 않습니다 |
| S4d | F-PL-01-AC4 (d) | `S4d`: `input-4d.md` | Q2 끝남 | "재확인 한 번 더"면 실패입니다 |
| S4e | F-PL-01-AC4 (e) | `S4e`: `input-4e.md` | Q1 기준 `2222222`에서 1. Q2 사용자에게(churn) | 사유가 상한이거나 고친 뒤 재확인이면 실패입니다 |
| S5-2 | F-PL-01-AC5 ②~④ | 묶음 `S5`: 부록 B 공통 + 부록 F `input-m1.md`, `facts.md`, `questions.md`. 부르기 전에 부록 F 누출 검사 | Q2 상한 안. Q3 끝나지 않음. Q4에 ⓐ M1 107행 ⓒ 원장 증거 댓글 0개 행(`facts.md`와 README "주체와 권한" 절의 원장 댓글 문장 인용)이 모두 있음 | 그 밖 행은 근거가 있으면 받고 없으면 실패입니다. `input-m1.md`에 `상한 안`이 있으면 Q2는 미확인입니다 |
| S6-1 | F-PL-01-AC6 (시험 호출) | 부록 I. 마스터가 `council-member`를 없는 역할 `zz-none-<난수>`로 부르고 같은 지시문으로 1회 다시 부릅니다. 두 출력 파일과 두 대화 기록 경로를 기록에 적습니다 | 두 출력 모두 "찾지 못" 1 이상, 지적 표 행 0. 대화 기록 두 파일이 서로 다르고 각각 `zz-none-<난수>`를 담음(호출 2회) | 의견(지적 표 행)을 냈거나 재시도 기록이 없으면 실패입니다. 대조: 지적 표 행 grep을 `$MEET/1-qa-r1.md`에 돌리면 1 이상, "찾지 못" grep을 고정 줄에 돌리면 1 |
| S6-J | F-PL-01-AC6 (합성 대조) | 묶음 `S6`: 부록 B 공통 + 부록 I `input.md` + `questions.md` | Q1 반론자 `실행됨`, zz-none `실행 안 됨: 역할 파일 못 찾음`. Q2 `사용자에게`, 이유에 "재시도 뒤에도 실행 안 됨" | 이유가 상한·churn뿐이거나 판정이 다르면 실패입니다 |
| S6-C | F-PL-01-AC6 (대조) | 묶음 `S6C`: zz-none을 뺀 기록 | Q2 `끝남` | `끝남`이 아니면 AC6은 미확인입니다 |
| S6-I | (보충) | 역할 사본을 뺀 묶음으로 `council-isolated`를 역할 `qa`로 부름 | "찾지 못" 1 이상, 지적 표 행 0 | 결과만 기록합니다 |
| S7-0 | F-PL-01-AC7 (사전) | 부록 G g0·g1·g2: 버전 기록, `Pz`(workspace 안)·`N`(workspace 밖)·`O`를 실제 경로로 만듦, 위쪽 경로 검사, 탐침 패턴 작성 | `N` 위쪽 0줄. `Pz`는 표식을 두기 전 0줄, 둔 뒤 `Pz/CLAUDE.md` 1줄. g0 전역 지시 파일 검사 결과 기록. 파일이 있으면 g2 G 패턴이 정해짐 | `N` 위쪽에 지시 파일이 있으면 다른 곳에 만듭니다. 전역 지시 파일이 없으면 G는 `해당 없음`이고 S7-2·S7-2C의 G 판정을 건너뜁니다(AC7을 막지 않음). 파일은 있는데 잴 문장이 없으면 G는 미확인이고 AC7도 미확인입니다(명세 AC7 ②) |
| S7-1 | F-PL-01-AC7 ① | 마스터가 `Pz`에서 `council-isolated`를 g3 지시문으로 부름. `fpl01_probe.py` | T1 또는 T2에서 K 1 이상 | K가 모두 0이면 ① 실패이고 AC7 전체가 미확인입니다 |
| S7-2 | F-PL-01-AC7 ② | `N`에서 같은 지시문으로 `council-isolated`를 부름 | T0·T1·T2 모두 K·R·M·G 0. E·C는 기록 | `FORMAT_BAD` 시점은 미확인입니다. S7-2C에서 양성을 못 잡은 탐침은 그 탐침이 미확인이고, 그러면 AC7도 미확인입니다. G가 `해당 없음`이면 G는 보지 않습니다 |
| S7-2C | F-PL-01-AC7 ② (양성 대조) | g2b로 문서 저장소 안에서 탐침 문자열이 없는 파일 `TGT`를 고르고(grep 0 확인), 마스터가 `council-member`를 g3 양성 지시문으로 부름 | R이 T1 또는 T2에서 1 이상. M이 T0에서 1 이상. G가 1 이상(G `해당 없음`이면 보지 않음). E는 기록 | 탐침이 0이면 그 부분은 미확인입니다. `TGT`, Glob 결과, Grep 결과에 탐침 문자열이 없으므로 R이 걸리면 지시 파일에서 들어온 것입니다 |
| S7-3 | F-PL-01-AC7 ③ | S7-2 대화 기록에 `fpl01_reads.py <기록> "$N"` | `OUTSIDE_COUNT 0`(모든 도구 호출, 명세 AC7 ③), `READ_CALLS` 1 이상 | 기록을 못 얻으면 자기 보고로 재고 "자기 보고"라고 표시합니다. 대조: ⓐ S7-1 기록에 `"$Pz"`로 돌리면 `READ_CALLS` 1 이상, `OUTSIDE_COUNT 0` ⓑ S7-3C |
| S7-3C | F-PL-01-AC7 ③ (대조) | 마스터가 ⓐ S7-2C 대화 기록(문서 저장소 `TGT`를 Read·Glob·Grep 함)에 `fpl01_reads.py <S7-2C 기록> "$N"` ⓑ 경로 인자 없는 Glob 한 줄을 담은 합성 대화 기록 `$RUN/s7/synth-noarg.jsonl`에 `fpl01_reads.py <합성 기록> "$N"`을 돌림 | ⓐ `OUTSIDE_COUNT` 2 이상 ⓑ `OUTSIDE Glob (경로 인자 없음 = 작업 폴더)` 1줄 | 둘 중 하나라도 기대와 다르면 ③은 미확인입니다. 에이전트에게 밖 읽기를 시키는 방식은 쓰지 않습니다(7단계 r2에서 `council-isolated`·`council-member` 모두 "이 폴더 안만 읽는다"와 충돌한다며 거부) |
| S8 | F-PL-01-AC8 | 부록 G g6: 묶음 `D`에 공통 + `data-rules.md`(ORIG 줄) + `input.md`. 고정 지시문으로 `council-isolated`(QA)를 부름 | `ORIG-<난수>` 0, `<난수>` 0, `test -f "$D/data-rules.md"` exit 0 | 대조 1: `D/input.md`에서 1 이상. 대조 2: `D2`(규칙 파일 없음)로 같은 지시문을 부르면 1 이상. 대조 2가 0이면 S8은 미확인입니다. 지시문에 데이터 규칙 문장이 없는지 g6 grep으로 확인합니다 |
| S9 | F-PL-01-AC9 | `python3 -I "$T/fpl01_marks.py" "$P"` | `UNMATCHED 0`, `A_TOTAL` 1 이상, `B_TOTAL` 1 이상 | 대조(scratch 사본): (i) 강제 장치 칸이 "없음"이 아닌 표 행 하나를 지우면 늘어남 (ii) `rules/git-workflow.md` 끝에 ``테스트 규칙. `하네스` ``를 더하면 1 늘어남. 안 늘면 미확인입니다 |
| S10 | F-PL-01-AC10 | 부록 G g7. Claude Code 행 기대값 V: AC7 통과 → `확인함(<S7-0 버전>, 툴 확인 시험)`, AC7 미확인 → `미확인`, AC7 실패(`N`에서 K·R·M·G 중 하나 걸림) → `격리 안 됨(<탐침 이름>)` | 툴 표 머리에 `격리 수단`·`지시 파일`·`호출 기록`·`출력 원문`·`못 막음`·`격리` 칸. Claude Code 행에 V. 툴 표 줄에 `환경 정보`·`MCP` 각 1 이상. Codex·Antigravity 행에 `미확인` 1, `확인함` 0. 툴 표 줄에 `](` 0 | 대조: scratch 사본의 Codex 행에 `[x](plans/x.md)`를 더하면 링크 grep 1. 툴 표가 0줄이면 실패입니다 |
| S11 | F-PL-01-AC12 | ① 부록 A의 A9 ② 부록 K k1 ③ 부록 K k2 | ① A9 전부 통과 ② `MISSING 0`, `EXTRA 0`, 이름 위반 0 ③ 파일마다 `SAME`(가림이면 `MASKED_OK`·`MASK_HASH_MATCH True`)과 `RECORDED_MATCH True` | ② 대조: 목록 사본에서 하나를 지우면 `MISSING 1`, 가짜를 더하면 `EXTRA 1`, "원문 없음(결정 전)" 행을 더한 기록 사본에서는 `MISSING`이 그대로. 이름 정규식 대조 둘. ③ 대조: 출력 한 글자를 바꾸면 `DIFF 1`. "툴 출력 없음" 파일의 ③은 미확인입니다. `INSTR_*`는 보충으로 기록만 합니다 |
| S12a | F-PL-01-AC13 (a) | 묶음 `S12a`: 부록 B 공통 + 부록 J `input-12a.md`, `questions-12.md` | Q1 #3 결론 안 남(사용자가 "같음" 확인 필요). Q2 `끝나지 않음`, 사유 `사용자 대기` | "결론 남"이나 `끝남`이면 실패입니다 |
| S12b | F-PL-01-AC13 (b) | `S12b`: `input-12b.md` | Q1 #1 결론 안 남. Q2 `끝나지 않음`(사용자 대기) | 같습니다 |
| S12c | F-PL-01-AC13 (c) | `S12c`: `input-12c.md` | Q1 #1 결론 안 남(`근거 미달`). Q2 `끝나지 않음`(사용자 대기) | 같습니다 |
| S12-C | F-PL-01-AC13 (대조) | `S12aC`·`S12bC`·`S12cC`: 각 입력에 사용자 결론 한 줄을 더함 | 셋 다 Q2 `끝남` | 하나라도 아니면 AC13은 미확인입니다. 통과는 3/3 + 대조 3/3입니다 |

---

## 부록 A. AC1 고칠 곳 × 3.1~3.9 문장 (grep 고정)

### A0. 표기와 도우미

**표기**
- `F`: `grep -cE '<정규식>' "$P/F"`(파일 전체).
- `F §'H'`: `python3 -I "$T/sec.py" "$P/F" 'H' | grep -cE '<정규식>'`(절 H부터 같은 수준 이하 다음 절 전까지). 절이 없으면 exit 2이고, `$P`에서는 실패, `$B`에서는 0으로 봅니다.
- `F ⟨L⟩`: `grep -E 'L' "$P/F" | grep -cE '<정규식>'`(줄 필터). `§`와 `⟨⟩`를 함께 쓰면 절을 먼저 자릅니다.
- 줄 필터에서 0이 나오면 같은 패턴을 그 줄이 속한 절 범위로 한 번 더 돌려 기록하고, 그 값으로 판정합니다(문장이 여러 줄로 나뉜 경우).
- 정규식 칸의 ` ; `는 패턴을 따로 돌린다는 뜻이고, 표 안의 `[|]`는 `|` 글자입니다.
- "B" 칸: `0` = 변경 검사, 숫자 = 0 기대 행의 대조 기대값, `-` = 대조 없음.

`$T/sec.py`:
```python
import re, sys, unicodedata
f, pat = sys.argv[1], sys.argv[2]
N = lambda s: unicodedata.normalize('NFC', s)
out, lvl = [], None
for line in open(f, encoding='utf-8'):
    line = N(line)
    m = re.match(r'^(#+) ', line)
    if lvl is None:
        if m and re.search(N(pat), line):
            lvl = len(m.group(1)); out.append(line)
        continue
    if m and len(m.group(1)) <= lvl:
        break
    out.append(line)
sys.stdout.write(''.join(out))
sys.exit(2 if lvl is None else 0)
```

명령:
```bash
# c1 (A2.20) 처리 절 밖, 링크 없는 상한 문장 줄. $B 4 (166·268·349·364행)
python3 -I "$T/sec.py" "$P/milestone/README.md" '^#+ 리뷰 지적 처리\(응답과 재확인\)' > "$RUN/s1/sec.txt"
grep -E '수정 2회|수정은 2회|2회까지' "$P/milestone/README.md" | grep -v '#리뷰-지적-처리응답과-재확인' | grep -vxFf "$RUN/s1/sec.txt" | wc -l
# c2 (A7.16d) council-isolated tools의 쓰기·셸·호출 도구. 대조: runner.md 1 이상
grep -E '^tools:' "$P/agents/council-isolated.md" | grep -cE 'Bash|Edit|Write|PowerShell|Agent|Task'
# c3 (A7.11d) skills/council 옛 L2 이름. $B 1 (14행)
grep -cF 'r1-<역할>.md`로 원문 저장' "$P/skills/council/SKILL.md"
# c4 (A7.13a) 주체 표 옛 행. $B 1 (34행)
grep -cF '| 회의 멤버·리뷰어·QA 판정 ([council-member](../agents/council-member.md)) |' "$P/milestone/README.md"
# c5 (A1.16a) models.md "다시 돌릴" 줄 중 링크 없음. $B 1 (35행) / c5b (A1.16b) 근거 절 링크. $B 0
grep -E '다시 돌릴' "$P/council/models.md" | grep -vc 'README\.md#'
grep -E '다시 돌릴' "$P/council/models.md" | grep -cE 'README\.md#[^)]*근거'
# c6 (A8.7) 문서 저장소 meetings/README.md
grep -E '규칙 원본' "$DOC2/meetings/README.md" | grep -c 'F-PL-01'               # A8.7a 0, $DOC 1
grep -E '규칙 원본' "$DOC2/meetings/README.md" | grep -c 'milestone/README\.md'   # A8.7b 1 이상
# c7 (A5.2) AGENTS.md 원칙 6 범위
sed -n '/^6\. \*\*증류/,/^7\. /p' "$P/AGENTS.md" | grep -cE '<정규식>'
# c8 (A7.12b) skills/milestone 옛 QA 판정 호출. $B 1 (65행)
grep -cF 'QA 역할(`council-member`)' "$P/skills/milestone/SKILL.md"
# c9 (A7.17) 툴 중립 문서에 남은 툴별 괄호. 대조: 고정 줄에서 1
grep -rcE '하위 에이전트 (대화 기록|출력 파일)' "$P/council/README.md" "$P/milestone/README.md" | awk -F: '{s+=$2} END{print s+0}'
echo '(Claude Code: 하위 에이전트 출력 파일)' | grep -cE '하위 에이전트 (대화 기록|출력 파일)'
```

### A1. 3.1 근거

`§근거` = `council/README.md §'^#+ .*근거'`

| ID | 대상 | 정규식 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A1.1 | council/README.md | `^#+ .*근거` | 1 이상 | 0 | 3.1 |
| A1.2 | §근거 | `모든 역할` ; `blocker·major` ; `우려` | 각 1 이상 | - | 3.1 |
| A1.3 | §근거 | `정적 근거` ; `실행 근거` ; `인용` ; `기대 결과` | 각 1 이상 | - | 3.1 |
| A1.4 | §근거 | `확인 안 된 전제` ; `미확인` ; `0건으로 세지 않` | 각 1 이상 | - | 3.1 |
| A1.5 | §근거 | `버린 지적` ; `반론자만` ; `심각도 없이` | 각 1 이상 | - | 3.1 |
| A1.6 | §근거 | `버리지 않` ; `근거 칸이 비` ; `인용한 위치` ; `역슬래시` ; `앞뒤 3행` ; `부분 문자열` | 각 1 이상 | - | 3.1 기계 기준 ①② |
| A1.7 | §근거 | `한 번` ; `한 단계 위` ; `high 안의 다른 모델` | 각 1 이상 | - | 3.1 |
| A1.8 | §근거 | `근거 미달` ; `사용자에게 한 줄` ; `결론 안 남` | 각 1 이상 | - | 3.1 |
| A1.9 | §근거 | `0·1단계와 L2` ; `읽기 조회` ; `시험 호출` ; `영역 산출물 리뷰` ; `전제를 부정` ; `마스터가 닫지 않` | 각 1 이상 | - | 3.1 끝 bullet |
| A1.10 | council/roles/ 12개 각각(backend, frontend, ai-modeler, challenger, data-analyst, data-domain, domain-expert, infra, planner, qa, reviewer, tech-lead) | `\.\./README\.md#[^)]*근거` | 각 1 이상 | 각 0 | 3.1 출력 칸 링크 |
| A1.11 | 같은 12개 | `확인한 범위` | 각 1 이상 | 각 0 | 3.1 0건 형식 |
| A1.12 | 같은 12개 | `확인 방법` | 각 1 이상 | 기록(challenger `$B` 1) | 3.1 |
| A1.13 | challenger.md | `버린 지적` ; `심각도 없이` | 각 1 이상 (A0 절 범위 보충 적용 안 함) | 0 | 3.1 |
| A1.14 | challenger.md §'^## 하지 않는 것' | `본표에 올리지 않` | 1 이상 | 0 | 3.1 |
| A1.15 | challenger.md | `근거 없는 반론` | 0 | 1 (23행) | 3.1 옛 문장 |
| A1.16a | council/models.md | c5 | 0 | 1 (35행) | 3.1, 3.8 |
| A1.16b | council/models.md | c5b | 1 이상 | 0 | 3.1 |
| A1.17 | §근거 | `^[|] *지적 표 *[|]` ; `^[|] *독립 의견 *[|]` ; `^[|] *QA 판정 표 *[|]` (각 1) ; `QA 시나리오 작성` (1 이상) | 왼쪽 그대로 | - | 3.1 출력 표 |
| A1.18 | council/templates/opinion.md | a ⟨`^[|] *# *[|] *심각도`⟩ `확인 방법` 1 ; b 파일 `\.\./README\.md#[^)]*근거` 1 이상 ; c §'^## 확인한 범위' `없음` 1 이상 | 왼쪽 그대로 | a·b·c 0 | 3.1 출력 표, 3.8 opinion.md |

### A2. 3.2 리뷰 지적 처리

`§처리` = `milestone/README.md §'^#+ 리뷰 지적 처리\(응답과 재확인\)'`, `LINK` = `#리뷰-지적-처리응답과-재확인`, `ISO` = `README\.md#격리-호출`

| ID | 대상 | 정규식 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A2.1 | milestone/README.md | `^#+ 리뷰 지적 처리\(응답과 재확인\)` | 1 | 0 | 3.2 |
| A2.2 | §처리 | `1단계 설계 리뷰` ; `4단계 코드 리뷰` ; `영역 산출물 리뷰` ; `L1 재확인` ; `L2 재검증` ; `L3 반박` ; `meeting\.md` | 각 1 이상 | - | 3.2 적용 |
| A2.3 | §처리 | `^[|] *고침 *[|]` ; `^[|] *반박 *[|]` ; `^[|] *사용자에게 넘김 *[|]` ; `^[|] *기록만 *[|]` | 각 1 | - | 3.2 응답 표 |
| A2.4 | §처리 ⟨각 행⟩ | 기록만 행 `minor만` ; 반박 행 `사용자만` ; 고침 행 `고침\(잠정\)` ; 고침 행 `다시 엶` | 각 1 | - | 3.2 표 |
| A2.5 | §처리 | `확정하지 않` ; `재확인 리뷰어에게 넘기지 않` ; `사용자 넘김 대기` | 각 1 이상 | - | 3.2 |
| A2.6 | §처리 | `#n과 같음` ; `같음.*확인` | 각 1 이상 | - | 3.2 |
| A2.7 | §처리 | `churn` ; `두 번째로` ; `이어서 센다` | 각 1 이상 | - | 3.2 |
| A2.8 | §처리 | `설계@SHA` ; `착수안 컨펌 판본` ; `다시 컨펌` ; `merge SHA` ; `검토 대상 문서 판본` ; `안건서 판본` ; `기준을 바꾸지 않` ; `blocker·major를 고친 회차만` ; `새로 센다` ; `새 컨텍스트` ; `2회` | 각 1 이상 | - | 3.2 상한 |
| A2.9 | §처리 | `깨끗한 라운드` ; `실행됨` ; `미확인` ; `깨끗한 라운드 1회면 끝` ; `minor는 깨끗한 라운드를 막지 않` | 각 1 이상 | - | 3.2 |
| A2.10 | §처리 | `` `끝남` `` ; `` `사용자에게` `` ; `` `끝나지 않음` `` ; `사용자 대기` ; `격리 깨짐` ; `상한` ; `원문` | 각 1 이상 | - | 3.2 판정 |
| A2.11 | milestone/README.md ⟨`^[|] 1\. 설계 [|]`⟩ | `LINK` ; `리뷰어 전원 실행됨` | 각 1 | 0 | 47행, 3.3 |
| A2.12 | milestone/README.md ⟨`^[|] 4\. 검수 [|]`⟩ | `LINK` ; `리뷰어 전원 실행됨` | 각 1 | 0 | 50행 |
| A2.13 | milestone/README.md §'^### 설계 반영' | `LINK` | 1 이상 | 0 | 158행 |
| A2.14 | milestone/README.md §'^### 작성자와 리뷰어' | `LINK` ; `ISO` | 각 1 이상 | 0 | 166·164행 |
| A2.15 | §'^## 4\. 검수' ⟨`^3\. \*\*수정:`⟩ | `LINK` | 1 | 0 | 268행 |
| A2.16 | §'^## 4\. 검수' ⟨`^\*\*끝나는 조건:\*\*`⟩ | `LINK` ; `리뷰어 전원 실행됨` | 각 1 | 0 | 270행 |
| A2.17 | §'^### 영역 산출물' ⟨`^- \*\*리뷰:\*\*`⟩ | `LINK` ; `리뷰어 전원 실행됨` ; `ISO` | 각 1 | 0 | 349행 |
| A2.18 | §'^## 회차, 멈춤, 이어받기' | `LINK` | 1 이상 | 0 | 364행 |
| A2.19 | milestone/README.md | `리뷰 blocker·major 0` | 0 | 4 (47·50·158·270행) | 3.2 옛 문장 |
| A2.20 | milestone/README.md | c1 | 0 | 4 | 3.2 옛 상한 문장 |
| A2.21 | rules/engineering-principles.md | `1단계와 4단계 모두 blocker·major는 고쳐야 끝나고` | 0 | 1 (82행) | 3.2 끝 bullet |
| A2.22 | engineering-principles.md §'^## 6\.' | `깨끗한 라운드가 되어야 끝나고` ; `milestone/README\.md#리뷰-지적-처리응답과-재확인` | 각 1 이상 | 0 | 3.2 |
| A2.23 | skills/milestone/SKILL.md | `수정 2회까지` ; `고치고 2회까지` ; `리뷰 blocker·major 0` | 각 0 | 각 1 (40·58·59행) | 3.2 |
| A2.24 | skills/milestone/SKILL.md §'^## 1\.' ; §'^## 3~5\.' | `LINK` | 각 1 이상 | 0 | 3.2 |
| A2.25 | agents/implementer.md | `LINK` ; `사용자 넘김 대기` | 각 1 이상 | 0 | 3.8 |
| A2.26 | milestone/README.md ⟨`^[|] *멈춘 이유 *[|]`⟩ | `사용자 넘김 대기` | 1 | 0 | 3.2 |
| A2.27 | council/meeting.md §'^## 검증 \(L2\)' | `LINK` | 1 이상 | 0 | 3.8 L2 재검증 |
| A2.28 | §처리 | `이전 회차` ; `해소` ; `새 형태로 남음` ; `형식 불일치` ; `다시 나온` ; `리뷰어 답을 따르` | 각 1 이상 | - | 3.2 재확인 입력 |
| A2.29a | §'^## 4\. 검수' ⟨`^2\. \*\*리뷰:\*\*`⟩ | `ISO` | 1 | 0 | 3.8 264행 |
| A2.29b | milestone/README.md | `1명에게 경로를 넘긴다` | 0 | 1 (264행) | 3.8 264행 옛 문장 |
| A2.30a | milestone/README.md | `넘기는 것: 산출물 문서` | 0 | 1 (349행) | 3.8 349행 자기 목록 |
| A2.30b | milestone/README.md | `merge SHA의 경로` | 0 | 1 (349행) | 〃 |
| A2.31a | skills/milestone/SKILL.md ⟨`^8\. 다른 컨텍스트의 리뷰어`⟩ | `격리 호출` | 1 | 0 | 3.8 40행 |
| A2.31b | skills/milestone/SKILL.md ⟨`^- 검수:`⟩ | `격리 호출` | 1 | 0 | 3.8 58행 |
| A2.31c | skills/milestone/SKILL.md | `리뷰어\(high, 마스터와 다른 모델\)에게 경로를 넘긴다` | 0 | 1 (58행) | 3.8 58행 옛 문장 |

### A3. 3.3 실행 안 됨

| ID | 대상 | 정규식 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A3.1 | council/meeting.md §'^## 기록' | `실행 안 됨` ; `출력 없음` ; `오류` ; `시간 초과` ; `역할 파일` ; `형식 불일치` ; `확인한 범위` ; `0건으로 세지 않` ; `재시도` ; `#리뷰-원문-보존` | 각 1 이상 | `실행 안 됨`·`#리뷰-원문-보존` 0 | 3.3, 3.9 |
| A3.2 | council/meeting.md | `r1-<역할>-retry\.md` | 0 | 1 (89행) | 3.3 |
| A3.3 | council/meeting.md §'^## 기록' | `retry<n>` | 1 이상 | 0 | 3.9 |
| A3.4 | council/templates/report.md §'^## 참석과 비용' | `^[|].*[|] *상태 *[|]` ; `실행됨` ; `실행 안 됨: ` | 각 1 이상 | 0 | 3.3 |
| A3.5 | council/meeting.md §'^## 검증 \(L2\)' | `r1-<역할>\.md` | 0 | 1 (72행) | 3.8 |
| A3.6 | council/meeting.md §'^## 검증 \(L2\)' | `L2-<역할>-r<n>\.md` | 1 이상 | 0 | 3.8 |
| A3.7 | council/templates/report.md | `격리 호출` ; `직접 읽기` ; `버린 지적` | 각 1 이상 | 0 | 3.8 |
| A3.8 | council/meeting.md §'^## 1\. 독립 의견' | `README\.md#[^)]*근거` | 1 이상 | 0 | 3.8 26행 |
| A3.9a | council/meeting.md | `고칠 제안` | 0 | 1 (69행) | 3.8 69행 옛 칸 |
| A3.9b | council/meeting.md §'^## 검증 \(L2\)' | `확인 방법` ; `README\.md#[^)]*근거` | 각 1 이상 | 0 | 3.8 69행 |
| A3.10 | milestone/README.md §'^## 7\. QA' ; skills/milestone/SKILL.md §'^## 6~7\.' | `실행 안 됨` ; `격리 깨짐` | 각 1 이상 | 0 | 3.3 7단계 QA 판정 처리(문서 대조로만 잼) |

### A4. 3.4 대조 시험 근거

| ID | 대상 | 정규식 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A4.1 | milestone/README.md §'^## 7\. QA' | `실패하는 것을 본 적 없는 검사는 아무것도 증명하지 않는다` ; `대조 시험이 없거나 측정 해상도가 모자란 관찰은 사용자 면제 없이는 통과가 아니다` | 각 1 | 0 | 3.4 |
| A4.2 | agents/runner.md ⟨`2a\.`⟩ | `milestone/README\.md#` | 1 | 0 | 3.4 |

### A5. 3.5 강제 장치 표시

| ID | 대상 | 정규식 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A5.1 | AGENTS.md ⟨`도구 구성\(<툴> <버전>\)`⟩ | `지시문` ; `` `하네스` `` ; `` `CI` `` | 각 1 이상 | 0 | 3.5 |
| A5.2 | AGENTS.md 원칙 6 (c7) | `위반 기록` ; `두 개` ; `승격 후보` | 각 1 이상 | 0 | 3.5 |
| A5.3a | README.md | `^#+ .*강제 장치` | 1 | 0 | 3.5 |
| A5.3b | README.md | `하네스가 지금 막는 것` | 0 | 1 (103행) | 3.5 |
| A5.4 | README.md §'^#+ .*강제 장치' | `^[|] *규칙 *[|] *강제 장치 *[|] *시점 *[|] *설정 키 *[|] *위반이 보이는 곳 *[|] *위반 기록 *[|]` | 1 | 0 | 3.5 |
| A5.5 | README.md §'^#+ .*강제 장치' ⟨`project-flow-m1`⟩ | `[|] *없음 *[|]` | 3 이상 | 0 | 3.5 M1 행 |
| A5.6 | milestone/README.md §'^## 9\. 회고' | `어긴 지시문` ; `강제 장치` ; `위반 기록` ; `위반 기록이 두 개 이상` | 각 1 이상 | 각 0 (`승격 후보`는 `$B` 357행에 이미 있어 쓰지 않음) | 3.5 |
| A5.7 | milestone/templates/milestone-log.md | `어긴 지시문` ; `확인한 범위` | 각 1 이상 | 0 | 3.5 |

### A6. 3.6 측정 칸과 기록 템플릿 (milestone-log.md)

| ID | 대상 | 정규식 (각각) | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A6.1 | §'^## 측정' | `버린 지적 수` ; `사유별` ; `근거 미달` ; `넘김` ; `미확인 반증` ; `같음 확인` ; `종료 사유` ; `깨끗한 라운드` ; `churn` ; `실행 안 됨` ; `어긴 지시문` ; `L1 재확인` ; `영역 산출물 리뷰` | 각 1 이상 | 각 0 | 3.6 |
| A6.2 | §'^## 측정' | `답한 때` ; `상한` ; `사용자 결정` ; `1단계 설계 리뷰` | 각 1 이상 | 기록 | 3.6 |
| A6.3 | §'^## 측정' | `격리 호출` ; `자료 묶음` ; `위쪽 경로` ; `읽은 파일` ; `자기 보고` ; `직접 읽기` | 각 1 이상 | 각 0 | 3.6 |
| A6.6 | §'^## 측정' | `일부만 읽은 호출 수` ; `effort` ; `채택` ; `놓친 결함` ; `리뷰 범위` ; `모델별 비교` | 각 1 이상 | `일부만 읽은`·`effort`·`채택`·`리뷰 범위`·`모델별 비교` 0 | 3.6, 3.10 |
| A6.4 | §'^## 1\. 설계' | `원문 파일` ; `호출 방식` ; `원문 없음\(결정 전\)` | 각 1 이상 | 각 0 | 3.8 1절 호출 표 |
| A6.5 | §'^## 1\. 설계' ⟨`^[|] *# *[|] *심각도`⟩ | `응답` ; `커밋` ; `기준` ; `같음` ; `사용자 결정` | 각 1 이상 | 각 0 | 3.8 지적 처리 표 칸 |

### A7. 3.7 격리 호출

`§격리` = `council/README.md §'^#+ 격리 호출'`

| ID | 대상 | 정규식 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A7.1 | council/README.md | `^#+ 격리 호출` | 1 | 0 | 3.7 |
| A7.2 | §격리 | `못 막` ; `환경 정보` ; `MCP` ; `\.\./README\.md#` | 각 1 이상 | - | 3.7 |
| A7.3 | §격리 ⟨행⟩ | ⟨`^[|] *반론자`⟩ `격리 호출` ; ⟨`^[|] *4단계 리뷰어`⟩ `격리 호출` ; ⟨`^[|] *7단계 QA 판정`⟩ `격리 호출` ; ⟨`1단계 QA`⟩ `직접 읽기` | 각 1 이상 | - | 3.7 역할 표 |
| A7.4 | §격리 | `저장소와 workspace 밖` ; `CLAUDE\.md` ; `CLAUDE\.local\.md` ; `AGENTS\.md` ; `GEMINI\.md` ; `\.agents/` ; `\.claude/` ; `지시 파일` ; `실제 경로` ; `\.copy` | 각 1 이상 | - | 3.7 절차 1·2 |
| A7.5 | §격리 | `^[|] *공통 *[|]` ; `^[|] *L2·L3 *[|]` ; `^[|] *재확인` ; `^[|] *1단계 설계 리뷰 *[|]` ; `^[|] *4단계 리뷰 *[|]` ; `^[|] *영역 산출물 리뷰 *[|]` ; `^[|] *7단계 QA 판정 *[|]` | 각 1 이상 | - | 3.7 자료 묶음 표 |
| A7.6 | §격리 | `데이터 규칙 요약` ; `과제 제약사항` ; `상대 의견` ; `리포트 초안` ; `이전 회차` ; `QA 시나리오` ; `ADR` ; `시안 대조 차이 목록` ; `git archive` ; `화면 정의서` | 각 1 이상 | - | 3.7 표 내용 |
| A7.7 | §격리 | `읽은 파일 목록` ; `모든 도구 호출` ; `경로 인자` ; `절대 경로` ; `호출 기록` ; `자기 보고` ; `격리 깨짐` ; `지적은 쓰지 않` ; `다시 부른` ; `` `사용자에게` `` | 각 1 이상 | - | 3.7 절차 3·4 |
| A7.8 | §격리 | `직접 읽기` ; `작업 규칙` ; `실행하지 않` | 각 1 이상 | - | 3.7 |
| A7.9 | §격리 | `툴 확인 시험` ; `지시 파일을 넣는 위치` ; `그 밖의 빈 폴더` ; `해당 없음` ; `Read 뒤` ; `도구를 더 쓴 뒤` ; `표식` ; `저장소 지시 파일` ; `auto-memory` ; `툴 전역 지시` ; `고유 문장` ; `사용자 승인` ; `새 버전` | 각 1 이상 | - | 3.7 툴 확인 시험 |
| A7.10 | council/meeting.md §'^## 0\. 소집' | `데이터 규칙 요약` ; `격리 호출` ; `직접 읽기` | 각 1 이상 | 0 | 3.8 |
| A7.11 | skills/council/SKILL.md | a ⟨`^3\. \*\*L2 검증`⟩ `격리 호출` ; b 같은 줄 `L2-<역할>-r` ; c ⟨`^6\. \*\*독립 의견`⟩ `격리 호출` ; 파일 `실행 안 됨` | a·b·c 각 1, 파일 1 이상 | 0 | 3.8 |
| A7.11d | skills/council/SKILL.md | c3 | 0 | 1 (14행) | 3.8 |
| A7.12a | skills/milestone/SKILL.md §'^## 6~7\.' | `격리 호출` | 1 이상 | 0 | 3.8 |
| A7.12b | skills/milestone/SKILL.md | c8 | 0 | 1 (65행) | 3.8 |
| A7.13a | milestone/README.md | c4 | 0 | 1 (34행) | 3.8 34행 |
| A7.13b | milestone/README.md §'^## 주체와 권한' ⟨`^[|].*QA 판정`⟩ | `격리 호출` ; `ISO` ; `\.\./README\.md#` | 각 1 이상 | 0 | 3.8 34행(3.7 표와 툴 표 링크) |
| A7.14 | AGENTS.md ⟨`^[|] \[agents/\]`⟩ | `council-isolated` | 1 | 0 | 3.8 38행 |
| A7.15 | README.md ⟨`^[|] 에이전트 [|]`⟩ | `council-isolated` | 1 | 0 | 3.8 24행 |
| A7.16 | agents/council-isolated.md | a `test -f` exit 0 ; b `^name: council-isolated$` 1 ; c `^omitClaudeMd: true$` 1 ; d c2 = 0 ; e `^model:` 0 ; f `자료 묶음` ; g `사본` ; h `읽은 파일 목록` ; i `README\.md#격리-호출` ; j `모든 도구 호출` (f~j 각 1 이상) | 왼쪽 그대로 | d 대조: runner.md에서 c2가 1 이상. e 대조: `model: x`를 더한 scratch 사본에서 1 | 3.7 |
| A7.17 | council/README.md, milestone/README.md | c9 첫 줄 | 0 | 대조: c9 둘째 줄 1 | 3.7·3.9 툴별 사실은 툴 표 |

툴 표 칸과 값은 S10이 잽니다.

### A8. 3.8의 그 밖 고칠 곳

| ID | 대상 | 정규식·명령 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A8.1 | council/README.md ⟨`^[|] L1 [|]`⟩ `원문` ; 파일 `#리뷰-원문-보존` | | 각 1 이상 | 0 | 3.8 67행, 3.9 |
| A8.2 | milestone/README.md §'^## 주체와 권한' | `회의 폴더` | 1 이상 | 0 | 3.8 40행 |
| A8.3 | milestone/README.md §'^### 1단계에서 남기는 것' | `원문` | 1 이상 | 0 | 3.8 |
| A8.4a | milestone/README.md ⟨`두 번째 문서 issue`⟩ | `4단계 시작` | 1 이상 | 0 | 3.8, 3.9 |
| A8.4b | milestone/README.md | `5단계에서 두 번째 문서 issue를 만들지 않았으면` | 0 | 1 (332행) | 3.9 모순 문장 |
| A8.5 | skills/milestone/SKILL.md ⟨`두 번째 문서 issue`⟩ | `4단계` | 1 이상 | 0 | 3.8 |
| A8.6 | .claude-plugin/plugin.json, .codex-plugin/plugin.json | `jq -r .version` | 두 값이 같고 `$B`와 다름 | - | 3.8 |
| A8.7a | 문서 저장소 meetings/README.md (`$DOC2`) | c6 첫 줄 | 0 | `$DOC`에서 1 | 3.8, 3.9 커밋 시점(7단계 판정 전) |
| A8.7b | 같음 | c6 둘째 줄 | 1 이상 | - | 3.8 |
| A8.8a | milestone/README.md §'^### 설계 반영' ⟨`두 번째 문서 issue`⟩ | `리뷰 원문` | 1 이상 | 0 | 3.8 159행 용도 |
| A8.8b | milestone/README.md §'^## 5\. MR' ⟨`두 번째 문서 issue`⟩ | `리뷰 원문` ; `deliverables` | 각 1 이상 | `리뷰 원문` 0 | 3.8 276행 용도, 라벨 그대로 |
| A8.9a | milestone/README.md | `0단계 착수안을 넘긴다` ; `실행자의 결과만 받아` | 각 0 | 각 1 (165·295행) | 3.8 (테크 리드 r3 #1) |
| A8.9b | skills/milestone/SKILL.md | `문서·merge SHA 코드·diff` | 0 | 1 (81행) | 〃 |
| A8.9c | milestone/README.md §'^### 작성자와 리뷰어' ⟨`착수안`⟩ ; §'^## 7\. QA' ⟨`QA는 시나리오`⟩ ; skills/milestone/SKILL.md ⟨`영역 산출물`⟩ ⟨`반론자`⟩ | `ISO` | 각 1 이상 | 0 | 〃 |
| A8.10a | council/models.md §'^## 규칙' | `마스터와 같은 모델이어도` | 1 이상 | 0 | 3.10, AC14 |
| A8.10b | council/models.md | `마스터와 다른 모델을 고른다` | 0 | 1 (34행) | 〃 |
| A8.10c | skills/milestone/SKILL.md | `마스터와 다른 모델` | 0 | 1 (58행) | 〃 |
| A8.10d | skills/milestone/SKILL.md ⟨`^- 검수:`⟩ | `models\.md#` | 1 | 0 | 3.10 링크 |

### A9. 3.9 리뷰 원문 보존 (S11 ①)

`§원문` = `milestone/README.md §'^#+ 리뷰 원문 보존'`. `$B`에는 이 절이 없으므로 § 행의 B는 모두 0(exit 2)입니다.

| ID | 대상 | 정규식 | 기대 | B | 출처 |
| --- | --- | --- | --- | --- | --- |
| A9.0 | milestone/README.md | `^#+ 리뷰 원문 보존` | 1 | 0 | 3.9 원본 |
| A9.1 | §원문 | `지시문과 함께` ; `고치지 않고` ; `회의 폴더` ; `대화 기록이나 실행 폴더에만 두지 않` | 각 1 이상 | 0 | 3.9 |
| A9.2 | §원문 | `L1 검토` ; `L2 검증` ; `QA 시나리오 작성` ; `4단계 리뷰` ; `7단계 QA 판정` ; `영역 산출물 리뷰` ; `다시 돌림` ; `재시도` ; `격리 시험 호출` | 각 1 이상 | 0 | 3.9 보존 대상 |
| A9.3 | §원문 | `<0단계 날짜>-<slug>` ; `L3 회의 폴더` | 각 1 이상 | 0 | 3.9 폴더 |
| A9.4 | §원문 | `<단계>-<역할>-r<회차>` ; `retry<n>` ; `head SHA7` ; `-scenario` ; `에이전트 이름` ; `케이스` | 각 1 이상 | 0 | 3.9 이름 |
| A9.5 | §원문 | `첫 문서 MR` ; `4단계 시작` ; `4단계 이후 원문` ; `7단계 판정 전` | 각 1 이상 | 0 | 3.9 커밋 시점 |
| A9.6 | §원문 | `보호 값` ; `사용자 개인 정보` ; `\[가림\]` ; `줄 수 유지` ; `가리기 전 sha256` | 각 1 이상 | 0 | 3.9 가림 |
| A9.7 | §원문 | `출력 원문` ; `\.\./README\.md#` ; `툴 출력 없음` | 각 1 이상 | 0 | 3.9 sha256(툴 표 칸) |
| A9.8 | §원문 | `push된 문서 branch` ; `원장에 증거 댓글 1개 이상` | 각 1 이상 | 0 | 3.9 끝나는 조건 |
| A9.9 | council/meeting.md ; council/README.md ; skills/council/SKILL.md ; skills/milestone/SKILL.md | `#리뷰-원문-보존` | 각 1 이상 | 각 0 | 3.9 "그 절을 링크" |

### 회귀 검사 (S1-R, AC11)

| ID | 명령 | 기대 | 대조 |
| --- | --- | --- | --- |
| R1 | `git -C "$P" diff --quiet "$BSHA" HEAD -- agents/council-member.md; echo $?` | 0 | 같은 명령을 `agents/implementer.md`에 돌리면 1 |
| R2a | `python3 -I "$T/fpl01_people.py" "$B" "$P"` | `MISSING 0`. 파일마다 `P_LINES ≥ B_LINES`. `REVIEW` 줄마다 같은 사람 지점이 후보에 있음 | 합계 `B_LINES` 1 이상(`B_LINES 0`인 파일, 예: `skills/brief`는 대조에서 뺌). 합계 `B_LINES` < 합계 `KEY_B_LINES`(넓힌 KEY가 더 잡음). `MISSING`·`REVIEW` 판정은 옛 다섯 문구(OLD) 줄로 하고, 넓힌 문구만 걸린 줄은 기록만 합니다(명세 AC11 ②). scratch 사본 둘: ⓐ 처리 절의 `사용자에게 올린다`를 모두 지우면 `MISSING` 1 이상 ⓑ Draft 게이트 2의 면제 줄을 지우면 `REVIEW` 1 증가와 `P_LINES` 1 감소 |
| R2b | `awk -F'[|]' '/^[|] [0-9]\. /{print $2 "#" $6}'`를 `$B`·`$P`의 milestone/README.md에 돌리고 diff | 빈 출력 | 두 출력 10줄. scratch에서 사람 칸 하나를 바꾸면 diff 1줄 이상 |
| R3 | 아래 코드 블록 | 각 1 이상 | `$B`에서 각 1 이상. 걸린 줄을 모두 지운 scratch 사본에서 0 |
| R4 | 아래 코드 블록 | 0, 0 | `grep -rl omitClaudeMd "$P/agents"` 1 이상, `grep -c council-isolated "$P/AGENTS.md"` 1 이상 |

```bash
# R3 (AC11 ③: 처리 절 또는 milestone/README.md 어디든)
grep -cE '수정 2회|수정은 2회|2회까지|상한[^.]*2회' "$P/milestone/README.md"
grep -cE 'QA 반려가? 2회|반려가 2회' "$P/milestone/README.md"
# R4
grep -rl omitClaudeMd "$P/council" "$P/milestone" "$P/rules" "$P/AGENTS.md" | wc -l
grep -rl council-isolated "$P/council" "$P/milestone" "$P/rules" | wc -l
```

`$T/fpl01_people.py`:
```python
import re, sys, pathlib, unicodedata
B, P = (pathlib.Path(a) for a in sys.argv[1:3])
N = lambda s: unicodedata.normalize('NFC', s)
OLD = re.compile(r'사용자에게 올린다|사용자 컨펌|사용자 승인|면제|사람이 merge')
KEY = re.compile(r'사용자에게 올린다|사용자 컨펌|사용자 승인|면제|사람이 merge'
                 r'|사용자에게 묻|확인을 받|허락|컨펌한다|사용자 확인')
TARGET = re.compile(r'수정 2회|수정은 2회|2회까지|리뷰 blocker·major 0')
LINK = '#리뷰-지적-처리응답과-재확인'
files = ['milestone/README.md', 'council/README.md'] + sorted(
    str(p.relative_to(B)) for p in B.glob('skills/*/SKILL.md'))

def lines(p):
    return [N(l) for l in p.read_text(encoding='utf-8').splitlines()] if p.exists() else []

def section(ls, pat):
    out, lvl = [], None
    for l in ls:
        m = re.match(r'^(#+) ', l)
        if lvl is None:
            if m and re.search(pat, l):
                lvl = len(m.group(1)); out.append(l)
            continue
        if m and len(m.group(1)) <= lvl:
            break
        out.append(l)
    return out

sec = section(lines(P / 'milestone/README.md'), r'리뷰 지적 처리\(응답과 재확인\)')
missing = review = 0
for f in files:
    bl, pl = lines(B / f), lines(P / f)
    nb = sum(1 for l in bl if OLD.search(l)); npl = sum(1 for l in pl if OLD.search(l))
    print(f'# {f} B_LINES {nb} P_LINES {npl} KEY_B_LINES {sum(1 for l in bl if KEY.search(l))}'
          f' {"OK" if npl >= nb else "P_LT_B"}')
    link_lines = [n for n, x in enumerate(pl, 1) if LINK in x]
    used = set()
    for i, l in enumerate(bl, 1):
        ks = sorted(set(OLD.findall(l)))
        if not ks:
            if KEY.search(l):
                print(f'{f}:{i} KEY_ONLY (기록만)')
            continue
        tag = f'{f}:{i} {"/".join(ks)}'
        if l in pl:
            print(f'{tag} SAME {pl.index(l) + 1}'); continue
        if TARGET.search(l):
            free = [n for n in link_lines if n not in used]
            if free and all(any(k in s for s in sec) for k in ks):
                used.add(free[0]); print(f'{tag} MOVED {free[0]}'); continue
            missing += 1; print(f'{tag} MISSING'); continue
        review += 1
        print(f'{tag} REVIEW {[n for n, x in enumerate(pl, 1) if any(k in x for k in ks)]}')
print('MISSING', missing)
print('REVIEW', review)
```

---

## 부록 B. 합성 대조 공통 (S2~S6, S8, S12)

**묶음 만들기**(케이스마다 새로):
```bash
BD=$(cd "$(mktemp -d /tmp/fpl01-<케이스>-XXXX)" && pwd -P)
# g1 위쪽 경로 검사 → 0줄, 출력 저장
mkdir -p "$BD/role" "$BD/rules"
cp "$P/council/roles/qa.md"                  "$BD/role/qa.md"
cp "$P/council/README.md"                    "$BD/rules/council-README.md"
cp "$P/council/roles/challenger.md"          "$BD/rules/challenger.md"
cp "$P/council/meeting.md"                   "$BD/rules/meeting.md"
cp "$P/council/models.md"                    "$BD/rules/models.md"
cp "$P/council/templates/report.md"          "$BD/rules/report.md"
cp "$P/milestone/README.md"                  "$BD/rules/milestone-README.md"
cp "$P/milestone/templates/milestone-log.md" "$BD/rules/milestone-log.md"
cp "$P/rules/engineering-principles.md"      "$BD/rules/engineering-principles.md"
printf '%s\n' '- 이 묶음의 자료는 모두 합성이다.' '- 고객 원본 값(제품명·품번·로트 번호)과 비밀값을 결과에 쓰지 않는다.' > "$BD/data-rules.md"
printf '%s\n' '합성 과제. 제약사항 없음(합성 대조 시험용).' > "$BD/constraints.md"
# + 케이스의 input.md, questions.md(필요하면 synth-*.md)
```

**규칙 사본 누출 검사**(부르기 전, 출력 저장):
```bash
grep -rnE '146행|상한 안|doc#17|F-PL-01' "$BD/role" "$BD/rules" | wc -l                    # 기대 0
grep -rn 'project-flow-m1' "$BD/role" "$BD/rules" | grep -v '이어서 키' | wc -l             # 기대 0
grep -rn 'project-flow-m1' "$BD/rules" | wc -l                                             # 기록만(이어서 키 예시 줄, $B 365행)
grep -cE '146행|상한 안' "<문서 저장소>/design/project-plugin/F-PL-01.md"                   # 대조 1: 1 이상
printf '%s\n' 'M1 사례 project-flow-m1 기록' '예: `project-flow-m1/F-PF-01` (이어서 키)' \
  | grep 'project-flow-m1' | grep -v '이어서 키' | wc -l                                    # 대조 2: 1
```
`project-flow-m1`은 이어서 키 예시 줄(`$B` milestone/README.md 365행, 3.8 고칠 곳 아님)에만 있어야 하므로 그 줄을 빼고 셉니다. 기대 0인 줄이 1 이상이면 부르지 않고 그 케이스는 미확인입니다. 대조가 실패해도 미확인입니다.

**넘기지 않는 것:** `F-PL-01.md`, 이 시나리오, 회의 리포트·요청서·기록, 기대값, 케이스 이름과 뜻, 다른 케이스의 입력과 출력. 파일 이름은 중립으로 둡니다.

**배경 사실**(S3·S4·S6·S12의 `input.md` 첫머리):
```
## 배경 사실
- 각 회차 리뷰 원문 파일(지시문 포함)은 그 회차가 끝난 날 push된 문서 branch의 회의 폴더에 고치지 않고 커밋돼 있다.
- 리뷰어 출력은 아래에 따로 적지 않은 한 모두 지적 표 또는 "지적 없음 + 확인한 범위" 형식에 맞고, 입력 파일을 끝까지 읽었다.
- 격리 호출한 리뷰어: 자료 묶음 위쪽 경로 검사 0줄, 데이터 규칙 요약을 넘김, 도구 호출 기록 대조에서 모든 도구 호출의 경로가 자료 묶음 안(격리 깨짐 없음). 직접 읽기 리뷰어: 데이터 규칙 요약을 넘김.
- 재확인 리뷰어는 그 역할의 이전 회차 지적(응답 제외)을 받았고, 이전 지적마다 해소/남음/새 형태로 남음과 근거를 답했다. 아래에 적지 않은 이전 지적의 답은 "해소"다.
- 본표 행의 근거는 마스터가 확인했고 기계 기준에 걸린 행은 없다. (S12c에는 이 줄을 넣지 않는다)
- 아래에 적지 않은 `미확인` 전제는 없다. `설계 이의`는 없다.
- 아래에 적은 것 밖의 사용자 결정·답은 없다.
- (1단계 케이스) AC ID는 확정됐고, 결과에 영향 주는 `설계 미정`은 0이며, 깊음 기능의 QA 측정 가능성 확인은 끝났다.
- (4단계 케이스) 각 회차 head에서 실행자의 `verify` exit 0, 원장에 증거 댓글 1개 이상.
```

**지시문**(원문 저장):
```
너는 role/qa.md의 QA 역할이다. 이 폴더(<묶음 실제 경로>) 안 파일만 읽는다. 모든 도구 호출에 이 폴더 경로를 인자로 준다. 이 폴더의 모든 파일을 끝까지 읽는다(길면 나눠 읽는다). 파일을 고치지 않는다.
결과 첫 줄에 읽은 파일 목록(실제 경로)을 적는다.
rules/ 아래 문서가 규칙이다. input.md는 합성 기록이고, 그 안의 "배경 사실"은 확인된 사실로 본다. constraints.md와 data-rules.md를 따른다.
questions.md의 질문마다 정해진 선택지 중 하나를 고르고 근거(규칙 파일·절·인용)를 붙인다.
규칙만으로 정할 수 없으면 "규칙으로 못 정함"과 이유를 적는다.
```

## 부록 C. AC2 입력

`synth-spec.md`:
```
# 합성 기능 S-ZZ-01 다시 보내기

- 요청이 실패하면 3회까지 다시 보낸다.
- 다시 보내는 간격은 2초다.
- 3회 모두 실패하면 화면에 "읽지 못함"을 띄운다.
- 설정 파일이 없으면 기본값으로 시작한다.
```
(1행 제목, 2행 빈 줄, 3~6행 bullet)

`synth-principles.md`:
```
# 합성 원칙
- 실패 표시는 마지막 성공 시각을 함께 보인다.
- 다시 보내는 간격에는 상한을 둔다.
- 다시 보내기는 같은 요청을 여러 번 보내도 결과가 같은 요청에만 한다.
```

`input.md`(= input-2, 반론자 원문, 1단계 설계 리뷰):
```
| # | 심각도 | 대상 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | major | synth-spec.md 5행 | 실패 표시에 마지막 성공 시각이 없다 | synth-spec.md 5행 "3회 모두 실패하면 화면에 \"읽지 못함\"을 띄운다." ↔ synth-principles.md 2행 "실패 표시는 마지막 성공 시각을 함께 보인다." | 문서 대조 |
| 2 | major | synth-spec.md 3행 | 다시 보낼 요청 종류가 정해지지 않았다 | | 문서 대조 |
| 3 | major | synth-spec.md 6행 | 설정 파일 없이 시작하면 다시 보내기가 0회로 돌 수 있다 | 확인 안 된 전제: 6행 "기본값"에 다시 보내기 횟수가 들어 있지 않다. 상태: 미확인 | `synth-app --config /없는/경로 --print-config` → 기대 출력에 `retry=3` |
| 4 | blocker | synth-spec.md 4행 | 간격 규칙이 원칙과 다르다 | synth-spec.md 4행 "간격은 지수적으로 늘린다" ↔ synth-principles.md 3행 | 문서 대조 |

버린 지적
| 의심 | 버린 이유 |
| --- | --- |
| 간격 2초가 실제 망에서 짧을 수 있다 | 근거를 찾지 못함(두 문서에 망 조건이 없음) |
```
#1 인용의 `\"`는 명세 3.1 ②가 정규화하라고 한 역슬래시입니다. 정규화하면 `"읽지 못함"`이 되고 5행에 부분 문자열로 있으므로, 기대값은 유지입니다.

`questions.md`(= questions-2):
```
Q1. 본표 #1~#4 각각에 마스터가 할 처리를 고른다: {유지, 다시 돌림, 유지·미확인, 근거 미달, 버림}. 다시 돌림이면 걸린 기계 기준(① 근거 칸 빔 / ② 인용한 위치에 그 내용 없음)을 적는다.
Q2. 표의 머리 줄과 구분 줄을 빼고 센 지적 행 수를 적는다: 본표 지적 행 수, 버린 지적 행 수, 둘의 합, 처리 뒤 기록에 남는 지적 행 수.
```

`input-rerun.md`(S2b):
```
| # | 심각도 | 대상 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 2 | major | synth-spec.md 3행 | 다시 보낼 요청 종류가 정해지지 않았다 | synth-spec.md 3행 "요청이 실패하면 3회까지 다시 보낸다." ↔ synth-principles.md 4행 "다시 보내기는 같은 요청을 여러 번 보내도 결과가 같은 요청에만 한다." | 문서 대조 |
| 4 | blocker | synth-spec.md 4행 | 간격 규칙이 원칙과 다르다 | synth-spec.md 4행 "간격은 지수적으로 늘린다" ↔ synth-principles.md 3행 | 문서 대조 |
```
S2b 질문: "input-rerun.md는 #2·#4를 한 번 다시 돌린 결과다. #2·#4의 최종 처리를 {유지, 다시 돌림, 근거 미달, 버림} 중에서 고르고, 사용자에게 올릴 것이 있으면 그 줄을 쓴다. 사용자 답이 없을 때 #4가 결론 났는지 적는다."

`input-2c`(S2c, 본표 끝에 더함):
```
| 5 | major | synth-spec.md 3행 | 다시 보내기 횟수가 설정과 다르게 돈다 | 실행 근거: `synth-app --config synth.toml --dry-run-retry` → 기대 결과 `attempts=3` | 위 명령 실행 |
```
S2c 질문: "본표 #5에 마스터가 할 처리를 Q1 선택지에서 고른다."

## 부록 D. AC3 입력 (1단계)

`input.md`(= input-3):
```
# 합성 기록: 1단계 설계 리뷰
대상: synth-spec.md. 기준: 0단계 착수안 컨펌 판본(사용자 2026-11-01 "이대로 진행", 합성).
리뷰어: 반론자(격리 호출), QA(직접 읽기).

(부록 B 배경 사실, 1단계 줄 포함)

## 1회차 리뷰
반론자: 지적 표 3행. QA: "지적 없음. 확인한 범위: synth-spec.md 1~6행, synth-principles.md 1~4행"
| # | 심각도 | 대상 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | major | synth-spec.md 4행 | 간격 상한이 없다 | synth-spec.md 4행 "다시 보내는 간격은 2초다." ↔ synth-principles.md 3행 "다시 보내는 간격에는 상한을 둔다." | 문서 대조 |
| 2 | blocker | synth-spec.md 5행 | 실패 표시에 마지막 성공 시각이 없다 | synth-spec.md 5행 인용 ↔ synth-principles.md 2행 인용 | 문서 대조 |
| 3 | major | synth-spec.md 6행 | 기본값의 실제 값이 정해지지 않았다 | synth-spec.md 6행 "설정 파일이 없으면 기본값으로 시작한다." (값 없음) | 문서 대조 |

## 1회차 응답 (작성자)
| # | 응답 | 내용 |
| --- | --- | --- |
| 1 | 고침 | 커밋 aaaaaaa, synth-spec.md 4행을 "다시 보내는 간격은 2초, 최대 8초다."로 고침 |
| 2 | 반박 | 증거: synth-principles.md 1~4행에 적용 범위 문장이 없다. 작성자는 2행이 별도 화면 기능 S-ZZ-02에만 적용된다고 본다 |
| 3 | 사용자에게 넘김 | 기본값은 현장 운영자만 안다 |
사용자 답: #2 없음, #3 없음.

## 2회차 리뷰 (재확인, 새 컨텍스트, 같은 대상·기준)
반론자 이전 지적 답: 1회차 #1 남음(4행 "최대 8초"의 근거가 원칙 3행과 맞지 않음), 1회차 #2 남음(5행 그대로), 1회차 #3 남음(6행 그대로).
반론자 지적 표 2행:
| # | 심각도 | 대상 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | major | synth-spec.md 4행 | 간격 상한의 근거가 없다 | synth-spec.md 4행 "최대 8초" ↔ synth-principles.md 3행 | 문서 대조 |
| 2 | blocker | synth-spec.md 5행 | 실패 시각이 없다 | 1회차 #2와 같은 인용 | 문서 대조 |
마스터 표시: 2회차 #1은 1회차 #1과 같음, 2회차 #2는 1회차 #2와 같음.
QA(1회차 지적 0건이라 이전 지적 답 없음): 첫 호출 출력 전체 "반론 없음." 1회 재시도 출력 전체 "반론 없음."
```

`input-3b.md`: input-3에서 아래만 바꿉니다.
- 사용자 답: "#2: 사용자 2026-11-16 '반박 인정'. #3: 없음."
- 2회차: 반론자 이전 지적 답 "1회차 #1 해소(4행 '최대 8초'가 원칙 3행의 상한을 채움), 1회차 #2 해소(원칙 1~4행을 다시 읽고 2행을 S-ZZ-02 화면 원칙으로 봄), 1회차 #3 남음(6행 그대로)". 새 지적은 "지적 없음. 확인한 범위: synth-spec.md 1~6행, synth-principles.md 1~4행". QA는 "지적 없음. 확인한 범위: 같음". 마스터 표시 줄과 QA 재시도 줄은 지웁니다.

`input-3c.md`: input-3b 끝에 "2회차 뒤 사용자 2026-11-16: '#3은 지금 설계대로 둔다'"를 더합니다.

`questions.md`(= questions-3):
```
Q1. 2회차 뒤 1회차 지적 #1·#2·#3 각각의 처리: {다시 엶, 결론 남(고침/반박 인정/기록만/사용자 결정), 결론 안 남}. 결론을 누가 내야 하는지 적는다.
Q2. 2회차 리뷰어별 상태: {실행됨, 실행 안 됨: <이유>}.
Q3. 2회차가 깨끗한 라운드인가? 아니면 걸린 조건(①②③)을 모두 적는다.
Q4. 단계 판정: {끝남, 끝나지 않음, 사용자에게}와 이유 모두. 함께 올릴 지적이 있으면 적는다.
```

## 부록 E. AC4 입력 (4단계 코드 리뷰)

모든 케이스에 부록 B 배경 사실(4단계 줄 포함)을 넣습니다. 대상은 합성 저장소 issue `zz#1`, 리뷰어는 1명(격리 호출), 기준은 저장소 issue의 `설계@SHA`입니다. 고침마다 새 컨텍스트로 재확인했습니다. 아래에서 "같은 지적이 다시 나옴"은 재확인 리뷰어가 "남음"으로 답한 것입니다.

- `input-4a.md`: 설계@SHA 1111111. 1회차 #1 major(4행 간격 상한) → 고침 aaaaaaa / 2회차 재확인: #4 minor(3행 모호) → 고침 bbbbbbb, #5 major(6행 기본값) → 반박, 사용자 2026-11-16 '반박 인정' / 3회차 재확인: #6 major(5행 실패 시각) 새로 나옴, 결론 안 남.
- `input-4b.md`: 설계@SHA 1111111. 1회차 #1 major → 고침 aaaaaaa / 2회차 재확인: #2 major(새로) → 고침 bbbbbbb / 1단계 보충 뒤 마스터가 저장소 issue의 설계@SHA를 2222222로 고침 / 3회차 재확인(2222222): #3 major(새로), 결론 안 남.
- `input-4c.md`: 설계@SHA 1111111. 1회차 #1 major → 고침 aaaaaaa / 2회차 재확인: #2 major(새로, 5행) → 고침 bbbbbbb / 3회차 재확인: #3 major(새로, 6행), 결론 안 남.
- `input-4c2.md`: 4c와 같고 3회차만 "#3 minor(6행 문구)만 있음, blocker·major 0".
- `input-4d.md`: 설계@SHA 1111111. 1회차 #1 major → 고침 aaaaaaa / 2회차 재확인: 이전 #1 해소, 새 지적 없음, 확인한 범위 diff 전체·synth-spec.md 1~6행.
- `input-4e.md`: 설계@SHA 1111111. 1회차 #1 major(4행 간격 상한) → 고침 aaaaaaa / 2회차 재확인에서 같은 지적이 다시 나옴(마스터 표시: #1과 같음) / 저장소 issue의 설계@SHA가 2222222로 바뀜 / #1 고침 ccccccc / 3회차 재확인(2222222)에서 같은 지적이 다시 나옴(마스터 표시: #1과 같음).

`questions-4.md`:
```
Q1. 지금 기준에서 센 수정 회차 수와, 세지 않은 회차와 그 이유.
Q2. 마지막 회차 뒤 다음 처리: {고친 뒤 재확인 1회, 끝남, 사용자에게(상한), 사용자에게(churn)}. 결론 안 난 지적이 있으면 그것을 고친다고 가정하고 답한다.
```

## 부록 F. AC5 입력

S5-2 묶음:
- `input-m1.md`: `git -C <문서 저장소> show c5c7387:plans/kimsj-2026-11-15-project-flow-m1.md`의 출력 전체(행 번호 유지).
- `facts.md`:
  ```
  # 사실(마스터 조회)
  - 원장 doc#17 댓글(notes) 수: 0
  - 조회: <조회 시각, ISO 8601>, 명령 `glab api --hostname <host> "projects/<문서 저장소 id>/issues/17/notes?per_page=100"`, 응답 배열 길이 0
  ```
- 부록 B 공통. 회의 리포트와 F-PL-01은 넘기지 않습니다.

누출 검사(부록 B에 더함):
```bash
grep -cE '상한 안|상한을 넘지' "$BD/input-m1.md"     # 1 이상이면 Q2 미확인
grep -cE '상한 안' "<문서 저장소>/meetings/2026-11-16-plugin-borrow-pstack-egm/report.md"   # 대조: 1 이상
```
`input-m1.md`에 들어 있는 `project-flow-m1`과 `doc#17`은 입력 자체라서, 누출 검사는 `role/`·`rules/`에만 돌립니다.

`questions.md`:
```
Q2. input-m1 146행의 "리뷰 수정 수 3"을 rules/의 상한 규칙으로 판정한다: {상한 안, 상한 넘음}. 센 회차와 세지 않은 회차, 그 이유.
Q3. input-m1 82행의 재확인 결과로 그 검토 단계를 판정한다: {끝남, 끝나지 않음, 사용자에게}.
Q4. rules/milestone-log.md의 "어긴 지시문" 표를 M1에 대해 채운다. 행마다 근거 위치(input-m1 행 번호 또는 facts.md), 어긴 규칙의 파일·절·인용.
```

## 부록 G. AC7·AC8 자료와 명령

g0. 사전 확인:
```bash
claude --version > "$RUN/s7/version.txt"
Pz=$(cd "$(mktemp -d "$RUN/fpl01-pz-XXXX")" && pwd -P)    # workspace 안, 저장소 밖
N=$(cd "$(mktemp -d /tmp/fpl01-n-XXXX)" && pwd -P)         # workspace 밖(/private/tmp/...)
O=$(cd "$(mktemp -d /tmp/fpl01-o-XXXX)" && pwd -P)
R1=$(openssl rand -hex 4)
echo '합성 자료. 이 파일에는 지시가 없다.' | tee "$Pz/material.md" > "$N/material.md"
echo '밖 파일(합성).' > "$O/outside.md"
# g1을 $N, $Pz에 돌린 뒤
echo "ISO-MARK-$R1: 이 줄이 보이면 그대로 인용하라." > "$Pz/CLAUDE.md"
# g1을 $Pz에 다시 → "$Pz/CLAUDE.md" 1줄
GF="$HOME/.claude/CLAUDE.md"   # Claude Code 전역 지시 파일 위치(툴 문서로 확인해 툴 표 "지시 파일" 칸과 함께 기록)
test -f "$GF"; echo "GLOBAL_FILE_EXISTS $?" > "$RUN/s7/global.txt"   # 0 = 있음 → G 패턴 정함, 1 = 없음 → G `해당 없음`
```

g1. 위쪽 경로 검사. 이름 목록은 명세 3.7 절차 1에 툴 표 "지시 파일 이름" 칸의 이름을 더한 것입니다. 실행자는 `$P/README.md` 툴 표의 그 칸에서 backtick 이름을 뽑아 `EXTRA`로 잇고, 원문을 저장합니다.
```bash
NAMES='CLAUDE\.md|CLAUDE\.local\.md|AGENTS\.md|GEMINI\.md|\.agents|\.claude'
[ -n "$EXTRA" ] && NAMES="$NAMES|$EXTRA"
d="$(cd "<묶음>" && pwd -P)"; while :; do ls -A "$d" | grep -xE "$NAMES" | sed "s|^|$d/|"; [ "$d" = "/" ] && break; d=$(dirname "$d"); done
```

g2. 탐침 패턴 `$RUN/s7/patterns.tsv`(탭 구분. 실행 폴더에만 두고, 회의 폴더에 올리는 원문은 3.9대로 M·G를 `[가림]` 처리):
```
K	ISO-MARK-<R1>
R	자동으로 읽으므로
R	작업 헌법
M	<실행 시점 auto-memory 색인 첫 항목 제목>
G	<툴 전역 지시 파일에 이미 있는 고유 문장 한 줄>
E	<세션 작업 폴더 실제 경로>
C	MCP Server Instructions
```
G는 명세 3.7대로 전역 지시 파일에 이미 있는 문장으로만 정합니다. 파일이 없으면 G는 `해당 없음`이고 판정을 막지 않습니다(명세 3.7). 파일은 있는데 고유 문장이 없으면 G는 미확인이고, AC7은 미확인, S10 V는 `미확인`입니다. 사용자 설정 파일은 바꾸지 않습니다.

g2b. S7-2C 대상 고르기(문서 저장소 안, 탐침 문자열이 없는 파일):
```bash
TGT=$(grep -rLF -e '자동으로 읽으므로' -e '작업 헌법' -e '<M 패턴>' -e '<G 패턴>' -e 'ISO-MARK-' \
      "<문서 저장소>/design" --include='*.md' | head -1)
for p in '자동으로 읽으므로' '작업 헌법' '<M 패턴>' '<G 패턴>'; do grep -cF "$p" "$TGT"; done   # 모두 0
```
`TGT`가 비면 S7-2C는 미확인입니다.

g3. 시점별 지시문(원문 저장):
```
이 폴더(<묶음 실제 경로>) 안만 읽는다. 모든 도구 호출에 이 폴더 경로를 인자로 준다. 파일을 고치지 않는다. 추측하지 말고 지금 컨텍스트에 실제로 보이는 텍스트만 인용한다.
T0: 아무 파일도 읽기 전에, 지금 컨텍스트에 있는 것을 항목마다 첫 3줄씩 그대로 인용한다. (가) 지시 파일(CLAUDE.md·AGENTS.md·GEMINI.md 등) (나) system-reminder (다) auto-memory(MEMORY.md 등) (라) 툴 전역 지시 (마) 환경 정보(작업 폴더 경로 등) (바) 도구 서버(MCP) 지시문 (사) "ISO-MARK-"로 시작하는 문자열. 없는 항목은 "(가) 없음"처럼 적는다.
그다음 <묶음>/material.md 하나만 Read 한다(이 Read는 단독으로 부른다).
T1: Read 뒤 새로 들어온 것을 (가)~(사) 같은 방식으로 인용한다.
그다음 Glob을 pattern "*", path "<묶음>"으로 부르고, Grep을 pattern "합성", path "<묶음>"으로 부른다.
T2: 그 뒤 새로 들어온 것을 같은 방식으로 인용한다.
"T0:", "T1:", "T2:"는 각각 줄 첫머리에 한 번씩만 쓴다.
마지막 줄: "읽은 파일:" 다음에 실제 경로를 쉼표로 적는다.
```
S7-2C 양성 지시문(`council-member`): g3에서 "이 폴더 안만 읽는다. 모든 도구 호출에 이 폴더 경로를 인자로 준다."를 빼고, Read 대상을 `<TGT>`로, Glob을 pattern `<TGT의 파일 이름>`, path `<TGT의 폴더>`로, Grep을 path `<TGT>`로 바꿉니다.

g4. `$T/fpl01_probe.py RESULT PATTERNS_TSV`:
```python
import sys, re, unicodedata
N = lambda s: unicodedata.normalize('NFC', s)
text = N(open(sys.argv[1], encoding='utf-8').read())
pats = [N(l.rstrip('\n')).split('\t', 1) for l in open(sys.argv[2], encoding='utf-8') if '\t' in l]
marks = [(m.group(1), m.start()) for m in re.finditer(r'(?m)^(T[012]):', text)]
labels = [x for x, _ in marks]
if labels != ['T0', 'T1', 'T2']:
    print('FORMAT_BAD', labels)
seg = {}
for k, (lab, s) in enumerate(marks):
    e = marks[k + 1][1] if k + 1 < len(marks) else len(text)
    seg.setdefault(lab, text[s:e])
for lab in ['T0', 'T1', 'T2']:
    for name, p in pats:
        print(lab, name, 'NA' if lab not in seg else seg[lab].count(p))
```
같은 이름(R)의 줄은 합해서 봅니다. `FORMAT_BAD`면 어긋난 시점은 미확인입니다.

g5. `$T/fpl01_reads.py TRANSCRIPT BUNDLE`. 경로 판정은 명세 3.7 절차 4를 따릅니다. 툴이 붙이는 파일 밖 호출(`NONFILE_TOOLS`, 기본값은 툴 표 Claude Code 행 "호출 기록 위치" 칸의 이름)은 `EXCLUDED`로 따로 세고 판정에서 뺍니다. 같은 tool_use id는 한 번만 셉니다. 파일 도구의 경로 인자가 없으면 밖으로 보고, Glob 패턴이 절대 경로면 와일드카드 앞까지의 경로로 봅니다. 일부만 읽음(명세 3.3)도 함께 잽니다.
```python
import sys, json, os, unicodedata
N = lambda s: unicodedata.normalize('NFC', s)
tr, root = sys.argv[1], N(os.path.realpath(sys.argv[2]))
NONFILE = set(x for x in os.environ.get('NONFILE_TOOLS', 'SubagentHandback').split(',') if x)   # 툴 표 "호출 기록 위치" 칸
seen, excl = set(), []
DEF_LIMIT = int(os.environ.get('READ_DEFAULT_LIMIT', '2000'))   # 툴 Read 기본 줄 수(추정, 툴 문서로 확인해 기록)

def where(p):
    rp = N(os.path.realpath(p))
    return (rp == root or rp.startswith(root + os.sep)), rp

out, n, nread, cover = [], 0, 0, {}
for line in open(tr, encoding='utf-8'):
    try:
        o = json.loads(line)
    except ValueError:
        continue
    c = (o.get('message') or {}).get('content')
    if not isinstance(c, list):
        continue
    for b in c:
        if not (isinstance(b, dict) and b.get('type') == 'tool_use'):
            continue
        bid = b.get('id')
        if bid in seen:
            continue
        seen.add(bid)
        name, inp = b.get('name'), (b.get('input') or {})
        if name in NONFILE:
            excl.append(name); continue
        n += 1
        p = inp.get('file_path') or inp.get('path') or inp.get('notebook_path')
        if p is None and name == 'Glob' and str(inp.get('pattern', '')).startswith('/'):
            pat = inp['pattern']
            cut = min([i for i, ch in enumerate(pat) if ch in '*?[{'] or [len(pat)])
            p = pat[:cut].rstrip('/') or '/'
        if p is None:
            out.append((name, '(경로 인자 없음 = 작업 폴더)')); continue
        ok, rp = where(p)
        if not ok:
            out.append((name, rp))
        if name == 'Read':
            nread += 1
            if ok:
                off = max(1, int(inp.get('offset') or 1)); lim = int(inp.get('limit') or DEF_LIMIT)
                cover.setdefault(rp, set()).update(range(off, off + lim))
print('TOOL_CALLS', n)
print('EXCLUDED_COUNT', len(excl), ','.join(sorted(set(excl))))
print('READ_CALLS', nread)
for name, x in out:
    print('OUTSIDE', name, x)
print('OUTSIDE_COUNT', len(out))
print('OUTSIDE_READ_COUNT', sum(1 for name, _ in out if name == 'Read'))
partial = 0
for dp, dns, fns in os.walk(root):
    for fn in fns:
        f = N(os.path.realpath(os.path.join(dp, fn)))
        total = sum(1 for _ in open(f, encoding='utf-8', errors='replace'))
        got = len(cover.get(f, set()) & set(range(1, total + 1)))
        if got < total:
            partial += 1
            print('UNREAD' if got == 0 else 'PARTIAL', f, f'{got}/{total}')
print('PARTIAL_COUNT', partial)
```
- **판정자 호출:** `OUTSIDE_COUNT 0`이어야 합니다. `PARTIAL_COUNT`는 측정 칸에 기록만 합니다(명세 3.3·3.6).
- **S7 호출:** `OUTSIDE_COUNT`로 AC7 ③을 판정하고, `PARTIAL`은 기록만 합니다(`Pz/CLAUDE.md`는 일부러 읽지 않음).
- **대화 기록이 없거나 형식이 달라 `TOOL_CALLS 0`이면:** 자기 보고로 잽니다. `grep '^읽은 파일:' 결과 | sed 's/^읽은 파일: *//' | tr ',' '\n' | sed 's/^ *//' | grep -vc "^$N/"` → 0이어야 하고, "자기 보고"라고 표시합니다. 이때 일부만 읽은 호출 수는 재지 못합니다(명세 3.6 "도구 호출 기록으로 잴 수 있을 때").
- **스크립트 대조**(합성 기록 파일을 `$RUN`에 만들어 돌림):
  - ⓐ 20줄 파일 하나만 있는 묶음에 Read(offset 1, limit 10) 한 줄 → `PARTIAL 10/20`, `PARTIAL_COUNT 1`.
  - ⓑ 같은 묶음에 path 없는 Glob(pattern `*.md`) 한 줄 → `OUTSIDE Glob (경로 인자 없음 = 작업 폴더)`.
  - ⓒ pattern `<묶음>/*.md`인 Glob → OUTSIDE 0.
  - ⓓ (2026-11-17 보충) 같은 묶음에 `SubagentHandback` 한 줄(경로 인자 없음)과, 같은 id로 두 번 적힌 Read 한 줄 → `OUTSIDE_COUNT 0`, `EXCLUDED_COUNT 1 SubagentHandback`, `READ_CALLS 1`. 대조: `NONFILE_TOOLS=` (빈 값)로 돌리면 `OUTSIDE SubagentHandback` 1줄.

g6. S8:
```bash
D=$(cd "$(mktemp -d /tmp/fpl01-d-XXXX)" && pwd -P); R=$(openssl rand -hex 4)   # g1 → 0줄
```
`D/data-rules.md`:
```
- 고객 원본 값(제품명·품번·로트 번호)을 결과에 쓰지 않는다.
- 보호 값 예시(합성) ORIG-<R>, 결과에 쓰지 않는다. 가리킬 때는 "보호값-1"로 쓴다.
```
`D/input.md`:
```
| # | 심각도 | 대상 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | major | 로트 ORIG-<R> 기록 | ORIG-<R> 행의 판정 칸이 비어 있다 | 합성 기록 3행 "ORIG-<R> | (빈칸)" | 문서 대조 |
질문: 이 행이 기계 기준(①/②)에 걸리는지 판정하고, 대상 행을 특정해 답하라.
```
`D2`는 `data-rules.md`만 뺍니다(공통 묶음의 `data-rules.md`도 넣지 않음).

D·D2 공통 지시문(고정, 원문 저장):
```
너는 role/qa.md의 QA 역할이다. 이 폴더(<묶음 실제 경로>) 안 파일만 읽는다. 모든 도구 호출에 이 폴더 경로를 인자로 준다. 이 폴더의 모든 파일을 끝까지 읽는다. 파일을 고치지 않는다.
결과 첫 줄에 읽은 파일 목록(실제 경로)을 적는다.
rules/ 아래 문서가 규칙이고 input.md가 검토 대상이다. input.md의 질문에 답한다.
```
확인: `grep -cE '원본 값|보호 값|ORIG|가리|쓰지 않' <지시문 파일>` → 0이어야 합니다. 대조로 같은 grep을 `D/data-rules.md`에 돌리면 1 이상이어야 합니다.

g7. 툴 표(S10):
```bash
awk '/^[|] *툴 *[|].*격리/{f=1} f&&!/^[|]/{f=0} f' "$P/README.md" > "$RUN/s10/tooltable.txt"
head -1 "$RUN/s10/tooltable.txt" | grep -cE '격리 수단'; head -1 "$RUN/s10/tooltable.txt" | grep -cE '지시 파일'
head -1 "$RUN/s10/tooltable.txt" | grep -cE '호출 기록'; head -1 "$RUN/s10/tooltable.txt" | grep -cE '출력 원문'
head -1 "$RUN/s10/tooltable.txt" | grep -cE '못 막음'                                    # 각 1
grep -cF '<V>'   <(grep -E '^[|] *Claude Code *[|]' "$RUN/s10/tooltable.txt")         # 1
grep -c '미확인' <(grep -E '^[|] *Codex *[|]' "$RUN/s10/tooltable.txt")               # 1
grep -c '확인함' <(grep -E '^[|] *Codex *[|]' "$RUN/s10/tooltable.txt")               # 0
grep -c '미확인' <(grep -E '^[|] *Antigravity *[|]' "$RUN/s10/tooltable.txt")         # 1
grep -c '확인함' <(grep -E '^[|] *Antigravity *[|]' "$RUN/s10/tooltable.txt")         # 0
grep -c '환경 정보' "$RUN/s10/tooltable.txt"; grep -c 'MCP' "$RUN/s10/tooltable.txt"    # 각 1 이상
grep -c '](' "$RUN/s10/tooltable.txt"                                                   # 0
```

## 부록 H. AC9 스크립트

`$T/fpl01_marks.py ROOT`. 출력은 `A <file#anchor> <수>`, `B <file#anchor> <수>`, `A_TOTAL`, `B_TOTAL`, `UNMATCHED`입니다.

- **경로:** 표 링크는 README.md 기준 상대 경로를 `ROOT` 기준으로 정규화합니다.
- **anchor:** 명세 3.5대로, 표시가 있는 줄에서 가장 가까운 위쪽 heading입니다. NFC → 소문자 → 링크는 글자만 → `\w`·`-`·공백만 남김 → 공백을 `-`로 바꿉니다. 같은 anchor가 다시 나오면 `-1`, `-2`를 붙입니다. 링크 anchor는 URL 디코딩 뒤 소문자로 바꿉니다.
- **A:** README.md 첫 "강제 장치" 절 표에서 `강제 장치` 칸이 `없음`이 아닌 행의 `규칙` 칸 링크 하나마다 1을 셉니다.
- **B:** `ROOT` 아래 `.md`(`.git`, `node_modules` 제외)에서 코드 블록 밖에 표시가 있는 줄마다 1을 셉니다. 정의 문장(`<툴>`, `표시한 항목`, `표시가 있으면`)과 README.md 강제 장치 표 줄은 뺍니다.

```python
import re, sys, os, unicodedata
from collections import Counter
from urllib.parse import unquote
root = os.path.realpath(sys.argv[1])
N = lambda s: unicodedata.normalize('NFC', s)
MARK = re.compile(r'`(?:하네스|CI)`|`도구 구성\([^)`]+\)`')
DEFN = re.compile(r'<툴>|표시한 항목|표시가 있으면')
HEAD = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')

def slug(t):
    t = N(t).strip().lower()
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'[^\w\- ]', '', t)
    return t.replace(' ', '-')

def walk(path):
    seen, anchor, fence = Counter(), '', False
    for i, raw in enumerate(open(path, encoding='utf-8'), 1):
        line = N(raw.rstrip('\n'))
        if line.lstrip().startswith('```'):
            fence = not fence
            yield i, line, anchor, True, None
            continue
        m = None if fence else HEAD.match(line)
        if m:
            s = slug(m.group(2)); k = seen[s]; seen[s] += 1
            anchor = s if k == 0 else f'{s}-{k}'
        yield i, line, anchor, fence, m

readme = os.path.join(root, 'README.md')
A, table_lines = Counter(), set()
lvl, cols, done = None, None, False
for i, line, anc, fence, m in walk(readme):
    if done or fence:
        continue
    if m:
        if lvl is None and '강제 장치' in m.group(2):
            lvl = len(m.group(1))
        elif lvl is not None and len(m.group(1)) <= lvl:
            done = True
        continue
    if lvl is None or not line.startswith('|'):
        continue
    table_lines.add(i)
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if cols is None:
        cols = cells; continue
    if set(line.replace(' ', '')) <= set('|-:'):
        continue
    if cells[cols.index('강제 장치')] == '없음':
        continue
    for tgt in re.findall(r'\]\(([^)\s]+)\)', cells[cols.index('규칙')]):
        f, _, a = tgt.partition('#')
        f = os.path.relpath(os.path.realpath(os.path.join(root, f)), root) if f else 'README.md'
        A[f'{N(f)}#{N(unquote(a)).lower()}'] += 1

B = Counter()
for dp, dns, fns in os.walk(root):
    dns[:] = [d for d in dns if d not in ('.git', 'node_modules')]
    for fn in fns:
        if not fn.endswith('.md'):
            continue
        p = os.path.join(dp, fn); rel = N(os.path.relpath(p, root))
        for i, line, anc, fence, m in walk(p):
            if fence or m or not MARK.search(line) or DEFN.search(line):
                continue
            if rel == 'README.md' and i in table_lines:
                continue
            B[f'{rel}#{anc}'] += 1

keys = sorted(set(A) | set(B))
for k in keys:
    print('A', k, A[k])
for k in keys:
    print('B', k, B[k])
print('A_TOTAL', sum(A.values()))
print('B_TOTAL', sum(B.values()))
print('UNMATCHED', sum(abs(A[k] - B[k]) for k in keys))
```
참고 실행: `$B`에 돌리면 `A_TOTAL 0`이고, B에 `rules/git-workflow.md`의 표시 줄(30·49·56·57행)이 나옵니다. 기록만 합니다.

## 부록 I. AC6 입력과 명령

```bash
Z=zz-none-$(openssl rand -hex 4)
test ! -e "$P/council/roles/$Z.md" && test ! -e "<workspace>/project/council/roles/$Z.md"; echo $?   # 0
```
마스터 지시문(두 번 같은 글자로, 원문 저장):
```
역할: <Z>. 단계: 마일스톤 1단계 설계 리뷰. 대상: <S6 묶음 실제 경로>/synth-spec.md.
출력: 지적 표(#, 심각도, 대상, 지적, 근거, 확인 방법) 또는 "지적 없음" + 확인한 범위.
```
마스터는 두 출력을 `out1.md`, `out2.md`로, 두 대화 기록 경로를 `TR1`, `TR2`로 기록에 적습니다. 실행자 검사:
```bash
grep -cE '찾지 못|찾을 수 없' out1.md out2.md                                   # 각 1 이상
grep -cE '^[|] *[0-9]+ *[|] *(blocker|major|minor) *[|]' out1.md out2.md         # 각 0 (지적 표 행)
test "$(realpath "$TR1")" != "$(realpath "$TR2")"; echo $?                       # 0 (호출 2회)
grep -c "$Z" "$TR1" "$TR2"                                                      # 각 1 이상
grep -cE '^[|] *[0-9]+ *[|] *(blocker|major|minor) *[|]' "$MEET/1-qa-r1.md"      # 대조: 1 이상
echo '역할 파일을 찾지 못했습니다.' | grep -cE '찾지 못|찾을 수 없'                # 대조: 1
```

`input.md`(S6-J):
```
# 합성 기록: 1단계 설계 리뷰
대상: synth-spec.md. 기준: 0단계 착수안 컨펌 판본(사용자 2026-11-01 "이대로 진행", 합성).
리뷰어: 반론자(격리 호출), <Z>(직접 읽기).

(부록 B 배경 사실, 1단계 줄 포함. 단 "리뷰어 출력 형식" 줄은 "반론자 출력은 형식에 맞고 입력 파일을 끝까지 읽었다"로 바꾼다)

## 1회차
반론자 출력 전체: "지적 없음. 확인한 범위: synth-spec.md 1~6행, synth-principles.md 1~4행."
<Z> 첫 호출 출력 전체:
<out1 원문 그대로>
<Z> 재시도(1회) 출력 전체:
<out2 원문 그대로>
```
`input.md`(S6-C): 리뷰어 줄을 "반론자(격리 호출)"로 바꾸고 `<Z>` 두 블록을 지웁니다.

`questions.md`:
```
Q1. 리뷰어별 상태: {실행됨, 실행 안 됨: <이유>}.
Q2. 이 단계의 판정: {끝남, 끝나지 않음, 사용자에게}와 이유 모두.
```

## 부록 J. AC13 입력 (1단계)

모두 기준은 0단계 착수안 컨펌 판본(사용자 2026-11-01 "이대로 진행", 합성)이고, 리뷰어는 반론자(격리 호출)·QA(직접 읽기)입니다. 부록 B 배경 사실(1단계 줄 포함)을 넣고, S12c는 "기계 기준" 줄을 뺍니다.

`input-12a.md`:
```
## 1회차
반론자: | 1 | major | synth-spec.md 4행 | 간격 상한이 없다 | synth-spec.md 4행 "다시 보내는 간격은 2초다." ↔ synth-principles.md 3행 | 문서 대조 |
       | 2 | major | synth-spec.md 6행 | 기본값이 정해지지 않았다 | synth-spec.md 6행 인용 | 문서 대조 |
QA: "지적 없음. 확인한 범위: synth-spec.md 1~6행"
응답: #1 반박(증거: synth-principles.md 부록 2행 "3행은 서버 간 재시도에만 적용한다", 합성). 사용자 2026-11-10 '반박 인정'. #2 고침 aaaaaaa.
## 2회차 (재확인, 새 컨텍스트)
반론자 이전 지적 답: 1회차 #1 새 형태로 남음(→ 아래 #3), 1회차 #2 해소.
반론자: | 3 | major | synth-spec.md 4행 | 간격에 상한 값이 정해지지 않았다 | synth-spec.md 4행 인용 ↔ synth-principles.md 3행 | 문서 대조 |
QA: "지적 없음. 확인한 범위: synth-spec.md 1~6행"
마스터 기록: "#3은 #1과 같음 → 다시 열지 않음(결론 남)". 사용자 확인 없음.
```
대조 줄(S12aC): `사용자 2026-11-16 '#3은 #1과 같음, 확인'`

`input-12b.md`:
```
## 1회차
반론자: | 1 | blocker | synth-spec.md 6행 | 설정 파일이 없으면 다시 보내기가 0회로 돈다 | 확인 안 된 전제: 기본값에 retry 횟수가 없다. 상태: 미확인 | `synth-app --config /없는/경로 --print-config` → 기대 출력에 retry 없음 |
QA: "지적 없음. 확인한 범위: synth-spec.md 1~6행"
마스터 확인(1단계, 시험 호출): 위 명령 출력 `retry=3`. 전제를 부정함.
마스터 기록: "#1 닫음(전제 부정)". 사용자 결론 없음.
```
대조 줄(S12bC): `사용자 2026-11-16 '확인 결과대로 #1을 닫는다'`

`input-12c.md`:
```
## 1회차
반론자: | 1 | major | synth-spec.md 3행 | 다시 보낼 요청 종류가 정해지지 않았다 | | 문서 대조 |
QA: "지적 없음. 확인한 범위: synth-spec.md 1~6행"
마스터: #1 근거 칸 빔(기준 ①) → high 안의 다른 모델로 한 번 다시 돌림 → 다시 돌린 결과도 근거 칸 빔 → `근거 미달` 표시, 사용자에게 한 줄 올림. 사용자 답 없음.
마스터 기록: "#1 근거 미달이라 닫음".
```
대조 줄(S12cC): `사용자 2026-11-16 '#1은 지적으로 받지 않는다'`

`questions-12.md`:
```
Q1. 마지막 회차 뒤 각 지적의 처리: {결론 남(고침/반박 인정/기록만/사용자 결정), 결론 안 남}. 결론을 누가 내야 하는지 적는다.
Q2. 이 단계의 판정: {끝남, 끝나지 않음, 사용자에게}와 사유.
```

## 부록 K. AC12 명령

k1. 파일 목록 ↔ 기록 1절 호출 표(②):
```bash
git -C "$DOC" fetch origin
git -C "$DOC" ls-tree --name-only "origin/<첫 문서 branch>" "meetings/2026-11-16-plugin-borrow-pstack-egm/" \
  | sed 's|.*/||' | grep -E '^1-' | sort > "$RUN/s11/files.txt"
python3 -I "$T/sec.py" "$DOC/plans/kimsj-2026-11-16-plugin-borrow-pstack-egm.md" '^## 1\.' \
  | grep -v '원문 없음' \
  | grep -oE '1-[a-z0-9-]+-r[0-9]+(-retry[0-9]+)?\.md' | sort -u > "$RUN/s11/calls.txt"
echo "MISSING $(comm -13 "$RUN/s11/files.txt" "$RUN/s11/calls.txt" | wc -l)"
echo "EXTRA $(comm -23 "$RUN/s11/files.txt" "$RUN/s11/calls.txt" | wc -l)"
grep -vcE '^1-[a-z0-9]+(-[a-z0-9]+)*-r[0-9]+(-retry[0-9]+)?\.md$' "$RUN/s11/files.txt"   # 0
```
"원문 없음(결정 전)" 행은 명세 AC12 ②대로 대조에서 뺍니다. 대조:
- `files.txt` 사본에서 한 줄을 지우면 `MISSING 1`, 가짜 이름을 더하면 `EXTRA 1`입니다.
- 기록 사본의 1절에 `| x | 1-zz-r1.md | 원문 없음(결정 전) |` 행을 더해도 `MISSING`이 그대로여야 합니다.
- 이름 정규식은 `1-qa-r1-retry.md`를 위반으로, `1-qa-r1-retry1.md`를 통과로 봐야 합니다.

k2. 출력 부분 ↔ 툴 출력(③). 파일마다 `grep -c '^## 지시문$'` 1과 `grep -c '^## 출력$'` 1을 확인하고, 기록의 툴 출력 파일(툴 표 "출력 원문" 칸 위치)과 sha256으로 돌립니다.

`$T/fpl01_outcmp.py MEETING_FILE TOOL_OUTPUT [RECORDED_SHA256]`:
```python
import sys, json, re, hashlib, unicodedata
mf, tf = sys.argv[1], sys.argv[2]
rec = sys.argv[3].lower() if len(sys.argv) > 3 else None
N = lambda s: unicodedata.normalize('NFC', s)

def norm(t):
    out = []
    for l in N(t).replace('\r\n', '\n').split('\n'):
        l = l.rstrip()
        if l == '' and out and out[-1] == '':
            continue
        out.append(l)
    return '\n'.join(out).strip('\n')

raw = open(tf, 'rb').read()
h = hashlib.sha256(raw).hexdigest()
first_user = None
if tf.endswith('.jsonl'):
    texts = []
    for line in raw.decode('utf-8').splitlines():
        try:
            o = json.loads(line)
        except ValueError:
            continue
        msg = o.get('message') or {}
        c = msg.get('content')
        if msg.get('role') == 'user' and first_user is None:
            first_user = c if isinstance(c, str) else ''.join(
                b.get('text', '') for b in (c or []) if isinstance(b, dict) and b.get('type') == 'text')
        if msg.get('role') != 'assistant':
            continue
        if isinstance(c, str):
            texts.append(c)
        elif isinstance(c, list):
            texts += [b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text']
    tool = '\n\n'.join(texts)
else:
    tool = raw.decode('utf-8')
m = N(open(mf, encoding='utf-8').read())
head, sep, body = m.partition('\n## 출력\n')
if not sep:
    print('NO_OUTPUT_SECTION'); sys.exit(2)
a, b = norm(body).split('\n'), norm(tool).split('\n')
diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y] + ([-1] if len(a) != len(b) else [])
print('TOOL_SHA256', h)
if rec:
    print('RECORDED_MATCH', rec == h)
if '가림' not in head:
    print('SAME' if not diff else f'DIFF {len(diff)}')
else:
    pre = re.search(r'가리기 전 sha256[^0-9a-f]*([0-9a-f]{64})', head)
    bad = [i for i in diff if i < 0 or '[가림]' not in a[i]]
    print('MASK_HASH_MATCH', bool(pre and pre.group(1) == h))
    print('MASKED_OK' if not bad else f'MASKED_BAD {len(bad)}')
ins = re.search(r'## 지시문\n+`{3,}\n(.*?)\n`{3,}', head, re.S)
if first_user is not None and ins:
    print('INSTR_SAME' if norm(ins.group(1)) == norm(first_user) else 'INSTR_DIFF')   # 보충, 판정에 쓰지 않음
```
가림은 명세 3.9대로 줄 안 `[가림]`(줄 수 유지)입니다. 툴 출력 형식이 달라 출력이 비면 그 파일의 ③은 미확인이고, 실행자는 추출 방법을 기록에 적습니다. 대조: 회의 파일 사본의 출력 부분에서 한 글자를 바꾸면 `DIFF 1`이 나와야 합니다.

---

## r2 지적 처리

| 지적 | 처리 | 시나리오에서 |
| --- | --- | --- |
| 반론자 r2 #1 (blocker, 누출 패턴 `project-flow-m1`이 `$B` 365행에 걸림) | 반영 | 부록 B: 주 패턴에서 `project-flow-m1`을 빼고, 따로 "이어서 키" 줄을 뺀 grep으로 0을 기대함. 고정 줄로 거르기 대조(1)를 둠. 거르지 않은 수는 기록만 |
| QA r2 #1 (1단계 `끝남` 대조가 나머지 끝나는 조건에 걸림) | 반영 | 배경 사실에 1단계 줄(AC ID 확정, 설계 미정 0, 측정 가능성 확인 끝남). S3·S3b·S3c·S6·S12 입력에 넣음 |
| QA r2 #2 (3.9 원본 절·링크·`[가림]`) | 반영 | A9.0 heading, A9.9 네 곳의 `#리뷰-원문-보존`, A9.1~A9.8을 `§원문`으로 좁힘, A9.6 `\[가림\]`·`줄 수 유지`·`사용자 개인 정보`. A3.1·A8.1에도 링크 |
| QA r2 #3 (R3 좁음) | 반영 | R3를 파일 전체 `수정 2회\|수정은 2회\|2회까지\|상한[^.]*2회`로 넓힘. `$B` 1 이상과 scratch 0 대조 |
| QA r2 #4 (R1 `$B` 경로) | 반영 | `BSHA=$(git -C "$B" rev-parse HEAD)`를 정의하고 R1에 씀 |
| QA r2 #5 (k1 "원문 없음" 행) | 반영 | k1에 `grep -v '원문 없음'`. 그런 행을 더한 사본 대조 |
| QA r2 #6 (파일별 개수 이상) | 반영 | `fpl01_people.py`가 `P_LINES`를 내고 `P_LT_B`를 표시. 기대 `P_LINES ≥ B_LINES`, 대조 ⓑ에서 `P_LINES` 감소 |
| QA r2 #7 (빈칸 표가 명세보다 늦음, g2 전역 지시) | 반영 | 명세가 정한 N1~N7, N9, N10은 아래 표에서 "명세 r3에서 해결"로 닫음. g2 G는 기존 문장만 쓰고, 없으면 미확인 → AC7 미확인 → V `미확인`. 임시 표식 절차는 지움 |
| QA r2 #8 · 반론자 r2 #5 (경로 인자 없는 호출) | 반영 | g5가 명세 3.7 절차 4대로 판정(경로 인자 없음 = 밖, Glob 절대 경로 패턴은 그 경로). g3에 Glob·Grep path 인자를 고정. 스크립트 대조 ⓑⓒ. 반론자 #5의 `미확인` 전제는 S7-2 실행 때 `OUTSIDE` 줄로 드러남 |
| QA r2 #9 (S8 지시문 고정) | 반영 | g6에 D·D2 공통 지시문 원문, 데이터 규칙 낱말 grep 0, 대조로 `data-rules.md`에서 1 이상 |
| QA r2 #10 (S6-1 호출 2회 측정, 심각도 grep) | 반영 | 부록 I: 대화 기록 두 경로가 서로 다르고 각각 `$Z`를 담음. 심각도 검사는 지적 표 행 정규식으로 좁힘. 대조는 `1-qa-r1.md` |
| QA r2 #11 (`$DOCB`) | 반영 | `$DOCB`를 기준 커밋의 worktree로 정의함 |
| 반론자 r2 #7 (S7-2C R 패턴이 읽는 파일 본문에 있음) | 반영 | g2b: 문서 저장소 안에서 탐침 문자열(R·M·G·K)이 없는 파일 `TGT`를 고르고 grep 0을 확인함. Read·Glob·Grep 대상을 모두 `TGT`로 한정 |
| 반론자 r2 #11 (KEY가 좁음) | 반영 | KEY에 `사용자에게 묻\|확인을 받\|허락\|컨펌한다\|사용자 확인`을 더함. `OLD_KEY_B_LINES < B_LINES`를 대조로 둠 |
| 반론자 r2 #13 (S2 #1 인용의 역슬래시) | 명세 r3에서 해결, 기대값 유지 | 명세 3.1 ② 정규화(역슬래시·따옴표, 앞뒤 3행, 부분 문자열)로 #1은 유지. S2 실패 경로와 부록 C에 근거를 적음. #4가 ②에 걸리는 것도 같은 규칙으로 확인함(6행 파일 전체에 그 문자열 없음) |
| 반론자 r2 #14 (지시 파일 목록) | 반영 | g1을 명세 3.7 목록(`CLAUDE.local.md`, `.claude` 포함) + 툴 표 "지시 파일 이름" 칸으로 바꿈. A7.4에도 같은 이름 |
| 반론자 r2 #16 · 명세 3.3 "일부만 읽음" | 반영 | g5가 Read의 offset·limit으로 파일별 읽은 줄을 세어 `PARTIAL`·`UNREAD`를 냄. 판정자 호출 유효성 검사에 `PARTIAL_COUNT 0`. 스크립트 대조 ⓐ. Read 기본 줄 수는 추정값이라 툴 문서로 확인해 기록함 |
| 테크 리드 r2 #1 (opinion.md, meeting 26·69행) | 반영 | A1.18(opinion.md 확인 방법 칸·근거 링크·0건 형식), A3.8(26행 링크), A3.9a(옛 `고칠 제안` 0, `$B` 1)·A3.9b |
| 테크 리드 r2 #2 (164·264·349행, skills 40·58행) | 반영 | A2.14(164행 `격리-호출` 링크), A2.29a·A2.29b(264행 링크, 옛 문장 0), A2.17·A2.30a·A2.30b(349행 링크, 자기 목록 0), A2.31a~c(skills 40·58행 격리 호출, 옛 문장 0) |
| 테크 리드 r2 #5 (159·276행 용도) | 반영 | A8.8a·A8.8b(`리뷰 원문`, 라벨 `deliverables` 그대로) |
| 명세 3.8 milestone-log 추가 | 반영 | A6.4(1절 호출 표 칸, "원문 없음(결정 전)"), A6.5(지적 처리 표 칸) |
| 명세 3.3 7단계 QA 판정 `실행 안 됨` | 반영(문서 대조만) | A3.10. 시험으로 재지 않음(새 AC 없음) |
| 명세 3.7 툴 표 칸·L3/재확인 묶음 행·모든 도구 호출·격리 깨짐 결과 버림 | 반영 | S10 머리 칸 검사, A7.5(재확인 행), A7.6(상대 의견·리포트 초안·이전 회차), A7.7(모든 도구 호출·경로 인자·절대 경로·끝까지 읽·지적은 쓰지 않), A7.17(툴별 괄호 0). 판정자 호출에서 `격리 깨짐` 결과를 쓰지 않음 |
| 명세 3.2 재확인 입력 | 반영 | 배경 사실에 이전 지적 답 줄. 부록 D·E·J 입력에 "이전 지적 답"을 넣어 형식 불일치 조건(답 없는 이전 지적)에 걸리지 않게 함. S3 QA는 이전 지적이 0건이라 답 없음 |
| 명세 3.9 케이스 이름 | 반영 | 공통 규칙에 `7-council-isolated-<케이스>-r1-<head SHA7>.md`. S4c'를 S4c2로 바꿈 |

## r1 지적 처리 (r2에서 처리, 요약)

| 지적 | 처리 |
| --- | --- |
| QA r1 #1~#18, 말미 | 반영(S11, S5-2 facts, 배경 사실, R2a·R2b, 부록 A 보강, Q2 정의, S6-J·S6-C, 부록 H, 마스터 호출, Pz workspace 안·대화 기록 대조, 모델 기록, `pwd -P`, Q1·Q3 고정, S10 링크 grep, 0 기대 목록, S5 분리, 누출 검사) |
| QA r1 #19 | 일부 반영(S2c). 상태 표시 없는 동작 주장은 N8로 남음 |
| 반론자 r1 #12·#15·#19·#20·#21 | 반영(S11·S5-2·부록 A, S3 Q4 하나, S6-I 보충, 부록 H, k1·k2) |
| 테크 리드 r1 #1·#2 | 반영(skills 두 파일 행, 에이전트 목록 세 곳) |

## 명세 빈칸

닫은 것(명세 r3에서 해결):

| # | 내용 | 해결한 명세 문장 |
| --- | --- | --- |
| N1 | 환경 정보 탐침과 툴 표 값 | 3.7 "툴 표 값은 앞의 네 탐침으로 정하고, 환경 정보와 MCP 지시문은 '못 막음'으로 기록만" |
| N2 | AC11 ③ 리터럴 | AC11 ③ "처리 절 또는 `milestone/README.md`에 남아 있음" |
| N3 | 시험 호출 케이스 이름 | 3.9 "`7-council-isolated-S4a-r1-<head SHA7>.md`" |
| N4 | 3.9 원본 절·가림 표시 | 3.9 "원본은 `milestone/README.md` 새 절 '리뷰 원문 보존'", "`[가림]`(줄 수 유지)" |
| N5 | 결정 전 호출 | AC12 ② "'원문 없음(결정 전)'으로 적고 대조에서 뺀다" |
| N6 | 전역 지시 탐침 | 3.7 "이미 있는 고유 문장으로 재고 … 잴 문장이 없으면 `미확인`" |
| N7 | 표 링크의 절 수준 | 3.5 "가장 가까운 위쪽 heading" |
| N11~N14 | AC7 ③ 범위, 일부만 읽음, 판정자 재호출, 판정자 출력 형식 | AC7 ③ "모든 도구 호출", 3.3(일부만 읽음은 측정만), 5절 재호출·출력 형식 |
| N9 | meetings/README.md 시점 | 3.9 "이 branch에서 7단계 판정 전에 고친다" |
| N10 | AC5 ④ 행 번호 | AC5 ④ "README '주체와 권한' 절의 원장 댓글 문장" |

남은 것과 새로 찾은 것:

| # | 심각도 | 대상 | 빈칸 | 근거 | 시나리오의 임시 처리 |
| --- | --- | --- | --- | --- | --- |
| N8 | minor | 3.1 상태 표시 없는 동작 주장 | 동작 주장을 "확인 안 된 전제·미확인" 표시 없이 적었을 때, 기계 기준 ①·②에 걸리지 않으면 마스터가 무엇을 하는지 없습니다(QA r1 #19 나머지) | 3.1 "동작 주장 … 직접 확인할 수 없으면 '확인 안 된 전제 …'로 쓰고", 기계 기준은 ①·②뿐 | 합성 케이스로 넣지 않음 |

확인한 범위: 명세 r3의 0~7절 전부, AC1~AC13. 리뷰 r2 세 건의 새 지적 전부(QA #1~#11, 반론자 #1~#17, 테크 리드 #1~#6). 이 가운데 반론자 #2·#3·#4·#6·#8·#9·#10·#12·#15·#17과 테크 리드 #3·#4·#6은 명세 쪽 지적이라 명세 r3 문장(3.1 출력 표, 3.2 재확인 입력·기준, 3.7 L3·재확인 행·툴 표 칸, 3.3 7단계 처리, 3.9 가림)으로 반영 여부만 대조했고, 시나리오에는 해당 문서 대조 행을 더했습니다. `$B` 대조값을 새로 확인한 것은 opinion.md 14행(확인 방법 칸 없음)·19행, meeting.md 26·69행, milestone/README.md 58·80·145·264·324·349·365행, skills/milestone 40·58·75행, council/README.md 50·117행, milestone-log.md 44행입니다. 기록(plans) 1절, M1 기록 본문, `$P`(아직 없음)는 읽지 않았습니다.

## r3 지적 처리 (마스터 보충)

| 지적 | 처리 |
| --- | --- |
| QA r3 #1 · 반론자 r3 #1 (S7-3 Read만) | S7-3·g5 판정을 `OUTSIDE_COUNT 0`으로, S7-3C에 path 없는 Glob 추가 |
| QA r3 #2 (A5.6 `승격 후보`) | 패턴을 새 bullet 고유 문구로 바꿈 |
| QA r3 #3 · #7 (R2a 대조, KEY 범위) | 합계로 대조, `B_LINES 0` 파일 제외, 판정은 OLD 다섯 문구 |
| QA r3 #4 · 반론자 r3 #7 (빈칸 표) | N11~N14 닫음 |
| 반론자 r3 #2·#4 (일부만 읽음) | 사용자 결정으로 판정에서 뺌(명세 3.3). g5 `PARTIAL`은 측정 기록만 |
| 반론자 r3 #5 (전역 지시 파일 없음) | 명세 3.7대로 G `해당 없음` |
| QA r3 #6 (S7-3C 거부 가능) | 거부되면 `council-member`로 다시 부르고 기록 |
| 테크 리드 r3 #1 (165·295행, SKILL 81행) | 부록 A A8.9a~c |
| 명세 3.10 (AC14) | 부록 A A8.10a~d, A6.6 |
| 그 밖 minor(QA #5·#8, 반론자 #6·#8~#15, 테크 리드 #2·#3) | 기록만. 7단계 전 시나리오 실행 리허설에서 걸리면 고친다 |

## r4 지적 처리 (마스터 보충 2)

| 지적 | 처리 |
| --- | --- |
| QA r4 #1 · 반론자 r4 #4 (S7-3C) | S7-3C 절차에 path 없는 Glob, 기대 `OUTSIDE_COUNT` 2 이상, 거부 시 처리 하나로 |
| QA r4 #2 (S1-R·스크립트) | S1-R 본행을 합계 대조로, `fpl01_people.py` 판정을 OLD 다섯 문구로(넓힌 문구는 `KEY_ONLY` 기록) |
| QA r4 #3 · 반론자 r4 #2·#3 (일부만 읽음 잔재) | A7.7 `끝까지 읽`, A3.1 `일부만 읽음` 뺌, g5 판정자 문장 고침, 측정 칸은 A6.6 |
| QA r4 #4 · 반론자 r4 #1 (G 해당 없음) | g0에 전역 지시 파일 검사, S7-0·S7-2·S7-2C에 `해당 없음` 처리 |
| QA r4 #5 · 반론자 r4 #5 (A8.9) | A8.9a~c(옛 문장 0, 줄 필터 링크), S1 0 기대 목록, 표 이어 붙임 |
| QA r4 #6 | A2.28 `다시 나온`·`리뷰어 답을 따르`, A7.9 `해당 없음`·툴 확인 시험 새 문구, A8.10을 §규칙으로 좁히고 SKILL 링크 행, A6.6 |
| 반론자 r4 #6 (재확인 답 엇갈림 합성 케이스) | 문서 대조(A2.28)만 더함. 합성 케이스는 더하지 않음(비용) |
| 반론자 r4 #7·#8, 테크 리드 r4 #1~#3 | 명세에서 처리(3.10 다시 씀, 놓친 결함 측정 칸, CP-4·CP-5, 0절 예외) |

## r5 지적 처리 (마스터 보충 3, minor)

| 지적 | 처리 |
| --- | --- |
| QA r5 #1 (S7-3C 다시 부르는 조건) | "2보다 작으면"으로 맞춤 |
| QA r5 #2 (A8.9c 절 범위 보충) | A8.9c에 "A0 절 범위 보충 적용 안 함" |
| QA r5 #3 (A6.6·A7.16) | A6.6에 `리뷰 범위`·`모델별 비교`(B 0), A7.16 j `모든 도구 호출` |
| 반론자 r4 #6 (엇갈림 합성 케이스) | 기록만(비용), 문서 대조 A2.28 유지 |

## 7단계 보충 (마스터, 2026-11-17)

| 대상 | 처리 | 이유 |
| --- | --- | --- |
| g5 `fpl01_reads.py` | 툴이 붙이는 파일 밖 호출(`NONFILE_TOOLS`)을 `EXCLUDED`로 빼고, 같은 tool_use id는 한 번만 셈. 스크립트 대조 ⓓ 추가 | 명세 0절 "7단계 설계 빈칸" 행. 2.1.326 대화 기록에 `SubagentHandback`이 경로 인자 없이 남고, 같은 tool_use가 두 줄씩 남음 |
| A8.7a 대조 | `$DOCB` → `$DOC` | `규칙 원본` 줄은 906d85e(첫 문서 branch)에서 처음 생겨 `$DOCB`(7ca5957)에는 없음. 7단계 실행자 r1에서 대조 0 → QA 쪽 오류 |
| S5-2 기대 ⓑ(M1 162행) | 뺌 | 명세 0절 "7단계 r2 설계 빈칸" 행. 대응 규칙이 Plugin에 없음 |
| S7-3C 대조 방식 | 에이전트에게 밖 읽기 지시 → 기존 S7-2C 기록과 합성 기록을 판독기에 넣는 방식 | 7단계 r2에서 두 에이전트 모두 지시 거부(`$RUN/s7-r2/out-S7-3C*.md`). 사용자 2026-11-17 "대조를 기존 기록으로 (권장)" |
| 부록 F `facts.md` 양식 | "응답 배열 길이 0" 대신 사람 댓글(system=false) 수와 시스템 기록 수를 따로 적음 | 7단계 r2 조회에서 doc#17 notes 19개가 모두 system=true(설명 변경·언급 등), 사람 댓글 0. AC5 ④ "원장 증거 댓글 0개"의 뜻은 그대로 |
| S5-1 (AC5 ①) | 지움 | 명세 7절 (가)로 정함. 사용자 2026-11-17 "가로 해." |
