"""Outside Room places the picture by the sprite's origin in HTML5 too.

The desktop (`runtime/collision.py` check_outside_room_events) and Kivy test
the box at x - origin_x / y - origin_y. HTML5's engine.js used the raw x/y, so a
centred sprite's Outside Room fired half a sprite late on one side and half a
sprite early on the other in a browser (TODO.md, Export, found 2026-12-26).

A 20x20 ball with origin (10, 10) in a 200x100 room, its picture spanning
x-10 .. x+10. It counts the steps Outside Room fires in global.outs.
"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_intersect_boundary import (  # noqa: E402
    REPO, _browser_ok, act, ball_project)

ENGINE = REPO / "export" / "HTML5" / "templates" / "engine.js"

COUNT_OUTS = {"outside_room": {"actions": [
    act("set_variable", variable="outs", value=1, scope="global", relative=True)]}}

_HTML5_RUN = """([x, y]) => {
  const g = window.game;
  g.running = false;
  const ball = g.currentRoom.instances.find(i => i.name === 'obj_ball');
  ball.x = x; ball.y = y;
  g.globalVariables.outs = 0;
  g._logicStep();
  return g.globalVariables.outs || 0;
}"""

# (x, y, wholly outside?) for the centred ball: the picture is x-10 .. x+10.
CASES = [
    (-5, 40, False),    # picture -15..5: still partly inside (raw x would say -5+20 = 15, inside too)
    (-11, 40, True),    # picture -21..-1: wholly off the left (raw x: -11..9, inside -> no event)
    (205, 40, False),   # picture 195..215: partly inside   (raw x: 205 > 200 -> fired early)
    (211, 40, True),    # picture 201..221: wholly off the right
    (100, -11, True),   # picture top -21..-1: wholly above (raw y: -11..9, inside)
    (100, 105, False),  # picture 95..115: partly inside    (raw y: 105 > 100 -> fired early)
]


def _html5_outs(project_root, out, cases):
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(REPO))
    from export.HTML5.html5_exporter import HTML5Exporter
    assert HTML5Exporter().export(project_root, out, {"language": "en"})
    page_file = next(out.glob("*.html"))
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(page_file.as_uri())
        page.wait_for_function("window.game && window.game.currentRoom", timeout=30000)
        for x, y, _ in cases:
            results.append(page.evaluate(_HTML5_RUN, [x, y]))
        browser.close()
    return results


def _desktop_outs(root):
    """One real desktop step; how many times Outside Room fired."""
    import pygame
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(root / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None

    class Clock:
        def tick(self, fps=0):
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
    return runner.global_variables.get("outs", 0)


def _placed(root, name, x, y):
    project = ball_project(root, x=x, hspeed=0, origin=(10, 10), events=COUNT_OUTS)
    data = (project / "project.json").read_text(encoding="utf-8")
    assert '"y": 40' in data
    (project / "project.json").write_text(data.replace('"y": 40', f'"y": {y}'), encoding="utf-8")
    return project


def test_the_cases_are_the_desktop_answers(tmp_path):
    """The reference HTML5 must match: the desktop's own answer for each case."""
    got = [_desktop_outs(_placed(tmp_path / f"p{i}", "b", x, y)) for i, (x, y, _) in enumerate(CASES)]
    assert got == [1 if outside else 0 for _, _, outside in CASES], got


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_html5_outside_room_places_the_box_by_the_origin(tmp_path):
    root = ball_project(tmp_path / "p", x=100, hspeed=0, origin=(10, 10), events=COUNT_OUTS)
    got = _html5_outs(root, tmp_path / "out", CASES)
    assert got == [1 if outside else 0 for _, _, outside in CASES], got


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_html5_outside_room_unchanged_for_a_top_left_origin(tmp_path):
    # Origin (0, 0): the picture is x..x+20, as before the fix.
    cases = [(-19, 40, False), (-21, 40, True), (200, 40, False), (201, 40, True)]
    root = ball_project(tmp_path / "p", x=100, hspeed=0, origin=(0, 0), events=COUNT_OUTS)
    got = _html5_outs(root, tmp_path / "out", cases)
    assert got == [1 if outside else 0 for _, _, outside in cases], got


def test_html5_engine_outside_room_uses_the_origin():
    """CI has no browser: pin the check's shape in the source."""
    engine = ENGINE.read_text(encoding="utf-8")
    start = engine.index("// 5b. outside_room")
    block = engine[start:engine.index("// 6. Collision events", start)]
    assert re.search(r"const left = inst\.x - \(inst\.spriteInfo \? \(inst\.spriteInfo\.origin_x", block)
    assert re.search(r"const top = inst\.y - \(inst\.spriteInfo \? \(inst\.spriteInfo\.origin_y", block)
    assert "left + w < 0 || left > this.width" in block
    assert "top + h < 0 || top > this.height" in block
    assert "inst.x + w < 0" not in block and "inst.y + h < 0" not in block
