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


def git(*args: str, cwd: str | Path | None = None) -> str:
    result = subprocess.run(
        ["git", *args], capture_output=True, text=True, encoding="utf-8", cwd=cwd
    )
    return result.stdout.strip() if result.returncode == 0 else ""


# cwd는 git을 돌릴 기준 폴더다. 없으면 지금 작업 폴더(기존 동작)다.
def repo_root(cwd: str | Path | None = None) -> Path:
    return Path(git("rev-parse", "--show-toplevel", cwd=cwd) or cwd or ".").resolve()


def config_path(cwd: str | Path | None = None) -> Path | None:
    configured = git("config", "--get", "project.config", cwd=cwd)
    base = repo_root(cwd) if cwd is not None else Path()  # 상대 경로는 cwd가 있으면 그 저장소 루트에서 푼다
    candidates = [base / configured] if configured else []
    candidates.append(repo_root(cwd).parent / "docs" / "project.toml")
    for path in candidates:
        if path.is_file():
            return path
    return None


def max_file_bytes(data: dict) -> int:
    """`[data] max_file_mb`를 바이트로 바꾼다(0이면 상한 없음). pre-commit의 큰 파일 검사와 같은 식이다."""
    return int(float(data.get("max_file_mb", 0)) * 1024 * 1024)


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
