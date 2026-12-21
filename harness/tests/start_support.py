"""project-start 시험 공용 도구 (F-PL-24·F-PL-26 project-start). 합성 값만 쓴다.

수락 시험 준비 도구(project_start_fixture.py)와 같은 함수로 격리한 과제를 만든다. 그래서 자동 시험과 QA가
같은 대역(합성 HTTPS 전송 git-remote-https, 합성 glab)을 쓰고, 실제 네트워크·사용자 설정에는 닿지 않는다.
"""

from __future__ import annotations

import contextlib
import importlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
PLUGIN = TESTS.parents[1]
sys.path.insert(0, str(TESTS))
import project_start_fixture as fixture  # noqa: E402

HOOKS = (PLUGIN / "harness/hooks").resolve()
BRANCH = "feature/12-demo"
REF = f"refs/heads/{BRANCH}"
ZERO = "0" * 40


class StartCase(unittest.TestCase):
    """새 합성 과제 하나(setUp마다). kind=push는 docs·api 모두 복제, start는 docs만."""

    kind = "push"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.x = Path(tmp.name).resolve() / "x"
        fixture.build(self.x, self.kind)
        self.env = fixture.process_env(self.x)
        self.ws = self.x / "workspace"
        self.docs, self.api = self.ws / "docs", self.ws / "api"
        self.config = self.docs / "project.toml"
        self.plan = self.docs / "plans/first.md"
        self.bare = self.x / "api.git"

    # ---------------------------------------------------------------- 실행
    def run_cmd(self, args, cwd=None, env=None, stdin=None, timeout=120):
        return subprocess.run([str(arg) for arg in args], cwd=cwd, env={**self.env, **(env or {})}, input=stdin,
                              capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
                              timeout=timeout)

    def git(self, repo, *args, check=True, env=None):
        result = self.run_cmd(["git", "-C", repo, *args], env=env)
        if check and result.returncode:
            self.fail(f"git {' '.join(args)}: {result.stderr}")
        return result

    def py(self, script, *args, cwd=None, env=None, stdin=None):
        return self.run_cmd([sys.executable, PLUGIN / script, *args], cwd=cwd, env=env, stdin=stdin)

    def install(self, *args):
        return self.py("harness/install.py", self.config, *args)

    def verify(self, *args, cwd=None, plan=None):
        """verify_push.py. 진행 줄은 stdout, 거부·승인 안내는 stderr라서 둘을 이어 stdout에 둔다."""
        result = self.py("harness/verify_push.py", "--repo", "api", "--plan", plan or self.plan, *args, cwd=cwd or self.api)
        result.stdout += result.stderr
        return result

    def init(self, *args):
        return self.py("tools/init/init.py", "--workspace", self.ws, *args)

    def answers(self, *args):
        return self.init("--answers", self.x / "answers.toml", *args)

    def pre_push(self, line: str, remote="origin", url=fixture.URLS["api"], repo=None):
        """설치된 pre-push를 Git과 같은 인자·표준 입력으로 직접 부른다(전송 없이 경계만 본다)."""
        return self.run_cmd(["sh", HOOKS / "pre-push", remote, url], cwd=repo or self.api, stdin=line)

    def push(self, refspec=f"HEAD:{REF}", *extra, repo=None, env=None):
        return self.run_cmd(["git", "-C", repo or self.api, *extra, "push", "origin", refspec], env=env)

    # ---------------------------------------------------------------- 상태
    def config_value(self, repo, key):
        result = self.git(repo, "config", "--local", "--get", key, check=False)
        return result.stdout.strip() if result.returncode == 0 else None

    def local_config(self, repo) -> str:
        return self.git(repo, "config", "--local", "--list").stdout

    def head(self, repo=None) -> str:
        return self.git(repo or self.api, "rev-parse", "HEAD").stdout.strip()

    def remote_sha(self, ref=REF) -> str | None:
        result = self.run_cmd(["git", "--git-dir", self.bare, "rev-parse", "--verify", "-q", ref])
        return result.stdout.strip() if result.returncode == 0 else None

    def verify_log(self) -> list[str]:
        return (self.x / "verify.log").read_text(encoding="utf-8").splitlines()

    def wire(self) -> list[str]:
        return (self.x / "transport.log").read_text(encoding="utf-8").splitlines()

    def mode(self, value: str):
        (self.x / "mode").write_text(f"{value}\n", encoding="utf-8")

    def set_config(self, old: str, new: str):
        text = self.config.read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.config.write_text(text.replace(old, new), encoding="utf-8", newline="\n")

    # ---------------------------------------------------------------- 흐름
    def work(self, message="[#12] feat: 첫 작업", branch=BRANCH) -> str:
        if self.git(self.api, "symbolic-ref", "-q", "--short", "HEAD", check=False).stdout.strip() != branch:
            self.git(self.api, "switch", "-q", "-c", branch)
        self.git(self.api, "commit", "-q", "--allow-empty", "-m", message)
        return self.head()

    def installed(self):
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def approved(self) -> str:
        """설치·작업 커밋·명령 승인과 첫 검증까지. 반환은 검증한 SHA."""
        self.installed()
        sha = self.work()
        result = self.verify("--approve-command", "sh qa-verify.sh")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return sha

    @contextlib.contextmanager
    def in_process(self, module_dir: str, module: str, argv: list[str]):
        """도구를 이 프로세스에서 부른다(실패 주입용). 격리한 환경·인자로 바꾼 뒤 새로 읽는다.

        init.py는 읽는 순간 Path.home()으로 개인 설정 위치를 정하므로, 실제 사용자 폴더를 가리키지 않게
        환경을 바꾼 다음에 모듈을 다시 읽는다.
        """
        path = str(PLUGIN / module_dir)
        if path not in sys.path:
            sys.path.insert(0, path)
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(sys, "argv", [module, *argv]):
            sys.modules.pop(module, None)
            yield importlib.import_module(module)
            sys.modules.pop(module, None)


@contextlib.contextmanager
def captured():
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        yield buffer
