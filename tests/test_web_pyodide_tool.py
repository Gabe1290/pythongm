"""tools/web_pyodide.py (docs/WEB_OFFLINE_PLAN.md OF6): the web editor pins the desktop's Pyodide bytes.

No browser, no network: the pin is read from export/HTML5/pyodide_bundle.py, web/data/pyodide.json matches it, the
files are kept out of git and out of the offline list, a file with another hash is refused, and the publish
workflow fills the folder.
"""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import web_offline  # noqa: E402
import web_pyodide  # noqa: E402


def test_the_pin_is_the_desktops():
    from export.HTML5 import pyodide_bundle
    version, base, hashes = web_pyodide.pinned()
    assert version == pyodide_bundle.PYODIDE_VERSION
    assert hashes == pyodide_bundle.EXPECTED_SHA256
    assert list(hashes) == list(pyodide_bundle.CORE_FILES)
    assert base == f"https://cdn.jsdelivr.net/pyodide/v{version}/full/"


def test_the_description_is_current_and_matches_the_pin():
    assert not web_pyodide.stale()
    d = json.loads((ROOT / "web" / web_pyodide.DESCRIPTION).read_text(encoding="utf-8"))
    version, _, hashes = web_pyodide.pinned()
    assert d["version"] == version and d["folder"] == web_pyodide.FOLDER
    assert {f["name"]: f["sha256"] for f in d["files"]} == hashes
    assert d["bytes"] == sum(f["size"] for f in d["files"])
    assert {f["name"] for f in d["files"] if f["gzip"]} == {"pyodide.js", "pyodide.asm.js"}   # engine.js's format


def test_the_files_are_published_separately_and_never_listed(tmp_path):
    listed = {f["path"] for f in json.loads((ROOT / "web" / "data" / "offline.json").read_text())["files"]}
    assert web_pyodide.DESCRIPTION in listed                      # the small description is, for offline use
    assert not any(p.startswith(web_pyodide.FOLDER + "/") for p in listed)
    web = tmp_path / "web"
    (web / web_pyodide.FOLDER).mkdir(parents=True)
    (web / web_pyodide.FOLDER / "pyodide.js").write_text("x")
    (web / "index.html").write_text("<!DOCTYPE html>")
    assert web_offline.site_files(web) == ["index.html"]          # not copied by the site copy either
    assert "web/data/pyodide/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_a_file_with_another_hash_is_refused(tmp_path, monkeypatch):
    version, _, hashes = web_pyodide.pinned()
    home = tmp_path / "home"
    cache = home / ".pygamemaker" / "pyodide_cache" / version
    cache.mkdir(parents=True)
    for name in hashes:
        (cache / name).write_bytes(b"not pyodide")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(web_pyodide.urllib.request, "urlopen",
                        lambda url, timeout: pytest.fail(f"no download expected: {url}"))
    with pytest.raises(FileNotFoundError):                        # a bad cache file is not used
        web_pyodide.fill(tmp_path / "out", download=False)

    class Answer:
        def __init__(self, data): self.data = data
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return self.data
    monkeypatch.setattr(web_pyodide.urllib.request, "urlopen", lambda url, timeout: Answer(b"tampered"))
    with pytest.raises(ValueError, match="SHA-256 differs"):
        web_pyodide.fill(tmp_path / "out")
    assert not any((tmp_path / "out").iterdir())                  # nothing written


def test_good_files_are_taken_from_the_desktop_cache(tmp_path, monkeypatch):
    version, _, hashes = web_pyodide.pinned()
    real = web_pyodide.desktop_cache(version)
    if not all(web_pyodide._good(real / n, h) for n, h in hashes.items()):
        pytest.skip("needs the pinned Pyodide files in the desktop cache")
    monkeypatch.setattr(web_pyodide.urllib.request, "urlopen",
                        lambda url, timeout: pytest.fail(f"no download expected: {url}"))
    sizes = web_pyodide.fill(tmp_path / "out", download=False)
    for name, sha in hashes.items():
        assert hashlib.sha256((tmp_path / "out" / name).read_bytes()).hexdigest() == sha
    d = json.loads((ROOT / "web" / web_pyodide.DESCRIPTION).read_text(encoding="utf-8"))
    assert sizes == {f["name"]: f["size"] for f in d["files"]}


def test_the_publish_workflow_fills_the_folder_after_the_site_copy():
    wf = (ROOT / ".github" / "workflows" / "web-pages.yml").read_text(encoding="utf-8")
    copy = wf.index("python3 tools/web_offline.py --site _site")
    fill = wf.index("python3 tools/web_pyodide.py --site _site")
    upload = wf.index("upload-pages-artifact")
    assert copy < fill < upload


def test_the_published_notice_names_pyodide_and_its_licence():
    notices = (ROOT / "web" / "THIRD_PARTY_NOTICES.txt").read_text(encoding="utf-8")
    version, _, _ = web_pyodide.pinned()
    assert f"Pyodide {version}" in notices and "Mozilla Public License 2.0" in notices
    assert "https://github.com/pyodide/pyodide" in notices
    assert "THIRD_PARTY_NOTICES.txt" in web_offline.site_files()      # published with the site
