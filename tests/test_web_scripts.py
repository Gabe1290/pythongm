"""Scripts in the web editor: a Scripts category in the tree (between Rooms and Fonts, as on the desktop) and a
script tab -- the script's Python code in a plain text box, as the desktop's script editor
(editors/script_editor.py). The web editor used to keep a project's scripts without showing them."""
import io
import json
import re
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
I18N = ROOT / "web" / "src" / "i18n"
SCRIPT_KEYS = ("kind_scripts", "newName_scripts", "editingScript", "scriptHint", "paneLines")


def _catalogue(lang):
    src = (I18N / f"{lang}.js").read_text(encoding="utf-8")
    return {k: v.replace("\\'", "'") for k, v in re.findall(r"(\w+): '((?:[^'\\]|\\.)*)'", src)}


def test_every_language_has_the_script_words():
    from test_web_fonts import _qt_translation
    for f in sorted(I18N.glob("*.js")):
        cat = _catalogue(f.stem)
        for key in SCRIPT_KEYS:
            assert cat.get(key, "").strip(), (f.name, key)
        if f.stem != "en":                       # the category is called as in the desktop's tree
            assert cat["kind_scripts"] == _qt_translation(f.stem, "AssetTreeWidget", "Scripts"), f.stem


def _treasure():
    return json.loads((ROOT / "examples" / "treasure" / "project.json").read_text(encoding="utf-8"))["assets"]["scripts"]


@needs_browser
def test_open_edit_create_rename_a_script(site, tmp_path):  # noqa: F811
    from playwright.sync_api import sync_playwright
    z = tmp_path / "treasure.zip"
    z.write_bytes(_zip_of(ROOT / "examples" / "treasure"))
    original = _treasure()["adapt_direction"]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": 1400, "height": 850}, accept_downloads=True).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        answers = []
        page.on("dialog", lambda d: d.accept(answers.pop(0) if answers else None))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")
        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('treasure')")
        assert "1 script" in page.inner_text("#summary") and "1 scripts" not in page.inner_text("#summary")
        kinds = page.locator("#assets section").evaluate_all("s => s.map(x => x.dataset.kind)")
        assert kinds.index("scripts") == kinds.index("rooms") + 1
        assert page.inner_text("#assets section[data-kind=scripts] h2 .catName") == "Scripts"
        rows = page.locator("#assets section[data-kind=scripts] li")
        assert rows.locator("span.name").all_inner_texts() == ["adapt_direction"]
        # opening it shows the code, and Properties counts its lines
        rows.first.click()
        page.wait_for_selector(".scriptEditor .scriptCode")
        assert page.inner_text("#editorTitle") == "Script: adapt_direction"
        assert page.input_value(".scriptCode") == original["code"]
        lines = len(original["code"].rstrip("\n").split("\n"))
        assert str(lines) in page.inner_text("#paneFields")
        # typing at the end: Tab indents by four spaces, Shift+Tab takes them back
        code = page.locator(".scriptCode")
        code.click()
        page.keyboard.press("Control+End")
        page.keyboard.type("\nif instance.vspeed == 0:\n")
        page.keyboard.press("Tab")
        page.keyboard.press("Tab")
        page.keyboard.press("Shift+Tab")
        page.keyboard.type("instance.hspeed = 4")
        assert page.input_value(".scriptCode").endswith("\nif instance.vspeed == 0:\n    instance.hspeed = 4")
        # Esc, then Tab, leaves the box
        page.keyboard.press("Escape")
        page.keyboard.press("Tab")
        assert not page.evaluate("document.activeElement.classList.contains('scriptCode')")
        assert page.inner_text("#dirty")
        assert page.locator(".docTab").filter(has_text="adapt_direction").locator(".dot").count() == 1
        # a new script, made with the + beside Scripts, is Python that runs as it is
        answers.append("scr_new")
        page.click("#assets section[data-kind=scripts] h2 button.add")
        page.locator("#assets section[data-kind=scripts] li").filter(has_text="scr_new").click()
        page.wait_for_function("document.getElementById('editorTitle').textContent === 'Script: scr_new'")
        assert page.input_value(".scriptCode") == "# Script code goes here\n"
        # renaming the first script renames the monster's two Execute Script actions
        page.locator("#assets section[data-kind=scripts] li").filter(has_text="adapt_direction").click()
        answers.append("choose_way")
        page.click("#paneRename")
        page.wait_for_function("document.getElementById('editorTitle').textContent === 'Script: choose_way'")
        with page.expect_download() as dl:
            page.click("#save")
        saved = zipfile.ZipFile(io.BytesIO(Path(dl.value.path()).read_bytes()))
        browser.close()
    assert not errors, errors
    scripts = json.loads(saved.read("project.json"))["assets"]["scripts"]
    assert list(scripts) == ["choose_way", "scr_new"]
    edited = scripts["choose_way"]
    assert edited["code"] == original["code"] + "\nif instance.vspeed == 0:\n    instance.hspeed = 4"
    assert edited["created"] == original["created"] and edited["language"] == "python"   # keys it does not show are kept
    compile(edited["code"], "choose_way", "exec")                                          # and it is still Python
    assert scripts["scr_new"]["language"] == "python"
    monster = json.loads(saved.read(next(n for n in saved.namelist() if n.endswith("objects/monster.json"))))
    uses = [a["parameters"]["script"] for ev in monster["events"].values() for a in ev.get("actions", [])
            if a.get("action") == "execute_script"]
    assert uses == ["choose_way", "choose_way"]


@needs_browser
def test_execute_script_offers_the_projects_scripts(site, tmp_path):  # noqa: F811
    """The List tab's Execute Script field, and the Blockly block's drop-down, list the project's scripts."""
    from playwright.sync_api import sync_playwright
    z = tmp_path / "treasure.zip"
    z.write_bytes(_zip_of(ROOT / "examples" / "treasure"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": 1400, "height": 850}).new_page()
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")
        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('treasure')")
        page.locator("#assets section[data-kind=objects] li").filter(has_text="monster").click()
        frame = None
        page.wait_for_function("document.querySelector('#blocks iframe')")
        page.wait_for_timeout(500)
        frame = next(f for f in page.frames if "blockly_workspace" in f.url)
        frame.wait_for_function("window.BLOCKLY_ASSET_LISTS && window.BLOCKLY_ASSET_LISTS.scripts.length > 0", timeout=20000)
        assert frame.evaluate("window.BLOCKLY_ASSET_LISTS.scripts") == ["adapt_direction"]
        page.click("#tabList")
        options = page.locator("#blocks select").evaluate_all(
            "ss => ss.map(s => [...s.options].map(o => o.value)).filter(v => v.includes('adapt_direction'))")
        browser.close()
    assert options, "no Execute Script field lists the script"
