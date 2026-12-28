"""What happens to an instance left resting on a floor with gravity on.

Documented (not changed) on 2026-12-28 -- wiki Tutorial-Platformer "Troubleshooting"
in every language, and TODO.md "Export". A blocked move does not reset vspeed, so
gravity keeps adding to it; once vspeed is larger than the floor is thick, the move
tests only the far side and the instance drops through. GameMaker leaves vspeed to
the author too, so the advice is: set the vertical speed to 0 (or Stop Movement) in
the collision event with the floor. These tests keep that advice true.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from tutorial_reference_projects import Project, act  # noqa: E402

FLOOR_Y = 200          # a 64x16 solid floor at y 200..216
REST_Y = FLOOR_Y - 16  # a 16x16 ball resting on it


def _project(root, floor_event):
    p = Project(root, "fall", 200, 400)
    p.sprite("spr_ball", "rect", 16, 16, (200, 0, 0))
    p.sprite("spr_floor", "rect", 64, 16, (0, 200, 0))
    events = {"create": {"actions": [act("set_gravity", direction=270, gravity=0.5)]}}
    if floor_event is not None:
        events["collision_with_obj_floor"] = {"actions": floor_event}
    p.obj("obj_ball", "spr_ball", events)
    p.obj("obj_floor", "spr_floor", {}, solid=True)
    p.room("room0", 200, 400, [("obj_ball", 20, 100), ("obj_floor", 0, FLOOR_Y)])
    p.save()
    return root


def _ball_y(root, steps):
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(root / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None
    ys = []

    class Clock:
        def tick(self, fps=0):
            ball = [i for i in runner.current_room.instances if i.object_name == "obj_ball"][0]
            ys.append(ball.y)
            if len(ys) >= steps:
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


def test_an_empty_floor_event_lands_then_falls_through(tmp_path):
    ys = _ball_y(_project(tmp_path / "p", []), 120)
    assert REST_Y in ys[10:40], ys[:40]        # it lands and rests for a while...
    assert ys[-1] > FLOOR_Y + 16, ys[-10:]     # ...then drops through the floor


def test_vertical_speed_zero_on_the_floor_rests_for_good(tmp_path):
    ys = _ball_y(_project(tmp_path / "p", [act("set_vspeed", speed=0)]), 300)
    assert all(y == REST_Y for y in ys[30:]), ys[-10:]


def test_stop_movement_on_the_floor_rests_for_good(tmp_path):
    # The Platformer tutorial's own advice: Stop Movement in Collision with the ground.
    ys = _ball_y(_project(tmp_path / "p", [act("stop_movement")]), 300)
    assert all(y == REST_Y for y in ys[30:]), ys[-10:]


def test_no_floor_event_does_not_stop_it(tmp_path):
    # A solid object stops a mover only when the mover has a collision event for it.
    ys = _ball_y(_project(tmp_path / "p", None), 60)
    assert ys[-1] > FLOOR_Y + 16, ys[-10:]
