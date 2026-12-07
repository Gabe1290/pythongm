"""U2 of docs/AUTO_UPDATE_PLAN.md: core/updates/version_check.py (pure logic)."""

import copy
import datetime
import json

import pytest

from core.updates import version_check as vc

UTC = datetime.timezone.utc
SHA = "ab" * 32


# --- versions ---------------------------------------------------------------

@pytest.mark.parametrize("text, parsed", [
    ("1.6.3", (1, 6, 3, 4, 0)),
    ("v1.6.3", (1, 6, 3, 4, 0)),
    ("1.7.0-rc.2", (1, 7, 0, 3, 2)),
    ("1.7.0-rc", (1, 7, 0, 3, 0)),
    ("1.7.0-beta.1", (1, 7, 0, 2, 1)),
    ("1.7.0-alpha", (1, 7, 0, 1, 0)),
    ("1.7.0-dev.3", (1, 7, 0, 0, 3)),
    ("10.20.30", (10, 20, 30, 4, 0)),
])
def test_parse_version_valid(text, parsed):
    assert vc.parse_version(text) == parsed


@pytest.mark.parametrize("text", [
    "", "1.6", "1.6.3.4", "1.6.x", "1.6.3-", "1.6.3-gamma", "1.6.3-rc.x",
    "1.6.3 ", " 1.6.3", "1.6.3\n", "1.6.3\r", "vv1.6.3", "V1.6.3", "1.6.3-RC.1",
    "١.٦.٣",                     # non-ASCII digits must not pass \d tricks
    None, 163, 1.6, ["1.6.3"],
])
def test_parse_version_rejects(text):
    assert vc.parse_version(text) is None


@pytest.mark.parametrize("candidate, current, newer", [
    ("1.10.0", "1.9.0", True),
    ("1.9.0", "1.10.0", False),
    ("1.7.0", "1.7.0-rc.2", True),
    ("1.7.0-rc.2", "1.7.0", False),
    ("1.7.0-rc.10", "1.7.0-rc.9", True),
    ("1.7.0-rc.1", "1.7.0-beta.5", True),
    ("1.7.0-beta.1", "1.7.0-alpha.9", True),
    ("1.7.0-alpha", "1.7.0-dev.9", True),
    ("1.7.0-rc.1", "1.6.3", True),
    ("2.0.0", "1.99.99", True),
    ("1.6.4", "1.6.3", True),
    ("1.6.3", "1.6.3", False),
    ("1.6.3", "v1.6.3", False),
    ("1.6.2", "1.6.3", False),
    ("garbage", "1.6.3", False),
    ("1.6.3", "garbage", False),
    ("99.0.0", "", False),
    (None, "1.6.3", False),
    ("99.0.0", None, False),
])
def test_is_newer(candidate, current, newer):
    assert vc.is_newer(candidate, current) is newer


# --- manifest ---------------------------------------------------------------

def _manifest(**overrides):
    m = {
        "schema": 1,
        "version": "1.7.0",
        "published": "2026-12-01T10:00:00Z",
        "notes_url": "https://github.com/Gabe1290/pythongm/releases/tag/v1.7.0",
        "assets": {
            "windows": {"file": "PyGameMaker-Windows.zip", "size": 1234, "sha256": SHA},
            "linux-x86_64": {"file": "PyGameMaker-Linux.tar.gz", "size": 99, "sha256": SHA,
                             "member": "PyGameMaker"},
            "macos-intel": {"file": "PyGameMaker-macOS-Intel.zip", "size": 5, "sha256": SHA},
            "macos-arm": {"file": "PyGameMaker-macOS-ARM.zip", "size": 6, "sha256": SHA},
        },
    }
    m.update(overrides)
    return m


def _bytes(m):
    return json.dumps(m).encode("utf-8")


def test_parse_manifest_good():
    out = vc.parse_manifest(_bytes(_manifest()))
    assert out["version"] == "1.7.0"
    assert out["published"] == datetime.datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    assert out["notes_url"].startswith("https://")
    assert set(out["assets"]) == set(vc.PLATFORM_KEYS)
    assert out["assets"]["linux-x86_64"]["member"] == "PyGameMaker"
    assert "member" not in out["assets"]["windows"]
    assert set(out) == {"version", "published", "notes_url", "assets"}


def test_parse_manifest_accepts_str_and_ignores_unknown_keys():
    m = _manifest(extra={"anything": 1}, comment="hi")
    m["assets"]["freebsd"] = {"weird": True}
    m["assets"]["windows"]["signature"] = "x"
    out = vc.parse_manifest(json.dumps(m))
    assert out is not None
    assert "freebsd" not in out["assets"]
    assert set(out["assets"]["windows"]) == {"file", "size", "sha256"}


def test_parse_manifest_allows_missing_platforms():
    m = _manifest(assets={"windows": _manifest()["assets"]["windows"]})
    assert set(vc.parse_manifest(_bytes(m))["assets"]) == {"windows"}
    assert vc.parse_manifest(_bytes(_manifest(assets={})))["assets"] == {}


def test_parse_manifest_size_cap():
    m = _manifest(padding="x" * (vc.MANIFEST_MAX_BYTES - 1000))
    data = _bytes(m)
    assert len(data) <= vc.MANIFEST_MAX_BYTES
    assert vc.parse_manifest(data) is not None
    big = _bytes(_manifest(padding="x" * vc.MANIFEST_MAX_BYTES))
    assert vc.parse_manifest(big) is None


def _set(path, value):
    def mutate(m):
        target = m
        for key in path[:-1]:
            target = target[key]
        if value is _DELETE:
            del target[path[-1]]
        else:
            target[path[-1]] = value
    return mutate


_DELETE = object()

BAD_MANIFESTS = [
    ("schema missing", _set(["schema"], _DELETE)),
    ("schema 2", _set(["schema"], 2)),
    ("schema '1'", _set(["schema"], "1")),
    ("schema true", _set(["schema"], True)),
    ("schema 1.0", _set(["schema"], 1.0)),
    ("version missing", _set(["version"], _DELETE)),
    ("version garbage", _set(["version"], "latest")),
    ("version v-prefixed", _set(["version"], "v1.7.0")),
    ("version number", _set(["version"], 1.7)),
    ("published missing", _set(["published"], _DELETE)),
    ("published no zone", _set(["published"], "2026-12-01T10:00:00")),
    ("published offset", _set(["published"], "2026-12-01T10:00:00+02:00")),
    ("published date only", _set(["published"], "2026-12-01")),
    ("published month 13", _set(["published"], "2026-13-01T10:00:00Z")),
    ("published number", _set(["published"], 1764583200)),
    ("notes http", _set(["notes_url"], "http://example.com/notes")),
    ("notes javascript", _set(["notes_url"], "javascript:alert(1)")),
    ("notes missing", _set(["notes_url"], _DELETE)),
    ("notes space", _set(["notes_url"], "https://a b")),
    ("notes huge", _set(["notes_url"], "https://" + "a" * 600)),
    ("assets missing", _set(["assets"], _DELETE)),
    ("assets list", _set(["assets"], [])),
    ("asset not dict", _set(["assets", "windows"], "PyGameMaker.zip")),
    ("file missing", _set(["assets", "windows", "file"], _DELETE)),
    ("file path", _set(["assets", "windows", "file"], "../evil.zip")),
    ("file abs path", _set(["assets", "windows", "file"], "/tmp/x.zip")),
    ("file backslash", _set(["assets", "windows", "file"], "a\\b.zip")),
    ("file dotfile", _set(["assets", "windows", "file"], ".hidden")),
    ("file empty", _set(["assets", "windows", "file"], "")),
    ("size zero", _set(["assets", "windows", "size"], 0)),
    ("size negative", _set(["assets", "windows", "size"], -1)),
    ("size string", _set(["assets", "windows", "size"], "1234")),
    ("size float", _set(["assets", "windows", "size"], 12.5)),
    ("size bool", _set(["assets", "windows", "size"], True)),
    ("sha short", _set(["assets", "windows", "sha256"], "ab" * 31)),
    ("sha uppercase", _set(["assets", "windows", "sha256"], "AB" * 32)),
    ("sha non-hex", _set(["assets", "windows", "sha256"], "zz" * 32)),
    ("sha missing", _set(["assets", "windows", "sha256"], _DELETE)),
    ("member path", _set(["assets", "linux-x86_64", "member"], "dir/PyGameMaker")),
    ("member null", _set(["assets", "linux-x86_64", "member"], None)),
    ("version newline", _set(["version"], "1.7.0\n")),
    ("published newline", _set(["published"], "2026-12-01T10:00:00Z\n")),
    ("file newline", _set(["assets", "windows", "file"], "a.zip\n")),
    ("sha newline", _set(["assets", "windows", "sha256"], "ab" * 32 + "\n")),
]


@pytest.mark.parametrize("label, mutate", BAD_MANIFESTS, ids=[b[0] for b in BAD_MANIFESTS])
def test_parse_manifest_rejects(label, mutate):
    m = copy.deepcopy(_manifest())
    mutate(m)
    assert vc.parse_manifest(_bytes(m)) is None


@pytest.mark.parametrize("data", [
    b"", b"null", b"[]", b"1", b'"x"', b"{", b"\xff\xfe", b"[" * 5000 + b"]" * 5000,
    None, 42, {"schema": 1},
])
def test_parse_manifest_rejects_non_manifests(data):
    assert vc.parse_manifest(data) is None


# --- platform ---------------------------------------------------------------

@pytest.mark.parametrize("system, machine, key", [
    ("win32", "AMD64", "windows"),
    ("win32", "ARM64", "windows"),
    ("linux", "x86_64", "linux-x86_64"),
    ("linux", "aarch64", None),
    ("linux", "armv7l", None),
    ("darwin", "arm64", "macos-arm"),
    ("darwin", "x86_64", "macos-intel"),
    ("darwin", "ppc", None),
    ("freebsd13", "amd64", None),
    ("cygwin", "x86_64", None),
])
def test_platform_key(system, machine, key):
    assert vc.platform_key(system, machine) == key


def test_platform_key_defaults_to_this_machine():
    assert vc.platform_key() in vc.PLATFORM_KEYS + (None,)


# --- should_offer -----------------------------------------------------------

PUBLISHED = datetime.datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
JUST_BEFORE = PUBLISHED + vc.GRACE_PERIOD - datetime.timedelta(seconds=1)
AT_GRACE = PUBLISHED + vc.GRACE_PERIOD
LATER = PUBLISHED + datetime.timedelta(days=30)


def _parsed(version="1.7.0"):
    return vc.parse_manifest(_bytes(_manifest(version=version)))


@pytest.mark.parametrize("version, current, now, skipped, manual, offer", [
    # newer + grace elapsed -> offered
    ("1.7.0", "1.6.3", AT_GRACE, None, False, True),
    ("1.7.0", "1.6.3", LATER, None, False, True),
    # inside the 48 h grace period: automatic waits, manual does not (D3)
    ("1.7.0", "1.6.3", JUST_BEFORE, None, False, False),
    ("1.7.0", "1.6.3", PUBLISHED, None, False, False),
    ("1.7.0", "1.6.3", JUST_BEFORE, None, True, True),
    # skip this version: automatic respects it, manual ignores it
    ("1.7.0", "1.6.3", LATER, "1.7.0", False, False),
    ("1.7.0", "1.6.3", LATER, "1.7.0", True, True),
    # skipping an older version does not hide a newer one
    ("1.7.0", "1.6.3", LATER, "1.6.9", False, True),
    # not newer -> never, even manually
    ("1.6.3", "1.6.3", LATER, None, False, False),
    ("1.6.3", "1.6.3", LATER, None, True, False),
    ("1.6.0", "1.6.3", LATER, None, True, False),
    ("1.7.0-rc.1", "1.7.0", LATER, None, True, False),
    # unparseable current (source checkout edited by hand) -> never
    ("1.7.0", "dev", LATER, None, True, False),
    ("1.7.0", "", LATER, None, False, False),
])
def test_should_offer(version, current, now, skipped, manual, offer):
    assert vc.should_offer(_parsed(version), current, now, skipped, manual) is offer


def test_should_offer_without_manifest():
    assert vc.should_offer(None, "1.6.3", LATER) is False
    assert vc.should_offer({}, "1.6.3", LATER, manual=True) is False


def test_should_offer_naive_now_is_refused_for_automatic_checks():
    naive = LATER.replace(tzinfo=None)
    assert vc.should_offer(_parsed(), "1.6.3", naive) is False


def test_should_offer_handles_other_timezones():
    plus2 = datetime.timezone(datetime.timedelta(hours=2))
    # AT_GRACE expressed in UTC+2 is the same instant
    assert vc.should_offer(_parsed(), "1.6.3", AT_GRACE.astimezone(plus2)) is True
    assert vc.should_offer(_parsed(), "1.6.3", JUST_BEFORE.astimezone(plus2)) is False


def test_grace_period_is_48_hours():
    assert vc.GRACE_PERIOD == datetime.timedelta(hours=48)


def test_manifest_written_by_u1_parses(tmp_path):
    """The U1 generator's output is what U2 reads: round-trip it."""
    import importlib.util
    import pathlib
    import tarfile

    script = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "make_update_manifest.py"
    spec = importlib.util.spec_from_file_location("make_update_manifest", script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    arts = tmp_path / "artifacts"
    arts.mkdir()
    for key, (rel, extra) in mod.asset_specs(mod.DEFAULT_APP).items():
        path = arts / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.name.endswith(".tar.gz"):
            payload = tmp_path / "payload"
            payload.write_bytes(b"binary")
            with tarfile.open(path, "w:gz") as tar:
                tar.add(payload, arcname=extra["member"])
        else:
            path.write_bytes(b"artifact-" + key.encode())
    manifest = mod.build_manifest("1.7.0", arts, published="2026-12-01T10:00:00Z")
    out = vc.parse_manifest(json.dumps(manifest))
    assert out is not None
    assert out["version"] == "1.7.0"
    assert set(out["assets"]) == set(vc.PLATFORM_KEYS)
