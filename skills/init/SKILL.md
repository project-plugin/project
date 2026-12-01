---
name: init
description: 새 과제 초기 셋팅(설정·docs 기본 문서·지시 파일·hook·유형 라벨). "/project:init" 요청에 쓴다.
---

# 새 과제 초기 셋팅

[Plugin 헌법](../../AGENTS.md)의 시작 순서 예외를 적용한다. workspace와 문서 저장소 폴더를 먼저 묻는다. workspace 후보는 현재 폴더, 문서 저장소 후보는 그 안에 있으면 `docs`다. [README의 설치 안내](../../README.md#새-과제에-붙이기)에 따라 workspace에 있는 Plugin clone을 쓴다.

- workspace 자식 중 `harness/install.py`와 `STRUCTURE.md`가 모두 있는 폴더를 찾는다. 하나면 그 폴더가 후보이고, 없거나 여럿이면 사용자에게 폴더를 확인한다. 도구가 `Plugin 후보 …개: --plugin 필요`를 보고하면 목록을 보여 주고 선택을 확인한다.
- 문서 저장소에 `project.toml`이 없을 때 `[project] name`·`title`, `[workspace] repos`, `[git] host`·`group`·`ledger_repo`를 묻는다. 저장소 목록 후보는 workspace 자식 중 `.git`이 있는 폴더다. 문서 저장소의 `git remote get-url origin`에서 호스트, 마지막 조각 앞의 모든 그룹 조각, 마지막 조각의 저장소 이름(`.git` 제외)을 후보로 제시한다. 원격이 없으면 후보 없이 묻는다.
- 같은 경우 [과제 설정 견본](../../templates/project.toml)의 `[git] protected_branches`·`commit_pattern`·`merge`, `[data]`, `[design]` 기본값을 보여 주고 확인한다. 변경값만 답에 담는다. 기존 `project.toml`이 있으면 과제 설정 질문을 건너뛴다.
- `~/.config/project/user.toml`이 없으면 담당자 `assignee`를 묻는다. 호스트를 알 때 `glab api --hostname <호스트> user`의 `username`을 후보로 제시할 수 있다. 답이 없으면 견본의 주석을 쓴다.

## 실행

1. 답 파일을 쓰고 그 경로를 `--answers`로 넘긴다. (표지 `S1`)
2. 고른 Plugin 폴더 이름을 `--plugin`으로 넘긴다. (표지 `S2`)
3. 1회차 출력의 승인 원문 세 줄(`GitLab 쓰기 계정:`·`GitLab 쓰기 대상:`·`만들 라벨:`)을 사용자에게 그대로 보이고 승인을 묻는다. (표지 `S3`)
4. 거절이면 2회차를 부르지 않고 끝낸다. (표지 `S4`)
5. 승인이면 `--create-labels`와 세 승인 인자를 승인 원문 줄의 값 그대로, `--report <새 경로>`와 함께 넘겨 2회차를 부른다. (표지 `S5`)

답 파일은 저장소 밖 임시 폴더의 TOML이다. 최상위에 `docs`와 답한 `assignee`를 두고, 과제 설정 답은 견본과 같은 표·키에 둔다. 답 파일은 커밋하지 않는다. 매번 아직 없는 보고 파일 경로를 workspace·개인 설정 폴더 밖에서 고른다.

첫 호출은 workspace clone의 도구에 승인 인자 없이 실행한다.

```text
python3 <workspace>/<Plugin>/tools/init/init.py --workspace <workspace> --plugin <Plugin> --answers <답 파일> --report <새 경로>
```

승인 원문 세 줄이 있으면 위 순서로 사용자 결정을 받는다. 승인 시 같은 도구·workspace·Plugin·답 파일을 사용하며, 새 보고 경로와 `--create-labels`를 넘긴다. 승인 받은 대상은 `--approve-group`, 계정은 `--approve-account`, 라벨 목록은 `--approve-labels`로 각각 하나의 인자로 넘긴다.

실행 결과와 보고의 사람 몫을 사용자에게 전달한다. 시작 오류는 보고된 입력을 확인한다. 저장소별 후속 작업은 [Git 절차](../../rules/git-workflow.md)를 참조한다.
