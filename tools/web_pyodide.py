"""Python games offline in the web editor (docs/WEB_OFFLINE_PLAN.md OF6): the pinned Pyodide core files.

The files themselves (~14 MB) are NOT in git, as on the desktop (export/HTML5/pyodide_bundle.py keeps them in
~/.pygamemaker/pyodide_cache/). The site serves them from data/pyodide/; they are not in the offline list, so a
device stores them only when someone asks ("Make Python games work offline" in the web editor's menu).

  web/data/pyodide.json   committed and listed: version, and name / size / SHA-256 of each file. The browser
                          checks every downloaded file against it before keeping it.
  <site>/data/pyodide/    the files: filled by `--site _site` in the publish workflow, or `--web` for web/serve.py.

The version, file names and hashes are read out of export/HTML5/pyodide_bundle.py (parsed, not imported: the
export package pulls in Qt and pygame, which the publish workflow does not install), so the desktop and the web
editor pin the same bytes. Files come from the desktop's cache when it holds them, else from the pinned CDN
address; any file whose hash differs is refused. Standard library only.
"""
import argparse
import ast
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
BUNDLE = ROOT / "export" / "HTML5" / "pyodide_bundle.py"
DESCRIPTION = "data/pyodide.json"
FOLDER = "data/pyodide"
FORMAT = 1
# The two loader scripts are stored gzip-then-base64 in a game page, the rest plain base64 (the desktop export's
# EMBEDDED_PYODIDE format, read by engine.js's PythonBridge._initEmbedded).
GZIPPED = ("pyodide.js", "pyodide.asm.js")


def pinned(bundle=BUNDLE):
    """(version, base URL, {file: sha256}) as export/HTML5/pyodide_bundle.py pins them."""
    tree = ast.parse(bundle.read_text(encoding="utf-8"))
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("PYODIDE_VERSION", "CORE_FILES", "EXPECTED_SHA256"):
                values[name] = ast.literal_eval(node.value)
    version = values["PYODIDE_VERSION"]
    hashes = values["EXPECTED_SHA256"]
    assert list(hashes) == list(values["CORE_FILES"]), "pyodide_bundle.py: CORE_FILES and EXPECTED_SHA256 disagree"
    return version, f"https://cdn.jsdelivr.net/pyodide/v{version}/full/", hashes


def desktop_cache(version):
    return Path.home() / ".pygamemaker" / "pyodide_cache" / version


def _good(path, sha256):
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == sha256


def fill(dest_folder, download=True):
    """Puts every pinned file into dest_folder (checked by hash). Returns {name: size}. Raises ValueError for a
    file whose hash differs, or FileNotFoundError when a file is missing and download is False."""
    version, base, hashes = pinned()
    dest_folder = Path(dest_folder)
    dest_folder.mkdir(parents=True, exist_ok=True)
    sizes = {}
    for name, sha256 in hashes.items():
        target = dest_folder / name
        if not _good(target, sha256):
            cached = desktop_cache(version) / name
            if _good(cached, sha256):
                data = cached.read_bytes()
            elif download:
                with urllib.request.urlopen(base + name, timeout=120) as res:     # a fixed, pinned address
                    data = res.read()
            else:
                raise FileNotFoundError(f"{name}: not in {desktop_cache(version)}")
            if hashlib.sha256(data).hexdigest() != sha256:
                raise ValueError(f"{name}: SHA-256 differs from export/HTML5/pyodide_bundle.py's pin -- refused")
            target.write_bytes(data)
        sizes[name] = target.stat().st_size
    return sizes


def build_description(sizes):
    version, _, hashes = pinned()
    files = [{"name": n, "size": sizes[n], "sha256": h, "gzip": n in GZIPPED} for n, h in hashes.items()]
    return {"format": FORMAT, "version": version, "folder": FOLDER, "bytes": sum(f["size"] for f in files),
            "files": files}


def render(data):
    return json.dumps(data, indent=2) + "\n"


def stale(web=WEB):
    """True if web/data/pyodide.json does not match the pin. Sizes are compared only when the files are at hand
    (web/data/pyodide/ or the desktop's cache), so a fresh checkout without them can still check the rest."""
    path = web / DESCRIPTION
    if not path.exists():
        return True
    have = json.loads(path.read_text(encoding="utf-8"))
    version, _, hashes = pinned()
    sizes = {}
    for name, sha256 in hashes.items():
        for folder in (web / FOLDER, desktop_cache(version)):
            if _good(folder / name, sha256):
                sizes[name] = (folder / name).stat().st_size
                break
    if len(sizes) == len(hashes):
        return have != build_description(sizes)
    strip = lambda d: {**d, "bytes": None, "files": [{**f, "size": None} for f in d["files"]]}   # noqa: E731
    return strip(have) != strip(build_description({n: 0 for n in hashes}))


def write(web=WEB):
    """Rewrites web/data/pyodide.json from the files (the desktop's cache, else web/data/pyodide/); returns True
    if it changed. Without the files at hand it is left alone (stale() still checks it)."""
    version, _, hashes = pinned()
    sizes = {}
    for name, sha256 in hashes.items():
        for folder in (web / FOLDER, desktop_cache(version)):
            if _good(folder / name, sha256):
                sizes[name] = (folder / name).stat().st_size
                break
    if len(sizes) != len(hashes):
        return False
    text = render(build_description(sizes))
    path = web / DESCRIPTION
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    where = ap.add_mutually_exclusive_group(required=True)
    where.add_argument("--site", metavar="DIR", help="fill DIR/data/pyodide (the publish workflow)")
    where.add_argument("--web", action="store_true", help="fill web/data/pyodide (for web/serve.py)")
    args = ap.parse_args(argv)
    if stale():
        print(f"web/{DESCRIPTION} is stale -- run: python tools/gen_web_data.py", file=sys.stderr)
        return 1
    dest = (Path(args.site) if args.site else WEB) / FOLDER
    sizes = fill(dest)
    if sizes != {f["name"]: f["size"] for f in json.loads((WEB / DESCRIPTION).read_text())["files"]}:
        print(f"{dest}: sizes differ from web/{DESCRIPTION}", file=sys.stderr)
        return 1
    print(f"filled {dest} ({sum(sizes.values())} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
