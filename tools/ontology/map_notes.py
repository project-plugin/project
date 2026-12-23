"""Connect the seven skill outputs. Titles may change, identities never depend on titles."""
from collections import defaultdict, deque
from datetime import date
import json
import os
from pathlib import PurePosixPath
import re
from unicodedata import normalize
from urllib.parse import quote

from map_sources import ID, InputError, collect, key, require
from map_flow import access

FOLDERS = dict(project="", repo="저장소", module="모듈", work="업무", requirement="요구",
               feature="기능", package="작업", decision="결정", retro="회고", data="데이터",
               api="인터페이스", design="설계", test="검증", problem="문제", code="구현", unknown="분류 필요")
ENDS = {
    "구현한다": ({"code"}, {"feature"}),
    "포함한다": ({"package"}, {"work", "feature"}),
    "판단 근거로 삼는다": ({"decision"}, {"requirement", "design", "test"}),
    "관련된다": ({"problem", "retro"}, {"work", "code", "test"}),
    "구체화한다": ({"feature"}, {"work"}),
    "적용한다": ({"decision"}, {"work"}),
    "검증한다": ({"test"}, {"feature", "code"}),
    "호출한다": ({"code"}, {"code", "api"}),
    "요구를 충족한다": ({"work"}, {"requirement"}),
    "대체한다": ({"decision"}, {"decision"}),
    "사용한다": ({"code"}, {"data"}),
    "생성한다": ({"code"}, {"data"}),
}
OTHER = {"소속", "참조한다", "설계상 호출", "검토한다"}


def title(value):
    name = re.sub(r'[\x00-\x1f<>:"/\\|?*#^\[\]{}%\x7f`]', " ", normalize("NFC", value))
    name = " ".join(name.split())[:72].strip(". ")
    require(bool(name), "empty name")
    return name


def position(notes, repos):
    used = {"색상 범례.md".casefold()}
    for ident, n in sorted(notes.items()):
        kind, repo = n["type"], n["repo"]
        folder = FOLDERS[kind]
        if repo:
            if kind == "code":
                folder = "저장소/" + title(repos[repo]) + "/구현"
            elif kind != "repo":
                folder += "/" + title(repos[repo])
        filename = "업무 지도" if ident == "home" else n["title"]
        path = PurePosixPath(folder, filename + ".md")
        if str(path).casefold() in used:
            n["title"] = filename + " · " + key(ident)[:6]
            path = path.with_name(n["title"] + ".md")
        require(str(path).casefold() not in used, "duplicate path")
        used.add(str(path).casefold())
        n["path"] = str(path)
        n["aliases"] = sorted(set(n["aliases"]) - {n["title"]})


def decision_status(n, versions):
    if n["type"] in ("decision", "retro") and n.get("status") in ("채택", "승인"):
        require(n.get("approval") and n.get("source"), "approval evidence required")
    if n["type"] == "test" and n.get("status") == "통과":
        require(n.get("run") and n.get("tested_sha"), "run evidence required")
        if (versions.get(n.get("repo"), {}).get("sha") != n["tested_sha"]
                or not n.get("source", "").startswith(versions[n["repo"]]["base"])):
            n["status"] = "과거 통과 · 현재 미확인"


def add(notes, item, previous):
    ident = item["id"]
    require(ID.fullmatch(ident), "invalid note ID")
    require(ident not in notes, f"duplicate ID · {ident}")
    name = title(item["title"])
    old = previous.get("names", {}).get(ident, [])
    aliases = [a for a in dict.fromkeys([*item.get("aliases", []), *old]) if a and a != name]
    notes[ident] = {
        "repo": "", "links": [], "status": "미확인", **item, "title": name, "aliases": aliases}



def connect(notes, node, rid, previous):
    kind = node["type"]
    path = PurePosixPath(node["file"])
    parent = "repo-"+rid
    if path.parent.parts:
        module = "dir-" + key(rid, str(path.parent))
        if module not in notes:
            add(notes, dict(id=module, title=" · ".join(path.parent.parts[-2:]), type="module",
                            links=[["소속", parent]], repo=rid, status="경로 확인"), previous)
        parent = module
    node["links"].append(["소속", parent])
    require(kind in FOLDERS)
    add(notes, node, previous)


def load(manifest, previous):
    project = {k: manifest[k] for k in ("id", "title")}
    require(ID.fullmatch(project["id"]) and previous.get("project", project["id"]) == project["id"])
    access(manifest)
    notes, repos = {}, {}
    stats = {"excluded": 0}
    add(notes, dict(id="home", type="project", title=project["title"], status="업무 지도"), previous)
    for repo in manifest["repos"]:
        rid = repo["key"]
        require(ID.fullmatch(rid) and rid not in repos, "duplicate repository")
        repos[rid] = title(repo["name"])
        add(notes, dict(id="repo-"+rid, type="repo", title=repo["name"], repo=rid,
                        links=[["소속", "home"]], status="판본 "+repo["sha"][:8]), previous)
        for node in collect(repo, manifest["protected"], stats):
            connect(notes, node, rid, previous)
    for row in manifest.get("notes", []):
        require(not any(row.get(k) for k in ("call_evidence", "_imports", "file")) and row["type"] != "code",
                "use pinned source files for implementation evidence")
        if row["type"] == "retro" and row.get("status") != "승인":
            continue
        add(notes, row, previous)
    require(len({n.casefold() for n in repos.values()}) == len(repos), "repository display name collision")
    versions = {r["key"]: {"sha": r["sha"], "base": r["url"].rstrip("/")+"/-/blob/"+r["sha"]+"/"}
                for r in manifest["repos"]}
    for item in notes.values():
        decision_status(item, versions)
    disambiguate(notes, repos)
    validate(notes, repos)
    position(notes, repos)
    return dict(project, repos=repos, **stats), notes


def disambiguate(notes, repos):
    by_name = defaultdict(list)
    for n in notes.values():
        by_name[n["title"].casefold()].append(n)
    for same in by_name.values():
        if len(same) < 2:
            continue
        for n in same:
            distinguish(n, repos, same)


def distinguish(n, repos, same):
    original = n["title"]
    if n["type"] == "repo":
        return
    qualifier = repos.get(n["repo"], FOLDERS[n["type"]])
    if original == qualifier:
        qualifier = FOLDERS[n["type"]]
    identical = [v for v in same if v["repo"] == n["repo"] and v["type"] == n["type"]]
    if len(identical) > 1:
        parent = PurePosixPath(n.get("file", "")).parent
        qualifier += " · " + (" · ".join(parent.parts[-3:-1]) or key(n["id"])[:5])
    n["title"] = title(f'{original[:40]} · {qualifier}')
    n["aliases"] = list(dict.fromkeys(a for a in [*n["aliases"], original] if a != n["title"]))


def edge_ok(a, verb, b):
    if verb in ENDS:
        left, right = ENDS[verb]
        require(a["type"] in left and b["type"] in right, "wrong relation direction")
    else:
        require(verb in OTHER, "unregistered relation")
    if verb == "호출한다":
        sites = a.get("call_evidence", {})
        require(a.get("file") and a.get("source") and isinstance(sites, dict)
                and sites.get(b["id"]), "call evidence missing")


def index(notes):
    incoming = defaultdict(list)
    for ident, n in notes.items():
        for i, (verb, target) in enumerate(n["links"], 1):
            try:
                require(target in notes and target != ident, "broken link")
                edge_ok(n, verb, notes[target])
            except InputError as exc:
                raise InputError(f"{exc} · {ident} · relation {i}") from None
            incoming[target].append((verb, ident))
    return incoming


def validate(notes, repos):
    require("home" in notes and notes["home"]["type"] == "project")
    incoming = index(notes)
    for ident, n in notes.items():
        require(n["type"] in FOLDERS and (not n["repo"] or n["repo"] in repos))
        if n["type"] not in ("project", "repo", "module", "work"):
            require(re.fullmatch(r"https://[\w.:-]+/[^\s?()]+", n.get("source") or ""),
                    f"missing evidence or unsupported URL · {ident}")
        if n["type"] == "code":
            require(n["repo"] in repos and n.get("file"), "missing repository")
        if len(notes) > 1:
            require(n["links"] or incoming[ident], f"isolated note · {ident}")
    unreachable = notes.keys() - walk(notes, "home", incoming).keys()
    if unreachable:
        raise InputError("disconnected component · " + min(unreachable))


def work_ids(root, notes, adjacent):
    """Never expand a shared requirement, decision, package or another work into its neighbours."""
    direct = {k for k in adjacent[root] if notes[k]["type"] not in {"project", "repo", "work"}}
    for k in list(direct):
        if notes[k]["type"] == "decision" and not any(
                v == "적용한다" and dest == root for v, dest in notes[k]["links"]):
            direct.remove(k)
    bridges = {k for k in direct if notes[k]["type"] in {"feature", "data", "api"}}
    related = {k for f in bridges for k in adjacent[f]
               if notes[k]["type"] in {"code", "test", "design", "api", "data"}}
    implementations = {k for k in direct | related if notes[k]["type"] == "code"}
    evidence = {k for i in implementations for k in adjacent[i]
                if notes[k]["type"] in {"test", "api", "data", "problem", "retro"}}
    return {root} | direct | related | evidence


def adjacency(notes):
    adjacent = defaultdict(set)
    for ident, note in notes.items():
        for verb, target in note["links"]:
            if verb != "소속":
                adjacent[ident].add(target)
                adjacent[target].add(ident)
    return adjacent


TRACE_RELATIONS = {"구체화한다", "구현한다", "검증한다"}


def walk(notes, start, incoming, scope=None):
    """BFS processes every possible shortest parent before visiting its child."""
    queue = deque([start])
    best = {start: (0, 0, None)}
    while queue:
        here = queue.popleft()
        depth, indirect, _ = best[here]
        for verb, other in [*notes[here]["links"], *incoming[here]]:
            if scope is not None and (verb == "소속" or other not in scope):
                continue
            rank = (depth + 1, indirect + (verb not in TRACE_RELATIONS), here)
            if other not in best:
                queue.append(other)
            elif rank >= best[other]:
                continue
            best[other] = rank
    return {ident: rank[2] for ident, rank in best.items()}


def lookup(notes, query, approved=False):
    matches = []
    for ident, n in notes.items():
        names = [ident, n["title"], *n["aliases"], n.get("slug"), n.get("ledger"), n.get("requirement")]
        if approved and (n["type"] != "decision" or n["status"] != "채택"):
            continue
        if query in names and (query not in notes or query == ident):
            matches.append(ident)
    return sorted(matches)


def describe(notes, path):
    steps = []
    for a, b in zip(path, path[1:]):
        steps.extend(dict(origin=x, relation=v, target=y) for x, y in ((a,b), (b,a))
                     for v, dest in notes[x]["links"] if dest == y and v != "소속")
    return {"path": path, "edges": steps}


def route(notes, start, end):
    # Search from the same endpoint in either direction. Reversing navigation
    # never reverses the underlying claims returned by describe().
    if start > end:
        return route(notes, end, start)[::-1]
    adjacent = adjacency(notes)
    incoming = index(notes)
    scopes = (work_ids(k, notes, adjacent) for k, n in notes.items() if n["type"] == "work")
    paths = [path_in(notes, start, end, incoming, scope)
             for scope in scopes if start in scope and end in scope]
    if end in adjacent[start] and not paths and "work" not in {notes[start]["type"], notes[end]["type"]}:
        return [start, end]
    return min(filter(bool, paths), key=lambda path: (len(path), path), default=[])


def feature_paths(notes, work, target, incoming, scope):
    """Only directed declarations qualify, never an incidental reference."""
    features = {i for verb, i in incoming[work] if verb == "구체화한다" and i in scope}
    if not features:
        return
    for verb, dest in notes[target]["links"]:
        if verb == "구현한다" and dest in features:
            yield [work, dest, target]
        if verb != "검증한다" or dest not in scope:
            continue
        if dest in features:
            yield [work, dest, target]
        elif notes[dest]["type"] == "code":
            for relation, feature in notes[dest]["links"]:
                if relation == "구현한다" and feature in features:
                    yield [work, feature, dest, target]


def path_in(notes, start, end, incoming, scope):
    if "work" in (notes[start]["type"], notes[end]["type"]):
        work, target = (start, end) if notes[start]["type"] == "work" else (end, start)
        paths = feature_paths(notes, work, target, incoming, scope)
        best = min(paths, key=lambda path: (len(path), path), default=None)
        if best:
            return best if work == start else best[::-1]
    # With the work as destination, each parent tie is broken in work-first ID order.
    from_work = notes[start]["type"] == "work"
    if from_work:
        start, end = end, start
    parents = walk(notes, start, incoming, scope)
    if end not in parents:
        return []
    path = []
    cursor = end
    while cursor is not None:
        path.append(cursor)
        cursor = parents[cursor]
    return path if from_work else path[::-1]


def link(src, dest, label):
    relative = os.path.relpath(dest, str(PurePosixPath(src).parent)).replace(os.sep, "/")
    return f'[{label}]({quote(relative)})'


def evidence_level(node, verb, other):
    if verb == "소속":
        return "확인"
    if node["type"] == "decision" and node.get("status") != "채택":
        return "후보"
    if node.get("status") in {"미확인", "실행 미확인", "과거 통과 · 현재 미확인"}:
        return "미확인"
    if verb in {"사용한다", "생성한다", "설계상 호출"}:
        return "후보"
    if verb == "참조한다" and other not in node.get("_imports", []):
        return "후보"
    if not (node.get("file") and re.search(r"/-/blob/[0-9a-f]{40}/.+#L[0-9]+$", node.get("source", ""))):
        return "후보"
    return "확인"


def relations(notes, ident, inputs):
    node = notes[ident]
    if node["links"]:
        yield "\n## 관계\n"
    for verb, other in sorted(node["links"]):
        target = notes[other]
        label = link(node["path"], target["path"], target["title"])
        src = node.get("call_evidence", {}).get(other) if verb == "호출한다" else node.get("source")
        src = src or target.get("source")
        where = f"[원문]({src})" if src else "지도 등록 정보"
        level = evidence_level(node, verb, other)
        yield f"- {verb} → {label} · {where} · {level}"
    # Derived navigation, never a second editable relationship or reverse assertion.
    if inputs[ident]:
        yield "\n## 이 노트를 참조하는 항목 (자동 목록)\n"
        for other in sorted({k for _, k in inputs[ident]}):
            target = notes[other]
            yield "- " + link(node["path"], target["path"], target["title"])


def markdown(project, notes, state, old, security):
    inputs = index(notes)
    today = date.today().isoformat()
    state["names"], state["versions"] = {}, {}
    for ident, n in notes.items():
        state["names"][ident] = [n["title"], *n["aliases"]]
        props = {k: v for k, v in n.items() if k not in ("summary", "links", "path", "repo", "_imports") and v}
        props.update(schema=2, project=project["id"], security=security, repo_id=n["repo"])
        body = ["# "+n["title"], "", (FOLDERS[n["type"]] or "프로젝트") + " · " + n["status"], ""]
        if n.get("summary"):
            body += [n["summary"], ""]
        if n.get("file"):
            body += [f'실제 위치  ·  `{project["repos"][n["repo"]]}/{n["file"]}`', ""]
        if n.get("symbols"):
            body += ["주요 심볼  ·  "+" · ".join(f"`{v}`" for v in n["symbols"][:8]), ""]
        if n.get("source"):
            body += [f'[원문과 근거 위치]({n["source"]})', ""]
        if ident in state["maps"]:
            body += [link(n["path"], state["maps"][ident], "Canvas로 보기"), ""]
        if ident == "home":
            body += [link(n["path"], "색상 범례.md", "유형과 저장소별 색상"), ""]
        body += relations(notes, ident, inputs)
        raw = "\n".join(body)+"\n"
        stamp = key(json.dumps(props, sort_keys=True), raw)
        before = old.get("versions", {}).get(ident, {})
        props["updated"] = before["date"] if before.get("stamp") == stamp else today
        state["versions"][ident] = {"stamp": stamp, "date": props["updated"]}
        yaml = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k,v in sorted(props.items()))
        yield n["path"], "---\n"+yaml+"---\n\n"+raw
