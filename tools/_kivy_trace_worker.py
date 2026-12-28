"""Kivy half of tools/compare_kivy_desktop.py -- run as a SUBPROCESS (a Kivy window can fail or crash).

Builds the first room scene of a generated Kivy export under real Kivy on a hidden window and records,
after construction and after each of N steps, every live instance as (object, author x, author y): the
position the desktop engine and the author's expressions use (y down from the top), read through the
instance's own _gm_x() / _gm_y() when it has them.

    python _kivy_trace_worker.py <game_dir> <request.json> <result.json>

request: {"module": "scenes.room0", "class": "Room0", "steps": 30, "seed": 0}
result:  {"kivy": version, "trace": [[[object, x, y(, left, top)], ...] per step], "error": traceback or null}

(left, top) is where the picture is drawn, y down; absent for an instance that draws nothing.
In a views room each visible view adds a row ["<viewN>", view_x, view_y] (y down).
"""
import json
import os
import random
import sys

game_dir, request_path, result_path = sys.argv[1:4]
os.chdir(game_dir)
sys.path.insert(0, game_dir)
os.environ["KIVY_NO_ARGS"] = "1"
if os.environ.get("SDL_VIDEODRIVER") == "dummy":      # pytest's pygame setting: Kivy needs a real one
    del os.environ["SDL_VIDEODRIVER"]
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
request = json.load(open(request_path, encoding="utf-8"))
result = {"kivy": None, "error": None, "trace": []}


def author_x(inst):
    f = getattr(inst, "_gm_x", None)
    return float(f()) if callable(f) else float(inst.x)


def author_y(inst):
    f = getattr(inst, "_gm_y", None)
    return float(f()) if callable(f) else float(inst.y)


def picture(inst):
    """[left, top] of the drawn picture, y down; [] when nothing is drawn."""
    rect = getattr(inst, "rect", None)
    if rect is None or not getattr(inst, "visible", True):
        return []
    return [float(rect.pos[0]), float(inst.scene.room_height - rect.pos[1] - rect.size[1]),
            float(rect.size[0]), float(rect.size[1])]


try:
    from kivy.config import Config
    Config.set("graphics", "window_state", "hidden")
    Config.set("kivy", "log_level", "error")
    import kivy
    from kivy.core.window import Window
    result["kivy"] = kivy.__version__
    import importlib
    random.seed(request.get("seed", 0))
    importlib.import_module("main")
    scene = getattr(importlib.import_module(request["module"]), request["class"])()
    # What the app's build() does after building the first room: Game Start, then Room Start.
    fire = getattr(scene, "_fire_instance_event", None)
    if fire is not None:
        fire("game_start")
        fire("room_start")
    Window.add_widget(scene)

    def snapshot():
        rows = [[getattr(i, "object_name", type(i).__name__), author_x(i), author_y(i)] + picture(i)
                for i in scene.instances
                if not getattr(i, "_destroyed", False) and i not in getattr(scene, "instances_to_destroy", ())]
        if getattr(scene, "views_enabled", False):          # each visible view's room position, y down
            for n, view in enumerate(getattr(scene, "views", ())):
                if view.get("visible"):
                    rows.append([f"<view{n}>", float(view["view_x"]),
                                 float(scene.room_height - view["view_y"] - view["view_h"])])
        return rows

    dt = 1.0 / float(getattr(scene, "room_speed", 60) or 60)    # one game step per update
    result["trace"].append(snapshot())
    for _ in range(int(request.get("steps", 30))):
        scene.update(dt)
        result["trace"].append(snapshot())
except Exception:
    import traceback
    result["error"] = traceback.format_exc()[-1800:]

json.dump(result, open(result_path, "w", encoding="utf-8"))
