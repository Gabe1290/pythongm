"""The labels of Qt's non-native file dialog are translated in every language.

The dialog asks for its labels with the shortcut "&" ("&Look in:",
"File &name:", "Files of &type:"); Qt's own catalogs only translate the plain
forms (German excepted), so "Look in:" and "Files of type:" showed in English
in the French "Save Project As" folder picker -- and in every other language
(2026-12-08). core/qt_standard_strings.py now supplies the "&" forms.

Builds the real dialog (folder mode, as Browse / Open Project use it, and
file mode) through LanguageManager.install_qt_standard_translators, exactly as
the IDE does at startup.
"""

import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

LANGS = ["de", "es", "fr", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh"]
ENGLISH = {"&Look in:", "Look in:", "File &name:", "File name:",
           "Files of &type:", "Files of type:", "Directory:"}


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def _labels(app, folder_mode):
    from PySide6.QtWidgets import QFileDialog, QLabel
    dialog = QFileDialog(None)
    dialog.setOption(QFileDialog.Option.DontUseNativeDialog)
    if folder_mode:
        dialog.setFileMode(QFileDialog.FileMode.Directory)
        dialog.setOption(QFileDialog.Option.ShowDirsOnly)
    dialog.show()
    app.processEvents()
    try:
        return [label.text() for label in dialog.findChildren(QLabel)
                if label.text()]
    finally:
        dialog.close()
        dialog.deleteLater()


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("folder_mode", [True, False], ids=["folder", "file"])
def test_file_dialog_labels_are_translated(app, lang, folder_mode):
    from core.language_manager import get_language_manager

    manager = get_language_manager()
    manager.install_qt_standard_translators(app, lang)
    try:
        labels = _labels(app, folder_mode)
    finally:
        manager.install_qt_standard_translators(app, "en")
    assert len(labels) >= 2, labels
    english = [t for t in labels if t in ENGLISH]
    assert not english, f"{lang}: still English: {english}"
    # Each label keeps exactly one shortcut marker.
    for text in labels:
        assert text.count("&") <= 1, text


def test_every_language_has_the_shortcut_forms():
    from core.qt_standard_strings import _STRINGS
    for source in ("&Look in:", "File &name:", "Files of &type:"):
        for lang in LANGS:
            if lang == "de":
                continue  # qtbase_de translates these itself
            text = _STRINGS[source].get(lang)
            assert text and text.count("&") == 1, (source, lang, text)
