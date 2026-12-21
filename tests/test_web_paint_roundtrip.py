"""P10 of docs/WEB_PAINT_EDITORS_PLAN.md: pictures drawn on the web go to the desktop and back.

A sprite (two frames, half-transparent pixels) and a tiled tileset background placed in a room are drawn in the
web editor; the real desktop IDE opens that project, saves it from its own editors (first untouched, then after
drawing more); the web editor opens the result. Same pixels and same metadata at every step, in Chromium and
Firefox."""
import json
import os
import sys
import zipfile
from pathlib import Path
from unittest.mock import patch

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_backgrounds import Backgrounds  # noqa: E402
from test_web_browsers import _launch  # noqa: E402
from test_web_object_editor import _open  # noqa: E402
from test_web_sprite_editor import _pixels  # noqa: E402
from test_web_tutorial_roundtrip import compare_projects  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

ASSETS = (("sprites", "spr_hero"), ("backgrounds", "bg_sky"), ("rooms", "room0"))
PICTURES = ("sprites/spr_hero.png", "backgrounds/bg_sky.png")
DRAWN = {PICTURES[0]: (200, 40, 10, 90), PICTURES[1]: (10, 220, 30, 128)}      # the pixel the desktop adds to each


def _image(data):
    """(size, every RGBA byte) of a PNG: what has to stay the same, whoever encodes the file."""
    import io
    from PIL import Image
    image = Image.open(io.BytesIO(data)).convert("RGBA")
    return image.size, image.tobytes()


def _bodies(files):
    """The three assets drawn on here, as a loader sees them: the entry in project.json and, over it, the
    asset's own side file (the desktop keeps a sprite's and a room's settings only there). `modified` is a
    time stamp."""
    assets = json.loads(files["project.json"])["assets"]
    out = {}
    for kind, name in ASSETS:
        body = {**assets[kind][name], **json.loads(files.get(f"{kind}/{name}.json", b"{}"))}
        out[f"{kind}.{name}"] = {k: v for k, v in body.items() if k not in ("modified", "_external_file")}
    return out


def _unchanged(before, after):
    """Every value `before` holds is still there in `after`; the desktop may add keys of its own."""
    lost = []
    for asset, body in _bodies(before).items():
        other = _bodies(after)[asset]
        lost += [f"{asset}.{k}: {v!r} -> {other.get(k, '<missing>')!r}" for k, v in body.items() if other.get(k) != v]
    assert lost == [], "\n".join(lost)


def _paint_with(page, colour, opacity):
    """A mixed colour, half-transparent: rounding anywhere would show (black or pure red would survive it)."""
    page.locator("input[type=color]").fill(colour)
    page.locator(".paintOpacity").fill(str(opacity))


def _draw_on_the_web(web):
    page = web.page
    web.new("spr_hero", "sprites")
    web.drag((2, 3), (12, 3))
    _paint_with(page, "#6b3fc1", 100)
    web.drag((2, 6), (12, 9))
    page.click("[data-frame=frameAdd]")
    page.wait_for_function("document.querySelectorAll('.frameThumb').length === 2")
    web.drag((20, 20), (25, 25))
    page.get_by_label("Origin X").fill("5")
    page.get_by_label("Origin X").press("Tab")
    page.check(".precise")
    page.get_by_label("Frames per second").fill("7")
    page.get_by_label("Frames per second").press("Tab")

    web.new("bg_sky")
    web.drag((10, 10), (40, 30))
    _paint_with(page, "#6b3fc1", 37)
    web.drag((50, 10), (50, 40))
    page.get_by_label("Tile horizontally").check()
    box = page.locator("[data-field=tile_width]")
    box.fill("32")
    box.press("Tab")
    page.get_by_label("Use as tileset").check()

    web.click_asset("rooms", "room0")
    page.get_by_label("Background:").select_option("bg_sky")
    page.wait_for_function("window.pygmWeb.project.assets().get('rooms', 'room0').backgrounds?.[0].visible")
    page.get_by_label("Tile vertically").check()


def _zip_bytes(web, name):
    web.saved()                                                    # downloads to tmp/out.zip
    out = web.tmp / name
    (web.tmp / "out.zip").rename(out)
    with zipfile.ZipFile(out) as z:
        return out, {n: z.read(n) for n in z.namelist()}


@pytest.fixture
def desktop(tmp_path, monkeypatch):
    """The real IDE window, kept away from the real home, settings and Documents."""
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from utils.config import Config
    QApplication.instance() or QApplication([])
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path / "home"))
    monkeypatch.setattr("core.ide._project_actions.documents_dir", lambda: tmp_path / "Documents")
    monkeypatch.setattr("utils.documents_dir", lambda: tmp_path / "Documents")
    with patch.object(Config, "save", return_value=True):
        Config.set("recent_projects", [])
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
        yield window
        from conftest import dispose_qt_widget
        for editor in window.open_editors.values():
            editor.is_modified = False                             # or closing asks whether to save, for ever
        window.project_manager.is_dirty_flag = False
        dispose_qt_widget(window)


def _save_in_desktop(ide, draw=None):
    """Open the three assets in the desktop's own editors, optionally draw, and save from each."""
    for kind, name in ASSETS:
        data = ide.project_manager.get_current_project_data()["assets"][kind][name]
        {"sprites": ide.open_sprite_editor, "backgrounds": ide.open_background_editor,
         "rooms": ide.open_room_editor}[kind](name, data)
        editor = ide.open_editors[ide._editor_key(kind, name)]
        if draw and kind in draw:
            draw[kind](editor)
        assert editor.save() is not False, f"the desktop did not save {name}"


def _files(folder):
    return compare_projects.read_files(folder)


@pytest.mark.parametrize("engine", ["chromium", "firefox"])
def test_drawings_survive_the_desktop_and_come_back(engine, site, tmp_path, desktop):  # noqa: F811
    from playwright.sync_api import sync_playwright
    from PySide6.QtGui import QColor
    with sync_playwright() as p:
        browser, why = _launch(p, engine)
        if browser is None:
            pytest.skip(f"{engine} cannot start here: {why}")
        try:
            page = browser.new_context(accept_downloads=True).new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            (tmp_path / "web").mkdir()
            web = Backgrounds(page, site, tmp_path / "web")
            _draw_on_the_web(web)
            web_zip, drawn = _zip_bytes(web, "drawn.zip")
            alphas = set(_image(drawn["backgrounds/bg_sky.png"])[1][3::4])
            assert alphas == {0, 37, 255}, "the drawing must hold half-transparent pixels to prove anything"
            assert _image(drawn["sprites/spr_hero.png"])[0] == (64, 32)

            # 1. the desktop opens and saves without drawing: nothing the web wrote may change
            folder = tmp_path / "desktop"
            with zipfile.ZipFile(web_zip) as z:
                z.extractall(folder)
            desktop.load_project(folder)
            assert Path(desktop.current_project_path) == folder
            _save_in_desktop(desktop)
            saved = _files(folder)
            _unchanged(drawn, saved)
            sprite = _bodies(saved)["sprites.spr_hero"]
            assert [sprite[k] for k in ("frames", "origin_x", "precise", "speed")] == [2, 5, True, 7]
            sky = _bodies(saved)["backgrounds.bg_sky"]
            assert [sky[k] for k in ("tile_horizontal", "tile_width", "use_as_tileset")] == [True, 32, True]
            for picture in PICTURES:
                assert _image(saved[picture]) == _image(drawn[picture]), picture
            others = [f for f in drawn if f.startswith(("sprites/", "backgrounds/")) and f.endswith(".png")
                      and f not in PICTURES]
            assert others and all(saved[f] == drawn[f] for f in others), "a picture nobody drew on was rewritten"

            # 2. draw more on the desktop
            def on_sprite(editor):
                editor.frame_timeline.set_current_index(1)
                frame = editor.frame_timeline.get_current_frame().copy()
                frame.setPixelColor(1, 30, QColor(*DRAWN[PICTURES[0]]))
                editor.frame_timeline.update_current_frame(frame)

            def on_background(editor):
                image = editor.canvas.get_image().copy()
                image.setPixelColor(600, 400, QColor(*DRAWN[PICTURES[1]]))
                editor._set_image(image)

            _save_in_desktop(desktop, {"sprites": on_sprite, "backgrounds": on_background})
            redrawn = _files(folder)
            _unchanged(drawn, redrawn)
            for picture in PICTURES:
                changed = (1 * 32 + 1, 30) if picture.startswith("sprites") else (600, 400)      # frame 2 is beside frame 1
                before, after = _pixels(drawn[picture])[1], _pixels(redrawn[picture])[1]
                assert after == {**before, changed: DRAWN[picture]}, f"{picture}: more or less than the one pixel changed"

            # 3. back on the web: the same pixels on screen, and saving changes nothing
            back = tmp_path / "back.zip"
            back.write_bytes(_zip_of(folder))
            _open(page, site, back)
            web.click_asset("backgrounds", "bg_sky")
            web.hook("bg_sky")
            assert web.pixels() == _pixels(redrawn["backgrounds/bg_sky.png"])[1]
            web.click_asset("sprites", "spr_hero")
            web.hook("spr_hero")
            page.locator(".frameThumb").nth(1).click()
            strip = _pixels(redrawn["sprites/spr_hero.png"])[1]
            assert web.pixels() == {(x - 32, y): c for (x, y), c in strip.items() if x >= 32}
            web.click_asset("rooms", "room0")
            assert page.get_by_label("Background:").input_value() == "bg_sky"
            assert page.get_by_label("Tile vertically").is_checked()
            assert page.inner_text("#dirty") == "", "looking changed the project"
            _zip_bytes(web, "again.zip")
            diffs = compare_projects.compare(folder, tmp_path / "web" / "again.zip", desktop=True)
            assert diffs == [], "\n".join(diffs)
            assert errors == [], errors
        finally:
            browser.close()
