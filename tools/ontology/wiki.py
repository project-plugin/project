# /// script
# requires-python = ">=3.11"
# dependencies = ["PyYAML==6.0.3", "jsonschema==4.25.1"]
# ///
"""Inspect Markdown notes and pin a GitLab change to its actual Git lines. No writes."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tomllib
from urllib.parse import quote, unquote

import yaml
from jsonschema import Draft202012Validator, FormatChecker

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from local import GIT_FLAGS, data_rules, git_env, protected

SCHEMA = json.loads((HERE / "note.schema.json").read_text(encoding="utf8"))
VALIDATE = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
LINK = re.compile(r"\]\(((?:[^()\n]|\([^()\n]*\))+?\.md)(?:#[^)\n]*)?\)")
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", re.M)
NAME = re.compile(r"[a-zA-Z0-9][\w.-]*")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def plain(path):
    return not path.is_symlink() and not getattr(path.lstat(), "st_file_attributes", 0) & 1024


def validate_path(cfg, name, file):
    require(NAME.fullmatch(name) and name in cfg["workspace"]["repos"], "등록되지 않은 저장소")
    path = PurePosixPath(file)
    require(not path.is_absolute() and path.as_posix() == file and "\\" not in file, "저장소 상대 경로 필요")
    require(all(re.fullmatch(r"[\w][\w. +@-]*", x) for x in path.parts), "잘못된 파일 경로")
    require(path.suffix.lower() in {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".sql", ".java", ".go",
                                   ".rs", ".cs", ".kt", ".cpp", ".vue", ".css", ".html"}, "소스 파일만 지원")
    # 링크만으로도 보호 경로가 노출된다. Git에서 파일을 읽기 전에 상위 폴더까지 검사하고 커밋 허용 예외는 쓰지 않는다.
    globs, _ = data_rules(cfg)
    require(globs is not None and not protected(file, globs), "보호 정책 또는 읽기 범위 확인 필요")


def git(root, *args):
    return subprocess.check_output(["git", *GIT_FLAGS, "-C", str(root), *args], env=git_env(),
                                   stderr=subprocess.DEVNULL, timeout=15).decode("utf8", "replace")


def gitlab(cfg, repo):
    host, group = cfg["git"]["host"], cfg["git"]["group"]
    require(re.fullmatch(r"[\w.-]+(?::[0-9]+)?", host) and all(NAME.fullmatch(x) for x in group.split("/")),
            "GitLab 주소와 그룹을 확인하세요")
    return f"https://{host}/{group}/{repo}/-"


def check_blob(root, rev, file):
    entry = git(root, "ls-tree", "-z", rev, "--", file)
    if not entry:
        return False
    require(entry.startswith(("100644 blob ", "100755 blob ")), "일반 파일만 지원")
    require(int(git(root, "cat-file", "-s", f"{rev}:{file}")) <= 2_000_000, "대상 파일 크기 초과")
    return True


def revision(root, sha):
    require(re.fullmatch("[0-9a-f]{7,40}", sha), "커밋 SHA가 필요합니다")
    commit = git(root, "rev-parse", "--verify", sha + "^{commit}").strip()
    require(commit.startswith(sha), "커밋 SHA 불일치")
    # 현재 이력에 포함된 커밋만 근거로 쓴다. 부모가 여러 개면 어느 쪽과 비교할지 자동으로 정하지 않는다.
    git(root, "merge-base", "--is-ancestor", commit, "HEAD")
    parents = git(root, "show", "-s", "--format=%P", commit).split()
    require(len(parents) == 1, "도입 커밋을 지정하세요. 루트와 병합 커밋은 제외합니다")
    return commit, parents[0]


def changes(root, old, new, file, line):
    # Match the added line, not the nearest symbol. A context-only line is not evidence.
    existed = check_blob(root, old, file)
    require(check_blob(root, new, file), "해당 경로의 변경 후 파일 없음")
    diff = git(root, "diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames",
               "--unified=0", old, new, "--", file)
    for a, b, c, d in HUNK.findall(diff):
        # @@ -이전시작,개수 +이후시작,개수 @@ 에서 생략한 개수는 1이다. 삭제만 한 구간의 명시적 0은 유지한다.
        if int(c) <= line < int(c) + int(d or 1):
            return existed, int(a), int(b or 1)
    raise ValueError("지정한 행은 이 커밋에서 추가·수정되지 않았습니다")


def evidence(config, repo, sha, file, line):
    config = config.absolute()
    require(plain(config) and plain(config.parent), "과제 설정 경로를 확인하세요")
    cfg = tomllib.loads(config.read_text(encoding="utf-8-sig"))
    validate_path(cfg, repo, file)
    root = config.parent.parent / repo
    require(root.is_dir() and plain(root) and (root / ".git").is_dir() and plain(root / ".git"),
            "등록된 기본 복제본이 필요합니다")
    commit, parent = revision(root, sha)
    existed, start, count = changes(root, parent, commit, file, line)
    base = gitlab(cfg, repo)
    path = quote(file)
    links = [f"[커밋 diff]({base}/commit/{commit})"]
    if existed:
        # Pure insertions have no corresponding old line. Link the old file without inventing one.
        end = f"-{start + count - 1}" if count > 1 else ""
        frag = f"#L{start}{end}" if count else ""
        links.append(f"[변경 전]({base}/blob/{parent}/{path}{frag})")
    links.append(f"[변경 후 {line}행]({base}/blob/{commit}/{path}#L{line})")
    return dict(repo=repo, commit=commit, parent=parent, file=file, line=line), links


def note(path):
    require(plain(path) and path.stat().st_size < 512_000, "일반 Markdown 파일 필요")
    raw = path.read_text(encoding="utf-8-sig")
    parts = raw.split("\n---\n", 1)
    require(len(parts) == 2 and parts[0].startswith("---\n"), "YAML 헤더 누락")
    header = parts[0][4:]
    # 사전으로 변환하면 같은 키가 마지막 값으로 덮인다. 원래 속성 개수도 보관해 중복을 검출한다.
    node = yaml.compose(header, Loader=yaml.SafeLoader)
    require(isinstance(node, yaml.MappingNode), "속성 형식 오류")
    obj = yaml.safe_load(header)
    require(len(obj) == len(node.value), "중복 속성")
    # YAML 날짜를 JSON에 맞춘다. 임의의 날짜가 필수 문자열 필드를 대신하면 안 된다.
    for key, value in obj.items():
        if type(value) is date and (key == "updated" or key not in SCHEMA["properties"]):
            obj[key] = value.isoformat()
    for error in VALIDATE.iter_errors(obj):
        field = ".".join(map(str, error.path))
        raise ValueError(f"속성 {field or error.validator} 형식 오류")
    return obj, parts[1]


def notes(folder):
    require(folder.is_dir() and plain(folder), "코드 노트 폴더가 필요합니다")
    seen = set()
    changes_by_line = {}
    for path in sorted(folder.glob("*.md")):
        try:
            obj, body = note(path)
        except (ValueError, yaml.YAMLError, RecursionError, TypeError) as exc:
            reason = str(exc) if type(exc) is ValueError else "YAML 형식 오류"
            raise ValueError(f"{path.name} — {reason}") from None
        key = obj["id"].casefold()
        require(key not in seen, f"{path.name} — ID 중복")
        seen.add(key)
        # 파일명이나 ID를 바꿔도 같은 Git 변경 행을 두 번 기록하지 않는다.
        if obj["type"] == "change":
            location = tuple(obj[k] for k in ("repo", "commit", "file", "line"))
            other = changes_by_line.setdefault(location, path)
            require(other == path, f"{path.name} — 변경 위치 중복 ({other.name})")
        yield path, obj, body
    require(seen, "검사할 노트 없음")


def valid_link(path, link):
    relative = unquote(link)
    if "\\" in relative or ":" in relative or relative.startswith("/"):
        return False
    # 상대 경로의 parent를 두 번 구하면 '.'에서 멈추므로 실제 노트 폴더부터 확정한다.
    folder = path.parent.resolve()
    target = (folder / relative).resolve()
    return target.is_relative_to(folder.parent) and target.is_file()


def check(path, obj, body, config):
    for link in LINK.findall(body):
        if "://" in link:
            continue
        require(valid_link(path, link), f"{path.name} — 내부 링크 확인 필요")
    if obj["type"] == "change":
        # 본문의 링크를 신뢰하기 전에 Git 이력에서 부모 SHA와 변경 행을 다시 구해 대조한다.
        try:
            fields, links = evidence(config, obj["repo"], obj["commit"], obj["file"], obj["line"])
        except (OSError, subprocess.SubprocessError, KeyError, TypeError, tomllib.TOMLDecodeError):
            raise ValueError(f"{path.name} — 과제 설정, 복제본과 Git 이력을 확인하세요") from None
        except ValueError as error:
            raise ValueError(f"{path.name} — {error}") from None
        require(fields["parent"] == obj["parent"], f"{path.name} — 부모 SHA 불일치")
        require(all(x.split("](", 1)[1] in body for x in links), f"{path.name} — 고정 링크 누락")


def search(rows, query):
    # Prefer a direct match over a backlink. Never print source lines or note bodies.
    result = []
    # Prefix search is useful for a SHA, but #2 must never silently match #23.
    exact = re.fullmatch(r"([\w.-]+)([#!])(\d+)", query)
    for path, obj, body in rows:
        if exact:
            repo, mark, number = exact.groups()
            if repo == obj.get("repo") and obj.get("issue" if mark == "#" else "mr") == int(number):
                result.append((0, path.name, obj["title"]))
            continue
        terms = [obj["id"], obj["title"], *obj.get("aliases", []), *obj.get("symbols", [])]
        if "repo" in obj:
            terms.extend([obj["repo"] + sign + str(obj[k]) for sign, k in [("#", "issue"), ("!", "mr")] if k in obj])
        for rank, text in enumerate(["\n".join(terms), json.dumps(obj, ensure_ascii=False), body]):
            if query.casefold() in text.casefold():
                result.append((rank, path.name, obj["title"]))
                break
    for rank, path, title in sorted(result):
        print(f"{['직접', '속성', '본문'][rank]}  {path}  {title}")
    return 0 if result else 1


def change_draft(title, fields, links):
    """기존 evidence의 검증을 거친 한 위치만 사용한다. 호출자가 저장 여부를 결정한다."""
    title = title.strip()
    require(re.fullmatch(r"\w[\w .·+()?!-]{0,79}", title), "변경 제목은 짧은 한 줄로 적으세요")
    # 제목을 고쳐도 같은 저장소·커밋·파일·행은 한 노트로 찾을 수 있게 한다.
    key = [fields[k] for k in ("repo", "commit", "file", "line")]
    digest = hashlib.sha256(json.dumps(key).encode()).hexdigest()[:16]
    props = dict(id=f"change-{digest}", type="change", title=title, updated=date.today(),
                 security="internal", tags=["change"], verification="source", **fields)
    header = yaml.safe_dump(props, sort_keys=False, allow_unicode=True)
    return (
        f"---\n{header}---\n\n# {title}\n\n"
        "## 변경 이유\n\n업무 배경과 바뀐 동작, 예외를 적는다.\n\n"
        "## 이슈와 코드\n\n확인한 이슈와 호출 경로를 연결하고 아래 행이 중요한 이유를 적는다.\n\n"
        + " · ".join(links)
        + "\n\n## 검증\n\n실행 결과 미확인. 재현 조건, 대상 커밋과 관찰 결과를 기록한다."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="action", required=True)
    for name in ("evidence", "find", "check"):
        p = cmd.add_parser(name)
        if name != "find":
            p.add_argument("--config", type=Path, required=True)
        if name != "evidence":
            p.add_argument("--wiki", type=Path, required=True, help="직접 지정한 코드 노트 전용 폴더")
    cmd.choices["find"].add_argument("query")
    for arg in ("repo", "commit", "file", "line"):
        cmd.choices["evidence"].add_argument("--" + arg, required=True, type=int if arg == "line" else str)
    cmd.choices["evidence"].add_argument("--note", metavar="제목", help="변경 노트 초안만 출력")
    a = parser.parse_args()
    if a.action == "evidence":
        fields, links = evidence(a.config, a.repo, a.commit, a.file, a.line)
        if a.note is not None:
            print(change_draft(a.note, fields, links))
            return 0
        print(yaml.safe_dump(fields, sort_keys=False, allow_unicode=True))
        print(" · ".join(links))
        return 0
    rows = list(notes(a.wiki))
    if a.action == "find":
        require(a.query.strip(), "검색어 필요")
        return search(rows, a.query)
    for row in rows:
        check(*row, a.config)
    print(f"노트 {len(rows)}건 검사 통과 · 속성, 내부 Markdown 링크, 변경 행과 고정 링크")
    return 0


if __name__ == "__main__":
    # Windows의 기본 파이프 인코딩으로 표현할 수 없는 노트 제목도 보존한다.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, tomllib.TOMLDecodeError):
        sys.exit("과제 설정, 읽기 범위, 복제본과 Git 이력을 확인하세요")
    except ValueError as error:
        sys.exit(str(error))
