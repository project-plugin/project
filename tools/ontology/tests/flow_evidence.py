"""Observable positive and negative controls for the public skill-flow commands.

Only synthetic repositories are opened. Each case prints the independent
expectation alongside the result and fails the owning unittest on mismatch.
"""

from collections import Counter
from contextlib import ExitStack, redirect_stderr, redirect_stdout
import io
import os
from copy import deepcopy
from io import BytesIO, StringIO
import json
import logging
from pathlib import Path
import shutil
import subprocess
import sys
import unicodedata
from unittest.mock import patch

import knowledge as k
import map_flow as flow
import map_notes as notes
import map_sources as sources

GRAPH = ".obsidian/graph.json"


def snapshot(base):
    return {
        unicodedata.normalize("NFC", p.relative_to(base).as_posix()): p.read_bytes()
        for p in base.rglob("*")
        if p.is_file()
    }


def differences(a, b):
    return sorted(key for key in a.keys() | b.keys() if a.get(key) != b.get(key))


def save(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(k.dump(data), encoding="utf8")


def publication(m, root, mode="apply"):
    # Instrument Python's actual file operations, including attempted writes.
    with ExitStack() as stack:
        opens = [
            stack.enter_context(patch("builtins.open", wraps=open)),
            stack.enter_context(patch.object(io, "open", wraps=io.open)),
        ]
        descriptors = stack.enter_context(patch.object(os, "open", wraps=os.open))
        calls = [
            stack.enter_context(patch.object(os, name, wraps=getattr(os, name)))
            for name in ["mkdir", "rename", "replace", "unlink", "remove", "rmdir"]
        ]
        result = k.run(m, root, "map", mode)
    # Git also opens system devices and pipes. Count only publication paths.
    def inside(value):
        return isinstance(value, (str,bytes,os.PathLike)) and Path(os.fsdecode(value)).is_relative_to(root)

    attempts = sum(any(inside(v) for v in c.args[:2]) for op in calls for c in op.call_args_list)
    attempts += sum(
        any(
            flag in str(call.args[1] if len(call.args) > 1 else call.kwargs.get("mode", "r")) for flag in "wxa+"
        )
        for opened in opens
        for call in opened.call_args_list if inside(call.args[0])
    )
    attempts += sum(
        bool(call.args[1] & (os.O_CREAT | os.O_WRONLY | os.O_RDWR | os.O_TRUNC))
        for call in descriptors.call_args_list if inside(call.args[0])
    )
    return [attempts, result["applied"]]


def initialization(t, m):
    base = t.root / "init"
    base.mkdir()
    personal = base / "personal.md"
    personal.write_text("manual")
    save(base / GRAPH, dict(search="mine", colorGroups=[]))
    before = snapshot(base)
    for label, data, mode in [("disabled", dict(m, enabled=False), "apply"), ("preview", m, "preview")]:
        t.check_map("init-repeat", label, [0, 0], publication(data, base, mode))
        t.assertEqual(snapshot(base), before)
    writes, applied = publication(m, base)

    def sets(folder):
        homes = [
            p
            for p in folder.rglob("업무 지도.md")
            if (p.parent / ".ontology.json").exists()
            and (p.parent / "지도/과제 개요.canvas").exists()
            and (p.parent / "색상 범례.md").exists()
        ]
        cfg = json.loads((folder / GRAPH).read_bytes())
        return [len(homes), sum(r["query"].endswith('업무 지도.md"') for r in cfg["colorGroups"])]

    t.check_map(
        "init-create",
        ["writes, applied, standard folders and rules", writes, applied],
        [True, True, 1, 1],
        [writes > 0, applied > 0, *sets(base)],
    )
    other = t.root / "double"
    shutil.copytree(base, other)
    shutil.copytree(other / "map", other / "second")
    cfg = json.loads((other / GRAPH).read_bytes())
    save(other / GRAPH, dict(cfg, colorGroups=cfg["colorGroups"] * 2))
    t.check_map("init-create", "double", [2, 2], sets(other))
    before = snapshot(base)
    personal.write_text("modified")
    save(base / GRAPH, dict(cfg, search="changed"))
    edited = snapshot(base)
    t.check_map("init-create", "edits", [GRAPH, "personal.md"], differences(before, edited))
    t.check_map(
        "init-repeat",
        "idempotent",
        [0, [], 1, 1],
        [publication(m, base)[1], differences(edited, snapshot(base)), *sets(base)],
    )


def packages(t, original, renamed):
    fields = ["slug", "ledger", "feature", "issue"]

    def keys(row):
        return [row[f] for f in fields]

    for number in ("1", "2"):
        expected = ["ship-" + number, "team/docs#" + number, "F-" + number, "app#" + number]
        for label, m in [("before", original), ("after", renamed)]:
            pkg = next(r for r in m["notes"] if r["id"] == "pkg-" + number)
            t.check_map("milestone-key", label + number, expected, keys(pkg))
            for query in expected[:2]:
                restore_package(t, [m], query, ["shop", expected[1], expected[0]])
    for field in fields:
        row = renamed["notes"][-1]
        mutated = dict(row, **{field: row[field] + "-changed"})
        t.check_map(
            "milestone-key", "mutate " + field, 1, sum(a != b for a, b in zip(keys(row), keys(mutated)))
        )
    x = deepcopy(renamed)
    x["id"] = "other"
    for item in x["notes"][1:]:
        item["ledger"] = item["ledger"].replace("team", "other")
    restore_package(t, [original], "출고 확인", None)
    restore_package(t, [renamed, x], "ship-1", None)
    for project, group in [("shop", "team"), ("other", "other")]:
        expect = [project, group + "/docs#1", "ship-1"]
        restore_package(t, [renamed, x], "ship-1", expect, project)
        restore_package(t, [renamed, x], expect[1], expect)
    restore_package(t, [renamed], "출고 확인", None)
    only = dict(renamed, notes=renamed["notes"][-1:])
    t.check_map("milestone-key", "alias-only scope", [["ship-2", "새 이름", ["출고 확인"]]],
                [[r["slug"], r["title"], r["aliases"]] for r in only["notes"]])
    for title in ("새 이름", "출고 확인"):
        restore_package(t, [only], title, ["shop", "team/docs#2", "ship-2"])


def restore_package(t, projects, query, expected, project=None):
    result = flow.resolve(projects, query, project)
    opened = []
    for m in projects:
        for row in m["notes"]:
            if row["type"] == "package" and [m["id"], row["ledger"], row["slug"]] == result["selected"]:
                opened.append([m["id"], row["ledger"], row["slug"]])
    t.check_map(
        "milestone-key" if expected else "milestone-choice",
        [project, query, result["candidates"]],
        [1, expected, [expected]] if expected else [2, None, []],
        [len(result["candidates"]), result["selected"], opened],
    )


def design(t, m, graph):
    for repo in m["repos"]:
        i = repo["key"]
        target = "code-" + i
        feature = "feature-" + i
        entry = graph[target]
        expected = [i, repo["url"] + "/-/blob/" + repo["sha"] + "/src/order.py#L1", ["check"]]
        t.check_map("design-trace", i, expected, [entry["repo"], entry["source"], entry["symbols"]])
        for key in [feature, i + "#7", i + "-AC1"]:
            t.check_map("design-trace", key, [feature, target], k.query(m, key, target))
            reverse = k.query(m, target, key)
            t.check_map(
                "design-trace",
                "reverse " + key,
                [[target, feature], [i + "#7", i + "-AC1"]],
                [reverse, sorted(graph[reverse[-1]]["aliases"])],
            )
        t.check_map(
            "design-trace", [i, "call site"], expected[1].replace("#L1", "#L2"), entry["call_evidence"]["api"]
        )

    def calls(data):
        return [next(verb for verb, j in data["code-" + i]["links"] if j == "api") for i in "ab"]

    t.check_map("design-trace", "calls", ["호출한다", "호출한다"], calls(graph))
    copy = deepcopy(m)
    item = copy["repos"][0]["files"]["src/order.py"]
    del item["call_evidence"]
    item["links"][-1][0] = "설계상 호출"
    t.check_map("design-claim", "spec only A", ["설계상 호출", "호출한다"], calls(notes.load(copy, {})[1]))


def diagnose(t, case, graph, expected):
    errors = []
    inputs = []
    validate = notes.validate

    def capture(rows, repos):
        inputs.append(sorted(r["type"] for r in rows.values()))
        validate(rows, repos)

    with patch.object(notes, "validate", capture):
        try:
            notes.load(graph, {})
        except ValueError as e:
            errors.append(str(e))
    t.check_map("links-inject" if expected else "links-clean", [case, inputs], expected, errors)


def links(t, example, subject, tracked):
    good = example()
    good["notes"].append(tracked("feature", "feature", "work"))
    diagnose(t, "normal all five categories", good, [])
    for case, extra, message in [
        ("duplicate", subject("work"), "duplicate ID · work"),
        ("missing", dict(subject("bad"), links=[["참조한다", "missing"]]), "broken link · bad · relation 1"),
        (
            "direction",
            dict(subject("bad"), links=[["구현한다", "feature"]]),
            "wrong relation direction · bad · relation 1",
        ),
        ("isolated", dict(subject("alone"), links=[]), "isolated note · alone"),
        (
            "source",
            dict(tracked("lost", "feature", "work"), source=""),
            "missing evidence or unsupported URL · lost",
        ),
    ]:
        diagnose(t, case, dict(good, notes=good["notes"] + [extra]), [message])
    for kind in ["project", "work"]:
        row = dict(subject("alone"), type=kind, links=[])
        diagnose(t, "detached " + kind, dict(good, notes=[row]), ["isolated note · home"])
    diagnose(t, "empty", dict(good, notes=[]), [])
    monitor_reads(t, example())


class GitContent:
    """Allow only the metadata and batch operations expected by the Git reader."""

    files = {b"a" * 40: ("src/alive.md", b"# current"), b"b" * 40: ("backup/old.md", b"# old")}

    def __init__(self):
        self.access = Counter()

    def git(self, path, *args):
        if args == ("remote", "get-url", "origin"):
            return b"https://example.invalid/qa/input.git"
        if args == ("cat-file", "-t", "d" * 40):
            return b"commit\n"
        if args == ("ls-tree", "-rlz", "d" * 40):
            return b"".join(
                b"100644 blob " + oid + b" " + str(len(data)).encode() + b"\t" + name.encode() + b"\0"
                for oid, (name, data) in self.files.items()
            )
        raise AssertionError("unexpected git operation")

    def popen(self, args, **kwargs):
        if args[-2:] != ["cat-file", "--batch"]:
            raise AssertionError("unmonitored subprocess")
        self.stdin = self
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def close(self):
        pass

    def flush(self):
        pass

    def wait(self, timeout):
        return 0

    def write(self, oid):
        oid = oid.strip()
        path, content = self.files[oid]
        self.access[path + " open"] += 1
        stream = BytesIO(content)
        self.access[path + " read"] += 1
        body = stream.read()
        self.stdout = BytesIO(oid + b" blob " + str(len(body)).encode() + b"\n" + body + b"\n")

    def counts(self, path):
        return [self.access[path + " open"], self.access[path + " read"]]


def compare_stock(t, case, published, inspected, expected):
    stock = Counter(published.keys())
    checked = Counter(inspected)
    mismatch = sum((stock - checked).values()) + sum((checked - stock).values())
    trace = [
        sum(Path(path).name == "old.md" for path in published),
        sum(data.count(b"](old.md)") for data in published.values()),
    ]
    t.check_map(
        "links-clean" if case == "normal" else "links-inject",
        [case, sorted(published), sorted(inspected)],
        expected,
        [mismatch, *trace],
    )


def monitor_reads(t, m):
    root = t.root / "reading"
    (root / "repo/.git").mkdir(parents=True)
    m["repos"] = [
        dict(
            name="input",
            key="input",
            path=str(root / "repo"),
            url="https://example.invalid/qa/input",
            sha="d" * 40,
            files={},
            include=["*.md"],
        )
    ]
    transport = GitContent()
    with patch.object(sources, "git", transport.git), patch.object(subprocess, "Popen", transport.popen):
        monitor = (sources.git, subprocess.Popen)
        t.check_map("links-inject", "before first read: git and subprocess", [True, True],
                    [sources.git == transport.git, subprocess.Popen == transport.popen])
        transport.write(b"b" * 40)
        t.check_map(
            "links-inject",
            "discarded backup opens, reads, published",
            [1, 1, 0],
            [*transport.counts("backup/old.md"), len(snapshot(root))],
        )
        transport.access.clear()
        k.run(m, root, "map", "apply")
        with patch.object(k, "artifact_hash", wraps=k.artifact_hash) as digests:
            k.run(m, root, "map", "check")
        t.check_map(
            "links-clean",
            "current open/read and backup open/read",
            [2, 2, 0, 0],
            [*transport.counts("src/alive.md"), *transport.counts("backup/old.md")],
        )
        t.check_map("links-clean", "same monitor after apply and check", True,
                    monitor == (sources.git, subprocess.Popen))
    published = snapshot(root / "map")
    published.pop(".ontology.json")
    paths = [x.args[0] for x in digests.call_args_list]
    generated, verified = paths[: len(published)], paths[len(published) :]
    t.assertTrue(any(b"src/alive.md" in value for value in published.values()))
    t.check_map("links-clean", "generated", sorted(published), sorted(generated))
    t.check_map(
        "links-clean",
        "normal source included",
        True,
        any(b"src/alive.md" in value for value in published.values()),
    )
    compare_stock(t, "dropped check", published, verified[1:], [1, 0, 0])
    injected = published.copy()
    injected["old.md"] = transport.files[b"b" * 40][1]
    injected["업무 지도.md"] += b"[old](old.md)"
    compare_stock(t, "backup file and link", injected, verified + ["old.md"], [0, 1, 1])
    compare_stock(t, "normal", published, verified, [0, 0, 0])


FIXED = dict(
    project="668BFF",
    repo="668BFF",
    module="668BFF",
    work="AD72ED",
    feature="AD72ED",
    requirement="AD72ED",
    package="7270DC",
    decision="D48AF0",
    retro="D48AF0",
    data="E5BE46",
    api="F08B36",
    design="62C4F5",
    test="EE70A6",
    problem="ED5656",
    unknown="B6C543",
)
PALETTE = "27AE77 348AD8 DE943F 26BACA C45796 99B63B 9864CB CD6750 168F8C 85A0E0 D4A823 78BE85 A26D4E 5069C9 DA7790 45A6A1 D74242".split()
WORKSPACE = ".obsidian/workspace.json"


def rule(path):
    return {"query": f'path:"{path}"', "color": {"a": 1, "rgb": 1}}


def prefs(graph, workspace):
    return [
        k.dump(graph["colorGroups"][:2]).encode(),
        k.dump(graph["search"]).encode(),
        k.dump(graph["showOrphans"]).encode(),
        workspace,
    ]


def stored(root):
    return prefs(json.loads((root / GRAPH).read_bytes()), (root / WORKSPACE).read_bytes())


def output_colors(root):
    import map_render as render

    state = json.loads((root / "map/.ontology.json").read_bytes())
    graph = json.loads((root / GRAPH).read_bytes())["colorGroups"]
    legend = (root / "map" / render.LEGEND).read_text().splitlines()
    cards = {}
    for file in (root / "map").rglob("*.canvas"):
        for card in json.loads(file.read_bytes())["nodes"]:
            if card["type"] == "file":
                cards.setdefault(card["file"], []).append(card["color"])
    rows = {}
    for i, path in state["paths"].items():
        first = next(r["color"]["rgb"] for r in graph if r["query"].split('"')[1] in path)
        kind = next(
            line.split('"')[1] for line in (root / path).read_text().splitlines() if line.startswith("type: ")
        )
        label = i[4:] if kind == "code" else render.ROLES[kind][0]
        color = next(
            line.split(chr(96))[-2] for line in legend if label in line and "#" in line and line.startswith("|")
        )
        target = PALETTE[int(label[1:]) - 1] if kind == "code" else FIXED[kind]
        rows[i] = (kind, "#" + target, ["#%06X" % first, cards.get(path, []), color])
    return rows, state["palette"]


def deviations(expected, layers):
    graph, cards, legend = layers
    return [int(graph != expected), int(any(c != expected for c in cards)), int(legend != expected)]


def color_controls(t, rows, palette, config, baseline):
    kind, target, layers = rows["coder01"]
    t.assertTrue(layers[1])
    for j in range(3):
        changed = deepcopy(layers)
        changed[j] = ["#FFFFFF"] if j == 1 else "#FFFFFF"
        t.check_map(
            "colors-inject",
            ["graph/cards/legend", j],
            [int(j == x) for x in range(3)],
            deviations(target, changed),
        )
    for key in ("test", "api"):
        kind, target, layers = rows[key]
        t.assertTrue(layers[1])
        wrong = palette["r01"]
        t.check_map(
            "colors-inject", [kind, target, wrong], [1, 1, 1], deviations(target, [wrong, [wrong], wrong])
        )
    dup = dict(palette, r02=palette["r01"])
    t.check_map("colors-inject", "duplicate pairs", 1, duplicate_pairs(dup))
    for idx in range(4):
        copy = deepcopy(config)
        workspace = b"personal"
        if idx == 0:
            copy["colorGroups"].reverse()
        if idx == 1:
            copy["search"] = "changed"
        if idx == 2:
            copy["showOrphans"] = False
        if idx == 3:
            workspace += b"!"
        t.check_map("colors-inject", ["other project settings changed indices", idx], [idx], changed_parts(baseline, prefs(copy, workspace)))


def duplicate_pairs(palette):
    return sum(n * (n - 1) // 2 for n in Counter(palette.values()).values())


def changed_parts(before, after):
    return [idx for idx, (a, b) in enumerate(zip(before, after)) if a != b]


def try_publish(m, root):
    try:
        result = k.run(m, root, "map", "apply")
    except ValueError as error:
        return [0, 1, str(error)]
    return [1, 0, result["applied"]]


def conflicts(t, m, base, tracked):
    for name in ["shadow", "duplicate"]:
        root = t.root / name
        shutil.copytree(base, root)
        if name == "shadow":
            cfg = json.loads((root / GRAPH).read_bytes())
            cfg["colorGroups"].insert(0, rule("map/"))
            save(root / GRAPH, cfg)
        else:
            path = root / "map/.ontology.json"
            cfg = json.loads(path.read_bytes())
            cfg["palette"]["r02"] = cfg["palette"]["r01"]
            save(path, cfg)
        before = snapshot(root)
        preview = k.run(m, root, "map", "preview")
        result = try_publish(m, root)
        t.check_map(
            "colors-stable",
            [name, preview["reason"]],
            [1, True, 0, 1, []],
            [
                preview["conflicts"],
                bool(preview["proposed_rules"]),
                *result[:2],
                differences(before, snapshot(root)),
            ],
        )
        if name == "shadow":
            t.assertIn("첫 일치색", preview["reason"])
    bad = dict(m, notes=m["notes"] + [tracked("unclassified", "unknown", "work")])
    diagnostic = k.build(bad, {}, "map/", {})[2]["colors"]["unclassified"]
    t.check_map(
        "colors-inject",
        "unknown",
        [1, "#B6C543", 0, 1, "unclassified"],
        [k.run(bad, base, "map", "preview")["unknown"], diagnostic, *try_publish(bad, base)],
    )


class ColorGit(GitContent):
    files = {b"a" * 40: ("src/order.py", b"def check(): pass\n")}

    def git(self, path, *args):
        if args == ("remote", "get-url", "origin"):
            return f"https://example.invalid/qa/{Path(path).name}.git".encode()
        return super().git(path, *args)


def colors(t, example, tracked):
    m = example()
    for kind in [
        "requirement",
        "feature",
        "package",
        "decision",
        "retro",
        "data",
        "api",
        "design",
        "test",
        "problem",
    ]:
        attrs = dict(status="승인", approval="approved") if kind == "retro" else {}
        note = tracked(kind, kind, "work", repo="r01" if kind in ("api", "test") else "", **attrs)
        if kind == "decision":
            note.update(status="채택", approval="approved", links=[["적용한다", "work"]])
        m["notes"].append(note)
    repos = []
    for num in range(1, 18):
        key = f"r{num:02d}"
        path = t.root / key
        (path / ".git").mkdir(parents=True)
        files = {"src/order.py": dict(id="code" + key, links=[["참조한다", "work"]])}
        repos.append(
            dict(
                name=key,
                path=str(path),
                key=key,
                sha="d" * 40,
                url="https://example.invalid/qa/" + key,
                files=files,
                include=["*.py"],
            )
        )
    config = dict(colorGroups=[rule("other-one/"), rule("other-two/")], search="mine", showOrphans=True)
    root = t.root / "colors"
    save(root / GRAPH, config)
    (root / WORKSPACE).write_bytes(b"personal")
    baseline = stored(root)
    transport = ColorGit()
    with patch.object(sources, "git", transport.git), patch.object(subprocess, "Popen", transport.popen):
        for label, batch in [
            ("15", repos[:15]),
            ("reverse", repos[:15][::-1]),
            ("16", repos[:16]),
            ("17", repos),
        ]:
            m["repos"] = batch
            result = try_publish(m, root)
            t.check_map(
                "colors-inject" if label == "15" else "colors-stable",
                [label, "success, blocked"],
                [1, 0],
                result[:2],
            )
            rows, palette = output_colors(root)
            t.assertEqual({r[0] for r in rows.values()}, (set(FIXED) - {"unknown"}) | {"code"})
            missing = sorted(i for i, (_, _, layers) in rows.items() if not layers[1])
            t.check_map("colors-stable", [label, "missing cards"], [], missing)
            errors = {
                i: deviations(target, layers)
                for i, (_, target, layers) in rows.items()
                if any(deviations(target, layers))
            }
            t.check_map("colors-stable", [label, "graph/cards/legend errors"], [0, 0, 0],
                        [sum(err[j] for err in errors.values()) for j in range(3)])
            t.check_map("colors-stable", [label, "other project rules"], [rule("other-one/"), rule("other-two/")],
                        json.loads((root / GRAPH).read_bytes())["colorGroups"][:2])
            if label == "17":
                t.check_map("colors-stable", "first HSL(0,65%,55%)", "#D74242", palette["r17"])
            t.check_map(
                "colors-stable",
                [label, "pairs, layer errors, preference changes"],
                [0, {}, []],
                [duplicate_pairs(palette), errors, changed_parts(baseline, stored(root))],
            )
            t.check_map(
                "colors-stable",
                [label, "repository colors"],
                {f"r{num:02d}": "#" + rgb for num, rgb in enumerate(PALETTE[: len(batch)], 1)},
                palette,
            )
            if label == "15":
                color_controls(t, rows, palette, config, baseline)
                conflicts(t, m, root, tracked)


def update(t, example, subject, tracked):
    root = t.root / "closing"
    root.mkdir()
    m = example()
    m["notes"].append(subject("unrelated", "날짜 확인"))
    a = t.repo("A")
    a["files"] = {"src/order.py": dict(id="impl", links=[["참조한다", "work"]])}
    m["repos"] = [a]
    old = a["sha"]
    test = tracked("testA", "test", "impl", repo="A", status="통과", tested_sha=old, run="job/7")
    test.update(source=sources.source(a, "src/order.py", 1), links=[["검증한다", "impl"]])
    m["notes"].append(test)
    k.run(m, root, "map", "apply")
    before = snapshot(root)
    previous = notes.load(m, {})[1]
    source = Path(a["path"]) / "src/order.py"
    source.write_text(source.read_text() + "\n# updated\n")
    subprocess.run(
        [
            "git",
            "-C",
            a["path"],
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgSign=false",
            "commit",
            "-qam",
            "update",
        ],
        check=True,
    )
    a["sha"] = sources.git(Path(a["path"]), "rev-parse", "HEAD").decode().strip()
    t.assertNotEqual(old, a["sha"])
    m.update(phase="close", merged=False)
    m["notes"].extend(
        [
            tracked("approved", "retro", "impl", status="승인", approval="accepted"),
            tracked("pending", "retro", "impl", status="제안"),
        ]
    )
    t.check_map(
        "close-repeat",
        "before merge",
        [[0, 0], []],
        [publication(m, root), differences(before, snapshot(root))],
    )
    expected = sorted(
        [
            GRAPH,
            "map/.ontology.json",
            "map/검증/A/testA.md",
            "map/저장소/A.md",
            "map/저장소/A/구현/src · order.md",
            "map/지도/업무 · 출고 수량 확인.canvas",
            "map/회고/approved.md",
        ]
    )
    m["merged"] = True
    writes, applied = publication(m, root)
    after = snapshot(root)
    current = notes.load(m, {})[1]
    t.check_map(
        "close-update",
        "writes, applied, files",
        [True, len(expected), expected],
        [writes > 0, applied, differences(before, after)],
    )
    cfg = json.loads(before[GRAPH])
    fresh = json.loads(after[GRAPH])
    new_rules = [r for r in fresh["colorGroups"] if r not in cfg["colorGroups"]]
    fresh["colorGroups"] = [r for r in fresh["colorGroups"] if r not in new_rules]
    t.check_map(
        "close-update",
        "added graph rule",
        [['path:"map/회고/"'], True],
        [[x["query"] for x in new_rules], cfg == fresh],
    )
    t.check_map(
        "close-update",
        "approved and pending",
        ["approved"],
        [i for i, n in current.items() if n["type"] == "retro"],
    )
    t.check_map(
        "close-update",
        "test history",
        ["통과", "과거 통과 · 현재 미확인", True, "job/7"],
        [
            previous["testA"]["status"],
            current["testA"]["status"],
            current["testA"]["tested_sha"] == old,
            current["testA"]["run"],
        ],
    )
    t.check_map(
        "close-repeat", "after merge", [0, []], [publication(m, root)[1], differences(after, snapshot(root))]
    )


MARKERS = (b"SIMULATED_PRIVATE_VALUE", b"/synthetic-only/private-location")


def leaks(data):
    return [data.count(marker) for marker in MARKERS]


def capture(action):
    out, err, log = StringIO(), StringIO(), StringIO()
    handler = logging.StreamHandler(log)
    with patch.object(logging.getLogger(), "handlers", [handler]), redirect_stdout(out), redirect_stderr(err):
        result = action()
    return result, [leaks(item.getvalue().encode()) for item in (out, err, log)]


def recovery_controls(t, files, source):
    def flip(data):
        return bytes([data[0] ^ 1]) + data[1:]

    home = "map/업무 지도.md"
    edited = dict(files)
    for name in [home, GRAPH]:
        edited[name] = flip(files[name])
    t.check_map(
        "restore-inject",
        "byte edits: source changed, changed publication paths",
        [True, sorted([home, GRAPH])],
        [flip(source) != source, differences(files, edited)],
    )
    moved = dict(files)
    del moved[home]
    moved["relocated"] = moved.pop(GRAPH)
    t.check_map(
        "restore-inject", "deleted and moved", sorted([home, GRAPH, "relocated"]), differences(files, moved)
    )
    sample = b" ".join(MARKERS)
    injected = dict(files)
    injected["map/new.md"] = sample
    injected["map/new.canvas"] = k.dump({"nodes": [dict(text=sample.decode())]}).encode()

    def plant():
        print(sample.decode())
        print(sample.decode(), file=sys.stderr)
        logging.warning(sample.decode())

    _, counts = capture(plant)
    new = differences(files, injected)
    t.check_map("restore-inject", "new paths", ["map/new.canvas", "map/new.md"], new)
    t.check_map(
        "restore-inject",
        "stdout stderr log canvas markdown",
        [[1, 1]] * 5,
        counts + [leaks(injected[path]) for path in new],
    )


def restore(t, example, subject):
    original = t.root / "original"
    original.mkdir()
    m = example()
    k.run(m, original, "map", "apply")
    recovery_controls(t, snapshot(original), k.dump(m).encode())
    m["notes"].append(dict(subject("sim", MARKERS[0].decode()), summary=MARKERS[1].decode()))
    for case, extra in [
        ("read", dict(authorized=False)),
        ("protected", dict(protected=["map/*"])),
        ("audience", dict(audience="public")),
        ("midwrite", {}),
    ]:
        root = t.root / ("restore-" + case)
        shutil.copytree(original, root)
        src = t.root / (case + ".json")
        save(src, dict(m, **extra))
        check_recovery(t, case, root, src)


def check_recovery(t, case, root, src):
    before = snapshot(root)
    initial = src.read_bytes()
    observed = []
    replace = k.replace

    def interrupt(path, value):
        replace(path, value)
        if (
            case == "midwrite"
            and not observed
            and path.suffix == ".canvas"
            and value
            and MARKERS[0] in value
            and path.relative_to(root).as_posix() not in before
        ):
            now = snapshot(root)
            observed.append(
                [
                    sum(now.get(i) != before[i] for i in before) > 0,
                    path.relative_to(root).as_posix() not in before,
                    leaks(path.read_bytes())[0] > 0,
                ]
            )
            raise OSError("injected failure after publication")

    args = ["knowledge.py", "apply", "--manifest", str(src), "--vault", str(root), "--folder", "map"]
    with patch.object(sys, "argv", args), patch.object(k, "replace", interrupt):
        code, counts = capture(k.main)
    after = snapshot(root)
    t.check_map(
        "restore-failure",
        [case, "exit, modified before failure, new card, marker"],
        [2, [[True, True, True]] if case == "midwrite" else []],
        [code, observed],
    )
    t.check_map(
        "restore-failure",
        [case, "source, graph, paths, bytes"],
        [True, True, 0, 0],
        [
            src.read_bytes() == initial,
            after.get(GRAPH) == before[GRAPH],
            len(after.keys() ^ before.keys()),
            len(differences(before, after)),
        ],
    )
    t.check_map(
        "restore-failure",
        [case, "stdout stderr log residue"],
        [[0, 0]] * 4,
        counts + [leaks(k.dump(list(after)).encode() + b"".join(after.values()))],
    )
