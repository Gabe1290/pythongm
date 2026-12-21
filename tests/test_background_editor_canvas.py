"""Background paint editor: drawing, saving, undo, tileset overlay
(docs/BACKGROUND_EDITOR_PLAN.md U2/U3).

Uses a hand-rolled offscreen QApplication, so it runs without pytest-qt.
"""

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from conftest import skip_without_pyside6, dispose_qt_widget

pytestmark = skip_without_pyside6


@pytest.fixture(scope="module")
def _qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def make_editor(_qapp):
    made = []

    def make(project_path, name, data):
        from editors.background_editor import BackgroundEditor
        editor = BackgroundEditor(str(project_path))
        editor.resize(900, 600)
        editor.show()
        _qapp.processEvents()
        editor.load_asset(name, data)
        saved = []
        editor.save_requested.connect(lambda n, d: saved.append((n, d)))
        editor.saved = saved
        made.append(editor)
        return editor

    yield make
    for editor in made:
        editor.is_modified = False
        dispose_qt_widget(editor)


def _png(path, w, h, rgba=(10, 20, 30, 255), fmt="PNG"):
    from PySide6.QtGui import QImage, QColor
    img = QImage(w, h, QImage.Format_ARGB32)
    img.fill(QColor(*rgba))
    path.parent.mkdir(parents=True, exist_ok=True)
    assert img.save(str(path), fmt)
    return img


def _click_pixel(editor, px, py):
    """Press and release the left button over image pixel (px, py)."""
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    canvas = editor.canvas
    ox, oy = canvas._origin()
    z = canvas.get_zoom()
    pos = QPoint(ox + px * z + z // 2, oy + py * z + z // 2)
    QTest.mousePress(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, pos)
    QTest.mouseRelease(canvas.viewport(), Qt.LeftButton, Qt.NoModifier, pos)


def _same_pixels(a, b):
    from PySide6.QtGui import QImage
    a = a.convertToFormat(QImage.Format_ARGB32)
    b = b.convertToFormat(QImage.Format_ARGB32)
    return a.size() == b.size() and a == b


class TestDrawAndSave:
    def test_pencil_stroke_is_saved_to_the_png(self, tmp_path, make_editor):
        from PySide6.QtGui import QColor, QImage
        _png(tmp_path / "backgrounds" / "bg.png", 16, 8)
        editor = make_editor(tmp_path, "bg", {
            "name": "bg", "asset_type": "background",
            "file_path": "backgrounds/bg.png", "width": 16, "height": 8,
            "imported": True})
        editor.canvas.set_color(QColor(255, 0, 0))
        _click_pixel(editor, 5, 3)
        assert editor.canvas.get_image().pixelColor(5, 3) == QColor(255, 0, 0)
        assert editor.is_modified

        assert editor.save() is True
        on_disk = QImage(str(tmp_path / "backgrounds" / "bg.png"))
        assert _same_pixels(on_disk, editor.canvas.get_image())
        assert on_disk.pixelColor(5, 3) == QColor(255, 0, 0)
        name, data = editor.saved[-1]
        assert name == "bg"
        assert data["file_path"] == "backgrounds/bg.png"
        assert data["imported"] is True
        assert not editor.is_modified

    def test_new_background_without_file_creates_one(self, tmp_path,
                                                     make_editor):
        from PySide6.QtGui import QImage
        editor = make_editor(tmp_path, "sky", {
            "name": "sky", "asset_type": "background",
            "width": 40, "height": 30})
        assert editor.save() is True
        written = tmp_path / "backgrounds" / "sky.png"
        assert written.exists()
        assert QImage(str(written)).size().width() == 40
        assert editor.saved[-1][1]["file_path"] == "backgrounds/sky.png"

    def test_settings_only_change_does_not_rewrite_a_jpeg(self, tmp_path,
                                                          make_editor):
        jpg = tmp_path / "backgrounds" / "photo.jpg"
        _png(jpg, 20, 10, fmt="JPG")
        before = jpg.read_bytes()
        editor = make_editor(tmp_path, "photo", {
            "name": "photo", "asset_type": "background",
            "file_path": "backgrounds/photo.jpg", "width": 20, "height": 10})
        editor.tile_h_check.setChecked(True)
        assert editor.save() is True
        assert jpg.read_bytes() == before
        assert not (tmp_path / "backgrounds" / "photo.png").exists()
        data = editor.saved[-1][1]
        assert data["file_path"] == "backgrounds/photo.jpg"
        assert data["tile_horizontal"] is True

    def test_drawing_on_a_jpeg_saves_a_png(self, tmp_path, make_editor):
        _png(tmp_path / "backgrounds" / "photo.jpg", 20, 10, fmt="JPG")
        editor = make_editor(tmp_path, "photo", {
            "name": "photo", "asset_type": "background",
            "file_path": "backgrounds/photo.jpg"})
        _click_pixel(editor, 2, 2)
        assert editor.save() is True
        assert (tmp_path / "backgrounds" / "photo.png").exists()
        assert editor.saved[-1][1]["file_path"] == "backgrounds/photo.png"

    def test_png_under_another_name_is_overwritten_in_place(self, tmp_path,
                                                            make_editor):
        from PySide6.QtGui import QColor, QImage
        path = tmp_path / "backgrounds" / "tiles_v2.png"
        _png(path, 8, 8)
        editor = make_editor(tmp_path, "tiles", {
            "name": "tiles", "asset_type": "background",
            "file_path": "backgrounds/tiles_v2.png"})
        editor.canvas.set_color(QColor(0, 255, 0))
        _click_pixel(editor, 1, 1)
        assert editor.save() is True
        assert QImage(str(path)).pixelColor(1, 1) == QColor(0, 255, 0)
        assert not (tmp_path / "backgrounds" / "tiles.png").exists()
        assert editor.saved[-1][1]["file_path"] == "backgrounds/tiles_v2.png"

    def test_floating_selection_is_flattened_on_save(self, tmp_path,
                                                     make_editor):
        from PySide6.QtCore import QRect
        from PySide6.QtGui import QColor, QImage
        # A pasted region not yet clicked away lives only in the select
        # tool; save() must stamp it into the image first.
        path = tmp_path / "backgrounds" / "bg.png"
        img = _png(path, 8, 8, rgba=(0, 0, 0, 0))
        img.setPixelColor(5, 5, QColor(9, 9, 9))
        img.save(str(path))
        editor = make_editor(tmp_path, "bg", {
            "name": "bg", "asset_type": "background",
            "file_path": "backgrounds/bg.png"})
        editor._select_tool("select")
        tool = editor._tools["select"]
        tool.selection_rect = QRect(5, 5, 1, 1)
        editor._shortcut_copy()
        editor._shortcut_paste()          # floats at the top-left
        assert tool.has_floating()
        assert editor.save() is True
        assert not tool.has_floating()
        on_disk = QImage(str(path))
        assert on_disk.pixelColor(0, 0) == QColor(9, 9, 9)
        assert _same_pixels(on_disk, editor.canvas.get_image())

    def test_tileset_fields_reach_the_saved_record(self, tmp_path,
                                                   make_editor):
        _png(tmp_path / "backgrounds" / "ts.png", 64, 32)
        editor = make_editor(tmp_path, "ts", {
            "name": "ts", "asset_type": "background",
            "file_path": "backgrounds/ts.png"})
        editor.use_as_tileset_check.setChecked(True)
        editor.tile_w_spin.setValue(8)
        editor.v_offset_spin.setValue(2)
        assert editor.save() is True
        data = editor.saved[-1][1]
        assert data["use_as_tileset"] is True
        assert (data["tile_width"], data["tile_height"], data["v_offset"]) == (
            8, 16, 2)
        assert (data["width"], data["height"]) == (64, 32)


class TestUndo:
    def test_undo_and_redo_a_stroke(self, tmp_path, make_editor):
        from PySide6.QtGui import QColor
        _png(tmp_path / "backgrounds" / "bg.png", 8, 8)
        editor = make_editor(tmp_path, "bg", {
            "name": "bg", "asset_type": "background",
            "file_path": "backgrounds/bg.png"})
        original = editor.canvas.get_image().copy()
        editor.canvas.set_color(QColor(255, 255, 0))
        _click_pixel(editor, 4, 4)
        drawn = editor.canvas.get_image().copy()
        editor.undo_stack.undo()
        assert _same_pixels(editor.canvas.get_image(), original)
        editor.undo_stack.redo()
        assert _same_pixels(editor.canvas.get_image(), drawn)

    def test_resize_is_undoable_and_saved(self, tmp_path, make_editor,
                                          monkeypatch):
        from PySide6.QtWidgets import QDialog
        import editors.background_editor.background_editor_main as main
        _png(tmp_path / "backgrounds" / "bg.png", 10, 10)
        editor = make_editor(tmp_path, "bg", {
            "name": "bg", "asset_type": "background",
            "file_path": "backgrounds/bg.png"})

        class FakeDialog:
            def __init__(self, w, h, parent=None):
                pass

            def exec(self):
                return QDialog.Accepted

            def get_new_size(self):
                return 30, 20

            def is_scale_mode(self):
                return False

            def get_anchor(self):
                return 0.0, 0.0

        monkeypatch.setattr(main, "ResizeCanvasDialog", FakeDialog)
        editor._resize_canvas()
        assert editor.canvas.get_image().size().width() == 30
        assert editor.get_data()["height"] == 20
        assert "30" in editor.image_size_label.text()
        editor.undo_stack.undo()
        assert editor.canvas.get_image().size().width() == 10
        assert editor.get_data()["width"] == 10
        editor.undo_stack.redo()
        assert editor.save() is True
        assert editor.saved[-1][1]["width"] == 30

    def test_selection_marquee_is_not_an_edit(self, tmp_path, make_editor):
        _png(tmp_path / "backgrounds" / "bg.png", 8, 8)
        editor = make_editor(tmp_path, "bg", {
            "name": "bg", "asset_type": "background",
            "file_path": "backgrounds/bg.png"})
        editor._select_tool("select")
        _click_pixel(editor, 2, 2)
        assert editor.undo_stack.count() == 0
        assert not editor.is_modified


class TestCanvasAndOverlay:
    def test_canvas_is_not_square_capped(self, tmp_path, make_editor):
        editor = make_editor(tmp_path, "bg", {"width": 80, "height": 20})
        assert editor.canvas._enforce_square is False

    def test_overlay_follows_the_tileset_settings(self, tmp_path,
                                                  make_editor):
        editor = make_editor(tmp_path, "bg", {
            "width": 64, "height": 64, "use_as_tileset": True,
            "tile_width": 8, "tile_height": 4, "h_sep": 1})
        assert editor.canvas.get_tile_grid_overlay() == (8, 4, 1, 0, 0, 0)
        editor.h_offset_spin.setValue(3)
        assert editor.canvas.get_tile_grid_overlay() == (8, 4, 1, 0, 3, 0)
        editor.use_as_tileset_check.setChecked(False)
        assert editor.canvas.get_tile_grid_overlay() is None

    @pytest.mark.parametrize("size, zoom", [
        ((1024, 768), 1), ((32, 32), 10), ((64, 16), 8), ((256, 100), 2),
    ])
    def test_initial_zoom(self, size, zoom):
        from editors.background_editor.background_editor_main import (
            initial_zoom)
        assert initial_zoom(*size) == zoom


class _CountingPainter:
    """Stands in for QPainter to count what a draw helper emits."""

    def __init__(self):
        self.calls = 0

    def save(self):
        pass

    def restore(self):
        pass

    def setClipRect(self, rect):
        pass

    def setPen(self, pen):
        pass

    def fillRect(self, *args):
        self.calls += 1

    def drawLine(self, *args):
        self.calls += 1


class TestLargeImagePaintCost:
    """A 1024x768 background at zoom 8 used to emit ~800,000 checkerboard
    cells per repaint (0.4 s). Only the visible ones are drawn now."""

    def _canvas(self, _qapp):
        from PySide6.QtGui import QImage
        from editors.sprite_editor.sprite_canvas import SpriteCanvas
        canvas = SpriteCanvas(enforce_square=False)
        canvas.resize(400, 300)
        image = QImage(1024, 768, QImage.Format_ARGB32)
        image.fill(0)
        canvas.set_image(image)
        canvas.set_zoom(8)
        return canvas

    def test_checkerboard_draws_only_visible_cells(self, _qapp):
        canvas = self._canvas(_qapp)
        ox, oy = canvas._origin()
        painter = _CountingPainter()
        canvas._draw_checkerboard(painter, ox, oy, 1024 * 8, 768 * 8)
        vp = canvas.viewport().rect()
        bound = (vp.width() // 8 + 2) * (vp.height() // 8 + 2)
        assert 0 < painter.calls <= bound

    def test_pixel_grid_draws_only_visible_lines(self, _qapp):
        canvas = self._canvas(_qapp)
        ox, oy = canvas._origin()
        painter = _CountingPainter()
        canvas._draw_grid(painter, ox, oy, 1024, 768, 8)
        vp = canvas.viewport().rect()
        assert 0 < painter.calls <= vp.width() // 8 + vp.height() // 8 + 4


def test_a_new_background_has_the_size_of_a_new_room(tmp_path):
    """640 x 480 in both places that choose it (owner's decision, 2026-12-21)."""
    from core.asset_manager import AssetManager
    from core.room_defaults import DEFAULT_ROOM_HEIGHT, DEFAULT_ROOM_WIDTH
    from editors.background_editor import background_editor_main as editor
    assert (editor.DEFAULT_WIDTH, editor.DEFAULT_HEIGHT) == (DEFAULT_ROOM_WIDTH, DEFAULT_ROOM_HEIGHT) == (640, 480)
    unreadable = tmp_path / "bg.png"
    unreadable.write_bytes(b"not a picture")
    data = AssetManager(str(tmp_path))._create_asset_data(unreadable, "backgrounds", "bg")
    assert (data["width"], data["height"]) == (640, 480)
