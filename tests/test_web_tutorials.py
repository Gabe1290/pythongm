"""W9: the lessons beside the editor, and Lesson 1 followed from an empty project."""
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_object_editor import _saved  # noqa: E402
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_room_editor import _drag, _room  # noqa: E402

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
DATA = ROOT / "web" / "data" / "tutorials"


def test_committed_lessons_are_current():
    sys.path.insert(0, str(ROOT))
    from tools.gen_web_data import stale_tutorials
    assert stale_tutorials() == []


def test_writing_the_lessons_removes_pages_no_lesson_has(tmp_path, monkeypatch):
    """A page dropped from a lesson must not stay behind in web/data/tutorials/ (CI failed on that)."""
    sys.path.insert(0, str(ROOT))
    import tools.gen_web_data as gen
    monkeypatch.setattr(gen, "TUTORIALS_DIR", tmp_path)
    orphan = tmp_path / "it" / "02_first_game" / "99_gone.html"
    orphan.parent.mkdir(parents=True)
    orphan.write_text("old", encoding="utf-8")
    (tmp_path / "xx" / "empty").mkdir(parents=True)
    gen.write_tutorials()
    assert not orphan.exists()
    assert not (tmp_path / "xx").exists()
    assert (tmp_path / "index.json").is_file()
    assert (tmp_path / "it" / "02_first_game").is_dir()   # the lesson's real pages are still there
    assert gen.stale_tutorials() == []


def test_every_lesson_picture_and_link_resolves():
    index = json.loads((DATA / "index.json").read_text(encoding="utf-8"))
    assert {"en", "fr", "de", "es", "it", "pt", "ru", "sl", "uk", "pl"} <= set(index["languages"])
    for lang, lessons in index["languages"].items():
        assert [x["folder"][:2] for x in lessons] == ["01", "02", "03", "04"]
        for lesson in lessons:
            for page in lesson["pages"]:
                html = (DATA / lang / lesson["folder"] / page).read_text(encoding="utf-8")
                assert "<script" not in html.lower(), page
                for ref in re.findall(r'(?:src|href)="([^"]*)"', html):
                    assert (DATA / ref).is_file(), f"{lang}/{lesson['folder']}/{page}: {ref}"
    # a lesson's pictures include every sprite it asks for
    for folder, pictures in index["pictures"].items():
        asked = set()
        for f in (DATA / "en" / folder).glob("*.html"):
            asked |= set(re.findall(r"spr_[a-z_]*[a-z]", f.read_text(encoding="utf-8")))
        assert asked <= {p[:-4] for p in pictures}, folder


def _page_text(page):
    return page.frame_locator("#tutorial iframe").locator("body").inner_text()


def _wait_for_heading(page, text):
    page.frame_locator("#tutorial iframe").get_by_role("heading", name=text).first.wait_for()


@needs_browser
def test_panel_pages_and_languages(site, browser_page):
    page = browser_page
    page.set_viewport_size({"width": 1400, "height": 900})
    page.goto(site + "?lang=fr")
    page.click("#lessons")
    page.wait_for_selector("#tutorial iframe")
    assert page.locator("#tutorial .language").input_value() == "fr"
    assert page.locator("#tutorial .where").inner_text() == "Page 1 sur 4"   # ?lang=fr: the interface too (W10)
    page.wait_for_function("document.querySelector('#tutorial iframe').srcdoc.length > 100")
    french = _page_text(page)
    assert "é" in french
    # the page's picture is really loaded, from inside the sandbox
    image = page.frame_locator("#tutorial iframe").locator("img")
    image.wait_for()
    assert image.evaluate("img => img.complete && img.naturalWidth > 0")
    page.click("#tutorial >> text=Suivant")
    assert page.locator("#tutorial .where").inner_text() == "Page 2 sur 4"
    page.select_option("#tutorial .lesson", "3")
    assert page.locator("#tutorial .where").inner_text() == "Page 1 sur 7"
    page.select_option("#tutorial .language", "en")
    _wait_for_heading(page, re.compile("Breakout"))
    page.click("#tutorial >> text=Fermer")
    assert page.is_hidden("#tutorial")


@needs_browser
def test_lesson_one_from_an_empty_project(site, tmp_path, browser_page):
    page = browser_page
    page.set_viewport_size({"width": 1500, "height": 1000})
    page.goto(site + "?lang=en")                               # the messages below are English, whatever the machine's language
    page.once("dialog", lambda d: d.accept("bad/name"))
    page.click("#newProject")
    page.wait_for_function("document.getElementById('status').dataset.kind === 'error'")
    page.once("dialog", lambda d: d.accept("first_game"))
    page.click("#newProject")
    page.wait_for_function("window.pygmWeb.project !== null")
    page.click("#lessons")
    page.wait_for_selector("#tutorial .pictures")
    page.click("#tutorial .pictures")
    page.wait_for_function("window.pygmWeb.project.assets().has('sprites', 'spr_player')")
    # the import is over only once it says so (a click while it runs is ignored, not an "already")
    page.wait_for_function("document.getElementById('status').textContent.includes('Imported')")
    page.click("#tutorial .pictures")                          # again: nothing is doubled
    page.wait_for_function("document.getElementById('status').textContent.includes('already')")
    assert page.evaluate("window.pygmWeb.project.assets().names('sprites')") == ["spr_player"]

    page.once("dialog", lambda d: d.accept("obj_player"))
    page.click("#assets section[data-kind=objects] h2 button")
    page.locator("#assets section[data-kind=objects] li", has_text="obj_player").click()
    page.wait_for_function("window.pygmWeb.editor !== null")
    page.select_option("#objectProps select", "spr_player")
    page.once("dialog", lambda d: d.accept("room_game"))
    page.locator("#assets section[data-kind=rooms] li").click()       # as the lesson says: select it in the list,
    page.locator("#properties").get_by_role("button", name="Rename").click()   # then Rename in the Properties pane
    _room(page, "room_game")
    page.select_option(".palette", "obj_player")
    _drag(page, (100, 100))
    page.click("#play")
    page.wait_for_selector("#game iframe")

    saved = _saved(page, tmp_path)
    out = tmp_path / "unzipped"
    for name, data in saved.items():
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_bytes(data)
    from core.project_manager import ProjectManager
    manager = ProjectManager()
    assert manager.load_project(out)
    assets = manager.current_project_data["assets"]
    assert list(assets["rooms"]) == ["room_game"]
    assert assets["objects"]["obj_player"]["sprite"] == "spr_player"
    assert [i["object_name"] for i in assets["rooms"]["room_game"]["instances"]] == ["obj_player"]
    assert not assets["sprites"]["spr_player"].get("file_missing")


@needs_browser
@pytest.mark.parametrize("lang", ["en", "fr"])
def test_lesson_one_drawing_your_own_sprite(site, tmp_path, browser_page, lang):
    """docs/WEB_PAINT_EDITORS_PLAN.md P11: the optional step, followed with the words the page prints."""
    html = (ROOT / "web" / "lessons" / lang / "01_getting_started" / "03_first_project.html").read_text(encoding="utf-8")
    step = html[html.index("spr_player</code>.</p>"):]
    step = step[:step.index('class="step"')]                     # the rest of step 2
    add_menu, pencil, colour, fill, undo = re.findall(r'<span class="ui">(.*?)</span>', step)
    page = browser_page
    page.set_viewport_size({"width": 1500, "height": 1000})
    page.goto(site + f"?lang={lang}")
    page.once("dialog", lambda d: d.accept("first_game"))
    page.click("#newProject")
    page.wait_for_function("window.pygmWeb.project !== null")
    page.once("dialog", lambda d: d.accept("spr_player"))
    page.click("#assets section[data-kind=sprites] h2 button")
    page.get_by_role("menuitem", name=add_menu).click()
    page.wait_for_function("window.pygmWeb.editor?.name === 'spr_player'")
    page.locator(f"button[title^='{pencil} ']").click()
    page.get_by_label(colour, exact=True).fill("#2060c0")
    assert page.locator(f"button[title^='{fill} ']").count() == 1
    area = page.locator(".paintCanvas, [data-tool]").first
    assert area.is_visible()
    canvas = page.evaluate("""() => { const v = window.pygmWeb.editor.paint.canvas.element.getBoundingClientRect();
      return [v.x + v.width / 2, v.y + v.height / 2]; }""")
    page.mouse.click(*canvas)
    drawn = "window.pygmWeb.editor.paint.canvas.picture.data.some((v) => v)"
    assert page.evaluate(drawn)
    page.locator(f"button[title^='{undo}']").first.click()
    assert not page.evaluate(drawn)
    page.mouse.click(*canvas)
    saved = _saved(page, tmp_path)
    assert "sprites/spr_player.png" in saved and "spr_player" in json.loads(saved["project.json"])["assets"]["sprites"]


@needs_browser
def test_the_desktop_note_only_shows_on_desktop_lessons(site, browser_page):
    """docs/WEB_LESSONS_PLAN.md D4: a lesson written for the web editor has no "written for the desktop" note."""
    page = browser_page
    page.set_viewport_size({"width": 1400, "height": 900})
    page.goto(site + "?lang=en")
    page.click("#lessons")
    page.wait_for_selector("#tutorial iframe")
    note = page.locator("#tutorial p.desktopNote")
    lessons = json.loads((DATA / "index.json").read_text(encoding="utf-8"))["languages"]
    for lang in ("en", "ja"):
        page.select_option("#tutorial .language", lang)
        for i, lesson in enumerate(lessons[lang]):
            page.select_option("#tutorial .lesson", str(i))
            assert note.is_hidden() == bool(lesson.get("web")), (lang, lesson["folder"])
    assert lessons["en"][0].get("web") and lessons["de"][0].get("web") and not lessons["ja"][0].get("web")
