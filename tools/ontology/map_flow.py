"""CP-32. The local, opt-in hand-off between skills; no remote writes."""
import json
from pathlib import Path
import re
import tomllib
from urllib.parse import urlsplit

from local import data_rules, plain
from map_sources import ID, git, key, require, safe_dir

STAGES = {"brief": {"work", "requirement"}, "council": {"decision", "problem"},
          "milestone": {"package"}, "design": {"feature", "design", "api", "data", "test"},
          "close": {"retro", "test"}, "ontology": {"problem", "data", "api", "design"}}


def bootstrap(config):
    root = safe_dir(config.parent)
    require(plain(config))
    cfg = tomllib.loads(config.read_text(encoding="utf-8-sig"))
    globs, _ = data_rules(cfg)
    require(globs is not None and root.name == cfg["git"]["ledger_repo"], "check ledger_repo and data rules")
    ident = cfg["project"]["name"]
    require(ID.fullmatch(ident))
    return dict(id=ident, title=cfg["project"].get("title", ident), enabled=False,
                authorized=False, protected=globs, security="internal", audience="internal",
                repos=[], notes=[])


def register(config, names):
    """Pin only explicitly selected registered siblings. Never follow a redirected Git checkout."""
    manifest = bootstrap(config)
    cfg = tomllib.loads(config.read_text(encoding="utf-8-sig"))
    for name in names:
        require(ID.fullmatch(name) and name in cfg["workspace"]["repos"] and name != "ontology",
                "unregistered repository · check workspace.repos")
        path = safe_dir(config.absolute().parent.parent / name)
        require(plain(path / ".git") and (path / ".git").is_dir())
        url = git(path, "remote", "get-url", "origin").decode().strip().removesuffix(".git")
        parts = urlsplit(url)
        require(parts.scheme == "https" and parts.hostname == cfg["git"]["host"]
                and not (parts.username or parts.password or parts.query or parts.fragment),
                f"expected HTTPS origin without credentials on configured host · {name}")
        sha = git(path, "rev-parse", "HEAD").decode().strip()
        manifest["repos"].append(dict(key=key(url), name=name, path=str(path), sha=sha, url=url,
                                     include=[], files={}))
    return manifest


def access(manifest):
    require(manifest.get("authorized") is True and manifest.get("security") in ("internal", "restricted")
            and manifest.get("audience") == manifest["security"], "source access or audience unconfirmed")
    require(isinstance(manifest["protected"], list) and
            all(isinstance(p, str) and p for p in manifest["protected"]), "invalid protection rules")


def transfer(manifest, event):
    access(manifest)
    require(manifest["id"] == event["project"], "wrong project")
    stage = event["stage"]
    row = event["note"]
    require(row["type"] in STAGES[stage] and ID.fullmatch(row["id"]))
    if stage == "close":
        require(event.get("merged") is True, "merge not confirmed")
        if row["type"] == "retro":
            require(row.get("approval") and row.get("status") == "승인", "approval missing")
    if row["type"] == "package":
        require(re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+){1,3}", row["slug"]) and row["ledger"])
    entries = {x["id"]: x for x in manifest["notes"]}
    require(len(entries) == len(manifest["notes"]))
    old = entries.get(row["id"], row)
    for field in ("type", "slug", "ledger", "requirement"):
        require(old.get(field) == row.get(field), "identity changed")
    aliases = [*old.get("aliases", []), old["title"], *row.get("aliases", [])]
    entries[row["id"]] = dict(row, aliases=sorted(set(aliases) - {row["title"]}))
    return dict(manifest, notes=list(entries.values()))


def resolve(manifests, value, project=None):
    hits = []
    for m in manifests:
        if project and m["id"] != project:
            continue
        access(m)
        for n in m["notes"]:
            if n["type"] == "package" and value in [n["title"], n["slug"], n["ledger"], *n.get("aliases", [])]:
                hits.append([m["id"], n["ledger"], n["slug"]])
    return {"candidates": hits, "selected": hits[0] if len(hits) == 1 else None}
