#!/usr/bin/env python3
"""
Background Editor — a paint editor for the ``backgrounds`` asset type.

Reuses the sprite editor's drawing machinery (canvas, tools, colour palette,
resize dialog) on ONE image: a background has no frames, no origin and no
collision mask. Its side panel holds the background's own settings: the
tile-scroll flags (``tile_horizontal`` / ``tile_vertical``) and the tileset
grid (``use_as_tileset``, ``tile_width`` / ``tile_height``, ``h_sep`` /
``v_sep``, ``h_offset`` / ``v_offset``), the same fields the Room Editor's
Tile Palette edits. While "Use as tileset" is on, the canvas shows the grid.

Plan: docs/BACKGROUND_EDITOR_PLAN.md (U2).
"""

from pathlib import Path
from typing import Any, Dict

from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import (
    QAction, QActionGroup, QColor, QImage, QPainter, QUndoCommand,
)
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFileDialog, QFrame, QGridLayout,
    QGroupBox, QHBoxLayout, QLabel, QMenu, QMessageBox, QScrollArea,
    QSpinBox, QToolButton, QVBoxLayout, QWidget,
)

from core.logger import get_logger
from core.room_defaults import DEFAULT_ROOM_HEIGHT, DEFAULT_ROOM_WIDTH
from editors.base_editor import BaseEditor
from editors.sprite_editor.color_palette import ColorPaletteWidget
from editors.sprite_editor.sprite_canvas import SpriteCanvas
from editors.sprite_editor.sprite_editor_main import (
    ResizeCanvasDialog, SpriteEditor,
)
from editors.sprite_editor.sprite_tools import (
    ColorPickerTool, EllipseTool, EraserTool, FillTool, LineTool, PencilTool,
    RectTool, SelectTool, mirror_horizontal, mirror_vertical,
)

logger = get_logger(__name__)

# Size of a new background with no image yet: that of a new room (same default
# as core/asset_manager.py _create_asset_data).
DEFAULT_WIDTH = DEFAULT_ROOM_WIDTH
DEFAULT_HEIGHT = DEFAULT_ROOM_HEIGHT

# The tileset fields, in the Tile Palette's order.
TILESET_FIELDS = ("tile_width", "tile_height", "h_sep", "v_sep",
                  "h_offset", "v_offset")

# Initial zoom aims to show about this many screen pixels on the long side.
_FIT_TARGET = 512


def initial_zoom(width: int, height: int) -> int:
    """A starting zoom that shows the whole image at a useful size:
    1 for a room-sized picture, up to 10 for a small tile sheet."""
    longest = max(1, int(width), int(height))
    return max(1, min(10, _FIT_TARGET // longest))


class BackgroundEditCommand(QUndoCommand):
    """Undo command holding the image before and after one edit."""

    def __init__(self, editor, old_image: QImage, new_image: QImage,
                 description: str):
        super().__init__(description)
        self._editor = editor
        self._old = old_image.copy()
        self._new = new_image.copy()

    def undo(self):
        self._editor._set_image(self._old)

    def redo(self):
        self._editor._set_image(self._new)


class BackgroundEditor(BaseEditor):
    """Paint editor for one background image plus its tile settings."""

    def __init__(self, project_path: str = None, parent=None):
        self._tools = {}
        self._active_tool_name = "pencil"
        self._loading = False
        # True once the pixels differ from the file on disk (or there is no
        # file yet): save() only rewrites the image then, so toggling a
        # checkbox never re-encodes a JPEG background as PNG.
        self._image_dirty = False
        # True once the user touches a tileset field: until then get_data()
        # keeps the stored values as they were (an old project's 0 tile size
        # stays 0, as in the Tile Palette).
        self._tileset_touched = False
        # The record last loaded or saved: get_data() starts from it, so
        # keys this editor doesn't show (imported, created, ...) survive.
        self._base: Dict[str, Any] = {}

        super().__init__(project_path, parent)

        self._setup_background_ui()
        self._init_tools()
        self._select_tool("pencil")

        self.canvas.copy_requested.connect(self._shortcut_copy)
        self.canvas.cut_requested.connect(self._shortcut_cut)
        self.canvas.paste_requested.connect(self._shortcut_paste)
        self.canvas.delete_requested.connect(self._shortcut_delete)
        self.canvas.key_pressed.connect(self._on_canvas_key)
        self.canvas.context_menu_requested.connect(
            self._show_canvas_context_menu)

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def _setup_background_ui(self):
        layout = QHBoxLayout(self.content_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Left panel: tools, colours, settings. Scrollable, because the
        # settings make it taller than a small editor tab.
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(4)

        self._tool_frame = QFrame()
        self._tool_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Plain)
        self._tool_grid = QGridLayout(self._tool_frame)
        self._tool_grid.setContentsMargins(2, 2, 2, 2)
        self._tool_grid.setSpacing(2)
        left_layout.addWidget(self._tool_frame)
        self._add_tool_actions()

        self.color_palette = ColorPaletteWidget()
        self.color_palette.color_selected.connect(self._on_color_selected)
        left_layout.addWidget(self.color_palette)

        self.image_size_label = QLabel()
        left_layout.addWidget(self.image_size_label)

        left_layout.addWidget(self._build_scroll_group())
        left_layout.addWidget(self._build_tileset_group())
        left_layout.addStretch()

        scroll = QScrollArea()
        scroll.setWidget(left_panel)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # As wide as the panel needs in this language (Japanese and German
        # labels are wider than English), plus room for the vertical bar.
        width = (left_panel.minimumSizeHint().width()
                 + scroll.verticalScrollBar().sizeHint().width())
        scroll.setFixedWidth(max(190, width))
        self._settings_scroll = scroll
        layout.addWidget(scroll)

        self.canvas = SpriteCanvas(enforce_square=False)
        self.canvas.canvas_modified.connect(self._on_canvas_modified)
        self.canvas.color_picked.connect(self._on_color_picked)
        self.canvas.zoom_changed.connect(self._on_zoom_changed)
        layout.addWidget(self.canvas, 1)

    def _build_scroll_group(self) -> QGroupBox:
        group = QGroupBox(self.tr("Tiling"))
        box = QVBoxLayout(group)
        self.tile_h_check = QCheckBox(self.tr("Tile horizontally"))
        self.tile_h_check.toggled.connect(self._on_field_changed)
        box.addWidget(self.tile_h_check)
        self.tile_v_check = QCheckBox(self.tr("Tile vertically"))
        self.tile_v_check.toggled.connect(self._on_field_changed)
        box.addWidget(self.tile_v_check)
        return group

    def _build_tileset_group(self) -> QGroupBox:
        """Mirrors the Room Editor Tile Palette's "Tilesheet grid" group."""
        group = QGroupBox(self.tr("Tilesheet grid"))
        grid = QGridLayout(group)

        self.use_as_tileset_check = QCheckBox(self.tr("Use as tileset"))
        self.use_as_tileset_check.setToolTip(self.tr(
            "Offer this background's tiles in the Room Editor's Tile Palette"))
        self.use_as_tileset_check.toggled.connect(self._on_tileset_changed)
        grid.addWidget(self.use_as_tileset_check, 0, 0, 1, 4)

        def spin(row, col, label, lo, hi, value, tooltip=None):
            grid.addWidget(QLabel(label), row, col)
            box = QSpinBox()
            box.setRange(lo, hi)
            box.setValue(value)
            if tooltip:
                box.setToolTip(tooltip)
            box.valueChanged.connect(self._on_tileset_changed)
            grid.addWidget(box, row, col + 1)
            return box

        self.tile_w_spin = spin(1, 0, self.tr("Tile W:"), 1, 512, 16)
        self.tile_h_spin = spin(1, 2, self.tr("Tile H:"), 1, 512, 16)
        self.h_sep_spin = spin(2, 0, self.tr("H sep:"), 0, 64, 0, self.tr(
            "Horizontal gap between tiles, in pixels (set to 1 for sheets "
            "with 1-px grid lines)"))
        self.v_sep_spin = spin(2, 2, self.tr("V sep:"), 0, 64, 0, self.tr(
            "Vertical gap between tiles, in pixels"))
        self.h_offset_spin = spin(3, 0, self.tr("H offset:"), 0, 512, 0,
                                  self.tr("Left-edge offset before the first "
                                          "tile column, in pixels"))
        self.v_offset_spin = spin(3, 2, self.tr("V offset:"), 0, 512, 0,
                                  self.tr("Top-edge offset before the first "
                                          "tile row, in pixels"))
        return group

    def _tileset_spins(self):
        return (self.tile_w_spin, self.tile_h_spin, self.h_sep_spin,
                self.v_sep_spin, self.h_offset_spin, self.v_offset_spin)

    def _add_tool_actions(self):
        """Tool buttons in the left panel, other actions in the toolbar
        (the sprite editor's set, minus origin and collision)."""
        self.tool_group = QActionGroup(self)
        self.tool_group.setExclusive(True)

        tool_defs = [
            ("pencil", self.tr("Pencil"), self.tr("Draw pixels (P)")),
            ("eraser", self.tr("Eraser"), self.tr("Erase pixels (E)")),
            ("color_picker", self.tr("Picker"), self.tr("Pick color from canvas (I)")),
            ("fill", self.tr("Fill"), self.tr("Flood fill area (G)")),
            ("line", self.tr("Line"), self.tr("Draw line (L)")),
            ("rectangle", self.tr("Rect"), self.tr("Draw rectangle (R)")),
            ("ellipse", self.tr("Ellipse"), self.tr("Draw ellipse (O)")),
            ("select", self.tr("Select"), self.tr("Rectangle selection (S)")),
        ]
        make_icon = SpriteEditor._make_tool_icon
        self._tool_buttons = {}
        for i, (tool_id, label, tooltip) in enumerate(tool_defs):
            action = QAction(make_icon(tool_id), label, self)
            action.setToolTip(tooltip)
            action.setCheckable(True)
            action.setData(tool_id)
            action.triggered.connect(
                lambda checked, tid=tool_id: self._select_tool(tid))
            self.tool_group.addAction(action)

            btn = QToolButton()
            btn.setDefaultAction(action)
            btn.setFixedSize(28, 28)
            btn.setIconSize(btn.size() * 0.7)
            row, col = divmod(i, 4)
            self._tool_grid.addWidget(btn, row, col)
            self._tool_buttons[tool_id] = btn
            if tool_id == "pencil":
                action.setChecked(True)

        self._tool_combo = QComboBox()
        self._tool_combo.setToolTip(self.tr("Select tool from list"))
        for tool_id, label, _tooltip in tool_defs:
            self._tool_combo.addItem(make_icon(tool_id), label, tool_id)
        self._tool_combo.currentIndexChanged.connect(self._on_tool_combo_changed)
        self._tool_grid.addWidget(self._tool_combo, 2, 0, 1, 4)

        size_layout = QHBoxLayout()
        size_layout.setContentsMargins(0, 0, 0, 0)
        size_layout.addWidget(QLabel(self.tr("Size:")))
        self._size_spin = QSpinBox()
        self._size_spin.setRange(1, 16)
        self._size_spin.setValue(1)
        self._size_spin.setToolTip(self.tr("Brush / line width in pixels"))
        self._size_spin.valueChanged.connect(self._on_brush_size_changed)
        size_layout.addWidget(self._size_spin)
        self._tool_grid.addLayout(size_layout, 3, 0, 1, 4)

        toolbar_icon = SpriteEditor._make_toolbar_icon
        self._filled_action = self.toolbar.addAction(
            toolbar_icon("filled"), self.tr("Filled"), self._toggle_filled)
        self._filled_action.setCheckable(True)
        self._filled_action.setToolTip(self.tr("Toggle filled shapes"))

        self.toolbar.addSeparator()
        self.toolbar.addAction(self.tr("Mirror H"), self._mirror_h)
        self.toolbar.addAction(self.tr("Mirror V"), self._mirror_v)
        self.toolbar.addAction(self.tr("Resize"), self._resize_canvas)

        self.toolbar.addSeparator()
        self._grid_action = self.toolbar.addAction(self.tr("Grid"),
                                                   self._toggle_grid)
        self._grid_action.setCheckable(True)
        self._grid_action.setChecked(True)
        self._grid_action.setToolTip(self.tr("Toggle pixel grid"))

        self.toolbar.addSeparator()
        self.toolbar.addAction(toolbar_icon("zoom_out"), self.tr("Zoom Out"),
                               self._zoom_out)
        self._zoom_label = QLabel(" 1x ")
        self.toolbar.addWidget(self._zoom_label)
        self.toolbar.addAction(toolbar_icon("zoom_in"), self.tr("Zoom In"),
                               self._zoom_in)

        self.toolbar.addSeparator()
        self.toolbar.addAction(self.tr("Export PNG…"), self._export_png)

    # ------------------------------------------------------------------
    # Tools
    # ------------------------------------------------------------------

    def _init_tools(self):
        self._tools = {
            "pencil": PencilTool(),
            "eraser": EraserTool(),
            "color_picker": ColorPickerTool(),
            "fill": FillTool(),
            "line": LineTool(),
            "rectangle": RectTool(),
            "ellipse": EllipseTool(),
            "select": SelectTool(),
        }

    def _select_tool(self, tool_id: str):
        if self._active_tool_name == "select" and tool_id != "select":
            select_tool = self._tools.get("select")
            if select_tool and select_tool.has_floating():
                self.canvas.take_stroke_snapshot()
                select_tool.commit(self.canvas.get_image())
                self._on_canvas_modified()

        self._active_tool_name = tool_id
        tool = self._tools.get(tool_id)
        if tool:
            tool.reset()
            self.canvas.set_tool(tool)
            self.update_status(self.tr("Tool: {0}").format(
                tool_id.replace("_", " ").title()))

        for action in self.tool_group.actions():
            if action.data() == tool_id:
                action.setChecked(True)
                break

        idx = self._tool_combo.findData(tool_id)
        if idx >= 0 and self._tool_combo.currentIndex() != idx:
            self._tool_combo.blockSignals(True)
            self._tool_combo.setCurrentIndex(idx)
            self._tool_combo.blockSignals(False)

    def _on_tool_combo_changed(self, index: int):
        tool_id = self._tool_combo.itemData(index)
        if tool_id:
            self._select_tool(tool_id)

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------

    def _on_color_selected(self, color: QColor):
        self.canvas.set_color(color)

    def _on_color_picked(self, color: QColor):
        self.color_palette.set_foreground(color)
        self.canvas.set_color(color)
        self._select_tool("pencil")

    def _on_canvas_modified(self):
        """A stroke (or mirror / cut / delete) finished."""
        snapshot = self.canvas.get_stroke_snapshot()
        current = self.canvas.get_image()
        # Selection marquees and picker clicks change nothing: no undo
        # step, no unsaved mark (the sprite editor's L16 rule).
        if snapshot is None or snapshot == current:
            self.canvas.clear_stroke_snapshot()
            return
        self.undo_stack.push(
            BackgroundEditCommand(self, snapshot, current, self.tr("Draw")))
        self.canvas.clear_stroke_snapshot()

    def _on_field_changed(self, *_args):
        if self._loading:
            return
        self.data_modified.emit(self.asset_name or "")

    def _on_tileset_changed(self, *_args):
        self._update_tile_overlay()
        if self._loading:
            return
        self._tileset_touched = True
        self.data_modified.emit(self.asset_name or "")

    def _update_tile_overlay(self):
        values = [s.value() for s in self._tileset_spins()]
        self.canvas.set_tile_grid_overlay(
            *values, enabled=self.use_as_tileset_check.isChecked())

    def _toggle_filled(self):
        filled = self._filled_action.isChecked()
        for name in ("rectangle", "ellipse"):
            tool = self._tools.get(name)
            if tool:
                tool.filled = filled

    def _toggle_grid(self):
        self.canvas.set_show_grid(self._grid_action.isChecked())

    def _zoom_in(self):
        self.canvas.set_zoom(self.canvas.get_zoom() + 1)

    def _zoom_out(self):
        self.canvas.set_zoom(self.canvas.get_zoom() - 1)

    def _on_zoom_changed(self, zoom: int):
        self._zoom_label.setText(f" {zoom}x ")

    def _on_brush_size_changed(self, size: int):
        for tool in self._tools.values():
            tool.size = size

    def _mirror_h(self):
        self.canvas.take_stroke_snapshot()
        self.canvas.set_image(mirror_horizontal(self.canvas.get_image()))
        self._on_canvas_modified()

    def _mirror_v(self):
        self.canvas.take_stroke_snapshot()
        self.canvas.set_image(mirror_vertical(self.canvas.get_image()))
        self._on_canvas_modified()

    def _resize_canvas(self):
        image = self.canvas.get_image()
        w, h = image.width(), image.height()
        dlg = ResizeCanvasDialog(w, h, self)
        if dlg.exec() != QDialog.Accepted:
            return
        new_w, new_h = dlg.get_new_size()
        if (new_w, new_h) == (w, h):
            return
        self.undo_stack.push(BackgroundEditCommand(
            self, image, *self._resized(image, dlg, new_w, new_h)))

    def _resized(self, image: QImage, dlg, new_w: int, new_h: int):
        """(new image, undo text) for the resize dialog's choice."""
        if dlg.is_scale_mode():
            scaled = image.scaled(new_w, new_h, Qt.IgnoreAspectRatio,
                                  Qt.SmoothTransformation)
            return (scaled.convertToFormat(QImage.Format_ARGB32),
                    self.tr("Scale to {0}x{1}").format(new_w, new_h))
        anchor_x, anchor_y = dlg.get_anchor()
        dx = int((new_w - image.width()) * anchor_x)
        dy = int((new_h - image.height()) * anchor_y)
        resized = QImage(new_w, new_h, QImage.Format_ARGB32)
        resized.fill(QColor(0, 0, 0, 0))
        painter = QPainter(resized)
        painter.drawImage(dx, dy, image)
        painter.end()
        return resized, self.tr("Resize Canvas to {0}x{1}").format(new_w, new_h)

    # ------------------------------------------------------------------
    # Clipboard / selection (via canvas signals)
    # ------------------------------------------------------------------

    def _shortcut_copy(self):
        select_tool = self._tools.get("select")
        if select_tool and select_tool.copy_selection(self.canvas.get_image()):
            self.update_status(self.tr("Copied selection"))

    def _shortcut_cut(self):
        select_tool = self._tools.get("select")
        if select_tool and (select_tool.selection_rect
                            or select_tool.has_floating()):
            self.canvas.take_stroke_snapshot()
            if select_tool.cut_selection(self.canvas.get_image()):
                self._on_canvas_modified()
                self.canvas.viewport().update()
                self.update_status(self.tr("Cut selection"))

    def _shortcut_paste(self):
        select_tool = self._tools.get("select")
        if not select_tool or not select_tool.has_clipboard():
            return
        if self._active_tool_name != "select":
            self._select_tool("select")
        self.canvas.take_stroke_snapshot()
        if select_tool.paste(self.canvas.get_image()):
            self.canvas.viewport().update()
            self.update_status(self.tr("Pasted from clipboard"))

    def _shortcut_delete(self):
        select_tool = self._tools.get("select")
        if select_tool and (select_tool.selection_rect
                            or select_tool.has_floating()):
            self.canvas.take_stroke_snapshot()
            if select_tool.delete_selection(self.canvas.get_image()):
                self._on_canvas_modified()
                self.canvas.viewport().update()

    def _show_canvas_context_menu(self, global_pos):
        select_tool = self._tools.get("select")
        has_sel = select_tool and (select_tool.selection_rect
                                   or select_tool.has_floating())
        has_clip = select_tool and select_tool.has_clipboard()

        menu = QMenu(self)
        copy_act = menu.addAction(self.tr("Copy\tCtrl+C"))
        copy_act.setEnabled(bool(has_sel))
        copy_act.triggered.connect(self._shortcut_copy)
        cut_act = menu.addAction(self.tr("Cut\tCtrl+X"))
        cut_act.setEnabled(bool(has_sel))
        cut_act.triggered.connect(self._shortcut_cut)
        paste_act = menu.addAction(self.tr("Paste\tCtrl+V"))
        paste_act.setEnabled(bool(has_clip))
        paste_act.triggered.connect(self._shortcut_paste)
        menu.addSeparator()
        delete_act = menu.addAction(self.tr("Delete\tDel"))
        delete_act.setEnabled(bool(has_sel))
        delete_act.triggered.connect(self._shortcut_delete)
        if has_sel:
            deselect_act = menu.addAction(self.tr("Deselect\tEsc"))
            deselect_act.triggered.connect(
                lambda: self._on_canvas_key(Qt.Key_Escape))
        menu.addSeparator()
        select_all_act = menu.addAction(self.tr("Select All"))
        select_all_act.triggered.connect(self._select_all)
        menu.addSeparator()
        export_act = menu.addAction(self.tr("Export as PNG…"))
        export_act.triggered.connect(self._export_png)
        menu.exec(global_pos)

    def _select_all(self):
        if self._active_tool_name != "select":
            self._select_tool("select")
        select_tool = self._tools.get("select")
        if select_tool:
            img = self.canvas.get_image()
            select_tool.selection_rect = QRect(0, 0, img.width(), img.height())
            select_tool._start = (0, 0)
            select_tool._end = (img.width() - 1, img.height() - 1)
            self.canvas.viewport().update()

    def _export_png(self):
        default_name = (f"{self.asset_name}.png" if self.asset_name
                        else "background.png")
        path, _ = QFileDialog.getSaveFileName(
            self, self.tr("Export as PNG"), default_name,
            self.tr("PNG Images (*.png)"))
        if not path:
            return
        img = self.canvas.get_image()
        if img and img.save(path, "PNG"):
            self.update_status(self.tr("Exported: {0}").format(path))
        else:
            QMessageBox.warning(self, self.tr("Export Error"),
                                self.tr("Failed to export PNG."))

    def _on_canvas_key(self, key: int):
        select_tool = self._tools.get("select")
        if (self._active_tool_name == "select" and select_tool
                and key == Qt.Key_Escape):
            if select_tool.has_floating():
                self.canvas.take_stroke_snapshot()
                select_tool.commit(self.canvas.get_image())
                self._on_canvas_modified()
            else:
                select_tool.selection_rect = None
            self.canvas.viewport().update()
            return
        shortcuts = {
            Qt.Key_P: "pencil", Qt.Key_E: "eraser", Qt.Key_I: "color_picker",
            Qt.Key_G: "fill", Qt.Key_L: "line", Qt.Key_R: "rectangle",
            Qt.Key_O: "ellipse", Qt.Key_S: "select",
        }
        tool_id = shortcuts.get(key)
        if tool_id:
            self._select_tool(tool_id)

    # ------------------------------------------------------------------
    # BaseEditor contract
    # ------------------------------------------------------------------

    def _image_path(self, file_path: str):
        if not file_path:
            return None
        if self.project_path:
            return Path(self.project_path) / file_path
        return Path(file_path)

    def load_data(self, data: Dict[str, Any]):
        data = data if isinstance(data, dict) else {}
        self._base = dict(data)
        self._loading = True
        try:
            image = None
            path = self._image_path(data.get("file_path", ""))
            if path is not None and path.exists():
                loaded = QImage(str(path))
                if not loaded.isNull():
                    image = loaded.convertToFormat(QImage.Format_ARGB32)
            self._image_dirty = image is None
            if image is None:
                w = int(data.get("width") or DEFAULT_WIDTH)
                h = int(data.get("height") or DEFAULT_HEIGHT)
                image = QImage(max(1, w), max(1, h), QImage.Format_ARGB32)
                image.fill(QColor(0, 0, 0, 0))
            self._set_image(image, mark_dirty=False)
            self.canvas.set_zoom(initial_zoom(image.width(), image.height()))

            self.tile_h_check.setChecked(bool(data.get("tile_horizontal", False)))
            self.tile_v_check.setChecked(bool(data.get("tile_vertical", False)))

            # Same defaults as the Tile Palette's on_tileset_changed.
            self.tile_w_spin.setValue(max(1, int(data.get("tile_width") or 16)))
            self.tile_h_spin.setValue(max(1, int(data.get("tile_height") or 16)))
            for key, box in zip(TILESET_FIELDS[2:], self._tileset_spins()[2:]):
                box.setValue(int(data.get(key, 0) or 0))
            self.use_as_tileset_check.setChecked(
                bool(data.get("use_as_tileset", False)))
            self._tileset_touched = False
        finally:
            self._loading = False
        self._update_tile_overlay()

    def get_data(self) -> Dict[str, Any]:
        out: Dict[str, Any] = dict(self._base)
        image = self.canvas.get_image()
        out["width"] = image.width()
        out["height"] = image.height()
        out["tile_horizontal"] = self.tile_h_check.isChecked()
        out["tile_vertical"] = self.tile_v_check.isChecked()
        if self._tileset_touched:
            for key, box in zip(TILESET_FIELDS, self._tileset_spins()):
                out[key] = box.value()
            out["use_as_tileset"] = self.use_as_tileset_check.isChecked()
        out["name"] = self.asset_name
        out["asset_type"] = "background"
        return out

    def validate_data(self) -> tuple[bool, str]:
        image = self.canvas.get_image()
        if image.isNull() or image.width() < 1 or image.height() < 1:
            return False, self.tr("The background has no image")
        return True, ""

    def save(self):
        """Write the image (when it changed) before the metadata save."""
        if self.is_read_only:
            return False
        is_valid, msg = self.validate_data()
        if not is_valid:
            QMessageBox.warning(self, self.tr("Validation Error"), msg)
            return False

        self._saving = True
        try:
            self._flatten_floating_selection()
            relative_path = self._base.get("file_path", "")
            if self._image_dirty and self.project_path:
                relative_path = self._target_relative_path()
                dest = Path(self.project_path) / relative_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                if not self.canvas.get_image().save(str(dest), "PNG"):
                    raise OSError(self.tr("could not write {0}").format(dest))
                logger.info(f"Saved background image: {dest}")
                self.asset_data["file_path"] = relative_path
                self._base["file_path"] = relative_path
                self._image_dirty = False
                self._regenerate_thumbnail(dest)

            current_data = self.get_data()
            if relative_path:
                current_data["file_path"] = relative_path
            self.save_requested.emit(self.asset_name, current_data)

            self.asset_data = current_data.copy()
            self._base = current_data.copy()
            self.is_modified = False
            self.save_action.setEnabled(False)
            self.auto_save_timer.stop()
            self.update_window_title()
            self.update_status(self.tr("Saved: {0}").format(self.asset_name))
            if hasattr(self, "status_widget"):
                self.status_widget.set_saved()
            return True
        except Exception as e:
            logger.error(f"Error saving background: {e}")
            QMessageBox.critical(self, self.tr("Save Error"),
                                 self.tr("Failed to save background: {0}").format(e))
            return False
        finally:
            self._saving = False

    def _target_relative_path(self) -> str:
        """Where the image is written: its current file when that is a PNG
        in backgrounds/ (no orphan left behind), else backgrounds/<name>.png
        (a new background, or a JPEG/BMP that now becomes a PNG)."""
        current = self._base.get("file_path", "") or ""
        p = Path(current)
        if (current and p.suffix.lower() == ".png" and p.parts
                and p.parts[0] == "backgrounds" and ".." not in p.parts):
            return p.as_posix()
        return f"backgrounds/{self.asset_name}.png"

    def _flatten_floating_selection(self):
        """Stamp a floating selection (moved or pasted pixels) into the image
        so save() doesn't drop it."""
        tool = self._tools.get("select")
        if tool is not None and tool.has_floating():
            self.canvas.take_stroke_snapshot()
            tool.commit(self.canvas.get_image())
            self._on_canvas_modified()
            self.canvas.viewport().update()

    def _regenerate_thumbnail(self, image_path: Path):
        try:
            parent = self.parent()
            while parent:
                manager = getattr(parent, "asset_manager", None)
                if manager:
                    if manager.generate_thumbnail(image_path, self.asset_name):
                        self._base["thumbnail"] = self.asset_data["thumbnail"] = (
                            Path("thumbnails") / f"{self.asset_name}_thumb.png").as_posix()
                    return
                parent = parent.parent()
        except Exception as e:
            logger.debug(f"Could not regenerate thumbnail: {e}")

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _set_image(self, image: QImage, mark_dirty: bool = True):
        """Show an image (load, undo/redo). An edit marks the image dirty
        and the asset modified."""
        self.canvas.set_image(image.copy())
        self.image_size_label.setText(
            self.tr("Image size: {0} × {1}").format(image.width(),
                                                     image.height()))
        if mark_dirty:
            self._image_dirty = True
            self.data_modified.emit(self.asset_name or "")
