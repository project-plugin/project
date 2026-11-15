"""시안 원본(HTML)을 화면별 PNG로 뽑는다.

사용: python shoot.py <시안 버전 폴더>
  예: python ../project/tools/mockup/shoot.py docs/design/ax-ui/mockups/v0

<버전>/src/index.html?s=<화면 ID> 를 열어 <버전>/png/<화면 ID>.png 로 저장한다.
화면 목록은 <버전>/src/deck.json 의 "screens" 또는 type이 "screen"인 슬라이드의 "image"다.
준비물: pip install playwright pillow, 설치된 Chrome (없으면 `playwright install chromium`).
PNG는 256색(디더링 없음)으로 줄여 저장한다. 화면이 많아도 PPT가 저장소 크기 제한(5MB)을 넘지 않게 하려는 것이다.
Pillow가 없으면 줄이지 않고 저장한다.
"""
import json
import pathlib
import sys

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright가 없습니다: pip install playwright")

try:
    from PIL import Image
except ImportError:
    Image = None


def shrink(path):
    """평면 색 위주의 화면이라 256색으로 줄여도 글자·선이 그대로 보인다."""
    if Image is None:
        return
    im = Image.open(path).convert("RGB")
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


def screens_of(deck):
    if deck.get("screens"):
        return deck["screens"]
    return [s["image"] for s in deck.get("slides", []) if s.get("type") == "screen"]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ver = pathlib.Path(sys.argv[1]).resolve()
    src = ver / "src"
    deck = json.loads((src / "deck.json").read_text(encoding="utf-8"))
    w, h = deck.get("viewport", [1440, 900])
    out = ver / "png"
    out.mkdir(exist_ok=True)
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
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(200)
            text = page.evaluate("document.body.innerText.trim().length")
            if errors or text < 20:
                # 스크립트 오류로 빈 화면이 PNG로 저장되는 것을 막는다
                failed.append(f"{sid}: {'; '.join(errors) or '화면이 비어 있음'}")
                continue
            page.screenshot(path=str(out / f"{sid}.png"))
            shrink(out / f"{sid}.png")
            print("saved", sid)
        browser.close()
    if Image is None:
        print("Pillow가 없어 PNG를 줄이지 않았습니다(pip install pillow). PPT가 커질 수 있습니다.")
    if failed:
        sys.exit("실패:\n  " + "\n  ".join(failed))


if __name__ == "__main__":
    main()
