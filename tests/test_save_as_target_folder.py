"""
"Save Project As" saves under a new name, in a new folder named after it.

History: the command first wrote into whatever folder the folder picker
returned (students spread projects over a USB stick's root, 2026-10-07),
then saved a non-empty folder's ``<project name>/`` subfolder -- still the
OLD name, and the picker had no name field at all, so "save under a new
name" meant knowing to create and pick a folder first (2026-12-08).

Now SaveProjectAsDialog asks for a name and a location and the project goes
to ``<location>/<name>/`` (plan_save_as decides whether that is allowed);
the project is renamed to the new name.
"""

import json
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from core.project_manager import (
    plan_save_as, _project_folder_name, SAVE_AS_NEW, SAVE_AS_SAME,
    SAVE_AS_REPLACE, SAVE_AS_OCCUPIED, SAVE_AS_INSIDE)

REPO_ROOT = Path(__file__).resolve().parent.parent
TRANS_DIR = REPO_ROOT / "translations"


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


# --- the pure decision -----------------------------------------------------

def test_new_folder_named_after_the_project(tmp_path):
    assert plan_save_as(tmp_path, "Mon jeu v2") == (tmp_path / "Mon jeu v2", SAVE_AS_NEW)


def test_location_that_does_not_exist_yet(tmp_path):
    loc = tmp_path / "nouveau" / "dossier"
    assert plan_save_as(loc, "Jeu") == (loc / "Jeu", SAVE_AS_NEW)


def test_existing_empty_folder_is_used(tmp_path):
    (tmp_path / "Jeu").mkdir()
    assert plan_save_as(tmp_path, "Jeu") == (tmp_path / "Jeu", SAVE_AS_NEW)


def test_existing_project_must_be_confirmed(tmp_path):
    (tmp_path / "Jeu").mkdir()
    (tmp_path / "Jeu" / "project.json").write_text("{}")
    assert plan_save_as(tmp_path, "Jeu") == (tmp_path / "Jeu", SAVE_AS_REPLACE)


def test_non_project_folder_is_refused(tmp_path):
    (tmp_path / "Jeu").mkdir()
    (tmp_path / "Jeu" / "devoir.odt").write_text("x")
    assert plan_save_as(tmp_path, "Jeu") == (tmp_path / "Jeu", SAVE_AS_OCCUPIED)


def test_file_of_that_name_is_refused(tmp_path):
    (tmp_path / "Jeu").write_text("x")
    assert plan_save_as(tmp_path, "Jeu") == (tmp_path / "Jeu", SAVE_AS_OCCUPIED)


def test_same_name_same_place_is_the_current_project(tmp_path):
    current = tmp_path / "Jeu"
    current.mkdir()
    (current / "project.json").write_text("{}")
    assert plan_save_as(tmp_path, "Jeu", current) == (current, SAVE_AS_SAME)


def test_inside_the_current_project_is_refused(tmp_path):
    current = tmp_path / "Jeu"
    current.mkdir()
    assert plan_save_as(current, "Copie", current)[1] == SAVE_AS_INSIDE
    assert plan_save_as(current / "sprites", "Copie", current)[1] == SAVE_AS_INSIDE


def test_sibling_whose_name_starts_like_the_project_is_not_inside(tmp_path):
    current = tmp_path / "Jeu"
    current.mkdir()
    assert plan_save_as(tmp_path / "Jeu 2", "Copie", current)[1] == SAVE_AS_NEW


def test_folder_name_is_fat_safe(tmp_path):
    assert _project_folder_name('Jeu: "v2"?') == "Jeu_ _v2__"
    assert _project_folder_name("  ... ") == "project"
    assert _project_folder_name("Lancer de rayons — Niveau 2") == "Lancer de rayons — Niveau 2"
    assert plan_save_as(tmp_path, "a/b")[0] == tmp_path / "a_b"


# --- the dialog -------------------------------------------------------------

def _dialog(app, tmp_path, name="Mon jeu", current=None):
    from dialogs.project_dialogs import SaveProjectAsDialog
    return SaveProjectAsDialog(None, name, tmp_path, current)


def _save_button(dialog):
    from PySide6.QtWidgets import QDialogButtonBox
    return dialog.button_box.button(QDialogButtonBox.StandardButton.Save)


def test_dialog_shows_the_folder_it_will_create(app, tmp_path):
    d = _dialog(app, tmp_path)
    d.name_edit.setText("Mon jeu v2")
    assert str(tmp_path / "Mon jeu v2") in d.target_label.text()
    assert _save_button(d).isEnabled()


def test_dialog_save_disabled_without_a_name(app, tmp_path):
    d = _dialog(app, tmp_path)
    d.name_edit.setText("   ")
    assert not _save_button(d).isEnabled()
    assert d.target_label.text() == ""


def test_dialog_accepts_a_new_name(app, tmp_path):
    d = _dialog(app, tmp_path)
    d.name_edit.setText("  Mon jeu v2 ")
    d.accept_save()
    assert d.result() == d.DialogCode.Accepted
    assert d.project_name() == "Mon jeu v2"
    assert d.target() == (tmp_path / "Mon jeu v2", SAVE_AS_NEW)


def test_dialog_refuses_a_non_project_folder_and_stays_open(app, tmp_path):
    (tmp_path / "Jeu").mkdir()
    (tmp_path / "Jeu" / "autre.txt").write_text("x")
    d = _dialog(app, tmp_path, name="Jeu")
    with patch("dialogs.project_dialogs.QMessageBox") as box:
        d.accept_save()
    box.warning.assert_called_once()
    assert d.result() != d.DialogCode.Accepted
    assert d.target() == (None, None)


def test_dialog_refuses_inside_the_current_project(app, tmp_path):
    current = tmp_path / "Jeu"
    current.mkdir()
    d = _dialog(app, current, name="Copie", current=current)
    with patch("dialogs.project_dialogs.QMessageBox") as box:
        d.accept_save()
    box.warning.assert_called_once()
    assert d.target() == (None, None)


def test_dialog_declined_replace_stays_open(app, tmp_path):
    (tmp_path / "Jeu").mkdir()
    (tmp_path / "Jeu" / "project.json").write_text("{}")
    d = _dialog(app, tmp_path, name="Jeu")
    with patch("dialogs.project_dialogs.QMessageBox") as box:
        box.question.return_value = box.No
        d.accept_save()
    box.question.assert_called_once()
    assert d.target() == (None, None)


def test_dialog_accepted_replace(app, tmp_path):
    (tmp_path / "Jeu").mkdir()
    (tmp_path / "Jeu" / "project.json").write_text("{}")
    d = _dialog(app, tmp_path, name="Jeu")
    with patch("dialogs.project_dialogs.QMessageBox") as box:
        box.question.return_value = box.Yes
        d.accept_save()
    assert d.target() == (tmp_path / "Jeu", SAVE_AS_REPLACE)


# --- the IDE handler -------------------------------------------------------

def _ide(current_path, data=None):
    from core.ide._project_actions import ProjectActionsMixin

    ide = MagicMock()
    ide.current_project_data = data if data is not None else {"name": "Mon jeu"}
    ide.project_manager.current_project_data = ide.current_project_data
    ide.current_project_path = current_path
    ide._is_example_project.return_value = False
    ide.tr = lambda s: s
    ide.project_manager.save_project_as.return_value = True
    ide.project_manager.save_project.return_value = True
    return ide, ProjectActionsMixin.save_project_as


def _fake_dialog(name, target, status, accepted=True):
    dialog = MagicMock()
    dialog.exec.return_value = accepted
    dialog.project_name.return_value = name
    dialog.target.return_value = (target, status)
    return dialog


def test_ide_saves_a_renamed_copy_in_the_new_folder(tmp_path):
    current = tmp_path / "Mon jeu"
    current.mkdir()
    ide, save_as = _ide(current)
    target = tmp_path / "Mon jeu v2"
    with patch("core.ide._project_actions.SaveProjectAsDialog",
               return_value=_fake_dialog("Mon jeu v2", target, SAVE_AS_NEW)) as cls, \
         patch("core.ide._project_actions.Config"):
        assert save_as(ide) is True
    # The dialog starts from the current name, next to the current project.
    args = cls.call_args[0]
    assert args[1:] == ("Mon jeu", tmp_path, current)
    ide._flush_open_editors.assert_called_once()
    ide.project_manager.save_project_as.assert_called_once_with(target)
    assert ide.current_project_data["name"] == "Mon jeu v2"
    ide.update_window_title.assert_called()


def test_ide_cancel_changes_nothing(tmp_path):
    ide, save_as = _ide(tmp_path / "Mon jeu")
    with patch("core.ide._project_actions.SaveProjectAsDialog",
               return_value=_fake_dialog("x", None, None, accepted=False)):
        assert save_as(ide) is False
    ide.project_manager.save_project_as.assert_not_called()
    assert ide.current_project_data["name"] == "Mon jeu"


def test_ide_failed_save_restores_the_name(tmp_path):
    ide, save_as = _ide(tmp_path / "Mon jeu")
    ide.project_manager.save_project_as.return_value = False
    with patch("core.ide._project_actions.SaveProjectAsDialog",
               return_value=_fake_dialog("Autre", tmp_path / "Autre", SAVE_AS_NEW)), \
         patch("core.ide._project_actions.Config"), \
         patch("core.ide._project_actions.QMessageBox") as box:
        assert save_as(ide) is False
    box.warning.assert_called_once()
    assert ide.current_project_data["name"] == "Mon jeu"


def test_ide_same_folder_saves_in_place(tmp_path):
    current = tmp_path / "Mon jeu"
    ide, save_as = _ide(current)
    with patch("core.ide._project_actions.SaveProjectAsDialog",
               return_value=_fake_dialog("Mon jeu", current, SAVE_AS_SAME)), \
         patch("core.ide._project_actions.Config"):
        assert save_as(ide) is True
    ide.project_manager.save_project.assert_called_once()
    ide.project_manager.save_project_as.assert_not_called()


# --- end to end with a real ProjectManager ---------------------------------

def test_real_project_is_copied_and_renamed(tmp_path):
    with patch('PySide6.QtCore.QTimer'):
        from core.project_manager import ProjectManager
        pm = ProjectManager(asset_manager=MagicMock())
        pm.auto_save_timer = MagicMock()
    assert pm.create_new_project("Mon jeu", tmp_path) is True
    original = pm.current_project_path
    assert (original / "project.json").is_file()

    target, status = plan_save_as(tmp_path, "Mon jeu v2", original)
    assert status == SAVE_AS_NEW
    pm.current_project_data["name"] = "Mon jeu v2"
    assert pm.save_project_as(target) is True

    saved = json.loads((target / "project.json").read_text(encoding="utf-8"))
    assert saved["name"] == "Mon jeu v2"
    assert pm.current_project_path == target
    old = json.loads((original / "project.json").read_text(encoding="utf-8"))
    assert old["name"] == "Mon jeu"  # the original is left as it was


# --- the dialog strings are translated everywhere --------------------------

_SPLIT_LANGS = {"de", "it", "ru", "sl", "uk"}
_ALL_LANGS = ["de", "es", "fr", "it", "pt", "ru", "sl", "uk", "ja", "zh", "pl"]
_SOURCES = [
    "Save Project As",
    "Project Name:",
    "Location:",
    "Browse...",
    "Choose Project Location",
    "The project will be saved in:\n{0}",
    "Invalid Input",
    "Please enter a project name.",
    "Please choose a project location.",
    "Invalid Location",
    "A project cannot be saved inside its own folder.\n\nChoose another location.",
    "Folder Already Exists",
    "This folder already exists and is not a project:\n{0}\n\nChoose another name.",
    "Replace Project?",
    "A project already exists in:\n{0}\n\nReplace it with this project?",
]


def _qm(lang):
    name = f"pygm2_{lang}_dialogs.qm" if lang in _SPLIT_LANGS else f"pygm2_{lang}.qm"
    return TRANS_DIR / name


def test_dialog_strings_resolve_in_every_language(app):
    from PySide6.QtCore import QCoreApplication, QTranslator

    for lang in _ALL_LANGS:
        translator = QTranslator()
        assert translator.load(str(_qm(lang))), f"{lang}: .qm failed to load"
        app.installTranslator(translator)
        try:
            for source in _SOURCES:
                resolved = QCoreApplication.translate("SaveProjectAsDialog", source)
                assert resolved and resolved != source, f"{lang}: {source!r} untranslated"
                if "{0}" in source:
                    assert "{0}" in resolved, f"{lang}: placeholder lost"
        finally:
            app.removeTranslator(translator)
