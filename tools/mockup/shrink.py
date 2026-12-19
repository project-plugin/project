"""화면 PNG를 256색으로 줄인다. 시안 CSS의 토큰 색은 그대로 남긴다.

playwright 없이 import된다. shoot.py가 화면마다 shrink()를 부른다.
Pillow가 없으면 AVAILABLE이 False이고 shrink()는 아무것도 하지 않는다.

보존 색: <버전>/src/*.css 의 사용자 정의 속성(--이름: 값)에 #rrggbb·#rgb 리터럴로 적힌 색 중
원본 PNG에 있는 색. var()·rgb() 값은 보지 않는다. 주석 안은 뺀다.
"""
import pathlib
import re
import struct

try:
    from PIL import Image
except ImportError:
    Image = None

AVAILABLE = Image is not None
LIMIT = 256

_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_DECL = re.compile(r"--[\w-]+\s*:\s*([^;{}]*)")
_FUNC = re.compile(r"\b(?:var|rgba?)\([^)]*\)")
_HEX = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def _rgb(literal):
    h = literal[1:]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def css_colors(text):
    """CSS 글자에서 사용자 정의 속성 값의 hex 리터럴을 RGB 집합으로 돌려준다. 주석·var()·rgb()는 뺀다."""
    found = set()
    for value in _DECL.findall(_COMMENT.sub("", text)):
        found.update(_rgb(m) for m in _HEX.findall(_FUNC.sub("", value)))
    return found


def token_colors(css_dir):
    """css_dir의 *.css 전부에서 css_colors()를 모은다. 폴더가 없으면 빈 집합이다."""
    found = set()
    for css in sorted(pathlib.Path(css_dir).glob("*.css")):
        found |= css_colors(css.read_text(encoding="utf-8", errors="replace"))
    return found


def _hex(rgb):
    return "#%02x%02x%02x" % rgb


def _by_use(colors):
    """(횟수, RGB) 목록을 많이 쓰인 순, 같으면 RGB 값이 작은 순으로 정렬한 RGB 목록."""
    return [rgb for _, rgb in sorted(colors, key=lambda c: (-c[0], c[1]))]


def _palette(colors, preserved):
    """보존 색을 앞에 고정하고 남은 자리를 많이 쓰인 색 순으로 채운다. 보존 색이 넘치면 256개만 고정한다."""
    keep = _by_use([c for c in colors if c[1] in preserved])
    rest = _by_use([c for c in colors if c[1] not in preserved])
    return (keep + rest)[:LIMIT]


def notices(preserved):
    """보존 색에 대해 찍을 안내 줄 목록."""
    if not preserved:
        return ["보존 색 없음"]
    lines = [f"보존 색 {len(preserved)}개: " + ",".join(_hex(c) for c in sorted(preserved))]
    if len(preserved) > LIMIT:
        lines.append(f"보존 색 {len(preserved)}개 중 {LIMIT}개만 고정")
    return lines


def _nearest(palette, others):
    """팔레트에 없는 색마다 가장 가까운 팔레트 번호를 돌려준다."""
    # 빈 팔레트 칸이 검정으로 채워지면 원치 않는 색이 선택될 수 있다. 마지막 유효 색으로 남은 칸을 채운다.
    flat = [v for rgb in palette + [palette[-1]] * (LIMIT - len(palette)) for v in rgb]
    ref = Image.new("P", (1, 1))
    ref.putpalette(flat)
    probe = Image.new("RGB", (len(others), 1))
    probe.putdata(others)
    idx = probe.quantize(palette=ref, dither=Image.Dither.NONE).tobytes()
    return {rgb: min(i, len(palette) - 1) for rgb, i in zip(others, idx)}


def _remap(im, palette):
    """픽셀마다 팔레트 번호를 매겨 P 이미지를 만든다. 팔레트에 있는 색은 그대로, 없는 색은 가까운 색."""
    slot = {rgb: i for i, rgb in enumerate(palette)}
    others = [rgb for _, rgb in im.getcolors(im.width * im.height) if rgb not in slot]
    if others:
        slot.update(_nearest(palette, others))
    key = {rgb: struct.unpack("=I", bytes(rgb + (255,)))[0] for rgb in slot}
    lut = {key[rgb]: i for rgb, i in slot.items()}
    pixels = memoryview(im.convert("RGBA").tobytes()).cast("I")
    out = Image.frombytes("P", im.size, bytes(map(lut.__getitem__, pixels)))
    out.putpalette([v for rgb in palette for v in rgb])
    return out


def shrink(path, css_dir=None):
    """PNG 하나를 256색 이하로 줄여 같은 경로에 저장한다. css_dir은 시안 src 폴더다."""
    if Image is None:
        return
    im = Image.open(path).convert("RGB")
    colors = im.getcolors(im.width * im.height)
    present = {rgb for _, rgb in colors}
    preserved = (token_colors(css_dir) if css_dir else set()) & present
    print("\n".join(notices(preserved)))
    if preserved or len(colors) <= LIMIT:
        _remap(im, _palette(colors, preserved)).save(path, optimize=True)
        return
    # 평면 색 위주의 화면이라 256색으로 줄여도 글자·선이 그대로 보인다
    im.quantize(colors=LIMIT, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
