"""examples/raycast_8 ("The Lift" / « L'ascenseur »), docs/RAYCAST_ELEVATORS_PLAN.md E4-E6.

The committed files must match tools/gen_raycast_8_lift.py; the shaft and its cabin must be identical
in every storey's room (what makes the ride invisible); with the doors open there is no ledge or pit;
and the lift must really work in the real GameRunner: calling it to a storey reached by the stairs,
riding it with the storey keys (the room changes at once, with the very same picture, and the view
rides the cabin floor every frame), the automatic departure firing once per visit, and the flags.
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

import gen_raycast_8_lift as gen  # noqa: E402

SAMPLE = ROOT / "examples" / "raycast_8"
CELL = gen.CELL


def test_the_committed_files_match_the_generator():
    assert gen.check(SAMPLE) == []


def test_every_sprite_file_is_there():
    for name in gen.sprites():
        assert (SAMPLE / "sprites" / f"{name}.png").is_file(), name


def _by_cell(room_index):
    out = {}
    for inst in gen.room(room_index)["instances"]:
        out.setdefault((inst["x"] // CELL, inst["y"] // CELL), set()).add(inst["object_name"])
    return out


def test_the_shaft_and_cabin_are_the_same_in_every_room():
    rooms = [_by_cell(i) for i in gen.STOREYS]
    for cell in sorted(gen.shaft_cells() - set(gen.DOORS)):
        assert rooms[0].get(cell) == rooms[1].get(cell) == rooms[2].get(cell), cell
    for i in gen.STOREYS:
        assert all(f"obj_lift_door_{i}" in rooms[i][c] for c in gen.DOORS)
        assert all(f"obj_lift_call_{i}" in rooms[i][c] for c in gen.LANDING)
        assert rooms[i][gen.MARKER] >= {"obj_lift_marker", "obj_lift_floor", "obj_lift_ceil"}


def _floors(room_index, lift_z):
    """Floor height by cell with the lift idle at `lift_z`, and the wall cells (doors open)."""
    objs = gen.objects()
    floors, walls = {}, set()
    for inst in gen.room(room_index)["instances"]:
        cell = (inst["x"] // CELL, inst["y"] // CELL)
        name = inst["object_name"]
        if name == "obj_wall":
            walls.add(cell)
        for act in objs[name]["events"].get("create", {}).get("actions", []):
            if act["action"] == "set_floor_height":
                h = act["parameters"]["height"]
                floors[cell] = lift_z if h == "global.lift_z" else int(h)
    return floors, walls


@pytest.mark.parametrize("room_index", [0, 1, 2])
def test_with_the_doors_open_no_walkable_cell_is_more_than_a_step_away(room_index):
    floors, walls = _floors(room_index, gen.Z[room_index])
    start = gen.LANDING[0]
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
    assert set(gen.CABIN) <= seen                      # the cabin is reachable from the landing


# --- playing it ------------------------------------------------------------------------------------

def _play(script, frames, stop_on_message=True):
    """Run the sample; script = [(frame, fn(runner, person))]."""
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
            g = runner.global_variables
            trace.append({
                "f": f, "room": room.name, "x": p.x, "y": p.y,
                "lift_z": g.get("lift_z"), "target": g.get("lift_target"),
                "eye": state_mod.raycast_state(room).get("eye_floor"),
                "floor": getattr(p, "raycast_floor_z", None),
                "doors": sum(1 for i in room.instances
                             if i.object_name.startswith("obj_lift_door") and not i.to_destroy),
                "image": pygame.image.tobytes(runner.screen, "RGB")})
            if f >= frames or (stop_on_message and messages):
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


def _key(k):
    def run(runner, p):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=k))
        pygame.event.post(pygame.event.Event(pygame.KEYUP, key=k))
    return run


def _stand(gx, gy, facing, hold_up=False):
    def run(runner, p):
        p.x, p.y, p.facing_angle = gx * CELL, gy * CELL, float(facing)
        if hold_up:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
    return run


def _release_up(runner, p):
    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=pygame.K_UP))


IN_CABIN = (7.25, 7.4)


def _jumps(trace):
    return [(trace[i - 1], trace[i]) for i in range(1, len(trace))
            if trace[i]["room"] != trace[i - 1]["room"]]


def test_riding_up_and_down_with_the_storey_keys():
    """Facing away from the doors, the jump draws the very same picture; the view equals the cabin
    floor on every frame of the ride; the doors open at the end."""
    trace, _ = _play([(3, _stand(*IN_CABIN, 90)), (6, _key(pygame.K_2)),
                      (160, _key(pygame.K_0))], 310)
    jumps = _jumps(trace)
    assert [(a["room"], b["room"]) for a, b in jumps] == [("room0", "room2"), ("room2", "room0")]
    for before, after in jumps:
        assert after["image"] == before["image"]
        assert (after["x"], after["y"], after["eye"]) == (before["x"], before["y"], before["eye"])
    ride = [t for t in trace if t["lift_z"] != t["target"]]
    assert len(ride) > 200                                     # two 128-px rides at 1 px a frame
    assert all(t["eye"] == t["lift_z"] == t["floor"] for t in trace[7:])
    at_top = next(t for t in trace if t["room"] == "room2" and t["lift_z"] == 128)
    assert at_top["doors"] == 0                                # the doors open on arrival
    assert trace[-1]["room"] == "room0" and trace[-1]["lift_z"] == 0 and trace[-1]["doors"] == 0


@pytest.mark.parametrize("key", [pygame.K_2, pygame.K_KP2])
def test_the_top_row_and_the_number_pad_both_pick_a_storey(key):
    """A user found the storey keys "did nothing": they used the number pad (numpad_2 to the
    engine), which the cabin did not listen for. Both now ride."""
    trace, _ = _play([(3, _stand(*IN_CABIN, 90)), (6, _key(key))], 12)
    assert [(a["room"], b["room"]) for a, b in _jumps(trace)] == [("room0", "room2")]


def test_calling_the_lift_to_a_storey_reached_by_the_stairs():
    """Up stairwell A to the first floor (the lift stays on the ground floor), then onto the landing:
    the lift comes up behind closed doors, the doors open, and after 2 s in the cabin it leaves for
    the second floor on its own."""
    trace, _ = _play([(2, _stand(14.5, 13, 90, hold_up=True)), (110, _release_up),
                      (115, _stand(7.25, 10.4, 90)),               # on the landing, facing the doors
                      (190, _stand(*IN_CABIN, 90))], 420)
    first = [t for t in trace if t["room"] == "room1"]
    assert first and first[0]["lift_z"] == 0 and first[0]["doors"] == 2
    called = [t for t in first if t["target"] == 64]
    assert called and called[0]["f"] <= 117
    arrived = next(t for t in first if t["lift_z"] == 64)
    assert arrived["doors"] == 0
    jumps = _jumps(trace)
    assert [(a["room"], b["room"]) for a, b in jumps] == [("room0", "room1"), ("room1", "room2")]
    ride_off = jumps[1][1]["f"]
    assert ride_off - 190 == pytest.approx(gen.AUTO_FRAMES, abs=2)   # left by itself after 2 s


def test_the_automatic_departure_fires_once_per_visit():
    trace, _ = _play([(3, _stand(*IN_CABIN, 90))], 500)
    assert [(a["room"], b["room"]) for a, b in _jumps(trace)] == [("room0", "room1")]
    assert trace[-1]["lift_z"] == 64 and trace[-1]["doors"] == 0


def _turn(facing):
    def run(runner, p):
        p.facing_angle = float(facing)
    return run


def test_the_lift_takes_you_to_the_flags():
    """Ride to the second floor, then WALK: south out of the doors (the arrow held), across the
    landing, then east to the flags."""
    trace, messages = _play([(3, _stand(*IN_CABIN, 270)), (6, _key(pygame.K_2)),
                             (140, _stand(*IN_CABIN, 270, hold_up=True)),   # (the same spot)
                             (203, _turn(0))], 320)
    walked = [t for t in trace if t["f"] >= 140]
    assert all(t["room"] == "room2" for t in walked)
    assert max(t["y"] for t in walked) > 12 * CELL                     # out through the doorway
    assert all(b["y"] - a["y"] <= 3 + 1e-9 and b["x"] - a["x"] <= 3 + 1e-9
               for a, b in zip(walked, walked[1:]))                  # walked, never jumped
    assert messages and "second floor" in messages[0]
