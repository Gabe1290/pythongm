"""U10 of docs/AUTO_UPDATE_PLAN.md: "Restart now?".

Restart goes through the NORMAL close path (the unsaved-project prompt still
runs; cancelling it cancels the restart), and the new build is started in
aboutToQuit only AFTER the single-instance lock is released -- otherwise the
new IDE finds the old one "still running", asks it to raise itself and exits,
leaving the user with nothing open.
"""

import os
import sys
import time
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from core.updates import swap  # noqa: E402
from utils.config import Config  # noqa: E402

posix_only = pytest.mark.skipif(sys.platform == "win32", reason="shebang stub executables")


# --- the new build's environment ---------------------------------------------

def test_child_env_frozen_drops_the_old_builds_paths():
    base = {
        "PATH": "/usr/bin", "HOME": "/home/x",
        "_PYI_APPLICATION_HOME_DIR": "/tmp/_MEIold", "_PYI_PARENT_PROCESS_LEVEL": "1",
        "_MEIPASS2": "/tmp/_MEIold",
        "LD_LIBRARY_PATH": "/tmp/_MEIold", "LD_LIBRARY_PATH_ORIG": "/opt/lib",
        "DYLD_LIBRARY_PATH": "/tmp/_MEIold",
        "QTWEBENGINEPROCESS_PATH": "/tmp/_MEIold/QtWebEngineProcess",
        "QTWEBENGINE_RESOURCES_PATH": "/tmp/_MEIold/r", "QTWEBENGINE_LOCALES_PATH": "/tmp/_MEIold/l",
    }
    env = swap.child_env(base, frozen=True)
    assert env["PATH"] == "/usr/bin" and env["HOME"] == "/home/x"
    assert not [k for k in env if k.startswith("_PYI_") or k == "_MEIPASS2"]
    assert env["LD_LIBRARY_PATH"] == "/opt/lib" and "LD_LIBRARY_PATH_ORIG" not in env
    assert "DYLD_LIBRARY_PATH" not in env                      # no _ORIG: dropped
    assert not [k for k in env if k.startswith("QTWEBENGINE") and k.endswith("_PATH")]
    assert env["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
    assert "_MEIold" not in "".join(env.values())
    assert base["LD_LIBRARY_PATH"] == "/tmp/_MEIold"           # the caller's dict untouched


def test_child_env_source_run_is_untouched():
    base = {"LD_LIBRARY_PATH": "/my/libs", "QTWEBENGINEPROCESS_PATH": "/x"}
    assert swap.child_env(base, frozen=False) == base


@posix_only
def test_self_test_uses_the_clean_environment(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("_PYI_APPLICATION_HOME_DIR", "/tmp/_MEIold")
    monkeypatch.setenv("LD_LIBRARY_PATH", "/tmp/_MEIold")
    stub = tmp_path / "new"
    stub.write_text(f"#!{sys.executable}\nimport os, sys\n"
                    "bad = [k for k in os.environ if k.startswith('_PYI_')] or "
                    "os.environ.get('LD_LIBRARY_PATH')\n"
                    "open(sys.argv[2], 'w').write('DIRTY' if bad else 'PYGM_SELF_TEST_OK 9.9.9')\n")
    stub.chmod(0o755)
    ok, detail = swap.self_test(stub, "9.9.9")
    assert ok, detail


# --- relaunch: detached, really started ----------------------------------------

@posix_only
def test_relaunch_starts_a_detached_process(tmp_path):
    marker = tmp_path / "started.txt"
    stub = tmp_path / "PyGameMaker"
    stub.write_text(f"#!{sys.executable}\nimport os\n"
                    f"open({str(marker)!r}, 'w').write(f'{{os.getsid(0)}} {{os.getcwd()}}')\n")
    stub.chmod(0o755)
    assert swap.relaunch(stub, frozen=False) is True
    end = time.monotonic() + 10
    while not marker.exists() and time.monotonic() < end:
        time.sleep(0.05)
    sid, cwd = marker.read_text().split(" ", 1)
    assert int(sid) != os.getsid(0)                      # its own session: outlives us
    assert cwd == str(os.path.expanduser("~"))


def test_relaunch_failure_is_reported_not_raised(tmp_path):
    assert swap.relaunch(tmp_path / "missing") is False


# --- the IDE: ask, close normally, release the lock, then start ------------------

@pytest.fixture
def ide(monkeypatch):
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    with patch.object(Config, "save", return_value=True):
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
        window._test_app = app
        quits = []
        monkeypatch.setattr(QApplication, "quit", staticmethod(lambda: quits.append(1)))
        window._quits = quits
        yield window
        window._update_restart_target = None
        from conftest import dispose_qt_widget
        dispose_qt_widget(window)


class _Guard:
    def __init__(self, log):
        self.log = log

    def close(self):
        self.log.append("lock released")


def test_restart_closes_normally_then_quits(ide, tmp_path, monkeypatch):
    exe = tmp_path / "PyGameMaker"
    monkeypatch.setattr(ide, "_update_current_executable", lambda: exe)
    ide._update_restart()
    assert ide._update_restart_target == exe
    assert ide._quits == [1] and not ide.isVisible()


def test_cancelled_close_cancels_the_restart(ide, tmp_path, monkeypatch):
    """The unsaved-project prompt still runs, and Cancel there means no restart."""
    from PySide6.QtWidgets import QMessageBox
    monkeypatch.setattr(ide, "_update_current_executable", lambda: tmp_path / "PyGameMaker")
    monkeypatch.setattr(ide.project_manager, "is_dirty", lambda: True)
    asked = []
    monkeypatch.setattr(QMessageBox, "question",
                        lambda *a, **k: asked.append(a[2]) or QMessageBox.Cancel)
    ide.show()
    ide._update_restart()
    assert asked and "unsaved" in asked[0].lower()
    assert ide._update_restart_target is None and ide._quits == []
    relaunched = []
    monkeypatch.setattr(swap, "relaunch", lambda target, **k: relaunched.append(target))
    ide._update_relaunch_if_requested()
    assert relaunched == []


def test_lock_is_released_before_the_new_build_starts(ide, tmp_path, monkeypatch):
    log = []
    app = ide._test_app
    monkeypatch.setattr(app, "_single_instance_guard", _Guard(log), raising=False)
    monkeypatch.setattr(swap, "relaunch", lambda target, **k: log.append(f"start {target.name}"))
    ide._update_restart_target = tmp_path / "PyGameMaker"
    # Call the aboutToQuit slot itself: emitting the app-wide signal also ran every slot that
    # an IDE built by an EARLIER test had connected, and segfaulted the whole run at 94%
    # (2026-12-08). The wiring is checked by test_relaunch_is_wired_to_about_to_quit.
    ide._update_relaunch_if_requested()
    assert log == ["lock released", "start PyGameMaker"]
    assert ide._update_restart_target is None
    ide._update_relaunch_if_requested()                      # once only
    assert log == ["lock released", "start PyGameMaker"]


def test_relaunch_is_wired_to_about_to_quit(monkeypatch):
    """The IDE connects the relaunch to aboutToQuit (checked on a stand-in app, so no
    other test's leftover windows are involved)."""
    from types import SimpleNamespace
    from PySide6.QtWidgets import QApplication
    import core.ide._updates as updates_mixin
    from conftest import dispose_qt_widget

    QApplication.instance() or QApplication([])
    connected = []
    stand_in = SimpleNamespace(aboutToQuit=SimpleNamespace(connect=connected.append))
    monkeypatch.setattr(updates_mixin, "QApplication",
                        SimpleNamespace(instance=lambda: stand_in, quit=lambda: None))
    with patch.object(Config, "save", return_value=True):
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
    try:
        assert "_update_relaunch_if_requested" in [getattr(s, "__name__", "") for s in connected]
    finally:
        dispose_qt_widget(window)


def test_no_restart_requested_starts_nothing(ide, monkeypatch):
    log = []
    monkeypatch.setattr(ide._test_app, "_single_instance_guard", _Guard(log), raising=False)
    monkeypatch.setattr(swap, "relaunch", lambda *a, **k: log.append("start"))
    ide._update_relaunch_if_requested()
    assert log == []


def test_works_without_a_guard(ide, tmp_path, monkeypatch):
    """PYGM_ALLOW_MULTIPLE_INSTANCES: no lock to release; still restarts."""
    started = []
    monkeypatch.delattr(ide._test_app, "_single_instance_guard", raising=False)
    monkeypatch.setattr(swap, "relaunch", lambda target, **k: started.append(target))
    ide._update_restart_target = tmp_path / "PyGameMaker"
    ide._update_relaunch_if_requested()
    assert started == [tmp_path / "PyGameMaker"]


@pytest.mark.parametrize("answer", [True, False])
def test_installed_asks_and_obeys(ide, monkeypatch, answer):
    restarts = []
    monkeypatch.setattr(ide, "_update_ask_restart", lambda v: answer)
    monkeypatch.setattr(ide, "_update_restart", lambda: restarts.append(1))
    ide._update_installed("99.0.0", None)
    assert restarts == ([1] if answer else [])
    if not answer:
        assert "99.0.0" in ide.status_label.text()


def test_question_buttons(ide, monkeypatch):
    """Restart Now is the default; choosing it returns True, Later False."""
    from PySide6.QtWidgets import QMessageBox
    seen = {}

    def fake_exec(box):
        buttons = {b.text(): b for b in box.buttons()}
        seen["texts"] = sorted(buttons)
        seen["default"] = box.defaultButton().text()
        seen["text"] = box.text()
        box._clicked = buttons[seen["choose"]]
        return 0
    monkeypatch.setattr(QMessageBox, "exec", fake_exec)
    monkeypatch.setattr(QMessageBox, "clickedButton", lambda box: box._clicked)
    for choose, expected in (("Restart Now", True), ("Later", False)):
        seen["choose"] = choose
        assert ide._update_ask_restart("99.0.0") is expected
    assert seen["texts"] == ["Later", "Restart Now"] and seen["default"] == "Restart Now"
    assert "99.0.0" in seen["text"]
