"""Editor tabs and the Welcome tab (docs/WEB_DESKTOP_LOOK_PLAN.md U5): a tab per opened asset, the Welcome tab
first, only the active tab's editor alive, an unsaved dot, close / middle-click / keyboard."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def test_welcome_is_translated_everywhere():
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        assert re.search(r"^\s*welcome: '[^']+'", f.read_text(encoding="utf-8"), re.M), f.name


def _tabs(page):
    return [t.replace("●", "").strip() for t in page.locator("#tabs [role=tab]").all_inner_texts()]


def _active(page):
    return page.locator("#tabs [role=tab][aria-selected=true]").inner_text().replace("●", "").strip()


def _open(page, kind, name):
    page.locator(f"#assets section[data-kind={kind}] li", has_text=name).first.click()
    page.wait_for_function(f"window.pygmWeb.editor && window.pygmWeb.editor.name === '{name}'")


@needs_browser
def test_tabs(site, tmp_path):  # noqa: F811
    from playwright.sync_api import sync_playwright
    z = tmp_path / "maze_1.zip"
    z.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(accept_downloads=True, viewport={"width": 1500, "height": 900}).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        answers = []
        page.on("dialog", lambda d: d.accept(answers.pop(0) if answers else None))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")

        # the Welcome tab: always there, first, not closable, with New / Open / Lessons
        assert _tabs(page) == ["Welcome"] and _active(page) == "Welcome"
        assert page.locator("#tabs .tabClose").count() == 0
        assert page.inner_text("#welcomeTitle") == "Welcome" and page.is_visible("#home")
        with page.expect_file_chooser():
            page.click("#welcomeOpen")
        page.click("#welcomeLessons")
        page.wait_for_selector("#tutorial iframe")
        page.click("#lessons")

        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1')")

        # a tab per opened asset; only the active one has a live editor
        _open(page, "objects", "obj_person")
        page.wait_for_selector("#blocks iframe")
        page.click("#tabList")                                              # the object's view is remembered
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'list'")
        _open(page, "rooms", "room0")
        assert _tabs(page) == ["Welcome", "obj_person", "room0"] and _active(page) == "room0"
        assert page.locator("#blocks iframe").count() == 0 and page.is_hidden("#home")
        page.locator("#tabs [role=tab]", has_text="obj_person").click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.name === 'obj_person' && window.pygmWeb.editor.mode === 'list'")
        _open(page, "rooms", "room0")                                     # opening an open asset: no second tab
        assert _tabs(page).count("room0") == 1

        # the unsaved dot: on the tab that changed, until the project is saved
        assert page.locator("#tabs .dot").count() == 0
        page.click(".roomCanvas", position={"x": 100, "y": 100})
        page.wait_for_selector("#tabs .dot")
        assert page.locator("#tabs .docTab", has=page.locator(".dot")).locator("[role=tab]").inner_text().startswith("room0")
        with page.expect_download():
            page.click("#save")
        page.wait_for_function("document.querySelectorAll('#tabs .dot').length === 0")

        # renaming keeps the tab (and reopens the active one under its new name); deleting removes it
        _open(page, "sprites", "spr_wall")
        page.locator("#assets section[data-kind=rooms] li", has_text="room0").click(button="right")
        answers.append("level_one")
        page.get_by_role("menuitem", name="Rename").click()
        page.wait_for_function("window.pygmWeb.project.assets().has('rooms', 'level_one')")
        assert _tabs(page) == ["Welcome", "obj_person", "level_one", "spr_wall"] and _active(page) == "spr_wall"
        page.locator("#assets section[data-kind=sprites] li", has_text="spr_wall").click(button="right")
        answers.append("spr_brick")
        page.get_by_role("menuitem", name="Rename").click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.name === 'spr_brick'")
        assert _active(page) == "spr_brick"
        page.locator("#assets section[data-kind=rooms] li", has_text="room1").click(button="right")
        page.keyboard.press("Escape")
        page.locator("#assets section[data-kind=objects] li", has_text="obj_person").click(button="right")
        page.get_by_role("menuitem", name="Delete").click()                 # an inactive tab just goes
        page.wait_for_function("!window.pygmWeb.project.assets().has('objects', 'obj_person')")
        assert _tabs(page) == ["Welcome", "level_one", "spr_brick"] and _active(page) == "spr_brick"

        # closing: the neighbour opens; middle click; the keyboard; the last one leaves Welcome
        page.click("#closeEditor")                                          # the active tab's ×
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.name === 'level_one'")
        assert _tabs(page) == ["Welcome", "level_one"]
        _open(page, "objects", "obj_wall")
        page.locator("#tabs .docTab", has_text="level_one").click(button="middle")
        assert _tabs(page) == ["Welcome", "obj_wall"] and _active(page) == "obj_wall"
        _open(page, "rooms", "room1")
        page.locator("#tabs [role=tab][aria-selected=true]").focus()
        page.keyboard.press("ArrowLeft")
        assert page.evaluate("document.activeElement.textContent") == "obj_wall"
        page.keyboard.press("Enter")
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.name === 'obj_wall'")
        page.locator("#tabs [role=tab]", has_text="room1").focus()
        page.keyboard.press("Delete")
        assert _tabs(page) == ["Welcome", "obj_wall"]
        page.click("#closeEditor")
        page.wait_for_function("window.pygmWeb.editor === null")
        assert _tabs(page) == ["Welcome"] and _active(page) == "Welcome" and page.is_visible("#home")

        # another project starts with no tabs
        _open(page, "rooms", "room1")
        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1') && window.pygmWeb.editor === null")
        assert _tabs(page) == ["Welcome"]

        page.click("#menuButton")
        page.select_option("#language", "fr")
        page.wait_for_function("document.documentElement.lang === 'fr'")
        assert _tabs(page) == ["Bienvenue"]
        assert errors == []
        browser.close()
