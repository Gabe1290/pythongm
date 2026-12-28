"""Game Start, Room Start and Room End run in Android/iOS (Kivy) exports, in the desktop's order.

Found 2026-12-28 (sky_strike_1 never spawned an enemy on Android/iOS): the export generated
`on_game_start` / `on_room_start` / `on_room_end` methods but nothing ever called them, so a game
that set up its score, lives or alarms in Game Start did nothing on a phone. The desktop
(runtime/game_runner.py) runs, on entering a room: Create, then Game Start (at launch and after
Restart Game only), then Room Start; and Room End in the room being left by a room change (not by
Restart Room or Restart Game).

Drives the REAL generated main.py GameApp with the stub Kivy modules of test_kivy_room_actions.
"""
import builtins
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))
from test_kivy_room_actions import (_Widget, _load_main, _stub_kivy_env,  # noqa: F401
                                    _logs_in_tmp)  # noqa: E402
from export.Kivy.kivy_exporter import KivyExporter  # noqa: E402


def _log_code(event):
    return ("import builtins\n"
            "builtins.__dict__.setdefault('pygm_lifecycle_log', []).append("
            f"self.scene.room_name + ':{event}')")


def _project():
    events = {name: {"actions": [{"action": "execute_code", "parameters": {"code": _log_code(name)}}]}
              for name in ("create", "game_start", "room_start", "room_end")}
    room = lambda name: {"name": name, "width": 320, "height": 240, "background_color": "#000000",
                         "instances": [{"object_type": "obj_log", "x": 10, "y": 10}]}
    return {
        "name": "lifecycle_syn", "settings": {},
        "assets": {"sprites": {}, "sounds": {}, "backgrounds": {},
                   "objects": {"obj_log": {"name": "obj_log", "sprite": "", "events": events}},
                   "rooms": {"rm_a": room("rm_a"), "rm_b": room("rm_b")}},
        "room_order": ["rm_a", "rm_b"],
    }


@pytest.fixture(scope="module")
def exported():
    src = Path(tempfile.mkdtemp(prefix="kivy_lifecycle_src_"))
    out = Path(tempfile.mkdtemp(prefix="kivy_lifecycle_export_")) / "export"
    assert KivyExporter(_project(), src, out).export()
    return out / "game"


@pytest.fixture
def log():
    builtins.pygm_lifecycle_log = []
    yield builtins.pygm_lifecycle_log
    del builtins.pygm_lifecycle_log


def _app(main):
    app = main.GameApp()
    app.dpad = None
    app.update_event = None
    return app


def test_launch_runs_create_then_game_start_then_room_start(exported, tmp_path, monkeypatch, log):
    with _stub_kivy_env(exported):
        main = _load_main(exported, tmp_path, monkeypatch)
        monkeypatch.setattr(main, "_load_saved_state", lambda: None)
        _app(main).build()
    assert log == ["rm_a:create", "rm_a:game_start", "rm_a:room_start"]


def test_an_android_resume_runs_room_start_but_not_game_start(exported, tmp_path, monkeypatch, log):
    with _stub_kivy_env(exported):
        main = _load_main(exported, tmp_path, monkeypatch)
        monkeypatch.setattr(main, "_load_saved_state", lambda: {"room": 1, "score": 5})
        _app(main).build()
    assert log == ["rm_b:create", "rm_b:room_start"]


def test_changing_room_runs_room_end_then_the_new_rooms_start(exported, tmp_path, monkeypatch, log):
    with _stub_kivy_env(exported):
        main = _load_main(exported, tmp_path, monkeypatch)
        monkeypatch.setattr(main, "_load_saved_state", lambda: None)
        app = _app(main)
        app.build()
        del log[:]
        app._do_room_switch(1)
    assert log == ["rm_a:room_end", "rm_b:create", "rm_b:room_start"]


def test_restarts_run_no_room_end_and_restart_game_runs_game_start(exported, tmp_path, monkeypatch, log):
    with _stub_kivy_env(exported):
        main = _load_main(exported, tmp_path, monkeypatch)
        monkeypatch.setattr(main, "_load_saved_state", lambda: None)
        app = _app(main)
        app.build()
        app._do_room_switch(1)
        del log[:]
        app._do_room_switch(1, force_rebuild=True)              # Restart Room
        assert log == ["rm_b:create", "rm_b:room_start"]
        del log[:]
        app.restart_game()
        assert log == ["rm_a:create", "rm_a:game_start", "rm_a:room_start"]
        del log[:]
        app._do_room_switch(1)                                  # an ordinary change afterwards
        assert log == ["rm_a:room_end", "rm_b:create", "rm_b:room_start"]

