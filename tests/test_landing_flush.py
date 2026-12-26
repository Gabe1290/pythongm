"""A blocked fall lands touching the floor (docs/FOLLOWUPS_2026-12-26_PLAN.md C0-C2).

The slide that stops a falling instance on a solid used to move in whole pixels and stop one short,
so a mover that started at a fractional y (gravity 0.5: 576 -> 576.5 -> 577.5) hung up to a pixel
above the floor. It now finishes the last fraction: the collision box ends exactly on the floor's top.
The test player is plateforme_3's: a 32x32 picture whose collision box is rows 1..30.
"""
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

FLOOR_TOP = 160


def landing_project(root, start_y=96, gravity=0.5, box=(4, 1, 26, 30)):
    p = Project(root, "landing", 160, 200)
    p.sprite("spr_player", "rect", 32, 32, (40, 160, 220))
    left, top, right, bottom = box
    p.data["assets"]["sprites"]["spr_player"].update(
        bbox_left=left, bbox_top=top, bbox_right=right, bbox_bottom=bottom)
    p.sprite("spr_floor", "rect", 32, 32, (90, 90, 90))
    p.obj("obj_floor", "spr_floor", solid=True)
    p.obj("obj_player", "spr_player", {
        "create": {"actions": [act("set_gravity", direction=270, gravity=gravity)]},
        # An (empty) collision event is what makes a solid block the mover.
        "collision_with_obj_floor": {"actions": []},
    })
    p.room("room0", 160, 200, [("obj_player", 64, start_y)] + [("obj_floor", x, FLOOR_TOP) for x in (0, 32, 64, 96, 128)])
    p.save()
    return root


def run(root, frames):
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(root / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None
    ys = []

    class Clock:
        def tick(self, fps=0):
            player = [i for i in runner.current_room.instances if i.object_name == "obj_player"][0]
            ys.append(player.y)
            if len(ys) >= frames:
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
    return ys


@pytest.mark.parametrize("start_y", [96, 96.25, 100, 127.5])
def test_the_box_rests_exactly_on_the_floor(tmp_path, start_y):
    # Box rows 1..30 of the picture: its bottom edge is y + 30, so touching the floor means y 130.
    ys = run(landing_project(tmp_path / "p", start_y=start_y), 60)
    assert ys[-1] == FLOOR_TOP - 30, ys
    assert ys[-1] == ys[-2], ys          # it has stopped, not still creeping


def test_a_fast_fall_also_lands_touching(tmp_path):
    # 16 frames: lands at step 9. (Left resting with gravity on, vspeed keeps growing and, once over
    # the floor's 32 px, the move jumps past it -- older behaviour, recorded in TODO.md.)
    ys = run(landing_project(tmp_path / "p", start_y=10.5, gravity=3), 16)
    assert ys[-1] == FLOOR_TOP - 30, ys


def test_never_inside_the_floor_on_the_way_down(tmp_path):
    ys = run(landing_project(tmp_path / "p", start_y=96.25), 60)
    assert max(ys) <= FLOOR_TOP - 30, ys


def test_rising_into_a_ceiling_stops_touching_it(tmp_path):
    # Gravity pointing up (90): the box top (y + 1) meets the ceiling's bottom edge at 32, so y 31.
    root = landing_project(tmp_path / "p", start_y=80.25)
    import json
    pj = root / "project.json"
    data = json.loads(pj.read_text(encoding="utf-8"))
    data["assets"]["objects"]["obj_player"]["events"]["create"]["actions"][0]["parameters"]["direction"] = "90"
    data["assets"]["rooms"]["room0"]["instances"] += [
        {"object_name": "obj_floor", "x": x, "y": 0, "rotation": 0, "scale_x": 1.0, "scale_y": 1.0,
         "visible": True} for x in (0, 32, 64, 96, 128)]
    pj.write_text(json.dumps(data), encoding="utf-8")
    ys = run(root, 40)
    assert ys[-1] == 31, ys


# --------------------------------------------------------------------------- Kivy (Android/iOS)

def _kivy_compare(project_root, steps):
    pytest.importorskip("kivy")
    import compare_kivy_desktop as trace
    try:
        return trace.compare(str(project_root), steps)
    except trace.KivyUnavailable as exc:
        pytest.skip(f"real Kivy cannot run here: {exc}")


@pytest.mark.parametrize("start_y", [96.25, 127.5])
def test_kivy_lands_where_the_desktop_lands(tmp_path, start_y):
    assert _kivy_compare(landing_project(tmp_path / "p", start_y=start_y), 40) is None


def test_kivy_scene_finishes_the_slide():
    """Pin the generated slide's last step (runs without Kivy)."""
    src = (REPO / "export" / "Kivy" / "kivy_exporter.py").read_text(encoding="utf-8")
    body = src[src.index("    def _slide_axis_to_contact(self, axis, delta):"):src.index("    def _fire_blocked_collision")]
    assert "self._finish_slide(axis, step * rest)" in body
    assert "def _finish_slide(self, axis, delta):" in body


def test_kivy_keeps_an_empty_collision_event(tmp_path):
    """An empty collision event is what makes a solid block the pair. The Kivy export used to skip
    events with no actions, so the raycast examples' player (empty wall events) and this test's
    player went straight through solids on Android/iOS."""
    import compare_kivy_desktop as trace
    root = landing_project(tmp_path / "p")
    game, _ = trace.export_kivy(str(root))
    src = (Path(game) / "objects" / "obj_player.py").read_text(encoding="utf-8")
    assert "def on_collision_obj_floor" in src, src


# --------------------------------------------------------------------------- HTML5 (plan C2)

def _browser_ok():
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from test_web_app_browser import _browser_ok as ok
        return ok()
    except Exception:
        return False


_HTML5_RUN = """([steps, y]) => {
  const g = window.game;
  g.running = false;                                   // stop the page's own loop; step by hand
  const p = g.currentRoom.instances.find(i => i.name === 'obj_player');
  p.y = y; p._vspeed = 0; p._hspeed = 0;               // undo the steps the page ran before we stopped it
  const ys = [];
  for (let i = 0; i < steps; i++) { g._logicStep(); ys.push(p.y); }
  return ys;
}"""


def _html5_ys(root, out, steps, start_y):
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(REPO))
    from export.HTML5.html5_exporter import HTML5Exporter
    assert HTML5Exporter().export(root, out, {"language": "en"})
    page_file = next(out.glob("*.html"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(page_file.as_uri())
        page.wait_for_function("window.game && window.game.currentRoom", timeout=30000)
        ys = page.evaluate(_HTML5_RUN, [steps, start_y])
        browser.close()
    return ys


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
@pytest.mark.parametrize("start_y", [96.25, 127.5])
def test_html5_the_box_rests_exactly_on_the_floor(tmp_path, start_y):
    ys = _html5_ys(landing_project(tmp_path / "p", start_y=start_y), tmp_path / "out", 60, start_y)
    assert ys[-1] == FLOOR_TOP - 30, ys
    assert max(ys) <= FLOOR_TOP - 30, ys


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_html5_a_fast_fall_lands_touching_not_short(tmp_path):
    # All-or-nothing used to stop this faller up to its whole vspeed above the floor.
    ys = _html5_ys(landing_project(tmp_path / "p", start_y=10.5, gravity=3), tmp_path / "out", 16, 10.5)
    assert ys[-1] == FLOOR_TOP - 30, ys


def test_html5_engine_slides_a_blocked_vertical_move():
    """CI has no browser: pin the slide in the source."""
    engine = (REPO / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    assert "this._slideYToContact(newY - this.y, game);" in engine
    body = engine[engine.index("    _slideYToContact(delta, game) {"):]
    body = body[:body.index("\n    }\n")]
    assert "theirs.y - (mine.y + mine.height)" in body      # lands touching, not a pixel short
