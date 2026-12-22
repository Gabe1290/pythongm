"""The desktop's HTML5 export with Python embedded really starts Python, offline, in a real browser.

Until 2026-12-22 it never did: engine.js answers Pyodide's request for pyodide.asm.wasm from the page, but it only
recognised a string or a Request, and Pyodide passes a URL object -- so the wasm went to the network and, offline,
Python never started (and no error was shown). The only test was tests/test_html5_offline_pyodide_js_execution.py,
which runs a fake bundle under Node, where the call is a string. Found by docs/WEB_OFFLINE_PLAN.md OF6.

Exports match3_1 with offline_pyodide, opens the file in headless Chromium with the network off, and waits for
Python and for the Create code's variables. Skipped where the pinned Pyodide files are not in the desktop cache
(the exporter would otherwise download them).
"""
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).parent))


def test_an_offline_export_starts_python_with_the_network_off(tmp_path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.skip("needs Playwright")
    from export.HTML5.pyodide_bundle import is_cached
    if not is_cached():
        pytest.skip("needs the pinned Pyodide files in ~/.pygamemaker/pyodide_cache/")
    from export.HTML5.html5_exporter import HTML5Exporter
    from test_web_browsers import _launch
    assert HTML5Exporter().export(REPO_ROOT / "examples" / "match3_1", tmp_path, {"offline_pyodide": True})
    page_file = tmp_path / "Match3Game.html"
    assert "const EMBEDDED_PYODIDE = {" in page_file.read_text(encoding="utf-8")
    with sync_playwright() as p:
        browser, why = _launch(p, "chromium")
        if browser is None:
            pytest.skip(f"chromium cannot start here: {why}")
        ctx = browser.new_context()
        ctx.set_offline(True)
        page = ctx.new_page()
        errors, outside = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: outside.append(r.url) if r.url.startswith("http") else None)
        page.goto(page_file.as_uri())
        page.wait_for_function("window.game && game.python && (game.python.ready || game.pythonError)", timeout=60000)
        assert page.evaluate("game.pythonError || null") is None
        page.wait_for_function("game.currentRoom.instances.some((i) => i.ox === 112 && i.flash === 0)", timeout=20000)
        assert outside == []                                         # nothing was asked of any network
        assert errors == []
        browser.close()


def test_the_wasm_answer_reads_any_kind_of_address():
    engine = (REPO_ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")
    assert "typeof input === 'string' ? input : (input && input.url) || ''" not in engine
    assert "indexURL: 'https://pygm-embedded.invalid/pyodide/'" in engine    # srcdoc pages have no address
