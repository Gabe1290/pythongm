"""U7 of docs/AUTO_UPDATE_PLAN.md: core/updates/installer.py (download + verify).

A real local HTTP server serves good and bad assets. Hostile tarballs get a
manifest with their OWN correct hash, so it is the archive checks -- not the
hash -- that must stop them (as if the manifest itself were hostile).
"""

import hashlib
import http.server
import io
import os
import stat
import sys
import tarfile
import threading

import pytest

from core.updates import checker, installer, version_check
from core.updates.installer import InstallError

EXE = os.urandom(200 * 1024 + 123)          # several chunks, not chunk-aligned
ROUTES = {}                                  # path -> (body, headers, declared_length)


def _tar(members):
    """members: list of (TarInfo-kwargs, data-or-None)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for kw, data in members:
            info = tarfile.TarInfo(kw.pop("name"))
            for k, v in kw.items():
                setattr(info, k, v)
            if data is not None:
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
            else:
                tar.addfile(info)
    return buf.getvalue()


GOOD_TAR = _tar([({"name": "PyGameMaker", "mode": 0o644}, EXE)])
TARS = {
    "tar-good": GOOD_TAR,
    "tar-traversal": _tar([({"name": "../PyGameMaker"}, EXE)]),
    "tar-absolute": _tar([({"name": "/tmp/PyGameMaker"}, EXE)]),
    "tar-symlink": _tar([({"name": "PyGameMaker", "type": tarfile.SYMTYPE, "linkname": "/etc/passwd"}, None)]),
    "tar-hardlink": _tar([({"name": "PyGameMaker", "type": tarfile.LNKTYPE, "linkname": "x"}, None)]),
    "tar-dir": _tar([({"name": "PyGameMaker", "type": tarfile.DIRTYPE}, None)]),
    "tar-extra": _tar([({"name": "PyGameMaker"}, EXE), ({"name": "evil.sh"}, b"rm -rf ~")]),
    "tar-extra-first": _tar([({"name": "evil.sh"}, b"x"), ({"name": "PyGameMaker"}, EXE)]),
    "tar-wrongname": _tar([({"name": "Other"}, EXE)]),
    "tar-empty-member": _tar([({"name": "PyGameMaker"}, b"")]),
    "tar-device": _tar([({"name": "PyGameMaker", "type": tarfile.CHRTYPE}, None)]),
    "not-gzip": b"this is not a tarball at all" * 100,
}


class _Handler(http.server.BaseHTTPRequestHandler):
    requested = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        _Handler.requested.append(self.path)
        name = self.path.strip("/")
        if name == "500":
            self.send_response(500)
            self.end_headers()
            return
        if name not in ROUTES:
            self.send_response(404)
            self.end_headers()
            return
        body, declared = ROUTES[name]
        self.send_response(200)
        if declared is not None:
            self.send_header("Content-Length", str(declared))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass


ROUTES.update({
    "exe": (EXE, len(EXE)),
    "exe-nolength": (EXE, None),
    "truncated": (EXE[:-1000], None),                 # server closes early, no length
    "truncated-declared": (EXE[:-1000], len(EXE)),    # declares full length, sends less
    "oversized": (EXE + b"extra", None),
    "oversized-declared": (EXE + b"extra", len(EXE) + 5),
    "tampered": (EXE[:-1] + bytes([EXE[-1] ^ 1]), len(EXE)),
})
for name, body in TARS.items():
    ROUTES[name] = (body, len(body))


@pytest.fixture(scope="module")
def base():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/"
    srv.shutdown()
    srv.server_close()


def _manifest(key, body, **extra):
    asset = {"file": "PyGameMaker.exe" if key == "windows" else "PyGameMaker-Linux.tar.gz",
             "size": len(body), "sha256": hashlib.sha256(body).hexdigest()}
    if key == "linux-x86_64":
        asset["member"] = "PyGameMaker"
    asset.update(extra)
    return {"version": "9.9.9", "assets": {key: asset}, "notes_url": "https://x", "published": None}


def _leftovers(d):
    return sorted(p.name for p in d.iterdir())


# --- Windows: the asset is the executable ---------------------------------

@pytest.mark.parametrize("route", ["exe", "exe-nolength"])
def test_windows_good(base, tmp_path, route):
    seen = []
    out = installer.download(_manifest("windows", EXE), "windows", tmp_path, url=base + route,
                             progress=lambda d, t: seen.append((d, t)), frozen=True)
    assert out == tmp_path / "PyGameMaker.download.exe"
    assert out.read_bytes() == EXE
    assert _leftovers(tmp_path) == ["PyGameMaker.download.exe"]
    assert seen[-1] == (len(EXE), len(EXE))
    assert {t for _, t in seen} == {len(EXE)}          # total = the manifest size
    assert [d for d, _ in seen] == sorted(d for d, _ in seen) and len(seen) > 2


@pytest.mark.parametrize("route, code", [
    ("truncated", "size_mismatch"),
    ("truncated-declared", "size_mismatch"),  # declares the full length, sends less
    ("oversized", "too_large"),
    ("oversized-declared", "too_large"),
    ("tampered", "hash_mismatch"),
    ("500", "network"),
    ("missing", "network"),
])
def test_windows_bad_downloads_leave_nothing(base, tmp_path, route, code):
    with pytest.raises(InstallError) as err:
        installer.download(_manifest("windows", EXE), "windows", tmp_path, url=base + route, frozen=True)
    assert err.value.code == code
    assert _leftovers(tmp_path) == []


def test_declared_oversize_refused_before_reading(base, tmp_path):
    seen = []
    with pytest.raises(InstallError) as err:
        installer.download(_manifest("windows", EXE), "windows", tmp_path,
                           url=base + "oversized-declared", frozen=True,
                           progress=lambda d, t: seen.append(d))
    assert err.value.code == "too_large" and seen == []


def test_never_reads_past_size(base, tmp_path, monkeypatch):
    """Even without a Content-Length, at most size+1 bytes are accepted."""
    written = []
    real_stream = installer._stream

    def spy(url, part, size, *a, **k):
        try:
            return real_stream(url, part, size, *a, **k)
        finally:
            written.append(os.path.getsize(part) if os.path.exists(part) else 0)
    monkeypatch.setattr(installer, "_stream", spy)
    with pytest.raises(InstallError):
        installer.download(_manifest("windows", EXE), "windows", tmp_path, url=base + "oversized", frozen=True)
    assert written and written[0] <= len(EXE)


def test_unreachable(tmp_path):
    with pytest.raises(InstallError) as err:
        installer.download(_manifest("windows", EXE), "windows", tmp_path,
                           url="http://127.0.0.1:9/x", frozen=True, timeout=2)
    assert err.value.code == "network"


def test_cancel_midway_leaves_nothing(base, tmp_path):
    calls = []

    def cancel():
        calls.append(1)
        return len(calls) > 2
    with pytest.raises(InstallError) as err:
        installer.download(_manifest("windows", EXE), "windows", tmp_path, url=base + "exe",
                           cancel=cancel, frozen=True)
    assert err.value.code == "cancelled"
    assert _leftovers(tmp_path) == []


def test_stale_files_from_an_interrupted_try_are_replaced(base, tmp_path):
    (tmp_path / "PyGameMaker.download.part").write_bytes(b"old part")
    (tmp_path / "PyGameMaker.download.exe").write_bytes(b"old download")
    installer.download(_manifest("windows", EXE), "windows", tmp_path, url=base + "exe", frozen=True)
    assert _leftovers(tmp_path) == ["PyGameMaker.download.exe"]
    assert (tmp_path / "PyGameMaker.download.exe").read_bytes() == EXE


def test_default_url_is_pinned_to_the_tag(tmp_path, monkeypatch):
    monkeypatch.delenv(checker.ENV_URL, raising=False)
    urls = []

    def fake_open(url, timeout):
        urls.append(url)
        raise OSError("offline")
    monkeypatch.setattr(installer, "_open", fake_open)
    m = _manifest("windows", EXE)
    with pytest.raises(InstallError):
        installer.download(m, "windows", tmp_path, frozen=True)
    assert urls == [version_check.asset_url(m, "windows")]
    assert "/releases/download/v9.9.9/" in urls[0]


# --- Linux: one regular file inside a .tar.gz ------------------------------

def test_linux_good(base, tmp_path):
    out = installer.download(_manifest("linux-x86_64", GOOD_TAR), "linux-x86_64", tmp_path,
                             url=base + "tar-good", frozen=True)
    assert out == tmp_path / "PyGameMaker.download"
    assert out.read_bytes() == EXE
    if sys.platform != "win32":
        assert stat.S_IMODE(out.stat().st_mode) == 0o755
    assert _leftovers(tmp_path) == ["PyGameMaker.download"]


@pytest.mark.parametrize("route", [
    "tar-traversal", "tar-absolute", "tar-symlink", "tar-hardlink", "tar-dir", "tar-extra",
    "tar-extra-first", "tar-wrongname", "tar-empty-member", "tar-device", "not-gzip",
])
def test_linux_hostile_archives_refused(base, tmp_path, route):
    work = tmp_path / "install"
    work.mkdir()
    body = TARS[route]
    with pytest.raises(InstallError) as err:
        installer.download(_manifest("linux-x86_64", body), "linux-x86_64", work,
                           url=base + route, frozen=True)
    assert err.value.code == "bad_archive"
    assert _leftovers(work) == []
    # nothing escaped next to (or above) the install folder
    assert sorted(p.name for p in tmp_path.iterdir()) == ["install"]


def test_linux_stale_download_is_replaced(base, tmp_path):
    (tmp_path / "PyGameMaker.download").write_bytes(b"old, from an interrupted update")
    (tmp_path / "PyGameMaker.download.part").write_bytes(b"old part")
    out = installer.download(_manifest("linux-x86_64", GOOD_TAR), "linux-x86_64", tmp_path,
                             url=base + "tar-good", frozen=True)
    assert out.read_bytes() == EXE
    assert _leftovers(tmp_path) == ["PyGameMaker.download"]


def test_linux_member_name_comes_from_the_manifest(base, tmp_path):
    m = _manifest("linux-x86_64", GOOD_TAR, member="Other")
    with pytest.raises(InstallError) as err:
        installer.download(m, "linux-x86_64", tmp_path, url=base + "tar-good", frozen=True)
    assert err.value.code == "bad_archive"


# --- preflight -------------------------------------------------------------

def test_preflight_refusals(tmp_path):
    m = _manifest("windows", EXE)
    with pytest.raises(InstallError) as e:
        installer.preflight(m, "windows", tmp_path, frozen=False)
    assert e.value.code == "not_frozen"
    for key in ("macos-arm", "macos-intel", None):
        with pytest.raises(InstallError) as e:
            installer.preflight(m, key, tmp_path, frozen=True)
        assert e.value.code == "unsupported_platform"
    with pytest.raises(InstallError) as e:
        installer.preflight(m, "linux-x86_64", tmp_path, frozen=True)
    assert e.value.code == "no_asset"
    with pytest.raises(InstallError) as e:
        installer.preflight(None, "windows", tmp_path, frozen=True)
    assert e.value.code == "no_asset"
    no_member = _manifest("linux-x86_64", GOOD_TAR)
    del no_member["assets"]["linux-x86_64"]["member"]
    with pytest.raises(InstallError) as e:
        installer.preflight(no_member, "linux-x86_64", tmp_path, frozen=True)
    assert e.value.code == "no_asset"
    installer.preflight(m, "windows", tmp_path, frozen=True)        # fine


@pytest.mark.skipif(sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
                    reason="POSIX permissions, not root")
def test_unwritable_dir_refused_before_downloading(base, tmp_path):
    ro = tmp_path / "ro"
    ro.mkdir()
    ro.chmod(0o555)
    _Handler.requested.clear()
    try:
        with pytest.raises(InstallError) as e:
            installer.download(_manifest("windows", EXE), "windows", ro, url=base + "exe", frozen=True)
        assert e.value.code == "not_writable"
        assert _Handler.requested == []          # nothing was downloaded
    finally:
        ro.chmod(0o755)


def test_install_dir_and_names(tmp_path):
    exe = tmp_path / "PyGameMaker"
    exe.write_bytes(b"")
    assert installer.install_dir(exe) == tmp_path.resolve()
    assert installer.download_name("windows") == "PyGameMaker.download.exe"
    assert installer.download_name("linux-x86_64") == "PyGameMaker.download"


def test_discard(tmp_path):
    for name in ("PyGameMaker.download", "PyGameMaker.download.part", "keep.txt"):
        (tmp_path / name).write_text("x")
    installer.discard(tmp_path, "linux-x86_64")
    assert _leftovers(tmp_path) == ["keep.txt"]


# --- U12: rehearse an update without publishing anything ------------------------

def test_override_downloads_next_to_the_overriding_manifest(tmp_path, monkeypatch):
    """PYGM_UPDATE_MANIFEST_URL -> a local folder holding latest.json and the
    build: the whole download works from there (file://)."""
    server = tmp_path / "server"
    server.mkdir()
    m = _manifest("windows", EXE)
    (server / m["assets"]["windows"]["file"]).write_bytes(EXE)
    monkeypatch.setenv(checker.ENV_URL, (server / "latest.json").as_uri())
    install = tmp_path / "install"
    install.mkdir()
    path = installer.download(m, "windows", install, frozen=True)
    assert path.read_bytes() == EXE


def test_override_on_a_prerelease_is_the_same_tag_pinned_url(monkeypatch):
    m = _manifest("windows", EXE)
    env = {checker.ENV_URL: "https://github.com/Gabe1290/pythongm/releases/download/v9.9.9/latest.json"}
    assert checker.asset_download_url(m, "windows", env=env) == version_check.asset_url(m, "windows")
    assert checker.asset_download_url(m, "windows", env={}) == version_check.asset_url(m, "windows")
    assert checker.asset_download_url(m, "linux-x86_64", env=env) is None


def test_override_with_another_scheme_is_refused(tmp_path, monkeypatch):
    monkeypatch.setenv(checker.ENV_URL, "ftp://example.invalid/latest.json")
    m = _manifest("windows", EXE)
    with pytest.raises(InstallError) as err:
        installer.download(m, "windows", tmp_path, frozen=True)
    assert err.value.code == "network" and "scheme" in err.value.detail
    assert list(tmp_path.iterdir()) == []
