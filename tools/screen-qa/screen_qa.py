"""Playwright로 로컬 시험 화면의 첫 화면과 조합별 관찰을 기록한다."""
from __future__ import annotations

import argparse
import os
import re
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from time import monotonic
from urllib.parse import quote, quote_plus, urlsplit

from combinations import LIMIT, LimitExceeded, combo_text, plan
from scenario import InputError, Item, Screen, Step, login_selectors, screen_group

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
NETWORK_QUIET_SECONDS = 0.5
NETWORK_TIMEOUT_SECONDS = 30
CLICK_TIMEOUT_MS = 2000
VISIBLE = """elements => elements.some(element => {
    const box = element.getBoundingClientRect();
    const left = Math.max(box.left, 0);
    const top = Math.max(box.top, 0);
    const right = Math.min(box.right, window.innerWidth);
    const bottom = Math.min(box.bottom, window.innerHeight);
    if (right <= left || bottom <= top) return false;
    return element.contains(document.elementFromPoint((left + right) / 2, (top + bottom) / 2));
})"""
PRESENT = """elements => elements.some(element => {
    const box = element.getBoundingClientRect();
    return box.width > 0 && box.height > 0 && getComputedStyle(element).visibility === 'visible';
})"""
SCROLLBAR = """(element, axis) => {
    const css = getComputedStyle(element);
    const x = axis === 'x';
    const borders = x ? [css.borderTopWidth, css.borderBottomWidth]
                      : [css.borderLeftWidth, css.borderRightWidth];
    const raw = x ? element.offsetHeight - element.clientHeight : element.offsetWidth - element.clientWidth;
    const width = Math.max(0, raw - borders.reduce((sum, side) => sum + parseFloat(side), 0));
    const overflow = x ? element.scrollWidth > element.clientWidth + 1
                       : element.scrollHeight > element.clientHeight + 1;
    return [width, overflow];
}"""
SCROLL = """(element, end) => {
    const left = end === 'end-x' ? element.scrollWidth : 0;
    const top = end === 'end-y' ? element.scrollHeight : 0;
    element.scrollTo({left, top, behavior: 'instant'});
}"""


@dataclass
class Login:
    selectors: dict[str, str]
    user: str
    password: str

    def redact(self, text: str) -> str:
        for secret in sorted({self.user, self.password}, key=lambda value: (-len(value), value)):
            for variant in (quote(secret, safe=""), quote_plus(secret), secret):
                text = text.replace(variant, "<가림>")
        return text


@dataclass(frozen=True)
class ErrorRecord:
    kind: str
    raw: str
    url: str = ""
    number: int = 0


class BrowserError(RuntimeError):
    pass


def local_port(url: str) -> int | None:
    parsed = urlsplit(url)
    if parsed.scheme == "http" and parsed.hostname in LOCAL_HOSTS and parsed.username is None:
        return parsed.port
    return None


def clean_url(url: str) -> str:
    parsed = urlsplit(url)
    return parsed._replace(query="", fragment="").geturl()


def safe_field(text: str) -> str:
    return re.sub(r"\s", "%20", text)


def read_allow(path: Path | None) -> set[tuple[str, int]]:
    entries = set()
    if path is not None:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            match = re.fullmatch(r"(/[^\s?#]*)\s+([45][0-9]{2})\s+(\S.*)", line.strip())
            if not match:
                raise InputError("허용 목록은 URL 경로·상태 코드·사유 필요")
            entries.add((match[1], int(match[2])))
    return entries


def read_login(path: Path | None) -> Login | None:
    if path is None:
        return None
    user = os.getenv("SCREEN_QA_USER")
    password = os.getenv("SCREEN_QA_PASSWORD")
    if not user or not password:
        raise InputError("시험 관리자 환경 변수 필요")
    return Login(login_selectors(path), user, password)


def watch(page) -> list[ErrorRecord]:
    records = []

    def console(message):
        if message.type == "error":
            records.append(ErrorRecord("console", message.text, message.location.get("url", ""),
                                       message.location.get("lineNumber", 0) + 1))

    def response(reply):
        if reply.status >= 400:
            records.append(ErrorRecord("response", reply.url, reply.url, reply.status))

    page.on("console", console)
    page.on("pageerror", lambda error: records.append(ErrorRecord("page", str(error))))
    page.on("response", response)
    return records


def allowed_errors(records: list[ErrorRecord], allow: set[tuple[str, int]]) -> list[bool]:
    responses = {(record.url, record.number) for record in records
                 if record.kind == "response" and (urlsplit(record.url).path, record.number) in allow}
    # Chrome can report the same failed resource as a console error as well as a response.
    flags = []
    for record in records:
        resource_error = re.match(r"Failed to load resource: the server responded with a status of (\d{3})\b",
                                  record.raw) if record.kind == "console" else None
        status = int(resource_error[1]) if resource_error else record.number
        flags.append((record.kind == "response" or resource_error is not None) and (record.url, status) in responses)
    return flags


def error_place(record: ErrorRecord) -> str:
    if record.kind == "response":
        return f"{record.number} {safe_field(clean_url(record.url))}"
    if record.url:
        parsed = urlsplit(clean_url(record.url))
        if parsed.path:
            return f"{safe_field(parsed.path)}:{record.number}"
    return "-"


def write_errors(path: Path, records: list[ErrorRecord], login: Login | None, start: int) -> None:
    with path.open("a", encoding="utf-8") as raw:
        for number, record in enumerate(records, start + 1):
            place = error_place(record)
            detail = f"{record.raw}\n{record.url}".rstrip()
            if login:
                place = login.redact(place)
                detail = login.redact(detail)
            raw.write(f"오류 {record.kind} {number}\n{detail}\n")
            print(f"오류 {record.kind} {number} {place}", flush=True)


def route_local_navigation(context, port: int) -> None:
    def route_request(route):
        request = route.request
        url = urlsplit(request.url)
        if request.is_navigation_request() or url.hostname in LOCAL_HOSTS:
            if local_port(request.url) != port:
                route.abort()
                return
        route.continue_()

    context.route("**/*", route_request)


@contextmanager
def browser_engine(login: Login | None):
    try:
        from playwright.sync_api import Error, TimeoutError, sync_playwright
    except ImportError:
        raise BrowserError("Plugin 환경에 Python playwright 필요") from None
    try:
        with sync_playwright() as playwright:
            yield playwright.chromium, Error, TimeoutError
    except Error as error:
        detail = re.sub(r"""(https?://[^\s"'?]+)\?\S*""", r"\1", str(error))
        if login:
            detail = login.redact(detail)
        first_line = next(iter(detail.splitlines()), "")[:160]
        raise BrowserError(f"브라우저 구동 또는 화면 이동·측정 실패 ({type(error).__name__}: {first_line})") from None


def launch_browser(engine, *, headful: bool):
    # CP-25: Plugin Python Playwright와 시스템 Chrome. 실행마다 임시 브라우저 프로필.
    return engine.launch(channel="chrome", headless=not headful)


@contextmanager
def browser_page(browser, port: int):
    context = browser.new_context(service_workers="block")
    try:
        route_local_navigation(context, port)
        yield context.new_page()
    finally:
        context.close()


def open_page(page, url: str, ready: str | None = None) -> None:
    page.goto(url, wait_until="networkidle")
    check_page_port(page, url)
    if ready:
        page.locator(f":is({ready}):visible").first.wait_for(state="visible")


def check_page_port(page, url: str) -> None:
    if local_port(page.url) != local_port(url):
        raise BrowserError("허용된 시험 포트 밖으로 화면 이동")


@contextmanager
def track_network(page):
    pending = set()
    last_activity = monotonic()

    def started(request):
        nonlocal last_activity
        pending.add(request)
        last_activity = monotonic()

    def finished(request):
        nonlocal last_activity
        pending.discard(request)
        last_activity = monotonic()

    def wait_for_idle() -> bool:
        started_at = monotonic()
        deadline = started_at + NETWORK_TIMEOUT_SECONDS
        while (now := monotonic()) < deadline:
            # 마지막 응답 직후에 후속 요청이 생길 수 있다. 진행 중인 요청이 없고 조용한 시간까지 지나야 측정한다.
            if not pending and now - max(started_at, last_activity) >= NETWORK_QUIET_SECONDS:
                return True
            # Give Playwright time to dispatch request and console events.
            page.wait_for_timeout(min(50, (deadline - now) * 1000))
        return False

    listeners = {"request": started, "requestfinished": finished, "requestfailed": finished}
    for event, handler in listeners.items():
        page.on(event, handler)
    try:
        yield wait_for_idle
    finally:
        for event, handler in listeners.items():
            page.remove_listener(event, handler)


def login_page(page, login: Login, timeout_error, records: list[ErrorRecord]) -> bool:
    selectors = login.selectors
    try:
        page.locator(selectors["사용자칸"]).fill(login.user)
        page.locator(selectors["비밀번호칸"]).fill(login.password)
        records.clear()
        with track_network(page) as wait_for_idle:
            page.locator(selectors["제출"]).click()
            page.locator(selectors["들어간뒤"]).first.wait_for(state="visible")
            return wait_for_idle()
    except timeout_error:
        return False


def screenshot(page, out: Path, name: str, login: Login | None = None) -> str:
    # 로그인 입력값이 캡처에 남지 않도록 두 칸을 가린다. 다른 화면 속 민감 정보는 별도로 확인해야 한다.
    masks = [page.locator(login.selectors[key]) for key in ("사용자칸", "비밀번호칸")] if login else []
    page.screenshot(path=str(out / name), mask=masks)
    return name


def boolean(value: bool) -> str:
    return str(value).lower()


def first_line(label: str, page, args, records: list[ErrorRecord], allow, login: Login | None) -> bool:
    overlay = bool(page.locator(args.overlay).count())
    shot = screenshot(page, args.out, f"{label}.png", login)
    flags = allowed_errors(records, allow)
    counts = {kind: sum(record.kind == kind and not permitted for record, permitted in zip(records, flags))
              for kind in ("console", "page", "response")}
    url = clean_url(page.url)
    if login:
        url = login.redact(url)
    print(f"{label} url={safe_field(url)} overlay={boolean(overlay)} console_errors={counts['console']} "
          f"page_errors={counts['page']} allowed={sum(flags)} headless={boolean(not args.headful)} shot={shot}",
          flush=True)
    return not overlay and not any(counts.values())


def first_screen(args, port: int, login: Login | None) -> int:
    allow = read_allow(args.allow)
    args.out.mkdir(parents=True, exist_ok=True)
    raw = args.out / "errors.raw.txt"
    raw.write_text("", encoding="utf-8")
    with browser_engine(login) as (engine, _, timeout_error):
        with launch_browser(engine, headful=args.headful) as browser, browser_page(browser, port) as page:
            records = watch(page)
            open_page(page, args.url, args.ready)
            passed = first_line("first-screen", page, args, records, allow, login)
            initial = records.copy()
            if login:
                logged_in = login_page(page, login, timeout_error, records)
                if logged_in:
                    check_page_port(page, args.url)
                    passed = first_line("after-login", page, args, records, allow, login) and passed
                print(f"login result={'통과' if logged_in else '실패'}", flush=True)
                passed = logged_in and passed
            write_errors(raw, initial, login, 0)
            if login and logged_in:
                write_errors(raw, records, login, len(initial))
    return int(not passed)


def apply_step(page, step: Step) -> None:
    if step.kind == "viewport":
        width, height = map(int, step.argument.split("x"))
        page.set_viewport_size({"width": width, "height": height})
    elif step.kind == "click":
        page.locator(step.selector).first.click(timeout=CLICK_TIMEOUT_MS)
    elif step.kind == "scroll":
        locator = page.locator(step.selector).first
        if locator.count():
            locator.evaluate(SCROLL, step.argument)


def visible(page, selector: str) -> bool:
    return page.locator(selector).evaluate_all(VISIBLE)


def measure(page, item: Item, records: list[ErrorRecord]) -> tuple[bool, str]:
    step = item.step
    if step.kind == "오류0":
        count = sum(record.kind in ("console", "page") for record in records)
        return count == 0, f"오류={count}"
    if step.kind == "스크롤바":
        locator = page.locator(step.selector).first
        if not locator.count():
            return False, "폭=0,넘침=없음"
        width, overflow = locator.evaluate(SCROLLBAR, step.argument)
        passed = (width > 0 or not overflow) if item.expect_bar else width == 0
        return passed, f"폭={width:g},넘침={'있음' if overflow else '없음'}"
    if step.kind in ("있음", "없음"):
        found = page.locator(step.selector).evaluate_all(PRESENT)
        return found == (step.kind == "있음"), f"있음={boolean(found)}"
    found = visible(page, step.selector)
    return found == (step.kind == "보임"), f"보임={boolean(found)}"


def combo_steps(screen: Screen, row: tuple[str, ...]) -> list[Step]:
    return [values[value] for values, value in zip(screen.axes.values(), row)]


def observed_item(page, item, records, settled, shot):
    # 지연 응답이 표나 오류를 추가할 수 있다. 현재 확인한 양성 증거만 인정한다.
    if not settled and item.step.kind not in ("보임", "있음"):
        return "미확인", "— 네트워크 유휴 시간 초과", shot
    passed, value = measure(page, item, records)
    if not settled:
        if not passed:
            return "미확인", "— 네트워크 유휴 시간 초과", shot
        value += ",네트워크=시간초과"
    return "통과" if passed else "실패", value, shot


def observe_page(page, args, login, timeout_error, screen, steps, items, number) -> list[tuple[str, str, str]]:
    records = watch(page)
    if login:
        open_page(page, args.url)
        logged_in = login_page(page, login, timeout_error, records)
        print(f"login result={'통과' if logged_in else '실패'}", flush=True)
        if not logged_in:
            return [("미확인", "— 로그인 실패", "-") for _ in items]
    # 이동 실패와 화면이 열린 뒤 백그라운드 요청만 남은 경우를 구별한다.
    # 첫 화면과 로그인 검사는 기존대로 네트워크 유휴를 필수로 둔다.
    page.goto(args.url, wait_until="load")
    check_page_port(page, args.url)
    try:
        page.wait_for_load_state("networkidle", timeout=NETWORK_TIMEOUT_SECONDS * 1000)
        settled = True
    except timeout_error:
        settled = False
    with track_network(page) as wait_for_idle:
        for step in steps:
            try:
                apply_step(page, step)
            except timeout_error:
                if step.kind == "click" and not page.locator(step.selector).count():
                    return [("미확인", "— 조작 대상 없음", "-") for _ in items]
                raise
        settled = wait_for_idle() and settled
    check_page_port(page, args.url)
    shot = screenshot(page, args.out, f"combo-{number}.png", login)
    # 빈 화면에서도 ‘없음’ 검사는 성공할 수 있다. 기준 요소가 안 보이면 캡처만 남기고 모든 항목을 미확인으로 둔다.
    if not visible(page, screen.basis):
        return [("미확인", "— 기준 없음", shot) for _ in items]
    return [observed_item(page, item, records, settled, shot) for item in items]


def headful_browser(engine, error, browsers: dict):
    if True not in browsers:
        try:
            browsers[True] = launch_browser(engine, headful=True)
        except error:
            browsers[True] = None
    return browsers[True]


def observe_rows(engine, error, timeout_error, browsers, args, port, login, screen, rows) -> int:
    failed, count = False, 0
    for number, row in enumerate(rows, 1):
        steps = combo_steps(screen, row)
        headful = args.headful or any(step.kind == "headful" for step in steps)
        # 스크롤바는 실제 창에서만 측정한다. 창을 띄우지 못한 경우에도 측정값을 추정해 통과시키지 않는다.
        items = [item for item in screen.items if headful or item.step.kind != "스크롤바"]
        browser = headful_browser(engine, error, browsers) if headful else browsers[False]
        if browser is None:
            results = [("미확인", "— 헤드풀 구동 실패", "-") for _ in items]
        else:
            with browser_page(browser, port) as page:
                results = observe_page(page, args, login, timeout_error, screen, steps, items, number)
        for item, (status, value, shot) in zip(items, results):
            print(f"{number} {item.name} {status} {value} {shot}", flush=True)
            failed |= status != "통과"
            count += 1
    print(f"완료 {len(rows)}조합 {count}줄", flush=True)
    return int(failed)


def observe(args, port: int, login: Login | None, screen: Screen, rows, expected: str) -> int:
    if args.combos.read_text(encoding="utf-8") != expected:
        raise InputError("시나리오와 맞는 combos.txt 필요")
    args.out.mkdir(parents=True, exist_ok=True)
    with browser_engine(login) as (engine, error, timeout_error):
        browsers = {}
        if not args.headful and any(all(step.kind != "headful" for step in combo_steps(screen, row)) for row in rows):
            browsers[False] = launch_browser(engine, headful=False)
        try:
            return observe_rows(engine, error, timeout_error, browsers, args, port, login, screen, rows)
        finally:
            for browser in browsers.values():
                if browser is not None and browser.is_connected():
                    browser.close()


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("first-screen", "combos", "observe"):
        subparser = sub.add_parser(command)
        subparser.add_argument("--out", type=Path, required=True)
        if command != "combos":
            subparser.add_argument("--url", required=True)
            subparser.add_argument("--login", type=Path)
            subparser.add_argument("--headful", action="store_true")
        if command != "first-screen":
            subparser.add_argument("--scenario", type=Path, required=True)
            subparser.add_argument("--screen", required=True)
    sub.choices["first-screen"].add_argument("--overlay", required=True)
    sub.choices["first-screen"].add_argument("--ready")
    sub.choices["first-screen"].add_argument("--allow", type=Path)
    sub.choices["combos"].add_argument("--limit", type=int, choices=[LIMIT], default=LIMIT)
    sub.choices["observe"].add_argument("--combos", type=Path, required=True)
    try:
        return parser.parse_args(argv)
    except SystemExit as error:
        if error.code == 2 and argv and argv[0] == "combos":
            clear_invalid_combos(argv[1:])
        raise


def clear_invalid_combos(argv) -> None:
    # Clean up only if the malformed command still identifies a single output folder.
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False, exit_on_error=False)
    parser.add_argument("--out", type=Path, action="append")
    try:
        args, _ = parser.parse_known_args(argv)
    except argparse.ArgumentError:
        return
    if args.out and len(args.out) == 1:
        clear_combos(args.out[0])


def clear_combos(out: Path) -> bool:
    try:
        (out / "combos.txt").unlink(missing_ok=True)
    except OSError:
        print("미확인 — combos.txt 삭제 실패", file=sys.stderr)
        return False
    return True


def run(args) -> int:
    if args.command != "combos":
        port = local_port(args.url)
        if not port:
            raise InputError("포트를 지정한 로컬 http 시험 주소 필요")
        login = read_login(args.login)
        if args.command == "first-screen":
            return first_screen(args, port, login)
    group = screen_group(args.scenario, args.screen)
    screen = group[args.screen]
    rows, summary = plan(group, LIMIT)[args.screen]
    content = combo_text(screen, rows, summary)
    if args.command == "observe":
        return observe(args, port, login, screen, rows, content)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "combos.txt").write_text(content, encoding="utf-8")
    print(summary)
    return 0


def main(argv=None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run(args)
    except LimitExceeded as error:
        print(error)
        code = 1 if args.command == "combos" else 2
    except (InputError, BrowserError) as error:
        print(f"미확인 — {error}", file=sys.stderr)
        code = 2
    except (OSError, ValueError):
        print("미확인 — 파일 또는 주소 형식 오류", file=sys.stderr)
        code = 2
    if args.command == "combos" and not clear_combos(args.out):
        return 2
    return code


if __name__ == "__main__":
    sys.exit(main())
