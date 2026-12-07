"""Test double for `gh` and `glab` (F-PL-26 5): a host whose repositories are local bare repositories.

The executable name chooses the CLI. Every call is logged as one JSON line with the arguments, the
line count of the report file at that moment (`report_lines`) and the branches of the bare origin the
endpoint names. State (labels, protection, issues, MRs, injected failures) is a JSON file.
Response bodies carry the marker `BODYMARK` so tests can check that bodies are not printed.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

GH_403 = "gh: Upgrade to GitHub Pro or make this repository public to enable this feature. (HTTP 403)"


class Fail(Exception):
    def __init__(self, code: int):
        super().__init__(code)
        self.code = code


def git(bare: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(bare), *args], capture_output=True, text=True, check=False)


class Host:
    def __init__(self, cli: str, args: list[str], state: dict):
        self.cli, self.args, self.state = cli, args, state
        self.method, self.fields, self.endpoint, self.host = "GET", {}, "", ""
        rest = args[1:]
        index = 0
        while index < len(rest):
            arg = rest[index]
            if arg in ("--hostname", "-X", "--method", "-f", "-F", "--raw-field", "--field"):
                value = rest[index + 1]
                index += 2
                if arg == "--hostname":
                    self.host = value
                elif arg in ("-X", "--method"):
                    self.method = value.upper()
                else:
                    key, _, item = value.partition("=")
                    self.fields[key] = item
            elif arg == "--paginate":
                index += 1
            else:
                self.endpoint = arg
                index += 1
        if self.fields and self.method == "GET" and "-X" not in rest:
            self.method = "POST"
        parts = urlsplit(self.endpoint)
        self.path = parts.path
        self.query = {key: values[0] for key, values in parse_qs(parts.query).items()}
        self.repo = None

    def bare(self) -> Path:
        return Path(self.state["remotes"]) / ("github.com" if self.cli == "gh" else self.host) / f"{self.repo}.git"

    def branches(self) -> list[str]:
        if not self.repo or not self.bare().is_dir():
            return []
        return git(self.bare(), "for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.split()

    def fail_if(self, key: str) -> None:
        code = self.state.get("fail", {}).get(key)
        if code:
            raise Fail(code)

    def sha(self, branch: str) -> str | None:
        if not self.bare().is_dir():
            return None
        result = git(self.bare(), "rev-parse", "--verify", "-q", f"refs/heads/{branch}")
        return result.stdout.strip() if result.returncode == 0 else None

    def default(self) -> str | None:
        if not self.bare().is_dir():
            raise Fail(404)
        head = git(self.bare(), "symbolic-ref", "--short", "HEAD").stdout.strip()
        if self.sha(head):
            return head
        return "main" if self.cli == "gh" else None

    def tree(self, branch: str) -> list[str]:
        self.empty_409()
        if not self.sha(branch):
            raise Fail(404)
        return git(self.bare(), "ls-tree", "-r", "--name-only", f"refs/heads/{branch}").stdout.splitlines()

    def empty_409(self) -> None:
        # Real GitHub answers git data reads on a repository with no commits with 409.
        if self.cli == "gh" and self.state.get("gh_empty_409") and not self.branches():
            raise Fail(409)

    def route(self) -> object:
        if self.path == "user":
            return {"username": self.state["account"], "login": self.state["account"]}
        if self.cli == "glab":
            return self.gitlab()
        return self.github()

    # ---------------------------------------------------------------- GitLab
    def gitlab(self) -> object:
        match = re.fullmatch(r"groups/([^/]+)(/labels)?", self.path)
        if match:
            scope = unquote(match[1])
            return self.labels(scope) if match[2] else {"id": 1}
        match = re.fullmatch(r"projects/([^/]+)(?:/(.*))?", self.path)
        if not match:
            raise Fail(404)
        self.repo = unquote(match[1])
        rest = match[2] or ""
        handlers = [
            (r"", self.gl_project), (r"repository/branches(?:/(.+))?", self.gl_branch),
            (r"repository/tree", lambda: [{"path": p, "type": "blob"} for p in self.tree(self.query["ref"])]),
            (r"protected_branches(?:/(.+))?", self.protection), (r"issues", self.issues),
            (r"merge_requests(?:/\d+/merge)?", self.mrs),
        ]
        for pattern, handler in handlers:
            found = re.fullmatch(pattern, rest)
            if found:
                self.item = unquote(found[1]) if found.groups() and found[1] else None
                return handler()
        raise Fail(404)

    def gl_project(self) -> object:
        if self.method == "PUT":
            return self.set_default(self.fields["default_branch"])
        return {"default_branch": self.default(), "path_with_namespace": self.repo, "note": "BODYMARK"}

    def gl_branch(self) -> object:
        if self.method == "POST":
            return self.create_branch(self.fields["branch"], self.fields["ref"])
        sha = self.sha(self.item)
        if not sha:
            raise Fail(404)
        return {"name": self.item, "commit": {"id": sha}}

    # ---------------------------------------------------------------- GitHub
    def github(self) -> object:
        match = re.fullmatch(r"repos/([^/]+/[^/]+)(?:/(.*))?", self.path)
        if not match:
            raise Fail(404)
        self.repo = match[1]
        rest = match[2] or ""
        handlers = [
            (r"", self.gh_repo), (r"labels", lambda: self.labels(self.repo)),
            (r"git/ref/heads/(.+)", self.gh_ref), (r"git/refs", self.gh_ref),
            (r"git/trees/([^/]+)", lambda: {"tree": [{"path": p, "type": "blob"} for p in self.tree(self.item)]}),
            (r"branches/(.+)/protection", self.protection), (r"issues", self.issues), (r"pulls(?:/\d+/merge)?", self.mrs),
        ]
        for pattern, handler in handlers:
            found = re.fullmatch(pattern, rest)
            if found:
                self.item = found[1] if found.groups() and found[1] else None
                return handler()
        raise Fail(404)

    def gh_repo(self) -> object:
        if self.method == "PATCH":
            return self.set_default(self.fields["default_branch"])
        return {"default_branch": self.default(), "full_name": self.repo, "note": "BODYMARK"}

    def gh_ref(self) -> object:
        if self.method == "POST":
            return self.create_branch(self.fields["ref"].removeprefix("refs/heads/"), self.fields["sha"])
        self.empty_409()
        sha = self.sha(self.item)
        if not sha:
            raise Fail(404)
        return {"ref": f"refs/heads/{self.item}", "object": {"sha": sha}}

    # ---------------------------------------------------------------- shared
    def labels(self, scope: str) -> object:
        present = self.state.setdefault("labels", {}).setdefault(scope, [])
        if self.method == "POST":
            self.fail_if("label")
            present.append(self.fields["name"])
            return {"name": self.fields["name"], "note": "BODYMARK"}
        search = self.query.get("search")
        rows = [{"name": name} for name in present if search is None or search in name]
        return rows

    def set_default(self, branch: str) -> object:
        self.fail_if("default")
        git(self.bare(), "symbolic-ref", "HEAD", f"refs/heads/{branch}")
        return {"default_branch": branch, "note": "BODYMARK"}

    def create_branch(self, branch: str, sha: str) -> object:
        self.fail_if("branch")
        if git(self.bare(), "update-ref", f"refs/heads/{branch}", sha).returncode:
            raise Fail(400)
        return {"name": branch, "note": "BODYMARK"}

    def protection(self) -> object:
        protected = self.state.setdefault("protected", {}).setdefault(self.repo, [])
        branch = self.item or self.fields.get("name")
        if self.method == "GET":
            code = self.state.get("protect_get", {}).get(self.repo)
            if code:
                raise Fail(code)
            if branch not in protected:
                raise Fail(404)
            return {"name": branch, "note": "BODYMARK"}
        if self.method == "DELETE":
            if branch in protected:
                protected.remove(branch)
            return {}
        if self.state.get("auto_protect_default") and branch == "main" and self.sha("main") and branch not in protected:
            # GitLab protects the default branch when the first push creates it.
            protected.append(branch)
        if branch in protected:
            raise Fail(409)
        self.fail_if("protect")
        protected.append(branch)
        return {"name": branch, "note": "BODYMARK"}

    def number(self) -> int:
        self.state["next"] = self.state.get("next", 0) + 1
        return self.state["next"]

    def issues(self) -> object:
        issues = self.state.setdefault("issues", {}).setdefault(self.repo, [])
        if self.method == "POST":
            self.fail_if(f"issue {self.repo}")
            issue = {"n": self.number(), "title": self.fields["title"], "author": self.state["account"], "state": "open"}
            issues.append(issue)
            return {"iid": issue["n"], "number": issue["n"], "note": "BODYMARK"}
        return [self.issue_body(issue) for issue in issues if issue["state"] == "open"]

    def issue_body(self, issue: dict) -> dict:
        if self.cli == "glab":
            return {"iid": issue["n"], "title": issue["title"], "author": {"username": issue["author"]}}
        return {"number": issue["n"], "title": issue["title"], "user": {"login": issue["author"]}}

    def mrs(self) -> object:
        mrs = self.state.setdefault("mrs", {}).setdefault(self.repo, [])
        if self.method == "POST":
            self.fail_if(f"mr {self.repo}")
            source = self.fields.get("source_branch") or self.fields.get("head")
            mr = {"n": self.number(), "source": source, "target": self.fields.get("target_branch") or self.fields.get("base"),
                  "state": "open"}
            mrs.append(mr)
            return {"iid": mr["n"], "number": mr["n"], "note": "BODYMARK"}
        source = self.query.get("source_branch") or self.query.get("head", "").partition(":")[2]
        key = "iid" if self.cli == "glab" else "number"
        return [{key: mr["n"]} for mr in mrs if mr["state"] == "open" and mr["source"] == source]


def main() -> int:
    cli = Path(sys.argv[0]).name
    args = sys.argv[1:]
    state_path = Path(os.environ["FAKE_STATE"])
    state = json.loads(state_path.read_text(encoding="utf-8"))
    report = Path(os.environ.get("FAKE_REPORT", "")) if os.environ.get("FAKE_REPORT") else None
    report_lines = len(report.read_text(encoding="utf-8").splitlines()) if report and report.is_file() else 0
    if args[:2] == ["auth", "status"]:
        log(cli, args, report_lines, [])
        return 0 if state.get("auth", True) else 1
    host = Host(cli, args, state)
    code, body = 0, None
    try:
        body = host.route()
    except Fail as failure:
        code = failure.code
    log(cli, args, report_lines, host.branches(), code)
    state_path.write_text(json.dumps(state), encoding="utf-8")
    if code:
        print(json.dumps({"message": "BODYMARK"}))
        if code == 403 and cli == "gh" and "protection" in host.path:
            print(GH_403, file=sys.stderr)
        else:
            print(f"{cli}: BODYMARK error (HTTP {code})", file=sys.stderr)
        return 1
    print(json.dumps(body))
    return 0


def log(cli: str, args: list[str], report_lines: int, branches: list[str], code: int = 0) -> None:
    entry = {"cli": cli, "args": args, "report_lines": report_lines, "branches": branches, "code": code}
    with Path(os.environ["FAKE_LOG"]).open("a", encoding="utf-8") as target:
        target.write(json.dumps(entry) + "\n")


if __name__ == "__main__":
    sys.exit(main())
