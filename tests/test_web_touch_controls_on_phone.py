"""The on-screen arrows are on a phone's screen, in Test Game and in an HTML5 export.

Reported 2026-12-28 from a phone: "when running the game, there are no on-screen
arrows". They were there, but under the game's title, the keyboard hint and the
Pause/Restart bar, below the bottom of the screen; in the web editor the game frame
kept the room's own height (480 + 170 px) in a pane a phone leaves 400-560 px for.

On a touchscreen the game page (export/HTML5/templates, shared by Test Game and the
export) now puts the buttons straight under the game, leaves the title and the
keyboard hint out and shrinks the game until everything fits (engine.js
_fitTouchLayout); Test Game makes its frame as tall as the visible part of the
editor and scrolls to it (web/src/play.js fitFrameToScreen). Without a touchscreen
nothing changes.
"""
import functools
import http.server
import io
import re
import sys
import threading
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ENGINE = ROOT / "export" / "HTML5" / "templates" / "engine.js"
TEMPLATE = ROOT / "export" / "HTML5" / "templates" / "game_template.html"
PLAY = WEB / "src" / "play.js"
PHONES = ["Pixel 5", "iPhone SE", "iPhone 13"]


def _browser_ok():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch().close()
        return True
    except Exception:
        return False


browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

_LAYOUT = """() => {
  const box = (id) => { const e = document.getElementById(id); if (!e) return null;
    const r = e.getBoundingClientRect(); return [r.top, r.bottom, r.left, r.right]; };
  return { dpad: box('dpad'), canvas: box('gameCanvas'), controls: box('controls'), hud: box('hudBar'),
           shown: getComputedStyle(document.getElementById('touchControls')).display,
           title: getComputedStyle(document.querySelector('.title')).display,
           innerH: innerHeight, innerW: innerWidth };
}"""


@pytest.fixture()
def site():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(WEB)))
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/index.html?lang=en"
    srv.shutdown()


def _maze_zip(tmp_path):
    src = ROOT / "examples" / "maze_1"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for f in sorted(src.rglob("*")):
            if f.is_file():
                z.writestr(f.relative_to(src).as_posix(), f.read_bytes())
    path = tmp_path / "maze_1.zip"
    path.write_bytes(buf.getvalue())
    return path


def _test_game(p, site, zip_path, device):
    """Opens maze_1 in the web editor on `device`, presses Test Game; returns (page, game frame)."""
    b = p.chromium.launch()
    page = b.new_context(**p.devices[device]).new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(site)
    page.set_input_files("#file", str(zip_path))
    page.wait_for_selector("#assets section[data-kind=objects]", state="attached")
    page.evaluate("document.querySelector('#play').click()")
    page.wait_for_selector("#game iframe")
    frame = next(f for f in page.frames if f != page.main_frame)
    frame.wait_for_function("window.game && game.currentRoom", timeout=20000)
    page.wait_for_timeout(500)
    assert not errors, errors
    return b, page, frame


def _visible_bottom(page):
    """Where the editor stops showing the centre pane: its status bar, else the window."""
    return page.evaluate("""() => { const c = document.getElementById('centre').getBoundingClientRect();
                                    return Math.min(c.bottom, innerHeight); }""")


@browser
@pytest.mark.parametrize("device", PHONES)
def test_test_game_shows_the_arrows_on_a_phone(site, tmp_path, device):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, page, frame = _test_game(p, site, _maze_zip(tmp_path), device)
        try:
            top = page.locator("#game iframe").bounding_box()["y"]
            tabs_bottom = page.evaluate("document.getElementById('tabs').getBoundingClientRect().bottom")
            bottom = _visible_bottom(page)
            lay = frame.evaluate(_LAYOUT)
            assert lay["shown"] == "flex" and lay["title"] == "none", lay
            dpad_top, dpad_bottom = top + lay["dpad"][0], top + lay["dpad"][1]
            canvas_top = top + lay["canvas"][0]
            # the whole d-pad and the score bar above the game are on screen, the score bar under the editor tabs
            assert tabs_bottom <= top + lay["hud"][0] and dpad_bottom <= bottom, (device, tabs_bottom, lay, dpad_bottom, bottom)
            assert lay["dpad"][1] <= lay["controls"][0], lay                   # the arrows come before Pause / Restart
            assert lay["dpad"][1] <= lay["innerH"] + 0.5, lay                  # nothing scrolled inside the game frame
            assert lay["controls"][1] <= lay["innerH"] + 0.5, lay              # Pause / Restart too
            assert lay["dpad"][3] <= lay["innerW"] + 0.5, lay                  # and nothing off the right edge
            assert lay["canvas"][1] <= lay["dpad"][0], lay                     # the arrows are under the game
            assert dpad_top > canvas_top
        finally:
            b.close()


@browser
def test_test_game_on_a_computer_is_unchanged(site, tmp_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b, page, frame = _test_game(p, site, _maze_zip(tmp_path), "Desktop Chrome")
        try:
            assert page.evaluate("document.querySelector('#game iframe').style.height") == "650px"   # 480 + 170
            lay = frame.evaluate(_LAYOUT)
            assert lay["shown"] == "none" and lay["title"] != "none", lay
            assert not frame.evaluate("document.body.classList.contains('touch')")
            assert lay["canvas"][1] - lay["canvas"][0] == pytest.approx(480, abs=1), lay       # full size
        finally:
            b.close()


@browser
@pytest.mark.parametrize("device", ["Pixel 5", "iPhone SE", "Desktop Chrome"])
def test_an_exported_game_fits_a_phone(tmp_path, device):
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(ROOT))
    from export.HTML5.html5_exporter import HTML5Exporter
    out = tmp_path / "out"
    assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out, {"language": "en"})
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            page = b.new_context(**p.devices[device]).new_page()
            page.goto(next(out.glob("*.html")).as_uri())
            page.wait_for_function("window.game && game.currentRoom", timeout=30000)
            page.wait_for_timeout(300)
            lay = page.evaluate(_LAYOUT)
            if device == "Desktop Chrome":
                assert lay["shown"] == "none" and lay["title"] != "none", lay
                assert lay["canvas"][1] - lay["canvas"][0] == pytest.approx(480, abs=1), lay
            else:
                assert lay["shown"] == "flex", lay
                assert lay["dpad"][1] <= lay["innerH"] + 0.5 and lay["controls"][1] <= lay["innerH"] + 0.5, lay
                assert lay["canvas"][1] <= lay["dpad"][0], lay
                assert lay["dpad"][1] <= lay["controls"][0], lay
        finally:
            b.close()


@browser
def test_touch_1_forces_the_phone_layout_on_a_computer(tmp_path):
    """The desktop IDE's phone preview plays the export in a web view on a computer, which has no
    touchscreen: ?touch=1 gives it the phone layout (docs/DESKTOP_PHONE_PREVIEW_PLAN.md D7), at the
    preview's game area (379 x 555), and it fits there."""
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(ROOT))
    from export.HTML5.html5_exporter import HTML5Exporter
    out = tmp_path / "out"
    assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out, {"language": "en"})
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            page = b.new_context(viewport={"width": 379, "height": 555}).new_page()
            assert not page.evaluate("('ontouchstart' in window) || navigator.maxTouchPoints > 0")
            page.goto(next(out.glob("*.html")).as_uri() + "?touch=1")
            page.wait_for_function("window.game && game.currentRoom", timeout=30000)
            page.wait_for_timeout(300)
            lay = page.evaluate(_LAYOUT)
            assert lay["shown"] == "flex" and lay["title"] == "none", lay
            assert lay["dpad"][1] <= lay["innerH"] + 0.5 and lay["controls"][1] <= lay["innerH"] + 0.5, lay
            assert lay["canvas"][1] <= lay["dpad"][0] and lay["canvas"][3] <= lay["innerW"] + 0.5, lay
        finally:
            b.close()


# --------------------------------------------------------------- CI (no browser): pin the pieces in the sources

def test_the_engine_lays_the_page_out_for_a_touchscreen():
    engine = ENGINE.read_text(encoding="utf-8")
    setup = engine[engine.index("setupTouchControls() {"):engine.index("const CANONICAL_TO_JS_KEY")]
    assert "document.body.classList.add('touch')" in setup
    assert "this._touchLayout = true" in setup
    assert "window.addEventListener('resize', () => this._fitTouchLayout())" in setup
    size = engine[engine.index("_sizeCanvasForRoom(room) {"):engine.index("_fitTouchLayout() {")]
    assert "this._fitTouchLayout();" in size
    fit = engine[engine.index("_fitTouchLayout() {"):engine.index("_logicStep() {")]
    assert "if (!this._touchLayout" in fit                                 # never on a computer
    assert re.search(r"window\.innerHeight - rest", fit)
    assert re.search(r"Math\.max\(60, room\) \* w / h", fit)               # keeps the room's shape


def test_the_template_moves_the_buttons_under_the_game_on_a_touchscreen():
    css = TEMPLATE.read_text(encoding="utf-8")
    for rule in ("body.touch .title", "body.touch .instructions", "body.touch #controls", "body.touch #touchControls"):
        assert rule in css, rule
    controls = css[css.index("body.touch #controls {"):]
    assert controls[:controls.index("}")].count("order: 1") == 1
    html = css[css.index("<body>"):]
    # Pause/Restart come before the buttons in the page; only `order` puts the buttons first on a phone
    assert html.index('id="controls"') < html.index("{touch_controls_html}")


def test_test_game_fits_its_frame_to_the_screen_on_a_touchscreen():
    play = PLAY.read_text(encoding="utf-8")
    body = play[play.index("export async function play("):play.index("export function fitFrameToScreen")]
    assert "fitFrameToScreen(frame);" in body
    fit = play[play.index("export function fitFrameToScreen"):]
    fit = fit[:fit.index("\n}\n")]
    assert "if (!touch) return false;" in fit
    assert "position === 'sticky'" in fit                                  # the editor tabs pinned over the pane
    assert "pane.scrollTop +=" in fit


def test_the_web_editor_runs_the_same_game_page():
    """Test Game runs tools/gen_web_data.py's copies of the export's engine and page."""
    runtime = WEB / "data" / "runtime"
    assert "_fitTouchLayout() {" in (runtime / "engine.js").read_text(encoding="utf-8")
    assert "body.touch #controls" in (runtime / "template.html").read_text(encoding="utf-8")
