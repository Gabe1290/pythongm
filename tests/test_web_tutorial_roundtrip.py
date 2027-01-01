"""W12 of docs/WEB_IDE_LITE_PLAN.md, acceptance: every reference project of tutorials 2-4 (each phase,
tools/tutorial_reference_projects.py) opens in the web editor, plays with no error, opens in every editor
(each object in Blocks -- not locked -- and in List, each room, each sprite), and saves back to a project the
desktop IDE opens unchanged: tools/compare_projects.py finds no difference in the files beyond key order and
whitespace, and none in what the desktop loader builds from them.

Tutorial 1 has no reference builder; tests/test_web_tutorials.py follows it from an empty project instead.
Runs in headless Chromium; skipped without Playwright. tests/test_web_browsers.py runs a shorter smoke in
Firefox and WebKit."""
import importlib.util
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of  # noqa: E402
from test_web_bundle import site  # noqa: F401,E402  (a module-scoped fixture)
from test_web_object_editor import _saved  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


trp = _load("tutorial_reference_projects", ROOT / "tools" / "tutorial_reference_projects.py")
compare_projects = _load("compare_projects", ROOT / "tools" / "compare_projects.py")

WEB_TUTORIALS = ("02_first_game", "03_pong", "04_breakout")      # the web lessons that have reference projects
CASES = [(folder, phase) for folder in WEB_TUTORIALS for phase in range(1, len(trp.BUILDERS[folder][1]) + 1)]


@pytest.fixture(scope="module")
def page(site):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(accept_downloads=True)
        yield pg
        browser.close()


def build(folder, phase, root):
    trp.BUILDERS[folder][0](root, phase)
    return root


def names(page, kind):
    return page.eval_on_selector_all(f"#assets section[data-kind={kind}] li .name", "els => els.map(e => e.textContent)")


def edit(page, kind, name):
    page.locator(f"#assets section[data-kind={kind}] li", has_text=name).first.click()


def play_without_errors(page):
    page.click("#play")
    page.wait_for_selector("#game iframe")
    frame = page.frame_locator("#game iframe")
    frame.locator("canvas").first.wait_for()
    page.wait_for_timeout(1200)
    drawn = page.frames[-1].evaluate("""() => { const c = document.querySelector('canvas');
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        const seen = new Set(); for (let i = 0; i < d.length; i += 4 * 61) seen.add(d[i] + ',' + d[i+1] + ',' + d[i+2]);
        return seen.size; }""")
    errors = page.eval_on_selector_all("#console li", "els => els.map(e => e.dataset.level + ': ' + e.textContent)")
    page.click("#stop")
    return drawn, errors


def open_every_editor(page):
    for name in names(page, "objects"):
        edit(page, "objects", name)
        page.wait_for_selector("#blocks iframe")
        page.wait_for_function("[...document.querySelectorAll('#blocks iframe')].some(f => f.src && f.src.includes('blockly_workspace'))")
        for _ in range(100):
            frame = next((f for f in page.frames if "blockly_workspace" in f.url), None)
            if frame:
                break
            page.wait_for_timeout(100)
        assert frame, "the Blockly frame never loaded"
        frame.wait_for_function("window.blocklyApi && document.querySelector('.blocklySvg')", timeout=20000)
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'blocks'")
        assert not frame.evaluate("window.blocklyApi.isLocked()"), f"{name}: the blocks are locked"
        page.click("#tabList")
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'list'")
    for name in names(page, "rooms"):
        edit(page, "rooms", name)
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'room'")
    for name in names(page, "sprites"):
        edit(page, "sprites", name)
        page.wait_for_function("window.pygmWeb.editor && window.pygmWeb.editor.mode === 'sprite'")
    page.click("#closeEditor")


def round_trip(page, site, folder, phase, tmp_path):
    """Open, play, open every editor, save; returns the differences compare_projects finds (none expected)."""
    original = build(folder, phase, tmp_path / "original")
    zip_path = tmp_path / "in.zip"
    zip_path.write_bytes(_zip_of(original))

    page.goto(site)
    page.wait_for_function("window.pygmWeb")                        # the page's scripts are up (WebKit is slower than a person)
    page.set_input_files("#file", str(zip_path))
    page.wait_for_selector("#assets section[data-kind=objects]")
    assert page.inner_text("#status") == ""                         # opened with no message

    drawn, errors = play_without_errors(page)
    assert errors == [], errors
    assert drawn > 1, "the game drew nothing"

    open_every_editor(page)
    assert page.inner_text("#dirty") == "", "opening the editors changed the project"
    files = _saved(page, tmp_path, "saved.zip")
    assert files
    return compare_projects.compare(original, tmp_path / "saved.zip", desktop=True)


@pytest.mark.parametrize("folder,phase", CASES, ids=[f"{f}-{p}" for f, p in CASES])
def test_reference_project_round_trips(page, site, folder, phase, tmp_path):
    diffs = round_trip(page, site, folder, phase, tmp_path)
    assert diffs == [], "\n".join(diffs)


def test_the_comparison_sees_a_real_change(tmp_path):
    """compare_projects must not pass everything: a changed value, a missing file, a changed picture and a
    changed number are all reported; reordered keys and other whitespace are not."""
    import json
    import zipfile
    a = build("02_first_game", 4, tmp_path / "a")
    data = json.loads((a / "project.json").read_text(encoding="utf-8"))
    reordered = dict(reversed(list(data.items())))
    b = tmp_path / "b.zip"
    with zipfile.ZipFile(b, "w") as z:
        for f in sorted(a.rglob("*")):
            if f.is_file():
                rel = f.relative_to(a).as_posix()
                z.writestr(rel, json.dumps(reordered, indent=1) if rel == "project.json" else f.read_bytes())
    assert compare_projects.compare(a, b, desktop=True) == []

    obj = next(iter(data["assets"]["objects"]))
    changed = json.loads(json.dumps(data))
    changed["assets"]["objects"][obj]["visible"] = not changed["assets"]["objects"][obj].get("visible", True)
    changed["assets"]["rooms"][next(iter(data["assets"]["rooms"]))]["width"] = 999
    c = tmp_path / "c.zip"
    sprite = next(p for p in sorted(a.rglob("*.png")))
    with zipfile.ZipFile(c, "w") as z:
        for f in sorted(a.rglob("*")):
            rel = f.relative_to(a).as_posix()
            if not f.is_file() or f == sprite:
                continue
            z.writestr(rel, json.dumps(changed) if rel == "project.json" else f.read_bytes())
    diffs = compare_projects.compare(a, c)
    assert any(d.startswith(f"project.json.assets.objects.{obj}.visible") for d in diffs), diffs
    assert any(".width: " in d for d in diffs), diffs
    assert any(d == f"{sprite.relative_to(a).as_posix()}: only in the first" for d in diffs), diffs
