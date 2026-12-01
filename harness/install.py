"""과제 설정에 적힌 저장소마다 하네스를 건다.

    python project/harness/install.py docs/project.toml          # 걸기
    python project/harness/install.py docs/project.toml --remove # 풀기

workspace는 project.toml이 든 폴더의 상위 폴더다. 저장소 로컬 git 설정만 바꾸고
작업 트리는 건드리지 않는다.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

HOOKS = (Path(__file__).parent / "hooks").resolve()
HOOKS_KEY = "core.hooksPath"
PREVIOUS_HOOKS_KEY = "project.previousHooksPath"
PROJECT_CONFIG_KEY = "project.config"

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


def git_config(repo: Path, *args: str, missing: int = 0, local: bool = True) -> bytes | None:
    scope = ["--local"] if local else []
    # Git on macOS otherwise normalizes path arguments, including values being restored.
    command = ["git", "-C", str(repo), "-c", "core.precomposeunicode=false", "config", *scope, *args]
    result = subprocess.run(command, stdout=subprocess.PIPE, check=False)
    if result.returncode:
        if result.returncode == missing:
            return None
        raise subprocess.CalledProcessError(result.returncode, command)
    return result.stdout


def read_config(repo: Path, key: str, *options: str, local: bool = True) -> str | None:
    value = git_config(repo, "--null", *options, "--get", key, missing=1, local=local)
    return None if value is None else os.fsdecode(value.removesuffix(b"\0"))


def is_our_hooks(path: Path) -> bool:
    if Path(os.path.realpath(path)) == HOOKS:
        return True
    try:
        return path.samefile(HOOKS)
    except OSError:
        return False


def install(repo: Path, config: Path) -> None:
    current = read_config(repo, HOOKS_KEY, local=False)
    if read_config(repo, PREVIOUS_HOOKS_KEY) is None:
        current_path = read_config(repo, HOOKS_KEY, "--path", local=False) if current is not None else None
        if current_path is None or not is_our_hooks(repo / current_path):
            # JSON null distinguishes a missing setting from an explicit empty path.
            git_config(repo, PREVIOUS_HOOKS_KEY, json.dumps(current))
    git_config(repo, HOOKS_KEY, HOOKS.as_posix())
    git_config(repo, PROJECT_CONFIG_KEY, config.as_posix())


def uninstall(repo: Path) -> None:
    saved = read_config(repo, PREVIOUS_HOOKS_KEY)
    previous = json.loads(saved) if saved is not None else None
    if previous is None:
        git_config(repo, "--unset-all", HOOKS_KEY, missing=5)
    elif isinstance(previous, str):
        git_config(repo, HOOKS_KEY, previous)
    else:
        raise ValueError("invalid previous hooks path")
    git_config(repo, "--unset-all", PROJECT_CONFIG_KEY, missing=5)
    if saved is not None:
        git_config(repo, "--unset-all", PREVIOUS_HOOKS_KEY, missing=5)


def main() -> int:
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
    status = 0
    for name in cfg.get("workspace", {}).get("repos", []):
        repo = workspace / name
        if not (repo / ".git").exists():
            print(f"건너뜀: {repo} (git 저장소 아님)")
            continue
        try:
            if remove:
                uninstall(repo)
                print(f"해제: {name}")
            else:
                install(repo, config)
                print(f"연결: {name} -> {HOOKS.as_posix()}")
        except subprocess.CalledProcessError as exc:
            print(f"실패: {name} (git config exit {exc.returncode})")
            status = 1
        except ValueError:
            print(f"실패: {name} ({PREVIOUS_HOOKS_KEY} 값이 잘못됨)")
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
