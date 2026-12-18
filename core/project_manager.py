#!/usr/bin/env python3

import atexit
import json
import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from PySide6.QtCore import QObject, Signal, QTimer

from utils.project_compression import ProjectCompressor
from utils.project_file_merge import merge_room_file, merge_object_file
from core.project_format import check_project_format, ProjectTooNewError
from core.asset_types import (
    get_registered_asset_types, plural_to_singular, side_file_type_names,
)

from core.logger import get_logger
from core.room_defaults import DEFAULT_ROOM_WIDTH, DEFAULT_ROOM_HEIGHT, end_rooms_last
logger = get_logger(__name__)


def _atomic_write_json(path: Path, data: Any, *, sort_keys: bool = False) -> None:
    """Write ``data`` to ``path`` as JSON atomically.

    Writes to a sibling ``<path>.tmp`` first, then ``os.replace`` swaps it
    into place. A crash or power loss mid-write therefore leaves either the
    old file intact or the new file fully written — never a truncated mix.

    Sync-client retry: Dropbox / OneDrive / iCloud frequently hold a
    short-lived open handle on the target file as they index it, which makes
    the rename raise PermissionError (WinError 5) on Windows. The lock
    typically releases within a few hundred ms. We retry the rename a few
    times before giving up so a save isn't lost to a transient sync hiccup.
    """
    import time

    tmp_path = path.with_name(path.name + '.tmp')
    try:
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=sort_keys)
            f.flush()
            os.fsync(f.fileno())

        last_err: Optional[PermissionError] = None
        for delay in (0.0, 0.1, 0.25, 0.5):
            if delay:
                time.sleep(delay)
            try:
                os.replace(tmp_path, path)
                if last_err is not None:
                    logger.debug(f"  💾 atomic save recovered after retry: {path}")
                return
            except PermissionError as e:
                last_err = e
                logger.debug(f"  ⏳ atomic save: {path} locked, retrying after {delay}s ({e})")

        # Out of retries — log a more user-actionable message before raising.
        logger.warning(
            f"Save blocked on {path} after retries — likely held by Dropbox/OneDrive/"
            f"iCloud sync. Pause sync or move the project out of the synced folder."
        )
        raise last_err  # type: ignore[misc]
    except Exception:
        try:
            tmp_path.unlink()
        except OSError:
            pass
        raise


def _safe_asset_path(base_dir: Path, name: str, suffix: str = '.json') -> Optional[Path]:
    """Build ``base_dir/<name><suffix>``, rejecting path traversal.

    Asset *names* are dict keys taken straight from a project.json. If the
    project was authored/shared by someone else they are untrusted, and used
    directly as a filename a name like ``../../x`` would read or write outside
    the project folder. Returns the safe path, or ``None`` (with a warning)
    when the name would escape ``base_dir`` — callers skip that asset's file
    I/O. Legitimate asset names (plain identifiers) always pass through.
    """
    base = base_dir.resolve()
    candidate = (base / f"{name}{suffix}").resolve()
    if not candidate.is_relative_to(base):
        logger.warning(
            f"Skipping asset with unsafe name (path traversal blocked): {name!r}"
        )
        return None
    return candidate


def _project_folder_name(project_name: str) -> str:
    """A folder name for ``project_name`` that FAT/exFAT/Windows accept.

    Save As often targets a USB stick, so the characters those filesystems
    reject (< > : " / \\ | ? * and control chars) become '_', and trailing
    dots/spaces are trimmed. Falls back to "project" for an empty result.
    """
    import re
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', str(project_name)).strip(' .')
    return cleaned or "project"


def _has_entries(folder: Path) -> bool:
    try:
        return any(folder.iterdir())
    except OSError:
        return False


# What Save As will do with a (location, name) pair -- see plan_save_as.
SAVE_AS_NEW = "new"            # create <location>/<name>/ (or fill an empty one)
SAVE_AS_SAME = "same"          # that is the current project's own folder
SAVE_AS_REPLACE = "replace"    # a project is already there: confirm first
SAVE_AS_OCCUPIED = "occupied"  # something that is not a project is there
SAVE_AS_INSIDE = "inside"      # inside the current project's folder


def plan_save_as(location: Path, project_name: str,
                 current_path: Optional[Path] = None) -> tuple:
    """Decide where "Save Project As" writes and whether it may.

    The project is always saved in its own folder, named after the project:
    ``<location>/<project name>/`` (FAT-safe, since the location is often a
    USB stick). Returns ``(target, status)``, status one of the SAVE_AS_*
    values:

    * NEW -- the folder doesn't exist or is empty: save there;
    * SAME -- it is the current project's folder: save in place;
    * REPLACE -- it holds a project (project.json): ask before replacing;
    * OCCUPIED -- it is a file, or a non-empty folder that is not a project:
      refuse (choose another name), never mix a project into it;
    * INSIDE -- it lies inside the current project's folder: refuse (the
      copy would copy itself).
    """
    target = Path(location) / _project_folder_name(project_name)
    if current_path:
        current = Path(current_path).resolve()
        resolved = target.resolve()
        if resolved == current:
            return target, SAVE_AS_SAME
        if current in resolved.parents:
            return target, SAVE_AS_INSIDE
    if target.exists() and not target.is_dir():
        return target, SAVE_AS_OCCUPIED
    if not target.exists() or not _has_entries(target):
        return target, SAVE_AS_NEW
    if (target / ProjectManager.PROJECT_FILE).exists():
        return target, SAVE_AS_REPLACE
    return target, SAVE_AS_OCCUPIED


def find_projects_in_folder(folder: Path) -> List[Path]:
    """The project folders "Open Project..." should offer for ``folder``.

    Students don't know that a project is "the folder with project.json in
    it", so Open Project takes a folder rather than that file: the chosen
    folder itself if it is a project, otherwise every project directly inside
    it (one level down -- e.g. a USB stick holding several projects), sorted
    by name. Hidden folders (.git, .Trash-1000, a project's .trash) are
    skipped. Returns [] when there is no project to open.
    """
    folder = Path(folder)
    if (folder / ProjectManager.PROJECT_FILE).is_file():
        return [folder]
    try:
        children = [p for p in folder.iterdir()
                    if p.is_dir() and not p.name.startswith('.')
                    and (p / ProjectManager.PROJECT_FILE).is_file()]
    except OSError:
        return []
    return sorted(children, key=lambda p: p.name.casefold())


class ProjectManager(QObject):
    """
    Manages PyGameMaker projects - creation, loading, saving, and metadata
    Compatible with the updated AssetManager interface
    """

    # Signals
    project_loaded = Signal(Path, dict)  # project_path, project_data
    project_saved = Signal()
    project_closed = Signal()
    project_created = Signal(Path, dict)  # project_path, project_data
    status_changed = Signal(str)  # status_message
    dirty_changed = Signal(bool)  # is_dirty

    PROJECT_VERSION = "1.0.0"
    PROJECT_FILE = "project.json"

    DEFAULT_PROJECT_STRUCTURE = {
        "sprites": "Sprite assets",
        "sounds": "Audio assets",
        "backgrounds": "Background images",
        "objects": "Game objects",
        "rooms": "Game rooms/levels",
        "scripts": "GML scripts",
        "fonts": "Font assets",
        "data": "Data files"
    }

    @classmethod
    def _project_structure(cls) -> Dict[str, str]:
        """DEFAULT_PROJECT_STRUCTURE plus every registered side-file asset
        type (core/asset_types), slotted after "rooms" so a project.json's
        asset-key order is what it always was."""
        out: Dict[str, str] = {}
        for key, desc in cls.DEFAULT_PROJECT_STRUCTURE.items():
            out[key] = desc
            if key == "rooms":
                for spec in get_registered_asset_types():
                    out[spec.plural] = spec.description
        return out

    def __init__(self, asset_manager=None):
        super().__init__()

        # Core state
        self.current_project_path = None
        self.current_project_data = {}
        self.is_dirty_flag = False
        # Set by load_project() when it refuses a project whose
        # format_version is newer than this build supports, so the UI layer
        # can show a specific "needs a newer PyGameMaker" message instead of
        # a generic load failure. None after any other outcome (success or
        # unrelated failure).
        self.last_load_format_error = None

        # Asset manager integration
        self.asset_manager = asset_manager
        if self.asset_manager:
            self.asset_manager.asset_imported.connect(self.on_asset_changed)
            self.asset_manager.asset_deleted.connect(self.on_asset_changed)
            self.asset_manager.asset_updated.connect(self.on_asset_changed)

        # Zip-related attributes
        self._original_zip_path = None
        self._temp_extraction_dir = None
        self._auto_save_as_zip = False  # NEW: Auto-save as zip preference
        # Opening a .zip project extracts a full copy to a tempfile.mkdtemp dir.
        # Switching/creating/closing a project rmtrees the previous one (see
        # _reset_zip_state) and the IDE closeEvent sweeps it too, but quitting
        # without going through closeEvent (Ctrl+C, crash, headless) would leak
        # the currently-open zip's extraction. Register a process-exit sweep so
        # whatever _temp_extraction_dir holds at quit time is removed (L7).
        atexit.register(self._cleanup_temp_extraction_atexit)
        # Rooms whose instances were materialized into memory this session.
        # For these, an empty in-memory instance list is authoritative (the user
        # emptied the room) and must NOT be overwritten with the stale file copy.
        self._rooms_loaded_this_session = set()

        # Auto-save timer (parented to self for deterministic cleanup)
        self.auto_save_timer = QTimer(self)
        self.auto_save_timer.timeout.connect(self.auto_save)
        self.auto_save_enabled = True
        self.auto_save_interval = 30000  # 30 seconds

    def create_project(self, project_name: str, location: str, template: str = "empty",
                       description: str = "") -> bool:
        """
        Create a new project (compatibility wrapper for IDE)

        Args:
            project_name: Name of the project
            location: Parent directory where project folder will be created
            template: Project template id ("empty", "gameover", ...) or display name
            description: Optional project description, persisted into project.json (L8)

        Returns:
            bool: True if successful, False otherwise
        """
        location_path = Path(location)
        return self.create_new_project(project_name, location_path, template, description)

    def set_asset_manager(self, asset_manager):
        """Set or update the asset manager reference"""
        if self.asset_manager:
            # Disconnect old signals safely
            try:
                self.asset_manager.asset_imported.disconnect(self.on_asset_changed)
                self.asset_manager.asset_deleted.disconnect(self.on_asset_changed)
                self.asset_manager.asset_updated.disconnect(self.on_asset_changed)
            except (RuntimeError, TypeError):
                pass  # Ignore if signals weren't connected

        self.asset_manager = asset_manager

        if self.asset_manager:
            # Connect new signals
            self.asset_manager.asset_imported.connect(self.on_asset_changed)
            self.asset_manager.asset_deleted.connect(self.on_asset_changed)
            self.asset_manager.asset_updated.connect(self.on_asset_changed)

            # Update asset manager with current project if one is loaded
            if self.current_project_path:
                self.asset_manager.set_project_directory(self.current_project_path)

    def create_new_project(self, project_name: str, location: Path, template: str = "empty",
                           description: str = "") -> bool:
        """Create a new project at the specified location"""
        try:
            project_path = Path(location) / project_name

            # Check if directory already exists
            if project_path.exists():
                self.status_changed.emit(f"Directory {project_path} already exists")
                return False

            # Create project directory
            project_path.mkdir(parents=True, exist_ok=True)

            # Create asset directories
            self._create_project_structure(project_path)

            # Create default project data
            project_data = self._create_default_project_data(project_name)
            self._apply_project_template(project_data, template)
            # Persist the New Project description, if any (L8). Omit the key
            # entirely when empty so blank descriptions don't litter project.json.
            if description:
                project_data["description"] = description

            # Save project file
            project_file = project_path / self.PROJECT_FILE
            _atomic_write_json(project_file, project_data)

            # A brand-new project is never zip-backed (audit H2)
            self._reset_zip_state()

            # Update asset manager with new project location
            if self.asset_manager:
                self.asset_manager.set_project_directory(project_path)
                self.asset_manager.load_assets_from_project_data(project_data)

            # Update internal state
            self.current_project_path = project_path
            self.current_project_data = project_data
            self.is_dirty_flag = False

            # Every room of a freshly created project exists only in memory,
            # so the in-memory instance list is authoritative from the start —
            # without this, emptying a room after the first save would
            # resurrect its instances from the room file (audit H3).
            self._rooms_loaded_this_session = set(
                project_data.get('assets', {}).get('rooms', {}).keys())

            # Start auto-save
            if self.auto_save_enabled:
                self.auto_save_timer.start(self.auto_save_interval)

            self.project_created.emit(project_path, project_data)
            self.status_changed.emit(f"Created project: {project_name}")

            return True

        except Exception as e:
            self.status_changed.emit(f"Failed to create project: {str(e)}")
            return False

    def open_project(self, project_path: Path) -> bool:
        """Open an existing project"""
        return self.load_project(project_path)

    def load_project(self, project_path: Path) -> bool:
        """Load an existing project (compatibility method)"""
        self.last_load_format_error = None
        try:
            project_path = Path(project_path)

            # Check if project file exists
            project_file = project_path / self.PROJECT_FILE
            if not project_file.exists():
                self.status_changed.emit(f"Project file not found: {project_file}")
                return False

            # Load project data with object_pairs_hook to preserve order
            with open(project_file, 'r', encoding='utf-8') as f:
                from collections import OrderedDict
                project_data = json.load(f, object_pairs_hook=OrderedDict)

            # Format-version guard — must run immediately after parsing,
            # before any further processing (asset-file merges, migration,
            # validation) could touch a project this build doesn't fully
            # understand and later resave over it, stripping fields it
            # doesn't recognize. A too-new project is refused outright, not
            # silently degraded.
            try:
                check_project_format(project_data)
            except ProjectTooNewError as e:
                self.last_load_format_error = e.fmt
                self.status_changed.emit(
                    f"This project needs a newer version of PyGameMaker "
                    f"(format {e.fmt[0]}.{e.fmt[1]})"
                )
                return False
            # Template rooms flagged "end_room" (game over screen) never start the game.
            if isinstance(project_data.get('assets', {}).get('rooms'), dict):
                project_data['assets']['rooms'] = end_rooms_last(project_data['assets']['rooms'])

            # Load asset data from separate files if they exist
            self._load_rooms_from_files(project_path, project_data)
            self._load_objects_from_files(project_path, project_data)
            self._load_sprites_from_files(project_path, project_data)
            self._load_registered_types_from_files(project_path, project_data)

            # Normalise legacy add_score/add_lives/add_health actions to the
            # consolidated set_*(relative=True) form so older projects edit and
            # run identically with a single Relative-checkbox action.
            from events.action_types import migrate_legacy_actions
            migrated = migrate_legacy_actions(project_data)
            if migrated:
                logger.info(f"Migrated {migrated} legacy add_* action(s) to set_*(relative=True)")

            # Validate project data
            if not self._validate_project_data(project_data):
                self.status_changed.emit("Invalid project file format")
                return False

            # Switching to a different project must forget zip-backed save
            # state (audit H2) — but a reload of the SAME zip-backed project
            # (force_project_refresh passes the temp extraction dir back in)
            # keeps it.
            if (self._temp_extraction_dir
                    and project_path.resolve() != Path(self._temp_extraction_dir).resolve()):
                self._reset_zip_state()

            # Update asset manager with project location FIRST
            if self.asset_manager:
                self.asset_manager.set_project_directory(project_path)
                self.asset_manager.load_assets_from_project_data(project_data)

            # Update internal state
            self.current_project_path = project_path
            self.current_project_data = project_data
            self.is_dirty_flag = False

            # Reclaim any rollback snapshots orphaned by a prior crashed/killed
            # save of this project (they accumulate as .<name>.bak-* siblings).
            self._sweep_orphan_snapshots(project_path)

            # Start auto-save
            if self.auto_save_enabled:
                self.auto_save_timer.start(self.auto_save_interval)

            # Emit signal with project data
            self.project_loaded.emit(project_path, project_data)
            self.status_changed.emit(f"Opened project: {project_path.name}")

            return True

        except Exception as e:
            self.status_changed.emit(f"Failed to open project: {str(e)}")
            return False

    def merge_imported_assets_from_disk(self) -> list:
        """Fold newly-imported assets from the on-disk project.json into the
        live in-memory model.

        ``ResourcePackager.import_object`` / ``import_room`` write the imported
        asset (and any dependency backgrounds/objects/sprites) straight into
        project.json on disk; they never touch this in-memory model. A full
        ``load_project`` would surface them but also tears down open editors and
        discards unsaved in-memory edits — the very reason
        ``AssetTreeWidget.force_project_refresh`` deliberately avoids hitting
        disk (audit H13/H14). So instead we ADD only the asset keys present on
        disk but missing from memory, leaving every existing entry (and its
        unsaved edits) untouched.

        Both the in-memory ``current_project_data`` and the asset manager's
        ``assets_cache`` are updated, because ``force_project_refresh`` rebuilds
        ``current_project_data["assets"]`` from the cache
        (``save_assets_to_project_data``) — a cache that still lacked the import
        would otherwise wipe the freshly-added entry straight back out.

        Returns the list of ``(asset_type, name)`` pairs added.
        """
        from collections import OrderedDict

        added: list = []
        if not self.current_project_path or not self.current_project_data:
            return added

        project_file = self.current_project_path / self.PROJECT_FILE
        if not project_file.exists():
            return added

        try:
            with open(project_file, 'r', encoding='utf-8') as f:
                disk_data = json.load(f, object_pairs_hook=OrderedDict)
        except (OSError, ValueError) as e:
            logger.warning(f"merge_imported_assets_from_disk: could not read {project_file}: {e}")
            return added

        disk_assets = disk_data.get('assets', {})
        if not isinstance(disk_assets, dict):
            return added

        mem_assets = self.current_project_data.setdefault('assets', {})
        cache = self.asset_manager.assets_cache if self.asset_manager else None

        for asset_type, disk_entries in disk_assets.items():
            if not isinstance(disk_entries, dict):
                continue
            mem_entries = mem_assets.setdefault(asset_type, {})
            cache_entries = None
            if cache is not None:
                cache_entries = cache.setdefault(asset_type, OrderedDict())
            for name, entry in disk_entries.items():
                in_memory = name in mem_entries
                in_cache = cache_entries is not None and name in cache_entries
                if in_memory or in_cache:
                    continue
                mem_entries[name] = entry
                if cache_entries is not None:
                    cache_entries[name] = entry
                added.append((asset_type, name))

        if added:
            logger.debug(f"Merged {len(added)} imported asset(s) from disk: {added}")
        return added

    def _load_rooms_from_files(self, project_path: Path, project_data: dict) -> None:
        """Load room instance data from separate files in rooms/ directory"""
        rooms_dir = project_path / "rooms"

        # Fresh session for this project: forget which rooms were loaded.
        self._rooms_loaded_this_session = set()

        if not rooms_dir.exists():
            logger.debug("No rooms/ directory found, using embedded room data")
            return

        rooms_data = project_data.get('assets', {}).get('rooms', {})

        for room_name, room_data in list(rooms_data.items()):
            room_file = _safe_asset_path(rooms_dir, room_name)
            if room_file is None:
                continue

            # Handle case where room_data is a string path reference
            if isinstance(room_data, str):
                # Convert string reference to dict that can be populated
                room_data = {"name": room_name, "asset_type": "room"}
                rooms_data[room_name] = room_data

            if room_file.exists():
                try:
                    with open(room_file, 'r', encoding='utf-8') as f:
                        from collections import OrderedDict
                        file_room_data = json.load(f, object_pairs_hook=OrderedDict)

                    # Merge file data into room data (file takes precedence for instances)
                    instance_count = merge_room_file(room_data, file_room_data)
                    if instance_count is not None:
                        # We read the room's instances into memory this session.
                        self._rooms_loaded_this_session.add(room_name)
                        logger.debug(f"📂 Loaded room: {room_name} ({instance_count} instances from file)")

                    # Clean up external file marker
                    if '_external_file' in room_data:
                        del room_data['_external_file']

                except Exception as e:
                    logger.warning(f"⚠️ Failed to load room file {room_file}: {e}")
            else:
                # No external file - check if instances are embedded (legacy format)
                if room_data.get('instances'):
                    self._rooms_loaded_this_session.add(room_name)
                    logger.debug(f"📂 Room {room_name}: using embedded instances ({len(room_data['instances'])} instances)")
                else:
                    logger.warning(f"⚠️ Room {room_name}: no instances found")

    def _load_objects_from_files(self, project_path: Path, project_data: dict) -> None:
        """Load object data from separate files in objects/ directory"""
        objects_dir = project_path / "objects"

        if not objects_dir.exists():
            logger.debug("No objects/ directory found, using embedded object data")
            return

        objects_data = project_data.get('assets', {}).get('objects', {})

        for object_name, object_data in list(objects_data.items()):
            object_file = _safe_asset_path(objects_dir, object_name)
            if object_file is None:
                continue

            # Handle case where object_data is a string path reference
            if isinstance(object_data, str):
                # Convert string reference to dict that can be populated
                object_data = {"name": object_name, "asset_type": "object"}
                objects_data[object_name] = object_data

            if object_file.exists():
                try:
                    with open(object_file, 'r', encoding='utf-8') as f:
                        from collections import OrderedDict
                        file_object_data = json.load(f, object_pairs_hook=OrderedDict)

                    # Merge file data into object data (file takes precedence)
                    event_count = merge_object_file(object_data, file_object_data)
                    logger.debug(f"📂 Loaded object: {object_name} ({event_count} events from file)")

                    # Clean up external file marker
                    if '_external_file' in object_data:
                        del object_data['_external_file']

                except Exception as e:
                    logger.warning(f"⚠️ Failed to load object file {object_file}: {e}")
            else:
                # No external file - use embedded data
                if object_data.get('events'):
                    logger.debug(f"📂 Object {object_name}: using embedded events")

    def _load_sprites_from_files(self, project_path: Path, project_data: dict) -> None:
        """Load sprite data from separate files in sprites/ directory"""
        sprites_dir = project_path / "sprites"

        if not sprites_dir.exists():
            logger.debug("No sprites/ directory found, using embedded sprite data")
            return

        sprites_data = project_data.get('assets', {}).get('sprites', {})

        for sprite_name, sprite_data in sprites_data.items():
            sprite_file = _safe_asset_path(sprites_dir, sprite_name)
            if sprite_file is None:
                continue

            if sprite_file.exists():
                try:
                    with open(sprite_file, 'r', encoding='utf-8') as f:
                        from collections import OrderedDict
                        file_sprite_data = json.load(f, object_pairs_hook=OrderedDict)

                    # Merge file data into sprite data (file takes precedence).
                    # Single-sourced whitelist so all loaders stay in sync (L6).
                    from utils.project_file_merge import merge_sprite_file
                    merge_sprite_file(sprite_data, file_sprite_data)

                    # Handle frames as either a list or an integer count
                    frames_data = file_sprite_data.get('frames', [])
                    if isinstance(frames_data, int):
                        frame_count = frames_data
                    elif isinstance(frames_data, list):
                        frame_count = len(frames_data)
                    else:
                        frame_count = 1
                    logger.debug(f"📂 Loaded sprite: {sprite_name} ({frame_count} frames from file)")

                    # Clean up external file marker
                    if '_external_file' in sprite_data:
                        del sprite_data['_external_file']

                except Exception as e:
                    logger.warning(f"⚠️ Failed to load sprite file {sprite_file}: {e}")

    def save_project(self, project_path: Optional[Path] = None) -> bool:
        """
        Save the current project
        If auto-save-as-zip is enabled and project was loaded from zip,
        saves directly back to the zip file
        """
        if not self.current_project_path and not project_path:
            self.status_changed.emit("No project to save")
            return False

        try:
            # Check if we should save as zip
            if self._auto_save_as_zip and self._original_zip_path and not project_path:
                logger.debug(f"💾 Auto-saving to zip: {self._original_zip_path}")
                return self._save_to_zip()
            else:
                # Regular folder save
                return self._save_to_folder(project_path)

        except Exception as e:
            logger.error(f"Save failed: {e}")
            import traceback
            traceback.print_exc()
            self.status_changed.emit(f"Failed to save project: {str(e)}")
            return False

    # Top-level paths a folder save mutates. They are snapshotted before the
    # multi-file write and restored if any write fails, so a partial save
    # can't leave a previously-good project corrupted on disk. This mirrors
    # the backup/restore the zip save path already performs (_save_to_zip);
    # the folder path historically had none — each individual file is written
    # atomically (tmp + os.replace), but there was no transaction *across*
    # files, so a failure on file 3 of 10 left files 1–2 committed with no
    # way back.
    @property
    def _SAVE_MANAGED_NAMES(self) -> tuple:
        return side_file_type_names() + (self.PROJECT_FILE,)

    def _snapshot_for_rollback(self, save_path: Path) -> Optional[Path]:
        """Copy the save-managed paths to a temp dir so the save can roll back.

        Returns the backup directory, or ``None`` if there is nothing to back
        up (e.g. a brand-new project with no prior on-disk state — a partial
        first save destroys no pre-existing good data, so rollback is moot).
        """
        import tempfile

        if not save_path.exists():
            return None

        present = [n for n in self._SAVE_MANAGED_NAMES if (save_path / n).exists()]
        if not present:
            return None

        # Sibling temp dir (same filesystem as the project, never inside it so
        # the save loop and the samples guard don't see it). When the sibling
        # location isn't writable, fall back to the system temp dir: a project
        # saved to the ROOT of a USB stick has /media/<user>/ as its parent,
        # which is root-owned, and failing the snapshot there cancelled every
        # save of that project (classroom report, 2026-10-07).
        prefix = f".{save_path.name}.bak-"
        try:
            backup_dir = Path(tempfile.mkdtemp(prefix=prefix,
                                               dir=str(save_path.parent)))
        except OSError as e:
            logger.debug(f"Sibling snapshot dir unavailable ({e}); "
                         "using the system temp dir")
            backup_dir = Path(tempfile.mkdtemp(prefix=prefix))
        try:
            for name in present:
                src = save_path / name
                dst = backup_dir / name
                if src.is_dir():
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
        except Exception:
            # mkdtemp created the dir before the copy ran; if the copy fails
            # partway (e.g. a file locked by Dropbox/AV on a synced folder) the
            # method raises before returning, so the caller never learns about
            # the dir. Remove the half-built snapshot here so it can't orphan as
            # a visible .<name>.bak-* sibling, then re-raise for the save to
            # handle.
            shutil.rmtree(backup_dir, ignore_errors=True)
            raise
        return backup_dir

    def _restore_from_snapshot(self, save_path: Path, backup_dir: Path) -> None:
        """Revert the save-managed paths to the snapshot taken before the save.

        For each managed name: drop whatever the failed save left on disk, then
        restore the backup if one exists. Names with no backup were created by
        the failed save and are simply removed, returning the project to its
        exact pre-save state.
        """
        for name in self._SAVE_MANAGED_NAMES:
            live = save_path / name
            backup = backup_dir / name
            try:
                if live.is_dir():
                    shutil.rmtree(live, ignore_errors=True)
                elif live.exists():
                    live.unlink()
                if backup.is_dir():
                    shutil.copytree(backup, live)
                elif backup.exists():
                    shutil.copy2(backup, live)
            except OSError as restore_err:
                # Best-effort: a restore failure shouldn't mask the original
                # save error, but it must be loud — the project may now be
                # inconsistent on disk.
                logger.error(f"Rollback failed for {live}: {restore_err}")

    def _sweep_orphan_snapshots(self, save_path: Path) -> None:
        """Delete stale rollback snapshots left by a crashed/killed save.

        A save's snapshot lives only for the duration of that save (it's
        discarded in _save_to_folder's finally), so any ``.<name>.bak-*``
        sibling still present when the project is (re)loaded is an orphan — from
        a hard process kill, power loss, or a synced-folder lock that defeated
        the in-save cleanup. This is the one cause the save path can't prevent,
        so we reclaim it on load instead.

        Safe against a live save: this is a single-process desktop app, so load
        and save share the GUI thread and can't overlap. iterdir + prefix match
        (not glob) so a project name containing glob metacharacters can't widen
        or break the match.
        """
        try:
            prefix = f".{save_path.name}.bak-"
            for entry in save_path.parent.iterdir():
                if entry.name.startswith(prefix) and entry.is_dir():
                    shutil.rmtree(entry, ignore_errors=True)
                    logger.debug(f"Swept orphan save snapshot: {entry.name}")
        except OSError as e:
            logger.debug(f"Orphan-snapshot sweep skipped for {save_path}: {e}")

    def _save_to_folder(self, project_path: Optional[Path] = None) -> bool:
        """Save project to folder"""
        backup_dir: Optional[Path] = None
        save_path: Optional[Path] = None
        try:
            save_path = Path(project_path) if project_path else self.current_project_path
            project_file = save_path / self.PROJECT_FILE

            # Defensive guard: refuse to write into the bundled examples/
            # folder. PyGameMakerIDE.load_project should have promoted
            # the project to a working copy before reaching us, but this
            # guard catches future regressions (e.g. someone wiring a
            # save through a different code path) before the IDE
            # overwrites the bundled sample files in the repo.
            try:
                save_path_resolved = save_path.resolve()
                # examples/ lives at <repo>/samples/ — two levels up from
                # this file (core/project_manager.py).
                samples_dir = (Path(__file__).resolve().parent.parent / 'examples').resolve()
                if save_path_resolved.is_relative_to(samples_dir):
                    logger.error(
                        f"Refusing to save into bundled examples/ folder: "
                        f"{save_path_resolved}. The IDE should have promoted "
                        f"this project to a working copy before saving."
                    )
                    return False
            except (ValueError, OSError):
                pass  # path comparison failed; fall through and try the save

            logger.debug(f"Saving project to {project_file}")

            # Update project metadata
            self.current_project_data["modified"] = datetime.now().isoformat()

            # Get latest asset data from asset manager (preserves order)
            if self.asset_manager:
                self.asset_manager.save_assets_to_project_data(self.current_project_data)

            # Snapshot the on-disk project before the multi-file write so a
            # failure partway through can be rolled back instead of leaving a
            # half-updated project.
            backup_dir = self._snapshot_for_rollback(save_path)

            # Save rooms to separate files
            self._save_rooms_to_files(save_path)

            # Save objects to separate files (if objects/ directory exists)
            self._save_objects_to_files(save_path)

            # Save sprites to separate files (if sprites/ directory exists)
            self._save_sprites_to_files(save_path)

            # Save registered side-file asset types (core/asset_types)
            self._save_registered_types_to_files(save_path)

            # Create a copy of project data without room instance data for main file
            # (room metadata stays in project.json, instance data goes to room files)
            project_data_for_save = self._prepare_project_data_for_save(save_path)

            # Save main project file (without room instance data)
            _atomic_write_json(project_file, project_data_for_save)

            logger.info(f"💾 Saved project: {project_file}")

            # Update state
            self.is_dirty_flag = False
            if project_path:
                self.current_project_path = save_path

            self.project_saved.emit()
            self.dirty_changed.emit(False)
            self.status_changed.emit(f"Saved project: {save_path.name}")

            return True

        except Exception as e:
            logger.error(f"Folder save failed: {e}")
            import traceback
            traceback.print_exc()
            if backup_dir is not None and save_path is not None:
                logger.warning("Rolling back partial save to last good on-disk state")
                self._restore_from_snapshot(save_path, backup_dir)
            return False

        finally:
            # Always discard the snapshot — on success, on a caught failure
            # (after the except restored from it), and on a propagating
            # SystemExit/KeyboardInterrupt (e.g. the IDE closed mid-save). That
            # last case skipped both the success and except branches before, and
            # is what orphaned .<name>.bak-* dirs into the Projects folder.
            if backup_dir is not None:
                shutil.rmtree(backup_dir, ignore_errors=True)

    def _save_rooms_to_files(self, project_path: Path) -> None:
        """Save each room's instance data to a separate file in rooms/ directory

        IMPORTANT: If a room file already exists with instances and current_project_data
        has empty instances, preserve the existing file's instances to avoid data loss.
        """
        rooms_dir = project_path / "rooms"
        rooms_dir.mkdir(exist_ok=True)

        rooms_data = self.current_project_data.get('assets', {}).get('rooms', {})

        for room_name, room_data in rooms_data.items():
            room_file = _safe_asset_path(rooms_dir, room_name)
            if room_file is None:
                continue

            # Check if we're about to overwrite a file with good data
            instances_to_save = room_data.get('instances', [])

            if (not instances_to_save and room_file.exists()
                    and room_name not in self._rooms_loaded_this_session):
                # Current data has no instances and we never loaded this room's
                # instances into memory this session — the empty list is "not
                # loaded", not "user emptied it", so preserve the file's data.
                # (If the room WAS loaded, an empty list is authoritative and we
                # let it save through, otherwise emptying a room never sticks.)
                try:
                    with open(room_file, 'r', encoding='utf-8') as f:
                        existing_data = json.load(f)
                    existing_instances = existing_data.get('instances', [])
                    if existing_instances:
                        # Merge: use current metadata but preserve existing instances
                        logger.warning(f"⚠️ Preserving {len(existing_instances)} instances from existing file for {room_name}")
                        room_data_to_save = dict(room_data)
                        room_data_to_save['instances'] = existing_instances
                        _atomic_write_json(room_file, room_data_to_save)
                        logger.debug(f"💾 Saved room: {room_name} ({len(existing_instances)} instances preserved)")
                        continue
                except Exception as e:
                    logger.warning(f"⚠️ Could not read existing room file {room_file}: {e}")

            # Save full room data including instances
            _atomic_write_json(room_file, room_data)

            # The file now mirrors memory, so memory stays authoritative for
            # the rest of the session — covers rooms whose file first appears
            # mid-session (new projects, legacy projects with no rooms/ dir
            # at load) (audit H3).
            self._rooms_loaded_this_session.add(room_name)

            logger.debug(f"💾 Saved room: {room_name} ({len(instances_to_save)} instances)")

    def _save_objects_to_files(self, project_path: Path) -> None:
        """Save each object's data to a separate file in objects/ directory

        Only saves if objects/ directory already exists (to maintain compatibility
        with projects that don't use external object files).
        """
        objects_dir = project_path / "objects"

        # Only save to external files if the directory already exists
        # This maintains backward compatibility with projects that don't use this feature
        if not objects_dir.exists():
            logger.debug(f"💾 DEBUG _save_objects_to_files: objects_dir does not exist: {objects_dir}")
            return

        objects_data = self.current_project_data.get('assets', {}).get('objects', {})
        logger.debug(f"💾 DEBUG _save_objects_to_files: Found {len(objects_data)} objects to save")

        for object_name, object_data in objects_data.items():
            object_file = _safe_asset_path(objects_dir, object_name)
            if object_file is None:
                continue

            # Save full object data including events
            _atomic_write_json(object_file, object_data)

            event_count = len(object_data.get('events', {}))
            logger.debug(f"💾 Saved object: {object_name} ({event_count} events)")

    def _save_sprites_to_files(self, project_path: Path) -> None:
        """Save each sprite's metadata to a separate file in sprites/ directory

        Only saves if sprites/ directory already exists (to maintain compatibility
        with projects that don't use external sprite files).
        """
        sprites_dir = project_path / "sprites"

        if not sprites_dir.exists():
            logger.debug(f"💾 DEBUG _save_sprites_to_files: sprites_dir does not exist: {sprites_dir}")
            return

        sprites_data = self.current_project_data.get('assets', {}).get('sprites', {})
        logger.debug(f"💾 DEBUG _save_sprites_to_files: Found {len(sprites_data)} sprites to save")

        for sprite_name, sprite_data in sprites_data.items():
            sprite_file = _safe_asset_path(sprites_dir, sprite_name)
            if sprite_file is None:
                continue

            _atomic_write_json(sprite_file, sprite_data)

            logger.debug(f"💾 Saved sprite: {sprite_name}")

    def _load_registered_types_from_files(self, project_path: Path, project_data: dict) -> None:
        """Merge each registered side-file asset type's ``<plural>/<name>.json``
        into its project.json entry (core/asset_types)."""
        for spec in get_registered_asset_types():
            type_dir = project_path / spec.dir_name
            if not type_dir.exists():
                continue

            entries = project_data.get('assets', {}).get(spec.plural, {})

            for name, data in list(entries.items()):
                side_file = _safe_asset_path(type_dir, name)
                if side_file is None:
                    continue

                if isinstance(data, str):
                    data = {"name": name, "asset_type": spec.singular}
                    entries[name] = data

                if side_file.exists():
                    try:
                        with open(side_file, 'r', encoding='utf-8') as f:
                            file_data = json.load(f)
                        for key in spec.file_keys:
                            if key in file_data:
                                data[key] = file_data[key]
                        if '_external_file' in data:
                            del data['_external_file']
                        logger.debug(f"Loaded {spec.singular}: {name}")
                    except Exception as e:
                        logger.warning(f"Failed to load {spec.singular} file {side_file}: {e}")

    def _save_registered_types_to_files(self, project_path: Path) -> None:
        """Write each registered side-file asset to ``<plural>/<name>.json``."""
        for spec in get_registered_asset_types():
            entries = self.current_project_data.get('assets', {}).get(spec.plural, {})
            if not entries:
                continue

            type_dir = project_path / spec.dir_name
            type_dir.mkdir(exist_ok=True)

            for name, data in entries.items():
                side_file = _safe_asset_path(type_dir, name)
                if side_file is None:
                    continue
                _atomic_write_json(side_file, data)
                logger.debug(f"Saved {spec.singular}: {name}")

    def _prepare_project_data_for_save(self, save_path: Optional[Path] = None) -> dict:
        """Prepare project data for saving - rooms store only metadata, not instances"""
        from copy import deepcopy

        # Deep copy to avoid modifying the live data
        data = deepcopy(self.current_project_data)

        # For rooms, only keep metadata (not instances) in main project.json
        if 'assets' in data and 'rooms' in data['assets']:
            data['assets']['rooms'] = end_rooms_last(data['assets']['rooms'])
            rooms = data['assets']['rooms']
            for room_name, room_data in rooms.items():
                # Keep room metadata but remove instances (they're in separate files)
                if 'instances' in room_data:
                    # Store instance count for reference
                    room_data['instance_count'] = len(room_data['instances'])
                    room_data['instances'] = []  # Clear instances from main file
                    room_data['_external_file'] = f"rooms/{room_name}.json"

        # For objects, strip the one genuinely heavy field (events -- nested
        # action trees; can be the bulk of a large project.json) the same
        # way rooms strip instances. Everything else (sprite/visible/solid/
        # persistent/depth/parent/mask/dates) stays embedded as lightweight
        # browsable metadata -- deliberately NOT the same as rooms, whose
        # only heavy field IS instances. Gated on the objects/ dir existing,
        # matching _save_objects_to_files' own gate: _save_objects_to_files
        # already ran above and wrote every object's full body (including
        # events) to its own file whenever that's true, so every loader
        # that merges objects/<name>.json (core/project_manager.py,
        # runtime/game_runner.py, export/base_exporter.py,
        # export/HTML5/html5_exporter.py, export/android/android_exporter.py,
        # export/ios/ios_exporter.py, extensions/thymio/export/aseba_exporter.py,
        # utils/resource_packager.py, extensions/thymio/editor/__init__.py,
        # widgets/asset_tree/asset_operations.py's legacy delete path --
        # audited 2026-08-14, see TODO.md) already restores it. A project
        # with no objects/ dir (legacy/embedded-only) is left untouched.
        if (save_path is not None and (Path(save_path) / "objects").exists()
                and 'assets' in data and 'objects' in data['assets']):
            objects = data['assets']['objects']
            for object_name, object_data in objects.items():
                if isinstance(object_data, dict) and 'events' in object_data:
                    object_data['events'] = {}
                    object_data['_external_file'] = f"objects/{object_name}.json"

        # For sprites, strip the WHOLE body to a lightweight stub -- unlike
        # objects (which keep everything except events), sprites have no
        # single risky subfield; they're small pure metadata with no pixel
        # data, so nothing is worth keeping embedded. Same gate/pattern as
        # objects above: _save_sprites_to_files already wrote every sprite's
        # full body to sprites/<name>.json (whenever sprites/ exists -- true
        # for every project created since sprites/ is part of
        # DEFAULT_PROJECT_STRUCTURE, false only for a legacy project that
        # predates it), and every loader that merges sprites/<name>.json
        # (core/project_manager.py's and runtime/game_runner.py's own
        # _load_sprites_from_files, export/HTML5/html5_exporter.py,
        # export/base_exporter.py's BaseKivyExporter, export/ios/ios_exporter.py,
        # utils/resource_packager.py -- audited 2026-08-15, see TODO.md)
        # already restores it.
        if (save_path is not None and (Path(save_path) / "sprites").exists()
                and 'assets' in data and 'sprites' in data['assets']):
            sprites = data['assets']['sprites']
            for sprite_name, sprite_data in sprites.items():
                if isinstance(sprite_data, dict):
                    sprites[sprite_name] = {
                        'name': sprite_data.get('name', sprite_name),
                        'asset_type': sprite_data.get('asset_type', 'sprite'),
                        '_external_file': f"sprites/{sprite_name}.json",
                    }

        # Registered side-file types keep only their summary in project.json;
        # the stripped keys live in <plural>/<name>.json (core/asset_types).
        for spec in get_registered_asset_types():
            if 'assets' in data and spec.plural in data['assets']:
                for name, entry in data['assets'][spec.plural].items():
                    for key in spec.strip_keys:
                        entry.pop(key, None)
                    entry['_external_file'] = f"{spec.dir_name}/{name}.json"

        # Record which extensions this project's actions depend on. Auto-derived
        # from the used action names so it stays accurate; omitted when empty so
        # a non-extension project.json isn't littered (a file without the line is
        # fine — the load-time warning re-derives from the live actions anyway).
        #
        # required_extensions_for_project() can only NAME an extension whose
        # manifest is readable — i.e. one present in extensions/ on THIS
        # machine, enabled or not. If a project was saved by an editor that
        # HAD, say, a "3D" extension installed, and is resaved by one that
        # doesn't have it at all, a naive `reqs = required_extensions_for_
        # project(data)` comes back without "threed" even though the actual
        # threed actions are still sitting untouched in assets.objects — the
        # dependency record would be silently wiped while the thing it
        # describes survives, exactly the manifest fidelity bug the 2.0
        # extension-compat plan (docs/extension_compat_2_0/PLAN.md, Task 2)
        # exists to prevent. So: only DROP an existing entry this editor can
        # positively verify is stale (the extension IS installed here and
        # recomputation shows its actions are genuinely no longer used);
        # unconditionally keep any entry for an extension this editor has no
        # manifest for at all, since it structurally cannot tell whether
        # that dependency is still real.
        try:
            from events.plugin_loader import (required_extensions_for_project,
                                               list_available_extensions)
            reqs = set(required_extensions_for_project(data))
            existing = set(data.get('requires_extensions') or [])
            installed_folders = {info['folder'] for info in list_available_extensions()}
            unverifiable = existing - installed_folders
            combined = sorted(reqs | unverifiable)
            if combined:
                data['requires_extensions'] = combined
            else:
                data.pop('requires_extensions', None)   # drop a now-stale record
        except Exception as exc:
            logger.debug(f"Could not derive requires_extensions: {exc}")

        return data

    def _save_to_zip(self) -> bool:
        """Save project directly to zip file"""
        try:
            if not self._original_zip_path:
                logger.warning("No original zip path")
                return False

            # First save to the temporary extraction directory
            if not self._save_to_folder():
                return False

            # Then re-compress the temp directory back to the original zip
            # Create backup of original zip
            backup_path = self._original_zip_path.with_suffix('.zip.bak')
            shutil.copy2(self._original_zip_path, backup_path)

            # Compress temp directory to original zip location
            if ProjectCompressor.compress_project(self._temp_extraction_dir, self._original_zip_path):
                # Remove backup on success
                backup_path.unlink()
                logger.info(f"✅ Project saved to zip: {self._original_zip_path}")
                return True
            else:
                # Restore backup on failure
                backup_path.replace(self._original_zip_path)
                logger.error("❌ Failed to save to zip, backup restored")
                return False

        except Exception as e:
            logger.error(f"Error saving to zip: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _reset_zip_state(self):
        """Forget zip-backed save state from a previously opened .zip project.

        Without this, save_project() keeps taking the zip branch after the
        user switches to another project, silently rewriting the OLD zip
        from its stale temp extraction on every Ctrl+S / auto-save — and
        reporting THAT result as the save verdict (audit H2). Must run
        whenever a different project becomes current.
        """
        if self._temp_extraction_dir and Path(self._temp_extraction_dir).exists():
            logger.debug(f"🧹 Cleaning up temp extraction: {self._temp_extraction_dir}")
            shutil.rmtree(self._temp_extraction_dir, ignore_errors=True)
        self._original_zip_path = None
        self._temp_extraction_dir = None
        self._auto_save_as_zip = False

    def _cleanup_temp_extraction_atexit(self) -> None:
        """Remove a leftover zip-extraction temp dir at process exit.

        Registered via ``atexit`` in ``__init__`` so the temp copy of the
        currently-open .zip project is swept even when the IDE quits without
        ever calling ``close_project`` (the normal closeEvent path). Best
        effort — never raises (interpreter shutdown is in progress).
        """
        try:
            temp_dir = getattr(self, '_temp_extraction_dir', None)
            if temp_dir and Path(temp_dir).exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception:
            pass

    def close_project(self) -> bool:
        """Close the current project"""
        try:
            # Stop auto-save
            self.auto_save_timer.stop()

            # Cleanup temp files from zip extraction
            self._reset_zip_state()

            # Clear asset manager
            if self.asset_manager:
                self.asset_manager.set_project_directory(None)

            # Clear internal state
            self.current_project_path = None
            self.current_project_data = {}
            self.is_dirty_flag = False

            self.project_closed.emit()
            self.dirty_changed.emit(False)
            self.status_changed.emit("Project closed")

            return True

        except Exception as e:
            self.status_changed.emit(f"Failed to close project: {str(e)}")
            return False

    def get_current_project_data(self) -> Dict[str, Any]:
        """Get the current project data"""
        return self.current_project_data.copy()

    def get_project_info(self) -> Dict[str, Any]:
        """Get information about the current project"""
        if not self.current_project_path:
            return {}

        info = {
            "name": self.current_project_data.get("name", "Unknown"),
            "path": str(self.current_project_path),
            "version": self.current_project_data.get("version", "Unknown"),
            "created": self.current_project_data.get("created", "Unknown"),
            "modified": self.current_project_data.get("modified", "Unknown"),
            "is_dirty": self.is_dirty_flag
        }

        # Add asset counts
        assets = self.current_project_data.get("assets", {})
        for asset_type in self._project_structure().keys():
            info[f"{asset_type}_count"] = len(assets.get(asset_type, {}))

        return info

    def mark_dirty(self):
        """Mark the project as having unsaved changes"""
        if not self.is_dirty_flag:
            self.is_dirty_flag = True
            self.dirty_changed.emit(True)

    def is_dirty(self) -> bool:
        """Check if the project has unsaved changes (compatibility method)"""
        return self.is_dirty_flag

    def update_custom_blocks_registry(self, source_object: str, exported_defs: Optional[dict]) -> list:
        """Merge one object's exported "My Blocks" definitions into the
        project-wide registry (docs/BLOCKLY_SCRATCH_PARITY_PLAN.md's
        2026-10-22 project-wide-sharing follow-up).

        current_project_data['custom_blocks'] is a plain top-level key
        (not under 'assets' -- it's derived metadata about objects'
        Blockly workspaces, not an asset type of its own), so it rides
        through save/load for free: load_project does a wholesale
        ``self.current_project_data = project_data`` with no key
        allowlist, and _prepare_project_data_for_save only ever mutates
        specific 'assets' subtrees, never filters other top-level keys.

        Called from core/ide/_editor_lifecycle.py's on_editor_save_requested
        whenever an object is saved. Live cross-tab broadcast (pushing the
        updated registry into every OTHER currently open object editor's
        Blockly workspace immediately, not just at that tab's next open)
        is handled by the caller via BlocklyWidget.push_shared_custom_blocks
        -- this method only owns the registry's own data, not notifying
        other widgets. Every existing registry entry previously sourced
        from this object is replaced wholesale (it may have renamed/
        deleted a definition since the last save); entries sourced from
        every OTHER object are left untouched.

        Returns a list of (name, other_source_object) collisions: a name
        this save just (re)claimed that was already registered under a
        DIFFERENT object. The save still proceeds either way (the
        project-wide-sharing design's "local always wins at generation
        time" rule means there's no ambiguity about WHICH definition a
        caller inside this object resolves to) -- cross-object name
        collisions are also actively prevented live, client-side, while
        typing (blockly_generators.js's disambiguateCustomBlockName
        AgainstShared, confirmed grounded in the vendored Blockly change-
        event API but never executed in a real browser); this return
        value is a second, fully-testable layer of defense for whatever
        that live check can't see (e.g. a project.json hand-edited
        outside the IDE, or an object saved in a session where the
        colliding name was never pushed into its page yet) -- the
        caller surfaces it as a visible warning instead of staying
        silent about a name that quietly started resolving to someone
        else's definition.
        """
        if self.current_project_data is None:
            return []
        registry = self.current_project_data.setdefault('custom_blocks', {})

        collisions = []
        for name, entry in (exported_defs or {}).items():
            if not isinstance(entry, dict):
                continue
            existing = registry.get(name)
            existing_source = existing.get('source_object') if isinstance(existing, dict) else None
            if existing_source and existing_source != source_object:
                collisions.append((name, existing_source))

        for stale_name in [name for name, entry in registry.items()
                            if isinstance(entry, dict) and entry.get('source_object') == source_object]:
            del registry[stale_name]
        for name, entry in (exported_defs or {}).items():
            if not isinstance(entry, dict):
                continue
            merged_entry = dict(entry)
            merged_entry['source_object'] = source_object
            registry[name] = merged_entry
        self.mark_dirty()
        return collisions

    def save_project_as(self, new_path: Path) -> bool:
        """Save project to a new location"""
        try:
            # If path doesn't exist, create it
            new_path.mkdir(parents=True, exist_ok=True)

            # Copy all files to new location
            if self.current_project_path:
                for item in self.current_project_path.glob('**/*'):
                    if item.is_file():
                        rel_path = item.relative_to(self.current_project_path)
                        dest_path = new_path / rel_path
                        dest_path.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(item, dest_path)

            # Update current path
            old_path = self.current_project_path
            self.current_project_path = new_path

            # Save project data to new location
            if self._save_to_folder():
                # Update asset manager
                if self.asset_manager:
                    self.asset_manager.set_project_directory(new_path)

                # The project now lives in the new folder; stop rewriting the
                # original zip on every subsequent save (audit H2).
                self._reset_zip_state()

                self.status_changed.emit(f"Project saved as: {new_path.name}")
                return True
            else:
                # Restore old path on failure
                self.current_project_path = old_path
                return False

        except Exception as e:
            logger.error(f"Error in save_project_as: {e}")
            import traceback
            traceback.print_exc()
            return False

    def auto_save(self):
        """Perform automatic save if enabled and project is dirty"""
        if self.is_dirty_flag and self.current_project_path:
            self.save_project()

    def set_auto_save(self, enabled: bool, interval: int = 30000):
        """Enable/disable auto-save with specified interval"""
        self.auto_save_enabled = enabled
        self.auto_save_interval = interval

        if enabled and self.current_project_path:
            self.auto_save_timer.start(interval)
        else:
            self.auto_save_timer.stop()

    def migrate_to_external_files(self) -> bool:
        """Migrate project to use external files for objects and rooms.

        Creates objects/ and rooms/ directories if they don't exist,
        then saves all object and room data to separate JSON files.
        This enables the modular project structure.

        Returns:
            True if migration was successful, False otherwise.
        """
        if not self.current_project_path:
            logger.error("No project loaded to migrate")
            return False

        try:
            project_path = self.current_project_path

            # Create objects/ directory if it doesn't exist
            objects_dir = project_path / "objects"
            if not objects_dir.exists():
                objects_dir.mkdir(parents=True, exist_ok=True)
                logger.debug(f"📁 Created objects directory: {objects_dir}")

            # Create rooms/ directory if it doesn't exist
            rooms_dir = project_path / "rooms"
            if not rooms_dir.exists():
                rooms_dir.mkdir(parents=True, exist_ok=True)
                logger.debug(f"📁 Created rooms directory: {rooms_dir}")

            # Save objects to external files
            objects_data = self.current_project_data.get('assets', {}).get('objects', {})
            for object_name, object_data in objects_data.items():
                object_file = _safe_asset_path(objects_dir, object_name)
                if object_file is None:
                    continue
                _atomic_write_json(object_file, object_data)
                event_count = len(object_data.get('events', {}))
                logger.debug(f"💾 Migrated object: {object_name} ({event_count} events)")

            # Save rooms to external files
            rooms_data = self.current_project_data.get('assets', {}).get('rooms', {})
            for room_name, room_data in rooms_data.items():
                room_file = _safe_asset_path(rooms_dir, room_name)
                if room_file is None:
                    continue
                _atomic_write_json(room_file, room_data)
                instance_count = len(room_data.get('instances', []))
                logger.debug(f"💾 Migrated room: {room_name} ({instance_count} instances)")

            # Now save the project (which will use the external files)
            self.save_project()

            logger.info("✅ Project migrated to external files structure")
            self.status_changed.emit("Project migrated to modular structure")
            return True

        except Exception as e:
            logger.error(f"Error migrating project: {e}")
            import traceback
            traceback.print_exc()
            return False

    def on_asset_changed(self, *args):
        """Handle asset changes from asset manager"""
        self.mark_dirty()

    def update_asset(self, asset_type: str, asset_name: str, asset_data: Dict[str, Any]) -> bool:
        """Update an asset's data with proper type handling"""
        try:
            if not self.asset_manager:
                logger.error("update_asset: no asset_manager available")
                self.status_changed.emit("No asset manager available")
                return False
            if not hasattr(self.asset_manager, 'assets_cache'):
                logger.error("update_asset: asset_manager has no assets_cache")
                self.status_changed.emit("Asset manager not properly initialized")
                return False

            # Normalize asset_type to plural for storage; asset_data['asset_type']
            # stays singular. _KNOWN_SINGULAR covers the regular cases; anything
            # outside that map gets a naive '+s' suffix.
            asset_type_plural = asset_type
            if not asset_type_plural.endswith('s'):
                asset_type_plural = asset_type_plural + 's'

            asset_type_singular = asset_type_plural[:-1] if asset_type_plural.endswith('s') else asset_type_plural
            plural_to_singular_map = {
                'sprites': 'sprite', 'sounds': 'sound', 'backgrounds': 'background',
                'objects': 'object', 'rooms': 'room',
                'scripts': 'script', 'fonts': 'font',
                'enemies': 'enemy', 'entities': 'entity',
                **plural_to_singular(),
            }
            if asset_type_plural in plural_to_singular_map:
                asset_type_singular = plural_to_singular_map[asset_type_plural]

            if asset_type_plural == 'rooms' and 'instances' in asset_data:
                # The caller (room editor save path) is handing us the
                # authoritative instance list — register the room so an
                # emptied room saves through instead of being "preserved"
                # from the stale file copy (audit H3).
                self._rooms_loaded_this_session.add(asset_name)

            existing_asset = self.asset_manager.get_asset(asset_type_plural, asset_name)

            if existing_asset:
                # Preserve important fields from existing asset
                preserved_fields = ['created', 'file_path', 'imported', 'file_hash']
                for field in preserved_fields:
                    if field in existing_asset and field not in asset_data:
                        asset_data[field] = existing_asset[field]

                # Update existing asset with new data
                existing_asset.update(asset_data)

                # Ensure correct asset_type field (singular)
                existing_asset['asset_type'] = asset_type_singular
                existing_asset['name'] = asset_name
                existing_asset['modified'] = datetime.now().isoformat()

                # Update the cache directly
                if asset_type_plural not in self.asset_manager.assets_cache:
                    self.asset_manager.assets_cache[asset_type_plural] = {}

                self.asset_manager.assets_cache[asset_type_plural][asset_name] = existing_asset

                # Emit update signal
                self.asset_manager.asset_updated.emit(asset_type_plural, asset_name, existing_asset)

            else:
                # Asset doesn't exist, create new one
                logger.debug(f"update_asset: creating new '{asset_name}' in '{asset_type_plural}'")

                # Create complete asset data
                new_asset_data = {
                    "name": asset_name,
                    "asset_type": asset_type_singular,  # Use singular form
                    "created": datetime.now().isoformat(),
                    "modified": datetime.now().isoformat(),
                    "imported": asset_data.get('imported', True),
                    "file_path": asset_data.get('file_path', ''),
                }

                # Add type-specific defaults
                if asset_type_singular == "object":
                    new_asset_data.update({
                        "sprite": "",
                        "visible": True,
                        "solid": False,
                        "persistent": False,
                        "depth": 0,
                        "events": {}
                    })
                elif asset_type_singular == "room":
                    new_asset_data.update({
                        "width": DEFAULT_ROOM_WIDTH,
                        "height": DEFAULT_ROOM_HEIGHT,
                        "background_color": "#87CEEB",
                        "background_image": "",
                        "tile_horizontal": False,
                        "tile_vertical": False,
                        "bg_stretch": True,
                        "instances": [],
                        "tiles": [],
                        "backgrounds": [],
                        "views_enabled": False
                    })
                elif asset_type_singular == "sprite":
                    new_asset_data.update({
                        "width": 32,
                        "height": 32,
                        "origin_x": 16,
                        "origin_y": 16,
                        "frames": 1,
                        "speed": 1.0
                    })
                elif asset_type_singular == "script":
                    new_asset_data.update({
                        "code": "// Script code here\n",
                        "language": "gml"
                    })
                elif asset_type_singular == "font":
                    new_asset_data.update({
                        "font_name": "Arial",
                        "size": 12,
                        "bold": False,
                        "italic": False
                    })

                # Apply provided asset data (overrides defaults)
                new_asset_data.update(asset_data)

                # Ensure asset_type is singular
                new_asset_data['asset_type'] = asset_type_singular

                # Initialize cache structure if needed
                if not self.asset_manager.assets_cache:
                    self.asset_manager.assets_cache = {}
                if asset_type_plural not in self.asset_manager.assets_cache:
                    self.asset_manager.assets_cache[asset_type_plural] = {}

                # Add to cache
                self.asset_manager.assets_cache[asset_type_plural][asset_name] = new_asset_data

                # Emit creation signal
                self.asset_manager.asset_imported.emit(asset_type_plural, asset_name, new_asset_data)

            # Mark project as dirty
            self.mark_dirty()
            self.status_changed.emit(f"Updated {asset_name}")

            # Verify the update landed in the cache. Failure here is rare
            # but means the caller's later save will silently drop the asset,
            # so it's worth keeping the check + the loud error.
            if not self.asset_manager.get_asset(asset_type_plural, asset_name):
                logger.error(
                    f"update_asset: post-write verification failed — "
                    f"'{asset_name}' not found in '{asset_type_plural}' cache"
                )

            return True

        except Exception as e:
            logger.error(f"update_asset: exception {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            self.status_changed.emit(f"Failed to update asset {asset_name}: {str(e)}")
            return False

    def create_asset(self, asset_name: str, asset_type: str, **kwargs) -> bool:
        """Create a new asset"""
        try:
            if not self.asset_manager:
                return False

            result = self.asset_manager.create_asset(asset_name, asset_type, **kwargs)
            if result:
                self.mark_dirty()
                return True
            return False

        except Exception as e:
            self.status_changed.emit(f"Failed to create asset {asset_name}: {str(e)}")
            return False

    def delete_asset(self, asset_type: str, asset_name: str) -> bool:
        """Delete an asset"""
        try:
            if not self.asset_manager:
                return False

            result = self.asset_manager.delete_asset(asset_type, asset_name)
            if result:
                if asset_type == 'rooms':
                    self._rooms_loaded_this_session.discard(asset_name)
                self.mark_dirty()
                return True
            return False

        except Exception as e:
            self.status_changed.emit(f"Failed to delete asset {asset_name}: {str(e)}")
            return False

    def rename_asset(self, asset_type: str, old_name: str, new_name: str) -> bool:
        """Rename an asset and update all references"""
        try:
            if not self.asset_manager:
                return False

            result = self.asset_manager.rename_asset(asset_type, old_name, new_name)
            if result:
                if asset_type == 'rooms' and old_name in self._rooms_loaded_this_session:
                    self._rooms_loaded_this_session.discard(old_name)
                    self._rooms_loaded_this_session.add(new_name)
                self.mark_dirty()
                # Auto-save to persist the rename and all updated references
                self.save_project()
                return True
            return False

        except Exception as e:
            self.status_changed.emit(f"Failed to rename asset {old_name}: {str(e)}")
            return False

    def get_asset(self, asset_type: str, asset_name: str) -> Optional[Dict[str, Any]]:
        """Get asset data"""
        if not self.asset_manager:
            return None
        return self.asset_manager.get_asset(asset_type, asset_name)

    def get_assets_by_type(self, asset_type: str) -> Dict[str, Dict[str, Any]]:
        """Get all assets of a specific type"""
        if not self.asset_manager:
            return {}
        return self.asset_manager.get_assets_by_type(asset_type)

    def import_asset(self, file_path: Path, asset_type: str, asset_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Import an asset from file"""
        try:
            if not self.asset_manager:
                return None

            # Import the asset (this adds it to asset_manager cache)
            result = self.asset_manager.import_asset(file_path, asset_type, asset_name)

            if result:
                # Mark project as modified
                self.mark_dirty()

                # CRITICAL FIX: Also add to project data immediately
                # This ensures the asset exists in both cache AND project data
                if 'assets' not in self.current_project_data:
                    self.current_project_data['assets'] = {}

                if asset_type not in self.current_project_data['assets']:
                    self.current_project_data['assets'][asset_type] = {}

                # Add the imported asset to project data
                self.current_project_data['assets'][asset_type][result['name']] = result

                # Optional: Auto-save to prevent any inconsistency
                # Comment this out if you prefer manual saving
                self.save_project()

                return result

            return None

        except Exception as e:
            self.status_changed.emit(f"Failed to import asset: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def _create_project_structure(self, project_path: Path):
        """Create the default directory structure for a new project"""
        for asset_type in self._project_structure().keys():
            (project_path / asset_type).mkdir(exist_ok=True)

        # Create thumbnails directory
        (project_path / "thumbnails").mkdir(exist_ok=True)

    def _get_default_blockly_preset(self) -> str:
        """Get the default blockly preset based on the current IDE edition"""
        try:
            from config.editions import get_current_edition
            return get_current_edition()["default_blockly_preset"]
        except Exception:
            return "beginner"

    def _create_default_project_data(self, project_name: str) -> Dict[str, Any]:
        """Create default project data structure"""
        now = datetime.now().isoformat()

        project_data = {
            "name": project_name,
            "version": self.PROJECT_VERSION,
            "created": now,
            "modified": now,
            "settings": {
                "window_title": project_name,
                "window_width": DEFAULT_ROOM_WIDTH,
                "window_height": DEFAULT_ROOM_HEIGHT,
                "room_speed": 60,
                "fullscreen": False,
                "blockly_preset": self._get_default_blockly_preset()
            },
            "assets": {}
        }

        # Initialize empty asset categories
        for asset_type in self._project_structure().keys():
            project_data["assets"][asset_type] = {}

        # A fresh project has NO room: the student creates the first one (Tutorial 1,
        # docs/CLASSROOM_PROJECTS_PLAN.md part B). The first room created starts the game.
        return project_data

    # Map dialog display strings -> template directory names under resources/templates/
    TEMPLATE_ALIASES = {
        "empty": "empty",
        "empty project": "empty",
        "with game over screen": "gameover",
        "game over": "gameover",
        "gameover": "gameover",
    }

    def _resolve_template_id(self, template: str) -> str:
        if not template:
            return "empty"
        return self.TEMPLATE_ALIASES.get(template.strip().lower(), template.strip().lower())

    def _apply_project_template(self, project_data: Dict[str, Any], template: str) -> None:
        """Merge a starter-content template (objects + rooms) into a fresh project."""
        template_id = self._resolve_template_id(template)
        if template_id == "empty":
            return

        import sys
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            base = Path(sys._MEIPASS)
        else:
            base = Path(__file__).parent.parent
        snippet_path = base / 'templates' / template_id / 'snippet.json'

        if not snippet_path.exists():
            logger.warning(f"Template '{template_id}' not found at {snippet_path}; using empty project")
            return

        try:
            with open(snippet_path, 'r', encoding='utf-8') as f:
                snippet = json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load template '{template_id}': {e}")
            return

        now = datetime.now().isoformat()
        assets = project_data["assets"]

        for obj_name, obj_data in snippet.get("objects", {}).items():
            obj_data.setdefault("created", now)
            obj_data.setdefault("modified", now)
            assets["objects"][obj_name] = obj_data

        for room_name, room_data in snippet.get("rooms", {}).items():
            room_data.setdefault("created", now)
            room_data.setdefault("modified", now)
            assets["rooms"][room_name] = room_data

        logger.info(f"Applied project template: {template_id}")

    def _validate_project_data(self, project_data: Dict[str, Any]) -> bool:
        """Validate project data structure"""
        required_keys = ["name", "version", "assets"]

        for key in required_keys:
            if key not in project_data:
                return False

        # Ensure assets is a dictionary
        if not isinstance(project_data["assets"], dict):
            return False

        return True

    # Properties
    @property
    def has_project(self) -> bool:
        """Check if a project is currently loaded"""
        return self.current_project_path is not None

    @property
    def project_name(self) -> str:
        """Get the current project name"""
        return self.current_project_data.get("name", "") if self.has_project else ""

    @property
    def project_path(self) -> Optional[Path]:
        """Get the current project path"""
        return self.current_project_path

    def export_project_as_zip(self, zip_path: Path) -> bool:
        """
        Export current project as a .zip file

        Args:
            zip_path: Path to output .zip file

        Returns:
            True if successful, False otherwise
        """
        if not self.current_project_path:
            logger.warning("No project loaded")
            return False

        # Save project first
        if not self.save_project():
            logger.error("Failed to save project before export")
            return False

        # Compress project
        return ProjectCompressor.compress_project(
            self.current_project_path,
            zip_path
        )

    def load_project_from_zip(self, zip_path: Path, work_in_place: bool = True) -> bool:
        """
        Load a project from a .zip file

        Args:
            zip_path: Path to .zip file
            work_in_place: If True, keeps project in zip and extracts to temp

        Returns:
            True if successful, False otherwise
        """
        try:
            # Create temporary extraction directory
            temp_dir = ProjectCompressor.create_temporary_extraction(zip_path)

            if not temp_dir:
                logger.error("Failed to extract project")
                return False

            # Load the extracted project. State is assigned only on success
            # and only AFTER the load: load_project() resets any previous
            # project's zip state (audit H2), which would clobber values set
            # up front.
            success = self.load_project(temp_dir)

            if success:
                # Store the original zip path for auto-save
                self._original_zip_path = zip_path
                self._temp_extraction_dir = temp_dir
                self._auto_save_as_zip = True  # Enable auto-save to zip
            else:
                # Cleanup on failure
                shutil.rmtree(temp_dir, ignore_errors=True)

            return success

        except Exception as e:
            logger.error(f"Error loading project from zip: {e}")
            import traceback
            traceback.print_exc()
            return False

    def is_project_from_zip(self) -> bool:
        """Check if current project was loaded from a .zip file"""
        return hasattr(self, '_original_zip_path') and self._original_zip_path is not None


    def set_auto_save_as_zip(self, enabled: bool):
        """Enable/disable auto-save as zip"""
        self._auto_save_as_zip = enabled
        logger.debug(f"📦 Auto-save as zip: {'enabled' if enabled else 'disabled'}")


    def validate_project(self) -> List[Dict[str, Any]]:
        """
        Validate project for potential issues.

        Returns:
            List of validation issues, each containing:
            - 'type': 'error' or 'warning'
            - 'message': Human-readable description
            - 'object': Object name where issue was found (optional)
            - 'room': Room name if relevant (optional)
        """
        issues = []

        if not self.current_project_data:
            return issues

        assets = self.current_project_data.get('assets', {})
        rooms = assets.get('rooms', {})
        objects = assets.get('objects', {})

        room_list = list(rooms.keys())
        num_rooms = len(room_list)

        # Check each object for room navigation issues
        for obj_name, obj_data in objects.items():
            events = obj_data.get('events', {})

            # Check all event types
            for event_name, event_data in events.items():
                actions = []

                # Handle different event data structures
                if isinstance(event_data, dict):
                    actions = event_data.get('actions', [])
                elif isinstance(event_data, list):
                    actions = event_data

                # Check actions for room navigation
                self._check_actions_for_room_issues(
                    actions, obj_name, event_name, room_list, num_rooms, issues
                )

        return issues

    def _check_actions_for_room_issues(
        self,
        actions: List,
        obj_name: str,
        event_name: str,
        room_list: List[str],
        num_rooms: int,
        issues: List[Dict[str, Any]]
    ):
        """Recursively check actions for room navigation issues"""
        for action in actions:
            if not isinstance(action, dict):
                continue

            action_type = action.get('action', action.get('action_type', ''))
            params = action.get('parameters', {})

            # Check next_room when on last room
            if action_type == 'next_room' and num_rooms <= 1:
                issues.append({
                    'type': 'warning',
                    'message': f"'{obj_name}' uses 'next_room' but there is only {num_rooms} room(s). "
                               "The action will have no effect on the last room.",
                    'object': obj_name,
                    'event': event_name
                })

            # Check previous_room when on first room
            if action_type == 'previous_room' and num_rooms <= 1:
                issues.append({
                    'type': 'warning',
                    'message': f"'{obj_name}' uses 'previous_room' but there is only {num_rooms} room(s). "
                               "The action will have no effect on the first room.",
                    'object': obj_name,
                    'event': event_name
                })

            # Check goto_room with invalid room name
            if action_type == 'goto_room':
                target_room = params.get('room', params.get('room_name', ''))
                if target_room and target_room not in room_list:
                    issues.append({
                        'type': 'error',
                        'message': f"'{obj_name}' tries to go to room '{target_room}' which doesn't exist.",
                        'object': obj_name,
                        'event': event_name
                    })

            # Check nested actions (e.g., in if_on_grid)
            then_actions = params.get('then_actions', [])
            if then_actions:
                self._check_actions_for_room_issues(
                    then_actions, obj_name, event_name, room_list, num_rooms, issues
                )

            else_actions = params.get('else_actions', [])
            if else_actions:
                self._check_actions_for_room_issues(
                    else_actions, obj_name, event_name, room_list, num_rooms, issues
                )
