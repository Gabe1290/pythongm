"""The web drawing tools draw what the desktop's do, pixel for pixel.

Random strokes run through editors/sprite_editor/sprite_tools.py and web/src/paint_tools.js. The one allowed
differences: a half-transparent selection laid over other pixels is mixed by Qt with its own rounding, and the
desktop's pencil and eraser skip a line that starts left of the picture (its bug, see TODO.md; the web draws it).
"""
import base64
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from conftest import skip_without_pyside6  # noqa: E402
from test_web_app_browser import _browser_ok  # noqa: E402
from test_web_bundle import site  # noqa: F401,E402  (a module-scoped fixture)

pytestmark = [skip_without_pyside6, pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")]

COLOURS = [(0, 0, 0, 255), (255, 0, 0, 255), (10, 200, 30, 255), (40, 50, 60, 90), (0, 0, 0, 0)]
TOOLS = ["pencil", "eraser", "fill", "line", "rectangle", "ellipse", "select", "color_picker"]

RUN = """async (jobs) => {
  const T = await import('/src/paint_tools.js');
  const un = (s) => Uint8ClampedArray.from(atob(s), (c) => c.charCodeAt(0));
  const text = (d) => btoa(String.fromCharCode(...d));
  return jobs.map(({ w, h, pixels, steps }) => {
    let p = { width: w, height: h, data: un(pixels) };
    const options = { size: 1, filled: false }; const tools = T.createTools(options);
    for (const [what, ...a] of steps) {
      if (what === 'stroke') {
        const [tool, size, filled, color, points] = a;
        Object.assign(options, { size, filled });
        points.forEach(([x, y], i) => tools[tool][i === 0 ? 'press' : i === points.length - 1 ? 'release' : 'move'](p, x, y, color));
      } else if (what === 'select') { if (a[0] === 'all') tools.select.all(p); else tools.select[a[0]](p); }
      else p = T[what](p, ...a);
    }
    return { w: p.width, h: p.height, pixels: text(p.data), picked: tools.color_picker.picked, rect: tools.select.rect };
  });
}"""


@pytest.fixture(scope="module")
def page(site):  # noqa: F811
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(site)
        yield page
        browser.close()


def _qimage(w, h, pixels):
    from PySide6.QtGui import QImage
    return QImage(pixels, w, h, w * 4, QImage.Format_RGBA8888).convertToFormat(QImage.Format_ARGB32).copy()


def _bytes(image):
    from PySide6.QtGui import QImage
    straight = image.convertToFormat(QImage.Format_RGBA8888)      # named: its memory must outlive constBits()
    return bytes(straight.constBits())                            # 4 bytes a pixel, so rows have no padding


def _desktop(job):
    """The same steps with the desktop's tools and its editors' mirror and resize code."""
    from PySide6.QtCore import QRect, Qt
    from PySide6.QtGui import QColor, QImage, QPainter
    from editors.sprite_editor import sprite_tools as D
    tools = {"pencil": D.PencilTool(), "eraser": D.EraserTool(), "fill": D.FillTool(), "line": D.LineTool(),
             "rectangle": D.RectTool(), "ellipse": D.EllipseTool(), "select": D.SelectTool(), "color_picker": D.ColorPickerTool()}
    image = _qimage(job["w"], job["h"], base64.b64decode(job["pixels"]))
    select = tools["select"]
    for what, *a in job["steps"]:
        if what == "stroke":
            name, size, filled, colour, points = a
            tool = tools[name]
            tool.size, tool.filled = size, filled
            calls = [tool.on_press] + [tool.on_move] * (len(points) - 2) + [tool.on_release]
            for call, (x, y) in zip(calls, points):
                call(image, x, y, QColor(*colour))
        elif what == "select":
            if a[0] == "all":
                select.commit(image)
                select.selection_rect = QRect(0, 0, image.width(), image.height())
            else:
                {"copy": select.copy_selection, "cut": select.cut_selection, "paste": select.paste,
                 "remove": select.delete_selection, "commit": select.commit}[a[0]](image)
        elif what == "mirrorHorizontal":
            image = D.mirror_horizontal(image)
        elif what == "mirrorVertical":
            image = D.mirror_vertical(image)
        elif what == "resizeCanvas":
            w, h, ax, ay = a
            out = QImage(w, h, QImage.Format_ARGB32)
            out.fill(QColor(0, 0, 0, 0))
            painter = QPainter(out)
            painter.drawImage(int((w - image.width()) * ax), int((h - image.height()) * ay), image)
            painter.end()
            image = out
        elif what == "scalePicture":
            image = image.scaled(*a, Qt.IgnoreAspectRatio, Qt.SmoothTransformation).convertToFormat(QImage.Format_ARGB32)
    r, c = select.selection_rect, tools["color_picker"].picked_color
    return {"w": image.width(), "h": image.height(), "pixels": _bytes(image),
            "picked": list(c.getRgb()) if c else None,
            "rect": {"x": r.x(), "y": r.y(), "w": r.width(), "h": r.height()} if r else None}


def _picture(rng, w, h, colours=COLOURS):
    """Blocks of colour, so a fill has areas to fill."""
    block = rng.randint(1, 6)
    cells = {}
    return b"".join(bytes(cells.setdefault((x // block, y // block), rng.choice(colours))) for y in range(h) for x in range(w))


def _stroke(rng, tool, w, h):
    left = 0 if tool in ("pencil", "eraser") else -4
    points = [(rng.randint(left, w + 3), rng.randint(-4, h + 3)) for _ in range(rng.randint(3, 6))]
    if rng.random() < 0.15:
        points = [points[0]] * 2                               # a plain click
    return ["stroke", tool, rng.randint(1, 16) if rng.random() < 0.5 else rng.randint(1, 3), rng.random() < 0.5,
            rng.choice(COLOURS), points]


def _job(rng, steps, colours=COLOURS, size=None):
    w, h = size or (rng.randint(1, 40), rng.randint(1, 40))
    return {"w": w, "h": h, "pixels": base64.b64encode(_picture(rng, w, h, colours)).decode(), "steps": steps(w, h)}


def _compare(page, jobs, near=0):
    shown = page.evaluate(RUN, jobs)
    changed = 0
    for i, (job, web) in enumerate(zip(jobs, shown)):
        desk = _desktop(job)
        got = base64.b64decode(web["pixels"])
        assert [web[k] for k in ("w", "h", "picked", "rect")] == [desk[k] for k in ("w", "h", "picked", "rect")], (i, job["steps"])
        if near:
            assert all(abs(a - b) <= near for a, b in zip(got, desk["pixels"])), (i, job["steps"])
        else:
            assert got == desk["pixels"], (i, job["steps"])
        changed += got != base64.b64decode(job["pixels"])
    return changed


@pytest.mark.parametrize("tool", TOOLS)
def test_strokes_match_the_desktop(page, tool):
    rng = random.Random(tool)
    # opaque and clear pixels only for the selection: nothing for Qt to mix
    colours = [c for c in COLOURS if c[3] in (0, 255)] if tool == "select" else COLOURS
    jobs = [_job(rng, lambda w, h: [_stroke(rng, tool, w, h) for _ in range(4)], colours) for _ in range(300)]
    changed = _compare(page, jobs)
    assert changed == 0 if tool == "color_picker" else changed > 60


def test_a_stroke_coming_in_from_the_left_edge_has_no_gap(page):
    clear = base64.b64encode(bytes(10 * 3 * 4)).decode()
    job = {"w": 10, "h": 3, "pixels": clear, "steps": [["stroke", "pencil", 1, False, (1, 2, 3, 255), [(-3, 1), (6, 1), (6, 1)]]]}
    [web] = page.evaluate(RUN, [job])
    row = base64.b64decode(web["pixels"])[40:80]
    assert row == bytes([1, 2, 3, 255]) * 7 + bytes(12)


def test_selections_are_cut_copied_pasted_and_dragged_alike(page):
    rng = random.Random(7)
    colours = [c for c in COLOURS if c[3] in (0, 255)]

    def steps(w, h):
        out = [["select", "all"], ["select", "copy"]]          # both sides start from the same clipboard
        for _ in range(8):
            out.append(_stroke(rng, "select", w, h) if rng.random() < 0.5
                       else ["select", rng.choice(["copy", "cut", "paste", "remove", "commit", "all"])])
        return out + [["select", "commit"]]
    assert _compare(page, [_job(rng, steps, colours) for _ in range(300)]) > 150


def test_half_transparent_selections_mix_as_on_the_desktop(page):
    """Laid over an opaque picture the colours agree to one or two steps of 255."""
    rng = random.Random(3)
    colours = [(200, 30, 90, 255), (20, 220, 250, 255), (90, 90, 90, 120), (255, 255, 0, 200)]
    jobs = [{**_job(rng, lambda w, h: [["select", "all"], ["select", "copy"], ["select", "commit"], ["resizeCanvas", w, h, 0, 0],
                                       ["stroke", "rectangle", 1, True, (30, 60, 90, 255), [(0, 0), (w, h), (w, h)]],
                                       ["select", "paste"], ["select", "commit"]], colours)} for _ in range(60)]
    assert _compare(page, jobs, near=2) > 50


@pytest.mark.parametrize("what", ["mirrorHorizontal", "mirrorVertical", "resizeCanvas"])
def test_whole_picture_changes_match(page, what):
    rng = random.Random(what)

    def steps(w, h):
        if what != "resizeCanvas":
            return [[what]]
        return [[what, rng.randint(1, 50), rng.randint(1, 50), rng.choice([0, 0.5, 1]), rng.choice([0, 0.5, 1])]]
    colours = COLOURS if what != "resizeCanvas" else [c for c in COLOURS if c[3] in (0, 255)]
    assert _compare(page, [_job(rng, steps, colours) for _ in range(120)]) > 60


def test_scaling_is_smooth_like_the_desktops(page):
    """Qt has its own smoothing arithmetic, so sizes must be equal and colours close on average, not identical."""
    rng = random.Random(5)
    jobs = [_job(rng, lambda w, h: [["scalePicture", rng.randint(4, 70), rng.randint(4, 70)]],
                 [(255, 0, 0, 255), (0, 0, 255, 255), (250, 250, 250, 255)], (rng.randint(8, 40), rng.randint(8, 40))) for _ in range(60)]
    for job, web in zip(jobs, page.evaluate(RUN, jobs)):
        desk = _desktop(job)
        assert (web["w"], web["h"]) == (desk["w"], desk["h"]) == tuple(job["steps"][0][1:])
        got = base64.b64decode(web["pixels"])
        assert set(got[3::4]) == {255}, "an opaque picture stays opaque"
        assert sum(abs(a - b) for a, b in zip(got, desk["pixels"])) / len(got) < 12, job["steps"]
