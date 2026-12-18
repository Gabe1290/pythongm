"""Recent means "mine" (classroom plan A5)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils import examples
from utils import recent_projects as rp


def _project(folder: Path, assets=None):
    folder.mkdir(parents=True)
    (folder / "project.json").write_text(json.dumps({"name": folder.name, "assets": assets or {}}),
                                         encoding="utf-8")
    return str(folder)


def test_empty_project_detection(tmp_path):
    empty = _project(tmp_path / "e", {"objects": {}, "rooms": {}, "sprites": {}})
    full = _project(tmp_path / "f", {"rooms": {"room_a": {}}})
    assert rp.is_empty_project(Path(empty)) is True
    assert rp.is_empty_project(Path(full)) is False
    (tmp_path / "broken").mkdir()
    (tmp_path / "broken" / "project.json").write_text("{not json", encoding="utf-8")
    assert rp.is_empty_project(tmp_path / "broken") is False     # unreadable: never hidden


def test_prune_keeps_only_the_students_own_existing_projects(tmp_path):
    bundle = tmp_path / "examples"
    ex = _project(bundle / "maze_1", {"rooms": {"r": {}}})
    scratch = tmp_path / "scratch"
    copy = examples.open_example_copy(Path(ex), scratch)
    mine = _project(tmp_path / "docs" / "mine", {"rooms": {"r": {}}})
    empty = _project(tmp_path / "docs" / "new_one", {})
    gone = str(tmp_path / "docs" / "deleted")
    kept = rp.prune([str(copy), ex, mine, empty, gone, mine], scratch=scratch, bundle=bundle)
    assert kept == [mine]


def test_the_open_empty_project_stays_but_an_open_example_never_does(tmp_path):
    bundle = tmp_path / "examples"
    ex = _project(bundle / "maze_1", {"rooms": {"r": {}}})
    scratch = tmp_path / "scratch"
    copy = str(examples.open_example_copy(Path(ex), scratch))
    empty = _project(tmp_path / "docs" / "new_one", {})
    assert rp.prune([empty], current=empty, scratch=scratch, bundle=bundle) == [empty]
    assert rp.prune([copy], current=copy, scratch=scratch, bundle=bundle) == []


def test_a_saved_copy_of_an_example_is_a_normal_project(tmp_path):
    bundle = tmp_path / "examples"
    ex = _project(bundle / "maze_1", {"rooms": {"r": {}}})
    scratch = tmp_path / "scratch"
    copy = examples.open_example_copy(Path(ex), scratch)
    mine = examples.promote_scratch(copy, tmp_path / "docs" / "maze_1")
    assert rp.prune([str(mine)], scratch=scratch, bundle=bundle) == [str(mine)]
