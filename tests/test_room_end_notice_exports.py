"""The Next/Previous Room notice in the HTML5 and Kivy exports, as on desktop
(tests/test_room_end_notice.py): the action still does nothing, and the game
says so for a few seconds in the export language, naming the room, the object
that asked and the test that avoids it.

Kivy also had a real bug here: the exported game opened a modal English popup
and left ``_room_transition_pending`` set for good, so every later room change
-- and every If Next/Previous Room Exists test, e.g. maze_3's goal -- was
silently skipped for the rest of the game.

Browser and real-Kivy checks run on a dev box and skip elsewhere; the
structural checks always run.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from runtime.room_notice import room_end_notices_for_export  # noqa: E402

ENGINE = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
FR_NEXT = "Salle suivante : « room5 » est la dernière salle, donc rien ne se passe (controller_main)"
FR_HINT = "Vérifie d'abord avec « Si salle suivante existe »."


def test_the_exports_get_the_same_text_as_the_desktop():
    from runtime.room_notice import room_end_notice_lines
    baked = room_end_notices_for_export("fr")
    for direction in ("next", "previous"):
        lines = list(baked[direction])
        lines[0] = lines[0].replace("%ROOM%", "room5") + " (controller_main)"
        assert lines == room_end_notice_lines(direction, "room5", "controller_main", "fr")
    assert room_end_notice_lines("next", "room5", "controller_main", "fr") == [FR_NEXT, FR_HINT]


def test_html5_engine_shows_the_notice_instead_of_only_logging():
    assert "console.log('Already at last room')" not in ENGINE
    assert "console.log('Already at first room')" not in ENGINE
    assert "game.showRoomEndNotice('next', this.name)" in ENGINE
    assert "game.showRoomEndNotice('previous', this.name)" in ENGINE
    assert "this._renderRuntimeNotice();" in ENGINE


def _html5_page(language):
    sync_api = pytest.importorskip("playwright.sync_api")
    from export.HTML5.html5_exporter import HTML5Exporter
    out = Path(tempfile.mkdtemp(prefix="html5_notice_")) / "o"
    out.mkdir(parents=True)
    assert HTML5Exporter().export(ROOT / "examples" / "maze_3", out, {"language": language})
    return sync_api, next(out.glob("*.html"))


def test_html5_notice_in_the_browser():
    sync_api, page_file = _html5_page("fr")
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        pg = browser.new_page()
        pg.goto(page_file.as_uri())
        pg.wait_for_function("window.game && window.game.currentRoom", timeout=20000)
        got = pg.evaluate("""() => { const g = window.game; g._changeRoomImmediate('room5');
            const me = g.currentRoom.instances.find(i => i.name === 'controller_main');
            me.executeAction({action: 'next_room', parameters: {}}, g);
            me.executeAction({action: 'next_room', parameters: {}}, g);   // again: one notice
            return [g.currentRoom.name, g._runtimeNotice.lines]; }""")
        assert got == ["room5", [FR_NEXT, FR_HINT]]
        # Drawn over the bottom of the canvas, then gone after ~3 s.
        pg.wait_for_timeout(200)
        bottom = pg.evaluate("""() => { const c = window.game.canvas, x = c.getContext('2d');
            return Array.from(x.getImageData(2, c.height - 3, 1, 1).data); }""")
        assert bottom[0] < 60 and bottom[1] < 60 and bottom[2] < 60, bottom
        pg.wait_for_timeout(3300)
        assert pg.evaluate("() => window.game._runtimeNotice") is None
        browser.close()


def test_kivy_template_and_codegen():
    from export.Kivy import kivy_exporter, code_generator
    src = Path(kivy_exporter.__file__).read_text(encoding="utf-8")
    assert 'show_message("Already at last room")' not in src
    assert 'show_message("Already at first room")' not in src
    assert "_room_transition_pending = False   # no switch is coming" in src
    gen = Path(code_generator.__file__).read_text(encoding="utf-8")
    assert "goto_next_room(self.object_name)" in gen and "goto_previous_room(self.object_name)" in gen


@pytest.fixture(scope="module")
def kivy_game():
    pytest.importorskip("kivy")
    from export.Kivy.kivy_exporter import KivyExporter
    from test_kivy_parity_batch import _load_project
    out = Path(tempfile.mkdtemp(prefix="kivy_notice_")) / "export"
    assert KivyExporter(_load_project("maze_3"), ROOT / "examples" / "maze_3", out, language="fr").export()
    return out / "game"


def test_kivy_export_compiles_and_bakes_the_french_text(kivy_game):
    main = (kivy_game / "main.py").read_text(encoding="utf-8")
    compile(main, "main.py", "exec")
    assert "Salle suivante : « %ROOM% » est la dernière salle" in main
    assert "RUNTIME_NOTICE_SECONDS = 3.0" in main


def test_kivy_notice_under_real_kivy(kivy_game):
    res = Path(tempfile.mkdtemp(prefix="kivy_notice_res_")) / "result.json"
    try:
        proc = subprocess.run([sys.executable, str(ROOT / "tests" / "_real_kivy_room_notice.py"),
                               str(kivy_game), str(res)], capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        pytest.skip("real Kivy worker timed out")
    if not res.exists():
        pytest.skip(f"real Kivy cannot run here (exit {proc.returncode}): {proc.stderr[-300:]}")
    data = json.loads(res.read_text(encoding="utf-8"))
    if data["error"] and ("Window" in data["error"] or "GL" in data["error"]):
        pytest.skip(f"no Kivy window here: {data['error'][-200:]}")
    assert data["error"] is None, data["error"]
    assert data["room_before"] == data["room_after"] == "room5"
    assert data["pending"] is False            # later room changes are not blocked
    assert data["popup_open"] is False         # no modal popup, the game keeps running
    assert "« room5 »" in data["notice_text"] and "(controller_main)" in data["notice_text"]
    assert "Si salle suivante existe" in data["notice_text"]
    assert data["notice_height"] > 20 and data["notice_on_top"]
    assert data["previous_went_to"] == [4]      # P still works afterwards
    assert data["text_after_hide"] == ""
