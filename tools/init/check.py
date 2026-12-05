"""Setup check `--check` (F-PL-26 3.8): local git reads, `git ls-remote` and host GETs only."""

from __future__ import annotations

from pathlib import Path

from common import git
from hosts import Host, adapter_for, origin_url, split_remote
from remote import SETUP_TITLE


def hooks_connected(repo: Path, plugin: Path, config: Path) -> bool:
    for key, expected in (("core.hooksPath", plugin / "harness/hooks"), ("project.config", config)):
        actual = git(repo, "config", "--path", "--get", key)
        try:
            if actual.returncode or not (repo / actual.stdout.rstrip("\n")).samefile(expected):
                return False
        except OSError:
            return False
    return True


def remote_default(repo: Path) -> str | None:
    result = git(repo, "ls-remote", "--symref", "origin", "HEAD")
    for line in result.stdout.splitlines():
        if line.startswith("ref: refs/heads/") and line.endswith("\tHEAD"):
            return line[len("ref: refs/heads/"):-len("\tHEAD")]
    return None


def remote_lines(host: Host, account: str | None, repo: Path, path: str, expected: list[str]) -> list[str]:
    name = repo.name
    lines = []
    default = remote_default(repo)
    if default != "dev":
        lines.append(f"셋팅 안 됨 {name}: 기본 branch {default or '없음'}")
    _, files = host.tree(path, "dev")
    missing = [item for item in expected if item not in files]
    if missing:
        lines.append(f"셋팅 안 됨 {name}: dev에 없음 {', '.join(missing)}")
    if account:
        _, issue = host.open_issue(path, SETUP_TITLE, account)
        mr = host.open_mr(path, f"chore/{issue}-{account}")[1] if issue else None
        if mr:
            lines.append(f"셋팅 안 됨 {name}: 셋팅 MR merge 전 {host.mr_mark}{mr}")
    return lines


def repo_lines(host: Host | None, account: str | None, repo: Path, expected: list[str], hooked: bool) -> list[str]:
    lines = [] if hooked else [f"셋팅 안 됨 {repo.name}: hook 연결"]
    url = origin_url(repo)
    remote = split_remote(url) if url else None
    if remote is None:
        return [*lines, f"셋팅 안 됨 {repo.name}: 확인 못 함 (origin 없음)"]
    if host is None:
        return [*lines, f"셋팅 안 됨 {repo.name}: 확인 못 함 ({adapter_for(remote[0]).cli} 인증 없음)"]
    return lines + remote_lines(host, account, repo, remote[1], expected)


def check(docs_ok: bool, docs: Path, targets: dict[Path, list[str]], plugin: Path, config: Path, host_name: str) -> list[str]:
    """Lines for every mismatch, or `셋팅 됨`."""
    host = adapter_for(host_name)
    authenticated = host.authenticated()
    account = host.account() if authenticated else None
    lines = [] if docs_ok else [f"셋팅 안 됨 {docs.name}: 문서 저장소에 구현 파일"]
    for repo, expected in targets.items():
        lines += repo_lines(host if authenticated else None, account, repo, expected, hooks_connected(repo, plugin, config))
    return lines or ["셋팅 됨"]
