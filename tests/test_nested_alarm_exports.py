"""An alarm event saved nested -- events.alarm.alarm_N, the form both block editors write -- fires in the
HTML5 and Kivy exports as it does on the desktop (runtime/game_runner.py reads the nested form first).

Found 2026-12-15 by following web lesson 2 (docs/WEB_LESSONS_PLAN.md): its star spawner, built with
blocks, never spawned a star in the web editor's Play or in an HTML5 export -- the engine looked only for a
flat events.alarm_N -- and the Kivy exporter dropped the event the same way.
"""
import ast
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "export" / "Kivy"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))

from kivy_exporter import KivyExporter  # noqa: E402

SPAWN = {"action": "create_instance", "parameters": {"object": "obj_star", "x": 100, "y": 0}}
STOP = {"action": "stop_movement", "parameters": {}}


def _kivy_object(tmp_path, events):
    project = {"name": "P", "assets": {"objects": {"obj_s": {"events": events}}, "sprites": {}}}
    exp = KivyExporter(project, project_path=tmp_path, output_path=tmp_path / "out")
    (exp.output_path / "game" / "objects").mkdir(parents=True, exist_ok=True)
    exp._generate_object("obj_s", {"events": events})
    src = (exp.output_path / "game" / "objects" / "obj_s.py").read_text()
    ast.parse(src)
    return src


def _method(src, name):
    m = re.search(rf"    def {name}\(self[^)]*\):\n(.*?)(?=\n    def |\Z)", src, re.S)
    assert m, f"no {name} in the generated object"
    return m.group(1)


def test_kivy_generates_a_nested_alarm():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        src = _kivy_object(Path(d), {"alarm": {"alarm_0": {"actions": [SPAWN]}, "alarm_3": {"actions": [STOP]}}})
    assert "obj_star" in _method(src, "on_alarm_0")
    assert _method(src, "on_alarm_3")


def test_kivy_prefers_the_nested_alarm_like_the_desktop(tmp_path):
    src = _kivy_object(tmp_path, {"alarm_0": {"actions": [STOP]}, "alarm": {"alarm_0": {"actions": [SPAWN]}}})
    assert src.count("def on_alarm_0(") == 1
    assert "obj_star" in _method(src, "on_alarm_0")


def test_kivy_still_generates_a_flat_alarm(tmp_path):
    assert "obj_star" in _method(_kivy_object(tmp_path, {"alarm_1": {"actions": [SPAWN]}}), "on_alarm_1")


def test_the_html5_engine_reads_the_nested_alarm_first():
    engine = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    body = re.search(r"\n    triggerEvent\(eventName\) \{\n(.*?)\n    \}\n", engine, re.S).group(1)
    assert "this.events.alarm[eventName]" in body
    assert "nested || this.events[eventName]" in body
    web = (ROOT / "web" / "data" / "runtime" / "engine.js").read_text(encoding="utf-8")
    assert "this.events.alarm[eventName]" in web                    # the web editor's Play uses the same engine


def _browser_ok():
    from test_web_app_browser import _browser_ok as ok
    return ok()


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_an_exported_nested_alarm_spawns_in_the_browser(tmp_path):
    from playwright.sync_api import sync_playwright
    from export.HTML5.html5_exporter import HTML5Exporter
    from tools.tutorial_reference_projects import build_t02
    project = build_t02(tmp_path / "game", phase=2).parent
    data = json.loads((project / "project.json").read_text(encoding="utf-8"))
    spawner = data["assets"]["objects"]["obj_spawner"]["events"]
    spawner["alarm"] = {"alarm_0": spawner.pop("alarm_0")}            # as the blocks save it
    (project / "project.json").write_text(json.dumps(data), encoding="utf-8")
    out = tmp_path / "html"
    out.mkdir()
    exporter = HTML5Exporter()
    assert exporter.export(project, out), exporter.last_error_message
    page_file = next(out.rglob("*.html"))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(page_file.as_uri())
        page.wait_for_function("window.game && window.game.currentRoom && window.game.currentRoom.instances"
                               ".some(i => i.name === 'obj_star')", timeout=10000)
        browser.close()
