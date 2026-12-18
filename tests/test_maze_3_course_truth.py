"""Behaviour tests for the maze_3 course (docs/MAZE_3_COURSE_PLAN.md): every
fact a lesson states about examples/maze_3 is checked here against the sample's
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


# ------------------------------------------------------------------ lesson 3: score, goal, controller

from _maze3 import put  # noqa: E402


def test_l3_the_sweet_scores_in_its_destroy_event():
    ev = objects()["obj_diamond"]["events"]
    assert [a["action"] for a in ev["collision_with_obj_person"]["actions"]] == ["destroy_instance"]
    assert ev["destroy"]["actions"][0] == {"action": "set_score", "parameters": {"value": "5", "relative": True}}
    assert ev["destroy"]["actions"][1]["action"] == "play_sound"


def test_l3_eating_two_sweets_scores_10():
    log = play(room="room1", frames=60, at={3: put("obj_person", 224, 96)}, keys={10: pygame.K_LEFT}, hold=40,
               watch=lambda r: (count(r, "obj_diamond"), r.score))
    assert log[5] == (4, 0) and log[-1] == (2, 10)


def test_l3_a_sweet_destroyed_by_a_blast_also_scores():
    """Why the score is in the Destroy event: whatever removes a sweet scores it
    (level 4's explosion destroys four sweets: +20)."""
    log = play(room="room4", frames=30, at={3: put_on("obj_person", "obj_trigger")},
               watch=lambda r: (count(r, "obj_diamond"), r.score))
    assert log[2] == (14, 0) and log[-1] == (10, 20)


def test_l3_the_goal_in_level_1_goes_to_level_2():
    log = play(room="room1", frames=40, at={3: put("obj_person", 32, 64)}, keys={10: pygame.K_UP}, hold=10,
               watch=lambda r: r.current_room.name)
    assert log[5] == "room1" and log[-1] == "room2"


def test_l3_the_goal_in_the_last_level_congratulates_scores_and_restarts():
    seen = {}

    def note(r):
        seen.setdefault("dialogs", r.shown_dialogs)
    log = play(room="room5", frames=30, at={4: note, 6: put_on("obj_person", "obj_goal")},
               watch=lambda r: (r.current_room.name, r.score))
    kinds = [k for k, _ in seen["dialogs"]]
    assert kinds == ["message", "highscore"]
    assert "CONGRATULATIONS" in str(seen["dialogs"][0][1])
    assert log[-1] == ("room_start", 0)            # restarted: the start room set the score back to 0
    assert max(score for _, score in log) == 100   # +100 before the restart


def test_l3_the_controllers_events():
    ev = objects()["controller_main"]["events"]
    draw = [(a["action"], a["parameters"]) for a in ev["draw"]["actions"]]
    assert [a for a, _ in draw] == ["set_draw_font", "set_draw_color", "draw_score", "draw_text", "draw_lives"]
    assert draw[2][1]["x"] == "8" and draw[2][1]["y"] == "488"
    assert draw[4][1]["sprite"] == "sprite_person" and draw[4][1]["scale"] == "0.7"
    assert [a["action"] for a in ev["no_more_lives"]["actions"]] == ["show_highscore", "restart_game"]
    assert [a["action"] for a in ev["keyboard"]["r"]["actions"]] == ["play_sound", "set_lives", "restart_room"]
    assert objects()["controller_main"].get("visible") is True and not objects()["controller_main"].get("sprite")


def test_l3_losing_the_last_life_shows_the_scores_and_restarts():
    seen = {}

    def last_life(r):
        r.lives = 1
        seen["dialogs"] = r.shown_dialogs
    log = play(room="room1", frames=40, at={5: last_life}, keys={10: pygame.K_r}, hold=2,
               watch=lambda r: (r.current_room.name, r.lives))
    assert [k for k, _ in seen["dialogs"]] == ["highscore"]
    assert log[-1] == ("room_start", 3)


def test_l3_p_in_level_1_goes_back_to_the_title_and_keeps_the_score():
    """room_start is persistent: going back to it does not create its controller
    again, so the score and lives stay (Restart Game, by contrast, rebuilds it)."""
    assert _room("room_start")["persistent"] is True

    def some_points(r):
        r.score = 30
    log = play(room="room1", frames=40, at={5: some_points}, keys={10: pygame.K_p}, hold=2,
               watch=lambda r: (r.current_room.name, r.score))
    assert log[8] == ("room1", 30) and log[-1] == ("room_start", 30)


def test_l3_modify_n_without_the_check_shows_the_notice(tmp_path):
    def unguarded(objs):
        objs["controller_main"]["events"]["keyboard_press"]["N"]["actions"] = [{"action": "next_room",
                                                                                "parameters": {}}]
        return ["controller_main"]
    project = copy_sample(tmp_path, unguarded)
    log = play(room="room5", frames=30, keys={10: pygame.K_n}, hold=2, project=project,
               watch=lambda r: (r.current_room.name, getattr(r, "_runtime_notice", None)))
    assert log[-1][0] == "room5"
    assert log[-1][1][0] == 'Next Room: "room5" is the last room, so nothing happens (controller_main)'
    plain = play(room="room5", frames=30, keys={10: pygame.K_n}, hold=2,
                 watch=lambda r: getattr(r, "_runtime_notice", None))
    assert plain[-1] is None                      # with the check: nothing, and no notice


def test_l3_modify_sweets_worth_10(tmp_path):
    def ten(objs):
        objs["obj_diamond"]["events"]["destroy"]["actions"][0]["parameters"]["value"] = "10"
        return ["obj_diamond"]
    log = play(room="room1", frames=60, at={3: put("obj_person", 224, 96)}, keys={10: pygame.K_LEFT}, hold=40,
               watch=lambda r: r.score, project=copy_sample(tmp_path, ten))
    assert log[-1] == 20


def _hud_white_pixels(project):
    shots = []
    play(room="room1", frames=6, project=project, watch=lambda r: shots.append(r.screen.copy()))
    frame = shots[-1]
    return sum(1 for x in range(0, 480, 2) for y in range(482, 512, 2) if frame.get_at((x, y))[:3] == (255, 255, 255))


def test_l3_an_invisible_controller_draws_no_hud(tmp_path):
    def hide(objs):
        objs["controller_main"]["visible"] = False
        return ["controller_main"]
    assert _hud_white_pixels(SAMPLE) > 20                      # "Score: 0" and "Lives:" in white
    assert _hud_white_pixels(copy_sample(tmp_path, hide)) == 0


def test_l3_worksheet_p_from_level_3_rebuilds_level_2_and_keeps_the_score():
    def forty(r):
        r.score = 40
    log = play(room="room3", frames=50, at={5: forty}, keys={10: pygame.K_p, 30: pygame.K_SPACE}, hold=2,
               watch=lambda r: (r.current_room.name, r.score, count(r, "obj_diamond")))
    assert log[25] == ("room2", 40, 20)         # level 2, all 20 sweets back, score kept
    assert log[-1] == ("room2", 40, 20)         # Space does nothing in a level


def test_l3_worksheet_score_in_the_collision_misses_the_blast(tmp_path):
    def moved(objs):
        ev = objs["obj_diamond"]["events"]
        ev["collision_with_obj_person"]["actions"].insert(0, ev["destroy"]["actions"].pop(0))
        return ["obj_diamond"]
    log = play(room="room4", frames=30, at={3: put_on("obj_person", "obj_trigger")},
               watch=lambda r: (count(r, "obj_diamond"), r.score), project=copy_sample(tmp_path, moved))
    assert log[-1] == (10, 0)                   # four sweets blown away, no points


def test_l3_the_goal_message_is_shown_in_the_games_language():
    from runtime.game_runner import GameRunner
    seen = {}

    def french(r):
        r.language = "fr"
        seen["dialogs"] = r.shown_dialogs
    play(room="room5", frames=30, at={4: french, 6: put_on("obj_person", "obj_goal")})
    assert "FÉLICITATIONS" in str(seen["dialogs"][0][1])


# ------------------------------------------------------------------ lesson 4: doors

from _maze3 import remove_all  # noqa: E402


def test_l4_the_doors_step_event():
    obj = objects()["obj_door"]
    assert obj["parent"] == "wall_corner" and obj["solid"] is True
    acts = obj["events"]["step"]["actions"]
    assert [a["action"] for a in acts] == ["test_instance_count", "start_block", "play_sound",
                                           "destroy_instance", "end_block"]
    assert acts[0]["parameters"] == {"object": "obj_diamond", "number": "0", "operation": "equal"}
    assert set(obj["events"]) == {"step"}


def test_l4_level_2_has_20_sweets_and_a_door_in_front_of_the_flag():
    room = _room("room2")
    things = [(i["object_name"], i["x"], i["y"]) for i in room["instances"]]
    assert sum(1 for n, _, _ in things if n == "obj_diamond") == 20
    assert ("obj_door", 32, 64) in things and ("obj_goal", 32, 32) in things


def _keep_one_sweet(r):
    for inst in [i for i in r.current_room.instances if i.object_name == "obj_diamond"][1:]:
        r.current_room.instances.remove(inst)


def test_l4_the_door_stays_while_a_sweet_is_left_and_goes_with_the_last_one():
    log = play(room="room2", frames=30, at={4: _keep_one_sweet, 15: remove_all("obj_diamond")},
               watch=lambda r: (count(r, "obj_diamond"), count(r, "obj_door")))
    assert log[10] == (1, 1)
    assert log[-1] == (0, 0)


def test_l4_the_door_is_a_wall_for_the_cat():
    log = play(room="room2", frames=40, at={3: put("obj_person", 32, 96)}, keys={10: pygame.K_UP}, hold=20,
               watch=lambda r: (CAT(r), r.current_room.name))
    assert log[-1] == ((32, 96), "room2")       # stopped under the door, the flag out of reach


def test_l4_without_the_block_the_door_vanishes_at_once(tmp_path):
    def no_block(objs):
        acts = objs["obj_door"]["events"]["step"]["actions"]
        objs["obj_door"]["events"]["step"]["actions"] = [a for a in acts
                                                         if a["action"] not in ("start_block", "end_block")]
        return ["obj_door"]
    log = play(room="room2", frames=12, watch=lambda r: (count(r, "obj_diamond"), count(r, "obj_door")),
               project=copy_sample(tmp_path, no_block))
    assert log[-1] == (20, 0)                   # the question now guards only Play Sound


def test_l4_modify_the_door_opens_with_ten_sweets_left(tmp_path):
    def half(objs):
        objs["obj_door"]["events"]["step"]["actions"][0]["parameters"].update(number="10", operation="less_equal")
        return ["obj_door"]

    def keep(n):
        def step(r):
            for inst in [i for i in r.current_room.instances if i.object_name == "obj_diamond"][n:]:
                r.current_room.instances.remove(inst)
        return step
    log = play(room="room2", frames=30, at={4: keep(11), 15: keep(10)},
               watch=lambda r: (count(r, "obj_diamond"), count(r, "obj_door")), project=copy_sample(tmp_path, half))
    assert log[10] == (11, 1) and log[-1] == (10, 0)


def test_l4_level_3s_four_doors_open_together():
    log = play(room="room3", frames=25, at={10: remove_all("obj_diamond")},
               watch=lambda r: count(r, "obj_door"))
    assert log[8] == 4 and log[-1] == 0


def test_l4_the_game_runs_30_steps_a_second():
    assert play(frames=3, watch=lambda r: r.fps)[-1] == 30


# ------------------------------------------------------------------ lesson 5: monsters

import random  # noqa: E402

from _maze3 import instances  # noqa: E402


def test_l5_the_three_monsters():
    objs = objects()
    expect = {"monster_lr": (["left", "right"], ["reverse_horizontal"]),
              "monster_ud": (["down", "up"], ["reverse_vertical"]),
              "monster_all": (["down", "left", "right", "up"],
                              ["set_direction_speed", "check_empty", "exit_event", "set_direction_speed",
                               "check_empty", "exit_event", "set_direction_speed"])}
    for name, (dirs, wall) in expect.items():
        obj = objs[name]
        assert not obj.get("parent") and not obj.get("solid")
        create = obj["events"]["create"]["actions"]
        assert create == [{"action": "start_moving_direction", "parameters": {"directions": dirs, "speed": "32/6"}}]
        assert [a["action"] for a in obj["events"]["collision_with_wall_corner"]["actions"]] == wall
    chain = objs["monster_all"]["events"]["collision_with_wall_corner"]["actions"]
    assert [a["parameters"].get("direction") for a in chain if a["action"] == "set_direction_speed"] == \
        ["direction+90", "direction+180", "direction-90"]
    assert all(a["parameters"] == {"x": "hspeed", "y": "vspeed", "objects": "solid", "relative": True}
               for a in chain if a["action"] == "check_empty")


def _speeds(name):
    return lambda r: [(round(m.hspeed, 2), round(m.vspeed, 2)) for m in instances(r, name)]


def test_l5_start_directions_are_random_within_each_kind():
    seen = {"monster_all": set(), "monster_lr": set(), "monster_ud": set()}
    for seed in range(12):
        random.seed(seed)
        for name in seen:
            seen[name] |= set(play(room="room3", frames=4, watch=_speeds(name))[-1])
    s = round(32 / 6, 2)
    assert seen["monster_lr"] == {(-s, 0), (s, 0)}
    assert seen["monster_ud"] == {(0, -s), (0, s)}
    assert seen["monster_all"] == {(-s, 0), (s, 0), (0, -s), (0, s)}


def _one_monster(name, x, y, hspeed, vspeed):
    def setup(r):
        keep = instances(r, name)[0]
        keep.x, keep.y, keep.hspeed, keep.vspeed = x, y, hspeed, vspeed
        for other in instances(r, "monster_all") + instances(r, "monster_lr") + instances(r, "monster_ud"):
            if other is not keep:
                r.current_room.instances.remove(other)
    return setup


S = 32 / 6


@pytest.mark.parametrize("where, x, y, after", [
    ("up and down open: quarter turn (up)", 416, 96, (0, -S)),
    ("up blocked: the other quarter turn (down)", 416, 32, (0, S)),
    ("dead end: turn back", 128, 224, (-S, 0)),
])
def test_l5_monster_all_tries_turns_in_order(where, x, y, after):
    log = play(room="room3", frames=40, at={3: _one_monster("monster_all", x, y, S, 0)},
               watch=lambda r: next(((m.hspeed, m.vspeed) for m in instances(r, "monster_all")), None))
    turned = next(v for v in log[3:] if v != (S, 0))
    assert turned == pytest.approx(after, abs=0.01), where


def test_l5_monster_lr_bounces_off_a_door():
    log = play(room="room3", frames=30, at={3: _one_monster("monster_lr", 96, 224, S, 0)},
               watch=lambda r: next(((m.x, m.y, m.hspeed) for m in instances(r, "monster_lr")), None))
    assert any(h < 0 for _, _, h in log[4:])              # reversed at the door (x 160)
    assert max(x for x, _, _ in log[4:]) < 160 and {y for _, y, _ in log[4:]} == {224}


def test_l5_touching_a_monster_costs_a_life_and_restarts_the_level():
    log = play(room="room3", frames=30, at={6: put_on("obj_person", "monster_lr")},
               watch=lambda r: (r.lives, CAT(r)))
    assert log[4] == (3, (224, 384))
    assert log[-1][0] == 2 and log[-1][1] == (224, 384)    # back at the start square


def test_l5_modify_one_parent_for_the_three_monsters(tmp_path):
    def parent(objs):
        objs["obj_monster"] = {"name": "obj_monster", "sprite": "", "solid": False, "visible": True,
                               "depth": 0, "persistent": False, "parent": "", "events": {}}
        for m in ("monster_lr", "monster_ud", "monster_all"):
            objs[m]["parent"] = "obj_monster"
        ev = objs["obj_person"]["events"]
        actions = ev["collision_with_monster_lr"]["actions"]
        for m in ("monster_lr", "monster_ud", "monster_all"):
            del ev[f"collision_with_{m}"]
        ev["collision_with_obj_monster"] = {"actions": actions}
        return ["obj_monster", "monster_lr", "monster_ud", "monster_all", "obj_person"]
    project = copy_sample(tmp_path, parent)
    for name in ("monster_lr", "monster_ud", "monster_all"):
        log = play(room="room3", frames=30, at={6: put_on("obj_person", name)}, project=project,
                   watch=lambda r: r.lives)
        assert log[-1] == 2, name


def test_l5_stuck_without_relative_monster_all_always_turns_back(tmp_path):
    def absolute(objs):
        for a in objs["monster_all"]["events"]["collision_with_wall_corner"]["actions"]:
            if a["action"] == "check_empty":
                a["parameters"]["relative"] = False
        return ["monster_all"]
    log = play(room="room3", frames=40, at={3: _one_monster("monster_all", 416, 96, S, 0)},
               watch=lambda r: next(((m.hspeed, m.vspeed) for m in instances(r, "monster_all")), None),
               project=copy_sample(tmp_path, absolute))
    turned = next(v for v in log[3:] if v != (S, 0))
    assert turned == pytest.approx((-S, 0), abs=0.01)     # up was free, yet it turned back


def test_l5_worksheet_once_the_door_is_open_the_monster_goes_on():
    log = play(room="room3", frames=40, at={3: _one_monster("monster_lr", 96, 224, S, 0),
                                            4: remove_all("obj_diamond")},
               watch=lambda r: next(((m.x, m.hspeed) for m in instances(r, "monster_lr")), None))
    assert max(x for x, _ in log[5:]) > 160               # past the door's square


# ------------------------------------------------------------------ lesson 6: triggers and bombs

def test_l6_the_objects():
    objs = objects()
    trig = objs["obj_trigger"]["events"]["collision_with_obj_person"]["actions"]
    assert [a["action"] for a in trig] == ["play_sound", "change_instance", "destroy_instance"]
    assert trig[1]["parameters"] == {"target": "object", "target_object": "obj_bomb", "object": "obj_explosion",
                                     "perform_events": True}
    expl = objs["obj_explosion"]
    assert expl["depth"] == -10 and objs["obj_bomb"]["depth"] == 10 and objs["obj_bomb"]["events"] == {}
    create = expl["events"]["create"]["actions"]
    assert [a["action"] for a in create] == ["jump_to_position", "destroy_at_position", "jump_to_position"]
    assert create[1]["parameters"] == {"object": "non-solid", "x": "200+16", "y": "200+16", "relative": True,
                                       "radius": "64"}
    assert [a["action"] for a in expl["events"]["animation_end"]["actions"]] == ["destroy_instance"]


def test_l6_level_4_layout():
    things = [(i["object_name"], i["x"], i["y"]) for i in _room("room4")["instances"]]
    assert sorted((x, y) for n, x, y in things if n == "obj_bomb") == [(64, 64), (384, 64)]
    assert sorted((x, y) for n, x, y in things if n == "obj_trigger") == [(96, 416), (416, 416)]
    assert ("obj_person", 32, 416) in things and ("obj_door", 384, 416) in things


def test_l6_the_near_trigger_clears_the_passage_sweets():
    log = play(room="room4", frames=40, at={3: put("obj_person", 32, 416)}, keys={10: pygame.K_RIGHT}, hold=12,
               watch=lambda r: (count(r, "obj_bomb"), count(r, "obj_explosion"), count(r, "obj_diamond"),
                                count(r, "obj_trigger"), r.score))
    assert log[5] == (2, 0, 14, 2, 0)
    hit = next(i for i, v in enumerate(log) if v[1] == 2)
    assert log[hit][2:] == (10, 1, 20)                     # 4 sweets blown away (+20), one trigger left
    assert sum(1 for v in log if v[1] == 2) == 16          # 16 frames of explosion, about half a second


def test_l6_the_second_trigger_has_nothing_left_to_explode():
    def first_then_second(r):
        put_on("obj_person", "obj_trigger")(r)

    log = play(room="room4", frames=60, at={3: first_then_second, 40: first_then_second},
               watch=lambda r: (count(r, "obj_trigger"), count(r, "obj_explosion"), count(r, "obj_diamond")))
    assert log[38] == (1, 0, 10) and log[-1] == (0, 0, 10)


def test_l6_modify_a_smaller_blast(tmp_path):
    def smaller(objs):
        objs["obj_explosion"]["events"]["create"]["actions"][1]["parameters"]["radius"] = "32"
        return ["obj_explosion"]
    log = play(room="room4", frames=30, at={3: put_on("obj_person", "obj_trigger")},
               watch=lambda r: (count(r, "obj_diamond"), r.score), project=copy_sample(tmp_path, smaller))
    assert log[-1] == (11, 15)            # one passage sweet survives: the far one on the left, at (32, 96)


def test_l6_modify_without_the_jumps_the_explosion_destroys_itself(tmp_path):
    def no_jumps(objs):
        create = objs["obj_explosion"]["events"]["create"]["actions"]
        objs["obj_explosion"]["events"]["create"]["actions"] = [
            {"action": "destroy_at_position", "parameters": dict(create[1]["parameters"], x="16", y="16")}]
        return ["obj_explosion"]
    log = play(room="room4", frames=30, at={3: put_on("obj_person", "obj_trigger")},
               watch=lambda r: (count(r, "obj_explosion"), count(r, "obj_diamond")),
               project=copy_sample(tmp_path, no_jumps))
    assert all(e == 0 for e, _ in log)                      # never seen
    assert log[-1][1] == 10                                 # though the sweets are still blown away


def _step_on_near_plate(project):
    return play(room="room4", frames=50, at={3: put("obj_person", 32, 416)}, keys={10: pygame.K_RIGHT}, hold=12,
                project=project, watch=lambda r: (count(r, "obj_bomb"), count(r, "obj_explosion"),
                                                  count(r, "obj_diamond"), count(r, "obj_person")))


def test_l6_stuck_cases(tmp_path):
    def self_applies(objs):
        objs["obj_trigger"]["events"]["collision_with_obj_person"]["actions"][1]["parameters"]["target"] = "self"
        return ["obj_trigger"]

    def no_events(objs):
        objs["obj_trigger"]["events"]["collision_with_obj_person"]["actions"][1]["parameters"]["perform_events"] = \
            False
        return ["obj_trigger"]

    def no_end(objs):
        del objs["obj_explosion"]["events"]["animation_end"]
        return ["obj_explosion"]
    log = _step_on_near_plate(copy_sample(tmp_path / "a", self_applies))
    assert log[-1][0] == 2 and log[-1][3] == 0          # bombs stay, the cat is blown away
    log = _step_on_near_plate(copy_sample(tmp_path / "b", no_events))
    assert any(v[1] == 2 for v in log) and log[-1][2] == 14   # explosions, but nothing cleared
    log = _step_on_near_plate(copy_sample(tmp_path / "c", no_end))
    assert log[-1][1] == 2                               # explosions never go away


# ---------------------------------------------------------------- lesson 7: blocks and holes

def _place(*moves):
    """A setup step: move instance number ``idx`` of ``obj`` to (x, y), for each (obj, idx, x, y)."""
    def step(runner):
        for obj, idx, x, y in moves:
            inst = instances(runner, obj)[idx]
            inst.x, inst.y = x, y
    return step


def _blocks_holes_cat(runner):
    cat = instances(runner, "obj_person")
    return (sorted((b.x, b.y) for b in instances(runner, "obj_block")),
            sorted((h.x, h.y) for h in instances(runner, "obj_hole")),
            (cat[0].x, cat[0].y) if cat else None)


def _push(start_cat, key, project=None, block=None, frames=40):
    moves = [("obj_person", 0) + start_cat] + ([("obj_block", 0) + block] if block else [])
    return play(room="room5", frames=frames, at={3: _place(*moves)}, keys={10: key}, hold=6, project=project,
                watch=_blocks_holes_cat)


def _without_monsters(tmp_path, edit=None):
    proj = copy_sample(tmp_path, edit)
    for path in (proj / "rooms" / "room5.json",):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["instances"] = [i for i in data["instances"] if i["object_name"] != "monster_lr"]
        path.write_text(json.dumps(data), encoding="utf-8")
    pj = json.loads((proj / "project.json").read_text(encoding="utf-8"))
    room = pj["assets"]["rooms"]["room5"]
    room["instances"] = [i for i in room.get("instances", []) if i["object_name"] != "monster_lr"]
    (proj / "project.json").write_text(json.dumps(pj), encoding="utf-8")
    return proj


def test_l7_the_objects():
    objs = objects()
    block, hole = objs["obj_block"], objs["obj_hole"]
    assert block["parent"] == hole["parent"] == "wall_corner" and block["solid"] and hole["solid"]
    acts = block["events"]["collision_with_obj_person"]["actions"]
    assert [a["action"] for a in acts] == ["check_empty", "start_block", "play_sound", "jump_to_position",
                                           "end_block", "else_action", "start_block", "if_collision",
                                           "jump_to_position", "end_block"]
    assert acts[0]["parameters"] == {"x": "8*other.hspeed", "y": "8*other.vspeed", "relative": True,
                                     "objects": "all"}
    assert acts[7]["parameters"]["object"] == "obj_hole"
    assert [(a["action"], a["parameters"].get("target")) for a in hole["events"]["collision_with_obj_block"]
            ["actions"]] == [("play_sound", None), ("destroy_instance", "other"), ("destroy_instance", None)]
    cat = objs["obj_person"]["events"]["collision_with_obj_block"]["actions"]
    assert [a["action"] for a in cat] == ["comment", "snap_to_grid"]


def test_l7_level_5_layout():
    things = [(i["object_name"], i["x"], i["y"]) for i in _room("room5")["instances"]]
    assert sorted((x, y) for n, x, y in things if n == "obj_block") == [(64, 320), (160, 128), (192, 96),
                                                                        (192, 128)]
    assert sorted((x, y) for n, x, y in things if n == "obj_hole") == [(320, 32), (352, 32), (384, 32)]
    assert sorted((x, y) for n, x, y in things if n == "obj_goal") == [(96, 416), (416, 32)]
    assert ("obj_person", 32, 416) in things


def test_l7_a_push_moves_the_block_one_square_and_the_cat_walks_on():
    log = _push((160, 96), pygame.K_RIGHT)
    assert (224, 96) in log[-1][0] and log[-1][2] == (192, 96)


def test_l7_a_block_against_a_wall_or_another_block_does_not_move():
    log = _push((384, 96), pygame.K_RIGHT, block=(416, 96))
    assert (416, 96) in log[-1][0] and log[-1][2] == (384, 96)
    log = _push((128, 128), pygame.K_RIGHT)                  # (160,128) then (192,128)
    assert log[-1][0] == log[5][0] and log[-1][2] == (128, 128)


def test_l7_a_block_pushed_into_a_hole_fills_it():
    log = _push((256, 32), pygame.K_RIGHT, block=(288, 32))
    assert len(log[-1][0]) == 3 and log[-1][1] == [(352, 32), (384, 32)] and log[-1][2] == (288, 32)


def test_l7_the_cat_cannot_walk_into_a_hole():
    log = _push((288, 32), pygame.K_RIGHT)
    assert log[-1][2] == (288, 32) and len(log[-1][1]) == 3


def test_l7_the_near_flag_ends_the_game_at_once():
    runner = {}
    log = play(room="room5", frames=40, keys={10: pygame.K_RIGHT}, hold=14,
               watch=lambda r: runner.setdefault("r", r) and r.current_room.name)
    assert log[-1] == "room_start" and [d[0] for d in runner["r"].shown_dialogs] == ["message", "highscore"]


SOLUTION_5 = ("UUUU" "U" "RRRRRRRR" "UU" "UUU" "LL"        # up to the blocks
              "LL" "RRDDLLLU" "UU" "LU" "RRRRRR"           # first block: hole 1
              "LLLDDRDDL" "UUU" "LU" "RRRRR"               # second block: hole 2
              "LLLLDDDDL" "UUU" "LU" "RRRRRRR" "RR")       # third block: hole 3, then the top flag


def test_l7_level_5_can_be_solved_with_three_blocks(tmp_path):
    keymap = {"U": pygame.K_UP, "D": pygame.K_DOWN, "L": pygame.K_LEFT, "R": pygame.K_RIGHT}
    runner = {}

    def watch(r):
        runner["r"] = r
        return (r.current_room.name, len(instances(r, "obj_hole")), len(instances(r, "obj_block")))
    log = play(project=_without_monsters(tmp_path), room="room5", frames=20 + 10 * len(SOLUTION_5) + 20,
               keys={20 + 10 * i: keymap[m] for i, m in enumerate(SOLUTION_5)}, hold=4, watch=watch)
    last_in_room5 = [v for v in log if v[0] == "room5"][-1]
    assert last_in_room5[1:] == (0, 1)                       # every hole filled, the spare block left
    assert log[-1][0] == "room_start" and [d[0] for d in runner["r"].shown_dialogs] == ["message", "highscore"]


def test_l7_stuck_without_the_cats_block_event_the_cat_freezes(tmp_path):
    def no_event(objs):
        del objs["obj_person"]["events"]["collision_with_obj_block"]
        return ["obj_person"]
    log = play(room="room5", frames=60, at={3: _place(("obj_person", 0, 160, 96))},
               keys={10: pygame.K_RIGHT, 30: pygame.K_RIGHT, 45: pygame.K_LEFT}, hold=6,
               project=copy_sample(tmp_path, no_event), watch=_blocks_holes_cat)
    assert (224, 96) in log[-1][0] and log[-1][2] == (164, 96)  # one push, then stuck off the grid


def test_l7_stuck_without_else_no_block_goes_into_a_hole(tmp_path):
    def no_else(objs):
        acts = objs["obj_block"]["events"]["collision_with_obj_person"]["actions"]
        del acts[5:]
        return ["obj_block"]
    log = _push((256, 32), pygame.K_RIGHT, block=(288, 32), project=copy_sample(tmp_path, no_else))
    assert (288, 32) in log[-1][0] and len(log[-1][1]) == 3


def test_l7_stuck_without_if_collision_a_block_goes_into_the_wall(tmp_path):
    def no_if(objs):
        acts = objs["obj_block"]["events"]["collision_with_obj_person"]["actions"]
        del acts[7]
        return ["obj_block"]
    log = _push((384, 96), pygame.K_RIGHT, block=(416, 96), project=copy_sample(tmp_path, no_if))
    assert (448, 96) in log[-1][0]


def test_l7_modify_16_makes_blocks_jump_two_squares_even_over_a_block(tmp_path):
    def sixteen(objs):
        for a in objs["obj_block"]["events"]["collision_with_obj_person"]["actions"]:
            for k in ("x", "y"):
                if k in a["parameters"]:
                    a["parameters"][k] = a["parameters"][k].replace("8*", "16*")
        return ["obj_block"]
    proj = copy_sample(tmp_path, sixteen)
    log = _push((160, 96), pygame.K_RIGHT, project=proj)
    assert (256, 96) in log[-1][0]                          # two squares
    log = _push((128, 128), pygame.K_RIGHT, project=proj)
    assert (224, 128) in log[-1][0] and (192, 128) in log[-1][0]   # the first block jumped over the second


def test_l7_challenge_hint_a_rock_pushed_only_left_and_right(tmp_path):
    def left_right(objs):
        for a in objs["obj_block"]["events"]["collision_with_obj_person"]["actions"]:
            if "y" in a["parameters"]:
                a["parameters"]["y"] = "0"
        return ["obj_block"]
    proj = copy_sample(tmp_path, left_right)
    assert (64, 320) in _push((64, 352), pygame.K_UP, project=proj)[-1][0]       # pushed up: stays
    assert (224, 96) in _push((160, 96), pygame.K_RIGHT, project=proj)[-1][0]    # pushed right: moves
