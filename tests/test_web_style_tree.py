"""The desktop's Web style asset tree and Properties pane (docs/DESKTOP_WEB_STYLE_PLAN.md U3).

In Web style each category has a + (the right-click menu's Create New path, with its name check),
shows its number of assets, a click opens an asset (once, also on a double-click), and the
Properties pane has Rename and Delete buttons that call the tree's own rename and delete. The pane
stays visible while an object is open. Classic keeps none of this.
"""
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

pytestmark = skip_without_pyside6


@pytest.fixture(autouse=True)
def no_dialogs(monkeypatch):
    """A dialog a test did not expect fails at once instead of waiting for a click (a test
    patches the ones it means to answer after this has run)."""
    from PySide6.QtWidgets import QDialog, QFileDialog, QInputDialog, QMessageBox

    def unexpected(*args, **kwargs):
        raise AssertionError("an unexpected modal dialog opened")
    monkeypatch.setattr(QDialog, "exec", unexpected)
    for cls, names in ((QMessageBox, ("critical", "warning", "information", "question")),
                       (QFileDialog, ("getOpenFileName", "getOpenFileNames", "getExistingDirectory",
                                      "getSaveFileName")),
                       (QInputDialog, ("getText", "getItem", "getInt"))):
        for name in names:
            monkeypatch.setattr(cls, name, unexpected)
    seen = []
    monkeypatch.setattr(sys, "excepthook", lambda *exc: seen.append(exc))
    yield
    assert not seen, seen[0][1]            # an error inside a Qt slot (e.g. an unexpected dialog)


@pytest.fixture
def qt_app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture
def layout(monkeypatch):
    import utils.config as config

    def use(style):
        monkeypatch.setattr(config, "_startup_layout_style", style)
    return use


@pytest.fixture
def tree(qt_app, layout):
    import conftest
    made = []

    def build(style):
        layout(style)
        from widgets.asset_tree.asset_tree_widget import AssetTreeWidget
        widget = AssetTreeWidget()
        widget.resize(300, 500)
        widget.show()
        made.append(widget)
        return widget
    yield build
    for widget in made:
        conftest.dispose_qt_widget(widget)


def _category(tree, asset_type):
    return next(c for c in tree._category_items() if c.asset_type == asset_type)


def test_categories_show_their_counts(tree):
    t = tree("web")
    objects = _category(t, "objects")
    assert objects.text(0) == "📦 Objects (0)"
    t.add_asset("objects", "obj_a", {"name": "obj_a"})
    t.add_asset("objects", "obj_b", {"name": "obj_b"})
    assert objects.text(0) == "📦 Objects (2)"
    t.remove_asset("objects", "obj_a")
    assert objects.text(0) == "📦 Objects (1)"
    t.refresh_from_project({"assets": {"objects": {"x": {}, "y": {}, "z": {}}, "rooms": {"r": {}}}})
    assert objects.text(0) == "📦 Objects (3)" and _category(t, "rooms").text(0) == "🏠 Rooms (1)"
    assert _category(t, "sounds").text(0) == "🔊 Sounds (0)"


def test_classic_tree_is_unchanged(tree):
    t = tree("classic")
    t.add_asset("objects", "obj_a", {"name": "obj_a"})
    assert _category(t, "objects").text(0) == "📦 Objects"
    assert t.columnCount() == 1 and t.category_create_button("objects") is None


def test_every_category_has_a_plus_that_creates_through_the_right_click_path(tree, monkeypatch):
    t = tree("web")
    asked = []
    monkeypatch.setattr(t, "trigger_create_for_category", asked.append)
    for category in t._category_items():
        button = t.category_create_button(category.asset_type)
        assert button is not None and button.text() == "+", category.asset_type
        button.click()
    assert asked == [c.asset_type for c in t._category_items()]
    assert t.category_create_button("objects").toolTip() == "Create New Object..."


def _click(t, item, double=False, modifier=None):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    centre = t.visualItemRect(item).center()
    mods = modifier or Qt.KeyboardModifier.NoModifier
    QTest.mouseClick(t.viewport(), Qt.MouseButton.LeftButton, mods, centre)
    if double:   # QTest.mouseDClick is only the second half of a real double click
        QTest.mouseDClick(t.viewport(), Qt.MouseButton.LeftButton, mods, centre)


@pytest.mark.parametrize("style, click_opens", [("web", 1), ("classic", 0)])
def test_one_click_opens_in_web_style_once(tree, style, click_opens):
    from PySide6.QtCore import Qt
    t = tree(style)
    t.add_asset("objects", "obj_a", {"name": "obj_a"})
    t.add_asset("objects", "obj_b", {"name": "obj_b"})
    t.add_asset("objects", "obj_c", {"name": "obj_c"})
    item = t.find_asset_item("objects", "obj_a")
    opened, selected = [], []
    t.assetDoubleClicked.connect(lambda data: opened.append(data["name"]))
    t.assetSelected.connect(lambda data: selected.append(data["name"]))
    _click(t, item)
    assert selected == ["obj_a"] and opened == ["obj_a"] * click_opens
    opened.clear()
    # Another row: a double click on the row just clicked would continue that click.
    _click(t, t.find_asset_item("objects", "obj_b"), double=True)
    assert opened == ["obj_b"]                          # once in both layouts
    opened.clear()
    _click(t, t.find_asset_item("objects", "obj_c"), modifier=Qt.KeyboardModifier.ControlModifier)
    assert opened == []                                 # Ctrl-click only selects


@pytest.fixture
def panel(qt_app, layout):
    import conftest
    made = []

    def build(style):
        layout(style)
        from widgets.enhanced_properties_panel import EnhancedPropertiesPanel
        widget = EnhancedPropertiesPanel()
        made.append(widget)
        return widget
    yield build
    for widget in made:
        conftest.dispose_qt_widget(widget)


def test_the_pane_buttons_name_the_shown_asset(panel):
    p = panel("web")
    assert not p.rename_button.isEnabled() and not p.delete_button.isEnabled()
    renames, deletes = [], []
    p.rename_requested.connect(lambda *a: renames.append(a))
    p.delete_requested.connect(lambda *a: deletes.append(a))
    p.show_asset_properties("sprites", "spr_a", {"width": 8, "height": 8})
    assert p.rename_button.isEnabled() and p.delete_button.isEnabled()
    p.rename_button.click()
    p.delete_button.click()
    assert renames == [("sprites", "spr_a")] and deletes == [("sprites", "spr_a")]
    p.current_asset = ("object_editor", "obj_a", {})     # an open editor's context
    p.rename_button.click()
    assert renames[-1] == ("objects", "obj_a")
    p.current_asset = None
    assert not p.rename_button.isEnabled()


def test_classic_pane_has_no_buttons(panel):
    p = panel("classic")
    assert p.rename_button is None and p.delete_button is None
    p.show_asset_properties("sprites", "spr_a", {})       # no error without buttons


@pytest.fixture
def ide(qt_app, layout, tmp_path, monkeypatch):
    import conftest
    import core.ide_extension_points as points
    from tutorial_reference_projects import build_t02
    monkeypatch.setattr(points, "apply_menu_contributions", lambda ide, menus: None)
    monkeypatch.setattr(points, "apply_toolbar_contributions", lambda ide, toolbar: None)

    from utils.config import Config
    recent = list(Config.get("recent_projects", []))   # opening a project adds it to Recent;
    # put the list back afterwards so later tests (the Classic baseline) see it unchanged
    layout("web")
    project = Path(build_t02(tmp_path / "projects")).parent
    from core.ide_window import PyGameMakerIDE
    window = PyGameMakerIDE()
    window.resize(1500, 900)
    window.show()
    window.load_project(str(project))
    qt_app.processEvents()
    yield window
    for editor in list(window.open_editors.values()):
        editor.is_modified = False
    conftest.dispose_qt_widget(window)
    Config.set("recent_projects", recent)


def test_plus_creates_an_object_with_the_name_check(ide, monkeypatch):
    import core.ide._assets as assets_mod
    objects = _category(ide.asset_tree, "objects")
    assert objects.text(0).endswith("(4)")
    warnings = []
    monkeypatch.setattr(assets_mod.QMessageBox, "warning", lambda *a, **k: warnings.append(a))
    monkeypatch.setattr(assets_mod.QInputDialog, "getText", lambda *a, **k: ("bad/name", True))
    ide.asset_tree.category_create_button("objects").click()
    assert warnings and objects.text(0).endswith("(4)")   # refused by validate_asset_name
    monkeypatch.setattr(assets_mod.QInputDialog, "getText", lambda *a, **k: ("obj_new", True))
    ide.asset_tree.category_create_button("objects").click()
    assert ide.asset_tree.find_asset_item("objects", "obj_new") is not None
    assert objects.text(0).endswith("(5)")


def test_pane_delete_uses_the_trees_delete_and_the_count_follows(ide, monkeypatch, qt_app):
    import widgets.asset_tree.asset_operations as ops
    tree = ide.asset_tree
    called = []
    real_delete = tree.operations.delete_asset
    monkeypatch.setattr(tree.operations, "delete_asset",
                        lambda item: called.append(item) or real_delete(item))
    monkeypatch.setattr(ops.QMessageBox, "question", lambda *a, **k: ops.QMessageBox.Yes)
    item = tree.find_asset_item("objects", "obj_spawner")
    _click(tree, item)                                    # select + open
    qt_app.processEvents()
    assert ide.properties_panel.shown_asset() == ("objects", "obj_spawner")
    ide.properties_panel.delete_button.click()
    qt_app.processEvents()
    assert called == [item]                               # the right-click menu's own delete
    assert tree.find_asset_item("objects", "obj_spawner") is None
    assert _category(tree, "objects").text(0).endswith("(3)")
    assert ide.properties_panel.shown_asset() is None


def test_pane_rename_uses_the_trees_rename(ide, monkeypatch):
    tree = ide.asset_tree
    called = []

    def fake_rename(item):
        called.append(item)
        item.asset_name = "spr_renamed"
        return True
    monkeypatch.setattr(tree.operations, "rename_asset", fake_rename)
    item = tree.find_asset_item("sprites", "spr_star")
    ide.properties_panel.show_asset_properties("sprites", "spr_star", item.asset_data)
    ide.properties_panel.rename_button.click()
    assert called == [item]
    assert ide.properties_panel.shown_asset() == ("sprites", "spr_renamed")


def test_the_pane_stays_while_an_object_is_open(ide, qt_app):
    _click(ide.asset_tree, ide.asset_tree.find_asset_item("objects", "obj_player"))
    qt_app.processEvents()
    assert ide.editor_tabs.currentWidget().__class__.__name__ == "ObjectEditor"
    assert ide.right_panel_stack.isVisible()
    assert ide.properties_panel.shown_asset() == ("objects", "obj_player")
    assert ide.properties_panel.delete_button.isEnabled()


@pytest.mark.parametrize("lang", ["fr", "de", "es", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh"])
def test_the_pane_buttons_are_translated(qt_app, lang):
    from PySide6.QtCore import QCoreApplication, QTranslator
    translators = []
    for qm in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.qm")):
        t = QTranslator()
        assert t.load(str(qm))
        qt_app.installTranslator(t)
        translators.append(t)
    try:
        for word in ("Rename", "Delete"):
            assert QCoreApplication.translate("EnhancedPropertiesPanel", word) != word, (lang, word)
    finally:
        for t in translators:
            qt_app.removeTranslator(t)
