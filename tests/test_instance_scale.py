"""Instance scale about the origin (docs/FOLLOWUPS_2026-12-26_PLAN.md A1-A4).

GameMaker scales an instance about its sprite's origin: the origin stays on (x, y), and the picture,
the collision box and the mouse box all grow or shrink around it. The desktop drew a scaled picture
with its top-left fixed (so a centred sprite grew right and down), collided at the unscaled size, and
crashed on a negative (mirroring) scale. These tests run small projects through the real GameRunner.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402
import pytest  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from tutorial_reference_projects import Project, act  # noqa: E402

RED = (220, 40, 40)


def scaled_project(root, placements, origin=(10, 10), extra_objects=None, room=(200, 200)):
    """placements: (object, x, y, scale_x, scale_y). obj_box: a 20x20 red square, origin given."""
    p = Project(root, "scale", *room)
    p.sprite("spr_box", "rect", 20, 20, RED)
    p.data["assets"]["sprites"]["spr_box"].update(origin_x=origin[0], origin_y=origin[1])
    p.obj("obj_box", "spr_box")
    for name, (sprite_args, obj_kwargs) in (extra_objects or {}).items():
        if sprite_args:
            p.sprite(*sprite_args)
        p.obj(name, **obj_kwargs)
    p.room("room0", *room, [(o, x, y) for o, x, y, _, _ in placements])
    for inst, (_, _, _, sx, sy) in zip(p.data["assets"]["rooms"]["room0"]["instances"], placements):
        inst["scale_x"], inst["scale_y"] = sx, sy
    p.save()
    return root


def run(root, frames, on_frame=None):
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(root / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None
    seen = {"n": 0, "runner": runner}

    class Clock:
        def tick(self, fps=0):
            seen["n"] += 1
            if on_frame:
                on_frame(seen["n"], runner, seen)
            if seen["n"] >= frames:
                runner.running = False
            return 0

        def get_fps(self):
            return 60.0

    real = pygame.time.Clock
    pygame.time.Clock = Clock
    try:
        runner.run()
    finally:
        pygame.time.Clock = real
    return seen


def red_extent(root, frames=3):
    """(x1, y1, x2, y2), half-open, of the red pixels on screen after a few frames."""
    def grab(n, runner, seen):
        if n == frames:
            seen["shot"] = runner.screen.copy()
    shot = run(root, frames, grab)["shot"]
    w, h = shot.get_size()
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            c = shot.get_at((x, y))
            if abs(c.r - RED[0]) < 8 and abs(c.g - RED[1]) < 8 and abs(c.b - RED[2]) < 8:
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs) + 1, max(ys) + 1) if xs else None


# --------------------------------------------------------------------------- A1: drawing

def test_a_centred_sprite_scaled_up_grows_about_its_origin(tmp_path):
    root = scaled_project(tmp_path / "p", [("obj_box", 100, 100, 2.0, 2.0)])
    assert red_extent(root) == (80, 80, 120, 120)


def test_a_centred_sprite_scaled_down_shrinks_about_its_origin(tmp_path):
    root = scaled_project(tmp_path / "p", [("obj_box", 100, 100, 0.5, 0.5)])
    assert red_extent(root) == (95, 95, 105, 105)


def test_a_corner_origin_still_grows_right_and_down(tmp_path):
    root = scaled_project(tmp_path / "p", [("obj_box", 100, 100, 2.0, 1.0)], origin=(0, 0))
    assert red_extent(root) == (100, 100, 140, 120)


def test_a_negative_scale_mirrors_about_the_origin_instead_of_crashing(tmp_path):
    # Origin (0, 0) at x 100: scale_x -1 puts the picture on the LEFT of the origin, 80..100.
    root = scaled_project(tmp_path / "p", [("obj_box", 100, 100, -1.0, 1.0)], origin=(0, 0))
    assert red_extent(root) == (80, 100, 100, 120)


def test_an_unscaled_sprite_is_drawn_where_it_always_was(tmp_path):
    root = scaled_project(tmp_path / "p", [("obj_box", 100, 100, 1.0, 1.0)])
    assert red_extent(root) == (90, 90, 110, 110)


# --------------------------------------------------------------------------- A2: collisions

def mover_project(root, wall_xy, wall_scale, mover_y, wall_solid=True, room=(200, 200),
                  mover_x=20, event_actions=None):
    """A 10x10 mover (origin 0,0, hspeed 2) heading right at a 20x20 centred obj_wall."""
    p = Project(root, "scale_collide", *room)
    p.sprite("spr_wall", "rect", 20, 20, RED)
    p.data["assets"]["sprites"]["spr_wall"].update(origin_x=10, origin_y=10)
    p.sprite("spr_mover", "rect", 10, 10, (40, 200, 40))
    p.obj("obj_wall", "spr_wall", solid=wall_solid)
    p.obj("obj_mover", "spr_mover", {
        "create": {"actions": [act("set_hspeed", speed=2)]},
        "collision_with_obj_wall": {"actions": event_actions or []},
    })
    p.room("room0", *room, [("obj_wall", *wall_xy), ("obj_mover", mover_x, mover_y)])
    inst = p.data["assets"]["rooms"]["room0"]["instances"][0]
    inst["scale_x"] = inst["scale_y"] = wall_scale
    p.save()
    return root


def mover_xs(root, frames):
    def rec(n, runner, seen):
        m = [i for i in runner.current_room.instances if i.object_name == "obj_mover"]
        seen.setdefault("xs", []).append(m[0].x if m else None)
        seen["hits"] = runner.global_variables.get("hits", 0)
    seen = run(root, frames, rec)
    return seen["xs"], seen.get("hits", 0)


def test_a_scaled_up_wall_blocks_at_its_drawn_edge(tmp_path):
    # Scale 2 about the centre (100, 100): box 80..120. The 10-px mover stops touching it at x 70
    # (the unscaled box, 90..110, stopped it at 80).
    xs, _ = mover_xs(mover_project(tmp_path / "p", (100, 100), 2.0, mover_y=95), 60)
    assert xs[-1] == 70, xs


def test_a_scaled_down_wall_lets_a_mover_pass_where_the_unscaled_box_would_not(tmp_path):
    # Scale 0.5: box 95..105. A mover at y 85 (box 85..95) only touches it, so it passes; the
    # unscaled box (90..110) blocked it.
    xs, _ = mover_xs(mover_project(tmp_path / "p", (100, 100), 0.5, mover_y=85), 80)
    assert xs[-1] > 120, xs


def test_a_very_large_scale_is_still_found_by_the_spatial_grid(tmp_path):
    # Scale 10 about (400, 400): box 300..500, filed in the grid far from its own picture's cell.
    xs, _ = mover_xs(mover_project(tmp_path / "p", (400, 400), 10.0, mover_y=310, room=(600, 600),
                                   mover_x=200), 80)
    assert xs[-1] == 290, xs


def test_a_scaled_pickup_fires_its_collision_event_where_it_is_drawn(tmp_path):
    # Non-solid, scale 2: box 80..120. A mover at y 80 (box 80..90) overlaps it; with the unscaled
    # box (90..110) it only touched it and nothing fired.
    xs, hits = mover_xs(mover_project(
        tmp_path / "p", (100, 100), 2.0, mover_y=80, wall_solid=False,
        event_actions=[act("set_variable", variable="hits", value=1, scope="global", relative=True)]), 40)
    assert hits >= 1, (hits, xs)


def test_an_unscaled_wall_blocks_where_it_always_did(tmp_path):
    xs, _ = mover_xs(mover_project(tmp_path / "p", (100, 100), 1.0, mover_y=95), 60)
    assert xs[-1] == 80, xs


# --------------------------------------------------------------------------- A4: Kivy (Android/iOS)

def _kivy_compare(project_root, steps):
    pytest.importorskip("kivy")
    import compare_kivy_desktop as trace
    try:
        return trace.compare(str(project_root), steps)
    except trace.KivyUnavailable as exc:
        pytest.skip(f"real Kivy cannot run here: {exc}")


@pytest.mark.parametrize("scale, mover_y", [(2.0, 95), (0.5, 85)])
def test_kivy_collides_a_scaled_wall_like_the_desktop(tmp_path, scale, mover_y):
    assert _kivy_compare(mover_project(tmp_path / "p", (100, 100), scale, mover_y=mover_y), 70) is None


@pytest.mark.parametrize("sx, sy, origin", [(2.0, 2.0, (10, 10)), (0.5, 0.5, (10, 10)),
                                            (-1.0, 1.0, (0, 0)), (2.0, -1.5, (4, 6))])
def test_kivy_draws_a_scaled_sprite_where_the_desktop_draws_it(tmp_path, sx, sy, origin):
    root = scaled_project(tmp_path / "p", [("obj_box", 100, 100, sx, sy)], origin=origin)
    assert _kivy_compare(root, 3) is None


def test_kivy_mirrors_a_negative_scale_through_the_texture():
    """The trace compares where the picture is drawn, not which way round, so pin the mirroring:
    Kivy has no negative sizes, the texture coordinates are swapped instead."""
    src = (REPO / "export" / "Kivy" / "kivy_exporter.py").read_text(encoding="utf-8")
    assert "tex_coords=self._rect_tex_coords(texture)" in src
    body = src[src.index("    def _rect_tex_coords(self, texture):"):]
    body = body[:body.index("\n    def ")]
    assert "if getattr(self, 'scale_x', 1.0) < 0:" in body
    assert "if getattr(self, 'scale_y', 1.0) < 0:" in body


# --------------------------------------------------------------------------- A3: HTML5

def _browser_ok():
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from test_web_app_browser import _browser_ok as ok
        return ok()
    except Exception:
        return False


_HTML5_RUN = """([steps, startX]) => {
  const g = window.game;
  g.running = false;                                   // stop the page's own loop; step by hand
  const m = g.currentRoom.instances.find(i => i.name === 'obj_mover');
  m.x = startX; m._hspeed = 2; g.globalVariables.hits = 0;   // undo the steps the page already ran
  for (let i = 0; i < steps; i++) g._logicStep();
  return [m.x, g.globalVariables.hits || 0];
}"""


def _html5_mover(root, out, steps, start_x):
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(REPO))
    from export.HTML5.html5_exporter import HTML5Exporter
    assert HTML5Exporter().export(root, out, {"language": "en"})
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(next(out.glob("*.html")).as_uri())
        page.wait_for_function("window.game && window.game.currentRoom", timeout=30000)
        result = page.evaluate(_HTML5_RUN, [steps, start_x])
        browser.close()
    return result


needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


@needs_browser
def test_html5_a_scaled_up_wall_blocks_at_its_drawn_edge(tmp_path):
    x, _ = _html5_mover(mover_project(tmp_path / "p", (100, 100), 2.0, mover_y=95), tmp_path / "o", 60, 20)
    assert x == 70


@needs_browser
def test_html5_a_scaled_down_wall_lets_a_mover_pass(tmp_path):
    x, _ = _html5_mover(mover_project(tmp_path / "p", (100, 100), 0.5, mover_y=85), tmp_path / "o", 80, 20)
    assert x > 120


@needs_browser
def test_html5_a_scaled_pickup_fires_its_collision_event(tmp_path):
    root = mover_project(tmp_path / "p", (100, 100), 2.0, mover_y=80, wall_solid=False,
                         event_actions=[act("set_variable", variable="hits", value=1, scope="global", relative=True)])
    _, hits = _html5_mover(root, tmp_path / "o", 40, 20)
    assert hits >= 1


@needs_browser
def test_html5_an_unscaled_wall_blocks_where_it_always_did(tmp_path):
    x, _ = _html5_mover(mover_project(tmp_path / "p", (100, 100), 1.0, mover_y=95), tmp_path / "o", 60, 20)
    assert x == 80


def test_html5_engine_has_one_scaled_box():
    """CI has no browser: every box in engine.js goes through boxAt."""
    engine = (REPO / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    assert engine.count("x - originX + this.bboxLeft()") == 1     # only inside boxAt's scale-1 branch
    assert "return this.boxAt(this.x, this.y);" in engine
    assert engine.count("const testRect = this.boxAt(x, y);") == 3
