"""The background paint editor is translated in every shipped language
(docs/BACKGROUND_EDITOR_PLAN.md U4).

tr() resolves by the RUNTIME class, so strings the background editor shares
with the sprite editor or the Tile Palette still need their own entries under
the ``BackgroundEditor`` context; without them the editor rendered in English
in every language. This builds the real editor with each language's catalogue
installed and reads the text off its widgets.

Also pins the Tile Palette's "Tile H:" (tile height), untranslated in every
language until 2026-12-11.

Hand-rolled offscreen QApplication: runs without pytest-qt.
"""

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from conftest import skip_without_pyside6, dispose_qt_widget

pytestmark = skip_without_pyside6

LANGS = ["de", "es", "fr", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh"]

# Strings only the background editor has; each must come out different
# from the English in every language.
NEW_STRINGS = [
    "Tiling",
    "Tile H:",
    "Offer this background's tiles in the Room Editor's Tile Palette",
    "The background has no image",
    "Failed to save background: {0}",
    "could not write {0}",
    "Image size: {0} × {1}",
]


@pytest.fixture(scope="module")
def _qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def language(_qapp):
    from core.language_manager import get_language_manager
    manager = get_language_manager()

    def use(lang):
        # set_language() is a no-op for the language it believes is current
        # (the machine's configured one), which would leave no catalogue
        # installed: go through English first.
        manager.set_language("en")
        manager.set_language(lang)

    yield use
    manager.set_language("en")


@pytest.mark.parametrize("lang", LANGS)
def test_new_strings_resolve(lang, language):
    from PySide6.QtCore import QCoreApplication
    language(lang)
    for src in NEW_STRINGS:
        text = QCoreApplication.translate("BackgroundEditor", src)
        assert text and text != src, (lang, src)
        for ph in ("{0}", "{1}"):
            assert (ph in src) == (ph in text), (lang, src, text)
    tile_h = QCoreApplication.translate("TilePaletteDialog", "Tile H:")
    assert tile_h != "Tile H:", lang
    assert tile_h == QCoreApplication.translate("BackgroundEditor", "Tile H:")


@pytest.mark.parametrize("lang", LANGS)
def test_editor_panel_renders_translated(lang, language, tmp_path):
    from PySide6.QtWidgets import QGroupBox, QCheckBox, QLabel
    from editors.background_editor import BackgroundEditor
    language(lang)
    editor = BackgroundEditor(str(tmp_path))
    try:
        editor.load_asset("bg", {"name": "bg", "asset_type": "background",
                                 "width": 20, "height": 10})
        english = {"Tiling", "Tilesheet grid", "Use as tileset",
                   "Tile horizontally", "Tile vertically", "Tile W:",
                   "Tile H:", "Mirror H", "Resize", "Image size: 20 × 10"}
        texts = ([w.title() for w in editor.findChildren(QGroupBox)]
                 + [w.text() for w in editor.findChildren(QCheckBox)]
                 + [w.text() for w in editor.findChildren(QLabel)]
                 + [a.text() for a in editor.toolbar.actions()])
        assert editor.image_size_label.text().endswith("20 × 10")
        left = english & set(texts)
        assert not left, (lang, sorted(left))
    finally:
        editor.is_modified = False
        dispose_qt_widget(editor)


@pytest.mark.parametrize("lang", ["en", "ja", "ru", "fr"])
def test_settings_panel_is_wide_enough_for_its_labels(lang, language,
                                                     tmp_path, _qapp):
    """The side panel has no horizontal scroll bar, so it must be at least
    as wide as its content; a fixed 260 px cut off the Japanese and Russian
    spin boxes."""
    from editors.background_editor import BackgroundEditor
    language(lang)
    editor = BackgroundEditor(str(tmp_path))
    try:
        editor.resize(1000, 700)
        editor.show()
        _qapp.processEvents()
        scroll = editor._settings_scroll
        assert scroll.viewport().width() >= (
            scroll.widget().minimumSizeHint().width())
    finally:
        editor.is_modified = False
        dispose_qt_widget(editor)
