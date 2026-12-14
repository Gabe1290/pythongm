"""W8: importing pictures and sounds in the real page -- same asset as the desktop's import, usable in a game."""
import json
import struct
import sys
import wave
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_object_editor import _open, _saved  # noqa: E402
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_room_editor import _drag, _room  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _inputs(tmp_path):
    from PIL import Image
    strip = tmp_path / "Walker.png"
    image = Image.new("RGBA", (96, 32), (0, 0, 0, 0))
    image.paste((255, 0, 255, 255), (0, 0, 96, 32))
    image.save(strip)
    sound = tmp_path / "boing.wav"
    with wave.open(str(sound), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(struct.pack("<h", 0) * 800)
    return strip, sound


def _project(page, site, tmp_path):
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(ROOT / "samples" / "maze_1"))
    _open(page, site, good)


def _import(page, *files):
    page.set_input_files("#importInput", [str(f) for f in files])
    page.wait_for_function("document.getElementById('status').textContent !== ''")


def test_import_sprite_settings_new_object_and_play(site, tmp_path, browser_page):
    page = browser_page
    page.set_viewport_size({"width": 1200, "height": 1000})
    strip, sound = _inputs(tmp_path)
    junk = tmp_path / "junk.png"
    junk.write_bytes(b"not a picture")
    _project(page, site, tmp_path)
    _import(page, strip, sound, junk)
    status = page.inner_text("#status")
    assert "Walker" in status and "boing" in status and "junk.png" in status

    page.locator("#assets section[data-kind=sprites] li", has_text="Walker").get_by_role("button", name="Edit").click()
    page.wait_for_selector(".spriteCanvas")
    frames = page.get_by_label("Frames (side by side)")
    frames.fill("3")
    frames.press("Tab")
    assert page.get_by_label("Origin X").input_value() == "16"
    canvas = page.locator(".spriteCanvas")
    box = canvas.bounding_box()
    zoom = box["width"] / 96
    canvas.click(position={"x": (32 + 4) * zoom, "y": 6 * zoom})        # in the second frame
    assert (page.get_by_label("Origin X").input_value(), page.get_by_label("Origin Y").input_value()) == ("4", "6")
    page.get_by_role("button", name="Top left").click()

    page.once("dialog", lambda d: d.accept("obj_walker"))
    page.click("#assets section[data-kind=objects] h2 button")
    page.locator("#assets section[data-kind=objects] li", has_text="obj_walker").get_by_role("button", name="Edit").click()
    page.wait_for_function("window.pygmWeb.editor !== null")
    page.select_option("#objectProps select", "Walker")
    page.check("#objectProps [data-prop=solid]")

    page.once("dialog", lambda d: d.accept("room_new"))
    page.click("#assets section[data-kind=rooms] h2 button")
    _room(page, "room_new")
    page.select_option(".palette", "obj_walker")
    _drag(page, (100, 100))

    saved = _saved(page, tmp_path)
    sprite = json.loads(saved["sprites/Walker.json"])
    assert [sprite[k] for k in ("frames", "frame_width", "frame_height", "origin_x", "origin_y", "animation_type")] \
        == [3, 32, 32, 0, 0, "strip_h"]
    assert saved["sprites/Walker.png"] == strip.read_bytes()
    assert saved["sounds/boing.wav"] == sound.read_bytes()
    obj = json.loads(saved["objects/obj_walker.json"])
    assert (obj["sprite"], obj["solid"]) == ("Walker", True)

    # the desktop opens it: same fields as its own import, nothing reported missing, thumbnail of the first frame
    from PIL import Image
    from core.asset_manager import AssetManager
    out = tmp_path / "unzipped"
    for name, data in saved.items():
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_bytes(data)
    assert Image.open(out / "thumbnails" / "Walker_thumb.png").size == (64, 64)
    (tmp_path / "desktop").mkdir()
    desktop = AssetManager(tmp_path / "desktop")
    mine = desktop.import_asset(strip, "sprites")
    desktop.update_sprite_animation("Walker", 3, 32, 32, 10.0)
    theirs = desktop.get_asset("sprites", "Walker") or mine
    # asset_type: the desktop's fresh import says "sprites", every saved sample project says "sprite"; we use the latter
    assert sprite["asset_type"] == "sprite"
    for key in set(theirs) - {"created", "modified", "imported_path", "asset_type"}:
        if key in ("origin_x", "origin_y"):
            continue                                                   # changed by hand above
        assert sprite.get(key) == theirs[key], key

    from core.project_manager import ProjectManager
    manager = ProjectManager()
    assert manager.load_project(out)
    loaded = manager.current_project_data["assets"]
    assert loaded["sprites"]["Walker"]["frames"] == 3 and not loaded["sprites"]["Walker"].get("file_missing")
    assert not loaded["sounds"]["boing"].get("file_missing")


def test_dropped_picture_is_shown_in_the_running_game(site, tmp_path, browser_page):
    page = browser_page
    page.set_viewport_size({"width": 1200, "height": 1000})
    strip, _ = _inputs(tmp_path)
    _project(page, site, tmp_path)
    import base64
    page.evaluate("""([b64]) => {
        const dt = new DataTransfer();
        dt.items.add(new File([Uint8Array.from(atob(b64), c => c.charCodeAt(0))], 'Walker.png', {type: 'image/png'}));
        document.dispatchEvent(new DragEvent('drop', {dataTransfer: dt, bubbles: true, cancelable: true}));
    }""", [base64.b64encode(strip.read_bytes()).decode()])
    page.wait_for_function("window.pygmWeb.project.assets().has('sprites', 'Walker')")
    assert "maze_1" in page.inner_text("#summary")                     # the drop did not replace the project

    page.locator("#assets section[data-kind=objects] li", has_text="obj_wall").get_by_role("button", name="Edit").click()
    page.wait_for_function("window.pygmWeb.editor !== null")
    page.select_option("#objectProps select", "Walker")
    page.click("#play")
    page.wait_for_selector("#game iframe")
    import io
    from PIL import Image
    for _ in range(50):
        page.wait_for_timeout(200)
        shot = Image.open(io.BytesIO(page.locator("#game iframe").screenshot())).convert("RGB")
        magenta = sum(n for n, c in shot.getcolors(1 << 20) if c == (255, 0, 255))
        if magenta > 500:
            break
    assert magenta > 500
