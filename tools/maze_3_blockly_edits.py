#!/usr/bin/env python3
"""The modify tasks of the maze_3 Blockly course, done with blocks in the real page
(docs/MAZE_3_BLOCKLY_COURSE_PLAN.md, B2).

Each task loads one maze_3 object into the real Object Editor Blockly widget
(tools/maze_3_blockly_assets.Page), does what the handout tells the student
to do -- change a value in a block, delete a block, take blocks out of an If
block, delete an event block -- through Blockly's own API, and reads back the
events Blockly generates (what the IDE then saves). The test
tests/test_maze_3_blockly_edits.py puts those events into a copy of the
sample and runs it in the real engine against the same check as the first
course's reference project, so a task the handout gives in Blockly is proven
to do what the handout says.

An op is (verb, where, block_type, n, name, value):

* where = (event block type, a field value of it or None): the event block;
* block_type, n: the n-th block of that type inside it, in workspace order;
* verbs: "field" sets the block's field ``name``; "input" sets the value
  block plugged into input ``name`` (a number or text block); "delete"
  deletes the block, the blocks below move up; "detach" drags it out of its
  event onto the empty workspace (the blocks below move up); "unwrap" takes the blocks out
  of a C-shaped block (its DO input) and deletes it; "unwrap_keep" does the
  same but leaves the emptied block loose on the workspace; "delete_event" deletes
  the whole event block (block_type, n, name, value unused).

    python tools/maze_3_blockly_edits.py out.json [--plain]   # {task: events of its object}
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "examples" / "maze_3"

_spec = importlib.util.spec_from_file_location("maze_3_blockly_assets", ROOT / "tools" / "maze_3_blockly_assets.py")
assets = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(assets)

KEY_RIGHT = ("event_keyboard_held", "right")
DESTROY = ("event_destroy", None)
CREATE = ("event_create", None)
STEP = ("event_step", None)
DRAW = ("event_draw", None)
PUSHED = ("event_collision", "obj_person")


def _each_xy(value_x, value_y):
    """The eight places of obj_block's push event that hold 8*other.hspeed / 8*other.vspeed."""
    ops = [("field", PUSHED, "custom_check_empty", 0, "X", value_x),
           ("field", PUSHED, "custom_check_empty", 0, "Y", value_y)]
    for btype, n in (("move_jump_to", 0), ("custom_if_collision", 0), ("move_jump_to", 1)):
        ops += [("input", PUSHED, btype, n, "X", value_x), ("input", PUSHED, btype, n, "Y", value_y)]
    return ops


# (lesson, task, object, ops). A task named after one of the first course's
# reference-project variants is checked like it; the others ("Stuck?" cases
# of this course) have their own check in tests/test_maze_3_blockly_edits.py.
TASKS = [
    ("01_start_room", "loose_lives_5", "controller_start",
     [("input", CREATE, "lives_set", 0, "VALUE", "5"), ("detach", CREATE, "lives_set", 0, None, None)]),
    ("01_start_room", "lives_5", "controller_start", [("input", CREATE, "lives_set", 0, "VALUE", "5")]),
    ("02_level1_grid_walls", "speed_8", "obj_person", [("input", KEY_RIGHT, "move_direction", 0, "SPEED", "8")]),
    ("02_level1_grid_walls", "speed_5", "obj_person", [("input", KEY_RIGHT, "move_direction", 0, "SPEED", "5")]),
    ("03_level1_score_goal", "sweets_worth_10", "obj_diamond", [("input", DESTROY, "score_add", 0, "VALUE", "10")]),
    ("03_level1_score_goal", "n_without_question", "controller_main",
     [("unwrap_keep", ("event_keyboard_press", "n"), "room_if_next_exists", 0, None, None)]),
    ("03_level1_score_goal", "yellow_hud", "controller_main",
     [("field", DRAW, "custom_set_draw_color", 0, "COLOR", "#ffff00")]),
    ("04_level2_doors", "door_at_10", "obj_door",
     [("input", STEP, "custom_test_instance_count", 0, "NUMBER", "10"),
      ("field", STEP, "custom_test_instance_count", 0, "OPERATION", "less_equal")]),
    ("04_level2_doors", "door_without_block", "obj_door",
     [("delete", STEP, "custom_start_block", 0, None, None), ("delete", STEP, "custom_end_block", 0, None, None)]),
    ("05_level3_monsters", "fast_monster_lr", "monster_lr", [("input", CREATE, "move_direction", 0, "SPEED", "32/4")]),
    # obj_monster is created first (Object Editor, not blocks: see NEW_OBJECTS), then
    # obj_person's three monster collisions become one.
    ("05_level3_monsters", "monster_parent", "obj_person",
     [("field", ("event_collision", "monster_all"), "event_collision", 0, "OBJECT", "obj_monster"),
      ("delete_event", ("event_collision", "monster_ud"), None, None, None, None),
      ("delete_event", ("event_collision", "monster_lr"), None, None, None, None)]),
    ("06_level4_bombs", "radius_32", "obj_explosion",
     [("input", CREATE, "custom_destroy_at_position", 0, "RADIUS", "32")]),
    ("06_level4_bombs", "without_jumps", "obj_explosion",
     [("delete", CREATE, "move_jump_to", 0, None, None), ("delete", CREATE, "move_jump_to", 0, None, None),
      ("field", CREATE, "custom_destroy_at_position", 0, "X", "16"),
      ("field", CREATE, "custom_destroy_at_position", 0, "Y", "16")]),
    ("07_level5_blocks", "cat_without_block_event", "obj_person",
     [("delete_event", ("event_collision", "obj_block"), None, None, None, None)]),
    ("07_level5_blocks", "rocks_16", "obj_block", _each_xy("16*other.hspeed", "16*other.vspeed")),
    ("07_level5_blocks", "rocks_left_right", "obj_block",
     [op for op in _each_xy("8*other.hspeed", "0") if op[4] == "Y"]),
]

# Objects a task's student creates in the resource tree before editing blocks:
# they are in the project (so in the drop-downs) when the blocks are edited.
NEW_OBJECTS = {"obj_monster": {"name": "obj_monster", "asset_type": "object", "sprite": "", "visible": True,
                               "solid": False, "persistent": False, "depth": 0, "parent": "", "events": {}}}

EDIT_JS = r"""
(function(ops){
  var ws = Blockly.getMainWorkspace();
  function eventBlock(where){
    var found = ws.getTopBlocks(true).filter(function(b){
      if (b.type !== where[0]) return false;
      if (where[1] === null) return true;
      return b.inputList.some(function(i){ return i.fieldRow.some(function(f){
        return f.name && String(f.getValue()).toLowerCase() === String(where[1]).toLowerCase(); }); });
    });
    if (found.length !== 1) throw new Error('event ' + JSON.stringify(where) + ': ' + found.length + ' found');
    return found[0];
  }
  function block(top, type, n){
    var all = top.getDescendants(true).filter(function(b){ return b.type === type; });
    if (!all[n]) throw new Error(type + ' #' + n + ' not found');
    return all[n];
  }
  function setFirstField(b, value){
    var fields = [];
    b.inputList.forEach(function(i){ i.fieldRow.forEach(function(f){ if (f.name && f.EDITABLE) fields.push(f); }); });
    if (!fields.length) throw new Error('no field on ' + b.type);
    fields[0].setValue(value);
  }
  ops.forEach(function(op){
    var verb = op[0], top = eventBlock(op[1]);
    if (verb === 'delete_event') { top.dispose(false); return; }
    var b = block(top, op[2], op[3]);
    if (verb === 'field') {
      var f = b.getField(op[4]);
      if (!f) throw new Error('no field ' + op[4] + ' on ' + b.type);
      f.setValue(op[5]);
      if (String(f.getValue()) !== String(op[5])) throw new Error(op[4] + ' refused ' + op[5]);
    } else if (verb === 'input') {
      var target = b.getInputTargetBlock(op[4]);
      if (!target) throw new Error('nothing in input ' + op[4] + ' of ' + b.type);
      setFirstField(target, op[5]);
    } else if (verb === 'detach') {
      b.unplug(true); b.moveBy(400, 0);
    } else if (verb === 'delete') {
      b.unplug(true); b.dispose(false);
    } else if (verb === 'unwrap' || verb === 'unwrap_keep') {
      var inner = b.getInputTargetBlock('DO');
      var prev = b.previousConnection.targetConnection;
      if (inner) b.getInput('DO').connection.disconnect();
      b.unplug(true);
      if (inner) prev.connect(inner.previousConnection);
      if (verb === 'unwrap') b.dispose(false); else b.moveBy(400, 0);
    } else throw new Error('unknown verb ' + verb);
  });
  return window.blocklyApi.getCode();
})(%s)"""


def object_events(obj):
    return json.loads((SAMPLE / "objects" / f"{obj}.json").read_text(encoding="utf-8"))["events"]


def run_tasks(lang="en", plain=False):
    """{task: {"events": generated events of its object} or {"error": message}} (this process).
    plain: no edit at all -- the object exactly as Blockly writes it back."""
    page = assets.Page(lang)
    page.holder.current_project_data["assets"]["objects"].update(json.loads(json.dumps(NEW_OBJECTS)))
    out = {}
    for _lesson, task, obj, ops in TASKS:
        page.load(object_events(obj))
        result = page.js("(function(){ try { return %s; } catch (e) { return 'ERROR ' + e.message; } })()"
                         % (EDIT_JS % json.dumps([] if plain else ops)).strip())
        if not isinstance(result, str) or result.startswith("ERROR"):
            out[task] = {"error": str(result)}
        else:
            out[task] = {"events": json.loads(result)}
    return out


def generate(out_json, plain=False):
    """Run every task in a subprocess (fresh Qt, throwaway HOME); returns the results."""
    import subprocess
    subprocess.run([sys.executable, __file__, str(out_json)] + (["--plain"] if plain else []),
                   check=True, env=os.environ.copy())
    return json.loads(Path(out_json).read_text(encoding="utf-8"))


def generate_unedited(out_json):
    return generate(out_json, plain=True)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    assets._private_home()
    results = run_tasks(plain="--plain" in sys.argv[2:])
    Path(sys.argv[1]).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    sys.stdout.flush()
    os._exit(0)
