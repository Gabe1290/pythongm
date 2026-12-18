"""HTML5 export: Set Lives / Set Health with no value use the action's own
default (3 lives, 100 health), as the desktop runtime and the Kivy export do
(events/action_types.py). The engine used to read a missing value as 0, so a
GameMaker-imported "Set Health" (stored without a value, like examples/maze_1's
goal had) emptied the health bar -- and fired No More Health -- in a browser
only.

The browser half runs the real exported engine in Chromium against the desktop
handlers (dev box; skipped without Playwright). The structural half always
runs.
"""
import re
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")

CASES = [
    ("set_lives", {}),
    ("set_lives", {"relative": True}),
    ("set_lives", {"value": 5}),
    ("set_lives", {"value": "-1", "relative": True}),
    ("set_health", {}),
    ("set_health", {"relative": False}),
    ("set_health", {"relative": True}),
    ("set_health", {"value": 40}),
    ("set_health", {"value": "-25", "relative": True}),
    ("set_score", {}),
    ("set_score", {"value": 7, "relative": True}),
]
START = {"score": 10, "lives": 2, "health": 50}


def _desktop(action, params):
    from runtime.action_executor import ActionExecutor
    runner = SimpleNamespace(
        score=START["score"], lives=START["lives"], health=START["health"],
        show_score_in_caption=False, show_lives_in_caption=False,
        show_health_in_caption=False,
        trigger_no_more_lives_event=lambda *a: None,
        trigger_no_more_health_event=lambda *a: None,
        update_caption=lambda *a, **k: None)
    inst = SimpleNamespace(object_name="obj_probe")
    ex = ActionExecutor(game_runner=runner)
    ex.action_handlers[action](inst, dict(params))
    return {"score": runner.score, "lives": runner.lives, "health": runner.health}


def test_the_desktop_defaults_are_the_ones_the_definitions_declare():
    from events.action_types import ACTION_TYPES
    defaults = {n: ACTION_TYPES[n].parameters[0].default_value
                for n in ("set_score", "set_lives", "set_health")}
    assert defaults == {"set_score": 0, "set_lives": 3, "set_health": 100}
    assert _desktop("set_lives", {})["lives"] == 3
    assert _desktop("set_health", {})["health"] == 100


def _case_body(name):
    start = ENGINE.index(f"case '{name}':")
    return ENGINE[start:ENGINE.index("break;", start)]


@pytest.mark.parametrize("name, default", [("set_lives", 3), ("set_health", 100)])
def test_engine_falls_back_to_the_action_default(name, default):
    body = _case_body(name)
    var = name.split("_")[1] + "Value"
    assert re.search(r"const %s = \(params\.value === undefined[^?]*\? %d :" % (var, default), body), body
    # Both branches use it; nothing reads a missing value as 0 any more.
    assert body.count(var) == 3
    assert "parseFloat(params.value) || 0;" not in body


@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    from export.HTML5.html5_exporter import HTML5Exporter
    out = Path(tempfile.mkdtemp(prefix="html5_slh_")) / "o"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(ROOT / "examples" / "maze_1", out)
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        pg = browser.new_page()
        pg.goto(next(out.glob("*.html")).as_uri())
        pg.wait_for_function("window.game && window.game.currentRoom", timeout=20000)
        yield pg
        browser.close()


@pytest.mark.parametrize("action, params", CASES, ids=lambda v: str(v))
def test_browser_matches_the_desktop(action, params, page):
    got = page.evaluate("""([action, params, start]) => {
        const game = window.game;
        game.paused = true;
        game.score = start.score; game.lives = start.lives; game.health = start.health;
        const me = game.currentRoom.instances[0];
        me.executeAction({action: action, parameters: params}, game);
        return {score: game.score, lives: game.lives, health: game.health};
    }""", [action, params, START])
    assert got == pytest.approx(_desktop(action, params))
