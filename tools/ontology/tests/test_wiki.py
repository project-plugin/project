"""Run with uv run --with pyyaml --with jsonschema python -m unittest discover -s tools/ontology/tests."""
import json
import os
from contextlib import chdir
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wiki


class WikiTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.repo = root / "app"
        self.repo.mkdir()
        self.cfg = root / "docs/project.toml"
        self.cfg.parent.mkdir()
        self.cfg.write_text('[workspace]\nrepos=["app"]\n[git]\nhost="example.test"\ngroup="demo"\n'
                            '[data]\nprotected_globs=["secret/*"]\n', encoding="utf8")
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.test")
        self.git("config", "user.name", "fixture")
        self.git("config", "commit.gpgsign", "false")
        self.file = self.repo / "two words.py"
        self.file.write_text("old\nkeep\n", encoding="utf8")
        self.save()
        self.file.write_text("new\nkeep\nthird\n", encoding="utf8")
        self.sha = self.save()
        self.folder = root / "notes"
        self.folder.mkdir()
        self.page = self.folder / "note.md"

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

    def save(self):
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def sample(self, line=1):
        return wiki.evidence(self.cfg, "app", self.sha[:9], self.file.name, line)

    def write(self, obj, body):
        fields = dict(id="change-a", title="정책 변경", updated="2026-12-20", security="internal",
                      type="change", issue=12, verification="source", **obj)
        self.page.write_text("---\n"+json.dumps(fields)+"\n---\n"+body, encoding="utf8")
        return list(wiki.notes(self.folder))[0]

    def test_modified_and_added(self):
        fields, links = self.sample()
        self.assertIn("two%20words.py#L1", links[1])
        self.assertIn(self.git("rev-parse", "HEAD^"), links[1])
        self.assertNotIn("#L", self.sample(3)[1][1])
        self.assertEqual(fields["commit"], self.sha)

    def test_unchanged_and_wrong_paths(self):
        with self.assertRaises(ValueError):
            self.sample(2)
        for name, path in [("other","x.py"),("app","secret/any.py"),("app","../other/b.py"),("app","x.csv")]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                wiki.evidence(self.cfg, name, self.sha, path, 1)

    def test_historical_and_new_files(self):
        self.file = self.repo / "fresh.py"
        self.file.write_text("new\n")
        before = self.sha
        self.sha = self.save()
        self.assertEqual(len(self.sample()[1]), 2)
        self.assertIn(before, wiki.evidence(self.cfg, "app", before, "two words.py", 1)[1][-1])

    def test_lint_and_find(self):
        fields, links = self.sample()
        row = self.write(fields, "\n".join(links))
        wiki.check(*row, self.cfg)
        self.assertEqual(wiki.search([row], "app#12"), 0)
        self.assertEqual(wiki.search([row], "app#1"), 1)
        self.assertEqual(wiki.search([row], "other#12"), 1)
        self.assertEqual(wiki.search([row], self.sha[:8]), 0)

    def test_change_identity_is_independent_of_note_id(self):
        fields, links = self.sample()
        self.write(fields, "\n".join(links))
        other = self.folder / "other.md"
        text = self.page.read_text(encoding="utf8").replace("change-a", "change-b")
        other.write_text(text, encoding="utf8")
        with self.assertRaisesRegex(ValueError, "변경 위치 중복"):
            list(wiki.notes(self.folder))
        other.write_text(text.replace('"line": 1', '"line": 3'), encoding="utf8")
        self.assertEqual(len(list(wiki.notes(self.folder))), 2)

    def test_missing_link_and_wrong_parent(self):
        fields, links = self.sample()
        for extra in ["", "[a](gone.md)", "[a](../gone%20(topic).md)"]:
            row = self.write(fields, "\n".join(links) + extra)
            if not extra:
                row[1]["parent"] = "0"*40
            with self.assertRaises(ValueError):
                wiki.check(*row, self.cfg)

    def test_protected_ancestors_and_error_location(self):
        cfg = {"workspace": {"repos": ["app"]}, "data": {"protected_globs": [".*", "secret"]}}
        wiki.validate_path(cfg, "app", "src/a.py")
        with self.assertRaises(ValueError):
            wiki.validate_path(cfg, "app", "secret/a.py")
        fields, links = self.sample()
        row = self.write(dict(fields, line=2), "\n".join(links))
        with self.assertRaisesRegex(ValueError, "note.md"):
            wiki.check(*row, self.cfg)

    def test_relative_folder_and_custom_date(self):
        fields, links = self.sample()
        (self.folder.parent / "index.md").write_text("index", encoding="utf8")
        self.write(fields, "\n".join(links) + "\n[index](../index.md)")
        text = self.page.read_text(encoding="utf8")
        # 실제 사용자가 입력한 따옴표 없는 날짜를 시험한다.
        self.page.write_text(text.replace('{"id"', '{created: 2026-12-01, "id"'), encoding="utf8")
        with chdir(self.folder.parent):
            row = next(wiki.notes(Path("notes")))
            self.assertEqual(row[1]["created"], "2026-12-01")
            wiki.check(*row, self.cfg)
            self.assertFalse(wiki.valid_link(row[0], "../missing.md"))

    def test_invalid_properties(self):
        for header in ["id: one\nid: two", "status: -", "type: feature", "title: [broken"]:
            self.page.write_text("---\n"+header+"\n---\n",encoding="utf8")
            with self.assertRaises(ValueError):
                list(wiki.notes(self.folder))

    def starter(self, *args, code=0):
        command = [sys.executable, str(wiki.HERE / "starter.py"), "--config", str(self.cfg), *args]
        result = subprocess.run(command, capture_output=True, encoding="utf8",
                                env={**os.environ, "PYTHONUTF8": "1"})
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def configure(self):
        cfg = self.cfg.read_text(encoding="utf8").replace('["app"]', '["docs", "app"]')
        self.cfg.write_text(cfg.replace("[git]", '[git]\nledger_repo="docs"'), encoding="utf8")
        return self.cfg.parent / "wiki", self.cfg.parent / ".obsidian/graph.json"

    def test_standard_vault_preview_apply_and_preserve(self):
        folder, graph = self.configure()
        self.assertIn("업무 지도", self.starter())
        self.assertFalse(folder.exists())
        self.assertFalse(graph.parent.exists())
        self.starter("--apply")
        rows = list(wiki.notes(folder))
        self.assertEqual(len(rows), 5)
        for row in rows:
            wiki.check(*row, self.cfg)
        header = {obj["id"]: obj for _, obj, _ in rows}
        self.assertEqual(header["approval"]["status"], "proposed")
        self.assertTrue(all("issue" not in obj and "commit" not in obj for _, obj, _ in rows))
        groups = json.loads(graph.read_text(encoding="utf8"))["colorGroups"]
        self.assertEqual(len({g["color"]["rgb"] for g in groups}), 5)
        self.assertEqual({g["query"] for g in groups},
                         {"tag:#change", "tag:#decision", "tag:#qa", "tag:#feature", 'path:"issues/"'})
        first = folder / "업무 지도.md"
        first.write_text("기존 작업", encoding="utf8")
        self.assertIn("보존", self.starter("--apply"))
        self.assertEqual(first.read_text(encoding="utf8"), "기존 작업")

    def test_existing_graph_is_independent(self):
        folder, graph = self.configure()
        graph.parent.mkdir()
        graph.write_bytes(b'{"search":"personal"}')
        self.starter("--apply")
        self.assertEqual(graph.read_bytes(), b'{"search":"personal"}')
        self.assertEqual(len(list(wiki.notes(folder))), 5)

    def test_existing_vault_is_not_migrated(self):
        folder, graph = self.configure()
        folder.mkdir()
        (folder / "legacy.md").touch()
        self.starter("--apply")
        self.assertEqual([p.name for p in folder.iterdir()], ["legacy.md"])
        self.assertFalse(graph.exists())

    def test_unregistered_and_protected_vaults(self):
        self.starter("--apply", code=2)
        folder, graph = self.configure()
        self.cfg.write_text(self.cfg.read_text(encoding="utf8").replace("secret/*", "wiki/*"), encoding="utf8")
        self.starter("--apply", code=2)
        self.assertFalse(folder.exists())
        self.assertFalse(graph.exists())

    def test_protected_graph_prevents_partial_setup(self):
        folder, graph = self.configure()
        cfg = self.cfg.read_text(encoding="utf8").replace("secret/*", ".obsidian/*")
        self.cfg.write_text(cfg, encoding="utf8")
        self.starter("--apply", code=2)
        self.assertFalse(folder.exists())
        self.assertFalse(graph.parent.exists())

    def test_registered_app_is_not_the_document_repo(self):
        folder, graph = self.configure()
        text = self.cfg.read_text(encoding="utf8")
        for value in ('ledger_repo="app"', ''):
            self.cfg.write_text(text.replace('ledger_repo="docs"', value), encoding="utf8")
            self.starter("--apply", code=2)
            self.assertFalse(folder.exists())
            self.assertFalse(graph.exists())

    def test_graph_directory_redirect(self):
        folder, graph = self.configure()
        try:
            graph.parent.symlink_to(self.folder, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        self.starter("--apply", code=2)
        self.assertFalse(folder.exists())
        self.assertFalse((self.folder / "graph.json").exists())

    def test_change_draft_is_searchable_and_does_not_claim_approval(self):
        fields, links = self.sample()
        draft = wiki.change_draft("변경 이유", fields, links)
        self.page.write_text(draft, encoding="utf8")
        row = next(wiki.notes(self.folder))
        wiki.check(*row, self.cfg)
        self.assertEqual(row[1]["verification"], "source")
        self.assertNotIn("status", row[1])
        self.assertNotIn("issue", row[1])
        self.assertIn(row[1]["id"], wiki.change_draft("제목 수정", fields, links))
        self.assertNotIn(row[1]["id"], wiki.change_draft("다른 행", *self.sample(3)))
        with self.assertRaises(ValueError):
            wiki.change_draft("제목\n---", fields, links)
