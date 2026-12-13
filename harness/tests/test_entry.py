"""The host reads natural language. Test its typed handoff at the real CLI boundary."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]


class Entry(unittest.TestCase):
    def entry(self, goal, mode="auto", *, invalid=False, **fields):
        msg = dict(goal=goal, mode=mode, **fields)
        result = subprocess.run(
            [sys.executable, ROOT / "tools/sessions/cli.py", "entry", "-"],
            input=json.dumps(msg),
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2 if invalid else 0, result.stderr)
        if invalid:
            self.assertEqual(result.stdout, "")
            return
        data = json.loads(result.stdout)
        self.assertEqual(data["mode"], mode)
        self.assertEqual("skill" in data, data["action"] == "skill")
        if "skill" in data:
            self.assertTrue((ROOT / "skills" / data["skill"] / "SKILL.md").is_file())
        return data

    def test_ac01_read_overrides_setup_resume_and_approval(self):
        for goal in (
            "setup",
            "integration",
            "change",
            "resume",
            "mechanical",
            "plan",
            "mockup",
            "close",
        ):
            self.assertEqual(
                self.entry(
                    goal,
                    "read",
                    explicit=True,
                    finished=True,
                    stage=2,
                    design_ref="notes#8",
                ),
                dict(action="answer", mode="read"),
            )

    def test_ac01_user_authority(self):
        for mode in ("auto", "consult"):
            self.assertEqual(
                self.entry(
                    "change", mode, decision=True, stage=2, design_ref="notes#8"
                )["action"],
                "wait",
            )
            self.assertEqual(
                self.entry("change", mode, stage=2)["reason"], "설계 승인 대기"
            )
            self.assertEqual(
                self.entry("design", mode, stage=1)["reason"], "착수 승인 대기"
            )
            self.assertEqual(
                self.entry("close", mode, stage=8, design_ref="notes#8")["action"],
                "wait",
            )

    def test_ac02_resume(self):
        self.assertEqual(self.entry("resume")["action"], "wait")
        self.assertEqual(
            self.entry("resume", candidates=["filter-ui"]),
            dict(action="skill", skill="milestone", slug="filter-ui", mode="auto"),
        )
        options = ["filter-ui", "filter-csv"]
        self.assertEqual(
            self.entry("resume", candidates=options)["candidates"], options
        )
        self.entry("resume", candidates=["../oops"], invalid=True)

    def test_ac02_single_requests(self):
        for goal, skill in {
            "plan": "plan",
            "brief": "brief",
            "debate": "council",
            "mockup": "ui-mockup",
        }.items():
            self.assertEqual(self.entry(goal)["skill"], skill)
        self.assertEqual(self.entry("mechanical")["action"], "git-workflow")
        self.assertEqual(self.entry("setup", explicit=True)["skill"], "init")
        self.assertEqual(self.entry("setup")["action"], "wait")
        for flags in (
            dict(finished=True),
            dict(explicit=True),
            dict(explicit=True, finished=True, stage=7),
        ):
            self.assertEqual(self.entry("integration", **flags)["action"], "wait")
        self.assertEqual(
            self.entry("integration", explicit=True, finished=True)["skill"],
            "integration-test",
        )

    def test_ac02_verified_stage(self):
        self.assertEqual(self.entry("change")["skill"], "intake")
        self.assertEqual(
            self.entry("design", stage=1, start_ref="notes#4", drafting=True)["skill"],
            "design",
        )
        for stage in range(2, 8):
            self.assertEqual(
                self.entry("change", stage=stage, design_ref="notes#8")["skill"], "run"
            )
        self.assertEqual(
            self.entry("design", stage=2, design_ref="notes#8")["action"], "wait"
        )
        self.assertEqual(
            self.entry("close", stage=8, design_ref="notes#8", ready_ref="gate.log")[
                "skill"
            ],
            "close",
        )

    def test_ac01_reject_unknown_or_ambiguous_input(self):
        for fields in [
            dict(stage=True),
            dict(stage=10),
            dict(approved=True),
            dict(design_ref="미확인"),
            dict(design_ref=True),
            dict(drafting="true"),
            dict(decision="false"),
            dict(mode="skip"),
        ]:
            self.entry("change", invalid=True, **fields)
        self.entry("unknown", invalid=True)
        self.entry([], invalid=True)

    def test_ac01_pending_design_cannot_restart(self):
        for data in (
            {},
            {"drafting": False},
            {"drafting": True, "design_ref": "notes#8"},
        ):
            result = self.entry("change", stage=1, start_ref="notes#4", **data)
            self.assertEqual(result["action"], "wait")
        question = "기존 값을 유지할까요, 새 기본값을 적용할까요?"
        self.assertEqual(
            self.entry("change", "consult", decision=True, question=question)["reason"],
            question,
        )

    def test_ac01_missing_goal(self):
        result = subprocess.run(
            [sys.executable, ROOT / "tools/sessions/cli.py", "entry", "-"],
            text=True,
            input='{"mode":"auto"}',
            capture_output=True,
        )
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertNotIn("Traceback", result.stderr)

    def test_ac01_pending_intake_does_not_restart(self):
        self.assertEqual(self.entry("change", stage=0)["reason"], "착수 승인 대기")
        self.assertEqual(
            self.entry("change", stage=0, drafting=True)["skill"], "intake"
        )
        self.assertEqual(
            self.entry("change", stage=0, drafting=True, start_ref="notes#4")["action"],
            "wait",
        )

    def test_ac02_same_work_from_two_sources(self):
        self.assertEqual(
            self.entry("resume", candidates=["filter-ui", "filter-ui"])["slug"],
            "filter-ui",
        )

    def test_ac01_missing_stage_with_prior_evidence_is_not_new(self):
        for field in ("start_ref", "design_ref", "ready_ref"):
            self.assertEqual(
                self.entry("change", **{field: "notes#8"})["action"], "wait"
            )
        self.entry("change", stage=2, design_ref="", invalid=True)
