"""The ride rule (docs/RAYCAST_ELEVATORS_PLAN.md, G1 / E1).

When the floor under a standing camera moves (a lift), the view moves with it, every frame. Without
the rule the view EASES toward the floor -- exact going up only up to CLIMB_SPEED px a frame, and
going down it falls with gravity that resets each time it catches the floor, so it bobs behind a
descending floor. Stepping onto a step, walking off a ledge and a floor that jumps by more than
max_step at once (a step destroyed under you) still ease exactly as before.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from conftest import skip_without_pygame  # noqa: E402

pytestmark = skip_without_pygame

from test_raycast_climbing import _scene, _move, CELL  # noqa: E402
from extensions.raycast_2_5d.climbing import CLIMB_SPEED, FALL_GRAVITY  # noqa: E402
from extensions.raycast_2_5d.state import raycast_state  # noqa: E402


def _platform(room, cells):
    return [i for i in room.instances
            if getattr(i, "raycast_floor_height", None) is not None
            and (i.x // CELL, i.y // CELL) in cells]


def _ride(start, speed, frames, walk=(0, 0), cells=((2, 7), (3, 7))):
    """The camera stands on a 2-cell platform at `start` px that moves `speed` px a frame.
    Returns [(floor, eye)] per frame."""
    runner, room, cam = _scene({c: start for c in cells})
    st = raycast_state(room)
    plat = _platform(room, set(cells))
    _move(runner, cam, 0, 0)
    out = []
    for _ in range(frames):
        for p in plat:
            p.raycast_floor_height = max(0.0, p.raycast_floor_height + speed)
        _move(runner, cam, *walk)
        out.append((cam.raycast_floor_z, st["eye_floor"]))
    return out


@pytest.mark.parametrize("speed", [-1.0, -3.0, -12.0, 1.0, 3.0, 12.0])
def test_the_view_rides_a_moving_floor_exactly(speed):
    trace = _ride(64.0 if speed < 0 else 8.0, speed, 4 if abs(speed) == 12 else 30)
    assert all(floor == eye for floor, eye in trace), trace
    assert trace[0][0] != trace[-1][0]                          # it did move


def test_walking_across_the_moving_cabin_keeps_riding():
    trace = _ride(64.0, -1.0, 20, walk=(2, 0))                  # 2 px a frame, from cell 2 into 3
    assert all(floor == eye for floor, eye in trace), trace


def test_without_the_rule_the_view_would_bob_behind_a_floor_going_down():
    """What the rule fixes, worked through with the easing alone: a fall that resets."""
    cur, vz, floor, lags = 64.0, 0.0, 64.0, []
    for _ in range(12):
        floor -= 1.0
        vz += FALL_GRAVITY
        cur = max(floor, cur - vz)
        if cur == floor:
            vz = 0.0
        lags.append(round(cur - floor, 3))
    assert max(lags) > 0                                        # the bob the rule removes


def test_stepping_onto_a_step_still_eases():
    runner, room, cam = _scene({(2, 7): 8.0, (3, 7): 16.0})
    st = raycast_state(room)
    _move(runner, cam, 0, 0)
    _move(runner, cam, 16, 0)
    assert st["eye_floor"] == 8.0 + CLIMB_SPEED


def test_a_step_destroyed_under_you_is_a_fall_not_a_ride():
    runner, room, cam = _scene({(2, 7): 32.0})
    st = raycast_state(room)
    _move(runner, cam, 0, 0)
    room.instances.remove(_platform(room, {(2, 7)})[0])
    _move(runner, cam, 0, 0)
    assert st["eye_floor"] == pytest.approx(32.0 - FALL_GRAVITY)
