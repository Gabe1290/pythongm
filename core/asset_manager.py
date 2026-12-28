#!/usr/bin/env python3

import os
import shutil
import tempfile
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from PySide6.QtCore import QObject, Signal
from PIL import Image, ImageOps
import pygame

from core.asset_types import side_file_type_names
from core.logger import get_logger
from core.room_defaults import DEFAULT_ROOM_WIDTH, DEFAULT_ROOM_HEIGHT
logger = get_logger(__name__)

# What a new script holds. The runtime runs every script as Python (execute_script exec()s its code and
# ignores "language"), so a new one starts as a Python comment: "// ..." with language "gml" stopped the
# game with a SyntaxError as soon as the script ran unedited (found 2026-12-29).
NEW_SCRIPT_FIELDS = {"code": "# Script code goes here\n", "language": "python"}


class AssetManager(QObject):

    asset_imported = Signal(str, str, dict)  # asset_type, asset_name, asset_data
    asset_deleted = Signal(str, str)  # asset_type, asset_name
    asset_updated = Signal(str, str, dict)  # asset_type, asset_name, asset_data
    status_changed = Signal(str)  # status_message

    SUPPORTED_FORMATS = {
        "sprites": [".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tga", ".webp"],
        "sounds": [".wav", ".mp3", ".ogg", ".m4a", ".aac", ".flac"],
        "backgrounds": [".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tga", ".webp"],
        "fonts": [".ttf", ".otf", ".woff", ".woff2"],
        "data": [".json", ".xml", ".txt", ".csv"]
    }

    THUMBNAIL_SIZE = (64, 64)
    MAX_PREVIEW_SIZE = (256, 256)

    def __init__(self, project_directory: Optional[Path] = None):
        super().__init__()
        # Don't default to cwd - only set project_directory if explicitly provided
        self.project_directory = Path(project_directory) if project_directory else None
        self.assets_cache = {}
        self.thumbnails_cache = {}

        # Initialize audio mixer safely — some systems (headless) may not have audio device.
        try:
            pygame.mixer.init()
            self.audio_available = True
        except Exception as e:
            # Do not crash; mark audio as unavailable and emit status if possible
            self.audio_available = False
            try:
                self.status_changed.emit(f"Audio disabled: {e}")
            except Exception:
                    # Fallback to logging if signals are not connected yet
                    logger.warning("Audio disabled: %s", e)

        # Only create directories if a project directory was explicitly provided
        if self.project_directory:
            self.ensure_directories()

    def set_project_directory(self, project_directory: Optional[Path]) -> None:
        """Set the project directory and reset caches"""
        if project_directory:
            self.project_directory = Path(project_directory).resolve()
            self.ensure_directories()
        else:
            self.project_directory = None

        self.assets_cache.clear()
        self.thumbnails_cache.clear()

    def get_absolute_path(self, relative_path: str) -> Path:
        """Convert relative project path to absolute path.

        get_relative_path stores separators as forward slashes (as_posix),
        but projects saved on older Windows builds may carry backslash
        separators in file_path/thumbnail. Normalise on read so a Windows
        path like ``thumbnails\\foo.png`` resolves on every platform —
        otherwise os.stat() on a literal-backslash name raises
        OSError(EINVAL) and aborts the whole project load.
        """
        relative_path = str(relative_path).replace("\\", "/")
        if not self.project_directory:
            return Path(relative_path)  # Return as-is if no project directory
        return self.project_directory / relative_path

    def get_relative_path(self, absolute_path: Path) -> str:
        """Convert absolute path to relative project path.

        Always uses forward slashes — the result is written into project.json
        (asset file_path, thumbnail) and projects need to round-trip across
        Windows/macOS/Linux. as_posix() normalises the separator.
        """
        if not self.project_directory:
            return Path(absolute_path).as_posix()
        try:
            return Path(absolute_path).relative_to(self.project_directory).as_posix()
        except ValueError:
            # If path is not relative to project directory, return as-is
            return Path(absolute_path).as_posix()

    def ensure_directories(self) -> None:
        """Create necessary asset directories in the project directory"""
        if not self.project_directory:
            return

        directories = [
            "sprites", "sounds", "backgrounds", "objects",
            "rooms", "scripts", "fonts", "data", "thumbnails"
        ]

        for directory in directories:
            (self.project_directory / directory).mkdir(exist_ok=True)

    def get_supported_formats(self, asset_type: str) -> List[str]:
        """Get list of supported file formats for an asset type

        Args:
            asset_type: Type of asset (sprites, sounds, backgrounds, etc.)

        Returns:
            List[str]: List of supported file extensions
        """
        return self.SUPPORTED_FORMATS.get(asset_type, [])

    def is_supported_format(self, file_path: Path, asset_type: str) -> bool:
        """Check if a file format is supported for an asset type

        Args:
            file_path: Path to the file
            asset_type: Type of asset

        Returns:
            bool: True if format is supported, False otherwise
        """
        supported = self.get_supported_formats(asset_type)
        return file_path.suffix.lower() in supported

    def import_asset(self, file_path: Path, asset_type: str, asset_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Import an asset from an external file path to the project"""
        if not self.project_directory:
            self.status_changed.emit("No project directory set")
            return None

        if not self.is_supported_format(file_path, asset_type):
            self.status_changed.emit(f"Unsupported file format: {file_path.suffix}")
            return None

        try:
            if not asset_name:
                asset_name = file_path.stem

            asset_name = self.get_unique_asset_name(asset_name, asset_type)

            asset_data = self._create_asset_data(file_path, asset_type, asset_name)

            # Copy to project directory (store as relative path)
            relative_path = f"{asset_type}/{asset_name}{file_path.suffix}"
            dest_path = self.get_absolute_path(relative_path)
            shutil.copy2(file_path, dest_path)

            asset_data["file_path"] = relative_path

            if asset_type in ["sprites", "backgrounds"]:
                thumbnail_path = self.generate_thumbnail(dest_path, asset_name)
                if thumbnail_path:
                    asset_data["thumbnail"] = self.get_relative_path(thumbnail_path)

            self.assets_cache.setdefault(asset_type, {})[asset_name] = asset_data

            self.asset_imported.emit(asset_type, asset_name, asset_data)
            self.status_changed.emit(f"Imported {asset_name}")

            return asset_data

        except Exception as e:
            error_msg = f"Failed to import {file_path.name}: {str(e)}"
            logger.error(f"❌ IMPORT ERROR: {error_msg}")
            logger.error(f"❌ Exception type: {type(e).__name__}")
            logger.error(f"❌ File path: {file_path}")
            logger.error(f"❌ Asset type: {asset_type}")
            import traceback
            traceback.print_exc()
            self.status_changed.emit(error_msg)
            return None

    def replace_sprite_image(self, file_path: Path, sprite_name: str) -> Optional[Dict[str, Any]]:
        """Replace the image file for an existing sprite asset"""
        if not self.project_directory:
            self.status_changed.emit("No project directory set")
            return None

        if not self.is_supported_format(file_path, "sprites"):
            self.status_changed.emit(f"Unsupported file format: {file_path.suffix}")
            return None

        # Get existing sprite data
        existing_sprite = self.get_asset("sprites", sprite_name)
        if not existing_sprite:
            self.status_changed.emit(f"Sprite '{sprite_name}' not found")
            return None

        try:
            relative_path = f"sprites/{sprite_name}{file_path.suffix}"
            dest_path = self.get_absolute_path(relative_path)

            # Copy and validate the NEW image into a temp file FIRST, before
            # touching the existing art. The old delete-then-copy order meant
            # a failed/unreadable copy (removed USB media, permission error,
            # disk full) destroyed the project's only copy of the sprite
            # (audit M2). On any failure here the originals are untouched.
            fd, tmp_name = tempfile.mkstemp(suffix=file_path.suffix,
                                            dir=str(dest_path.parent))
            os.close(fd)
            tmp_path = Path(tmp_name)
            try:
                shutil.copy2(file_path, tmp_path)
                with Image.open(tmp_path) as img:
                    new_width, new_height = img.width, img.height
            except Exception:
                tmp_path.unlink(missing_ok=True)
                raise

            # The new image is safely in hand — now retire the old files.
            old_file_path = existing_sprite.get("file_path")
            old_abs_path = self.get_absolute_path(old_file_path) if old_file_path else None

            # Atomically move the validated image into place. When the new
            # suffix matches the old, dest_path IS the old file and this
            # overwrites it; when it differs, the old file is removed below.
            os.replace(tmp_path, dest_path)
            logger.debug(f"📁 Replaced image: {dest_path}")

            if old_abs_path and old_abs_path != dest_path and old_abs_path.exists():
                old_abs_path.unlink()
                logger.debug(f"🗑️ Deleted old sprite file: {old_abs_path}")

            old_thumbnail = existing_sprite.get("thumbnail")
            if old_thumbnail:
                old_thumb_path = self.get_absolute_path(old_thumbnail)
                if old_thumb_path.exists():
                    old_thumb_path.unlink()
                    logger.debug(f"🗑️ Deleted old thumbnail: {old_thumb_path}")

            # Update sprite data
            existing_sprite["file_path"] = relative_path
            existing_sprite["modified"] = datetime.now().isoformat()
            existing_sprite["width"] = new_width
            existing_sprite["height"] = new_height

            # Generate new thumbnail
            thumbnail_path = self.generate_thumbnail(dest_path, sprite_name)
            if thumbnail_path:
                existing_sprite["thumbnail"] = self.get_relative_path(thumbnail_path)

            # Update cache
            self.assets_cache.setdefault("sprites", {})[sprite_name] = existing_sprite

            self.asset_updated.emit("sprites", sprite_name, existing_sprite)
            self.status_changed.emit(f"Replaced image for {sprite_name}")

            return existing_sprite

        except Exception as e:
            error_msg = f"Failed to replace sprite image: {str(e)}"
            logger.error(f"❌ REPLACE ERROR: {error_msg}")
            import traceback
            traceback.print_exc()
            self.status_changed.emit(error_msg)
            return None

    def import_multiple_assets(self, file_paths: List[Path], asset_type: str) -> List[Dict[str, Any]]:
        """Import multiple assets at once"""
        imported_assets = []

        for file_path in file_paths:
            asset_data = self.import_asset(file_path, asset_type)
            if asset_data:
                imported_assets.append(asset_data)

        if imported_assets:
            self.status_changed.emit(f"Imported {len(imported_assets)} {asset_type}")

        return imported_assets

    def update_sprite_animation(self, sprite_name: str, frames: int, frame_width: int,
                                 frame_height: int, speed: float = 10.0,
                                 animation_type: str = "strip_h") -> Optional[Dict[str, Any]]:
        """Update sprite animation settings (for sprite strips/sheets)"""
        sprites = self.assets_cache.get("sprites", {})
        if sprite_name not in sprites:
            logger.warning("Sprite %s not found", sprite_name)
            return None

        sprite_data = sprites[sprite_name]
        sprite_data.update({
            "frames": frames,
            "frame_width": frame_width,
            "frame_height": frame_height,
            "speed": speed,
            "animation_type": animation_type,
            "origin_x": frame_width // 2,  # Update origin to frame center
            "origin_y": frame_height // 2,
            "modified": datetime.now().isoformat()
        })

        # Regenerate thumbnail to show only first frame for strips
        if sprite_data.get("file_path"):
            image_path = self.get_absolute_path(sprite_data["file_path"])
            if image_path.exists():
                thumbnail_path = self.generate_thumbnail(image_path, sprite_name, sprite_data)
                if thumbnail_path:
                    sprite_data["thumbnail"] = self.get_relative_path(thumbnail_path)

        self.asset_updated.emit("sprites", sprite_name, sprite_data)
        self.status_changed.emit(f"Updated animation for {sprite_name}: {frames} frames")

        return sprite_data

    def create_asset(self, asset_name: str, asset_type: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Create a new asset (objects, rooms, scripts, etc.)"""
        asset_name = self.get_unique_asset_name(asset_name, asset_type)

        asset_data = {
            "name": asset_name,
            "asset_type": asset_type,
            "created": datetime.now().isoformat(),
            "modified": datetime.now().isoformat(),
            "imported": True,  # Asset is created within IDE, so it's immediately available
            "file_path": "",
        }

        if asset_type == "objects":
            asset_data.update({
                "sprite": "",
                "visible": True,
                "solid": False,
                "persistent": False,
                "depth": 0,
                "events": {}
            })
        elif asset_type == "rooms":
            asset_data.update({
                "width": DEFAULT_ROOM_WIDTH,
                "height": DEFAULT_ROOM_HEIGHT,
                "background": "",
                "background_color": "#000000",
                "instances": [],
                "creation_code": ""
            })
        elif asset_type == "scripts":
            asset_data.update(NEW_SCRIPT_FIELDS)
        elif asset_type == "fonts":
            asset_data.update({
                "font_name": "Arial",
                "size": 12,
                "bold": False,
                "italic": False,
                "charset": "ascii"
            })

        asset_data.update(kwargs)

        self.assets_cache.setdefault(asset_type, {})[asset_name] = asset_data

        self.asset_imported.emit(asset_type, asset_name, asset_data)
        self.status_changed.emit(f"Created {asset_name}")

        return asset_data

    def delete_asset(self, asset_type: str, asset_name: str) -> bool:
        """Soft-delete an asset: move its files to .trash/ instead of
        unlinking them, and record enough in the trash manifest to restore
        it. See utils/asset_trash.py's module docstring for why this is a
        trash mechanism rather than a QUndoCommand-based undo/redo."""
        if not self.project_directory:
            return False

        try:
            asset_data = self.get_asset(asset_type, asset_name)
            if not asset_data:
                return False

            # Rooms/objects/playgrounds keep their payload in <type>/<name>.json
            # side files that file_path doesn't reference. A stale orphan left
            # behind would resurrect the dead asset's data into any future
            # asset created with the same name (audit H3; playgrounds added
            # for M59) — trash_asset moves it alongside the main file/thumbnail
            # rather than leaving it on disk.
            side_file_rel = None
            if asset_type in side_file_type_names():
                side_file = self.project_directory / asset_type / f"{asset_name}.json"
                if side_file.exists():
                    side_file_rel = f"{asset_type}/{asset_name}.json"

            # If deleting a sprite, clear references from objects that use it
            # (informational only for restore — see asset_trash's docstring
            # on cleared_references; not auto-relinked).
            cleared_references = []
            if asset_type == "sprites":
                cleared_references = self._clear_sprite_references(asset_name)

            from utils.asset_trash import trash_asset
            trash_asset(self.project_directory, asset_type, asset_name, asset_data,
                        side_file_rel=side_file_rel,
                        cleared_references=cleared_references)

            # Remove from cache
            if asset_type in self.assets_cache and asset_name in self.assets_cache[asset_type]:
                del self.assets_cache[asset_type][asset_name]

            self.asset_deleted.emit(asset_type, asset_name)
            self.status_changed.emit(f"Deleted {asset_name} (moved to trash)")

            return True

        except Exception as e:
            self.status_changed.emit(f"Failed to delete {asset_name}: {str(e)}")
            return False

    def _clear_sprite_references(self, sprite_name: str) -> List[Dict[str, str]]:
        """Clear references to a sprite from all objects that use it.
        Returns [{"object": name, "field": "sprite"}, ...] for the trash
        manifest — informational only, not auto-restored."""
        objects = self.assets_cache.get("objects", {})
        cleared = []

        for obj_name, obj_data in objects.items():
            if obj_data.get("sprite") == sprite_name:
                obj_data["sprite"] = ""
                cleared.append({"object": obj_name, "field": "sprite"})
                self.asset_updated.emit("objects", obj_name, obj_data)

        if cleared:
            names = ', '.join(c["object"] for c in cleared)
            logger.debug(f"🔄 Cleared sprite reference from objects: {names}")
        return cleared

    def list_trash(self) -> List[Dict[str, Any]]:
        """Every soft-deleted asset (utils/asset_trash.py), newest first."""
        if not self.project_directory:
            return []
        from utils.asset_trash import list_trash
        return list_trash(self.project_directory)

    def restore_from_trash(self, trash_id: str) -> Optional[Dict[str, Any]]:
        """Restore a trashed asset back into the live cache (and its files
        back onto disk). Returns the restored asset_data (matching
        import_asset's return convention), or None if the project
        directory is unset, the trash entry doesn't exist, or a same-named
        asset already exists at the destination (see
        utils.asset_trash.restore_asset — it refuses to overwrite rather
        than silently clobbering).

        Does NOT re-link any references utils/asset_trash.py's
        cleared_references recorded (e.g. an object's sprite field that
        was blanked when the sprite was deleted) — that's listed for a
        human to redo deliberately, not automatic.
        """
        if not self.project_directory:
            return None

        # Look up asset_type/asset_name BEFORE restoring — a successful
        # restore_asset() call removes the manifest entry, so this
        # information wouldn't be recoverable from the trash afterward.
        entry = next((e for e in self.list_trash() if e.get("id") == trash_id), None)
        if entry is None:
            return None
        asset_type, asset_name = entry["asset_type"], entry["asset_name"]

        from utils.asset_trash import restore_asset
        asset_data = restore_asset(self.project_directory, trash_id)
        if asset_data is None:
            return None

        self.assets_cache.setdefault(asset_type, {})[asset_name] = asset_data
        self.asset_imported.emit(asset_type, asset_name, asset_data)
        self.status_changed.emit(f"Restored {asset_name} from trash")
        return asset_data

    def empty_trash(self, trash_id: Optional[str] = None) -> int:
        """Permanently delete one trash entry (given) or all of them
        (trash_id=None). Returns the number removed."""
        if not self.project_directory:
            return 0
        from utils.asset_trash import empty_trash
        return empty_trash(self.project_directory, trash_id)

    def rename_asset(self, asset_type: str, old_name: str, new_name: str) -> bool:
        """Rename an asset and update file paths"""
        if not self.project_directory:
            return False

        if old_name == new_name:
            return True

        logger.debug(f"rename_asset: {asset_type} {old_name!r} → {new_name!r}")

        if self.asset_exists(asset_type, new_name):
            self.status_changed.emit(f"Asset {new_name} already exists")
            return False

        try:
            asset_data = self.get_asset(asset_type, old_name)
            if not asset_data:
                logger.error(f"❌ Asset not found in cache: {old_name}")
                return False

            logger.debug(f"✅ Found asset data for {old_name}")

            # Rename main file. Prefer the recorded file_path, but fall back to
            # locating the file on disk by the conventional <type>/<old_name>.*
            # layout. A sprite created/imported this session can carry an empty
            # or stale file_path in the cache while its PNG actually sits at
            # sprites/<old_name>.png; without this fallback the rename left the
            # asset with no renamed file and a blank tree thumbnail.
            old_file_path = None
            recorded = asset_data.get("file_path")
            if recorded:
                candidate = self.get_absolute_path(recorded)
                if candidate.exists():
                    old_file_path = candidate
            if old_file_path is None and self.project_directory:
                type_dir = self.project_directory / asset_type
                if type_dir.is_dir():
                    for candidate in type_dir.iterdir():
                        if candidate.is_file() and candidate.stem == old_name:
                            old_file_path = candidate
                            break
            if old_file_path is not None:
                new_file_path = old_file_path.parent / f"{new_name}{old_file_path.suffix}"
                old_file_path.rename(new_file_path)
                asset_data["file_path"] = self.get_relative_path(new_file_path)
                logger.debug(f"✅ Renamed file: {old_file_path.name} → {new_file_path.name}")

            # Rename thumbnail
            if asset_data.get("thumbnail"):
                old_thumbnail_path = self.get_absolute_path(asset_data["thumbnail"])
                if old_thumbnail_path.exists():
                    new_thumbnail_path = old_thumbnail_path.parent / f"{new_name}_thumb.png"
                    old_thumbnail_path.rename(new_thumbnail_path)
                    asset_data["thumbnail"] = self.get_relative_path(new_thumbnail_path)

            # Carry the rooms/objects/playgrounds/sprites <type>/<name>.json
            # side file along so an orphan under the old name can't
            # resurrect stale data into a future asset reusing that name
            # (audit H3; playgrounds for M59; sprites for M2,
            # docs/FULL_AUDIT_2026-09-07.md -- delete_asset already handled
            # all four types, this rename path was missing "sprites").
            if asset_type in side_file_type_names():
                old_side = self.project_directory / asset_type / f"{old_name}.json"
                if old_side.exists():
                    old_side.replace(self.project_directory / asset_type / f"{new_name}.json")

            # Update asset data
            asset_data["name"] = new_name
            asset_data["modified"] = datetime.now().isoformat()

            # CRITICAL: Update cache - replace the key IN PLACE, preserving
            # position. A del-old + append-new moved the renamed asset to the
            # end of the dict; for rooms, dict order IS the room order (no code
            # writes 'room_order'; the runtime falls back to key order for the
            # start room and next-room navigation), so renaming room0 silently
            # changed which room the game starts in (audit M3). Rebuilding the
            # SAME bucket object (clear + reinsert) keeps any cache /
            # current_project_data aliasing intact.
            if asset_type in self.assets_cache:
                updated_data = asset_data.copy()
                bucket = self.assets_cache[asset_type]
                items = list(bucket.items())
                bucket.clear()
                renamed = False
                for k, v in items:
                    if k == old_name:
                        bucket[new_name] = updated_data
                        renamed = True
                    else:
                        bucket[k] = v
                if not renamed:
                    bucket[new_name] = updated_data
                logger.debug(f"  Cache after: {list(bucket.keys())}")

            # Update references in other assets (e.g., objects using this sprite)
            self._update_asset_references(asset_type, old_name, new_name)

            self.asset_updated.emit(asset_type, new_name, asset_data)
            self.status_changed.emit(f"Renamed {old_name} to {new_name}")

            return True

        except Exception as e:
            self.status_changed.emit(f"Failed to rename {old_name}: {str(e)}")
            logger.error(f"❌ Rename exception: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _update_asset_references(self, asset_type: str, old_name: str, new_name: str):
        """Update all references to a renamed asset in other assets"""
        try:
            if asset_type == "sprites":
                # Update sprite references in objects (default sprite)
                objects = self.assets_cache.get("objects", {})
                for obj_name, obj_data in objects.items():
                    if obj_data.get("sprite") == old_name:
                        obj_data["sprite"] = new_name
                        obj_data["modified"] = datetime.now().isoformat()
                        logger.debug(f"  📝 Updated sprite reference in object '{obj_name}': {old_name} → {new_name}")

                # Update set_sprite action parameters across all objects
                self._update_param_in_all_actions(old_name, new_name, "sprite")
                # Set Background / Draw Background may show a sprite too; when
                # a background has the same name, that one is shown.
                if old_name not in self.assets_cache.get("backgrounds", {}):
                    self._update_background_actions(old_name, new_name)

            elif asset_type == "objects":
                # Update object references in rooms. Instances are keyed
                # 'object_name' in every file the room editor itself saves
                # (editors/room_editor/object_instance.py's to_dict), but it
                # READS the legacy 'object' key too (its from_dict) for
                # rooms it never re-saved -- examples/plateforme_1's
                # niveau_01.json is a real, currently-shipped example, still
                # using 'object' throughout. Renaming an object in such a
                # project used to update nothing, so every placed instance
                # of it silently vanished at runtime (M3,
                # docs/FULL_AUDIT_2026-09-07.md).
                rooms = self.assets_cache.get("rooms", {})
                for room_name, room_data in rooms.items():
                    instances = room_data.get("instances", [])
                    updated = False
                    for instance in instances:
                        if instance.get("object_name") == old_name:
                            instance["object_name"] = new_name
                            updated = True
                            logger.debug(f"  📝 Updated object reference in room '{room_name}' instance: {old_name} → {new_name}")
                        elif instance.get("object") == old_name:
                            instance["object"] = new_name
                            updated = True
                            logger.debug(f"  📝 Updated legacy 'object' reference in room '{room_name}' instance: {old_name} → {new_name}")
                    if updated:
                        room_data["modified"] = datetime.now().isoformat()

                # Update references in ALL objects: collision events, parent, action params
                objects = self.assets_cache.get("objects", {})
                for obj_name, obj_data in objects.items():
                    obj_modified = False

                    # Update parent reference
                    if obj_data.get("parent") == old_name:
                        obj_data["parent"] = new_name
                        logger.debug(f"  📝 Updated parent in object '{obj_name}': {old_name} → {new_name}")
                        obj_modified = True

                    events = obj_data.get("events", {})
                    if not events:
                        if obj_modified:
                            obj_data["modified"] = datetime.now().isoformat()
                        continue

                    updated_events = {}

                    for event_name, event_data in events.items():
                        new_event_name = event_name

                        # Rename collision_with_X and not_collision_with_X events
                        if event_name == f"collision_with_{old_name}":
                            new_event_name = f"collision_with_{new_name}"
                            logger.debug(f"  📝 Updated event name in object '{obj_name}': {event_name} → {new_event_name}")
                            obj_modified = True
                        elif event_name == f"not_collision_with_{old_name}":
                            new_event_name = f"not_collision_with_{new_name}"
                            logger.debug(f"  📝 Updated event name in object '{obj_name}': {event_name} → {new_event_name}")
                            obj_modified = True

                        # Update target_object in event data
                        if isinstance(event_data, dict) and event_data.get("target_object") == old_name:
                            event_data["target_object"] = new_name
                            obj_modified = True

                        # Update object references in action parameters
                        # (handles both top-level actions and sub-event actions)
                        obj_modified |= self._update_actions_object_refs(
                            event_data, old_name, new_name, obj_name, new_event_name
                        )

                        updated_events[new_event_name] = event_data

                    if obj_modified:
                        obj_data["events"] = updated_events
                        obj_data["modified"] = datetime.now().isoformat()

            elif asset_type == "sounds":
                # Update sound references in all object action parameters
                self._update_param_in_all_actions(old_name, new_name, "sound")
                self._update_param_in_all_actions(old_name, new_name, "music")

            elif asset_type == "rooms":
                # Update room references in all object action parameters
                self._update_param_in_all_actions(old_name, new_name, "room")

            elif asset_type == "backgrounds":
                # Update background references in rooms
                rooms = self.assets_cache.get("rooms", {})
                for room_name, room_data in rooms.items():
                    room_modified = False
                    # Legacy single-background field
                    if room_data.get("background_image") == old_name:
                        room_data["background_image"] = new_name
                        room_modified = True
                    # 8-layer 'backgrounds' list written by the properties
                    # panel's Background Layers dialog and rendered by the
                    # runtime — the legacy field alone left these dangling
                    # (audit M4).
                    for layer in room_data.get("backgrounds", []):
                        if isinstance(layer, dict) and layer.get("background_image") == old_name:
                            layer["background_image"] = new_name
                            room_modified = True
                    # Tiles cut from a tilesheet: left on the old name, they
                    # vanished from the room.
                    for tile in room_data.get("tiles") or []:
                        if isinstance(tile, dict) and tile.get("background_name") == old_name:
                            tile["background_name"] = new_name
                            room_modified = True
                    if room_modified:
                        room_data["modified"] = datetime.now().isoformat()
                        logger.debug(f"  📝 Updated background reference in room '{room_name}': {old_name} → {new_name}")
                self._update_background_actions(old_name, new_name)

        except Exception as e:
            logger.warning(f"⚠️ Error updating asset references: {e}")

    def _update_background_actions(self, old_name, new_name):
        """The 'background' parameter names a picture in these two actions
        only (in show_highscore it is a colour)."""
        actions = ("set_background", "draw_background")
        self._update_param_in_all_actions(old_name, new_name, "background", actions)
        self._update_param_in_all_actions(old_name, new_name, "background_name", actions)

    def _update_param_in_all_actions(self, old_name, new_name, param_key, only_actions=None):
        """Update a specific parameter across all actions in all objects.

        Used when renaming sprites, sounds, or rooms to update references
        like set_sprite(sprite=old_name), sound_play(sound=old_name), etc.
        only_actions: the action names to look at (default: every action).
        """
        def update_action_list(actions):
            """Update param_key across an action list, recursing into nested
            then_actions/else_actions (a fully supported structure that the
            old single-level walk left with stale names — audit M5)."""
            changed = False
            for action in actions or []:
                if not isinstance(action, dict):
                    continue
                params = action.get("parameters", {})
                if (params.get(param_key) == old_name
                        and (only_actions is None or action.get("action") in only_actions)):
                    params[param_key] = new_name
                    changed = True
                for nested_key in ("then_actions", "else_actions"):
                    nested = params.get(nested_key)
                    if isinstance(nested, list):
                        changed |= update_action_list(nested)
            return changed

        objects = self.assets_cache.get("objects", {})
        for obj_name, obj_data in objects.items():
            events = obj_data.get("events", {})
            if not events:
                continue
            obj_modified = False
            for event_name, event_data in events.items():
                if not isinstance(event_data, dict):
                    continue
                # Top-level actions
                obj_modified |= update_action_list(event_data.get("actions", []))
                # Sub-event actions (keyboard sub-keys, etc.)
                for key, sub_data in event_data.items():
                    if key == "actions" or not isinstance(sub_data, dict):
                        continue
                    obj_modified |= update_action_list(sub_data.get("actions", []))
            if obj_modified:
                obj_data["modified"] = datetime.now().isoformat()
                logger.debug(f"  📝 Updated '{param_key}' references in object '{obj_name}': {old_name} → {new_name}")

    def _update_actions_object_refs(self, event_data, old_name, new_name, obj_name, event_name) -> bool:
        """Update object references in action parameters, handling nested sub-events."""
        modified = False
        if not isinstance(event_data, dict):
            return False

        # Parameter names that hold object references:
        #   "object"        - create_instance, change_instance
        #   "target_object" - various collision/targeting actions
        #   "object_type"   - if_can_push (stores object name like "box")
        OBJ_PARAM_KEYS = ("object", "target_object", "object_type")

        def update_action_params(action):
            nonlocal modified
            if not isinstance(action, dict):
                return
            params = action.get("parameters", {})
            for key in OBJ_PARAM_KEYS:
                if params.get(key) == old_name:
                    params[key] = new_name
                    logger.debug(f"  📝 Updated action param in '{obj_name}'.{event_name}: {key}={old_name} → {new_name}")
                    modified = True
            # Recurse into nested conditional branches — object references
            # inside then_actions/else_actions were previously left stale
            # (audit M5).
            for nested_key in ("then_actions", "else_actions"):
                nested = params.get(nested_key)
                if isinstance(nested, list):
                    for nested_action in nested:
                        update_action_params(nested_action)

        # Top-level actions list
        for action in event_data.get("actions", []):
            update_action_params(action)

        # Sub-events (keyboard sub-keys, etc.)
        for key, sub_data in event_data.items():
            if key == "actions" or not isinstance(sub_data, dict):
                continue
            for action in sub_data.get("actions", []):
                update_action_params(action)

        return modified

    def duplicate_asset(self, asset_type: str, asset_name: str) -> Optional[Dict[str, Any]]:
        """Create a copy of an existing asset"""
        if not self.project_directory:
            return None

        original_asset = self.get_asset(asset_type, asset_name)
        if not original_asset:
            return None

        try:
            new_name = self.get_unique_asset_name(f"{asset_name}_copy", asset_type)

            # Copy asset data
            new_asset_data = original_asset.copy()
            new_asset_data["name"] = new_name
            new_asset_data["created"] = datetime.now().isoformat()
            new_asset_data["modified"] = datetime.now().isoformat()

            # Copy main file
            if original_asset.get("file_path"):
                original_file_path = self.get_absolute_path(original_asset["file_path"])
                if original_file_path.exists():
                    new_file_path = original_file_path.parent / f"{new_name}{original_file_path.suffix}"
                    shutil.copy2(original_file_path, new_file_path)

                    new_asset_data["file_path"] = self.get_relative_path(new_file_path)

                    # Generate new thumbnail for image assets
                    if asset_type in ["sprites", "backgrounds"]:
                        thumbnail_path = self.generate_thumbnail(new_file_path, new_name)
                        if thumbnail_path:
                            new_asset_data["thumbnail"] = self.get_relative_path(thumbnail_path)

            self.assets_cache.setdefault(asset_type, {})[new_name] = new_asset_data

            self.asset_imported.emit(asset_type, new_name, new_asset_data)
            self.status_changed.emit(f"Duplicated {asset_name} as {new_name}")

            return new_asset_data

        except Exception as e:
            self.status_changed.emit(f"Failed to duplicate {asset_name}: {str(e)}")
            return None

    def get_asset(self, asset_type: str, asset_name: str) -> Optional[Dict[str, Any]]:
        """Get asset data by type and name"""
        return self.assets_cache.get(asset_type, {}).get(asset_name)

    def get_assets_by_type(self, asset_type: str) -> Dict[str, Dict[str, Any]]:
        """Get all assets of a specific type"""
        return self.assets_cache.get(asset_type, {})


    def asset_exists(self, asset_type: str, asset_name: str) -> bool:
        """Check if an asset exists"""
        return asset_name in self.assets_cache.get(asset_type, {})

    def get_unique_asset_name(self, base_name: str, asset_type: str) -> str:
        """Generate a unique asset name by adding number suffix if needed"""
        if not self.asset_exists(asset_type, base_name):
            return base_name

        counter = 1
        while self.asset_exists(asset_type, f"{base_name}_{counter}"):
            counter += 1

        return f"{base_name}_{counter}"

    def load_assets_from_project_data(self, project_data: Dict[str, Any]) -> None:
        """Load assets from project JSON data"""
        from collections import OrderedDict

        self.assets_cache = {}
        assets = project_data.get("assets", {})

        # Preserve order for ALL asset types using OrderedDict
        for asset_type, asset_dict in assets.items():
            # Use OrderedDict to preserve insertion order from JSON
            self.assets_cache[asset_type] = OrderedDict(asset_dict)

        # Validate asset paths and fix 'imported' flag for existing assets
        for asset_type, assets_of_type in self.assets_cache.items():
            for asset_name, asset_data in assets_of_type.items():
                self._validate_asset_paths(asset_data)
                # Migration fix: Assets that exist in the project should be marked as imported
                # This fixes older projects where assets were incorrectly saved with imported=False.
                # Skip assets _validate_asset_paths just flagged file_missing, otherwise this
                # immediately undoes that flag and a broken asset is shown as present.
                if (not asset_data.get('imported', False)
                        and not asset_data.get('file_missing', False)):
                    asset_data['imported'] = True

    def save_assets_to_project_data(self, project_data: Dict[str, Any]) -> None:
        """Save assets to project JSON data preserving order"""
        from collections import OrderedDict

        # Convert OrderedDict to regular dict for JSON serialization
        # but maintain the order by reconstructing from items()
        assets_for_json = {}
        for asset_type, assets_of_type in self.assets_cache.items():
            if isinstance(assets_of_type, OrderedDict):
                # Preserve order by converting to list of tuples, then back to dict
                assets_for_json[asset_type] = dict(assets_of_type.items())
            else:
                assets_for_json[asset_type] = assets_of_type

        project_data["assets"] = assets_for_json

    def generate_thumbnail(self, image_path: Path, asset_name: str,
                            sprite_data: Optional[Dict[str, Any]] = None) -> Optional[Path]:
        """Generate a thumbnail for an image asset.

        For sprite strips/sheets, extracts only the first frame for the thumbnail.

        Args:
            image_path: Path to the source image
            asset_name: Name of the asset (used for thumbnail filename)
            sprite_data: Optional sprite metadata with animation_type, frame_width, frame_height
        """
        if not self.project_directory:
            return None

        try:
            thumbnail_dir = self.project_directory / "thumbnails"
            thumbnail_dir.mkdir(exist_ok=True)

            thumbnail_path = thumbnail_dir / f"{asset_name}_thumb.png"

            with Image.open(image_path) as img:
                img = ImageOps.exif_transpose(img)

                # For sprite strips/sheets, extract only the first frame
                if sprite_data:
                    animation_type = sprite_data.get("animation_type", "single")
                    if animation_type != "single":
                        frame_width = sprite_data.get("frame_width", img.width)
                        frame_height = sprite_data.get("frame_height", img.height)
                        # Extract first frame (top-left corner)
                        img = img.crop((0, 0, frame_width, frame_height))

                if img.mode == "RGBA":
                    thumbnail = Image.new("RGBA", self.THUMBNAIL_SIZE, (0, 0, 0, 0))
                else:
                    thumbnail = Image.new("RGB", self.THUMBNAIL_SIZE, (255, 255, 255))

                img.thumbnail(self.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)

                x = (self.THUMBNAIL_SIZE[0] - img.width) // 2
                y = (self.THUMBNAIL_SIZE[1] - img.height) // 2

                thumbnail.paste(img, (x, y))
                thumbnail.save(thumbnail_path, "PNG")

                return thumbnail_path

        except Exception as e:
            self.status_changed.emit(f"Failed to generate thumbnail: {str(e)}")
            return None




    def get_file_hash(self, file_path: Path) -> str:
            """Generate SHA-256 hash of a file

            Used only as non-cryptographic asset-change-detection metadata
            (stored in ``file_hash``, never compared against an adversary), but
            SHA-256 is used rather than MD5 so the digest is sound if this
            field is ever wired into real integrity checking.

            Args:
                file_path: Path to the file to hash

            Returns:
                str: SHA-256 hash as hex string, or empty string if error
            """
            try:
                hash_sha256 = hashlib.sha256()
                with open(file_path, "rb") as f:
                    for chunk in iter(lambda: f.read(4096), b""):
                        hash_sha256.update(chunk)
                return hash_sha256.hexdigest()
            except FileNotFoundError:
                logger.warning("Cannot hash file - not found: %s", file_path)
                return ""
            except PermissionError:
                logger.warning("Cannot hash file - permission denied: %s", file_path)
                return ""
            except (IOError, OSError) as e:
                logger.warning("Cannot hash file - I/O error: %s", e)
                return ""
            except Exception:
                logger.exception("Unexpected error hashing file: %s", file_path)
                return ""

    def _create_asset_data(self, file_path: Path, asset_type: str, asset_name: str) -> Dict[str, Any]:
        """Create asset data dictionary from file"""
        asset_data = {
            "name": asset_name,
            "asset_type": asset_type,
            "created": datetime.now().isoformat(),
            "modified": datetime.now().isoformat(),
            "imported": True,
            "file_hash": self.get_file_hash(file_path)
        }

        if asset_type == "sprites":
            try:
                with Image.open(file_path) as img:
                    asset_data.update({
                        "width": img.width,
                        "height": img.height,
                        "frame_width": img.width,  # Single frame = full width
                        "frame_height": img.height,  # Single frame = full height
                        "origin_x": img.width // 2,
                        "origin_y": img.height // 2,
                        "frames": 1,
                        "speed": 10.0,  # Animation FPS (frames per second)
                        "animation_type": "single"  # single, strip_h, strip_v, files
                    })
            except (FileNotFoundError, OSError, IOError) as e:
                logger.warning("Could not read sprite image %s: %s — using default 32x32", file_path, e)
                asset_data.update({
                    "width": 32,
                    "height": 32,
                    "frame_width": 32,
                    "frame_height": 32,
                    "origin_x": 16,
                    "origin_y": 16,
                    "frames": 1,
                    "speed": 10.0,
                    "animation_type": "single"
                })
            except Exception:
                logger.exception("Unexpected error reading sprite %s — using default 32x32", file_path)
                asset_data.update({
                    "width": 32,
                    "height": 32,
                    "frame_width": 32,
                    "frame_height": 32,
                    "origin_x": 16,
                    "origin_y": 16,
                    "frames": 1,
                    "speed": 10.0,
                    "animation_type": "single"
                })

        elif asset_type == "sounds":
            # Only attempt to load sound length if the audio subsystem is available
            if getattr(self, "audio_available", False):
                try:
                    sound = pygame.mixer.Sound(file_path)
                    asset_data.update({
                        "length": sound.get_length(),
                        "volume": 1.0,
                        "loop": False
                    })
                except (FileNotFoundError, pygame.error) as e:
                    logger.warning("Could not load sound %s: %s — using default sound data", file_path, e)
                    asset_data.update({
                        "length": 0.0,
                        "volume": 1.0,
                        "loop": False
                    })
                except Exception:
                    logger.exception("Unexpected error loading sound %s — using default sound data", file_path)
                    asset_data.update({
                        "length": 0.0,
                        "volume": 1.0,
                        "loop": False
                    })
            else:
                # Audio backend disabled — set sensible defaults
                logger.debug("Audio backend disabled; setting default sound metadata for %s", file_path)
                asset_data.update({
                    "length": 0.0,
                    "volume": 1.0,
                    "loop": False,
                    "audio_available": False
                })

        elif asset_type == "backgrounds":
            try:
                with Image.open(file_path) as img:
                    asset_data.update({
                        "width": img.width,
                        "height": img.height,
                        "tile_horizontal": False,
                        "tile_vertical": False
                    })
            except (FileNotFoundError, OSError, IOError) as e:
                logger.warning("Could not read background image %s: %s — using the default size", file_path, e)
                asset_data.update({
                    "width": DEFAULT_ROOM_WIDTH,
                    "height": DEFAULT_ROOM_HEIGHT,
                    "tile_horizontal": False,
                    "tile_vertical": False
                })
            except Exception:
                logger.exception("Unexpected error reading background %s — using the default size", file_path)
                asset_data.update({
                    "width": DEFAULT_ROOM_WIDTH,
                    "height": DEFAULT_ROOM_HEIGHT,
                    "tile_horizontal": False,
                    "tile_vertical": False
                })

        return asset_data

    def revalidate_asset_import_state(self, asset_data: Dict[str, Any]) -> None:
        """Re-check an asset's backing file and fix its imported/file_missing
        flags BOTH ways.

        Load-time validation (_validate_asset_paths) only ever *flags* a missing
        file; it never clears the flag when the file reappears, and a guard in
        load_assets_from_project refuses to restore `imported` while
        `file_missing` is set. So a sprite that was absent at load (e.g. its art
        was still being created) stays badged "(not imported)" for the whole
        session even after you draw and save it. Call this when an asset's
        editor (re)writes its file to heal that stale badge.

        Assets with no file_path (objects/rooms/scripts) are created in-IDE and
        are always considered present.
        """
        file_path = asset_data.get("file_path")
        if not file_path:
            asset_data.pop("file_missing", None)
            asset_data["imported"] = True
            return
        if not self.project_directory:
            return
        abs_path = self.get_absolute_path(file_path)
        if self._path_exists(abs_path):
            asset_data.pop("file_missing", None)
            asset_data["imported"] = True
        else:
            asset_data["imported"] = False
            asset_data["file_missing"] = True

    def _validate_asset_paths(self, asset_data: Dict[str, Any]) -> None:
        """Validate that asset file paths exist and mark missing files"""
        if not self.project_directory:
            return

        if asset_data.get("file_path"):
            file_path = self.get_absolute_path(asset_data["file_path"])
            if not self._path_exists(file_path):
                asset_data["imported"] = False
                asset_data["file_missing"] = True

        if asset_data.get("thumbnail"):
            thumbnail_path = self.get_absolute_path(asset_data["thumbnail"])
            if not self._path_exists(thumbnail_path):
                asset_data.pop("thumbnail", None)

    @staticmethod
    def _path_exists(path: Path) -> bool:
        """Path.exists() that treats a malformed path as 'missing'.

        A stored path can be malformed (e.g. embedded NUL, or a separator
        the OS rejects). os.stat() then raises OSError instead of returning
        False, and an unhandled raise here would abort the entire project
        load over a single bad asset reference. Swallow it to 'missing'.
        """
        try:
            return path.exists()
        except OSError:
            return False
