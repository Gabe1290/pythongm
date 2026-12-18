"""The web editor's properties pane in the desktop's shape (docs/WEB_DESKTOP_LOOK_PLAN.md U4):
Asset Information (name, type, Rename / Delete), Properties, Preview; an open room puts its own
Width / Height / Background Color there, with undo."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
PANE_KEYS = ["paneInfo", "paneTitle", "panePreview", "paneNothing", "paneName", "paneType", "paneWidth",
             "paneHeight", "paneBackground", "paneBackgroundColor", "paneInstances", "paneFrames", "paneOriginX",
             "paneOriginY", "paneSpeed", "paneFile", "paneSprite", "paneVisible", "paneSolid", "panePersistent",
             "paneParent", "paneYes", "paneNo", "paneNone"]


def test_pane_words_are_translated_everywhere():
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        text = f.read_text(encoding="utf-8")
        for key in PANE_KEYS:
            assert re.search(rf"^\s*{key}: '[^']+'", text, re.M), (f.name, key)


def _dl(page, box):
    """The pane's rows as {label: value}."""
    return page.locator(f"#{box}").evaluate(
        "dl => Object.fromEntries([...dl.querySelectorAll('dt')].map(dt => [dt.textContent, dt.nextElementSibling.textContent]))")


def _select(page, kind, name):
    """Select without opening (right-click, then close the menu), as a student looking at an asset would."""
    page.locator(f"#assets section[data-kind={kind}] li", has_text=name).first.click(button="right")
    page.keyboard.press("Escape")


@needs_browser
def test_properties_pane(site, tmp_path):  # noqa: F811
    from playwright.sync_api import sync_playwright
    z = tmp_path / "maze_1.zip"
    z.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1500, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        answers = []
        page.on("dialog", lambda d: d.accept(answers.pop(0) if answers else None))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")
        assert page.is_hidden("#properties")                               # no project: no pane
        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1')")

        assert page.is_visible("#properties")
        assert [page.inner_text(f"#{i}") for i in ("paneInfoTitle", "paneFieldsTitle")] == ["Asset Information", "Properties"]
        assert page.inner_text("#paneInfo") == "No asset selected"
        assert page.is_hidden("#paneActions") and page.is_hidden("#panePreviewBox")

        _select(page, "sprites", "spr_person")                              # read-only, as on the desktop
        assert _dl(page, "paneInfo") == {"Name:": "spr_person", "Type:": "Sprites"}
        fields = _dl(page, "paneFields")
        assert list(fields) == ["Width:", "Height:", "Frames:", "Origin X:", "Origin Y:", "Speed:", "File:"]
        assert fields["File:"].startswith("sprites/")
        assert page.is_visible("#panePreview img")
        assert page.locator("#paneFields input").count() == 0
        assert page.evaluate("window.pygmWeb.editor") is None               # selecting does not open

        _select(page, "objects", "obj_person")
        fields = _dl(page, "paneFields")
        assert fields["Sprite:"] == "spr_person" and fields["Visible:"] in ("Yes", "No") and "Solid:" in fields
        assert page.is_visible("#panePreview img")                          # the object's sprite

        # an open room: its Width / Height / Background Color are in the pane, and undo still covers them
        page.locator("#assets section[data-kind=rooms] li").first.click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
        assert _dl(page, "paneInfo")["Name:"] == "room0"
        assert page.locator("#properties .roomWidth").count() == 1 and page.locator("#centre .roomWidth").count() == 0
        assert page.locator("#centre .gridSize").count() == 1                 # grid and snap stay with the editor
        assert _dl(page, "paneFields") == {}
        page.fill(".roomWidth", "320")
        page.press(".roomWidth", "Tab")
        page.wait_for_function("window.pygmWeb.project.assets().get('rooms', 'room0').width === 320")
        page.get_by_role("button", name="Undo").click()
        page.wait_for_function("window.pygmWeb.project.assets().get('rooms', 'room0').width !== 320")

        _select(page, "rooms", "room1")                                     # another room: read-only again
        assert page.is_hidden("#paneEditorFields")
        assert list(_dl(page, "paneFields")) == ["Width:", "Height:", "Background:", "Instances:"]
        page.locator("#assets section[data-kind=rooms] li", has_text="room0").click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.name === 'room0'")
        assert page.is_visible("#paneEditorFields")
        page.click("#closeEditor")
        assert page.locator("#properties .roomWidth").count() == 0          # closing takes them away

        # Rename / Delete at the top, on the selection
        _select(page, "objects", "obj_goal")
        answers.append("obj_finish")
        page.click("#paneRename")
        page.wait_for_function("window.pygmWeb.project.assets().has('objects', 'obj_finish')")
        assert _dl(page, "paneInfo")["Name:"] == "obj_finish"                 # the selection follows the name
        page.click("#paneDelete")
        page.wait_for_function("!window.pygmWeb.project.assets().has('objects', 'obj_finish')")
        assert page.inner_text("#paneInfo") == "No asset selected" and page.is_hidden("#paneActions")

        page.click("#menuButton")                                           # the pane follows the language
        page.select_option("#language", "fr")
        page.wait_for_function("document.documentElement.lang === 'fr'")
        assert page.inner_text("#paneInfoTitle") == "Informations sur la ressource"
        assert page.inner_text("#paneInfo") == "Aucune ressource sélectionnée"
        assert errors == []
        browser.close()
