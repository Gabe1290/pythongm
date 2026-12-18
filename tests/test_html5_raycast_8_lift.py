"""raycast_8's lift in the HTML5 export (docs/RAYCAST_ELEVATORS_PLAN.md, E7).

Exports the real sample and rides the lift in headless Chromium where Playwright is installed (the
dev box; skipped in CI): key 2 from the open ground-floor cabin takes the player to the second-floor
room, the view equals the cabin floor on every logic step of the ride, the doors open on arrival,
and key 0 brings the player back down. The automatic departure fires once per visit (a jump fired
from a Step event runs one Step in the new room before the arrival in the browser: the sample's
"has ridden" flag must survive it).
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_html5_raycast_stairs import needs_browser, _page  # noqa: E402

SAMPLE = ROOT / "examples" / "raycast_8"

RECORD = """() => {
    window.__ride = [];
    registerFrameUpdate(g => {
        const r = g.currentRoom, gl = g.globalVariables;
        const cam = r.instances.find(i => (i.object_name || i.name) === 'obj_person');
        const doors = r.instances.filter(i => (i.object_name || i.name).startsWith('obj_lift_door')
                                         && !i.toDestroy).length;
        window.__ride.push([r.name, gl.lift_z, gl.lift_target, r._raycastEyeFloor,
                            cam ? cam.raycast_floor_z : null, doors]);
    }, 'after_collision');
}"""
INTO_CABIN = """() => { const p = window.game.currentRoom.instances.find(
    i => (i.object_name || i.name) === 'obj_person'); p.x = 232; p.y = 236.8; p.facing_angle = 90; }"""


def _wait_for(pg, room, z, timeout=15000):
    pg.wait_for_function(f"""() => window.game.currentRoom.name === '{room}'
        && window.game.globalVariables.lift_z === {z}
        && window.game.globalVariables.lift_target === {z}""", timeout=timeout)


@needs_browser
def test_riding_the_lift_up_and_down_in_the_browser(tmp_path):
    with _page(SAMPLE, tmp_path) as pg:
        pg.evaluate(RECORD)
        pg.evaluate(INTO_CABIN)
        pg.keyboard.press("2")
        _wait_for(pg, "room2", 128)
        pg.wait_for_timeout(200)
        pg.keyboard.press("0")
        _wait_for(pg, "room0", 0)
        pg.wait_for_timeout(200)
        ride = pg.evaluate("() => window.__ride")
    rooms = [r[0] for r in ride]
    visits = [rooms[0]] + [b for a, b in zip(rooms, rooms[1:]) if a != b]
    assert visits == ["room0", "room2", "room0"]
    moving = [r for r in ride if r[1] != r[2]]
    assert len(moving) > 200
    bad = [r for r in moving if not (r[3] == r[1] == r[4])]
    assert not bad, (len(bad), bad[:6])            # the view rides the cabin floor
    assert all(r[5] == 0 for r in ride[-5:])                     # doors open at the end
    assert any(r[0] == "room2" and r[1] == 128 and r[5] == 0 for r in ride)


@needs_browser
def test_the_automatic_departure_fires_once_in_the_browser(tmp_path):
    with _page(SAMPLE, tmp_path) as pg:
        pg.evaluate(RECORD)
        pg.evaluate(INTO_CABIN)
        _wait_for(pg, "room1", 64)
        pg.wait_for_timeout(4000)                                # two more "2 s" waits
        ride = pg.evaluate("() => window.__ride")
    rooms = [r[0] for r in ride]
    visits = [rooms[0]] + [b for a, b in zip(rooms, rooms[1:]) if a != b]
    assert visits == ["room0", "room1"]
