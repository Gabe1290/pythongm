#!/usr/bin/env python3
"""Generate the raycast_7 sample ("The Building" / « L'immeuble »).

Builds on raycast_6: the 2.5D view cannot put a floor above another floor, so a three-storey
building is THREE ROOMS, one per storey, joined by stairs and Go to Room Seamlessly. Unlike
raycast_6, the storeys are at their REAL heights: the whole first floor is a raised floor 64 px up
(one Set Floor Height object per cell), the second floor 128 px up, and the stairs between them
climb those 64 px in 8 steps of 8 px. Because the view height is carried across the jump, the
player walks up the stairs and arrives on the next storey without the view moving at all.

    python tools/gen_raycast_7_building.py            # (re)write examples/raycast_7
    python tools/gen_raycast_7_building.py --check    # exit 1 if the files differ

tests/test_raycast_7_sample.py pins the committed files against this generator and plays the
building through the real GameRunner.

The building is 17 x 17 cells of 32 px (x right, y down), the same footprint in every room:

* STAIRWELL A (ground -> first floor), on the east side, x 14-15: a bottom landing (rows 13-14,
  height 0), 7 steps rising northward (rows 12 .. 6, 8 .. 56 px) and a top landing (rows 3-5, 64 px).
* STAIRWELL B (first -> second floor), on the west side, x 1-2: a bottom landing (rows 2-4, 64 px),
  7 steps rising southward (rows 5 .. 11, 72 .. 120 px) and a top landing (rows 12-13, 128 px).

Each stairwell is enclosed by walls and has a side door at each end into a short VESTIBULE
(2 x 2 cells). The stairwell and both vestibules are IDENTICAL in the two rooms the stairwell joins
-- that is what makes the jump invisible -- and only the far end of each vestibule differs: open
on the storey it belongs to, walled on the other. A vestibule that belongs to another storey is a
small walled block in the hall.

Each room carries a MARKER for each of its stairwells (at the same spot in both rooms) and a line
of GATES across the stairs: walking up through `obj_gate_up_*` jumps to the room above, walking
down through `obj_gate_down_*` to the room below. A room's down gate is two rows below the up gate
of the room under it, so arriving never lands on the gate that would send you back.

* room0 "Ground floor": hall at 0 px, ceiling 96 px (lowered), stairwell A; stairwell B is a walled
  block. The player starts here, facing stairwell A's door.
* room1 "First floor": hall at 64 px, ceiling 160 px (lowered), both stairwells.
* room2 "Second floor": hall at 128 px under the room's own ceiling (224 px); stairwell A is a
  walled block; the flags in the middle of the hall end the game.

A 2 x 2 pillar in the middle of the ground and first floors (where the second floor has its flags)
helps finding your way.
"""
import json
import shutil
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "raycast_7"
CELL = 32
SIZE = 17
STAMP = "2026-11-30T00:00:00.000000"     # fixed, so regenerating changes nothing

STOREY = 64                               # height of one storey, px (8 steps of 8)
WALL_HEIGHT = 7                           # cells: the room ceiling, 224 px = 2 storeys + 96
FLOOR = {0: 0, 1: STOREY, 2: 2 * STOREY}  # each room's hall floor
CEILING = {0: 96, 1: STOREY + 96}         # each room's lowered hall ceiling (room2: the room's own)

# Stairwell A: ground -> first floor (east side, rising northward)
A_X = (14, 15)
A_ROWS = range(3, 15)
A_HEIGHT = {13: 0, 14: 0, 12: 8, 11: 16, 10: 24, 9: 32, 8: 40, 7: 48, 6: 56, 5: 64, 4: 64, 3: 64}
A_WALL_X = 13                             # its west wall; doors at rows 13-14 and 3-4
A_LOW_DOOR, A_HIGH_DOOR = (13, 14), (3, 4)
A_VEST_X = (11, 12)                       # both vestibules; their far end is x = 10
A_FAR_X = 10

# Stairwell B: first -> second floor (west side, rising southward)
B_X = (1, 2)
B_ROWS = range(2, 14)
B_HEIGHT = {2: 64, 3: 64, 4: 64, 5: 72, 6: 80, 7: 88, 8: 96, 9: 104, 10: 112, 11: 120,
            12: 128, 13: 128}
B_WALL_X = 3                              # its east wall; doors at rows 2-3 and 12-13
B_LOW_DOOR, B_HIGH_DOOR = (2, 3), (12, 13)
B_VEST_X = (4, 5)                         # both vestibules; their far end is x = 6
B_FAR_X = 6

MARKER_A = (14, 9)
MARKER_B = (1, 8)
GATE_UP_A, GATE_DOWN_A = 8, 11            # rows: up in room0, down in room1 (two rows lower)
GATE_UP_B, GATE_DOWN_B = 9, 6             # rows: up in room1, down in room2 (two rows "lower")
PILLAR = ((7, 7), (8, 7), (7, 8), (8, 8))
START = (6, 13)                           # ground floor, facing east, towards stairwell A

STEP_HEIGHTS = tuple(sorted({h for h in list(A_HEIGHT.values()) + list(B_HEIGHT.values())
                             if h and h % STOREY}))      # the stair steps, not the floors

COPIED_SPRITES = {                        # name -> source sample
    "spr_wall_texture": "raycast_4", "spr_floor": "raycast_4",
    "spr_ceiling": "raycast_4", "spr_person": "raycast_4",
    "spr_goal": "raycast_1",
}
PLACEHOLDERS = {                          # name -> rgb (room-editor look only)
    "spr_wall": (60, 60, 60), "spr_ceil": (70, 110, 150),
    "spr_marker": (200, 160, 40), "spr_gate": (160, 60, 160),
    "spr_floor_1": (150, 130, 90), "spr_floor_2": (110, 80, 50),
}
TEXTURES = ("spr_tiles", "spr_planks")    # drawn by this script: the upper floors' textures


# --- PNG writing (no pygame needed) -------------------------------------------------------------

def _png(pixel):
    """A 32x32 RGB PNG; pixel(x, y) -> (r, g, b)."""
    raw = b"".join(bytes([0]) + b"".join(bytes(pixel(x, y)) for x in range(32))
                   for y in range(32))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def _placeholder(rgb):
    edge = tuple(max(0, c - 40) for c in rgb)
    return _png(lambda x, y: edge if x in (0, 31) or y in (0, 31) else rgb)


def _grain(x, y, k):
    """A small deterministic variation, -k .. k."""
    return ((x * 7 + y * 13 + (x * y) % 5) % (2 * k + 1)) - k


def _tiles(x, y):
    """First floor: 16-px stone tiles with grey joints."""
    if x % 16 in (0, 15) or y % 16 in (0, 15):
        return (95, 95, 100)
    base = (170, 160, 140) if (x // 16 + y // 16) % 2 == 0 else (150, 140, 122)
    g = _grain(x, y, 4)
    return tuple(c + g for c in base)


def _planks(x, y):
    """Second floor: 8-px wooden planks, seams staggered."""
    if y % 8 == 7 or (x + (y // 8) * 11) % 32 == 0:
        return (60, 38, 20)
    g = _grain(x, y // 2, 6)
    shade = 8 if (y // 8) % 2 else 0
    return (128 + g - shade, 84 + g // 2 - shade, 44 - shade)


# --- objects ------------------------------------------------------------------------------------

def _sprite_meta(name, w=32, h=32):
    return {"name": name, "asset_type": "sprite", "file_path": f"sprites/{name}.png",
            "width": w, "height": h, "origin_x": 0, "origin_y": 0, "precise": False,
            "frames": 1, "frame_width": w, "frame_height": h,
            "animation_type": "single", "speed": 10.0, "imported": False,
            "created": STAMP, "modified": STAMP}


def _obj(name, sprite, events, solid=False, visible=True):
    return {"name": name, "asset_type": "object", "sprite": sprite, "visible": visible,
            "solid": solid, "persistent": False, "depth": 0, "parent": "",
            "events": events}


def _act(action, **params):
    return {"action": action, "parameters": params}


def _message(en, fr):
    return _act("show_message", message=en, message_translations={"fr": fr})


def _floor_obj(name, sprite, height, top_texture=""):
    return _obj(name, sprite, {"create": {"actions": [
        _act("set_floor_height", height=str(height), top_texture=top_texture, side_texture="")]}})


def _ceiling_obj(name, height):
    return _obj(name, "spr_ceil", {"create": {"actions": [
        _act("set_ceiling_height", height=str(height), texture="")]}}, visible=False)


def _gate(room, marker):
    return [_act("go_to_room_seamlessly", room=room, marker=marker)]


def objects():
    move = lambda d: {"actions": [_act("set_direction_speed", direction=d, speed="3")]}  # noqa: E731
    events = {
        "create": {"actions": [
            _act("enable_raycast_view", camera_object="", fov="66", cell_size="32",
                 render_distance="20", wall_texture="spr_wall_texture", sky_texture="",
                 floor_texture="spr_floor", ceiling_texture="spr_ceiling",
                 wall_color="#993333", floor_color="#464632", ceiling_color="#87CEEB",
                 wall_height=str(WALL_HEIGHT), max_step="12"),
            _act("set_facing_angle", angle="0", relative=False)]},
        "keyboard": {
            "up": move("facing_angle"),
            "down": move("facing_angle+180"),
            "left": {"actions": [_act("set_facing_angle", angle="3", relative=True)]},
            "right": {"actions": [_act("set_facing_angle", angle="-3", relative=True)]},
            "nokey": {"actions": [_act("set_direction_speed", direction="0", speed="0")]}},
        # Empty, but registering it is what makes solid walls block the player.
        "collision_with_obj_wall": {"actions": [], "target_object": "obj_wall"},
    }
    # The four gates: up into the room above, down into the room below, each lined up on the marker
    # of the stairwell it is in (both rooms carry that marker at the same spot).
    for gate, room, marker in (("obj_gate_up_a", "room1", "obj_marker_a"),
                               ("obj_gate_down_a", "room0", "obj_marker_a"),
                               ("obj_gate_up_b", "room2", "obj_marker_b"),
                               ("obj_gate_down_b", "room1", "obj_marker_b")):
        events[f"collision_with_{gate}"] = {"actions": _gate(room, marker), "target_object": gate}
    events["collision_with_obj_goal"] = {"actions": [
        _message("You climbed to the second floor!",
                 "Tu es monté jusqu'au deuxième étage !"),
        _act("restart_game")], "target_object": "obj_goal"}

    objs = {
        "obj_wall": _obj("obj_wall", "spr_wall", {}, solid=True),
        "obj_person": _obj("obj_person", "spr_person", events),
        "obj_goal": _obj("obj_goal", "spr_goal", {}),
        # The storeys: a whole hall is a raised floor, with its own texture.
        "obj_floor_1": _floor_obj("obj_floor_1", "spr_floor_1", FLOOR[1], "spr_tiles"),
        "obj_floor_2": _floor_obj("obj_floor_2", "spr_floor_2", FLOOR[2], "spr_planks"),
        "obj_ceil_96": _ceiling_obj("obj_ceil_96", CEILING[0]),
        "obj_ceil_160": _ceiling_obj("obj_ceil_160", CEILING[1]),
        # Markers and gates: invisible, so the first-person view draws none of them.
        "obj_marker_a": _obj("obj_marker_a", "spr_marker", {}, visible=False),
        "obj_marker_b": _obj("obj_marker_b", "spr_marker", {}, visible=False),
    }
    for gate in ("obj_gate_up_a", "obj_gate_down_a", "obj_gate_up_b", "obj_gate_down_b"):
        objs[gate] = _obj(gate, "spr_gate", {}, visible=False)
    for h in STEP_HEIGHTS:
        objs[f"obj_step_{h}"] = _floor_obj(f"obj_step_{h}", f"spr_step_{h}", h)
    return objs


# --- rooms --------------------------------------------------------------------------------------

def _floor_object(height):
    if height == FLOOR[1]:
        return "obj_floor_1"
    if height == FLOOR[2]:
        return "obj_floor_2"
    return f"obj_step_{height}"


def _stairwell(add, xs, rows, heights, wall_x, doors, vest_x, far_x, ceil_low, ceil_high,
               open_low, open_high):
    """One stairwell: its walls (with a side door at each end), its steps and landings, its two
    vestibules -- each with its far end open or walled -- and its ceilings."""
    lo_door, hi_door = doors
    door_rows = set(lo_door) | set(hi_door)
    top, bottom = min(rows) - 1, max(rows) + 1
    for gy in range(top, bottom + 1):
        if gy not in door_rows:
            add("obj_wall", wall_x, gy)
    for gx in xs:
        add("obj_wall", gx, top)
        add("obj_wall", gx, bottom)
    for gy in rows:
        for gx in xs:
            h = heights[gy]
            if h:
                add(_floor_object(h), gx, gy)
            if ceil_high:
                add(ceil_high, gx, gy)
    for door, is_open, ceil in ((lo_door, open_low, ceil_low), (hi_door, open_high, ceil_high)):
        h = heights[door[0]]
        sides = (min(door) - 1, max(door) + 1)
        for gx in vest_x + (far_x,):
            for gy in sides:
                add("obj_wall", gx, gy)
        for gy in door:
            for gx in (wall_x,) + vest_x:             # the doorway in the wall, then the vestibule
                if h:
                    add(_floor_object(h), gx, gy)
                if ceil:
                    add(ceil, gx, gy)
            if not is_open:
                add("obj_wall", far_x, gy)


def _stairwell_cells(xs, rows, wall_x, doors, vest_x, far_x, open_far=()):
    """Every cell a stairwell takes from the hall: its walls, steps and vestibules, and the far end
    of each vestibule unless that door is open on this storey (``open_far``: the open doors)."""
    top, bottom = min(rows) - 1, max(rows) + 1
    cells = {(gx, gy) for gx in tuple(xs) + (wall_x,) for gy in range(top, bottom + 1)}
    for door in doors:
        for gx in tuple(vest_x) + (far_x,):
            for gy in range(min(door) - 1, max(door) + 2):
                if gx == far_x and gy in door and door in open_far:
                    continue                         # an open doorway: part of the hall
                cells.add((gx, gy))
    return cells


def _block_cells(xs, rows, wall_x):
    """A stairwell that does not reach this storey: only its shaft is taken from the hall."""
    top, bottom = min(rows) - 1, max(rows) + 1
    return {(gx, gy) for gx in tuple(xs) + (wall_x,) for gy in range(top, bottom + 1)}


def _blocked_stairwell(add, xs, rows, wall_x):
    """A stairwell that does not reach this storey: a walled block."""
    top, bottom = min(rows) - 1, max(rows) + 1
    for gy in range(top, bottom + 1):
        add("obj_wall", wall_x, gy)
    for gx in xs:
        add("obj_wall", gx, top)
        add("obj_wall", gx, bottom)


A_ARGS = (A_X, A_ROWS, A_WALL_X, (A_LOW_DOOR, A_HIGH_DOOR), A_VEST_X, A_FAR_X)
B_ARGS = (B_X, B_ROWS, B_WALL_X, (B_LOW_DOOR, B_HIGH_DOOR), B_VEST_X, B_FAR_X)


def _stairwell_a(add, room_index):
    _stairwell(add, A_X, A_ROWS, A_HEIGHT, A_WALL_X, (A_LOW_DOOR, A_HIGH_DOOR), A_VEST_X,
               A_FAR_X, "obj_ceil_96", "obj_ceil_160",
               open_low=room_index == 0, open_high=room_index == 1)


def _stairwell_b(add, room_index):
    _stairwell(add, B_X, B_ROWS, B_HEIGHT, B_WALL_X, (B_LOW_DOOR, B_HIGH_DOOR), B_VEST_X,
               B_FAR_X, "obj_ceil_160", None,
               open_low=room_index == 1, open_high=room_index == 2)


def hall_cells(room_index):
    """The cells of a storey's hall: inside the border, outside the stairwells and the pillar."""
    if room_index in (0, 1):
        a = _stairwell_cells(*A_ARGS, open_far=(A_LOW_DOOR,) if room_index == 0 else (A_HIGH_DOOR,))
    else:
        a = _block_cells(A_X, A_ROWS, A_WALL_X)
    if room_index in (1, 2):
        b = _stairwell_cells(*B_ARGS, open_far=(B_LOW_DOOR,) if room_index == 1 else (B_HIGH_DOOR,))
    else:
        b = _block_cells(B_X, B_ROWS, B_WALL_X)
    taken = a | b | set(PILLAR)
    return {(gx, gy) for gx in range(1, SIZE - 1) for gy in range(1, SIZE - 1)
            if (gx, gy) not in taken}


def instances(room_index):
    inst = []
    seen = set()

    def add(obj, gx, gy):
        if (obj, gx, gy) in seen:                     # the walls two vestibules share, etc.
            return
        seen.add((obj, gx, gy))
        inst.append({"object_name": obj, "x": gx * CELL, "y": gy * CELL,
                     "rotation": 0, "scale_x": 1.0, "scale_y": 1.0, "visible": True})

    for g in range(SIZE):                            # the outer walls
        for gx, gy in ((g, 0), (g, SIZE - 1)):
            add("obj_wall", gx, gy)
    for g in range(1, SIZE - 1):
        for gx, gy in ((0, g), (SIZE - 1, g)):
            add("obj_wall", gx, gy)

    if room_index in (0, 1):
        _stairwell_a(add, room_index)
        add("obj_marker_a", *MARKER_A)
    else:
        _blocked_stairwell(add, A_X, A_ROWS, A_WALL_X)
    if room_index in (1, 2):
        _stairwell_b(add, room_index)
        add("obj_marker_b", *MARKER_B)
    else:
        _blocked_stairwell(add, B_X, B_ROWS, B_WALL_X)

    hall_floor = FLOOR[room_index]
    for gx, gy in sorted(hall_cells(room_index)):
        if hall_floor:
            add(_floor_object(hall_floor), gx, gy)
        if room_index in CEILING:
            add(f"obj_ceil_{CEILING[room_index]}", gx, gy)
    for gx, gy in PILLAR:
        if room_index == 2:                          # the flags, where the pillar is below
            add("obj_floor_2", gx, gy)
            add("obj_goal", gx, gy)
        else:
            add("obj_wall", gx, gy)

    if room_index == 0:
        for gx in A_X:
            add("obj_gate_up_a", gx, GATE_UP_A)
        add("obj_person", *START)
    elif room_index == 1:
        for gx in A_X:
            add("obj_gate_down_a", gx, GATE_DOWN_A)
        for gx in B_X:
            add("obj_gate_up_b", gx, GATE_UP_B)
        # Never seen: the camera arrives at the marker's offset. It gives the room a camera (and a
        # sensible place) when the room is run on its own.
        add("obj_person", 9, 13)
    else:
        for gx in B_X:
            add("obj_gate_down_b", gx, GATE_DOWN_B)
        add("obj_person", 9, 13)
    return inst


ROOM_NAMES = {0: "room0", 1: "room1", 2: "room2"}


def room(room_index):
    inst = instances(room_index)
    return {"name": ROOM_NAMES[room_index], "asset_type": "room", "width": SIZE * CELL,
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
    for name in tuple(PLACEHOLDERS) + TEXTURES:
        meta[name] = _sprite_meta(name)
    for h in STEP_HEIGHTS:
        meta[f"spr_step_{h}"] = _sprite_meta(f"spr_step_{h}")
    return meta


def project():
    return {
        "name": "raycast_7", "version": "1.0", "created": STAMP, "modified": STAMP,
        "settings": {"window_title": "", "window_width": 640, "window_height": 480,
                     "room_speed": 30, "fullscreen": False, "starting_lives": 3,
                     "show_lives_in_caption": False, "starting_score": 0,
                     "show_score_in_caption": False, "starting_health": 100,
                     "show_health_in_caption": False, "blockly_preset": "full",
                     "starting_room": "room0"},
        "assets": {"sprites": sprites(), "sounds": {}, "backgrounds": {},
                   "objects": objects(),
                   "rooms": {name: room(i) for i, name in ROOM_NAMES.items()},
                   "scripts": {}, "fonts": {}, "data": {}},
    }


def _dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def files():
    """{relative path: text} for every generated JSON file."""
    proj = project()
    out = {"project.json": _dump(proj)}
    for name, r in proj["assets"]["rooms"].items():
        out[f"rooms/{name}.json"] = _dump(r)
    for name, obj in proj["assets"]["objects"].items():
        out[f"objects/{name}.json"] = _dump(obj)
    for name, spr in proj["assets"]["sprites"].items():
        out[f"sprites/{name}.json"] = _dump(spr)
    return out


def images():
    """{sprite name: PNG bytes} for every sprite this script draws."""
    out = {name: _placeholder(rgb) for name, rgb in PLACEHOLDERS.items()}
    out["spr_tiles"] = _png(_tiles)
    out["spr_planks"] = _png(_planks)
    for i, h in enumerate(STEP_HEIGHTS):
        shade = 80 + i * 10
        out[f"spr_step_{h}"] = _placeholder((shade, shade, int(shade * 0.8)))
    return out


def write(out=OUT):
    for rel, text in files().items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for name, src in COPIED_SPRITES.items():
        shutil.copyfile(ROOT / "examples" / src / "sprites" / f"{name}.png",
                        out / "sprites" / f"{name}.png")
    for name, data in images().items():
        (out / "sprites" / f"{name}.png").write_bytes(data)


def check(out=OUT):
    bad = [rel for rel, text in files().items()
           if not (out / rel).exists() or (out / rel).read_text(encoding="utf-8") != text]
    bad += [f"sprites/{name}.png" for name, data in images().items()
            if not (out / "sprites" / f"{name}.png").exists()
            or (out / "sprites" / f"{name}.png").read_bytes() != data]
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        diff = check()
        print("raycast_7 differs from the generator:" if diff else "raycast_7 is up to date", *diff)
        sys.exit(1 if diff else 0)
    write()
    print("wrote", OUT)
