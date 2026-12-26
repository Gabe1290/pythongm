#!/usr/bin/env python3
"""Generate examples/reseau_5 -- "Dessine ensemble" (draw together).

The gentlest LAN sample: pure message passing (Tier A), no synced instance.
Each machine draws its own strokes as dots and sends every new point as a
``send_network_message`` ("dot", data = x * 1000 + y); the other machines
create the same dot when the ``network_message`` event arrives. C clears every
canvas ("clear" message). Players are told apart by colour (player_id % 4).

Two facts of the network layer shape it (docs/FOLLOWUPS_2026-12-26_PLAN.md D0):

* The host receives its OWN messages back as an event; a client never does
  (the host relays to everyone but the sender). So every machine draws its own
  dot at once and ignores a message whose sender is itself.
* The data is one value, and the expression whitelist rejects ``[``, so a point
  travels as one number. A client's frames are rate-limited to 60 per second,
  so the room runs at 30 steps per second (at most one dot message per step).

The dots are capped (DOT_CAP): every dot remembers its number, and a dot more
than DOT_CAP behind the newest destroys itself, oldest first.

On-screen text is quoted so ``_parse_value`` never evaluates it
(tests/test_sample_visible_text.py).

Run:  python tools/gen_reseau_5.py      (rewrites examples/reseau_5)
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "examples" / "reseau_5"

STAMP = "2026-12-26T00:00:00.000000"
ROOM_W, ROOM_H = 640, 480
DOT = 8                      # dot picture size (px)
DOT_CAP = 1500               # dots kept on screen; the oldest go first
# One colour per player slot (player_id % 4): red, blue, green, orange.
COLOURS = [(214, 40, 40), (29, 78, 216), (21, 128, 61), (234, 140, 0)]
PAPER = "#f7f3e8"
INK = "#222222"
GREY = "#666666"


def act(action, **parameters):
    return {"action": action, "parameters": parameters}


def if_(expression, then, else_=()):
    return act("if_condition", condition_type="expression", expression=expression,
               then_actions=list(then), else_actions=list(else_))


def text(s, x, y, color=INK):
    # Quoted: _parse_value returns a quoted string verbatim.
    return act("draw_text", text=f'"{s}"', x=str(x), y=str(y), color=color)


def gset(name, value, relative=False):
    return act("set_variable", variable=name, value=str(value), scope="global",
               relative=relative)


# Unpack a point sent as x * 1000 + y.
RECV_X = "(global.network_data - global.network_data % 1000) / 1000"
RECV_Y = "global.network_data % 1000"


def ctrl_object():
    not_connected = "global.network_connected != 1"
    draw = [
        if_(not_connected, [
            text("Dessine ensemble", 245, 150),
            text("H = héberger une partie", 210, 210, GREY),
            text("J = rejoindre une partie", 210, 240, GREY),
            text("(H sur une machine, J sur les autres)", 165, 290, GREY),
            act("exit_event"),
        ]),
        text("Dessine avec le bouton gauche de la souris. C efface tout.", 20, 12),
    ]
    stroke = [
        if_("global.network_connected == 1", [
            gset("point", "mouse_x * 1000 + mouse_y"),
            if_("global.point != global.last_point", [
                gset("last_point", "global.point"),
                gset("dot_colour", "global.player_id % 4"),
                act("create_instance", object="obj_dot", x="mouse_x", y="mouse_y",
                    relative=False),
                act("send_network_message", event="dot", data="global.point",
                    target="all"),
            ]),
        ]),
    ]
    released = [gset("last_point", -1)]
    clear = [
        if_("global.network_connected == 1", [
            act("destroy_instance", target="object", target_object="obj_dot"),
            act("send_network_message", event="clear", data="", target="all"),
        ]),
    ]
    received = [
        if_("global.network_sender != global.player_id", [
            if_('global.network_event == "dot"', [
                gset("dot_colour", "global.network_sender % 4"),
                act("create_instance", object="obj_dot", x=RECV_X, y=RECV_Y,
                    relative=False),
            ]),
            if_('global.network_event == "clear"', [
                act("destroy_instance", target="object", target_object="obj_dot"),
            ]),
        ]),
    ]
    host = [if_("global.network_connected != 1", [
        act("host_game", game_name="Dessine ensemble", max_players="4", show_lobby=True)])]
    join = [if_("global.network_connected != 1", [act("join_game", host="auto")])]
    return {
        "name": "obj_ctrl", "asset_type": "object", "sprite": "", "visible": True,
        "solid": False, "persistent": False, "depth": -100,
        "events": {
            "create": {"actions": [gset("dot_count", 0), gset("last_point", -1),
                                   gset("point", -1), gset("dot_colour", 0)]},
            "draw": {"actions": draw},
            "mouse_left_global_down": {"actions": stroke},
            "mouse_left_global_release": {"actions": released},
            "network_message": {"actions": received},
            "keyboard_press": {
                "h": {"actions": host},
                "j": {"actions": join},
                "c": {"actions": clear},
            },
        },
    }


def dot_object():
    return {
        "name": "obj_dot", "asset_type": "object", "sprite": "spr_dot", "visible": True,
        "solid": False, "persistent": False, "depth": 0,
        "events": {
            "create": {"actions": [
                act("set_image_speed", speed="0"),
                # set_image_index takes a literal frame only, so the colour is
                # set through image_index itself, which takes an expression.
                act("set_variable", variable="image_index", value="global.dot_colour",
                    scope="self", relative=False),
                gset("dot_count", 1, relative=True),
                act("set_variable", variable="n", value="global.dot_count",
                    scope="self", relative=False),
            ]},
            "step": {"actions": [
                if_(f"global.dot_count - n >= {DOT_CAP}", [act("destroy_instance")]),
            ]},
        },
    }


def sprite_meta():
    return {
        "name": "spr_dot", "asset_type": "sprite", "file_path": "sprites/spr_dot.png",
        "width": DOT * len(COLOURS), "height": DOT, "origin_x": DOT // 2, "origin_y": DOT // 2,
        "precise": False, "frames": len(COLOURS), "frame_width": DOT, "frame_height": DOT,
        "animation_type": "strip_h", "speed": 0.0, "imported": False,
        "created": STAMP, "modified": STAMP,
    }


def write_sprite(path):
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (DOT * len(COLOURS), DOT), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, rgb in enumerate(COLOURS):
        d.ellipse([i * DOT, 0, i * DOT + DOT - 1, DOT - 1], fill=rgb + (255,))
    img.save(path)


def room():
    return {
        "name": "room0", "asset_type": "room", "width": ROOM_W, "height": ROOM_H,
        "background_color": PAPER, "background_image": "", "tile_horizontal": False,
        "tile_vertical": False, "instance_count": 1,
        "instances": [{"object_name": "obj_ctrl", "rotation": 0, "scale_x": 1.0,
                       "scale_y": 1.0, "visible": True, "x": 0, "y": 0}],
        "created": STAMP, "modified": STAMP, "imported": False, "tiles": [],
    }


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build(out=OUT):
    objects = {"obj_ctrl": ctrl_object(), "obj_dot": dot_object()}
    sprite = sprite_meta()
    rm = room()
    project = {
        "name": "reseau_5", "version": "1.0", "created": STAMP, "modified": STAMP,
        "settings": {
            "window_title": "Dessine ensemble (reseau_5)", "window_width": ROOM_W,
            "window_height": ROOM_H, "room_speed": 30, "fullscreen": False,
            "starting_lives": 3, "show_lives_in_caption": False, "starting_score": 0,
            "show_score_in_caption": False, "starting_health": 100,
            "show_health_in_caption": False, "blockly_preset": "full",
        },
        "assets": {
            "sprites": {"spr_dot": sprite}, "sounds": {}, "backgrounds": {},
            "objects": objects, "rooms": {"room0": rm}, "scripts": {}, "fonts": {},
            "data": {},
        },
    }
    dump(out / "project.json", project)
    for name, obj in objects.items():
        dump(out / "objects" / f"{name}.json", obj)
    dump(out / "rooms" / "room0.json", rm)
    dump(out / "sprites" / "spr_dot.json", sprite)
    write_sprite(out / "sprites" / "spr_dot.png")
    return out


if __name__ == "__main__":
    print(build(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT))
