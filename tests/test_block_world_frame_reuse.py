"""The Block World renderer reuses an unchanged frame (docs/BLOCK_WORLD_SPEED_PLAN_2026-12.md, S2).

Two halves, both needed: while nothing the picture depends on has changed, the second frame
is copied rather than drawn (the speed); and a change to ANY input draws it again (else a
stale picture stays on screen). Each part of the key is changed on its own below, and every
frame is compared with a fresh render that has no kept frame to fall back on.
"""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from conftest import skip_without_pygame

pytestmark = skip_without_pygame

import pygame  # noqa: E402
pygame.init()
pygame.display.set_mode((1, 1))

from runtime.game_runner import GameRoom, GameInstance  # noqa: E402
from extensions.block_world import renderer  # noqa: E402
from extensions.block_world.state import (  # noqa: E402
    block_world_state, remove_block, set_block)

W, H, CELL = 320, 240, 32


def _world():
    room = GameRoom("reuse", {"width": 32 * CELL, "height": 32 * CELL}, action_executor=None)
    cam = GameInstance("obj_person", 48.0, 48.0, {}, action_executor=None)
    cam._cached_object_data = {"solid": False}
    cam._cached_width = cam._cached_height = CELL
    cam.facing_angle = 0.0
    room.instances.append(cam)
    block_world_state(room)["camera"].update({
        "enabled": True, "camera_object": "obj_person", "cell_size": CELL,
        "z_layer": 0, "fov": 66, "render_distance": 8, "columns": 40,
        "wall_textured": False, "wall_color": "#ff0000",
        "floor_color": "#3a2f1c", "ceiling_color": "#87CEEB", "eye_height": 1.5,
    })
    for y in range(0, 6):
        set_block(room, 5, y, 0, "stone")
    set_block(room, 4, 1, 1, "stone")
    return room, cam


def _frame(room):
    screen = pygame.Surface((W, H))
    screen.fill((1, 2, 3))   # what the screen held before must not matter
    renderer.render_block_world_view(room, screen)
    return pygame.image.tobytes(screen, "RGB")


def _fresh(room):
    st = block_world_state(room)
    kept = st.pop("_kept_frame", None)
    try:
        return _frame(room)
    finally:
        if kept is not None:
            st["_kept_frame"] = kept


@pytest.fixture
def draws(monkeypatch):
    calls = []
    real = renderer._draw_wall_strip
    monkeypatch.setattr(renderer, "_draw_wall_strip",
                        lambda *a, **k: (calls.append(1), real(*a, **k)))
    return calls


def test_an_unchanged_frame_is_copied_not_drawn(draws):
    room, _ = _world()
    first = _frame(room)
    assert draws, "the scene draws walls"
    draws.clear()
    assert _frame(room) == first
    assert not draws


def _move_x(room, cam):
    cam.x += 7


def _move_y(room, cam):
    cam.y += 5


def _turn(room, cam):
    cam.facing_angle = 20.0


def _resize_sprite(room, cam):
    cam._cached_width = 16


def _taller_sprite(room, cam):
    cam._cached_height = 16


def _pitch(room, cam):
    block_world_state(room)["camera"]["pitch"] = 15


def _setting(room, cam):
    block_world_state(room)["camera"]["wall_color"] = "#00ff00"


def _eye(room, cam):
    block_world_state(room)["camera"]["eye_height"] = 1.2


def _place(room, cam):
    set_block(room, 3, 1, 0, "stone")


def _remove(room, cam):
    remove_block(room, 5, 1, 0)


def _other_camera(room, cam):
    other = GameInstance("obj_person", 112.0, 80.0, {}, action_executor=None)
    other._cached_object_data = {"solid": False}
    other._cached_width = other._cached_height = CELL
    other.facing_angle = 90.0
    room.instances.remove(cam)
    room.instances.append(other)


def _seed(room, cam):
    block_world_state(room)["seed"] = 11   # chunks generate around the camera


CHANGES = [_move_x, _move_y, _turn, _resize_sprite, _taller_sprite, _pitch, _setting, _eye, _place, _remove,
           _other_camera, _seed]


@pytest.mark.parametrize("change", CHANGES, ids=[c.__name__.strip("_") for c in CHANGES])
def test_any_change_draws_the_frame_again(change):
    room, cam = _world()
    before = _frame(room)
    _frame(room)                       # the kept frame is now in use
    change(room, cam)
    after = _frame(room)
    assert after == _fresh(room)
    assert after != before, "the change must show, or this case proves nothing"


def test_a_different_screen_size_draws_again():
    room, _ = _world()
    _frame(room)
    small = pygame.Surface((W // 2, H // 2))
    renderer.render_block_world_view(room, small)
    block_world_state(room).pop("_kept_frame")
    fresh = pygame.Surface((W // 2, H // 2))
    renderer.render_block_world_view(room, fresh)
    assert pygame.image.tobytes(small, "RGB") == pygame.image.tobytes(fresh, "RGB")
