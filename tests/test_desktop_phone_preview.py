"""The desktop's device preview (docs/DESKTOP_PHONE_PREVIEW_PLAN.md).

P0: the guard every later unit builds on. tools/desktop_layout.layout_snapshot describes
everything a preview may move, hide or resize; these tests prove it notices each kind of change,
that it is stable when nothing changes, and that leaving a preview gives back the same layout (D9).
P1: ☰ → Preview as holds the window at each device's size with the touch sizes, clamps to a small
screen, and is never saved.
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
    from core.ide._device_preview import DevicePreviewMixin    # offscreen's screen is 800 x 800:
    monkeypatch.setattr(DevicePreviewMixin, "_preview_screen_size", lambda self: (4000, 4000))  # room for a tablet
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
    window.set_device_preview(device)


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
    from core.ide._device_preview import PREVIEW_SIZES
    assert PREVIEW_SIZES == {name: size[:2] for name, size in DEVICES.items()}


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


ROUTES = [["computer"], ["tablet", "computer"], ["phone", "computer"], ["phone-sideways", "computer"],
          ["phone", "phone-sideways", "tablet", "phone", "computer"]]


@pytest.mark.parametrize("route", ROUTES, ids=["-".join(r) for r in ROUTES])
@pytest.mark.parametrize("open_object", [False, True], ids=["project", "object"])
def test_leaving_a_preview_restores_the_layout(make_ide, qt_app, open_object, route):
    from desktop_layout import layout_snapshot
    window = make_ide("web", open_object=open_object)
    before = layout_snapshot(window)
    for device in route:
        _set_preview(window, device)
        _settle(qt_app)
    assert window.device_preview() == "computer"
    assert layout_snapshot(window) == before


def test_a_maximised_window_comes_back_maximised(make_ide, qt_app):
    window = make_ide("web", open_object=False)
    window.showMaximized()
    _settle(qt_app)
    assert window.isMaximized()
    _set_preview(window, "phone")
    _settle(qt_app)
    assert not window.isMaximized() and (window.width(), window.height()) == (393, 727)
    _set_preview(window, "computer")
    _settle(qt_app)
    assert window.isMaximized()


# --------------------------------------------------------------------------- P1 the command


def _menu(window):
    from PySide6.QtWidgets import QToolButton
    return window.findChild(QToolButton, "WebStyleMenuButton").menu()


def _preview_actions(window):
    submenu = next(a.menu() for a in _menu(window).actions() if a.objectName() == "preview_menu")
    return {a.objectName(): a for a in submenu.actions()}


def test_preview_menu_lists_the_devices(make_ide):
    window = make_ide("web", open_object=False)
    submenu = next(a for a in _menu(window).actions() if a.objectName() == "preview_menu")
    assert submenu.text() == "Preview as"
    actions = _preview_actions(window)
    assert [(n, a.text(), a.isChecked()) for n, a in actions.items()] == [
        ("preview_computer", "Computer", True), ("preview_tablet", "Tablet", False),
        ("preview_phone", "Phone", False), ("preview_phone_sideways", "Phone sideways", False)]


@pytest.mark.parametrize("device", ["tablet", "phone", "phone-sideways"])
def test_each_device_size_is_reached_from_the_menu(make_ide, qt_app, device):
    from desktop_layout import DEVICES
    window = make_ide("web")
    _preview_actions(window)["preview_" + device.replace("-", "_")].trigger()
    _settle(qt_app)
    assert window.device_preview() == device
    assert (window.width(), window.height()) == DEVICES[device][:2]
    assert window.minimumSize() == window.maximumSize()          # held there
    checked = [n for n, a in _preview_actions(window).items() if a.isChecked()]
    assert checked == ["preview_" + device.replace("-", "_")]


def test_a_preview_has_the_touch_sizes(make_ide, qt_app):
    from PySide6.QtWidgets import QToolBar, QToolButton
    from core.ide._device_preview import TOUCH_STYLE
    window = make_ide("web")
    bar = window.findChild(QToolBar, "MainToolbar")

    def buttons():
        return [b for b in bar.findChildren(QToolButton) if b.isVisible() and b.defaultAction() is not None]
    assert min(b.height() for b in buttons()) < 44                # a computer's toolbar
    _set_preview(window, "tablet")
    _settle(qt_app)
    assert window.styleSheet().endswith(TOUCH_STYLE)
    assert min(b.height() for b in buttons()) >= 44
    _set_preview(window, "computer")
    _settle(qt_app)
    assert TOUCH_STYLE not in window.styleSheet()


def test_a_small_screen_clamps_the_preview(make_ide, qt_app, monkeypatch):
    from core.ide._device_preview import DevicePreviewMixin
    window = make_ide("web", open_object=False)
    monkeypatch.setattr(DevicePreviewMixin, "_preview_screen_size", lambda self: (1200, 800))
    messages = []
    monkeypatch.setattr(window, "update_status", messages.append)
    _set_preview(window, "tablet")
    _settle(qt_app)
    assert (window.width(), window.height()) == (768, 800)
    assert messages == ["The screen is too small for this device: the preview is 768 x 800."]
    messages.clear()
    _set_preview(window, "phone")
    _settle(qt_app)
    assert (window.width(), window.height()) == (393, 727) and messages == []


def test_a_refilled_toolbar_keeps_the_device_checked(make_ide, qt_app):
    """A language change refills the toolbar and rebuilds the ☰ menu."""
    window = make_ide("web", open_object=False)
    width = window.width()
    _set_preview(window, "phone")
    window.create_toolbar()
    _settle(qt_app)
    actions = _preview_actions(window)
    assert [n for n, a in actions.items() if a.isChecked()] == ["preview_phone"]
    actions["preview_computer"].trigger()
    _settle(qt_app)
    assert window.device_preview() == "computer" and window.width() == width


def test_closing_saves_the_computer_window(make_ide, qt_app, monkeypatch):
    """A preview is never saved: the next start is on Computer."""
    import core.ide_window as ide_window
    window = make_ide("web", open_object=False)
    width = window.width()
    _set_preview(window, "phone")
    _settle(qt_app)
    widths = []
    real_set = ide_window.Config.set

    def recording(key, value, *args, **kwargs):
        if key == "window_geometry":
            widths.append((window.device_preview(), window.width()))
        return real_set(key, value, *args, **kwargs)
    monkeypatch.setattr(ide_window.Config, "set", recording)
    monkeypatch.setattr(window.project_manager, "is_dirty", lambda: False)
    window.close()
    # the computer window's width (offscreen's 800 px screen can leave it under its own 1000 px
    # minimum before the preview, so only "not the phone's" is pinned here; the round trips pin the rest)
    assert len(widths) == 1 and widths[0][0] == "computer" and widths[0][1] >= min(width, 796) > 393


def test_unknown_device_is_refused(make_ide):
    window = make_ide("web", open_object=False)
    with pytest.raises(ValueError):
        _set_preview(window, "watch")


def test_classic_has_no_preview_menu(make_ide):
    """D2: only Web style offers Preview as."""
    from desktop_layout import layout_snapshot
    window = make_ide("classic", open_object=False)
    text = repr(layout_snapshot(window)["menubar"])
    assert "Preview" not in text


# --------------------------------------------------------------------------- translations

PREVIEW_STRINGS = ("Preview as", "Computer", "Tablet", "Phone", "Phone sideways",
                   "The screen is too small for this device: the preview is {0} x {1}.")
SAME_WORD = {("de", "Computer"), ("it", "Computer"),
             ("de", "Tablet"), ("it", "Tablet"), ("pl", "Tablet"), ("pt", "Tablet")}


@pytest.mark.parametrize("lang", ["de", "es", "fr", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh"])
def test_the_preview_strings_are_translated(qt_app, lang):
    from PySide6.QtCore import QCoreApplication, QTranslator
    translators = []
    for qm in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.qm")):
        t = QTranslator()
        assert t.load(str(qm))
        qt_app.installTranslator(t)
        translators.append(t)
    try:
        for source in PREVIEW_STRINGS:
            shown = QCoreApplication.translate("PyGameMakerIDE", source)
            if (lang, source) not in SAME_WORD:
                assert shown != source, (lang, source)
            if "{0}" in source:
                assert "{0}" in shown and "{1}" in shown, (lang, shown)
        if lang == "fr":
            assert QCoreApplication.translate("PyGameMakerIDE", "Phone") == "Téléphone"
            assert QCoreApplication.translate("PyGameMakerIDE", "Preview as") == "Aperçu sur"
    finally:
        for t in translators:
            qt_app.removeTranslator(t)
