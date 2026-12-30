"""HTML5 export: the Execute Script action runs the project script (found 2026-12-29).

The engine had no ``execute_script`` case, so a script never ran in a browser (the web editor's Test Game
included): treasure's monsters never chose a new way at a crossing. Now the action runs the script's code
through the same Pyodide bridge as Execute Code, with argument0-argument4 / argument_count bound as globals
(runtime/action_misc.py), and the script can ask ``game.check_collision_at_position`` -- the one GameRunner
method a bundled script uses -- which Python passes to the JS room. A project that uses a script loads Python.

Always runs: the Python half (PY_BOOTSTRAP executed here, as tests/test_sound_queue_primitive.py does) and the
exporter's check. On the dev box (Playwright + Chromium): the JS half in a real export, Python replaced by a
recorder so no Pyodide is needed.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from export.HTML5.html5_exporter import HTML5Exporter, project_needs_python  # noqa: E402

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


@pytest.fixture
def py():
    m = re.search(r"const PY_BOOTSTRAP = `(.*?)`;", ENGINE, re.S)
    assert m
    ns = {}
    exec(compile(m.group(1), "PY_BOOTSTRAP", "exec"), ns)
    return ns


def _sync(**extra):
    base = {"x": 10, "y": 20, "mouse_x": 0, "mouse_y": 0, "keys": [], "score": 0, "lives": 3, "health": 100}
    base.update(extra)
    return json.dumps(base)


def test_a_script_sees_its_arguments_as_globals(py):
    code = "self.total = argument0 + argument1\nself.count = argument_count\nself.last_blank = argument4 is None"
    patch = json.loads(py["run_code"]("a1", code, _sync(args=[2, 3, None, None, None])))
    assert patch["vars"]["total"] == 5 and patch["vars"]["count"] == 2
    assert patch["vars"]["last_blank"] is True
    # globals, not locals: they never become the instance's own variables
    assert not any(k.startswith("argument") for k in patch["vars"])


def test_execute_code_still_has_no_arguments(py):
    patch = json.loads(py["run_code"]("a2", "self.seen = 'argument0' in globals()", _sync()))
    assert patch["vars"]["seen"] is False


def test_check_collision_at_position_asks_the_js_room(py):
    calls = []
    py["_js_collision_at"] = lambda *a: calls.append(a) or True
    code = ("self.hit = game.check_collision_at_position(instance, instance.x - 4, instance.y, 'solid')\n"
            "self.miss_kind = game.check_collision_at_position(instance, 1, 2)")
    patch = json.loads(py["run_code"]("a3", code, _sync()))
    assert patch["vars"]["hit"] is True
    assert calls == [("a3", 6, 20, "solid", None), ("a3", 1, 2, "any", None)]


def test_a_project_that_uses_a_script_needs_python():
    data = {"assets": {"objects": {"o": {"events": {"step": {"actions": [
        {"action": "execute_script", "parameters": {"script": "s"}}]}}}}}}
    assert project_needs_python(data) is True
    data = json.loads((ROOT / "examples" / "treasure" / "project.json").read_text(encoding="utf-8"))
    assert project_needs_python(data) is True


# -- real browser (dev box only) ---------------------------------------------------------

@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    src = ROOT / "examples" / "maze_1"          # no Python: the page never waits for Pyodide
    out = Path(tempfile.mkdtemp(prefix="html5_script_")) / "out"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(src, out)
    with sync_api.sync_playwright() as pw:
        try:
            chromium = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        pg = chromium.new_page(viewport={"width": 900, "height": 700})
        pg.goto(next(out.glob("*.html")).as_uri())
        pg.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom.instances.length > 10",
                             timeout=20000)
        yield pg
        chromium.close()


def test_the_action_hands_the_script_and_its_arguments_to_python(page):
    got = page.evaluate("""() => {
        const g = window.game, calls = [];
        g.gameData.assets.scripts = {scr_move: {code: 'self.moved = argument0'}};
        g.python = {ready: true, runCode: (inst, code, game, args) => calls.push({code, args}),
                    runDraw: () => []};
        const inst = g.currentRoom.instances.find(i => i.sprite);
        inst.speedy = 7;
        inst.executeAction({action: 'execute_script', parameters:
            {script: 'scr_move', arg0: '3', arg1: '"hi there"', arg2: 'speedy', arg3: 'free text', arg4: '2 + 5'}}, g);
        inst.executeAction({action: 'execute_script', parameters: {script: 'no_such_script'}}, g);
        inst.executeAction({action: 'execute_code', parameters: {code: 'pass'}}, g);
        return calls;
    }""")
    assert got[0] == {"code": "self.moved = argument0", "args": [3, "hi there", 7, "free text", 7]}
    assert len(got) == 2                      # a missing script runs nothing
    assert got[1]["code"] == "pass" and got[1].get("args") is None   # execute_code: no arguments


def test_collision_answers_match_the_engines_own_check(page):
    """pyCollisionAt 'any'/'solid' must give what the engine's checkCollisionAt gives (solid only), 'all' any
    overlap, and a name only that object; tried around every instance of maze_1."""
    got = page.evaluate("""() => {
        const g = window.game, room = g.currentRoom, bad = [];
        let n = 0, hits = 0;
        room.instances.forEach((inst, k) => { if (!inst._pyId) inst._pyId = 'p' + k; });
        for (const inst of room.instances.filter(i => i.sprite).slice(0, 25)) {
            for (const [dx, dy] of [[0, 0], [-4, 0], [4, 0], [0, -4], [0, 4], [16, 16]]) {
                const x = inst.x + dx, y = inst.y + dy, want = inst.checkCollisionAt(x, y, g);
                for (const kind of ['any', 'solid']) {
                    n++; if (want) hits++;
                    if (pyCollisionAt(g, inst._pyId, x, y, kind, null) !== want) bad.push([inst.name, dx, dy, kind]);
                }
                const anyOverlap = room.instances.some(o => o !== inst && inst.rectsCollide(inst.boxAt(x, y), o.getBoundingBox()) && inst.preciseHit(x, y, o));
                if (pyCollisionAt(g, inst._pyId, x, y, 'all', null) !== anyOverlap) bad.push([inst.name, dx, dy, 'all']);
                const names = new Set(room.instances.filter(o => o !== inst && inst.rectsCollide(inst.boxAt(x, y), o.getBoundingBox()) && inst.preciseHit(x, y, o)).map(o => o.name));
                for (const name of new Set(room.instances.map(o => o.name)))
                    if (pyCollisionAt(g, inst._pyId, x, y, name, null) !== names.has(name)) bad.push([inst.name, dx, dy, name]);
            }
        }
        return {bad, n, hits};
    }""")
    assert got["bad"] == []
    assert 0 < got["hits"] < got["n"]          # both answers occur, so the comparison means something
