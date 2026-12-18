"""Examples dialog + the three levels (classroom plan A6/A7)."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils import examples

ROOT = Path(__file__).resolve().parent.parent


def _profile(monkeypatch, data):
    from utils import build_profile
    monkeypatch.setattr(build_profile, "load_profile", lambda: data)


def test_level_defaults_to_all_without_a_profile(monkeypatch):
    _profile(monkeypatch, {})
    assert examples.level() == "all"
    assert examples.level("collapsed") == "collapsed"      # a student may lower it
    assert examples.level("nonsense") == "all"


def test_a_student_can_only_lower_the_teachers_level(monkeypatch):
    _profile(monkeypatch, {"examples": "collapsed"})
    assert examples.level() == "collapsed"
    assert examples.level("all") == "collapsed"             # not raise
    assert examples.level("hidden") == "hidden"


def test_a_locked_profile_ignores_the_student(monkeypatch):
    _profile(monkeypatch, {"examples": "collapsed", "examples_locked": True})
    assert examples.level("hidden") == "collapsed"
    assert examples.level("all") == "collapsed"


def test_the_shipped_build_profile_collapses_the_list_for_beginners():
    data = json.loads((ROOT / "build_config" / "build_profile.json").read_text(encoding="utf-8"))
    assert data["edition"] == "beginner" and data["examples"] == "collapsed"


def test_beginner_features_the_decided_eight():
    from config.editions import EDITIONS
    assert EDITIONS["beginner"]["featured_examples"] == [
        "maze_1", "plateforme_1", "match3_1", "views_1",
        "treasure", "sky_strike_1", "microbit_1", "fichier_1"]
    assert set(EDITIONS["beginner"]["featured_examples"]) <= set(EDITIONS["beginner"]["sample_folders"])


@pytest.fixture(scope="module")
def _qapp():
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    yield QApplication.instance() or QApplication([])


def _items(dialog):
    out = []
    for i in range(dialog._tree.topLevelItemCount()):
        group = dialog._tree.topLevelItem(i)
        out.extend(group.child(j).data(0, 0x100) for j in range(group.childCount()))
    return out


def test_the_dialog_lists_the_featured_ones_until_show_all(_qapp):
    from widgets.examples_dialog import ExamplesDialog
    samples = examples.sample_projects()
    featured = ["maze_1", "treasure"]
    dialog = ExamplesDialog(samples, ROOT, featured)
    assert sorted(_items(dialog)) == ["examples/maze_1", "examples/treasure"]
    dialog._show_all.setChecked(True)
    assert len(_items(dialog)) == len(samples)
    dialog._show_all.setChecked(False)
    dialog._search.setText("raycast")                       # a search looks at everything
    assert _items(dialog) and all("raycast" in p for p in _items(dialog))


def test_choosing_an_example_returns_its_folder(_qapp):
    from PySide6.QtWidgets import QDialogButtonBox
    from widgets.examples_dialog import ExamplesDialog
    dialog = ExamplesDialog(examples.sample_projects(), ROOT, ["maze_1"])
    assert dialog.chosen_path is None and not dialog._buttons.button(QDialogButtonBox.Open).isEnabled()
    item = dialog._tree.topLevelItem(0).child(0)
    dialog._tree.setCurrentItem(item)
    dialog._accept_selected()
    assert dialog.chosen_path == ROOT / "examples" / "maze_1"


def test_the_welcome_tab_follows_the_level(_qapp, monkeypatch):
    from PySide6.QtWidgets import QPushButton
    from widgets.welcome_tab import WelcomeTab
    texts = {}
    for level in ("all", "collapsed", "hidden"):
        _profile(monkeypatch, {"examples": level})
        tab = WelcomeTab(None)
        texts[level] = [b.text() for b in tab.findChildren(QPushButton)]
        tab.deleteLater()
    assert "Examples..." in texts["collapsed"] and "Examples..." not in texts["all"]
    assert not any("Example" in t or "Sample guides" in t for t in texts["hidden"])
