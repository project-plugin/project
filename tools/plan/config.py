"""과제 설정과 계획 도구 공용 GitLab 호출 (F-PL-14 3.6)."""

from __future__ import annotations

import os
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


class ConfigError(Exception):
    """과제 설정·GitLab 호출을 완료할 수 없음."""


def _git(cwd: Path, *args: str) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(cwd), *args],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return ""
    return result.stdout.strip()


def find_config(path: str | Path | None = None, *, cwd: Path | None = None) -> Path:
    cwd = Path.cwd() if cwd is None else cwd
    if path is None:
        repo = Path(_git(cwd, "rev-parse", "--show-toplevel") or cwd)
        configured = _git(cwd, "config", "--get", "project.config")
        path = repo / configured if configured else repo.parent / "docs" / "project.toml"
    path = (cwd / path).resolve()
    if not path.is_file():
        raise ConfigError("과제 설정 없음")
    return path


def _setting(data: dict, table: str, key: str) -> str:
    values = data.get(table)
    value = values.get(key) if isinstance(values, dict) else None
    if not isinstance(value, str) or not value.strip():
        return ""
    return value


@dataclass(frozen=True)
class ProjectConfig:
    path: Path
    docs_root: Path
    data: dict

    def doc_relative(self, workspace_path: str) -> Path:
        """workspace 경로에서 문서 저장소 폴더 조각을 빼고 git 기준 경로로 돌려준다."""
        path = PurePosixPath(workspace_path)
        if path.is_absolute() or len(path.parts) < 2 or ".." in path.parts or "\\" in workspace_path:
            raise ConfigError("문서 경로 형식")
        # 계획 파일은 워크스페이스 기준으로 설정하지만 Git은 문서 저장소 루트부터 경로를 해석한다.
        return Path(*path.parts[1:])

    @property
    def plan_relative(self) -> Path:
        return self.doc_relative(_setting(self.data, "plan", "file"))

    @property
    def plan_path(self) -> Path:
        return self.docs_root / self.plan_relative

    def docs_path(self, key: str) -> Path:
        return self.docs_root / self.doc_relative(_setting(self.data, "docs", key))

    def _git_value(self, key: str) -> str:
        value = _setting(self.data, "git", key)
        if not value or value.startswith("<"):
            raise ConfigError(f"[git] {key} 설정 없음")
        return value

    @property
    def host(self) -> str:
        return self._git_value("host")

    @property
    def group(self) -> str:
        return self._git_value("group")

    @property
    def ledger_project(self) -> str:
        return f"{self.group}/{self._git_value('ledger_repo')}"

    def group_header(self) -> str:
        return f"그룹 {self.group}"


def load(path: str | Path | None = None, *, cwd: Path | None = None) -> ProjectConfig:
    path = find_config(path, cwd=cwd)
    try:
        with path.open("rb") as stream:
            data = tomllib.load(stream)
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        raise ConfigError("과제 설정 읽기 실패") from None
    plan_path = _setting(data, "plan", "file")
    if not plan_path or plan_path.startswith("<"):
        raise ConfigError("계획 파일 설정 없음")
    root = _git(path.parent, "rev-parse", "--show-toplevel")
    if not root:
        raise ConfigError("문서 저장소 없음")
    config = ProjectConfig(path, Path(root), data)
    config.plan_relative  # 설정을 읽는 시점에 경로 형식을 검사한다.
    return config


def glab_api(
    config: ProjectConfig, path: str, *, method: str = "GET",
    fields: tuple[str, ...] = (), paginate: bool = False,
    env: dict[str, str] | None = None,
) -> str:
    """호출자가 준 환경(있을 때)을 해당 명령에만 쓴다. 응답 원문을 돌려준다."""
    environment = os.environ if env is None else env
    command = [environment.get("PLAN_GLAB") or "glab", "api", "--hostname", config.host]
    if method != "GET" or fields:
        command.extend(["-X", method])
    command.append(path)
    if paginate:
        command.append("--paginate")
    for field in fields:
        command.extend(["-f", field])
    try:
        result = subprocess.run(
            command, env=env, capture_output=True, text=True, encoding="utf-8", check=True,
        )
    except (OSError, UnicodeError, subprocess.CalledProcessError):
        raise ConfigError("GitLab 읽기·쓰기 실패") from None
    return result.stdout
