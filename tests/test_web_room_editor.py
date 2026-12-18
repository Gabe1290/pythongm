"""W7: the room editor in the real page: place, move, erase, undo, resize -- and what reaches the saved project."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_object_editor import _open, _saved  # noqa: E402
from test_web_list_editor import browser_page  # noqa: F401,E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _room(page, name):
    page.locator("#assets section[data-kind=rooms] li", has_text=name).click()
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")


def _drag(page, start, end=None, button="left"):
    """Drag on the canvas in room coordinates."""
    canvas = page.locator(".roomCanvas")
    canvas.scroll_into_view_if_needed()
    box = canvas.bounding_box()
    page.mouse.move(box["x"] + start[0], box["y"] + start[1])
    page.mouse.down(button=button)
    if end:
        page.mouse.move(box["x"] + end[0], box["y"] + end[1], steps=8)
    page.mouse.up(button=button)


def _instances(page):
    return page.evaluate("window.pygmWeb.project.assets().get('rooms', window.pygmWeb.editor.name).instances"
                         ".map(i => [i.object_name, i.x, i.y])")


def test_opening_sample_rooms_changes_nothing(site, tmp_path, browser_page):
    page = browser_page
    for sample in ("maze_1", "plateforme_3", "views_1"):
        src = ROOT / "examples" / sample
        good = tmp_path / f"{sample}.zip"
        good.write_bytes(_zip_of(src))
        _open(page, site, good)
        for name in page.eval_on_selector_all("#assets section[data-kind=rooms] .name", "els => els.map(e => e.textContent)"):
            _room(page, name)
        assert page.inner_text("#dirty") == ""
        assert _saved(page, tmp_path) == {f.relative_to(src).as_posix(): f.read_bytes() for f in src.rglob("*") if f.is_file()}


def test_a_quick_stroke_leaves_no_holes(site, tmp_path, browser_page):
    """A fast hand jumps several squares between two pointer events; every square on the way is painted
    (lesson 3 has the student drag a whole row of walls)."""
    page = browser_page
    page.set_viewport_size({"width": 1200, "height": 1000})
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    _open(page, site, good)
    page.once("dialog", lambda d: d.accept("room_new"))
    page.click("#assets section[data-kind=rooms] h2 button")
    _room(page, "room_new")
    page.select_option(".palette", "obj_wall")
    canvas = page.locator(".roomCanvas")
    box = canvas.bounding_box()
    page.mouse.move(box["x"] + 5, box["y"] + 5)
    page.mouse.down()
    page.mouse.move(box["x"] + 300, box["y"] + 5, steps=2)          # ~150 px per pointer event
    page.mouse.up()
    assert [x for _, x, _ in _instances(page)] == list(range(0, 320, 32))


def test_a_finer_grid_paints_no_overlapping_instances(site, tmp_path, browser_page):
    """As on the desktop, a square whose corner is already covered is skipped: 32 px walls dragged on a 16 px
    grid land every 32 px (lesson 4 drags rows of 32 x 16 bricks on a 16 px grid)."""
    page = browser_page
    page.set_viewport_size({"width": 1200, "height": 1000})
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    _open(page, site, good)
    page.once("dialog", lambda d: d.accept("room_new"))
    page.click("#assets section[data-kind=rooms] h2 button")
    _room(page, "room_new")
    page.fill(".gridSize", "16")
    page.press(".gridSize", "Tab")
    page.select_option(".palette", "obj_wall")
    _drag(page, (5, 5), (300, 5))
    assert [x for _, x, _ in _instances(page)] == list(range(0, 300, 32))
    _drag(page, (5, 40), (5, 100))                                  # down a column: every 32 px too
    assert sorted({y for _, _, y in _instances(page)}) == [0, 32, 64, 96]


def test_paint_move_erase_undo_resize_and_save(site, tmp_path, browser_page):
    page = browser_page
    page.set_viewport_size({"width": 1200, "height": 1000})
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    _open(page, site, good)
    page.once("dialog", lambda d: d.accept("room_new"))
    page.click("#assets section[data-kind=rooms] h2 button")
    _room(page, "room_new")
    page.fill(".roomWidth", "320")
    page.press(".roomWidth", "Tab")
    page.fill(".roomHeight", "320")
    page.press(".roomHeight", "Tab")
    page.select_option(".palette", "obj_wall")

    _drag(page, (5, 5), (100, 5))                       # one stroke paints four cells
    assert _instances(page) == [["obj_wall", 0, 0], ["obj_wall", 32, 0], ["obj_wall", 64, 0], ["obj_wall", 96, 0]]
    _drag(page, (5, 5), (5, 165))                       # pressing on an instance moves it, snapped
    assert _instances(page)[0] == ["obj_wall", 0, 160]
    _drag(page, (40, 5), button="right")                # right button erases
    assert len(_instances(page)) == 3
    page.click("text=Undo")
    page.click("text=Undo")
    assert _instances(page)[0] == ["obj_wall", 0, 0] and len(_instances(page)) == 4
    page.click("text=Undo")                             # the whole stroke is one step
    assert _instances(page) == []
    page.click("text=Redo")
    assert len(_instances(page)) == 4

    saved = _saved(page, tmp_path)
    room = json.loads(saved["rooms/room_new.json"])
    assert (room["width"], room["height"], room["instance_count"]) == (320, 320, 4)
    assert room["instances"][1] == {"object_name": "obj_wall", "x": 32, "y": 0, "rotation": 0, "scale_x": 1, "scale_y": 1, "visible": True}
    summary = json.loads(saved["project.json"])["assets"]["rooms"]["room_new"]
    assert summary["instances"] == [] and summary["instance_count"] == 4
    page.click("#play")
    page.wait_for_selector("#game iframe")
