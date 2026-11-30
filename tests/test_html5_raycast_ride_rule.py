"""The ride rule in the HTML5 export (docs/RAYCAST_ELEVATORS_PLAN.md, E2).

Mirror of climbing.py's rule (tests/test_raycast_ride_rule.py): a floor moving under a standing camera
carries the view with it, every logic step; stepping onto a step still eases. The browser half runs
the exported engine in headless Chromium where Playwright is installed (the dev box; skipped in CI);
the structural half runs everywhere.
"""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

JS = (ROOT / "extensions" / "raycast_2_5d" / "export_html5.js").read_text(encoding="utf-8")


def test_the_port_has_the_rule_with_the_same_three_conditions():
    body = re.search(r"function raycastClimbAfter\(game\) \{(.*?)\n\}\n", JS, re.S).group(1)
    assert "room._raycastRidePrev = [cellKey, target];" in body
    rule = re.search(r"if \(target !== ridePrev\[1\] && (.*?)\) \{", body).group(1)
    assert "prevNow === target" in rule and "Math.abs(target - ridePrev[1]) <= maxStep" in rule
    # the rule runs before the easing, like climbing.py
    assert body.index("_raycastRidePrev = [") < body.index("RAYCAST_CLIMB_SPEED")


from test_html5_raycast_stairs import needs_browser, _page, _climb_project  # noqa: E402


def _ride_in_browser(tmp_path, start, speed, steps_):
    cells = {(2, 7): start, (3, 7): start}
    with _page(_climb_project(tmp_path, cells), tmp_path) as pg:
        return pg.evaluate("""([speed, n]) => new Promise(done => {
            const out = [];
            const plat = () => window.game.currentRoom.instances.filter(
                i => i.raycast_floor_height !== undefined && i.raycast_floor_height !== null);
            registerFrameUpdate(g => {
                if (out.length >= n) return;
                for (const p of plat()) p.raycast_floor_height = Math.max(0, p.raycast_floor_height + speed);
            });
            registerFrameUpdate(g => {
                if (out.length >= n) return;
                const cam = g.currentRoom.instances.find(i => (i.object_name || i.name) === 'obj_person');
                out.push([cam.raycast_floor_z, g.currentRoom._raycastEyeFloor]);
                if (out.length >= n) done(out);
            }, 'after_collision');
        })""", [speed, steps_])


@needs_browser
@pytest.mark.parametrize("speed", [-1.0, -3.0, 3.0])
def test_the_view_rides_a_moving_floor_exactly_in_the_browser(tmp_path, speed):
    trace = _ride_in_browser(tmp_path, 64.0 if speed < 0 else 8.0, speed, 20)
    assert len(trace) == 20
    assert all(floor == eye for floor, eye in trace), trace
    assert trace[0][0] != trace[-1][0]
