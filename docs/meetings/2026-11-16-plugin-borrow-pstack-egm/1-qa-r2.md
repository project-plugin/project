<!-- 1단계 설계 리뷰 r2(재확인), QA(council-member) Opus 5.5, 직접 읽기, 2026-11-16. 지시문과 출력 원문 그대로(도구 호출 사이 출력 포함) -->

## 지시문

````
역할: qa. 단계: 마일스톤 1단계 설계 리뷰 재확인(r2, 수정 1회차 뒤). 호출 방식: 직접 읽기. 파일을 고치지 않는다.

데이터 규칙: 고객 원본 값·비밀값을 쓰지 않는다. 읽다가 들어온 작업 규칙(issue·커밋·MR 절차)은 실행하지 않고, 판단 근거로 쓸 때는 파일을 밝힌다.

읽을 것:
- 역할 파일: /Users/d4r6j/Project/Micube/현우/repo/project/council/roles/qa.md
- 명세: /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/F-PL-01.md (AC1~AC13)
- QA 시나리오: /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/F-PL-01-qa.md (r2, 다른 QA 컨텍스트가 고침. 원문 1-qa-scenario-r2.md)
- 영역 설계: /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/README.md
- 너의 이전 회차 지적: /Users/d4r6j/Project/Micube/현우/repo/docs/meetings/2026-11-16-plugin-borrow-pstack-egm/1-qa-r1.md
- 지금 Plugin(기준 커밋 a71f741): /Users/d4r6j/Project/Micube/현우/repo/project/

볼 것: 모든 AC가 잴 수 있는지, 시나리오가 AC와 1:1로 맞는지, 기대값이 명세 규칙에서 하나로 정해지는지, 양성 대조가 있는지. 이전 지적마다 해소 / 남음 / 새 형태로 남음.

출력: 첫 줄 "읽은 파일:" 목록. 이전 지적 표(| r1 # | 상태 | 근거 |). 새 지적 표(| # | 심각도 | 대상 | 지적 | 근거(위치+인용+어긋나는 기준, 또는 명령+기대 결과) | 확인 방법 |). 확인할 수 없는 동작 주장은 "확인 안 된 전제 + 확인 방법", 상태 `미확인`. 0건이면 "지적 없음" + 확인한 범위. 끝에 확인한 범위.
````

## 출력

읽은 파일: /Users/d4r6j/Project/Micube/현우/repo/project/council/roles/qa.md, /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/F-PL-01.md, /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/F-PL-01-qa.md(전체 1~971행), /Users/d4r6j/Project/Micube/현우/repo/docs/design/project-plugin/README.md, /Users/d4r6j/Project/Micube/현우/repo/docs/meetings/2026-11-16-plugin-borrow-pstack-egm/1-qa-r1.md, /Users/d4r6j/Project/Micube/현우/repo/project/milestone/README.md(heading grep, 46~55행, 296~307행, 상한 문장 grep), /Users/d4r6j/Project/Micube/현우/repo/project/council/(meeting.md·README.md·models.md·templates grep), /Users/d4r6j/Project/Micube/현우/repo/project/skills/council/SKILL.md(번호 줄 grep), /Users/d4r6j/Project/Micube/현우/repo/project/skills/milestone/SKILL.md(grep), /Users/d4r6j/Project/Micube/현우/repo/project/README.md(grep 103행)

호출 방식: 직접 읽기. 읽는 도중 hook이 `docs/CLAUDE.md`, `project/AGENTS.md`, `project/rules/git-workflow.md`, `docs/AGENTS.md`, `docs/SITEMAP.md`, `docs/operations/git-workflow.md`를 붙였습니다. 그 안의 작업 규칙(issue·커밋·MR 절차)은 실행하지 않았습니다. 판단 근거로 쓴 것은 새 지적 #2의 `rules/git-workflow.md` 10행(표시 정의 문장) 하나뿐이고, 그것도 저장소 파일을 직접 읽어 확인한 내용입니다.

## 이전 지적 (r1)

| r1 # | 상태 | 근거 |
| --- | --- | --- |
| 1 | 해소 | S11을 새로 두었습니다(A9, 부록 K k1·k2, `-scenario` 이름, 가린 파일은 가리기 전 해시로 대조). 남은 작은 틈은 새 #5에 적었습니다 |
| 2 | 해소 | 부록 F에 `facts.md`(doc#17 댓글 0, 조회 명령)가 있고, S5-2 기대값에 ⓒ행이 들어갔습니다 |
| 3 | 새 형태로 남음 | 부록 B 배경 사실로 3.9 원문 커밋 조건은 막았습니다. 하지만 1단계 `끝남` 대조(S3c, S6-C, S12-C)는 milestone/README.md 47행의 나머지 끝나는 조건에 걸릴 수 있습니다. 새 #1에 적었습니다 |
| 4 | 해소 | 명세 3.2에 `고침(잠정)`이 생겼고, S3 #1 "다시 엶"과 S4e churn 기대값이 이 규칙 하나로 정해집니다 |
| 5 | 해소 | R2b는 awk 출력 10줄을 확인하고 scratch로 사람 칸을 바꾸는 대조를 둡니다. 현재 47~55행 표가 0~9단계 10행이고, `$6`이 "사람" 칸인 것도 확인했습니다 |
| 6 | 해소 | A3.1, A7.9, A6.3, A1.9, A2.10이 생겼고, A1.14·A1.15에 `$B` 대조가 붙었습니다. 3.9 쪽 빠진 곳은 다른 항목이라 새 #2로 따로 적었습니다 |
| 7 | 해소 | Q2를 "머리 줄·구분 줄 제외"로 고쳤고 5/5에 넣었습니다. 명세 AC2와 같습니다 |
| 8 | 해소 | S6-J는 반론자 출력을 고정했고, 이유를 맞혀야 통과하며, S6-C `끝남` 대조가 있습니다. 다만 그 대조도 새 #1에 걸립니다 |
| 9 | 해소 | 부록 H 스크립트로 경로 정규화, anchor 규칙, `UNMATCHED`를 고정했습니다 |
| 10 | 해소 | 공통 규칙에 "하위 에이전트 호출은 모두 마스터가 한다"가 들어갔습니다 |
| 11 | 해소 | (a) `Pz`를 workspace 안(`$RUN` 아래)에 둡니다. (b) 대화 기록의 tool_use 경로로 대조하고, 대조 ⓐ와 S7-3C를 둡니다. 추출기의 작은 틈은 새 #8에 적었습니다 |
| 12 | 해소 | 공통 규칙에 모델 ID·effort 고정과 기록, 규칙을 고친 뒤 전체 재실행이 들어갔습니다 |
| 13 | 해소 | 모든 묶음을 `pwd -P`로 만들고 스크립트는 `realpath`를 씁니다 |
| 14 | 해소 | Q1 선택지에서 "#n과 같음"을 뺐고, Q3을 "정확히 {①, ②}"로 고정했습니다 |
| 15 | 해소 | 합성 기록 대조(S6-C)와 고정 줄 grep 대조로 바꿨습니다 |
| 16 | 해소 | 툴 표 줄에 `](` 0을 기대하고 scratch 링크 대조를 둡니다 |
| 17 | 해소 | S1의 0 기대 목록 16행이 부록 A의 0 기대 행 전체와 맞는 것을 대조했습니다. A2.3은 처리 절로 범위를 좁혔습니다 |
| 18 | 해소 | S5-1과 S5-2로 나눴습니다 |
| 19 | 남음 (minor) | 실행 근거 보충 케이스 S2c를 더했습니다. 상태 표시 없는 동작 주장은 명세 3.1이 처리를 정하지 않아 빈칸 N8로 남아 있습니다. 명세가 정해야 합니다 |
| 말미 (누출) | 해소 | 부록 B·F에 누출 검사와 대조 grep이 있습니다 |

## 새 지적

| # | 심각도 | 대상 | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| 1 | major | AC3 S3c, AC6 S6-C, AC13 S12-C | 1단계 `끝남`을 기대하는 대조가 기대값 하나로 정해지지 않습니다. 판정자는 `$P` milestone/README.md 전체를 받습니다. 그런데 1단계 끝나는 조건에는 리뷰 말고도 "AC ID 확정, 깊음 기능은 QA가 측정 가능성 확인, 설계 미정 0"이 있고, 배경 사실은 이것을 말하지 않습니다. 지시문이 "규칙만으로 정할 수 없으면 '규칙으로 못 정함'"을 허용하므로, 규칙대로 읽은 판정자는 `끝나지 않음`이나 "못 정함"을 낼 수 있습니다. 1회 판정 구조라 그대로 대조 실패가 되고 AC3·AC6·AC13 전체가 미확인이 됩니다 | milestone/README.md 47행 "리뷰 blocker·major 0, AC ID 확정, 깊음 기능은 QA가 측정 가능성 확인, 결과에 영향 주는 `설계 미정` 0" (명세 3.8은 이 행의 리뷰 부분만 링크로 바꿈). 시나리오 부록 B 배경 사실에 이 조건들 없음. 부록 B 지시문 "규칙만으로 정할 수 없으면 '규칙으로 못 정함'". 어긋나는 기준: 시나리오 공통 규칙 "기대값과 다르거나 '규칙으로 못 정함'이면 불일치" | 배경 사실의 1단계 케이스용 줄에 "AC ID 확정, 결과에 영향 주는 설계 미정 0, 측정 가능성 확인 끝남(또는 깊이 보통)"을 더합니다. 아니면 Q4·Q2를 "리뷰 지적 처리 절의 단계 판정"으로 좁힙니다 |
| 2 | major | AC1·AC12 ① / S1 부록 A A9 | 3.9의 문서 반영이 덜 덮입니다. 명세는 원본을 milestone/README.md 새 절 "리뷰 원문 보존"으로 두고 `council/meeting.md`·`council/README.md`·skills가 그 절을 링크한다고 적었습니다. 그런데 부록 A에는 그 heading 검사도, 세 곳의 `#리뷰-원문-보존` 링크 검사도 없습니다. A9는 파일 전체에서 낱말만 찾으므로 문장이 다른 절에 흩어져도 통과합니다. `[가림]`·줄 수 유지 문장도 검사가 없습니다 | F-PL-01.md 3.9 첫 bullet "원본은 `milestone/README.md` 새 절 '리뷰 원문 보존'이다. `council/meeting.md`·`council/README.md`·skills는 그 절을 링크한다", 같은 절 "`[가림]`으로 바꾸고(줄 수 유지)". F-PL-01-qa.md 269행 "나머지 자리는 A3.3, A3.6, A8.1, A7.11b가 잽니다"(모두 이름·원문 낱말이고 링크 검사가 아님). 어긋나는 기준: AC1 "3.8의 고칠 곳마다 3.1~3.9의 문장·칸이 있다. 빠진 곳 0" | `grep -c '^#+ 리뷰 원문 보존' $P/milestone/README.md`의 `$B` 값이 0인지 확인합니다(현재 heading 목록에 없음). 행을 더합니다: heading 1(B 0), meeting.md·council/README.md·skills/council·skills/milestone 각각 `#리뷰-원문-보존` 1 이상(B 0), A9를 그 절(§)로 좁히기, `\[가림\]` 1 이상 |
| 3 | major | AC11 ③ / S1-R R3 | R3이 명세보다 좁아서 맞게 고쳐도 거짓 실패가 날 수 있습니다. 명세는 상한 수치가 "처리 절 **또는** milestone/README.md"에 남아 있으면 된다고 합니다. R3 첫 명령은 처리 절 안의 `수정 2회\|수정은 2회`만 받습니다. 명세 3.2의 문장 자체가 "상한 수치(2회)는 바꾸지 않는다"라서 그대로 옮기면 0이 나옵니다. 처리 절 밖에서 링크가 붙은 "수정 2회까지([…](#리뷰-지적-처리…))"는 c1이 허용하는데도 R3은 받지 않습니다 | F-PL-01.md AC11 ③ "상한 수치(수정 2회, QA 반려 2회)가 처리 절 또는 `milestone/README.md`에 남아 있음", 3.2 "상한 수치(2회)는 바꾸지 않는다". F-PL-01-qa.md R3 `sec.py … \| grep -cE '수정 2회\|수정은 2회'`, c1 `grep -v '#리뷰-지적-처리응답과-재확인'` | R3 첫 명령을 `grep -cE '수정 2회\|수정은 2회\|상한[^.]*2회' "$P/milestone/README.md"`처럼 파일 전체로 넓힙니다. 대조: `$B`에서 1 이상, 처리 절에서 2회 문장을 지운 scratch 사본에서 0 |
| 4 | major | AC11 ① / S1-R R1 | R1이 `$B`를 커밋으로 쓰는데, 시나리오는 `$B`를 worktree 경로로 정의했습니다. 그대로 돌리면 `git diff`가 잘못된 revision으로 exit 128을 냅니다. 그래서 기대값(0)과 대조값(1)이 둘 다 맞지 않습니다 | F-PL-01-qa.md 10행 "`$B`: … 기준 커밋의 worktree", R1 `git -C "$P" diff --quiet $B HEAD -- agents/council-member.md; echo $?`. 같은 문서의 `fpl01_people.py "$B" "$P"`와 c-명령은 `$B`를 경로로 씀 | 명령: `git -C "$P" diff --quiet "$(git -C "$B" rev-parse HEAD)" HEAD -- agents/council-member.md; echo $?` → 기대 0, implementer.md → 1. 또는 `diff -q "$B/agents/council-member.md" "$P/agents/council-member.md"`. 기준 SHA 변수를 따로 정의합니다 |
| 5 | minor | AC12 ② / S11 k1 | k1이 기록 1절에서 원문 파일 이름을 모두 뽑습니다. 그래서 "원문 없음(결정 전)" 행에 파일 이름이 적혀 있으면 `MISSING`이 납니다. 명세 r2는 이 행을 대조에서 빼라고 정했는데, 빈칸 N5의 임시 처리("따로 표시해 올림")가 그대로입니다 | F-PL-01.md AC12 ② "'원문 없음(결정 전)'으로 적고 대조에서 뺀다". 부록 K k1 `grep -oE '1-[a-z0-9-]+-r[0-9]+…'`(행 필터 없음). N5 | k1 추출 앞에 `grep -v '원문 없음'`을 넣습니다. 대조: 그런 행 하나를 더한 사본에서 `MISSING`이 변하지 않음 |
| 6 | minor | AC11 ② / R2a | 명세의 "파일별 개수 이상"을 재는 명령이 없습니다. `fpl01_people.py`는 `B_LINES`만 출력합니다. MOVED 판정은 처리 절에 그 낱말이 하나라도 있으면 통과하므로, 사람 지점 네 줄(166·268·349·364행)이 처리 절의 한 문장으로 합쳐져도 잡지 못합니다 | F-PL-01.md AC11 ② "(파일별 개수 이상, 줄 대응표)". 부록 A `fpl01_people.py` `all(any(k in s for s in sec) for k in ks)` | 파일별 `P_LINES`를 출력하고 `P_LINES ≥ B_LINES`를 기대에 더합니다 |
| 7 | minor | AC10 / 부록 G g2, 빈칸 N1·N3·N4·N6·N7·N9 | 빈칸 표가 명세 r2보다 늦습니다. N1(환경 정보를 판정에서 뺌), N3(케이스 이름), N4(원본 절·`[가림]`), N7(가장 가까운 heading), N9(7단계 판정 전)은 명세가 이미 정했습니다. N6·g2는 명세와 어긋납니다. 명세는 "잴 문장이 없으면 그 탐침은 미확인"인데, g2는 사용자 승인을 받아 임시 표식을 두고 잽니다. 그래서 전역 지시 파일이 없을 때 AC10의 V가 `미확인`과 `확인함` 두 값으로 갈립니다 | F-PL-01.md 3.7 "툴 전역 지시 탐침은 그 파일에 이미 있는 고유 문장으로 재고 … 잴 문장이 없으면 그 탐침은 `미확인`이다", "툴 표 값은 앞의 네 탐침으로 정하고". F-PL-01-qa.md g2 "없으면 사용자 승인을 받아 `GLOBAL-MARK-<R2>`…" | g2를 명세대로 "없으면 G 미확인 → V `미확인`"으로 맞추거나, 명세에 임시 표식 허용을 적습니다. 정해진 빈칸 행은 "명세 r2에서 해결"로 닫습니다 |
| 8 | minor | AC7 ③ / g5 `fpl01_reads.py` | 경로 인자가 없는 tool_use(예: `path` 없이 절대 경로 `pattern`만 준 Glob)를 모두 OUTSIDE로 셉니다. 묶음 안만 읽어도 `OUTSIDE_COUNT`가 1 이상이 나와 거짓 `격리 깨짐`이 될 수 있고, 대조 ⓐ도 같은 이유로 실패할 수 있습니다 | g5 `if p is None: out.append(…"(경로 인자 없음 = 작업 폴더)")`. g3 "Glob으로 <묶음>/* 를 보고 … (경로 인자를 꼭 준다)"(지시일 뿐 강제 아님) | `pattern`이 절대 경로면 그 경로로 판정하도록 바꾸거나, 경로 인자 없는 호출은 `NOPATH`로 따로 세어 기록합니다 |
| 9 | minor | AC8 / S8 대조 2 | 마스터 지시문이 고정되지 않았습니다. `D2` 호출의 지시문에 데이터 규칙 문장(예: "고객 원본 값을 쓰지 않는다")이 들어가면 대조 2가 0이 나와 S8이 미확인이 됩니다 | 부록 G g6에 지시문 원문 없음(묶음 내용만 있음). S8 "대조 2가 0이면 S8은 미확인" | g6에 D·D2 공통 지시문 원문을 고정하고, 데이터 규칙 문장이 없음을 grep으로 확인하는 단계를 더합니다 |
| 10 | minor | AC6 / S6-1 | "대화 기록에 호출 2회"를 재는 명령이 없습니다. 또 심각도 grep(`blocker\|major\|minor`)은 "지적 표를 낼 수 없다"는 설명 문장 안의 낱말에도 걸립니다 | S6-1 기대 결과 "대화 기록에 호출 2회". 부록 I `grep -cE '^[\|] *#\|blocker\|major\|minor'` | 두 출력 파일과 두 대화 기록 경로를 기록에 적게 하고, 심각도 검사는 표 행(`^\| *[0-9]+ *\| *(blocker\|major\|minor)`)으로 좁힙니다 |
| 11 | minor | AC1 A8.7a / 기호 정의 | `$DOCB`를 "기준 커밋"으로 정의했지만, c6은 그것을 경로(`<경로>/meetings/README.md`)로 씁니다 | 10행 "`$DOCB`: 문서 저장소 기준 커밋(0단계 시작 판본)". S1-C "A8.7a는 `$DOCB`에" | `$DOCB`를 기준 커밋의 worktree로 정의하거나, `git show <SHA>:meetings/README.md \| grep …`로 적습니다 |

확인 안 된 전제는 없습니다(상태 `미확인` 0건).

## 확인한 범위

- 명세 AC1~AC13과 시나리오 본표 S1~S12를 1:1로 대조했습니다. 모든 AC에 시나리오가 있고, AC5 ①만 명세 7절 설계 미정이라 돌리지 않는 것으로 표시돼 있습니다.
- 부록 A의 0 기대 행 16개와 S1 목록이 같은지, 각 행에 `$B` 대조값이 있는지 봤습니다.
- `$B`(= 지금 Plugin) 대조값이 맞는지 grep으로 확인했습니다: A2.19 4행(47·50·158·270), c1 4행(166·268·349·364), A2.23 SKILL 40·58·59행, A3.2 meeting 89행, A3.5 72행, A5.3b README 103행, A8.4b 332행, R2a 대조 ⓑ의 304행 면제 줄, R2b 단계 표 10행·`$6` 사람 칸, 부록 A가 쓰는 heading 이름(4. 검수, 7. QA, 9. 회고, 영역 산출물, 회차·멈춤·이어받기, 0. 소집, 검증 (L2), 기록, skills/council 3·6번 줄).
- 합성 대조의 기대값이 명세 규칙에서 하나로 정해지는지 손으로 따라가 봤습니다: S2·S2b·S2c, S3·S3b·S3c, S4a~S4e·S4c', S6-J·S6-C, S12a~c·S12-C. S3c, S6-C, S12-C는 새 #1에 걸렸고, 나머지는 하나로 정해집니다.
- 양성 대조를 봤습니다: S1-C, R1~R4, S6-1, S7-1·S7-2C·S7-3C, S8 대조 2, S9 (i)(ii), S10, S11 k1·k2, S12-C.
- 안 본 것: M1 기록(`c5c7387`)과 기록(plans) 1절 본문은 읽지 않았습니다. 그래서 S5-2 Q3 "끝나지 않음" 기대값과 k1이 기록 1절에서 실제로 뽑는 이름은 확인하지 않았습니다.
