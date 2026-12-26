"""The room preview thumbnail places an instance by its sprite ORIGIN, as the
game and the room editor do (docs/FOLLOWUPS_2026-12-26_PLAN.md A5 leftover).

Before: ``RoomPreviewGenerator._draw_instance`` drew the picture's top-left at
(x, y), and turned/scaled about the picture's centre, so a centred sprite sat
half a sprite right of and below where the game shows it.

Uses a real offscreen QApplication (no pytest-qt needed).
"""

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6


@pytest.fixture(scope="module")
def _qapp():
    from PySide6.QtWidgets import QApplication
    yield QApplication.instance() or QApplication([])


def _project(tmp_path, origin):
    """A 32 x 32 sprite, left half red and right half blue, with `origin`."""
    from PySide6.QtGui import QImage, QColor
    img = QImage(32, 32, QImage.Format_ARGB32)
    for px in range(32):
        for py in range(32):
            img.setPixelColor(px, py, QColor("#ff0000") if px < 16 else QColor("#0000ff"))
    (tmp_path / "sprites").mkdir()
    img.save(str(tmp_path / "sprites" / "spr.png"))
    return {
        "assets": {
            "sprites": {"spr": {"name": "spr", "file_path": "sprites/spr.png",
                                "width": 32, "height": 32,
                                "origin_x": origin[0], "origin_y": origin[1]}},
            "objects": {"obj": {"name": "obj", "sprite": "spr"}},
        }
    }


def _render(tmp_path, origin, **inst):
    from utils.room_preview_generator import RoomPreviewGenerator
    gen = RoomPreviewGenerator(str(tmp_path), _project(tmp_path, origin))
    room = {"width": 200, "height": 150, "background_color": "#ffffff",
            "instances": [dict({"object_name": "obj", "x": 100, "y": 100}, **inst)]}
    # 200 x 150 into 200 x 150: scale 1, so pixels are room coordinates.
    return gen.generate_preview(room, 200, 150).toImage()


def _colour(img, x, y):
    c = img.pixelColor(x, y)
    if c.red() > 200 and c.blue() < 60 and c.green() < 60:
        return "red"
    if c.blue() > 200 and c.red() < 60 and c.green() < 60:
        return "blue"
    return "other"


def test_centred_sprite_is_drawn_about_its_origin(_qapp, tmp_path):
    img = _render(tmp_path, (16, 16))
    # Picture spans x/y 84..115: red 84..99, blue 100..115.
    assert _colour(img, 88, 88) == "red"
    assert _colour(img, 110, 110) == "blue"
    assert _colour(img, 120, 105) == "other"
    assert _colour(img, 105, 80) == "other"


def test_top_left_origin_is_unchanged(_qapp, tmp_path):
    img = _render(tmp_path, (0, 0))
    assert _colour(img, 104, 104) == "red"
    assert _colour(img, 125, 125) == "blue"
    assert _colour(img, 96, 104) == "other"


def test_scale_grows_about_the_origin(_qapp, tmp_path):
    img = _render(tmp_path, (16, 16), scale_x=2.0, scale_y=2.0)
    # Picture spans 68..131: red 68..99, blue 100..131.
    assert _colour(img, 72, 72) == "red"
    assert _colour(img, 126, 126) == "blue"
    assert _colour(img, 136, 100) == "other"


def test_negative_scale_mirrors_about_the_origin(_qapp, tmp_path):
    img = _render(tmp_path, (16, 16), scale_x=-1.0)
    # Same 84..115 span, colours swapped: blue on the left, red on the right.
    assert _colour(img, 88, 100) == "blue"
    assert _colour(img, 110, 100) == "red"
