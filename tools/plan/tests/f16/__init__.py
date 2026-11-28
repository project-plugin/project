"""F-PL-16·18 합성 GitLab과 기본 branch를 만드는 테스트 도구."""

import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase


PLAN = Path(__file__).resolve().parents[2] / "plan.py"
CLIENT = Path(__file__).parent / "fake_client.py"
HOST = "git.example.invalid"
GROUP = "sample/sandbox"
PROJECT = "projects/sample%2Fsandbox%2Fmanual"
MILESTONES = "groups/sample%2Fsandbox/milestones"
ISSUES = PROJECT + "/issues"
PLAN_PATH = "docs/plans/synthetic.toml"
TODAY = "2032-04-01"
START = "2032-04-03"
DUE = "2032-04-12"
OLD = "2032-04-10"
NEW = "2032-04-17"
TOKEN = "qa-gitlab-token-0001"
CONFIRM = "합성 변경 승인"
REVIEW = "meetings/synthetic-split.md"
PERIOD = f"{START}~{DUE}"
OLD_PERIOD = f"{START}~{OLD}"
LEDGER = (
    "<!--\r\n원장 형식: 1\r\n### 계획 변경\r\n-->\r\n"
    "원장 형식: 2\r\n갱신: 2032-03-30T01:00:00Z\r\n\r\n"
    "## 계획\r\n### 계획 변경\r\n\r\n변경 기록\r\n\r\n"
    "| 날짜 | 무엇 | 사용자 문구 | 기록 |\r\n| --- | --- | --- | --- |\r\n"
    "\r\n## 일감\r\n\r\n| 가상 |\r\n| --- |\r\n| 유지 |\r\n"
)
PHASES = (
    {"id": "P1", "kind": "milestone", "name": "합성 첫 일정", "planned": "2032-03-15", "status": "confirmed"},
    {"id": "EX", "kind": "external", "name": "합성 외부 검토", "planned": "2032-04-02"},
    {"id": "P2", "kind": "milestone", "name": "합성 다음 일정", "planned": "2032-04-30",
     "adjusted": "2032-05-01", "status": "assumed"},
    {"id": "P3", "kind": "milestone", "name": "합성 마지막 일정", "planned": "2032-05-30", "status": "assumed"},
)


def package(slug="demo-alpha", *, start=START, due=DUE, milestone="P2", **fields):
    return {"slug": slug, "name": "합성 작업", "start": start, "due": due, "milestone": milestone, **fields}


def milestone(title="demo-alpha", *, id=201, start=START, due=DUE, state="active"):
    return {
        "id": id, "iid": id + 1000, "group_id": 801, "title": title, "description": "합성 마일스톤",
        "state": state, "created_at": "2032-03-12T04:05:06.000+09:00",
        "updated_at": "2032-03-13T04:05:06.000+09:00", "start_date": start, "due_date": due,
        "expired": False, "web_url": f"https://{HOST}/groups/{GROUP}/-/milestones/{id + 1000}",
    }


def ledger(mid=201, *, iid=501, description=LEDGER):
    return {
        "iid": iid, "state": "closed", "labels": ["docs", "ledger"],
        "milestone": {"id": mid, "title": "합성 제목"}, "description": description,
    }


def add_change(text, what):
    return text.replace(
        "| --- | --- | --- | --- |\r\n",
        f"| --- | --- | --- | --- |\r\n| {TODAY} | {what} | {CONFIRM} | 합성 기록 |\r\n",
        1,
    )


def open_item(id="O-1", *, kind="결정", rows=()):
    return {"id": id, "kind": kind, "rows": list(rows), "question": "합성 질문", "asked": TODAY}


def write_plan(packages, *, history=((),), opened=(), confirm=CONFIRM):
    version = len(history)
    tables = {
        "phases": PHASES, "work_packages": packages, "open": opened,
        "history": [
            {"version": index, "date": TODAY, "summary": "합성 판", "changed": list(changed),
             "confirm": confirm}
            for index, changed in enumerate(history, 1)
        ],
    }
    source = [
        f'format = 1\nplan_format = 1\nversion = {version}\nupdated = "{TODAY}"',
        '[project]\nstart = "2032-01-01"\nend = "2032-12-31"',
    ]
    for table, rows in tables.items():
        for row in rows:
            source.append(f"[[{table}]]\n" + "\n".join(
                f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in row.items()
            ))
    return "\n\n".join(source) + "\n"


class Sandbox(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.docs = self.root / "docs"
        self.docs.mkdir()
        self.settings = self.docs / "project.toml"
        self.plan_file = self.root / PLAN_PATH
        self.plan_file.parent.mkdir()
        self.state_file = self.root / "state.json"
        self.calls_file = self.root / "calls.jsonl"
        self.user_file = self.root / ".config/project/user.toml"
        self.user_file.parent.mkdir(parents=True)
        launcher = (
            '#!/bin/sh\nexec "$PLAN_TEST_PYTHON" "$PLAN_TEST_CLIENT" "$0" "$@"\n'
        )
        for name in ("glab", "security"):
            path = self.root / name
            path.write_text(launcher, encoding="utf-8")
            path.chmod(0o700)
        self.env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin",
            "HOME": str(self.root), "LANG": "en_US.UTF-8",
            "PLAN_GLAB": str(self.root / "glab"), "PLAN_SECURITY": str(self.root / "security"),
            "PLAN_TEST_PYTHON": sys.executable, "PLAN_TEST_CLIENT": str(CLIENT),
            "PLAN_TEST_STATE": str(self.state_file), "PLAN_TEST_CALLS": str(self.calls_file),
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_ALLOW_PROTOCOL": "",
        }
        self.settings.write_text(
            f'[git]\nhost = "{HOST}"\ngroup = "{GROUP}"\nledger_repo = "manual"\n'
            f'[plan]\nfile = "{PLAN_PATH}"\n',
            encoding="utf-8",
        )
        self.git("init", "-b", "main")
        self.git("config", "user.name", "synthetic")
        self.git("config", "user.email", "synthetic@example.invalid")
        self.git("config", "project.config", str(self.settings))
        self.seed()

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.docs), *args], env=self.env, capture_output=True,
            check=True, text=True, encoding="utf-8",
        ).stdout.strip()

    def commit(self, source, *, merged=True, files=None):
        self.plan_file.write_text(source, encoding="utf-8")
        for name, value in (files or {}).items():
            path = self.docs / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value, encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "--allow-empty", "-m", "합성 계획")
        sha = self.git("rev-parse", "HEAD")
        if merged:
            self.git("update-ref", "refs/remotes/origin/main", sha)
        return sha[:7]

    def seed(self, milestones=(), ledgers=(), **extras):
        self.state_file.write_text(
            json.dumps({"milestones": list(milestones), "ledgers": list(ledgers), **extras}),
            encoding="utf-8",
        )

    def state(self):
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def clear_calls(self):
        self.calls_file.unlink(missing_ok=True)

    def calls(self):
        if not self.calls_file.exists():
            return []
        with self.calls_file.open(encoding="utf-8") as stream:
            return [json.loads(line) for line in stream]

    def writes(self):
        return [call for call in self.calls() if call.get("method") in {"POST", "PUT"}]

    def command(self, *args, code=0, explicit_config=True):
        command = [sys.executable, str(PLAN)]
        if explicit_config:
            command.extend(["--config", str(self.settings)])
        result = subprocess.run(
            [*command, *args], cwd=self.docs, env=self.env, capture_output=True,
            encoding="utf-8", check=False,
        )
        self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
        self.assertEqual(result.stderr, "")
        self.assertNotIn(TOKEN, result.stdout)
        return result.stdout.splitlines()

    def gitlab(self, mode, *args, code=0, today=TODAY, **options):
        return self.command("gitlab", mode, "--today", today, *args, code=code, **options)

    def assertLedgerUpdate(self, description, old, what, sha, confirm=CONFIRM):
        timestamp = r"(?m)^갱신: \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\r$"
        prior = re.search(timestamp, old)
        self.assertIsNotNone(prior)
        restored, count = re.subn(timestamp, prior[0], description)
        self.assertEqual(count, 1)
        line = f"| {TODAY} | {what} | {confirm} | {PLAN_PATH}@{sha} |\r\n"
        self.assertEqual(restored.count(line), 1)
        self.assertEqual(restored.replace(line, "", 1), old)
