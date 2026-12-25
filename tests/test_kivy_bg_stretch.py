"""Kivy export: a room background with bg_stretch false is drawn at its own size, top-left.

The desktop (runtime/room.py) stretches an untiled room background to the room only when
``bg_stretch`` is true (the default), otherwise it draws the picture at its own size from the room's
top-left corner; HTML5 does the same since 2026-12-22. The Kivy export always stretched it. Checked
on the generated code (everywhere) and on a real frame under real Kivy (skips where Kivy or a GL
context is missing).
"""
import json
import sys
import tempfile
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from test_kivy_real_game import GAME_WORKER, _run  # noqa: E402

ROOM_W, ROOM_H, PIC = 320, 240, 64
STRETCHED = "Rectangle(texture=bg_img.texture, pos=(0, 0), size=(self.room_width, self.room_height))"


def _export(stretch):
    from export.Kivy.kivy_exporter import KivyExporter
    tmp = Path(tempfile.mkdtemp(prefix="kivy_bgstretch_"))
    root = tmp / "proj"
    (root / "backgrounds").mkdir(parents=True)
    Image.new("RGBA", (PIC, PIC), (220, 20, 20, 255)).save(root / "backgrounds" / "bg_red.png")
    room = {"width": ROOM_W, "height": ROOM_H, "background_color": "#0000ff",
            "background_image": "bg_red", "instances": []}
    if stretch is not None:
        room["bg_stretch"] = stretch
    data = {"name": "bgstretch", "assets": {
        "backgrounds": {"bg_red": {"name": "bg_red", "file_path": "backgrounds/bg_red.png"}},
        "sprites": {}, "objects": {}, "rooms": {"room0": room}}}
    out = tmp / "export"
    assert KivyExporter(data, root, out).export()
    return out / "game"


def _bg_code(game):
    return (game / "scenes" / "room0.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("stretch", [None, True])
def test_by_default_and_when_asked_the_background_fills_the_room(stretch):
    code = _bg_code(_export(stretch))
    assert STRETCHED in code
    assert "own size, top-left" not in code


def test_bg_stretch_false_keeps_the_pictures_own_size_at_the_top_left():
    code = _bg_code(_export(False))
    assert "pos=(0, self.room_height - tex.height), size=(tex.width, tex.height)" in code
    assert STRETCHED not in code


def _frame(stretch):
    pytest.importorskip("kivy")
    game = _export(stretch)
    text = _bg_code(game)
    cls = next(line.split("class ")[1].split("(")[0] for line in text.splitlines()
               if line.startswith("class ") and "(Widget)" in line)
    points = {"top_left": [10, 10], "far": [ROOM_W - 20, ROOM_H - 20], "below_pic": [10, PIC + 20]}
    data = _run(GAME_WORKER, game, {"module": "scenes.room0", "class": cls, "frames": 2,
                                    "width": ROOM_W, "height": ROOM_H, "points": points})
    assert data["error"] is None, data["error"]
    return data["points"]


def _red(px):
    return px[0] > 180 and px[1] < 60 and px[2] < 60


def test_real_kivy_draws_it_where_the_desktop_does():
    stretched = _frame(True)
    assert _red(stretched["top_left"]) and _red(stretched["far"]) and _red(stretched["below_pic"])
    own = _frame(False)
    assert _red(own["top_left"])                                  # the picture, at the top-left
    assert not _red(own["far"]) and not _red(own["below_pic"])    # the room colour around it
