#!/usr/bin/env python3
"""
Preferences Dialog for PyGameMaker IDE
Comprehensive settings dialog with multiple tabs
"""

from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QSpinBox, QGroupBox, QFormLayout,
                               QComboBox, QDialogButtonBox, QTabWidget, QWidget,
                               QCheckBox, QDoubleSpinBox, QLineEdit, QFileDialog,
                               QMessageBox, QScrollArea, QFrame)
from PySide6.QtGui import QFont
from utils.config import Config


class PreferencesDialog(QDialog):
    """Comprehensive preferences dialog with multiple setting categories"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Preferences"))
        self.setMinimumWidth(600)

        self.setup_ui()
        self._limit_height()
        self.load_current_settings()
        self.connect_signals()

    def setup_ui(self):
        """Setup the user interface"""
        main_layout = QVBoxLayout(self)

        # Create tab widget
        self.tabs = QTabWidget()

        # Create tabs
        self.create_general_tab()
        self.create_appearance_tab()
        self.create_editor_tab()
        self.create_project_tab()
        self.create_advanced_tab()
        self.create_extensions_tab()

        self._make_tabs_scrollable()
        main_layout.addWidget(self.tabs)

        # Info label
        info_label = QLabel(self.tr("Note: Some settings require restarting the IDE to take effect."))
        info_label.setStyleSheet("color: #666; font-style: italic; padding: 5px;")
        main_layout.addWidget(info_label)

        # Dialog buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Apply
        )
        main_layout.addWidget(self.button_box)

    def _make_tabs_scrollable(self):
        """Wrap each tab page in a scroll area so a long page scrolls instead
        of forcing the whole dialog taller than the IDE window."""
        for index in range(self.tabs.count()):
            page = self.tabs.widget(index)
            title = self.tabs.tabText(index)
            self.tabs.removeTab(index)
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setWidget(page)
            self.tabs.insertTab(index, scroll, title)

    def _limit_height(self):
        """Never taller than 75% of the IDE window (or of the screen when
        there is no parent window)."""
        parent = self.parent()
        if parent is not None and parent.window() is not None:
            reference = parent.window().height()
        else:
            screen = self.screen()
            reference = screen.availableGeometry().height() if screen else 800
        cap = max(300, int(reference * 0.75))
        self.setMaximumHeight(cap)
        self.setMinimumHeight(min(500, cap))
        self.resize(self.width(), min(self.sizeHint().height(), cap))

    def create_general_tab(self):
        """Create the General settings tab with IDE edition selector"""
        general_tab = QWidget()
        general_layout = QVBoxLayout(general_tab)

        # IDE Edition Group
        edition_group = QGroupBox(self.tr("IDE Edition"))
        edition_form = QFormLayout(edition_group)

        self.edition_combo = QComboBox()
        from config.editions import EDITIONS, EDITION_KEYS
        for key in EDITION_KEYS:
            self.edition_combo.addItem(EDITIONS[key]["name"], key)
        edition_form.addRow(self.tr("Edition:"), self.edition_combo)

        self.edition_description = QLabel()
        self.edition_description.setWordWrap(True)
        self.edition_description.setStyleSheet(
            "color: #666; font-style: italic; padding: 5px;"
        )
        edition_form.addRow("", self.edition_description)

        edition_info = QLabel(self.tr(
            "The edition controls which tutorials are shown and the default\n"
            "block preset for new projects. Existing projects are not affected."
        ))
        edition_info.setStyleSheet("color: #888; padding: 5px;")
        edition_form.addRow("", edition_info)

        general_layout.addWidget(edition_group)
        general_layout.addStretch()

        self.tabs.addTab(general_tab, self.tr("General"))

    def create_appearance_tab(self):
        """Create the Appearance settings tab"""
        appearance_tab = QWidget()
        appearance_layout = QVBoxLayout(appearance_tab)

        # Font Settings Group
        font_group = QGroupBox(self.tr("Font Settings"))
        font_form = QFormLayout(font_group)

        # Font size
        self.size_spin = QSpinBox()
        self.size_spin.setRange(8, 24)
        self.size_spin.setSuffix(" pt")
        font_form.addRow(self.tr("Font Size:"), self.size_spin)

        # Font family
        self.family_combo = QComboBox()
        self.family_combo.addItems([
            self.tr("System Default"),
            "Segoe UI", "Arial", "Ubuntu", "Helvetica", "SF Pro Text", "Roboto"
        ])
        font_form.addRow(self.tr("Font Family:"), self.family_combo)

        # Preview
        self.preview_label = QLabel(self.tr("Preview: The quick brown fox jumps over the lazy dog"))
        self.preview_label.setStyleSheet("padding: 10px; border: 1px solid #ccc; background: white;")
        font_form.addRow(self.tr("Preview:"), self.preview_label)

        appearance_layout.addWidget(font_group)

        # Theme Settings Group
        theme_group = QGroupBox(self.tr("Theme Settings"))
        theme_form = QFormLayout(theme_group)

        # Theme selection
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Default", "Dark", "Light", "Junior"])
        theme_form.addRow(self.tr("Theme:"), self.theme_combo)

        # Layout (docs/DESKTOP_WEB_STYLE_PLAN.md D1): the desktop as always,
        # or laid out like the web editor. Read at startup (D3).
        self.layout_combo = QComboBox()
        self.layout_combo.addItem(self.tr("Classic"), "classic")
        self.layout_combo.addItem(self.tr("Web style"), "web")
        self.layout_combo.setToolTip(self.tr(
            "Web style looks and works like the web editor. "
            "Takes effect after restarting the IDE."))
        theme_form.addRow(self.tr("Layout:"), self.layout_combo)

        # UI Scale
        self.scale_spin = QDoubleSpinBox()
        self.scale_spin.setRange(0.5, 2.0)
        self.scale_spin.setSingleStep(0.1)
        self.scale_spin.setSuffix("x")
        self.scale_spin.setToolTip(self.tr(
            "Scales the application's base text size. Takes effect after "
            "restarting the IDE."))
        theme_form.addRow(self.tr("UI Scale:"), self.scale_spin)

        # Show tooltips
        self.tooltips_check = QCheckBox(self.tr("Show tooltips"))
        theme_form.addRow("", self.tooltips_check)

        # Show the main toolbar (the row of icons under the menus)
        self.toolbar_check = QCheckBox(self.tr("Show toolbar"))
        theme_form.addRow("", self.toolbar_check)

        appearance_layout.addWidget(theme_group)
        appearance_layout.addStretch()

        self.tabs.addTab(appearance_tab, self.tr("Appearance"))

    def create_editor_tab(self):
        """Create the Editor settings tab"""
        editor_tab = QWidget()
        editor_layout = QVBoxLayout(editor_tab)

        # Auto-Save Settings
        autosave_group = QGroupBox(self.tr("Auto-Save Settings"))
        autosave_form = QFormLayout(autosave_group)

        self.autosave_enabled = QCheckBox(self.tr("Enable auto-save"))
        autosave_form.addRow("", self.autosave_enabled)

        self.autosave_interval = QSpinBox()
        self.autosave_interval.setRange(1, 30)
        self.autosave_interval.setSuffix(self.tr(" minutes"))
        autosave_form.addRow(self.tr("Auto-save interval:"), self.autosave_interval)

        editor_layout.addWidget(autosave_group)

        # Grid Settings
        grid_group = QGroupBox(self.tr("Grid & Snapping"))
        grid_form = QFormLayout(grid_group)

        self.show_grid = QCheckBox(self.tr("Show grid in editors"))
        grid_form.addRow("", self.show_grid)

        self.grid_size = QSpinBox()
        self.grid_size.setRange(8, 128)
        self.grid_size.setSuffix(" px")
        grid_form.addRow(self.tr("Grid size:"), self.grid_size)

        self.snap_to_grid = QCheckBox(self.tr("Snap to grid"))
        grid_form.addRow("", self.snap_to_grid)

        self.show_collision = QCheckBox(self.tr("Show collision boxes"))
        grid_form.addRow("", self.show_collision)

        editor_layout.addWidget(grid_group)
        editor_layout.addStretch()

        self.tabs.addTab(editor_tab, self.tr("Editor"))

    def create_project_tab(self):
        """Create the Project settings tab"""
        project_tab = QWidget()
        project_layout = QVBoxLayout(project_tab)

        # Project Paths
        paths_group = QGroupBox(self.tr("Project Paths"))
        paths_form = QFormLayout(paths_group)

        projects_dir_layout = QHBoxLayout()
        self.projects_dir_edit = QLineEdit()
        self.projects_dir_edit.setMinimumWidth(200)
        self.projects_dir_btn = QPushButton(self.tr("Browse..."))
        # Never narrower than its label (at the junior 13 pt font a 300 px field left it cut off).
        self.projects_dir_btn.setMinimumWidth(self.projects_dir_btn.sizeHint().width())
        projects_dir_layout.addWidget(self.projects_dir_edit)
        projects_dir_layout.addWidget(self.projects_dir_btn)

        paths_form.addRow(self.tr("Default projects folder:"), projects_dir_layout)

        project_layout.addWidget(paths_group)

        # Project Settings
        project_settings_group = QGroupBox(self.tr("Project Settings"))
        project_settings_form = QFormLayout(project_settings_group)

        self.recent_limit = QSpinBox()
        self.recent_limit.setRange(5, 50)
        project_settings_form.addRow(self.tr("Recent projects limit:"), self.recent_limit)

        self.create_backup = QCheckBox(self.tr("Create backup on save"))
        project_settings_form.addRow("", self.create_backup)

        project_layout.addWidget(project_settings_group)
        project_layout.addStretch()

        self.tabs.addTab(project_tab, self.tr("Project"))

    def create_advanced_tab(self):
        """Create the Advanced settings tab"""
        advanced_tab = QWidget()
        advanced_layout = QVBoxLayout(advanced_tab)

        # Debug Settings
        debug_group = QGroupBox(self.tr("Debug Settings"))
        debug_form = QFormLayout(debug_group)

        self.debug_mode = QCheckBox(self.tr("Enable debug mode"))
        debug_form.addRow("", self.debug_mode)

        self.console_output = QCheckBox(self.tr("Show console output"))
        debug_form.addRow("", self.console_output)

        advanced_layout.addWidget(debug_group)

        # Performance Settings
        perf_group = QGroupBox(self.tr("Performance"))
        perf_form = QFormLayout(perf_group)

        self.max_undo = QSpinBox()
        self.max_undo.setRange(10, 200)
        perf_form.addRow(self.tr("Maximum undo steps:"), self.max_undo)

        advanced_layout.addWidget(perf_group)

        # Multiple IDE instances (core/single_instance.py)
        instances_group = QGroupBox(self.tr("Multiple IDE windows"))
        instances_form = QFormLayout(instances_group)

        self.allow_multiple_instances = QCheckBox(
            self.tr("Allow several IDE instances at the same time"))
        self.allow_multiple_instances.setToolTip(self.tr(
            "By default only one PyGameMaker IDE runs at a time, because two "
            "instances saving into the same project folder corrupt it. "
            "Enable this only if you open different projects in each "
            "instance. Takes effect the next time the IDE starts."))
        instances_form.addRow("", self.allow_multiple_instances)

        advanced_layout.addWidget(instances_group)

        # Update notice (docs/AUTO_UPDATE_PLAN.md D4): one of three switches;
        # the others are PYGM_NO_UPDATE_CHECK=1 and a pygamemaker-no-updates
        # file next to the executable.
        updates_group = QGroupBox(self.tr("Updates"))
        updates_form = QFormLayout(updates_group)
        self.check_updates_at_startup = QCheckBox(self.tr("Check for updates at startup"))
        self.check_updates_at_startup.setToolTip(self.tr(
            "Once a day, ask GitHub whether a newer PyGameMaker exists and show "
            "a notice if so. Nothing is installed without your click, and only "
            "the PyGameMaker version is sent. Help > Check for Updates works "
            "even when this is off."))
        updates_form.addRow("", self.check_updates_at_startup)
        advanced_layout.addWidget(updates_group)
        advanced_layout.addStretch()

        self.tabs.addTab(advanced_tab, self.tr("Advanced"))

    def create_extensions_tab(self):
        """Create the Extensions settings tab: enable/disable installed
        folder extensions (events/plugin_loader.py). Checkbox states are
        buffered — real values are filled in by load_current_settings()
        and only written back by apply_settings(), matching every other
        tab (Cancel must not persist a toggle)."""
        extensions_tab = QWidget()
        extensions_layout = QVBoxLayout(extensions_tab)

        info_label = QLabel(self.tr(
            "Disabling an extension here takes effect in the IDE after "
            "restarting — extensions register their actions at startup. "
            "Exports already respect this setting immediately, without "
            "needing a restart."))
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #666; font-style: italic; padding: 5px;")
        extensions_layout.addWidget(info_label)

        from events.plugin_loader import list_available_extensions
        extensions = list_available_extensions()

        # {folder_name: QCheckBox}, walked by load_current_settings() and
        # apply_settings() — avoids re-querying list_available_extensions()
        # (whose live state could already differ from the checkboxes once
        # the user has toggled something but not yet applied it).
        self.extension_checkboxes = {}
        # {folder_name: (QCheckBox, Config key, default)} for extensions that
        # declare a manifest "ui_toggle".
        self.extension_ui_checkboxes = {}

        if not extensions:
            empty_label = QLabel(self.tr("No extensions found."))
            empty_label.setStyleSheet("color: #888; padding: 10px;")
            extensions_layout.addWidget(empty_label)
        else:
            group = QGroupBox(self.tr("Installed Extensions"))
            group_layout = QVBoxLayout(group)
            for info in extensions:
                checkbox = QCheckBox(info.get("name", info["folder"]))
                if info.get("provides_actions"):
                    checkbox.setToolTip(self.tr("Provides: {0}").format(
                        ", ".join(info["provides_actions"])))
                group_layout.addWidget(checkbox)

                caption_parts = []
                if info.get("version"):
                    caption_parts.append(self.tr("v{0}").format(info["version"]))
                if info.get("description"):
                    caption_parts.append(info["description"])
                if caption_parts:
                    caption_label = QLabel(" — ".join(caption_parts))
                    caption_label.setWordWrap(True)
                    caption_label.setStyleSheet(
                        "color: #888; padding-left: 20px; padding-bottom: 5px;")
                    group_layout.addWidget(caption_label)

                self.extension_checkboxes[info["folder"]] = checkbox

                # An extension whose UI has its own switch (e.g. Thymio's tab,
                # menus and toolbar button): an indented checkbox that only
                # makes sense while the extension itself is ticked.
                toggle = info.get("ui_toggle")
                if toggle:
                    ui_checkbox = QCheckBox(self.tr(
                        "Show this extension's tab, menus and toolbar button"))
                    ui_checkbox.setStyleSheet("margin-left: 20px;")
                    ui_checkbox.setEnabled(checkbox.isChecked())
                    checkbox.toggled.connect(ui_checkbox.setEnabled)
                    group_layout.addWidget(ui_checkbox)
                    self.extension_ui_checkboxes[info["folder"]] = (
                        ui_checkbox, toggle["config_key"], toggle["default"])
            extensions_layout.addWidget(group)

        extensions_layout.addStretch()

        self.tabs.addTab(extensions_tab, self.tr("Extensions"))

    def load_current_settings(self):
        """Load current settings from config"""
        # Edition setting
        from config.editions import DEFAULT_EDITION
        current_edition = Config.get("edition", DEFAULT_EDITION)
        index = self.edition_combo.findData(current_edition)
        if index >= 0:
            self.edition_combo.setCurrentIndex(index)
        self._update_edition_description()

        # Font settings
        font_config = Config.get_font_config()
        self.size_spin.setValue(font_config['size'])

        current_family = font_config.get('family', '')
        if current_family:
            index = self.family_combo.findText(current_family)
            if index >= 0:
                self.family_combo.setCurrentIndex(index)

        # Appearance settings
        appearance_config = Config.get_appearance_config()
        self.theme_combo.setCurrentText(appearance_config['theme'].title())
        self.scale_spin.setValue(appearance_config['ui_scale'])
        self.tooltips_check.setChecked(appearance_config['show_tooltips'])
        self.toolbar_check.setChecked(appearance_config['show_toolbar'])
        self.layout_combo.setCurrentIndex(
            max(0, self.layout_combo.findData(appearance_config['layout_style'])))

        # Editor settings
        editor_config = Config.get_editor_config()
        self.autosave_enabled.setChecked(editor_config['auto_save_enabled'])
        self.autosave_interval.setValue(editor_config['auto_save_interval'])
        self.autosave_interval.setEnabled(editor_config['auto_save_enabled'])
        self.show_grid.setChecked(editor_config['show_grid'])
        self.grid_size.setValue(editor_config['grid_size'])
        self.snap_to_grid.setChecked(editor_config['snap_to_grid'])
        self.show_collision.setChecked(editor_config['show_collision_boxes'])

        # Project settings
        project_config = Config.get_project_config()
        self.projects_dir_edit.setText(project_config['default_projects_dir'])
        self.recent_limit.setValue(project_config['recent_projects_limit'])
        self.create_backup.setChecked(project_config['create_backup_on_save'])

        # Advanced settings
        advanced_config = Config.get_advanced_config()
        self.debug_mode.setChecked(advanced_config['debug_mode'])
        self.max_undo.setValue(advanced_config['max_undo_steps'])
        self.console_output.setChecked(advanced_config['console_output'])
        self.allow_multiple_instances.setChecked(
            advanced_config['allow_multiple_instances'])
        self.check_updates_at_startup.setChecked(
            Config.get("update_check_enabled", True) is not False)

        # Extensions settings
        from events.plugin_loader import list_available_extensions
        for info in list_available_extensions():
            checkbox = self.extension_checkboxes.get(info["folder"])
            if checkbox:
                checkbox.setChecked(info["enabled"])
            if info["folder"] in self.extension_ui_checkboxes:
                ui_checkbox, key, default = self.extension_ui_checkboxes[info["folder"]]
                ui_checkbox.setChecked(bool(Config.get(key, default)))
                ui_checkbox.setEnabled(info["enabled"])

        # Update font preview
        self.update_font_preview()

    def _update_edition_description(self):
        """Update the edition description label based on current selection"""
        from config.editions import EDITIONS
        key = self.edition_combo.currentData()
        if key and key in EDITIONS:
            self.edition_description.setText(EDITIONS[key]["description"])

    def connect_signals(self):
        """Connect all signals"""
        # Edition description update
        self.edition_combo.currentIndexChanged.connect(self._update_edition_description)

        # Font preview updates
        self.size_spin.valueChanged.connect(self.update_font_preview)
        self.family_combo.currentIndexChanged.connect(self.update_font_preview)

        # Auto-save enable/disable
        self.autosave_enabled.toggled.connect(self.autosave_interval.setEnabled)

        # Browse button
        self.projects_dir_btn.clicked.connect(self.browse_projects_dir)

        # Dialog buttons
        self.button_box.button(QDialogButtonBox.Ok).clicked.connect(self.accept_settings)
        self.button_box.button(QDialogButtonBox.Cancel).clicked.connect(self.reject)
        self.button_box.button(QDialogButtonBox.Apply).clicked.connect(self.apply_settings)

    def update_font_preview(self):
        """Update the font preview label"""
        preview_font = QFont()
        if self.family_combo.currentIndex() > 0:
            preview_font.setFamily(self.family_combo.currentText())
        preview_font.setPointSize(self.size_spin.value())
        self.preview_label.setFont(preview_font)

    def browse_projects_dir(self):
        """Browse for default projects directory"""
        directory = QFileDialog.getExistingDirectory(
            self,
            self.tr("Select Default Projects Directory"),
            self.projects_dir_edit.text()
        )
        if directory:
            self.projects_dir_edit.setText(directory)

    def apply_settings(self):
        """Apply all settings without closing"""
        # Edition setting
        edition_key = self.edition_combo.currentData()
        if edition_key:
            old_edition = Config.get("edition", "beginner")
            Config.set("edition", edition_key)

            # If edition changed, apply the corresponding blockly preset
            if edition_key != old_edition:
                self._apply_edition_blockly_preset(edition_key)

        # Font settings
        font_family = None if self.family_combo.currentIndex() == 0 else self.family_combo.currentText()
        Config.set_font_config(family=font_family, size=self.size_spin.value())

        # Appearance settings
        Config.set_appearance_config(
            theme=self.theme_combo.currentText().lower(),
            ui_scale=self.scale_spin.value(),
            show_tooltips=self.tooltips_check.isChecked(),
            show_toolbar=self.toolbar_check.isChecked(),
            layout_style=self.layout_combo.currentData()
        )

        # Apply theme immediately
        from utils.theme_manager import ThemeManager
        ThemeManager.apply_theme(self.theme_combo.currentText().lower())

        # Editor settings
        Config.set_editor_config(
            auto_save_enabled=self.autosave_enabled.isChecked(),
            auto_save_interval=self.autosave_interval.value(),
            show_grid=self.show_grid.isChecked(),
            grid_size=self.grid_size.value(),
            snap_to_grid=self.snap_to_grid.isChecked(),
            show_collision_boxes=self.show_collision.isChecked()
        )

        # Project settings
        Config.set_project_config(
            default_projects_dir=self.projects_dir_edit.text(),
            recent_projects_limit=self.recent_limit.value(),
            create_backup_on_save=self.create_backup.isChecked()
        )

        # Advanced settings
        Config.set_advanced_config(
            debug_mode=self.debug_mode.isChecked(),
            max_undo_steps=self.max_undo.value(),
            console_output=self.console_output.isChecked(),
            allow_multiple_instances=self.allow_multiple_instances.isChecked()
        )
        Config.set("update_check_enabled", self.check_updates_at_startup.isChecked())
        Config.save()

        # Extensions settings
        self._apply_extension_settings()

        QMessageBox.information(
            self,
            self.tr("Settings Saved"),
            self.tr("Settings have been saved successfully.\n\n"
                   "Some changes may require restarting the IDE to take effect.")
        )

    def _apply_edition_blockly_preset(self, edition_key):
        """Apply the blockly preset for the given edition to the current project and open editors"""
        from config.editions import EDITIONS
        from config.blockly_config import PRESETS, BlocklyConfig, save_config

        edition = EDITIONS.get(edition_key)
        if not edition:
            return

        preset_name = edition["default_blockly_preset"]
        if preset_name not in PRESETS:
            return

        config = BlocklyConfig.from_dict(PRESETS[preset_name].to_dict())
        save_config(config)

        # Update current project settings and refresh open editors
        ide_window = self.parent()
        if ide_window and hasattr(ide_window, 'current_project_data'):
            if ide_window.current_project_data:
                if 'settings' not in ide_window.current_project_data:
                    ide_window.current_project_data['settings'] = {}
                ide_window.current_project_data['settings']['blockly_preset'] = preset_name
                if hasattr(ide_window, 'save_project'):
                    ide_window.save_project()

        if ide_window and hasattr(ide_window, 'refresh_event_panels_config'):
            ide_window.refresh_event_panels_config()

    def _apply_extension_settings(self):
        """Persist every extension checkbox's current state. Split out of
        apply_settings() (rather than inlined like the other tabs' writes)
        so it — and, just as importantly, the fact that Cancel never calls
        it — can be tested without needing to safely invoke the rest of
        apply_settings()'s many other real Config/theme/blockly-preset
        writes."""
        from events.plugin_loader import set_extension_enabled
        for folder, checkbox in self.extension_checkboxes.items():
            set_extension_enabled(folder, checkbox.isChecked())
        for ui_checkbox, key, _default in self.extension_ui_checkboxes.values():
            Config.set(key, ui_checkbox.isChecked())

    def accept_settings(self):
        """Save settings and close"""
        self.apply_settings()
        self.accept()
