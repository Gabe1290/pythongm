"""The web editor on phones, tablets and computers (docs/WEB_MOBILE_LAYOUT_PLAN.md).

U0: a computer window keeps exactly today's layout (D1). Every later unit adds its phone
tests here, and this guard must stay green through all of them.

The helpers come from tools/survey_web_mobile.py, the survey that measured the plan's table.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import survey_web_mobile as survey  # noqa: E402


def _browser_ok():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch().close()
        return True
    except Exception:
        return False


browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

TOOLBAR_BUTTONS = ["newProject", "open", "save", "play", "exportGame", "import", "lessons", "menuButton"]


@pytest.fixture(scope="module")
def site():
    with survey.serve_web() as url:
        yield url


@pytest.fixture()
def open_on(site, tmp_path):
    """open_on(device, orientation) -> page with maze_1 open; closes the browser afterwards."""
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    b = pw.chromium.launch()
    zp = survey.maze_zip(tmp_path)

    def _open(device, orientation):
        page = b.new_context(**survey.context_options(pw, device, orientation)).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        survey.open_maze(page, site, zp)
        page.errors = errors
        page.context.tmp = str(tmp_path)
        return page
    yield _open
    b.close()
    pw.stop()


class _FakePlaywright:
    devices = {"Phone": {"viewport": {"width": 390, "height": 840}, "has_touch": True}}


def test_landscape_swaps_the_phones_sides():
    assert survey.context_options(_FakePlaywright, "Phone", "portrait")["viewport"] == {"width": 390, "height": 840}
    land = survey.context_options(_FakePlaywright, "Phone", "landscape")
    assert land["viewport"] == {"width": 840, "height": 390} and land["has_touch"]
    assert _FakePlaywright.devices["Phone"]["viewport"] == {"width": 390, "height": 840}   # not changed in place
    assert survey.context_options(_FakePlaywright, None, "computer") == survey.COMPUTER


def test_the_survey_covers_phones_both_ways_a_tablet_and_a_computer():
    names = {d for d, _ in survey.DEVICES}
    assert {"iPhone SE", "Pixel 5", "iPad Mini", None} <= names
    assert ("Pixel 5", "landscape") in survey.DEVICES and ("iPhone SE", "landscape") in survey.DEVICES


@browser
def test_a_computer_keeps_todays_layout(open_on):
    page = open_on(None, "computer")
    m = survey.measure(page)
    assert m["innerW"] == 1500 and m["docW"] == 1500, m
    assert m["toolbar"]["height"] <= 50, m["toolbar"]                     # one row
    assert m["title"] is not None                                         # the title is shown
    for bid in TOOLBAR_BUTTONS:                                           # every button on the toolbar itself
        assert page.evaluate(f"document.getElementById('{bid}').closest('#toolbar') !== null "
                             f"&& document.getElementById('{bid}').closest('#mainMenu') === null"), bid
        assert page.is_visible(f"#{bid}"), bid
    assert not page.is_visible("#treeToggle") and not page.is_visible("#propertiesToggle")
    assert m["tree"]["left"] == 0 and m["tree"]["width"] == 250, m["tree"]
    assert m["status"]["bottom"] == 900 and m["status"]["height"] <= 30, m["status"]

    survey.open_asset(page, "objects", 2500)
    m = survey.measure(page)
    assert m["properties"]["width"] == 300 and m["properties"]["right"] == 1500, m["properties"]
    assert m["blocks"]["height"] == 578, m["blocks"]                      # 36rem + its border
    assert page.is_visible("#objectProps select")                         # the object's settings are open

    survey.open_asset(page, "sprites")
    m = survey.measure(page)
    assert m["paintSide"]["width"] == 184 and m["paintSide"]["left"] < m["paintView"]["left"], m

    page.evaluate("document.querySelector('#lessons').click()")
    page.wait_for_timeout(1000)
    m = survey.measure(page)
    assert m["tutorial"]["width"] == 448 and m["tutorial"]["right"] == 1500, m["tutorial"]
    assert m["centre"]["width"] > 400, m["centre"]                        # the editor stays beside the lesson
    assert not page.errors, page.errors


# ---- U1: viewport and touch basics -------------------------------------------------------------

PHONES = [("iPhone SE", "portrait"), ("Pixel 5", "portrait"), ("Pixel 5", "landscape")]

_TOUCH_SIZES = """() => {
  const h = (sel) => { const e = document.querySelector(sel); return e ? e.getBoundingClientRect() : null; };
  const fs = (sel) => parseFloat(getComputedStyle(document.querySelector(sel)).fontSize);
  return { coarse: matchMedia('(pointer: coarse)').matches,
           shellH: h('#shell').height, innerH: innerHeight,
           filterFont: fs('#assetFilter'), tool: h('#save').height, toolW: h('#save').width,
           treeRow: h('#assets section[data-kind=objects] li').height,
           cat: h('#assets section[data-kind=objects] h2').height,
           close: h('#tabs .tabClose'), tab: h('#tabs [role=tab]').height };
}"""


@browser
@pytest.mark.parametrize("device,orientation", PHONES)
def test_a_phone_gets_touch_sized_targets_and_16px_fields(open_on, device, orientation):
    page = open_on(device, orientation)
    survey.open_asset(page, "objects", 2500)
    page.evaluate("document.querySelector('#treeToggle').click()")         # the tree is a drawer on a phone
    page.wait_for_timeout(200)
    m = page.evaluate(_TOUCH_SIZES)
    assert m["coarse"], m
    assert abs(m["shellH"] - m["innerH"]) < 1, m                          # the frame is the visible height
    assert m["filterFont"] >= 16, m                                       # iOS does not zoom on focus
    assert m["treeRow"] >= 44 and m["cat"] >= 44, m
    assert m["close"]["width"] >= 40 and m["close"]["height"] >= 40, m
    for sel in ("#objectProps select", "#paneEditorFields input, #paneEditorFields select"):
        for size in page.eval_on_selector_all(sel, "els => els.map(e => parseFloat(getComputedStyle(e).fontSize))"):
            assert size >= 16, (sel, size)
    assert not page.errors, page.errors


@browser
def test_a_mouse_keeps_the_small_sizes(open_on):
    page = open_on(None, "computer")
    survey.open_asset(page, "objects", 2500)
    m = page.evaluate(_TOUCH_SIZES)
    assert not m["coarse"]
    assert m["tool"] < 36 and m["treeRow"] < 30 and m["filterFont"] < 16, m


def test_the_page_reaches_under_a_notch_and_pads_for_it():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    assert "viewport-fit=cover" in html
    assert "100dvh" in html
    for side in ("top", "left", "right", "bottom"):
        assert f"env(safe-area-inset-{side})" in html, side


# ---- U2: a one-row toolbar on a phone ---------------------------------------------------------

MOVED = ["newProject", "open", "exportGame", "import", "lessons"]
STAYS = ["treeToggle", "save", "play", "propertiesToggle", "menuButton"]
_WHERE = """(ids) => Object.fromEntries(ids.map(id => { const e = document.getElementById(id);
  return [id, e.closest('#menuTools') ? 'menu' : (e.closest('#toolbar') ? 'toolbar' : 'elsewhere')]; }))"""
_TOOLBAR_ORDER = """() => [...document.querySelectorAll('#toolbar > button.tool')].map(b => b.id)"""


@browser
@pytest.mark.parametrize("device,orientation", PHONES + [("iPhone SE", "landscape")])
def test_a_phone_has_a_one_row_toolbar_with_the_rest_in_the_menu(open_on, device, orientation):
    page = open_on(device, orientation)
    m = survey.measure(page)
    assert m["toolbar"]["height"] <= 56, m["toolbar"]
    assert m["title"] is None                                             # no room for the title
    where = page.evaluate(_WHERE, MOVED + STAYS)
    assert all(where[i] == "menu" for i in MOVED), where
    assert all(where[i] == "toolbar" for i in STAYS), where
    for bid in STAYS:
        box = page.locator(f"#{bid}").bounding_box()
        assert box["width"] >= 44 and box["height"] >= 44, (bid, box)
        assert box["x"] >= 0 and box["x"] + box["width"] <= m["innerW"], (bid, box)
    page.click("#menuButton")
    names = page.eval_on_selector_all("#menuTools .tool", "bs => bs.map(b => [b.id, b.innerText.trim()])")
    assert [n[0] for n in names] == MOVED and all(n[1] for n in names), names    # names shown beside icons
    menu = page.locator("#mainMenu").bounding_box()
    assert menu["y"] + menu["height"] <= m["innerH"] + 0.5, menu          # the menu scrolls, not the page
    assert menu["x"] >= 0, menu
    assert not page.errors, page.errors


@browser
def test_a_button_in_the_menu_works_and_closes_the_menu(open_on):
    page = open_on("Pixel 5", "portrait")
    page.click("#menuButton")
    page.click("#menuTools #lessons")
    page.wait_for_selector("#tutorial:not([hidden])")
    assert page.is_hidden("#mainMenu")
    assert page.get_attribute("#lessons", "aria-pressed") == "true"
    assert not page.errors, page.errors


@browser
def test_the_buttons_go_back_when_the_screen_grows(open_on):
    page = open_on("Pixel 5", "portrait")
    page.set_viewport_size({"width": 1300, "height": 900})                # a tablet-sized window
    page.wait_for_timeout(200)
    where = page.evaluate(_WHERE, MOVED)
    assert all(v == "toolbar" for v in where.values()), where
    assert page.evaluate(_TOOLBAR_ORDER) == ["newProject", "open", "save", "play", "stop", "exportGame",
                                             "import", "lessons", "treeToggle", "propertiesToggle"]
    assert page.is_hidden("#menuTools")
    page.set_viewport_size({"width": 393, "height": 727})                 # and come back on a phone
    page.wait_for_timeout(200)
    assert all(v == "menu" for v in page.evaluate(_WHERE, MOVED).values())


@browser
def test_a_tablet_keeps_every_button_on_a_one_row_toolbar(open_on):
    page = open_on("iPad Mini", "portrait")
    m = survey.measure(page)
    assert m["toolbar"]["height"] <= 60, m["toolbar"]
    assert all(v == "toolbar" for v in page.evaluate(_WHERE, MOVED).values())


@browser
def test_test_game_gets_room_on_the_smallest_phone(open_on):
    page = open_on("iPhone SE", "portrait")
    page.evaluate("document.querySelector('#play').click()")
    page.wait_for_selector("#game iframe")
    frame = next(f for f in page.frames if f != page.main_frame)
    frame.wait_for_function("window.game && game.currentRoom", timeout=20000)
    page.wait_for_timeout(500)
    canvas = frame.evaluate("document.getElementById('gameCanvas').getBoundingClientRect().height")
    assert canvas >= 150, canvas                                          # was ~72 px with a 3-row toolbar


def test_the_phone_query_is_the_plans():
    js = (ROOT / "web" / "src" / "phone_toolbar.js").read_text(encoding="utf-8")
    assert "export const PHONE_QUERY = '(max-width: 640px), (max-height: 500px) and (pointer: coarse)';" in js


# ---- U3: the block editor fills the pane --------------------------------------------------------

def _blocks_frame(page):
    page.wait_for_function("!!document.querySelector('#blocks iframe')?.contentWindow?.blocklyApi?.loadEvents")
    return next(f for f in page.frames if "blockly_workspace" in f.url)


def _open_person(page):
    page.evaluate("[...document.querySelectorAll('#assets section[data-kind=objects] li')]"
                  ".find(li => li.textContent.includes('obj_person')).click()")
    frame = _blocks_frame(page)
    frame.wait_for_function("Blockly.getMainWorkspace().getTopBlocks().length > 0")
    page.wait_for_timeout(500)
    return frame


_FIT = """() => { const c = document.getElementById('centre'), f = document.querySelector('#blocks iframe');
  const cr = c.getBoundingClientRect(), fr = f.getBoundingClientRect();
  return { frameTop: fr.top, frameBottom: fr.bottom, frameH: fr.height, centreBottom: cr.bottom,
           scrolls: c.scrollHeight > c.clientHeight + 1, src: f.src }; }"""
_BLOCKLY = """() => ({ scale: Blockly.getMainWorkspace().scale,
  toolbox: document.querySelector('.blocklyToolbox').getBoundingClientRect().width,
  compact: document.documentElement.classList.contains('compact') })"""


@browser
@pytest.mark.parametrize("device", ["iPhone SE", "Pixel 5", "iPhone 13"])
def test_on_a_phone_the_blocks_fill_the_pane_and_the_pane_does_not_scroll(open_on, device):
    page = open_on(device, "portrait")
    frame = _open_person(page)
    m = page.evaluate(_FIT)
    assert "compact=1" in m["src"], m
    assert m["frameBottom"] <= m["centreBottom"] + 0.5, m                # the whole frame is on screen
    assert m["centreBottom"] - m["frameBottom"] < 40, m                  # and it reaches the bottom
    assert not m["scrolls"], m                                           # nothing behind it to scroll
    b = frame.evaluate(_BLOCKLY)
    assert b["compact"] and b["scale"] == pytest.approx(0.8) and b["toolbox"] < 120, b
    assert not page.errors, page.errors


@browser
@pytest.mark.parametrize("device,orientation", [(None, "computer"), ("iPad Mini", "portrait")])
def test_a_computer_and_a_tablet_keep_the_full_block_editor(open_on, device, orientation):
    page = open_on(device, orientation)
    frame = _open_person(page)
    m = page.evaluate(_FIT)
    assert "compact" not in m["src"] and m["frameH"] == 578, m
    b = frame.evaluate(_BLOCKLY)
    assert not b["compact"] and b["scale"] == pytest.approx(1.2) and b["toolbox"] >= 180, b


@browser
def test_a_finger_drags_a_block_not_the_page(open_on):
    page = open_on("Pixel 5", "portrait")
    frame = _open_person(page)
    start = frame.evaluate("""() => { const b = Blockly.getMainWorkspace().getTopBlocks(true)[0];
        const r = b.getSvgRoot().getBoundingClientRect(); const xy = b.getRelativeToSurfaceXY();
        return { id: b.id, x: r.left + 12, y: r.top + 8, bx: xy.x, by: xy.y }; }""")
    off = page.locator("#blocks iframe").bounding_box()
    x, y = off["x"] + start["x"], off["y"] + start["y"]
    cdp = page.context.new_cdp_session(page)

    def touch(kind, px, py):
        pts = [] if kind == "touchEnd" else [{"x": px, "y": py}]
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": pts})
    touch("touchStart", x, y)
    for i in range(1, 11):
        touch("touchMove", x + 6 * i, y + 9 * i)
        page.wait_for_timeout(16)
    touch("touchEnd", 0, 0)
    page.wait_for_timeout(300)
    moved = frame.evaluate("""(id) => { const xy = Blockly.getMainWorkspace().getBlockById(id).getRelativeToSurfaceXY();
                                        return { bx: xy.x, by: xy.y }; }""", start["id"])
    assert (moved["bx"], moved["by"]) != (start["bx"], start["by"]), (start, moved)
    assert page.evaluate("document.getElementById('centre').scrollTop") == 0
    assert page.evaluate("document.scrollingElement.scrollTop") == 0


def test_the_desktop_never_asks_for_the_compact_page():
    page = (ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html").read_text(encoding="utf-8")
    assert "get('compact') === '1'" in page
    assert "classList.contains('compact') ? 0.8 : 1.2" in page
    for py in (ROOT / "editors").rglob("*.py"):
        assert "compact=1" not in py.read_text(encoding="utf-8"), py


# ---- U4: the object's settings fold away on a phone -----------------------------------------------

LANGS = ["en", "fr", "de", "es", "it", "pl", "pt", "ru", "sl", "uk"]


@browser
def test_on_a_phone_the_settings_are_folded_and_still_save(open_on):
    page = open_on("iPhone SE", "portrait")
    _open_person(page)
    assert page.is_visible("#propsToggle") and page.is_hidden("#objectProps")
    assert page.get_attribute("#propsToggle", "aria-expanded") == "false"
    assert page.locator("#blocks iframe").bounding_box()["height"] >= 300   # was 238 with the settings open
    page.click("#propsToggle")
    assert page.is_visible("#objectProps select[data-prop=sprite]")
    assert page.get_attribute("#propsToggle", "aria-expanded") == "true"
    page.click("#objectProps input[data-prop=persistent]")
    page.wait_for_function("window.pygmWeb.project.assets().get('objects', 'obj_person').persistent === true")
    page.click("#propsToggle")
    assert page.is_hidden("#objectProps")
    assert not page.errors, page.errors


@browser
@pytest.mark.parametrize("lang", LANGS)
def test_the_blocks_list_properties_bar_fits_a_small_phone_in_every_language(open_on, lang):
    page = open_on("iPhone SE", "portrait")
    page.goto(page.url.replace("lang=en", f"lang={lang}"))
    survey.open_maze(page, page.url, survey.maze_zip(Path(page.context.tmp)))
    _open_person(page)
    bar = page.evaluate("""() => { const b = document.querySelector('#editorArea .editorBar');
        return { sw: b.scrollWidth, cw: b.clientWidth, h: b.getBoundingClientRect().height,
                 text: document.getElementById('propsToggle').textContent }; }""")
    assert bar["sw"] <= bar["cw"] + 1 and bar["h"] < 56, bar                       # one line, nothing cut off
    assert bar["text"].strip(" ▸") and bar["text"].strip(" ▸") != "Properties" or lang == "en", bar


@browser
def test_a_computer_shows_the_settings_and_no_fold_button(open_on):
    page = open_on(None, "computer")
    _open_person(page)
    assert page.is_hidden("#propsToggle") and page.is_visible("#objectProps select[data-prop=sprite]")
    survey.open_asset(page, "sprites")
    # no empty bar over a picture editor: is_hidden() would also accept a 0-px bar whose margin still pushes
    # the editor down (a regression U4 shipped and U6 fixed)
    assert page.evaluate("getComputedStyle(document.querySelector('#editorArea .editorBar')).display") == "none"


# ---- U5: the lesson is a sheet over the editor on a phone -------------------------------------------

def _open_lesson(page):
    page.evaluate("document.querySelector('#lessons').click()")
    page.wait_for_selector("#tutorial iframe")
    page.wait_for_function("document.querySelector('#tutorial .where')?.textContent.trim().length > 0")


def _where(page):
    return page.text_content("#tutorial .where").strip()


@browser
@pytest.mark.parametrize("device,orientation", [("Pixel 5", "portrait"), ("iPhone SE", "portrait"), ("Pixel 5", "landscape")])
def test_on_a_phone_the_lesson_covers_the_editor_and_comes_back_on_the_same_page(open_on, device, orientation):
    page = open_on(device, orientation)
    _open_lesson(page)
    m = survey.measure(page)
    panes = page.locator(".panes").bounding_box()
    assert m["tutorial"]["width"] == round(panes["width"]) and m["tutorial"]["left"] == 0, (m["tutorial"], panes)
    assert m["tutorial"]["height"] == round(panes["height"]), (m["tutorial"], panes)
    assert page.is_visible("#tutorial .toEditor") and page.is_visible("#tutorial .phoneTip")
    assert page.is_hidden("#lessonShow")
    page.click("#tutorial button:has-text('Next')")
    page.wait_for_function("document.querySelector('#tutorial .where').textContent.includes('2')")
    here = _where(page)
    page.click("#tutorial .toEditor")
    assert page.is_hidden("#tutorial") and page.is_visible("#lessonShow")
    assert page.is_visible("#centre")
    page.click("#lessonShow")
    assert page.is_visible("#tutorial") and page.is_hidden("#lessonShow")
    assert _where(page) == here                                           # the same page
    assert page.get_attribute("#lessons", "aria-pressed") == "true"
    assert not page.errors, page.errors


@browser
def test_opening_the_asset_tree_puts_the_lesson_away(open_on):
    page = open_on("Pixel 5", "portrait")
    _open_lesson(page)
    page.click("#treeToggle")
    assert page.is_visible("#treePane") and page.is_hidden("#tutorial") and page.is_visible("#lessonShow")
    page.evaluate("document.querySelector('#assets section[data-kind=rooms] li').click()")
    page.wait_for_timeout(600)
    page.click("#lessonShow")
    assert page.is_visible("#tutorial")


@browser
def test_closing_the_lesson_leaves_no_show_button(open_on):
    page = open_on("Pixel 5", "portrait")
    _open_lesson(page)
    page.click("#tutorial button:has-text('Close')")
    assert page.is_hidden("#tutorial") and page.is_hidden("#lessonShow")
    _open_lesson(page)
    page.click("#tutorial .toEditor")                                     # put away, then closed from the menu
    page.click("#menuButton")
    page.click("#menuTools #lessons")
    assert page.is_hidden("#tutorial") and page.is_hidden("#lessonShow")
    _open_lesson(page)                                                    # it opens as a sheet again
    assert page.is_visible("#tutorial") and page.is_hidden("#lessonShow")


@browser
@pytest.mark.parametrize("device,orientation", [(None, "computer"), ("iPad Mini", "portrait")])
def test_a_computer_and_a_tablet_keep_the_lesson_beside_the_editor(open_on, device, orientation):
    page = open_on(device, orientation)
    _open_lesson(page)
    m = survey.measure(page)
    assert m["centre"]["width"] > 300 and m["tutorial"]["left"] >= m["centre"]["right"] - 1, m
    assert page.is_hidden("#tutorial .toEditor") and page.is_hidden("#tutorial .phoneTip")
    assert page.is_hidden("#lessonShow")


def test_the_lesson_words_exist_in_every_language():
    import re
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        text = f.read_text(encoding="utf-8")
        for key in ("lessonToEditor", "lessonShow", "lessonPhoneTip"):
            assert re.search(rf"\b{key}: '[^']+'", text), (f.name, key)
        assert "☰" in re.search(r"lessonPhoneTip: '([^']+)'", text).group(1), f.name
    fr = (ROOT / "web" / "src" / "i18n" / "fr.js").read_text(encoding="utf-8")
    assert "lessonToEditor: 'Retour à l’éditeur'" in fr and "Afficher la leçon" in fr


# ---- U6: the drawing editors on a phone ------------------------------------------------------------

_PAINT = """() => { const box = (s) => { const e = document.querySelector(s); const r = e.getBoundingClientRect();
    return { top: r.top, bottom: r.bottom, left: r.left, right: r.right, width: r.width, height: r.height,
             shown: getComputedStyle(e).display !== 'none' && r.height > 0 }; };
  return { view: box('.paintView'), tools: box('.paintTools'), swatches: box('.paintSwatches'),
           more: box('.paintMore'), size: box('.paintSize'), below: box('.paintBelow'),
           centre: box('#centre'), propsToggle: getComputedStyle(document.getElementById('propsToggle')).display }; }"""


def _stroke(page):
    """Draws a line across the middle of the drawing; True when Undo became possible."""
    page.click(".paintTools button >> nth=0")                            # the pencil
    box = page.locator(".paintView canvas").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(x - 20, y)
    page.mouse.down()
    for i in range(10):
        page.mouse.move(x - 20 + 4 * i, y + 2 * i)
    page.mouse.up()
    page.wait_for_timeout(200)
    return page.is_enabled(".paintBar [data-command=undo]")


@browser
@pytest.mark.parametrize("device,orientation", PHONES)
def test_on_a_phone_the_sprite_editor_gives_the_drawing_the_width(open_on, device, orientation):
    page = open_on(device, orientation)
    survey.open_asset(page, "objects", 2500)                             # an object first: its bar must not stay
    survey.open_asset(page, "sprites")
    m = page.evaluate(_PAINT)
    assert m["propsToggle"] == "none", m                                 # no object Properties button here
    if orientation == "portrait":
        assert m["view"]["width"] >= 0.9 * (m["centre"]["width"] - 32), m     # the full width of the pane
        assert m["tools"]["height"] <= 50 and m["swatches"]["height"] <= 40, m     # one strip each
    else:
        assert m["tools"]["right"] < m["view"]["left"], m                 # sideways: a column (U8)
    assert m["more"]["shown"] and not m["size"]["shown"] and not m["below"]["shown"], m
    if orientation == "portrait":
        assert m["view"]["height"] >= 250, m
        assert m["centre"]["bottom"] - m["view"]["bottom"] < 30, m       # reaches the bottom of the pane
    tools = page.locator(".paintTools button")
    for i in range(tools.count()):                                       # every tool can be reached (the strip scrolls)
        tools.nth(i).click()
        assert tools.nth(i).get_attribute("aria-pressed") == "true", i
    assert _stroke(page)
    page.click(".paintMore")
    m = page.evaluate(_PAINT)
    assert m["size"]["shown"] and m["below"]["shown"], m                 # settings and frames come back
    assert page.get_attribute(".paintMore", "aria-expanded") == "true"
    assert not page.errors, page.errors


@browser
def test_on_a_phone_the_background_editor_folds_its_settings_too(open_on):
    page = open_on("Pixel 5", "portrait")
    page.click("#treeToggle")
    page.once("dialog", lambda d: d.accept("bg_sky"))
    page.click("#assets section[data-kind=backgrounds] h2 button")
    page.get_by_role("menuitem", name="Draw a new background").click()
    page.wait_for_selector(".backgroundEditor .paintView canvas")
    page.wait_for_timeout(300)
    m = page.evaluate(_PAINT)
    assert m["view"]["width"] >= 0.9 * (m["centre"]["width"] - 32) and m["view"]["height"] >= 250, m
    assert page.is_hidden(".backgroundEditor .bgSettings >> nth=0")
    page.click(".paintMore")
    assert page.is_visible(".backgroundEditor .bgSettings >> nth=0")
    assert not page.errors, page.errors


@browser
def test_a_computer_keeps_the_tool_column(open_on):
    page = open_on(None, "computer")
    survey.open_asset(page, "sprites")
    m = page.evaluate(_PAINT)
    assert not m["more"]["shown"] and m["size"]["shown"] and m["below"]["shown"], m
    assert m["tools"]["width"] < 190 and m["view"]["left"] > m["tools"]["right"], m


def test_the_more_word_exists_in_every_language():
    import re
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        assert re.search(r"\bpaintMore: '[^']+'", f.read_text(encoding="utf-8")), f.name


# ---- U7: the room editor on a phone ----------------------------------------------------------------

_ROOM = """() => { const r = window.pygmWeb.project.assets().get('rooms', 'room0');
  const s = document.querySelector('.roomScroll'), c = document.querySelector('.roomCanvas').getBoundingClientRect();
  return { count: r.instances.length, left: s.scrollLeft, top: s.scrollTop, canvasW: c.width, canvasX: c.left, canvasY: c.top,
           sw: s.scrollWidth, cw: s.clientWidth }; }"""
_FREE_CELL = """() => { const r = window.pygmWeb.project.assets().get('rooms', 'room0');
  const used = new Set(r.instances.map(i => `${Math.floor(i.x / 32)},${Math.floor(i.y / 32)}`));
  for (let y = 1; y < 6; y++) for (let x = 1; x < 6; x++) if (!used.has(`${x},${y}`)) return [x * 32 + 16, y * 32 + 16];
  return null; }"""


def _touch(page):
    cdp = page.context.new_cdp_session(page)

    def send(kind, *points):
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [
            {"x": x, "y": y, "id": i} for i, (x, y) in enumerate(points)]})
    return send


def _open_room(page):
    survey.open_asset(page, "rooms")
    page.wait_for_selector(".roomCanvas")
    page.wait_for_timeout(300)
    return page.evaluate(_ROOM)


@browser
def test_on_a_phone_the_room_buttons_are_one_row_and_the_room_fills_the_pane(open_on):
    page = open_on("Pixel 5", "portrait")
    _open_room(page)
    row = page.evaluate("""() => { const r = document.querySelector('.roomTools').getBoundingClientRect();
        const s = document.querySelector('.roomScroll').getBoundingClientRect(), c = document.getElementById('centre').getBoundingClientRect();
        return { rowH: r.height, scrollBottom: s.bottom, centreBottom: c.bottom }; }""")
    assert row["rowH"] < 56, row
    assert row["centreBottom"] - row["scrollBottom"] < 60, row           # only the instance count below
    assert page.is_visible(".roomPan")
    assert not page.errors, page.errors


@browser
def test_with_scroll_on_a_finger_moves_the_view_and_adds_nothing(open_on):
    page = open_on("Pixel 5", "portrait")
    before = _open_room(page)
    assert before["sw"] > before["cw"], before                           # the 640 px room is wider than the phone
    page.click(".roomPan")
    assert page.get_attribute(".roomPan", "aria-pressed") == "true"
    x, y = before["canvasX"] + 200, before["canvasY"] + 150
    send = _touch(page)
    send("touchStart", (x, y))
    for i in range(1, 11):
        send("touchMove", (x - 15 * i, y))
    send("touchEnd")
    after = page.evaluate(_ROOM)
    assert after["left"] > before["left"] + 100, (before, after)
    assert after["count"] == before["count"], (before, after)


@browser
def test_two_fingers_scroll_and_undo_what_the_first_finger_painted(open_on):
    page = open_on("Pixel 5", "portrait")
    before = _open_room(page)
    cell = page.evaluate(_FREE_CELL)
    x, y = before["canvasX"] + cell[0], before["canvasY"] + cell[1]
    send = _touch(page)
    send("touchStart", (x, y))                                           # paints one instance...
    page.wait_for_timeout(50)
    assert page.evaluate(_ROOM)["count"] == before["count"] + 1
    send("touchStart", (x, y), (x + 60, y + 10))                         # ...which the second finger takes back
    for i in range(1, 11):
        send("touchMove", (x - 15 * i, y), (x + 60 - 15 * i, y + 10))
    send("touchEnd")
    after = page.evaluate(_ROOM)
    assert after["count"] == before["count"], (before, after)
    assert after["left"] > before["left"] + 100, (before, after)
    assert not page.errors, page.errors


@browser
def test_a_tap_still_places_an_instance(open_on):
    page = open_on("Pixel 5", "portrait")
    before = _open_room(page)
    cell = page.evaluate(_FREE_CELL)
    page.touchscreen.tap(before["canvasX"] + cell[0], before["canvasY"] + cell[1])
    page.wait_for_timeout(100)
    assert page.evaluate(_ROOM)["count"] == before["count"] + 1


@browser
def test_a_computer_has_no_scroll_button(open_on):
    page = open_on(None, "computer")
    _open_room(page)
    assert page.is_hidden(".roomPan")


def test_the_scroll_words_exist_in_every_language():
    import re
    for f in sorted((ROOT / "web" / "src" / "i18n").glob("*.js")):
        text = f.read_text(encoding="utf-8")
        assert re.search(r"\broomPan: '[^']+', roomPanHint: '[^']+'", text), f.name


# ---- U8: a phone held sideways ---------------------------------------------------------------------

_SCROLLS = """() => { const c = document.getElementById('centre');
  return { centre: c.scrollHeight > c.clientHeight + 1, page: document.documentElement.scrollHeight > innerHeight + 1 }; }"""


@browser
@pytest.mark.parametrize("device", ["Pixel 5", "iPhone SE"])
def test_sideways_the_blocks_fit_without_scrolling(open_on, device):
    page = open_on(device, "landscape")
    _open_person(page)
    m = survey.measure(page)
    assert m["blocks"]["bottom"] <= m["innerH"] + 0.5, m
    assert page.evaluate(_SCROLLS) == {"centre": False, "page": False}
    if device == "Pixel 5":
        assert m["blocks"]["height"] >= 220, m["blocks"]                 # 200 before U8
    assert m["status"] is None, m["status"]                              # nothing to say: no status bar


@browser
def test_sideways_the_drawing_tools_are_a_column_beside_the_drawing(open_on):
    page = open_on("iPhone SE", "landscape")
    survey.open_asset(page, "sprites")
    m = page.evaluate(_PAINT)
    assert m["tools"]["right"] < m["view"]["left"], m
    assert m["view"]["height"] >= 150 and m["view"]["width"] >= 350, m
    assert m["view"]["bottom"] <= page.evaluate("innerHeight") + 0.5, m
    assert _stroke(page)


@browser
def test_sideways_the_status_bar_comes_back_when_it_has_something(open_on):
    page = open_on("Pixel 5", "landscape")
    assert survey.measure(page)["status"] is None
    _open_lesson(page)
    page.click("#tutorial .toEditor")
    assert page.is_visible("#lessonShow")                                # the way back to the lesson stays
    page.click("#lessonShow")
    page.evaluate("document.getElementById('status').textContent = 'Saved'")
    assert survey.measure(page)["status"] is not None


@browser
def test_upright_the_status_bar_stays(open_on):
    page = open_on("Pixel 5", "portrait")
    m = survey.measure(page)
    assert m["status"] is not None and m["status"]["bottom"] == m["innerH"], m["status"]


@browser
def test_sideways_the_room_drops_its_instance_count(open_on):
    page = open_on("iPhone SE", "landscape")
    _open_room(page)
    assert page.is_hidden(".roomInfo")
    box = page.locator(".roomScroll").bounding_box()
    assert box["height"] >= 120 and box["y"] + box["height"] <= 320.5, box
