"""The desktop's Web style look (docs/DESKTOP_WEB_STYLE_PLAN.md U1).

Web style adds the web editor's shapes on top of the theme; the Classic layout keeps exactly
the theme's own stylesheet (the Classic baseline test pins that too). Covered here: the colours
are the web editor's own, the stylesheet is added only in Web style and parses in every theme,
the layout is read once per run, the startup font size rule, the tree's category font and the
object editor's combo boxes.
"""
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pytest  # noqa: E402

from conftest import skip_without_pyside6  # noqa: E402


@pytest.fixture
def layout(monkeypatch):
    """Set this run's layout (what startup_layout_style() returns)."""
    import utils.config as config

    def use(style):
        monkeypatch.setattr(config, "_startup_layout_style", style)
    return use


@pytest.fixture
def app():
    from PySide6.QtWidgets import QApplication
    application = QApplication.instance() or QApplication([])
    yield application
    application.setStyleSheet("")


def _web_css_variables(theme):
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    selector = ':root, [data-theme="default"]' if theme == "default" else f'[data-theme="{theme}"]'
    block = html[html.index(selector + " {"):]
    block = block[:block.index("}")]
    return dict(re.findall(r"--([a-z-]+):\s*([^;]+);", block))


@pytest.mark.parametrize("theme", ["default", "light", "dark"])
def test_the_colours_are_the_web_editors(theme):
    from utils.web_style import TOKENS
    css = _web_css_variables(theme)
    for name, value in TOKENS[theme].items():
        assert css[name].strip() == value, (theme, name)


def test_junior_colours_come_from_its_own_theme():
    import json
    from utils.web_style import _FROM_THEME, tokens_for
    junior = json.loads((ROOT / "utils" / "themes.json").read_text(encoding="utf-8"))["junior"]["colors"]
    assert set(_FROM_THEME.values()) <= set(junior), set(_FROM_THEME.values()) - set(junior)
    tokens = tokens_for("junior", junior)
    assert tokens["highlight"] == junior["highlight"] and tokens["bg"] == junior["panel_background"]


def _themes():
    from utils.theme_manager import ThemeManager
    ThemeManager._load_themes()
    return dict(ThemeManager._themes)


@skip_without_pyside6
def test_classic_keeps_exactly_the_themes_stylesheet(app, layout):
    from utils.theme_manager import ThemeManager
    layout("classic")
    for name, theme in _themes().items():
        ThemeManager.apply_theme(name)
        assert app.styleSheet() == ThemeManager._generate_stylesheet(name, theme.get("colors", {})), name


@skip_without_pyside6
def test_web_style_adds_the_web_rules_in_every_theme(app, layout):
    from PySide6.QtCore import qInstallMessageHandler
    from utils.theme_manager import ThemeManager
    from utils.web_style import web_style_stylesheet
    layout("web")
    problems = []
    previous = qInstallMessageHandler(lambda mode, ctx, msg: problems.append(msg))
    try:
        for name, theme in _themes().items():
            ThemeManager.apply_theme(name)
            colors = theme.get("colors", {})
            assert app.styleSheet() == (ThemeManager._generate_stylesheet(name, colors)
                                        + web_style_stylesheet(name, colors)), name
            assert "/* Web style" in app.styleSheet()
            from PySide6.QtWidgets import QPushButton
            button = QPushButton("x")
            button.ensurePolished()                       # Qt parses the stylesheet here
            button.deleteLater()
    finally:
        qInstallMessageHandler(previous)
    assert not [p for p in problems if "parse" in p.lower()], problems


def test_the_layout_is_read_once_per_run(monkeypatch):
    import utils.config as config
    monkeypatch.setattr(config, "_startup_layout_style", None)
    saved = config.Config.get_appearance_config()["layout_style"]
    try:
        config.Config.set_appearance_config(layout_style="web")
        assert config.startup_layout_style() == "web"
        config.Config.set_appearance_config(layout_style="classic")      # Preferences, mid-run
        assert config.startup_layout_style() == "web"                      # applies after a restart
    finally:
        config.Config.set_appearance_config(layout_style=saved)


def test_the_startup_font_size():
    from utils.config import resolve_startup_font_size
    from utils.web_style import WEB_STYLE_FONT_SIZE
    assert WEB_STYLE_FONT_SIZE == 11
    assert resolve_startup_font_size({"font": {"size": 9}}, 13, "web") == 9     # the user's choice wins
    assert resolve_startup_font_size({}, 13, "web") == 13                        # then the edition's
    assert resolve_startup_font_size({}, None, "web") == 11                      # then Web style's
    assert resolve_startup_font_size({}, None, "classic") == 10                  # Classic as before
    assert resolve_startup_font_size({"font": {}}, None, "classic") == 10


@skip_without_pyside6
def test_tree_categories_use_the_app_font_bold_in_web_style(app, layout):
    from PySide6.QtGui import QFont
    from widgets.asset_tree.asset_tree_item import _category_font
    layout("classic")
    assert _category_font() == QFont("", 9, QFont.Weight.Bold)
    layout("web")
    font = _category_font()
    assert font.bold() and font.family() == app.font().family()
    assert font.pointSize() == app.font().pointSize()


@skip_without_pyside6
@pytest.mark.parametrize("style, width", [("classic", 120), ("web", 100)])
def test_object_properties_combos_leave_room_for_the_larger_type(app, layout, style, width):
    import conftest
    from editors.object_editor.object_properties_panel import ObjectPropertiesPanel
    layout(style)
    panel = ObjectPropertiesPanel()
    try:
        assert panel.sprite_combo.minimumWidth() == width
        assert panel.parent_combo.minimumWidth() == width
    finally:
        conftest.dispose_qt_widget(panel)
