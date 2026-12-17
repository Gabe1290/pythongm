"""The lessons panel's "-" and "+" (text size), in a real browser.

The page sits in a sandboxed iframe (no scripts), so a size change reloads it with a
<style>html{zoom:...}</style> added; the choice is remembered in localStorage.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _browser_ok, site  # noqa: F401,E402  (site is a fixture)
from test_web_list_editor import browser_page  # noqa: F401,E402

needs_browser = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


def _open(page, site):
    page.goto(site + "?lang=en")
    page.click("#lessons")
    page.wait_for_selector("#tutorial iframe[srcdoc]")


def _label(page):
    return page.inner_text("#tutorial .zoom-label")


@needs_browser
def test_plus_and_minus_resize_the_lesson_text(site, browser_page):
    page = browser_page
    _open(page, site)
    assert _label(page) == "100%"
    assert "zoom:" not in page.get_attribute("#tutorial iframe", "srcdoc")
    page.click("#tutorial .zoom-in")
    assert _label(page) == "110%"
    assert "html{zoom:1.1}" in page.get_attribute("#tutorial iframe", "srcdoc")
    page.click("#tutorial .zoom-out")
    page.click("#tutorial .zoom-out")
    assert _label(page) == "90%"
    assert "html{zoom:0.9}" in page.get_attribute("#tutorial iframe", "srcdoc")


@needs_browser
def test_the_buttons_stop_at_the_limits(site, browser_page):
    page = browser_page
    _open(page, site)
    for _ in range(4):
        page.click("#tutorial .zoom-out")
    assert _label(page) == "60%"
    assert page.is_disabled("#tutorial .zoom-out") and not page.is_disabled("#tutorial .zoom-in")
    for _ in range(14):
        page.click("#tutorial .zoom-in")
    assert _label(page) == "200%"
    assert page.is_disabled("#tutorial .zoom-in") and not page.is_disabled("#tutorial .zoom-out")


@needs_browser
def test_the_size_stays_across_pages_and_reloads(site, browser_page):
    page = browser_page
    _open(page, site)
    page.click("#tutorial .zoom-in")
    page.click("#tutorial .zoom-in")
    page.click("#tutorial button:text('Next')")
    assert _label(page) == "120%"
    assert "html{zoom:1.2}" in page.get_attribute("#tutorial iframe", "srcdoc")
    page.reload()
    page.click("#lessons")
    page.wait_for_selector("#tutorial iframe[srcdoc]")
    assert _label(page) == "120%"


@needs_browser
def test_the_buttons_have_translated_names(site, browser_page):
    page = browser_page
    page.goto(site + "?lang=fr")
    page.click("#lessons")
    page.wait_for_selector("#tutorial .zoom-in")
    assert page.get_attribute("#tutorial .zoom-in", "aria-label") == "Texte plus grand"
    assert page.get_attribute("#tutorial .zoom-out", "title") == "Texte plus petit"
