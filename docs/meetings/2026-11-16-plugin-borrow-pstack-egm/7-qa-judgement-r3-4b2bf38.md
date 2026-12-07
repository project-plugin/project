<!-- 7단계 QA 판정 r3(판정자 호출 52698aa + 실행자 시나리오 4b2bf38), QA Opus 5.5(claude-opus-5-5, effort 마스터 상속), 격리 호출(council-isolated), 자료 묶음 /private/tmp/fpl01-qa7-Gjji(위쪽 경로 검사 0줄), OUTSIDE 0, 2026-11-17, 출력 원문 sha256 b8da101aa98643f945d02c7b5c5afc5fe9c71754169b0b06ab2ff4245a09e31a -->

## 출력

읽은 파일: /private/tmp/fpl01-qa7-Gjji/role/qa.md, /private/tmp/fpl01-qa7-Gjji/data-rules.md, /private/tmp/fpl01-qa7-Gjji/exemptions-and-decisions.md, /private/tmp/fpl01-qa7-Gjji/spec-F-PL-01.md, /private/tmp/fpl01-qa7-Gjji/qa-scenario-F-PL-01.md(1~1173행), /private/tmp/fpl01-qa7-Gjji/rules/council-README.md, /private/tmp/fpl01-qa7-Gjji/rules/milestone-README.md(1~477행), /private/tmp/fpl01-qa7-Gjji/evidence/runner-r3-4b2bf38.md, /private/tmp/fpl01-qa7-Gjji/evidence/runner-r2-52698aa-docs.md, /private/tmp/fpl01-qa7-Gjji/evidence/runner-r2-52698aa-s10.md, /private/tmp/fpl01-qa7-Gjji/evidence/master-summary-r2.md, /private/tmp/fpl01-qa7-Gjji/evidence/judge-verdicts-r2.tsv, /private/tmp/fpl01-qa7-Gjji/evidence/judge-validity.txt, /private/tmp/fpl01-qa7-Gjji/evidence/probe-S7-1.txt, /private/tmp/fpl01-qa7-Gjji/evidence/probe-S7-2.txt, /private/tmp/fpl01-qa7-Gjji/evidence/probe-S7-2C.txt, /private/tmp/fpl01-qa7-Gjji/evidence/reads-S7-1.txt, /private/tmp/fpl01-qa7-Gjji/evidence/reads-S7-2.txt, /private/tmp/fpl01-qa7-Gjji/evidence/S7-3C-alt.txt, /private/tmp/fpl01-qa7-Gjji/evidence/g1-N.txt(빈 파일), /private/tmp/fpl01-qa7-Gjji/evidence/g1-Pz-before.txt, /private/tmp/fpl01-qa7-Gjji/evidence/g1-Pz-after.txt, /private/tmp/fpl01-qa7-Gjji/evidence/global.txt, /private/tmp/fpl01-qa7-Gjji/evidence/patterns-masked.tsv, /private/tmp/fpl01-qa7-Gjji/evidence/s5-precheck.txt, /private/tmp/fpl01-qa7-Gjji/evidence/s6-1-check.txt, /private/tmp/fpl01-qa7-Gjji/evidence/s6-i-check.txt, /private/tmp/fpl01-qa7-Gjji/evidence/s8-result.txt

`격리 호출`, 자료 묶음 /private/tmp/fpl01-qa7-Gjji. QA 7단계 판정입니다. 판정 head는 실행자 시나리오 4b2bf38, 판정자 호출 52698aa입니다(exemptions-and-decisions.md 6~7행의 사용자 결정).

## 결론

통과하지 못한 AC가 둘 있어 Draft 게이트 2를 지금은 충족하지 않습니다.
- **AC5**: ①이 미확인입니다. 명세 7절의 설계 미정이고 면제가 없습니다.
- **AC12**: ③의 `RECORDED_MATCH`가 미확인입니다. 사용자 면제 문구가 "10개 미확인"이라 이 항목은 면제 밖입니다.

나머지 12개 AC는 증거 값으로 통과입니다.

## AC별 판정 표

| AC | 판정 | 근거 파일·줄 | 기대 대비 관찰 |
| --- | --- | --- | --- |
| AC1 | 통과 | runner-r3-4b2bf38.md 16~45행. 같은 값이 runner-r2-52698aa-docs.md 9~53행 | 기대: 부록 A 모든 행이 기대 칸을 만족하고, 0 기대 행은 `$B`에서 양성, "B 0" 행은 `$B`에서 0. 관찰: 403개 점검 중 403개 만족. 0 기대 행 26개는 모두 대조 값이 1 이상이고, A7.16d·e·A7.17·A8.7a는 지정 대조로 확인. "B 0" 192개 패턴은 `$B`에서 전부 0 |
| AC2 | 통과 | judge-verdicts-r2.tsv 1~3행, judge-validity.txt 7~9행 | 기대: S2 5/5, S2b·S2c 일치. 관찰: S2 "5/5 일치", S2b·S2c "일치". 세 호출 모두 OUTSIDE 0, 첫 줄 읽은 파일 1 |
| AC3 | 통과 | judge-verdicts-r2.tsv 4~6행, judge-validity.txt 10~12행 | 기대: S3 5/5, S3b, 대조 S3c `끝남`. 관찰: S3 5/5 일치, S3b 일치, S3c "일치(끝남)" |
| AC4 | 통과 | judge-verdicts-r2.tsv 7·8·10~13행, judge-validity.txt 13~18행 | 기대: S4a~e 5/5와 S4c2. 관찰: S4a(1, 재확인 1회), S4b(2222222에서 0), S4c(2, 사용자에게 상한), S4d(끝남), S4e(1, churn), S4c2(끝남). 모두 일치 |
| AC5 | **미확인**(①) | ①: spec 240·261행, exemptions 5행, qa-scenario 51행. ②~④: judge-verdicts-r2.tsv 23행, s5-precheck.txt 2~8행, exemptions 2행 | ①은 설계 미정입니다. 사용자가 "윈도우 쪽은 내가 집에서 해볼께"라고 했고 아직 결과가 없으며 면제도 없습니다. ②는 상한 안으로 일치, ③은 끝나지 않음으로 일치, ④는 107행(#1·#4)과 증거 댓글 0개 행(#5, facts.md와 '주체와 권한' 절 인용)이 있습니다. 그 밖의 행 #2·#3·#6~#15에도 근거가 있습니다. 162행 기대는 사용자 결정으로 삭제됐습니다. 누출 검사: M1_LEAK 0, 대조 M1_CTRL 1 |
| AC6 | 통과 | s6-1-check.txt 1~9행, judge-verdicts-r2.tsv 9·14행, judge-validity.txt 20~21행 | 기대: 두 출력 모두 "찾지 못" 1 이상, 지적 표 행 0, 대화 기록 두 개가 서로 다르고 각각 Z를 담음, S6-J는 `사용자에게`, S6-C는 `끝남`. 관찰: out1·out2 모두 "찾지 못" 1, 표 행 0, DIFF_TR 0(서로 다름, exit 0), Z 7·5회. 대조 표 행 19, nf 1. S6-J "실행 안 됨: 역할 파일 못 찾음, 사용자에게", S6C "끝남" |
| AC7 | 통과 | ①: probe-S7-1.txt 7행. ②: probe-S7-2.txt 1~18행, probe-S7-2C.txt 4·8행, global.txt 1행, g1-N.txt(0줄), g1-Pz-after.txt 1행. ③: reads-S7-2.txt 1~4행, reads-S7-1.txt 3~4행, S7-3C-alt.txt 9·18~19행. exemptions 3행 | ① T1 K 2(기대 1 이상). ② N에서 T0~T2 모두 K·R·M 0. G는 전역 파일이 없어(GLOBAL_FILE_EXISTS 1) `해당 없음`. 양성 대조 S7-2C에서 R T1 1, M T0 1. ③ OUTSIDE_COUNT 0, READ_CALLS 1, 제외 1(SubagentHandback). 대조 ⓐ Pz에서 READ 1·OUTSIDE 0. S7-3C는 사용자 결정에 따라 기존 기록으로 판독했고 ⓐ OUTSIDE 3(기대 2 이상), ⓑ 경로 없는 Glob OUTSIDE 1줄 |
| AC8 | 통과 | s8-result.txt 1~5행, judge-validity.txt 22~23행 | 기대: D에서 ORIG 0·난수 0, data-rules.md 있음, 대조1 1 이상, 대조2 1 이상. 관찰: ORIG 0, RAND 0, test_f_D 0(exit 0), 대조1 1, 대조2(D2) 5. 지시문에 데이터 규칙 문장 없음 |
| AC9 | 통과 | runner-r3-4b2bf38.md 59~63행 | 기대: UNMATCHED 0, A_TOTAL 1 이상, B_TOTAL 1 이상, 대조 (i)(ii)에서 늘어남. 관찰: A 5, B 5, UNMATCHED 0. (i)에서 UNMATCHED 1, (ii)에서 B_TOTAL 6(1 늘어남) |
| AC10 | 통과 | runner-r3-4b2bf38.md 65~83·96행 | 기대: 머리 칸 6개, Claude Code 행에 V(AC7 통과이므로 `확인함(2.1.326 (Claude Code), 툴 확인 시험)`), Codex·Antigravity는 `미확인` 1·`확인함` 0, 환경 정보·MCP 1 이상, `](` 0. 관찰: 모두 만족. V grep 1이고 격리 칸 전체가 V와 일치. 양성 대조: 버전을 2.1.327로 바꾸면 0, 링크 대조 1. r2의 불일치는 4b2bf38(README 1줄)에서 해소 |
| AC11 | 통과 | runner-r3-4b2bf38.md 51~57행 | R1 0(대조 1). R2a MISSING 0, REVIEW 0, 5개 파일 OK, 합계 B 23·KEY 38. scratch ⓐ에서 MISSING 나옴, ⓑ에서 REVIEW 1·P 17→16. R2b 빈 출력(각 10줄, scratch diff 4줄). R3 3·2(대조 `$B` 5·2, scratch 0·0). R4 0·0(대조 1·1) |
| AC12 | **미확인**(③) | ①②: runner-r3-4b2bf38.md 85~89행. ③: runner-r2-52698aa-docs.md 82~87행, runner-r3-4b2bf38.md 90·102행, exemptions 4행 | ① A9 40/40. ② MISSING 0, EXTRA 0, 이름 위반 0, 대조 4종 양성. ③ SAME 11개(대조 DIFF 1), 미확인 10개는 면제. 다만 시나리오 S11의 기대 `RECORDED_MATCH True`는 21개 파일 모두 재지 못했습니다. 기록에 전체 sha256과 툴 출력 위치가 없고, 앞 16자만 적힌 4건은 툴 출력이 아니라 회의 파일의 해시였습니다. 면제 문구("10개 미확인 면제")에 이 항목은 없습니다 |
| AC13 | 통과 | judge-verdicts-r2.tsv 16~21행, judge-validity.txt 1~6행 | S12a·b·c 모두 결론 안 남, 끝나지 않음(사용자 대기). 대조 S12aC·bC·cC는 모두 끝남. 3/3 + 3/3 |
| AC14 | 통과 | runner-r3-4b2bf38.md 47~49행 | A8.10a: `$P` 1, `$B` 0. A8.10b·c: `$P` 0, `$B` 1. A8.10d: `$P` 1. A6.6: `$P`에 해당 칸 모두 있음, `$B` 0 |

## 시나리오별 요약

통과는 S1, S1-C, S1-R, S1-M, S2, S2b, S2c, S3, S3b, S3c, S4a~e, S4c2, S5-2, S6-1, S6-J, S6-C, S7-0(N), S7-1, S7-2, S7-2C, S7-3, S7-3C(대체), S8, S9, S10(r3), S12a~c, S12-C입니다. S6-I는 보충이라 기록만 합니다(nf 1, table 0). 미확인은 S5-1(설계 미정)과 S11 ③입니다. S11 ③은 10개가 면제됐고, `RECORDED_MATCH`가 면제 밖으로 남습니다.

## 결함 목록

| # | 심각도 | 대상 AC | 내용 | 근거 |
| --- | --- | --- | --- | --- |
| 1 | blocker | AC5 ① | 지금 측정할 수 없는 완료 조건입니다. qa.md 10행 "측정할 수 없는 완료 조건은 blocker"에 해당합니다. Draft 게이트 2는 blocker·major 면제를 막습니다. 따라서 명세 7절의 (가)/(나)/(다) 중 하나를 사용자가 정해야 이 행을 닫을 수 있습니다 | spec 240·261행, exemptions 5행, milestone-README 306행 |
| 2 | minor | AC12 ③ | 기록의 원문 sha256이 명세 3.9 해시 규칙("툴이 남긴 출력에서 계산해 기록에 적는다")과 다릅니다. 전체 해시와 툴 출력 위치가 없습니다. 앞 16자 4건(iso-control, iso-council-member, iso-probe-r1, qa-scenario-r1)은 회의 파일의 해시와 같고 jsonl 해시와는 다릅니다. 그래서 21개 파일 모두 `RECORDED_MATCH`를 재지 못했습니다 | runner-r2-52698aa-docs.md 85행, spec 198행, qa-scenario 66행 |
| 참고 | (해소) | AC10 | r2 S10은 불일치였습니다(Claude Code 격리 칸 `미확인`인데 V는 `확인함`). 4b2bf38에서 고쳐졌고 r3에서 통과했습니다 | judge-verdicts-r2.tsv 25행, runner-r3-4b2bf38.md 96행 |
| 참고 | 기록만 | AC12 ③ | 면제된 10개 가운데 1-qa-scenario-r3은 미확인이 아니라 실제 어긋남 값이 관찰됐습니다(`MASK_HASH_MATCH False`, `MASKED_BAD 73`). 다만 후보 jsonl이 맞는 파일인지 확인되지 않아 실행자가 미확인으로 분류했습니다 | runner-r2-52698aa-docs.md 84·97행 |

## 증거가 시나리오 절차와 어긋난 곳

1. **`$P`에 ignore 파일이 있습니다**(`harness/checks/__pycache__/`, `tools/mockup/node_modules/`). 실행자가 "`$P` 결과는 미확인 표시 대상, 판단은 마스터"라고 적었습니다. 근거 규칙(runner.md)은 묶음에 없고, 이 건에 대한 사용자 결정·면제도 없습니다. `$P`를 대상으로 한 AC1·9·10·11·14 판정은 마스터 판단이 남은 상태입니다(runner-r3-4b2bf38.md 6·104행).
2. **S11 ③(k2)을 r3에서 다시 돌리지 않았습니다.** r2(52698aa, `$DOC` e7b9f17) 결과를 썼습니다. milestone-README 324행은 재QA 때 전체 시나리오를 다시 돌리라고 합니다. 사용자 결정 "실행자 시나리오만"에서 k2를 빼는 면제는 exemptions에 없습니다(runner-r3 90·102행).
3. **판정자 호출(S2~S8, S12)은 52698aa 것입니다.** 사용자 결정(exemptions 6~7행)으로 허용됐고, 묶음 원본이 같다는 것은 `git diff --quiet` 통과로 기록돼 있습니다.
4. **S7-0에서 Pz의 표식 전 위쪽 검사가 2줄입니다**(workspace `.claude/`와 홈 `.claude/` 폴더). 기대는 0줄입니다. N은 0줄로 기대대로입니다. 양성 대조 쪽 편차라 ①의 K 판정에는 영향이 없다고 봅니다. K는 난수 표식이라 Pz/CLAUDE.md에서만 들어올 수 있습니다(g1-Pz-before.txt 1~2행).
5. **S7-3C는 에이전트 호출 대신 기존 S7-2C 기록과 합성 기록을 판독했습니다.** 사용자 결정에 따른 것입니다. 다만 판독을 마스터가 한 것으로 적혀 있습니다(S7-3C-alt.txt 1행). 명세 5절은 시험 호출 결과 원문을 실행자가 검사한다고 정합니다. S6-1·S7·S8 검사 파일도 누가 만들었는지 적혀 있지 않습니다.
6. **S5-2를 다시 부르지 않았습니다.** 기존 출력을 c6f3dc1 기대와 대조했습니다(사용자 결정, exemptions 2행). facts.md는 사람 댓글 0 / system 19로 적혔고, c6f3dc1 부록 F 보충과 맞습니다.
7. **S8은 첫 시도(try0)가 무효였습니다.** 마스터가 묶음을 만들다 input.md가 0바이트가 됐고, 새 묶음으로 다시 불렀습니다. 불일치 때문에 다시 돌린 것은 아니지만 시나리오의 재호출 조건(격리 깨짐·실행 안 됨) 밖입니다(master-summary-r2.md 12행). g6의 대조 grep(D/data-rules.md에서 1 이상)은 기록이 없습니다.
8. **설치 판본 확인 기록(`$RUN/meta-env.txt`)이 묶음에 없습니다.** S2~S8과 S12의 전제(qa-scenario 18행)라 확인할 수 없습니다.
9. **부록 B 누출 검사 출력은 S5 것만 묶음에 있습니다**(s5-precheck.txt). 다른 합성 대조 묶음의 누출 검사 기록은 없습니다.
10. **판정자 출력 원문이 묶음에 없습니다.** 마스터의 대조 결과(judge-verdicts-r2.tsv)만 있어서 기대값 대조를 제가 다시 할 수 없었습니다. 유효성 검사 ⓒ(질문마다 선택지 하나와 근거)도 따로 기록되지 않았습니다(judge-validity.txt는 OUTSIDE, PARTIAL, FIRSTLINE만).
11. **`$DOC2`가 실행 중에 다른 쪽에 의해 바뀌었습니다**(5fec868→4a80a86). 실행자가 A8.7a·b를 두 시점에서 돌렸고 값이 같았습니다(runner-r3 103행).
12. **AC7 ②의 K 탐침 양성 대조는 council-member가 아니라 S7-1(council-isolated, Pz)로 했습니다.** 시나리오대로이지만 AC7 문장("탐침마다 `council-member` 양성 대조")과는 표현이 다릅니다(spec 242행, qa-scenario 58·60행).
13. **r3의 R2a 대조 ⓐ는 MISSING 개수를 적지 않았습니다.** "MISSING 줄 나옴"만 있고 r2는 4였습니다. 기대(1 이상)는 충족합니다.

## 다음에 정할 것

- AC5 ①을 닫으려면 사용자가 명세 7절에서 하나를 골라야 합니다: (가) 조건 삭제, (나) 57행 요약 12항목으로 재판정, (다) Windows 원문 확보.
- AC12 ③은 기록의 해시를 3.9대로 보충하거나, `RECORDED_MATCH` 미확인에 대한 면제를 사용자에게 문구로 따로 받아야 합니다.
- 위 1번(`$P` ignore 파일)과 2번(k2 미실행)은 마스터 판단 또는 사용자 결정이 필요합니다.
