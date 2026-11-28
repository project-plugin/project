"""F-PL-18 워크 패키지 받아 쓰기 판정과 절차 문서 검사."""

from pathlib import Path
from unittest import TestCase

from tools.plan.tests.f16 import (
    DUE, GROUP, MILESTONES, OLD, OLD_PERIOD, PERIOD, PROJECT, REVIEW, TODAY,
    Sandbox, ledger, milestone, open_item, package, write_plan,
)


SLUG = "demo-alpha"
SPLIT = {"split_review": REVIEW, "split_version": 2}
RECORD = f"# 합성 분리 검토\n판 2\n워크 패키지: demo-other, {SLUG}\n"
YES = "받아 쓰기: 예 (L1 + 착수안 컨펌)"


class TakeoverDocsTest(TestCase):
    def test_f_pl_18_ac3_intake_links_to_full_takeover_procedure(self):
        milestone_docs = Path(__file__).resolve().parents[3] / "milestone"
        heading = "\n## 워크 패키지 받아 쓰기"

        plan = (milestone_docs / "plan.md").read_text(encoding="utf-8")
        _, _, procedure = plan.partition(f"{heading} (0단계)\n")
        procedure = procedure.split("\n## ", 1)[0]
        for phrase in ("이어서", "닫힘", "gitlab apply --approved", "같은 제목", "계획 갱신"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, procedure)

        intake = (milestone_docs / "stages" / "0-intake.md").read_text(encoding="utf-8")
        _, _, section = intake.partition(f"{heading}\n")
        self.assertIn(
            "](../plan.md#워크-패키지-받아-쓰기-0단계)", section.split("\n## ", 1)[0],
        )


class TakeoverTest(Sandbox):
    def commit_package(
        self, *, packages=None, history=((), ()), opened=(), record=RECORD, merged=True,
    ):
        if packages is None:
            packages = [package(**SPLIT)]
        path = self.docs / REVIEW
        if record is None:
            path.unlink(missing_ok=True)
        return self.commit(
            write_plan(packages, history=history, opened=opened),
            files={REVIEW: record} if record is not None else None, merged=merged,
        )

    def takeover(self, code=0):
        result = self.command("takeover", SLUG, code=code)
        self.assertTrue(all(call.get("method") == "GET" and not call["token_set"] for call in self.calls()))
        return result

    def assert_conditions(self, result, failures, *, no_row=False):
        self.assertEqual(len(result), 8)
        self.assertEqual(result[0], f"그룹 {GROUP}")
        for condition in range(1, 7):
            if condition in failures:
                expected = f"조건 {condition} 아니오 {failures[condition]}"
            elif no_row and 2 <= condition <= 5:
                expected = f"조건 {condition} 판정 안 함(행 없음)"
            else:
                expected = f"조건 {condition} 예"
            self.assertEqual(result[condition], expected)
        numbers = ", ".join(map(str, sorted(failures)))
        self.assertEqual(result[-1], f"받아 쓰기: 아니오 (조건 {numbers})" if failures else YES)

    def test_f_pl_18_ac1_all_conditions_and_one_failure_each(self):
        self.seed([milestone()])
        self.commit_package()
        self.assert_conditions(self.takeover(), {})
        cases = (
            (1, "계획 파일에 행 없음", {"packages": []}, {}),
            (1, "뺀 행", {"packages": [package(dropped=TODAY, **SPLIT)]}, {}),
            (2, "분리 검토 기록 없음", {"packages": [package()]}, {}),
            (2, f"기록 파일 없음 {REVIEW}", {"record": None}, {}),
            (2, f"기록에 판 2·slug 없음 {REVIEW}", {"record": RECORD.replace("판 2", "판 1")}, {}),
            (3, "열린 결정 O-1", {"opened": [open_item(rows=(SLUG,))]}, {}),
            (4, "분리 뒤 바뀜 판 3", {"history": ((), (), (SLUG,))}, {}),
            (5, "미확인 O-1", {"opened": [open_item(kind="확인", rows=(SLUG,))]}, {}),
            (6, "같은 제목 2개", {}, {"milestones": [milestone(), milestone(id=202)]}),
            (6, "GitLab 짝 없음", {}, {"milestones": []}),
            (6, "닫힘", {}, {"milestones": [milestone(state="closed")]}),
            (6, "이미 당김 manual#501", {}, {"ledgers": [ledger()]}),
            (6, f"GitLab 날짜 다름 {OLD_PERIOD} ≠ {PERIOD}", {}, {"milestones": [milestone(due=OLD)]}),
        )
        for condition, reason, plan_options, state_options in cases:
            with self.subTest(condition=condition, reason=reason):
                self.clear_calls()
                self.seed(**({"milestones": [milestone()]} | state_options))
                self.commit_package(**plan_options)
                self.assert_conditions(
                    self.takeover(code=1), {condition: reason}, no_row=reason == "계획 파일에 행 없음",
                )

    def test_f_pl_18_ac1_all_failed_conditions_and_priority(self):
        self.seed([milestone(state="closed", due=OLD)], [ledger()])
        self.commit_package(opened=[
            open_item("O-2", rows=(SLUG,)), open_item("O-1"),
            open_item("O-3", kind="확인", rows=("P2",)),
        ])
        self.assert_conditions(
            self.takeover(code=1), {3: "열린 결정 O-2, O-1", 5: "미확인 O-3", 6: "닫힘"},
        )
        self.seed([milestone(due=OLD)], [ledger()])
        self.commit_package()
        self.assert_conditions(self.takeover(code=1), {6: "이미 당김 manual#501"})
        self.seed([milestone(due=OLD)])
        self.commit_package(packages=[])
        self.assert_conditions(self.takeover(code=1), {1: "계획 파일에 행 없음"}, no_row=True)

    def test_f_pl_18_ac1_read_error_and_invalid_plan_exits(self):
        self.commit_package()
        self.seed(fail=[{"method": "GET", "path": MILESTONES, "status": 500}])
        self.assertEqual(self.takeover(code=3), [f"그룹 {GROUP}", f"GitLab 읽기 실패 {MILESTONES} 500"])
        self.commit(write_plan([package(**SPLIT)], confirm=""))
        self.clear_calls()
        self.assertEqual(self.takeover(code=2), [f"그룹 {GROUP}", "work_packages[demo-alpha].split_version: 값",
                                                "history[1].confirm: 없음"])
        self.assertEqual([call["resource"] for call in self.calls()], [PROJECT])
        self.settings.write_text(self.settings.read_text(encoding="utf-8").split("[plan]")[0], encoding="utf-8")
        self.clear_calls()
        self.assertEqual(self.takeover(code=2), ["계획 파일 설정 없음"])
        self.assertEqual(self.calls(), [])

    def test_f_pl_18_ac2_global_other_and_milestone_open_rows(self):
        self.seed([milestone()])
        packages = [package(**SPLIT), package("demo-other")]
        for rows, failures in (
            ((), {3: "열린 결정 O-1"}),
            (("demo-other",), {}),
            (("P2",), {3: "열린 결정 O-1"}),
        ):
            with self.subTest(rows=rows):
                self.commit_package(packages=packages, opened=[open_item(rows=rows)])
                self.assert_conditions(self.takeover(code=int(bool(failures))), failures)

    def test_f_pl_18_ac2_history_boundary_and_mismatched_split_record(self):
        self.seed([milestone()])
        self.commit_package(history=((), (SLUG,)))
        self.assert_conditions(self.takeover(), {})
        self.commit_package(history=((), (SLUG,), (SLUG,)))
        self.assert_conditions(self.takeover(code=1), {4: "분리 뒤 바뀜 판 3"})
        self.seed([milestone(due=OLD)])
        self.commit_package(
            packages=[package(due=OLD, split_review=REVIEW, split_version=3)],
            history=((), (SLUG,), (SLUG,)),
        )
        self.assert_conditions(self.takeover(code=1), {2: f"기록에 판 3·slug 없음 {REVIEW}"})
        self.seed([milestone(due=DUE)])
        self.commit_package(record="판 2\n워크 패키지: demo-other, demo-alphabet\n")
        self.assert_conditions(self.takeover(code=1), {2: f"기록에 판 2·slug 없음 {REVIEW}"})

    def test_f_pl_18_ac2_split_record_also_comes_from_merged_ref(self):
        self.seed([milestone()])
        self.commit_package()
        self.commit_package(record="판 3\n워크 패키지: demo-other\n", merged=False)
        (self.docs / REVIEW).unlink()
        self.assert_conditions(self.takeover(), {})
