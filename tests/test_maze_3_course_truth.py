"""Behaviour tests for the maze_3 course (docs/MAZE_3_COURSE_PLAN.md): every
fact a lesson states about samples/maze_3 is checked here against the sample's
files or the running game (tests/_maze3.py). A lesson that says something the
game does not do fails here, not in a classroom.

One section per lesson; the plan's inventory is checked first.
"""
import json
import sys
from pathlib import Path

import pygame
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _maze3 import ROOT, SAMPLE, count, objects, play, put_on, room_objects  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))


# ------------------------------------------------------------------ inventory

NEW_IN = {   # docs/MAZE_3_COURSE_PLAN.md, "What maze_3 contains, level by level"
    "room_start": {"controller_start"},
    "room1": {"obj_person", "wall_corner", "wall_horizontal", "wall_vertical", "obj_diamond", "obj_goal",
              "controller_main"},
    "room2": {"obj_door"},
    "room3": {"monster_lr", "monster_ud", "monster_all"},
    "room4": {"obj_bomb", "obj_trigger"},
    "room5": {"obj_block", "obj_hole"},
}


def test_each_level_brings_the_objects_the_course_says():
    seen = set()
    for room, new in NEW_IN.items():
        here = room_objects(room)
        assert here - seen == new, room
        seen |= here


def test_room_order_and_sizes():
    project = json.loads((SAMPLE / "project.json").read_text(encoding="utf-8"))
    assert list(project["assets"]["rooms"]) == list(NEW_IN)
    for room in NEW_IN:
        data = json.loads((SAMPLE / "rooms" / f"{room}.json").read_text(encoding="utf-8"))
        assert (data["width"], data["height"]) == ((480, 480) if room == "room_start" else (480, 512))


def test_the_children_of_wall_corner():
    objs = objects()
    children = sorted(n for n, o in objs.items() if o.get("parent") == "wall_corner")
    assert children == ["obj_block", "obj_door", "obj_hole", "wall_horizontal", "wall_vertical"]
    assert all(objs[n].get("solid") for n in children + ["wall_corner"])


def test_no_object_name_has_a_space():
    assert not [n for n in objects() if " " in n]


def test_the_course_pictures_name_real_objects_and_rooms():
    import maze_3_course_assets as assets
    objs = objects()
    for lesson, spec in assets.LESSONS.items():
        assert (ROOT / "docs" / "handouts" / "courses" / "maze_3" / lesson).is_dir(), lesson
        for _name, room, _frames, setup in spec["frames"]:
            assert room in NEW_IN and (setup is None or setup in assets.SETUPS)
        for obj in spec["events"]:
            assert obj in objs, obj


# ------------------------------------------------------------------ found while building the course

def test_the_explosion_lives_long_enough_to_be_seen():
    """obj_explosion's Create used to destroy the explosion itself ("Destroy at
    Position" hits every non-solid instance in range, the caller included), so
    no explosion was ever drawn and Animation End never ran. It now steps 200
    pixels away first, like maze_4's, and comes back."""
    log = play(room="room4", frames=30, at={3: put_on("obj_person", "obj_trigger")},
               watch=lambda r: (count(r, "obj_bomb"), count(r, "obj_explosion"),
                                count(r, "obj_diamond"), count(r, "monster_lr")))
    alive = [i for i, (_b, e, _d, _m) in enumerate(log) if e == 2]
    assert len(alive) >= 15                       # the 16-frame animation plays
    assert log[-1][:2] == (0, 0)                  # then Animation End removes them
    assert log[2][2:] == (14, 4)
    assert log[-1][2] == 10                       # the blast still clears the 4 sweets near the bombs
    assert log[-1][3] < 4                         # and the monsters caught in it (random walk: how many varies)


def test_holding_r_costs_one_life():
    log = play(room="room1", frames=60, keys={20: pygame.K_r}, hold=30, watch=lambda r: r.lives)
    assert log[15] == 3 and log[-1] == 2
