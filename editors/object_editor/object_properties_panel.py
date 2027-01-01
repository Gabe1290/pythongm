#!/usr/bin/env python3
"""
Object Properties Panel
Manages object properties: visible, persistent, solid, sprite, depth
"""

from typing import Dict, Any
from PySide6.QtWidgets import QGroupBox, QHBoxLayout, QVBoxLayout, QCheckBox, QComboBox, QLabel, QSpinBox
from PySide6.QtCore import Signal


class ObjectPropertiesPanel(QGroupBox):
    """Panel for object properties (visible, persistent, solid, parent, depth)"""

    property_changed = Signal(str, object)  # property_name, value (bool, str or int)

    # Depth: lower is drawn in front (runtime/room.py sorts by depth, highest first).
    # GameMaker's own range; the samples use -1000 .. 1000000 (tiles default to 1000000).
    DEPTH_MIN = -1_000_000
    DEPTH_MAX = 1_000_000

    def __init__(self, parent=None):
        super().__init__(parent)
        self.available_sprites = {}
        self.available_objects = {}
        self.setup_ui()

    def setup_ui(self):
        """Setup the properties UI"""
        self.setTitle(self.tr("Object Properties"))

        # Use vertical layout for better organization
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)

        # Sprite + Parent selectors on a single row, with narrower combos
        selectors_layout = QHBoxLayout()
        selectors_layout.setContentsMargins(0, 0, 0, 0)
        selectors_layout.setSpacing(6)

        # Web style's larger type needs the room (docs/DESKTOP_WEB_STYLE_PLAN.md U1); Classic keeps 120.
        from utils.config import startup_layout_style
        combo_min = 100 if startup_layout_style() == "web" else 120

        self.sprite_combo = QComboBox()
        self.sprite_combo.addItem("None")
        self.sprite_combo.setToolTip(self.tr("Sprite to display for this object"))
        self.sprite_combo.setMinimumWidth(combo_min)
        self.sprite_combo.setMaximumWidth(180)
        self.sprite_combo.currentTextChanged.connect(self._on_sprite_changed)

        self.parent_combo = QComboBox()
        self.parent_combo.addItem(self.tr("<no parent>"))
        self.parent_combo.setToolTip(self.tr("Parent object (inherits collision events)"))
        self.parent_combo.setMinimumWidth(combo_min)
        self.parent_combo.setMaximumWidth(180)
        self.parent_combo.currentTextChanged.connect(self._on_parent_changed)

        selectors_layout.addWidget(QLabel(self.tr("Sprite:")))
        selectors_layout.addWidget(self.sprite_combo)
        selectors_layout.addSpacing(12)
        selectors_layout.addWidget(QLabel(self.tr("Parent:")))
        selectors_layout.addWidget(self.parent_combo)

        # Depth: which objects are drawn in front of which (TODO.md, found 2026-12-06).
        self.depth_spin = QSpinBox()
        self.depth_spin.setRange(self.DEPTH_MIN, self.DEPTH_MAX)
        self.depth_spin.setValue(0)
        self.depth_spin.setToolTip(
            self.tr("Drawing order: objects with a lower depth are drawn in front "
                    "(for example -10 in front of 0, 0 in front of 10)")
        )
        self.depth_spin.setMinimumWidth(80)
        self.depth_spin.valueChanged.connect(lambda v: self.property_changed.emit('depth', int(v)))
        depth_label = QLabel(self.tr("Depth:"))
        depth_label.setBuddy(self.depth_spin)
        selectors_layout.addSpacing(12)
        selectors_layout.addWidget(depth_label)
        selectors_layout.addWidget(self.depth_spin)
        selectors_layout.addStretch()

        main_layout.addLayout(selectors_layout)

        # Checkboxes in horizontal layout
        checkbox_layout = QHBoxLayout()
        checkbox_layout.setContentsMargins(0, 0, 0, 0)

        # Visible checkbox
        self.visible_checkbox = QCheckBox(self.tr("Visible"))
        self.visible_checkbox.setChecked(True)
        self.visible_checkbox.setToolTip(self.tr("Object is visible in the game"))
        self.visible_checkbox.stateChanged.connect(
            lambda: self.property_changed.emit('visible', self.visible_checkbox.isChecked())
        )
        checkbox_layout.addWidget(self.visible_checkbox)

        # Persistent checkbox
        self.persistent_checkbox = QCheckBox(self.tr("Persistent"))
        self.persistent_checkbox.setChecked(False)
        self.persistent_checkbox.setToolTip(self.tr("Object persists between rooms"))
        self.persistent_checkbox.stateChanged.connect(
            lambda: self.property_changed.emit('persistent', self.persistent_checkbox.isChecked())
        )
        checkbox_layout.addWidget(self.persistent_checkbox)

        # "Stay destroyed" checkbox: once an instance is destroyed it will not
        # respawn when the room is restarted (or re-entered); a game restart
        # clears this memory and brings every instance back. Useful for pickups
        # like bonuses. Distinct from "Persistent", which carries a *living*
        # instance between rooms.
        self.remember_destroyed_checkbox = QCheckBox(self.tr("Stay destroyed"))
        self.remember_destroyed_checkbox.setChecked(False)
        self.remember_destroyed_checkbox.setToolTip(
            self.tr("Once destroyed, this object stays gone when the room "
                    "restarts (resets on a full game restart)")
        )
        self.remember_destroyed_checkbox.stateChanged.connect(
            lambda: self.property_changed.emit(
                'remember_destroyed', self.remember_destroyed_checkbox.isChecked()
            )
        )
        checkbox_layout.addWidget(self.remember_destroyed_checkbox)

        # Solid checkbox
        self.solid_checkbox = QCheckBox(self.tr("Solid"))
        self.solid_checkbox.setChecked(False)
        self.solid_checkbox.setToolTip(self.tr("Solid objects block movement"))
        self.solid_checkbox.stateChanged.connect(
            lambda: self.property_changed.emit('solid', self.solid_checkbox.isChecked())
        )
        checkbox_layout.addWidget(self.solid_checkbox)

        self._main_layout = main_layout
        self._selectors_layout = selectors_layout
        self._checkbox_layout = checkbox_layout
        self._row_gap = None
        self._wrapped = False
        if startup_layout_style() == "web":
            # Web style: one row, as on the web editor (docs/DESKTOP_WEB_STYLE_PLAN.md D8); the
            # box then spans the object editor's width, above its tabs, and keeps its own height.
            selectors_layout.insertSpacing(selectors_layout.count() - 1, 18)
            self._row_gap = 18
            selectors_layout.insertLayout(selectors_layout.count() - 1, checkbox_layout)
            from PySide6.QtWidgets import QSizePolicy
            self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        else:
            checkbox_layout.addStretch()
            main_layout.addLayout(checkbox_layout)

    def _on_sprite_changed(self, sprite_name: str):
        """Handle sprite selection change"""
        value = sprite_name if sprite_name != "None" else ''
        self.property_changed.emit('sprite', value)

    def _on_parent_changed(self, parent_name: str):
        """Handle parent object selection change"""
        no_parent = self.tr("<no parent>")
        value = parent_name if parent_name != no_parent else ''
        self.property_changed.emit('parent', value)

    def set_available_objects(self, objects: Dict[str, Any], current_object_name: str = ''):
        """Update available objects in parent combo box"""
        self.available_objects = objects

        self.parent_combo.blockSignals(True)
        current_selection = self.parent_combo.currentText()
        self.parent_combo.clear()
        self.parent_combo.addItem(self.tr("<no parent>"))
        for obj_name in objects.keys():
            if obj_name != current_object_name:  # Can't be own parent
                self.parent_combo.addItem(obj_name)
        # Restore selection if it still exists
        index = self.parent_combo.findText(current_selection)
        if index >= 0:
            self.parent_combo.setCurrentIndex(index)
        self.parent_combo.blockSignals(False)

    def set_available_sprites(self, sprites: Dict[str, Any]):
        """Update available sprites in combo box"""
        self.available_sprites = sprites

        # Block signals while updating
        self.sprite_combo.blockSignals(True)

        current_selection = self.sprite_combo.currentText()

        self.sprite_combo.clear()
        self.sprite_combo.addItem("None")

        for sprite_name in sprites.keys():
            self.sprite_combo.addItem(sprite_name)

        # Restore selection if it still exists
        index = self.sprite_combo.findText(current_selection)
        if index >= 0:
            self.sprite_combo.setCurrentIndex(index)

        self.sprite_combo.blockSignals(False)

    def load_properties(self, data: Dict[str, Any]):
        """Load properties from data"""
        # Block signals while loading to avoid marking as modified
        self.sprite_combo.blockSignals(True)
        self.parent_combo.blockSignals(True)
        self.visible_checkbox.blockSignals(True)
        self.persistent_checkbox.blockSignals(True)
        self.remember_destroyed_checkbox.blockSignals(True)
        self.solid_checkbox.blockSignals(True)
        self.depth_spin.blockSignals(True)

        # Load sprite
        sprite_name = data.get('sprite', '')
        if sprite_name:
            index = self.sprite_combo.findText(sprite_name)
            if index >= 0:
                self.sprite_combo.setCurrentIndex(index)
            else:
                self.sprite_combo.setCurrentIndex(0)  # "None"
        else:
            self.sprite_combo.setCurrentIndex(0)  # "None"

        # Load parent
        parent_name = data.get('parent', '')
        if parent_name:
            index = self.parent_combo.findText(parent_name)
            if index >= 0:
                self.parent_combo.setCurrentIndex(index)
            else:
                self.parent_combo.setCurrentIndex(0)
        else:
            self.parent_combo.setCurrentIndex(0)

        self.visible_checkbox.setChecked(data.get('visible', True))
        self.persistent_checkbox.setChecked(data.get('persistent', False))
        self.remember_destroyed_checkbox.setChecked(data.get('remember_destroyed', False))
        self.solid_checkbox.setChecked(data.get('solid', False))
        self.depth_spin.setValue(self.depth_of(data))

        # Unblock signals after loading
        self.sprite_combo.blockSignals(False)
        self.parent_combo.blockSignals(False)
        self.visible_checkbox.blockSignals(False)
        self.persistent_checkbox.blockSignals(False)
        self.remember_destroyed_checkbox.blockSignals(False)
        self.solid_checkbox.blockSignals(False)
        self.depth_spin.blockSignals(False)

    @classmethod
    def depth_of(cls, data: Dict[str, Any]) -> int:
        """An object's depth as a whole number in range (0 when absent or unreadable), as the spin box shows it."""
        try:
            value = int(float(data.get('depth', 0) or 0))
        except (TypeError, ValueError, OverflowError):
            return 0
        return max(cls.DEPTH_MIN, min(cls.DEPTH_MAX, value))

    def get_properties(self) -> Dict[str, Any]:
        """Get current property values"""
        sprite_name = self.sprite_combo.currentText()
        parent_name = self.parent_combo.currentText()
        no_parent = self.tr("<no parent>")
        return {
            'sprite': sprite_name if sprite_name != "None" else '',
            'parent': parent_name if parent_name != no_parent else '',
            'visible': self.visible_checkbox.isChecked(),
            'persistent': self.persistent_checkbox.isChecked(),
            'remember_destroyed': self.remember_destroyed_checkbox.isChecked(),
            'solid': self.solid_checkbox.isChecked(),
            'depth': self.depth_spin.value(),
        }

    def set_wrapped(self, wrapped: bool):
        """Web style's one row, split in two while a device preview is on (the web editor's row wraps
        on a narrow screen; docs/DESKTOP_PHONE_PREVIEW_PLAN.md P4): the check boxes go to a second
        line, where Classic has them. Only Web style has the one row to split."""
        wrapped = bool(wrapped)
        if self._row_gap is None or wrapped == self._wrapped:
            return
        self._wrapped = wrapped
        row, boxes = self._selectors_layout, self._checkbox_layout
        if wrapped:
            # The gap before the boxes is the item just before them; it goes with them.
            index = row.indexOf(boxes)
            gap = row.takeAt(index - 1)
            row.takeAt(row.indexOf(boxes))
            del gap
            self._main_layout.addLayout(boxes)
        else:
            self._main_layout.takeAt(self._main_layout.indexOf(boxes))
            row.insertSpacing(row.count() - 1, self._row_gap)
            row.insertLayout(row.count() - 1, boxes)
        self.updateGeometry()

    def is_wrapped(self) -> bool:
        return self._wrapped
