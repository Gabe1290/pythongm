"""examples/raycast_7 ("The Building" / « L'immeuble »): three storeys joined by stairs.

The committed files must match tools/gen_raycast_7_building.py; the stairwells must be identical in
the two rooms each one joins (the point of the sample); no walkable cell may sit more than a step
above or below its neighbour; and the building must really play through the real GameRunner:
climbing a stairwell changes room in the middle of it with the position and the view height carried
over and the same picture drawn, walking back down returns to the storey below, and the flags on
the second floor end the game.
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

import gen_raycast_7_building as gen  # noqa: E402

SAMPLE = ROOT / "examples" / "raycast_7"


def test_the_committed_files_match_the_generator():
    assert gen.check(SAMPLE) == []


def test_every_sprite_file_is_there():
    for name in gen.sprites():
        assert (SAMPLE / "sprites" / f"{name}.png").is_file(), name


# --- the level, from the generated data -----------------------------------------------------------

def _maps(room_index):
    """(objects by cell, floor height by cell, ceiling height by cell, wall cells)."""
    objs = gen.objects()
    by_cell, floors, ceilings, walls = {}, {}, {}, set()
    for inst in gen.room(room_index)["instances"]:
        cell = (inst["x"] // gen.CELL, inst["y"] // gen.CELL)
        name = inst["object_name"]
        by_cell.setdefault(cell, set()).add(name)
        if name == "obj_wall":
            walls.add(cell)
        for act in objs[name]["events"].get("create", {}).get("actions", []):
            if act["action"] == "set_floor_height":
                floors[cell] = int(act["parameters"]["height"])
            elif act["action"] == "set_ceiling_height":
                ceilings[cell] = int(act["parameters"]["height"])
    return by_cell, floors, ceilings, walls


GATES = {"obj_gate_up_a", "obj_gate_down_a", "obj_gate_up_b", "obj_gate_down_b", "obj_person"}


@pytest.mark.parametrize("args,low,high", [
    (gen.A_ARGS, 0, 1),
    (gen.B_ARGS, 1, 2),
])
def test_each_stairwell_is_identical_in_the_two_rooms_it_joins(args, low, high):
    xs, rows, wall_x, doors, vest_x, far_x = args
    cells = gen._stairwell_cells(*args) - {(far_x, gy) for door in doors for gy in door}
    a, b = _maps(low)[0], _maps(high)[0]
    for cell in sorted(cells):
        assert a.get(cell, set()) - GATES == b.get(cell, set()) - GATES, cell


def test_each_room_is_one_storey_at_its_real_height():
    for room_index, height in gen.FLOOR.items():
        _, floors, ceilings, _ = _maps(room_index)
        for cell in gen.hall_cells(room_index):
            assert floors.get(cell, 0) == height, (room_index, cell)
            if room_index in gen.CEILING:
                assert ceilings[cell] == height + 96, (room_index, cell)


@pytest.mark.parametrize("room_index", [0, 1, 2])
def test_no_walkable_cell_is_more_than_a_step_from_its_neighbour(room_index):
    """No pit, no ledge: every reachable neighbour is within max_step (12 px), and the whole hall
    is reachable from the stairwell (or the start)."""
    _, floors, _, walls = _maps(room_index)
    start = {0: gen.START, 1: gen.MARKER_A, 2: gen.MARKER_B}[room_index]
    seen, todo = {start}, [start]
    while todo:
        cell = todo.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cell[0] + dx, cell[1] + dy)
            if nxt in seen or nxt in walls:
                continue
            assert abs(floors.get(nxt, 0) - floors.get(cell, 0)) <= 12, (room_index, cell, nxt)
            seen.add(nxt)
            todo.append(nxt)
    assert gen.hall_cells(room_index) <= seen


def test_the_gates_send_you_up_and_down_and_never_back_at_once():
    ev = gen.objects()["obj_person"]["events"]
    targets = {gate: ev[f"collision_with_{gate}"]["actions"][0]["parameters"]
               for gate in ("obj_gate_up_a", "obj_gate_down_a", "obj_gate_up_b", "obj_gate_down_b")}
    assert targets == {
        "obj_gate_up_a": {"room": "room1", "marker": "obj_marker_a"},
        "obj_gate_down_a": {"room": "room0", "marker": "obj_marker_a"},
        "obj_gate_up_b": {"room": "room2", "marker": "obj_marker_b"},
        "obj_gate_down_b": {"room": "room1", "marker": "obj_marker_b"},
    }
    # a down gate is two rows below the up gate it answers, so arriving never touches it
    assert gen.GATE_DOWN_A - gen.GATE_UP_A == 3 and gen.GATE_UP_B - gen.GATE_DOWN_B == 3
    objs = gen.objects()
    for name in list(targets) + ["obj_marker_a", "obj_marker_b", "obj_ceil_96", "obj_ceil_160"]:
        assert objs[name]["visible"] is False and not objs[name]["solid"]
    create = ev["create"]["actions"][0]["parameters"]
    assert create["wall_height"] == str(gen.WALL_HEIGHT) and create["max_step"] == "12"


# --- playing it ------------------------------------------------------------------------------------

def _play(script, frames):
    """Run the sample; script = [(frame, fn(runner, person))]. Returns (trace, messages)."""
    import importlib
    from runtime.game_runner import GameRunner
    from events.plugin_loader import load_all_plugins
    load_all_plugins()
    state_mod = importlib.import_module("pygm_extension_raycast_2_5d.state")
    runner = GameRunner(str(SAMPLE / "project.json"))
    runner.language = "en"
    messages = []
    runner.show_message_dialog = lambda *a, **k: messages.append(a[0] if a else "")
    runner.process_pending_messages = lambda *a, **k: None
    trace = []
    count = {"f": 0}

    def person():
        return next((i for i in runner.current_room.instances if i.object_name == "obj_person"), None)

    class _Clock:
        def tick(self, fps=0):
            f = count["f"] = count["f"] + 1
            for at, fn in script:
                if at == f:
                    fn(runner, person())
            p = person()
            room = runner.current_room
            trace.append({"f": f, "room": room.name, "x": p.x, "y": p.y,
                          "eye": state_mod.raycast_state(room).get("eye_floor"),
                          "image": pygame.image.tobytes(runner.screen, "RGB")})
            if f >= frames or messages:
                runner.running = False
            return 0

        def get_fps(self):
            return 30.0

    real_clock = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        assert runner.run() is not False
    finally:
        pygame.time.Clock = real_clock
    return trace, messages


def _walk(gx, gy, facing):
    """Stand at cell (gx, gy) facing `facing`, and hold Up."""
    def run(runner, p):
        p.x, p.y, p.facing_angle = gx * gen.CELL, gy * gen.CELL, float(facing)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
    return run


def _turn(facing):
    def run(runner, p):
        p.facing_angle = float(facing)
    return run


def _jumps(trace):
    return [(trace[i - 1], trace[i]) for i in range(1, len(trace))
            if trace[i]["room"] != trace[i - 1]["room"]]


def _assert_seamless(before, after):
    assert (after["x"], after["y"]) == (before["x"], before["y"])
    assert after["eye"] == before["eye"]
    # the new room draws the very picture the old one did: the stairwell is the same in both
    assert after["image"] == before["image"]


def test_climbing_both_stairwells_reaches_the_second_floor_seamlessly():
    trace, _ = _play([(2, _walk(14.5, 13, 90)),           # stairwell A, facing north
                      (110, _walk(1.5, 2, 270))], 220)     # stairwell B (room1), facing south
    jumps = _jumps(trace)
    assert [(a["room"], b["room"]) for a, b in jumps] == [("room0", "room1"), ("room1", "room2")]
    for before, after in jumps:
        _assert_seamless(before, after)
    assert 0 < jumps[0][0]["eye"] < gen.FLOOR[1] < jumps[1][0]["eye"] < gen.FLOOR[2]
    climb = [t["eye"] for t in trace[3:] if t["f"] < 110]
    assert climb == sorted(climb) and climb[-1] == gen.FLOOR[1]      # the view only rises
    assert trace[-1]["eye"] == pytest.approx(gen.FLOOR[2], abs=12)


def test_walking_back_down_returns_to_the_storey_below():
    trace, _ = _play([(2, _walk(14.5, 13, 90)), (60, _turn(270)),          # up A, then down A
                      (130, _walk(14.5, 13, 90)), (190, _walk(1.5, 2, 270)),  # up A, up B
                      (285, _turn(90))], 360)                              # down B
    jumps = _jumps(trace)
    assert [(a["room"], b["room"]) for a, b in jumps] == [
        ("room0", "room1"), ("room1", "room0"), ("room0", "room1"),
        ("room1", "room2"), ("room2", "room1")]
    for before, after in jumps:
        _assert_seamless(before, after)
    assert trace[-1]["room"] == "room1" and trace[-1]["eye"] == gen.FLOOR[1]


def test_the_flags_on_the_second_floor_end_the_game():
    _, messages = _play([(2, _walk(14.5, 13, 90)), (110, _walk(1.5, 2, 270)),
                         (215, _walk(10, 7, 180))], 300)
    assert messages and "second floor" in messages[0]


def test_without_walking_the_player_stays_on_the_ground_floor():
    trace, messages = _play([], 30)
    assert {t["room"] for t in trace} == {"room0"} and not messages
