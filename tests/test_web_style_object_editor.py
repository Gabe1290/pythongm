"""The desktop's Web style object editor (docs/DESKTOP_WEB_STYLE_PLAN.md U4, D8).

In Web style the object editor's tabs read Blocks and List, in that order (Code Editor third where
the edition shows it), it opens on Blocks, the events list on the left folds away while Blocks is
shown, and the Sprite / Parent / Depth / Visible / ... settings sit in one row above the tabs.
The junior edition keeps only Blocks. Classic is pinned by test_classic_layout_baseline.py.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import pytest  # noqa: E402

from conftest import skip_without_pyside6  # noqa: E402

pytestmark = skip_without_pyside6


@pytest.fixture
def qt_app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture
def editor(qt_app, monkeypatch):
    """Build an ObjectEditor in a layout and edition. The Blockly page itself is replaced by a
    label (QtWebEngine is not what is tested here); its creation is counted."""
    import conftest
    import utils.config as config
    from utils.config import Config
    from PySide6.QtWidgets import QLabel
    from editors.object_editor.object_editor_main import ObjectEditor
    created = []

    def fake_blockly(self):
        created.append(self)
        self.blockly_tab = None
        return QLabel("blocks")
    monkeypatch.setattr(ObjectEditor, "create_visual_programming_tab", fake_blockly)
    Config.set("language", "en")
    original = Config.get("edition", None)
    made = []

    def build(layout, edition="beginner"):
        monkeypatch.setattr(config, "_startup_layout_style", layout)
        Config.set("edition", edition)
        widget = ObjectEditor()
        widget.resize(1100, 700)
        widget.show()
        qt_app.processEvents()                  # the deferred Blocks initialisation
        widget.blockly_created = [e for e in created if e is widget]
        made.append(widget)
        return widget
    yield build
    for widget in made:
        widget.is_modified = False
        conftest.dispose_qt_widget(widget)
    Config.set("edition", original)


def _titles(editor):
    return [editor.center_tabs.tabText(i) for i in range(editor.center_tabs.count())]


def test_tabs_read_blocks_list_in_web_style(editor):
    e = editor("web")
    assert _titles(e) == ["Blocks", "List", "💻 Code Editor"]
    tabs = e.center_tabs
    assert tabs.tabText(e._blockly_tab_index) == "Blocks"
    assert tabs.tabText(e._event_list_tab_index) == "List"
    assert tabs.tabText(e.code_tab_index) == "💻 Code Editor"


def test_junior_keeps_only_blocks(editor):
    e = editor("web", "junior")
    assert _titles(e) == ["Blocks"]
    assert e.blockly_created and not e._events_left_panel.isVisibleTo(e)


def test_classic_tabs_are_unchanged(editor):
    e = editor("classic")
    assert _titles(e) == ["📋 Event List", "🧩 Blockly", "💻 Code Editor"]
    assert e.center_tabs.currentIndex() == e._event_list_tab_index
    assert e._events_left_panel.isVisibleTo(e)
    assert not e.blockly_created                        # still created only when its tab is chosen


def test_it_opens_on_blocks_and_creates_them_once(editor):
    e = editor("web")
    assert e.center_tabs.currentIndex() == e._blockly_tab_index
    assert len(e.blockly_created) == 1 and e._blockly_initialized
    assert e.center_tabs.currentWidget().text() == "blocks"
    e.center_tabs.setCurrentIndex(e._event_list_tab_index)
    e.center_tabs.setCurrentIndex(e._blockly_tab_index)
    assert len(e.blockly_created) == 1


def test_the_events_list_folds_while_blocks_are_shown(editor):
    e = editor("web")
    assert not e._events_left_panel.isVisibleTo(e)
    e.center_tabs.setCurrentIndex(e._event_list_tab_index)
    assert e._events_left_panel.isVisibleTo(e)
    e.center_tabs.setCurrentIndex(e.code_tab_index)
    assert e._events_left_panel.isVisibleTo(e)
    e.center_tabs.setCurrentIndex(e._blockly_tab_index)
    assert not e._events_left_panel.isVisibleTo(e)


def _top(widget, editor):
    return widget.mapTo(editor, widget.rect().topLeft()).y()


def test_the_settings_are_one_row_above_the_tabs(editor):
    e = editor("web")
    p = e.properties_panel
    assert _top(p, e) + p.height() <= _top(e.main_splitter, e)   # above events list and tabs
    assert p.width() >= e.main_splitter.width() - 2                # the editor's whole width
    row = _top(p.sprite_combo, e)
    for box in (p.visible_checkbox, p.persistent_checkbox, p.remember_destroyed_checkbox,
                p.solid_checkbox, p.depth_spin, p.parent_combo):
        assert abs(_top(box, e) + box.height() / 2 - (row + p.sprite_combo.height() / 2)) <= 4, box
    assert p.height() < 90                                         # keeps its own height


def test_classic_settings_stay_in_the_centre_panel(editor):
    e = editor("classic")
    p = e.properties_panel
    assert _top(p, e) >= _top(e.main_splitter, e)
    assert _top(p.visible_checkbox, e) > _top(p.sprite_combo, e) + 5   # a second row


def test_a_change_round_trips_in_web_style(editor):
    e = editor("web")
    e.load_asset("obj_a", {"name": "obj_a", "sprite": "", "visible": True, "solid": False,
                           "persistent": False, "depth": 0, "events": {}})
    e.properties_panel.solid_checkbox.setChecked(True)
    e.properties_panel.depth_spin.setValue(-5)
    data = e.get_data()
    assert data["solid"] is True and data["depth"] == -5
    assert data["name"] == "obj_a" and data["visible"] is True


NO_WEB_CATALOGUE = {"ja": {"tabBlocks": "ブロック", "tabList": "リスト"},
                    "zh": {"tabBlocks": "积木", "tabList": "列表"}}


@pytest.mark.parametrize("lang", ["fr", "de", "es", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh"])
def test_the_tab_names_are_the_web_editors_words(qt_app, lang):
    """The desktop's Blocks / List use the web editor's own catalogue words (web/src/i18n)."""
    import re
    from PySide6.QtCore import QCoreApplication, QTranslator
    catalogue = ROOT / "web" / "src" / "i18n" / f"{lang}.js"
    if catalogue.exists():
        js = catalogue.read_text(encoding="utf-8")
        web = {key: re.search(rf"{key}: '([^']*)'", js).group(1) for key in ("tabBlocks", "tabList")}
    else:   # the web editor has no Japanese or Chinese interface: the desktop's own words
        web = NO_WEB_CATALOGUE[lang]
    translators = []
    for qm in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.qm")):
        t = QTranslator()
        assert t.load(str(qm))
        qt_app.installTranslator(t)
        translators.append(t)
    try:
        assert QCoreApplication.translate("ObjectEditor", "Blocks") == web["tabBlocks"]
        assert QCoreApplication.translate("ObjectEditor", "List") == web["tabList"]
    finally:
        for t in translators:
            qt_app.removeTranslator(t)
