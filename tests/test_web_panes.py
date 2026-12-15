"""The desktop-like frame of the web editor (docs/WEB_DESKTOP_LOOK_PLAN.md U1):
toolbar / tree | centre | right panes / status bar, with resizable, remembered splitters."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_web_app_browser import ROOT, _browser_ok, site  # noqa: F401,E402  (site is a fixture)

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
INDEX = (ROOT / "web" / "index.html").read_text(encoding="utf-8")


def _region_ids(region):
    """Ids inside one landmark of index.html (header / nav / main / footer)."""
    body = re.search(rf"<{region}\b.*?</{region}>", INDEX, re.S).group(0)
    return set(re.findall(r'id="([^"]+)"', body))


def test_every_control_sits_in_its_desktop_place():
    assert {"newProject", "open", "save", "play", "stop", "exportGame", "import", "lessons", "language"} \
        <= _region_ids("header")
    assert "assets" in _region_ids("nav")
    assert {"recover", "playArea", "editorArea", "blocks", "objectProps", "note", "dropHint"} <= _region_ids("main")
    assert {"status", "summary", "dirty"} <= _region_ids("footer")               # autosave: the ☰ menu (U2)
    for pane in ("tree", "properties", "tutorial"):
        assert f'class="splitter" data-pane="{pane}"' in INDEX


def test_the_splitter_word_is_translated_everywhere():
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        assert re.search(r"resizePane: '[^']+'", f.read_text(encoding="utf-8")), f.name


@needs_browser
def test_panes_resize_remember_and_follow_the_lessons(site):  # noqa: F811
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 850})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")
        tree = page.locator("#treePane")
        width = lambda loc: loc.evaluate("e => e.getBoundingClientRect().width")  # noqa: E731
        assert width(tree) == 250
        assert page.locator("#properties").is_hidden() and page.locator("#tutorial").is_hidden()
        splitter = page.locator(".splitter[data-pane=tree]")
        assert splitter.get_attribute("role") == "separator"
        assert splitter.get_attribute("aria-label") == "Drag to resize"

        box = splitter.bounding_box()                              # drag 100 px right
        page.mouse.move(box["x"] + 3, box["y"] + 200)
        page.mouse.down()
        page.mouse.move(box["x"] + 103, box["y"] + 200, steps=5)
        page.mouse.up()
        assert width(tree) == 350
        splitter.focus()
        page.keyboard.press("ArrowLeft")
        assert width(tree) == 334
        box = splitter.bounding_box()                              # never past half the window
        page.mouse.move(box["x"] + 3, box["y"] + 200)
        page.mouse.down()
        page.mouse.move(box["x"] + 1200, box["y"] + 200, steps=3)
        page.mouse.up()
        assert width(tree) == 700

        page.reload()                                              # kept in the browser
        page.wait_for_function("window.pygmWeb")
        assert width(page.locator("#treePane")) == 700
        page.locator(".splitter[data-pane=tree]").focus()
        page.keyboard.press("Home")
        assert width(page.locator("#treePane")) == 250

        centre = page.locator("#centre")
        before = width(centre)
        page.click("#lessons")                                     # lessons dock on the right, centre narrows
        page.wait_for_selector("#tutorial iframe")
        assert width(page.locator("#tutorial")) == 448
        assert page.locator(".splitter[data-pane=tutorial]").is_visible()
        assert width(centre) < before - 400
        page.click("#lessons")
        assert page.locator(".splitter[data-pane=tutorial]").is_hidden()
        assert width(centre) == before

        page.click("#menuButton")                                  # the language lives in the ☰ menu (U2)
        page.select_option("#language", "fr")                      # the splitter's name follows the language
        page.wait_for_function("document.documentElement.lang === 'fr'")
        assert page.locator(".splitter[data-pane=tree]").get_attribute("aria-label") == "Glisser pour redimensionner"
        assert errors == []
        browser.close()


@needs_browser
def test_damaged_saved_sizes_fall_back(site):  # noqa: F811
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 850})
        page.goto(site + "?lang=en")
        page.evaluate("localStorage.setItem('pygm-web-panes', '{not json')")
        page.reload()
        page.wait_for_function("window.pygmWeb")
        assert page.locator("#treePane").evaluate("e => e.getBoundingClientRect().width") == 250
        page.evaluate("localStorage.setItem('pygm-web-panes', JSON.stringify({tree: 5}))")
        page.reload()
        page.wait_for_function("window.pygmWeb")
        assert page.locator("#treePane").evaluate("e => e.getBoundingClientRect().width") == 160
        browser.close()
