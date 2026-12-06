"""The handout PDF generator's inline text clean-up
(scripts/generate_tutorial_handouts_pdf.py).

fpdf2's markdown mode understands only **bold** / __italic__, and the body
font (DejaVu Sans) has no emoji. Found 2026-12-06 rendering the maze_3 Blockly
course: *single-asterisk italics* printed with their asterisks, and the
toolbox's 📋 / 🧩 printed as an empty gap. Backtick code such as `8*` must not
be taken for an italic marker. A spaced "--" (every answer key's "For teachers
only -- do not hand out") was read as fpdf2's underline marker.
"""
import importlib.util
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def gen(monkeypatch):
    try:
        import fpdf  # noqa: F401
    except ImportError:                       # CI has no fpdf2 (a dev-tool dependency)
        stub = types.ModuleType("fpdf")
        stub.FPDF = type("FPDF", (), {})
        monkeypatch.setitem(sys.modules, "fpdf", stub)
    spec = importlib.util.spec_from_file_location(
        "pdf_generator_under_test", REPO / "scripts" / "generate_tutorial_handouts_pdf.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("src, expected", [
    ("Sixth lesson of *Maze 3 with Blockly* (sample **Maze**).",
     "Sixth lesson of __Maze 3 with Blockly__ (sample **Maze**)."),
    ("Voir *Labyrinthe 3, niveau par niveau*.", "Voir __Labyrinthe 3, niveau par niveau__."),
    ("change every `8*` into `16*`", "change every 8* into 16*"),
    ("X: `8*other.hspeed`, Y: `8*other.vspeed`", "X: 8*other.hspeed, Y: 8*other.vspeed"),
    ("**bold** and ***not italic***", "**bold** and ***not italic***"),
    ("* a bullet item", "* a bullet item"),
    ("2*3*4", "2*3*4"),
    ("For teachers only -- do not hand out", "For teachers only \u2013 do not hand out"),
    ("`a -- b`", "a -- b"),
])
def test_inline_markup(gen, src, expected):
    assert gen._inline_markup(src) == expected


# Every character of the test strings except the emoji.
FONT = {ord(c) for c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZé*_():"}


@pytest.mark.parametrize("src, expected", [
    ("the **📋 Event List** tab", "the **Event List** tab"),
    ("click the **🧩 Blockly** tab", "click the **Blockly** tab"),
    ("word 🧩 word", "word word"),
    ("(🧩 x)", "(x)"),
    ("plain text", "plain text"),
])
def test_drop_missing_glyphs(gen, src, expected):
    assert gen._drop_missing_glyphs(src, FONT) == expected
