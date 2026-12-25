"""The asset tree's category menu reads as one sentence in every language.

It used to put the ENGLISH type into a translated sentence -- "➕ Créer un nouveau Object...",
"📥 Importer Sprites..." -- (TODO.md, found 2026-12-24). Each type now has its own whole string, so
the gender can follow it (un nouvel objet, une nouvelle salle). The real context menu is opened
(its exec() is captured), with a live QTranslator. Hand-rolled offscreen QApplication.
"""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from conftest import skip_without_pyside6, dispose_qt_widget

pytestmark = skip_without_pyside6

CORE_TYPES = ("sprites", "sounds", "backgrounds", "objects", "rooms", "scripts", "fonts")

FRENCH = {
    "sprites": ["➕ Créer un nouveau sprite...", "📥 Importer des sprites..."],
    "sounds": ["➕ Créer un nouveau son...", "📥 Importer des sons..."],
    "backgrounds": ["➕ Créer un nouvel arrière-plan...", "📥 Importer des arrière-plans..."],
    "objects": ["➕ Créer un nouvel objet...", "📦 Importer un package d'objet..."],
    "rooms": ["➕ Créer une nouvelle salle...", "📦 Importer un package de salle..."],
    "scripts": ["➕ Créer un nouveau script...", "📥 Importer des scripts..."],
    "fonts": ["➕ Créer une nouvelle police...", "📥 Importer des polices..."],
}


@pytest.fixture
def lang(monkeypatch):
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    # Every core category shows, whatever edition this machine runs.
    import config.editions as editions
    real = editions.get_current_edition()
    monkeypatch.setattr(editions, "get_current_edition",
                        lambda: {**real, "hidden_asset_categories": frozenset()})
    from core.language_manager import get_language_manager
    manager = get_language_manager()
    yield manager.set_language
    manager.set_language("en")


def _menu_texts(asset_type, monkeypatch):
    """The texts of the menu a right-click on ``asset_type``'s category opens."""
    from widgets.asset_tree import asset_tree_widget as module
    from widgets.asset_tree.asset_tree_item import AssetTreeItem
    shown = []

    class CapturedMenu(module.QMenu):
        # Patching exec on the Shiboken class itself does not take (the real menu opens and the test
        # blocks); the module's QMenu name is swapped for this subclass instead.
        def exec(self, *args):
            shown.append([x.text() for x in self.actions() if x.text()])

    monkeypatch.setattr(module, "QMenu", CapturedMenu)
    tree = module.AssetTreeWidget()
    try:
        item = next(tree.topLevelItem(i) for i in range(tree.topLevelItemCount())
                    if isinstance(tree.topLevelItem(i), AssetTreeItem)
                    and tree.topLevelItem(i).asset_type == asset_type)
        monkeypatch.setattr(tree, "itemAt", lambda pos: item)
        tree.show_context_menu(tree.visualItemRect(item).center())
    finally:
        dispose_qt_widget(tree)
    assert shown, asset_type
    return shown[0]


@pytest.mark.parametrize("asset_type", CORE_TYPES)
def test_the_category_menu_is_whole_french_sentences(lang, monkeypatch, asset_type):
    lang("fr")
    texts = _menu_texts(asset_type, monkeypatch)
    for wanted in FRENCH[asset_type]:
        assert wanted in texts, texts
    english = {"Sprite", "Sound", "Background", "Object", "Room", "Script", "Font",
               "Sprites", "Sounds", "Backgrounds", "Objects", "Rooms", "Scripts", "Fonts"}
    leaked = [t for t in texts if set(t.replace("...", " ").split()) & (english - {"Sprite", "Sprites", "Scripts", "Script"})]
    assert not leaked, leaked


@pytest.mark.parametrize("asset_type", CORE_TYPES)
def test_every_language_translates_the_create_item(lang, monkeypatch, asset_type):
    from widgets.asset_tree.asset_tree_widget import AssetTreeWidget
    for code in ("de", "es", "it", "pt", "ru", "uk", "sl", "pl", "ja", "zh"):
        lang(code)
        tree = AssetTreeWidget()
        try:
            text = tree._create_new_text(asset_type)
        finally:
            dispose_qt_widget(tree)
        assert not text.startswith("➕ Create New"), (code, asset_type, text)


def test_english_stays_english(lang, monkeypatch):
    lang("en")
    assert "➕ Create New Room..." in _menu_texts("rooms", monkeypatch)
    assert "📥 Import Backgrounds..." in _menu_texts("backgrounds", monkeypatch)
