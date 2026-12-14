"""W5: the block editor in the real page -- edit an object's blocks, save, and the project changes as on the
desktop; opening without editing changes nothing; an object the blocks cannot show is locked."""
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of, site  # noqa: F401  (site is a fixture)

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _open(page, site, zip_path):
    page.goto(site)
    page.set_input_files("#file", str(zip_path))
    page.wait_for_selector("#assets section[data-kind=objects]")


def _edit(page, name):
    page.locator("#assets section[data-kind=objects] li", has_text=name).get_by_role("button", name="Edit").first.click()
    page.wait_for_selector("#blocks iframe")
    frame = next(f for f in page.frames if "blockly_workspace" in f.url)
    frame.wait_for_function("window.pyBridge && typeof window.pyBridge.onBlocksChanged === 'function' && document.querySelector('.blocklySvg')", timeout=20000)
    page.wait_for_function("window.pygmWeb.editor !== null")
    return frame


def _saved(page, tmp_path, name="out.zip"):
    with page.expect_download() as dl:
        page.click("#save")
    out = tmp_path / name
    dl.value.save_as(str(out))
    with zipfile.ZipFile(out) as z:
        return {n: z.read(n) for n in z.namelist()}


def test_every_sample_object_opens_without_changing_anything(site, tmp_path):
    from playwright.sync_api import sync_playwright
    for sample in ("maze_1", "plateforme_3"):
        src = ROOT / "samples" / sample
        good = tmp_path / f"{sample}.zip"
        good.write_bytes(_zip_of(src))
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_context(accept_downloads=True).new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            _open(page, site, good)
            names = page.eval_on_selector_all("#assets section[data-kind=objects] .name", "els => els.map(e => e.textContent)")
            for name in names:
                _edit(page, name)
                page.wait_for_timeout(150)                        # let Blockly's asynchronous events arrive
                assert page.inner_text("#dirty") == "", f"{sample}/{name} was modified just by opening it"
            got = _saved(page, tmp_path)
            assert got == {f.relative_to(src).as_posix(): f.read_bytes() for f in src.rglob("*") if f.is_file()}
            assert errors == []
            browser.close()


def test_editing_a_block_changes_the_object_and_only_it(site, tmp_path):
    from playwright.sync_api import sync_playwright
    src = ROOT / "samples" / "maze_1"
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(src))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(accept_downloads=True).new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        _open(page, site, good)
        page.once("dialog", lambda d: d.accept("obj_new"))
        page.click("#assets section[data-kind=objects] h2 button")
        frame = _edit(page, "obj_new")
        # build "when created: set score 5" the way a student would, through Blockly's own model
        frame.evaluate("""() => {
            const ws = Blockly.getMainWorkspace();
            const ev = ws.newBlock('event_create'); ev.initSvg(); ev.render();
            const set = ws.newBlock('score_set'); set.initSvg(); set.render();
            ev.getInput('DO').connection.connect(set.previousConnection);
        }""")
        page.wait_for_function("document.getElementById('dirty').textContent === 'Unsaved changes'")
        got = _saved(page, tmp_path)
        body = json.loads(got["objects/obj_new.json"])
        actions = body["events"]["create"]["actions"]
        assert len(actions) == 1 and actions[0]["action"] == "set_score"
        assert "score_set" in body["blockly_workspace"]
        summary = json.loads(got["project.json"])["assets"]["objects"]["obj_new"]
        assert summary["events"] == {} and summary["blockly_workspace"] == body["blockly_workspace"]
        for name in got:                                          # the other objects are byte for byte unchanged
            if name.startswith("objects/") and name != "objects/obj_new.json":
                assert got[name] == (src / name).read_bytes(), name

        frame = _edit(page, "obj_new")                            # reopening keeps the saved layout and the lock is off
        assert frame.evaluate("Blockly.getMainWorkspace().getAllBlocks(false).length") == 2
        assert frame.evaluate("blocklyApi.isLocked()") is False
        assert errors == []
        browser.close()


def test_an_object_the_blocks_cannot_show_is_locked(site, tmp_path):
    from playwright.sync_api import sync_playwright
    src = ROOT / "samples" / "maze_1"
    obj = next((src / "objects").glob("*.json"))
    body = json.loads(obj.read_text(encoding="utf-8"))
    body["events"] = {"create": {"actions": [{"action": "not_a_real_action", "parameters": {"x": 1}}]}}
    body.pop("blockly_workspace", None)
    good = tmp_path / "p.zip"
    good.write_bytes(_zip_of(src, extra={f"objects/{obj.name}": json.dumps(body)}))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context(accept_downloads=True).new_page()
        _open(page, site, good)
        frame = _edit(page, obj.stem)
        assert frame.evaluate("blocklyApi.isLocked()") is True
        assert "not_a_real_action" in frame.inner_text("#lockMessageText")
        frame.evaluate("Blockly.getMainWorkspace().clear()")      # even if a change gets through, nothing is replaced
        page.wait_for_timeout(200)
        assert page.inner_text("#dirty") == ""
        got = _saved(page, tmp_path)
        assert json.loads(got[f"objects/{obj.name}"])["events"] == body["events"]
        browser.close()
