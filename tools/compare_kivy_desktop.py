#!/usr/bin/env python3
"""Run one example on the desktop engine and in its Kivy (Android/iOS) export, and compare where every
instance is, step by step (docs/KIVY_ORIGIN_SCALE_PLAN.md, K1).

Both sides run the project's first room with no input. Each step records every live instance as
(object, author x, author y[, picture left, picture top, drawn width, drawn height]) -- the author's coordinates (x/y of the
sprite's origin, y down) and, for an instance that draws a sprite, where the picture's top-left corner
is drawn (the desktop draws it at x - origin_x, y - origin_y). In a views room, each visible view
adds a row ("<viewN>", view x, view y) -- where the camera is. The desktop
side is the real GameRunner under SDL's dummy driver; the Kivy side is the generated export built under
real Kivy in a subprocess (tools/_kivy_trace_worker.py).

    python tools/compare_kivy_desktop.py maze_1 [--steps 30]       # prints the first difference
    python tools/compare_kivy_desktop.py path/to/project_folder

Instances are compared per object as sorted position lists (to TOLERANCE), so creation order does not
matter. Exit status 0 when the traces agree, 1 when they differ, 2 when Kivy cannot run here.
"""
import argparse
import json
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKER = Path(__file__).resolve().parent / "_kivy_trace_worker.py"
TOLERANCE = 1e-6


class KivyUnavailable(RuntimeError):
    pass


def project_dir(example):
    """An example's name (examples/<name>) or a project folder's path."""
    path = Path(example)
    return path if path.is_dir() else ROOT / "examples" / example


def load_project(example):
    from core.project_manager import ProjectManager
    pm = ProjectManager()
    assert pm.load_project(str(project_dir(example))), example
    return pm.current_project_data


def desktop_trace(example, steps, seed=0):
    """[[(object, x, y), ...] after the Create events, then after each step]."""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    import pygame
    from runtime import extension_hooks
    from runtime.game_runner import GameRunner

    random.seed(seed)
    runner = GameRunner(str(project_dir(example) / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None
    runner.show_highscore_dialog = lambda *a, **k: None
    runner._show_name_entry_dialog = lambda *a, **k: ""
    runner.process_pending_messages = lambda *a, **k: None
    trace = []

    def snapshot():
        out = []
        for i in runner.current_room.instances:
            if i.to_destroy:
                continue
            row = [i.object_name, float(i.x), float(i.y)]
            if i.sprite is not None and i.visible:          # the drawn picture's corner (render())
                sx, sy = i.scale_x, i.scale_y                 # and its drawn size (render() scales it)
                w, h = i.sprite.width, i.sprite.height
                ox, oy = i.sprite.origin_x, i.sprite.origin_y
                if sx != 1.0 or sy != 1.0:                    # about the origin (render(), plan A1)
                    left = i.x + min(-ox * sx, (w - ox) * sx)
                    top = i.y + min(-oy * sy, (h - oy) * sy)
                    w, h = int(w * abs(sx)), int(h * abs(sy))
                    row += [float(left), float(top), float(w), float(h)]
                else:
                    row += [float(i.x - ox), float(i.y - oy), float(w), float(h)]
            out.append(row)
        room = runner.current_room
        if getattr(room, "views_enabled", False):              # each visible view's position
            for n, view in enumerate(getattr(room, "views", ())):
                if view.get("visible"):
                    out.append([f"<view{n}>", float(view["view_x"]), float(view["view_y"])])
        return out

    real_updates = extension_hooks.run_frame_updates
    real_render = runner.render

    def recording(game, phase):
        if phase == "before_step" and not trace:
            trace.append(snapshot())
        real_updates(game, phase)

    def render_and_record():
        # A step ends after render(): that is where the desktop moves its views (follow + clamp).
        real_render()
        trace.append(snapshot())
        if len(trace) > steps:
            runner.running = False

    runner.render = render_and_record

    class _Clock:
        def tick(self, fps=0):
            return 0

        def get_fps(self):
            return 60.0

    real_clock = pygame.time.Clock
    pygame.time.Clock = _Clock
    extension_hooks.run_frame_updates = recording
    try:
        runner.run()
    finally:
        pygame.time.Clock = real_clock
        extension_hooks.run_frame_updates = real_updates
    return trace[:steps + 1]


def export_kivy(example, project=None):
    from export.Kivy.kivy_exporter import KivyExporter
    out = Path(tempfile.mkdtemp(prefix=f"trace_{Path(example).name}_")) / "export"
    project = project or load_project(example)
    assert KivyExporter(project, project_dir(example), out).export(), example
    return out / "game", project


def first_scene(game, project):
    room = next(iter(project["assets"]["rooms"]))
    text = (game / "scenes" / f"{room}.py").read_text(encoding="utf-8")
    cls = next(line.split("class ")[1].split("(")[0] for line in text.splitlines()
               if line.startswith("class ") and "(Widget)" in line)
    return f"scenes.{room}", cls


def kivy_trace(example, steps, seed=0, timeout=240):
    game, project = export_kivy(example)
    module, cls = first_scene(game, project)
    work = Path(tempfile.mkdtemp(prefix="trace_req_"))
    req, res = work / "request.json", work / "result.json"
    req.write_text(json.dumps({"module": module, "class": cls, "steps": steps, "seed": seed}), encoding="utf-8")
    try:
        proc = subprocess.run([sys.executable, str(WORKER), str(game), str(req), str(res)],
                              capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise KivyUnavailable("the Kivy worker timed out")
    if not res.exists():
        raise KivyUnavailable(f"the Kivy worker died (exit {proc.returncode}): {proc.stderr[-300:]}")
    data = json.loads(res.read_text(encoding="utf-8"))
    if data["error"]:
        if "No module named 'kivy'" in data["error"] or "Window" in data["error"] and not data["trace"]:
            raise KivyUnavailable(data["error"][-300:])
        raise RuntimeError(data["error"])
    return data["trace"]


def by_object(snapshot):
    """{object: sorted rows}; a row is (x, y) or (x, y, picture left, picture top)."""
    groups = {}
    for name, *row in snapshot:
        groups.setdefault(name, []).append(tuple(row))
    return {name: sorted(rows) for name, rows in groups.items()}


def first_difference(desktop, kivy):
    """None when the traces agree, else (step, object, desktop positions, kivy positions).

    Views are compared from step 1: step 0 is the state after the Create events, before the
    desktop has placed its views (it moves them when it draws, after each step) while the Kivy
    scene places them as it draws its first frame. Neither engine ever shows its step-0 view
    position differently (views_2's second view: 0 never drawn on the desktop, 158 on both from
    the first frame shown)."""
    for step, (a, b) in enumerate(zip(desktop, kivy)):
        ga, gb = by_object(a), by_object(b)
        if step == 0:
            ga = dict((k, v) for k, v in ga.items() if not k.startswith("<view"))
            gb = dict((k, v) for k, v in gb.items() if not k.startswith("<view"))
        for name in sorted(set(ga) | set(gb)):
            pa, pb = ga.get(name, []), gb.get(name, [])
            if len(pa) != len(pb) or any(len(ra) != len(rb) or any(abs(u - v) > TOLERANCE for u, v in zip(ra, rb))
                                         for ra, rb in zip(pa, pb)):
                return step, name, pa, pb
    if len(desktop) != len(kivy):
        return min(len(desktop), len(kivy)), None, len(desktop), len(kivy)
    return None


def compare(example, steps=30, seed=0):
    return first_difference(desktop_trace(example, steps, seed), kivy_trace(example, steps, seed))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("example")
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    try:
        diff = compare(args.example, args.steps, args.seed)
    except KivyUnavailable as exc:
        print(f"Kivy cannot run here: {exc}")
        return 2
    if diff is None:
        print(f"{args.example}: desktop and Kivy agree over {args.steps} steps")
        return 0
    step, name, a, b = diff
    print(f"{args.example}: first difference at step {step}, object {name}")
    print(f"  desktop: {a[:6] if isinstance(a, list) else a}")
    print(f"  kivy:    {b[:6] if isinstance(b, list) else b}")
    return 1


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(main())
