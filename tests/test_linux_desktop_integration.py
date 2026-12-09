"""The Linux release build installs its own icon + desktop entry.

A Linux executable cannot carry an icon (the Windows .exe does, via
PyInstaller's icon=), so without a desktop entry the file manager and dock
showed a generic icon while the About window showed the real one.
"""

import ast
import configparser
from pathlib import Path

import pytest

from core import linux_desktop_integration as ldi

REPO = Path(__file__).resolve().parents[1]
ICON = REPO / "resources" / "icon.png"


def _parse_entry(path):
    cp = configparser.ConfigParser(interpolation=None)
    cp.optionxform = str
    cp.read(path, encoding="utf-8")
    return cp["Desktop Entry"]


class _Recorder:
    def __init__(self):
        self.calls = []

    def __call__(self, args, **kwargs):
        self.calls.append(args)


@pytest.mark.parametrize("platform,frozen,expected", [
    ("linux", True, True),
    ("linux", False, False),   # source checkout: python main.py
    ("win32", True, False),    # the .exe carries its own icon
    ("darwin", True, False),   # the .app bundle carries its own icon
])
def test_only_the_frozen_linux_build_integrates(platform, frozen, expected):
    assert ldi.should_integrate(platform, frozen) is expected


def test_install_writes_icon_and_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(ldi.shutil, "which", lambda name: "/usr/bin/gio")
    exe = tmp_path / "PyGameMaker" / "PyGameMaker"
    exe.parent.mkdir()
    exe.write_bytes(b"\x7fELF")
    run = _Recorder()

    icon, entry = ldi.install(exe, ICON, data_home=tmp_path / "share", run=run)

    assert icon == tmp_path / "share/icons/hicolor/512x512/apps/pygamemaker.png"
    assert icon.read_bytes() == ICON.read_bytes()
    assert entry == tmp_path / "share/applications/pygamemaker.desktop"
    e = _parse_entry(entry)
    assert e["Type"] == "Application"
    assert e["Exec"] == f'"{exe.resolve()}" %f'
    assert e["Icon"] == str(icon)
    # Qt's X11 window class is the application name; the dock matches on it.
    assert e["StartupWMClass"] == "PyGameMaker"
    assert e["Comment[fr]"] == "Créer des jeux 2D, visuellement"
    # GNOME Files: the executable itself shows the icon.
    assert run.calls == [["gio", "set", str(exe.resolve()),
                          "metadata::custom-icon", icon.as_uri()]]


def test_entry_follows_a_moved_executable_and_is_not_rewritten_needlessly(tmp_path, monkeypatch):
    monkeypatch.setattr(ldi.shutil, "which", lambda name: None)  # no gio
    share = tmp_path / "share"
    first = tmp_path / "a" / "PyGameMaker"
    second = tmp_path / "b" / "PyGameMaker"
    for exe in (first, second):
        exe.parent.mkdir()
        exe.write_bytes(b"x")

    _, entry = ldi.install(first, ICON, data_home=share)
    mtime = entry.stat().st_mtime_ns
    ldi.install(first, ICON, data_home=share)
    assert entry.stat().st_mtime_ns == mtime  # unchanged content: untouched

    ldi.install(second, ICON, data_home=share)
    assert str(second.resolve()) in _parse_entry(entry)["Exec"]


def test_exec_path_with_spaces_and_specials_is_quoted():
    exe = '/home/élève/Mes jeux/$HOME/50%/PyGameMaker'
    line = ldi.desktop_entry_text(exe, "/i.png").splitlines()
    exec_line = next(l for l in line if l.startswith("Exec="))
    # spec: "$" escaped inside the quotes, then backslash doubled and % doubled
    assert exec_line == 'Exec="/home/élève/Mes jeux/\\\\$HOME/50%%/PyGameMaker" %f'


def test_xdg_data_home_is_honoured_only_when_absolute(tmp_path):
    assert ldi._data_home({"XDG_DATA_HOME": str(tmp_path)}) == tmp_path
    assert ldi._data_home({"XDG_DATA_HOME": "rel/dir"}) == Path.home() / ".local/share"
    assert ldi._data_home({}) == Path.home() / ".local/share"


def test_integrate_never_raises(monkeypatch, capsys):
    monkeypatch.setattr(ldi, "should_integrate", lambda: True)

    def boom(*a, **k):
        raise PermissionError("read-only home")

    monkeypatch.setattr(ldi, "install", boom)
    ldi.integrate(ICON)  # must not raise: the IDE still starts
    assert "read-only home" in capsys.readouterr().out


def test_main_wires_desktop_file_name_and_integration():
    """main.py sets the desktop file name (ties the window to the entry) and
    calls integrate() -- checked on the AST, so a commented-out call fails."""
    tree = ast.parse((REPO / "main.py").read_text(encoding="utf-8"))
    calls = {
        (n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None))
        for n in ast.walk(tree) if isinstance(n, ast.Call)
    }
    assert "setDesktopFileName" in calls
    assert "integrate" in calls


def test_icon_is_bundled_in_the_release_build():
    spec = (REPO / "PyGameMaker.spec").read_text(encoding="utf-8")
    assert "'resources' / 'icon.*'" in spec
