# project Plugin 프로그램 설계서

- 기준: 2026-11-21, project@a86f80a (!31, !32, !33, !34. 쌓인 MR의 판정 head), 2026-11-24, project@806f382 (!35), project@69e388a (!36), project@8c03bb7 (!37), 2026-11-29, project@029aa8a (!39, !41, !42, !43. 쌓인 맨 위 판정 head), project@39e1eb8 (!40), 2026-12-01, project@2dc8a3d (!45, !46, !47, !48. 쌓인 맨 위 판정 head 2dc8a3d8c33e8ce8142dd55c65c29313068198c4), 2026-12-02, project@29059d4 (!49, !50. 쌓인 맨 위 판정 head 29059d4f1bf02e2fc3ee41b9d0ee95edb06dc94a), 2026-12-07, project@301dde2 (!51. 판정 head 301dde28fcdfa9e7143c3cf5c7cb96ef8740323f)

## 1. 기능 목록

기능 목록의 원본은 [project Plugin 설계](../README.md) 2절이다(기능 ID와 입출력, 명세 링크). 기능별 사용자 동작은 [매뉴얼](manual.md) 1절, merge 기록은 아래 변경 이력이다.

## 2. 내부 구조

스킬과 에이전트 파일은 얇다. 절차의 원본은 `milestone/`·`council/` 문서이고, 스킬과 에이전트는 그 절을 가리킨다. 실행 코드는 하네스, MR 본문 검사(CI), 검사 스크립트 일곱(손으로: `ac_ids.py`, `draft_gate.py`, `bundle.py`, `trace.py`, `stage_read.py`, `fixed_tag.sh`, `scenario_ctrl.py`), 시안 도구, 화면 QA 도구(`tools/screen-qa/`)다. `_config`로 과제 설정을 읽는 것은 hook 검사, Draft 게이트, 격리 묶음 만들기(`bundle.py`), 시안 도구의 `size_check.py`다(`_config`의 설정 찾기 함수는 git을 돌릴 기준 폴더를 선택 인자로 받는다. 없으면 지금 작업 폴더라 기존 동작 그대로다. 설정이 없거나 못 읽으면 찾아본 경로를 넣은 오류를 낸다: `config_candidates`·`missing_message`·`read_error`). 화면 QA 도구는 `screen_qa.py`가 하위 명령 셋(`first-screen`·`combos`·`observe`)을 맡고, 시나리오 표 읽기는 `scenario.py`, 조합 고르기는 `combinations.py`에 나뉜다. `fixed_tag.sh`는 과제 설정 `[plugin] fixed_tag`를 직접 읽는다. `trace.py`는 `ac_ids.py`와 `draft_gate.py`의 함수를 불러 쓴다. `scenario_ctrl.py`는 표 읽기와 입력 글자 읽기를 `ac_ids.py`에서 가져온다. 보호 데이터 규칙(`[data]` 읽기, 경로 맞추기)은 `pre_commit.py` 한 곳에 있고, `bundle.py --asset`이 이미지 자산 원본 경로를 같은 함수로 맞춘다. 시안 도구에서는 `shoot.py`가 `shrink.py`를 불러 PNG를 줄이고, `build-deck.js`가 PPT를 쓴 뒤 `size_check.py`를 돌린다. `draft_gate.py`는 원장 본문의 칸 값 목록을 원장 템플릿 머리 주석의 스키마 블록에서 읽는다(`trace.py`가 부를 때도 같다). `stage_read.py`는 표 읽기를 `ac_ids.py`에서, 역할 컨텍스트 상한을 `bundle.py`의 `RULE_LIMIT`에서 가져온다. 초기 셋팅 도구 `tools/init/`는 모듈 여섯이다. `init.py`(시작 조건·흐름·견본 파일 만들기)가 `hosts.py`(`origin` URL로 호스트 판정, 어댑터 `GitLab`·`GitHub`는 같은 `Host` 틀에 엔드포인트·양식 폴더·필드 이름만 달리 채움), `remote.py`(쓰기 계획 줄·승인 값·`Writer`의 쓰기 순서), `check.py`(`--check`), `work_types.py`, `common.py`(git·호스트 CLI 호출, hook 연결 판정)를 불러 쓴다. `work_types.py`는 유형 목록 하나를 init 라벨과 pre-commit의 branch 이름 검사가 함께 쓰고, `harness/hooks/pre-commit`이 `pre_commit.py` 다음에 스크립트로 부른다. hook 둘과 `fixed_tag.sh`는 `harness/py`를 거쳐 Python 3.11 이상을 찾는다. 과제 설정을 `_config`·`tools/plan/config.py`와 따로 `<workspace>/<문서 폴더>/project.toml` 한 경로에서 읽는다(`--check`는 workspace에서 `[workspace] repos`에 든 `project.toml` 하나를 찾음). 견본은 자기 트리 `templates/`에서 읽고, hook 연결은 `harness/install.py`를 하위 프로세스로 한 번 부른 뒤 git 설정을 직접 다시 읽어 판정한다. `install.py`는 저장소 로컬 git 설정 읽기·쓰기를 `git config --local` 호출 한 곳으로 모았다.

계획 층 코드는 `tools/plan/`과 `tools/wbs/` 두 폴더다. `plan.py`가 하위 명령 다섯을 모듈에 나눠 보낸다: `check`·`diff`는 `planfile.py`, `gitlab`은 `gitlab_cmd.py`, `pm-link`는 `pmlink.py`, `takeover`는 `takeover.py`. 과제 설정 읽기와 `glab api` 호출은 `tools/plan/config.py` 한 곳이다(하네스 `_config`와 따로, `[plan]`·`[git]`을 읽음. 분리 검토 기록은 설정 키가 아니라 계획 행의 `split_review` 경로로 읽는다). `pmlink.py`와 `takeover.py`는 merge된 계획 판 읽기와 그룹 마일스톤·원장 읽기를 `gitlab_cmd.py`에서 가져온다. WBS 도구는 계획 파일 읽기와 유효 날짜를 `tools.plan.planfile`에서 가져오고, 틀·활동 행 검사(`inputs.py`)와 시트·수식 만들기(`workbook.py`)를 나눈다. 이 판에서 WBS 도구(!40)는 계획 파일 검사(!39) 위에만 쌓여 있고 !41~!43과는 따로 판정됐다.

```mermaid
classDiagram
  direction LR
  class AGENTS_md["AGENTS.md"]
  class rules["rules/"]
  class milestone["milestone/README 공통·목차"]
  class stages["milestone/stages/ 단계 파일 6개"]
  class mtopics["milestone/review · backlog · draft-gate · parallel"]
  class deliv["milestone/deliverables 영역 산출물"]
  class council["council/README · meeting · models"]
  class ctopics["council/evidence · isolation · tool-check · minutes"]
  class roles["council/roles/"]
  class templates_m["milestone/templates/"]
  class skill_milestone["skills/milestone 복원·안내"]
  class skill_entry["skills/intake · design · run · close 입구"]
  class skill_council["skills/council"]
  class skill_brief["skills/brief"]
  class skill_mockup["skills/ui-mockup"]
  class council_member["agents/council-member"]
  class council_isolated["agents/council-isolated"]
  class implementer["agents/implementer"]
  class runner["agents/runner"]
  class install["harness/install.py"]
  class hooks["harness/hooks/"]
  class checks["harness/checks/ pre_commit · commit_msg"]
  class config["harness/checks/_config"]
  class mr_body["harness/checks/mr_body"]
  class ci["ci/mr-body.yml"]
  class mockup["tools/mockup/"]
  class ac_ids["harness/checks/ac_ids"]
  class draft_gate["harness/checks/draft_gate"]
  class bundle["harness/checks/bundle"]
  class trace["harness/checks/trace"]
  class skill_it["skills/integration-test"]
  class templates_d["milestone/templates/deliverables-area · deliverables-requirements"]
  class user_toml["templates/user.toml agent_token_item"]
  class git_rules["rules/git-workflow 6절 자격 증명"]
  class structure["STRUCTURE.md 불변 조건·개념"]
  class stage_read["harness/checks/stage_read"]
  class stage_toml["harness/stage_read.toml"]
  class fixed_tag["harness/checks/fixed_tag.sh"]
  class quality["rules/quality-axes · ux-principles"]
  class designer["council/roles/designer"]
  class walkthrough["council/roles/walkthrough"]
  class designer_agent["agents/designer"]
  class scenario_ctrl["harness/checks/scenario_ctrl"]
  class screen_qa["tools/screen-qa/screen_qa"]
  class scenario["tools/screen-qa/scenario"]
  class combinations["tools/screen-qa/combinations"]
  class screen_qa_doc["milestone/screen-qa 화면 QA 규칙"]
  class short_path["milestone/short-path 흐름 밖 짧은 경로"]
  class shrink["tools/mockup/shrink"]
  class size_check["tools/mockup/size_check"]
  class plan_rules["milestone/plan · templates/plan.toml"]
  class skill_plan["skills/plan"]
  class plan_py["tools/plan/plan.py 입구"]
  class plan_config["tools/plan/config"]
  class planfile["tools/plan/planfile check · diff"]
  class gitlab_cmd["tools/plan/gitlab_cmd"]
  class pmlink["tools/plan/pmlink"]
  class takeover["tools/plan/takeover"]
  class wbs["tools/wbs/wbs · inputs · workbook"]
  class skill_init["skills/init 셋팅 스킬"]
  class init_py["tools/init/init.py 흐름"]
  class init_hosts["tools/init/hosts 호스트 판정·어댑터"]
  class init_remote["tools/init/remote 쓰기 계획·승인"]
  class init_check["tools/init/check --check"]
  class work_types["tools/init/work_types 유형·branch 이름"]
  class py_runner["harness/py"]
  class templates_p["templates/docs · repo 과제 문서 견본"]
  AGENTS_md --> rules
  AGENTS_md --> milestone
  AGENTS_md --> council
  skill_milestone --> skill_entry : 복원 뒤 넘김
  skill_entry --> milestone : 공통 규칙·멈춤 목록
  skill_entry --> stages : 단계 파일 링크
  skill_entry --> deliv : run, 7단계 판정 뒤
  milestone --> stages : 단계 파일 표(입구 칸)
  stages --> mtopics : 함께 읽음
  stages --> ctopics : 함께 읽음
  stages --> templates_m
  stages --> deliv : 8-9-close 함께 읽음
  skill_council --> council : 요약·링크
  skill_mockup --> mockup
  council_member --> roles : 저장소에서 읽음
  council_isolated ..> roles : 자료 묶음 사본만
  council --> ctopics
  implementer --> stages : 3-5-build
  implementer --> mtopics : review
  runner --> stages : 3-5-build · 6-7-verify
  install --> hooks : core.hooksPath
  hooks --> checks
  checks --> config : project.toml
  ci --> mr_body : clone 후 실행
  runner ..> ac_ids : 4단계·merge 뒤
  draft_gate --> ac_ids : 표 읽기·입력 글자
  draft_gate --> config : git host·group·ledger_repo
  trace --> ac_ids : 표 읽기(section_table, MR별 판정 head 표)·결과 세기·평가
  trace --> draft_gate : 원장 형식 줄·판정 표 읽기(read_verdicts)
  bundle --> config : workspace 위치(project.toml)
  bundle ..> ac_ids : harness_version(import ac_ids)
  ctopics ..> bundle : 묶음 만들기 절차
  runner ..> trace : 단위 테스트 원출력 받기
  skill_it --> runner : 시험 실행
  skill_it --> stages : 6-7-verify QA 판정 규칙
  deliv --> templates_d : 영역 산출물
  implementer --> roles : 관점 체크리스트 행만
  git_rules --> user_toml : 키체인 항목 이름
  milestone --> git_rules : 주체와 권한
  skill_entry --> skill_brief : intake, 요청서가 아니면 먼저
  draft_gate --> templates_m : 원장 스키마 블록
  stage_read --> stage_toml : 컨텍스트·파일 → 개념
  stage_read --> structure : 개념 표 원본 칸
  stage_read --> milestone : 단계 파일 표·분량 예산
  stage_read --> ac_ids : 표 읽기
  stage_read --> bundle : RULE_LIMIT
  stages ..> fixed_tag : 0단계 첫머리
  stages --> quality : 함께 읽음
  skill_entry ..> designer : 시안 일이 있을 때
  designer --> quality
  designer --> skill_mockup
  AGENTS_md --> structure : 늘리기 전 3문
  designer_agent --> designer : 읽고 따름
  designer_agent --> skill_mockup : 읽고 따름
  designer_agent ..> mockup : shoot.py, build-deck.js 실행
  mockup --> shrink : 색 보존 줄이기
  mockup --> size_check : PPT 크기 확인
  size_check --> config : 설정 찾기, MB 환산
  council_isolated ..> walkthrough : 자료 묶음 사본만
  skill_mockup ..> walkthrough : 시안 뒤 격리 호출
  scenario_ctrl --> ac_ids : 표 읽기, 입력 글자
  screen_qa --> scenario : 시나리오 조합 표·로그인 표 읽기
  screen_qa --> combinations : 전수·쌍 전부 고르기
  runner ..> screen_qa : 6·7단계 화면 조작
  stages ..> screen_qa_doc : 6-7 구동·1단계 조합 표
  stages ..> short_path : 0~9 밖 짧은 경로
  short_path ..> draft_gate : --short-path
  stages ..> scenario_ctrl : 1단계 QA 시나리오 작성 뒤
  bundle ..> checks : --asset 보호 데이터 규칙(pre_commit)
  skill_plan --> plan_rules : 읽고 따름
  stages ..> plan_rules : 0-intake 받아 쓰기
  plan_rules ..> plan_py : check, diff, gitlab, pm-link, takeover
  plan_py --> planfile
  plan_py --> gitlab_cmd
  plan_py --> pmlink
  plan_py --> takeover
  gitlab_cmd --> plan_config : 설정, glab api
  gitlab_cmd --> planfile : 병합 판 검사
  pmlink --> gitlab_cmd : 병합 판, 마일스톤 id
  takeover --> gitlab_cmd : 병합 판, GitLab 상태
  wbs --> planfile : 계획 읽기, 유효 날짜
  AGENTS_md ..> skill_init : 시작 순서 1번 예외
  skill_init ..> init_py : 답 파일, 1회차·승인 값으로 2회차
  init_py --> templates_p : 견본 읽기
  init_py --> user_toml : 개인 설정 견본
  init_py ..> install : 하위 프로세스 한 번, git 설정 다시 읽기
  init_py --> init_hosts : origin URL로 호스트 판정
  init_py --> init_remote : 쓰기 계획, 승인 값이 같을 때만 쓰기
  init_py --> init_check : --check
  skill_entry ..> init_check : 시작 때 셋팅 검사
  init_remote --> work_types : 유형 목록(라벨)
  hooks ..> work_types : pre-commit이 branch 이름 검사
  hooks ..> py_runner : Python 3.11 이상 찾기
```

| 모듈 | 맡은 일 | 위치 |
| --- | --- | --- |
| 작업 헌법 | 시작 순서(과제 설정 찾기 → 개인 설정 → 문서. 1번 끝에 셋팅 스킬 `/project:init` 예외), 우선순위, 원칙(6번 늘리기 전 3문, 어긴 지시문은 관찰 파일로), 표시 규약 | `AGENTS.md` |
| 구조 문서 | 층, 불변 조건 I1~I8과 잴 방법, 개념 K1~K7과 원본 파일, 확장 지점. `stage_read.py`가 개념 표 `원본` 칸을 읽는다 | `STRUCTURE.md` |
| 저장소 README | council과 milestone의 차이, 새 과제에 붙이기(Plugin clone → 툴에 설치 → `/project:init` → 화면 도구 준비 → 봇 토큰은 선택), 툴 표(툴별 규칙 연결·설치·지시 파일·못 막음·격리 값, 에이전트 칸에 `designer` 포함), 스킬 표(입구 넷, `plan`·`init` 포함), 강제 장치 표(강제 장치가 있는 규칙 15행, branch 이름 형식·QA 시나리오 대조 짝 검사 행 포함, `개념` 칸. 위반 기록 칸과 지시문 행은 없어짐) | `README.md` |
| 마일스톤 공통 | 전환, 구조, 주체와 권한, 입구 스킬의 셋팅 검사 문장(`--check`, 표지 `C1`), 단계 한눈에(사람 승인 다섯 지점, 예외에 판 고정 어긋남과 비용 상한 초과, 2~7단계는 예외·상한·사용자 몫에서만 멈춤), 단계 파일 표(`단계`·`파일`·`입구` 칸)와 분량 예산(마스터 컨텍스트, 늘 읽힘, 입구 스킬, QA 시나리오), ID, 회차·멈춤·이어서 키(`<slug>`) | `milestone/README.md` |
| 단계 파일 | `0-intake`(첫머리 판 고정 대조, 안건이 워크 패키지 slug면 ① 앞에 `plan.py takeover` 판정 출력을 기록 0절에 옮기고 `milestone/plan.md` 받아 쓰기 절차를 따름, 착수안에 일정·비용 상한, 컨펌한 날짜를 그룹 마일스톤 `start_date`·`due_date`에 넣고 바뀌면 계획 변경 표에 행), `1-design`(구간별 `함께 읽음(작성·리뷰·끝):`, 디자이너 호출, 구조 절 이탈·자격 증명 리뷰어), `2-ledger`(저장소 issue를 올리기 전 `ac_ids.py --issue-only`, 그룹 마일스톤이 없으면 기록 0절 날짜로 만듦), `3-5-build`, `6-7-verify`(장면 대조에 겹쳐 뜨는 패널 안 배치 포함, head가 바뀌면 새 worktree, 재QA 판정자 재사용, 결함 분류), `8-9-close`(결과 데모, 회고·관찰 파일·원문 삭제). 머리 `함께 읽음:` | `milestone/stages/` |
| 주제 파일 | `deliverables.md`(영역 산출물·인수인계서, 단계 표의 `7 산출물`), `draft-gate.md`(Draft 게이트 세 조건, G7 증거 칸), `parallel.md`(병렬) | `milestone/` |
| 리뷰 지적 처리 | 응답, 재확인, 상한, 깨끗한 라운드와 단계 판정, 작은 변경 | `milestone/review.md` |
| 계획 규칙 | 계획 만들기·갱신(지금 판 읽기 → 다음 판 초안 → `check --draft --base` → `diff` 변경 목록 → 컨펌 문구를 마지막 이력에 → `check` → 문서 MR → merge 뒤 할 일), 워크 패키지 분리 검토(CP-23 단계 기준, 검토 기록 `<YYYY-MM-DD>-split-<id>/`에 `판 <n>`·`워크 패키지: …` 줄, "같은 질문을 두 번 안 연다", 미리 만드는 범위는 다음 프로젝트 마일스톤까지), 0단계 받아 쓰기(판정 예·아니오·조건 6 결과별 처리, 설명 PUT 직전 날짜 재대조). 스킬 `plan`은 이 파일 링크 한 줄 | `milestone/plan.md`, `skills/plan/SKILL.md` |
| 승격 대기 | 조건이 차면 회고에서 꺼낼 항목 | `milestone/backlog.md` |
| 마일스톤 템플릿 | 기록(결과 데모 표, 단계 끝 비용과 누적을 비용 상한과 대조하는 비용 표, 어긴 지시문은 관찰 파일로), 마일스톤 원장(형식 2, 머리 주석의 `스키마 2:` 블록), 저장소 issue(완료 조건 표, `depends_on:`, `관점:`), 설계 v0(3절 구조: 계층·경계·의존 방향)·기능 명세(머리 `- 요구사항:`, AC 기준 칸 장면 ID, QA 시나리오 `건너뛰기 조건`·`증거 앞머리` 칸과 기대 결과 칸 표지 `[없음]`·`[양성]`·`[base]`·`[없음 아님]`), ADR, 인수인계서, 관찰, 계획 파일 견본(`plan.toml`) | `milestone/templates/` |
| 회의체 | 역할 목록(디자이너는 회의 멤버 아님), 마스터 권한, 단계 고르기(판단 신호, 올리기·낮추기) | `council/README.md` |
| 지적의 근거 | blocker·major의 위치·인용 또는 명령·기대 결과 | `council/evidence.md` |
| 격리 호출 | 어느 역할(과업 워크스루 포함), 절차와 자료 묶음 표(7단계 QA 판정·과업 워크스루에 시안 장면 PNG를 `--asset`으로), 툴별 수단, 실행 안 됨, 직접 읽기 | `council/isolation.md` |
| 툴 확인 시험 | 새 툴·버전의 격리 값을 정하는 시험 | `council/tool-check.md` |
| 요약 회의록과 원문 | 원문 위치(`raw/`)·이름, 요약 회의록 규칙, 원문 삭제 | `council/minutes.md` |
| 회의 절차 | L3 회의(소집 → 독립 의견 → 쟁점 → 반박 → 정리), L2 검증, 기록·재시도 | `council/meeting.md` |
| 모델 등급 | high·mid 등급, 사용자 설정 연결, 하위 에이전트 모델 지정 규칙 | `council/models.md` |
| 역할 | 역할 13개(기획, 테크 리드, AI 모델러, BE, FE, 인프라, QA, 도메인 전문가, 데이터 도메인, 데이터 분석, 반론자, 리뷰어, 디자이너)와 과업 워크스루 `walkthrough`(회의 멤버 아님, 시안만 보고 과업마다 장면 경로를 가 보는 작성 역할 출력)의 책임·입력·출력. 디자이너는 시안을 만들거나 고칠 때만 부르고 첫 줄 `함께 읽음:`(common, UX 기준서, 품질 축, `ui-mockup`)만 읽는다. FE는 화면 구현(계약·상태 표현·구현 가능성). QA 체크리스트 1단계 항목은 `scenario_ctrl.py` 결과를 입력으로 본다 | `council/roles/` |
| 품질 축·UX 기준서 | 축마다 잴 수단·주체·단계·통과 기준(없으면 `미측정`), 시안 점검 질문 `UX-1`~`UX-7` | `rules/quality-axes.md`, `rules/ux-principles.md` |
| 회의 템플릿 | 안건서, 독립 의견, 쟁점, 리포트(참석 표 상태 칸), 요약 회의록 | `council/templates/` |
| 스킬 | 입구 `intake`(0, 요청서가 아니면 `brief` 먼저)·`design`(1)·`run`(2~7, 멈춤 목록에서만 멈춤)·`close`(8·9, 결과 데모). 입구마다 과제 설정 읽기 → README·단계 파일·`함께 읽음` → `이어서 <slug>`면 복원 → 다음 입구 안내. `milestone`(복원·안내만, 지금 단계 → 입구 표), `council`(단계 판단, L2·L3), `brief`(설계 요청서 저장, `/project:intake`로 넘김), `ui-mockup`(사용자·과업 → 흐름 → 화면 정의 → 시안 → 과업 워크스루 → 사람 확인, 장면 ID `S-<세 자리>`, 합성 값. 1~4번과 다시 뽑기는 마스터가 `designer`를 불러 맡기고, 5번 워크스루는 마스터가 `walkthrough` 역할을 격리 호출로 부름), `integration-test`(사용자만 부르는 통합 테스트, `disable-model-invocation`), `init`(사용자가 부르는 새 과제 초기 셋팅: 폴더·과제 값 질문 → 답 파일 → 도구 1회차 → 쓰기 계획·승인 값 → 승인이면 `--approve`로 2회차, 단계 문장 표지 `S1`~`S5`) | `skills/<이름>/SKILL.md` |
| `council-member` | 직접 읽기 판단 역할. 저장소의 `council/roles/<역할>.md`와 `roles/common.md`를 읽는다. 읽기 전용 도구 | `agents/council-member.md` |
| `council-isolated` | 격리 호출 판단 역할. 자료 묶음 안 사본(역할 파일, `common.md`)만 읽고, 결과 첫 줄에 읽은 파일 목록. auto-memory를 끄는 툴 설정, 읽기 전용 도구 | `agents/council-isolated.md` |
| `implementer` | 저장소 issue 하나 구현, 로컬 커밋, 보고. issue `관점:`이 역할이면 구현 전에 그 역할 체크리스트 행만 점검해 `관점 점검` 행에 쓴다. push·GitLab 쓰기 없음. 4단계 지적에 응답 분류로 답함. 프로세스는 자기가 띄운 것(PID와 자식)만 내림 | `agents/implementer.md` |
| `designer` | 시안 버전 폴더 하나 안에서 `ui-mockup` "새 시안" 1~4번과 다시 뽑기·점검을 하고 `shoot.py`·`build-deck.js`·시안 확인용 로컬 브라우저를 돌린다. 쓰는 곳과 실행 범위는 지시문(도구 구성이 `Bash` 통째). 커밋·push·GitLab 쓰기, 버전 폴더 밖 쓰기, 자기 시안의 워크스루는 하지 않는다. 프로세스는 자기가 띄운 것만 내림 | `agents/designer.md` |
| `runner` | verify 재실행, AC ID 검사, 구동·측정, QA 시나리오 실행. 판정하지 않음. 실행 폴더는 MR마다(`.runs/<slug>/<MR>/`). 프로세스는 자기가 띄운 것만 내림 | `agents/runner.md` |
| 하네스 설치 | `project.toml`의 `[workspace] repos`마다 `core.hooksPath`와 `project.config`를 걸거나(`--remove`면) 푼다. 걸 때 저장 키 `project.previousHooksPath`가 없고 지금 로컬 `core.hooksPath`가 이번 하네스와 같은 폴더가 아니면 이전 값을 JSON(값이 없었으면 `null`)으로 한 번 남긴다. 풀 때 저장한 문자열로 되돌리거나(없음·`null`이면 지움) `project.config`와 저장 키를 지운다. 전역 값은 읽지 않고, macOS가 경로 값을 바꾸지 않게 `core.precomposeunicode=false`로 부른다. git 설정 명령이 실패하거나 저장 값이 잘못된 저장소는 `실패:` 줄을 내고 다음 저장소로 가며 끝에 exit 1. 인자는 argparse(`--help`로 사용법). 테스트 `test_f_pl_25.py` | `harness/install.py` |
| hook | `pre-commit`(`pre_commit.py` 다음 `tools/init/work_types.py`), `commit-msg` → 검사 스크립트 실행 | `harness/hooks/` |
| Python 실행기 | `python3`·`python`·`py -3` 순으로 `import sys, tomllib`를 실행해 보고 exit 0인 첫 것으로 인자를 넘긴다. 모두 실패면 exit 127과 `Python 3.11 이상을 찾지 못함`. hook 둘·`fixed_tag.sh`·init 스킬 호출 줄이 쓴다 | `harness/py` |
| 검사 | `pre_commit.py`(보호 branch, 신원, 보호 데이터 파일, 큰 파일. 보호 데이터 규칙 읽기·경로 맞추기·저장소 밖 파일의 기준 경로 후보는 공용 함수로 두고 `bundle.py --asset`이 같이 씀), `commit_msg.py`(메시지 형식, `Merge `·`Revert `와 첫 커밋은 통과) | `harness/checks/` |
| 설정 읽기 | `project.config` → `../docs/project.toml` 순서로 과제 설정을 찾는다. 없으면 `[harness]` 한 줄과 함께 실패. git을 돌릴 기준 폴더를 선택 인자로 받고(시안 도구용), `[data] max_file_mb`를 바이트로 바꾸는 함수는 pre-commit 큰 파일 검사와 같은 식이지만 `pre_commit.py`가 이 함수를 부르지는 않는다(식이 두 곳, 후속 과제) | `harness/checks/_config.py` |
| MR 본문 검사 | MR 설명의 "영역 산출물" 줄 검사(줄 형식의 원본은 [Git 절차](../../../../rules/git-workflow.md#5-mr) 5절과 이 파일 머리말). 테스트 `harness/tests/test_mr_body.py` | `harness/checks/mr_body.py` |
| 검사 스크립트 | `ac_ids.py`(표 읽기 규칙을 게이트·`trace.py`·`stage_read.py`·`scenario_ctrl.py`도 씀. `--issue-only`는 issue 완료 조건 표와 `해당 없음` 줄 규칙만 보고 exit 0·2만 쓰며 `--verify-log`와 함께 주면 exit 2. AC ID 칸 오류 메시지에 형식 `F-<영역>-<번호>-AC<n>`과 예를 보임), `draft_gate.py`(G1~G15와 짧은 경로 S1~S5. G14·G15는 같은 그룹 마일스톤의 문서 저장소 MR 목록(GitLab 생성 시각)에서 첫 문서 MR(라벨 `deliverables` 없음, 열림 또는 merge됨)이 라벨 `deliverables`가 달린 열린 Draft 두 번째 문서 MR보다 먼저 만들어졌는지 보며, 스냅숏 판 1의 재판정은 이 둘을 건너뛴다. A5는 자손 MR이 닫는 issue에서 같은 저장소 `depends_on:` 사슬을 너비 우선·깊이 20까지 따라 조상 MR의 issue에 닿는지 보고, 받기도 같은 순서로 중간 issue를 스냅숏에 넣는다. 스냅숏에 없는 issue를 만나거나 깊이를 넘으면 exit 2. G7은 `통과` 행의 재현 명령 칸 코드 표기와 측정값 칸 링크. 검사 `원장 스키마`: 원장 템플릿의 형식 번호별 스키마 블록으로 일감 표 열·`유형`·`상태`·`MR`, 판정 head `관계`, AC 판정 표 열·`판정`을 보고, 블록이 없거나 게이트 동작 값과 다르면 exit 2. 판정 head 칸은 40자 백틱 없이, 상태 값 목록 밖(`진행`)과 저장소 이름 붙은 MR(`<저장소>!8`)은 형식 오류. `--ledger-file <원장 본문> [--issue <저장소 issue 파일>...]`은 GitLab 없이 원장을 PUT하기 전에 칸 형식·통과 행 증거 칸을 검사하고, `--issue`를 주면 일감·AC 행도 대조해 exit 0·1·2로 알린다. `--short-path`는 워크 패키지 밖 MR 본문 `## merge 전 QA (짧은 경로)` 블록(판정 head·시나리오 댓글·실행·코드 리뷰·QA 판정 다섯 줄)을 보고, 원장이 있는 MR은 거부한다). `bundle.py --file`은 UTF-8이 아닌 파일을 바이트 그대로 복사하고 크기를 바이트로 적는다(분류 칸 `파일(UTF-8 아님)`). 테스트 `harness/tests/` | `harness/checks/` |
| 읽는 양 검사 | 컨텍스트(마스터: README + 단계 파일 + `함께 읽음` + 입구 스킬, 역할: 역할 파일 + `함께 읽음`)마다 빠진 것(개념의 원본 파일 없음)·안 쓰는 것(개념이 안 겹치는 파일)·중복(40자 이상 같은 줄)·분량을 잰다. 대조 데이터는 `harness/stage_read.toml`. exit 0·1·2, `--limit-approved`면 상한만 통과. 테스트 `test_stage_read.py` | `harness/checks/stage_read.py`, `harness/stage_read.toml` |
| 판 고정 대조 | 과제 저장소(또는 workspace 루트)에서 `[plugin] fixed_tag` 태그와 Plugin clone(스크립트 위치) HEAD, Claude Code 설치판의 `skills`·`agents`를 비교한다. exit 0 `없음`·`같음`, 1 `다름`·`태그 없음`·`설치판 어긋남`·`설정 못 읽음`. 테스트 `test_fixed_tag.py` | `harness/checks/fixed_tag.sh` |
| QA 시나리오 대조 짝 검사 | 시나리오 표(머리에 `기대 결과` 열) 행마다 기대 결과 칸 첫머리 표지를 읽는다. `[없음]` 행에 `대조: #n`이 없거나 가리킨 행이 `[양성]`·`[base]`가 아니면, 표지 없는 행에 `없음`·`없다`·낱말로 선 `0`이 있으면 걸린 행을 `<파일>:<줄> #<행> <이유>`로 찍고 exit 1. 파일을 못 읽거나 UTF-8이 아니거나 `기대 결과` 표가 없거나 그 표에 구분 줄이나 `#` 열이 없거나 행 번호가 겹치거나 정수가 아니면 exit 2. 대조가 실제로 양성을 잡는지는 보지 않음. 테스트 `test_scenario_ctrl.py` | `harness/checks/scenario_ctrl.py` |
| 격리 묶음 만들기 | `--out` 새 폴더에 `--rule`·`--file` 사본을 복사하고 `--asset`(PNG)은 바이트 그대로 복사하며(글자 수·규칙 사본 합에 넣지 않음, `copies.txt` 분류 칸 `자산`, 40장·합 20,971,520바이트 상한이 넘으면 exit 1, 원본 경로가 `[data] protected_globs`에 걸리거나 설정을 못 읽으면 복사하지 않고 exit 2), `copies.txt`를 만든다. 위쪽 지시 파일, 빈 규칙 사본, 규칙 사본 합 12,000자(사용자 승인 문구 없이)를 보면 폴더를 만들지 않거나 지우고 exit 1, 입력 오류는 exit 2. 글자 수는 `wc -m`과 같게 UTF-8 글자로 센다. 테스트 `test_bundle.py` | `harness/checks/bundle.py` |
| 추적표·단위 테스트 행 | `build`: 기능 명세 AC 표, QA 시나리오, 원장 본문, merge commit의 테스트 이름을 이어 AC마다 한 행(`--out` 표지 사이 고침, `--check` 대조). `unit-tests`: issue 표와 `verify` 원출력과 원장으로 AC마다 결과 행. 셈은 `ac_ids.py`, 판정 읽기는 `draft_gate.py`를 그대로 쓴다. 통합 테스트 칸은 늘 빈 칸. 테스트 `test_trace.py` | `harness/checks/trace.py` |
| 산출물 템플릿 | 요구 쪽 5종과 구현 결과 쪽 6종 뼈대. 절 제목 글자는 바꾸지 않는다 | `milestone/templates/deliverables-requirements.md`, `deliverables-area.md` |
| 통합 테스트 스킬 | 범위·SHA 확인 → 시나리오(`IT-<n>`) → 실행자 실행 → 판정 → `integration-tests.md`에 절 하나 → 기록 8절 `통합 테스트:` 줄 | `skills/integration-test/SKILL.md` |
| 쓰기 자격 증명 | 0단계 GitLab 주체 확인 절차(README는 한 줄 연결만)와 마스터의 GitLab 쓰기·push를 키체인 봇 토큰으로 보내는 명령 형태(한 호출 하위 셸, 토큰이 비면 멈춤, push는 https일 때만). 서버가 막는 것과 지시문을 표로 나눈다 | `rules/git-workflow.md` 6절, `templates/user.toml`의 `agent_token_item` |
| CI 템플릿 | 구현 저장소가 include해 MR 파이프라인에서 이 저장소를 clone하고 `mr_body.py`를 돌린다 | `ci/mr-body.yml` |
| 계획 도구 입구·설정 | `plan.py`: argparse 하위 명령 `check`·`diff`·`gitlab`·`pm-link`·`takeover`로 나눔, 설정 오류는 exit 2. `config.py`: 과제 설정 찾기(`project.config` → `../docs/project.toml`), `[plan] file`(자리표시자면 오류)·`[git] host`·`group`·`ledger_repo` 읽기, `glab api` 호출(환경 변수 `PLAN_GLAB`으로 바꿔 끼움, 시험용) | `tools/plan/plan.py`, `config.py` |
| 계획 파일 검사·변경 목록 | `check`: 64KiB 이하 TOML, `format = 1`·`plan_format`, 표마다 행 키(`phases.id`, `work_packages.slug`, `segments.id`)·칸·날짜·참조 규칙, `history` 판 이력(`--draft`면 마지막 `confirm` 없어도 됨), `--base`면 직전 판과 비교(바뀐 행 키 = `changed`, 지난 이력·행 삭제 금지). 오류는 한 줄 `<키>: <사유>`, 없으면 `계획 파일 판 <n>: 이상 없음`. `diff`: 두 판(하나면 판 0부터)의 칸 단위 변경 목록 | `tools/plan/planfile.py` |
| GitLab 반영 | `gitlab plan`·`apply`: 문서 저장소 기본 branch의 계획 판과 그룹 마일스톤·원장(라벨 `ledger`) 상태로 워크 패키지마다 `만듦`·`같음`·`날짜`·`닫음`·`원장 표시`·`충돌`·`건너뜀`을 정한다. 만들기는 다음 프로젝트 마일스톤 구간까지(CP-22). `날짜`·`닫음`은 `--approved` 승인 문구가 있을 때만 쓰고 끝에 `승인:` 줄. 당긴 워크 패키지(원장 있음)는 GitLab 날짜를 바꾸지 않고 원장 계획 변경 표에 행을 더한 뒤 다시 읽어 대조. 쓰기 토큰은 그 glab 호출 환경에만(401·403이면 멈춤 exit 2), 읽기 실패 exit 1 | `tools/plan/gitlab_cmd.py` |
| PM 연결 | `pm-link`: `[plan] pm_url`이 루프백 주소로만 풀리는지 보고(아니면 요청 전 멈춤 exit 2), 키체인 비밀번호로 로그인(실패면 멈춤), bootstrap에서 워크 패키지·연결 행을 읽어 연결이 없는 쌍만 PATCH, 있으면 손 연결 유지. 리다이렉트를 따라가지 않고 세션 쿠키·비밀번호를 출력에서 가린다. PM 사본에 워크 패키지가 아직 없으면 `--wait-seconds`(기본 900초) 동안 60초마다 다시 읽고, 끝내 없으면 `사본 없음` | `tools/plan/pmlink.py` |
| 받아 쓰기 판정 | `takeover <slug>`: 조건 1~5(뺀 행 아님, 분리 검토 기록에 `판 <n>`·slug 있음, 열린 결정 없음, 분리 뒤 바뀌지 않음, 미확인 없음)와 조건 6(GitLab 짝: 없음·같은 제목 여럿·닫힘·이미 당김·날짜 다름)을 한 줄씩 찍고 `받아 쓰기: 예 (L1 + 착수안 컨펌)` exit 0 또는 `아니오 (조건 …)` exit 1. 설정 없음 exit 2, GitLab 읽기 실패 exit 3 | `tools/plan/takeover.py` |
| WBS 엑셀 도구 | `wbs.py build --plan --layout --rows --out [--previous --drop --base-date]`: 틀·활동 행 검사(`inputs.py`, 19칸 구성은 엔진 상수 CP-21) → 공통 구간을 날짜로 펼침 → 네 역할 시트·이름 정의·조건부 서식·데이터 검증·MINIFS/MAXIFS 범위 수식(`workbook.py`) → `--out`에 `wbs-v<판>-r<회차>.xlsx` 새 파일(있는 이름은 건너뜀, 덮지 않음). `--previous`면 행 키로 사람 칸(실적 시작·끝, 완료율, 비고)과 서식을 옮김. 오류는 한 줄과 exit 1·2. 테스트 `tools/wbs/tests/test_f_pl_15.py`(LibreOffice `soffice` 필수) | `tools/wbs/` |
| 시안 도구 | `shoot.py`(HTML → PNG, `--raw`면 줄이기 전 PNG도 `png-raw/`에 저장), `shrink.py`(PNG 256색 줄이기. 시안 `src/*.css`의 `--이름: #rrggbb` 토큰 색 중 원본 PNG에 있는 색은 같은 RGB로 고정, 화면마다 보존 색 개수 한 줄, 256개 넘으면 많이 쓰인 순으로 256개만), `build-deck.js`(PNG + 내용 → PPT, 쓴 직후 `size_check.py`를 불러 exit 코드를 그대로 돌려줌), `size_check.py`(파일 크기를 `[data] max_file_mb`와 견줌: 이하면 exit 0, 넘으면 1, 못 읽으면 2, 설정·키가 없거나 0이면 비교 없이 0). 테스트 `harness/tests/test_mockup.py` | `tools/mockup/` |
| 초기 셋팅 도구 | 답 파일·인자만 읽고 묻지 않는다. 시작 조건(workspace·문서 저장소·Plugin 폴더, 보고 경로, 필수 키·견본 값·형식, 문서 저장소에 구현 파일, 설정 호스트와 `origin` 호스트 다름, `protected_branches`에 `dev` 없음)을 먼저 보고 어긋나면 한 줄과 exit 2. 통과하면 `project.toml`(없을 때, 견본 줄에 답만 넣음) → 문서 저장소 기본 문서(지시 파일 둘, git 값 문서, 작업 지도는 `[docs] sitemap`이 문서 저장소 안일 때만. 밖이면 그 파일이 있을 때만 `@`·링크 줄을 넣음)와 구현 저장소(문서 저장소·Plugin 폴더 제외) 지시 파일 둘, 쓰기 대상 저장소마다 이슈·MR 양식 넷(호스트별 폴더, 첫 줄에 원본 표지, 작업 트리 안·`.git` 밖만, 있으면 견본과 비교해 `건너뜀`·`다름`. `다름`은 견본 절 이름과 견본에 없는 절 수만 내고, `<사람이 채움>`뿐인 견본 절과 그 안의 하위 heading은 비교하지 않음) → 개인 설정 → `install.py` 한 번과 저장소마다 설정 다시 읽기(같은 파일인지로 비교) → 호스트 단계(아래 3절 분기) → 사람 몫 줄(설정·툴 연결·화면 도구·봇 토큰·없는 `[docs]` 경로·구현 저장소 CI). `origin`이 없으면 원격 단계는 모두 `사람 몫`이다. 쓰기 계획 줄과 `승인 값:`(계획 줄을 `\n`으로 이은 SHA-256 앞 12자)은 1회차에도 나오고, `--approve`가 다시 계산한 값과 같을 때만 `STAGES` 표 순서(첫 커밋, `dev` 만들기, 기본 branch, 보호, 셋팅 MR)로 쓴다. 같은 입력이면 같은 파일 바이트를 낸다. 다시 돌리면 있는 파일은 `건너뜀`(견본과 다르면 `다름`이 그대로 남음)이고 이미 된 원격 일은 계획에 들지 않는다. `--check`(`check.py`)는 문서 저장소 판정·hook 연결·원격 기본 branch(`git ls-remote`)·`dev` 트리·열린 셋팅 MR만 읽고 줄과 exit 0·2·3을 낸다. 알고 두는 한계: GitLab 라벨은 이름마다 `labels?search=<이름>` 첫 응답(한 페이지)에서만 이름이 똑같은 것을 찾는다(GitHub은 쪽 넘김 전부). 이름이 똑같은 라벨이 다음 페이지에 있으면 있는 라벨을 만들 라벨에 올리고 그 POST가 `실패 라벨 <그룹>` 줄로 끝나며(저장소 단계는 계속), 승인 호출의 다시 조회가 달라지면 `승인과 다름`(쓰기 0)이다. 테스트 `harness/tests/test_f_pl_26.py`·`test_f_pl_24.py`(가짜 `gh`·`glab` `fake_host.py`, 임시 bare 원격, 임시 workspace) | `tools/init/` |
| 과제 문서 견본 | 문서 저장소 `CLAUDE.md`(`@` 불러오기 줄)·`AGENTS.md`·`SITEMAP.md`·`operations/git-workflow.md`(작업마다 Plugin 규칙 절 링크와 과제 설정 키 이름)와 구현 저장소 `CLAUDE.md`·`AGENTS.md`. 채울 자리는 Plugin·문서 폴더 이름과 작업 지도 위치뿐이고 나머지는 `<사람이 채움>` 절 | `templates/docs/`, `templates/repo/` |
| 화면 QA 도구 | 관찰 줄은 표준 출력이고 도구가 `--out`에 쓰는 파일은 PNG·`combos.txt`·`errors.raw.txt`다. `screen_qa.py first-screen`(주소를 열어 오버레이·콘솔·예외·HTTP 오류를 세고 `first-screen …` 줄과 PNG를 남김. `--login`은 시나리오 `### 로그인` 표로 시험 관리자 로그인, 입력은 환경 변수 이름 `SCREEN_QA_USER`·`SCREEN_QA_PASSWORD`로만 받음), `combos`(시나리오 화면 절의 조합 표에서 같은 `기준:` 합계 상한 64까지 전수, 넘으면 쌍 전부, 그래도 넘으면 exit 1로 멈춤), `observe`(고른 조합마다 새 페이지로 조작하고 `오류0`·`보임`·`안보임`·`있음`·`없음`·`스크롤바` 관찰을 줄마다 통과·실패·미확인으로 냄). 주소는 로컬 루프백만 열고, 사용자 Chrome에는 붙지 않는다. exit 0 모두 통과, 1 실패·미확인, 2 입력·구동 오류. 0·1단계 마스터는 README·시나리오의 환경 제약을 `제품 결함`/`환경 밖`으로 판정해 기록 표에 적고(제품 결함이면 bugfix issue를 먼저 열며 그 제약을 우회한 첫 화면은 재지 않음), `observe` 전에 조합 수 비용을 원장 비용 칸으로 확인한다 | `tools/screen-qa/` (`screen_qa.py`, `scenario.py`, `combinations.py`), 규칙 [`milestone/screen-qa.md`](../../../../milestone/screen-qa.md) |
| 흐름 밖 짧은 경로 | 마스터가 연 워크 패키지 밖 구현 저장소 MR의 merge 전 QA 절차: 고치기 전 QA 시나리오를 issue 댓글로 올림 → 고침·Draft MR → 실행자 실행 → 코드 리뷰(격리 호출) → QA 판정(격리 호출) → MR 본문 블록 → `draft_gate.py --short-path` exit 0이면 Draft 해제. hotfix는 merge 뒤 사후 QA | `milestone/short-path.md`, `council/isolation.md`(짧은 경로 묶음 두 행) |

변경 예상 지점(CP)의 원본은 [영역 설계](../README.md) 3절이다. 지금 코드의 자리: CP-1·2는 `milestone/review.md`, `milestone/README.md` "단계 한눈에"(2~7단계 멈춤 목록)·"회차, 멈춤, 이어받기", `stages/6-7-verify.md` "결함이 나왔을 때", CP-3·4는 README 툴 표, `council/isolation.md`·`council/tool-check.md`, `agents/`, CP-5는 `council/models.md`, CP-6은 `milestone/README.md` "단계 파일"(표·분량 예산)과 `함께 읽음:` 줄, `harness/stage_read.toml`·`stage_read.py`, CP-7~9·12는 두 검사 스크립트와 원장 템플릿(CP-8·12의 값 목록은 머리 주석 스키마 블록), CP-10·11은 `milestone/parallel.md`, CP-13은 `milestone/deliverables.md`(리뷰 때·기준 줄·문서 MR 셋)와 `skills/run`·`close`. CP-4의 자료 묶음 만들기는 `harness/checks/bundle.py`(상한 12,000자·지시 파일 이름), CP-14·15는 `harness/checks/trace.py`와 `milestone/templates/deliverables-*.md`(문서 종류·위치, 추적표 입력·칸), CP-16은 `milestone/stages/2-ledger.md`의 `관점:` 줄과 `agents/implementer.md`, CP-17은 `rules/git-workflow.md` 6절과 `templates/user.toml`의 `agent_token_item`, CP-18은 `rules/quality-axes.md` 축 표, CP-19는 `harness/checks/fixed_tag.sh`와 과제 설정 `[plugin] fixed_tag`, CP-20은 `tools/plan/planfile.py`(`plan_format`·표 키)와 `milestone/templates/plan.toml`, CP-21은 `tools/wbs/inputs.py`·`workbook.py`의 칸 구성 상수, CP-22는 `tools/plan/gitlab_cmd.py`(만드는 범위·쓰기 자격 증명)와 `pmlink.py`(로그인), CP-23은 `milestone/plan.md` 분리 검토·받아 쓰기 절과 `tools/plan/takeover.py`, CP-24는 `tools/plan/pmlink.py`(PM 요청 경로·응답 키), CP-28은 `templates/docs/`·`templates/repo/`(`forms/` 포함)와 `tools/init/init.py`(견본 목록·만드는 문서)·`hosts.py`(호스트별 양식 폴더), CP-29는 `tools/init/remote.py`(쓰기 계정·계획 줄)와 `init.py`(안내만 하는 사람 몫 줄), CP-30은 `tools/init/hosts.py`(`adapter_for`와 어댑터 클래스, `github.com`이 아니면 GitLab), CP-31은 `tools/init/remote.py`(`STAGES` 표 한 줄이 쓰기 한 종류, `승인 값`).

## 3. 흐름

마일스톤 단계와 사람 지점. 단계별 끝나는 조건의 원본은 [milestone/README.md "단계 한눈에"](../../../../milestone/README.md#단계-한눈에)다. 사람 승인은 0단계, 1단계 끝, merge, 9단계, 예외 다섯이고, 2·5·7단계 끝은 보고만 한다. 2~7단계는 예외·상한·사용자 몫(반박한 blocker·major, 사용자에게 넘김)에서만 멈추고, 리뷰 지적을 사용자에게 고르게 하지 않는다. 그림의 단계 구간마다 입구 스킬이 있다: 0 `intake`, 1 `design`, 2~7 `run`, 8·9 `close`.

```mermaid
flowchart TD
  FT[0 첫머리 판 고정 대조<br/>fixed_tag.sh] -->|exit 1| HX{예외: 사용자에게}
  FT -->|exit 0| HP[해당 저장소 hotfix 사후 QA 확인<br/>남았으면 먼저 끝냄] --> S0[0 안건 검토<br/>단계 고르기 → 착수안<br/>일정·비용 상한] --> H0{사용자 컨펌}
  H0 --> L0[문서 issue·branch → 그룹 마일스톤<br/>컨펌한 start·due 날짜 → 마일스톤 원장 계획 절 → 기록]
  L0 --> S1[1 설계<br/>기능 명세·AC 표·QA 시나리오<br/>시나리오 표지는 scenario_ctrl.py<br/>리뷰어 최대 2명, 2단계 요약] --> H1{1단계 끝 승인}
  H1 --> S2["2 원장 채우기<br/>일감 표·AC 판정 표·저장소 issue<br/>issue는 올리기 전 ac_ids.py --issue-only<br/>승인한 요약과 대조, 보고만"]
  S2 --> S3[3 구현<br/>implementer, 로컬 커밋]
  S3 --> S4[4 검수<br/>runner verify·AC ID 검사 + 리뷰어 격리 호출]
  S4 -->|지적<br/>작은 변경이면 재리뷰 축약| S3
  S4 --> S5[5 Draft MR<br/>마스터 push]
  S5 --> S6[6 구동·검증<br/>runner가 AC 측정<br/>head가 바뀌면 새 worktree]
  S6 --> S7[7 QA<br/>runner 실행 + QA 판정 격리 호출]
  S7 -->|구현 결함| S3
  S7 -->|설계 빈칸| S1
  S7 -->|설계·계약 결함| S0
  S7 -->|QA 쪽 오류| S6
  S6 -.->|재QA: 시나리오 전체 재실행<br/>묶음 원본 diff 비고 결과 같으면 판정자 재사용| S7
  S7 -->|범위 밖 기존 버그| BF[별도 bugfix issue<br/>이번 원장은 계속]
  S7 -->|QA 반려 상한 넘음| HU{사용자에게}
  S7 -->|QA 통과| S7b[인수인계서·영역 산출물<br/>판정 head로 쓰고 반론자 격리 리뷰]
  S7b -->|draft_gate.py exit 0| S8{8 사람이 merge<br/>결과 데모 → 첫 문서 MR → depends_on 순서 → 두 번째 문서 MR}
  S8 --> MV[merge 뒤 검증<br/>verify·AC ID 검사, 실패면 bugfix]
  MV --> S9[9 회고·승격<br/>어긴 지시문은 관찰 파일, 3문 채운 것만 승격<br/>세 번째 문서 MR] --> H9{사용자 승인<br/>원문 삭제 확인 표 포함}
  H9 --> DEL[.runs/slug/ 전체 삭제]
```

단계가 끝날 때마다(경계 0, 1, 2, 3~5, 6~7, 8, 9) 마스터가 기록 비용 표에 그 단계 비용과 누적을 적고 착수안 비용 상한과 대조한다. 누적이 상한을 넘으면 예외 `비용 상한 초과`로 멈추고, 사용자가 계속하라고 하면 새 상한을 정해 원장 계획 변경 표에 행을 더한다(그림에는 그리지 않음, 원본은 [기록 템플릿](../../../../milestone/templates/milestone-log.md)). 시안이 필요한 일은 마스터가 [디자이너](../../../../agents/designer.md)에게 시안 버전 폴더 경로·화면 설계를 넘기고, 끝나면 `walkthrough` 역할을 격리 호출로 부른다(아래 시안 도구 그림).

7단계 결함 원인별 판단 기준은 [결함이 나왔을 때](../../../../milestone/stages/6-7-verify.md#결함이-나왔을-때)가 원본이다.

Draft 게이트 한 번 돌리기(`--from-snapshot`이면 받기 없이 그 스냅숏으로 판정하고, 같은 스냅숏이면 같은 출력). 형식과 head 일치만 보고 증거 내용·링크가 가리키는 곳·사용자 문구 진위는 보지 않는다(조건 원본 [F-PL-03](../F-PL-03.md) 3.3.5·10.1, 원장 스키마 [F-PL-11](../F-PL-11.md) 3.4, G7 증거 칸 [F-PL-12](../F-PL-12.md) 3.3):

```mermaid
flowchart TD
  A[draft_gate.py] --> S0{"host·group·ledger_repo<br/>(또는 --host·--ledgers-in) 있음?"}
  S0 -- 아니오 --> X
  S0 -- 예 --> B[glab api GET<br/>MR · 닫는 issue · 원장 · 문서 MR 목록]
  B --> C{이 MR 행이 갈음?}
  C -- 예 --> D0{"--clone 있음?"}
  D0 -- 아니오 --> X
  D0 -- 예 --> D["자손 MR·issue 받기<br/>depends_on 사슬 중간 issue도 받음(깊이 20)<br/>--clone에 head가 없으면 exit 2<br/>있으면 merge-base --is-ancestor"]
  C -- 아니오 --> E
  D --> E[스냅숏 저장]
  E --> SC{"원장 템플릿의 스키마 블록<br/>(원장 형식 번호)과 원장 칸 값 맞음?"}
  SC -- 아니오 --> X2[exit 2, 메시지에 허용 값]
  SC -- 예 --> F["스냅숏으로 판정<br/>G1~G15(스냅숏 판 1이면 G14·G15 건너뜀), A5는 사슬을 따라 조상 issue에 닿는지, G7은 통과 행 코드 표기·링크, G14·G15는 문서 MR 순서·Draft"]
  B -. 실패 .-> X[exit 2, 스냅숏 없음]
  F --> G{exit}
  G -- 0 --> H[Draft 해제]
  G -- 1·2 --> I[Draft 유지]
```

Draft 게이트의 문서 MR 확인과 짧은 경로. 구현 MR이 원장 있는 워크 패키지면 G14·G15(문서 MR 순서), 원장 없는 흐름 밖 MR이면 `--short-path`(S1~S5)로 판정한다(원본 [F-PL-22](../F-PL-22.md), [F-PL-21](../F-PL-21.md), 규칙 [짧은 경로](../../../../milestone/short-path.md)):

```mermaid
flowchart TD
  M[마스터가 연 흐름 밖 구현 MR] --> Q1[고치기 전 QA 시나리오를 issue 댓글로 올림<br/>첫 커밋·첫 push보다 앞서야 함 S3]
  Q1 --> FX[고침 → Draft MR]
  FX --> RN[실행자: MR head 작업 트리에서 시나리오 실행]
  RN --> CR[코드 리뷰 격리 호출<br/>리뷰 head·모델 기록 S5]
  CR -->|head 바뀜| RN
  CR --> QJ[QA 판정 격리 호출 S2]
  QJ --> BL[MR 본문 짧은 경로 블록 다섯 줄 S1]
  BL --> GT["draft_gate.py --short-path<br/>(원장이 있으면 거부)"]
  GT -->|exit 0| DR[Draft 해제]
  GT -->|exit 1·2| KP[Draft 유지, 고치거나 사용자에게]
```

화면 QA(6·7단계). 띄우기 조건(worktree, 빈 포트, 덮어쓰기 허용 목록, PID 대조)은 화면 여부와 무관하게 6단계 구동 전체에 적용하고, 첫 화면·조합 관찰은 화면이 있을 때 한다. 실행자가 평가할 head의 worktree를 직접 만들어 README대로 앱을 띄우고 `screen_qa.py`로 잰다(원본 [F-PL-20](../F-PL-20.md), 규칙 [화면 QA](../../../../milestone/screen-qa.md)):

```mermaid
flowchart TD
  W[실행자: head worktree 만들기<br/>사용자 폴더·포트 앞뒤 대조] --> UP[README 명령으로 띄움<br/>빈 포트·허용 목록 네 항목만 덮음]
  UP --> LS{LISTEN PID가 띄운 것?}
  LS -- 아니오 --> ST[멈춤, 요청 안 보냄]
  LS -- 예 --> FS[first-screen<br/>오버레이·콘솔·예외·HTTP 오류]
  FS --> CB[combos: 조합 표에서 전수 또는 쌍 전부, 상한 64]
  CB -->|상한 초과| ST2[exit 1, 사용자에게]
  CB --> CT[마스터: 원장 비용 칸 확인<br/>넘길 것 같으면 실행 전 멈춤]
  CT --> OB[observe: 조합마다 새 페이지로 관찰]
  OB --> EV[줄·PNG를 실행 폴더에 남김]
  EV --> QJ2[QA 판정 격리 호출<br/>양성 대조·전체 관찰 확인]
  QJ2 --> DN[띄운 PID만 내리고 worktree 지움]
```

판단 역할 한 번 부르기(격리 호출과 요약 회의록). 응답·재확인·판정 그림은 [리뷰 지적 처리](../../../../milestone/review.md#깨끗한-라운드와-단계-판정)에 있다:

```mermaid
flowchart TD
  A[마스터: 판단 역할을 부름] --> B{격리 호출 대상?<br/>반론자 · 4단계 리뷰어 · 7단계 QA 판정}
  B -- 아니오 --> D1[직접 읽기<br/>데이터 규칙 요약을 지시문에 넣음]
  B -- 예 --> C1[workspace 밖 빈 폴더 만들기]
  C1 --> C2{그 폴더와 위쪽에<br/>툴 지시 파일 있음?}
  C2 -- 있음 --> C1b[다른 위치에 다시 만듦] --> C2
  C2 -- 없음 --> C3[단계별 자료만 복사<br/>역할 파일·common.md·근거 정의·제약·데이터 규칙 요약<br/>규칙 사본 12,000자 이하]
  C3 --> C4[council-isolated 등 툴별 수단으로 부름]
  C4 --> C5{도구 호출 경로가<br/>모두 자료 묶음 안?}
  C5 -- 밖을 봄 --> C6[격리 깨짐: 지적 안 씀<br/>한 번 다시 부름, 또 깨지면 사용자에게]
  C5 -- 안 --> R
  D1 --> R[출력 원문]
  R --> X{형식 맞음?<br/>지적 표 · 독립 의견 · QA 판정 표}
  X -- 아니오 --> X1[실행 안 됨: 한 번 재시도<br/>또 실패면 사용자에게]
  X -- 예 --> Y[근거 기계 기준 확인<br/>빈 근거·틀린 인용은 한 번 다시 돌림]
  Y --> Z[원문은 실행 폴더 raw/에 그대로<br/>마스터가 요약 회의록을 써<br/>문서 저장소 회의 폴더에 커밋]
  Z --> W[응답 · 재확인 · 단계 판정]
```

- 원문은 실행 폴더 `.runs/<slug>/raw/`에, 회의 폴더에는 단계마다 요약 회의록 하나를 커밋한다. 9단계 사용자 승인 뒤 `.runs/<slug>/`를 지운다. 이름·커밋 시점·삭제의 원본은 [요약 회의록과 원문](../../../../council/minutes.md)이다.
- 구현자·실행자 보고는 판단 원문이 아니다. 같은 실행 폴더에 남기고 마스터가 원장 댓글로 올린다.

커밋과 MR에서 하네스·CI가 막는 흐름:

```mermaid
flowchart LR
  K[git commit] --> P{pre-commit<br/>보호 branch · 신원 · 보호 데이터 · 큰 파일}
  P -- 걸림 --> F["커밋 거부<br/>[harness] 사유"]
  P -- 통과 --> Q{commit-msg<br/>형식}
  Q -- 걸림 --> F
  Q -- 통과 --> OK[커밋됨]
  MR[구현 저장소 MR] --> CI{MR 파이프라인<br/>영역 산출물 줄}
  CI -- 없음·형식 틀림 --> NG[파이프라인 실패<br/>merge 막힘 설정 시]
  CI -- 통과 --> MG[merge 가능]
```

시안 PNG·PPT를 만드는 순서(디자이너가 시안 버전 폴더 안에서 돌린다). 줄이기가 토큰 색을 지키는지, 크기 확인이 pre-commit과 같은 설정 키(`[data] max_file_mb`)를 읽는지만 코드가 보장하고(MB를 바이트로 바꾸는 식은 `_config.py`와 `pre_commit.py`에 따로 있고 공용 함수로 묶이지 않았다, 후속 과제), 시안이 읽기 좋은지는 보지 않는다:

```mermaid
flowchart TD
  A[shoot.py 버전 폴더] --> B[화면마다 PNG 찍기]
  B --> C{"--raw?"}
  C -- 예 --> C1[줄이기 전 PNG를 png-raw/에 저장]
  C -- 아니오 --> D
  C1 --> D[shrink.py: 256색으로 줄임<br/>src/*.css 토큰 색 중 PNG에 있는 색은 같은 RGB로 고정]
  D --> E[화면마다 보존 색 n개 또는 보존 색 없음 한 줄]
  E --> F[build-deck.js: PNG + 내용 → PPT]
  F --> G["size_check.py: PPT 크기를 [data] max_file_mb와 견줌"]
  G -- "이하, 또는 설정·키 없음·0" --> OK[exit 0]
  G -- 넘음 --> NG[exit 1, 안내]
  G -- "파일·설정 못 읽음, 값이 숫자 아님, python3 못 띄움" --> ER[exit 2]
```

산출물을 만들 때 스크립트가 주고받는 순서(두 번째 문서 MR의 단위 테스트 행, 세 번째 문서 MR의 추적표). 스크립트는 값을 이어 붙일 뿐이고, 붙이기 전 값 검사는 마스터가 한다.

```mermaid
sequenceDiagram
  participant M as 마스터
  participant R as 실행자
  participant T as trace.py
  participant A as ac_ids.py
  participant G as draft_gate.py
  participant D as 문서 저장소
  M->>R: 판정 head worktree에서 verify 실행을 맡김
  R-->>M: 원출력 파일 (4-저장소-회차-sha7.verify.log) 와 AC ID 검사 표
  M->>T: unit-tests --issue --verify-log --sha --repo --ledger
  T->>A: 표 읽기(section_table, MR별 판정 head 표 포함), 결과 줄 세기, 평가
  A-->>T: 통과 / 실패 / 뺀 것 / 결과, MR별 판정 head 행
  T->>G: 원장 형식 줄과 판정 표 읽기(read_verdicts)
  G-->>T: 판정, 판정 head
  T-->>M: 행 (AC ID, 테스트 이름, 기준 SHA, 재현 명령, 결과 줄, 결과) 와 exit
  M->>M: 값 검사 (기준 SHA = 원장 SHA, 결과 줄 = AC ID 검사 표)
  M->>D: unit-tests.md 결과 표에 행을 붙임
  M->>T: build --design --ledger --clone --out
  T->>T: merge commit 속 테스트 이름을 git으로 읽어 AC마다 한 행
  T-->>M: 추적표 (표지 사이를 고침)
  M->>T: build --out 문서 --check
  T-->>M: exit 0 이면 같음, 1 이면 다른 첫 행
  M->>D: 추적표 포함 세 번째 문서 MR 올림
```

마스터가 봇 토큰으로 GitLab에 쓰는 순서(0단계 확인과 쓰기 명령 하나). 토큰은 명령마다 키체인에서 꺼내고 파일·본문·로그에 남기지 않는다.

```mermaid
sequenceDiagram
  participant M as 마스터
  participant U as user.toml
  participant K as macOS 키체인
  participant GL as GitLab
  M->>U: agent_token_item 읽기
  alt 항목 이름이 없거나 견본 그대로
    M->>M: 사람 계정으로 진행, 기록 0절에 서버 강제 없음을 적음
  else 항목 이름 있음
    M->>K: 항목 이름으로 토큰 꺼내기
    K-->>M: 토큰 (비면 멈춤)
    M->>GL: glab api user, members/all, protected_branches (GET)
    GL-->>M: username, access_level, 보호 branch merge·push 수준
    alt access_level 40 이상, 또는 username이 사람 계정과 같음, 또는 glab api user 실패
      M->>M: GitLab 쓰기·push를 하지 않고 사용자에게 올림 (사람 계정으로 대신 진행하지 않음)
    else access_level 30 이하이고 사람 계정과 다른 username
      opt 보호 branch 중 merge·push가 40 미만인 것이 있음
        M->>M: 기록 0절에 적고 그 branch에는 서버 강제가 적용되지 않는다고 사용자에게 알림 (쓰기는 계속)
      end
      M->>GL: 쓰기 명령마다 토큰을 그 명령에만 주고 issue, 댓글, MR, push
      GL-->>M: 작성자는 봇, 40 이상인 보호 branch의 merge·push는 거부
    end
  end
```

계획 층(0~9 밖). 사람 지점은 계획 컨펌, 문서 MR merge, GitLab 날짜·닫기 승인(⚠), 받아 쓰기 뒤 착수안 컨펌이다.

```mermaid
flowchart TD
  MP[사용자: 마스터 플랜] --> DR["다음 판 초안<br/>plan.py check --draft --base"]
  DR --> DF["plan.py diff 변경 목록"] --> HC{사용자 컨펌}
  HC --> CF["confirm 문구 → plan.py check → 문서 MR"] --> HM{사람 merge}
  HM --> WB["wbs.py build --previous<br/>새 xlsx"]
  HM --> GP["plan.py gitlab plan<br/>반영 안"] --> GA["plan.py gitlab apply<br/>만듦·원장 표시"]
  GA -->|"날짜·닫음"| HA{⚠ 승인 문구}
  HA --> GA2["apply --approved"]
  GA --> PL["plan.py pm-link<br/>로컬 PM 연결"]
  GA --> TK["0단계: plan.py takeover slug"]
  TK -->|"예 / 6번만 짝 없음"| L1["L1 검토 + 착수안 → 0~9"]
  TK -->|아니오| CO["단계 고르기, 아니오 조건 질문만"]
  TK -->|"이미 당김"| CT["이어서 slug 안내"]
```

새 과제 초기 셋팅(0~9 밖, 셋팅 스킬 `init`). 사람 지점은 질문 답과 쓰기 계획 승인이다. 시작 못 함 조건과 줄 글자의 원본은 [F-PL-24](../F-PL-24.md)·[F-PL-26](../F-PL-26.md) 3절이고, 아래는 판정 head 코드의 순서다. 2회차도 파일·hook 단계를 다시 돈다(있는 파일은 `건너뜀`, 견본과 다른 파일은 `다름`). 사람 승인은 스킬 절차이고, 도구는 2회차에 받은 승인 값을 다시 계산한 값과 비교만 한다.

```mermaid
sequenceDiagram
  participant 사용자
  participant S as 스킬 init (마스터)
  participant T as tools/init (init.py 외 모듈)
  participant H as harness/install.py
  participant HO as 호스트 (glab·gh 로그인)
  사용자->>S: /project:init
  S->>사용자: workspace·문서 폴더·Plugin 후보, project.toml이 없으면 과제 설정 값, user.toml이 없으면 담당자
  S->>T: 1회차 --workspace --answers 답 파일 --report 새 경로
  T->>T: 시작 조건 검사 (어긋나면 한 줄과 exit 2, 만듦 0)
  T->>T: project.toml(없을 때) → 저장소마다 견본 문서·양식 만듦·건너뜀·다름 → 개인 설정
  T->>H: project.toml 경로로 한 번
  H-->>T: exit (0이 아니면 실패 install.py exit n)
  T->>T: 저장소마다 core.hooksPath·project.config를 다시 읽어 같은 파일이면 연결, 아니면 실패
  T->>HO: 인증·계정·라벨·기본 branch·dev·보호·트리·셋팅 issue·MR GET (쓰기 0)
  T-->>S: 끝 보고(표준 출력 = --report 파일): 쓰기 계획 줄과 승인 값
  alt 계획 줄 없음 (승인 값 없음)
    S-->>사용자: 원격에 할 일 없음, 2회차 없음
  else 승인
    S->>사용자: 쓰기 계획 줄을 그대로 보이고 승인을 물음
    S->>T: 2회차 --approve 승인 값 --report 새 경로
    T->>HO: 다시 계산한 값이 같을 때만 쓰기 (라벨, 저장소마다 dev·기본 branch·보호, 셋팅 issue·MR)
    T->>T: 같을 때만 첫 커밋·셋팅 branch 커밋·push (merge는 하지 않음)
  else 거절
    S->>사용자: 쓰기 계획 줄을 그대로 보이고 승인을 물음
    S-->>사용자: 2회차 없이 끝(원격 일은 사람 몫)
  end
  S-->>사용자: 끝 보고의 사람 몫, 셋팅 MR은 사람이 merge
```

셋팅 도구의 호스트 단계 분기(실패 줄이 있으면 끝에 exit 1):

```mermaid
flowchart TD
  A["호스트 인증 확인"] -->|실패| N1["조회 미확인 (인증 없음)<br/>사람 몫, 쓰기 계획 없음"]
  A -->|통과| B["GitLab만: GET groups/그룹"]
  B -->|"HTTP 404"| N2["GitLab 조회 미확인 (그룹 없음)<br/>사람 몫"]
  B -->|그 밖의 실패| F1["실패 그룹 조회"]
  B -->|"성공, GitHub은 바로"| C["GET user"]
  C -->|계정 못 읽음| F3["실패 호스트 계정 조회"]
  C --> D["라벨·저장소 상태 GET"]
  D -->|"라벨 조회 실패"| F2["실패 라벨 조회, 라벨 줄 없이 계속"]
  D -->|"저장소 읽기 실패"| F4["실패 조회 저장소, 그 저장소는 계획에서 뺌"]
  D -->|"보호 조회 실패"| F5["실패 보호 저장소, 그 저장소는 계획에서 뺌"]
  D --> E["쓰기 계획 줄과 승인 값"]
  E --> K{"--approve 값 =<br/>다시 계산한 값?"}
  K -->|"없음"| P["쓰기 0"]
  K -->|다름| X["승인과 다름, 쓰기 0, exit 1"]
  K -->|같음| W["쓰기"]
```

쓰기(2회차)는 라벨을 먼저(GitLab은 그룹 한 번, GitHub은 저장소마다) 하고 저장소마다 아래 순서로 한다. 한 단계가 실패하면 그 저장소의 나머지는 `사람 몫 <저장소>: <남은 단계>`로 남기고 다른 저장소는 계속한다.

```mermaid
flowchart TD
  F{"계획 때 로컬 HEAD 없음?"} -->|예| FC["main으로 첫 커밋 → push<br/>이 저장소는 셋팅 MR 없음"] --> D
  F -->|아니오| D{"원격 dev 있음?"}
  D -->|없음| DC["dev 만들기"] --> B
  D -->|있음| B{"기본 branch = dev?"}
  B -->|아니오| BC["이전 값·되돌리기 줄 → 기본 branch를 dev로"] --> P
  B -->|예| P["보호 안 됨인 protected_branches 보호"]
  P --> M{"계획 때 커밋 있음, 그리고<br/>셋팅 대상 파일 또는 열린 셋팅 issue?"}
  M -->|예| I["셋팅 MR: issue → branch·커밋·push → MR, merge 안 함"]
  M -->|아니오| E["끝"]
```

셋팅 MR의 커밋은 작업 트리에 셋팅 대상 파일의 새 파일 말고 다른 변경이 없고, 지금 branch가 보호 branch나 셋팅 branch일 때만 한다. 아니면 `사람 몫 <저장소>: 작업 트리 정리 뒤 다시 부름`을 내고 커밋하지 않는다(앞 단계와 셋팅 issue는 이미 함). 계획 때 로컬 커밋이 없던 저장소(첫 커밋을 한 저장소)는 셋팅 대상 파일이 첫 커밋에 들어가므로 셋팅 MR을 하지 않는다.

pre-commit의 branch 이름 검사(`work_types.py`): `pre_commit.py`가 보호 branch를 먼저 막고, 이어서 지금 branch가 `<유형>/<issue 번호>-<계정>`인지 본다(계정 칸은 비교하지 않음). HEAD 없음·detached HEAD·merge·cherry-pick·revert·rebase 중이면 검사하지 않고, 어긋나면 stderr 한 줄과 exit 1이다.

하네스 설치 스크립트(`install.py`)의 걸기·풀기. 셋팅 도구와 사람이 같은 스크립트를 부른다:

```mermaid
flowchart TD
  I["install.py project.toml [--remove]"] --> R{"repos의 저장소에 .git 있음?"}
  R -->|없음| SK[건너뜀 줄]
  R -->|걸기| Q{"project.previousHooksPath 있음?"}
  Q -->|있음| SET["core.hooksPath = 이번 하네스, project.config = 설정 경로"]
  Q -->|없음| C{"지금 로컬 core.hooksPath가<br/>이번 하네스와 같은 폴더?"}
  C -->|같음| SET
  C -->|"다르거나 없음"| SAVE["이전 값을 JSON으로 저장<br/>(없었으면 null)"] --> SET
  R -->|"풀기 --remove"| U{저장한 값}
  U -->|"없음 또는 null"| UN[core.hooksPath 지움]
  U -->|문자열| RS[그 값으로 되돌림]
  U -->|그 밖| BAD["실패: 저장소 (project.previousHooksPath 값이 잘못됨)"]
  UN --> UP[project.config와 저장 키 지움]
  RS --> UP
  SET -.->|"git config 실패"| FL["실패: 저장소 (git config exit n)<br/>다음 저장소는 계속, 끝에 exit 1"]
  UP -.->|"git config 실패"| FL
```

격리 호출의 자료 묶음을 만드는 순서.

```mermaid
sequenceDiagram
  participant M as 마스터
  participant B as bundle.py
  participant I as council-isolated 등 판단 역할
  M->>B: --out 새 폴더 --rule --file --asset PNG (--limit-approved)
  B->>B: 위쪽 지시 파일, 빈 규칙 사본, 사본 이름 겹침, 규칙 사본 합 검사
  B->>B: --asset은 확장자 .png, 보호 데이터 규칙(pre_commit), 장수·바이트 상한 검사
  alt 모두 통과
    B-->>M: exit 0, 사본과 copies.txt, 규칙 사본 합
    M->>I: 자료 묶음 경로와 역할, 단계를 넣어 부름
    I-->>M: 판단 원문 (첫 줄에 읽은 파일 목록)
  else 조건 어긋남 또는 입력 오류
    B-->>M: exit 1 또는 2, 만든 폴더를 지움
  end
```

Plugin 규칙 파일을 바꾸는 변경에서 마스터가 읽는 양을 재는 순서(`stage_read.py`). 규칙 문장이 맞는지, 실제로 그 파일만 읽었는지는 보지 않는다:

```mermaid
flowchart TD
  A[stage_read.py --root] --> B{"README 단계 파일 표·분량 예산,<br/>stage_read.toml, STRUCTURE.md 개념 표 읽힘?"}
  B -- 아니오 --> X[exit 2]
  B -- 예 --> C["컨텍스트마다 목록 만들기<br/>마스터: README + 단계 파일 + 함께 읽음 줄 + 입구 SKILL.md<br/>역할: 역할 파일 + 함께 읽음"]
  C --> D["빠진 것: 컨텍스트 개념의 원본 파일이 목록에 없음<br/>안 쓰는 것: 개념이 안 겹치는 파일<br/>중복: 40자 이상 같은 줄"]
  D --> E["상한: 마스터·늘 읽힘은 README 분량 예산,<br/>역할은 bundle.RULE_LIMIT"]
  E --> F{모두 0이고 상한 안?}
  F -- 예 --> OK[exit 0]
  F -- "상한만 넘음, --limit-approved 있음" --> OK
  F -- 아니오 --> NG["exit 1 (빠진 것·안 쓰는 것·중복·개념 없음·예외 필요)<br/>없는 파일·설정 불일치는 exit 2"]
```

## 4. 인터페이스

저장소 사이 입출력 계약(`[docs] contracts`)은 없다. 스크립트의 입력과 출력 형식은 각 머리말과 명세가 원본이다.

| 대상 | 입력과 출력 | 원본 |
| --- | --- | --- |
| `ac_ids.py`, `draft_gate.py` | issue·원장·`verify` 원출력 → 표와 exit 0·1·2. `ac_ids.py --issue-only`는 issue만 보고 exit 0·2, Draft 게이트 A5는 `depends_on` 사슬을 따라감 | [F-PL-03](../F-PL-03.md) (10.1 A5 사슬, 10.2 issue만 검사) |
| `bundle.py` | 규칙 사본·자료·이미지 자산(`--asset`) → 자료 묶음 폴더와 `copies.txt` | [F-PL-03](../F-PL-03.md) 9.2, 10.3 |
| `screen_qa.py` | 주소·시나리오 파일(조합 표, 로그인 표) → `first-screen …` 줄, `combos.txt`, 조합별 관찰 줄과 PNG, exit 0·1·2 | [F-PL-20](../F-PL-20.md) |
| `draft_gate.py --short-path`, `--ledger-file` | MR 본문 블록·issue 댓글·리뷰 댓글·MR 커밋·push 이벤트·원장 목록(GitLab 읽기) → 실패 줄 `(S1)`~`(S5)`, 원장 본문 파일 → 칸 형식 오류 줄, 문서 MR 목록 → G14·G15 | [F-PL-21](../F-PL-21.md), [F-PL-22](../F-PL-22.md) |
| `scenario_ctrl.py` | QA 시나리오 파일 → 걸린 행 줄과 exit 0·1·2 | [F-PL-06](../F-PL-06.md) 9.1·9.2 |
| `shoot.py`, `shrink.py`, `size_check.py`, `build-deck.js` | 시안 폴더 → PNG(`--raw`면 `png-raw/`도)·PPT, 파일 → 크기 대조와 exit 0·1·2 | [F-PL-13](../F-PL-13.md) 9.2 |
| `trace.py` | 명세·QA 시나리오·원장·merge commit → 추적표, `verify` 원출력 → 단위 테스트 행 | [F-PL-07](../F-PL-07.md) 3.5·3.6 |
| `draft_gate.py` 원장 스키마 | 원장 템플릿 머리 주석 `스키마 <형식 번호>:` 블록 → 칸 값 목록, 어긋나면 exit 2 | [F-PL-11](../F-PL-11.md) 3.4, G7은 [F-PL-12](../F-PL-12.md) 3.3 |
| `stage_read.py` | 단계 파일 표·`함께 읽음` 줄·`stage_read.toml`·`STRUCTURE.md` → 컨텍스트별 결과와 exit 0·1·2 | [F-PL-11](../F-PL-11.md) 3.5 |
| `fixed_tag.sh` | `[plugin] fixed_tag`, `project` 태그·HEAD, Claude Code 설치 기록 → 한 줄 `판 고정: …`과 exit 0·1 | [F-PL-11](../F-PL-11.md) 3.7 |
| `plan.py check`·`diff` | 계획 파일(TOML) → 오류 줄 `<키>: <사유>` 또는 `이상 없음`, 변경 목록, exit 0·1·2 | [F-PL-14](../F-PL-14.md), [계획 파일 계약](../../../contracts/plan.md) |
| `wbs.py build` | 계획 파일·WBS 틀·활동 행·이전 WBS → 새 xlsx와 `만듦`·`보존` 두 줄, exit 0·1·2 | [F-PL-15](../F-PL-15.md) |
| `plan.py gitlab plan`·`apply` | merge된 계획 판·그룹 마일스톤·원장 → 동작 줄과 합계, GitLab 쓰기, exit 0·1·2 | [F-PL-16](../F-PL-16.md) |
| `plan.py pm-link` | merge된 계획 판·그룹 마일스톤 id·로컬 PM → 연결 줄과 합계, exit 0·1·2 | [F-PL-17](../F-PL-17.md), [PM 연결 계약](../../../contracts/pm-link.md) |
| `plan.py takeover` | slug → 판정 여덟 줄, exit 0·1·2·3 | [F-PL-18](../F-PL-18.md) |
| `init.py` | 답 파일·과제 설정·견본·호스트 GET → 만든 파일, 끝 보고 줄(표준 출력과 `--report` 파일), 쓰기 계획 줄·`승인 값:`, 승인 값이 같을 때만 호스트·git 쓰기, exit 0·1·2 | [F-PL-24](../F-PL-24.md), [F-PL-26](../F-PL-26.md) 3.3~3.7 |
| `init.py --check` | workspace·과제 설정 → `셋팅 안 됨 <저장소>: …` 줄 또는 `셋팅 됨`, exit 0·2·3. 읽기만 함 | [F-PL-26](../F-PL-26.md) 3.8 |
| `work_types.py` (pre-commit) | 지금 branch 이름 → exit 0, 또는 stderr 한 줄과 exit 1 | [F-PL-26](../F-PL-26.md) 3.9 |
| `harness/py` | 인자 → Python 3.11 이상으로 실행, 못 찾으면 exit 127 | [F-PL-26](../F-PL-26.md) 3.10 |
| `install.py` | `project.toml` → 저장소 로컬 git 설정(`core.hooksPath`·`project.config`·`project.previousHooksPath`), `연결:`·`해제:`·`건너뜀:`·`실패:` 줄, exit 0·1 | [영역 설계 F-PL-25 행](../README.md#2-기능-목록) |
| 과제 설정 | `project.toml`을 읽음 | [project.toml](https://gitlab.am.micube.dev/ai-group/ai-intelligent/hyunwoo/doc/-/blob/dev/project.toml) |

## 변경 이력

영역의 merge 기록 원본이다.

| 날짜 | 변경 (기능 추가·수정·삭제, 구성·흐름) | 고친 절 | MR |
| --- | --- | --- | --- |
| 2026-12-07 | F-PL-26 과제 체계 셋팅(init의 호스트 자동 판정, 승인 값 하나로 원격 쓰기, `--check`, `tools/init`이 한 파일에서 모듈 여섯으로, 이슈·MR 양식 견본, pre-commit branch 이름 검사 `work_types.py`, Python 실행기 `harness/py`, 입구 스킬 셋팅 검사 문장, Git 절차 호스트 공통, 견본 `protected_branches`에 `dev`). F-PL-24의 라벨만 쓰기·승인 인자 셋·커밋 안 함을 갈음. CP-30·31 | 기준, 2, 3, 4 | project!51 (판정 head 301dde2) |
| 2026-12-02 | F-PL-24 새 과제 초기 셋팅(셋팅 스킬 `init`, 도구 `tools/init/init.py`, 과제 문서 견본 `templates/docs`·`repo`, 헌법 시작 순서 1번 예외, README "새 과제에 붙이기"를 스킬로 줄임, `STRUCTURE.md` L2·`템플릿` 행, `user.toml`·`rules/git-workflow.md`의 README 번호), F-PL-25 `install.py` 결함(이전 로컬 hook 경로 보존·복원, git 설정 실패 줄·exit 1)·매니페스트 0.10.0. 산출물 리뷰 r1 반영(회차별 끝 보고, 라벨 0개 분기, 라벨 검색 첫 페이지 한계, 작업 지도 조건, 결정 노드 따옴표) | 기준, 2, 3, 4 | project!49, !50 (판정 head 29059d4, !49는 갈음) |
| 2026-12-01 | F-PL-20 화면 QA 도구(`tools/screen-qa/`: 첫 화면·조합 고르기·조합 관찰, 같은 경로 성질의 worktree에서 띄우기, 화면 조합 표), F-PL-21 흐름 밖 merge 전 QA 짧은 경로(`milestone/short-path.md`, `draft_gate.py --short-path` S1~S5, hotfix 사후 QA), F-PL-22 원장 쓰기 전 검사(`draft_gate.py --ledger-file`·`--issue`, 원장 칸 형식 강화), Draft 게이트 판정의 흡수한 issue 안내와 `흡수:` 줄, 문서 MR 시점 G14·G15, 환경 제약 판정(0·1단계 기록 표), 설정 못 찾을 때 찾아본 경로를 보이는 `_config`, `bundle.py --file` 비UTF-8 바이트 복사, 격리 호출 짧은 경로 묶음, 실행자가 worktree를 만들고 지움(WT-NFD는 한글 경로 worktree를 지우는 절차, [Git 절차](../../../../rules/git-workflow.md#worktree-지우기-wt-nfd)) | 기준, 2, 3, 4 | project!45, !46, !47, !48 (판정 head 2dc8a3d) |
| 2026-11-29 | 계획 층(planning-layer): F-PL-14 계획 파일 검사·변경 목록(`plan.py check`·`diff`)과 계획 규칙·스킬 `plan`·견본 `plan.toml`, F-PL-15 WBS 엑셀 도구 `wbs.py build`, F-PL-16 GitLab 반영(`plan.py gitlab plan`·`apply`), F-PL-17 로컬 PM 연결(`plan.py pm-link`), F-PL-18 0단계 받아 쓰기(`plan.py takeover`, `0-intake` 절), F-PL-19 보이는 낱말 "워크 패키지"(`project/` md, 경로·식별자는 그대로), 견본 `[plan]`·PM 로그인 항목, `STRUCTURE.md` I7·K3 | 기준, 2, 3, 4 | project!39, project!40, project!41, project!42, project!43 (판정 head 029aa8a, !40은 39e1eb8) |
| 2026-11-24 | F-PL-03 개정(A5가 `depends_on` 사슬을 따라감, `ac_ids.py --issue-only`, `bundle.py --asset`과 보호 데이터 규칙 공용화), F-PL-06 개정(QA 시나리오 없음 행 표지와 `scenario_ctrl.py`), F-PL-05·F-PL-12 개정(0단계 착수안에 일정·비용 상한, 그룹 마일스톤 날짜 고정, 단계 끝 비용 대조와 `비용 상한 초과` 멈춤), F-PL-10 개정(head가 바뀌면 새 worktree, 자기가 띄운 프로세스만 내림), F-PL-13 개정(디자이너 에이전트 `designer`, 과업 워크스루 역할 `walkthrough`, 시안 색 보존 줄이기 `shrink.py`·`shoot.py --raw`, PPT 크기 확인 `size_check.py`, 겹쳐 뜨는 패널 안 배치 대조), 강제 장치 표 14행 | 기준, 2, 3, 4 | project!35, project!36, project!37 (판정 head 806f382, 69e388a, 8c03bb7. 리뷰 r1 반영) |
| 2026-11-21 | F-PL-11 구조와 변경 관리(`STRUCTURE.md`, 읽는 양 검사 `stage_read.py`·`stage_read.toml`, 판 고정 대조 `fixed_tag.sh`, Draft 게이트가 원장 스키마를 템플릿 스키마 블록에서 읽음, 관찰 파일, 강제 장치 표 13행), F-PL-12 진행 방식(입구 스킬 `intake`·`design`·`run`·`close`, `milestone` 축소, 2~7단계 멈춤 목록, 결과 데모, G7 증거 칸, 주제 파일 `deliverables`·`draft-gate`·`parallel`·`tool-check`로 재배치), F-PL-13 품질 축·UX 기준서·디자이너 역할·`ui-mockup` 순서와 장면 ID·v0 구조 절, bugfix(QA 시나리오 쓰기·판정 호출 방식, AC ID 형식 메시지, `install.py --help`, `brief` 안내를 `intake`로) | 기준, 2, 3, 4 | project!31, project!32, project!33, project!34 (판정 head a86f80a) |
| 2026-11-20 | 통합 테스트 스킬(`integration-test`), 0단계 입력 brief 선행, 마스터 GitLab 쓰기·push의 키체인 봇 토큰 경로(서버가 막는 것과 지시문 구분, 못 꺼내면 멈춤), 구현자 관점 체크리스트 점검 | 1, 2, 3 | project!30 (판정 head 7d5a1e9) |
| 2026-11-20 | 산출물 문서 구조: 요구 쪽 5종과 구현 결과 쪽 6종 템플릿, 단위 테스트 행·추적표 스크립트 `trace.py`, 요구사항 ID `REQ-<번호>` | 1, 2, 3 | project!29 (판정 head 879b5f1) |
| 2026-11-20 | 회고 승격: 격리 자료 묶음 스크립트 `bundle.py`, Draft 게이트 G14·G15(원장 일감 표 `상태`·`MR` 칸 값), 면제 선택지 표시, 1단계 순환 AC 금지, 강제 장치 표 행 추가 | 1, 2, 3 | project!28 (판정 head 0dd6191) |
| 2026-11-19 | F-PL-06 merge 전 영역 산출물·문서 MR 셋·외부 도구 출력 줄·QA 시나리오 작성법, F-PL-03 r5 입력 오류 모두 출력 | 기준, 1, 3, 5 | project!26, project!27 (판정 head 133c989, 69c1f32) |
| 2026-11-18 | F-PL-03 AC ID 검사·Draft 게이트·C901 lint, F-PL-04 병렬 규칙·merge 뒤 검증, F-PL-05 마일스톤 원장(형식 2, 기능 원장 템플릿 삭제) | 기준, 1, 2, 3, 4, 5, 6 | project!25 → 5bf6e95, doc!33 → 6b544bc |
| 2026-11-18 | F-PL-02 Plugin 다이어트: milestone README를 공통 + 단계 파일 6개·review·backlog로, council README에서 evidence·isolation·minutes·roles/common을 분리, 판정자 묶음 축소, 요약 회의록(원문은 `raw/`, 회고 뒤 삭제), 작은 변경, 재QA 판정자 재사용, 승인 다섯 지점, 분량 예산 | 기준, 1, 2, 3, 4, 5, 6 | project!23 → 405eed1, doc!30 → 3f9b109 |
| 2026-11-17 | 처음 작성: F-PL-01 검증 장치(근거, 응답과 재확인, 실행 안 됨, 강제 장치 표시, 격리 호출과 `council-isolated`, 리뷰 원문 보존, 검토 역할 모델), F-PL-01 이전 구성(규칙, 회의체, 마일스톤, 스킬, 에이전트, 하네스, MR 본문 검사, 시안 도구) | 전체 | project!22 → 17fc7e1, doc!25 → 7e7c59e |
