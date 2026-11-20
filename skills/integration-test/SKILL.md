---
name: integration-test
description: 사용자가 개발을 다 마친 뒤 직접 부를 때만 쓴다. 마일스톤 안에서 부르지 않는다. 여러 영역(저장소)을 함께 띄워 요구사항 단위로 시험하고 결과를 `[docs] design`/`deliverables/integration-tests.md`에 절 하나로 남긴다. 사용자가 "통합 테스트 해줘", "/project:integration-test"라고 할 때 쓴다.
disable-model-invocation: true
---

# 통합 테스트

사용자가 직접 불러 여러 영역을 함께 띄워 시험한다. 마일스톤은 단위 테스트(4단계)와 기능 단위 구동·QA(6·7단계)만 하고 이 스킬을 부르지 않는다.

## 입력

- 사용자가 말한 범위(대화).
- 대상 저장소(`[workspace] repos`)와 SHA, 요구사항 정의서(`[docs] design`/`deliverables/requirements.md`), 영역별 띄우는 법(영역 `manual.md` `## 2. 운영자`). 과제 설정은 `git config project.config`, 없으면 `../docs/project.toml`.

## 진행

1. **범위 확인:** 대상 영역·저장소와 판정할 SHA(40자)를 사용자에게 확인한다. 마일스톤이 진행 중이면 그 MR은 대상에서 빼고 merge된 SHA만 쓴다고 알린 뒤 진행한다.
2. **시나리오 작성:** 시나리오마다 ID `IT-<n>`, 다루는 요구사항 ID(`REQ-<번호>`), 절차, 기대를 쓴다.
3. **실행:** [실행자](../../agents/runner.md)가 대상 SHA의 worktree로 띄우고 시나리오를 돌려 출력·스크린샷·재현 명령·SHA를 남긴다. 띄우지 못한 영역의 시나리오는 `미확인`이다.
4. **판정:** 시나리오마다 `통과` / `실패` / `미확인`. 규칙은 [7단계 QA](../../milestone/stages/6-7-verify.md#7-qa)와 같다. 증거 위치(출력·스크린샷·재현 명령·SHA)가 없으면 `미확인`이다. "없음" 관찰은 같은 방법이 있는 경우를 잡는다는 양성 대조 기록이 있어야 한다. **코드를 읽어 판정하지 않는다.**
5. **결과 문서:** `integration-tests.md`에 실행마다 절 하나 `## <YYYY-MM-DD> <범위 한 줄>`을 더한다. 머리에 환경 표(저장소, SHA 40자, 띄운 방식), 그 아래 시나리오 표 `시나리오 ID(IT-<n>) / 다루는 요구사항 ID / 절차 / 기대 / 관찰 / 증거 위치 / 판정`. 단위 테스트(`unit-tests.md`)와 섞지 않는다. 결과 문서는 문서 issue·MR로 올린다([Git 절차](../../rules/git-workflow.md)).
6. **기록:** 마일스톤 기록 8절 `통합 테스트:` 줄에 결과 문서 절 링크를 적는다. 안 했으면 `미실시`이고 통과가 아니다. 마일스톤 닫는 조건에 넣지 않는다.

## 결함이 나오면

결과 표에 적는다. 원인 저장소의 bugfix issue는 사용자에게 물은 뒤 만든다.
