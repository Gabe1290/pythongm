"""Blockly blocks show and edit an action's "Applies to" (TODO.md, found 2026-12-06 with the maze_3 Blockly course).

An action that declares ``supports_applies_to`` (Change Instance; Destroy Instance has its own Self / Other / Object
blocks) saves GM's "Applies to" as ``target`` ('self' | 'other' | 'object') and ``target_object``. The Event List's
action dialog has always shown it; the generated Blockly block only carried it along invisibly, and a block taken
from the toolbox always applied to Self. Now the block has an "Applies to:" drop-down, and the object drop-down
appears when Object is chosen. Driven through the real page (blockly_workspace.html) in headless Chromium.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PAGE = ROOT / "editors" / "object_editor" / "blockly" / "blockly_workspace.html"


def _defs(language):
    from config.blockly_action_defs import build_action_defs
    return [d for d in build_action_defs(language) if d["name"] == "change_instance"]


# --- the definitions the desktop sends ------------------------------------------------------------

def test_the_definitions_say_which_actions_have_applies_to():
    from config.blockly_action_defs import build_action_defs
    defs = {d["name"]: d for d in build_action_defs("en")}
    assert defs["change_instance"]["supports_applies_to"] is True
    assert defs["destroy_instance"]["supports_applies_to"] is True
    assert defs["set_alarm"]["supports_applies_to"] is False


def test_the_web_editor_gets_the_same_flag():
    actions = {a["name"]: a for a in json.loads((ROOT / "web" / "data" / "actions.json").read_text(encoding="utf-8"))["actions"]}
    assert actions["change_instance"]["supports_applies_to"] is True


# --- the real page ------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            b = pw.chromium.launch()
        except Exception as exc:
            pytest.skip(f"no Chromium: {exc}")
        yield b
        b.close()


def _open(browser, language):
    pg = browser.new_page()
    pg.goto(PAGE.as_uri() + f"?lang={language}")
    pg.wait_for_function("window.blocklyApi && typeof blocklyApi.registerCustomBlocks === 'function'", timeout=20000)
    pg.evaluate("""(defs) => {
        blocklyApi.setAssetLists({objects: ['obj_bomb', 'obj_explosion', 'obj_plate']});
        blocklyApi.registerCustomBlocks(defs); }""", _defs(language))
    return pg


@pytest.fixture()
def page_en(browser):
    pg = _open(browser, "en")
    yield pg
    pg.close()


def _load(pg, parameters):
    """Loads one Change Instance action into a Create event; returns the block's id."""
    return pg.evaluate("""(params) => {
        blocklyApi.loadEvents({create: {actions: [{action: 'change_instance', parameters: params}]}});
        const b = Blockly.getMainWorkspace().getAllBlocks(false).find(x => x.type === 'custom_change_instance');
        return b.id; }""", parameters)


def _block(pg, block_id, script):
    return pg.evaluate("([id, script]) => { const b = Blockly.getMainWorkspace().getBlockById(id); return eval(script); }",
                       [block_id, script])


def _saved(pg):
    events = json.loads(pg.evaluate("blocklyApi.getCode()"))
    actions = events["create"]["actions"]
    assert len(actions) == 1 and actions[0]["action"] == "change_instance"
    return actions[0]["parameters"]


def test_a_saved_object_target_is_shown_and_saved_back(page_en):
    """maze_3's plate: Change Instance on Object obj_bomb."""
    bid = _load(page_en, {"object": "obj_explosion", "perform_events": True, "target": "object", "target_object": "obj_bomb"})
    assert _block(page_en, bid, "[b.getFieldValue('TARGET'), b.getFieldValue('TARGET_OBJECT'), b.getField('TARGET_OBJECT').isVisible()]") \
        == ["object", "obj_bomb", True]
    saved = _saved(page_en)
    assert (saved["target"], saved["target_object"], saved["object"]) == ("object", "obj_bomb", "obj_explosion")


def test_changing_it_on_the_block_is_saved(page_en):
    bid = _load(page_en, {"object": "obj_explosion", "perform_events": True, "target": "object", "target_object": "obj_bomb"})
    _block(page_en, bid, "b.setFieldValue('other', 'TARGET')")
    assert _block(page_en, bid, "b.getField('TARGET_OBJECT').isVisible()") is False      # no object to pick for Other
    saved = _saved(page_en)
    assert (saved["target"], saved["target_object"]) == ("other", "")
    _block(page_en, bid, "b.setFieldValue('self', 'TARGET')")
    saved = _saved(page_en)
    assert (saved["target"], saved["target_object"]) == ("self", "")                    # the field wins over the original
    _block(page_en, bid, "(b.setFieldValue('object', 'TARGET'), b.setFieldValue('obj_plate', 'TARGET_OBJECT'))")
    saved = _saved(page_en)
    assert (saved["target"], saved["target_object"]) == ("object", "obj_plate")


def test_an_action_without_a_target_saves_as_before(page_en):
    bid = _load(page_en, {"object": "obj_explosion", "perform_events": True})
    assert _block(page_en, bid, "[b.getFieldValue('TARGET'), b.getField('TARGET_OBJECT').isVisible()]") == ["self", False]
    saved = _saved(page_en)
    assert "target" not in saved and "target_object" not in saved                       # unchanged JSON
    _block(page_en, bid, "b.setFieldValue('other', 'TARGET')")
    assert _saved(page_en)["target"] == "other"


@pytest.mark.parametrize("stored", ["sel", "", None])
def test_old_spellings_of_self_load_as_self(page_en, stored):
    params = {"object": "obj_explosion", "perform_events": True, "target": stored}
    bid = _load(page_en, params)
    assert _block(page_en, bid, "b.getFieldValue('TARGET')") == "self"


def test_a_block_from_the_toolbox_offers_applies_to(page_en):
    got = page_en.evaluate("""() => { const ws = Blockly.getMainWorkspace(); ws.clear();
        const b = ws.newBlock('custom_change_instance'); b.initSvg(); b.render();
        const opts = b.getField('TARGET').getOptions().map(o => o[1]);
        return [b.getFieldValue('TARGET'), opts, b.getField('TARGET_OBJECT').isVisible(),
                b.getField('TARGET_OBJECT').getOptions().map(o => o[1])]; }""")
    assert got[0] == "self" and got[1] == ["self", "other", "object"] and got[2] is False
    assert {"obj_bomb", "obj_explosion", "obj_plate"} <= set(got[3])                # the project's objects


def test_an_object_the_project_no_longer_has_is_kept(page_en):
    bid = _load(page_en, {"object": "obj_explosion", "target": "object", "target_object": "obj_gone"})
    assert _block(page_en, bid, "b.getFieldValue('TARGET_OBJECT')") == "obj_gone"
    assert _saved(page_en)["target_object"] == "obj_gone"


def test_actions_without_applies_to_get_no_selector(browser):
    from config.blockly_action_defs import build_action_defs
    defs = [d for d in build_action_defs("en") if d["name"] == "jump_to_random"]
    pg = browser.new_page()
    try:
        pg.goto(PAGE.as_uri() + "?lang=en")
        pg.wait_for_function("window.blocklyApi && typeof blocklyApi.registerCustomBlocks === 'function'", timeout=20000)
        has = pg.evaluate("""(defs) => { blocklyApi.registerCustomBlocks(defs);
            const b = Blockly.getMainWorkspace().newBlock('custom_jump_to_random'); return b.getField('TARGET') !== null; }""", defs)
    finally:
        pg.close()
    assert has is False


@pytest.mark.parametrize("lang,label,options", [
    ("en", "Applies to:", ["Self", "Other", "Object"]),
    ("fr", "S'applique à:", ["Soi-même", "Autre", "Objet"]),
    ("de", "Gilt für:", ["Selbst", "Anderes", "Objekt"]),
    ("ru", "Применяется к:", ["Сам", "Другой", "Объект"]),
])
def test_the_selector_speaks_the_students_language(browser, lang, label, options):
    pg = _open(browser, lang)
    try:
        got = pg.evaluate("""() => { const ws = Blockly.getMainWorkspace(); ws.clear();
            const b = ws.newBlock('custom_change_instance'); b.initSvg(); b.render();
            const input = b.getInput('APPLIES_TO');
            return [input.fieldRow[0].getText(), b.getField('TARGET').getOptions().map(o => o[0])]; }""")
    finally:
        pg.close()
    assert got == [label, options]
