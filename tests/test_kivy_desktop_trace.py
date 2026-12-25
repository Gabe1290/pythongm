"""The desktop engine and the Kivy export put every instance in the same place (docs/KIVY_ORIGIN_SCALE_PLAN.md).

tools/compare_kivy_desktop.py runs a room on the real desktop GameRunner and its generated Kivy export
under real Kivy (a subprocess; skipped where Kivy or a GL context is missing), and compares, step by step,
each instance's author position and where its picture is drawn.

The differences the plan's units remove are pinned as STRICT expected failures naming the unit: when the
unit lands the test passes, strict xfail turns that into a failure, and the unit removes the marker.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import compare_kivy_desktop as trace  # noqa: E402
from tutorial_reference_projects import Project  # noqa: E402


def _compare(example, steps):
    pytest.importorskip("kivy")
    try:
        return trace.compare(str(example), steps)
    except trace.KivyUnavailable as exc:
        pytest.skip(f"real Kivy cannot run here: {exc}")


def _centred_origin_project(root):
    """One 32x32 sprite with its origin in the middle, one instance of it at (100, 100); the room's
    grid is the sprite's size, so only the origin can make the two sides disagree."""
    p = Project(root, "centred_origin", 320, 240)
    p.sprite("spr_ball", "circle", 32, 32, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=16, origin_y=16)
    p.obj("obj_ball", "spr_ball")
    p.room("room0", 320, 240, [("obj_ball", 100, 100)])
    p.save()
    return root


def test_first_difference_finds_a_moved_picture():
    desktop = [[["a", 1.0, 2.0, 1.0, 2.0]]]
    assert trace.first_difference(desktop, [[["a", 1.0, 2.0, 1.0, 2.0]]]) is None
    assert trace.first_difference(desktop, [[["a", 1.0, 2.0, 1.0, 3.0]]]) == (
        0, "a", [(1.0, 2.0, 1.0, 2.0)], [(1.0, 2.0, 1.0, 3.0)])
    assert trace.first_difference(desktop, [[["a", 1.0, 2.0]]]) is not None     # drawn on one side only
    assert trace.first_difference(desktop, [[]]) is not None                    # missing on one side


def test_maze_1_agrees_step_by_step():
    """Top-left origins, every sprite the grid's size, a moving monster: the regression guard."""
    assert _compare("maze_1", 30) is None


def test_plateforme_3_places_every_instance_where_the_desktop_does():
    """Sprites of three sizes on a 16 px grid (K2: room placement used the grid size, not the sprite's
    height, so every 32x16 piece was drawn 16 px low). Room entry only: from step 1 the two engines'
    gravity differs (the desktop lets the falling player sink 1.5 px into the floor, Kivy stops it on
    top; TODO.md), which has nothing to do with where things are placed."""
    assert _compare("plateforme_3", 0) is None


@pytest.mark.xfail(strict=True, reason="K3: Kivy ignores the sprite origin")
def test_a_centred_origin_is_drawn_where_the_desktop_draws_it(tmp_path):
    assert _compare(_centred_origin_project(tmp_path / "p"), 3) is None
