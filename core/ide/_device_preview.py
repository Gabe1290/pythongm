"""Preview as Tablet / Phone / Phone sideways (docs/DESKTOP_PHONE_PREVIEW_PLAN.md).

In Web style only, the ☰ menu has a **Preview as** submenu. A preview holds the window at a
device's size (logical pixels, tools/desktop_layout.DEVICES) and gives it the web editor's touch
sizes; later units fold the panes the way the web editor does on that device. **Computer** gives
back exactly the window there was before (the plan's D9, pinned by
tests/test_desktop_phone_preview.py). A preview is never saved: closing the IDE leaves it first, so
the next start is on Computer.
"""
from PySide6.QtCore import QEvent, QObject, QPoint, QRect, Qt, QUrl
from PySide6.QtGui import QAction, QActionGroup, QKeySequence, QShortcut
from PySide6.QtWidgets import QFrame, QPushButton, QVBoxLayout, QWidget, QWidgetAction

# The preview sizes; the same devices as tools/desktop_layout.DEVICES (a test keeps them equal).
PREVIEW_SIZES = {
    "tablet": (768, 1024),
    "phone": (393, 727),
    "phone-sideways": (727, 393),
}
PREVIEW_DEVICES = ("computer",) + tuple(PREVIEW_SIZES)
# The web editor's phone layout (web/src/phone_toolbar.js PHONE_QUERY: 640 px wide or less, or 500 px tall
# or less on a touch screen) covers a phone either way up; a tablet keeps the full toolbar.
PHONE_DEVICES = ("phone", "phone-sideways")
# What stays on a phone's toolbar, in the web's order (as the web editor shows it on a phone): the tree
# drawer, Save Project, Test Game, the properties drawer, then ☰. Everything else moves to the top of ☰.
PHONE_TOOLBAR = ("preview_tree_toggle", "save_project", "test_game", "preview_properties_toggle")

# The web editor's touch sizes (web/index.html, `pointer: coarse`): 44 px buttons and tree rows, a
# bigger tab close button. A window style sheet, added while a preview is on and taken off after.
TOUCH_STYLE = """
QToolBar#MainToolbar QToolButton { min-width: 44px; min-height: 44px; }
QTreeView::item { min-height: 44px; }
QTabBar::tab { min-height: 40px; }
QTabBar::close-button { width: 24px; height: 24px; }
QPushButton { min-height: 44px; }
QLineEdit, QComboBox, QAbstractSpinBox { min-height: 36px; }
"""


# The drawers' widths, as on the web editor (web/src/panes.js DEFAULTS: tree 250, properties 300). The
# web also caps them at 85 % of the screen, which never bites at the preview's device sizes.
DRAWER_WIDTHS = {"tree": 250, "properties": 300}


class _SplitterWatcher(QObject):
    """Keeps the drawers laid over the splitter when it moves or resizes. Only the splitter is
    watched: an application-wide Python event filter made PySide wrap every object that got an
    event, and crashed on a half-built one (opening a room with a drawer out, 2027-01-01)."""

    def __init__(self, window):
        super().__init__(window)
        self._window = window

    def eventFilter(self, obj, event):
        if event.type() in (QEvent.Type.Resize, QEvent.Type.Move):
            self._window._place_drawers()
        return False


class _DrawerCover(QWidget):
    """While a drawer is out, a see-through cover over the rest of the window: a press on it puts the
    drawer away, as a press outside the drawer does on the web. A press on the other drawer's
    toolbar button opens that one instead."""

    def __init__(self, window):
        super().__init__(window)
        self.setObjectName("PreviewDrawerCover")
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self._window = window

    def mousePressEvent(self, event):
        self._window._cover_pressed(event.position().toPoint())
        event.accept()


class DevicePreviewMixin:

    _preview_device = "computer"
    _preview_saved = None
    _drawer_frames = None
    _drawer_saved = None
    _open_drawer = None
    _drawer_actions = ()
    _phone_saved = None
    _lesson_sheet = None
    _phone_game = None

    # ------------------------------------------------------------------ menu

    def _preview_labels(self):
        return {
            "computer": self.tr("Computer"),
            "tablet": self.tr("Tablet"),
            "phone": self.tr("Phone"),
            "phone-sideways": self.tr("Phone sideways"),
        }

    def _add_preview_menu(self, menu):
        """Adds Preview as ▸ Computer / Tablet / Phone / Phone sideways to the ☰ menu (rebuilt, with
        the current device checked, whenever the toolbar is refilled)."""
        menu.addSeparator()
        submenu = menu.addMenu(self.tr("Preview as"))
        submenu.menuAction().setObjectName("preview_menu")
        group = QActionGroup(submenu)
        group.setExclusive(True)
        self._preview_actions = {}
        for device, label in self._preview_labels().items():
            action = QAction(label, submenu)
            action.setObjectName(f"preview_{device.replace('-', '_')}")
            action.setCheckable(True)
            action.setChecked(device == self._preview_device)
            action.triggered.connect(lambda _checked=False, d=device: self.set_device_preview(d))
            group.addAction(action)
            submenu.addAction(action)
            self._preview_actions[device] = action
        return submenu

    # ------------------------------------------------------------------ switching

    def device_preview(self):
        return self._preview_device

    def _preview_screen_size(self):
        """The room the screen leaves for the window's contents (the frame taken off)."""
        screen = self.screen()
        if screen is None:
            return None
        available = screen.availableGeometry()
        frame = self.frameGeometry()
        inner = self.geometry()
        return (available.width() - (frame.width() - inner.width()),
                available.height() - (frame.height() - inner.height()))

    def set_device_preview(self, device):
        """Holds the window at `device`'s size, or gives back the computer window."""
        if device not in PREVIEW_DEVICES:
            raise ValueError(f"unknown device {device!r}")
        if device == self._preview_device:
            return
        if device not in PHONE_DEVICES:
            self.stop_phone_game()
            self._leave_lesson_sheet()
            self._leave_phone_toolbar()
        if device == "computer":
            self._leave_drawers()
            self._leave_preview()
        else:
            if self._preview_device == "computer":
                self._enter_preview()
                self._enter_drawers()
            if device in PHONE_DEVICES:
                self._enter_phone_toolbar()
            self._size_for(device)
            if device in PHONE_DEVICES:
                self._enter_lesson_sheet()
        self._preview_device = device
        self._sync_status_bar()
        self._sync_editors()
        for name, action in getattr(self, "_preview_actions", {}).items():
            try:
                action.setChecked(name == device)
            except RuntimeError:                      # a refill replaced the menu
                pass

    def _enter_preview(self):
        g = self.geometry()
        self._preview_saved = {
            "maximized": self.isMaximized(),
            "fullscreen": self.isFullScreen(),
            "geometry": QRect(g),
            "minimum": self.minimumSize(),
            "maximum": self.maximumSize(),
            "stylesheet": self.styleSheet(),
        }
        if self.isMaximized() or self.isFullScreen():
            self.showNormal()
        self.setStyleSheet(self._preview_saved["stylesheet"] + TOUCH_STYLE)
        self._show_toolbar_title(False)

    def _title_action(self):
        """The toolbar's "PyGameMaker" title. As on the web, a touch screen hides it, so the buttons
        keep one row (web/index.html; WEB_MOBILE_LAYOUT_PLAN U2)."""
        from PySide6.QtWidgets import QToolBar
        bar = self.findChild(QToolBar, "MainToolbar")
        if bar is None:
            return None
        return next((a for a in bar.actions() if bar.widgetForAction(a) is not None
                     and bar.widgetForAction(a).objectName() == "WebStyleTitle"), None)

    def _show_toolbar_title(self, visible):
        action = self._title_action()
        if action is not None:
            action.setVisible(visible)

    def _size_for(self, device):
        width, height = PREVIEW_SIZES[device]
        room = self._preview_screen_size()
        message = ""
        if room is not None and (width > room[0] or height > room[1]):
            width, height = min(width, room[0]), min(height, room[1])
            message = self.tr("The screen is too small for this device: the preview is {0} x {1}.").format(
                width, height)
        self.setMinimumSize(0, 0)
        self.setMaximumSize(16777215, 16777215)
        self.setFixedSize(width, height)
        if message and hasattr(self, "update_status"):
            self.update_status(message)

    def _leave_preview(self):
        saved = self._preview_saved or {}
        self._preview_saved = None
        self._show_toolbar_title(True)
        self.setStyleSheet(saved.get("stylesheet", ""))
        self.setMinimumSize(0, 0)
        self.setMaximumSize(16777215, 16777215)
        if "minimum" in saved:
            self.setMinimumSize(saved["minimum"])
            self.setMaximumSize(saved["maximum"])
        if "geometry" in saved:
            self.setGeometry(saved["geometry"])
        if saved.get("fullscreen"):
            self.showFullScreen()
        elif saved.get("maximized"):
            self.showMaximized()

    # ------------------------------------------------------------------ drawers (P2)
    #
    # Under 1100 px the web editor's tree and properties pane leave the row and slide in over the
    # editor, opened by two toolbar buttons (web/src/drawers.js). Every preview device is narrower
    # than that, so every preview has the drawers.

    def _drawer_panels(self):
        return {"tree": self.asset_tree.parentWidget(), "properties": self.right_panel_stack}

    def _drawer_buttons(self):
        from PySide6.QtWidgets import QToolBar
        bar = self.findChild(QToolBar, "MainToolbar")
        if bar is None:
            return {}
        return {name: bar.widgetForAction(action) for name, action in self._drawer_toggle_actions().items()}

    def _drawer_toggle_actions(self):
        return {a.objectName().split("_")[1]: a for a in self._drawer_actions if not a.isSeparator()}

    def _enter_drawers(self):
        splitter = self.main_splitter
        panels = self._drawer_panels()
        self._drawer_saved = {
            "sizes": splitter.sizes(),
            "collapsible": [splitter.isCollapsible(i) for i in range(splitter.count())],
            "visible": {name: panel.isVisibleTo(self) for name, panel in panels.items()},
        }
        self._drawer_frames = {}
        for name, panel in panels.items():
            frame = QFrame(self)
            frame.setObjectName(f"Preview{name.capitalize()}Drawer")
            frame.setFrameShape(QFrame.Shape.StyledPanel)
            frame.setAutoFillBackground(True)
            layout = QVBoxLayout(frame)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(panel)                  # takes it out of the splitter
            panel.setVisible(True)
            frame.hide()
            self._drawer_frames[name] = frame
        self._drawer_cover = _DrawerCover(self)
        self._drawer_cover.hide()
        self._drawer_escape = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        self._drawer_escape.setContext(Qt.ShortcutContext.WindowShortcut)
        self._drawer_escape.activated.connect(self.close_drawer)
        self._drawer_escape.setEnabled(False)
        self._drawer_watcher = _SplitterWatcher(self)
        splitter.installEventFilter(self._drawer_watcher)
        self.asset_tree.asset_double_clicked.connect(self._close_tree_after_open)
        self._add_drawer_buttons()
        self._place_drawers()

    def _leave_drawers(self):
        if self._drawer_frames is None:
            return
        self.close_drawer()
        self.main_splitter.removeEventFilter(self._drawer_watcher)
        for helper in (self._drawer_watcher, self._drawer_escape, self._drawer_cover):
            helper.setParent(None)
            helper.deleteLater()
        self._drawer_watcher = self._drawer_escape = self._drawer_cover = None
        try:
            self.asset_tree.asset_double_clicked.disconnect(self._close_tree_after_open)
        except (RuntimeError, TypeError):
            pass
        self._remove_drawer_buttons()
        splitter = self.main_splitter
        panels = self._drawer_panels()
        saved = self._drawer_saved
        splitter.insertWidget(0, panels["tree"])
        splitter.insertWidget(2, panels["properties"])
        for i, collapsible in enumerate(saved["collapsible"]):
            splitter.setCollapsible(i, collapsible)
        for name, panel in panels.items():
            panel.setVisible(saved["visible"][name])
        splitter.setSizes(saved["sizes"])
        for frame in self._drawer_frames.values():
            frame.setParent(None)
            frame.deleteLater()
        self._drawer_frames = None
        self._drawer_saved = None

    def _drawer_width(self, name):
        return min(max(DRAWER_WIDTHS[name], self._drawer_panels()[name].minimumWidth()),
                   self.main_splitter.width())

    def _drawer_area(self):
        """The splitter's rectangle in the window's coordinates (the drawers are the window's children)."""
        splitter = self.main_splitter
        return QRect(splitter.mapTo(self, QPoint(0, 0)), splitter.size())

    def _place_drawers(self):
        for sheet in (self._lesson_sheet, self._phone_game):
            if sheet is not None:
                sheet["frame"].setGeometry(self._drawer_area())
        if not self._drawer_frames:
            return
        self._drawer_cover.setGeometry(self.rect())
        area = self._drawer_area()
        for name, frame in self._drawer_frames.items():
            width = self._drawer_width(name)
            x = area.left() if name == "tree" else area.right() + 1 - width
            frame.setGeometry(x, area.top(), width, area.height())

    def open_drawer(self, name):
        if self._drawer_frames is None or name not in self._drawer_frames:
            return
        if self._open_drawer and self._open_drawer != name:
            self.close_drawer()
        self._place_drawers()
        frame = self._drawer_frames[name]
        self._drawer_cover.show()
        self._drawer_cover.raise_()
        frame.show()
        frame.raise_()
        self._drawer_escape.setEnabled(True)
        self._open_drawer = name
        self._sync_drawer_buttons()

    def close_drawer(self):
        if self._open_drawer and self._drawer_frames:
            self._drawer_frames[self._open_drawer].hide()
            self._drawer_cover.hide()
            self._drawer_escape.setEnabled(False)
        self._open_drawer = None
        self._sync_drawer_buttons()

    def _cover_pressed(self, pos):
        was = self._open_drawer
        self.close_drawer()                           # the cover is hidden now
        under = self.childAt(pos)
        for name, button in self._drawer_buttons().items():
            if name != was and button is not None and under is not None and \
                    (under is button or button.isAncestorOf(under)):
                self.open_drawer(name)

    def toggle_drawer(self, name):
        if self._open_drawer == name:
            self.close_drawer()
        else:
            self.open_drawer(name)

    def open_drawer_name(self):
        return self._open_drawer

    def _close_tree_after_open(self, *_args):
        """As on the web, opening an asset from the tree drawer puts the drawer away."""
        if self._open_drawer == "tree":
            self.close_drawer()

    def _sync_drawer_buttons(self):
        for name, action in self._drawer_toggle_actions().items():
            try:
                action.setChecked(self._open_drawer == name)
            except RuntimeError:
                pass

    def _add_drawer_buttons(self):
        """The web's two drawer buttons, before the toolbar's spacer, after a separator."""
        from PySide6.QtWidgets import QToolBar
        from utils.web_style import web_icon
        from core.ide._menu_builder import _contrasting_icon_color
        bar = self.findChild(QToolBar, "MainToolbar")
        if bar is None:
            self._drawer_actions = ()
            return
        spacer = next((a for a in bar.actions()
                       if bar.widgetForAction(a) is not None
                       and bar.widgetForAction(a).objectName() == "WebStyleSpacer"), None)
        color = _contrasting_icon_color(bar.palette()).name()
        size = bar.iconSize().width()
        separator = QAction(bar)
        separator.setSeparator(True)
        separator.setObjectName("preview_drawer_separator")
        actions = [separator]
        for name, icon, tip in (("tree", "treeToggle", self.tr("Assets")),
                                ("properties", "propertiesToggle", self.tr("Properties"))):
            action = QAction(web_icon(icon, color, size), tip, bar)
            action.setObjectName(f"preview_{name}_toggle")
            action.setToolTip(tip)
            action.setCheckable(True)
            action.triggered.connect(lambda _checked=False, n=name: self.toggle_drawer(n))
            actions.append(action)
        if spacer is not None:
            bar.insertActions(spacer, actions)
        else:
            bar.addActions(actions)
        self._drawer_actions = tuple(actions)
        self._sync_drawer_buttons()

    def _remove_drawer_buttons(self):
        from PySide6.QtWidgets import QToolBar
        bar = self.findChild(QToolBar, "MainToolbar")
        for action in self._drawer_actions:
            try:
                if bar is not None:
                    bar.removeAction(action)
                action.deleteLater()
            except RuntimeError:
                pass
        self._drawer_actions = ()

    def _preview_after_toolbar_fill(self):
        """A language change refills the toolbar: hide the title again, put the drawer buttons back."""
        if self._preview_device != "computer":
            self._show_toolbar_title(False)
        if self._drawer_frames is not None:
            self._remove_drawer_buttons()               # the refill took them off the toolbar
            self._add_drawer_buttons()
        if self._phone_saved is not None:               # the refill built a fresh computer toolbar and menu
            self._phone_saved = None
            self._enter_phone_toolbar()

    # ------------------------------------------------------------------ phone toolbar (P3)
    #
    # web/src/phone_toolbar.js: on a phone the toolbar is one row -- tree, Test Game, Save Project,
    # properties, ☰ -- and the other buttons move to the top of the ☰ menu. They are the same actions
    # moved, not copies, so their shortcuts, names and handlers stay; leaving the phone puts each one
    # back where it was.

    def _toolbar_and_menu(self):
        from PySide6.QtWidgets import QToolBar, QToolButton
        bar = self.findChild(QToolBar, "MainToolbar")
        button = self.findChild(QToolButton, "WebStyleMenuButton")
        return bar, (button.menu() if button is not None else None)

    def _enter_phone_toolbar(self):
        if self._phone_saved is not None:
            return
        bar, menu = self._toolbar_and_menu()
        if bar is None or menu is None:
            return
        saved = list(bar.actions())
        # The title, the spacer and ☰ are widgets (QWidgetAction); every other action gets a plain button.
        widget_actions = [a for a in saved if isinstance(a, QWidgetAction)]
        kept = {a.objectName(): a for a in saved if a.objectName() in PHONE_TOOLBAR}
        moved = [a for a in saved if a not in widget_actions and a.objectName() not in PHONE_TOOLBAR
                 and not a.isSeparator()]
        for action in saved:
            if action not in widget_actions:
                bar.removeAction(action)
        spacer = next((a for a in widget_actions if bar.widgetForAction(a).objectName() == "WebStyleSpacer"), None)
        row = [kept[name] for name in PHONE_TOOLBAR if name in kept]
        if spacer is not None:
            bar.insertActions(spacer, row)
        else:
            bar.addActions(row)
        first = menu.actions()[0] if menu.actions() else None
        divider = QAction(menu)
        divider.setSeparator(True)
        divider.setObjectName("preview_phone_menu_separator")
        menu.insertActions(first, moved + [divider])
        self._phone_saved = {"toolbar": saved, "moved": moved, "divider": divider, "menu": menu}

    def _leave_phone_toolbar(self):
        saved = self._phone_saved
        if saved is None:
            return
        self._phone_saved = None
        bar, menu = self._toolbar_and_menu()
        try:
            for action in saved["moved"] + [saved["divider"]]:
                saved["menu"].removeAction(action)
        except RuntimeError:
            pass
        saved["divider"].deleteLater()
        if bar is None:
            return
        # The widget actions (title, spacer, ☰) never left the toolbar and kept their order: put every
        # other action back in front of the widget action that followed it.
        present = set(bar.actions())
        for action in list(bar.actions()):
            if not isinstance(action, QWidgetAction):
                bar.removeAction(action)
        pending = []
        for action in saved["toolbar"]:
            if action in present and isinstance(action, QWidgetAction):
                bar.insertActions(action, pending)
                pending = []
            else:
                pending.append(action)
        bar.addActions(pending)

    # ------------------------------------------------------------------ editors (P4)

    def _preview_editors(self):
        seen = []
        for editor in list(getattr(self, "open_editors", {}).values()) + \
                [self.editor_tabs.widget(i) for i in range(self.editor_tabs.count())]:
            if editor is not None and editor not in seen and hasattr(editor, "set_preview_device"):
                seen.append(editor)
        return seen

    def _sync_editors(self):
        """Each open editor with a device layout (the object editor: settings in two rows, and on a phone
        folded, with compact blocks) follows the preview; one opened later gets it when its tab is shown.
        On a phone every other tab page (the room, sprite, background, sound, font and script editors, the
        Welcome tab) scrolls instead of being squeezed (P6)."""
        for editor in self._preview_editors():
            editor.set_preview_device(self._preview_device)
        for index in range(self.editor_tabs.count()):
            self._scroll_page(self.editor_tabs.widget(index))
        self._note_unshaped_editor(self.editor_tabs.currentWidget())
        tabs = self.editor_tabs
        try:
            tabs.currentChanged.disconnect(self._preview_tab_shown)
        except (RuntimeError, TypeError):
            pass
        if self._preview_device != "computer":
            tabs.currentChanged.connect(self._preview_tab_shown)

    def _preview_tab_shown(self, index):
        editor = self.editor_tabs.widget(index)
        if self._preview_device != "computer" and hasattr(editor, "set_preview_device"):
            editor.set_preview_device(self._preview_device)
        self._scroll_page(editor)
        self._note_unshaped_editor(editor)

    def _note_unshaped_editor(self, page):
        """D6: the room, sprite, background, sound, font and script editors keep the desktop's layout in
        the preview; on a real phone the web editor shows them differently, and the status bar says so."""
        if self._preview_device in PHONE_DEVICES and page is not None \
                and not hasattr(page, "set_preview_device"):     # the Welcome tab and object editor have one
            self.statusBar().showMessage(
                self.tr("On a phone the web editor shows this editor differently."), 8000)

    def _scroll_page(self, page):
        from widgets.preview_scroll import set_scrolled
        if page is not None and not hasattr(page, "set_preview_device"):
            set_scrolled(page, self._preview_device in PHONE_DEVICES)

    # ------------------------------------------------------------------ lesson sheet (P5)
    # On a phone the web editor shows the lesson as a sheet over the editor, with "Back to the editor"
    # at its top and "📖 Show the lesson" in the status bar to bring it back (web U5). The desktop's
    # tutorial panel moves from its dock into such a sheet; the same page stays open.

    def _tutorial_docked(self):
        """The tutorial panel, when it is in its dock (not floated into its own window)."""
        panel = getattr(self, "_tutorial_panel", None)
        if panel is None or getattr(self, "_tutorial_detached_window", None) is not None:
            return None
        return panel

    def _enter_lesson_sheet(self):
        if self._lesson_sheet is not None:
            return
        frame = QFrame(self)
        frame.setObjectName("PreviewLessonSheet")
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        frame.setAutoFillBackground(True)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(4, 4, 4, 4)
        back = QPushButton(self.tr("Back to the editor"), frame)
        back.setObjectName("PreviewLessonBack")
        back.clicked.connect(lambda: self.show_lesson_sheet(False))
        layout.addWidget(back)
        frame.hide()
        show = QPushButton("📖 " + self.tr("Show the lesson"))
        show.setObjectName("PreviewLessonShow")
        show.setFlat(True)
        show.clicked.connect(lambda: self.show_lesson_sheet(True))
        self.statusBar().addPermanentWidget(show)
        show.hide()
        dock = getattr(self, "_tutorial_dock", None)
        self._lesson_sheet = {"frame": frame, "back": back, "show": show, "panel": None}
        if dock is not None and dock.isVisibleTo(self):
            self._lesson_into_sheet()

    def _lesson_into_sheet(self):
        """Moves a docked lesson into the sheet and shows it."""
        sheet = self._lesson_sheet
        panel = self._tutorial_docked()
        if sheet is None or panel is None:
            return
        if sheet["panel"] is None:
            sheet["float_visible"] = panel.float_btn.isVisibleTo(panel)
            sheet["frame"].layout().addWidget(panel)      # takes it out of the dock
            panel.float_btn.hide()                        # a phone has no second window
            panel.show()
            sheet["panel"] = panel
        self._tutorial_dock.hide()
        self.show_lesson_sheet(True)

    def show_lesson_sheet(self, on):
        """Shows the lesson over the editor, or puts it away behind "📖 Show the lesson"."""
        sheet = self._lesson_sheet
        if sheet is None or sheet["panel"] is None:
            return
        self._place_drawers()
        sheet["frame"].setVisible(bool(on))
        if on:
            self.close_drawer()
            sheet["frame"].raise_()
        sheet["show"].setVisible(not on)
        self._sync_status_bar()

    def lesson_sheet_open(self):
        sheet = self._lesson_sheet
        return sheet is not None and sheet["frame"].isVisibleTo(self)

    def _preview_lesson_shown(self):
        """Called when a lesson is opened (Tutorials): on a phone it goes into the sheet."""
        if self._lesson_sheet is not None:
            self._lesson_into_sheet()

    def _leave_lesson_sheet(self):
        sheet = self._lesson_sheet
        if sheet is None:
            return
        self._lesson_sheet = None
        panel = sheet["panel"]
        if panel is not None:
            panel.float_btn.setVisible(sheet["float_visible"])
            self._tutorial_dock.setWidget(panel)
            self._tutorial_dock.show()                    # a lesson opened on the phone stays open
        self.statusBar().removeWidget(sheet["show"])
        self._sync_status_bar()
        for widget in (sheet["show"], sheet["frame"]):
            widget.setParent(None)
            widget.deleteLater()

    # ------------------------------------------------------------------ Test Game on a phone (P7)
    # D7: in a Phone preview Test Game plays the web editor's game: the project's HTML5 export, in a web
    # view laid over the editor area, with the on-screen buttons forced on (?touch=1). Where that can't
    # work it falls back to the computer's game and the status bar says why.

    def _phone_game_fallback(self):
        """Why the phone game can't run here, or None when it can."""
        try:
            from PySide6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        except Exception:
            return self.tr("The web view (QtWebEngine) is not installed, so the game runs on the computer.")
        from export.HTML5 import pyodide_bundle
        from export.HTML5.html5_exporter import project_needs_python
        data = getattr(self.project_manager, "current_project_data", None) or {}
        if project_needs_python(data) and not pyodide_bundle.is_cached():
            return self.tr("This game uses Python, which is not downloaded for web games yet, "
                           "so the game runs on the computer.")
        return None

    def run_phone_game(self):
        """Builds and shows the phone game. False (with the reason in the status bar) to fall back."""
        import tempfile
        from pathlib import Path
        reason = self._phone_game_fallback()
        folder = None
        if reason is None:
            from export.HTML5.html5_exporter import HTML5Exporter, project_needs_python
            folder = Path(tempfile.mkdtemp(prefix="pygm_phone_game_"))
            exporter = HTML5Exporter()
            data = getattr(self.project_manager, "current_project_data", None) or {}
            try:
                built = exporter.export(Path(self.current_project_path), folder,
                                        {"offline_pyodide": project_needs_python(data)})
            except Exception as e:                      # the exporter reports, but never trust it blindly
                built, exporter.last_error_message = False, str(e)
            if not built or exporter.last_output_file is None:
                reason = self.tr("The web game could not be built ({0}), so the game runs on the computer.") \
                    .format(exporter.last_error_message or "?")
        if reason is not None:
            if folder is not None:
                import shutil
                shutil.rmtree(folder, ignore_errors=True)
            self.statusBar().showMessage(reason, 10000)
            return False
        self._show_phone_game(Path(exporter.last_output_file), folder)
        return True

    def _show_phone_game(self, page, folder):
        from PySide6.QtWebEngineWidgets import QWebEngineView
        self.stop_phone_game()
        frame = QFrame(self)
        frame.setObjectName("PreviewGameSheet")
        frame.setAutoFillBackground(True)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        stop = QPushButton("■ " + self.tr("Stop"), frame)
        stop.setObjectName("PreviewGameStop")
        stop.clicked.connect(self.stop_phone_game)
        layout.addWidget(stop)
        view = QWebEngineView(frame)
        view.setObjectName("PreviewGameView")
        layout.addWidget(view, 1)
        url = QUrl.fromLocalFile(str(page))
        url.setQuery("touch=1")
        view.load(url)
        self._phone_game = {"frame": frame, "view": view, "stop": stop, "folder": folder, "url": url}
        self.close_drawer()
        self._place_drawers()
        frame.show()
        frame.raise_()
        view.setFocus()

    def phone_game_running(self):
        return self._phone_game is not None

    def stop_phone_game(self):
        game = self._phone_game
        if game is None:
            return
        self._phone_game = None
        view, frame = game["view"], game["frame"]
        view.stop()
        view.setUrl(QUrl("about:blank"))                # the game's sounds and timers stop with the page
        for widget in (view, frame):
            widget.hide()
            widget.setParent(None)
            widget.deleteLater()
        if game["folder"] is not None:
            import shutil
            shutil.rmtree(game["folder"], ignore_errors=True)

    # ------------------------------------------------------------------ sideways status bar (P8)
    # Held sideways a phone has 393 px of height: as on the web (U8), the status bar shows only while it
    # has a message or the "Show the lesson" button.

    def _status_bar_needed(self):
        bar = self.statusBar()
        sheet = self._lesson_sheet
        # isHidden(), not isVisibleTo(): the button is inside the bar, which may be hidden right now
        return bool(bar.currentMessage()) or (sheet is not None and not sheet["show"].isHidden())

    def _sync_status_bar(self, *_args):
        bar = self.statusBar()
        sideways = self._preview_device == "phone-sideways"
        saved = getattr(self, "_status_bar_saved", None)
        if sideways and saved is None:
            self._status_bar_saved = bar.isVisibleTo(self)
            bar.messageChanged.connect(self._sync_status_bar)
        elif not sideways and saved is not None:
            self._status_bar_saved = None
            try:
                bar.messageChanged.disconnect(self._sync_status_bar)
            except (RuntimeError, TypeError):
                pass
            bar.setVisible(saved)
            return
        if sideways:
            bar.setVisible(self._status_bar_needed())
