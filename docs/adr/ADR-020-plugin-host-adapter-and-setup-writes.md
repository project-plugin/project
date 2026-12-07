# ADR-020 Plugin은 GitLab·GitHub을 원격 URL로 판정하는 어댑터로 다루고, 셋팅 도구가 승인 뒤 저장소 설정·셋팅 MR을 쓴다

- 상태: `proposed`
- 날짜: 2026-12-05 / 결정: 사용자 (0단계 착수안 컨펌, accepted는 1단계 끝 승인) / 작성: 마스터
- 근거 자료: [L2 리포트](../meetings/2026-12-05-plugin-init-layout/report.md) 2절 A·B·E·K, 5절 / [요청서](../briefs/2026-12-05-plugin-init-layout.md)
- 영향 받는 설계: [project Plugin 설계](../design/project-plugin/README.md), [F-PL-26](../design/project-plugin/F-PL-26.md), [F-PL-24](../design/project-plugin/F-PL-24.md)

## 맥락

- F-PL-24 init은 파일만 쓰고 커밋·원격 설정을 하지 않았고(3.2·3.4), glab(GitLab)만 다뤘다. GitHub 과제(digital-world)에서 문서가 코드 저장소 main 작업 폴더에 미커밋으로 남고, branch가 규칙 밖 이름으로 생겼다(요청서 3절).
- 절차 원본 `rules/git-workflow.md`는 "GitLab 기준"이다. 정식으로 둘을 다루면 K5(주체와 저장소)의 강제 의미가 호스트마다 달라진다(L2 테크 리드 #2).
- 사용자는 Plugin을 안정화 뒤 hyunwoo에서 떼어 독립으로 쓸 계획이다(리포트 5절) → 호스트·그룹 값을 Plugin에 박지 않아야 한다.
- 확인한 사실: GitHub 무료 계정 private 저장소는 branch 보호 API가 403(F-PL-26 5.1).

## 결정

1. 호스트는 문서 저장소 `origin` URL로 판정한다(`github.com` → GitHub, 그 밖 → GitLab). 새 설정 키는 없다. 흐름은 하나, 호스트별 차이는 어댑터 표(F-PL-26 3.1) 안에만 둔다.
2. 셋팅 도구는 쓰기 계획을 보이고 사람이 승인한 계획(해시)과 같을 때만 라벨·`dev`·기본 branch·보호 branch·첫 커밋·셋팅 issue·branch·커밋·MR/PR을 쓴다. merge는 사람이 한다.
3. 절차 원본은 호스트 공통이 되고, GitHub에서 지원하지 않는 절차는 목록으로 둔다(F-PL-26 3.11).

## 검토한 대안

| 대안 | 장점 | 단점 | 고르지 않은 이유 |
| --- | --- | --- | --- |
| `[git] provider` 키 | 명시적 | D1 번복, 원격 URL과 어긋날 수 있음 | 사용자 결정 Q2 |
| GitHub은 init만, 절차는 GitLab 전용 유지 | 작음 | GitHub 과제에서 issue·MR 절차가 glab 명령뿐 | 사용자 결정 Q1(자동 판정, 사용 경험 하나) |
| 원격 설정은 명령만 안내 | 원격 쓰기 없음 | R4가 지시문으로 남음(L2 F) | 사용자 결정 Q4 |
| 별도 `project:setup` 스킬 | init 계약 그대로 | 입구 두 개 겹침 | L2 테크 리드 #14 |

## 결과

- 좋아지는 것: init 한 번으로 체계가 커밋·원격까지 깔림. GitHub·GitLab 같은 사용 경험. 새 호스트는 어댑터 행만 더함(CP-30).
- 감수하는 것: 셋팅 도구가 원격에 쓴다(승인 해시로 묶음). GitHub에서는 MR 본문 CI·봇 토큰 서버 강제·Draft 게이트 원장 조회가 사람 몫. 무료 private 저장소는 보호 없이 hook·`--check`로만 막음. 이 Plugin으로 갱신한 기존 과제(hyunwoo 포함)는 init을 한 번 다시 돌려 셋팅 MR을 merge할 때까지 워크 패키지 입구가 멈춘다(F-PL-26 3.12). Plugin 저장소는 쓰기 대상이 아니다.
- 되돌리는 비용: 중간 — 원격 기본 branch·보호는 끝 보고 `이전 값`·`되돌리기` 명령으로 되돌림, 만든 issue·MR은 닫으면 됨. 저장소 생성은 하지 않음.
- 다시 볼 조건: 세 번째 호스트가 필요해질 때, GitHub에서 봇 토큰·CI를 쓰기로 할 때, Plugin을 hyunwoo에서 뗄 때.
