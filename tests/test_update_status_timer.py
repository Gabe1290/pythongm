"""The status bar's "Ready" reset can't outlive the window.

update_status() resets the label to "Ready" 3 s later. It used a bare lambda,
so a window destroyed within those 3 s left a timer that called setText on a
deleted QLabel (RuntimeError, raised from the Qt event loop into whichever
test was running then -- 2026-12-08). The label is now the timer's context
object, so Qt drops the timer with it.
"""

import os
import sys
import time
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).parent.parent))

from conftest import skip_without_pyside6, dispose_qt_widget  # noqa: E402


@skip_without_pyside6
def test_ready_reset_is_tied_to_the_status_label():
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from core.ide_window import PyGameMakerIDE
    from utils.config import Config

    with patch.object(Config, "save", return_value=True):
        ide = PyGameMakerIDE()
    try:
        calls = []
        with patch("core.ide_window.QTimer.singleShot",
                   side_effect=lambda *a: calls.append(a)):
            ide.update_status("Project saved")
        assert ide.status_label.text() == "Project saved"
        assert len(calls) == 1
        msec, context, func = calls[0]
        assert msec == 3000 and context is ide.status_label
        func()
        assert ide.status_label.text() == ide.tr("Ready")
    finally:
        dispose_qt_widget(ide)


@skip_without_pyside6
def test_destroyed_window_drops_the_pending_reset():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from core.ide_window import PyGameMakerIDE
    from utils.config import Config

    with patch.object(Config, "save", return_value=True):
        ide = PyGameMakerIDE()
    errors = []
    old_hook = sys.excepthook
    sys.excepthook = lambda *exc: errors.append(exc)
    try:
        with patch("core.ide_window.QTimer.singleShot") as single_shot:
            ide.update_status("x")
        msec, context, func = single_shot.call_args[0]
        # Re-arm it for real, with a short delay, then destroy the window.
        from PySide6.QtCore import QTimer
        QTimer.singleShot(30, context, func)
        dispose_qt_widget(ide)
        end = time.time() + 0.3
        while time.time() < end:
            app.processEvents()
    finally:
        sys.excepthook = old_hook
    assert errors == []
