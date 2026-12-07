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
    python tools/rehearse_update.py --verify-kit OUT      (on the system it is for)

OUT/run.sh / run.bat find their own folder when they run, so a kit can be built
elsewhere (.github/workflows/update-rehearsal.yml builds the Windows one on a
GitHub runner) and unzipped anywhere. OUT/README.txt says what to click.

To rehearse with real -rc pre-releases instead, point PYGM_UPDATE_MANIFEST_URL
at the pre-release's latest.json (docs/RELEASE_QA_CHECKLIST.md 18b).
"""

import argparse
import datetime
import hashlib
import io
import json
import os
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

from core.updates import checker, installer, swap, version_check  # noqa: E402

APP = "PyGameMaker"
RELEASE_FILE = {"linux-x86_64": f"{APP}-Linux.tar.gz", "windows": f"{APP}.exe"}
AGE = datetime.timedelta(hours=72)
KIT_FILE = "kit.json"
DRY_RUN = "PYGM_REHEARSAL_DRY_RUN"   # set: the run script only reports its settings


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

    # The scripts find their own folder at run time, so the kit can be built
    # on one machine (e.g. a GitHub Windows runner) and unzipped anywhere.
    if windows:
        script = out / "run.bat"
        script.write_text("\r\n".join([
            "@echo off",
            "rem Rehearsal of an in-place update (tools/rehearse_update.py).",
            'set "KIT=%~dp0"',
            'set "USERPROFILE=%KIT%home"',
            'set "KITURL=%KIT:\\=/%"',
            f'set "{checker.ENV_URL}=file:///%KITURL%server/latest.json"',
            f"if not defined {DRY_RUN} goto run",
            f'> "%{DRY_RUN}%" echo(%USERPROFILE%',
            f'>> "%{DRY_RUN}%" echo(%{checker.ENV_URL}%',
            "exit /b 0",
            ":run",
            f'start "" "%KIT%install\\{installed.name}"',
            ""]), encoding="utf-8", newline="")
    else:
        script = out / "run.sh"
        script.write_text("\n".join([
            "#!/bin/sh",
            "# Rehearsal of an in-place update (tools/rehearse_update.py).",
            'KIT=$(cd "$(dirname "$0")" && pwd)',
            'export HOME="$KIT/home"',
            f'export {checker.ENV_URL}="file://$KIT/server/latest.json"',
            f'if [ -n "${DRY_RUN}" ]; then',
            f'    printf \'%s\\n%s\\n\' "$HOME" "${checker.ENV_URL}" > "${DRY_RUN}"',
            "    exit 0",
            "fi",
            f'exec "$KIT/install/{installed.name}" "$@"',
            ""]), encoding="utf-8")
        script.chmod(0o755)
    info = {"platform": platform, "old_version": old_version, "new_version": new_version,
            "installed": f"install/{installed.name}", "script": script.name,
            "old_file": swap.old_path(installed, windows=windows).name}
    (out / KIT_FILE).write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    (out / "README.txt").write_text(_readme(info), encoding="utf-8",
                                    newline="\r\n" if windows else "\n")
    return {"installed": installed, "latest": latest, "script": script, "home": home,
            "old_version": old_version, "new_version": new_version, "platform": platform}


def _readme(info):
    run = info["script"]
    old, new = info["old_version"], info["new_version"]
    return f"""PyGameMaker update rehearsal: {old} -> {new}
================================================

Nothing here is published and nothing touches your real PyGameMaker settings:
the program uses the "home" folder in this kit as its home folder.

1. Close any PyGameMaker that is already open (otherwise that one comes to the
   front instead).
2. Start {run} (double-click it).
3. After about 5 seconds a yellow bar says:
   "PyGameMaker {new} is available."
   Click Install. A progress window shows the download (from the "server"
   folder), then for a few seconds: "Checking the new version..."
4. Click Restart Now. PyGameMaker closes and {new} opens (Help -> About).
5. Leave it open about 10 seconds: install\\{info["old_file"]}
   (the kept previous version) disappears by itself.

More checks: docs/RELEASE_QA_CHECKLIST.md, section 18b.


Répétition d'une mise à jour de PyGameMaker : {old} -> {new}
==============================================================

Rien n'est publié et vos vrais réglages de PyGameMaker ne sont pas touchés :
le programme utilise le dossier « home » de ce kit comme dossier personnel.

1. Fermez tout PyGameMaker déjà ouvert (sinon c'est lui qui passe au premier
   plan).
2. Lancez {run} (double-clic).
3. Après environ 5 secondes, une barre jaune indique :
   « PyGameMaker {new} est disponible. »
   Cliquez sur Installer. Une fenêtre montre le téléchargement (depuis le
   dossier « server »), puis pendant quelques secondes :
   « Vérification de la nouvelle version... »
4. Cliquez sur Redémarrer maintenant. PyGameMaker se ferme et {new} s'ouvre
   (Aide -> À propos).
5. Laissez-le ouvert une dizaine de secondes : le fichier
   install\\{info["old_file"]} (la version précédente
   conservée) disparaît tout seul.

Autres vérifications : docs/RELEASE_QA_CHECKLIST.md, section 18b.
"""


def verify_kit(kit, now=None):
    """Check a kit ON THE SYSTEM IT IS FOR: run its own script in dry-run mode
    (no IDE starts) to get the home folder and manifest URL exactly as the
    script sets them, then do what the IDE would -- fetch latest.json, apply
    the offer rule, download and unpack the build into a temporary folder.
    Returns the info dict. Raises RehearsalError."""
    kit = Path(kit).resolve()
    try:
        info = json.loads((kit / KIT_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RehearsalError(f"not a rehearsal kit: {exc}")
    script = kit / info["script"]
    with tempfile.TemporaryDirectory() as tmp:
        dump = Path(tmp) / "env.txt"
        env = dict(os.environ, **{DRY_RUN: str(dump)})
        command = ["cmd", "/c", str(script)] if script.suffix == ".bat" else [str(script)]
        try:
            subprocess.run(command, env=env, check=True, timeout=60,
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
            home, url = dump.read_text(encoding="utf-8").splitlines()[:2]
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            raise RehearsalError(f"{script.name} dry run failed: {exc}")
        if Path(home).resolve() != (kit / "home").resolve():
            raise RehearsalError(f"{script.name} sets the home folder to {home}")
        manifest = checker.fetch_manifest(url, version=info["old_version"])
        if manifest is None or manifest["version"] != info["new_version"]:
            raise RehearsalError(f"the IDE cannot read the manifest at {url}")
        now = now or datetime.datetime.now(datetime.timezone.utc)
        if not version_check.should_offer(manifest, info["old_version"], now):
            raise RehearsalError("the manifest would not be offered automatically")
        old_env = os.environ.get(checker.ENV_URL)
        os.environ[checker.ENV_URL] = url
        try:
            installer.download(manifest, info["platform"], tmp, frozen=True)
        except installer.InstallError as exc:
            raise RehearsalError(f"the IDE could not download the build: {exc}")
        finally:
            if old_env is None:
                os.environ.pop(checker.ENV_URL, None)
            else:
                os.environ[checker.ENV_URL] = old_env
    return info


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--verify-kit"]:
        if len(argv) != 2:
            print("usage: rehearse_update.py --verify-kit KIT", file=sys.stderr)
            return 2
        try:
            info = verify_kit(argv[1])
        except RehearsalError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"Kit OK: {info['old_version']} -> {info['new_version']} ({info['platform']}).")
        return 0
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
    print(f"Start it with:  {r['script']}   (see README.txt in that folder)")
    print(f"Check it (on the system it is for):  {sys.argv[0]} --verify-kit {Path(args.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
