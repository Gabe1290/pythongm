"""The Classic layout stays exactly as it was (docs/DESKTOP_WEB_STYLE_PLAN.md D10).

The desktop gains a second layout, "Web style". Every unit of that plan must leave
the Classic layout untouched, so this test compares today's Classic desktop with a
recorded baseline (tests/data/classic_layout_baseline.json):

- the menu bar: each menu's title and its built-in entries in order (an action's
  stable slot name, a submenu's title, "---" for a separator; extension entries are
  left out, because they depend on which extensions the machine has enabled);
- the main toolbar's actions in order;
- the object editor's tab titles;
- the application stylesheet of every theme (as a SHA-256);

for the beginner and the junior editions, in English. It also covers the new
setting itself (U0): "classic" by default, unknown values read as classic, and
the Preferences combo saves and shows it.

Re-record ONLY for a deliberate change to the Classic layout:
    QT_QPA_PLATFORM=offscreen python3 tests/test_classic_layout_baseline.py --record
"""
import hashlib
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import pytest  # noqa: E402

from conftest import skip_without_pyside6  # noqa: E402

BASELINE = ROOT / "tests" / "data" / "classic_layout_baseline.json"
EDITIONS = ("beginner", "junior")


def _entries(menu):
    out = []
    for action in menu.actions():
        if action.isSeparator():
            out.append("---")
        elif action.menu() is not None:
            out.append({"menu": action.menu().title(), "entries": _entries(action.menu())})
        else:
            out.append(action.objectName() or action.text())
    return out


def _stylesheets():
    from utils.theme_manager import ThemeManager
    ThemeManager._load_themes()
    return {name: hashlib.sha256(
                ThemeManager._generate_stylesheet(name, theme.get("colors", {})).encode("utf-8")
            ).hexdigest()
            for name, theme in sorted(ThemeManager._themes.items())}


def _edition_snapshot(edition):
    from PySide6.QtWidgets import QToolBar
    from utils.config import Config
    import conftest
    import core.ide_extension_points as points
    original = Config.get("edition", None)
    Config.set("edition", edition)
    # Only the desktop's own entries: which extensions add menu entries depends on the machine
    # (their enabled state) and, in one long pytest process, on what earlier tests registered.
    real_contributions = points.apply_menu_contributions
    points.apply_menu_contributions = lambda ide, menus: None
    try:
        from core.ide_window import PyGameMakerIDE
        from editors.object_editor.object_editor_main import ObjectEditor
        ide = PyGameMakerIDE()
        editor = ObjectEditor()
        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()  # the junior editor starts Blockly on a zero timer
        try:
            menus = [{"menu": a.menu().title(), "entries": _entries(a.menu())}
                     for a in ide.menuBar().actions() if a.menu() is not None]
            toolbar = ide.findChild(QToolBar, "MainToolbar")
            tools = ["---" if a.isSeparator() else (a.objectName() or a.text())
                     for a in toolbar.actions()]
            tabs = [editor.center_tabs.tabText(i) for i in range(editor.center_tabs.count())]
        finally:
            editor.is_modified = False
            conftest.dispose_qt_widget(editor)
            conftest.dispose_qt_widget(ide)
    finally:
        points.apply_menu_contributions = real_contributions
        Config.set("edition", original)
    return {"menus": menus, "toolbar": tools, "object_editor_tabs": tabs}


def snapshot():
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from utils.config import Config
    Config.set("language", "en")
    Config.set_appearance_config(layout_style="classic")
    return {"stylesheets": _stylesheets(),
            "editions": {e: _edition_snapshot(e) for e in EDITIONS}}


@pytest.fixture(scope="module")
def current():
    return snapshot()


@skip_without_pyside6
def test_the_stylesheets_are_unchanged(current):
    assert current["stylesheets"] == json.loads(BASELINE.read_text(encoding="utf-8"))["stylesheets"]


@skip_without_pyside6
@pytest.mark.parametrize("edition", EDITIONS)
@pytest.mark.parametrize("part", ("menus", "toolbar", "object_editor_tabs"))
def test_the_classic_layout_is_unchanged(current, edition, part):
    recorded = json.loads(BASELINE.read_text(encoding="utf-8"))["editions"][edition][part]
    assert current["editions"][edition][part] == recorded


def test_the_baseline_is_real():
    """The baseline holds the menus a student knows, so comparing with it means something."""
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    for edition in EDITIONS:
        menus = data["editions"][edition]["menus"]
        assert len(menus) == 6
        flat = json.dumps(menus)
        for key in ("new_project", "open_project", "save_project", "test_game", "preferences"):
            assert f'"{key}"' in flat, (edition, key)
        assert "test_game" in data["editions"][edition]["toolbar"]
    assert set(data["stylesheets"]) >= {"default", "dark", "light", "junior"}


def test_the_layout_setting_defaults_to_classic():
    from utils.config import Config, LAYOUT_STYLES, normalize_layout_style
    assert LAYOUT_STYLES == ("classic", "web")
    for value in (None, "", "Web", "modern", 3):
        assert normalize_layout_style(value) == "classic"
    assert normalize_layout_style("web") == "web"
    saved = Config.get_appearance_config()["layout_style"]
    try:
        Config.set_appearance_config(layout_style="web")
        assert Config.get_appearance_config()["layout_style"] == "web"
        Config.set_appearance_config(layout_style="something else")
        assert Config.get_appearance_config()["layout_style"] == "classic"
    finally:
        Config.set_appearance_config(layout_style=saved)


@skip_without_pyside6
def test_preferences_shows_and_saves_the_layout(monkeypatch):
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from utils.config import Config
    from dialogs.preferences_dialog import PreferencesDialog
    import conftest
    import dialogs.preferences_dialog as prefs
    monkeypatch.setattr(prefs.QMessageBox, "information", lambda *a, **k: None)  # "Settings Saved"
    saved = Config.get_appearance_config()["layout_style"]
    try:
        Config.set_appearance_config(layout_style="web")
        dialog = PreferencesDialog()
        try:
            combo = dialog.layout_combo
            assert [combo.itemData(i) for i in range(combo.count())] == ["classic", "web"]
            assert combo.currentData() == "web"
            assert "restart" in combo.toolTip()
            combo.setCurrentIndex(combo.findData("classic"))
            dialog.apply_settings()
            assert Config.get_appearance_config()["layout_style"] == "classic"
        finally:
            conftest.dispose_qt_widget(dialog)
    finally:
        Config.set_appearance_config(layout_style=saved)


if __name__ == "__main__" and "--record" in sys.argv:
    import conftest  # noqa: F401  (isolates Config from the real config file)
    BASELINE.parent.mkdir(exist_ok=True)
    BASELINE.write_text(json.dumps(snapshot(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("recorded", BASELINE)
