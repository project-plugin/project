"""Process helpers shared by the init modules."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path


def command(*args: str, cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
            encoding="utf-8", errors="replace", timeout=60, check=False,
        )
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "")
    except OSError:
        return subprocess.CompletedProcess(args, 127, "", "")


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return command("git", "-c", "core.precomposeunicode=false", *args, cwd=repo)


def git_ok(repo: Path, *args: str) -> bool:
    return git(repo, *args).returncode == 0


def json_values(text: str) -> object:
    """One JSON value, or the pages of a paginated response joined into one list."""
    decoder = json.JSONDecoder()
    values, index = [], 0
    text = text.strip()
    while index < len(text):
        value, index = decoder.raw_decode(text, index)
        values.append(value)
        while index < len(text) and text[index].isspace():
            index += 1
    if len(values) == 1:
        return values[0]
    if values and all(isinstance(value, list) for value in values):
        return [item for value in values for item in value]
    return None


def response(result: subprocess.CompletedProcess) -> object:
    if result.returncode == 0:
        try:
            return json_values(result.stdout)
        except ValueError:
            pass
    return None


def http_status(result: subprocess.CompletedProcess) -> int:
    """200 for success, the CLI's `(HTTP <n>)` code for an HTTP error, else 0."""
    if result.returncode == 0:
        return 200
    match = re.search(r"\(HTTP (\d{3})\)\s*$", result.stderr)
    return int(match[1]) if match else 0


def hooks_connected(repo: Path, plugin: Path, config: Path) -> bool:
    # 훅과 설정이 모두 같은 과제를 가리켜야 한다. 상대 경로와 절대 경로는 실제 파일을 기준으로 비교한다.
    for key, expected in (("core.hooksPath", plugin / "harness/hooks"), ("project.config", config)):
        actual = git(repo, "config", "--path", "--get", key)
        try:
            if actual.returncode or not (repo / actual.stdout.rstrip("\n")).samefile(expected):
                return False
        except OSError:
            return False
    return True


def setup_branch(issue: int, account: str) -> str:
    return f"chore/{issue}-{account}"
