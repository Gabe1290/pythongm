#!/usr/bin/env python3
"""
Welcome Tab Widget for PyGameMaker IDE.

Shown when no editors are open. Two-column layout:
  - Left:  "Get started" (new / open / import) + "Try a sample"
  - Right: "Continue where you left off" (inline recent-projects list)

Styling stays palette-driven so the user's selected theme (dark / light /
default) is respected. Sample-project buttons import the bundled .gmk
files into a user-chosen output folder so the original samples are not
modified.
"""

from datetime import datetime
from pathlib import Path
from typing import List, Tuple

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFrame, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QMenu, QPushButton, QSizePolicy, QSplitter, QTextBrowser,
    QVBoxLayout, QWidget,
)

from core.logger import get_logger
from utils.config import Config

logger = get_logger(__name__)

# Bundled sample games the Welcome tab can offer as starting points.
# Paths are relative to the repo root and resolve to **native pygm2
# project folders** (examples/<name>/project.json) — *not* .gmk files.
# The samples ship in git so a fresh clone has them ready to play.
# Clicking a sample copies the folder into the user's working area
# rather than opening the original in-place, so the bundled samples
# stay pristine. Missing folders are skipped silently by
# `_build_left_column`, so trimming this list is also a valid way to
# disable an entry.
SAMPLE_PROJECTS: List[Tuple[str, str]] = [
    ("examples/maze_1", "Maze — Level 1"),
    ("examples/maze_2", "Maze — Level 2"),
    ("examples/maze_3", "Maze — Level 3"),
    ("examples/maze_4", "Maze — Level 4"),
    ("examples/plateforme_1", "Platform — Level 1"),
    ("examples/plateforme_2", "Platform — Level 2"),
    ("examples/plateforme_3", "Platform — Level 3"),
    ("examples/match3_1", "Match-3 — Level 1"),
    ("examples/match3_2", "Match-3 — Level 2"),
    ("examples/match3_3", "Match-3 — Level 3"),
    ("examples/views_1", "Views — Level 1"),
    ("examples/views_2", "Views — Level 2"),
    ("examples/raycast_1", "2.5 D — Level 1"),
    ("examples/raycast_2", "2.5 D — Level 2"),
    ("examples/raycast_3", "2.5 D — Level 3"),
    ("examples/raycast_4", "2.5 D — Level 4"),
    ("examples/raycast_5", "2.5 D — Level 5"),
    ("examples/raycast_6", "2.5 D — Level 6"),
    ("examples/raycast_7", "2.5 D — Level 7"),
    ("examples/raycast_8", "2.5 D — Level 8"),
    ("examples/raycast_9", "2.5 D — Level 9"),
    ("examples/raycast_10", "2.5 D — Level 10"),
    ("examples/raycast_11", "2.5 D — Level 11"),
    ("examples/raycast_12", "2.5 D — Level 12"),
    # multiplayer_lan_1 ("LAN Multiplayer — Demo") is intentionally NOT
    # listed: it has no in-game networking UI and only connects when
    # launched from a terminal with run_game.py --net-host / --net-client,
    # so from the Welcome tab it just runs single-player and looks broken.
    # The reseau_* samples are the real LAN multiplayer examples; reseau_4
    # is the one that hosts/joins straight from Test Game.
    ("examples/reseau_1", "Réseau — Salle partagée"),
    ("examples/reseau_2", "Réseau — Quiz de classe"),
    ("examples/reseau_3", "Réseau — Récolte en équipe"),
    ("examples/reseau_4", "Réseau — Salle partagée (Test Game)"),
    # fichier_1: the file-exchange multiplayer extension's own bundled
    # sample (docs/MULTIPLAYER_FILE_EXCHANGE_PLAN.md Phase 2) -- a
    # different transport from the reseau_*/multiplayer_lan_1 entries
    # above (a shared folder, not a socket), but the same "hosts/joins
    # straight from Test Game" shape as reseau_4. Source string is
    # English, unlike the reseau_* labels above (authored back when that
    # extension was still French-first, see test_extension_action_i18n.py's
    # own docstring) -- translated into all 10 shipped languages in the
    # same commit (scripts, not committed, mirroring
    # add_sample_name_translations.py's approach).
    ("examples/fichier_1", "File Exchange — Tic-Tac-Toe"),
    # microbit_1: a simulated BBC micro:bit drawn in the game window (the
    # micro:bit extension, docs/MICROBIT_EXTENSION_PLAN.md S11). No second
    # machine or hardware needed, so unlike the reseau_* entries it is also
    # offered in the beginner edition. Translated like the other names.
    ("examples/microbit_1", "micro:bit — Dice and Moods"),
    # thymio_hw_test: six small Thymio programs for trying the Aseba export on a
    # REAL robot (extensions/thymio). Needs the Thymio extension switched on and
    # the robot software to be useful, so it is not in the beginner list.
    ("examples/thymio_hw_test", "Thymio — Hardware test"),
    # thymio_fiches_1..3: empty starter rooms for the simulator-only activity
    # sheets in docs/thymio_fiches/ (one robot, no program: the student writes it).
    ("examples/thymio_fiches_1", "Thymio — Activities: free arena"),
    ("examples/thymio_fiches_2", "Thymio — Activities: walls"),
    ("examples/thymio_fiches_3", "Thymio — Activities: floor and tape"),
    ("examples/treasure", "Treasure"),
    ("examples/sky_strike_1", "Sky Strike — Level 1"),
    # docs/BLOCKLY_SCRATCH_PARITY_PLAN.md item 7: the bundled sample
    # pairing Feature 2 ("My Blocks") with a hands-on lesson — three
    # collision events share an obviously-repeated 2-action shape
    # (destroy the coin + add its points), and the README walks the
    # student through replacing the repetition with one custom block.
    # Intentionally absent from junior/beginner's sample_folders
    # whitelist (config/editions.py) — My Blocks is itself excluded from
    # junior's toolbox, so teaching it there would point at a feature
    # that tier doesn't have.
    ("examples/mon_bloc_1", "My Blocks — Lesson 1"),
    # `treasure` and `maze_4` were dropped after rc.12 user testing, then
    # RE-ADDED 2026-07-16 once the GMK importer hardening closed the bugs
    # that had made them unreliable (GM "Applies to" targeting, sprite
    # transparency, the Sleep mis-map, question-chain scoping, nokey/step
    # order, destroy_at_position bbox, execute_script UI metadata — see
    # docs/GMK_IMPORTER_HARDENING_PLAN.md and the per-sample testing passes
    # docs/{treasure,maze_4}_testing_pass.md). maze_4 carries one hand-patch
    # (snap_to_grid on obj_person's wall collisions — pygm2 slide-to-contact
    # vs GM revert-on-block, the maze_1 precedent); it is a genuine gameplay
    # fix, documented in that sample's README. plateforme_1 was likewise
    # added back once its actions round-tripped cleanly.
    # `block_world_1`/`block_world_2` were REMOVED 2026-08-21 (still ship
    # under examples/, just de-showcased) -- the block_world extension's
    # rendering overhead (see TODO.md's "Block World renderer" entry) made
    # the user decide to set that work aside in favor of `sky_strike_1`, a
    # much cheaper vertical shooter with a similar "flying over a world"
    # feel. Not a deletion; re-add the two tuples to bring them back.
]


def _format_mtime(path: Path) -> str:
    """Human-friendly modification-time string. Falls back to '—' if the
    file is missing or stat fails.
    """
    try:
        delta = datetime.now() - datetime.fromtimestamp(path.stat().st_mtime)
    except OSError:
        return "—"
    days = delta.days
    if days < 1:
        hours = int(delta.total_seconds() // 3600)
        if hours < 1:
            return "just now"
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    if days < 30:
        return f"{days} day{'s' if days != 1 else ''} ago"
    months = days // 30
    if months < 12:
        return f"{months} month{'s' if months != 1 else ''} ago"
    years = days // 365
    return f"{years} year{'s' if years != 1 else ''} ago"


class WelcomeTab(QWidget):
    """Welcome tab shown when no editors are open."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        # The recent-projects QListWidget is stored on self so
        # refresh_recent_projects() can rebuild it without recreating
        # the whole tab.
        self._recent_list = None
        self._setup_ui()

    # ------------------------------------------------------------------
    # Layout construction
    # ------------------------------------------------------------------

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(40, 32, 40, 16)
        outer.setSpacing(16)

        # --- Header ---
        title = QLabel(self.tr("Welcome to PyGameMaker IDE"))
        title.setAlignment(Qt.AlignCenter)
        title_font = title.font()
        title_font.setPointSize(22)
        title_font.setBold(True)
        title.setFont(title_font)
        outer.addWidget(title)

        version_label = QLabel(self._version_string())
        version_label.setAlignment(Qt.AlignCenter)
        version_font = version_label.font()
        version_font.setPointSize(10)
        version_label.setFont(version_font)
        # Use the standard "disabled / muted" palette role so this dims
        # automatically in dark themes without us hardcoding a hex colour.
        version_label.setObjectName("welcomeVersionLabel")
        outer.addWidget(version_label)

        outer.addSpacing(8)

        # --- Two-column body ---
        body = QHBoxLayout()
        body.setSpacing(24)
        body.addWidget(self._build_left_column(), 1)
        body.addWidget(self._build_right_column(), 1)
        outer.addLayout(body, 1)

        # --- Footer links ---
        outer.addWidget(self._build_footer())

    def _build_left_column(self) -> QFrame:
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setMinimumWidth(280)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(8)

        lay.addWidget(self._section_heading(self.tr("Get started")))

        # Two primary actions remain visible buttons …
        lay.addWidget(self._action_button(
            self.tr("📄  New Project"), "Ctrl+N", self._on_new_project))
        lay.addWidget(self._action_button(
            self.tr("📂  Open Project..."), "Ctrl+O", self._on_open_project))

        # … the rest fold into a single "More options" dropdown so the
        # column doesn't visually shout six choices at every new user.
        lay.addWidget(self._dropdown_button(
            self.tr("More options"),
            [
                (self.tr("🗜  Open ZIP Project..."),         self._on_open_zip),
                (self.tr("📥  Import GameMaker .gmk..."),    self._on_import_gmk),
                # Open Roberta import: extensions/thymio attaches
                # main_window.import_roberta_xml at startup
                # (docs/THYMIO_EXTENSION_PLAN.md, Stage D3); _on_import_roberta
                # below no-ops via its own hasattr guard if the extension is
                # disabled.
                (self.tr("📥  Import Open Roberta XML..."),  self._on_import_roberta),
            ],
        ))

        lay.addSpacing(12)
        lay.addWidget(self._section_heading(self.tr("Try a sample game")))

        # Sample games are also a dropdown — five vertical buttons made the
        # Welcome tab feel overstuffed (user feedback after first revision).
        # Each sample is a native pygm2 project folder; we look for
        # project.json inside it to confirm the folder is a usable project
        # (catches half-extracted releases too).
        repo_root = self._repo_root()
        # The current IDE edition curates which samples appear (Beginner hides
        # the advanced raycast_* ones; Advanced/Development show all). Mirrors
        # how editions already gate tutorials — see config/editions.py.
        try:
            from config.editions import filter_samples_for_edition
            visible_samples = filter_samples_for_edition(SAMPLE_PROJECTS)
        except Exception:
            visible_samples = SAMPLE_PROJECTS
        sample_items = []
        for relative_path, label in visible_samples:
            sample = repo_root / relative_path
            if not (sample.is_dir() and (sample / 'project.json').exists()):
                continue  # missing or incomplete in this checkout — skip silently
            sample_items.append((
                # The label is a data-defined string (from SAMPLE_PROJECTS), so
                # it's translated here at the call site rather than via lupdate
                # extraction. Source strings live under the WelcomeTab context
                # in the .ts files (see scripts/add_sample_name_translations.py).
                self.tr("🎮  {0}").format(self.tr(label)),
                lambda _checked=False, p=sample: self._on_open_sample(p),
            ))

        if sample_items:
            lay.addWidget(self._dropdown_button(
                self.tr("Choose a sample"), sample_items))
            # Samples live in one dropdown (no per-card surface), so per-sample
            # documentation gets its own entry point: a viewer listing every
            # bundled sample's README guide.
            docs_btn = QPushButton(self.tr("📖  Sample guides"))
            docs_btn.setCursor(Qt.PointingHandCursor)
            docs_btn.setStyleSheet(
                "QPushButton { text-align: left; padding: 8px 12px; }")
            docs_btn.clicked.connect(self._on_show_sample_docs)
            lay.addWidget(docs_btn)
        else:
            placeholder = QLabel(self.tr("(No bundled samples found in this build.)"))
            placeholder.setObjectName("welcomeMutedLabel")
            lay.addWidget(placeholder)

        lay.addStretch(1)
        return frame

    def _build_right_column(self) -> QFrame:
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setMinimumWidth(280)
        lay = QVBoxLayout(frame)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(8)

        lay.addWidget(self._section_heading(self.tr("Continue where you left off")))

        # QListWidget gives us the "clear list format" look the user asked
        # for: native single-line rows, built-in hover + selection highlight,
        # scrollbar when the list grows, all theme-aware out of the box.
        # StyledPanel keeps a visible border around the list so the items
        # read as one unified list rather than free-floating labels.
        self._recent_list = QListWidget()
        self._recent_list.setFrameShape(QFrame.StyledPanel)
        self._recent_list.setUniformItemSizes(True)
        self._recent_list.setMouseTracking(True)
        self._recent_list.setCursor(Qt.PointingHandCursor)
        self._recent_list.itemActivated.connect(self._on_recent_item_clicked)
        self._recent_list.itemClicked.connect(self._on_recent_item_clicked)
        lay.addWidget(self._recent_list, 1)
        self._populate_recent_list()

        # Bottom action row: "Close current project" on the left (only
        # while a project is actually open), "Clear recent projects" on
        # the right (only while there's history to clear). Kept in one row
        # so the panel doesn't grow a line every time either becomes
        # visible/hidden.
        bottom_row = QHBoxLayout()
        self._close_project_btn = QPushButton(self.tr("Close current project"))
        self._close_project_btn.setFlat(True)
        self._close_project_btn.setCursor(Qt.PointingHandCursor)
        self._close_project_btn.clicked.connect(self._on_close_project)
        bottom_row.addWidget(self._close_project_btn, 0, Qt.AlignLeft)
        bottom_row.addStretch(1)

        self._clear_recent_btn = QPushButton(self.tr("Clear recent projects"))
        self._clear_recent_btn.setFlat(True)
        self._clear_recent_btn.clicked.connect(self._on_clear_recent)
        bottom_row.addWidget(self._clear_recent_btn, 0, Qt.AlignRight)
        lay.addLayout(bottom_row)

        self._refresh_bottom_row_visibility()
        return frame

    def _build_footer(self) -> QWidget:
        host = QWidget()
        row = QHBoxLayout(host)
        row.setContentsMargins(0, 0, 0, 0)
        row.addStretch(1)
        for label, slot in (
            (self.tr("Documentation"), self._on_show_docs),
            (self.tr("Tutorials"),     self._on_show_tutorials),
            (self.tr("About"),         self._on_show_about),
        ):
            btn = QPushButton(label)
            btn.setFlat(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(slot)
            row.addWidget(btn)
        row.addStretch(1)
        return host

    # ------------------------------------------------------------------
    # Recent-projects list (rebuilt on demand)
    # ------------------------------------------------------------------

    def _current_project_path(self):
        """The path of the project currently open in the IDE, or None.

        Kept as a single accessor so every place that cares about "is a
        project open right now" (the recent-projects list, the Close
        Project button) reads the same live attribute instead of each
        guarding ``hasattr`` separately.
        """
        if self.main_window is None:
            return None
        return getattr(self.main_window, 'current_project_path', None)

    def _populate_recent_list(self):
        """Fill self._recent_list (QListWidget) with the recent projects.

        Each entry is a QListWidgetItem hosting a small two-label widget
        (project name on the left, mtime — or "(current)" — on the right).
        Stored as a custom widget instead of plain item text so that extra
        label can be right-aligned and visually de-emphasised without
        parsing the row text later.

        The project currently open in the IDE always appears here, even if
        "Clear recent projects" just emptied the persisted history —
        otherwise clearing the list makes it look like nothing is open at
        all, when a project may still be sitting open in the editor tabs
        right behind the Welcome tab.
        """
        if not hasattr(self, '_recent_list') or self._recent_list is None:
            return
        self._recent_list.clear()

        recent = Config.get("recent_projects", []) or []
        current_path = self._current_project_path()
        current_path_str = str(current_path) if current_path else None

        display_paths = list(recent)
        if current_path_str and current_path_str not in display_paths:
            display_paths.insert(0, current_path_str)

        if not display_paths:
            placeholder = QListWidgetItem(self.tr("(No recent projects yet.)"))
            placeholder.setFlags(Qt.NoItemFlags)
            self._recent_list.addItem(placeholder)
            return

        for project_path in display_paths[:8]:
            item = QListWidgetItem(self._recent_list)
            item.setData(Qt.UserRole, project_path)
            item.setToolTip(project_path)
            row_widget = self._recent_row_widget(
                project_path, is_current=(project_path == current_path_str))
            # Lock the item's height to the row's preferred height so
            # uniformItemSizes can keep painting fast.
            item.setSizeHint(row_widget.sizeHint())
            self._recent_list.setItemWidget(item, row_widget)

    def _recent_row_widget(self, project_path: str, is_current: bool = False) -> QWidget:
        """Build the per-row widget for the recent-projects list.

        Two labels in a tight horizontal layout. No button styling — the
        QListWidget itself owns hover / selection highlighting via the
        active theme palette. The currently-open project is bolded and
        tagged "(current)" instead of showing its last-modified time, so
        it reads as clearly different from an ordinary history entry.
        """
        path = Path(project_path)
        row = QWidget()
        row_lay = QHBoxLayout(row)
        row_lay.setContentsMargins(8, 3, 8, 3)
        row_lay.setSpacing(8)

        name_label = QLabel(path.name)
        name_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        if is_current:
            f = name_label.font()
            f.setBold(True)
            name_label.setFont(f)
        row_lay.addWidget(name_label, 1)

        if is_current:
            tag_label = QLabel(self.tr("(current)"))
            tag_label.setObjectName("welcomeMutedLabel")
            tag_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
            row_lay.addWidget(tag_label, 0, Qt.AlignRight | Qt.AlignVCenter)
        else:
            mtime = _format_mtime(path)
            if mtime and mtime != "—":
                # Don't render anything when we can't read the mtime — an
                # em-dash placeholder reads as broken data in a clean list.
                time_label = QLabel(mtime)
                time_label.setObjectName("welcomeMutedLabel")
                time_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
                f = time_label.font()
                f.setPointSizeF(max(f.pointSizeF() - 1, 8.0))
                time_label.setFont(f)
                row_lay.addWidget(time_label, 0, Qt.AlignRight | Qt.AlignVCenter)
        return row

    def _on_recent_item_clicked(self, item: QListWidgetItem):
        path = item.data(Qt.UserRole) if item else None
        if path:
            self._on_open_recent(path)

    def _refresh_bottom_row_visibility(self):
        if hasattr(self, '_clear_recent_btn'):
            self._clear_recent_btn.setVisible(bool(Config.get("recent_projects", [])))
        if hasattr(self, '_close_project_btn'):
            self._close_project_btn.setVisible(self._current_project_path() is not None)

    def refresh_recent_projects(self):
        """Public hook for the IDE to call after recent-projects changes
        (open / close / clear). Rebuilds the right-column list and the
        bottom-row buttons' visibility.
        """
        self._populate_recent_list()
        self._refresh_bottom_row_visibility()

    # ------------------------------------------------------------------
    # Small UI helpers
    # ------------------------------------------------------------------

    def _section_heading(self, text: str) -> QLabel:
        label = QLabel(text)
        f = label.font()
        f.setBold(True)
        f.setPointSize(f.pointSize() + 1)
        label.setFont(f)
        return label

    def _action_button(self, label: str, shortcut, slot) -> QPushButton:
        if shortcut:
            label = f"{label}\t{shortcut}"
        btn = QPushButton(label)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            "QPushButton { text-align: left; padding: 8px 12px; }"
        )
        btn.clicked.connect(lambda _checked=False: slot())
        return btn

    def _dropdown_button(self, label: str, items) -> QPushButton:
        """Create a button that, when clicked, pops up a menu of choices.

        ``items`` is a list of ``(item_label, callable)`` pairs. The
        callable can accept either no args or a single ``checked`` arg
        (Qt signal signature). We use QPushButton.setMenu so the down-arrow
        indicator is rendered automatically by Qt.
        """
        btn = QPushButton(label)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            "QPushButton { text-align: left; padding: 8px 12px; }"
        )
        menu = QMenu(btn)
        for item_label, slot in items:
            action = menu.addAction(item_label)
            action.triggered.connect(slot)
            # These entry-point actions (Open/Import/sample) must stay usable
            # precisely when no project is loaded — which is exactly when the
            # Welcome tab is shown. The IDE's update_ui_state() sweeps every
            # descendant QAction (findChildren) and greys anything whose text
            # contains "Import"/"Create" while has_project is False; that
            # recursion reaches into this menu. Mark them exempt so the sweep
            # skips them. (See IDEWindow.update_ui_state.)
            action.setProperty("pygm_always_enabled", True)
        btn.setMenu(menu)
        return btn

    def _repo_root(self) -> Path:
        """Locate the repo root, which hosts the bundled examples/ folder.

        widgets/welcome_tab.py is one level under the repo root, so the
        parent of this file's parent is the repo root. Cached on self
        only inside this method (computed each call is cheap).
        """
        return Path(__file__).resolve().parent.parent

    def _version_string(self) -> str:
        """Best-effort version label. Falls back to a placeholder so the
        UI never shows an empty version line.
        """
        try:
            from utils import __version__ as v
            return f"v{v}"
        except Exception:
            return ""

    # ------------------------------------------------------------------
    # Slots — delegate to the IDE main window where possible
    # ------------------------------------------------------------------

    def _on_new_project(self):
        if self.main_window and hasattr(self.main_window, 'new_project'):
            self.main_window.new_project()

    def _on_open_project(self):
        if self.main_window and hasattr(self.main_window, 'open_project'):
            self.main_window.open_project()

    def _on_open_zip(self):
        if self.main_window and hasattr(self.main_window, 'open_project_zip'):
            self.main_window.open_project_zip()

    def _on_import_gmk(self):
        if self.main_window and hasattr(self.main_window, 'import_gmk_file'):
            self.main_window.import_gmk_file()

    def _on_import_roberta(self):
        if self.main_window and hasattr(self.main_window, 'import_roberta_xml'):
            self.main_window.import_roberta_xml()

    def _on_open_recent(self, project_path: str):
        if self.main_window and hasattr(self.main_window, 'open_recent_project'):
            self.main_window.open_recent_project(project_path)

    def _on_clear_recent(self):
        if self.main_window and hasattr(self.main_window, 'clear_recent_projects'):
            self.main_window.clear_recent_projects()
            # IDE-level method may not call us back; refresh defensively.
            self.refresh_recent_projects()

    def _on_close_project(self):
        # close_project() itself refreshes us (same as every other IDE-side
        # project-state change), but call defensively in case it doesn't --
        # matches _on_clear_recent's own pattern above.
        if self.main_window and hasattr(self.main_window, 'close_project'):
            self.main_window.close_project()
            self.refresh_recent_projects()

    def _on_show_docs(self):
        if self.main_window and hasattr(self.main_window, 'show_documentation'):
            self.main_window.show_documentation()

    def _on_show_tutorials(self):
        if self.main_window and hasattr(self.main_window, 'show_tutorials'):
            self.main_window.show_tutorials()

    def _on_show_sample_docs(self):
        # Same edition curation as the Welcome-tab sample list, so the guide
        # chooser and the sample grid stay in step.
        try:
            from config.editions import filter_samples_for_edition
            samples = filter_samples_for_edition(SAMPLE_PROJECTS)
        except Exception:
            samples = SAMPLE_PROJECTS
        dlg = SampleDocsDialog(samples, self._repo_root(), self)
        dlg.exec()

    def _on_show_about(self):
        if self.main_window and hasattr(self.main_window, 'about'):
            self.main_window.about()

    def _on_open_sample(self, sample_path: Path):
        """Open a bundled sample by delegating to ``IDE.load_project``.

        The copy-on-open behaviour (examples/<name>/ → <Documents>/
        PyGameMaker Projects/<name>/) lives in
        ``PyGameMakerIDE.load_project``, not here. Welcome tab clicks,
        Recent Projects clicks, and File → Open Project all go through
        the same auto-promotion path that way — the bundled samples are
        structurally read-only regardless of how the user reaches them.
        """
        if self.main_window is None:
            return
        if not hasattr(self.main_window, 'load_project'):
            return
        self.main_window.load_project(sample_path)


class SampleDocsDialog(QDialog):
    """Modal viewer for the bundled samples' README.md guides.

    The Welcome tab collapses samples into a single "Choose a sample" dropdown,
    so there is no per-card surface to hang a docs button on. This dialog is the
    per-sample documentation entry point instead: the sample list on the left,
    the selected sample's rendered README on the right.

    README files ship inside the frozen build (PyGameMaker.spec bundles the whole
    examples/ tree), and paths resolve via the same repo_root the dropdown uses,
    so this works identically from source and from a compiled executable.
    """

    def __init__(self, samples, repo_root: Path, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Sample guides"))
        self.resize(760, 520)
        self._repo_root = repo_root

        layout = QVBoxLayout(self)
        splitter = QSplitter(Qt.Horizontal, self)

        self._list = QListWidget()
        self._list.setMaximumWidth(220)
        self._list.setCursor(Qt.PointingHandCursor)
        # Parallel to the list rows: (relative_path, label) for each sample that
        # actually exists in this build (same existence check the dropdown uses).
        self._samples = []
        for relative_path, label in samples:
            sample = repo_root / relative_path
            if not (sample.is_dir() and (sample / 'project.json').exists()):
                continue
            self._samples.append((relative_path, label))
            QListWidgetItem(label, self._list)
        splitter.addWidget(self._list)

        self._viewer = QTextBrowser()
        self._viewer.setOpenExternalLinks(True)
        splitter.addWidget(self._viewer)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter, 1)

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)

        self._list.currentRowChanged.connect(self._show_row)
        if self._samples:
            self._list.setCurrentRow(0)
        else:
            self._viewer.setMarkdown(
                self.tr("_No bundled samples were found in this build._"))

    # -- API (also used by the offscreen widget test) ----------------------

    def sample_labels(self):
        """Labels of the samples the dialog is showing, in list order."""
        return [label for _rel, label in self._samples]

    def select_sample(self, relative_path: str) -> bool:
        """Select the row for ``relative_path`` (e.g. 'examples/views_1'). Returns
        True if it was found and selected."""
        for i, (rel, _label) in enumerate(self._samples):
            if rel == relative_path:
                self._list.setCurrentRow(i)
                return True
        return False

    def rendered_text(self) -> str:
        """The plain (rendered) text currently shown — README markdown with the
        formatting applied, so headings/links read as visible words."""
        return self._viewer.toPlainText()

    # -- internal ----------------------------------------------------------

    @staticmethod
    def _guide_language() -> str:
        """The IDE's current language code ('en' when unset/unknown)."""
        try:
            # the module-level singleton — get_current_language is an INSTANCE
            # method, so calling it on the class would silently fall back to 'en'
            from core.language_manager import get_language_manager
            lang = get_language_manager().get_current_language()
        except Exception:
            lang = None
        return (lang or "en").split("_")[0].lower()

    def guide_path(self, relative_path: str) -> Path:
        """The guide to show for `relative_path` in the current IDE language.

        Guides are translated per language as ``README.<lang>.md`` next to the
        English ``README.md``. The sample MESSAGES themselves stay in English
        (students retype them in their own language via the normal action) —
        it's the guide that carries the per-language explanation, so the guide
        must follow the IDE language. Falls back to English whenever a
        translation hasn't been written yet, so a partial rollout is safe.
        """
        base = self._repo_root / relative_path
        lang = self._guide_language()
        if lang and lang != "en":
            localised = base / f"README.{lang}.md"
            if localised.is_file():
                return localised
        return base / "README.md"

    def _show_row(self, row: int):
        if row < 0 or row >= len(self._samples):
            return
        relative_path, label = self._samples[row]
        readme = self.guide_path(relative_path)
        try:
            text = readme.read_text(encoding="utf-8")
        except OSError:
            text = ""
        if text.strip():
            # Qt6 QTextBrowser renders Markdown natively; fall back defensively.
            try:
                self._viewer.setMarkdown(text)
            except (AttributeError, TypeError):
                self._viewer.setPlainText(text)
        else:
            self._viewer.setMarkdown(
                self.tr("_No documentation is bundled for **{0}**._").format(label))
