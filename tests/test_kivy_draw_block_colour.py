"""Kivy export: draw blocks use their own colour (web audit F5).

The web editor's Draw Rectangle / Draw Circle blocks (and a draw_text with a `color`) save a colour
('#rrggbb' from the picker, or the name `white`). The Kivy generator ignored it and always used the
active draw colour, so every shape on Android/iOS came out black. The colour is a literal, so it is
resolved at export time. No colour keeps the old behaviour.
"""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from export.Kivy import code_generator as cg  # noqa: E402
from export.Kivy.code_generator import ActionCodeGenerator  # noqa: E402

FALLBACK = "getattr(self, 'draw_color', None) or (0, 0, 0)"


def _gen(action_type, params):
    g = ActionCodeGenerator(base_indent=2)
    g.process_action({"action_type": action_type, "parameters": params}, "draw")
    src = g.get_code()
    compile("class _C:\n    def m(self, other=None):\n" + src + "\n", "<gen>", "exec")
    return src


@pytest.mark.parametrize("action, params", [
    ("draw_rectangle", {"x1": 0, "y1": 0, "x2": 9, "y2": 9}),
    ("draw_ellipse", {"x1": 0, "y1": 0, "x2": 9, "y2": 9}),
    ("draw_circle", {"x": 5, "y": 5, "radius": 4}),
    ("draw_text", {"text": "hi", "x": 1, "y": 1}),
])
def test_the_picked_colour_reaches_the_draw_queue(action, params):
    assert "color=(255, 0, 0)" in _gen(action, {**params, "color": "#ff0000"})
    assert "color=(255, 255, 255)" in _gen(action, {**params, "color": "white"})
    assert "color=(0, 0, 255)" in _gen(action, {**params, "colour": "Blue"})
    assert "color=(1, 2, 3)" in _gen(action, {**params, "color": [1, 2, 3]})


@pytest.mark.parametrize("action, params", [
    ("draw_rectangle", {"x1": 0, "y1": 0, "x2": 9, "y2": 9}),
    ("draw_circle", {"x": 5, "y": 5, "radius": 4}),
    ("draw_text", {"text": "hi", "x": 1, "y": 1}),
])
def test_no_or_unknown_colour_keeps_the_active_draw_colour(action, params):
    for color in (None, "", "no-such-colour", "#12", "global.tint"):
        extra = {} if color is None else {"color": color}
        assert f"color={FALLBACK}" in _gen(action, {**params, **extra}), color


def test_the_colour_table_matches_the_desktops():
    pytest.importorskip("pygame")
    from runtime.action_drawing import _NAMED_COLORS
    assert cg._NAMED_COLORS == _NAMED_COLORS
