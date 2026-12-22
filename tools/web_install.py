"""The web editor as an installable app (docs/WEB_OFFLINE_PLAN.md OF5): web/manifest.webmanifest and its icons.

The manifest is generated from docs/web_look/colors.json (the desktop's default theme) and compared as data
by the freshness check. The icons are made from resources/icon.png with Pillow; resizing can differ by a pixel
between Pillow versions, so they are compared by the source picture they were made from
(web/icons/source.json records its SHA-256), not pixel by pixel. Run tools/gen_web_data.py, which calls write().
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
SOURCE = ROOT / "resources" / "icon.png"
COLORS = ROOT / "docs" / "web_look" / "colors.json"
MANIFEST = "manifest.webmanifest"
ICON_DIR = "icons"
RECORD = f"{ICON_DIR}/source.json"
# (file, size, purpose); a maskable icon is cropped by the system to its own shape, so its picture keeps to
# the middle 80 % (the "safe zone") on a full background.
ICONS = (("icon-192.png", 192, "any"), ("icon-512.png", 512, "any"), ("icon-maskable-512.png", 512, "maskable"))
# resources/icon.svg's background: a radial gradient centred at (18 %, 14 %), radius 105 %.
GRADIENT = ((0.0, (0x22, 0xA6, 0xFF)), (0.45, (0x3B, 0x4F, 0xE0)), (1.0, (0x9A, 0x2F, 0xE0)))
MASKABLE_SCALE = 0.92              # the picture, on that gradient; the controller stays inside the 80 % circle


def _gradient(size):
    """resources/icon.svg's background gradient over a whole square of `size` (Pillow image, RGB)."""
    from PIL import Image
    w, h = size
    cx, cy, r = 0.18 * w, 0.14 * h, 1.05 * w
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = min(1.0, ((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2) ** .5 / r)
            for (t0, c0), (t1, c1) in zip(GRADIENT, GRADIENT[1:]):
                if t <= t1:
                    k = (t - t0) / (t1 - t0)
                    px[x, y] = tuple(round(a + (b - a) * k) for a, b in zip(c0, c1))
                    break
    return img


def build_manifest():
    colors = json.loads(COLORS.read_text(encoding="utf-8"))["default"]["colors"]
    return {
        "name": "PyGameMaker Web",
        "short_name": "PyGameMaker",
        "description": "Make games with blocks, in the browser, with or without a connection.",
        # no "id": it is resolved against the ORIGIN (an "id" of "./" would name all of gabe1290.github.io),
        # and without one it is the start_url, which is right.
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": colors["window"],      # the page behind the editor (--bg)
        "theme_color": colors["base"],             # the toolbar (--surface)
        "icons": [{"src": f"{ICON_DIR}/{name}", "sizes": f"{size}x{size}", "type": "image/png", "purpose": purpose}
                  for name, size, purpose in ICONS],
    }


def render(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def source_record():
    return {"source": "resources/icon.png", "sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "icons": [name for name, _, _ in ICONS]}


def stale(web=WEB):
    """The paths (relative to web/) that write() would change."""
    out = []
    m = web / MANIFEST
    if not m.exists() or json.loads(m.read_text(encoding="utf-8")) != build_manifest():
        out.append(MANIFEST)
    rec = web / RECORD
    if (not rec.exists() or json.loads(rec.read_text(encoding="utf-8")) != source_record()
            or any(not (web / ICON_DIR / name).exists() for name, _, _ in ICONS)):
        out.append(RECORD)
    return out


def make_icons(dest):
    from PIL import Image                               # only needed when the source picture changed
    src = Image.open(SOURCE).convert("RGBA")
    dest.mkdir(parents=True, exist_ok=True)
    for name, size, purpose in ICONS:
        if purpose == "maskable":
            img = _gradient(src.size).convert("RGBA")   # the icon's own background, to the edges
            img.alpha_composite(src)                    # so the rounded corners melt into it
            inner = round(size * MASKABLE_SCALE)
            pad = (size - inner) // 2
            out = _gradient((size, size)).convert("RGBA")
            out.alpha_composite(img.resize((inner, inner), Image.LANCZOS), (pad, pad))
            img = out.convert("RGB")                    # a maskable icon has no transparency
        else:
            img = src.resize((size, size), Image.LANCZOS)
        img.save(dest / name, optimize=True)


def write(web=WEB):
    """Writes what is stale; returns the paths written."""
    todo = stale(web)
    if MANIFEST in todo:
        with open(web / MANIFEST, "w", encoding="utf-8", newline="\n") as f:
            f.write(render(build_manifest()))
    if RECORD in todo:
        make_icons(web / ICON_DIR)
        with open(web / RECORD, "w", encoding="utf-8", newline="\n") as f:
            f.write(render(source_record()))
    return todo
