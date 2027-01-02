"""Record the web block editor's toolbox: which blocks each drawer holds, and how each block reads.

    python tools/dump_web_toolbox.py           # writes web/lessons/toolbox.json
    python tools/dump_web_toolbox.py --check   # exit 1 if it is stale

The web lessons (web/lessons/, docs/WEB_LESSONS_PLAN.md) show block mock-ups marked with the block's type
and its drawer; tests/test_web_lessons.py checks them against this file, so CI (which has no browser)
still notices a block that moved drawer or was renamed. Reading the toolbox needs the running editor:
Playwright + Chromium (tests/test_web_lessons.py checks this file is current where they are installed).
"""
import argparse
import functools
import http.server
import json
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
OUT = WEB / "lessons" / "toolbox.json"
LANGS = ("en", "fr", "de", "es", "it", "pl", "pt", "ru", "sl", "uk")

_READ = """() => {
  const ws = Blockly.getMainWorkspace();
  const drawers = {};
  for (const item of ws.getToolbox().getToolboxItems()) {
    if (!item.getName || !item.getContents) continue;
    const contents = item.getContents();
    if (!Array.isArray(contents)) continue;                     // a dynamic drawer (My Blocks)
    const blocks = {};
    for (const c of contents) {
      if (!c.type) continue;
      const b = ws.newBlock(c.type);
      blocks[c.type] = b.toString().replace(/\\s+/g, ' ').trim();
      b.dispose(false);
    }
    drawers[item.getName()] = blocks;
  }
  return drawers;
}"""


class _Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}

    def log_message(self, *args):
        pass


def read_toolbox():
    """{lang: {drawer name as shown: {block type: label}}}."""
    from playwright.sync_api import sync_playwright
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(WEB)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    out = {}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for lang in LANGS:
                page = browser.new_page()
                page.goto(f"http://127.0.0.1:{server.server_address[1]}/?lang={lang}")
                page.once("dialog", lambda d: d.accept("toolbox"))
                page.click("#newProject")
                page.wait_for_function("window.pygmWeb.project !== null")
                page.once("dialog", lambda d: d.accept("obj_a"))
                page.click("#assets section[data-kind=objects] h2 button")
                page.locator("#assets section[data-kind=objects] li").first.click()        # a single click opens
                page.wait_for_selector("#blocks iframe")
                frame = next(f for f in page.frames if "blockly_workspace" in f.url)
                frame.wait_for_function("window.pyBridge && document.querySelector('.blocklySvg')", timeout=20000)
                page.wait_for_function("window.pygmWeb.editor !== null")
                out[lang] = frame.evaluate(_READ)
                page.close()
            browser.close()
    finally:
        server.shutdown()
    return out


def render(data):
    return json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    text = render(read_toolbox())
    if args.check:
        stale = not OUT.is_file() or OUT.read_text(encoding="utf-8") != text
        print("STALE: web/lessons/toolbox.json -- run: python tools/dump_web_toolbox.py" if stale else "ok")
        return 1 if stale else 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
