"""U6 of docs/AUTO_UPDATE_PLAN.md: `main.py --pygm-self-test`.

Before an update replaces the executable (U9), the NEW build is run with this
flag; it must say OK only if the IDE really starts, and must never touch the
user's own settings (the real IDE is running at the same time).
Runs main.py from source in a subprocess, like the updater will run the build.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "main.py"


def _version():
    from core import __version__
    return __version__


def _run(tmp_path, *args, extra_env=None, pythonpath=None):
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    env = dict(os.environ)
    env.pop("QT_QPA_PLATFORM", None)            # the flag must set it itself
    for var in ("DISPLAY", "WAYLAND_DISPLAY"):    # no screen, as in CI and over SSH
        env.pop(var, None)
    env["HOME"] = env["USERPROFILE"] = str(home)
    env["TMPDIR"] = env["TEMP"] = env["TMP"] = str(tmp_path)
    if pythonpath:
        env["PYTHONPATH"] = os.pathsep.join([str(pythonpath), env.get("PYTHONPATH", "")])
    env.update(extra_env or {})
    proc = subprocess.run([sys.executable, str(MAIN), "--pygm-self-test", *map(str, args)],
                          cwd=str(tmp_path), env=env, capture_output=True, text=True, timeout=240)
    return proc, home


def test_ok_from_source(tmp_path):
    result = tmp_path / "result.txt"
    proc, home = _run(tmp_path, result)
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    line = f"PYGM_SELF_TEST_OK {_version()}"
    assert line in proc.stdout.splitlines()
    assert result.read_text(encoding="utf-8").strip() == line
    # isolation: the caller's home is untouched and the throwaway one is gone
    assert list(home.iterdir()) == []
    assert not list(tmp_path.glob("pygm-self-test-*"))


def test_never_reads_or_writes_the_users_settings(tmp_path):
    """The user's own config (here: French) must not be used -- a damaged or
    unusual one could fail a good build -- and must stay byte-identical."""
    cfg_dir = tmp_path / "home" / ".pygamemaker"
    cfg_dir.mkdir(parents=True)
    cfg = cfg_dir / "config.json"
    cfg.write_text('{"language": "fr", "recent_projects": []}', encoding="utf-8")
    before = cfg.read_bytes()
    proc, home = _run(tmp_path)
    assert proc.returncode == 0, proc.stderr[-2000:]
    assert "Language config: en" in proc.stdout
    assert "Language config: fr" not in proc.stdout
    assert cfg.read_bytes() == before
    assert sorted(p.name for p in home.iterdir()) == [".pygamemaker"]
    assert [p.name for p in cfg_dir.iterdir()] == ["config.json"]


def test_stdout_alone_without_result_file(tmp_path):
    proc, _ = _run(tmp_path)
    assert proc.returncode == 0
    assert f"PYGM_SELF_TEST_OK {_version()}" in proc.stdout


def test_ignores_a_running_ide_lock(tmp_path):
    """The single-instance guard must not stop it: the real IDE is open while
    an update is self-tested."""
    proc, _ = _run(tmp_path, extra_env={"PYGM_ALLOW_MULTIPLE_INSTANCES": "0"})
    assert proc.returncode == 0


def test_broken_import_fails(tmp_path):
    """A build that dies at import (the 1.6.2 failure) must not say OK."""
    shadow = tmp_path / "shadow"
    (shadow / "pygame").mkdir(parents=True)
    (shadow / "pygame" / "__init__.py").write_text("raise ImportError('broken by the test')\n")
    result = tmp_path / "result.txt"
    proc, _ = _run(tmp_path, result, pythonpath=shadow)
    assert proc.returncode != 0
    assert "PYGM_SELF_TEST_OK" not in proc.stdout
    assert not result.exists() or "PYGM_SELF_TEST_OK" not in result.read_text()


def test_window_failure_fails(tmp_path):
    """The import works but building the window raises: still not OK, and the
    result file says why."""
    shadow = tmp_path / "shadow"
    shadow.mkdir()
    # sitecustomize runs at interpreter start: break PyGameMakerIDE.__init__.
    (shadow / "sitecustomize.py").write_text(
        "import builtins\n"
        "_orig = builtins.__import__\n"
        "def _imp(name, *a, **k):\n"
        "    mod = _orig(name, *a, **k)\n"
        "    if name == 'core.ide_window' and not getattr(mod, '_broken', False):\n"
        "        def boom(self): raise RuntimeError('window broken by the test')\n"
        "        mod.PyGameMakerIDE.__init__ = boom\n"
        "        mod._broken = True\n"
        "    return mod\n"
        "builtins.__import__ = _imp\n")
    result = tmp_path / "result.txt"
    proc, _ = _run(tmp_path, result, pythonpath=shadow)
    assert proc.returncode == 1
    text = result.read_text(encoding="utf-8")
    assert text.startswith("PYGM_SELF_TEST_FAILED") and "window broken by the test" in text


@pytest.mark.parametrize("flag", ["--pygm-self-test"])
def test_flag_is_checked_before_any_qt_import(flag):
    """Like --pygm-run-game, the flag must be handled before Qt is imported
    (QT_QPA_PLATFORM has to be set first)."""
    src = MAIN.read_text(encoding="utf-8")
    assert src.index(f'sys.argv[1] == "{flag}"') < src.index("from PySide6")
    assert src.index('os.environ["QT_QPA_PLATFORM"] = "offscreen"') < src.index("from PySide6")
