"""OF4 of docs/WEB_OFFLINE_PLAN.md: the editor says where its offline copy stands.

The "Offline" mark in the toolbar while the network is gone; "Available offline (… MB)" in the ☰ menu once the
copy is stored, with the browser's answer to "keep it" (asked only from a click, D6); a first visit whose copy
could not be stored says so as soon as the network goes, instead of failing later. Chromium and Firefox, the
same fixtures as the OF2 tests.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from test_web_offline_browser import WEB, _wait_installed, browser, pages_site  # noqa: E402,F401


def _open(page, url):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url)
    page.wait_for_function("window.pygmWeb !== undefined")
    return errors


def _menu_line(page):
    page.click("#menuButton")
    text = page.inner_text("#offlineState") if page.is_visible("#offlineState") else None
    page.click("#menuButton")
    return text


def test_available_offline_with_its_size_and_the_offline_mark(browser, pages_site):
    base, _ = pages_site
    ctx = browser.new_context()
    page = ctx.new_page()
    errors = _open(page, base + "?sw=on&lang=en")
    _wait_installed(page)
    size = json.loads((WEB / "data" / "offline.json").read_text(encoding="utf-8"))["bytes"] / 1e6
    page.wait_for_function("document.getElementById('offlineState').textContent.startsWith('Available offline')")
    assert _menu_line(page) == f"Available offline ({size:.1f} MB)."
    assert page.is_hidden("#offlineMark")

    ctx.set_offline(True)
    page.wait_for_selector("#offlineMark", state="visible")
    assert page.inner_text("#offlineMark") == "Offline"
    assert page.get_attribute("#offlineMark", "title").startswith("Available offline")
    assert page.inner_text("#status") == ""                      # ready: nothing to warn about
    ctx.set_offline(False)
    page.wait_for_selector("#offlineMark", state="hidden")
    assert errors == []
    ctx.close()


def test_keep_it_is_asked_only_from_a_click(browser, pages_site):
    base, _ = pages_site
    if browser.browser_type.name != "chromium":
        # Firefox shows its own question for persist() and waits for the answer (headless: forever; OF0)
        return
    page = browser.new_page()
    page.add_init_script("""
        window.__persistAsked = 0;
        const real = navigator.storage.persist.bind(navigator.storage);
        navigator.storage.persist = () => { window.__persistAsked++; return real(); };
    """)
    errors = _open(page, base + "?sw=on&lang=en")
    _wait_installed(page)
    page.click("#menuButton")
    page.wait_for_selector("#keepOffline", state="visible")
    assert page.inner_text("#keepOffline") == "Keep it on this device"
    assert page.evaluate("window.__persistAsked") == 0            # not on page load (D6)
    page.click("#keepOffline")
    page.wait_for_selector("#keepOffline", state="hidden")
    assert page.evaluate("window.__persistAsked") == 1
    granted = page.evaluate("navigator.storage.persisted()")
    expected = "This browser keeps it on this device." if granted else \
        "This browser may remove it if the device runs out of space."
    assert page.inner_text("#offlineState").endswith(expected)
    assert errors == []


def test_a_first_visit_not_stored_says_so_when_the_network_goes(browser, pages_site):
    base, site = pages_site
    (site / "data" / "tutorials" / "index.json").unlink()        # the install fails: nothing is stored
    ctx = browser.new_context()
    page = ctx.new_page()
    errors = _open(page, base + "?sw=on&lang=en")
    page.wait_for_function("document.getElementById('offlineState').textContent.startsWith('Not ready')", timeout=60000)
    assert page.inner_text("#status") == ""                      # online: no warning yet
    ctx.set_offline(True)
    page.wait_for_selector("#offlineMark", state="visible")
    page.wait_for_function("document.getElementById('status').textContent !== ''")
    assert page.inner_text("#status") == ("Not ready to work offline yet: open the editor once more with a connection "
                                          "and wait a moment.")
    assert page.get_attribute("#status", "data-kind") == "error"
    assert errors == []
    ctx.close()


def test_nothing_is_said_on_this_computers_own_address(browser, pages_site):
    base, _ = pages_site
    page = browser.new_page()
    errors = _open(page, base + "?lang=en")                      # no worker here (OF2)
    page.wait_for_timeout(300)
    assert _menu_line(page) is None
    assert page.evaluate("document.getElementById('offlineState').hidden") is True   # not even an empty line
    assert errors == []


def test_the_offline_words_follow_the_language(browser, pages_site):
    base, _ = pages_site
    page = browser.new_page()
    _open(page, base + "?sw=on&lang=fr")
    _wait_installed(page)
    page.wait_for_function("document.getElementById('offlineState').textContent.startsWith('Disponible hors ligne')")
    line = _menu_line(page)
    assert line.startswith("Disponible hors ligne (") and line.endswith(" Mo).") and "," in line   # 4,9 Mo
    page.click("#menuButton")
    page.select_option("#language", "de")
    page.wait_for_function("document.getElementById('offlineState').textContent.startsWith('Offline verfügbar')")
    assert page.inner_text("#offlineMark") == "Offline"
