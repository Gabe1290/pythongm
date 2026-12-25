#!/usr/bin/env python3
"""The examples whose sprite-less controller reads every click use the Global
Mouse event (2026-12-24).

Since the mouse events follow GameMaker's rule, Mouse <Left Button> runs only
while the cursor is over the instance's sprite -- and an instance with no
sprite is never under the cursor. match3_1-3's obj_GridManager has no sprite
and works out the tile from mouse_x / mouse_y, so it must use Global Mouse
<Left Button> (mouse_left_global_press). These tests click through the real
game loop (pygame.event.post -> handle_events -> handle_mouse_press)."""

import json
from pathlib import Path

import pytest

from conftest import skip_without_pygame

pytestmark = skip_without_pygame

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("name", ["match3_1", "match3_2", "match3_3", "fichier_1"])
def test_the_controller_uses_the_global_event(name):
    data = json.loads((ROOT / "examples" / name / "project.json").read_text(encoding="utf-8"))
    for obj_name, obj in data["assets"]["objects"].items():
        ev = obj.get("events", {})
        if any(k.startswith("mouse") for k in ev):
            assert not obj.get("sprite"), obj_name
            assert "mouse_left_global_press" in ev and "mouse_left_press" not in ev, obj_name


def _click_grid(rename_to=None):
    """Run match3_1, click the middle of the top-left tile, return the grid
    manager's selection. rename_to: move the click handler to that key first."""
    import pygame
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(ROOT / "examples" / "match3_1" / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None
    seen = {}

    class _Clock:
        frames = 0

        def tick(self, fps=0):
            _Clock.frames += 1
            f = _Clock.frames
            room = runner.current_room
            grid = next((i for i in room.instances if i.object_name == "obj_GridManager"), None) if room else None
            if f == 3 and grid is not None:
                ev = grid.object_data["events"]
                if rename_to:
                    ev[rename_to] = ev.pop("mouse_left_global_press")
                    grid._mouse_handlers_cache = None
                pos = (int(grid.ox + grid.tile // 2), int(grid.oy + grid.tile // 2))
                pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
                pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))
            if f == 6:
                seen["sel"] = getattr(grid, "sel", "missing")
                runner.running = False
            return 0

        def get_fps(self):
            return 60.0

    real = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        runner.run()
    finally:
        pygame.time.Clock = real
    return seen.get("sel", "not reached")


def test_a_real_click_selects_a_tile():
    assert _click_grid() == (0, 0)


def test_the_instance_event_would_not_reach_a_spriteless_controller():
    """Why the examples moved: the same click on Mouse <Left Button>."""
    assert _click_grid(rename_to="mouse_left_press") is None
