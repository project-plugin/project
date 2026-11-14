"""과제 설정(project.toml)을 찾아 읽는다. 표준 라이브러리만 쓴다."""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

# Windows 기본 콘솔 인코딩(cp949)에서 한글이 깨지지 않게 한다.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], capture_output=True, text=True, encoding="utf-8"
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def repo_root() -> Path:
    return Path(git("rev-parse", "--show-toplevel") or ".").resolve()


def config_path() -> Path | None:
    configured = git("config", "--get", "project.config")
    candidates = [Path(configured)] if configured else []
    candidates.append(repo_root().parent / "docs" / "project.toml")
    for path in candidates:
        if path.is_file():
            return path
    return None


def load() -> dict:
    path = config_path()
    if path is None:
        fail(
            "과제 설정(project.toml)을 찾지 못했습니다. "
            "`python <project>/harness/install.py <project.toml>`로 연결하세요."
        )
    with path.open("rb") as f:
        return tomllib.load(f)


def fail(message: str) -> None:
    print(f"[harness] {message}", file=sys.stderr)
    sys.exit(1)
