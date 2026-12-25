"""The mouse event picker and the events tree show mouse events in the interface language.

They used to show the English ``display_name`` / ``description`` / category of
``events/mouse_events_complete.py`` in every language (TODO.md, found 2026-12-24), and the tree kept
the English name the project stored when the event was added. The names now come from
``config/ui_names`` (``core.mouse_event``, ``core.mouse_event_description``, ``core.mouse_category``),
keyed by the event key. A real offscreen QApplication, no pytest-qt.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from conftest import skip_without_pyside6, dispose_qt_widget  # noqa: E402
from config.ui_names import LANGUAGES, language_table  # noqa: E402
from events.event_types import get_mouse_events_for_selector  # noqa: E402
from events.mouse_events_complete import (  # noqa: E402
    canonical_mouse_event_key, get_all_mouse_events, mouse_event_by_key, picker_event_key)

PICKER_KEYS = [picker_event_key(e) for e in get_all_mouse_events()]
CATEGORIES = [c for c, events in get_mouse_events_for_selector().items() if events]


@pytest.mark.parametrize("lang", LANGUAGES)
def test_every_language_names_every_picker_event(lang):
    table = language_table(lang)
    for kind, wanted in (("core.mouse_event", PICKER_KEYS), ("core.mouse_event_description", PICKER_KEYS),
                         ("core.mouse_category", CATEGORIES)):
        entries = table.get(kind, {})
        missing = [k for k in wanted if not entries.get(k)]
        assert not missing, (lang, kind, missing)
        stale = sorted(set(entries) - set(wanted))
        assert not stale, (lang, kind, stale)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_no_entry_is_left_in_english(lang):
    english = {picker_event_key(e): e for e in get_all_mouse_events()}
    table = language_table(lang)
    same = [k for k, text in table["core.mouse_event_description"].items()
            if text == english[k]["description"]]
    same += [k for k, text in table["core.mouse_event"].items() if text == english[k]["display_name"]]
    assert not same, (lang, same)


def test_a_key_written_another_way_finds_the_picker_event():
    assert canonical_mouse_event_key("mouse_global_left_press") == "mouse_left_global_press"
    assert canonical_mouse_event_key("mouse_wheel_up") == "mouse_wheel_up_wheel"
    assert canonical_mouse_event_key("mouse_left_press") == "mouse_left_press"
    assert canonical_mouse_event_key("not_a_mouse_key") == "not_a_mouse_key"
    assert mouse_event_by_key("mouse_global_right_release")["display_name"] == "Global Mouse <Right Released>"



@pytest.fixture
def lang():
    """The IDE switched to a language; English afterwards."""
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from core.language_manager import get_language_manager
    manager = get_language_manager()
    yield manager.set_language
    manager.set_language("en")
    from core.ui_names import clear_ui_translations
    clear_ui_translations()


@skip_without_pyside6
def test_the_picker_shows_french(lang):
    from dialogs.mouse_event_selector_dialog import MouseEventSelectorDialog
    lang("fr")
    dialog = MouseEventSelectorDialog()
    try:
        tabs = [dialog.tab_widget.tabText(i) for i in range(dialog.tab_widget.count())]
        assert tabs[0] == "Boutons de la souris (10)", tabs
        assert any(t.startswith("Souris globale") for t in tabs), tabs
        first = dialog.list_widgets["Mouse Buttons"].item(0).text()
        assert "Souris <bouton gauche>" in first and "Bouton gauche appuyé sur l'instance" in first, first
        # A search in French finds the French events; what is picked is still the event data.
        dialog.search_box.setText("molette")
        wheel = dialog.list_widgets["Mouse Wheel"]
        assert not any(wheel.item(i).isHidden() for i in range(wheel.count()))
        buttons = dialog.list_widgets["Mouse Buttons"]
        assert all(buttons.item(i).isHidden() for i in range(buttons.count()))
        assert wheel.item(0).data(256)["event_type"] == "wheel"
    finally:
        dispose_qt_widget(dialog)


@skip_without_pyside6
def test_the_picker_stays_english_in_english(lang):
    from dialogs.mouse_event_selector_dialog import MouseEventSelectorDialog
    lang("en")
    dialog = MouseEventSelectorDialog()
    try:
        assert dialog.tab_widget.tabText(0) == "Mouse Buttons (10)"
        first = dialog.list_widgets["Mouse Buttons"].item(0).text()
        assert "Mouse <Left Button>" in first and "Left button pressed over the instance" in first
    finally:
        dispose_qt_widget(dialog)


@skip_without_pyside6
def test_the_tree_translates_a_stored_english_name_and_a_hand_written_key(lang):
    from editors.object_editor.events import ObjectEventsPanel
    lang("de")
    panel = ObjectEventsPanel()
    try:
        panel.current_events_data = {
            # As the picker saves it: the English name is in the project.
            "mouse_left_press": {"actions": [], "mouse_event": mouse_event_by_key("mouse_left_press")},
            # As the examples write it: no stored data, another spelling of the key.
            "mouse_global_left_press": {"actions": []},
        }
        panel.refresh_events_display()
        texts = [panel.events_tree.topLevelItem(i).text(0)
                 for i in range(panel.events_tree.topLevelItemCount())]
        assert any("Maus <Linke Taste>" in t and "Globale" not in t for t in texts), texts
        assert any("Globale Maus <Linke Taste>" in t for t in texts), texts
    finally:
        dispose_qt_widget(panel)
