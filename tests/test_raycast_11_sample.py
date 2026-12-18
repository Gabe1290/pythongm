"""examples/raycast_11 ("The Switchback" / « L'escalier à retour »).

The committed files must match tools/gen_raycast_11_switchback.py, nothing
flanks either flight or the landing, and the level must play through the
real GameRunner along its authored route: up lane A, turn right on the
landing, cross to lane B, turn right again, and climb to the goal -- the
free-standing version of the dog-leg staircase raycast_7's (walled)
stairwells already use between floors.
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

import gen_raycast_11_switchback as gen  # noqa: E402

SAMPLE = ROOT / "examples" / "raycast_11"


def test_the_committed_files_match_the_generator():
    assert gen.check(SAMPLE) == []


def test_every_sprite_file_is_there():
    for name in gen.sprites():
        assert (SAMPLE / "sprites" / f"{name}.png").is_file(), name


def test_the_two_flights_rise_in_opposite_directions_from_one_landing():
    insts = gen.instances()
    by_cell = {}
    for i in insts:
        if i["object_name"].startswith("obj_step_"):
            by_cell[(i["x"] // gen.CELL, i["y"] // gen.CELL)] = int(i["object_name"].split("_")[-1])
    # Lane A rises NORTH (decreasing row) towards the landing.
    lane_a = [by_cell[(6, r)] for r in (10, 9)]
    assert lane_a == [8, 16]
    # The landing is the full width, both rows, at lane A's top height.
    for row in gen.LANDING_ROWS:
        for col in gen.LANDING_COLS:
            assert by_cell[(col, row)] == 16, (col, row)
    # Lane B continues rising, but SOUTH (increasing row) -- the opposite
    # direction -- away from the landing, which is what makes this a
    # switchback rather than one straight run.
    lane_b = [by_cell[(10, r)] for r in (9, 10)]
    assert lane_b == [24, 32]
    # The gap column between the two lanes is plain floor outside the landing.
    assert (8, 10) not in by_cell and (8, 9) not in by_cell and (8, 11) not in by_cell


def test_no_wall_flanks_either_flight_the_landing_or_the_gap():
    insts = gen.instances()
    walls = {(i["x"] // gen.CELL, i["y"] // gen.CELL)
             for i in insts if i["object_name"] == "obj_wall"}
    for gx in range(1, gen.SIZE - 1):
        for gy in range(1, gen.SIZE - 1):
            assert (gx, gy) not in walls, (gx, gy)


def _play(script, frames):
    from runtime.game_runner import GameRunner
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
                trace.append({"x": p.x, "y": p.y, "z": getattr(p, "raycast_floor_z", None)})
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


# Tuned by hand against the real engine (empty gaps between a KEYUP and the
# next KEYDOWN let "nokey" zero the instance's speed before it turns -- a
# turn issued the SAME frame as a release leaves the old hspeed/vspeed
# running, since "nokey" only fires when truly no key is held).
ROUTE = [(5, pygame.KEYDOWN, pygame.K_UP), (60, pygame.KEYUP, pygame.K_UP),
         (65, pygame.KEYDOWN, pygame.K_RIGHT), (95, pygame.KEYUP, pygame.K_RIGHT),
         (98, pygame.KEYDOWN, pygame.K_UP), (140, pygame.KEYUP, pygame.K_UP),
         (145, pygame.KEYDOWN, pygame.K_RIGHT), (175, pygame.KEYUP, pygame.K_RIGHT),
         (178, pygame.KEYDOWN, pygame.K_UP)]


def test_the_authored_route_climbs_lane_a_crosses_and_climbs_lane_b():
    trace, messages = _play(ROUTE, 260)
    zs = [t["z"] for t in trace if t["z"] is not None]
    first16 = zs.index(16.0)
    assert 8.0 in zs[:first16 + 1]                    # lane A's first riser, before the landing
    assert 24.0 not in zs[:first16 + 1]                # lane B not reached yet
    # The landing: several frames at 16 while x changes (the east crossing)
    # but z does not.
    landing = [t for t in trace if t["z"] == 16.0]
    assert max(t["x"] for t in landing) - min(t["x"] for t in landing) > 2 * gen.CELL
    assert 24.0 in zs and zs[-1] == 32.0
    assert messages == ["Up lane A, across the landing, up lane B -- the "
                        "switchback is climbed!"]


def test_registered_in_the_welcome_tab_the_smoke_run_and_french():
    welcome = (ROOT / "widgets" / "welcome_tab.py").read_text(encoding="utf-8")
    assert '("examples/raycast_11", "2.5 D — Level 11")' in welcome
    smoke = (ROOT / "tools" / "smoke_run_samples.py").read_text(encoding="utf-8")
    assert '"raycast_11"' in smoke
    fr = (ROOT / "translations" / "pygm2_fr.ts").read_text(encoding="utf-8")
    assert "<source>2.5 D — Level 11</source>" in fr and "2.5 D — Niveau 11" in fr


def test_the_french_guide_has_its_accents():
    text = (SAMPLE / "README.fr.md").read_text(encoding="utf-8")
    for word in ("volée", "palier", "retour", "à", "escalier", "côté"):
        assert word in text, word
    assert "volee" not in text and "cote" not in text
