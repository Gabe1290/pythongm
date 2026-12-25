"""Worker for tests/test_kivy_mouse_rules.py -- run as a SUBPROCESS, never imported by pytest.

Builds a room scene of a generated Kivy export under REAL Kivy on a hidden window, sends it real
touch calls and steps, and records how many times each mouse event ran on two sprited instances
and one spriteless one (counters the events' execute_code actions keep on the instance).

    python _real_kivy_mouse_rules.py <game_dir> <module> <class> <result.json>
"""
import json
import os
import sys
import types

game_dir, module, cls, result_path = sys.argv[1:5]
os.chdir(game_dir)
sys.path.insert(0, game_dir)
os.environ["KIVY_NO_ARGS"] = "1"
if os.environ.get("SDL_VIDEODRIVER") == "dummy":      # pytest's pygame setting; Kivy needs the real one
    del os.environ["SDL_VIDEODRIVER"]
result = {"error": None}
try:
    from kivy.config import Config
    Config.set("graphics", "window_state", "hidden")
    Config.set("graphics", "width", "640")
    Config.set("graphics", "height", "480")
    Config.set("kivy", "log_level", "error")
    from kivy.core.window import Window
    import importlib
    main = importlib.import_module("main")
    scene = getattr(importlib.import_module(module), cls)()
    Window.add_widget(scene)

    walls = [i for i in scene.instances if i.has_sprite and type(i).__name__.lower().endswith("wall")]
    inst = walls[0]
    other = next(i for i in walls if abs(i.x - inst.x) > 64 or abs(i.y - inst.y) > 64)
    ctrl = next(i for i in scene.instances if not i.has_sprite)
    sx = Window.width / float(getattr(scene, "display_width", 0) or scene.width)
    sy = Window.height / float(getattr(scene, "display_height", 0) or scene.height)

    def centre(i):                                    # window position of an instance's centre
        return ((i.x + i.image_width / 2.0) * sx, (i.y + i.image_height / 2.0) * sy)

    def touch(pos, button=None):
        t = types.SimpleNamespace(x=pos[0], y=pos[1], pos=tuple(pos))
        if button:
            t.button = button
        return t

    def click(pos, button=None):
        t = touch(pos, button)
        scene.on_touch_down(t)
        scene.on_touch_up(t)

    def step(n=3):
        for _ in range(n):
            scene.update(1 / 60.0)

    def n(i, *names):
        return [getattr(i, "n_" + k, 0) for k in names]

    ON, OFF = centre(inst), centre(other)

    click(OFF)
    result["click_other"] = n(inst, "p", "g") + n(other, "p") + n(ctrl, "sp", "sg")
    click(ON)
    result["click_inst"] = n(inst, "p", "g") + n(other, "p") + n(ctrl, "sp", "sg")
    click(ON, "right")
    click(OFF, "right")
    result["right_release"] = n(inst, "rr")

    # Hover with no button down (a desktop build): the window's own mouse position.
    Window.mouse_pos = ON
    step()
    result["hover_on"] = n(inst, "e", "l", "hov", "nb", "mv")
    Window.mouse_pos = OFF
    step()
    result["hover_off"] = n(inst, "e", "l", "hov")

    before = n(inst, "held", "gheld")
    scene.on_touch_down(touch(OFF))
    step()
    scene.on_touch_up(touch(OFF))
    result["held_elsewhere"] = [a - b for a, b in zip(n(inst, "held", "gheld"), before)]
    before = n(inst, "held")[0]
    scene.on_touch_down(touch(ON))
    step()
    scene.on_touch_up(touch(ON))
    step()
    result["held_on"] = n(inst, "held")[0] - before

    for b in ("scrolldown", "scrolldown", "scrollup"):   # Kivy: scrolldown = the wheel turned up
        click(OFF, b)
    result["wheel"] = n(inst, "wu", "wd")

    scene._mouse_st()["last_press"].clear()
    base = n(inst, "dc")[0]
    counts = []
    for _ in range(4):
        click(ON)
        counts.append(n(inst, "dc")[0] - base)
    result["double"] = counts
    scene._mouse_st()["last_press"].clear()

    before = n(inst, "ds", "dr", "de")
    scene.on_touch_down(touch(ON))
    for k in range(1, 4):
        scene.on_touch_move(touch((ON[0] + (OFF[0] - ON[0]) * k / 3.0, ON[1] + (OFF[1] - ON[1]) * k / 3.0)))
    scene.on_touch_up(touch(OFF))
    result["drag"] = [a - b for a, b in zip(n(inst, "ds", "dr", "de"), before)]
    scene._mouse_st()["last_press"].clear()

    # A popup takes the release: the window-level binding still lets go of the button and drops
    # the drag (no Drag End), as the desktop's dialogs forget the buttons.
    before = n(inst, "held", "ds", "de")
    t = touch(ON)
    scene.on_touch_down(t)
    scene.on_touch_move(touch((ON[0] + 20, ON[1])))
    main._popup_open = True
    Window.dispatch("on_touch_up", t)
    main._popup_open = False
    held_now = n(inst, "held")[0]
    step()
    result["popup"] = [a - b for a, b in zip(n(inst, "held", "ds", "de"), before)] + [
        n(inst, "held")[0] - held_now, sorted(scene._mouse_st()["held"])]
except Exception:
    import traceback
    result["error"] = traceback.format_exc()[-1800:]
json.dump(result, open(result_path, "w", encoding="utf-8"))
