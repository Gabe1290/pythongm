"""examples/raycast_9 ("Open Stairs" / « L'escalier ouvert »).

The committed files must match tools/gen_raycast_9_pyramid.py, the pyramid's
four rings must really be symmetric (not just visually similar), and the
level must play through the real GameRunner from more than one direction --
the whole point of this sample is that climbing never needed a corridor or a
wall in the first place.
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

import gen_raycast_9_pyramid as gen  # noqa: E402

SAMPLE = ROOT / "examples" / "raycast_9"


def test_the_committed_files_match_the_generator():
    assert gen.check(SAMPLE) == []


def test_every_sprite_file_is_there():
    for name in gen.sprites():
        assert (SAMPLE / "sprites" / f"{name}.png").is_file(), name


def test_the_pyramid_is_symmetric_on_all_four_sides():
    """Walking outward from the apex along any of the four compass
    directions must see the exact same ring heights in the exact same
    order -- the Chebyshev-distance construction is symmetric by
    definition, but this checks the GENERATED instance list, not just the
    formula."""
    insts = gen.instances()
    by_cell = {}
    for i in insts:
        if i["object_name"].startswith("obj_step_"):
            by_cell[(i["x"] // gen.CELL, i["y"] // gen.CELL)] = int(i["object_name"].split("_")[-1])
    c = gen.CENTER
    north = [by_cell[(c, c - d)] for d in range(gen.RADIUS + 1)]
    south = [by_cell[(c, c + d)] for d in range(gen.RADIUS + 1)]
    east = [by_cell[(c + d, c)] for d in range(gen.RADIUS + 1)]
    west = [by_cell[(c - d, c)] for d in range(gen.RADIUS + 1)]
    assert north == south == east == west == [32, 32, 24, 16, 8]
    # And nothing just outside the pyramid is raised.
    assert (c + gen.RADIUS + 1, c) not in by_cell
    assert (c, c - gen.RADIUS - 1) not in by_cell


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
            for at, kind, key in script:          # [(frame, KEYDOWN/KEYUP, key)]
                if f == at:
                    pygame.event.post(pygame.event.Event(kind, key=key))
            room = runner.current_room
            p = next((i for i in room.instances if i.object_name == "obj_person"), None)
            if p is not None:
                trace.append({"x": p.x, "y": p.y, "z": getattr(p, "raycast_floor_z", None),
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


def test_walking_north_from_the_south_face_reaches_the_apex():
    """The sample's authored start: south of the pyramid, facing north."""
    trace, messages = _play([(5, pygame.KEYDOWN, pygame.K_UP)], 200)
    zs = [t["z"] for t in trace if t["z"] is not None]
    assert 8.0 in zs and 16.0 in zs and 24.0 in zs and zs[-1] == 32.0
    eyes = [t["eye"] for t in trace if t["eye"] is not None]
    assert eyes[-1] == 32.0
    assert messages == ["You climbed the pyramid -- from this side, anyway!"]


def test_climbing_the_east_face_works_just_as_well():
    """Teleport the player to the WEST of the pyramid (an approach the
    sample never starts you at) and walk east into it -- proving the climb
    rule has no notion of "the" stair direction, just a floor-height delta
    between the cell you're leaving and the one you're entering."""
    from runtime.game_runner import GameRunner
    from extensions.raycast_2_5d.state import raycast_state
    runner = GameRunner(str(SAMPLE / "project.json"))
    runner.language = "en"
    messages = []
    runner.show_message_dialog = lambda *a, **k: messages.append(a[0] if a else "")
    runner.process_pending_messages = lambda *a, **k: None

    def _reposition():
        room = runner.current_room
        p = next(i for i in room.instances if i.object_name == "obj_person")
        p.x, p.y = 2 * gen.CELL, gen.CENTER * gen.CELL
        p.facing_angle = 0.0       # east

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
                trace.append(getattr(p, "raycast_floor_z", None))
            if f >= 220 or messages:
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
    zs = [z for z in trace if z is not None]
    assert 8.0 in zs and 16.0 in zs and 24.0 in zs and zs[-1] == 32.0
    assert messages == ["You climbed the pyramid -- from this side, anyway!"]


def test_registered_in_the_welcome_tab_the_smoke_run_and_french():
    welcome = (ROOT / "widgets" / "welcome_tab.py").read_text(encoding="utf-8")
    assert '("examples/raycast_9", "2.5 D — Level 9")' in welcome
    smoke = (ROOT / "tools" / "smoke_run_samples.py").read_text(encoding="utf-8")
    assert '"raycast_9"' in smoke
    fr = (ROOT / "translations" / "pygm2_fr.ts").read_text(encoding="utf-8")
    assert "<source>2.5 D — Level 9</source>" in fr and "2.5 D — Niveau 9" in fr


def test_the_french_guide_has_its_accents():
    text = (SAMPLE / "README.fr.md").read_text(encoding="utf-8")
    for word in ("côté", "hauteur", "degrés", "pyramide", "à", "sommet"):
        assert word in text, word
    assert "cote" not in text and "sommet" in text
