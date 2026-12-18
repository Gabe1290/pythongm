"""W4a of docs/WEB_IDE_LITE_PLAN.md: the web editor's game assembly (web/src/bundle.js) must equal what the
desktop's HTML5Exporter produces for the same project -- data, art, sound, canvas size, touch buttons and the page
itself. Runs in headless Chromium (the collision boxes need a real image decoder); skipped without Playwright."""
import base64
import functools
import gzip
import http.server
import io
import json
import re
import threading
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"


def _browser_ok():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch().close()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _browser_ok(), reason="needs Playwright + Chromium")


@pytest.fixture(scope="module")
def site():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(WEB)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    srv.shutdown()


@pytest.fixture(scope="module")
def page(site):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page()
        pg.goto(site)
        yield pg
        browser.close()


def zip_of(folder: Path) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if f.is_file():
                z.writestr(f.relative_to(folder).as_posix(), f.read_bytes())
    return buf.getvalue()


def python_export(folder: Path, out: Path, monkeypatch, language="en"):
    import events.plugin_loader as loader
    monkeypatch.setattr(loader, "is_extension_enabled", lambda name, default=True: False)
    from export.HTML5.html5_exporter import HTML5Exporter
    ex = HTML5Exporter()
    assert ex.export(folder, out, {"language": language}), ex.last_error_message
    html = next(out.glob("*.html")).read_text(encoding="utf-8")
    return html


def blob(html, name):
    m = re.search(rf"const {name} = decompressData\(\"([^\"]*)\"\)", html)
    return json.loads(gzip.decompress(base64.b64decode(m.group(1))).decode("utf-8"))


def skeleton(html):
    return re.sub(r'decompressData\("[^"]*"\)', 'decompressData("X")', html)


def web_build(page, zip_bytes, language="en"):
    return page.evaluate("""async ([b64, language]) => {
        const { Project } = await import('./src/project.js');
        const { buildBundle, buildPage } = await import('./src/bundle.js');
        const { browserProbe } = await import('./src/image_probe.js');
        const text = async (p) => (await fetch(p)).text();
        const runtime = { template: await text('data/runtime/template.html'), engine: await text('data/runtime/engine.js'), pako: await text('data/runtime/pako.min.js') };
        const notices = JSON.parse(await text('data/runtime/notices.json'));
        const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
        const files = (await Project.fromZip(bytes.buffer)).toFiles();
        const bundle = await buildBundle(files, { language, notices, probe: browserProbe });
        const html = await buildPage(bundle, runtime);
        // the page's own data goes through the same gzip as the exporter's; decode it back for comparison
        return { gameData: bundle.gameData, sprites: bundle.sprites, sounds: bundle.sounds, html, warnings: bundle.warnings };
    }""", [base64.b64encode(zip_bytes).decode(), language])


def web_blob(html, name):
    m = re.search(rf"const {name} = decompressData\(\"([^\"]*)\"\)", html)
    return json.loads(gzip.decompress(base64.b64decode(m.group(1))).decode("utf-8"))


def same(a, b, path="$"):
    """Deep equality where 1 and 1.0 are the same (JSON cannot tell them apart in JS)."""
    if isinstance(a, bool) or isinstance(b, bool):
        assert a is b, path
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        assert a == b, f"{path}: {a} != {b}"
    elif isinstance(a, dict):
        assert isinstance(b, dict) and set(a) == set(b), f"{path}: keys {sorted(set(a) ^ set(b))}"
        for k in a:
            same(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), f"{path}: length"
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{path}[{i}]")
    else:
        assert a == b, f"{path}: {a!r} != {b!r}"


def compare(page, folder, tmp_path, monkeypatch, language="en"):
    py_html = python_export(folder, tmp_path / "out", monkeypatch, language)
    web = web_build(page, zip_of(folder), language)
    compare.last_warnings = web["warnings"]
    same(blob(py_html, "gameData"), web_blob(web["html"], "gameData"))
    assert blob(py_html, "spritesData") == web_blob(web["html"], "spritesData")
    assert blob(py_html, "soundsData") == web_blob(web["html"], "soundsData")
    assert skeleton(py_html) == skeleton(web["html"])          # canvas size, title, touch buttons, engine, pako: byte for byte


def supported_samples():
    data = json.loads((WEB / "data" / "samples.json").read_text(encoding="utf-8"))
    return [s["id"] for s in data["samples"] if s["supported"]]


@pytest.mark.parametrize("sample", supported_samples())
def test_bundle_equals_the_desktop_export(page, sample, tmp_path, monkeypatch):
    compare(page, ROOT / "examples" / sample, tmp_path, monkeypatch)
    assert compare.last_warnings == []


def test_translations_and_odd_entries(page, tmp_path, monkeypatch):
    """Translation dicts, bare-string asset entries, a views room, an explicit collision box, a missing file."""
    import shutil
    folder = tmp_path / "proj"
    shutil.copytree(ROOT / "examples" / "maze_1", folder)
    pj = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    pj["name"] = "Tom & <Jerry> \"quoted\" it's"
    pj["settings"] = {"window_width": 300, "window_height": 200}
    first = next(iter(pj["assets"]["rooms"]))
    obj = next(iter(pj["assets"]["objects"]))
    pj["assets"]["objects"]["bare_string_object"] = "ignored"
    pj["assets"]["sprites"]["ghost"] = {"name": "ghost", "file_path": "sprites/missing.png"}
    pj["assets"]["sounds"]["weird"] = {"name": "weird", "file_path": "sounds/x.mid"}
    (folder / "sounds").mkdir(exist_ok=True)
    (folder / "sounds" / "x.mid").write_bytes(b"MThd")
    room = json.loads((folder / "rooms" / f"{first}.json").read_text(encoding="utf-8"))
    room["views_enabled"] = True
    room["width"], room["height"] = 900, 700
    (folder / "rooms" / f"{first}.json").write_text(json.dumps(room), encoding="utf-8")
    ofile = folder / "objects" / f"{obj}.json"
    body = json.loads(ofile.read_text(encoding="utf-8"))
    body["events"]["create"] = {"actions": [{"action": "show_message", "parameters": {
        "message": "Hello", "message_translations": {"fr": "Bonjour", "de": ""}}}]}
    body["events"]["keyboard"] = {"space": {"actions": []}, "ENTER": {"actions": []}, "Left": {"actions": []}, "nokey": {"actions": []}}
    ofile.write_text(json.dumps(body), encoding="utf-8")
    (folder / "project.json").write_text(json.dumps(pj), encoding="utf-8")
    for lang in ("en", "fr", "de"):
        compare(page, folder, tmp_path / lang, monkeypatch, lang)
        assert compare.last_warnings == ["sprites ghost: file sprites/missing.png not found",
                                         "sound weird: .mid cannot be played in a browser"]
