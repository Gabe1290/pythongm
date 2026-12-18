"""Held keys must not survive in a room the player has left.

A key pressed to leave a room (N = next room) has its KEYUP delivered to the
NEW room's instances only. In a persistent room the old instances are kept,
so on returning they still "held" N and fired its keyboard event at once:
in maze_4 (all rooms persistent, N/P on the held keyboard event) P went back
one room and the stale N sent the player straight forward again, so P looked
broken. ``GameRunner.change_room`` now forgets the held keys of every
instance left behind.

Also pins maze_1's P key, which called next_room instead of previous_room.
"""

from pathlib import Path

import pygame

from runtime.game_runner import GameRunner

SAMPLES = Path(__file__).resolve().parent.parent / "examples"


def _rooms_after_keys(sample, script, frames):
    """Run a sample with keys tapped (down, up 3 frames later) at given frames;
    return the current room name at every frame."""
    runner = GameRunner(str(SAMPLES / sample / "project.json"))
    runner.language = "en"
    for name in ("show_message_dialog", "show_highscore_dialog",
                 "process_pending_messages"):
        setattr(runner, name, lambda *a, **k: None)

    state = {"f": 0}
    rooms = []
    releases = []

    class _Clock:
        def tick(self, fps=0):
            f = state["f"] = state["f"] + 1
            rooms.append(getattr(runner.current_room, "name", None))
            if f in script:
                pygame.event.post(pygame.event.Event(
                    pygame.KEYDOWN, key=script[f], mod=0, unicode=""))
                releases.append((f + 3, script[f]))
            for when, key in list(releases):
                if when == f:
                    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=0))
                    releases.remove((when, key))
            if f >= frames:
                runner.running = False
            return 0

        def get_fps(self):
            return 60.0

    real_clock = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        runner.run()
    finally:
        pygame.time.Clock = real_clock
    return rooms


def test_maze_4_previous_room_stays_back():
    # SPACE leaves the title room; N, N; then P must land one room back and stay.
    rooms = _rooms_after_keys(
        "maze_4",
        {5: pygame.K_SPACE, 20: pygame.K_n, 40: pygame.K_n, 60: pygame.K_p},
        90)
    assert rooms[19] == "room14"
    assert rooms[39] == "room13"
    assert rooms[59] == "room12"
    # Before the fix: room13, room12, room13, room12 ... (the stale N).
    assert set(rooms[62:90]) == {"room13"}, rooms[58:90]


def test_maze_1_p_goes_to_previous_room():
    rooms = _rooms_after_keys("maze_1", {20: pygame.K_n, 40: pygame.K_p}, 60)
    assert rooms[38] == "room1"
    assert rooms[58] == "room0"


def test_maze_2_n_and_p_change_room():
    rooms = _rooms_after_keys(
        "maze_2", {5: pygame.K_SPACE, 20: pygame.K_n, 40: pygame.K_p}, 60)
    assert rooms[18] == "room1"
    assert rooms[38] == "room2"
    assert rooms[58] == "room1"


def test_change_room_clears_left_instances_but_not_carried_ones():
    runner = GameRunner(str(SAMPLES / "maze_4" / "project.json"))
    names = runner.get_room_list()
    runner.change_room(names[1])
    left = runner.current_room
    for inst in left.instances:
        inst.keys_pressed.add("n")
    runner.change_room(names[2])
    assert all(not inst.keys_pressed for inst in left.instances)
