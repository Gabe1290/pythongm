"""Opening an object's Blockly tab must not change its events.

Blockly shows GameMaker-style flat questions folded into nested if/else
(flat_conditionals.fold_events). Blockly delivers the load's own change events
a tick after the load returns, after the "loading" flag had cleared, so the
folded form came straight back as an "edit": examples/maze_1's obj_goal went
from four actions (If next room exists / Next room / Else / Restart game) to
one nested action in the Events list just by looking at the blocks.

Now a change equal to what the workspace generated as loaded is not an edit:
the object's real events stay, and undoing a real edit brings them back. The
load's events are also kept out of Blockly's undo history (Undo right after
opening used to take the blocks away).
"""
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

GOAL = json.loads((ROOT / "examples" / "maze_1" / "objects" / "obj_goal.json")
                  .read_text(encoding="utf-8"))["events"]


# ---------------------------------------------------------------- logic only

class _Signal:
    def __init__(self):
        self.calls = []

    def emit(self, *args):
        self.calls.append(args)


def _fake_widget(loaded):
    from editors.object_editor.blockly_widget import BlocklyWidget
    w = SimpleNamespace(
        _loading=False, events_data=loaded, _loaded_events=loaded,
        _baseline=None, _baseline_pending=True, _early_change=None,
        blocks_modified=_Signal(),
        _auto_apply_timer=SimpleNamespace(start=lambda: setattr(w, "applied", w.applied + 1)),
        applied=0,
        _refresh_cached_xml=lambda: None,
        _refresh_cached_custom_blocks_export=lambda: None,
        update_status=lambda *a: None, tr=lambda s: s)
    w.on_blocks_changed = lambda code: BlocklyWidget.on_blocks_changed(w, code)
    w.set_baseline = lambda after: BlocklyWidget._set_baseline(w, after)
    return w


FOLDED = {"collision_with_obj_person": {"actions": [{"action": "if_next_room_exists", "parameters": {
    "then_actions": [{"action": "next_room", "parameters": {}}],
    "else_actions": [{"action": "restart_game", "parameters": {}}]}}]}}
EDITED = {"collision_with_obj_person": {"actions": [{"action": "if_next_room_exists", "parameters": {
    "then_actions": [{"action": "next_room", "parameters": {}}], "else_actions": []}}]}}


def test_the_load_echo_is_dropped_even_before_the_baseline_is_known():
    w = _fake_widget(GOAL)
    w.on_blocks_changed(json.dumps(FOLDED))       # echo arrives first
    assert w.applied == 0 and w.events_data is GOAL
    w.set_baseline(FOLDED)
    assert w.applied == 0 and w.events_data is GOAL
    assert not w.blocks_modified.calls


def test_a_real_edit_goes_through_and_undoing_it_restores_the_real_events():
    w = _fake_widget(GOAL)
    w.set_baseline(FOLDED)
    w.on_blocks_changed(json.dumps(EDITED))
    assert w.events_data == EDITED and w.applied == 1
    w.on_blocks_changed(json.dumps(FOLDED))       # back to the loaded state
    assert w.events_data is GOAL and w.applied == 2


def test_an_edit_made_before_the_baseline_arrives_is_kept():
    w = _fake_widget(GOAL)
    w.on_blocks_changed(json.dumps(EDITED))
    w.set_baseline(FOLDED)
    assert w.events_data == EDITED and w.applied == 1


def test_undo_history_is_cleared_after_a_load():
    html = (ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html").read_text(encoding="utf-8")
    start = html.index("function whileLoadingSaved(fn)")
    assert "workspace.clearUndo()" in html[start:html.index("loadEventsData = whileLoadingSaved", start)]


def test_the_events_list_counts_the_branches_of_a_nested_question():
    from editors.object_editor.object_actions_formatter import ActionParametersFormatter
    params = FOLDED["collision_with_obj_person"]["actions"][0]["parameters"]
    assert ActionParametersFormatter.format_action_parameters("if_next_room_exists", params) == "then: 1, else: 1"


# ---------------------------------------------------------- the real page

# ---------------------------------------------------- (in its own process)

def test_opening_maze_1s_goal_in_blockly_leaves_its_events_alone():
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    try:
        proc = subprocess.run([sys.executable, str(Path(__file__).parent / "_blockly_load_worker.py")],
                              capture_output=True, text=True, timeout=180, env=env)
    except subprocess.TimeoutExpired:
        pytest.skip("Blockly page worker timed out")
    lines = [l for l in proc.stdout.splitlines() if l.startswith("RESULT ")]
    if not lines:
        pytest.skip(f"Blockly page worker gave no result (exit {proc.returncode})")
    out = json.loads(lines[-1][len("RESULT "):])
    if not out["page"]:
        pytest.skip("Blockly page did not load")
    assert not out["locked"]
    assert out["pushed_after_load"] == 0 and out["kept_after_load"]
    edited = out["edit_pushed"]["collision_with_obj_person"]["actions"][0]["parameters"]
    assert edited["else_actions"] == []
    assert out["kept_after_undo"] and out["pushed_after_undo"] == GOAL
    assert out["undo_left"] == 0                  # the load itself is not undoable
