"""The desktop's Web style toolbar and menu button (docs/DESKTOP_WEB_STYLE_PLAN.md U2).

In Web style the menu bar is hidden; the toolbar shows the web editor's icons in its order, then
the desktop-only buttons, and a menu button at the right holds the six menus, so nothing
disappears (D4). Covered: the icons are the web editor's own; the toolbar order per edition; the
menu button holds exactly Classic's menus; shortcuts still fire with the menu bar hidden; a
language change refills the one toolbar without leaving stale shortcuts; Classic keeps its bar.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))

import pytest  # noqa: E402

from conftest import skip_without_pyside6  # noqa: E402

BASELINE = ROOT / "tests" / "data" / "classic_layout_baseline.json"


def test_the_icons_are_the_web_editors():
    import gen_web_icons
    from utils.web_icons import ICONS
    assert gen_web_icons.main(["--check"]) == 0, "run tools/gen_web_icons.py"
    source = gen_web_icons.read_icons((ROOT / "web" / "src" / "icons.js").read_text(encoding="utf-8"))
    assert ICONS == source
    assert {"newProject", "open", "save", "play", "exportGame", "import", "lessons", "menuButton"} <= set(ICONS)


@skip_without_pyside6
def test_every_icon_draws(qt_app):
    from utils.web_icons import ICONS
    from utils.web_style import web_icon
    for name in ICONS:
        icon = web_icon(name, "#123456", 18)
        assert icon is not None and not icon.pixmap(18, 18).isNull(), name
        image = icon.pixmap(18, 18).toImage()
        assert any(image.pixelColor(x, y).alpha() for x in range(18) for y in range(18)), name
    assert web_icon("nope") is None


@pytest.fixture
def qt_app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture
def build_ide(qt_app, monkeypatch):
    """Build the IDE in a layout and edition, without extension contributions (machine-dependent)."""
    import conftest
    import core.ide_extension_points as points
    import utils.config as config
    from utils.config import Config
    monkeypatch.setattr(points, "apply_menu_contributions", lambda ide, menus: None)
    monkeypatch.setattr(points, "apply_toolbar_contributions", lambda ide, toolbar: None)
    Config.set("language", "en")
    original = Config.get("edition", None)
    built = []

    def build(layout, edition="beginner"):
        monkeypatch.setattr(config, "_startup_layout_style", layout)
        Config.set("edition", edition)
        from core.ide_window import PyGameMakerIDE
        ide = PyGameMakerIDE()
        built.append(ide)
        return ide
    yield build
    for ide in built:
        conftest.dispose_qt_widget(ide)
    Config.set("edition", original)


def _toolbar(ide):
    from PySide6.QtWidgets import QToolBar
    bars = [b for b in ide.findChildren(QToolBar) if b.objectName() == "MainToolbar"]
    assert len(bars) == 1
    return bars[0]


def _tools(ide):
    toolbar = _toolbar(ide)
    out = []
    for action in toolbar.actions():
        if action.isSeparator():
            out.append("---")
        elif toolbar.widgetForAction(action) is not None and action.objectName() == "":
            out.append(toolbar.widgetForAction(action).objectName())
        else:
            out.append(action.objectName())
    return out


def _menu_button(ide):
    from PySide6.QtWidgets import QToolButton
    buttons = [b for b in _toolbar(ide).findChildren(QToolButton) if b.objectName() == "WebStyleMenuButton"]
    assert len(buttons) == 1
    return buttons[0]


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


WEB_ORDER = ["WebStyleTitle", "new_project", "open_project", "save_project", "---",
             "test_game", "export_game", "---", "import_sprite", "import_sound", "---",
             "show_tutorials", "---", "debug_game", "toggle_window_mode",
             "WebStyleSpacer", "WebStyleMenuButton"]


@skip_without_pyside6
def test_the_toolbar_is_in_the_web_editors_order(build_ide):
    ide = build_ide("web")
    assert _tools(ide) == WEB_ORDER
    assert not ide.menuBar().isVisibleTo(ide)


@skip_without_pyside6
def test_junior_keeps_its_own_toolbar_choices(build_ide):
    ide = build_ide("web", "junior")
    tools = _tools(ide)
    assert "debug_game" not in tools and "export_game" not in tools      # hidden by the edition
    assert tools[tools.index("test_game") + 1] == "export_html5"          # the one-click export
    tutorials_in_menu = any(a is ide.show_tutorials_action
                            for a in ide._extension_menus["help"].actions())
    assert ("show_tutorials" in tools) == tutorials_in_menu


@skip_without_pyside6
@pytest.mark.parametrize("edition", ["beginner", "junior"])
def test_the_menu_button_holds_exactly_the_classic_menus(build_ide, edition):
    ide = build_ide("web", edition)
    menu = _menu_button(ide).menu()
    actions = menu.actions()
    # then a separator and Preview as (docs/DESKTOP_PHONE_PREVIEW_PLAN.md D2), which Classic has no equivalent of
    assert actions[-2].isSeparator() and actions[-1].objectName() == "preview_menu"
    held = [{"menu": a.menu().title(), "entries": _entries(a.menu())} for a in actions[:-2]]
    recorded = json.loads(BASELINE.read_text(encoding="utf-8"))["editions"][edition]["menus"]
    assert held == recorded


def _key_fires(ide, qt_app, object_name, key, modifiers):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QAction
    from PySide6.QtTest import QTest
    action = next(a for a in ide.findChildren(QAction) if a.objectName() == object_name
                  and a in ide.actions())
    fired = []
    action.triggered.connect(lambda *_: fired.append(True))
    ide.show()
    ide.activateWindow()
    qt_app.processEvents()
    QTest.keyClick(ide, key, modifiers)
    qt_app.processEvents()
    return bool(fired)


@skip_without_pyside6
def test_shortcuts_fire_with_the_menu_bar_hidden(build_ide, qt_app):
    from PySide6.QtCore import Qt
    ide = build_ide("web")
    assert _key_fires(ide, qt_app, "find_in_project", Qt.Key.Key_F,
                      Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
    # Every menu entry with a shortcut is on the window, once.
    from core.ide._menu_builder import _menu_actions
    for action in _menu_actions(ide.menuBar()):
        if not action.shortcut().isEmpty():
            assert ide.actions().count(action) == 1, action.objectName()


@skip_without_pyside6
def test_a_language_change_refills_the_one_toolbar(build_ide, qt_app):
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication
    ide = build_ide("web")
    old_menus = list(ide.menuBar().actions())
    QApplication.sendEvent(ide, QEvent(QEvent.Type.LanguageChange))
    qt_app.processEvents()
    assert _tools(ide) == WEB_ORDER                                       # one toolbar, refilled
    new_menus = _menu_button(ide).menu().actions()[:-2]                  # then --- and Preview as
    assert new_menus == ide.menuBar().actions() and not set(new_menus) & set(old_menus)
    # No stale shortcut left on the window: each key sequence belongs to one action.
    keys = [a.shortcut().toString() for a in ide.actions() if not a.shortcut().isEmpty()]
    assert len(keys) == len(set(keys)), sorted(k for k in keys if keys.count(k) > 1)
    assert not ide.menuBar().isVisibleTo(ide)


@skip_without_pyside6
def test_classic_keeps_its_menu_bar(build_ide):
    from PySide6.QtWidgets import QToolButton
    ide = build_ide("classic")
    assert ide.menuBar().isVisibleTo(ide)
    assert not [b for b in ide.findChildren(QToolButton) if b.objectName() == "WebStyleMenuButton"]
    assert "WebStyleTitle" not in _tools(ide)


@skip_without_pyside6
def test_no_tutorials_button_when_the_edition_hides_the_menu_entry(build_ide, monkeypatch):
    import config.editions as editions
    real = editions.get_current_edition

    def hiding_tutorials():
        edition = dict(real())
        edition["hidden_menu_actions"] = frozenset(edition.get("hidden_menu_actions") or ()) | {"show_tutorials"}
        return edition
    monkeypatch.setattr(editions, "get_current_edition", hiding_tutorials)
    tools = _tools(build_ide("web"))
    assert "show_tutorials" not in tools
    assert tools.count("---") == WEB_ORDER.count("---") - 1               # no doubled separator
