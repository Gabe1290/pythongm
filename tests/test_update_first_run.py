"""U11 of docs/AUTO_UPDATE_PLAN.md: the first start after an in-place update.

The freshly installed version confirms itself once its window has been up
FIRST_RUN_CONFIRM_SECONDS: the .old file is deleted and the state cleared. A
start that finds the previous start never confirmed (and never quit cleanly)
means the new build crashed -- a crash the self-test could not catch, like the
1.6.3 window-manager segfault -- so the .old file is kept and Help -> Check for
Updates says how to go back to it.
"""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from core.updates import checker, swap  # noqa: E402
from utils.config import Config  # noqa: E402


@pytest.fixture
def setup(tmp_path, monkeypatch):
    """A fake install after a swap: PyGameMaker (new) + its .old, and the state."""
    monkeypatch.setattr(swap.sys, "platform", "linux")
    folder = tmp_path / "app"
    folder.mkdir()
    exe = folder / "PyGameMaker"
    exe.write_bytes(b"new")
    old = swap.old_path(exe)
    old.write_bytes(b"old")
    state = tmp_path / "home" / ".pygamemaker" / swap.STATE_FILE
    monkeypatch.setattr(swap, "state_path", lambda: state)
    swap.write_state("1.7.0", "1.8.0", old)
    return exe, old, state


def _state(path):
    return json.loads(path.read_text(encoding="utf-8"))


# --- the state machine ----------------------------------------------------------

def test_no_state_nothing_to_do(tmp_path):
    assert swap.begin_first_run("1.8.0", tmp_path / "PyGameMaker", tmp_path / "none.json") == "none"


def test_good_first_run_deletes_old_and_clears(setup):
    exe, old, state = setup
    assert swap.begin_first_run("1.8.0", exe) == "verify"
    assert _state(state)["started_at"] and old.exists()          # nothing deleted yet
    assert swap.confirm_first_run("1.8.0", exe) is True
    assert not old.exists() and not state.exists() and exe.read_bytes() == b"new"


def test_quick_clean_quit_is_not_a_crash(setup):
    exe, old, state = setup
    assert swap.begin_first_run("1.8.0", exe) == "verify"
    swap.abandon_first_run("1.8.0")
    assert "started_at" not in _state(state)
    assert swap.begin_first_run("1.8.0", exe) == "verify"
    assert swap.confirm_first_run("1.8.0", exe) and not old.exists()


def test_crash_keeps_old_for_good(setup):
    exe, old, state = setup
    assert swap.begin_first_run("1.8.0", exe) == "verify"
    # ... the process dies: no confirm, no abandon ...
    assert swap.begin_first_run("1.8.0", exe) == "crashed"
    assert _state(state)["crashed"] is True and old.exists()
    assert swap.begin_first_run("1.8.0", exe) == "crashed"     # stays so
    assert swap.confirm_first_run("1.8.0", exe) is False
    swap.abandon_first_run("1.8.0")
    assert old.exists() and _state(state)["crashed"] is True
    assert swap.kept_old_file(exe) == old


def test_kept_old_file_only_after_a_crash(setup):
    exe, old, state = setup
    assert swap.kept_old_file(exe) is None
    swap.begin_first_run("1.8.0", exe)
    assert swap.kept_old_file(exe) is None


def test_rolled_back_state_is_left_alone(setup):
    """Running the PREVIOUS version (the user renamed .old back, or another
    copy): never delete anything, never mark the state."""
    exe, old, state = setup
    before = state.read_bytes()
    assert swap.begin_first_run("1.7.0", exe) == "other"
    assert swap.confirm_first_run("1.7.0", exe) is False
    assert state.read_bytes() == before and old.exists()


def test_another_copy_never_deletes_this_ones_old(setup, tmp_path):
    exe, old, state = setup
    elsewhere = tmp_path / "usb" / "PyGameMaker"
    elsewhere.parent.mkdir()
    elsewhere.write_bytes(b"new")
    assert swap.begin_first_run("1.8.0", elsewhere) == "other"
    swap.begin_first_run("1.8.0", exe)                        # the real one marks it
    assert swap.confirm_first_run("1.8.0", elsewhere) is False
    assert old.exists()


def test_old_already_gone_clears_the_state(setup):
    exe, old, state = setup
    old.unlink()
    assert swap.begin_first_run("1.8.0", exe) == "none"
    assert not state.exists()


def test_confirm_without_a_start_does_nothing(setup):
    exe, old, state = setup
    assert swap.confirm_first_run("1.8.0", exe) is False
    assert old.exists() and state.exists()


def test_undeletable_old_is_retried_next_start(setup, monkeypatch):
    """Windows can refuse while something holds the file: keep the state,
    and the next start verifies again (not a crash)."""
    exe, old, state = setup
    swap.begin_first_run("1.8.0", exe)
    real_unlink = os.unlink

    def refuse(p, *a, **k):
        if str(p) == str(old):
            raise PermissionError("in use")
        return real_unlink(p, *a, **k)
    monkeypatch.setattr(swap.os, "unlink", refuse)
    assert swap.confirm_first_run("1.8.0", exe) is False
    assert old.exists() and "started_at" not in _state(state)
    monkeypatch.setattr(swap.os, "unlink", real_unlink)
    assert swap.begin_first_run("1.8.0", exe) == "verify"


def test_damaged_state_is_ignored(setup):
    exe, old, state = setup
    state.write_text("{not json", encoding="utf-8")
    assert swap.begin_first_run("1.8.0", exe) == "none"
    assert old.exists()


# --- the IDE -----------------------------------------------------------------------

@pytest.fixture
def ide(setup, monkeypatch):
    from unittest.mock import patch
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    exe, _old, _state_path = setup
    monkeypatch.setattr(checker, "current_version", lambda: "1.8.0")
    with patch.object(Config, "save", return_value=True):
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
        monkeypatch.setattr(window, "_update_current_executable", lambda: exe)
        timers = []
        monkeypatch.setattr("core.ide._updates.QTimer.singleShot",
                            lambda ms, fn: timers.append((ms, fn)))
        window._timers = timers
        yield window
        window.close()


def test_source_run_never_touches_the_state(ide, setup):
    exe, old, state = setup
    before = state.read_bytes()
    ide._update_begin_first_run(frozen=False)
    assert ide._update_first_run is None and state.read_bytes() == before


def test_ide_confirms_after_the_window_is_up(ide, setup):
    exe, old, state = setup
    ide._update_begin_first_run(frozen=True)
    assert ide._update_first_run == "verify"
    assert ide._timers == [(swap.FIRST_RUN_CONFIRM_SECONDS * 1000, ide._update_confirm_first_run)]
    ide.hide()
    ide._update_confirm_first_run()                          # not up yet: wait
    assert old.exists() and len(ide._timers) == 2
    ide.show()
    ide._update_confirm_first_run()
    assert not old.exists() and not state.exists()


def test_ide_clean_quit_unmarks(ide, setup):
    from PySide6.QtWidgets import QApplication
    exe, old, state = setup
    ide._update_begin_first_run(frozen=True)
    QApplication.instance().aboutToQuit.emit()               # the real connection
    assert "started_at" not in _state(state) and old.exists()
    assert swap.begin_first_run("1.8.0", exe) == "verify"


def test_ide_after_a_crash_keeps_old_and_check_says_so(ide, setup, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    exe, old, state = setup
    swap.begin_first_run("1.8.0", exe)                       # the start that crashed
    ide._update_begin_first_run(frozen=True)
    assert ide._update_first_run == "crashed" and ide._timers == []
    monkeypatch.setattr(checker, "is_frozen", lambda: True)
    shown = []
    monkeypatch.setattr(QMessageBox, "information", lambda parent, title, text: shown.append(text))
    ide._on_update_check_finished(None, True)                # Help -> Check: offline
    ide._on_update_check_finished({"version": "1.8.0"}, True)  # up to date
    assert len(shown) == 2
    for text in shown:
        assert "PyGameMaker.old" in text and "rename PyGameMaker.old to PyGameMaker" in text
    assert old.exists()


def test_no_note_without_a_crash(ide, setup, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    monkeypatch.setattr(checker, "is_frozen", lambda: True)
    shown = []
    monkeypatch.setattr(QMessageBox, "information", lambda parent, title, text: shown.append(text))
    ide._on_update_check_finished(None, True)
    assert shown and ".old" not in shown[0]


def test_abandon_by_another_version_changes_nothing(setup):
    exe, old, state = setup
    swap.begin_first_run("1.8.0", exe)
    before = state.read_bytes()
    swap.abandon_first_run("1.7.0")
    assert state.read_bytes() == before


def test_crashed_state_is_never_confirmed_or_unmarked(setup):
    """Even a hand-edited state that is both crashed and started."""
    exe, old, state = setup
    data = _state(state)
    data.update(crashed=True, started_at="2026-12-07T10:00:00Z")
    state.write_text(json.dumps(data), encoding="utf-8")
    assert swap.confirm_first_run("1.8.0", exe) is False
    swap.abandon_first_run("1.8.0")
    assert old.exists() and _state(state)["started_at"]


def test_no_kept_old_file_once_it_is_gone(setup):
    exe, old, state = setup
    swap.begin_first_run("1.8.0", exe)
    swap.begin_first_run("1.8.0", exe)                        # crashed
    old.unlink()
    assert swap.kept_old_file(exe) is None


def test_no_note_in_a_source_run(ide, setup, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    exe, old, state = setup
    swap.begin_first_run("1.8.0", exe)
    swap.begin_first_run("1.8.0", exe)                        # crashed
    monkeypatch.setattr(checker, "is_frozen", lambda: False)
    shown = []
    monkeypatch.setattr(QMessageBox, "information", lambda parent, title, text: shown.append(text))
    ide._on_update_check_finished(None, True)
    assert shown and ".old" not in shown[0]
