#!/usr/bin/env python3
"""Rehearse an in-place update on this machine, with nothing published.

Unit U12 of docs/AUTO_UPDATE_PLAN.md. Give it two packaged builds -- the one
"installed" (OLD) and the one to offer (NEW, a higher version) -- and it lays
out a folder:

    OUT/install/PyGameMaker[.exe]   copy of OLD: this is what you run
    OUT/server/latest.json          a manifest offering NEW, dated 72 h ago
                                    (past the 48 h grace period, so the bar
                                    appears on its own)
    OUT/server/<NEW's release file> PyGameMaker-Linux.tar.gz / PyGameMaker.exe
    OUT/home/                       a throwaway home folder: your real
                                    settings are never read or written
    OUT/run.sh | OUT/run.bat        starts OLD with PYGM_UPDATE_MANIFEST_URL
                                    pointing at OUT/server/latest.json

The IDE then downloads NEW from OUT/server (core/updates/checker.py
asset_download_url), self-tests it, swaps it in and restarts into it, exactly
as it would from GitHub. NEW's version is read by running its own
`--pygm-self-test`, which also proves it starts before you begin.

    python tools/rehearse_update.py OLD NEW OUT [--platform linux-x86_64|windows]

To rehearse with real -rc pre-releases instead, point PYGM_UPDATE_MANIFEST_URL
at the pre-release's latest.json (docs/RELEASE_QA_CHECKLIST.md 18b).
"""

import argparse
import datetime
import hashlib
import io
import json
import shlex
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.updates import checker, version_check  # noqa: E402

APP = "PyGameMaker"
RELEASE_FILE = {"linux-x86_64": f"{APP}-Linux.tar.gz", "windows": f"{APP}.exe"}
AGE = datetime.timedelta(hours=72)


class RehearsalError(Exception):
    pass


def build_version(executable, timeout=180):
    """The version a packaged build reports via --pygm-self-test (and proof
    that it starts). Raises RehearsalError."""
    with tempfile.TemporaryDirectory() as tmp:
        result = Path(tmp) / "result.txt"
        try:
            subprocess.run([str(executable), "--pygm-self-test", str(result)],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=timeout, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise RehearsalError(f"{executable} did not run its self-test: {exc}")
        try:
            line = result.read_text(encoding="utf-8").strip()
        except OSError:
            raise RehearsalError(f"{executable} wrote no self-test result "
                                 "(a build older than U6 has no --pygm-self-test)")
    if not line.startswith("PYGM_SELF_TEST_OK "):
        raise RehearsalError(f"{executable} failed its self-test: {line}")
    return line.split(" ", 1)[1]


def _release_bytes(new, platform):
    data = Path(new).read_bytes()
    if platform == "windows":
        return data
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:      # what build.yml's tar makes
        info = tarfile.TarInfo(APP)
        info.size = len(data)
        info.mode = 0o755
        tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def make_rehearsal(old, new, out, platform=None, now=None, new_version=None, old_version=None):
    """Lay out OUT (see the module docstring). Returns a dict describing it."""
    platform = platform or version_check.platform_key()
    if platform not in RELEASE_FILE:
        raise RehearsalError(f"in-place updates exist only for {sorted(RELEASE_FILE)}, "
                             f"not {platform!r}")
    old, new, out = Path(old), Path(new), Path(out)
    for exe in (old, new):
        if not exe.is_file():
            raise RehearsalError(f"no such build: {exe}")
    old_version = old_version or build_version(old)
    new_version = new_version or build_version(new)
    if not version_check.is_newer(new_version, old_version):
        raise RehearsalError(f"NEW ({new_version}) must be newer than OLD ({old_version})")
    if out.exists() and any(out.iterdir()):
        raise RehearsalError(f"{out} is not empty")

    windows = platform == "windows"
    install, server, home = out / "install", out / "server", out / "home"
    for d in (install, server, home):
        d.mkdir(parents=True, exist_ok=True)
    installed = install / (f"{APP}.exe" if windows else APP)
    shutil.copy2(old, installed)
    installed.chmod(installed.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    body = _release_bytes(new, platform)
    (server / RELEASE_FILE[platform]).write_bytes(body)
    asset = {"file": RELEASE_FILE[platform], "size": len(body),
             "sha256": hashlib.sha256(body).hexdigest()}
    if not windows:
        asset["member"] = APP
    now = now or datetime.datetime.now(datetime.timezone.utc)
    manifest = {
        "schema": 1,
        "version": new_version,
        "published": (now - AGE).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "notes_url": f"{version_check.REPO_URL}/releases/tag/v{new_version}",
        "assets": {platform: asset},
    }
    raw = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    if version_check.parse_manifest(raw) is None:          # the IDE's own parser must accept it
        raise RehearsalError("the generated latest.json is not accepted by the IDE")
    latest = server / "latest.json"
    latest.write_bytes(raw)

    url = latest.resolve().as_uri()
    if windows:
        script = out / "run.bat"
        script.write_text(
            "@echo off\r\n"
            f'set "USERPROFILE={home.resolve()}"\r\n'
            f'set "{checker.ENV_URL}={url}"\r\n'
            f'start "" "{installed.resolve()}"\r\n', encoding="utf-8")
    else:
        script = out / "run.sh"
        script.write_text(
            "#!/bin/sh\n"
            "# Rehearsal of an in-place update (tools/rehearse_update.py).\n"
            f"export HOME={shlex.quote(str(home.resolve()))}\n"
            f"export {checker.ENV_URL}={shlex.quote(url)}\n"
            f"exec {shlex.quote(str(installed.resolve()))} \"$@\"\n", encoding="utf-8")
        script.chmod(0o755)
    return {"installed": installed, "latest": latest, "script": script, "home": home,
            "old_version": old_version, "new_version": new_version, "platform": platform}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("old", help="the build to install (version N)")
    parser.add_argument("new", help="the build to offer (version N+1)")
    parser.add_argument("out", help="an empty or new folder for the rehearsal")
    parser.add_argument("--platform", choices=sorted(RELEASE_FILE))
    args = parser.parse_args(argv)
    try:
        r = make_rehearsal(args.old, args.new, args.out, args.platform)
    except RehearsalError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Installed {r['old_version']}, offering {r['new_version']} ({r['platform']}).")
    print(f"Start it with:  {r['script']}")
    print("Then: the yellow bar -> Install -> Restart Now. Afterwards, check that the new")
    print(f"version is running (Help -> About) and, 10 s later, that {r['installed'].name}'s")
    print(".old file is gone from", r["installed"].parent)
    return 0


if __name__ == "__main__":
    sys.exit(main())
