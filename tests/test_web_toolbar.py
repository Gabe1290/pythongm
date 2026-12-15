"""The web editor's toolbar in the desktop's shape (docs/WEB_DESKTOP_LOOK_PLAN.md U2): icon buttons
grouped like the desktop's, tooltips, ▶ and ■ in one place, the ☰ menu, Ctrl+S and F5."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
INDEX = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
ICONS = (ROOT / "web" / "src" / "icons.js").read_text(encoding="utf-8")
TOOLS = ["newProject", "open", "save", "play", "stop", "exportGame", "import", "lessons", "menuButton"]


def _toolbar_sequence():
    header = re.search(r'<header id="toolbar">(.*?)</header>', INDEX, re.S).group(1)
    return [m.group(1) or "|" for m in re.finditer(r'<button id="(\w+)" class="tool"|<span class="sep"', header)]


def test_groups_follow_the_desktop_toolbar():
    # desktop: New / Open / Save | Test / Debug / Export | Import Sprite / Import Sound | ... ; web has no Debug
    assert _toolbar_sequence() == ["newProject", "open", "save", "|", "play", "stop", "exportGame", "|",
                                   "import", "|", "lessons", "menuButton"]


def test_every_tool_has_an_icon_and_the_language_lives_in_the_menu():
    for tool in TOOLS:
        assert re.search(rf"^\s*{tool}: svg\(", ICONS, re.M), tool
    menu = re.search(r'<div id="mainMenu".*?</div>', INDEX, re.S).group(0)
    assert 'id="language"' in menu and 'id="autosave"' in menu
    footer = re.search(r"<footer.*?</footer>", INDEX, re.S).group(0)
    assert "autosave" not in footer


def test_the_menu_word_is_translated_everywhere():
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        assert re.search(r"^\s*menu: '[^']+'", f.read_text(encoding="utf-8"), re.M), f.name


def _open(page, site, tmp_path):  # noqa: F811
    z = tmp_path / "maze_1.zip"
    z.write_bytes(_zip_of(ROOT / "samples" / "maze_1"))
    page.goto(site + "?lang=en")
    page.wait_for_function("window.pygmWeb")
    page.set_input_files("#file", str(z))
    page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1')")


def _key(target, key, ctrl=False):
    """Dispatch a key in the page (or a frame) and say whether the page took it over."""
    return target.evaluate("""([key, ctrl]) => {
        const e = new KeyboardEvent('keydown', { key, ctrlKey: ctrl, bubbles: true, cancelable: true });
        (document.activeElement || document.body).dispatchEvent(e);
        return e.defaultPrevented; }""", [key, ctrl])


@needs_browser
def test_toolbar_buttons_menu_and_shortcuts(site, tmp_path):  # noqa: F811
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(accept_downloads=True, viewport={"width": 1400, "height": 850}).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")

        for tool in TOOLS:                                         # an icon, a name, a tooltip
            button = page.locator(f"#{tool}")
            assert button.locator("svg.icon").count() == 1, tool
            assert button.get_attribute("title"), tool
        assert page.get_attribute("#save", "title") == "Save as .zip (Ctrl+S)"
        assert page.get_attribute("#play", "title") == "▶ Play (F5)"
        assert page.get_by_role("button", name="Open a project (.zip)").count() == 1
        assert page.locator("#toolbar").evaluate("e => e.offsetHeight") < 60

        assert not _key(page, "F5")                                # no project, nowhere in an editor
        assert _key(page, "s", ctrl=True)                          # never the browser's "save page"

        page.click("#menuButton")                                  # the ☰ menu
        assert page.is_visible("#mainMenu") and page.get_attribute("#menuButton", "aria-expanded") == "true"
        assert page.inner_text("#languageLabel") == "Language"
        assert page.inner_text("#autosave").startswith("Autosave")
        page.keyboard.press("Escape")
        assert page.is_hidden("#mainMenu")
        assert page.evaluate("document.activeElement.id") == "menuButton"
        page.click("#menuButton")
        page.click("#centre", position={"x": 300, "y": 300})        # a click elsewhere closes it
        assert page.is_hidden("#mainMenu") and page.get_attribute("#menuButton", "aria-expanded") == "false"

        page.click("#lessons")
        page.wait_for_selector("#tutorial iframe")
        assert page.get_attribute("#lessons", "aria-pressed") == "true"
        page.click("#lessons")
        assert page.get_attribute("#lessons", "aria-pressed") == "false"

        _open(page, site, tmp_path)
        page.evaluate("window.__stillHere = true")                 # gone if the page reloads
        page.evaluate("document.activeElement.blur()")
        assert not _key(page, "F5")                                # outside an editor F5 stays the browser's
        with page.expect_download() as dl:                         # Ctrl+S saves the zip
            page.keyboard.press("Control+s")
        assert dl.value.suggested_filename == "maze_1.zip"

        page.click("#play")                                        # ▶ and ■ share one place
        page.wait_for_selector("#game iframe")
        assert page.is_hidden("#play") and page.is_visible("#stop")
        page.click("#stop")
        assert page.is_visible("#play") and page.is_hidden("#stop")

        page.locator("#assets section[data-kind=rooms] li").first.get_by_role("button", name="Edit").click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
        page.focus("#closeEditor")
        page.keyboard.press("F5")                                  # F5 in an editor tests the game...
        page.wait_for_selector("#game iframe")
        assert page.evaluate("window.__stillHere") is True         # ...and the page did not reload
        page.click("#stop")

        page.locator("#assets section[data-kind=objects] li").first.get_by_role("button", name="Edit").click()
        page.wait_for_selector("#blocks iframe")
        frame = next(f for f in page.frames if "blockly_workspace" in f.url)
        frame.wait_for_function("document.querySelector('.blocklySvg')", timeout=20000)
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'blocks'")
        assert _key(frame, "F5")                                   # F5 from inside the blocks frame
        page.wait_for_selector("#game iframe")
        page.click("#stop")
        with page.expect_download() as dl:                         # Ctrl+S from inside the blocks frame
            assert _key(frame, "s", ctrl=True)
        assert dl.value.suggested_filename == "maze_1.zip"
        assert page.evaluate("window.__stillHere") is True
        assert errors == []
        browser.close()
