# F-PL-02 규칙 ID 목록

- 상태: `active` (구현 판본: 새 위치는 project `8338daf`의 실제 값, 개정 행 핵심어는 새 문장에서 뽑음. 2단계 판본은 `90a1ebc`)
- 작성: 2026-11-17, 마스터 대리
- 기능 명세: [F-PL-02](F-PL-02.md) 3.1, 3.9, AC7
- 출처: project@`17fc7e1`의 `AGENTS.md`, 루트 `README.md`, `agents/*`, `milestone/**`, `council/**`, `skills/*/SKILL.md`, `rules/git-workflow.md`
- 만든 도구: `<workspace>/.runs/plugin-diet/tools/` (`completeness.sh` 후보 줄 뽑기, `rules_data.py` 원자료, `build_rules.py` 표 생성·검사, 결과 `candidates.txt`·`check.txt`)

## 요약

| 항목 | 값 |
| --- | --- |
| 완전성 검사 후보 줄 (3.1) | 641 |
| 빠진 줄 | 0 |
| 규칙 ID 행 | 300 (유지 275, 개정 21, 삭제 4; RULE-300은 4단계 리뷰 r1 #10(a)로 더함) |
| 제외 표 행 (줄 수) | 64 (280줄) |
| 후보 밖에서 행에 넣은 줄 | 14 (council/README.md:53,54,55,163; council/meeting.md:92; milestone/README.md:47,164,170,305,408,420,441,442; milestone/templates/milestone-log.md:48) |

## 읽는 법

- **종류:** `강제`(하네스·CI·도구 구성), `상한`, `권한`(누가 하고 누가 못 하나), `게이트`(끝나는·통과 조건), `승인`(사람 승인·컨펌·사용자에게 올림), `지시`(그 밖의 꼭 지킬 문장).
- **옛 위치:** `파일:줄`(17fc7e1). 같은 규칙이 여러 곳에 있으면 한 행에 모았다. `skills/milestone/SKILL.md`와 템플릿의 중복 문장은 원본(`milestone/README.md`) 행에 묶었다. 같은 줄이 두 행에 있으면 그 줄에 규칙이 둘이다(남는 부분은 `유지`, 바뀌는 부분은 `개정`).
- **핵심어:** `유지` 행은 지금 문장의 3어절 이상 연속 문자열. 문장을 다듬으면 새 문장에서 다시 뽑고 지금 값을 "옛 핵심어"로 옮긴다. `개정` 행의 `예정:` 값은 명세 문구에서 뽑은 예정값이며 구현 뒤 새 문장에서 다시 뽑는다. `삭제` 행은 핵심어 `-`, 옛 핵심어가 `milestone/`·`council/`·`skills/`에서 0건이어야 한다.
- **새 위치:** 3.1 파일 표의 예정 위치. `milestone/stages/…`는 단계 파일, `council/evidence.md`·`isolation.md`·`minutes.md`는 옮긴 절. 기본 규칙: `milestone/README.md` 0~9절 → 단계 파일, 리뷰 지적 처리 → `review.md`, 리뷰 원문 보존 → `council/minutes.md`, 승격 대기 → `backlog.md`, 나머지 → 공통 README. `council/README.md` 지적의 근거 → `evidence.md`, 격리 호출 → `isolation.md`. 그 밖의 파일은 같은 파일. 역할 파일의 공통 "출력" 문단은 `council/roles/common.md`.
- **다듬음 확인:** 4단계 리뷰어가 옛·새 문장 뜻이 같은지 보고 회차를 적는다(옛 핵심어 칸이 찬 행).

## 규칙 ID

| ID | 종류 | 옛 위치 | 핵심어 | 옛 핵심어 | 새 위치 | 상태 | 다듬음 확인 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RULE-001 | 게이트 | AGENTS.md:7 | `둘 다 없으면 작업하지 말고 보고한다` |  | AGENTS.md#시작-순서 | 유지 |  |
| RULE-002 | 승인 | AGENTS.md:8 | `필요할 때 사용자에게 묻는다` |  | AGENTS.md#시작-순서 | 유지 |  |
| RULE-003 | 승인 | AGENTS.md:10 | `사용자 컨펌을 받은 뒤에 설계에 들어간다` |  | AGENTS.md#시작-순서 | 유지 |  |
| RULE-004 | 강제 | AGENTS.md:18 | `하네스를 우회하지 않는다.` / `` `--no-verify` 같은 우회를 쓰지 않고 `` |  | AGENTS.md#원칙 | 유지 |  |
| RULE-005 | 지시 | AGENTS.md:19 | `확인하지 않은 것을 완료·통과로 기록하지 않는다` |  | AGENTS.md#원칙 | 유지 |  |
| RULE-006 | 승인 | AGENTS.md:20 | `되돌리기 어려운 일은 어느 단계든` / `최종 결정은 사람이 한다` |  | AGENTS.md#원칙 | 유지 |  |
| RULE-007 | 지시 | AGENTS.md:21 | `같은 대화에서 쓴 것을 같은 대화에서 승인하지 않는다` |  | AGENTS.md#원칙 | 유지 |  |
| RULE-008 | 권한 | AGENTS.md:28 | `push와 GitLab 쓰기는 마스터만 하고, merge는 사람이 한다` |  | AGENTS.md#원칙 | 유지 |  |
| RULE-009 | 강제 | AGENTS.md:30 | `강제 장치가 있는 규칙이고, 없으면 지시문이다` |  | AGENTS.md#원칙 | 유지 |  |
| RULE-010 | 지시 | AGENTS.md:48 | `도메인 용어)을 넣지 않는다` |  | AGENTS.md#이-폴더를-고칠-때 | 유지 |  |
| RULE-011 | 강제 | README.md:107 | `지시문이 처음 어겨지면 행을 더하고` / `위반 기록이 두 개가 되면 회고 승격 후보다` |  | README.md#강제-장치 | 유지 |  |
| RULE-012 | 강제 | README.md:111,112,113,114,115 | `보호 branch 직접 커밋 금지` / `커밋 신원 일치` / `큰 파일 커밋 금지` |  | README.md#강제-장치 | 유지 |  |
| RULE-013 | 강제 | README.md:116 | `MR 설명의 영역 산출물 줄` |  | README.md#강제-장치 | 유지 |  |
| RULE-014 | 강제 | agents/council-isolated.md:4,5; agents/council-member.md:4; agents/implementer.md:4; agents/runner.md:4 | `tools: Read, Grep, Glob` / `Glob, Edit, Write, Bash` / `Glob, Bash, PowerShell` |  | agents/*.md | 유지 |  |
| RULE-015 | 권한 | agents/council-isolated.md:8 | `자료 묶음 안 사본만 읽는다` / `포함)을 찾아 읽지 않는다` |  | agents/council-isolated.md | 유지 |  |
| RULE-016 | 권한 | agents/council-isolated.md:10 | `자료 묶음 경로를 인자로 준다` / `경로 인자 없이 부르지 않는다` |  | agents/council-isolated.md | 유지 |  |
| RULE-017 | 지시 | agents/council-isolated.md:11 | `결과 첫 줄에 읽은 파일 목록(실제 경로)을 적는다` |  | agents/council-isolated.md | 유지 |  |
| RULE-018 | 지시 | agents/council-isolated.md:12 | `역할 파일 사본을 찾지 못하면 의견을 내지 말고` |  | agents/council-isolated.md | 유지 |  |
| RULE-019 | 지시 | agents/council-isolated.md:13 | `자료 묶음 안 데이터 규칙 요약을 따른다` |  | agents/council-isolated.md | 유지 |  |
| RULE-020 | 권한 | agents/council-isolated.md:14 | `파일을 고치지 않는다. 직접 실행하지 않는다.` |  | agents/council-isolated.md | 유지 |  |
| RULE-021 | 지시 | agents/council-member.md:7 | `막을 수 있는 범위·출력 형식을 그대로 따른다` / `파일을 찾지 못하면 의견을 내지 말고` |  | agents/council-member.md | 유지 |  |
| RULE-022 | 권한 | agents/council-member.md:9 | `다른 멤버의 의견을 찾아 읽지 않는다` |  | agents/council-member.md | 유지 |  |
| RULE-023 | 지시 | agents/council-member.md:10 | `가져온 안의 결함만 지적 표로 낸다` |  | agents/council-member.md | 유지 |  |
| RULE-024 | 지시 | agents/council-member.md:11 | `반박 / 인정 / 범위를 좁힘 중 하나만 하고` |  | agents/council-member.md | 유지 |  |
| RULE-025 | 권한 | agents/council-member.md:12 | `실행자 결과만 보고 판정한다` / `직접 실행하지 않는다.` |  | agents/council-member.md | 유지 |  |
| RULE-026 | 권한 | agents/council-member.md:13 | `적힌 자료만 읽는다. 파일을 고치지 않는다.` |  | agents/council-member.md | 유지 |  |
| RULE-027 | 지시 | agents/implementer.md:7 | `` `../project/rules/git-workflow.md`를 읽고 따른다 `` |  | agents/implementer.md | 유지 |  |
| RULE-028 | 권한 | agents/implementer.md:11; agents/runner.md:11 | `마스터가 넘긴 것만 기준으로 삼는다` |  | agents/implementer.md, agents/runner.md | 유지 |  |
| RULE-029 | 지시 | agents/implementer.md:18 | `다른 저장소 에이전트의 진행 상황이나 코드에 기대지 않는다` |  | agents/implementer.md#입력 | 유지 |  |
| RULE-030 | 지시 | agents/implementer.md:22 | `설계에 없는 동작을 더하지 않는다` / `가장 단순한 구현을 먼저 쓰고` |  | agents/implementer.md#하는-일 | 유지 |  |
| RULE-031 | 지시 | agents/implementer.md:23 | `상수에는 합성 값만 쓴다` / `보호 데이터 파일을 만들지 않는다` |  | agents/implementer.md#하는-일 | 유지 |  |
| RULE-032 | 게이트 | agents/implementer.md:24 | `설계 문서는 고치지 않는다(마스터가 반영)` / `결과에 영향을 주는 빈칸이면 멈춘다` |  | agents/implementer.md#하는-일 | 유지 |  |
| RULE-033 | 권한 | agents/implementer.md:25 | `**로컬에서 커밋만** 한다` / `하네스가 막으면 우회하지 않고 고친다` |  | agents/implementer.md#하는-일 | 유지 |  |
| RULE-034 | 게이트 | agents/implementer.md:26 | `판정은 4단계 실행자가 다시 돌려서 한다` |  | agents/implementer.md#하는-일 | 유지 |  |
| RULE-035 | 게이트 | agents/implementer.md:30,31,32,33,34,36 | `하네스가 막았는데 이유를 고칠 수 없을 때` / `밖의 파일을 고쳐야 할 때` / `멈춘 이유와 근거(파일:줄, 설계 문서 절)를 보고에 적는다` |  | agents/implementer.md#멈추고-마스터에게-돌려줄-때 | 유지 |  |
| RULE-036 | 권한 | agents/implementer.md:38 | `자기 blocker·major의 반박·넘김은 확정하지 않는다` |  | agents/implementer.md#멈추고-마스터에게-돌려줄-때 | 유지 |  |
| RULE-037 | 권한 | agents/implementer.md:42 | `MR을 만들거나 Ready로 바꾸지 않는다` / `glab으로 issue·댓글·라벨을 쓰지 않는다` |  | agents/implementer.md#하지-않는-것 | 유지 |  |
| RULE-038 | 지시 | agents/implementer.md:43 | `자기 코드를 승인하지 않는다` |  | agents/implementer.md#하지-않는-것 | 유지 |  |
| RULE-039 | 강제 | agents/implementer.md:44 | `` `--no-verify` 같은 우회를 쓰지 않는다 `` |  | agents/implementer.md#하지-않는-것 | 유지 |  |
| RULE-040 | 지시 | agents/implementer.md:45 | `보호 데이터를 읽어 문서·커밋·댓글에 원본 값을 쓰지 않는다` |  | agents/implementer.md#하지-않는-것 | 유지 |  |
| RULE-041 | 지시 | agents/implementer.md:47 | `보고 파일에도 보호 데이터의 원본 값과` |  | agents/implementer.md#하지-않는-것 | 유지 |  |
| RULE-042 | 지시 | agents/implementer.md:51 | `보고 원문을 실행 폴더에 파일로 남기고` |  | agents/implementer.md#최종-보고 | 유지 |  |
| RULE-043 | 지시 | agents/runner.md:7 | `` 과제 설정은 저장소의 `git config project.config`, 없으면 `` |  | agents/runner.md | 유지 |  |
| RULE-044 | 권한 | agents/runner.md:19 | `구현자의 의도 설명이나 보고는 받지 않는다` |  | agents/runner.md#입력 | 유지 |  |
| RULE-045 | 게이트 | agents/runner.md:23 | `SHA가 다르면 실행하지 않는다` / `결과를 모두 "미확인"으로 적는다` |  | agents/runner.md#하는-일 | 유지 |  |
| RULE-046 | 지시 | agents/runner.md:24 | `결과가 나쁘다고 명령이나 시나리오를 바꾸지 않는다` |  | agents/runner.md#하는-일 | 유지 |  |
| RULE-047 | 게이트 | agents/runner.md:25 | `알려진 양성 하나를 잡아 보이고` / `양성을 만들 때 저장소 파일은 고치지 않는다` |  | agents/runner.md#하는-일 | 유지 |  |
| RULE-048 | 지시 | agents/runner.md:26 | `못 찾은 AC는 "없음"으로 적는다` |  | agents/runner.md#하는-일 | 유지 |  |
| RULE-049 | 지시 | agents/runner.md:28 | `` 저장소 작업 트리가 시작 때와 같은지(`git status`) 확인해 `` |  | agents/runner.md#하는-일 | 유지 |  |
| RULE-050 | 권한 | agents/runner.md:32 | `저장소 파일을 고치거나 커밋하지 않는다` |  | agents/runner.md#하지-않는-것 | 유지 |  |
| RULE-051 | 권한 | agents/runner.md:33 | `glab을 쓰기 용도로 실행하지 않는다` |  | agents/runner.md#하지-않는-것 | 유지 |  |
| RULE-052 | 권한 | agents/runner.md:34 | `7단계는 QA가 한다.` / `돌리지 못한 항목은 "미확인"으로 적는다` |  | agents/runner.md#하지-않는-것 | 유지 |  |
| RULE-053 | 지시 | agents/runner.md:35 | `그 부분을 지우고 지웠다고 적는다` |  | agents/runner.md#하지-않는-것 | 유지 |  |
| RULE-054 | 지시 | agents/runner.md:39 | `마스터에게는 같은 항목의 요약만 돌려준다` |  | agents/runner.md#보고 | 유지 |  |
| RULE-055 | 지시 | council/roles/ai-modeler.md:11; council/roles/backend.md:12; council/roles/data-analyst.md:13; council/roles/data-domain.md:13; council/roles/domain-expert.md:13; council/roles/frontend.md:12; council/roles/infra.md:11; council/roles/planner.md:11; council/roles/tech-lead.md:11 | `blocker·major 우려는 근거, 그 밖의 우려는 확인 방법 칸` / `없으면 "없음" + 확인한 범위` |  | council/roles/common.md#출력 | 유지 |  |
| RULE-056 | 권한 | council/roles/ai-modeler.md:10 | `누수·잘못된 분할은 blocker` |  | council/roles/ai-modeler.md#ai-모델러 | 유지 |  |
| RULE-057 | 권한 | council/roles/backend.md:11 | `계약 불일치·데이터 손실 위험은 blocker` |  | council/roles/backend.md#be | 유지 |  |
| RULE-058 | 승인 | council/roles/challenger.md:4 | `마스터가 빼려면 사용자 승인이 필요하다` |  | council/roles/challenger.md#반론자 | 유지 |  |
| RULE-059 | 권한 | council/roles/challenger.md:9 | `다른 멤버 의견(1단계)은 받지 않는다` |  | council/roles/challenger.md#반론자 | 유지 |  |
| RULE-060 | 권한 | council/roles/challenger.md:11 | `모든 영역. 근거가 있어야 한다` |  | council/roles/challenger.md#반론자 | 유지 |  |
| RULE-061 | 지시 | council/roles/challenger.md:12 | `아래 지적 표와 버린 지적 표만` |  | council/roles/challenger.md#반론자 | 유지 |  |
| RULE-062 | 지시 | council/roles/challenger.md:17,18,19 | `이대로면 결과가 틀리거나 제약을 어긴다` / `결과를 믿기 어렵게 만들거나 재작업이 크다` |  | council/roles/challenger.md#반론자 | 유지 |  |
| RULE-063 | 지시 | council/roles/challenger.md:21 | `근거를 못 댄 의심은 본표 아래` |  | council/roles/challenger.md#반론자 | 유지 |  |
| RULE-064 | 지시 | council/roles/challenger.md:28 | `지적 개수를 채우려고 지어내지 않는다.` |  | council/roles/challenger.md#하지-않는-것 | 유지 |  |
| RULE-065 | 지시 | council/roles/data-analyst.md:5 | `` 근거 없이 떠올린 후보는 `추정`으로 표시한다 `` |  | council/roles/data-analyst.md#데이터-분석 | 유지 |  |
| RULE-066 | 권한 | council/roles/data-analyst.md:12 | `11절 중 분석·탐지 결과에 해당하는 것` |  | council/roles/data-analyst.md#데이터-분석 | 유지 |  |
| RULE-067 | 권한 | council/roles/data-analyst.md:27 | `원본 데이터를 열지 않는다.` / `보호 데이터의 개별 값을 출력에 옮기지 않는다(9절)` |  | council/roles/data-analyst.md#하지-않는-것 | 유지 |  |
| RULE-068 | 권한 | council/roles/data-domain.md:12 | `` 11절 중 데이터의 뜻·정답·`추정`인 뜻에 기댄 `확인` `` |  | council/roles/data-domain.md#데이터-도메인 | 유지 |  |
| RULE-069 | 권한 | council/roles/data-domain.md:29 | `고객 데이터 원본을 열거나` / `그럴듯한 컬럼 해석을 출처 없이 사실처럼 쓰지 않는다` |  | council/roles/data-domain.md#하지-않는-것 | 유지 |  |
| RULE-070 | 권한 | council/roles/domain-expert.md:12 | `확인된 사실과 충돌하면 blocker` |  | council/roles/domain-expert.md#도메인-전문가 | 유지 |  |
| RULE-071 | 지시 | council/roles/domain-expert.md:27 | `그럴듯한 도메인 설명을 출처 없이 사실처럼 쓰지 않는다` |  | council/roles/domain-expert.md#하지-않는-것 | 유지 |  |
| RULE-072 | 권한 | council/roles/frontend.md:11 | `계약 밖의 값 사용·실제 데이터 노출은 blocker` |  | council/roles/frontend.md#fe | 유지 |  |
| RULE-073 | 권한 | council/roles/infra.md:10 | `비밀값·보호 데이터 노출은 blocker` |  | council/roles/infra.md#인프라 | 유지 |  |
| RULE-074 | 권한 | council/roles/planner.md:10 | `사업 범위·일정 제약 위반은 blocker` |  | council/roles/planner.md#기획-po | 유지 |  |
| RULE-075 | 권한 | council/roles/planner.md:15 | `회의 진행·구성은 마스터 몫이다` |  | council/roles/planner.md#기획-po | 유지 |  |
| RULE-076 | 권한 | council/roles/qa.md:8 | `구현 의도 설명과 코드는 받지 않는다` |  | council/roles/qa.md#qa | 유지 |  |
| RULE-077 | 권한 | council/roles/qa.md:10 | `측정할 수 없는 완료 조건은 blocker` |  | council/roles/qa.md#qa | 유지 |  |
| RULE-078 | 지시 | council/roles/qa.md:11 | `7단계는 QA 판정 표(시나리오별·AC별, 판정마다 증거 위치)` |  | council/roles/qa.md#qa | 유지 |  |
| RULE-079 | 게이트 | council/roles/qa.md:20 | `모든 AC가 잴 수 있는지 확인한다. 잴 수 없으면 blocker` |  | council/roles/qa.md#두-가지-쓰임 | 유지 |  |
| RULE-080 | 게이트 | council/roles/qa.md:21 | `증거가 없거나 표와 결과가 어긋나는 행은 "미확인"이다` |  | council/roles/qa.md#두-가지-쓰임 | 유지 |  |
| RULE-081 | 게이트 | council/roles/reviewer.md:4 | `하네스가 통과한 뒤, MR을 올리기 전에` |  | council/roles/reviewer.md#리뷰어-설계-적합성 | 유지 |  |
| RULE-082 | 권한 | council/roles/reviewer.md:12 | `설계·계약과 다른 동작은 blocker` |  | council/roles/reviewer.md#리뷰어-설계-적합성 | 유지 |  |
| RULE-083 | 지시 | council/roles/reviewer.md:13 | `그 아래 "검사 승격 후보"(원칙 5절, 없으면 생략)` |  | council/roles/reviewer.md#리뷰어-설계-적합성 | 유지 |  |
| RULE-084 | 지시 | council/roles/reviewer.md:18 | `지적이 없으면 "지적 없음"과 함께 확인한 범위(대조한 설계 항목)를 적는다` |  | council/roles/reviewer.md#리뷰어-설계-적합성 | 유지 |  |
| RULE-085 | 권한 | council/roles/reviewer.md:22 | `코드를 고치지 않는다.` |  | council/roles/reviewer.md#하지-않는-것 | 유지 |  |
| RULE-086 | 지시 | council/roles/reviewer.md:23 | `이미 잡는 것을 다시 지적하지 않는다` |  | council/roles/reviewer.md#하지-않는-것 | 유지 |  |
| RULE-087 | 권한 | council/roles/reviewer.md:24 | `실행 결과를 판정하지 않는다.` |  | council/roles/reviewer.md#하지-않는-것 | 유지 |  |
| RULE-088 | 게이트 | council/roles/reviewer.md:25 | `설계 변경은 마일스톤 0단계로 돌아가서 정한다` |  | council/roles/reviewer.md#하지-않는-것 | 유지 |  |
| RULE-089 | 권한 | council/roles/tech-lead.md:10 | `계약 위반·저장소 경계 침범은 blocker` |  | council/roles/tech-lead.md#테크-리드 | 유지 |  |
| RULE-090 | 강제 | rules/git-workflow.md:9 | `git hook이 막는다. 나머지는 에이전트와 사람이 지킨다.` |  | rules/git-workflow.md#git-작업-절차-issuebranch커밋mr | 유지 |  |
| RULE-091 | 게이트 | rules/git-workflow.md:13 | `issue를 만든다. 여러 저장소를 함께 바꾸면` |  | rules/git-workflow.md#1-issue-먼저 | 유지 |  |
| RULE-092 | 지시 | rules/git-workflow.md:14 | `완료 조건 문장 대신 AC ID와 기능 명세 링크를 적는다` |  | rules/git-workflow.md#1-issue-먼저 | 유지 |  |
| RULE-093 | 지시 | rules/git-workflow.md:15 | `` GitLab 그룹 마일스톤(`<slug>`)을 걸고, 기능 원장 issue 링크를 적는다 `` |  | rules/git-workflow.md#1-issue-먼저 | 유지 |  |
| RULE-094 | 승인 | rules/git-workflow.md:16 | `**담당자(Assignee)를 사람으로 지정한다.**` / `에이전트가 만들 때는 멈추고 사용자에게` |  | rules/git-workflow.md#1-issue-먼저 | 유지 |  |
| RULE-095 | 지시 | rules/git-workflow.md:17 | `` 진행 단계(`qa`, `blocked` 등)는 라벨로 두지 않는다 `` / `없는 이름을 issue·MR에 넘기면` |  | rules/git-workflow.md#1-issue-먼저 | 유지 |  |
| RULE-096 | 지시 | rules/git-workflow.md:17 | `v0 기능 목록에 ID를 넣을 때` |  | rules/git-workflow.md#1-issue-먼저 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-097 | 게이트 | rules/git-workflow.md:18 | `branch 생성과 커밋을 하지 않고 막힌 이유를 보고한다` |  | rules/git-workflow.md#1-issue-먼저 | 유지 |  |
| RULE-098 | 지시 | rules/git-workflow.md:22 | `문서에 적힌 branch를 기준으로 삼지 않는다` |  | rules/git-workflow.md#2-기준-branch | 유지 |  |
| RULE-099 | 강제 | rules/git-workflow.md:30 | `` `[git] protected_branches`에는 직접 커밋하지 않는다. `` |  | rules/git-workflow.md#2-기준-branch | 유지 |  |
| RULE-100 | 지시 | rules/git-workflow.md:31 | `그 근거를 MR 설명에 적는다` |  | rules/git-workflow.md#2-기준-branch | 유지 |  |
| RULE-101 | 지시 | rules/git-workflow.md:35 | `` `<작업 유형>/<issue 번호>-<GitLab 계정명>` `` |  | rules/git-workflow.md#3-branch-이름 | 유지 |  |
| RULE-102 | 강제 | rules/git-workflow.md:49 | `모든 커밋은 issue 번호 접두어로 시작한다` |  | rules/git-workflow.md#4-커밋-메시지 | 유지 |  |
| RULE-103 | 지시 | rules/git-workflow.md:55 | `` `refactor`, `test` 중 하나와 한 줄 요약 `` |  | rules/git-workflow.md#4-커밋-메시지 | 유지 |  |
| RULE-104 | 강제 | rules/git-workflow.md:56 | `` 같은지 확인한다. `하네스`(`[git] identity`) `` |  | rules/git-workflow.md#4-커밋-메시지 | 유지 |  |
| RULE-105 | 강제 | rules/git-workflow.md:57 | `보호 데이터가 stage되지 않았는지` |  | rules/git-workflow.md#4-커밋-메시지 | 유지 |  |
| RULE-106 | 지시 | rules/git-workflow.md:61 | `` `Closes #<issue 번호>`를 넣어 merge 시 issue가 닫히게 한다 `` |  | rules/git-workflow.md#5-mr | 유지 |  |
| RULE-107 | 지시 | rules/git-workflow.md:62 | `` merge 후 source branch 삭제(`remove_source_branch`)를 켜고 `` |  | rules/git-workflow.md#5-mr | 유지 |  |
| RULE-108 | 게이트 | rules/git-workflow.md:63 | `QA를 통과할 때까지 Draft로 둔다.` / `푼 뒤 head가 바뀌면 다시 Draft로 돌린다.` |  | rules/git-workflow.md#5-mr | 유지 |  |
| RULE-109 | 지시 | rules/git-workflow.md:64 | `아직 검토할 상태가 아니면 Draft로 올린다` |  | rules/git-workflow.md#5-mr | 유지 |  |
| RULE-110 | 지시 | rules/git-workflow.md:65 | `확인한 것, 확인하지 않은 것을 나눠 적는다` |  | rules/git-workflow.md#5-mr | 유지 |  |
| RULE-111 | 강제 | rules/git-workflow.md:66 | `"영역 산출물: 갱신 필요 / 필요 없음 + 이유"를 적는다` |  | rules/git-workflow.md#5-mr | 유지 |  |
| RULE-112 | 권한 | rules/git-workflow.md:70 | `Draft 해제는 **마스터만** 한다` |  | rules/git-workflow.md#6-누가-무엇을 | 유지 |  |
| RULE-113 | 권한 | rules/git-workflow.md:74 | `기본 branch 직접 push로 병합하지 않는다` |  | rules/git-workflow.md#merge는-사람이 | 유지 |  |
| RULE-114 | 권한 | rules/git-workflow.md:75 | `merge 권한자가 diff와 설명을 보고 GitLab에서 직접 merge한다` |  | rules/git-workflow.md#merge는-사람이 | 유지 |  |
| RULE-115 | 지시 | rules/git-workflow.md:76 | `merge 후 issue 종료와 원격 source branch 삭제를 확인한다` |  | rules/git-workflow.md#merge는-사람이 | 유지 |  |
| RULE-116 | 지시 | rules/git-workflow.md:80 | `Markdown 본문을 셸 인자로 직접 넣지 않는다` |  | rules/git-workflow.md#7-issuemr-본문-입력 | 유지 |  |
| RULE-117 | 지시 | rules/git-workflow.md:87 | `` 제목은 `-f`(문자열 그대로)로 넘긴다 `` |  | rules/git-workflow.md#7-issuemr-본문-입력 | 유지 |  |
| RULE-118 | 지시 | rules/git-workflow.md:89 | `등록 직후 같은 issue·MR을 다시 조회해` |  | rules/git-workflow.md#7-issuemr-본문-입력 | 유지 |  |
| RULE-119 | 강제 | rules/git-workflow.md:93 | `하네스도 첫 커밋은 검사에서 뺀다` / `그 이후 변경은 모두 이 절차를 따른다` |  | rules/git-workflow.md#예외 | 유지 |  |
| RULE-120 | 승인 | council/README.md:3 | `결정은 사용자가 한다.` |  | council/README.md#회의체 | 유지 |  |
| RULE-121 | 승인 | council/README.md:44 | `반론자는 사용자 승인 없이 뺄 수 없다` |  | council/README.md#마스터의-권한 | 유지 |  |
| RULE-122 | 권한 | council/README.md:45 | `blocker·major는 자동으로 쟁점이 된다. 마스터가 뺄 수 없다` |  | council/README.md#마스터의-권한 | 유지 |  |
| RULE-123 | 지시 | council/README.md:47 | `마스터 의견은 합의에 넣지 않는다` |  | council/README.md#마스터의-권한 | 유지 |  |
| RULE-124 | 승인 | council/README.md:50,52,53,54,55 | `회의를 멈추고 사용자에게 묻는 경우` / `반박 라운드가 끝났는데 blocker가 남았을 때` |  | council/README.md#마스터의-권한 | 유지 |  |
| RULE-125 | 지시 | council/README.md:57 | `자기가 만든 것을 자기가 승인하지 않는다` |  | council/README.md#마스터의-권한 | 유지 |  |
| RULE-126 | 게이트 | council/README.md:61 | `승인된 설계·계약 안이면 L1이다` |  | council/README.md#단계-고르기 | 유지 |  |
| RULE-127 | 게이트 | council/README.md:73 | `회의를 열지 않는다. 물어볼 것 목록을` |  | council/README.md#단계-고르기 | 유지 |  |
| RULE-128 | 승인 | council/README.md:74 | `늦어도 merge 다음 날까지 L1 이상으로 사후 검토한다` / `merge는 여전히 사람` |  | council/README.md#단계-고르기 | 유지 |  |
| RULE-129 | 승인 | council/README.md:75 | `사람이 한 번 승인한 뒤 실행한다` |  | council/README.md#단계-고르기 | 유지 |  |
| RULE-130 | 게이트 | council/README.md:94 | `제약 문서 변경, 승인된 설계의 판정 기준·의미 변경` |  | council/README.md#단계-고르기 | 유지 |  |
| RULE-131 | 승인 | council/README.md:106 | `삭제·인프라·외부 산출물이 작업에 들어 있다` |  | council/README.md#판단-신호 | 유지 |  |
| RULE-132 | 권한 | council/README.md:111 | `L1 이하로 낮추지 않는다.` |  | council/README.md#올리기와-낮추기 | 유지 |  |
| RULE-133 | 승인 | council/README.md:112 | `나오면 마스터는 사용자에게 올린다` |  | council/README.md#올리기와-낮추기 | 유지 |  |
| RULE-134 | 지시 | council/README.md:121 | `blocker·major 지적과 우려에 적용한다` |  | council/evidence.md#지적의-근거 | 유지 |  |
| RULE-135 | 지시 | council/README.md:126 | `우려 "없음" + 확인한 범위` |  | council/evidence.md#지적의-근거 | 유지 |  |
| RULE-136 | 게이트 | council/README.md:132 | `` `미확인`은 버리지도 않고 0건으로 세지 않는다 `` |  | council/evidence.md#지적의-근거 | 유지 |  |
| RULE-137 | 권한 | council/README.md:134 | `마스터는 본표 행을 버리지 않는다.` |  | council/evidence.md#지적의-근거 | 유지 |  |
| RULE-138 | 승인 | council/README.md:137 | `사용자가 결론 내기 전까지 결론 안 남이다` |  | council/evidence.md#지적의-근거 | 유지 |  |
| RULE-139 | 승인 | council/README.md:138 | `blocker·major는 마스터가 닫지 않고` / `재지 못하면 사용자에게 올린다` |  | council/evidence.md#지적의-근거 | 유지 |  |
| RULE-140 | 지시 | council/README.md:168 | `` `git archive <merge SHA>`로 풀어 넣음 `` |  | council/isolation.md#절차 | 유지 |  |
| RULE-141 | 게이트 | council/README.md:172 | `경로 인자가 없으면 작업 폴더를 본 것이라 밖으로 본다` / `같은 호출이 기록에 여러 번 남으면` |  | council/isolation.md#절차 | 유지 |  |
| RULE-142 | 게이트 | council/README.md:174 | `끝나는 조건에서 막지는 않는다.` |  | council/isolation.md#절차 | 유지 |  |
| RULE-143 | 승인 | council/README.md:188 | `사용자 설정 파일은 사용자 승인 없이 바꾸지 않는다` |  | council/isolation.md#툴-확인-시험 | 유지 |  |
| RULE-144 | 지시 | council/README.md:163 | `README 전체 사본은 넣지 않는다` |  | council/isolation.md#절차 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-145 | 게이트 | council/README.md:67 | `회의 폴더에는 요약만 커밋한다` |  | council/README.md#단계-고르기 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-146 | 게이트 | council/meeting.md:18 | `무엇을 정하는 회의인지가 없으면 열지 않는다` |  | council/meeting.md#0-소집 | 유지 |  |
| RULE-147 | 지시 | council/meeting.md:20; council/templates/agenda.md:8; skills/council/SKILL.md:16 | `선호하는 답은 넣지 않는다` / `선호하는 답은 쓰지 않는다` |  | council/meeting.md, council/templates/agenda.md, skills/council/SKILL.md | 유지 |  |
| RULE-148 | 권한 | council/meeting.md:28 | `서로의 의견을 보지 않게** 돌린다` / `blocker·major 우려의 근거와 0건 형식은` |  | council/meeting.md#1-독립-의견 | 유지 |  |
| RULE-149 | 게이트 | council/meeting.md:32 | `blocker·major가 없으면 2·3단계를 건너뛰고` |  | council/meeting.md#1-독립-의견 | 유지 |  |
| RULE-150 | 지시 | council/meeting.md:36 | `이견과 blocker·major를 쟁점으로 올린 뒤` |  | council/meeting.md#2-쟁점-추출 | 유지 |  |
| RULE-151 | 권한 | council/meeting.md:44 | `blocker·major는 자동으로 쟁점이 되며 마스터가 뺄 수 없다` |  | council/meeting.md#2-쟁점-추출 | 유지 |  |
| RULE-152 | 지시 | council/meeting.md:50 | `같은 말 반복은 받지 않는다` |  | council/meeting.md#3-반박 | 유지 |  |
| RULE-153 | 승인 | council/meeting.md:58 | `3. 사용자에게 올린다.` |  | council/meeting.md#4-정리 | 유지 |  |
| RULE-154 | 권한 | council/meeting.md:70 | `마스터의 의견은 넘기지 않는다` |  | council/meeting.md#검증-l2 | 유지 |  |
| RULE-155 | 지시 | council/meeting.md:71 | `대안 설계를 길게 쓰지 않는다` |  | council/meeting.md#검증-l2 | 유지 |  |
| RULE-156 | 승인 | council/meeting.md:72 | `둘 다 그대로 사용자에게 올린다` |  | council/meeting.md#검증-l2 | 유지 |  |
| RULE-157 | 승인 | council/meeting.md:73 | `L3 회의로 올릴지 사용자에게 묻는다` |  | council/meeting.md#검증-l2 | 유지 |  |
| RULE-158 | 게이트 | council/meeting.md:93 | `1회 재시도한다. 그래도 안 되면` / `**0건으로 세지 않으며**, 사용자에게 올린다` |  | council/isolation.md#실행-안-됨 | 유지 |  |
| RULE-159 | 지시 | council/meeting.md:92 | `` 원문 파일은 `raw/`로 `` |  | council/meeting.md#기록 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-160 | 지시 | council/models.md:3 | `특정 모델 이름을 쓰지 않는다` |  | council/models.md#모델-등급 | 유지 |  |
| RULE-161 | 권한 | council/models.md:15 | `넘겨받은 명령을 그대로 돌리고 판정하지 않는다` |  | council/models.md#등급 | 유지 |  |
| RULE-162 | 승인 | council/models.md:26 | `파일이 없으면 배치하기 전에 사용자에게 묻는다` |  | council/models.md#사용자-설정 | 유지 |  |
| RULE-163 | 지시 | council/templates/issues.md:13 | `blocker·major는 모두 여기 올린다` |  | council/templates/issues.md#쟁점 | 유지 |  |
| RULE-164 | 지시 | council/templates/opinion.md:6 | `다른 멤버의 의견은 보지 않은 상태에서 쓴다` |  | council/templates/opinion.md#독립-의견-역할 | 유지 |  |
| RULE-165 | 지시 | council/templates/report.md:18 | `마스터 의견은 합의에 포함하지 않는다` |  | council/templates/report.md#결정-질문별 | 유지 |  |
| RULE-166 | 승인 | council/templates/report.md:44 | `사용자가 컨펌하면 마일스톤 1단계(설계)로 간다` |  | council/templates/report.md#착수안 | 유지 |  |
| RULE-167 | 게이트 | council/templates/report.md:59 | `` `실행 안 됨`은 0건으로 세지 않는다 `` |  | council/templates/report.md#참석과-비용 | 유지 |  |
| RULE-168 | 지시 | skills/brief/SKILL.md:28 | `` `[data] protected_globs`에 걸리는 파일)는 열지 않는다 `` |  | skills/brief/SKILL.md#진행 | 유지 |  |
| RULE-169 | 지시 | skills/brief/SKILL.md:38 | `사용자가 말한 요구는 빠짐없이, 뜻을 바꾸지 않고` |  | skills/brief/SKILL.md#쓰는-규칙 | 유지 |  |
| RULE-170 | 지시 | skills/brief/SKILL.md:39 | `그럴듯한 값으로 메우지 않는다` |  | skills/brief/SKILL.md#쓰는-규칙 | 유지 |  |
| RULE-171 | 지시 | skills/brief/SKILL.md:41 | `"사용자가 만들어 온 안"으로 치지 않는다고` |  | skills/brief/SKILL.md#쓰는-규칙 | 유지 |  |
| RULE-172 | 지시 | skills/brief/SKILL.md:43 | `어느 쪽이 맞는지는 정하지 않는다` |  | skills/brief/SKILL.md#쓰는-규칙 | 유지 |  |
| RULE-173 | 지시 | skills/brief/SKILL.md:44 | `그 밖의 해결 방법을 미리 고르지 않는다` |  | skills/brief/SKILL.md#쓰는-규칙 | 유지 |  |
| RULE-174 | 지시 | skills/brief/SKILL.md:46 | `고객 원본 값(제품명, 품번, 실제 결과)을 넣지 않는다` |  | skills/brief/SKILL.md#쓰는-규칙 | 유지 |  |
| RULE-175 | 게이트 | skills/council/SKILL.md:10 | `⚠와 계약 변경은 낮추지 않는다` / `저장소 수만으로 올리지 않는다` |  | skills/council/SKILL.md#검토-단계와-회의-진행-마스터 | 유지 |  |
| RULE-176 | 승인 | skills/council/SKILL.md:11 | `영향 목록을 보여 주고 승인받은 뒤 실행한다` |  | skills/council/SKILL.md#검토-단계와-회의-진행-마스터 | 유지 |  |
| RULE-177 | 지시 | skills/council/SKILL.md:12 | `멤버를 부를 때 모델을 반드시 지정한다` |  | skills/council/SKILL.md#검토-단계와-회의-진행-마스터 | 유지 |  |
| RULE-178 | 지시 | skills/council/SKILL.md:17 | `` 원문은 실행 폴더 `raw/` `` |  | skills/council/SKILL.md#검토-단계와-회의-진행-마스터 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-179 | 승인 | skills/council/SKILL.md:18 | `가치는 사용자 결정으로 올리고` |  | skills/council/SKILL.md#검토-단계와-회의-진행-마스터 | 유지 |  |
| RULE-180 | 승인 | skills/council/SKILL.md:20 | `컨펌 전에는 설계·구현 파일을 바꾸지 않는다` |  | skills/council/SKILL.md#검토-단계와-회의-진행-마스터 | 유지 |  |
| RULE-181 | 승인 | skills/council/SKILL.md:22 | `비용을 크게 넘으면 멈추고 사용자에게 묻는다` |  | skills/council/SKILL.md#검토-단계와-회의-진행-마스터 | 유지 |  |
| RULE-182 | 지시 | skills/ui-mockup/SKILL.md:14 | `이전 버전은 고치지 않는다.` |  | skills/ui-mockup/SKILL.md#원칙 | 유지 |  |
| RULE-183 | 지시 | skills/ui-mockup/SKILL.md:20 | `그대로 쓴다. 과제에 복사하지 않는다.` |  | skills/ui-mockup/SKILL.md#새-시안 | 유지 |  |
| RULE-184 | 지시 | skills/ui-mockup/SKILL.md:24 | `토큰 파일과 다른 값을 넣지 않는다` |  | skills/ui-mockup/SKILL.md#새-시안 | 유지 |  |
| RULE-185 | 강제 | skills/ui-mockup/SKILL.md:37 | `` `shoot.py`가 실패하면 우회하지 말고 `` |  | skills/ui-mockup/SKILL.md#다시-뽑기 | 유지 |  |
| RULE-186 | 승인 | skills/ui-mockup/SKILL.md:41 | `PNG와 PPT를 열어 본 뒤에만 완료로 보고한다` / `확인을 받은 뒤에 마일스톤으로 돌아간다` |  | skills/ui-mockup/SKILL.md#점검 | 유지 |  |
| RULE-187 | 지시 | milestone/templates/design-v0.md:27 | `기능 명세와 저장소 issue는 ID만 가리킨다` |  | milestone/templates/design-v0.md#3-변경-예상-지점 | 유지 |  |
| RULE-188 | 지시 | milestone/templates/repo-issue.md:34 | `값이 있으면 구현자가 저장소 설정 파일에 넣는다` |  | milestone/templates/repo-issue.md#실행 | 유지 |  |
| RULE-189 | 권한 | milestone/templates/repo-issue.md:39 | `push·MR·GitLab 댓글은 하지 않는다(마스터가 한다)` |  | milestone/templates/repo-issue.md#보고 | 유지 |  |
| RULE-190 | 지시 | milestone/templates/milestone-log.md:48 | - | `sha256 (툴 출력 없음)` | - | 삭제: [3.3](F-PL-02.md#33-요약-회의록과-원문-범위-3) |  |
| RULE-191 | 게이트 | milestone/README.md:7 | `정해진 스펙의 테스트 추가)은 마일스톤을 쓰지 않는다` |  | milestone/README.md#마일스톤 | 유지 |  |
| RULE-192 | 권한 | milestone/README.md:21; milestone/templates/feature-ledger.md:5 | `**본문·댓글 모두 마스터**` / `본문과 댓글은 마스터만 쓴다` |  | milestone/README.md, milestone/templates/feature-ledger.md | 유지 |  |
| RULE-193 | 승인 | milestone/README.md:32 | `1단계 끝 승인` |  | milestone/README.md#주체와-권한 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-194 | 권한 | milestone/README.md:33; skills/milestone/SKILL.md:14 | `**issue·댓글·라벨·MR·Draft 해제·push를 혼자 한다**` / `구현자는 로컬 커밋까지, 실행자는 실행과 보고 파일까지만` |  | milestone/README.md#주체와-권한 | 유지 |  |
| RULE-195 | 권한 | milestone/README.md:38 | `GitLab에 닿는 주체를 마스터 하나로` / `**첫 마일스톤 3단계 전에**` |  | milestone/README.md#주체와-권한 | 유지 |  |
| RULE-196 | 지시 | milestone/README.md:40; skills/milestone/SKILL.md:14 | `원장 댓글에 올리기 전에 **마스터가 보고 파일을 읽고**` / `하네스는 GitLab 댓글을 검사하지 않는다` | `원장 댓글에 올리기 전에 **마스터가 원문을 읽고**` | milestone/README.md#주체와-권한 | 유지 | 같음 (4단계 r1) |
| RULE-197 | 지시 | milestone/README.md:40 | `회의 폴더에는 요약만 커밋한다` |  | milestone/README.md#주체와-권한 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-198 | 승인 | milestone/README.md:46 | `검토 결과 + 착수안` |  | milestone/README.md#단계-한눈에 | 유지 |  |
| RULE-199 | 게이트 | milestone/README.md:47 | `1단계 끝 승인` / `요약 회의록 커밋` |  | milestone/README.md#단계-한눈에 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-200 | 승인 | milestone/README.md:48,226; skills/milestone/SKILL.md:52; milestone/templates/feature-ledger.md:29; milestone/templates/milestone-log.md:58,65; milestone/templates/adr.md:9; README.md:25,45 | `요약 항목별 대조 표` |  | milestone/stages/2-ledger.md#2-원장-작성 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-201 | 승인 | milestone/README.md:51,53 | `보고만 (면제는 예외)` |  | milestone/README.md#단계-한눈에 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-202 | 게이트 | milestone/README.md:53 | `충족 → 마스터가 Draft 해제` | `[Draft 게이트](#draft-게이트) 충족 → 마스터가 Draft 해제` | milestone/README.md#단계-한눈에 | 유지 | 같음 (4단계 r1) |
| RULE-203 | 승인 | milestone/README.md:55 | `원문 삭제 확인` |  | milestone/README.md#단계-한눈에 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-204 | 권한 | milestone/README.md:54,330; skills/milestone/SKILL.md:79 | `원장에 적힌 순서대로 GitLab에서 merge한다` / `에이전트는 merge하지 않는다` / `첫 마일스톤은 diff 전체를` | `원장 순서대로 merge` | milestone/stages/8-9-close.md#8-merge | 유지 | 같음 (4단계 r2) |
| RULE-205 | 게이트 | milestone/README.md:57 | `QA는 **merge 전에** 한다.` |  | milestone/README.md#단계-한눈에 | 유지 |  |
| RULE-206 | 승인 | milestone/README.md:58; skills/milestone/SKILL.md:10 | - | `단계가 끝날 때마다 사용자에게` | - | 삭제: [3.6](F-PL-02.md#36-승인-지점-범위-6-adr-007) |  |
| RULE-207 | 지시 | skills/milestone/SKILL.md:10 | `원장 1개·저장소 issue 직렬로 돌린다` | `원장 1개·저장소 issue 직렬로 돌리고` | milestone/stages/3-5-build.md#3-구현 | 유지 | 같음 (4단계 r1) |
| RULE-208 | 게이트 | milestone/README.md:59 | `구현자 보고는 실행자·리뷰어·QA가 다시 확인한다` |  | milestone/README.md#단계-한눈에 | 유지 |  |
| RULE-209 | 지시 | milestone/README.md:69 | `영역 v0에서 한 번 정하고 바꾸지 않는다` |  | milestone/README.md#id-규칙 | 유지 |  |
| RULE-210 | 지시 | milestone/README.md:71; milestone/templates/feature-ledger.md:6; milestone/templates/repo-issue.md:6 | `AC ID와 링크만 적고 문장을 복사하지 않는다` / `AC가 바뀌면 기능 명세만 고친다` |  | milestone/README.md#id-규칙 | 유지 |  |
| RULE-211 | 승인 | milestone/README.md:80 | `④ 사용자가 컨펌한다 → 1단계` |  | milestone/stages/0-intake.md#0-안건-검토-확정 | 유지 |  |
| RULE-212 | 게이트 | milestone/README.md:83; skills/milestone/SKILL.md:25 | `저장소가 여러 개라는 이유만으로 L3로 올리지 않는다` |  | milestone/stages/0-intake.md#0-안건-검토-확정 | 유지 |  |
| RULE-213 | 승인 | milestone/README.md:86; skills/milestone/SKILL.md:28 | `컨펌 전에는 설계·구현 파일을` / `사용자가 고치면 고친 대로 진행한다` |  | milestone/stages/0-intake.md#0-안건-검토-확정 | 유지 |  |
| RULE-214 | 지시 | milestone/README.md:87; skills/milestone/SKILL.md:29 | `` 기록 0절에 돌리는 `project` 커밋 SHA를 적는다 `` |  | milestone/stages/0-intake.md#0-안건-검토-확정 | 유지 |  |
| RULE-215 | 지시 | milestone/README.md:109 | `설계에 넣지 않는다. 처음 보는 사람용 설명은` |  | milestone/stages/1-design.md#세-층과-멈추는-선 | 유지 |  |
| RULE-216 | 승인 | milestone/README.md:132; skills/milestone/SKILL.md:34 | `깊이는 착수안에 적고 사용자가 컨펌한다` |  | milestone/stages/1-design.md#깊이 | 유지 |  |
| RULE-217 | 게이트 | milestone/README.md:138 | `잴 수 없는 AC는 blocker다.` |  | milestone/stages/1-design.md#완료-조건과-qa-시나리오 | 유지 |  |
| RULE-218 | 지시 | milestone/README.md:143; skills/milestone/SKILL.md:37 | `설계에 없는 것을 조용히 채우지 않는다` |  | milestone/stages/1-design.md#빈칸-규칙 | 유지 |  |
| RULE-219 | 승인 | milestone/README.md:145 | `` `설계 미정`으로 표시하고 사용자에게 묻는다 `` |  | milestone/stages/1-design.md#빈칸-규칙 | 유지 |  |
| RULE-220 | 권한 | milestone/README.md:153 | `구현자는 설계 문서를 고치지 않는다` |  | milestone/stages/1-design.md#설계-반영 | 유지 |  |
| RULE-221 | 게이트 | milestone/README.md:155; skills/milestone/SKILL.md:29 | `squash·rebase 없이 merge commit으로 merge한다` |  | milestone/stages/1-design.md#설계-반영 | 유지 |  |
| RULE-222 | 게이트 | milestone/README.md:158 | `1단계 끝 승인` / `AC 표가 없으므로 Draft 게이트는 적용하지 않는다` |  | milestone/stages/1-design.md#설계-반영 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-223 | 지시 | milestone/README.md:159 | `회의 폴더에는 요약만 커밋한다` |  | milestone/stages/1-design.md#설계-반영 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-224 | 지시 | milestone/README.md:164,170; skills/milestone/SKILL.md:40 | `세 역할이 모두 필요하면 사용자에게 묻는다` / `반론자를 빼려면 사용자 승인` |  | milestone/stages/1-design.md#작성자와-리뷰어 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-225 | 게이트 | milestone/README.md:166 | `minor는 고치지 않아도 끝난다.` |  | milestone/stages/1-design.md#작성자와-리뷰어 | 유지 |  |
| RULE-226 | 권한 | milestone/README.md:169; skills/milestone/SKILL.md:40 | `원칙 9절대로 비교해 권고하고` / `blocker·major는 마스터가 뺄 수 없다` |  | milestone/stages/1-design.md#작성자와-리뷰어 | 유지 |  |
| RULE-227 | 지시 | milestone/README.md:195 | `새 버전은 이전 폴더를 복사해 만들고 이전 버전은 고치지 않는다` |  | milestone/stages/1-design.md#화면-설계 | 유지 |  |
| RULE-228 | 승인 | milestone/README.md:200; skills/milestone/SKILL.md:39 | `마스터는 기존 시안 연결을 사용자에게 요청한다` |  | milestone/stages/1-design.md#화면-설계 | 유지 |  |
| RULE-229 | 승인 | milestone/README.md:202 | `버전 폴더로 옮길지 사용자에게 묻는다` |  | milestone/stages/1-design.md#화면-설계 | 유지 |  |
| RULE-230 | 지시 | milestone/README.md:205 | `연결한 버전 폴더는 고치지 않는다` |  | milestone/stages/1-design.md#화면-설계 | 유지 |  |
| RULE-231 | 승인 | milestone/README.md:207 | `시안 PNG·PPT를 사용자에게 보여 주고 확인받는다` |  | milestone/stages/1-design.md#화면-설계 | 유지 |  |
| RULE-232 | 지시 | milestone/README.md:221; skills/milestone/SKILL.md:47 | `issue 본문만 읽고 작업할 수 있게 쓴다.` |  | milestone/stages/2-ledger.md#2-원장-작성 | 유지 |  |
| RULE-233 | 지시 | milestone/README.md:222 | `저장소 issue마다 **구현 에이전트를 배정**한다` |  | milestone/stages/2-ledger.md#2-원장-작성 | 유지 |  |
| RULE-234 | 게이트 | milestone/README.md:223; skills/milestone/SKILL.md:49; milestone/templates/repo-issue.md:33 | `4단계 전에 마스터가 명령을 확정해` |  | milestone/stages/2-ledger.md#2-원장-작성 | 유지 |  |
| RULE-235 | 지시 | milestone/README.md:225; skills/milestone/SKILL.md:51 | `그다음 계약을 만드는 쪽이다` |  | milestone/stages/2-ledger.md#2-원장-작성 | 유지 |  |
| RULE-236 | 게이트 | milestone/README.md:228 | `에이전트가 배정됐고, 계약이 확정됐고, merge 순서가 적혀 있다` |  | milestone/stages/2-ledger.md#2-원장-작성 | 유지 |  |
| RULE-237 | 지시 | milestone/README.md:237 | `**상수에는 합성 값만 쓴다.**` / `하네스는 확장자만 보므로 이것은 지시문이며` |  | milestone/stages/3-5-build.md#3-구현 | 유지 |  |
| RULE-238 | 강제 | milestone/README.md:241 | `하네스가 막으면 우회하지 않는다.` |  | milestone/stages/3-5-build.md#3-구현 | 유지 |  |
| RULE-239 | 게이트 | milestone/README.md:263; skills/milestone/SKILL.md:58 | `` 실행자는 거기서 `verify`를 다시 돌려 `` |  | milestone/stages/3-5-build.md#4-검수 | 유지 |  |
| RULE-240 | 권한 | milestone/README.md:264; skills/milestone/SKILL.md:58 | `리뷰어는 새 컨텍스트에서 **코드만** 본다` |  | milestone/stages/3-5-build.md#4-검수 | 유지 |  |
| RULE-241 | 지시 | milestone/README.md:266 | `이미 실패로 나온 것을 다시 지적하지 않는다` |  | milestone/stages/3-5-build.md#4-검수 | 유지 |  |
| RULE-242 | 게이트 | milestone/README.md:268 | `` `설계 이의`가 나오면 0단계로 돌아간다 `` |  | milestone/stages/3-5-build.md#4-검수 | 유지 |  |
| RULE-243 | 게이트 | milestone/README.md:270; skills/milestone/SKILL.md:59 | `요약 회의록 커밋` |  | milestone/stages/3-5-build.md#4-검수 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-244 | 권한 | milestone/README.md:274; skills/milestone/SKILL.md:60 | `마스터가 branch를 push하고 저장소별로` |  | milestone/stages/3-5-build.md#5-mr | 유지 |  |
| RULE-245 | 강제 | milestone/README.md:276 | `` 설명 첫머리에 `영역 산출물:` 줄을 둔다. `CI` `` |  | milestone/stages/3-5-build.md#5-mr | 유지 |  |
| RULE-246 | 강제 | milestone/README.md:277 | `` `harness/checks/mr_body.py --file`을 돌린다 `` |  | milestone/stages/3-5-build.md#5-mr | 유지 |  |
| RULE-247 | 게이트 | milestone/README.md:279 | `QA를 통과할 때까지 Draft로 둔다.` |  | milestone/stages/3-5-build.md#5-mr | 유지 |  |
| RULE-248 | 권한 | milestone/README.md:288 | `코드를 읽어서 판정하지 않는다` |  | milestone/stages/6-7-verify.md#6-구동검증 | 유지 |  |
| RULE-249 | 권한 | milestone/README.md:296; skills/milestone/SKILL.md:65 | `코드와 구현 의도 설명은 넣지 않는다.` |  | milestone/stages/6-7-verify.md#7-qa | 유지 |  |
| RULE-250 | 게이트 | milestone/README.md:297; skills/milestone/SKILL.md:65 | `Draft 게이트를 통과하지 않고 사용자에게 올린다` |  | milestone/stages/6-7-verify.md#7-qa | 유지 |  |
| RULE-251 | 게이트 | milestone/README.md:299 | `같은 방법이 "있는 경우"(알려진 양성)를 잡는다는` / `양성을 만들 때 저장소 파일은 고치지 않는다` |  | milestone/stages/6-7-verify.md#7-qa | 유지 |  |
| RULE-252 | 게이트 | milestone/README.md:303,305; skills/milestone/SKILL.md:66 | `세 조건이 모두 맞을 때 **마스터가**` / `원장의 AC 판정 표의 모든 행이 "통과"이고` |  | milestone/stages/6-7-verify.md#draft-게이트 | 유지 |  |
| RULE-253 | 게이트 | milestone/README.md:306; milestone/templates/feature-ledger.md:41; skills/milestone/SKILL.md:66 | `blocker·major는 면제할 수 없다` / `면제는 대화에서 받은 날짜·문구를` |  | milestone/stages/6-7-verify.md#draft-게이트 | 유지 |  |
| RULE-254 | 게이트 | milestone/README.md:307; milestone/templates/feature-ledger.md:47; skills/milestone/SKILL.md:66 | `Draft를 푼 뒤 head가 바뀌면 마스터가 다시 Draft로 돌린다.` / `4단계는 바뀐 부분만, 6·7단계는 전체를 다시 한다.` |  | milestone/stages/6-7-verify.md#draft-게이트 | 유지 |  |
| RULE-255 | 승인 | milestone/README.md:316 | `` `설계 미정`으로 사용자에게 묻고 `` |  | milestone/stages/6-7-verify.md#결함이-나왔을-때 | 유지 |  |
| RULE-256 | 승인 | milestone/README.md:318 | `완료 조건 자체를 고쳐야 하면 사용자 컨펌` |  | milestone/stages/6-7-verify.md#결함이-나왔을-때 | 유지 |  |
| RULE-257 | 승인 | milestone/README.md:319 | `이번 원장은 막지 않는다. blocker면 사용자에게 올린다` |  | milestone/stages/6-7-verify.md#결함이-나왔을-때 | 유지 |  |
| RULE-258 | 게이트 | milestone/README.md:321; skills/milestone/SKILL.md:72 | `증거가 없으면 구현 결함으로 본다` / `"QA 쪽 오류"가 두 번째면 사용자에게 올린다` |  | milestone/stages/6-7-verify.md#결함이-나왔을-때 | 유지 |  |
| RULE-259 | 지시 | milestone/README.md:323 | `구현 결함은 새 bugfix issue를 만들지 않는다` |  | milestone/stages/6-7-verify.md#결함이-나왔을-때 | 유지 |  |
| RULE-260 | 상한 | milestone/README.md:325; skills/milestone/SKILL.md:74; milestone/templates/feature-ledger.md:51 | `QA 반려가 2회를 넘으면 3단계로 돌려보내지 않고` |  | milestone/stages/6-7-verify.md#결함이-나왔을-때 | 유지 |  |
| RULE-261 | 승인 | milestone/README.md:326; skills/milestone/SKILL.md:75 | `사용자가 허락하면 follow-up issue` / `blocker·major는 넘기지 않는다.` |  | milestone/stages/6-7-verify.md#결함이-나왔을-때 | 유지 |  |
| RULE-262 | 지시 | milestone/README.md:332; skills/milestone/SKILL.md:79 | `source branch가 지워졌는지 확인한다` |  | milestone/stages/8-9-close.md#8-merge | 유지 |  |
| RULE-263 | 지시 | milestone/README.md:333; milestone/templates/handoff.md:6; skills/milestone/SKILL.md:80 | `안 바뀌었으면 손대지 않는다.` / `흐름도를 바꿨을 때만 그 부분을 고친다` |  | milestone/stages/8-9-close.md#8-merge | 유지 |  |
| RULE-264 | 승인 | milestone/README.md:335 | `다음 마일스톤으로 옮길지 사용자에게 묻는다` / `두 번째 문서 MR(산출물·인수인계서·회고)이 merge된 뒤 닫는다` |  | milestone/stages/8-9-close.md#8-merge | 유지 |  |
| RULE-265 | 지시 | milestone/README.md:339 | `merge마다 그 하나를 고쳐 쓴다` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-266 | 지시 | milestone/README.md:342; milestone/templates/area-deliverables.md:7 | `계획·진행 중인 것은 적지 않는다.` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-267 | 지시 | milestone/README.md:345; milestone/templates/area-deliverables.md:14 | `비밀값·토큰·접속 정보·보호 데이터의 값과 고객 원본 값` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-268 | 지시 | milestone/README.md:346; milestone/templates/area-deliverables.md:9,10; skills/milestone/SKILL.md:81 | `제출용으로 내보낸 파일(PDF, 문서 형식)은 저장소에 두지 않는다` / `바뀐 절만 제자리에서 고치고, 삭제된 기능은 지운다` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-269 | 지시 | milestone/README.md:347 | `마일스톤 밖 merge(L0, bugfix, follow-up)면` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-270 | 지시 | milestone/README.md:348 | `` 열린 `deliverables` issue를 착수안 범위에 넣고 `` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-271 | 지시 | milestone/README.md:349; milestone/templates/area-deliverables.md:12 | `"산출물 갱신함 / 안 함 + 이유"를` / `리뷰어는 "안 함"의 이유도 diff와 대조해 본다` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-272 | 지시 | milestone/README.md:350 | `영역의 첫 merge 때 전체를 쓴다` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-273 | 지시 | milestone/README.md:351 | `다른 컨텍스트의 반론자 1명을` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-274 | 게이트 | milestone/README.md:352 | `그 merge로 마일스톤을 닫는다` |  | milestone/stages/8-9-close.md#영역-산출물 | 유지 |  |
| RULE-275 | 승인 | skills/milestone/SKILL.md:83 | `조건이 찬 항목은 사용자가 묻기 전에 꺼낸다` / `승격 후보를 사용자에게 고르게 한다` |  | milestone/stages/8-9-close.md#9-회고 | 유지 |  |
| RULE-276 | 승인 | (새) | `요약별 원문 blocker·major 지적 수 / 결정 표 행 수` |  | council/minutes.md#원문-삭제 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-277 | 권한 | milestone/README.md:375 | `리뷰어를 만족시키려고 맥락을 덧붙이지 않는다` / `blocker·major는 **사용자만**, minor는 마스터` |  | milestone/review.md#응답 | 유지 |  |
| RULE-278 | 승인 | milestone/README.md:376 | `리뷰어 밖의 지식이 필요한 이유 한 줄` |  | milestone/review.md#응답 | 유지 |  |
| RULE-279 | 권한 | milestone/README.md:379 | `자기 blocker·major의 반박·넘김을 확정하지 않는다` |  | milestone/review.md#응답 | 유지 |  |
| RULE-280 | 게이트 | milestone/README.md:380 | `넘김에 답이 없는 동안 그 단계는 끝나지 않는다.` |  | milestone/review.md#응답 | 유지 |  |
| RULE-281 | 승인 | milestone/README.md:381 | `마스터가 결론을 대신 내지 않는다` |  | milestone/review.md#응답 | 유지 |  |
| RULE-282 | 승인 | milestone/README.md:387 | `리뷰어의 답과 마스터 표시가 엇갈리면 리뷰어 답을 따르고` / `blocker·major는 사용자가 "같음"을 확인해야 한다` |  | milestone/review.md#재확인 | 유지 |  |
| RULE-283 | 상한 | milestone/README.md:388 | `churn이면 상한 전이라도 사용자에게 올린다` |  | milestone/review.md#재확인 | 유지 |  |
| RULE-284 | 상한 | milestone/README.md:394,395 | `0단계 착수안 컨펌 판본(기록 0절의 컨펌 날짜·문구)` |  | milestone/review.md#상한 | 유지 |  |
| RULE-285 | 상한 | milestone/README.md:398 | `리뷰 대상 문서를 고치는 커밋은 기준을 바꾸지 않는다` |  | milestone/review.md#상한 | 유지 |  |
| RULE-286 | 상한 | milestone/README.md:399 | `minor만 고친 회차, 반박·넘김만 있는 회차는 세지 않는다` |  | milestone/review.md#상한 | 유지 |  |
| RULE-287 | 상한 | milestone/README.md:400 | `고칠 때마다 새 컨텍스트로 재확인 1회` / `상한 수치(수정 2회)는 바꾸지 않는다` |  | milestone/review.md#상한 | 유지 |  |
| RULE-288 | 게이트 | milestone/README.md:405 | `**깨끗한 라운드 1회면 끝**이다` / `minor는 깨끗한 라운드를 막지 않는다` |  | milestone/review.md#깨끗한-라운드와-단계-판정 | 유지 |  |
| RULE-289 | 게이트 | milestone/README.md:408,420 | `요약 회의록 커밋` |  | milestone/review.md#깨끗한-라운드와-단계-판정 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-290 | 승인 | milestone/README.md:409 | `` 상한을 넘음, churn, 재시도 뒤에도 `실행 안 됨` `` / `마스터가 사용자에게 올린다` |  | milestone/review.md#깨끗한-라운드와-단계-판정 | 유지 |  |
| RULE-291 | 승인 | milestone/README.md:411 | `` `사용자에게`로 적고 대기 지적을 함께 올린다 `` |  | milestone/review.md#깨끗한-라운드와-단계-판정 | 유지 |  |
| RULE-292 | 지시 | milestone/README.md:433 | `회의 폴더에는 요약만 커밋한다` |  | council/minutes.md#요약-회의록 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-293 | 지시 | milestone/README.md:441 | `보호 값·비밀값·개인 정보가 없는지 본다` |  | council/minutes.md#요약-회의록 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-294 | 지시 | milestone/README.md:442 | - | `원문의 sha256은 툴이 남긴 출력 원문` | - | 삭제: [3.3](F-PL-02.md#33-요약-회의록과-원문-범위-3) |  |
| RULE-295 | 게이트 | milestone/README.md:444 | `요약 회의록 커밋` / `4~7단계는 원장에 증거 댓글 1개 이상이 있어야 끝난다` |  | council/minutes.md#요약-회의록 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |
| RULE-296 | 상한 | milestone/README.md:449 | `리뷰 blocker·major 수정 2회` / `QA 반려 2회. 넘으면 사용자에게 올린다` |  | milestone/README.md#회차-멈춤-이어받기 | 유지 |  |
| RULE-297 | 승인 | milestone/README.md:452; skills/milestone/SKILL.md:20 | `키는 사람 확인을 건너뛰는 승인이 아니다` / `사람 확인 지점은 건너뛰지 않는다` |  | milestone/README.md#회차-멈춤-이어받기 | 유지 |  |
| RULE-298 | 승인 | milestone/README.md:464 | - | `사람 승인을 0단계 + 1단계 끝(2단계 요약 포함) + merge + 예외로 줄일지` | - | 삭제: [3.6](F-PL-02.md#36-승인-지점-범위-6-adr-007) |  |
| RULE-299 | 지시 | skills/milestone/SKILL.md:16 | `하위 에이전트를 부를 때 모델을 **반드시 지정**한다` |  | milestone/README.md#주체와-권한 | 유지 |  |
| RULE-300 | 권한 | council/README.md:46 | `회의 폴더에는 마스터가 쓴 요약 회의록을 남긴다` |  | council/README.md#마스터의-권한 | 개정: [ADR-007](../../adr/ADR-007-project-plugin-rule-split-and-approval.md) |  |

## 제외

규칙이 아닌 후보 줄. 완전성 검사에서 이 표에 있으면 빠진 줄이 아니다.

| 파일:줄 | 이유 |
| --- | --- |
| AGENTS.md:38 | 폴더 구성 표(설명) |
| README.md:13,21,65,66,70,98 | 안내·비교 표(설명) |
| README.md:38,68 | 요약(원본은 roles/challenger.md, council 단계 고르기) |
| README.md:43,48,50,51,52 | 흐름도(요약, 원본은 milestone 단계 한눈에) |
| agents/council-isolated.md:1,2,3,6 | frontmatter·설명(본문 규칙의 요약) |
| agents/council-member.md:1,2,3,5 | frontmatter·설명 |
| agents/implementer.md:1,2,3,5,9,20,28,40,49 | frontmatter·제목 |
| agents/implementer.md:13,14,15,16 | 입력 목록(설명) |
| agents/runner.md:1,2,3,5,9,21,30,37 | frontmatter·제목 |
| agents/runner.md:13,14,15,16,17 | 입력 목록(설명) |
| agents/runner.md:27 | 실행 방법 안내 |
| agents/runner.md:41,42,43,44,45,46,47,48,49,50 | 보고 양식 표 |
| council/roles/ai-modeler.md:1,3,5,6,7,8,9 | 제목·등급·표 머리·책임·입력·체크리스트 |
| council/roles/ai-modeler.md:13 | 판단 기준·경계 설명 |
| council/roles/backend.md:1,3,4,6,7,8,9,10 | 제목·등급·표 머리·책임·입력·체크리스트 |
| council/roles/challenger.md:1,3,6,7,8,10,14,15,23,24,26 | 제목·등급·표 머리·책임·체크리스트·표 양식 |
| council/roles/data-analyst.md:1,3,7,8,9,10,11,15,16,17,19,25 | 제목·등급·표 머리·책임·입력·체크리스트·표 양식 |
| council/roles/data-analyst.md:21,22,23 | 역할 경계 설명 |
| council/roles/data-domain.md:1,3,5,7,8,9,10,11,15,16,17,21,27 | 제목·등급·틀 설명·표 머리·책임·입력·체크리스트·표 양식 |
| council/roles/data-domain.md:19,23,24,25 | 역할 경계·흐름 설명 |
| council/roles/domain-expert.md:1,3,5,7,8,9,10,11,15,16,17,18,19,25 | 제목·등급·틀 설명·표 머리·책임·입력·체크리스트·표 양식 |
| council/roles/domain-expert.md:21,23 | 역할 경계·흐름 설명 |
| council/roles/frontend.md:1,3,4,6,7,8,9,10 | 제목·등급·표 머리·책임·입력·체크리스트 |
| council/roles/infra.md:1,3,5,6,7,8,9 | 제목·등급·표 머리·책임·입력·체크리스트 |
| council/roles/infra.md:13 | 쓰임 설명 |
| council/roles/planner.md:1,3,5,6,7,8,9,13 | 제목·등급·표 머리·책임·입력·체크리스트 |
| council/roles/planner.md:16,17 | 역할 경계 설명 |
| council/roles/qa.md:1,3,5,6,7,9,15,17,18 | 제목·등급·표 머리·책임·체크리스트 |
| council/roles/qa.md:13,19 | 역할 경계·쓰임 설명 |
| council/roles/reviewer.md:1,3,7,8,9,10,11,15,16,20 | 제목·등급·표 머리·책임·입력·체크리스트·표 양식 |
| council/roles/reviewer.md:5 | 상태 메모 |
| council/roles/tech-lead.md:1,3,5,6,7,8,9 | 제목·등급·표 머리·책임·입력·체크리스트 |
| rules/git-workflow.md:1,11,20,33,47,59,68,72,78,91 | 제목 |
| rules/git-workflow.md:3 | 머리말(설명) |
| rules/git-workflow.md:5,6,7,24,25,26,27,28,51,52,53,82,83,84,85 | 코드 블록(예시) |
| rules/git-workflow.md:37,38,39,40,41,42,43,45 | branch 유형 표·설명 |
| council/README.md:31 | 역할 정의 방식 설명 |
| council/README.md:88,91 | 고르는 순서 그림(위 표의 요약) |
| milestone/templates/milestone-log.md:3,21,25,38,43,53,60,95,97,118,129,149 | 기록 양식 칸 |
| milestone/templates/milestone-log.md:106,108 | 측정 절 설명·칸(3.6·3.8에 맞춰 문구만 갱신) |
| milestone/templates/area-deliverables.md:5 | 출처 안내(글자 참조, AC8 대상) |
| milestone/templates/area-deliverables.md:18,38,40,47 | 양식 칸·안내 |
| milestone/templates/design-spec.md:23 | 양식 안내 |
| milestone/templates/feature-ledger.md:26,28,55 | 양식 칸 |
| milestone/templates/feature-ledger.md:43 | 제목 |
| milestone/templates/handoff.md:10,34 | 양식 안내 |
| council/templates/issues.md:26 | 양식 안내 |
| council/templates/opinion.md:10 | 표 양식 |
| council/templates/report.md:33 | 양식 칸 |
| skills/brief/SKILL.md:3 | frontmatter 설명 |
| skills/brief/SKILL.md:12 | 표 머리 |
| skills/brief/SKILL.md:22,45 | 작업 방법·문체 안내 |
| skills/council/SKILL.md:3 | frontmatter 설명 |
| skills/ui-mockup/SKILL.md:3 | frontmatter 설명 |
| skills/milestone/SKILL.md:3 | frontmatter 설명(단계 요약) |
| skills/milestone/SKILL.md:62,77 | 제목 |
| milestone/README.md:3 | 머리말(설명) |
| milestone/README.md:24 | 이름 규칙(컨펌일은 날짜 기준값) |
| milestone/README.md:44,301,328,390 | 표 머리·제목 |
| milestone/README.md:130 | 깊이 표(정의) |
| milestone/README.md:182 | 설명 |
| milestone/README.md:417,419,423 | 흐름도(위 문장의 그림) |
| milestone/README.md:450 | 이어서 키 정의 |
| milestone/README.md:465,466,468,469 | 승격 대기 항목(규칙 아님, backlog.md로 옮김) |


## 구현 판본 메모 (3단계 구현자, project#25 r2)

- 새 위치: 핵심어 첫 줄이 있는 파일과 그 위 가장 가까운 제목의 앵커(GitLab 규칙). 파일이 여럿인 행(RULE-014 `agents/*.md`, RULE-028, RULE-147, RULE-192)은 나열한 파일을 이어 붙인 본문에서 핵심어를 찾았다. RULE-028은 파일마다 따로 찾아도 있다. RULE-147·RULE-192는 핵심어마다 그 핵심어의 원래 파일에만 있다(`넣지 않는다`는 meeting.md·SKILL, `쓰지 않는다`는 agenda.md / `**본문·댓글 모두 마스터**`는 README, `본문과 댓글은 마스터만 쓴다`는 feature-ledger.md).
- 다듬은 행(옛 핵심어 칸이 찬 행): RULE-196(원문 → 보고 파일, 구현자·실행자 보고를 가리키는 말), RULE-202(링크 대상이 단계 파일로 옮겨 링크 부분을 핵심어에서 뺌), RULE-207(문장 끝 `돌리고` → `돌린다`, 뒤 절이 RULE-206 삭제로 없어짐). 다듬음 확인 칸은 4단계 리뷰어가 채운다.
- 새 위치를 처음 목록에서 바꾼 행: RULE-200(2단계 파일 하나로), RULE-204(8-9-close 하나로), RULE-207(3-5-build), RULE-234(2-ledger 하나로), RULE-276(council/minutes.md 하나로, 8-9-close는 링크만).
- r2(리뷰 r1 반영): RULE-158 새 위치를 council/isolation.md `실행 안 됨` 절로(문장 그대로 옮김, meeting.md에는 링크만). RULE-204는 괄호 반복을 지우고 핵심어를 새 문장에서 다시 뽑음(다듬은 행). RULE-224는 1-design 문장을 마스터 결정대로 바꿔 핵심어를 다시 뽑음. RULE-300은 리뷰 r1 #10(a)로 더한 개정 행이다(옛 문장 "회의록은 멤버 출력 원문을 그대로 저장한다. 마스터는 진행 메모만 쓴다", ID는 마스터가 문서 저장소 목록에서 정한다).
- 다듬은 행(r2 추가): RULE-204(`원장 순서대로 merge` → `원장에 적힌 순서대로 GitLab에서 merge한다`, 같은 문장의 괄호 반복을 지움).
- 검사 도구: `.runs/plugin-diet/tools/impl/check.py`(핵심어·SKILL 0건·삭제 0건), `links.py`(AC8), `sizes.py`(AC1~AC4).
