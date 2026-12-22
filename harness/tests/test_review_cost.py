"""간소화 경로와 고정 검수의 회귀 대조. 임시 저장소 이외에는 쓰지 않는다."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))
import review_cost as rc

HEAD = "a" * 40
NORMAL = dict(
    package=True,
    one_repo=True,
    existing_criteria=True,
    positive_and_negative=True,
    fixed_commands=True,
    replayable=True,
    impact_known=True,
    contract=False,
    auth=False,
    migration=False,
    shared_hook=False,
    approval=False,
    draft=False,
    architecture=False,
    screen=False,
    deliverable=False,
)
ISSUE = """## 완료 조건

| AC ID | 이 저장소의 증거 | 확인 방법 |
| --- | --- | --- |
| `F-EX-01-AC1` | 테스트 | test_f_ex_01_ac1 |
"""


def run(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")


@unittest.skipUnless(os.name == "posix", "Bash 검수는 POSIX 환경에서 실행")
class FixedVerify(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.repo = self.folder / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", "/dev/null")
        (self.repo / "test_sample.py").write_text(
            "import unittest\nclass Test(unittest.TestCase):\n"
            "    def test_f_ex_01_ac1(self): self.assertTrue(True)\n",
            encoding="utf-8",
        )
        self.git("add", "test_sample.py")
        self.commit()
        self.issue = self.folder / "issue.md"
        self.issue.write_text(ISSUE, encoding="utf-8")
        self.command("python3 -m unittest discover -v")

    def git(self, *args):
        result = run(self.repo, "git", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def commit(self):
        self.git("commit", "-qm", "sample", "--allow-empty")
        self.head = self.git("rev-parse", "HEAD")

    def command(self, value):
        (self.folder / "approved").write_text(value, encoding="utf-8")
        (self.folder / "project.toml").write_text("[verify]\nsample=" + json.dumps(value), encoding="utf-8")

    def verify(self, name, code, *extra, timeout="10"):
        r = run(
            self.folder,
            sys.executable,
            "-B",
            str(CHECKS / "fixed_verify.py"),
            "--root",
            str(self.repo),
            "--repo",
            "sample",
            "--head",
            self.head,
            "--config",
            "project.toml",
            "--approved",
            "approved",
            "--issue",
            "issue.md",
            "--out",
            name,
            "--timeout",
            timeout,
            *extra,
        )
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return self.folder / name

    def test_f_pl_01_ac16_evidence(self):
        heads = set()
        for n in range(3):
            self.commit()
            ref = run(self.repo, "python3", "-B", "-m", "unittest", "discover", "-v")
            self.assertEqual(ref.returncode, 0)
            self.assertIn("test_f_ex_01_ac1", ref.stderr)
            out = self.verify(str(n), 0)
            proof = json.loads((out / "evidence.json").read_text(encoding="utf-8"))
            self.assertEqual(proof["end_head"], self.head)
            heads.add(self.head)
            self.assertEqual(proof["inputs"]["command"], "python3 -m unittest discover -v")
            self.assertEqual(set(proof["results"]), {"verify.log", "ac-0.log"})
            self.assertIn(ref.stderr.splitlines()[0], (out / "verify.log").read_text(encoding="utf-8"))
            self.verify(str(n), 0, "--inspect")
        self.assertEqual(len(heads), 3)

    def test_f_pl_01_ac16_failures(self):
        self.command("echo failed; exit 1")
        self.verify("failed", 1)
        self.command("echo NO TESTS RAN; exit 5")
        self.verify("no-tests", 2)
        self.verify("no-tests", 2, "--inspect")
        self.command("echo skipped")
        self.verify("missing-test", 2)
        self.command("sleep 2")
        self.verify("timeout", 2, timeout="0.05")
        self.verify("timeout", 2, "--inspect", timeout="0.05")
        self.verify("unbounded", 2, timeout="inf")
        self.assertFalse((self.folder / "unbounded").exists())
        self.command("python3 -m unittest discover -v")
        self.verify("recovered", 0)
        self.verify("timeout", 2)  # 같은 폴더를 재사용하거나 실패 증거를 덮지 않는다.
        self.verify("stale", 2, "--head", "b" * 40)
        (self.folder / "approved").write_text("true")
        self.verify("mismatch", 2)

    def test_f_pl_01_ac16_integrity(self):
        out = self.verify("verified", 0)
        (out / "ac-0.log").write_text("replaced")
        self.verify("verified", 2, "--inspect")
        (out / "verify.log").unlink()
        self.verify("verified", 2, "--inspect")
        other = self.folder / "other.md"
        other.write_text(ISSUE.replace("AC1", "AC2"), encoding="utf-8")
        self.verify("all-issues", 1, "--issue", str(other))
        self.command("touch extra; echo data")
        self.verify("modified", 2)
        self.verify("dirty", 2)
        self.assertFalse((self.folder / "dirty").exists())


class ReviewPolicy(unittest.TestCase):
    def test_f_pl_01_ac15_scope(self):
        self.assertEqual(rc.scope(NORMAL)["route"], "light")
        self.assertEqual(rc.scope({"package": False})["route"], "short-path")
        for field in NORMAL.keys() - {"package"}:
            for value in (None, not NORMAL[field]):
                self.assertEqual(rc.scope({**NORMAL, field: value})["route"], "standard")
        self.assertEqual(rc.scope(dict(NORMAL, auth=True, screen=True))["route"], "standard")

    def test_f_pl_01_ac17_recheck(self):
        roles = ["challenger", "qa"]
        row = dict(
            roles=roles,
            affected=[],
            unresolved=[],
            identical=True,
            evidence_unchanged=True,
            shared_change=False,
        )
        self.assertEqual(rc.reviewers(row)["roles"], [])
        part = dict(row, affected=["qa"], identical=False)
        self.assertEqual(rc.reviewers(part)["roles"], ["qa"])
        for change in (
            dict(shared_change=True),
            dict(evidence_unchanged=False),
            dict(unresolved=["challenger"]),
        ):
            self.assertEqual(rc.reviewers({**part, **change})["roles"], roles)
        self.assertEqual(rc.reviewers(dict(row, implementation_changed=True))["roles"], ["code_review", "qa"])

        changed = dict(row, implementation_changed=True, unresolved=["challenger"])
        self.assertEqual(rc.reviewers(changed)["roles"], ["challenger", "code_review", "qa"])
        del changed["unresolved"]
        self.assertIn("challenger", rc.reviewers(changed)["roles"])

    def test_f_pl_01_ac19_approval(self):
        # CP-1·2·4는 사람이 따르는 규칙이다. 관련 문구가 빠지면 회귀로 표시한다.
        root = CHECKS.parents[1] / "milestone"
        workflow = (root / "README.md").read_text(encoding="utf-8")
        for term in ("0단계, 1단계 끝, merge, 회고, 예외", "수정 2회", "QA 반려 2회"):
            self.assertIn(term, workflow)
        rules = (root / "review.md").read_text(encoding="utf-8")
        self.assertIn("응답한 쪽은 자기 blocker·major", rules)
        self.assertIn("minor만 고친 회차", rules)
        self.assertIn("격리 호출", rules)

    def test_f_pl_01_ac20_human_recheck(self):
        scope = dict(
            findings=["C1", "Q1", "Q2"],
            groups={"A": ["C1", "Q1"], "B": ["Q2"]},
            target=dict(repo="team/docs", mr="7", base=HEAD, head="b" * 40, rules="v1", evidence="r1"),
        )
        record = dict(
            copy.deepcopy(scope),
            reviewer="person",
            human=True,
            explicit=True,
            quote="A 해소",
            source="event-1",
            decisions={"C1": "해소", "Q1": "해소", "Q2": "보류"},
        )
        row = dict(
            scope,
            stage="design",
            author="writer",
            first_review=True,
            record=record,
            blockers=[],
            unknowns=[],
            new_scope=False,
        )
        self.assertEqual(rc.recheck(row)["pending"], ["Q2"])
        record.update(quote="전체 해소", decisions=dict.fromkeys(scope["findings"], "해소"))
        self.assertEqual(rc.recheck(row)["pending"], [])
        for change in (
            dict(author="person"),
            dict(blockers=["C3"]),
            dict(unknowns=["C4"]),
            dict(first_review=False),
            dict(new_scope=True),
            dict(stage="implementation"),
            dict(target=dict(row["target"], head="c" * 40)),
            dict(record=dict(record, decisions={"Q1": "진행해"})),
            dict(record=dict(record, explicit=False, quote="진행해")),
            dict(record={}),
        ):
            self.assertEqual(len(rc.recheck({**row, **change})["pending"]), 3)
        for items in (["Q1", "Q1", "Q2"], ["C1", "Q1"]):
            with self.assertRaises(ValueError):
                rc.recheck(dict(row, groups={"A": items}))


class Isolation(unittest.TestCase):
    def setUp(self):
        self.data = dict(head=HEAD, screen=False, control=True)
        for role in ("author", "reviewer", "qa"):
            self.data[role] = dict(id=role, context=role, head=HEAD, isolated=True, evidence="raw-" + role)

    def assert_independent(self, screen):
        data = dict(self.data, screen=screen)
        if screen:
            data.update(observed=True, capture="sample.png")
        verdict = rc.independence(data)
        self.assertEqual(verdict["reasons"], [])
        rows = [data[k] for k in ("author", "reviewer", "qa")]
        print(self._testMethodName, verdict, "IDs", [r["id"] for r in rows], "contexts", [r["context"] for r in rows],
              "calls", len({r["id"] for r in rows[1:]}), "head", {r["head"] for r in rows},
              "screen", screen, "capture", data.get("capture"), "control", data["control"])

    # 정상 대조와 각 SHA 경계값의 성공 여부를 unittest 원출력에서 따로 추적한다.
    def test_f_pl_01_ac18_s01_a(self):
        self.assert_independent(False)

    def test_f_pl_01_ac18_s01_b(self):
        self.assert_independent(True)

    def test_f_pl_01_ac18_s01_c(self):
        self.data["head"] = "a" * 39
        self.denied("head")

    def test_f_pl_01_ac18_s01_d(self):
        self.data["head"] = "a" * 41
        self.denied("head")

    def test_f_pl_01_ac18_s01_e(self):
        self.data["head"] = "a" * 7 + "b" * 33
        self.denied("head")

    def denied(self, reason):
        verdict = rc.independence(self.data)
        self.assertIn(reason, verdict["reasons"])
        print(self._testMethodName, "head", self.data["head"], "isolation blocked", verdict)

    def test_f_pl_01_ac18_s02_a(self):
        self.data["reviewer"]["id"] = "author"
        self.denied("id")

    def test_f_pl_01_ac18_s02_b(self):
        self.data["qa"]["head"] = "b" * 40
        self.denied("head")

    def test_f_pl_01_ac18_s02_c(self):
        self.data["screen"] = True
        self.denied("screen")

    def test_f_pl_01_ac18_s02_d(self):
        self.data["control"] = False
        self.denied("control")

    def test_f_pl_01_ac18_s02_e(self):
        self.data["qa"]["id"] = "author"
        self.denied("id")

    def test_f_pl_01_ac18_s02_f(self):
        self.data["qa"]["id"] = "reviewer"
        self.denied("id")

    def test_f_pl_01_ac18_s02_g(self):
        self.data["reviewer"]["context"] = "qa"
        self.denied("context")


class Costs(unittest.TestCase):
    @staticmethod
    def sample_runs():
        units = [
            2018423,
            1572441,
            1829519,
            19552050,
            20535728,
            17319094,
            36357076,
            5312039,
            3985842,
            2825203,
            2469097,
            157462128,
            19996802,
            11690464,
        ]
        turns = [11, 13, 14, 18, 20, 21, 41, 15, 14, 14, 12, 187, 70, 28]
        rows = [
            dict(id=str(i), phase="after", kind="model", usd=str(rc.Decimal(v) / 10**7), turns=turns[i])
            for i, v in enumerate(units)
        ]
        return rows

    def test_f_pl_05_ac16_usage(self):
        rows = self.sample_runs()
        stats = rc.usage({"runs": rows})["after"]
        self.assertEqual(stats["subtotal_usd"], "30.2926")
        self.assertEqual(stats["metrics"]["turns"]["sum"], 478)
        self.assertEqual(rc.usage({"runs": rows[3:]})["after"]["subtotal_usd"], "29.7506")
        more = [dict(id=str(i), phase="before" if i < 20 else "after", kind="model") for i in range(14, 36)]
        totals = rc.usage({"runs": rows + more + rows})
        self.assertEqual((totals["before"]["count"], totals["after"]["count"]), (6, 30))
        self.assertEqual(totals["after"]["known_usd"], 14)
        self.assertIsNone(totals["before"]["subtotal_usd"])
        event = dict(
            type="result",
            session_id="same",
            num_turns=3,
            total_cost_usd="0.15",
            modelUsage={"example": dict(outputTokens=20, thinkingTokens=12)},
        )
        record = dict(id="r1", phase="after", kind="model", result=event)
        actual = rc.usage({"runs": [record, record, dict(record, id="retry")]})["after"]
        self.assertEqual(actual["metrics"]["outputTokens"]["sum"], 40)
        self.assertEqual(actual["subtotal_usd"], "0.3000")

    def test_f_pl_05_ac17_budget(self):
        item = dict(id="review", phase="after", kind="model", status="timeout")
        rows = [
            item,
            item,
            dict(item, id="fixed", kind="shell"),
            dict(item, id="setup", kind="preflight"),
            dict(item, id="l2", phase="before"),
        ]
        data = dict(limit=2, runs=rows, reserved=["review", "retry"], next=["retry"], remaining=["qa"])
        self.assertEqual(rc.budget(data)["extra"], 1)
        restored = json.loads(json.dumps(dict(data, limit=3)))
        self.assertEqual(rc.budget(restored)["status"], "예산 내")
        self.assertEqual(rc.budget(dict(data, next=["retry", "other"]))["projected"], 4)
        with self.assertRaises(ValueError):
            rc.budget(dict(data, runs=[item, dict(item, phase="before")]))
        with self.assertRaises(ValueError):
            rc.budget(dict(data, next=["review"]))
        with self.assertRaises(ValueError):
            rc.budget(dict(data, limit=None))

    def cost_case(self, status, **changes):
        baseline = dict(
            change="same",
            tests=list(range(10)),
            defects=["major1"],
            measured=True,
            currency="USD",
            main=["2"],
            before=["1"],
            after=["27.2926"],
            duration_ms=600000,
            retries=1,
        )
        current = {**baseline, "after": ["26"], **changes}
        estimate = {"runs": self.sample_runs(), "exclude": ["0", "1", "2"]}
        result = rc.compare(dict(baseline=baseline, current=current, estimate=estimate))
        self.assertEqual(result["estimate"], {"sample_usd": "30.2926", "estimated_usd": "29.7506"})
        print("cost", rc.complete_cost(baseline), rc.complete_cost(current), "추정 분리", result)
        self.assertEqual(result["status"], status)
        return result

    def test_f_pl_05_ac18_s04_a(self):
        from test_draft_gate import ledger

        self.assertEqual(self.cost_case("절감")["saved_usd"], "1.2926")
        with tempfile.TemporaryDirectory() as tmp:
            body = Path(tmp) / "ledger.md"
            body.write_text(ledger(), encoding="utf-8")
            result = run(tmp, sys.executable, "-B", str(CHECKS / "draft_gate.py"), "--ledger-file", str(body))
            print("ledger format 2 exit", result.returncode)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_f_pl_05_ac18_s05_a(self):
        self.cost_case("증가", after=["28"])

    def test_f_pl_05_ac18_s05_b(self):
        self.cost_case("미확인", after=["2"] * 13 + [None])

    def test_f_pl_05_ac18_s05_c(self):
        self.cost_case("비교 불가", tests=list(range(9)))

    def test_f_pl_05_ac18_s05_d(self):
        self.cost_case("미확인", measured=False)

    def test_f_pl_05_ac18_s05_e(self):
        self.cost_case("동일", after=["27.2926"])

    def test_f_pl_05_ac18_s05_f(self):
        self.cost_case("미확인", main=[])

    def test_f_pl_05_ac18_s05_g(self):
        self.cost_case("비교 불가", defects=[])

    def test_f_pl_05_ac19_transfer(self):
        bundle = dict(finding="지적", contract="v1", failure="trace", paths="src", source="proof")
        data = dict(full=dict(bundle, extra="z" * 1024), reduced=bundle, reread=[], missed=False)
        result = rc.transfer(data)
        self.assertEqual(result["before_bytes"] - result["after_bytes"], 1024)
        self.assertIsNone(result["tokens"])
        self.assertEqual(result["cost"]["status"], "미확인")
        self.assertEqual(rc.transfer(dict(data, reread=["z" * 1024]))["after_bytes"], result["before_bytes"])
        for option in (dict(missed=True), dict(reduced=dict(bundle, contract=""))):
            self.assertEqual(rc.transfer({**data, **option})["status"], "비교 불가")
