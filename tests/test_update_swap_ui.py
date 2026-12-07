"""U9 of docs/AUTO_UPDATE_PLAN.md, IDE side: after the download, self-test
the new build, then swap it in.

End to end on Linux: a local server serves a real Linux release tarball whose
single member is a small stub "PyGameMaker" that answers --pygm-self-test;
Install downloads, verifies, unpacks, self-tests (a real subprocess) and
swaps it for a fake current executable in a temp folder. A real IDE runs
offscreen with Config.save stubbed; the state file goes to a temp path.
"""

import datetime
import hashlib
import http.server
import io
import json
import os
import sys
import tarfile
import threading
import time
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from core.ide import _updates  # noqa: E402
from core.updates import checker, installer, swap, version_check  # noqa: E402
from utils.config import Config  # noqa: E402

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="shebang stub executables")

UTC = datetime.timezone.utc


def _stub_bytes(version):
    return (f"#!{sys.executable}\nimport sys\n"
            "if sys.argv[1:2] == ['--pygm-self-test']:\n"
            f"    open(sys.argv[2], 'w').write('PYGM_SELF_TEST_OK {version}\\n')\n").encode()


def _tarball(member_bytes):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        info = tarfile.TarInfo("PyGameMaker")
        info.size = len(member_bytes)
        info.mode = 0o644
        tar.addfile(info, io.BytesIO(member_bytes))
    return buf.getvalue()


BODIES = {
    "good": _tarball(_stub_bytes("99.0.0")),
    "wrongversion": _tarball(_stub_bytes("98.0.0")),         # says OK, but for another version
}


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        body = BODIES[self.path.strip("/")]
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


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


def _manifest(route):
    body = BODIES[route]
    published = (datetime.datetime.now(UTC) - datetime.timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return version_check.parse_manifest(json.dumps({
        "schema": 1, "version": "99.0.0", "published": published,
        "notes_url": "https://github.com/Gabe1290/pythongm/releases/tag/v99.0.0",
        "assets": {"linux-x86_64": {"file": "PyGameMaker-Linux.tar.gz", "size": len(body),
                                    "sha256": hashlib.sha256(body).hexdigest(),
                                    "member": "PyGameMaker"}}}))


@pytest.fixture
def env(ide, base, tmp_path, monkeypatch):
    install = tmp_path / "install"
    install.mkdir()
    current = install / "PyGameMaker"
    current.write_bytes(b"THE CURRENT BUILD")
    current.chmod(0o755)
    state = tmp_path / "state" / "update_state.json"
    route = {"name": "good"}
    monkeypatch.setattr(_updates, "IN_PLACE_UPDATES", True)
    monkeypatch.setattr(checker, "is_frozen", lambda: True)
    monkeypatch.setattr(version_check, "platform_key", lambda *a: "linux-x86_64")
    monkeypatch.setattr(installer, "install_dir", lambda *a: install)
    monkeypatch.setattr(checker, "asset_download_url", lambda m, k, env=None: base + route["name"])
    monkeypatch.setattr(ide, "_update_current_executable", lambda: current)
    monkeypatch.setattr(swap, "state_path", lambda: state)
    shown = {"warning": [], "information": []}
    from PySide6.QtWidgets import QMessageBox
    for kind in shown:
        monkeypatch.setattr(QMessageBox, kind,
                            lambda parent, title, text, *a, _k=kind, **kw: shown[_k].append(text))
    # The restart question (U10, tests/test_update_restart.py): answer "Later".
    monkeypatch.setattr(ide, "_update_ask_restart",
                        lambda version: shown["information"].append(f"installed {version}") or False)
    ide.update_notice_bar.hide()
    yield {"route": route, "install": install, "current": current, "state": state, "shown": shown}
    _wait(ide, lambda: ide._update_progress is None)


def _wait(ide, done, timeout=20.0):
    end = time.monotonic() + timeout
    while not done() and time.monotonic() < end:
        ide._test_app.processEvents()
        time.sleep(0.01)
    return done()


def _install(ide, env, route):
    env["route"]["name"] = route
    ide._on_update_check_finished(_manifest(route), False)
    assert not ide.update_notice_bar.install_button.isHidden()
    ide.update_notice_bar.install_button.click()
    assert _wait(ide, lambda: env["shown"]["warning"] or env["shown"]["information"])
    _wait(ide, lambda: ide._update_progress is None)


def test_install_end_to_end(ide, env):
    _install(ide, env, "good")
    shown = env["shown"]
    assert shown["warning"] == [] and "99.0.0" in shown["information"][0]
    current = env["current"]
    assert current.read_bytes() == _stub_bytes("99.0.0")          # the new build is in place
    assert os.access(current, os.X_OK)
    old = env["install"] / "PyGameMaker.old"
    assert old.read_bytes() == b"THE CURRENT BUILD"                # the previous one kept (D6)
    assert sorted(p.name for p in env["install"].iterdir()) == ["PyGameMaker", "PyGameMaker.old"]
    state = swap.read_state(env["state"])
    assert state["pending_verify"] == "99.0.0"
    assert state["previous_version"] == checker.current_version()
    assert state["old_path"] == str(old)
    assert ide.update_notice_bar.isHidden()
    assert ide.update_notice_bar.install_button.isEnabled()


def test_self_test_failure_keeps_the_current_build(ide, env):
    _install(ide, env, "wrongversion")
    shown = env["shown"]
    assert shown["information"] == [] and "self-check" in shown["warning"][0]
    assert "98.0.0" in shown["warning"][0]                          # the detail says why
    assert env["current"].read_bytes() == b"THE CURRENT BUILD"
    assert sorted(p.name for p in env["install"].iterdir()) == ["PyGameMaker"]   # download discarded
    assert swap.read_state(env["state"]) is None
    assert not ide.update_notice_bar.isHidden()                     # can try again later


def test_swap_failure_keeps_the_current_build(ide, env, monkeypatch):
    def broken(*a, **k):
        raise swap.SwapError("disk full")
    monkeypatch.setattr(swap, "swap", broken)
    _install(ide, env, "good")
    shown = env["shown"]
    assert shown["information"] == [] and "disk full" in shown["warning"][0]
    assert env["current"].read_bytes() == b"THE CURRENT BUILD"
    assert sorted(p.name for p in env["install"].iterdir()) == ["PyGameMaker"]
    assert swap.read_state(env["state"]) is None


def test_busy_while_checking(ide, env, monkeypatch):
    """The Install button stays disabled while the self-test runs, and the
    check has no Cancel (it can't be half-done)."""
    gate = threading.Event()
    real = swap.self_test

    def slow(*a, **k):
        gate.wait(10)
        return real(*a, **k)
    monkeypatch.setattr(swap, "self_test", slow)
    env["route"]["name"] = "good"
    ide._on_update_check_finished(_manifest("good"), False)
    ide.update_notice_bar.install_button.click()
    assert _wait(ide, lambda: ide._update_self_test_worker is not None
                 and ide._update_self_test_worker.is_running())
    dialog = ide._update_progress
    from PySide6.QtWidgets import QPushButton
    assert dialog is not None and dialog.findChild(QPushButton) is None
    assert not ide.update_notice_bar.install_button.isEnabled()
    gate.set()
    assert _wait(ide, lambda: env["shown"]["information"])


LANGS = ("fr", "de", "es", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh")
STRINGS = [
    "Checking the new version...",
    "The new version failed its self-check, so it was not installed. Your current version is unchanged.",
    "The new version could not be put in place.",
    "PyGameMaker {0} is installed. Restart now to use it?",
    "Restart Now",
    "Later",
    "PyGameMaker {0} will start the next time you open PyGameMaker.",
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
        for src in STRINGS:
            out = QCoreApplication.translate("PyGameMakerIDE", src)
            assert out and out != src, (lang, src)
            assert ("{0}" in src) == ("{0}" in out)
    finally:
        for t in ts:
            QCoreApplication.removeTranslator(t)
