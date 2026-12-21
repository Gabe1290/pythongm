"""web/src/png.js reads and writes pictures without changing a single value, in Chromium and Firefox.

A canvas would not do: it changes half-transparent pixels (docs/WEB_PAINT_EDITORS_PLAN.md, P1).
"""
import base64
import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok  # noqa: E402
from test_web_browsers import _launch  # noqa: E402
from test_web_bundle import site  # noqa: F401,E402  (a module-scoped fixture)

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

READ = """async (b64) => {
  const { decodePng, encodePng } = await import('/src/png.js');
  const text = (d) => { let s = ''; for (let i = 0; i < d.length; i += 8192) s += String.fromCharCode(...d.subarray(i, i + 8192)); return btoa(s); };
  const picture = await decodePng(Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)));
  if (!picture) return null;
  const { width: w, height: h, data } = picture;
  const first = [...data.subarray(0, 4)];
  data.set([1, 2, 3, 4], 0);                                   // change one pixel, save
  const saved = await encodePng(picture);
  data.set(first, 0);
  return { size: [w, h], pixels: text(data), saved: text(saved) };
}"""


@pytest.fixture(scope="module", params=["chromium", "firefox"])
def page(request, site):  # noqa: F811
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser, why = _launch(p, request.param)
        if browser is None:
            pytest.skip(f"{request.param} cannot start here: {why}")
        page = browser.new_page()
        page.goto(site)
        yield page
        browser.close()


def _png(image, **options):
    out = io.BytesIO()
    image.save(out, "PNG", **options)
    return out.getvalue()


def _check(page, data, what):
    from PIL import Image
    truth = Image.open(io.BytesIO(data)).convert("RGBA")
    got = page.evaluate(READ, base64.b64encode(data).decode())
    assert got, f"{what}: not read"
    assert tuple(got["size"]) == truth.size, what
    assert base64.b64decode(got["pixels"]) == truth.tobytes(), f"{what}: pixels changed on reading"
    saved = Image.open(io.BytesIO(base64.b64decode(got["saved"])))
    saved.load()                                               # a wrong checksum raises here
    assert (saved.mode, saved.size) == ("RGBA", truth.size), what
    assert saved.tobytes() == bytes([1, 2, 3, 4]) + truth.tobytes()[4:], f"{what}: pixels changed on saving"


def test_every_opacity_survives(page):
    from PIL import Image
    every = Image.new("RGBA", (256, 256))
    every.putdata([(x, 255 - x, (x * 7) % 256, a) for a in range(256) for x in range(256)])
    _check(page, _png(every), "all opacities")


@pytest.mark.parametrize("mode", ["1", "L", "LA", "RGB", "P2", "P4", "P16", "P", "L key", "RGB key", "P alpha", "one pixel"])
def test_every_kind_of_png_is_read(page, mode):
    from PIL import Image
    w, h = 37, 11                                              # odd width: rows of 1, 2 and 4 bits end mid-byte
    colour = Image.new("RGB", (w, h))
    colour.putdata([(x * 6, y * 20, (x * y) % 256) for y in range(h) for x in range(w)])
    grey = colour.convert("L")
    pictures = {
        "1": lambda: _png(grey.point(lambda v: 255 if v > 60 else 0).convert("1")),
        "L": lambda: _png(grey), "RGB": lambda: _png(colour),
        "LA": lambda: _png(Image.merge("LA", (grey, colour.getchannel("R")))),
        "P2": lambda: _png(colour.quantize(2)), "P4": lambda: _png(colour.quantize(4)),
        "P16": lambda: _png(colour.quantize(16)), "P": lambda: _png(colour.quantize(200)),
        "L key": lambda: _png(grey, transparency=grey.getpixel((5, 5))),
        "RGB key": lambda: _png(colour, transparency=colour.getpixel((5, 5))),
        "P alpha": lambda: _png(colour.quantize(16), transparency=bytes(range(0, 256, 16))),
        "one pixel": lambda: _png(Image.new("RGBA", (1, 1), (9, 8, 7, 6))),
    }
    _check(page, pictures[mode](), mode)


def test_the_example_pictures_survive(page):
    for path in sorted((ROOT / "examples").glob("*/*/*.png")):
        if path.parent.name != "thumbnails":
            _check(page, path.read_bytes(), path.relative_to(ROOT).as_posix())


def test_what_it_cannot_read_is_left_to_the_browser(page):
    from PIL import Image
    good = _png(Image.new("RGBA", (40, 40), (1, 2, 3, 4)))
    interlaced = good[:28] + b"\x01" + good[29:]
    deep = _png(Image.new("I;16", (8, 8), 1234))
    for name, data in {"interlaced": interlaced, "16 bits": deep, "cut short": good[:-30], "empty": b"",
                       "text": b"not a picture" * 9}.items():
        assert page.evaluate(READ, base64.b64encode(data).decode()) is None, name
