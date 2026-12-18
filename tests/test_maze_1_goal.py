"""examples/maze_1's goal says what it does: "if a next room exists, go to it;
else restart the game" -- written with an explicit Else, so the action list
and the Blockly blocks read the way the game plays.

It used to be "if next room exists / next room / set health / restart game",
which only worked because the engine handles a next-room request before a
restart request made in the same frame; Blockly showed it as an empty
if/else followed by an unconditional restart. The N and P debug keys run the
same list (P with the previous room).
"""
import json
import sys
from pathlib import Path

import pygame

sys.path.insert(0, str(Path(__file__).resolve().parent))  # for the sibling test import
from test_held_keys_room_revisit import _rooms_after_keys  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def test_n_goes_forward_then_restarts_in_the_last_room():
    rooms = _rooms_after_keys("maze_1", {20: pygame.K_n, 40: pygame.K_n}, 60)
    assert rooms[18] == "room0"
    assert rooms[38] == "room1"        # next room exists: go there
    assert rooms[58] == "room0"        # last room: restart the game


def test_p_in_the_first_room_restarts():
    rooms = _rooms_after_keys("maze_1", {20: pygame.K_p}, 40)
    assert set(rooms) == {"room0"}


def test_goal_lists_use_an_explicit_else_and_no_health():
    for path, get in (("examples/maze_1/objects/obj_goal.json", lambda d: d["events"]),
                      ("examples/maze_1/project.json",
                       lambda d: d["assets"]["objects"]["obj_goal"]["events"])):
        events = get(json.loads((ROOT / path).read_text(encoding="utf-8")))
        for actions, question, move in (
                (events["collision_with_obj_person"]["actions"], "if_next_room_exists", "next_room"),
                (events["keyboard_press"]["n"]["actions"], "if_next_room_exists", "next_room"),
                (events["keyboard_press"]["p"]["actions"], "if_previous_room_exists", "previous_room")):
            assert [a["action"] for a in actions] == [
                question, move, "else_action", "restart_game"], path
