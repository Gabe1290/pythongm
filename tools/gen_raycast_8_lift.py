#!/usr/bin/env python3
"""Generate the raycast_8 sample ("The Lift" / « L'ascenseur »).

docs/RAYCAST_ELEVATORS_PLAN.md. raycast_7's building (three storeys, one room each, joined by two
staircases), with a LIFT in the middle where raycast_7 had its pillar. Built only from actions
students already know: Set Floor Height and Set Ceiling Height in a Step event (the cabin), two
global variables (where the cabin is, where it is going), Go to Room Seamlessly (the ride) and
Destroy Instance (the doors).

    python tools/gen_raycast_8_lift.py            # (re)write examples/raycast_8
    python tools/gen_raycast_8_lift.py --check    # exit 1 if the files differ

How the lift works:

* ``global.lift_z`` is the cabin floor's height, ``global.lift_target`` the storey it is going to
  (0, 64 or 128). Every room has one ``obj_lift_ctrl`` that moves ``lift_z`` toward the target by
  LIFT_SPEED px a frame; only the current room runs, so the cabin moves once.
* The SHAFT is at the same cells in every room: a 4 x 4 block of walls around a 2 x 2 cabin, with a
  door on its south side. Its cabin floor (``obj_lift_floor``) and ceiling (``obj_lift_ceil``)
  re-run Set Floor Height ``global.lift_z`` / Set Ceiling Height ``global.lift_z + 96`` every step.
* The DOORS (``obj_lift_door_<storey>``) are solid. Each one destroys itself when the lift is idle
  at its storey. Rooms are rebuilt on every visit, so a door never has to close again: the ride
  leaves the room at once.
* CALLING: stepping on ``obj_lift_call_<storey>`` in front of the doors sets the target to that
  storey; the cabin comes (behind the closed doors) and the doors open.
* RIDING: wholly inside the open cabin, press 0, 1 or 2, or wait 2 s for the next storey (up, then
  down from the top). The target is set and the player jumps AT ONCE, seamlessly, to the
  destination storey's room. The cabin is identical in every room and its doors are closed there,
  so nothing changes on screen; the cabin then moves to that storey and its doors open.

Walls use their own sprite (the camera's Wall Texture is blank): brick for ``obj_wall``, steel for
the doors -- so the steps and floors name their side texture explicitly. The brick is a 32 x 32
sprite drawn here (raycast_7's 64 px texture at half size): a wall's sprite is also its collision
box and decides its wall role in the 2.5D view, so it must be one cell.
"""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "examples" / "raycast_8"
_spec = importlib.util.spec_from_file_location("gen_raycast_7_building",
                                               ROOT / "tools" / "gen_raycast_7_building.py")
b7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b7)

CELL = b7.CELL
STAMP = "2026-11-30T00:00:00.000000"
STOREYS = (0, 1, 2)
Z = b7.FLOOR                              # storey -> floor height (0, 64, 128)
LIFT_SPEED = 1                            # px per frame (D5)
AUTO_FRAMES = 60                          # 2 s at room speed 30 (D3)
HEADROOM = 96                             # cabin ceiling above its floor

SHAFT = (6, 6, 9, 9)                      # x0, y0, x1, y1: the block the shaft takes
CABIN = ((7, 7), (8, 7), (7, 8), (8, 8))
DOORS = ((7, 9), (8, 9))
LANDING = ((7, 10), (8, 10))              # the call triggers
MARKER = (7, 7)
CTRL = (8, 7)
GOAL = ((11, 13), (12, 13))               # the flags, second floor

WALL_SIDE = "spr_brick"                   # the brick: obj_wall's sprite and every step / floor side
UNUSED = ("spr_wall_texture",)            # raycast_7's 64-px camera wall texture, not used here


def shaft_cells():
    x0, y0, x1, y1 = SHAFT
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def shaft_walls():
    return shaft_cells() - set(CABIN) - set(DOORS)


def _cabin_bounds():
    """The player's (x, y) range, in px, for being wholly inside the cabin (its sprite is 16 px)."""
    xs = [c[0] for c in CABIN]
    ys = [c[1] for c in CABIN]
    return (min(xs) * CELL, (max(xs) + 1) * CELL - 16, min(ys) * CELL, (max(ys) + 1) * CELL - 16)


def in_cabin_expr():
    x0, x1, y0, y1 = _cabin_bounds()
    return f"self.x >= {x0} and self.x <= {x1} and self.y >= {y0} and self.y <= {y1}"


# --- objects ------------------------------------------------------------------------------------

_act = b7._act
_obj = b7._obj


def _if(expr, then, otherwise=()):
    return _act("if_condition", condition_type="expression", expression=expr,
                then_actions=list(then), else_actions=list(otherwise))


def _gset(var, value, relative=False):
    return _act("set_variable", variable=var, value=str(value), scope="global", relative=relative)


def _sset(var, value, relative=False):
    return _act("set_variable", variable=var, value=str(value), scope="self", relative=relative)


def _ride(storey, direction):
    """Leave for `storey`: set where the lift goes and which way it goes next, and jump to that
    storey's room. `direction` is an expression for the next automatic direction (1 up, -1 down)."""
    return [_sset("cabin_wait", 0),
            _gset("lift_rode", 1),
            _gset("lift_dir", direction),
            _gset("lift_target", Z[storey]),
            _act("go_to_room_seamlessly", room=f"room{storey}", marker="obj_lift_marker")]


IDLE = "global.lift_z == global.lift_target"


def _person():
    person = json.loads(json.dumps(b7.objects()["obj_person"]))    # a copy
    ev = person["events"]
    create = ev["create"]["actions"][0]["parameters"]
    create["wall_texture"] = ""          # each wall draws its own sprite: brick, or the lift doors
    ev["game_start"] = {"actions": [_gset("lift_z", 0), _gset("lift_target", 0), _gset("lift_dir", 1),
                                     _gset("lift_rode", 0)]}
    # Counting time in the open cabin; after AUTO_FRAMES the lift leaves for the next storey --
    # once per visit: after a ride, step out and back in to go on (`rode`), or the cabin would
    # carry a player who stays in it from storey to storey every 2 s. A global, because the
    # player is a new instance in every room.
    ev["create"]["actions"] += [_sset("cabin_wait", 0)]
    ev["step"] = {"actions": [
        _if(f"{in_cabin_expr()} and {IDLE} and global.lift_rode == 0",
            [_sset("cabin_wait", 1, relative=True)], [_sset("cabin_wait", 0)]),
        # Cleared only with the lift idle: in the browser, a jump fired from a Step event runs one Step
        # in the new room BEFORE the player is moved to the arrival (G2), at the room's authored start,
        # outside the cabin -- but the lift is moving then, so this does not fire.
        _if(IDLE, [_if(in_cabin_expr(), [], [_gset("lift_rode", 0)])]),
        _if(f"self.cabin_wait >= {AUTO_FRAMES} and global.lift_target == 0", _ride(1, 1)),
        _if(f"self.cabin_wait >= {AUTO_FRAMES} and global.lift_target == {Z[2]}", _ride(1, -1)),
        _if(f"self.cabin_wait >= {AUTO_FRAMES} and global.lift_target == {Z[1]} "
            "and global.lift_dir == 1", _ride(2, -1)),
        _if(f"self.cabin_wait >= {AUTO_FRAMES} and global.lift_target == {Z[1]} "
            "and global.lift_dir == -1", _ride(0, 1)),
    ]}
    # The storey keys. Going to the middle storey keeps going the same way next time.
    dirs = {0: "1", 1: f"({Z[1]} - global.lift_target) / {Z[1]}", 2: "-1"}
    # Both the top-row digits and the number pad (numpad_N on desktop and Kivy; a browser reports
    # a number-pad 2 as "2" already). Without NumLock the number pad sends ARROWS: nothing to do.
    ev["keyboard_press"] = {}
    for s in STOREYS:
        for key in (str(s), f"numpad_{s}"):
            ev["keyboard_press"][key] = {"actions": [
                _if(f"{in_cabin_expr()} and {IDLE} and global.lift_target != {Z[s]}",
                    _ride(s, dirs[s]))]}
    for s in STOREYS:
        gate = f"obj_lift_call_{s}"
        ev[f"collision_with_{gate}"] = {"actions": [
            _if(f"{IDLE} and global.lift_target != {Z[s]}", [_gset("lift_target", Z[s])])],
            "target_object": gate}
    ev["collision_with_obj_goal"]["actions"][0] = b7._message(
        "You reached the second floor!", "Tu es arrivé au deuxième étage !")
    return person


def objects():
    objs = json.loads(json.dumps(b7.objects()))
    objs["obj_person"] = _person()
    # Every raised floor and step shows brick on its sides (the camera's Wall Texture is blank now).
    for name, obj in objs.items():
        for act in obj["events"].get("create", {}).get("actions", []):
            if act["action"] == "set_floor_height":
                act["parameters"]["side_texture"] = WALL_SIDE
    objs["obj_wall"]["sprite"] = WALL_SIDE

    height = _act("set_floor_height", height="global.lift_z", top_texture="spr_lift_floor",
                  side_texture="spr_lift_door")
    # At height 0 the cabin floor is not a raised floor, so its Top Texture is not used: Set Floor
    # Texture gives the ground-level cells the same steel.
    patch = _act("set_floor_texture", texture="spr_lift_floor")
    objs["obj_lift_floor"] = _obj("obj_lift_floor", "spr_lift_floor",
                                  {"create": {"actions": [height, patch]},
                                   "step": {"actions": [height]}})
    ceil = _act("set_ceiling_height", height=f"global.lift_z + {HEADROOM}", texture="")
    objs["obj_lift_ceil"] = _obj("obj_lift_ceil", "spr_ceil",
                                 {"create": {"actions": [ceil]}, "step": {"actions": [ceil]}},
                                 visible=False)
    objs["obj_lift_ctrl"] = _obj("obj_lift_ctrl", "spr_marker", {"step": {"actions": [
        _if("global.lift_z < global.lift_target", [_gset("lift_z", LIFT_SPEED, relative=True)]),
        _if("global.lift_z > global.lift_target", [_gset("lift_z", -LIFT_SPEED, relative=True)]),
    ]}}, visible=False)
    objs["obj_lift_marker"] = _obj("obj_lift_marker", "spr_marker", {}, visible=False)
    for s in STOREYS:
        here = f"global.lift_z == {Z[s]} and global.lift_target == {Z[s]}"
        opens = [_if(here, [_act("destroy_instance", target="self")])]
        objs[f"obj_lift_door_{s}"] = _obj(f"obj_lift_door_{s}", "spr_lift_door",
                                          {"create": {"actions": opens}, "step": {"actions": opens}},
                                          solid=True)
        objs[f"obj_lift_call_{s}"] = _obj(f"obj_lift_call_{s}", "spr_gate", {}, visible=False)
    return objs


# --- rooms --------------------------------------------------------------------------------------

def instances(room_index):
    shaft = shaft_cells()
    # raycast_7's building, minus everything where the shaft goes (its pillar, and its flags on
    # the second floor, which move to GOAL).
    inst = [i for i in b7.instances(room_index)
            if (i["x"] // CELL, i["y"] // CELL) not in shaft]
    assert not any(i["object_name"] == "obj_goal" for i in inst)

    def add(obj, gx, gy):
        inst.append({"object_name": obj, "x": gx * CELL, "y": gy * CELL,
                     "rotation": 0, "scale_x": 1.0, "scale_y": 1.0, "visible": True})

    hall_floor = {0: None, 1: "obj_floor_1", 2: "obj_floor_2"}[room_index]
    hall_ceil = {0: "obj_ceil_96", 1: "obj_ceil_160", 2: None}[room_index]
    for gx, gy in sorted(shaft_walls()):
        add("obj_wall", gx, gy)
    add("obj_lift_ctrl", *CTRL)
    add("obj_lift_marker", *MARKER)
    for gx, gy in CABIN:
        add("obj_lift_floor", gx, gy)
        add("obj_lift_ceil", gx, gy)
    for gx, gy in DOORS:                      # the doorway: this storey's floor and ceiling
        if hall_floor:
            add(hall_floor, gx, gy)
        if hall_ceil:
            add(hall_ceil, gx, gy)
        add(f"obj_lift_door_{room_index}", gx, gy)
    for gx, gy in LANDING:
        add(f"obj_lift_call_{room_index}", gx, gy)
    if room_index == 2:
        for gx, gy in GOAL:
            add("obj_goal", gx, gy)
    return inst


ROOM_NAMES = {0: "room0", 1: "room1", 2: "room2"}


def room(room_index):
    inst = instances(room_index)
    return {"name": ROOM_NAMES[room_index], "asset_type": "room", "width": b7.SIZE * CELL,
            "height": b7.SIZE * CELL, "background_color": "#202020",
            "background_image": "", "tile_horizontal": False, "tile_vertical": False,
            "instance_count": len(inst), "instances": inst, "tiles": [],
            "created": STAMP, "modified": STAMP, "imported": False}


# --- art ----------------------------------------------------------------------------------------

def _lift_door(x, y):
    """Brushed steel, a dark seam down the middle, a thin frame."""
    if x in (0, 31) or y in (0, 31):
        return (70, 74, 80)
    if x in (15, 16):
        return (40, 42, 46)
    g = b7._grain(x // 3, y, 3)
    return (150 + g, 156 + g, 164 + g)


def _lift_floor(x, y):
    """Diamond-plate steel."""
    if (x + y) % 8 in (0, 1) and (x - y) % 8 in (0, 1):
        return (175, 178, 182)
    g = b7._grain(x, y, 3)
    return (110 + g, 113 + g, 118 + g)


def _brick(x, y):
    """raycast_7's brick texture at half size: 8 courses of 3-px bricks over 1-px mortar, 8 px
    long, every other course offset by half a brick."""
    course = y // 4
    if y % 4 == 3 or (x + (4 if course % 2 else 0)) % 8 == 7:
        return (52, 44, 40)
    brick = ((x + (4 if course % 2 else 0)) // 8 + course * 3) % 4
    base = ((196, 96, 72), (178, 82, 62), (206, 108, 80), (168, 76, 58))[brick]
    if y % 4 == 0:                                   # a lighter top edge, like the original
        base = tuple(min(255, c + 18) for c in base)
    return base


DRAWN = {"spr_lift_door": _lift_door, "spr_lift_floor": _lift_floor, "spr_brick": _brick}


def sprites():
    meta = {name: m for name, m in b7.sprites().items() if name not in UNUSED}
    for m in meta.values():
        m.update(created=STAMP, modified=STAMP)
    for name in DRAWN:
        meta[name] = b7._sprite_meta(name)
        meta[name].update(created=STAMP, modified=STAMP)
    return meta


def project():
    proj = b7.project()
    proj.update(name="raycast_8", created=STAMP, modified=STAMP)
    proj["assets"]["sprites"] = sprites()
    proj["assets"]["objects"] = objects()
    proj["assets"]["rooms"] = {name: room(i) for i, name in ROOM_NAMES.items()}
    return proj


def files():
    proj = project()
    out = {"project.json": b7._dump(proj)}
    for name, r in proj["assets"]["rooms"].items():
        out[f"rooms/{name}.json"] = b7._dump(r)
    for name, obj in proj["assets"]["objects"].items():
        out[f"objects/{name}.json"] = b7._dump(obj)
    for name, spr in proj["assets"]["sprites"].items():
        out[f"sprites/{name}.json"] = b7._dump(spr)
    return out


def images():
    out = dict(b7.images())
    for name, fn in DRAWN.items():
        out[name] = b7._png(fn)
    return out


def write(out=OUT):
    for rel, text in files().items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for name, src in b7.COPIED_SPRITES.items():
        if name in UNUSED:
            continue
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
        print("raycast_8 differs from the generator:" if diff else "raycast_8 is up to date", *diff)
        sys.exit(1 if diff else 0)
    write()
    print("wrote", OUT)
