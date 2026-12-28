#!/usr/bin/env python3
"""Screenshots and measurements of the web editor on phones and a tablet
(docs/WEB_MOBILE_LAYOUT_PLAN.md, U0).

Opens examples/maze_1 in the web editor on an emulated iPhone SE, Pixel 5 (both ways up)
and iPad Mini, plus a 1500 x 900 computer window, and visits Welcome, an object, the tree
drawer, a room, a sprite and the lessons. Each step is saved as <device>_<orientation>_<n><step>.png
in the folder given, with every measurement in survey.json beside them.

    PYTHONPATH=<playwright> python3 tools/survey_web_mobile.py <out-folder>
    PYTHONPATH=<playwright> python3 tools/survey_web_mobile.py <out-folder> --device "Pixel 5"

Needs Playwright + Chromium. The pictures are for people to compare before and after a unit;
they do not belong in the repo.

The helpers (serve_web, maze_zip, open_maze, measure, DEVICES) are shared with
tests/test_web_mobile_layout.py.
"""
import argparse
import functools
import http.server
import io
import json
import sys
import threading
import zipfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"

# (Playwright device name or None for a computer, orientation)
DEVICES = [("iPhone SE", "portrait"), ("iPhone SE", "landscape"),
           ("Pixel 5", "portrait"), ("Pixel 5", "landscape"),
           ("iPad Mini", "portrait"), ("iPad Mini", "landscape"),
           (None, "computer")]
COMPUTER = {"viewport": {"width": 1500, "height": 900}}

MEASURE = """() => {
  const box = (sel) => { const e = document.querySelector(sel); if (!e) return null;
    if (e.offsetParent === null && getComputedStyle(e).position !== 'fixed') return null;
    const r = e.getBoundingClientRect();
    return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left),
            right: Math.round(r.right), width: Math.round(r.width), height: Math.round(r.height)}; };
  const frame = document.querySelector('#blocks iframe');
  return { innerW: innerWidth, innerH: innerHeight,
           docW: document.documentElement.scrollWidth, docH: document.documentElement.scrollHeight,
           toolbar: box('#toolbar'), title: box('#title'), centre: box('#centre'), status: box('#statusbar'),
           tabs: box('#tabs'), tree: box('#treePane'), properties: box('#properties'),
           tutorial: box('#tutorial'), blocks: frame ? box('#blocks iframe') : null,
           paintView: box('.paintView'), paintSide: box('.paintSide'), roomScroll: box('.roomScroll'),
           game: box('#game iframe') };
}"""


@contextmanager
def serve_web():
    """Serves web/ on 127.0.0.1; yields the editor's English address."""
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(WEB)))
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}/index.html?lang=en"
    finally:
        srv.shutdown()


def maze_zip(folder: Path) -> Path:
    """examples/maze_1 as a project .zip in `folder`."""
    src = ROOT / "examples" / "maze_1"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for f in sorted(src.rglob("*")):
            if f.is_file():
                z.writestr(f.relative_to(src).as_posix(), f.read_bytes())
    path = Path(folder) / "maze_1.zip"
    path.write_bytes(buf.getvalue())
    return path


def context_options(p, device, orientation):
    """Playwright new_context() options for one DEVICES entry."""
    if device is None:
        return dict(COMPUTER)
    opts = dict(p.devices[device])
    if orientation == "landscape":
        vp = opts["viewport"]
        opts["viewport"] = {"width": vp["height"], "height": vp["width"]}
    return opts


def open_maze(page, site, zip_path):
    """Loads the editor and opens maze_1."""
    page.goto(site)
    page.set_input_files("#file", str(zip_path))
    page.wait_for_selector("#assets section[data-kind=objects] li", state="attached")


def open_asset(page, kind, wait_ms=1200):
    page.evaluate(f"document.querySelector('#assets section[data-kind={kind}] li').click()")
    page.wait_for_timeout(wait_ms)


def measure(page):
    return page.evaluate(MEASURE)


def survey(out: Path, only=None):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True)
    zp = maze_zip(out)
    results = {}
    with serve_web() as site, sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for device, orientation in DEVICES:
                if only and device != only:
                    continue
                key = f"{(device or 'computer').replace(' ', '_')}_{orientation}"
                page = browser.new_context(**context_options(p, device, orientation)).new_page()
                steps = {}

                def shot(n, name):
                    page.screenshot(path=str(out / f"{key}_{n}{name}.png"))
                    steps[name] = measure(page)

                page.goto(site)
                page.wait_for_timeout(800)
                shot(0, "welcome")
                open_maze(page, site, zp)
                open_asset(page, "objects", 2500)
                shot(1, "object")
                if page.is_visible("#treeToggle"):
                    page.evaluate("document.querySelector('#treeToggle').click()")
                    page.wait_for_timeout(300)
                    shot(2, "tree")
                    page.evaluate("document.querySelector('#treeToggle').click()")
                open_asset(page, "rooms")
                shot(3, "room")
                open_asset(page, "sprites")
                shot(4, "sprite")
                page.evaluate("document.querySelector('#lessons').click()")
                page.wait_for_timeout(1500)
                shot(5, "lessons")
                results[key] = steps
                page.context.close()
        finally:
            browser.close()
    (out / "survey.json").write_text(json.dumps(results, indent=1))
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", type=Path, help="folder for the screenshots and survey.json (not the repo)")
    ap.add_argument("--device", help='one Playwright device name, e.g. "Pixel 5"')
    args = ap.parse_args(argv)
    res = survey(args.out, args.device)
    for key, steps in res.items():
        for step, m in steps.items():
            tb = m["toolbar"]["height"] if m["toolbar"] else None
            bl = m["blocks"]["height"] if m["blocks"] else None
            print(f"{key:24} {step:8} {m['innerW']}x{m['innerH']} toolbar {tb} blocks {bl} docW {m['docW']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
