"""Two HTML5 engine gaps closed 2026-12-22 (TODO.md "Export", found by docs/WEB_PAINT_EDITORS_PLAN.md P0/P4).

1. *Precise collision* on a sprite had no effect in HTML5 (and so in the web editor's Test Game): the engine
   collided by the rectangle. It now refines a box hit with per-frame pixel masks, as the desktop's
   runtime/collision.py _precise_refine does -- collision events and the "is this place free" checks; the
   solid-wall stop stays on the rectangle, as on the desktop.
2. A room with ``bg_stretch: false`` showed its background stretched; it is now drawn at its own size.
3. The automatic collision box (a sprite with no box of its own) is written into the game data by both
   exporters (HTML5Exporter._fill_auto_collision_bbox, the web editor's bundle.js + image_probe.js). They
   counted every pixel that is not fully clear; the desktop counts only alpha above 127, so a faint edge
   made the web box bigger. Both now use the desktop's threshold.

The browser tests export a made-up project with the desktop HTML5 exporter and run it in headless Chromium
(skipped where Playwright is missing, as in CI). The pixel rules are compared, position by position, with
the desktop's own code (CollisionMixin.instances_overlap on real GameSprite objects).
"""
import functools
import http.server
import json
import sys
import threading
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_html5_raycast_stairs import needs_browser  # noqa: E402
from test_web_bundle import page, site  # noqa: E402,F401  (fixtures for the web editor test)

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
BOX = {"bbox_left": 0, "bbox_top": 0, "bbox_right": 32, "bbox_bottom": 32}   # same box on both targets


def _pictures(folder):
    """spr_dot: an 8x8 square in the middle of a clear 32x32 frame. spr_two: two frames, a left bar then a
    bottom bar. spr_full: fully drawn. spr_bg: a 32x32 red picture for the background test."""
    import pygame
    folder.mkdir(parents=True, exist_ok=True)

    def save(name, w, h, rects, color=(255, 255, 255, 255)):
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        s.fill((0, 0, 0, 0))
        for r in rects:
            s.fill(color, r)
        pygame.image.save(s, str(folder / f"{name}.png"))
    save("spr_dot", 32, 32, [(12, 12, 8, 8)])
    save("spr_two", 64, 32, [(0, 0, 6, 32), (32, 26, 32, 6)])
    save("spr_full", 32, 32, [(0, 0, 32, 32)])
    save("spr_bg", 32, 32, [(0, 0, 32, 32)], (255, 0, 0, 255))
    # no collision box of their own: the box around the drawn pixels of frame 0
    save("spr_auto_dot", 32, 32, [(5, 9, 7, 3)])
    save("spr_auto_clear", 32, 32, [])
    save("spr_auto_two", 64, 32, [(3, 3, 2, 2), (40, 0, 20, 30)])
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    s.fill((255, 255, 255, 100))                       # alpha 100: not drawn for a collision
    s.fill((255, 255, 255, 200), (10, 20, 4, 4))       # alpha 200: drawn
    s.fill((255, 255, 255, 128), (30, 2, 1, 1))        # 128: just above the threshold
    pygame.image.save(s, str(folder / "spr_auto_faint.png"))


SPRITES = {
    "spr_dot": dict(frames=1, width=32, origin_x=16, origin_y=16, precise=True),
    "spr_two": dict(frames=2, width=64, origin_x=0, origin_y=0, precise=True, animation_type="strip_h"),
    "spr_full": dict(frames=1, width=32, origin_x=0, origin_y=0, precise=False),
}


AUTO = {
    "spr_auto_dot": dict(frames=1, width=32, origin_x=0, origin_y=0, precise=False),
    "spr_auto_clear": dict(frames=1, width=32, origin_x=0, origin_y=0, precise=False),
    "spr_auto_two": dict(frames=2, width=64, origin_x=0, origin_y=0, precise=False, animation_type="strip_h"),
    "spr_auto_faint": dict(frames=1, width=32, origin_x=4, origin_y=4, precise=True),
}


def _sprite_entry(name, d):
    e = {"name": name, "asset_type": "sprite", "file_path": f"sprites/{name}.png", "width": d["width"],
         "height": 32, "origin_x": d["origin_x"], "origin_y": d["origin_y"], "frames": d["frames"],
         "frame_width": 32, "frame_height": 32, "animation_type": d.get("animation_type", "single"),
         "speed": 0, "precise": d["precise"]}
    if name not in AUTO:
        e.update(BOX)
    return e


def _project(tmp_path, bg_stretch=None):
    proj = tmp_path / "proj"
    _pictures(proj / "sprites")
    sprites = {n: _sprite_entry(n, d) for n, d in {**SPRITES, **AUTO}.items()}
    sprites["spr_bg"] = _sprite_entry("spr_bg", dict(frames=1, width=32, origin_x=0, origin_y=0, precise=False))

    def obj(name, sprite, events=None):
        return {"name": name, "asset_type": "object", "sprite": sprite, "visible": True, "solid": False,
                "persistent": False, "depth": 0, "events": events or {}}
    hit = {"collision_with_obj_b": {"actions": [
        {"action": "set_variable", "parameters": {"variable": "hits", "value": "1", "relative": True}}]}}
    objects = {"obj_a": obj("obj_a", "spr_dot", hit), "obj_b": obj("obj_b", "spr_dot"),
               "obj_two": obj("obj_two", "spr_two"), "obj_full": obj("obj_full", "spr_full"),
               "obj_auto": obj("obj_auto", "spr_auto_two")}
    room = {"name": "room0", "asset_type": "room", "width": 320, "height": 240, "background_color": "#0000ff",
            "instances": [{"object_name": "obj_a", "x": 40, "y": 40}, {"object_name": "obj_b", "x": 60, "y": 40},
                          {"object_name": "obj_two", "x": 200, "y": 150},
                          {"object_name": "obj_full", "x": 260, "y": 150},
                          {"object_name": "obj_auto", "x": 100, "y": 150}],
            "tiles": []}
    if bg_stretch is not None:
        room["background_image"] = "spr_bg"
        room["bg_stretch"] = bg_stretch
        room["instances"] = []
    project = {"name": "precise_e2e", "version": "1.0",
               "settings": {"window_width": 320, "window_height": 240, "room_speed": 30},
               "assets": {"sprites": sprites, "sounds": {}, "backgrounds": {}, "objects": objects,
                          "scripts": {}, "fonts": {}, "data": {}, "rooms": {"room0": room}}}
    (proj / "project.json").write_text(json.dumps(project), encoding="utf-8")
    return proj


@contextmanager
def _page(project_dir, tmp_path):
    from playwright.sync_api import sync_playwright
    from export.HTML5.html5_exporter import HTML5Exporter
    out = tmp_path / "out"
    out.mkdir()
    assert HTML5Exporter().export(project_dir, out, {})
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    name = next(out.glob("*.html")).name
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            pg = browser.new_page()
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(f"http://127.0.0.1:{server.server_address[1]}/{name}")
            pg.wait_for_function("window.game && game.currentRoom && Object.values(game.sprites)"
                                 ".every((i) => i.complete)", timeout=20000)
            pg.wait_for_timeout(300)
            yield pg
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()


# ---- the desktop's answer --------------------------------------------------------------------------------

PAIRS = [("spr_dot", "spr_dot"), ("spr_dot", "spr_two"), ("spr_two", "spr_dot"), ("spr_dot", "spr_full"),
         ("spr_full", "spr_full")]
STEPS = [v / 2 for v in range(-76, 77, 5)]                      # -38 .. 38, half pixels included
STEPS += [7.5, 8.5, -7.5, -8.5, 11.5, -12.5]                    # right on the dots' edges (truncated, not rounded)


def _matrix():
    """Every (pair, frame, dx, dy) the browser is asked about."""
    out = []
    for a, b in PAIRS:
        for frame in (0, 1):
            for dx in STEPS:
                for dy in STEPS:
                    out.append((a, b, frame, dx, dy))
    return out


def _desktop_answers(tmp_path, cases=None):
    import pygame
    from runtime.collision import CollisionMixin
    from runtime.sprite import GameSprite
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    _pictures(tmp_path / "pics")
    sprites = {n: GameSprite(str(tmp_path / "pics" / f"{n}.png"), _sprite_entry(n, d)) for n, d in SPRITES.items()}
    check = CollisionMixin.__new__(CollisionMixin)

    def inst(sprite, x, y, frame):
        return SimpleNamespace(sprite=sprites[sprite], x=x, y=y, image_index=frame, rotation=0,
                               image_angle=0, scale_x=1, scale_y=1)
    return [check.instances_overlap(inst(a, 100, 100, frame), inst(b, 100 + dx, 100 + dy, frame))
            for a, b, frame, dx, dy in (cases or _matrix())]


def test_the_desktop_oracle_really_uses_pixels(tmp_path):
    cases = [("spr_dot", "spr_dot", 0, 19.5, 1), ("spr_dot", "spr_dot", 0, 7, 1),
             ("spr_full", "spr_full", 0, 19.5, 1), ("spr_dot", "spr_full", 0, -30, 0)]
    # two dots 19.5 px apart: the 32 px boxes overlap, the 8 px squares do not; neither precise, or only
    # one: the box decides (the desktop builds masks for precise sprites only)
    assert _desktop_answers(tmp_path, cases) == [False, True, True, True]


@needs_browser
def test_html5_pixels_match_the_desktop(tmp_path):
    expected = _desktop_answers(tmp_path)
    cases = [list(c) for c in _matrix()]
    with _page(_project(tmp_path), tmp_path) as pg:
        got = pg.evaluate("""(cases) => {
            const room = game.currentRoom, a = room.instances[0], b = room.instances[1];
            const pic = (inst, name) => { inst.sprite = game.sprites[name]; inst.spriteInfo = game.makeSpriteInfo(name); };
            return cases.map(([sa, sb, frame, dx, dy]) => {
                pic(a, sa); pic(b, sb);
                a.x = 100; a.y = 100; b.x = 100 + dx; b.y = 100 + dy;
                a.image_index = frame; b.image_index = frame;
                return a.rectsCollide(a.getBoundingBox(), b.getBoundingBox()) && a.preciseHit(a.x, a.y, b);
            });
        }""", cases)
    wrong = [(c, e, g) for c, e, g in zip(cases, expected, got) if e != g]
    assert not wrong, wrong[:10]
    assert sum(expected) and not all(expected)         # the matrix has both answers


@needs_browser
def test_a_collision_event_needs_touching_pixels(tmp_path):
    with _page(_project(tmp_path), tmp_path) as pg:
        # obj_a at 40, obj_b at 60: the boxes overlap, the dots do not -- no collision event
        pg.wait_for_timeout(300)
        assert pg.evaluate("game.currentRoom.instances[0].hits || 0") == 0
        assert pg.evaluate("""(() => { const a = game.currentRoom.instances[0];
            return [a.placeMeetsCollision(a.x, a.y, 'obj_b', game, false),
                    a.placeMeetsCollision(a.x + 14, a.y, 'obj_b', game, false)]; })()""") == [False, True]
        pg.evaluate("game.currentRoom.instances[0].x = 54")        # now 6 px apart: the 8 px dots overlap
        pg.wait_for_function("(game.currentRoom.instances[0].hits || 0) === 1", timeout=5000)
        # rotated: the box answer stands, as on the desktop
        assert pg.evaluate("""(() => { const [a, b] = game.currentRoom.instances; a.x = 40; a.rotation = 30;
            const r = a.preciseHit(a.x, a.y, b); a.rotation = 0; return r; })()""") is True


@needs_browser
@pytest.mark.parametrize("stretch, far", [(False, (0, 0, 255)), (True, (255, 0, 0))])
def test_bg_stretch(tmp_path, stretch, far):
    with _page(_project(tmp_path, bg_stretch=stretch), tmp_path) as pg:
        pixels = pg.evaluate("""(() => { const g = document.querySelector('canvas').getContext('2d');
            return [[10, 10], [200, 150]].map(([x, y]) => Array.from(g.getImageData(x, y, 1, 1).data.slice(0, 3))); })()""")
    assert tuple(pixels[0]) == (255, 0, 0)                 # the picture's own corner
    assert tuple(pixels[1]) == far                         # beyond 32 px: the room colour unless stretched


def test_the_engine_reads_both_flags():
    assert "this.bgStretch = data.bg_stretch === undefined ? true : !!data.bg_stretch;" in ENGINE
    assert "precise: meta.precise === true" in ENGINE
    # the solid-wall stop stays on the rectangle, as on the desktop
    blocker = ENGINE[ENGINE.index("_movementBlocker("):]
    assert "preciseHit" not in blocker[:blocker.index("\n    }\n")]


def test_the_web_hint_no_longer_says_web_games_use_the_rectangle():
    for f in (ROOT / "web" / "src" / "i18n").glob("*.js"):
        line = next(l for l in f.read_text(encoding="utf-8").splitlines() if "preciseHint:" in l)
        assert line.count(".") == 1, (f.name, line)


def _desktop_boxes(tmp_path):
    import pygame
    from runtime.sprite import GameSprite
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    _pictures(tmp_path / "pics")
    out = {}
    for n, d in AUTO.items():
        sp = GameSprite(str(tmp_path / "pics" / f"{n}.png"), _sprite_entry(n, d))
        out[n] = [sp.bbox_left, sp.bbox_top, sp.bbox_right, sp.bbox_bottom]
    return out


def test_the_desktop_works_out_these_boxes(tmp_path):
    assert _desktop_boxes(tmp_path) == {"spr_auto_dot": [5, 9, 12, 12], "spr_auto_clear": [0, 0, 32, 32],
                                        "spr_auto_two": [3, 3, 5, 5], "spr_auto_faint": [10, 2, 31, 24]}


@needs_browser
def test_html5_works_out_the_same_automatic_boxes(tmp_path):
    expected = _desktop_boxes(tmp_path)
    with _page(_project(tmp_path), tmp_path) as pg:
        got = pg.evaluate("""(names) => Object.fromEntries(names.map((n) => { const i = game.makeSpriteInfo(n);
            return [n, [i.bbox_left, i.bbox_top, i.bbox_right, i.bbox_bottom]]; }))""", list(AUTO))
        # the exporter wrote the box into the game data; a placed instance collides by it
        placed = pg.evaluate("""(() => { const i = game.currentRoom.instances.find((o) => o.name === 'obj_auto');
            return i.getBoundingBox(); })()""")
        # a sprite WITH its own box keeps it
        own = pg.evaluate("(() => { const i = game.makeSpriteInfo('spr_dot'); return [i.bbox_left, i.bbox_right]; })()")
    assert got == expected
    assert placed == {"x": 103, "y": 153, "width": 2, "height": 2}
    assert own == [0, 32]


# Keep this test LAST in the file: the borrowed module-scoped `page` keeps a Playwright session open until the
# module ends, and the tests above start their own.
@needs_browser
def test_the_web_editor_writes_the_same_boxes(page, tmp_path, monkeypatch):
    """The web editor builds its games in the browser (web/src/bundle.js + image_probe.js), not with the Python
    exporter: the same project gives the same game data, faint pixels included."""
    from test_web_bundle import compare, web_blob, web_build, zip_of
    proj = _project(tmp_path)
    expected = _desktop_boxes(tmp_path)
    compare(page, proj, tmp_path / "cmp", monkeypatch)
    sprites = web_blob(web_build(page, zip_of(proj))["html"], "gameData")["assets"]["sprites"]
    drawn = [n for n in AUTO if n != "spr_auto_clear"]
    assert {n: [sprites[n][k] for k in ("bbox_left", "bbox_top", "bbox_right", "bbox_bottom")] for n in drawn} \
        == {n: expected[n] for n in drawn}
    assert "bbox_left" not in sprites["spr_auto_clear"]          # nothing drawn: the engine keeps the full frame
