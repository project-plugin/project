"""Project 1.0 CLI contract. Exercise the same entry point as the skill."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2] / "tools" / "sessions"


class Sessions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.ledger = (ROOT / "ledger.md").read_text(encoding="utf-8")
        self.spec = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))
        self.a, self.b, self.c = self.spec["tasks"].values()
        self.review = dict(
            writer="a",
            allowed=["a", "b"],
            available=["a", "b"],
            exclude="model",
            head="a" * 40,
            context="fresh",
            isolated=True,
        )

    def call(self, mode, data, expected=0):
        request = self.dir / "input.json"
        request.write_text(json.dumps(data))
        args = [sys.executable, str(ROOT / "cli.py"), mode, str(request)]
        if mode == "plan":
            ledger = self.dir / "원장.md"
            ledger.write_text(self.ledger, encoding="utf-8")
            args.extend(["--ledger", str(ledger)])
        result = subprocess.run(args, capture_output=True, text=True, cwd=self.dir)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        if expected == 2:
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        return json.loads(result.stdout)

    def actions(self):
        return [r["action"] for r in self.call("plan", self.spec)["tasks"]]

    def test_f_pl_27_ac8_ontology_entry(self):
        for mode in ("read", "auto", "consult"):
            self.assertEqual(self.call("entry", {"goal": "ontology", "mode": mode}),
                             {"action": "skill", "skill": "ontology", "mode": mode})
        self.assertEqual(self.call("entry", {"goal": "answer", "mode": "read"}),
                         {"action": "answer", "mode": "read"})

    def test_ac01_authority_and_risk(self):
        del self.a["approval"]
        a, b, c = self.call("plan", self.spec)["tasks"]
        self.assertEqual(
            (a["action"], b["action"], b["verification"], b["approval"]),
            ("승인 대기", "시작", "강화", "AC02"),
        )
        self.assertEqual(c["action"], "선행 대기")

    def test_ac02_shared_skills(self):
        route = self.call(
            "route", dict(purpose="work", needs=["backend", "frontend", "backend"])
        )
        self.assertEqual(
            route, dict(context="inline", skills=["backend.md", "frontend.md"])
        )
        self.call("route", dict(purpose="work", needs=["../secret"]), 2)

    def test_ac03_path_and_resource_conflicts(self):
        self.assertEqual(self.actions(), ["시작", "시작", "선행 대기"])
        for p in ["ui/sub", "./UI/", "ui", "ui\\f"]:
            self.b["paths"] = [p]
            self.assertEqual(self.actions()[1], "경로·자원 대기")
        self.b["paths"] = ["ui-kit/"]
        self.assertEqual(self.actions()[1], "시작")
        self.a["resources"] = self.b["resources"]
        self.assertEqual(self.actions()[1], "경로·자원 대기")
        del self.a["resources"]
        self.assertEqual(self.actions()[1], "경로·자원 대기")
        self.b["paths"] = ["../x"]
        self.call("plan", self.spec, 2)

    def test_ac03_cycle_missing_and_invalid_inputs(self):
        saved = self.ledger
        for dep in ["demo#3", "absent#5"]:
            self.ledger = saved.replace("없음", dep, 1)
            self.assertIn("demo#1", self.call("plan", self.spec, 2))
        self.ledger = saved
        self.spec["parallel"] = "false"
        self.call("plan", self.spec, 2)

    def test_ac03_limit_and_first_package(self):
        self.ledger = self.ledger.replace("demo#1, demo#2", "없음")
        self.assertEqual(self.actions(), ["시작", "시작", "상한 대기"])
        self.spec["parallel"] = False
        self.assertEqual(self.actions(), ["시작", "상한 대기", "상한 대기"])

    def test_ac04_fork_is_never_a_reviewer(self):
        alt = dict(purpose="alternative", needs=[], copy_allowed=True)
        self.assertEqual(self.call("route", alt)["context"], "fork")
        for role in ["review", "qa", "challenge"]:
            self.assertEqual(
                self.call("route", dict(alt, purpose=role))["context"], "fresh"
            )
        for change in [dict(isolated=False), dict(context="fork")]:
            result = self.call("review", dict(self.review, **change), 1)
            self.assertEqual(result, dict(status="미확인", reason="격리 불가"))

    def test_ac05_head_and_model(self):
        self.review["evidence"] = dict(
            model="b", source="review.log", head="a" * 40, status="통과"
        )
        self.assertEqual(self.call("review", self.review)["status"], "통과")
        self.review["head"] = "b" * 40
        self.assertEqual(self.call("review", self.review, 1)["status"], "미확인")
        self.review["evidence"]["head"] = "b" * 40
        self.assertEqual(self.call("review", self.review)["status"], "통과")
        self.review["evidence"]["model"] = "a"
        self.assertEqual(self.call("review", self.review, 1)["status"], "미확인")

    def test_ac06_restart(self):
        self.ledger = (
            self.ledger.replace("demo#1, demo#2", "demo#1")
            .replace("2 | 대기 | |", "8 | merge | 완료 |", 1)
            .replace("2 | 대기", "3 | 구현")
        )
        self.b["state"] = self.c["state"] = "interrupted"
        self.assertEqual(self.actions(), ["종료", "시작", "상한 대기"])
        self.b["state"] = "running"
        self.assertEqual(self.actions(), ["종료", "실행 중", "상한 대기"])
        self.b["state"] = "unknown"
        self.assertNotIn("시작", self.actions())
        self.b["state"] = "failed"
        self.assertEqual(self.actions()[1], "검증 실패")

    def test_ac07_missing_is_not_zero(self):
        data = {
            k: {"minutes": t}
            for k, t in zip(["B", "C", "Cprime", "D"], [10, 13, 14, 8])
        }
        measurements = self.call("compare", data)
        self.assertEqual(measurements["C-B"]["minutes"], 3)
        self.assertEqual(measurements["D-Cprime"]["minutes"], -6)
        self.assertEqual(measurements["D-Cprime"]["tokens"], "미측정")

    def test_ac08_model_and_family(self):
        self.assertEqual(self.call("review", self.review, 1)["model"], "b")
        self.review["exclude"] = "family"
        for families in [{}, {"a": "f", "b": "f"}]:
            result = self.call("review", dict(self.review, families=families), 1)
            self.assertEqual(result["reason"], "배정 충돌")
        self.review["families"] = {"a": "f", "b": "g"}
        self.assertEqual(self.call("review", self.review, 1)["model"], "b")
        self.review.update(exclude="model", allowed=["a"])
        self.assertNotIn("model", self.call("review", self.review, 1))

    def test_ac06_contradictory_and_active_states(self):
        self.a["state"] = "running"
        self.b["paths"] = ["ui/form"]
        self.assertEqual(self.actions()[:2], ["실행 중", "경로·자원 대기"])
        self.ledger = self.ledger.replace("2 | 대기 | |", "8 | merge | 완료 |", 1)
        self.assertIn("불일치", self.call("plan", self.spec, 2))
        self.a["state"] = "idle"
        self.assertEqual(self.actions(), ["종료", "시작", "선행 대기"])

    def test_ac03_actual_ledger_format(self):
        self.ledger = """<!-- ## 일감 -->
원장 형식: 2
## 일감
| 유형 | 기능 ID | 저장소 issue | depends_on | 에이전트 | branch | MR | 단계 | 회차 | 상태 | 멈춤 사유 | 결과 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| feature | F-XX-01 | demo#1 | 없음 | role, model | sample | - | 2 | 1 / 0 / 0 | 대기 | - | |
## 판정
| header | other |
"""
        self.spec["tasks"] = {"demo#1": self.a}
        self.assertEqual(self.actions(), ["시작"])
        self.ledger = "대체됨: docs#9\n" + self.ledger
        self.assertIn("대체", self.call("plan", self.spec, 2))

    def test_ac07_invalid_metric(self):
        self.call("compare", {"B": {"minutes": -1}}, 2)

    def test_ac06_interrupted_before_new_and_failed_reserves_path(self):
        self.ledger = self.ledger.replace(
            "demo#2 | 없음 | 2 | 대기", "demo#2 | 없음 | 3 | 구현"
        )
        self.b.update(state="interrupted", paths=["ui/form"])
        self.assertEqual(self.actions()[:2], ["복구 대기", "시작"])
        self.b["state"] = "failed"
        self.assertEqual(self.actions()[:2], ["경로·자원 대기", "검증 실패"])

    def test_ac08_writer_must_be_canonical(self):
        self.call("review", dict(self.review, writer="a "), 2)

    def test_ac03_pending_review_keeps_paths_until_merge(self):
        ledger = self.ledger
        for stage, status in [
            (4, "검수"),
            (5, "MR"),
            (6, "구동"),
            (7, "QA"),
            (8, "Ready"),
        ]:
            self.ledger = ledger.replace("2 | 대기", f"{stage} | {status}", 1)
            self.b["paths"] = ["ui/form"]
            self.assertEqual(self.actions()[1], "경로·자원 대기")
            self.b["paths"] = ["export"]
            self.assertEqual(self.actions()[1], "시작")
        self.ledger = ledger.replace("2 | 대기 | |", "3 | 구현 | 버림 — 승인 |", 1)
        self.assertEqual(self.actions()[:2], ["종료", "시작"])

    def test_ac07_metric_typo(self):
        self.assertIn("지표 이름", self.call("compare", {"B": {"minute": 10}}, 2))
