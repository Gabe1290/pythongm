"""Regression test: exported Kivy conditions must resolve bare instance
variable names (vspeed, y, x, custom vars) to self.<name>.

User-reported (2026-06-26): an exported platformer crashed every frame with

    File ".../objects/obj_pingus.py", line 107, in on_collision_obj_monstre
      if vspeed > 0 and y < other.y+8:
    NameError: name 'vspeed' is not defined

The IDE runtime evaluates such conditions via _eval_bool_expression, whose
namespace is seeded with the instance's attributes (x, y, hspeed, vspeed,
custom vars) — so bare names resolve there. The Kivy code generator emitted
the author expression verbatim into an `if`, where those names are unbound.

The generator now rewrites bare instance/custom names to self.<name>
(vspeed in GameMaker sign, matching the test_variable conditional), while
leaving already-qualified names (self.x, other.y), the runtime callables
(abs/min/max/round), and the game-global names the export can't map
(score/lives/health/room_*) untouched.
"""

import ast
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


def _R(expr):
    from export.Kivy.code_generator import _resolve_instance_names
    return _resolve_instance_names(expr)


def _equiv(a, b):
    """Compare two expressions by AST so spacing/paren differences don't matter."""
    return ast.dump(ast.parse(a, mode="eval")) == ast.dump(ast.parse(b, mode="eval"))


def test_reported_crash_expression_resolves():
    # vspeed AND y are read in the author's (GameMaker) space: vspeed sign-flipped, y converted
    # from Kivy's y-up through _gm_y() -- for `self`, bare names and `other` alike.
    assert _equiv(_R("vspeed > 0 and y < other.y+8"),
                  "-(self.vspeed) > 0 and self._gm_y() < other._gm_y() + 8")


def test_bare_instance_vars_get_self_prefix():
    assert _equiv(_R("x > 100"), "self._gm_x() > 100")          # the author's x: the origin point (K4)
    assert _equiv(_R("hspeed != 0 or speed > 2"),
                  "self.hspeed != 0 or self.speed > 2")


def test_custom_instance_variable_resolves():
    assert _equiv(_R("my_counter >= 3"), "self.my_counter >= 3")


def test_already_qualified_names_untouched():
    assert _equiv(_R("self.vspeed > 0 and self.y < other.y"),
                  "self.vspeed > 0 and self._gm_y() < other._gm_y()")


def test_other_partner_attributes_untouched():
    assert _equiv(_R("other.vspeed < 0"), "other.vspeed < 0")


def test_runtime_callables_preserved():
    assert _equiv(_R("abs(hspeed) > 4"), "abs(self.hspeed) > 4")


def test_game_globals_map_to_export_equivalents():
    # score/lives/health route through main's getters (lazy import); room
    # dimensions read the scene widget's size. NOT a bare self.score.
    assert _equiv(_R("score > 100"), "__import__('main').get_score() > 100")
    assert _equiv(_R("lives <= 0"), "__import__('main').get_lives() <= 0")
    assert _equiv(_R("health < 25"), "__import__('main').get_health() < 25")
    assert _equiv(_R("room_width - 32"), "self.scene.width - 32")
    assert _equiv(_R("room_height"), "self.scene.height")


def test_globals_and_instance_vars_mix():
    # A condition can reference both an instance var and a game global.
    assert _equiv(_R("x > room_width"), "self._gm_x() > self.scene.width")


def test_malformed_expression_returned_unchanged():
    assert _R("this is not python )(") == "this is not python )("


def test_codegen_emits_resolved_condition():
    """End-to-end: a test_expression action emits a self-qualified `if`."""
    from export.Kivy.code_generator import ActionCodeGenerator

    gen = ActionCodeGenerator(base_indent=2)
    gen.process_action(
        {"action_type": "test_expression",
         "parameters": {"expression": "vspeed > 0 and y < other.y+8"}},
        "collision_obj_monstre",
    )
    out = gen.get_code()
    assert "vspeed > 0 and y <" not in out, "bare names leaked into export"
    assert "self.vspeed" in out
    # y is the author's y-DOWN space, converted from Kivy's y-up (2026-11-20): a bare `y` and
    # `other.y` are both read through _gm_y(), so the comparison means what it does on desktop
    assert "self._gm_y()" in out and "other._gm_y()" in out
    assert "self.y <" not in out and "other.y" not in out.replace("_gm_y", "")
