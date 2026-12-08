# 리포트: Plugin group 분리 실행 계획 L2 검증

- 날짜: 2026-12-08 / 단계: L2 검증 / [안건서](agenda.md) / [요청서](../../briefs/2026-12-08-plugin-group-layout.md)
- 멤버: 반론자(Codex `gpt-6.2-astra` high, 격리 호출. 실행 기록에 묶음 밖 경로가 보이나 `copies.txt` 출처 표기로 보임, `격리 미확인`), 테크 리드(Fable high, 직접 읽기)
- 원문: 실행 폴더 `.runs/plugin-group-layout/raw/` (`r1-challenger.md`, `r1-tech-lead.md`)

## 결론

방향(R1~R10)에 대한 반대는 없습니다. **마스터 초안의 실행 순서는 그대로 쓸 수 없습니다.** 두 멤버가 같은 곳을 짚었습니다.

1. docs를 먼저 지우면 init 전까지 Plugin 저장소 커밋이 막힙니다(hook·`[verify]`가 `docs/project.toml`을 읽음).
2. `[git] group`만 고친 `project.toml`로는 init이 exit 2로 끝납니다(`ledger_repo` 없음, `repos`에 docs 없음, `[docs]` 경로가 `project/docs/…`).
3. R10(양식 제거)은 init 쓰기만 빼면 `--check`가 늘 exit 3이 되어 입구 스킬이 멈춥니다. 명세·검사·테스트·`git-workflow.md`를 함께 고쳐야 합니다.
4. 로컬 변경(평가 회의·요청서)을 맨 끝에 올리면 이미 지운 `docs/`에 넣게 됩니다. 맨 앞으로 옮겨야 합니다.
5. ADR이 계획에 없습니다.

## 지적 (합침)

| # | 심각도 | 지적 | 낸 멤버 | 처리 |
| --- | --- | --- | --- | --- |
| 1 | blocker | docs 삭제 → init 사이에 Plugin 커밋·verify가 막힘 | 반론자 1, 테크 리드 3 | 순서 변경(아래 착수안 4→7) |
| 2 | blocker | 지금 `project.toml`로 init 실패(`ledger_repo`·`repos`·`[docs]`) | 반론자 2, 테크 리드 1 | 착수안 4. `ledger_repo`는 결정 D1 |
| 3 | blocker | R10이 F-PL-26 7곳(쓰기, `--check` 기대 목록, 명세, 테스트, `git-workflow.md` 7절, init 스킬, 호스트 `forms`)과 충돌 | 반론자 6, 테크 리드 4 | 착수안 3에서 한 MR로. 기존 과제 양식은 결정 D3 |
| 4 | major | 로컬 변경을 맨 끝에 올리면 R9 "이동 직전 커밋"에 빠지고 지운 폴더에 넣게 됨 | 반론자 5, 테크 리드 8 | 착수안 1로 이동 |
| 5 | major | 후속 A의 `brief/SKILL.md`·README "Plugin 자체" 행이 새 구조와 반대 안내 | 반론자 12, 테크 리드 9 | 착수안 1에서 Plugin 예외 문장 빼고 올림 |
| 6 | major | init은 Plugin 저장소에 hook만 연결함(F-PL-26 3.3). P1 "예외가 없어진다"는 성립 안 함 | 테크 리드 2, 반론자 4 | 결정 D2 |
| 7 | major | R10 명세(F-PL-26)는 `docs/`에 있어, 옮긴 뒤 고치면 명세·코드가 두 저장소 MR로 갈림 | 테크 리드 5 | 착수안 3을 옮기기 전에 |
| 8 | major | `PLUGIN_URL` 말고도 테스트·견본(`templates/docs/operations/git-workflow.md:9`)에 옛 주소. 바꾸면 고객 사본이 모두 `다름` | 반론자 8, 테크 리드 6 | 착수안 3, 결정 D6 |
| 9 | major | docs → Plugin 상대 링크 230곳(66개 파일)이 저장소를 넘으면 깨짐 | 테크 리드 7, 반론자 12 | 결정 D4 |
| 10 | major | ADR 없음 | 반론자 12, 테크 리드 10 | 착수안 2 |
| 11 | major | 빈 docs 저장소에 271개를 넣는 방법 없음. 손으로 먼저 push하면 init이 셋팅 MR 경로로 가고 검사에 걸림 | 테크 리드 11 | 결정 D5 |
| 12 | major | 설치된 Plugin clone과 개발 clone이 다르면 R10 수정 전 판으로 init이 돌 수 있음 | 반론자 4 | 착수안 5 전 `git rev-parse` 대조 |
| 13 | major | `docs` grep 15개 파일은 대부분 고객 배치 기본값·합성 workspace라 일괄 치환하면 안 됨 | 반론자 9, 테크 리드 12(minor) | 바꿀 곳은 #3·#8 목록만 |
| 14 | major/minor | 열린 issue 11개 위치·문서 전용 issue 처리, `#68` 같은 번호가 docs 저장소로 가면 다른 issue를 가리킴 | 반론자 11, 테크 리드 13 | 착수안 6 전 issue 목록 대조 |
| 15 | major/minor | R2·R3(중첩 group, GitHub org 1단계) 시험 없음, hyunwoo 잔존 경로 목록 없음 | 반론자 10, 테크 리드 14 | R3는 이번 범위 밖. hyunwoo는 착수안 8 승인 요청에 grep 결과 첨부 |

기각한 지적: 없음.

## 사용자가 정할 것

| ID | 질문 | 선택지 | 마스터 권장 |
| --- | --- | --- | --- |
| D1 | Plugin도 원장·워크 패키지를 씁니까? (`ledger_repo = "docs"`) | 예 / 아니오(council + issue → MR 유지) | 예. R8 "Plugin만 설치하고 구성한 다음 진행"과 맞음 |
| D2 | Plugin 저장소의 init 예외(hook만 연결, 지시 파일·양식·보호·셋팅 MR 없음)를 둡니까? | (a) 유지하고 dev·보호는 손으로 확인 / (b) 예외 제거(F-PL-26·24 개정, ADR) | (a). Plugin 루트 `AGENTS.md`가 헌법 원본이라 연결 파일을 깔 수 없음 |
| D3 | 기존 고객 과제에 이미 깔린 양식 파일은? | 두기 / 과제별 MR로 지우기 | **결정(2026-12-08): 지움.** 사용자 "사실 이제 .gitlab/issue_templates, merge_request_templates 는 지워도 될 것 같아". 착수안 3(R10) merge 뒤 착수안 8에서 hyunwoo 구현 저장소별 MR로 지움 |
| D4 | docs 안 Plugin 상대 링크 230곳은? | (a) 살아 있는 문서(README·SITEMAP·design)만 Plugin 주소로, 기록은 그대로 / (b) 모두 그대로 | (a). #68 때와 같은 방식. 주소는 `dev` |
| D5 | 빈 docs 저장소 첫 반영은? | (a) `project.toml`만 둔 빈 저장소에 init(첫 커밋·dev·보호) → 271개는 issue → MR / (b) 271개를 먼저 push → init | (a) |
| D6 | `PLUGIN_URL`(Plugin에 박힌 저장소 주소)은? | 값만 새 주소로 바꾸고 관찰에 남김 / `origin`에서 읽게 고침 | 값만 바꿈. 범위가 커지지 않게 |

결정(2026-12-08): D1·D2·D4·D5·D6은 마스터 권장대로(사용자 "응"). D3은 위 표.

## 착수안 (고친 순서)

1. **로컬 변경 먼저 올림:** 평가 회의·요청서 2개·이 회의 폴더, Plugin 예외 문장을 뺀 후속 A를 `project`에 issue → MR. 이 merge 커밋이 R9 "이동 직전 커밋"이 됨.
2. **ADR:** group = docs 저장소 하나, #68 되돌림, D1·D2·D5, R9·R10.
3. **R10·주소 MR (docs가 아직 `project` 안에 있을 때):** F-PL-26 명세·init 쓰기·`--check` 기대 목록·테스트·`git-workflow.md` 7절·init 스킬·호스트 `forms`, `PLUGIN_URL`·견본·테스트. `[verify]` 통과.
4. **`project.toml` 새 배치:** `repos = ["docs", "project"]`, `[docs]` 경로, `group = "project-plugin"`, `ledger_repo`(D1), 머리 주석. workspace에 `docs`·`project` 형제 clone.
5. **Plugin group init:** 설치 clone이 3번 판인지 대조 → 1회차 → ⚠ 승인 → 2회차 → 셋팅 MR merge → `--check` exit 0. `project`의 `project.config`가 docs 저장소 절대 경로인지 확인.
6. **docs 271개를 docs 저장소에 issue → MR** (⚠ 승인, D4 링크 처리, 원본 위치 README, 열린 issue 대조).
7. **`project`에서 `docs/` 삭제 MR**, README 13·48행 정리. 이때는 hook이 새 설정을 읽어 막히지 않음.
8. **hyunwoo 정리** (⚠ 승인): doc 저장소의 Plugin 잔존 경로 제거(grep 결과 첨부)와 손볼 곳, 구현 저장소별 양식 파일 삭제 MR(D3), `--update-copy`로 `work-method/` 사본 갱신. 반드시 착수안 3 merge 뒤.
