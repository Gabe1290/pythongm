"""Worker for tests/test_room_end_notice_exports.py -- run as a SUBPROCESS.

Builds a generated Kivy game's GameApp under REAL Kivy on a hidden window,
puts it in the last room, asks for the next room as the generated code does,
and reports what happened: the room, the "transition pending" flag, the
notice text and size, whether a modal popup opened, and whether a later room
change still goes through.

    python _real_kivy_room_notice.py <game_dir> <result.json>
"""
import json
import os
import sys

game_dir, result_path = sys.argv[1:3]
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
    Config.set("kivy", "log_level", "error")
    from kivy.core.window import Window
    from kivy.base import EventLoop
    import main

    app = main.GameApp()
    root = app.build()
    Window.add_widget(root)
    main._game_app = app
    last = len(main.ROOM_ORDER) - 1
    app._switch_to_room(last)
    for _ in range(5):
        EventLoop.idle()
    result["room_before"] = main.ROOM_ORDER[app.current_room_index]

    main.goto_next_room("controller_main")        # what the generated N key runs
    for _ in range(3):
        EventLoop.idle()
    overlay = getattr(app, "_notice_overlay", None)
    result["room_after"] = main.ROOM_ORDER[app.current_room_index]
    result["pending"] = main._room_transition_pending
    result["popup_open"] = bool(getattr(main, "_popup_open", False))
    result["notice_text"] = overlay._label.text if overlay else None
    result["notice_height"] = float(overlay.height) if overlay else 0.0
    result["notice_on_top"] = bool(overlay and root.children and root.children[0] is overlay)

    switched = []
    app._switch_to_room = lambda index, *a, **k: switched.append(index)
    main.goto_previous_room("controller_main")    # must not be blocked now
    result["previous_went_to"] = switched

    app._hide_runtime_notice()
    result["text_after_hide"] = overlay._label.text if overlay else None
except Exception:
    import traceback
    result["error"] = traceback.format_exc()

with open(result_path, "w", encoding="utf-8") as f:
    json.dump(result, f)
os._exit(0)
