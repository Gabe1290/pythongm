"""The Control drawer offers a Number block at the top too (students lose the one in a socket).

Browser test: needs Playwright + Chromium (dev box); skipped otherwise.
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html"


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
        pg.wait_for_function("window.blocklyApi && typeof blocklyApi.reconfigureToolbox === 'function'", timeout=20000)
        yield pg
        browser.close()


def _drawer(pg, enabled, categories, name):
    pg.evaluate("(p) => blocklyApi.reconfigureToolbox(p)",
                {"preset_name": "t", "enabled_blocks": enabled, "enabled_categories": categories})
    pg.wait_for_timeout(300)
    return pg.evaluate("""async (name) => { const ws = Blockly.getMainWorkspace(); const tb = ws.getToolbox();
        for (const it of tb.getToolboxItems()) { if (!it.isSelectable || !it.isSelectable()) continue;
            if (it.getName() !== name) continue; tb.setSelectedItem(it); await new Promise(r => setTimeout(r, 80));
            return ws.getFlyout().getWorkspace().getTopBlocks().map(b => b.type); } return null; }""", name)


def test_control_starts_with_a_number_block_when_operators_has_one(page):
    control = _drawer(page, ["set_alarm", "if_condition", "math_number"], ["Control", "Timing", "Values", "Math"], "Control")
    assert control[0] == "math_number" and "set_alarm" in control
    operators = _drawer(page, ["set_alarm", "if_condition", "math_number"], ["Control", "Timing", "Values", "Math"], "Operators")
    assert "math_number" in operators                      # still in its usual drawer


def test_the_number_block_is_in_both_drawers_for_a_minimal_preset(page):
    """Operators always carries the Number block, so Control always gets its copy."""
    control = _drawer(page, ["set_alarm", "if_condition"], ["Control", "Timing"], "Control")
    operators = _drawer(page, ["set_alarm", "if_condition"], ["Control", "Timing"], "Operators")
    assert control[0] == "math_number" and "math_number" in operators
