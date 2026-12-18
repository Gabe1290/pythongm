"""Regression tests for docs/BLOCKLY_BLOCK_AUDIT_2026-10-08.md that drive the
REAL editors/object_editor/blockly/blockly_workspace.html headlessly, rather
than reimplementing its save/load logic in Python.

**All such tests live in this ONE file, sharing ONE QWebEngineView fixture.**
Creating more than one QWebEngineView per pytest process has been observed to
segfault here -- confirmed the hard way: splitting B1's and B2's real-page
tests into two separate module-scoped-fixture files worked fine individually,
then segfaulted every time pytest selected both in one run (`-k blockly`
alone was enough, no other files needed). If a future finding (B3, B4, ...)
needs its own real-page round trip, add its CASES entries and test class
HERE -- don't start a new file with its own fixture.

## B1 -- Typing 0 gives the default instead

Two independent halves of the same `value || default` anti-pattern:
- blockly_generators.js's getInputValue (SAVE: blocks -> events) -- typing 0
  into a number block saved the block's DEFAULT: "set gravity 0" saved 0.5
  (gravity turned ON when the student meant to turn it off).
- blockly_workspace.html's setBlockParameters, via connectNumberBlock /
  connectTextBlock (LOAD: events -> blocks) -- a project.json storing gravity
  as the JSON NUMBER 0 (not the string "0") loaded the STRENGTH field as 0.5
  before getInputValue's own fix ever got a chance to see a real 0 (the 98
  bundled samples all store parameters as strings, where "0" is truthy, so
  this half never showed up in the audit tool's own sample-based round trip).

(The audit's other named B1 example, "set sprite subimage 0 / speed 0",
turned out to have a second, separate bug layered on top -- the loader never
connects a number block to SUBIMAGE/SPEED for set_sprite at all, so it's
wrong for every value, not just 0; logged as B10 in the audit doc.)

## B2 -- Conditions lose their condition and nested actions

if_condition and test_variable had no entry in the loader's
actionToBlockType, so an authored object loaded them as the generic
custom_if_condition / custom_test_variable block -- which has no DO/ELSE
statement input at all (registerCustomBlocks only knows number/choice/
boolean/string fields). The condition AND every nested then/else action
vanished the moment the object synced into Blockly: round-tripping either
action through the real page produced zero actions, not even a lossy
placeholder. if_next_room_exists / if_previous_room_exists were already
loadable but had no ELSE statement input, so an authored else_actions
(which the runtime genuinely executes -- runtime/action_room.py's
_dispatch_room_test) was silently dropped.

## B2 follow-up -- if_condition's other 7 condition_types

if_condition's hand-written block originally had fields for
condition_type='instance_count' only -- loading any other condition_type
(variable_compare, position_check, collision_check, key_pressed,
mouse_check, random_chance, expression) preserved the nested then/else
actions (B2's fix above) but the condition itself silently reverted to
instance_count, since there was nowhere to put it.

Rebuilt the block with one field-group per condition_type (a
CONDITION_TYPE dropdown whose validator shows/hides the matching group via
setVisible -- the same pattern 'set_sprite' already used elsewhere in this
file), matching events/conditional_editor.py's ConditionalActionEditor
(the traditional action-list editor's equivalent, already supporting all
8 types) and runtime/action_executor.py's _evaluate_if_condition field-
by-field, including the key_pressed condition's canonical key-name set
(deliberately NOT the file's keyboard-EVENT-block ALL_KEYS list, which
uses lshift/rshift/lctrl -- this condition uses the smaller generic
shift/control/alt set both the runtime and the Python editor use).

test_expression and if_collision_at still have no hand-written block at
all and are untouched by this fix (see the audit doc) -- that's a new
block, not a wiring fix, same as B2's own note on those two.

Audit tool's 98-sample baseline: 255 -> 176 (B2 was the last of B1-B5's
if_condition-adjacent fixes; this follow-up's drop is isolated to
if_condition entries, confirmed by their complete absence from the
`--details` output after this fix, where they were present before).
Verified against the real page via
`tests/test_blockly_block_audit_roundtrip.py`'s
`TestB2ConditionTypesBeyondInstanceCount` class (same shared fixture),
using `editors/object_editor/blockly_roundtrip.py`'s own `diff_events`
comparator rather than a hand-rolled equality check, so representational
differences ("10" vs 10) don't false-positive.

## B3 (partial) -- Events with no Blockly block are deleted

Two independent gaps, both in blockly_workspace.html's createEventBlock
(LOAD: events -> blocks):

- Nine events (game_start, game_end, room_start, room_end, begin_step,
  end_step, draw_gui, outside_room, intersect_boundary, no_more_lives,
  no_more_health, animation_end) had NO block at all -- `event_other`
  (config/blockly_config.py's BLOCK_REGISTRY already claimed it existed,
  "implemented": True) was never actually defined. The whole event, and
  everything nested inside it, vanished on the first Blockly edit. Fixed by
  adding the block (a single EVENT_NAME dropdown) and routing all twelve
  through it.
- The keyboard dispatch checked `key === 'anykey'`/`'nokey'` BEFORE checking
  whether the event was a press/release variant, so `keyboard_release_anykey`
  collapsed into the always-held, no-KEY-field `event_keyboard_anykey` block
  -- silently losing the "release" half. Fixed by checking press/release
  first; `event_keyboard_press`/`_release` already have a KEY dropdown, it
  just didn't offer "anykey"/"nokey"/"shift" as values (so even a
  correctly-ordered dispatch would have silently reset to the dropdown's
  first option) -- added all three.

**Not fixed, deliberately deferred (still event-dropped):** `player_joined`,
`network_game_started`, `network_message` -- the LAN multiplayer extension's
own events, which need their own blocks following Thymio's per-event-block
convention (`extensions/thymio/__init__.py`'s `PLUGIN_EVENT_BLOCKLY_MAP`),
not `event_other` (that's for core-only events). Scoped out as its own
follow-up unit, same shape as B2's deferred `test_expression`/
`if_collision_at`.

**New finding surfaced by this fix, not fixed here (logged as B12 in the
audit doc):** events that previously vanished ENTIRELY now load far enough
to reveal that several of their OWN nested actions have no Blockly
representation either (block_world's `move_and_collide`/`place_block`/
`load_block_world`/etc., multiplayer_lan's `host_game`/`network_spawn`/etc.)
-- these were already broken before this fix, just invisible because the
whole containing event was dropped first. Confirmed via the audit tool
itself (`action-lost` 32 -> 36, matching exactly the handful of
now-reachable extension actions; `event-dropped` 44 -> 7).

## B4 -- Expressions in number slots become numbers

Two of the audit's five named examples (`if_collision`, `draw_sprite`) turned
out not to exist anywhere in this codebase at all, and a third
(`set_direction_speed`) is really `start_moving_direction`'s hand-written
`move_direction` block, whose DIRECTION is a fixed 4-way dropdown that can
never represent an arbitrary expression regardless of this fix (a B5-shaped
gap, not B4's). Only `jump_to_position` and `draw_health_bar` are real,
confirmed instances -- corrected in the audit doc rather than chasing the
other three.

The real bug, in `connectNumberBlock` (LOAD: events -> blocks): any
authored value that isn't a plain number (`"direction+90"`, `"self.x"`) got
`String()`-coerced straight into a `math_number` field, which Blockly's
`FieldNumber` can't parse -- it silently keeps the field's own default (0),
discarding the real value entirely.

**The fix needed a second half, found empirically, not just assumed:**
making `connectNumberBlock` fall back to a `text` block for a non-numeric
value does nothing on its own -- `Connection.connect()` refuses the
connection outright when the input is `.setCheck("Number")` and the `text`
block's output is `"String"` (confirmed with a throwaway script connecting
the two blocks directly and checking the return value: `false`, target
`null`). Fixed by dropping the type check on `move_jump_to`'s and
`draw_health_bar`'s X/Y inputs -- intentionally scoped to just these two
(real, confirmed) blocks, not swept across every `connectNumberBlock` call
site in the file.

**A second, independent bug bundled under the same B4 entry:**
`jump_to_position.relative` always saved `false` regardless of what was
authored -- the generator already read `block.getFieldValue('RELATIVE')`,
but `move_jump_to` never had a `RELATIVE` field at all, so the read always
returned `null`. Added the checkbox.

**A third bug, surfaced only once X/Y could carry an expression:**
`draw_health_bar` doesn't store `x2`/`y2` directly -- it derives them as
`x1 + width` / `y1 + 20` with a plain JS `+`. The moment `x1`/`y1` can be a
STRING, that `+` silently does concatenation (`"self.x" + 100` ->
`"self.x100"`, not a usable expression). Fixed with a new `addExpr(a, b)`
helper (`blockly_generators.js`): real arithmetic when both sides are
genuinely numbers (byte-identical to the old behaviour), otherwise an
expression string (`"(self.x) + (100)"`) `ActionExecutor._evaluate_expression`
can evaluate at runtime.

**Known, documented remaining limitation, NOT fixed:** `draw_health_bar`
models bar height as a hardcoded `+20`, not a real field -- a sample
authoring any other height (confirmed for real: `raycast_3`'s hud bar is
18px tall, `y2 - y1 = 18`) will never round-trip its `y2` exactly,
independent of this fix entirely (the block had no way to represent a
custom height before this fix either). `draw_rectangle` has the identical
`x1+width`/`y1+height` derivation and would hit the identical
string-concatenation bug if its own X/Y inputs ever lost their `"Number"`
check -- not done here (not a named B4 case, not confirmed by any sample),
so `draw_rectangle` is unaffected either way; worth checking together if
anyone ever extends expression support to it.

## B5 -- Parameters the hand-written blocks don't model are dropped

A grab-bag of ~12 named examples across a dozen actions, almost all with
the SAME root cause: `translations`, "applies to" `target`/`target_object`,
colours, `play_sound.loop`, `set_window_caption`'s six fields, etc. are
real keys in the authored JSON that the corresponding Blockly block simply
has no field for -- so they vanished the instant an object synced into
Blockly, even though nothing in the UI ever touched them.

Fixed with ONE generic mechanism, not twelve per-block patches, matching
the audit's own prescribed "fix direction" exactly: `createActionBlock`
(LOAD) stashes the full, untouched `params` dict onto the block as
`block.pygmExtraParams`; both places that build the final `{action,
parameters}` result on SAVE -- `generateActionCode`'s wrapper
(`blockly_generators.js`, for every hand-written block) and the dynamic
`custom_*` block generator's own from-scratch parameter builder
(`blockly_workspace.html`'s `registerCustomBlocks` monkeypatch, used for
every action with no hand-written block at all) -- now merge that stash
back in underneath whatever their own code explicitly produced. A field
the block DOES model (and the student may have changed) always wins; a
field it doesn't even know about passes through unchanged.

**The dynamic-block path was the one that actually mattered for most of
the twelve named examples.** `change_instance`, `set_window_caption`,
`jump_to_start`, `play_sound.loop`, `test_instance_count.count`, and
others have NO hand-written Blockly block at all -- they're auto-generated
from their Python `ActionType` definition the moment `registerCustomBlocks`
runs, and that generic builder only ever knew about the action's *declared*
`ActionParameter` list. `change_instance.target`/`target_object` is a
clean example of why: the action sets `supports_applies_to=True`
(`events/action_types.py`) but has no `target`/`target_object`
`ActionParameter` in its own list at all -- "applies to" is handled by a
wholly separate mechanism the generic UI builder never looked at.

Confirmed via the audit tool: `param-dropped` across the 98 bundled
samples went from 277 to **zero** in one commit -- every one of B5's named
examples, plus several more it didn't name (`test_variable`/`set_sprite`/
`set_variable`'s own target/target_object, `draw_lives.image`/`.relative`,
...).

**A second, independent bug found investigating the same bullet's own
`start_moving_direction.directions` example:** `"stop"` is a real sentinel
the runtime zeroes both speeds for, not "move at 0 degrees" (i.e. right).
`move_direction`'s generator fell through its degrees `switch` for `dir ===
'stop'` straight to `default: directionDegrees = 0` -- turning every
authored "stop" into "move right", a genuine behaviour change confirmed
across 12 samples. Fixed with an explicit early return for `'stop'`.
`move_direction`'s SPEED field got the identical B4 treatment (dropped its
`"Number"` check) for the same reason: `speed: "32/6"` was becoming the
default `4`.

**New finding, NOT fixed here (logged as B13 in the audit doc):**
`move_direction`'s DIRECTION field is a single-value dropdown, but
`start_moving_direction.directions` can legitimately be an ARRAY (a
patrolling monster picking a random direction from several). Confirmed
real across 7 samples (`maze_3`/`4`'s three monster types, `plateforme_3`,
`raycast_2`/`3`/`4`) -- every one collapses to a single hardcoded
direction (0/right) on round-trip. Needs a real UI redesign (a checkbox
grid, matching the pattern the action-list editor already uses for the
same parameter), not a quick fix -- scoped out.

**Known, NOT addressed:** the remaining `start_moving_direction.directions`
diffs after this fix (`'right' -> 0`, `'up' -> 90`, ...) are a
representation difference the audit tool's own comparator flags (a JSON
string vs. the equivalent float), not a behaviour change -- the runtime
accepts both forms identically. Not chased; same category as B1's own note
about the bundled samples storing parameters as strings.

## B10 -- set_sprite lost its frame and speed

The set_sprite block students actually get (blockly_workspace.html's
definition, which overrides blockly_blocks.js's) had a sprite dropdown and
nothing else: no frame/speed inputs, so an authored subimage/speed was lost
on every load (saved back as -1/-1, "don't change") and a student could not
set them at all; a saved "<self>" showed as "<self> (missing)". The block
now has SUBIMAGE/SPEED inputs (no Number type check, so a B4 expression
text block can connect), a real "<self> (current)" dropdown choice, and the
loader restores all three.

## B11 -- move_free vanished on load

The generator saves move_free (exact-angle movement), but the loader's
actionToBlockType had no entry for it, so an authored move_free produced no
block and was deleted by the next Blockly edit. Its inputs were also
Number-only, which would have dropped an expression direction (B4's text
block can't connect to them).

## B6a / B15 -- value and arithmetic blocks

getInputValue ignored value_hspeed/vspeed/mouse_x/mouse_y and
math_arithmetic (the slot's default was saved instead), and saved
score/lives/health as game.score/..., which the desktop engine can't
evaluate. They now save self.hspeed, score, "(A op B)", ... -- spellings
desktop, HTML5 and Kivy all evaluate (engine side:
test_blockly_value_expressions.py). The loader turns those exact texts (and the legacy
game.* ones) back into the value blocks, and a text block carrying an
expression now connects to Number-only inputs instead of being dropped.

## B6c -- test_expression block: a true/false slot for the Logic blocks

test_expression had no block (B2's remaining gap): it loaded as the
generic custom block, which drops nested then/else actions, and the Logic
blocks (compare, and/or, not, true/false) had nothing to plug into. The new
"If <condition>" block saves Python-syntax condition text built from them
(getConditionValue), with DO/ELSE; an authored expression loads as a text
block. Engine side (desktop/Kivy/HTML5) in test_blockly_value_expressions.py.

## B7 -- move_towards saved nothing

The block existed (and BLOCK_REGISTRY called it implemented) but had no
generator, so it saved nothing, and move_towards_point actions loaded as
the generic custom block. It now saves move_towards_point and loads back.

## B16 -- expressions in generated blocks' number parameters became 0

The generated custom_* blocks' loader always built a math_number, so
"facing_angle+180" (the raycast samples' turning) or "32/6" loaded as 0.
It now shares the hand-written loader's number-or-expression logic
(loadNumberInput).

## B14 / B20 -- a value a drop-down doesn't list was replaced on load

A saved sprite/object name the project no longer has (deleted, renamed) or
an extension value like Block World's "hotbar_block" was rejected by the
drop-down, which kept its first option. While saved data loads, an unknown
value is now kept as an extra choice; outside loading, nothing changes.

## B19 -- destroy_instance "all instances of an object" loaded as "destroy self"

The loader only knew "destroy self" and "destroy other", so target "object"
became self and the next save destroyed the wrong instance. New
instance_destroy_object block ("Destroy all instances of <object>").

## B9 -- Thymio Blockly blocks saved {type: ...}, which the engine ignores

Thymio's own panel saves {"action": "thymio_..."}; the Thymio Blockly
generators saved {"type": ...}, so editing a Thymio object in the Blockly
tab silently disabled every Thymio action. They now save "action".

## Extension events (B3 remainder) -- LAN / file-exchange events vanished

player_joined, network_game_started, network_message (and the other
extension events) had no block. A generic event_extension block now takes
them; the IDE pushes the names (BlocklyWidget._push_extension_events), and
the fixture does the same.

## B13 -- random patrol directions collapsed into one

move_direction's single 4-way drop-down kept only the first entry of a
list of directions (a patrol picking a random one each time). It is now a
3x3 checkbox grid like the action-list editor's picker; a single direction
saves as before; a hidden legacy DIRECTION field keeps blocks saved in old
workspace XML pointing the right way.
"""
import json

import pytest

from conftest import skip_without_pyside6
from editors.object_editor.blockly_roundtrip import diff_events

pytestmark = skip_without_pyside6

pytest.importorskip("PySide6.QtWebEngineWidgets")

REPO_ROOT = __import__("pathlib").Path(__file__).resolve().parent.parent
PAGE = REPO_ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html"

# (label, events) -- each round-tripped through loadEventsData -> generatePythonCode.
# Keep labels unique across B1/B2/future sections; they share one namespace.
CASES = {
    # --- B1 ---
    "gravity_zero_numeric": {"create": {"actions": [
        {"action": "set_gravity", "parameters": {"direction": 270, "gravity": 0}}]}},
    "gravity_zero_string": {"create": {"actions": [
        {"action": "set_gravity", "parameters": {"direction": "270", "gravity": "0"}}]}},
    "gravity_nonzero_control": {"create": {"actions": [
        {"action": "set_gravity", "parameters": {"direction": 270, "gravity": 0.8}}]}},
    "grid_size_zero": {"create": {"actions": [
        {"action": "snap_to_grid", "parameters": {"grid_size": 0}}]}},
    "move_direction_speed_zero": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": 0, "speed": 0}}]}},
    "alpha_zero": {"create": {"actions": [
        {"action": "set_alpha", "parameters": {"alpha": 0}}]}},
    # --- B2 ---
    "if_condition": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "instance_count", "object_name": "obj_coin",
            "operator": "==", "value": "0",
            "then_actions": [{"action": "set_score", "parameters": {"value": "10", "relative": False}}],
            "else_actions": [{"action": "set_lives", "parameters": {"value": "1", "relative": True}}]}}]}},
    "if_condition_no_else": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "instance_count", "object_name": "obj_coin",
            "operator": "==", "value": "0",
            "then_actions": [{"action": "set_score", "parameters": {"value": "10", "relative": False}}],
            "else_actions": []}}]}},
    "test_variable": {"create": {"actions": [
        {"action": "test_variable", "parameters": {
            "variable": "score", "scope": "sel", "operation": "greater", "value": "5",
            "then_actions": [{"action": "set_score", "parameters": {"value": "1", "relative": True}}],
            "else_actions": [{"action": "set_lives", "parameters": {"value": "1", "relative": True}}]}}]}},
    "test_variable_global_scope": {"create": {"actions": [
        {"action": "test_variable", "parameters": {
            "variable": "wave", "scope": "global", "operation": "equal", "value": "3",
            "then_actions": [{"action": "restart_room", "parameters": {}}],
            "else_actions": []}}]}},
    "if_next_room_exists_with_else": {"create": {"actions": [
        {"action": "if_next_room_exists", "parameters": {
            "then_actions": [{"action": "next_room", "parameters": {}}],
            "else_actions": [{"action": "restart_room", "parameters": {}}]}}]}},
    "if_previous_room_exists_with_else": {"create": {"actions": [
        {"action": "if_previous_room_exists", "parameters": {
            "then_actions": [{"action": "previous_room", "parameters": {}}],
            "else_actions": [{"action": "restart_room", "parameters": {}}]}}]}},
    # Real classroom report, 2026-10-12: the generator emitted "room_name"
    # instead of the canonical "room" key (events/action_types.py's
    # goto_room ActionType; the loader right below this CASES entry's own
    # test already read "room" correctly), so every Blockly-authored "Go to
    # room" block was a silent, permanent no-op -- confirming this via a
    # round trip, not just a generator-output check, since the ORIGINAL bug
    # report was "the block doesn't work", and a wrong key name on SAVE is
    # indistinguishable from a wrong key name on LOAD without round-tripping.
    "room_goto_action": {"create": {"actions": [
        {"action": "goto_room", "parameters": {"room": "room_win"}}]}},
    # --- B2 follow-up: if_condition's other 7 condition_types ---
    "if_condition_variable_compare": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "variable_compare", "variable": "hp",
            "operator": "<=", "value": "0",
            "then_actions": [{"action": "destroy_instance", "parameters": {"target": "self"}}],
            "else_actions": [{"action": "set_score", "parameters": {"value": "5", "relative": True}}]}}]}},
    "if_condition_position_check": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "position_check", "check_type": "y position",
            "operator": ">", "value": "600",
            "then_actions": [{"action": "destroy_instance", "parameters": {"target": "self"}}],
            "else_actions": []}}]}},
    "if_condition_collision_check": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "collision_check", "object": "obj_wall",
            "offset_x": "4", "offset_y": "0",
            "then_actions": [{"action": "stop_movement", "parameters": {}}],
            "else_actions": [{"action": "set_score", "parameters": {"value": "1", "relative": True}}]}}]}},
    "if_condition_key_pressed": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "key_pressed", "key": "space",
            "then_actions": [{"action": "start_moving_direction", "parameters": {"directions": 90, "speed": "4"}}],
            "else_actions": []}}]}},
    "if_condition_mouse_check": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "mouse_check", "check": "Left button pressed",
            "then_actions": [{"action": "set_score", "parameters": {"value": "1", "relative": True}}],
            "else_actions": []}}]}},
    "if_condition_random_chance": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "random_chance", "chance": "25",
            "then_actions": [{"action": "set_lives", "parameters": {"value": "1", "relative": True}}],
            "else_actions": [{"action": "set_lives", "parameters": {"value": "-1", "relative": True}}]}}]}},
    "if_condition_expression": {"create": {"actions": [
        {"action": "if_condition", "parameters": {
            "condition_type": "expression", "expression": "self.hp <= 0 and other.alive",
            "then_actions": [{"action": "destroy_instance", "parameters": {"target": "self"}}],
            "else_actions": [{"action": "set_score", "parameters": {"value": "0", "relative": True}}]}}]}},
    # --- B3: the twelve events routed through event_other ---
    "game_start_event": {"game_start": {"actions": [
        {"action": "set_lives", "parameters": {"value": 3, "relative": False}}]}},
    "game_end_event": {"game_end": {"actions": [
        {"action": "restart_room", "parameters": {}}]}},
    "room_start_event": {"room_start": {"actions": [
        {"action": "restart_room", "parameters": {}}]}},
    "room_end_event": {"room_end": {"actions": [
        {"action": "restart_room", "parameters": {}}]}},
    "begin_step_event": {"begin_step": {"actions": [
        {"action": "set_vspeed", "parameters": {"value": 0}}]}},
    "end_step_event": {"end_step": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": 0}}]}},
    "draw_gui_event": {"draw_gui": {"actions": [
        {"action": "draw_score", "parameters": {"x": 10, "y": 10, "caption": "Score:"}}]}},
    "outside_room_event": {"outside_room": {"actions": [
        {"action": "destroy_instance", "parameters": {"target": "self"}}]}},
    "intersect_boundary_event": {"intersect_boundary": {"actions": [
        {"action": "destroy_instance", "parameters": {"target": "self"}}]}},
    "no_more_lives_event": {"no_more_lives": {"actions": [
        {"action": "restart_room", "parameters": {}}]}},
    "no_more_health_event": {"no_more_health": {"actions": [
        {"action": "set_health", "parameters": {"value": 100, "relative": False}}]}},
    "animation_end_event": {"animation_end": {"actions": [
        {"action": "destroy_instance", "parameters": {"target": "self"}}]}},
    # --- B3: keyboard press/release anykey/nokey/shift ---
    "keyboard_press_shift": {"keyboard_press": {"shift": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": 1}}]}}},
    "keyboard_release_anykey": {"keyboard_release": {"anykey": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": 0}}]}}},
    "keyboard_press_anykey": {"keyboard_press": {"anykey": {"actions": [
        {"action": "set_vspeed", "parameters": {"value": 1}}]}}},
    "keyboard_release_nokey": {"keyboard_release": {"nokey": {"actions": [
        {"action": "set_vspeed", "parameters": {"value": 0}}]}}},
    # Regression guard: the always-held variants (no KEY field at all) must
    # still produce the dedicated no-field block, not a KEY='anykey' one --
    # press/release must be checked first, but held-anykey/nokey must still
    # resolve to event_keyboard_anykey/nokey, not event_keyboard_held.
    "keyboard_held_anykey_control": {"keyboard": {"anykey": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": 2}}]}}},
    "keyboard_held_nokey_control": {"keyboard": {"nokey": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": 0}}]}}},
    # --- B4 ---
    "jump_to_position_expression_x": {"create": {"actions": [
        {"action": "jump_to_position", "parameters": {"x": "direction+90", "y": 5, "relative": False}}]}},
    "jump_to_position_relative_true": {"create": {"actions": [
        {"action": "jump_to_position", "parameters": {"x": 5, "y": 10, "relative": True}}]}},
    "jump_to_position_relative_false": {"create": {"actions": [
        {"action": "jump_to_position", "parameters": {"x": 5, "y": 10, "relative": False}}]}},
    "jump_to_position_numeric_control": {"create": {"actions": [
        {"action": "jump_to_position", "parameters": {"x": 100, "y": 200, "relative": False}}]}},
    "draw_health_bar_expression_x1": {"create": {"actions": [
        {"action": "draw_health_bar", "parameters": {"x1": "self.x", "y1": 10, "x2": 110, "y2": 30}}]}},
    "draw_health_bar_numeric_control": {"create": {"actions": [
        {"action": "draw_health_bar", "parameters": {"x1": 10, "y1": 10, "x2": 110, "y2": 30}}]}},
    # --- B5 ---
    "show_message_with_translations": {"create": {"actions": [
        {"action": "show_message", "parameters": {
            "message": "Hello!", "message_translations": {"fr": "Bonjour !"}}}]}},
    "move_direction_stop": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": "stop", "speed": "8"}}]}},
    "move_direction_speed_expression": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": "right", "speed": "32/6"}}]}},
    "move_direction_numeric_control": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": "up", "speed": 4}}]}},
    # Dynamic (custom_*) block: change_instance has supports_applies_to=True
    # (events/action_types.py) but NO target/target_object ActionParameter
    # in its own list -- a real example of the generic-UI-builder gap B5's
    # dynamic-block merge fixes.
    "change_instance_applies_to": {"create": {"actions": [
        {"action": "change_instance", "parameters": {
            "object": "obj_enemy", "perform_events": True,
            "target": "other", "target_object": "obj_trigger"}}]}},
    # B10 -- set_sprite frame/speed/<self>
    "set_sprite_frame_speed": {"create": {"actions": [
        {"action": "set_sprite", "parameters": {"sprite": "spr_b", "subimage": "2", "speed": "0.5"}}]}},
    "set_sprite_self_expression": {"create": {"actions": [
        {"action": "set_sprite", "parameters": {"sprite": "<self>", "subimage": 0, "speed": "image_speed*2"}}]}},
    "set_sprite_defaults": {"create": {"actions": [
        {"action": "set_sprite", "parameters": {"sprite": "spr_a"}}]}},
    # B11 -- move_free
    "move_free_numbers": {"create": {"actions": [
        {"action": "move_free", "parameters": {"direction": "45", "speed": "3"}}]}},
    "move_free_expression_and_zero": {"create": {"actions": [
        {"action": "move_free", "parameters": {"direction": "direction+90", "speed": 0}}]}},
    # B6a / B15 -- value texts and expressions through a Number-only input
    "hspeed_legacy_game_score": {"create": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": "game.score"}}]}},
    "hspeed_self_hspeed": {"create": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": "self.hspeed"}}]}},
    "hspeed_arithmetic_expression": {"create": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": "(score * 2)"}}]}},
    # B6c -- test_expression (plateforme_3's real stomp test)
    "test_expression_nested": {"create": {"actions": [
        {"action": "test_expression", "parameters": {
            "expression": "vspeed > 0 and y - vspeed < other.y+8",
            "then_actions": [{"action": "set_vspeed", "parameters": {"value": "-6"}}],
            "else_actions": [{"action": "set_hspeed", "parameters": {"value": "2"}}]}}]}},
    # B16 -- generated block number params
    "dynamic_direction_expression": {"create": {"actions": [
        {"action": "set_direction_speed", "parameters": {"direction": "facing_angle+180", "speed": "32/6"}}]}},
    "dynamic_direction_numbers": {"create": {"actions": [
        {"action": "set_direction_speed", "parameters": {"direction": "90", "speed": 0}}]}},
    # B13 -- direction grid
    "patrol_four_ways": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": ["down", "left", "right", "up"], "speed": "4"}}]}},
    "patrol_stringified_list": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": "['left', 'right']", "speed": "2"}}]}},
    "patrol_diagonal_angle": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": 315, "speed": "3"}}]}},
    # direction_expr: a free-expression angle (e.g. examples/the Pong ball's
    # 45) that the checkbox grid alone cannot represent -- previously had no
    # field at all and silently vanished from the visible block.
    "patrol_direction_expr": {"create": {"actions": [
        {"action": "start_moving_direction", "parameters": {"directions": [], "direction_expr": "45", "speed": "6"}}]}},
    # extension events (B3 remainder)
    "lan_player_joined": {"player_joined": {"actions": [
        {"action": "set_hspeed", "parameters": {"value": "2"}}]}},
    "lan_network_message_inactive": {"network_message": {"actions": [
        {"action": "set_vspeed", "parameters": {"value": "3"}}]}},
    # B9 -- Thymio action under a Thymio event, as Thymio's panel saves it
    "thymio_move_forward": {"thymio_button_forward": {"actions": [
        {"action": "thymio_move_forward", "parameters": {"speed": 200}}]}},
    # B17 -- generated boolean param stored as the text "0" (GMK import)
    "change_instance_perform_events_text_zero": {"create": {"actions": [
        {"action": "change_instance", "parameters": {"object": "obj_enemy", "perform_events": "0"}}]}},
    # B19 -- destroy every instance of an object
    "destroy_instance_object": {"create": {"actions": [
        {"action": "destroy_instance", "parameters": {"target": "object", "target_object": "trigger"}}]}},
    # B14 / B20 -- values a drop-down doesn't list
    "set_sprite_deleted_sprite": {"create": {"actions": [
        {"action": "set_sprite", "parameters": {"sprite": "spr_deleted", "subimage": "1", "speed": "1"}}]}},
    "create_instance_deleted_object": {"create": {"actions": [
        {"action": "create_instance", "parameters": {"object": "obj_deleted", "x": "5", "y": "6"}}]}},
    # B21 -- draw_health_bar height (raycast_3's real bar is 18 tall)
    "draw_health_bar_height_18": {"create": {"actions": [
        {"action": "draw_health_bar", "parameters": {
            "x1": "8", "y1": "450", "x2": "208", "y2": "468",
            "back_color": "#401010", "bar_color": "#20c020"}}]}},
    # B18 -- numeric GameMaker operation code
    "test_variable_numeric_operation": {"create": {"actions": [
        {"action": "test_variable", "parameters": {"variable": "vspeed", "value": "24", "operation": "2"}}]}},
    # B7 -- move_towards
    "move_towards_numbers": {"create": {"actions": [
        {"action": "move_towards_point", "parameters": {"x": "320", "y": "240", "speed": "6"}}]}},
    "move_towards_expression": {"create": {"actions": [
        {"action": "move_towards_point", "parameters": {"x": "other.x", "y": "other.y + 16", "speed": 0}}]}},
    # 2026-11-18 -- a saved object name loads into the generated drop-down
    "test_instance_count_saved_object": {"create": {"actions": [
        {"action": "test_instance_count", "parameters": {"object": "obj_coin", "number": "0", "operation": "equal"}}]}},
    # 2026-11-19 -- Pong's scoring: +1 to a global, relative
    "set_variable_global_relative": {"create": {"actions": [
        {"action": "set_variable", "parameters": {"variable": "p2score", "value": "1",
                                                  "scope": "global", "relative": True}}]}},
    # 2026-11-18 -- older projects store the placeholder "box"
    "if_can_push_saved_box": {"create": {"actions": [
        {"action": "if_can_push", "parameters": {"direction": "facing", "object_type": "box",
                                                 "then_action": "push_and_move", "else_action": "stop_movement"}}]}},
    "test_expression_flat": {"create": {"actions": [
        {"action": "test_expression", "parameters": {"expression": "score > 3"}},
        {"action": "set_hspeed", "parameters": {"value": "5"}}]}},
}

# Minimal real-shaped ActionType definitions for the one dynamic (custom_*)
# block case above -- mirrors events/action_types.py's own change_instance
# entry exactly (object + perform_events only; no target/target_object).
DYNAMIC_BLOCK_DEFS = [
    {"name": "change_instance", "display_name": "Change Instance",
     "description": "Transform into different object type", "category": "Instance",
     "icon": "", "parameters": [
         {"name": "object", "display_name": "Change Into", "param_type": "object", "default_value": ""},
         {"name": "perform_events", "display_name": "Perform Events", "param_type": "boolean", "default_value": True},
     ]},
    # B16: a generated block with number params (no hand-written block)
    {"name": "set_direction_speed", "display_name": "Set Direction and Speed",
     "description": "", "category": "Movement", "icon": "", "parameters": [
         {"name": "direction", "display_name": "Direction", "param_type": "number", "default_value": 0},
         {"name": "speed", "display_name": "Speed", "param_type": "float", "default_value": 4.0},
     ]},
    # 2026-11-18: generated asset params are project drop-downs, not text
    # boxes -- mirrors events/action_types.py's test_instance_count and
    # move_to_contact (whose object default is the special value 'all').
    {"name": "test_instance_count", "display_name": "Test Instance Count",
     "description": "", "category": "Instance", "icon": "", "parameters": [
         {"name": "object", "display_name": "Object", "param_type": "object", "default_value": ""},
         {"name": "number", "display_name": "Number", "param_type": "number", "default_value": 0},
         {"name": "operation", "display_name": "Comparison", "param_type": "choice", "default_value": "equal",
          "choices": ["equal", "less", "greater", "less_equal", "greater_equal", "not_equal"]},
     ]},
    # 2026-11-19: set_variable is offered only as this generated block now
    # (mirrors events/action_types.py's set_variable).
    {"name": "set_variable", "display_name": "Set Variable",
     "description": "", "category": "Control", "icon": "", "parameters": [
         {"name": "variable", "display_name": "Variable", "param_type": "string", "default_value": ""},
         {"name": "value", "display_name": "Value", "param_type": "string", "default_value": "0"},
         {"name": "scope", "display_name": "Scope", "param_type": "choice", "default_value": "self",
          "choices": ["self", "other", "global"]},
         {"name": "relative", "display_name": "Relative", "param_type": "boolean", "default_value": False},
     ]},
    {"name": "move_to_contact", "display_name": "Move to Contact",
     "description": "", "category": "Movement", "icon": "", "parameters": [
         {"name": "direction", "display_name": "Direction", "param_type": "number", "default_value": 0},
         {"name": "max_distance", "display_name": "Max Distance", "param_type": "number", "default_value": 1000},
         {"name": "object", "display_name": "Object", "param_type": "object", "default_value": "all"},
     ]},
    # examples/maze_1's goal (the folded-goal case): a generated block in the IDE.
    {"name": "restart_game", "display_name": "Restart Game",
     "description": "", "category": "Game", "icon": "", "parameters": []},
]


def _maze_1_goal_keys_folded():
    """examples/maze_1's goal N/P keys, folded the way BlocklyWidget folds
    flat GameMaker lists before loading them (flat_conditionals.py). The
    collision event runs the same list; it is left out because this fixture's
    object dropdown is empty."""
    import json
    from editors.object_editor.flat_conditionals import fold_events
    from pathlib import Path
    goal = json.loads((Path(__file__).resolve().parent.parent / "examples" / "maze_1"
                       / "objects" / "obj_goal.json").read_text(encoding="utf-8"))
    return fold_events({"keyboard_press": goal["events"]["keyboard_press"]})


CASES["maze_1_goal_keys_folded"] = _maze_1_goal_keys_folded()
# A Set Score/Lives/Health with no value (GameMaker imports have these) must
# load with the action's own default -- 0 / 3 / 100, as the runtime uses --
# or the next Blockly save writes a different number into the project.
CASES["score_lives_health_without_value"] = {"create": {"actions": [
    {"action": "set_score", "parameters": {}},
    {"action": "set_lives", "parameters": {}},
    {"action": "set_health", "parameters": {}},
    {"action": "set_health", "parameters": {"relative": True}},
]}}


@pytest.fixture(scope="module")
def round_tripped():
    """One QWebEngineView, one JS call, every CASES entry loaded and
    regenerated -- see the module docstring for why this isn't one
    QWebEngineView per test (or per test file)."""
    from PySide6.QtCore import QUrl, QTimer
    from PySide6.QtWidgets import QApplication
    from PySide6.QtWebEngineWidgets import QWebEngineView

    app = QApplication.instance() or QApplication([])
    view = QWebEngineView()
    result = {}

    # Asset dropdowns only accept names the project actually has; the IDE
    # pushes them (BlocklyWidget.push_asset_lists), so the fixture does too.
    from editors.object_editor.blockly_widget import blockly_message_file
    fr_messages = blockly_message_file("fr").read_text(encoding="utf-8")
    en_messages = blockly_message_file("en").read_text(encoding="utf-8")
    js = """(function(cases, dynamicDefs, frMessages, enMessages){
        registerCustomBlocks(dynamicDefs);
        window.blocklyApi.setAssetLists({objects: [], sprites: ['spr_a', 'spr_b'], sounds: [], rooms: ['room_a', 'room_win']});
        window.blocklyApi.setExtensionEvents(
            ['player_joined', 'network_game_started', 'network_message'],
            [['Player joined', 'player_joined']]);
        var out = {};
        for (var k in cases) {
            loadEventsData(cases[k]);
            out[k] = JSON.parse(generatePythonCode());
        }
        // B6a: what each value block (and a nested math_arithmetic) SAVES
        // when plugged into a number slot.
        workspace.clear();
        var saved = {};
        function saveVia(block) {
            var host = workspace.newBlock('move_set_hspeed');
            host.getInput('SPEED').connection.connect(block.outputConnection);
            var v = generateActionCode(host).parameters.value;
            host.dispose(true);
            return v;
        }
        ['value_x', 'value_y', 'value_hspeed', 'value_vspeed', 'value_mouse_x',
         'value_mouse_y', 'value_score', 'value_lives', 'value_health'].forEach(function(t) {
            saved[t] = saveVia(workspace.newBlock(t));
        });
        var mul = workspace.newBlock('math_arithmetic'); mul.setFieldValue('MULTIPLY', 'OP');
        mul.getInput('A').connection.connect(workspace.newBlock('value_score').outputConnection);
        var add = workspace.newBlock('math_arithmetic'); add.setFieldValue('ADD', 'OP');
        add.getInput('A').connection.connect(workspace.newBlock('value_x').outputConnection);
        var two = workspace.newBlock('math_number'); two.setFieldValue('2', 'NUM');
        add.getInput('B').connection.connect(two.outputConnection);
        mul.getInput('B').connection.connect(add.outputConnection);
        saved.nested_arithmetic = saveVia(mul);
        var pw = workspace.newBlock('math_arithmetic'); pw.setFieldValue('POWER', 'OP');
        var three = workspace.newBlock('math_number'); three.setFieldValue('3', 'NUM');
        pw.getInput('A').connection.connect(three.outputConnection);
        saved.power = saveVia(pw);
        // B6b: every math_single op
        ['ROOT', 'ABS', 'NEG', 'LN', 'LOG10', 'EXP', 'POW10'].forEach(function(op) {
            var single = workspace.newBlock('math_single'); single.setFieldValue(op, 'OP');
            var four = workspace.newBlock('math_number'); four.setFieldValue('4', 'NUM');
            single.getInput('NUM').connection.connect(four.outputConnection);
            saved['single_' + op] = saveVia(single);
        });
        // B6c: conditions built from Logic blocks in a test_expression block
        function num(n) { var b = workspace.newBlock('math_number'); b.setFieldValue(String(n), 'NUM'); return b; }
        function cmp(op, a, b) { var c = workspace.newBlock('logic_compare'); c.setFieldValue(op, 'OP');
            c.getInput('A').connection.connect(a.outputConnection);
            c.getInput('B').connection.connect(b.outputConnection); return c; }
        function condOf(block) { var te = workspace.newBlock('test_expression');
            if (block) te.getInput('CONDITION').connection.connect(block.outputConnection);
            var v = generateActionCode(te).parameters.expression; te.dispose(true); return v; }
        var andB = workspace.newBlock('logic_operation'); andB.setFieldValue('AND', 'OP');
        andB.getInput('A').connection.connect(cmp('GT', workspace.newBlock('value_score'), num(10)).outputConnection);
        var notB = workspace.newBlock('logic_negate');
        notB.getInput('BOOL').connection.connect(cmp('EQ', workspace.newBlock('value_lives'), num(0)).outputConnection);
        andB.getInput('B').connection.connect(notB.outputConnection);
        saved.cond_and_not = condOf(andB);
        var orB = workspace.newBlock('logic_operation'); orB.setFieldValue('OR', 'OP');
        orB.getInput('A').connection.connect(cmp('LTE', workspace.newBlock('value_x'), num(5)).outputConnection);
        orB.getInput('B').connection.connect(cmp('NEQ', workspace.newBlock('value_health'), num(100)).outputConnection);
        saved.cond_or = condOf(orB);
        var tB = workspace.newBlock('logic_boolean'); tB.setFieldValue('TRUE', 'BOOL');
        saved.cond_true = condOf(tB);
        saved.cond_empty = condOf(null);
        // B14/B20: outside loading, a drop-down still rejects an unknown value
        var probe = workspace.newBlock('set_sprite');
        probe.setFieldValue('spr_nowhere', 'SPRITE');
        saved.dropdown_outside_load = probe.getFieldValue('SPRITE');
        probe.dispose(true);
        // B13: a fresh toolbox block, and a block from pre-B13 workspace XML
        var fresh = workspace.newBlock('move_direction');
        saved.direction_fresh = generateActionCode(fresh).parameters.directions;
        fresh.dispose(true);
        loadWorkspaceXml('<xml xmlns="https://developers.google.com/blockly/xml">' +
            '<block type="event_create"><statement name="DO"><block type="move_direction">' +
            '<field name="DIRECTION">up</field><value name="SPEED"><shadow type="math_number">' +
            '<field name="NUM">4</field></shadow></value></block></statement></block></xml>');
        saved.direction_legacy_xml = JSON.parse(generatePythonCode()).create.actions[0].parameters.directions;
        workspace.clear();
        // Layout: event blocks used to be placed 150px apart before their
        // actions were attached, so a tall event overlapped the next one.
        var six = [];
        for (var i = 0; i < 6; i++) six.push({action: 'set_hspeed', parameters: {value: String(i)}});
        loadEventsData({create: {actions: six}, step: {actions: [{action: 'set_vspeed', parameters: {value: '1'}}]}});
        var rects = workspace.getTopBlocks(true).map(function(b) {
            var xy = b.getRelativeToSurfaceXY(), hw = b.getHeightWidth();
            return {top: xy.y, bottom: xy.y + hw.height};
        });
        var overlap = false;
        for (var r = 1; r < rects.length; r++) { if (rects[r].top < rects[r - 1].bottom) overlap = true; }
        saved.layout_top_blocks = rects.length;
        saved.layout_overlap = overlap;
        workspace.clear();
        // Blockly's own blocks in the IDE language (2026-10-10 visual
        // check): inject the French message file as BlocklyWidget does, read
        // a Logic block's label, then restore English for any later check.
        eval(frMessages);
        var andFr = workspace.newBlock('logic_operation');
        saved.logic_and_fr = andFr.getField('OP').getText();
        andFr.dispose(true);
        eval(enMessages);
        // M1: an extension's own action category takes the colour it declared
        // (setCategoryColors) instead of the grey fallback.
        window.blocklyApi.setCategoryColors({'Ext Cat': '#1FA39B'});
        window.blocklyApi.registerCustomBlocks([
            {name: 'm1_coloured', display_name: 'C', description: 'd', category: 'Ext Cat', icon: '', parameters: []},
            {name: 'm1_plain', display_name: 'P', description: 'd', category: 'No Such Cat', icon: '', parameters: []}]);
        var m1a = workspace.newBlock('custom_m1_coloured'), m1b = workspace.newBlock('custom_m1_plain');
        saved.ext_colour = m1a.getColour();
        saved.ext_colour_unknown = m1b.getColour();
        m1a.dispose(true); m1b.dispose(true);
        // 2026-11-18: a generated block's object param is the project's
        // object drop-down (Test Instance Count used to need a typed name).
        window.blocklyApi.setAssetLists({objects: ['obj_wall', 'obj_ball']});
        var tic = workspace.newBlock('custom_test_instance_count');
        var ticField = tic.getField('OBJECT');
        saved.tic_is_dropdown = ticField instanceof Blockly.FieldDropdown;
        saved.tic_options = (ticField.getOptions ? ticField.getOptions(false).map(function(o) { return o[1]; }) : []);
        saved.tic_initial = tic.getFieldValue('OBJECT');
        tic.setFieldValue('obj_ball', 'OBJECT');
        saved.tic_saved = generateActionCode(tic).parameters.object;
        tic.dispose(true);
        var mtc = workspace.newBlock('custom_move_to_contact');
        saved.mtc_initial = mtc.getFieldValue('OBJECT');
        var mtcField = mtc.getField('OBJECT');
        saved.mtc_options = (mtcField.getOptions ? mtcField.getOptions(false).map(function(o) { return o[1]; }) : []);
        mtc.dispose(true);
        // The hand-written If block's "count of" / "with" object fields too.
        var ifb = workspace.newBlock('if_condition');
        var ifCount = ifb.getField('OBJECT_NAME'), ifColl = ifb.getField('COLLISION_OBJECT');
        saved.if_count_is_dropdown = ifCount instanceof Blockly.FieldDropdown;
        saved.if_count_options = (ifCount.getOptions ? ifCount.getOptions(false).map(function(o) { return o[1]; }) : []);
        saved.if_count_initial = ifb.getFieldValue('OBJECT_NAME');
        saved.if_coll_is_dropdown = ifColl instanceof Blockly.FieldDropdown;
        saved.if_coll_options = (ifColl.getOptions ? ifColl.getOptions(false).map(function(o) { return o[1]; }) : []);
        ifb.setFieldValue('obj_wall', 'OBJECT_NAME');
        saved.if_count_saved = generateActionCode(ifb).parameters.object_name;
        ifb.setFieldValue('collision_check', 'CONDITION_TYPE');
        ifb.setFieldValue('solid', 'COLLISION_OBJECT');
        saved.if_coll_saved = generateActionCode(ifb).parameters.object;
        ifb.dispose(true);
        // If can push (Sokoban): its pushed-object field too.
        var icp = workspace.newBlock('if_can_push');
        var icpField = icp.getField('OBJECT_TYPE');
        saved.icp_is_dropdown = icpField instanceof Blockly.FieldDropdown;
        saved.icp_options = (icpField.getOptions ? icpField.getOptions(false).map(function(o) { return o[1]; }) : []);
        saved.icp_initial = icp.getFieldValue('OBJECT_TYPE');
        icp.setFieldValue('obj_wall', 'OBJECT_TYPE');
        saved.icp_saved = generateActionCode(icp).parameters.object_type;
        icp.dispose(true);
        // set_variable: a "global." prefix typed in the name sets the scope
        var svb = workspace.newBlock('custom_set_variable');
        svb.setFieldValue('global.p2score', 'VARIABLE');
        saved.setvar_prefixed = generateActionCode(svb).parameters;
        svb.setFieldValue('lives_left', 'VARIABLE');
        svb.setFieldValue('global', 'SCOPE');
        saved.setvar_plain = generateActionCode(svb).parameters;
        svb.dispose(true);
        window.blocklyApi.setAssetLists({objects: []});
        out.__value_blocks_saved = saved;
        return JSON.stringify(out);
    })(%s, %s, %s, %s)""" % (json.dumps(CASES), json.dumps(DYNAMIC_BLOCK_DEFS),
                          json.dumps(fr_messages), json.dumps(en_messages))

    def loaded(_ok):
        view.page().runJavaScript(js, done)

    def done(r):
        result["after"] = json.loads(r) if r else None
        app.quit()

    view.loadFinished.connect(loaded)
    view.load(QUrl.fromLocalFile(str(PAGE)))
    QTimer.singleShot(20000, app.quit)
    try:
        app.exec()
    finally:
        # Not left to refcounting: freeing a QWebEngineView the instant this
        # function returns races with Chromium's own teardown.
        from conftest import dispose_qt_widget
        dispose_qt_widget(view)
    if result.get("after") is None:
        pytest.fail("Blockly page did not finish (timeout or unparseable result)")
    return result["after"]


def _action(round_tripped, label):
    actions = round_tripped[label]["create"]["actions"]
    assert len(actions) == 1, f"{label}: expected 1 action, got {actions!r}"
    return actions[0]


def _params(round_tripped, label):
    return _action(round_tripped, label)["parameters"]


def _event_actions(round_tripped, label, event_name):
    """The flat ``{event_name: {"actions": [...]}}`` shape the twelve
    event_other-routed events use."""
    events = round_tripped[label]
    assert event_name in events, (
        f"{label}: event {event_name!r} was dropped entirely; got {list(events)!r}")
    return events[event_name]["actions"]


def _nested_key_actions(round_tripped, label, event_name, key):
    """The nested ``{event_name: {key: {"actions": [...]}}}`` shape keyboard
    press/release/held events use."""
    events = round_tripped[label]
    assert event_name in events, (
        f"{label}: event {event_name!r} was dropped entirely; got {list(events)!r}")
    sub = events[event_name]
    assert key in sub, (
        f"{label}: key {key!r} under {event_name!r} was dropped; got {list(sub)!r}")
    return sub[key]["actions"]


class TestB1ZeroValuesSurviveTheRoundTrip:
    def test_gravity_zero_as_a_json_number_is_not_replaced_by_the_default(self, round_tripped):
        gravity = _params(round_tripped, "gravity_zero_numeric")["gravity"]
        assert float(gravity) == 0.0, f"gravity 0 (number) became {gravity!r} (default is 0.5)"

    def test_gravity_zero_as_a_json_string_is_not_replaced_by_the_default(self, round_tripped):
        gravity = _params(round_tripped, "gravity_zero_string")["gravity"]
        assert float(gravity) == 0.0, f"gravity '0' (string) became {gravity!r} (default is 0.5)"

    def test_a_genuinely_nonzero_value_still_round_trips(self, round_tripped):
        """Guard against a fix that breaks the common case while fixing 0."""
        gravity = _params(round_tripped, "gravity_nonzero_control")["gravity"]
        assert float(gravity) == 0.8

    def test_grid_size_zero_is_not_replaced_by_the_default(self, round_tripped):
        grid_size = _params(round_tripped, "grid_size_zero")["grid_size"]
        assert float(grid_size) == 0.0, f"grid_size 0 became {grid_size!r} (default is 32)"

    def test_move_direction_speed_zero_is_not_replaced_by_the_default(self, round_tripped):
        speed = _params(round_tripped, "move_direction_speed_zero")["speed"]
        assert float(speed) == 0.0, f"speed 0 became {speed!r} (default is 4)"

    def test_alpha_zero_fully_transparent_is_not_replaced_by_the_default(self, round_tripped):
        """alpha=0 (fully transparent) is a real, meaningful value, not a
        placeholder -- the default is opaque (1.0)."""
        alpha = _params(round_tripped, "alpha_zero")["alpha"]
        assert float(alpha) == 0.0, f"alpha 0 became {alpha!r} (default is 1.0)"


class TestB2ConditionsPreserveNestedActions:
    def test_if_condition_preserves_condition_then_and_else(self, round_tripped):
        params = _params(round_tripped, "if_condition")
        assert params["object_name"] == "obj_coin"
        assert params["operator"] == "=="
        assert float(params["value"]) == 0.0
        assert params["then_actions"] == [{"action": "set_score", "parameters": {"value": 10, "relative": False}}]
        assert params["else_actions"] == [{"action": "set_lives", "parameters": {"value": 1, "relative": True}}]

    def test_if_condition_with_no_else_leaves_it_empty_not_lost(self, round_tripped):
        params = _params(round_tripped, "if_condition_no_else")
        assert params["else_actions"] == []
        assert len(params["then_actions"]) == 1

    def test_test_variable_preserves_variable_operation_then_and_else(self, round_tripped):
        params = _params(round_tripped, "test_variable")
        assert params["variable"] == "score"
        assert params["scope"] == "sel"
        assert params["operation"] == "greater"
        assert float(params["value"]) == 5.0
        assert params["then_actions"] == [{"action": "set_score", "parameters": {"value": 1, "relative": True}}]
        assert params["else_actions"] == [{"action": "set_lives", "parameters": {"value": 1, "relative": True}}]

    def test_test_variable_global_scope_prefix_round_trips(self, round_tripped):
        """The VARIABLE field reconstructs the 'global.' prefix
        parseScopedVariable strips on save -- a scope mismatch here would
        silently redirect the comparison to the wrong variable."""
        params = _params(round_tripped, "test_variable_global_scope")
        assert params["variable"] == "wave"
        assert params["scope"] == "global"

    def test_if_next_room_exists_preserves_else_actions(self, round_tripped):
        """The runtime genuinely executes else_actions here
        (action_room.py's _dispatch_room_test) -- this isn't cosmetic."""
        params = _params(round_tripped, "if_next_room_exists_with_else")
        assert params["then_actions"] == [{"action": "next_room", "parameters": {}}]
        assert params["else_actions"] == [{"action": "restart_room", "parameters": {}}]

    def test_if_previous_room_exists_preserves_else_actions(self, round_tripped):
        params = _params(round_tripped, "if_previous_room_exists_with_else")
        assert params["then_actions"] == [{"action": "previous_room", "parameters": {}}]
        assert params["else_actions"] == [{"action": "restart_room", "parameters": {}}]


    def test_maze_1_goal_shows_as_one_if_else_block(self, round_tripped):
        """The folded maze_1 goal loads into the real page and comes back
        unchanged: one if/else block per key, nothing stacked after it."""
        from editors.object_editor.blockly_roundtrip import diff_events
        before = CASES["maze_1_goal_keys_folded"]
        after = round_tripped["maze_1_goal_keys_folded"]
        assert diff_events(before, after) == []
        for key, move in (("n", "next_room"), ("p", "previous_room")):
            actions = after["keyboard_press"][key]["actions"]
            assert len(actions) == 1
            assert [a["action"] for a in actions[0]["parameters"]["then_actions"]] == [move]
            assert [a["action"] for a in actions[0]["parameters"]["else_actions"]] == ["restart_game"]


    def test_missing_score_lives_health_values_keep_the_action_defaults(self, round_tripped):
        from events.action_types import ACTION_TYPES
        actions = round_tripped["score_lives_health_without_value"]["create"]["actions"]
        got = [(a["action"], float(a["parameters"]["value"])) for a in actions]
        expected = [(name, float(ACTION_TYPES[name].parameters[0].default_value))
                    for name in ("set_score", "set_lives", "set_health", "set_health")]
        assert all(ACTION_TYPES[n].parameters[0].name == "value" for n, _ in expected)
        assert got == expected == [("set_score", 0.0), ("set_lives", 3.0),
                                   ("set_health", 100.0), ("set_health", 100.0)]


class TestB2ConditionTypesBeyondInstanceCount:
    """if_condition's other 7 condition_types -- see the module docstring's
    'B2 follow-up' section. Each case is checked with diff_events against
    its own CASES entry (not a hand-rolled equality check), so a benign
    representational difference ("10" vs 10) can't false-positive, the
    same discipline the audit tool itself uses."""

    @pytest.mark.parametrize("label", [
        "if_condition_variable_compare",
        "if_condition_position_check",
        "if_condition_collision_check",
        "if_condition_key_pressed",
        "if_condition_mouse_check",
        "if_condition_random_chance",
        "if_condition_expression",
    ])
    def test_condition_type_and_nested_actions_round_trip_clean(self, round_tripped, label):
        before = CASES[label]
        after = round_tripped[label]
        issues = diff_events(before, after)
        assert not issues, f"{label}: {issues}"

    def test_condition_type_field_itself_is_preserved_not_reset_to_instance_count(self, round_tripped):
        """The regression this follow-up fixes: before it, EVERY non-
        instance_count condition_type silently reverted to instance_count
        on load (B2's own documented 'remaining gap')."""
        for label in ["if_condition_variable_compare", "if_condition_position_check",
                      "if_condition_collision_check", "if_condition_key_pressed",
                      "if_condition_mouse_check", "if_condition_random_chance",
                      "if_condition_expression"]:
            expected_type = CASES[label]["create"]["actions"][0]["parameters"]["condition_type"]
            actual_type = _params(round_tripped, label)["condition_type"]
            assert actual_type == expected_type, f"{label}: condition_type reverted to {actual_type!r}"


class TestB3EventsWithNoBlockRoundTrip:
    """The twelve events now routed through the new event_other block."""

    @pytest.mark.parametrize("label,event_name", [
        ("game_start_event", "game_start"),
        ("game_end_event", "game_end"),
        ("room_start_event", "room_start"),
        ("room_end_event", "room_end"),
        ("begin_step_event", "begin_step"),
        ("end_step_event", "end_step"),
        ("draw_gui_event", "draw_gui"),
        ("outside_room_event", "outside_room"),
        ("intersect_boundary_event", "intersect_boundary"),
        ("no_more_lives_event", "no_more_lives"),
        ("no_more_health_event", "no_more_health"),
        ("animation_end_event", "animation_end"),
    ])
    def test_event_survives_the_round_trip(self, round_tripped, label, event_name):
        actions = _event_actions(round_tripped, label, event_name)
        assert len(actions) == 1, f"{label}: expected 1 action, got {actions!r}"


class TestB3KeyboardAnykeyNokeyShift:
    def test_press_shift_is_not_reset_to_the_dropdowns_first_option(self, round_tripped):
        actions = _nested_key_actions(round_tripped, "keyboard_press_shift", "keyboard_press", "shift")
        assert len(actions) == 1

    def test_release_anykey_is_not_collapsed_into_the_held_block(self, round_tripped):
        """The actual B3 bug: keyboard_release_anykey previously matched the
        bare 'anykey' check before the '_release_' check, silently becoming
        the always-held event_keyboard_anykey block (which has no KEY field,
        so it can't distinguish press/release/held at all)."""
        actions = _nested_key_actions(round_tripped, "keyboard_release_anykey", "keyboard_release", "anykey")
        assert len(actions) == 1

    def test_press_anykey_round_trips(self, round_tripped):
        actions = _nested_key_actions(round_tripped, "keyboard_press_anykey", "keyboard_press", "anykey")
        assert len(actions) == 1

    def test_release_nokey_round_trips(self, round_tripped):
        actions = _nested_key_actions(round_tripped, "keyboard_release_nokey", "keyboard_release", "nokey")
        assert len(actions) == 1

    def test_held_anykey_control_still_uses_the_dedicated_no_field_block(self, round_tripped):
        """Regression guard for the dispatch reorder: a bare (always-held)
        anykey/nokey event must keep resolving to event_keyboard_anykey/
        nokey, not get swept into event_keyboard_held by the reorder."""
        actions = _nested_key_actions(round_tripped, "keyboard_held_anykey_control", "keyboard", "anykey")
        assert len(actions) == 1

    def test_held_nokey_control_still_uses_the_dedicated_no_field_block(self, round_tripped):
        actions = _nested_key_actions(round_tripped, "keyboard_held_nokey_control", "keyboard", "nokey")
        assert len(actions) == 1


class TestB4ExpressionsInNumberSlots:
    def test_jump_to_position_x_expression_survives_verbatim(self, round_tripped):
        params = _params(round_tripped, "jump_to_position_expression_x")
        assert params["x"] == "direction+90", f"x became {params['x']!r}, expected the expression verbatim"
        assert float(params["y"]) == 5.0, "a genuinely numeric sibling field must stay numeric"

    def test_jump_to_position_relative_true_round_trips(self, round_tripped):
        """The actual second B4 bug: the generator already read a RELATIVE
        field that never existed on the block, so every save emitted False
        regardless of what was authored."""
        params = _params(round_tripped, "jump_to_position_relative_true")
        assert params["relative"] is True

    def test_jump_to_position_relative_false_round_trips(self, round_tripped):
        params = _params(round_tripped, "jump_to_position_relative_false")
        assert params["relative"] is False

    def test_jump_to_position_plain_numbers_are_not_coerced_to_text(self, round_tripped):
        """Regression guard: the connectNumberBlock fix must not turn an
        ordinary numeric x/y into a text block just because it CAN now hold
        one -- the common case stays a real number."""
        params = _params(round_tripped, "jump_to_position_numeric_control")
        assert params["x"] == 100 and not isinstance(params["x"], str)
        assert params["y"] == 200 and not isinstance(params["y"], str)

    def test_draw_health_bar_x1_expression_survives_and_x2_becomes_a_real_expression(self, round_tripped):
        """The third B4 bug: draw_health_bar derives x2 as x1 + width with a
        plain JS '+' -- once x1 can be a string, that silently did STRING
        CONCATENATION ("self.x" + 100 -> "self.x100", not a usable
        expression) instead of building an evaluable expression string."""
        params = _params(round_tripped, "draw_health_bar_expression_x1")
        assert params["x1"] == "self.x"
        # B21: the width is now loaded as "(x2) - (x1)" when x1 is an
        # expression (it used to fall back to 100, so the right edge moved
        # whenever self.x != 10). Whatever self.x is, x2 must still be 110.
        from types import SimpleNamespace
        for x in (0, 10, 37.5):
            assert eval(params["x2"], {}, {"self": SimpleNamespace(x=x)}) == 110
        assert float(params["y1"]) == 10.0
        assert float(params["y2"]) == 30.0

    def test_draw_health_bar_plain_numbers_still_compute_x2_arithmetically(self, round_tripped):
        """Regression guard: when both operands are genuinely numeric, x2/y2
        must stay real numbers (the exact pre-fix behaviour), not an
        expression string like "(10) + (100)"."""
        params = _params(round_tripped, "draw_health_bar_numeric_control")
        assert params["x1"] == 10 and not isinstance(params["x1"], str)
        assert params["x2"] == 110 and not isinstance(params["x2"], str)
        assert params["y2"] == 30 and not isinstance(params["y2"], str)


class TestB5UnmodelledParametersSurviveTheRoundTrip:
    def test_translations_survive_on_a_hand_written_block(self, round_tripped):
        """show_message is hand-written (the 'output_message' block) and
        has no field for message_translations at all -- proves the first
        half of the generic merge (generateActionCode's own wrapper)."""
        params = _params(round_tripped, "show_message_with_translations")
        assert params["message"] == "Hello!"
        assert params["message_translations"] == {"fr": "Bonjour !"}

    def test_applies_to_target_survives_on_a_dynamic_custom_block(self, round_tripped):
        """change_instance has NO hand-written block at all -- it's
        auto-generated by registerCustomBlocks from its ActionType
        definition, which (matching the real events/action_types.py entry)
        declares only object/perform_events, nothing about target/
        target_object. Proves the SECOND half of the generic merge (the
        registerCustomBlocks monkeypatch's own generic parameter builder),
        which is the one that actually mattered for most of B5's named
        examples (change_instance, set_window_caption, jump_to_start, ...)."""
        params = _params(round_tripped, "change_instance_applies_to")
        assert params["object"] == "obj_enemy"
        assert params["perform_events"] is True
        assert params["target"] == "other"
        assert params["target_object"] == "obj_trigger"

    def test_move_direction_stop_is_not_turned_into_move_right(self, round_tripped):
        """The actual B5 bug: 'stop' is a real sentinel the runtime zeroes
        both speeds for -- falling through the degrees switch to its
        default silently turned every authored 'stop' into 'move right'."""
        params = _params(round_tripped, "move_direction_stop")
        assert params["directions"] == "stop"

    def test_move_direction_speed_expression_survives(self, round_tripped):
        params = _params(round_tripped, "move_direction_speed_expression")
        assert params["speed"] == "32/6"

    def test_move_direction_numeric_control_is_unaffected(self, round_tripped):
        """Regression guard: a plain numeric direction/speed must still
        round-trip as numbers, unaffected by the 'stop' special-case or the
        SPEED input's dropped type check."""
        params = _params(round_tripped, "move_direction_numeric_control")
        assert params["directions"] == 90  # 'up'
        assert params["speed"] == 4 and not isinstance(params["speed"], str)


class TestB10SetSpriteFrameAndSpeed:
    def test_frame_and_speed_survive(self, round_tripped):
        params = _params(round_tripped, "set_sprite_frame_speed")
        assert params["sprite"] == "spr_b"
        assert params["subimage"] == 2
        assert params["speed"] == 0.5

    def test_self_and_zero_frame_and_expression_speed_survive(self, round_tripped):
        params = _params(round_tripped, "set_sprite_self_expression")
        assert params["sprite"] == "<self>"
        assert params["subimage"] == 0
        assert params["speed"] == "image_speed*2"

    def test_missing_frame_and_speed_default_to_dont_change(self, round_tripped):
        params = _params(round_tripped, "set_sprite_defaults")
        assert params["subimage"] == -1 and params["speed"] == -1


class TestB11MoveFreeRoundTrips:
    def test_move_free_survives_with_its_values(self, round_tripped):
        action = _action(round_tripped, "move_free_numbers")
        assert action["action"] == "move_free"
        assert action["parameters"]["direction"] == 45
        assert action["parameters"]["speed"] == 3

    def test_expression_direction_and_zero_speed_survive(self, round_tripped):
        params = _params(round_tripped, "move_free_expression_and_zero")
        assert params["direction"] == "direction+90"
        assert params["speed"] == 0


class TestB6aValueAndArithmeticBlocks:
    EXPECTED = {
        "value_x": "self.x", "value_y": "self.y",
        "value_hspeed": "self.hspeed", "value_vspeed": "self.vspeed",
        "value_mouse_x": "self.mouse_x", "value_mouse_y": "self.mouse_y",
        "value_score": "score", "value_lives": "lives", "value_health": "health",
    }

    def test_each_value_block_saves_a_portable_expression(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        for block_type, expected in self.EXPECTED.items():
            assert saved[block_type] == expected, block_type

    def test_math_arithmetic_saves_a_parenthesised_expression(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["nested_arithmetic"] == "(score * (self.x + 2))"
        assert saved["power"] == "(3 ** 0)"

    def test_legacy_game_score_loads_as_the_block_and_resaves_portably(self, round_tripped):
        assert _params(round_tripped, "hspeed_legacy_game_score")["value"] == "score"

    def test_self_hspeed_round_trips(self, round_tripped):
        assert _params(round_tripped, "hspeed_self_hspeed")["value"] == "self.hspeed"

    def test_expression_survives_a_number_only_input(self, round_tripped):
        """move_set_hspeed's SPEED input is setCheck("Number"); before B6a
        the text block an expression loads as was refused and the value
        saved back as 0."""
        assert _params(round_tripped, "hspeed_arithmetic_expression")["value"] == "(score * 2)"


class TestB6bMathSingle:
    def test_every_op_saves_a_function_all_engines_have(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["single_ROOT"] == "sqrt(4)"
        assert saved["single_ABS"] == "abs(4)"
        assert saved["single_NEG"] == "(-(4))"
        assert saved["single_LN"] == "ln(4)"
        assert saved["single_LOG10"] == "log10(4)"
        assert saved["single_EXP"] == "exp(4)"
        assert saved["single_POW10"] == "(10 ** (4))"


class TestB6cTestExpressionBlock:
    def test_logic_blocks_build_python_condition_text(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["cond_and_not"] == "((score > 10) and (not (lives == 0)))"
        assert saved["cond_or"] == "((self.x <= 5) or (health != 100))"
        assert saved["cond_true"] == "True"
        assert saved["cond_empty"] == "False"

    def test_authored_expression_and_nested_branches_survive(self, round_tripped):
        params = _params(round_tripped, "test_expression_nested")
        assert params["expression"] == "vspeed > 0 and y - vspeed < other.y+8"
        assert [a["action"] for a in params["then_actions"]] == ["set_vspeed"]
        assert [a["action"] for a in params["else_actions"]] == ["set_hspeed"]

    def test_flat_gm_style_test_keeps_the_action_it_gates(self, round_tripped):
        """An old-style test_expression (no nested lists) gates the NEXT
        action at runtime; both must survive, in order."""
        actions = round_tripped["test_expression_flat"]["create"]["actions"]
        assert [a["action"] for a in actions] == ["test_expression", "set_hspeed"]
        assert actions[0]["parameters"]["expression"] == "score > 3"


class TestB7MoveTowards:
    def test_move_towards_point_round_trips(self, round_tripped):
        action = _action(round_tripped, "move_towards_numbers")
        assert action["action"] == "move_towards_point"
        assert action["parameters"] == {"x": 320, "y": 240, "speed": 6}

    def test_expression_target_and_zero_speed_survive(self, round_tripped):
        params = _params(round_tripped, "move_towards_expression")
        assert params["x"] == "other.x"
        assert params["y"] == "other.y + 16"
        assert params["speed"] == 0


class TestB16GeneratedBlockExpressions:
    def test_expressions_survive_on_a_generated_block(self, round_tripped):
        action = _action(round_tripped, "dynamic_direction_expression")
        assert action["action"] == "set_direction_speed"
        assert action["parameters"]["direction"] == "facing_angle+180"
        assert action["parameters"]["speed"] == "32/6"

    def test_plain_numbers_and_zero_still_load_as_numbers(self, round_tripped):
        params = _params(round_tripped, "dynamic_direction_numbers")
        assert params["direction"] == 90
        assert params["speed"] == 0


class TestB18NumericOperationCodes:
    def test_code_2_loads_as_greater_and_saves_the_name(self, round_tripped):
        assert _params(round_tripped, "test_variable_numeric_operation")["operation"] == "greater"


class TestB21HealthBarHeight:
    def test_a_non_default_height_survives(self, round_tripped):
        params = _params(round_tripped, "draw_health_bar_height_18")
        assert [float(params[k]) for k in ("x1", "y1", "x2", "y2")] == [8, 450, 208, 468]
        assert params["back_color"] == "#401010" and params["bar_color"] == "#20c020"


class TestB14B20UnknownDropdownValues:
    def test_a_deleted_sprite_name_survives(self, round_tripped):
        assert _params(round_tripped, "set_sprite_deleted_sprite")["sprite"] == "spr_deleted"

    def test_a_deleted_object_name_survives(self, round_tripped):
        params = _params(round_tripped, "create_instance_deleted_object")
        assert params["object"] == "obj_deleted"

    def test_outside_loading_an_unknown_value_is_still_rejected(self, round_tripped):
        assert round_tripped["__value_blocks_saved"]["dropdown_outside_load"] != "spr_nowhere"


class TestB19DestroyAllInstancesOfObject:
    def test_target_object_survives(self, round_tripped):
        params = _params(round_tripped, "destroy_instance_object")
        assert params["target"] == "object"
        assert params["target_object"] == "trigger"


class TestB17BooleanTextZero:
    def test_text_zero_loads_as_unticked(self, round_tripped):
        """GameMaker's "no" is stored as the text "0"; JS truthiness ticked it."""
        assert _params(round_tripped, "change_instance_perform_events_text_zero")["perform_events"] is False


class TestB9ThymioActionsKeepTheActionKey:
    def test_thymio_action_saves_under_action(self, round_tripped):
        actions = round_tripped["thymio_move_forward"]["thymio_button_forward"]["actions"]
        assert actions == [{"action": "thymio_move_forward", "parameters": {"speed": 200}}]


class TestExtensionEventsSurvive:
    def test_an_active_extension_event_round_trips(self, round_tripped):
        assert round_tripped["lan_player_joined"]["player_joined"]["actions"] == [
            {"action": "set_hspeed", "parameters": {"value": 2}}]

    def test_an_event_not_in_the_menu_still_round_trips(self, round_tripped):
        """network_message isn't in the drop-down menu here (as for an
        inactive extension); B14/B20 keep it while loading."""
        assert round_tripped["lan_network_message_inactive"]["network_message"]["actions"] == [
            {"action": "set_vspeed", "parameters": {"value": 3}}]


class TestB13DirectionGrid:
    def test_a_random_patrol_keeps_every_direction(self, round_tripped):
        params = _params(round_tripped, "patrol_four_ways")
        assert sorted(params["directions"]) == ["down", "left", "right", "up"]

    def test_a_stringified_list_loads_as_a_patrol(self, round_tripped):
        assert sorted(_params(round_tripped, "patrol_stringified_list")["directions"]) == ["left", "right"]

    def test_a_single_diagonal_angle_survives(self, round_tripped):
        assert _params(round_tripped, "patrol_diagonal_angle")["directions"] == 315

    def test_a_fresh_block_moves_right(self, round_tripped):
        assert round_tripped["__value_blocks_saved"]["direction_fresh"] == 0

    def test_a_block_saved_before_the_grid_keeps_its_direction(self, round_tripped):
        """Old workspace XML stores <field name="DIRECTION">up</field>; the
        hidden legacy field ticks the matching box instead of defaulting."""
        assert round_tripped["__value_blocks_saved"]["direction_legacy_xml"] == 90

    def test_direction_expr_survives_the_round_trip(self, round_tripped):
        """direction_expr (an arbitrary angle/expression, e.g. Pong's ball
        direction) takes precedence over the checkbox grid at runtime
        (runtime/action_movement.py's execute_start_moving_direction_action)
        but had no field on the block at all before this fix -- loading it
        ticked nothing and the value was invisible (though not lost, thanks
        to pygmExtraParams' B5 merge-back). It must now round-trip through
        its own visible DIRECTION_EXPR field."""
        assert _params(round_tripped, "patrol_direction_expr")["direction_expr"] == "45"


class TestGotoRoomUsesTheCanonicalParameterKey:
    """Real classroom report, 2026-10-12: a Blockly "Go to room" block
    never actually changed rooms, no matter which room was selected. The
    generator emitted "room_name"; the runtime handler
    (execute_goto_room_action) and the loader for this same block both
    read "room" -- the canonical key from events/action_types.py's
    goto_room ActionType. Round-tripping catches either direction being
    wrong, which a generator-only or loader-only check could each miss."""

    def test_room_key_round_trips_not_room_name(self, round_tripped):
        params = _params(round_tripped, "room_goto_action")
        assert params.get("room") == "room_win", (
            f"'room' missing/wrong after round-trip: {params!r}")
        assert "room_name" not in params, (
            "generator still emits the dead 'room_name' key nothing reads"
        )


class TestEventBlocksDoNotOverlap:
    def test_a_tall_event_does_not_overlap_the_next(self, round_tripped):
        """Found in the 2026-10-10 visual check: any event with more than
        about three actions covered the next event block on load."""
        saved = round_tripped["__value_blocks_saved"]
        assert saved["layout_top_blocks"] == 2
        assert saved["layout_overlap"] is False


class TestBlocklyBuiltInBlocksFollowTheIdeLanguage:
    def test_logic_block_reads_in_french(self, round_tripped):
        assert round_tripped["__value_blocks_saved"]["logic_and_fr"] == "et"


def test_every_ide_language_has_a_blockly_message_file():
    """Blockly's own blocks (Logic, Math, ...) take their labels from its
    message file; the page used to load only English."""
    from editors.object_editor.blockly_widget import blockly_message_file
    codes = {p.name.split("_")[1].split(".")[0]
             for p in (REPO_ROOT / "translations").glob("pygm2_*.qm")}
    assert codes >= {"fr", "de", "zh"}
    for code in sorted(codes | {"en"}):
        assert blockly_message_file(code) is not None, code


def test_an_extension_category_takes_its_declared_colour_not_grey(round_tripped):
    saved = round_tripped["__value_blocks_saved"]
    assert saved["ext_colour"].lower() == "#1fa39b"
    assert saved["ext_colour_unknown"].lower() == "#888888"


class TestGeneratedAssetParamsAreDropdowns:
    """2026-11-18: an auto-generated block's object/sprite/sound/room
    parameter used to be a free text box -- students doing a tutorial had to
    type the object's name into Test Instance Count. It is now the same
    project drop-down the hand-written blocks use."""

    def test_object_param_is_a_dropdown_listing_the_project_objects(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["tic_is_dropdown"] is True
        assert "obj_wall" in saved["tic_options"] and "obj_ball" in saved["tic_options"]

    def test_a_fresh_block_starts_unset_rather_than_on_an_arbitrary_object(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["tic_initial"] == ""
        assert "" in saved["tic_options"]

    def test_the_picked_object_is_what_gets_saved(self, round_tripped):
        assert round_tripped["__value_blocks_saved"]["tic_saved"] == "obj_ball"

    def test_a_special_default_stays_selectable(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["mtc_initial"] == "all"
        assert "all" in saved["mtc_options"] and "obj_wall" in saved["mtc_options"]

    def test_a_saved_object_name_loads_and_saves_back(self, round_tripped):
        params = _params(round_tripped, "test_instance_count_saved_object")
        assert params["object"] == "obj_coin"
        assert params["operation"] == "equal"

    def test_an_existing_generated_object_value_still_round_trips(self, round_tripped):
        assert _params(round_tripped, "change_instance_perform_events_text_zero")["object"] == "obj_enemy"


class TestIfBlockObjectFieldsAreDropdowns:
    """2026-11-18: the If block's "count of" (instance_count) and "with"
    (collision_check) object fields were text boxes; they are now the
    project's object drop-down."""

    def test_count_of_lists_the_project_objects(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["if_count_is_dropdown"] is True
        assert {"obj_wall", "obj_ball"} <= set(saved["if_count_options"])

    def test_a_fresh_block_starts_unset(self, round_tripped):
        assert round_tripped["__value_blocks_saved"]["if_count_initial"] == ""

    def test_collision_lists_special_values_and_objects(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["if_coll_is_dropdown"] is True
        assert {"any", "solid", "all", "obj_wall"} <= set(saved["if_coll_options"])

    def test_picked_values_are_what_gets_saved(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["if_count_saved"] == "obj_wall"
        assert saved["if_coll_saved"] == "solid"


class TestIfCanPushObjectFieldIsADropdown:
    """2026-11-18: If can push's object field was a text box holding the
    placeholder "box"; it is now the project's object drop-down."""

    def test_lists_the_project_objects_and_starts_unset(self, round_tripped):
        saved = round_tripped["__value_blocks_saved"]
        assert saved["icp_is_dropdown"] is True
        assert {"obj_wall", "obj_ball"} <= set(saved["icp_options"])
        assert saved["icp_initial"] == ""

    def test_the_picked_object_is_what_gets_saved(self, round_tripped):
        assert round_tripped["__value_blocks_saved"]["icp_saved"] == "obj_wall"

    def test_an_old_saved_box_still_round_trips(self, round_tripped):
        params = _params(round_tripped, "if_can_push_saved_box")
        assert params["object_type"] == "box"
        assert params["then_action"] == "push_and_move"
        assert params["else_action"] == "stop_movement"


class TestSetVariableIsTheGeneratedBlock:
    """2026-11-19: the toolbox offers one Set Variable -- the generated block,
    with Scope and Relative (Pong adds 1 to a global score with it)."""

    def test_pongs_relative_global_score_survives_load_and_save(self, round_tripped):
        params = _params(round_tripped, "set_variable_global_relative")
        assert params["variable"] == "p2score"
        assert params["scope"] == "global"
        assert params["relative"] is True
        assert str(params["value"]) == "1"

    def test_a_typed_global_prefix_becomes_the_scope(self, round_tripped):
        params = round_tripped["__value_blocks_saved"]["setvar_prefixed"]
        assert params["variable"] == "p2score"
        assert params["scope"] == "global"

    def test_a_plain_name_keeps_the_chosen_scope(self, round_tripped):
        params = round_tripped["__value_blocks_saved"]["setvar_plain"]
        assert params["variable"] == "lives_left"
        assert params["scope"] == "global"
