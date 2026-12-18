"""examples/maze_3 and examples/maze_4 look like maze_2 (2026-12-05): maze_2's
start screen (the title over tiled bricks; centred in maze_4's larger rooms)
and its brick tile under every level. background_main is gone from both:
no asset, no file, no reference.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SAMPLES = ROOT / "examples"
M2_START = json.loads((SAMPLES / "maze_2" / "rooms" / "room_start.json").read_text(encoding="utf-8"))["backgrounds"]


def _rooms(sample):
    """(name, room-file data, project.json entry) for every room."""
    project = json.loads((SAMPLES / sample / "project.json").read_text(encoding="utf-8"))
    for name, entry in project["assets"]["rooms"].items():
        room = json.loads((SAMPLES / sample / "rooms" / f"{name}.json").read_text(encoding="utf-8"))
        yield name, room, entry


def _visible(layers):
    return [(l["background_image"], l["tile_h"], l["tile_v"], l["stretch"], l["x"], l["y"], l["foreground"])
            for l in layers if l.get("visible")]


@pytest.mark.parametrize("sample", ["maze_3", "maze_4"])
def test_the_pictures_are_maze_2s_and_background_main_is_gone(sample):
    for name in ("background_start.png", "background_tiles.png"):
        assert (SAMPLES / sample / "backgrounds" / name).read_bytes() == \
            (SAMPLES / "maze_2" / "backgrounds" / name).read_bytes()
    assert not (SAMPLES / sample / "backgrounds" / "background_main.png").exists()
    project = json.loads((SAMPLES / sample / "project.json").read_text(encoding="utf-8"))
    assert sorted(project["assets"]["backgrounds"]) == ["background_start", "background_tiles"]
    for path in (SAMPLES / sample).rglob("*"):
        if path.suffix in (".json", ".md", ".txt"):
            assert "background_main" not in path.read_text(encoding="utf-8"), path


@pytest.mark.parametrize("sample", ["maze_3", "maze_4"])
def test_every_level_shows_the_brick_tile(sample):
    levels = 0
    for name, room, entry in _rooms(sample):
        if name == "room_start":
            continue
        levels += 1
        for data in (room, entry):
            assert _visible(data["backgrounds"]) == [("background_tiles", True, True, False, 0, 0, False)], name
            assert data["background_image"] == "background_tiles" and data["tile_horizontal"] and data["tile_vertical"]
    assert levels == {"maze_3": 5, "maze_4": 20}[sample]


@pytest.mark.parametrize("sample", ["maze_3", "maze_4"])
def test_the_start_screen_is_maze_2s_centred_in_the_room(sample):
    name, room, entry = next(r for r in _rooms(sample) if r[0] == "room_start")
    expected = _visible(M2_START)
    dx, dy = (room["width"] - 480) // 2, (room["height"] - 480) // 2
    expected[1] = expected[1][:4] + (dx, dy) + expected[1][6:]
    assert _visible(room["backgrounds"]) == _visible(entry["backgrounds"]) == expected
    assert (dx, dy) == {"maze_3": (0, 0), "maze_4": (64, 16)}[sample]
