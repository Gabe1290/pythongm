"""A colour parameter in a Blockly action block opens the colour dialog, not a text box.

Desktop: the block field calls pyBridge.pickColor, which opens the sprite editor's QColorDialog.
Without that bridge (web editor, plain browser) the browser's colour picker is used. Either way
the stored value is the plain "#RRGGBB" text. Browser tests need Playwright + Chromium (dev box).
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html"


def test_generated_blocks_use_the_colour_field_for_colour_parameters():
    html = PAGE.read_text(encoding="utf-8")
    assert "param.param_type === 'color'" in html and "createColorField(" in html
    assert "window.pyBridge.pickColor" in html


def test_pick_color_slot_returns_the_chosen_hex_or_empty(monkeypatch):
    from PySide6.QtGui import QColor
    from PySide6.QtWidgets import QApplication, QColorDialog
    from editors.object_editor.blockly_widget import BlocklyBridge
    app = QApplication.instance() or QApplication([])
    seen = {}

    def fake(initial, parent, title):
        seen["initial"] = initial.name()
        return QColor("#12ab34")

    monkeypatch.setattr(QColorDialog, "getColor", staticmethod(fake))
    assert BlocklyBridge().pickColor("#ff0000") == "#12AB34"
    assert seen["initial"] == "#ff0000"
    monkeypatch.setattr(QColorDialog, "getColor", staticmethod(lambda *a: QColor()))
    assert BlocklyBridge().pickColor("#ff0000") == ""
    BlocklyBridge().pickColor("not a colour")      # an unreadable value must not raise


@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        pg = browser.new_page()
        pg.goto(PAGE.as_uri())
        pg.wait_for_function("typeof workspace !== 'undefined' && workspace", timeout=20000)
        pg.evaluate("""() => blocklyApi.registerCustomBlocks([{name: 'set_draw_color', display_name: 'Set Draw Color',
            description: '', category: 'Drawing', icon: '🎨',
            parameters: [{name: 'color', display_name: 'Color', param_type: 'color', default_value: '#FFFFFF'}]}])""")
        yield pg
        browser.close()


def _block(pg):
    return pg.evaluate("""() => { workspace.clear(); const b = workspace.newBlock('custom_set_draw_color');
        b.initSvg(); b.render(); return b.id; }""")


def test_the_field_is_painted_with_its_colour(page):
    bid = _block(page)
    fill = page.evaluate("""(id) => { const f = workspace.getBlockById(id).getField('COLOR');
        f.setValue('#336699'); return [f.getValue(), f.borderRect_.style.fill]; }""", bid)
    assert fill[0] == "#336699" and fill[1]


def test_clicking_it_uses_the_qt_bridge_when_there_is_one(page):
    bid = _block(page)
    got = page.evaluate("""(id) => { const f = workspace.getBlockById(id).getField('COLOR');
        const saved = window.pyBridge; const asked = [];
        window.pyBridge = {pickColor: (cur, cb) => { asked.push(cur); cb('#00ff80'); }};
        f.showEditor_(); window.pyBridge = saved;
        return [asked, f.getValue()]; }""", bid)
    assert got == [["#FFFFFF"], "#00FF80"]


def test_cancelling_keeps_the_colour(page):
    bid = _block(page)
    value = page.evaluate("""(id) => { const f = workspace.getBlockById(id).getField('COLOR');
        const saved = window.pyBridge; window.pyBridge = {pickColor: (cur, cb) => cb('')};
        f.showEditor_(); window.pyBridge = saved; return f.getValue(); }""", bid)
    assert value == "#FFFFFF"


def test_without_the_bridge_the_browser_picker_is_used(page):
    bid = _block(page)
    page.evaluate("""(id) => { window.pyBridge = {onBlocksChanged: () => {}};
        workspace.getBlockById(id).getField('COLOR').showEditor_(); }""", bid)
    assert page.evaluate("() => !!document.querySelector('input[type=color]')")


def test_loading_a_colour_block_before_it_is_rendered_does_not_break(page):
    """A block built from saved events has no SVG yet when its value is set (regression: the
    swatch painter threw and the whole block was dropped from the workspace)."""
    got = page.evaluate("""() => { workspace.clear();
        blocklyApi.loadEvents({draw: {actions: [{action: 'set_draw_color', parameters: {color: '#ffffff'}}]}});
        return JSON.parse(blocklyApi.getCode()); }""")
    assert got["draw"]["actions"][0] == {"action": "set_draw_color", "parameters": {"color": "#ffffff"}}


@pytest.mark.parametrize("action,params", [
    ("draw_rectangle", {"x1": 10, "y1": 20, "x2": 60, "y2": 90, "color": "#00ff80"}),
    ("draw_circle", {"x": 5, "y": 6, "radius": 7, "color": "#123456"}),
])
def test_draw_rectangle_and_circle_use_the_colour_picker_and_save_the_same_text(page, action, params):
    got = page.evaluate("""([action, params]) => { workspace.clear();
        blocklyApi.loadEvents({draw: {actions: [{action, parameters: params}]}});
        const b = workspace.getAllBlocks(false).find(x => x.type === action);
        const kid = b.getInputTargetBlock('COLOR');
        return [kid.type, JSON.parse(blocklyApi.getCode()).draw.actions[0].parameters.color]; }""", [action, params])
    assert got == ["pygm_color", params["color"]]


def test_a_colour_name_or_expression_still_loads_as_text_and_is_saved_unchanged(page):
    got = page.evaluate("""() => { workspace.clear();
        blocklyApi.loadEvents({draw: {actions: [{action: 'draw_circle', parameters: {x: 1, y: 2, radius: 3, color: 'white'}}]}});
        const b = workspace.getAllBlocks(false).find(x => x.type === 'draw_circle');
        return [b.getInputTargetBlock('COLOR').type, JSON.parse(blocklyApi.getCode()).draw.actions[0].parameters.color]; }""")
    assert got == ["text", "white"]
