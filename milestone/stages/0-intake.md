함께 읽음: [council/README.md](../../council/README.md), [meeting.md](../../council/meeting.md), [evidence.md](../../council/evidence.md), [isolation.md](../../council/isolation.md), [minutes.md](../../council/minutes.md), [templates/minutes.md](../../council/templates/minutes.md)

# 0. 안건 검토 (확정)

공통 규칙은 [마일스톤](../README.md)에 있다.

```
① 안건을 받는다
② 마스터가 단계(L1 검토·L2 검증·L3 회의, 확인 먼저·⚠ 표시)를 정해 한 줄로 밝히고 진행한다
③ 검토 결과(L3면 회의 리포트) + 착수안을 함께 올린다
④ 사용자가 컨펌한다 → 1단계
```

- ②는 [회의체 단계 고르기](../../council/README.md#단계-고르기)를 따른다. 승인된 설계·계약 안의 기능이면 L1, 사용자가 안을 가져왔으면 L2, 열린 결정이면 L3다. 저장소가 여러 개라는 이유만으로 L3로 올리지 않는다. L1이면 역할 1~2명에게 검토받고, L2·L3면 [회의 절차](../../council/meeting.md)를 따른다.
- ③의 착수안은 검토 결론을 근거로 "이렇게 하겠다"를 적는다. L3면 [리포트](../../council/templates/report.md) 마지막 절, 아니면 기록 0절에 쓴다.
- **컨펌 전에는 설계·구현 파일을 바꾸지 않는다.** 사용자가 고치면 고친 대로 진행한다.
- 컨펌하면 이 마일스톤의 문서 저장소 issue·branch(`docs/<n>-<계정>`)를 만들고(branch는 GitLab `default_branch`에서 만들고 문서 MR 대상도 그 branch다. 만들기 전에 [Git 절차](../../rules/git-workflow.md#2-기준-branch) 2절 명령으로 확인한다), 그 branch에 기록 파일을 만든다(이름은 [구조](../README.md#구조)). 기록 0절에 돌리는 `project` 커밋 SHA를 적는다.
- 그다음 그룹 마일스톤과 마일스톤 원장(계획 절)을 만든다. 순서는 [원장 템플릿](../templates/milestone-ledger.md) 머리 주석.
- 이후 단계에서 새로 정할 것(계약 신설·의미 변경 등)이 드러나면 그 자리에서 회의를 열지 않고 작업을 멈춘 뒤 0단계로 돌아간다. 마일스톤 안에서는 "올리고 계속"보다 이 멈춤이 우선이다.

## 착수안에 들어가는 것

- 결론 요약: 정해진 것, 사용자가 정해야 할 것
- 범위: 하는 것 / 안 하는 것
- 설계 대상: 새로 쓰거나 고칠 설계 문서, 다룰 기능 ID와 깊이(깊음·얕음·없음)
- 완료 조건 초안과 검증 방법: 무엇을 구동해서 무엇을 잴지
- 진행 순서와 예상 비용
- 마일스톤 `<slug>`
