"""U8 of docs/AUTO_UPDATE_PLAN.md: the Install button, progress dialog,
cancel and error messages.

A real PyGameMakerIDE offscreen (Config.save stubbed) and a real local HTTP
server standing in for GitHub. IN_PLACE_UPDATES is on since U10; the tests
set it explicitly either way.
"""

import datetime
import hashlib
import http.server
import json
import os
import threading
import time
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from core.ide import _updates  # noqa: E402
from core.updates import checker, installer, version_check  # noqa: E402
from utils.config import Config  # noqa: E402

UTC = datetime.timezone.utc
EXE = os.urandom(300 * 1024 + 7)
SLOW_STEP = 16 * 1024


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        name = self.path.strip("/")
        if name == "500":
            self.send_response(500)
            self.end_headers()
            return
        body = EXE if name in ("exe", "slow") else EXE[:-1] + b"!"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            if name == "slow":
                for i in range(0, len(body), SLOW_STEP):
                    self.wfile.write(body[i:i + SLOW_STEP])
                    self.wfile.flush()
                    time.sleep(0.05)
            else:
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass


@pytest.fixture(scope="module")
def base():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/"
    srv.shutdown()
    srv.server_close()


@pytest.fixture(scope="module")
def ide():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    with patch.object(Config, "save", return_value=True):
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
        window._test_app = app
        yield window
        window.close()


def _manifest():
    published = (datetime.datetime.now(UTC) - datetime.timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw = {"schema": 1, "version": "99.0.0", "published": published,
           "notes_url": "https://github.com/Gabe1290/pythongm/releases/tag/v99.0.0",
           "assets": {"windows": {"file": "PyGameMaker.exe", "size": len(EXE),
                                  "sha256": hashlib.sha256(EXE).hexdigest()}}}
    return version_check.parse_manifest(json.dumps(raw))


@pytest.fixture
def setup(ide, base, tmp_path, monkeypatch):
    """Switch Level 2 on, as a frozen Windows build installed in tmp_path."""
    monkeypatch.setattr(_updates, "IN_PLACE_UPDATES", True)
    monkeypatch.setattr(checker, "is_frozen", lambda: True)
    monkeypatch.setattr(version_check, "platform_key", lambda *a: "windows")
    monkeypatch.setattr(installer, "install_dir", lambda *a: tmp_path)
    route = {"name": "exe"}
    monkeypatch.setattr(checker, "asset_download_url", lambda m, k, env=None: base + route["name"])
    warnings = []
    from PySide6.QtWidgets import QMessageBox
    monkeypatch.setattr(QMessageBox, "warning", lambda parent, title, text, *a, **k: warnings.append(text))
    # U8 ends at the hand-off to U9 (self-test + swap, tests/test_update_swap_ui.py):
    # record it instead of running a self-test of these random test bytes.
    monkeypatch.setattr(ide, "_update_after_download",
                        lambda path: setattr(ide, "_update_downloaded_path", path))
    ide.update_notice_bar.hide()
    yield {"route": route, "dir": tmp_path, "warnings": warnings}
    if ide._update_worker is not None:
        ide._update_worker.cancel()
        # Fail HERE if a download outlives its test: left running, it makes
        # the next test's Install click a silent no-op (a second click while
        # downloading is ignored) and that test fails for the wrong reason.
        assert _wait(ide, lambda: not ide._update_worker.is_running()), "download thread still running"
        assert _wait(ide, lambda: ide._update_progress is None), "its finished signal was never handled"
    ide._update_downloaded_path = None


def _state(ide):
    """What the IDE's download looked like, for a failure message."""
    worker = ide._update_worker
    return (f"worker running={worker.is_running() if worker else None}, "
            f"progress dialog={ide._update_progress is not None}, "
            f"install button enabled={ide.update_notice_bar.install_button.isEnabled()}")


# 30 s, not 10: a loaded CI runner (four pytest processes at once) once took
# longer than 10 s to deliver a damaged download's warning (2026-12-25). A
# passing wait returns as soon as its condition holds, so this costs nothing.
def _wait(ide, done, timeout=30.0):
    end = time.monotonic() + timeout
    while not done() and time.monotonic() < end:
        ide._test_app.processEvents()
        time.sleep(0.01)
    return done()


def _offer(ide):
    ide._on_update_check_finished(_manifest(), False)


# --- which button ----------------------------------------------------------

def test_switched_off_shows_download(ide, setup, monkeypatch):
    monkeypatch.setattr(_updates, "IN_PLACE_UPDATES", False)
    _offer(ide)
    bar = ide.update_notice_bar
    assert bar.install_button.isHidden() and not bar.download_button.isHidden()


def test_shipped_default_is_on():
    """Switched on in U10 (download, self-test, swap and restart all exist).
    Read from the source: reloading the module would make a second mixin."""
    import ast
    tree = ast.parse(open(_updates.__file__, encoding="utf-8").read())
    values = [n.value.value for n in tree.body if isinstance(n, ast.Assign)
              and any(getattr(t, "id", "") == "IN_PLACE_UPDATES" for t in n.targets)]
    assert values == [True]


def test_install_offered_when_possible(ide, setup):
    _offer(ide)
    bar = ide.update_notice_bar
    assert not bar.install_button.isHidden() and bar.download_button.isHidden()
    assert bar.install_button.text() == "Install"


def test_read_only_folder_keeps_download_and_says_why(ide, setup):
    setup["dir"].chmod(0o555)
    try:
        if os.access(setup["dir"], os.W_OK):
            pytest.skip("permissions not enforced here (root / Windows)")
        _offer(ide)
    finally:
        setup["dir"].chmod(0o755)
    bar = ide.update_notice_bar
    assert bar.install_button.isHidden() and not bar.download_button.isHidden()
    assert "read-only" in bar.download_button.toolTip()


def test_macos_keeps_download_without_reason(ide, setup, monkeypatch):
    monkeypatch.setattr(version_check, "platform_key", lambda *a: "macos-arm")
    _offer(ide)
    bar = ide.update_notice_bar
    assert bar.install_button.isHidden() and bar.download_button.toolTip() == ""


# --- the install flow -------------------------------------------------------

def test_install_downloads_and_verifies(ide, setup):
    _offer(ide)
    ide.update_notice_bar.install_button.click()
    dialog = ide._update_progress
    assert dialog is not None and dialog.isVisible()
    assert "99.0.0" in dialog.labelText()
    assert not ide.update_notice_bar.install_button.isEnabled()      # busy
    assert _wait(ide, lambda: ide._update_downloaded_path is not None)
    path = ide._update_downloaded_path
    assert path == setup["dir"] / "PyGameMaker.download.exe"
    assert path.read_bytes() == EXE
    assert ide._update_progress is None
    assert ide.update_notice_bar.install_button.isEnabled()
    assert setup["warnings"] == []


def test_second_click_while_downloading_is_ignored(ide, setup):
    setup["route"]["name"] = "slow"
    _offer(ide)
    ide.update_notice_bar.install_button.click()
    first = ide._update_worker
    ide._update_install()
    assert ide._update_worker is first


@pytest.mark.parametrize("route, needle", [("tampered", "damaged"), ("500", "download failed")])
def test_errors_are_explained_and_leave_nothing(ide, setup, route, needle):
    setup["route"]["name"] = route
    _offer(ide)
    before = ide._update_worker
    ide.update_notice_bar.install_button.click()
    assert ide._update_worker is not before, "the Install click started no download: " + _state(ide)
    assert _wait(ide, lambda: setup["warnings"]), "no warning shown: " + _state(ide)
    assert needle in setup["warnings"][0]
    assert ide._update_downloaded_path is None and ide._update_progress is None
    assert list(setup["dir"].iterdir()) == []


def test_cancel(ide, setup):
    setup["route"]["name"] = "slow"
    _offer(ide)
    ide.update_notice_bar.install_button.click()
    progressed = _wait(ide, lambda: ide._update_progress is not None and ide._update_progress.value() > 0)
    assert progressed
    from PySide6.QtWidgets import QPushButton
    ide._update_progress.findChild(QPushButton).click()      # what the user does
    assert _wait(ide, lambda: not ide._update_worker.is_running())
    ide._test_app.processEvents()
    assert ide._update_progress is None
    assert setup["warnings"] == [] and ide._update_downloaded_path is None
    assert "cancel" in ide.status_label.text().lower()
    assert list(setup["dir"].iterdir()) == []


def test_closing_the_dialog_cancels_too(ide, setup):
    setup["route"]["name"] = "slow"
    _offer(ide)
    ide.update_notice_bar.install_button.click()
    assert _wait(ide, lambda: ide._update_progress is not None and ide._update_progress.value() > 0)
    ide._update_progress.close()                                # the window's X
    assert _wait(ide, lambda: not ide._update_worker.is_running())
    ide._test_app.processEvents()
    assert ide._update_downloaded_path is None and list(setup["dir"].iterdir()) == []


def test_signals_from_an_abandoned_download_are_ignored(ide, setup):
    _offer(ide)
    ide.update_notice_bar.install_button.click()
    current = ide._update_worker
    dialog = ide._update_progress
    from core.updates.download_worker import DownloadWorker
    stale = DownloadWorker(ide)
    stale.finished.connect(ide._on_update_download_finished)
    stale.progress.connect(ide._on_update_download_progress)
    stale.progress.emit(1, 1)
    stale.finished.emit(None, installer.InstallError("network"))
    ide._test_app.processEvents()
    assert ide._update_progress is dialog and dialog.value() < 1000
    assert setup["warnings"] == []
    assert _wait(ide, lambda: ide._update_downloaded_path is not None)
    assert ide._update_worker is current


@pytest.mark.parametrize("code, needle", [
    ("network", "internet"), ("hash_mismatch", "damaged"), ("size_mismatch", "damaged"),
    ("too_large", "damaged"), ("bad_archive", "damaged"), ("not_writable", "Download"),
    ("unsupported_platform", "unsupported_platform"),
])
def test_error_messages(ide, code, needle):
    assert needle in ide._update_error_message(installer.InstallError(code))


# --- translations -----------------------------------------------------------

LANGS = ("fr", "de", "es", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh")
STRINGS = [
    ("PyGameMakerIDE", "Downloading PyGameMaker {0}..."),
    ("PyGameMakerIDE", "Update PyGameMaker"),
    ("PyGameMakerIDE", "The download failed. Check the internet connection and try again."),
    ("PyGameMakerIDE", "PyGameMaker {0} downloaded and verified."),
    ("UpdateNoticeBar", "Install"),
    ("UpdateNoticeBar", "PyGameMaker can't replace itself here (its folder is read-only): "
                        "download the new version instead."),
]


@pytest.mark.parametrize("lang", LANGS)
def test_translated(ide, lang):
    from pathlib import Path
    from PySide6.QtCore import QCoreApplication, QTranslator
    tdir = Path(__file__).resolve().parents[1] / "translations"
    ts = []
    for qm in sorted(tdir.glob(f"pygm2_{lang}*.qm")):
        t = QTranslator()
        assert t.load(str(qm))
        QCoreApplication.installTranslator(t)
        ts.append(t)
    try:
        for ctx, src in STRINGS:
            out = QCoreApplication.translate(ctx, src)
            assert out and out != src, (lang, ctx, src)
            assert ("{0}" in src) == ("{0}" in out)
    finally:
        for t in ts:
            QCoreApplication.removeTranslator(t)


def test_worker_runs_one_download_at_a_time(ide, setup):
    from core.updates.download_worker import DownloadWorker
    setup["route"]["name"] = "slow"
    w = DownloadWorker(ide)
    done = []
    w.finished.connect(lambda p, e: done.append((p, e)))
    assert w.start(_manifest(), "windows", setup["dir"], frozen=True) is True
    assert w.start(_manifest(), "windows", setup["dir"], frozen=True) is False
    w.cancel()
    assert _wait(ide, lambda: done)
    assert done[0][1].code == "cancelled"
