# project Plugin 문서 작업 지도

요청에 맞는 경로 하나를 골라 필요한 문서만 읽는다.

## 공통 시작

1. [../AGENTS.md](../AGENTS.md) — 작업 헌법. "이 폴더를 고칠 때"
2. [../STRUCTURE.md](../STRUCTURE.md) — 층·불변 조건·개념·확장 지점
3. [../rules/git-workflow.md](../rules/git-workflow.md) — issue·branch·커밋·MR 순서
4. [README.md](README.md) — 이 문서 색인
5. [project.toml](project.toml) — Plugin 자신의 과제 설정(hook·verify)

## 요청별 최소 경로

| 요청 | 참조 순서 | 변경 위치 |
| --- | --- | --- |
| Plugin 설계 보기 | [설계](design/project-plugin/README.md) → 기능 명세 F-PL-01~26 → [구조](design/project-plugin/structure.md) | `docs/design/project-plugin/` |
| 검증 장치·검사 스크립트 | [F-PL-01](design/project-plugin/F-PL-01.md) · [F-PL-03](design/project-plugin/F-PL-03.md) · [F-PL-22](design/project-plugin/F-PL-22.md) · [F-PL-23](design/project-plugin/F-PL-23.md) → [ADR-008](adr/ADR-008-project-plugin-glab-read-and-ledger-format.md) | `harness/`, `docs/design/project-plugin/` |
| 규칙 분량·구조 | [F-PL-02](design/project-plugin/F-PL-02.md) · [F-PL-11](design/project-plugin/F-PL-11.md) → [ADR-007](adr/ADR-007-project-plugin-rule-split-and-approval.md) · [ADR-012](adr/ADR-012-project-plugin-structure.md) | `rules/`, `STRUCTURE.md` |
| 워크 패키지 절차·원장·병렬 | [F-PL-04](design/project-plugin/F-PL-04.md) · [F-PL-05](design/project-plugin/F-PL-05.md) · [F-PL-12](design/project-plugin/F-PL-12.md) · [F-PL-21](design/project-plugin/F-PL-21.md) | `milestone/` |
| 산출물 문서 | [F-PL-06](design/project-plugin/F-PL-06.md) · [F-PL-07](design/project-plugin/F-PL-07.md) → [ADR-010](adr/ADR-010-project-plugin-deliverables-split.md) | `milestone/templates/` |
| 에이전트 토큰 | [F-PL-10](design/project-plugin/F-PL-10.md) → [ADR-011](adr/ADR-011-project-plugin-agent-token.md) | `rules/git-workflow.md` 6절 |
| 계획 층 (계획 파일·WBS·GitLab·PM 연결) | [F-PL-14](design/project-plugin/F-PL-14.md) ~ [F-PL-19](design/project-plugin/F-PL-19.md) → [계획 파일 계약](contracts/plan.md) · [PM 연결 계약](contracts/pm-link.md) → [ADR-016](adr/ADR-016-project-plugin-planning-layer.md) | `tools/plan/`, `tools/wbs/`, `skills/plan/` |
| 화면 QA | [F-PL-20](design/project-plugin/F-PL-20.md) | `milestone/screen-qa.md` |
| 새 과제 초기 셋팅 | [F-PL-24](design/project-plugin/F-PL-24.md) · [F-PL-26](design/project-plugin/F-PL-26.md) → [ADR-020](adr/ADR-020-plugin-host-adapter-and-setup-writes.md) · [ADR-021](adr/ADR-021-plugin-group-docs-repo.md) | `tools/init/`, `skills/init/` |
| 지금 코드가 하는 일 | [산출물 6종](design/project-plugin/deliverables/architecture.md) → [프로그램](design/project-plugin/deliverables/programs.md) · [매뉴얼](design/project-plugin/deliverables/manual.md) | `docs/design/project-plugin/deliverables/` |
| 어긴 지시문·실수 남기기 | [관찰](design/project-plugin/observations.md) | 한 행 더하기 |
| 설계 요청서 쓰기 | [briefs/](briefs/) | `docs/briefs/<YYYY-MM-DD>-<slug>.md` |
| 회의 (L3·L2) | [회의체](../council/README.md) → [회의 절차](../council/meeting.md) | `docs/meetings/<YYYY-MM-DD>-<slug>/` |
| 과제 설정·hook 값 | [project.toml](project.toml) | `docs/project.toml` |
