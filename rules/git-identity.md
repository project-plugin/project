# Git 신원 원칙

과제의 모든 저장소와 로컬 clone·worktree·에이전트 작업에 적용한다. 작업자별 실제 값(계정명, 이메일)과 clone 주소는 과제 문서와 `project.toml [git] identity`에 있다.

## 기준

- 직접 작성하는 커밋의 author·committer는 **작업자 본인의 GitLab 계정명과 등록·확인된 커밋 이메일**을 쓴다. GitLab 로그인이나 push 인증이 Git author를 자동으로 설정하지는 않는다.
- 장치 기반 fallback 신원(`MacBook Air`, `사용자@호스트.local` 등)은 쓰지 않는다.
- 타인이 작성한 커밋을 cherry-pick하거나 재배치할 때는 원래 author를 보존하고 작업자 본인을 committer로 기록한다.

## 새 clone

첫 커밋 전에 저장소별로 설정한다. 전역 설정 변경으로 대신하지 않는다.

```bash
git config --local user.name <계정>
git config --local user.email <등록 이메일>
git config --local user.useConfigOnly true
```

SSH(22번 포트)가 막힌 네트워크에서는 HTTPS로 clone하고, 저장소별 credential helper로 glab 토큰을 쓴다.

```bash
git -c credential.helper= -c credential.helper='!glab auth git-credential' \
  clone https://<[git] host>/<[git] group>/<repo>.git
git -C <repo> config --local credential.helper ''
git -C <repo> config --local --add credential.helper '!glab auth git-credential'
```

clone한 뒤에는 하네스를 건다: `python <Plugin clone>/harness/install.py <project.toml>`.

## 커밋·push 전후 확인

```bash
git var GIT_AUTHOR_IDENT
git log -1 --format='%h author=%an <%ae> committer=%cn <%ce>'
```

1. 커밋 직전에 유효 author·committer가 작업자의 GitLab 신원과 같은지 확인한다. `[git] identity`가 있으면 하네스가 다르면 막는다.
2. 커밋 직후 실제 메타데이터를 확인하고, 잘못됐으면 push 전에 정정한다.
3. 이미 공유된 이력은 원본 백업과 `--force-with-lease=<ref>:<기존 SHA>` 없이 수정하지 않는다. 일반 `--force`는 쓰지 않는다.
