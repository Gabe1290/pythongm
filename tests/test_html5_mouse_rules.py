"""HTML5 export: the mouse events follow the desktop's rules (runtime/input_handler.py).

A button event (Pressed / Released / held) runs only while the pointer is over the instance's
sprite; its Global version runs wherever the click lands; an instance with no sprite is never
under the pointer. Enter / Leave / Hover / No Button and held buttons are checked every step;
Wheel, Double Click and Drag fire too. Before this, every button event ran on every instance
wherever the click landed, and the rest never ran at all.

Always runs: the engine's key table is the desktop's. On the dev box (Playwright + Chromium) a
real export is driven with real mouse events.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


def _js_table(name):
    m = re.search(r"^const %s = (\{.*?^\});" % name, ENGINE, re.S | re.M)
    assert m, name
    return json.loads(m.group(1))


def test_the_key_table_is_the_desktops():
    from runtime.input_handler import MOUSE_EVENT_KEYS, _NESTED_MOUSE_NAMES
    assert _js_table("MOUSE_EVENT_KEYS") == {k: list(v) for k, v in MOUSE_EVENT_KEYS.items()}
    assert _js_table("NESTED_MOUSE_NAMES") == {k: list(v) for k, v in _NESTED_MOUSE_NAMES.items()}


def test_the_double_click_limits_are_the_desktops():
    from runtime.input_handler import DOUBLE_CLICK_PIXELS, DOUBLE_CLICK_SECONDS
    assert f"const DOUBLE_CLICK_SECONDS = {DOUBLE_CLICK_SECONDS};" in ENGINE
    assert f"const DOUBLE_CLICK_PIXELS = {DOUBLE_CLICK_PIXELS};" in ENGINE


def test_the_step_pass_runs_with_the_keyboard_and_dialogs_forget_the_buttons():
    assert "this.processKeyboardRelease();\n            this.processMouseStep();" in ENGINE
    # every native dialog (message, text box, question) forgets held keys and buttons afterwards
    for helper, call in (("modalAlert", "alert("), ("modalPrompt", "prompt("), ("modalConfirm", "confirm(")):
        body = re.search(rf"\n    {helper}\([^)]*\) \{{\n(.*?)\n    \}}\n", ENGINE, re.S)
        assert body, helper
        assert call in body.group(1), helper
        assert "this.releaseHeldKeys();\n        this.forgetMouseButtons();" in body.group(1), helper


# -- real browser (dev box only) ---------------------------------------------------------

@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    from export.HTML5.html5_exporter import HTML5Exporter
    out = Path(tempfile.mkdtemp(prefix="html5_mouse_rules_")) / "out"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out)
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        pg = browser.new_page(viewport={"width": 900, "height": 700})
        pg.on("dialog", lambda d: d.accept())
        pg.goto(next(out.glob("*.html")).as_uri())
        pg.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom"
                             ".instances.filter(i => i.name === 'obj_wall' && i.sprite).length > 2",
                             timeout=20000)
        pg.evaluate(_HELPERS)
        yield pg
        browser.close()


_HELPERS = """
(() => {
    const room = window.game.currentRoom;
    const walls = room.instances.filter(i => i.name === 'obj_wall' && i.sprite);
    const a = walls[0], b = walls[1];
    for (const i of [a, b]) i._origEvents = i.events;
    const box = a.getBoundingBox();
    const c = window.game.canvas, r = c.getBoundingClientRect();
    const client = (x, y) => [r.left + c.clientLeft + x * c.clientWidth / c.width,
                              r.top + c.clientTop + y * c.clientHeight / c.height];
    const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
    const offx = cx < room.width / 2 ? cx + 150 : cx - 150;
    window.__t = {a, b, on: client(cx, cy), off: client(offx, cy)};
    // events: {key: counterName}; each run adds 1 to the instance's counter.
    window.__arm = (inst, events) => {
        const ev = Object.assign({}, inst._origEvents);
        for (const [key, n] of Object.entries(events)) {
            ev[key] = {actions: [{action: 'set_variable',
                                  parameters: {variable: n, value: '1', relative: true}}]};
            delete inst[n];
        }
        inst.events = ev;
        inst._mouseWasOver = false;
    };
    window.__n = (inst, names) => names.map(n => inst[n] || 0);
    return 0;
})()
"""


def _reset(page):
    page.mouse.move(*page.evaluate("window.__t.off"))
    page.evaluate("""(() => { const t = window.__t;
        for (const i of [t.a, t.b]) { i.events = i._origEvents; i.sprite = i.sprite || t.aSprite; }
        window.game.forgetMouseButtons(); return 0; })()""")
    page.wait_for_timeout(60)


def _wait(page, ms=150):
    page.wait_for_timeout(ms)


def test_press_runs_only_over_the_instance_and_global_anywhere(page):
    _reset(page)
    page.evaluate("__arm(__t.a, {mouse_left_press: 'p', mouse_left_global_press: 'g'})")
    page.mouse.click(*page.evaluate("__t.off"))
    assert page.evaluate("__n(__t.a, ['p', 'g'])") == [0, 1]
    page.mouse.click(*page.evaluate("__t.on"))
    assert page.evaluate("__n(__t.a, ['p', 'g'])") == [1, 2]


def test_an_instance_without_a_sprite_is_never_under_the_pointer(page):
    _reset(page)
    page.evaluate("""(() => { const t = window.__t; t.aSprite = t.b.sprite;
        t.b.sprite = null; t.b._x0 = [t.b.x, t.b.y]; t.b.x = t.a.x; t.b.y = t.a.y;
        __arm(t.b, {mouse_left_press: 'p', mouse_left_global_press: 'g'}); return 0; })()""")
    try:
        page.mouse.click(*page.evaluate("__t.on"))
        assert page.evaluate("__n(__t.b, ['p', 'g'])") == [0, 1]
    finally:
        page.evaluate("(() => { const t = window.__t; t.b.sprite = t.aSprite;"
                      " [t.b.x, t.b.y] = t.b._x0; return 0; })()")


def test_release_and_the_button_must_match(page):
    _reset(page)
    page.evaluate("__arm(__t.a, {mouse_right_release: 'r', mouse_middle_global_release: 'm'})")
    page.mouse.click(*page.evaluate("__t.on"), button="right")
    page.mouse.click(*page.evaluate("__t.off"), button="right")
    page.mouse.click(*page.evaluate("__t.on"))
    page.mouse.click(*page.evaluate("__t.off"), button="middle")
    assert page.evaluate("__n(__t.a, ['r', 'm'])") == [1, 1]


def test_enter_and_leave_once_each_hover_every_step(page):
    _reset(page)
    page.evaluate("__arm(__t.a, {mouse_enter: 'e', mouse_leave: 'l', mouse_hover: 'h', mouse_no_button: 'nb'})")
    page.mouse.move(*page.evaluate("__t.on"))
    _wait(page)
    e, l, h, nb = page.evaluate("__n(__t.a, ['e', 'l', 'h', 'nb'])")
    assert (e, l) == (1, 0) and h > 2 and nb > 2
    page.mouse.move(*page.evaluate("__t.off"))
    _wait(page)
    e2, l2, h2, _ = page.evaluate("__n(__t.a, ['e', 'l', 'h', 'nb'])")
    assert (e2, l2) == (1, 1) and h2 - h <= 2           # at most a step or two before the move landed


def test_a_held_button_runs_every_step_and_a_dialog_forgets_it(page):
    _reset(page)
    page.evaluate("__arm(__t.a, {mouse_left_button: 'held', mouse_left_global_button: 'gheld'})")
    page.mouse.move(*page.evaluate("__t.on"))
    page.mouse.down()
    _wait(page)
    held, gheld = page.evaluate("__n(__t.a, ['held', 'gheld'])")
    assert held > 3 and gheld > 3
    page.evaluate("window.game.modalAlert('x')")      # its loop swallows the release
    a = page.evaluate("__n(__t.a, ['held'])")[0]
    _wait(page)
    assert page.evaluate("__n(__t.a, ['held'])")[0] == a
    page.mouse.up()


def test_wheel_and_move_run_anywhere(page):
    _reset(page)
    page.evaluate("__arm(__t.a, {mouse_wheel_up: 'u', mouse_wheel_down: 'd', mouse_move: 'mv'})")
    page.mouse.move(*page.evaluate("__t.off"))
    page.mouse.wheel(0, -100)
    page.mouse.wheel(0, 100)
    page.mouse.wheel(0, 100)
    _wait(page, 60)
    page.mouse.move(*[v + 5 for v in page.evaluate("__t.off")])
    u, d, mv = page.evaluate("__n(__t.a, ['u', 'd', 'mv'])")
    assert (u, d) == (1, 2) and mv >= 1


def test_double_click_over_the_instance_and_a_third_click_starts_a_new_pair(page):
    _reset(page)
    page.evaluate("__arm(__t.a, {mouse_left_double_click: 'dc'})")
    on = page.evaluate("__t.on")
    page.mouse.click(*on)
    page.mouse.click(*on)
    page.mouse.click(*on)
    assert page.evaluate("__n(__t.a, ['dc'])") == [1]
    page.mouse.click(*on)
    assert page.evaluate("__n(__t.a, ['dc'])") == [2]
    off = page.evaluate("__t.off")
    page.mouse.click(*off)
    page.mouse.click(*off)
    assert page.evaluate("__n(__t.a, ['dc'])") == [2]


def test_drag_starts_over_the_instance_and_follows_the_pointer_off_it(page):
    _reset(page)
    page.evaluate("__arm(__t.a, {mouse_drag_start: 's', mouse_drag: 'dr', mouse_drag_end: 'end'})")
    page.mouse.click(*page.evaluate("__t.on"))          # a click without moving is no drag
    assert page.evaluate("__n(__t.a, ['s', 'dr', 'end'])") == [0, 0, 0]
    page.mouse.move(*page.evaluate("__t.on"))
    page.mouse.down()
    page.mouse.move(*page.evaluate("__t.off"), steps=4)
    page.mouse.up()
    s, dr, end = page.evaluate("__n(__t.a, ['s', 'dr', 'end'])")
    assert (s, end) == (1, 1) and dr >= 4
    page.mouse.down()                                    # starting off the instance: no drag
    page.mouse.move(*page.evaluate("__t.on"), steps=3)
    page.mouse.up()
    assert page.evaluate("__n(__t.a, ['s', 'end'])") == [1, 1]
