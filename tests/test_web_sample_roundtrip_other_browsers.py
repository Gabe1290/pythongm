"""The sample round trip of test_web_sample_roundtrip.py in Firefox and WebKit (its own file: the Chromium one keeps a
module-scoped Playwright session, and two sync sessions cannot share a thread)."""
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


# The same round trip in Firefox and WebKit (Safari's engine) for a few examples: plain, views, Python.
OTHER_BROWSERS = [(e, x) for e in ("firefox", "webkit") for x in ("maze_1", "views_1", "match3_1") if x in SAMPLES]


@pytest.mark.parametrize("engine,sample", OTHER_BROWSERS)
def test_sample_round_trips_in_other_browsers(site, engine, sample, tmp_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            browser = getattr(p, engine).launch()
        except Exception as e:
            pytest.skip(f"{engine} cannot start here: {str(e)[:120]}")
        try:
            page = browser.new_page(accept_downloads=True)
            original = ROOT / "examples" / sample
            zip_path = tmp_path / "in.zip"
            zip_path.write_bytes(_zip_of(original))
            page.goto(site)
            page.wait_for_function("window.pygmWeb")
            page.set_input_files("#file", str(zip_path))
            page.wait_for_selector("#assets section[data-kind=objects]")
            assert page.inner_text("#status") == ""
            drawn, errors = play_without_errors(page)
            errors = [e for e in errors if "Python runtime not available" not in e]
            assert errors == [], errors
            assert drawn > 1
            open_every_editor(page)
            assert page.inner_text("#dirty") == ""
            assert _saved(page, tmp_path, "saved.zip")
        finally:
            browser.close()
    diffs = compare_projects.compare(original, tmp_path / "saved.zip", desktop=True)
    assert diffs == [], "\n".join(diffs[:20])
