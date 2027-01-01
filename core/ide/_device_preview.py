"""Preview as Tablet / Phone / Phone sideways (docs/DESKTOP_PHONE_PREVIEW_PLAN.md).

In Web style only, the ☰ menu has a **Preview as** submenu. A preview holds the window at a
device's size (logical pixels, tools/desktop_layout.DEVICES) and gives it the web editor's touch
sizes; later units fold the panes the way the web editor does on that device. **Computer** gives
back exactly the window there was before (the plan's D9, pinned by
tests/test_desktop_phone_preview.py). A preview is never saved: closing the IDE leaves it first, so
the next start is on Computer.
"""
from PySide6.QtCore import QRect
from PySide6.QtGui import QAction, QActionGroup

# The preview sizes; the same devices as tools/desktop_layout.DEVICES (a test keeps them equal).
PREVIEW_SIZES = {
    "tablet": (768, 1024),
    "phone": (393, 727),
    "phone-sideways": (727, 393),
}
PREVIEW_DEVICES = ("computer",) + tuple(PREVIEW_SIZES)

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


class DevicePreviewMixin:

    _preview_device = "computer"
    _preview_saved = None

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
        if device == "computer":
            self._leave_preview()
        else:
            if self._preview_device == "computer":
                self._enter_preview()
            self._size_for(device)
        self._preview_device = device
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
