"""The desktop's device preview (docs/DESKTOP_PHONE_PREVIEW_PLAN.md).

P0: the guard every later unit builds on. tools/desktop_layout.layout_snapshot describes
everything a preview may move, hide or resize; these tests prove it notices each kind of change,
that it is stable when nothing changes, and that passing through Computer gives back the same
layout (D9). Later units add the device sizes to the round trip.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))

import pytest  # noqa: E402

from conftest import skip_without_pyside6  # noqa: E402

pytestmark = skip_without_pyside6


@pytest.fixture(autouse=True)
def no_dialogs(monkeypatch):
    """A dialog a test did not expect fails at once instead of waiting for a click."""
    from PySide6.QtWidgets import QDialog, QFileDialog, QInputDialog, QMessageBox

    def unexpected(*args, **kwargs):
        raise AssertionError("an unexpected modal dialog opened")
    monkeypatch.setattr(QDialog, "exec", unexpected)
    for cls, names in ((QMessageBox, ("critical", "warning", "information", "question")),
                       (QFileDialog, ("getOpenFileName", "getExistingDirectory", "getSaveFileName")),
                       (QInputDialog, ("getText", "getItem", "getInt"))):
        for name in names:
            monkeypatch.setattr(cls, name, unexpected)
    seen = []
    monkeypatch.setattr(sys, "excepthook", lambda *exc: seen.append(exc))
    yield
    assert not seen, seen[0][1]


@pytest.fixture
def qt_app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def _settle(app):
    for _ in range(10):
        app.processEvents()


@pytest.fixture
def make_ide(qt_app, tmp_path, monkeypatch):
    """Builds the IDE in a layout, with Tutorial 2's project and its player object open."""
    import conftest
    import core.ide_extension_points as points
    import utils.config as config
    from utils.config import Config
    from tutorial_reference_projects import build_t02
    monkeypatch.setattr(points, "apply_menu_contributions", lambda ide, menus: None)
    monkeypatch.setattr(points, "apply_toolbar_contributions", lambda ide, toolbar: None)
    recent = list(Config.get("recent_projects", []))          # opening a project adds it to Recent
    windows = []

    def build(style, open_object=True):
        monkeypatch.setattr(config, "_startup_layout_style", style)
        project = Path(build_t02(tmp_path / f"projects_{len(windows)}")).parent
        from core.ide_window import PyGameMakerIDE
        window = PyGameMakerIDE()
        windows.append(window)
        window.resize(1500, 900)
        window.show()
        window.load_project(str(project))
        if open_object:
            assets = window.project_manager.current_project_data["assets"]
            window.open_object_editor("obj_player", assets["objects"]["obj_player"])
        _settle(qt_app)
        return window
    yield build
    for window in windows:
        for editor in list(window.open_editors.values()):
            editor.is_modified = False
        conftest.dispose_qt_widget(window)
    Config.set("recent_projects", recent)


def _set_preview(window, device):
    """The preview command, once P1 adds it. Until then only Computer exists, and it changes
    nothing."""
    setter = getattr(window, "set_device_preview", None)
    if setter is not None:
        setter(device)
    else:
        assert device == "computer", "P1 adds the device sizes"


# --------------------------------------------------------------------------- devices


def test_devices_are_the_web_surveys_sizes():
    """The preview's sizes are the devices the web editor's own survey emulates (D3)."""
    import survey_web_mobile
    from desktop_layout import DEVICES
    assert DEVICES == {"tablet": (768, 1024, "iPad Mini", "portrait"),
                       "phone": (393, 727, "Pixel 5", "portrait"),
                       "phone-sideways": (727, 393, "Pixel 5", "landscape")}
    for _w, _h, device, orientation in DEVICES.values():
        assert (device, orientation) in survey_web_mobile.DEVICES


def test_capture_tool_offers_every_device():
    import capture_web_look
    parser_source = Path(capture_web_look.__file__).read_text(encoding="utf-8")
    from desktop_layout import DEVICES
    assert f'choices=({", ".join(repr(d) for d in DEVICES)})'.replace("'", '"') in parser_source


# --------------------------------------------------------------------------- the snapshot


@pytest.mark.parametrize("style", ["classic", "web"])
def test_snapshot_is_stable_when_nothing_changes(make_ide, qt_app, style):
    from desktop_layout import layout_snapshot
    window = make_ide(style)
    first = layout_snapshot(window)
    _settle(qt_app)
    assert layout_snapshot(window) == first
    assert first["toolbar"]["items"] and first["splitter"]["sizes"]
    if style == "web":
        assert first["web_menu"] and not first["menubar"][0]
    else:
        assert first["web_menu"] is None and first["menubar"][0]


def _move_toolbar_action(window):
    from PySide6.QtWidgets import QToolBar
    bar = window.findChild(QToolBar, "MainToolbar")
    action = window.save_project_action
    bar.removeAction(action)
    bar.addAction(action)


def _hide_toolbar_action(window):
    window.save_project_action.setVisible(False)


def _move_into_menu(window):
    from PySide6.QtWidgets import QToolButton
    window.findChild(QToolButton, "WebStyleMenuButton").menu().addAction(window.new_project_action)


def _resize_splitter(window):
    sizes = window.main_splitter.sizes()
    window.main_splitter.setSizes([sizes[0] + 40, sizes[1] - 40, sizes[2]])


def _hide_tree(window):
    window.asset_tree.parentWidget().hide()


def _hide_right_panel(window):
    window.right_panel_stack.hide()


def _lift_minimum(window):
    window.setMinimumSize(0, 0)


def _resize_window(window):
    window.resize(1400, 880)


def _show_dock(window):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QDockWidget, QLabel
    dock = QDockWidget("Lesson", window)
    dock.setObjectName("PreviewTestDock")
    dock.setWidget(QLabel("x"))
    window.addDockWidget(Qt.RightDockWidgetArea, dock)
    dock.setFloating(True)          # takes no room from the splitter: only the dock list shows it


def _hide_statusbar(window):
    window.statusBar().hide()


def _change_stylesheet(window):
    window.setStyleSheet("QToolButton { min-height: 44px; }")


def _change_shortcut(window):
    window.save_project_action.setShortcut("Ctrl+Alt+S")


def _switch_tab(window):
    window.editor_tabs.setCurrentIndex(0)


CHANGES = [_move_toolbar_action, _hide_toolbar_action, _move_into_menu, _resize_splitter, _hide_tree,
           _hide_right_panel, _lift_minimum, _resize_window, _show_dock, _hide_statusbar,
           _change_stylesheet, _change_shortcut, _switch_tab]


@pytest.mark.parametrize("change", CHANGES, ids=[c.__name__.lstrip("_") for c in CHANGES])
def test_snapshot_notices_each_kind_of_change(make_ide, qt_app, change):
    """Each thing a preview will do to the window shows in the snapshot, so a preview that fails
    to undo it fails the round trip."""
    from desktop_layout import layout_snapshot
    window = make_ide("web")
    before = layout_snapshot(window)
    change(window)
    _settle(qt_app)
    assert layout_snapshot(window) != before


# --------------------------------------------------------------------------- measure


def test_measure_at_computer_size(make_ide):
    from desktop_layout import measure
    window = make_ide("web")
    m = measure(window)
    assert m["window"] == [1500, 900]
    for name in ("toolbar", "asset_panel", "editor_tabs", "editor", "right_panel", "statusbar"):
        part = m["parts"][name]
        assert part["visible"] and not part["cut_off"], name
        x, y, w, h = part["rect"]
        assert x >= 0 and y >= 0 and x + w <= 1500 and y + h <= 900, name
    assert m["parts"]["editor"]["type"] == "ObjectEditor"


def test_measure_reports_a_part_the_window_cuts_off(make_ide, qt_app):
    """A window held smaller than its contents (what the P0 survey looks for at phone size)."""
    from desktop_layout import measure
    window = make_ide("web")
    window.setFixedSize(393, 727)
    _settle(qt_app)
    m = measure(window)
    assert m["window"] == [393, 727]
    assert m["window_minimum_hint"][0] > 393
    assert any(p["cut_off"] for p in m["parts"].values())


# --------------------------------------------------------------------------- D9 round trip


@pytest.mark.parametrize("open_object", [False, True], ids=["project", "object"])
def test_computer_round_trip_restores_the_layout(make_ide, qt_app, open_object):
    from desktop_layout import layout_snapshot
    window = make_ide("web", open_object=open_object)
    before = layout_snapshot(window)
    _set_preview(window, "computer")
    _settle(qt_app)
    assert layout_snapshot(window) == before


def test_classic_has_no_preview_menu(make_ide):
    """D2: only Web style offers Preview as."""
    from desktop_layout import layout_snapshot
    window = make_ide("classic", open_object=False)
    text = repr(layout_snapshot(window)["menubar"])
    assert "Preview" not in text
