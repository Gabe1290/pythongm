"""The Draw Rectangle / Draw Circle blocks' colour must reach the screen (web editor audit, area 1).

The blocks save `color` ('#rrggbb' from the picker, or the block's default name `white`), but the desktop
runtime and the HTML5 engine only ever used the active draw colour (black), so every shape came out black.
The blocks also built `x2`/`y2` with `+` on values that can be expression strings ("global.score" + 100
became "global.score100"). Guard: the runtime, the HTML5 engine and the generator source.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame
pygame.init()

from runtime.action_executor import ActionExecutor


class _Inst:
    x = 0
    y = 0

    def __init__(self, draw_color=None):
        self._draw_queue = []
        if draw_color is not None:
            self.draw_color = draw_color


def _queued(action, params, inst=None):
    ex = ActionExecutor()
    inst = inst or _Inst()
    getattr(ex, f"execute_{action}_action")(inst, {"x": "1", "y": "1", "x1": "0", "y1": "0", "x2": "9", "y2": "9",
                                                   "radius": "5", **params})
    return inst._draw_queue[-1]["color"]


def test_picked_hex_colour_is_used_for_both_shapes():
    assert _queued("draw_rectangle", {"color": "#ff0000"}) == (255, 0, 0)
    assert _queued("draw_circle", {"color": "#00ff00"}) == (0, 255, 0)


def test_the_blocks_default_colour_name_is_white_not_black():
    assert _queued("draw_rectangle", {"color": "white"}) == (255, 255, 255)
    assert _queued("draw_circle", {"colour": "Blue"}) == (0, 0, 255)


def test_no_colour_keeps_the_active_draw_colour_then_black():
    assert _queued("draw_rectangle", {}) == (0, 0, 0)
    assert _queued("draw_circle", {"color": ""}, _Inst(draw_color=(1, 2, 3))) == (1, 2, 3)
    assert _queued("draw_rectangle", {"color": "no-such-colour"}, _Inst(draw_color=(4, 5, 6))) == (4, 5, 6)


def test_html5_engine_reads_the_colour_for_rectangle_and_circle():
    src = (ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    a = src.index("case 'draw_rectangle':\n            case 'draw_ellipse':")
    b = src.index("case 'draw_line':", a)
    assert src[a:b].count("(params.color || params.colour) || this.draw_color") == 2


def test_web_runtime_copy_has_the_same_fix():
    web = (ROOT / "web" / "data" / "runtime" / "engine.js").read_text(encoding="utf-8")
    assert web.count("(params.color || params.colour) || this.draw_color || game.draw_color || [0, 0, 0]") >= 3


def test_rectangle_corner_is_not_built_by_gluing_strings():
    src = (ROOT / "editors" / "object_editor" / "blockly" / "blockly_generators.js").read_text(encoding="utf-8")
    case = src[src.index("case 'draw_rectangle':"):src.index("case 'draw_circle':")]
    assert "addExpr(getInputValue(block, 'X', 0), getInputValue(block, 'WIDTH', 100))" in case
    assert "getInputValue(block, 'X', 0) + getInputValue" not in case
    fn = src[src.index("function addExpr"):src.index("function parseScopedVariable")]
    assert re.search(r"typeof a === 'number' && typeof b === 'number'", fn)
    web = (ROOT / "web" / "data" / "blockly" / "blockly_generators.js").read_text(encoding="utf-8")
    assert "addExpr(getInputValue(block, 'X', 0)" in web
