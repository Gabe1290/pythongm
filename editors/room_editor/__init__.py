#!/usr/bin/env python3
"""
Room Editor - Main class
Enhanced room editor that allows placing objects in rooms
"""

import json
import copy
from pathlib import Path
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
                               QScrollArea, QToolBar, QMessageBox, QLabel,
                               QPushButton, QDialog, QFormLayout, QSpinBox,
                               QDialogButtonBox, QApplication)
from PySide6.QtCore import Qt, Signal, QTimer

from core.logger import get_logger
from editors._floatable_editor import FloatableEditorMixin
logger = get_logger(__name__)

from .room_canvas import RoomCanvas
from .object_palette import ObjectPalette
from .tile_palette import TilePaletteDialog
from .instance_properties import InstanceProperties
from core.room_defaults import DEFAULT_ROOM_WIDTH, DEFAULT_ROOM_HEIGHT


class RoomEditor(FloatableEditorMixin, QWidget):
    """Complete room editor with object placement"""

    save_requested = Signal(str, dict)
    close_requested = Signal(str)
    data_modified = Signal(str)
    room_editor_activated = Signal(str, dict)
    # float_requested/reattach_requested come from FloatableEditorMixin

    MAX_TILE_PALETTES = 5

    def __init__(self, project_path, parent=None):
        super().__init__(parent)
        self.project_path = Path(project_path)
        self.asset_name = ""
        self.current_room_properties = {
            'width': DEFAULT_ROOM_WIDTH,
            'height': DEFAULT_ROOM_HEIGHT,
            'background_color': '#87CEEB',
            'background_image': '',
            'tile_horizontal': False,
            'tile_vertical': False,
            'instances': [],
            'tiles': []
        }
        self.is_modified = False
        self._block_world_window = None

        self.auto_save_timer = QTimer(self)
        self.auto_save_timer.setSingleShot(True)

        self.setup_ui()
        self.setup_connections()

    def setup_ui(self):
        """Set up the user interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Create toolbar
        self.create_toolbar()
        main_layout.addWidget(self.toolbar)

        # Main content layout
        content_layout = QHBoxLayout()
        content_widget = QWidget()
        content_widget.setLayout(content_layout)

        # Main splitter
        splitter = QSplitter(Qt.Horizontal)

        # Left panel - Object palette and properties
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(5, 5, 5, 5)

        # Object palette
        self.object_palette = ObjectPalette()
        left_layout.addWidget(self.object_palette)

        # Tile palette buttons: primary opens/raises the first palette, "+" opens an additional one
        tile_palette_row = QHBoxLayout()
        tile_palette_row.setContentsMargins(0, 0, 0, 0)
        self._tile_palette_btn = QPushButton(self.tr("Tile Palette..."))
        self._tile_palette_btn.clicked.connect(self.open_tile_palette)
        tile_palette_row.addWidget(self._tile_palette_btn, 1)
        self._add_tile_palette_btn = QPushButton(self.tr("+"))
        self._add_tile_palette_btn.setToolTip(self.tr("Open another tile palette (up to {0})").format(self.MAX_TILE_PALETTES))
        self._add_tile_palette_btn.setMaximumWidth(30)
        self._add_tile_palette_btn.clicked.connect(self.open_additional_tile_palette)
        tile_palette_row.addWidget(self._add_tile_palette_btn, 0)
        left_layout.addLayout(tile_palette_row)

        # Tile palettes: primary is kept alive at index 0; up to MAX_TILE_PALETTES total
        self.tile_palettes = []
        self._active_tile_palette = None  # The palette whose tile is the current placement tile
        self.tile_palette = self._create_tile_palette(self.tr("Tile Palette"))

        # Instance properties
        self.instance_properties = InstanceProperties()
        left_layout.addWidget(self.instance_properties)

        left_panel.setMaximumWidth(250)
        splitter.addWidget(left_panel)

        # Center - Room canvas in scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(False)

        self.room_canvas = RoomCanvas()
        scroll_area.setWidget(self.room_canvas)
        # Re-evaluate the dim overlay whenever focus moves between widgets/windows. This catches
        # focus shifts that aren't tied to palette activation (e.g. clicking from canvas to
        # instance-properties) so the dim turns off when leaving the canvas.
        QApplication.instance().focusChanged.connect(self._recompute_tile_palette_dim)

        splitter.addWidget(scroll_area)

        # Set splitter proportions
        splitter.setSizes([250, 600])

        content_layout.addWidget(splitter)
        main_layout.addWidget(content_widget)

    def create_toolbar(self):
        """Create the room editor toolbar"""
        self.toolbar = QToolBar(self.tr("Room Editor"))
        self.toolbar.setMovable(False)
        self.toolbar.setFloatable(False)

        # Save button (shortcut handled by main window menu)
        save_action = self.toolbar.addAction(self.tr("💾 Save"))
        save_action.setToolTip(self.tr("Save room (Ctrl+S)"))
        save_action.triggered.connect(self.save)

        self.toolbar.addSeparator()

        # Undo/Redo buttons (shortcuts handled by main window menu)
        self.undo_action = self.toolbar.addAction(self.tr("↶ Undo"))
        self.undo_action.setToolTip(self.tr("Undo (Ctrl+Z)"))
        self.undo_action.setEnabled(False)
        self.undo_action.triggered.connect(self.undo)

        self.redo_action = self.toolbar.addAction(self.tr("↷ Redo"))
        self.redo_action.setToolTip(self.tr("Redo (Ctrl+Y)"))
        self.redo_action.setEnabled(False)
        self.redo_action.triggered.connect(self.redo)

        self.toolbar.addSeparator()

        # Edit actions (shortcuts handled by main window menu)
        self.cut_action = self.toolbar.addAction(self.tr("✂️ Cut"))
        self.cut_action.setToolTip(self.tr("Cut selected instance (Ctrl+X)"))
        self.cut_action.setEnabled(False)
        self.cut_action.triggered.connect(self.cut_instance)

        self.copy_action = self.toolbar.addAction(self.tr("📋 Copy"))
        self.copy_action.setToolTip(self.tr("Copy selected instance (Ctrl+C)"))
        self.copy_action.setEnabled(False)
        self.copy_action.triggered.connect(self.copy_instance)

        self.paste_action = self.toolbar.addAction(self.tr("📄 Paste"))
        self.paste_action.setToolTip(self.tr("Paste instance (Ctrl+V)"))
        self.paste_action.setEnabled(False)
        self.paste_action.triggered.connect(self.paste_instance)

        self.duplicate_action = self.toolbar.addAction(self.tr("⎘ Duplicate"))
        self.duplicate_action.setToolTip(self.tr("Duplicate selected instance (Ctrl+D)"))
        self.duplicate_action.setEnabled(False)
        self.duplicate_action.triggered.connect(self.duplicate_instance)

        self.toolbar.addSeparator()

        # Grid toggle
        self.grid_action = self.toolbar.addAction(self.tr("🔲 Grid"))
        self.grid_action.setCheckable(True)
        self.grid_action.setChecked(True)
        self.grid_action.setToolTip(self.tr("Toggle grid visibility"))
        self.grid_action.triggered.connect(self.toggle_grid)

        # Snap to grid toggle
        self.snap_action = self.toolbar.addAction(self.tr("🧲 Snap"))
        self.snap_action.setCheckable(True)
        self.snap_action.setChecked(True)
        self.snap_action.setToolTip(self.tr("Toggle snap to grid"))
        self.snap_action.triggered.connect(self.toggle_snap)

        self.toolbar.addSeparator()

        # Clear all instances
        clear_action = self.toolbar.addAction(self.tr("🗑️ Clear All"))
        clear_action.setToolTip(self.tr("Remove all object instances"))
        clear_action.triggered.connect(self.clear_all_instances)

        # Shift all instances
        shift_action = self.toolbar.addAction(self.tr("↔ Shift All"))
        shift_action.setToolTip(self.tr("Shift all instances by an X/Y offset"))
        shift_action.triggered.connect(self.shift_all_instances)

        self.toolbar.addSeparator()

        # Block World voxel editor (Tier 7d, docs/BLOCK_WORLD_EDITOR_PLAN.md, deleted) --
        # opens per-room; only meaningful once the room is a saved asset, since
        # blocks/<room>.json is keyed by the room's name.
        self.block_world_action = self.toolbar.addAction(self.tr("🧱 Block Edit"))
        self.block_world_action.setToolTip(self.tr("Edit this room's Block World voxels"))
        self.block_world_action.triggered.connect(self.open_block_world_editor)

        self.toolbar.addSeparator()

        # Float / Attach — pop the room editor into its own window. The IDE
        # listens on float_requested to do the reparent; the label flips
        # via set_floating_state() once detached.
        self.float_action = self.toolbar.addAction(self.tr("🪟 Float"))
        self.float_action.setToolTip(self.tr("Open this editor in its own window"))
        self.float_action.triggered.connect(self._on_float_clicked)
        self._is_floating = False

        self.toolbar.addSeparator()

        # Status label
        self.status_label = QLabel(self.tr("Ready"))
        self.toolbar.addWidget(self.status_label)

    # _on_float_clicked / set_floating_state provided by FloatableEditorMixin

    def toggle_grid(self, checked):
        """Toggle grid visibility"""
        if hasattr(self, 'room_canvas'):
            self.room_canvas.grid_enabled = checked
            self.room_canvas.update()

    def toggle_snap(self, checked):
        """Toggle snap to grid"""
        if hasattr(self, 'room_canvas'):
            self.room_canvas.snap_to_grid = checked

    def open_block_world_editor(self):
        """Open the Block World voxel editor (Tier 7d) for this room --
        reuses an already-open window for the same room instead of
        spawning a second one, matching the "one editor per room" mental
        model the rest of the IDE follows.

        Deliberately does NOT connect to the window's `destroyed` signal
        to clear the cached reference -- that seemed like the obvious way
        to notice the window closing, but connecting a QObject's
        `destroyed` signal to a bound method on another QObject (this
        editor) creates a teardown-order hazard: if both objects end up
        being garbage-collected together with no Qt event loop having run
        (WA_DeleteOnClose's deleteLater() never gets processed without
        one), PySide6/shiboken can segfault tearing down the connection.
        Reproduced reliably in a throwaway harness during this session;
        the try/except RuntimeError below on the reuse path already
        covers "the window's C++ object is gone" without needing a signal
        connection at all."""
        if not self.asset_name:
            QMessageBox.information(
                self, self.tr("Block World"),
                self.tr("Save this room first, so its blocks have a name to save under."))
            return

        if self._block_world_window is not None:
            try:
                self._block_world_window.show()
                self._block_world_window.raise_()
                self._block_world_window.activateWindow()
                return
            except RuntimeError:
                self._block_world_window = None   # C++ object already deleted

        from runtime.game_runner import GameRoom
        from editors.block_world_editor.window import BlockWorldEditorWindow

        room = GameRoom(self.asset_name, {
            'width': self.current_room_properties.get('width', DEFAULT_ROOM_WIDTH),
            'height': self.current_room_properties.get('height', DEFAULT_ROOM_HEIGHT),
        }, action_executor=None)

        self._block_world_window = BlockWorldEditorWindow(
            room, project_path=self.project_path, room_name=self.asset_name)
        self._block_world_window.show()

    def clear_all_instances(self):
        """Clear all object instances with confirmation"""
        if hasattr(self, 'room_canvas') and self.room_canvas.instances:
            reply = QMessageBox.question(
                self,
                self.tr("Clear All Instances"),
                self.tr("Are you sure you want to remove all {0} object instances?").format(len(self.room_canvas.instances)),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                # Route through the undo stack so Clear All is reversible and
                # the stack stays consistent. clear_instances() empties the
                # list directly, which (a) made Clear All the only destructive
                # room op Ctrl+Z couldn't revert and (b) left stale
                # RemoveInstanceCommands able to resurrect removed instances
                # into the cleared room on a later Ctrl+Z.
                from editors.room_undo_commands import BatchRemoveInstancesCommand
                command = BatchRemoveInstancesCommand(
                    self.room_canvas,
                    list(self.room_canvas.instances),
                    description=self.tr("Clear All Instances"),
                )
                self.room_canvas.undo_stack.push(command)
                self.instance_properties.set_instance(None)
                self.mark_modified()
                self.update_status(self.tr("All instances cleared"))

    def shift_all_instances(self):
        """Shift all instances by a user-specified X/Y offset"""
        if not hasattr(self, 'room_canvas') or not self.room_canvas.instances:
            QMessageBox.information(self, self.tr("Shift All"), self.tr("No instances to shift."))
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(self.tr("Shift All Instances"))
        layout = QFormLayout(dialog)

        x_spin = QSpinBox()
        x_spin.setRange(-10000, 10000)
        x_spin.setValue(0)
        x_spin.setSuffix(" px")
        layout.addRow(self.tr("X offset:"), x_spin)

        y_spin = QSpinBox()
        y_spin.setRange(-10000, 10000)
        y_spin.setValue(0)
        y_spin.setSuffix(" px")
        layout.addRow(self.tr("Y offset:"), y_spin)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)

        if dialog.exec() == QDialog.Accepted:
            dx = x_spin.value()
            dy = y_spin.value()
            if dx != 0 or dy != 0:
                # Route through the undo stack as a batch move so Shift All is
                # reversible and the stack stays consistent (shifting x/y
                # directly left the undo history pointing at stale absolute
                # coordinates).
                from editors.room_undo_commands import BatchMoveInstancesCommand
                moved_data = [
                    (inst, inst.x, inst.y, inst.x + dx, inst.y + dy)
                    for inst in self.room_canvas.instances
                ]
                command = BatchMoveInstancesCommand(
                    self.room_canvas,
                    moved_data,
                    description=self.tr("Shift All Instances"),
                )
                self.room_canvas.undo_stack.push(command)
                self.mark_modified()
                self.update_status(self.tr("Shifted all instances by ({0}, {1})").format(dx, dy))

    def update_status(self, message, timeout=3000):
        """Update status message"""
        if hasattr(self, 'status_label'):
            self.status_label.setText(message)
            if timeout > 0:
                def _reset_status():
                    try:
                        if hasattr(self, 'status_label') and self.status_label is not None:
                            self.status_label.setText(self.tr("Ready"))
                    except RuntimeError:
                        pass  # C++ object already deleted
                QTimer.singleShot(timeout, _reset_status)

    def setup_connections(self):
        """Set up signal connections"""
        self.object_palette.object_selected.connect(self.on_object_selected)
        self.room_canvas.instance_selected.connect(self.on_instance_selected)
        self.room_canvas.instance_moved.connect(self.on_instance_moved)
        self.room_canvas.instance_added.connect(self.on_instance_added)
        self.instance_properties.property_changed.connect(self.on_instance_property_changed)

        # Tile palette signals are wired in _create_tile_palette() for each palette instance.

        # Room canvas
        self.room_canvas.instance_selected.connect(self.on_instance_selected)
        self.room_canvas.instance_added.connect(self.mark_modified)
        self.room_canvas.instance_moved.connect(self.mark_modified)

        # Instance properties
        self.instance_properties.property_changed.connect(self.on_instance_property_changed)

        # Connect undo stack signals
        if hasattr(self.room_canvas, 'undo_stack'):
            self.room_canvas.undo_stack.canUndoChanged.connect(self.update_undo_actions)
            self.room_canvas.undo_stack.canRedoChanged.connect(self.update_undo_actions)

        # Setup keyboard shortcuts that work regardless of focus
        self.setup_keyboard_shortcuts()

    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts for the room editor"""
        from PySide6.QtGui import QShortcut, QKeySequence

        # Delete shortcut - works even if canvas doesn't have focus
        self.delete_shortcut = QShortcut(QKeySequence(Qt.Key_Delete), self)
        self.delete_shortcut.activated.connect(self.delete_selected_instances)

        logger.debug("Room editor keyboard shortcuts registered (Delete key)")

    def delete_selected_instances(self):
        """Delete currently selected instances"""
        if self.room_canvas.selected_instances:
            instances_to_delete = self.room_canvas.selected_instances.copy()
            logger.debug(f"DELETE: Removing {len(instances_to_delete)} instance(s)")
            self.room_canvas.remove_instances(instances_to_delete, use_undo=True)
            self.mark_modified()
            count = len(instances_to_delete)
            if count == 1:
                self.update_status(self.tr("Deleted {0}").format(instances_to_delete[0].object_name))
            else:
                self.update_status(self.tr("Deleted {0} instances").format(count))

    def refresh_object_sprites(self, object_name: str):
        """Refresh sprites for a specific object"""
        if object_name in self.room_canvas.sprite_cache:
            del self.room_canvas.sprite_cache[object_name]

        self.object_palette.refresh_object_list()
        self.room_canvas.update()

        logger.debug(f"Refreshed sprites for object: {object_name}")

    def load_asset(self, asset_name, asset_data):
        """Load room asset data"""
        self.asset_name = asset_name
        # Use deep copy to prevent cross-contamination between multiple open room editors
        self.current_room_properties = copy.deepcopy(asset_data)

        # Set room properties including background settings
        self.room_canvas.set_room_properties(
            asset_data.get('width', 1024),
            asset_data.get('height', 768),
            asset_data.get('background_color', '#87CEEB'),
            asset_data.get('background_image', ''),
            asset_data.get('tile_horizontal', False),
            asset_data.get('tile_vertical', False),
            asset_data.get('bg_hspeed', 0.0),
            asset_data.get('bg_vspeed', 0.0),
            asset_data.get('bg_stretch', True),
            asset_data.get('backgrounds', [])
        )

        # Pass project information to canvas for sprite loading
        self.pass_project_info_to_canvas()

        # Load instances
        instances_data = asset_data.get('instances', [])
        self.room_canvas.load_instances(instances_data)

        # Load tiles
        tiles_data = asset_data.get('tiles', [])
        self.room_canvas.load_tiles(tiles_data)

        # Load available objects from project
        self.load_available_objects()

        # Emit activation signal
        self.room_editor_activated.emit(asset_name, self.current_room_properties)

        self.is_modified = False
        self.update_window_title()
        self.update_status(self.tr("Loaded room '{0}' with {1} instances").format(asset_name, len(instances_data)))

    def pass_project_info_to_canvas(self):
        """Pass project information to canvas and palette"""
        if hasattr(self, 'room_canvas') and self.parent():
            ide_window = self.parent()
            while ide_window and not hasattr(ide_window, 'current_project_data'):
                ide_window = ide_window.parent()

            if ide_window and hasattr(ide_window, 'current_project_data'):
                project_path = getattr(ide_window, 'current_project_path', None)
                project_data = ide_window.current_project_data

                self.room_canvas.sprite_cache.clear()
                self.room_canvas.set_project_info(project_path, project_data)
                self.object_palette.set_project_info(project_path, project_data)
                for palette in self.tile_palettes:
                    palette.set_project_info(project_path, project_data)

    def load_available_objects(self):
        """Load available objects from the project (in-memory data preferred)"""
        try:
            # Prefer in-memory project data from the IDE window (always up-to-date)
            project_data = None
            parent = self.parent()
            while parent:
                if hasattr(parent, 'current_project_data') and parent.current_project_data:
                    project_data = parent.current_project_data
                    break
                parent = parent.parent()

            # Fall back to disk if in-memory data not available
            if not project_data:
                project_file = self.project_path / "project.json"
                if project_file.exists():
                    with open(project_file, 'r', encoding='utf-8') as f:
                        project_data = json.load(f)
                    # project.json's sprite entries are stubs (Tier 6) --
                    # merge sprites/<name>.json so object_palette's icons
                    # resolve file_path in this disk-fallback (detached-
                    # editor) case, matching the in-memory path which
                    # always has the full merge already.
                    self._merge_sprite_files_into(project_data)

            if project_data:
                objects = project_data.get('assets', {}).get('objects', {})
                self.object_palette.set_project_info(self.project_path, project_data)
                self.object_palette.set_available_objects(objects)
                self.update_status(self.tr("Loaded {0} objects").format(len(objects)))

        except Exception as e:
            logger.error(f"Error loading objects: {e}")
            self.update_status(self.tr("Error loading objects: {0}").format(e), 5000)

    def _merge_sprite_files_into(self, project_data: dict) -> None:
        """Merge sprites/<name>.json side files into a freshly disk-read
        project_data (file wins), matching the project loader's precedence."""
        sprites_dir = self.project_path / "sprites"
        if not sprites_dir.exists():
            return
        sprites_data = project_data.get('assets', {}).get('sprites', {})
        from utils.project_file_merge import merge_sprite_file
        for sprite_name, sprite_data in list(sprites_data.items()):
            if isinstance(sprite_data, str):
                sprite_data = {"name": sprite_name, "asset_type": "sprite"}
                sprites_data[sprite_name] = sprite_data
            sprite_file = sprites_dir / f"{sprite_name}.json"
            if sprite_file.exists():
                try:
                    with open(sprite_file, 'r', encoding='utf-8') as f:
                        file_sprite_data = json.load(f)
                    merge_sprite_file(sprite_data, file_sprite_data)
                except Exception as e:
                    logger.warning(f"Could not load sprite file {sprite_file}: {e}")

    def rename_object_in_instances(self, old_name, new_name):
        """Update all room instances that reference a renamed object"""
        changed = False
        for inst in self.room_canvas.instances:
            if inst.object_name == old_name:
                inst.object_name = new_name
                changed = True
        if changed:
            self.room_canvas.update()
            self.mark_modified()

    def on_object_selected(self, object_name):
        """Handle object selection from palette"""
        self.room_canvas.set_current_object_type(object_name)
        if object_name:
            # Clear tile selection on every open palette when switching to object placement
            for palette in self.tile_palettes:
                palette.clear_selection()
            self._active_tile_palette = None
            self.update_status(self.tr("Selected '{0}' - Click in room to place").format(object_name))
        else:
            self.update_status(self.tr("No object selected"))

    def _create_tile_palette(self, title):
        """Create a TilePaletteDialog, wire its signals, register it. Caller is responsible for show()."""
        palette = TilePaletteDialog(self)
        palette.setWindowTitle(title)
        palette.tile_selected.connect(self.on_tile_selected)
        palette.selection_cleared.connect(self.on_tile_cleared)
        palette.background_metadata_changed.connect(self.on_background_metadata_changed)
        palette.visibility_changed.connect(self._recompute_tile_palette_dim)
        self.tile_palettes.append(palette)
        return palette

    def _recompute_tile_palette_dim(self, *_args):
        """Decide whether to dim room instances.

        Dim is ON when any palette is the active foreground window, OR when the user is
        mid tile-placement gesture — i.e. a palette is open and the canvas has focus (the
        click that focused the canvas came from a tile-placement gesture). Otherwise OFF.
        Extra positional args are ignored so this can serve QApplication.focusChanged
        (old, new) and the palette's visibility_changed (bool) without separate slots.
        """
        any_open = any(p.isVisible() for p in self.tile_palettes)
        if not any_open:
            self.room_canvas.set_tile_palette_active(False)
            return
        any_active = any(p.isActiveWindow() for p in self.tile_palettes)
        canvas_focused = self.room_canvas.hasFocus()
        self.room_canvas.set_tile_palette_active(any_active or canvas_focused)

    def open_tile_palette(self):
        """Show/raise the primary tile palette dialog"""
        self.tile_palette.show()
        self.tile_palette.raise_()
        self.tile_palette.activateWindow()

    def open_additional_tile_palette(self):
        """Create and show an additional tile palette, up to MAX_TILE_PALETTES"""
        if len(self.tile_palettes) >= self.MAX_TILE_PALETTES:
            self.update_status(self.tr("Tile palette limit reached ({0})").format(self.MAX_TILE_PALETTES), 4000)
            return
        title = self.tr("Tile Palette {0}").format(len(self.tile_palettes) + 1)
        palette = self._create_tile_palette(title)
        # Propagate project info from the primary palette so the new one is immediately usable
        primary = self.tile_palettes[0]
        if primary.project_path is not None:
            palette.set_project_info(primary.project_path, primary.project_data)
        palette.show()
        palette.raise_()
        palette.activateWindow()

    def on_background_metadata_changed(self, bg_name, bg_data):
        """Persist tilesheet grid edits made in the tile palette.

        Walks up to the IDE window, routes through project_manager.update_asset
        so the background lands in assets_cache and mark_dirty fires."""
        parent = self.parent()
        while parent and not hasattr(parent, 'project_manager'):
            parent = parent.parent()
        if parent and getattr(parent, 'project_manager', None):
            parent.project_manager.update_asset('backgrounds', bg_name, bg_data)

    def on_tile_selected(self, tile_info):
        """Handle tile selection from any tile palette; the emitting palette becomes active."""
        sender = self.sender()
        if sender in self.tile_palettes:
            self._active_tile_palette = sender
        self.room_canvas.set_current_tile(tile_info)
        # Clear object selection when selecting a tile
        self.object_palette.clear_selection()
        self.update_status(self.tr("Tile selected - Click in room to paint"))

    def on_tile_cleared(self):
        """Handle a palette's selection_cleared. Only affects placement if the cleared palette is the active one."""
        sender = self.sender()
        if sender is not None and sender is not self._active_tile_palette:
            # Another palette cleared its highlight; the active palette's tile remains the placement tile
            return
        self.room_canvas.clear_tile_mode()
        self._active_tile_palette = None
        self.update_status(self.tr("Tile mode cleared"))

    def on_instance_selected(self, instance):
        """Handle instance selection in canvas"""
        self.instance_properties.set_instance(instance)

        # Get selection count
        selection_count = self.room_canvas.get_selected_count()

        # Enable/disable edit buttons based on selection
        has_selection = selection_count > 0
        self.cut_action.setEnabled(has_selection)
        self.copy_action.setEnabled(has_selection)
        self.duplicate_action.setEnabled(has_selection)

        if selection_count > 0:
            if selection_count == 1:
                pile = self.room_canvas.last_click_pile
                if instance in pile and len(pile) > 1:
                    self.update_status(self.tr(
                        "Selected {0} at ({1}, {2}) -- {3} objects stacked here, click again to cycle ({4}/{5})"
                    ).format(instance.object_name, instance.x, instance.y,
                             len(pile), pile.index(instance) + 1, len(pile)), timeout=6000)
                else:
                    self.update_status(self.tr("Selected {0} at ({1}, {2})").format(instance.object_name, instance.x, instance.y))
            else:
                self.update_status(self.tr("Selected {0} instances").format(selection_count))
        else:
            self.update_status(self.tr("No instance selected"))

    def on_instance_moved(self, instance):
        """Handle instance movement"""
        self.mark_modified()
        self.instance_properties.set_instance(instance)
        self.update_status(self.tr("Moved {0} to ({1}, {2})").format(instance.object_name, instance.x, instance.y))

    def on_instance_added(self, instance):
        """Handle instance addition"""
        self.mark_modified()
        self.update_status(self.tr("Added {0} at ({1}, {2})").format(instance.object_name, instance.x, instance.y))

    def on_instance_property_changed(self, instance, property_name, value):
        """Handle instance property change"""
        if property_name == "delete":
            self.room_canvas.remove_instance(instance)
            self.instance_properties.set_instance(None)
            self.update_status(self.tr("Deleted {0} instance").format(instance.object_name))
        else:
            self.update_status(self.tr("Updated {0} {1}: {2}").format(instance.object_name, property_name, value))

        self.mark_modified()
        self.room_canvas.update()

    def mark_modified(self):
        """Mark the room as modified"""
        if not self.is_modified:
            self.is_modified = True
            self.data_modified.emit(self.asset_name)
            self.update_window_title()

    def update_window_title(self):
        """Sync window title with asset name + dirty marker. Drives the
        title bar of the floating window when the editor is detached."""
        title = self.asset_name or "Room"
        if self.is_modified:
            title += " *"
        self.setWindowTitle(title)

    def get_data(self):
        """Get current room data with all required fields"""
        # Use deep copy to ensure returned data is independent
        data = copy.deepcopy(self.current_room_properties)
        data['instances'] = self.room_canvas.get_instances()
        data['tiles'] = self.room_canvas.get_tiles()

        if 'name' not in data:
            data['name'] = self.asset_name

        if 'asset_type' not in data:
            data['asset_type'] = 'room'

        if 'imported' not in data:
            data['imported'] = True

        from datetime import datetime
        data['modified'] = datetime.now().isoformat()

        return data

    def generate_room_preview(self, max_width: int = 200, max_height: int = 150):
        """Render a thumbnail of the room currently being edited.

        Called by the IDE properties panel's Preview frame. Renders the live
        canvas (backgrounds, tiles, instances and foreground layers, using the
        canvas's own project info and sprite cache) so the preview matches the
        room editor exactly — tiles and all — and tracks unsaved edits.
        """
        from PySide6.QtGui import QPixmap
        try:
            return self.room_canvas.render_room_pixmap(max_width, max_height)
        except Exception as e:
            logger.error(f"Error generating room preview: {e}")
            return QPixmap()

    def save(self):
        """Save the room"""
        self._saving = True
        try:
            self.update_status(self.tr("Saving room..."))
            data = self.get_data()
            self.save_requested.emit(self.asset_name, data)
            self.is_modified = False
            self.update_window_title()
            self.auto_save_timer.stop()
            self.update_status(self.tr("Room '{0}' saved successfully").format(self.asset_name))

            # Stop the status widget blink timer
            if hasattr(self, 'status_widget'):
                self.status_widget.set_saved()

            return True
        except Exception as e:
            logger.error(f"Error saving room: {e}")
            self.update_status(self.tr("Error saving room: {0}").format(e), 5000)
            QMessageBox.critical(self, self.tr("Save Error"), self.tr("Failed to save room:\n{0}").format(e))
            return False
        finally:
            self._saving = False

    def update_room_property_from_ide(self, property_name, value):
        """Update room property from IDE properties panel"""
        logger.debug(f"Room editor updating property: {property_name} = {value}")

        self.current_room_properties[property_name] = value

        self.room_canvas.set_room_properties(
            self.current_room_properties.get('width', 1024),
            self.current_room_properties.get('height', 768),
            self.current_room_properties.get('background_color', '#87CEEB'),
            self.current_room_properties.get('background_image', ''),
            self.current_room_properties.get('tile_horizontal', False),
            self.current_room_properties.get('tile_vertical', False),
            self.current_room_properties.get('bg_hspeed', 0.0),
            self.current_room_properties.get('bg_vspeed', 0.0),
            self.current_room_properties.get('bg_stretch', True),
            self.current_room_properties.get('backgrounds', [])
        )
        logger.debug(f"Canvas updated with new {property_name}: {value}")

        self.mark_modified()

    def undo(self):
        """Undo last action"""
        if hasattr(self.room_canvas, 'undo_stack'):
            self.room_canvas.undo_stack.undo()
            self.mark_modified()
            self.update_status(self.tr("Undo"))

    def redo(self):
        """Redo last undone action"""
        if hasattr(self.room_canvas, 'undo_stack'):
            self.room_canvas.undo_stack.redo()
            self.mark_modified()
            self.update_status(self.tr("Redo"))

    def update_undo_actions(self):
        """Update undo/redo button states"""
        if hasattr(self.room_canvas, 'undo_stack'):
            can_undo = self.room_canvas.undo_stack.canUndo()
            can_redo = self.room_canvas.undo_stack.canRedo()

            self.undo_action.setEnabled(can_undo)
            self.redo_action.setEnabled(can_redo)

            if can_undo:
                undo_text = self.room_canvas.undo_stack.undoText()
                self.undo_action.setText(self.tr("↶ Undo: {0}").format(undo_text))
            else:
                self.undo_action.setText(self.tr("↶ Undo"))

            if can_redo:
                redo_text = self.room_canvas.undo_stack.redoText()
                self.redo_action.setText(self.tr("↷ Redo: {0}").format(redo_text))
            else:
                self.redo_action.setText(self.tr("↷ Redo"))

    def cut_instance(self):
        """Cut selected instance(s)"""
        if hasattr(self.room_canvas, 'cut_selected_instances'):
            # Capture the count BEFORE the cut empties the selection, otherwise
            # the status always reported "Cut 0 instance(s)".
            count = self.room_canvas.get_selected_count()
            if self.room_canvas.cut_selected_instances():
                self.paste_action.setEnabled(True)
                self.mark_modified()
                self.update_status(self.tr("Cut {0} instance(s) to clipboard").format(count))

    def copy_instance(self):
        """Copy selected instance(s)"""
        if hasattr(self.room_canvas, 'copy_selected_instances'):
            if self.room_canvas.copy_selected_instances():
                self.paste_action.setEnabled(True)
                count = self.room_canvas.get_selected_count()
                self.update_status(self.tr("Copied {0} instance(s) to clipboard").format(count))

    def paste_instance(self):
        """Paste instance(s) from clipboard"""
        if hasattr(self.room_canvas, 'paste_instances'):
            # Get count before pasting
            clipboard_count = len(self.room_canvas.clipboard_instances)

            if self.room_canvas.paste_instances():
                self.mark_modified()
                if clipboard_count == 1:
                    self.update_status(self.tr("Instance pasted"))
                else:
                    self.update_status(self.tr("Pasted {0} instances").format(clipboard_count))

    def duplicate_instance(self):
        """Duplicate selected instance(s)"""
        if hasattr(self.room_canvas, 'duplicate_selected_instances'):
            if self.room_canvas.duplicate_selected_instances():
                self.mark_modified()
                count = self.room_canvas.get_selected_count()
                self.update_status(self.tr("Duplicated {0} instance(s)").format(count))
