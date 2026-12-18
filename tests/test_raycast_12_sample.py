"""examples/raycast_12 ("Five Flights" / « Cinq volées »).

The committed files must match tools/gen_raycast_12_tower.py, every flight
and landing must connect without a gap, and the level must play through the
real GameRunner along its full authored route: five flights, four landings,
alternating direction every flight -- extending raycast_11's single
switchback to a real multi-storey building's worth of stairs, still
free-standing.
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

import gen_raycast_12_tower as gen  # noqa: E402

SAMPLE = ROOT / "examples" / "raycast_12"


def test_the_committed_files_match_the_generator():
    assert gen.check(SAMPLE) == []


def test_every_sprite_file_is_there():
    for name in gen.sprites():
        assert (SAMPLE / "sprites" / f"{name}.png").is_file(), name


def test_five_flights_climb_in_alternating_directions_with_no_gap():
    insts = gen.instances()
    by_cell = {}
    for i in insts:
        if i["object_name"].startswith("obj_step_"):
            by_cell[(i["x"] // gen.CELL, i["y"] // gen.CELL)] = int(i["object_name"].split("_")[-1])
    tops = []
    for i, cols in enumerate(gen.LANE_COLS):
        base = i * gen.RISE_PER_FLIGHT
        mid = cols[1]
        if i % 2 == 0:
            riser, top = by_cell[(mid, 10)], by_cell[(mid, 9)]
        else:
            riser, top = by_cell[(mid, 9)], by_cell[(mid, 10)]
        assert riser == base + gen.RISER, i
        assert top == base + gen.RISE_PER_FLIGHT, i
        tops.append(top)
    # Each flight's top is exactly where the next one's climb continues from.
    assert tops == [16, 32, 48, 64, 80]
    assert tops[-1] == gen.TOP_HEIGHT


def test_no_wall_flanks_any_flight_or_landing():
    insts = gen.instances()
    walls = {(i["x"] // gen.CELL, i["y"] // gen.CELL)
             for i in insts if i["object_name"] == "obj_wall"}
    for gx in range(1, gen.SIZE_X - 1):
        for gy in range(1, gen.SIZE_Y - 1):
            assert (gx, gy) not in walls, (gx, gy)


# Tuned by hand against the real engine with a live decide-as-you-go
# controller (walk until the target floor height is reached and held for
# another 40 px -- enough to clear the narrow top-of-climb row and reach the
# landing's full width -- then turn until within 2 degrees of the target
# facing angle), then frozen into this fixed schedule. The RIGHT/RIGHT then
# LEFT/LEFT alternation at each landing is real, not an artifact: crossing a
# NORTH landing turns the SAME rotational way twice (north -> east -> south,
# both "right"); crossing a SOUTH landing reverses it (south -> east ->
# north, both "left"), because the climb direction flips every flight.
ROUTE = [
    (1, pygame.KEYDOWN, pygame.K_UP), (51, pygame.KEYUP, pygame.K_UP),
    (52, pygame.KEYDOWN, pygame.K_RIGHT), (83, pygame.KEYUP, pygame.K_RIGHT),
    (84, pygame.KEYDOWN, pygame.K_UP), (132, pygame.KEYUP, pygame.K_UP),
    (133, pygame.KEYDOWN, pygame.K_RIGHT), (163, pygame.KEYUP, pygame.K_RIGHT),
    (164, pygame.KEYDOWN, pygame.K_UP), (192, pygame.KEYUP, pygame.K_UP),
    (193, pygame.KEYDOWN, pygame.K_LEFT), (225, pygame.KEYUP, pygame.K_LEFT),
    (226, pygame.KEYDOWN, pygame.K_UP), (270, pygame.KEYUP, pygame.K_UP),
    (271, pygame.KEYDOWN, pygame.K_LEFT), (301, pygame.KEYUP, pygame.K_LEFT),
    (302, pygame.KEYDOWN, pygame.K_UP), (330, pygame.KEYUP, pygame.K_UP),
    (331, pygame.KEYDOWN, pygame.K_RIGHT), (363, pygame.KEYUP, pygame.K_RIGHT),
    (364, pygame.KEYDOWN, pygame.K_UP), (409, pygame.KEYUP, pygame.K_UP),
    (410, pygame.KEYDOWN, pygame.K_RIGHT), (440, pygame.KEYUP, pygame.K_RIGHT),
    (441, pygame.KEYDOWN, pygame.K_UP), (469, pygame.KEYUP, pygame.K_UP),
    (470, pygame.KEYDOWN, pygame.K_LEFT), (502, pygame.KEYUP, pygame.K_LEFT),
    (503, pygame.KEYDOWN, pygame.K_UP), (547, pygame.KEYUP, pygame.K_UP),
    (548, pygame.KEYDOWN, pygame.K_LEFT), (578, pygame.KEYUP, pygame.K_LEFT),
    (579, pygame.KEYDOWN, pygame.K_UP),
]


def test_the_authored_route_climbs_all_five_flights_to_the_top():
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(SAMPLE / "project.json"))
    runner.language = "en"
    messages = []
    runner.show_message_dialog = lambda *a, **k: messages.append(a[0] if a else "")
    runner.process_pending_messages = lambda *a, **k: None
    zs = []
    state = {"f": 0}

    class _Clock:
        def tick(self, fps=0):
            f = state["f"] = state["f"] + 1
            for at, kind, key in ROUTE:
                if f == at:
                    pygame.event.post(pygame.event.Event(kind, key=key))
            room = runner.current_room
            p = next((i for i in room.instances if i.object_name == "obj_person"), None)
            if p is not None:
                z = getattr(p, "raycast_floor_z", None)
                if z is not None:
                    zs.append(z)
            if f >= 700 or messages:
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
    for h in (16.0, 32.0, 48.0, 64.0, 80.0):
        assert h in zs, h
    assert zs[-1] == 80.0
    assert messages == ["Five flights, four landings, one climb -- the top!"]


def test_registered_in_the_welcome_tab_the_smoke_run_and_french():
    welcome = (ROOT / "widgets" / "welcome_tab.py").read_text(encoding="utf-8")
    assert '("examples/raycast_12", "2.5 D — Level 12")' in welcome
    smoke = (ROOT / "tools" / "smoke_run_samples.py").read_text(encoding="utf-8")
    assert '"raycast_12"' in smoke
    fr = (ROOT / "translations" / "pygm2_fr.ts").read_text(encoding="utf-8")
    assert "<source>2.5 D — Level 12</source>" in fr and "2.5 D — Niveau 12" in fr


def test_the_french_guide_has_its_accents():
    text = (SAMPLE / "README.fr.md").read_text(encoding="utf-8")
    for word in ("volée", "palier", "étage", "à", "escalier", "sommet"):
        assert word in text, word
    assert "volee" not in text and "etage" not in text
