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
    env = dict(os.environ)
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
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)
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
