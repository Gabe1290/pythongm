"""The release update manifest, latest.json (docs/AUTO_UPDATE_PLAN.md, U1).

scripts/make_update_manifest.py runs in the release workflow on the build
artifacts; the IDE will later read its output. Here: the script on fake
artifacts (sizes, hashes, the Linux tarball member, deterministic output,
refusing to write a half manifest), and the workflow wiring (made on the
tag-push and UI-release paths, attached there, never on manual drafts).
"""
import hashlib
import importlib.util
import io
import json
import re
import tarfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("make_update_manifest", REPO / "scripts" / "make_update_manifest.py")
mum = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mum)

APP = "PyGameMaker"


def _tarball(path, members):
    with tarfile.open(path, "w:gz") as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            if data is None:                       # a directory, not a file
                info.type = tarfile.DIRTYPE
                tar.addfile(info)
            else:
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))


@pytest.fixture
def artifacts(tmp_path):
    d = tmp_path / "artifacts"
    files = {
        f"{APP}-Windows/{APP}.exe": b"MZ windows build",
        f"{APP}-macOS-Intel/{APP}-macOS-Intel.zip": b"PK intel",
        f"{APP}-macOS-ARM/{APP}-macOS-ARM.zip": b"PK arm build",
    }
    for rel, data in files.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_bytes(data)
    linux = d / f"{APP}-Linux/{APP}-Linux.tar.gz"
    linux.parent.mkdir(parents=True)
    _tarball(linux, {APP: b"\x7fELF linux build"})
    (d / f"{APP}-Python-Package").mkdir()
    (d / f"{APP}-Python-Package/pygamemaker-1.7.0.tar.gz").write_bytes(b"sdist")
    return d


def test_manifest_describes_each_platform_download(artifacts):
    m = mum.build_manifest("1.7.0", str(artifacts), published="2026-12-20T14:03:00Z")
    assert m["schema"] == 1
    assert m["version"] == "1.7.0"
    assert m["published"] == "2026-12-20T14:03:00Z"
    assert m["notes_url"] == "https://github.com/Gabe1290/pythongm/releases/tag/v1.7.0"
    assert set(m["assets"]) == {"windows", "linux-x86_64", "macos-intel", "macos-arm"}
    for key, rel in [("windows", f"{APP}-Windows/{APP}.exe"),
                     ("linux-x86_64", f"{APP}-Linux/{APP}-Linux.tar.gz"),
                     ("macos-intel", f"{APP}-macOS-Intel/{APP}-macOS-Intel.zip"),
                     ("macos-arm", f"{APP}-macOS-ARM/{APP}-macOS-ARM.zip")]:
        data = (artifacts / rel).read_bytes()
        a = m["assets"][key]
        assert a["file"] == Path(rel).name
        assert a["size"] == len(data)
        assert a["sha256"] == hashlib.sha256(data).hexdigest()
    assert m["assets"]["linux-x86_64"]["member"] == APP
    assert "member" not in m["assets"]["windows"]


def test_tag_prefix_and_prerelease_versions(artifacts):
    assert mum.build_manifest("v1.7.0", str(artifacts))["version"] == "1.7.0"
    m = mum.build_manifest("v1.7.0-rc.2", str(artifacts))
    assert m["version"] == "1.7.0-rc.2"
    assert m["notes_url"].endswith("/tag/v1.7.0-rc.2")


@pytest.mark.parametrize("bad", ["", "1.7", "1.7.0.1", "1.7.0-final", "draft-main", "v", "1.7.0 "])
def test_refuses_a_non_release_version(artifacts, bad):
    with pytest.raises(mum.ManifestError):
        mum.build_manifest(bad, str(artifacts))


def test_published_defaults_to_now_and_is_normalised_to_utc(artifacts):
    m = mum.build_manifest("1.7.0", str(artifacts))
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", m["published"])
    m = mum.build_manifest("1.7.0", str(artifacts), published="2026-12-20T15:03:00+01:00")
    assert m["published"] == "2026-12-20T14:03:00Z"
    for bad in ("yesterday", "2026-12-20T14:03:00"):      # unparseable / no time zone
        with pytest.raises(mum.ManifestError):
            mum.build_manifest("1.7.0", str(artifacts), published=bad)


@pytest.mark.parametrize("rel", [f"{APP}-Windows/{APP}.exe", f"{APP}-Linux/{APP}-Linux.tar.gz",
                                 f"{APP}-macOS-Intel/{APP}-macOS-Intel.zip",
                                 f"{APP}-macOS-ARM/{APP}-macOS-ARM.zip"])
def test_a_missing_asset_writes_no_manifest(artifacts, tmp_path, rel, capsys):
    (artifacts / rel).unlink()
    out = tmp_path / "latest.json"
    assert mum.main(["1.7.0", str(artifacts), "--out", str(out)]) == 1
    assert not out.exists()
    assert "missing asset" in capsys.readouterr().err


def test_an_empty_asset_is_refused(artifacts):
    (artifacts / f"{APP}-Windows/{APP}.exe").write_bytes(b"")
    with pytest.raises(mum.ManifestError, match="empty"):
        mum.build_manifest("1.7.0", str(artifacts))


@pytest.mark.parametrize("members", [
    {"other": b"x"},                          # the executable is not in it
    {APP: None},                              # it is a directory
])
def test_the_linux_tarball_must_hold_the_executable(artifacts, members):
    _tarball(artifacts / f"{APP}-Linux/{APP}-Linux.tar.gz", members)
    with pytest.raises(mum.ManifestError):
        mum.build_manifest("1.7.0", str(artifacts))


def test_a_corrupt_linux_tarball_is_refused(artifacts):
    (artifacts / f"{APP}-Linux/{APP}-Linux.tar.gz").write_bytes(b"not gzip")
    with pytest.raises(mum.ManifestError):
        mum.build_manifest("1.7.0", str(artifacts))


def test_output_is_deterministic_json(artifacts, tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    args = ["1.7.0", str(artifacts), "--published", "2026-12-20T14:03:00Z"]
    assert mum.main(args + ["--out", str(a)]) == 0
    assert mum.main(args + ["--out", str(b)]) == 0
    raw = a.read_bytes()
    assert raw == b.read_bytes()
    assert raw.endswith(b"\n") and b"\r" not in raw
    data = json.loads(raw)
    assert raw.decode() == json.dumps(data, indent=2, sort_keys=True) + "\n"
    assert not list(tmp_path.glob(".latest-*"))           # no temp file left behind


# --- the workflow -------------------------------------------------------------

WORKFLOW = (REPO / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")


def _upload_steps():
    job = WORKFLOW[WORKFLOW.index("  upload-release:"):]
    steps = re.split(r"\n      - name: ", job)[1:]
    return {s.split("\n", 1)[0].strip(): s for s in steps}


TAG_PUSH = "github.event_name == 'push' && startsWith(github.ref, 'refs/tags/')"


def test_the_workflow_makes_the_manifest_for_real_releases_only():
    steps = _upload_steps()
    make = steps["Make the update manifest (latest.json)"]
    cond = re.search(r"if: (.*)", make).group(1)
    assert TAG_PUSH in cond and "github.event_name == 'release'" in cond
    assert "workflow_dispatch" not in cond
    assert "scripts/make_update_manifest.py" in make and "--out latest.json" in make
    # the script needs the repository checked out on both paths
    checkout = re.search(r"if: (.*)", steps["Checkout code"]).group(1)
    assert TAG_PUSH in checkout and "github.event_name == 'release'" in checkout
    names = list(steps)
    assert names.index("Download all artifacts") < names.index("Make the update manifest (latest.json)")


def test_the_manifest_is_attached_to_real_releases_but_not_drafts():
    steps = _upload_steps()
    files = lambda name: steps[name].split("files:", 1)[1]
    assert "latest.json" in files("Create Release from version tag")
    assert "latest.json" in files("Upload to existing Release")
    assert "latest.json" not in files("Create/Update Draft Release (manual builds)")
    names = list(steps)
    for attach in ("Create Release from version tag", "Upload to existing Release"):
        assert names.index("Make the update manifest (latest.json)") < names.index(attach)


def test_the_manifest_lists_the_files_the_workflow_uploads():
    """Every asset in the manifest is one the release actually carries."""
    attached = _upload_steps()["Create Release from version tag"].split("files:", 1)[1]
    for key, (rel, _extra) in mum.asset_specs("${{ env.APP_NAME }}").items():
        assert f"artifacts/{rel}" in attached, key
