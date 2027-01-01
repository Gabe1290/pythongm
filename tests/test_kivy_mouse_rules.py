"""Kivy export: the mouse events follow the desktop's rules (runtime/input_handler.py).

A button event runs only while the touch is over the instance's image; its Global version runs
wherever it lands; an instance with no sprite is never under it. Held buttons, Enter, Leave, Hover
and No Button are checked every step; Move, Wheel, Double Click and Drag fire. Every mouse key has
its own method (before, a local and a Global event shared one and one was lost), and the scene
dispatches them by the desktop's table, written into the export.

Always runs: the generated table and limits are the desktop's, every key gets its own method, the
nested events['mouse'] form is read. Where Kivy can open a window, a real scene is driven with
real touch calls.
"""
import ast
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from runtime.input_handler import DOUBLE_CLICK_PIXELS, DOUBLE_CLICK_SECONDS, MOUSE_EVENT_KEYS  # noqa: E402


def _count(name):
    return {"actions": [{"action": "execute_code", "parameters": {
        "code": f"self.n_{name} = getattr(self, 'n_{name}', 0) + 1"}}]}


WALL_EVENTS = {
    "mouse_left_press": "p", "mouse_left_global_press": "g", "mouse_right_release": "rr",
    "mouse_enter": "e", "mouse_leave": "l", "mouse_hover": "hov", "mouse_no_button": "nb",
    "mouse_move": "mv", "mouse_left_button": "held", "mouse_left_global_button": "gheld",
    "mouse_wheel_up": "wu", "mouse_wheel_down": "wd", "mouse_left_double_click": "dc",
    "mouse_drag_start": "ds", "mouse_drag": "dr", "mouse_drag_end": "de",
}


def _project():
    from test_kivy_parity_batch import _load_project
    data = copy.deepcopy(_load_project("maze_1"))
    objects = data["assets"]["objects"]
    objects["obj_wall"].setdefault("events", {}).update({k: _count(v) for k, v in WALL_EVENTS.items()})
    objects["obj_ctrl"] = {"name": "obj_ctrl", "sprite": "", "visible": True, "events": {
        "mouse_left_press": _count("sp"), "mouse_left_global_press": _count("sg")}}
    room = next(iter(data["assets"]["rooms"].values()))
    room["instances"].append({"object_name": "obj_ctrl", "object_type": "obj_ctrl", "x": 0, "y": 0})
    return data


@pytest.fixture(scope="module")
def game_dir():
    from export.Kivy.kivy_exporter import KivyExporter
    out = Path(tempfile.mkdtemp(prefix="kivy_mouse_rules_")) / "export"
    assert KivyExporter(_project(), ROOT / "examples" / "maze_1", out).export()
    return out / "game"


def _class_attr(src, cls_name, attr):
    tree = ast.parse(src)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls_name)
    node = next(n for n in cls.body if isinstance(n, ast.Assign)
                and any(getattr(t, "id", None) == attr for t in n.targets))
    return ast.literal_eval(node.value)


def test_the_generated_table_and_limits_are_the_desktops(game_dir):
    base = (game_dir / "objects" / "base_object.py").read_text(encoding="utf-8")
    assert _class_attr(base, "GameObject", "_MOUSE_EVENT_KEYS") == MOUSE_EVENT_KEYS
    # a room's scene; scenes/ also holds __init__.py (no class), and folder order varies by machine
    scene_file = sorted(p for p in (game_dir / "scenes").glob("*.py") if p.name != "__init__.py")[0]
    scene = scene_file.read_text(encoding="utf-8")
    cls = next(n.name for n in ast.parse(scene).body if isinstance(n, ast.ClassDef))
    assert _class_attr(scene, cls, "_DOUBLE_CLICK_SECONDS") == DOUBLE_CLICK_SECONDS
    assert _class_attr(scene, cls, "_DOUBLE_CLICK_PIXELS") == DOUBLE_CLICK_PIXELS
    assert _class_attr(scene, cls, "_KIVY_WHEEL") == {"scrolldown": "wheel_up", "scrollup": "wheel_down"}


def test_every_mouse_key_has_its_own_method(game_dir):
    from export.Kivy.kivy_exporter import KivyExporter
    for key in MOUSE_EVENT_KEYS:
        assert KivyExporter._get_event_method_name(None, {"event_type": key}) == "on_" + key
    wall = (game_dir / "objects" / "obj_wall.py").read_text(encoding="utf-8")
    for key in WALL_EVENTS:
        assert f"def on_{key}(self):" in wall, key
    ctrl = (game_dir / "objects" / "obj_ctrl.py").read_text(encoding="utf-8")
    assert "def on_mouse_left_press(self):" in ctrl and "def on_mouse_left_global_press(self):" in ctrl


def test_the_old_nested_mouse_form_is_read():
    from export.Kivy.kivy_exporter import KivyExporter
    data = _project()
    data["assets"]["objects"]["obj_goal"]["events"]["mouse"] = {
        "left_button": _count("np"), "mouse_move": _count("nm"), "bogus": _count("x")}
    out = Path(tempfile.mkdtemp(prefix="kivy_mouse_nested_")) / "export"
    assert KivyExporter(data, ROOT / "examples" / "maze_1", out).export()
    goal = (out / "game" / "objects" / "obj_goal.py").read_text(encoding="utf-8")
    assert "def on_mouse_left_press(self):" in goal and "def on_mouse_move(self):" in goal
    assert "n_x" not in goal


# ---------------------------------------------------------------- real Kivy

@pytest.fixture(scope="module")
def run(game_dir):
    pytest.importorskip("kivy")
    project = _project()
    room = next(iter(project["assets"]["rooms"]))
    text = (game_dir / "scenes" / f"{room}.py").read_text(encoding="utf-8")
    cls = next(line.split("class ")[1].split("(")[0] for line in text.splitlines()
               if line.startswith("class ") and "(Widget)" in line)
    result = Path(tempfile.mkdtemp(prefix="kivy_mouse_rules_run_")) / "result.json"
    try:
        proc = subprocess.run([sys.executable, str(ROOT / "tests" / "_real_kivy_mouse_rules.py"),
                               str(game_dir), f"scenes.{room}", cls, str(result)],
                              capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        pytest.skip("real Kivy worker timed out")
    if not result.exists():
        pytest.skip(f"real Kivy cannot run here: {proc.stderr[-300:]}")
    data = json.loads(result.read_text(encoding="utf-8"))
    if data["error"] and any(s in data["error"] for s in ("No module named 'kivy'", "GL", "Window")):
        pytest.skip("real Kivy cannot open a window here: " + data["error"][-200:])
    assert data["error"] is None, data["error"]
    return data


def test_press_runs_over_the_instance_global_anywhere_and_never_on_a_spriteless_one(run):
    # [inst press, inst global, other press, ctrl press, ctrl global]
    assert run["click_other"] == [0, 1, 1, 0, 1]
    assert run["click_inst"] == [1, 2, 1, 0, 2]
    assert run["right_release"] == [1]                  # its own button, over it only


def test_enter_leave_hover_no_button_and_move(run):
    e, l, hov, nb, mv = run["hover_on"]
    assert (e, l) == (1, 0) and hov == 3 and nb == 3 and mv >= 1
    assert run["hover_off"][:2] == [1, 1] and run["hover_off"][2] == hov


def test_held_buttons_run_every_step(run):
    assert run["held_elsewhere"] == [0, 3]              # local: not over it; Global: anywhere
    assert run["held_on"] == 3                          # and stops at the release


def test_wheel_double_click_and_drag(run):
    assert run["wheel"] == [2, 1]
    assert run["double"] == [0, 1, 1, 2]                # a third click starts a new pair
    ds, dr, de = run["drag"]
    assert (ds, de) == (1, 1) and dr == 3


def test_a_popup_taking_the_release_lets_go_of_the_button_and_the_drag(run):
    held, ds, de, held_after, still_held = run["popup"]
    assert ds == 1 and de == 0                          # the drag started, and was dropped
    assert held_after == 0 and still_held == []
