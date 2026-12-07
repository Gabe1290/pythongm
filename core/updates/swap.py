"""Self-test the downloaded build, then swap it in (unit U9 of
docs/AUTO_UPDATE_PLAN.md, decisions D6 and D7). No Qt.

self_test(): runs the NEW build with `--pygm-self-test <result-file>` (U6)
and accepts it only if it exits 0 AND writes "PYGM_SELF_TEST_OK <expected
version>" to the result file. The file, not stdout: the Windows build is
windowed and its stdout may be lost. Output is never piped (a onefile build's
bootloader child can keep pipes open and hang the wait); a build that hangs
is killed with its process group after `timeout`.

swap(): replaces the running executable, keeping the previous one (D6):
  - Windows: PyGameMaker.exe -> PyGameMaker.old.exe (allowed while it runs),
    then the download -> PyGameMaker.exe; if that second rename fails, the
    first is undone;
  - Linux: PyGameMaker is kept as PyGameMaker.old (hard link, else a copy),
    then os.replace(download, PyGameMaker) (fine while it runs).
The state file (~/.pygamemaker/update_state.json) records what happened, for
the first-run confirmation and the clean-up of the .old file (U11).
"""

import datetime
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from core.logger import get_logger

logger = get_logger(__name__)

SELF_TEST_TIMEOUT_SECONDS = 120
STATE_FILE = "update_state.json"


class SwapError(Exception):
    pass


# --- the environment of a DIFFERENT frozen build ---------------------------------

_LIBRARY_PATHS = ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "LIBPATH")
_QT_PATHS = ("QTWEBENGINEPROCESS_PATH", "QTWEBENGINE_RESOURCES_PATH", "QTWEBENGINE_LOCALES_PATH")


def child_env(base=None, frozen=None):
    """Environment for starting the NEW build from inside this (old) one.

    A onefile build runs from a temporary unpack folder that is deleted when
    it exits, and both PyInstaller and main.py point variables at it. A
    different frozen program must not inherit them (PyInstaller's own advice):
    drop the bootloader's _PYI_* / _MEIPASS2 and ask it to reset
    (PYINSTALLER_RESET_ENVIRONMENT), restore the library path PyInstaller
    saved as <VAR>_ORIG, and drop the QtWebEngine paths main.py set. Only for
    a frozen parent: in a source run these are the user's own settings."""
    env = dict(os.environ if base is None else base)
    frozen = bool(getattr(sys, "frozen", False)) if frozen is None else frozen
    if not frozen:
        return env
    for key in list(env):
        if key.startswith("_PYI_") or key == "_MEIPASS2":
            del env[key]
    for var in _LIBRARY_PATHS:
        original = env.pop(var + "_ORIG", None)
        if original is not None:
            env[var] = original
        else:
            env.pop(var, None)
    for var in _QT_PATHS:
        env.pop(var, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


def relaunch(executable, frozen=None):
    """Start `executable` detached from this process (it must outlive it).
    Returns True if it started. Called by the IDE during aboutToQuit, AFTER
    the single-instance lock is released (U10)."""
    kwargs = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = (getattr(subprocess, "DETACHED_PROCESS", 0)
                                   | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    else:
        kwargs["start_new_session"] = True
    try:
        subprocess.Popen([str(executable)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, close_fds=True, cwd=str(Path.home()),
                         env=child_env(frozen=frozen), **kwargs)
        return True
    except OSError as exc:
        logger.warning("could not restart into %s: %s", executable, exc)
        return False


# --- self-test ---------------------------------------------------------------

def _kill_tree(proc):
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except Exception as exc:
        logger.debug("could not kill the self-test process tree: %s", exc)
    try:
        proc.kill()
        proc.wait(timeout=10)
    except Exception:
        pass


def self_test(candidate, expected_version, timeout=SELF_TEST_TIMEOUT_SECONDS):
    """(ok, detail). ok only for exit 0 + the exact OK line for
    `expected_version` in the result file."""
    workdir = tempfile.mkdtemp(prefix="pygm-update-check-")
    result = Path(workdir) / "result.txt"
    env = child_env()
    env["QT_QPA_PLATFORM"] = "offscreen"
    kwargs = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    else:
        kwargs["start_new_session"] = True              # own process group, for _kill_tree
    try:
        try:
            proc = subprocess.Popen([str(candidate), "--pygm-self-test", str(result)],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, cwd=workdir, env=env, **kwargs)
        except OSError as exc:
            return False, f"could not start: {exc}"
        try:
            code = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_tree(proc)
            return False, f"no answer after {timeout} s"
        try:
            line = result.read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            line = ""
        expected = f"PYGM_SELF_TEST_OK {expected_version}"
        if code == 0 and line == expected:
            return True, line
        return False, f"exit {code}: {line[:300] or 'no result'}"
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


# --- swap ----------------------------------------------------------------------

def old_path(current, windows=None):
    current = Path(current)
    windows = (sys.platform == "win32") if windows is None else windows
    if windows:
        return current.with_name(f"{current.stem}.old{current.suffix}")   # PyGameMaker.old.exe
    return current.with_name(current.name + ".old")                        # PyGameMaker.old


def _remove_previous_old(old):
    try:
        os.unlink(old)
    except FileNotFoundError:
        pass
    except OSError as exc:
        raise SwapError(f"could not remove the previous {old.name}: {exc}")


def swap(current, download, windows=None):
    """Put `download` in place of `current`, keeping the previous build as
    old_path(current). Returns that path. On failure the current build is
    left (or put back) where it was and SwapError is raised; the download is
    the caller's to discard."""
    current, download = Path(current), Path(download)
    windows = (sys.platform == "win32") if windows is None else windows
    if not current.is_file():
        raise SwapError(f"{current} not found")
    if not download.is_file():
        raise SwapError(f"{download} not found")
    old = old_path(current, windows)
    _remove_previous_old(old)
    if windows:
        try:
            os.rename(current, old)
        except OSError as exc:
            raise SwapError(f"could not move {current.name} aside: {exc}")
        try:
            os.rename(download, current)
        except OSError as exc:
            try:
                os.rename(old, current)
            except OSError as undo_exc:
                raise SwapError(f"could not install ({exc}) NOR restore {current.name} "
                                f"({undo_exc}); rename {old.name} back by hand")
            raise SwapError(f"could not install the new version: {exc}")
        return old
    try:
        try:
            os.link(current, old)
        except OSError:
            shutil.copy2(current, old)
    except OSError as exc:
        raise SwapError(f"could not keep a copy of {current.name}: {exc}")
    try:
        os.replace(download, current)
    except OSError as exc:
        _remove_previous_old(old)                    # nothing changed: drop the spare copy
        raise SwapError(f"could not install the new version: {exc}")
    return old


# --- state file (read by U11) ------------------------------------------------

def state_path():
    return Path.home() / ".pygamemaker" / STATE_FILE


def write_state(previous_version, new_version, old, path=None):
    path = state_path() if path is None else Path(path)
    data = {
        "previous_version": previous_version,
        "pending_verify": new_version,
        "old_path": str(old),
        "swapped_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    _write(data, path)
    return data


def read_state(path=None):
    """The state dict, or None if absent or unreadable (never raises)."""
    path = state_path() if path is None else Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not all(
            isinstance(data.get(k), str) for k in ("previous_version", "pending_verify", "old_path")):
        return None
    return data


def clear_state(path=None):
    path = state_path() if path is None else Path(path)
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass


# --- U11: first-run confirmation and clean-up --------------------------------
#
# After a swap the state says pending_verify = <new version>. The new build, on
# its first start, marks the state "started"; once its window has been up a
# while (FIRST_RUN_CONFIRM_SECONDS) it deletes the .old file and clears the
# state. A clean quit before then un-marks it (so a quick open-and-close is not
# mistaken for a crash). If a start finds the mark still there, the previous
# start died without quitting -- a crash the self-test could not catch -- so the
# .old file is KEPT for good and the state says "crashed".

FIRST_RUN_CONFIRM_SECONDS = 10


def _write(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _same_file(a, b):
    try:
        return Path(a).resolve() == Path(b).resolve()
    except OSError:
        return False


def begin_first_run(current_version, current_exe, path=None):
    """Called once at startup of a released build. Returns:
    "verify"  -- first start of the freshly installed version: confirm later;
    "crashed" -- this version was installed but an earlier start never got to
                 its confirmation: .old is kept (see kept_old_file);
    "none"    -- nothing to do (no state, or it was stale and is now cleared);
    "other"   -- the state belongs to another version/copy: left alone."""
    path = state_path() if path is None else Path(path)
    state = read_state(path)
    if state is None:
        return "none"
    old = Path(state["old_path"])
    if not old.exists():                       # nothing left to clean or to go back to
        clear_state(path)
        return "none"
    if state["pending_verify"] != current_version or not _same_file(
            old, old_path(current_exe)):
        return "other"                         # rolled back, or another copy of PyGameMaker
    if state.get("crashed"):
        return "crashed"
    if state.get("started_at"):
        state["crashed"] = True
        state.pop("started_at", None)
        _write(state, path)
        return "crashed"
    state["started_at"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    _write(state, path)
    return "verify"


def abandon_first_run(current_version, path=None):
    """A CLEAN quit before the confirmation: drop the "started" mark so the
    next start verifies again instead of taking this for a crash."""
    path = state_path() if path is None else Path(path)
    state = read_state(path)
    if state and state["pending_verify"] == current_version and state.get("started_at") \
            and not state.get("crashed"):
        state.pop("started_at")
        _write(state, path)


def confirm_first_run(current_version, current_exe, path=None):
    """The new version has run long enough: delete the .old file recorded in
    the state (only if it is the one next to this executable) and clear the
    state. Returns True if confirmed."""
    path = state_path() if path is None else Path(path)
    state = read_state(path)
    if not state or state["pending_verify"] != current_version or state.get("crashed") \
            or not state.get("started_at"):
        return False
    old = Path(state["old_path"])
    if not _same_file(old, old_path(current_exe)):
        return False
    try:
        if old.exists():
            os.unlink(old)
    except OSError as exc:                     # e.g. Windows: still locked; try next start
        logger.warning("could not delete %s: %s", old, exc)
        state.pop("started_at", None)
        _write(state, path)
        return False
    clear_state(path)
    return True


def kept_old_file(current_exe, path=None):
    """The kept previous version (a Path) when a crash after an update left it
    in place next to this executable; else None."""
    state = read_state(state_path() if path is None else Path(path))
    if not state or not state.get("crashed"):
        return None
    old = Path(state["old_path"])
    if old.exists() and _same_file(old, old_path(current_exe)):
        return old
    return None
