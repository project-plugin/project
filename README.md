# project — 들고 다니는 작업 방식

과제가 바뀌어도 그대로 쓰는 작업 방식(규칙·회의체·마일스톤·스킬·하네스)이다. 새 과제에서는 이 폴더를 가져오고 **무엇을 만드는가**(과제 설정 + 문서)만 새로 쓴다.

```
<workspace>/
├── project/            # 이 폴더: 어떻게 (과제 무관)
├── docs/               # 무엇을: project.toml, 제약·설계·계약·계획
│   └── project.toml
└── <구현 저장소들>/
```

에이전트 규칙은 [AGENTS.md](AGENTS.md)에, 마일스톤(안건 검토부터 merge·회고까지)은 [milestone/README.md](milestone/README.md)에, 회의체는 [council/README.md](council/README.md)에, Git 절차는 [rules/git-workflow.md](rules/git-workflow.md)와 [rules/git-identity.md](rules/git-identity.md)에 있다.

## 새 과제에 붙이기

1. `project/`를 workspace에 clone한다.
2. 문서 저장소에 [templates/project.toml](templates/project.toml)을 복사해 과제 값을 채운다.
3. 하네스를 건다. 설정에 적힌 저장소마다 `core.hooksPath`와 `project.config`를 지정한다.

   ```bash
   python project/harness/install.py docs/project.toml
   ```

4. 툴을 연결한다.

| 툴 | 규칙 | 스킬·역할 |
| --- | --- | --- |
| Claude Code | 저장소 `CLAUDE.md`에 `@../project/AGENTS.md` | plugin 설치: `/plugin marketplace add <workspace>/project` → `/plugin install project@project` |
| Codex | 저장소 `AGENTS.md` 첫머리에 `../project/AGENTS.md`를 먼저 읽으라고 적음 | plugin 설치 (`.codex-plugin/plugin.json`) |
| Antigravity | 저장소 `AGENTS.md`(위와 같음) | 저장소 `.agents/skills`를 `../project/skills`로 연결(junction) |

5. 화면 시안 도구를 쓰려면 한 번 준비한다: `pip install playwright`, `cd project/tools/mockup && npm install` ([도구 설명](tools/mockup/README.md)).

| 스킬 | 언제 |
| --- | --- |
| `milestone` | 안건을 마일스톤으로 진행 (안건 검토 → 설계 → 원장 → 구현 → 검수 → MR → 구동·검증 → QA → merge·인수인계서 → 회고) |
| `council` | 검토 단계 판단과 L2 검증·L3 회의 |
| `ui-mockup` | 화면 시안 HTML → PNG → 검토용 PPT |

툴별 plugin 형식은 자주 바뀐다. 설치할 때 각 툴 문서로 매니페스트 형식을 다시 확인한다(마지막 확인 2026-11-14, Codex 매니페스트는 미검증).

## 하네스가 지금 막는 것

| 검사 | 시점 | 설정 키 |
| --- | --- | --- |
| 보호 데이터 파일(확장자·경로) stage 차단 | pre-commit | `[data] protected_globs` |
| 큰 파일 차단 | pre-commit | `[data] max_file_mb` |
| 보호 branch 직접 커밋 차단 | pre-commit | `[git] protected_branches` |
| 커밋 신원 불일치 차단 | pre-commit | `[git] identity` |
| 커밋 메시지 형식 | commit-msg | `[git] commit_pattern` |
