"""Every sample title on the Welcome tab / examples dialog is translated in every shipped language.

widgets/examples_dialog.py shows each title of examples/index.json through
QCoreApplication.translate("WelcomeTab", title). Portuguese, Polish, Japanese and Chinese showed
most of them in English, and every language showed the Thymio activities and Sky Strike in English
(found 2026-12-25). scripts/i18n_catchup.py now counts these titles as used strings, so its
"no gap to French" check covers them too; this test pins the result with a live QTranslator.

The four network samples had FRENCH titles in index.json ("Réseau — Salle partagée", ...), so every
language, English included, showed French; they are English now and translated like the rest.
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("fr", "de", "es", "it", "pt", "ru", "uk", "sl", "pl", "ja", "zh")
SPLIT = {"de", "it", "ru", "sl", "uk"}

spec = importlib.util.spec_from_file_location("i18n_catchup_titles", ROOT / "scripts" / "i18n_catchup.py")
catchup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catchup)

TITLES = catchup.example_titles()


def _qm(lang):
    return ROOT / "translations" / (f"pygm2_{lang}_core.qm" if lang in SPLIT else f"pygm2_{lang}.qm")


def test_the_titles_are_read_from_the_manifest():
    assert "Maze — Level 3" in TITLES and "Sky Strike — Level 1" in TITLES
    assert len(TITLES) >= 30
    assert "Network — Class Quiz" in TITLES


def test_no_title_in_the_manifest_is_french():
    # The manifest is the ENGLISH text; French belongs in the catalogue.
    french = [t for t in TITLES if any(c in t for c in "éèêàçùîô") or t.startswith("Réseau")]
    assert not french, french


def test_the_catchup_tool_counts_them_as_used():
    used = catchup.code_usage()
    assert all(("WelcomeTab", t) in used for t in TITLES)


@pytest.mark.parametrize("lang", LANGS)
def test_every_title_resolves(lang):
    from PySide6.QtCore import QCoreApplication, QTranslator
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    translator = QTranslator()
    assert translator.load(str(_qm(lang)))
    app.installTranslator(translator)
    try:
        # German keeps "Level" and some titles are proper names, so a translation may equal the English
        # text; what must hold is that the .qm has an entry for every title.
        missing = [t for t in TITLES if not translator.translate("WelcomeTab", t)]
        assert not missing, missing
        assert QCoreApplication.translate("WelcomeTab", "Maze — Level 3") != "Maze — Level 3" or lang == "de"
    finally:
        app.removeTranslator(translator)
