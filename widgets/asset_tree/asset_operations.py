#!/usr/bin/env python3
"""
Asset Operations for PyGameMaker IDE
Handles all asset file operations: import, delete, rename, and project file management
"""

import json
import shutil
from pathlib import Path
from typing import List, Dict, Optional
from PySide6.QtWidgets import QMessageBox, QDialog
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QIcon

from core.logger import get_logger
logger = get_logger(__name__)

from .asset_dialogs import AssetRenameDialog
from .asset_utils import validate_asset_name, load_project_data, save_project_data
from utils.project_file_merge import merge_object_file, merge_room_file, merge_sprite_file


class AssetOperations:
    """Handles all asset file operations - separated from UI concerns"""

    def __init__(self, tree_widget):
        self.tree = tree_widget

    def import_asset(self, files: List[str], asset_type: str, project_path: str) -> bool:
        """Import asset files into the project using AssetManager"""
        if not project_path or not files:
            return False

        # Get AssetManager from parent IDE window
        asset_manager = self._get_asset_manager()
        if not asset_manager:
            logger.error("No AssetManager available")
            QMessageBox.warning(
                self.tree,
                "Import Error",
                "Asset manager is not available. Cannot import assets."
            )
            return False

        success_count = 0

        for file_path in files:
            try:
                file_path_obj = Path(file_path)

                # Use AssetManager to import (this updates the cache automatically)
                asset_data = asset_manager.import_asset(file_path_obj, asset_type)

                if asset_data:
                    asset_name = asset_data['name']

                    # Add to tree UI
                    self.tree.add_asset(asset_type, asset_name, asset_data)
                    logger.debug(f"Imported {asset_type}: {asset_name}")

                    # Emit signal for UI updates
                    self.tree.asset_imported.emit(asset_name, asset_type, asset_data)
                    logger.debug(f"Emitted asset_imported signal for {asset_name}")

                    success_count += 1
                else:
                    logger.error(f"AssetManager failed to import {file_path_obj.name}")

            except Exception as e:
                logger.error(f"Error importing {file_path}: {e}")
                import traceback
                traceback.print_exc()
                QMessageBox.warning(
                    self.tree,
                    "Import Error",
                    f"Failed to import {Path(file_path).name}: {str(e)}"
                )

        return success_count > 0

    def _get_asset_manager(self):
        """Get AssetManager from parent IDE window"""
        try:
            # Traverse up to find the main IDE window
            parent = self.tree.parent()
            while parent:
                if hasattr(parent, 'asset_manager'):
                    return parent.asset_manager
                parent = parent.parent()

            # Alternative: Check if tree has project_manager with asset_manager
            if hasattr(self.tree, 'project_manager') and self.tree.project_manager:
                if hasattr(self.tree.project_manager, 'asset_manager'):
                    return self.tree.project_manager.asset_manager

            return None

        except Exception as e:
            logger.error(f"Error getting AssetManager: {e}")
            return None

    def _usage_note_for(self, asset_category: str, asset_name: str) -> str:
        """A human-readable "still referenced in N places" suffix for a
        delete confirmation, or "" if there's no project_data to check or
        nothing references the asset. Shared by the single-asset and bulk
        delete confirmations (docs/ASSET_MANAGER_PLAN.md, deleted)."""
        project_data = getattr(getattr(self.tree, 'project_manager', None),
                                'current_project_data', None)
        if not project_data:
            return ""
        try:
            from utils.asset_usage import find_asset_usages
            usages = find_asset_usages(project_data, asset_category, asset_name)
            if usages:
                locations = "\n".join(f"  • {u.location}" for u in usages[:10])
                if len(usages) > 10:
                    locations += f"\n  … and {len(usages) - 10} more"
                return (
                    f"\n\nThis asset is still referenced in {len(usages)} "
                    f"place(s):\n{locations}\n\nDeleting it will leave those "
                    f"references pointing at nothing."
                )
        except Exception as e:
            logger.debug(f"Usage lookup failed (non-fatal): {e}")
        return ""

    def _close_open_editor_if_any(self, asset_category: str, asset_name: str) -> None:
        """Close the asset's open editor, if any. Idempotent (a second
        call after the editor's already closed/removed from open_editors
        is a no-op) — delete_asset calls this BEFORE its confirmation
        dialog (a pinned, if slightly odd, existing behavior: cancelling
        the delete still closes the editor — see
        tests/test_rename_thumbnail_recovery.py's
        test_delete_open_asset_closes_editor_with_composite_key), and
        delete_asset_confirmed calls it again as the one guaranteed step
        for callers (bulk delete) that skip delete_asset's dialog
        entirely and call delete_asset_confirmed directly.
        """
        parent = self.tree.parent()
        while parent and not hasattr(parent, 'open_editors'):
            parent = parent.parent()

        if parent and hasattr(parent, 'open_editors'):
            # Close the editor for THIS asset's category only (open_editors is
            # keyed by a composite "<category>:<name>" so a same-named asset of
            # another type isn't closed too — audit L5).
            if hasattr(parent, '_editor_key'):
                key = parent._editor_key(asset_category, asset_name)
                if key in parent.open_editors:
                    logger.debug("Asset is open in editor, closing it first...")
                    parent.close_editor_by_name(key)
            elif asset_name in parent.open_editors:
                logger.debug("Asset is open in editor, closing it first...")
                parent.close_editor_by_name(asset_name)

    def delete_asset(self, item) -> bool:
        """Delete a single asset from both UI and project data, with its
        own confirmation dialog (including a usage summary)."""
        from .asset_tree_item import AssetTreeItem

        logger.debug("DELETE_ASSET METHOD CALLED!")

        # Work with AssetTreeItem directly
        if not isinstance(item, AssetTreeItem):
            logger.debug("Not an AssetTreeItem")
            return False

        if item.is_category:
            logger.debug("Cannot delete category")
            return False

        asset_name = item.asset_name
        asset_category = item.asset_type

        logger.debug(f"DELETE REQUEST: {asset_category}/{asset_name}")

        # CHECK: If this is a room, see if it's open in an editor. This
        # runs before the confirmation below on purpose (matches the
        # long-standing behavior) — see _close_open_editor_if_any's
        # docstring.
        self._close_open_editor_if_any(asset_category, asset_name)

        usage_note = self._usage_note_for(asset_category, asset_name)

        reply = QMessageBox.question(
            self.tree,
            "Delete Asset",
            f"Are you sure you want to delete '{asset_name}' from {asset_category}?\n\n"
            f"It will be moved to the project's trash and can be restored "
            f"later.{usage_note}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            logger.debug("User cancelled deletion")
            return False

        return self.delete_asset_confirmed(item)

    def delete_asset_confirmed(self, item) -> bool:
        """The actual deletion, assuming confirmation already happened.

        Split out of delete_asset so bulk multi-select delete
        (AssetTreeWidget.bulk_delete_selected) can show ONE combined
        confirmation for the whole batch and then call this per item,
        instead of popping up delete_asset's own dialog N times.
        """
        from .asset_tree_item import AssetTreeItem

        if not isinstance(item, AssetTreeItem) or item.is_category:
            return False

        asset_name = item.asset_name
        asset_category = item.asset_type

        self._close_open_editor_if_any(asset_category, asset_name)

        try:
            # Step 1: Remove from project data and file first
            success = self.remove_asset_from_project(asset_category, asset_name)

            if success:
                # Step 2: Remove from UI tree
                tree_parent = item.parent()
                if tree_parent:
                    tree_parent.removeChild(item)
                    logger.debug(f"Removed {asset_name} from UI")

                # Step 3: Force refresh to sync everything
                self.tree.force_project_refresh()

                # Step 4: Emit signal for other components
                self.tree.assetDeleted.emit(asset_category, asset_name)

                logger.debug(f"Successfully deleted: {asset_category}/{asset_name}")
                return True
            else:
                logger.error(f"Failed to delete {asset_name} from project data")
                return False

        except Exception as e:
            logger.error(f"Error during deletion: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(
                self.tree,
                "Deletion Error",
                f"Failed to delete asset: {str(e)}"
            )
            return False

    def rename_asset(self, item) -> bool:
        """Rename an asset with complete data update"""
        from .asset_tree_item import AssetTreeItem

        if not isinstance(item, AssetTreeItem):
            return False

        try:
            asset_data = item.asset_data
            current_name = asset_data['name']
            asset_type = asset_data['asset_type']

            logger.debug(f"Renaming {asset_type}: {current_name}")

            # Show rename dialog
            dialog = AssetRenameDialog(current_name, asset_type, self.tree)

            if dialog.exec() != QDialog.Accepted or not dialog.new_name:
                logger.debug("Rename cancelled")
                return False

            new_name = dialog.new_name

            # Validate new name
            is_valid, error_msg = validate_asset_name(new_name)
            if not is_valid:
                QMessageBox.warning(self.tree, "Invalid Name", error_msg)
                return False

            # Check if new name already exists
            if self.asset_name_exists(new_name, asset_type):
                QMessageBox.warning(self.tree, "Name Conflict",
                                f"An asset named '{new_name}' already exists.\n"
                                "Please choose a different name.")
                return False

            # Perform the rename
            success = self.perform_asset_rename(asset_data, new_name)

            if success:
                # Get the updated asset data from the project file
                updated_asset_data = self.get_updated_asset_data(new_name, asset_type)

                if updated_asset_data:
                    # Update the tree item with ALL the new data (including file paths)
                    item.asset_data = updated_asset_data
                    item.asset_name = new_name

                    # Refresh the visual representation
                    self.refresh_asset_item_after_rename(item, new_name)

                    logger.debug(f"Asset renamed: {current_name} -> {new_name}")
                    logger.debug(f"Updated paths: {updated_asset_data.get('project_path', 'No path')}")

                    # Emit signal for UI refresh
                    self.tree.asset_renamed.emit(current_name, new_name, asset_type)
                    return True
                else:
                    logger.error("Failed to get updated asset data")
                    return False

            else:
                QMessageBox.critical(self.tree, "Rename Failed",
                                f"Failed to rename asset '{current_name}'.\n"
                                "Please check the console for details.")
                return False

        except Exception as e:
            logger.error(f"Error renaming asset: {e}")
            QMessageBox.critical(self.tree, "Error", f"Error renaming asset: {e}")
            return False

    def duplicate_asset(self, item) -> bool:
        """Duplicate an asset: copy data, files, and add to project under a new name."""
        from .asset_tree_item import AssetTreeItem
        import copy

        if not isinstance(item, AssetTreeItem) or item.is_category:
            return False

        asset_name = item.asset_name
        asset_data = item.asset_data
        asset_category = item.asset_type  # plural, e.g. "sprites"

        # Generate a unique name
        new_name = self._generate_unique_name(asset_name, asset_category)
        if not new_name:
            return False

        try:
            # Deep copy the asset data
            new_data = copy.deepcopy(asset_data)
            new_data['name'] = new_name

            project_path = Path(self.tree.project_path)

            # Copy physical files (sprites, sounds, backgrounds)
            old_file_rel = asset_data.get('file_path')
            if old_file_rel:
                old_file = project_path / old_file_rel
                if old_file.exists():
                    new_file = old_file.parent / f"{new_name}{old_file.suffix}"
                    shutil.copy2(str(old_file), str(new_file))
                    new_data['file_path'] = str(new_file.relative_to(project_path))
                    logger.debug(f"Copied file: {old_file} -> {new_file}")

            # Copy thumbnail if present
            old_thumb = asset_data.get('thumbnail')
            if old_thumb:
                old_thumb_path = project_path / old_thumb
                if old_thumb_path.exists():
                    new_thumb = old_thumb_path.parent / f"{new_name}_thumb{old_thumb_path.suffix}"
                    shutil.copy2(str(old_thumb_path), str(new_thumb))
                    new_data['thumbnail'] = str(new_thumb.relative_to(project_path))

            # Manifest-ified rooms/objects/playgrounds/sprites keep their
            # real payload in a <type>/<name>.json side file, not embedded
            # in project.json's own entry -- copy it too, or the duplicate
            # has only the in-memory copy (stale the moment a full save
            # reconciles against the missing side file, or nothing at all
            # if asset_data was itself loaded before the side-file merge)
            # (L16, docs/FULL_AUDIT_2026-09-07.md). Same asset-type set and
            # <type>/<name>.json convention delete_asset/rename_asset
            # already use (core/asset_manager.py).
            from core.asset_types import side_file_type_names
            if asset_category in side_file_type_names():
                old_side = project_path / asset_category / f"{asset_name}.json"
                if old_side.exists():
                    new_side = project_path / asset_category / f"{new_name}.json"
                    shutil.copy2(str(old_side), str(new_side))
                    logger.debug(f"Copied side file: {old_side} -> {new_side}")

            # Save to project.json
            project_file = project_path / "project.json"
            project_data = load_project_data(project_file)
            if not project_data:
                return False

            assets = project_data.setdefault('assets', {})
            category_assets = assets.setdefault(asset_category, {})
            category_assets[new_name] = new_data

            if not save_project_data(project_file, project_data):
                return False

            # Update AssetManager cache
            asset_manager = self._get_asset_manager()
            if asset_manager and hasattr(asset_manager, 'assets_cache'):
                if asset_category in asset_manager.assets_cache:
                    asset_manager.assets_cache[asset_category][new_name] = new_data

            # Add to tree UI
            self.tree.add_asset(asset_category, new_name, new_data)

            # Emit signal
            self.tree.asset_imported.emit(new_name, asset_category, new_data)

            logger.info(f"Duplicated {asset_category}/{asset_name} -> {new_name}")
            return True

        except Exception as e:
            logger.error(f"Error duplicating asset: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(
                self.tree,
                "Duplication Error",
                f"Failed to duplicate asset '{asset_name}': {str(e)}"
            )
            return False

    def _generate_unique_name(self, base_name: str, asset_category: str) -> Optional[str]:
        """Generate a unique name like 'name_copy', 'name_copy_2', etc."""
        project_file = Path(self.tree.project_path) / "project.json"
        project_data = load_project_data(project_file)
        if not project_data:
            return None

        existing = set(project_data.get('assets', {}).get(asset_category, {}).keys())

        candidate = f"{base_name}_copy"
        if candidate not in existing:
            return candidate

        for i in range(2, 1000):
            candidate = f"{base_name}_copy_{i}"
            if candidate not in existing:
                return candidate

        return None

    def remove_asset_from_project(self, asset_category: str, asset_name: str) -> bool:
        """Remove asset from project data and save to file"""
        logger.debug(f"Removing {asset_category}/{asset_name} from project data...")

        # Preferred path: operate on the LIVE in-memory model and persist via
        # the normal save (which syncs cache -> current_project_data -> disk).
        # The legacy fallback below round-trips the on-disk project.json,
        # which is stale relative to memory (unsaved imports, drag-reorders)
        # and silently discarded that work (audit H13).
        project_manager = getattr(self.tree, 'project_manager', None)
        if project_manager and getattr(project_manager, 'current_project_data', None):
            if not project_manager.delete_asset(asset_category, asset_name):
                logger.error(f"Live-model delete failed for {asset_category}/{asset_name}")
                return False
            return project_manager.save_project()

        # Find the project.json file
        project_file = Path(self.tree.project_path) / "project.json"

        if not project_file.exists():
            logger.error(f"Project file not found: {project_file}")
            return False

        try:
            logger.debug(f"Modifying project file: {project_file}")

            # Load current project data
            project_data = load_project_data(project_file)
            if not project_data:
                return False

            # Check if asset exists in data
            assets = project_data.get('assets', {})
            if asset_category not in assets:
                logger.error(f"Category {asset_category} not found")
                return False

            if asset_name not in assets[asset_category]:
                logger.error(f"Asset {asset_name} not found in {asset_category}")
                return False

            # Get asset info before deleting
            asset_data = assets[asset_category][asset_name]
            # This reads project.json raw, so a manifest-ified room/object
            # entry (instances/events live in the <type>/<name>.json side
            # file, not here) would otherwise hand trash_asset an incomplete
            # snapshot — merge the side file in first so a later restore
            # (asset_trash.restore_asset returns this recorded snapshot
            # verbatim for direct re-insertion into the live model) doesn't
            # come back missing instances/events.
            if asset_category in ("rooms", "objects", "sprites"):
                side_file = Path(self.tree.project_path) / asset_category / f"{asset_name}.json"
                if side_file.exists():
                    try:
                        with open(side_file, 'r', encoding='utf-8') as f:
                            file_data = json.load(f)
                        if asset_category == "rooms":
                            merge_room_file(asset_data, file_data)
                        elif asset_category == "objects":
                            merge_object_file(asset_data, file_data)
                        else:
                            merge_sprite_file(asset_data, file_data)
                    except (OSError, ValueError) as e:
                        logger.warning(f"Could not merge {side_file} before delete: {e}")
            # Check both 'file_path' (sprites/sounds) and 'project_path' (legacy)
            rel_file_path = asset_data.get('file_path') or asset_data.get('project_path')
            logger.debug(f"Found asset data: {rel_file_path or 'No path'}")

            # Rooms/objects keep their payload in <type>/<name>.json side files
            # that file_path/project_path never reference. A stale orphan left
            # on disk would resurrect the dead asset's data into any future
            # asset created with the same name (the room save's preserve-
            # instances branch and the object/room file-precedence merge both
            # read it back) — trash_asset moves it alongside the main file/
            # thumbnail rather than leaving it behind (audit M59).
            side_file_rel = None
            if asset_category in ("rooms", "objects", "sprites"):
                side_file = Path(self.tree.project_path) / asset_category / f"{asset_name}.json"
                if side_file.exists():
                    side_file_rel = f"{asset_category}/{asset_name}.json"

            # If deleting a sprite, clear references from objects that use it
            # (informational only in the trash manifest — not auto-relinked
            # on restore, see utils/asset_trash.py).
            updated_objects = []
            if asset_category == "sprites":
                objects = assets.get("objects", {})
                for obj_name, obj_data in objects.items():
                    if obj_data.get("sprite") == asset_name:
                        obj_data["sprite"] = ""
                        updated_objects.append(obj_name)
                if updated_objects:
                    logger.debug(f"Cleared sprite reference from objects: {', '.join(updated_objects)}")
                    # The reference also lives in each objects/<obj>.json side
                    # file (every project with an objects/ dir). The forced
                    # reload after delete merges those files with file
                    # precedence ('sprite' is a merged key), which would restore
                    # the now-deleted sprite name over this cleanup. Rewrite the
                    # affected side files so the cleared reference actually
                    # sticks (audit L32).
                    objects_dir = Path(self.tree.project_path) / "objects"
                    if objects_dir.exists():
                        for obj_name in updated_objects:
                            obj_file = objects_dir / f"{obj_name}.json"
                            if not obj_file.exists():
                                continue
                            try:
                                with open(obj_file, 'r', encoding='utf-8') as f:
                                    file_obj_data = json.load(f)
                                if file_obj_data.get("sprite") == asset_name:
                                    file_obj_data["sprite"] = ""
                                    with open(obj_file, 'w', encoding='utf-8') as f:
                                        json.dump(file_obj_data, f, indent=2)
                                    logger.debug(f"Cleared sprite reference in side file: {obj_file}")
                            except (OSError, ValueError) as e:
                                logger.warning(f"Could not update object side file {obj_file}: {e}")

            # Move the asset's files to .trash/ (main file, thumbnail, side
            # file) and record a manifest entry, instead of unlinking them —
            # see utils/asset_trash.py's module docstring for why this is a
            # trash mechanism rather than a QUndoCommand-based undo/redo.
            from utils.asset_trash import trash_asset
            cleared_references = [{"object": n, "field": "sprite"} for n in updated_objects]
            trash_asset(Path(self.tree.project_path), asset_category, asset_name, asset_data,
                        side_file_rel=side_file_rel,
                        cleared_references=cleared_references)

            # Remove from project data
            del assets[asset_category][asset_name]
            logger.debug(f"Removed {asset_name} from project data")

            # CRITICAL: Also remove from AssetManager cache
            parent = self.tree.parent()
            while parent and not hasattr(parent, 'asset_manager'):
                parent = parent.parent()

            if parent and hasattr(parent, 'asset_manager'):
                asset_manager = parent.asset_manager
                if hasattr(asset_manager, 'assets_cache'):
                    if asset_category in asset_manager.assets_cache:
                        if asset_name in asset_manager.assets_cache[asset_category]:
                            del asset_manager.assets_cache[asset_category][asset_name]
                            logger.debug(f"Removed {asset_name} from AssetManager cache")

                    # Also update object cache if we cleared sprite references
                    if asset_category == "sprites" and "objects" in asset_manager.assets_cache:
                        for obj_name in updated_objects:
                            if obj_name in asset_manager.assets_cache["objects"]:
                                asset_manager.assets_cache["objects"][obj_name]["sprite"] = ""
                                logger.debug(f"Updated {obj_name} in AssetManager cache")

            # Save modified data back to file
            if save_project_data(project_file, project_data):
                logger.debug("Saved changes to project.json")

                # Verify the save worked
                verify_data = load_project_data(project_file)
                if verify_data:
                    verify_assets = verify_data.get('assets', {}).get(asset_category, {})
                    if asset_name in verify_assets:
                        logger.error(f"SAVE FAILED: {asset_name} still in file!")
                        return False
                    else:
                        logger.debug(f"VERIFIED: {asset_name} successfully removed from project.json")
                        return True
                return False
            else:
                return False

        except Exception as e:
            logger.error(f"Error during deletion: {e}")
            import traceback
            traceback.print_exc()
            return False

    def perform_asset_rename(self, asset_data: Dict, new_name: str) -> bool:
        """Perform the actual asset rename operation"""
        try:
            current_name = asset_data['name']
            asset_type = asset_data['asset_type']

            # Get the correct category name (plural)
            category = asset_type + 's' if not asset_type.endswith('s') else asset_type

            # USE PROJECT MANAGER INSTEAD OF DIRECT FILE ACCESS
            if hasattr(self.tree, 'project_manager') and self.tree.project_manager:
                logger.debug(f"Using project_manager to rename: {current_name} -> {new_name}")
                success = self.tree.project_manager.rename_asset(category, current_name, new_name)

                if success:
                    logger.debug("Project file updated with renamed asset")
                    return True
                else:
                    logger.error("Project manager rename failed")
                    return False

            # FALLBACK: Old direct file method (if project_manager not available)
            logger.warning("project_manager not available, using direct file access")
            project_path = Path(self.tree.project_path)
            project_file = project_path / "project.json"

            if not project_file.exists():
                logger.error(f"Project file not found: {project_file}")
                return False

            # Load project data
            project_data = load_project_data(project_file)
            if not project_data:
                return False

            if category not in project_data.get('assets', {}):
                logger.error(f"Asset category not found: {category}")
                return False

            assets = project_data['assets'][category]

            if current_name not in assets:
                logger.error(f"Asset not found in project: {current_name}")
                return False

            # Get the asset data
            asset_info = assets[current_name].copy()

            # Update the asset name in the data
            asset_info['name'] = new_name

            # Handle file renaming if the asset has an actual file
            old_file_path = asset_info.get('project_path')
            if old_file_path:
                old_file = Path(old_file_path)
                if old_file.exists():
                    # Create new file path
                    new_file_name = new_name + old_file.suffix
                    new_file_path = old_file.parent / new_file_name

                    # Rename the actual file
                    try:
                        shutil.move(str(old_file), str(new_file_path))
                        logger.debug(f"File renamed: {old_file.name} -> {new_file_path.name}")

                        # Update file paths in asset data
                        asset_info['project_path'] = str(new_file_path)
                        if 'file_path' in asset_info:
                            # Update relative path
                            relative_path = new_file_path.relative_to(project_path)
                            asset_info['file_path'] = str(relative_path)

                    except Exception as e:
                        logger.error(f"Error renaming file: {e}")
                        return False

            # Remove old asset entry and add new one
            del assets[current_name]
            assets[new_name] = asset_info

            # Save the updated project file
            if save_project_data(project_file, project_data):
                logger.debug("Project file updated with renamed asset (direct method)")
                return True
            else:
                return False

        except Exception as e:
            logger.error(f"Error in perform_asset_rename: {e}")
            import traceback
            traceback.print_exc()
            return False

    def get_updated_asset_data(self, asset_name: str, asset_type: str) -> Optional[Dict]:
        """Get the updated asset data after rename"""
        try:
            # First try to get from asset_manager (most up-to-date)
            if hasattr(self.tree, 'project_manager') and self.tree.project_manager:
                if self.tree.project_manager.asset_manager:
                    # Get the plural form for the category
                    category = asset_type + 's' if not asset_type.endswith('s') else asset_type

                    asset_data = self.tree.project_manager.asset_manager.get_asset(category, asset_name)
                    if asset_data:
                        logger.debug(f"Got updated asset data from cache: {asset_name}")
                        return asset_data

            # Fallback: read from file
            project_file = Path(self.tree.project_path) / "project.json"
            if not project_file.exists():
                return None

            project_data = load_project_data(project_file)
            if not project_data:
                return None

            # Get the plural form for the category
            category = asset_type + 's' if not asset_type.endswith('s') else asset_type
            assets = project_data.get('assets', {}).get(category, {})

            asset_data = assets.get(asset_name)
            if asset_data:
                logger.debug(f"Got updated asset data from file: {asset_name}")

            return asset_data

        except Exception as e:
            logger.error(f"Error getting updated asset data: {e}")
            import traceback
            traceback.print_exc()
            return None

    def asset_name_exists(self, name: str, asset_type: str) -> bool:
        """Check if an asset name already exists in the same category"""
        try:
            project_file = Path(self.tree.project_path) / "project.json"
            if not project_file.exists():
                return False

            project_data = load_project_data(project_file)
            if not project_data:
                return False

            # Get the plural form for the category
            category = asset_type + 's' if not asset_type.endswith('s') else asset_type
            assets = project_data.get('assets', {}).get(category, {})

            return name in assets

        except Exception as e:
            logger.error(f"Error checking asset name: {e}")
            return False

    def refresh_asset_item_after_rename(self, item, new_name: str):
            """Refresh the asset item's visual representation after rename"""
            try:
                asset_data = item.asset_data
                asset_type = asset_data.get('asset_type', '')

                logger.debug(f"Refreshing asset item visual for: {new_name}")
                logger.debug(f"Asset type from data: '{asset_type}'")
                logger.debug(f"Full asset_data keys: {list(asset_data.keys())}")
                logger.debug(f"file_path in data: {asset_data.get('file_path', 'NOT FOUND')}")

                # Update the asset name in the data
                item.asset_name = new_name

                # For sprites and backgrounds, reload the thumbnail
                if asset_type in ["sprite", "background", "sprites", "backgrounds"]:
                    logger.debug("Asset type matches sprite/background check")

                    # Build candidate paths for the thumbnail. Prefer the
                    # recorded file_path, but ALWAYS also try the conventional
                    # <folder>/<new_name>.<ext> location: after a rename the
                    # recorded file_path may be empty or still point at the
                    # pre-rename name, in which case the old fallback (a bogus
                    # "assets/<folder>" path that never exists in this layout)
                    # left the sprite with a blank thumbnail.
                    project_root = Path(self.tree.project_path)
                    asset_folder = "sprites" if asset_type in ["sprite", "sprites"] else "backgrounds"
                    file_path = asset_data.get('file_path')

                    candidates = []
                    if file_path:
                        recorded = Path(file_path)
                        candidates.append(recorded if recorded.is_absolute()
                                          else project_root / recorded)
                    suffix = Path(file_path).suffix if file_path else ""
                    for ext in ([suffix] if suffix else []) + [".png", ".jpg", ".jpeg", ".gif", ".bmp"]:
                        candidates.append(project_root / asset_folder / f"{new_name}{ext}")

                    new_file_path = next((c for c in candidates if c.exists()), None)
                    logger.debug(f"Thumbnail candidates: {candidates}; resolved: {new_file_path}")

                    if new_file_path is not None:
                        try:
                            # Clear any existing icon first
                            item.setIcon(0, QIcon())

                            # Force Qt to load fresh from disk
                            with open(new_file_path, 'rb') as f:
                                image_data = f.read()

                            logger.debug(f"Read {len(image_data)} bytes from file")

                            # Load pixmap from the raw data
                            pixmap = QPixmap()
                            pixmap.loadFromData(image_data)

                            logger.debug(f"Pixmap null: {pixmap.isNull()}, size: {pixmap.width()}x{pixmap.height()}")

                            if not pixmap.isNull():
                                # Scale to thumbnail size
                                scaled_pixmap = pixmap.scaled(
                                    32, 32,
                                    Qt.AspectRatioMode.KeepAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation
                                )
                                # Update the icon
                                item.setIcon(0, QIcon(scaled_pixmap))
                                # Set text without emoji since we have thumbnail
                                item.setText(0, new_name)
                                # Heal a stale/empty file_path so a later repaint
                                # (setup_item) doesn't re-blank the thumbnail.
                                try:
                                    rel = new_file_path.relative_to(project_root).as_posix()
                                    asset_data['file_path'] = rel
                                except ValueError:
                                    asset_data['file_path'] = str(new_file_path)
                                logger.debug("Thumbnail icon set successfully")
                            else:
                                logger.debug("Pixmap is null after loading")
                                item.setText(0, f"🖼️ {new_name}")
                        except Exception as e:
                            logger.warning(f"Exception loading thumbnail: {e}")
                            import traceback
                            traceback.print_exc()
                            item.setText(0, f"🖼️ {new_name}")
                    else:
                        logger.debug("File does not exist at path")
                        item.setText(0, f"🖼️ {new_name}")
                else:
                    logger.debug("Asset type did not match sprite/background check")

                    # For other asset types, use emoji approach
                    if asset_type == "sound":
                        item.setText(0, f"🔊 {new_name}")
                    elif asset_type == "object":
                        item.setText(0, f"📦 {new_name}")
                    elif asset_type == "room":
                        item.setText(0, f"🏠 {new_name}")
                    elif asset_type == "script":
                        item.setText(0, f"📜 {new_name}")
                    elif asset_type == "font":
                        item.setText(0, f"🔤 {new_name}")
                    else:
                        item.setText(0, new_name)

                logger.debug(f"Asset item text and icon refreshed for: {new_name}")

            except Exception as e:
                logger.error(f"Error refreshing asset item: {e}")
                import traceback
                traceback.print_exc()

    def save_asset_to_project(self, asset_name: str, asset_type: str, asset_data: Dict, project_path: str) -> bool:
        """Save asset data to project.json file"""
        try:
            project_file = Path(project_path) / "project.json"

            # Load existing project data
            project_data = load_project_data(project_file)
            if project_data is None:
                project_data = {"assets": {}}

            # Ensure assets structure exists
            if "assets" not in project_data:
                project_data["assets"] = {}

            # Ensure asset type category exists (use plural form)
            if asset_type not in project_data["assets"]:
                project_data["assets"][asset_type] = {}

            # Add the asset
            project_data["assets"][asset_type][asset_name] = asset_data

            # Save back to file
            if save_project_data(project_file, project_data):
                logger.debug(f"Successfully saved asset {asset_name} to project.json")
                return True
            else:
                return False

        except Exception as e:
            logger.error(f"ERROR in save_asset_to_project: {e}")
            import traceback
            traceback.print_exc()
            return False

    def update_asset_manager_cache(self, asset_name: str, asset_type: str, asset_data: Dict):
        """Update the asset manager's cache - simplified version"""
        logger.debug(f"Cache update for {asset_name} - skipping (not required)")
        # Asset import works fine without cache updates
        # This method exists for compatibility but doesn't need to do anything

    def import_sprite_image_for_asset(self, file_path: Path, sprite_name: str) -> bool:
        """Replace/import an image file for an existing sprite asset"""
        try:
            # Get AssetManager
            asset_manager = self._get_asset_manager()
            if not asset_manager:
                QMessageBox.warning(
                    self.tree,
                    "Import Error",
                    "Asset manager is not available."
                )
                return False

            # Use replace_sprite_image to update existing sprite (not create new one)
            result = asset_manager.replace_sprite_image(file_path, sprite_name)

            if result:
                logger.debug(f"Successfully replaced image for sprite: {sprite_name}")

                # Update the tree item
                for i in range(self.tree.topLevelItemCount()):
                    category_item = self.tree.topLevelItem(i)
                    if hasattr(category_item, 'asset_type') and category_item.asset_type == 'sprites':
                        for j in range(category_item.childCount()):
                            asset_item = category_item.child(j)
                            if asset_item.asset_name == sprite_name:
                                # Update the item's data
                                asset_item.asset_data = result
                                # Refresh visual (thumbnail)
                                self.refresh_asset_item_after_rename(asset_item, sprite_name)
                                break
                        break

                # Emit signal
                self.tree.asset_imported.emit(sprite_name, 'sprites', result)

                # Save project to persist changes
                if hasattr(self.tree, 'project_manager') and self.tree.project_manager:
                    self.tree.project_manager.save_project()

                return True
            else:
                QMessageBox.warning(
                    self.tree,
                    "Import Failed",
                    "Failed to import the image."
                )
                return False

        except Exception as e:
            logger.error(f"Error importing sprite image: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(
                self.tree,
                "Import Error",
                f"Error importing image: {str(e)}"
            )
            return False
