"""Snapshots and measurements of the desktop IDE's window layout
(docs/DESKTOP_PHONE_PREVIEW_PLAN.md, P0).

- DEVICES: the preview sizes (logical pixels), the same devices tools/survey_web_mobile.py
  emulates for the web editor.
- layout_snapshot(window): everything a device preview may move, hide or resize (the window's
  geometry, the toolbar, the menu, the splitter, the panes, the docks, the status bar). Leaving a
  preview must give back an equal snapshot (the plan's D9 round-trip guard).
- measure(window): where the main parts sit, their minimum sizes, and which of them are cut off
  by the window's edge -- what the P0 survey records at each device size.

Shared by tools/capture_web_look.py --device and tests/test_desktop_phone_preview.py.
"""

# name: (width, height, Playwright device, orientation) -- survey_web_mobile.DEVICES' entries
DEVICES = {
    "tablet": (768, 1024, "iPad Mini", "portrait"),
    "phone": (393, 727, "Pixel 5", "portrait"),
    "phone-sideways": (727, 393, "Pixel 5", "landscape"),
}


def _menu_tree(menu):
    out = []
    for action in menu.actions():
        if action.isSeparator():
            out.append("---")
        elif action.menu() is not None:
            out.append({"menu": action.text(), "visible": action.isVisible(),
                        "entries": _menu_tree(action.menu())})
        else:
            out.append([action.objectName() or action.text(), action.isVisible(), action.isEnabled(),
                        action.shortcut().toString()])
    return out


def _toolbar(window):
    from PySide6.QtWidgets import QToolBar
    bar = window.findChild(QToolBar, "MainToolbar")
    if bar is None:
        return None
    items = []
    for action in bar.actions():
        widget = bar.widgetForAction(action)
        name = action.objectName() or action.text() or (widget.objectName() if widget else "")
        items.append([name, "---" if action.isSeparator() else "", action.isVisible(),
                      bool(widget and widget.isVisible())])
    return {"visible": bar.isVisible(), "area": int(window.toolBarArea(bar).value),
            "icon": [bar.iconSize().width(), bar.iconSize().height()], "items": items}


def _web_menu(window):
    from PySide6.QtWidgets import QToolButton
    button = window.findChild(QToolButton, "WebStyleMenuButton")
    if button is None or button.menu() is None:
        return None
    return _menu_tree(button.menu())


def _editor_state(editor):
    """What a preview changes inside a tab page: whether it scrolls, the Welcome tab's columns, and the
    object editor's settings row, its fold button and the compact blocks."""
    from PySide6.QtCore import Qt
    state = [type(editor).__name__, getattr(editor, "_preview_scroll", None) is not None]
    body = getattr(editor, "_body", None)                      # the Welcome tab's two columns
    if body is not None:
        margins = editor._outer.contentsMargins()
        state += [int(body.direction().value), editor._title.wordWrap(),
                  [margins.left(), margins.top(), margins.right(), margins.bottom()]]
    panel = getattr(editor, "properties_panel", None)
    tabs = getattr(editor, "center_tabs", None)
    if panel is not None and tabs is not None:
        corner = tabs.cornerWidget(Qt.Corner.TopRightCorner)
        blockly = getattr(getattr(editor, "blockly_tab", None), "blockly_widget", None)
        state += [panel.isVisibleTo(editor), getattr(panel, "is_wrapped", lambda: None)(),
                  corner.objectName() if corner is not None else None,
                  blockly.is_compact() if blockly is not None and hasattr(blockly, "is_compact") else None]
        toolbar = getattr(editor, "toolbar", None)
        if toolbar is not None:                                # in its own row, or in the tabs' row
            state += [toolbar.parentWidget() is editor, editor.layout().indexOf(toolbar),
                      toolbar.maximumWidth()]
    return state


def layout_snapshot(window):
    """A plain, comparable description of the window's layout."""
    from PySide6.QtWidgets import QDockWidget
    g = window.geometry()
    snap = {
        "geometry": [g.x(), g.y(), g.width(), g.height()],
        "maximized": window.isMaximized(),
        "minimum": [window.minimumWidth(), window.minimumHeight()],
        "maximum": [window.maximumWidth(), window.maximumHeight()],
        "menubar": [window.menuBar().isVisible(), _menu_tree(window.menuBar())],
        "toolbar": _toolbar(window),
        "web_menu": _web_menu(window),
        "statusbar": window.statusBar().isVisible(),
        "stylesheet": window.styleSheet(),
    }
    splitter = getattr(window, "main_splitter", None)
    if splitter is not None:
        snap["splitter"] = {
            "sizes": splitter.sizes(),
            "widgets": [[type(splitter.widget(i)).__name__, splitter.widget(i).isVisible(),
                         splitter.widget(i).minimumWidth(), splitter.widget(i).maximumWidth(),
                         splitter.isCollapsible(i)]
                        for i in range(splitter.count())],
        }
    stack = getattr(window, "right_panel_stack", None)
    if stack is not None:
        snap["right_panel"] = [stack.isVisible(), stack.currentIndex(), stack.minimumWidth()]
    tabs = getattr(window, "editor_tabs", None)
    if tabs is not None:
        snap["editor_tabs"] = [tabs.count(), tabs.currentIndex(), [tabs.tabText(i) for i in range(tabs.count())]]
    if tabs is not None:
        snap["editors"] = [_editor_state(tabs.widget(i)) for i in range(tabs.count())]
    snap["docks"] = sorted(
        [d.objectName(), d.isVisible(), d.isFloating(), int(window.dockWidgetArea(d).value)]
        for d in window.findChildren(QDockWidget))
    return snap


def _parts(window):
    from PySide6.QtWidgets import QToolBar
    tabs = getattr(window, "editor_tabs", None)
    tree = getattr(window, "asset_tree", None)
    return {
        "toolbar": window.findChild(QToolBar, "MainToolbar"),
        "asset_panel": tree.parentWidget() if tree is not None else None,
        "editor_tabs": tabs,
        "editor": tabs.currentWidget() if tabs is not None else None,
        "right_panel": getattr(window, "right_panel_stack", None),
        "statusbar": window.statusBar(),
    }


def measure(window):
    """Where each main part is (window coordinates), its minimum size, and whether the window's
    edge cuts it off."""
    from PySide6.QtCore import QPoint
    w, h = window.width(), window.height()
    hint = window.minimumSizeHint()
    out = {"window": [w, h], "window_minimum_hint": [hint.width(), hint.height()],
           "window_minimum": [window.minimumWidth(), window.minimumHeight()], "parts": {}}
    for name, widget in _parts(window).items():
        if widget is None:
            continue
        top_left = widget.mapTo(window, QPoint(0, 0))
        mh = widget.minimumSizeHint()
        right, bottom = top_left.x() + widget.width(), top_left.y() + widget.height()
        out["parts"][name] = {
            "type": type(widget).__name__,
            "visible": widget.isVisible(),
            "rect": [top_left.x(), top_left.y(), widget.width(), widget.height()],
            "minimum_hint": [mh.width(), mh.height()],
            "minimum": [widget.minimumWidth(), widget.minimumHeight()],
            "cut_off": widget.isVisible() and (right > w or bottom > h),
        }
    return out
