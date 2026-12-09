"""A locked exit must not sit on the way to anything it is waiting for.

The raycast mazes are trees of corridors, so a gate that is not a dead end is
the only route to everything behind it. raycast_4 (old seed 11) put the gate
between the player and its lower-left key: the player had to walk into the
locked gate first (found by hand in the HTML5 export). Checked on the shipped
room data, not on the generator.
"""
import json
from collections import deque
from pathlib import Path

import pytest

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
CELL, GRID = 32, 15


def _cells(sample, room):
    d = json.loads((SAMPLES / sample / "rooms" / f"{room}.json").read_text(encoding="utf-8"))
    v, h, things = set(), set(), []
    for i in d["instances"]:
        n = i["object_name"]
        if n == "obj_wall_v":
            v.add(((i["x"] + 4) // CELL, i["y"] // CELL))
        elif n == "obj_wall_h":
            h.add((i["x"] // CELL, (i["y"] + 4) // CELL))
        else:
            things.append((n, i["x"] // CELL, i["y"] // CELL))
    return v, h, things


def _reach(v, h, start, blocked):
    seen, q = {start}, deque([start])
    while q:
        c, r = q.popleft()
        for dc, dr, wall in ((-1, 0, (c, r) in v), (1, 0, (c + 1, r) in v),
                             (0, -1, (c, r) in h), (0, 1, (c, r + 1) in h)):
            n = (c + dc, r + dr)
            if wall or n in blocked or not (0 <= n[0] < GRID and 0 <= n[1] < GRID):
                continue
            if n not in seen:
                seen.add(n)
                q.append(n)
    return seen


@pytest.mark.parametrize("sample,room,exit_obj,wanted", [
    ("raycast_4", "room0", "obj_goal", "obj_key"),
])
def test_everything_the_exit_waits_for_is_reachable_without_entering_it(sample, room, exit_obj, wanted):
    v, h, things = _cells(sample, room)
    (exit_cell,) = [(c, r) for n, c, r in things if n == exit_obj]
    reachable = _reach(v, h, (0, 0), {exit_cell})
    missing = [(c, r) for n, c, r in things if n == wanted and (c, r) not in reachable]
    assert not missing, f"{sample}: {wanted} only reachable through the {exit_obj}: {missing}"
    monsters = [(c, r) for n, c, r in things if n == "obj_monster" and (c, r) not in reachable]
    assert not monsters, f"{sample}: monsters sealed behind the exit: {monsters}"
