"""과제 설정에 적힌 저장소마다 하네스를 건다.

    python project/harness/install.py docs/project.toml          # 걸기
    python project/harness/install.py docs/project.toml --remove # 풀기

workspace는 project.toml이 든 폴더의 상위 폴더다. 저장소 로컬 git 설정만 바꾸고
작업 트리는 건드리지 않는다.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tomllib
from pathlib import Path

HOOKS = (Path(__file__).parent / "hooks").resolve()

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=False)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="install.py",
        description="과제 설정(project.toml)에 적힌 저장소마다 하네스(git hook)를 걸거나 푼다.",
    )
    parser.add_argument("config", help="과제 설정 파일 경로 (예: docs/project.toml)")
    parser.add_argument("--remove", action="store_true", help="걸지 않고 풀기")
    args = parser.parse_args()
    config = Path(args.config).resolve()
    remove = args.remove
    with config.open("rb") as f:
        cfg = tomllib.load(f)
    workspace = config.parent.parent
    for name in cfg.get("workspace", {}).get("repos", []):
        repo = workspace / name
        if not (repo / ".git").exists():
            print(f"건너뜀: {repo} (git 저장소 아님)")
            continue
        if remove:
            git(repo, "config", "--unset", "core.hooksPath")
            git(repo, "config", "--unset", "project.config")
            print(f"해제: {name}")
        else:
            git(repo, "config", "core.hooksPath", HOOKS.as_posix())
            git(repo, "config", "project.config", config.as_posix())
            print(f"연결: {name} -> {HOOKS.as_posix()}")


if __name__ == "__main__":
    main()
