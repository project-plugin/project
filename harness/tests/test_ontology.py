"""F-PL-27 against synthetic Git repositories and controlled resource boundaries."""

from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "ontology"
sys.path.insert(0, str(TOOLS))
import cli
from local import Budget, Repository, Unknown

CONFIG = """[workspace]
repos = ["docs", "app"]
[data]
protected_globs = ["private/*", "protected.py"]
allow_globs = ["private/*"]
flag = true
other = false
label = "SYNTHETIC_SENTINEL"
"""
DIRECT = '''import tomllib
with open("../docs/project.toml", "rb") as f:
    cfg = tomllib.load(f)
flag = cfg["data"]["flag"]
'''
DIRECT_GET = DIRECT.replace('cfg["data"]["flag"]', 'cfg.get("data", {}).get("flag")')
CANDIDATE = '''def read(cfg):
    section = cfg.get("data", {})
    return section.get("flag")
'''
NEGATIVE = DIRECT.rsplit("flag =", 1)[0] + '''# cfg["data"]["flag"]
other = {"data": {"flag": False}}
a = other["data"]["flag"]
b = cfg["data"][key]
def shadow(cfg):
    cfg = other
    return cfg["data"]["flag"]
def shadow_open(open):
    with open("../docs/project.toml", "rb") as f:
        local = tomllib.load(f)
    return local["data"]["flag"]
cfg = other
c = cfg["data"]["flag"]
''' + DIRECT.replace("project.toml", "alternate.toml")
GIT_ENV = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}

AUDIT = r'''
import os, pathlib, socket, stat, subprocess, sys

sys.path.insert(0, sys.argv[1])
import cli
from local import GIT_FLAGS, git_env

counts = dict(socket=0, process=0, locks=0, git=0, writes=0)
def permitted_sink(target):
    if target == os.devnull:
        return True
    try:
        return isinstance(target, int) and stat.S_ISFIFO(os.fstat(target).st_mode)
    except OSError:
        return False

def git_call(arguments):
    executable, command, _, env = arguments
    if os.path.basename(executable) != "git":
        counts["process"] += 1
        raise AssertionError("unexpected process")
    locks = env.get("GIT_OPTIONAL_LOCKS") == "0" or "--no-optional-locks" in command
    if not locks:
        counts["locks"] += 1
        raise AssertionError("Git optional locks enabled")
    if not (env.get("GIT_NO_LAZY_FETCH") == "1" and env.get("GIT_ALLOW_PROTOCOL") == ""
            and "core.fsmonitor=false" in command and "core.excludesFile=/dev/null" in command):
        raise AssertionError("Git guard missing")
    action = command[len(GIT_FLAGS) + 1]
    if action not in {"rev-parse", "config", "ls-tree", "ls-files", "check-ignore", "blame"}:
        raise AssertionError("unexpected Git command")
    if action == "blame" and "--no-textconv" not in command:
        raise AssertionError("text conversion not disabled")
    counts["git"] += 1

def audit(event, arguments):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname"}:
        counts["socket"] += 1
        raise AssertionError("unexpected network call")
    if event == "subprocess.Popen":
        git_call(arguments)
    if event == "open":
        target, _, flags = arguments
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            if not permitted_sink(target):
                counts["writes"] += 1
    if event in {"os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.truncate",
                 "os.link", "os.symlink", "sqlite3.connect"}:
        counts["writes"] += 1

def blocked(call):
    try:
        call()
    except AssertionError:
        return
    raise AssertionError("positive control went undetected")

sys.addaudithook(audit)
with socket.socket() as conn:
    blocked(lambda: conn.connect(("127.0.0.1", 9)))
blocked(lambda: subprocess.run(["glab", "--version"]))
env = git_env()
env.pop("GIT_OPTIONAL_LOCKS")
blocked(lambda: subprocess.run(["git", *GIT_FLAGS, "rev-parse", "HEAD"], env=env))

with open(os.devnull, "wb"):
    pass
reader, writer = os.pipe()
os.close(reader)
with open(writer, "wb"):
    pass
sink_false_positives = counts["writes"]

cache = pathlib.Path(sys.argv[3]).with_name("synthetic-cache")
cache.write_text("probe")
cache.unlink()
controls = counts.copy()
counts = dict.fromkeys(counts, 0)

import json
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()) as output:
    codes = [cli.main(["scan", "--config", path, "--json"]) for path in sys.argv[2:4]]
    codes.append(cli.main(["impact", "--config", sys.argv[2], "--key", "data.absent", "--json"]))
results = [json.loads(line) for line in output.getvalue().splitlines()]
print(json.dumps(dict(controls=controls, counts=counts, sinks=sink_false_positives,
                      codes=codes, results=results)))
'''


class Ontology(unittest.TestCase):
    def evidence(self, message):
        # Preserve the runner's single-line test IDs for ac_ids and trace.
        self.addClassCleanup(print, message, file=sys.stderr)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.docs = self.base / "docs"
        self.app = self.base / "app"
        self.config = self.docs / "project.toml"
        self.source = self.app / "main.py"
        self.init(self.docs)
        self.init(self.app)
        self.config.write_text(CONFIG, encoding="utf-8")
        self.source.write_text(DIRECT, encoding="utf-8")
        self.docs_head = self.commit(self.docs, "[#20] docs: fixture")
        self.app_head = self.commit(self.app, "[#12] feat: fixture")

    def git(self, root, *args):
        result = subprocess.run(
            ["git", "-C", str(root), *args], text=True, env=GIT_ENV, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def init(self, root):
        root.mkdir()
        self.git(root, "init", "-q")
        self.git(root, "config", "user.name", "qa")
        self.git(root, "config", "user.email", "qa@example.invalid")

    def commit(self, root, title):
        self.git(root, "add", "-A")
        self.git(root, "commit", "-qm", title)
        return self.git(root, "rev-parse", "HEAD")

    def command(self, mode="scan", *args, config=None):
        return [mode, "--config", str(config or self.config), "--json", *args]

    def run_cli(self, mode="scan", *args, config=None, expected=0):
        result = subprocess.run(
            [sys.executable, str(TOOLS / "cli.py"), *self.command(mode, *args, config=config)],
            text=True, capture_output=True, cwd=self.app,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        if expected == 2:
            self.assertEqual(result.stdout, "")
            return result
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "ok" if expected == 0 else "unknown")
        if expected:
            self.assertEqual(data["relations"], [])
        return data

    def in_process(self, budget=None, *, config=None):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = cli.main(self.command(config=config), budget=budget)
        return code, json.loads(out.getvalue())

    @unittest.skipUnless(os.name == "nt", "Windows junction")
    def test_f_pl_27_ac5_windows_junction_is_not_a_source_root(self):
        import _winapi
        alias = self.base / "alias"
        _winapi.CreateJunction(str(self.app), str(alias))
        result = self.run_cli("scan", "--repo", f"app={alias}", expected=1)
        self.assertEqual(result["reason"], "unavailable")
        external = self.base / "external"
        external.mkdir()
        (external / "outside.py").write_text(DIRECT, encoding="utf8")
        _winapi.CreateJunction(str(external), str(self.app / "nested"))
        self.assertEqual([r["usage"]["path"] for r in self.run_cli()["relations"]], ["main.py"])

    @unittest.skipUnless(os.name == "nt", "Windows checkout")
    def test_f_pl_27_ac4_crlf_and_executable_checkout(self):
        self.git(self.app, "update-index", "--chmod=+x", "main.py")
        self.git(self.app, "commit", "-qm", "[#12] feat: executable")
        for path in (self.config, self.source):
            path.write_bytes(path.read_text(encoding="utf8").replace("\n", "\r\n").encode())
        history = self.run_cli("history", "--issue", "app#12")
        self.assertEqual(history["relations"][0]["issue"]["id"], "app#12")
        self.source.write_bytes(self.source.read_bytes() + b"# edited\r\n")
        self.assertTrue(self.run_cli("scan")["relations"][0]["working"])

    @unittest.skipUnless(os.name == "nt", "Windows directory handles")
    def test_f_pl_27_ac5_windows_directory_lock(self):
        from local import directory
        with directory(self.app), self.assertRaises(PermissionError):
            self.app.rename(self.base / "moved")

    @unittest.skipUnless(os.name == "nt", "Windows extended paths")
    def test_f_pl_27_ac5_windows_long_path(self):
        target = Path("\\\\?\\" + str(self.app)) / ("a" * 125) / ("b" * 125) / "long.py"
        target.parent.mkdir(parents=True)
        target.write_text(DIRECT, encoding="utf8")
        paths = [row["usage"]["path"] for row in self.run_cli()["relations"]]
        self.assertTrue(any(len(path) > 250 and path.endswith("/long.py") for path in paths))

    def test_f_pl_27_ac1_declaration_direct_get_and_parameter(self):
        (self.app / "get.py").write_text(DIRECT_GET, encoding="utf-8")
        (self.app / "param.py").write_text(CANDIDATE, encoding="utf-8")
        app_head = self.commit(self.app, "[#13] feat: alternatives")
        rows = self.run_cli()["relations"]
        self.assertEqual(len(rows), 3)
        by_path = {row["usage"]["path"]: row for row in rows}
        for path in ("get.py", "main.py"):
            row = by_path[path]
            self.assertEqual(row["key"], "data.flag")
            self.assertEqual(row["declaration"], dict(repo="docs", path="project.toml",
                                                     line=6, head=self.docs_head))
            self.assertEqual(row["usage"], dict(repo="app", path=path, line=4,
                                               head=app_head, function=None))
            self.assertEqual(row["confidence"], "confirmed")
            self.assertFalse(row["working"])
        row = by_path["param.py"]
        self.assertEqual((row["confidence"], row["usage"]["line"], row["usage"]["function"]),
                         ("candidate", 3, "read"))

    def test_f_pl_27_ac1_guarded_section_is_only_a_candidate(self):
        self.source.write_text(
            'def read(cfg):\n'
            '    data = cfg.get("data")\n'
            '    data = data if isinstance(data, dict) else {}\n'
            '    return data.get("flag")\n', encoding="utf-8")
        self.commit(self.app, "[#14] feat: validate section type")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["confidence"], row["usage"]["line"], row["issue"]["id"]),
                         ("candidate", 4, "app#14"))
        self.source.write_text(
            'def read(cfg):\n'
            '    data = cfg.get("data")\n'
            '    data = {}\n'
            '    return data.get("flag")\n', encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac1_unrelated_method_keeps_parameter(self):
        self.source.write_text(
            'def read(cfg, log):\n'
            '    log.debug("sample")\n'
            '    section = cfg.get("data", {})\n'
            '    return section.get("flag")\n', encoding="utf-8")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["usage"]["line"], row["confidence"]), (4, "candidate"))

    def test_f_pl_27_ac2_method_sees_outer_reassignment(self):
        method = DIRECT.split("flag =")[0] + (
            'class A:\n'
            '    def read(self):\n'
            '        return cfg["data"]["flag"]\n')
        self.source.write_text(method, encoding="utf-8")
        row, = self.run_cli()["relations"]
        self.assertEqual(row["usage"]["function"], "read")
        self.source.write_text(method + 'cfg = {"data": {"flag": False}}\n', encoding="utf-8")
        self.commit(self.app, "[#14] feat: different source")
        self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac2_external_reassignment_in_sibling_function(self):
        for declaration in ("global", "nonlocal"):
            with self.subTest(declaration=declaration):
                code = (DIRECT.split("flag =")[0]
                        + 'def reset():\n'
                        + f'    {declaration} cfg\n'
                        + '    cfg = {"data": {"flag": False}}\n'
                        + 'def read():\n'
                        + '    return cfg["data"]["flag"]\n'
                        + 'reset()\n'
                        + 'read()\n')
                if declaration == "nonlocal":
                    code = "def outer():\n" + "".join("    " + line for line in code.splitlines(True))
                self.source.write_text(code, encoding="utf-8")
                self.commit(self.app, "[#15] feat: sibling")
                self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac3_configuration_and_mapped_owner_must_agree(self):
        other = self.base / "other"
        self.init(other)
        (other / "other.py").write_text(DIRECT, encoding="utf-8")
        self.commit(other, "[#14] feat: separate project")
        self.run_cli("scan", "--repo", f"docs={other}", expected=2)
        self.run_cli("scan", "--repo", f"docs={other}", "--repo", f"app={self.docs}", expected=2)
        row, = self.run_cli("scan", "--repo", f"docs={self.docs}")["relations"]
        self.assertEqual(row["declaration"]["head"], self.docs_head)

    def test_f_pl_27_ac2_lambda_uses_stable_closure_bindings(self):
        prefix = DIRECT.split("flag =")[0]
        read = 'read = lambda: cfg["data"]["flag"]\n'
        reset = 'cfg = {"data": {"flag": False}}\n'
        for suffix in (read + reset, 'def reset():\n    global cfg\n    ' + reset + read,
                       'refs = [lambda: cfg["data"]["flag"] for cfg in [{}]]\n'):
            with self.subTest(suffix=suffix):
                self.source.write_text(prefix + suffix, encoding="utf-8")
                self.commit(self.app, "[#17] feat: another binding")
                self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")
        self.source.write_text(prefix + read + 'other = lambda cfg: cfg["data"]["flag"]\n',
                               encoding="utf-8")
        self.commit(self.app, "[#18] feat: stable and parameter")
        self.assertEqual([row["confidence"] for row in self.run_cli()["relations"]],
                         ["confirmed", "candidate"])

    def test_f_pl_27_ac2_generator_delay_and_eager_outer_iterable(self):
        prefix = DIRECT.split("flag =")[0]
        value = 'cfg["data"]["flag"]'
        cases = [
            (f"({value} for _ in [0])", 0),
            (f"(n for n in [0] if {value})", 0),
            (f"(n for _ in [0] for n in [{value}])", 0),
            (f"((lambda: {value}) for _ in [0])", 0),
            (f"(n for n in [{value}])", 1),
            (f"[{value} for _ in [0]]", 1),
        ]
        for expr, expected in cases:
            with self.subTest(expr=expr):
                self.source.write_text(prefix + f'gen = {expr}\n'
                                       + 'cfg = {"data": {"flag": False}}\nlist(gen)\n',
                                       encoding="utf-8")
                self.commit(self.app, "[#17] feat: evaluation order")
                result = self.run_cli(expected=0 if expected else 1)
                self.assertEqual(len(result["relations"]), expected)
                if not expected:
                    self.assertEqual(result["reason"], "no_match")

    def test_f_pl_27_ac2_generator_stable_sources_and_parameters(self):
        code = (DIRECT.split("flag =")[0]
                + 'gen = (cfg["data"]["flag"] for _ in [0])\n'
                + 'def read(arg):\n'
                + '    return (v for v in [0] if arg["data"]["flag"])\n')
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#17] feat: stable generator")
        self.assertEqual([(r["usage"]["line"], r["confidence"]) for r in self.run_cli()["relations"]],
                         [(4, "confirmed"), (6, "candidate")])

    def test_f_pl_27_ac2_comprehension_scope_masks_all_iteration_names(self):
        prefix = DIRECT.split("flag =")[0]
        clause = 'for a in [0] if cfg["data"]["flag"] for cfg, b in [({}, 0)]'
        expressions = [f'[1 {clause}]', f'{{1 {clause}}}', f'{{a: b {clause}}}', f'(1 {clause})']
        code = prefix + "\n".join(expressions) + '\nvisible = cfg["data"]["flag"]\n'
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#17] feat: local names")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["usage"]["line"], row["confidence"]), (8, "confirmed"))

    def test_f_pl_27_ac2_class_scope_only_accessible_to_outer_iterable(self):
        prefix = DIRECT.split("flag =")[0]
        code = (prefix + 'class Example:\n'
                + '    local = cfg\n'
                + '    values = [local["data"]["flag"] for _ in [0]]\n'
                + '    source = [x for x in [local["data"]["flag"]]]\n')
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#18] feat: class scope")
        rows = self.run_cli()["relations"]
        self.assertEqual([row["usage"]["line"] for row in rows], [7])

    def test_f_pl_27_ac2_lambda_nonlocal_and_defaults(self):
        self.source.write_text(
            'def outer(cfg):\n'
            '    def reset():\n'
            '        nonlocal cfg\n'
            '        cfg = {}\n'
            '    return lambda: cfg["data"]["flag"]\n', encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")
        self.source.write_text(DIRECT.split("flag =")[0]
                               + 'read = lambda flag=cfg["data"]["flag"]: flag\ncfg = {}\n',
                               encoding="utf-8")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["usage"]["line"], row["confidence"]), (4, "provisional"))

    def test_f_pl_27_ac3_ledger_location_does_not_change_source_repository(self):
        self.config.write_text(CONFIG + '\n[git]\nledger_repo = "app"\n', encoding="utf-8")
        self.commit(self.docs, "[#14] docs: ledger")
        row, = self.run_cli("history", "--issue", "app#12",
                            config="../docs/project.toml")["relations"]
        self.assertEqual((row["declaration"]["repo"], row["usage"]["repo"]), ("docs", "app"))

    def test_f_pl_27_ac6_parse_line_in_both_formats(self):
        result = dict(status="unknown", reason="parse_error", stage="input", line=3, relations=[])
        self.assertIn("line=3", cli.human(result))

    def test_f_pl_27_ac1_toml_ignores_values_and_dotted_declarations(self):
        settings = CONFIG.replace('flag = true', '''snippet = """
[ghost]
flag = true
"""
"flag" = true
nested.flag = true''')
        self.config.write_text(settings, encoding="utf-8")
        self.source.write_text(DIRECT + '\nghost = cfg["ghost"]["flag"]\n', encoding="utf-8")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["key"], row["declaration"]["line"]), ("data.flag", 10))

    def test_f_pl_27_ac2_closure_mutates_source_before_later_rebinding(self):
        prefix = DIRECT.split("flag =")[0]
        for tail in ("cfg = None", "del cfg", "cfg.keys()", "cfg.clear()"):
            with self.subTest(tail=tail):
                body = ('def reset():\n    cfg["data"] = {"flag": False}\n'
                        'reset()\nflag = cfg["data"]["flag"]\n')
                self.source.write_text(prefix + body + tail + "\n", encoding="utf-8")
                self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")
        alias = ('alias = cfg\ndef reset():\n    local = alias\n    local.clear()\n'
                 'reset()\nflag = cfg["data"]["flag"]\nalias = None\n')
        self.source.write_text(prefix + alias, encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac2_read_only_dictionary_methods_keep_evidence(self):
        code = DIRECT + ('def dump():\n    return list(cfg.keys()), cfg.values(), cfg.items(), cfg.copy()\n'
                         'cfg.keys()\nother = cfg["data"]["other"]\n')
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#21] feat: inspect keys")
        self.assertEqual(sorted(row["usage"]["line"] for row in self.run_cli()["relations"]), [4, 8])

    def test_f_pl_27_ac2_leaf_value_operations_keep_reads(self):
        code = DIRECT + (
            'def show():\n'
            '    return cfg["data"]["flag"].strip()\n'
            'def count():\n'
            '    n = cfg.get("data", {}).get("flag")\n'
            '    n += 1\n'
            'section = cfg["data"]\n'
            'text = section["flag"].lower()\n'
            'last = cfg["data"]["flag"]\n'
        )
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#24] feat: use leaf values")
        rows = self.run_cli()["relations"]
        self.assertEqual(sorted(row["usage"]["line"] for row in rows), [4, 6, 8, 11, 12])
        self.assertEqual({row["confidence"] for row in rows}, {"confirmed"})

    def test_f_pl_27_ac2_string_methods_on_uncertain_and_copied_values(self):
        for body in ('    view = cfg.copy()\n    return view["data"]["flag"].strip()\n',
                     '    return cfg["data"]["flag"].strip()\ncfg = None\n'):
            with self.subTest(body=body):
                self.source.write_text(DIRECT + "def show():\n" + body, encoding="utf-8")
                self.commit(self.app, "[#25] feat: trim text")
                row, = self.run_cli()["relations"]
                self.assertEqual((row["usage"]["line"], row["confidence"]), (4, "confirmed"))

    def test_f_pl_27_ac2_loop_closure_sees_later_binding(self):
        for body in ('    reset = lambda: cfg.clear()', '    def reset(): cfg.clear()'):
            with self.subTest(body=body):
                code = DIRECT.replace("with open", "for cfg in [{}]:\n" + body + "\nwith open")
                self.source.write_text(code.replace("flag =", "reset()\nflag ="), encoding="utf-8")
                self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac2_shared_dictionary_mutations(self):
        prefix = DIRECT.split("flag =")[0]
        for change in (
            'cfg.copy()["data"]["flag"] = False',
            'temp = cfg.copy()\ntemp["data"].clear()',
            'cfg.__getitem__("data").update(flag=False)',
            'for s in cfg.values(): s.clear()',
            'for _, section in cfg.items(): section.clear()',
            'for section in list(cfg.values()): section.clear()',
            'cfg |= {"data": {"flag": False}}',
            'section = cfg["data"]\nsection |= {"flag": False}',
            'other = dict(cfg)\nother["data"].clear()',
        ):
            with self.subTest(change=change):
                self.source.write_text(prefix + 'alias = cfg\n' + change + '\nflag = alias["data"]["flag"]\n',
                                       encoding="utf-8")
                self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac2_generator_target_cannot_mutate_shadowed_source(self):
        code = DIRECT + ('gen = (cfg.update(x=1) for cfg in [{}])\n'
                         'more = (cfg.clear() for a, cfg in [(0, {})])\n')
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#23] feat: unrelated iterator")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["usage"]["line"], row["confidence"]), (4, "confirmed"))

    def test_f_pl_27_ac2_mutations_in_other_scopes(self):
        prefix = DIRECT.split("flag =")[0]
        for body in (
            'def reset():\n    cfg["data"] = {"flag": False}\nreset()\n',
            'alias = cfg\ndef reset():\n    alias.update(data={})\nreset()\n',
            'def reader():\n    return cfg["data"]["flag"]\n'
            'def reset():\n    del cfg["data"]\nreset()\n',
            'reset = lambda: cfg.clear()\nreset()\n',
            'changes = (cfg.clear() for _ in [0])\nnext(changes)\n',
        ):
            with self.subTest(body=body):
                self.source.write_text(prefix + body + 'flag = cfg["data"]["flag"]\n', encoding="utf-8")
                self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")
        code = prefix + 'def reset(cfg):\n    cfg["data"] = {}\nflag = cfg["data"]["flag"]\n'
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#20] feat: separate parameter")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["usage"]["line"], row["confidence"]), (6, "confirmed"))

    def test_f_pl_27_ac2_replaced_section_in_assignment_targets(self):
        for target in (
            'cfg["data"], _ = {"flag": False}, 0',
            '[_, [*cfg["data"]]] = [0, []]',
            'for cfg["data"] in [{"flag": False}]: pass',
            'for _, (cfg["data"],) in [(0, ({},))]: pass',
            '[0 for cfg["data"] in [{"flag": False}]]',
            'class Local:\n    cfg["data"] = {"flag": False}',
        ):
            with self.subTest(target=target):
                code = DIRECT.split("flag =")[0] + "alias = cfg\n" + target
                self.source.write_text(code + '\nflag = alias["data"]["flag"]\n', encoding="utf-8")
                self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac2_for_iterable_read_before_replacement(self):
        code = DIRECT.split("flag =")[0] + (
            'for cfg["data"] in [{"flag": cfg["data"]["flag"]}]:\n'
            '    inside = cfg["data"]["flag"]\n'
            'after = cfg["data"]["flag"]\n'
        )
        self.source.write_text(code, encoding="utf-8")
        self.commit(self.app, "[#19] feat: read then replace")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["usage"]["line"], row["confidence"]), (4, "confirmed"))

    def test_f_pl_27_ac2_unrelated_objects_shadowing_and_dynamic_keys(self):
        self.source.write_text(NEGATIVE, encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")

    def test_f_pl_27_ac3_issue_queries_keep_repository_and_line_identity(self):
        lib = self.base / "lib"
        self.init(lib)
        (lib / "local.py").write_text(DIRECT, encoding="utf-8")
        lib_head = self.commit(lib, "[#12] feat: same number")
        self.config.write_text(CONFIG.replace('"app"]', '"app", "lib"]'), encoding="utf-8")
        docs_head = self.commit(self.docs, "[#21] docs: register lib")
        app_row, lib_row = self.run_cli("impact", "--key", "data.flag")["relations"]
        for name, row, sha in (("app", app_row, self.app_head), ("lib", lib_row, lib_head)):
            history = self.run_cli("history", "--issue", f"{name}#12")
            self.assertFalse(history["working_excluded"])
            self.assertEqual(history["relations"], [row])
            self.assertEqual(row["change_sha"], sha)
            self.assertEqual(row["declaration"]["head"], docs_head)
            self.assertEqual(row["issue"], dict(id=f"{name}#12", confidence="candidate"))

    def test_f_pl_27_ac4_works_from_current_files_and_labels_working_evidence(self):
        command = [sys.executable, str(TOOLS / "cli.py"), *self.command()]
        first = subprocess.check_output(command)
        self.assertEqual(first, subprocess.check_output(command))
        new = self.app / "moved.py"
        self.source.rename(new)
        new.write_text(DIRECT.replace('["flag"]', '["other"]'), encoding="utf-8")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["key"], row["usage"]["path"], row["confidence"]),
                         ("data.other", "moved.py", "provisional"))
        self.assertTrue(row["working"])
        self.assertIsNone(row["change_sha"])
        self.assertIsNone(row["issue"])
        new.write_text(CANDIDATE, encoding="utf-8")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["confidence"], row["working"], row["issue"]), ("candidate", True, None))
        self.config.write_text(CONFIG.replace("flag =", "renamed ="), encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "no_match")
        new.unlink()
        self.assertEqual(self.run_cli(expected=1)["reason"], "empty")

    def test_f_pl_27_ac4_history_reports_working_exclusions(self):
        self.config.write_text(CONFIG + "# edited\n", encoding="utf-8")
        result = self.run_cli("history", "--issue", "app#12", expected=1)
        self.assertEqual(result["reason"], "working_tree")
        self.assertTrue(result["working_excluded"])
        self.config.write_text(CONFIG, encoding="utf-8")
        (self.app / "new.py").write_text(DIRECT, encoding="utf-8")
        result = self.run_cli("history", "--issue", "app#12")
        self.assertTrue(result["working_excluded"])
        self.assertEqual([row["usage"]["path"] for row in result["relations"]], ["main.py"])

    def test_f_pl_27_ac5_history_stops_at_rename(self):
        private = self.app / "private"
        private.mkdir()
        self.source.rename(private / "ref.py")
        self.commit(self.app, "[#13] feat: move")
        (private / "ref.py").write_text(DIRECT_GET, encoding="utf-8")
        self.commit(self.app, "[#14] feat: internal")
        (private / "ref.py").rename(self.source)
        moved = self.commit(self.app, "[#15] feat: publish")
        self.assertEqual(self.run_cli("history", "--issue", "app#14", expected=1)["reason"],
                         "no_match")
        row, = self.run_cli()["relations"]
        self.assertEqual((row["change_sha"], row["issue"]["id"]), (moved, "app#15"))

    def test_f_pl_27_ac5_case_variants_of_protected_git_inputs(self):
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        for path in (".GITIGNORE", ".GITATTRIBUTES", ".MAILMAP"):
            with self.subTest(path=path):
                self.config.write_text(CONFIG.replace('"protected.py"', f'"{path.lower()}"'), encoding="utf-8")
                # Keep the declaration clean so tracked references invoke blame.
                self.commit(self.docs, "[#22] docs: protect metadata")
                marker = self.app / path
                for contents in ("", "probe.py\n"):
                    marker.write_text(contents, encoding="utf-8")
                    self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")
                marker.unlink()

    def test_f_pl_27_ac5_git_directory_is_explicit_with_path_separator(self):
        parent = self.base / "outer:case"
        self.init(parent)
        child = parent / "app"
        child.mkdir()
        (child / ".git").mkdir()
        real = subprocess.run

        def confined(command, **options):
            if options.get("cwd") == child:
                self.assertEqual(options["env"].get("GIT_DIR"), str(child / ".git"))
                self.assertEqual(options["env"].get("GIT_WORK_TREE"), str(child))
            return real(command, **options)

        with patch("local.subprocess.run", side_effect=confined):
            query = cli.Query(cli.parse_args(self.command("scan", "--repo", f"app={child}"))[1], Budget())
            with self.assertRaises(Unknown):
                query.prepare()

    def test_f_pl_27_ac5_ignored_directory_permission_and_tracked_file(self):
        build = self.app / "build"
        build.mkdir()
        (build / "ignored.py").write_text("!invalid", encoding="utf-8")
        rules = self.app / ".gitignore"
        rules.write_text("/build/\n", encoding="utf-8")
        try:
            build.chmod(0)
            self.assertEqual(len(self.run_cli()["relations"]), 1)
            rules.write_text("", encoding="utf-8")
            if not os.access(build, os.R_OK):
                self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")
        finally:
            build.chmod(0o700)
        rules.write_text("/build/\n", encoding="utf-8")
        (build / "tracked.py").write_text(DIRECT, encoding="utf-8")
        self.git(self.app, "add", "-f", "build/tracked.py")
        self.assertEqual({row["usage"]["path"] for row in self.run_cli()["relations"]},
                         {"main.py", "build/tracked.py"})

    def test_f_pl_27_ac5_protected_tracked_file_does_not_force_descent(self):
        build = self.app / "build"
        build.mkdir()
        (build / "protected.py").write_text("!invalid", encoding="utf-8")
        (self.app / ".gitignore").write_text("/build/\n", encoding="utf-8")
        self.git(self.app, "add", "-f", "build/protected.py")
        try:
            build.chmod(0)
            self.assertEqual(len(self.run_cli()["relations"]), 1)
        finally:
            build.chmod(0o700)

    def test_f_pl_27_ac5_ignore_policy_only_needed_for_untracked_python(self):
        self.config.write_text(CONFIG.replace('"protected.py"', '".git/info/exclude"'), encoding="utf-8")
        rules = self.app / ".git/info/exclude"
        rules.parent.mkdir(exist_ok=True)
        rules.write_text("", encoding="utf-8")
        scratch = self.app / "scratch"
        scratch.mkdir()
        self.assertEqual(len(self.run_cli()["relations"]), 1)
        (scratch / "memo.txt").write_text("note", encoding="utf-8")
        self.assertEqual(len(self.run_cli()["relations"]), 1)
        (scratch / "probe.py").write_text(DIRECT, encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_ignored_parent_precedes_protected_nested_rules(self):
        build = self.app / "build"
        inner = build / "inner"
        inner.mkdir(parents=True)
        rules = self.app / ".gitignore"
        rules.write_text("/build/\n", encoding="utf-8")
        (inner / "probe.py").write_text(DIRECT, encoding="utf-8")
        self.config.write_text(CONFIG.replace('"protected.py"', '"build/.gitignore"'), encoding="utf-8")
        self.assertEqual(len(self.run_cli()["relations"]), 1)
        (build / ".gitignore").write_text("", encoding="utf-8")
        self.assertEqual(len(self.run_cli()["relations"]), 1)
        rules.write_text("", encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_nested_gitfile_not_opened_by_enumeration(self):
        self.git(self.app, "worktree", "add", "-q", "--detach", "nested", "HEAD")
        self.config.write_text(CONFIG.replace('"protected.py"', '"nested/.git"'), encoding="utf-8")
        real = subprocess.run

        def restricted(command, **options):
            self.assertNotIn("--others", command)
            return real(command, **options)

        with patch("local.subprocess.run", side_effect=restricted):
            code, result = self.in_process()
        self.assertEqual(code, 0)
        self.assertEqual([row["usage"]["path"] for row in result["relations"]], ["main.py"])

    def test_f_pl_27_ac5_mailmap_blob_cannot_read_protected_object(self):
        self.git(self.app, "config", "mailmap.blob", "HEAD:private/aliases")
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_restricted_ignore_rules_are_not_consulted(self):
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        ignore = self.app / ".gitignore"
        ignore.write_text("probe.py\n", encoding="utf-8")
        row, = self.run_cli()["relations"]
        self.assertEqual(row["usage"]["path"], "main.py")
        self.config.write_text(CONFIG.replace('"protected.py"', '".gitignore"'), encoding="utf-8")
        for contents in ("", "probe.py\n"):
            ignore.write_text(contents, encoding="utf-8")
            self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_external_ignore_rules_cannot_select_sources(self):
        rules = self.app / "private" / "rules"
        rules.parent.mkdir()
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        self.git(self.app, "config", "core.excludesFile", str(rules))
        for contents in ("", "probe.py\n"):
            rules.write_text(contents, encoding="utf-8")
            self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")
        self.git(self.app, "config", "--unset", "core.excludesFile")
        self.assertEqual(len(self.run_cli()["relations"]), 2)

    def test_f_pl_27_ac5_ignore_info_exclude_is_guarded(self):
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        info = self.app / ".git/info/exclude"
        info.parent.mkdir(exist_ok=True)
        info.write_text("probe.py\n", encoding="utf-8")
        self.assertEqual(len(self.run_cli()["relations"]), 1)
        self.config.write_text(CONFIG.replace('"protected.py"', '".git/info/exclude"'),
                               encoding="utf-8")
        for contents in ("", "probe.py\n"):
            info.write_text(contents, encoding="utf-8")
            self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_packed_and_loose_refs_respect_protection(self):
        branch = self.git(self.app, "symbolic-ref", "HEAD").strip()
        for marker in (f".git/{branch}", ".git/packed-refs"):
            with self.subTest(marker=marker):
                if marker.endswith("packed-refs"):
                    self.git(self.app, "pack-refs", "--all", "--prune")
                    self.assertEqual(len(self.run_cli()["relations"]), 1)
                self.config.write_text(CONFIG.replace('"protected.py"', f'"{marker}"'), encoding="utf-8")
                self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")
                self.config.write_text(CONFIG, encoding="utf-8")

    def test_f_pl_27_ac5_config_include_blocked_before_repository_git(self):
        extra = self.base / "extra"
        extra.write_text("", encoding="utf-8")
        self.git(self.app, "config", "include.path", str(extra))
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")
        extra.write_text("[broken", encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")
        extra.write_text("", encoding="utf-8")
        self.git(self.app, "config", "--unset", "include.path")
        self.git(self.app, "config", "includeIf.gitdir:**.path", str(extra))
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_linked_config_and_alternate_objects(self):
        linked = self.base / "linked"
        self.git(self.app, "worktree", "add", "-q", "--detach", str(linked), "HEAD")
        self.assertEqual(self.run_cli("scan", "--repo", f"app={linked}", expected=1)["reason"], "unavailable")
        extra = self.base / "extra"
        extra.write_text("", encoding="utf-8")
        self.git(self.app, "config", "include.path", str(extra))
        self.assertEqual(self.run_cli("scan", "--repo", f"app={linked}", expected=1)["reason"], "unavailable")
        self.git(self.app, "config", "--unset", "include.path")
        pointer = self.app / ".git/objects/info/alternates"
        pointer.write_text(str(self.docs / ".git/objects") + "\n", encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_standalone_git_dir_cannot_redirect_metadata(self):
        for name in ("CommonDir", "commondir"):
            with self.subTest(name=name):
                redirect = self.app / ".git" / name
                redirect.write_text(str(self.docs / ".git") + "\n", encoding="utf-8")
                self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")
                redirect.unlink()

    def test_f_pl_27_ac5_protected_git_marker_stops_before_git(self):
        linked = self.base / "linked"
        self.git(self.app, "worktree", "add", "-q", "--detach", str(linked), "HEAD")
        for marker in (".git", ".git/config", ".git/HEAD"):
            with self.subTest(marker=marker):
                self.config.write_text(CONFIG.replace('"protected.py"', f'"{marker}"'),
                                       encoding="utf-8")
                with patch("local.subprocess.run", side_effect=AssertionError("unexpected Git")):
                    code, result = self.in_process()
                self.assertEqual((code, result["reason"], result["relations"]), (1, "unavailable", []))
                result = self.run_cli("scan", "--repo", f"app={linked}", expected=1)
                self.assertEqual(result["reason"], "unavailable")
                self.assertNotIn(marker, json.dumps(result))

    def test_f_pl_27_ac6_duplicate_physical_directory_rejected(self):
        alias = self.base / "APP"
        self.config.write_text(CONFIG.replace('"docs", "app"', '"app", "APP"'), encoding="utf-8")
        if alias.exists() and alias.samefile(self.app):
            self.run_cli("scan", expected=2)
        else:
            self.init(alias)
            (alias / "other.py").write_text(DIRECT, encoding="utf-8")
            self.commit(alias, "[#21] feat: distinct root")
            self.assertEqual({row["usage"]["repo"] for row in self.run_cli()["relations"]},
                             {"app", "APP"})
        original = os.fstat

        def same_directory(fd):
            metadata = original(fd)
            if metadata.st_ino == self.docs.stat().st_ino:
                return self.app.stat()
            return metadata

        with patch("local.os.fstat", side_effect=same_directory):
            with self.assertRaises(cli.MappingError):
                cli.Query(cli.parse_args(self.command())[1], Budget()).prepare()

    def test_f_pl_27_ac5_info_exclude_missing_is_optional_even_when_protected(self):
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        info = self.app / ".git/info/exclude"
        info.unlink(missing_ok=True)
        self.config.write_text(CONFIG.replace('"protected.py"', '".git/info/exclude"'),
                               encoding="utf-8")
        self.assertEqual(len(self.run_cli()["relations"]), 2)
        info.parent.mkdir(exist_ok=True)
        info.symlink_to(self.base / "missing")
        self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac5_info_exclude_rejects_unregistered_common_directory(self):
        linked = self.base / "linked"
        self.git(self.app, "worktree", "add", "-q", "--detach", str(linked), "HEAD")
        mapping = f"app={linked}"
        row, = self.run_cli("scan", "--repo", f"app={self.app}")["relations"]
        self.assertEqual(row["usage"]["path"], "main.py")
        # Even with tracked files only, Git would read the common config.
        self.assertEqual(self.run_cli("scan", "--repo", mapping, expected=1)["reason"], "unavailable")
        (linked / "probe.py").write_text(DIRECT, encoding="utf-8")
        info = self.app / ".git/info/exclude"
        info.parent.mkdir(exist_ok=True)
        for contents in ("", "probe.py\n"):
            info.write_text(contents, encoding="utf-8")
            result = self.run_cli("scan", "--repo", mapping, expected=1)
            self.assertEqual((result["reason"], result["repo"]), ("unavailable", "app"))
            self.assertNotIn(str(self.base), json.dumps(result))

    def test_f_pl_27_ac5_ignore_allowed_custom_file_and_precedence(self):
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        rules = self.app / "rules.ignore"
        for value in (str(rules), "rules.ignore"):
            self.git(self.app, "config", "core.excludesFile", value)
            rules.write_text("", encoding="utf-8")
            self.assertEqual(len(self.run_cli()["relations"]), 2)
            rules.write_text("probe.py\n", encoding="utf-8")
            self.assertEqual(len(self.run_cli()["relations"]), 1)
            negate = self.app / ".gitignore"
            negate.write_text("!probe.py\n", encoding="utf-8")
            self.assertEqual(len(self.run_cli()["relations"]), 2)
            negate.unlink()

    def test_f_pl_27_ac5_ignore_outside_or_linked_rules_are_unavailable(self):
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        outside = self.base / "rules"
        outside.write_text("probe.py\n", encoding="utf-8")
        (self.app / "linked").symlink_to(outside)
        for value in (str(outside), "../rules", "linked"):
            self.git(self.app, "config", "core.excludesFile", value)
            result = self.run_cli(expected=1)
            self.assertEqual(result["reason"], "unavailable")
            self.assertNotIn(value, json.dumps(result))

    def test_f_pl_27_ac6_ignore_read_failure_discards_tracked_matches(self):
        (self.app / "probe.py").write_text(DIRECT, encoding="utf-8")
        ignore = self.app / ".gitignore"
        ignore.write_text("probe.py\n", encoding="utf-8")
        self.assertEqual(len(self.run_cli()["relations"]), 1)
        try:
            ignore.chmod(0)
            if not os.access(ignore, os.R_OK):
                result = self.run_cli(expected=1)
                self.assertEqual((result["stage"], result["reason"]), ("source", "unavailable"))
                self.assertNotIn(".gitignore", json.dumps(result))
        finally:
            ignore.chmod(0o600)
        for code in (0, 1):
            warning = subprocess.CompletedProcess([], code, b"", b"warning: denied")
            with patch("subprocess.run", return_value=warning), self.assertRaises(Unknown):
                Repository("app", self.app, Budget()).git("check-ignore", "--stdin", allow_one=True)

    def test_f_pl_27_ac5_protected_git_metadata_prevents_blame(self):
        for name in (".mailmap", ".gitattributes"):
            (self.app / name).write_text("SYNTHETIC_SENTINEL", encoding="utf-8")
            self.config.write_text(CONFIG.replace('"protected.py"', f'"{name}"'), encoding="utf-8")
            self.commit(self.docs, "[#21] docs: protected metadata")
            self.assertEqual(self.run_cli(expected=1)["reason"], "unavailable")

    def test_f_pl_27_ac6_toml_conversion_error(self):
        if sys.get_int_max_str_digits() == 0:
            self.skipTest("integer conversion limit disabled")
        self.config.write_text(CONFIG + "extra = " + "1" * (sys.get_int_max_str_digits() + 1),
                               encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "parse_error")

    def test_f_pl_27_ac5_uses_explicit_config_and_excludes_protected_links_nested_repos(self):
        alternate = self.docs / "alternate.toml"
        alternate.write_text(CONFIG.replace("flag =", "alternate ="), encoding="utf-8")
        self.git(self.app, "config", "project.config", str(alternate))
        private = self.app / "private"
        private.mkdir()
        hidden = private / "hidden.py"
        hidden.write_text("SYNTHETIC_SENTINEL invalid syntax", encoding="utf-8")
        (self.app / "protected.py").write_text(hidden.read_text(), encoding="utf-8")
        (self.app / "alias.py").symlink_to(hidden)
        (self.app / "directory").symlink_to(private, target_is_directory=True)
        nested = self.app / "nested"
        self.init(nested)
        (nested / "nested.py").write_text(hidden.read_text(), encoding="utf-8")
        self.commit(nested, "[#12] feat: nested")
        self.git(self.app, "add", "-f", "private/hidden.py", "protected.py", "alias.py", "nested")
        self.git(self.app, "commit", "-qm", "[#13] feat: boundary probes")
        row, = self.run_cli()["relations"]
        self.assertEqual(row["usage"]["path"], "main.py")
        self.assertEqual(row["key"], "data.flag")
        self.assertNotIn("SYNTHETIC_SENTINEL", json.dumps(row))
        self.config.write_text(CONFIG.replace('"docs", "app"', '"docs"'), encoding="utf-8")
        self.assertEqual(self.run_cli(expected=1)["reason"], "empty")

    def test_f_pl_27_ac5_repository_content_stays_identical(self):
        def snapshot():
            return {p.relative_to(self.base): hashlib.sha256(p.read_bytes()).digest()
                    for p in self.base.rglob("*") if p.is_file()}

        before = snapshot()
        self.run_cli()
        self.run_cli("history", "--issue", "app#99", expected=1)
        self.assertEqual(snapshot(), before)
        (self.app / ".git" / "control").write_text("probe", encoding="utf-8")
        self.assertNotEqual(snapshot(), before)

    def test_f_pl_27_ac5_audits_socket_process_writes_and_git_locks(self):
        result = subprocess.run(
            [sys.executable, "-B", "-c", AUDIT, str(TOOLS), str(self.config),
             str(self.docs / "absent.toml")], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        audit = json.loads(result.stdout)
        self.assertEqual(audit["controls"], dict(socket=1, process=1, locks=1, git=0, writes=2))
        self.assertEqual(audit["sinks"], 0)
        self.assertEqual(audit["codes"], [0, 1, 1])
        self.assertEqual(audit["results"][1]["reason"], "unavailable")
        self.assertEqual(audit["results"][2]["reason"], "no_match")
        self.assertGreater(audit["counts"]["git"], 0)
        self.assertEqual({**audit["counts"], "git": 0},
                         dict(socket=0, process=0, locks=0, git=0, writes=0))
        self.evidence(f"AC5 controls={audit['controls']} scan_and_failure={audit['counts']} "
              f"null_pipe_false_positives={audit['sinks']}")

    def test_f_pl_27_ac5_monitor_and_text_conversion_controls(self):
        commands = self.base / "bin"
        commands.mkdir()
        monitor = commands / "monitor"
        convert = commands / "convert"
        monitor.write_text('#!/bin/sh\necho probe >> "$0.log"\nexit 1\n', encoding="utf-8")
        convert.write_text('#!/bin/sh\necho probe >> "$0.log"\ncat "$1"\n', encoding="utf-8")
        monitor.chmod(0o755)
        convert.chmod(0o755)
        (self.app / ".git/info/attributes").write_text("*.py diff=probe\n", encoding="utf-8")
        self.git(self.app, "config", "core.fsmonitor", str(monitor))
        self.git(self.app, "config", "diff.probe.textconv", str(convert))
        self.git(self.app, "status", "--porcelain")
        self.git(self.app, "blame", "--line-porcelain", "HEAD", "--", "main.py")
        logs = [item.with_suffix(".log") for item in (monitor, convert)]
        before = [len(item.read_text().splitlines()) for item in logs]
        self.assertTrue(all(count > 0 for count in before))
        self.run_cli()
        self.source.write_text("def broken(", encoding="utf-8")
        self.run_cli(expected=1)
        after = [len(item.read_text().splitlines()) for item in logs]
        self.assertEqual(after, before)
        self.evidence(f"AC5 monitor_control={before[0]} textconv_control={before[1]} "
              "monitor_query=0 textconv_query=0")

    def test_f_pl_27_ac5_invalid_policies(self):
        for policy in ("", 'protected_globs = "bad"', 'protected_globs = ["private", 1]'):
            self.config.write_text(CONFIG.replace('protected_globs = ["private/*", "protected.py"]',
                                                  policy), encoding="utf-8")
            self.assertEqual(self.run_cli(expected=1)["reason"], "invalid_policy")

    def test_f_pl_27_ac6_failure_recovery_empty_and_missing_head(self):
        self.source.write_text("def broken(", encoding="utf-8")
        data = self.run_cli(expected=1)
        self.assertEqual({key: data[key] for key in ("reason", "repo", "path", "line")},
                         dict(reason="parse_error", repo="app", path="main.py", line=1))
        self.source.write_text(DIRECT, encoding="utf-8")
        self.run_cli()
        unborn = self.base / "unborn"
        self.init(unborn)
        self.assertEqual(self.run_cli("scan", "--repo", f"app={unborn}", expected=1)["reason"],
                         "no_head")
        self.source.unlink()
        self.assertEqual(self.run_cli(expected=1)["reason"], "empty")
        self.assertEqual(self.run_cli("scan", "--repo", f"app={self.base / 'missing'}", expected=1)
                         ["reason"], "unavailable")

    def test_f_pl_27_ac6_bad_command_and_four_mapping_errors(self):
        self.run_cli("invalid", expected=2)
        for mappings in ((f"app={self.app}", f"app={self.app}"), (f"other={self.app}",),
                         (f"app={self.docs}",), (f"app={self.app / 'sub'}",)):
            (self.app / "sub").mkdir(exist_ok=True)
            flags = [flag for mapping in mappings for flag in ("--repo", mapping)]
            self.run_cli("scan", *flags, expected=2)

    def test_f_pl_27_ac6_permission_failures_emit_only_the_allowed_stage_and_name(self):
        real_open = os.open
        for filename, stage, repo in (("main.py", "source", "app"),
                                      ("project.toml", "input", None)):
            def denied(path, *args, **kwargs):
                if path == filename:
                    raise PermissionError("SYNTHETIC_SENTINEL")
                return real_open(path, *args, **kwargs)

            with patch("local.os.open", side_effect=denied):
                code, data = self.in_process()
            self.assertEqual((code, data["status"], data["reason"], data["stage"], data.get("repo")),
                             (1, "unknown", "unavailable", stage, repo))
            self.assertEqual(data["relations"], [])
            self.assertNotIn("SYNTHETIC_SENTINEL", json.dumps(data))
            self.assertNotIn("path", data)
            self.assertNotIn(filename, json.dumps(data))
            self.evidence(f"AC6 unavailable stage={stage} repo={repo} path=omitted")

    def test_f_pl_27_ac9_exact_file_and_byte_boundaries(self):
        budget = Budget()
        for _ in range(2_000):
            budget.add_file()
        with self.assertRaises(Unknown) as error:
            budget.add_file()
        self.assertEqual(error.exception.details, {"limit": "files"})
        sample = self.base / "size"
        with sample.open("wb") as file:
            file.truncate(5 * 1024**2)
        for _ in range(12):
            with sample.open("rb") as file:
                self.assertEqual(len(budget.read(file)[0]), 5 * 1024**2)
        with sample.open("wb") as file:
            file.truncate(4 * 1024**2)
        with sample.open("rb") as file:
            budget.read(file)
        self.assertEqual(budget.used, 64 * 1024**2)
        with sample.open("rb") as file, self.assertRaises(Unknown) as error:
            budget.read(file)
        self.assertEqual(error.exception.details, {"limit": "total_bytes"})

    def test_f_pl_27_ac9_errors_discard_partial_results_for_all_limits(self):
        (self.app / "z.py").write_text("# larger than main\n" * 30, encoding="utf-8")
        tests = {
            "files": Budget(max_files=1),
            "single_bytes": Budget(single_bytes=256),
            "total_bytes": Budget(total_bytes=400),
        }
        for limit, budget in tests.items():
            with self.subTest(limit=limit):
                code, result = self.in_process(budget)
                self.assertEqual((code, result["status"], result["reason"], result["limit"]),
                                 (1, "unknown", "limit", limit))
                self.assertEqual(result["relations"], [])
        clock = [0]
        budget = Budget(clock=lambda: clock[0])
        clock[0] = 59.999
        self.assertGreater(budget.remaining(), 0)
        clock[0] = 60
        code, result = self.in_process(budget)
        self.assertEqual((code, result["limit"], result["relations"]), (1, "time", []))
        clock[0] = 55
        with patch("local.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 5)) as run:
            with self.assertRaises(Unknown) as error:
                Repository("app", self.app, budget).git("ls-files")
        self.assertEqual((run.call_args.kwargs["timeout"], error.exception.details),
                         (5, {"limit": "time"}))
        self.evidence("AC9 limits=files,single_bytes,total_bytes,time partial_relations=0 "
              "exact=2000,5MiB,64MiB time_cutoff=60s git_remaining=5s")
