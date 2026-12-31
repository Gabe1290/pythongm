"""Audit area 5: a game that moves with W A S D only is playable on a phone. The d-pad presses the arrow keys, which
fire no W/A/S/D event, so the d-pad now also presses the letter -- unless the project binds the arrow too."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _export(tmp, bind):
    from export.HTML5.html5_exporter import HTML5Exporter
    proj = tmp / "p"
    shutil.copytree(ROOT / "examples" / "maze_1", proj)
    data = json.loads((proj / "project.json").read_text(encoding="utf-8"))
    for name in data["assets"]["objects"]:
        f = proj / "objects" / f"{name}.json"
        if f.exists():
            o = json.loads(f.read_text(encoding="utf-8"))
            for ev in ("keyboard", "keyboard_press", "keyboard_release"):
                o.get("events", {}).pop(ev, None)
            if name == "obj_person":
                o.setdefault("events", {})["keyboard_press"] = {
                    k: {"actions": [{"action": "set_variable", "parameters": {"variable": "hit_" + k, "value": 1}}]}
                    for k in bind}
            f.write_text(json.dumps(o), encoding="utf-8")
    out = tmp / "out"
    out.mkdir()
    assert HTML5Exporter().export(proj, out)
    return next(out.glob("*.html"))


def _taps(page, button):
    sel = f'[data-key="{button}"]'
    page.dispatch_event(sel, "touchstart")
    page.wait_for_timeout(120)
    page.dispatch_event(sel, "touchend")
    page.wait_for_timeout(120)


def _hits(page):
    return page.evaluate("""() => { const r = new Set(); for (const i of window.game.currentRoom.instances)
        for (const k in i) if (k.startsWith('hit_')) r.add(k); return [...r].sort(); }""")


@pytest.fixture(scope="module")
def browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            b = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        yield b
        b.close()


def _open(browser, html):
    page = browser.new_context(has_touch=True, viewport={"width": 390, "height": 800}).new_page()
    page.goto(html.as_uri())
    page.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom.instances.length > 3")
    return page


def test_wasd_only_game_moves_from_the_dpad(browser):
    page = _open(browser, _export(Path(tempfile.mkdtemp()), ["a", "w", "s", "d"]))
    for button in ("left", "up", "down", "right"):
        _taps(page, button)
    assert _hits(page) == ["hit_a", "hit_d", "hit_s", "hit_w"]


def test_a_game_binding_arrows_and_wasd_is_not_pressed_twice(browser):
    page = _open(browser, _export(Path(tempfile.mkdtemp()), ["a", "left"]))
    _taps(page, "left")
    assert _hits(page) == ["hit_left"]
