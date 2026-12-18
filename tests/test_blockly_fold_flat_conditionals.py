#!/usr/bin/env python3
"""Blockly shows GameMaker-style flat conditionals as real if/else blocks
(editors/object_editor/flat_conditionals.py).

A flat list -- a question guarding the next action, an optional Else -- used
to appear in Blockly as an empty "if / then / else" block followed by the
guarded actions, so examples/maze_1's goal read as "always restart the game".
The Blockly loader now receives a folded copy in the nested form.

The fold must never change meaning: the fuzz test below runs random flat
lists AND their folded copies through the real runtime
(ActionExecutor._execute_action_list_inner) for every combination of question
outcomes and requires the same actions to run.
"""
import itertools
import random
import re
from pathlib import Path
from types import SimpleNamespace

from editors.object_editor.flat_conditionals import (
    FOLDABLE, QUESTION_ACTIONS, fold_actions, fold_events)

ROOT = Path(__file__).resolve().parent.parent


def A(name, **params):
    return {"action": name, "parameters": params}


def names(actions):
    return [a["action"] for a in actions]


# -- the bug: examples/maze_1's goal ---------------------------------------

def test_question_takes_the_next_action_and_the_else_branch():
    flat = [A("if_next_room_exists"), A("next_room"), A("else_action"), A("restart_game")]
    out = fold_actions(flat)
    assert names(out) == ["if_next_room_exists"]
    p = out[0]["parameters"]
    assert names(p["then_actions"]) == ["next_room"]
    assert names(p["else_actions"]) == ["restart_game"]


def test_without_else_only_the_next_action_is_guarded():
    flat = [A("if_next_room_exists"), A("next_room"), A("set_health"), A("restart_game")]
    out = fold_actions(flat)
    assert names(out) == ["if_next_room_exists", "set_health", "restart_game"]
    assert names(out[0]["parameters"]["then_actions"]) == ["next_room"]
    assert out[0]["parameters"]["else_actions"] == []


def test_a_block_group_becomes_the_whole_branch():
    flat = [A("test_variable", variable="x", value=1), A("start_block"), A("a1"), A("a2"),
            A("end_block"), A("else_action"), A("start_block"), A("b1"), A("end_block"), A("c")]
    out = fold_actions(flat)
    assert names(out) == ["test_variable", "c"]
    p = out[0]["parameters"]
    assert names(p["then_actions"]) == ["a1", "a2"]
    assert names(p["else_actions"]) == ["b1"]
    assert p["variable"] == "x"                     # own parameters kept


def test_the_input_is_not_modified():
    flat = [A("if_condition", condition="x > 1"), A("a")]
    before = repr(flat)
    fold_actions(flat)
    assert repr(flat) == before


def test_unfoldable_cases_stay_flat():
    # A question with no Blockly then/else slot.
    flat = [A("test_lives", value=0), A("a")]
    assert fold_actions(flat) == flat
    # A chain (the guarded unit is a flat question): the runtime's Else reads
    # whichever question ran last.
    flat = [A("if_condition"), A("test_variable"), A("a"), A("else_action"), A("b")]
    assert names(fold_actions(flat))[:2] == ["if_condition", "test_variable"]
    # Nothing to guard.
    assert fold_actions([A("if_condition")]) == [A("if_condition")]
    # A Start block with no End.
    flat = [A("if_condition"), A("start_block"), A("a")]
    assert fold_actions(flat) == flat


def test_already_nested_questions_are_left_alone():
    nested = [A("if_condition", then_actions=[A("test_variable"), A("a")], else_actions=[])]
    assert fold_actions(nested) == nested


def test_fold_events_walks_every_event_shape():
    events = {
        "collision_with_obj_person": {"actions": [A("if_next_room_exists"), A("next_room")],
                                      "target_object": "obj_person"},
        "keyboard_press": {"n": {"actions": [A("if_previous_room_exists"), A("previous_room")]}},
        "create": {"actions": [A("set_score", value=0)]},
    }
    out = fold_events(events)
    assert out["collision_with_obj_person"]["target_object"] == "obj_person"
    assert names(out["collision_with_obj_person"]["actions"]) == ["if_next_room_exists"]
    assert names(out["keyboard_press"]["n"]["actions"]) == ["if_previous_room_exists"]
    assert out["create"] == events["create"]


# -- the fold never changes what runs ------------------------------------

def _executor(outcomes, log):
    from runtime.action_executor import ActionExecutor
    ex = ActionExecutor()

    def record(inst, p):
        log.append(p["id"])

    def question(inst, p):
        return outcomes[p["q"]]

    def room_question(inst, p):
        # The real room-test kernel (it runs its branches action by action).
        return ex._dispatch_room_test(inst, p, outcomes[p["q"]], "test")

    ex.action_handlers["rec"] = record
    for name in ("if_condition", "test_variable", "test_expression", "test_lives"):
        ex.action_handlers[name] = question
    for name in ("if_next_room_exists", "if_previous_room_exists"):
        ex.action_handlers[name] = room_question
    for name in ("start_block", "end_block", "else_action"):
        ex.action_handlers.setdefault(name, lambda inst, p: None)
    return ex


def _run(actions, outcomes):
    log = []
    ex = _executor(outcomes, log)
    ex._execute_action_list_inner(SimpleNamespace(object_name="o"), actions)
    return log


QUESTIONS = ["if_next_room_exists", "if_previous_room_exists", "if_condition",
             "test_variable", "test_expression", "test_lives"]


def _random_list(rng, n_questions):
    tokens, q = [], 0
    for k in range(rng.randint(2, 9)):
        r = rng.random()
        if r < 0.35 and q < n_questions:
            tokens.append(A(rng.choice(QUESTIONS), q=q))
            q += 1
        elif r < 0.5:
            tokens.append(A("else_action"))
        elif r < 0.6:
            tokens.append(A("start_block"))
        elif r < 0.7:
            tokens.append(A("end_block"))
        else:
            tokens.append(A("rec", id=f"r{k}"))
    return tokens, q


def test_fold_is_equivalent_to_the_flat_list_in_the_real_runtime():
    rng = random.Random(20261204)
    folded_some = 0
    for _ in range(3000):
        flat, nq = _random_list(rng, 4)
        folded = fold_actions(flat)
        if folded != flat:
            folded_some += 1
        for combo in itertools.product([True, False], repeat=nq):
            outcomes = dict(enumerate(combo))
            assert _run(folded, outcomes) == _run(flat, outcomes), (flat, outcomes)
    assert folded_some > 300           # the generator really exercises the fold


def test_maze_1_goal_folds_to_what_the_game_does():
    import json
    obj = json.loads((ROOT / "examples/maze_1/objects/obj_goal.json").read_text(encoding="utf-8"))
    for where in (obj["events"]["collision_with_obj_person"],
                  obj["events"]["keyboard_press"]["n"], obj["events"]["keyboard_press"]["p"]):
        out = fold_actions(where["actions"])
        assert len(out) == 1, names(out)            # one if/else block, nothing after it
        p = out[0]["parameters"]
        assert names(p["then_actions"]) in (["next_room"], ["previous_room"])
        assert names(p["else_actions"]) == ["restart_game"]


# -- pins ----------------------------------------------------------------

def test_question_list_matches_the_runtime():
    from runtime.action_executor import ActionExecutor
    assert QUESTION_ACTIONS == ActionExecutor._QUESTION_ACTIONS


def test_every_foldable_question_has_then_and_else_slots_in_blockly():
    html = (ROOT / "editors/object_editor/blockly/blockly_workspace.html").read_text(encoding="utf-8")
    for action in FOLDABLE:
        block = re.search(r"'%s':\s*'([a-z_]+)'" % action, html)
        assert block, action
        case = html.index("case '%s':" % block.group(1))
        body = html[case:case + 3000]
        body = body[:body.index("break;")]
        assert "params.then_actions" in body and "'DO'" in body, action
        assert "params.else_actions" in body and "'ELSE'" in body, action


def test_the_blockly_widget_sends_the_folded_events():
    src = (ROOT / "editors/object_editor/blockly_widget.py").read_text(encoding="utf-8")
    body = src[src.index("    def load_events_data(self, events_data"):]
    body = body[:body.index("\n    def ", 10)]
    assert "shown = fold_events(events_data)" in body
    assert "json.dumps(shown)" in body
    assert "self._check_round_trip_safety(shown)" in body
