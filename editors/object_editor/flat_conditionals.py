"""Show GameMaker-style flat conditionals as real if/else blocks in Blockly.

Projects imported from GameMaker (and the classic action list) store a
question FLAT: the question guards only the next *unit*, and an optional
Else action guards the unit after that::

    if_next_room_exists
    next_room            <- runs only if the question was true
    else_action
    restart_game         <- runs only if it was false

(runtime/action_executor.py ``_execute_action_list_inner`` is the reference.)
Blockly only reads the NESTED form, where the question carries its branches in
``then_actions`` / ``else_actions``. Given a flat list, it drew an empty
"if ... then / else" block and stacked the guarded actions after it, so the
blocks said something the game does not do (examples/maze_1's goal).

``fold_events`` rewrites a copy of an object's events into the nested form
before Blockly draws it. It only folds the questions whose blocks have
then/else slots (FOLDABLE), and only when the result is exactly equivalent:
every branch must come out fully nested (no flat question, Else, Start/End
block or Repeat left inside it), because the room-test handlers run a branch
action by action, without the flat-list rules. Anything else stays flat, as
before. A folded question runs exactly the span it replaces, so folding a
unit never changes what an enclosing flat question guards.

Dependency-free (no Qt, no runtime import) like blockly_roundtrip.py;
tests/test_blockly_fold_flat_conditionals.py pins QUESTION_ACTIONS to the
runtime's own set and FOLDABLE to the Blockly loader.
"""
import copy
from typing import Any, List, Optional, Tuple

# Every action the runtime treats as a question (ActionExecutor._QUESTION_ACTIONS).
QUESTION_ACTIONS = frozenset({
    "check_empty", "check_room", "check_sound",
    "if_can_push", "if_collision", "if_collision_at", "if_condition",
    "if_next_room_exists", "if_object_exists", "if_on_grid",
    "if_previous_room_exists",
    "test_alignment", "test_chance", "test_expression", "test_health",
    "test_instance_count", "test_lives", "test_question", "test_score",
    "test_variable",
})
# Questions whose Blockly block has then (DO) and else (ELSE) slots.
FOLDABLE = frozenset({
    "if_next_room_exists", "if_previous_room_exists",
    "if_condition", "test_variable", "test_expression",
})
ELSE_NAMES = frozenset({"else_action", "else_block", "else"})
START_NAMES = frozenset({"start_block", "start"})
END_NAMES = frozenset({"end_block", "end"})
BRANCH_KEYS = ("then_actions", "else_actions")


def _name(action: Any) -> str:
    if not isinstance(action, dict):
        return ""
    return action.get("action") or action.get("type") or ""


def _is_nested(action: dict) -> bool:
    params = action.get("parameters") or {}
    return any(params.get(k) for k in BRANCH_KEYS) or bool(
        action.get("sub_actions") or params.get("sub_actions"))


def _is_clean(actions: List[Any]) -> bool:
    """True if a branch holds no flat-list construct (it can be run action by
    action and mean the same thing)."""
    for action in actions:
        name = _name(action)
        if name in ELSE_NAMES or name in START_NAMES or name in END_NAMES or name == "repeat":
            return False
        if name in QUESTION_ACTIONS and not _is_nested(action):
            return False
    return True


def _copy_nested(action: dict) -> dict:
    """An already-nested action, copied unchanged. Its branches are not
    folded: the room questions run a branch action by action, without the
    flat-list rules, so folding inside one would show something else than
    what runs."""
    return copy.deepcopy(action)


def _unit(actions: List[Any], i: int) -> Optional[Tuple[List[Any], int]]:
    """The unit starting at i, folded: (its actions, index after it), or None
    when it cannot be expressed as a clean nested branch."""
    if i >= len(actions):
        return None
    action = actions[i]
    name = _name(action)
    if name in ELSE_NAMES or name in END_NAMES or name == "repeat":
        return None
    if name in START_NAMES:
        depth, j = 1, i + 1
        while j < len(actions):
            n = _name(actions[j])
            if n in START_NAMES:
                depth += 1
            elif n in END_NAMES:
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if j >= len(actions):
            return None                       # no matching End block
        return fold_actions(actions[i + 1:j]), j + 1
    if name in QUESTION_ACTIONS:
        if _is_nested(action):
            return [_copy_nested(action)], i + 1
        # A flat question as a guarded unit (a chain, or else-if): the
        # runtime's Else then reads whichever question ran last, which a
        # nested form cannot express. Leave the whole thing flat.
        return None
    return [copy.deepcopy(action)], i + 1


def _fold_question(actions: List[Any], i: int) -> Optional[Tuple[dict, int]]:
    """Fold the flat FOLDABLE question at i with its unit (and Else unit)."""
    action = actions[i]
    if _name(action) not in FOLDABLE or _is_nested(action):
        return None
    if i > 0:
        prev = actions[i - 1]
        prev_name = _name(prev)
        # Guarded by a flat question, an Else or a Repeat: when the runtime
        # skips a question it also skips that question's unit, which a nested
        # question (one action) would turn into "skip the next action".
        if prev_name in ELSE_NAMES or prev_name == "repeat" or (
                prev_name in QUESTION_ACTIONS and not _is_nested(prev)):
            return None
    then_unit = _unit(actions, i + 1)
    if then_unit is None or not _is_clean(then_unit[0]):
        return None
    then_list, j = then_unit
    else_list: List[Any] = []
    if j < len(actions) and _name(actions[j]) in ELSE_NAMES:
        else_unit = _unit(actions, j + 1)
        if else_unit is None or not _is_clean(else_unit[0]):
            return None
        else_list, j = else_unit
    # The runtime remembers the last question's result until another question
    # runs or an End block resets it, and ANY later Else reads it -- not only
    # one right after the span. The nested form leaves that result unset, so
    # an Else ahead of the next reset point means: keep this question flat.
    # (A flat question that runs is a reset point; if it is folded itself,
    # its own look-ahead covers the rest of the list.)
    k = j
    while k < len(actions):
        name = _name(actions[k])
        if name in ELSE_NAMES:
            return None
        if name in END_NAMES:
            break
        if name in QUESTION_ACTIONS and not _is_nested(actions[k]):
            prev = _name(actions[k - 1]) if k > 0 else ""
            guarded = prev in ELSE_NAMES or prev == "repeat" or (
                prev in QUESTION_ACTIONS and not _is_nested(actions[k - 1]))
            if not guarded:
                break
        k += 1
    # Two empty branches read as a FLAT question to the runtime (it only runs
    # the nested form when a branch holds something), which would then guard
    # the next action. Keep such a question flat.
    if not then_list and not else_list:
        return None
    out = copy.deepcopy(action)
    params = out.get("parameters")
    if not isinstance(params, dict):
        params = {}
        out["parameters"] = params
    params["then_actions"] = then_list
    params["else_actions"] = else_list
    return out, j


def fold_actions(actions: Any) -> Any:
    """A folded copy of one action list (anything else is returned copied)."""
    if not isinstance(actions, list):
        return copy.deepcopy(actions)
    out: List[Any] = []
    i = 0
    while i < len(actions):
        action = actions[i]
        folded = _fold_question(actions, i)
        if folded is not None:
            out.append(folded[0])
            i = folded[1]
            continue
        if isinstance(action, dict) and _is_nested(action):
            out.append(_copy_nested(action))
        else:
            out.append(copy.deepcopy(action))
        i += 1
    return out


def fold_events(events: Any) -> Any:
    """A copy of an object's events with every action list folded.

    Walks the event tree (plain events, keyboard/mouse sub-events, collision
    events) and folds each ``actions`` list it finds.
    """
    if isinstance(events, dict):
        out = {}
        for key, value in events.items():
            if key == "actions" and isinstance(value, list):
                out[key] = fold_actions(value)
            else:
                out[key] = fold_events(value)
        return out
    if isinstance(events, list):
        return [fold_events(v) for v in events]
    return copy.deepcopy(events)
