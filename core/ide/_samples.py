#!/usr/bin/env python3
"""Bundled-samples handling for :class:`PyGameMakerIDE`.

Extracted verbatim from ``core/ide_window.py`` (``docs/POST_1_0_REFACTOR.md``
File 2, first cluster). A mixin -- ``self`` / ``self.tr()`` / siblings
(``update_status`` …) resolve on the concrete window. No test patches
``core.ide_window.{QMessageBox,Config,logger}`` while exercising any of
these four methods, so nothing here needs a repointed patch target.
"""

from pathlib import Path

from PySide6.QtWidgets import QMessageBox

from utils.config import Config
from core.logger import get_logger

logger = get_logger(__name__)


class SamplesMixin:

    def _samples_dir(self) -> Path:
        """Return the repo-bundled examples/ directory (resolved)."""
        return (Path(__file__).resolve().parents[2] / 'examples').resolve()

    def _is_samples_path(self, path: Path) -> bool:
        """True if ``path`` is the bundled examples/ folder or a child of it."""
        try:
            return path.resolve().is_relative_to(self._samples_dir())
        except (ValueError, OSError):
            return False

    def _open_example_scratch(self, example_path: Path):
        """Copy a bundled example to a fresh scratch folder and return it.

        Opening an example never creates a student project: the copy lives under
        ``~/.pygamemaker/examples_scratch`` (rebuilt on every open) and only an explicit
        Save As turns it into one (docs/CLASSROOM_PROJECTS_PLAN.md, A3/A4).
        Returns None on failure (the student sees a warning).
        """
        from utils import examples

        try:
            dest = examples.open_example_copy(example_path)
        except Exception as exc:
            logger.error(f"Example copy failed: {exc}", exc_info=True)
            QMessageBox.warning(
                self,
                self.tr("Could not open sample"),
                self.tr("Failed to copy the bundled sample to:\n{0}\n\nError:\n{1}").format(
                    str(examples.scratch_root() / Path(example_path).name), str(exc)
                ),
            )
            return None
        logger.info(f"Opened example {example_path} as scratch copy {dest}")
        return dest

    def open_example_dialog(self):
        """File > Open Example...: pick a bundled example and open it (as a scratch copy)."""
        from config.editions import featured_example_folders, filter_samples_for_edition
        from utils import examples
        from widgets.examples_dialog import ExamplesDialog

        samples = filter_samples_for_edition(examples.sample_projects())
        dialog = ExamplesDialog(samples, examples.app_root(), featured_example_folders(), self)
        if dialog.exec() and dialog.chosen_path:
            self.load_project(dialog.chosen_path)

    def _example_name(self):
        """The example's name while an unsaved example is open, else None."""
        from utils import examples

        path = getattr(self, 'current_project_path', None)
        return examples.marker_example(path) if path else None

    def _is_example_project(self) -> bool:
        return self._example_name() is not None

    def _strip_samples_from_recent_projects(self) -> None:
        """Start-up clean-up of the Recent Projects list (classroom plan A3/A5).

        * Scratch copies of examples left by a crashed session are deleted.
        * Recent keeps only the student's own projects: no bundled example (the pre-rc.12
          in-place opens included), no scratch copy, no folder that no longer exists, and no
          project that is still completely empty.
        """
        from utils import examples, recent_projects

        try:
            examples.wipe_scratch()
        except Exception as exc:
            logger.debug(f"Could not wipe the examples scratch folder: {exc}")

        recent = Config.get("recent_projects", [])
        if not recent:
            return
        cleaned = recent_projects.prune(recent)
        if cleaned != list(recent):
            logger.info(f"Recent projects: removed {[p for p in recent if p not in cleaned]}")
            Config.set("recent_projects", cleaned)
