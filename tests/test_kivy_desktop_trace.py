"""The desktop engine and the Kivy export put every instance in the same place (docs/KIVY_ORIGIN_SCALE_PLAN.md).

tools/compare_kivy_desktop.py runs a room on the real desktop GameRunner and its generated Kivy export
under real Kivy (a subprocess; skipped where Kivy or a GL context is missing), and compares, step by step,
each instance's author position and where its picture is drawn.

The differences the plan's units remove are pinned as STRICT expected failures naming the unit: when the
unit lands the test passes, strict xfail turns that into a failure, and the unit removes the marker.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import compare_kivy_desktop as trace  # noqa: E402
from tutorial_reference_projects import Project, act  # noqa: E402


def _compare(example, steps):
    pytest.importorskip("kivy")
    try:
        return trace.compare(str(example), steps)
    except trace.KivyUnavailable as exc:
        pytest.skip(f"real Kivy cannot run here: {exc}")


def _centred_origin_project(root):
    """One 32x32 sprite with its origin in the middle, one instance of it at (100, 100); the room's
    grid is the sprite's size, so only the origin can make the two sides disagree."""
    p = Project(root, "centred_origin", 320, 240)
    p.sprite("spr_ball", "circle", 32, 32, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=16, origin_y=16)
    p.obj("obj_ball", "spr_ball")
    p.room("room0", 320, 240, [("obj_ball", 100, 100)])
    p.save()
    return root


def _origin_paths_project(root):
    """The two other ways an instance gets a position: created at run time (a sprite-less spawner's
    Create event makes a centred ball at (200, 150)), and a sprite CHANGE (obj_swap starts as a 16x8
    sprite with origin (8, 4) and switches to the 32x32 centred one in its Create event: the desktop
    keeps x/y, the picture moves)."""
    p = Project(root, "origin_paths", 320, 240)
    p.sprite("spr_ball", "circle", 32, 32, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=16, origin_y=16)
    p.sprite("spr_small", "rect", 16, 8, (40, 220, 40))
    p.data["assets"]["sprites"]["spr_small"].update(origin_x=8, origin_y=4)
    p.obj("obj_ball", "spr_ball")
    p.obj("obj_spawner", "", {"create": {"actions": [act("create_instance", object="obj_ball", x=200, y=150)]}})
    p.obj("obj_swap", "spr_small", {"create": {"actions": [act("set_sprite", sprite="spr_ball", subimage=-1, speed=-1)]}})
    p.room("room0", 320, 240, [("obj_spawner", 0, 0), ("obj_swap", 60, 60)])
    p.save()
    return root


def test_created_and_resprited_instances_keep_the_authors_point(tmp_path):
    """K3: _create_gm placed by the author's y only, and a sprite change kept the picture's
    bottom-left corner instead of the origin point."""
    assert _compare(_origin_paths_project(tmp_path / "p"), 3) is None


def _reads_its_own_x_project(root):
    """A centred ball whose Step event reads and writes the AUTHOR's x: `x = x + 3` (absolute, so
    a read and a write), and past x 130 a jump back to (40, 100). On the desktop x is the origin
    point; generated Kivy code used to read the picture's left edge instead."""
    p = Project(root, "reads_x", 320, 240)
    p.sprite("spr_ball", "circle", 32, 32, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=16, origin_y=16)
    p.obj("obj_ball", "spr_ball", {"step": {"actions": [
        act("set_variable", variable="x", value="x + 3", scope="self", relative=False),
        {"action": "test_expression", "parameters": {"expression": "x > 130", "then_actions": [
            act("jump_to_position", x=40, y=100, relative=False)]}},
    ]}})
    p.room("room0", 320, 240, [("obj_ball", 100, 100)])
    p.save()
    return root


def test_generated_code_reads_and_writes_the_authors_x(tmp_path):
    """K4: every author-facing x in the generated code goes through _gm_x / _set_gm_x."""
    assert _compare(_reads_its_own_x_project(tmp_path / "p"), 20) is None


def _collision_box_project(root):
    """A 32x32 sprite whose opaque part is the middle 16x16 moves right at 2 px a step and stops
    (Set Horizontal Speed 0) in its collision event with a wall: the desktop collides on the opaque
    box, so it gets 8 px closer than a whole-frame test would let it."""
    from PIL import Image
    p = Project(root, "collision_box", 320, 240)
    dot = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dot.paste((240, 200, 40, 255), (8, 8, 24, 24))
    p.sprite_from_image("spr_dot", dot, 32, 32)
    # opaque only in rows 4..12: its box is near the TOP of the frame, so a box measured from the
    # wrong end (rows 20..28) would touch the second wall, placed just below the real box
    band = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    band.paste((40, 200, 240, 255), (8, 4, 24, 12))
    p.sprite_from_image("spr_band", band, 32, 32)
    p.sprite("spr_wall", "rect", 32, 32, (90, 90, 90))
    stop = {"create": {"actions": [act("set_hspeed", speed=2)]},
            "collision_with_obj_wall": {"actions": [act("set_hspeed", speed=0)]}}
    p.obj("obj_mover", "spr_dot", stop)
    p.obj("obj_band", "spr_band", stop)
    p.obj("obj_wall", "spr_wall")
    p.room("room0", 320, 240, [("obj_mover", 40, 96), ("obj_wall", 120, 96),
                               ("obj_band", 40, 160), ("obj_wall", 120, 174)])
    p.save()
    return root


def test_collisions_use_the_sprites_collision_box(tmp_path):
    """K5: Kivy collided on the whole frame, stopping the mover 8 px short."""
    assert _compare(_collision_box_project(tmp_path / "p"), 40) is None


def _follow_camera_project(root):
    """A 960x720 room seen through a 320x240 view that starts at (40, 30) and follows a centred
    ball moving down-right at (3, 2) a step, with 64 px borders."""
    p = Project(root, "follow_camera", 320, 240)
    p.sprite("spr_ball", "circle", 32, 32, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=16, origin_y=16)
    p.obj("obj_ball", "spr_ball", {"create": {"actions": [act("set_hspeed", speed=3), act("set_vspeed", speed=2)]}})
    p.room("room0", 960, 720, [("obj_ball", 150, 120)])
    p.data["assets"]["rooms"]["room0"].update(views_enabled=True, views={"view_0": {
        "visible": True, "view_x": 40, "view_y": 30, "view_w": 320, "view_h": 240,
        "port_x": 0, "port_y": 0, "port_w": 320, "port_h": 240,
        "follow": "obj_ball", "hborder": 64, "vborder": 64, "hspeed": -1, "vspeed": -1}})
    p.save()
    return root


def test_the_camera_starts_and_follows_where_the_desktops_does(tmp_path):
    """K6: the view's y was exported unflipped (the camera started at the room's bottom), and the
    follow tracked the picture's bottom-left corner instead of the sprite's origin."""
    assert _compare(_follow_camera_project(tmp_path / "p"), 60) is None


def _outside_room_project(root):
    """Two centred balls leave a 320x240 room, one to the right (hspeed 5), one at the top (vspeed
    -4), and wrap back in their Outside Room event (Set Variable x = 16 / y = 220). The desktop fires
    it every step the picture is wholly outside the room; the Kivy scene never fired it at all."""
    p = Project(root, "outside_room", 320, 240)
    p.sprite("spr_ball", "circle", 32, 32, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=16, origin_y=16)
    p.obj("obj_right", "spr_ball", {
        "create": {"actions": [act("set_hspeed", speed=5)]},
        "outside_room": {"actions": [act("set_variable", variable="x", value=16, scope="self", relative=False)]}})
    p.obj("obj_up", "spr_ball", {
        "create": {"actions": [act("set_vspeed", speed=-4)]},
        "outside_room": {"actions": [act("set_variable", variable="y", value=220, scope="self", relative=False)]}})
    p.room("room0", 320, 240, [("obj_right", 280, 60), ("obj_up", 160, 40)])
    p.save()
    return root


def test_outside_room_fires_where_the_desktop_fires_it(tmp_path):
    """K6b: the Kivy scene had no Outside Room event."""
    assert _compare(_outside_room_project(tmp_path / "p"), 40) is None


def _point_actions_project(root):
    """Snap to Grid and Destroy at Position work on the author's point (origin, y down). A centred
    20x20 ball placed at (50, 70) snaps on a 40 grid to (40, 80) on the desktop. A centred bomb at
    (200, 100) destroys whatever sits 40 px to its right (a target placed at (240, 100)) and not the
    decoy at (240, 140): measured from the picture's corner, the decoy was the nearer one."""
    p = Project(root, "point_actions", 320, 240)
    p.sprite("spr_ball", "circle", 20, 20, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=10, origin_y=10)
    p.sprite("spr_band", "rect", 16, 48, (40, 40, 220))
    p.data["assets"]["sprites"]["spr_band"].update(origin_x=8, origin_y=40)
    p.obj("obj_snap", "spr_ball", {"create": {"actions": [act("snap_to_grid", grid_size=40)]}})
    p.obj("obj_bomb", "spr_ball", {"create": {"actions": [
        act("destroy_at_position", x=40, y=0, radius=6, object="obj_target", relative=True)]}})
    p.obj("obj_target", "spr_band", {})
    p.room("room0", 320, 240, [("obj_target", 240, 100), ("obj_target", 240, 140),
                               ("obj_snap", 50, 70), ("obj_bomb", 200, 100)])
    p.save()
    return root


def test_snap_and_destroy_at_position_use_the_authors_point(tmp_path):
    """K6b: both measured the widget's corner (y up, no origin)."""
    assert _compare(_point_actions_project(tmp_path / "p"), 4) is None


def _raycast_centred_camera_project(root):
    """K7: a 2.5D camera whose sprite has a centred origin walks right (hspeed 2) into a 20-px step
    it cannot climb (max_step 12); the climbing hook undoes the move that would put the picture's
    centre on the step. The extension works on the picture (desktop: room._sprite_top_left; Kivy:
    the widget corner), so both stop it at the same author x."""
    p = Project(root, "raycast_origin", 320, 96)
    p.sprite("spr_cam", "circle", 16, 16, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_cam"].update(origin_x=8, origin_y=8)
    p.sprite("spr_step", "rect", 32, 32, (90, 90, 90))
    p.obj("obj_cam", "spr_cam", {"create": {"actions": [
        act("enable_raycast_view", camera_object="", fov="66", cell_size="32", render_distance="8",
            wall_color="#993333", floor_color="#464632", ceiling_color="#87CEEB", max_step="12"),
        act("set_hspeed", speed=2)]}})
    p.obj("obj_step", "spr_step", {"create": {"actions": [act("set_floor_height", height="20")]}})
    p.room("room0", 320, 96, [("obj_step", 160, 32), ("obj_cam", 56, 48)])
    p.save()
    return root


def test_raycast_climbing_stops_a_centred_camera_where_the_desktop_does(tmp_path):
    """K7: the raycast Kivy port (positions in picture space) agrees with the desktop for a camera
    with an origin -- the 14 conversion sites need no change since K3 made the widget x the
    picture's left edge."""
    assert _compare(_raycast_centred_camera_project(tmp_path / "p"), 60) is None


def _scaled_instances_project(root):
    """K8: room entries with Scale X / Y. Since docs/FOLLOWUPS_2026-12-26_PLAN.md A1-A4 every target
    draws and collides a scaled instance about its origin (GameMaker's rule). A centred 20x20 ball
    drawn 3 x 1.5 times as big moves right and stops at a non-solid post when its SCALED box reaches
    it; a band drawn at half size stands still."""
    p = Project(root, "scaled", 320, 160)
    p.sprite("spr_ball", "circle", 20, 20, (220, 40, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=10, origin_y=10)
    p.sprite("spr_band", "rect", 16, 48, (40, 40, 220))
    p.data["assets"]["sprites"]["spr_band"].update(origin_x=8, origin_y=40)
    p.sprite("spr_post", "rect", 8, 64, (200, 200, 200))
    p.obj("obj_ball", "spr_ball", {
        "create": {"actions": [act("set_hspeed", speed=2)]},
        "collision_with_obj_post": {"actions": [act("set_hspeed", speed=0)]}})
    p.obj("obj_band", "spr_band", {})
    p.obj("obj_post", "spr_post", {})
    p.room("room0", 320, 160, [("obj_ball", 40, 60), ("obj_band", 200, 120), ("obj_post", 120, 40)])
    entries = p.data["assets"]["rooms"]["room0"]["instances"]
    entries[0].update(scale_x=3.0, scale_y=1.5)
    entries[1].update(scale_x=0.5, scale_y=0.5)
    p.save()
    return root


def test_scaled_instances_draw_and_collide_as_on_the_desktop(tmp_path):
    """K8: Kivy ignored the room entry's scale altogether."""
    assert _compare(_scaled_instances_project(tmp_path / "p"), 50) is None


def _parent_project(root):
    """Parents, the three ways they matter (found 2026-12-27: the Kivy export ignored parents).

    * obj_walker moves right and turns back on "collision with obj_wall"; the thing in its way is
      obj_marker, an invisible CHILD of obj_wall (plateforme_3's obj_marqueur / obj_brique).
    * obj_runner moves left with the same event, but also has "collision with obj_post", a
      do-nothing event for the obj_wall child in ITS way: only the most specific event runs, so it
      passes straight through.
    * obj_kid has no events of its own; its parent obj_patrol's Create event moves it down.
    """
    p = Project(root, "parents", 320, 240)
    p.sprite("spr_box", "rect", 16, 16, (220, 40, 40))
    p.sprite("spr_dot", "rect", 8, 8, (240, 240, 240))
    turn = {"actions": [act("reverse_horizontal")], "target_object": "obj_wall"}
    p.obj("obj_wall", "spr_dot", visible=False)
    p.obj("obj_marker", "spr_dot", visible=False)
    p.data["assets"]["objects"]["obj_marker"]["parent"] = "obj_wall"
    p.obj("obj_post", "spr_dot", visible=False)
    p.data["assets"]["objects"]["obj_post"]["parent"] = "obj_wall"
    p.obj("obj_walker", "spr_box", {"create": {"actions": [act("set_hspeed", speed=4)]},
                                    "collision_with_obj_wall": turn})
    p.obj("obj_runner", "spr_box", {"create": {"actions": [act("set_hspeed", speed=-4)]},
                                    "collision_with_obj_wall": turn,
                                    "collision_with_obj_post": {"actions": [act("comment", text="pass")],
                                                                "target_object": "obj_post"}})
    p.obj("obj_patrol", "spr_box", {"create": {"actions": [act("set_vspeed", speed=2)]}})
    p.obj("obj_kid", "spr_box")
    p.data["assets"]["objects"]["obj_kid"]["parent"] = "obj_patrol"
    p.room("room0", 320, 240, [("obj_walker", 40, 40), ("obj_marker", 80, 44),
                               ("obj_runner", 240, 120), ("obj_post", 196, 124),
                               ("obj_kid", 160, 20)])
    p.save()
    return root


def test_parents_collide_and_inherit_as_on_the_desktop(tmp_path):
    """A collision event aimed at a parent fires for its children, the most specific event wins,
    and a child inherits its parent's events. The export used to dispatch by the other object's own
    name only and generate each object from its own events only."""
    assert _compare(_parent_project(tmp_path / "p"), 30) is None


def _script_world_project(root):
    """The author's Python on Kivy, the way treasure's adapt_direction script uses it (found
    2026-12-28, treasure's monsters):

    * obj_lifter moves UP by start_moving_direction, and its Step code turns right when
      `self.hspeed == 0` and a solid is 4 px above -- `game.check_collision_at_position`, in the
      author's coordinates; "any" means solid objects only, so the non-solid obj_ghost on the way
      does not count. Kivy left hspeed at 1e-16 (cos 90 deg), and asked the collision
      question at a mirrored height (the author's y passed as Kivy's y-up).
    * obj_jumper jumps off-screen in its Create event: Kivy drew it at its room spot until the
      first step.
    * obj_centred (origin in the middle) is placed at x 210 by its Create code and stops at 214
      by its Step code: Kivy's script view of `self.x` was the picture's left edge, not the
      origin, for reading and for writing.
    """
    p = Project(root, "script_world", 320, 240)
    p.sprite("spr_box", "rect", 16, 16, (220, 40, 40))
    p.sprite("spr_ball", "circle", 16, 16, (40, 200, 40))
    p.data["assets"]["sprites"]["spr_ball"].update(origin_x=8, origin_y=8)
    p.obj("obj_wall", "spr_box", solid=True)
    p.obj("obj_ghost", "spr_ball")
    p.obj("obj_lifter", "spr_box", {
        "create": {"actions": [act("start_moving_direction", directions=["up"], speed=2)]},
        "step": {"actions": [act("execute_code", code=(
            "if self.hspeed == 0 and game.check_collision_at_position(self, self.x, self.y - 4, 'any'):\n"
            "    self.vspeed = 0\n"
            "    self.hspeed = 3"))]}})
    p.obj("obj_jumper", "spr_box", {"create": {"actions": [act("jump_to_position", x=-100, y=0)]}})
    p.obj("obj_centred", "spr_ball", {
        "create": {"actions": [act("execute_code", code="self.x = 210\nself.hspeed = 1")]},
        "step": {"actions": [act("execute_code", code="if self.x >= 214:\n    self.hspeed = 0")]}})
    p.room("room0", 320, 240, [("obj_wall", 100, 40), ("obj_ghost", 108, 70), ("obj_lifter", 100, 100),
                               ("obj_jumper", 40, 200), ("obj_centred", 160, 160)])
    p.save()
    return root


def test_scripts_see_the_world_as_on_the_desktop(tmp_path):
    """Script x/y, the collision question and direction speeds agree with the desktop, and a
    Create event's move is drawn from the first frame."""
    assert _compare(_script_world_project(tmp_path / "p"), 40) is None


def test_treasure_agrees_step_by_step():
    """Random directions at every crossing (the adapt_direction script, which tests
    `hspeed == 0` and asks check_collision_at_position) and a bonus that jumps off-screen in its
    Create event."""
    assert _compare("treasure", 120) is None


def test_first_difference_finds_a_moved_picture():
    desktop = [[["a", 1.0, 2.0, 1.0, 2.0]]]
    assert trace.first_difference(desktop, [[["a", 1.0, 2.0, 1.0, 2.0]]]) is None
    assert trace.first_difference(desktop, [[["a", 1.0, 2.0, 1.0, 3.0]]]) == (
        0, "a", [(1.0, 2.0, 1.0, 2.0)], [(1.0, 2.0, 1.0, 3.0)])
    assert trace.first_difference(desktop, [[["a", 1.0, 2.0]]]) is not None     # drawn on one side only
    assert trace.first_difference(desktop, [[]]) is not None                    # missing on one side


def test_step_zero_views_are_not_compared():
    """Step 0 is before the desktop has placed (or drawn) any view; from step 1 views count."""
    desktop = [[["<view1>", 0.0, 0.0]], [["<view1>", 0.0, 158.0]]]
    assert trace.first_difference(desktop, [[["<view1>", 0.0, 158.0]], [["<view1>", 0.0, 158.0]]]) is None
    assert trace.first_difference(desktop, [[["<view1>", 0.0, 158.0]], [["<view1>", 0.0, 150.0]]]) == (
        1, "<view1>", [(0.0, 158.0)], [(0.0, 150.0)])


def test_sky_strike_1_agrees_step_by_step():
    """Game Start sets the two spawning alarms (it never ran in an export); a plane made by an
    alarm runs its Create event at once and moves on that step; on a step where both alarms ring,
    the first one's new plane draws its random speed before the second alarm draws its x."""
    assert _compare("sky_strike_1", 300) is None


def test_views_2_agrees_step_by_step():
    """Two views following two players (the second view's step-0 position is never drawn)."""
    assert _compare("views_2", 60) is None


def test_maze_1_agrees_step_by_step():
    """Top-left origins, every sprite the grid's size, a moving monster: the regression guard."""
    assert _compare("maze_1", 30) is None


def test_plateforme_3_places_every_instance_where_the_desktop_does():
    """Sprites of three sizes on a 16 px grid (K2: room placement used the grid size, not the sprite's
    height, so every 32x16 piece was drawn 16 px low), then 40 steps of play: the landing difference
    was fixed 2026-12-26 (plan C), and from step 12 a monster walked through the invisible marker that
    turns it, a child of obj_brique, until the export honoured parents (2026-12-27)."""
    assert _compare("plateforme_3", 40) is None


def test_a_centred_origin_is_drawn_where_the_desktop_draws_it(tmp_path):
    """K3: the origin was never read, so the picture was drawn with its top-left corner at x/y."""
    assert _compare(_centred_origin_project(tmp_path / "p"), 3) is None
