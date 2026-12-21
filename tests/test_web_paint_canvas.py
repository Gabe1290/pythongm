"""P3 of docs/WEB_PAINT_EDITORS_PLAN.md: the drawing surface and its panel, used with mouse, fingers and keyboard."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok  # noqa: E402
from test_web_bundle import site  # noqa: F401,E402  (a module-scoped fixture)

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

MOUNT = """async ([w, h]) => {
  const { createPaintEditor } = await import('/src/paint_panel.js');
  const { blankPicture } = await import('/src/paint_tools.js');
  document.getElementById('home').hidden = true;
  const picture = blankPicture(w, h);
  window.changes = 0;
  window.paint = createPaintEditor({ picture, onChange: () => { window.changes += 1; } });
  document.getElementById('centre').append(window.paint.element);
  await new Promise((r) => setTimeout(r, 60));
}"""


@pytest.fixture(scope="module")
def browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def paint(browser, site):  # noqa: F811
    context = browser.new_context(viewport={"width": 1300, "height": 850}, has_touch=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(site)
    yield Paint(page)
    context.close()
    assert errors == []


class Paint:
    def __init__(self, page):
        self.page = page

    def open(self, w=16, h=16):
        self.page.evaluate(MOUNT, [w, h])
        return self

    def js(self, code, arg=None):
        return self.page.evaluate(f"(arg) => {{ const c = window.paint.canvas; return {code}; }}", arg)

    def at(self, x, y):
        """The middle of a picture pixel, on the page."""
        return self.js("""(() => { const v = c.element; const r = v.getBoundingClientRect(); const p = c.picture; const z = c.zoom;
          const o = (size, view, scroll) => size * z + 40 <= view ? Math.floor((view - size * z) / 2) : 20 - Math.round(scroll);
          return [r.left + v.clientLeft + o(p.width, v.clientWidth, v.scrollLeft) + (arg[0] + .5) * z,
                  r.top + v.clientTop + o(p.height, v.clientHeight, v.scrollTop) + (arg[1] + .5) * z]; })()""", [x, y])

    def drag(self, *points, release=True):
        mouse = self.page.mouse
        mouse.move(*self.at(*points[0]))
        mouse.down()
        for p in points[1:]:
            mouse.move(*self.at(*p))
        if release:
            mouse.up()

    def tool(self, name):
        self.page.click(f"[data-tool={name}]")

    def do(self, name):
        self.page.click(f"[data-command={name}]")

    def pixels(self):
        """{(x, y): (r, g, b, a)} of what is not clear."""
        w, data = self.js("[c.picture.width, [...c.picture.data]]")
        return {((i // 4) % w, (i // 4) // w): tuple(data[i:i + 4]) for i in range(0, len(data), 4) if data[i + 3]}

    def touch(self, kind, *points):
        if not hasattr(self, "cdp"):
            self.cdp = self.page.context.new_cdp_session(self.page)
        self.cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [
            {"x": x, "y": y, "id": i} for i, (x, y) in enumerate(points)]})
        self.page.wait_for_timeout(40)                         # the browser hands moves over once a frame


BLACK = (0, 0, 0, 255)


def test_drawing_with_the_mouse_is_one_undo_step_per_stroke(paint):
    paint.open()
    paint.drag((2, 3), (9, 3))
    line = {(x, 3): BLACK for x in range(2, 10)}
    assert paint.pixels() == line and paint.page.evaluate("window.changes") == 1
    paint.page.click("[title='#ff0000']")
    paint.page.fill(".paintSize", "3")
    paint.page.press(".paintSize", "Tab")
    paint.drag((12, 12))
    red = {(x, y): (255, 0, 0, 255) for x in (11, 12, 13) for y in (11, 12, 13)}
    assert paint.pixels() == line | red
    paint.do("undo")
    assert paint.pixels() == line
    paint.page.keyboard.press("Control+z")
    assert paint.pixels() == {} and paint.page.is_disabled("[data-command=undo]")
    paint.page.keyboard.press("Control+y")
    paint.do("redo")
    assert paint.pixels() == line | red and paint.page.is_disabled("[data-command=redo]")


def test_a_shape_is_shown_while_it_is_pulled_out(paint):
    paint.open()
    paint.tool("rectangle")
    paint.drag((1, 1), (12, 12), (4, 3), release=False)
    ring = {(x, y) for x in range(1, 5) for y in range(1, 4)} - {(2, 2), (3, 2)}
    assert set(paint.pixels()) == ring, "only the last size, no trace of the larger one"
    paint.page.mouse.up()
    assert set(paint.pixels()) == ring and paint.page.evaluate("window.changes") == 1
    paint.page.check(".paintFilled")
    paint.tool("ellipse")
    paint.drag((6, 6), (14, 14))
    assert (10, 10) in paint.pixels()


def test_what_is_on_screen_is_the_picture(paint):
    paint.open()
    paint.page.click("[title='#0000ff']")
    paint.do("grid")
    paint.drag((5, 5), (8, 5))
    paint.page.mouse.move(5, 5)
    paint.page.wait_for_timeout(60)
    shown = paint.js("""arg.map(([x, y]) => { const r = c.canvas.getBoundingClientRect(); const k = c.canvas.width / r.width;
      return [...c.canvas.getContext('2d').getImageData((x - r.left) * k, (y - r.top) * k, 1, 1).data]; })""",
                     [paint.at(5, 5), paint.at(8, 5), paint.at(9, 5)])
    assert shown[:2] == [[0, 0, 255, 255]] * 2
    assert shown[2] in ([255, 255, 255, 255], [221, 221, 221, 255]), "clear pixels show the chequerboard"


def test_picking_a_colour_returns_to_the_pencil(paint):
    paint.open()
    paint.page.click("[title='#008000']")
    paint.drag((3, 3))
    paint.page.click("[title='#ffffff']")
    paint.page.keyboard.press("i")
    paint.page.locator(".paintView canvas").focus()
    paint.page.keyboard.press("i")
    paint.drag((9, 9))
    assert paint.js("c.color") == [255, 255, 255, 255], "an empty spot has no colour to take"
    paint.tool("color_picker")
    paint.drag((3, 3))
    assert paint.page.input_value(".paintColor") == "#008000"
    assert paint.page.get_attribute("[data-tool=pencil]", "aria-pressed") == "true"
    paint.drag((4, 3))
    assert paint.pixels() == {(3, 3): (0, 128, 0, 255), (4, 3): (0, 128, 0, 255)}


def test_selection_move_copy_paste_delete(paint):
    paint.open()
    paint.drag((1, 1), (3, 1))
    paint.tool("select")
    paint.drag((0, 0), (4, 2))
    paint.drag((2, 1), (7, 6))                                 # move it
    assert set(paint.pixels()) == {(6, 6), (7, 6), (8, 6)}
    paint.page.keyboard.press("Control+c")
    paint.page.keyboard.press("Control+v")
    assert paint.js("c.history.done.length") == 2, "pasting alone changes nothing yet"
    assert paint.page.is_enabled("[data-command=undo]")
    paint.drag((2, 1), (2, 11))                                # drag the pasted piece from the top left corner
    assert set(paint.pixels()) == {(6, 6), (7, 6), (8, 6), (1, 11), (2, 11), (3, 11)}
    paint.page.keyboard.press("Delete")
    assert set(paint.pixels()) == {(6, 6), (7, 6), (8, 6)}
    for _ in range(4):
        paint.do("undo")
    assert paint.pixels() == {}
    paint.do("redo")
    assert set(paint.pixels()) == {(1, 1), (2, 1), (3, 1)}


def test_a_pasted_piece_is_laid_down_when_the_tool_changes_or_the_editor_closes(paint):
    paint.open()
    paint.drag((5, 5))
    paint.page.keyboard.press("Control+a")
    paint.page.keyboard.press("Control+x")
    assert paint.pixels() == {}
    paint.page.keyboard.press("Control+v")
    paint.do("undo")                                           # takes back the paste, not the cut
    assert paint.pixels() == {} and paint.js("c.history.done.length") == 2
    paint.page.keyboard.press("Control+v")
    paint.tool("pencil")
    assert set(paint.pixels()) == {(5, 5)}
    paint.do("undo")
    paint.page.keyboard.press("Control+v")
    picture = paint.page.evaluate("() => { const p = window.paint.canvas.picture; window.paint.close(); return p.data.some((v) => v); }")
    assert picture and paint.page.locator(".paintEditor").count() == 0


def test_mirror_and_an_interrupted_stroke(paint):
    paint.open(8, 4)
    paint.drag((0, 0), (2, 0))
    paint.do("mirrorH")
    assert set(paint.pixels()) == {(5, 0), (6, 0), (7, 0)}
    paint.do("mirrorV")
    assert set(paint.pixels()) == {(5, 3), (6, 3), (7, 3)}
    before = paint.pixels()
    paint.drag((0, 0), (7, 3), release=False)
    assert paint.pixels() != before
    paint.page.keyboard.press("Escape")
    paint.page.mouse.up()
    assert paint.pixels() == before and paint.js("c.history.done.length") == 3


def test_zoom_keeps_the_pixel_under_the_pointer(paint):
    paint.open(200, 150)
    paint.js("c.zoomTo(6)")                                    # larger than the view both ways (a smaller one is centred)
    x, y = paint.at(120, 90)
    paint.page.mouse.move(x, y)
    start = paint.js("c.zoom")
    paint.page.keyboard.down("Control")
    for _ in range(4):
        paint.page.mouse.wheel(0, -100)
        paint.page.wait_for_timeout(40)
    paint.page.keyboard.up("Control")
    assert paint.js("c.zoom") > start
    now = paint.at(120, 90)
    assert abs(now[0] - x) <= paint.js("c.zoom") and abs(now[1] - y) <= paint.js("c.zoom")
    left = paint.js("c.element.scrollLeft")
    paint.page.mouse.move(x, y)
    paint.page.mouse.down(button="middle")
    paint.page.mouse.move(x - 50, y)
    paint.page.mouse.up(button="middle")
    assert paint.js("c.element.scrollLeft") == left + 50 and paint.pixels() == {}
    paint.drag((120, 90), (121, 90))                           # drawing still lands where the pointer is
    assert set(paint.pixels()) == {(120, 90), (121, 90)}


def test_one_finger_draws(paint):
    paint.open()
    paint.touch("touchStart", paint.at(2, 2))
    paint.touch("touchMove", paint.at(6, 2))
    paint.touch("touchEnd")
    assert set(paint.pixels()) == {(x, 2) for x in range(2, 7)}


def test_two_fingers_zoom_and_scroll_without_drawing(paint):
    paint.open(64, 64)
    a, b = paint.at(30, 30), paint.at(34, 30)
    start = paint.js("c.zoom")
    paint.touch("touchStart", a)                               # the first finger lands and moves a little...
    paint.touch("touchMove", (a[0] + 12, a[1]))
    assert paint.pixels() != {}
    paint.touch("touchStart", (a[0] + 12, a[1]), b)            # ...then the second one: it was not a stroke
    assert paint.pixels() == {}
    paint.touch("touchMove", (a[0] - 60, a[1]), (b[0] + 60, b[1]))
    assert paint.js("c.zoom") > start
    here = paint.js("[c.element.scrollLeft, c.element.scrollTop]")
    paint.touch("touchMove", (a[0] - 90, a[1] - 40), (b[0] + 30, b[1] - 40))
    assert paint.js("[c.element.scrollLeft, c.element.scrollTop]") != here
    paint.touch("touchEnd", (a[0] - 90, a[1] - 40))            # one finger lifted: the other must not start drawing
    paint.touch("touchMove", (a[0], a[1]))
    paint.touch("touchEnd")
    assert paint.pixels() == {} and paint.page.evaluate("window.changes") == 0
    paint.touch("touchStart", paint.at(32, 32))
    paint.touch("touchEnd")
    assert set(paint.pixels()) == {(32, 32)}, "and the next single finger draws again"


def test_drawing_with_the_keyboard_alone(paint):
    paint.open()
    paint.page.focus(".paintView canvas")
    key = paint.page.keyboard.press
    key("ArrowRight")                                          # the cursor appears in the middle
    assert paint.js("c.picture.data.some((v) => v)") is False
    key("Space")
    key("ArrowRight")
    key("Space")
    assert set(paint.pixels()) == {(8, 8), (9, 8)}
    key("r")
    key("ArrowDown")
    key("Space")
    key("ArrowDown")
    key("ArrowRight")
    key("Space")
    assert set(paint.pixels()) == {(8, 8), (9, 8), (9, 9), (10, 9), (9, 10), (10, 10)}
    assert paint.page.get_attribute("[data-tool=rectangle]", "aria-pressed") == "true"


def test_a_large_picture_stays_quick(paint):
    paint.open(2048, 2048)
    paint.drag((100, 100), (900, 700))
    assert paint.js("c.history.done.length") == 1
    took = paint.page.evaluate("""async () => { const c = window.paint.canvas; const t = performance.now();
      for (let i = 0; i < 10; i++) { c.zoomBy(i < 5 ? 1 : -1); await new Promise(requestAnimationFrame); } return (performance.now() - t) / 10; }""")
    assert took < 250, f"{took:.0f} ms a frame"
