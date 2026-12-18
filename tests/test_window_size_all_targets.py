"""One window-size rule on every target: desktop, HTML5, Kivy.

A room is shown at its own size; only a room with views enabled is clamped
(per axis, only downwards) to the project's declared window. Found with
maze_1 (480x480 declared): a 1024x768 room added to it ran in a 480x480
desktop window showing only its top-left corner, and the HTML5 page squashed
any room whose shape differed from the declared window.

The rule lives in runtime/window_size.py; desktop and both exporters use
it (engine.js mirrors it for room changes in the browser).
"""
import base64
import gzip
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from runtime.window_size import window_size_for  # noqa: E402

ENGINE = (REPO_ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(
    encoding="utf-8")


# ---------------------------------------------------------------------------
# The rule
# ---------------------------------------------------------------------------

class TestRule:
    def test_a_room_without_views_keeps_its_size_whatever_is_declared(self):
        declared = {"window_width": 480, "window_height": 480}
        assert window_size_for(1024, 768, False, declared) == (1024, 768)
        assert window_size_for(320, 240, False, declared) == (320, 240)

    def test_a_views_room_is_clamped_per_axis_only_downwards(self):
        declared = {"window_width": 800, "window_height": 600}
        assert window_size_for(2400, 800, True, declared) == (800, 600)
        assert window_size_for(2400, 480, True, declared) == (800, 480)
        assert window_size_for(640, 480, True, declared) == (640, 480)

    @pytest.mark.parametrize("settings", [
        None, {}, {"window_width": 0, "window_height": -5},
        {"window_width": "wide", "window_height": None},
        {"window_width": True, "window_height": True},
        {"window_width": float("nan"), "window_height": float("inf")},
    ])
    def test_unusable_declarations_fall_back_to_the_room(self, settings):
        assert window_size_for(2400, 800, True, settings) == (2400, 800)


# ---------------------------------------------------------------------------
# Projects: maze_1 with a large room added, and views_1
# ---------------------------------------------------------------------------

def _maze_with_large_first_room(tmp_path):
    """maze_1 with a 1024x768 room placed FIRST, so it is the start room."""
    proj = tmp_path / "maze_big"
    shutil.copytree(REPO_ROOT / "examples" / "maze_1", proj)
    data = json.loads((proj / "project.json").read_text(encoding="utf-8"))
    big = {"name": "room_big", "width": 1024, "height": 768,
           "background_color": "#000000", "instances": []}
    data["assets"]["rooms"] = {"room_big": dict(big), **data["assets"]["rooms"]}
    (proj / "rooms" / "room_big.json").write_text(json.dumps(big), encoding="utf-8")
    (proj / "project.json").write_text(json.dumps(data), encoding="utf-8")
    assert data["settings"]["window_width"] == 480   # the case that broke
    return proj


class TestDesktop:
    def test_maze_1_with_a_large_room_runs_at_the_room_size(self, tmp_path):
        pytest.importorskip("pygame")
        from runtime.game_runner import GameRunner
        proj = _maze_with_large_first_room(tmp_path)
        runner = GameRunner(str(proj / "project.json"))
        assert runner.load_project_data_only(str(proj / "project.json"))
        sizes = {name: runner._window_size_for(room)
                 for name, room in runner.rooms.items()}
        assert sizes == {"room_big": (1024, 768),
                         "room0": (480, 480), "room1": (480, 480)}


def _html5_export(proj, tmp_path):
    from export.HTML5.html5_exporter import HTML5Exporter
    out = tmp_path / "html5_out"
    out.mkdir()
    assert HTML5Exporter().export(proj, out)
    return next(out.glob("*.html")).read_text(encoding="utf-8")


class TestHTML5:
    def test_the_page_is_sized_to_the_first_room(self, tmp_path):
        html = _html5_export(_maze_with_large_first_room(tmp_path), tmp_path)
        assert '<canvas id="gameCanvas" width="1024" height="768">' in html
        assert "aspect-ratio: 1024 / 768;" in html

    def test_a_views_room_page_uses_the_declared_window(self, tmp_path):
        from export.HTML5.html5_exporter import HTML5Exporter
        data = json.loads((REPO_ROOT / "examples" / "views_1" / "project.json")
                          .read_text(encoding="utf-8"))
        assert HTML5Exporter._first_room_window_size(data) == (800, 600)

    def test_every_canvas_resize_goes_through_the_rule(self):
        # No direct "canvas = room size" left anywhere in the engine.
        assert "this.canvas.width = this.currentRoom.width" not in ENGINE
        assert ENGINE.count("this._sizeCanvasForRoom(this.currentRoom);") == 2
        body = re.search(r"_windowSizeFor\(room\) \{(.*?)\n    \}\n", ENGINE, re.S)
        assert body, "_windowSizeFor not found"
        assert "if (room.viewsEnabled)" in body.group(1)

    def test_a_room_change_also_resizes_the_page_layout(self):
        body = re.search(r"_sizeCanvasForRoom\(room\) \{(.*?)\n    \}\n", ENGINE, re.S)
        assert body, "_sizeCanvasForRoom not found"
        text = body.group(1)
        assert "this.canvas.style.aspectRatio" in text
        assert "'gameWrapper'" in text and "maxWidth" in text


def _kivy_export(project_data, tmp_path):
    from export.Kivy.kivy_exporter import KivyExporter
    src = tmp_path / "kivy_src"
    src.mkdir()
    out = tmp_path / "kivy_out"
    assert KivyExporter(project_data, src, out).export()
    return out / "game"


class TestKivy:
    def test_maze_1_with_a_large_room_runs_at_the_room_size(self, tmp_path):
        proj = _maze_with_large_first_room(tmp_path)
        data = json.loads((proj / "project.json").read_text(encoding="utf-8"))
        game = _kivy_export(data, tmp_path)
        main = (game / "main.py").read_text(encoding="utf-8")
        assert re.search(r"^GAME_WIDTH = 1024$", main, re.M)
        assert re.search(r"^GAME_HEIGHT = 768$", main, re.M)

    def test_a_views_room_smaller_than_the_window_keeps_its_size(self, tmp_path):
        data = {
            "name": "small_views",
            "settings": {"window_width": 800, "window_height": 600},
            "assets": {"sprites": {}, "sounds": {}, "backgrounds": {},
                       "objects": {},
                       "rooms": {"rm": {
                           "name": "rm", "width": 640, "height": 480,
                           "views_enabled": True,
                           "views": {"view_0": {"visible": True,
                                                "view_w": 640, "view_h": 480}},
                           "instances": []}}},
            "room_order": ["rm"],
        }
        game = _kivy_export(data, tmp_path)
        main = (game / "main.py").read_text(encoding="utf-8")
        assert re.search(r"^GAME_WIDTH = 640$", main, re.M)
        scene = next((game / "scenes").glob("rm*.py")).read_text(encoding="utf-8")
        assert "self.window_width = 640" in scene
        assert "self.window_height = 480" in scene
