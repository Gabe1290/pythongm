"""Opening an example never creates a student project (classroom plan A3/A4/A5).

Drives the real IDE window: load an example, check where it lives, that it stays out of Recent,
that Save becomes a deliberate Save As, and that only then it becomes the student's project.
"""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def ide(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QApplication
    from utils.config import Config
    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path / "home"))
    docs = tmp_path / "Documents"
    monkeypatch.setattr("core.ide._project_actions.documents_dir", lambda: docs)
    monkeypatch.setattr("utils.documents_dir", lambda: docs)       # never touch the real Documents
    with patch.object(Config, "save", return_value=True):
        Config.set("recent_projects", [])
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
        window._test_docs = docs
        yield window
        from conftest import dispose_qt_widget
        dispose_qt_widget(window)


def _recent():
    from utils.config import Config
    return list(Config.get("recent_projects", []))


def test_an_example_opens_in_scratch_and_stays_out_of_recent(ide, tmp_path):
    example = REPO / "examples" / "maze_1"
    ide.load_project(example)
    path = Path(ide.current_project_path)
    assert path == tmp_path / "home" / ".pygamemaker" / "examples_scratch" / "maze_1"
    assert ide._is_example_project() and ide._example_name() == "maze_1"
    assert "Example: " in ide.windowTitle() and "not saved" in ide.windowTitle()
    assert _recent() == []
    assert not (ide._test_docs / "maze_1").exists()           # nothing in Documents
    assert not (example / ".pygm_example").exists()           # the bundle is untouched
    ide.load_project(example)                                 # a second click: still one fresh copy
    assert Path(ide.current_project_path) == path
    assert not (tmp_path / "home" / ".pygamemaker" / "examples_scratch" / "maze_1_2").exists()


def test_save_on_an_example_becomes_save_as_and_only_then_it_is_mine(ide, tmp_path):
    ide.load_project(REPO / "examples" / "maze_1")
    target = ide._test_docs / "my_maze"
    dialog = MagicMock()
    dialog.exec.return_value = True
    dialog.project_name.return_value = "my_maze"
    from core.project_manager import SAVE_AS_NEW
    dialog.target.return_value = (target, SAVE_AS_NEW)
    with patch("core.ide._project_actions.QMessageBox") as box, \
            patch("core.ide._project_actions.SaveProjectAsDialog", return_value=dialog) as dlg:
        assert ide.save_project() is True
    box.information.assert_called_once()                      # "This is an example ..."
    assert dlg.call_args.args[2] == ide._test_docs / "PyGameMaker Projects"            # offered the student's projects folder
    assert (target / "project.json").exists()
    assert not (target / ".pygm_example").exists()
    assert not ide._is_example_project()
    assert _recent() == [str(target)]
    assert "Example" not in ide.windowTitle()


def test_test_game_on_an_example_does_not_ask_to_save(ide):
    ide.load_project(REPO / "examples" / "maze_1")
    with patch.object(ide, "save_project_as") as save_as, \
            patch.object(ide, "_run_project_json"), \
            patch("core.ide._test_game.QMessageBox"):
        ide.test_game()
    save_as.assert_not_called()


def _scan(ide):
    ide._offer_old_example_cleanup()
    thread, poll = ide._old_example_scan
    thread.join(60)
    poll()


def test_the_scan_for_old_copies_never_blocks_the_window(ide, monkeypatch):
    """101 s on a school network share: it has to run off the GUI thread."""
    import threading
    from utils import examples
    release = threading.Event()
    monkeypatch.setattr(examples, "untouched_example_copies", lambda *a, **k: release.wait(30) and [])
    ide._offer_old_example_cleanup()                             # returns while the scan is stuck
    thread, poll = ide._old_example_scan
    assert thread.is_alive() and thread.daemon                   # and quitting does not wait for it
    release.set()
    thread.join(30)


def test_startup_cleanup_drops_dead_and_scratch_entries(ide, tmp_path):
    from utils import examples
    from utils.config import Config
    mine = tmp_path / "Documents" / "mine"
    mine.mkdir(parents=True)
    (mine / "project.json").write_text('{"name":"mine","version":"1","assets":{"rooms":{"r":{}}}}',
                                       encoding="utf-8")
    scratch = examples.open_example_copy(REPO / "examples" / "maze_1")
    Config.set("recent_projects", [str(scratch), str(tmp_path / "gone"), str(mine)])
    ide._strip_samples_from_recent_projects()
    assert _recent() == [str(mine)]
    assert not examples.scratch_root().exists()               # scratch wiped at start


def test_old_unchanged_example_copies_are_offered_a_tidy_move(ide, tmp_path):
    """A8: unchanged copies leave Recent; one question, then they are MOVED (never deleted)."""
    import shutil
    from utils.config import Config
    projects = ide._test_docs / "PyGameMaker Projects"
    projects.mkdir(parents=True)
    shutil.copytree(REPO / "examples" / "maze_1", projects / "maze_1_2")
    shutil.copytree(REPO / "examples" / "maze_1", projects / "my_edited")
    (projects / "my_edited" / "notes.txt").write_text("mine", encoding="utf-8")
    Config.set("recent_projects", [str(projects / "maze_1_2"), str(projects / "my_edited")])
    Config.set("old_examples_cleanup", None)
    ide._strip_samples_from_recent_projects()
    assert len(_recent()) == 2                                   # start-up does no file hashing
    with patch("core.ide._samples.QMessageBox") as box:
        box.Yes, box.No = 1, 2
        box.question.return_value = 1
        _scan(ide)
    assert _recent() == [str(projects / "my_edited")]
    assert (projects / "Old examples" / "maze_1_2" / "project.json").exists()
    assert not (projects / "maze_1_2").exists()
    assert (projects / "my_edited" / "notes.txt").exists()      # a changed copy is never touched
    assert Config.get("old_examples_cleanup") == "done"
    with patch("core.ide._samples.QMessageBox") as box:
        _scan(ide)
    box.question.assert_not_called()                             # asked once
