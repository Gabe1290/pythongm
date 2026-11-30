"""The ride rule in the Kivy (Android/iOS) export (docs/RAYCAST_ELEVATORS_PLAN.md, E3).

Mirror of climbing.py's rule (tests/test_raycast_ride_rule.py): a floor moving under a standing camera
carries the view with it; stepping onto a step still eases; a step destroyed under you is a fall.
Drives the REAL generated scene code under the stub-kivy harness (runs everywhere), with the same
numbers as the desktop test.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_kivy_raycast import _stub_kivy_env, _scene_class  # noqa: E402
from test_kivy_raycast_stairs import exported, _stairs_scene, _tick  # noqa: E402,F401


def _ride(exported, start, speed, frames, dx=0.0):
    with _stub_kivy_env(exported):
        scene, cam = _stairs_scene(_scene_class(exported), {(2, 7): start, (3, 7): start})
        plat = [i for i in scene.instances if getattr(i, "raycast_floor_height", None) is not None]
        _tick(scene, cam)
        out = []
        for _ in range(frames):
            for p in plat:
                p.raycast_floor_height = max(0.0, p.raycast_floor_height + speed)
            _tick(scene, cam, dx=dx)
            out.append((cam.raycast_floor_z, scene._raycast_eye_floor))
        return out


@pytest.mark.parametrize("speed", [-1.0, -3.0, -12.0, 1.0, 3.0, 12.0])
def test_the_view_rides_a_moving_floor_exactly_in_kivy(exported, speed):
    trace = _ride(exported, 64.0 if speed < 0 else 8.0, speed, 4 if abs(speed) == 12 else 30)
    assert all(floor == eye for floor, eye in trace), trace
    assert trace[0][0] != trace[-1][0]


def test_walking_across_the_moving_cabin_keeps_riding_in_kivy(exported):
    trace = _ride(exported, 64.0, -1.0, 20, dx=2.0)
    assert all(floor == eye for floor, eye in trace), trace


def test_a_step_destroyed_under_you_is_a_fall_in_kivy(exported):
    from extensions.raycast_2_5d.climbing import FALL_GRAVITY
    with _stub_kivy_env(exported):
        scene, cam = _stairs_scene(_scene_class(exported), {(2, 7): 32.0})
        _tick(scene, cam)
        scene.instances = [i for i in scene.instances
                           if getattr(i, "raycast_floor_height", None) is None]
        _tick(scene, cam)
        assert scene._raycast_eye_floor == pytest.approx(32.0 - FALL_GRAVITY)


def test_stepping_onto_a_step_still_eases_in_kivy(exported):
    with _stub_kivy_env(exported):
        scene, cam = _stairs_scene(_scene_class(exported), {(3, 7): 8.0})
        _tick(scene, cam)
        _tick(scene, cam, dx=16)
        assert scene._raycast_eye_floor == 2.0
