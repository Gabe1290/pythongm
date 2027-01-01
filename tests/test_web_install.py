"""OF5 of docs/WEB_OFFLINE_PLAN.md: the web editor can be installed as an app (its own window, a shelf icon).

Without a browser: the manifest is current, takes its colours from the desktop's default theme, and points at
icons of the right sizes that are listed for offline use. With Chromium: Chrome's install conditions hold on the manifest
as Chromium itself parsed it, and the manifest and icons are served from the offline copy with the network off.
"""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "tools"))
import web_install  # noqa: E402
from test_web_offline_browser import _wait_installed, pages_site  # noqa: E402,F401
from test_web_browsers import _launch  # noqa: E402


def _manifest():
    return json.loads((WEB / web_install.MANIFEST).read_text(encoding="utf-8"))


def test_the_manifest_and_icons_are_current():
    assert web_install.stale() == []


def test_the_manifest_says_what_an_install_needs():
    m = _manifest()
    assert m["name"] == "PyGameMaker Web" and m["short_name"]
    assert m["start_url"] == m["scope"] == "./"                      # works under /pythongm/ and on a USB stick
    assert "id" not in m                                             # resolved against the origin: see web_install
    assert m["display"] == "standalone"
    colors = json.loads((ROOT / "docs" / "web_look" / "colors.json").read_text(encoding="utf-8"))["default"]["colors"]
    assert (m["background_color"], m["theme_color"]) == (colors["window"], colors["base"])
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert '<link rel="manifest" href="manifest.webmanifest">' in html
    assert f'<meta name="theme-color" content="{m["theme_color"]}">' in html


def test_the_icons_have_their_sizes_and_are_listed_offline():
    from PIL import Image
    listed = {f["path"] for f in json.loads((WEB / "data" / "offline.json").read_text(encoding="utf-8"))["files"]}
    assert web_install.MANIFEST in listed
    purposes = set()
    for icon in _manifest()["icons"]:
        assert icon["src"] in listed
        with Image.open(WEB / icon["src"]) as img:
            w, h = img.size
            assert icon["sizes"] == f"{w}x{h}" and icon["type"] == "image/png"
            if icon["purpose"] == "maskable":
                assert img.mode == "RGB"                                  # cropped by the system: no holes
            else:
                assert img.convert("RGBA").getpixel((0, 0))[3] == 0      # the rounded corners stay rounded
        purposes.add((w, icon["purpose"]))
    assert {(192, "any"), (512, "any"), (512, "maskable")} <= purposes


def test_the_maskable_icon_keeps_its_picture_in_the_safe_zone():
    """Outside the middle 80 % circle there is only the background gradient (no dark controller outline)."""
    from PIL import Image
    with Image.open(WEB / web_install.ICON_DIR / "icon-maskable-512.png") as img:
        px = img.load()
        darkest = min(sum(px[x, y]) for y in range(0, 512, 4) for x in range(0, 512, 4)
                      if (x - 256) ** 2 + (y - 256) ** 2 > 205 ** 2)
    assert darkest > 300                                              # the controller's outline is near black


def test_a_new_source_picture_makes_the_icons_stale(tmp_path):
    web = tmp_path / "web"
    shutil.copytree(WEB / web_install.ICON_DIR, web / web_install.ICON_DIR)
    shutil.copy(WEB / web_install.MANIFEST, web / web_install.MANIFEST)
    assert web_install.stale(web) == []
    rec = json.loads((web / web_install.RECORD).read_text(encoding="utf-8"))
    rec["sha256"] = "0" * 64
    (web / web_install.RECORD).write_text(json.dumps(rec), encoding="utf-8")
    assert web_install.stale(web) == [web_install.RECORD]
    (web / web_install.RECORD).write_text(json.dumps(web_install.source_record()), encoding="utf-8")
    (web / web_install.ICON_DIR / "icon-192.png").unlink()
    assert web_install.stale(web) == [web_install.RECORD]


def test_the_local_server_sends_the_manifest_type():
    assert '".webmanifest": "application/manifest+json"' in (WEB / "serve.py").read_text(encoding="utf-8")


def test_chromium_reads_an_installable_app(pages_site):
    """Chrome's install conditions, checked on what Chromium itself parsed. (DevTools' getInstallabilityErrors
    and the beforeinstallprompt event cannot be used: headless Chromium 161 reports no error even for a page
    with no manifest, and never fires the event.)"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.skip("needs Playwright")
    base, _ = pages_site
    with sync_playwright() as p:
        browser, why = _launch(p, "chromium")
        if browser is None:
            pytest.skip(f"chromium cannot start here: {why}")
        ctx = browser.new_context()
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(base + "?sw=on&lang=en")
        page.wait_for_function("window.pygmWeb !== undefined")
        _wait_installed(page)
        got = ctx.new_cdp_session(page).send("Page.getAppManifest")
        assert got["url"] == base + "manifest.webmanifest"
        assert got["errors"] == []
        m = got["manifest"]
        if "shortName" not in m and got.get("data"):       # newer Chromium hands the manifest over as JSON text
            import json as _json
            raw = _json.loads(got["data"])
            m = {"name": raw["name"], "shortName": raw["short_name"], "display": {"standalone": "kStandalone",
                 "fullscreen": "kFullscreen", "minimal-ui": "kMinimalUi"}.get(raw["display"], raw["display"]),
                 "startUrl": got["url"].rsplit("manifest.webmanifest", 1)[0], "icons": raw["icons"]}
            m["scope"] = m["id"] = m["startUrl"]
        assert m["name"] == "PyGameMaker Web" and m["shortName"] == "PyGameMaker"
        assert m["display"] in ("kStandalone", "kFullscreen", "kMinimalUi")
        assert m["startUrl"] == m["scope"] == m["id"] == base             # the app is /pythongm/, not the whole site
        sizes = {(i["sizes"], i["type"]) for i in m["icons"]}
        assert {("192x192", "image/png"), ("512x512", "image/png")} <= sizes
        # the start address is served by the worker (Chrome wants a page a service worker controls)
        page.goto(m["startUrl"] + "?sw=on")
        page.wait_for_function("window.pygmWeb !== undefined")
        assert page.evaluate("navigator.serviceWorker.controller !== null")

        ctx.set_offline(True)                                             # the installed app opens offline too
        for path in ["manifest.webmanifest"] + [i["src"] for i in _manifest()["icons"]]:
            assert page.evaluate("(p) => fetch(p).then((r) => r.status, () => 'failed')", path) == 200, path
        assert errors == []
        browser.close()
