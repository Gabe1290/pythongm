"""Worker for tests/test_kivy_raycast_8_lift.py -- run as a SUBPROCESS, never imported by pytest.

Real Kivy on a hidden window, the REAL generated scenes of the raycast_8 export: the player stands in
the open ground-floor cabin, the ride to the second floor starts exactly as the generated key-2
handler starts it (set the globals, then ``_raycast_go_seamless``), the second-floor scene is
CONSTRUCTED as GameApp._do_room_switch does, and it is updated frame by frame until the cabin
arrives. Records, per frame: lift_z, the view's floor, the floor under the camera, the doors left.

    python _real_kivy_lift.py <game_dir> <result.json> <from_room> <from_class> <to_room> <to_class> <from_z> <to_z>

(Also the ride down: from the second floor to the ground floor.)
"""
import json
import os
import sys
import types

game_dir, result_path, room_a, cls_a, room_b, cls_b = sys.argv[1:7]
z_a, z_b = int(sys.argv[7]), int(sys.argv[8])
os.chdir(game_dir)
sys.path.insert(0, game_dir)
os.environ["KIVY_NO_ARGS"] = "1"
if os.environ.get("SDL_VIDEODRIVER") == "dummy":
    del os.environ["SDL_VIDEODRIVER"]
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
result = {"error": None}
try:
    from kivy.config import Config
    Config.set("graphics", "window_state", "hidden")
    Config.set("graphics", "width", "544")
    Config.set("graphics", "height", "544")
    Config.set("kivy", "log_level", "error")
    from kivy.core.window import Window  # noqa: F401
    import importlib
    main = importlib.import_module("main")

    asked = []
    app = types.SimpleNamespace(_raycast_arrival=None, globals={})
    main._game_app = app
    main.goto_room = lambda name, transition="none": asked.append((name, transition))

    def camera_of(scene):
        return next(i for i in scene.instances if i.object_name == "obj_person")

    def doors(scene):
        dead = {id(i) for i in getattr(scene, "instances_to_destroy", None) or []}
        return sum(1 for i in scene.instances
                   if i.object_name.startswith("obj_lift_door") and id(i) not in dead)

    idle = (("lift_z", z_a), ("lift_target", z_a), ("lift_dir", 1), ("lift_rode", 0))
    for k, v in idle:
        main.set_global(k, v)
    scene0 = getattr(importlib.import_module("scenes." + room_a), cls_a)()
    scene0.room_name = room_a
    for k, v in idle:
        main.set_global(k, v)              # (the scene's game_start may have run)
    cam0 = camera_of(scene0)
    cam0.x = 232.0                                          # in the cabin, Kivy y-up
    cam0.y = scene0.room_height - 236.8 - (cam0.image_height or 16)
    for _ in range(3):
        scene0.update(1.0 / 60.0)
    result["from_doors"] = doors(scene0)
    # What the generated storey-key handler does:
    main.set_global("lift_rode", 1)
    main.set_global("lift_target", z_b)
    scene0._raycast_go_seamless(room_b, "obj_lift_marker")
    result["asked"] = asked

    scene2 = getattr(importlib.import_module("scenes." + room_b), cls_b)()
    scene2.room_name = room_b
    cam2 = camera_of(scene2)
    result["arrival"] = [cam2.x, cam2.y, cam0.x, cam0.y]
    frames = []
    for _ in range(abs(z_b - z_a) + 20):
        scene2.update(1.0 / 60.0)
        frames.append([main.get_global("lift_z"), scene2._raycast_eye_floor,
                       getattr(cam2, "raycast_floor_z", None), doors(scene2)])
    result["frames"] = frames
except Exception:
    import traceback
    result["error"] = traceback.format_exc()[-1800:]
json.dump(result, open(result_path, "w", encoding="utf-8"))
