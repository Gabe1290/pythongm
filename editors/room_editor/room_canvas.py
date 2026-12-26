#!/usr/bin/env python3
"""
Room Canvas widget for Room Editor
Handles drawing and interaction with room instances
"""

from pathlib import Path
from PySide6.QtWidgets import QWidget, QToolTip
from PySide6.QtCore import Qt, Signal, QRect, QPoint, QEvent
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QUndoStack

from editors.room_undo_commands import (
    AddInstanceCommand, RemoveInstanceCommand, MoveInstanceCommand,
    BatchAddInstancesCommand, BatchRemoveInstancesCommand,
    AddTileCommand, BatchAddTilesCommand, BatchRemoveTilesCommand
)
from .object_instance import ObjectInstance
from .object_render import (
    object_color, draw_object_placeholder, load_image_asset,
    create_default_sprite as _shared_default_sprite,
    resolve_object_sprite as _shared_resolve_sprite,
)

from core.logger import get_logger
from core.room_defaults import DEFAULT_ROOM_WIDTH, DEFAULT_ROOM_HEIGHT
logger = get_logger(__name__)


class RoomCanvas(QWidget):
    """Canvas widget for displaying and editing the room"""

    instance_selected = Signal(object)
    instance_moved = Signal(object)
    instance_added = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(64, 64)
        # Accept focus on click so the room editor can detect when the user is mid-canvas-interaction
        # (used by the Tile Palette dimming overlay to stay dim during tile-placement clicks).
        self.setFocusPolicy(Qt.ClickFocus)
        self.room_width = DEFAULT_ROOM_WIDTH
        self.room_height = DEFAULT_ROOM_HEIGHT
        self.background_color = QColor("#87CEEB")

        # Legacy single-background fields (kept for compat)
        self.background_image_name = ''
        self.tile_horizontal = False
        self.tile_vertical = False
        self.bg_hspeed = 0.0
        self.bg_vspeed = 0.0

        # Multi-layer backgrounds (list of 8 dicts)
        self.bg_layers = []

        self.instances = []
        # CHANGED: Support multiple selected instances
        self.selected_instances = []  # List of selected instances
        # Click-to-cycle state (find_instances_at): the topmost-first list of
        # every instance under the LAST regular click, so a repeated click at
        # the same spot can advance to the next one underneath instead of
        # always re-picking the top of the pile. Reset whenever a click
        # lands on a different pile (see mousePressEvent).
        self.last_click_pile = []
        self.dragging = False
        self.drag_offset = QPoint(0, 0)
        self.current_object_type = None
        self.painting_mode = False
        self.last_painted_grid = None
        self.erasing_mode = False

        # Rubber band selection
        self.rubber_band_selecting = False
        self.rubber_band_start = None
        self.rubber_band_rect = None

        # Undo/Redo system
        self.undo_stack = QUndoStack(self)
        self.undo_stack.setUndoLimit(200)
        self.painted_instances = []
        self.erased_instances = []
        self.move_start_positions = {}  # Dict of instance -> (old_x, old_y)

        # Instance preview
        self.preview_position = None
        self.show_preview = False

        # Clipboard for copy/paste
        self.clipboard_instances = []
        self.last_mouse_pos = QPoint(0, 0)

        self.grid_enabled = True
        self.grid_size = 32
        self.snap_to_grid = True

        # Tile layer
        self.tiles = []  # List of tile dicts
        self.tile_painting_mode = False
        self.tile_erasing_mode = False
        self.current_tile_info = None  # Dict with background_name, tile_x, tile_y, width, height
        self.tile_palette_active = False  # True while the Tile Palette window is visible; dims instances
        self.painted_tiles = []
        self.erased_tiles = []
        self.last_painted_tile_grid = None
        self.tile_pixmap_cache = {}  # (bg_name, tx, ty, w, h) -> QPixmap
        self._tile_layer_dirty = True
        self._tile_layer_cache = None  # Pre-composited tile layer QPixmap

        # Sprite cache and project info
        self.sprite_cache = {}
        self.origin_cache = {}  # object_name -> (origin_x, origin_y)
        self.project_path = None
        self.project_data = None

        self.setMouseTracking(True)

    def set_project_info(self, project_path, project_data):
        """Set project information for sprite loading"""
        self.project_path = Path(project_path) if project_path else None
        self.project_data = project_data
        self.sprite_cache.clear()
        self.origin_cache.clear()
        # tile_pixmap_cache is keyed by (background_name, ...) — i.e. it holds
        # the *previous* project's tile crops, which are dead once the project
        # changes. Its two sibling caches above were cleared here but this one
        # was missed, so it accumulated across project switches. Drop it (and
        # the pre-composited tile layer built from it) on project change too.
        self.tile_pixmap_cache.clear()
        self._tile_layer_cache = None
        self._tile_layer_dirty = True

    def set_room_properties(self, width, height, bg_color, bg_image='', tile_h=False, tile_v=False,
                            bg_hspeed=0.0, bg_vspeed=0.0, bg_stretch=True, bg_layers=None):
        """Set room properties including background"""
        self.room_width = width
        self.room_height = height

        if isinstance(bg_color, str):
            self.background_color = QColor(bg_color)
        else:
            self.background_color = bg_color

        self.background_image_name = bg_image
        self.tile_horizontal = tile_h
        self.tile_vertical = tile_v
        self.bg_hspeed = bg_hspeed
        self.bg_vspeed = bg_vspeed
        self.bg_stretch = bg_stretch
        self.bg_layers = bg_layers or []

        self.setFixedSize(width, height)
        self.update()

    def set_current_object_type(self, object_name):
        """Set the current object type for placement"""
        self.current_object_type = object_name
        # Clear tile mode when selecting an object
        if object_name:
            self.current_tile_info = None

        if object_name:
            self.show_preview = True
        else:
            self.show_preview = False
            self.preview_position = None

        self.update()

    # ================================================================
    # Tile methods
    # ================================================================

    def set_current_tile(self, tile_info):
        """Set the current tile for placement (clears object mode)"""
        self.current_tile_info = tile_info
        self.current_object_type = None
        self.show_preview = bool(tile_info)
        self.update()

    def clear_tile_mode(self):
        """Exit tile placement mode"""
        self.current_tile_info = None
        self.show_preview = False
        self.preview_position = None
        self.update()

    def _should_dim_instances(self):
        """Whether room instances should render dimmed (20%) in paintEvent.

        The dim keeps tiles under instances visible *while painting tiles*. It
        must stay off when an object is selected for placement, because the
        user is then working with instances and expects them at full opacity —
        even if a Tile Palette window happens to be open or focused.
        """
        return self.tile_palette_active and not self.current_object_type

    def set_tile_palette_active(self, active):
        """Toggle the Tile Palette dimming overlay (instances render at 20% while active)"""
        active = bool(active)
        if self.tile_palette_active == active:
            return
        self.tile_palette_active = active
        self.update()

    def load_tiles(self, tiles_data):
        """Load tiles from data"""
        self.tiles = [dict(t) for t in tiles_data]
        self._tile_layer_dirty = True
        self.update()

    def get_tiles(self):
        """Get all tiles as list of dicts"""
        return [dict(t) for t in self.tiles]

    def find_tile_at(self, pos):
        """Find a tile at the given position"""
        px, py = pos.x(), pos.y()
        for tile in reversed(self.tiles):
            tx, ty = tile['x'], tile['y']
            tw, th = tile['width'], tile['height']
            if tx <= px < tx + tw and ty <= py < ty + th:
                return tile
        return None

    def get_tile_pixmap(self, tile):
        """Get a cropped QPixmap for a tile from cache"""
        key = (tile['background_name'], tile['tile_x'], tile['tile_y'],
               tile['width'], tile['height'])

        if key in self.tile_pixmap_cache:
            return self.tile_pixmap_cache[key]

        # Load the background image
        bg_pixmap = self.load_background_image(tile['background_name'])
        if not bg_pixmap or bg_pixmap.isNull():
            return None

        # Crop the tile region
        cropped = bg_pixmap.copy(tile['tile_x'], tile['tile_y'],
                                 tile['width'], tile['height'])
        if not cropped.isNull():
            self.tile_pixmap_cache[key] = cropped
            return cropped
        return None

    def draw_tiles(self, painter):
        """Draw all tiles (uses pre-composited cache for performance)"""
        if not self.tiles:
            return

        if self._tile_layer_dirty or self._tile_layer_cache is None:
            self._recomposite_tile_layer()
            self._tile_layer_dirty = False

        if self._tile_layer_cache and not self._tile_layer_cache.isNull():
            painter.drawPixmap(0, 0, self._tile_layer_cache)

    def _recomposite_tile_layer(self):
        """Pre-composite all tiles into a single pixmap"""
        self._tile_layer_cache = QPixmap(self.room_width, self.room_height)
        self._tile_layer_cache.fill(Qt.transparent)

        p = QPainter(self._tile_layer_cache)
        # Sort by depth descending (higher depth = behind)
        sorted_tiles = sorted(self.tiles, key=lambda t: t.get('depth', 1000000), reverse=True)
        for tile in sorted_tiles:
            tile_pix = self.get_tile_pixmap(tile)
            if tile_pix:
                p.drawPixmap(tile['x'], tile['y'], tile_pix)
        p.end()

    def draw_tile_preview(self, painter):
        """Draw a semi-transparent preview of the tile being placed"""
        if not self.preview_position or not self.current_tile_info:
            return

        tile_w = self.current_tile_info['width']
        tile_h = self.current_tile_info['height']

        # Snap to tile grid
        snapped_pos = self._snap_to_tile_grid(self.preview_position)

        tile_pix = self.get_tile_pixmap(self.current_tile_info)
        painter.setOpacity(0.5)
        if tile_pix:
            painter.drawPixmap(snapped_pos.x(), snapped_pos.y(), tile_pix)
        else:
            painter.fillRect(snapped_pos.x(), snapped_pos.y(), tile_w, tile_h,
                           QColor(128, 128, 255, 128))
        painter.setOpacity(1.0)

        # Outline
        painter.setPen(QPen(QColor("#00FF00"), 2, Qt.DashLine))
        painter.drawRect(snapped_pos.x(), snapped_pos.y(), tile_w, tile_h)

    def _snap_to_tile_grid(self, pos):
        """Snap position to tile-sized grid"""
        if not self.current_tile_info:
            return self.snap_to_grid_pos(pos)

        tw = self.current_tile_info['width']
        th = self.current_tile_info['height']
        x = int(pos.x() // tw) * tw
        y = int(pos.y() // th) * th
        return QPoint(x, y)

    def add_instance(self, instance, use_undo=True):
        """Add an object instance to the room"""
        if use_undo:
            command = AddInstanceCommand(self, instance, f"Add {instance.object_name}")
            self.undo_stack.push(command)
        else:
            self.instances.append(instance)
            self.instance_added.emit(instance)
            self.update()

    def remove_instance(self, instance, use_undo=True):
        """Remove an object instance from the room"""
        if instance not in self.instances:
            logger.debug(f"Instance {instance.object_name} not in instances list")
            return

        if use_undo:
            command = RemoveInstanceCommand(self, instance, f"Delete {instance.object_name}")
            self.undo_stack.push(command)
        else:
            if instance in self.instances:
                self.instances.remove(instance)
            # Remove from selection if selected
            if instance in self.selected_instances:
                self.selected_instances.remove(instance)
            self.update()

    def remove_instances(self, instances, use_undo=True):
        """Remove multiple instances at once"""
        logger.debug(f"remove_instances called with {len(instances)} instances, use_undo={use_undo}")

        if not instances:
            logger.debug("No instances to remove")
            return

        # Make a copy of the list to avoid modification during iteration
        instances_to_remove = list(instances)

        # Verify all instances exist before proceeding
        valid_instances = [inst for inst in instances_to_remove if inst in self.instances]

        if not valid_instances:
            logger.debug("No valid instances found to remove")
            return

        if use_undo:
            if len(valid_instances) > 1:
                logger.debug(f"Creating BatchRemoveInstancesCommand for {len(valid_instances)} instances")
                command = BatchRemoveInstancesCommand(self, valid_instances)
                self.undo_stack.push(command)
            else:
                logger.debug("Creating RemoveInstanceCommand for 1 instance")
                command = RemoveInstanceCommand(self, valid_instances[0])
                self.undo_stack.push(command)
        else:
            logger.debug(f"Removing {len(valid_instances)} instances directly (no undo)")
            for instance in valid_instances:
                if instance in self.instances:
                    self.instances.remove(instance)
                if instance in self.selected_instances:
                    self.selected_instances.remove(instance)
            self.update()

    def clear_instances(self):
        """Clear all instances (undoable)."""
        if not self.instances:
            return
        # Route through the undo stack so Ctrl+Z reverts Clear All and the
        # stack can't replay stale Add/Remove history into the cleared room.
        command = BatchRemoveInstancesCommand(self, list(self.instances),
                                              description="Clear All Instances")
        self.undo_stack.push(command)
        self.update()

    def get_instances(self):
        """Get all instances as dictionaries"""
        return [instance.to_dict() for instance in self.instances]

    def load_instances(self, instances_data):
        """Load instances from data"""
        self.instances.clear()
        for instance_data in instances_data:
            instance = ObjectInstance.from_dict(instance_data)
            self.instances.append(instance)
        self.update()

    def snap_to_grid_pos(self, pos):
        """Snap position to grid - places object in the grid cell where clicked"""
        if self.snap_to_grid and self.grid_enabled:
            grid_x = int(pos.x() // self.grid_size)
            grid_y = int(pos.y() // self.grid_size)
            x = grid_x * self.grid_size
            y = grid_y * self.grid_size
            return QPoint(x, y)
        return pos

    def find_instance_at(self, pos):
        """Find the TOPMOST instance at given position (unchanged behaviour
        for erase/paint callers -- see find_instances_at for the full pile,
        used by click-to-cycle selection)."""
        pile = self.find_instances_at(pos)
        return pile[0] if pile else None

    def find_instances_at(self, pos):
        """Every instance whose footprint contains pos, topmost-drawn first.

        Instances paint in list order (later entries on top), so the
        topmost-first pile is self.instances reversed, filtered to those
        actually containing pos -- same ordering find_instance_at always
        used, just not stopping at the first match.
        """
        return [instance for instance in reversed(self.instances)
                if self._instance_footprint(instance).contains(pos)]

    def _instance_footprint(self, instance):
        """The instance's drawn footprint as a QRect, accounting for scale.

        draw_instance scales the sprite about its origin, as the game does
        (runtime/instance.py render), so the footprint is the scaled picture
        placed about (x, y). Hit-testing/selection previously used the unscaled
        size, leaving scaled instances clickable only over their top-left
        quarter (L12). Rotation is still approximated by the axis-aligned box.
        """
        width = getattr(instance, '_sprite_width', 32)
        height = getattr(instance, '_sprite_height', 32)
        ox = getattr(instance, '_origin_x', 0)
        oy = getattr(instance, '_origin_y', 0)
        scale_x = getattr(instance, 'scale_x', 1.0) or 1.0
        scale_y = getattr(instance, 'scale_y', 1.0) or 1.0
        # abs() so a negative scale (horizontal/vertical flip) yields a
        # normalized positive-extent rect; a negative-width QRect breaks
        # contains()/intersects() and the selection highlight, leaving flipped
        # instances unclickable (L12).
        if scale_x == 1.0 and scale_y == 1.0:
            return QRect(instance.x - ox, instance.y - oy, width, height)
        # The scaled picture about the origin (docs/FOLLOWUPS_2026-12-26_PLAN.md
        # A5), the same extent the game draws: a negative scale mirrors it to
        # the other side of the origin.
        left = min(-ox * scale_x, (width - ox) * scale_x)
        top = min(-oy * scale_y, (height - oy) * scale_y)
        return QRect(int(instance.x + left), int(instance.y + top),
                     round(width * abs(scale_x)), round(height * abs(scale_y)))

    def hover_tooltip_at(self, pos):
        """The hover tooltip for pos: (text, rect) or None.

        text names the object under the mouse; when several instances are
        stacked there (raycast levels stack invisible markers on walls and
        steps), every name is listed, topmost first. rect is the topmost
        instance's footprint, so the tip closes when the mouse leaves it.
        Nothing is shown while a drag, paint, erase or rubber-band gesture
        is in progress.
        """
        if (self.dragging or self.painting_mode or self.erasing_mode
                or self.rubber_band_selecting or self.tile_painting_mode
                or self.tile_erasing_mode):
            return None
        pile = self.find_instances_at(pos)
        if not pile:
            return None
        text = "\n".join(str(inst.object_name) for inst in pile)
        return text, self._instance_footprint(pile[0])

    def event(self, event):
        """Show the hovered object's name as a tooltip."""
        if event.type() == QEvent.ToolTip:
            tip = self.hover_tooltip_at(event.pos())
            if tip is None:
                QToolTip.hideText()
                event.ignore()
            else:
                text, rect = tip
                QToolTip.showText(event.globalPos(), text, self, rect)
            return True
        return super().event(event)

    def find_instances_in_rect(self, rect):
        """Find all instances within a rectangle"""
        found_instances = []
        for instance in self.instances:
            # Check if rectangles intersect
            if rect.intersects(self._instance_footprint(instance)):
                found_instances.append(instance)

        return found_instances

    def shift_all_instances(self, dx, dy):
        """Shift all instances by the given x/y offset (undoable)."""
        if not self.instances:
            return
        from editors.room_undo_commands import BatchMoveInstancesCommand
        moved = [(inst, inst.x, inst.y, inst.x + dx, inst.y + dy)
                 for inst in self.instances]
        command = BatchMoveInstancesCommand(self, moved,
                                            description="Shift All Instances")
        self.undo_stack.push(command)
        self.update()



    def get_selected_count(self):
        """Get number of selected instances"""
        return len(self.selected_instances)


    # Copy/Paste/Cut methods

    def copy_selected_instances(self):
        """Copy the selected instances to clipboard"""
        if self.selected_instances:
            self.clipboard_instances = [inst.to_dict() for inst in self.selected_instances]
            logger.debug(f"Copied {len(self.selected_instances)} instance(s) to clipboard")
            return True
        return False

    def paste_instances(self):
        """Paste instances from clipboard at mouse position"""
        if not self.clipboard_instances:
            logger.debug("Clipboard is empty")
            return False

        paste_pos = self.snap_to_grid_pos(self.last_mouse_pos)
        first_instance_data = self.clipboard_instances[0]
        # Account for origin: stored position = visual + origin
        first_ox, first_oy = self.get_sprite_origin(first_instance_data['object_name'])
        offset_x = (paste_pos.x() + first_ox) - first_instance_data['x']
        offset_y = (paste_pos.y() + first_oy) - first_instance_data['y']

        pasted_instances = []
        for instance_data in self.clipboard_instances:
            new_instance = ObjectInstance(
                instance_data['object_name'],
                instance_data['x'] + offset_x,
                instance_data['y'] + offset_y
            )
            new_instance.rotation = instance_data.get('rotation', 0)
            new_instance.scale_x = instance_data.get('scale_x', 1.0)
            new_instance.scale_y = instance_data.get('scale_y', 1.0)
            new_instance.visible = instance_data.get('visible', True)

            pasted_instances.append(new_instance)
            self.instances.append(new_instance)

        if len(pasted_instances) == 1:
            command = AddInstanceCommand(self, pasted_instances[0], f"Paste {pasted_instances[0].object_name}", already_added=True)
        else:
            command = BatchAddInstancesCommand(self, pasted_instances, "Paste Instances", already_added=True)

        self.undo_stack.push(command)

        if pasted_instances:
            # Select the pasted instances. The canvas tracks selection in
            # `selected_instances` (plural); the old `selected_instance` was a
            # dead attribute, so pasted items weren't selected and Delete hit the
            # previous selection. Mirror duplicate_selected_instances().
            self.selected_instances = list(pasted_instances)
            self.instance_selected.emit(self.selected_instances[0])

        self.update()
        logger.debug(f"Pasted {len(pasted_instances)} instance(s)")
        return True


    def cut_selected_instances(self):
        """Cut the selected instances (copy + delete)"""
        if not self.selected_instances:
            logger.debug("No instances selected to cut")
            return False

        self.clipboard_instances = [inst.to_dict() for inst in self.selected_instances]
        instances_to_cut = self.selected_instances.copy()

        if len(instances_to_cut) > 1:
            command = BatchRemoveInstancesCommand(self, instances_to_cut)
        else:
            command = RemoveInstanceCommand(self, instances_to_cut[0], f"Cut {instances_to_cut[0].object_name}")

        self.undo_stack.push(command)
        logger.debug(f"Cut {len(instances_to_cut)} instance(s) to clipboard")
        return True



    def duplicate_selected_instances(self):
        """Duplicate the selected instances (copy + paste at offset)"""
        if not self.selected_instances:
            logger.debug("No instances selected to duplicate")
            return False

        # Use a local buffer, NOT self.clipboard_instances — Duplicate must not
        # clobber whatever the user previously copied with Ctrl+C/Ctrl+X (L13).
        source_instances = [inst.to_dict() for inst in self.selected_instances]
        offset_x = self.grid_size
        offset_y = self.grid_size

        duplicated_instances = []
        for instance_data in source_instances:
            new_instance = ObjectInstance(
                instance_data['object_name'],
                instance_data['x'] + offset_x,
                instance_data['y'] + offset_y
            )
            new_instance.rotation = instance_data.get('rotation', 0)
            new_instance.scale_x = instance_data.get('scale_x', 1.0)
            new_instance.scale_y = instance_data.get('scale_y', 1.0)
            new_instance.visible = instance_data.get('visible', True)

            duplicated_instances.append(new_instance)
            self.instances.append(new_instance)

        if len(duplicated_instances) > 1:
            command = BatchAddInstancesCommand(self, duplicated_instances, "Duplicate Instances", already_added=True)
        else:
            command = AddInstanceCommand(self, duplicated_instances[0], f"Duplicate {duplicated_instances[0].object_name}", already_added=True)

        self.undo_stack.push(command)

        # Select the duplicated instances
        self.selected_instances = duplicated_instances
        self.instance_selected.emit(self.selected_instances[0] if self.selected_instances else None)

        self.update()
        logger.debug(f"Duplicated {len(duplicated_instances)} instance(s)")
        return True

    # Paint event and drawing methods
    def paintEvent(self, event):
        """Paint the room canvas"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        self.draw_background(painter)

        # Draw tile layer (behind instances)
        self.draw_tiles(painter)

        if self.grid_enabled:
            self.draw_grid(painter)

        painter.setPen(QPen(QColor("#333333"), 2))
        painter.drawRect(0, 0, self.room_width, self.room_height)

        dim_instances = self._should_dim_instances()
        if dim_instances:
            painter.setOpacity(0.2)
        for instance in self.instances:
            self.draw_instance(painter, instance)
        if dim_instances:
            painter.setOpacity(1.0)

        # Foreground background layers (on top of instances)
        self.draw_foregrounds(painter)

        # Highlight all selected instances
        for instance in self.selected_instances:
            self.draw_selection(painter, instance)

        # Draw rubber band selection rectangle
        if self.rubber_band_selecting and self.rubber_band_rect:
            painter.setPen(QPen(QColor("#0080FF"), 2, Qt.DashLine))
            painter.setBrush(QBrush(QColor(0, 128, 255, 50)))
            painter.drawRect(self.rubber_band_rect)

        if self.show_preview and self.preview_position and self.current_object_type:
            self.draw_instance_preview(painter)

        if self.show_preview and self.preview_position and self.current_tile_info:
            self.draw_tile_preview(painter)

    def render_room_pixmap(self, max_width=200, max_height=150):
        """Render the room exactly as the editor displays it, scaled to fit.

        Reuses the same draw helpers as paintEvent — background (incl.
        multi-layer/tiled backgrounds), the tile layer, instances (with
        their real sprites and transforms) and foreground layers — so the
        result is a faithful thumbnail of the room, tiles and all. Skips
        editor-only chrome: grid, selection handles, rubber band, the
        placement ghost, and the tile-palette dim overlay.

        Used by the IDE properties panel's Preview frame.
        """
        room_w = max(1, self.room_width)
        room_h = max(1, self.room_height)
        scale = min(max_width / room_w, max_height / room_h)
        preview_w = max(1, int(room_w * scale))
        preview_h = max(1, int(room_h * scale))

        pixmap = QPixmap(preview_w, preview_h)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.scale(scale, scale)

        # Same layering as paintEvent, minus editor chrome.
        self.draw_background(painter)
        self.draw_tiles(painter)
        for instance in self.instances:
            self.draw_instance(painter, instance)
        self.draw_foregrounds(painter)

        # Room border (kept crisp at 2px regardless of scale, like the canvas).
        painter.setPen(QPen(QColor("#333333"), 2 / scale))
        painter.drawRect(0, 0, self.room_width, self.room_height)

        painter.end()
        return pixmap

    def draw_background(self, painter):
        """Draw room background (color and/or multi-layer images)"""
        painter.fillRect(0, 0, self.room_width, self.room_height, self.background_color)

        # Use multi-layer backgrounds if available, else fall back to legacy single bg
        if self.bg_layers:
            for layer in self.bg_layers:
                if not layer.get('visible') or layer.get('foreground'):
                    continue
                self._draw_bg_layer(painter, layer)
        elif self.background_image_name:
            # Legacy single-background rendering
            self._draw_bg_layer(painter, {
                'background_image': self.background_image_name,
                'tile_h': self.tile_horizontal,
                'tile_v': self.tile_vertical,
                'hspeed': self.bg_hspeed,
                'vspeed': self.bg_vspeed,
                'stretch': getattr(self, 'bg_stretch', True),
                'x': 0, 'y': 0,
            })

    def draw_foregrounds(self, painter):
        """Draw foreground background layers (on top of instances)"""
        if not self.bg_layers:
            return
        for layer in self.bg_layers:
            if layer.get('visible') and layer.get('foreground'):
                self._draw_bg_layer(painter, layer)

    def _draw_bg_layer(self, painter, layer):
        """Draw a single background layer"""
        img_name = layer.get('background_image', '')
        if not img_name:
            return

        bg_pixmap = self.load_background_image(img_name)
        if not bg_pixmap or bg_pixmap.isNull():
            return

        lx = layer.get('x', 0)
        ly = layer.get('y', 0)
        do_tile_h = layer.get('tile_h', False) or layer.get('hspeed', 0.0) != 0.0
        do_tile_v = layer.get('tile_v', False) or layer.get('vspeed', 0.0) != 0.0

        if do_tile_h or do_tile_v:
            img_width = bg_pixmap.width()
            img_height = bg_pixmap.height()
            # Mirrors the runtime's GameRoom._render_bg_layers: wrap to
            # [0, img_width)/[0, img_height) then step one tile back, so the
            # first tile starts behind the room's left/top edge instead of
            # at (lx, ly) -- the old xt/yt loop started exactly at (lx, ly)
            # and only ever stepped forward, so any nonzero offset left a
            # permanent gap along the left/top edge that the runtime (which
            # does pre-roll) never showed, making the editor preview and the
            # actual game disagree for every tiled-layer offset.
            start_x = (lx % img_width) - img_width if do_tile_h else lx
            start_y = (ly % img_height) - img_height if do_tile_v else ly
            step_x = img_width if do_tile_h else self.room_width
            step_y = img_height if do_tile_v else self.room_height
            x = start_x
            while x < self.room_width:
                y = start_y
                while y < self.room_height:
                    painter.drawPixmap(x, y, bg_pixmap)
                    y += step_y
                x += step_x
        else:
            if layer.get('stretch', False):
                painter.drawPixmap(lx, ly, self.room_width, self.room_height, bg_pixmap)
            else:
                painter.drawPixmap(lx, ly, bg_pixmap)

    def load_background_image(self, image_name):
        """Load background image from project (shared object_render loader)."""
        return load_image_asset(self.project_data, self.project_path,
                                image_name, self.sprite_cache,
                                image_name, logger.error)

    def draw_grid(self, painter):
        """Draw the grid"""
        painter.setPen(QPen(QColor("#CCCCCC"), 1))

        for x in range(0, self.room_width + 1, self.grid_size):
            painter.drawLine(x, 0, x, self.room_height)

        for y in range(0, self.room_height + 1, self.grid_size):
            painter.drawLine(0, y, self.room_width, y)

    def draw_instance(self, painter, instance):
        """Draw an object instance using its sprite with rotation and scale"""
        sprite = self.load_object_sprite(instance.object_name)

        # Get sprite origin to calculate draw position (matching runtime behavior)
        ox, oy = self.get_sprite_origin(instance.object_name)
        draw_x = instance.x - ox
        draw_y = instance.y - oy

        # Get dimensions
        if sprite and not sprite.isNull():
            width = sprite.width()
            height = sprite.height()
        else:
            width = 32
            height = 32

        # Store dimensions for selection
        instance._sprite_width = width
        instance._sprite_height = height
        instance._origin_x = ox
        instance._origin_y = oy

        # Apply transformations
        painter.save()  # Save current state

        # Get transformation properties (with defaults)
        rotation = getattr(instance, 'rotation', 0)
        scale_x = getattr(instance, 'scale_x', 1.0)
        scale_y = getattr(instance, 'scale_y', 1.0)

        # Only apply transformations if needed (optimization)
        if rotation != 0 or scale_x != 1.0 or scale_y != 1.0:
            # Turn and scale about the instance's origin, as the game draws it
            # (docs/FOLLOWUPS_2026-12-26_PLAN.md A5); a negative scale mirrors.
            painter.translate(instance.x, instance.y)

            # Apply rotation
            if rotation != 0:
                painter.rotate(rotation)

            # Apply scale
            if scale_x != 1.0 or scale_y != 1.0:
                painter.scale(scale_x, scale_y)

            # The picture's top-left sits at -origin from the origin.
            if sprite and not sprite.isNull():
                painter.drawPixmap(-ox, -oy, sprite)
            else:
                draw_object_placeholder(painter, instance.object_name, -ox, -oy, width, height)
        else:
            # No transformation needed - draw normally
            if sprite and not sprite.isNull():
                sprite_rect = QRect(draw_x, draw_y, width, height)
                painter.drawPixmap(sprite_rect, sprite)
            else:
                draw_object_placeholder(painter, instance.object_name, draw_x, draw_y, width, height)

        painter.restore()  # Restore previous state

    def draw_selection(self, painter, instance):
        """Draw selection highlight around instance"""
        # Outline the scaled footprint so the highlight matches the drawn
        # sprite for scaled instances (L12).
        fp = self._instance_footprint(instance)
        draw_x, draw_y = fp.x(), fp.y()
        width, height = fp.width(), fp.height()

        painter.setPen(QPen(QColor("#FF0000"), 2))
        painter.drawRect(draw_x - 2, draw_y - 2, width + 4, height + 4)

        handle_size = 6
        painter.fillRect(draw_x - 3, draw_y - 3, handle_size, handle_size, QColor("#FF0000"))
        painter.fillRect(draw_x + width - 3, draw_y - 3, handle_size, handle_size, QColor("#FF0000"))
        painter.fillRect(draw_x - 3, draw_y + height - 3, handle_size, handle_size, QColor("#FF0000"))
        painter.fillRect(draw_x + width - 3, draw_y + height - 3, handle_size, handle_size, QColor("#FF0000"))

    def draw_instance_preview(self, painter):
        """Draw a semi-transparent preview of the object being placed"""
        if not self.preview_position or not self.current_object_type:
            return

        snapped_pos = self.snap_to_grid_pos(self.preview_position)
        sprite = self.load_object_sprite(self.current_object_type)

        painter.setOpacity(0.5)

        # Preview draws at the grid cell (visual position), same as runtime
        if sprite and not sprite.isNull():
            sprite_rect = QRect(snapped_pos.x(), snapped_pos.y(), sprite.width(), sprite.height())
            painter.drawPixmap(sprite_rect, sprite)
        else:
            draw_object_placeholder(painter, self.current_object_type, snapped_pos.x(), snapped_pos.y(), 32, 32)

        painter.setOpacity(1.0)
        painter.setPen(QPen(QColor("#00FF00"), 2, Qt.DashLine))
        painter.drawRect(snapped_pos.x(), snapped_pos.y(), self.grid_size, self.grid_size)
        painter.setOpacity(1.0)

    def load_object_sprite(self, object_name):
        """Load sprite for an object (first frame, ≤64px, default fallback).

        Delegates to the shared room-editor resolver so the editor canvas
        and the room-preview thumbnails resolve sprites identically.
        """
        return _shared_resolve_sprite(self.project_data, self.project_path,
                                      object_name, self.sprite_cache)

    def get_sprite_origin(self, object_name):
        """Get (origin_x, origin_y) for an object's sprite. Returns (0, 0) if unknown."""
        if object_name in self.origin_cache:
            return self.origin_cache[object_name]

        origin = (0, 0)
        try:
            if self.project_data:
                objects = self.project_data.get('assets', {}).get('objects', {})
                if object_name in objects:
                    sprite_name = objects[object_name].get('sprite', '')
                    if sprite_name:
                        sprites = self.project_data.get('assets', {}).get('sprites', {})
                        if sprite_name in sprites:
                            sprite_data = sprites[sprite_name]
                            origin = (
                                sprite_data.get('origin_x', 0),
                                sprite_data.get('origin_y', 0),
                            )
        except Exception as e:
            logger.error(f"Error getting sprite origin for {object_name}: {e}")

        self.origin_cache[object_name] = origin
        return origin


    def create_default_sprite(self, object_name):
        """Create a default sprite for objects without sprites (shared object_render)."""
        return _shared_default_sprite(object_name)

    def get_object_color(self, object_name):
        """Get a color for an object type (delegates to shared object_render)."""
        return object_color(object_name)

    # Mouse event handlers
    def mousePressEvent(self, event):
        """Handle mouse press"""
        if event.button() == Qt.RightButton:
            pos = event.position().toPoint()

            # Tile erasing mode
            if self.current_tile_info:
                self.erased_tiles = []
                tile = self.find_tile_at(pos)
                if tile:
                    self.erased_tiles.append(tile)
                    self.tiles.remove(tile)
                    self._tile_layer_dirty = True
                    self.update()
                self.tile_erasing_mode = True
                return

            clicked_instance = self.find_instance_at(pos)

            self.erased_instances = []

            if clicked_instance:
                self.erased_instances.append(clicked_instance)
                self.instances.remove(clicked_instance)
                if clicked_instance in self.selected_instances:
                    self.selected_instances.remove(clicked_instance)
                self.instance_selected.emit(
                    self.selected_instances[0] if self.selected_instances else None
                )
                self.update()

            self.erasing_mode = True
            return

        elif event.button() == Qt.LeftButton:
            pos = event.position().toPoint()

            # Tile painting mode
            if self.current_tile_info:
                snapped_pos = self._snap_to_tile_grid(pos)
                self.show_preview = False

                tw = self.current_tile_info['width']
                th = self.current_tile_info['height']
                grid_key = (snapped_pos.x() // tw, snapped_pos.y() // th)
                self.last_painted_tile_grid = grid_key

                new_tile = {
                    'background_name': self.current_tile_info['background_name'],
                    'x': snapped_pos.x(),
                    'y': snapped_pos.y(),
                    'tile_x': self.current_tile_info['tile_x'],
                    'tile_y': self.current_tile_info['tile_y'],
                    'width': tw,
                    'height': th,
                    'depth': self.current_tile_info.get('depth', 1000000),
                    'layer': self.current_tile_info.get('layer', 0),
                }
                self.painted_tiles = [new_tile]
                self.tiles.append(new_tile)
                self._tile_layer_dirty = True
                self.tile_painting_mode = True
                self.update()
                return

            pile = self.find_instances_at(pos)
            clicked_instance = pile[0] if pile else None

            # Check for Shift key modifier
            shift_pressed = event.modifiers() & Qt.ShiftModifier

            if clicked_instance:
                # Clicking on an existing instance
                if shift_pressed:
                    # Shift+click: toggle selection
                    if clicked_instance in self.selected_instances:
                        self.selected_instances.remove(clicked_instance)
                    else:
                        self.selected_instances.append(clicked_instance)

                    self.instance_selected.emit(
                        self.selected_instances[0] if self.selected_instances else None
                    )

                    # Shift-click builds a multi-selection, not a pile pick --
                    # doesn't participate in click-to-cycle.
                    self.last_click_pile = []
                    # Don't start dragging on Shift+click - only toggle selection
                    # This prevents the jump behavior
                    self.update()
                    return
                else:
                    # Regular click on a pile of 2+ overlapping instances,
                    # repeated at the same spot with the previous pick still
                    # the sole selection: advance to the next instance
                    # underneath instead of re-picking the topmost every
                    # time (piled-up instances, e.g. several room-editor
                    # buttons all placed at (0,0), were otherwise
                    # unreachable below the top one).
                    if (len(pile) > 1 and pile == self.last_click_pile
                            and len(self.selected_instances) == 1
                            and self.selected_instances[0] in pile):
                        idx = (pile.index(self.selected_instances[0]) + 1) % len(pile)
                        clicked_instance = pile[idx]
                    self.last_click_pile = pile

                    # Select only this instance (or keep multi-selection if already selected)
                    if clicked_instance not in self.selected_instances:
                        self.selected_instances.clear()
                        self.selected_instances.append(clicked_instance)
                        self.instance_selected.emit(clicked_instance)

                # Start dragging all selected instances
                self.dragging = True
                # Use visual position (x - origin) for drag offset calculation
                ox = getattr(clicked_instance, '_origin_x', 0)
                oy = getattr(clicked_instance, '_origin_y', 0)
                self.drag_offset = pos - QPoint(clicked_instance.x - ox, clicked_instance.y - oy)

                # Store starting positions for all selected instances
                self.move_start_positions = {
                    inst: (inst.x, inst.y) for inst in self.selected_instances
                }

            elif self.current_object_type:
                # Place new instance and enter painting mode
                snapped_pos = self.snap_to_grid_pos(pos)
                self.show_preview = False

                grid_x = snapped_pos.x() // self.grid_size
                grid_y = snapped_pos.y() // self.grid_size
                self.last_painted_grid = (grid_x, grid_y)

                # Store position as origin point (offset by sprite origin)
                # so runtime renders sprite aligned to the grid cell
                ox, oy = self.get_sprite_origin(self.current_object_type)
                new_instance = ObjectInstance(self.current_object_type, snapped_pos.x() + ox, snapped_pos.y() + oy)
                self.painted_instances = [new_instance]
                self.instances.append(new_instance)

                self.selected_instances = [new_instance]
                self.instance_selected.emit(new_instance)
                self.instance_added.emit(new_instance)
                self.painting_mode = True
                self.update()

            else:
                # Clicking on empty space: start rubber band selection
                if not shift_pressed:
                    self.selected_instances.clear()
                    self.instance_selected.emit(None)

                self.rubber_band_selecting = True
                self.rubber_band_start = pos
                self.rubber_band_rect = QRect(pos, pos)

            self.update()

    def mouseMoveEvent(self, event):
        """Handle mouse move"""
        pos = event.position().toPoint()
        self.last_mouse_pos = pos

        # Tile preview
        if self.current_tile_info and not self.tile_painting_mode and not self.tile_erasing_mode:
            self.preview_position = pos
            self.show_preview = True
            self.update()

        if self.current_object_type and not self.dragging and not self.painting_mode and not self.erasing_mode and not self.rubber_band_selecting:
            self.preview_position = pos
            self.show_preview = True
            self.update()

        if self.dragging and self.selected_instances:
            # Move all selected instances together
            primary_instance = self.selected_instances[0]
            # Snap the visual position to grid
            new_visual_pos = self.snap_to_grid_pos(pos - self.drag_offset)

            # Calculate delta from primary instance's original visual position
            old_primary_pos = self.move_start_positions[primary_instance]
            ox = getattr(primary_instance, '_origin_x', 0)
            oy = getattr(primary_instance, '_origin_y', 0)
            delta_x = new_visual_pos.x() - (old_primary_pos[0] - ox)
            delta_y = new_visual_pos.y() - (old_primary_pos[1] - oy)

            # Move all selected instances by the same delta
            for instance in self.selected_instances:
                old_x, old_y = self.move_start_positions[instance]
                instance.x = max(0, min(old_x + delta_x, self.room_width - 32))
                instance.y = max(0, min(old_y + delta_y, self.room_height - 32))

            if self.selected_instances:
                self.instance_moved.emit(self.selected_instances[0])
            self.update()

        elif self.rubber_band_selecting and self.rubber_band_start:
            # Update rubber band rectangle
            self.rubber_band_rect = QRect(self.rubber_band_start, pos).normalized()
            self.update()

        elif self.painting_mode and self.current_object_type:
            snapped_pos = self.snap_to_grid_pos(pos)
            grid_x = snapped_pos.x() // self.grid_size
            grid_y = snapped_pos.y() // self.grid_size
            current_grid = (grid_x, grid_y)

            if current_grid != self.last_painted_grid:
                self.last_painted_grid = current_grid
                existing_instance = self.find_instance_at(snapped_pos)
                if not existing_instance:
                    ox, oy = self.get_sprite_origin(self.current_object_type)
                    new_instance = ObjectInstance(self.current_object_type, snapped_pos.x() + ox, snapped_pos.y() + oy)
                    self.painted_instances.append(new_instance)
                    self.instances.append(new_instance)
                    self.instance_added.emit(new_instance)
                    self.update()

        elif self.tile_painting_mode and self.current_tile_info:
            snapped_pos = self._snap_to_tile_grid(pos)
            tw = self.current_tile_info['width']
            th = self.current_tile_info['height']
            grid_key = (snapped_pos.x() // tw, snapped_pos.y() // th)

            if grid_key != self.last_painted_tile_grid:
                self.last_painted_tile_grid = grid_key
                new_tile = {
                    'background_name': self.current_tile_info['background_name'],
                    'x': snapped_pos.x(),
                    'y': snapped_pos.y(),
                    'tile_x': self.current_tile_info['tile_x'],
                    'tile_y': self.current_tile_info['tile_y'],
                    'width': tw,
                    'height': th,
                    'depth': self.current_tile_info.get('depth', 1000000),
                    'layer': self.current_tile_info.get('layer', 0),
                }
                self.painted_tiles.append(new_tile)
                self.tiles.append(new_tile)
                self._tile_layer_dirty = True
                self.update()

        elif self.tile_erasing_mode:
            tile = self.find_tile_at(pos)
            if tile and tile not in self.erased_tiles:
                self.erased_tiles.append(tile)
                self.tiles.remove(tile)
                self._tile_layer_dirty = True
                self.update()

        elif self.erasing_mode:
            instance_to_delete = self.find_instance_at(pos)
            if instance_to_delete and instance_to_delete not in self.erased_instances:
                self.erased_instances.append(instance_to_delete)
                self.instances.remove(instance_to_delete)
                if instance_to_delete in self.selected_instances:
                    self.selected_instances.remove(instance_to_delete)
                self.instance_selected.emit(
                    self.selected_instances[0] if self.selected_instances else None
                )
                self.update()

    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        if event.button() == Qt.LeftButton:
            # Handle tile paint batch undo
            if self.tile_painting_mode and self.painted_tiles:
                if len(self.painted_tiles) > 1:
                    command = BatchAddTilesCommand(self, self.painted_tiles, "Paint Tiles", already_added=True)
                    self.undo_stack.push(command)
                elif len(self.painted_tiles) == 1:
                    command = AddTileCommand(self, self.painted_tiles[0], "Add Tile", already_added=True)
                    self.undo_stack.push(command)
                self.painted_tiles = []
                self.tile_painting_mode = False
                self.last_painted_tile_grid = None
                if self.current_tile_info:
                    self.show_preview = True
                self.update()
                return

            # Handle multi-instance move undo
            if self.dragging and self.selected_instances and self.move_start_positions:
                moved_instances = []
                for instance in self.selected_instances:
                    if instance in self.move_start_positions:
                        old_x, old_y = self.move_start_positions[instance]
                        new_x, new_y = instance.x, instance.y

                        if old_x != new_x or old_y != new_y:
                            moved_instances.append((instance, old_x, old_y, new_x, new_y))

                if moved_instances:
                    if len(moved_instances) > 1:
                        # Create batch move command
                        from editors.room_undo_commands import BatchMoveInstancesCommand
                        command = BatchMoveInstancesCommand(self, moved_instances)
                        self.undo_stack.push(command)
                    else:
                        instance, old_x, old_y, new_x, new_y = moved_instances[0]
                        command = MoveInstanceCommand(
                            self, instance, old_x, old_y, new_x, new_y,
                            f"Move {instance.object_name}"
                        )
                        self.undo_stack.push(command)

                self.move_start_positions = {}

            # Handle rubber band selection
            if self.rubber_band_selecting and self.rubber_band_rect:
                selected = self.find_instances_in_rect(self.rubber_band_rect)

                # Add to selection (Shift was held during drag)
                shift_pressed = event.modifiers() & Qt.ShiftModifier
                if not shift_pressed:
                    self.selected_instances = selected
                else:
                    for inst in selected:
                        if inst not in self.selected_instances:
                            self.selected_instances.append(inst)

                self.instance_selected.emit(
                    self.selected_instances[0] if self.selected_instances else None
                )

                self.rubber_band_selecting = False
                self.rubber_band_start = None
                self.rubber_band_rect = None

            # Handle paint batch undo
            if self.painting_mode and self.painted_instances:
                if len(self.painted_instances) > 1:
                    command = BatchAddInstancesCommand(self, self.painted_instances, "Paint Instances", already_added=True)
                    self.undo_stack.push(command)
                elif len(self.painted_instances) == 1:
                    command = AddInstanceCommand(self, self.painted_instances[0], f"Add {self.painted_instances[0].object_name}", already_added=True)
                    self.undo_stack.push(command)

                self.painted_instances = []

            self.dragging = False
            self.painting_mode = False
            self.last_painted_grid = None

            if self.current_object_type:
                self.show_preview = True

        elif event.button() == Qt.RightButton:
            # Handle tile erase batch undo
            if self.tile_erasing_mode and self.erased_tiles:
                command = BatchRemoveTilesCommand(self, self.erased_tiles, "Erase Tiles")
                self.undo_stack.push(command)
                self.erased_tiles = []
                self.tile_erasing_mode = False
                if self.current_tile_info:
                    self.show_preview = True
                self.update()
                return

            # CRITICAL FIX: Only create undo command if instances were actually erased
            if self.erasing_mode and self.erased_instances:
                # Verify instances still exist in the instances list
                valid_erased = [inst for inst in self.erased_instances if inst not in self.instances]

                if valid_erased:
                    if len(valid_erased) > 1:
                        command = BatchRemoveInstancesCommand(self, valid_erased)
                        self.undo_stack.push(command)
                    elif len(valid_erased) == 1:
                        command = RemoveInstanceCommand(self, valid_erased[0])
                        self.undo_stack.push(command)

                self.erased_instances = []

            self.erasing_mode = False

        self.update()

    def leaveEvent(self, event):
        """Handle mouse leaving the canvas"""
        self.show_preview = False
        self.update()

    def enterEvent(self, event):
        """Handle mouse entering the canvas"""
        if self.current_object_type or self.current_tile_info:
            self.show_preview = True

