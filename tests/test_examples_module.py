"""utils/examples.py: scratch copies, manifest, untouched-copy detection (classroom plan A)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils import examples as ex


def _project(folder: Path, extra=None):
    folder.mkdir(parents=True)
    data = {"name": folder.name, "modified": "2026-01-01", "assets": {"rooms": {}}}
    (folder / "project.json").write_text(json.dumps(data), encoding="utf-8")
    (folder / "sprites").mkdir()
    (folder / "sprites" / "a.png").write_bytes(b"\x89PNG-fake")
    for name, content in (extra or {}).items():
        (folder / name).write_text(content, encoding="utf-8")
    return folder


def test_open_example_copy_is_fresh_marked_and_outside_documents(tmp_path):
    src = _project(tmp_path / "bundle" / "maze_1")
    scratch = tmp_path / "scratch"
    first = ex.open_example_copy(src, scratch)
    (first / "junk.txt").write_text("student edit", encoding="utf-8")
    second = ex.open_example_copy(src, scratch)
    assert first == second == scratch / "maze_1"
    assert not (second / "junk.txt").exists()          # rebuilt: no _2, no stale edits
    assert ex.marker_example(second) == "maze_1"
    assert ex.is_scratch_path(second, scratch) and not ex.is_scratch_path(src, scratch)
    assert not (src / ex.MARKER).exists()              # the bundle is never touched


def test_promote_scratch_drops_the_marker(tmp_path):
    src = _project(tmp_path / "bundle" / "maze_1")
    copy = ex.open_example_copy(src, tmp_path / "scratch")
    mine = ex.promote_scratch(copy, tmp_path / "Documents" / "maze_1")
    assert (mine / "project.json").exists() and ex.marker_example(mine) is None


def test_wipe_scratch(tmp_path):
    src = _project(tmp_path / "bundle" / "maze_1")
    ex.open_example_copy(src, tmp_path / "scratch")
    ex.wipe_scratch(tmp_path / "scratch")
    assert not (tmp_path / "scratch").exists()


def test_strip_copy_suffix():
    assert ex.strip_copy_suffix("maze_1_3") == "maze_1"
    assert ex.strip_copy_suffix("maze_1") == "maze_1"       # "_1" is part of the real name
    assert ex.strip_copy_suffix("maze_1_1") == "maze_1_1"


def test_untouched_copies_are_found_and_edited_ones_are_not(tmp_path):
    bundle = tmp_path / "examples"
    _project(bundle / "maze_1")
    docs = tmp_path / "Documents"
    _project(docs / "maze_1")                                   # identical
    same_but_resaved = _project(docs / "maze_1_2")              # only a timestamp differs
    data = json.loads((same_but_resaved / "project.json").read_text(encoding="utf-8"))
    data["modified"] = "2026-12-18"
    data["name"] = "maze_1"
    (same_but_resaved / "project.json").write_text(json.dumps(data, indent=4), encoding="utf-8")
    edited = _project(docs / "maze_1_3", {"notes.txt": "mine"})  # student added a file
    changed = _project(docs / "maze_1_4")
    (changed / "sprites" / "a.png").write_bytes(b"different")    # student redrew a sprite
    _project(docs / "my_own_game")
    found = {p.name: name for p, name in ex.untouched_example_copies(docs, bundle)}
    assert found == {"maze_1": "maze_1", "maze_1_2": "maze_1"}
    assert edited.exists() and changed.exists()


def test_manifest_round_trip(tmp_path):
    (tmp_path / "index.json").write_text(json.dumps({"examples": [
        {"folder": "maze_1", "title": "Maze — Level 1", "theme": "Maze"},
        {"folder": "bad"}, "junk"]}), encoding="utf-8")
    assert ex.sample_projects(tmp_path) == [("examples/maze_1", "Maze — Level 1")]
    assert list(ex.themes(tmp_path)) == ["Maze"]
    assert ex.load_manifest(tmp_path / "missing") == []
