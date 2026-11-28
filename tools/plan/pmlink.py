"""승인한 계획의 워크 패키지를 로컬 PM 사본에 연결한다."""

from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import time
import tomllib
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from http.client import HTTPException
from http.cookiejar import CookieJar
from ipaddress import ip_address
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlsplit
from urllib.request import (
    HTTPCookieProcessor, HTTPHandler, HTTPRedirectHandler, HTTPSHandler, ProxyHandler, Request, build_opener,
)

if __package__:
    from . import config, gitlab_cmd
else:
    import config
    import gitlab_cmd


LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
SESSION_COOKIE = "project_manager_session"
LOGIN = "/api/auth/login"
LOGOUT = "/api/auth/logout"
NO_GITLAB = "GitLab 연동이 없는 프로젝트입니다."
SUMMARY = ("연결", "같음", "손 연결 유지", "연결 안 함", "대상 마일스톤 없음", "사본 없음", "실패")


class PMError(Exception):
    def __init__(self, message: str, code: int = 1):
        super().__init__(message)
        self.code = code


def _nonlocal(host: str) -> PMError:
    return PMError(f"멈춤: PM 주소가 로컬 호스트가 아님 {host}", 2)


def _localhost_addresses(port: int) -> list[tuple]:
    try:
        addresses = socket.getaddrinfo("localhost", port, type=socket.SOCK_STREAM)
    except OSError:
        raise _nonlocal("localhost") from None
    if not addresses or any(not ip_address(address[0]).is_loopback for *_, address in addresses):
        raise _nonlocal("localhost")
    return addresses


def _pm_address(settings: config.ProjectConfig) -> tuple[str, str, list[tuple]]:
    plan = settings.data["plan"]
    url, project = plan.get("pm_url"), plan.get("pm_project_id")
    if not all(isinstance(value, str) and value.strip() for value in (url, project)):
        raise PMError("PM 설정 없음", 2)
    try:
        parts = urlsplit(url)
        host, port = parts.hostname, parts.port
    except ValueError:
        raise PMError("PM 주소 형식", 2) from None
    if host and host not in LOCAL_HOSTS:
        raise _nonlocal(host)
    if not host or parts.scheme not in ("http", "https") or parts.username is not None:
        raise PMError("PM 주소 형식", 2)
    default_port = 443 if parts.scheme == "https" else 80
    addresses = _localhost_addresses(port if port is not None else default_port) if host == "localhost" else []
    authority = "[::1]" if host == "::1" else host
    if port is not None:
        authority = f"{authority}:{port}"
    return f"{parts.scheme}://{authority}", project, addresses


def _login_settings(args: argparse.Namespace) -> tuple[str, str]:
    values = {}
    if args.login_user is None or args.login_item is None:
        try:
            with (Path.home() / ".config/project/user.toml").open("rb") as stream:
                values = tomllib.load(stream)
        except (OSError, UnicodeError, tomllib.TOMLDecodeError):
            pass
    username = args.login_user if args.login_user is not None else values.get("pm_login_user")
    item = args.login_item if args.login_item is not None else values.get("pm_login_item")
    if not all(isinstance(value, str) and value.strip() and not value.lstrip().startswith("<")
               for value in (username, item)):
        raise PMError("멈춤: PM 로그인 정보 없음", 2)
    return username, item


def _password(item: str) -> str:
    command = [os.environ.get("PLAN_SECURITY") or "security", "find-generic-password", "-s", item, "-w"]
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8", check=True)
    except (OSError, UnicodeError, ValueError, subprocess.CalledProcessError):
        raise PMError("멈춤: PM 로그인 정보 없음", 2) from None
    password = result.stdout.rstrip("\r\n")
    if not password.strip():
        raise PMError("멈춤: PM 로그인 정보 없음", 2)
    return password


class NoRedirect(HTTPRedirectHandler):
    def http_error_302(self, req, fp, code, msg, headers):
        raise HTTPError(req.full_url, code, msg, headers, fp)

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


class LoopbackHandler(HTTPHandler, HTTPSHandler):
    def __init__(self, addresses: list[tuple]):
        super().__init__()
        self.addresses = addresses

    def do_open(self, http_class, req, **http_conn_args):
        def connection(host, **kwargs):
            client = http_class(host, **kwargs)
            # Host 헤더와 TLS의 이름은 유지하고 TCP 연결에는 검사한 주소만 쓴다.
            client._create_connection = self._connect
            return client

        return super().do_open(connection, req, **http_conn_args)

    def _connect(self, _address, timeout, _source_address):
        for family, socktype, proto, _, address in self.addresses:
            try:
                sock = socket.socket(family, socktype, proto)
            except OSError:
                continue
            try:
                sock.settimeout(timeout)
                sock.connect(address)
                return sock
            except OSError:
                sock.close()
        raise OSError("루프백 연결 실패")


# CP-24: PM 요청과 응답 형식의 경계.
class PMClient:
    def __init__(self, origin: str, project: str, addresses: list[tuple]):
        self.origin = origin
        self.query = urlencode({"project_id": project})
        self.cookies = CookieJar()
        handlers = [LoopbackHandler(addresses)] if addresses else []
        self.opener = build_opener(ProxyHandler({}), NoRedirect(), HTTPCookieProcessor(self.cookies), *handlers)
        self.password = ""
        self.session_values: set[str] = set()

    def _request(self, method: str, path: str, body: dict | None = None) -> tuple[int, bytes]:
        url = self.origin + path
        headers = {"Content-Type": "application/json"} if body is not None else {}
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = Request(url, data=data, headers=headers, method=method)
        try:
            try:
                response = self.opener.open(request, timeout=20)
            except HTTPError as error:
                response = error
            with response:
                # 이후 응답이 쿠키를 교체하거나 지워도 앞서 받은 값을 가린다.
                self.session_values.update(cookie.value for cookie in self.cookies if cookie.name == SESSION_COOKIE)
                code = response.code
                if path == LOGOUT:
                    return code, b""
                if 300 <= code < 400:
                    host = _redirect_host(url, response.headers.get("Location"))
                    if host and host not in LOCAL_HOSTS:
                        raise _nonlocal(self._safe_error(host))
                    raise PMError("PM 읽기 실패 3xx")
                if path == LOGIN:
                    return code, b""
                return code, response.read()
        except (OSError, URLError, HTTPException):
            raise PMError("PM 읽기 실패") from None

    # CP-22: 로그인과 키체인 자격 증명을 사용하는 지점.
    def login(self, username: str, password: str) -> None:
        self.password = password
        code, _ = self._request("POST", LOGIN, {"username": username, "password": password})
        if code != 200:
            raise PMError(f"멈춤: PM 로그인 실패 {code}", 2)
        if not any(cookie.name == SESSION_COOKIE and cookie.value for cookie in self.cookies):
            raise PMError("멈춤: PM 로그인 실패 200", 2)

    def logout(self) -> None:
        try:
            self._request("POST", LOGOUT)
        except PMError:
            pass

    def bootstrap(self) -> Snapshot:
        code, data = self._request("GET", f"/api/bootstrap?{self.query}")
        if code != 200:
            raise PMError(f"PM 읽기 실패 {code}")
        return Snapshot.parse(_json(data))

    def create_link(self, pair: Pair, task_id: str) -> tuple[int, str]:
        path = f"/api/work-package-links/{pair.gitlab_id}?{self.query}"
        code, data = self._request("PATCH", path, {
            "task_id": task_id, "milestone_id": pair.pm_id, "work_group_id": None,
        })
        value = _json(data) if code not in (200, 409) else None
        message = value.get("error") if isinstance(value, dict) else None
        return code, self._safe_error(message) if isinstance(message, str) else ""

    def _safe_error(self, message: str) -> str:
        secrets = (self.password, SESSION_COOKIE, *self.session_values, *(cookie.value for cookie in self.cookies))
        for secret in sorted(filter(None, secrets), key=len, reverse=True):
            message = message.replace(secret, "[가림]")
        return " ".join(message.splitlines())


def _redirect_host(url: str, location: str | None) -> str | None:
    try:
        return urlsplit(urljoin(url, location)).hostname if location else None
    except ValueError:
        return None


def _json(data: bytes):
    try:
        return json.loads(data)
    except (ValueError, RecursionError):
        return None


def _timestamp(value) -> bool:
    if not isinstance(value, str):
        return False
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


BOOTSTRAP_FIELDS = {
    "tasks": {"id": (str, int)},
    "milestones": {"id": (str, int)},
    "work_package_links": {
        "gitlab_milestone_id": (int,), "milestone_id": (str, type(None)),
        "work_group_id": (str, type(None)), "updated_at": (str,),
    },
}


def _rows(data, key: str) -> list[dict]:
    rows = data.get(key) if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise PMError(f"PM 읽기 실패 형식 {key}")
    for row in rows:
        if not isinstance(row, dict) or any(
            field not in row or type(row[field]) not in allowed
            for field, allowed in BOOTSTRAP_FIELDS[key].items()
        ):
            raise PMError(f"PM 읽기 실패 형식 {key}")
        if key == "work_package_links" and not _timestamp(row["updated_at"]):
            raise PMError(f"PM 읽기 실패 형식 {key}")
    return rows


def _work_package(row: dict) -> bool:
    return (
        row.get("external_source") == "gitlab" and row.get("parent_id") is None
        and type(row.get("gitlab_milestone_id")) is int
    )


@dataclass(frozen=True)
class Snapshot:
    tasks: dict[int, str]
    milestones: set[str]
    links: dict[int, str | None]

    @classmethod
    def parse(cls, data) -> Snapshot:
        tasks = {row["gitlab_milestone_id"]: str(row["id"]) for row in _rows(data, "tasks") if _work_package(row)}
        milestones = {str(row["id"]) for row in _rows(data, "milestones") if row.get("external_source") is None}
        links = {row["gitlab_milestone_id"]: row["milestone_id"] for row in _rows(data, "work_package_links")}
        return cls(tasks, milestones, links)


@dataclass(frozen=True)
class Pair:
    slug: str
    gitlab_id: int
    phase: str
    pm_id: str | None


def _pairs(plan: dict, ids: dict[str, int]) -> list[Pair]:
    phases = {row["id"]: row.get("pm_milestone_id") for row in plan.get("phases", ())}
    return [
        Pair(row["slug"], ids[row["slug"]], row["milestone"], phases[row["milestone"]])
        for row in plan.get("work_packages", ()) if "dropped" not in row and row["slug"] in ids
    ]


@dataclass(frozen=True)
class Outcome:
    kind: str
    line: str
    stop: bool = False


def _outcome(pair: Pair, snapshot: Snapshot) -> Outcome | None:
    if pair.pm_id is None:
        return Outcome("연결 안 함", f"연결 안 함 {pair.slug} pm_milestone_id 없음")
    if pair.gitlab_id in snapshot.links:
        if snapshot.links[pair.gitlab_id] == pair.pm_id:
            return Outcome("같음", f"같음 {pair.slug}")
        return Outcome("손 연결 유지", f"다름 {pair.slug} 손 연결 유지")
    if pair.pm_id not in snapshot.milestones:
        return Outcome("대상 마일스톤 없음", f"대상 마일스톤 없음 {pair.slug} {pair.pm_id}")
    if pair.gitlab_id not in snapshot.tasks:
        return Outcome("사본 없음", f"사본 없음 {pair.slug}")
    return None


def _create(client: PMClient, pair: Pair) -> tuple[Outcome, Snapshot]:
    for attempt in range(2):
        snapshot = client.bootstrap()
        outcome = _outcome(pair, snapshot)
        if outcome is not None:
            return outcome, snapshot
        code, error = client.create_link(pair, snapshot.tasks[pair.gitlab_id])
        if code == 200:
            return Outcome("연결", f"연결 {pair.slug} → {pair.phase}"), snapshot
        if code != 409 or attempt == 1:
            line = f"실패 {pair.slug} {code}" + (f" {error}" if error else "")
            return Outcome("실패", line, stop=code == 400 and error == NO_GITLAB), snapshot


def _record(outcome: Outcome, totals: Counter) -> None:
    print(outcome.line)
    totals[outcome.kind] += 1


def _apply_pairs(client: PMClient, pairs: list[Pair], wait_seconds: int) -> int:
    totals = Counter()
    started = time.monotonic()
    deadline = started + wait_seconds
    next_poll = started + 60
    snapshot = client.bootstrap()
    pending = pairs
    while pending:
        pending, snapshot, stop = _apply_snapshot(client, pending, snapshot, totals)
        if stop or not pending:
            break
        now = time.monotonic()
        if next_poll > deadline or now >= deadline:
            for pair in pending:
                _record(Outcome("사본 없음", f"사본 없음 {pair.slug}"), totals)
            break
        time.sleep(max(0, next_poll - now))
        next_poll = max(next_poll, now) + 60
        snapshot = client.bootstrap()
    print("합계 " + " ".join(f"{name} {totals[name]}" for name in SUMMARY))
    return int(any(totals[name] for name in ("실패", "사본 없음", "대상 마일스톤 없음")))


def _apply_snapshot(
    client: PMClient, pairs: list[Pair], snapshot: Snapshot, totals: Counter,
) -> tuple[list[Pair], Snapshot, bool]:
    pending = []
    for pair in pairs:
        outcome = _outcome(pair, snapshot)
        if outcome is not None and outcome.kind == "사본 없음":
            pending.append(pair)
            continue
        if outcome is None:
            outcome, snapshot = _create(client, pair)
        _record(outcome, totals)
        if outcome.stop:
            return [], snapshot, True
    return pending, snapshot, False


def run(argv: list[str], *, config_path: str | None = None) -> int:
    parser = argparse.ArgumentParser(prog="plan.py pm-link")
    parser.add_argument("--config", default=config_path)
    parser.add_argument("--login-user")
    parser.add_argument("--login-item")
    parser.add_argument("--wait-seconds", type=int, default=900)
    args = parser.parse_args(argv)
    if args.wait_seconds < 0:
        parser.error("--wait-seconds는 0 이상이어야 합니다")
    settings = config.load(args.config)
    print(settings.group_header())
    try:
        origin, project, addresses = _pm_address(settings)
        username, item = _login_settings(args)
        # 원장 프로젝트와 호스트 설정을 검사한 뒤 기본 브랜치의 확정 계획을 읽는다.
        plan = gitlab_cmd.read_merged_plan(settings)
        ids = gitlab_cmd.read_milestone_ids(settings)
        client = PMClient(origin, project, addresses)
        client.login(username, _password(item))
        try:
            return _apply_pairs(client, _pairs(plan.data, ids), args.wait_seconds)
        finally:
            client.logout()
    except config.ConfigError as error:
        print(" ".join(str(error).splitlines()))
        return 2
    except gitlab_cmd.GitLabReadError as error:
        print(error)
        return 1
    except PMError as error:
        print(error)
        return error.code
