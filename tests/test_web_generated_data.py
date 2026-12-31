"""W2 of docs/WEB_IDE_LITE_PLAN.md: web/data/*.json is generated from the live code (tools/gen_web_data.py)
and must not go stale. The generator runs in a subprocess: it forces extensions off and loads the plugin
registry, which is process-wide state a test must not leave behind."""
import functools
import http.server
import json
import subprocess
import sys
import threading
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "web" / "data"
BLOCKLY = ROOT / "editors" / "object_editor" / "blockly"
# The parameter types the web editor's forms (unit W6) must implement: exactly the ones the web action set uses.
# (ActionParameter's docstring lists "position" but not "text"/"script"; the data is what counts.)
PARAM_TYPES = {"number", "string", "boolean", "float", "choice", "multi_choice", "object", "action_list", "color",
               "sprite", "sound", "room", "text", "code", "script"}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def run_generator(*args):
    return subprocess.run([sys.executable, str(ROOT / "tools" / "gen_web_data.py"), *args],
                          capture_output=True, text=True, timeout=300, cwd=ROOT)


def extension_names():
    out = {}
    for manifest in (ROOT / "extensions").glob("*/extension.json"):
        info = json.loads(manifest.read_text(encoding="utf-8"))
        for n in (info.get("provides_actions") or []) + (info.get("provides_events") or []):
            out[n] = manifest.parent.name
    return out


def test_committed_data_is_fresh():
    res = run_generator("--check")
    assert res.returncode == 0, "web/data is stale; run `python tools/gen_web_data.py`\n" + res.stdout + res.stderr[-800:]


def test_actions_are_complete_and_free_of_extensions():
    data = load("actions.json")
    actions = data["actions"]
    assert len(actions) > 100 and len({a["name"] for a in actions}) == len(actions)
    owned = extension_names()
    assert not [a["name"] for a in actions if a["name"] in owned], "extension actions must not be in the web set (plan D7)"
    for a in actions:
        assert {"name", "display_name", "description", "category", "icon", "parameters", "supports_applies_to"} <= set(a)
        assert a["category"] in data["categories"]
        for p in a["parameters"]:
            assert p["param_type"] in PARAM_TYPES, f"new parameter type for the web forms to support: {p['param_type']}"
            if p["param_type"] in ("choice", "multi_choice"):
                assert p["choices"] and len(p["choices"]) == len(p["choice_labels"])
    assert {p["param_type"] for a in actions for p in a["parameters"]} == PARAM_TYPES   # no stale entry either
    names = {a["name"] for a in actions}
    assert {"move_grid", "show_message", "play_sound", "set_score", "next_room"} <= names   # core + the audio plugin


def test_editions_carry_both_tiers_and_their_toolboxes():
    data = load("editions.json")
    assert set(data["editions"]) == {"junior", "beginner"} and data["default"] == "beginner"
    names = {a["name"] for a in load("actions.json")["actions"]}
    for key, ed in data["editions"].items():
        preset = data["blockly_presets"][ed["default_blockly_preset"]]
        assert preset["enabled_blocks"] == sorted(preset["enabled_blocks"]) and preset["enabled_categories"]
        assert any(b.startswith("event_") for b in preset["enabled_blocks"])
        assert ed["tutorial_folders"] and ed["sample_folders"]
    junior = data["blockly_presets"]["junior"]["enabled_blocks"]
    beginner = data["blockly_presets"]["beginner"]["enabled_blocks"]
    assert len(junior) < len(beginner)
    # junior's actions (blocks named after actions) are a subset of beginner's, and all of them exist
    jun_actions = {b for b in junior if b in names}
    assert jun_actions and jun_actions <= set(beginner)


def test_samples_list_what_the_web_can_open_and_why_not_the_rest():
    data = load("samples.json")["samples"]
    by_id = {s["id"]: s for s in data}
    supported = [s for s in data if s["supported"]]
    assert {"maze_1", "plateforme_1", "views_1", "sky_strike_1"} <= {s["id"] for s in supported}
    assert any("junior" in s["editions"] for s in supported)
    for s in data:
        assert (ROOT / "examples" / s["id"] / "project.json").exists()
        assert s["supported"] == (not s["unsupported_reasons"])
    # extension samples are refused with a reason, never silently dropped
    assert any("microbit" in r for r in by_id["microbit_1"]["unsupported_reasons"])
    # fonts and scripts have web editors now: samples using them open (scripts run in Python, so need Pyodide)
    assert by_id["maze_2"]["supported"]
    assert by_id["treasure"]["supported"] and by_id["treasure"]["needs_python"]
    assert by_id["match3_1"]["supported"] and by_id["match3_1"]["needs_python"]


def test_sample_zips_build_and_open(tmp_path):
    res = run_generator("--zips", str(tmp_path))
    assert res.returncode == 0, res.stderr[-800:]
    supported = [s["id"] for s in load("samples.json")["samples"] if s["supported"]]
    assert sorted(p.stem for p in tmp_path.glob("*.zip")) == sorted(supported)
    for sid in supported:
        with zipfile.ZipFile(tmp_path / f"{sid}.zip") as z:
            names = z.namelist()
            assert z.testzip() is None and "project.json" in names
            assert not [n for n in names if n.startswith("README")], "docs are not part of the project"
            assert names == sorted(names)
    # deterministic: a second build is byte-identical on this machine
    first = (tmp_path / "maze_1.zip").read_bytes()
    again = tmp_path / "again"
    assert run_generator("--zips", str(again)).returncode == 0
    assert (again / "maze_1.zip").read_bytes() == first


# ---------------------------------------------------------------- the Blockly page, fed from actions.json

def _browser_ok():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch().close()
        return True
    except Exception:
        return False


@pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")
def test_actions_json_makes_every_supported_sample_object_round_trip_in_blockly():
    """The point of D3: with only the generated file, the page the desktop uses represents every object of every
    supported sample exactly (the desktop's own safety check finds nothing lost)."""
    from playwright.sync_api import sync_playwright
    from editors.object_editor.blockly_roundtrip import diff_events, summarize_issues
    from editors.object_editor.flat_conditionals import fold_events

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(BLOCKLY)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    actions = load("actions.json")["actions"]
    checked, lost = 0, []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{srv.server_address[1]}/blockly_workspace.html?lang=en")
            page.wait_for_function("window.blocklyApi && typeof window.blocklyApi.loadEvents === 'function'", timeout=20000)
            assert page.evaluate("(d) => blocklyApi.registerCustomBlocks(d)", actions) > 0
            for s in load("samples.json")["samples"]:
                if not s["supported"]:
                    continue
                objects = sorted((ROOT / "examples" / s["id"] / "objects").glob("*.json"))
                page.evaluate("(o) => blocklyApi.setAssetLists({objects: o, sprites: [], sounds: [], rooms: []})",
                              [f.stem for f in objects])
                for f in objects:
                    events = json.loads(f.read_text(encoding="utf-8")).get("events") or {}
                    if not events:
                        continue
                    shown = fold_events(events)
                    page.evaluate("(e) => blocklyApi.loadEvents(e)", shown)
                    after = json.loads(page.evaluate("blocklyApi.getCode()"))
                    issues = diff_events(shown, after)
                    checked += 1
                    if issues:
                        lost.append((s["id"], f.stem, summarize_issues(issues, 2)))
            browser.close()
    finally:
        srv.shutdown()
    assert checked > 20
    assert not lost, lost
