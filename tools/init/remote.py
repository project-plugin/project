"""Write plan, plan-hash approval and the approved writes (F-PL-26 3.3-3.6).

CP-31: every write kind is a plan line first. Writes run only when the recalculated plan hash
equals the approved value. There is no merge call and no response body or token is printed.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from common import git, git_ok, setup_branch
from hosts import Host

SETUP_TITLE = "[init] 과제 체계 셋팅"
FIRST_MESSAGE = "chore: 과제 체계 첫 커밋 (init)"


@dataclass
class Repo:
    name: str
    path: Path
    remote: str
    candidates: list[str]
    head: bool = False
    default: str | None = None
    dev: bool = False
    base_sha: str | None = None
    unprotected: list[str] = field(default_factory=list)
    protected: list[str] = field(default_factory=list)
    targets: list[str] = field(default_factory=list)
    issue: int | None = None
    branch: str | None = None
    remote_branch_sha: str | None = None
    mr: int | None = None

    def wants_mr(self) -> bool:
        return self.head and bool(self.targets or self.issue)

    def stages(self) -> list[str]:
        return [stage for stage, wanted, _, _ in STAGES if wanted(self)]


@dataclass
class Context:
    host: Host
    account: str
    group: str
    protected: list[str]
    forms: Path
    report: list[str]


def read_repo(ctx: Context, repo: Repo) -> bool:
    """Read the remote state of one repository. False (with a line) when a read fails."""
    repo.head = git_ok(repo.path, "rev-parse", "--verify", "-q", "HEAD")
    if not read_branches(ctx, repo):
        ctx.report.append(f"실패 조회 {repo.name}")
        return False
    if not read_protection(ctx, repo):
        return False
    if repo.head and not (read_targets(ctx, repo) and read_setup(ctx, repo)):
        ctx.report.append(f"실패 조회 {repo.name}")
        return False
    if not repo.head:
        # A first commit cannot build on remote history, so the remote tree is not compared.
        repo.targets = list(repo.candidates)
    return True


def read_branches(ctx: Context, repo: Repo) -> bool:
    status, repo.default = ctx.host.default_branch(repo.remote)
    if status != 200:
        return False
    status, sha = ctx.host.branch_sha(repo.remote, "dev")
    if status not in (200, 404):
        return False
    repo.dev = status == 200
    if repo.dev or not repo.default:
        repo.base_sha = sha
        return True
    status, repo.base_sha = ctx.host.branch_sha(repo.remote, repo.default)
    return status in (200, 404)


def read_protection(ctx: Context, repo: Repo) -> bool:
    states = {branch: ctx.host.protection(repo.remote, branch) for branch in ctx.protected}
    if "실패" in states.values():
        ctx.report.append(f"실패 보호 {repo.name}")
        return False
    if "거부" in states.values():
        ctx.report.append(f"사람 몫 보호 {repo.name}: 호스트가 거부 (403)")
    else:
        repo.unprotected = [branch for branch, state in states.items() if state == "보호 안 됨"]
    repo.protected = [branch for branch, state in states.items() if state == "보호됨"]
    return True


def read_targets(ctx: Context, repo: Repo) -> bool:
    base = "dev" if repo.dev else repo.default
    remote_files: set[str] = set()
    if base:
        status, remote_files = ctx.host.tree(repo.remote, base)
        if status not in (200, 404):
            return False
    repo.targets = [path for path in repo.candidates if path not in remote_files]
    return True


def read_setup(ctx: Context, repo: Repo) -> bool:
    ok, repo.issue = ctx.host.open_issue(repo.remote, SETUP_TITLE, ctx.account)
    if not ok or repo.issue is None:
        return ok
    branch = setup_branch(repo.issue, ctx.account)
    status, repo.remote_branch_sha = ctx.host.branch_sha(repo.remote, branch)
    if status not in (200, 404):
        return False
    if status == 200 or git_ok(repo.path, "rev-parse", "--verify", "-q", f"refs/heads/{branch}"):
        repo.branch = branch
    if status != 200:
        return True
    ok, repo.mr = ctx.host.open_mr(repo.remote, branch)
    return ok


def plan_lines(ctx: Context, labels: list[tuple[str, str, list[str]]], repos: list[Repo]) -> list[str]:
    host = ctx.host
    lines = [f"{host.name} 쓰기 계정: {ctx.account}", f"{host.name} 쓰기 대상: {host.target(ctx.group)}"]
    lines += [f"만들 라벨: {scope}: {', '.join(missing)}" for scope, _, missing in labels if missing]
    for _, wanted, line, _ in STAGES:
        lines += [line(host, r) for r in repos if wanted(r)]
    return lines


def dev_source(repo: Repo) -> str:
    if not repo.head:
        return "첫 커밋"
    return f"{repo.default}@{(repo.base_sha or '')[:12]}"


def mr_plan(host: Host, repo: Repo) -> str:
    issue = f"#{repo.issue}" if repo.issue else "새로"
    mr = f"{host.mr_word} {host.mr_mark}{repo.mr}" if repo.mr else "새로"
    return f"issue {issue} → {repo.branch or '새로'} → {mr} (→ dev), 파일 {len(repo.targets)}개"


def approval_value(lines: list[str]) -> str:
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:12]


def missing_labels(ctx: Context, repos: list[Repo]) -> list[tuple[str, str, list[str]]] | None:
    labels = []
    for scope, endpoint in ctx.host.label_scopes(ctx.group, repos):
        missing = ctx.host.missing_labels(endpoint)
        if missing is None:
            ctx.report.append("실패 라벨 조회")
            return None
        labels.append((scope, endpoint, missing))
    return labels


def plan(ctx: Context, repos: list[Repo], approve: str | None) -> None:
    """Print the write plan; with a matching approval value, write it."""
    labels = missing_labels(ctx, repos) or []
    ready = [repo for repo in repos if read_repo(ctx, repo)]
    lines = plan_lines(ctx, labels, ready)
    if len(lines) == 2:
        ctx.report.extend(lines)
        return
    # 승인 후 다른 사람이 저장소를 바꿀 수 있다. 지금 다시 산출한 작업 목록이 승인 값과 일치할 때만 쓴다.
    value = approval_value(lines)
    ctx.report.extend((*lines, f"승인 값: {value}"))
    if approve is None:
        return
    if approve != value:
        ctx.report.append("승인과 다름")
        return
    write_labels(ctx, labels)
    for repo in ready:
        Writer(ctx, repo).run()


def write_labels(ctx: Context, labels: list[tuple[str, str, list[str]]]) -> None:
    for scope, endpoint, missing in labels:
        failed = False
        for label in missing:
            if ctx.host.create_label(endpoint, label):
                ctx.report.append(f"만듦 라벨 {scope} {label}")
            else:
                failed = True
        if failed:
            ctx.report.append(f"실패 라벨 {scope}")


class Writer:
    """The approved writes for one repository, in 3.4 order. A failed stage stops the repository."""

    def __init__(self, ctx: Context, repo: Repo):
        self.ctx, self.repo, self.host, self.report = ctx, repo, ctx.host, ctx.report

    def run(self) -> None:
        steps = {stage: write for stage, _, _, write in STAGES}
        stages = self.repo.stages()
        for index, stage in enumerate(stages):
            if not steps[stage](self):
                if stages[index + 1:]:
                    self.report.append(f"사람 몫 {self.repo.name}: {', '.join(stages[index + 1:])}")
                return

    def fail(self, kind: str) -> bool:
        self.report.append(f"실패 {kind} {self.repo.name}")
        return False

    def first_commit(self) -> bool:
        repo = self.repo
        if git(repo.path, "symbolic-ref", "--short", "HEAD").stdout.strip() != "main":
            git(repo.path, "symbolic-ref", "HEAD", "refs/heads/main")
        if not (
            git_ok(repo.path, "add", "--", *repo.targets)
            and git_ok(repo.path, "commit", "-q", "-m", FIRST_MESSAGE)
            and git_ok(repo.path, "push", "-q", "origin", "main")
        ):
            return self.fail("첫 커밋")
        repo.base_sha = git(repo.path, "rev-parse", "HEAD").stdout.strip()
        self.report.append(f"만듦 첫 커밋 {repo.name} {repo.base_sha[:12]}")
        return True

    def create_dev(self) -> bool:
        if not self.repo.base_sha or not self.host.create_branch(self.repo.remote, "dev", self.repo.base_sha):
            return self.fail("branch")
        self.report.append(f"만듦 branch {self.repo.name} dev")
        return True

    def change_default(self) -> bool:
        repo = self.repo
        previous = repo.default or "없음"
        self.report.append(f"이전 값 {repo.name}: 기본 branch {previous}; 보호 {', '.join(repo.protected) or '없음'}")
        self.report.append(f"사람 몫 되돌리기 {repo.name}: {self.host.undo(repo.remote, repo.default, repo.unprotected)}")
        if not self.host.set_default(repo.remote, "dev"):
            return self.fail("기본 branch")
        self.report.append(f"바꿈 기본 branch {repo.name} {previous} → dev")
        return True

    def protect(self) -> bool:
        for branch in self.repo.unprotected:
            status = self.host.protect(self.repo.remote, branch)
            if status == 409:
                # D30: already protected since the plan (GitLab protects the default branch on the first push).
                # Same as a protection GET 200: protected, values not compared.
                self.report.append(f"건너뜀 보호 {self.repo.name} {branch}: 이미 보호됨")
                continue
            if status != 200:
                return self.fail("보호")
            self.report.append(f"만듦 보호 {self.repo.name} {branch}")
        return True

    def form(self, name: str, heading: str, items: list[str]) -> str:
        text = (self.ctx.forms / name).read_text(encoding="utf-8")
        listing = "".join(f"- `{item}`\n" for item in items)
        return text.replace(f"{heading}\n\n", f"{heading}\n\n{listing}\n", 1)

    def setup_mr(self) -> bool:
        repo = self.repo
        if repo.issue is None:
            repo.issue = self.host.create_issue(repo.remote, SETUP_TITLE, self.form("chore.md", "## 할 일", repo.targets))
            if repo.issue is None:
                return self.fail("issue")
            self.report.append(f"만듦 issue {repo.name} #{repo.issue}")
        branch = setup_branch(repo.issue, self.ctx.account)
        committed = self.ensure_commit(branch)
        if committed is not True:
            return committed is None
        if not self.push(branch):
            return self.fail("push")
        self.open_mr(branch)
        if git(repo.path, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip() == branch:
            self.report.append(f"사람 몫 {repo.name}: 셋팅 MR merge 뒤 dev로 돌아감")
        return True

    def has_targets(self, branch: str) -> bool:
        listed = git(self.repo.path, "ls-tree", "-r", "--name-only", "-z", f"refs/heads/{branch}")
        return listed.returncode == 0 and set(self.repo.targets) <= set(listed.stdout.split("\0"))

    def ensure_commit(self, branch: str) -> bool | None:
        """True when the branch holds the target files, None when left to a person, False on failure."""
        repo = self.repo
        local = git_ok(repo.path, "rev-parse", "--verify", "-q", f"refs/heads/{branch}")
        if not local and repo.remote_branch_sha:
            local = git_ok(repo.path, "fetch", "-q", "origin", f"refs/heads/{branch}:refs/heads/{branch}")
        if local and self.has_targets(branch):
            return True
        # 사용자 변경이 셋팅 커밋에 섞일 수 있으므로 브랜치를 바꾸기 전에 작업 트리를 확인한다.
        blocked = self.work_tree_block(branch)
        if blocked is not None:
            self.report.append(f"사람 몫 {repo.name}: 작업 트리 정리 뒤 다시 부름 {blocked}")
            return None
        if not self.switch(branch, local):
            return self.fail("커밋")
        return self.commit(branch)

    def work_tree_block(self, branch: str) -> str | None:
        """3.5 work tree condition: None when the setup commit may go ahead, else `(<n>건)[ 지금 branch <이름>]`."""
        repo = self.repo
        current = git(repo.path, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
        status = git(repo.path, "status", "--porcelain", "-z", "--untracked-files=all").stdout
        allowed = {f"?? {path}" for path in repo.targets}
        outside = [entry for entry in status.split("\0") if entry and entry not in allowed]
        # Any protected branch or the setup branch, even after this or an earlier run changed the default branch.
        branch_ok = current in {*self.ctx.protected, branch}
        if not outside and branch_ok:
            return None
        return f"({len(outside)}건)" + ("" if branch_ok else f" 지금 branch {current or '없음'}")

    def switch(self, branch: str, local: bool) -> bool:
        path = self.repo.path
        if local:
            return git_ok(path, "switch", "-q", branch)
        return git_ok(path, "fetch", "-q", "origin", "refs/heads/dev") and git_ok(path, "switch", "-q", "-c", branch, "FETCH_HEAD")

    def commit(self, branch: str) -> bool:
        path = self.repo.path
        if not git_ok(path, "add", "--", *self.repo.targets):
            return self.fail("커밋")
        result = git(path, "commit", "-q", "-m", f"[#{self.repo.issue}] chore: 과제 체계 셋팅 (init)")
        if result.returncode:
            self.fail("커밋")
            first = next((line for line in result.stderr.splitlines() if line.strip()), "")
            if first:
                self.report.append(first)
            return False
        sha = git(path, "rev-parse", "HEAD").stdout.strip()
        self.report.append(f"만듦 커밋 {self.repo.name} {sha[:12]}")
        return True

    def push(self, branch: str) -> bool:
        local = git(self.repo.path, "rev-parse", f"refs/heads/{branch}").stdout.strip()
        if local and local == self.repo.remote_branch_sha:
            return True
        return git_ok(self.repo.path, "push", "-q", "origin", f"refs/heads/{branch}:refs/heads/{branch}")

    def open_mr(self, branch: str) -> None:
        repo, host = self.repo, self.host
        if repo.mr:
            self.report.append(f"건너뜀 {host.mr_word} {repo.name} {host.mr_mark}{repo.mr}")
            return
        body = self.form("merge_request.md", "## 변경 내용", repo.targets).replace("Closes #\n", f"Closes #{repo.issue}\n", 1)
        number = host.create_mr(repo.remote, branch, f"[#{repo.issue}] chore: 과제 체계 셋팅 (init)", body)
        if number is None:
            self.fail("MR")
        else:
            self.report.append(f"만듦 {host.mr_word} {repo.name} {host.mr_mark}{number}")


# One row per write stage, in 3.4 order: (stage, wanted for a repository, plan line, write).
STAGES = (
    ("첫 커밋", lambda r: not r.head, lambda h, r: f"첫 커밋: {r.name}: main에 파일 {len(r.targets)}개",
     Writer.first_commit),
    ("dev 만들기", lambda r: not r.dev, lambda h, r: f"dev 만들기: {r.name}: {dev_source(r)}", Writer.create_dev),
    ("기본 branch", lambda r: r.default != "dev", lambda h, r: f"기본 branch: {r.name}: {r.default or '없음'} → dev",
     Writer.change_default),
    ("보호", lambda r: bool(r.unprotected), lambda h, r: f"보호 branch: {r.name}: {', '.join(r.unprotected)}",
     Writer.protect),
    ("셋팅 MR", Repo.wants_mr, lambda h, r: f"셋팅 MR: {r.name}: {mr_plan(h, r)}", Writer.setup_mr),
)
