"""Runs installer.download on a daemon thread for the GUI (unit U8 of
docs/AUTO_UPDATE_PLAN.md). Signals arrive on the thread this object lives in
(the GUI thread), like checker.UpdateChecker."""

import threading

from PySide6.QtCore import QObject, Signal

from core.updates import installer


class DownloadWorker(QObject):
    progress = Signal(object, object)       # done, total (object: sizes may pass 2**31)
    finished = Signal(object, object)       # Path or None, InstallError or None

    def __init__(self, parent=None, url=None):
        super().__init__(parent)
        self._url = url                     # tests: a local server instead of GitHub
        self._cancel = threading.Event()
        self._thread = None

    def start(self, manifest, key, directory, frozen=None):
        if self.is_running():
            return False
        self._cancel.clear()

        def report(done, total):
            try:
                self.progress.emit(done, total)
            except RuntimeError:            # the IDE closed meanwhile
                pass

        def run():
            path, error = None, None
            try:
                path = installer.download(manifest, key, directory, progress=report,
                                          cancel=self._cancel.is_set, url=self._url,
                                          frozen=frozen)
            except installer.InstallError as exc:
                error = exc
            except Exception as exc:        # never leave the GUI waiting
                error = installer.InstallError("network", str(exc))
            try:
                self.finished.emit(path, error)
            except RuntimeError:
                pass

        self._thread = threading.Thread(target=run, name="pygm-update-download", daemon=True)
        self._thread.start()
        return True

    def cancel(self):
        self._cancel.set()

    def is_running(self):
        return self._thread is not None and self._thread.is_alive()
