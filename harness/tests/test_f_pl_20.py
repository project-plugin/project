"""F-PL-20 조합, 증거 출력, 비UTF-8 자료 복사 시험."""

import subprocess
import sys
from contextlib import contextmanager, nullcontext, redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import combinations, product
from json import dumps, loads
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "screen-qa"))

import screen_qa  # noqa: E402

AXES = "| 축 | 값 | 조작 | 출처 |\n| --- | --- | --- | --- |"
ITEMS = "| 항목 | 측정 | 기준 |\n| --- | --- | --- |"
ENVIRONMENT = (
    "| 실행 환경 | 헤드리스 | 없음 | 합성 |\n"
    "| 실행 환경 | 헤드풀 | headful | 합성 |"
)
LOGIN = """### 로그인

| 항목 | 값 |
| --- | --- |
| 사용자칸 | #user |
| 비밀번호칸 | #password |
| 제출 | #submit |
| 들어간뒤 | #welcome |
"""
URL = "http://127.0.0.1:18080/"
MARK = "SECRETMARK-synthetic"


def section(name, sizes, basis="#screen"):
    axes = "\n".join(f"| 축{axis} | 값{value} | 없음 | 합성 |"
                     for axis, size in enumerate(sizes) for value in range(size))
    return f"### 조합: {name}\n\n기준: {basis}\n\n{AXES}\n{axes}\n\n{ITEMS}\n| 오류 | 오류0 | 0 |\n"


class FakePage:
    def __init__(self, on_open=None, on_submit=None):
        self.url = URL
        self.events = {}
        self.on_open = on_open
        self.on_submit = on_submit
        self.locators = {}
        self.fills = {}
        self.now = 0.0
        self.timers = []
        self.visits = []

    def on(self, event, handler):
        self.events[event] = handler

    def remove_listener(self, event, handler):
        assert self.events.pop(event) is handler

    def emit(self, event, value):
        if event in self.events:
            self.events[event](value)

    def goto(self, url, *, wait_until):
        self.visits.append(url)
        self.url = url
        self.wait_for_load_state(wait_until)
        if self.on_open:
            self.on_open(self)

    def wait_for_load_state(self, state, *, timeout=None):
        assert state in ("load", "networkidle"), state

    def wait_for_timeout(self, milliseconds):
        self.now += milliseconds / 1000
        while self.timers and self.timers[0][0] <= self.now:
            _, callback = self.timers.pop(0)
            callback()

    def locator(self, selector):
        if selector not in self.locators:
            locator = mock.MagicMock()
            locator.first = locator
            locator.fill.side_effect = lambda value: self.fills.update({selector: value})
            locator.count.return_value = 0
            locator.evaluate_all.return_value = False
            if selector == "#submit" and self.on_submit:
                locator.click.side_effect = lambda: self.on_submit(self)
            self.locators[selector] = locator
        return self.locators[selector]

    def screenshot(self, *, path, mask):
        Path(path).touch()


class ScreenQATest(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.scenario = self.root / "scenario.md"
        self.out = self.root / "out"

    def invoke(self, command, *args, out=None):
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = screen_qa.main([command, *map(str, args), "--out", str(out or self.out)])
        return code, stdout.getvalue(), stderr.getvalue()

    def combos(self, scenario, name="합성", out=None):
        self.scenario.write_text(scenario, encoding="utf-8")
        return self.invoke("combos", "--scenario", self.scenario, "--screen", name, "--limit", 64, out=out)

    def rows(self, out=None):
        lines = ((out or self.out) / "combos.txt").read_text(encoding="utf-8").splitlines()
        rows = []
        for number, line in enumerate(lines[:-1], 1):
            label, *fields = line.split("\t")
            self.assertEqual(label, str(number))
            self.assertEqual([field.split("=")[0] for field in fields],
                             [f"축{axis}" for axis in range(len(fields))])
            rows.append(tuple(field.split("=")[1] for field in fields))
        return rows, lines[-1]

    def test_f_pl_20_ac4_full_product_including_limit(self):
        for sizes, count in [((4, 2, 2), 16), ((4, 4, 4), 64)]:
            with self.subTest(sizes=sizes):
                result = self.combos(section("합성", sizes))
                summary = f"전수 {count}개"
                self.assertEqual(result, (0, summary + "\n", ""))
                rows, last = self.rows()
                self.assertEqual(last, summary)
                self.assertEqual(rows, list(product(*(tuple(f"값{i}" for i in range(n)) for n in sizes))))

    def test_f_pl_20_ac4_pairwise_is_complete_and_deterministic(self):
        scenario = section("합성", (3,) * 5)
        self.assertEqual(self.combos(scenario)[0], 0)
        rows, last = self.rows()
        values = ("값0", "값1", "값2")
        self.assertLessEqual(len(rows), 64)
        self.assertEqual(last, f"쌍 전부 {len(rows)}개 (전수 243개 > 상한 64)")
        for first, second in combinations(range(5), 2):
            self.assertEqual({(row[first], row[second]) for row in rows}, set(product(values, repeat=2)))
        again = self.root / "again"
        self.assertEqual(self.combos(scenario, out=again), (0, last + "\n", ""))
        self.assertEqual((self.out / "combos.txt").read_bytes(), (again / "combos.txt").read_bytes())

    def test_f_pl_20_ac4_pairwise_and_screen_limits(self):
        cases = (
            (section("합성", (9, 9, 2)), "이 도구가 고른 쌍 전부 81개"),
            (section("처음", (8, 6)) + section("합성", (8, 6)), "화면 합계 96개"),
        )
        for scenario, message in cases:
            with self.subTest(message=message):
                self.assertEqual(self.combos(scenario), (1, f"{message} > 상한 64 — 사용자 결정 필요\n", ""))
                self.assertFalse((self.out / "combos.txt").exists())

        scenario = section("처음", (8, 6)) + section("합성", (4, 2))
        self.assertEqual(self.combos(scenario, "처음"), (0, "전수 48개\n", ""))
        self.assertEqual(self.combos(scenario), (0, "전수 8개\n", ""))

    def test_f_pl_20_ac4_screen_over_limit_keeps_first_full_and_reduces_second(self):
        scenario = section("처음", (4, 3, 2, 2)) + section("합성", (4, 3, 2, 2, 1))
        self.assertEqual(self.combos(scenario, "처음"), (0, "전수 48개\n", ""))
        self.assertEqual(len(self.rows()[0]), 48)
        summary = "쌍 전부 12개 (전수 96개 > 상한 64)"
        self.assertEqual(self.combos(scenario), (0, summary + "\n", ""))
        rows, last = self.rows()
        self.assertEqual(last, summary)
        self.assertEqual(len(rows), 12)
        for first, second in combinations(range(5), 2):
            sizes = (4, 3, 2, 2, 1)
            expected = {(f"값{i}", f"값{j}") for i in range(sizes[first]) for j in range(sizes[second])}
            self.assertEqual({(row[first], row[second]) for row in rows}, expected)

    def test_f_pl_20_ac4_rejects_bad_scenario(self):
        valid = section("합성", (2,))
        cases = (
            valid.replace("| 축0 | 값0 |", "| 축0 | |"),
            valid.replace("### 조합: 합성", "### 조합: 다른화면"),
            valid.replace("| 없음 |", "| drag:#screen |"),
            valid.replace("| 오류0 |", "| 스크롤바:#screen |"),
            valid.replace("기준: #screen\n", ""),
        )
        for scenario in cases:
            with self.subTest(scenario=scenario):
                code, stdout, stderr = self.combos(scenario)
                self.assertEqual((code, stdout), (2, ""))
                self.assertIn("미확인", stderr)
                self.assertFalse((self.out / "combos.txt").exists())

    def test_f_pl_20_ac4_failed_combos_removes_previous_output(self):
        for exit_code, scenario in [(1, section("합성", (9, 9, 2))), (2, section("다른화면", (2,)))]:
            with self.subTest(exit_code=exit_code):
                self.assertEqual(self.combos(section("합성", (2,)))[0], 0)
                combos = self.out / "combos.txt"
                self.assertTrue(combos.is_file())
                self.assertEqual(self.combos(scenario)[0], exit_code)
                self.assertFalse(combos.exists())

        self.assertEqual(self.combos(section("합성", (2,)))[0], 0)
        with self.assertRaises(SystemExit) as error:
            self.invoke("combos", "--scenario", self.scenario, "--screen", "합성", "--limit", 65)
        self.assertEqual(error.exception.code, 2)
        self.assertFalse((self.out / "combos.txt").exists())

    @contextmanager
    def browser(self, *pages):
        engine = mock.MagicMock()
        playwright = SimpleNamespace(Error=RuntimeError, TimeoutError=TimeoutError,
                                     sync_playwright=lambda: nullcontext(SimpleNamespace(chromium=engine)))

        @contextmanager
        def browser_page(browser, port):
            self.assertEqual(port, 18080)
            yield next(remaining)

        remaining = iter(pages)
        with mock.patch.dict(sys.modules, {"playwright.sync_api": playwright}), \
             mock.patch.object(screen_qa, "browser_page", side_effect=browser_page), \
             mock.patch.object(screen_qa, "monotonic", side_effect=lambda: sum(page.now for page in pages)):
            yield engine

    def test_f_pl_20_ac3_first_screen_reports_status_and_redacts_raw_details(self):
        def on_open(page):
            page.events["console"](SimpleNamespace(type="error", text=MARK, location={
                "url": URL + "app.js?k=" + MARK, "lineNumber": 1,
            }))
            page.events["pageerror"](RuntimeError("synthetic exception"))
            page.events["response"](SimpleNamespace(status=404, url=URL + "nope?k=" + MARK + "#fragment"))

        page = FakePage(on_open)
        with self.browser(page) as engine:
            code, stdout, stderr = self.invoke("first-screen", "--url", URL, "--overlay", "#overlay",
                                               "--ready", "#screen")
        engine.launch.assert_called_once_with(channel="chrome", headless=True)
        page.locator(":is(#screen):visible").wait_for.assert_called_once_with(state="visible")
        self.assertEqual((code, stderr), (1, ""))
        self.assertEqual(stdout.splitlines()[0],
                         f"first-screen url={URL} overlay=false console_errors=1 page_errors=1 "
                         "allowed=0 headless=true shot=first-screen.png")
        self.assertRegex(stdout.splitlines()[-1], r"^오류 response [0-9]+ 404 http://127\.0\.0\.1:18080/nope$")
        self.assertNotIn(MARK, stdout)
        self.assertIn(MARK, (self.out / "errors.raw.txt").read_text(encoding="utf-8"))

    def test_f_pl_20_ac3_login_outputs_both_screens_without_credentials(self):
        self.scenario.write_text(LOGIN, encoding="utf-8")
        user, password = "synthetic-admin", "synthetic-password"
        page = FakePage(on_submit=lambda page: setattr(page, "url", URL + "home?marker=" + password))
        with self.browser(page), mock.patch.dict("os.environ", SCREEN_QA_USER=user, SCREEN_QA_PASSWORD=password):
            code, stdout, stderr = self.invoke("first-screen", "--url", URL, "--overlay", "#overlay",
                                               "--login", self.scenario)
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(page.fills, {"#user": user, "#password": password})
        first, after, result = stdout.splitlines()
        self.assertTrue(first.startswith(f"first-screen url={URL} "))
        self.assertTrue(after.startswith(f"after-login url={URL}home "))
        self.assertEqual(result, "login result=통과")
        for value in (user, password):
            self.assertNotIn(value, stdout)
            self.assertNotIn(value, (self.out / "errors.raw.txt").read_text(encoding="utf-8"))

    def test_f_pl_20_ac3_login_without_navigation_counts_delayed_fetch_error(self):
        self.scenario.write_text(LOGIN, encoding="utf-8")
        request = object()

        def on_submit(page):
            page.locator("#welcome").count.return_value = 1

            def finish_fetch():
                page.emit("requestfinished", request)
                page.events["console"](SimpleNamespace(type="error", text="synthetic fetch error", location={}))

            page.timers.extend([
                (0.3, lambda: page.emit("request", request)),
                (0.65, finish_fetch),
            ])

        page = FakePage(on_submit=on_submit)
        welcome = page.locator("#welcome")
        welcome.wait_for.side_effect = lambda **_: self.assertEqual(welcome.count(), 1)
        with self.browser(page), mock.patch.dict("os.environ", SCREEN_QA_USER="synthetic-admin",
                                                 SCREEN_QA_PASSWORD="synthetic-password"):
            code, stdout, stderr = self.invoke("first-screen", "--url", URL, "--overlay", "#overlay",
                                               "--login", self.scenario)
        self.assertEqual((code, stderr), (1, ""))
        self.assertEqual(page.visits, [URL])
        self.assertRegex(stdout.splitlines()[1], r"^after-login .* console_errors=[1-9]\d* ")

    def test_f_pl_20_ac6_observe_filters_headless_and_distinguishes_absence(self):
        scenario = (
            f"### 조합: 합성\n\n기준: #screen\n\n{AXES}\n{ENVIRONMENT}\n\n{ITEMS}\n"
            '| 가로 | `스크롤바:#box:has(#child):x` | 폭 > 0 |\n'
            "| 보임 | 보임:#missing | 보임 |\n"
            "| 안보임 | 안보임:#missing | 안 보임 |\n"
        )
        self.assertEqual(self.combos(scenario)[0], 0)
        headless, headful = FakePage(), FakePage()
        for page in (headless, headful):
            page.locator("#screen").evaluate_all.return_value = True
        bar = headful.locator("#box:has(#child)")
        bar.count.return_value = 1
        bar.evaluate.return_value = [12, True]
        args = ("--url", URL, "--scenario", self.scenario, "--screen", "합성", "--combos",
                self.out / "combos.txt")

        with self.browser(headless, headful) as engine:
            code, stdout, stderr = self.invoke("observe", *args)
        self.assertEqual((code, stderr), (1, ""))
        self.assertEqual(engine.launch.call_args_list, [mock.call(channel="chrome", headless=True),
                                                        mock.call(channel="chrome", headless=False)])
        bar.evaluate.assert_called_once_with(screen_qa.SCROLLBAR, "x")
        self.assertEqual(stdout.splitlines(), [
            "1 보임 실패 보임=false combo-1.png",
            "1 안보임 통과 보임=false combo-1.png",
            "2 가로 통과 폭=12,넘침=있음 combo-2.png",
            "2 보임 실패 보임=false combo-2.png",
            "2 안보임 통과 보임=false combo-2.png",
            "완료 2조합 5줄",
        ])

        with self.browser(FakePage(), FakePage()):
            code, stdout, stderr = self.invoke("observe", *args)
        self.assertEqual((code, stderr), (1, ""))
        self.assertEqual(stdout.count(" 미확인 — 기준 없음 "), 5)
        self.assertTrue(stdout.endswith("완료 2조합 5줄\n"))

    def test_f_pl_20_ac6_timeout_only_accepts_observed_positive_results(self):
        scenario = (section("합성", (1,)) + "| 제목 | 보임:#title | 보임 |\n"
                    "| 데이터 | 있음:#result | 있음 |\n| 빈표 | 없음:#result | 없음 |\n"
                    "| 숨김 | 안보임:#result | 숨김 |\n")
        self.assertEqual(self.combos(scenario)[0], 0)
        args = ("--url", URL, "--scenario", self.scenario, "--screen", "합성",
                "--combos", self.out / "combos.txt")
        for phase in ("navigation", "action", "finished"):
            page = FakePage()
            page.locator("#screen").evaluate_all.return_value = True
            page.locator("#title").evaluate_all.return_value = True
            if phase == "navigation":
                page.wait_for_load_state = mock.Mock(side_effect=[None, TimeoutError])
            else:
                request = object()
                page.timers.append((0.1, lambda: page.emit("request", request)))
                if phase == "finished":
                    def finish():
                        page.locator("#result").evaluate_all.return_value = True
                        page.emit("requestfinished", request)
                    page.timers.append((0.3, finish))
            with self.subTest(phase=phase), self.browser(page):
                code, stdout, stderr = self.invoke("observe", *args)
                self.assertEqual((code, stderr), (1, ""))
                self.assertIn("제목 통과", stdout)
                self.assertTrue((self.out / "combo-1.png").exists())
                if phase == "finished":
                    self.assertIn("빈표 실패", stdout)
                    self.assertIn("숨김 실패", stdout)
                else:
                    self.assertEqual(stdout.count("미확인"), 4)

    def test_f_pl_20_ac6_observe_uses_viewport_overlap_for_visibility(self):
        node = which("node")
        if node is None:
            self.skipTest("보임 판정 JavaScript 실행에 Node.js 필요")

        scenario = (
            section("합성", (1,), basis="#tall")
            + "| 긴요소 | 보임:#tall | 보임 |\n"
            + "| 창밖 | 안보임:#scrolled-out:only-child | 안 보임 |\n"
            + "| 가운데가림 | 안보임:#covered | 안 보임 |\n"
            + "| 창밖보임 | 보임:#scrolled-out:only-child | 보임 |\n"
            + "| 창밖있음 | `있음:#scrolled-out:only-child` | 있음 |\n"
            + "| 아래있음 | 있음:#far | 있음 |\n"
            + "| 아래보임 | 보임:#far | 보임 |\n"
            + "| 숨김있음 | 있음:#hidden | 있음 |\n"
            + "| 숨김없음 | 없음:#hidden | 없음 |\n"
            + "| 고스트있음 | 있음:#ghost | 있음 |\n"
            + "| 고스트없음 | 없음:#ghost | 없음 |\n"
            + "| 빈선택자없음 | 없음:#nothing | 없음 |\n"
            + "| 일반요소없음 | 없음:#plain | 없음 |\n"
            + "| 그려진요소없음 | 없음:#tall | 없음 |\n"
        )
        self.assertEqual(self.combos(scenario)[0], 0)
        page = FakePage()

        def evaluate(expression, *, top, covered=False, visibility="visible", width=240, height=3000):
            script = f"""
const window = {{ innerWidth: 800, innerHeight: 600 }};
const box = {{ x: -40, y: {top}, width: {width}, height: {height},
              left: -40, top: {top}, right: {width - 40}, bottom: {top + height} }};
const child = {{}};
const element = {{
    getBoundingClientRect: () => box,
    contains: hit => hit === element || hit === child,
}};
const getComputedStyle = () => ({{ visibility: {dumps(visibility)} }});
const document = {{
    elementFromPoint(x, y) {{
        if (x < 0 || x >= window.innerWidth || y < 0 || y >= window.innerHeight) return null;
        if (x < box.left || x >= box.right || y < box.top || y >= box.bottom) return null;
        if (x === 100 && y === 310) return {str(covered).lower()} ? {{}} : child;
        return element;
    }},
}};
process.stdout.write(JSON.stringify(({expression})([element])));
"""
            result = subprocess.run([node], input=script, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout == "true"

        page.locator("#tall").evaluate_all.side_effect = lambda expression: evaluate(expression, top=20)
        page.locator("#scrolled-out:only-child").evaluate_all.side_effect = lambda expression: evaluate(expression, top=-3100)
        page.locator("#covered").evaluate_all.side_effect = lambda expression: evaluate(expression, top=20, covered=True)
        page.locator("#far").evaluate_all.side_effect = lambda expression: evaluate(expression, top=3000, height=40)
        page.locator("#hidden").evaluate_all.side_effect = lambda expression: evaluate(expression, top=0, width=0, height=0)
        page.locator("#ghost").evaluate_all.side_effect = lambda expression: evaluate(expression, top=20, visibility="hidden")
        page.locator("#plain").evaluate_all.side_effect = lambda expression: evaluate(expression, top=20, height=40)
        with self.browser(page):
            code, stdout, stderr = self.invoke(
                "observe", "--url", URL, "--scenario", self.scenario, "--screen", "합성",
                "--combos", self.out / "combos.txt",
            )
        self.assertEqual((code, stderr), (1, ""), stdout)
        page.locator("#nothing").evaluate_all.assert_called_once_with(screen_qa.PRESENT)
        self.assertEqual(stdout.splitlines(), [
            "1 오류 통과 오류=0 combo-1.png",
            "1 긴요소 통과 보임=true combo-1.png",
            "1 창밖 통과 보임=false combo-1.png",
            "1 가운데가림 통과 보임=false combo-1.png",
            "1 창밖보임 실패 보임=false combo-1.png",
            "1 창밖있음 통과 있음=true combo-1.png",
            "1 아래있음 통과 있음=true combo-1.png",
            "1 아래보임 실패 보임=false combo-1.png",
            "1 숨김있음 실패 있음=false combo-1.png",
            "1 숨김없음 통과 있음=false combo-1.png",
            "1 고스트있음 실패 있음=false combo-1.png",
            "1 고스트없음 통과 있음=false combo-1.png",
            "1 빈선택자없음 통과 있음=false combo-1.png",
            "1 일반요소없음 실패 있음=true combo-1.png",
            "1 그려진요소없음 실패 있음=true combo-1.png",
            "완료 1조합 15줄",
        ])

    def test_f_pl_20_ac6_observe_checks_overflow_for_scrollbar_width(self):
        node = which("node")
        if node is None:
            self.skipTest("스크롤바 측정 JavaScript 실행에 Node.js 필요")
        scenario = (
            f"### 조합: 합성\n\n기준: #screen\n\n{AXES}\n| 실행 환경 | 헤드풀 | headful | 합성 |\n\n{ITEMS}\n"
            "| 세로없음 | 스크롤바:#plain:y | 폭 > 0 |\n"
            "| 세로숨김 | 스크롤바:#hidden-bar:y | 폭 > 0 |\n"
            "| 가로없음 | 스크롤바:#hidden-bar:x | 폭 > 0 |\n"
            "| 가로숨김 | 스크롤바:#noscroll:x | 폭 > 0 |\n"
            "| 가로1px | 스크롤바:#rounding:x | 폭 > 0 |\n"
            "| 세로1px | 스크롤바:#rounding:y | 폭 > 0 |\n"
        )
        self.assertEqual(self.combos(scenario)[0], 0)
        page = FakePage()
        page.locator("#screen").evaluate_all.return_value = True

        def evaluate(expression, axis, dimensions):
            scroll_width, scroll_height = dimensions
            # Synthetic boxes with 10px borders and scrollbar-width: none on #hidden-bar and #noscroll.
            script = f"""
const element = {{ offsetWidth: 120, offsetHeight: 120, clientWidth: 100, clientHeight: 100,
                   scrollWidth: {scroll_width}, scrollHeight: {scroll_height} }};
const getComputedStyle = () => ({{ borderTopWidth: '10px', borderBottomWidth: '10px',
                                  borderRightWidth: '10px', borderLeftWidth: '10px' }});
process.stdout.write(JSON.stringify(({expression})(element, {dumps(axis)})));
"""
            result = subprocess.run([node], input=script, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            return loads(result.stdout)

        boxes = {"#plain": (100, 100), "#hidden-bar": (100, 200), "#noscroll": (102, 100), "#rounding": (101, 101)}
        for selector, dimensions in boxes.items():
            bar = page.locator(selector)
            bar.count.return_value = 1
            bar.evaluate.side_effect = lambda expression, axis, dimensions=dimensions: evaluate(expression, axis, dimensions)
        with self.browser(page):
            code, stdout, stderr = self.invoke(
                "observe", "--url", URL, "--scenario", self.scenario, "--screen", "합성",
                "--combos", self.out / "combos.txt",
            )
        self.assertEqual((code, stderr), (1, ""))
        self.assertEqual(stdout.splitlines(), [
            "1 세로없음 통과 폭=0,넘침=없음 combo-1.png",
            "1 세로숨김 실패 폭=0,넘침=있음 combo-1.png",
            "1 가로없음 통과 폭=0,넘침=없음 combo-1.png",
            "1 가로숨김 실패 폭=0,넘침=있음 combo-1.png",
            "1 가로1px 통과 폭=0,넘침=없음 combo-1.png",
            "1 세로1px 통과 폭=0,넘침=없음 combo-1.png",
            "완료 1조합 6줄",
        ])

    def test_f_pl_20_ac6_observe_reports_redacted_playwright_measurement_error(self):
        scenario = LOGIN + "\n" + section("합성", (1,)) + "| 측정 | 있음:#target | 있음 |\n"
        self.assertEqual(self.combos(scenario)[0], 0)
        page = FakePage()
        page.locator("#screen").evaluate_all.return_value = True
        password = "synthetic-password"
        page.locator("#target").evaluate_all.side_effect = RuntimeError(
            f"Locator.evaluate_all: {password} " + "a" * 160 + "\ncall log"
        )
        with self.browser(page), mock.patch.dict("os.environ", SCREEN_QA_USER="synthetic-admin",
                                                 SCREEN_QA_PASSWORD=password):
            code, stdout, stderr = self.invoke(
                "observe", "--url", URL, "--scenario", self.scenario, "--screen", "합성",
                "--combos", self.out / "combos.txt", "--login", self.scenario,
            )
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "login result=통과\n")
        detail = ("Locator.evaluate_all: <가림> " + "a" * 160)[:160]
        self.assertEqual(stderr, f"미확인 — 브라우저 구동 또는 화면 이동·측정 실패 (RuntimeError: {detail})\n")
        self.assertNotIn(password, stdout + stderr)

    def test_f_pl_20_ac6_observe_sanitizes_navigation_error(self):
        scenario = LOGIN + "\n" + section("합성", (1,))
        self.assertEqual(self.combos(scenario)[0], 0)
        user, password, query = "synthetic-admin", "synthetic-password", "trace=synthetic-query"
        target = f"{URL}screen?{query}"

        def connection_refused(page):
            raise RuntimeError(f"Page.goto: net::ERR_CONNECTION_REFUSED at {page.url} ({user} {password})\nCall log")

        with self.browser(FakePage(on_open=connection_refused)), mock.patch.dict(
            "os.environ", SCREEN_QA_USER=user, SCREEN_QA_PASSWORD=password
        ):
            code, stdout, stderr = self.invoke(
                "observe", "--url", target, "--scenario", self.scenario, "--screen", "합성",
                "--combos", self.out / "combos.txt", "--login", self.scenario,
            )
        self.assertEqual((code, stdout), (2, ""))
        detail = f"Page.goto: net::ERR_CONNECTION_REFUSED at {URL}screen (<가림> <가림>)"
        self.assertEqual(stderr, f"미확인 — 브라우저 구동 또는 화면 이동·측정 실패 (RuntimeError: {detail})\n")

    def test_f_pl_20_ac6_observe_reopens_target_and_continues_after_missing_click(self):
        scenario = LOGIN + "\n" + section("합성", (2,)).replace("값0 | 없음", "값0 | click:#missing")
        self.assertEqual(self.combos(scenario)[0], 0)
        target = URL + "screen"
        missing, present = [FakePage(on_submit=lambda page: setattr(page, "url", URL + "home"))
                            for _ in range(2)]
        missing.locator("#missing").click.side_effect = TimeoutError
        present.locator("#screen").evaluate_all.return_value = True
        with self.browser(missing, present), mock.patch.dict("os.environ", SCREEN_QA_USER="synthetic-admin",
                                                             SCREEN_QA_PASSWORD="synthetic-password"):
            code, stdout, stderr = self.invoke("observe", "--url", target, "--scenario", self.scenario,
                                               "--screen", "합성", "--combos", self.out / "combos.txt",
                                               "--login", self.scenario)
        self.assertEqual((code, stderr), (1, ""))
        self.assertEqual(missing.visits, [target, target])
        self.assertEqual(present.visits, [target, target])
        self.assertEqual(stdout.splitlines(), [
            "login result=통과",
            "1 오류 미확인 — 조작 대상 없음 -",
            "login result=통과",
            "2 오류 통과 오류=0 combo-2.png",
            "완료 2조합 2줄",
        ])

    def test_f_pl_20_ac10_bundle_preserves_non_utf8_file(self):
        material = self.root / "binary.txt"
        payload = b"synthetic \x98\n"
        material.write_bytes(payload)
        command = [sys.executable, str(ROOT / "harness" / "checks" / "bundle.py")]
        result = subprocess.run([*command, "--out", str(self.out), "--file", str(material)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sha256((self.out / material.name).read_bytes()).digest(), sha256(payload).digest())
        copies = (self.out / "copies.txt").read_text(encoding="utf-8")
        self.assertEqual(copies.splitlines()[0].split("\t"),
                         [material.name, str(material), str(len(payload)), "파일(UTF-8 아님)"])

        rejected = self.root / "rule"
        result = subprocess.run([*command, "--out", str(rejected), "--rule", str(material)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("UTF-8", result.stdout + result.stderr)
        self.assertFalse(rejected.exists())
