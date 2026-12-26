#!/usr/bin/env python3
"""Room editor: hovering the mouse over a placed instance shows the object's
name as a tooltip (RoomCanvas.hover_tooltip_at / RoomCanvas.event). When
several instances are stacked at that spot, every name is listed, topmost
first. No tooltip over empty space or during a drag / paint / erase /
rubber-band gesture.

Real offscreen QApplication (no pytest-qt), matching this repo's
established convention for room_canvas tests.
"""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6

from PySide6.QtWidgets import QApplication, QToolTip
from PySide6.QtCore import QPoint, QRect
from PySide6.QtGui import QHelpEvent

from editors.room_editor.room_canvas import RoomCanvas
from editors.room_editor.object_instance import ObjectInstance


def _app():
    return QApplication.instance() or QApplication([])


def _inst(name, x, y, w=32, h=32):
    inst = ObjectInstance(name, x, y)
    inst._sprite_width = w
    inst._sprite_height = h
    inst._origin_x = 0
    inst._origin_y = 0
    return inst


def _canvas(*instances):
    _app()
    canvas = RoomCanvas()
    canvas.resize(640, 480)
    canvas.instances = list(instances)
    return canvas


def test_hovering_an_instance_names_its_object():
    canvas = _canvas(_inst("obj_wall", 64, 32))
    text, rect = canvas.hover_tooltip_at(QPoint(70, 40))
    assert text == "obj_wall"
    assert rect == QRect(64, 32, 32, 32)


def test_empty_space_has_no_tooltip():
    canvas = _canvas(_inst("obj_wall", 64, 32))
    assert canvas.hover_tooltip_at(QPoint(10, 10)) is None


def test_a_stack_lists_every_name_topmost_first():
    # Later in the list = drawn on top.
    canvas = _canvas(_inst("obj_floor", 0, 0), _inst("obj_low", 0, 0),
                     _inst("obj_player", 0, 0, 16, 16))
    text, rect = canvas.hover_tooltip_at(QPoint(4, 4))
    assert text.split("\n") == ["obj_player", "obj_low", "obj_floor"]
    assert rect == QRect(0, 0, 16, 16)      # the topmost one's footprint
    # Outside the small top instance only the two big ones remain.
    text, _ = canvas.hover_tooltip_at(QPoint(24, 24))
    assert text.split("\n") == ["obj_low", "obj_floor"]


def test_scaled_and_offset_origin_footprints_are_respected():
    inst = _inst("obj_big", 100, 100)
    inst._origin_x = 16
    inst._origin_y = 16
    inst.scale_x = 2.0
    canvas = _canvas(inst)
    # Scaled about the origin (100, 100), as the game draws it: x 68..132
    # (docs/FOLLOWUPS_2026-12-26_PLAN.md A5; it used to grow right, to 148).
    assert canvas.hover_tooltip_at(QPoint(75, 90))[0] == "obj_big"    # left part, from the scale
    assert canvas.hover_tooltip_at(QPoint(140, 90)) is None           # right of the footprint
    assert canvas.hover_tooltip_at(QPoint(110, 120)) is None          # below the footprint


def test_no_tooltip_during_a_gesture():
    for flag in ("dragging", "painting_mode", "erasing_mode", "rubber_band_selecting",
                 "tile_painting_mode", "tile_erasing_mode"):
        canvas = _canvas(_inst("obj_wall", 0, 0))
        setattr(canvas, flag, True)
        assert canvas.hover_tooltip_at(QPoint(5, 5)) is None, flag


def test_the_real_tooltip_event_shows_the_name(monkeypatch):
    canvas = _canvas(_inst("obj_goal", 32, 32))
    shown = []
    monkeypatch.setattr(QToolTip, "showText",
                        lambda *args: shown.append(args))
    monkeypatch.setattr(QToolTip, "hideText", lambda: shown.append("hidden"))
    from PySide6.QtCore import QEvent
    ev = QHelpEvent(QEvent.ToolTip, QPoint(40, 40), canvas.mapToGlobal(QPoint(40, 40)))
    assert canvas.event(ev) is True
    assert shown and shown[0][1] == "obj_goal"
    assert shown[0][2] is canvas
    assert shown[0][3] == QRect(32, 32, 32, 32)

    shown.clear()
    ev = QHelpEvent(QEvent.ToolTip, QPoint(300, 300), canvas.mapToGlobal(QPoint(300, 300)))
    assert canvas.event(ev) is True
    assert shown == ["hidden"]
