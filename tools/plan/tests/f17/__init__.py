"""F-PL-17 합성 PM HTTP 서버와 응답 행."""

import json
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

LOGIN = "/api/auth/login"
LOGOUT = "/api/auth/logout"
BOOTSTRAP = "/api/bootstrap?project_id=synthetic-project"
LINKS = "/api/work-package-links/"
PROJECT_QUERY = "?project_id=synthetic-project"
USER = "synthetic-pm-writer"
ITEM = "synthetic-pm-item"
PASSWORD = "pm-test-password-0001"
COOKIE = "project_manager_session"
SESSION = "synthetic-pm-session-0001"
UPDATED = "2032-04-01T12:34:56.789Z"
TARGET = "synthetic-phase-1"
OTHER = "synthetic-phase-2"
ABSENT = "synthetic-phase-3"
ALPHA, BETA, GAMMA, DELTA = 301, 302, 303, 304


def task(mid, task_id=None, **fields):
    return {
        "id": task_id or f"synthetic-task-{mid}", "external_source": "gitlab",
        "parent_id": None, "gitlab_milestone_id": mid, **fields,
    }


def link(mid, phase, group=None):
    return {
        "gitlab_milestone_id": mid, "milestone_id": phase,
        "work_group_id": group, "updated_at": UPDATED,
    }


def snapshot(*mids, links=()):
    return {
        "tasks": [task(mid) for mid in mids],
        "milestones": [
            {"id": TARGET, "external_source": None},
            {"id": OTHER, "external_source": None},
            {"id": ABSENT, "external_source": "gitlab"},
        ],
        "work_package_links": list(links),
    }


class FakePM(HTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), PMHandler)
        self.calls = []
        self.state = snapshot(ALPHA)
        self.login_status = 200
        self.logout_status = 200
        self.session = None
        self.location = None
        self.reads = 0
        self.on_read = lambda server: server.state
        self.on_patch = lambda server: (200, {})
        self.thread = Thread(target=self.serve_forever, kwargs={"poll_interval": 0.01})
        self.thread.start()

    def close(self):
        self.shutdown()
        self.thread.join()
        self.server_close()

    def dispatch(self, method, path, body, cookie):
        self.calls.append((method, path, deepcopy(body)))
        if (method, path) == ("POST", LOGIN):
            if self.login_status == 200 and body != {"username": USER, "password": PASSWORD}:
                return 401, {}
            if self.login_status == 200:
                self.session = SESSION
            return self.login_status, {}
        if self.session is None or cookie != f"{COOKIE}={self.session}":
            return 401, {"error": "no session"}
        if (method, path) == ("POST", LOGOUT):
            if self.logout_status == 200:
                self.session = None
            return self.logout_status, {}
        if (method, path) == ("GET", BOOTSTRAP):
            self.reads += 1
            return 200, self.on_read(self)
        if method == "PATCH" and path.startswith(LINKS) and path.endswith(PROJECT_QUERY):
            status, response = self.on_patch(self)
            if status == 200:
                mid = int(path.removeprefix(LINKS).removesuffix(PROJECT_QUERY))
                self.state["work_package_links"].append(link(mid, body["milestone_id"], body["work_group_id"]))
            return status, response
        return 404, {"error": "unknown request"}


class PMHandler(BaseHTTPRequestHandler):
    def handle_request(self):
        size = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(size)) if size else None
        previous_session = self.server.session
        code, result = self.server.dispatch(self.command, self.path, body, self.headers.get("Cookie"))
        data = json.dumps(result).encode("utf-8")
        self.send_response(code)
        if self.path == LOGIN and code == 200:
            self.send_header("Set-Cookie", f"{COOKIE}={self.server.session}; Path=/; HttpOnly")
        elif self.server.session != previous_session:
            cookie = self.server.session or "; Max-Age=0"
            self.send_header("Set-Cookie", f"{COOKIE}={cookie}; Path=/; HttpOnly")
        if 300 <= code < 400:
            self.send_header("Location", self.server.location)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_POST = do_GET = do_PATCH = handle_request

    def log_message(self, *args):
        pass
