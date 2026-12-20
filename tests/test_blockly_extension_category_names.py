"""An extension's own toolbox category ('Network', '3D View') shows in the IDE language,
and If Collision's *Against* is an object choice, not a text box holding the raw "any".

Both were English in a French Blockly toolbox: the page's category table only knows the
core groups, and *Against* was a string parameter, so the block showed its stored value.
The browser half needs Playwright + Chromium (dev box) and is skipped otherwise.
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html"


class _Page:
    def __init__(self):
        self.scripts = []

    def runJavaScript(self, script):
        self.scripts.append(script)


class _View:
    def __init__(self):
        self._page = _Page()

    def page(self):
        return self._page


class _Widget:
    def __init__(self):
        self.web_view = _View()


def _sent_names(language, categories):
    from editors.object_editor.blockly_widget import BlocklyWidget
    widget = _Widget()
    BlocklyWidget._push_category_names(widget, [{"category": c} for c in categories], language)
    (script,) = widget.web_view.page().scripts
    assert "blocklyApi.setCategoryNames(" in script
    return json.loads(script.split("setCategoryNames(", 1)[1].split(");", 1)[0])


def test_the_ide_sends_the_translated_extension_category_names():
    names = _sent_names("fr", ["Network", "3D View", "Control", "micro:bit"])
    assert names["Network"] == "Réseau"
    assert names["3D View"] == "Vue 3D"
    assert "micro:bit" not in names                     # untranslated names are not sent


def test_english_sends_nothing():
    assert _sent_names("en", ["Network", "3D View"]) == {}


def test_if_collision_against_is_an_object_choice():
    from events.action_types import ACTION_TYPES
    against = next(p for p in ACTION_TYPES["if_collision"].parameters if p.name == "object")
    assert against.param_type == "object"
    assert against.default_value == "any" and list(against.choices) == ["any", "solid"]


# ------------------------------------------------------------------ browser

NETWORK_ACTION = {"name": "probe_network", "display_name": "Sonde", "description": "",
                  "category": "Network", "icon": "", "parameters": []}
IF_COLLISION = {"name": "if_collision", "display_name": "Si collision", "description": "",
                "category": "Control", "icon": "", "parameters": [
                    {"name": "object", "display_name": "Contre", "param_type": "object",
                     "default_value": "any", "default_label": "n'importe lequel",
                     "choices": ["any", "solid"], "choice_labels": ["n'importe lequel", "solide"]}]}


@pytest.fixture(scope="module")
def page():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        pg = browser.new_page()
        pg.goto(PAGE.as_uri() + "?lang=fr")
        pg.wait_for_function("window.blocklyApi && typeof blocklyApi.reconfigureToolbox === 'function'", timeout=20000)
        yield pg
        browser.close()


def _toolbox_names(pg, names):
    return pg.evaluate("""([names, defs]) => {
        blocklyApi.setCategoryNames(names);
        blocklyApi.registerCustomBlocks(defs);
        blocklyApi.reconfigureToolbox({preset_name: 't', enabled_blocks: ['probe_network', 'if_collision'],
                                       enabled_categories: ['Network', 'Control']});
        return Blockly.getMainWorkspace().getToolbox().getToolboxItems()
            .filter(it => it.getName).map(it => it.getName()); }""", [names, [NETWORK_ACTION, IF_COLLISION]])


def test_the_toolbox_shows_the_sent_category_name(page):
    assert "Réseau" in _toolbox_names(page, {"Network": "Réseau"})


def test_without_a_sent_name_the_category_stays_as_it_is(page):
    assert "Network" in _toolbox_names(page, {})


def test_the_page_table_still_wins_for_core_groups(page):
    names = _toolbox_names(page, {"Network": "Réseau", "Control": "faux"})
    assert "Contrôle" in names and "faux" not in names


def test_if_collision_shows_the_translated_choice(page):
    text = page.evaluate("""() => { const ws = Blockly.getMainWorkspace(); ws.clear();
        const b = ws.newBlock('custom_if_collision'); b.initSvg(); b.render();
        return [b.getFieldValue('OBJECT'), b.getField('OBJECT').getText()]; }""")
    assert text == ["any", "n'importe lequel"]
