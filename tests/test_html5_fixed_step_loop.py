"""The HTML5 game loop runs room_speed logic steps per real second (60 by
default, as on the desktop) at ANY refresh rate.

It used to take one step per requestAnimationFrame, so a 90/120 Hz phone or
monitor ran every exported game up to 2x too fast (TODO.md, found 2026-11-03).
Always runs: the loop's structure. On the dev box (Playwright + Chromium) a
real export is driven with a fake animation-frame clock at 30..144 Hz and the
logic steps are counted.
"""
import re
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


def _loop():
    start = ENGINE.index("    gameLoop(frameTime) {")
    return ENGINE[start:ENGINE.index("_renderFadeTransition() {", start)]


def test_loop_is_a_fixed_step_accumulator_not_one_step_per_frame():
    loop = _loop()
    # steps per second = the room speed, as on the desktop (2026-12-24: it
    # used to be a fixed 60, so alarms ran twice as fast in a 30-speed room)
    assert "const STEP_MS = 1000 / rate;" in loop
    assert "this.currentRoom.roomSpeed" in loop and "this._roomSpeedOverride" in loop
    assert "this._stepAcc" in loop and "this._logicStep()" in loop
    assert "requestAnimationFrame((t) => this.gameLoop(t))" in loop
    # the simulation lives in _logicStep, no longer straight in the frame callback
    assert "this.currentRoom.step(this)" not in loop
    body = ENGINE[ENGINE.index("    _logicStep() {"):ENGINE.index("    gameLoop(frameTime) {")]
    for call in ("this.processKeyboard()", "runExtensionFrameUpdates(this)", "this.currentRoom.step(this)"):
        assert call in body
    # drawing is still once per animation frame, after the steps
    assert loop.index("this._logicStep()") < loop.index("this.currentRoom.render(this.ctx)")


def test_a_stalled_tab_cannot_fast_forward_the_game():
    loop = _loop()
    assert "dtMs > 250" in loop and "MAX_STEPS_PER_FRAME" in loop


# -- real browser (dev box only) -------------------------------------------------

_INIT = """
window.__q = []; window.__t = 0;
window.requestAnimationFrame = cb => { window.__q.push(cb); return 1; };
performance.now = () => window.__t;
"""

_DRIVE = """([hz, seconds, jitter]) => {
    const dt = 1000 / hz; window.__steps = 0;
    for (let i = 0; i < Math.round(hz * seconds); i++) {
        window.__t += dt + (i % 2 ? jitter : -jitter);
        const q = window.__q; window.__q = [];
        q.forEach(cb => cb(window.__t));
    }
    return window.__steps;
}"""


@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    import junior_maze_lesson as jm
    from export.HTML5.html5_exporter import HTML5Exporter
    tmp = Path(tempfile.mkdtemp())
    proj, out = tmp / "p", tmp / "o"
    proj.mkdir()
    out.mkdir()
    jm.build_finished(proj)
    assert HTML5Exporter().export(proj, out)
    html = next(out.glob("*.html"))
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:               # no Chromium installed
            pytest.skip(f"no Chromium: {exc}")
        pg = browser.new_page()
        pg.add_init_script(_INIT)
        pg.goto(html.as_uri())
        pg.wait_for_timeout(1500)
        pg.evaluate("""() => { const o = Game.prototype._logicStep;
            Game.prototype._logicStep = function () { window.__steps++; return o.call(this); }; }""")
        yield pg
        browser.close()


@pytest.mark.parametrize("hz,jitter", [(60, 0), (60, 0.8), (50, 0), (75, 0), (90, 0), (120, 0), (144, 0), (30, 0)])
def test_sixty_logic_steps_a_second_at_any_refresh_rate(page, hz, jitter):
    steps = page.evaluate(_DRIVE, [hz, 2.0, jitter])
    assert abs(steps - 120) <= 2, f"{hz} Hz gave {steps} steps in 2 s (want 120)"


def test_a_long_stall_drops_the_backlog(page):
    steps = page.evaluate("""() => { window.__steps = 0; window.__t += 10000;
        const q = window.__q; window.__q = []; q.forEach(cb => cb(window.__t)); return window.__steps; }""")
    assert steps <= 1


@pytest.mark.parametrize("hz", [60, 120, 144])
def test_a_thirty_speed_room_takes_thirty_steps_a_second(page, hz):
    """The desktop clock ticks room_speed times a second, so an alarm of 30
    steps lasts one second there; it must here too, at any refresh rate."""
    page.evaluate("() => { window.game.currentRoom.roomSpeed = 30; }")
    try:
        steps = page.evaluate(_DRIVE, [hz, 2.0, 0])
    finally:
        page.evaluate("() => { window.game.currentRoom.roomSpeed = 60; }")
    assert abs(steps - 60) <= 2, f"{hz} Hz gave {steps} steps in 2 s (want 60)"


def test_set_room_speed_sets_the_rate_for_the_rest_of_the_game(page):
    """Desktop's set_room_speed changes GameRunner.fps, which every later
    room keeps; the override must win over a room's own speed."""
    page.evaluate("""() => { const g = window.game; g.currentRoom.instances[0].executeAction(
        {action: 'set_room_speed', parameters: {speed: 45}}, g); }""")
    try:
        assert page.evaluate("() => window.game._roomSpeedOverride") == 45
        page.evaluate("() => { window.game.currentRoom.roomSpeed = 60; }")
        steps = page.evaluate(_DRIVE, [60, 2.0, 0])
    finally:
        page.evaluate("() => { window.game._roomSpeedOverride = null; window.game.currentRoom.roomSpeed = 60; }")
    assert abs(steps - 90) <= 2, f"gave {steps} steps in 2 s (want 90)"
