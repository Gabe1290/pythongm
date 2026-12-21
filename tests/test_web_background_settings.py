"""P7 of docs/WEB_PAINT_EDITORS_PLAN.md: a background's tiling and tilesheet settings, and the 3 x 3 view."""
import json
import os
import random
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_backgrounds import Backgrounds, desk  # noqa: F401,E402  (desk is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_sprite_editor import _png  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

FIELDS = ["tile_width", "tile_height", "h_sep", "v_sep", "h_offset", "v_offset"]


def _open(desk, name, data):  # noqa: F811
    desk.bring(f"{name}.png", data)
    desk.click_asset("backgrounds", name)
    desk.page.wait_for_function(f"window.pygmWeb.editor?.name === '{name}'")


def _type(page, field, value):
    box = page.locator(f"[data-field={field}]")
    box.fill(str(value))
    box.press("Tab")


def _shown(page):
    return [int(page.input_value(f"[data-field={f}]")) for f in FIELDS]


def _body(desk, name, files=None):  # noqa: F811
    return json.loads((files or desk.saved())["project.json"])["assets"]["backgrounds"][name]


def _desktop_editor(data=None):
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from editors.background_editor.background_editor_main import BackgroundEditor
    editor = BackgroundEditor()
    editor.asset_name = "tiles"
    if data is not None:
        editor.load_data(data)
    return editor


@pytest.fixture
def dispose():
    from conftest import dispose_qt_widget
    made = []
    yield made.append
    for widget in made:
        widget.is_modified = False                  # or closing it asks whether to save, and waits for ever
        dispose_qt_widget(widget)


def test_settings_are_saved_as_the_desktop_saves_them_and_leave_the_picture_alone(desk, dispose):  # noqa: F811
    data = _png((64, 48), lambda i: i.putpixel((3, 3), (10, 200, 30, 7)))
    _open(desk, "tiles", data)
    page = desk.page
    start = _body(desk, "tiles")
    assert _shown(page) == [16, 16, 0, 0, 0, 0] and not set(FIELDS) & set(start)

    page.get_by_label("Tile horizontally").check()
    files = desk.saved()
    body = _body(desk, "tiles", files)
    assert (body["tile_horizontal"], body["tile_vertical"]) == (True, False)
    assert not set(FIELDS) & set(body), "the grid is not written until it is changed"
    _type(page, "tile_width", 32)
    _type(page, "h_sep", 1)
    page.get_by_label("Use as tileset").check()
    page.click("#closeEditor")
    files = desk.saved()
    body = _body(desk, "tiles", files)
    assert files["backgrounds/tiles.png"] == data

    editor = _desktop_editor(start)
    dispose(editor)
    editor.tile_h_check.setChecked(True)
    editor.tile_w_spin.setValue(32)
    editor.h_sep_spin.setValue(1)
    editor.use_as_tileset_check.setChecked(True)
    want = editor.get_data()
    keys = FIELDS + ["tile_horizontal", "tile_vertical", "use_as_tileset"]
    assert {k: body[k] for k in keys} == {k: want[k] for k in keys}
    assert set(body) == set(start) | set(keys)

    desk.click_asset("backgrounds", "tiles")
    page.wait_for_function("window.pygmWeb.editor?.name === 'tiles'")
    assert _shown(page) == [32, 16, 1, 0, 0, 0]
    assert page.get_by_label("Use as tileset").is_checked() and page.get_by_label("Tile horizontally").is_checked()


def test_numbers_stay_inside_the_desktops_limits(desk, dispose):  # noqa: F811
    _open(desk, "tiles", _png((64, 48)))
    editor = _desktop_editor()
    dispose(editor)
    limits = [(s.minimum(), s.maximum()) for s in editor._tileset_spins()]
    for typed, want in ((99999, [hi for _, hi in limits]), (-5, [lo for lo, _ in limits])):
        for field in FIELDS:
            _type(desk.page, field, typed)
        assert _shown(desk.page) == want
        body = _body(desk, "tiles")
        assert [body[f] for f in FIELDS] == want


def test_the_grid_marks_the_same_tiles_as_the_desktop(desk, dispose):  # noqa: F811
    from PySide6.QtGui import QImage
    editor = _desktop_editor()
    dispose(editor)
    rng = random.Random(7)
    cases = [[rng.randint(20, 300), rng.randint(20, 300), rng.randint(1, 60), rng.randint(1, 60), rng.randint(0, 6), rng.randint(0, 6),
              rng.randint(0, 90), rng.randint(0, 90)] for _ in range(60)]
    got = desk.page.evaluate("""async (cases) => { const { tileEdges } = await import('./src/tile_sheet.js');
      return cases.map(([w, h, tw, th, hs, vs, hx, vy]) => [tileEdges(w, tw, hs, hx), tileEdges(h, th, vs, vy)]); }""", cases)
    for (w, h, *grid), (across, down) in zip(cases, got):
        editor.canvas._image = QImage(w, h, QImage.Format_ARGB32)
        editor.canvas.set_tile_grid_overlay(*grid)
        assert [(c.x(), c.y()) for c in editor.canvas.tile_grid_cells()] == [(x, y) for x in across for y in down], (w, h, grid)
    # only what can be seen, but all of that
    part = desk.page.evaluate("async () => { const { tileEdges } = await import('./src/tile_sheet.js'); return [tileEdges(1000, 10, 2, 5, 100, 130), tileEdges(20, 8, 0, 4, -50, 9)]; }")
    assert part == [[89, 101, 113, 125], [4]]


SCREEN = """([x, y]) => { const c = window.paint.canvas; const v = c.element; const p = c.picture; const z = c.zoom; const d = c.canvas.width / v.clientWidth;
  const o = (size, view, scroll) => size * z + 40 <= view ? Math.floor((view - size * z) / 2) : 20 - Math.round(scroll);
  const at = [o(p.width, v.clientWidth, v.scrollLeft) + x * z, o(p.height, v.clientHeight, v.scrollTop) + y * z];
  return [...c.canvas.getContext('2d').getImageData(at[0] * d, at[1] * d, 1, 1).data]; }"""


def test_the_grid_is_drawn_over_the_picture_only_while_it_is_a_tileset(desk):  # noqa: F811
    _open(desk, "tiles", _png((40, 40), lambda i: i.paste((0, 0, 255, 255), (0, 0, 40, 40))))
    page = desk.page
    page.evaluate("() => { window.paint = window.pygmWeb.editor.paint; window.paint.canvas.grid = false; }")

    def colours(*points):
        page.wait_for_timeout(120)
        return [page.evaluate(SCREEN, p)[:3] for p in points]
    corner, inside, gap = [10, 5], [15, 9], [22.5, 9]                   # offset 10, tiles of 12, a gap of 2
    for field, value in zip(FIELDS, (12, 12, 2, 2, 10, 5)):
        _type(page, field, value)
    assert colours(corner, inside, gap) == [[0, 0, 255]] * 3
    page.get_by_label("Use as tileset").check()
    marked, plain, between = colours(corner, inside, gap)
    assert marked[0] > 150 and marked[1] > 150 and plain == between == [0, 0, 255]
    page.get_by_label("Use as tileset").uncheck()
    assert colours(corner) == [[0, 0, 255]]
    assert desk.saved()["backgrounds/tiles.png"] and page.evaluate("window.paint.canvas.canUndo") is False


def test_the_repeated_view_shows_nine_copies_edge_to_edge(desk):  # noqa: F811
    colours = {(0, 0): (255, 0, 0, 255), (1, 0): (0, 255, 0, 255), (0, 1): (0, 0, 255, 255), (1, 1): (255, 255, 0, 255)}
    _open(desk, "tiles", _png((2, 2), lambda i: [i.putpixel(at, c) for at, c in colours.items()]))
    page = desk.page
    page.get_by_role("button", name="Repeated 3 x 3").click()
    w, h, data = page.evaluate("() => { const c = document.querySelector('.repeatDialog canvas'); return [c.width, c.height, [...c.getContext('2d').getImageData(0, 0, c.width, c.height).data]]; }")
    assert w == h and w % 6 == 0
    side = w // 6
    for y in range(h):
        for x in range(w):
            i = (y * w + x) * 4
            assert tuple(data[i:i + 4]) == colours[(x // side % 2, y // side % 2)]
    page.keyboard.press("Escape")
    page.locator(".repeatDialog").wait_for(state="detached")
    assert page.evaluate("window.pygmWeb.editor.name") == "tiles"


def test_a_large_picture_fits_the_window_without_seams_of_its_own(desk):  # noqa: F811
    """3001 x 2003 cannot be drawn on, but its settings, grid and repeated view work. A plain colour must stay plain."""
    _open(desk, "tiles", _png((3001, 2003), lambda i: i.paste((40, 90, 200, 255), (0, 0, 3001, 2003))))
    page = desk.page
    page.get_by_role("button", name="Repeated 3 x 3").click()
    found = page.evaluate("""() => { const c = document.querySelector('.repeatDialog canvas'); const d = new Uint32Array(c.getContext('2d').getImageData(0, 0, c.width, c.height).data.buffer);
      const r = document.querySelector('.repeatDialog').getBoundingClientRect(); return [new Set(d).size, r.width <= innerWidth && r.height <= innerHeight && c.width > 600]; }""")
    assert found == [1, True]
    page.get_by_role("dialog").get_by_role("button", name="Close").click()
    page.get_by_label("Use as tileset").check()
    _type(page, "tile_width", 500)
    _type(page, "tile_height", 500)
    body = _body(desk, "tiles")
    assert body["use_as_tileset"] is True and body["tile_width"] == 500
    shown = page.evaluate("() => { const c = document.querySelector('.spriteCanvas'); return new Set(new Uint32Array(c.getContext('2d').getImageData(0, 0, c.width, c.height).data.buffer)).size; }")
    assert shown > 1, "the grid is drawn on the small picture too"
