"""W1: the real page in a real browser -- open a zip, autosave draft, restore after a reload, save a zip,
refuse a newer-format project. Skipped where Playwright + Chromium are absent (CI runs the Node tests)."""
import functools
import http.server
import io
import json
import threading
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"


def _browser_ok():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch().close()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _zip_of(folder: Path, prefix="", extra=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if f.is_file() and f.relative_to(folder).as_posix() not in (extra or {}):
                z.writestr(prefix + f.relative_to(folder).as_posix(), f.read_bytes())
        for name, data in (extra or {}).items():
            z.writestr(name, data)
    return buf.getvalue()


@pytest.fixture()
def site():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(WEB))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    srv.shutdown()


def test_open_autosave_restore_save_and_refuse(site, tmp_path):
    from playwright.sync_api import sync_playwright
    src = ROOT / "examples" / "maze_1"
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(src, prefix="maze_1/"))              # inside a top-level folder, like a hand-made zip
    newer = tmp_path / "newer.zip"
    newer.write_bytes(_zip_of(src, extra={"project.json": json.dumps({"name": "Future", "format_version": "9.0"})}))
    bad = tmp_path / "bad.zip"
    bad.write_bytes(b"this is not a zip file at all")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(accept_downloads=True)
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("dialog", lambda d: d.accept())
        page.goto(site)
        assert page.inner_text("#summary") == "No project open yet."
        assert page.is_disabled("#save")

        page.set_input_files("#file", str(good))
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1')")
        summary = page.inner_text("#summary")
        assert "3 objects" in summary and "2 rooms" in summary
        assert page.is_enabled("#save")
        assert page.inner_text("#autosave") == "Autosave: on"

        with page.expect_download() as dl:
            page.click("#save")
        saved = tmp_path / "saved.zip"
        dl.value.save_as(str(saved))
        assert dl.value.suggested_filename == "maze_1.zip"
        with zipfile.ZipFile(saved) as z:
            assert z.testzip() is None
            got = {n: z.read(n) for n in z.namelist()}
        want = {f.relative_to(src).as_posix(): f.read_bytes() for f in src.rglob("*") if f.is_file()}
        assert got == want                                         # folder prefix removed, every byte kept

        page.set_input_files("#file", str(newer))                   # refused, current project untouched
        page.wait_for_function("document.getElementById('status').textContent.includes('newer version')")
        assert "newer version" in page.inner_text("#status")
        assert page.inner_text("#summary") == summary

        page.set_input_files("#file", str(bad))
        page.wait_for_function("document.getElementById('status').textContent.includes('could not be read')")
        assert page.inner_text("#summary") == summary

        page.reload()                                               # the draft of the good project is still there
        page.wait_for_selector("#recover:not([hidden])")
        assert "maze_1" in page.inner_text("#recoverText")
        page.click("#restore")
        page.wait_for_function("document.getElementById('summary').textContent.startsWith('maze_1')")
        assert page.inner_text("#dirty") == "Unsaved changes"
        assert page.is_hidden("#recover")

        page.reload()
        page.wait_for_selector("#recover:not([hidden])")
        page.click("#discard")
        page.wait_for_selector("#recover", state="hidden")             # the draft is cleared once the banner goes
        page.reload()
        page.wait_for_function("document.getElementById('summary').textContent === 'No project open yet.'")
        assert page.is_hidden("#recover")
        assert errors == []
        browser.close()


def test_asset_list_new_rename_delete(site, tmp_path):
    from playwright.sync_api import sync_playwright
    src = ROOT / "examples" / "maze_1"
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(src))
    answers = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context().new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        def on_dialog(d):
            if d.type == "prompt":
                d.accept(answers.pop(0))
            else:
                d.accept()
        page.on("dialog", on_dialog)
        page.goto(site)
        page.set_input_files("#file", str(good))
        page.wait_for_selector("#assets section[data-kind=objects]")
        before = page.eval_on_selector_all("#assets section[data-kind=rooms] .name", "els => els.map(e => e.textContent)")
        assert before

        answers.append("brand_new")                                   # New room
        page.click("#assets section[data-kind=rooms] h2 button")
        page.wait_for_function("document.querySelector('#assets section[data-kind=rooms]').textContent.includes('brand_new')")
        assert page.inner_text("#dirty") == "Unsaved changes"

        answers.append("bad/name")                                    # refused, message shown, list unchanged
        page.click("#assets section[data-kind=rooms] h2 button")
        page.wait_for_function("document.getElementById('status').dataset.kind === 'error'")
        assert "bad/name" not in page.inner_text("#assets")

        answers.append("renamed_room")                                # rename the new room
        page.locator("#assets section[data-kind=rooms] li").last.click(button="right")                # the tree's menu (U3)
        page.get_by_role("menuitem", name="Rename").click()
        page.wait_for_function("document.querySelector('#assets section[data-kind=rooms]').textContent.includes('renamed_room')")
        assert "brand_new" not in page.inner_text("#assets")

        page.locator("#assets section[data-kind=rooms] li").last.click(button="right")                # the tree's menu (U3)

        page.get_by_role("menuitem", name="Delete").click()
        page.wait_for_function("!document.querySelector('#assets section[data-kind=rooms]').textContent.includes('renamed_room')")
        after = page.eval_on_selector_all("#assets section[data-kind=rooms] .name", "els => els.map(e => e.textContent)")
        assert after == before
        assert errors == []
        browser.close()


def test_play_runs_the_game_sandboxed_and_reports_errors(site, tmp_path):
    from playwright.sync_api import sync_playwright
    good = tmp_path / "maze_1.zip"
    good.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_context().new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(site)
        assert page.is_disabled("#play")
        page.set_input_files("#file", str(good))
        page.wait_for_selector("#assets section[data-kind=objects]")
        page.click("#play")
        page.wait_for_selector("#game iframe")
        assert page.get_attribute("#game iframe", "sandbox") == "allow-scripts allow-modals"
        frame = next(f for f in page.frames if f != page.main_frame)
        frame.wait_for_function("window.game && game.currentRoom", timeout=20000)
        dialogs = []                                              # the game's own dialogs open (Show message, ...)
        page.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
        frame.evaluate("game.modalAlert('hello from the game')")
        assert dialogs == ["hello from the game"]

        shot = frame.locator("#gameCanvas").screenshot()          # something was drawn: more than one colour
        from PIL import Image
        img = Image.open(io.BytesIO(shot)).convert("RGB")
        assert len(set(img.resize((48, 48)).getdata())) > 3

        assert frame.evaluate("(() => { try { return typeof window.parent.document.title; } catch (e) { return 'blocked'; } })()") == "blocked"

        frame.evaluate("console.error('boom from the game <b>x</b>')")
        page.wait_for_selector("#console li[data-level=error]")
        assert page.inner_text("#console li") == "boom from the game <b>x</b>"   # text, not markup
        assert page.eval_on_selector("#console li", "e => e.children.length") == 0

        page.click("#stop")
        assert page.query_selector("#game iframe") is None and page.is_hidden("#stop")
        page.click("#play")                                       # again, then replaced by opening another project
        page.wait_for_selector("#game iframe")
        page.set_input_files("#file", str(good))
        page.wait_for_function("document.querySelector('#game iframe') === null")
        assert errors == []
        browser.close()
