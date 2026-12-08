# 안건: Plugin group 분리 실행 계획 검증

- 날짜: 2026-12-08
- 단계: **L2 검증** (사용자가 방향 R1~R10을 정해 왔고, 저장소 경계 변경이라 반론자 필수. 실행 일 중 docs 대량 이동·hyunwoo 정리는 ⚠ 사람 승인)
- 대상: [요청서](../../briefs/2026-12-08-plugin-group-layout.md) R1~R10과 아래 "검증할 실행 계획"
- 멤버: 반론자(Codex `gpt-6.2-astra` high, 격리 호출), 테크 리드(Fable high, 직접 읽기)
- 이미 실행한 것(2026-12-08, 사용자 지시): group `project-plugin` 생성, `kimsj/project` → `project-plugin/project` 이전, 빈 `project-plugin/docs` 생성, 로컬 `origin` 변경

## 검증할 실행 계획 (마스터 초안)

1. docs 옮기기: `docs/` 271개 파일을 `project-plugin/docs`에 마지막 상태로 복사(원본 위치 README 링크, R9), `project`에서는 `docs/` 삭제
2. 옛 주소·설정 정리: `tools/init/init.py` `PLUGIN_URL`, `docs/project.toml` `[git] group`, 하네스·도구·테스트가 `docs/`를 글자로 쓰는 곳
3. init 수정: 구현 저장소마다 issue·MR 양식을 깔지 않음(R10), 관련 테스트
4. Plugin group에 init 실행: docs 저장소를 고객 과제처럼 셋팅, `project` 저장소를 구현 저장소로 연결
5. hyunwoo doc에서 Plugin 경로 빼기(R7, 고객 과제 저장소 issue·MR)
6. 로컬 변경 올리기: 평가 회의 폴더, 요청서 2개, 후속 A 안내 수정

## 질문

1. 이 계획이 R1~R10을 모두 만족합니까? 빠진 영향(설치된 Plugin 경로, Plugin 자신의 hook·`[verify]`, 테스트가 읽는 `docs/` 경로, 열린 issue 11개, 고객 과제 `work-method/` 사본 링크 등)이 있습니까?
2. 순서가 맞습니까? 특히 Plugin 저장소가 `docs/project.toml`을 잃는 시점과 Plugin group init(4)의 선후, 그 사이 hook·verify가 막히는 구간이 있습니까?
3. R10(양식 제거)이 F-PL-26 완료 조건·셋팅 검사(`--check`)·다시 돌리기와 충돌합니까? 기존 과제에 이미 깔린 양식은 어떻게 합니까?
