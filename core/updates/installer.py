"""Download and verify a new build (unit U7 of docs/AUTO_UPDATE_PLAN.md).

No Qt: the GUI (U8) passes `progress(done, total)` and `cancel() -> bool`
callbacks and runs this on a worker thread. Nothing here replaces the running
executable -- that is U9, after the downloaded build has passed its own
--pygm-self-test.

The file is written next to the executable (same directory -> same file
system, so U9's rename is atomic):
  - Windows: the asset IS the executable -> `PyGameMaker.download.exe`
    (it keeps .exe so Windows will run it for the self-test);
  - Linux: the asset is a .tar.gz holding exactly one regular file, the
    manifest's `member` -> streamed out into `PyGameMaker.download`, mode 755.
    The member is read with extractfile() and written to OUR path, so no name
    or link inside the archive ever reaches the file system.
Every byte is checked against the manifest: never more than `size`, exactly
`size` in the end, and the SHA-256. Any problem deletes what was written and
raises InstallError with a short `code` the GUI turns into a message.
"""

import hashlib
import os
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from core.logger import get_logger
from core.updates import checker

logger = get_logger(__name__)

CHUNK = 64 * 1024
READ_TIMEOUT_SECONDS = 30
PART_NAME = "PyGameMaker.download.part"
INSTALLABLE = ("windows", "linux-x86_64")          # D5: macOS stays at Level 1
MAX_EXECUTABLE_BYTES = 2 * 1024 ** 3               # sanity cap on the Linux member


class InstallError(Exception):
    """`code` is one of: not_frozen, unsupported_platform, no_asset,
    not_writable, network, too_large, size_mismatch, hash_mismatch,
    bad_archive, cancelled."""

    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail


def install_dir(executable=None):
    """The folder holding the running executable (frozen builds)."""
    return Path(sys.executable if executable is None else executable).resolve().parent


def download_name(key):
    return "PyGameMaker.download.exe" if key == "windows" else "PyGameMaker.download"


def check_writable(directory):
    """Raise InstallError('not_writable') unless a file can be created (and
    removed) in `directory` -- checked before anything is downloaded, so a
    read-only install (Program Files, a shared /opt) falls back at once to
    the Level 1 Download button."""
    try:
        fd, probe = tempfile.mkstemp(prefix=".pygm-write-test-", dir=str(directory))
        os.close(fd)
        os.unlink(probe)
    except OSError as exc:
        raise InstallError("not_writable", str(exc))


def preflight(manifest, key, directory, frozen=None):
    """Everything that can be refused before a byte is downloaded."""
    frozen = checker.is_frozen() if frozen is None else frozen
    if not frozen:
        raise InstallError("not_frozen")
    if key not in INSTALLABLE:
        raise InstallError("unsupported_platform", str(key))
    if not manifest or key not in manifest.get("assets", {}):
        raise InstallError("no_asset", str(key))
    if key == "linux-x86_64" and "member" not in manifest["assets"][key]:
        raise InstallError("no_asset", "Linux asset without a member")
    check_writable(directory)


def _remove(path):
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass
    except OSError as exc:
        logger.debug("could not remove %s: %s", path, exc)


def _open(url, timeout):
    scheme = url.split(":", 1)[0].lower()
    if scheme not in checker._ALLOWED_SCHEMES:
        raise ValueError(f"refused URL scheme {scheme!r}")
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=checker.ssl_context()),
        checker._NoDowngradeRedirect())
    request = urllib.request.Request(
        url, headers={"User-Agent": f"PyGameMaker/{checker.current_version()}"})
    return opener.open(request, timeout=timeout)


def _stream(url, part, size, sha256, progress, cancel, timeout):
    digest = hashlib.sha256()
    done = 0
    try:
        response = _open(url, timeout)
    except Exception as exc:
        raise InstallError("network", str(exc))
    with response, open(part, "wb") as out:
        status = getattr(response, "status", None)      # None for file:// (a rehearsal)
        if status is not None and status != 200:
            raise InstallError("network", f"HTTP {status}")
        length = response.headers.get("Content-Length")
        if length is not None and length.isdigit() and int(length) > size:
            raise InstallError("too_large", f"Content-Length {length} > {size}")
        while True:
            if cancel and cancel():
                raise InstallError("cancelled")
            try:
                # Bounded so a lying server can't make us buffer more than one
                # byte past `size` (the check below refuses that byte).
                chunk = response.read(min(CHUNK, size - done + 1))
            except Exception as exc:
                raise InstallError("network", str(exc))
            if not chunk:
                break
            done += len(chunk)
            if done > size:
                raise InstallError("too_large", f"more than {size} bytes")
            digest.update(chunk)
            out.write(chunk)
            if progress:
                progress(done, size)
    if done != size:
        raise InstallError("size_mismatch", f"{done} of {size} bytes")
    if digest.hexdigest() != sha256:
        raise InstallError("hash_mismatch")


def _extract_member(tar_path, member, dest, cancel):
    """Copy the single regular file `member` out of the tarball to `dest`."""
    try:
        with tarfile.open(tar_path, "r:gz") as tar:
            members = tar.getmembers()
            if len(members) != 1:
                raise InstallError("bad_archive", f"{len(members)} members")
            info = members[0]
            # isreg() is belt-and-braces: links, dirs and devices also fail the
            # size check below (they carry no data).
            if info.name != member or not info.isreg():
                raise InstallError("bad_archive", f"unexpected member {info.name!r}")
            if not (0 < info.size <= MAX_EXECUTABLE_BYTES):
                raise InstallError("bad_archive", f"member size {info.size}")
            source = tar.extractfile(info)
            written = 0
            with source, open(dest, "xb") as out:
                while True:
                    if cancel and cancel():
                        raise InstallError("cancelled")
                    chunk = source.read(CHUNK)
                    if not chunk:
                        break
                    written += len(chunk)
                    out.write(chunk)
            if written != info.size:
                raise InstallError("bad_archive", "short member")
    except InstallError:
        raise
    except (tarfile.TarError, OSError, EOFError) as exc:
        raise InstallError("bad_archive", str(exc))
    os.chmod(dest, 0o755)


def download(manifest, key, directory, progress=None, cancel=None, url=None,
             frozen=None, timeout=READ_TIMEOUT_SECONDS):
    """Download, verify and unpack this platform's build into `directory`.
    Returns the Path of the file ready for U9's self-test. `url` overrides
    checker.asset_download_url (tests). Raises InstallError; leaves nothing
    behind on failure."""
    preflight(manifest, key, directory, frozen)
    asset = manifest["assets"][key]
    url = url or checker.asset_download_url(manifest, key)
    directory = Path(directory)
    part = directory / PART_NAME
    final = directory / download_name(key)
    for stale in (part, final):                     # a previous, interrupted try
        _remove(stale)
    created_final = False
    try:
        _stream(url, part, asset["size"], asset["sha256"], progress, cancel, timeout)
        if key == "linux-x86_64":
            created_final = True
            _extract_member(part, asset["member"], final, cancel)
            _remove(part)
        else:
            os.replace(part, final)
            created_final = True
        return final
    except BaseException:                           # InstallError, KeyboardInterrupt...
        _remove(part)
        if created_final:
            _remove(final)
        raise


def discard(directory, key):
    """Remove a downloaded build (Cancel after download, failed self-test)."""
    for path in (Path(directory) / PART_NAME, Path(directory) / download_name(key)):
        _remove(path)
