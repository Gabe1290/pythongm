"""HTML5 export: the `anykey` keyboard sub-event.

Desktop (runtime/input_handler.py) fires `anykey` for all three keyboard
event flavours (keyboard_press, keyboard [held], keyboard_release),
regardless of which key was pressed -- it's how a "press any key to
continue" controller is authored (maze_4's and plateforme_3's
controller_start, among others). engine.js's handleKeyboardEvent, the one
helper shared by onKeyboardPress/onKeyboardHeld/onKeyboardRelease, never
checked for it at all, so an exported maze_4 got stuck on its own start
screen forever: nothing a player could press ever advanced past it, even
though the desktop build (and the room's own background/HUD) rendered
fine -- reported as "the export doesn't work" with a screenshot of exactly
that start screen.
"""
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8").replace("\r\n", "\n")


def test_handle_keyboard_event_checks_anykey_before_the_specific_key_logic():
    i = ENGINE.index("handleKeyboardEvent(key, eventData, game) {")
    body = ENGINE[i:ENGINE.index("triggerCreateEvent(game) {", i)]
    assert "eventData.anykey" in body and "eventData.ANYKEY" in body
    # Must come before the letter/number/special-key branches, which `return`
    # early -- an anykey check placed after those would never run for most keys.
    assert body.index("eventData.anykey") < body.index("Handle letter keys")


def test_two_bundled_samples_author_anykey_and_would_be_stuck_without_this():
    for name in ("maze_4", "plateforme_3"):
        proj = ROOT / "examples" / name
        found = any('"anykey"' in f.read_text(encoding="utf-8")
                    for f in (proj / "objects").glob("*.json"))
        assert found, name


# -- real browser (dev box only) ---------------------------------------------------------

@pytest.fixture(scope="module")
def browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            chromium = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        yield chromium
        chromium.close()


def test_pressing_any_key_advances_past_maze_4s_start_screen(browser):
    from export.HTML5.html5_exporter import HTML5Exporter
    src = ROOT / "examples" / "maze_4"
    out = Path(tempfile.mkdtemp(prefix="html5_anykey_")) / "out"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(src, out)
    page = browser.new_page(viewport={"width": 700, "height": 600})
    try:
        page.goto(next(out.glob("*.html")).as_uri())
        page.wait_for_function("window.game && window.game.currentRoom", timeout=20000)
        start_room = page.evaluate("window.game.currentRoom.name")
        assert start_room == "room_start"
        # keyboard.anykey is a HELD-key event: it fires on a step while a key
        # is down, on the desktop too. Hold it like a person does (~150 ms);
        # Playwright's press() releases at once, which can fall between two
        # steps (maze_4 runs 30 a second, like the desktop) and then nothing
        # is held at any step.
        page.keyboard.down("ArrowRight")
        page.wait_for_timeout(150)
        page.keyboard.up("ArrowRight")
        page.wait_for_function(
            "window.game.currentRoom && window.game.currentRoom.name !== 'room_start'",
            timeout=15000)
        assert page.evaluate("window.game.currentRoom.name") != "room_start"
    finally:
        page.close()
