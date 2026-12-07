"""Update notice, Help -> Check for Updates (U4) and Install (U8) --
docs/AUTO_UPDATE_PLAN.md.

The automatic check starts a few seconds after the IDE is up (only in
released builds, at most once a day, never with a kill switch on: see
core/updates/checker.py). If version_check.should_offer says so, a bar
appears at the top of the window; nothing ever installs by itself (D1).

tr() here runs under the concrete PyGameMakerIDE context (mixin landmine,
CLAUDE.md 2026-11-21): translate these strings there.
"""

import datetime
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication, QMessageBox, QProgressDialog

from core.logger import get_logger
from core.updates import checker, installer, swap, version_check
from core.updates.download_worker import DownloadWorker, SelfTestWorker
from core.updates.notice_bar import UpdateNoticeBar
from utils.config import Config

logger = get_logger(__name__)

PREF_SKIPPED = "update_skipped_version"
AUTOMATIC_CHECK_DELAY_MS = 5000

# Level 2 (in-place install, Windows/Linux released builds). Switched on in U10,
# once download (U7/U8), self-test + swap (U9) and restart (U10) all exist.
# Setting it False brings back the Level 1 Download button everywhere.
IN_PLACE_UPDATES = True

# InstallError codes meaning "the file was not what the manifest promised".
_DAMAGED = ("too_large", "size_mismatch", "hash_mismatch", "bad_archive")


class UpdatesMixin:

    def _setup_update_check(self):
        """Build the (hidden) bar and schedule the automatic check. Never
        lets a problem here stop the IDE from starting."""
        self._update_manifest = None
        self._update_worker = None
        self._update_progress = None
        self._update_downloaded_path = None
        self._update_self_test_worker = None
        self._update_restart_target = None
        self._update_first_run = None
        try:
            self.update_checker = checker.UpdateChecker(self)
            self.update_checker.finished.connect(self._on_update_check_finished)
            self.update_notice_bar = UpdateNoticeBar(self)
            self.centralWidget().layout().insertWidget(0, self.update_notice_bar)
            bar = self.update_notice_bar
            bar.whats_new_clicked.connect(self._update_open_notes)
            bar.download_clicked.connect(self._update_download)
            bar.install_clicked.connect(self._update_install)
            bar.later_clicked.connect(self._update_later)
            bar.skip_clicked.connect(self._update_skip)
            QTimer.singleShot(AUTOMATIC_CHECK_DELAY_MS, self._start_automatic_update_check)
            QApplication.instance().aboutToQuit.connect(self._update_relaunch_if_requested)
            QApplication.instance().aboutToQuit.connect(self._update_first_run_quit)
        except Exception as exc:
            logger.warning("update check not set up: %s", exc)
        self._update_begin_first_run()

    # --- U11: first start after an in-place update ----------------------------

    def _update_begin_first_run(self, frozen=None):
        """Released builds only. The first start of a freshly installed version
        confirms it after FIRST_RUN_CONFIRM_SECONDS with the window up; see
        core/updates/swap.py. Never stops the IDE from starting."""
        frozen = checker.is_frozen() if frozen is None else frozen
        if not frozen:
            return
        try:
            self._update_first_run = swap.begin_first_run(
                checker.current_version(), self._update_current_executable())
        except Exception as exc:
            logger.warning("update first-run check failed: %s", exc)
            return
        if self._update_first_run == "verify":
            QTimer.singleShot(swap.FIRST_RUN_CONFIRM_SECONDS * 1000, self._update_confirm_first_run)
        elif self._update_first_run == "crashed":
            logger.warning("the updated PyGameMaker did not close properly on an earlier "
                           "start; the previous version is kept")

    def _update_confirm_first_run(self):
        if self._update_first_run != "verify":
            return
        if not self.isVisible():                # not up yet: wait for a real window
            QTimer.singleShot(swap.FIRST_RUN_CONFIRM_SECONDS * 1000, self._update_confirm_first_run)
            return
        try:
            swap.confirm_first_run(checker.current_version(), self._update_current_executable())
        except Exception as exc:
            logger.warning("update first-run confirmation failed: %s", exc)
        self._update_first_run = "confirmed"

    def _update_first_run_quit(self):
        """aboutToQuit: a clean quit before the confirmation is not a crash."""
        if self._update_first_run == "verify":
            try:
                swap.abandon_first_run(checker.current_version())
            except Exception as exc:
                logger.warning("update first-run state not reset: %s", exc)
            self._update_first_run = None

    def _update_kept_old_note(self):
        """Extra paragraph for the Check for Updates answers when a crash after
        an update left the previous version in place; else ""."""
        if not checker.is_frozen():
            return ""
        try:
            current = self._update_current_executable()
            old = swap.kept_old_file(current)
        except Exception:
            return ""
        if old is None:
            return ""
        return "\n\n" + self.tr(
            "This version did not close properly the first time it ran, so your previous "
            "version is kept as {0}. To go back to it, delete {1} and rename {0} to {1}."
        ).format(old.name, current.name)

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
            can_install, reason = self._update_install_state(manifest)
            self.update_notice_bar.set_install_mode(can_install, read_only=(reason == "not_writable"))
            self.update_notice_bar.show_version(manifest["version"])
            return
        if not manual:
            return
        if manifest is None:
            QMessageBox.information(
                self, self.tr("Check for Updates"),
                self.tr("Couldn't reach GitHub to check for updates.\n\n"
                        "Check the internet connection and try again later.")
                + self._update_kept_old_note())
        else:
            QMessageBox.information(
                self, self.tr("Check for Updates"),
                self.tr("You have the latest version (PyGameMaker {0}).").format(current)
                + self._update_kept_old_note())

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
            url = checker.asset_download_url(self._update_manifest, version_check.platform_key())
        self._open_update_url(url or version_check.RELEASES_URL)

    def _update_later(self):
        self.update_notice_bar.hide()

    def _update_skip(self):
        if self._update_manifest:
            Config.set(PREF_SKIPPED, self._update_manifest["version"])
            Config.save()
        self.update_notice_bar.hide()

    # --- Level 2: Install (U8) --------------------------------------------

    def _update_install_state(self, manifest):
        """(can_install, reason code): Install only where installer.preflight
        passes (frozen Windows/Linux build, asset present, writable folder)."""
        if not IN_PLACE_UPDATES:
            return False, None
        try:
            installer.preflight(manifest, version_check.platform_key(), installer.install_dir())
        except installer.InstallError as exc:
            return False, exc.code
        except Exception as exc:
            logger.debug("install preflight failed: %s", exc)
            return False, None
        return True, None

    def _update_install(self):
        """Install button: download + verify on a worker thread, with a
        progress dialog that can cancel. The IDE stays usable meanwhile."""
        manifest = self._update_manifest
        if not manifest or (self._update_worker and self._update_worker.is_running()):
            return
        worker = DownloadWorker(self)
        worker.progress.connect(self._on_update_download_progress)
        worker.finished.connect(self._on_update_download_finished)
        self._update_worker = worker

        dialog = QProgressDialog(
            self.tr("Downloading PyGameMaker {0}...").format(manifest["version"]),
            self.tr("Cancel"), 0, 1000, self)
        dialog.setWindowTitle(self.tr("Update PyGameMaker"))
        dialog.setWindowModality(Qt.NonModal)
        dialog.setMinimumDuration(0)
        dialog.setAutoClose(False)
        dialog.setAutoReset(False)
        dialog.setValue(0)
        dialog.canceled.connect(worker.cancel)
        self._update_progress = dialog
        self.update_notice_bar.set_busy(True)
        dialog.show()
        worker.start(manifest, version_check.platform_key(), installer.install_dir())

    def _from_stale_worker(self):
        """A signal from an earlier, abandoned download must not touch the
        dialog or state of the current one."""
        sender = self.sender()
        return sender is not None and sender is not self._update_worker

    def _on_update_download_progress(self, done, total):
        if self._from_stale_worker():
            return
        if self._update_progress is not None and total:
            self._update_progress.setValue(min(1000, int(1000 * done / total)))

    def _on_update_download_finished(self, path, error):
        if self._from_stale_worker():
            if path is not None:                    # verified but abandoned: tidy up
                installer.discard(path.parent, version_check.platform_key())
            return
        if self._update_progress is not None:
            self._update_progress.close()
            self._update_progress.deleteLater()
            self._update_progress = None
        self.update_notice_bar.set_busy(False)
        if error is None:
            self._update_after_download(path)
            return
        if error.code == "cancelled":
            self.update_status(self.tr("Update cancelled."))
            return
        QMessageBox.warning(self, self.tr("Update PyGameMaker"),
                            self._update_error_message(error))

    def _update_error_message(self, error):
        if error.code == "network":
            return self.tr("The download failed. Check the internet connection and try again.")
        if error.code in _DAMAGED:
            return self.tr("The downloaded file was damaged or not the expected one, so it was "
                           "deleted. Nothing was changed; try again later.")
        if error.code == "not_writable":
            return self.tr("PyGameMaker can't write to its own folder, so it can't update "
                           "itself. Use Download instead.")
        return self.tr("The update could not be installed ({0}). Nothing was changed.").format(
            error.code)

    def _update_after_download(self, path):
        """The new build is downloaded and verified: self-test it (D7) on a
        thread, behind a busy indicator, then swap it in."""
        self._update_downloaded_path = path
        version = self._update_manifest["version"]
        self.update_status(self.tr("PyGameMaker {0} downloaded and verified.").format(version))
        dialog = QProgressDialog(self.tr("Checking the new version..."), "", 0, 0, self)
        dialog.setCancelButton(None)                # the check can't be half-done
        dialog.setWindowTitle(self.tr("Update PyGameMaker"))
        dialog.setWindowModality(Qt.NonModal)
        dialog.setMinimumDuration(0)
        self._update_progress = dialog
        self.update_notice_bar.set_busy(True)
        dialog.show()
        worker = SelfTestWorker(self)
        worker.finished.connect(self._on_update_self_test_finished)
        self._update_self_test_worker = worker
        worker.start(path, version)

    def _update_current_executable(self):
        return Path(sys.executable).resolve()

    def _on_update_self_test_finished(self, ok, detail):
        if self._update_progress is not None:
            self._update_progress.close()
            self._update_progress.deleteLater()
            self._update_progress = None
        self.update_notice_bar.set_busy(False)
        path = self._update_downloaded_path
        version = self._update_manifest["version"]
        key = version_check.platform_key()
        if not ok:
            logger.warning("update self-test failed: %s", detail)
            installer.discard(path.parent, key)
            self._update_downloaded_path = None
            QMessageBox.warning(
                self, self.tr("Update PyGameMaker"),
                self.tr("The new version failed its self-check, so it was not installed. "
                        "Your current version is unchanged.") + "\n\n" + detail)
            return
        current = self._update_current_executable()
        try:
            old = swap.swap(current, path, windows=(key == "windows"))
        except swap.SwapError as exc:
            logger.warning("update swap failed: %s", exc)
            installer.discard(path.parent, key)
            self._update_downloaded_path = None
            QMessageBox.warning(self, self.tr("Update PyGameMaker"),
                                self.tr("The new version could not be put in place.")
                                + "\n\n" + str(exc))
            return
        self._update_downloaded_path = None
        try:
            swap.write_state(checker.current_version(), version, old)
        except OSError as exc:
            logger.warning("could not record the update state: %s", exc)
        self.update_notice_bar.hide()
        self._update_installed(version, old)

    def _update_installed(self, version, old):
        """The new build is in place (the previous one kept as `old`): offer
        to restart now (U10). Later = it starts at the next launch."""
        if self._update_ask_restart(version):
            self._update_restart()
        else:
            self.update_status(self.tr("PyGameMaker {0} will start the next time you open "
                                       "PyGameMaker.").format(version))

    def _update_ask_restart(self, version):
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Information)
        box.setWindowTitle(self.tr("Update PyGameMaker"))
        box.setText(self.tr("PyGameMaker {0} is installed. Restart now to use it?").format(version))
        restart = box.addButton(self.tr("Restart Now"), QMessageBox.AcceptRole)
        box.addButton(self.tr("Later"), QMessageBox.RejectRole)
        box.setDefaultButton(restart)
        box.exec()
        return box.clickedButton() is restart

    def _update_restart(self):
        """Restart through the NORMAL close path, so the unsaved-project prompt
        still runs; if the user cancels it, nothing restarts. The new build is
        started in aboutToQuit (_update_relaunch_if_requested)."""
        self._update_restart_target = self._update_current_executable()
        if not self.close():
            self._update_restart_target = None      # close cancelled: no restart
            return
        QApplication.quit()                         # even if another window is still open

    def _update_relaunch_if_requested(self):
        """aboutToQuit. The single-instance lock is released FIRST: a new IDE
        that still found it would ask this dying one to raise itself and exit,
        leaving the user with nothing open."""
        target = self._update_restart_target
        if not target:
            return
        self._update_restart_target = None
        guard = getattr(QApplication.instance(), "_single_instance_guard", None)
        if guard is not None:
            guard.close()
        swap.relaunch(target)
