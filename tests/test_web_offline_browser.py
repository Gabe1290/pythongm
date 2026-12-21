"""OF2 of docs/WEB_OFFLINE_PLAN.md: the service worker, in a real browser with the network really off.

The published site (made by tools/web_offline.py --site, as the Pages workflow makes it) is served under
/pythongm/ like GitHub Pages, by web/serve.py on a fresh port per test, so no cache or registration leaks between
tests. Load once online, switch the network off (context.set_offline), reload: the editor must open and work --
a new project, Play, Export, an object's blocks, a lesson, another language. Chromium and Firefox; an engine
that cannot start here is skipped with the reason.
"""
import importlib.util
import json
import re
import sys
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "tools"))
import web_offline  # noqa: E402
from test_web_app_browser import _zip_of  # noqa: E402
from test_web_browsers import _launch  # noqa: E402

ENGINES = ["chromium", "firefox"]


def _serve_module():
    spec = importlib.util.spec_from_file_location("pygm_web_serve_of2", WEB / "serve.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def pages_site(tmp_path):
    """(base URL of the editor under /pythongm/, the site folder); shut down afterwards."""
    root = tmp_path / "root"
    site = web_offline.copy_site(root / "pythongm")
    server = _serve_module().make_server(0, root)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/pythongm/", site
    server.shutdown()
    server.server_close()


@pytest.fixture(params=ENGINES)
def browser(request):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.skip("needs Playwright")
    with sync_playwright() as p:
        b, why = _launch(p, request.param)
        if b is None:
            pytest.skip(f"{request.param} cannot start here: {why}")
        yield b
        b.close()


def _listed():
    return json.loads((WEB / "data" / "offline.json").read_text(encoding="utf-8"))


def _wait_installed(page, timeout=60000):
    """Waits until the worker controls the page and its cache holds the whole list."""
    data = _listed()
    page.wait_for_function("navigator.serviceWorker.controller !== null", timeout=timeout)
    page.wait_for_function(
        "async ([name, n]) => (await caches.has(name)) && (await (await caches.open(name)).keys()).length === n",
        arg=[f"pygm-web-{data['version']}", len(data["files"]) + 1], timeout=timeout, polling=250)


def test_the_editor_works_offline_after_one_visit(browser, pages_site, tmp_path):
    base, _ = pages_site
    zip_path = tmp_path / "maze_1.zip"
    zip_path.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    ctx = browser.new_context(accept_downloads=True)
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base + "?sw=on&lang=en")
    page.wait_for_function("window.pygmWeb !== undefined")
    _wait_installed(page)

    ctx.set_offline(True)
    page.reload()
    page.wait_for_function("window.pygmWeb !== undefined")
    assert page.inner_text("#languageLabel") == "Language"
    assert page.evaluate("fetch('https://example.com/').then(() => 'reached', () => 'failed')") == "failed"
    assert page.evaluate("fetch('data/offline.json').then(() => 'reached', () => 'failed')") == "failed"   # not served from the cache

    page.on("dialog", lambda d: d.accept("offline_game"))         # the name prompt, then "replace it?"
    page.click("#newProject")
    page.wait_for_function("window.pygmWeb.project !== null")

    page.set_input_files("#file", str(zip_path))                  # Play: the runtime comes from the cache
    page.wait_for_function("window.pygmWeb.project && window.pygmWeb.project.name !== 'offline_game'")
    page.wait_for_selector("#assets section[data-kind=objects] li")
    page.click("#play")
    page.wait_for_selector("#game iframe")
    frame = next(f for f in page.frames if f != page.main_frame)   # the only iframe so far
    frame.wait_for_function("window.game && game.currentRoom", timeout=20000)
    page.click("#stop")

    with page.expect_download() as dl:                            # Export game
        page.click("#exportGame")
    out = tmp_path / "game.html"
    dl.value.save_as(str(out))
    assert "class Game" in out.read_text(encoding="utf-8") or "gameData" in out.read_text(encoding="utf-8")

    page.locator("#assets section[data-kind=objects] li").first.click()   # an object's blocks (the Blockly iframe)
    page.wait_for_selector("#blocks iframe")
    blockly = next(f for f in page.frames if "blockly_workspace" in f.url)
    blockly.wait_for_function("document.querySelector('.blocklySvg') && Blockly.getMainWorkspace()", timeout=20000)

    page.click("#lessons")                                        # a lesson, its page and its pictures
    lesson = page.frame_locator("#tutorial iframe")
    lesson.locator("h1, h2").first.wait_for()
    assert len(lesson.locator("body").inner_text()) > 100

    page.click("#menuButton")
    page.select_option("#language", "fr")                         # another language, never loaded online
    page.wait_for_function("document.getElementById('languageLabel').textContent === 'Langue'")
    page.reload()
    page.wait_for_function("window.pygmWeb !== undefined")
    assert page.inner_text("#languageLabel") == "Langue"
    assert errors == []
    ctx.close()


def test_a_missing_file_fails_the_install_and_the_editor_stays_online(browser, pages_site):
    base, site = pages_site
    (site / "data" / "tutorials" / "index.json").unlink()        # listed, but not on the server
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base + "?sw=on&lang=en")
    page.wait_for_function("window.pygmWeb !== undefined")
    state = page.evaluate("""async () => {
        const reg = await window.pygmWeb.worker;
        const w = reg.installing || reg.waiting || reg.active;
        if (w.state !== 'redundant') await new Promise((ok) => w.addEventListener('statechange', () => { if (w.state === 'redundant') ok(); }));
        return { state: w.state, caches: (await caches.keys()).filter((k) => k.startsWith('pygm-web-')) };
    }""")
    assert state == {"state": "redundant", "caches": []}         # no half version left behind
    assert page.evaluate("navigator.serviceWorker.controller") is None
    assert errors == []


def test_no_worker_on_this_computers_own_address_unless_asked(browser, pages_site):
    base, _ = pages_site
    page = browser.new_page()
    page.goto(base + "?lang=en")
    page.wait_for_function("window.pygmWeb !== undefined")
    assert page.evaluate("window.pygmWeb.worker") is None
    page.wait_for_timeout(500)
    assert page.evaluate("navigator.serviceWorker.getRegistrations().then((r) => r.length)") == 0
    cases = page.evaluate("""async () => {
        const { wantsWorker } = await import('./src/offline.js');
        return ['https://gabe1290.github.io/pythongm/', 'http://school.example/editor/index.html',
                'http://127.0.0.1:8000/index.html', 'http://localhost:8000/', 'http://[::1]:8000/',
                'http://127.0.0.1:8000/?sw=on', 'https://gabe1290.github.io/pythongm/?sw=off',
                'file:///home/x/web/index.html'].map(wantsWorker);
    }""")
    assert cases == [True, True, False, False, False, True, False, False]


# --- without a browser ---------------------------------------------------------------------------

def test_the_worker_carries_the_lists_version():
    assert web_offline.worker_version() == _listed()["version"]


def test_the_worker_is_published_but_not_listed():
    assert "sw.js" in web_offline.site_files()
    assert "sw.js" not in {f["path"] for f in _listed()["files"]}


def test_a_new_list_rewrites_the_workers_version(tmp_path):
    import shutil
    web = tmp_path / "web"
    shutil.copytree(WEB, web, ignore=shutil.ignore_patterns("__pycache__"))
    (web / "src" / "app.js").write_text("// changed\n", encoding="utf-8")
    assert web_offline.is_stale(web)
    web_offline.write(web)
    assert not web_offline.is_stale(web)
    assert web_offline.worker_version(web) == json.loads((web / "data" / "offline.json").read_text())["version"]
    text = (web / "sw.js").read_text(encoding="utf-8")
    assert text.replace(web_offline.worker_version(web), "") == (WEB / "sw.js").read_text(encoding="utf-8").replace(
        web_offline.worker_version(), "")                       # only the version line changed
    (web / "sw.js").write_text(text.replace(web_offline.worker_version(web), "0" * 16), encoding="utf-8")
    assert web_offline.is_stale(web)                             # a worker out of step is stale too


def test_the_game_page_loads_nothing_from_outside():
    """OF0: the sandboxed game iframe is not served by the worker, so offline it may load nothing by URL.
    Play builds it from data/runtime/template.html with engine and pako inline; Pyodide (Python games) is OF6."""
    template = (WEB / "data" / "runtime" / "template.html").read_text(encoding="utf-8")
    assert not re.search(r"""\b(?:src|href)\s*=\s*["'](?!data:|#)""", template), "the game page loads a file by URL"
    assert not re.search(r"<link\b[^>]*\brel\s*=\s*[\"']?stylesheet", template)
    play = (WEB / "src" / "play.js").read_text(encoding="utf-8")
    assert "srcdoc" in play and ".src =" not in play
