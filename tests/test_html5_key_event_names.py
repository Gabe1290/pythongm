"""HTML5 engine: every key the keyboard event blocks offer fires its event (web audit F6).

The blocks save names like `lshift`, `rctrl`, `f1`, `pageup`, `numpad_5` (editors/object_editor/blockly
ALL_KEYS, the desktop's runtime/_keymap.py). The engine only matched arrows, letters, digits, space, enter,
escape, tab, backspace and delete, so an event on any other key never fired in Play. A browser reports one
`key` for both Shift keys and for a digit on the numpad; the side and the numpad come from the physical `code`.
Always runs: the structure. On the dev box (Playwright + Chromium) real key presses are sent.
"""
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8").replace("\r\n", "\n")


def test_engine_knows_the_numpad_and_sided_names():
    assert "const CODE_EVENT_KEYS = {" in ENGINE
    for name in ("numpad_plus", "numpad_enter", "lshift", "rshift", "lctrl", "ralt"):
        assert f"'{name}'" in ENGINE
    assert "this.keyCode[e.key] = e.code;" in ENGINE


def test_every_block_key_is_covered():
    """Each name in ALL_KEYS is reachable: plain, mapped or via the helper's tables."""
    import re
    blocks = (ROOT / "editors" / "object_editor" / "blockly" / "blockly_blocks.js").read_text(encoding="utf-8")
    keys_src = blocks[blocks.index("var ALL_KEYS"):blocks.index("];", blocks.index("var ALL_KEYS"))]
    names = re.findall(r'\["[^"]+",\s*"([^"]+)"\]', keys_src)
    assert len(names) > 80
    uncovered = []
    for n in names:
        plain = len(n) == 1 or n in ("right", "left", "up", "down", "space", "enter", "escape", "tab", "backspace",
                                     "delete")
        lower_key = n in ("home", "end", "pageup", "pagedown", "insert") or re.fullmatch(r"f\d{1,2}", n)
        table = f"'{n}'" in ENGINE
        if not (plain or lower_key or table):
            uncovered.append(n)
    assert uncovered == []


# -- real browser (dev box only) ---------------------------------------------------------

@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    from export.HTML5.html5_exporter import HTML5Exporter
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        out = Path(tempfile.mkdtemp(prefix="html5_keys_")) / "out"
        out.mkdir(parents=True)
        assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out)
        pg = browser.new_page(viewport={"width": 900, "height": 700})
        pg.goto(next(out.glob("*.html")).as_uri())
        pg.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom.instances.length > 10",
                             timeout=20000)
        pg.evaluate("""(() => {
            const inst = window.game.currentRoom.instances.find(i => i.sprite);
            const NAMES = ['lshift', 'rshift', 'shift', 'lctrl', 'rctrl', 'lalt', 'ralt', 'f1', 'f12', 'home', 'end',
                           'pageup', 'pagedown', 'insert', 'numpad_5', 'numpad_plus', 'numpad_enter', '5', 'a'];
            const mk = (event) => Object.fromEntries(NAMES.map(n => [n, {actions: [
                {action: 'set_variable', parameters: {variable: event + '_' + n, value: 1}}]}]));
            inst.events = {keyboard_press: mk('press'), keyboard_release: mk('release')};
            window.__inst = inst;
            return 0;
        })()""")
        yield pg
        browser.close()


def _fired(page, key):
    """The events a real press + release of this Playwright key fires: {'press_x', 'release_x'}."""
    page.evaluate("(() => { for (const k of Object.keys(window.__inst)) if (/^(press|release)_/.test(k)) delete window.__inst[k]; return 0; })()")
    page.keyboard.down(key)
    page.wait_for_timeout(150)
    page.keyboard.up(key)
    page.wait_for_timeout(150)
    return sorted(page.evaluate("Object.keys(window.__inst).filter(k => /^(press|release)_/.test(k))"))


@pytest.mark.parametrize("key, name", [
    ("ShiftLeft", "lshift"), ("ShiftRight", "rshift"), ("ControlLeft", "lctrl"), ("ControlRight", "rctrl"),
    ("AltLeft", "lalt"), ("AltRight", "ralt"), ("F1", "f1"), ("F12", "f12"), ("Home", "home"), ("End", "end"),
    ("PageUp", "pageup"), ("PageDown", "pagedown"), ("Insert", "insert"),
    ("Numpad5", "numpad_5"), ("NumpadAdd", "numpad_plus"), ("NumpadEnter", "numpad_enter"),
])
def test_the_key_fires_exactly_its_event(page, key, name):
    assert _fired(page, key) == sorted([f"press_{name}", f"release_{name}"])


def test_digit_row_is_not_the_numpad_and_the_other_way_round(page):
    assert _fired(page, "Digit5") == ["press_5", "release_5"]
    assert _fired(page, "Numpad5") == ["press_numpad_5", "release_numpad_5"]


def test_a_letter_still_works(page):
    assert _fired(page, "a") == ["press_a", "release_a"]
