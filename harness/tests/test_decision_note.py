"""사용자가 요청한 결정 기록만 합성 노트에 반영한다. 네트워크 접근은 없다."""

import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
import decision_note as dn


def request():
    row = dict(
        host="gitlab.example.invalid",
        repo="group/docs",
        milestone="release-1",
        type="merge_requests",
        number="7",
        head="a" * 40,
        scope="설계",
        date="2026-01-01",
        question="범위",
        answer="SYNTH-ALLOWED-1",
        readable=True,
        audience_ok=True,
        current=True,
    )
    decisions = [("검토 확인", "대기"), ("설계 승인", "구현"), ("증액 보류", "2회"), ("비용 변경", "3회")]
    events = [dict(row, source=f"response-{i}", decision=k, result=v) for i, (k, v) in enumerate(decisions)]
    events[-1]["previous"] = dn.identity(events[-2])
    return dict(requested=True, approved=True, recorded="2026-12-24T00:00:00Z", events=events)


class DecisionNote(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.note = self.folder / "decision.md"
        self.before = "# 기존 결정\n\n[ADR](adr.md)\n"
        self.note.write_text(self.before, encoding="utf-8")
        self.data = request()

    def test_f_pl_27_ac10_decisions(self):
        dn.update(self.note, self.data)
        result = self.note.read_bytes()
        for event in (
            dict(self.data["events"][0], repo="group/app"),
            dict(self.data["events"][0], source="separate"),
        ):
            self.assertTrue(dn.update(self.note, dict(self.data, events=[event])))
        self.assertEqual(self.note.read_text(encoding="utf-8").count('<a id="decision-'), 6)
        self.note.write_bytes(result)
        for change in (
            dict(current=False),
            dict(milestone="different"),
            dict(head="a" * 39, source="new"),
            dict(source="later", previous="c" * 64),
        ):
            event = dict(self.data["events"][0], **change)
            with self.assertRaises(ValueError):
                dn.update(self.note, dict(self.data, events=[event]))
            self.assertEqual(self.note.read_bytes(), result)
        # 같은 원본 응답에 새 SHA를 덮어써도 이전 승인 대상을 옮기지 않는다.
        self.data["events"][0]["head"] = "b" * 40
        self.assertFalse(dn.update(self.note, self.data))
        self.assertNotIn("b" * 40, self.note.read_text(encoding="utf-8"))

    def test_f_pl_27_ac11_s06_a(self):
        for pm in (True, False):
            name = self.folder / str(pm)
            name.mkdir()
            note = name / "decision.md"
            note.write_text(self.before, encoding="utf-8")
            if pm:
                (name / "pm.json").write_text("{}")
            self.assertTrue(dn.update(note, self.data))
            for _ in range(2):
                self.assertFalse(dn.update(note, self.data))
            result = note.read_text(encoding="utf-8")
            self.assertTrue(result.startswith(self.before))
            self.assertEqual(result.count('<a id="decision-'), 4)
            self.assertIn("(#decision-" + dn.identity(self.data["events"][2]) + ")", result)
            for field in ("질문", "응답", "적용 범위", "결과", "이전 결정", "근거", "기록 시각"):
                self.assertEqual(result.count("- " + field), 4)
            self.assertIn("SYNTH-ALLOWED-1", result)
            self.assertIn("/commit/" + "a" * 40, result)
            print("decision", pm, "4 events, 7 fields each, replay twice, allowed marker present")
        self.assertEqual(
            (self.folder / "True/decision.md").read_bytes(), (self.folder / "False/decision.md").read_bytes()
        )

    def test_f_pl_27_ac11_s07_a(self):
        for key in ("approved", "requested"):
            self.assertFalse(dn.update(self.note, {**self.data, key: False}))
            self.assertEqual(self.before, self.note.read_text(encoding="utf-8"))
        print("decision no request, changed files 0")

    def test_f_pl_27_ac11_s07_b(self):
        for key in ("readable", "audience_ok"):
            row = self.data["events"][-1]
            row.update({key: False, "answer": "SYNTH-DENIED-1", "repo": "group/SYNTH-DENIED-1"})
            with self.assertRaises(ValueError):
                dn.update(self.note, self.data)
            self.assertEqual(self.note.read_text(encoding="utf-8"), self.before)
            row[key] = True
        print("decision denied marker 0")

    def test_f_pl_27_ac11_s07_c(self):
        self.data["events"][0]["transcript"] = "SYNTH-CHAT-1"
        dn.update(self.note, self.data)
        self.assertNotIn("SYNTH-CHAT-1", self.note.read_text(encoding="utf-8"))
        print("decision transcript marker 0")

    def test_f_pl_27_ac12_pm(self):
        for labels in ([], ["feature"], ["ledger"]):
            for milestone in (7, None):
                item = dict(
                    host="gitlab.example.invalid",
                    project="group/app",
                    iid=1,
                    labels=labels,
                    web_url="https://gitlab.example.invalid/group/app/-/issues/1",
                    milestone=milestone,
                    state="opened",
                    confidential=False,
                )
                initial = copy.deepcopy(item)
                # 입력 자료를 근거로만 사용한다. GitLab 원본과 PM의 분류 키는 수정하지 않는다.
                row = dict(
                    self.data["events"][0],
                    host=item["host"],
                    repo=item["project"],
                    type="issues",
                    number=str(item["iid"]),
                    gitlab=item,
                )
                text = dn.render(self.before, dict(self.data, events=[row]))
                self.assertIn(item["web_url"], text)
                self.assertEqual(initial, item)
                self.assertNotIn(json.dumps(item), text)
