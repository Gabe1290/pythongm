"""A room whose objects use Python waits for Python before it starts (HTML5 engine).

Since dde0e11c (2026-08-21) Pyodide loads in the background so that rooms without Python start at once -- but a
room's Create event then ran before Python was ready and its execute_code was skipped. The match-3 examples
build their whole board in Create, so they showed AttributeErrors ('ox', 'flash') in every HTML5 export and in
the web editor's Test Game (found by docs/WEB_OFFLINE_PLAN.md OF6's first online check). Now the engine holds
the logic of a room that holds a Python object until Python is ready (_waitingForPython), and keeps drawing.

The exported match3_1 page runs in headless Chromium with a FAKE, slow Pyodide served in place of the CDN file:
no network, and every Python call is recorded.
"""
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).parent))

from export.HTML5.html5_exporter import HTML5Exporter  # noqa: E402

FAKE_PYODIDE = """
window.__pyCalls = [];
window.loadPyodide = () => new Promise((ok) => setTimeout(() => ok({
    runPython() {},
    globals: { get(name) {
        if (name === 'run_code') return (id, code) => { window.__pyCalls.push(code); return '{}'; };
        return (id, code) => { window.__pyCalls.push(code); return '{"draws": []}'; };
    }, set() {} },
}), 1500));
"""


@pytest.fixture(scope="module")
def match3_page(tmp_path_factory):
    out = tmp_path_factory.mktemp("html5_python_wait")
    assert HTML5Exporter().export(REPO_ROOT / "examples" / "match3_1", out)
    return out / "Match3Game.html"


def test_the_create_event_waits_for_python(match3_page):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.skip("needs Playwright")
    from test_web_browsers import _launch
    with sync_playwright() as p:
        browser, why = _launch(p, "chromium")
        if browser is None:
            pytest.skip(f"chromium cannot start here: {why}")
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/pyodide.js", lambda route, request: route.fulfill(
            status=200, content_type="text/javascript", body=FAKE_PYODIDE))
        page.route("https://**", lambda route, request: route.abort())    # nothing else from outside
        page.goto(match3_page.as_uri())
        page.wait_for_function("window.game && game.python")

        # while Python loads: the room has not started, and a room without Python would not wait
        page.wait_for_timeout(500)
        assert page.evaluate("game.python.ready") is False
        assert page.evaluate("game._waitingForPython()") is True
        assert page.evaluate("game.currentRoom.instances.every((i) => i._pendingCreateEvent)") is True
        assert page.evaluate("""() => { const room = game.currentRoom, kept = room.instances;
            room.instances = [{ name: 'obj_without_python' }]; const waits = game._waitingForPython();
            room.instances = kept; return waits; }""") is False

        page.wait_for_function("game.python.ready", timeout=10000)
        page.wait_for_function("window.__pyCalls.some((c) => c.startsWith('self.cols = 6'))", timeout=10000)
        first_logic = page.evaluate("window.__pyCalls.find((c) => !c.startsWith('q = self._draw_queue'))")
        assert first_logic.startswith("self.cols = 6")          # the Create code ran, and ran first
        assert page.evaluate("game._waitingForPython()") is False
        assert errors == []
        browser.close()


def test_the_engine_names_the_wait():
    engine = (REPO_ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    assert "if (this._waitingForPython()) return;" in engine     # first line of _logicStep
    web = (REPO_ROOT / "web" / "data" / "runtime" / "engine.js").read_text(encoding="utf-8")
    assert "_waitingForPython()" in web                           # the web editor's Play has it too
