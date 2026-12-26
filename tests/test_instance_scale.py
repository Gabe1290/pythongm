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
