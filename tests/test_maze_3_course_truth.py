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


# ------------------------------------------------------------------ lesson 1: the start room

def _room(name):
    return json.loads((SAMPLE / "rooms" / f"{name}.json").read_text(encoding="utf-8"))


def test_l1_the_start_room_holds_one_controller_and_two_background_layers():
    room = _room("room_start")
    assert [(i["object_name"], i["x"], i["y"]) for i in room["instances"]] == [("controller_start", 0, 0)]
    visible = [(l["background_image"], l["tile_h"], l["tile_v"], l["x"], l["y"], l["foreground"])
               for l in room["backgrounds"] if l["visible"]]
    assert visible == [("background_tiles", True, True, 0, 0, False),
                       ("background_start", False, False, 0, 0, False)]


def test_l1_controller_start_is_invisible_and_has_two_events():
    obj = objects()["controller_start"]
    assert not obj.get("sprite") and obj.get("visible") is False
    assert [a["action"] for a in obj["events"]["create"]["actions"]] == \
        ["set_score", "set_window_caption", "set_lives", "play_music"]
    assert obj["events"]["keyboard"]["SPACE"]["actions"] == [{"action": "next_room", "parameters": {}}]
    assert obj["events"]["create"]["actions"][3]["parameters"]["music"] == "sound_background"
    assert set(obj["events"]) == {"create", "keyboard"}


def test_l1_the_game_starts_with_score_0_lives_3_music_and_a_caption():
    log = play(frames=8, watch=lambda r: (r.current_room.name, r.score, r.lives,
                                          pygame.mixer.music.get_busy(), pygame.display.get_caption()[0]))
    assert log[-1] == ("room_start", 0, 3, True, "Score: 0 | Lives: 3")


def test_l1_space_goes_to_level_1():
    log = play(frames=20, keys={10: pygame.K_SPACE}, watch=lambda r: r.current_room.name)
    assert log[8] == "room_start" and log[-1] == "room1"


def test_l1_restart_game_comes_back_to_a_fresh_start():
    def damage(r):
        r.score, r.lives = 55, 1

    def restart(r):
        r.restart_game()

    log = play(room="room2", frames=20, at={5: damage, 8: restart},
               watch=lambda r: (r.current_room.name, r.score, r.lives))
    assert log[6] == ("room2", 55, 1)
    assert log[-1] == ("room_start", 0, 3)


def test_l1_controller_main_has_no_create_event():
    """Why the start values live in the start room: controller_main is in every
    level, so a Create there would reset the score at every level."""
    assert "create" not in objects()["controller_main"]["events"]


def test_l1_modify_start_with_five_lives(tmp_path):
    from _maze3 import copy_sample

    def five(objs):
        objs["controller_start"]["events"]["create"]["actions"][2]["parameters"]["value"] = "5"
        return ["controller_start"]

    project = copy_sample(tmp_path, five)
    log = play(frames=20, keys={10: pygame.K_SPACE}, project=project, watch=lambda r: (r.current_room.name, r.lives))
    assert log[-1] == ("room1", 5)


def test_l1_holding_space_moves_one_room_only():
    log = play(frames=50, keys={10: pygame.K_SPACE}, hold=35, watch=lambda r: r.current_room.name)
    assert log[-1] == "room1"


def test_l1_the_music_starts_again_after_restart_game():
    log = play(room="room1", frames=80, at={60: lambda r: r.restart_game()},
               watch=lambda r: pygame.mixer.music.get_pos())
    assert log[58] > log[-1] >= 0                  # position (ms) went back to the start


def test_l1_picture_sizes_and_the_transparent_title():
    from pygame import image
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    title = image.load(str(SAMPLE / "backgrounds" / "background_start.png")).convert_alpha()
    tiles = image.load(str(SAMPLE / "backgrounds" / "background_tiles.png"))
    assert title.get_size() == (480, 480) and tiles.get_size() == (32, 32)
    alphas = [title.get_at((x, y)).a for x in range(0, 480, 8) for y in range(0, 480, 8)]
    assert round(sum(1 for a in alphas if a == 0) / len(alphas), 2) == 0.82   # "about 82%"


def _start_frame(project):
    shots = []
    play(frames=6, project=project, watch=lambda r: shots.append(r.screen.copy()))
    return shots[-1]


def _edit_start_layers(tmp_path, change):
    """A maze_3 copy whose room_start layers are changed by ``change(layers)``."""
    from _maze3 import copy_sample
    project = copy_sample(tmp_path)
    for path, get in ((project / "rooms" / "room_start.json", lambda d: d["backgrounds"]),
                      (project / "project.json", lambda d: d["assets"]["rooms"]["room_start"]["backgrounds"])):
        data = json.loads(path.read_text(encoding="utf-8"))
        change(get(data))
        path.write_text(json.dumps(data), encoding="utf-8")
    return project


def test_l1_modify_move_hide_and_swap_the_layers(tmp_path):
    plain = _start_frame(SAMPLE)
    corner = (2, 2)                     # a transparent pixel of the title picture

    def move(layers):
        layers[1]["x"], layers[1]["y"] = 32, 32
    moved = _start_frame(_edit_start_layers(tmp_path / "a", move))
    # the bricks stay, the title moves: same corner, different title area
    assert moved.get_at(corner) == plain.get_at(corner)
    assert pygame.image.tostring(moved, "RGB") != pygame.image.tostring(plain, "RGB")

    def hide(layers):
        layers[0]["visible"] = False
    hidden = _start_frame(_edit_start_layers(tmp_path / "b", hide))
    assert tuple(hidden.get_at(corner))[:3] == (0xc0, 0xc0, 0xc0)     # the room's Background Color

    def swap(layers):
        layers[0], layers[1] = layers[1], layers[0]
    swapped = _start_frame(_edit_start_layers(tmp_path / "c", swap))
    bricks_only = _start_frame(_edit_start_layers(tmp_path / "d", lambda l: l[1].update(visible=False)))
    assert pygame.image.tostring(swapped, "RGB") == pygame.image.tostring(bricks_only, "RGB")


# ------------------------------------------------------------------ lesson 2: grid, walls, parents

from _maze3 import copy_sample, pos  # noqa: E402

CAT = pos("obj_person")


def test_l2_the_cats_events():
    ev = objects()["obj_person"]["events"]
    for key, direction in (("left", "left"), ("right", "right"), ("up", "up"), ("down", "down"), ("nokey", "stop")):
        acts = ev["keyboard"][key]["actions"]
        assert acts[0] == {"action": "test_alignment", "parameters": {"hsnap": "32", "vsnap": "32"}}
        assert acts[1]["action"] == "start_moving_direction"
        assert acts[1]["parameters"]["directions"] == direction
        if direction != "stop":
            assert acts[1]["parameters"]["speed"] == "4"
    assert [a["action"] for a in ev["collision_with_wall_corner"]["actions"]] == \
        ["start_moving_direction", "snap_to_grid"]
    assert "collision_with_wall_horizontal" not in ev and "collision_with_wall_vertical" not in ev


def test_l2_the_cat_starts_bottom_left_with_walls_left_and_above():
    assert play(room="room1", frames=5, watch=CAT)[-1] == (32, 416)
    assert play(room="room1", frames=40, keys={10: pygame.K_LEFT}, hold=20, watch=CAT)[-1] == (32, 416)
    assert play(room="room1", frames=40, keys={10: pygame.K_UP}, hold=20, watch=CAT)[-1] == (32, 416)


def test_l2_a_short_tap_moves_exactly_one_cell():
    log = play(room="room1", frames=40, keys={10: pygame.K_RIGHT}, hold=3, watch=CAT)
    assert log[-1] == (64, 416)
    steps = [x for x, _ in [p for p in log if p] if 32 < x < 64]
    assert steps == sorted(steps) and all(b - a == 4 for a, b in zip(steps, steps[1:]))   # 4 pixels a step


def test_l2_turning_waits_for_the_next_cell():
    log = play(room="room1", frames=80, keys={10: pygame.K_RIGHT, 40: pygame.K_UP}, hold=30, watch=CAT)
    assert log[38] == (144, 416)          # Up pressed between two cells...
    assert log[41] == (156, 416)          # ...the cat keeps going right...
    assert log[50] == (160, 384)          # ...and turns up at x 160, the next cell
    assert all(p[0] == 160 for p in log[45:])


def test_l2_without_its_parent_a_horizontal_wall_stops_nothing(tmp_path):
    def no_parent(objs):
        objs["wall_horizontal"]["parent"] = ""
        return ["wall_horizontal"]
    project = copy_sample(tmp_path, no_parent)
    log = play(room="room1", frames=60, keys={10: pygame.K_UP}, hold=40, watch=CAT, project=project)
    assert log[-1][1] < 416               # walked up through the wall above the start


def _right_speed(tmp_path, speed):
    def edit(objs):
        objs["obj_person"]["events"]["keyboard"]["right"]["actions"][1]["parameters"]["speed"] = speed
        return ["obj_person"]
    return copy_sample(tmp_path, edit)


def test_l2_modify_speed_8_still_stops_on_a_cell(tmp_path):
    log = play(room="room1", frames=60, keys={10: pygame.K_RIGHT}, hold=3, watch=CAT,
               project=_right_speed(tmp_path, "8"))
    assert log[-1] == (64, 416)


def test_l2_modify_speed_5_glides_five_cells(tmp_path):
    log = play(room="room1", frames=90, keys={10: pygame.K_RIGHT}, hold=3, watch=CAT,
               project=_right_speed(tmp_path, "5"))
    assert log[-1] == (192, 416)          # 160 pixels: the first multiple of both 5 and 32


def test_l2_challenge_a_sweet_with_the_parent_wall_corner(tmp_path):
    """Answer key, lesson 2 *Invent*: the sweets are still eaten (not solid, and
    their own collision event destroys them), but the cat's wall event now runs
    at each one: it stops for one step there, then the held key moves it on."""
    from _maze3 import put

    def walk(project):
        return play(room="room1", frames=60, at={3: put("obj_person", 224, 96)}, keys={10: pygame.K_LEFT},
                    hold=40, watch=lambda r: (CAT(r), count(r, "obj_diamond"), r.score), project=project)

    def diamond_child(objs):
        objs["obj_diamond"]["parent"] = "wall_corner"
        return ["obj_diamond"]
    normal, child = walk(SAMPLE), walk(copy_sample(tmp_path, diamond_child))
    assert normal[-1] == child[-1] == ((160, 96), 2, 10)       # both sweets eaten, same place
    stops = lambda log: sum(1 for a, b in zip(log, log[1:]) if a[0] == b[0] and b[0][0] > 160)
    assert stops(child[10:]) > stops(normal[10:])               # one-step pauses at the sweets


def test_l2_speed_16_stays_on_the_grid(tmp_path):
    log = play(room="room1", frames=40, keys={10: pygame.K_RIGHT}, hold=1, watch=CAT,
               project=_right_speed(tmp_path, "16"))
    assert log[-1] == (64, 416)           # 2 steps per square, still stops on one
