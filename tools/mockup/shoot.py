"""시안 원본(HTML)을 화면별 PNG로 뽑는다.

사용: python shoot.py [--raw] <시안 버전 폴더>
  예: python <Plugin 루트>/tools/mockup/shoot.py docs/design/ax-ui/mockups/v0

<버전>/src/index.html?s=<화면 ID> 를 열어 <버전>/png/<화면 ID>.png 로 저장한다.
화면 목록은 <버전>/src/deck.json 의 "screens" 또는 type이 "screen"인 슬라이드의 "image"다.
준비물: pip install playwright pillow, 설치된 Chrome (없으면 `playwright install chromium`).
PNG는 256색(디더링 없음)으로 줄여 저장한다. 화면이 많아도 PPT가 저장소 크기 제한을 넘지 않게 하려는 것이다.
<버전>/src/*.css 의 토큰 색(사용자 정의 속성의 #rrggbb·#rgb)은 줄여도 그대로 남긴다(shrink.py).
--raw: 줄이기 전 PNG를 <버전>/png-raw/<화면 ID>.png 에도 저장한다(색 보존 대조용).
Pillow가 없으면 줄이지 않고 저장한다.
"""
import json
import pathlib
import shutil
import sys

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright가 없습니다: pip install playwright")

from shrink import AVAILABLE, shrink


def screens_of(deck):
    if deck.get("screens"):
        return deck["screens"]
    return [s["image"] for s in deck.get("slides", []) if s.get("type") == "screen"]


def main():
    args = [a for a in sys.argv[1:] if a != "--raw"]
    raw = len(args) != len(sys.argv) - 1
    if len(args) != 1:
        sys.exit(__doc__)
    ver = pathlib.Path(args[0]).resolve()
    src = ver / "src"
    deck = json.loads((src / "deck.json").read_text(encoding="utf-8"))
    w, h = deck.get("viewport", [1440, 900])
    out = ver / "png"
    out.mkdir(exist_ok=True)
    if raw:
        (ver / "png-raw").mkdir(exist_ok=True)
    failed = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        for sid in screens_of(deck):
            errors.clear()
            page.goto((src / "index.html").as_uri() + f"?s={sid}")
            # 대체 글꼴로 먼저 그린 화면을 캡처하면 줄바꿈과 버튼 폭이 실제 시안과 달라진다.
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(200)
            text = page.evaluate("document.body.innerText.trim().length")
            if errors or text < 20:
                # 스크립트 오류로 빈 화면이 PNG로 저장되는 것을 막는다
                failed.append(f"{sid}: {'; '.join(errors) or '화면이 비어 있음'}")
                continue
            page.screenshot(path=str(out / f"{sid}.png"))
            if raw:
                shutil.copyfile(out / f"{sid}.png", ver / "png-raw" / f"{sid}.png")
            shrink(out / f"{sid}.png", src)
            print("saved", sid)
        browser.close()
    if not AVAILABLE:
        print("Pillow가 없어 PNG를 줄이지 않았습니다(pip install pillow). PPT가 커질 수 있습니다.")
    if failed:
        sys.exit("실패:\n  " + "\n  ".join(failed))


if __name__ == "__main__":
    main()
