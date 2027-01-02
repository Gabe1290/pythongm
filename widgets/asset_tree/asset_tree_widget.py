#!/usr/bin/env python3
"""
Streamlined Asset Tree Widget for PyGameMaker IDE
Core tree widget focusing on UI management and delegating operations
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from PySide6.QtWidgets import QTreeWidget, QMenu, QMessageBox, QFileDialog, QDialog
from PySide6.QtCore import Qt, Signal, QSize, QRect
from PySide6.QtGui import QAction, QPainter, QPalette

from core.logger import get_logger
logger = get_logger(__name__)

from core.ide_extension_points import get_asset_tree_categories
from .asset_tree_item import AssetTreeItem
from .asset_operations import AssetOperations
from .asset_dialogs import AssetPropertiesDialog


class AssetTreeWidget(QTreeWidget):
    """Streamlined asset tree widget focusing on UI and tree management"""

    # Signals
    assetSelected = Signal(dict)
    assetDoubleClicked = Signal(dict)
    assetImported = Signal(str, str, dict)
    assetDeleted = Signal(str, str)
    assetRenamed = Signal(str, str, str)  # old_name, new_name, asset_type

    # camelCase aliases for backward compatibility
    asset_selected = assetSelected
    asset_double_clicked = assetDoubleClicked
    asset_imported = assetImported
    asset_deleted = assetDeleted
    asset_renamed = assetRenamed

    def __init__(self, parent=None):
        super().__init__(parent)

        # Core properties
        self.project_path = None
        self.project_manager = None
        self.current_project = None

        # Suppress the expand/collapse signal handler while we apply the
        # saved state programmatically, so the apply pass doesn't write
        # the same state straight back to disk.
        self._applying_collapse_state = False

        # Current name-substring filter (empty = show everything). Kept
        # around so refresh_from_project can re-apply it after a rebuild
        # instead of the filter silently resetting on every tree refresh.
        self._active_filter = ""

        # Initialize operations handler
        self.operations = AssetOperations(self)

        # Web style (docs/DESKTOP_WEB_STYLE_PLAN.md U3, read once per run): a + on each category,
        # counts after the category names, and one click opens an asset, as on the web editor.
        from utils.config import startup_layout_style
        self.web_style = startup_layout_style() == "web"

        # Setup UI
        self.setup_ui()
        self.setup_categories()
        self.setup_connections()
        if self.web_style:
            self._setup_web_style()

        logger.debug("AssetTreeWidget: Initialized with operations handler")

    def setup_ui(self):
        """Setup the tree widget UI"""
        self.setHeaderLabel(self.tr("Assets"))
        self.setDragDropMode(QTreeWidget.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        # Hide the header
        self.header().hide()

        # Set minimum width
        self.setMinimumWidth(200)

        # Extended (not Single) so Ctrl/Shift-click can multi-select for
        # bulk delete (docs/ASSET_MANAGER_PLAN.md (deleted) Tier 3). Drag/drop
        # reordering (dragMoveEvent/dropEvent above) only ever looks at
        # currentItem(), which Qt keeps tracking correctly under Extended
        # selection too, so this doesn't change single-item drag behavior.
        self.setSelectionMode(QTreeWidget.SelectionMode.ExtendedSelection)

        # Set icon size to ensure all icons display at consistent 16x16 size
        self.setIconSize(QSize(16, 16))

    def dragMoveEvent(self, event):
        """Restrict drag-to-reorder to within the source asset's own category.

        The asset tree is grouped by category (rooms, sprites, objects, …)
        and each leaf belongs to exactly one of them. Allowing a drop into a
        different category would silently move it on the tree only, without
        any corresponding data-model change — confusing and almost never
        what the user meant. Same goes for dropping a category onto an
        asset, or onto the empty space outside any category.
        """
        source = self.currentItem()
        target = self.itemAt(event.position().toPoint())
        if source is None or target is None:
            event.ignore()
            return
        # Categories are not draggable as cargo, and leaves can only be
        # rearranged within their own category.
        if isinstance(source, AssetTreeItem) and source.is_category:
            event.ignore()
            return
        source_parent = source.parent()
        target_parent = target.parent() if not (
            isinstance(target, AssetTreeItem) and target.is_category
        ) else target
        if source_parent is None or source_parent is not target_parent:
            event.ignore()
            return
        super().dragMoveEvent(event)

    def dropEvent(self, event):
        """After Qt rearranges the tree visually, sync the data model.

        Qt's `InternalMove` drag/drop moves the QTreeWidgetItem to its new
        position but leaves the underlying asset_manager OrderedDict
        untouched. Save would then write the old order, the user reruns the
        game and nothing has changed — surfaced when a user reordered the
        rooms in maze_3 expecting room3 to start first. Walk the tree
        under the source's category after the drop and rebuild
        `asset_manager.assets_cache[<category>]` in the new visual order,
        then mark the project dirty so the next save persists it.
        """
        source = self.currentItem()
        category_item = source.parent() if source is not None else None
        super().dropEvent(event)

        if not isinstance(category_item, AssetTreeItem) or not category_item.is_category:
            return
        asset_type = category_item.asset_type
        if not asset_type:
            return

        # Walk the IDE parent chain to reach the asset manager + project
        # manager — same lookup `_reorder_room` uses.
        ide_window = self.parent()
        while ide_window and not hasattr(ide_window, 'current_project_data'):
            ide_window = ide_window.parent()
        if not ide_window or not getattr(ide_window, 'asset_manager', None):
            return
        cache = getattr(ide_window.asset_manager, 'assets_cache', None)
        if not isinstance(cache, dict) or asset_type not in cache:
            return

        # Collect the new visual order from the tree children
        new_order = []
        for i in range(category_item.childCount()):
            child = category_item.child(i)
            if isinstance(child, AssetTreeItem) and child.asset_name:
                new_order.append(child.asset_name)

        # Rebuild the OrderedDict in the new order. Anything in the cache
        # that didn't appear in the tree (defensive — shouldn't happen)
        # is appended at the end so we never lose an asset.
        from collections import OrderedDict
        old_cache = cache[asset_type]
        rebuilt = OrderedDict(
            (name, old_cache[name]) for name in new_order if name in old_cache
        )
        for name, data in old_cache.items():
            if name not in rebuilt:
                rebuilt[name] = data
        cache[asset_type] = rebuilt

        # Mirror into current_project_data so an immediate save (or
        # anything else reading the live project dict) sees the new order
        # without having to round-trip through save_assets_to_project_data.
        project_data = getattr(ide_window, 'current_project_data', None) or {}
        assets = project_data.get('assets')
        if isinstance(assets, dict):
            assets[asset_type] = rebuilt

        # Mark dirty so the user's next save persists the change. We
        # don't save eagerly here: a drag-reorder may be one of several
        # edits the user is making, and saving on every drop would slow
        # them down. The standard Ctrl+S path picks up the new order.
        if getattr(ide_window, 'project_manager', None):
            ide_window.project_manager.mark_dirty()

    def paintEvent(self, event):
        """Paint a centered empty-state hint when no project is loaded.

        The category rows still render normally; the hint appears in the
        empty area below them so the asset tree doesn't look like a blank
        clickable surface on first launch. Uses the palette's disabled
        text colour so the hint dims correctly under both light and
        dark themes.
        """
        super().paintEvent(event)
        if self.project_path:
            return  # Project loaded — categories will fill or be populated.

        viewport = self.viewport()
        hint = self.tr(
            "No project loaded.\n"
            "Use File → New Project or File → Open Project to begin."
        )

        # Locate the first separator (or the viewport bottom if none),
        # so the hint sits below the category list without overlapping it.
        y_anchor = 0
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            rect = self.visualItemRect(item)
            if not rect.isNull():
                y_anchor = max(y_anchor, rect.bottom())
        y_anchor += 24  # breathing room below the last visible row
        if y_anchor > viewport.height() - 40:
            # Tree is short enough that there's no space below — fall
            # back to centring vertically in the visible area.
            y_anchor = viewport.height() // 2

        painter = QPainter(viewport)
        painter.setPen(self.palette().color(QPalette.Disabled, QPalette.WindowText))
        font = painter.font()
        font.setItalic(True)
        painter.setFont(font)
        painter.drawText(
            QRect(8, y_anchor, viewport.width() - 16, viewport.height() - y_anchor),
            Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap,
            hint,
        )
        painter.end()

    def setup_categories(self):
        """Setup default asset categories with separators"""
        from config.editions import get_current_edition
        hidden_categories = get_current_edition().get("hidden_asset_categories", frozenset())

        categories = [
            ("sprites", self.tr("Sprites")),
            ("sounds", self.tr("Sounds")),
            ("backgrounds", self.tr("Backgrounds")),
            "separator",  # First separator
            ("objects", self.tr("Objects")),
            ("rooms", self.tr("Rooms")),
            # Extension categories (core/ide_extension_points) slot here —
            # "Playgrounds" (extensions/thymio) is one of these now, not a
            # static entry (docs/THYMIO_EXTENSION_PLAN.md (deleted), Stage C5).
            *[(c.plural, c.label) for c in get_asset_tree_categories()],
            "separator",  # Second separator
            ("scripts", self.tr("Scripts")),
            ("fonts", self.tr("Fonts"))
        ]

        # Drop any category hidden for the current edition (e.g. Junior
        # hides Scripts/Fonts/Playgrounds), then collapse any separator
        # left dangling (leading, trailing, or doubled-up) by the removal.
        categories = [
            item for item in categories
            if item == "separator" or item[0] not in hidden_categories
        ]
        cleaned_categories = []
        for item in categories:
            if item == "separator" and (not cleaned_categories or cleaned_categories[-1] == "separator"):
                continue
            cleaned_categories.append(item)
        if cleaned_categories and cleaned_categories[-1] == "separator":
            cleaned_categories.pop()
        categories = cleaned_categories

        for item in categories:
            if item == "separator":
                # Create separator item
                separator_item = self.create_separator_item()
                self.addTopLevelItem(separator_item)
            else:
                category_type, category_display = item
                category_item = AssetTreeItem(
                    parent=self,
                    asset_type=category_type,
                    asset_name="",
                    asset_data={}
                )
                self.addTopLevelItem(category_item)

        # Expand all categories by default (but not separators)
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            if hasattr(item, 'is_category') and item.is_category:
                self.expandItem(item)

        # Clear any initial focus/selection to prevent focus rectangle
        self.clearSelection()
        self.setCurrentItem(None)

    # ----- Web style (docs/DESKTOP_WEB_STYLE_PLAN.md U3) -----

    def _setup_web_style(self):
        """A second, narrow column holds a + button on each category row (the web editor's +),
        and the category names show how many assets they hold, kept up to date from the model."""
        from PySide6.QtWidgets import QHeaderView
        self.setColumnCount(2)
        header = self.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(1, 26)
        self._add_category_buttons()
        model = self.model()
        model.rowsInserted.connect(self._on_rows_changed)
        model.rowsRemoved.connect(self._on_rows_changed)
        self.update_category_counts()

    def _category_items(self):
        return [self.topLevelItem(i) for i in range(self.topLevelItemCount())
                if isinstance(self.topLevelItem(i), AssetTreeItem) and self.topLevelItem(i).is_category]

    def _add_category_buttons(self):
        from PySide6.QtWidgets import QToolButton
        for category in self._category_items():
            button = QToolButton()
            button.setObjectName(f"create_{category.asset_type}")
            button.setText("+")
            button.setAutoRaise(True)
            button.setToolTip(self._create_new_text(category.asset_type).replace("➕", "").strip())
            button.setAccessibleName(button.toolTip())
            button.clicked.connect(
                lambda checked=False, asset_type=category.asset_type:
                    self.trigger_create_for_category(asset_type))
            self.setItemWidget(category, 1, button)

    def category_create_button(self, asset_type):
        """The + button of a category (Web style), or None."""
        for category in self._category_items():
            if category.asset_type == asset_type:
                return self.itemWidget(category, 1)
        return None

    def _on_rows_changed(self, parent, first, last):
        if parent.isValid() and not parent.parent().isValid():       # an asset under a category
            self.update_category_counts()

    def update_category_counts(self):
        """'Objects (4)': the category's own label followed by its number of assets."""
        if not self.web_style:
            return
        for category in self._category_items():
            label = getattr(category, "category_label", None)
            if label is None:
                label = category.category_label = category.text(0)
            category.setText(0, f"{label} ({category.childCount()})")

    def create_separator_item(self):
        """Create a separator item for the asset tree"""
        from PySide6.QtWidgets import QTreeWidgetItem
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QFont

        separator = QTreeWidgetItem([""])

        # Make it non-selectable and non-interactive
        separator.setFlags(Qt.ItemFlag.NoItemFlags)

        # Set custom styling to make it look like a separator
        separator.setBackground(0, Qt.GlobalColor.transparent)

        # Add a visual line using text
        separator.setText(0, "─" * 50)  # Unicode horizontal line character

        # Center the text and make it smaller
        font = QFont()
        font.setPointSize(6)
        separator.setFont(0, font)
        separator.setTextAlignment(0, Qt.AlignmentFlag.AlignCenter)

        # Make it slightly shorter
        separator.setSizeHint(0, self.fontMetrics().boundingRect("A").size())

        return separator

    def setup_connections(self):
        """Setup signal connections"""
        self.itemClicked.connect(self.on_item_clicked)
        self.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.customContextMenuRequested.connect(self.show_context_menu)
        self.itemExpanded.connect(self._on_category_toggled)
        self.itemCollapsed.connect(self._on_category_toggled)

    def _on_category_toggled(self, item):
        """Persist the per-project asset-tree collapse state when the user
        expands or collapses a top-level category."""
        if self._applying_collapse_state or not self.project_path:
            return
        if not (isinstance(item, AssetTreeItem) and item.is_category):
            return
        collapsed = []
        for i in range(self.topLevelItemCount()):
            cat = self.topLevelItem(i)
            if isinstance(cat, AssetTreeItem) and cat.is_category and not cat.isExpanded():
                collapsed.append(cat.asset_type)
        from utils.config import Config
        Config.update_project_ui_state(
            self.project_path, {'asset_tree_collapsed': collapsed})

    def _apply_saved_collapse_state(self):
        """Restore the saved expand/collapse state for top-level categories.
        Categories not in the saved 'collapsed' list default to expanded."""
        if not self.project_path:
            return
        from utils.config import Config
        state = Config.get_project_ui_state(self.project_path)
        collapsed = set(state.get('asset_tree_collapsed', []))
        self._applying_collapse_state = True
        try:
            for i in range(self.topLevelItemCount()):
                item = self.topLevelItem(i)
                if isinstance(item, AssetTreeItem) and item.is_category:
                    if item.asset_type in collapsed:
                        self.collapseItem(item)
                    else:
                        self.expandItem(item)
        finally:
            self._applying_collapse_state = False

    def show_context_menu(self, position):
        """Show right-click context menu for asset management"""
        logger.debug(f"Context menu requested at position: {position}")

        item = self.itemAt(position)
        logger.debug(f"Item at position: {item}")

        if not item:
            logger.debug("No item found at position")
            return

        logger.debug(f"Item type: {type(item)}")
        logger.debug(f"Is AssetTreeItem: {isinstance(item, AssetTreeItem)}")

        if not isinstance(item, AssetTreeItem):
            logger.debug("Item is not an AssetTreeItem")
            return

        logger.debug(f"Is category: {item.is_category}")

        # Multi-select bulk delete (docs/ASSET_MANAGER_PLAN.md (deleted) Tier 3):
        # if 2+ non-category items are selected and the right-clicked item
        # is one of them, show a reduced menu with just the bulk action
        # instead of the full single-item menu below (which assumes
        # exactly one asset).
        selected_assets = [
            it for it in self.selectedItems()
            if isinstance(it, AssetTreeItem) and not it.is_category
        ]
        if len(selected_assets) > 1 and not item.is_category:
            bulk_menu = QMenu(self)
            bulk_rename_action = QAction(
                self.tr("✏️ Rename {0} Selected...").format(len(selected_assets)), self)
            bulk_rename_action.triggered.connect(self.bulk_rename_selected)
            bulk_menu.addAction(bulk_rename_action)
            bulk_delete_action = QAction(
                self.tr("🗑️ Delete {0} Selected").format(len(selected_assets)), self)
            bulk_delete_action.triggered.connect(self.bulk_delete_selected)
            bulk_menu.addAction(bulk_delete_action)
            bulk_menu.exec(self.mapToGlobal(position))
            return

        # Create context menu
        context_menu = QMenu(self)

        if item.is_category:
            # Category menu - show create and import options
            logger.debug(f"Showing category menu for: {item.asset_type}")

            # Create new asset action (one whole string per type: the type's
            # gender changes the rest of the sentence in most languages)
            create_action = QAction(self._create_new_text(item.asset_type), self)
            create_action.triggered.connect(lambda: self.trigger_create_for_category(item.asset_type))
            context_menu.addAction(create_action)

            # Import asset action (only for sprites, sounds, backgrounds - not rooms/objects/playgrounds)
            if item.asset_type not in self._non_importable_categories():
                import_action = QAction(self._import_text(item.asset_type), self)
                import_action.triggered.connect(lambda: self.trigger_import_for_category(item.asset_type))
                context_menu.addAction(import_action)

            # Import Package action for rooms and objects
            if item.asset_type in ["rooms", "objects"]:
                import_pkg_action = QAction(
                    self.tr("📦 Import Room Package...") if item.asset_type == "rooms"
                    else self.tr("📦 Import Object Package..."), self)
                import_pkg_action.triggered.connect(lambda checked=False, at=item.asset_type: self.import_package(at))
                context_menu.addAction(import_pkg_action)

        else:
            # Asset item menu - show rename, delete, properties
            logger.debug(f"Showing context menu for: {item.asset_name}")

            # Rename action
            rename_action = QAction(self.tr("✏️ Rename"), self)
            rename_action.triggered.connect(lambda: self.operations.rename_asset(item))
            context_menu.addAction(rename_action)

            # Import Image action for sprites
            if item.asset_type in ["sprite", "sprites"]:
                import_image_action = QAction(self.tr("📥 Import Image..."), self)
                import_image_action.triggered.connect(lambda: self.import_sprite_image(item))
                context_menu.addAction(import_image_action)

                # Configure animation (sprite strip) action
                configure_anim_action = QAction(self.tr("🎬 Configure Animation..."), self)
                configure_anim_action.triggered.connect(lambda: self.configure_sprite_animation(item))
                context_menu.addAction(configure_anim_action)

                export_png_action = QAction(self.tr("💾 Export as PNG…"), self)
                export_png_action.triggered.connect(lambda: self._export_sprite_png(item))
                context_menu.addAction(export_png_action)

            # Duplicate action
            duplicate_action = QAction(self.tr("📋 Duplicate"), self)
            duplicate_action.triggered.connect(lambda: self.operations.duplicate_asset(item))
            context_menu.addAction(duplicate_action)

            # Delete action
            delete_action = QAction(self.tr("🗑️ Delete"), self)
            delete_action.triggered.connect(lambda: self.operations.delete_asset(item))
            context_menu.addAction(delete_action)

            # Export action for objects and rooms
            if item.asset_type in ["object", "objects", "room", "rooms"]:
                context_menu.addSeparator()
                asset_type_plural = "objects" if item.asset_type in ["object", "objects"] else "rooms"
                export_action = QAction(self.tr("📦 Export Package..."), self)
                export_action.triggered.connect(lambda checked=False, at=asset_type_plural, an=item.asset_name: self.export_resource(at, an))
                context_menu.addAction(export_action)

            # Room reordering actions (only for rooms)
            if item.asset_type in ["room", "rooms"]:
                context_menu.addSeparator()

                # Get all rooms to check position
                rooms_category = None
                for i in range(self.topLevelItemCount()):
                    category = self.topLevelItem(i)
                    if isinstance(category, AssetTreeItem) and category.asset_type == 'rooms':
                        rooms_category = category
                        break

                if rooms_category:
                    room_count = rooms_category.childCount()
                    room_index = rooms_category.indexOfChild(item)

                    is_first = (room_index == 0)
                    is_last = (room_index == room_count - 1)

                    # Move Up
                    move_up_action = QAction(self.tr("⬆️ Move Up"), self)
                    move_up_action.setEnabled(not is_first)
                    move_up_action.triggered.connect(lambda: self.move_room_up(item.asset_name))
                    context_menu.addAction(move_up_action)

                    # Move Down
                    move_down_action = QAction(self.tr("⬇️ Move Down"), self)
                    move_down_action.setEnabled(not is_last)
                    move_down_action.triggered.connect(lambda: self.move_room_down(item.asset_name))
                    context_menu.addAction(move_down_action)

                    context_menu.addSeparator()

                    # Move to Top
                    move_top_action = QAction(self.tr("⏫ Move to Top"), self)
                    move_top_action.setEnabled(not is_first)
                    move_top_action.triggered.connect(lambda: self.move_room_to_top(item.asset_name))
                    context_menu.addAction(move_top_action)

                    # Move to Bottom
                    move_bottom_action = QAction(self.tr("⏬ Move to Bottom"), self)
                    move_bottom_action.setEnabled(not is_last)
                    move_bottom_action.triggered.connect(lambda: self.move_room_to_bottom(item.asset_name))
                    context_menu.addAction(move_bottom_action)

            context_menu.addSeparator()

            # Properties action
            properties_action = QAction(self.tr("⚙️ Properties..."), self)
            properties_action.triggered.connect(lambda: self.show_asset_properties(item))
            context_menu.addAction(properties_action)

        logger.debug("Executing menu at global position")
        context_menu.exec(self.mapToGlobal(position))
        logger.debug("Menu closed")

    def trigger_create_for_category(self, asset_type: str):
        """Trigger create dialog for a specific asset category"""
        logger.debug(f"Create requested for category: {asset_type}")

        # Get the parent IDE window to access the create functionality
        parent = self.parent()
        while parent and not hasattr(parent, 'create_asset'):
            parent = parent.parent()

        if parent and hasattr(parent, 'create_asset'):
            # Call the parent's create_asset method with the asset type
            parent.create_asset(asset_type)
        else:
            # Fallback: try to create locally if method exists
            if hasattr(self, 'create_asset'):
                self.create_asset(asset_type)
            else:
                logger.warning(f"No create_asset handler available for asset type '{asset_type}'")

    def trigger_import_for_category(self, asset_type: str):
        """Trigger import dialog for a specific asset category"""
        logger.debug(f"Import requested for category: {asset_type}")

        # Get the parent IDE window to access the import functionality
        parent = self.parent()
        while parent and not hasattr(parent, 'import_asset'):
            parent = parent.parent()

        if parent and hasattr(parent, 'import_asset'):
            parent.import_asset(asset_type)
        else:
            logger.warning("Could not find parent with import_asset method")
            QMessageBox.information(
                self,
                self.tr("Import Assets"),
                self.tr("Please use the File menu to import {0}").format(asset_type)
            )

    def show_asset_properties(self, item):
        """Show detailed asset properties dialog"""
        if isinstance(item, AssetTreeItem) and not item.is_category:
            dialog = AssetPropertiesDialog(item.asset_data, self)
            dialog.exec()

    def _export_sprite_png(self, item):
        """Export a sprite's PNG file to a user-chosen location."""
        if not isinstance(item, AssetTreeItem) or item.is_category:
            return
        sprite_data = item.asset_data or {}
        file_path = sprite_data.get('file_path', '')
        if not file_path or not self.project_path:
            QMessageBox.warning(self, self.tr("No Image"),
                                self.tr("Sprite '{0}' has no image file.").format(item.asset_name))
            return
        src = Path(self.project_path) / file_path
        if not src.exists():
            QMessageBox.warning(self, self.tr("File Not Found"),
                                self.tr("Image file not found: {0}").format(str(src)))
            return
        dest, _ = QFileDialog.getSaveFileName(
            self, self.tr("Export Sprite as PNG"),
            f"{item.asset_name}.png",
            self.tr("PNG Images (*.png)"))
        if dest:
            from shutil import copy2
            try:
                copy2(str(src), dest)
            except Exception as e:
                QMessageBox.critical(self, self.tr("Export Error"),
                                     self.tr("Failed to export: {0}").format(str(e)))

    def import_sprite_image(self, item):
        """Import an image for a sprite asset"""
        if not isinstance(item, AssetTreeItem) or item.is_category:
            return

        from PySide6.QtWidgets import QFileDialog
        from pathlib import Path

        sprite_name = item.asset_name

        # Open file dialog
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("Select Image for Sprite '{0}'").format(sprite_name),
            str(Path.home()),
            self.tr("Image Files (*.png *.jpg *.jpeg *.bmp *.gif);;All Files (*.*)")
        )

        if not file_path:
            return

        # Use the operations handler to import
        if self.operations.import_sprite_image_for_asset(Path(file_path), sprite_name):
            # Refresh the tree to show the new thumbnail
            self.force_project_refresh()
            QMessageBox.information(
                self,
                self.tr("Success"),
                self.tr("Image imported successfully for sprite '{0}'").format(sprite_name)
            )

    def configure_sprite_animation(self, item):
        """Open the sprite strip configuration dialog"""
        if not isinstance(item, AssetTreeItem) or item.is_category:
            return

        sprite_name = item.asset_name
        sprite_data = item.asset_data

        if not sprite_data:
            QMessageBox.warning(
                self,
                self.tr("No Sprite Data"),
                self.tr("Could not load sprite data for '{0}'").format(sprite_name)
            )
            return

        # Get the sprite image path
        file_path = sprite_data.get('file_path', '')
        if not file_path:
            QMessageBox.warning(
                self,
                self.tr("No Image"),
                self.tr("Sprite '{0}' has no image file. Please import an image first.").format(sprite_name)
            )
            return

        # Build full path
        from pathlib import Path
        if self.project_path:
            full_path = Path(self.project_path) / file_path
        else:
            full_path = Path(file_path)

        if not full_path.exists():
            QMessageBox.warning(
                self,
                self.tr("Image Not Found"),
                self.tr("Could not find image file: {0}").format(str(full_path))
            )
            return

        # Open the sprite strip dialog
        from dialogs.sprite_strip_dialog import SpriteStripDialog
        dialog = SpriteStripDialog(str(full_path), sprite_name, self)

        if dialog.exec():
            # Get the configuration
            config = dialog.get_configuration()

            # Update sprite data through asset manager
            if self.project_manager and hasattr(self.project_manager, 'asset_manager'):
                asset_manager = self.project_manager.asset_manager
                asset_manager.update_sprite_animation(
                    sprite_name,
                    frames=config['frames'],
                    frame_width=config['frame_width'],
                    frame_height=config['frame_height'],
                    speed=config['speed'],
                    animation_type=config['animation_type']
                )

                # Persist BEFORE refreshing: update_sprite_animation only
                # mutates the in-memory cache, and the refresh used to
                # reload from disk — deterministically wiping the
                # just-configured frames while the success dialog claimed
                # otherwise (audit H14).
                self.project_manager.save_project()

                # Refresh the tree
                self.force_project_refresh()

                QMessageBox.information(
                    self,
                    self.tr("Animation Configured"),
                    self.tr("Sprite '{0}' configured with {1} frames at {2} FPS").format(
                        sprite_name, config['frames'], config['speed']
                    )
                )

    def export_resource(self, asset_type: str, asset_name: str):
        """Export a resource (object or room) with dependencies"""
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        from utils.resource_packager import ResourcePackager

        # Get project path
        if not self.project_path:
            QMessageBox.warning(self, self.tr("No Project"), self.tr("No project is currently loaded"))
            return

        project_path = Path(self.project_path)

        # Determine file extension and filter
        if asset_type == 'objects':
            extension = '.gmobj'
            file_filter = "GameMaker Objects (*.gmobj)"
            singular = "object"
        elif asset_type == 'rooms':
            extension = '.gmroom'
            file_filter = "GameMaker Rooms (*.gmroom)"
            singular = "room"
        else:
            return

        # Ask user where to save
        default_filename = f"{asset_name}{extension}"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr("Export {0}").format(singular.title()),
            str(Path.home() / default_filename),
            file_filter
        )

        if file_path:
            output_path = Path(file_path)

            # Export based on type
            if asset_type == 'objects':
                success = ResourcePackager.export_object(project_path, asset_name, output_path)
            else:  # rooms
                success = ResourcePackager.export_room(project_path, asset_name, output_path)

            if success:
                QMessageBox.information(
                    self,
                    self.tr("Export Successful"),
                    self.tr("{0} '{1}' exported to:\n{2}").format(singular.title(), asset_name, output_path)
                )
            else:
                QMessageBox.warning(
                    self,
                    self.tr("Export Failed"),
                    self.tr("Failed to export {0} '{1}'").format(singular, asset_name)
                )

    def import_package(self, asset_type: str):
        """Import a package file (.gmroom or .gmobj) into the project"""
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        from utils.resource_packager import ResourcePackager

        # Get project path
        if not self.project_path:
            QMessageBox.warning(self, self.tr("No Project"), self.tr("No project is currently loaded"))
            return

        project_path = Path(self.project_path)

        # Determine file filter based on asset type
        if asset_type == 'objects':
            file_filter = "GameMaker Objects (*.gmobj);;All Files (*)"
            singular = "object"
        elif asset_type == 'rooms':
            file_filter = "GameMaker Rooms (*.gmroom);;All Files (*)"
            singular = "room"
        else:
            return

        # Ask user for file to import
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("Import Room Package") if singular == "room" else self.tr("Import Object Package"),
            str(Path.home()),
            file_filter
        )

        if file_path:
            package_path = Path(file_path)

            # Import based on type
            if asset_type == 'objects':
                result = ResourcePackager.import_object(package_path, project_path)
            else:  # rooms
                result = ResourcePackager.import_room(package_path, project_path)

            if result:
                # The import only wrote the new asset to project.json on disk;
                # fold it into the live in-memory model so the tree shows it now
                # rather than only after a restart.
                self.force_project_refresh(merge_from_disk=True)

                QMessageBox.information(
                    self,
                    self.tr("Import Successful"),
                    self.tr("{0} '{1}' imported successfully!").format(singular.title(), result)
                )
            else:
                QMessageBox.warning(
                    self,
                    self.tr("Import Failed"),
                    self.tr("Failed to import {0} package").format(singular)
                )

    def on_item_clicked(self, item, column):
        """Handle item click"""
        if isinstance(item, AssetTreeItem) and not item.is_category:
            asset_data = {
                'asset_type': item.asset_type,
                'name': item.asset_name,
                'data': item.asset_data
            }
            self.assetSelected.emit(asset_data)
            # Web style: a plain click also opens it (D7). Ctrl/Shift-clicks only select, for
            # the multi-select bulk actions.
            from PySide6.QtWidgets import QApplication
            if self.web_style and QApplication.keyboardModifiers() == Qt.KeyboardModifier.NoModifier:
                self.assetDoubleClicked.emit(asset_data)

    def on_item_double_clicked(self, item, column):
        """Handle item double click"""
        if self.web_style:
            return            # the click before it already opened the asset
        if isinstance(item, AssetTreeItem) and not item.is_category:
            asset_data = {
                'asset_type': item.asset_type,
                'name': item.asset_name,
                'data': item.asset_data
            }
            self.assetDoubleClicked.emit(asset_data)

    # Asset management methods - delegate to operations handler
    def import_asset(self, files: List[str], asset_type: str, project_path: str):
        """Import asset files - delegates to operations handler"""
        return self.operations.import_asset(files, asset_type, project_path)

    def delete_asset(self, item):
        """Delete an asset - delegates to operations handler"""
        return self.operations.delete_asset(item)

    def bulk_delete_selected(self):
        """Delete every selected (non-category) asset with ONE combined
        confirmation, instead of AssetOperations.delete_asset's own
        per-item dialog popping up once per selected item — Tier 3 of
        docs/ASSET_MANAGER_PLAN.md (deleted). Each item still goes through the
        exact same trash-backed deletion
        (AssetOperations.delete_asset_confirmed) as a single delete.
        """
        items = [
            it for it in self.selectedItems()
            if isinstance(it, AssetTreeItem) and not it.is_category
        ]
        if not items:
            return
        if len(items) == 1:
            # Not actually a bulk case — keep the richer single-item
            # confirmation (with its per-asset usage detail).
            self.operations.delete_asset(items[0])
            return

        names = "\n".join(f"  • {it.asset_type}/{it.asset_name}" for it in items[:15])
        if len(items) > 15:
            names += self.tr("\n  … and {0} more").format(len(items) - 15)
        reply = QMessageBox.question(
            self,
            self.tr("Delete {0} Assets").format(len(items)),
            self.tr(
                "Delete these {0} asset(s)?\n\n{1}\n\n"
                "They will be moved to the project's trash and can be "
                "restored later."
            ).format(len(items), names),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        for item in list(items):
            self.operations.delete_asset_confirmed(item)

    def bulk_rename_selected(self):
        """Rename every selected (non-category) asset in one dialog --
        docs/ASSET_MANAGER_PLAN.md's (deleted) deliberately-deferred batch rename,
        the "different UI shape than delete's uniform 'remove all of
        these'" item: each asset needs its OWN new name, so the dialog
        shows one editable row per asset (pre-filled with its current
        name) plus an optional find/replace-in-names helper that rewrites
        every row at once -- covers both "type each new name by hand" and
        "substitute a common substring across many" without forcing a
        choice between them. Each renamed asset still goes through the
        exact same AssetOperations rename path
        (perform_asset_rename/get_updated_asset_data/
        refresh_asset_item_after_rename) a single rename does.

        Chain/swap renames within one batch (A -> B where B is itself
        being renamed away) are deliberately rejected by the dialog's own
        validation as a name collision -- supporting them correctly would
        need a two-phase apply (temporary names first); the common batch-
        rename case (parallel renames, e.g. a shared prefix substitution)
        doesn't need that complexity.
        """
        items = [
            it for it in self.selectedItems()
            if isinstance(it, AssetTreeItem) and not it.is_category
        ]
        if not items:
            return
        if len(items) == 1:
            # Not actually a bulk case -- keep the simpler single-item dialog.
            self.operations.rename_asset(items[0])
            return

        from .asset_dialogs import BatchRenameDialog
        pairs = [(it.asset_type, it.asset_name) for it in items]
        dialog = BatchRenameDialog(pairs, self.operations.asset_name_exists, self)
        if dialog.exec() != QDialog.Accepted or not dialog.renames:
            return

        by_key = {(it.asset_type, it.asset_name): it for it in items}
        renamed_count = 0
        failures = []
        for (asset_type, current_name), new_name in dialog.renames.items():
            item = by_key.get((asset_type, current_name))
            if item is None:
                continue
            if self.operations.perform_asset_rename(item.asset_data, new_name):
                updated_asset_data = self.operations.get_updated_asset_data(new_name, asset_type)
                if updated_asset_data:
                    item.asset_data = updated_asset_data
                self.operations.refresh_asset_item_after_rename(item, new_name)
                self.asset_renamed.emit(current_name, new_name, asset_type)
                renamed_count += 1
            else:
                failures.append(f"{asset_type}/{current_name}")

        if failures:
            QMessageBox.warning(
                self,
                self.tr("Some Renames Failed"),
                self.tr(
                    "{0} asset(s) renamed successfully.\n\nThese failed:\n{1}"
                ).format(renamed_count, "\n".join(f"  • {f}" for f in failures)),
            )

    def rename_asset(self, item):
        """Rename an asset - delegates to operations handler"""
        return self.operations.rename_asset(item)

    def find_asset_item(self, asset_type: str, asset_name: str):
        """The tree item of an asset (type is the plural category), or None."""
        for category in self._category_items():
            if category.asset_type == asset_type:
                for j in range(category.childCount()):
                    child = category.child(j)
                    if isinstance(child, AssetTreeItem) and child.asset_name == asset_name:
                        return child
        return None

    def rename_asset_named(self, asset_type: str, asset_name: str):
        """Rename an asset named elsewhere (Web style's Properties pane): the right-click
        menu's own path, with its dialog, checks and updates. The renamed item, or None."""
        item = self.find_asset_item(asset_type, asset_name)
        if item is not None and self.operations.rename_asset(item):
            return item
        return None

    def delete_asset_named(self, asset_type: str, asset_name: str) -> bool:
        """Delete an asset named elsewhere: the right-click menu's own path (confirm, Trash)."""
        item = self.find_asset_item(asset_type, asset_name)
        return bool(item is not None and self.operations.delete_asset(item))

    def create_asset(self, asset_type: str):
        """Create a new asset of the specified type"""
        from PySide6.QtWidgets import QInputDialog

        name, ok = QInputDialog.getText(
            self,
            self.tr("Create {0}").format(asset_type.title()[:-1]),
            self.tr("Enter name for new {0}:").format(asset_type[:-1])
        )

        if ok and name:
            from .asset_utils import create_asset_data_template
            asset_data = create_asset_data_template(name, asset_type)
            self.add_asset(asset_type, name, asset_data)

    def _create_new_text(self, asset_type: str) -> str:
        """The category menu's "Create New ..." item, a whole sentence per type (it used to put
        the English type into a translated sentence: "Créer un nouveau Object...")."""
        texts = {
            "sprites": self.tr("➕ Create New Sprite..."),
            "sounds": self.tr("➕ Create New Sound..."),
            "backgrounds": self.tr("➕ Create New Background..."),
            "objects": self.tr("➕ Create New Object..."),
            "rooms": self.tr("➕ Create New Room..."),
            "scripts": self.tr("➕ Create New Script..."),
            "fonts": self.tr("➕ Create New Font..."),
        }
        if asset_type in texts:
            return texts[asset_type]
        # An extension's category (Thymio's playgrounds): its own label.
        category = next((c for c in get_asset_tree_categories() if c.plural == asset_type), None)
        name = category.singular if category else asset_type.rstrip('s')
        return self.tr("➕ Create New {0}...").format(name.title())

    def _import_text(self, asset_type: str) -> str:
        """The category menu's "Import ..." item, a whole sentence per type."""
        texts = {
            "sprites": self.tr("📥 Import Sprites..."),
            "sounds": self.tr("📥 Import Sounds..."),
            "backgrounds": self.tr("📥 Import Backgrounds..."),
            "scripts": self.tr("📥 Import Scripts..."),
            "fonts": self.tr("📥 Import Fonts..."),
        }
        if asset_type in texts:
            return texts[asset_type]
        category = next((c for c in get_asset_tree_categories() if c.plural == asset_type), None)
        return self.tr("📥 Import {0}...").format(category.label if category else asset_type.title())

    # Tree management methods
    @staticmethod
    def _non_importable_categories() -> List[str]:
        """Categories whose assets are authored, not imported from a file."""
        return ["rooms", "objects"] + [
            c.plural for c in get_asset_tree_categories() if not c.importable]

    def add_asset(self, asset_type: str, asset_name: str, asset_data: Dict):
        """Add an asset to the tree"""
        # Find the appropriate category
        category_item = None
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            if isinstance(item, AssetTreeItem) and item.asset_type == asset_type:
                category_item = item
                break

        if category_item:
            # Create new asset item (assigned to parent via constructor)
            AssetTreeItem(
                parent=category_item,
                asset_type=asset_type,
                asset_name=asset_name,
                asset_data=asset_data
            )

    def remove_asset(self, asset_type: str, asset_name: str):
        """Remove an asset from the tree"""
        for i in range(self.topLevelItemCount()):
            category_item = self.topLevelItem(i)
            if isinstance(category_item, AssetTreeItem) and category_item.asset_type == asset_type:
                for j in range(category_item.childCount()):
                    asset_item = category_item.child(j)
                    if isinstance(asset_item, AssetTreeItem) and asset_item.asset_name == asset_name:
                        category_item.removeChild(asset_item)
                        logger.debug(f"Removed {asset_name} from {asset_type} category")
                        return

        logger.error(f"Could not find {asset_name} in {asset_type} category")

    def clear_assets(self):
        """Clear all assets but keep categories"""
        for i in range(self.topLevelItemCount()):
            category_item = self.topLevelItem(i)
            if isinstance(category_item, AssetTreeItem) and category_item.is_category:
                # Remove all children
                while category_item.childCount() > 0:
                    category_item.removeChild(category_item.child(0))

    def refresh_from_project(self, project_data: Dict):
        """Refresh tree from project data maintaining room order"""
        self.clear_assets()

        assets = project_data.get('assets', {})

        # Add all assets (including rooms) using the standard add_asset method
        for asset_type, asset_list in assets.items():
            for asset_name, asset_data in asset_list.items():
                self.add_asset(asset_type, asset_name, asset_data)

        # A rebuild replaces every leaf item, which would otherwise silently
        # drop whatever filter the user had typed into the search box.
        if self._active_filter:
            self.apply_asset_filter(self._active_filter)

    def apply_asset_filter(self, text: str):
        """Filter visible asset items by a case-insensitive name substring.

        Matches against the raw ``asset_name`` (not the displayed text,
        which may carry an emoji/status prefix). A category stays visible
        whenever the filter is empty or it still has at least one matching
        child; separators hide while a filter is active since they'd
        otherwise sit orphaned between hidden categories. No new data
        model — this only toggles Qt item visibility, so selection,
        drag/drop, and everything else keeps working unchanged.
        """
        query = (text or "").strip().lower()
        self._active_filter = query
        for i in range(self.topLevelItemCount()):
            item = self.topLevelItem(i)
            if not (isinstance(item, AssetTreeItem) and item.is_category):
                item.setHidden(bool(query))
                continue
            any_visible = not query
            for j in range(item.childCount()):
                child = item.child(j)
                if not isinstance(child, AssetTreeItem):
                    continue
                match = (not query) or (query in child.asset_name.lower())
                child.setHidden(not match)
                any_visible = any_visible or match
            item.setHidden(bool(query) and not any_visible)

    def get_asset_data(self, asset_type: str, asset_name: str) -> Optional[Dict]:
        """Get asset data by type and name"""
        for i in range(self.topLevelItemCount()):
            category_item = self.topLevelItem(i)
            if isinstance(category_item, AssetTreeItem) and category_item.asset_type == asset_type:
                for j in range(category_item.childCount()):
                    asset_item = category_item.child(j)
                    if isinstance(asset_item, AssetTreeItem) and asset_item.asset_name == asset_name:
                        return asset_item.asset_data

        return None

    # Room ordering methods
    def get_room_list(self):
        """Get ordered list of room names from project data"""
        try:
            project_file = Path(self.project_path) / "project.json"
            if not project_file.exists():
                return []

            with open(project_file, 'r', encoding='utf-8') as f:
                project_data = json.load(f)

            rooms = project_data.get('assets', {}).get('rooms', {})
            return list(rooms.keys())
        except Exception:
            return []

    def move_room_up(self, room_name: str):
        """Move a room up in the order"""
        self._reorder_room(room_name, -1)

    def move_room_down(self, room_name: str):
        """Move a room down in the order"""
        self._reorder_room(room_name, 1)

    def move_room_to_top(self, room_name: str):
        """Move a room to the top of the list"""
        self._reorder_room(room_name, 'top')

    def move_room_to_bottom(self, room_name: str):
        """Move a room to the bottom of the list"""
        self._reorder_room(room_name, 'bottom')

    def _reorder_room(self, room_name: str, direction):
        """Reorder rooms in-place in the live asset_manager.assets_cache.

        Earlier version re-loaded project.json from disk, reordered the dict
        keys there, and assigned that disk-loaded dict back to
        current_project_data / assets_cache. That worked for ordering BUT
        wiped every room's `instances` field in memory: the saved project.json
        only carries room metadata + a `_external_file` pointer (real
        instances live in rooms/<room>.json). The disk-loaded dicts had
        empty instances arrays, so subsequent saves saw "no instances in
        memory but real instances on disk", which is the trigger condition
        for the `_save_rooms_to_files` safeguard — yielding the chorus of
        "⚠️ Preserving N instances from existing file for <room>" warnings
        the user reported. The safeguard correctly preserved data, but in
        memory remained empty until the next full project reload.

        Mutate the live cache instead (same pattern as dropEvent), so room
        order changes and per-room instance lists both stay correct in one
        save round-trip.
        """
        logger.debug(f"_reorder_room: {room_name} → {direction}")
        try:
            from collections import OrderedDict

            ide_window = self.parent()
            while ide_window and not hasattr(ide_window, 'current_project_data'):
                ide_window = ide_window.parent()
            if not ide_window or not getattr(ide_window, 'asset_manager', None):
                logger.error("_reorder_room: could not reach IDE asset_manager")
                return

            cache = ide_window.asset_manager.assets_cache
            rooms = cache.get('rooms')
            if not rooms:
                logger.error("_reorder_room: no rooms in asset_manager cache")
                return

            room_list = list(rooms.keys())
            if room_name not in room_list:
                logger.error(f"_reorder_room: '{room_name}' not in cache")
                return

            current_index = room_list.index(room_name)
            room_list.remove(room_name)
            if direction == 'top':
                new_index = 0
            elif direction == 'bottom':
                new_index = len(room_list)
            else:
                new_index = max(0, min(current_index + direction, len(room_list)))
            room_list.insert(new_index, room_name)

            # Rebuild the OrderedDict in the new order — preserve the *same*
            # room_data dict references so each room's in-memory instances
            # list (populated at load time by _load_rooms_from_files) stays
            # attached. This is the key fix.
            new_rooms = OrderedDict((k, rooms[k]) for k in room_list)
            cache['rooms'] = new_rooms

            # Mirror into current_project_data so any code reading it during
            # this save cycle sees the new order without waiting for the next
            # save_assets_to_project_data() sync.
            assets = ide_window.current_project_data.get('assets')
            if isinstance(assets, dict):
                assets['rooms'] = new_rooms

            # Persist now so the new order survives a crash before next
            # auto-save. The save reads from assets_cache, which now has
            # both the new order AND the original room_data refs (with
            # instances intact), so no "Preserving instances" warning.
            if getattr(ide_window, 'project_manager', None):
                ide_window.project_manager.mark_dirty()
                ide_window.project_manager.save_project()

            # Refresh the tree from the now-current in-memory project data.
            self.refresh_from_project(ide_window.current_project_data)
            if hasattr(ide_window, 'update_status'):
                ide_window.update_status(f"Reordered room: {room_name}")

        except Exception as e:
            logger.error(f"Error reordering room: {e}")
            import traceback
            traceback.print_exc()

    def _refresh_room_display(self):
        """Refresh the room category in the tree after reordering"""
        try:
            # Find rooms category
            rooms_category = None
            for i in range(self.topLevelItemCount()):
                item = self.topLevelItem(i)
                if isinstance(item, AssetTreeItem) and item.asset_type == "rooms":
                    rooms_category = item
                    break

            if not rooms_category:
                return

            # Get current room data
            room_list = self.get_room_list()

            # Store expansion state
            was_expanded = self.isItemExpanded(rooms_category)

            # Clear and rebuild room items
            while rooms_category.childCount() > 0:
                rooms_category.removeChild(rooms_category.child(0))

            # Load project data for room details
            project_file = Path(self.project_path) / "project.json"
            with open(project_file, 'r', encoding='utf-8') as f:
                project_data = json.load(f)

            rooms_data = project_data.get('assets', {}).get('rooms', {})

            # Add rooms in order without position numbers
            for room_name in room_list:
                if room_name in rooms_data:
                    room_data = rooms_data[room_name]
                    AssetTreeItem(
                        parent=rooms_category,
                        asset_type="rooms",
                        asset_name=room_name,
                        asset_data=room_data
                    )

            # Restore expansion state
            if was_expanded:
                self.expandItem(rooms_category)

        except Exception as e:
            logger.error(f"Error refreshing room display: {e}")

    # Project management methods
    def set_project(self, project_path: str, project_data: Dict):
        """Set project and refresh asset tree"""
        try:
            self.project_path = project_path
            self.set_current_project(project_path)

            rooms = project_data.get('assets', {}).get('rooms', {})
            logger.debug(f"asset_tree set_project: room order = {list(rooms.keys())}")

            if isinstance(project_data, dict):
                self.refresh_from_project(project_data)
                # refresh_from_project only repopulates children; category
                # expand state survives the clear/repopulate, but on first
                # load of a project we still need to apply whatever the
                # user had last time.
                self._apply_saved_collapse_state()
            else:
                logger.warning("Invalid project_data, clearing assets")
                self.clear_assets()

        except Exception:
            self.clear_assets()

    def set_current_project(self, project_path: str):
        """Set current project"""
        self.current_project = project_path

    def force_project_refresh(self, merge_from_disk: bool = False):
        """Refresh the tree from the live in-memory project model.

        This must NOT reload the project from disk: disk is stale relative
        to memory by design (sprite imports and drag-reorders only touch
        memory until the next save), so the old load_project() here wiped
        unsaved work, reset the dirty flag, and force-closed every open
        editor without a save prompt via project_loaded ->
        on_project_loaded (audit H13/H14).

        ``merge_from_disk`` is the one exception: package imports
        (``ResourcePackager.import_room`` / ``import_object``) write the new
        asset straight to project.json on disk and never touch memory, so the
        import would stay invisible until the next full reload. When set, the
        newly-written asset keys are folded in from disk first (additive only —
        see ``ProjectManager.merge_imported_assets_from_disk``) so the import
        appears immediately without discarding any unsaved in-memory edits.
        """
        try:
            parent = self.parent()
            while parent:
                if hasattr(parent, 'project_manager'):
                    project_manager = parent.project_manager
                    if merge_from_disk and hasattr(project_manager, 'merge_imported_assets_from_disk'):
                        project_manager.merge_imported_assets_from_disk()
                    data = getattr(project_manager, 'current_project_data', None)
                    if data:
                        # Fold the live cache into project data, then redraw.
                        if getattr(project_manager, 'asset_manager', None):
                            project_manager.asset_manager.save_assets_to_project_data(data)
                        self.refresh_from_project(data)
                        logger.debug("Refreshed asset tree from in-memory project data")
                    break
                parent = parent.parent()
        except Exception as e:
            logger.warning(f"Could not force refresh: {e}")

    # Compatibility methods for existing code
    def update_asset_manager_cache(self, asset_name: str, asset_type: str, asset_data: Dict):
        """Compatibility method - delegates to operations"""
        self.operations.update_asset_manager_cache(asset_name, asset_type, asset_data)

    def save_asset_to_project(self, asset_name: str, asset_type: str, asset_data: Dict, project_path: str) -> bool:
        """Compatibility method - delegates to operations"""
        return self.operations.save_asset_to_project(asset_name, asset_type, asset_data, project_path)

    def get_asset_absolute_path(self, asset_data: Dict) -> Optional[str]:
        """Get absolute path for an asset - needed for image preview functionality"""
        try:
            # Try project_path first (full absolute path)
            if 'project_path' in asset_data:
                asset_path = Path(asset_data['project_path'])
                if asset_path.exists():
                    return str(asset_path)

            # Try relative path with project root
            if 'file_path' in asset_data and self.project_path:
                asset_path = Path(self.project_path) / asset_data['file_path']
                if asset_path.exists():
                    return str(asset_path)

            # Try name-based path construction for imported assets
            if self.project_path and 'name' in asset_data and 'asset_type' in asset_data:
                asset_name = asset_data['name']
                asset_type = asset_data['asset_type']

                # Convert singular to plural for directory name
                type_map = {
                    'sprite': 'sprites',
                    'sound': 'sounds',
                    'background': 'backgrounds',
                    'object': 'objects',
                    'room': 'rooms',
                    'script': 'scripts',
                    'font': 'fonts'
                }
                plural_type = type_map.get(asset_type, asset_type + 's')

                # Common image extensions to try
                extensions = ['.png', '.jpg', '.jpeg', '.gi', '.bmp']

                for ext in extensions:
                    asset_path = Path(self.project_path) / plural_type / f"{asset_name}{ext}"
                    if asset_path.exists():
                        return str(asset_path)

            return None

        except Exception:
            import traceback
            traceback.print_exc()
            return None

    def get_selected_asset(self):
        """Get the currently selected asset data"""
        current = self.currentItem()
        if isinstance(current, AssetTreeItem) and not current.is_category:
            return {
                'type': current.asset_type,
                'name': current.asset_name,
                'data': current.asset_data
            }
        return None
