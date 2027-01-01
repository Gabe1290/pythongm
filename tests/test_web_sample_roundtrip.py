"""Audit area 4: every bundled example the web editor supports opens, plays and saves back to a project the
desktop opens unchanged (the tutorial round trip of test_web_tutorial_roundtrip.py, on the samples)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, _zip_of  # noqa: E402
from test_web_bundle import site  # noqa: F401,E402
from test_web_tutorial_roundtrip import compare_projects, open_every_editor, play_without_errors  # noqa: E402
from test_web_object_editor import _saved  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

SAMPLES = [s["id"] for s in json.loads((ROOT / "web" / "data" / "samples.json").read_text(encoding="utf-8"))["samples"]
           if s["supported"] and (ROOT / "examples" / s["id"]).is_dir()]


@pytest.fixture(scope="module")
def page(site):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(accept_downloads=True)
        yield pg
        browser.close()


@pytest.mark.parametrize("sample", SAMPLES)
def test_sample_round_trips(page, site, sample, tmp_path):
    original = ROOT / "examples" / sample
    zip_path = tmp_path / "in.zip"
    zip_path.write_bytes(_zip_of(original))
    page.goto(site)
    page.set_input_files("#file", str(zip_path))
    page.wait_for_selector("#assets section[data-kind=objects]")
    assert page.inner_text("#status") == ""
    drawn, errors = play_without_errors(page)
    # a Python example plays here without the Pyodide download (tests/test_web_python_offline.py covers that)
    errors = [e for e in errors if "Python runtime not available" not in e]
    assert errors == [], errors
    assert drawn > 1
    open_every_editor(page)
    assert page.inner_text("#dirty") == "", "opening the editors changed the project"
    assert _saved(page, tmp_path, "saved.zip")
    diffs = compare_projects.compare(original, tmp_path / "saved.zip", desktop=True)
    assert diffs == [], "\n".join(diffs[:20])

