"""examples/raycast_10 ("The Mesa" / « Le plateau »).

The committed files must match tools/gen_raycast_10_mesa.py, the west and
east staircases must be true mirrors of each other, and the level must play
through the real GameRunner: walking straight ahead the whole way climbs the
west stairs, crosses the flat top, descends the east stairs, and reaches the
goal -- one continuous up-then-down trip, with no walls anywhere near either
staircase.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from conftest import skip_without_pygame  # noqa: E402

pytestmark = skip_without_pygame

import pygame  # noqa: E402

import gen_raycast_10_mesa as gen  # noqa: E402

SAMPLE = ROOT / "examples" / "raycast_10"


def test_the_committed_files_match_the_generator():
    assert gen.check(SAMPLE) == []


def test_every_sprite_file_is_there():
    for name in gen.sprites():
        assert (SAMPLE / "sprites" / f"{name}.png").is_file(), name


def test_the_two_staircases_are_true_mirrors():
    west = [gen.WEST_STAIRS[c] for c in sorted(gen.WEST_STAIRS)]
    east = [gen.EAST_STAIRS[c] for c in sorted(gen.EAST_STAIRS, reverse=True)]
    assert west == east == [8, 16, 24]


def test_no_wall_flanks_either_staircase_or_the_mesa():
    """Every cell immediately north and south of the stairs/mesa strip, and
    every cell west/east of it up to the border, is PLAIN FLOOR -- no
    obj_wall -- which is the whole point of "free-standing"."""
    insts = gen.instances()
    walls = {(i["x"] // gen.CELL, i["y"] // gen.CELL)
             for i in insts if i["object_name"] == "obj_wall"}
    for gx in range(1, gen.SIZE_X - 1):
        for gy in (1, 2, gen.SIZE_Y - 3, gen.SIZE_Y - 2):
            assert (gx, gy) not in walls, (gx, gy)


def test_the_north_and_south_edges_of_the_mesa_block_like_a_wall():
    """The mesa's long sides have no stairs -- a single 32-px step, well
    over Max Step (12), so walking into them from the open margin refuses
    exactly like a solid wall, even though nothing is drawn there."""
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(SAMPLE / "project.json"))
    runner.language = "en"
    messages = []
    runner.show_message_dialog = lambda *a, **k: messages.append(a[0] if a else "")
    runner.process_pending_messages = lambda *a, **k: None

    def _reposition():
        room = runner.current_room
        p = next(i for i in room.instances if i.object_name == "obj_person")
        p.x, p.y = 10 * gen.CELL, 1 * gen.CELL    # north margin, facing the mesa's north edge
        p.facing_angle = 270.0                    # south

    trace = []
    state = {"f": 0}

    class _Clock:
        def tick(self, fps=0):
            f = state["f"] = state["f"] + 1
            if f == 1:
                _reposition()
            if f == 5:
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
            room = runner.current_room
            p = next((i for i in room.instances if i.object_name == "obj_person"), None)
            if p is not None:
                trace.append(p.y)
            if f >= 90 or messages:
                runner.running = False
            return 0

        def get_fps(self):
            return 30.0

    real = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        assert runner.run() is not False
    finally:
        pygame.time.Clock = real
    # Walked south from row 1 but never reached row 3 (y 96) -- the mesa's
    # edge, a step too high to climb, stopped it a cell short.
    assert trace[0] < 3 * gen.CELL
    assert max(trace) < 3 * gen.CELL
    assert messages == []


def _play(script, frames):
    from runtime.game_runner import GameRunner
    from extensions.raycast_2_5d.state import raycast_state
    runner = GameRunner(str(SAMPLE / "project.json"))
    runner.language = "en"
    messages = []
    runner.show_message_dialog = lambda *a, **k: messages.append(a[0] if a else "")
    runner.process_pending_messages = lambda *a, **k: None
    trace = []
    state = {"f": 0}

    class _Clock:
        def tick(self, fps=0):
            f = state["f"] = state["f"] + 1
            for at, kind, key in script:
                if f == at:
                    pygame.event.post(pygame.event.Event(kind, key=key))
            room = runner.current_room
            p = next((i for i in room.instances if i.object_name == "obj_person"), None)
            if p is not None:
                trace.append({"x": p.x, "z": getattr(p, "raycast_floor_z", None),
                              "eye": raycast_state(room).get("eye_floor")})
            if f >= frames or messages:
                runner.running = False
            return 0

        def get_fps(self):
            return 30.0

    real = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        assert runner.run() is not False
    finally:
        pygame.time.Clock = real
    return trace, messages


def test_walking_straight_ahead_goes_up_the_mesa_and_back_down_to_the_goal():
    trace, messages = _play([(5, pygame.KEYDOWN, pygame.K_UP)], 400)
    zs = [t["z"] for t in trace if t["z"] is not None]
    up_to = zs.index(32.0)
    # Up: 0 -> 8 -> 16 -> 24 -> 32, in that order, before the first 32.
    climbing = zs[:up_to + 1]
    assert [h for h in (8.0, 16.0, 24.0, 32.0) if h in climbing] == [8.0, 16.0, 24.0, 32.0]
    # Down: after the mesa, 24 -> 16 -> 8 -> 0 again.
    descending = zs[up_to:]
    assert 24.0 in descending and 16.0 in descending and 8.0 in descending
    assert descending[-1] == 0.0
    assert messages == ["Up the west stairs, across the mesa, down the east "
                        "stairs -- you made it!"]


def test_registered_in_the_welcome_tab_the_smoke_run_and_french():
    welcome = (ROOT / "widgets" / "welcome_tab.py").read_text(encoding="utf-8")
    assert '("examples/raycast_10", "2.5 D — Level 10")' in welcome
    smoke = (ROOT / "tools" / "smoke_run_samples.py").read_text(encoding="utf-8")
    assert '"raycast_10"' in smoke
    fr = (ROOT / "translations" / "pygm2_fr.ts").read_text(encoding="utf-8")
    assert "<source>2.5 D — Level 10</source>" in fr and "2.5 D — Niveau 10" in fr


def test_the_french_guide_has_its_accents():
    text = (SAMPLE / "README.fr.md").read_text(encoding="utf-8")
    for word in ("plateau", "escalier", "côtés", "à", "sommet", "traverseras"):
        assert word in text, word
    assert "cotes" not in text
