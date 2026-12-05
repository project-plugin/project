"""Host detection and host adapters (F-PL-26 3.1).

CP-30: the host differences live only in the adapter classes below. One flow uses them.
"""

from __future__ import annotations

import os
import re
import shlex
from pathlib import Path
from urllib.parse import quote, urlsplit

from common import command, git, http_status, response
from work_types import TYPES

def origin_url(repo: Path) -> str | None:
    # The configured URL, without insteadOf rewriting, names the host the project uses.
    url = git(repo, "config", "--get", "remote.origin.url").stdout.strip()
    return url or None


def split_remote(url: str) -> tuple[str, str] | None:
    """(lower-case host, repository path without `.git`) of an https, ssh or scp-like URL."""
    if "://" in url:
        try:
            parts = urlsplit(url)
            host, path = parts.hostname, parts.path
        except ValueError:
            return None
    else:
        match = re.fullmatch(r"(?:[^@/]+@)?([^:/]+):(.+)", url)
        if not match:
            return None
        host, path = match[1], match[2]
    path = path.strip("/").removesuffix(".git")
    return (host.lower(), path) if host and path else None


def adapter_for(host: str) -> Host:
    return GitHub(host) if host.lower() == "github.com" else GitLab(host)


class Host:
    """Calls one host CLI. Subclasses fill in endpoints and field names."""

    name = cli = mr_word = mr_mark = ""
    token_names: tuple[str, ...] = ()
    forms: dict[str, str] = {}

    def __init__(self, host: str):
        self.host = host.lower()

    def run(self, *args: str):
        env = dict(os.environ)
        # CP-29: use the local CLI login, not a token from the environment.
        for name in self.token_names:
            env.pop(name, None)
        return command(self.cli, *args, env=env)

    def api(self, endpoint: str, *options: str):
        return self.run("api", "--hostname", self.host, *options, endpoint)

    def get(self, endpoint: str, *, paginate: bool = False) -> tuple[int, object]:
        result = self.api(endpoint, *(("--paginate",) if paginate else ()))
        return http_status(result), response(result)

    def send(self, method: str, endpoint: str, *fields: str) -> tuple[int, object]:
        options = ["-X", method]
        for field in fields:
            options += ["-F" if field.startswith("@") else "-f", field.lstrip("@")]
        result = self.api(endpoint, *options)
        return http_status(result), response(result)

    def authenticated(self) -> bool:
        return self.run("auth", "status", "--hostname", self.host).returncode == 0

    def command_line(self, method: str, endpoint: str, *fields: str) -> str:
        options = [f"-f {shlex.quote(field)}" for field in fields]
        return " ".join([self.cli, "api", "--hostname", self.host, "-X", method, *options, shlex.quote(endpoint)])

    def open_issue(self, path: str, title: str, account: str) -> tuple[bool, int | None]:
        status, data = self.get(self.issues_query(path, account), paginate=True)
        if status != 200 or not isinstance(data, list):
            return False, None
        numbers = [
            item[self.number_key] for item in data
            if isinstance(item, dict) and item.get("title") == title and self.authored(item, account)
            and isinstance(item.get(self.number_key), int) and "pull_request" not in item
        ]
        return True, min(numbers, default=None)

    def open_mr(self, path: str, branch: str) -> tuple[bool, int | None]:
        status, data = self.get(self.mr_query(path, branch), paginate=True)
        if status != 200 or not isinstance(data, list):
            return False, None
        numbers = [item[self.number_key] for item in data if isinstance(item, dict) and isinstance(item.get(self.number_key), int)]
        return True, min(numbers, default=None)

    def created_number(self, status: int, data: object) -> int | None:
        number = data.get(self.number_key) if isinstance(data, dict) else None
        return number if status == 200 and isinstance(number, int) else None

    def protection(self, path: str, branch: str) -> str:
        status, _ = self.get(self.protection_path(path, branch))
        return {200: "보호됨", 404: "보호 안 됨", 403: "거부"}.get(status, "실패")


class GitLab(Host):
    name, cli, mr_word, mr_mark = "GitLab", "glab", "MR", "!"
    token_names = ("GITLAB_TOKEN", "GITLAB_ACCESS_TOKEN", "OAUTH_TOKEN")
    number_key = "iid"
    # CP-28: the form folder is a host value; templates/repo/forms holds the one source.
    forms = {
        "feature.md": ".gitlab/issue_templates/feature.md",
        "bugfix.md": ".gitlab/issue_templates/bugfix.md",
        "chore.md": ".gitlab/issue_templates/chore.md",
        "merge_request.md": ".gitlab/merge_request_templates/default.md",
    }

    @staticmethod
    def project(path: str) -> str:
        return f"projects/{quote(path, safe='')}"

    def account(self) -> str | None:
        _, data = self.get("user")
        name = data.get("username") if isinstance(data, dict) else None
        return name if isinstance(name, str) and name and name.isprintable() else None

    def target(self, group: str) -> str:
        return f"{self.host}/{group}"

    def group_ready(self, group: str, report: list[str]) -> bool:
        status, _ = self.get(f"groups/{quote(group, safe='')}")
        if status == 404:
            report.extend(("GitLab 조회 미확인 (그룹 없음)", "사람 몫 그룹 확인 뒤 다시 부름"))
        elif status != 200:
            report.append("실패 그룹 조회")
        return status == 200

    def label_scopes(self, group: str, repos: list) -> list[tuple[str, str]]:
        # Group labels: one scope however many repositories there are.
        return [(group, f"groups/{quote(group, safe='')}/labels")]

    def missing_labels(self, endpoint: str) -> list[str] | None:
        missing, failed = [], False
        for label in TYPES:
            status, data = self.get(f"{endpoint}?search={label}")
            if status != 200 or not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
                failed = True
            elif not any(item.get("name") == label for item in data):
                missing.append(label)
        return None if failed else missing

    def create_label(self, endpoint: str, label: str) -> bool:
        return self.send("POST", endpoint, f"name={label}", f"color={TYPES[label]}")[0] == 200

    def default_branch(self, path: str) -> tuple[int, str | None]:
        status, data = self.get(self.project(path))
        branch = data.get("default_branch") if isinstance(data, dict) else None
        return status, branch if isinstance(branch, str) and branch else None

    def branch_sha(self, path: str, branch: str) -> tuple[int, str | None]:
        status, data = self.get(f"{self.project(path)}/repository/branches/{quote(branch, safe='')}")
        commit = data.get("commit") if isinstance(data, dict) else None
        sha = commit.get("id") if isinstance(commit, dict) else None
        return status, sha if isinstance(sha, str) else None

    def tree(self, path: str, branch: str) -> tuple[int, set[str]]:
        status, data = self.get(
            f"{self.project(path)}/repository/tree?ref={quote(branch, safe='')}&recursive=true&per_page=100", paginate=True,
        )
        if status != 200 or not isinstance(data, list):
            return (0 if status == 200 else status), set()
        return 200, {item["path"] for item in data if isinstance(item, dict) and item.get("type") == "blob"}

    def protection_path(self, path: str, branch: str) -> str:
        return f"{self.project(path)}/protected_branches/{quote(branch, safe='')}"

    def create_branch(self, path: str, branch: str, sha: str) -> bool:
        return self.send("POST", f"{self.project(path)}/repository/branches", f"branch={branch}", f"ref={sha}")[0] == 200

    def set_default(self, path: str, branch: str) -> bool:
        return self.send("PUT", self.project(path), f"default_branch={branch}")[0] == 200

    def protect(self, path: str, branch: str) -> bool:
        return self.send(
            "POST", f"{self.project(path)}/protected_branches",
            f"name={branch}", "push_access_level=40", "merge_access_level=40",
        )[0] == 200

    def undo(self, path: str, previous: str | None, branches: list[str]) -> str:
        lines = [self.command_line("PUT", self.project(path), f"default_branch={previous}")] if previous else []
        lines += [f"{self.cli} api --hostname {self.host} -X DELETE {shlex.quote(self.protection_path(path, b))}" for b in branches]
        return "; ".join(lines)

    def issues_query(self, path: str, account: str) -> str:
        return f"{self.project(path)}/issues?state=opened&author_username={quote(account, safe='')}&per_page=100"

    @staticmethod
    def authored(item: dict, account: str) -> bool:
        author = item.get("author")
        return isinstance(author, dict) and author.get("username") == account

    def create_issue(self, path: str, title: str, body: str) -> int | None:
        return self.created_number(*self.send("POST", f"{self.project(path)}/issues", f"title={title}", f"description={body}"))

    def mr_query(self, path: str, branch: str) -> str:
        return f"{self.project(path)}/merge_requests?state=opened&source_branch={quote(branch, safe='')}&per_page=100"

    def create_mr(self, path: str, source: str, title: str, body: str) -> int | None:
        return self.created_number(*self.send(
            "POST", f"{self.project(path)}/merge_requests",
            f"source_branch={source}", "target_branch=dev", f"title={title}", f"description={body}",
        ))


class GitHub(Host):
    name, cli, mr_word, mr_mark = "GitHub", "gh", "PR", "#"
    token_names = ("GH_TOKEN", "GITHUB_TOKEN")
    number_key = "number"
    # CP-28: the form folder is a host value; templates/repo/forms holds the one source.
    forms = {
        "feature.md": ".github/ISSUE_TEMPLATE/feature.md",
        "bugfix.md": ".github/ISSUE_TEMPLATE/bugfix.md",
        "chore.md": ".github/ISSUE_TEMPLATE/chore.md",
        "merge_request.md": ".github/pull_request_template.md",
    }

    def get(self, endpoint: str, *, paginate: bool = False) -> tuple[int, object]:
        # An empty repository answers git/ref, git/trees and branch reads with 409: same as not there.
        status, data = super().get(endpoint, paginate=paginate)
        return (404 if status == 409 else status), data

    def account(self) -> str | None:
        _, data = self.get("user")
        name = data.get("login") if isinstance(data, dict) else None
        return name if isinstance(name, str) and name and name.isprintable() else None

    def target(self, group: str) -> str:
        return f"github.com/{group}"

    def group_ready(self, group: str, report: list[str]) -> bool:
        return True

    def label_scopes(self, group: str, repos: list) -> list[tuple[str, str]]:
        # Repository labels: every write target repository with a remote.
        return [(repo.name, f"repos/{repo.remote}/labels") for repo in repos]

    def missing_labels(self, endpoint: str) -> list[str] | None:
        status, data = self.get(f"{endpoint}?per_page=100", paginate=True)
        if status != 200 or not isinstance(data, list):
            return None
        present = {item.get("name", "").casefold() for item in data if isinstance(item, dict) and isinstance(item.get("name"), str)}
        return [label for label in TYPES if label not in present]

    def create_label(self, endpoint: str, label: str) -> bool:
        return self.send("POST", endpoint, f"name={label}", f"color={TYPES[label].removeprefix('#')}")[0] == 200

    def default_branch(self, path: str) -> tuple[int, str | None]:
        status, data = self.get(f"repos/{path}")
        branch = data.get("default_branch") if isinstance(data, dict) else None
        return status, branch if isinstance(branch, str) and branch else None

    def branch_sha(self, path: str, branch: str) -> tuple[int, str | None]:
        status, data = self.get(f"repos/{path}/git/ref/heads/{branch}")
        target = data.get("object") if isinstance(data, dict) else None
        sha = target.get("sha") if isinstance(target, dict) else None
        return status, sha if isinstance(sha, str) else None

    def tree(self, path: str, branch: str) -> tuple[int, set[str]]:
        status, data = self.get(f"repos/{path}/git/trees/{branch}?recursive=1")
        items = data.get("tree") if isinstance(data, dict) else None
        if status != 200 or not isinstance(items, list):
            return (0 if status == 200 else status), set()
        return 200, {item["path"] for item in items if isinstance(item, dict) and item.get("type") == "blob"}

    def protection_path(self, path: str, branch: str) -> str:
        return f"repos/{path}/branches/{branch}/protection"

    def create_branch(self, path: str, branch: str, sha: str) -> bool:
        return self.send("POST", f"repos/{path}/git/refs", f"ref=refs/heads/{branch}", f"sha={sha}")[0] == 200

    def set_default(self, path: str, branch: str) -> bool:
        return self.send("PATCH", f"repos/{path}", f"default_branch={branch}")[0] == 200

    def protect(self, path: str, branch: str) -> bool:
        return self.send(
            "PUT", self.protection_path(path, branch),
            "@required_status_checks=null", "@enforce_admins=true", "@restrictions=null",
            "@required_pull_request_reviews[required_approving_review_count]=0",
        )[0] == 200

    def undo(self, path: str, previous: str | None, branches: list[str]) -> str:
        lines = [self.command_line("PATCH", f"repos/{path}", f"default_branch={previous}")] if previous else []
        lines += [f"{self.cli} api --hostname {self.host} -X DELETE {shlex.quote(self.protection_path(path, b))}" for b in branches]
        return "; ".join(lines)

    def issues_query(self, path: str, account: str) -> str:
        return f"repos/{path}/issues?state=open&creator={quote(account, safe='')}&per_page=100"

    @staticmethod
    def authored(item: dict, account: str) -> bool:
        user = item.get("user")
        return isinstance(user, dict) and user.get("login") == account

    def create_issue(self, path: str, title: str, body: str) -> int | None:
        return self.created_number(*self.send("POST", f"repos/{path}/issues", f"title={title}", f"body={body}"))

    def mr_query(self, path: str, branch: str) -> str:
        owner = path.split("/", 1)[0]
        return f"repos/{path}/pulls?state=open&head={quote(owner + ':' + branch, safe=':')}&per_page=100"

    def create_mr(self, path: str, source: str, title: str, body: str) -> int | None:
        return self.created_number(*self.send(
            "POST", f"repos/{path}/pulls", f"head={source}", "base=dev", f"title={title}", f"body={body}",
        ))
