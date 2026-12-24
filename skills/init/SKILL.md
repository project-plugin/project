---
name: init
description: 새 과제 초기 셋팅(설정·docs 기본 문서·지시 파일·hook·원격 셋팅). "/project:init" 요청에 쓴다.
---

# 새 과제 초기 셋팅

지도 생성도 요청했다면 승인한 저장소만 [공통 지도 초기화](../ontology/flow.md)에 등록한다. 기존 위키에는 쓰지 않는다.

[Plugin 헌법](../../AGENTS.md)의 시작 순서 예외를 적용한다. workspace와 문서 저장소 폴더를 먼저 묻는다. workspace 후보는 현재 폴더, 문서 저장소 후보는 그 안에 있으면 `docs`다. [README의 설치 안내](../../README.md#새-과제에-붙이기)대로 Plugin clone은 workspace 밖 어디에 있어도 된다.

- Plugin clone 폴더(`<Plugin>`)는 사용자가 툴에 Plugin을 설치할 때 쓴 폴더다(Claude Code는 `~/.claude/plugins/known_marketplaces.json`의 `project` 항목 `installLocation`이 후보). 모르면 사용자에게 묻는다. 툴 캐시(`~/.claude/plugins/cache/…`)의 도구는 부르지 않는다. 도구는 자기가 든 clone을 Plugin으로 쓰고, git clone이 아니면 `Plugin이 git clone 아님`으로 멈춘다.
- 문서 저장소에 `project.toml`이 없을 때 `[project] name`·`title`, `[workspace] repos`, `[git] host`·`group`·`ledger_repo`를 묻는다. 저장소 목록 후보는 workspace 자식 중 `.git`이 있는 폴더다. 문서 저장소의 `git remote get-url origin`에서 호스트, 마지막 조각 앞의 모든 그룹 조각, 마지막 조각의 저장소 이름(`.git` 제외)을 후보로 제시한다. 원격이 없으면 후보 없이 묻는다.
- 같은 경우 [과제 설정 견본](../../templates/project.toml)의 `[git] protected_branches`·`commit_pattern`·`merge`, `[data]`, `[design]` 기본값을 보여 주고 확인한다. 변경값만 답에 담는다. 기존 `project.toml`이 있으면 과제 설정 질문을 건너뛴다.
- `~/.config/project/user.toml`이 없으면 담당자 `assignee`를 묻는다. 호스트를 알 때 그 호스트 계정(GitLab `glab api --hostname <호스트> user`의 `username`, GitHub `gh api user`의 `login`)을 후보로 제시할 수 있다. 답이 없으면 견본의 주석을 쓴다.

## 쓰기 전 진단과 복제

첫 쓰기 전에 `sh <Plugin>/harness/py <Plugin>/tools/init/init.py --workspace <workspace> --diagnose`(답 파일이 있으면 `--answers <답 파일>`)를 부른다. 진단은 읽기만 하고 원격·호스트를 조회하지 않는다. exit 0은 로컬 준비 완료(원격은 미확인), 3은 준비 필요, 2는 설정 오류나 함께 쓸 수 없는 인자다. `준비 필요` 줄의 원인과 조치를 그대로 보인다.

- `폴더 누락, 복제 필요` 줄은 이름·호스트·원격 경로·로컬 절대경로를 보이고, 사용자가 고른 한 건만 `--answers <답 파일> --clone <이름> --clone-url <보인 주소>`로 복제한다. 주소는 답 파일 `[clone]`의 `<이름> = "<HTTPS 주소>"`와 같아야 한다. 끝나면 다시 진단한다. 자동으로 반복 복제하지 않는다.
- `보류` 줄(기존 훅 충돌, 원격 준비가 안 된 검증 푸시 저장소)은 그 저장소에 아무것도 쓰지 않았다는 뜻이다. 복구 순서를 보이고, 사람이 정리한 뒤 다시 진단한다.
- `[git] verified_push_repos`에 넣은 저장소가 있으면 첫 호출 전에 제한을 알린다: 그 저장소는 등록 경로(`<workspace>/<저장소>`)의 작업 트리에서만 검증·푸시하고, 다른 위치에 만든 worktree의 푸시는 거절된다. 보고의 `안내: <저장소> 검증·푸시는 등록 경로 …` 줄도 그대로 보인다.

## 실행

1. 답 파일을 쓰고 그 경로를 `--answers`로 넘긴다. (표지 `S1`)
2. Plugin clone 폴더의 도구를 부른다(`--plugin` 인자는 없다). (표지 `S2`)
3. 1회차 출력의 쓰기 계획 줄(`쓰기 계정:`부터 `승인 값:`까지)을 사용자에게 그대로 보이고 승인을 묻는다. (표지 `S3`)
4. 거절이면 2회차를 부르지 않고 끝낸다. (표지 `S4`)
5. 승인이면 `--approve <승인 값>`과 `--report <새 경로>`를 넘겨 2회차를 부른다. (표지 `S5`)

답 파일은 저장소 밖 임시 폴더의 TOML이다. 최상위에 `docs`와 답한 `assignee`를 두고, 과제 설정 답은 견본과 같은 표·키에 둔다. 답 파일은 커밋하지 않는다. 매번 아직 없는 보고 파일 경로를 workspace·개인 설정 폴더 밖에서 고른다. `--report`를 생략하면 답 파일과 같은 폴더에 `<답 파일 이름>.report-<시각>-<난수>.txt`를 새로 만든다(있는 파일은 덮지 않고, 그 폴더가 workspace·개인 설정·Plugin 안이면 거절). 보고 쓰기는 그 파일 하나뿐이다.

첫 호출은 Plugin clone의 도구에 `--approve` 없이 실행한다. 이때는 파일과 hook만 만들고 원격·커밋 쓰기는 하지 않는다. 호스트(GitLab·GitHub)는 문서 저장소 `origin`으로 정해지고 묻지 않는다.

```text
sh <Plugin>/harness/py <Plugin>/tools/init/init.py --workspace <workspace> --answers <답 파일> --report <새 경로>
```

도구는 문서 저장소 `work-method/`에 Plugin 헌법·Git 절차 사본을 깔고, 저장소 `CLAUDE.md`는 Plugin 경로가 아니라 이 사본을 불러온다. 보고에 `다름 <문서 저장소>/work-method/…`이 있으면 그 줄을 보이고 지금 Plugin 판으로 갱신할지 묻는다. 갱신이면 같은 인자에 `--update-copy`와 새 `--report`를 더해 다시 부르고, 갱신한 사본은 보통 issue·MR로 올린다. 이미 셋팅된 과제에 합류하는 사람도 같은 답 파일로 부르면 된다(있는 파일은 건너뛰고 hook만 걸림).

`승인 값:` 줄이 없으면 원격에 할 일이 없다. 있으면 위 순서로 사용자 결정을 받고, 승인 시 같은 도구·workspace·Plugin·답 파일로 2회차를 부른다. 2회차가 `승인과 다름`이면 1회차부터 다시 한다. 셋팅 MR은 사람이 merge한다.

실행 결과와 보고의 사람 몫을 사용자에게 전달한다. 시작 오류는 보고된 입력을 확인한다. 저장소별 후속 작업은 [Git 절차](../../rules/git-workflow.md)를 참조한다.

## 초기화 뒤 선택할 수 있는 위키

새 과제라면 결과 안내에 “Obsidian 위키가 필요하면 `/project:ontology 새 과제 표준 위키 만들어 줘`를 사용하세요”를 한 번 포함한다. 함께 요청받은 경우 초기화가 끝난 뒤 [새 과제 표준 템플릿](../ontology/wiki.md#새-과제-표준-템플릿) 절차를 따른다. 위키를 원격 셋팅 승인 범위에 임의로 추가하지 않는다.
