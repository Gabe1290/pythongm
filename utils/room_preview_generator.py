#!/usr/bin/env python3
"""
Room Preview Generator Utility
Generates preview images for rooms without requiring a full room editor
"""

from pathlib import Path
from typing import Dict, Any, Optional
from PySide6.QtGui import QPainter, QColor, QPen, QPixmap
from PySide6.QtCore import Qt

from editors.room_editor.object_render import (
    draw_object_placeholder, resolve_object_sprite, load_image_asset,
)


class RoomPreviewGenerator:
    """Generates room preview images from room data"""

    def __init__(self, project_path: str, project_data: Dict[str, Any]):
        """
        Initialize the preview generator.

        Args:
            project_path: Path to the project directory
            project_data: Full project data dictionary
        """
        self.project_path = Path(project_path) if project_path else None
        self.project_data = project_data or {}
        self.sprite_cache = {}

    def generate_preview(self, room_data: Dict[str, Any],
                         max_width: int = 200, max_height: int = 150) -> QPixmap:
        """
        Generate a preview image for a room.

        Args:
            room_data: Room data dictionary containing width, height, instances, etc.
            max_width: Maximum width of the preview
            max_height: Maximum height of the preview

        Returns:
            QPixmap containing the room preview
        """
        room_width = room_data.get('width', 800)
        room_height = room_data.get('height', 600)

        # Calculate scale to fit within max dimensions while maintaining aspect ratio
        scale_x = max_width / room_width
        scale_y = max_height / room_height
        scale = min(scale_x, scale_y)

        # Calculate preview dimensions
        preview_width = int(room_width * scale)
        preview_height = int(room_height * scale)

        # Create pixmap
        pixmap = QPixmap(preview_width, preview_height)
        pixmap.fill(Qt.transparent)

        # Create painter
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        # Apply scale transformation
        painter.scale(scale, scale)

        # Draw background
        self._draw_background(painter, room_data, room_width, room_height)

        # Draw instances
        instances = room_data.get('instances', [])
        for instance_data in instances:
            self._draw_instance(painter, instance_data)

        # Draw room border
        painter.setPen(QPen(QColor("#333333"), 2 / scale))
        painter.drawRect(0, 0, room_width, room_height)

        painter.end()

        return pixmap

    def _draw_background(self, painter: QPainter, room_data: Dict[str, Any],
                         room_width: int, room_height: int):
        """Draw the room background color and image"""
        # Fill with background color
        bg_color_str = room_data.get('background_color', '#87CEEB')
        bg_color = QColor(bg_color_str)
        painter.fillRect(0, 0, room_width, room_height, bg_color)

        # Draw background image if present
        bg_image_name = room_data.get('background_image', '')
        if not bg_image_name:
            return

        bg_pixmap = self._load_background_image(bg_image_name)
        if not bg_pixmap or bg_pixmap.isNull():
            return

        tile_h = room_data.get('tile_horizontal', False)
        tile_v = room_data.get('tile_vertical', False)

        if tile_h or tile_v:
            img_width = bg_pixmap.width()
            img_height = bg_pixmap.height()

            x_count = (room_width // img_width) + 2 if tile_h else 1
            y_count = (room_height // img_height) + 2 if tile_v else 1

            for x_tile in range(x_count):
                for y_tile in range(y_count):
                    x_pos = x_tile * img_width if tile_h else 0
                    y_pos = y_tile * img_height if tile_v else 0

                    if x_pos < room_width and y_pos < room_height:
                        painter.drawPixmap(x_pos, y_pos, bg_pixmap)
        else:
            if room_data.get('bg_stretch', True):
                painter.drawPixmap(0, 0, room_width, room_height, bg_pixmap)
            else:
                painter.drawPixmap(0, 0, bg_pixmap)

    def _draw_instance(self, painter: QPainter, instance_data: Dict[str, Any]):
        """Draw an object instance"""
        object_name = instance_data.get('object_name', '')
        x = instance_data.get('x', 0)
        y = instance_data.get('y', 0)
        rotation = instance_data.get('rotation', 0)
        scale_x = instance_data.get('scale_x', 1.0)
        scale_y = instance_data.get('scale_y', 1.0)
        visible = instance_data.get('visible', True)

        if not visible:
            return

        # Load sprite
        sprite = self._load_object_sprite(object_name)

        if sprite and not sprite.isNull():
            width = sprite.width()
            height = sprite.height()
        else:
            width = 32
            height = 32

        # The origin sits at (x, y), as in the game and the room editor
        # (docs/FOLLOWUPS_2026-12-26_PLAN.md A5): the picture's top-left is at
        # -origin from it, and a turn or a scale happens about it.
        ox, oy = self._sprite_origin(object_name)

        painter.save()

        if rotation != 0 or scale_x != 1.0 or scale_y != 1.0:
            painter.translate(x, y)
            if rotation != 0:
                painter.rotate(rotation)
            if scale_x != 1.0 or scale_y != 1.0:
                painter.scale(scale_x, scale_y)
            if sprite and not sprite.isNull():
                painter.drawPixmap(int(-ox), int(-oy), sprite)
            else:
                self._draw_placeholder(painter, object_name,
                                       int(-ox), int(-oy), width, height)
        else:
            if sprite and not sprite.isNull():
                painter.drawPixmap(int(x - ox), int(y - oy), sprite)
            else:
                self._draw_placeholder(painter, object_name,
                                       int(x - ox), int(y - oy), width, height)

        painter.restore()

    def _sprite_origin(self, object_name: str):
        """(origin_x, origin_y) of an object's sprite, (0, 0) if unknown --
        the same lookup as the room editor's ``get_sprite_origin``."""
        assets = self.project_data.get('assets', {}) or {}
        obj = (assets.get('objects', {}) or {}).get(object_name) or {}
        sprite = (assets.get('sprites', {}) or {}).get(obj.get('sprite', '')) or {}
        try:
            return (int(sprite.get('origin_x', 0) or 0),
                    int(sprite.get('origin_y', 0) or 0))
        except (TypeError, ValueError):
            return (0, 0)

    def _draw_placeholder(self, painter: QPainter, object_name: str,
                          x: int, y: int, width: int, height: int):
        """Draw a placeholder rectangle for objects without sprites.

        Delegates to the shared room-editor renderer so room-preview
        thumbnails colour and label objects identically to the editor
        canvas (previously this used a different hash-based colour).
        """
        draw_object_placeholder(painter, object_name, x, y, width, height)

    def _load_background_image(self, image_name: str) -> Optional[QPixmap]:
        """Load a background image (shared object_render loader).

        Keeps the preview's own ``bg_`` cache-key prefix and print-based
        error reporting, so behaviour is unchanged from before.
        """
        return load_image_asset(self.project_data, self.project_path,
                                image_name, self.sprite_cache,
                                f"bg_{image_name}", print)

    def _load_object_sprite(self, object_name: str) -> Optional[QPixmap]:
        """Load an object's sprite via the shared room-editor resolver.

        Aligned with the editor canvas (approved change): objects without a
        usable sprite now get a default-sprite pixmap instead of None,
        sprites are capped at 64px, and results are cached by object name —
        so room-preview thumbnails resolve sprites identically to the canvas.
        """
        return resolve_object_sprite(self.project_data, self.project_path,
                                     object_name, self.sprite_cache)

    def clear_cache(self):
        """Clear the sprite cache"""
        self.sprite_cache.clear()
