"""F-PL-25의 설치·해제 동작을 합성 저장소에서 확인한다."""

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
INSTALL = PROJECT / "harness" / "install.py"
HOOKS = (INSTALL.parent / "hooks").resolve()
HOOKS_KEY = "core.hooksPath"
PREVIOUS_HOOKS_KEY = "project.previousHooksPath"
MANIFESTS = (".claude-plugin/plugin.json", ".codex-plugin/plugin.json")


def version_keys(value):
    if isinstance(value, dict):
        return int("version" in value) + sum(version_keys(item) for item in value.values())
    if isinstance(value, list):
        return sum(version_keys(item) for item in value)
    return 0


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.workspace = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.config = self.workspace / "docs" / "project.toml"
        self.config.parent.mkdir()
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, LC_ALL="C")

    def run_command(self, *args):
        return subprocess.run(args, env=self.env, capture_output=True, text=True, encoding="utf-8")

    def git(self, repo, *args):
        return self.run_command("git", "-C", str(repo), *args)

    def set_config(self, repo, key, value):
        self.assert_success(self.git(repo, "config", "--local", key, value))

    def assert_value(self, repo, key, value):
        result = self.git(repo, "config", "--local", "--get", key)
        if value is None:
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(result.stdout, "")
        else:
            self.assert_success(result)
            self.assertEqual(result.stdout, value + "\n")

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def make_repos(self, *names):
        self.config.write_text(f"[workspace]\nrepos = {json.dumps(names)}\n", encoding="utf-8")
        repos = [self.workspace / name for name in names]
        for repo in repos:
            self.assert_success(self.git(self.workspace, "init", "-q", str(repo)))
        return repos

    def install(self, *args, script=INSTALL):
        return self.run_command(sys.executable, str(script), str(self.config), *args)

    def test_f_pl_25_ac1_config_failure_continues_to_next_repo(self):
        if os.getuid() == 0:
            self.skipTest("root can write to .git despite chmod 555")
        failed, working = self.make_repos("zz-failed", "zz-working")
        git_dir = failed / ".git"
        original_mode = stat.S_IMODE(git_dir.stat().st_mode)
        git_dir.chmod(0o555)
        try:
            result = self.install()
        finally:
            git_dir.chmod(original_mode)

        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("could not lock config file", result.stderr)
        self.assertIn("Permission denied", result.stderr)
        self.assertIn(f"실패: {failed.name} ", result.stdout)
        connected = [line for line in result.stdout.splitlines() if line.startswith("연결:")]
        self.assertEqual(connected, [f"연결: {working.name} -> {HOOKS.as_posix()}"])
        self.assert_value(failed, HOOKS_KEY, None)
        self.assert_value(working, HOOKS_KEY, HOOKS.as_posix())
        self.assert_value(working, "project.config", self.config.as_posix())

    # F-PL-24 project-start(1.3.0): 명시·빈·전역·다른 복사본 경로는 교체하지 않고 보류한다(F-PL-24-AC19가 대체).
    # 예전에는 경로를 보관만 하고 바꿔서, 설치하는 순간 기존 pre-push의 차단이 사라졌다.
    def assert_held(self, result, *names):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for name in names:
            self.assertIn(f"보류: {name} (", result.stdout)

    def test_f_pl_25_ac2_explicit_paths_held_unset_installed_and_restored(self):
        originals = ["/zz/old", None, "/zz/other/harness/hooks", ""]
        repos = self.make_repos("zz-old", "zz-unset", "zz-other", "zz-empty")
        for repo, original in zip(repos, originals):
            if original is not None:
                self.set_config(repo, HOOKS_KEY, original)

        for _ in range(2):
            self.assert_held(self.install(), "zz-old", "zz-other", "zz-empty")
            for repo, original in zip(repos, originals):
                expected = HOOKS.as_posix() if original is None else original
                self.assert_value(repo, HOOKS_KEY, expected)
                self.assert_value(repo, "project.config", self.config.as_posix() if original is None else None)
                self.assert_value(repo, PREVIOUS_HOOKS_KEY, "null" if original is None else None)

        self.assert_held(self.install("--remove"), "zz-old", "zz-other")
        for repo, original in zip(repos, originals):
            self.assert_value(repo, HOOKS_KEY, original)
            self.assert_value(repo, PREVIOUS_HOOKS_KEY, None)
            self.assert_value(repo, "project.config", None)

    def test_f_pl_25_ac2_global_value_held_not_copied_to_local(self):
        repo, = self.make_repos("zz-global")
        self.env["GIT_CONFIG_GLOBAL"] = str(self.workspace / "zz-global.gitconfig")
        self.assert_success(self.git(repo, "config", "--global", HOOKS_KEY, "/zz/global"))

        self.assert_held(self.install(), "zz-global")
        self.assert_value(repo, HOOKS_KEY, None)
        self.assert_value(repo, PREVIOUS_HOOKS_KEY, None)

    def test_f_pl_25_ac2_skip_saving_same_hooks_real_path(self):
        repo, = self.make_repos("zz-same")
        try:
            (repo / "zz-link").symlink_to(HOOKS, target_is_directory=True)
        except OSError:  # Windows에서 symlink 권한이 없으면 junction(권한 불필요)으로 같은 실제 경로를 만든다.
            import _winapi
            _winapi.CreateJunction(str(HOOKS), str(repo / "zz-link"))
        self.set_config(repo, HOOKS_KEY, "./zz-link")

        self.assert_success(self.install())
        self.assert_value(repo, PREVIOUS_HOOKS_KEY, None)
        self.assert_success(self.install("--remove"))
        self.assert_value(repo, HOOKS_KEY, None)

    def test_f_pl_25_ac2_reinstall_from_another_copy_held(self):
        repo, = self.make_repos("zz-moved")
        self.assert_success(self.install())

        new_install = self.workspace / "zz-copy" / "harness" / "install.py"
        new_hooks = new_install.parent / "hooks"
        new_hooks.mkdir(parents=True)
        shutil.copyfile(INSTALL, new_install)
        shutil.copytree(INSTALL.parent / "checks", new_install.parent / "checks")
        shutil.copytree(PROJECT / "tools" / "init", self.workspace / "zz-copy" / "tools" / "init")
        self.assert_held(self.install(script=new_install), "zz-moved")
        self.assert_value(repo, HOOKS_KEY, HOOKS.as_posix())
        self.assert_success(self.install("--remove"))
        self.assert_value(repo, HOOKS_KEY, None)

    def test_f_pl_25_ac2_remove_without_backup_unsets_legacy_hooks(self):
        repo, = self.make_repos("zz-legacy")
        self.set_config(repo, HOOKS_KEY, HOOKS.as_posix())
        self.set_config(repo, "project.config", self.config.as_posix())

        self.assert_success(self.install("--remove"))
        self.assert_value(repo, HOOKS_KEY, None)
        self.assert_value(repo, "project.config", None)
        self.assert_success(self.install("--remove"))

    def test_f_pl_25_ac3_manifests_and_marketplace(self):
        result = self.git(PROJECT, "grep", "-c", "-F", '"version": "1.4.0"', "--", *MANIFESTS)
        self.assert_success(result)
        self.assertCountEqual(result.stdout.splitlines(), [f"{path}:1" for path in MANIFESTS])
        marketplace = PROJECT / ".claude-plugin" / "marketplace.json"
        self.assertTrue(marketplace.is_file())
        self.assertEqual(version_keys(json.loads(marketplace.read_text(encoding="utf-8"))), 0)
