"""HTML5 export: the room's tile layer, and `set_sprite` with an expression.

Reported 2026-12-16: the HTML5 export of plateforme_3 showed no background
tiles. engine.js never drew a room's `tiles` at all (the Kivy export gained
them on 2026-08-17; HTML5 was left out), so every tiled room exported to the
web lost its scenery. The same screenshot showed a second gap: every bonus
in plateforme_3 stayed on frame 0, because the bonus's Create event sets
`subimage: "random(image_number)"` and engine.js read it with parseInt (NaN)
and had no `image_number` at all.

The browser tests compare engine.js's tile pass with the desktop's own
GameRoom.render_tiles, pixel for pixel, on plateforme_3's real tiles. They
need Playwright + Chromium and skip without them (CI); the structural tests
run everywhere.
"""
import base64
import json
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8").replace("\r\n", "\n")
SAMPLE = ROOT / "examples" / "plateforme_3"
TILESET = "tuiles_neige"


def _room_tiles():
    room = json.loads((SAMPLE / "project.json").read_text(encoding="utf-8"))["assets"]["rooms"]["niveau_01"]
    return room["tiles"]


def _method(name):
    start = ENGINE.index(f"    {name}(")
    end = ENGINE.index("\n    }\n", start)
    return ENGINE[start:end]


# -- structure (runs everywhere, CI included) ------------------------------------------

def test_the_sample_has_tiles_and_a_random_frame_bonus():
    assert len(_room_tiles()) > 100
    bonus = json.loads((SAMPLE / "objects" / "obj_bonus.json").read_text(encoding="utf-8"))
    sub = bonus["events"]["create"]["actions"][0]["parameters"]["subimage"]
    assert sub == "random(image_number)"


def test_the_room_keeps_its_tiles_deepest_first():
    ctor = ENGINE[ENGINE.index("class GameRoom {"):ENGINE.index("class GameRoom {") + 6000]
    assert "this.tiles = Array.isArray(data.tiles)" in ctor
    assert "GameRoom._tileDepth(b) - GameRoom._tileDepth(a)" in ctor
    assert ": 1000000" in _method("static _tileDepth")


def test_tiles_are_drawn_after_the_background_and_before_the_instances():
    body = _method("_renderContents")
    tiles = body.index("this._drawTiles(ctx)")
    assert body.index("if (!this.dynamicBgForeground) this._drawDynamicBackground(ctx)") < tiles
    assert tiles < body.index("sortedInstances")


def test_expressions_know_image_number():
    scope = ENGINE[ENGINE.index("function gmExpressionValue"):ENGINE.index("function gmCompareOp")]
    assert "image_number:" in scope


def test_set_sprite_evaluates_its_subimage_and_speed():
    case = ENGINE[ENGINE.index("case 'set_sprite': {"):ENGINE.index("case 'change_instance': {")]
    assert "parseInt(params.subimage)" not in case
    assert "gmExpressionValue(str, this, game)" in case
    # evaluated before the sprite changes, as on the desktop
    assert case.index("Math.trunc(numParam(params.subimage))") < case.index("this.sprite = img")


# -- real browser vs the desktop's own render_tiles (dev box only) ----------------------

@pytest.fixture(scope="module")
def game_page():
    sync_api = pytest.importorskip("playwright.sync_api")
    from export.HTML5.html5_exporter import HTML5Exporter
    out = Path(tempfile.mkdtemp(prefix="html5_tiles_")) / "out"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(SAMPLE, out)
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        page = browser.new_page(viewport={"width": 900, "height": 700})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(next(out.glob("*.html")).as_uri())
        page.wait_for_function(
            f"window.game && window.game.currentRoom && window.game.sprites"
            f" && window.game.sprites['{TILESET}'] && window.game.sprites['{TILESET}'].complete",
            timeout=20000)
        page.errors = errors
        yield page
        browser.close()


W, H = 800, 640


def _browser_tiles(page, tiles, layers=(), scroll=()):
    data = page.evaluate("""([tiles, layers, scroll, w, h]) => {
        const room = new GameRoom({name: 'probe', width: w, height: h, tiles: tiles, backgrounds: layers});
        room._gameRef = window.game;
        scroll.forEach((s, i) => { room.bgLayerScroll[i] = s; });
        const c = document.createElement('canvas');
        c.width = w; c.height = h;
        const ctx = c.getContext('2d');
        ctx.fillStyle = '#000000';
        ctx.fillRect(0, 0, w, h);
        room._drawTiles(ctx);
        const px = ctx.getImageData(0, 0, w, h).data;
        let bin = '';
        for (let i = 0; i < px.length; i += 0x8000) {
            bin += String.fromCharCode.apply(null, px.subarray(i, i + 0x8000));
        }
        return btoa(bin);       // base64: a JSON array of 2 million numbers takes seconds
    }""", [tiles, list(layers), [list(s) for s in scroll], W, H])
    return base64.b64decode(data)


def _desktop_tiles(tiles, layers=(), scroll=()):
    import pygame
    from runtime.room import GameRoom
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    sheet = pygame.image.load(str(SAMPLE / "backgrounds" / f"{TILESET}.png")).convert_alpha()
    room = GameRoom("probe", {"width": W, "height": H, "tiles": tiles, "backgrounds": list(layers)})
    room.set_backgrounds_ref({TILESET: sheet})
    for i, s in enumerate(scroll):
        room.bg_layer_scroll[i] = list(s)
    screen = pygame.Surface((W, H))
    screen.fill((0, 0, 0))
    room.render_tiles(screen)
    return pygame.image.tobytes(screen, "RGBA")


def _differing_pixels(a, b, tolerance=2):
    assert len(a) == len(b) == W * H * 4
    if a == b:
        return 0
    return sum(1 for i in range(0, len(a), 4)
               if max(abs(a[i + k] - b[i + k]) for k in range(3)) > tolerance)


def _lit_pixels(rgba):
    return sum(1 for r, g, b in zip(rgba[0::4], rgba[1::4], rgba[2::4]) if r or g or b)


def test_the_sample_room_draws_its_tiles_like_the_desktop(game_page):
    tiles = _room_tiles()
    web, desk = _browser_tiles(game_page, tiles), _desktop_tiles(tiles)
    assert _lit_pixels(desk) > W * H // 10          # the tiles really cover part of the room
    assert _differing_pixels(web, desk) == 0
    assert game_page.errors == []


# (780.4, 620.9) puts the sample's (0, 0) tile across the bottom-right corner,
# where the desktop draws a third wrapped copy.
@pytest.mark.parametrize("scroll", [(700.6, 610.2), (-50.7, -3.2), (780.4, 620.9)])
def test_a_scrolling_layer_moves_and_wraps_its_tiles_like_the_desktop(game_page, scroll):
    tiles = _room_tiles()                           # every tile is on layer 0
    layers = [{"hspeed": 3, "vspeed": 2}]
    web = _browser_tiles(game_page, tiles, layers, [scroll])
    desk = _desktop_tiles(tiles, layers, [scroll])
    assert _differing_pixels(web, desk) == 0
    assert _differing_pixels(web, _browser_tiles(game_page, tiles)) > 1000   # it did move


def test_depth_order_missing_depth_and_out_of_range_pieces_match_the_desktop(game_page):
    piece = {"background_name": TILESET, "width": 32, "height": 32, "x": 100, "y": 100}
    tiles = [
        dict(piece, tile_x=0, tile_y=0, depth=5),            # nearest: drawn last, on top
        dict(piece, tile_x=99, tile_y=66, depth=10, x=110),  # behind it, partly covered
        dict(piece, tile_x=33, tile_y=33, x=90, y=90),       # no depth: 1000000, at the back
        dict(piece, tile_x=180, tile_y=0, x=300),            # runs off the 198 px image: skipped
        dict(piece, background_name="nope", x=400),          # unknown image: skipped
    ]
    web, desk = _browser_tiles(game_page, tiles), _desktop_tiles(tiles)
    assert _differing_pixels(web, desk) == 0
    shuffled = _browser_tiles(game_page, list(reversed(tiles)))
    assert _differing_pixels(shuffled, desk) == 0     # order comes from depth, not the list


def test_every_bonus_gets_a_random_frame_like_the_desktop(game_page):
    frames, indices, image_number = game_page.evaluate("""() => {
        const bonus = window.game.currentRoom.instances.filter(i => i.name === 'obj_bonus');
        return [bonus[0].spriteInfo.frames, bonus.map(i => i.image_index),
                gmExpressionValue('image_number', bonus[0], window.game)];
    }""")
    assert frames > 1 and image_number == frames
    assert len(indices) > 20
    assert all(i == int(i) and 0 <= i < frames for i in indices)
    assert len(set(indices)) > 3                     # not all stuck on frame 0
