"""Background layers (GameMaker's 8 per-room slots) in the HTML5 and Kivy
exports, drawn as the desktop runtime draws them (runtime/room.py
_render_bg_layers): when any layer is visible they replace the room's single
background image; tiled, stretched, offset or scrolling; foreground layers in
front of the instances.

Before (2026-12-05) neither export read the layers: maze_2's and maze_3's start
screens lost their brick background, maze_2's levels showed a different
picture than the game does. The HTML5 exporter also merged only the instances
from rooms/<name>.json, so a room whose layers live only there (maze_4) lost
them even after the engine learned to draw them.

Pixel checks against the desktop frame run in Chromium and under real Kivy
(dev box; they skip elsewhere); the structural checks always run.
"""
import base64
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pygame
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


# ---------------------------------------------------------------- structure

def test_html5_engine_draws_the_layers():
    body = ENGINE[ENGINE.index("    _renderContents(ctx) {"):ENGINE.index("    _bgLayersActive() {")]
    assert "this._drawBgLayers(ctx, false)" in body and "this._drawBgLayers(ctx, true)" in body
    assert "this._advanceBgLayerScroll();" in ENGINE


def test_html5_exporter_merges_the_whole_room_file():
    src = (ROOT / "export" / "HTML5" / "html5_exporter.py").read_text(encoding="utf-8")
    assert "merge_room_file(room_data, external_room_data)" in src


def test_kivy_bakes_only_visible_layers_with_a_known_picture():
    from export.Kivy.kivy_exporter import KivyExporter
    exporter = KivyExporter({"assets": {"backgrounds": {"bricks": {}, "title": {}}}},
                            ROOT, Path(tempfile.mkdtemp()))
    room = {"backgrounds": [
        {"background_image": "bricks", "visible": True, "tile_h": True, "tile_v": True},
        {"background_image": "", "visible": False},
        {"background_image": "missing", "visible": True},
        {"background_image": "title", "visible": True, "foreground": True, "x": 40, "y": "30",
         "hspeed": "1.5", "stretch": False},
        {"background_image": "title", "visible": False},
    ]}
    assert exporter._bg_layers(room) == [
        ("bricks", 0, 0, True, True, False, 0.0, 0.0, False),
        ("title", 40, 30, False, False, False, 1.5, 0.0, True),
    ]
    assert exporter._bg_layers({"backgrounds": [{"background_image": "bricks"}]}) == []


# ---------------------------------------------------------------- pixels

def _layered_copy(tmp, hspeed=0.0, title_in_front=True):
    """maze_3 whose start room has a brick layer, the title as an OFFSET
    FOREGROUND layer and a bomb under the title -- so offset, foreground order
    and tiling all show in one frame."""
    dest = tmp / "maze_3"
    shutil.copytree(ROOT / "examples" / "maze_3", dest)
    layers = [
        {"background_image": "background_tiles", "visible": True, "foreground": False, "tile_h": True,
         "tile_v": True, "stretch": False, "hspeed": hspeed, "vspeed": 0.0, "x": 0, "y": 0},
        {"background_image": "background_start", "visible": True, "foreground": title_in_front, "tile_h": False,
         "tile_v": False, "stretch": False, "hspeed": 0.0, "vspeed": 0.0, "x": 40, "y": 30},
    ]
    bomb = {"object_name": "obj_bomb", "x": 56, "y": 120}   # on the title's "M"
    room_file = dest / "rooms" / "room_start.json"
    room = json.loads(room_file.read_text(encoding="utf-8"))
    room["backgrounds"] = layers
    room["instances"] = room["instances"] + [bomb]
    room_file.write_text(json.dumps(room), encoding="utf-8")
    project_file = dest / "project.json"
    project = json.loads(project_file.read_text(encoding="utf-8"))
    project["assets"]["rooms"]["room_start"]["backgrounds"] = layers
    project["assets"]["rooms"]["room_start"]["instances"] = room["instances"]
    project_file.write_text(json.dumps(project), encoding="utf-8")
    return dest


def _desktop_frame(project_dir, frame=5):
    from runtime.game_runner import GameRunner
    runner = GameRunner(str(project_dir / "project.json"))
    runner.language = "en"
    shots = []

    class _Clock:
        n = 0

        def tick(self, fps=0):
            _Clock.n += 1
            if _Clock.n == frame:
                shots.append(runner.screen.copy())
                runner.running = False
            return 0

        def get_fps(self):
            return 60.0

    real = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        runner.run()
    finally:
        pygame.time.Clock = real
    return shots[0]


def _differing_percent(a, b):
    assert a.get_size() == b.get_size(), (a.get_size(), b.get_size())
    w, h = a.get_size()
    bad = total = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            total += 1
            ca, cb = a.get_at((x, y)), b.get_at((x, y))
            if max(abs(ca[i] - cb[i]) for i in range(3)) > 24:
                bad += 1
    return 100.0 * bad / total


def _html5_frame(project_dir, wait_ms=400):
    sync_api = pytest.importorskip("playwright.sync_api")
    from export.HTML5.html5_exporter import HTML5Exporter
    out = Path(tempfile.mkdtemp(prefix="html5_layers_")) / "o"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(project_dir, out, {"language": "en"})
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        page = browser.new_page()
        page.goto(next(out.glob("*.html")).as_uri())
        page.wait_for_function("window.game && window.game.currentRoom", timeout=20000)
        page.wait_for_timeout(wait_ms)
        url = page.evaluate("() => window.game.canvas.toDataURL('image/png')")
        browser.close()
    return pygame.image.load(io.BytesIO(base64.b64decode(url.split(",", 1)[1])), "frame.png")


def _load(project_dir):
    """project.json with the object and room files merged in (what the IDE
    hands the Kivy exporter; same as test_kivy_parity_batch._load_project)."""
    from utils.project_file_merge import merge_object_file
    data = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
    for name, obj in data["assets"]["objects"].items():
        f = project_dir / "objects" / f"{name}.json"
        if f.exists() and isinstance(obj, dict):
            merge_object_file(obj, json.loads(f.read_text(encoding="utf-8")))
    for name in list(data["assets"]["rooms"]):
        f = project_dir / "rooms" / f"{name}.json"
        if f.exists():
            data["assets"]["rooms"][name] = json.loads(f.read_text(encoding="utf-8"))
    return data


def _kivy_frame(project_dir, frames=3):
    pytest.importorskip("kivy")
    from export.Kivy.kivy_exporter import KivyExporter
    out = Path(tempfile.mkdtemp(prefix="kivy_layers_")) / "export"
    assert KivyExporter(_load(project_dir), project_dir, out).export()
    image = out / "frame.png"
    try:
        subprocess.run([sys.executable, str(ROOT / "tests" / "_real_kivy_scene_image.py"),
                        str(out / "game"), "scenes.room_start", "RoomStart", str(image), str(frames)],
                       capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        pytest.skip("real Kivy worker timed out")
    if not image.exists():
        pytest.skip("real Kivy cannot render here")
    return pygame.image.load(str(image))


@pytest.mark.parametrize("sample", ["maze_2", "maze_3", "maze_4"])
def test_html5_start_screens_match_the_desktop(sample):
    frame = _html5_frame(ROOT / "examples" / sample)
    assert _differing_percent(_desktop_frame(ROOT / "examples" / sample), frame) < 0.5


@pytest.mark.parametrize("sample", ["maze_2", "maze_3", "maze_4"])
def test_kivy_start_screens_match_the_desktop(sample):
    frame = _kivy_frame(ROOT / "examples" / sample)
    assert _differing_percent(_desktop_frame(ROOT / "examples" / sample), frame) < 0.5


def test_offset_foreground_layers_match_the_desktop_on_both_exports(tmp_path):
    project = _layered_copy(tmp_path)
    desktop = _desktop_frame(project)
    # In front vs behind really changes the picture (the title covers the bomb).
    behind = _desktop_frame(_layered_copy(tmp_path / "behind", title_in_front=False))
    assert _differing_percent(desktop, behind) > 0
    assert _differing_percent(desktop, _html5_frame(project)) < 0.5
    assert _differing_percent(desktop, _kivy_frame(project)) < 0.5


def test_a_scrolling_layer_moves_on_both_exports(tmp_path):
    project = _layered_copy(tmp_path, hspeed=2.0)
    first = _html5_frame(project, wait_ms=100)
    later = _html5_frame(project, wait_ms=900)
    assert _differing_percent(first, later) > 5
    assert _differing_percent(_kivy_frame(project, frames=1), _kivy_frame(project, frames=12)) > 5
