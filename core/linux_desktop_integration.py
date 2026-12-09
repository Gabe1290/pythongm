"""Give the Linux release build its icon outside its own window.

A Windows .exe carries its icon inside the file (PyInstaller's ``icon=``); a
Linux executable cannot -- ELF has no icon resource. On Linux an
application's icon in the menu, the dock/taskbar and the file manager comes
from a *desktop entry* (``~/.local/share/applications/<id>.desktop``) and an
icon installed in the user's icon theme. The release build is a single file a
teacher unpacks anywhere, so nothing installs those: the About window (which
draws ``resources/icon.png`` itself) shows the icon, the file manager and the
dock show a generic one.

So the frozen Linux build installs them itself, for the current user only, at
every launch (cheap, and it follows the executable if the folder is moved):

* the icon, copied out of the bundle (a one-file build unpacks it into a
  temporary folder that is deleted on exit);
* a desktop entry whose ``Exec`` is the executable, so PyGameMaker appears in
  the applications menu and the dock shows its icon (``StartupWMClass`` and
  ``QGuiApplication.setDesktopFileName`` tie the window to the entry);
* GNOME Files' per-file custom icon on the executable itself
  (``gio set <exe> metadata::custom-icon``), so the file shows the icon where
  it was unpacked. Other file managers ignore it; nothing breaks.

Everything is best effort: a read-only home, a missing ``gio`` or any other
error leaves the IDE starting normally. Files are rewritten only when their
content changes. Nothing is written outside ``~/.local/share``.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

DESKTOP_ID = "pygamemaker"
WM_CLASS = "PyGameMaker"


def should_integrate(platform: str | None = None, frozen: bool | None = None) -> bool:
    """Only the packaged Linux build: a source checkout is run with
    ``python main.py``, and an entry pointing at a Python file is wrong."""
    platform = sys.platform if platform is None else platform
    frozen = getattr(sys, "frozen", False) if frozen is None else frozen
    return platform.startswith("linux") and bool(frozen)


def _data_home(env=None) -> Path:
    env = os.environ if env is None else env
    value = env.get("XDG_DATA_HOME", "")
    # The spec ignores a relative XDG_DATA_HOME.
    if value and os.path.isabs(value):
        return Path(value)
    return Path.home() / ".local" / "share"


def _quote_exec(path: str) -> str:
    """Quote a path for a desktop entry's Exec key (Desktop Entry spec,
    "The Exec key"): always in double quotes, with ``"`, `` ` ``, ``$`` and
    ``\\`` backslash-escaped; then ``\\`` escaped once more and ``%`` doubled
    for the string-value level."""
    quoted = '"' + "".join("\\" + c if c in '"`$\\' else c for c in path) + '"'
    return quoted.replace("\\", "\\\\").replace("%", "%%")


def desktop_entry_text(executable: str, icon_file: str) -> str:
    return (
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=PyGameMaker\n"
        "GenericName=Game Maker\n"
        "GenericName[fr]=Créateur de jeux\n"
        "Comment=Make 2D games, visually\n"
        "Comment[fr]=Créer des jeux 2D, visuellement\n"
        f"Exec={_quote_exec(executable)} %f\n"
        f"Icon={icon_file}\n"
        "Terminal=false\n"
        "Categories=Education;\n"
        f"StartupWMClass={WM_CLASS}\n"
        "X-PyGameMaker-Generated=true\n"
    )


def _write_if_changed(path: Path, data: bytes) -> bool:
    try:
        if path.read_bytes() == data:
            return False
    except OSError:
        pass
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)
    return True


def install(executable, icon_source, data_home=None, run=subprocess.run):
    """Install the icon and desktop entry; return the paths written.

    ``run`` is injectable so tests don't call the real ``gio``.
    """
    executable = Path(executable).resolve()
    icon_source = Path(icon_source)
    data_home = _data_home() if data_home is None else Path(data_home)

    icon_dest = data_home / "icons" / "hicolor" / "512x512" / "apps" / f"{DESKTOP_ID}.png"
    _write_if_changed(icon_dest, icon_source.read_bytes())

    entry = data_home / "applications" / f"{DESKTOP_ID}.desktop"
    _write_if_changed(entry, desktop_entry_text(str(executable), str(icon_dest)).encode("utf-8"))

    if shutil.which("gio"):
        try:
            run(["gio", "set", str(executable), "metadata::custom-icon",
                 icon_dest.as_uri()],
                check=False, timeout=5,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
    return icon_dest, entry


def integrate(icon_source) -> None:
    """Entry point for main.py: never raises."""
    if not should_integrate():
        return
    try:
        install(sys.executable, icon_source)
    except Exception as e:  # read-only home, full disk, ...
        print(f"⚠️ Could not install the desktop icon: {e}")
