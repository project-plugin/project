import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cli import make_cli  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
COMMAND = ROOT / "harness" / "checks" / "model_call.py"
CONFIG = """[roles]
challenger = {tool="codex",model="codex-review",effort="high"}
frontend = {tool="codex",model="codex-fe",effort="medium"}
tech_lead = {model="claude-approved",alias="opus"}
code_review = {model="claude-expert",alias="fable"}
"""


class ModelCallTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.area = Path(temporary.name).resolve()
        self.config = self.area / ".config" / "project" / "models.toml"
        self.config.parent.mkdir(parents=True)
        self.config.write_text(CONFIG, encoding="utf-8")
        self.cwd = self.area / "bundle"
        self.cwd.mkdir()
        (self.cwd / "copies.txt").touch()
        # Windows의 Path.home()은 USERPROFILE을 본다. 실제 사용자 설정을 읽지 않게 함께 격리한다.
        self.env = dict(os.environ, HOME=str(self.area), USERPROFILE=str(self.area),
                        PATH=str(self.area) + os.pathsep + os.defpath)
        self.invocations = self.area / "invocations.jsonl"
        stub = self.area / "codex_source.py"
        stub.write_text(""
                        "import json, os, sys\n"
                        f"with open({str(self.invocations)!r}, 'a') as stream:\n"
                        "    print(json.dumps({'argv': sys.argv[1:], 'cwd': os.getcwd()}), file=stream)\n"
                        "if sys.stdin.read() == 'synthetic failure':\n"
                        "    print('partial opinion')\n"
                        "    sys.stderr.write('synthetic failure')\n"
                        "    sys.exit(42)\n"
                        "print('OK')\n", encoding="utf-8")
        make_cli(self.area, "codex", stub)  # Windows에서도 실제 codex가 아니라 대역이 불리게 실행 파일로 만든다

    def call(self, *args, payload=""):
        return subprocess.run([sys.executable, str(COMMAND), *args], env=self.env, input=payload,
                              text=True, capture_output=True, check=False)

    def hook(self, description, model="fable", agent="project:council-isolated"):
        event = {"hook_event_name": "PreToolUse", "tool_name": "Agent", "tool_input": {
            "subagent_type": agent, "description": description, "model": model}}
        result = self.call("claude-hook", payload=json.dumps(event))
        self.assertEqual(result.returncode, 0, result.stderr)
        if not result.stdout:
            return None
        output = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(output["permissionDecision"], "deny")
        return output["permissionDecisionReason"]

    def launch(self, role, round_id="r1", payload=""):
        path = self.area / f"{role}-{round_id}.jsonl"
        result = self.call("run-codex", role, "--cwd", str(self.cwd), "--round", round_id,
                           "--record", str(path), payload=payload)
        events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        return result, events

    def test_rejects_incident_calls_and_cannot_omit_role_for_configured_users(self):
        for description in ("Stage1 challenger review r1", "Stage1 challenger review r2",
                            "Design review plan change (FE)", "Design review r2 plan change (FE)",
                            "[project-role:bad] review"):
            with self.subTest(description=description):
                self.assertTrue(self.hook(description))
        for role in ("challenger", "frontend"):
            for agent in ("project:council-isolated", "project:council-member"):
                with self.subTest(role=role, agent=agent):
                    self.assertIn("codex", self.hook(f"[project-role:{role}] review", agent=agent))
        self.assertFalse(self.invocations.exists())

    def test_claude_alias_and_id_are_allowed_for_matching_role(self):
        for role, model in (("reviewer", "fable"), ("code_review", "claude-expert"),
                            ("tech-lead", "opus"), ("qa_judge", "opus")):
            self.assertIsNone(self.hook(f"[project-role:{role}] review", model))
        self.assertTrue(self.hook("[project-role:tech_lead] review", "fable"))
        self.assertTrue(self.hook("[project-role:code_review] review", "inherit"))

    def test_non_project_agent_and_legacy_config(self):
        self.config.write_text("[roles", encoding="utf-8")
        self.assertIsNone(self.hook("research", agent="general-purpose"))
        self.assertIn("models.toml", self.hook("[project-role:frontend] review"))
        self.config.write_text("[tiers]\nhigh = []\n", encoding="utf-8")
        self.assertIsNone(self.hook("legacy review"))
        self.assertTrue(self.hook("legacy review", None))
        self.assertTrue(self.hook("[project-role:frontend invalid"))

    def test_first_and_second_rounds_use_assigned_models(self):
        expected = []
        for role, model in (("challenger", "codex-review"), ("frontend", "codex-fe")):
            for round_id in ("r1", "r2"):
                result, events = self.launch(role, round_id)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(events[0]["round"], round_id)
                self.assertEqual(events[0]["assignment"]["model"], model)
                self.assertIsNone(events[0]["fallback"])
                self.assertEqual(events[1]["invoked_model"], model)
                self.assertIsNone(events[1]["actual_model"])
                expected.append(model)
        rows = [json.loads(line) for line in self.invocations.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), len(expected))
        for row, model in zip(rows, expected):
            self.assertEqual(row["argv"][row["argv"].index("-m") + 1], model)
            self.assertEqual(row["argv"][row["argv"].index("--sandbox") + 1], "read-only")
            self.assertEqual(row["cwd"], str(self.cwd))

    def test_failure_has_no_fallback_and_records_no_prompt_or_error_body(self):
        result, events = self.launch("frontend", payload="synthetic failure")
        self.assertEqual(result.returncode, 42)
        self.assertEqual(events[-1]["status"], "cli_failed")
        self.assertIsNone(events[-1]["actual_model"])
        self.assertNotIn("synthetic failure", str(events))
        self.assertEqual(len(self.invocations.read_text(encoding="utf-8").splitlines()), 1)

    def test_role_mismatch_and_missing_bundle_cannot_start_codex(self):
        result, events = self.launch("tech-lead")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(events[-1]["status"], "not_run")
        (self.cwd / "copies.txt").unlink()
        result, events = self.launch("challenger")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(events[-1]["status"], "not_run")
        self.assertFalse(self.invocations.exists())

    def test_invalid_config_records_failure_without_invocation(self):
        self.config.write_text("[roles", encoding="utf-8")
        result, events = self.launch("frontend")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(events[0]["status"], "not_run")
        self.assertEqual(events[0]["role"], "frontend")
        self.assertEqual(events[0]["round"], "r1")
        self.assertFalse(self.invocations.exists())

    def test_output_collision_preserves_original(self):
        output = self.area / "opinion.md"
        output.write_text("First opinion", encoding="utf-8")
        result = self.call("run-codex", "frontend", "--cwd", str(self.cwd), "--round", "r1",
                           "--record", str(self.area / "output.jsonl"), "--output", str(output))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output.read_text(encoding="utf-8"), "First opinion")
        self.assertFalse(self.invocations.exists())

    def test_cli_failure_does_not_publish_partial_opinion(self):
        output = self.area / "opinion.md"
        record = self.area / "failed.jsonl"
        result = self.call("run-codex", "frontend", "--cwd", str(self.cwd), "--round", "r1",
                           "--record", str(record), "--output", str(output), payload="synthetic failure")
        self.assertEqual(result.returncode, 42)
        self.assertFalse(output.exists())
        self.assertIn("cli_failed", record.read_text(encoding="utf-8"))

    def test_resolve_records_configuration_errors(self):
        for index, setting in enumerate(("[roles", CONFIG.replace('"codex"', '"codxe"'))):
            with self.subTest(index=index):
                self.config.write_text(setting, encoding="utf-8")
                record = self.area / f"assignment-{index}.jsonl"
                result = self.call("resolve", "frontend", "--round", "r1", "--record", str(record))
                self.assertEqual(result.returncode, 2)
                event = json.loads(record.read_text(encoding="utf-8"))
                self.assertEqual(event["status"], "not_run")
                self.assertEqual(event["role"], "frontend")
                self.assertEqual(event["round"], "r1")
                self.assertFalse(self.invocations.exists())

    def test_duplicate_record_does_not_overwrite_or_launch(self):
        result, original = self.launch("frontend")
        self.assertEqual(result.returncode, 0)
        result, final = self.launch("frontend")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(original, final)
        self.assertEqual(len(self.invocations.read_text(encoding="utf-8").splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
