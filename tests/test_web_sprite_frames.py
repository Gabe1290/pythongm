"""P5 of docs/WEB_PAINT_EDITORS_PLAN.md: an animation's frames in the web sprite editor."""
import json
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_sprite_editor import _pixels, _png, _resize, studio  # noqa: F401,E402  (studio is a fixture)

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

BLACK = (0, 0, 0, 255)


def _do(studio, name):  # noqa: F811
    studio.page.click(f"[data-frame={name}]")


def _strip(studio):  # noqa: F811
    """(the frame shown, how many there are) as the page says it."""
    text = studio.page.inner_text(".frameCount")
    assert studio.page.locator(".frameThumb").count() == int(text.split("/")[1])
    assert studio.page.locator(".frameThumb[aria-pressed=true]").inner_text() == text.split("/")[0].strip()
    return tuple(int(v) for v in text.split("/"))


def _thumb(studio, i):  # noqa: F811
    """Whether anything is drawn on a frame's small picture."""
    return studio.page.locator(".frameThumb canvas").nth(i).evaluate(
        "(c) => c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some((v) => v)")


def _strip_png(n=4, side=8):
    """n frames side by side, a dot at (i, i) of frame i."""
    return _png((n * side, side), lambda image: [image.putpixel((i * side + i, i), (50 * i + 50, 0, 0, 255)) for i in range(n)])


def _import_strip(studio, n=4, cut=True):  # noqa: F811
    data = _strip_png(n)
    studio.bring("Walk.png", data)
    studio.open_sprite("Walk")
    if cut:
        _cut(studio, n)
    return data


def _cut(studio, n):  # noqa: F811
    box = studio.page.get_by_label("Frames (side by side)")
    box.fill(str(n))
    box.press("Tab")


def test_add_duplicate_move_delete_and_what_is_saved(studio):  # noqa: F811
    studio.new("spr_hero")
    assert _strip(studio) == (1, 1) and studio.page.is_disabled("[data-frame=frameDelete]")
    studio.drag((1, 1))
    _do(studio, "frameAdd")
    assert _strip(studio) == (2, 2) and studio.pixels() == {}
    studio.drag((2, 2))
    _do(studio, "frameDuplicate")
    studio.drag((3, 3))                                        # the copy is its own picture
    assert _strip(studio) == (3, 3)
    assert [_thumb(studio, i) for i in range(3)] == [True] * 3
    _do(studio, "frameLeft")
    _do(studio, "frameLeft")
    assert _strip(studio) == (1, 3) and studio.page.is_disabled("[data-frame=frameLeft]")
    files = studio.saved()
    assert _pixels(files["sprites/spr_hero.png"]) == ((96, 32), {(2, 2): BLACK, (3, 3): BLACK, (33, 1): BLACK, (66, 2): BLACK})
    sprite = json.loads(files["sprites/spr_hero.json"])
    want = {"width": 96, "height": 32, "frame_width": 32, "frame_height": 32, "frames": 3, "animation_type": "strip_h", "origin_x": 16, "origin_y": 16}
    assert {k: sprite[k] for k in want} == want                # adding a frame does not move the origin
    _do(studio, "frameDelete")
    assert _strip(studio) == (1, 2) and studio.pixels() == {(1, 1): BLACK}
    _do(studio, "frameDelete")
    files = studio.saved()
    assert _pixels(files["sprites/spr_hero.png"]) == ((32, 32), {(2, 2): BLACK})
    assert json.loads(files["sprites/spr_hero.json"])["animation_type"] == "single"


def test_undo_goes_back_through_frames_and_strokes(studio):  # noqa: F811
    studio.new("spr_hero")
    seen = []

    def note():
        frames = studio.page.evaluate("""async () => { await window.pygmWeb.project.settled();
          return [...window.pygmWeb.project.files.get('sprites/spr_hero.png')]; }""")
        seen.append((_strip(studio), studio.pixels(), _pixels(bytes(frames)), studio.body("spr_hero")["frames"]))
    note()
    for act in (lambda: studio.drag((1, 1)), lambda: _do(studio, "frameDuplicate"), lambda: studio.drag((5, 5)), lambda: _do(studio, "frameLeft"),
                lambda: _do(studio, "frameAdd"), lambda: studio.do("mirrorH"), lambda: studio.drag((9, 9)), lambda: _do(studio, "frameDelete")):
        act()
        note()
    seen = [s for i, s in enumerate(seen) if i == 0 or s != seen[i - 1]]      # mirroring an empty frame is no step
    forward = list(seen)
    studio.page.click(".frameThumb >> nth=0")                  # undo works from whichever frame is shown
    seen.clear()
    for _ in forward[1:]:
        studio.do("undo")
        note()
    assert [s[2:] for s in seen] == [s[2:] for s in forward[-2::-1]]
    assert studio.page.is_disabled("[data-command=undo]")
    seen.clear()
    for _ in forward[1:]:
        studio.do("redo")
        note()
    assert [s[2:] for s in seen] == [s[2:] for s in forward[1:]]


def test_undoing_a_stroke_shows_the_frame_it_was_on(studio):  # noqa: F811
    _import_strip(studio)
    studio.page.click(".frameThumb >> nth=2")
    studio.drag((7, 0))
    studio.page.click(".frameThumb >> nth=0")
    studio.do("undo")
    assert _strip(studio) == (3, 4) and studio.pixels() == {(2, 2): (150, 0, 0, 255)}


def test_cutting_and_looking_leave_the_file_untouched_and_a_stroke_changes_one_frame(studio):  # noqa: F811
    data = _import_strip(studio)
    assert _strip(studio) == (1, 4)
    for i in range(4):
        studio.page.click(f".frameThumb >> nth={i}")
        assert studio.pixels() == {(i, i): (50 * i + 50, 0, 0, 255)}
    _cut(studio, 3)                                            # 32 / 3 does not fit; the file keeps every pixel
    _cut(studio, 4)
    studio.do("undo")
    studio.do("undo")
    assert studio.body("Walk")["frame_width"] == 8 and _strip(studio)[1] == 4
    files = studio.saved()
    assert files["sprites/Walk.png"] == data
    studio.page.click(".frameThumb >> nth=1")
    studio.drag((7, 7))
    assert _pixels(studio.saved()["sprites/Walk.png"]) == ((32, 8), _pixels(data)[1] | {(15, 7): BLACK})


@pytest.mark.parametrize("kind,size,at", [("grid", (16, 16), lambda i: (i % 2 * 8, i // 2 * 8)), ("strip_v", (8, 32), lambda i: (0, i * 8)),
                                          ("strip", (32, 8), lambda i: (i * 8, 0))])
def test_other_sheet_layouts_open_and_are_saved_side_by_side(studio, kind, size, at):  # noqa: F811
    def paint(image):
        for i in range(4):
            x, y = at(i)
            image.putpixel((x + i, y), (50 * i + 50, 0, 0, 255))
    data = _png(size, paint)
    studio.bring("Walk.png", data)
    studio.page.evaluate("""(kind) => Object.assign(window.pygmWeb.project.assets().get('sprites', 'Walk'),
      { frames: 4, frame_width: 8, frame_height: 8, animation_type: kind })""", kind)
    studio.open_sprite("Walk")
    assert _strip(studio) == (1, 4)
    assert studio.saved()["sprites/Walk.png"] == data and studio.body("Walk")["animation_type"] == kind
    _do(studio, "frameRight")
    files = studio.saved()
    dots = {(1, 0): 100, (8, 0): 50, (18, 0): 150, (27, 0): 200}
    assert _pixels(files["sprites/Walk.png"]) == ((32, 8), {p: (c, 0, 0, 255) for p, c in dots.items()})
    assert studio.body("Walk")["animation_type"] == "strip_h"
    studio.do("undo")                                          # the sheet and what is said about it, together
    files = studio.saved()
    assert _pixels(files["sprites/Walk.png"]) == _pixels(data) and studio.body("Walk")["animation_type"] == kind


def test_playing_shows_every_frame_and_stops_when_drawing(studio):  # noqa: F811
    _import_strip(studio)
    page = studio.page
    speed = page.get_by_label("Frames per second")
    speed.fill("20")
    speed.press("Tab")
    _do(studio, "framePlay")
    assert page.get_attribute("[data-frame=framePlay]", "aria-label") == "Stop"
    seen = page.evaluate("""async () => { const seen = new Set(); const end = performance.now() + 700;
      while (performance.now() < end) { seen.add(document.querySelector('.frameCount').textContent); await new Promise((r) => setTimeout(r, 10)); }
      return [...seen].sort(); }""")
    assert seen == ["1 / 4", "2 / 4", "3 / 4", "4 / 4"]
    studio.drag((6, 0))
    assert page.get_attribute("[data-frame=framePlay]", "aria-label") == "Play"
    shown = _strip(studio)
    page.wait_for_timeout(200)
    assert _strip(studio) == shown and studio.pixels()[(6, 0)] == BLACK
    _do(studio, "framePlay")
    page.click("#closeEditor")
    page.wait_for_timeout(150)                                 # no timer left behind: the page fixture reports errors
    assert page.locator(".paintEditor").count() == 0


def test_the_previous_frame_shows_faintly_and_is_never_drawn(studio):  # noqa: F811
    studio.new("spr_hero")
    studio.drag((5, 5))
    _do(studio, "frameAdd")
    studio.do("grid")

    def look():
        studio.page.mouse.move(5, 5)
        studio.page.wait_for_timeout(80)
        return studio.js("""(() => { const [x, y] = arg; const r = c.canvas.getBoundingClientRect(); const k = c.canvas.width / r.width;
          return [...c.canvas.getContext('2d').getImageData((x - r.left) * k, (y - r.top) * k, 1, 1).data]; })()""", studio.at(5, 5))
    before = look()
    _do(studio, "framePrevious")
    assert look()[0] < before[0] - 40 and studio.pixels() == {}
    _do(studio, "framePrevious")
    assert look() == before
    _do(studio, "framePrevious")
    assert _pixels(studio.saved()["sprites/spr_hero.png"]) == ((64, 32), {(5, 5): BLACK})


def test_a_strip_too_wide_is_refused_before_the_frame_is_added(studio):  # noqa: F811
    studio.bring("Wide.png", _png((4000, 4)))
    studio.page.locator("#assets li[data-name=Wide]").click()
    studio.page.wait_for_selector(".spriteCanvas")             # one frame of 4000 is too large to draw on
    _cut(studio, 4)
    studio.page.wait_for_selector(".paintEditor")              # four of 1000 are not
    studio.hook("Wide")
    assert studio.page.is_disabled("[data-frame=frameAdd]") and studio.page.is_disabled("[data-frame=frameDuplicate]")
    assert "4096" in studio.page.inner_text(".spriteEditor")
    _do(studio, "frameDelete")
    assert studio.page.is_enabled("[data-frame=frameAdd]")


def test_resizing_one_frame_resizes_them_all(studio):  # noqa: F811
    _import_strip(studio)
    studio.page.click(".frameThumb >> nth=2")
    _resize(studio, 10, 8, scale=False, anchor=0)
    assert _strip(studio) == (3, 4)
    size, dots = _pixels(studio.saved()["sprites/Walk.png"])
    assert size == (40, 8) and set(dots) == {(i * 10 + i, i) for i in range(4)}


def test_a_pasted_piece_lands_on_the_frame_it_was_pasted_on(studio):  # noqa: F811
    studio.new("spr_hero")
    studio.drag((5, 5))
    studio.page.keyboard.press("Control+a")
    studio.page.keyboard.press("Control+c")
    _do(studio, "frameAdd")
    studio.do("paste")
    studio.page.click(".frameThumb >> nth=0")
    assert studio.pixels() == {(5, 5): BLACK} and _thumb(studio, 1)
    assert _pixels(studio.saved()["sprites/spr_hero.png"])[1] == {(5, 5): BLACK, (37, 5): BLACK}


def test_frames_with_the_keyboard(studio):  # noqa: F811
    _import_strip(studio)
    studio.page.focus(".frameThumb[aria-pressed=true]")
    studio.page.keyboard.press("ArrowRight")
    studio.page.keyboard.press("ArrowRight")
    studio.page.keyboard.press("ArrowLeft")
    assert _strip(studio) == (2, 4)
    assert studio.page.evaluate("document.activeElement.getAttribute('aria-label')") == "Frame 2"


def test_random_frame_changes_give_the_desktops_strip(studio):  # noqa: F811
    """The same add / duplicate / delete / select as FrameTimeline, compared pixel by pixel after each."""
    from PySide6.QtGui import QImage
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])          # noqa: F841
    from conftest import dispose_qt_widget
    from editors.sprite_editor.sprite_frames import FrameTimeline
    data = _import_strip(studio, 3)
    sheet = QImage.fromData(data).convertToFormat(QImage.Format_ARGB32)
    timeline = FrameTimeline()
    try:
        timeline.set_frames([sheet.copy(i * 8, 0, 8, 8) for i in range(3)])
        rng = random.Random(5)
        for step in range(25):
            act = rng.choice(["add_frame", "duplicate_frame", "delete_frame", "select"])
            if act == "select":
                i = rng.randrange(timeline.get_frame_count())
                timeline.set_current_index(i)
                studio.page.click(f".frameThumb >> nth={i}")
            elif act != "delete_frame" or timeline.get_frame_count() > 1:
                getattr(timeline, act)()
                _do(studio, {"add_frame": "frameAdd", "duplicate_frame": "frameDuplicate", "delete_frame": "frameDelete"}[act])
            assert _strip(studio) == (timeline.get_current_index() + 1, timeline.get_frame_count()), (step, act)
        strip = timeline.composite_strip()
        want = {(x, y): strip.pixelColor(x, y).getRgb() for y in range(strip.height()) for x in range(strip.width()) if strip.pixelColor(x, y).alpha()}
        assert _pixels(studio.saved()["sprites/Walk.png"]) == ((strip.width(), strip.height()), want)
    finally:
        dispose_qt_widget(timeline)
