"""Look up settings and local issue evidence in registered Python repositories."""

import argparse
import json
from pathlib import Path
import sys

# A query must not create bytecode caches, including on its first invocation.
sys.dont_write_bytecode = True

from local import Budget, MappingError, Unknown, physical_path, protected, protection, unavailable
from python_refs import references
from settings import declarations, read_settings, repositories, valid_name


PATH_BASIS = "repository_root"
UNAVAILABLE_GUIDANCE = "등록된 조회 범위와 로컬 파일 읽기 권한을 확인하세요."


def issue_id(value):
    repo, sep, number = value.partition("#")
    if not sep or not valid_name(repo) or not number.isascii() or not number.isdecimal():
        raise argparse.ArgumentTypeError("이슈는 저장소#양의정수 형식이 필요합니다")
    number = number.lstrip("0")
    if not number:
        raise argparse.ArgumentTypeError("이슈 번호는 양의 정수여야 합니다")
    return f"{repo}#{number}"


def key_name(value):
    parts = value.split(".")
    if len(parts) != 2 or not all(parts):
        raise argparse.ArgumentTypeError("설정 키는 섹션.키 형식이 필요합니다")
    return value


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for name in ("scan", "impact", "history"):
        command = modes.add_parser(name)
        command.add_argument("--config", type=Path, required=True)
        command.add_argument("--repo", action="append", default=[], metavar="NAME=ABSOLUTE_PATH")
        command.add_argument("--json", action="store_true")
        if name == "impact":
            command.add_argument("--key", type=key_name, required=True)
        if name == "history":
            command.add_argument("--issue", type=issue_id, required=True)
    return parser, parser.parse_args(argv)


def position(repo, path, line):
    return {"repo": repo.name, "path": path, "line": line, "head": repo.head}


def source_refs(repo, path, config, globs, snapshot):
    try:
        return references(snapshot[0], repo.root, config, repo.budget)
    except (SyntaxError, UnicodeError, ValueError, RecursionError) as exc:
        with repo.source_file(path) as file:
            if file is None or protected(path, globs):
                raise unavailable(repo.name) from None
            details = {"repo": repo.name, "path": path}
            if line := getattr(exc, "lineno", None):
                details["line"] = line
            raise Unknown("parse_error", **details) from None


def relation(repo, path, ref, declaration, working, blame):
    section, key, line, function, candidate = ref
    usage = position(repo, path, line)
    usage["function"] = function
    # 커밋 제목에서 추출한 번호는 이슈 후보로만 표시한다. 여기서는 원격 이슈와의 연결을 검증하지 않는다.
    change, issue = blame.get(line, (None, None))
    return {
        "key": f"{section}.{key}",
        "declaration": declaration,
        "usage": usage,
        "working": working,
        "confidence": "candidate" if candidate else ("provisional" if working else "confirmed"),
        "change_sha": change,
        "issue": {"id": f"{repo.name}#{issue}", "confidence": "candidate"} if issue else None,
    }


class Query:
    def __init__(self, args, budget):
        self.args = args
        self.budget = budget
        path = args.config
        # Only collapse leading parent steps relative to the physical working directory.
        # Do not normalize away a directory component that could be a symlink.
        if not path.is_absolute():
            root = Path.cwd()
            while path.parts[:1] == ("..",):
                root = root.parent
                path = Path(*path.parts[1:])
            path = root / path
        self.config = physical_path(path)
        self.relations = []
        self.working_excluded = False

    def prepare(self):
        snapshot, text, config = read_settings(self.config, self.budget)
        self.globs = protection(config)
        docs, repo_list, registered = repositories(self.config, config, self.args.repo, self.budget)
        roots = set()
        try:
            docs.pin(self.globs, roots)
        except Unknown as exc:
            if not registered and exc.reason in ("unavailable", "no_head"):
                raise Unknown(exc.reason, stage="input") from None
            raise
        except MappingError:
            raise unavailable() from None
        self.config_working = docs.changed(self.config.name, snapshot)
        self.declarations = {
            key: position(docs, self.config.name, line)
            for key, line in declarations(text, self.budget).items()
            if self.args.mode != "impact" or ".".join(key) == self.args.key
        }
        for repo in repo_list:
            if repo is not docs:
                repo.pin(self.globs, roots)
        return repo_list

    def collect(self, repo, path, snapshot):
        refs = [ref for ref in source_refs(repo, path, self.config, self.globs, snapshot)
                if ref[:2] in self.declarations]
        if not refs:
            return
        working = self.config_working or repo.changed(path, snapshot)
        history = self.args.mode == "history"
        if history and repo.name != self.args.issue.partition("#")[0]:
            return
        # 설정 또는 소스가 수정 중이면 현재 행 번호를 커밋에 귀속할 수 없다. 이력에서 제외한 사실을 조회 결과에 남긴다.
        if history and working:
            self.working_excluded = True
            return
        blame = {} if working else repo.blame(path, [ref[2] for ref in refs])
        for ref in refs:
            self.budget.remaining()
            row = relation(repo, path, ref, self.declarations[ref[:2]], working, blame)
            if not history or (row["issue"] and row["issue"]["id"] == self.args.issue):
                self.relations.append(row)

    def run(self):
        for repo in self.prepare():
            for path in repo.python_paths(self.globs):
                snapshot = repo.read_source(path)
                if snapshot is not None:
                    self.collect(repo, path, snapshot)
        if not self.relations:
            reason = "working_tree" if self.working_excluded else (
                "no_match" if self.budget.files else "empty"
            )
            raise Unknown(reason)
        return {"status": "ok", "relative_path_basis": PATH_BASIS, "relations": self.relations}

    def execute(self):
        try:
            result = self.run()
        except Unknown as exc:
            result = unknown_result(exc)
        if self.args.mode == "history":
            result["working_excluded"] = self.working_excluded
        return result


def unknown_result(exc):
    result = {"status": "unknown", "reason": exc.reason, "relations": [], **exc.details}
    if exc.reason == "unavailable":
        result["guidance"] = UNAVAILABLE_GUIDANCE
    return result


def location(row):
    suffix = f":{row['line']}" if "line" in row else ""
    return f"{row['repo']}/{row['path']}{suffix}"


def human(result):
    lines = [result["status"]]
    if result["status"] == "unknown":
        lines[0] += f" ({result['reason']})"
        if "path" in result:
            lines.append(location(result))
        elif "line" in result:
            lines.append(f"line={result['line']}")
        lines.extend(f"{key}={result[key]}" for key in ("limit", "stage", "guidance") if key in result)
        if "repo" in result and "path" not in result:
            lines.append(result["repo"])
    else:
        lines.append("상대 경로 기준: 저장소 루트. 실행 시 작업 디렉터리 미확인.")
        for row in result["relations"]:
            lines.extend(human_relation(row))
    if "working_excluded" in result:
        lines.append(f"working_excluded={str(result['working_excluded']).lower()}")
    return "\n".join(lines)


def human_relation(row):
    usage, declaration = row["usage"], row["declaration"]
    code = location(usage) + (f" ({usage['function']})" if usage["function"] else "")
    issue = f" {row['issue']['id']} (candidate)" if row["issue"] else ""
    return [
        f"{row['key']} [{row['confidence']}, working={str(row['working']).lower()}]",
        f"  {location(declaration)} @ {declaration['head']}",
        f"  {code} @ {usage['head']}",
        f"  변경 {row['change_sha'] or '-'}{issue}",
    ]


def main(argv=None, *, budget=None):
    parser, args = parse_args(argv)
    query = Query(args, budget if budget is not None else Budget())
    render = (lambda value: json.dumps(value, separators=(",", ":"))) if args.json else human
    try:
        result = query.execute()
        output = render(result)
        query.budget.remaining()
    except MappingError as exc:
        parser.error(str(exc))
    except Unknown as exc:
        result = unknown_result(exc)
        if args.mode == "history":
            result["working_excluded"] = query.working_excluded
        output = render(result)
    print(output)
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
