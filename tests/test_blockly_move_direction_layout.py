"""Blockly: the Move block (move_direction) draws its directions like a compass
-- a plain 3x3 grid of boxes (centre = stop) with the arrows around it:

         ↑
    ↖ □ □ □ ↗
    ← □ ✓ □ →
    ↙ □ □ □ ↘
         ↓

Blockly has no grid layout, so the alignment comes from fixed-size arrow
images and one spacer width (MOVE_DIRECTION_PAD). The browser tests render the
real workspace page in Chromium (dev box; skipped without Playwright) and pin
the geometry; the structural test always runs.
"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html"
HTML = PAGE.read_text(encoding="utf-8")


def _block_source():
    start = HTML.index("Blockly.Blocks['move_direction'] = {")
    return HTML[start:HTML.index("Blockly.Blocks['", start + 10)]


def test_arrows_sit_around_the_grid_not_between_the_boxes():
    src = _block_source()
    for name in ("DIR_TOP", "DIR_BOTTOM", "ARROW_U", "ARROW_D"):
        assert f"'{name}'" in src
    assert "\\u25A0" not in src                 # no ■ label in front of the centre box
    assert "appendDummyInput('DIR_LEGACY')" not in src   # no empty band under the grid


@pytest.fixture(scope="module")
def layout():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        pg = browser.new_page()
        pg.goto(PAGE.as_uri())
        pg.wait_for_function("typeof workspace !== 'undefined' && workspace", timeout=20000)
        rows = pg.evaluate("""() => {
            workspace.clear();
            const b = workspace.newBlock('move_direction'); b.initSvg(); b.render();
            const out = {};
            for (const input of b.inputList) {
                out[input.name || ('#' + Object.keys(out).length)] =
                    input.fieldRow.filter(f => f.isVisible()).map(f => {
                        const r = f.getSvgRoot().getBoundingClientRect();
                        return {name: f.name || '', x: r.x, y: r.y, w: r.width, h: r.height};
                    });
            }
            return out;
        }""")
        browser.close()
    return rows


def _cx(f):
    return f["x"] + f["w"] / 2


def test_up_and_down_arrows_are_centred_on_the_middle_column(layout):
    middle = [_cx(layout[f"DIR_ROW{r}"][2]) for r in range(3)]
    assert max(middle) - min(middle) < 0.5
    assert _cx(layout["DIR_TOP"][-1]) == pytest.approx(middle[0], abs=0.5)
    assert _cx(layout["DIR_BOTTOM"][-1]) == pytest.approx(middle[0], abs=0.5)
    assert layout["DIR_TOP"][-1]["name"] == "ARROW_U"
    assert layout["DIR_BOTTOM"][-1]["name"] == "ARROW_D"


def test_grid_columns_and_side_arrows_line_up(layout):
    rows = [layout[f"DIR_ROW{r}"] for r in range(3)]
    for col in range(5):                         # left arrow, three boxes, right arrow
        xs = [row[col]["x"] for row in rows]
        assert max(xs) - min(xs) < 0.5, col
    assert [f["name"] for f in rows[1][1:4]] == ["DIR_L", "DIR_STOP", "DIR_R"]


def test_no_gap_between_the_grid_and_the_angle_row(layout):
    bottom = layout["DIR_BOTTOM"][-1]
    angle = layout["DIR_EXPR"][0]
    row_step = layout["DIR_ROW2"][1]["y"] - layout["DIR_ROW1"][1]["y"]
    assert angle["y"] - (bottom["y"] + bottom["h"]) < row_step
