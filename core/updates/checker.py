"""The background update check (unit U3 of docs/AUTO_UPDATE_PLAN.md).

Fetches latest.json on a daemon thread and hands the parsed manifest (or
None) to the GUI thread through a Qt signal. Silent on every failure:
offline, proxy, 404, bad JSON are logged at debug level only, because a
classroom without internet must never see an error for something it did not
ask for.

What is sent: one GET with `User-Agent: PyGameMaker/<version>`. Nothing else
(no machine id, no language, no project data).

When the automatic check runs (D2, D4):
  - frozen (released) builds only; a source checkout checks only when asked
    (Help -> Check for Updates);
  - at most once per CHECK_INTERVAL, recorded in `update_last_check`;
  - never if any kill switch is set: the `update_check_enabled` preference,
    the env var PYGM_NO_UPDATE_CHECK=1, or a file named
    `pygamemaker-no-updates` next to the executable (survives classroom
    accounts reset at logout).
The manual check ignores the switches and the throttle: the user asked.

PYGM_UPDATE_MANIFEST_URL replaces the URL (https, http or file://) to test
against a pre-release or a local manifest.

Whether to *show* the result is version_check.should_offer's job (U4).
"""

import datetime
import os
import ssl
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request

from PySide6.QtCore import QObject, Signal

from core.logger import get_logger
from core.updates import version_check

logger = get_logger(__name__)

MANIFEST_URL = "https://github.com/Gabe1290/pythongm/releases/latest/download/latest.json"
TIMEOUT_SECONDS = 5
CHECK_INTERVAL = datetime.timedelta(hours=24)

ENV_URL = "PYGM_UPDATE_MANIFEST_URL"
ENV_DISABLE = "PYGM_NO_UPDATE_CHECK"
MARKER_FILE = "pygamemaker-no-updates"
PREF_ENABLED = "update_check_enabled"
PREF_LAST_CHECK = "update_last_check"

_ALLOWED_SCHEMES = ("https", "http", "file")


def current_version():
    from core import __version__
    return __version__


def is_frozen():
    return bool(getattr(sys, "frozen", False))


def executable_dir():
    return os.path.dirname(os.path.abspath(sys.executable))


def manifest_url(env=None):
    env = os.environ if env is None else env
    return env.get(ENV_URL) or MANIFEST_URL


def asset_download_url(manifest, key, env=None):
    """Where to download this platform's file. Normally the tag-pinned GitHub
    URL (version_check.asset_url). With ENV_URL set -- a `-rc` pre-release's
    latest.json, or a local rehearsal folder (U12) -- the file NEXT TO that
    latest.json, so a whole update can be rehearsed without publishing
    anything. The file name is a bare name (parse_manifest), so it can't
    leave that folder. None if the manifest has no asset for `key`."""
    if not manifest or key not in manifest.get("assets", {}):
        return None
    env = os.environ if env is None else env
    override = env.get(ENV_URL)
    if override:
        return urllib.parse.urljoin(override, manifest["assets"][key]["file"])
    return version_check.asset_url(manifest, key)


def disabled_reason(config_get, env=None, exe_dir=None):
    """Which kill switch is on ('preference', 'environment', 'marker file'),
    or None if the automatic check is allowed."""
    env = os.environ if env is None else env
    if config_get(PREF_ENABLED, True) is False:
        return "preference"
    if env.get(ENV_DISABLE, "").strip() not in ("", "0"):
        return "environment"
    exe_dir = executable_dir() if exe_dir is None else exe_dir
    if exe_dir and os.path.exists(os.path.join(exe_dir, MARKER_FILE)):
        return "marker file"
    return None


def check_due(last_check, now):
    """True if CHECK_INTERVAL has passed since `last_check` (an ISO string as
    stored in the config). Missing, unreadable or future values -> due, so a
    damaged or clock-skewed config can't silence the check for ever."""
    if not isinstance(last_check, str):
        return True
    try:
        last = datetime.datetime.fromisoformat(last_check)
    except ValueError:
        return True
    if last.tzinfo is None:
        return True
    return not (last <= now < last + CHECK_INTERVAL)


def should_check_automatically(config_get, now, env=None, exe_dir=None, frozen=None):
    frozen = is_frozen() if frozen is None else frozen
    if not frozen:
        return False
    if disabled_reason(config_get, env, exe_dir) is not None:
        return False
    return check_due(config_get(PREF_LAST_CHECK, None), now)


def ssl_context():
    """The system's CAs plus certifi's when available. A frozen build carries
    its own OpenSSL, whose built-in CA path may not exist on the user's
    distribution; certifi's bundle (shipped in the build) covers that, and the
    system store still covers a school's own CA (e.g. a filtering proxy).
    Verification is never disabled."""
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(certifi.where())
    except Exception as exc:                        # certifi missing or unreadable
        logger.debug("certifi not used: %s", exc)
    return ctx


class _NoDowngradeRedirect(urllib.request.HTTPRedirectHandler):
    """Follow redirects (GitHub's /latest/download/ is one), but never from
    https to anything else."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if req.full_url.lower().startswith("https:") and not newurl.lower().startswith("https:"):
            raise urllib.error.HTTPError(newurl, code, "refused https downgrade", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_manifest(url=None, timeout=TIMEOUT_SECONDS, version=None):
    """GET the manifest and parse it. Returns the version_check.parse_manifest
    dict, or None on any failure (never raises)."""
    url = manifest_url() if url is None else url
    version = current_version() if version is None else version
    try:
        scheme = url.split(":", 1)[0].lower()
        if scheme not in _ALLOWED_SCHEMES:
            logger.debug("update check: refused URL scheme %r", scheme)
            return None
        opener = urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=ssl_context()), _NoDowngradeRedirect())
        request = urllib.request.Request(url, headers={"User-Agent": f"PyGameMaker/{version}"})
        with opener.open(request, timeout=timeout) as response:
            status = getattr(response, "status", None)
            if status is not None and status != 200:
                logger.debug("update check: HTTP %s", status)
                return None
            data = response.read(version_check.MANIFEST_MAX_BYTES + 1)
        manifest = version_check.parse_manifest(data)
        if manifest is None:
            logger.debug("update check: manifest rejected (%d bytes)", len(data))
        return manifest
    except Exception as exc:                        # offline, proxy, timeout, 404, TLS ...
        logger.debug("update check failed: %s", exc)
        return None


class UpdateChecker(QObject):
    """Runs fetch_manifest on a daemon thread; `finished(manifest, manual)` is
    delivered on the thread this object lives in (the GUI thread), with
    manifest None on failure."""

    finished = Signal(object, bool)

    def __init__(self, parent=None, config=None, url=None, timeout=TIMEOUT_SECONDS):
        super().__init__(parent)
        if config is None:
            from utils.config import Config
            config = Config
        self._config = config
        self._url = url
        self._timeout = timeout
        self._thread = None

    def start_automatic(self, now=None, env=None, exe_dir=None, frozen=None):
        """Start a check if D2/D4 allow it. Returns True if one was started.
        The attempt is recorded before it runs, so an offline school tries at
        most once a day."""
        now = datetime.datetime.now(datetime.timezone.utc) if now is None else now
        if not should_check_automatically(self._config.get, now, env, exe_dir, frozen):
            return False
        self._config.set(PREF_LAST_CHECK, now.isoformat())
        try:
            self._config.save()
        except Exception as exc:
            logger.debug("could not save %s: %s", PREF_LAST_CHECK, exc)
        return self._start(manual=False)

    def start_manual(self):
        """Help -> Check for Updates: ignores the throttle and kill switches."""
        return self._start(manual=True)

    def is_running(self):
        return self._thread is not None and self._thread.is_alive()

    def _start(self, manual):
        if self.is_running():
            return False
        url, timeout = self._url, self._timeout

        def run():
            manifest = fetch_manifest(url, timeout)
            try:
                self.finished.emit(manifest, manual)
            except RuntimeError:                    # the IDE closed meanwhile
                pass

        self._thread = threading.Thread(target=run, name="pygm-update-check", daemon=True)
        self._thread.start()
        return True
