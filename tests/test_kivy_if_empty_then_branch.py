"""Kivy export: an If whose THEN is empty and whose ELSE is not.

The desktop runtime and HTML5 treat an if_condition as branching whenever EITHER list has actions.
The Kivy code generator only looked at then_actions, so an empty THEN fell through to the flat
"guard the next action" path: the ELSE was dropped and a bare ``if ...:`` was left in the file -- an
IndentationError that broke the whole object module (found 2026-11-30 by raycast_8's lift, whose
"clear the flag when the player is NOT in the cabin" is exactly this shape).
"""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from export.Kivy.code_generator import ActionCodeGenerator  # noqa: E402


def _gen(actions, event_type="step"):
    g = ActionCodeGenerator(base_indent=0)
    for a in actions:
        g.process_action(a, event_type)
    return g.get_code()


def _if(expr, then, otherwise):
    return {"action": "if_condition",
            "parameters": {"condition_type": "expression", "expression": expr,
                           "then_actions": then, "else_actions": otherwise}}


def _set(name, value):
    return {"action": "set_variable",
            "parameters": {"variable": name, "value": str(value), "scope": "self"}}


def _run(code, **attrs):
    """Execute the generated lines as the body of a method on a minimal instance."""
    class Inst:
        def _cond(self, f):
            return bool(f())
    inst = Inst()
    for k, v in attrs.items():
        setattr(inst, k, v)
    src = "def body(self):\n" + "\n".join("    " + line for line in code.splitlines() or ["pass"])
    ns = {}
    exec(compile(src, "<generated>", "exec"), ns)
    ns["body"](inst)
    return inst


def test_an_empty_then_keeps_its_else_branch():
    code = _gen([_if("self.a == 1", [], [_set("b", 7)])])
    compile("def f(self):\n" + "\n".join("    " + line for line in code.splitlines()), "g", "exec")
    assert _run(code, a=0, b=0).b == 7          # condition false: the ELSE runs
    assert _run(code, a=1, b=0).b == 0          # condition true: nothing


def test_the_shape_nested_in_another_branch_compiles_and_runs():
    """raycast_8's exact shape: if idle: (if in cabin: nothing, else: clear the flag)."""
    code = _gen([_if("self.idle == 1", [_if("self.inside == 1", [], [_set("rode", 0)])], []),
                 _set("after", 1)])
    assert _run(code, idle=1, inside=0, rode=1, after=0).rode == 0
    assert _run(code, idle=1, inside=1, rode=1, after=0).rode == 1
    assert _run(code, idle=0, inside=0, rode=1, after=0).rode == 1
    # the action after the If is not swallowed as its guarded action
    assert _run(code, idle=0, inside=0, rode=1, after=0).after == 1


def test_an_if_with_both_lists_empty_still_guards_the_next_action():
    """Unchanged: a flat question (GM style) still guards the next action (H6)."""
    code = _gen([_if("self.a == 1", [], []), _set("b", 5), _set("c", 6)])
    ran = _run(code, a=0, b=0, c=0)
    assert ran.b == 0 and ran.c == 6
    ran = _run(code, a=1, b=0, c=0)
    assert ran.b == 5 and ran.c == 6
