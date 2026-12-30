"""OF6 of docs/WEB_OFFLINE_PLAN.md: Python games without a connection.

The site is served under /pythongm/ like GitHub Pages, with data/pyodide/ filled from the desktop's Pyodide cache
(~/.pygamemaker/pyodide_cache/, the pinned files; the test is skipped where it is absent, e.g. on CI). The device
downloads the runtime once from the ☰ menu; then, with the network really off, match3_1 plays (its Create code
ran) and its exported file plays on its own. Without the download, Play says why Python is missing. A file that
does not match data/pyodide.json is refused and nothing is kept. Chromium and Firefox.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "tools"))
import web_pyodide  # noqa: E402
from test_web_app_browser import _zip_of  # noqa: E402
from test_web_offline_browser import WEB, _wait_installed, browser, pages_site  # noqa: E402,F401


@pytest.fixture()
def python_site(pages_site):
    base, site = pages_site
    try:
        web_pyodide.fill(site / web_pyodide.FOLDER, download=False)
    except FileNotFoundError as e:
        pytest.skip(f"needs the pinned Pyodide files in the desktop cache: {e}")
    return base, site


def _description():
    return json.loads((WEB / web_pyodide.DESCRIPTION).read_text(encoding="utf-8"))


def _open_editor(page, base):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base + "?sw=on&lang=en")
    page.wait_for_function("window.pygmWeb !== undefined")
    _wait_installed(page)
    return errors


def _play_match3(page, tmp_path):
    zip_path = tmp_path / "match3_1.zip"
    zip_path.write_bytes(_zip_of(ROOT / "examples" / "match3_1"))
    page.set_input_files("#file", str(zip_path))
    page.wait_for_function("window.pygmWeb.project !== null")
    page.click("#play")
    page.wait_for_selector("#game iframe")
    return next(f for f in page.frames if f != page.main_frame)


def test_python_games_work_offline_after_the_download(browser, python_site, tmp_path):
    base, _ = python_site
    ctx = browser.new_context(accept_downloads=True)
    page = ctx.new_page()
    errors = _open_editor(page, base)
    page.click("#menuButton")
    size = _description()["bytes"] / 1e6
    page.wait_for_selector("#pythonOffline", state="visible")
    assert page.inner_text("#pythonOffline") == f"Make Python games work offline ({size:.1f} MB)"
    page.click("#pythonOffline")
    page.wait_for_function("document.getElementById('pythonState').textContent === "
                           "'Python games work offline on this device.'", timeout=60000)
    assert page.is_hidden("#pythonOffline")
    page.click("#menuButton")

    ctx.set_offline(True)
    page.reload()
    page.wait_for_function("window.pygmWeb !== undefined")
    frame = _play_match3(page, tmp_path)
    frame.wait_for_function("window.game && game.python && (game.python.ready || game.pythonError)", timeout=60000)
    assert frame.evaluate("game.pythonError || null") is None
    frame.wait_for_function("game.currentRoom.instances.some((i) => i.ox === 112 && i.flash === 0)",
                            timeout=20000)                       # the Create code ran, in Python
    assert page.inner_text("#status") == ""
    page.click("#stop")

    with page.expect_download() as dl:                            # Export: the runtime goes inside the file
        page.click("#exportGame")
    out = tmp_path / "game.html"
    dl.value.save_as(str(out))
    html = out.read_text(encoding="utf-8")
    assert "__PYGM_EMBEDDED_PYODIDE_MARKER__" not in html and "const EMBEDDED_PYODIDE = {" in html
    assert "uses Python" not in page.inner_text("#status")
    game = ctx.new_page()                                         # the exported file plays on its own, offline
    game.goto(out.as_uri())
    game.wait_for_function("window.game && game.python && (game.python.ready || game.pythonError)", timeout=60000)
    assert game.evaluate("game.pythonError || null") is None
    game.wait_for_function("game.currentRoom.instances.some((i) => i.ox === 112)", timeout=20000)
    assert errors == []
    ctx.close()


def test_without_the_download_play_says_why(browser, python_site, tmp_path):
    base, _ = python_site
    ctx = browser.new_context(accept_downloads=True)
    page = ctx.new_page()
    errors = _open_editor(page, base)
    ctx.set_offline(True)
    frame = _play_match3(page, tmp_path)
    page.wait_for_function("document.getElementById('status').textContent !== ''")
    assert page.inner_text("#status").startswith("This game uses Python, which needs a connection here.")
    assert page.get_attribute("#status", "data-kind") == "warn"
    frame.wait_for_function("window.game && game.pythonError", timeout=30000)   # the game's own message too
    page.click("#stop")
    with page.expect_download():
        page.click("#exportGame")
    assert "the exported file loads it from the internet" in page.inner_text("#status")
    assert errors == []
    ctx.close()


def test_a_file_that_does_not_match_is_refused(browser, python_site):
    base, site = python_site
    lock = site / web_pyodide.FOLDER / "pyodide-lock.json"
    data = lock.read_bytes()
    lock.write_bytes(data[:-1] + (b" " if data[-1:] != b" " else b"\n"))   # same size, one byte changed
    page = browser.new_page()
    errors = _open_editor(page, base)
    page.click("#menuButton")
    page.click("#pythonOffline")
    page.wait_for_function("document.getElementById('pythonState').textContent.startsWith('Python could not')",
                           timeout=60000)
    assert "pyodide-lock.json: not the expected file" in page.inner_text("#pythonState")
    assert page.evaluate("caches.keys().then((k) => k.filter((n) => n.startsWith('pygm-pyodide-')))") == []
    assert page.is_visible("#pythonOffline")                     # it can be tried again
    assert errors == []


def test_the_web_and_the_desktop_agree_on_which_games_use_python(browser, pages_site):
    sys.path.insert(0, str(ROOT))
    from export.HTML5.html5_exporter import project_needs_python
    from test_web_app_browser import _zip_of as zip_of  # noqa: F401
    projects = {}
    for folder in sorted((ROOT / "examples").iterdir()):
        if (folder / "project.json").exists():
            data = json.loads((folder / "project.json").read_text(encoding="utf-8"))
            for obj_file in (folder / "objects").glob("*.json") if (folder / "objects").exists() else []:
                obj = json.loads(obj_file.read_text(encoding="utf-8"))
                data.setdefault("assets", {}).setdefault("objects", {})[obj.get("name", obj_file.stem)] = obj
            projects[folder.name] = data
    code = {"action": "execute_code", "parameters": {"code": "x = 1"}}
    made_up = {   # places no example uses yet
        "keyboard_sub_event": {"events": {"keyboard": {"space": {"actions": [code]}}}},
        "nested_then": {"events": {"step": {"actions": [{"action": "if_condition", "parameters": {"then_actions": [code]}}]}}},
        "nested_else": {"events": {"step": {"actions": [{"action": "if_condition", "parameters": {"else_actions": [code]}}]}}},
        "blockly_sub_actions": {"events": {"step": {"actions": [{"action": "repeat", "sub_actions": [code]}]}}},
        "action_type_key": {"events": {"create": {"actions": [{"action_type": "execute_code"}]}}},
        "execute_script": {"events": {"create": {"actions": [{"action": "execute_script", "parameters": {"script": "s"}}]}}},
        "no_python": {"events": {"create": {"actions": [{"action": "set_variable", "parameters": {}}]}}},
    }
    for name, obj in made_up.items():
        projects["made_up_" + name] = {"assets": {"objects": {"obj": obj}}}
    base, _ = pages_site
    page = browser.new_page()
    page.goto(base + "?lang=en")
    page.wait_for_function("window.pygmWeb !== undefined")
    web = page.evaluate("""async (projects) => {
        const { needsPython } = await import('./src/python_offline.js');
        return Object.fromEntries(Object.entries(projects).map(([k, v]) => [k, needsPython(v)]));
    }""", projects)
    desktop = {k: project_needs_python(v) for k, v in projects.items()}
    assert web == desktop
    assert {k for k, v in desktop.items() if v} >= {"match3_1", "match3_2", "match3_3"}
    assert desktop["made_up_keyboard_sub_event"] and not desktop["made_up_no_python"]
    assert desktop["made_up_execute_script"] and desktop["treasure"]   # a project script is Python too
