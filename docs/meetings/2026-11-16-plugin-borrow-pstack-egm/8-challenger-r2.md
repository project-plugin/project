<!-- 8단계 영역 산출물 반론 검토 r2(재확인), 반론자 Opus 5.5(claude-opus-5-5, high 등급 안에서 비용 때문에 Fable 대신, 모델 규칙 3.10), 격리 호출(council-isolated), 자료 묶음 /private/tmp/fpl01-dlv2-eP0p(위쪽 경로 검사 0줄), OUTSIDE 0, 2026-11-17, 출력 원문 sha256 2f03270eb8aaeaa2346773fa34d1e967fd5821aa5a5e95a0351afda787014978 -->

## 출력

읽은 파일: /private/tmp/fpl01-dlv2-eP0p/role/challenger.md, /private/tmp/fpl01-dlv2-eP0p/data-rules.md, /private/tmp/fpl01-dlv2-eP0p/context.md, /private/tmp/fpl01-dlv2-eP0p/previous/challenger-r1-findings.md, /private/tmp/fpl01-dlv2-eP0p/previous/deliverables-r1.md, /private/tmp/fpl01-dlv2-eP0p/deliverables.md, /private/tmp/fpl01-dlv2-eP0p/handoff-sitemap.diff, /private/tmp/fpl01-dlv2-eP0p/rules/template-area-deliverables.md, /private/tmp/fpl01-dlv2-eP0p/rules/milestone-README-area-deliverables.md, /private/tmp/fpl01-dlv2-eP0p/area-design-v0.md, /private/tmp/fpl01-dlv2-eP0p/spec-F-PL-01.md, /private/tmp/fpl01-dlv2-eP0p/code/README.md, /private/tmp/fpl01-dlv2-eP0p/code/project-AGENTS.md, /private/tmp/fpl01-dlv2-eP0p/code/claude-plugin.json, /private/tmp/fpl01-dlv2-eP0p/code/codex-plugin.json, /private/tmp/fpl01-dlv2-eP0p/code/git-ls-files.txt, /private/tmp/fpl01-dlv2-eP0p/code/head.txt, /private/tmp/fpl01-dlv2-eP0p/code/meta-env.txt, /private/tmp/fpl01-dlv2-eP0p/code/plans-record.md, /private/tmp/fpl01-dlv2-eP0p/code/git-workflow.md, /private/tmp/fpl01-dlv2-eP0p/code/agent-council-isolated.md, /private/tmp/fpl01-dlv2-eP0p/code/agent-council-member.md, /private/tmp/fpl01-dlv2-eP0p/code/agent-implementer.md, /private/tmp/fpl01-dlv2-eP0p/code/agent-runner.md, /private/tmp/fpl01-dlv2-eP0p/code/install.py, /private/tmp/fpl01-dlv2-eP0p/code/_config.py, /private/tmp/fpl01-dlv2-eP0p/code/mr_body.py, /private/tmp/fpl01-dlv2-eP0p/code/mr-body.yml, /private/tmp/fpl01-dlv2-eP0p/code/council-README.md, /private/tmp/fpl01-dlv2-eP0p/code/milestone-README.md (1~477행, 두 번에 나눠 읽음)

격리 호출 (반론자, 8단계 영역 산출물 리뷰 r2, 재확인). 자료 묶음: /private/tmp/fpl01-dlv2-eP0p

## 이전 지적 답 (r1 #1~#11)

| r1 # | 답 | 근거 (deliverables.md 줄) |
| --- | --- | --- |
| 1 | 해소 | 40·44~47행: 회의 멤버는 A0 "직접 읽기 판단 역할"로 따로 그렸고, A0·A2 판단 원문은 M을 거쳐 "회의 폴더에 커밋"으로 D로 간다. A1은 구현자·실행자만이며 실행 폴더로 간다. milestone-README.md:40과 맞고, 231행과도 어긋나지 않는다 |
| 2 | 해소 | 255행에서 "pull하면 바뀐다"는 단정이 빠졌다. 대신 "pull한 뒤 새 세션을 열어 새 판본이 읽혔는지 확인한다", "설치 기록의 버전과 실제로 읽히는 판본이 다를 수 있다", "Codex·Antigravity의 갱신 동작은 미확인이다"라고 쓰고 기록에 링크했다. 이 내용은 plans-record.md:209("installed_plugins.json은 0.4.5 기록이 남아 있으나 스킬·에이전트는 소스 폴더에서 읽힘")와 맞는다. 확인했는데 옛 판본이면 무엇을 할지가 빠진 문제는 새 지적 N1로 따로 적었다 |
| 3 | 새 형태로 남음 (minor) | 12행, 254행, diff 39행은 고쳐졌다(Antigravity는 스킬 폴더 연결, Codex 매니페스트 미검증). 하지만 2절 구성도 36~37행에는 그대로 `T[AI 툴<br/>Claude Code · Codex · Antigravity] -->\|plugin 설치\| P`가 남아 있다. 세 툴 모두 plugin으로 설치한다고 그린 것이다. 근거: README.md:89 "저장소 `.agents/skills`를 `../project/skills`로 연결(junction)" |
| 4 | 해소 | 70행은 이제 시안 도구가 PNG·PPT를 만든다는 것을 포함한다. 110행은 "실행 코드는 하네스, MR 본문 검사(CI), 시안 도구 셋"이다. 14행 "기계가 직접 막는 것은 … 둘뿐"은 강제 장치를 말하는 문장이라 이와 충돌하지 않는다 |
| 5 | 해소 | 178행은 CP-2 자리를 "리뷰 지적 처리"(수정 2회), "결함이 나왔을 때"(QA 반려 상한), "회차, 멈춤, 이어받기"(두 상한) 세 절로 적었다. milestone-README.md:400·325·449와 맞는다 |
| 6 | 해소 | 195~200행에 원인별 분기(3·1·0·6단계, 별도 bugfix, 반려 상한 → 사용자)를 그렸다. 206행은 원본 [결함이 나왔을 때]에 링크한다. milestone-README.md:315~319의 "돌아가는 곳" 칸과 맞는다 |
| 7 | 해소 | 106행의 할 일은 "판정을 다시 부를지, 다른 방법으로 볼지 정한다"이고, 보이는 것에 "마스터가 사용자에게 올림"이 더해졌다. milestone-README.md:297과 맞는다 |
| 8 | 해소 | 87행은 "출력 없음, 오류, 시간 초과, 역할 파일 못 찾음, 형식 불일치"다. spec-F-PL-01.md:108과 맞는다 |
| 9 | 해소 | 271~274행에 2700자 잘림, 코드 블록·HTML 주석·인용 제외, `PROJECT_PLUGIN_PATH` 없음(exit 2), Job token 허용 누락을 더했다. mr_body.py:45(TRUNCATED_NOTE)·19·60, mr-body.yml:40·24와 대조해 맞다 |
| 10 | 해소 | 26~30행 용어에 slug, AC, Draft 게이트, verify, `doc!25`·`doc#21`·`project!22` 표기를 더했다. slug 정의는 milestone-README.md:24, verify 정의는 :223과 맞는다. Draft 게이트 요약에 조건 하나가 빠진 것은 새 지적 N3로 따로 적었다 |
| 11 | 해소 | 230행은 이제 원본 [리뷰 원문 보존] 링크와 한 줄 요약뿐이다(파일 이름 패턴·branch 시점을 옮겨 적지 않았다). 174행은 줄 형식을 옮겨 적지 않고 `git-workflow.md#5-mr`과 mr_body.py 머리말을 가리킨다 |

## 새 지적

| # | 심각도 | 대상 (문서·절) | 지적 | 근거 | 확인 방법 |
| --- | --- | --- | --- | --- | --- |
| N1 | minor | deliverables.md:255 (6절 plugin 갱신) | 빠진 단계. "pull → 새 세션 → 새 판본이 읽혔는지 확인"까지만 있고, 확인해 보니 옛 판본일 때 할 일이 없다. 그런데 이 행이 링크한 기록에 따르면, 이번에 실제로 한 절차에는 `/plugin`에서 마켓플레이스·Plugin을 업데이트하는 단계가 들어 있다. 그 단계는 링크가 가리키는 절("6~7. 구동·검증, QA")이 아니라 이름이 비슷한 앞 절 "6~7. 구동·검증, QA (준비)"에 있어서, 링크를 따라가도 찾기 어렵다 | plans-record.md:200 "## 6~7. 구동·검증, QA (준비)", :203 "사용자가 `/plugin`에서 `project` 마켓플레이스·Plugin 업데이트(0.7.0) 후 세션 재시작" / :207 "## 6~7. 구동·검증, QA" | 255행에 옛 판본일 때 할 일(관찰된 `/plugin` 업데이트 → 세션 재시작)이 있는지 본다. 링크한 절 이름이 그 단계가 있는 절과 맞는지도 대조한다 |
| N2 | minor | deliverables.md:36~37 (2절 구성도) | r1 #3과 같은 내용이 구성도에 남아 있다. AI 툴 노드에 Antigravity가 들어 있는데, 이 노드에서 저장소로 가는 선의 이름이 "plugin 설치" 하나뿐이다. 같은 문서 12·254행과 맞지 않는다 | deliverables.md:12 "Antigravity는 스킬 폴더를 연결한다" / README.md:89 "저장소 `.agents/skills`를 `../project/skills`로 연결(junction)" | 구성도의 선 이름을 12행·README 툴 표 "스킬·역할" 칸과 대조한다 |
| N3 | minor | deliverables.md:28 (1절 용어 Draft 게이트) | Draft 게이트 조건을 셋으로 닫아 적었는데, 원본 3번 조건의 "MR 파이프라인(있으면)이 성공했다"가 빠졌다. 처음 보는 사람은 파이프라인이 실패해도 Draft를 풀 수 있다고 읽을 수 있다 | milestone-README.md:307 "판정한 head SHA가 MR의 현재 head와 같고, MR 파이프라인(있으면)이 성공했다" | 28행 괄호 안 조건을 milestone-README.md:303~307 세 조건과 대조한다. 또는 조건을 빼고 [Draft 게이트] 링크만 둔다 |

| 버린 지적 (의심) | 근거를 못 댄 이유 |
| --- | --- |
| deliverables.md:70 "시안 도구는 넘겨받은 시안 폴더에 PNG·PPT를 만든다"에서 출력 위치 | `tools/mockup/shoot.py`, `build-deck.js`, `tools/mockup/README.md` 사본이 없다(git-ls-files.txt에 이름만 있다) |
| deliverables.md:172의 `commit_msg.py` 동작과 `pre_commit.py` 검사 항목 | 두 스크립트 사본이 없다 |
| deliverables.md:261 "`[verify]`에 project 항목은 없다"와 `test_mr_body.py` 머리말 명령 | `project.toml`과 `harness/tests/test_mr_body.py` 사본이 없다 |
| deliverables.md:87·92·93의 `council/meeting.md`·`council/models.md`·`milestone-log.md` 링크 절과 내용 | 세 파일의 사본이 없다(milestone-README.md:406이 meeting.md "기록"을 실행 안 됨 원본으로 가리키는 것만 확인했다) |
| deliverables.md:255 "0.7.0에서 생긴 `council-isolated`" | 이전 매니페스트가 없다. spec-F-PL-01.md:187("새 파일")과 meta-env.txt:5("0.7.0에만 있는 파일, 0.4.5 cache에는 없음")가 뒷받침하지만, 0.6.0 판본을 직접 확인하지는 못했다 |

확인한 범위: 고친 판본 deliverables.md 전체(1~285행)를 r1 판본(1~266행)과 줄 단위로 비교했다. 그리고 r1 지적 11건의 대상 줄과 새로 바뀐 줄(12, 26~30, 36~48, 70, 87, 106, 110, 174, 178, 195~206, 230, 254~255, 271~274)을 code/ 사본, rules/ 템플릿·절, spec, area-design, plans-record와 대조했다. handoff-sitemap.diff 전체(SITEMAP 1행, handoff 문장 1줄·구성도 노드 1개·표 2행)는 README 툴 표와 다른 영역 행의 형식에 맞춰 보았다. code/와 다른 사실은 위 N2·N3 말고는 찾지 못했다. 원본 옮겨 적기는 r1의 215·166행 문제가 링크로 바뀌었고, 새로 생긴 곳은 N3(Draft 게이트 조건 요약) 하나다. 비밀값·고객 원본 값 노출은 없다(`CI_JOB_TOKEN`·CI 변수는 이름만 썼고, 255행 링크 경로의 계정명은 같은 영역 설계 문서가 이미 쓰는 기록 파일 이름이다). 새 상대 링크 `../../plans/kimsj-2026-11-16-plugin-borrow-pstack-egm.md`는 area-design-v0.md:59의 같은 링크와 경로가 같다. `../../../project/rules/git-workflow.md#5-mr`은 git-workflow.md의 "## 5. MR" 제목과 맞는다. 링크 대상 파일이 문서 저장소에 실제로 있는지는 저장소 사본이 없어 확인하지 못했다.
