#!/usr/bin/env python3
"""Reference pictures for the desktop-like web layout (docs/WEB_DESKTOP_LOOK_PLAN.md, U0).

Grabs the desktop IDE offscreen in its three themes and the web editor through
Playwright, all on the same project (Tutorial 2's finished reference project), into
docs/web_look/. Also writes docs/web_look/colors.json: the colour tokens of every
desktop theme (default = Qt Fusion's standard palette, which the desktop uses when
the theme sets no colours; dark/light = utils/themes.json).

    python3 tools/capture_web_look.py              # desktop + web
    python3 tools/capture_web_look.py --desktop    # desktop only (needs PySide6)
    python3 tools/capture_web_look.py --web        # web only (needs Playwright + Chromium)
    python3 tools/capture_web_look.py --web --out <dir>   # e.g. "after" pictures for a unit
    python3 tools/capture_web_look.py --desktop --layout web --out <dir>
        # the desktop in its Web style (docs/DESKTOP_WEB_STYLE_PLAN.md): desktop-web_<theme>_*.png

The desktop runs with HOME pointed at a throwaway folder, so the user's own
~/.pygamemaker configuration is never read or written. Pictures are reduced to a
256-colour palette to keep them small; they are for people to compare, not pixel tests.
"""
import argparse
import functools
import http.server
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "web_look"
SIZE = (1500, 900)
THEMES = ("default", "light", "dark")
OBJECT = "obj_player"
ROOM = "room_game"


def _project(folder: Path) -> Path:
    sys.path.insert(0, str(ROOT / "tools"))
    from tutorial_reference_projects import build_t02
    return Path(build_t02(folder)).parent


def _small_png(png_bytes: bytes, path: Path):
    from PIL import Image
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    img.quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)


# --------------------------------------------------------------------------- desktop

def _desktop_one(theme: str, project: Path, out: Path, layout: str = "classic"):
    """Runs in its own process (a stylesheet left behind would leak into the next theme)."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.path.insert(0, str(ROOT))
    from PySide6.QtCore import QBuffer, QIODevice
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from utils.config import Config                           # HOME is a throwaway folder here
    Config.set_appearance_config(layout_style=layout)         # before the theme: it reads the layout
    if layout == "web":                                       # main.py's startup font rule
        from PySide6.QtGui import QFont
        from utils.config import resolve_startup_font_size
        font = QFont(app.font())
        font.setPointSize(resolve_startup_font_size(Config._config_data, None, layout))
        app.setFont(font)
    from utils.theme_manager import ThemeManager
    ThemeManager.apply_theme(theme)
    from core.language_manager import get_language_manager
    get_language_manager().set_language("en")
    from core.ide_window import PyGameMakerIDE
    prefix = "desktop" if layout == "classic" else f"desktop-{layout}"

    def grab(widget, name):
        for _ in range(20):
            app.processEvents()
        buf = QBuffer()
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        widget.grab().save(buf, "PNG")
        _small_png(bytes(buf.data()), out / f"{prefix}_{theme}_{name}.png")

    window = PyGameMakerIDE()
    window.resize(*SIZE)
    window.show()
    grab(window, "welcome")
    window.load_project(str(project))
    grab(window, "project")
    assets = window.project_manager.current_project_data["assets"]
    window.open_object_editor(OBJECT, assets["objects"][OBJECT])
    grab(window, "object")
    window.open_room_editor(ROOM, assets["rooms"][ROOM])
    grab(window, "room")

    if theme == "default":                                   # Fusion's palette is the default theme's colours
        from PySide6.QtGui import QPalette
        pal = app.palette()
        roles = {name.lower(): getattr(QPalette.ColorRole, name) for name in (
            "Window", "WindowText", "Base", "AlternateBase", "ToolTipBase", "ToolTipText", "Text",
            "Button", "ButtonText", "BrightText", "Link", "Highlight", "HighlightedText")}
        (out / "_default_palette.json").write_text(json.dumps(
            {k: pal.color(r).name() for k, r in roles.items()}, indent=2))
    window.close()


def desktop(out: Path, layout: str = "classic"):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        project = _project(tmp / "projects")
        for theme in THEMES:
            home = tmp / f"home_{theme}"
            home.mkdir()
            env = dict(os.environ, HOME=str(home), QT_QPA_PLATFORM="offscreen",
                       SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
            subprocess.run([sys.executable, __file__, "--_desktop-theme", theme,
                            "--_project", str(project), "--out", str(out), "--layout", layout],
                           env=env, check=True)
        dark_light = json.loads((ROOT / "utils" / "themes.json").read_text(encoding="utf-8"))
        default = json.loads((out / "_default_palette.json").read_text())
        (out / "_default_palette.json").unlink()
        tokens = {"default": {"source": "Qt Fusion standard palette (the default theme sets no colours)",
                              "colors": default}}
        for name in ("light", "dark"):
            tokens[name] = {"source": "utils/themes.json", "colors": dark_light[name]["colors"]}
        (out / "colors.json").write_text(json.dumps(tokens, indent=2) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- web

def web(out: Path):
    from playwright.sync_api import sync_playwright

    class Quiet(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT / "web")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    site = f"http://127.0.0.1:{srv.server_address[1]}/index.html?lang=en"
    try:
        with tempfile.TemporaryDirectory() as tmp:
            project = _project(Path(tmp) / "projects")
            zpath = Path(tmp) / "CatchTheStar.zip"
            with zipfile.ZipFile(zpath, "w") as z:
                for f in sorted(project.rglob("*")):
                    if f.is_file():
                        z.write(f, f.relative_to(project).as_posix())
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]})
                page.on("dialog", lambda d: d.accept())
                page.goto(site)
                page.wait_for_selector("#summary")

                def shot(name):
                    page.wait_for_timeout(500)
                    _small_png(page.screenshot(), out / f"web_{name}.png")

                shot("welcome")
                page.set_input_files("#file", str(zpath))
                page.wait_for_function("document.getElementById('summary').textContent.startsWith('CatchTheStar')")
                shot("project")
                for kind, name, ready in (("objects", OBJECT, "#blocks iframe"), ("rooms", ROOM, None)):
                    row = page.locator(f"#assets section[data-kind={kind}] li").filter(
                        has=page.locator("span.name", has_text=name))
                    row.first.click()                      # a single click opens (U3)
                    if ready:
                        page.wait_for_selector(ready)
                        frame = next(f for f in page.frames if "blockly_workspace" in f.url)
                        frame.wait_for_function("document.querySelector('.blocklySvg')", timeout=20000)
                        page.wait_for_timeout(1500)
                    shot("object" if kind == "objects" else "room")
                    page.click("#closeEditor")
                browser.close()
    finally:
        srv.shutdown()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--desktop", action="store_true")
    ap.add_argument("--web", action="store_true")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--layout", choices=("classic", "web"), default="classic",
                    help="the desktop's layout (Preferences > Appearance > Layout)")
    ap.add_argument("--_desktop-theme", dest="theme", help=argparse.SUPPRESS)
    ap.add_argument("--_project", dest="project", type=Path, help=argparse.SUPPRESS)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.theme:
        _desktop_one(args.theme, args.project, args.out, args.layout)
        return
    both = not (args.desktop or args.web)
    if args.desktop or both:
        desktop(args.out, args.layout)
    if args.web or both:
        web(args.out)
    print("\n".join(sorted(str(f.relative_to(ROOT)) if f.is_relative_to(ROOT) else str(f)
                           for f in args.out.glob("*"))))


if __name__ == "__main__":
    main()
