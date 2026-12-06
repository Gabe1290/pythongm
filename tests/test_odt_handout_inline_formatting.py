"""The ODT handout generator's inline formatting: **bold**, *italic*, `code`.

*Italic* was never converted, so every generated ODT showed the asterisks
(found 2026-12-06 on the maze_3 Blockly course; 1,569 italics in 138 ODTs).
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("odt_gen", ROOT / "scripts" / "generate_tutorial_handouts_odt.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


def test_italic():
    assert gen._inline("it says *when* something") == "it says <em>when</em> something"
    assert gen._inline("*Set Score* to 0") == "<em>Set Score</em> to 0"


def test_bold_and_italic_together():
    assert gen._inline("**Visible** and *Maze 3*") == "<strong>Visible</strong> and <em>Maze 3</em>"


def test_asterisks_inside_words_and_code_are_kept():
    assert gen._inline("speed 8*2 or 4*3") == "speed 8*2 or 4*3"
    assert gen._inline("`8*other.hspeed` then `16*`") == "<code>8*other.hspeed</code> then <code>16*</code>"
    assert gen._inline("a `*not italic*` code") == "a <code>*not italic*</code> code"


def test_escaping_still_applies():
    assert gen._inline("a < b & *c*") == "a &lt; b &amp; <em>c</em>"
    assert gen._inline("`<x>`") == "<code>&lt;x&gt;</code>"
