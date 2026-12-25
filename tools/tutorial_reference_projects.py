"""Reference/checkpoint projects for the in-app tutorials.

Each ``build_tNN(root, phase)`` writes the project a student has at the END of
the given tutorial phase (1..N; the last phase is the finished game) into
``root`` -- exactly the assets, events and placements the tutorial pages tell
the student to create. They serve two purposes:

* tests/test_tutorial_reference_projects.py runs them through the real
  GameRunner, so a teacher guide can never describe behaviour the engine
  doesn't have;
* ``python tools/tutorial_reference_projects.py`` zips them for the wiki
  (teacher resources): wiki/downloads/solutions/<NN_slug>_checkpoints.zip.

Sprite art is generated (simple flat shapes) -- teachers can replace it.
"""
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def _art(kind, w, h, color):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == "rect":
        d.rectangle((0, 0, w - 1, h - 1), fill=color)
    elif kind == "ship":
        d.polygon([(w // 2, 2), (w - 3, h - 3), (w // 2, h - 9), (3, h - 3)], fill=color)
    elif kind == "star":
        import math
        pts = []
        for i in range(10):
            r = w / 2 - 2 if i % 2 == 0 else w / 5
            a = math.pi / 5 * i - math.pi / 2
            pts.append((w / 2 + r * math.cos(a), h / 2 + r * math.sin(a)))
        d.polygon(pts, fill=color)
    elif kind == "circle":
        d.ellipse((2, 2, w - 3, h - 3), fill=color)
    return im


def _basket_art(w, h, fruit_color, fruit_r):
    """A simple brown bowl, optionally holding one fruit circle (for
    Tutorial 15 -- the basket's sprite shows what it's currently holding).
    fruit_color=None draws an empty bowl."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bowl_top = h - 22
    d.polygon([(4, bowl_top), (w - 4, bowl_top), (w - 10, h - 2), (10, h - 2)],
              fill=(150, 100, 60, 255))
    if fruit_color is not None:
        cx, cy = w // 2, bowl_top - fruit_r + 6
        d.ellipse((cx - fruit_r, cy - fruit_r, cx + fruit_r, cy + fruit_r), fill=fruit_color)
    return im


class Project:
    """Tiny writer for the embedded-assets project.json the engine and the IDE load."""

    def __init__(self, root, name, room_w=640, room_h=480):
        self.root = Path(root)
        (self.root / "sprites").mkdir(parents=True, exist_ok=True)
        self.data = {
            "name": name, "version": "1.0.0",
            "settings": {"window_width": room_w, "window_height": room_h, "room_speed": 60},
            "assets": {"sprites": {}, "sounds": {}, "backgrounds": {}, "objects": {},
                       "rooms": {}, "scripts": {}, "fonts": {}},
            "room_order": [],
        }

    def sprite(self, name, kind, w, h, color):
        _art(kind, w, h, color).save(self.root / "sprites" / f"{name}.png")
        self.data["assets"]["sprites"][name] = {
            "name": name, "asset_type": "sprite", "file_path": f"sprites/{name}.png",
            "width": w, "height": h, "origin_x": 0, "origin_y": 0, "frames": 1,
            "frame_width": w, "frame_height": h, "animation_type": "single",
            "speed": 10.0, "imported": True}

    def sprite_from_image(self, name, image, w, h):
        """Register a sprite from an already-built PIL image (for art that
        isn't one of _art's flat shapes, e.g. a two-colour composite)."""
        image.save(self.root / "sprites" / f"{name}.png")
        self.data["assets"]["sprites"][name] = {
            "name": name, "asset_type": "sprite", "file_path": f"sprites/{name}.png",
            "width": w, "height": h, "origin_x": 0, "origin_y": 0, "frames": 1,
            "frame_width": w, "frame_height": h, "animation_type": "single",
            "speed": 10.0, "imported": True}

    def obj(self, name, sprite="", events=None, solid=False, visible=True):
        self.data["assets"]["objects"][name] = {
            "name": name, "asset_type": "object", "sprite": sprite, "solid": solid,
            "visible": visible, "events": events or {}}

    def room(self, name, width, height, placements, color="#000000"):
        self.data["assets"]["rooms"][name] = {
            "name": name, "asset_type": "room", "width": width, "height": height,
            "background_color": color,
            "instances": [{"object_name": o, "x": x, "y": y, "rotation": 0,
                           "scale_x": 1.0, "scale_y": 1.0, "visible": True} for o, x, y in placements]}
        self.data["room_order"].append(name)

    def save(self):
        (self.root / "project.json").write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        return self.root / "project.json"


def act(action, **params):
    return {"action": action, "parameters": {k: str(v) if not isinstance(v, (bool, list)) else v
                                             for k, v in params.items()}}


# ---------------------------------------------------------------------------
# Tutorial 02 - Your First Game: Catch the Star   (phases 1..4)
# ---------------------------------------------------------------------------

T02_PHASES = ["moving_player", "falling_stars", "catching_and_scoring", "finishing_touches"]


def build_t02(root, phase=4):
    p = Project(root, "CatchTheStar")
    p.sprite("spr_player", "ship", 32, 32, (70, 200, 240, 255))
    player_ev = {"keyboard": {
        "left": {"actions": [act("set_hspeed", speed=-5)]},
        "right": {"actions": [act("set_hspeed", speed=5)]},
        "nokey": {"actions": [act("stop_movement")]}}}
    placements = [("obj_player", 304, 430)]
    if phase >= 2:
        p.sprite("spr_star", "star", 32, 32, (250, 220, 40, 255))
        p.obj("obj_star", "spr_star", {"create": {"actions": [act("set_vspeed", speed=3)]}})
        p.obj("obj_spawner", "", {
            "create": {"actions": [act("set_alarm", alarm_number=0, steps=60)]},
            "alarm_0": {"actions": [act("create_instance", object="obj_star", x="irandom(600)", y=0),
                                    act("set_alarm", alarm_number=0, steps=60)]}})
        placements.append(("obj_spawner", 10, 10))
    if phase >= 3:
        player_ev["collision_with_obj_star"] = {"target_object": "obj_star", "actions": [
            act("set_score", value=10, relative=True), act("destroy_instance", target="other")]}
        p.data["assets"]["objects"]["obj_star"]["events"]["outside_room"] = {
            "actions": [act("destroy_instance", target="self")]}
        p.obj("obj_game_controller", "", {
            "create": {"actions": [act("set_score", value=0)]},
            "draw": {"actions": [act("draw_score", x=10, y=10, caption="Score: ")]}})
        placements.append(("obj_game_controller", 30, 10))
    if phase >= 4:
        # Built the way a Beginner-edition student can (2026-11-18): the If
        # block's "x position" condition, then Set variable x. 608 = room
        # width 640 minus the 32-pixel sprite (no room-width value block).
        player_ev["step"] = {"actions": [
            act("if_condition", condition_type="position_check", check_type="x position",
                operator="<", value="0", then_actions=[act("set_variable", variable="x", value=0)],
                else_actions=[]),
            act("if_condition", condition_type="position_check", check_type="x position",
                operator=">", value="608", then_actions=[act("set_variable", variable="x", value=608)],
                else_actions=[])]}
    p.obj("obj_player", "spr_player", player_ev)
    p.room("room_game", 640, 480, placements, "#101030" if phase >= 4 else "#000000")
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 03 - Classic Pong   (phases 1..3)
# ---------------------------------------------------------------------------

T03_PHASES = ["paddles_and_ball", "goals_and_scoring", "score_display"]


def build_t03(root, phase=3):
    p = Project(root, "Pong")
    p.sprite("spr_ball", "circle", 16, 16, (255, 255, 255, 255))
    p.sprite("spr_paddle", "rect", 16, 64, (255, 255, 255, 255))
    p.sprite("spr_wall", "rect", 32, 32, (128, 128, 128, 255))
    p.obj("obj_wall", "spr_wall", solid=True)

    def paddle(up, down):
        return {"keyboard": {
            up: {"actions": [act("set_vspeed", speed=-8)]},
            down: {"actions": [act("set_vspeed", speed=8)]},
            "nokey": {"actions": [act("stop_movement")]}},
            "collision_with_obj_wall": {"target_object": "obj_wall", "actions": [act("stop_movement")]}}

    p.obj("obj_paddle_left", "spr_paddle", paddle("w", "s"), solid=True)
    p.obj("obj_paddle_right", "spr_paddle", paddle("up", "down"), solid=True)
    bounce = {"actions": [act("bounce")]}
    ball_ev = {
        "create": {"actions": [act("start_moving_direction", directions=[], direction_expr="45", speed=6)]},
        "collision_with_obj_wall": {"target_object": "obj_wall", **bounce},
        "collision_with_obj_paddle_left": {"target_object": "obj_paddle_left", **bounce},
        "collision_with_obj_paddle_right": {"target_object": "obj_paddle_right", **bounce}}
    placements = [("obj_paddle_left", 48, 208), ("obj_paddle_right", 576, 208), ("obj_ball", 312, 232)]
    for x in range(0, 640, 32):
        placements += [("obj_wall", x, 0), ("obj_wall", x, 448)]
    if phase >= 2:
        p.sprite("spr_goal", "rect", 32, 32, (200, 0, 0, 255))
        p.obj("obj_goal_left", "spr_goal", solid=True, visible=False)
        p.obj("obj_goal_right", "spr_goal", solid=True, visible=False)
        ball_ev["collision_with_obj_goal_left"] = {"target_object": "obj_goal_left", "actions": [
            act("set_variable", variable="p2score", value=1, scope="global", relative=True), act("jump_to_start")]}
        ball_ev["collision_with_obj_goal_right"] = {"target_object": "obj_goal_right", "actions": [
            act("set_variable", variable="p1score", value=1, scope="global", relative=True), act("jump_to_start")]}
        for y in range(32, 448, 32):
            placements += [("obj_goal_left", 0, y), ("obj_goal_right", 608, y)]
    if phase >= 3:
        p.obj("obj_score", "", {
            "create": {"actions": [act("set_variable", variable="p1score", value=0, scope="global"),
                                   act("set_variable", variable="p2score", value=0, scope="global")]},
            "draw": {"actions": [act("set_draw_color", color="#ffffff"),
                                 act("draw_text", text='"Player 1:"', x=10, y=40),
                                 act("draw_variable", x=100, y=40, variable="global.p1score"),
                                 act("draw_text", text='"Player 2:"', x=10, y=60),
                                 act("draw_variable", x=100, y=60, variable="global.p2score")]}})
        placements.append(("obj_score", 300, 100))
    p.obj("obj_ball", "spr_ball", ball_ev)
    p.room("room_pong", 640, 480, placements)
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 04 - Breakout   (phases 1..4)
# ---------------------------------------------------------------------------

T04_PHASES = ["bouncing_ball", "first_bricks", "more_bricks", "game_controller"]
T04_BRICKS = [("red", (220, 40, 40, 255)), ("orange", (240, 140, 30, 255)),
              ("yellow", (240, 220, 40, 255)), ("green", (50, 190, 70, 255))]


def build_t04(root, phase=4):
    p = Project(root, "Breakout")
    p.sprite("spr_ball", "circle", 16, 16, (255, 230, 60, 255))
    p.sprite("spr_paddle", "rect", 64, 16, (60, 110, 230, 255))
    p.sprite("spr_wall", "rect", 32, 32, (128, 128, 128, 255))
    p.sprite("spr_death_zone", "rect", 32, 32, (120, 0, 0, 255))
    p.obj("obj_wall_side", "spr_wall", solid=True)
    p.obj("obj_wall_top", "spr_wall", solid=True)
    p.obj("obj_death_zone", "spr_death_zone", visible=False)
    p.obj("obj_paddle", "spr_paddle", {"keyboard": {
        "left": {"actions": [act("set_hspeed", speed=-8)]},
        "right": {"actions": [act("set_hspeed", speed=8)]},
        "nokey": {"actions": [act("stop_movement")]}},
        "collision_with_obj_wall_side": {"target_object": "obj_wall_side", "actions": [act("stop_movement")]}},
        solid=True)
    death = [act("jump_to_position", x=320, y=100)]
    if phase >= 4:
        death.insert(0, act("set_lives", value=-1, relative=True))
    ball_ev = {
        "create": {"actions": [act("set_hspeed", speed=3), act("set_vspeed", speed=-3)]},
        "collision_with_obj_wall_side": {"target_object": "obj_wall_side", "actions": [act("reverse_horizontal")]},
        "collision_with_obj_wall_top": {"target_object": "obj_wall_top", "actions": [act("reverse_vertical")]},
        "collision_with_obj_paddle": {"target_object": "obj_paddle", "actions": [act("reverse_vertical")]},
        "collision_with_obj_death_zone": {"target_object": "obj_death_zone", "actions": death}}
    placements = [("obj_paddle", 288, 416), ("obj_ball", 312, 300)]
    for y in range(0, 448, 32):
        placements += [("obj_wall_side", 0, y), ("obj_wall_side", 608, y)]
    for x in range(32, 608, 32):
        placements.append(("obj_wall_top", x, 0))
    for x in range(0, 640, 32):
        placements.append(("obj_death_zone", x, 448))
    if phase >= 2:
        p.obj("obj_brick_parent", "", solid=True)
        ball_ev["collision_with_obj_brick_parent"] = {"target_object": "obj_brick_parent", "actions": [
            act("reverse_vertical"), act("destroy_instance", target="other"), act("set_score", value=10, relative=True)]}
        colours = T04_BRICKS if phase >= 3 else T04_BRICKS[:1]
        for row, (name, rgba) in enumerate(colours):
            p.sprite(f"spr_brick_{name}", "rect", 32, 16, rgba)
            p.obj(f"obj_brick_{name}", f"spr_brick_{name}", solid=True)
            p.data["assets"]["objects"][f"obj_brick_{name}"]["parent"] = "obj_brick_parent"
            for x in range(64, 576, 32):
                placements.append((f"obj_brick_{name}", x, 64 + 16 * row))
    if phase >= 4:
        p.obj("obj_game_controller", "", {
            "create": {"actions": [act("set_lives", value=3), act("set_score", value=0)]},
            "draw": {"actions": [act("draw_score", x=10, y=10, caption="Score: "),
                                 act("draw_lives", x=200, y=10)]},
            "no_more_lives": {"actions": [act("show_message", message="Game Over!"),
                                          act("show_highscore"), act("game_end")]}})
        placements.append(("obj_game_controller", 300, 200))
    p.obj("obj_ball", "spr_ball", ball_ev)
    p.room("room_breakout", 640, 480, placements)
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 05 - Sokoban   (phases 1..3)
# ---------------------------------------------------------------------------

T05_PHASES = ["player_and_walls", "pushing_crates", "targets_and_controller"]

# The tutorial's example level (W wall, T target, P player, C crate, . empty).
T05_LEVEL = [
    "WWWWWWWWWW",
    "W........W",
    "W.P...C..W",
    "W..WW....W",
    "W..WT..C.W",
    "W.....WW.W",
    "W.T......W",
    "W........W",
    "W........W",
    "WWWWWWWWWW",
]


def build_t05(root, phase=3, level=None):
    level = level or T05_LEVEL
    p = Project(root, "Sokoban", 320, 320)
    p.sprite("spr_player", "circle", 32, 32, (70, 200, 240, 255))
    p.sprite("spr_wall", "rect", 32, 32, (90, 90, 100, 255))
    p.obj("obj_wall", "spr_wall", solid=True)
    grid = lambda d: {"actions": [act("move_grid", direction=d, grid_size=32)]}
    player_ev = {"keyboard_press": {"right": grid("right"), "left": grid("left"),
                                    "up": grid("up"), "down": grid("down")},
                 "collision_with_obj_wall": {"target_object": "obj_wall", "actions": [act("stop_movement")]}}
    kinds = {"W": "obj_wall", "P": "obj_player", "C": "obj_crate", "T": "obj_target"}
    if phase >= 2:
        p.sprite("spr_crate", "rect", 32, 32, (170, 110, 50, 255))
        p.obj("obj_crate", "spr_crate", {
            "collision_with_obj_wall": {"target_object": "obj_wall", "actions": [act("stop_movement")]}}, solid=True)
        player_ev["collision_with_obj_crate"] = {"target_object": "obj_crate", "actions": [
            act("if_can_push", direction="facing", object_type="box",
                then_action="push_and_move", else_action="stop_movement")]}
    if phase >= 3:
        p.sprite("spr_target", "circle", 32, 32, (230, 60, 60, 255))
        p.sprite("spr_crate_ok", "rect", 32, 32, (60, 180, 80, 255))
        p.obj("obj_target", "spr_target")
        p.data["assets"]["objects"]["obj_crate"]["events"]["step"] = {"actions": [
            act("if_collision", x=0, y=0, object="obj_target"),
            act("start_block"), act("set_sprite", sprite="spr_crate_ok"), act("end_block"),
            act("else_action"),
            act("start_block"), act("set_sprite", sprite="spr_crate"), act("end_block")]}
        p.obj("obj_controller", "", {
            "draw": {"actions": [act("draw_text", text='"Push crates onto targets!"', x=10, y=10)]},
            "keyboard_press": {"r": {"actions": [act("restart_room", transition=0)]}}})
    p.obj("obj_player", "spr_player", player_ev)
    placements = []
    for r, row in enumerate(level):
        for c, ch in enumerate(row):
            if ch in kinds and not (ch == "C" and phase < 2) and not (ch == "T" and phase < 3):
                placements.append((kinds[ch], c * 32, r * 32))
                if ch in "CTP":       # crates/targets/player stand on empty floor
                    pass
    if phase >= 3:
        placements.append(("obj_controller", 100, 100))
    # Things are drawn in placement order: targets go first so crates/player draw on top of them
    placements.sort(key=lambda t: t[0] != "obj_target")
    p.room("room_sokoban", 320, 320, placements, "#E8E8E8")  # light, as the lesson says
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 06 - Maze: Navigate to the Exit   (phases 1..3)
# ---------------------------------------------------------------------------

T06_PHASES = ["player_and_maze", "coins_and_exit", "game_controller", "bonus_2_5d"]

# The tutorial's example maze (W wall, P player, C coin, E exit); coins and exit added.
T06_LEVEL = [
    "WWWWWWWWWWWWWWWWWWWW",
    "WP.C..W.......W....W",
    "W.WWW.W.WWWWW.W.WW.W",
    "W.W......C......W..W",
    "W.W.WWWWW.WWWWWW.W.W",
    "W...W..........WC..W",
    "WWW.W.WWWWWWW..WWW.W",
    "W.....W.....W......W",
    "W.WWWWW.WWW.WWWWWW.W",
    "W........C.........W",
    "W.WWWWWWWWW.WWWWWW.W",
    "W..........W......CW",
    "WWWWWWWWWWW.W.WWWW.W",
    "WE............W....W",
    "WWWWWWWWWWWWWWWWWWWW",
]


def build_t06(root, phase=4, level=None):
    level = level or T06_LEVEL
    p = Project(root, "Maze")
    p.sprite("spr_player", "circle", 32, 32, (60, 120, 240, 255))
    p.sprite("spr_wall", "rect", 32, 32, (120, 100, 80, 255))
    p.obj("obj_wall", "spr_wall", solid=True)

    # Directional player sprites (Part A, docs/MAZE_2_5D_TUTORIAL_PLAN.md) --
    # core curriculum from phase 1 onward (page 2's Step 3B), a stand-in for
    # the real Tutorials/06_maze/assets/spr_player_{up,down,left,right}.png
    # hand-drawn art (4 distinct colours here instead, same "simple flat
    # shapes" convention every other builder in this file uses).
    p.sprite("spr_player_right", "circle", 32, 32, (60, 150, 255, 255))
    p.sprite("spr_player_left", "circle", 32, 32, (40, 100, 200, 255))
    p.sprite("spr_player_up", "circle", 32, 32, (90, 170, 255, 255))
    p.sprite("spr_player_down", "circle", 32, 32, (30, 80, 170, 255))

    right_actions = [act("set_hspeed", speed=4), act("set_sprite", sprite="spr_player_right")]
    left_actions = [act("set_hspeed", speed=-4), act("set_sprite", sprite="spr_player_left")]
    up_actions = [act("set_vspeed", speed=-4), act("set_sprite", sprite="spr_player_up")]
    down_actions = [act("set_vspeed", speed=4), act("set_sprite", sprite="spr_player_down")]
    player_ev = {
        "keyboard": {
            "right": {"actions": right_actions},
            "left": {"actions": left_actions},
            "down": {"actions": down_actions},
            "up": {"actions": up_actions},
            "nokey": {"actions": [act("stop_movement")]}},
        "collision_with_obj_wall": {"target_object": "obj_wall", "actions": [act("stop_movement")]}}
    kinds = {"W": "obj_wall", "P": "obj_player"}
    if phase >= 2:
        p.sprite("spr_coin", "circle", 32, 32, (250, 210, 40, 255))
        p.sprite("spr_exit", "rect", 32, 32, (40, 200, 90, 255))
        p.obj("obj_coin", "spr_coin", {"collision_with_obj_player": {"target_object": "obj_player", "actions": [
            act("set_score", value=10, relative=True), act("destroy_instance", target="self")]}})
        p.obj("obj_exit", "spr_exit", {"collision_with_obj_player": {"target_object": "obj_player", "actions": [
            act("show_message", message="You Win!"), act("restart_room", transition=0)]}})
        kinds.update({"C": "obj_coin", "E": "obj_exit"})
    placements = [(kinds[ch], c * 32, r * 32) for r, row in enumerate(level)
                  for c, ch in enumerate(row) if ch in kinds]
    if phase >= 3:
        p.obj("obj_game_controller", "", {
            "create": {"actions": [act("set_score", value=0)]},
            "draw": {"actions": [act("draw_score", x=10, y=10, caption="Score: ")]}})
        placements.append(("obj_game_controller", 40, 40))
    if phase >= 4:
        # Part B, the "Make It 2.5D" bonus page: enable the raycast view on
        # the player (camera_object defaults to the caller) and give the
        # camera the same facing angle as the sprite each key already picks
        # -- the obj_wall collision event above already makes walls solid
        # to the player, nothing new needed there (see the bonus page's own
        # "Walls Are Already Solid" callout).
        player_ev["create"] = {"actions": [
            act("enable_raycast_view", cell_size=32, fov=66, render_distance=20)]}
        right_actions.append(act("set_facing_angle", angle=0))
        left_actions.append(act("set_facing_angle", angle=180))
        up_actions.append(act("set_facing_angle", angle=90))
        down_actions.append(act("set_facing_angle", angle=270))
    p.obj("obj_player", "spr_player", player_ev)
    p.room("room_maze", 640, 480, placements)
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 07 - Platformer: Run, Jump, Collect   (phases 1..3)
# ---------------------------------------------------------------------------

T07_PHASES = ["jumping_player", "coins_and_hazards", "game_controller"]

# 25 columns x 15 rows of 32 px = 800 x 480 (G ground/platform, P player, C coin, X spike, F flag)
T07_LEVEL = [
    "                         ",
    "                         ",
    "                         ",
    "                         ",
    "                         ",
    "                         ",
    "                         ",
    "                       F ",
    "                      GGG",
    "            C   C        ",
    "         GGGG  GGGG      ",
    "      C                  ",
    "     GGG     C     GGG   ",
    " P        X      X       ",
    "GGGGGGG  GGGGGG  GGGGGGGG",
]


def build_t07(root, phase=3, level=None):
    level = level or T07_LEVEL
    p = Project(root, "Platformer")
    p.sprite("spr_player", "rect", 32, 32, (60, 120, 240, 255))
    p.sprite("spr_ground", "rect", 32, 32, (90, 160, 60, 255))
    p.obj("obj_ground", "spr_ground", solid=True)
    player_ev = {
        "create": {"actions": [act("set_gravity", direction=270, gravity=0.5)]},
        "keyboard": {
            "left": {"actions": [act("set_hspeed", speed=-4)]},
            "right": {"actions": [act("set_hspeed", speed=4)]},
            "nokey": {"actions": [act("set_hspeed", speed=0)]}},
        "keyboard_press": {"up": {"actions": [act("set_vspeed", speed=-10)]}},
        "collision_with_obj_ground": {"target_object": "obj_ground", "actions": [act("stop_movement")]}}
    kinds = {"G": "obj_ground", "P": "obj_player"}
    if phase >= 2:
        p.sprite("spr_coin", "circle", 32, 32, (250, 210, 40, 255))
        p.sprite("spr_spike", "ship", 32, 32, (200, 200, 210, 255))
        p.sprite("spr_flag", "rect", 32, 32, (230, 60, 60, 255))
        for n in ("coin", "spike", "flag"):
            p.obj(f"obj_{n}", f"spr_{n}")
        player_ev["collision_with_obj_coin"] = {"target_object": "obj_coin", "actions": [
            act("set_score", value=10, relative=True), act("destroy_instance", target="other")]}
        player_ev["collision_with_obj_spike"] = {"target_object": "obj_spike", "actions": [act("restart_room", transition=0)]}
        player_ev["collision_with_obj_flag"] = {"target_object": "obj_flag", "actions": [act("show_message", message="You Win!")]}
        kinds.update({"C": "obj_coin", "X": "obj_spike", "F": "obj_flag"})
    if phase >= 3:
        player_ev["collision_with_obj_spike"]["actions"].insert(0, act("set_lives", value=-1, relative=True))
        p.obj("obj_game_controller", "", {
            "game_start": {"actions": [act("set_score", value=0), act("set_lives", value=3)]},
            "draw": {"actions": [act("draw_score", x=10, y=10, caption="Score: "),
                                 act("draw_lives", x=200, y=10)]}})
    p.obj("obj_player", "spr_player", player_ev)
    placements = [(kinds[ch], c * 32, r * 32) for r, row in enumerate(level)
                  for c, ch in enumerate(row) if ch in kinds]
    if phase >= 3:
        placements.append(("obj_game_controller", 400, 100))
    p.room("room_level1", 800, 480, placements, "#87CEEB")
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 08 - Lunar Lander   (phases 1..3)
# ---------------------------------------------------------------------------

T08_PHASES = ["flying_lander", "landing_and_crashing", "game_controller"]

# 20 x 15 tiles of 32 px = 640 x 480 (G ground, L lander start, P landing pad)
T08_LEVEL = [
    "                    ",
    "  L                 ",
    "                    ",
    "                    ",
    "                    ",
    "                    ",
    "                    ",
    "                    ",
    "                    ",
    "                    ",
    "GG       GG         ",
    "GGG     GGGG    PP  ",
    "GGGGG   GGGGG  GGGGG",
    "GGGGGGGGGGGGGGGGGGGG",
    "GGGGGGGGGGGGGGGGGGGG",
]


def build_t08(root, phase=3, level=None, draw_colour=True):
    level = level or T08_LEVEL
    p = Project(root, "LunarLander")
    p.sprite("spr_lander", "ship", 32, 32, (220, 220, 230, 255))
    p.sprite("spr_ground", "rect", 32, 32, (120, 110, 100, 255))
    p.obj("obj_ground", "spr_ground", solid=True)
    lander_ev = {
        "create": {"actions": [act("set_gravity", direction=270, gravity=0.05)]},
        "keyboard": {
            "up": {"actions": [act("set_vspeed", speed=-2)]},
            "left": {"actions": [act("set_hspeed", speed=-2)]},
            "right": {"actions": [act("set_hspeed", speed=2)]},
            "nokey": {"actions": [act("set_hspeed", speed=0)]}}}
    kinds = {"G": "obj_ground", "L": "obj_lander"}
    if phase >= 2:
        p.sprite("spr_pad", "rect", 32, 32, (40, 220, 80, 255))
        p.obj("obj_pad", "spr_pad", solid=True)
        lander_ev["collision_with_obj_pad"] = {"target_object": "obj_pad", "actions": [
            act("stop_movement"), act("set_gravity", direction=270, gravity=0),
            act("show_message", message="Landing successful!")]}
        lander_ev["collision_with_obj_ground"] = {"target_object": "obj_ground", "actions": [
            act("show_message", message="Crashed!"), act("restart_room", transition=0)]}
        kinds["P"] = "obj_pad"
    if phase >= 3:
        draw = [act("draw_text", text='"Lunar Lander"', x=10, y=10),
                act("draw_text", text='"Land on the green pad!"', x=10, y=30)]
        if draw_colour:
            draw.insert(0, act("set_draw_color", color="#ffffff"))
        p.obj("obj_game_controller", "", {
            "create": {"actions": [act("set_score", value=0)]}, "draw": {"actions": draw}})
    p.obj("obj_lander", "spr_lander", lander_ev)
    placements = [(kinds[ch], c * 32, r * 32) for r, row in enumerate(level)
                  for c, ch in enumerate(row) if ch in kinds]
    if phase >= 3:
        placements.append(("obj_game_controller", 300, 100))
    p.room("room_game", 640, 480, placements, "#000000")
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 09 - Catch the Coins: Win and Lose   (phases 1..4)
# ---------------------------------------------------------------------------

T09_PHASES = ["moving_player", "coins_and_enemy", "catching_and_crashing", "winning"]


def build_t09(root, phase=4, coin_xs=(100, 260, 420, 580, 740), enemy_x=340):
    """Room 1024x768 (the IDE's default room size). The 'With Game Over Screen'
    template's room_gameover is reproduced with a tiny controller object."""
    p = Project(root, "CatchTheCoins", 1024, 768)
    p.sprite("spr_player", "rect", 32, 32, (60, 200, 90, 255))
    p.obj("obj_player", "spr_player", {"keyboard": {
        "left": {"actions": [act("set_hspeed", speed=-5)]},
        "right": {"actions": [act("set_hspeed", speed=5)]},
        "nokey": {"actions": [act("stop_movement")]}}})
    placements = [("obj_player", 496, 700)]
    if phase >= 2:
        p.sprite("spr_coin", "circle", 24, 24, (250, 210, 40, 255))
        p.sprite("spr_enemy", "rect", 32, 32, (220, 40, 40, 255))
        # missed coins/enemies reappear at the top (Outside Room -> Set variable y = 0)
        fall = lambda: {"create": {"actions": [act("set_vspeed", speed=3)]},
                        "outside_room": {"actions": [act("set_variable", variable="y", value=0)]}}
        p.obj("obj_coin", "spr_coin", fall())
        p.obj("obj_enemy", "spr_enemy", fall())
        placements += [("obj_coin", x, 20) for x in coin_xs] + [("obj_enemy", enemy_x, 20)]
    ev = p.data["assets"]["objects"]["obj_player"]["events"]
    if phase >= 3:
        ev["create"] = {"actions": [act("set_score", value=0)]}
        ev["collision_with_obj_coin"] = {"target_object": "obj_coin", "actions": [
            act("set_score", value=1, relative=True), act("destroy_instance", target="other")]}
        ev["collision_with_obj_enemy"] = {"target_object": "obj_enemy", "actions": [
            act("goto_room", room="room_gameover")]}
        ev["draw"] = {"actions": [act("draw_score", x=10, y=10, caption="Score: ")]}
        p.obj("obj_gameover", "", {
            "draw": {"actions": [act("set_draw_color", color="#ffffff"),
                                 act("draw_text", text='"GAME OVER"', x=440, y=320),
                                 act("draw_text", text='"Press SPACE to play again"', x=380, y=400)]},
            "keyboard_press": {"space": {"actions": [act("restart_game")]}}})
    if phase >= 4:
        p.obj("obj_win_text", "", {
            "draw": {"actions": [act("draw_text", text='"YOU WIN!"', x=412, y=320),
                                 act("draw_text", text='"Press SPACE to play again"', x=340, y=400)]},
            "keyboard_press": {"space": {"actions": [act("restart_game")]}}})
        ev["step"] = {"actions": [
            act("test_instance_count", object="obj_coin", number=0, operation="equal"),
            act("start_block"), act("goto_room", room="room_win"), act("end_block")]}
    p.room("room_main", 1024, 768, placements)
    if phase >= 3:
        p.room("room_gameover", 1024, 768, [("obj_gameover", 10, 10)], "#400000")
    if phase >= 4:
        p.room("room_win", 1024, 768, [("obj_win_text", 10, 10)], "#B0E8A0")
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 10 - Turn-Based Multiplayer: Tic-Tac-Toe by File Exchange (phases 1..4)
# Built exactly as the pages describe (NOT the bundled fichier_1 sample, which
# is a differently-structured finished version).
# ---------------------------------------------------------------------------

T10_PHASES = ["the_board", "host_and_join", "taking_turns", "winning_and_playing_again"]
T10_CELLS = [(c, r) for r in range(3) for c in range(3)]
T10_LINES = [((0, 0), (1, 0), (2, 0)), ((0, 1), (1, 1), (2, 1)), ((0, 2), (1, 2), (2, 2)),
             ((0, 0), (0, 1), (0, 2)), ((1, 0), (1, 1), (1, 2)), ((2, 0), (2, 1), (2, 2)),
             ((0, 0), (1, 1), (2, 2)), ((2, 0), (1, 1), (0, 2))]


def _cond(expression, then_actions, else_actions=None):
    return act("if_condition", condition_type="expression", expression=expression,
               then_actions=then_actions, else_actions=else_actions or [])


def build_t10(root, phase=4, folder="tictactoe_files", draw_colour=True):
    p = Project(root, "TicTacToeFiles", 1024, 768)
    name = lambda c, r: f"cell_{c}_{r}"
    box = lambda c, r: f"mouse_x >= {90 + 100 * c} and mouse_x < {190 + 100 * c} and mouse_y >= {90 + 100 * r} and mouse_y < {190 + 100 * r}"
    create = [act("set_variable", variable=name(c, r), value='""') for c, r in T10_CELLS]
    draw = []
    if draw_colour:
        draw.append(act("set_draw_color", color="#ffffff"))
    ev = {}
    if phase >= 2:
        create.append(act("set_variable", variable="my_mark", value='""'))
        ev["keyboard_press"] = {
            "h": {"actions": [act("host_game_files", folder=folder, max_players=2, player_name="Player 1",
                                  round_deadline=20),
                              act("set_variable", variable="my_mark", value='"X"')]},
            "j": {"actions": [act("join_game_files", folder=folder, player_name="Player 2"),
                              act("set_variable", variable="my_mark", value='"O"')]}}
        draw.append(_cond("global.waiting_for_players == 1", [
            act("draw_text", text='"Waiting for opponent..."', x=90, y=40), act("exit_event")],
            [act("draw_text", text='"You are " + my_mark', x=90, y=40)]))
    draw += [act("draw_line", x1=190, y1=90, x2=190, y2=390), act("draw_line", x1=290, y1=90, x2=290, y2=390),
             act("draw_line", x1=90, y1=190, x2=390, y2=190), act("draw_line", x1=90, y1=290, x2=390, y2=290)]
    if phase < 3:
        draw += [_cond(f'{name(c, r)} != ""', [act("draw_text", text=name(c, r), x=125 + 100 * c, y=115 + 100 * r)])
                 for c, r in T10_CELLS]
        ev["mouse_left_global_press"] = {"actions": [
            _cond(f'{name(c, r)} == "" and {box(c, r)}', [act("set_variable", variable=name(c, r), value='"X"')])
            for c, r in T10_CELLS]}
    else:
        create += [act("set_variable", variable="last_round_acted", value=0),
                   act("set_variable", variable="my_turn", value=0)]
        ev["step"] = {"actions": [
            _cond('(global.round_number % 2 == 1 and my_mark == "X") or (global.round_number % 2 == 0 and my_mark == "O")',
                  [act("set_variable", variable="my_turn", value=1)],
                  [act("set_variable", variable="my_turn", value=0)]),
            _cond("my_turn == 0 and last_round_acted != global.round_number", [
                act("end_turn"), act("set_variable", variable="last_round_acted", value="global.round_number")])]}
        ev["mouse_left_global_press"] = {"actions": [
            _cond(f'{name(c, r)} == "" and my_turn == 1 and {box(c, r)}', [
                act("set_shared_var_files", name=name(c, r), value="my_mark"), act("end_turn")])
            for c, r in T10_CELLS]}
        draw += [_cond(f"global.{name(c, r)} != 0", [act("draw_text", text=f"global.{name(c, r)}", x=125 + 100 * c, y=115 + 100 * r)])
                 for c, r in T10_CELLS]
    if phase >= 4:
        create.append(act("set_variable", variable="winner", value='""'))
        ev["round_resolved"] = {"actions": [
            _cond(f"global.{name(*a)} == global.{name(*b)} and global.{name(*b)} == global.{name(*c)} and global.{name(*a)} != 0",
                  [act("set_variable", variable="winner", value=f"global.{name(*a)}")])
            for a, b, c in T10_LINES]}
        draw.append(_cond('winner != ""', [act("draw_text", text='winner + " wins! Press SPACE to play again."', x=20, y=430)]))
        ev.setdefault("keyboard_press", {})["space"] = {"actions": [_cond('winner != ""', [act("leave_game_files")])]}
    ev["create"] = {"actions": create}
    ev["draw"] = {"actions": draw}
    p.obj("obj_game", "", ev)
    p.room("room_board", 480, 480, [("obj_game", 10, 10)])
    return p.save()


# ---------------------------------------------------------------------------
# Tutorials 11-14 - the 2.5D series. The lesson projects are built by the
# truth-test builders in tests/test_raycast_tutorial_lessons.py (one source, so
# the zips teachers download are exactly what the tests run).
# ---------------------------------------------------------------------------

def _raycast_lessons():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "test_raycast_tutorial_lessons", ROOT / "tests" / "test_raycast_tutorial_lessons.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


T11_PHASES = ["finished"]
T12_PHASES = ["start", "finished"]
T13_PHASES = ["start", "finished"]
T14_PHASES = ["start", "finished"]


def build_t11(root, phase=1):
    return _raycast_lessons()._build_lesson11(Path(root), with_collision_event=True)


def build_t12(root, phase=2):
    m = _raycast_lessons()
    return m._build_lesson11(Path(root), True) if phase == 1 else m._build_lesson12(Path(root))


def build_t13(root, phase=2):
    m = _raycast_lessons()
    return m._build_lesson11(Path(root), True) if phase == 1 else m._build_lesson13(Path(root))


def build_t14(root, phase=2):
    m = _raycast_lessons()
    if phase == 1:
        return m._build_lesson13(Path(root))
    hud = [act("draw_doom_hud", x=0, y=-1, width=0, height=64, health_label="HEALTH", score_label="SCORE "),
           act("draw_minimap", x=230, y=10, size=80)]
    return m._build_lesson14(Path(root), hud, viewport_height=256)


# ---------------------------------------------------------------------------
# Tutorial 15 - Fruit Fusion: a simplified merge game   (phases 1..4)
#
# Each fruit tier is its OWN object (obj_fruit_cherry/_strawberry/_orange),
# not one object with a random "level" -- so the collision event that fires
# already tells the basket which tier was caught, with no conditional
# needed at spawn time and no need to read a variable off the caught
# instance before destroying it. The basket always holds exactly one fruit
# (starts holding a cherry, so there's no "empty" state); the only
# conditional in the whole game is a single if/else per merge tier
# ("does this match what I'm holding?"), repeated once per phase with one
# new fruit type added -- see docs/TUTORIAL_15_FRUIT_FUSION_PLAN.md.
# ---------------------------------------------------------------------------

T15_PHASES = ["moving_basket", "first_merge", "second_merge", "winning"]


def build_t15(root, phase=4):
    p = Project(root, "FruitFusion", 640, 480)

    p.sprite_from_image("spr_basket_empty", _basket_art(56, 40, None, 0), 56, 40)
    p.sprite_from_image("spr_basket_cherry", _basket_art(56, 40, (210, 30, 30, 255), 9), 56, 40)
    p.sprite_from_image("spr_basket_strawberry", _basket_art(56, 40, (235, 60, 90, 255), 12), 56, 40)
    p.sprite_from_image("spr_basket_orange", _basket_art(56, 40, (250, 140, 20, 255), 15), 56, 40)
    p.sprite_from_image("spr_basket_watermelon", _basket_art(56, 40, (60, 170, 80, 255), 18), 56, 40)

    player_ev = {"keyboard": {
        "left": {"actions": [act("set_hspeed", speed=-5)]},
        "right": {"actions": [act("set_hspeed", speed=5)]},
        "nokey": {"actions": [act("stop_movement")]}}}
    placements = [("obj_player", 304, 430)]
    basket_sprite = "spr_basket_empty"

    def falling_fruit(sprite_name_, w, color):
        p.sprite(sprite_name_, "circle", w, w, color)
        return {"create": {"actions": [act("set_vspeed", speed=3)]},
                "outside_room": {"actions": [act("destroy_instance", target="self")]}}

    def merge_action(matches_level, next_level, bonus, next_sprite, win=False):
        then_actions = [act("set_variable", variable="held_level", value=next_level),
                        act("set_score", value=bonus, relative=True),
                        act("set_sprite", sprite=next_sprite)]
        if win:
            then_actions.append(act("goto_room", room="room_win"))
        # The If block's "variable" option, as the handout and lesson page
        # tell a Beginner-edition student to build it (2026-11-18).
        return [act("if_condition", condition_type="variable_compare",
                    variable="held_level", operator="==", value=str(matches_level),
                    then_actions=then_actions,
                    else_actions=[act("set_score", value=1, relative=True)]),
                act("destroy_instance", target="other")]

    # Each spawner's irandom() upper bound is room width (640) minus that
    # fruit's own sprite width, so a fruit can never spawn hanging off the
    # room's right edge -- exact per-sprite, not one shared conservative
    # number (classroom report, 2026-10-11: the tutorial itself used to just
    # say "a random x" with no bound at all).
    if phase >= 2:
        p.obj("obj_fruit_cherry", "spr_fruit_cherry", falling_fruit("spr_fruit_cherry", 20, (210, 30, 30, 255)))
        p.obj("obj_spawn_cherry", "", {
            "create": {"actions": [act("set_alarm", alarm_number=0, steps=90)]},
            "alarm_0": {"actions": [act("create_instance", object="obj_fruit_cherry", x="irandom(620)", y=0),
                                    act("set_alarm", alarm_number=0, steps=90)]}})
        placements.append(("obj_spawn_cherry", 10, 10))
        player_ev["create"] = {"actions": [act("set_score", value=0),
                                           act("set_variable", variable="held_level", value=1)]}
        player_ev["draw"] = {"actions": [act("draw_score", x=10, y=10, caption="Score: ")]}
        player_ev["collision_with_obj_fruit_cherry"] = {
            "target_object": "obj_fruit_cherry",
            "actions": merge_action(1, 2, 10, "spr_basket_strawberry")}
        basket_sprite = "spr_basket_cherry"

    if phase >= 3:
        p.obj("obj_fruit_strawberry", "spr_fruit_strawberry",
              falling_fruit("spr_fruit_strawberry", 26, (235, 60, 90, 255)))
        p.obj("obj_spawn_strawberry", "", {
            "create": {"actions": [act("set_alarm", alarm_number=0, steps=120)]},
            "alarm_0": {"actions": [act("create_instance", object="obj_fruit_strawberry", x="irandom(614)", y=0),
                                    act("set_alarm", alarm_number=0, steps=120)]}})
        placements.append(("obj_spawn_strawberry", 10, 50))
        player_ev["collision_with_obj_fruit_strawberry"] = {
            "target_object": "obj_fruit_strawberry",
            "actions": merge_action(2, 3, 20, "spr_basket_orange")}

    if phase >= 4:
        p.obj("obj_fruit_orange", "spr_fruit_orange", falling_fruit("spr_fruit_orange", 32, (250, 140, 20, 255)))
        p.obj("obj_spawn_orange", "", {
            "create": {"actions": [act("set_alarm", alarm_number=0, steps=150)]},
            "alarm_0": {"actions": [act("create_instance", object="obj_fruit_orange", x="irandom(608)", y=0),
                                    act("set_alarm", alarm_number=0, steps=150)]}})
        placements.append(("obj_spawn_orange", 10, 90))
        player_ev["collision_with_obj_fruit_orange"] = {
            "target_object": "obj_fruit_orange",
            "actions": merge_action(3, 4, 50, "spr_basket_watermelon", win=True)}
        p.obj("obj_win_text", "", {
            "draw": {"actions": [act("set_draw_color", color="#ffffff"),
                                 act("draw_text", text='"YOU WIN! You made a watermelon!"', x=120, y=220),
                                 act("draw_text", text='"Press SPACE to play again"', x=190, y=260)]},
            "keyboard_press": {"space": {"actions": [act("restart_game")]}}})

    p.obj("obj_player", basket_sprite, player_ev)
    p.room("room_main", 640, 480, placements, "#cfe8ff")
    if phase >= 4:
        p.room("room_win", 640, 480, [("obj_win_text", 10, 10)], "#B0E8A0")
    return p.save()


# ---------------------------------------------------------------------------
# Tutorial 16 - Fruit Basket: a complete game with zero variables   (phases 1..4)
#
# Companion to Tutorial 15 for students not ready for a held-fruit variable
# yet. Fruit and bombs are placed once in the room and never move or
# respawn, so nothing ever needs recycling (the thing that forces Tutorial
# 9's set_variable y=0 reset) and there is no state to remember across a
# catch (the thing that forces Tutorial 15's held_level variable). Every
# mechanic is a single pre-wired action: destroy_instance + set_score for a
# catch, restart_room for a bomb touch, test_instance_count for the win
# check -- see docs/TUTORIAL_16_FRUIT_BASKET_PLAN.md.
# ---------------------------------------------------------------------------

T16_PHASES = ["moving_basket", "fruit_and_bombs", "catching_and_avoiding", "winning"]

T16_FRUIT_XS = (60, 170, 400, 480, 540)
T16_BOMB_XS = (10, 600)
# Clearances, all checked against the player's 56px-wide box starting at
# x=304 (so standing still never auto-catches a fruit, the bug a first
# draft of this layout had with a fruit at x=300) and against each other
# (so a fruit and a bomb never sit on top of one another): fruit positions
# stay outside [304-82, 360] (82 = basket width 56 + fruit width 26), and
# both bombs stay >=24px clear of the nearest fruit.


def build_t16(root, phase=4, fruit_xs=T16_FRUIT_XS, bomb_xs=T16_BOMB_XS):
    p = Project(root, "FruitBasket", 640, 480)
    p.sprite_from_image("spr_basket", _basket_art(56, 40, None, 0), 56, 40)

    player_ev = {"keyboard": {
        "left": {"actions": [act("set_hspeed", speed=-5)]},
        "right": {"actions": [act("set_hspeed", speed=5)]},
        "nokey": {"actions": [act("stop_movement")]}}}
    placements = [("obj_player", 304, 430)]

    if phase >= 2:
        p.sprite("spr_fruit", "circle", 26, 26, (90, 170, 60, 255))
        p.sprite("spr_bomb", "circle", 26, 26, (40, 40, 40, 255))
        p.obj("obj_fruit", "spr_fruit", {})
        p.obj("obj_bomb", "spr_bomb", {})
        placements += [("obj_fruit", x, 430) for x in fruit_xs]
        placements += [("obj_bomb", x, 430) for x in bomb_xs]

    if phase >= 3:
        player_ev["create"] = {"actions": [act("set_score", value=0)]}
        player_ev["draw"] = {"actions": [act("draw_score", x=10, y=10, caption="Score: ")]}
        player_ev["collision_with_obj_fruit"] = {
            "target_object": "obj_fruit",
            "actions": [act("set_score", value=10, relative=True),
                        act("destroy_instance", target="other")]}
        player_ev["collision_with_obj_bomb"] = {
            "target_object": "obj_bomb", "actions": [act("restart_room")]}

    if phase >= 4:
        player_ev["step"] = {"actions": [
            act("test_instance_count", object="obj_fruit", number=0, operation="equal"),
            act("start_block"), act("goto_room", room="room_win"), act("end_block")]}
        p.obj("obj_win_text", "", {
            "draw": {"actions": [act("draw_text", text='"YOU WIN!"', x=412, y=320),
                                 act("draw_text", text='"Press SPACE to play again"', x=340, y=400)]},
            "keyboard_press": {"space": {"actions": [act("restart_game")]}}})

    p.obj("obj_player", "spr_basket", player_ev)
    p.room("room_main", 640, 480, placements, "#cfe8ff")
    if phase >= 4:
        p.room("room_win", 640, 480, [("obj_win_text", 10, 10)], "#B0E8A0")
    return p.save()


BUILDERS = {  # folder -> (builder, phase names)
    "02_first_game": (build_t02, T02_PHASES),
    "03_pong": (build_t03, T03_PHASES),
    "04_breakout": (build_t04, T04_PHASES),
    "05_sokoban": (build_t05, T05_PHASES),
    "06_maze": (build_t06, T06_PHASES),
    "07_platformer": (build_t07, T07_PHASES),
    "08_lunar_lander": (build_t08, T08_PHASES),
    "09_catch_the_coins": (build_t09, T09_PHASES),
    "10_file_exchange_multiplayer": (build_t10, T10_PHASES),
    "11_raycast_first_steps": (build_t11, T11_PHASES),
    "12_raycast_textures": (build_t12, T12_PHASES),
    "13_raycast_goals_monsters": (build_t13, T13_PHASES),
    "14_raycast_hud_minimap": (build_t14, T14_PHASES),
    "15_fruit_fusion": (build_t15, T15_PHASES),
    "16_fruit_basket": (build_t16, T16_PHASES),
}


def build_checkpoint_zips(out_dir):
    """One zip per tutorial: phaseN_<name>/ project folders, each opens in the IDE."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    tmp = out_dir / "_tmp"
    for folder, (builder, names) in BUILDERS.items():
        shutil.rmtree(tmp, ignore_errors=True)
        for i, name in enumerate(names, 1):
            builder(tmp / f"phase{i}_{name}", i)
        zpath = out_dir / f"{folder}_checkpoints.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(tmp.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(tmp).as_posix())
        made.append(zpath)
    shutil.rmtree(tmp, ignore_errors=True)
    return made


if __name__ == "__main__":
    target = ROOT / "wiki" / "downloads" / "solutions"
    for z in build_checkpoint_zips(target):
        print("wrote", os.path.relpath(z, ROOT))
