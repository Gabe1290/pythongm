#!/usr/bin/env python3
"""Generate the raycast_10 sample ("The Mesa" / « Le plateau »).

The user's own sketch for this one: a single straight run of stairs rising
from the main floor up to a flat top, and a second run coming back DOWN the
other side -- both standing free, with open floor to their sides, not inside
a walled corridor like raycast_5's staircase. The engine's floor heights
clamp to [0, max] (extensions/raycast_2_5d/heights.py -- "no pits"), so a
literal sunken pit below the room's own floor isn't buildable; this sample
reads the sketch as "up, then down, both measured from the SAME floor" --
a free-standing elevated platform (the mesa) with a staircase at each of its
two short ends, open floor all round it on the other two sides.

    python tools/gen_raycast_10_mesa.py            # (re)write examples/raycast_10
    python tools/gen_raycast_10_mesa.py --check    # exit 1 if the files differ

The level (cells, x right, y down; 21 x 13 cells of 32 px):

* a solid border, with open floor inside it on every side of the structure;
* a 7 x 7 mesa at 32 px (cols 7-13, rows 3-9), with a 3-wide staircase
  (8, 16, 24 px) at its WEST end (cols 4-6) and a mirrored one at its EAST
  end (cols 14-16) -- the two stair strips are the only way up: the mesa's
  north and south edges are a single 32-px step, far more than Max Step, so
  they block like a wall even though nothing is drawn there;
* the player starts west of the west staircase (2, 6) facing east, and the
  GOAL sits east of the east staircase (18, 6) -- walking straight ahead the
  whole way climbs the west stairs, crosses the mesa, descends the east
  stairs and reaches the goal, with no turn needed
  (`tests/test_raycast_10_sample.py` traces the floor height the whole way).

Art, wall height (3 cells) and max_step (12 px) are reused verbatim from
raycast_5 -- same step heights, same climbing rules, only the layout differs.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "raycast_10"
CELL = 32
SIZE_X = 21
SIZE_Y = 13
STAMP = "2026-11-30T00:00:00.000000"     # fixed, so regenerating changes nothing

MESA_X = range(7, 14)                     # cols 7..13 (7 wide)
MESA_Y = range(3, 10)                     # rows 3..9 (7 tall)
WEST_STAIRS = {4: 8, 5: 16, 6: 24}         # col -> height, rows MESA_Y
EAST_STAIRS = {14: 24, 15: 16, 16: 8}      # mirrored
START = (2, 6)
GOAL = (18, 6)

# raycast_5 already has every sprite this sample needs.
COPIED_SPRITES = {
    name: "raycast_5" for name in
    ("spr_wall_texture", "spr_floor", "spr_ceiling", "spr_person", "spr_goal",
     "spr_wall", "spr_step_8", "spr_step_16", "spr_step_24", "spr_step_32")
}


def _act(action, **params):
    return {"action": action, "parameters": params}


def _message(en, fr):
    return _act("show_message", message=en, message_translations={"fr": fr})


def _obj(name, sprite, events, solid=False, visible=True):
    return {"name": name, "asset_type": "object", "sprite": sprite, "visible": visible,
            "solid": solid, "persistent": False, "depth": 0, "parent": "",
            "events": events}


def cell_height(gx, gy):
    """The floor height at this cell, or None for plain floor (height 0)."""
    if gx in MESA_X and gy in MESA_Y:
        return 32
    if gx in WEST_STAIRS and gy in MESA_Y:
        return WEST_STAIRS[gx]
    if gx in EAST_STAIRS and gy in MESA_Y:
        return EAST_STAIRS[gx]
    return None


def objects():
    move = lambda d: {"actions": [_act("set_direction_speed", direction=d, speed="3")]}  # noqa: E731
    person = _obj("obj_person", "spr_person", {
        "create": {"actions": [
            _act("enable_raycast_view", camera_object="", fov="66", cell_size="32",
                 render_distance="20", wall_texture="spr_wall_texture", sky_texture="",
                 floor_texture="spr_floor", ceiling_texture="spr_ceiling",
                 wall_color="#993333", floor_color="#464632", ceiling_color="#87CEEB",
                 wall_height="3", max_step="12"),
            _act("set_facing_angle", angle="0", relative=False)]},
        "keyboard": {
            "up": move("facing_angle"),
            "down": move("facing_angle+180"),
            "left": {"actions": [_act("set_facing_angle", angle="3", relative=True)]},
            "right": {"actions": [_act("set_facing_angle", angle="-3", relative=True)]},
            "nokey": {"actions": [_act("set_direction_speed", direction="0", speed="0")]}},
        # Empty, but registering it is what makes solid walls block the
        # player (see the raycast_1 sample notes).
        "collision_with_obj_wall": {"actions": [], "target_object": "obj_wall"},
        "collision_with_obj_goal": {"actions": [
            _message("Up the west stairs, across the mesa, down the east "
                     "stairs -- you made it!",
                     "Monté par l'escalier ouest, traversé le plateau, "
                     "descendu par l'escalier est -- tu y es arrivé !"),
            _act("restart_game")], "target_object": "obj_goal"},
        "draw": {"actions": [_act("draw_minimap", x="8", y="8", size="96",
                                  mark_object="obj_goal", mark_color="#40e0ff")]},
    })
    objs = {
        "obj_wall": _obj("obj_wall", "spr_wall", {}, solid=True),
        "obj_person": person,
        "obj_goal": _obj("obj_goal", "spr_goal", {}),
    }
    for h in (8, 16, 24, 32):
        objs[f"obj_step_{h}"] = _obj(f"obj_step_{h}", f"spr_step_{h}", {
            "create": {"actions": [_act("set_floor_height", height=str(h),
                                        top_texture="", side_texture="")]}})
    return objs


def instances():
    inst = []

    def add(obj, gx, gy):
        inst.append({"object_name": obj, "x": gx * CELL, "y": gy * CELL,
                     "rotation": 0, "scale_x": 1.0, "scale_y": 1.0, "visible": True})
    for g in range(SIZE_X):
        for gy in (0, SIZE_Y - 1):
            add("obj_wall", g, gy)
    for g in range(1, SIZE_Y - 1):
        for gx in (0, SIZE_X - 1):
            add("obj_wall", gx, g)
    for gy in range(SIZE_Y):
        for gx in range(SIZE_X):
            h = cell_height(gx, gy)
            if h is not None:
                add(f"obj_step_{h}", gx, gy)
    add("obj_goal", *GOAL)
    add("obj_person", *START)
    return inst


def room():
    inst = instances()
    return {"name": "room0", "asset_type": "room", "width": SIZE_X * CELL,
            "height": SIZE_Y * CELL, "background_color": "#202020",
            "background_image": "", "tile_horizontal": False, "tile_vertical": False,
            "instance_count": len(inst), "instances": inst, "tiles": [],
            "created": STAMP, "modified": STAMP, "imported": False}


def sprites():
    meta = {}
    for name, src in COPIED_SPRITES.items():
        m = json.loads((ROOT / "examples" / src / "sprites" / f"{name}.json").read_text(encoding="utf-8"))
        m.update(created=STAMP, modified=STAMP)
        meta[name] = m
    return meta


def project():
    return {
        "name": "raycast_10", "version": "1.0", "created": STAMP, "modified": STAMP,
        "settings": {"window_title": "", "window_width": 640, "window_height": 480,
                     "room_speed": 30, "fullscreen": False, "starting_lives": 3,
                     "show_lives_in_caption": False, "starting_score": 0,
                     "show_score_in_caption": False, "starting_health": 100,
                     "show_health_in_caption": False, "blockly_preset": "full",
                     "starting_room": "room0"},
        "assets": {"sprites": sprites(), "sounds": {}, "backgrounds": {},
                   "objects": objects(), "rooms": {"room0": room()},
                   "scripts": {}, "fonts": {}, "data": {}},
    }


def _dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def files():
    """{relative path: text} for every generated JSON file."""
    proj = project()
    out = {"project.json": _dump(proj), "rooms/room0.json": _dump(proj["assets"]["rooms"]["room0"])}
    for name, obj in proj["assets"]["objects"].items():
        out[f"objects/{name}.json"] = _dump(obj)
    for name, spr in proj["assets"]["sprites"].items():
        out[f"sprites/{name}.json"] = _dump(spr)
    return out


def write(out=OUT):
    for rel, text in files().items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for name, src in COPIED_SPRITES.items():
        shutil.copyfile(ROOT / "examples" / src / "sprites" / f"{name}.png",
                        out / "sprites" / f"{name}.png")


def check(out=OUT):
    bad = [rel for rel, text in files().items()
           if not (out / rel).exists() or (out / rel).read_text(encoding="utf-8") != text]
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        diff = check()
        print("raycast_10 differs from the generator:" if diff else "raycast_10 is up to date", *diff)
        sys.exit(1 if diff else 0)
    write()
    print("wrote", OUT)
