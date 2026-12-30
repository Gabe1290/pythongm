"""The web editor's asset tree in the desktop's shape (docs/WEB_DESKTOP_LOOK_PLAN.md U3)."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
TREE_JS = (ROOT / "web" / "src" / "asset_tree.js").read_text(encoding="utf-8")


def test_categories_in_the_desktop_order():
    order = re.search(r"TREE_ORDER = \[([^\]]*)\]", TREE_JS).group(1)
    assert re.findall(r"'(\w+)'", order) == ["sprites", "sounds", "backgrounds", "objects", "rooms", "scripts", "fonts"]


def test_new_words_are_translated_everywhere():
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        text = f.read_text(encoding="utf-8")
        for key in ("filterAssets", "assetTree"):
            assert re.search(rf"^\s*{key}: '[^']+'", text, re.M), (f.name, key)


def test_names_never_go_through_inner_html():
    code = re.sub(r"//.*", "", TREE_JS)                          # the header comment names the rule
    assert "innerHTML" not in code and "insertAdjacentHTML" not in code


def _rows(page, kind):
    return page.locator(f"#assets section[data-kind={kind}] li")


def _names(page, kind):
    return [n.strip() for n in _rows(page, kind).locator("span.name").all_inner_texts()]


def _focused(page):
    return page.evaluate("document.activeElement.dataset.key || document.activeElement.id")


@needs_browser
def test_tree_mouse_keyboard_menu_and_filter(site, tmp_path):  # noqa: F811
    from playwright.sync_api import sync_playwright
    z = tmp_path / "maze_1.zip"
    z.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": 1400, "height": 850}, has_touch=True).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        dialogs = []

        def answer(d):
            dialogs.append(d.message)
            d.accept(dialogs_answers.pop(0) if dialogs_answers else None)
        dialogs_answers = []
        page.on("dialog", answer)
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")
        assert page.is_disabled("#assetFilter")
        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1')")

        # shape: the desktop's categories, counts, pictures, one + where something can be added
        assert page.get_attribute("#assets", "role") == "tree"
        kinds = page.locator("#assets section").evaluate_all("s => s.map(x => x.dataset.kind)")
        assert kinds == ["sprites", "sounds", "backgrounds", "objects", "rooms", "scripts", "fonts"]
        assert page.inner_text("#assets section[data-kind=rooms] h2 .count") == "(2)"
        assert page.inner_text("#assets section[data-kind=sounds] h2 .count") == "(0)"
        assert _rows(page, "sprites").locator("img.thumb").count() == 3
        assert _rows(page, "objects").locator("img.thumb").count() == 3      # an object shows its sprite
        for kind, has_add in (("sprites", True), ("sounds", True), ("backgrounds", True), ("objects", True), ("rooms", True), ("scripts", True), ("fonts", True)):
            assert page.locator(f"#assets section[data-kind={kind}] h2 button").count() == int(has_add), kind
        assert page.locator("#assets [role=treeitem][tabindex='0']").count() == 1   # one tab stop

        # a single click opens and selects
        _rows(page, "objects").filter(has_text="obj_person").click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.name === 'obj_person'")
        assert _rows(page, "objects").filter(has_text="obj_person").get_attribute("aria-selected") == "true"
        _rows(page, "objects").filter(has_text="obj_person").hover()      # the mouse does not hide the selection
        assert _rows(page, "objects").filter(has_text="obj_person").evaluate("e => getComputedStyle(e).backgroundColor") == "rgb(48, 140, 198)"
        _rows(page, "rooms").first.click()
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
        assert _rows(page, "objects").filter(has_text="obj_person").get_attribute("aria-selected") == "false"

        # categories fold, and stay folded when the tree is drawn again
        page.click("#assets section[data-kind=sprites] h2 .catName")
        assert page.get_attribute("#assets section[data-kind=sprites] h2", "aria-expanded") == "false"
        assert _rows(page, "sprites").first.is_hidden()

        # the filter
        page.fill("#assetFilter", "PERS")
        assert _names(page, "objects") == ["obj_person"] and _names(page, "rooms") == []
        page.fill("#assetFilter", "")
        assert len(_names(page, "objects")) == 3

        # + creates an object (with the desktop's naming prompt); for sprites it offers drawing and importing
        dialogs_answers.append("obj_extra")
        page.click("#assets section[data-kind=objects] h2 button")
        page.wait_for_function("window.pygmWeb.project.assets().has('objects', 'obj_extra')")
        assert page.get_attribute("#assets section[data-kind=sprites] h2", "aria-expanded") == "false"   # still folded
        with page.expect_file_chooser() as chooser:
            page.click("#assets section[data-kind=sprites] h2 button")
            assert page.locator("#treeMenu [role=menuitem]").all_inner_texts() == ["Draw a new sprite", "Import a picture"]
            page.keyboard.press("Escape")
            assert _focused(page) == "sprites" and page.locator("#treeMenu").count() == 0
            page.keyboard.press("+")
            page.get_by_role("menuitem", name="Import a picture").click()
        assert chooser.value.is_multiple()

        # right-click menu: Edit / Rename / Delete; Escape gives the focus back to the row
        _rows(page, "objects").filter(has_text="obj_extra").click(button="right")
        menu = page.locator("#treeMenu")
        assert menu.get_by_role("menuitem").all_inner_texts() == ["Edit", "Rename", "Delete"]
        assert _focused(page) is None or page.evaluate("document.activeElement.getAttribute('role')") == "menuitem"
        page.keyboard.press("ArrowDown")
        assert page.evaluate("document.activeElement.textContent") == "Rename"
        page.keyboard.press("Escape")
        assert menu.count() == 0 and _focused(page) == "objects/obj_extra"
        _rows(page, "objects").filter(has_text="obj_extra").click(button="right")
        dialogs_answers.append("obj_renamed")
        page.get_by_role("menuitem", name="Rename").click()
        page.wait_for_function("window.pygmWeb.project.assets().has('objects', 'obj_renamed')")
        _rows(page, "rooms").first.click(button="right")                    # sounds and rooms differ:
        assert page.locator("#treeMenu").count() == 1
        page.mouse.click(900, 600)                                         # a click elsewhere closes it
        assert page.locator("#treeMenu").count() == 0

        # the keyboard alone
        row = _rows(page, "objects").filter(has_text="obj_renamed")
        row.click(button="right"); page.keyboard.press("Escape")            # focus on the row, nothing opened
        page.keyboard.press("ArrowUp")
        assert _focused(page) == "objects/obj_person"
        page.keyboard.press("ArrowLeft")                                   # row -> its category
        assert _focused(page) == "objects"
        page.keyboard.press("ArrowLeft")                                   # fold
        assert page.get_attribute("#assets section[data-kind=objects] h2", "aria-expanded") == "false"
        page.keyboard.press("ArrowRight")                                  # unfold
        page.keyboard.press("ArrowRight")                                  # -> first row
        assert _focused(page) == "objects/obj_wall"
        page.keyboard.press("Enter")
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.name === 'obj_wall'")
        page.locator("#assets [data-key='objects/obj_wall']").focus()
        page.keyboard.press("End")
        assert _focused(page) == "fonts"                                   # the last category (maze_1 has no font)
        page.keyboard.press("ArrowUp")
        assert _focused(page) == "scripts"                                 # empty too (maze_1 has no script)
        page.keyboard.press("ArrowUp")
        assert _focused(page) == "rooms/room1"
        page.keyboard.press("Shift+F10")
        assert page.locator("#treeMenu").get_by_role("menuitem").count() == 3
        page.keyboard.press("Escape")
        dialogs_answers.append("room_two")
        page.keyboard.press("F2")
        page.wait_for_function("window.pygmWeb.project.assets().has('rooms', 'room_two')")
        page.locator("#assets [data-key='objects/obj_renamed']").focus()
        page.keyboard.press("Delete")                                      # asks first
        page.wait_for_function("!window.pygmWeb.project.assets().has('objects', 'obj_renamed')")
        assert any("obj_renamed" in m for m in dialogs)

        # a long press opens the menu on a touch screen, and the tap that ends it does not open the editor
        page.wait_for_function("window.pygmWeb.editor?.name === 'obj_wall'")    # deleting another object leaves this one open
        row = _rows(page, "objects").filter(has_text="obj_goal")
        box = row.bounding_box()
        row.dispatch_event("pointerdown", {"pointerType": "touch", "isPrimary": True, "clientX": box["x"] + 5, "clientY": box["y"] + 5})
        page.wait_for_selector("#treeMenu", timeout=3000)
        ticket = page.evaluate("window.pygmWeb.editTicket")
        row.dispatch_event("pointerup", {"pointerType": "touch"})
        row.dispatch_event("click")
        page.wait_for_timeout(800)
        assert page.evaluate("window.pygmWeb.editTicket") == ticket and page.evaluate("window.pygmWeb.editor.name") == "obj_wall"
        assert errors == []
        browser.close()
