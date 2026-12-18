"""Play examples/maze_3 in the real engine, for the maze_3 course's behaviour
tests (docs/MAZE_3_COURSE_PLAN.md: every behaviour a handout states is checked
against the running game). Not a test module itself.

    log = play(room="room2", frames=40, keys={10: pygame.K_RIGHT},
               at={3: eat_all_diamonds}, watch=lambda r: count(r, "obj_door"))

* ``room``: entered on frame 2 (None stays in the start room);
* ``keys``: {frame: key} -- the key goes down on that frame and up ``hold``
  frames later (default 3);
* ``at``: {frame: fn(runner)} -- setup steps (frames counted from the start);
* ``watch``: fn(runner) called every frame; ``play`` returns the list of its
  results, index 0 = frame 1.
``project`` may point at a modified copy of the sample (see ``copy_sample``).
"""
import json
import shutil
from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "examples" / "maze_3"


def play(room=None, frames=30, keys=None, at=None, watch=None, hold=3, project=None):
    from runtime.game_runner import GameRunner
    runner = GameRunner(str((project or SAMPLE) / "project.json"))
    runner.language = "en"
    shown = []
    runner.show_message_dialog = lambda *a, **k: shown.append(("message", a))
    runner.show_highscore_dialog = lambda *a, **k: shown.append(("highscore", a))
    runner.process_pending_messages = lambda *a, **k: None
    runner.shown_dialogs = shown
    keys, at = dict(keys or {}), dict(at or {})
    state = {"f": 0}
    releases = []
    log = []

    class _Clock:
        def tick(self, fps=0):
            state["f"] += 1
            f = state["f"]
            if f == 2 and room:
                runner.change_room(room)
            if f in at:
                at[f](runner)
            if f in keys:
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=keys[f], mod=0, unicode=""))
                releases.append((f + hold, keys[f]))
            for when, key in list(releases):
                if when == f:
                    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=0))
                    releases.remove((when, key))
            if watch:
                log.append(watch(runner))
            if f >= frames:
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
    return log


def instances(runner, name):
    return [i for i in runner.current_room.instances
            if i.object_name == name and not getattr(i, "to_destroy", False)]


def count(runner, name):
    return len(instances(runner, name))


def first(runner, name):
    return instances(runner, name)[0]


def put(name, x, y):
    """A setup step: move the first ``name`` instance to (x, y)."""
    def step(runner):
        inst = first(runner, name)
        inst.x, inst.y = x, y
    return step


def put_on(name, target, dx=0, dy=0):
    """A setup step: move the first ``name`` onto the first ``target`` (+offset)."""
    def step(runner):
        inst, dest = first(runner, name), first(runner, target)
        inst.x, inst.y = dest.x + dx, dest.y + dy
    return step


def remove_all(name):
    def step(runner):
        for inst in instances(runner, name):
            runner.current_room.instances.remove(inst)
    return step


def objects():
    """{object name: object JSON} of the sample."""
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (SAMPLE / "objects").glob("*.json")}


def room_objects(room):
    data = json.loads((SAMPLE / "rooms" / f"{room}.json").read_text(encoding="utf-8"))
    return {i.get("object_name") or i.get("object") for i in data["instances"]}


def copy_sample(dest, edit=None):
    """A copy of maze_3 in ``dest``; ``edit(objects_dir, project)`` may change it.
    The object file and project.json's embedded copy are both written."""
    dest = Path(dest) / "maze_3"
    shutil.copytree(SAMPLE, dest)
    if edit:
        project = json.loads((dest / "project.json").read_text(encoding="utf-8"))
        changed = edit(project["assets"]["objects"]) or []
        for name in changed:
            (dest / "objects" / f"{name}.json").write_text(
                json.dumps(project["assets"]["objects"][name], indent=2), encoding="utf-8")
        (dest / "project.json").write_text(json.dumps(project, indent=2), encoding="utf-8")
    return dest


def pos(name):
    """A watch: (x, y) of the first ``name`` instance, or None while there is none."""
    def watch(runner):
        found = instances(runner, name)
        return (found[0].x, found[0].y) if found else None
    return watch
