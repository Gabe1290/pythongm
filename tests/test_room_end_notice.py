"""Next Room in the last room (or Previous Room in the first) still does
nothing, but no longer silently: the game window shows a notice for a few
seconds naming the room, the object that asked and the test that avoids it
("If Next Room Exists"), in the game's language. GameMaker stops with an
error here; the engine used to write only a debug log no student sees
(reported on examples/maze_3, 2026-12-05).
"""
import json
import shutil
import sys
from pathlib import Path

import pygame

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_held_keys_room_revisit as keys  # noqa: E402
from runtime.game_runner import GameRunner, RUNTIME_NOTICE_ENGLISH  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def _project(tmp_path, n_key_actions):
    """maze_3 with the N key doing a bare Next Room (as it did before the
    sample was fixed), so the engine's own behaviour is what is tested."""
    dest = tmp_path / "maze_3"
    shutil.copytree(ROOT / "examples" / "maze_3", dest)
    for path, get in ((dest / "objects" / "controller_main.json", lambda d: d["events"]),
                      (dest / "project.json",
                       lambda d: d["assets"]["objects"]["controller_main"]["events"])):
        data = json.loads(path.read_text(encoding="utf-8"))
        get(data)["keyboard_press"]["N"]["actions"] = n_key_actions
        path.write_text(json.dumps(data), encoding="utf-8")
    return dest


def _play(project_dir, script, frames, language="en", watch=None):
    runner = GameRunner(str(project_dir / "project.json"))
    runner.language = language
    for name in ("show_message_dialog", "show_highscore_dialog", "process_pending_messages"):
        setattr(runner, name, lambda *a, **k: None)
    seen = []
    state = {"f": 0}
    releases = []

    class _Clock:
        def tick(self, fps=0):
            f = state["f"] = state["f"] + 1
            if f in script:
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=script[f], mod=0, unicode=""))
                releases.append((f + 3, script[f]))
            for when, key in list(releases):
                if when == f:
                    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=0))
                    releases.remove((when, key))
            if watch:
                seen.append(watch(runner))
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
    return runner, seen


BARE_NEXT = [{"action": "next_room", "parameters": {}}]
# SPACE enters level 1, four N reach room5 (the last), the fifth asks for more
SCRIPT = {10: pygame.K_SPACE, **{20 + 15 * i: pygame.K_n for i in range(5)}}


def test_next_room_in_the_last_room_shows_a_notice_and_keeps_playing(tmp_path):
    project = _project(tmp_path, BARE_NEXT)
    runner, seen = _play(project, SCRIPT, 110, watch=lambda r: (r.current_room.name,
                                                                 getattr(r, "_runtime_notice", None)))
    assert seen[-1][0] == "room5" and runner.current_room.name == "room5"
    notice = seen[-1][1]
    assert notice == [
        RUNTIME_NOTICE_ENGLISH["ROOM_END_NEXT"].format(action="Next Room", room="room5") + " (controller_main)",
        RUNTIME_NOTICE_ENGLISH["ROOM_END_HINT"].format(test="If Next Room Exists"),
    ]
    # No notice before the extra press (frame 80).
    assert all(n is None for room, n in seen[:79])


def test_the_notice_is_in_the_games_language_and_is_drawn(tmp_path):
    project = _project(tmp_path, BARE_NEXT)
    runner, seen = _play(project, SCRIPT, 110, language="fr",
                         watch=lambda r: (getattr(r, "_runtime_notice", None) or [None, None])
                         + [getattr(r, "_runtime_notice_surface", None) is not None
                            and r._runtime_notice_surface.get_width() == r.screen.get_width()])
    assert seen[-1][0].startswith("Salle suivante : « room5 » est la dernière salle")
    assert seen[-1][1] == "Vérifie d'abord avec « Si salle suivante existe »."
    # Drawn: a bar as wide as the window was rendered for it.
    assert seen[-1][2] is True


def test_the_notice_goes_away_and_repeats_do_not_stack(tmp_path):
    runner = GameRunner(str(ROOT / "examples" / "maze_3" / "project.json"))
    runner.show_runtime_notice(["one"])
    runner.show_runtime_notice(["one"])                # asked again: same notice
    assert runner._runtime_notice == ["one"]
    runner.screen = pygame.Surface((300, 200))
    for _ in range(runner.RUNTIME_NOTICE_FRAMES):
        runner._draw_runtime_notice()
    assert runner._runtime_notice_frames == 0
    before = pygame.image.tostring(runner.screen, "RGB")
    runner._draw_runtime_notice()                      # gone: nothing drawn
    assert pygame.image.tostring(runner.screen, "RGB") == before


def test_previous_room_in_the_first_room_says_so():
    runner = GameRunner(str(ROOT / "examples" / "maze_3" / "project.json"))
    runner.language = "en"
    runner.current_room = type("R", (), {"name": "room_start"})()
    runner.goto_previous_room("controller_main")
    assert runner._runtime_notice[0] == ('Previous Room: "room_start" is the first room, '
                                         'so nothing happens (controller_main)')
    assert runner._runtime_notice[1] == 'Check first with "If Previous Room Exists".'


def test_long_lines_wrap_to_the_window():
    pygame.font.init()
    font = pygame.font.Font(None, 22)
    line = "word " * 40
    pieces = GameRunner._wrap_notice_line(font, line.strip(), 200)
    assert len(pieces) > 1 and all(font.size(p)[0] <= 200 for p in pieces)
    assert " ".join(pieces) == line.strip()


def test_maze_3s_keys_check_first_so_the_sample_never_triggers_the_notice():
    """examples/maze_3's N / P debug keys use If Next / Previous Room Exists,
    like its goal does, so pressing N in the last level does nothing quietly
    -- by the author's own test, not by the engine hiding a mistake."""
    for path, get in (("examples/maze_3/objects/controller_main.json", lambda d: d["events"]),
                      ("examples/maze_3/project.json",
                       lambda d: d["assets"]["objects"]["controller_main"]["events"])):
        press = get(json.loads((ROOT / path).read_text(encoding="utf-8")))["keyboard_press"]
        assert press["N"]["actions"] == [{"action": "if_next_room_exists", "parameters": {
            "then_actions": [{"action": "next_room", "parameters": {}}]}}], path
        assert press["P"]["actions"] == [{"action": "if_previous_room_exists", "parameters": {
            "then_actions": [{"action": "previous_room", "parameters": {}}]}}], path
    runner, seen = _play(ROOT / "examples" / "maze_3", {**SCRIPT, 100: pygame.K_p}, 120,
                         watch=lambda r: (r.current_room.name, getattr(r, "_runtime_notice", None)))
    assert seen[95] == ("room5", None)        # the fifth N: still room5, no notice
    assert seen[-1] == ("room4", None)        # P still goes back
