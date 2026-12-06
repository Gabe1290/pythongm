"""The maze_3 course's reference projects (tools/maze_3_course_projects.py): every
modify task the teacher guides promise as a download exists, does in the real
engine what the handout says, and the zip on the wiki is the one the tool builds.

A variant is checked AFTER being rebuilt from the zip's files laid over a fresh
copy of the sample, which is what a teacher does with the download.
"""
import importlib.util
import io
import json
import shutil
import sys
import zipfile
from pathlib import Path

import pygame
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _maze3 import SAMPLE, count, instances, play, pos, put, put_on  # noqa: E402

spec = importlib.util.spec_from_file_location("maze_3_course_projects",
                                              ROOT / "tools" / "maze_3_course_projects.py")
mcp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mcp)

COURSE = ROOT / "docs" / "handouts" / "courses" / "maze_3"
ZIP = ROOT / "wiki" / "downloads" / "solutions" / mcp.ZIP_NAME
CAT = pos("obj_person")


def _frame(project, room=None, frames=6):
    shots = []
    play(room=room, frames=frames, project=project, watch=lambda r: shots.append(r.screen.copy()))
    return shots[-1]


def _hud_pixels(project, colour):
    frame = _frame(project, room="room1")
    return sum(1 for x in range(0, 480, 2) for y in range(482, 512, 2) if frame.get_at((x, y))[:3] == colour)


def _keep_sweets(n):
    def step(r):
        for inst in instances(r, "obj_diamond")[n:]:
            r.current_room.instances.remove(inst)
    return step


def _push(project, cat, key, block=None):
    def place(r):
        c = instances(r, "obj_person")[0]
        c.x, c.y = cat
        if block:
            b = instances(r, "obj_block")[0]
            b.x, b.y = block
    return play(room="room5", frames=40, at={3: place}, keys={10: key}, hold=6, project=project,
                watch=lambda r: (sorted((b.x, b.y) for b in instances(r, "obj_block")), CAT(r)))


def _check(name, project):
    if name == "lives_5":
        log = play(frames=20, keys={10: pygame.K_SPACE}, project=project, watch=lambda r: (r.current_room.name, r.lives))
        assert log[-1] == ("room1", 5)
    elif name == "title_moved":
        plain, moved = _frame(SAMPLE), _frame(project)
        assert moved.get_at((2, 2)) == plain.get_at((2, 2))
        assert pygame.image.tostring(moved, "RGB") != pygame.image.tostring(plain, "RGB")
    elif name == "bricks_hidden":
        plain, hidden = _frame(SAMPLE), _frame(project)
        assert pygame.image.tostring(hidden, "RGB") != pygame.image.tostring(plain, "RGB")
        assert tuple(hidden.get_at((2, 2)))[:3] == (0xc0, 0xc0, 0xc0)     # the room's Background Color
    elif name in ("speed_8", "speed_5"):
        log = play(room="room1", frames=90, keys={10: pygame.K_RIGHT}, hold=3, project=project,
                   watch=lambda r: (CAT(r), abs(instances(r, "obj_person")[0].hspeed) if CAT(r) else 0))
        assert log[-1][0] == ((64, 416) if name == "speed_8" else (192, 416))
        assert max(s for _, s in log) == (8 if name == "speed_8" else 5)
    elif name == "wall_without_parent":
        log = play(room="room1", frames=60, keys={10: pygame.K_UP}, hold=40, watch=CAT, project=project)
        assert log[-1][1] < 416
    elif name == "sweets_worth_10":
        log = play(room="room1", frames=60, at={3: put("obj_person", 224, 96)}, keys={10: pygame.K_LEFT}, hold=40,
                   watch=lambda r: r.score, project=project)
        assert log[-1] == 20
    elif name == "n_without_question":
        log = play(room="room5", frames=30, keys={10: pygame.K_n}, hold=2, project=project,
                   watch=lambda r: (r.current_room.name, getattr(r, "_runtime_notice", None)))
        notice = log[-1][1] or ("",)
        assert log[-1][0] == "room5" and "last room" in notice[0]
    elif name == "yellow_hud":
        assert _hud_pixels(project, (255, 255, 0)) > 20 and _hud_pixels(project, (255, 255, 255)) == 0
    elif name == "door_at_10":
        log = play(room="room2", frames=30, at={4: _keep_sweets(11), 15: _keep_sweets(10)},
                   watch=lambda r: (count(r, "obj_diamond"), count(r, "obj_door")), project=project)
        assert log[10] == (11, 1) and log[-1] == (10, 0)
        # "10 or fewer", not "exactly 10": skipping 10 (11 -> 9) opens it too
        log = play(room="room2", frames=30, at={4: _keep_sweets(11), 15: _keep_sweets(9)},
                   watch=lambda r: (count(r, "obj_diamond"), count(r, "obj_door")), project=project)
        assert log[-1] == (9, 0)
    elif name == "door_without_block":
        log = play(room="room2", frames=12, watch=lambda r: (count(r, "obj_diamond"), count(r, "obj_door")),
                   project=project)
        assert log[-1] == (20, 0)
    elif name == "fast_monster_lr":
        log = play(room="room3", frames=12, project=project,
                   watch=lambda r: [abs(m.hspeed) for m in instances(r, "monster_lr")])
        assert log[-1] and all(s == 8 for s in log[-1])
    elif name == "monster_parent":
        events = json.loads((project / "objects" / "obj_person.json").read_text(encoding="utf-8"))["events"]
        assert [e for e in events if "monster" in e] == ["collision_with_obj_monster"]   # one event, not three
        for monster in mcp.MONSTERS:
            log = play(room="room3", frames=30, at={6: put_on("obj_person", monster)}, project=project,
                       watch=lambda r: r.lives)
            assert log[-1] == 2, monster
    elif name == "radius_32":
        log = play(room="room4", frames=30, at={3: put_on("obj_person", "obj_trigger")},
                   watch=lambda r: (count(r, "obj_diamond"), r.score), project=project)
        assert log[-1] == (11, 15)
    elif name == "without_jumps":
        log = play(room="room4", frames=30, at={3: put_on("obj_person", "obj_trigger")},
                   watch=lambda r: (count(r, "obj_explosion"), count(r, "obj_diamond")), project=project)
        assert all(e == 0 for e, _ in log) and log[-1][1] == 10
    elif name == "cat_without_block_event":
        log = _push(project, (160, 96), pygame.K_RIGHT)
        assert (224, 96) in log[-1][0] and log[-1][1] == (164, 96)
    elif name == "without_near_flag":
        log = play(room="room5", frames=60, keys={10: pygame.K_RIGHT}, hold=30, project=project,
                   watch=lambda r: (r.current_room.name, count(r, "obj_goal")))
        assert log[-1] == ("room5", 1)
    elif name == "rocks_16":
        log = _push(project, (128, 128), pygame.K_RIGHT)
        assert (224, 128) in log[-1][0] and (192, 128) in log[-1][0]
    elif name == "rocks_left_right":
        assert (64, 320) in _push(project, (64, 352), pygame.K_UP)[-1][0]
        assert (224, 96) in _push(project, (160, 96), pygame.K_RIGHT)[-1][0]
    else:
        raise AssertionError(f"no check for {name}")


@pytest.fixture(scope="module")
def the_zip():
    return zipfile.ZipFile(io.BytesIO(ZIP.read_bytes()))


@pytest.mark.parametrize("lesson,name", [v[:2] for v in mcp.VARIANTS])
def test_the_variant_from_the_zip_does_what_the_handout_says(lesson, name, the_zip, tmp_path):
    project = tmp_path / "maze_3"
    shutil.copytree(SAMPLE, project)
    prefix = f"{lesson}/{name}/"
    files = [n for n in the_zip.namelist() if n.startswith(prefix)]
    assert files and all(f[len(prefix):] == "project.json" or f[len(prefix):].split("/")[0] in ("objects", "rooms")
                         for f in files)
    for f in files:
        (project / f[len(prefix):]).write_bytes(the_zip.read(f))
    _check(name, project)


def test_the_sample_itself_fails_each_check(tmp_path):
    """Each check is about its change: run against the plain sample, every one fails."""
    for lesson, name, *_ in mcp.VARIANTS:
        with pytest.raises(AssertionError):
            _check(name, SAMPLE)


def test_the_zip_on_the_wiki_is_current(tmp_path):
    built = mcp.build_zip(tmp_path)
    assert built.read_bytes() == ZIP.read_bytes(), "run: python tools/maze_3_course_projects.py"


def test_every_lesson_promising_reference_projects_has_some():
    lessons = {v[0] for v in mcp.VARIANTS}
    for guide in sorted(COURSE.glob("0*/teacher.en.md")):
        if "Reference projects" in guide.read_text(encoding="utf-8"):
            assert guide.parent.name in lessons, guide.parent.name


def test_the_readmes_list_every_variant_in_both_languages(the_zip):
    readme, lisezmoi = the_zip.read("README.txt").decode(), the_zip.read("LISEZMOI.txt").decode()
    for lesson, name, en, fr, _ in mcp.VARIANTS:
        assert f"{lesson}/{name}: {en}" in readme and f"{lesson}/{name}: {fr}" in lisezmoi
    assert "Fichier > Enregistrer le projet sous" in lisezmoi and "File > Save Project As" in readme
