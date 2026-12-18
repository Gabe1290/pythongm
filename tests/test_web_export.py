"""W11 of docs/WEB_IDE_LITE_PLAN.md: "Export game" in the web editor downloads the same single .html file the
desktop's HTML5Exporter writes for the project, under the same file name, and that file plays on its own.
Runs in headless Chromium; skipped without Playwright."""
import json
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_bundle import (  # noqa: F401,E402  (site is a fixture)
    ROOT, _browser_ok, blob, python_export, same, site, skeleton, web_blob, zip_of)

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

NAMES = ["maze_1", "Level 1: Go", " Tom & <Jerry>?. ", "a/b\\c|d*e\"f", "...", "tab\there", "Été 2026 — jeu"]


@pytest.fixture(scope="module")
def browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def test_file_name_rule_is_the_desktop_one(browser, site):
    from export.HTML5.html5_exporter import _sanitize_filename
    page = browser.new_page()
    page.goto(site)
    web = page.evaluate("async (names) => { const { gameFileName } = await import('./src/play.js');"
                        " return names.map(gameFileName); }", NAMES)
    page.close()
    assert web == [f"{_sanitize_filename(n) or 'game'}.html" for n in NAMES]


def _renamed_copy(sample, name, tmp_path):
    folder = tmp_path / "project"
    shutil.copytree(ROOT / "examples" / sample, folder)
    pj = folder / "project.json"
    data = json.loads(pj.read_text(encoding="utf-8"))
    data["name"] = name
    pj.write_text(json.dumps(data), encoding="utf-8")
    return folder


def _export_in_page(browser, site, folder, tmp_path, language="en"):
    """Opens the project's zip in the editor, clicks Export game, returns (file name, html, status line)."""
    zip_path = tmp_path / "in.zip"
    zip_path.write_bytes(zip_of(folder))
    page = browser.new_page(accept_downloads=True)
    page.goto(f"{site}?lang={language}")
    page.set_input_files("#file", str(zip_path))
    page.wait_for_selector("#exportGame:not([disabled])")
    with page.expect_download() as dl:
        page.click("#exportGame")
    out = tmp_path / "web.html"
    dl.value.save_as(str(out))
    page.wait_for_function("document.getElementById('status').textContent.length > 0")
    status = page.inner_text("#status")
    page.close()
    return dl.value.suggested_filename, out.read_text(encoding="utf-8"), status


@pytest.mark.parametrize("sample,name", [("maze_1", None), ("plateforme_1", " Tom & <Jerry>: niveau 2. ")])
def test_export_equals_the_desktop_export(browser, site, sample, name, tmp_path, monkeypatch):
    folder = _renamed_copy(sample, name, tmp_path) if name else ROOT / "examples" / sample
    py_out = tmp_path / "py"
    py_html = python_export(folder, py_out, monkeypatch)
    py_file = next(py_out.glob("*.html")).name

    file_name, html, status = _export_in_page(browser, site, folder, tmp_path)
    assert file_name == py_file
    assert file_name in status
    same(blob(py_html, "gameData"), web_blob(html, "gameData"))
    assert blob(py_html, "spritesData") == web_blob(html, "spritesData")
    assert blob(py_html, "soundsData") == web_blob(html, "soundsData")
    assert skeleton(py_html) == skeleton(html)           # title, canvas, engine, pako, touch buttons: byte for byte
    assert "pygmConsole" not in html                      # Play's console reporter stays out of the exported game


def test_the_exported_file_plays_on_its_own(browser, site, tmp_path):
    file_name, html, status = _export_in_page(browser, site, ROOT / "examples" / "maze_1", tmp_path, language="fr")
    assert file_name == "maze_1.html"
    assert "maze_1.html" in status and "navigateur" in status       # the message is in the interface language
    game = tmp_path / file_name
    game.write_text(html, encoding="utf-8")
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(game.as_uri())                                         # straight from disk, no server
    page.wait_for_timeout(1500)
    drawn = page.evaluate("""() => { const c = document.querySelector('canvas');
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        const seen = new Set(); for (let i = 0; i < d.length; i += 4 * 97) seen.add(d[i] + ',' + d[i+1] + ',' + d[i+2]);
        return seen.size; }""")
    page.close()
    assert not errors, errors
    assert drawn > 3, "the canvas stayed blank"
