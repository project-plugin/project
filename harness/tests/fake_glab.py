"""합성 `glab` 대역 (F-PL-24·F-PL-26 project-start 시험·QA). 인증 상태와 읽기(GET)만 모사하고 쓰기는 거절한다.

상태는 FAKE_HOST_STATE JSON(호스트·계정·그룹·저장소 → 로컬 bare·라벨·보호·issue), 모드는 FAKE_MODE 파일:
online(기본) | missing(issue 단건 조회만 404) | offline(인증 상태와 모든 호스트 요청 실패).
호출마다 FAKE_LOG에 "glab<TAB>호스트<TAB>동작<TAB>결과" 한 줄을 더한다. 허용 호스트 밖 요청은 실제로 보내지 않고 거절한다.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit


class Fail(Exception):
    def __init__(self, code: int):
        super().__init__(code)
        self.code = code


def log(host: str, action: str, result: str) -> None:
    with Path(os.environ["FAKE_LOG"]).open("a", encoding="utf-8") as target:
        target.write(f"glab\t{host}\t{action}\t{result}\n")


def git(bare: str, *args: str) -> str | None:
    result = subprocess.run(["git", "--git-dir", bare, *args], capture_output=True, text=True, encoding="utf-8", check=False)
    return result.stdout if result.returncode == 0 else None


class Api:
    def __init__(self, state: dict, mode: str, endpoint: str):
        parts = urlsplit(endpoint)
        self.state, self.mode, self.path = state, mode, parts.path
        self.query = {key: values[0] for key, values in parse_qs(parts.query).items()}

    def bare(self, project: str) -> str:
        bare = self.state["repos"].get(project)
        if bare is None:
            raise Fail(404)
        return bare

    def route(self) -> object:
        if self.path == "user":
            return {"username": self.state["account"], "id": 1}
        match = re.fullmatch(r"groups/([^/]+)(/labels)?", self.path)
        if match:
            if unquote(match[1]) != self.state["group"]:
                raise Fail(404)
            search = self.query.get("search")
            return [{"name": name} for name in self.state["labels"] if search in (None, name)] if match[2] else {"id": 1}
        match = re.fullmatch(r"projects/([^/]+)(?:/(.*))?", self.path)
        if not match:
            raise Fail(404)
        return self.project(unquote(match[1]), match[2] or "")

    def project(self, project: str, rest: str) -> object:
        bare = self.bare(project)
        if rest == "":
            head = (git(bare, "symbolic-ref", "--short", "HEAD") or "").strip()
            return {"default_branch": head if git(bare, "rev-parse", "--verify", "-q", head) else None,
                    "path_with_namespace": project}
        found = re.fullmatch(r"repository/branches/(.+)", rest)
        if found:
            sha = git(bare, "rev-parse", "--verify", "-q", f"refs/heads/{unquote(found[1])}")
            if not sha:
                raise Fail(404)
            return {"name": unquote(found[1]), "commit": {"id": sha.strip()}}
        if rest == "repository/tree":
            listed = git(bare, "ls-tree", "-r", "--name-only", f"refs/heads/{self.query.get('ref', '')}")
            if listed is None:
                raise Fail(404)
            return [{"path": path, "type": "blob"} for path in listed.splitlines()]
        return self.records(project, rest)

    def records(self, project: str, rest: str) -> object:
        found = re.fullmatch(r"protected_branches/(.+)", rest)
        if found:
            if unquote(found[1]) not in self.state.get("protected", {}).get(project, []):
                raise Fail(404)
            return {"name": unquote(found[1])}
        issues = self.state.get("issues", {}).get(project, [])
        if rest == "issues":
            author = self.query.get("author_username")
            return [self.issue(project, item) for item in issues
                    if item["state"] == "opened" and author in (None, item["author"])]
        found = re.fullmatch(r"issues/(\d+)", rest)
        if found:
            item = next((item for item in issues if item["iid"] == int(found[1])), None)
            if item is None or self.mode == "missing":
                raise Fail(404)
            return self.issue(project, item)
        if rest == "merge_requests":
            return []
        raise Fail(404)

    def issue(self, project: str, item: dict) -> dict:
        return {"iid": item["iid"], "title": item["title"], "state": item["state"],
                "author": {"username": item["author"]},
                "web_url": f"https://{self.state['host']}/{project}/-/issues/{item['iid']}"}


def options(args: list[str]) -> tuple[str, str, str]:
    """(호스트, 메서드, endpoint)."""
    host, method, endpoint, index = "", "GET", "", 0
    while index < len(args):
        arg = args[index]
        if arg in ("--hostname", "-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"):
            value = args[index + 1] if index + 1 < len(args) else ""
            host = value if arg == "--hostname" else host
            method = value.upper() if arg in ("-X", "--method") else ("POST" if method == "GET" and arg != "--hostname" else method)
            index += 2
        else:
            endpoint = endpoint if arg.startswith("--") else arg
            index += 1
    return host, method, endpoint


def main(argv: list[str]) -> int:
    state = json.loads(Path(os.environ["FAKE_HOST_STATE"]).read_text(encoding="utf-8"))
    mode = Path(os.environ["FAKE_MODE"]).read_text(encoding="utf-8").strip() if Path(os.environ["FAKE_MODE"]).is_file() else "online"
    host, method, endpoint = options(argv[2:] if argv[:2] == ["auth", "status"] else argv[1:])
    action = "auth status" if argv[:2] == ["auth", "status"] else f"{method} {endpoint}"
    if host != state["host"]:
        log(host, action, "거절 (허용 목록 밖)")
        print(f"glab: 합성 대역: 허용 목록 밖 호스트 {host}", file=sys.stderr)
        return 1
    if mode == "offline":
        log(host, action, "실패 (offline)")
        print("glab: dial tcp: lookup failed (HTTP 0)", file=sys.stderr)
        return 1
    if argv[:2] == ["auth", "status"]:
        log(host, action, "정상")
        return 0
    if argv[:1] != ["api"] or method != "GET":
        log(host, action, "거절 (쓰기)")
        print("glab: 합성 대역은 쓰기를 받지 않음 (HTTP 403)", file=sys.stderr)
        return 1
    try:
        body = Api(state, mode, endpoint).route()
    except Fail as failure:
        log(host, action, f"{failure.code}")
        print(f"glab: {failure.code} Not Found (HTTP {failure.code})", file=sys.stderr)
        return 1
    log(host, action, "200")
    print(json.dumps(body, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
