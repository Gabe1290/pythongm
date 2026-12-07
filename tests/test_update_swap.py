"""U9 of docs/AUTO_UPDATE_PLAN.md: core/updates/swap.py -- self-test the new
build, swap it in, record the state. Stub "executables" are small Python
scripts (POSIX shebang), so the self-test runs a real subprocess."""

import os
import stat
import sys
import time
from pathlib import Path

import pytest

from core.updates import swap
from core.updates.swap import SwapError

posix_only = pytest.mark.skipif(sys.platform == "win32", reason="shebang stub executables")


def _stub(path, body):
    path.write_text(f"#!{sys.executable}\nimport os, sys, time, subprocess\n{body}\n")
    path.chmod(0o755)
    return path


OK = ("assert sys.argv[1] == '--pygm-self-test'\n"
      "line = 'PYGM_SELF_TEST_OK 9.9.9' if os.environ.get('QT_QPA_PLATFORM') == 'offscreen' else 'NO_OFFSCREEN'\n"
      "open(sys.argv[2], 'w').write(line + '\\n')")


# --- self_test ------------------------------------------------------------------

@posix_only
def test_self_test_ok(tmp_path, monkeypatch):
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)   # the self-test must set it itself
    ok, detail = swap.self_test(_stub(tmp_path / "new", OK), "9.9.9")
    assert ok and detail == "PYGM_SELF_TEST_OK 9.9.9"


@posix_only
@pytest.mark.parametrize("body, needle", [
    (OK.replace("9.9.9", "9.9.8"), "9.9.8"),                                       # wrong version
    (OK + "\nsys.exit(1)", "exit 1"),                                              # OK line, bad exit
    ("sys.exit(0)", "no result"),                                                  # silent
    ("open(sys.argv[2], 'w').write('PYGM_SELF_TEST_FAILED ImportError: x')\nsys.exit(1)", "ImportError"),
    ("import nonexistent_module_for_the_test", "exit 1"),                          # dies at import
])
def test_self_test_refusals(tmp_path, body, needle):
    ok, detail = swap.self_test(_stub(tmp_path / "new", body), "9.9.9")
    assert not ok and needle in detail


@posix_only
def test_self_test_timeout_kills_the_whole_tree(tmp_path):
    pidfile = tmp_path / "child.pid"
    body = (f"c = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
            f"open({str(pidfile)!r}, 'w').write(str(c.pid))\n"
            "time.sleep(60)")
    start = time.monotonic()
    ok, detail = swap.self_test(_stub(tmp_path / "new", body), "9.9.9", timeout=2)
    assert not ok and "no answer" in detail
    assert time.monotonic() - start < 20
    child = int(pidfile.read_text())
    for _ in range(50):
        try:
            os.kill(child, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    else:
        pytest.fail("the onefile-style child process was left running")


def test_self_test_cannot_start(tmp_path):
    ok, detail = swap.self_test(tmp_path / "missing", "9.9.9")
    assert not ok and "could not start" in detail


@posix_only
def test_self_test_leaves_no_temp_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    import tempfile
    monkeypatch.setattr(tempfile, "tempdir", None)
    swap.self_test(_stub(tmp_path / "new", OK), "9.9.9")
    assert not list(tmp_path.glob("pygm-update-check-*"))


# --- swap: Linux ----------------------------------------------------------------

def _files(tmp_path, current="PyGameMaker", download="PyGameMaker.download"):
    cur = tmp_path / current
    cur.write_bytes(b"OLD BUILD")
    cur.chmod(0o755)
    new = tmp_path / download
    new.write_bytes(b"NEW BUILD")
    new.chmod(0o755)
    return cur, new


def test_linux_swap(tmp_path):
    cur, new = _files(tmp_path)
    old = swap.swap(cur, new, windows=False)
    assert old == tmp_path / "PyGameMaker.old"
    assert cur.read_bytes() == b"NEW BUILD" and old.read_bytes() == b"OLD BUILD"
    assert not new.exists()
    if sys.platform != "win32":
        assert stat.S_IMODE(cur.stat().st_mode) == 0o755


def test_linux_swap_replaces_an_older_old(tmp_path):
    cur, new = _files(tmp_path)
    (tmp_path / "PyGameMaker.old").write_bytes(b"ANCIENT")
    old = swap.swap(cur, new, windows=False)
    assert old.read_bytes() == b"OLD BUILD"


def test_linux_swap_copies_when_links_are_refused(tmp_path, monkeypatch):
    cur, new = _files(tmp_path)
    monkeypatch.setattr(os, "link", lambda *a: (_ for _ in ()).throw(OSError("no links here")))
    old = swap.swap(cur, new, windows=False)
    assert old.read_bytes() == b"OLD BUILD" and cur.read_bytes() == b"NEW BUILD"


def test_linux_swap_failure_changes_nothing(tmp_path, monkeypatch):
    cur, new = _files(tmp_path)
    monkeypatch.setattr(os, "replace", lambda *a: (_ for _ in ()).throw(OSError("disk full")))
    with pytest.raises(SwapError):
        swap.swap(cur, new, windows=False)
    assert cur.read_bytes() == b"OLD BUILD"
    assert not (tmp_path / "PyGameMaker.old").exists()


@pytest.mark.parametrize("windows", [False, True])
@pytest.mark.parametrize("missing", ["current", "download"])
def test_swap_refuses_missing_files(tmp_path, monkeypatch, missing, windows):
    cur, new = _files(tmp_path)
    (cur if missing == "current" else new).unlink()
    touched = []
    for name in ("link", "rename", "replace"):
        monkeypatch.setattr(os, name, lambda *a, _n=name: touched.append(_n))
    with pytest.raises(SwapError):
        swap.swap(cur, new, windows=windows)
    assert touched == []                          # refused before touching anything
    if missing == "download":
        assert cur.read_bytes() == b"OLD BUILD"


# --- swap: Windows logic (renames only; the running-file part is Windows QA) ----

def test_windows_swap(tmp_path):
    cur, new = _files(tmp_path, "PyGameMaker.exe", "PyGameMaker.download.exe")
    old = swap.swap(cur, new, windows=True)
    assert old == tmp_path / "PyGameMaker.old.exe"
    assert cur.read_bytes() == b"NEW BUILD" and old.read_bytes() == b"OLD BUILD"
    assert not new.exists()


def test_windows_replaces_an_older_old(tmp_path, monkeypatch):
    """On Windows os.rename refuses an existing target, so a .old left by the
    previous update must be removed first."""
    cur, new = _files(tmp_path, "PyGameMaker.exe", "PyGameMaker.download.exe")
    (tmp_path / "PyGameMaker.old.exe").write_bytes(b"ANCIENT")
    real = os.rename

    def windows_rename(a, b):
        if os.path.exists(b):
            raise FileExistsError(b)
        return real(a, b)
    monkeypatch.setattr(os, "rename", windows_rename)
    old = swap.swap(cur, new, windows=True)
    assert old.read_bytes() == b"OLD BUILD" and cur.read_bytes() == b"NEW BUILD"


def test_windows_second_rename_failure_is_undone(tmp_path, monkeypatch):
    cur, new = _files(tmp_path, "PyGameMaker.exe", "PyGameMaker.download.exe")
    real = os.rename
    calls = []

    def flaky(a, b):
        calls.append((Path(a).name, Path(b).name))
        if len(calls) == 2:
            raise OSError("antivirus has the file open")
        return real(a, b)
    monkeypatch.setattr(os, "rename", flaky)
    with pytest.raises(SwapError):
        swap.swap(cur, new, windows=True)
    assert calls[-1] == ("PyGameMaker.old.exe", "PyGameMaker.exe")       # undone
    assert cur.read_bytes() == b"OLD BUILD" and new.exists()


def test_windows_first_rename_failure_changes_nothing(tmp_path, monkeypatch):
    cur, new = _files(tmp_path, "PyGameMaker.exe", "PyGameMaker.download.exe")
    monkeypatch.setattr(os, "rename", lambda *a: (_ for _ in ()).throw(OSError("locked")))
    with pytest.raises(SwapError):
        swap.swap(cur, new, windows=True)
    assert cur.read_bytes() == b"OLD BUILD"


def test_old_path_names(tmp_path):
    assert swap.old_path(tmp_path / "PyGameMaker.exe", windows=True).name == "PyGameMaker.old.exe"
    assert swap.old_path(tmp_path / "PyGameMaker", windows=False).name == "PyGameMaker.old"


# --- state file --------------------------------------------------------------------

def test_state_round_trip(tmp_path):
    path = tmp_path / "sub" / "update_state.json"
    swap.write_state("1.7.0", "1.8.0", tmp_path / "PyGameMaker.old", path=path)
    state = swap.read_state(path)
    assert state["previous_version"] == "1.7.0" and state["pending_verify"] == "1.8.0"
    assert state["old_path"] == str(tmp_path / "PyGameMaker.old")
    assert state["swapped_at"].endswith("Z")
    assert not list(path.parent.glob("*.tmp"))
    swap.clear_state(path)
    assert swap.read_state(path) is None
    swap.clear_state(path)                       # twice is fine


@pytest.mark.parametrize("text", ["", "not json", "[]", '{"pending_verify": "1.8.0"}',
                                  '{"previous_version": 1, "pending_verify": "x", "old_path": "y"}'])
def test_state_garbage_is_none(tmp_path, text):
    path = tmp_path / "update_state.json"
    path.write_text(text)
    assert swap.read_state(path) is None


def test_state_path_is_in_the_user_settings_folder():
    assert swap.state_path() == Path.home() / ".pygamemaker" / "update_state.json"
