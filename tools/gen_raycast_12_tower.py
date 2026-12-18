#!/usr/bin/env python3
"""Generate the raycast_12 sample ("Five Flights" / « Cinq volées »).

raycast_11 built ONE switchback: two flights and a landing, free-standing.
This chains FIVE flights end to end, climbing a total of 80 px (5 x 16 px),
alternating direction every flight exactly like a real multi-storey
building's staircase -- each flight is a brand new lane (height is a
function of room position, so "the same stairwell footprint at a higher
floor" literally can't exist in a single room; every flight needs its own
patch of floor, offset further east and higher up than the last).

    python tools/gen_raycast_12_tower.py            # (re)write examples/raycast_12
    python tools/gen_raycast_12_tower.py --check    # exit 1 if the files differ

The level (cells, x right, y down; 28 x 16 cells of 32 px):

* a solid border, with open floor inside it on every side of the structure;
* FIVE LANES, one per flight, laid out west to east, each 3 cells wide with
  a 1-cell gap before the next. Lane 0, 2, 4 climb NORTH (rows 10 -> 9);
  lane 1, 3 climb SOUTH (rows 9 -> 10 -> 11) -- the alternation is what
  makes consecutive flights connect without walking back through the one
  before it, the same switchback idea as raycast_11, just repeated;
* a LANDING after every lane but the last: two rows deep (7-8 north of an
  even lane, 11-12 south of an odd one), spanning from that lane's columns
  through the next lane's, at the height the finishing lane just reached --
  which is exactly the height the next lane's own climb continues from;
* the player starts south of lane 0 (6, 13) facing north; the GOAL sits on
  top of lane 4, at 80 px -- five flights, four landings, one continuous
  climb (`tests/test_raycast_12_sample.py` drives the whole route).

Six of the ten step heights used here (40, 48, 56, 64, 72, 80) are new --
raycast_5's four (8, 16, 24, 32) only cover the first two flights -- so this
sample draws its own extra step sprites, continuing the same shading ramp.
"""
import json
import shutil
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "raycast_12"
CELL = 32
SIZE_X = 28
SIZE_Y = 16
STAMP = "2026-11-30T00:00:00.000000"     # fixed, so regenerating changes nothing

N_FLIGHTS = 5
RISER = 8                                 # px per step, well under Max Step (12)
RISE_PER_FLIGHT = 2 * RISER               # 16 px: two risers, same as raycast_11's lanes
LANE_COLS = [(5 + 4 * i, 6 + 4 * i, 7 + 4 * i) for i in range(N_FLIGHTS)]
NORTH_ROWS = (10, 9, 8)                   # riser 0, top (x2, to reach the landing's own width)
SOUTH_ROWS = (9, 10, 11)                  # riser 0, top (x2, mirrors NORTH_ROWS)
NORTH_LANDING_ROWS = (7, 8)
SOUTH_LANDING_ROWS = (11, 12)
START = (6, 13)
TOP_HEIGHT = N_FLIGHTS * RISE_PER_FLIGHT  # 80
# The deepest row of the final lane's top platform (not its nearest edge),
# so the player's sprite centre has settled at the full TOP_HEIGHT -- not
# still mid-transition from the last riser -- before the goal's own
# bounding box is close enough to collide (the same apex-too-small bug
# raycast_9's single-cell pyramid summit hit first).
GOAL = (LANE_COLS[-1][1], NORTH_ROWS[-1] if (N_FLIGHTS - 1) % 2 == 0 else SOUTH_ROWS[-1])

EXISTING_STEP_HEIGHTS = (8, 16, 24, 32)   # already in raycast_5
NEW_STEP_HEIGHTS = tuple(h for h in range(8, TOP_HEIGHT + 1, RISER)
                         if h not in EXISTING_STEP_HEIGHTS)
ALL_STEP_HEIGHTS = EXISTING_STEP_HEIGHTS + NEW_STEP_HEIGHTS

COPIED_SPRITES = {
    name: "raycast_5" for name in
    ("spr_wall_texture", "spr_floor", "spr_ceiling", "spr_person", "spr_goal", "spr_wall")
}
COPIED_STEP_SPRITES = {h: "raycast_5" for h in EXISTING_STEP_HEIGHTS}


def _sprite_meta(name, w=32, h=32):
    return {"name": name, "asset_type": "sprite", "file_path": f"sprites/{name}.png",
            "width": w, "height": h, "origin_x": 0, "origin_y": 0, "precise": False,
            "frames": 1, "frame_width": w, "frame_height": h,
            "animation_type": "single", "speed": 10.0, "imported": False,
            "created": STAMP, "modified": STAMP}


def _write_png(path, rgb):
    """A 32x32 flat square with a darker 1-px border (room-editor look only:
    steps and walls are never drawn as sprites in the first-person view)."""
    edge = tuple(max(0, c - 40) for c in rgb)
    rows = []
    for y in range(32):
        row = bytearray([0])
        for x in range(32):
            row += bytes(edge if x in (0, 31) or y in (0, 31) else rgb)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    path.write_bytes(png)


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
    for i, cols in enumerate(LANE_COLS):
        base = i * RISE_PER_FLIGHT
        if i % 2 == 0:                    # climbs north
            if gy == NORTH_ROWS[0] and gx in cols:
                return base + RISER
            if gy in NORTH_ROWS[1:] and gx in cols:
                return base + RISE_PER_FLIGHT
        else:                              # climbs south
            if gy == SOUTH_ROWS[0] and gx in cols:
                return base + RISER
            if gy in SOUTH_ROWS[1:] and gx in cols:
                return base + RISE_PER_FLIGHT
    for i in range(N_FLIGHTS - 1):
        lo, hi = LANE_COLS[i][0], LANE_COLS[i + 1][-1]
        rows = NORTH_LANDING_ROWS if i % 2 == 0 else SOUTH_LANDING_ROWS
        if gy in rows and lo <= gx <= hi:
            return (i + 1) * RISE_PER_FLIGHT
    return None


def objects():
    move = lambda d: {"actions": [_act("set_direction_speed", direction=d, speed="3")]}  # noqa: E731
    person = _obj("obj_person", "spr_person", {
        "create": {"actions": [
            _act("enable_raycast_view", camera_object="", fov="66", cell_size="32",
                 render_distance="20", wall_texture="spr_wall_texture", sky_texture="",
                 floor_texture="spr_floor", ceiling_texture="spr_ceiling",
                 wall_color="#993333", floor_color="#464632", ceiling_color="#87CEEB",
                 wall_height="4", max_step="12"),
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
            _message("Five flights, four landings, one climb -- the top!",
                     "Cinq volées, quatre paliers, une seule montée -- le "
                     "sommet !"),
            _act("restart_game")], "target_object": "obj_goal"},
        "draw": {"actions": [_act("draw_minimap", x="8", y="8", size="96",
                                  mark_object="obj_goal", mark_color="#40e0ff")]},
    })
    objs = {
        "obj_wall": _obj("obj_wall", "spr_wall", {}, solid=True),
        "obj_person": person,
        "obj_goal": _obj("obj_goal", "spr_goal", {}),
    }
    for h in ALL_STEP_HEIGHTS:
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
    for h in ALL_STEP_HEIGHTS:
        meta[f"spr_step_{h}"] = _sprite_meta(f"spr_step_{h}")
    return meta


def project():
    return {
        "name": "raycast_12", "version": "1.0", "created": STAMP, "modified": STAMP,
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
    for h, src in COPIED_STEP_SPRITES.items():
        shutil.copyfile(ROOT / "examples" / src / "sprites" / f"spr_step_{h}.png",
                        out / "sprites" / f"spr_step_{h}.png")
    for i, h in enumerate(NEW_STEP_HEIGHTS):
        shade = min(255, 90 + (len(EXISTING_STEP_HEIGHTS) + i) * 30)
        _write_png(out / "sprites" / f"spr_step_{h}.png", (shade, shade, int(shade * 0.8)))


def check(out=OUT):
    bad = [rel for rel, text in files().items()
           if not (out / rel).exists() or (out / rel).read_text(encoding="utf-8") != text]
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        diff = check()
        print("raycast_12 differs from the generator:" if diff else "raycast_12 is up to date", *diff)
        sys.exit(1 if diff else 0)
    write()
    print("wrote", OUT)
