"""Run the PyGameMaker web editor from this folder: a USB stick, a shared drive, a download.

The editor cannot be opened by double-clicking index.html: browsers refuse to load its modules and data from
file:// (Chromium shows a blank page; Firefox starts but cannot load anything). It needs to be served over http,
and this script does that with nothing but Python 3:

    python3 serve.py            (Windows: py serve.py, or double-click it if .py files open with Python)

It serves THIS folder on this computer only (127.0.0.1, never the network), picks a free port, opens the
editor in the default browser, and keeps running until you close the window or press Ctrl+C.
Why not just `python -m http.server`? On Windows, Python takes file types from the registry, which can call
.js files text/plain; browsers then refuse to run the editor. This script always sends the right types.
"""
import argparse
import functools
import http.server
import socket
import sys
import threading
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent

# types the editor needs, whatever this computer's registry or /etc/mime.types says
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".json": "application/json",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".webmanifest": "application/manifest+json",
    ".cur": "image/x-icon",
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
    ".mp3": "audio/mpeg",
    ".md": "text/plain; charset=utf-8",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    # consulted before the computer's own type table (Python's mimetypes, which reads the Windows registry)
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, **TYPES}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")      # a new copy of the editor on the stick is seen at once
        super().end_headers()

    def log_message(self, *args):                          # quiet: a student does not need a request log
        pass


def make_server(port=0, folder=HERE):
    """A server for `folder` on 127.0.0.1 (port 0: any free port). Not started."""
    handler = functools.partial(Handler, directory=str(folder))
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Serve the PyGameMaker web editor on this computer.")
    ap.add_argument("--port", type=int, default=8000, help="port to use (default 8000; another free one if taken)")
    ap.add_argument("--no-browser", action="store_true", help="do not open a browser")
    args = ap.parse_args(argv)
    try:
        server = make_server(args.port)
    except OSError:                                        # port taken (another copy running?): any free port
        server = make_server(0)
    url = f"http://127.0.0.1:{server.server_address[1]}/index.html"
    print(f"PyGameMaker web editor: {url}")
    print("Leave this window open while you work. Close it, or press Ctrl+C, to stop.", flush=True)
    if not args.no_browser:
        threading.Timer(0.5, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    if sys.version_info < (3, 7):
        sys.exit("Python 3.7 or newer is needed.")
    sys.exit(main())
