함께 읽음: [council/README.md](../../council/README.md), [meeting.md](../../council/meeting.md), [evidence.md](../../council/evidence.md), [isolation.md](../../council/isolation.md), [minutes.md](../../council/minutes.md), [templates/minutes.md](../../council/templates/minutes.md), [STRUCTURE.md](../../STRUCTURE.md)

# 0. 안건 검토 (확정)

공통 규칙은 [워크 패키지](../README.md)에 있다.

해당 저장소의 [hotfix 사후 QA](../short-path.md#hotfix-사후-qa)를 확인하고, 남아 있으면 먼저 끝낸다.

**판 고정 대조:** 0단계 첫머리에 workspace 루트에서 `bash project/harness/checks/fixed_tag.sh`를 돌린다. exit 1(`다름`·`태그 없음`·`설치판 어긋남`·`설정 못 읽음`)이면 멈춘다(예외). `없음`·`같음`은 exit 0이고 진행한다.

**① 앞:** 인자가 요청서가 아니면 먼저 [brief](../../skills/brief/SKILL.md) 진행 1~5로 요청서를 만들고(초안을 보여 주고 사용자 확인, 고친 점은 요청서 "고친 이력") 저장한 경로를 ①의 안건으로 받는다. 요청서는 인자가 있는 파일의 경로이고, 그 파일이 `[docs] briefs` 아래에 있고, 첫 비어 있지 않은 줄이 `# 설계 요청서: `로 시작할 때다(셋 중 하나라도 아니면 요청서가 아니다). `이어서 <slug>`와 긴급(사용자가 운영 장애라고 말함)은 brief를 거치지 않는다. 사용자가 brief를 거부("그냥 진행")하면 다시 묻지 않고 원문을 안건으로 받는다. 사용자의 확인·거부 문구는 기록 0절 `안건` 줄에 적는다.

```
① 안건을 받는다
② 마스터가 단계(L1 검토·L2 검증·L3 회의, 확인 먼저·⚠ 표시)를 정해 한 줄로 밝히고 진행한다
③ 검토 결과(L3면 회의 리포트) + 착수안을 함께 올린다
④ 사용자가 컨펌한다 → 1단계
```

- ②는 [회의체 단계 고르기](../../council/README.md#단계-고르기)를 따른다. 승인된 설계·계약 안의 기능이면 L1, 사용자가 안을 가져왔으면 L2, 열린 결정이면 L3다. 저장소가 여러 개라는 이유만으로 L3로 올리지 않는다. L1이면 역할 1~2명에게 검토받고, L2·L3면 [회의 절차](../../council/meeting.md)를 따른다.
- ③의 착수안은 검토 결론을 근거로 "이렇게 하겠다"를 적는다. L3면 [리포트](../../council/templates/report.md) 마지막 절, 아니면 기록 0절에 쓴다.
- **컨펌 전에는 설계·구현 파일을 바꾸지 않는다.** 사용자가 고치면 고친 대로 진행한다.
- 컨펌하면 GitLab 주체 확인([Git 절차](../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명) 6절, 봇 토큰이면 `git remote get-url --push origin`이 https인지도 보고 아니면 멈춤)을 한 뒤 이 워크 패키지의 문서 저장소 issue·branch(`docs/<n>-<계정>`)를 만들고(branch는 GitLab `default_branch`에서 만들고 문서 MR 대상도 그 branch다. 만들기 전에 [Git 절차](../../rules/git-workflow.md#2-기준-branch) 2절 명령으로 확인한다), 그 branch에 기록 파일을 만든다(이름은 [구조](../README.md#구조)). 기록 0절에 돌리는 `project` 커밋 SHA와 GitLab 주체를 적는다.
- 그다음 그룹 마일스톤(컨펌한 일정으로 `start_date`·`due_date`)과 워크 패키지 원장(계획 절)을 만든다. 순서는 [원장 템플릿](../templates/milestone-ledger.md) 머리 주석. GitLab `start_date`·`due_date`는 이 값에서 바꾸지 않는다. 바뀌면 원장 계획 변경 표에 행을 더한다(0단계로 돌아가 다시 컨펌해도 GitLab 값은 그대로).
- 이후 단계에서 새로 정할 것(계약 신설·의미 변경 등)이 드러나면 그 자리에서 회의를 열지 않고 작업을 멈춘 뒤 0단계로 돌아간다. 워크 패키지 안에서는 "올리고 계속"보다 이 멈춤이 우선이다.

## 워크 패키지 받아 쓰기

판 고정 뒤 ① 전 slug에 `plan.py takeover <slug>`. 출력을 받으면 [받아 쓰기 절차](../plan.md#워크-패키지-받아-쓰기-0단계)를 읽고 따른다. 예·6번만 짝 없음은 L1. 같은 질문을 두 번 안 연다. 6번 예면 새로 만들지 않는다. PUT 전 start_date 대조. 일정 변경은 계획 갱신.

## 착수안에 들어가는 것

- 결론 요약: 정해진 것, 사용자가 정해야 할 것
- 범위: 하는 것 / 안 하는 것
- 설계 대상: 새로 쓰거나 고칠 설계 문서, 다룰 기능 ID와 깊이(깊음·얕음·없음)
- 완료 조건 초안과 검증 방법: 무엇을 구동해서 무엇을 잴지, 환경 제약 [제품 결함 판정](../screen-qa.md#5-환경-제약-판정)·bugfix issue
- 진행 순서, 일정(시작·마감), 예상 비용과 비용 상한: 날짜와 상한은 사용자가 컨펌으로 정하고, 마스터는 추정 근거(단계별 예상)를 함께 보인다
- 워크 패키지 `<slug>`
