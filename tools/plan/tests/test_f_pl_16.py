"""F-PL-16 GitLab 반영, 원장 기록, 쓰기 토큰의 합성 사례."""

from collections import Counter
from unittest.mock import patch

from tools.plan import config, gitlab_cmd, planfile
from tools.plan.tests.f16 import (
    CONFIRM, DUE, GROUP, ISSUES, LEDGER, MILESTONES, NEW, OLD, OLD_PERIOD,
    PERIOD, PLAN_PATH, PROJECT, START, TODAY, TOKEN, Sandbox,
    add_change, ledger, milestone, package, write_plan,
)


class GitLabPlanTest(Sandbox):
    def three_packages(self):
        return [package(f"demo-{word}") for word in ("alpha", "beta", "gamma")]

    def test_f_pl_16_ac1_all_plan_rows_in_order(self):
        names = (
            "duplicate", "doubleledger", "new", "later", "removed", "same", "update",
            "close", "kept", "recorded", "report", "reportdrop", "noteddrop",
            "finished", "finisheddifferent", "alreadyclosed", "closedwithoutledger",
        )
        removed = {"removed", "close", "reportdrop", "noteddrop", "alreadyclosed"}
        packages = [
            package(
                f"demo-{name}", milestone={"later": "P3", "update": "P3"}.get(name, "P2"),
                **({"dropped": TODAY} if name in removed else {}),
            )
            for name in names
        ]
        sha = self.commit(write_plan(packages))
        milestone_ids = {name: 210 + index for index, name in enumerate(names)}
        absent = {"new", "later", "removed"}
        date_changes = {"update", "recorded", "report", "finisheddifferent"}
        closed = {"finished", "finisheddifferent", "alreadyclosed", "closedwithoutledger"}
        rows = [
            milestone(f"demo-{name}", id=milestone_ids[name], due=OLD if name in date_changes else DUE,
                      state="closed" if name in closed else "active")
            for name in names if name not in absent
        ]
        rows += [milestone("demo-duplicate", id=298), milestone("unrelated-row", id=299)]
        ledgers = [
            ledger(milestone_ids[name], iid=510 + index)
            for index, name in enumerate(
                ("doubleledger", "doubleledger", "kept", "report", "reportdrop", "finished", "finisheddifferent")
            )
        ]
        ledgers += [
            ledger(milestone_ids["recorded"], iid=521, description=add_change(
                LEDGER, f"워크 패키지 기간 {OLD_PERIOD} → {PERIOD} (계획 판 1)")),
            ledger(milestone_ids["noteddrop"], iid=522, description=add_change(
                LEDGER, "워크 패키지 계획에서 뺌 (계획 판 1)")),
        ]
        self.seed(rows, ledgers)
        self.assertEqual(self.gitlab("plan"), [
            f"그룹 {GROUP}", f"계획 {PLAN_PATH}@{sha} 판 1",
            "충돌 demo-duplicate 같은 제목 2개",
            "충돌 demo-doubleledger 원장 2개",
            f"만듦 demo-new {PERIOD}",
            "건너뜀 demo-later 다음 마일스톤 뒤",
            "건너뜀 demo-removed 뺀 행",
            "같음 demo-same",
            f"날짜 demo-update {OLD_PERIOD} → {PERIOD} ⚠",
            "닫음 demo-close ⚠",
            "같음 demo-kept",
            "같음 demo-recorded 원장에 있음",
            f"원장 표시 demo-report manual#513 워크 패키지 기간 {OLD_PERIOD} → {PERIOD} (계획 판 1)",
            "원장 표시 demo-reportdrop manual#514 워크 패키지 계획에서 뺌 (계획 판 1)",
            "같음 demo-noteddrop 원장에 있음",
            "같음 demo-finished 끝남",
            "같음 demo-finisheddifferent 끝남",
            "같음 demo-alreadyclosed",
            "충돌 demo-closedwithoutledger 닫힌 마일스톤",
            "합계 만듦 1 날짜 1 닫음 1 원장 표시 2 같음 7 건너뜀 2 충돌 3",
        ])
        self.assertEqual([call["method"] for call in self.calls()], ["GET"] * 3)
        self.assertEqual([call["paginate"] for call in self.calls()], [False, True, True])
        with patch.dict("os.environ", self.env, clear=True):
            with self.assertRaisesRegex(config.ConfigError, "충돌 demo-duplicate 같은 제목 2개"):
                gitlab_cmd.read_milestone_ids(config.load(self.settings))
            self.seed([milestone("demo-alpha"), milestone("demo-beta", id=202)])
            self.assertEqual(
                gitlab_cmd.read_milestone_ids(config.load(self.settings)),
                {"demo-alpha": 201, "demo-beta": 202},
            )

    def test_f_pl_16_ac1_read_failure_and_last_milestone(self):
        sha = self.commit(write_plan([package(milestone="P3")]))
        self.seed(fail=[{"method": "GET", "path": MILESTONES, "status": 500}])
        self.assertEqual(self.gitlab("plan", code=1), [
            f"그룹 {GROUP}", f"계획 {PLAN_PATH}@{sha} 판 1", f"GitLab 읽기 실패 {MILESTONES} 500",
        ])
        self.seed()
        self.assertIn(f"만듦 demo-alpha {PERIOD}", self.gitlab("plan", today="2032-05-31"))
        self.assertIn("건너뜀 demo-alpha 다음 마일스톤 뒤", self.gitlab("plan", today="2032-05-01"))

    def test_f_pl_16_ac2_create_and_reapply(self):
        packages = self.three_packages()
        self.commit(write_plan(packages))
        self.gitlab("apply")
        self.assertEqual([(call["method"], call["resource"], call["fields"]) for call in self.writes()], [
            ("POST", MILESTONES, {"title": row["slug"], "start_date": START, "due_date": DUE,
                                  "description": f"{row['name']}\n계획: {PLAN_PATH} 판 1"})
            for row in packages
        ])
        self.clear_calls()
        self.assertEqual(self.gitlab("plan")[2:5], [f"같음 {row['slug']}" for row in packages])
        self.gitlab("apply")
        self.assertEqual(self.writes(), [])

    def test_f_pl_16_ac3_resume_after_second_post_fails(self):
        self.commit(write_plan(self.three_packages()))
        self.seed(fail=[{"method": "POST", "path": MILESTONES, "title": "demo-beta", "status": 500}])
        self.assertIn("실패 demo-beta 500", self.gitlab("apply", code=1))
        self.assertEqual([call["fields"]["title"] for call in self.writes()], ["demo-alpha", "demo-beta"])
        self.seed(self.state()["milestones"])
        self.clear_calls()
        self.gitlab("apply")
        self.assertEqual([call["fields"]["title"] for call in self.writes()], ["demo-beta", "demo-gamma"])
        self.assertEqual(Counter(row["title"] for row in self.state()["milestones"]),
                         {"demo-alpha": 1, "demo-beta": 1, "demo-gamma": 1})

    def test_f_pl_16_ac3_ledger_list_read_denial(self):
        self.commit(write_plan(self.three_packages()))
        self.seed(fail=[{"method": "GET", "path": ISSUES, "status": 401}])
        self.assertIn(f"GitLab 읽기 실패 {ISSUES} 401", self.gitlab("apply", code=1))
        self.assertEqual(self.writes(), [])

    def test_f_pl_16_ac4_approval_only_changes_unpulled(self):
        self.commit(write_plan([
            package("demo-update"), package("demo-close", dropped=TODAY), package("demo-pulled"),
        ]))
        rows = [
            milestone("demo-update", id=211, due=OLD),
            milestone("demo-close", id=212),
            milestone("demo-pulled", id=213, due=OLD),
        ]
        self.seed(rows, [ledger(213)])
        result = self.gitlab("apply", code=1)
        self.assertIn(f"날짜 demo-update {OLD_PERIOD} → {PERIOD} ⚠ (승인 없어 안 함)", result)
        self.assertIn("닫음 demo-close ⚠ (승인 없어 안 함)", result)
        self.assertEqual([call["resource"] for call in self.writes()], [ISSUES + "/501"])
        self.seed(rows, [ledger(213)])
        self.clear_calls()
        result = self.gitlab("apply", "--approved", "응 바꿔")
        writes = [(call["resource"], call["fields"]) for call in self.writes()]
        self.assertEqual(writes[:2], [
            (MILESTONES + "/211", {"start_date": START, "due_date": DUE}),
            (MILESTONES + "/212", {"state_event": "close"}),
        ])
        self.assertEqual([path for path, _ in writes], [MILESTONES + "/211", MILESTONES + "/212", ISSUES + "/501"])
        self.assertEqual(result[-1], "승인: 응 바꿔")
        self.assertEqual(self.state()["milestones"][2], rows[2])

    def test_f_pl_16_ac5_update_only_ledger_and_reconcile(self):
        source = write_plan([package()])
        sha = self.commit(source)
        self.seed([milestone(due=OLD)], [ledger()])
        self.gitlab("apply")
        path = ISSUES + "/501"
        self.assertEqual([
            (call["method"], call["resource"]) for call in self.calls() if call.get("resource") == path
        ], [("GET", path), ("PUT", path), ("GET", path)])
        self.assertEqual(len(self.writes()), 1)
        description = self.writes()[0]["fields"]["description"]
        self.assertLedgerUpdate(description, LEDGER, f"워크 패키지 기간 {OLD_PERIOD} → {PERIOD} (계획 판 1)", sha)
        for source in (source, write_plan([package()], history=((), ()))):
            with self.subTest(source=source.splitlines()[2]):
                self.commit(source)
                self.clear_calls()
                self.assertIn("같음 demo-alpha 원장에 있음", self.gitlab("plan"))
                self.assertIn("같음 demo-alpha 원장에 있음", self.gitlab("apply"))
                self.assertEqual(self.writes(), [])
        self.seed([milestone(due=OLD)], [ledger()], issue_get_overrides=[
            {"iid": 501, "after_put": True, "description": LEDGER},
        ])
        self.assertIn("실패 demo-alpha 원장 대조", self.gitlab("apply", code=1))

    def test_f_pl_16_ac5_keep_every_period_reversal(self):
        self.seed([milestone(due=OLD)], [ledger()])
        old_period = OLD_PERIOD
        for version, due in enumerate((DUE, NEW, DUE, OLD), 1):
            with self.subTest(version=version, due=due):
                history = ((),) + (("demo-alpha",),) * (version - 1)
                sha = self.commit(write_plan([package(due=due)], history=history))
                before = self.state()["ledgers"][0]["description"]
                self.clear_calls()
                self.gitlab("apply")
                writes = self.writes()
                self.assertEqual([write["resource"] for write in writes], [ISSUES + "/501"])
                new_period = f"{START}~{due}"
                what = f"워크 패키지 기간 {old_period} → {new_period} (계획 판 {version})"
                self.assertLedgerUpdate(writes[0]["fields"]["description"], before, what, sha)
                self.assertEqual(self.state()["milestones"][0]["due_date"], OLD)
                self.clear_calls()
                self.assertIn("같음 demo-alpha 원장에 있음", self.gitlab("apply"))
                self.assertEqual(self.writes(), [])
                old_period = new_period

    def test_f_pl_16_ac5_recheck_before_writing_and_handle_old_ledgers(self):
        self.commit(write_plan([package()]))
        what = f"워크 패키지 기간 {OLD_PERIOD} → {PERIOD} (계획 판 1)"
        self.seed([milestone(due=OLD)], [ledger()], issue_get_overrides=[
            {"iid": 501, "after_put": False, "description": add_change(LEDGER, what)},
        ])
        self.assertIn("같음 demo-alpha 원장에 있음", self.gitlab("apply"))
        self.assertEqual(self.writes(), [])
        cases = (
            (LEDGER.replace("원장 형식: 2", "원장 형식: 1"), "원장 형식 1, 안 함"),
            (LEDGER.replace("### 계획 변경", "### 없어진 절"), "계획 변경 절 없음, 안 함"),
        )
        for description, message in cases:
            with self.subTest(message=message):
                self.clear_calls()
                self.seed([milestone(due=OLD)], [ledger(description=description)])
                self.assertIn(f"원장 표시 demo-alpha manual#501 {what} ({message})", self.gitlab("apply", code=1))
                self.assertEqual(self.writes(), [])

    def test_f_pl_16_ac5_dropped_is_recorded_once_and_dates_stay_fixed(self):
        self.commit(write_plan([package()]))
        self.seed([milestone()], [ledger()])
        self.assertIn("같음 demo-alpha", self.gitlab("apply"))
        self.assertEqual(self.writes(), [])
        sha = self.commit(write_plan([package(dropped=TODAY)], history=((), ("demo-alpha",))))
        self.clear_calls()
        self.gitlab("apply", "--approved", "합성 승인")
        writes = self.writes()
        self.assertEqual([write["resource"] for write in writes], [ISSUES + "/501"])
        self.assertLedgerUpdate(
            writes[0]["fields"]["description"], LEDGER, "워크 패키지 계획에서 뺌 (계획 판 2)", sha,
        )
        self.clear_calls()
        self.assertIn("같음 demo-alpha 원장에 있음", self.gitlab("apply"))
        self.assertEqual(self.writes(), [])

    def test_f_pl_16_ac5_ledger_columns_and_multiline_confirmation(self):
        header = "| 추가 | 기록 | 날짜 | 사용자 문구 | 무엇 |\r\n| --- | --- | --- | --- | --- |"
        previous = LEDGER.replace("| 날짜 | 무엇 | 사용자 문구 | 기록 |\r\n| --- | --- | --- | --- |", header)
        sha = self.commit(write_plan([package()], confirm=f"{CONFIRM} | 두 칸\n둘째 줄"))
        self.seed([milestone(due=OLD)], [ledger(description=previous)])
        self.gitlab("apply")
        result = self.writes()[0]["fields"]["description"]
        row = (f"|  | {PLAN_PATH}@{sha} | {TODAY} | {CONFIRM} \\| 두 칸<br>둘째 줄 | "
               f"워크 패키지 기간 {OLD_PERIOD} → {PERIOD} (계획 판 1) |")
        self.assertIn(header + "\r\n" + row, result)
        self.assertIn("같음 demo-alpha 원장에 있음", self.gitlab("plan"))

    def test_f_pl_16_ac5_ledger_comment_line_boundaries(self):
        original = LEDGER.replace("<!--", "<!--\u2028합성 주석", 1)
        sha = self.commit(write_plan([package()]))
        self.seed([milestone(due=OLD)], [ledger(description=original)])
        self.gitlab("apply")
        writes = self.writes()
        self.assertEqual([write["resource"] for write in writes], [ISSUES + "/501"])
        self.assertLedgerUpdate(
            writes[0]["fields"]["description"], original,
            f"워크 패키지 기간 {OLD_PERIOD} → {PERIOD} (계획 판 1)", sha,
        )

    def test_f_pl_16_ac6_reads_only_validated_default_branch_ref(self):
        src = write_plan([package()])
        sha = self.commit(src)
        self.git("switch", "-c", "local-draft")
        self.commit(write_plan([package("demo-branch")]), merged=False)
        self.plan_file.write_text(write_plan([package("demo-uncommitted")]), encoding="utf-8")
        result = self.gitlab("plan", explicit_config=False)
        self.assertEqual(result[1:3], [f"계획 {PLAN_PATH}@{sha} 판 1", f"만듦 demo-alpha {PERIOD}"])
        self.commit(write_plan([package()], confirm=""))
        self.clear_calls()
        self.assertEqual(self.gitlab("apply", code=2), [f"그룹 {GROUP}", "history[1].confirm: 없음"])
        self.assertEqual([call["resource"] for call in self.calls()], [PROJECT])

    def test_f_pl_16_ac6_gitlab_plan_matches_check_errors(self):
        valid = write_plan([package()])
        cases = {
            "plan_format": valid.replace("plan_format = 1", "plan_format = 2", 1),
            "unknown key": "unknown_key = 1\n" + valid,
            "format": valid.replace("format = 1", "format = 2", 1),
            "TOML": valid + "broken = [\n",
            "size": valid + "#" * planfile.MAX_BYTES,
        }
        for case, source in cases.items():
            with self.subTest(case=case):
                self.commit(source)
                self.clear_calls()
                diagnostics = self.command("check", str(self.plan_file), code=2)
                self.assertEqual(self.gitlab("plan", code=2), [f"그룹 {GROUP}", *diagnostics])
                self.assertEqual([call["resource"] for call in self.calls()], [PROJECT])
                self.assertEqual(self.writes(), [])

    def test_f_pl_16_ac7_conflicts_dont_block_other_rows(self):
        self.commit(write_plan([
            package("demo-dupe"), package("demo-closed"), package("demo-ledgers"),
            package("demo-create"), package("demo-finished", due=NEW, dropped=TODAY),
        ]))
        self.seed([
            milestone("demo-dupe", id=211), milestone("demo-dupe", id=212),
            milestone("demo-closed", id=213, state="closed"), milestone("demo-ledgers", id=214),
            milestone("demo-finished", id=215, state="closed"),
        ], [ledger(214), ledger(214, iid=502), ledger(215, iid=503)])
        conflicts = [
            "충돌 demo-dupe 같은 제목 2개", "충돌 demo-closed 닫힌 마일스톤", "충돌 demo-ledgers 원장 2개",
        ]
        self.assertEqual(self.gitlab("plan")[2:5], conflicts)
        self.clear_calls()
        result = self.gitlab("apply", code=1)
        self.assertIn("같음 demo-finished 끝남", result)
        self.assertEqual([line for line in result if line.startswith("충돌")], conflicts)
        self.assertEqual([call["fields"].get("title") for call in self.writes()], ["demo-create"])

    def assert_token_is_scoped(self, *, writes_use_token):
        self.assertTrue(all(not call["token_set"] for call in self.calls() if call.get("method") == "GET"))
        self.assertTrue(all(call["token_set"] == writes_use_token and call["token_matches"] == writes_use_token
                            for call in self.writes()))
        self.assertFalse(any(TOKEN.encode() in file.read_bytes() for file in self.root.rglob("*") if file.is_file()))

    def test_f_pl_16_ac9_login_without_item_and_valid_token(self):
        self.commit(write_plan(self.three_packages()))
        self.env["GITLAB_TOKEN"] = TOKEN
        expected = "GitLab 주체: glab 로그인 (봇 토큰 설정 없음)"
        self.assertEqual(self.gitlab("apply").count(expected), 1)
        self.assertEqual(len(self.writes()), 3)
        self.assertEqual([call for call in self.calls() if "security_item" in call], [])
        self.assert_token_is_scoped(writes_use_token=False)
        self.seed()
        self.clear_calls()
        self.user_file.write_text('agent_token_item = "synthetic-default"\n', encoding="utf-8")
        self.assertNotIn(expected, self.gitlab("apply", "--token-item", "synthetic-selected"))
        self.assertEqual(len(self.writes()), 3)
        self.assertEqual([call["security_item"] for call in self.calls() if "security_item" in call],
                         ["synthetic-selected"])
        self.assert_token_is_scoped(writes_use_token=True)

    def test_f_pl_16_ac9_lookup_failure_and_bad_configuration(self):
        self.commit(write_plan(self.three_packages()))
        self.env["GITLAB_TOKEN"] = TOKEN
        self.user_file.write_text('agent_token_item = "synthetic-default"\n', encoding="utf-8")
        for mode in ("empty", "failed"):
            with self.subTest(mode=mode):
                self.clear_calls()
                self.seed(security=mode)
                self.assertIn("멈춤: GitLab 토큰 없음", self.gitlab("apply", "--token-item", "", code=2))
                self.assertEqual(self.writes(), [])
                self.assertEqual([call["security_item"] for call in self.calls() if "security_item" in call],
                                 ["synthetic-default"])
                self.assert_token_is_scoped(writes_use_token=False)
        self.clear_calls()
        self.user_file.write_text("agent_token_item = [", encoding="utf-8")
        self.assertIn("쓰기 토큰 설정 읽기 실패", self.gitlab("apply", code=2))
        self.assertEqual(self.writes(), [])
        self.assertEqual([call for call in self.calls() if "security_item" in call], [])
        self.assert_token_is_scoped(writes_use_token=False)

    def test_f_pl_16_ac9_dangling_user_config_stops_writes(self):
        self.commit(write_plan([package()]))
        self.user_file.symlink_to(self.root / "missing-user.toml")
        self.assertIn("쓰기 토큰 설정 읽기 실패", self.gitlab("apply", code=2))
        self.assertEqual(self.writes(), [])
        self.assertEqual([call for call in self.calls() if "security_item" in call], [])

    def test_f_pl_16_ac9_token_failures_have_no_exception_chain(self):
        settings = config.load(self.settings)
        self.seed(security="failed", fail=[{"method": "POST", "path": MILESTONES, "status": 403}])
        with patch.dict("os.environ", self.env, clear=True):
            with self.assertRaises(gitlab_cmd.ApplyError) as lookup:
                gitlab_cmd._write_environment("synthetic-token")
            with self.assertRaises(gitlab_cmd.ApplyError) as write:
                gitlab_cmd._write(settings, "demo-alpha", {**self.env, "GITLAB_TOKEN": TOKEN},
                                  MILESTONES, (), method="POST")
        for failure, message in ((lookup, "멈춤: GitLab 토큰 없음"), (write, "멈춤: GitLab 쓰기 거부 403")):
            with self.subTest(message=message):
                error = failure.exception
                self.assertEqual(str(error), message)
                self.assertEqual(error.code, 2)
                self.assertIsNone(error.__context__)
                self.assertIsNone(error.__cause__)

    def test_f_pl_16_ac9_invalid_token_lookup_invocation_stops_writes(self):
        self.commit(write_plan([package()]))
        for item, executable in (
            (r"synthetic\u0000item", self.env["PLAN_SECURITY"]),
            ("synthetic-token", str(self.root / "missing-security")),
        ):
            with self.subTest(item=item):
                self.clear_calls()
                self.user_file.write_text(f'agent_token_item = "{item}"\n', encoding="utf-8")
                self.env["PLAN_SECURITY"] = executable
                self.assertIn("멈춤: GitLab 토큰 없음", self.gitlab("apply", code=2))
                self.assertEqual(self.writes(), [])
                self.assertEqual([call for call in self.calls() if "security_item" in call], [])

    def test_f_pl_16_ac9_denied_write_never_falls_back(self):
        self.commit(write_plan(self.three_packages()))
        self.env["GITLAB_TOKEN"] = TOKEN
        for status in (401, 403):
            with self.subTest(status=status):
                self.clear_calls()
                self.seed(fail=[{"method": "POST", "path": MILESTONES, "status": status}])
                result = self.gitlab("apply", "--token-item", "synthetic-token", code=2)
                self.assertIn(f"멈춤: GitLab 쓰기 거부 {status}", result)
                self.assertEqual([call["fields"]["title"] for call in self.writes()], ["demo-alpha"])
                self.assert_token_is_scoped(writes_use_token=True)

    def test_f_pl_16_ac9_approved_writes_only_trigger_token_lookup(self):
        self.commit(write_plan([package()]))
        self.seed([milestone(due=OLD)])
        self.user_file.write_text("agent_token_item = [", encoding="utf-8")
        self.assertIn(f"날짜 demo-alpha {OLD_PERIOD} → {PERIOD} ⚠ (승인 없어 안 함)", self.gitlab("apply", code=1))
        self.assertEqual(self.writes(), [])
        self.assertEqual([call for call in self.calls() if "security_item" in call], [])
