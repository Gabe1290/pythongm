"""SpriteCanvas options added for the background editor (BACKGROUND_EDITOR_PLAN U1).

- ``enforce_square`` (default True): the sprite canvas caps its width to its
  height; a background canvas (False) may be any shape.
- ``set_tile_grid_overlay``: an opt-in tileset grid drawn over the image, with
  the same cell layout as the Room Editor's Tile Palette.

Both are off/unchanged by default, so the sprite editor behaves as before.
"""

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6


@pytest.fixture(scope="module")
def _qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app


def _send_resize(canvas, w, h):
    from PySide6.QtCore import QSize
    from PySide6.QtGui import QResizeEvent
    # Called directly: an unshown widget's sent resize event does not
    # reach the Python override.
    canvas.resizeEvent(QResizeEvent(QSize(w, h), canvas.size()))


def _canvas(**kw):
    from editors.sprite_editor.sprite_canvas import SpriteCanvas
    return SpriteCanvas(**kw)


class TestEnforceSquare:
    def test_default_caps_width_to_height(self, _qapp):
        canvas = _canvas()
        _send_resize(canvas, 800, 400)
        assert canvas.maximumWidth() == 400

    def test_background_canvas_is_not_capped(self, _qapp):
        canvas = _canvas(enforce_square=False)
        before = canvas.maximumWidth()
        _send_resize(canvas, 800, 400)
        assert canvas.maximumWidth() == before
        assert canvas.maximumWidth() > 800


class TestTileGridOverlay:
    def test_off_by_default(self, _qapp):
        canvas = _canvas()
        assert canvas.get_tile_grid_overlay() is None
        assert canvas.tile_grid_cells() == []

    def test_cells_follow_tile_palette_layout(self, _qapp):
        from PySide6.QtGui import QImage
        canvas = _canvas(enforce_square=False)
        canvas.set_image(QImage(40, 20, QImage.Format_ARGB32))
        # 8x8 tiles, 2px gaps, starting at (1, 2).
        canvas.set_tile_grid_overlay(8, 8, h_sep=2, v_sep=2,
                                     h_offset=1, v_offset=2)
        cells = [(r.x(), r.y(), r.width(), r.height())
                 for r in canvas.tile_grid_cells()]
        xs = sorted({c[0] for c in cells})
        ys = sorted({c[1] for c in cells})
        assert xs == [1, 11, 21, 31]
        assert ys == [2, 12]
        assert len(cells) == len(xs) * len(ys)
        assert all(c[2:] == (8, 8) for c in cells)

    def test_disable_and_clamping(self, _qapp):
        canvas = _canvas()
        canvas.set_tile_grid_overlay(0, -3, h_sep=-1, v_sep=-1,
                                     h_offset=-5, v_offset=-5)
        assert canvas.get_tile_grid_overlay() == (1, 1, 0, 0, 0, 0)
        canvas.set_tile_grid_overlay(16, 16, enabled=False)
        assert canvas.get_tile_grid_overlay() is None
        assert canvas.tile_grid_cells() == []

    def test_overlay_is_drawn(self, _qapp):
        from PySide6.QtGui import QImage, QColor
        canvas = _canvas(enforce_square=False)
        img = QImage(16, 16, QImage.Format_ARGB32)
        img.fill(QColor(0, 0, 255))
        canvas.set_image(img)
        canvas.set_show_grid(False)
        canvas.set_zoom(4)
        canvas.resize(200, 200)

        def top_left_pixel():
            shot = canvas.viewport().grab().toImage()
            ox, oy = canvas._origin()
            return shot.pixelColor(ox, oy)

        plain = top_left_pixel()
        canvas.set_tile_grid_overlay(8, 8)
        gridded = top_left_pixel()
        assert plain == QColor(0, 0, 255)
        assert gridded != plain


class TestSpriteEditorUnchanged:
    def test_sprite_editor_canvas_is_square_with_no_overlay(self, _qapp,
                                                           tmp_path):
        from editors.sprite_editor import SpriteEditor
        editor = SpriteEditor(str(tmp_path))
        try:
            editor.load_data({"name": "spr", "width": 32, "height": 32})
            assert editor.canvas._enforce_square is True
            assert editor.canvas.get_tile_grid_overlay() is None
            _send_resize(editor.canvas, 700, 300)
            assert editor.canvas.maximumWidth() == 300
        finally:
            editor.deleteLater()
