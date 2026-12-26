"""examples/index.json is the one list of bundled examples (classroom plan A2)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils import examples

ROOT = Path(__file__).resolve().parent.parent
# examples that ship but are deliberately not offered on the Welcome tab (see welcome_tab.py)
NOT_LISTED = {"block_world_1", "block_world_2", "block_world_3", "multiplayer_lan_1"}


def test_every_manifest_entry_is_a_real_project():
    for entry in examples.load_manifest():
        assert (ROOT / "examples" / entry["folder"] / "project.json").is_file(), entry
        assert entry["title"] and entry["theme"]


def test_every_shipped_example_is_listed_or_deliberately_not():
    listed = {e["folder"] for e in examples.load_manifest()}
    shipped = {p.name for p in (ROOT / "examples").iterdir() if (p / "project.json").exists()}
    assert shipped - listed == NOT_LISTED & shipped
    assert len(listed) == len(examples.load_manifest())          # no duplicates


def test_welcome_tab_lists_what_the_manifest_lists():
    from widgets.welcome_tab import SAMPLE_PROJECTS
    assert SAMPLE_PROJECTS == examples.sample_projects()
    assert len(SAMPLE_PROJECTS) == 38   # +reseau_5 (2026-12-26)


def test_tutorials_and_examples_never_mix():
    """Two folders, one meaning each: no lesson page under examples/, no project under Tutorials/."""
    assert not list((ROOT / "examples").glob("*/*.html")) or all(
        "README" in p.name for p in (ROOT / "examples").glob("*/*.html"))
    assert not list((ROOT / "Tutorials").rglob("project.json"))
    data = json.loads((ROOT / "examples" / "index.json").read_text(encoding="utf-8"))
    assert data["format"] == 1
