"""The web lessons (web/lessons/, docs/WEB_LESSONS_PLAN.md) followed step by step in the web editor.

Each test starts from an empty browser, does what the lesson's English pages say -- New project, the
lesson's pictures, the origins, + / opening / Rename, the Sprite and Solid settings, the room's size and
colour, placing instances -- through the page's own buttons, and builds each object's blocks in the block
editor. The saved project must then make the same game as the lesson's reference project
(tools/tutorial_reference_projects.py): the same objects, sprites, settings and events, and the same
actions with the same values. Instance positions are where this test clicked, so only which objects are
in the room is compared. Finally the game must play without an error.

Skipped without Playwright + Chromium (CI has neither); run them on a dev box before changing a lesson.
"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_object_editor import _saved  # noqa: E402
from test_web_room_editor import _drag, _room  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
sys.path.insert(0, str(ROOT))

# Builds blocks from a spec through Blockly's own model, as a student's drags do:
# {type, fields: {NAME: value}, inputs: {NAME: number | spec}, DO: [specs], ELSE: [specs]}
_BUILD = """(events) => {
  const ws = Blockly.getMainWorkspace();
  function make(spec) {
    const b = ws.newBlock(spec.type);
    for (const [k, v] of Object.entries(spec.fields || {})) b.setFieldValue(String(v), k);
    b.initSvg(); b.render();
    for (const [k, v] of Object.entries(spec.inputs || {})) {
      const child = typeof v === 'object' ? make(v) : make({ type: 'math_number', fields: { NUM: v } });
      b.getInput(k).connection.connect(child.outputConnection);
    }
    for (const name of ['DO', 'ELSE']) {
      let previous = null;
      for (const s of spec[name] || []) {
        const child = make(s);
        (previous ? previous.nextConnection : b.getInput(name).connection).connect(child.previousConnection);
        previous = child;
      }
    }
    return b;
  }
  events.forEach((e, i) => make(e).moveBy(20, 20 + 160 * i));
}"""


def ev(type_, *body, **fields):
    return {"type": type_, "fields": fields, "DO": list(body)}


def act(type_, inputs=None, **fields):
    return {"type": type_, "fields": fields, "inputs": inputs or {}}


def _button(page, section, row, label):
    name = page.locator("span.name", has_text=re.compile(rf"^\s*{row}\s*$"))
    row = page.locator(f"#assets section[data-kind={section}] li").filter(has=name).first
    row.click()                                                  # the lessons: click it in the list on the left (opens it)
    if label != "Edit":                                          # then Rename / Delete in the Properties pane (U4, U7)
        page.locator("#properties").get_by_role("button", name=label).click()


def _new(page, section, name):
    page.once("dialog", lambda d: d.accept(name))
    page.click(f"#assets section[data-kind={section}] h2 button")
    page.wait_for_function(f"window.pygmWeb.project.assets().has('{section}', '{name}')")


def _object(page, name, sprite="", solid=False, visible=True, events=(), parent=""):
    """Edit the object: its Sprite / Parent / Visible / Solid settings, then its blocks."""
    _button(page, "objects", name, "Edit")
    page.wait_for_selector("#blocks iframe")
    frame = next(f for f in page.frames if "blockly_workspace" in f.url)
    frame.wait_for_function("window.pyBridge && document.querySelector('.blocklySvg')", timeout=20000)
    page.wait_for_function(f"window.pygmWeb.editor && window.pygmWeb.editor.name === '{name}'")
    if sprite:
        page.select_option("#objectProps select[data-prop=sprite]", sprite)
    if parent:
        page.select_option("#objectProps select[data-prop=parent]", parent)
    boxes = page.locator("#objectProps input[type=checkbox]")
    for i, want in ((0, visible), (1, solid)):
        if boxes.nth(i).is_checked() != want:
            boxes.nth(i).click()
    frame.evaluate(_BUILD, list(events))
    if events:                                                   # the blocks reach the project
        page.wait_for_function(f"Object.keys(window.pygmWeb.project.assets().get('objects', '{name}').events || {{}}).length > 0")
    page.click("#closeEditor")


def _origin_top_left(page, sprite):
    _button(page, "sprites", sprite, "Edit")
    page.select_option(".originPreset", label="Top left")
    page.wait_for_function(f"window.pygmWeb.project.assets().get('sprites', '{sprite}').origin_x === 0")
    page.click("#closeEditor")


def _room_setup(page, old, new, width, height, colour=None):
    page.once("dialog", lambda d: d.accept(new))
    _button(page, "rooms", old, "Rename")
    page.wait_for_function(f"window.pygmWeb.project.assets().has('rooms', '{new}')")
    _room(page, new)
    for label, value in (("Width", width), ("Height", height)):
        box = page.get_by_label(label)
        box.fill(str(value))
        box.dispatch_event("change")
    if colour:
        page.get_by_label("Background Color").fill(colour)
        page.get_by_label("Background Color").dispatch_event("change")


def _place(page, obj, *points):
    page.select_option(".palette", obj)
    for point in points:
        _drag(page, point)


def _play_cleanly(page):
    page.click("#play")
    page.wait_for_selector("#game iframe")
    page.wait_for_timeout(2500)
    errors = page.locator("#console li[data-level=error]").all_inner_texts()
    page.click("#stop")
    assert errors == []


# ------------------------------------------------------------------ comparing with the reference project

_RANGE = re.compile(r"^irandom\(\((-?\d+)\) - \((-?\d+)\)\) \+ \((-?\d+)\)$")


def _value(v):
    """A parameter's value as the game reads it: numbers by value, random(a..b) as irandom(b - a) + a."""
    s = str(v).strip()
    if len(s) >= 2 and s[0] == s[-1] == '"':                    # "Player 1:" and Player 1: draw the same text
        s = s[1:-1]
    m = _RANGE.match(s)
    if m and m.group(2) == m.group(3) == "0":
        return f"irandom({m.group(1)})"
    try:
        return float(s)
    except ValueError:
        return {"true": True, "false": False}.get(s.lower(), s)


# A parameter the blocks save under another name that every engine reads too
# (engine.js: params.vspeed ?? params.speed ?? params.value, and the desktop's the same).
ALIASES = {"speed": ("value", "hspeed", "vspeed")}


def _param(params, key):
    for name in (key,) + ALIASES.get(key, ()):
        if name in params:
            return params[name]
    return None


def _same_actions(got, want, where):
    assert [a["action"] for a in got] == [a["action"] for a in want], where
    for g, w in zip(got, want):
        for key, value in w.get("parameters", {}).items():
            if key == "directions" and w["parameters"].get("direction_expr"):
                continue                                         # the angle wins over the arrows in every engine
            if isinstance(value, list):
                _same_actions(g["parameters"].get(key, []), value, f"{where}/{w['action']}.{key}")
            else:
                assert _value(_param(g["parameters"], key)) == _value(value), \
                    f"{where}/{w['action']}.{key}: {g['parameters']}"


def _flat_alarms(events):
    """events.alarm.alarm_N (as the blocks save it) and events.alarm_N are the same event to every engine."""
    events = dict(events)
    nested = events.pop("alarm", None) if "actions" not in events.get("alarm", {"actions": 1}) else None
    return {**events, **(nested or {})}


def _same_game(saved, reference, origins=True):
    """The saved web project and the reference project make the same game. origins=False for a lesson that,
    like its desktop page, keeps the imported pictures' centred origin (nothing in that game depends on it)."""
    from core.project_manager import ProjectManager
    loaded = []
    for source in (saved, reference):
        manager = ProjectManager()
        assert manager.load_project(source), source
        loaded.append(manager.current_project_data["assets"])
    got, want = loaded
    assert sorted(got["sprites"]) == sorted(want["sprites"])
    for name, sprite in want["sprites"].items() if origins else ():
        assert (got["sprites"][name]["origin_x"], got["sprites"][name]["origin_y"]) == \
            (sprite["origin_x"], sprite["origin_y"]), name
    assert sorted(got["objects"]) == sorted(want["objects"])
    for name, obj in want["objects"].items():
        mine = dict(got["objects"][name], events=_flat_alarms(got["objects"][name]["events"]))
        obj = dict(obj, events=_flat_alarms(obj["events"]))
        for key in ("sprite", "solid", "visible", "parent"):
            assert (mine.get(key) or "") == (obj.get(key) or ""), f"{name}.{key}"
        assert sorted(mine["events"]) == sorted(obj["events"]), name
        for event, body in obj["events"].items():
            if "actions" in body:
                _same_actions(mine["events"][event]["actions"], body["actions"], f"{name}.{event}")
            else:                                                     # keyboard: one entry per key
                assert sorted(mine["events"][event]) == sorted(body), f"{name}.{event}"
                for key, sub in body.items():
                    _same_actions(mine["events"][event][key]["actions"], sub["actions"], f"{name}.{event}.{key}")
    assert list(got["rooms"]) == list(want["rooms"])
    for name, room in want["rooms"].items():
        mine = got["rooms"][name]
        for key in ("width", "height"):
            assert int(mine[key]) == int(room[key]), f"{name}.{key}"
        assert mine["background_color"].lower() == room["background_color"].lower(), name
        assert sorted({i["object_name"] for i in mine["instances"]}) == \
            sorted({i["object_name"] for i in room["instances"]}), name


def _unzip(files, dest):
    for name, data in files.items():
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        (dest / name).write_bytes(data)
    return dest


def _start(page, site, project, lesson):
    page.set_viewport_size({"width": 1500, "height": 1000})
    page.goto(site + "?lang=en")
    page.once("dialog", lambda d: d.accept(project))
    page.click("#newProject")
    page.wait_for_function("window.pygmWeb.project !== null")
    page.click("#lessons")
    page.wait_for_selector("#tutorial .pictures")
    page.select_option("#tutorial .lesson", str(lesson))
    page.click("#tutorial .pictures")
    page.wait_for_function("document.getElementById('status').textContent.includes('Imported')")


# ------------------------------------------------------------------ lesson 2: Catch the Star

KEY_LEFT, KEY_RIGHT = "left", "right"


def test_lesson_2_catch_the_star(site, tmp_path, browser_page):
    page = browser_page
    _start(page, site, "CatchTheStar", 1)
    # Phase 1: a moving player
    _origin_top_left(page, "spr_player")
    _origin_top_left(page, "spr_star")
    _new(page, "objects", "obj_player")
    _room_setup(page, "room0", "room_game", 640, 480)
    page.click("#closeEditor")
    # Phase 2: falling stars
    _new(page, "objects", "obj_star")
    _new(page, "objects", "obj_spawner")
    _object(page, "obj_star", sprite="spr_star", events=[
        ev("event_create", act("move_set_vspeed", {"SPEED": 3})),
        ev("event_other", act("instance_destroy"), EVENT_NAME="outside_room"),      # phase 3
    ])
    _object(page, "obj_spawner", events=[
        ev("event_create", act("set_alarm", {"STEPS": 60}, ALARM_NUM=0)),
        ev("event_alarm",
           act("instance_create", {"X": act("math_random_int", {"FROM": 0, "TO": 600}), "Y": 0}, OBJECT="obj_star"),
           act("set_alarm", {"STEPS": 60}, ALARM_NUM=0), ALARM_NUM=0),
    ])
    # Phase 3: catching and scoring
    _new(page, "objects", "obj_game_controller")
    _object(page, "obj_game_controller", events=[
        ev("event_create", act("score_set", {"VALUE": 0})),
        ev("event_draw", act("draw_score", {"X": 10, "Y": 10})),
    ])
    # obj_player's blocks, all phases (phase 4: keep the player on screen)
    keep = [act("if_condition", CONDITION_TYPE="position_check", POS_CHECK_TYPE="x position", POS_OPERATOR=op,
                POS_VALUE=v) | {"DO": [act("custom_set_variable", VARIABLE="x", VALUE=v)]}
            for op, v in (("<", 0), (">", 608))]
    _object(page, "obj_player", sprite="spr_player", events=[
        ev("event_keyboard_held", act("move_set_hspeed", {"SPEED": -5}), KEY=KEY_LEFT),
        ev("event_keyboard_held", act("move_set_hspeed", {"SPEED": 5}), KEY=KEY_RIGHT),
        ev("event_keyboard_nokey", act("move_stop")),
        ev("event_collision", act("score_add", {"VALUE": 10}), act("instance_destroy_other"), OBJECT="obj_star"),
        ev("event_step", *keep),
    ])
    _room(page, "room_game")
    _place(page, "obj_player", (304, 440))
    _place(page, "obj_spawner", (20, 20))
    _place(page, "obj_game_controller", (60, 20))
    page.get_by_label("Background Color").fill("#101030")
    page.get_by_label("Background Color").dispatch_event("change")
    page.click("#closeEditor")
    _play_cleanly(page)

    from tools.tutorial_reference_projects import build_t02
    saved = _unzip(_saved(page, tmp_path), tmp_path / "saved")
    _same_game(saved, Path(build_t02(tmp_path / "reference")).parent)


# ------------------------------------------------------------------ lesson 3: Pong

def _paddle(up, down):
    return [ev("event_keyboard_held", act("move_set_vspeed", {"SPEED": -8}), KEY=up),
            ev("event_keyboard_held", act("move_set_vspeed", {"SPEED": 8}), KEY=down),
            ev("event_keyboard_nokey", act("move_stop")),
            ev("event_collision", act("move_stop"), OBJECT="obj_wall")]


def _score_to(variable):
    return [act("custom_set_variable", VARIABLE=variable, VALUE=1, SCOPE="global", RELATIVE="TRUE"),
            act("custom_jump_to_start")]


def _room_drag(page, start, end=None):
    """A click or a drag at room coordinates, however large the canvas is drawn. The drag moves in a few long
    jumps, as a quick hand does, so the squares between two pointer events must still be painted."""
    canvas = page.locator(".roomCanvas")
    canvas.scroll_into_view_if_needed()
    xs = [start[0]] + ([end[0]] if end else [])
    # With the lesson panel open the room is wider than its space: scroll it sideways, as a student does
    view = canvas.evaluate("""(c, x) => { const box = c.parentElement; box.scrollLeft = Math.max(0, x - 20);
                                           const r = box.getBoundingClientRect(); return [r.left, r.right]; }""",
                           min(xs))
    box = canvas.bounding_box()
    scale = box["width"] / page.evaluate("document.querySelector('.roomCanvas').width")
    at = lambda p: (box["x"] + p[0] * scale, box["y"] + p[1] * scale)
    assert view[0] <= at((min(xs), 0))[0] and at((max(xs), 0))[0] <= view[1], "the drag would leave the room's space"
    page.mouse.move(*at(start))
    page.mouse.down()
    if end:
        page.mouse.move(*at(end), steps=6)
    page.mouse.up()


def test_lesson_3_pong(site, tmp_path, browser_page):
    page = browser_page
    _start(page, site, "Pong", 2)
    # Phase 1: paddles and ball
    for sprite in ("spr_ball", "spr_paddle", "spr_wall", "spr_goal"):
        _origin_top_left(page, sprite)
    for name in ("obj_wall", "obj_paddle_left", "obj_paddle_right", "obj_ball"):
        _new(page, "objects", name)
    _object(page, "obj_wall", sprite="spr_wall", solid=True)
    _object(page, "obj_paddle_left", sprite="spr_paddle", solid=True, events=_paddle("w", "s"))
    _object(page, "obj_paddle_right", sprite="spr_paddle", solid=True, events=_paddle("up", "down"))
    # Phase 2: goals (their collisions with the ball are added with the ball's blocks below)
    _new(page, "objects", "obj_goal_left")
    _new(page, "objects", "obj_goal_right")
    _object(page, "obj_goal_left", sprite="spr_goal", solid=True, visible=False)
    _object(page, "obj_goal_right", sprite="spr_goal", solid=True, visible=False)
    bounce = [ev("event_collision", act("custom_bounce"), OBJECT=o)
              for o in ("obj_wall", "obj_paddle_left", "obj_paddle_right")]
    _object(page, "obj_ball", sprite="spr_ball", events=[
        ev("event_create", act("move_direction", {"SPEED": 6}, DIR_R="FALSE", DIRECTION_EXPR="45")),
        *bounce,
        ev("event_collision", *_score_to("p2score"), OBJECT="obj_goal_left"),
        ev("event_collision", *_score_to("p1score"), OBJECT="obj_goal_right"),
    ])
    # Phase 3: the score controller
    _new(page, "objects", "obj_score")
    zero = [act("custom_set_variable", VARIABLE=v, VALUE=0, SCOPE="global", RELATIVE="FALSE")
            for v in ("p1score", "p2score")]
    draw = [act("custom_set_draw_color", COLOR="#ffffff")]
    for n, y in ((1, 40), (2, 60)):
        draw += [act("draw_text", {"TEXT": {"type": "text", "fields": {"TEXT": f"Player {n}:"}}, "X": 10, "Y": y}),
                 act("custom_draw_variable", {"X": 100, "Y": y}, VARIABLE=f"global.p{n}score")]
    _object(page, "obj_score", events=[ev("event_create", *zero), ev("event_draw", *draw)])
    # The room: walls dragged along the top and bottom edges, goals down the sides
    _room_setup(page, "room0", "room_pong", 640, 480)
    _place(page, "obj_wall")
    for y in (16, 464):                                          # top and bottom: each edge in two drags
        _room_drag(page, (16, y), (304, y))
        _room_drag(page, (336, y), (624, y))
    _place(page, "obj_goal_left")
    _room_drag(page, (16, 48), (16, 432))
    _place(page, "obj_goal_right")
    _room_drag(page, (624, 48), (624, 432))
    _place(page, "obj_paddle_left")
    _room_drag(page, (56, 240))
    _place(page, "obj_paddle_right")
    _room_drag(page, (584, 240))
    _place(page, "obj_ball")
    _room_drag(page, (320, 240))
    _place(page, "obj_score")
    _room_drag(page, (300, 100))
    counts = page.evaluate("window.pygmWeb.project.assets().get('rooms', 'room_pong').instances"
                           ".reduce((c, i) => (c[i.object_name] = (c[i.object_name] || 0) + 1, c), {})")
    assert counts == {"obj_wall": 40, "obj_goal_left": 13, "obj_goal_right": 13, "obj_paddle_left": 1,
                      "obj_paddle_right": 1, "obj_ball": 1, "obj_score": 1}, counts
    page.click("#closeEditor")
    _play_cleanly(page)

    from tools.tutorial_reference_projects import build_t03
    saved = _unzip(_saved(page, tmp_path), tmp_path / "saved")
    _same_game(saved, Path(build_t03(tmp_path / "reference")).parent)


# ------------------------------------------------------------------ lesson 4: Breakout

def test_lesson_4_breakout(site, tmp_path, browser_page):
    page = browser_page
    _start(page, site, "Breakout", 3)
    # Phase 1: objects, paddle and ball (the pictures keep their centred origin, as on the desktop)
    for name in ("obj_wall_side", "obj_wall_top", "obj_paddle", "obj_ball", "obj_death_zone"):
        _new(page, "objects", name)
    _object(page, "obj_wall_side", sprite="spr_wall", solid=True)
    _object(page, "obj_wall_top", sprite="spr_wall", solid=True)
    _object(page, "obj_death_zone", sprite="spr_death_zone", visible=False)
    _object(page, "obj_paddle", sprite="spr_paddle", solid=True, events=[
        ev("event_keyboard_held", act("move_set_hspeed", {"SPEED": -8}), KEY="left"),
        ev("event_keyboard_held", act("move_set_hspeed", {"SPEED": 8}), KEY="right"),
        ev("event_keyboard_nokey", act("move_stop")),
        ev("event_collision", act("move_stop"), OBJECT="obj_wall_side"),
    ])
    _room_setup(page, "room0", "room_breakout", 640, 480)
    _place(page, "obj_wall_side")
    _room_drag(page, (16, 16), (16, 432))
    _room_drag(page, (624, 16), (624, 432))
    _place(page, "obj_wall_top")
    _room_drag(page, (48, 16), (304, 16))
    _room_drag(page, (336, 16), (592, 16))
    _place(page, "obj_death_zone")
    _room_drag(page, (16, 464), (304, 464))
    _room_drag(page, (336, 464), (624, 464))
    _place(page, "obj_paddle")
    _room_drag(page, (320, 424))
    _place(page, "obj_ball")
    _room_drag(page, (320, 308))
    page.click("#closeEditor")
    # Phase 2: the parent and the red brick
    _new(page, "objects", "obj_brick_parent")
    _object(page, "obj_brick_parent", solid=True)
    colours = ("red", "orange", "yellow", "green")
    for colour in colours:                                       # phase 3 adds the other three the same way
        _new(page, "objects", f"obj_brick_{colour}")
        _object(page, f"obj_brick_{colour}", sprite=f"spr_brick_{colour}", solid=True, parent="obj_brick_parent")
    # obj_ball's blocks, all phases (phase 4: Add to lives -1 above Jump to)
    _object(page, "obj_ball", sprite="spr_ball", events=[
        ev("event_create", act("move_set_hspeed", {"SPEED": 3}), act("move_set_vspeed", {"SPEED": -3})),
        ev("event_collision", act("reverse_horizontal"), OBJECT="obj_wall_side"),
        ev("event_collision", act("reverse_vertical"), OBJECT="obj_wall_top"),
        ev("event_collision", act("reverse_vertical"), OBJECT="obj_paddle"),
        ev("event_collision", act("lives_add", {"VALUE": -1}), act("move_jump_to", {"X": 320, "Y": 100}),
           OBJECT="obj_death_zone"),
        ev("event_collision", act("reverse_vertical"), act("instance_destroy_other"), act("score_add", {"VALUE": 10}),
           OBJECT="obj_brick_parent"),
    ])
    _room(page, "room_breakout")
    page.fill(".gridSize", "16")                                 # bricks are 16 px high
    page.press(".gridSize", "Tab")
    for row, colour in enumerate(colours):
        y = 72 + 16 * row
        _place(page, f"obj_brick_{colour}")
        _room_drag(page, (72, y), (296, y))
        _room_drag(page, (328, y), (552, y))
    page.click("#closeEditor")
    # Phase 4: the game controller
    _new(page, "objects", "obj_game_controller")
    _object(page, "obj_game_controller", events=[
        ev("event_create", act("lives_set", {"VALUE": 3}), act("score_set", {"VALUE": 0})),
        ev("event_draw", act("draw_score", {"X": 10, "Y": 10}), act("draw_lives", {"X": 200, "Y": 10})),
        ev("event_other",
           act("output_message", {"MESSAGE": {"type": "text", "fields": {"TEXT": "Game Over!"}}}),
           act("custom_show_highscore"), act("custom_game_end"), EVENT_NAME="no_more_lives"),
    ])
    _room(page, "room_breakout")
    _place(page, "obj_game_controller")
    _room_drag(page, (600, 240))
    counts = page.evaluate("window.pygmWeb.project.assets().get('rooms', 'room_breakout').instances"
                           ".reduce((c, i) => (c[i.object_name] = (c[i.object_name] || 0) + 1, c), {})")
    assert counts == {"obj_wall_side": 28, "obj_wall_top": 18, "obj_death_zone": 20, "obj_paddle": 1, "obj_ball": 1,
                      "obj_brick_red": 16, "obj_brick_orange": 16, "obj_brick_yellow": 16, "obj_brick_green": 16,
                      "obj_game_controller": 1}, counts
    page.click("#closeEditor")

    # Play: score and lives, then the last life: the message, the high score and Game Over, and the game stops
    dialogs = []
    # The high-score table asks for a name (engine.js show_highscore, 2027-01-01): type one in
    page.on("dialog", lambda d: (dialogs.append(d.message), d.accept("Ada" if d.type == "prompt" else None)))
    page.click("#play")
    page.wait_for_selector("#game iframe")
    game = page.locator("#game iframe").element_handle().content_frame()
    game.wait_for_function("window.game && game.currentRoom && game.lives === 3", timeout=20000)
    game.evaluate("""() => { game.lives = 1; game.score = 40;
        const ball = game.currentRoom.instances.find((i) => i.objectName === 'obj_ball' || i.name === 'obj_ball');
        ball.x = 100; ball.y = 452; }""")
    game.wait_for_function("game.running === false", timeout=10000)
    assert dialogs == ["Game Over!", "Enter your name:", "High Scores\n\n1. Ada - 40  <", "Game Over"], dialogs
    assert page.locator("#console li[data-level=error]").all_inner_texts() == []
    page.click("#stop")

    from tools.tutorial_reference_projects import build_t04
    saved = _unzip(_saved(page, tmp_path), tmp_path / "saved")
    _same_game(saved, Path(build_t04(tmp_path / "reference")).parent, origins=False)
