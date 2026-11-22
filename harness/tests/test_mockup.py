"""시안 도구 테스트 (F-PL-13 9.2). 실행: python -m unittest discover -s harness/tests -v

입력은 모두 합성 값이다(합성 PNG, 합성 CSS, 합성 과제 설정). Pillow가 없으면 색 보존 테스트는 건너뛴다.
"""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MOCKUP = Path(__file__).resolve().parents[2] / "tools" / "mockup"
sys.path.insert(0, str(MOCKUP))

import shrink  # noqa: E402

if shrink.AVAILABLE:
    from PIL import Image

DOT = (34, 160, 107)  # 합성 토큰 색 #22a06b
SKIP_WHY = "Pillow가 없어 건너뜀(pip install pillow): F-PL-13-AC16은 미확인"


def hexed(rgb: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % rgb


def gradient(width: int = 120, height: int = 80) -> "Image.Image":
    """색이 9,600개인 합성 배경. 파랑을 50으로 고정해 점 색과 겹치지 않는다."""
    im = Image.new("RGB", (width, height))
    im.putdata([(x * 2, y * 3, 50) for y in range(height) for x in range(width)])
    return im


def paint(im: "Image.Image", rgb: tuple[int, int, int], left: int = 10, top: int = 10, size: int = 8) -> list:
    """size x size 점을 찍고 그 픽셀 좌표 목록을 돌려준다."""
    spots = [(x, y) for x in range(left, left + size) for y in range(top, top + size)]
    for spot in spots:
        im.putpixel(spot, rgb)
    return spots


def run_shrink(im: "Image.Image", css: dict[str, str] | None, tmp: str, make_dir: bool = True) -> tuple[list[str], "Image.Image"]:
    """PNG와 src 폴더를 만들어 shrink()를 부르고 (찍은 줄, 줄인 PNG)를 돌려준다. css가 None이면 src 폴더를 만들지 않는다."""
    png, src = Path(tmp, "a.png"), Path(tmp, "src")
    im.save(png)
    if css is not None and make_dir:
        src.mkdir(exist_ok=True)
        for name, text in css.items():
            (src / name).write_text(text, encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        shrink.shrink(png, src)
    with Image.open(png) as saved:
        saved.load()
        return out.getvalue().splitlines(), saved.copy()


def colors_of(im: "Image.Image") -> set:
    return {rgb for _, rgb in im.convert("RGB").getcolors(im.width * im.height)}


def same_at(test: unittest.TestCase, out: "Image.Image", spots: list, rgb: tuple[int, int, int]) -> None:
    rgbim = out.convert("RGB")
    test.assertEqual({rgbim.getpixel(s) for s in spots}, {rgb})


class ShrinkTest(unittest.TestCase):
    def case_dot(self, token: str, rgb: tuple[int, int, int]) -> None:
        im = gradient()
        spots = paint(im, rgb)
        self.assertGreaterEqual(len(colors_of(im)), 300)
        with tempfile.TemporaryDirectory() as tmp:
            lines, out = run_shrink(im, {"tokens.css": f":root {{\n  --c-ok: {token};\n}}\n"}, tmp)
        self.assertEqual(lines, [f"보존 색 1개: {hexed(rgb)}"])
        same_at(self, out, spots, rgb)
        self.assertLessEqual(len(colors_of(out)), 256)

    def case_one_line_and_comment(self) -> None:
        im = gradient()
        dots = {c: paint(im, c, 10 + 12 * i) for i, c in enumerate([(17, 17, 17), DOT, (51, 51, 51), (68, 68, 68)])}
        css = "--a: #111111; --b: #22a06b; --c: #333333; /* #444444 */\n"
        with tempfile.TemporaryDirectory() as tmp:
            lines, out = run_shrink(im, {"t.css": css}, tmp)
        self.assertEqual(lines, ["보존 색 3개: #111111,#22a06b,#333333"])
        for c in [(17, 17, 17), DOT, (51, 51, 51)]:
            same_at(self, out, dots[c], c)
        # 주석 안 hex만 있으면 보존 색이 아니다(여러 줄 주석도 같음)
        with tempfile.TemporaryDirectory() as tmp:
            lines, _ = run_shrink(im, {"t.css": "/* a\n --x: #22a06b; */\n"}, tmp)
        self.assertEqual(lines, ["보존 색 없음"])

    def case_values_not_seen(self) -> None:
        """var()·rgb() 값과 사용자 정의 속성이 아닌 속성은 보지 않는다."""
        im = gradient()
        paint(im, DOT)
        css = ":root { --a: var(--b, #22a06b); --b: rgb(34 160 107); } p { color: #22a06b; }\n"
        with tempfile.TemporaryDirectory() as tmp:
            lines, _ = run_shrink(im, {"t.css": css}, tmp)
        self.assertEqual(lines, ["보존 색 없음"])

    def case_exact_256_and_257(self) -> None:
        palette = [(i % 256, 255 - i % 256, 9 + i // 256) for i in range(257)]
        im256 = Image.new("RGB", (16, 16))
        im256.putdata(palette[:256])
        with tempfile.TemporaryDirectory() as tmp:
            lines, out = run_shrink(im256, {"t.css": "--a: #000000;\n"}, tmp)
        self.assertEqual(lines, ["보존 색 없음"])
        self.assertEqual([out.convert("RGB").getpixel((x, y)) for y in range(16) for x in range(16)], palette[:256])
        im257 = Image.new("RGB", (257, 1))
        im257.putdata(palette)
        token = hexed(palette[256])
        with tempfile.TemporaryDirectory() as tmp:
            lines, out = run_shrink(im257, {"t.css": f"--a: {token};\n"}, tmp)
        self.assertEqual(lines, [f"보존 색 1개: {token}"])
        self.assertLessEqual(len(colors_of(out)), 256)
        self.assertEqual(out.convert("RGB").getpixel((256, 0)), palette[256])

    def case_no_preserved(self) -> None:
        im = gradient()
        paint(im, DOT)
        other = {"t.css": "--x: #010203;\n"}  # 원본에 없는 색
        for css, make_dir in ((None, False), ({}, True), (other, True)):
            with tempfile.TemporaryDirectory() as tmp:
                lines, out = run_shrink(im, css, tmp, make_dir)
            self.assertEqual(lines, ["보존 색 없음"])
            self.assertLessEqual(len(colors_of(out)), 256)

    def case_preserved_overflow(self) -> None:
        """보존 색 257개(사용 횟수가 모두 다름): 가장 적게 쓰인 하나가 빠진다."""
        def color(i: int) -> tuple[int, int, int]:
            return (i % 256, (i * 7) % 256, 60 + i // 256)

        pixels, spans = [], {}
        for i in range(300):
            spans[i] = (len(pixels), len(pixels) + i + 1)
            pixels += [color(i)] * (i + 1)
        im = Image.new("RGB", (len(pixels), 1))
        im.putdata(pixels)
        css = "".join(f"--c{i}: {hexed(color(i))};\n" for i in range(257))
        with tempfile.TemporaryDirectory() as tmp:
            lines, out = run_shrink(im, {"t.css": css}, tmp)
        self.assertEqual(lines.count("보존 색 257개 중 256개만 고정"), 1)
        self.assertLessEqual(len(colors_of(out)), 256)
        kept = colors_of(out)
        self.assertNotIn(color(0), kept)
        rgb = out.convert("RGB")
        for i in range(1, 257):
            first, last = spans[i]
            self.assertEqual({rgb.getpixel((x, 0)) for x in range(first, last)}, {color(i)})
        # 횟수가 같으면 RGB 값이 작은 순으로 남기므로 가장 큰 RGB가 빠진다
        flat = Image.new("RGB", (257, 1))
        flat.putdata([color(i) for i in range(257)])
        with tempfile.TemporaryDirectory() as tmp:
            lines, out = run_shrink(flat, {"t.css": css}, tmp)
        self.assertNotIn(max(color(i) for i in range(257)), colors_of(out))
        self.assertEqual(len(colors_of(out)), 256)

    def case_pure_rules(self) -> None:
        """보존 색 고르기와 안내 글자는 파일·Pillow 없이 정해진다."""
        self.assertEqual(shrink.css_colors("--a: #111; --b: var(--a); /* --c: #222222; */ p { color: #333333 }"), {(17, 17, 17)})
        self.assertEqual(shrink.notices(set()), ["보존 색 없음"])
        self.assertEqual(shrink.notices({DOT, (1, 2, 3)}), ["보존 색 2개: #010203,#22a06b"])
        many = {(i % 256, i // 256, 0) for i in range(257)}
        self.assertEqual(shrink.notices(many)[1:], ["보존 색 257개 중 256개만 고정"])

    def case_imports_alone(self) -> None:
        """shrink.py만 import하고 shoot.py·playwright는 불러오지 않는다."""
        code = "import sys; sys.path.insert(0, sys.argv[1]); import shrink; sys.exit(1 if {'shoot', 'playwright'} & set(sys.modules) else 0)"
        done = subprocess.run([sys.executable, "-I", "-B", "-c", code, str(MOCKUP)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    @unittest.skipUnless(shrink.AVAILABLE, SKIP_WHY)
    def test_f_pl_13_ac16_shrink_keeps_tokens(self) -> None:
        self.case_dot("#22a06b", DOT)
        self.case_dot("#2a6", (34, 170, 102))
        self.case_one_line_and_comment()
        self.case_values_not_seen()
        self.case_exact_256_and_257()
        self.case_no_preserved()
        self.case_preserved_overflow()
        self.case_pure_rules()
        self.case_imports_alone()


def run_check(args: list[str], cwd: str, config: str | None, ceiling: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_CEILING_DIRECTORIES=ceiling)
    if config:
        env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="project.config", GIT_CONFIG_VALUE_0=config)
    return subprocess.run(
        [sys.executable, str(MOCKUP / "size_check.py"), *args], capture_output=True, text=True, encoding="utf-8", cwd=cwd, env=env
    )


class SizeCheckTest(unittest.TestCase):
    def test_f_pl_13_ac17_size_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work, other = Path(tmp, "a", "work"), Path(tmp, "b", "other")  # 대상 파일 폴더, 엉뚱한 작업 폴더
            work.mkdir(parents=True)
            other.mkdir(parents=True)
            cfg = Path(tmp, "cfg.toml")
            cfg.write_text("[data]\nmax_file_mb = 0.001\n", encoding="utf-8")  # 1048바이트
            exact, over = work / "exact.bin", work / "over.bin"
            exact.write_bytes(b"x" * 1048)
            over.write_bytes(b"x" * 1049)

            def check(path: Path | str, config: str | None = str(cfg)) -> subprocess.CompletedProcess:
                return run_check([str(path)], str(other), config, tmp)

            done = check(exact)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            done = check(over)
            self.assertEqual(done.returncode, 1)
            self.assertIn("deck.json의 화면 수를 줄이거나 시안 버전을 나눈다", done.stdout)
            # 키 없음, 0, 설정 파일 못 찾음: 비교하지 않고 exit 0
            for text in ("[data]\nprotected_globs = []\n", "[data]\nmax_file_mb = 0\n"):
                path = Path(tmp, "nokey.toml")
                path.write_text(text, encoding="utf-8")
                done = check(over, str(path))
                self.assertEqual((done.returncode, "크기 비교 안 함" in done.stdout), (0, True), done.stdout + done.stderr)
            done = check(over, None)
            self.assertEqual((done.returncode, "크기 비교 안 함" in done.stdout), (0, True), done.stdout + done.stderr)
            # 파일 없음, 폴더, 인자 없음: exit 2
            self.assertEqual(check(work / "none.bin").returncode, 2)
            self.assertEqual(check(work).returncode, 2)
            self.assertEqual(run_check([], str(other), str(cfg), tmp).returncode, 2)
            # 값이 숫자가 아님, TOML 오류: 통과로 보이지 않게 exit 2
            for text in ('[data]\nmax_file_mb = "abc"\n', "[data\nmax_file_mb = 1\n"):
                path = Path(tmp, "bad.toml")
                path.write_text(text, encoding="utf-8")
                self.assertEqual(check(exact, str(path)).returncode, 2, text)
            # git config가 없으면 대상 파일 폴더 옆 ../docs/project.toml을 본다(작업 폴더 옆 설정은 안 봄)
            for repo_dir, mb in (("a", "0.001"), ("b", "50")):
                Path(tmp, repo_dir, "docs").mkdir()
                Path(tmp, repo_dir, "docs", "project.toml").write_text(f"[data]\nmax_file_mb = {mb}\n", encoding="utf-8")
            self.assertEqual(check(exact, None).returncode, 0)
            self.assertEqual(check(over, None).returncode, 1)
        self.case_repo_of_target()

    def case_repo_of_target(self) -> None:
        """작업 폴더가 아니라 대상 파일이 있는 저장소의 git 설정을 읽는다."""
        with tempfile.TemporaryDirectory() as tmp:
            repo, other = Path(tmp, "repo"), Path(tmp, "other")
            repo.mkdir()
            other.mkdir()
            cfg = Path(tmp, "cfg.toml")
            cfg.write_text("[data]\nmax_file_mb = 0.001\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "project.config", str(cfg)], check=True)
            over = repo / "over.bin"
            over.write_bytes(b"x" * 1049)
            done = run_check([str(over)], str(other), None, tmp)
            self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
            # 상대 경로 설정 값은 대상 저장소 루트에서 푼다(작업 폴더에는 같은 이름 파일이 없음)
            subprocess.run(["git", "-C", str(repo), "config", "project.config", "../cfg.toml"], check=True)
            deep = other / "deep"  # 작업 폴더 기준이면 other/cfg.toml이 되어 못 찾음
            deep.mkdir()
            done = run_check([str(over)], str(deep), None, tmp)
            self.assertEqual(done.returncode, 1, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
