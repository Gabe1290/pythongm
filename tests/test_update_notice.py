"""U4 of docs/AUTO_UPDATE_PLAN.md: the update notice bar, Help -> Check for
Updates, and the Preferences checkbox.

A real PyGameMakerIDE on a hand-rolled offscreen QApplication (no pytest-qt).
Config.save is stubbed for the whole module, so nothing here can write the
user's real ~/.pygamemaker/config.json.
"""

import datetime
import json
import os
import time
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from core.updates import checker, version_check  # noqa: E402
from utils.config import Config  # noqa: E402

UTC = datetime.timezone.utc
SHA = "ef" * 32


def _manifest(version="99.0.0", age=datetime.timedelta(days=3)):
    published = (datetime.datetime.now(UTC) - age).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw = {
        "schema": 1, "version": version, "published": published,
        "notes_url": f"https://github.com/Gabe1290/pythongm/releases/tag/v{version}",
        "assets": {
            "windows": {"file": "PyGameMaker.exe", "size": 10, "sha256": SHA},
            "linux-x86_64": {"file": "PyGameMaker-Linux.tar.gz", "size": 10, "sha256": SHA,
                             "member": "PyGameMaker"},
        },
    }
    return raw


def _parsed(**kw):
    return version_check.parse_manifest(json.dumps(_manifest(**kw)))


@pytest.fixture(scope="module")
def ide():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    saved = {k: Config.get(k) for k in ("update_skipped_version", "update_check_enabled")}
    with patch.object(Config, "save", return_value=True):
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
        window._test_app = app
        yield window
        window.close()
        for k, v in saved.items():
            if v is None:
                Config._config_data.pop(k, None)
            else:
                Config.set(k, v)


@pytest.fixture(autouse=True)
def _reset(ide):
    ide.update_notice_bar.hide()
    ide._update_manifest = None
    Config._config_data.pop("update_skipped_version", None)
    yield


@pytest.fixture
def opened(ide, monkeypatch):
    urls = []
    monkeypatch.setattr(ide, "_open_update_url", urls.append)
    return urls


@pytest.fixture
def boxes(monkeypatch):
    shown = []
    from PySide6.QtWidgets import QMessageBox
    monkeypatch.setattr(QMessageBox, "information",
                        lambda parent, title, text, *a, **k: shown.append(text))
    return shown


# --- structure ------------------------------------------------------------

def test_bar_is_hidden_at_the_top_of_the_window(ide):
    layout = ide.centralWidget().layout()
    assert layout.itemAt(0).widget() is ide.update_notice_bar
    assert ide.update_notice_bar.isHidden()


def test_help_menu_has_check_for_updates(ide):
    names = [a.objectName() for a in ide._extension_menus["help"].actions()]
    assert "check_for_updates" in names
    assert names.index("check_for_updates") < names.index("about")


def test_automatic_check_is_scheduled_but_off_in_a_source_checkout(ide):
    # not frozen -> start_automatic declines (D2)
    assert ide.update_checker.start_automatic() is False


# --- what the result does -------------------------------------------------

def test_newer_release_shows_the_bar(ide, boxes):
    ide._on_update_check_finished(_parsed(), False)
    bar = ide.update_notice_bar
    assert not bar.isHidden()
    assert "99.0.0" in bar.message.text()
    assert boxes == []


def test_inside_grace_period_automatic_waits_manual_shows(ide, boxes):
    m = _parsed(age=datetime.timedelta(hours=1))
    ide._on_update_check_finished(m, False)
    assert ide.update_notice_bar.isHidden() and boxes == []
    ide._on_update_check_finished(m, True)
    assert not ide.update_notice_bar.isHidden()


def test_skipped_version_hidden_automatically_but_not_manually(ide, boxes):
    Config.set("update_skipped_version", "99.0.0")
    ide._on_update_check_finished(_parsed(), False)
    assert ide.update_notice_bar.isHidden()
    ide._on_update_check_finished(_parsed(), True)
    assert not ide.update_notice_bar.isHidden()


def test_automatic_failure_is_silent(ide, boxes):
    ide._on_update_check_finished(None, False)
    ide._on_update_check_finished(_parsed(version="0.0.1"), False)
    assert ide.update_notice_bar.isHidden() and boxes == []


def test_manual_failure_says_so(ide, boxes):
    ide._on_update_check_finished(None, True)
    assert len(boxes) == 1 and "GitHub" in boxes[0]
    assert ide.update_notice_bar.isHidden()


def test_manual_up_to_date_says_so(ide, boxes):
    ide._on_update_check_finished(_parsed(version="0.0.1"), True)
    assert len(boxes) == 1 and checker.current_version() in boxes[0]
    assert ide.update_notice_bar.isHidden()


# --- buttons --------------------------------------------------------------

def test_whats_new_opens_notes(ide, opened):
    ide._on_update_check_finished(_parsed(), False)
    ide.update_notice_bar.whats_new_button.click()
    assert opened == ["https://github.com/Gabe1290/pythongm/releases/tag/v99.0.0"]


@pytest.mark.parametrize("frozen, key, expected", [
    (True, "linux-x86_64",
     "https://github.com/Gabe1290/pythongm/releases/download/v99.0.0/PyGameMaker-Linux.tar.gz"),
    (True, "windows", "https://github.com/Gabe1290/pythongm/releases/download/v99.0.0/PyGameMaker.exe"),
    (True, "macos-arm", version_check.RELEASES_URL),        # no asset in this manifest
    (True, None, version_check.RELEASES_URL),
    (False, "linux-x86_64", version_check.RELEASES_URL),    # source checkout
])
def test_download(ide, opened, monkeypatch, frozen, key, expected):
    monkeypatch.delenv(checker.ENV_URL, raising=False)
    monkeypatch.setattr(checker, "is_frozen", lambda: frozen)
    monkeypatch.setattr(version_check, "platform_key", lambda *a: key)
    ide._on_update_check_finished(_parsed(), False)
    ide.update_notice_bar.download_button.click()
    assert opened == [expected]


def test_download_follows_a_rehearsal_manifest(ide, opened, monkeypatch, tmp_path):
    """U12: with PYGM_UPDATE_MANIFEST_URL set, the file next to that latest.json."""
    monkeypatch.setenv(checker.ENV_URL, (tmp_path / "latest.json").as_uri())
    monkeypatch.setattr(checker, "is_frozen", lambda: True)
    monkeypatch.setattr(version_check, "platform_key", lambda *a: "linux-x86_64")
    ide._on_update_check_finished(_parsed(), False)
    ide.update_notice_bar.download_button.click()
    assert opened == [(tmp_path / "PyGameMaker-Linux.tar.gz").as_uri()]


def test_later_hides_without_remembering(ide):
    ide._on_update_check_finished(_parsed(), False)
    ide.update_notice_bar.later_button.click()
    assert ide.update_notice_bar.isHidden()
    assert Config.get("update_skipped_version") is None
    ide._on_update_check_finished(_parsed(), False)       # next check: back
    assert not ide.update_notice_bar.isHidden()


def test_skip_remembers_the_version(ide):
    ide._on_update_check_finished(_parsed(), False)
    with patch.object(Config, "save", return_value=True) as save:
        ide.update_notice_bar.skip_button.click()
    assert ide.update_notice_bar.isHidden()
    assert Config.get("update_skipped_version") == "99.0.0" and save.called
    ide._on_update_check_finished(_parsed(), False)
    assert ide.update_notice_bar.isHidden()
    # a later release is offered again
    ide._on_update_check_finished(_parsed(version="99.1.0"), False)
    assert not ide.update_notice_bar.isHidden()


# --- end to end: menu -> thread -> signal -> bar --------------------------

def test_manual_check_end_to_end(ide, tmp_path, boxes):
    path = tmp_path / "latest.json"
    path.write_text(json.dumps(_manifest(version="98.0.0")))
    ide.update_checker._url = path.as_uri()
    try:
        ide.check_for_updates()
        end = time.monotonic() + 5
        while ide.update_notice_bar.isHidden() and time.monotonic() < end:
            ide._test_app.processEvents()
            time.sleep(0.01)
    finally:
        ide.update_checker._url = None
    assert not ide.update_notice_bar.isHidden()
    assert "98.0.0" in ide.update_notice_bar.message.text()


def test_setup_never_breaks_startup():
    from core.ide._updates import UpdatesMixin

    class Broken(UpdatesMixin):
        def centralWidget(self):
            raise RuntimeError("no central widget")

    with patch.object(checker, "UpdateChecker", side_effect=RuntimeError("boom")):
        Broken()._setup_update_check()          # must not raise


# --- Preferences ----------------------------------------------------------

@pytest.mark.parametrize("stored, checked", [(None, True), (True, True), (False, False)])
def test_preferences_checkbox_loads(ide, stored, checked):
    from dialogs.preferences_dialog import PreferencesDialog
    if stored is None:
        Config._config_data.pop("update_check_enabled", None)
    else:
        Config.set("update_check_enabled", stored)
    dlg = PreferencesDialog(ide)
    try:
        assert dlg.check_updates_at_startup.isChecked() is checked
    finally:
        dlg.deleteLater()


@pytest.mark.parametrize("checked", [False, True])
def test_preferences_checkbox_saves(ide, boxes, checked):
    from dialogs.preferences_dialog import PreferencesDialog
    Config.set("update_check_enabled", not checked)
    dlg = PreferencesDialog(ide)
    try:
        dlg.check_updates_at_startup.setChecked(checked)
        with patch.object(Config, "save", return_value=True):
            dlg.apply_settings()
        assert Config.get("update_check_enabled") is checked
        # and the checker honours it
        reason = checker.disabled_reason(Config.get, env={}, exe_dir="")
        assert (reason == "preference") is (not checked)
    finally:
        dlg.deleteLater()


# --- every shipped language resolves the new strings at runtime ------------

LANGS = ("fr", "de", "es", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh")
STRINGS = [
    ("PyGameMakerIDE", "Check for &Updates..."),
    ("PyGameMakerIDE", "You have the latest version (PyGameMaker {0})."),
    ("PyGameMakerIDE", "Couldn't reach GitHub to check for updates.\n\nCheck the internet connection and try again later."),
    ("UpdateNoticeBar", "PyGameMaker {0} is available."),
    ("UpdateNoticeBar", "Skip this version"),
    ("PreferencesDialog", "Check for updates at startup"),
]


@pytest.mark.parametrize("lang", LANGS)
def test_strings_translated_in_every_language(ide, lang):
    from pathlib import Path
    from PySide6.QtCore import QCoreApplication, QTranslator
    tdir = Path(__file__).resolve().parents[1] / "translations"
    translators = []
    for qm in sorted(tdir.glob(f"pygm2_{lang}*.qm")):
        t = QTranslator()
        assert t.load(str(qm))
        QCoreApplication.installTranslator(t)
        translators.append(t)
    try:
        for ctx, src in STRINGS:
            out = QCoreApplication.translate(ctx, src)
            assert out and out != src, (lang, ctx, src)
            if "{0}" in src:
                assert "{0}" in out
    finally:
        for t in translators:
            QCoreApplication.removeTranslator(t)


def test_french_bar_text(ide):
    from pathlib import Path
    from PySide6.QtCore import QCoreApplication, QTranslator
    from core.updates.notice_bar import UpdateNoticeBar
    t = QTranslator()
    assert t.load(str(Path(__file__).resolve().parents[1] / "translations" / "pygm2_fr.qm"))
    QCoreApplication.installTranslator(t)
    try:
        bar = UpdateNoticeBar()
        bar.show_version("1.7.0")
        assert bar.message.text() == "PyGameMaker 1.7.0 est disponible."
        assert bar.download_button.text() == "Télécharger"
        assert bar.skip_button.text() == "Ignorer cette version"
    finally:
        QCoreApplication.removeTranslator(t)
