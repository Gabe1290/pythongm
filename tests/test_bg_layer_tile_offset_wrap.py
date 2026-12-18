"""
Regression test: a background layer's X/Y offset, tiled, must wrap -- an
offset >= the tile's own width/height must render identically to its
mod-tile-size equivalent (a true, gapless shift), on every target that
draws tiled background layers:

- desktop (``runtime.room.GameRoom._render_bg_layers``)
- the room editor's own preview (``editors.room_editor.room_canvas.
  RoomCanvas._draw_bg_layer``, also used for the Properties panel thumbnail)
- HTML5 export (``export/HTML5/templates/engine.js``)
- Kivy export (``export/Kivy/kivy_exporter.py``)

Before this fix, all four computed the tile loop's starting position as
``offset - tile_size`` WITHOUT first wrapping ``offset`` into
``[0, tile_size)``. For an offset inside that range the result happened to
be correct (a negative pre-roll, giving gapless coverage) -- which is why a
small offset looked like it "did nothing" on a seamlessly repeating tile
texture. For an offset >= tile_size the un-wrapped subtraction left the
starting x/y positive, so the first tile landed *inside* the room instead
of pre-rolled behind its edge, leaving a permanent gap along the left/top
exposing whatever is underneath -- which looked like "the offset only
appears once it's bigger than the tile," when it was actually a rendering
defect, not a real additional shift.

The room editor's own ``_draw_bg_layer`` had a second, worse version of the
same bug: it never pre-rolled backward at all (always starting exactly at
(x, y) and only stepping forward), so it showed a permanent gap for *any*
nonzero offset on a tiled layer -- which is what made the editor preview
and the actual running game visibly disagree (reported by a real user
following examples/maze_3's course lesson on background layers).
"""

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

ROOT = Path(__file__).parent.parent


def _tiled_layer(x, y, img="t"):
    return {
        "background_image": img, "visible": True, "foreground": False,
        "tile_h": True, "tile_v": True, "stretch": False,
        "hspeed": 0.0, "vspeed": 0.0, "x": x, "y": y,
    }


class _FakeSurface:
    """pygame.Surface stand-in with just get_width/get_height."""
    def __init__(self, w, h):
        self._w, self._h = w, h

    def get_width(self):
        return self._w

    def get_height(self):
        return self._h


def test_desktop_render_wraps_large_offset_to_its_mod_equivalent():
    """GameRoom._render_bg_layers: offset >= tile size == offset % tile size."""
    from runtime.room import GameRoom

    def blits_for(offset_x, offset_y):
        room = GameRoom.__new__(GameRoom)
        room.width, room.height = 64, 64
        room.bg_layers = [_tiled_layer(offset_x, offset_y)]
        room.bg_layer_surfaces = {0: _FakeSurface(8, 8)}
        room.bg_layer_scroll = {}
        room._stretched_layer_cache = {}

        calls = []

        class _Screen:
            def blit(self, surface, pos):
                calls.append(pos)

        room._render_bg_layers(_Screen(), foreground=False, view_offset=(0, 0))
        return sorted(calls)

    # 20 is not a multiple of 8 (the tile size): the un-wrapped bug only
    # misbehaves once the offset is >= tile size, so pick one that's both.
    large = blits_for(20, 20)
    wrapped = blits_for(20 % 8, 20 % 8)
    assert large == wrapped
    # And the fixed start must be the pre-rolled, gapless position: for a
    # wrapped offset of 4 on an 8px tile, the first tile starts at -4, not 4.
    assert min(x for x, y in large) == -4


def test_room_canvas_preview_wraps_large_offset_to_its_mod_equivalent():
    """RoomCanvas._draw_bg_layer: same wrap, via QPainter.drawPixmap calls."""
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QPixmap, QPainter

    QApplication.instance() or QApplication([])

    from editors.room_editor.room_canvas import RoomCanvas

    def draws_for(offset_x, offset_y):
        canvas = RoomCanvas()
        canvas.room_width, canvas.room_height = 64, 64
        tile = QPixmap(8, 8)
        canvas.load_background_image = lambda name: tile

        target = QPixmap(64, 64)
        painter = QPainter(target)
        calls = []
        orig_draw = QPainter.drawPixmap

        def spy(self, x, y, *a, **k):
            calls.append((x, y))
            return orig_draw(self, x, y, *a, **k)

        QPainter.drawPixmap = spy
        try:
            canvas._draw_bg_layer(painter, _tiled_layer(offset_x, offset_y))
        finally:
            QPainter.drawPixmap = orig_draw
            painter.end()
        return sorted(calls)

    large = draws_for(20, 20)
    wrapped = draws_for(20 % 8, 20 % 8)
    assert large == wrapped
    assert min(x for x, y in large) == -4
    # The bug this guards: the old code never pre-rolled at all, so x=0 was
    # always the first (and smallest) position for ANY nonzero offset.
    assert min(x for x, y in large) != 0


def test_html5_engine_wraps_large_offset_before_stepping_back():
    src = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    m = re.search(r"_drawBgLayers\(ctx, foreground\) \{.*?\n    \}\n", src, re.S)
    assert m, "engine.js: _drawBgLayers not found"
    body = m.group(0)
    assert "% iw) + iw) % iw" in body
    assert "% ih) + ih) % ih" in body


def test_kivy_exporter_wraps_large_offset_before_stepping_back():
    src = (ROOT / "export" / "Kivy" / "kivy_exporter.py").read_text(encoding="utf-8")
    assert "ox = (int(scroll[0]) + lx) % iw if do_tile_h else lx" in src
    assert "oy = (int(scroll[1]) + ly) % ih if do_tile_v else ly" in src
