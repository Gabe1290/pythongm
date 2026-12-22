#!/usr/bin/env python3
"""The web editor's published site and its offline list (docs/WEB_OFFLINE_PLAN.md, unit OF1).

One place decides which files of web/ are the published site; both the Pages workflow (which
copies them with --site) and the offline list use it, so what is published and what the service
worker caches can never drift apart.

    web/data/offline.json   {"format", "version", "bytes", "files": [{"path", "size", "sha256"}]}
    web/sw.js               the service worker (hand-written); only its VERSION line is written here
                            every file of the site the editor may load, for the service worker to
                            cache on the first visit (D2). "version" is a hash of the list, so any
                            change to any file makes a new version and an unchanged site does not (D3).

Usage (from the repo root; standard library only, so the workflow needs no set-up):
    python tools/web_offline.py               # rewrite web/data/offline.json
    python tools/web_offline.py --check       # exit 1 if it is stale
    python tools/web_offline.py --site DIR    # copy the published site into DIR (refuses if stale)

Hashes and sizes are of the content with CRLF turned into LF for text files, so a Windows checkout
(git may give it CRLF) agrees with the Linux runner that publishes. tools/gen_web_data.py rewrites
the list after writing the other data, so regenerating the data never leaves it stale.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
LIST_NAME = "data/offline.json"
FORMAT = 1

# Not published at all: the editor's tests and their package file, the lesson sources (they are
# compiled into data/tutorials/ by gen_web_data), the local test server and its README.
EXCLUDED_DIRS = ("test", "lessons", "__pycache__")
EXCLUDED_FILES = ("package.json", "serve.py", "README.md")
# Published, but not in the list: the list itself, and the service worker (the browser fetches and
# updates its worker on its own; caching it would only get in the way).
NOT_LISTED = (LIST_NAME, "sw.js")
# Published, but neither copied nor listed here: the Python runtime for Python games offline (~14 MB, OF6). It is
# not in git; tools/web_pyodide.py --site fills it after this copy, and a device stores it only when asked.
SEPARATE_FOLDERS = ("data/pyodide/",)
WORKER = "sw.js"
VERSION_LINE = re.compile(r"^const VERSION = '([0-9a-f]*)';$", re.M)
TEXT_SUFFIXES = (".html", ".js", ".json", ".css", ".svg", ".txt", ".webmanifest", ".md")


def site_files(web=WEB):
    """Every published file, as sorted paths relative to web/ with forward slashes."""
    out = []
    for f in web.rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(web).as_posix()
        parts = rel.split("/")
        if (parts[0] in EXCLUDED_DIRS or "__pycache__" in parts or rel in EXCLUDED_FILES or f.suffix == ".pyc"
                or rel.startswith(SEPARATE_FOLDERS)):
            continue
        out.append(rel)
    return sorted(out)


def content(path):
    """The bytes the list describes: CRLF -> LF for text files, as published from Linux."""
    data = Path(path).read_bytes()
    if Path(path).suffix.lower() in TEXT_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return data


def build(web=WEB):
    files = []
    for rel in site_files(web):
        if rel in NOT_LISTED:
            continue
        data = content(web / rel)
        files.append({"path": rel, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    digest = hashlib.sha256("".join(f"{f['path']}\t{f['sha256']}\n" for f in files).encode("utf-8"))
    return {"format": FORMAT, "version": digest.hexdigest()[:16],
            "bytes": sum(f["size"] for f in files), "files": files}


def render(data):
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def worker_version(web=WEB):
    """The VERSION written in sw.js (None without a worker or its line)."""
    f = web / WORKER
    m = f.is_file() and VERSION_LINE.search(f.read_text(encoding="utf-8"))
    return m.group(1) if m else None


def write(web=WEB):
    data = build(web)
    with open(web / LIST_NAME, "w", encoding="utf-8", newline="\n") as f:
        f.write(render(data))
    # The browser installs a new worker only when sw.js changes, so it carries the list's version.
    worker = web / WORKER
    if worker.is_file():
        text = worker.read_text(encoding="utf-8")
        if not VERSION_LINE.search(text):
            raise ValueError(f"web/{WORKER} has no line: const VERSION = '...';")
        new = VERSION_LINE.sub(f"const VERSION = '{data['version']}';", text, count=1)
        if new != text:
            with open(worker, "w", encoding="utf-8", newline="\n") as f:
                f.write(new)


def is_stale(web=WEB):
    f = web / LIST_NAME
    if not f.is_file():
        return True
    data = build(web)
    if json.loads(f.read_text(encoding="utf-8")) != data:
        return True
    return (web / WORKER).is_file() and worker_version(web) != data["version"]


def copy_site(dest, web=WEB):
    """Copies the published site into dest; refuses (ValueError) if the offline list is stale, so a
    publish can never ship a list that does not match its files."""
    if is_stale(web):
        raise ValueError(f"web/{LIST_NAME} is stale -- run: python tools/gen_web_data.py")
    dest = Path(dest)
    for rel in site_files(web):
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(web / rel, dest / rel)
    return dest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if web/data/offline.json is stale")
    ap.add_argument("--site", metavar="DIR", help="copy the published site into DIR")
    args = ap.parse_args(argv)
    if args.check:
        if is_stale():
            print(f"STALE: web/{LIST_NAME} -- run: python tools/gen_web_data.py")
            return 1
        return 0
    if args.site:
        try:
            copy_site(args.site)
        except ValueError as e:
            print(f"ERROR: {e}")
            return 1
        print(f"copied {len(site_files())} files into {args.site}")
        return 0
    write()
    print(f"wrote web/{LIST_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
