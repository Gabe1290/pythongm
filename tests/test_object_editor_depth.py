"""The object editor's Depth field (TODO.md "Object editor: no field for an object's depth", found 2026-12-06).

Objects carry a ``depth`` (the runtime draws lower depths in front: maze_3's explosion is -10, its bomb 10), but
nothing in the IDE showed or edited it. The properties panel now has a Depth spin box: it shows the object's
depth, a change marks the editor modified, and a save writes it -- while an object that never had a depth keeps
its file unchanged. Hand-rolled offscreen QApplication (no pytest-qt needed), per the audit-test convention.
"""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))

from conftest import dispose_qt_widget, skip_without_pyside6  # noqa: E402

pytestmark = skip_without_pyside6


@pytest.fixture(scope="module")
def _qapp():
    from PySide6.QtWidgets import QApplication
    yield QApplication.instance() or QApplication([])


@pytest.fixture()
def panel(_qapp):
    from editors.object_editor.object_properties_panel import ObjectPropertiesPanel
    p = ObjectPropertiesPanel()
    yield p
    dispose_qt_widget(p)


@pytest.fixture()
def editor(_qapp):
    from editors.object_editor.object_editor_main import ObjectEditor
    e = ObjectEditor()
    e.auto_save_enabled = False
    yield e
    e.is_modified = False                  # no "save changes?" box on close
    dispose_qt_widget(e)


def _object(**extra):
    return {"name": "obj_explosion", "sprite": "", "parent": "", "visible": True, "solid": False,
            "persistent": False, "events": {}, **extra}


# --- the panel ------------------------------------------------------------------------------------

def test_the_panel_shows_the_objects_depth_without_reporting_a_change(panel):
    seen = []
    panel.property_changed.connect(lambda name, value: seen.append((name, value)))
    panel.load_properties(_object(depth=-10))
    assert panel.depth_spin.value() == -10
    assert panel.get_properties()["depth"] == -10
    assert seen == []                                  # loading is not an edit
    panel.load_properties(_object())
    assert panel.depth_spin.value() == 0               # no depth: 0, the runtime's default


def test_changing_the_depth_reports_it(panel):
    seen = []
    panel.property_changed.connect(lambda name, value: seen.append((name, value)))
    panel.depth_spin.setValue(25)
    assert seen == [("depth", 25)]
    assert isinstance(seen[0][1], int)


def test_the_field_reaches_the_samples_range(panel):
    for value in (-1000, 1000000, -1000000):           # samples use -1000 .. 1000000 (tiles default 1000000)
        panel.depth_spin.setValue(value)
        assert panel.depth_spin.value() == value


@pytest.mark.parametrize("stored,shown", [
    (None, 0), ("", 0), ("7", 7), (2.9, 2), (-3.0, -3), ("not a number", 0), (10 ** 9, 1_000_000), (-(10 ** 9), -1_000_000),
])
def test_an_unusual_stored_depth_is_shown_as_a_whole_number_in_range(stored, shown):
    from editors.object_editor.object_properties_panel import ObjectPropertiesPanel
    assert ObjectPropertiesPanel.depth_of({"depth": stored}) == shown


def test_the_field_has_a_label_and_explains_the_direction(panel):
    from PySide6.QtWidgets import QLabel
    labels = [w for w in panel.findChildren(QLabel) if w.buddy() is panel.depth_spin]
    assert [w.text() for w in labels] == ["Depth:"]
    assert "lower depth" in panel.depth_spin.toolTip() and "in front" in panel.depth_spin.toolTip()


# --- the editor: load, edit, save --------------------------------------------------------------------

def test_the_editor_saves_an_edited_depth(editor):
    editor.asset_name = "obj_explosion"
    editor.load_data(_object(depth=0))
    assert editor.properties_panel.depth_spin.value() == 0
    assert editor.is_modified is False
    editor.properties_panel.depth_spin.setValue(-10)
    assert editor.is_modified is True                  # the edit counts as an unsaved change
    assert editor.get_data()["depth"] == -10


def test_a_depth_change_starts_auto_save_like_the_other_properties(editor):
    editor.asset_name = "obj_explosion"
    editor.load_data(_object(depth=0))
    editor.auto_save_enabled = True
    editor.auto_save_timer.stop()
    editor.properties_panel.depth_spin.setValue(-10)
    assert editor.auto_save_timer.isActive()
    editor.auto_save_timer.stop()
    editor.auto_save_enabled = False


def test_the_editor_keeps_an_existing_depth(editor):
    editor.asset_name = "obj_bomb"
    editor.load_data(_object(name="obj_bomb", depth=10))
    assert editor.properties_panel.depth_spin.value() == 10
    assert editor.get_data()["depth"] == 10


def test_an_object_without_a_depth_saves_without_one(editor):
    editor.asset_name = "obj_wall"
    editor.load_data(_object(name="obj_wall"))
    assert "depth" not in editor.get_data()            # its file stays as it was
    editor.properties_panel.depth_spin.setValue(5)
    editor.properties_panel.depth_spin.setValue(0)     # set, then back to 0: written, as 0
    assert editor.get_data()["depth"] == 0


def test_the_saved_depth_reaches_the_project(editor):
    """The save merges into the stored object (ProjectManager.update_asset), so depth lands in the project."""
    from unittest.mock import MagicMock, patch
    with patch("pygame.mixer.init"):
        from core.asset_manager import AssetManager
        from core.project_manager import ProjectManager
        pm = ProjectManager(asset_manager=AssetManager())
    pm.auto_save_timer = MagicMock()
    pm.update_asset("objects", "obj_explosion", _object(depth=3))
    editor.asset_name = "obj_explosion"
    editor.load_data(pm.asset_manager.get_asset("objects", "obj_explosion"))
    editor.properties_panel.depth_spin.setValue(-10)
    pm.update_asset("objects", "obj_explosion", editor.get_data())
    assert pm.asset_manager.get_asset("objects", "obj_explosion")["depth"] == -10


def test_the_runtime_draws_the_lower_depth_in_front():
    """What the field controls: the room draws highest depth first, so the lowest ends up on top."""
    from runtime.instance import GameInstance
    front = GameInstance("obj_explosion", 0, 0, {})
    front.set_object_data({"depth": -10, "events": {}})
    back = GameInstance("obj_bomb", 0, 0, {})
    back.set_object_data({"depth": 10, "events": {}})
    order = sorted([front, back], key=lambda inst: inst.depth, reverse=True)   # runtime/room.py
    assert [i.object_name for i in order] == ["obj_bomb", "obj_explosion"]


# --- translations -------------------------------------------------------------------------------------

@pytest.mark.parametrize("lang,label", [("fr", "Profondeur :"), ("de", "Tiefe:"), ("ru", "Глубина:"), ("zh", "深度:")])
def test_the_label_is_translated(_qapp, lang, label):
    from PySide6.QtCore import QCoreApplication, QTranslator
    files = sorted((ROOT / "translations").glob(f"pygm2_{lang}*.qm"))
    translators = []
    for f in files:
        t = QTranslator()
        assert t.load(str(f))
        QCoreApplication.installTranslator(t)
        translators.append(t)
    try:
        assert QCoreApplication.translate("ObjectPropertiesPanel", "Depth:") == label
        tip = QCoreApplication.translate(
            "ObjectPropertiesPanel",
            "Drawing order: objects with a lower depth are drawn in front (for example -10 in front of 0, 0 in front of 10)")
        assert tip and not tip.startswith("Drawing order")
    finally:
        for t in translators:
            QCoreApplication.removeTranslator(t)
