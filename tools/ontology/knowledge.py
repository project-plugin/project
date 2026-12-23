"""project 1.4 · Build, verify or trace a project map from an approved local manifest."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib
import unicodedata

sys.dont_write_bytecode = True
from local import data_rules, plain, protected
from map_flow import register, transfer, resolve, access
from map_notes import describe, load, lookup, markdown, route
from map_render import merge_graph, render
from map_sources import InputError, require, safe_dir, safe_relative


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def artifact_hash(name, raw):
    # Obsidian rewrites JSON indentation after opening a Canvas.
    if name.endswith(".canvas"):
        raw = json.dumps(json.loads(raw), sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False).encode()
    return digest(raw)


def location(root, relative):
    for part in safe_relative(relative).split("/"):
        root /= part
        require(not root.is_symlink() and (not root.exists() or plain(root)), "linked output")
    return root


def previous(folder, globs, prefix, manifest):
    require(not protected(prefix+".ontology.json", globs), "protected metadata")
    meta = location(folder, ".ontology.json")
    if not meta.exists():
        require(not folder.exists() or not any(folder.iterdir()), "unmanaged folder")
        return {}
    state = json.loads(meta.read_bytes())
    require(state["project"] == manifest["id"] and state["security"] == manifest["security"],
            "project or audience changed")
    state["canvases"] = {}
    for path, expected in state["hashes"].items():
        require(path.endswith((".md", ".canvas")) and not protected(prefix+path, globs), "protected note")
        current = location(folder, path)
        require(current.is_file(), f"managed file missing · {path}")
        raw = current.read_bytes()
        if path.endswith(".canvas"):
            state["canvases"][path] = json.loads(raw)
        else:
            require(digest(raw) == expected, f"manual change; compare before publishing · {path}")
    return state


def stock(root):
    return {unicodedata.normalize("NFC", f.relative_to(root).as_posix())
            for f in root.rglob("*") if f.is_file() and f.suffix in {".md", ".canvas"}}


def verify_canvas(files, prefix):
    for path, value in files.items():
        if not path.endswith(".canvas"):
            continue
        board = json.loads(value)
        ids = {n["id"] for n in board["nodes"]}
        require(len(ids) == len(board["nodes"]), "duplicate card")
        for card in board["nodes"]:
            if card["type"] == "file":
                require(card["file"].startswith(prefix) and card["file"][len(prefix):] in files,
                        "missing card target")
        for edge in board["edges"]:
            require(edge["fromNode"] in ids and edge["toNode"] in ids, "missing edge target")


def build(manifest, old, prefix, graph):
    project, notes = load(manifest, old)
    files, state = render(project, notes, old, prefix)
    updated = merge_graph(graph, state, old)
    files.update(markdown(project, notes, state, old, manifest["security"]))
    require(len(files) == len(notes) + len(state["maps"]) + 1, "missing generated note")
    verify_canvas(files, prefix)
    state["project"] = project["id"]
    state["excluded"] = project["excluded"]
    state["security"] = manifest["security"]
    state["hashes"] = {k: artifact_hash(k,v.encode()) for k, v in files.items()}
    return notes, files, state, updated


def replace(path, value):
    if value is None:
        path.unlink(missing_ok=True)
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        out.write(value)
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def publish(vault, changes, before, verify):
    """Keep a byte-for-byte undo log until all managed files and graph settings verify."""
    undo, created = [], []
    try:
        for name, data in changes.items():
            path = location(vault, name)
            require((path.read_bytes() if path.exists() else None) == before[name], "concurrent edit")
            for parent in reversed(path.parents):
                if not parent.exists():
                    parent.mkdir()
                    created.append(parent)
            undo.append((path, before[name]))
            replace(path, data)
        verify()
    except BaseException:
        for path, data in reversed(undo):
            replace(path, data)
        for path in reversed(created):
            path.rmdir()
        raise


def check_files(folder, state, graph_path, graph):
    require(stock(folder) == set(state["hashes"]), "inventory mismatch")
    for path, sha in state["hashes"].items():
        require(artifact_hash(path,location(folder, path).read_bytes()) == sha, "artifact mismatch")
    require(json.loads(graph_path.read_bytes()) == graph, "graph mismatch")


def changes_for(vault, outputs, protected_paths):
    changes, before = {}, {}
    for name, value in outputs.items():
        require(not protected(name, protected_paths), "protected output")
        dest = location(vault, name)
        original = dest.read_bytes() if dest.exists() else None
        if original and value and name.endswith(".canvas") and json.loads(original) == json.loads(value):
            continue
        if original != value:
            changes[name], before[name] = value, original
    return changes, before


def project_guard(vault, manifest):
    cfg = location(vault, "project.toml")
    if cfg.exists():
        rules, _ = data_rules(tomllib.loads(cfg.read_text(encoding="utf-8-sig")))
        require(rules is not None, "invalid protection rules")
        manifest = dict(manifest, protected=manifest["protected"] + rules)
    access(manifest)
    return manifest


@contextmanager
def writing(vault, active):
    if not active:
        yield
        return
    lock = vault / ".ontology-write.lock"
    with lock.open("xb"):
        try:
            yield
        finally:
            lock.unlink()


def preview_conflict(manifest, prefix, old, exc):
    project, notes = load(manifest, old)
    try:
        _, state = render(project, notes, {"palette":old.get("palette", {})}, prefix)
    except InputError:
        _, state = render(project, notes, {}, prefix)
    return dict(preview=True, conflicts=1, reason=str(exc), applied=0, changes=None,
                notes=len(notes), maps=len(state["maps"]), target=prefix,
                proposed_rules=state["rules"], action="기존 설정 백업과 비교 후 충돌 규칙을 확인하세요")


def plan(vault, prefix, manifest, preview=False):
    folder = location(vault, prefix[:-1])
    require(not protected(".obsidian/graph.json", manifest["protected"]), "protected graph")
    graph_path = location(vault, ".obsidian/graph.json")
    graph = json.loads(graph_path.read_bytes()) if graph_path.exists() else {}
    old = previous(folder, manifest["protected"], prefix, manifest)
    require(old.get("security", manifest["security"]) == manifest["security"], "audience changed")
    try:
        notes, files, state, updated = build(manifest, old, prefix, graph)
    except ValueError as exc:
        if preview and str(exc).startswith("색상 충돌"):
            return preview_conflict(manifest, prefix, old, exc)
        raise
    require(stock(folder) == set(old.get("hashes", {})), "unmanaged notes")
    outputs = {prefix+k: v.encode() for k, v in files.items()}
    for path in old.get("hashes", {}).keys() - files.keys():
        outputs[prefix+path] = None
    outputs[prefix+".ontology.json"] = dump(state).encode()
    if updated != graph:
        outputs[".obsidian/graph.json"] = dump(updated).encode()
    changes, before = changes_for(vault, outputs, manifest["protected"])
    return notes, state, changes, before, lambda: check_files(folder, state, graph_path, updated)


def run(manifest, vault, folder, mode="preview"):
    vault = safe_dir(vault)
    manifest = project_guard(vault, manifest)
    prefix = safe_relative(unicodedata.normalize("NFC", folder))+"/"
    require(not any(x.startswith(".") for x in prefix.split("/")), "hidden output")
    commit = mode == "apply" and manifest.get("enabled") is True
    if manifest.get("phase") == "close":
        commit = commit and manifest.get("merged") is True
    with writing(vault, commit):
        result = plan(vault, prefix, manifest, mode == "preview")
        if isinstance(result, dict):
            return result
        notes, state, changes, before, verify = result
        unknown = sum(n["type"] == "unknown" for n in notes.values())
        if mode == "check":
            require(not changes and not unknown, "rebuild or classify before publishing")
            verify()
        if commit and changes:
            require(not unknown, "unclassified")
            publish(vault, changes, before, verify)
    return dict(notes=len(notes), maps=len(state["maps"]), changes=len(changes),
                target=prefix, repositories=len(manifest["repos"]), conflicts=0, excluded=state["excluded"],
                checked_sources=len({(x["repo"],x["file"]) for x in notes.values() if x.get("file")}),
                added=sum(data is None for data in before.values()),
                removed=sum(data is None for data in changes.values()),
                modified=sum(before[name] is not None and data is not None for name, data in changes.items()),
                applied=len(changes) if commit else 0, unknown=unknown)


def query(manifest, name, target=None, approved=False, details=False):
    project, notes = load(manifest, {})
    starts = lookup(notes, name, approved)
    if not target:
        return [dict(project=project["id"], id=k, title=notes[k]["title"],
                     path=notes[k]["path"]) for k in starts]
    ends = lookup(notes, target)
    require(len(starts) == len(ends) == 1, "select an unambiguous key")
    path = route(notes, starts[0], ends[0])
    return describe(notes, path) if details else path


def execute(args):
    if args.mode == "init":
        require(args.config and args.repo)
        data = register(args.config, args.repo)
        with args.manifest.open("x", encoding="utf8") as stream:
            stream.write(dump(data))
        return {"enabled": False, "registered": len(data["repos"])}
    require(plain(args.manifest))
    manifest = json.loads(args.manifest.read_bytes())
    if args.mode == "record":
        require(args.event and plain(args.event))
        merged = transfer(manifest, json.loads(args.event.read_bytes()))
        replace(args.manifest, dump(merged).encode())
        return {"recorded": len(merged["notes"])}
    if args.mode == "resolve":
        return resolve([manifest], args.name, manifest["id"])
    if args.mode == "find":
        require(args.name)
        return query(manifest, args.name, args.to, args.approved, args.details)
    require(args.vault)
    return run(manifest, args.vault, args.folder, args.mode)


def diagnostic(exc):
    if isinstance(exc, KeyError):
        field = exc.args[0]
        fields = ("id", "title", "type", "links", "repo", "repos", "key", "name", "url", "path",
                  "include", "sha", "stage", "project", "notes", "ledger_repo", "host", "protected")
        return "missing field · " + (field if field in fields else "check input structure")
    if isinstance(exc, (UnicodeError, json.JSONDecodeError)):
        return "check UTF-8 and JSON syntax"
    return type(exc).__name__


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["init", "record", "preview", "apply", "check", "find", "resolve"])
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--vault", type=Path)
    p.add_argument("--config", type=Path)
    p.add_argument("--event", type=Path)
    p.add_argument("--repo", action="append")
    p.add_argument("--folder", default="wiki")
    p.add_argument("--name")
    p.add_argument("--to")
    p.add_argument("--approved", action="store_true")
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    try:
        print(dump(execute(args)))
    except Exception as exc:
        # Avoid echoing paths or raw values from denied inputs.
        safe = isinstance(exc, InputError)
        reason = str(exc) if safe else diagnostic(exc)
        print("보류 · 첫 오류 1건 ·", reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
