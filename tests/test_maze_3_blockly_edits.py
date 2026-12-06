"""The maze_3 Blockly course's modify tasks, done with blocks, do what the handouts say
(docs/MAZE_3_BLOCKLY_COURSE_PLAN.md, B2).

tools/maze_3_blockly_edits.py does each task in the real Blockly page (change
a value, delete a block, take blocks out of an If, delete an event) and reads
back the events Blockly generates -- what the IDE saves. Here each object so
edited goes into a copy of the sample and runs in the real engine against the
check of the matching reference project of the first course.
"""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pygame  # noqa: E402

from _maze3 import SAMPLE, play  # noqa: E402
from test_maze_3_course_projects import _check, mcp  # noqa: E402

spec = importlib.util.spec_from_file_location("maze_3_blockly_edits", ROOT / "tools" / "maze_3_blockly_edits.py")
edits = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edits)


def _webengine_runs():
    try:
        import PySide6.QtWebEngineWidgets  # noqa: F401
    except Exception:
        return False
    from editors.object_editor.blockly_widget import qtwebengine_missing_libraries
    return not qtwebengine_missing_libraries()


pytestmark = pytest.mark.skipif(not _webengine_runs(), reason="QtWebEngine can't run here")


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    return edits.generate(tmp_path_factory.mktemp("blockly_edits") / "edits.json")


def _monster_parents(objs):
    """The part of the monster_parent task done outside Blockly: create obj_monster
    (resource tree) and make it the parent of the three monsters (Parent: box)."""
    objs.update(json.loads(json.dumps(edits.NEW_OBJECTS)))
    for m in mcp.MONSTERS:
        objs[m]["parent"] = "obj_monster"
    return ["obj_monster", *mcp.MONSTERS]


# task -> what the student does outside the blocks, before the Blockly edit
OUTSIDE_BLOCKLY = {"monster_parent": _monster_parents}


def _project_with(tmp_path, obj, events, task=None):
    project = tmp_path / "maze_3"
    shutil.copytree(SAMPLE, project)
    if task in OUTSIDE_BLOCKLY:
        mcp._edit_objects(project, OUTSIDE_BLOCKLY[task])

    def change(objs):
        objs[obj]["events"] = events
        return [obj]
    mcp._edit_objects(project, change)
    return project


def _lives_after_space(project):
    return play(frames=20, keys={10: pygame.K_SPACE}, project=project,
                watch=lambda r: (r.current_room.name, r.lives))[-1]


# This course's own "Stuck?" cases: what the handout says happens.
STUCK = {
    # Set lives to 5, but dragged out of "When created": the block is in no
    # event, so the game keeps its default 3 lives.
    "loose_lives_5": lambda project: _lives_after_space(project) == ("room1", 3),
}


def _check_task(task, project):
    if task in STUCK:
        assert STUCK[task](project), task
    else:
        _check(task, project)


def test_every_task_has_a_check():
    variants = {(v[0], v[1]) for v in mcp.VARIANTS}
    for lesson, task, *_ in edits.TASKS:
        assert (lesson, task) in variants or task in STUCK, task


@pytest.mark.parametrize("lesson,task,obj", [t[:3] for t in edits.TASKS])
def test_the_task_done_in_blockly_does_what_the_handout_says(lesson, task, obj, generated, tmp_path):
    result = generated[task]
    assert "error" not in result, result.get("error")
    _check_task(task, _project_with(tmp_path, obj, result["events"], task))


def test_a_loose_block_is_in_no_event(generated):
    actions = generated["loose_lives_5"]["events"]["create"]["actions"]
    assert "set_lives" not in [a["action"] for a in actions]


def test_unedited_blockly_output_fails_every_check(generated, tmp_path):
    """The checks see the edit, not Blockly's way of writing the events: the
    object as Blockly generates it WITHOUT the edit fails each one."""
    plain = edits.generate_unedited(tmp_path / "plain.json")
    for lesson, task, obj, _ops in edits.TASKS:
        if task in STUCK:
            continue           # a Stuck? case may well match the plain sample
        with pytest.raises(AssertionError):
            _check(task, _project_with(tmp_path / task, obj, plain[task]["events"], task))


def test_a_loose_emptied_if_block_is_in_no_event(generated):
    """Lesson 3 leaves the emptied If next room exists loose on the workspace:
    Key press N then holds Go to next room alone."""
    assert generated["n_without_question"]["events"]["keyboard_press"]["n"]["actions"] == [
        {"action": "next_room", "parameters": {}}]
