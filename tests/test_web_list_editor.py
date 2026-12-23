"""W6: the event-list tab in the real page: build an object's behaviour without blocks, and keep both tabs honest."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401,E402  (site is a fixture)
from test_web_object_editor import _edit, _open, _saved  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _list(page, name):
    page.locator("#assets section[data-kind=objects] li", has_text=name).first.click()
    page.wait_for_function("window.pygmWeb.editor !== null")
    page.click("#tabList")
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'list'")


@pytest.fixture()
def browser_page():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(accept_downloads=True).new_page()
        page.errors = []
        page.on("pageerror", lambda e: page.errors.append(str(e)))
        yield page
        assert page.errors == []
        browser.close()


def test_listing_sample_objects_changes_nothing(site, tmp_path, browser_page):
    page = browser_page
    src = ROOT / "examples" / "plateforme_3"
    good = tmp_path / "p.zip"
    good.write_bytes(_zip_of(src))
    _open(page, site, good)
    for name in page.eval_on_selector_all("#assets section[data-kind=objects] .name", "els => els.map(e => e.textContent)"):
        _list(page, name)
    assert page.inner_text("#dirty") == ""
    assert _saved(page, tmp_path) == {f.relative_to(src).as_posix(): f.read_bytes() for f in src.rglob("*") if f.is_file()}


def test_build_events_and_actions_then_see_them_in_blocks_and_in_play(site, tmp_path, browser_page):
    page = browser_page
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    _open(page, site, good)
    page.once("dialog", lambda d: d.accept("obj_new"))
    page.click("#assets section[data-kind=objects] h2 button")
    _list(page, "obj_new")
    page.select_option(".addEvent", label="🎯 Create")
    create = ".listEditor section[data-event=create]"
    page.select_option(f"{create} > .actions > .addAction", value="set_score")
    page.fill(f"{create} [data-param=value] input", "5")
    page.press(f"{create} [data-param=value] input", "Tab")
    page.select_option(f"{create} > .actions > .addAction", value="if_next_room_exists")
    branch = f"{create} [data-action=if_next_room_exists] .branch"
    page.select_option(f"{branch} >> nth=0 >> .addAction", value="destroy_instance")
    page.click(f"{create} [data-action=if_next_room_exists] > .actionHead > button[title='Move up']")

    saved = _saved(page, tmp_path)
    actions = json.loads(saved["objects/obj_new.json"])["events"]["create"]["actions"]
    assert [a["action"] for a in actions] == ["if_next_room_exists", "set_score"]
    assert actions[1]["parameters"]["value"] == 5
    assert [a["action"] for a in actions[0]["parameters"]["then_actions"]] == ["destroy_instance"]

    page.click("#tabBlocks")
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'blocks'")
    frame = next(f for f in page.frames if "blockly_workspace" in f.url)
    assert frame.evaluate("blocklyApi.isLocked()") is False
    assert frame.evaluate("Blockly.getMainWorkspace().getAllBlocks(false).length") >= 3

    page.click("#play")
    page.wait_for_selector("#game iframe")


def test_an_event_removed_in_the_list_does_not_come_back_from_the_saved_blocks(site, tmp_path, browser_page):
    page = browser_page
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    _open(page, site, good)
    page.once("dialog", lambda d: d.accept("obj_new"))
    page.click("#assets section[data-kind=objects] h2 button")
    frame = _edit(page, "obj_new")
    frame.evaluate("""() => {
        const ws = Blockly.getMainWorkspace();
        for (const type of ['event_create', 'event_step']) { const b = ws.newBlock(type); b.initSvg(); b.render();
          const s = ws.newBlock('score_set'); s.initSvg(); s.render(); b.getInput('DO').connection.connect(s.previousConnection); }
    }""")
    page.wait_for_function("Object.keys(window.pygmWeb.project.assets().get('objects', 'obj_new').events).length === 2")
    page.click("#tabList")
    page.once("dialog", lambda d: d.accept())
    page.click(".listEditor section[data-event=step] > button")
    page.click("#tabBlocks")
    page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'blocks'")
    frame = next(f for f in page.frames if "blockly_workspace" in f.url)
    assert frame.evaluate("Blockly.getMainWorkspace().getAllBlocks(false).map(b => b.type).filter(t => t !== 'math_number').sort()") == ["event_create", "score_set"]
    body = json.loads(_saved(page, tmp_path)["objects/obj_new.json"])
    assert list(body["events"]) == ["create"]


def test_a_condition_changed_in_blocks_reads_as_a_condition(site, tmp_path, browser_page):
    """The read-only If Condition line says the condition ("key control pressed",
    "cheat_stage == 1"), not the stored settings as key = JSON (2026-12-23)."""
    page = browser_page
    src = ROOT / "examples" / "raycast_3"
    good = tmp_path / "p.zip"
    good.write_bytes(_zip_of(src))
    _open(page, site, good)
    _list(page, "obj_hud")
    lines = page.eval_on_selector_all("[data-action=if_condition] > p.muted", "els => els.map(e => e.textContent)")
    assert "Condition (change it in Blocks): key control pressed" in lines, lines
    assert "Condition (change it in Blocks): cheat_stage == 1" in lines, lines
    assert not any("condition_type" in s or '"' in s for s in lines), lines
    assert page.inner_text("#dirty") == ""
