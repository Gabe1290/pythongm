"""U3 of docs/AUTO_UPDATE_PLAN.md: core/updates/checker.py.

A real local HTTP server stands in for GitHub; the Qt part uses a
hand-rolled offscreen QApplication (no pytest-qt needed).
"""

import datetime
import http.server
import json
import os
import threading
import time
import urllib.error
import urllib.request

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from core.updates import checker  # noqa: E402

UTC = datetime.timezone.utc
NOW = datetime.datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
SHA = "cd" * 32

MANIFEST = {
    "schema": 1,
    "version": "1.7.0",
    "published": "2026-12-01T10:00:00Z",
    "notes_url": "https://github.com/Gabe1290/pythongm/releases/tag/v1.7.0",
    "assets": {"windows": {"file": "PyGameMaker.exe", "size": 10, "sha256": SHA}},
}
MANIFEST_BYTES = json.dumps(MANIFEST).encode()


class _Handler(http.server.BaseHTTPRequestHandler):
    seen_headers = []

    def log_message(self, *args):
        pass

    def _send(self, code, body=b"", headers=()):
        self.send_response(code)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_GET(self):
        _Handler.seen_headers.append(dict(self.headers))
        path = self.path
        if path == "/ok":
            self._send(200, MANIFEST_BYTES)
        elif path == "/slow":
            time.sleep(1.5)
            self._send(200, MANIFEST_BYTES)
        elif path == "/500":
            self._send(500, b"oops")
        elif path == "/404":
            self._send(404, b"nope")
        elif path == "/redirect":
            self._send(302, headers=[("Location", "/ok")])
        elif path == "/redirect-file":
            self._send(302, headers=[("Location", "file:///etc/passwd")])
        elif path == "/big":
            self._send(200, b" " * (70 * 1024) + MANIFEST_BYTES)
        elif path == "/partial":
            self._send(206, MANIFEST_BYTES)
        elif path == "/bad":
            self._send(200, b"<html>captive portal</html>")
        else:
            self._send(404)


@pytest.fixture(scope="module")
def server():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    srv.daemon_threads = True
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


# --- fetch_manifest -------------------------------------------------------

def test_fetch_ok(server):
    out = checker.fetch_manifest(server + "/ok", timeout=5)
    assert out is not None and out["version"] == "1.7.0"


def test_sends_only_a_user_agent(server):
    _Handler.seen_headers.clear()
    checker.fetch_manifest(server + "/ok", timeout=5, version="1.6.3")
    headers = {k.lower(): v for k, v in _Handler.seen_headers[-1].items()}
    assert headers["user-agent"] == "PyGameMaker/1.6.3"
    # urllib's own transport headers, nothing identifying
    assert set(headers) <= {"user-agent", "host", "accept-encoding", "connection"}


def test_follows_redirect(server):
    assert checker.fetch_manifest(server + "/redirect", timeout=5)["version"] == "1.7.0"


@pytest.mark.parametrize("path", ["/500", "/404", "/partial", "/big", "/bad", "/redirect-file", "/missing"])
def test_failures_are_silent(server, path):
    assert checker.fetch_manifest(server + path, timeout=5) is None


def test_timeout(server):
    start = time.monotonic()
    assert checker.fetch_manifest(server + "/slow", timeout=0.3) is None
    assert time.monotonic() - start < 1.4


def test_unreachable_host():
    # port 9 (discard) on localhost: nothing listens -> connection refused
    assert checker.fetch_manifest("http://127.0.0.1:9/latest.json", timeout=2) is None


@pytest.mark.parametrize("url", ["ftp://example.com/latest.json", "data:,{}", "javascript:x", "latest.json"])
def test_refuses_other_schemes(url):
    assert checker.fetch_manifest(url, timeout=1) is None


def test_refuses_data_url_even_with_a_valid_manifest():
    import urllib.parse
    url = "data:application/json," + urllib.parse.quote(MANIFEST_BYTES.decode())
    assert urllib.request.urlopen(url).read() == MANIFEST_BYTES   # urllib itself would open it
    assert checker.fetch_manifest(url, timeout=1) is None


def test_reads_no_more_than_the_cap(server, monkeypatch):
    seen = []
    real = checker.version_check.parse_manifest
    monkeypatch.setattr(checker.version_check, "parse_manifest",
                        lambda data: (seen.append(len(data)), real(data))[1])
    assert checker.fetch_manifest(server + "/big", timeout=5) is None
    assert seen == [checker.version_check.MANIFEST_MAX_BYTES + 1]


def test_file_url(tmp_path):
    p = tmp_path / "latest.json"
    p.write_bytes(MANIFEST_BYTES)
    assert checker.fetch_manifest(p.as_uri(), timeout=1)["version"] == "1.7.0"


def test_env_overrides_url(tmp_path):
    assert checker.manifest_url({}) == checker.MANIFEST_URL
    assert checker.MANIFEST_URL.startswith("https://github.com/")
    assert checker.manifest_url({checker.ENV_URL: "file:///x"}) == "file:///x"


def test_https_to_http_redirect_refused():
    handler = checker._NoDowngradeRedirect()
    req = urllib.request.Request("https://github.com/a")
    with pytest.raises(urllib.error.HTTPError):
        handler.redirect_request(req, None, 302, "Found", {}, "http://evil.example/latest.json")
    ok = handler.redirect_request(req, None, 302, "Found", {}, "https://objects.example/latest.json")
    assert ok.full_url == "https://objects.example/latest.json"


def test_ssl_context_verifies():
    import ssl
    ctx = checker.ssl_context()
    assert ctx.verify_mode == ssl.CERT_REQUIRED
    assert ctx.check_hostname is True


# --- throttle and kill switches -------------------------------------------

class FakeConfig:
    def __init__(self, **data):
        self.data = dict(data)
        self.saved = 0

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value

    def save(self):
        self.saved += 1


@pytest.mark.parametrize("last, due", [
    (None, True),
    ("", True),
    ("garbage", True),
    (12345, True),
    ("2026-12-10T11:00:00", True),                   # naive: unreadable for us
    ((NOW - datetime.timedelta(hours=1)).isoformat(), False),
    ((NOW - datetime.timedelta(hours=23, minutes=59)).isoformat(), False),
    ((NOW - datetime.timedelta(hours=24)).isoformat(), True),
    ((NOW - datetime.timedelta(days=9)).isoformat(), True),
    ((NOW + datetime.timedelta(days=3)).isoformat(), True),   # clock went back
])
def test_check_due(last, due):
    assert checker.check_due(last, NOW) is due


def test_disabled_reasons(tmp_path):
    get = FakeConfig().get
    assert checker.disabled_reason(get, {}, str(tmp_path)) is None
    assert checker.disabled_reason(FakeConfig(update_check_enabled=False).get, {}, str(tmp_path)) == "preference"
    assert checker.disabled_reason(FakeConfig(update_check_enabled=True).get, {}, str(tmp_path)) is None
    assert checker.disabled_reason(get, {"PYGM_NO_UPDATE_CHECK": "1"}, str(tmp_path)) == "environment"
    assert checker.disabled_reason(get, {"PYGM_NO_UPDATE_CHECK": "yes"}, str(tmp_path)) == "environment"
    assert checker.disabled_reason(get, {"PYGM_NO_UPDATE_CHECK": "0"}, str(tmp_path)) is None
    assert checker.disabled_reason(get, {"PYGM_NO_UPDATE_CHECK": ""}, str(tmp_path)) is None
    (tmp_path / "pygamemaker-no-updates").write_text("")
    assert checker.disabled_reason(get, {}, str(tmp_path)) == "marker file"


def test_should_check_automatically(tmp_path):
    exe = str(tmp_path)
    fresh = FakeConfig()
    assert checker.should_check_automatically(fresh.get, NOW, {}, exe, frozen=True) is True
    # source checkouts never check automatically (D2)
    assert checker.should_check_automatically(fresh.get, NOW, {}, exe, frozen=False) is False
    # throttled
    recent = FakeConfig(update_last_check=(NOW - datetime.timedelta(hours=2)).isoformat())
    assert checker.should_check_automatically(recent.get, NOW, {}, exe, frozen=True) is False
    # each kill switch
    off = FakeConfig(update_check_enabled=False)
    assert checker.should_check_automatically(off.get, NOW, {}, exe, frozen=True) is False
    assert checker.should_check_automatically(fresh.get, NOW, {"PYGM_NO_UPDATE_CHECK": "1"}, exe, frozen=True) is False
    (tmp_path / "pygamemaker-no-updates").write_text("")
    assert checker.should_check_automatically(fresh.get, NOW, {}, exe, frozen=True) is False


# --- Qt: the signal reaches the GUI thread --------------------------------

@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def _wait(app, results, timeout=5.0):
    end = time.monotonic() + timeout
    while not results and time.monotonic() < end:
        app.processEvents()
        time.sleep(0.01)


def test_checker_emits_on_gui_thread(qapp, server):
    c = checker.UpdateChecker(config=FakeConfig(), url=server + "/ok", timeout=5)
    results = []
    c.finished.connect(lambda m, manual: results.append((m, manual, threading.current_thread())))
    assert c.start_manual() is True
    _wait(qapp, results)
    assert results, "no signal"
    manifest, manual, thread = results[0]
    assert manifest["version"] == "1.7.0" and manual is True
    assert thread is threading.main_thread()


def test_checker_failure_emits_none(qapp, server):
    c = checker.UpdateChecker(config=FakeConfig(), url=server + "/500", timeout=5)
    results = []
    c.finished.connect(lambda m, manual: results.append((m, manual)))
    c.start_manual()
    _wait(qapp, results)
    assert results == [(None, True)]


def test_automatic_records_attempt_and_respects_throttle(qapp, server, tmp_path):
    cfg = FakeConfig()
    c = checker.UpdateChecker(config=cfg, url=server + "/ok", timeout=5)
    results = []
    c.finished.connect(lambda m, manual: results.append((m, manual)))
    assert c.start_automatic(now=NOW, env={}, exe_dir=str(tmp_path), frozen=True) is True
    assert cfg.data["update_last_check"] == NOW.isoformat() and cfg.saved == 1
    _wait(qapp, results)
    assert results and results[0][1] is False
    # a second launch an hour later does nothing
    later = NOW + datetime.timedelta(hours=1)
    assert c.start_automatic(now=later, env={}, exe_dir=str(tmp_path), frozen=True) is False
    # the next day it checks again
    assert c.start_automatic(now=NOW + datetime.timedelta(hours=25), env={},
                             exe_dir=str(tmp_path), frozen=True) is True


def test_automatic_off_by_kill_switch_records_nothing(qapp, server, tmp_path):
    cfg = FakeConfig(update_check_enabled=False)
    c = checker.UpdateChecker(config=cfg, url=server + "/ok", timeout=5)
    assert c.start_automatic(now=NOW, env={}, exe_dir=str(tmp_path), frozen=True) is False
    assert "update_last_check" not in cfg.data and cfg.saved == 0
    assert c.is_running() is False


def test_manual_ignores_kill_switches(qapp, server, tmp_path):
    (tmp_path / "pygamemaker-no-updates").write_text("")
    cfg = FakeConfig(update_check_enabled=False)
    c = checker.UpdateChecker(config=cfg, url=server + "/ok", timeout=5)
    results = []
    c.finished.connect(lambda m, manual: results.append(m))
    assert c.start_manual() is True
    _wait(qapp, results)
    assert results[0]["version"] == "1.7.0"


def test_only_one_check_at_a_time(qapp, server):
    c = checker.UpdateChecker(config=FakeConfig(), url=server + "/slow", timeout=5)
    results = []
    c.finished.connect(lambda m, manual: results.append(m))
    assert c.start_manual() is True
    assert c.start_manual() is False
    _wait(qapp, results)
