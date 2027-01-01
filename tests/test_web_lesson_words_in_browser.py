"""The interface words the fr / de / es lessons name (<span class="ui">) really appear in the editor when it is shown
in that language: the catalogue check of test_web_lessons.py, but against the rendered page (text, title, aria-label,
placeholder), with a project open and the editor pages that the lessons walk through reached."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import ROOT, _browser_ok, site  # noqa: F401,E402
from test_web_lessons import LANGS, _marked, _pages  # noqa: E402

pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")

_SEEN = """() => {
  const out = new Set();
  const add = s => { if (s && s.trim()) out.add(s.trim()); };
  for (const el of document.querySelectorAll('*')) {
    for (const a of ['title', 'aria-label', 'placeholder']) add(el.getAttribute(a));
    for (const n of el.childNodes) if (n.nodeType === 3) add(n.textContent);
    if (el.tagName === 'OPTION') add(el.textContent);
  }
  return [...out];
}"""


def _collect(page, seen):
    for frame in page.frames:
        try:
            seen |= set(frame.evaluate(_SEEN))
        except Exception:
            pass


@pytest.mark.parametrize("lang", [l for l in LANGS if l != "en"])
def test_lesson_words_are_on_screen(site, lang, tmp_path):
    from playwright.sync_api import sync_playwright
    from test_web_app_browser import _zip_of
    from test_web_tutorial_roundtrip import edit, names
    words = {w for _f, _p, html in _pages(lang) for w in _marked(html, "ui")}
    zip_path = tmp_path / "in.zip"
    zip_path.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    seen = set()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(f"{site}?lang={lang}")
            page.wait_for_function("window.pygmWeb")
            _collect(page, seen)
            page.set_input_files("#file", str(zip_path))
            page.wait_for_selector("#assets section[data-kind=objects]")
            for sel in ("#menu", "#newProject"):
                if page.query_selector(sel):
                    page.click(sel)
                    page.wait_for_timeout(200)
                    _collect(page, seen)
                    page.keyboard.press("Escape")
            for kind, mode in (("sprites", "sprite"), ("rooms", "room"), ("objects", "blocks")):
                edit(page, kind, names(page, kind)[0])
                page.wait_for_timeout(1500)
                _collect(page, seen)
                if kind == "objects":
                    page.click("#tabList")
                    page.wait_for_timeout(500)
                    _collect(page, seen)
                page.click("#closeEditor")
            for sel in ("#lessons", "#assets section[data-kind=sprites] h2 button"):
                page.once("dialog", lambda d: d.dismiss())
                page.click(sel)
                page.wait_for_timeout(800)
                _collect(page, seen)
                page.keyboard.press("Escape")
        finally:
            browser.close()
    missing = sorted(w for w in words if not any(w == s or w in s for s in seen))
    assert missing == [], f"{lang}: the lessons name words that are nowhere on screen: {missing}"
