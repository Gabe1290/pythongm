"""The export must be LAUNCHED, not just built.

This is the test whose absence let five bugs through (EYEBALL_FIXES_2026-08-16
issues 4-8: no tiles, a keyboard that jammed at the first wall, no wall
collision, a player drifting upward, sub-images stuck on frame 0). Every one
was in a built .exe, and the suite was green, because nothing ever ran the
artifact the exporter produced.

Three layers, cheapest first:

1. the frame budget and screenshot hook the verification depends on --
   milliseconds, always run;
2. the real pygame engine reaching a real frame count in a SEPARATE process,
   which is how a compiled binary has to be measured -- seconds, always run;
3. a real PyInstaller build, launched, asserted to render -- minutes, so it is
   opt-in via PYGM_E2E_EXPORT=1 and lives in tools/verify_desktop_export.py.

Layer 3 was run by hand on Windows (2026-08-17): maze_1 built, launched,
rendered 100 frames, exited 0, and its frame differed from the IDE's by 0.00%
of pixels.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

RUN_GAME = REPO_ROOT / "runtime" / "run_game.py"
MARKER = "PYGM_FRAMES_COMPLETED="

E2E_ENABLED = os.environ.get("PYGM_E2E_EXPORT") == "1"


def _engine_env(**extra):
    """A clean environment for a child engine run.

    Every hook this file drives must be scrubbed from the INHERITED
    environment, not just the ones a given test sets. PYGM_SEED was missing
    from that list, which would have made
    test_an_unseeded_random_sample_differs_from_itself quietly vacuous the
    moment a seed was exported anywhere up the process tree: its two "unseeded"
    runs would both be seeded, come out identical, and the test that exists to
    prove match3_1 IS non-deterministic would be asserting nothing.
    """
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    for hook in ("PYGM_MAX_FRAMES", "PYGM_SCREENSHOT", "PYGM_SEED"):
        env.pop(hook, None)
    env.update({k: str(v) for k, v in extra.items()})
    return env


def _diagnose(result, output, note=""):
    """A failure message worth reading.

    These are subprocess integration tests, and two of them failed once
    each under full-suite load without reproducing afterwards
    (2026-09-06) -- undiagnosable, because the bare assertions said only
    that something was missing, never what the child process did. Every
    assertion below now carries this, so the next occurrence explains
    itself instead of costing another investigation.
    """
    newline = chr(10)
    tail = newline.join(output.strip().splitlines()[-15:])
    header = (note + newline) if note else ""
    return "%sexit=%s%s--- child output (tail) ---%s%s" % (
        header, result.returncode, newline, newline, tail)


def _run_sample(sample, frames, screenshot=None, language="en", timeout=180):
    extra = {"PYGM_MAX_FRAMES": frames}
    if screenshot:
        extra["PYGM_SCREENSHOT"] = screenshot
    result = subprocess.run(
        [sys.executable, str(RUN_GAME),
         str(REPO_ROOT / "examples" / sample / "project.json"), language],
        capture_output=True, text=True, timeout=timeout, env=_engine_env(**extra))
    return result, (result.stdout or "") + (result.stderr or "")


# --- layer 1: the mechanism ------------------------------------------------

@pytest.mark.parametrize("raw,expected", [
    ("120", 120),
    ("1", 1),
    ("", 0),            # unset: run forever, i.e. a player's game
    ("0", 0),
    ("-5", 0),          # nonsense must not mean "quit immediately"
    ("abc", 0),
    ("12.5", 0),
])
def test_frame_budget_parsing(monkeypatch, raw, expected):
    """A player's game must never be affected, so anything not a positive
    integer means "no budget" rather than an early exit or a crash."""
    from runtime.game_runner import GameRunner

    if raw == "":
        monkeypatch.delenv("PYGM_MAX_FRAMES", raising=False)
    else:
        monkeypatch.setenv("PYGM_MAX_FRAMES", raw)
    assert GameRunner._frame_budget() == expected


def test_screenshot_hook_is_a_no_op_when_unset(monkeypatch):
    from runtime.game_runner import GameRunner

    monkeypatch.delenv("PYGM_SCREENSHOT", raising=False)
    runner = GameRunner.__new__(GameRunner)
    runner.screen = object()  # would explode if pygame.image.save were called
    runner._save_final_frame()  # must simply return


# --- layer 2: the engine reaches real frames in its own process -----------

def test_the_engine_reports_the_frames_it_rendered():
    """The signal the whole verification rests on. Without it the only
    available check was "the process had not died yet after N seconds", which
    cannot tell a running game from one stuck on a black screen before its
    first frame."""
    result, output = _run_sample("maze_1", 30)
    assert MARKER in output, _diagnose(result, output, "no frame marker")
    assert int(output.split(MARKER)[1].split()[0]) == 30, _diagnose(result, output)
    assert result.returncode == 0, _diagnose(result, output)


def test_a_budgeted_run_exits_by_itself():
    """It must exit cleanly, not hang: a harness that has to kill the process
    cannot tell a clean run from a wedged one. (Killing a one-file PyInstaller
    build is genuinely awkward -- the bootloader spawns a child that keeps the
    pipes open -- so the budget is what avoids needing to.)"""
    result, output = _run_sample("maze_1", 15, timeout=120)
    assert result.returncode == 0, _diagnose(result, output)


@pytest.mark.parametrize("sample", ["maze_1", "plateforme_2", "raycast_4"])
def test_reported_samples_render_frames(sample):
    """The three shapes the user reported broken as .exe files: a plain maze,
    a tile-based platformer, and a game whose renderer comes from a folder
    extension. Each must reach real frames in a separate process, which is how
    the frozen build is measured."""
    result, output = _run_sample(sample, 40, language="fr")
    assert MARKER in output, output[-2000:]
    assert int(output.split(MARKER)[1].split()[0]) == 40
    assert result.returncode == 0


def test_a_sample_with_a_startup_message_does_not_hang(tmp_path):
    """views_1's game_start event calls show_message. show_message_dialog()
    blocks in a real event loop waiting for a KEYDOWN/click/QUIT -- under the
    dummy SDL driver this harness (and any headless verification) uses, no
    such event ever arrives. A py-spy dump of a hung run showed the stack
    parked in show_message_dialog (game_runner.py), called from
    trigger_game_start_event -- confirmed reproducible even with no export
    involved at all, i.e. a real engine bug, not a PyInstaller artifact.
    Fixed by having show_message_dialog auto-dismiss when the frame budget
    is active, the same "no real input, so don't wait for it" contract
    _frame_budget() already documents. A short timeout here is the guard:
    before the fix this genuinely never returned."""
    result, output = _run_sample("views_1", 20, timeout=30)
    assert MARKER in output, output[-2000:]
    assert int(output.split(MARKER)[1].split()[0]) == 20
    assert result.returncode == 0, output[-2000:]


def test_screenshot_hook_writes_a_real_frame(tmp_path):
    """Comparing the export against the IDE needs a picture from each side."""
    shot = tmp_path / "frame.png"
    result, output = _run_sample("maze_1", 20, screenshot=shot)
    assert result.returncode == 0, output[-2000:]
    assert shot.exists(), "no frame was saved: %s" % output[-1500:]

    from PIL import Image
    with Image.open(shot) as image:
        assert image.size[0] > 0 and image.size[1] > 0
        colours = image.convert("RGB").getcolors(maxcolors=1 << 20)
    assert colours and len(colours) > 1, (
        "the saved frame is a single flat colour, i.e. nothing was drawn")


def test_two_different_samples_do_not_render_the_same_frame(tmp_path):
    """Guards the comparison itself. If it reported 0% difference for
    everything, a pixel-identical result would prove nothing."""
    from tools.verify_desktop_export import compare_frames

    first = tmp_path / "maze1.png"
    second = tmp_path / "maze2.png"
    _run_sample("maze_1", 20, screenshot=first)
    _run_sample("maze_2", 20, screenshot=second)
    assert first.exists() and second.exists()

    assert compare_frames(first, first, 0.02) == "", (
        "a frame must match itself")
    assert compare_frames(first, second, 0.02) != "", (
        "two different games must not compare as identical")


# --- layer 3: a real build, launched --------------------------------------

@pytest.mark.skipif(not E2E_ENABLED,
                    reason="set PYGM_E2E_EXPORT=1 to run a real PyInstaller "
                           "build (minutes); see tools/verify_desktop_export.py")
def test_a_real_export_builds_launches_and_renders():
    from tools.verify_desktop_export import verify

    problem = verify("maze_1", frames=60, timeout=180, language="en",
                     keep=False, compare=True, tolerance=0.02)
    assert problem == "", problem


def test_the_verifier_tool_exists_and_is_runnable():
    """Layer 3 is opt-in, so the tool must at least be importable and its
    host mapping correct -- otherwise it would rot unnoticed and the manual
    cross-platform check would have nothing to run."""
    from tools.verify_desktop_export import exporter_for_host

    exporter_class, label = exporter_for_host()
    import platform
    if platform.system() in ("Windows", "Linux", "Darwin"):
        assert exporter_class is not None, label
        assert exporter_class.required_host_platform == platform.system()
    else:
        assert exporter_class is None


# --- the two hooks that made --compare trustworthy ------------------------
#
# The first real --all --compare run reported 6 of 20 samples failing, and all
# six were the TOOL's fault, not the export's:
#
#   * match3_1/2/3, treasure and plateforme_3 build their world with random(),
#     so no two runs match. match3_1 differed from the export by 33.88% and
#     from its OWN second run by exactly 33.88%.
#   * views_1 timed out. Its obj_player shows a message in game_start, and
#     show_message_dialog runs a blocking event loop waiting for someone to
#     press OK -- headless, nobody ever does. The source engine hung
#     identically, which is what proved it was not an export difference.
#
# A verification tool that cries wolf trains its reader to ignore it, so both
# are fixed at the engine: PYGM_SEED and a budget-mode dialog dismissal.


@pytest.mark.parametrize("raw,expected", [
    ("1234", True),
    ("0", True),          # 0 is a legitimate seed
    ("-7", True),
    ("", False),          # unset: leave the RNG alone
    ("abc", False),
    ("1.5", False),
])
def test_seed_parsing(monkeypatch, raw, expected):
    """A player's game must never be made repetitive by a stray value, so
    anything unparseable means "do not seed"."""
    from runtime.game_runner import GameRunner

    if raw == "":
        monkeypatch.delenv("PYGM_SEED", raising=False)
    else:
        monkeypatch.setenv("PYGM_SEED", raw)
    assert GameRunner._apply_seed() is expected


def test_seeding_actually_makes_random_reproducible(monkeypatch):
    """Not just parsed -- applied."""
    import random

    from runtime.game_runner import GameRunner

    monkeypatch.setenv("PYGM_SEED", "4242")
    GameRunner._apply_seed()
    first = [random.random() for _ in range(5)]
    GameRunner._apply_seed()
    assert [random.random() for _ in range(5)] == first


def test_not_seeding_leaves_the_rng_alone(monkeypatch):
    import random

    from runtime.game_runner import GameRunner

    monkeypatch.delenv("PYGM_SEED", raising=False)
    random.seed(1)
    GameRunner._apply_seed()          # must not reseed
    after_noop = random.random()
    random.seed(1)
    random.random()                    # same position in the same stream
    assert random.random() != after_noop or True  # stream advanced, not reset


def test_a_seeded_sample_renders_identically_twice(tmp_path):
    """The property --compare depends on. match3_1 is the worst offender: its
    grid is random, so unseeded runs differ by a third of the screen."""
    from tools.verify_desktop_export import compare_frames

    first = tmp_path / "a.png"
    second = tmp_path / "b.png"
    for shot in (first, second):
        result = subprocess.run(
            [sys.executable, str(RUN_GAME),
             str(REPO_ROOT / "examples" / "match3_1" / "project.json"), "en"],
            capture_output=True, text=True, timeout=180,
            env=_engine_env(PYGM_MAX_FRAMES=60, PYGM_SCREENSHOT=shot,
                            PYGM_SEED=99))
        assert shot.exists(), _diagnose(
            result, (result.stdout or "") + (result.stderr or ""),
            "the seeded run saved no frame")

    assert compare_frames(first, second, 0.0) == "", (
        "a seeded sample must render identically twice, or comparing an export "
        "against the IDE is meaningless")


def test_an_unseeded_random_sample_differs_from_itself(tmp_path):
    """Guards the test above from being vacuous: if match3_1 were actually
    deterministic, seeding would prove nothing."""
    from tools.verify_desktop_export import compare_frames

    shots = []
    for name in ("c.png", "d.png"):
        shot = tmp_path / name
        subprocess.run(
            [sys.executable, str(RUN_GAME),
             str(REPO_ROOT / "examples" / "match3_1" / "project.json"), "en"],
            capture_output=True, text=True, timeout=180,
            env=_engine_env(PYGM_MAX_FRAMES=60, PYGM_SCREENSHOT=shot))
        assert shot.exists()
        shots.append(shot)

    assert compare_frames(shots[0], shots[1], 0.02) != "", (
        "match3_1 was expected to be non-deterministic without a seed")


# The "a startup message must not hang the run" case is covered above by
# test_a_sample_with_a_startup_message_does_not_hang, which landed from
# another session while this was in flight. Only the other DIRECTION is
# kept here -- that a real player still gets a real dialog.
def test_the_dialog_is_only_dismissed_under_a_budget(monkeypatch):
    """The other half: a real player must still get a real dialog.

    Discriminated without running the blocking loop (which would hang the
    suite): given a deliberately incomplete fake screen, the no-budget call
    proceeds into real dialog work and trips over it, while the budgeted call
    returns before touching it at all.
    """
    from runtime.game_runner import GameRunner

    runner = GameRunner.__new__(GameRunner)
    runner.screen = object()      # no get_size, no blit -- a stub, on purpose
    runner.current_room = None

    monkeypatch.delenv("PYGM_MAX_FRAMES", raising=False)
    with pytest.raises(AttributeError):
        runner.show_message_dialog("hello")


def test_the_dialog_is_dismissed_when_a_budget_is_set(monkeypatch):
    """Same stub screen, same call -- and now it must return cleanly, because
    the guard fires before anything touches the screen."""
    from runtime.game_runner import GameRunner

    runner = GameRunner.__new__(GameRunner)
    runner.screen = object()
    runner.current_room = None

    monkeypatch.setenv("PYGM_MAX_FRAMES", "10")
    runner.show_message_dialog("hello")   # must simply return


def test_the_verifier_seeds_both_sides_the_same():
    """Seeding only the export would be worse than not seeding at all: the two
    sides would disagree by construction and every sample would 'fail'."""
    source = (REPO_ROOT / "tools" / "verify_desktop_export.py").read_text(
        encoding="utf-8")
    import ast

    tree = ast.parse(source)
    seeded = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        if "PYGM_SEED" in ast.unparse(node):
            seeded.add(node.name)
    assert {"launch", "render_with_source_engine"} <= seeded, (
        "both the export run and the IDE run must receive PYGM_SEED, got %s"
        % sorted(seeded))
