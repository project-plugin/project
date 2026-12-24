"""Bounded, explicit Git snapshot inputs for CP-32. Never import the target code."""
import ast
import fnmatch
import hashlib
from pathlib import Path, PurePosixPath
import re
import subprocess
from urllib.parse import quote, urlsplit

from local import git_env, is_relative_file, plain, protected, physical_path

CODE = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".go", ".java", ".rs", ".cs", ".kt"}
EXCLUDED = re.compile(r"(^|/)([.]|wiki|backup|backups|archive|vendor|node_modules|secrets?|credentials?|dist|build|private|백업|기존 위키)([._/-]|$)", re.I)
KINDS = {"briefs": "requirement", "meetings": "design", "adr": "decision", "plans": "package",
         "concepts": "data", "contracts": "api", "decisions": "decision", "design": "feature"}
ID = re.compile(r"[a-zA-Z0-9][\w.-]{0,119}")
LIMIT = 1024 * 1024


class InputError(ValueError):
    """Only fixed, non-sensitive diagnostics may reach the CLI."""


def require(ok, reason="invalid input"):
    if not ok:
        raise InputError(reason)


def key(*parts):
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:20]


def safe_relative(name):
    require(isinstance(name, str) and is_relative_file(name)
            and not re.search(r'[\\:\x00-\x1f"<>|]', name), "invalid relative path")
    return name


def safe_dir(path):
    path = physical_path(path)
    for part in [*reversed(path.parents), path]:
        require(part.name != ".." and plain(part) and part.is_dir(), "directory unavailable")
    return path


def git(repo, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", repo, *args],
                                   env=git_env(), stderr=subprocess.DEVNULL, timeout=30)


def allowed(name, globs):
    path = PurePosixPath(name)
    if path.suffix not in CODE | {".md"} or any(p.startswith(".") for p in path.parts):
        return False
    return not (EXCLUDED.search(name) or protected(name, globs)
                or re.search(r"(?:^|[/._-])(?:secret|backup|password|credential|token|private|백업)(?:[/._-]|$)", name, re.I))


def inventory(repo, globs, stats=None):
    root = safe_dir(repo["path"])
    require(plain(root / ".git") and (root / ".git").is_dir(), "use a registered checkout")
    require(git(root,"remote","get-url","origin").decode().strip().removesuffix(".git") ==
            repo["url"].rstrip("/"), "origin does not match source")
    require(re.fullmatch("[0-9a-f]{40}", repo["sha"]), "pin a full Git commit")
    require(git(root, "cat-file", "-t", repo["sha"]) == b"commit\n")
    patterns = repo["include"]
    require(isinstance(patterns, list) and all(safe_relative(p) for p in patterns))
    for rec in git(root, "ls-tree", "-rlz", repo["sha"]).split(b"\0"):
        if not rec.startswith(b"100"):
            continue
        header, raw = rec.split(b"\t", 1)
        name = raw.decode()
        if not any(fnmatch.fnmatchcase(name, p) for p in patterns):
            continue
        if allowed(name, globs):
            _, _, oid, size = header.split()
            yield safe_relative(name), oid.decode(), int(size)
        elif stats is not None:
            stats["excluded"] += 1


def read_snapshot(repo, globs, stats=None):
    entries = list(inventory(repo, globs, stats))
    sizes = [size for _, _, size in entries]
    require(0 < len(sizes) <= 3000 and max(sizes) <= LIMIT and sum(sizes) <= 50 * LIMIT,
            "empty selection or snapshot budget exceeded")
    # Only requested blobs cross the read boundary. No path names from excluded rows.
    with subprocess.Popen(["git", "--no-replace-objects", "-C", repo["path"], "cat-file", "--batch"],
                          env=git_env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        for name, oid, size in entries:
            proc.stdin.write((oid + "\n").encode())
            proc.stdin.flush()
            require(proc.stdout.readline().split() == [oid.encode(), b"blob", str(size).encode()])
            data = proc.stdout.read(size)
            require(len(data) == size and proc.stdout.read(1) == b"\n")
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                raise InputError(f"source must be UTF-8 · {repo['key']} · {name}") from None
            yield name, text
        proc.stdin.close()
        require(proc.wait(timeout=20) == 0)


def kind(name):
    path = PurePosixPath(name)
    if path.suffix == ".md":
        return KINDS.get(path.parts[0], "design")
    if re.search(r"(^|[./_-])(tests?|spec|__tests__)([./_-]|$)", name, re.I):
        return "test"
    return "code"


def declarations(path, text):
    if path.endswith(".py"):
        try:
            body = ast.parse(text).body
        except (SyntaxError, ValueError, RecursionError):
            return {}
        return {obj.name: obj.lineno for obj in body
                if isinstance(obj, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    pattern = r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class|const|interface|type|func|fn|struct)\s+([\w$]+)"
    return {m[1]: i for i, line in enumerate(text.splitlines(), 1) if (m := re.match(pattern, line))}


def heading(text, fallback):
    match = re.search(r"^#\s+(.+)$", text[:8192], re.M)
    title = match[1].strip() if match else fallback
    return re.sub(r"^(?:F-[\w]+-\d+|ADR-\d+|\d{4}-\d\d-\d\d)\s*[:.·—-]?\s*", "", title) or fallback


def source(repo, path, line):
    url = urlsplit(repo["url"])
    require(url.scheme == "https" and url.hostname and not url.username and not url.password
            and not url.query and not url.fragment and re.fullmatch(r"[\w./-]+", url.path))
    base = repo["url"].rstrip("/")
    return f'{base}/-/blob/{repo["sha"]}/{quote(path)}#L{line}'


def call_sites(repo, path, text, meta):
    targets = {dest for verb, dest in meta.get("links", []) if verb == "호출한다"}
    evidence = meta.get("call_evidence", {})
    require(isinstance(evidence, dict) and targets == evidence.keys(), "call evidence missing")
    sites = {}
    for dest, match in evidence.items():
        require(isinstance(match, str) and match.strip() and text.count(match) == 1,
                "missing or ambiguous call site")
        line = text[:text.index(match)].count("\n") + 1
        sites[dest] = source(repo, path, line)
    return sites


def entry(repo, path, text):
    rid = repo["key"]
    meta = repo.get("files", {}).get(path, {})
    typ = meta.get("type", kind(path))
    stem = PurePosixPath(path).stem
    symbols = declarations(path, text) if not path.endswith(".md") else {}
    label = heading(text, stem) if path.endswith(".md") else stem.replace("_", " ")
    if typ in ("code", "test"):
        label = label.replace("test ", "").strip()
        label = {"init":"패키지 진입점", "main":"실행 진입점", "router":"요청 경로",
                 "schemas":"입출력 구조", "models":"모델 정의", "store":"저장 처리",
                 "train":"모델 학습", "inference":"모델 추론", "services":"서비스 처리",
                 "app":"앱 진입점", "index":"진입점", "conftest":"시험 준비"}.get(label, label)
        if typ == "test":
            label += " 시험"
        parent = PurePosixPath(path).parent
        if parent.name and len(label) < 25:
            label = (parent.parent.name if parent.name in ("inference","train") and parent.parent.name else parent.name) + " · " + label
    title = meta.get("title", label)
    dedicated = {s for a in meta.get("anchors", []) for s in a.get("aliases", [])}
    aliases = [s for s in dict.fromkeys([stem, *meta.get("aliases", []), *symbols]) if s not in dedicated]
    attrs = {k:meta[k] for k in ("slug", "ledger", "approval", "run", "tested_sha", "requirement") if k in meta}
    return dict(**attrs, id=meta.get("id", "src-"+key(rid, path)), title=title, type=typ, repo=rid,
                aliases=aliases, symbols=list(symbols), file=path, source=source(repo, path, 1),
                call_evidence=call_sites(repo, path, text, meta),
                summary=meta.get("summary", ""), links=list(meta.get("links", [])),
                status=meta.get("status", "실행 미확인" if typ == "test" else "원본 확인"))


def anchors(repo, path, text, parent):
    for item in repo.get("files", {}).get(path, {}).get("anchors", []):
        anchor = item["match"]
        require(anchor and text.count(anchor) == 1, "source anchor missing or ambiguous")
        line = text[:text.index(anchor)].count("\n") + 1
        data = {k: v for k, v in item.items() if k != "match"}
        data["call_evidence"] = call_sites(repo, path, text, item)
        yield dict(data, source=source(repo, path, line), repo=repo["key"], file=path,
                   links=[*item.get("links", []), ["소속", parent]])


def collect(repo, globs, stats=None):
    seen, records = set(), []
    for path, text in read_snapshot(repo, globs, stats):
        seen.add(path)
        row = entry(repo, path, text)
        row["_refs"] = set(candidates(path, text))
        records.append(row)
        records.extend(anchors(repo, path, text, row["id"]))
    missing = len(set(repo.get("files", {})) - seen)
    require(not missing, f"missing or excluded source · {missing}")
    cross_reference(records)
    yield from records


def py_refs(name, text):
    # Import targets are references, never proof that the imported function ran.
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return
    for child in ast.walk(tree):
        if isinstance(child, ast.Import):
            yield from (a.name.replace(".", "/") for a in child.names)
        elif isinstance(child, ast.ImportFrom):
            if child.level:
                prefix = PurePosixPath(name).parents
                if child.level > len(prefix):
                    continue
                base = prefix[child.level - 1] / (child.module or "").replace(".", "/")
            else:
                base = PurePosixPath((child.module or "").replace(".", "/"))
            yield str(base)
            for a in child.names:
                yield str(base / a.name)


def candidates(name, text):
    import posixpath
    from urllib.parse import unquote
    parent = posixpath.dirname(name)
    if name.endswith(".md"):
        for target in re.findall(r'\]\(<?([^#)>]+\.md)(?:#[^)]*)?>?\)', text):
            yield posixpath.normpath(posixpath.join(parent, unquote(target)))
    elif name.endswith(".py"):
        for target in set(py_refs(name, text)):
            for root in ("", "src/"):
                yield root + target + ".py"
                yield root + target + "/__init__.py"
    else:
        for target in re.findall(r"""(?:from|import)\s*['"](\.[^'"]+)['"]""", text):
            path = posixpath.normpath(posixpath.join(parent, target))
            for ext in ("", ".ts", ".tsx", ".js", ".mjs", "/index.ts", "/index.tsx"):
                yield path + ext


def cross_reference(records):
    paths = {row["file"]: row["id"] for row in records if "_refs" in row}
    for row in records:
        targets = {paths[n] for n in row.pop("_refs", []) if n in paths}
        targets.difference_update([row["id"], *(k for _,k in row["links"])])
        row["_imports"] = sorted(targets)
        row["links"].extend(["참조한다", target] for target in sorted(targets))
