"""The "a new version is available" bar (unit U4 of docs/AUTO_UPDATE_PLAN.md).

A slim strip at the top of the main window, not a modal dialog, so it never
interrupts a lesson. It only shows text and emits signals; the IDE
(core/ide/_updates.py) decides what each button does.
"""

from PySide6.QtCore import QEvent, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton


class UpdateNoticeBar(QFrame):
    whats_new_clicked = Signal()
    download_clicked = Signal()
    later_clicked = Signal()
    skip_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("updateNoticeBar")
        self.setFrameShape(QFrame.StyledPanel)
        self.setStyleSheet(
            "#updateNoticeBar { background: #fff4c2; border: 1px solid #e0c060; border-radius: 3px; }"
            "#updateNoticeBar QLabel { color: #3a3000; }")
        self._version = ""

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 3, 4, 3)
        self.message = QLabel()
        layout.addWidget(self.message, 1)
        self.whats_new_button = QPushButton()
        self.download_button = QPushButton()
        self.later_button = QPushButton()
        self.skip_button = QPushButton()
        for button, signal in ((self.whats_new_button, self.whats_new_clicked),
                               (self.download_button, self.download_clicked),
                               (self.later_button, self.later_clicked),
                               (self.skip_button, self.skip_clicked)):
            button.clicked.connect(signal)
            layout.addWidget(button)
        self.retranslate()
        self.hide()

    def show_version(self, version):
        self._version = version
        self.retranslate()
        self.show()

    def version(self):
        return self._version

    def retranslate(self):
        self.message.setText(self.tr("PyGameMaker {0} is available.").format(self._version))
        self.whats_new_button.setText(self.tr("What's new"))
        self.download_button.setText(self.tr("Download"))
        self.later_button.setText(self.tr("Later"))
        self.skip_button.setText(self.tr("Skip this version"))

    def changeEvent(self, event):
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate()
        super().changeEvent(event)
