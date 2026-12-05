"""Worker for tests/test_background_layers_exports.py -- run as a SUBPROCESS.

Builds one room scene of a generated Kivy game under REAL Kivy on a hidden
window, runs a few updates and saves the scene as a PNG (top-down rows, like
any image file).

    python _real_kivy_scene_image.py <game_dir> <module> <class> <out.png> <frames>
"""
import importlib
import os
import sys

game, module, cls, out, frames = sys.argv[1:6]
os.chdir(game)
sys.path.insert(0, game)
os.environ["KIVY_NO_ARGS"] = "1"
if os.environ.get("SDL_VIDEODRIVER") == "dummy":
    del os.environ["SDL_VIDEODRIVER"]
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from kivy.config import Config  # noqa: E402
Config.set("graphics", "window_state", "hidden")
Config.set("kivy", "log_level", "error")
from kivy.core.window import Window  # noqa: E402
from kivy.base import EventLoop  # noqa: E402

importlib.import_module("main")
scene = getattr(importlib.import_module(module), cls)()
Window.size = (scene.display_width, scene.display_height)
Window.add_widget(scene)
for _ in range(int(frames)):
    scene.update(1.0 / 60.0)
    EventLoop.idle()
scene.export_as_image().save(out)
sys.stdout.flush()
os._exit(0)
