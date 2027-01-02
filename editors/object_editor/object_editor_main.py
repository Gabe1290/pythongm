#!/usr/bin/env python3
"""
Object Editor for GameMaker IDE
Main object editor class for editing game objects
"""

import json
from pathlib import Path
from typing import Dict, Any

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QLabel,
    QPushButton, QComboBox, QMessageBox, QSizePolicy,
    QTabWidget, QTextEdit
)
from PySide6.QtCore import QObject, Qt, Signal, QTimer
from PySide6.QtGui import QFont

from core.logger import get_logger
logger = get_logger(__name__)

from utils.config import Config
from core.ide_extension_points import get_object_editor_panels
from ..base_editor import BaseEditor
from .object_properties_panel import ObjectPropertiesPanel
from .events import ObjectEventsPanel
from .python_syntax_highlighter import PythonSyntaxHighlighter
# Lazy import: BlocklyVisualProgrammingTab uses QtWebEngine which can
# crash in some PyInstaller builds. Imported on first use instead.
BlocklyVisualProgrammingTab = None
from ..object_editor_components import ActionListWidget, VisualScriptingArea
from .python_code_parser import PythonToActionsParser, events_to_python
from .sync_coordinator import SyncCoordinator, SyncSource, SyncContext


class _ResizeWatcher(QObject):
    """Calls back when one widget (not the whole application) gets an event."""

    def __init__(self, widget, callback):
        super().__init__(widget)
        self._widget, self._callback = widget, callback
        widget.installEventFilter(self)

    def eventFilter(self, obj, event):
        return self._callback(obj, event)

    def stop(self):
        self._widget.removeEventFilter(self)
        self.setParent(None)
        self.deleteLater()


class ObjectEditor(BaseEditor):
    """Main object editor widget"""

    # Additional signals specific to object editor
    object_property_changed = Signal(str, object)  # property_name, value
    object_editor_activated = Signal(str, dict)    # object_name, properties
    test_object_requested = Signal(str, dict)      # object_name, current object data

    # Splitter sizes for [events panel | center tabs]. Numbers are relative;
    # Qt distributes them proportionally to fill the available width.
    _DEFAULT_SPLIT = [600, 400]         # Event List tab — events panel wide
    _NARROW_EVENTS_SPLIT = [200, 900]   # Blockly / Code Editor tabs — events panel at its minimum

    def __init__(self, project_path: str = None, parent=None):
        # Initialize data before calling super().__init__()
        self.available_sprites = {}
        self.current_object_properties = {}
        self._pending_events_data = None
        self.view_code_enabled = False

        # Initialize sync coordinator for preventing infinite sync loops
        self.sync_coordinator = SyncCoordinator()

        # Web style (docs/DESKTOP_WEB_STYLE_PLAN.md U4, read once per run): Blocks / List tabs, in
        # that order, opening on Blocks; the events list folds away while Blocks is shown; the
        # Sprite / Parent / ... settings in one row above, as on the web editor.
        from utils.config import startup_layout_style
        self._web_style = startup_layout_style() == "web"

        # Call parent constructor (this sets up base UI including toolbar)
        super().__init__(project_path, parent)

        # Debounce timer for code-editor auto-apply: typing Python is usually
        # unparseable mid-edit, so wait until the user has paused for ~1.5s
        # before parsing and replacing events. Must be created after
        # super().__init__() so the QObject base is initialised first.
        self._code_auto_apply_timer = QTimer(self)
        self._code_auto_apply_timer.setSingleShot(True)
        self._code_auto_apply_timer.setInterval(1500)
        self._code_auto_apply_timer.timeout.connect(self._auto_apply_code)

        # Object-specific setup AFTER base setup
        self.setup_object_ui()
        self.setup_object_connections()

        # Apply any pending data that was loaded before UI was ready
        if hasattr(self, 'apply_pending_data'):
            self.apply_pending_data()

        self.load_project_assets_if_available()

        # Final check that save functionality is working
        logger.info("ObjectEditor initialization complete")
        if hasattr(self, 'save_action'):
            logger.debug(f"Save action available: {self.save_action.text()}")
        else:
            logger.warning("No save action found after initialization!")

        # Verify events panel exists
        if hasattr(self, 'events_panel'):
            logger.debug("Events panel initialized successfully")
        else:
            logger.warning("Events panel not initialized!")

    def setup_object_ui(self):
        """Setup object editor specific UI"""
        # Clear the base content widget and rebuild
        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # IMPORTANT: Ensure base toolbar actions exist first
        if not hasattr(self, 'save_action') or not self.save_action:
            logger.warning("Save action not found in base toolbar")
            self.ensure_save_button_visible()

        # Push the auto-save indicator to the right end of the toolbar
        self._right_align_auto_save_action()

        # Hide the bottom status strip — auto-save now lives on the toolbar
        if hasattr(self, 'status_widget'):
            self.status_widget.hide()

        # Force toolbar to be visible
        self.toolbar.setVisible(True)
        self.toolbar.show()

        # Ensure save button is properly configured and visible
        self.ensure_save_button_visible()

        # Create main splitter (2-panel layout)
        self.main_splitter = QSplitter(Qt.Horizontal)

        # Create left panel
        left_panel = self.create_left_panel()
        self._events_left_panel = left_panel
        self.main_splitter.addWidget(left_panel)

        # Create center panel
        center_panel = self.create_center_panel()
        self.main_splitter.addWidget(center_panel)

        if self._web_style:
            # The settings row spans the editor's whole width, above the events list and tabs.
            content_layout.addWidget(self.properties_panel)

        # Default split favors the center tabs; events panel shrinks to its
        # minimum when the Blockly tab is active (see _apply_splitter_for_tab).
        self.main_splitter.setSizes(self._DEFAULT_SPLIT)

        # Make BOTH panels resizable and stretchable
        self.main_splitter.setStretchFactor(0, 1)
        self.main_splitter.setStretchFactor(1, 1)

        # Make splitter handle more visible and adjustable
        self.main_splitter.setHandleWidth(4)
        self.main_splitter.setChildrenCollapsible(False)

        # Add splitter to content layout
        content_layout.addWidget(self.main_splitter)

        logger.debug("Object UI setup complete")

        # CRITICAL FIX: Force toolbar visible at the END of setup
        if hasattr(self, 'toolbar'):
            self.toolbar.setVisible(True)
            self.toolbar.show()
            self.toolbar.update()

    def ensure_save_button_visible(self):
        """Ensure the save button is visible and functional"""
        # Check if toolbar exists
        if not hasattr(self, 'toolbar') or not self.toolbar:
            logger.error("No toolbar found, cannot add save button")
            return

        # Check if save_action exists from BaseEditor
        if hasattr(self, 'save_action') and self.save_action:
            logger.debug(f"Save action exists: {self.save_action.text()}")

            # Ensure it's in the toolbar
            toolbar_actions = self.toolbar.actions()
            if self.save_action not in toolbar_actions:
                logger.debug("Save action exists but not in toolbar, adding it")

                # Insert at the beginning of toolbar
                if toolbar_actions:
                    self.toolbar.insertAction(toolbar_actions[0], self.save_action)
                    save_index = self.toolbar.actions().index(self.save_action)
                    if save_index < len(self.toolbar.actions()) - 1:
                        self.toolbar.insertSeparator(self.toolbar.actions()[save_index + 1])
                else:
                    self.toolbar.addAction(self.save_action)
                    self.toolbar.addSeparator()
        else:
            logger.debug("Creating new save action")

            from PySide6.QtGui import QAction, QKeySequence

            # ✅ TRANSLATABLE: Save button text
            self.save_action = QAction(self.tr("💾 Save"), self)
            self.save_action.setShortcut(QKeySequence.Save)
            self.save_action.setToolTip(self.tr("Save object (Ctrl+S)"))

            existing_actions = self.toolbar.actions()

            if existing_actions:
                self.toolbar.insertAction(existing_actions[0], self.save_action)
                self.toolbar.insertSeparator(existing_actions[0])
            else:
                self.toolbar.addAction(self.save_action)
                self.toolbar.addSeparator()

            self.save_action.triggered.connect(self.save)
            logger.debug("Created and connected save action")

        # Ensure action is properly connected
        try:
            self.save_action.triggered.disconnect()
        except (RuntimeError, TypeError):
            pass

        self.save_action.triggered.connect(self.save)

        # Enable/disable based on asset state
        if self.asset_name:
            self.save_action.setEnabled(True)
            logger.debug(f"Save action enabled for asset: {self.asset_name}")
        else:
            self.save_action.setEnabled(False)
            logger.debug("Save action disabled - no asset loaded")

        self.toolbar.setVisible(True)
        self.toolbar.show()

        # Create keyboard shortcut as additional backup
        if not hasattr(self, '_save_shortcut'):
            from PySide6.QtGui import QShortcut, QKeySequence
            self._save_shortcut = QShortcut(QKeySequence("Ctrl+S"), self)
            self._save_shortcut.activated.connect(self.save)
            logger.debug("Added keyboard shortcut backup for save")

    def _right_align_auto_save_action(self):
        """Move the auto-save toolbar action to the right end of the toolbar."""
        if not hasattr(self, 'auto_save_action') or self.auto_save_action is None:
            return
        self.toolbar.removeAction(self.auto_save_action)
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.toolbar.addWidget(spacer)
        self.toolbar.addAction(self.auto_save_action)

    def create_left_panel(self) -> QWidget:
        """Create left panel with events (tabbed: Standard and Thymio modes)"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(0)

        # Create tab widget for switching between Standard and Thymio modes
        self.events_tab_widget = QTabWidget()
        self.events_tab_widget.setTabPosition(QTabWidget.North)

        # Tab 1: Standard Events Panel
        standard_tab = QWidget()
        standard_layout = QVBoxLayout(standard_tab)
        standard_layout.setContentsMargins(0, 5, 0, 0)

        self.events_panel = ObjectEventsPanel()
        self.events_panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        standard_layout.addWidget(self.events_panel)

        # ✅ TRANSLATABLE: Tab titles
        self.events_tab_widget.addTab(standard_tab, self.tr("Standard"))

        # Extension panels (core/ide_extension_points): one extra tab each --
        # the Thymio tab is one of these now (docs/THYMIO_EXTENSION_PLAN.md (deleted),
        # Stage E), registered via PLUGIN_OBJECT_EDITOR_PANELS instead of
        # being built here by name.
        self._extension_panels = {}
        for spec in get_object_editor_panels():
            self._add_extension_panel(spec)

        # Apply project-specific blockly config to events panel (if set)
        self._apply_project_config_to_events_panel()

        layout.addWidget(self.events_tab_widget, 1)

        panel.setMinimumWidth(200)
        panel.setMaximumWidth(10000)
        panel.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)

        logger.debug(f"Left panel created with events_panel and {len(self._extension_panels)} extension panel(s)")

        return panel

    # -- extension panels ---------------------------------------------------

    def _add_extension_panel(self, spec):
        try:
            panel = spec.factory()
        except Exception as e:
            logger.error(f"Object-editor panel {spec.key!r} failed to build: {e}")
            return
        tab = QWidget()
        tab_layout = QVBoxLayout(tab)
        tab_layout.setContentsMargins(0, 5, 0, 0)
        panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        tab_layout.addWidget(panel)
        self._extension_panels[spec.key] = (spec, tab, panel)
        panel.events_modified.connect(lambda k=spec.key: self._on_extension_panel_modified(k))
        panel.event_selected.connect(lambda name, k=spec.key: self._on_extension_event_selected(k, name))
        try:
            visible = bool(spec.is_visible())
        except Exception as e:
            logger.error(f"Object-editor panel {spec.key!r} is_visible failed: {e}")
            visible = False
        if visible:
            self.events_tab_widget.addTab(tab, self.tr(spec.label))

    def set_extension_panel_visible(self, key: str, visible: bool):
        """Show or hide a registered extension panel's tab."""
        entry = self._extension_panels.get(key)
        if entry is None:
            return
        spec, tab, _panel = entry
        index = self.events_tab_widget.indexOf(tab)
        if visible and index == -1:
            self.events_tab_widget.addTab(tab, self.tr(spec.label))
        elif not visible and index != -1:
            self.events_tab_widget.removeTab(index)

    def switch_to_extension_panel(self, key: str):
        """Make a registered panel visible, current, and in sync."""
        entry = self._extension_panels.get(key)
        if entry is None:
            return
        self.set_extension_panel_visible(key, True)
        _spec, tab, panel = entry
        self.events_tab_widget.setCurrentWidget(tab)
        if hasattr(self, 'events_panel'):
            panel.load_events_data(self.events_panel.current_events_data)

    def _on_extension_panel_modified(self, key: str):
        """Merge a panel's events back into the object's events."""
        entry = self._extension_panels.get(key)
        if entry is None or not hasattr(self, 'events_panel'):
            return
        spec, _tab, panel = entry
        panel_data = panel.get_events_data()
        current = self.events_panel.current_events_data
        for event_name, event_data in panel_data.items():
            current[event_name] = event_data
        owned = set(spec.owned_events())
        for event_name in list(current.keys()):
            if event_name in owned and event_name not in panel_data:
                del current[event_name]
        self.events_panel.events_modified.emit()

    def _on_extension_event_selected(self, key: str, event_name: str):
        entry = self._extension_panels.get(key)
        if entry is None or not hasattr(self, 'event_info_label'):
            return
        spec = entry[0]
        if spec.event_label is not None:
            text = spec.event_label(event_name)
            if text:
                self.event_info_label.setText(text)

    def _sync_extension_panels(self, events_data):
        for _spec, _tab, panel in self._extension_panels.values():
            panel.load_events_data(events_data)

    # -- Thymio tab: a thin, generically-named wrapper stays here only
    # because core/ide/_dialogs.py's (still-hidden, out of Stage D/E's
    # scope) toggle_thymio_tab duck-types `widget.set_thymio_tab_visible`.
    # The actual tab -- construction, merge-back, event-label sync -- is
    # 100% the generic extension-panel mechanism above; this method and
    # `Config.get('show_thymio_tab', ...)` gating live in
    # extensions/thymio's `ObjectEditorPanel.is_visible` now, not here.

    def set_thymio_tab_visible(self, visible: bool):
        self.set_extension_panel_visible('thymio', visible)


    def create_center_panel(self) -> QWidget:
        """Create center panel with properties and tabs"""
        logger.debug("Creating center panel...")
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # Use the new ObjectPropertiesPanel
        self.properties_panel = ObjectPropertiesPanel()
        self.properties_panel.property_changed.connect(self.on_property_changed)
        if not self._web_style:               # Web style puts it above the splitter (setup_object_ui)
            layout.addWidget(self.properties_panel)

        # Keep references for compatibility
        self.visible_checkbox = self.properties_panel.visible_checkbox
        self.persistent_checkbox = self.properties_panel.persistent_checkbox
        self.solid_checkbox = self.properties_panel.solid_checkbox

        logger.debug("Creating tab widget...")
        # Create tab widget for different views
        self.center_tabs = QTabWidget()

        logger.debug("Creating traditional tab...")
        # Tab 1: Traditional Event List
        traditional_tab = QWidget()
        traditional_layout = QVBoxLayout(traditional_tab)
        traditional_layout.setContentsMargins(10, 10, 10, 10)

        # ✅ TRANSLATABLE: Placeholder text
        placeholder_label = QLabel(
            self.tr("Actions are managed through the Object Events panel on the left.\n\n"
                   "Select an event and right-click to add actions.")
        )
        placeholder_label.setAlignment(Qt.AlignCenter)
        placeholder_label.setStyleSheet("color: #666; font-size: 12px;")
        traditional_layout.addWidget(placeholder_label)

        # Keep references for compatibility but hide them
        self.actions_widget = ActionListWidget()
        self.actions_widget.hide()
        self.scripting_area = VisualScriptingArea()
        self.scripting_area.hide()

        logger.debug("Adding traditional tab to center_tabs...")
        # ✅ TRANSLATABLE: Tab titles
        self._event_list_tab_index = self.center_tabs.addTab(
            traditional_tab, self.tr("List") if self._web_style else self.tr("📋 Event List"))

        logger.debug("Creating visual programming tab placeholder...")
        # Tab 2: Visual Programming with Blockly — deferred until tab is selected
        # to avoid QtWebEngine segfaults in PyInstaller builds
        self._blockly_placeholder = QWidget()
        self._blockly_tab_index = self.center_tabs.addTab(
            self._blockly_placeholder, self._blocks_tab_title())
        self.center_tabs.setTabEnabled(self._blockly_tab_index, True)
        self.center_tabs.setTabToolTip(
            self._blockly_tab_index, self.tr("Scratch-like block programming"))
        self._blockly_initialized = False
        self.center_tabs.currentChanged.connect(self._on_center_tab_changed)

        logger.debug("Creating code editor tab...")
        # Tab 3: Code Editor (ENABLED - Editable with Syntax Highlighting)
        try:
            code_tab = QWidget()
            code_tab_layout = QVBoxLayout(code_tab)
            code_tab_layout.setContentsMargins(5, 5, 5, 5)

            # Add toolbar for code editor
            code_toolbar = QHBoxLayout()
            code_toolbar.setSpacing(5)

            # Mode selector: View Generated vs Edit Custom
            self.code_mode_label = QLabel(self.tr("Mode:"))
            code_toolbar.addWidget(self.code_mode_label)

            self.code_mode_combo = QComboBox()
            self.code_mode_combo.addItem(self.tr("📖 View Generated Code"))
            self.code_mode_combo.addItem(self.tr("✏️ Edit Custom Code"))
            self.code_mode_combo.currentIndexChanged.connect(self.on_code_mode_changed)
            code_toolbar.addWidget(self.code_mode_combo)

            code_toolbar.addStretch()

            # Auto-apply status pill (visible in Edit mode)
            self.code_status_label = QLabel("")
            self.code_status_label.setVisible(False)
            self.code_status_label.setMinimumWidth(140)
            self.code_status_label.setAlignment(Qt.AlignCenter)
            code_toolbar.addWidget(self.code_status_label)

            # Refresh button (for generated code)
            self.refresh_code_button = QPushButton(self.tr("🔄 Refresh"))
            self.refresh_code_button.clicked.connect(lambda: self.view_generated_code(auto_switch_tab=False))
            code_toolbar.addWidget(self.refresh_code_button)

            code_tab_layout.addLayout(code_toolbar)

            # Code editor with syntax highlighting
            self.code_editor = QTextEdit()
            # ✅ TRANSLATABLE: Placeholder text
            self.code_editor.setPlaceholderText(
                self.tr("# Python code editor\n"
                       "# Switch to 'Edit Custom Code' mode to write your own Python code\n"
                       "# Or view generated code from visual events")
            )
            self.code_editor.setReadOnly(False)  # NOW EDITABLE!

            # Use monospace font for code
            code_font = QFont("Courier New", 10)
            code_font.setStyleHint(QFont.Monospace)
            self.code_editor.setFont(code_font)

            # Set professional code editor colors with light background
            self.code_editor.setStyleSheet("""
                QTextEdit {
                    background-color: #ffffff;
                    color: #000000;
                    border: 1px solid #cccccc;
                    selection-background-color: #b4d5fe;
                }
            """)

            # Add Python syntax highlighter
            self.syntax_highlighter = PythonSyntaxHighlighter(self.code_editor.document())

            # Track code changes
            self.code_editor.textChanged.connect(self.on_code_editor_changed)

            code_tab_layout.addWidget(self.code_editor)

            # Store custom code per event
            self.custom_code_by_event = {}  # event_name -> code_string
            self.current_code_event = "create"  # Default event for custom code

            # Event selector for custom code
            event_selector_layout = QHBoxLayout()
            event_selector_layout.addWidget(QLabel(self.tr("Event for custom code:")))

            self.code_event_combo = QComboBox()
            self.code_event_combo.addItems([
                "create", "step", "draw", "destroy",
                "keyboard_press", "keyboard_release",
                "mouse_left_press", "mouse_right_press"
            ])
            self.code_event_combo.currentTextChanged.connect(self.on_code_event_changed)
            self.code_event_combo.setVisible(False)  # Hidden in view mode
            event_selector_layout.addWidget(self.code_event_combo)
            event_selector_layout.addStretch()

            code_tab_layout.addLayout(event_selector_layout)

            self.code_tab_index = self.center_tabs.addTab(code_tab, self.tr("💻 Code Editor"))
            self.center_tabs.setTabEnabled(self.code_tab_index, True)  # ENABLED!
            self.center_tabs.setTabToolTip(self.code_tab_index, self.tr("Edit Python code or view generated code"))

            # Connect tab change to update code view when Code Editor tab is selected
            self.center_tabs.currentChanged.connect(self._on_tab_changed)
            logger.debug("Code editor tab created with syntax highlighting and edit mode")
        except Exception as e:
            logger.error(f"Error creating code editor tab: {e}")
            import traceback
            traceback.print_exc()

        # docs/KID_UI_SIMPLIFICATION_PLAN.md Phase 1: the junior edition
        # hides the "Event List" and "Code Editor" tabs entirely, leaving
        # Blockly as the only authoring surface -- removeTab() only
        # detaches the widget from the tab bar, it doesn't destroy it, so
        # self.actions_widget/self.code_editor/self.custom_code_by_event
        # and every signal connection above stay intact. A project that
        # already has custom code in an event still loads and runs
        # correctly; the tab to edit it is just not shown in this tier.
        from config.editions import get_current_edition
        if get_current_edition().get("hide_advanced_object_editor_tabs"):
            if hasattr(self, "code_tab_index"):
                self.center_tabs.removeTab(self.center_tabs.indexOf(code_tab))
            self.center_tabs.removeTab(self._event_list_tab_index)
            # Removing tabs shifted the indices. Blockly is now the only,
            # already-current tab, so currentChanged never fires and its
            # lazy initialisation (_on_center_tab_changed) would never run,
            # leaving an empty placeholder. Re-point the index, forget the
            # removed code tab, and initialise once construction finishes.
            self._blockly_tab_index = self.center_tabs.indexOf(self._blockly_placeholder)
            if hasattr(self, "code_tab_index"):
                self.code_tab_index = -1
            QTimer.singleShot(
                0, lambda: self._on_center_tab_changed(self._blockly_tab_index))

        elif self._web_style:
            # Blocks first, then List (the web editor's order), and open on Blocks. Moving tabs
            # shifts their indices, so re-read them; Blocks is then already current, so its lazy
            # initialisation is started once construction finishes, as for the junior edition.
            self.center_tabs.blockSignals(True)
            self.center_tabs.tabBar().moveTab(self.center_tabs.indexOf(self._blockly_placeholder), 0)
            self._blockly_tab_index = self.center_tabs.indexOf(self._blockly_placeholder)
            self._event_list_tab_index = self.center_tabs.indexOf(traditional_tab)
            if hasattr(self, "code_tab_index"):
                self.code_tab_index = self.center_tabs.indexOf(code_tab)
            self.center_tabs.setCurrentIndex(self._blockly_tab_index)
            self.center_tabs.blockSignals(False)
            QTimer.singleShot(
                0, self, lambda: self._on_center_tab_changed(self._blockly_tab_index))

        logger.debug("Adding tabs to layout...")
        layout.addWidget(self.center_tabs, 100)

        panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        panel.setMinimumWidth(200)

        self.center_tabs.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.center_tabs.setMinimumWidth(200)
        self.center_tabs.setMinimumHeight(200)

        logger.debug("Center panel created with all UI elements")

        return panel

    def create_visual_programming_tab(self) -> QWidget:
        """Create the visual programming tab with Blockly"""
        try:
            # Lazy import to avoid crash if QtWebEngine is unavailable
            from .blockly_widget import BlocklyVisualProgrammingTab, qtwebengine_missing_libraries

            # A QtWebEngineProcess that fails to start because a system
            # shared library is missing can abort the WHOLE app, not just
            # fail to load the Blockly page -- a Python try/except cannot
            # catch that (classroom report, 2026-10-10: "clicking the
            # Blockly tab" crashed the packaged Linux build outright). Check
            # with ldd (safe, read-only) BEFORE ever constructing a
            # QWebEngineView, so a real gap shows as this tab's usual
            # fallback label instead of silently killing the IDE.
            missing = qtwebengine_missing_libraries()
            if missing:
                raise RuntimeError(
                    self.tr("Missing system libraries: {0}").format(", ".join(missing)))

            # Create Blockly visual programming tab
            self.blockly_tab = BlocklyVisualProgrammingTab()

            # Connect signals
            self.blockly_tab.events_modified.connect(self.on_blockly_events_modified)
            self.blockly_tab.config_changed.connect(self.on_blockly_config_changed)

            return self.blockly_tab
        except Exception as e:
            logger.error(f"Failed to create Blockly tab: {e}")
            import traceback
            traceback.print_exc()
            # Return a fallback placeholder so the object editor still opens
            self.blockly_tab = None
            fallback = QLabel(self.tr("Blockly visual programming is not available.\n\n"
                                       "Error: {0}").format(str(e)))
            fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
            return fallback

    # ------------------------------------------------------------------ phone preview
    # docs/DESKTOP_PHONE_PREVIEW_PLAN.md P4 (the web editor's mobile U3 / U4): on a phone the object's
    # settings row folds behind a "Properties ▸" button at the end of the Blocks / List bar, the block
    # editor is compact, so the blocks get the room (the editor's toolbar already folds what does not
    # fit into its » menu).

    def set_preview_device(self, device: str):
        """Follows the IDE's device preview: any device splits the settings row in two, a phone also
        folds it and makes the blocks compact (docs/DESKTOP_PHONE_PREVIEW_PLAN.md P4)."""
        self.properties_panel.set_wrapped(device != "computer")
        self.set_phone_preview(device in ("phone", "phone-sideways"))
        self._set_toolbar_in_tab_row(device == "phone-sideways")

    def _set_toolbar_in_tab_row(self, on: bool):
        """A phone held sideways has little height: the editor's toolbar joins the Blocks / List bar's row,
        at its left, as the web editor puts its tabs and that bar on one row (web U8). Whatever does not
        fit goes into the toolbar's » menu."""
        on = bool(on)
        if on == getattr(self, "_toolbar_in_tab_row", False) or not hasattr(self, "toolbar"):
            return
        self._toolbar_in_tab_row = on
        tabs = self.center_tabs
        if on:
            # In a plain holder: a tab widget lays a corner widget out at its size hint, and a toolbar's
            # hint ignores the maximum width that keeps the tabs visible; a holder's hint respects it.
            self._saved_left_corner = tabs.cornerWidget(Qt.Corner.TopLeftCorner)
            self._saved_toolbar_max = self.toolbar.maximumWidth()
            self.layout().removeWidget(self.toolbar)
            holder = QWidget(tabs)
            holder.setObjectName("ObjectToolbarRow")
            row = QHBoxLayout(holder)
            row.setContentsMargins(0, 0, 0, 0)
            row.addWidget(self.toolbar)
            self._toolbar_holder = holder
            tabs.setCornerWidget(holder, Qt.Corner.TopLeftCorner)
            self._tab_row_watcher = _ResizeWatcher(tabs, self._tab_row_resized)   # the tabs' own size
            self._fit_toolbar_in_tab_row()
            holder.show()
            self.toolbar.show()
        else:
            holder = self._toolbar_holder
            self._toolbar_holder = None
            self._tab_row_watcher.stop()
            self._tab_row_watcher = None
            tabs.setCornerWidget(self._saved_left_corner, Qt.Corner.TopLeftCorner)
            self.toolbar.setMaximumWidth(self._saved_toolbar_max)
            self.layout().insertWidget(0, self.toolbar)
            self.toolbar.show()
            holder.setParent(None)
            holder.deleteLater()

    def _fit_toolbar_in_tab_row(self):
        tabs = self.center_tabs
        right = tabs.cornerWidget(Qt.Corner.TopRightCorner)
        room = tabs.width() - tabs.tabBar().sizeHint().width() - \
            (right.sizeHint().width() if right is not None and right.isVisible() else 0) - 8
        self.toolbar.setMaximumWidth(max(room, 60))
        self._toolbar_holder.updateGeometry()

    def _tab_row_resized(self, obj, event):
        from PySide6.QtCore import QEvent
        if event.type() == QEvent.Type.Resize and getattr(self, "_toolbar_in_tab_row", False):
            self._fit_toolbar_in_tab_row()
        return False

    def set_phone_preview(self, on: bool):
        on = bool(on)
        if on == getattr(self, "_phone_preview", False):
            return
        self._phone_preview = on
        tabs = self.center_tabs
        if on:
            self._phone_saved = {
                "corner": tabs.cornerWidget(Qt.Corner.TopRightCorner),
                "panel_visible": self.properties_panel.isVisibleTo(self),
            }
            button = QPushButton(tabs)
            button.setObjectName("ObjectPropertiesToggle")
            button.setCheckable(True)
            button.toggled.connect(self._set_phone_properties_open)
            tabs.setCornerWidget(button, Qt.Corner.TopRightCorner)
            button.show()
            self._phone_properties_button = button
            self._set_phone_properties_open(False)
        else:
            saved = getattr(self, "_phone_saved", None) or {}
            button = getattr(self, "_phone_properties_button", None)
            tabs.setCornerWidget(saved.get("corner"), Qt.Corner.TopRightCorner)
            if button is not None:
                button.setParent(None)
                button.deleteLater()
            self._phone_properties_button = None
            self.properties_panel.setVisible(saved.get("panel_visible", True))
        blockly = getattr(getattr(self, "blockly_tab", None), "blockly_widget", None)
        if blockly is not None:
            blockly.set_compact(on)

    def _set_phone_properties_open(self, open_):
        self.properties_panel.setVisible(bool(open_))
        button = getattr(self, "_phone_properties_button", None)
        if button is not None:
            button.blockSignals(True)
            button.setChecked(bool(open_))
            button.blockSignals(False)
            button.setText(f"{self.tr('Properties')} {'▾' if open_ else '▸'}")

    def phone_properties_open(self):
        return getattr(self, "_phone_preview", False) and self.properties_panel.isVisibleTo(self)

    def _blocks_tab_title(self):
        """The Blockly tab's title: the web editor's word "Blocks" in Web style."""
        return self.tr("Blocks") if getattr(self, "_web_style", False) else self.tr("🧩 Blockly")

    def _on_center_tab_changed(self, index):
        """Initialize Blockly lazily when its tab is first selected"""
        if index == self._blockly_tab_index and not self._blockly_initialized:
            self._blockly_initialized = True
            visual_tab = self.create_visual_programming_tab()
            self.center_tabs.removeTab(self._blockly_tab_index)
            self._blockly_tab_index = self.center_tabs.insertTab(
                index, visual_tab, self._blocks_tab_title())
            self.center_tabs.setCurrentIndex(self._blockly_tab_index)
            self.center_tabs.setTabToolTip(
                self._blockly_tab_index, self.tr("Scratch-like block programming"))
            # Sync events into the newly created Blockly tab
            self._sync_events_to_blockly()

        self._apply_splitter_for_tab(index)

    def _apply_splitter_for_tab(self, index: int):
        """Snap the events/center splitter: the events panel collapses to
        its minimum on tabs that want the full width (Blockly, Code Editor)
        and stays wide on the Event List tab."""
        if not hasattr(self, 'main_splitter') or self.main_splitter is None:
            return
        narrow_indices = {self._blockly_tab_index}
        if hasattr(self, 'code_tab_index'):
            narrow_indices.add(self.code_tab_index)
        sizes = self._NARROW_EVENTS_SPLIT if index in narrow_indices else self._DEFAULT_SPLIT
        self.main_splitter.setSizes(sizes)
        if getattr(self, "_web_style", False) and getattr(self, "_events_left_panel", None) is not None:
            # Web style: the blocks already show every event, so the list folds away (D8).
            self._events_left_panel.setVisible(index != self._blockly_tab_index)

    def on_blockly_config_changed(self, config):
        """Handle Blockly configuration change - update events panel"""
        if hasattr(self, 'events_panel') and self.events_panel:
            self.events_panel.apply_config(config)

    def _apply_project_config_to_events_panel(self):
        """Apply project-specific Blockly config to events panel.

        This ensures the events panel uses the same preset as the Blockly editor,
        which is stored in the project settings.
        """
        from config.blockly_config import PRESETS, BlocklyConfig

        try:
            # Check if we have a project path
            if not hasattr(self, 'project_path') or not self.project_path:
                return

            # Try to load project-specific preset
            project_file = Path(self.project_path) / "project.json"
            if project_file.exists():
                with open(project_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                preset_name = data.get('settings', {}).get('blockly_preset')

                if preset_name and preset_name in PRESETS:
                    # Use the project's preset
                    config = BlocklyConfig.from_dict(PRESETS[preset_name].to_dict())
                    self.events_panel.apply_config(config)
                    logger.info(f"Events panel using project preset: {preset_name}")
                    return

            # No project preset - use global config (already loaded in events panel __init__)
            logger.debug("Events panel using global config (no project preset)")
        except Exception as e:
            logger.warning(f"Error loading project config for events panel: {e}")






    def setup_object_connections(self):
        """Setup object editor specific connections"""
        # Connect events panel
        if hasattr(self, 'events_panel') and self.events_panel:
            try:
                if hasattr(self.events_panel, 'events_modified'):
                    self.events_panel.events_modified.connect(self.on_events_modified)
                if hasattr(self.events_panel, 'event_selected'):
                    self.events_panel.event_selected.connect(self.on_event_selected)
            except AttributeError as e:
                logger.debug(f"Events panel signal not available: {e}")

        # Connect scripting area
        if hasattr(self, 'scripting_area') and self.scripting_area:
            try:
                if hasattr(self.scripting_area, 'script_modified'):
                    self.scripting_area.script_modified.connect(self.on_script_modified)
            except AttributeError as e:
                logger.debug(f"Scripting area signal not available: {e}")

        # Ensure save functionality
        self.ensure_save_functionality()

        self._ensure_play_object_button()

    def _ensure_play_object_button(self):
        """Add the "Play Object" toolbar button once (idempotent, same
        guard style as ensure_save_functionality — this can be called
        more than once as the toolbar gets rebuilt during editor setup).

        Runs the object in an isolated throwaway room via the IDE
        window's test_object (core/ide_window.py) — walks up the parent
        chain the same way the asset tree's create_asset dispatch does,
        since the object editor doesn't hold a direct reference to the
        main window.
        """
        if getattr(self, '_play_object_action', None) is not None:
            return
        if not hasattr(self, 'toolbar'):
            return
        self._play_object_action = self.toolbar.addAction(
            self.tr("▶ Play Object"), self._on_play_object_clicked)
        self._play_object_action.setToolTip(
            self.tr("Run this object alone in a small test room"))

    def _on_play_object_clicked(self):
        if not self.asset_name:
            return
        # Flush pending debounced edits (Blockly sync / code-editor auto-apply)
        # so the test reflects what's on screen, not a stale pre-edit snapshot —
        # same reasoning as save()'s call to this before persisting.
        if hasattr(self, '_flush_pending_auto_applies'):
            self._flush_pending_auto_applies()
        try:
            data = self.get_data()
        except Exception as e:
            logger.warning(f"Could not collect object data for Play Object: {e}")
            return
        self.test_object_requested.emit(self.asset_name, data)

    def ensure_save_functionality(self):
        """Ensure save button and functionality are available"""
        if hasattr(self, 'save_action'):
            if self.asset_name:
                self.save_action.setEnabled(True)

            actions = [action.text() for action in self.toolbar.actions()]
            if not any('Save' in action for action in actions):
                # ✅ TRANSLATABLE: Save action - create action first, then insert
                from PySide6.QtGui import QAction
                save_action = QAction(self.tr("💾 Save"), self)
                save_action.triggered.connect(self.save)
                save_action.setShortcut("Ctrl+S")

                if self.toolbar.actions():
                    self.toolbar.insertAction(self.toolbar.actions()[0], save_action)
                else:
                    self.toolbar.addAction(save_action)
                self.save_action = save_action

                if len(self.toolbar.actions()) > 1:
                    self.toolbar.insertSeparator(self.toolbar.actions()[1])
        else:
            # ✅ TRANSLATABLE: Save action
            self.save_action = self.toolbar.addAction(self.tr("💾 Save"), self.save)
            self.save_action.setShortcut("Ctrl+S")
            self.save_action.setEnabled(True)

            self.toolbar.removeAction(self.save_action)
            if self.toolbar.actions():
                self.toolbar.insertAction(self.toolbar.actions()[0], self.save_action)
            else:
                self.toolbar.addAction(self.save_action)

        if not hasattr(self, '_save_shortcut'):
            from PySide6.QtGui import QShortcut, QKeySequence
            self._save_shortcut = QShortcut(QKeySequence("Ctrl+S"), self)
            self._save_shortcut.activated.connect(self.save)

    def save(self):
        """Manual save method for the object editor"""
        if not self.asset_name:
            logger.warning("Cannot save: No asset loaded")
            return False

        logger.debug(f"Manual save triggered for: {self.asset_name}")

        # Flush any pending auto-apply work so save reads the latest state.
        # Without this, a save that lands inside the Blockly (250 ms) or
        # code-editor (1500 ms) debounce window would persist the events
        # panel's pre-edit snapshot.
        self._flush_pending_auto_applies()

        self._saving = True
        try:
            # Validate data first
            is_valid, error_msg = self.validate_data()
            if not is_valid:
                # ✅ TRANSLATABLE: Error dialog
                QMessageBox.warning(
                    self,
                    self.tr("Validation Error"),
                    self.tr("Cannot save: {0}").format(error_msg)
                )
                return False

            # Get current data (including events)
            data = self.get_data()

            # Debug output for events
            events_count = len(data.get('events', {}))
            logger.debug(f"Saving object with {events_count} events")
            if events_count > 0:
                for event_name in data['events'].keys():
                    logger.debug(f"  - Saving event: {event_name}")

            # Emit save request signal
            self.save_requested.emit(self.asset_name, data)

            # Update state
            self.is_modified = False
            self.save_action.setEnabled(False)

            # Stop auto-save timer
            if hasattr(self, '_save_timer'):
                self._save_timer.stop()
            self.auto_save_timer.stop()

            # Update UI to show saved state
            # ✅ TRANSLATABLE: Status message
            self.update_status(self.tr("Saved: {0}").format(self.asset_name))
            self.update_window_title()

            # Stop the status widget blink timer
            if hasattr(self, 'status_widget'):
                self.status_widget.set_saved()

            logger.info(f"Successfully saved object: {self.asset_name}")
            return True

        except Exception as e:
            error_msg = f"Error saving object: {e}"
            logger.error(error_msg)
            # ✅ TRANSLATABLE: Error dialog
            QMessageBox.critical(
                self,
                self.tr("Save Error"),
                self.tr("Error saving object: {0}").format(e)
            )
            return False
        finally:
            self._saving = False

    def load_asset(self, asset_name: str, asset_data: Dict[str, Any]):
        """Load object asset data"""
        logger.debug(f"Loading object asset: {asset_name}")

        # Call parent method
        super().load_asset(asset_name, asset_data)

        # Ensure save button is available and enabled after loading
        self.ensure_save_button_visible()

        # Enable save action since we now have an asset
        if hasattr(self, 'save_action') and self.save_action:
            self.save_action.setEnabled(True)
            logger.debug(f"Enabled save action for {asset_name}")

        logger.debug(f"Object asset loaded: {asset_name}")

    def load_project_assets_if_available(self):
        """Load project assets if project path is available"""
        if self.project_path:
            self.load_project_assets()

    def _ide_project_data(self):
        """The IDE's live in-memory project data, if reachable by walking up the
        widget parents (mirrors notify_sprite_change).

        A freshly imported sprite is added here immediately but isn't written to
        project.json until the project is saved, so prefer this over the on-disk
        read — otherwise a just-imported sprite is missing from the object
        editor's sprite combo until the next save. Returns None when unreachable
        (e.g. some detached windows), so callers fall back to the disk read."""
        parent = self.parent()
        while parent is not None:
            data = getattr(parent, 'current_project_data', None)
            if data:
                return data
            parent = parent.parent()
        return None

    def apply_available_sprites(self, sprites: Dict[str, Any]):
        """Set the sprite list from an external in-memory source — the IDE
        pushing its live sprites (which include a just-imported sprite not yet
        written to project.json).

        Complements the parent-walk in load_project_assets: a *floated* editor's
        Qt parent chain may not reach the IDE, so it can't find the live data on
        its own. The IDE knows every open editor, so it pushes the list here.
        set_available_sprites preserves the current combo selection."""
        self.available_sprites = sprites or {}
        if hasattr(self, 'properties_panel'):
            self.properties_panel.set_available_sprites(self.available_sprites)

    def load_project_assets(self):
        """Load available sprites from project"""
        sprite_count = 0
        # Initialise outside the try so the post-except properties-panel
        # path doesn't NameError when load_project_data raises.
        project_data = None
        try:
            # Prefer the IDE's live data (includes imported-but-unsaved assets);
            # fall back to the on-disk project.json when it isn't reachable.
            project_data = self._ide_project_data() or self.load_project_data()

            if project_data:
                assets = project_data.get('assets', {})

                # Load sprites for sprite assignment
                self.available_sprites = assets.get('sprites', {})

                # Update status
                sprite_count = len(self.available_sprites)
                # ✅ TRANSLATABLE: Status message
                self.update_status(self.tr("Loaded {0} sprites").format(sprite_count))

                # Load Blockly preset from project settings and apply to events panel
                settings = project_data.get('settings', {})
                blockly_preset = settings.get('blockly_preset')
                if blockly_preset and hasattr(self, 'events_panel') and self.events_panel:
                    from config.blockly_config import PRESETS, BlocklyConfig
                    if blockly_preset in PRESETS:
                        config = BlocklyConfig.from_dict(PRESETS[blockly_preset].to_dict())
                        self.events_panel.apply_config(config)
                        logger.info(f"Applied project Blockly preset '{blockly_preset}' to events panel")

                    # Auto-switch to the Thymio panel if using the Thymio
                    # preset. A named exception, like set_thymio_tab_visible
                    # above -- the blockly-preset system has no generic
                    # "preset X switches to panel Y" mapping (out of this
                    # stage's scope), but the actual switch is now the fully
                    # generic extension-panel mechanism.
                    if blockly_preset == 'thymio':
                        self.switch_to_extension_panel('thymio')
                        logger.info("Switched to Thymio mode (project uses thymio preset)")

        except Exception as e:
            logger.error(f"Error loading project assets: {e}")
            # ✅ TRANSLATABLE: Error message
            self.update_status(self.tr("Error loading assets: {0}").format(e))

        # Pass sprites and objects to properties panel
        if hasattr(self, 'properties_panel'):
            logger.debug(f"Setting {sprite_count} sprites in properties panel")
            self.properties_panel.set_available_sprites(self.available_sprites)
            if project_data:
                objects = project_data.get('assets', {}).get('objects', {})
                self.properties_panel.set_available_objects(
                    objects, self.asset_name or '')

    def load_data(self, data: Dict[str, Any]):
        """Load object data into the editor"""
        # Initialise so the Blockly-fallback elif below can read it even
        # when the events_panel branch was skipped.
        events_data = data.get('events', {}) if isinstance(data, dict) else {}
        try:
            # Store object properties
            self.current_object_properties = data.copy()

            # Store events data for later if UI not ready
            self._pending_events_data = events_data

            # Load events data only if events_panel exists
            if hasattr(self, 'events_panel') and self.events_panel:

                if events_data:
                    # Extract custom code from execute_code actions
                    for event_name, event_info in events_data.items():
                        if isinstance(event_info, dict):
                            for action in event_info.get('actions', []):
                                if isinstance(action, dict) and action.get('action') == 'execute_code':
                                    code = action.get('parameters', {}).get('code', '')
                                    if code and hasattr(self, 'custom_code_by_event'):
                                        self.custom_code_by_event[event_name] = code

                self.events_panel.load_events_data(events_data)

                if hasattr(self, '_extension_panels'):
                    self._sync_extension_panels(events_data)
            else:
                logger.debug("Events panel not initialized yet, storing for later")

            # Load properties into properties panel
            if hasattr(self, 'properties_panel'):
                self.properties_panel.load_properties(data)

            # Load Blockly workspace data
            blockly_xml = data.get('blockly_workspace', '')
            if blockly_xml and hasattr(self, 'blockly_tab') and self.blockly_tab:
                try:
                    self.blockly_tab.load_workspace_xml(blockly_xml)
                    logger.debug("Loaded Blockly workspace from saved data")
                except Exception as e:
                    logger.debug(f"Could not load Blockly workspace: {e}")
            elif events_data and hasattr(self, 'blockly_tab') and self.blockly_tab:
                # No saved Blockly workspace, but we have events - sync them to Blockly
                try:
                    self.blockly_tab.load_events_data(events_data)
                    logger.debug(f"Synced {len(events_data)} events to Blockly (no saved workspace)")
                except Exception as e:
                    logger.debug(f"Could not sync events to Blockly: {e}")

            # Update display only if UI elements exist
            if hasattr(self, 'object_info_label'):
                self.update_object_info()

            # Emit signal for IDE properties panel
            if hasattr(self, 'object_editor_activated'):
                self.object_editor_activated.emit(self.asset_name, self.current_object_properties)

        except Exception as e:
            logger.warning(f"Warning during object data loading: {e}")
            self.current_object_properties = data.copy()

    def apply_pending_data(self):
        """Apply any pending data after UI is fully initialized"""
        if hasattr(self, '_pending_events_data') and self._pending_events_data:
            if hasattr(self, 'events_panel') and self.events_panel:
                logger.debug(f"Applying pending events data: {len(self._pending_events_data)} events")
                self.events_panel.load_events_data(self._pending_events_data)
                self._pending_events_data = None

        # Update object info if needed
        if hasattr(self, 'object_info_label') and self.asset_name:
            self.update_object_info()

    def get_data(self) -> Dict[str, Any]:
        """Get current object data"""
        # Collect events and scripts safely
        events_data = {}
        script_data = {}

        try:
            if hasattr(self, 'events_panel') and self.events_panel and hasattr(self.events_panel, 'get_events_data'):
                events_data = self.events_panel.get_events_data()
                logger.debug(f"Got {len(events_data)} events from events panel")
        except Exception as e:
            logger.debug(f"Could not get events data: {e}")

        try:
            if hasattr(self, 'scripting_area') and self.scripting_area and hasattr(self.scripting_area, 'get_script_data'):
                script_data = self.scripting_area.get_script_data()
        except Exception as e:
            logger.debug(f"Could not get script data: {e}")

        # Merge script data into events data
        for event_name, actions in script_data.items():
            if event_name in events_data:
                events_data[event_name]['actions'] = actions

        # Get properties from properties panel
        properties = {}
        if hasattr(self, 'properties_panel'):
            properties = self.properties_panel.get_properties()

        # Get object properties from current stored properties
        # Use sprite from properties panel (which reflects UI state) over stored properties
        sprite_name = properties.get('sprite', self.current_object_properties.get('sprite', ''))
        parent_name = properties.get('parent', self.current_object_properties.get('parent', ''))
        object_data = {
            'name': self.asset_name or 'obj_object1',
            'sprite': sprite_name,
            'parent': parent_name,
            'visible': properties.get('visible', self.current_object_properties.get('visible', True)),
            'solid': properties.get('solid', self.current_object_properties.get('solid', False)),
            'persistent': properties.get('persistent', self.current_object_properties.get('persistent', False)),
            'remember_destroyed': properties.get('remember_destroyed', self.current_object_properties.get('remember_destroyed', False)),
            'events': events_data,
            'asset_type': 'object',
            'imported': True
        }
        # Depth: written when it is set (or the object already had one), so objects that never used it
        # keep their files unchanged. A save merges into the stored object (ProjectManager.update_asset).
        depth = properties.get('depth', self.current_object_properties.get('depth', 0))
        if depth or 'depth' in self.current_object_properties:
            object_data['depth'] = depth

        # Add Blockly workspace data
        if hasattr(self, 'blockly_tab') and self.blockly_tab:
            try:
                blockly_xml = self.blockly_tab.get_workspace_xml()
                if blockly_xml:
                    object_data['blockly_workspace'] = blockly_xml
            except Exception as e:
                logger.debug(f"Could not get Blockly workspace: {e}")

            # Transient (not persisted on the object itself): this
            # object's own exported "My Blocks" definitions, for
            # on_editor_save_requested (core/ide/_editor_lifecycle.py) to
            # fold into the project-wide registry
            # (current_project_data['custom_blocks']) and strip back out
            # before the object's own record is saved. docs/
            # BLOCKLY_SCRATCH_PARITY_PLAN.md, 2026-10-22 follow-up.
            try:
                custom_blocks_export = self.blockly_tab.get_custom_blocks_export()
                if custom_blocks_export:
                    object_data['_custom_blocks_export'] = custom_blocks_export
            except Exception as e:
                logger.debug(f"Could not get custom blocks export: {e}")

        return object_data

    def validate_data(self) -> tuple[bool, str]:
        """Validate current object data"""
        try:
            data = self.get_data()

            # Check required fields
            if not data.get('name'):
                # ✅ TRANSLATABLE: Validation error
                return False, self.tr("Object name is required")

            # Validate sprite reference if assigned. Skipped when
            # available_sprites is empty/unknown (L15,
            # docs/FULL_AUDIT_2026-09-07.md): a floated editor whose parent
            # chain can't reach the IDE, or hasn't yet received the
            # apply_available_sprites() push, has no reliable list to
            # validate against -- rejecting every save with "does not
            # exist" (even for a perfectly valid sprite) is worse than
            # skipping a check we have no real information for.
            sprite_name = data.get('sprite', '')
            if (sprite_name and self.available_sprites
                    and sprite_name not in self.available_sprites):
                # ✅ TRANSLATABLE: Validation error
                return False, self.tr("Referenced sprite '{0}' does not exist").format(sprite_name)

            # Validate events
            events = data.get('events', {})
            for event_name, event_data in events.items():
                if not isinstance(event_data, dict):
                    # ✅ TRANSLATABLE: Validation error
                    return False, self.tr("Event '{0}' has invalid data structure").format(event_name)

                actions = event_data.get('actions', [])
                if not isinstance(actions, list):
                    # ✅ TRANSLATABLE: Validation error
                    return False, self.tr("Event '{0}' has invalid actions data").format(event_name)

            return True, ""

        except Exception as e:
            # ✅ TRANSLATABLE: Validation error
            return False, self.tr("Validation error: {0}").format(e)

    def on_property_changed(self, property_name: str, value):
        """Handle property changes from properties panel"""
        logger.debug(f"ObjectEditor.on_property_changed called: {property_name} = {value}")

        # Handle View Code checkbox
        if property_name == 'view_code':
            self.view_code_enabled = value
            if value:
                # Auto-generate and display code
                self.view_generated_code(auto_switch_tab=True)
            return

        # Special handling for sprite changes
        if property_name == 'sprite':
            logger.debug(f"Sprite change detected in object editor: {value}")
            self.update_object_property_from_ide('sprite', value)
            return

        # Handle boolean properties (visible, solid, persistent, remember_destroyed)
        if property_name in ['visible', 'solid', 'persistent', 'remember_destroyed']:
            self.update_object_property_from_ide(property_name, value)
            """Handle property changes """
            logger.debug(f"Property changed: {property_name} = {value}")

        # Update current properties
        if not hasattr(self, 'current_object_properties'):
            self.current_object_properties = {}

        old_sprite = None
        if property_name == 'sprite':
            old_sprite = self.current_object_properties.get('sprite', '')

        self.current_object_properties[property_name] = value

        # Update display
        if hasattr(self, 'update_object_info'):
            self.update_object_info()

        # Notify sprite changes
        if property_name == 'sprite' and self.asset_name:
            self.notify_sprite_change(self.asset_name, old_sprite or '', value or '')

        # Mark as modified
        self.mark_modified()

    def update_object_property_from_ide(self, property_name: str, value):
        """Update object property from IDE properties panel"""
        # Don't accept property changes during save (prevents auto-save feedback loop)
        if getattr(self, '_saving', False):
            return

        # Check if value actually changed
        if hasattr(self, 'current_object_properties'):
            current_value = self.current_object_properties.get(property_name)
            if current_value == value:
                return

        # Add recursion prevention
        if hasattr(self, '_processing_update') and self._processing_update:
            return

        self._processing_update = True
        try:
            logger.debug(f"Object editor: {property_name} = {value}")

            old_sprite = None
            if property_name == 'sprite' and hasattr(self, 'current_object_properties'):
                old_sprite = self.current_object_properties.get('sprite', '')

            if not hasattr(self, 'current_object_properties'):
                self.current_object_properties = {}

            self.current_object_properties[property_name] = value

            if hasattr(self, 'update_object_info'):
                self.update_object_info()

            if property_name == 'sprite' and self.asset_name:
                self.notify_sprite_change(self.asset_name, old_sprite or '', value or '')

            self.is_modified = True
            if hasattr(self, 'save_action'):
                self.save_action.setEnabled(True)

            if hasattr(self, 'data_modified'):
                self.data_modified.emit(self.asset_name)

            if hasattr(self, 'update_window_title'):
                self.update_window_title()

            if self.auto_save_enabled:
                self.start_auto_save_timer()

        finally:
            self._processing_update = False

    def _flush_pending_auto_applies(self):
        """Synchronously apply any pending Blockly or code-editor edits.

        The Blockly editor and the code editor both auto-apply changes on
        a debounce timer. If save fires inside that window the events
        panel hasn't seen the latest edit yet, so save would persist a
        stale snapshot. Flushing forces both timers to fire now.
        """
        if hasattr(self, 'blockly_tab') and self.blockly_tab:
            try:
                self.blockly_tab.flush_pending_apply()
            except Exception as e:
                logger.debug(f"Could not flush Blockly pending apply: {e}")
        if hasattr(self, '_code_auto_apply_timer') and self._code_auto_apply_timer.isActive():
            self._code_auto_apply_timer.stop()
            try:
                self._auto_apply_code()
            except Exception as e:
                logger.debug(f"Could not flush code-editor pending apply: {e}")

    def mark_modified(self):
        """Mark the object as modified and enable save button"""
        # Don't re-mark during save (prevents auto-save feedback loop)
        if getattr(self, '_saving', False):
            return
        if hasattr(self, 'is_modified'):
            self.is_modified = True
        if hasattr(self, 'save_action'):
            self.save_action.setEnabled(True)
        if hasattr(self, 'data_modified'):
            self.data_modified.emit(self.asset_name)
        if hasattr(self, 'update_window_title'):
            self.update_window_title()

    def notify_sprite_change(self, object_name: str, old_sprite: str, new_sprite: str):
        """Notify IDE of sprite changes so room editors can update"""
        parent = self.parent()
        while parent:
            if hasattr(parent, 'refresh_object_sprites'):
                parent.refresh_object_sprites(object_name, old_sprite, new_sprite)
                break
            parent = parent.parent()

    def update_object_info(self):
        """Update object information display"""
        # The info bar that this populated has been removed; kept as a no-op
        # so legacy callers (and hasattr guards elsewhere) stay valid.
        return

    # Event handlers
    def on_event_selected(self, event_name: str):
        """Handle event selection"""
        self.scripting_area.set_current_event(event_name)
        self.update_status(self.tr("Editing event: {0}").format(event_name))

    def on_events_modified(self):
        """Handle events modification from the events panel"""
        # Skip if this change is from a sync operation (not user-initiated)
        if self.sync_coordinator.should_skip_for(SyncSource.EVENTS):
            return

        self.data_modified.emit(self.asset_name)

        # Auto-update code view if View Code is enabled
        if hasattr(self, 'view_code_enabled') and self.view_code_enabled:
            self._update_code_view()

        # Sync events to Blockly and Code (bidirectional sync: Events → Others)
        with SyncContext(self.sync_coordinator, SyncSource.EVENTS) as can_sync:
            if can_sync:
                self._sync_events_to_blockly()
                self._update_code_view()

    def _sync_events_to_blockly(self):
        """Sync current events to Blockly visual programming tab"""
        if not hasattr(self, 'blockly_tab') or not self.blockly_tab:
            return

        if not hasattr(self, 'events_panel') or not self.events_panel:
            return

        # Get current events data
        events_data = self.events_panel.get_events_data()

        if events_data:
            # Load events into Blockly
            self.blockly_tab.load_events_data(events_data)

    def on_blockly_events_modified(self, events: dict):
        """Handle events modified from Blockly visual programming"""
        event_keys = list(events.keys()) if isinstance(events, dict) else None
        logger.debug(f"[Editor] on_blockly_events_modified: got {len(events) if events else 0} events: {event_keys}")
        # Skip if this change is from a sync operation (not user-initiated)
        if self.sync_coordinator.should_skip_for(SyncSource.BLOCKLY):
            logger.debug(f"[Editor] on_blockly_events_modified: SKIPPED (sync_coordinator says skip; current source = {self.sync_coordinator.get_sync_source()})")
            return

        with SyncContext(self.sync_coordinator, SyncSource.BLOCKLY) as can_sync:
            if can_sync and hasattr(self, 'events_panel') and self.events_panel:
                logger.debug("[Editor] on_blockly_events_modified: pushing to events_panel.load_events_data")
                # Replace events panel with Blockly events (handles deletions)
                self.events_panel.load_events_data(events)

                # Update code view
                self._update_code_view()

                # Mark as modified
                self.mark_modified()

                # Update status
                self.update_status(self.tr("Applied {0} events from visual blocks").format(len(events)))

    def on_script_modified(self):
        """Handle script modification"""
        self.data_modified.emit(self.asset_name)

    def on_action_selected(self, action_name: str, action_data: Dict):
        """Handle action selection"""
        category = action_data.get('category', 'Unknown')
        # ✅ TRANSLATABLE: Status message
        self.update_status(self.tr("Selected action: {0} ({1})").format(action_name, category))

    def _update_code_view(self):
        """Update the code editor with generated Python code from events.

        This is called automatically when events change and View Code is enabled,
        or when syncing from other sources.
        """
        if not hasattr(self, 'code_editor') or not self.code_editor:
            return

        # Only update if in View mode (not Edit mode)
        if hasattr(self, 'code_mode_combo') and self.code_mode_combo.currentIndex() == 1:
            return  # In edit mode, don't overwrite user's code

        if not hasattr(self, 'events_panel') or not self.events_panel:
            return

        events_data = self.events_panel.get_events_data()

        if not events_data or len(events_data) == 0:
            code_text = self.tr("# No events or actions have been added yet.\n"
                               "# Add events in the Object Events panel to see generated code here.")
            self.code_editor.setPlainText(code_text)
            return

        # Use the new parser to generate Python code
        object_name = self.asset_name or 'obj_object'
        code_text = events_to_python(object_name, events_data)

        # Show in code editor
        self.code_editor.setPlainText(code_text)

    def view_generated_code(self, auto_switch_tab=True):
        """View generated Python code - triggered by toolbar button"""
        if not hasattr(self, 'events_panel') or not self.events_panel:
            return

        events_data = self.events_panel.get_events_data()

        if not events_data or len(events_data) == 0:
            # ✅ TRANSLATABLE: Placeholder text
            code_text = self.tr("# No events or actions have been added yet.\n"
                               "# Add events in the Object Events panel to see generated code here.")
            self.code_editor.setPlainText(code_text)
        else:
            # Use the new parser to generate Python code
            object_name = self.asset_name or 'obj_object'
            code_text = events_to_python(object_name, events_data)
            self.code_editor.setPlainText(code_text)

        # Optionally switch to code editor tab
        if auto_switch_tab:
            # Find code editor tab index (should be 2: Events, Visual, Code)
            for i in range(self.center_tabs.count()):
                if "Code" in self.center_tabs.tabText(i):
                    self.center_tabs.setCurrentIndex(i)
                    break

        # ✅ TRANSLATABLE: Status message
        self.update_status(self.tr("Generated code view updated"))

    def _generate_event_code(self, event_name: str, event_data) -> str:
        """Generate code for a single event"""
        code = ""

        # Handle keyboard events specially
        if event_name == "keyboard":
            code += "    def on_keyboard(self, key, game):\n"
            code += "        \"\"\"Keyboard event - fires while key is held\"\"\"\n"
            for key_name, key_data in event_data.items():
                if key_name == "actions" or not isinstance(key_data, dict):
                    continue
                code += f"        if key == '{key_name}':\n"
                if 'actions' in key_data:
                    for action in key_data['actions']:
                        code += self._generate_action_code(action, indent=12)
                code += "\n"
            code += "\n"

        # Handle keyboard_press events
        elif event_name == "keyboard_press":
            code += "    def on_keyboard_press(self, key, game):\n"
            code += "        \"\"\"Keyboard press event - fires once when key pressed\"\"\"\n"
            for key_name, key_data in event_data.items():
                if key_name == "actions" or not isinstance(key_data, dict):
                    continue
                code += f"        if key == '{key_name}':\n"
                if 'actions' in key_data:
                    for action in key_data['actions']:
                        code += self._generate_action_code(action, indent=12)
                code += "\n"
            code += "\n"

        # Handle keyboard_release events
        elif event_name == "keyboard_release":
            code += "    def on_keyboard_release(self, key, game):\n"
            code += "        \"\"\"Keyboard release event - fires once when key released\"\"\"\n"
            for key_name, key_data in event_data.items():
                if key_name == "actions" or not isinstance(key_data, dict):
                    continue
                code += f"        if key == '{key_name}':\n"
                if 'actions' in key_data:
                    for action in key_data['actions']:
                        code += self._generate_action_code(action, indent=12)
                code += "\n"
            code += "\n"

        # Handle step event
        elif event_name == "step":
            code += "    def step(self, game):\n"
            code += "        \"\"\"Step event - fires every frame\"\"\"\n"
            if isinstance(event_data, dict) and 'actions' in event_data:
                for action in event_data['actions']:
                    code += self._generate_action_code(action, indent=8)
            code += "\n"

        # Handle collision events
        elif event_name.startswith("collision_with_"):
            target_obj = event_name.replace("collision_with_", "")
            code += f"    def on_collision_{target_obj}(self, other, game):\n"
            code += "        \"\"\"Collision with {target_obj}\"\"\"\n"
            if isinstance(event_data, dict) and 'actions' in event_data:
                for action in event_data['actions']:
                    code += self._generate_action_code(action, indent=8)
            code += "\n"

        # Handle mouse events
        elif event_name.startswith("mouse_"):
            code += f"    def on_{event_name}(self, game):\n"
            code += "        \"\"\"Mouse event: {event_name}\"\"\"\n"
            if isinstance(event_data, dict) and 'actions' in event_data:
                for action in event_data['actions']:
                    code += self._generate_action_code(action, indent=8)
            code += "\n"

        # Handle other events
        else:
            code += f"    def on_{event_name}(self, game):\n"
            code += "        \"\"\"Event: {event_name}\"\"\"\n"
            if isinstance(event_data, dict) and 'actions' in event_data:
                for action in event_data['actions']:
                    code += self._generate_action_code(action, indent=8)
            code += "\n"

        return code

    def _on_tab_changed(self, index):
        """Handle tab change - update code view when Code Editor tab is selected"""
        if hasattr(self, 'code_tab_index') and index == self.code_tab_index:
            # Only update if in View mode (not Edit mode)
            if hasattr(self, 'code_mode_combo') and self.code_mode_combo.currentIndex() == 0:
                self._update_code_view()

    def on_code_mode_changed(self, index):
        """Handle code editor mode change"""
        is_edit_mode = (index == 1)  # 0=View, 1=Edit

        if is_edit_mode:
            # Switch to Edit Custom Code mode
            self.code_editor.setReadOnly(False)
            self.code_status_label.setVisible(True)
            self._set_code_status('idle')
            self.refresh_code_button.setVisible(False)
            self.code_event_combo.setVisible(False)  # Hide event selector - full class editing

            # Generate current code from events as starting point for editing.
            # Block signals around setPlainText so the textChanged signal
            # doesn't kick off a spurious auto-apply pass on the seed text.
            if hasattr(self, 'events_panel') and self.events_panel:
                events_data = self.events_panel.get_events_data()
                if events_data:
                    object_name = self.asset_name or 'obj_object'
                    current_code = events_to_python(object_name, events_data)
                    self.code_editor.blockSignals(True)
                    self.code_editor.setPlainText(current_code)
                    self.code_editor.blockSignals(False)
                else:
                    # Provide template code for empty object
                    template_code = f"""# Python code for {self.asset_name or 'obj_object'}
# Your edits are applied to the events panel automatically as you type.

class {self.asset_name or 'obj_object'}(GameObject):
    \"\"\"Game object with event handlers\"\"\"

    def on_create(self):
        \"\"\"Called when instance is created\"\"\"
        pass

    def on_step(self):
        \"\"\"Called every frame\"\"\"
        pass

    def on_draw(self):
        \"\"\"Called to draw the instance\"\"\"
        pass
"""
                    self.code_editor.blockSignals(True)
                    self.code_editor.setPlainText(template_code)
                    self.code_editor.blockSignals(False)

            self.update_status(self.tr("Edit mode: changes apply automatically as you type"))

        else:
            # Switch to View Generated Code mode
            self.code_editor.setReadOnly(True)
            self.code_status_label.setVisible(False)
            self._code_auto_apply_timer.stop()
            self.refresh_code_button.setVisible(True)
            self.code_event_combo.setVisible(False)

            # Show generated code
            self._update_code_view()
            self.update_status(self.tr("View mode: Switch to 'Edit Custom Code' to modify and apply code"))

    def on_code_event_changed(self, event_name):
        """Handle event selection change in code editor"""
        # Save current code before switching
        if hasattr(self, 'current_code_event') and self.current_code_event:
            self.custom_code_by_event[self.current_code_event] = self.code_editor.toPlainText()

        # Load code for new event
        self.current_code_event = event_name
        custom_code = self.custom_code_by_event.get(event_name, "")

        if not custom_code:
            # Provide template
            custom_code = """# Custom Python code for {event_name} event
# Write your code here:
"""

        self.code_editor.setPlainText(custom_code)

    def on_code_editor_changed(self):
        """Handle code editor text changes - schedule a debounced auto-apply"""
        if not (hasattr(self, 'code_mode_combo') and self.code_mode_combo.currentIndex() == 1):
            return
        # Skip if this textChanged was triggered by us syncing events → code.
        if self.sync_coordinator.is_syncing():
            return
        self._set_code_status('typing')
        self._code_auto_apply_timer.start()

    _CODE_STATUS_STYLES = {
        'idle':   ('● Ready',         '#888'),
        'typing': ('● Typing...',     '#888'),
        'saved':  ('● Saved',         '#28a745'),
        'error':  ('● Parse error',   '#d97706'),
        'empty':  ('● No events',     '#888'),
        'busy':   ('● Sync busy',     '#888'),
    }

    def _set_code_status(self, state: str, tooltip: str = ''):
        """Update the code-editor auto-apply status pill."""
        if not hasattr(self, 'code_status_label'):
            return
        text, color = self._CODE_STATUS_STYLES.get(state, ('', '#888'))
        self.code_status_label.setText(text)
        self.code_status_label.setStyleSheet(f"color: {color}; font-weight: bold;")
        self.code_status_label.setToolTip(tooltip)

    def _auto_apply_code(self):
        """Parse the code editor and replace events when parsing fully succeeds."""
        if not (hasattr(self, 'code_mode_combo') and self.code_mode_combo.currentIndex() == 1):
            return

        custom_code = self.code_editor.toPlainText()
        if not custom_code.strip():
            self._set_code_status('empty')
            return

        parser = PythonToActionsParser()
        try:
            result = parser.parse_full_class(custom_code)
        except Exception as e:
            logger.error(f"Exception during code parsing: {e}", exc_info=True)
            self._set_code_status('error', str(e))
            return

        if result.errors:
            self._set_code_status('error', "\n".join(result.errors[:5]))
            return

        if not result.events:
            self._set_code_status('empty', self.tr("No event methods found in the code"))
            return

        if self.sync_coordinator.is_syncing():
            # Another sync is in flight; keep the status pill visible and
            # let the next textChanged fire another debounce.
            self._set_code_status('busy')
            self._code_auto_apply_timer.start()
            return

        with SyncContext(self.sync_coordinator, SyncSource.CODE) as can_sync:
            if not can_sync:
                self._set_code_status('busy')
                self._code_auto_apply_timer.start()
                return
            if not (hasattr(self, 'events_panel') and self.events_panel):
                return

            # Replace, don't merge: parse_full_class returns the user's
            # complete intent. If a method was deleted in the editor, the
            # corresponding event should disappear too.
            self.events_panel.load_events_data(result.events)
            self._sync_events_to_blockly()
            self.mark_modified()
            self._set_code_status('saved', self.tr("{0} events").format(len(result.events)))

    def _generate_action_code(self, action, indent=8) -> str:
        """Generate code for a single action"""
        spaces = " " * indent

        if not isinstance(action, dict):
            return f"{spaces}# {action}\n"

        action_type = action.get('action', 'unknown')
        params = action.get('parameters', {})

        # Generate code based on action type
        if action_type == 'set_hspeed':
            value = params.get('value', 0)
            return f"{spaces}self.hspeed = {value}\n"

        elif action_type == 'set_vspeed':
            value = params.get('value', 0)
            return f"{spaces}self.vspeed = {value}\n"

        elif action_type == 'stop_movement':
            return f"{spaces}self.hspeed = 0\n{spaces}self.vspeed = 0\n"

        elif action_type == 'snap_to_grid':
            grid_size = params.get('grid_size', 32)
            return (f"{spaces}self.x = round(self.x / {grid_size}) * {grid_size}\n"
                   f"{spaces}self.y = round(self.y / {grid_size}) * {grid_size}\n")

        elif action_type == 'destroy_instance':
            target = params.get('target', 'sel')
            if target == 'other':
                return f"{spaces}other.destroy()\n"
            else:
                return f"{spaces}self.destroy()\n"

        elif action_type == 'if_on_grid':
            grid_size = params.get('grid_size', 32)
            code = f"{spaces}if (self.x % {grid_size} == 0) and (self.y % {grid_size} == 0):\n"
            if 'then_actions' in params:
                for sub_action in params['then_actions']:
                    code += self._generate_action_code(sub_action, indent + 4)
            return code

        elif action_type == 'stop_if_no_keys':
            return (f"{spaces}# Check if any arrow keys are pressed\n"
                   f"{spaces}if not any(game.keys.get(k) for k in ['left', 'right', 'up', 'down']):\n"
                   f"{spaces}    self.hspeed = 0\n"
                   f"{spaces}    self.vspeed = 0\n")

        elif action_type == 'show_message':
            message = params.get('message', '')
            return f"{spaces}print('{message}')\n"

        elif action_type == 'next_room':
            return f"{spaces}game.next_room()\n"

        elif action_type == 'restart_room':
            return f"{spaces}game.restart_room()\n"

        elif action_type == 'execute_code':
            # Custom code action - include the code directly
            code = params.get('code', '# No code')
            # Indent each line of custom code
            indented_code = '\n'.join(spaces + line for line in code.split('\n'))
            return f"{spaces}# Custom code:\n{indented_code}\n"

        else:
            # Generic action
            return f"{spaces}# Action: {action_type}({params})\n"

    # Override base methods
    def on_project_assets_loaded(self, assets: Dict[str, Any]):
        """Called when project assets are loaded"""
        self.available_sprites = assets.get('sprites', {})
        sprite_count = len(self.available_sprites)
        # ✅ TRANSLATABLE: Status message
        self.update_status(self.tr("Assets loaded: {0} sprites").format(sprite_count))

        # Pass sprites and objects to properties panel
        if hasattr(self, 'properties_panel'):
            logger.debug(f"Setting {sprite_count} sprites in properties panel")
            self.properties_panel.set_available_sprites(self.available_sprites)
            objects = assets.get('objects', {})
            self.properties_panel.set_available_objects(
                objects, self.asset_name or '')

    def debug_events_state(self):
        """Debug method to check events state"""
        logger.debug("=== EVENTS DEBUG INFO ===")
        logger.debug(f"Asset name: {self.asset_name}")
        logger.debug(f"Has events_panel: {hasattr(self, 'events_panel')}")

        if hasattr(self, 'events_panel') and self.events_panel:
            events_data = self.events_panel.get_events_data()
            logger.debug(f"Number of events: {len(events_data)}")
            for event_name, event_info in events_data.items():
                if isinstance(event_info, dict):
                    logger.debug(f"  - {event_name}: {len(event_info.get('actions', []))} actions")

        if hasattr(self, 'current_object_properties'):
            stored_events = self.current_object_properties.get('events', {})
            logger.debug(f"Stored events in properties: {len(stored_events)}")

        logger.debug("======================")

