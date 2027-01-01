"""The look of the desktop's "Web style" layout (docs/DESKTOP_WEB_STYLE_PLAN.md U1).

Web style makes the desktop look like the web editor. The colours stay the theme's (D6): the web
editor's three themes were themselves built from the desktop's (docs/web_look/colors.json), and
TOKENS below are the web editor's own values, copied from web/index.html's CSS variables
(tests/test_web_style_look.py fails if the two drift apart). The Junior theme has no web
counterpart, so its tokens come from its own colours in utils/themes.json.

This module only changes shape: rounded buttons, tabs and boxes, more padding, a bold selected
tab, the toolbar and status bar of the web editor. It is added AFTER the theme's own stylesheet,
and only in Web style; the Classic layout's stylesheet is untouched.
"""

# The web editor's font is 16 px with most text at .9-.95 rem; 11 pt is the nearest desktop size.
# Used only when the user has not chosen a font size in Preferences (and the edition sets none).
WEB_STYLE_FONT_SIZE = 11

# Per theme: the web editor's CSS variables (web/index.html, [data-theme=...]) that the look uses.
TOKENS = {
    "default": {
        "bg": "#efefef", "surface": "#ffffff", "text": "#000000", "muted": "#5a5a5a",
        "border": "#c4c4c4", "border-strong": "#8a8a8a", "bar": "#e4e4e4", "splitter": "#dadada",
        "hover": "#e2e2e2", "pressed": "#d3e5f3", "pressed-border": "#308cc6",
        "tab": "#dcdcdc", "tab-active": "#efefef", "highlight": "#308cc6", "highlight-text": "#ffffff",
        "focus": "#308cc6", "input": "#ffffff", "status-bg": "#e4e4e4", "status-text": "#000000",
    },
    "light": {
        "bg": "#f5f5f5", "surface": "#ffffff", "text": "#1e1e1e", "muted": "#5f5f5f",
        "border": "#cccccc", "border-strong": "#a0a0a0", "bar": "#e1e1e1", "splitter": "#d0d0d0",
        "hover": "#e5e5e5", "pressed": "#cce4f7", "pressed-border": "#7fb4e0",
        "tab": "#e1e1e1", "tab-active": "#c8e1f7", "highlight": "#c8e1f7", "highlight-text": "#1e1e1e",
        "focus": "#0066cc", "input": "#ffffff", "status-bg": "#c8e1f7", "status-text": "#1e1e1e",
    },
    "dark": {
        "bg": "#1e1e1e", "surface": "#252526", "text": "#cccccc", "muted": "#9a9a9a",
        "border": "#3e3e42", "border-strong": "#505050", "bar": "#2d2d30", "splitter": "#333337",
        "hover": "#3e3e42", "pressed": "#094771", "pressed-border": "#569cd6",
        "tab": "#2d2d30", "tab-active": "#094771", "highlight": "#094771", "highlight-text": "#ffffff",
        "focus": "#569cd6", "input": "#252526", "status-bg": "#007acc", "status-text": "#ffffff",
    },
}

# themes.json colour -> token, for a theme the web editor does not have (Junior).
_FROM_THEME = {
    "bg": "panel_background", "surface": "base", "text": "text", "muted": "disabled_text",
    "border": "border_light", "border-strong": "border", "bar": "toolbar_background",
    "splitter": "border_light", "hover": "button_hover", "pressed": "button_pressed",
    "pressed-border": "input_focus_border", "tab": "tab_background", "tab-active": "tab_selected",
    "highlight": "highlight", "highlight-text": "highlight_text", "focus": "input_focus_border",
    "input": "input_background", "status-bg": "statusbar_background", "status-text": "statusbar_text",
}


def tokens_for(theme_name, colors=None):
    """The web-style colours for a theme: the web editor's own, or derived from the theme's colours."""
    if theme_name in TOKENS:
        return TOKENS[theme_name]
    colors = colors or {}
    base = TOKENS["default"]
    return {token: colors.get(key, base[token]) for token, key in _FROM_THEME.items()}


def web_style_stylesheet(theme_name, colors=None):
    """The Web-style rules to add after the theme's own stylesheet."""
    t = tokens_for(theme_name, colors)
    return f"""
/* Web style (docs/DESKTOP_WEB_STYLE_PLAN.md U1) */
QMainWindow, QDialog {{ background-color: {t['bg']}; color: {t['text']}; }}

QToolBar {{
    background-color: {t['surface']}; border: none; border-bottom: 1px solid {t['border']};
    padding: 4px 6px; spacing: 4px;
}}
QToolBar QToolButton {{
    background: transparent; border: 1px solid transparent; border-radius: 5px; padding: 4px;
    color: {t['text']};
}}
QToolBar QToolButton:hover {{ background-color: {t['hover']}; border-color: {t['border']}; }}
QToolBar QToolButton:pressed, QToolBar QToolButton:checked {{
    background-color: {t['pressed']}; border-color: {t['pressed-border']};
}}
QToolBar::separator {{ background-color: {t['border']}; width: 1px; margin: 4px 6px; }}

QPushButton {{
    background-color: {t['input']}; color: {t['text']};
    border: 1px solid {t['border-strong']}; border-radius: 6px; padding: 5px 14px;
}}
QPushButton:hover {{ background-color: {t['hover']}; }}
QPushButton:pressed, QPushButton:checked {{
    background-color: {t['pressed']}; border-color: {t['pressed-border']};
}}
QPushButton:disabled {{ color: {t['muted']}; border-color: {t['border']}; }}
QPushButton:default {{ border-color: {t['focus']}; }}

QLineEdit {{
    background-color: {t['input']}; color: {t['text']};
    border: 1px solid {t['border-strong']}; border-radius: 4px; padding: 3px 5px;
}}
QLineEdit:focus {{ border-color: {t['focus']}; }}

QTabBar::tab {{
    background-color: {t['tab']}; color: {t['text']};
    border: 1px solid {t['border']}; border-bottom: none;
    border-top-left-radius: 5px; border-top-right-radius: 5px;
    padding: 5px 12px; margin-right: 3px;
}}
QTabBar::tab:selected {{ background-color: {t['tab-active']}; font-weight: bold; }}
QTabBar::tab:hover:!selected {{ background-color: {t['hover']}; }}
QTabWidget::pane {{ border: 1px solid {t['border']}; top: -1px; }}

QGroupBox {{
    border: 1px solid {t['border']}; border-radius: 5px;
    margin-top: 14px; padding: 6px 0 2px 0; font-weight: bold;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; }}

QTreeView::item {{ padding: 3px 2px; border-radius: 4px; }}
QTreeView::item:selected {{ background-color: {t['highlight']}; color: {t['highlight-text']}; }}

QMenu {{
    background-color: {t['surface']}; color: {t['text']};
    border: 1px solid {t['border']}; border-radius: 6px; padding: 4px;
}}
QMenu::item {{ padding: 5px 22px 5px 12px; border-radius: 4px; }}
QMenu::item:selected {{ background-color: {t['highlight']}; color: {t['highlight-text']}; }}
QMenu::separator {{ height: 1px; background: {t['border']}; margin: 4px 6px; }}

QStatusBar {{ background-color: {t['status-bg']}; color: {t['status-text']}; border-top: 1px solid {t['border']}; }}
QStatusBar QLabel {{ color: {t['status-text']}; background: transparent; }}
QSplitter::handle {{ background-color: {t['splitter']}; }}
"""


def web_icon(name, color="#000000", size=18):
    """The web editor's toolbar icon ``name`` (utils/web_icons.py) as a QIcon, drawn with QtSvg.

    ``color`` replaces "currentColor" (the toolbar's text colour, so the icon reads on every theme).
    Drawn at 1x and 2x so it stays sharp on a high-density screen. None for an unknown name."""
    from PySide6.QtCore import QByteArray, QRectF, Qt
    from PySide6.QtGui import QIcon, QPainter, QPixmap
    from PySide6.QtSvg import QSvgRenderer
    from utils.web_icons import ICONS, VIEWBOX

    body = ICONS.get(name)
    if body is None:
        return None
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEWBOX} {VIEWBOX}" '
           f'width="{VIEWBOX}" height="{VIEWBOX}">{body.replace("currentColor", color)}</svg>')
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    if not renderer.isValid():
        return None
    icon = QIcon()
    for scale in (1, 2):
        pixmap = QPixmap(size * scale, size * scale)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        renderer.render(painter, QRectF(0, 0, size * scale, size * scale))
        painter.end()
        pixmap.setDevicePixelRatio(scale)
        icon.addPixmap(pixmap)
    return icon
