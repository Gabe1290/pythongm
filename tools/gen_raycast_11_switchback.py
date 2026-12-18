#!/usr/bin/env python3
"""Generate the raycast_11 sample ("The Switchback" / « L'escalier à retour »).

What the user actually meant by "stacked vertically one above the other":
a real building's switchback (dog-leg) staircase -- climb one flight to a
landing, turn, and the RETURN flight runs back the other way, directly
alongside the first one, to reach a higher landing. raycast_7 already builds
this shape, but enclosed in a walled stairwell inside its own room. This
sample builds the exact same two-flights-plus-landing shape FREE-STANDING,
in the open middle of a single room: no walls anywhere near either flight,
a gap of open floor between the two lanes, and a connecting landing on top.

    python tools/gen_raycast_11_switchback.py            # (re)write examples/raycast_11
    python tools/gen_raycast_11_switchback.py --check    # exit 1 if the files differ

The level (cells, x right, y down; 15 x 15 cells of 32 px):

* a solid border, with open floor inside it on every side of the structure;
* LANE A (cols 5-7, the first flight): rows 10/9 at 8/16 px, rising north;
* a LANDING (rows 7-8, cols 5-11 -- the full width, including the gap
  column between the two lanes) at 16 px, wide enough to turn on;
* LANE B (cols 9-11, the return flight): rows 9/10/11 at 24/32/32 px, rising
  SOUTH -- the opposite direction from lane A, which is what makes this a
  switchback rather than a single straight run;
* column 8, between the two lanes, stays plain floor (0 px) at every row
  except the landing -- open space, not a wall, the whole way up;
* the player starts south of lane A (6, 13) facing north; walking straight
  ahead climbs lane A to the landing, a turn right and a few steps east
  cross onto lane B, and a second turn right climbs lane B to the GOAL on
  the top platform (10, 11) (`tests/test_raycast_11_sample.py` drives this
  exact turn-by-turn route through the real GameRunner).

Art, wall height (3 cells) and max_step (12 px) are reused verbatim from
raycast_5 -- same four step heights as raycast_9/10, only the layout differs.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "raycast_11"
CELL = 32
SIZE = 15
STAMP = "2026-11-30T00:00:00.000000"     # fixed, so regenerating changes nothing

LANE_A_COLS = (5, 6, 7)
LANE_B_COLS = (9, 10, 11)
LANDING_ROWS = (7, 8)                     # two rows deep -- room to turn on
LANDING_COLS = range(5, 12)               # 5..11, the full width (incl. the gap)
START = (6, 13)
GOAL = (10, 11)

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
    if gy in LANDING_ROWS and gx in LANDING_COLS:
        return 16
    if gx in LANE_A_COLS:
        if gy == 10:
            return 8
        if gy == 9:
            return 16
    if gx in LANE_B_COLS:
        if gy == 9:
            return 24
        if gy in (10, 11):
            return 32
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
            _act("set_facing_angle", angle="90", relative=False)]},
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
            _message("Up lane A, across the landing, up lane B -- the "
                     "switchback is climbed!",
                     "Monté par la volée A, traversé le palier, monté par "
                     "la volée B -- l'escalier à retour est gravi !"),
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
    for g in range(SIZE):
        for gx, gy in ((g, 0), (g, SIZE - 1)):
            add("obj_wall", gx, gy)
    for g in range(1, SIZE - 1):
        for gx, gy in ((0, g), (SIZE - 1, g)):
            add("obj_wall", gx, gy)
    for gy in range(SIZE):
        for gx in range(SIZE):
            h = cell_height(gx, gy)
            if h is not None:
                add(f"obj_step_{h}", gx, gy)
    add("obj_goal", *GOAL)
    add("obj_person", *START)
    return inst


def room():
    inst = instances()
    return {"name": "room0", "asset_type": "room", "width": SIZE * CELL,
            "height": SIZE * CELL, "background_color": "#202020",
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
        "name": "raycast_11", "version": "1.0", "created": STAMP, "modified": STAMP,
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
        print("raycast_11 differs from the generator:" if diff else "raycast_11 is up to date", *diff)
        sys.exit(1 if diff else 0)
    write()
    print("wrote", OUT)
