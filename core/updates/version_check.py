"""Pure update logic: versions, the update manifest, and whether to offer it.

Unit U2 of docs/AUTO_UPDATE_PLAN.md. No Qt and no network here, so every
rule is testable on its own; the background check (U3) fetches the manifest
and the notice (U4) shows the result.

The manifest is latest.json, written by scripts/make_update_manifest.py
(U1) and fetched from releases/latest/download/latest.json. It comes from the
network, so the parser trusts nothing: size cap, exact schema, every field
type-checked, unknown keys ignored, and any problem means "no manifest"
(None) rather than an exception.
"""

import datetime
import json
import re

MANIFEST_MAX_BYTES = 64 * 1024
SCHEMA = 1

# D3: a release is offered only this long after it was published, so a bad
# one can be withdrawn first. A manual check ignores it.
GRACE_PERIOD = datetime.timedelta(hours=48)

PLATFORM_KEYS = ("windows", "linux-x86_64", "macos-intel", "macos-arm")

# fullmatch + re.ASCII: no trailing newline, no non-ASCII digits.
_VERSION_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)(?:-(dev|alpha|beta|rc)(?:\.(\d+))?)?", re.ASCII)
# A pre-release sorts before the release it leads to: dev < alpha < beta < rc < final.
_STAGE_RANK = {"dev": 0, "alpha": 1, "beta": 2, "rc": 3, None: 4}
_SHA256_RE = re.compile(r"[0-9a-f]{64}", re.ASCII)
_PUBLISHED_RE = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", re.ASCII)
_FILE_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", re.ASCII)   # a bare file name, no path


def parse_version(text):
    """'1.7.0' / 'v1.7.0-rc.2' -> a comparable tuple, or None if it isn't a
    release version (the format scripts/release.sh writes)."""
    if not isinstance(text, str):
        return None
    m = _VERSION_RE.fullmatch(text[1:] if text.startswith("v") else text)
    if not m:
        return None
    major, minor, patch, stage, num = m.groups()
    return (int(major), int(minor), int(patch), _STAGE_RANK[stage], int(num or 0))


def is_newer(candidate, current):
    """True only if both parse and candidate is strictly newer. Anything
    unparseable is never newer (and an unparseable current version, e.g. a
    hand-edited source checkout, is never offered anything)."""
    a, b = parse_version(candidate), parse_version(current)
    return a is not None and b is not None and a > b


def _parse_published(text):
    if not isinstance(text, str) or not _PUBLISHED_RE.fullmatch(text):
        return None
    try:
        return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except ValueError:                                  # e.g. month 13
        return None


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _parse_asset(raw):
    if not isinstance(raw, dict):
        return None
    file, size, sha = raw.get("file"), raw.get("size"), raw.get("sha256")
    if not (isinstance(file, str) and _FILE_RE.fullmatch(file)):
        return None
    if not (_is_int(size) and size > 0):
        return None
    if not (isinstance(sha, str) and _SHA256_RE.fullmatch(sha)):
        return None
    asset = {"file": file, "size": size, "sha256": sha}
    if "member" in raw:
        member = raw["member"]
        if not (isinstance(member, str) and _FILE_RE.fullmatch(member)):
            return None
        asset["member"] = member
    return asset


def parse_manifest(data):
    """bytes (or str) of latest.json -> a clean dict, or None if anything is
    wrong. The result holds exactly: version (str), published (aware UTC
    datetime), notes_url (str), assets {platform key: {file, size, sha256
    [, member]}}. Unknown keys and unknown platform keys are dropped; a known
    platform whose entry is malformed makes the whole manifest invalid."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    if not isinstance(data, (bytes, bytearray)) or len(data) > MANIFEST_MAX_BYTES:
        return None
    try:
        raw = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    if not isinstance(raw, dict):
        return None
    if not (_is_int(raw.get("schema")) and raw["schema"] == SCHEMA):
        return None
    version = raw.get("version")
    if parse_version(version) is None or version.startswith("v"):
        return None
    published = _parse_published(raw.get("published"))
    if published is None:
        return None
    notes_url = raw.get("notes_url")
    if not (isinstance(notes_url, str) and notes_url.startswith("https://") and len(notes_url) <= 512
            and not any(c.isspace() for c in notes_url)):
        return None
    raw_assets = raw.get("assets")
    if not isinstance(raw_assets, dict):
        return None
    assets = {}
    for key in PLATFORM_KEYS:
        if key in raw_assets:
            asset = _parse_asset(raw_assets[key])
            if asset is None:
                return None
            assets[key] = asset
    return {"version": version, "published": published, "notes_url": notes_url, "assets": assets}


def platform_key(system=None, machine=None):
    """The manifest key for this machine's download, or None if there is no
    build for it. Defaults to the running machine; both can be passed in for
    tests. ('windows' covers any Windows machine: the one Windows build is
    x86-64, which Windows on ARM runs emulated.)"""
    import platform
    import sys
    system = sys.platform if system is None else system
    machine = (platform.machine() if machine is None else machine).lower()
    if system.startswith("win"):
        return "windows"
    if system.startswith("linux"):
        return "linux-x86_64" if machine in ("x86_64", "amd64") else None
    if system == "darwin":
        if machine in ("arm64", "aarch64"):
            return "macos-arm"
        if machine in ("x86_64", "amd64", "i386"):
            return "macos-intel"
    return None


def should_offer(manifest, current, now, skipped_version=None, manual=False):
    """Whether to show the update notice for a parsed manifest.

    Offered when the manifest's version is newer than `current`. An automatic
    check (manual=False) also waits until GRACE_PERIOD after publication (D3)
    and respects "Skip this version". A manual check (Help -> Check for
    Updates) ignores both: the user asked. `now` must be an aware datetime.
    """
    if not manifest or not is_newer(manifest.get("version"), current):
        return False
    if manual:
        return True
    if skipped_version is not None and skipped_version == manifest["version"]:
        return False
    published = manifest.get("published")
    if not isinstance(published, datetime.datetime) or now.tzinfo is None:
        return False
    return now >= published + GRACE_PERIOD


REPO_URL = "https://github.com/Gabe1290/pythongm"
RELEASES_URL = REPO_URL + "/releases/latest"


def asset_url(manifest, key):
    """Direct download URL of this platform's asset, pinned to the exact tag
    (not /latest/, so a release made Latest meanwhile can't swap the file),
    or None if the manifest has no asset for `key`."""
    if not manifest or key not in manifest.get("assets", {}):
        return None
    return f"{REPO_URL}/releases/download/v{manifest['version']}/{manifest['assets'][key]['file']}"
