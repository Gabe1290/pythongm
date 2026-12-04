#!/usr/bin/env python3
"""Nested then/else actions in the events tree.

A question can hold its actions inside itself (``then_actions`` /
``else_actions`` in its parameters, as Blockly and the action dialogs write
it; or ``sub_actions``, an older Blockly form the runtime reads as the then
branch). The tree shows each non-empty branch as a "Then" / "Else" row under
the question, with that branch's actions inside it.

A branch row carries ``BRANCH_ROLE`` = ``(where, key)``: ``where`` is
"parameters" or "action" (the dict holding the list), ``key`` the list's
name. Its ``Qt.UserRole`` stays empty, so the panel's event / sub-event /
action checks never mistake it for one of those.
"""

from PySide6.QtCore import Qt

BRANCH_ROLE = Qt.UserRole + 1


def nested_branches(action_data):
    """The branches to show for an action, in order, as (where, key, is_else).

    Mirrors the runtime: ``sub_actions`` is the then branch only when there
    are no ``then_actions`` (runtime/action_executor.py).
    """
    if not isinstance(action_data, dict):
        return []
    params = action_data.get("parameters")
    params = params if isinstance(params, dict) else {}
    out = []
    if _non_empty(params.get("then_actions")):
        out.append(("parameters", "then_actions", False))
    elif _non_empty(params.get("sub_actions")):
        out.append(("parameters", "sub_actions", False))
    elif _non_empty(action_data.get("sub_actions")):
        out.append(("action", "sub_actions", False))
    if _non_empty(params.get("else_actions")):
        out.append(("parameters", "else_actions", True))
    return out


def branch_list(action_data, where, key):
    """The real list behind a branch row, or None."""
    if not isinstance(action_data, dict):
        return None
    holder = action_data if where == "action" else action_data.get("parameters")
    if not isinstance(holder, dict):
        return None
    lst = holder.get(key)
    return lst if isinstance(lst, list) else None


def branch_of(item):
    """BRANCH_ROLE of *item* if it is a branch row, else None."""
    if item is None:
        return None
    value = item.data(0, BRANCH_ROLE)
    if isinstance(value, (list, tuple)) and len(value) == 2:
        return tuple(value)
    return None


def is_nested_action_item(item):
    """True for an action row inside a then/else branch."""
    return item is not None and branch_of(item.parent()) is not None


def _non_empty(value):
    return isinstance(value, list) and len(value) > 0
