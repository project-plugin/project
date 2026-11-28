"""F-PL-17 계획 쌍, PM 패치, 로컬 전용 요청의 합성 사례."""

import socket
import sys
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

from tools.plan import plan, pmlink
from tools.plan.tests.f16 import CONFIRM, GROUP, HOST, MILESTONES, PROJECT, Sandbox, milestone, package, write_plan
from tools.plan.tests.f17 import (
    ABSENT, ALPHA, BETA, BOOTSTRAP, COOKIE, DELTA, GAMMA, ITEM, LINKS, LOGIN, LOGOUT, OTHER,
    PASSWORD, PROJECT_QUERY, SESSION, TARGET, USER, FakePM, link, snapshot, task,
)


class PMLinkTest(Sandbox):
    def setUp(self):
        super().setUp()
        self.base_config = self.settings.read_text(encoding="utf-8")
        self.set_url("http://127.0.0.1:0")
        self.set_login()
        self.security_calls = self.root / "pm-security.calls"
        self.env.update(
            PLAN_TEST_PM_SECURITY_CALLS=str(self.security_calls),
            PLAN_TEST_PM_PASSWORD=PASSWORD,
            PLAN_TEST_PM_ITEM=ITEM,
        )
        security = self.root / "security"
        security.write_text(
            '#!/bin/sh\n'
            'test "$#" -eq 4 && test "$1" = find-generic-password && '
            'test "$2" = -s && test "$3" = "$PLAN_TEST_PM_ITEM" && test "$4" = -w || exit 43\n'
            'printf "keychain\\n" >> "$PLAN_TEST_PM_SECURITY_CALLS"\n'
            'printf "%s\\n" "$PLAN_TEST_PM_PASSWORD"\n'
            'exit "${PLAN_TEST_PM_SECURITY_EXIT:-0}"\n',
            encoding="utf-8",
        )

    def set_login(self, user=USER, item=ITEM):
        values = {"pm_login_user": user, "pm_login_item": item}
        self.user_file.write_text(
            "".join(f'{key} = "{value}"\n' for key, value in values.items() if value is not None),
            encoding="utf-8",
        )

    def set_url(self, url, extra=""):
        self.settings.write_text(
            self.base_config + f'pm_url = "{url}"\npm_project_id = "synthetic-project"\n' + extra,
            encoding="utf-8",
        )

    def start_pm(self, state=None):
        server = FakePM()
        self.addCleanup(server.close)
        self.set_url(f"http://127.0.0.1:{server.server_port}")
        if state is not None:
            server.state = state
        return server

    def merged(self, packages, ids, *, unmerged=False):
        rows = [package(slug, milestone=phase) for slug, phase in packages]
        source = write_plan(rows)
        source = source.replace('planned = "2032-03-15"', 'planned = "2032-04-30"')
        source = source.replace('id = "P2"\n', f'id = "P2"\npm_milestone_id = "{TARGET}"\n')
        source = source.replace('id = "P3"\n', f'id = "P3"\npm_milestone_id = "{ABSENT}"\n')
        self.commit(source)
        if unmerged:
            self.commit(source.replace(TARGET, OTHER), merged=False)
        self.seed([milestone(slug, id=mid) for slug, mid in ids])

    def one_pair(self):
        self.merged([("demo-alpha", "P2")], [("demo-alpha", ALPHA)])

    def four_pairs(self):
        slugs = ["demo-alpha", "demo-beta", "demo-gamma", "demo-delta"]
        self.merged(list(zip(slugs, ("P2", "P2", "P1", "P3"))),
                    list(zip(slugs, (ALPHA, BETA, GAMMA, DELTA))), unmerged=True)
        return self.start_pm(snapshot(ALPHA, BETA, GAMMA, DELTA, links=[link(BETA, OTHER, "G1")]))

    def run_link(self, code=0, *, wait=0, extra=()):
        output, errors = StringIO(), StringIO()
        with patch.dict("os.environ", self.env, clear=True), redirect_stdout(output), redirect_stderr(errors):
            result = plan.main(["--config", str(self.settings), "pm-link", "--wait-seconds", str(wait), *extra])
        for secret in self.secrets():
            self.assertNotIn(secret, output.getvalue() + errors.getvalue(), "표준 출력·오류에 자격 증명 누출")
        self.assertEqual(result, code, (output.getvalue(), errors.getvalue()))
        self.assertEqual(errors.getvalue(), "")
        return output.getvalue().splitlines()

    def patches(self, server):
        return [(path, body) for method, path, body in server.calls if method == "PATCH"]

    def test_f_pl_17_ac1_only_approved_pairs(self):
        server = self.four_pairs()
        self.assertEqual(self.run_link(1), [
            f"그룹 {GROUP}", "연결 demo-alpha → P2", "다름 demo-beta 손 연결 유지",
            "연결 안 함 demo-gamma pm_milestone_id 없음", f"대상 마일스톤 없음 demo-delta {ABSENT}",
            "합계 연결 1 같음 0 손 연결 유지 1 연결 안 함 1 대상 마일스톤 없음 1 사본 없음 0 실패 0",
        ])
        self.assertEqual(self.patches(server), [(f"{LINKS}{ALPHA}{PROJECT_QUERY}", {
            "milestone_id": TARGET, "task_id": task(ALPHA)["id"], "work_group_id": None,
        })])
        self.assertEqual(server.state["work_package_links"][0], link(BETA, OTHER, "G1"))

    def test_f_pl_17_ac2_reapply_without_patch(self):
        server = self.four_pairs()
        self.run_link(1)
        before = deepcopy(server.state["work_package_links"])
        server.calls.clear()
        result = self.run_link(1)
        self.assertIn("같음 demo-alpha", result)
        self.assertIn("다름 demo-beta 손 연결 유지", result)
        self.assertEqual(self.patches(server), [])
        self.assertEqual(server.state["work_package_links"], before)

    def test_f_pl_17_ac3_only_missing_tasks_wait(self):
        ids = [("demo-alpha", ALPHA), ("demo-beta", BETA), ("demo-gamma", GAMMA)]
        self.merged([(slug, "P2") for slug, _ in ids], ids)
        server = self.start_pm(snapshot(ALPHA, BETA))
        self.assertIn("사본 없음 demo-gamma", self.run_link(1))
        self.assertEqual(len(self.patches(server)), 2)
        server.state = snapshot(ALPHA, BETA)
        server.calls.clear()
        now = 0

        def sleep(seconds):
            nonlocal now
            self.assertEqual(len(self.patches(server)), 2)
            now += seconds

        def read(fake):
            if now >= 60 and len(fake.state["tasks"]) == 2:
                fake.state["tasks"].append(task(GAMMA))
            return fake.state

        server.on_read = read
        with patch.object(pmlink, "time", SimpleNamespace(monotonic=lambda: now, sleep=sleep)):
            self.assertIn("연결 demo-gamma → P2", self.run_link(wait=120))
        self.assertEqual(now, 60)
        self.assertEqual(len(self.patches(server)), 3)

    def test_f_pl_17_ac4_retry_once_with_new_task(self):
        self.one_pair()
        server = self.start_pm()
        for terminal in (200, 409):
            with self.subTest(terminal=terminal):
                server.state = snapshot(ALPHA)
                server.calls.clear()

                def on_patch(fake):
                    if len(self.patches(fake)) == 1:
                        fake.state["tasks"] = [task(ALPHA, "synthetic-task-refreshed")]
                        return 409, {}
                    return terminal, {}

                server.on_patch = on_patch
                self.assertIn("연결 demo-alpha → P2" if terminal == 200 else "실패 demo-alpha 409",
                              self.run_link(int(terminal != 200)))
                self.assertEqual([body["task_id"] for _, body in self.patches(server)],
                                 [task(ALPHA)["id"], "synthetic-task-refreshed"])
                self.assertEqual([method for method, _, _ in server.calls],
                                 ["POST", "GET", "GET", "PATCH", "GET", "PATCH", "POST"])
                self.assertEqual(server.calls[-1], ("POST", LOGOUT, None))

    def test_f_pl_17_ac5_missing_or_failed_keychain(self):
        self.one_pair()
        self.check_keychain_failures()

    def check_keychain_failures(self, server=None):
        cases = [
            (USER, None, PASSWORD, "0", False), (USER, ITEM, "", "0", True),
            (USER, ITEM, PASSWORD, "44", True), (None, ITEM, PASSWORD, "0", False),
            ("", ITEM, PASSWORD, "0", False), ("<사용자>", ITEM, PASSWORD, "0", False),
        ]
        for user, item, password, status, invoked in cases:
            with self.subTest(user=user, item=item, status=status):
                self.clear_calls()
                self.security_calls.unlink(missing_ok=True)
                self.set_login(user, item)
                self.env.update(PLAN_TEST_PM_PASSWORD=password, PLAN_TEST_PM_SECURITY_EXIT=status)
                transport = pmlink.PMClient._request if server is not None else None
                with patch.object(pmlink.PMClient, "_request", autospec=True, side_effect=transport) as request:
                    self.assertIn("멈춤: PM 로그인 정보 없음", self.run_link(2))
                request.assert_not_called()
                if server is not None:
                    self.assertEqual(server.calls, [])
                self.assertEqual(self.security_calls.exists(), invoked)
                self.assertEqual(bool(self.calls()), invoked)
                self.assert_no_file_leaks()

    def test_f_pl_17_ac5_keychain_failures_leave_pm_request_log_empty(self):
        self.one_pair()
        self.check_keychain_failures(self.start_pm())

    def secrets(self):
        return {PASSWORD, COOKIE, SESSION, self.env["PLAN_TEST_PM_PASSWORD"]} - {""}

    def assert_no_file_leaks(self):
        for path in self.root.rglob("*"):
            if path.is_file():
                contents = path.read_bytes()
                for secret in self.secrets():
                    self.assertNotIn(secret.encode(), contents, f"임시 파일에 자격 증명 누출 {path.relative_to(self.root)}")

    def test_f_pl_17_ac5_leak_checks_detect_attempted_password(self):
        password = "wrong-synthetic-password"
        self.env["PLAN_TEST_PM_PASSWORD"] = password
        for stream in ("stdout", "stderr"):
            with self.subTest(stream=stream):
                def leak(_):
                    print(password, file=getattr(sys, stream))
                    return 2

                with patch.object(plan, "main", side_effect=leak), self.assertRaisesRegex(AssertionError, "누출"):
                    self.run_link(2)
        (self.root / "synthetic.log").write_text(password, encoding="utf-8")
        with self.assertRaisesRegex(AssertionError, "누출"):
            self.assert_no_file_leaks()

    def test_f_pl_17_ac5_login_denied_and_valid_credentials(self):
        self.one_pair()
        server = self.start_pm()
        for status, simulated, password in ((401, 200, "wrong-synthetic-password"), (429, 429, PASSWORD)):
            with self.subTest(status=status):
                server.calls.clear()
                server.login_status = simulated
                self.env["PLAN_TEST_PM_PASSWORD"] = password
                self.assertIn(f"멈춤: PM 로그인 실패 {status}", self.run_link(2))
                self.assertEqual(server.calls, [("POST", LOGIN, {"username": USER, "password": password})])
                self.assert_no_file_leaks()
        server.calls.clear()
        server.login_status = 200
        self.env["PLAN_TEST_PM_PASSWORD"] = PASSWORD
        self.run_link()
        self.assertEqual(server.calls[0], ("POST", LOGIN, {"username": USER, "password": PASSWORD}))
        self.assertEqual(len(self.patches(server)), 1)
        self.assert_no_file_leaks()

    def test_f_pl_17_ac5_redacts_session_when_patch_changes_cookie(self):
        self.one_pair()
        server = self.start_pm()
        for session in ("synthetic-replacement-session", None):
            with self.subTest(session=session):
                server.calls.clear()

                def on_patch(fake):
                    fake.session = session
                    secrets = f"{COOKIE}={SESSION} {PASSWORD}"
                    if session:
                        secrets += f" {session}"
                    return 400, {"error": secrets}

                server.on_patch = on_patch
                expected = "실패 demo-alpha 400 [가림]=[가림] [가림]"
                if session:
                    expected += " [가림]"
                self.assertIn(expected, self.run_link(1))
                self.assertEqual(len(self.patches(server)), 1)
                self.assert_no_file_leaks()

    def test_f_pl_17_ac6_allowed_requests_only(self):
        server = self.four_pairs()
        self.run_link(1)
        self.run_link(1)
        self.assertEqual([(method, path) for method, path, _ in server.calls], [
            ("POST", LOGIN), ("GET", BOOTSTRAP), ("GET", BOOTSTRAP),
            ("PATCH", f"{LINKS}{ALPHA}{PROJECT_QUERY}"), ("POST", LOGOUT),
            ("POST", LOGIN), ("GET", BOOTSTRAP), ("POST", LOGOUT),
        ])
        self.assertTrue(all(body["milestone_id"] is not None for _, body in self.patches(server)))
        self.assertIsNone(server.session)

    def test_f_pl_17_ac6_logout_failure_preserves_link_result(self):
        self.one_pair()
        server = self.start_pm()
        server.logout_status = 302
        server.location = "/api/auth/logout"
        self.assertIn("연결 demo-alpha → P2", self.run_link())
        self.assertEqual([call for call in server.calls if call[1] == LOGOUT], [("POST", LOGOUT, None)])

    def test_f_pl_17_ac8_remote_rejected_before_external_calls(self):
        for host in ("192.0.2.10", "pm.example.test", "0.0.0.0", "localhost.example.test"):
            for extra in ("", "pm_allow_remote = true\n"):
                with self.subTest(host=host, extra=extra):
                    self.set_url(f"http://{host}:4173", extra)
                    with patch.object(socket.socket, "connect") as connect, \
                            patch.object(pmlink.PMClient, "_request") as request:
                        self.assertIn(f"멈춤: PM 주소가 로컬 호스트가 아님 {host}", self.run_link(2))
                    request.assert_not_called()
                    connect.assert_not_called()
                    self.assertEqual(self.calls(), [])
                    self.assertFalse(self.security_calls.exists())

    def test_f_pl_17_ac8_redirect_and_proxy(self):
        self.one_pair()
        server = self.start_pm()
        peer = ("127.0.0.1", server.server_port)
        connections = []
        real_connect = socket.socket.connect

        def connect(sock, address):
            connections.append(address)
            self.assertEqual(address, peer)
            return real_connect(sock, address)

        def resolve(host, port, *args, **kwargs):
            address = ("127.0.0.1" if host == "localhost" else host, port)
            return [(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", address)]

        server.login_status = 302
        for location, code, line in (
            ("http://192.0.2.10:4173/api/auth/login", 2, "멈춤: PM 주소가 로컬 호스트가 아님 192.0.2.10"),
            ("/api/auth/login", 1, "PM 읽기 실패 3xx"),
        ):
            with self.subTest(location=location):
                server.calls.clear()
                connections.clear()
                server.location = location
                with patch.object(socket.socket, "connect", new=connect):
                    self.assertIn(line, self.run_link(code))
                self.assertEqual([(method, path) for method, path, _ in server.calls], [("POST", LOGIN)])
                self.assertEqual(connections, [peer])
        server.login_status = 200
        proxy = "http://192.0.2.10:3128"
        self.env.update(http_proxy=proxy, HTTP_PROXY=proxy, ALL_PROXY=proxy)
        for host in ("127.0.0.1", "localhost"):
            self.set_url(f"http://{host}:{server.server_port}")
            server.state = snapshot(ALPHA)
            server.calls.clear()
            connections.clear()
            with patch.object(socket.socket, "connect", new=connect), \
                    patch.object(socket, "getaddrinfo", side_effect=resolve):
                self.run_link()
            self.assertEqual(len(self.patches(server)), 1)
            self.assertEqual(connections, [peer] * 5)

    def test_f_pl_17_ac8_localhost_rejects_non_loopback_resolution(self):
        self.set_url("http://localhost:4173")
        loopback = (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("127.0.0.1", 4173))
        remote = (*loopback[:-1], ("192.0.2.10", 4173))
        for addresses in ([remote], [loopback, remote], []):
            with self.subTest(addresses=addresses), \
                    patch.object(socket, "getaddrinfo", return_value=addresses) as resolve, \
                    patch.object(socket.socket, "connect") as connect, \
                    patch.object(pmlink, "_password") as password:
                self.assertEqual(self.run_link(2), [f"그룹 {GROUP}", "멈춤: PM 주소가 로컬 호스트가 아님 localhost"])
                resolve.assert_called_once_with("localhost", 4173, type=socket.SOCK_STREAM)
                connect.assert_not_called()
                password.assert_not_called()
                self.assertEqual(self.calls(), [])

    def test_f_pl_17_ac8_localhost_connects_only_to_checked_addresses(self):
        self.one_pair()
        self.set_url("http://localhost:4173")
        ips = [("::1", 4173, 0, 0), ("127.0.0.1", 4173)]
        addresses = [
            (family, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ip)
            for family, ip in zip((socket.AF_INET6, socket.AF_INET), ips)
        ]
        with patch.object(socket, "getaddrinfo", return_value=addresses) as resolve, \
                patch.object(socket.socket, "connect", side_effect=ConnectionRefusedError) as connect:
            self.assertEqual(self.run_link(1), [f"그룹 {GROUP}", "PM 읽기 실패"])
        resolve.assert_called_once_with("localhost", 4173, type=socket.SOCK_STREAM)
        self.assertEqual([call.args[0] for call in connect.call_args_list], ips)

    def test_f_pl_17_ac8_ipv6_loopback_is_allowed(self):
        self.one_pair()
        self.set_url("http://[::1]:4173")
        with patch.object(socket.socket, "connect", side_effect=ConnectionRefusedError) as connect:
            self.assertEqual(self.run_link(1), [f"그룹 {GROUP}", "PM 읽기 실패"])
        connect.assert_called_once_with(("::1", 4173, 0, 0))

    def test_f_pl_17_ac9_preserve_existing_and_new_manual_links(self):
        self.one_pair()
        server = self.start_pm()
        for initial, phase, group, line in (
            (True, OTHER, "G1", "다름 demo-alpha 손 연결 유지"),
            (False, OTHER, "G2", "다름 demo-alpha 손 연결 유지"),
            (False, TARGET, "G2", "같음 demo-alpha"),
            (False, None, None, "연결 demo-alpha → P2"),
        ):
            with self.subTest(initial=initial, phase=phase):
                hand_link = link(ALPHA, phase, group)
                server.state = snapshot(ALPHA, links=[hand_link] if initial else ())
                server.calls.clear()
                server.reads = 0

                def on_read(fake):
                    if not initial and phase is not None and fake.reads == 2:
                        fake.state["work_package_links"].append(hand_link)
                    return fake.state

                server.on_read = on_read
                self.assertIn(line, self.run_link())
                if phase is None:
                    self.assertEqual(len(self.patches(server)), 1)
                    self.assertIsNone(self.patches(server)[0][1]["work_group_id"])
                else:
                    self.assertEqual(self.patches(server), [])
                    self.assertEqual(server.state["work_package_links"], [hand_link])
                    self.assertEqual([call[:2] for call in server.calls[-2:]], [("GET", BOOTSTRAP), ("POST", LOGOUT)])

    def test_f_pl_17_ac9_manual_link_appears_after_conflict(self):
        self.one_pair()
        server = self.start_pm()
        hand_link = link(ALPHA, None, "G3")

        def on_patch(fake):
            fake.state["work_package_links"].append(hand_link)
            return 409, {}

        server.on_patch = on_patch
        self.assertIn("다름 demo-alpha 손 연결 유지", self.run_link())
        self.assertEqual(len(self.patches(server)), 1)
        self.assertEqual(server.state["work_package_links"], [hand_link])

    def test_f_pl_17_ac10_malformed_bootstrap_fails_closed(self):
        self.one_pair()
        server = self.start_pm()
        cases = [
            ("work_package_links", None), ("work_package_links", {}), ("tasks", None), ("milestones", None),
            ("work_package_links", [link(str(ALPHA), TARGET)]),
            ("work_package_links", [dict(link(ALPHA, TARGET), updated_at="invalid")]),
            ("tasks", [{"external_source": "gitlab"}]),
            ("milestones", [{"id": True}]),
        ]
        for key, value in cases:
            with self.subTest(key=key, value=value):
                invalid = snapshot(ALPHA)
                if value is None:
                    del invalid[key]
                else:
                    invalid[key] = value
                server.calls.clear()
                server.on_read = lambda fake: invalid
                self.assertIn(f"PM 읽기 실패 형식 {key}", self.run_link(1))
                self.assertEqual(self.patches(server), [])
        invalid = snapshot(ALPHA)
        del invalid["work_package_links"]
        server.reads = 0
        server.on_read = lambda fake: fake.state if fake.reads == 1 else invalid
        self.assertIn("PM 읽기 실패 형식 work_package_links", self.run_link(1))
        self.assertEqual(self.patches(server), [])
        self.assertEqual(server.calls[-1], ("POST", LOGOUT, None))
        server.on_read = lambda fake: fake.state
        self.run_link()
        self.assertEqual(len(self.patches(server)), 1)

    def test_f_pl_17_ac10_bootstrap_accepts_sparse_rows_and_numeric_ids(self):
        state = snapshot(links=[link(BETA, TARGET)])
        state["tasks"] = [
            {"id": 1}, {"id": "synthetic-task-manual", "parent_id": 1},
            {"id": 22, "external_source": "gitlab", "gitlab_milestone_id": ALPHA},
            task(ALPHA, "synthetic-child-task", parent_id=22),
            {"id": "synthetic-unlinked-task", "external_source": "gitlab"},
        ]
        state["milestones"] = [{"id": TARGET}, {"id": 23}, {"id": ABSENT, "external_source": "gitlab"}]
        parsed = pmlink.Snapshot.parse(state)
        self.assertEqual(parsed.tasks, {ALPHA: "22"})
        self.assertEqual(parsed.milestones, {TARGET, "23"})
        self.assertEqual(parsed.links, {BETA: TARGET})

    def test_f_pl_17_ac11_missing_gitlab_settings_exit_two(self):
        configured = self.settings.read_text(encoding="utf-8")
        for key, value in (("host", HOST), ("ledger_repo", "manual")):
            with self.subTest(key=key), patch.object(pmlink.PMClient, "_request") as request:
                self.settings.write_text(configured.replace(f'{key} = "{value}"\n', ""), encoding="utf-8")
                self.assertEqual(self.run_link(2), [f"그룹 {GROUP}", f"[git] {key} 설정 없음"])
                request.assert_not_called()
                self.assertEqual(self.calls(), [])
                self.assertFalse(self.security_calls.exists())

    def test_f_pl_17_ac11_invalid_merged_plan_exit_two(self):
        self.one_pair()
        valid = self.plan_file.read_text(encoding="utf-8")
        self.commit(valid.replace(f'confirm = "{CONFIRM}"', 'confirm = ""'))
        self.commit(valid, merged=False)
        with patch.object(pmlink.PMClient, "_request") as request:
            result = self.run_link(2)
        self.assertEqual(result[0], f"그룹 {GROUP}")
        self.assertRegex(result[1], r"^history\[.*\]\.confirm: 없음$")
        self.assertEqual(len(result), 2)
        request.assert_not_called()
        self.assertEqual([call["resource"] for call in self.calls()], [PROJECT])
        self.assertFalse(self.security_calls.exists())

    def test_f_pl_17_ac11_missing_pm_settings_exit_two(self):
        self.settings.write_text(self.base_config, encoding="utf-8")
        with patch.object(pmlink.PMClient, "_request") as request:
            self.assertEqual(self.run_link(2), [f"그룹 {GROUP}", "PM 설정 없음"])
        request.assert_not_called()
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.security_calls.exists())

    def test_f_pl_17_ac6_pm_unavailable_during_login(self):
        self.one_pair()
        self.set_url("http://127.0.0.1:4173")
        for error in (ConnectionRefusedError, TimeoutError):
            with self.subTest(error=error), patch.object(socket.socket, "connect", side_effect=error) as connect:
                self.assertEqual(self.run_link(1), [f"그룹 {GROUP}", "PM 읽기 실패"])
                connect.assert_called_once_with(("127.0.0.1", 4173))

    def test_f_pl_17_ac6_first_unlinked_project_error_stops_patches(self):
        ids = [("demo-alpha", ALPHA), ("demo-beta", BETA)]
        self.merged([(slug, "P2") for slug, _ in ids], ids)
        server = self.start_pm(snapshot(ALPHA, BETA))
        message = "GitLab 연동이 없는 프로젝트입니다."
        server.on_patch = lambda fake: (400, {"error": message})
        self.assertEqual(self.run_link(1), [
            f"그룹 {GROUP}", f"실패 demo-alpha 400 {message}",
            "합계 연결 0 같음 0 손 연결 유지 0 연결 안 함 0 대상 마일스톤 없음 0 사본 없음 0 실패 1",
        ])
        self.assertEqual([path for path, _ in self.patches(server)], [f"{LINKS}{ALPHA}{PROJECT_QUERY}"])
        self.assertEqual(server.calls[-1], ("POST", LOGOUT, None))

    def test_f_pl_17_ac11_gitlab_error_precedes_keychain_and_pm(self):
        self.one_pair()
        self.seed(fail=[{"method": "GET", "path": MILESTONES, "status": 500}])
        with patch.object(pmlink.PMClient, "_request") as request:
            self.assertEqual(self.run_link(1), [f"그룹 {GROUP}", f"GitLab 읽기 실패 {MILESTONES} 500"])
        request.assert_not_called()
        self.assertEqual([call["method"] for call in self.calls()], ["GET", "GET"])
        self.assertFalse(self.security_calls.exists())
