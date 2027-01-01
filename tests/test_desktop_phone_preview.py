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
    edition, language = Config.get("edition", None), Config.get("language", None)
    Config.set("edition", "beginner")                         # an earlier test may leave Junior set
    Config.set("language", "en")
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
        if getattr(window, "project_manager", None) is not None:
            window.project_manager.is_dirty_flag = False    # a test that changes a setting
        conftest.dispose_qt_widget(window)
    Config.set("recent_projects", recent)
    Config.set("edition", edition)
    Config.set("language", language)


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


def _make_collapsible(window):
    window.main_splitter.setCollapsible(0, not window.main_splitter.isCollapsible(0))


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


CHANGES = [_move_toolbar_action, _hide_toolbar_action, _move_into_menu, _resize_splitter, _make_collapsible,
           _hide_tree,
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


# --------------------------------------------------------------------------- P2 drawers


def _frames(window):
    return window._drawer_frames


def _click(qt_app, widget, pos=None):
    """Clicks where `widget` is, on whatever is on top there (the drawer cover while a drawer is out),
    as a real click would; QTest.mouseClick alone delivers straight to the widget it is given."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    window = widget.window()
    point = widget.mapTo(window, pos if pos is not None else widget.rect().center())
    top = window.childAt(point) or window
    QTest.mouseClick(top, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, top.mapFrom(window, point))
    _settle(qt_app)


def test_a_tablet_gives_the_editor_the_whole_width(make_ide, qt_app):
    from desktop_layout import measure
    window = make_ide("web", open_object=False)
    _set_preview(window, "tablet")
    _settle(qt_app)
    splitter = window.main_splitter
    assert splitter.count() == 1
    assert window.editor_tabs.width() >= splitter.width() - 12
    assert not any(f.isVisible() for f in _frames(window).values())
    assert not measure(window)["parts"]["editor_tabs"]["cut_off"]


def test_the_drawer_buttons_sit_before_the_spacer(make_ide, qt_app):
    from desktop_layout import layout_snapshot
    window = make_ide("web", open_object=False)
    _set_preview(window, "tablet")
    _settle(qt_app)
    names = [item[0] for item in layout_snapshot(window)["toolbar"]["items"]]
    i = names.index("WebStyleSpacer")
    assert names[i - 3:i] == ["preview_drawer_separator", "preview_tree_toggle", "preview_properties_toggle"]
    items = {item[0]: item for item in layout_snapshot(window)["toolbar"]["items"]}
    assert items["WebStyleTitle"][2] is False                     # hidden on a touch screen, as on the web
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QToolButton
    menu = window.findChild(QToolButton, "WebStyleMenuButton")
    assert menu.isVisible() and menu.mapTo(window, QPoint(menu.width(), 0)).x() <= window.width()
    _set_preview(window, "computer")
    _settle(qt_app)
    assert not [n for n in (item[0] for item in layout_snapshot(window)["toolbar"]["items"])
                if n.startswith("preview_")]


@pytest.mark.parametrize("device", ["tablet", "phone", "phone-sideways"])
def test_each_drawer_slides_in_at_its_side(make_ide, qt_app, device):
    window = make_ide("web", open_object=False)
    _set_preview(window, device)
    _settle(qt_app)
    area = window.main_splitter.geometry()
    buttons = window._drawer_buttons()
    _click(qt_app, buttons["tree"])
    tree = _frames(window)["tree"]
    assert window.open_drawer_name() == "tree" and tree.isVisible()
    assert tree.geometry().left() == area.left() and tree.height() == area.height()
    assert tree.width() == 250
    assert window.asset_tree.isVisible()
    _click(qt_app, buttons["properties"])                          # the other button: that drawer instead
    props = _frames(window)["properties"]
    assert window.open_drawer_name() == "properties" and props.isVisible() and not tree.isVisible()
    assert props.geometry().right() == area.right() and props.width() == 300
    assert window.properties_panel.isVisible()
    _click(qt_app, buttons["properties"])                          # a second press puts it away
    assert window.open_drawer_name() is None and not props.isVisible()


def test_a_press_outside_or_escape_closes_the_drawer(make_ide, qt_app):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    window = make_ide("web", open_object=False)
    _set_preview(window, "tablet")
    _settle(qt_app)
    window.open_drawer("tree")
    _click(qt_app, window.asset_filter_box)                        # inside: stays out
    assert window.open_drawer_name() == "tree"
    _click(qt_app, window.editor_tabs)                             # the editor, beside the drawer: put away
    assert window.open_drawer_name() is None
    window.open_drawer("properties")
    QTest.keyClick(window.properties_panel, Qt.Key.Key_Escape)
    _settle(qt_app)
    assert window.open_drawer_name() is None


def test_opening_an_asset_from_the_tree_drawer_puts_it_away(make_ide, qt_app):
    window = make_ide("web", open_object=False)
    _set_preview(window, "tablet")
    _settle(qt_app)
    window.open_drawer("tree")
    tree = window.asset_tree
    item = tree.find_asset_item("objects", "obj_star") if hasattr(tree, "find_asset_item") else None
    assert item is not None
    tree.scrollToItem(item)
    _settle(qt_app)
    _click(qt_app, tree.viewport(), tree.visualItemRect(item).center())
    assert window.open_drawer_name() is None
    current = window.editor_tabs.currentWidget()
    assert type(current).__name__ == "ObjectEditor" and current.asset_name == "obj_star"


def test_a_refill_keeps_the_drawer_buttons(make_ide, qt_app):
    from desktop_layout import layout_snapshot
    window = make_ide("web", open_object=False)
    before = layout_snapshot(window)
    _set_preview(window, "tablet")
    window.create_toolbar()
    _settle(qt_app)
    buttons = window._drawer_buttons()
    assert set(buttons) == {"tree", "properties"} and all(b is not None for b in buttons.values())
    _click(qt_app, buttons["tree"])
    assert window.open_drawer_name() == "tree"
    _set_preview(window, "computer")
    _settle(qt_app)
    assert layout_snapshot(window) == before


CRASH_SCRIPT = r"""
import os, sys
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, os.path.join(sys.argv[1], "tools"))
from PySide6.QtWidgets import QApplication
app = QApplication([])
from utils.config import Config
Config.set_appearance_config(layout_style="web")
from core.ide_window import PyGameMakerIDE
from core.ide._device_preview import DevicePreviewMixin
from tutorial_reference_projects import build_t02
DevicePreviewMixin._preview_screen_size = lambda self: (4000, 4000)
from pathlib import Path
project = str(Path(build_t02(Path(sys.argv[2]))).parent)
w = PyGameMakerIDE(); w.resize(1500, 900); w.show()
w.set_device_preview("tablet")
def settle():
    for _ in range(20):
        app.processEvents()
    w.grab()
settle(); w.load_project(project); settle()
w.open_drawer("tree"); settle(); w.close_drawer()
assets = w.project_manager.current_project_data["assets"]
w.open_object_editor("obj_player", assets["objects"]["obj_player"]); settle()
w.open_room_editor("room_game", assets["rooms"]["room_game"]); settle()
print("PREVIEW-OK", flush=True)
"""


def test_opening_a_room_with_drawers_does_not_crash(tmp_path):
    """2027-01-01: an application-wide Python event filter (to close a drawer on a press outside it)
    segfaulted inside PySide when the room editor opened after an object, with a drawer preview on
    and the window grabbed. Run in a child process, so a crash fails this test, not the whole run."""
    import subprocess
    script = tmp_path / "preview_crash.py"
    script.write_text(CRASH_SCRIPT, encoding="utf-8")
    home = tmp_path / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), QT_QPA_PLATFORM="offscreen",
               SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    result = subprocess.run([sys.executable, "-X", "faulthandler", str(script), str(ROOT), str(tmp_path / "p")],
                            env=env, capture_output=True, text=True, timeout=240)
    assert result.returncode == 0 and "PREVIEW-OK" in result.stdout, result.stderr[-2000:]


# --------------------------------------------------------------------------- P3 phone toolbar

PHONE_ROW = ["preview_tree_toggle", "save_project", "test_game", "preview_properties_toggle",
             "WebStyleSpacer", "WebStyleMenuButton"]
MOVED = ["new_project", "open_project", "export_game", "import_sprite", "import_sound", "show_tutorials",
         "debug_game", "toggle_window_mode"]


def _visible_row(window):
    from PySide6.QtWidgets import QToolBar
    bar = window.findChild(QToolBar, "MainToolbar")
    out = []
    for action in bar.actions():
        widget = bar.widgetForAction(action)
        if action.isSeparator() or widget is None or not widget.isVisible():
            continue
        out.append(widget.objectName() if widget.objectName().startswith("WebStyle") else action.objectName())
    return bar, out


@pytest.mark.parametrize("device", ["phone", "phone-sideways"])
def test_a_phone_has_the_one_row_toolbar(make_ide, qt_app, device):
    from PySide6.QtCore import QPoint
    window = make_ide("web")
    _set_preview(window, device)
    _settle(qt_app)
    bar, row = _visible_row(window)
    assert row == PHONE_ROW
    shown = [bar.widgetForAction(a) for a in bar.actions()
             if bar.widgetForAction(a) is not None and bar.widgetForAction(a).isVisible() and not a.isSeparator()]
    buttons = [w for w in shown if w.objectName() != "WebStyleSpacer"]
    assert len({w.mapTo(window, QPoint(0, w.height() // 2)).y() for w in buttons}) == 1   # one row
    assert bar.height() < 2 * 44
    for widget in shown:
        assert widget.mapTo(window, QPoint(widget.width(), 0)).x() <= window.width(), widget.objectName()


def test_the_other_buttons_move_to_the_top_of_the_menu(make_ide, qt_app):
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    _settle(qt_app)
    entries = _menu(window).actions()
    names = [a.objectName() for a in entries]
    assert names[:len(MOVED)] == MOVED
    assert entries[len(MOVED)].isSeparator()
    assert entries[len(MOVED)].objectName() == "preview_phone_menu_separator"
    assert entries[-1].objectName() == "preview_menu"
    assert window.new_project_action in entries                   # the same action, not a copy
    fired = []
    window.import_sprite_action.triggered.disconnect()
    window.import_sprite_action.triggered.connect(lambda *_: fired.append(True))
    next(a for a in entries if a.objectName() == "import_sprite").trigger()
    assert fired == [True]


def test_a_moved_buttons_shortcut_still_fires(make_ide, qt_app):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    _settle(qt_app)
    fired = []
    window.new_project_action.triggered.disconnect()
    window.new_project_action.triggered.connect(lambda *_: fired.append(True))
    window.activateWindow()
    QTest.keyClick(window, Qt.Key.Key_N, Qt.KeyboardModifier.ControlModifier)
    _settle(qt_app)
    assert fired == [True]


def test_turning_the_phone_keeps_the_row_and_a_tablet_gets_its_toolbar_back(make_ide, qt_app):
    from desktop_layout import layout_snapshot
    window = make_ide("web", open_object=False)
    _set_preview(window, "tablet")
    _settle(qt_app)
    tablet = layout_snapshot(window)
    _set_preview(window, "phone")
    _settle(qt_app)
    phone_toolbar = layout_snapshot(window)["toolbar"]
    _set_preview(window, "phone-sideways")
    _settle(qt_app)
    assert layout_snapshot(window)["toolbar"] == phone_toolbar
    _set_preview(window, "tablet")
    _settle(qt_app)
    assert layout_snapshot(window) == tablet


def test_a_refill_on_a_phone_keeps_the_phone_toolbar(make_ide, qt_app):
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    window.create_toolbar()
    _settle(qt_app)
    assert _visible_row(window)[1] == PHONE_ROW
    assert [a.objectName() for a in _menu(window).actions()][:len(MOVED)] == MOVED


# --------------------------------------------------------------------------- translations

PREVIEW_STRINGS = ("Preview as", "Computer", "Tablet", "Phone", "Phone sideways",
                   "The screen is too small for this device: the preview is {0} x {1}.",
                   "Assets", "Properties",                  # the drawer buttons' tooltips
                   "Back to the editor", "Show the lesson",  # the lesson sheet
                   "On a phone the web editor shows this editor differently.",  # D6
                   "Stop",                                  # the phone game (pl: the same word)
                   "The web view (QtWebEngine) is not installed, so the game runs on the computer.",
                   "This game uses Python, which is not downloaded for web games yet, "
                   "so the game runs on the computer.",
                   "The web game could not be built ({0}), so the game runs on the computer.")
SAME_WORD = {("de", "Computer"), ("it", "Computer"),
             ("de", "Tablet"), ("it", "Tablet"), ("pl", "Tablet"), ("pt", "Tablet"),
             ("de", "Assets"), ("pl", "Stop")}             # the web editor's words too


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
            for placeholder in ("{0}", "{1}"):
                if placeholder in source:
                    assert placeholder in shown, (lang, shown)
        if lang == "fr":
            assert QCoreApplication.translate("PyGameMakerIDE", "Phone") == "Téléphone"
            assert QCoreApplication.translate("PyGameMakerIDE", "Preview as") == "Aperçu sur"
            assert QCoreApplication.translate("PyGameMakerIDE", "Back to the editor") == "Retour à l’éditeur"
    finally:
        for t in translators:
            qt_app.removeTranslator(t)


# --------------------------------------------------------------------------- P4 object editor

def _object_editor(window):
    from editors.object_editor.object_editor_main import ObjectEditor
    editors = [e for e in window.open_editors.values() if isinstance(e, ObjectEditor)]
    assert len(editors) == 1
    return editors[0]


def _fold_button(editor):
    from PySide6.QtCore import Qt
    corner = editor.center_tabs.cornerWidget(Qt.Corner.TopRightCorner)
    return corner if corner is not None and corner.objectName() == "ObjectPropertiesToggle" else None


@pytest.mark.parametrize("device", ["phone", "phone-sideways"])
def test_a_phone_folds_the_object_settings(make_ide, qt_app, device):
    from PySide6.QtCore import Qt
    window = make_ide("web")
    editor = _object_editor(window)
    _set_preview(window, device)
    _settle(qt_app)
    button = _fold_button(editor)
    assert button is not None and button.isVisible()
    assert not editor.properties_panel.isVisible()                 # folded to start with
    assert button.text() == "Properties ▸"
    button.click()
    _settle(qt_app)
    assert editor.properties_panel.isVisible() and button.text() == "Properties ▾"
    assert editor.properties_panel.is_wrapped()                     # two rows
    assert editor.blockly_tab.blockly_widget.is_compact()
    button.click()
    _settle(qt_app)
    assert not editor.properties_panel.isVisible()


def test_a_tablet_keeps_the_settings_open_in_two_rows(make_ide, qt_app):
    window = make_ide("web")
    editor = _object_editor(window)
    _set_preview(window, "tablet")
    _settle(qt_app)
    assert _fold_button(editor) is None
    assert editor.properties_panel.isVisible() and editor.properties_panel.is_wrapped()
    assert not editor.blockly_tab.blockly_widget.is_compact()


@pytest.mark.parametrize("device", ["tablet", "phone", "phone-sideways"])
def test_the_object_editor_fits_the_device(make_ide, qt_app, device):
    from desktop_layout import measure
    window = make_ide("web")
    _set_preview(window, device)
    _settle(qt_app)
    editor = measure(window)["parts"]["editor"]
    assert not editor["cut_off"]
    assert editor["minimum_hint"][0] <= editor["rect"][2], editor


def test_a_setting_changed_from_the_fold_is_kept(make_ide, qt_app):
    window = make_ide("web")
    editor = _object_editor(window)
    _set_preview(window, "phone")
    _settle(qt_app)
    _fold_button(editor).click()
    _settle(qt_app)
    editor.properties_panel.solid_checkbox.setChecked(not editor.properties_panel.solid_checkbox.isChecked())
    wanted = editor.properties_panel.solid_checkbox.isChecked()
    _set_preview(window, "computer")
    _settle(qt_app)
    assert editor.get_data().get("solid") == wanted
    assert editor.properties_panel.solid_checkbox.isChecked() == wanted


def test_an_object_opened_during_a_phone_preview_is_folded(make_ide, qt_app):
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    _settle(qt_app)
    assets = window.project_manager.current_project_data["assets"]
    window.open_object_editor("obj_player", assets["objects"]["obj_player"])
    _settle(qt_app)
    editor = _object_editor(window)
    assert _fold_button(editor) is not None and not editor.properties_panel.isVisible()
    _set_preview(window, "computer")
    _settle(qt_app)
    assert _fold_button(editor) is None and editor.properties_panel.isVisible()
    assert not editor.properties_panel.is_wrapped()
    panel = editor.properties_panel                                 # the boxes are back on the one row
    middle = lambda w: w.mapTo(panel, w.rect().center()).y()
    assert abs(middle(panel.solid_checkbox) - middle(panel.sprite_combo)) < 6


def test_compact_blocks_are_sent_when_the_page_loads(qt_app, monkeypatch):
    from editors.object_editor.blockly_widget import BlocklyWidget
    pushed = []
    widget = BlocklyWidget.__new__(BlocklyWidget)
    widget._compact = True
    widget._page_ready = False
    widget.web_view = type("View", (), {"setVisible": lambda self, on: None})()
    for name in ("_set_blockly_language", "_push_category_colors", "_register_custom_blocks",
                 "_push_extension_events"):
        monkeypatch.setattr(BlocklyWidget, name, lambda self, *a: None)
    monkeypatch.setattr(BlocklyWidget, "_push_compact", lambda self: pushed.append(self._compact))
    try:
        widget.on_load_finished(True)
    except Exception:
        pass                                                    # later steps need a real page
    assert pushed == [True]


def test_the_block_page_has_a_compact_mode():
    for page in (ROOT / "editors/object_editor/blockly/blockly_workspace.html",
                 ROOT / "web/data/blockly/blockly_workspace.html"):
        text = page.read_text(encoding="utf-8")
        assert "function setCompact(on)" in text and "setCompact: setCompact" in text, page


def test_compact_blocks_are_pushed_to_a_ready_page(qt_app):
    from editors.object_editor.blockly_widget import BlocklyWidget
    sent = []

    class Page:
        def runJavaScript(self, js, *args):
            sent.append(js)

    class View:
        def page(self):
            return Page()
    widget = BlocklyWidget.__new__(BlocklyWidget)
    widget.web_view = View()
    widget._page_ready = False
    widget.set_compact(True)
    assert widget.is_compact() and sent == []                 # not ready: sent when the page loads
    widget._page_ready = True
    widget.set_compact(False)
    assert not widget.is_compact() and len(sent) == 1 and "setCompact(false)" in sent[0]
    widget.set_compact(True)
    assert "setCompact(true)" in sent[-1]


def test_the_fold_button_is_translated(qt_app):
    from PySide6.QtCore import QCoreApplication, QTranslator
    words = {"fr": "Propriétés", "de": "Eigenschaften", "ja": "プロパティ"}
    for lang, word in words.items():
        translators = []
        for qm in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.qm")):
            t = QTranslator()
            assert t.load(str(qm))
            qt_app.installTranslator(t)
            translators.append(t)
        try:
            assert QCoreApplication.translate("ObjectEditor", "Properties") == word
        finally:
            for t in translators:
                qt_app.removeTranslator(t)


# --------------------------------------------------------------------------- P5 lesson sheet

@pytest.fixture
def pick_lesson(monkeypatch):
    """Tutorials -> lesson 1, without the modal picker."""
    import json
    import widgets.tutorial_dialog as dialog_module
    lesson = json.loads((ROOT / "Tutorials" / "index.json").read_text(encoding="utf-8"))["tutorials"][0]

    class Picker:
        def __init__(self, *args, **kwargs):
            pass

        def exec(self):
            from PySide6.QtWidgets import QDialog
            return QDialog.Accepted

        def get_selected_tutorial(self):
            return dict(lesson)
    monkeypatch.setattr(dialog_module, "TutorialDialog", Picker)
    return lesson


def _sheet(window):
    from PySide6.QtWidgets import QFrame
    return window.findChild(QFrame, "PreviewLessonSheet")


def _show_button(window):
    from PySide6.QtWidgets import QPushButton
    return window.findChild(QPushButton, "PreviewLessonShow")


@pytest.mark.parametrize("device", ["phone", "phone-sideways"])
def test_a_lesson_opened_on_a_phone_covers_the_editor(make_ide, qt_app, pick_lesson, device):
    from PySide6.QtCore import QPoint, QRect
    window = make_ide("web")
    _set_preview(window, device)
    window.show_tutorials()
    _settle(qt_app)
    sheet = _sheet(window)
    assert sheet is not None and sheet.isVisible()
    assert window._tutorial_panel.parent() is sheet
    assert not window._tutorial_dock.isVisible()
    tabs = window.editor_tabs
    covered = QRect(sheet.mapTo(window, QPoint(0, 0)), sheet.size())
    assert covered.contains(QRect(tabs.mapTo(window, QPoint(0, 0)), tabs.size()))
    assert covered.right() < window.width()
    bar = window.findChild(__import__("PySide6.QtWidgets", fromlist=["QToolBar"]).QToolBar, "MainToolbar")
    assert covered.top() >= bar.mapTo(window, QPoint(0, bar.height())).y()     # the toolbar stays usable
    status = window.statusBar()
    if status.isVisible():                                          # (sideways it shows only with a message)
        assert covered.bottom() < status.mapTo(window, QPoint(0, 0)).y()      # so does the status bar
    assert not window._tutorial_panel.float_btn.isVisible()
    assert not _show_button(window).isVisible()


def test_back_to_the_editor_and_show_the_lesson_keep_the_page(make_ide, qt_app, pick_lesson):
    from PySide6.QtWidgets import QPushButton
    window = make_ide("web")
    _set_preview(window, "phone")
    window.show_tutorials()
    _settle(qt_app)
    panel = window._tutorial_panel
    panel.next_page()
    panel.next_page()
    page = panel.current_page_index
    assert page == 2
    back = window.findChild(QPushButton, "PreviewLessonBack")
    assert back.text() == "Back to the editor"
    back.click()
    _settle(qt_app)
    assert not _sheet(window).isVisible() and window.editor_tabs.isVisible()
    show = _show_button(window)
    assert show.isVisible() and show.text() == "📖 Show the lesson"
    assert window.statusBar().isAncestorOf(show)
    show.click()
    _settle(qt_app)
    assert _sheet(window).isVisible() and not show.isVisible()
    assert panel.current_page_index == page
    _set_preview(window, "phone-sideways")                          # turning keeps the sheet and page
    _settle(qt_app)
    assert _sheet(window).isVisible() and panel.parent() is _sheet(window)
    assert panel.current_page_index == page


def test_a_docked_lesson_moves_into_the_sheet_and_back(make_ide, qt_app, pick_lesson):
    import desktop_layout
    window = make_ide("web")
    window.show_tutorials()
    _settle(qt_app)
    panel = window._tutorial_panel
    panel.next_page()
    before = desktop_layout.layout_snapshot(window)
    assert window._tutorial_dock.isVisible()
    _set_preview(window, "phone")
    _settle(qt_app)
    assert _sheet(window).isVisible() and panel.parent() is _sheet(window)
    _set_preview(window, "computer")
    _settle(qt_app)
    assert _sheet(window) is None and _show_button(window) is None
    assert window._tutorial_dock.widget() is panel and window._tutorial_dock.isVisible()
    assert panel.float_btn.isVisible()
    assert panel.current_page_index == 1
    assert desktop_layout.layout_snapshot(window) == before


@pytest.mark.parametrize("device", ["computer", "tablet"])
def test_a_tablet_or_computer_keeps_the_dock(make_ide, qt_app, pick_lesson, device):
    window = make_ide("web")
    _set_preview(window, device)
    window.show_tutorials()
    _settle(qt_app)
    assert _sheet(window) is None and _show_button(window) is None
    assert window._tutorial_dock.isVisible() and window._tutorial_dock.widget() is window._tutorial_panel


def test_a_floated_lesson_stays_in_its_window(make_ide, qt_app, pick_lesson):
    window = make_ide("web")
    window.show_tutorials()
    window._toggle_tutorial_float()
    _settle(qt_app)
    _set_preview(window, "phone")
    window.show_tutorials()
    _settle(qt_app)
    assert not _sheet(window).isVisible()
    assert window._tutorial_panel.parent() is not _sheet(window)
    window._tutorial_detached_window.close()
    _settle(qt_app)


def test_a_drawer_opens_over_the_sheet_and_the_sheet_stays(make_ide, qt_app, pick_lesson):
    window = make_ide("web")
    _set_preview(window, "phone")
    window.show_tutorials()
    _settle(qt_app)
    window.open_drawer("tree")
    _settle(qt_app)
    assert window.findChild(__import__("PySide6.QtWidgets", fromlist=["QFrame"]).QFrame,
                            "PreviewTreeDrawer").isVisible()
    window.close_drawer()
    _settle(qt_app)
    assert _sheet(window).isVisible()
    window.show_lesson_sheet(False)
    window.open_drawer("properties")
    _show_button(window).click()                                 # showing the lesson puts the drawer away
    _settle(qt_app)
    assert window.open_drawer_name() is None and _sheet(window).isVisible()


# --------------------------------------------------------------------------- P6 other editors fit

EDITOR_KINDS = [("maze_2", "rooms", "open_room_editor"), ("maze_2", "sprites", "open_sprite_editor"),
                ("maze_2", "backgrounds", "open_background_editor"), ("maze_2", "sounds", "open_sound_editor"),
                ("maze_2", "fonts", "open_font_editor"), ("treasure", "scripts", "open_script_editor")]
D6_NOTE = "On a phone the web editor shows this editor differently."


@pytest.fixture
def example_ide(make_ide, tmp_path):
    """The IDE with a copy of an example open, and one of its assets' editors."""
    import shutil

    def build(example, kind, opener):
        window = make_ide("web", open_object=False)
        project = tmp_path / f"{example}_{kind}"
        shutil.copytree(ROOT / "examples" / example, project)
        window.load_project(str(project))
        assets = window.project_manager.current_project_data["assets"]
        name = sorted(assets[kind])[0]
        getattr(window, opener)(name, assets[kind][name])
        return window, window.editor_tabs.currentWidget()
    return build


def _squeezed(page, window):
    """Visible widgets of a page that stick out of it, outside any scroll area, and the page's body
    when it is smaller than it needs."""
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QAbstractScrollArea, QWidget
    bad = []
    for widget in page.findChildren(QWidget):
        if not widget.isVisible():
            continue
        p = widget.mapTo(page, QPoint(0, 0))
        if p.x() >= -1 and p.y() >= -1 and p.x() + widget.width() <= page.width() + 1 \
                and p.y() + widget.height() <= page.height() + 1:
            continue
        ancestor = widget.parentWidget()
        while ancestor is not None and ancestor is not page and not isinstance(ancestor, QAbstractScrollArea):
            ancestor = ancestor.parentWidget()
        if ancestor is page or ancestor is None:
            bad.append(f"{type(widget).__name__} {p.x()},{p.y()} {widget.width()}x{widget.height()}")
    body = getattr(page, "_preview_scroll", None)
    if body is not None:
        hint = body[0].minimumSizeHint()
        if body[0].width() < hint.width() or body[0].height() < hint.height():
            bad.append(f"body {body[0].width()}x{body[0].height()} < {hint.width()}x{hint.height()}")
        viewport = body[1].viewport()                  # and it fills the page where it fits
        if body[0].width() < viewport.width() or body[0].height() < viewport.height():
            bad.append(f"body {body[0].width()}x{body[0].height()} smaller than the page")
    return bad


@pytest.mark.parametrize("example,kind,opener", EDITOR_KINDS, ids=[k for _, k, _ in EDITOR_KINDS])
def test_each_other_editor_fits_every_device(example_ide, qt_app, example, kind, opener):
    import desktop_layout
    from widgets.preview_scroll import is_scrolled
    window, page = example_ide(example, kind, opener)
    _settle(qt_app)
    before = desktop_layout.layout_snapshot(window)
    for device in ("tablet", "phone", "phone-sideways"):
        _set_preview(window, device)
        _settle(qt_app)
        assert window.editor_tabs.currentWidget() is page
        assert is_scrolled(page) == (device != "tablet"), device
        assert not desktop_layout.measure(window)["parts"]["editor"]["cut_off"], device
        assert _squeezed(page, window) == [], (device, _squeezed(page, window))
        if device == "tablet":                     # nothing to scroll: it fits as it is
            hint = page.minimumSizeHint()
            assert hint.width() <= page.width() and hint.height() <= page.height()
    _set_preview(window, "computer")
    _settle(qt_app)
    assert desktop_layout.layout_snapshot(window) == before
    assert window._open_key(page) in window.open_editors                 # still the same open editor


def test_the_d6_note_appears_only_for_those_editors_on_a_phone(example_ide, qt_app):
    window, page = example_ide("maze_2", "rooms", "open_room_editor")
    _set_preview(window, "tablet")
    _settle(qt_app)
    assert window.statusBar().currentMessage() != D6_NOTE
    _set_preview(window, "phone")
    _settle(qt_app)
    assert window.statusBar().currentMessage() == D6_NOTE
    window.statusBar().clearMessage()
    window.editor_tabs.setCurrentIndex(0)                                  # the Welcome tab
    _settle(qt_app)
    assert window.statusBar().currentMessage() == ""
    window.editor_tabs.setCurrentWidget(page)
    _settle(qt_app)
    assert window.statusBar().currentMessage() == D6_NOTE


def test_an_editor_opened_on_a_phone_scrolls(example_ide, qt_app):
    from widgets.preview_scroll import is_scrolled
    window, room = example_ide("maze_2", "rooms", "open_room_editor")
    _set_preview(window, "phone")
    assets = window.project_manager.current_project_data["assets"]
    name = sorted(assets["fonts"])[0]
    window.open_font_editor(name, assets["fonts"][name])
    _settle(qt_app)
    font = window.editor_tabs.currentWidget()
    assert font is not room and is_scrolled(font)
    assert _squeezed(font, window) == []
    _set_preview(window, "computer")
    _settle(qt_app)
    assert not is_scrolled(font) and not is_scrolled(room)


def test_the_welcome_tab_stacks_on_a_phone(make_ide, qt_app):
    from PySide6.QtCore import QPoint
    from widgets.welcome_tab import WelcomeTab
    window = make_ide("web", open_object=False)
    window.editor_tabs.setCurrentIndex(0)
    page = window.editor_tabs.currentWidget()
    assert isinstance(page, WelcomeTab)
    left, right = (page._body.itemAt(i).widget() for i in range(2))
    for device in ("phone", "phone-sideways"):
        _set_preview(window, device)
        _settle(qt_app)
        assert right.mapTo(page, QPoint(0, 0)).y() > left.mapTo(page, QPoint(0, 0)).y() + left.height() - 1
        assert page._title.wordWrap()
        assert _squeezed(page, window) == []
        body = page._preview_scroll[0]
        assert body.width() <= page.width()                                 # no sideways scrolling
    _set_preview(window, "tablet")
    _settle(qt_app)
    assert right.mapTo(page, QPoint(0, 0)).x() > left.mapTo(page, QPoint(0, 0)).x() + left.width() - 1
    assert not page._title.wordWrap()


def test_the_frame_strip_grows_with_touch_sized_buttons(qt_app):
    import conftest
    from editors.sprite_editor.sprite_frames import FrameTimeline, _THUMB_SIZE
    strip = FrameTimeline()
    strip.show()
    _settle(qt_app)
    assert strip.maximumHeight() == _THUMB_SIZE + 60                        # as before, at desktop size
    strip.setStyleSheet("QPushButton { min-height: 44px; }")
    _settle(qt_app)
    assert strip.maximumHeight() >= strip.layout().minimumSize().height() > _THUMB_SIZE + 60
    strip.setStyleSheet("")
    _settle(qt_app)
    assert strip.maximumHeight() == _THUMB_SIZE + 60
    conftest.dispose_qt_widget(strip)


def test_scrolling_a_page_keeps_its_widgets_and_hidden_ones(qt_app):
    import conftest
    from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
    from widgets.preview_scroll import is_scrolled, set_scrolled
    page = QWidget()
    layout = QVBoxLayout(page)
    shown, hidden = QLabel("shown"), QLabel("hidden")
    layout.addWidget(shown)
    layout.addWidget(hidden)
    hidden.hide()
    page.show()
    _settle(qt_app)
    set_scrolled(page, True)
    _settle(qt_app)
    assert is_scrolled(page) and shown.isVisible() and not hidden.isVisible()
    assert page.layout() is not layout and page.isAncestorOf(shown)
    set_scrolled(page, True)                                                # twice is once
    set_scrolled(page, False)
    _settle(qt_app)
    assert not is_scrolled(page) and page.layout() is layout
    assert shown.parentWidget() is page and shown.isVisible() and not hidden.isVisible()
    conftest.dispose_qt_widget(page)


# --------------------------------------------------------------------------- P7 Test Game on a phone

ENGINE = ROOT / "export" / "HTML5" / "templates" / "engine.js"


def _wait_for(qt_app, condition, seconds=20.0):
    import time
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        qt_app.processEvents()
        value = condition()
        if value:
            return value
        time.sleep(0.02)
    return condition()


def _js(qt_app, view, code, seconds=10.0):
    box = []
    view.page().runJavaScript(code, 0, lambda result: box.append(result))
    _wait_for(qt_app, lambda: box, seconds)
    assert box, code
    return box[0]


@pytest.fixture
def game_runs(monkeypatch):
    """Records which Test Game ran: the computer's (pygame) one is never started for real."""
    from core.ide._test_game import TestGameMixin
    ran = []
    monkeypatch.setattr(TestGameMixin, "_run_project_json", lambda self, path: ran.append("computer"))
    return ran


def test_the_engine_can_force_the_on_screen_buttons():
    text = ENGINE.read_text(encoding="utf-8")
    assert "get('touch') === '1'" in text
    assert "const isTouchDevice = forced ||" in text
    web = (ROOT / "web" / "data" / "runtime" / "engine.js").read_text(encoding="utf-8")
    assert "get('touch') === '1'" in web and "const isTouchDevice = forced ||" in web   # the web editor's copy


@pytest.mark.parametrize("device", ["computer", "tablet"])
def test_computer_and_tablet_keep_the_computer_game(make_ide, qt_app, game_runs, device):
    window = make_ide("web", open_object=False)
    _set_preview(window, device)
    window.test_game()
    _settle(qt_app)
    assert game_runs == ["computer"] and not window.phone_game_running()


def test_a_phone_plays_the_web_game_with_its_buttons(make_ide, qt_app, game_runs):
    from PySide6.QtCore import QPoint, QRect
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    window.open_drawer("tree")
    window.test_game()
    _settle(qt_app)
    assert game_runs == [] and window.phone_game_running()
    assert window.open_drawer_name() is None                              # the game has the screen
    game = window._phone_game
    view, frame = game["view"], game["frame"]
    assert game["url"].query() == "touch=1" and game["url"].isLocalFile()
    page = Path(game["url"].toLocalFile())
    assert page.exists() and page.parent == game["folder"]
    covered = QRect(frame.mapTo(window, QPoint(0, 0)), frame.size())
    assert covered == window._drawer_area()
    ready = "typeof game !== 'undefined' && !!game.currentRoom"
    assert _wait_for(qt_app, lambda: _js(qt_app, view, ready))
    assert _js(qt_app, view, "document.body.classList.contains('touch')")
    assert _js(qt_app, view, "getComputedStyle(document.getElementById('touchControls')).display") == "flex"
    player = "game.currentRoom.instances.filter(i => i.name === 'obj_player')[0].x"
    start = _js(qt_app, view, player)
    _js(qt_app, view, "document.querySelector('#touchControls [data-key=right]')"
                      ".dispatchEvent(new MouseEvent('mousedown', {bubbles: true})), true")
    assert _wait_for(qt_app, lambda: _js(qt_app, view, player) > start + 20), "the tapped arrow moved nothing"
    _js(qt_app, view, "document.querySelector('#touchControls [data-key=right]')"
                      ".dispatchEvent(new MouseEvent('mouseup', {bubbles: true})), true")
    folder = game["folder"]
    game["stop"].click()
    _settle(qt_app)
    assert not window.phone_game_running() and not folder.exists()
    assert window.findChild(type(frame), "PreviewGameSheet") is None


def test_the_phone_game_is_the_normal_export(make_ide, qt_app, game_runs, tmp_path):
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    from export.HTML5.html5_exporter import HTML5Exporter
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    window.test_game()
    _settle(qt_app)
    built = Path(window._phone_game["url"].toLocalFile()).read_bytes()
    exporter = HTML5Exporter()
    assert exporter.export(Path(window.current_project_path), tmp_path / "normal", {})
    normal = Path(exporter.last_output_file).read_bytes()
    assert _unzipped(normal) == _unzipped(built)                        # the same page: no switch baked in


def _unzipped(page):
    """The page with each embedded gzip payload unzipped: gzip stamps the second it was made."""
    import base64
    import gzip
    import re
    return re.sub(rb'decompressData\("([A-Za-z0-9+/=]+)"\)',
                  lambda m: b"decompressData(" + gzip.decompress(base64.b64decode(m.group(1))) + b")", page)
    window.stop_phone_game()


def test_leaving_the_phone_stops_the_game(make_ide, qt_app, game_runs):
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    window.test_game()
    _settle(qt_app)
    folder = window._phone_game["folder"]
    _set_preview(window, "phone-sideways")                                # turning keeps it
    _settle(qt_app)
    assert window.phone_game_running()
    assert window._phone_game["frame"].geometry() == window._drawer_area()
    _set_preview(window, "tablet")
    _settle(qt_app)
    assert not window.phone_game_running() and not folder.exists()


def test_a_second_test_game_replaces_the_first(make_ide, qt_app, game_runs):
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    window.test_game()
    first = window._phone_game["folder"]
    window.test_game()
    _settle(qt_app)
    assert not first.exists() and window._phone_game["folder"].exists()
    frames = [w for w in window.findChildren(type(window._phone_game["frame"]))
              if w.objectName() == "PreviewGameSheet"]
    assert len(frames) == 1
    window.stop_phone_game()


FALLBACKS = {
    "no_web_view": "The web view (QtWebEngine) is not installed, so the game runs on the computer.",
    "python": "This game uses Python, which is not downloaded for web games yet, so the game runs on the computer.",
    "export_fails": "The web game could not be built (disk full), so the game runs on the computer.",
}


@pytest.mark.parametrize("case", list(FALLBACKS))
def test_the_phone_game_falls_back_and_says_why(make_ide, qt_app, game_runs, monkeypatch, case):
    import tempfile
    import export.HTML5.html5_exporter as exporter_module
    from export.HTML5 import pyodide_bundle
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    made = []
    real_mkdtemp = tempfile.mkdtemp
    monkeypatch.setattr(tempfile, "mkdtemp", lambda *a, **k: made.append(real_mkdtemp(*a, **k)) or made[-1])
    if case == "no_web_view":
        monkeypatch.setitem(sys.modules, "PySide6.QtWebEngineWidgets", None)
    elif case == "python":
        monkeypatch.setattr(exporter_module, "project_needs_python", lambda data: True)
        monkeypatch.setattr(pyodide_bundle, "is_cached", lambda *a, **k: False)
    else:
        def fail(self, *args, **kwargs):
            self.last_error_message = "disk full"
            return False
        monkeypatch.setattr(exporter_module.HTML5Exporter, "export", fail)
    window.test_game()
    _settle(qt_app)
    assert game_runs == ["computer"] and not window.phone_game_running()
    assert window.statusBar().currentMessage() == FALLBACKS[case]
    assert all(not Path(folder).exists() for folder in made)              # nothing left behind


def test_the_offline_python_copy_is_used_when_there_is_one(make_ide, qt_app, game_runs, monkeypatch):
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    import export.HTML5.html5_exporter as exporter_module
    from export.HTML5 import pyodide_bundle
    window = make_ide("web", open_object=False)
    _set_preview(window, "phone")
    settings = []
    monkeypatch.setattr(exporter_module, "project_needs_python", lambda data: True)
    monkeypatch.setattr(pyodide_bundle, "is_cached", lambda *a, **k: True)
    real = exporter_module.HTML5Exporter.export

    def spy(self, project, out, export_settings=None, progress_callback=None):
        settings.append(dict(export_settings or {}))
        return real(self, project, out, {}, progress_callback)         # without the (large) embedded Python
    monkeypatch.setattr(exporter_module.HTML5Exporter, "export", spy)
    window.test_game()
    _settle(qt_app)
    assert settings == [{"offline_pyodide": True}] and window.phone_game_running()
    window.stop_phone_game()


# --------------------------------------------------------------------------- P8 sideways phone

def _blocks_height(window):
    return _object_editor(window).blockly_tab.blockly_widget.height()


def _tab_row_ok(editor):
    bar = editor.center_tabs.tabBar()
    return bar.isVisible() and bar.width() >= bar.sizeHint().width()          # no scroll arrows


def test_sideways_the_blocks_get_the_webs_height(make_ide, qt_app):
    window = make_ide("web")
    _set_preview(window, "phone-sideways")
    _settle(qt_app)
    assert (window.width(), window.height()) == (727, 393)
    assert _blocks_height(window) >= 220                                    # as on the web (U8)
    editor = _object_editor(window)
    assert editor.toolbar.parentWidget() is not editor                      # in the Blocks / List row
    assert editor.center_tabs.isAncestorOf(editor.toolbar)
    assert _tab_row_ok(editor)
    assert editor.toolbar.isVisible() and editor.toolbar.width() > 150      # Save, Undo... still there
    from PySide6.QtCore import QPoint
    y = lambda w: w.mapTo(window, QPoint(0, w.height() // 2)).y()
    assert abs(y(editor.toolbar) - y(editor.center_tabs.tabBar())) < 8     # one row


def test_an_iphone_se_sideways_still_fits(make_ide, qt_app, monkeypatch):
    import core.ide._device_preview as preview
    monkeypatch.setitem(preview.PREVIEW_SIZES, "phone-sideways", (568, 320))
    window = make_ide("web")
    _set_preview(window, "phone-sideways")
    _settle(qt_app)
    assert (window.width(), window.height()) == (568, 320)
    assert _blocks_height(window) >= 144                                    # the web's 9 rem
    editor = _object_editor(window)
    assert _tab_row_ok(editor)
    import desktop_layout
    assert not desktop_layout.measure(window)["parts"]["editor"]["cut_off"]


def test_turning_the_phone_moves_the_toolbar_back(make_ide, qt_app):
    window = make_ide("web")
    editor = _object_editor(window)
    _set_preview(window, "phone-sideways")
    _settle(qt_app)
    _set_preview(window, "phone")
    _settle(qt_app)
    assert editor.toolbar.parentWidget() is editor and editor.layout().indexOf(editor.toolbar) == 0
    from PySide6.QtCore import Qt
    assert editor.center_tabs.cornerWidget(Qt.Corner.TopLeftCorner) is None
    assert _tab_row_ok(editor)


def test_sideways_the_status_bar_shows_only_with_a_message(make_ide, qt_app, pick_lesson):
    window = make_ide("web")
    bar = window.statusBar()
    bar.clearMessage()
    _set_preview(window, "phone")
    _settle(qt_app)
    assert bar.isVisible()                                                  # upright: unchanged
    _set_preview(window, "phone-sideways")
    _settle(qt_app)
    assert not bar.isVisible()
    blocks = _blocks_height(window)
    bar.showMessage("Saved")
    _settle(qt_app)
    assert bar.isVisible()
    bar.clearMessage()
    _settle(qt_app)
    assert not bar.isVisible() and _blocks_height(window) == blocks
    window.show_tutorials()
    _settle(qt_app)
    window.show_lesson_sheet(False)                                         # "Show the lesson" is in it
    _settle(qt_app)
    bar.clearMessage()
    _settle(qt_app)
    assert bar.isVisible() and _show_button(window).isVisible()
    window.show_lesson_sheet(True)
    _settle(qt_app)
    assert not bar.isVisible()
    _set_preview(window, "computer")
    _settle(qt_app)
    assert bar.isVisible()
    bar.showMessage("x")
    bar.clearMessage()
    _settle(qt_app)
    assert bar.isVisible()                                                  # the computer keeps it


# --------------------------------------------------------------------------- P9 docs

WIKI_LANGS = ["en", "fr", "de", "es", "it", "pt", "ru", "sl", "uk"]


@pytest.mark.parametrize("lang", WIKI_LANGS)
def test_the_wiki_page_quotes_the_preview_words(qt_app, lang):
    from PySide6.QtCore import QCoreApplication, QTranslator
    page = (ROOT / "wiki" / ("Web-Editor.md" if lang == "en" else f"Web-Editor_{lang}.md")).read_text(encoding="utf-8")
    translators = []
    for qm in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.qm")) if lang != "en" else []:
        t = QTranslator()
        assert t.load(str(qm))
        qt_app.installTranslator(t)
        translators.append(t)
    try:
        words = [QCoreApplication.translate("PyGameMakerIDE", w) for w in
                 ("Preview as", "Computer", "Tablet", "Phone", "Phone sideways", "Back to the editor",
                  "Show the lesson")]
        words.append(QCoreApplication.translate("ObjectEditor", "Properties") + " ▸")
        missing = [w for w in words if f"**{w}" not in page and f"{w}**" not in page]
        assert not missing, (lang, missing)
        assert page.index("desktop-web-style.png") < page.index(words[0])   # in the Web style section
    finally:
        for t in translators:
            qt_app.removeTranslator(t)


def test_the_changelog_and_qa_checklist_mention_the_preview():
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    # Under [Unreleased] until a release, then under that release's heading.
    sections = changelog.split("\n## [")[1:]
    assert any("Preview as" in s and "DESKTOP_PHONE_PREVIEW_PLAN.md" in s for s in sections)
    qa = (ROOT / "docs" / "RELEASE_QA_CHECKLIST.md").read_text(encoding="utf-8")
    assert "Preview as" in qa and "beside a real phone" in qa
