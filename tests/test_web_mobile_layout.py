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
