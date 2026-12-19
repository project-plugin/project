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


def config_candidates(cwd: str | Path | None = None) -> list[Path]:
    try:
        configured = git("config", "--get", "project.config", cwd=cwd)
        root = repo_root() if cwd is None else repo_root(cwd)
    except FileNotFoundError:
        configured = ""
        root = Path(cwd or ".").resolve()
    base = root if cwd is not None else Path()  # 상대 경로는 cwd가 있으면 그 저장소 루트에서 푼다
    # 저장소마다 설정을 따로 둘 수 있다. 지정한 파일이 없을 때만 형제 docs의 공용 설정을 찾는다.
    candidates = [base / configured] if configured else []
    return [*candidates, root.parent / "docs" / "project.toml"]


def config_path(cwd: str | Path | None = None) -> Path | None:
    return next((path for path in config_candidates(cwd) if path.is_file()), None)


def missing_message() -> str:
    paths = ", ".join(str(path.absolute()) for path in config_candidates())
    return (f"과제 설정을 찾지 못함 (찾아본 경로: {paths}). "
            "문서 저장소나 구현 저장소 안에서 돌리거나 git config project.config를 설정하세요")


def read_error(path: Path, exc: Exception) -> str:
    return f"과제 설정을 읽을 수 없음 ({path.absolute()}: {exc})"


def max_file_bytes(data: dict) -> int:
    """`[data] max_file_mb`를 바이트로 바꾼다(0이면 상한 없음). pre-commit의 큰 파일 검사와 같은 식이다."""
    return int(float(data.get("max_file_mb", 0)) * 1024 * 1024)


def load() -> dict:
    path = config_path()
    if path is None:
        fail(missing_message())
    try:
        with path.open("rb") as f:
            return tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        fail(read_error(path, exc))


def fail(message: str) -> None:
    print(f"[harness] {message}", file=sys.stderr)
    sys.exit(1)
