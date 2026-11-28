함께 읽음: [council/README.md](../../council/README.md), [meeting.md](../../council/meeting.md), [evidence.md](../../council/evidence.md), [isolation.md](../../council/isolation.md), [minutes.md](../../council/minutes.md), [templates/minutes.md](../../council/templates/minutes.md), [STRUCTURE.md](../../STRUCTURE.md)

# 0. 안건 검토 (확정)

[마일스톤 공통 규칙](../README.md)

**판 고정 대조:** workspace 루트에서 `bash project/harness/checks/fixed_tag.sh`. `없음`·`같음`(exit 0)이면 진행하고 exit 1이면 멈춘다.

**① 앞:** 인자가 `[docs] briefs` 아래의 기존 파일이고 첫 비어 있지 않은 줄이 `# 설계 요청서: `로 시작하면 그 요청서를 받는다. 그 밖에는 [brief](../../skills/brief/SKILL.md) 1~5로 초안을 확인받고 고친 이력을 적어 저장한 경로를 안건으로 받는다. `이어서 <slug>`·사용자가 말한 운영 장애는 바로 진행한다. brief 거부 시 다시 묻지 않고 원문을 받는다. 확인·거부 문구는 기록 0절 안건에 적는다.

```
① 안건을 받는다
② 마스터가 단계와 확인 먼저·⚠ 표시를 한 줄로 밝힌다
③ 검토 결과(L3면 회의 리포트) + 착수안을 함께 올린다
④ 사용자가 컨펌한다 → 1단계
```

- ②는 [단계 고르기](../../council/README.md#단계-고르기)대로다. L1은 역할 1~2명 검토, L2·L3는 [회의 절차](../../council/meeting.md)를 따른다.
- ③의 착수안은 검토 결론을 근거로 L3는 [리포트](../../council/templates/report.md) 마지막 절, 나머지는 기록 0절에 쓴다.
- **컨펌 전에는 설계·구현 파일을 바꾸지 않는다.** 사용자가 고치면 고친 대로 진행한다.
- 컨펌 뒤 [GitLab 주체](../../rules/git-workflow.md#마스터의-gitlab-쓰기-자격-증명)와 [기본 branch](../../rules/git-workflow.md#2-기준-branch)를 확인한다. 봇 토큰에서 `git remote get-url --push origin`이 HTTPS가 아니면 멈춘다. 문서 issue와 `docs/<n>-<계정>` branch를 만들고 기본 branch를 MR 대상으로 둔다. 그 branch의 [기록 파일](../README.md#구조) 0절에 `project` SHA와 GitLab 주체를 적는다.
- [원장 템플릿](../templates/milestone-ledger.md) 머리 주석 순서대로 그룹 마일스톤과 원장 계획 절을 만든다. 컨펌한 `start_date`·`due_date`를 유지하고 일정 변경은 재컨펌 때도 원장 계획 변경 표에 적는다.
- 이후 새로 정할 것(계약 신설·의미 변경 등)이 드러나면 작업을 멈추고 0단계로 돌아간다.

## 워크 패키지 받아 쓰기

판 고정 뒤 ① 앞에서 slug 안건에 `plan.py takeover <slug>`를 돌린다. 그룹 포함 여덟 줄을 기록 0절 안건에 옮긴다. 요청서·일반 문장·`이어서 <slug>`와 계획 파일 설정 없음은 기존대로. 다른 exit 2와 exit 3은 멈춰 사용자에게 올린다.

- 예는 brief 없이 L1(1~2명). 착수안은 행·분리 기록의 범위와 산출물 코드, 행의 일정, 사용자가 정하는 비용 상한을 쓴다.
- 아니오는 단계 고르기대로. **같은 질문을 두 번 안 연다**. 분리 결론을 쓰고 실패한 조건만 검토한다. 조건 1·2 중 아니오가 있으면 기존대로.
- 조건 6만 짝 없음이면 예처럼 검토하고 컨펌 뒤 제목은 slug, 날짜는 행으로 생성한다. 닫힘·같은 제목 여럿은 사용자에게 올린다. 이미 당김은 0단계를 열지 않고 `이어서 <slug>`를 안내한다.
- GitLab 날짜 다름은 ⚠ 승인 뒤 `plan.py gitlab apply --approved "<사용자 문구>"`로 맞추고 다시 판정한다. 사용자가 착수안 일정 변경을 요청하면 계획 갱신 뒤 다시 판정해 바뀐 칸을 검토한다.
- 컨펌 뒤 문서 issue·원장·기록을 만든다. 조건 6이 예면 그룹 마일스톤을 새로 만들지 않는다. 원장 링크 `description` PUT 직전에 GET으로 `start_date`·`due_date`와 기본 branch 계획 행을 대조한다. 다르면 쓰기 전에 멈춰 사용자에게 올리고 위 날짜 절차를 따른다.

## 착수안에 들어가는 것

- 결론 요약: 정해진 것, 사용자가 정해야 할 것
- 범위: 하는 것 / 안 하는 것
- 설계 대상: 새로 쓰거나 고칠 설계 문서, 다룰 기능 ID와 깊이(깊음·얕음·없음)
- 완료 조건 초안과 검증 방법: 무엇을 구동해서 무엇을 잴지
- 진행 순서, 일정(시작·마감), 예상 비용과 비용 상한: 날짜와 상한은 사용자가 컨펌으로 정하고, 마스터는 추정 근거(단계별 예상)를 함께 보인다
- 마일스톤 `<slug>`
