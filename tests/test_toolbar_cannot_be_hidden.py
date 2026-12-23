"""The main toolbar can no longer be hidden by accident (classroom 2026-12-23).

Students right-clicked the menu bar, unticked "Principal" (the toolbar) in
Qt's built-in menu, and the saved window layout then kept the toolbar hidden
at every start. Now:

- the toolbar is not offered in that right-click menu;
- whether it shows is the explicit 'Show toolbar' preference
  (Preferences > Appearance, config appearance.show_toolbar, default on);
- a layout saved by an older version with the toolbar hidden is overridden
  at startup.

The user's real config.json is never written: Config.save is a no-op here
and every in-memory change is undone.
"""

import copy
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from conftest import skip_without_pyside6, dispose_qt_widget

pytestmark = skip_without_pyside6


@pytest.fixture
def config(monkeypatch):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from utils.config import Config
    saved = copy.deepcopy(Config._config_data)
    monkeypatch.setattr(Config, "save", classmethod(lambda cls, *a, **k: True))
    yield Config
    Config._config_data.clear()
    Config._config_data.update(saved)


def _ide():
    from core.ide_window import PyGameMakerIDE
    return PyGameMakerIDE()


def _toolbar(window):
    from PySide6.QtWidgets import QToolBar
    return window.findChild(QToolBar, "MainToolbar")


def test_the_toolbar_is_not_in_the_right_click_menu(config):
    window = _ide()
    try:
        toolbar = _toolbar(window)
        assert not toolbar.toggleViewAction().isVisible()
        menu = window.createPopupMenu()
        offered = [a for a in menu.actions() if a.isVisible()] if menu else []
        assert toolbar.toggleViewAction() not in offered
        # Still hidden after a language change refills the toolbar.
        from PySide6.QtCore import QCoreApplication, QEvent
        QCoreApplication.sendEvent(window, QEvent(QEvent.Type.LanguageChange))
        assert not toolbar.toggleViewAction().isVisible()
    finally:
        dispose_qt_widget(window)


def test_a_saved_layout_with_a_hidden_toolbar_is_overridden_at_startup(config):
    first = _ide()
    try:
        _toolbar(first).hide()
        hidden_state = first.saveState()
    finally:
        dispose_qt_widget(first)
    config.set("window_state", hidden_state)
    config.set_appearance_config(show_toolbar=True)

    window = _ide()
    try:
        assert not _toolbar(window).isHidden()
    finally:
        dispose_qt_widget(window)


def test_the_preference_hides_and_shows_the_toolbar(config):
    window = _ide()
    try:
        toolbar = _toolbar(window)
        config.set_appearance_config(show_toolbar=False)
        window.apply_toolbar_visibility()
        assert toolbar.isHidden()
        config.set_appearance_config(show_toolbar=True)
        window.apply_toolbar_visibility()
        assert not toolbar.isHidden()
    finally:
        dispose_qt_widget(window)


def test_the_preference_defaults_to_shown(config):
    config._config_data.get("appearance", {}).pop("show_toolbar", None)
    assert config.get_appearance_config()["show_toolbar"] is True


def test_preferences_has_the_checkbox_and_saves_it(config, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    from dialogs.preferences_dialog import PreferencesDialog
    import utils.theme_manager as theme_manager
    monkeypatch.setattr(QMessageBox, "information", staticmethod(lambda *a, **k: None))
    monkeypatch.setattr(theme_manager.ThemeManager, "apply_theme",
                        staticmethod(lambda *a, **k: None))
    monkeypatch.setattr(PreferencesDialog, "_apply_extension_settings", lambda self: None)

    config.set_appearance_config(show_toolbar=True)
    dialog = PreferencesDialog()
    try:
        assert dialog.toolbar_check.text() == "Show toolbar"
        assert dialog.toolbar_check.isChecked()
        dialog.toolbar_check.setChecked(False)
        dialog.apply_settings()
        assert config.get_appearance_config()["show_toolbar"] is False
    finally:
        dispose_qt_widget(dialog)

    dialog = PreferencesDialog()
    try:
        assert not dialog.toolbar_check.isChecked()
    finally:
        dispose_qt_widget(dialog)


def test_closing_preferences_applies_the_choice(config, monkeypatch):
    import dialogs.preferences_dialog as prefs
    window = _ide()
    try:
        def fake_exec(self):
            config.set_appearance_config(show_toolbar=False)
            return 1
        monkeypatch.setattr(prefs.PreferencesDialog, "exec", fake_exec)
        window.preferences()
        assert _toolbar(window).isHidden()
    finally:
        dispose_qt_widget(window)
