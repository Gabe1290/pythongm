"""Fonts in the web editor: a Fonts category in the tree and a font tab with the desktop font editor's four fields
(editors/font_editor.py: family, size, bold, italic) and a sample line. A font is a reference to an installed font,
kept in project.json only; the web editor used to keep a project's fonts without showing them."""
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
FONT_KEYS = ("kind_fonts", "newName_fonts", "editingFont", "fontFamily", "fontSize", "fontBold", "fontItalic",
             "fontSample", "paneBold", "paneItalic")


def _catalogue(lang):
    src = (I18N / f"{lang}.js").read_text(encoding="utf-8")
    return {k: v.replace("\\'", "'") for k, v in re.findall(r"(\w+): '((?:[^'\\]|\\.)*)'", src)}


def _qt_translation(lang, context, source):
    import xml.etree.ElementTree as ET
    for f in sorted((ROOT / "translations").glob(f"pygm2_{lang}*.ts")):
        for ctx in ET.parse(f).getroot().iter("context"):
            if ctx.findtext("name") != context:
                continue
            for m in ctx.iter("message"):
                tr = m.find("translation")
                if m.findtext("source") == source and tr is not None and tr.get("type") != "vanished" and (tr.text or "").strip():
                    return tr.text
    return None


def test_every_language_has_the_font_words():
    for f in sorted(I18N.glob("*.js")):
        cat = _catalogue(f.stem)
        for key in FONT_KEYS:
            assert cat.get(key, "").strip(), (f.name, key)


@pytest.mark.parametrize("lang", sorted(p.stem for p in I18N.glob("*.js") if p.stem != "en"))
def test_the_font_words_are_the_desktop_font_editors(lang):
    """Both editors call the fields the same: the web words are the desktop's own translations."""
    cat = _catalogue(lang)
    for key, source in (("fontFamily", "Font family:"), ("fontBold", "Bold"), ("fontItalic", "Italic"),
                        ("fontSample", "The quick brown fox")):
        assert cat[key] == _qt_translation(lang, "FontEditor", source), (lang, key)
    assert cat["kind_fonts"] == _qt_translation(lang, "AssetTreeWidget", "Fonts"), lang


def _font_zip():
    """maze_2 (a junior example that has a font, score_font) as a project zip, with a Set Draw Font that uses it
    added to controller_main's Draw event (maze_2 itself never selects its font)."""
    src = zipfile.ZipFile(io.BytesIO(_zip_of(ROOT / "examples" / "maze_2")))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith("project.json"):                 # a font saved without a charset
                proj = json.loads(data)
                del proj["assets"]["fonts"]["score_font"]["charset"]
                data = json.dumps(proj, indent=2).encode()
            if info.filename.endswith("objects/controller_main.json"):
                obj = json.loads(data)
                obj["events"]["draw"]["actions"].insert(0, 
                    {"action": "set_draw_font", "parameters": {"font": "score_font", "halign": "left"}})
                data = json.dumps(obj, indent=2).encode()
            dst.writestr(info, data)
    return out.getvalue()


@needs_browser
def test_open_edit_create_rename_a_font(site, tmp_path):  # noqa: F811
    from playwright.sync_api import sync_playwright
    z = tmp_path / "maze_2.zip"
    z.write_bytes(_font_zip())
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
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_2')")

        # the tree shows the font, last, as on the desktop
        kinds = page.locator("#assets section").evaluate_all("s => s.map(x => x.dataset.kind)")
        assert kinds[-1] == "fonts"
        assert page.inner_text("#assets section[data-kind=fonts] h2 .catName") == "Fonts"
        rows = page.locator("#assets section[data-kind=fonts] li")
        assert rows.locator("span.name").all_inner_texts() == ["score_font"]

        # selecting it shows its settings in Properties
        rows.first.click()
        page.wait_for_selector(".fontEditor")
        fields = page.locator("#paneFields").inner_text()
        assert "Arial" in fields and "14" in fields

        # the tab shows the four fields and a sample in the font
        assert page.inner_text("#editorTitle") == "Font: score_font"
        assert page.input_value(".fontEditor .fontFamily") == "Arial"
        assert page.input_value(".fontEditor .fontSize") == "14"
        assert page.is_checked(".fontEditor .fontBold") and not page.is_checked(".fontEditor .fontItalic")
        assert "bold" in page.eval_on_selector(".fontSample", "e => e.style.font")

        # editing: every field is kept, the sample follows, the size is kept within the desktop's range
        page.fill(".fontEditor .fontFamily", "Georgia")
        page.press(".fontEditor .fontFamily", "Tab")
        page.fill(".fontEditor .fontSize", "500")
        page.press(".fontEditor .fontSize", "Tab")
        page.uncheck(".fontEditor .fontBold")
        page.check(".fontEditor .fontItalic")
        assert page.input_value(".fontEditor .fontSize") == "200"
        style = page.eval_on_selector(".fontSample", "e => e.style.font")
        assert "italic" in style and "bold" not in style and "200px" in style and "Georgia" in style
        assert page.inner_text("#dirty")                                     # the project has unsaved changes
        assert page.locator(".docTab").filter(has_text="score_font").locator(".dot").count() == 1   # and so has the tab

        # a new font, made with the + beside Fonts
        answers.append("title_font")
        page.click("#assets section[data-kind=fonts] h2 button.add")
        page.locator("#assets section[data-kind=fonts] li").filter(has_text="title_font").click()
        page.wait_for_function("document.getElementById('editorTitle').textContent === 'Font: title_font'")
        assert page.input_value(".fontEditor .fontFamily") == "Arial"

        # renaming the first font renames Set Draw Font where maze_2 uses it
        page.locator("#assets section[data-kind=fonts] li").filter(has_text="score_font").click()
        answers.append("hud_font")
        page.click("#paneRename")
        page.wait_for_function("document.getElementById('editorTitle').textContent === 'Font: hud_font'")

        with page.expect_download() as dl:
            page.click("#save")
        saved = zipfile.ZipFile(io.BytesIO(Path(dl.value.path()).read_bytes()))
        browser.close()
    assert not errors, errors

    data = json.loads(saved.read("project.json"))
    fonts = data["assets"]["fonts"]
    assert list(fonts) == ["hud_font", "title_font"]
    hud = fonts["hud_font"]
    assert (hud["font_name"], hud["size"], hud["bold"], hud["italic"]) == ("Georgia", 200, False, True)
    assert hud["name"] == "hud_font" and hud["created"] == "2026-05-23T14:34:55.288415"   # keys it does not show are kept
    assert hud["charset"] == "ascii"                                     # and charset is added, as the desktop saves it
    assert fonts["title_font"]["font_name"] == "Arial" and fonts["title_font"]["size"] == 12
    uses = [a["parameters"].get("font") for f in saved.namelist() if f.startswith("objects/") and f.endswith(".json")
            for a in _actions(json.loads(saved.read(f)).get("events", {})) if a.get("action") == "set_draw_font"]
    assert uses and set(uses) == {"hud_font"}, uses


def _actions(node):
    if isinstance(node, dict):
        if "action" in node:
            yield node
        for v in node.values():
            yield from _actions(v)
    elif isinstance(node, list):
        for v in node:
            yield from _actions(v)


@needs_browser
def test_a_saved_font_opens_in_the_desktop_font_editor(site, tmp_path):  # noqa: F811
    """The web editor's font is one the desktop's FontEditor loads field for field."""
    from playwright.sync_api import sync_playwright
    z = tmp_path / "maze_2.zip"
    z.write_bytes(_font_zip())
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": 1400, "height": 850}, accept_downloads=True).new_page()
        page.on("dialog", lambda d: d.accept("big_font"))
        page.goto(site + "?lang=en")
        page.wait_for_function("window.pygmWeb")
        page.set_input_files("#file", str(z))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_2')")
        page.click("#assets section[data-kind=fonts] h2 button.add")
        page.locator("#assets section[data-kind=fonts] li").filter(has_text="big_font").click()
        page.wait_for_function("document.getElementById('editorTitle').textContent === 'Font: big_font'")
        page.fill(".fontEditor .fontSize", "32")
        page.press(".fontEditor .fontSize", "Tab")
        page.check(".fontEditor .fontItalic")
        with page.expect_download() as dl:
            page.click("#save")
        data = json.loads(zipfile.ZipFile(io.BytesIO(Path(dl.value.path()).read_bytes())).read("project.json"))
        browser.close()

    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])  # noqa: F841
    from editors.font_editor import FontEditor
    from conftest import dispose_qt_widget
    editor = FontEditor()
    try:
        editor.load_data(data["assets"]["fonts"]["big_font"])
        assert editor.family_edit.text() == "Arial"
        assert editor.size_spin.value() == 32
        assert not editor.bold_check.isChecked() and editor.italic_check.isChecked()
        out = editor.get_data()
        for key in ("font_name", "size", "bold", "italic", "charset"):
            assert out[key] == data["assets"]["fonts"]["big_font"][key], key
        editor.is_modified = False
    finally:
        dispose_qt_widget(editor)
