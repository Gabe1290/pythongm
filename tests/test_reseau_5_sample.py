"""The reseau_5 sample -- "Dessine ensemble" (draw together), plan D.

Pure message passing (Tier A): each machine draws its own dots and sends every
new point as a network message; the others create the same dot when it
arrives. Two real GameRunners talk over 127.0.0.1; the mouse goes through the
real input dispatcher (press / motion / held step / release).
"""
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from conftest import skip_without_pygame

pytestmark = skip_without_pygame

import pygame  # noqa: E402
pygame.init()

from events.plugin_loader import load_all_plugins  # noqa: E402
from runtime.action_executor import ActionExecutor  # noqa: E402
from runtime import extension_hooks  # noqa: E402
from extensions.multiplayer_lan.state import peek_multiplayer  # noqa: E402

SAMPLE = REPO_ROOT / "examples" / "reseau_5"
PROJECT_JSON = str(SAMPLE / "project.json")


def _gen():
    import importlib.util
    spec = importlib.util.spec_from_file_location("gen_reseau_5", REPO_ROOT / "tools" / "gen_reseau_5.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _init(runner):
    assert runner.load_project_data_only(PROJECT_JSON)
    start = runner.find_starting_room()
    runner.current_room = runner.rooms[start]
    runner._visited_rooms.add(start)
    runner.screen = None                      # headless: the connect flow returns "start"
    c = _ctrl(runner)
    c.action_executor.execute_event(c, "create", c._cached_object_data["events"])


def _ctrl(runner):
    c = next(i for i in runner.current_room.instances if i.object_name == "obj_ctrl")
    if getattr(c, "_cached_object_data", None) is None:
        c.set_object_data(runner.project_data["assets"]["objects"]["obj_ctrl"])
    return c


def _dots(runner):
    return [i for i in runner.current_room.instances
            if i.object_name == "obj_dot" and not getattr(i, "to_destroy", False)]


def _points(runner):
    return sorted((round(d.x), round(d.y), int(d.image_index)) for d in _dots(runner))


def _tick(*runners):
    for r in runners:
        extension_hooks.run_frame_updates(r, "before_step")
    for r in runners:
        extension_hooks.run_frame_updates(r, "after_update")


def _run_sub(inst, event_key, sub_key, **override):
    import copy
    data = copy.deepcopy(inst._cached_object_data["events"][event_key][sub_key]["actions"])

    def _walk(actions):
        for a in actions:
            params = a.get("parameters", {})
            for k, v in override.items():
                if k in params:
                    params[k] = v
            _walk(params.get("then_actions") or [])
            _walk(params.get("else_actions") or [])
    _walk(data)
    inst.action_executor.execute_action_list(inst, data)


def _stroke(runner, points, *others):
    """Draw a stroke through the real mouse path, one point per step."""
    c = _ctrl(runner)
    runner.handle_mouse_press(1, points[0])
    for p in points:
        runner.handle_mouse_motion(p)
        runner._process_mouse_step(c)
        _tick(runner, *others)
    runner.handle_mouse_release(1, points[-1])


def _wait(cond, *runners, seconds=3.0):
    deadline = time.time() + seconds
    while time.time() < deadline and not cond():
        _tick(*runners)
        time.sleep(0.02)
    return cond()


def _close(*runners):
    for r in runners:
        s = peek_multiplayer(r.current_room)
        for k in ("session", "beacon", "listener"):
            o = (s or {}).get(k)
            if o is not None:
                try:
                    (o.close if k == "session" else o.stop)()
                except Exception:
                    pass
    extension_hooks.clear_frame_updates()
    load_all_plugins(ActionExecutor())


class TestSample:
    def test_the_committed_sample_is_what_the_generator_writes(self, tmp_path):
        out = _gen().build(tmp_path / "reseau_5")
        for rel in ("project.json", "objects/obj_ctrl.json", "objects/obj_dot.json",
                    "rooms/room0.json", "sprites/spr_dot.json"):
            assert (out / rel).read_text(encoding="utf-8") == (SAMPLE / rel).read_text(encoding="utf-8"), rel

    def test_listed_hidden_from_beginners_and_smoked(self):
        import json
        index = json.loads((REPO_ROOT / "examples" / "index.json").read_text(encoding="utf-8"))
        entry = next(e for e in index["examples"] if e.get("folder") == "reseau_5")
        assert entry["theme"] == "Network"
        from tools.smoke_run_samples import SAMPLES
        assert "reseau_5" in SAMPLES
        from config.editions import EDITIONS
        assert "reseau_5" not in EDITIONS["beginner"]["sample_folders"]

    def test_guides_exist_in_english_and_french(self):
        assert "message" in (SAMPLE / "README.md").read_text(encoding="utf-8")
        fr = (SAMPLE / "README.fr.md").read_text(encoding="utf-8")
        assert "é" in fr and "à" in fr

    def test_alone_it_draws_nothing(self):
        from runtime.game_runner import GameRunner
        r = GameRunner(PROJECT_JSON); r.language = "en"; _init(r)
        try:
            _stroke(r, [(100, 100), (104, 100)])
            assert _dots(r) == []                       # not connected: the stroke waits
        finally:
            _close(r)


class TestDrawTogether:
    def test_strokes_cross_both_ways_in_each_players_colour(self):
        from runtime.game_runner import GameRunner
        host = GameRunner(PROJECT_JSON); host.language = "en"; _init(host)
        client = None
        try:
            _run_sub(_ctrl(host), "keyboard_press", "h")
            _tick(host)
            hst = peek_multiplayer(host.current_room)
            assert hst and hst["session"].mode == "host"
            port = hst["session"].bound_port

            client = GameRunner(PROJECT_JSON); client.language = "en"; _init(client)
            _run_sub(_ctrl(client), "keyboard_press", "j", host="127.0.0.1", port=port)
            assert _wait(lambda: client.global_variables.get("player_id", -1) == 1, host, client)

            # Host draws: its own dots at once (red, frame 0), then on the client.
            host_stroke = [(100, 120), (104, 121), (108, 123), (108, 123)]   # last one repeats
            _stroke(host, host_stroke, client)
            want = [(100, 120, 0), (104, 121, 0), (108, 123, 0)]
            assert _points(host) == want                     # no echo duplicates, no repeat
            assert _wait(lambda: _points(client) == want, host, client), _points(client)

            # Client draws back in blue (frame 1); the host shows it, the client once.
            _stroke(client, [(300, 400), (305, 402)], host)
            want2 = sorted(want + [(300, 400, 1), (305, 402, 1)])
            assert _wait(lambda: _points(host) == want2, host, client), _points(host)
            for _ in range(10):
                _tick(host, client); time.sleep(0.01)
            assert _points(client) == want2

            # C on the client clears every canvas.
            _run_sub(_ctrl(client), "keyboard_press", "c")
            for r in (host, client):
                r.current_room.instances = [i for i in r.current_room.instances
                                            if not getattr(i, "to_destroy", False)]
            assert _points(client) == []
            assert _wait(lambda: _points(host) == [], host, client), _points(host)
        finally:
            _close(host, *( [client] if client else []))


class TestDotCap:
    def test_the_oldest_dots_go_first_past_the_cap(self):
        from runtime.game_runner import GameRunner
        cap = _gen().DOT_CAP
        r = GameRunner(PROJECT_JSON); r.language = "en"; _init(r)
        try:
            c = _ctrl(r)
            for i in range(cap + 25):
                c.action_executor.execute_action_list(c, [
                    {"action": "create_instance",
                     "parameters": {"object": "obj_dot", "x": str(i % 600), "y": "50"}}])
            dots = _dots(r)
            assert len(dots) == cap + 25
            for d in dots:
                d.action_executor.execute_event(d, "step", d._cached_object_data["events"])
            kept = _dots(r)
            assert len(kept) == cap
            assert min(d.n for d in kept) == 26                 # dots 1..25 went
        finally:
            _close(r)
