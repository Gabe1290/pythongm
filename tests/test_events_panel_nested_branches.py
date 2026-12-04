"""The object editor's Events list shows a question's nested then/else
actions: a "Then" / "Else" row under the question, its actions inside, to any
depth. Edit, Remove, Copy/Paste and Move up/down on a nested row act on that
nested action, never on a top-level one (the panel used to find an action
from its row's parent and position only, which a nested row would have
misled).
"""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6


def _act(name, **params):
    return {"action": name, "parameters": params}


EVENTS = {
    "collision_with_obj_person": {"actions": [
        _act("if_next_room_exists",
             then_actions=[_act("next_room", transition="0"), _act("set_score", value=5)],
             else_actions=[_act("if_previous_room_exists",
                                then_actions=[_act("previous_room")]),
                           _act("restart_game")]),
        _act("set_lives", value=3),
    ]},
    "keyboard_press": {"n": {"actions": [
        _act("if_next_room_exists", then_actions=[_act("next_room")]),
    ]}},
    "create": {"actions": [
        {"action": "if_condition", "parameters": {"condition": "x > 0"},
         "sub_actions": [_act("set_score", value=1)]},
        _act("test_variable", then_actions=[], else_actions=[]),
    ]},
}


@pytest.fixture(scope="module")
def _qapp():
    from PySide6.QtWidgets import QApplication
    yield QApplication.instance() or QApplication([])


@pytest.fixture
def panel(_qapp, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    from events.plugin_loader import load_all_plugins
    load_all_plugins()
    from editors.object_editor.events._panel import ObjectEventsPanel
    p = ObjectEventsPanel()
    p.load_events_data(copy.deepcopy(EVENTS))
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *a, **k: QMessageBox.Yes))
    return p


def _event(panel, name):
    tree = panel.events_tree
    for i in range(tree.topLevelItemCount()):
        if tree.topLevelItem(i).data(0, 0x0100) == name:
            return tree.topLevelItem(i)
    raise KeyError(name)


def _texts(item):
    return [item.child(i).text(0) for i in range(item.childCount())]


def _collision(panel):
    return panel.current_events_data["collision_with_obj_person"]["actions"]


def test_branches_are_shown_under_the_question_at_any_depth(panel):
    question = _event(panel, "collision_with_obj_person").child(0)
    assert [t.split(" ", 1)[1] for t in _texts(question)] == ["Then", "Else"]
    then_row, else_row = question.child(0), question.child(1)
    assert then_row.isExpanded() and else_row.isExpanded()
    assert [then_row.child(i).data(0, 0x0100)["action"] for i in range(2)] == ["next_room", "set_score"]
    inner = else_row.child(0)
    assert inner.data(0, 0x0100)["action"] == "if_previous_room_exists"
    assert inner.child(0).child(0).data(0, 0x0100)["action"] == "previous_room"
    # Keyboard sub-events too; sub_actions are the then branch; empty
    # branches add nothing.
    key_q = _event(panel, "keyboard_press").child(0).child(0)
    assert key_q.child(0).child(0).data(0, 0x0100)["action"] == "next_room"
    create = _event(panel, "create")
    assert create.child(0).child(0).child(0).data(0, 0x0100)["action"] == "set_score"
    assert create.child(1).childCount() == 0
    # The event still counts its own actions.
    assert _event(panel, "collision_with_obj_person").childCount() == 2


def test_edit_a_nested_action_changes_only_it(panel, monkeypatch):
    import editors.object_editor.events._action_crud as crud
    from PySide6.QtWidgets import QDialog

    class _Dialog:
        def __init__(self, *a, **k):
            pass

        def exec(self):
            return QDialog.Accepted

        def get_parameter_values(self):
            return {"value": 99}

    monkeypatch.setattr(crud, "create_action_dialog", _Dialog)
    score = _event(panel, "collision_with_obj_person").child(0).child(0).child(1)
    panel.edit_action(score)
    actions = _collision(panel)
    assert actions[0]["parameters"]["then_actions"][1]["parameters"] == {"value": 99}
    assert actions[1] == _act("set_lives", value=3)


def test_remove_a_deeply_nested_action(panel):
    inner = _event(panel, "collision_with_obj_person").child(0).child(1).child(0)
    panel.remove_action(inner.child(0).child(0))       # previous_room
    else_list = _collision(panel)[0]["parameters"]["else_actions"]
    assert else_list[0]["parameters"]["then_actions"] == []
    assert len(_collision(panel)) == 2 and len(else_list) == 2


def test_move_a_nested_action_stays_in_its_branch_and_selected(panel):
    then_row = _event(panel, "collision_with_obj_person").child(0).child(0)
    panel.events_tree.setCurrentItem(then_row.child(1))
    panel.move_action_up()
    then_list = _collision(panel)[0]["parameters"]["then_actions"]
    assert [a["action"] for a in then_list] == ["set_score", "next_room"]
    assert [a["action"] for a in _collision(panel)] == ["if_next_room_exists", "set_lives"]
    assert panel.events_tree.currentItem().data(0, 0x0100)["action"] == "set_score"
    panel.move_action_down()
    assert [a["action"] for a in then_list] == ["next_room", "set_score"]


def test_copy_and_paste_inside_a_branch(panel):
    question = _event(panel, "collision_with_obj_person").child(0)
    panel.copy_action(question.child(1).child(1))       # restart_game
    panel.paste_action_after(question.child(0).child(0))  # after next_room
    then_list = _collision(panel)[0]["parameters"]["then_actions"]
    assert [a["action"] for a in then_list] == ["next_room", "restart_game", "set_score"]
    question = _event(panel, "collision_with_obj_person").child(0)
    panel.paste_action_append(question.child(1))         # onto the Else row
    else_list = _collision(panel)[0]["parameters"]["else_actions"]
    assert [a["action"] for a in else_list] == ["if_previous_room_exists", "restart_game", "restart_game"]


def test_top_level_actions_still_work_as_before(panel):
    event = _event(panel, "collision_with_obj_person")
    panel.events_tree.setCurrentItem(event.child(1))
    panel.move_action_up()
    assert [a["action"] for a in _collision(panel)] == ["set_lives", "if_next_room_exists"]
    panel.remove_action(_event(panel, "collision_with_obj_person").child(0))
    assert [a["action"] for a in _collision(panel)] == ["if_next_room_exists"]
