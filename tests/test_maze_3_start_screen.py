"""examples/maze_3 opens on the same start screen as examples/maze_2 (2026-12-05):
the "Maze Game / PyGameMaker / Press < Space > to start" title over a tiled
brick background. Same pictures, same two background layers in room_start,
and the desktop engine draws the two start frames pixel for pixel alike.
maze_3 keeps its own start logic (score, lives, music, Space).
"""
import json
import os
import sys
from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SAMPLES = ROOT / "examples"


def test_the_pictures_are_maze_2s():
    for name in ("background_start.png", "background_tiles.png"):
        assert (SAMPLES / "maze_3" / "backgrounds" / name).read_bytes() == \
            (SAMPLES / "maze_2" / "backgrounds" / name).read_bytes(), name


def test_room_start_has_maze_2s_background_layers():
    layers = json.loads((SAMPLES / "maze_2" / "rooms" / "room_start.json").read_text(encoding="utf-8"))["backgrounds"]
    room = json.loads((SAMPLES / "maze_3" / "rooms" / "room_start.json").read_text(encoding="utf-8"))
    project = json.loads((SAMPLES / "maze_3" / "project.json").read_text(encoding="utf-8"))
    assert room["backgrounds"] == layers
    assert project["assets"]["rooms"]["room_start"]["backgrounds"] == layers
    tiles = project["assets"]["backgrounds"]["background_tiles"]
    assert tiles["file_path"] == "backgrounds/background_tiles.png" and (tiles["width"], tiles["height"]) == (32, 32)


def _start_frame(sample):
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(SAMPLES / sample / "project.json"))
    runner.language = "en"
    frames = []

    class _Clock:
        n = 0

        def tick(self, fps=0):
            _Clock.n += 1
            if _Clock.n == 5:
                frames.append(pygame.image.tostring(runner.screen, "RGB"))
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
    return frames[0]


def test_the_start_frames_are_identical():
    assert _start_frame("maze_3") == _start_frame("maze_2")
