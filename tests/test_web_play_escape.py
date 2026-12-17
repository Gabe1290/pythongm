"""Esc stops the game being tested in the web editor (Stop button's shortcut).

The game runs in a sandboxed iframe, so a key pressed while it has focus never reaches the editor's own
listener: the frame's console reporter forwards Esc with postMessage, and the editor also stops the game when Esc
is pressed outside the frame.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402
from test_web_toolbar import _open  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _start(page, site, tmp_path):
    _open(page, site, tmp_path)
    page.click("#play")
    page.wait_for_selector("#game iframe")
    assert page.is_visible("#stop") and page.is_hidden("#play")


def test_esc_inside_the_game_stops_it(site, tmp_path, browser_page):
    page = browser_page
    _start(page, site, tmp_path)
    page.wait_for_timeout(1500)                      # the frame has loaded and has the focus
    page.keyboard.press("Escape")
    page.wait_for_selector("#game iframe", state="detached")
    assert page.is_visible("#play") and page.is_hidden("#stop")


def test_esc_outside_the_game_stops_it(site, tmp_path, browser_page):
    page = browser_page
    _start(page, site, tmp_path)
    page.evaluate("document.activeElement.blur(); document.body.focus()")
    page.keyboard.press("Escape")
    assert page.locator("#game iframe").count() == 0
    assert page.is_visible("#play") and page.is_hidden("#stop")


def test_esc_does_nothing_when_no_game_is_running(site, tmp_path, browser_page):
    page = browser_page
    _open(page, site, tmp_path)
    page.keyboard.press("Escape")
    assert page.is_visible("#play") and page.is_hidden("#stop")


def test_the_stop_button_names_its_shortcut(site, tmp_path, browser_page):
    page = browser_page
    _open(page, site, tmp_path)
    assert page.get_attribute("#stop", "title").endswith("(Esc)")
