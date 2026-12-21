"""P4 of docs/WEB_PAINT_EDITORS_PLAN.md: drawing a sprite in the real page, and what ends up in the project."""
import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_object_editor import _open, _saved  # noqa: E402
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_paint_canvas import Paint  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

HOOK = "() => { window.paint = window.pygmWeb.editor.paint; }"


def _png(size, paint=None, **save):
    from PIL import Image
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    if paint:
        paint(image)
    if save.get("format") == "JPEG":
        image = image.convert("RGB")
    buf = io.BytesIO()
    image.save(buf, **{"format": "PNG", **save})
    return buf.getvalue()


def _pixels(data):
    from PIL import Image
    image = Image.open(io.BytesIO(data)).convert("RGBA")
    return image.size, {(x, y): image.getpixel((x, y)) for y in range(image.height) for x in range(image.width) if image.getpixel((x, y))[3]}


class Studio(Paint):
    """A page with a project open; Paint's helpers act on the sprite that is open."""

    def __init__(self, page, site, folder):  # noqa: F811
        super().__init__(page)
        page.set_viewport_size({"width": 1400, "height": 950})
        self.tmp = folder
        zip_path = folder / "maze_1.zip"
        zip_path.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
        _open(page, site, zip_path)

    def hook(self, name):
        self.page.wait_for_function(f"window.pygmWeb.editor?.name === {json.dumps(name)}")
        self.page.evaluate(HOOK)
        self.page.wait_for_timeout(80)

    def new(self, name):
        self.page.once("dialog", lambda d: d.accept(name))
        self.page.click("#assets section[data-kind=sprites] h2 button")
        self.page.get_by_role("menuitem", name="Draw a new sprite").click()
        self.hook(name)

    def open_sprite(self, name):
        self.page.locator("#assets section[data-kind=sprites] li").get_by_text(name, exact=True).click()
        self.hook(name)

    def bring(self, file_name, data):
        path = self.tmp / file_name
        path.write_bytes(data)
        self.page.evaluate("document.getElementById('status').textContent = ''")
        self.page.set_input_files("#importInput", str(path))
        self.page.wait_for_function("document.getElementById('status').textContent.startsWith('Imported')")

    def saved(self):
        return _saved(self.page, self.tmp)

    def body(self, name):
        return self.page.evaluate("(n) => window.pygmWeb.project.assets().get('sprites', n)", name)


@pytest.fixture
def studio(site, tmp_path, browser_page):  # noqa: F811
    return Studio(browser_page, site, tmp_path)


def test_a_new_sprite_is_the_desktops_blank_one_and_can_be_drawn(studio):
    studio.new("spr_hero")
    body = studio.body("spr_hero")
    want = {"name": "spr_hero", "asset_type": "sprite", "file_path": "sprites/spr_hero.png", "width": 32, "height": 32, "origin_x": 16,
            "origin_y": 16, "precise": False, "frames": 1, "frame_width": 32, "frame_height": 32, "animation_type": "single", "speed": 10,
            "imported": True}
    assert {k: v for k, v in body.items() if k not in ("created", "modified")} == want     # core/ide/_assets.py _new_blank_sprite_data
    studio.drag((3, 4), (9, 4))
    files = studio.saved()                                     # Save at once: no time for the delayed write
    assert _pixels(files["sprites/spr_hero.png"]) == ((32, 32), {(x, 4): (0, 0, 0, 255) for x in range(3, 10)})
    thumb, shown = _pixels(files["thumbnails/spr_hero_thumb.png"])
    assert thumb == (64, 64) and shown
    picture = studio.page.locator("#assets li[data-name=spr_hero] img")
    assert picture.evaluate("async (i) => { await i.decode(); return i.naturalWidth; }") == 64


def test_the_same_name_or_a_name_already_used_by_a_file_is_refused(studio):
    studio.new("spr_hero")
    for name in ("SPR_hero", "a/b"):
        studio.page.once("dialog", lambda d, n=name: d.accept(n))
        studio.page.click("#assets section[data-kind=sprites] h2 button")
        studio.page.get_by_role("menuitem", name="Draw a new sprite").click()
        studio.page.wait_for_function("document.getElementById('status').dataset.kind === 'error'")
        studio.page.evaluate("document.getElementById('status').dataset.kind = ''")
    names = studio.page.evaluate("window.pygmWeb.project.assets().names('sprites')")
    assert names.count("spr_hero") == 1 and "SPR_hero" not in names and "a/b" not in names


def test_settings_alone_leave_the_picture_file_untouched(studio):
    original = _png((40, 20), lambda i: i.putpixel((3, 3), (10, 200, 30, 7)))
    studio.bring("Ship.png", original)
    studio.open_sprite("Ship")
    page = studio.page
    page.select_option(".originPreset", label="Bottom right")
    assert (page.get_by_label("Origin X").input_value(), page.get_by_label("Origin Y").input_value()) == ("40", "20")
    page.get_by_label("Origin X").fill("7")
    page.get_by_label("Origin X").press("Tab")
    assert page.locator(".originPreset option:checked").inner_text() == "Custom"
    page.check(".precise")
    page.get_by_label("Frames per second").fill("5")
    page.get_by_label("Frames per second").press("Tab")
    page.click("#closeEditor")
    files = studio.saved()
    sprite = json.loads(files["sprites/Ship.json"])
    assert [sprite[k] for k in ("origin_x", "origin_y", "precise", "speed", "frames")] == [7, 20, True, 5, 1]
    assert files["sprites/Ship.png"] == original


def test_one_stroke_changes_only_its_own_pixels(studio):
    faint = {(x, y): (x * 6, y * 12, 200, 1 + x * y % 255) for x in range(40) for y in range(20)}

    def paint(image):
        for at, colour in faint.items():
            image.putpixel(at, colour)
    studio.bring("Mist.png", _png((40, 20), paint))
    studio.open_sprite("Mist")
    studio.drag((5, 5))
    assert _pixels(studio.saved()["sprites/Mist.png"]) == ((40, 20), faint | {(5, 5): (0, 0, 0, 255)})


@pytest.mark.parametrize("then", ["close", "switch", "rename", "language"])
def test_the_last_stroke_survives_whatever_comes_next(studio, then):
    page = studio.page
    studio.new("spr_hero")
    studio.drag((1, 1))
    name = "spr_hero"
    if then == "close":
        page.click("#closeEditor")
    elif then == "switch":
        page.evaluate("document.querySelector('#assets section[data-kind=rooms] li').click()")
    elif then == "rename":
        name = "spr_star"
        page.once("dialog", lambda d: d.accept(name))
        page.click("#paneRename")
        studio.hook(name)
    else:
        page.evaluate("() => { const l = document.getElementById('language'); l.value = 'fr'; l.dispatchEvent(new Event('change')); }")
        page.wait_for_function("document.documentElement.lang === 'fr' && window.pygmWeb.editor")
        studio.hook(name)
    if then in ("rename", "language"):
        assert studio.pixels() == {(1, 1): (0, 0, 0, 255)}, "the editor that opened again shows it"
    files = studio.saved()
    assert _pixels(files[f"sprites/{name}.png"])[1] == {(1, 1): (0, 0, 0, 255)}
    assert name == "spr_hero" or "sprites/spr_hero.png" not in files


def test_deleting_the_sprite_being_drawn_leaves_no_file_behind(studio):
    studio.new("spr_hero")
    studio.drag((1, 1))
    studio.page.once("dialog", lambda d: d.accept())
    studio.page.click("#paneDelete")
    studio.page.wait_for_timeout(700)
    assert not [f for f in studio.saved() if "spr_hero" in f]


def test_test_game_shows_the_stroke_and_uses_its_outline(studio):
    page = studio.page
    studio.new("spr_hero")
    page.evaluate("() => { window.pygmWeb.project.assets().get('objects', 'obj_person').sprite = 'spr_hero'; window.pygmWeb.project.assets().touch('objects', 'obj_person'); }")
    studio.drag((4, 6), (11, 6))
    page.click("#play")
    page.wait_for_function("window.pygmWeb.game")
    data = json.dumps(page.evaluate("window.pygmWeb.game.bundle"))
    assert "spr_hero" in data
    frame = page.frames[-1]
    frame.wait_for_function("typeof game !== 'undefined' && game.sprites && Object.keys(game.sprites).length > 0")
    look = frame.evaluate("""async () => { const s = game.sprites['spr_hero']; await new Promise((r) => setTimeout(r, 300));
      const c = document.createElement('canvas'); c.width = 32; c.height = 32; const g = c.getContext('2d'); g.drawImage(s.image || s.img || s, 0, 0);
      return [...g.getImageData(4, 6, 1, 1).data, ...g.getImageData(4, 7, 1, 1).data]; }""")
    assert look == [0, 0, 0, 255, 0, 0, 0, 0]


def test_a_jpeg_becomes_a_png_when_drawn_on_and_not_before(studio):
    photo = _png((30, 30), lambda i: i.paste((200, 60, 20, 255), (0, 0, 30, 30)), format="JPEG")
    studio.bring("photo.jpg", photo)
    studio.open_sprite("photo")
    files = studio.saved()
    assert files["sprites/photo.jpg"] == photo and "sprites/photo.png" not in files
    studio.page.evaluate("window.pygmWeb.project.setFile('sprites/photo.png', new Uint8Array([1, 2, 3]))")      # the name is taken
    studio.drag((2, 2))
    files = studio.saved()
    assert "sprites/photo.jpg" not in files and files["sprites/photo.png"] == b"\1\2\3"
    sprite = json.loads(files["sprites/photo.json"])
    size, pixels = _pixels(files[sprite["file_path"]])
    assert sprite["file_path"] == "sprites/photo_1.png" and size == (30, 30) and pixels[(2, 2)] == (0, 0, 0, 255)
    import hashlib
    assert sprite["file_hash"] == hashlib.sha256(files["sprites/photo_1.png"]).hexdigest()


def test_drawing_on_a_picture_two_sprites_share_leaves_the_other_alone(studio):
    original = _png((16, 16))
    studio.bring("one.png", original)
    studio.page.evaluate("""() => { const a = window.pygmWeb.project.assets(); const one = a.get('sprites', 'one');
      a.add('sprites', 'two', { ...structuredClone(one), name: 'two' }); }""")
    studio.open_sprite("two")
    studio.drag((2, 2))
    files = studio.saved()
    assert files["sprites/one.png"] == original and _pixels(files["sprites/two.png"])[1] == {(2, 2): (0, 0, 0, 255)}


def _resize(studio, width, height, scale=True, anchor=None):
    page = studio.page
    page.click("[data-command=resize]")
    page.get_by_label("Width:").fill(str(width))
    page.get_by_label("Height:").fill(str(height))
    if not scale:
        page.check(".resizeDialog input[value=canvas]")
        page.check(f".anchors input[value='{anchor}']")
    page.click(".resizeDialog button[value=ok]")
    page.wait_for_selector(".resizeDialog", state="detached")


def test_resize_undo_and_cancel(studio):
    page = studio.page
    studio.new("spr_hero")
    studio.drag((0, 0))
    page.click("[data-command=resize]")
    assert page.is_visible(".resizeDialog") and page.is_hidden(".anchors")
    page.keyboard.press("Escape")
    page.wait_for_selector(".resizeDialog", state="detached")
    _resize(studio, 40, 48, scale=False, anchor=8)             # the picture stays bottom right
    assert studio.pixels() == {(8, 16): (0, 0, 0, 255)}
    now = studio.body("spr_hero")
    assert [now[k] for k in ("width", "height", "frame_width", "frame_height", "origin_x", "origin_y")] == [40, 48, 40, 48, 16, 16]
    studio.do("undo")
    assert studio.pixels() == {(0, 0): (0, 0, 0, 255)} and studio.body("spr_hero")["frame_width"] == 32
    studio.do("redo")
    assert studio.body("spr_hero")["frame_height"] == 48
    files = studio.saved()
    assert _pixels(files["sprites/spr_hero.png"]) == ((40, 48), {(8, 16): (0, 0, 0, 255)})


def test_resizing_an_animation_resizes_each_frame(studio):
    def paint(image):                                          # a 2 x 2 grid sheet, one dot per frame
        for i, at in enumerate([(1, 1), (9, 1), (1, 9), (9, 9)]):
            image.putpixel(at, (50 * i + 50, 0, 0, 255))
    studio.bring("Walk.png", _png((16, 16), paint))
    studio.page.evaluate("""() => Object.assign(window.pygmWeb.project.assets().get('sprites', 'Walk'),
      { frames: 4, frame_width: 8, frame_height: 8, animation_type: 'grid' })""")
    studio.open_sprite("Walk")
    _resize(studio, 10, 8, scale=False, anchor=0)
    files = studio.saved()
    sprite = json.loads(files["sprites/Walk.json"])
    assert [sprite[k] for k in ("width", "height", "frame_width", "frame_height", "frames", "animation_type")] == [40, 8, 10, 8, 4, "strip_h"]
    assert _pixels(files["sprites/Walk.png"]) == ((40, 8), {(1 + 10 * i, 1): (50 * i + 50, 0, 0, 255) for i in range(4)})
    studio.do("undo")
    assert studio.body("Walk")["animation_type"] == "grid" and studio.js("[c.picture.width, c.picture.height]") == [8, 8]
    assert _pixels(studio.saved()["sprites/Walk.png"]) == _pixels(_png((16, 16), paint)), "the sheet is back as it was"


def test_frames_are_cut_like_the_desktop(studio):
    """web/src/sprite_sheet.js against SpriteEditor.load_data, over layouts and sizes that do and do not fit."""
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])          # noqa: F841
    from PIL import Image
    from editors.sprite_editor import SpriteEditor
    cases = [dict(animation_type=kind, frames=n, frame_width=fw, frame_height=fh) for kind in ("single", "strip_h", "strip_v", "grid", "strip")
             for n in (1, 3, 6) for fw, fh in ((8, 8), (24, 8), (8, 16), (40, 40))]
    studio.new("spr_x")
    got = studio.page.evaluate("""async (cases) => { const { frameRects } = await import('/src/sprite_sheet.js');
      return cases.map((c) => frameRects(c, 24, 16).map((r) => [r.x, r.y, r.w, r.h])); }""", cases)
    folder = studio.tmp / "desk"
    (folder / "sprites").mkdir(parents=True)
    image = Image.new("RGBA", (24, 16))
    image.putdata([(x * 10, y * 15, 0, 255) for y in range(16) for x in range(24)])
    image.save(folder / "sprites" / "s.png")
    editor = SpriteEditor(str(folder))
    try:
        for case, rects in zip(cases, got):
            editor.load_data({"file_path": "sprites/s.png", **case})
            want = []
            for frame in editor.frame_timeline.get_frames():
                corner = frame.pixelColor(0, 0)
                want.append([corner.red() // 10, corner.green() // 15, frame.width(), frame.height()])
            assert rects == want, case
    finally:
        from conftest import dispose_qt_widget
        dispose_qt_widget(editor)


def test_a_pasted_piece_is_saved_without_clicking_it_down(studio):
    studio.new("spr_hero")
    studio.drag((5, 5))
    studio.page.keyboard.press("Control+a")
    studio.page.keyboard.press("Control+x")
    studio.page.keyboard.press("Control+v")
    assert _pixels(studio.saved()["sprites/spr_hero.png"])[1] == {(5, 5): (0, 0, 0, 255)}


def test_a_stroke_still_being_drawn_never_reaches_the_file(studio):
    studio.new("spr_hero")
    studio.drag((1, 1))
    studio.drag((10, 10), (20, 10), release=False)
    studio.page.wait_for_timeout(700)                          # the delayed write happens now
    studio.page.keyboard.press("Escape")
    studio.page.mouse.up()
    studio.page.wait_for_timeout(100)
    data = studio.page.evaluate("[...window.pygmWeb.project.files.get('sprites/spr_hero.png')]")
    assert _pixels(bytes(data))[1] == {(1, 1): (0, 0, 0, 255)}


def test_a_picture_too_large_to_draw_on_still_has_its_settings(studio):
    studio.bring("Sky.png", _png((2049, 10)))
    studio.page.locator("#assets li[data-name=Sky]").click()
    studio.page.wait_for_selector(".spriteCanvas")
    assert "2048" in studio.page.inner_text(".spriteEditor") and studio.page.locator(".paintEditor").count() == 0
    studio.page.select_option(".originPreset", label="Top left")
    assert studio.body("Sky")["origin_x"] == 0


def test_the_draft_kept_in_the_browser_has_the_last_stroke(studio):
    studio.new("spr_hero")
    studio.drag((1, 1))
    data = studio.page.evaluate("""async () => { await window.pygmWeb.autosaver.flush();
      return [...(await window.pygmWeb.store.load()).files.get('sprites/spr_hero.png')]; }""")
    assert _pixels(bytes(data))[1] == {(1, 1): (0, 0, 0, 255)}
