#!/usr/bin/env python3
"""Write the update manifest (latest.json) for a release.

Unit U1 of docs/AUTO_UPDATE_PLAN.md. The release workflow
(.github/workflows/build.yml, job upload-release) runs this on the
downloaded build artifacts and attaches the result to the release, so a
running IDE can fetch

    https://github.com/<repo>/releases/latest/download/latest.json

and learn which version is current, when it was published, and the size and
SHA-256 of the download for its platform.

    python scripts/make_update_manifest.py VERSION ARTIFACTS_DIR [--out FILE]
        [--published ISO-8601] [--repo OWNER/NAME] [--app-name NAME]

ARTIFACTS_DIR is laid out as actions/download-artifact leaves it
(<app>-Windows/<app>.exe, <app>-Linux/<app>-Linux.tar.gz, ...). Every asset
must be present: a missing or empty one is an error and NO file is written,
so a release never carries a half manifest. Stdlib only.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import tarfile
import tempfile

SCHEMA = 1
DEFAULT_REPO = "Gabe1290/pythongm"
DEFAULT_APP = "PyGameMaker"

# The version format scripts/release.sh writes: 1.2.3 or 1.2.3-rc.1 (also
# -alpha / -beta / -dev, the suffixes build.yml publishes as pre-releases).
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:-(?:rc|alpha|beta|dev)(?:\.\d+)?)?$")


def asset_specs(app):
    """platform key -> (path under the artifacts dir, extra fields)."""
    return {
        "windows": (f"{app}-Windows/{app}.exe", {}),
        "linux-x86_64": (f"{app}-Linux/{app}-Linux.tar.gz", {"member": app}),
        "macos-intel": (f"{app}-macOS-Intel/{app}-macOS-Intel.zip", {}),
        "macos-arm": (f"{app}-macOS-ARM/{app}-macOS-ARM.zip", {}),
    }


class ManifestError(Exception):
    pass


def _sha256_and_size(path):
    h, size = hashlib.sha256(), 0
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def _check_tar_member(path, member):
    """The Linux tarball must hold `member` as a regular file (the updater
    extracts only that member and refuses anything else)."""
    try:
        with tarfile.open(path, "r:gz") as tar:
            info = tar.getmember(member)
    except KeyError:
        raise ManifestError(f"{path}: no member {member!r}")
    except (tarfile.TarError, OSError) as exc:
        raise ManifestError(f"{path}: not a readable .tar.gz ({exc})")
    if not info.isfile():
        raise ManifestError(f"{path}: member {member!r} is not a regular file")


def _published(value):
    """ISO-8601 UTC 'YYYY-MM-DDTHH:MM:SSZ'. Empty -> now (a tag push creates
    the release in the same job, moments before the manifest is attached)."""
    if not value:
        dt = datetime.datetime.now(datetime.timezone.utc)
    else:
        try:
            dt = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ManifestError(f"bad --published time: {value!r}")
        if dt.tzinfo is None:
            raise ManifestError(f"--published needs a time zone: {value!r}")
    return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_manifest(version, artifacts_dir, published="", repo=DEFAULT_REPO, app=DEFAULT_APP):
    version = version[1:] if version.startswith("v") else version
    if not VERSION_RE.match(version):
        raise ManifestError(f"not a release version: {version!r}")
    assets = {}
    for key, (rel, extra) in asset_specs(app).items():
        path = os.path.join(artifacts_dir, rel)
        if not os.path.isfile(path):
            raise ManifestError(f"missing asset for {key}: {rel}")
        sha, size = _sha256_and_size(path)
        if size == 0:
            raise ManifestError(f"empty asset for {key}: {rel}")
        if "member" in extra:
            _check_tar_member(path, extra["member"])
        assets[key] = {"file": os.path.basename(rel), "size": size, "sha256": sha, **extra}
    return {
        "schema": SCHEMA,
        "version": version,
        "published": _published(published),
        "notes_url": f"https://github.com/{repo}/releases/tag/v{version}",
        "assets": assets,
    }


def write_manifest(manifest, out):
    """Deterministic JSON (sorted keys, LF, trailing newline), written
    atomically so a failure never leaves a partial file behind."""
    text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    folder = os.path.dirname(os.path.abspath(out))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".latest-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, out)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("version")
    p.add_argument("artifacts_dir")
    p.add_argument("--out", default="latest.json")
    p.add_argument("--published", default="")
    p.add_argument("--repo", default=DEFAULT_REPO)
    p.add_argument("--app-name", default=DEFAULT_APP)
    args = p.parse_args(argv)
    try:
        manifest = build_manifest(args.version, args.artifacts_dir, args.published, args.repo, args.app_name)
    except ManifestError as exc:
        print(f"make_update_manifest: {exc}", file=sys.stderr)
        return 1
    write_manifest(manifest, args.out)
    print(f"wrote {args.out} for {manifest['version']} ({len(manifest['assets'])} assets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
