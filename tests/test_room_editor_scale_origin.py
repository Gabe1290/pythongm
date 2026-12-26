#!/usr/bin/env python3
"""The room editor draws and hit-tests a scaled instance about its origin, as
the game does (docs/FOLLOWUPS_2026-12-26_PLAN.md A5).

Before, it scaled about the picture's top-left corner, so a scaled instance
with a centred origin was drawn (and selectable) down and to the right of
where it appears and collides in the game. Real offscreen QApplication, no
pytest-qt.
"""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6

from PySide6.QtCore import QRect
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication

from editors.room_editor.object_instance import ObjectInstance
from editors.room_editor.room_canvas import RoomCanvas

RED, BLUE = QColor(255, 0, 0), QColor(0, 0, 255)


def _canvas(origin=(16, 16)):
    QApplication.instance() or QApplication([])
    canvas = RoomCanvas()
    img = QImage(32, 32, QImage.Format_ARGB32)
    img.fill(BLUE)
    p = QPainter(img)
    p.fillRect(0, 0, 16, 32, RED)          # left half red, right half blue
    p.end()
    pix = QPixmap.fromImage(img)
    canvas.load_object_sprite = lambda name: pix
    canvas.get_sprite_origin = lambda name: origin
    return canvas


def _paint(canvas, inst):
    out = QImage(400, 400, QImage.Format_ARGB32)
    out.fill(QColor(0, 0, 0, 0))
    p = QPainter(out)
    canvas.draw_instance(p, inst)
    p.end()
    return out


def _inst(sx, sy=None):
    inst = ObjectInstance("obj_test", 200, 200)
    inst.scale_x, inst.scale_y = sx, sx if sy is None else sy
    return inst


def _painted_columns(out, row):
    return [x for x in range(out.width()) if out.pixelColor(x, row).alpha() > 0]


def test_a_scaled_instance_is_drawn_about_its_origin():
    canvas = _canvas()
    out = _paint(canvas, _inst(2.0))
    cols = _painted_columns(out, 200)
    assert (cols[0], cols[-1]) == (168, 231)        # 200 - 16*2 .. 200 + 16*2 - 1
    rows = [y for y in range(400) if out.pixelColor(200, y).alpha() > 0]
    assert (rows[0], rows[-1]) == (168, 231)


def test_a_mirrored_instance_flips_about_its_origin():
    out = _paint(_canvas(), _inst(-1.0, 1.0))
    cols = _painted_columns(out, 200)
    assert (cols[0], cols[-1]) == (184, 215)        # same place as unscaled
    assert out.pixelColor(186, 200) == BLUE          # the right half now on the left
    assert out.pixelColor(213, 200) == RED


def test_an_unscaled_instance_draws_where_it_always_did():
    out = _paint(_canvas(), _inst(1.0))
    cols = _painted_columns(out, 200)
    assert (cols[0], cols[-1]) == (184, 215)
    assert out.pixelColor(186, 200) == RED


def test_the_footprint_is_the_scaled_picture_about_the_origin():
    canvas = _canvas()
    inst = _inst(2.0)
    _paint(canvas, inst)                             # stamps size and origin
    assert canvas._instance_footprint(inst) == QRect(168, 168, 64, 64)
    inst.scale_x, inst.scale_y = -1.0, 1.0
    assert canvas._instance_footprint(inst) == QRect(184, 184, 32, 32)
    inst.scale_x = 0.5
    assert canvas._instance_footprint(inst) == QRect(192, 184, 16, 32)
