"""Update notice, Help -> Check for Updates (unit U4 of docs/AUTO_UPDATE_PLAN.md).

The automatic check starts a few seconds after the IDE is up (only in
released builds, at most once a day, never with a kill switch on: see
core/updates/checker.py). If version_check.should_offer says so, a bar
appears at the top of the window; nothing ever installs by itself (D1).

tr() here runs under the concrete PyGameMakerIDE context (mixin landmine,
CLAUDE.md 2026-11-21): translate these strings there.
"""

import datetime

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QMessageBox

from core.logger import get_logger
from core.updates import checker, version_check
from core.updates.notice_bar import UpdateNoticeBar
from utils.config import Config

logger = get_logger(__name__)

PREF_SKIPPED = "update_skipped_version"
AUTOMATIC_CHECK_DELAY_MS = 5000


class UpdatesMixin:

    def _setup_update_check(self):
        """Build the (hidden) bar and schedule the automatic check. Never
        lets a problem here stop the IDE from starting."""
        self._update_manifest = None
        try:
            self.update_checker = checker.UpdateChecker(self)
            self.update_checker.finished.connect(self._on_update_check_finished)
            self.update_notice_bar = UpdateNoticeBar(self)
            self.centralWidget().layout().insertWidget(0, self.update_notice_bar)
            bar = self.update_notice_bar
            bar.whats_new_clicked.connect(self._update_open_notes)
            bar.download_clicked.connect(self._update_download)
            bar.later_clicked.connect(self._update_later)
            bar.skip_clicked.connect(self._update_skip)
            QTimer.singleShot(AUTOMATIC_CHECK_DELAY_MS, self._start_automatic_update_check)
        except Exception as exc:
            logger.warning("update check not set up: %s", exc)

    def _start_automatic_update_check(self):
        try:
            self.update_checker.start_automatic()
        except Exception as exc:
            logger.debug("automatic update check not started: %s", exc)

    def check_for_updates(self):
        """Help -> Check for Updates...: always asks, and always answers."""
        if not self.update_checker.start_manual():
            self.update_status(self.tr("Already checking for updates..."))
            return
        self.update_status(self.tr("Checking for updates..."))

    def _on_update_check_finished(self, manifest, manual):
        now = datetime.datetime.now(datetime.timezone.utc)
        current = checker.current_version()
        skipped = Config.get(PREF_SKIPPED)
        if version_check.should_offer(manifest, current, now, skipped, manual):
            self._update_manifest = manifest
            self.update_notice_bar.show_version(manifest["version"])
            return
        if not manual:
            return
        if manifest is None:
            QMessageBox.information(
                self, self.tr("Check for Updates"),
                self.tr("Couldn't reach GitHub to check for updates.\n\n"
                        "Check the internet connection and try again later."))
        else:
            QMessageBox.information(
                self, self.tr("Check for Updates"),
                self.tr("You have the latest version (PyGameMaker {0}).").format(current))

    def _open_update_url(self, url):
        QDesktopServices.openUrl(QUrl(url))

    def _update_open_notes(self):
        if self._update_manifest:
            self._open_update_url(self._update_manifest["notes_url"])

    def _update_download(self):
        """A released build downloads this platform's file directly; a source
        checkout or an unknown platform gets the releases page."""
        url = None
        if checker.is_frozen():
            url = version_check.asset_url(self._update_manifest, version_check.platform_key())
        self._open_update_url(url or version_check.RELEASES_URL)

    def _update_later(self):
        self.update_notice_bar.hide()

    def _update_skip(self):
        if self._update_manifest:
            Config.set(PREF_SKIPPED, self._update_manifest["version"])
            Config.save()
        self.update_notice_bar.hide()
