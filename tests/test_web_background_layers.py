"""The web room editor shows a room's background layers exactly as the exported game does.

It used to read tile_horizontal / tile_vertical on layers (the keys are tile_h / tile_v), ignore "stretch", and
show layers the game hides, so the room looked different from Test Game.
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_object_editor import _open  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

W, H = 200, 150
LAYERS = {
    "plain": {"visible": True},
    "offset": {"visible": True, "x": 37, "y": -11},
    "stretch": {"visible": True, "stretch": True},
    "stretch moved": {"visible": True, "stretch": True, "x": 20, "y": 10},
    "tiled across": {"visible": True, "tile_h": True, "x": 70, "y": 9},
    "tiled down": {"visible": True, "tile_v": True, "x": 5, "y": -45},
    "tiled both": {"visible": True, "tile_h": True, "tile_v": True, "stretch": True, "x": -13, "y": 200},
    "scrolling": {"visible": True, "hspeed": 2},
    "foreground": {"visible": True, "foreground": True, "tile_h": True},
    "hidden": {"visible": False, "tile_h": True},
    "visible missing": {"tile_h": True},
    "old key names": {"visible": True, "tile_horizontal": True, "tile_vertical": True},
}


def _zip(path, room):
    from PIL import Image
    picture = Image.new("RGBA", (48, 32))
    picture.putdata([(x * 5, y * 7, (x * y) % 256, 255) for y in range(32) for x in range(48)])
    png = io.BytesIO()
    picture.save(png, "PNG")
    room = {"name": "room0", "asset_type": "room", "width": W, "height": H, "background_color": "#204060",
            "instances": [], **room}
    project = {"name": "layers", "assets": {
        "rooms": {"room0": room}, "objects": {}, "sprites": {}, "sounds": {},
        "backgrounds": {"bg": {"name": "bg", "asset_type": "background", "file_path": "backgrounds/bg.png",
                               "width": 48, "height": 32}}}}
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("project.json", json.dumps(project))
        z.writestr("backgrounds/bg.png", png.getvalue())


# The real engine's own drawing code, run on a bare room: background colour, layers behind, layers in front.
ENGINE = """async ([source, room, w, h]) => {
  const GameRoom = new Function(source + '; return GameRoom;')();
  const files = window.pygmWeb.project.files;
  const img = await createImageBitmap(new Blob([files.get('backgrounds/bg.png')], { type: 'image/png' }));
  const complete = new Proxy(img, { get: (o, k) => (k === 'complete' ? true : o[k]) });
  const canvas = new OffscreenCanvas(w, h);
  const real = canvas.getContext('2d');
  const ctx = { drawImage: (_i, ...a) => real.drawImage(img, ...a) };
  const self = Object.assign(Object.create(GameRoom.prototype), { width: w, height: h, bgLayers: room.backgrounds,
    bgLayerScroll: room.backgrounds.map(() => [0, 0]), _gameRef: { sprites: { bg: complete } } });
  real.fillStyle = room.background_color; real.fillRect(0, 0, w, h);
  self._drawBgLayers(ctx, false); self._drawBgLayers(ctx, true);
  return Array.from(real.getImageData(0, 0, w, h).data);
}"""


def _show(page, site, tmp_path, room):
    good = tmp_path / "layers.zip"
    _zip(good, room)
    _open(page, site, good)
    page.locator("#assets section[data-kind=rooms] li", has_text="room0").click()
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
    page.locator(".snap").uncheck()                              # no grid lines over the picture
    return page.evaluate("""([w, h]) => Array.from(document.querySelector('.roomCanvas').getContext('2d')
                            .getImageData(0, 0, w, h).data)""", [W, H])


@pytest.mark.parametrize("name", LAYERS)
def test_a_layer_looks_as_in_the_game(site, tmp_path, browser_page, name):
    layer = {"background_image": "bg", **LAYERS[name]}
    room = {"backgrounds": [layer], "background_color": "#204060"}
    shown = _show(browser_page, site, tmp_path, room)
    engine = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    game = browser_page.evaluate(ENGINE, [engine, room, W, H])
    assert shown == game
    background_only = [0x20, 0x40, 0x60, 255] * (W * H)
    assert (game == background_only) == (name in ("hidden", "visible missing"))


def test_an_older_single_background_fills_the_room(site, tmp_path, browser_page):
    """Without bg_stretch the game stretches it; a visible layer replaces it."""
    single = _show(browser_page, site, tmp_path, {"background_image": "bg"})
    assert single == _show(browser_page, site, tmp_path, {"backgrounds": [{"background_image": "bg", "visible": True, "stretch": True}]})
    natural = _show(browser_page, site, tmp_path, {"background_image": "bg", "bg_stretch": False})
    assert natural != single
    assert natural == _show(browser_page, site, tmp_path, {
        "background_image": "bg", "backgrounds": [{"background_image": "bg", "visible": True}]})


def test_a_foreground_layer_covers_the_instances(site, tmp_path, browser_page):
    things = {"instances": [{"object_name": "gone", "x": 60, "y": 60}]}
    layer = {"background_image": "bg", "visible": True, "stretch": True}
    front = {"backgrounds": [{**layer, "foreground": True}]}
    assert _show(browser_page, site, tmp_path, {**front, **things}) == _show(browser_page, site, tmp_path, front)
    back = {"backgrounds": [layer]}
    assert _show(browser_page, site, tmp_path, {**back, **things}) != _show(browser_page, site, tmp_path, back)
