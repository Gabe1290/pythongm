"""The web editor's offline list, web/data/offline.json (docs/WEB_OFFLINE_PLAN.md, unit OF1).

The service worker (OF2) caches exactly the files in this list on the first visit, so the editor works
without a connection only if the list is complete. The publish workflow copies the site through the same
code (tools/web_offline.py --site), so what is published and what is listed cannot drift apart.
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
WORKFLOW = ROOT / ".github" / "workflows" / "web-pages.yml"
sys.path.insert(0, str(ROOT / "tools"))

import web_offline  # noqa: E402

LANGS = ("en", "de", "es", "fr", "it", "pl", "pt", "ru", "sl", "uk")


@pytest.fixture(scope="module")
def listed():
    data = json.loads((WEB / "data" / "offline.json").read_text(encoding="utf-8"))
    return data, {f["path"] for f in data["files"]}


def test_the_list_is_fresh():
    assert not web_offline.is_stale(), "web/data/offline.json is stale -- run: python tools/gen_web_data.py"


def test_every_listed_file_exists_with_that_size_and_hash(listed):
    data, _ = listed
    assert data["files"], "the list is empty"
    for f in data["files"]:
        body = web_offline.content(WEB / f["path"])
        assert len(body) == f["size"], f["path"]
        assert hashlib.sha256(body).hexdigest() == f["sha256"], f["path"]
    assert data["bytes"] == sum(f["size"] for f in data["files"])
    assert [f["path"] for f in data["files"]] == sorted(f["path"] for f in data["files"])


def test_the_list_is_the_published_site_and_nothing_else(listed):
    _, paths = listed
    assert paths == set(web_offline.site_files()) - set(web_offline.NOT_LISTED)
    for p in paths:
        top = p.split("/")[0]
        assert top not in ("test", "lessons", "__pycache__"), p
        assert p not in ("package.json", "serve.py", "README.md", "data/offline.json", "sw.js"), p
        assert not p.endswith(".pyc"), p


def test_the_workflow_publishes_through_the_same_list():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "python3 tools/web_offline.py --site _site" in text
    assert "cp -r web/" not in text, "the site must be copied by tools/web_offline.py, not by hand"


def _imports(js, base):
    """Relative modules a file imports, statically or with import()."""
    text = js.read_text(encoding="utf-8")
    for m in re.finditer(r"""(?:\bfrom\s*|\bimport\s*\(\s*|^\s*import\s+)['"](\.{1,2}/[^'"]+)['"]""", text, re.M):
        yield (js.parent / m.group(1)).resolve().relative_to(base.resolve()).as_posix()


def test_every_module_the_editor_loads_is_listed(listed):
    _, paths = listed
    assert "index.html" in paths
    start = re.findall(r'<script[^>]*src="([^"]+)"', (WEB / "index.html").read_text(encoding="utf-8"))
    assert start == ["src/app.js"]
    seen, todo = set(), list(start)
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        assert p in paths, f"{p} is loaded by the editor but not listed"
        todo.extend(_imports(WEB / p, WEB))
    assert len(seen) > 40                                   # really walked the module graph
    for href in re.findall(r'<link[^>]*href="([^"]+)"', (WEB / "index.html").read_text(encoding="utf-8")):
        if not href.startswith(("http:", "https:", "data:")):
            assert href in paths, href


def test_every_file_the_editor_fetches_is_listed(listed):
    _, paths = listed
    wanted = [f"data/{n}.json" for n in ("actions", "editions", "events", "blank_project")]
    wanted += [f"data/i18n/{lang}.json" for lang in LANGS if lang != "en"]
    wanted += [f"data/runtime/{n}" for n in ("template.html", "engine.js", "pako.min.js", "notices.json")]
    wanted += ["data/tutorials/index.json"]
    for p in wanted:
        assert p in paths, p


def test_the_blockly_page_and_everything_it_loads_are_listed(listed):
    _, paths = listed
    page = WEB / "data" / "blockly" / "blockly_workspace.html"
    assert "data/blockly/blockly_workspace.html" in paths
    scripts = re.findall(r'<script[^>]*src="([^"]+)"', page.read_text(encoding="utf-8"))
    local = [s for s in scripts if not s.startswith("qrc:")]   # qrc: exists only inside the desktop's Qt
    assert len(local) >= 6
    for s in local:
        assert f"data/blockly/{s}" in paths, s
    for lang in LANGS:                                      # web/src/object_editor.js: lib/msg/<lang>.js
        if lang != "en":
            assert f"data/blockly/lib/msg/{lang}.js" in paths, lang
    media = [p.relative_to(WEB).as_posix() for p in (WEB / "data" / "blockly" / "lib" / "media").iterdir()]
    assert media
    for p in media:
        assert p in paths, p


def test_every_lesson_page_picture_and_thumbnail_is_listed(listed):
    _, paths = listed
    root = WEB / "data" / "tutorials"
    index = json.loads((root / "index.json").read_text(encoding="utf-8"))
    pages = 0
    for lang, lessons in index["languages"].items():
        for lesson in lessons:
            for page in lesson["pages"]:
                p = f"data/tutorials/{lang}/{lesson['folder']}/{page}"
                assert p in paths, p
                pages += 1
                # A page is shown with <base href="data/tutorials/">, so its pictures resolve from there.
                html = (WEB / p).read_text(encoding="utf-8")
                for ref in re.findall(r'(?:src|href)="([^"#]+)"', html):
                    if not ref.startswith(("http:", "https:", "mailto:", "data:")):
                        assert f"data/tutorials/{ref}" in paths, f"{p} -> {ref}"
    assert pages > 100
    for folder, names in index["pictures"].items():
        for name in names:
            assert f"data/tutorials/pictures/{folder}/{name}" in paths, name


# --- the version and the site copy, on a throwaway copy of web/ -----------------------------------

@pytest.fixture()
def web_copy(tmp_path):
    copy = tmp_path / "web"
    shutil.copytree(WEB, copy, ignore=shutil.ignore_patterns("__pycache__"))
    return copy


def test_the_version_follows_the_content(web_copy):
    first = web_offline.build(web_copy)
    assert web_offline.build(web_copy) == first             # nothing changed, same version
    target = web_copy / "data" / "runtime" / "engine.js"
    target.write_bytes(target.read_bytes() + b"// changed\n")
    assert web_offline.build(web_copy)["version"] != first["version"]


def test_a_new_or_excluded_file(web_copy):
    first = web_offline.build(web_copy)
    (web_copy / "test" / "extra.test.js").write_text("x", encoding="utf-8")
    (web_copy / "lessons" / "extra.html").write_text("x", encoding="utf-8")
    (web_copy / "sw.js").write_text("x", encoding="utf-8")
    assert web_offline.build(web_copy) == first             # excluded or not listed: no new version
    (web_copy / "src" / "extra.js").write_text("x", encoding="utf-8")
    after = web_offline.build(web_copy)
    assert after["version"] != first["version"]
    assert "src/extra.js" in {f["path"] for f in after["files"]}


def test_a_windows_checkout_gives_the_same_list(web_copy):
    first = web_offline.build(web_copy)
    for rel in ("index.html", "src/app.js", "data/actions.json"):
        f = web_copy / rel
        f.write_bytes(f.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert web_offline.build(web_copy) == first


def test_the_site_copy_refuses_a_stale_list_and_otherwise_copies_the_site(web_copy, tmp_path):
    web_offline.write(web_copy)
    site = web_offline.copy_site(tmp_path / "site", web_copy)
    got = sorted(p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file())
    assert got == web_offline.site_files(web_copy)
    assert "data/offline.json" in got and "index.html" in got
    assert not any(p.startswith(("test/", "lessons/")) or p in ("package.json", "serve.py", "README.md") for p in got)
    (web_copy / "src" / "app.js").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="stale"):
        web_offline.copy_site(tmp_path / "site2", web_copy)


def test_the_command_line_check(web_copy, monkeypatch, capsys):
    monkeypatch.setattr(web_offline, "WEB", web_copy)
    monkeypatch.setattr(web_offline.build, "__defaults__", (web_copy,))
    monkeypatch.setattr(web_offline.is_stale, "__defaults__", (web_copy,))
    monkeypatch.setattr(web_offline.write, "__defaults__", (web_copy,))
    assert web_offline.main([]) == 0
    assert web_offline.main(["--check"]) == 0
    (web_copy / "index.html").write_text("changed", encoding="utf-8")
    assert web_offline.main(["--check"]) == 1
    assert "STALE: web/data/offline.json" in capsys.readouterr().out
