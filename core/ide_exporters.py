#!/usr/bin/env python3
"""
IDE Export Functions Module
Extracted from ide_window.py for better code organization
This module can be progressively integrated into the main IDE window
"""

from pathlib import Path
from PySide6.QtWidgets import QMessageBox, QFileDialog
from utils.config import Config


class IDEExporters:
    """
    Handles all export operations for the IDE.
    This class contains methods extracted from PyGameMakerIDE for better organization.

    Usage (when integrated):
        self.exporters = IDEExporters(self)
        self.exporters.export_html5()
    """

    def __init__(self, ide_window):
        """
        Initialize the exporters module

        Args:
            ide_window: Reference to the main PyGameMakerIDE window
        """
        self.ide = ide_window

    def _ask_offline_pyodide(self) -> bool:
        """Ask whether to bundle the Python runtime for offline play —
        only when the project actually uses execute_code (a pure-action
        game already exports as a fully self-contained, offline-capable
        file with no prompt needed). See export/HTML5/pyodide_bundle.py.
        """
        from export.HTML5.html5_exporter import project_needs_python

        project_data = getattr(self.ide, 'current_project_data', None) or {}
        if not project_needs_python(project_data):
            return False

        reply = QMessageBox.question(
            self.ide,
            self.ide.tr("Offline Python Runtime?"),
            self.ide.tr(
                "This game uses Python code (execute_code), which normally "
                "loads its runtime from the internet the first time the "
                "exported game is opened.\n\n"
                "Bundle it into the .html file instead, so the game works "
                "with no internet at all (e.g. locked-down school "
                "networks)?\n\n"
                "Adds about 15-20 MB to the exported file. Needs internet "
                "once now, to download and cache it (cached afterwards for "
                "future exports)."
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        return reply == QMessageBox.Yes

    def export_html5(self):
        """Export project as HTML5.

        Any exception escaping the export is shown in a dialog. A Qt slot that
        raises only prints to the console, so in the packaged IDE (no console)
        a failure used to look like nothing happened at all -- which is how
        the missing bundled templates went unnoticed (classroom report,
        2026-10-07).
        """
        try:
            self._export_html5()
        except Exception as e:  # noqa: BLE001 - surfaced to the user below
            from core.logger import get_logger
            get_logger(__name__).exception("HTML5 export crashed")
            QMessageBox.critical(
                self.ide,
                self.ide.tr("Export Failed"),
                self.ide.tr("Failed to export game as HTML5:\n{0}").format(e))
            self.ide.update_status(self.ide.tr("Export failed"))

    def _export_html5(self):
        # Check if project is open
        if not self.ide.current_project_path:
            QMessageBox.warning(
                self.ide,
                self.ide.tr("No Project"),
                self.ide.tr("Please open or create a project first before exporting.")
            )
            return

        from export.HTML5.html5_exporter import HTML5Exporter

        offline_pyodide = self._ask_offline_pyodide()

        output_file = self._ask_html_file()
        if output_file:
            output_dir = str(output_file.parent)
            exporter = HTML5Exporter()

            # Show progress
            self.ide.update_status(self.ide.tr("Exporting to HTML5..."))

            # Language to bake authored <param>_translations into: the
            # author's language is their students' language, so a French
            # teacher's export should carry the French strings without being
            # asked. See export/message_localizer.py.
            from core.language_manager import current_language_code
            export_settings = {'offline_pyodide': offline_pyodide,
                               'language': current_language_code(),
                               'html_filename': output_file.name}
            progress_callback = None
            if offline_pyodide:
                progress_callback = lambda frac, msg: self.ide.update_status(msg)

            export_ok = exporter.export(
                self.ide.current_project_path, Path(output_dir),
                export_settings=export_settings,
                progress_callback=progress_callback)

            if not export_ok and exporter.last_error_message:
                # export() catches every failure internally and returns
                # False — last_error_message carries a specific, actionable
                # message (e.g. the offline-bundle download failure) that
                # would otherwise only reach the console log.
                QMessageBox.warning(
                    self.ide,
                    self.ide.tr("Export Failed"),
                    exporter.last_error_message)
                self.ide.update_status(self.ide.tr("Export failed"))
                return

            if export_ok:
                # An extension that is switched off leaves its actions out of the
                # page, so e.g. a first-person game cannot turn: say so now, not
                # after students have been puzzled by the exported game.
                if getattr(exporter, 'disabled_extensions_used', None):
                    self.ide._show_disabled_extensions_warning(exporter.disabled_extensions_used)

                # The file the exporter really wrote (#5: never recompute it).
                output_file = getattr(exporter, 'last_output_file', None) or output_file

                reply = QMessageBox.question(
                    self.ide,
                    self.ide.tr("Export Successful"),
                    self.ide.tr("Game exported as HTML5!\n\n{0}\n\nOpen in browser now?").format(output_file.name),
                    QMessageBox.Yes | QMessageBox.No
                )

                if reply == QMessageBox.Yes:
                    import webbrowser
                    webbrowser.open(str(output_file))

                self.ide.update_status(self.ide.tr("HTML5 export complete"))
            else:
                QMessageBox.warning(
                    self.ide,
                    self.ide.tr("Export Failed"),
                    self.ide.tr("Failed to export game as HTML5. Check console for details.")
                )
                self.ide.update_status(self.ide.tr("Export failed"))

    def _ask_html_file(self):
        """A standard "Save As" window for the exported page: students see the
        other .html files and name the file, instead of picking a folder.
        Starts on the Desktop with the project's name. Returns a Path ending
        in .html (added when the student typed none), or None when cancelled.
        Qt asks before overwriting an existing file."""
        from utils import desktop_dir
        from export.HTML5.html5_exporter import _sanitize_filename
        name = (self.ide.current_project_data or {}).get('name', 'game')
        default = desktop_dir() / f"{_sanitize_filename(str(name)) or 'game'}.html"
        path, _ = QFileDialog.getSaveFileName(
            self.ide,
            self.ide.tr("Save Game as a Web Page"),
            str(default),
            self.ide.tr("Web pages (*.html *.htm)"))
        if not path:
            return None
        path = Path(path)
        if path.suffix.lower() not in ('.html', '.htm'):
            path = path.with_name(path.name + '.html')
        return path

    @staticmethod
    def _open_directory(path):
        """Open a folder in the OS file manager (best effort)."""
        import platform
        import subprocess
        try:
            if platform.system() == 'Windows':
                import os
                os.startfile(str(path))  # nosec B606 - user-chosen export dir
            elif platform.system() == 'Darwin':
                subprocess.run(['open', str(path)])
            else:
                subprocess.run(['xdg-open', str(path)])
        except Exception:
            pass  # opening the folder is a convenience, never an error

    def export_kivy_project(self):
        """Export the project as a raw Kivy/buildozer source project.

        This emits the runnable Kivy game + buildozer.spec WITHOUT building
        an APK (that is export_android_apk's job) — useful for building on
        another machine or inspecting the generated code. Ported from the
        retired ExportProjectDialog._export_kivy.
        """
        if not self.ide.current_project_path:
            QMessageBox.warning(
                self.ide,
                self.ide.tr("No Project"),
                self.ide.tr("Please open or create a project first before exporting.")
            )
            return

        output_dir = QFileDialog.getExistingDirectory(
            self.ide,
            self.ide.tr("Select Export Directory"),
            str(Path.home())
        )
        if not output_dir:
            return

        from export.Kivy.project_adapter import export_with_adapter
        self.ide.update_status(self.ide.tr("Exporting Kivy project..."))
        if export_with_adapter(self.ide.project_manager, output_dir):
            from export.Kivy import project_adapter
            if project_adapter.last_disabled_extensions_used:
                self.ide._show_disabled_extensions_warning(list(project_adapter.last_disabled_extensions_used))
            note = self.ide._unsupported_actions_note()
            reply = QMessageBox.question(
                self.ide,
                self.ide.tr("Export Successful"),
                self.ide.tr("Kivy project exported to:\n{0}").format(output_dir)
                + note + "\n\n"
                + self.ide.tr("Would you like to open the export directory?"),
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self._open_directory(output_dir)
            self.ide.update_status(self.ide.tr("Kivy export complete"))
        else:
            QMessageBox.warning(
                self.ide,
                self.ide.tr("Export Failed"),
                self.ide.tr("Failed to export project. Check console for errors.")
            )
            self.ide.update_status(self.ide.tr("Export failed"))

    def export_project_zip(self):
        """Export current project as a .zip file"""
        # Get default filename
        project_name = self.ide.current_project_data.get('name', 'project')
        default_filename = f"{project_name}.zip"

        # Ask user where to save
        file_path, _ = QFileDialog.getSaveFileName(
            self.ide,
            self.ide.tr("Export Project as Zip"),
            str(Path.home() / default_filename),
            self.ide.tr("Zip Files (*.zip)")
        )

        if file_path:
            zip_path = Path(file_path)

            # Show progress
            self.ide.update_status(self.ide.tr("Exporting project..."))

            # Export
            if self.ide.project_manager.export_project_as_zip(zip_path):
                QMessageBox.information(
                    self.ide,
                    self.ide.tr("Export Successful"),
                    self.ide.tr("Project exported to:\n{0}").format(zip_path)
                )
                self.ide.update_status(self.ide.tr("Project exported"))
            else:
                QMessageBox.warning(
                    self.ide,
                    self.ide.tr("Export Failed"),
                    self.ide.tr("Failed to export project as zip")
                )
                self.ide.update_status(self.ide.tr("Export failed"))

    def open_project_zip(self):
        """Open a project from a .zip file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self.ide,
            self.ide.tr("Open Zip Project"),
            Config.get("last_project_directory", str(Path.home())),
            self.ide.tr("Zip Files (*.zip)")
        )

        if file_path:
            zip_path = Path(file_path)

            # Check if it's a valid project zip
            from utils.project_compression import ProjectCompressor
            if not ProjectCompressor.is_project_zip(zip_path):
                QMessageBox.warning(
                    self.ide,
                    self.ide.tr("Invalid Zip"),
                    self.ide.tr("This zip file does not contain a valid PyGameMaker project")
                )
                return

            # Show progress
            self.ide.update_status(self.ide.tr("Loading project from zip..."))

            # Load
            if self.ide.project_manager.load_project_from_zip(zip_path):
                Config.set("last_project_directory", str(zip_path.parent))
                self.ide.update_status(self.ide.tr("Project loaded from zip"))
            else:
                QMessageBox.warning(
                    self.ide,
                    self.ide.tr("Error"),
                    self.ide.tr("Failed to load project from zip")
                )
                self.ide.update_status(self.ide.tr("Failed to load"))
