"""F-PL-24 acceptance tests using temporary repositories and a PATH-local glab."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import unittest
import unicodedata
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cli import make_cli  # noqa: E402

PLUGIN = Path(__file__).resolve().parents[2]
GROUP = "zzg1/zzg2/zzg3"
HOST = "zz.example"
TARGET = f"{HOST}/{GROUP}"
LABELS = ["feature", "bugfix", "hotfix", "docs", "chore"]
MISSING = LABELS[1:]
ENDPOINT = "groups/zzg1%2Fzzg2%2Fzzg3/labels"
ACCOUNT = "ZZACCT"
MARKER = "ZZMARK7Q"
ANSWERS = f"""
docs = "docs"
assignee = "{ACCOUNT}"
[project]
name = "zzproject"
title = "ZZ Project"
[workspace]
repos = ["docs", "repo-a", "repo-b"]
[git]
host = "{HOST}"
group = "{GROUP}"
ledger_repo = "doc"
"""
EXPECTED_FILES = {
    "docs/project.toml", "docs/CLAUDE.md", "docs/AGENTS.md", "docs/SITEMAP.md",
    "docs/operations/git-workflow.md", "repo-a/CLAUDE.md", "repo-a/AGENTS.md",
    "repo-b/CLAUDE.md", "repo-b/AGENTS.md",
    # #69: the work-method copy that every CLAUDE.md imports instead of a plugin path.
    "docs/work-method/AGENTS.md", "docs/work-method/git-workflow.md",
    "~/.config/project/user.toml", "~/.config/project/models.toml",
    # ADR-021: no issue or MR forms in the repositories; the master writes bodies from the plugin forms.
}
FAKE_GLAB = r'''
import json
import os
import sys
from pathlib import Path

args = sys.argv[1:]
with Path(os.environ["ZZ_GLAB_LOG"]).open("a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
options = json.loads(os.environ["ZZ_GLAB_OPTIONS"])
if any(name in os.environ for name in ("GITLAB_TOKEN", "GITLAB_ACCESS_TOKEN", "OAUTH_TOKEN")):
    sys.exit(97)
endpoint = args[-1]
if args[:2] == ["auth", "status"]:
    if options.get("no_auth"):
        print(f"  X {endpoint} has not been authenticated with glab; run `glab auth login --hostname {endpoint}` to\n  authenticate.", file=sys.stderr)
        sys.exit(1)
    sys.exit(0)
if args[:1] != ["api"]:
    sys.exit(97)
if "-X" in args:
    label = next(arg.split("=", 1)[1] for arg in args if arg.startswith("name="))
    print(json.dumps({"name": label}))
    sys.exit(int(label == options.get("post_error")))
if endpoint == "user":
    print(json.dumps({"username": options.get("account", "zzbot"), "id": 42}))
elif endpoint.startswith("projects/"):
    if options.get("project_404"):
        sys.exit(1)
    print('{"default_branch":"dev","path":"doc"}')
elif "/labels?search=" in endpoint:
    name = endpoint.split("=", 1)[1]
    if name == options.get("label_error"):
        sys.exit(1)
    present = options.get("present", ["feature", "bugfix", "hotfix", "docs", "chore"])
    rows = [{"name": name + "-zz", "color": "#1f75cb", "is_project_label": None}]
    if name in present:
        rows.append({"name": name, "color": "#1f75cb", "is_project_label": None})
    print(json.dumps(rows))
elif endpoint.startswith("groups/"):
    code = options.get("group_error")
    if code:
        message = "404 Group Not Found" if code == 404 else "403 Forbidden"
        print(json.dumps({"message": message}))
        print(f"glab: {message} (HTTP {code})", file=sys.stderr)
        sys.exit(1)
    print('{"id":42}')
else:
    sys.exit(97)
'''
INSTALL_TRACE = r'''
import json
import os
import sys
from pathlib import Path

if Path(sys.argv[0]).name == "install.py":
    with Path(os.environ["ZZ_INSTALL_LOG"]).open("a", encoding="utf-8") as log:
        log.write(json.dumps(sys.argv[1:]) + "\n")
    if os.environ.get("ZZ_INSTALL_FAIL"):
        os._exit(1)
'''


def write_call(args: list[str]) -> bool:
    methods = [arg.split("=", 1)[1] for arg in args if arg.startswith("--method=")]
    methods.extend(args[i + 1] for i, arg in enumerate(args[:-1]) if arg in ("-X", "--method"))
    fields = {"-f", "-F", "--field", "--raw-field", "--input"}
    return any(method.upper() != "GET" for method in methods) or any(arg.split("=", 1)[0] in fields for arg in args)


class InitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.ws = self.root / "workspace"
        self.ws.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        self.personal = self.home / ".config/project"
        # #69: the Plugin clone lives outside the workspace; init finds it from its own location.
        self.plugin = self.root / "plugin-clone"
        self.plugin.symlink_to(PLUGIN, target_is_directory=True)
        self.docs = self.ws / "docs"
        self.config = self.docs / "project.toml"
        self.answers = self.root / "answers.toml"
        self.answers.write_text(ANSWERS, encoding="utf-8")
        self.install_log = self.root / "install.jsonl"
        self.glab_log = self.root / "glab.jsonl"
        self.calls = 0
        self.bin = self.root / "bin"
        self.bin.mkdir()
        source = self.root / "fake_glab_source.py"
        source.write_text(FAKE_GLAB, encoding="utf-8")
        make_cli(self.bin, "glab", source)  # Windows에서도 실제 glab이 아니라 대역이 불리게 실행 파일로 만든다
        (self.bin / "sitecustomize.py").write_text(INSTALL_TRACE, encoding="utf-8")
        self.env = {
            **os.environ,
            "HOME": str(self.home),
            "USERPROFILE": str(self.home),  # Windows의 Path.home()은 USERPROFILE을 본다
            "APPDATA": str(self.home / "AppData"),
            "GLAB_CONFIG_DIR": str(self.home / "glab"),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
            "PYTHONPATH": str(self.bin),
            "PYTHONDONTWRITEBYTECODE": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
            "ZZ_GLAB_LOG": str(self.glab_log),
            "GITLAB_TOKEN": "zz-test-token",
            "GITLAB_ACCESS_TOKEN": "zz-test-access-token",
            "OAUTH_TOKEN": "zz-test-oauth-token",
            "ZZ_INSTALL_LOG": str(self.install_log),
        }
        for name in ("docs", "repo-a", "repo-b"):
            repo = self.ws / name
            repo.mkdir()
            self.git(repo, "init", "-q")
        self.git(self.docs, "remote", "add", "origin", f"https://{TARGET}/doc.git")
        self.git(self.ws / "repo-a", "commit", "-q", "--allow-empty", "-m", "zz initial")
        ci = self.ws / "repo-b/.gitlab-ci.yml"
        ci.write_text("include: ci/mr-body.yml\n", encoding="utf-8")
        self.git(ci.parent, "add", ".gitlab-ci.yml")
        self.git(ci.parent, "commit", "-q", "-m", "zz initial")

    def git(self, repo: Path, *args: str, check=True):
        return subprocess.run(
            ["git", "-c", "user.name=ZZ Tester", "-c", "user.email=zz@zz.example",
             "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=dev", "-C", str(repo), *args],
            env=self.env, capture_output=True, text=True, check=check,
        )

    def invoke(self, *args, options=None, expected=0, path=None, tool=None, install_fail=False):
        self.calls += 1
        self.report = path if path is not None else self.root / f"result-{self.calls}.txt"
        self.install_log.unlink(missing_ok=True)
        self.glab_log.unlink(missing_ok=True)
        result = subprocess.run(
            [sys.executable, str(tool or self.plugin / "tools/init/init.py"),
             "--workspace", str(self.ws), "--answers", str(self.answers), "--report", str(self.report), *args],
            env={**self.env, "ZZ_GLAB_OPTIONS": json.dumps(options or {}), "ZZ_INSTALL_FAIL": "1" if install_fail else ""},
            capture_output=True, text=True, check=False, timeout=30,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        if expected != 2:
            self.assertEqual(self.report.read_text(encoding="utf-8"), result.stdout)
        return result

    def approvals(self, output):
        # F-PL-26 3.3: one approval value, taken from the first run's plan.
        value, = re.findall(r"(?m)^승인 값: ([0-9a-f]{12})$", output)
        return ["--approve", value]

    def bare_origin(self, repo):
        bare = self.root / f"{repo.name}-origin-{self.calls}.git"
        subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True, capture_output=True)
        self.git(repo, "config", f"url.{bare.as_posix()}.insteadOf", f"https://{TARGET}/doc.git")
        self.git(repo, "config", "user.name", "ZZ Tester")
        self.git(repo, "config", "user.email", "zz@zz.example")

    def write_config(self, *, host=HOST, group=GROUP, sitemap=None, repos='["docs", "repo-a", "repo-b"]'):
        sitemap_section = "" if sitemap is None else f'\n[docs]\nsitemap = "{sitemap}"\n'
        host_line = "" if host is None else f'host = "{host}"'
        self.config.write_text(
            f'[project]\nname = "zzproject"\n[workspace]\nrepos = {repos}\n[git]\n'
            f'{host_line}\ngroup = "{group}"\nledger_repo = "doc"\n{sitemap_section}',
            encoding="utf-8",
        )

    def logged(self, path):
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def writes(self):
        return [args for args in self.logged(self.glab_log) if write_call(args)]

    def label_reads(self):
        return [args[-1] for args in self.logged(self.glab_log) if "/labels?search=" in args[-1]]

    def read(self, path):
        return (self.ws / path).read_text(encoding="utf-8")

    def digest(self, name):
        path = self.home / name[2:] if name.startswith("~/") else self.ws / name
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def check_start_failure(self, expected_message, *args, **kwargs):
        before = sorted(self.ws.rglob("*"))
        result = self.invoke(*args, expected=2, **kwargs)
        self.assertIn(expected_message, result.stdout)
        self.assertNotIn("만듦 ", result.stdout)
        self.assertEqual(self.logged(self.install_log), [])
        self.assertEqual(self.logged(self.glab_log), [])
        self.assertEqual(sorted(self.ws.rglob("*")), before)

    def test_f_pl_24_ac1_new_workspace(self):
        state = self.git(self.plugin, "status", "--porcelain").stdout
        result = self.invoke()
        made = self.file_rows(result.stdout, "만듦")
        self.assertCountEqual(made, EXPECTED_FILES)
        self.assertEqual(self.git(self.plugin, "status", "--porcelain").stdout, state)

    def test_f_pl_24_ac1_non_ascii_workspace_path(self):
        nfc_workspace = self.root / "zz한글ws"
        nfd_workspace = self.ws.rename(self.root / unicodedata.normalize("NFD", nfc_workspace.name))
        # Git can return the on-disk NFD spelling when invoked with the NFC path.
        self.ws = nfc_workspace if nfc_workspace.is_dir() else nfd_workspace.rename(nfc_workspace)
        result = self.invoke()
        self.assertNotIn("문서 저장소가 git 아님", result.stdout + result.stderr)
        self.assertCountEqual(self.file_rows(result.stdout, "만듦"), EXPECTED_FILES)
        self.assertCountEqual(self.file_rows(result.stdout, "연결"), ["docs", "repo-a", "repo-b"])

    @staticmethod
    def file_rows(output, verb):
        return [line.split(" ", 1)[1] for line in output.splitlines() if line.startswith(f"{verb} ")]

    def test_f_pl_24_ac2_repeat_and_all_labels_present(self):
        first = self.invoke()
        before = {name: self.digest(name) for name in EXPECTED_FILES}
        second = self.invoke()
        self.assertCountEqual(self.file_rows(second.stdout, "건너뜀"), self.file_rows(first.stdout, "만듦"))
        self.assertEqual(self.file_rows(second.stdout, "만듦"), [])
        self.assertEqual(self.file_rows(second.stdout, "다름"), [])
        self.assertEqual({name: self.digest(name) for name in EXPECTED_FILES}, before)
        self.assertNotIn("만들 라벨:", second.stdout)
        self.assertEqual(self.writes(), [])

    def test_f_pl_24_ac3_differences_hide_local_contents(self):
        cases = {
            "docs/CLAUDE.md": ("불러오는 문서", "## 불러오는 문서\n\n"),
            "docs/operations/git-workflow.md": ("branch 전략", "## branch 전략\n\n<사람이 채움>\n"),
        }
        before = {}
        for name, (_, removed) in cases.items():
            path = self.ws / name
            path.parent.mkdir(parents=True, exist_ok=True)
            source = (PLUGIN / "templates" / name).read_text(encoding="utf-8")
            before[name] = source.replace(removed, "") + f"\n## {MARKER}\n\n{MARKER}\n"
            path.write_text(before[name], encoding="utf-8")
        result = self.invoke()
        for output in (result.stdout, result.stderr, self.report.read_text(encoding="utf-8")):
            self.assertNotIn(MARKER, output)
        for name, (heading, _) in cases.items():
            lines = [line for line in result.stdout.splitlines() if line.startswith(f"다름 {name} ")]
            self.assertEqual(len(lines), 1)
            self.assertIn(heading, lines[0])
            self.assertIn("견본에 없는 절 1개", lines[0])
            self.assertEqual(self.read(name), before[name])
            self.assertEqual(self.read(name).count(MARKER), 2)

    def test_f_pl_24_ac3_placeholder_sections_can_be_filled(self):
        self.invoke()
        path = self.docs / "operations/git-workflow.md"
        path.write_text(path.read_text(encoding="utf-8").replace("<사람이 채움>", "ZZ branch strategy"), encoding="utf-8")
        self.assertIn("건너뜀 docs/operations/git-workflow.md", self.invoke().stdout)

    def test_f_pl_24_ac3_placeholder_sections_can_have_subheadings(self):
        self.invoke()
        path = self.docs / "AGENTS.md"
        filled = path.read_text(encoding="utf-8").replace("<사람이 채움>", "### zz\n\nZZ project notes")
        path.write_text(filled, encoding="utf-8")
        rows = self.invoke().stdout.splitlines()
        self.assertIn("건너뜀 docs/AGENTS.md", rows)
        self.assertEqual(path.read_text(encoding="utf-8"), filled)

    def test_f_pl_24_ac4_generated_settings_and_personal_values(self):
        result = self.invoke()
        expected = tomllib.loads(ANSWERS)
        config = tomllib.loads(self.config.read_text(encoding="utf-8"))
        for table in ("project", "workspace", "git"):
            for key, value in expected[table].items():
                self.assertEqual(config[table][key], value)
        self.assertEqual(config["git"]["merge"], "human")
        self.assertNotIn("identity", config["git"])
        self.assertTrue(all(value.startswith("<") for value in config["plan"].values()))
        self.assertEqual(config["docs"]["sitemap"], "docs/SITEMAP.md")
        user = self.personal / "user.toml"
        self.assertEqual(user.read_text(encoding="utf-8").count(ACCOUNT), 1)
        self.assertEqual(tomllib.loads(user.read_text(encoding="utf-8"))["assignee"], ACCOUNT)
        matches = sum(path.read_bytes().count(ACCOUNT.encode()) for path in self.ws.rglob("*") if path.is_file())
        self.assertEqual(matches, 0)
        for key in ("[plan]", "identity", "models.toml"):
            self.assertEqual(sum(line.startswith("사람 몫") and key in line for line in result.stdout.splitlines()), 1)

    def test_f_pl_24_ac5_missing_or_placeholder_settings(self):
        self.write_config(host="<git 호스트>")
        self.check_start_failure("견본 값 그대로: git.host")
        self.write_config(host=None)
        self.check_start_failure("필수 키 없음: git.host")
        self.write_config(sitemap="docs/.git/zzmap.md")
        self.check_start_failure("설정 경로 오류: docs.sitemap")
        self.config.unlink()
        self.answers.write_text(ANSWERS.replace('ledger_repo = "doc"', ""), encoding="utf-8")
        self.check_start_failure("답 없음: git.ledger_repo")

    def test_f_pl_24_ac5_document_repo_validation(self):
        (self.ws / "project").symlink_to(PLUGIN, target_is_directory=True)
        for name, message in (("zzmissing", "문서 저장소 폴더 없음"), ("project", "문서 저장소 = Plugin 폴더")):
            with self.subTest(name=name):
                self.answers.write_text(ANSWERS.replace('docs = "docs"', f'docs = "{name}"'), encoding="utf-8")
                self.check_start_failure(message)
        (self.ws / "manual").mkdir()
        manual = ANSWERS.replace('docs = "docs"', 'docs = "manual"')
        self.answers.write_text(manual, encoding="utf-8")
        self.check_start_failure("문서 저장소가 repos에 없음")
        self.answers.write_text(manual.replace('["docs",', '["manual",'), encoding="utf-8")
        self.check_start_failure("문서 저장소가 git 아님")

    def test_f_pl_24_ac5_reject_incomplete_approval(self):
        # F-PL-26 3.3 removed the three approval arguments; they are now unknown arguments.
        before = sorted(self.ws.rglob("*"))
        for flag in ("--create-labels", "--approve-group", "--approve-account", "--approve-labels"):
            with self.subTest(flag=flag):
                result = self.invoke(flag, *(() if flag == "--create-labels" else ("zz",)), expected=2)
                self.assertIn("unrecognized arguments", result.stderr)
                self.assertNotIn("만듦 ", result.stdout)
        self.assertEqual(self.logged(self.glab_log), [])
        self.assertEqual(sorted(self.ws.rglob("*")), before)

    def test_f_pl_24_ac5_report_paths(self):
        for path in (self.ws / "zz.log", self.personal / "user.toml", self.answers):
            with self.subTest(path=path.name):
                self.check_start_failure("보고 경로 겹침", path=path)
        self.assertFalse((self.personal / "user.toml").exists())
        link = self.root / "zzanswers"
        link.symlink_to(self.answers)
        self.check_start_failure("보고 경로 겹침", path=link)
        self.personal.mkdir(parents=True)
        user = self.personal / "user.toml"
        user.write_text(f'assignee = "{ACCOUNT}"\n', encoding="utf-8")
        before = self.digest("~/.config/project/user.toml")
        self.check_start_failure("보고 파일 있음", path=user)
        self.assertEqual(self.digest("~/.config/project/user.toml"), before)

    def test_f_pl_24_ac6_missing_and_non_git_repos(self):
        self.answers.write_text(ANSWERS.replace('"repo-b"]', '"repo-b", "missing-x", "zzplain"]'), encoding="utf-8")
        (self.ws / "zzplain").mkdir()
        result = self.invoke()
        self.assertEqual(result.stdout.count("사람 몫 missing-x: 폴더 없음 (clone 필요)"), 1)
        self.assertIn("사람 몫 zzplain: git 저장소 아님", result.stdout)
        self.assertFalse((self.ws / "zzplain/AGENTS.md").exists())
        self.assertTrue((self.ws / "repo-a/AGENTS.md").is_file())

    def test_f_pl_24_ac7_auth_and_group_read_failures(self):
        first = self.invoke(options={"no_auth": True})
        self.assertCountEqual(self.file_rows(first.stdout, "만듦"), EXPECTED_FILES)
        self.assertIn("미확인 (glab 인증 없음)", first.stdout)
        self.assertEqual(first.stdout.count("사람 몫 glab 인증"), 1)
        self.assertEqual(self.label_reads(), [])
        self.assertEqual(self.writes(), [])
        for code, expected, message in ((404, 0, "미확인 (그룹 없음)"), (403, 1, "실패 그룹 조회")):
            result = self.invoke(options={"group_error": code}, expected=expected)
            self.assertEqual(result.stdout.count(message), 1)
            self.assertEqual(self.label_reads(), [])
            self.assertEqual(self.writes(), [])

    def test_f_pl_24_ac7_label_read_error_does_not_propose_writes(self):
        result = self.invoke(options={"label_error": "hotfix"}, expected=1)
        self.assertEqual(result.stdout.count("실패 라벨 조회"), 1)
        self.assertEqual(self.label_reads(), [f"{ENDPOINT}?search={label}" for label in LABELS])
        self.assertNotIn("만들 라벨:", result.stdout)
        self.assertEqual(self.writes(), [])

    def assert_posts(self, names):
        self.assertEqual(self.writes(), [
            ["api", "--hostname", HOST, "-X", "POST", "-f", f"name={name}", "-f", argument[8], ENDPOINT]
            for name, argument in zip(names, self.writes())
        ])
        self.assertEqual(len(self.writes()), len(names))
        for args in self.writes():
            self.assertRegex(args[8], r"^color=#[0-9a-f]{6}$")

    def test_f_pl_24_ac8_approval_and_posts(self):
        present = {"present": ["feature"]}
        for options, expected in ((present, 0), ({**present, "post_error": "hotfix"}, 1)):
            with self.subTest(options=options):
                shutil.rmtree(self.docs / ".git")
                self.git(self.docs, "init", "-q")
                self.git(self.docs, "remote", "add", "origin", f"https://{TARGET}/doc.git")
                self.bare_origin(self.docs)
                result = self.invoke(options=options)
                for line in ("GitLab 쓰기 계정: zzbot", f"GitLab 쓰기 대상: {TARGET}", f"만들 라벨: {GROUP}: bugfix, hotfix, docs, chore"):
                    self.assertEqual(result.stdout.count(line), 1)
                self.assertEqual(self.writes(), [])
                result = self.invoke(*self.approvals(result.stdout), options=options, expected=expected)
                self.assert_posts(MISSING)
                self.assertEqual(result.stdout.count(f"만듦 라벨 {GROUP} "), 4 - expected)
                self.assertEqual(result.stdout.count(f"실패 라벨 {GROUP}"), expected)

    def test_f_pl_24_ac8_reject_changed_approval_inputs(self):
        approval = self.approvals(self.invoke(options={"present": ["feature"]}).stdout)
        for options in ({"present": ["feature"], "account": "zzother"}, {"present": ["feature", "hotfix"]}, {"present": []}):
            with self.subTest(options=options):
                result = self.invoke(*approval, options=options, expected=1)
                self.assertEqual(result.stdout.splitlines().count("승인과 다름"), 1)
                self.assertEqual(self.writes(), [])
        self.write_config(group=f"{GROUP}/zzother")
        result = self.invoke(*approval, options={"present": ["feature"]}, expected=1)
        self.assertEqual(result.stdout.splitlines().count("승인과 다름"), 1)
        self.assertEqual(self.writes(), [])
        # F-PL-26 3.1: a configured host other than the origin host stops before any call.
        self.write_config(host="zz2.example")
        self.check_start_failure(f"호스트 다름: 설정 zz2.example, origin {HOST}", *approval)

    def test_f_pl_24_ac8_write_counter_positive_controls(self):
        examples = [
            "api -X POST groups/zz/labels", "api --method PUT groups/zz/labels",
            "api -f name=zz groups/zz/labels", "api groups/zz/labels?search=zz",
        ]
        self.assertEqual(sum(write_call(line.split()) for line in examples), 3)

    def test_f_pl_24_ac10_installer_once_and_readback(self):
        result = self.invoke()
        self.assertEqual(self.logged(self.install_log), [[str(self.config)]])
        for name in ("docs", "repo-a", "repo-b"):
            repo = self.ws / name
            for key, expected in (("core.hooksPath", PLUGIN / "harness/hooks"), ("project.config", self.config)):
                configured = self.git(repo, "config", "--get", key).stdout.strip()
                self.assertTrue((repo / configured).samefile(expected))
            self.assertIn(f"연결 {name}", result.stdout.splitlines())
        failure = self.invoke(install_fail=True, expected=1)
        self.assertEqual(failure.stdout.count("실패 install.py exit 1"), 1)
        self.assertCountEqual(self.file_rows(failure.stdout, "연결"), ["docs", "repo-a", "repo-b"])

    def test_f_pl_24_ac10_unwritable_repo_git_config(self):
        git_dir = self.ws / "repo-a/.git"
        git_dir.chmod(0o555)
        self.addCleanup(git_dir.chmod, 0o755)
        result = self.invoke(expected=1)
        self.assertEqual(result.stdout.count("실패 repo-a"), 1)
        self.assertNotIn("연결 repo-a", result.stdout)
        self.assertEqual(result.stdout.count("연결 docs"), 1)
        self.assertEqual(result.stdout.count("연결 repo-b"), 1)

    def test_f_pl_24_ac11_no_commits_and_repo_specific_advice(self):
        def revisions():
            return {
                name: (
                    self.git(self.ws / name, "rev-parse", "--verify", "HEAD", check=False).returncode,
                    self.git(self.ws / name, "rev-parse", "--verify", "HEAD", check=False).stdout,
                    self.git(self.ws / name, "rev-list", "--all", "--count").stdout,
                )
                for name in ("docs", "repo-a", "repo-b")
            }

        before = revisions()
        result = self.invoke()
        self.assertEqual(revisions(), before)
        self.assertNotEqual(before["docs"][0], 0)
        for name in before:
            status = self.git(self.ws / name, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
            expected = {f"?? {path.split('/', 1)[1]}" for path in EXPECTED_FILES if path.startswith(name + "/")}
            self.assertEqual(set(status), expected)
        # F-PL-26 3.4 replaced the per-repository advice with the approved setup writes.
        self.assertNotIn("사람 몫 저장소 ", result.stdout)
        docs_files = sum(path.startswith("docs/") for path in EXPECTED_FILES)
        self.assertIn(f"첫 커밋: docs: main에 파일 {docs_files}개", result.stdout.splitlines())
        for name in ("repo-a", "repo-b"):
            self.assertEqual(result.stdout.splitlines().count(f"사람 몫 {name}: origin 없음"), 1)
        result = self.invoke(options={"project_404": True}, expected=1)
        self.assertEqual(result.stdout.splitlines().count("실패 조회 docs"), 1)
        self.assertEqual(revisions(), before)

    def test_f_pl_24_ac11_default_branch_uses_origin_repository_path(self):
        self.git(self.ws / "repo-a", "remote", "add", "origin", f"https://{TARGET}/doc.git")
        self.invoke(expected=1)
        endpoints = {args[-1].split("/")[1] for args in self.logged(self.glab_log) if args[-1].startswith("projects/")}
        self.assertEqual(endpoints, {"zzg1%2Fzzg2%2Fzzg3%2Fdoc"})
        self.assertNotIn("repo-b", " ".join(" ".join(args) for args in self.logged(self.glab_log)))

    def assert_links_resolve(self, path, *, allow_anchors=False):
        text = path.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith(("https://", "#")):
                continue
            target, _, anchor = link.partition("#")
            resolved = (path.parent / unquote(target)).resolve()
            self.assertTrue(resolved.is_file(), link)
            if anchor and allow_anchors:
                self.assertIn(anchor, self.sections(resolved))
        for line in text.splitlines():
            if line.startswith("@"):
                self.assertTrue((path.parent / line[1:]).is_file(), line)

    @staticmethod
    def sections(path):
        text = path.read_text(encoding="utf-8")
        parts = re.split(r"(?m)^#{1,6} (.+)\n", text)
        return {re.sub(r"[^\w-]", "", title.lower().replace(" ", "-")): body for title, body in zip(parts[1::2], parts[2::2])}

    def test_f_pl_24_ac12_linked_rules_and_imports(self):
        self.invoke()
        for path, imports in {
            "docs/CLAUDE.md": ["@work-method/AGENTS.md", "@work-method/git-workflow.md",
                               "@AGENTS.md", "@SITEMAP.md", "@operations/git-workflow.md"],
            "repo-a/CLAUDE.md": ["@../docs/work-method/AGENTS.md", "@../docs/work-method/git-workflow.md",
                                 "@AGENTS.md", "@../docs/AGENTS.md", "@../docs/operations/git-workflow.md"],
        }.items():
            self.assertEqual(self.imports(path), imports)
            self.assert_links_resolve(self.ws / path)
        self.assert_docs_agent_links()
        workflow = self.docs / "operations/git-workflow.md"
        self.assert_links_resolve(workflow, allow_anchors=True)
        text = workflow.read_text(encoding="utf-8")
        sections = self.sections(self.docs / "work-method/git-workflow.md")
        witnesses = {
            "issue": {"1-issue-먼저": "대상 저장소마다"},
            "branch": {"3-branch-이름": "<작업 유형>/<issue 번호>-<GitLab 계정명>"},
            "커밋": {"4-커밋-메시지": "issue 번호 접두어"},
            "issue 종료": {"5-mr": "Closes #", "merge는-사람이": "issue 종료"},
        }
        for row, anchors in witnesses.items():
            line, = [line for line in text.splitlines() if line.startswith(f"| {row} |")]
            for anchor, witness in anchors.items():
                self.assertIn(f"git-workflow.md#{anchor})", line)
                self.assertIn(witness, sections[anchor])

    def assert_docs_agent_links(self):
        self.assert_links_resolve(self.docs / "AGENTS.md")
        self.assertEqual(self.read("docs/AGENTS.md").count("[docs] constraints"), 1)
        self.assertNotIn("](constraints/", self.read("docs/AGENTS.md"))

    def imports(self, name):
        return [line for line in self.read(name).splitlines() if line.startswith("@")]

    def test_f_pl_24_ac12_missing_external_sitemap_omits_import(self):
        outside = self.ws / "zzoutside"
        self.write_config(sitemap="zzoutside/SITEMAP.md")
        result = self.invoke()
        self.assertEqual(self.imports("docs/CLAUDE.md"), [
            "@work-method/AGENTS.md", "@work-method/git-workflow.md", "@AGENTS.md",
            "@operations/git-workflow.md",
        ])
        self.assert_links_resolve(self.docs / "CLAUDE.md")
        self.assert_docs_agent_links()
        self.assertNotIn("zzoutside", self.read("docs/AGENTS.md"))
        self.assertEqual(result.stdout.count("사람 몫 작업 지도 없음: [docs] sitemap"), 1)
        self.assertFalse(outside.exists())
        self.assertFalse((self.docs / "SITEMAP.md").exists())

    def test_f_pl_24_ac12_sitemap_with_configured_internal_location(self):
        self.write_config(sitemap="docs/zzmaps/main.md")
        self.invoke()
        self.assertIn("@zzmaps/main.md", self.imports("docs/CLAUDE.md"))
        self.assert_links_resolve(self.docs / "CLAUDE.md")
        self.assert_docs_agent_links()
        self.assertFalse((self.docs / "SITEMAP.md").exists())

    def test_f_pl_24_ac13_templates_link_instead_of_copying_rules(self):
        self.invoke()
        pattern = "issue 생성 → default branch 확인"

        def substantial_lines(path):
            lines = path.read_text(encoding="utf-8").splitlines()
            return {" ".join(line.split()) for line in lines if len(" ".join(line.split())) >= 30 and "](" not in line and not line.startswith("@")}

        rules = [PLUGIN / "AGENTS.md", *sorted((PLUGIN / "rules").glob("*.md"))]
        rule_lines = set().union(*(substantial_lines(rule) for rule in rules))
        for path in EXPECTED_FILES:
            if path.startswith(("~/", "docs/work-method/")):
                continue
            text = self.read(path)
            self.assertNotIn(pattern, text)
            if path.endswith(".md"):
                self.assertFalse(substantial_lines(self.ws / path) & rule_lines)
                self.assertNotIn(HOST, text)
                self.assertNotIn(GROUP, text)
        for path in (PLUGIN / "templates").rglob("*.md"):
            self.assertNotIn(pattern, path.read_text(encoding="utf-8"))
        self.assertEqual((PLUGIN / "rules/git-workflow.md").read_text(encoding="utf-8").count(pattern), 1)

    def test_f_pl_24_ac18_work_method_copy_replaces_plugin_imports(self):
        result = self.invoke()
        version = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
        for source, name in (("AGENTS.md", "AGENTS.md"), ("rules/git-workflow.md", "git-workflow.md")):
            first, _, body = self.read(f"docs/work-method/{name}").partition("\n")
            self.assertTrue(first.startswith(f"<!-- 원본: project/{source} ({version} @ "), first)
            plugin_text = (PLUGIN / source).read_text(encoding="utf-8")
            self.assertEqual(body.count("\n"), plugin_text.count("\n"))
            self.assert_links_resolve(self.docs / "work-method" / name)
            for link in re.findall(r"\]\(([^)]+)\)", body):
                if link.startswith("https://"):
                    self.assertNotIn("\\", link)
                    self.assertTrue(link.startswith("https://gitlab.am.micube.dev/project-plugin/project/-/"), link)
        self.assertIn("](git-workflow.md)", self.read("docs/work-method/AGENTS.md"))
        self.assertIn("/-/blob/dev/rules/git-identity.md)", self.read("docs/work-method/git-workflow.md"))
        self.assertIn("/-/tree/dev/council/)", self.read("docs/work-method/AGENTS.md"))
        for path in EXPECTED_FILES:
            if not path.startswith("~/") and path.endswith(".md"):
                self.assertNotIn("../project/", self.read(path), path)
        for path in (PLUGIN / "templates").rglob("*.md"):
            self.assertNotIn("{plugin}", path.read_text(encoding="utf-8"), path)
        self.assertIn("docs/work-method/AGENTS.md", self.file_rows(result.stdout, "만듦"))
        # A different source line alone (another plugin commit) is not a difference.
        copy = self.docs / "work-method/AGENTS.md"
        copy.write_text("<!-- 원본: project/AGENTS.md (0.0.1 @ zz) -->\n" + copy.read_text(encoding="utf-8").partition("\n")[2])
        self.assertIn("건너뜀 docs/work-method/AGENTS.md", self.invoke().stdout.splitlines())
        # An older copy is reported by section and replaced only with --update-copy.
        fresh = copy.read_text(encoding="utf-8").partition("\n")[2]
        copy.write_text(copy.read_text(encoding="utf-8").replace("## 원칙", "## 원칙\n\nZZOLD", 1), encoding="utf-8")
        old = copy.read_text(encoding="utf-8")
        rows = [line for line in self.invoke().stdout.splitlines() if "docs/work-method/AGENTS.md" in line]
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0].startswith("다름 docs/work-method/AGENTS.md (견본 절: 원칙;"), rows[0])
        self.assertEqual(copy.read_text(encoding="utf-8"), old)
        result = self.invoke("--update-copy")
        rows = [line for line in result.stdout.splitlines() if "docs/work-method/AGENTS.md" in line]
        self.assertEqual(rows, ["갱신 docs/work-method/AGENTS.md"])
        self.assertIn("건너뜀 docs/work-method/git-workflow.md", result.stdout.splitlines())
        self.assertEqual(copy.read_text(encoding="utf-8").partition("\n")[2], fresh)
        self.assertIn("건너뜀 docs/work-method/AGENTS.md", self.invoke().stdout.splitlines())

    def test_f_pl_24_ac14_ci_is_advice_only(self):
        before = self.digest("repo-b/.gitlab-ci.yml")
        result = self.invoke()
        rows = [line for line in result.stdout.splitlines() if "CI: ci/mr-body.yml 머리말대로" in line]
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0].startswith("사람 몫 repo-a "))
        self.assertEqual(self.digest("repo-b/.gitlab-ci.yml"), before)
        self.assertFalse((self.ws / "repo-a/.gitlab-ci.yml").exists())

    def test_f_pl_24_ac15_plugin_documentation_and_budgets(self):
        readme = (PLUGIN / "README.md").read_text(encoding="utf-8")
        setup, = re.findall(r"(?ms)^## 새 과제에 붙이기\n(.*?)(?=^## )", readme)
        self.assertIn("/project:init", setup)
        self.assertNotIn("project.toml)을 복사", setup)
        skills = set(re.findall(r"(?m)^\| `([a-z-]+)` \|", setup))
        self.assertEqual(skills, {path.parent.name for path in (PLUGIN / "skills").glob("*/SKILL.md")})
        agents = (PLUGIN / "AGENTS.md").read_text(encoding="utf-8")
        line, = re.findall(r"(?m)^1\. .*project:init.*$", agents)
        self.assertIn("단, 사용자가 초기 셋팅 스킬", line)
        structure = (PLUGIN / "STRUCTURE.md").read_text(encoding="utf-8")
        self.assertIn("짧은 경로(0~9 밖), 셋팅 스킬(0~9 밖)", structure)
        self.assertRegex(structure, r"(?m)^\| 템플릿 \| .*\x60templates/docs\x60.* \| I1 \|$")
        for path, pattern, item in (
            ("rules/git-workflow.md", r"새-과제에-붙이기\) (\d+)번", "agent_token_item"),
            ("templates/user.toml", r'새 과제에 붙이기" (\d+)번', "agent_token_item"),
            ("tools/init/init.py", r'사람 몫 화면 도구 설치: \{readme_link\} (\d+)번', "pip install playwright"),
            ("tools/init/init.py", r'사람 몫 봇 토큰: \{readme_link\} (\d+)번', "agent_token_item"),
        ):
            number, = re.findall(pattern, (PLUGIN / path).read_text(encoding="utf-8"))
            self.assertRegex(setup, rf"(?m)^{number}\. .*{re.escape(item)}")
        skill = (PLUGIN / "skills/init/SKILL.md").read_text(encoding="utf-8")
        expected = (
            "답 파일을 쓰고 그 경로를 `--answers`로 넘긴다. (표지 `S1`)",
            "Plugin clone 폴더의 도구를 부른다(`--plugin` 인자는 없다). (표지 `S2`)",
            "1회차 출력의 쓰기 계획 줄(`쓰기 계정:`부터 `승인 값:`까지)을 사용자에게 그대로 보이고 승인을 묻는다. (표지 `S3`)",
            "거절이면 2회차를 부르지 않고 끝낸다. (표지 `S4`)",
            "승인이면 `--approve <승인 값>`과 `--report <새 경로>`를 넘겨 2회차를 부른다. (표지 `S5`)",
        )
        for sentence in expected:
            self.assertEqual(skill.count(sentence), 1)
        self.assertNotIn("--approve-group", skill)
        result = subprocess.run(
            [sys.executable, str(PLUGIN / "harness/checks/stage_read.py"), "--root", str(PLUGIN)],
            capture_output=True, text=True, check=True,
        )
        for name, limit in (("늘 읽힘", 4195), ("마스터 0", 30000)):
            count, = re.findall(rf"{name}: (\d+)자", result.stdout)
            self.assertLessEqual(int(count), limit)

    def test_f_pl_24_ac16_plugin_in_repos_only_gets_hooks(self):
        self.plugin = self.ws / "project"
        self.plugin.mkdir()
        archive = subprocess.check_output(
            ["git", "-C", str(PLUGIN), "archive", "HEAD"],
        )
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            source.extractall(self.plugin, filter="data")
        # Before the issue commit, overlay the files under test on the archived base.
        shutil.copytree(PLUGIN / "tools/init", self.plugin / "tools/init", dirs_exist_ok=True)
        shutil.copytree(PLUGIN / "templates", self.plugin / "templates", dirs_exist_ok=True)
        self.git(self.plugin, "init", "-q")
        self.git(self.plugin, "add", ".")
        self.git(self.plugin, "commit", "-q", "-m", "zz plugin clone")
        self.answers.write_text(ANSWERS.replace('["docs", "repo-a", "repo-b"]', '["docs", "repo-a", "project"]'), encoding="utf-8")
        result = self.invoke()
        self.assertEqual(self.git(self.plugin, "status", "--porcelain").stdout, "")
        hooks = self.git(self.plugin, "config", "--get", "core.hooksPath").stdout.strip()
        self.assertEqual(Path(hooks).resolve(), (self.plugin / "harness/hooks").resolve())
        self.assertEqual(result.stdout.count("연결 project"), 1)
        self.assertNotIn("사람 몫 저장소 project:", result.stdout)
        self.assertNotIn("사람 몫 project CI", result.stdout)

    def test_f_pl_24_ac17_plugin_from_tool_location(self):
        # ① the tool copied alone ② a tool-cache copy (not a git clone) ③ the removed --plugin option
        alone = self.root / "zzplug"
        (alone / "tools/init").mkdir(parents=True)
        shutil.copy2(PLUGIN / "tools/init/init.py", alone / "tools/init/init.py")
        self.check_start_failure("Plugin 폴더 아님", tool=alone / "tools/init/init.py")
        cache = self.root / "zzcache"
        shutil.copytree(PLUGIN, cache, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
        self.check_start_failure("Plugin이 git clone 아님", tool=cache / "tools/init/init.py")
        self.assertIn("unrecognized arguments: --plugin", self.invoke("--plugin", "project", expected=2).stderr)
        self.assertFalse((self.docs / "CLAUDE.md").exists())
        # ④ a clone outside the workspace: hooks use its real location, committed files never name it
        self.assertFalse(any((path / "STRUCTURE.md").exists() for path in self.ws.iterdir()))
        result = self.invoke()
        self.assertCountEqual(self.file_rows(result.stdout, "연결"), ["docs", "repo-a", "repo-b"])
        for repo in ("docs", "repo-a", "repo-b"):
            hooks = self.git(self.ws / repo, "config", "--get", "core.hooksPath").stdout.strip()
            self.assertTrue(Path(hooks).is_absolute(), hooks)
            self.assertEqual(Path(hooks).resolve(), PLUGIN / "harness/hooks")
        for path in EXPECTED_FILES:
            if not path.startswith("~/"):
                text = self.read(path)
                for spelling in (str(PLUGIN), str(self.plugin), str(self.root)):
                    self.assertNotIn(spelling, text, path)
