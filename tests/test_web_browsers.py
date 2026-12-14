"""W12 of docs/WEB_IDE_LITE_PLAN.md, browser smoke: the finished First Game (tutorial 2) makes the whole round
trip -- open, play, every editor, save, reopened unchanged by the desktop loader -- in each browser engine
Playwright can launch here: Chromium, Firefox and WebKit (Safari's engine). An engine that cannot start on this
machine is skipped with the reason (on Linux, WebKit needs `sudo playwright install-deps`).
The full set of tutorial projects runs in Chromium: tests/test_web_tutorial_roundtrip.py."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_bundle import site  # noqa: F401,E402  (a module-scoped fixture)
from test_web_tutorial_roundtrip import round_trip  # noqa: E402


def _launch(p, engine):
    try:
        return getattr(p, engine).launch(), None
    except Exception as e:                                   # browser not installed, or host libraries missing
        lines = [ln.strip(" ║╔╗╚╝═") for ln in str(e).splitlines()]
        useful = [ln for ln in lines if ln and not ln.startswith("BrowserType.launch")]
        return None, " ".join(useful)[:200]


@pytest.mark.parametrize("engine", ["chromium", "firefox", "webkit"])
def test_first_game_round_trips(engine, site, tmp_path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.skip("needs Playwright")
    with sync_playwright() as p:
        browser, why = _launch(p, engine)
        if browser is None:
            pytest.skip(f"{engine} cannot start here: {why}")
        try:
            page = browser.new_page(accept_downloads=True)
            diffs = round_trip(page, site, "02_first_game", 4, tmp_path)
        finally:
            browser.close()
    assert diffs == [], "\n".join(diffs)
