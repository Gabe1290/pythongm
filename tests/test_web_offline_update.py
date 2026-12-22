"""OF3 of docs/WEB_OFFLINE_PLAN.md: a new published version never reloads the page by itself (D5).

Two versions of the site are served one after the other at the same address, as two publishes would be: the
editor opened on the first keeps working, shows the notice, and Reload brings the second with the draft and the
open tab intact and without the "leave the page?" question. An unchanged publish shows nothing.
Chromium and Firefox, with the same fixtures as the OF2 tests.
"""
import json
import os
import shutil
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from test_web_app_browser import _zip_of  # noqa: E402
from test_web_offline_browser import ROOT, WEB, browser, pages_site, web_offline  # noqa: E402,F401

MARKER = "// OF3 test: the second version"


def _wait_version(page, data, timeout=60000):
    """Waits until the page is controlled and the cache of version `data` holds the whole list."""
    page.wait_for_function("navigator.serviceWorker.controller !== null", timeout=timeout)
    page.wait_for_function(
        "async ([name, n]) => (await caches.has(name)) && (await (await caches.open(name)).keys()).length === n",
        arg=[f"pygm-web-{data['version']}", len(data["files"]) + 1], timeout=timeout, polling=250)


def _second_version(tmp_path):
    """A copy of web/ with one file changed and its offline list (and the worker's version) rewritten."""
    web2 = tmp_path / "web2"
    shutil.copytree(WEB, web2, ignore=shutil.ignore_patterns("__pycache__"))
    f = web2 / "src" / "offline.js"
    f.write_text(f.read_text(encoding="utf-8") + MARKER + "\n", encoding="utf-8")
    web_offline.write(web2)
    return web2, json.loads((web2 / "data" / "offline.json").read_text(encoding="utf-8"))


def _publish(site, web):
    """Replaces the served site by `web`'s, as the Pages workflow does. The files are dated a minute later: the
    test server answers "not modified" by date, to the second, and two real publishes are never a second apart."""
    for path in sorted(site.rglob("*"), reverse=True):
        path.unlink() if path.is_file() else path.rmdir()
    web_offline.copy_site(site, web)
    later = time.time() + 60
    for path in site.rglob("*"):
        if path.is_file():
            os.utime(path, (later, later))


def _open_with_a_change(page, base, tmp_path):
    """The editor at version 1, installed, with maze_1 open, an object's tab open and an unsaved change."""
    zip_path = tmp_path / "maze_1.zip"
    zip_path.write_bytes(_zip_of(ROOT / "examples" / "maze_1"))
    page.goto(base + "?sw=on&lang=en")
    page.wait_for_function("window.pygmWeb !== undefined")
    _wait_version(page, json.loads((WEB / "data" / "offline.json").read_text(encoding="utf-8")))
    page.set_input_files("#file", str(zip_path))
    page.wait_for_function("window.pygmWeb.project && window.pygmWeb.project.name === 'maze_1'")
    page.locator("#assets section[data-kind=objects] li").first.click()
    page.wait_for_function("window.pygmWeb.activeTab !== null && window.pygmWeb.activeTab.startsWith('objects/')")
    page.evaluate("window.pygmWeb.project.setFile('notes/of3.txt', new TextEncoder().encode('kept'))")
    assert page.evaluate("window.pygmWeb.project.dirty") is True
    return page.evaluate("window.pygmWeb.activeTab")


def _ask_for_update(page):
    page.evaluate("window.pygmWeb.worker.then((reg) => reg.update())")


def test_a_new_version_waits_for_reload_and_keeps_the_work(browser, pages_site, tmp_path):
    base, site = pages_site
    ctx = browser.new_context()
    page = ctx.new_page()
    errors, dialogs = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    answer = {"accept": False}
    page.on("dialog", lambda d: (dialogs.append(d.type), d.accept() if answer["accept"] else d.dismiss()))
    tab = _open_with_a_change(page, base, tmp_path)
    assert page.is_hidden("#update")                              # a first visit announces nothing

    web2, data2 = _second_version(tmp_path)
    _publish(site, web2)
    _ask_for_update(page)
    page.wait_for_selector("#update", state="visible", timeout=60000)
    assert page.inner_text("#updateText") == "A new version of the editor is ready."
    assert page.inner_text("#updateReload") == "Reload"

    # the old page keeps working on the old version: still served from the old cache, the editor still answers
    assert MARKER not in page.evaluate("fetch('src/offline.js').then((r) => r.text())")
    assert page.evaluate("window.pygmWeb.activeTab") == tab
    page.click("#play")
    page.wait_for_selector("#game iframe")
    page.click("#stop")

    with page.expect_navigation(timeout=60000):                  # a change just before: no autosave has run
        page.evaluate("window.pygmWeb.project.setFile('notes/late.txt', new TextEncoder().encode('late'))")
        page.click("#updateReload")
    page.wait_for_function("window.pygmWeb !== undefined && window.pygmWeb.project !== null")
    assert MARKER in page.evaluate("fetch('src/offline.js').then((r) => r.text())")
    _wait_version(page, data2)
    assert page.evaluate("caches.keys().then((k) => k.filter((n) => n.startsWith('pygm-web-')))") == [
        f"pygm-web-{data2['version']}"]                           # the old version's cache is gone
    assert page.evaluate("window.pygmWeb.project.name") == "maze_1"
    assert page.evaluate("new TextDecoder().decode(window.pygmWeb.project.files.get('notes/of3.txt'))") == "kept"
    assert page.evaluate("new TextDecoder().decode(window.pygmWeb.project.files.get('notes/late.txt'))") == "late"
    assert page.evaluate("window.pygmWeb.project.dirty") is True  # still unsaved: the zip was never downloaded
    page.wait_for_function(f"window.pygmWeb.activeTab === {json.dumps(tab)} && window.pygmWeb.editor !== null")
    assert page.is_hidden("#recover")                             # reopened without asking
    assert page.is_hidden("#update")
    assert dialogs == []                                          # no "leave the page?" question
    assert errors == []

    answer["accept"] = True                                       # an ordinary reload later: the usual question,
    page.reload()                                                 # then the usual recovery offer
    page.wait_for_function("window.pygmWeb !== undefined")
    assert dialogs == ["beforeunload"]
    page.wait_for_selector("#recover", state="visible")
    assert page.evaluate("window.pygmWeb.project") is None
    ctx.close()


def test_an_unchanged_publish_shows_nothing(browser, pages_site, tmp_path):
    base, site = pages_site
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    _open_with_a_change(page, base, tmp_path)
    _publish(site, WEB)                                           # the same files again
    _ask_for_update(page)
    page.wait_for_timeout(1500)
    assert page.evaluate("window.pygmWeb.worker.then((reg) => [reg.installing, reg.waiting])") == [None, None]
    assert page.is_hidden("#update")
    assert errors == []


def test_the_notice_speaks_the_editors_language(browser, pages_site, tmp_path):
    base, site = pages_site
    page = browser.new_page()
    page.goto(base + "?sw=on&lang=fr")
    page.wait_for_function("window.pygmWeb !== undefined")
    _wait_version(page, json.loads((WEB / "data" / "offline.json").read_text(encoding="utf-8")))
    web2, _ = _second_version(tmp_path)
    _publish(site, web2)
    _ask_for_update(page)
    page.wait_for_selector("#update", state="visible", timeout=60000)
    assert page.inner_text("#updateText") == "Une nouvelle version de l’éditeur est prête."
    assert page.inner_text("#updateReload") == "Recharger"
