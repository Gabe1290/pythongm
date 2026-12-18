#!/usr/bin/env python3
"""Pictures for the maze_3 course (docs/MAZE_3_COURSE_PLAN.md, U2).

Generated, never hand-taken, so they can be remade whenever the sample or the
IDE changes:

* game frames: examples/maze_3 played by the real engine (GameRunner), in a
  given room after a given number of frames, optionally after a setup step
  (e.g. move the cat onto a trigger) -> ``<name>.png``;
* event lists: an object's events and actions as the object editor's Events
  panel shows them (offscreen ObjectEventsPanel, branches open), in English and
  French -> ``events_<object>_<lang>.png``.

Each lesson declares what it needs in LESSONS below; the files land in the
lesson folder docs/handouts/courses/maze_3/<lesson>/ next to its handouts.

    python tools/maze_3_course_assets.py            # everything
    python tools/maze_3_course_assets.py 04_level2_doors

It runs under a throwaway HOME: switching the IDE language writes the config.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "examples" / "maze_3"
COURSE = ROOT / "docs" / "handouts" / "courses" / "maze_3"

# lesson folder -> {"frames": [(file, room, frames, setup)], "events": [object, ...]}
# setup: name of a function in SETUPS (runs once the room is entered), or None.
LESSONS = {
    "01_start_room": {"frames": [("start_screen", "room_start", 5, None)],
                      "events": ["controller_start"]},
    "02_level1_grid_walls": {"frames": [("level1", "room1", 5, None)],
                             "events": ["obj_person"]},
    "03_level1_score_goal": {"frames": [("level1_hud", "room1", 5, None)],
                             "events": ["obj_diamond", "obj_goal", "controller_main"]},
    "04_level2_doors": {"frames": [("level2", "room2", 5, None),
                                   ("level2_open", "room2", 8, "eat_all_diamonds")],
                        "events": ["obj_door"]},
    "05_level3_monsters": {"frames": [("level3", "room3", 5, None)],
                           "events": ["monster_lr", "monster_ud", "monster_all"]},
    "06_level4_bombs": {"frames": [("level4", "room4", 5, None),
                                   ("level4_explosion", "room4", 9, "step_on_trigger")],
                        "events": ["obj_trigger", "obj_explosion"]},
    "07_level5_blocks": {"frames": [("level5", "room5", 5, None)],
                         "events": ["obj_block", "obj_hole"]},
}


# ---------------------------------------------------------------- setups

def _instances(runner, name):
    return [i for i in runner.current_room.instances if i.object_name == name]


def eat_all_diamonds(runner):
    for inst in _instances(runner, "obj_diamond"):
        runner.current_room.instances.remove(inst)


def step_on_trigger(runner):
    cat = _instances(runner, "obj_person")[0]
    trigger = _instances(runner, "obj_trigger")[0]
    cat.x, cat.y = trigger.x, trigger.y


SETUPS = {"eat_all_diamonds": eat_all_diamonds, "step_on_trigger": step_on_trigger}


# ---------------------------------------------------------------- game frames

def game_frame(out_png, room, frames, setup=None):
    """Play maze_3 in the real engine: enter ``room``, run ``setup``, save the
    frame ``frames`` frames after entering."""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    import random
    import pygame
    from runtime.game_runner import GameRunner
    random.seed(3)          # monsters start in random directions: same picture every run
    runner = GameRunner(str(SAMPLE / "project.json"))
    runner.language = "en"
    for name in ("show_message_dialog", "show_highscore_dialog", "process_pending_messages"):
        setattr(runner, name, lambda *a, **k: None)
    state = {"f": 0, "entered": None}

    class _Clock:
        def tick(self, fps=0):
            state["f"] += 1
            f = state["f"]
            if f == 2:
                runner.change_room(room)
                state["entered"] = f
            elif state["entered"] and f == state["entered"] + 1 and setup:
                SETUPS[setup](runner)
            elif state["entered"] and f == state["entered"] + frames:
                pygame.image.save(runner.screen, str(out_png))
                runner.running = False
            return 0

        def get_fps(self):
            return 60.0

    real = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        runner.run()
    finally:
        pygame.time.Clock = real


# ---------------------------------------------------------------- event lists

def _object_events(name):
    data = json.loads((SAMPLE / "objects" / f"{name}.json").read_text(encoding="utf-8"))
    return data.get("events", {})


def event_images(jobs):
    """jobs: [(object, lang, out_png)]. One Qt application, languages switched in turn."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from core.language_manager import get_language_manager
    from events.plugin_loader import load_all_plugins
    load_all_plugins()
    from editors.object_editor.events._panel import ObjectEventsPanel
    for obj, lang, out in jobs:
        get_language_manager().set_language(lang)
        panel = ObjectEventsPanel()
        panel.load_events_data(_object_events(obj))
        tree = panel.events_tree
        tree.expandAll()
        for col in range(tree.columnCount()):
            tree.resizeColumnToContents(col)
        from PySide6.QtCore import Qt
        tree.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        tree.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        widths = [max(tree.sizeHintForColumn(c), tree.header().sectionSizeHint(c)) + 24
                  for c in range(tree.columnCount())]
        for c, w in enumerate(widths):
            tree.setColumnWidth(c, w)
        width = max(520, sum(widths) + 8)
        tree.setFixedSize(width, 2000)          # tall enough to lay every row out
        tree.show()
        app.processEvents()
        last, it = None, tree.topLevelItem(0)
        while it is not None:                   # the last visible row
            last, it = it, tree.itemBelow(it)
        bottom = tree.visualItemRect(last).bottom() if last else 0
        tree.setFixedSize(width, bottom + tree.header().height() + 10)
        app.processEvents()
        tree.grab().save(str(out))
        tree.hide()
        panel.deleteLater()
        app.processEvents()


# ---------------------------------------------------------------- driver

def build(lessons=None):
    made = []
    jobs = []
    for lesson, spec in LESSONS.items():
        if lessons and lesson not in lessons:
            continue
        folder = COURSE / lesson
        folder.mkdir(parents=True, exist_ok=True)
        for name, room, frames, setup in spec["frames"]:
            out = folder / f"{name}.png"
            # each game in its own process: pygame.quit() at the end of a run
            subprocess.run([sys.executable, __file__, "--frame", str(out), room, str(frames), setup or ""],
                           check=True, env=os.environ.copy())
            made.append(out)
        for obj in spec["events"]:
            for lang in ("en", "fr"):
                jobs.append((obj, lang, folder / f"events_{obj}_{lang}.png"))
    if jobs:
        subprocess.run([sys.executable, __file__, "--events", json.dumps([[o, l, str(p)] for o, l, p in jobs])],
                       check=True, env=os.environ.copy())
        made.extend(p for _, _, p in jobs)
    return made


def _private_home():
    if not os.environ.get("PYGM_COURSE_ASSETS_HOME"):
        home = tempfile.mkdtemp(prefix="maze3_course_home_")
        os.environ["HOME"] = home
        os.environ["PYGM_COURSE_ASSETS_HOME"] = home


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    _private_home()
    if sys.argv[1:2] == ["--frame"]:
        out, room, frames, setup = sys.argv[2:6]
        game_frame(Path(out), room, int(frames), setup or None)
    elif sys.argv[1:2] == ["--events"]:
        event_images([tuple(job) for job in json.loads(sys.argv[2])])
        os._exit(0)
    else:
        for p in build(sys.argv[1:] or None):
            print(p.relative_to(ROOT))
