"""The Examples dialog: a searchable, themed list of the bundled examples.

In a classroom the Welcome tab shows one quiet "Examples..." button (examples level
``collapsed``) instead of a long dropdown; this dialog is where a student or teacher picks one.
It lists only the few examples the edition features, with "Show all examples" for the rest
(docs/CLASSROOM_PROJECTS_PLAN.md, A6).
"""

from pathlib import Path
from typing import List, Optional, Tuple

from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QLabel, QLineEdit, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout,
)

from utils import examples as _examples


def _theme_of(relative_path: str) -> str:
    folder = relative_path.rstrip("/").rsplit("/", 1)[-1]
    for entry in _examples.load_manifest():
        if entry["folder"] == folder:
            return entry.get("theme") or "Other"
    return "Other"


class ExamplesDialog(QDialog):
    """Pick an example. ``chosen_path`` is its folder after the dialog is accepted."""

    def __init__(self, samples: List[Tuple[str, str]], repo_root: Path,
                 featured_folders: Optional[List[str]] = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Examples"))
        self.resize(520, 520)
        self._repo_root = Path(repo_root)
        self._samples = [(rel, label) for rel, label in samples
                         if (self._repo_root / rel / "project.json").exists()]
        self._featured = set(featured_folders) if featured_folders else None
        self.chosen_path: Optional[Path] = None

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(self.tr("Open an example to play it or to look at how it is made. "
                                        "Use Save As to keep your own copy.")))

        self._search = QLineEdit()
        self._search.setPlaceholderText(self.tr("Search examples..."))
        self._search.setClearButtonEnabled(True)
        self._search.textChanged.connect(self._refill)
        layout.addWidget(self._search)

        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setCursor(Qt.PointingHandCursor)
        self._tree.itemActivated.connect(self._on_activated)
        self._tree.itemSelectionChanged.connect(self._update_buttons)
        layout.addWidget(self._tree, 1)

        self._show_all = QCheckBox(self.tr("Show all examples"))
        self._show_all.setVisible(self._featured is not None and any(
            self._folder(rel) not in self._featured for rel, _ in self._samples))
        self._show_all.toggled.connect(self._refill)
        layout.addWidget(self._show_all)

        self._buttons = QDialogButtonBox(QDialogButtonBox.Open | QDialogButtonBox.Cancel)
        self._buttons.accepted.connect(self._accept_selected)
        self._buttons.rejected.connect(self.reject)
        layout.addWidget(self._buttons)

        self._refill()

    # ------------------------------------------------------------------

    @staticmethod
    def _folder(relative_path: str) -> str:
        return relative_path.rstrip("/").rsplit("/", 1)[-1]

    def _visible_samples(self) -> List[Tuple[str, str]]:
        query = self._search.text().strip().lower()
        out = []
        for rel, label in self._samples:
            if self._featured is not None and not self._show_all.isChecked() \
                    and not query and self._folder(rel) not in self._featured:
                continue
            shown = QCoreApplication.translate("WelcomeTab", label)
            if query and query not in shown.lower() and query not in self._folder(rel):
                continue
            out.append((rel, shown))
        return out

    # Proper names and symbols read the same in every language: shown as they are.
    _UNTRANSLATED_THEMES = {"2.5D", "micro:bit", "Thymio", "Match-3", "Block World"}

    def _theme_label(self, theme: str) -> str:
        if theme in self._UNTRANSLATED_THEMES:
            return theme
        return QCoreApplication.translate("ExamplesDialog", theme)

    def _refill(self, *_):
        self._tree.clear()
        groups = {}
        for rel, shown in self._visible_samples():
            theme = _theme_of(rel)
            parent = groups.get(theme)
            if parent is None:
                parent = QTreeWidgetItem(self._tree, [self._theme_label(theme)])
                parent.setFlags(Qt.ItemIsEnabled)
                parent.setExpanded(True)
                groups[theme] = parent
            item = QTreeWidgetItem(parent, [shown])
            item.setData(0, Qt.UserRole, rel)
        self._tree.expandAll()
        self._update_buttons()

    def _selected_relative_path(self) -> Optional[str]:
        items = self._tree.selectedItems()
        return items[0].data(0, Qt.UserRole) if items else None

    def _update_buttons(self):
        self._buttons.button(QDialogButtonBox.Open).setEnabled(self._selected_relative_path() is not None)

    def _on_activated(self, item, _column=0):
        if item.data(0, Qt.UserRole):
            self._accept_selected()

    def _accept_selected(self):
        rel = self._selected_relative_path()
        if rel:
            self.chosen_path = self._repo_root / rel
            self.accept()

    # Names the theme strings for translation extraction: the tr() calls the scanner sees.
    def _theme_names(self):
        return [self.tr("Maze"), self.tr("Platform"), self.tr("Views"), self.tr("Network"),
                self.tr("Blocks"), self.tr("Shooter"), self.tr("Adventure"), self.tr("Other")]
