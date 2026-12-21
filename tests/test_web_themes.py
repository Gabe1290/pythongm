"""Themes and small screens (docs/WEB_DESKTOP_LOOK_PLAN.md U6): the desktop's Default / Light / Dark colours as
CSS variables, chosen in the ☰ menu and kept in the browser, the system's dark setting as the default; under
1100 px the asset tree and the properties pane become drawers."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
INDEX = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
THEME_JS = (ROOT / "web" / "src" / "theme.js").read_text(encoding="utf-8")
STYLE = INDEX.split("<style>")[1].split("</style>")[0]


def _block(selector):
    m = re.search(re.escape(selector) + r"\s*\{(.*?)\n    \}", STYLE, re.S)
    assert m, selector
    return dict(re.findall(r"--([\w-]+):\s*([^;]+);", m.group(1)))


def test_three_themes_define_the_same_variables():
    default, light, dark = _block('[data-theme="default"]'), _block('[data-theme="light"]'), _block('[data-theme="dark"]')
    assert set(default) == set(light) == set(dark) and len(default) > 20
    # the desktop's own colours (docs/web_look/colors.json)
    assert (default["bg"], default["surface"], default["highlight"]) == ("#efefef", "#ffffff", "#308cc6")
    assert (dark["bg"], dark["surface"], dark["text"], dark["highlight"], dark["status-bg"]) == \
        ("#1e1e1e", "#252526", "#cccccc", "#094771", "#007acc")
    assert (light["bg"], light["highlight"]) == ("#f5f5f5", "#c8e1f7")


def test_rules_use_the_variables():
    """Below the theme blocks, colours come from variables; only picture-like colours stay fixed."""
    rules = STYLE.split('[data-theme="dark"]')[1].split("\n    }\n", 1)[1]
    fixed = set(re.findall(r"#[0-9a-fA-F]{3,6}\b", rules))
    allowed = {"#9aa6c4", "#d9973b", "#4f9a5b", "#8a63c7",   # the tree's placeholder pictures per kind
               "#555", "#ddd", "#fff",                        # room backdrop, sprite checkerboard, lesson page
               "#c8c8c8"}                                     # around the picture being drawn: neutral in every theme
    assert fixed <= allowed, fixed - allowed


def test_inline_script_matches_theme_js():
    script = re.search(r"<script>(try\{.*?)</script>", INDEX).group(1)
    themes = re.search(r"THEMES = Object\.freeze\(\[(.*?)\]\)", THEME_JS).group(1)
    names = re.findall(r"'(\w+)'", themes)
    assert names == ["default", "light", "dark"]
    assert f"^({'|'.join(names)})$" in script
    assert re.search(r"THEME_KEY = '([\w-]+)'", THEME_JS).group(1) in script
    assert "prefers-color-scheme: dark" in script and "prefers-color-scheme: dark" in THEME_JS


def test_theme_words_in_every_language():
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        text = f.read_text(encoding="utf-8")
        for key in ("theme", "theme_default", "theme_light", "theme_dark"):
            assert re.search(rf"^\s*{key}: '[^']+'", text, re.M), (f.name, key)
    fr = (ROOT / "web" / "src" / "i18n" / "fr.js").read_text(encoding="utf-8")
    assert "theme: 'Thème'" in fr and "theme_default: 'Par défaut'" in fr


def _bg(page):
    return page.evaluate("getComputedStyle(document.body).backgroundColor")


@needs_browser
def test_theme_choice(site):  # noqa: F811
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        # a light system: Default
        ctx = browser.new_context(color_scheme="light", viewport={"width": 1400, "height": 850})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")
        assert page.evaluate("document.documentElement.dataset.theme") == "default"
        assert _bg(page) == "rgb(239, 239, 239)"
        page.click("#menuButton")
        assert page.inner_text("#themeLabel") == "Theme"
        assert page.locator("#theme option").all_inner_texts() == ["Default", "Light", "Dark"]
        assert page.input_value("#theme") == "default"
        # no choice kept yet: the system setting is followed
        page.emulate_media(color_scheme="dark")
        page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
        assert _bg(page) == "rgb(30, 30, 30)" and page.input_value("#theme") == "dark"
        page.emulate_media(color_scheme="light")
        page.wait_for_function("document.documentElement.dataset.theme === 'default'")
        # choosing one keeps it, and the system no longer changes it
        page.select_option("#theme", "light")
        assert page.evaluate("document.documentElement.dataset.theme") == "light"
        assert _bg(page) == "rgb(245, 245, 245)"
        assert page.evaluate("localStorage.getItem('pygm-web-theme')") == "light"
        page.emulate_media(color_scheme="dark")
        page.wait_for_timeout(100)
        assert page.evaluate("document.documentElement.dataset.theme") == "light"
        page.select_option("#theme", "dark")
        # the status bar takes the desktop's dark-theme blue
        assert page.evaluate("getComputedStyle(document.getElementById('statusbar')).backgroundColor") == "rgb(0, 122, 204)"
        page.reload()
        page.wait_for_function("window.pygmWeb")
        assert page.evaluate("document.documentElement.dataset.theme") == "dark"
        # French words
        page.goto(site + "?lang=fr")
        page.wait_for_function("window.pygmWeb")
        assert page.locator("#theme option").all_inner_texts() == ["Par défaut", "Clair", "Sombre"]
        ctx.close()

        # a dark system with nothing kept starts dark, before the module runs (no flash)
        ctx = browser.new_context(color_scheme="dark")
        page = ctx.new_page()
        page.goto(site + "?lang=en", wait_until="commit")
        page.wait_for_selector("body")
        assert page.evaluate("document.documentElement.dataset.theme") == "dark"
        page.wait_for_function("window.pygmWeb")
        assert page.input_value("#theme") == "dark"
        ctx.close()
        browser.close()
        assert errors == []


def _visible(page, sel):
    return page.evaluate(f"getComputedStyle(document.querySelector('{sel}')).display !== 'none'")


@needs_browser
@pytest.mark.parametrize("width", [1024, 768])
def test_drawers_on_small_screens(site, tmp_path, width):  # noqa: F811
    from playwright.sync_api import sync_playwright
    z = tmp_path / "maze_1.zip"
    z.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": width, "height": 800}).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")

        assert page.is_visible("#treeToggle") and page.is_visible("#propertiesToggle")
        assert page.get_attribute("#treeToggle", "title") == "Assets"
        assert page.is_disabled("#propertiesToggle")               # nothing to show before a project
        assert not _visible(page, "#treePane")
        assert not page.locator(".splitter").first.is_visible()

        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1')")
        assert not page.is_disabled("#propertiesToggle")
        assert not _visible(page, "#treePane") and not _visible(page, "#properties")

        # the tree slides in over the editor; focus goes into it
        page.click("#treeToggle")
        assert _visible(page, "#treePane") and page.get_attribute("#treeToggle", "aria-expanded") == "true"
        assert page.evaluate("document.getElementById('treePane').contains(document.activeElement)")
        assert page.evaluate("getComputedStyle(document.getElementById('treePane')).position") == "absolute"
        # Escape closes it, focus back on its button
        page.keyboard.press("Escape")
        assert not _visible(page, "#treePane")
        assert page.evaluate("document.activeElement.id") == "treeToggle"
        assert page.get_attribute("#treeToggle", "aria-expanded") == "false"
        # a click outside closes it
        page.click("#treeToggle")
        page.mouse.click(width // 2 + 100, 600)
        assert not _visible(page, "#treePane")
        # a second press of its button closes it
        page.click("#treeToggle")
        page.click("#treeToggle")
        assert not _visible(page, "#treePane")
        # opening an asset from the tree puts the tree away
        page.click("#treeToggle")
        page.locator("#assets section[data-kind=rooms] li").first.click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
        assert not _visible(page, "#treePane")
        # the properties drawer; one drawer at a time
        page.click("#treeToggle")
        page.click("#propertiesToggle")
        assert _visible(page, "#properties") and not _visible(page, "#treePane")
        assert page.get_attribute("#treeToggle", "aria-expanded") == "false"
        assert page.is_visible("#paneEditorFields")                 # the open room's fields are there
        # the tree's context menu does not close its drawer
        page.click("#treeToggle")
        page.locator("#assets section[data-kind=objects] li").first.click(button="right")
        page.wait_for_selector("#treeMenu")
        box = page.locator("#treeMenu").bounding_box()
        page.mouse.click(box["x"] + 3, box["y"] + 2)             # on the menu itself, not an item
        assert _visible(page, "#treePane")
        page.keyboard.press("Escape")                               # closes the menu only
        assert _visible(page, "#treePane")
        # a wide window puts everything back in the row
        page.set_viewport_size({"width": 1500, "height": 800})
        page.wait_for_function("!document.body.dataset.drawer")
        assert not page.is_visible("#treeToggle")
        assert _visible(page, "#treePane") and _visible(page, "#properties")
        assert page.evaluate("getComputedStyle(document.getElementById('treePane')).position") == "static"
        page.set_viewport_size({"width": width, "height": 800})

        # the lesson pane stays in the row, at most 45% of the width
        page.click("#lessons")
        page.wait_for_selector("#tutorial iframe")
        assert page.evaluate("document.getElementById('tutorial').getBoundingClientRect().width") <= width * 0.45 + 1
        browser.close()
        assert errors == []
