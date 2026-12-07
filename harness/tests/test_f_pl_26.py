"""F-PL-26 acceptance tests: init host detection, plan approval, setup writes, --check, branch hook, runner.

Remotes are temporary bare repositories reached through `url.<bare>.insteadOf`. `gh` and `glab` are
the PATH-local test double in fake_host.py. All names and values are synthetic.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2]
FAKE = Path(__file__).with_name("fake_host.py")
GITLAB = "zz.example"
GITHUB = "github.com"
ACCOUNT = "zzbot"
FORMS = {
    "glab": [".gitlab/issue_templates/feature.md", ".gitlab/issue_templates/bugfix.md",
             ".gitlab/issue_templates/chore.md", ".gitlab/merge_request_templates/default.md"],
    "gh": [".github/ISSUE_TEMPLATE/feature.md", ".github/ISSUE_TEMPLATE/bugfix.md",
           ".github/ISSUE_TEMPLATE/chore.md", ".github/pull_request_template.md"],
}
SOURCES = ["feature.md", "bugfix.md", "chore.md", "merge_request.md"]
C1 = ("워크 패키지 입구 스킬은 시작할 때 `sh <P>/harness/py <P>/tools/init/init.py --workspace <workspace> --check`를 "
      "돌리고, exit 0이 아니면 그 줄과 `/project:init`을 안내하고 멈춘다. (표지 `C1`)")
HOOK_LINE = "branch 이름이 규칙과 다름: {} (형식 <유형>/<issue 번호>-<계정>)"


def write_call(entry: dict) -> bool:
    """명세 5절 원격 쓰기 호출."""
    args = entry["args"]
    if args[:2] == ["auth", "status"]:
        return False
    if args[:1] != ["api"]:
        return True
    methods = [args[i + 1].upper() for i, arg in enumerate(args[:-1]) if arg in ("-X", "--method")]
    if methods:
        return methods[0] != "GET"
    return any(arg in ("-f", "-F", "--field", "--raw-field", "--input") for arg in args)


def link_plugin(path: Path) -> None:
    try:
        path.symlink_to(PLUGIN, target_is_directory=True)
    except OSError:  # Windows without symlink rights: a junction needs none.
        import _winapi
        _winapi.CreateJunction(str(PLUGIN), str(path))


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "home"
        (self.home / ".config/project").mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        for name in ("gh", "glab"):
            fake = self.bin / name
            fake.write_text(f"#!{sys.executable}\n" + FAKE.read_text(encoding="utf-8"), encoding="utf-8")
            fake.chmod(0o755)
        self.remotes = self.root / "remotes"
        self.state_file = self.root / "state.json"
        self.log_file = self.root / "fake.jsonl"
        self.gitconfig = self.root / "gitconfig"
        self.gitconfig.write_text(
            f'[url "{(self.remotes / GITHUB).as_posix()}/"]\n\tinsteadOf = https://{GITHUB}/\n'
            f'[url "{(self.remotes / GITLAB).as_posix()}/"]\n\tinsteadOf = https://{GITLAB}/\n'
            "[user]\n\tname = ZZ Tester\n\temail = zz@zz.example\n[commit]\n\tgpgsign = false\n"
            "[init]\n\tdefaultBranch = main\n",
            encoding="utf-8",
        )
        self.env = {
            **os.environ, "HOME": str(self.home), "XDG_CONFIG_HOME": str(self.home / ".config"),
            "GIT_CONFIG_GLOBAL": str(self.gitconfig), "GIT_CONFIG_NOSYSTEM": "1",
            "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "PYTHONDONTWRITEBYTECODE": "1",
            "FAKE_STATE": str(self.state_file), "FAKE_LOG": str(self.log_file),
        }
        for name in ("GITLAB_TOKEN", "GH_TOKEN", "GITHUB_TOKEN"):
            self.env.pop(name, None)
        self.state = {"account": ACCOUNT, "auth": True, "remotes": str(self.remotes), "labels": {}}
        self.save_state()
        self.calls = 0
        self.ws = None

    # ---------------------------------------------------------------- workspace
    def git(self, repo: Path, *args: str, check: bool = True, env: dict | None = None):
        return subprocess.run(["git", "-C", str(repo), *args], env=env or self.env, capture_output=True, text=True, check=check)

    def save_state(self):
        self.state_file.write_text(json.dumps(self.state), encoding="utf-8")

    def load_state(self) -> dict:
        self.state = json.loads(self.state_file.read_text(encoding="utf-8"))
        return self.state

    def workspace(self, cli: str = "glab", repos=("docs", "repo-a"), empty=(), protected='["main", "dev"]', plugin_in_repos=False):
        self.cli = cli
        self.host = GITHUB if cli == "gh" else GITLAB
        index = len(list(self.root.glob("ws*")))
        self.ws = self.root / f"ws{index}"
        self.ws.mkdir()
        self.group = f"zzg{index}"
        self.state = {"account": ACCOUNT, "auth": True, "remotes": str(self.remotes), "labels": {}, "next": 10 * index}
        self.save_state()
        if plugin_in_repos:
            # A Plugin clone of its own: install.py connects hooks in every listed repository.
            shutil.copytree(PLUGIN, self.ws / "project", ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
            self.git(self.ws / "project", "init", "-q")
            self.git(self.ws / "project", "add", ".")
            self.git(self.ws / "project", "commit", "-q", "-m", "zz plugin clone")
        else:
            link_plugin(self.ws / "project")
        names = list(repos) + (["project"] if plugin_in_repos else [])
        for name in repos:
            self.make_repo(name, commit=name not in empty)
        self.config = self.ws / "docs/project.toml"
        self.config.write_text(
            f'[project]\nname = "zz"\n[workspace]\nrepos = {json.dumps(names)}\n'
            f'[git]\nhost = "{self.host}"\ngroup = "{self.group}"\nledger_repo = "docs"\nprotected_branches = {protected}\n',
            encoding="utf-8",
        )
        self.answers = self.root / f"answers{self.ws.name}.toml"
        self.answers.write_text('docs = "docs"\n', encoding="utf-8")
        return self.ws

    def bare(self, name: str) -> Path:
        return self.remotes / self.host / self.group / f"{name}.git"

    def make_repo(self, name: str, commit: bool = True):
        repo = self.ws / name
        repo.mkdir()
        self.git(repo, "init", "-q")
        bare = self.bare(name)
        bare.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", "--bare", str(bare)], env=self.env, check=True, capture_output=True)
        self.git(repo, "remote", "add", "origin", f"https://{self.host}/{self.group}/{name}.git")
        if commit:
            (repo / "README.md").write_text("zz\n", encoding="utf-8")
            self.git(repo, "add", "README.md")
            self.git(repo, "commit", "-q", "-m", "zz initial")
            self.git(repo, "push", "-q", "origin", "main")

    # ---------------------------------------------------------------- running
    def invoke(self, *args: str, expected: int | None = 0, env: dict | None = None):
        self.calls += 1
        self.report = self.root / f"report-{self.calls}.txt"
        self.log_file.unlink(missing_ok=True)
        result = subprocess.run(
            [sys.executable, str(self.ws / "project/tools/init/init.py"), "--workspace", str(self.ws),
             "--answers", str(self.answers), "--report", str(self.report), *args],
            env={**self.env, "FAKE_REPORT": str(self.report), **(env or {})},
            capture_output=True, text=True, check=False, timeout=120,
        )
        if expected is not None:
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def check_run(self, expected: int):
        self.log_file.unlink(missing_ok=True)
        result = subprocess.run(
            [sys.executable, str(self.ws / "project/tools/init/init.py"), "--workspace", str(self.ws), "--check"],
            env=self.env, capture_output=True, text=True, check=False, timeout=120,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout.splitlines()

    @staticmethod
    def value(output: str) -> str:
        value, = re.findall(r"(?m)^승인 값: ([0-9a-f]{12})$", output)
        return value

    def approve(self, expected: int = 0):
        first = self.invoke()
        return self.invoke("--approve", self.value(first.stdout), expected=expected)

    def log(self) -> list[dict]:
        if not self.log_file.exists():
            return []
        return [json.loads(line) for line in self.log_file.read_text(encoding="utf-8").splitlines()]

    def writes(self) -> list[dict]:
        return [entry for entry in self.log() if write_call(entry)]

    def snapshot(self) -> dict:
        state = {}
        for repo in sorted(path for path in self.ws.iterdir() if (path / ".git").exists() and path.name != "project"):
            head = self.git(repo, "rev-parse", "HEAD", check=False).stdout
            state[repo.name] = (head, self.git(repo, "for-each-ref").stdout, self.git(self.bare(repo.name), "for-each-ref").stdout)
        return state

    def lines(self, result) -> list[str]:
        return result.stdout.splitlines()

    def merge_setup(self, name: str):
        """Simulate the person merging the setup MR into dev."""
        repo = self.ws / name
        branch = self.git(repo, "symbolic-ref", "--short", "HEAD").stdout.strip()
        bare = self.bare(name)
        self.git(bare, "update-ref", "refs/heads/dev", self.git(bare, "rev-parse", f"refs/heads/{branch}").stdout.strip())
        state = self.load_state()
        for item in [*state["issues"].get(f"{self.group}/{name}", []), *state["mrs"].get(f"{self.group}/{name}", [])]:
            item["state"] = "closed"
        self.save_state()


class HostAndStartTests(Base):
    def test_f_pl_26_ac1_host_by_origin_url(self):
        cases = [
            ("https://github.com/o/r.git", GITHUB, "gh"), ("git@github.com:o/r.git", GITHUB, "gh"),
            ("ssh://git@github.com/o/r", GITHUB, "gh"), ("https://GitHub.com/o/r.git", GITHUB, "gh"),
            (f"https://{GITLAB}/o/r.git", GITLAB, "glab"), (f"git@{GITLAB}:o/r.git", GITLAB, "glab"),
            (f"ssh://git@{GITLAB}:2222/o/r", GITLAB, "glab"),
        ]
        for url, host, cli in cases:
            with self.subTest(url=url):
                self.workspace("gh" if host == GITHUB else "glab", repos=("docs",))
                self.git(self.ws / "docs", "remote", "set-url", "origin", url)
                self.invoke(expected=None)
                used = {entry["cli"] for entry in self.log()}
                self.assertEqual(used, {cli})
        self.workspace("glab", repos=("docs",))
        self.config.write_text(self.config.read_text(encoding="utf-8").replace(GITLAB, "zz2.example"), encoding="utf-8")
        result = self.invoke(expected=2)
        self.assertIn(f"호스트 다름: 설정 zz2.example, origin {GITLAB}", result.stdout)
        self.assertEqual(self.log(), [])

    def test_f_pl_26_ac2_document_repository_check(self):
        for files, message in (
            (["unity/a.cs"], "문서 저장소에 구현 파일: unity"),
            ([f"{name}/x.txt" for name in "abcdef"], "문서 저장소에 구현 파일: a, b, c, d, e 외 1개"),
        ):
            with self.subTest(files=files):
                self.workspace(repos=("docs",))
                for path in files:
                    (self.ws / "docs" / path).parent.mkdir(parents=True, exist_ok=True)
                    (self.ws / "docs" / path).write_text("zz\n", encoding="utf-8")
                self.git(self.ws / "docs", "add", ".")
                self.git(self.ws / "docs", "commit", "-q", "-m", "zz")
                result = self.invoke(expected=2)
                self.assertIn(message, result.stdout)
                self.assertNotIn("만듦", result.stdout)
                self.assertFalse((self.ws / "docs/AGENTS.md").exists())
        self.workspace(repos=("docs",))
        with self.config.open("a", encoding="utf-8") as handle:
            handle.write('[plan]\nfile = "docs/schedule.toml"\n')
        (self.ws / "docs/schedule.toml").write_text("zz\n", encoding="utf-8")
        self.git(self.ws / "docs", "add", ".")
        self.git(self.ws / "docs", "commit", "-q", "-m", "zz")
        result = self.invoke(expected=None)
        self.assertNotEqual(result.returncode, 2, result.stdout)
        self.assertNotIn("문서 저장소에 구현 파일", result.stdout)
        self.workspace(repos=("docs",))
        self.config.write_text(self.config.read_text(encoding="utf-8") + '[docs]\ndesign = "docs/design/"\n', encoding="utf-8")
        (self.ws / "docs/design").mkdir()
        (self.ws / "docs/design/x.md").write_text("zz\n", encoding="utf-8")
        self.git(self.ws / "docs", "add", ".")
        self.git(self.ws / "docs", "commit", "-q", "-m", "zz")
        self.assertNotEqual(self.invoke(expected=None).returncode, 2)
        self.workspace(repos=("docs",), empty=("docs",))
        (self.ws / "docs/unity").mkdir()
        (self.ws / "docs/unity/a.cs").write_text("zz\n", encoding="utf-8")
        self.assertNotEqual(self.invoke(expected=None).returncode, 2)

    def test_f_pl_26_ac3_forms_per_host(self):
        head = self.git(PLUGIN, "rev-parse", "HEAD").stdout.strip()
        for cli in ("gh", "glab"):
            with self.subTest(cli=cli):
                self.workspace(cli)
                result = self.invoke()
                for repo in ("docs", "repo-a"):
                    for source, output in zip(SOURCES, FORMS[cli]):
                        self.assertIn(f"만듦 {repo}/{output}", self.lines(result))
                        text = (self.ws / repo / output).read_bytes().decode("utf-8")
                        first, _, body = text.partition("\n")
                        self.assertEqual(first, f"<!-- 원본: project/templates/repo/forms/{source} @ {head} -->")
                        self.assertEqual(body.encode(), (PLUGIN / "templates/repo/forms" / source).read_bytes())
                mr = (self.ws / "docs" / FORMS[cli][3]).read_text(encoding="utf-8")
                self.assertIn("Closes #", mr)
                self.assertIn("영역 산출물:", mr)
                other = {"gh": "glab", "glab": "gh"}[cli]
                self.assertFalse(any((self.ws / "docs" / path).exists() for path in FORMS[other]))
        self.workspace("glab")
        path = self.ws / "repo-a" / FORMS["glab"][0]
        path.parent.mkdir(parents=True)
        path.write_text("## zz\n\nzz\n", encoding="utf-8")
        before = path.read_bytes()
        result = self.invoke()
        self.assertEqual(sum(line.startswith(f"다름 repo-a/{FORMS['glab'][0]} ") for line in self.lines(result)), 1)
        self.assertEqual(path.read_bytes(), before)


class PlanTests(Base):
    def test_f_pl_26_ac4_first_run_writes_nothing(self):
        for cli in ("glab", "gh"):
            with self.subTest(cli=cli):
                self.workspace(cli)
                before = self.snapshot()
                result = self.invoke()
                self.assertEqual(self.writes(), [])
                self.assertEqual(self.snapshot(), before)
                name = "GitHub" if cli == "gh" else "GitLab"
                self.assertIn(f"{name} 쓰기 계정: {ACCOUNT}", self.lines(result))
                self.assertRegex(result.stdout, r"(?m)^승인 값: [0-9a-f]{12}$")
                self.assertIn("기본 branch: docs: main → dev", self.lines(result))

    def plan_block(self, output: str) -> list[str]:
        lines = output.splitlines()
        start = next(i for i, line in enumerate(lines) if " 쓰기 계정: " in line)
        end = next(i for i, line in enumerate(lines) if line.startswith("승인 값: "))
        return lines[start:end]

    def test_f_pl_26_ac5_approval_value(self):
        self.workspace("glab")
        first = self.invoke()
        block = self.plan_block(first.stdout)
        expected = subprocess.run(["sh", "-c", 'printf "%s" "$1" | sha256sum', "sh", "\n".join(block)],
                                  capture_output=True, text=True, check=True).stdout[:12]
        self.assertEqual(self.value(first.stdout), expected)
        self.assertEqual(expected, hashlib.sha256("\n".join(block).encode()).hexdigest()[:12])
        second = self.invoke("--approve", expected)
        self.assertNotIn("승인과 다름", second.stdout)
        self.assertTrue(any(line.startswith("만듦 MR docs !") for line in self.lines(second)))
        self.workspace("glab")
        value = self.value(self.invoke().stdout)
        self.load_state()["labels"][self.group] = ["feature"]
        self.save_state()
        before = self.snapshot()
        result = self.invoke("--approve", value, expected=1)
        self.assertIn("승인과 다름", self.lines(result))
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.snapshot(), before)

    def ordered(self, repo: str, kinds: list[str]):
        positions = []
        for kind in kinds:
            index = next(
                i for i, entry in enumerate(self.log()) if write_call(entry)
                and (kind == "labels" or repo in entry["args"][-1].replace("%2F", "/"))
                and kind in " ".join(entry["args"])
            )
            positions.append(index)
        self.assertEqual(positions, sorted(positions), kinds)

    def test_f_pl_26_ac6_write_order(self):
        for cli, kinds in (
            ("glab", ["labels", "repository/branches", "default_branch=dev", "protected_branches", "/issues", "merge_requests"]),
            ("gh", ["labels", "git/refs", "default_branch=dev", "/protection", "/issues", "/pulls"]),
        ):
            with self.subTest(cli=cli):
                self.workspace(cli)
                self.approve()
                for repo in ("docs", "repo-a"):
                    self.ordered(f"{self.group}/{repo}", kinds)
                mrs = [e for e in self.writes() if ("merge_requests" if cli == "glab" else "/pulls") in e["args"][-1]]
                self.assertEqual(len(mrs), 2)
                issue = self.load_state()["issues"][f"{self.group}/repo-a"][0]["n"]
                mr = next(e for e in mrs if "repo-a" in e["args"][-1])
                self.assertIn(f"chore/{issue}-{ACCOUNT}", mr["branches"])
                self.assertIn("target_branch=dev" if cli == "glab" else "base=dev", mr["args"])
                body = next(a for a in mr["args"] if a.startswith(("description=", "body=")))
                self.assertIn(f"Closes #{issue}\n", body)
                self.assertFalse(any(re.search(r"(merge_requests|pulls)/\d+/merge", " ".join(e["args"]))
                                     or e["args"][:2] in (["pr", "merge"], ["mr", "merge"]) for e in self.log()))
                label_posts = [e for e in self.writes() if e["args"][-1].endswith("/labels")]
                self.assertEqual(len(label_posts), 5 if cli == "glab" else 10)

    def test_f_pl_26_ac7_setup_commit(self):
        (self.home / ".config/project/user.toml").write_text('assignee = "zzperson"\n', encoding="utf-8")
        self.workspace("glab")
        self.approve()
        repo = self.ws / "repo-a"
        issue = self.load_state()["issues"][f"{self.group}/repo-a"][0]["n"]
        self.assertEqual(self.git(repo, "log", "-1", "--format=%s").stdout.strip(), f"[#{issue}] chore: 과제 체계 셋팅 (init)")
        self.assertEqual(self.git(repo, "branch", "--show-current").stdout.strip(), f"chore/{issue}-{ACCOUNT}")
        files = self.git(repo, "show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertCountEqual(files, ["CLAUDE.md", "AGENTS.md", *FORMS["glab"]])
        self.workspace("glab")
        hooks = self.root / f"block-{self.ws.name}"
        hooks.mkdir()
        (hooks / "pre-commit").write_text("#!/bin/sh\necho 막음 >&2\nexit 1\n", encoding="utf-8")
        (hooks / "pre-commit").chmod(0o755)
        value = self.value(self.invoke().stdout)
        block = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.hooksPath", "GIT_CONFIG_VALUE_0": str(hooks)}
        result = self.invoke("--approve", value, expected=1, env=block)
        self.assertIn("실패 커밋 repo-a", self.lines(result))
        self.assertIn("막음", self.lines(result))
        self.assertFalse(any("merge_requests" in e["args"][-1] for e in self.writes()))
        self.assertEqual(self.git(self.bare("repo-a"), "for-each-ref", "--format=%(refname:short)").stdout.split(), ["dev", "main"])

    def test_f_pl_26_ac8_first_commit_repository(self):
        self.workspace("glab", repos=("docs",), empty=("docs",))
        shutil.rmtree(self.ws / "docs/.git")
        self.git(self.ws / "docs", "-c", "init.defaultBranch=master", "init", "-q")
        self.git(self.ws / "docs", "remote", "add", "origin", f"https://{GITLAB}/{self.group}/docs.git")
        result = self.approve()
        bare = self.bare("docs")
        main = self.git(bare, "rev-parse", "main").stdout.strip()
        self.assertEqual(self.git(bare, "log", "-1", "--format=%s", "main").stdout.strip(), "chore: 과제 체계 첫 커밋 (init)")
        self.assertEqual(self.git(bare, "rev-parse", "dev").stdout.strip(), main)
        self.assertEqual(self.git(bare, "symbolic-ref", "--short", "HEAD").stdout.strip(), "dev")
        self.assertIn(f"만듦 첫 커밋 docs {main[:12]}", self.lines(result))
        self.assertFalse(any(e["args"][-1].endswith(("/issues", "/merge_requests")) for e in self.writes()))
        self.workspace("glab", repos=("docs",), empty=("docs",))
        hook = self.bare("docs") / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        result = self.approve(expected=1)
        self.assertIn("실패 첫 커밋 docs", self.lines(result))
        self.assertFalse(any("repository/branches" in e["args"][-1] or "default_branch=dev" in e["args"] for e in self.writes()))
        # GitHub empty repository: git/ref and git/trees answer 409, read the same as 404
        self.workspace("gh", repos=("docs",), empty=("docs",))
        self.load_state()["gh_empty_409"] = True
        self.save_state()
        first = self.invoke()
        self.assertTrue(any(e["code"] == 409 for e in self.log()))
        self.assertIn("첫 커밋: docs: main에 파일", first.stdout)
        self.assertFalse(any(line.startswith("실패 ") for line in self.lines(first)))
        result = self.invoke("--approve", self.value(first.stdout))
        bare = self.bare("docs")
        self.assertEqual(self.git(bare, "rev-parse", "dev").stdout, self.git(bare, "rev-parse", "main").stdout)
        self.assertTrue(any(line.startswith("만듦 첫 커밋 docs ") for line in self.lines(result)))

    def test_f_pl_26_ac9_work_tree_condition(self):
        self.workspace("glab", repos=("docs", "repo-a", "repo-b"))
        (self.ws / "repo-a/README.md").write_text("zz changed\n", encoding="utf-8")
        result = self.approve()
        self.assertIn("사람 몫 repo-a: 작업 트리 정리 뒤 다시 부름 (1건)", self.lines(result))
        self.assertEqual(self.git(self.ws / "repo-a", "log", "-1", "--format=%s").stdout.strip(), "zz initial")
        self.assertTrue(any(line.startswith("만듦 issue repo-a #") for line in self.lines(result)))
        self.assertFalse(any("repo-a/merge_requests" in e["args"][-1].replace("%2F", "/") for e in self.writes()))
        joined = [" ".join(e["args"]).replace("%2F", "/") for e in self.writes()]
        for kind in ("repo-a/repository/branches", "default_branch=dev"):
            self.assertTrue(any(kind in line for line in joined), kind)
        self.assertTrue(any(line.startswith("만듦 MR repo-b !") for line in self.lines(result)))
        self.assertTrue(any(line.startswith("만듦 커밋 repo-b ") for line in self.lines(result)))
        # gh: a clean repository whose only change is the new .github/ folder is committed
        self.workspace("gh", repos=("docs", "repo-a"))
        repo = self.ws / "repo-a"
        self.invoke()
        self.git(repo, "add", "AGENTS.md", "CLAUDE.md")
        # Fixture state from before init: written without the hooks init just connected.
        self.git(repo, "-c", "core.hooksPath=", "commit", "-q", "-m", "zz agent files")
        self.git(repo, "push", "-q", "origin", "main")
        self.assertEqual({p.split("/")[0] for p in self.git(repo, "status", "--porcelain", "--untracked-files=all").stdout.split()[1::2]},
                         {".github"})
        result = self.approve()
        self.assertTrue(any(line.startswith("만듦 커밋 repo-a ") for line in self.lines(result)))
        committed = self.git(repo, "show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertIn(".github/pull_request_template.md", committed)
        self.assertTrue(all(path.startswith(".github/") for path in committed), committed)
        self.assertEqual(self.git(repo, "status", "--porcelain", "--untracked-files=all").stdout, "")
        self.assertTrue(any(line.startswith("만듦 PR repo-a #") for line in self.lines(result)))

    def test_f_pl_26_ac9_resume_on_protected_branch(self):
        # Round 2 stops at a stray change after the default branch became dev; the clone stays on main.
        self.workspace("glab", repos=("docs", "repo-a"))
        repo = self.ws / "repo-a"
        (repo / "README.md").write_text("zz changed\n", encoding="utf-8")
        result = self.approve()
        self.assertIn("사람 몫 repo-a: 작업 트리 정리 뒤 다시 부름 (1건)", self.lines(result))
        self.assertEqual(self.git(self.bare("repo-a"), "symbolic-ref", "--short", "HEAD").stdout.strip(), "dev")
        self.git(repo, "checkout", "--", "README.md")
        self.assertEqual(self.git(repo, "symbolic-ref", "--short", "HEAD").stdout.strip(), "main")
        result = self.approve()
        self.assertTrue(any(line.startswith("만듦 커밋 repo-a ") for line in self.lines(result)), self.lines(result))
        self.assertTrue(any(line.startswith("만듦 MR repo-a !") for line in self.lines(result)))
        # A branch outside protected_branches and the setup branch: no commit, the branch is named
        self.workspace("glab", repos=("docs", "repo-a"))
        repo = self.ws / "repo-a"
        self.git(repo, "switch", "-q", "-c", "topic")
        result = self.approve()
        self.assertIn("사람 몫 repo-a: 작업 트리 정리 뒤 다시 부름 (0건) 지금 branch topic", self.lines(result))
        self.assertFalse(any(line.startswith("만듦 커밋 repo-a ") for line in self.lines(result)))
        self.assertEqual(self.git(repo, "log", "-1", "--format=%s").stdout.strip(), "zz initial")


class RepeatTests(Base):
    def test_f_pl_26_ac10_run_again(self):
        self.workspace("glab", repos=("docs",))
        self.approve()
        # (a) after the writes, before the merge
        again = self.invoke()
        block = [line for line in self.lines(again) if ": " in line and line.split(":")[0] in (
            "GitLab 쓰기 계정", "GitLab 쓰기 대상", "만들 라벨", "첫 커밋", "dev 만들기", "기본 branch", "보호 branch", "셋팅 MR")]
        self.assertEqual(len(block), 3)
        self.assertRegex(block[2], rf"^셋팅 MR: docs: issue #\d+ → chore/\d+-{ACCOUNT} → MR !\d+ \(→ dev\), 파일 \d+개$")
        self.assertEqual(self.writes(), [])
        # (b) branch and MR exist
        head = self.git(self.ws / "docs", "rev-parse", "HEAD").stdout
        result = self.invoke("--approve", self.value(again.stdout))
        self.assertTrue(any(line.startswith("건너뜀 MR docs !") for line in self.lines(result)))
        self.assertFalse(any(e["args"][-1].endswith(("/issues", "/merge_requests")) for e in self.writes()))
        self.assertEqual(self.git(self.ws / "docs", "rev-parse", "HEAD").stdout, head)
        # (e) merged: nothing left
        self.merge_setup("docs")
        result = self.invoke()
        self.assertFalse(any(line.startswith("만듦 ") for line in self.lines(result)))
        self.assertNotIn("승인 값", result.stdout)
        self.assertEqual(self.writes(), [])
        # (f) protection reads refused
        self.load_state().setdefault("protect_get", {})[f"{self.group}/docs"] = 403
        self.save_state()
        result = self.invoke()
        self.assertNotIn("승인 값", result.stdout)
        self.assertIn("사람 몫 보호 docs: 호스트가 거부 (403)", self.lines(result))

    def test_f_pl_26_ac10_mr_post_failure_then_again(self):
        self.workspace("glab", repos=("docs",))
        self.state["fail"] = {f"mr {self.group}/docs": 500}
        self.save_state()
        self.assertIn("실패 MR docs", self.lines(self.approve(expected=1)))
        self.load_state()["fail"] = {}
        self.save_state()
        self.approve()
        posts = [e["args"][-1] for e in self.writes()]
        self.assertFalse(any(p.endswith("/issues") for p in posts))
        self.assertEqual(sum(p.endswith("/merge_requests") for p in posts), 1)

    def test_f_pl_26_ac10_push_rejected_then_again(self):
        self.workspace("glab", repos=("docs",))
        hook = self.bare("docs") / "hooks/pre-receive"
        hook.write_text('#!/bin/sh\nwhile read old new ref; do case "$ref" in refs/heads/chore/*) exit 1;; esac; done\n', encoding="utf-8")
        hook.chmod(0o755)
        self.assertIn("실패 push docs", self.lines(self.approve(expected=1)))
        hook.unlink()
        result = self.approve()
        self.assertTrue(any(line.startswith("만듦 MR docs !") for line in self.lines(result)))
        self.assertFalse(any(line.startswith("만듦 커밋 ") for line in self.lines(result)))
        mr = next(e for e in self.writes() if e["args"][-1].endswith("/merge_requests"))
        self.assertTrue(any(b.startswith("chore/") for b in mr["branches"]))

    def test_f_pl_26_ac11_protection_refused_and_undo(self):
        self.workspace("gh", repos=("docs",))
        self.state["protect_get"] = {f"{self.group}/docs": 403}
        self.save_state()
        first = self.invoke()
        self.assertFalse(any(line.startswith("보호 branch:") for line in self.lines(first)))
        result = self.invoke("--approve", self.value(first.stdout))
        self.assertIn("사람 몫 보호 docs: 호스트가 거부 (403)", self.lines(result))
        self.assertTrue(any(line.startswith("만듦 PR docs #") for line in self.lines(result)))
        self.workspace("glab", repos=("docs",))
        self.load_state()["fail"] = {"protect": 500}
        self.save_state()
        result = self.approve(expected=1)
        self.assertIn("실패 보호 docs", self.lines(result))
        self.assertFalse(any(e["args"][-1].endswith("/merge_requests") for e in self.writes()))
        change = next(e for e in self.writes() if "default_branch=dev" in e["args"])
        before = self.report.read_text(encoding="utf-8").splitlines()[:change["report_lines"]]
        self.assertIn("이전 값 docs: 기본 branch main; 보호 없음", before)
        undo, = [line for line in before if line.startswith("사람 몫 되돌리기 docs: ")]
        self.log_file.unlink()
        for part in undo.split(": ", 1)[1].split("; "):
            subprocess.run(["sh", "-c", part], env=self.env, check=False, capture_output=True)
        joined = [" ".join(e["args"]) for e in self.log()]
        self.assertTrue(any("-X PUT" in line and "default_branch=main" in line for line in joined))
        for branch in ("main", "dev"):
            self.assertTrue(any("-X DELETE" in line and line.endswith(f"protected_branches/{branch}") for line in joined))
        # Only git data reads take 409 as 404: a protection GET 409 is still a failure
        self.workspace("gh", repos=("docs",))
        self.load_state()["protect_get"] = {f"{self.group}/docs": 409}
        self.save_state()
        result = self.invoke(expected=None)
        self.assertTrue(any(e["code"] == 409 and e["args"][-1].endswith("/protection") for e in self.log()))
        self.assertIn("실패 보호 docs", self.lines(result))
        self.assertEqual(self.writes(), [])
        # D30: GitLab protects main on the first push after the plan; the main POST answers 409
        self.workspace("glab", repos=("docs",), empty=("docs",))
        self.load_state()["auto_protect_default"] = True
        self.save_state()
        first = self.invoke()
        self.assertIn("보호 branch: docs: main, dev", self.lines(first))
        result = self.invoke("--approve", self.value(first.stdout))
        lines = self.lines(result)
        self.assertFalse(any(line.startswith("실패 ") for line in lines), lines)
        self.assertIn("건너뜀 보호 docs main: 이미 보호됨", lines)
        self.assertIn("만듦 보호 docs dev", lines)
        posts = [e for e in self.writes() if any(arg.endswith("/protected_branches") for arg in e["args"])]
        self.assertEqual([(e["code"], "name=dev" in e["args"]) for e in posts], [(409, False), (0, True)])
        self.assertEqual(sorted(self.load_state()["protected"][f"{self.group}/docs"]), ["dev", "main"])

    def test_f_pl_26_ac12_failure_stays_in_its_repository(self):
        for failing in ("docs", "repo-b"):
            with self.subTest(failing=failing):
                self.workspace("glab", repos=("docs", "repo-a", "repo-b"))
                self.load_state()["fail"] = {f"issue {self.group}/{failing}": 500}
                self.save_state()
                head = self.git(self.ws / failing, "rev-parse", "HEAD").stdout
                result = self.approve(expected=1)
                self.assertIn(f"실패 issue {failing}", self.lines(result))
                self.assertEqual(self.git(self.ws / failing, "rev-parse", "HEAD").stdout, head)
                self.assertFalse(any(b.startswith("chore/") for b in self.git(self.bare(failing), "branch").stdout.split()))
                made = {line.split()[2] for line in self.lines(result) if line.startswith("만듦 MR ")}
                self.assertEqual(made, {"docs", "repo-a", "repo-b"} - {failing})
                self.assertNotIn("BODYMARK", result.stdout + result.stderr + self.report.read_text(encoding="utf-8"))


class CheckTests(Base):
    def ready(self):
        self.workspace("glab")
        self.approve()
        for name in ("docs", "repo-a"):
            self.merge_setup(name)

    def test_f_pl_26_ac13_check(self):
        self.ready()
        before = self.snapshot()
        self.assertEqual(self.check_run(0), ["셋팅 됨"])
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.snapshot(), before)
        stale = self.git(self.ws / "repo-a", "rev-parse", "origin/dev", check=False).stdout
        self.assertNotEqual(stale, self.git(self.bare("repo-a"), "rev-parse", "dev").stdout)
        repo = self.ws / "repo-a"
        cases = [
            (lambda: self.git(repo, "config", "--unset", "core.hooksPath"), "셋팅 안 됨 repo-a: hook 연결",
             lambda: self.git(repo, "config", "core.hooksPath", str(self.ws / "project/harness/hooks"))),
            (lambda: self.git(self.bare("repo-a"), "symbolic-ref", "HEAD", "refs/heads/main"), "셋팅 안 됨 repo-a: 기본 branch main",
             lambda: self.git(self.bare("repo-a"), "symbolic-ref", "HEAD", "refs/heads/dev")),
            (lambda: self.git(self.bare("repo-a"), "update-ref", "refs/heads/dev", "main"),
             f"셋팅 안 됨 repo-a: dev에 없음 CLAUDE.md, AGENTS.md, {', '.join(FORMS['glab'])}", None),
        ]
        for change, line, undo in cases:
            with self.subTest(line=line):
                change()
                lines = self.check_run(3)
                self.assertIn(line, lines)
                self.assertEqual(self.writes(), [])
                if undo:
                    undo()
        self.ready()
        state = self.load_state()
        state["issues"][f"{self.group}/repo-a"][0]["state"] = "open"
        state["mrs"][f"{self.group}/repo-a"][0]["state"] = "open"
        self.save_state()
        number = state["mrs"][f"{self.group}/repo-a"][0]["n"]
        self.assertIn(f"셋팅 안 됨 repo-a: 셋팅 MR merge 전 !{number}", self.check_run(3))
        self.ready()
        self.git(self.ws / "repo-a", "remote", "remove", "origin")
        self.assertIn("셋팅 안 됨 repo-a: 확인 못 함 (origin 없음)", self.check_run(3))
        self.ready()
        self.load_state()["auth"] = False
        self.save_state()
        self.assertIn("셋팅 안 됨 repo-a: 확인 못 함 (glab 인증 없음)", self.check_run(3))
        self.ready()
        (self.ws / "docs/src").mkdir()
        (self.ws / "docs/src/x.py").write_text("zz\n", encoding="utf-8")
        self.git(self.ws / "docs", "add", "src/x.py")
        self.git(self.ws / "docs", "commit", "-q", "-m", "zz")
        self.assertIn("셋팅 안 됨 docs: 문서 저장소에 구현 파일", self.check_run(3))


class HookTests(Base):
    def hooked_repo(self) -> Path:
        repo = self.root / "hooked"
        repo.mkdir()
        self.git(repo, "init", "-q", "-b", "mr-x/foo")
        config = self.root / "project.toml"
        config.write_text('[git]\nprotected_branches = ["main", "dev"]\n', encoding="utf-8")
        self.git(repo, "config", "core.hooksPath", str(PLUGIN / "harness/hooks"))
        self.git(repo, "config", "project.config", str(config))
        return repo

    def commit(self, repo: Path, env: dict | None = None):
        return subprocess.run(["git", "-C", str(repo), "commit", "-q", "--allow-empty", "-m", "zz"],
                              env=env or self.env, capture_output=True, text=True, check=False)

    def test_f_pl_26_ac14_branch_name_hook(self):
        repo = self.hooked_repo()
        self.assertEqual(self.commit(repo).returncode, 0)  # first commit
        result = self.commit(repo)
        self.assertEqual(result.returncode, 1)
        self.assertIn(HOOK_LINE.format("mr-x/foo"), result.stderr)
        for branch, code in (("feature/12-kim", 0), ("chore/3-anyone", 0), ("Feature/12-kim", 1), ("feature/12-kim/x", 1)):
            with self.subTest(branch=branch):
                self.git(repo, "switch", "-q", "-c", branch)
                self.assertEqual(self.commit(repo).returncode, code)
                self.git(repo, "switch", "-q", "mr-x/foo")
                self.git(repo, "branch", "-q", "-D", branch)
        self.git(repo, "switch", "-q", "--detach")
        self.assertEqual(self.commit(repo).returncode, 0)
        self.git(repo, "switch", "-q", "mr-x/foo")
        (repo / ".git/rebase-merge").mkdir()
        self.assertEqual(self.commit(repo).returncode, 0)

    def test_f_pl_26_ac15_python_runner(self):
        fake = self.root / "fakepy"
        fake.mkdir()
        real = sys.executable
        scripts = {
            "python3": "#!/bin/sh\nexit 9\n",
            "python": f'#!/bin/sh\ncase "$*" in *tomllib*) exit 1;; esac\nexec "{real}" "$@"\n',
            "py": f'#!/bin/sh\nshift\nexec "{real}" "$@"\n',
        }
        for name, text in scripts.items():
            (fake / name).write_text(text, encoding="utf-8")
            (fake / name).chmod(0o755)
        tools = {Path(shutil.which(name)).parent for name in ("git", "sh")}
        env = {**self.env, "PATH": os.pathsep.join([str(fake), *map(str, tools)])}
        result = subprocess.run(["sh", str(PLUGIN / "harness/py"), "-c", "print(1)"], env=env, capture_output=True, text=True)
        self.assertEqual(result.stdout.strip(), "1")
        repo = self.hooked_repo()
        self.assertEqual(self.commit(repo, env).returncode, 0)
        blocked = self.commit(repo, env)
        self.assertEqual(blocked.returncode, 1)
        self.assertIn(HOOK_LINE.format("mr-x/foo"), blocked.stderr)
        self.git(repo, "switch", "-q", "-c", "chore/1-zz")
        self.assertEqual(self.commit(repo, env).returncode, 0)
        (fake / "py").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        result = subprocess.run(["sh", str(PLUGIN / "harness/py"), "-c", "print(1)"], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 127)
        self.assertIn("Python 3.11 이상을 찾지 못함", result.stderr)
        mode = self.git(PLUGIN, "ls-files", "-s", "harness/py").stdout.split()[0]
        self.assertEqual(mode, "100755")

    def test_f_pl_26_ac16_rule_sentences(self):
        skill = (PLUGIN / "skills/init/SKILL.md").read_text(encoding="utf-8")
        for sentence in (
            "3. 1회차 출력의 쓰기 계획 줄(`쓰기 계정:`부터 `승인 값:`까지)을 사용자에게 그대로 보이고 승인을 묻는다. (표지 `S3`)",
            "5. 승인이면 `--approve <승인 값>`과 `--report <새 경로>`를 넘겨 2회차를 부른다. (표지 `S5`)",
        ):
            self.assertEqual(skill.count(sentence), 1)
        self.assertNotIn("--approve-group", skill)
        # docs/ is the plugin's own design record; specs there quote rule sentences on purpose.
        files = {path: path.read_text(encoding="utf-8") for path in PLUGIN.rglob("*.md")
                 if ".git" not in path.parts and path.relative_to(PLUGIN).parts[0] != "docs"}
        holders = [path.relative_to(PLUGIN).as_posix() for path, text in files.items() if C1 in text]
        self.assertEqual(holders, ["milestone/README.md"])
        self.assertEqual(files[PLUGIN / "milestone/README.md"].count(C1), 1)
        workflow = files[PLUGIN / "rules/git-workflow.md"]
        self.assertIn("\n## 호스트 명령\n", workflow)
        self.assertIn("\n## GitHub에서 지원하지 않는 것\n", workflow)
        self.assertNotIn("GitLab 기준이다", workflow)
        self.assertRegex(files[PLUGIN / "README.md"], r"(?m)^\| \[branch 이름 형식\]\(rules/git-workflow\.md#3-branch-이름\) \| K5 \| `하네스` \| pre-commit \|")
        result = subprocess.run(["sh", str(PLUGIN / "harness/py"), str(PLUGIN / "harness/checks/stage_read.py"), "--root", str(PLUGIN)],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("중복:", result.stdout)


class BoundaryTests(Base):
    def test_f_pl_26_ac18_boundaries(self):
        # (a) no origin
        later = "dev 만들기, 기본 branch, 보호, 셋팅 MR"
        self.workspace("glab", repos=("docs", "repo-a", "repo-b"), empty=("repo-b",))
        self.git(self.ws / "docs", "remote", "remove", "origin")
        result = self.invoke()
        self.assertIn("사람 몫 docs: origin 없음", self.lines(result))
        self.assertIn(f"사람 몫 docs: {later}", self.lines(result))
        self.assertIn(f"사람 몫 repo-a: {later}", self.lines(result))
        self.assertIn(f"사람 몫 repo-b: 첫 커밋, {later}", self.lines(result))
        self.assertNotIn("사람 몫 repo-a: origin 없음", self.lines(result))
        self.assertEqual(self.writes(), [])
        # (b) no CLI login
        self.workspace("gh", repos=("docs",))
        self.load_state()["auth"] = False
        self.save_state()
        result = self.invoke()
        self.assertIn("GitHub 조회 미확인 (gh 인증 없음)", self.lines(result))
        self.assertEqual(self.writes(), [])
        self.load_state()["auth"] = True
        self.save_state()
        # (c) protected_branches without dev
        self.workspace("glab", repos=("docs",), protected='["main"]')
        self.assertIn("protected_branches에 dev 없음", self.invoke(expected=2).stdout)
        self.assertEqual(self.log(), [])
        # (d) --check with --approve, --report or --answers
        self.workspace("glab", repos=("docs",))
        for extra in (["--approve", "x"], ["--report", str(self.root / "zz-report.txt")], ["--answers", str(self.answers)]):
            result = subprocess.run([sys.executable, str(self.ws / "project/tools/init/init.py"), "--workspace", str(self.ws),
                                     "--check", *extra], env=self.env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2, extra)
            self.assertFalse((self.root / "zz-report.txt").exists())
        # (e) default branch change refused
        self.workspace("glab", repos=("docs",))
        self.load_state()["fail"] = {"default": 403}
        self.save_state()
        result = self.approve(expected=1)
        self.assertIn("실패 기본 branch docs", self.lines(result))
        self.assertFalse(any(e["args"][-1].endswith(("protected_branches", "merge_requests")) for e in self.writes()))
        # (f) the Plugin repository in repos
        self.workspace("glab", repos=("docs",), plugin_in_repos=True)
        clone = self.ws / "project"
        before = (self.git(clone, "rev-parse", "HEAD").stdout, self.git(clone, "for-each-ref").stdout)
        result = self.approve()
        self.assertFalse(any("/project" in e["args"][-1].replace("%2F", "/") for e in self.log()))
        self.assertEqual((self.git(clone, "rev-parse", "HEAD").stdout, self.git(clone, "for-each-ref").stdout), before)
        self.assertEqual(self.git(clone, "status", "--porcelain").stdout, "")
        self.assertFalse(any(line.startswith("만듦 project/") for line in self.lines(result)))


class SuiteTests(unittest.TestCase):
    def test_f_pl_26_ac19_f_pl_24_suite_passes(self):
        result = subprocess.run(
            ["sh", str(PLUGIN / "harness/py"), "-m", "unittest", "harness.tests.test_f_pl_24"],
            cwd=PLUGIN, capture_output=True, text=True, check=False, timeout=1800,
        )
        self.assertEqual(result.returncode, 0, result.stderr[-3000:])


if __name__ == "__main__":
    unittest.main()
