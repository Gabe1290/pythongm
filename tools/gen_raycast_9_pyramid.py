#!/usr/bin/env python3
"""Generate the raycast_9 sample ("Open Stairs" / « L'escalier ouvert »).

Every stair sample so far (raycast_5's staircase, raycast_7/8's stairwells)
puts its stairs in a corridor flanked by walls, climbed from one fixed end.
This one shows the same Set Floor Height mechanism building a **free-standing
step pyramid in the open middle of a room** -- no walls anywhere near it, so
it can be walked up from any of its four sides. Climbing never checked a
travel direction or a wall in the first place (extensions/raycast_2_5d/
climbing.py compares the floor height of the cell a mover is leaving to the
one it is entering); this sample is the first to actually rely on that being
true from every direction at once.

    python tools/gen_raycast_9_pyramid.py            # (re)write examples/raycast_9
    python tools/gen_raycast_9_pyramid.py --check    # exit 1 if the files differ

The level (cells, x right, y down; 17 x 17 cells of 32 px):

* a solid border, with 15 x 15 of open floor inside it;
* a 9 x 9 step pyramid centred at (8, 8): four height levels, one step (8 px)
  tall each -- the outer ring is 8 px, the next 16, the next 24 -- and a
  **3 x 3 summit plateau** at 32 px (not just the centre cell), so there is
  room to stand on top before touching the flag at its very centre. Every
  ring is the SAME ring on all four sides (the grid is built from the
  Chebyshev distance to the centre, which is symmetric by construction:
  `test_the_pyramid_is_symmetric_on_all_four_sides` checks this directly
  against the generated instance list, not just by eye);
* the GOAL at the centre of the summit; the player starts south of the
  pyramid (8, 14), facing north, so walking straight ahead climbs it -- but
  any of the other three faces climbs just as well
  (`tests/test_raycast_9_sample.py` proves the east face too).

Art, wall height (3 cells) and max_step (12 px) are reused verbatim from
raycast_5 -- same step heights, same climbing rules, only the layout differs.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "raycast_9"
CELL = 32
SIZE = 17
STAMP = "2026-11-30T00:00:00.000000"     # fixed, so regenerating changes nothing

CENTER = 8
RADIUS = 4                                # rings 0/1 (the summit plateau) .. 4 (outer)
START = (8, 14)
GOAL = (CENTER, CENTER)

# raycast_5 already has every sprite this sample needs (wall, the four step
# heights, plus its own copies of floor/ceiling/person/goal textures).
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


def pyramid_height(gx, gy):
    """The ring (Chebyshev-distance) height at this cell, or None outside it.
    cheb 0 and 1 share the top height -- a 3x3 summit plateau, not just the
    centre cell, so there's room to stand on it before touching the flag."""
    cheb = max(abs(gx - CENTER), abs(gy - CENTER))
    if cheb > RADIUS:
        return None
    return 8 * (RADIUS - max(cheb - 1, 0))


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
            _message("You climbed the pyramid -- from this side, anyway!",
                     "Tu as grimpé la pyramide -- de ce côté-là, en tout cas !"),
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
            h = pyramid_height(gx, gy)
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
        "name": "raycast_9", "version": "1.0", "created": STAMP, "modified": STAMP,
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
    import shutil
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
        print("raycast_9 differs from the generator:" if diff else "raycast_9 is up to date", *diff)
        sys.exit(1 if diff else 0)
    write()
    print("wrote", OUT)
