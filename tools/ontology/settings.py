"""Locate simple TOML declarations and resolve the registered repository mapping."""

import os
from pathlib import Path
import re
import tomllib

from local import MappingError, Repository, Unknown, physical_path, read_config


NAME = re.compile(r"[A-Za-z0-9_.-]+")
KEY = r"""(?:[A-Za-z0-9_-]+|"(?:[^"\\]|\\.)*"|'[^']*')"""
SECTION = re.compile(rf"[ \t]*\[[ \t]*({KEY})[ \t]*\][ \t]*(?:#|\r?$)", re.MULTILINE)
HEADER_START = re.compile(r"[ \t]*\[")
ASSIGNMENT = re.compile(rf"[ \t]*({KEY})[ \t]*=")
TOKENS = re.compile(r'''"""|\x27\x27\x27|"(?:[^"\\]|\\.)*"|'[^'\n]*'|#[^\n]*|[\n\[\]{}]''')
MULTILINE_END = {
    '"""': re.compile(r'(?<!\\)(?:\\\\)*"{3,5}'),
    "'''": re.compile(r"'{3,5}"),
}


def logical_lines(text, budget):
    """Yield statement starts, skipping string and container continuations."""
    offset = depth = 0
    line = 1
    yield line, offset
    while match := TOKENS.search(text, offset):
        budget.remaining()
        offset = match.end()
        token = match[0]
        if token in MULTILINE_END:
            end = MULTILINE_END[token].search(text, offset).end()
            line += text.count("\n", offset, end)
            offset = end
        elif token == "\n":
            line += 1
            if not depth:
                yield line, offset
        elif token in ("[", "{"):
            depth += 1
        elif token in ("]", "}"):
            depth -= 1


def key_name(token):
    return next(iter(tomllib.loads(f"{token} = 0")))


def declarations(text, budget):
    section = None
    result = {}
    for line, offset in logical_lines(text, budget):
        if header := SECTION.match(text, offset):
            section = key_name(header[1])
        elif HEADER_START.match(text, offset):
            section = None
        elif section is not None and (assignment := ASSIGNMENT.match(text, offset)):
            key = key_name(assignment[1])
            if "." not in section and "." not in key:
                result[section, key] = line
    return result


def read_settings(path, budget):
    snapshot = read_config(path, budget)
    try:
        source = snapshot[0].decode("utf-8")
        config = tomllib.loads(source)
    except (ValueError, RecursionError, OverflowError) as exc:
        location = {"stage": "input"}
        line = getattr(exc, "lineno", None)
        if line is not None:
            location["line"] = line
        raise Unknown("parse_error", **location) from None
    budget.remaining()
    return snapshot, source, config


def valid_name(name):
    return isinstance(name, str) and NAME.fullmatch(name) and name not in (".", "..")


def registered_repositories(config):
    workspace = config.get("workspace", {})
    names = workspace.get("repos", []) if isinstance(workspace, dict) else None
    if not isinstance(names, list) or not all(map(valid_name, names)):
        raise MappingError("workspace.repos의 저장소 이름을 확인하세요")
    if len(set(names)) != len(names):
        raise MappingError("workspace.repos에 중복 저장소가 있습니다")
    return names


def overrides(specs, names):
    result = {}
    for spec in specs:
        # 경로 재지정은 등록된 저장소를 다른 위치에서 찾기 위한 기능이다. 조회 범위에 새 저장소를 추가하지 않는다.
        name, sep, directory = spec.partition("=")
        if not sep or name not in names or name in result or not os.path.isabs(directory):
            raise MappingError("--repo에는 등록된 이름과 절대 경로를 한 번씩 지정하세요")
        path = physical_path(Path(directory))
        if ".." in path.parts:
            raise MappingError("--repo 경로에 상위 디렉터리 이동을 사용할 수 없습니다")
        result[name] = path
    return result


def repositories(config_path, config, specs, budget):
    names = registered_repositories(config)
    replacements = overrides(specs, names)
    docs_root = config_path.parent
    owner = docs_root.name
    if owner not in names:
        owner = next((name for name, path in replacements.items() if path == docs_root), owner)
    if replacements.get(owner, docs_root) != docs_root:
        raise MappingError("설정 문서 저장소의 매핑은 --config 위치와 일치해야 합니다")
    paths = {name: replacements.get(name, docs_root if name == owner else docs_root.parent / name)
             for name in names}
    if len(set(paths.values())) != len(paths):
        raise MappingError("서로 다른 저장소에는 각각 다른 경로가 필요합니다")
    docs = Repository(owner, docs_root, budget)
    repo_list = [docs if name == owner and path == docs_root else Repository(name, path, budget)
                 for name, path in sorted(paths.items())]
    return docs, repo_list, owner in names
