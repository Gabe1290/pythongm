#!/usr/bin/env python3
"""
Project dialogs for PyGameMaker IDE: New Project and Project Settings.

ExportProjectDialog and BuildProjectDialog were retired 2026-07-12: the
IDE had TWO overlapping export UIs (File > Export Project vs Build >
Export Game). Everything now routes through the registry-driven dialog
in core/ide_window.export_game (export/registry.py); the old dialog's
distinct targets live on as registry entries (kivy_project, source_zip)
and its host-OS desktop routing moved to
export.registry.desktop_exporter_for_host.
"""

from pathlib import Path
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                               QLineEdit, QPushButton, QTextEdit, QFileDialog,
                               QDialogButtonBox, QGroupBox, QCheckBox,
                               QComboBox, QSpinBox, QMessageBox, QLabel)

from PySide6.QtCore import Qt

from utils import documents_dir


class NewProjectDialog(QDialog):
    """FIXED New Project Dialog"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.project_data = {}
        self.parent_ide = parent

        self.setWindowTitle(self.tr("New Project"))
        self.setModal(True)
        self.resize(500, 400)

        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        details_group = QGroupBox(self.tr("Project Details"))
        details_layout = QFormLayout(details_group)

        self.project_name_edit = QLineEdit()
        self.project_name_edit.setPlaceholderText(self.tr("Enter project name..."))
        details_layout.addRow(self.tr("Project Name:"), self.project_name_edit)

        path_layout = QHBoxLayout()
        self.project_path_edit = QLineEdit()
        self.project_path_edit.setPlaceholderText(self.tr("Choose project location..."))

        self.browse_button = QPushButton(self.tr("Browse..."))
        self.browse_button.clicked.connect(self.browse_project_path)

        path_layout.addWidget(self.project_path_edit)
        path_layout.addWidget(self.browse_button)
        details_layout.addRow(self.tr("Location:"), path_layout)

        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        self.description_edit.setPlaceholderText(self.tr("Optional project description..."))
        details_layout.addRow(self.tr("Description:"), self.description_edit)

        # Template selection: display name -> template id passed to ProjectManager
        self.template_combo = QComboBox()
        self._template_options = [
            (self.tr("Empty Project"), "empty"),
            (self.tr("With Game Over Screen"), "gameover"),
        ]
        for label, _id in self._template_options:
            self.template_combo.addItem(label)
        details_layout.addRow(self.tr("Template:"), self.template_combo)

        layout.addWidget(details_group)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept_project)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def load_settings(self):
        try:
            if isinstance(self.project_data, dict):
                name = self.project_data.get("name", "")
                path = self.project_data.get("path", "")
            else:
                name = ""
                path = ""

            self.project_name_edit.setText(name)
            self.project_path_edit.setText(path)

            if not path:
                default_path = str(documents_dir() / "PyGameMaker Projects")
                self.project_path_edit.setText(default_path)

            print("✅ New project dialog settings loaded")
        except Exception as e:
            print(f"⚠️  New project dialog error: {e}")
            self.project_name_edit.setText("")
            default_path = str(documents_dir() / "PyGameMaker Projects")
            self.project_path_edit.setText(default_path)

    def browse_project_path(self):
        current_path = self.project_path_edit.text()
        if not current_path:
            current_path = str(documents_dir())

        folder = QFileDialog.getExistingDirectory(self, self.tr("Choose Project Location"), current_path)
        if folder:
            self.project_path_edit.setText(folder)

    def accept_project(self):
        project_name = self.project_name_edit.text().strip()
        project_path = self.project_path_edit.text().strip()

        if not project_name:
            QMessageBox.warning(self, self.tr("Invalid Input"), self.tr("Please enter a project name."))
            return

        if not project_path:
            QMessageBox.warning(self, self.tr("Invalid Input"), self.tr("Please choose a project location."))
            return

        template_id = self._template_options[self.template_combo.currentIndex()][1]

        self.project_data = {
            "name": project_name,
            "path": project_path,
            "location": project_path,
            "template": template_id,
            "description": self.description_edit.toPlainText(),
            "create_folder": True,
            "target_platform": "Desktop"
        }

        self.accept()

    def get_project_info(self):
        return self.project_data


class SaveProjectAsDialog(QDialog):
    """Save Project As: a new project name and the folder to put it in.

    The project is saved in a new folder named after the project, inside the
    chosen location (``plan_save_as``); the dialog shows that folder as the
    student types. It replaced a bare folder picker that had no name field,
    so "saving under a new name" meant knowing to create and pick a folder
    first (2026-12-08).

    Everything is checked here, before the dialog closes, so a clash only
    means changing the name: an existing project is replaced only after
    confirming, a non-project folder of that name is never written into.
    """

    def __init__(self, parent=None, project_name="", location="",
                 current_path=None):
        super().__init__(parent)
        self._current_path = Path(current_path) if current_path else None
        self._target = None
        self._status = None

        self.setWindowTitle(self.tr("Save Project As"))
        self.setModal(True)
        self.setMinimumWidth(520)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_edit = QLineEdit(project_name)
        form.addRow(self.tr("Project Name:"), self.name_edit)

        path_row = QHBoxLayout()
        self.location_edit = QLineEdit(str(location))
        self.browse_button = QPushButton(self.tr("Browse..."))
        self.browse_button.clicked.connect(self.browse_location)
        path_row.addWidget(self.location_edit)
        path_row.addWidget(self.browse_button)
        form.addRow(self.tr("Location:"), path_row)
        layout.addLayout(form)

        self.target_label = QLabel()
        self.target_label.setWordWrap(True)
        self.target_label.setTextInteractionFlags(
            self.target_label.textInteractionFlags()
            | Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.target_label)

        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel)
        self.button_box.accepted.connect(self.accept_save)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

        self.name_edit.textChanged.connect(self._update_target_label)
        self.location_edit.textChanged.connect(self._update_target_label)
        self._update_target_label()
        self.name_edit.selectAll()
        self.name_edit.setFocus()

    def _name(self):
        return self.name_edit.text().strip()

    def _location(self):
        return self.location_edit.text().strip()

    def _update_target_label(self):
        from core.project_manager import _project_folder_name
        name, location = self._name(), self._location()
        if name and location:
            folder = Path(location) / _project_folder_name(name)
            self.target_label.setText(
                self.tr("The project will be saved in:\n{0}").format(folder))
        else:
            self.target_label.setText("")
        self.button_box.button(QDialogButtonBox.StandardButton.Save).setEnabled(
            bool(name and location))

    def browse_location(self):
        start = self._location() or str(documents_dir())
        folder = QFileDialog.getExistingDirectory(
            self, self.tr("Choose Project Location"), start)
        if folder:
            self.location_edit.setText(folder)

    def accept_save(self):
        from core.project_manager import (
            plan_save_as, SAVE_AS_INSIDE, SAVE_AS_OCCUPIED, SAVE_AS_REPLACE)

        name, location = self._name(), self._location()
        if not name:
            QMessageBox.warning(self, self.tr("Invalid Input"),
                                self.tr("Please enter a project name."))
            return
        if not location:
            QMessageBox.warning(self, self.tr("Invalid Input"),
                                self.tr("Please choose a project location."))
            return

        target, status = plan_save_as(Path(location), name, self._current_path)
        if status == SAVE_AS_INSIDE:
            QMessageBox.warning(
                self, self.tr("Invalid Location"),
                self.tr("A project cannot be saved inside its own folder.\n\n"
                        "Choose another location."))
            return
        if status == SAVE_AS_OCCUPIED:
            QMessageBox.warning(
                self, self.tr("Folder Already Exists"),
                self.tr("This folder already exists and is not a project:\n{0}\n\n"
                        "Choose another name.").format(target))
            self.name_edit.setFocus()
            self.name_edit.selectAll()
            return
        if status == SAVE_AS_REPLACE:
            reply = QMessageBox.question(
                self, self.tr("Replace Project?"),
                self.tr("A project already exists in:\n{0}\n\n"
                        "Replace it with this project?").format(target),
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply != QMessageBox.Yes:
                return

        self._target, self._status = target, status
        self.accept()

    def project_name(self):
        """The name the project is saved under."""
        return self._name()

    def target(self):
        """``(folder, status)`` decided when Save was pressed."""
        return self._target, self._status


class ProjectSettingsDialog(QDialog):
    """Project Settings Dialog"""

    def __init__(self, parent=None, project_data=None):
        super().__init__(parent)

        if isinstance(project_data, dict):
            self.project_data = project_data.copy()
        else:
            self.project_data = {}

        self.parent_ide = parent

        self.setWindowTitle(self.tr("Project Settings"))
        self.setModal(True)
        self.resize(500, 400)

        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        info_group = QGroupBox(self.tr("Project Information"))
        info_layout = QFormLayout(info_group)

        self.project_name_edit = QLineEdit()
        info_layout.addRow(self.tr("Project Name:"), self.project_name_edit)

        self.project_path_edit = QLineEdit()
        self.project_path_edit.setReadOnly(True)
        info_layout.addRow(self.tr("Project Path:"), self.project_path_edit)

        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        info_layout.addRow(self.tr("Description:"), self.description_edit)

        layout.addWidget(info_group)

        settings_group = QGroupBox(self.tr("Settings"))
        settings_layout = QFormLayout(settings_group)

        self.auto_save_check = QCheckBox()
        settings_layout.addRow(self.tr("Auto-save:"), self.auto_save_check)

        self.target_platform = QComboBox()
        self.target_platform.addItems([self.tr("Desktop"), self.tr("Web"), self.tr("Mobile")])
        settings_layout.addRow(self.tr("Target Platform:"), self.target_platform)

        layout.addWidget(settings_group)

        # Game Settings group
        game_group = QGroupBox(self.tr("Game Settings"))
        game_layout = QFormLayout(game_group)

        self.starting_lives_spin = QSpinBox()
        self.starting_lives_spin.setRange(0, 99)
        self.starting_lives_spin.setValue(3)
        game_layout.addRow(self.tr("Starting Lives:"), self.starting_lives_spin)

        self.show_lives_check = QCheckBox()
        game_layout.addRow(self.tr("Show Lives in Caption:"), self.show_lives_check)

        self.starting_score_spin = QSpinBox()
        self.starting_score_spin.setRange(0, 999999)
        self.starting_score_spin.setValue(0)
        game_layout.addRow(self.tr("Starting Score:"), self.starting_score_spin)

        self.show_score_check = QCheckBox()
        game_layout.addRow(self.tr("Show Score in Caption:"), self.show_score_check)

        self.starting_health_spin = QSpinBox()
        self.starting_health_spin.setRange(0, 1000)
        self.starting_health_spin.setValue(100)
        game_layout.addRow(self.tr("Starting Health:"), self.starting_health_spin)

        self.show_health_check = QCheckBox()
        game_layout.addRow(self.tr("Show Health in Caption:"), self.show_health_check)

        layout.addWidget(game_group)

        # Extensions group (docs/BLOCKLY_TOOLBOX_GATING_PLAN.md, Unit 5):
        # per-project activation, one checkbox per globally-enabled
        # extension. Built empty here; load_settings() populates it, since
        # the checkbox set itself is data-driven (list_available_extensions())
        # rather than static like the fields above.
        self.extensions_group = QGroupBox(self.tr("Extensions"))
        self.extensions_layout = QVBoxLayout(self.extensions_group)
        self.extension_checks = {}  # folder name -> QCheckBox
        layout.addWidget(self.extensions_group)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept_settings)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def load_settings(self):
        try:
            if isinstance(self.project_data, dict):
                self.project_name_edit.setText(self.project_data.get("name", ""))
                self.project_path_edit.setText(self.project_data.get("path", ""))
                self.description_edit.setPlainText(self.project_data.get("description", ""))
                self.auto_save_check.setChecked(self.project_data.get("auto_save", True))

                platform = self.project_data.get("target_platform", "Desktop")
                index = self.target_platform.findText(platform)
                if index >= 0:
                    self.target_platform.setCurrentIndex(index)

                # Load game settings from nested 'settings' dict
                settings = self.project_data.get("settings", {})
                self.starting_lives_spin.setValue(settings.get("starting_lives", 3))
                self.show_lives_check.setChecked(settings.get("show_lives_in_caption", False))
                self.starting_score_spin.setValue(settings.get("starting_score", 0))
                self.show_score_check.setChecked(settings.get("show_score_in_caption", False))
                self.starting_health_spin.setValue(int(settings.get("starting_health", 100)))
                self.show_health_check.setChecked(settings.get("show_health_in_caption", False))

                self._populate_extensions(settings)
            else:
                self.project_name_edit.setText("Untitled Project")
                self.auto_save_check.setChecked(True)

            print("✅ Project settings loaded")
        except Exception as e:
            print(f"⚠️  Project settings error: {e}")
            self.project_name_edit.setText("Untitled Project")
            self.auto_save_check.setChecked(True)

    def _populate_extensions(self, settings):
        """Build one checkbox per globally-enabled extension that is
        actually governed by per-project activation -- an extension whose
        actions never appear in ACTION_TYPES (Thymio; it uses the older
        GM80-dialog ActionDefinition schema, not PLUGIN_ACTIONS, confirmed
        THYMIO_EXTENSION_PLAN.md Stage G3) has its own separate gate
        ("project has playgrounds") and is deliberately left out of this
        list -- a checkbox here would do nothing (docs/
        BLOCKLY_TOOLBOX_GATING_PLAN.md, Unit 5, decision 4).

        An extension the project already uses (its actions appear
        somewhere in the project's events) is shown checked and disabled,
        with a note naming how many actions depend on it -- turning it off
        would hide blocks the project still needs; see
        config.toolbox_visibility.active_extensions, which this mirrors.
        """
        from events.plugin_loader import list_available_extensions, collect_project_action_names
        from events.action_types import ACTION_TYPES

        used_actions = collect_project_action_names(self.project_data)
        manually_active = set(settings.get("active_extensions") or [])

        for info in list_available_extensions():
            if not info.get("enabled", True):
                continue
            provided = set(info.get("provides_actions") or [])
            if not (provided & set(ACTION_TYPES)):
                continue  # not governed by this mechanism (e.g. Thymio)

            used_count = len(provided & used_actions)
            row = QHBoxLayout()
            check = QCheckBox(info.get("name", info["folder"]))
            if used_count > 0:
                check.setChecked(True)
                check.setEnabled(False)
                note = QLabel(self.tr("used by {0} action(s)").format(used_count))
                note.setStyleSheet("color: gray; font-style: italic;")
                row.addWidget(check)
                row.addWidget(note)
            else:
                check.setChecked(info["folder"] in manually_active)
                row.addWidget(check)
            row.addStretch()
            self.extensions_layout.addLayout(row)
            self.extension_checks[info["folder"]] = check

        if not self.extension_checks:
            self.extensions_group.setVisible(False)

    def accept_settings(self):
        if not isinstance(self.project_data, dict):
            self.project_data = {}

        self.project_data.update({
            "name": self.project_name_edit.text(),
            "description": self.description_edit.toPlainText(),
            "auto_save": self.auto_save_check.isChecked(),
            "target_platform": self.target_platform.currentText()
        })

        # Save game settings to nested 'settings' dict
        if "settings" not in self.project_data:
            self.project_data["settings"] = {}

        # Only checkboxes the user actually toggled ON (enabled ones --
        # a disabled, always-checked box means the project already uses
        # that extension, which config.toolbox_visibility.active_extensions
        # already detects by usage; no need to also list it here).
        active_extensions = sorted(
            folder for folder, check in self.extension_checks.items()
            if check.isEnabled() and check.isChecked()
        )

        self.project_data["settings"].update({
            "starting_lives": self.starting_lives_spin.value(),
            "show_lives_in_caption": self.show_lives_check.isChecked(),
            "starting_score": self.starting_score_spin.value(),
            "show_score_in_caption": self.show_score_check.isChecked(),
            "starting_health": self.starting_health_spin.value(),
            "show_health_in_caption": self.show_health_check.isChecked(),
            "active_extensions": active_extensions,
        })

        self.accept()

    def get_project_info(self):
        return self.project_data

    def get_settings(self):
        """Alias for get_project_info for compatibility"""
        return self.project_data


__all__ = [
    'NewProjectDialog',
    'ProjectSettingsDialog',
]
