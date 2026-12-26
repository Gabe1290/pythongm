"""Intersect Boundary (docs/FOLLOWUPS_2026-12-26_PLAN.md B0-B3).

The event fires on the step an instance's picture starts crossing a room edge
(part inside, part outside), and not again until the picture has been wholly
inside or wholly outside for a step. These tests run the plan's test project
through the real desktop GameRunner.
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


def ball_project(root, x=150, hspeed=4, origin=(0, 0), events=None):
    """The B0 test project: a 20x20 ball in a 200x100 room whose Intersect
    Boundary event reverses it and counts the hit in global.hits."""
    p = Project(root, "intersect", 200, 100)
    p.sprite("spr_ball", "circle", 20, 20, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=origin[0], origin_y=origin[1])
    if events is None:
        events = {
            "create": {"actions": [act("set_hspeed", speed=hspeed)]},
            "intersect_boundary": {"actions": [
                act("reverse_horizontal"),
                act("set_variable", variable="hits", value=1, scope="global", relative=True)]},
        }
    p.obj("obj_ball", "spr_ball", events)
    p.room("room0", 200, 100, [("obj_ball", x, 40)])
    p.save()
    return root


def run(project_root, frames):
    """Real game loop, fake clock; records (frame, ball x, global.hits) per frame."""
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(project_root / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None
    trace = []

    class Clock:
        def tick(self, fps=0):
            balls = [i for i in runner.current_room.instances if i.object_name == "obj_ball"]
            trace.append((len(trace) + 1, balls[0].x if balls else None,
                          runner.global_variables.get("hits", 0)))
            if len(trace) >= frames:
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
    return trace


def test_fires_once_at_the_right_edge_and_the_ball_comes_back(tmp_path):
    trace = run(ball_project(tmp_path / "p"), 20)
    hits = [h for _, _, h in trace]
    assert hits[-1] == 1, trace
    xs = [x for _, x, _ in trace]
    # The right edge passed 200 (x > 180), then the ball turned round and is travelling left.
    assert max(xs) > 180 and xs[-1] < max(xs), trace
    # Fired on exactly one step, never repeated while the ball was still on the edge.
    assert sum(1 for a, b in zip(hits, hits[1:]) if b != a) == 1, trace


def test_bounces_between_both_walls_one_hit_each(tmp_path):
    # Right wall at ~step 9, left wall at ~step 55 (180 px back at 4 px a step): two hits.
    trace = run(ball_project(tmp_path / "p"), 70)
    assert trace[-1][2] == 2, trace
    assert min(x for _, x, _ in trace) < 0, trace     # it reached the left wall


def test_does_not_fire_while_wholly_inside(tmp_path):
    trace = run(ball_project(tmp_path / "p", x=90, hspeed=1), 30)
    assert all(h == 0 for _, _, h in trace), trace


def test_does_not_fire_again_while_wholly_outside(tmp_path):
    # Starts crossing the right edge and keeps going right (no reverse): one hit, then nothing
    # once it is wholly outside.
    events = {"create": {"actions": [act("set_hspeed", speed=4)]},
              "intersect_boundary": {"actions": [
                  act("set_variable", variable="hits", value=1, scope="global", relative=True)]}}
    trace = run(ball_project(tmp_path / "p", x=170, events=events), 30)
    assert trace[-1][2] == 1, trace
    assert trace[-1][1] > 200, trace


def test_the_box_is_placed_by_the_origin(tmp_path):
    # A centred ball (origin 10, 10) at x 5 has its picture at -5..15: crossing the left edge.
    # With the origin ignored the picture would be 5..25, wholly inside, and nothing would fire.
    events = {"intersect_boundary": {"actions": [
        act("set_variable", variable="hits", value=1, scope="global", relative=True)]}}
    trace = run(ball_project(tmp_path / "p", x=5, origin=(10, 10), events=events), 5)
    assert trace[-1][2] == 1, trace


# --------------------------------------------------------------------------- HTML5 (plan B2)

def _browser_ok():
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from test_web_app_browser import _browser_ok as ok
        return ok()
    except Exception:
        return False


_HTML5_RUN = """([x, steps]) => {
  const g = window.game;
  g.running = false;                                   // stop the page's own loop; step by hand
  const ball = g.currentRoom.instances.find(i => i.name === 'obj_ball');
  ball.x = x; ball._crossingBoundary = false;
  g.globalVariables.hits = 0;
  const trace = [];
  for (let i = 0; i < steps; i++) {
    g._logicStep();
    trace.push([ball.x, g.globalVariables.hits || 0]);
  }
  return trace;
}"""


def _html5_trace(project_root, out, x, steps):
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(REPO))
    from export.HTML5.html5_exporter import HTML5Exporter
    assert HTML5Exporter().export(project_root, out, {"language": "en"})
    page_file = next(out.glob("*.html"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(page_file.as_uri())
        page.wait_for_function("window.game && window.game.currentRoom", timeout=30000)
        trace = page.evaluate(_HTML5_RUN, [x, steps])
        browser.close()
    return trace


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_html5_bounces_between_both_walls_one_hit_each(tmp_path):
    trace = _html5_trace(ball_project(tmp_path / "p"), tmp_path / "out", 150, 70)
    hits = [h for _, h in trace]
    assert hits[-1] == 2, trace
    assert sum(1 for a, b in zip(hits, hits[1:]) if b != a) == 2, trace
    assert min(x for x, _ in trace) < 0 and max(x for x, _ in trace) > 180, trace


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_html5_the_box_is_placed_by_the_origin(tmp_path):
    events = {"intersect_boundary": {"actions": [
        act("set_variable", variable="hits", value=1, scope="global", relative=True)]}}
    trace = _html5_trace(ball_project(tmp_path / "p", x=5, origin=(10, 10), events=events),
                         tmp_path / "out", 5, 5)
    assert trace[-1][1] == 1, trace


def test_html5_engine_has_the_check_next_to_outside_room():
    """CI has no browser: pin the HTML5 check's shape in the source."""
    engine = (REPO / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    start = engine.index("// 5a. intersect_boundary")
    block = engine[start:engine.index("// 5b. outside_room", start)]
    assert "inst.events.intersect_boundary" in block
    assert "crossing && !wasCrossing" in block          # once per crossing
    assert "origin_x" in block and "origin_y" in block  # the box is placed by the origin


# --------------------------------------------------------------------------- Kivy (plan B3)

def _kivy_compare(project_root, steps):
    pytest.importorskip("kivy")
    import compare_kivy_desktop as trace
    try:
        return trace.compare(str(project_root), steps)
    except trace.KivyUnavailable as exc:
        pytest.skip(f"real Kivy cannot run here: {exc}")


def test_kivy_bounces_on_the_same_steps_as_the_desktop(tmp_path):
    # Two walls, 70 steps: any missing, late or repeated bounce changes the ball's x on some step.
    assert _kivy_compare(ball_project(tmp_path / "p"), 70) is None


def test_kivy_places_the_box_by_the_origin_like_the_desktop(tmp_path):
    # Centred ball starting just inside the right wall: the bounce happens one step earlier
    # with the origin than without it.
    assert _kivy_compare(ball_project(tmp_path / "p", x=176, origin=(10, 10)), 40) is None


def test_kivy_fires_once_per_crossing_like_the_desktop(tmp_path):
    # No reverse: the ball crosses the right edge over several steps, and each firing nudges it
    # 1 px back. Firing on every crossing step (instead of once) shows up as a different x.
    events = {"create": {"actions": [act("set_hspeed", speed=4)]},
              "intersect_boundary": {"actions": [
                  act("set_variable", variable="x", value=-1, scope="self", relative=True)]}}
    assert _kivy_compare(ball_project(tmp_path / "p", x=170, events=events), 20) is None


def test_kivy_scene_has_the_check_before_outside_room():
    """Pin the generated check's shape (runs without Kivy)."""
    src = (REPO / "export" / "Kivy" / "kivy_exporter.py").read_text(encoding="utf-8")
    start = src.index("# 6b1. INTERSECT BOUNDARY")
    block = src[start:src.index("# 6b2. OUTSIDE ROOM", start)]
    assert "on_intersect_boundary" in block
    assert "crossing and not was_crossing" in block
