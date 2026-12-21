"""W13 of docs/WEB_IDE_LITE_PLAN.md: the ways to host the web editor that docs/WEB_HOSTING.md describes.

- GitHub Pages: .github/workflows/web-pages.yml runs only when started by hand (publishing is the owner's
  decision) and publishes web/ without its tests (tools/web_offline.py decides which files); that exact folder works on its own.
- USB stick / any computer with Python: web/serve.py serves the editor on 127.0.0.1 with the right file types,
  even when the computer's own type table calls .js text/plain (the Windows registry trap).
- Opened straight from file:// the editor does not work -- the reason serve.py exists; pinned so the docs'
  claim stays true.
The browser parts run in headless Chromium and skip without Playwright.
"""
import importlib.util
import mimetypes
import re
import shutil
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
WORKFLOW = ROOT / ".github" / "workflows" / "web-pages.yml"

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "tools"))
from test_web_app_browser import _browser_ok  # noqa: E402
import web_offline  # noqa: E402

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _serve_module():
    spec = importlib.util.spec_from_file_location("pygm_web_serve", WEB / "serve.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _triggers(text):
    """The workflow's trigger names (top-level `on:` block), read without a YAML library."""
    block = re.search(r"^on:\s*\n((?:[ \t]+\S.*\n|\s*\n)+)", text, re.M)
    assert block, "no on: block"
    return set(re.findall(r"^  ([a-z_]+):", block.group(1), re.M))


def test_publishing_only_runs_when_started_by_hand():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert _triggers(text) == {"workflow_dispatch"}
    assert not re.search(r"^on:[ \t]*\S", text, re.M), "a one-line on: would hide a push trigger"
    assert "node --test" in text                                    # the web tests gate the publish
    assert "python3 tools/web_offline.py --site _site" in text     # the site = the offline list's files


def test_the_trigger_reader_sees_a_push_trigger():
    assert _triggers("on:\n  push:\n    branches: [main]\n  workflow_dispatch:\n\njobs:\n") == {"push", "workflow_dispatch"}
    for one_line in ("on: push\n", "on: [push, workflow_dispatch]\n"):
        assert re.search(r"^on:[ \t]*\S", one_line, re.M)


def _site(tmp_path):
    """The folder the Pages workflow publishes, made the way it makes it (tools/web_offline.py --site)."""
    return web_offline.copy_site(tmp_path / "_site")


@pytest.fixture()
def poisoned_js_type(monkeypatch):
    """What a Windows registry can do to Python's guesses: .js as text/plain."""
    mimetypes.init()
    monkeypatch.setitem(mimetypes.types_map, ".js", "text/plain")


def _start(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


def test_serve_sends_the_right_types_and_stays_on_this_computer(tmp_path, poisoned_js_type):
    import functools
    import http.server
    site = _site(tmp_path)
    plain = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(site)))
    try:                                                      # the trap is real: a plain server says text/plain
        with urllib.request.urlopen(_start(plain) + "/src/app.js") as r:
            assert r.headers["Content-Type"].startswith("text/plain")
    finally:
        plain.shutdown()
        plain.server_close()

    server = _serve_module().make_server(0, site)
    base = _start(server)
    try:
        assert server.server_address[0] == "127.0.0.1"
        for path, kind in [("/index.html", "text/html"), ("/src/app.js", "text/javascript"),
                           ("/data/actions.json", "application/json"), ("/data/runtime/engine.js", "text/javascript")]:
            with urllib.request.urlopen(base + path) as r:
                assert r.headers["Content-Type"].startswith(kind), (path, r.headers["Content-Type"])
                assert r.headers["Cache-Control"] == "no-cache"
    finally:
        server.shutdown()
        server.server_close()


def test_serve_as_a_script_prints_its_address_and_takes_another_port_when_busy(tmp_path):
    copy = tmp_path / "stick"                                     # the USB route: the whole web/ folder
    shutil.copytree(WEB, copy, ignore=shutil.ignore_patterns("__pycache__"))
    blocker = _serve_module().make_server(0, copy)                # its port is taken: the script must move on
    busy = blocker.server_address[1]
    proc = subprocess.Popen([sys.executable, str(copy / "serve.py"), "--no-browser", "--port", str(busy)],
                            stdout=subprocess.PIPE, text=True)
    try:
        line = proc.stdout.readline()
        m = re.search(r"http://127\.0\.0\.1:(\d+)/index\.html", line)
        assert m, line
        assert int(m.group(1)) != busy
        with urllib.request.urlopen(m.group(0)) as r:
            assert b"PyGameMaker" in r.read()
    finally:
        proc.terminate()
        proc.wait(timeout=10)
        blocker.server_close()


@needs_browser
def test_the_published_folder_works_through_serve(tmp_path, poisoned_js_type):
    """The Pages site folder, served by serve.py: the editor starts, makes a new project and plays it."""
    from playwright.sync_api import sync_playwright
    server = _serve_module().make_server(0, _site(tmp_path))
    base = _start(server)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(base + "/index.html")
            page.once("dialog", lambda d: d.accept("my_game"))
            page.click("#newProject")
            page.wait_for_function("window.pygmWeb.project !== null")
            page.click("#play")
            page.wait_for_selector("#game iframe")
            page.frame_locator("#game iframe").locator("canvas").first.wait_for()
            browser.close()
        assert errors == []
    finally:
        server.shutdown()
        server.server_close()


@needs_browser
def test_opening_index_html_from_disk_does_not_work(tmp_path):
    """The claim behind serve.py: from file:// the editor never starts (Chromium blocks its modules)."""
    from playwright.sync_api import sync_playwright
    site = _site(tmp_path)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto((site / "index.html").as_uri())
        page.wait_for_timeout(1500)
        started = page.evaluate("typeof window.pygmWeb !== 'undefined'")
        browser.close()
    assert not started
