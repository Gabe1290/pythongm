#!/usr/bin/env python3
"""
Blockly Visual Programming Widget for PyGameMaker
Provides a Scratch-like block programming interface using Google Blockly
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, Optional

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QMainWindow
from PySide6.QtCore import Signal, Slot, QUrl, QObject, Qt, QTimer
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtGui import QCloseEvent

from core.logger import get_logger
from editors.object_editor.blockly_roundtrip import diff_events, summarize_issues
from editors.object_editor.flat_conditionals import fold_events
logger = get_logger(__name__)

try:
    from PySide6.QtWebEngineCore import QWebEnginePage

    class _DebugPage(QWebEnginePage):
        """QWebEnginePage subclass that forwards JS console messages to stdout"""
        def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID):
            try:
                is_error = (level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel)
            except Exception:
                is_error = False
            if '[Blockly]' in message or is_error:
                print(f"[JS] {message}")
            super().javaScriptConsoleMessage(level, message, lineNumber, sourceID)
except Exception:
    _DebugPage = None


class BlocklyBridge(QObject):
    """Bridge between Python and JavaScript for Blockly communication"""

    # Signal emitted when blocks change
    blocks_changed = Signal(str)  # JSON string of generated events/actions

    def __init__(self, parent=None):
        super().__init__(parent)

    @Slot(str)
    def onBlocksChanged(self, code_json: str):
        """Called from JavaScript when blocks change"""
        self.blocks_changed.emit(code_json)

    @Slot(str, result=str)
    def pickColor(self, current_hex: str) -> str:
        """Open the same colour dialog the sprite editor uses for a colour block.

        Returns the chosen colour as "#RRGGBB", or "" when the dialog is cancelled.
        """
        from PySide6.QtCore import QCoreApplication
        from PySide6.QtGui import QColor
        from PySide6.QtWidgets import QColorDialog
        parent = self.parent()
        color = QColorDialog.getColor(
            QColor(current_hex) if QColor.isValidColorName(current_hex) else QColor("#000000"),
            parent if isinstance(parent, QWidget) else None,
            QCoreApplication.translate("ColorPalette", "Choose Color"))
        return color.name().upper() if color.isValid() else ""


class DetachedBlocklyWindow(QMainWindow):
    """Detached window for Blockly visual programming editor"""

    # Signal emitted when the window is closed (to re-attach the widget)
    window_closed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Visual Block Programming (Detached)"))
        self.setMinimumSize(400, 300)
        self.resize(1000, 700)

        # Central widget container
        self.container = QWidget()
        self.container_layout = QVBoxLayout(self.container)
        self.container_layout.setContentsMargins(0, 0, 0, 0)
        self.setCentralWidget(self.container)

    def set_widget(self, widget: QWidget):
        """Set the widget to display in this window"""
        self.container_layout.addWidget(widget)

    def take_widget(self) -> Optional[QWidget]:
        """Remove and return the widget from this window"""
        if self.container_layout.count() > 0:
            item = self.container_layout.takeAt(0)
            if item and item.widget():
                return item.widget()
        return None

    def closeEvent(self, event: QCloseEvent):
        """Handle window close - emit signal to re-attach widget"""
        self.window_closed.emit()
        event.accept()


# IDE language code -> Blockly message file (Blockly's own naming), vendored
# from blockly@12.3.1 (the version in lib/blockly_compressed.js).
def blockly_url_query(language_code: str) -> str:
    """Query string for blockly_workspace.html: the language, plus
    ``junior=1`` when the current edition simplifies the Blockly chrome
    (docs/KID_UI_SIMPLIFICATION_PLAN.md Phase 4)."""
    query = f"lang={language_code}"
    try:
        from config.editions import get_current_edition
        if get_current_edition().get("simplify_blockly_chrome"):
            query += "&junior=1"
    except Exception:
        pass
    return query


_BLOCKLY_MESSAGE_FILES = {
    "en": "msg_en.js",
    "de": "msg/de.js", "es": "msg/es.js", "fr": "msg/fr.js", "it": "msg/it.js",
    "ja": "msg/ja.js", "pl": "msg/pl.js", "pt": "msg/pt.js", "ru": "msg/ru.js",
    "sl": "msg/sl.js", "uk": "msg/uk.js", "zh": "msg/zh-hans.js",
}


def blockly_message_file(language_code):
    """Path of the Blockly message file for an IDE language, or None."""
    name = _BLOCKLY_MESSAGE_FILES.get((language_code or "en").split("_")[0])
    if not name:
        return None
    # Same frozen-build check as _load_blockly_html below: Path(__file__) is
    # not a reliable filesystem path for a pure-Python module bundled into a
    # PyInstaller onefile's PYZ archive, so it can't be used to find sibling
    # data files in a packaged build -- this one was missed when the function
    # was added (2026-10-10), unlike _load_blockly_html which already gets
    # this right. Low-impact in practice (a wrong path just means the
    # message-file injection in _set_blockly_language silently no-ops, so
    # Blockly's built-in blocks fall back to English instead of crashing),
    # but worth being correct regardless.
    if getattr(sys, 'frozen', False):
        blockly_dir = Path(sys._MEIPASS) / "editors" / "object_editor" / "blockly"
    else:
        blockly_dir = Path(__file__).resolve().parent / "blockly"
    path = blockly_dir / "lib" / name
    return path if path.exists() else None


def qtwebengine_missing_libraries():
    """Shared libraries libQt6WebEngineCore.so needs that the dynamic
    linker can't resolve on this system, or None if the check itself isn't
    possible/applicable (not Linux, ldd unavailable, or the library can't be
    located -- fail silent in all of those, this is a diagnostic add-on, not
    a gate).

    Exists because QtWebEngineProcess failing to start from a missing
    system library is a real, confirmed-possible failure mode for this
    packaged app (see the long-standing comment in object_editor_main.py:
    "uses QtWebEngine which can crash in some PyInstaller builds") that a
    Python try/except cannot catch -- a subprocess that aborts because its
    own dynamic linker failed takes the whole host process down with it in
    some Qt/Chromium version combinations, not just the renderer. Checking
    with `ldd` first (a safe, read-only operation -- nothing here executes
    the WebEngine binaries themselves) lets the caller show a clear,
    actionable fallback message instead of the whole app silently dying.
    """
    import shutil
    import subprocess

    if sys.platform.startswith('win') or sys.platform == 'darwin' or not shutil.which('ldd'):
        return None

    if getattr(sys, 'frozen', False):
        base = Path(sys._MEIPASS)
    else:
        try:
            import PySide6
            base = Path(PySide6.__file__).resolve().parent
        except ImportError:
            return None
        base = base.parent  # PySide6/__init__.py -> site-packages

    candidates = sorted((base / "PySide6" / "Qt" / "lib").glob("libQt6WebEngineCore.so*"))
    if not candidates:
        candidates = sorted(base.glob("**/libQt6WebEngineCore.so*"))
    if not candidates:
        return None

    try:
        result = subprocess.run(
            ["ldd", str(candidates[0])],
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None

    missing = sorted({
        line.split()[0] for line in result.stdout.splitlines()
        if "not found" in line
    })
    return missing or None


class BlocklyWidget(QWidget):
    """Widget containing the Blockly visual programming interface"""

    # Signals
    blocks_modified = Signal()  # Emitted when blocks are modified
    events_generated = Signal(dict)  # Emitted with generated events data
    detach_requested = Signal()  # Emitted when user wants to detach the editor
    config_changed = Signal(object)  # Emitted when Blockly config changes (passes BlocklyConfig)

    # Load-echo state (see __init__); class defaults too, for instances a
    # test builds without running __init__.
    _loaded_events = None
    _baseline = None
    _baseline_pending = False
    _early_change = None

    def __init__(self, parent=None):
        super().__init__(parent)

        self.events_data = {}
        self._loading = False
        self._page_ready = False
        self._pending_events_data = None
        self._pending_workspace_xml = None
        # What Blockly generates for the workspace exactly as loaded, before
        # any edit (set by _check_round_trip_safety). Blockly reports its own
        # load as a change a moment after it finishes; a change equal to
        # this baseline is not an edit, so the object's real events stay as
        # they are (the blocks may show them folded into nested if/else).
        self._loaded_events = None
        self._baseline = None
        self._baseline_pending = False
        self._early_change = None
        # Set by _check_round_trip_safety whenever Blockly can't reproduce
        # the object's real events exactly (docs/BLOCKLY_BLOCK_AUDIT_2026-10-08.md,
        # U0) -- the JS page is locked in that case, so editing here is a
        # visible, explained dead end rather than a silent data loss.
        self.round_trip_unsafe = False
        # Most recent workspace XML, refreshed asynchronously whenever the
        # blocks change or a workspace is loaded. get_workspace_xml returns
        # this cached value synchronously — the runJavaScript result callback
        # fires on a later event-loop turn, so reading it inline always
        # returned "" and the Blockly layout was never saved (audit M16).
        self._last_xml = ""

        # Project-wide custom block sharing (docs/
        # BLOCKLY_SCRATCH_PARITY_PLAN.md, 2026-10-22 follow-up): this
        # workspace's own definitions, pre-resolved to templates, refreshed
        # asynchronously the same way _last_xml is -- get_custom_blocks_export
        # returns this cached value synchronously for the same reason
        # get_workspace_xml does.
        self._last_custom_blocks_export: Dict[str, Any] = {}

        # Debounce timer for auto-apply: dragging a block fires many BLOCK_MOVE
        # events; coalesce them into a single events-panel update once the user
        # has stopped editing for a moment.
        self._auto_apply_timer = QTimer(self)
        self._auto_apply_timer.setSingleShot(True)
        self._auto_apply_timer.setInterval(250)
        self._auto_apply_timer.timeout.connect(self._do_auto_apply)

        self.setup_ui()
        self.setup_web_channel()

    def setup_ui(self):
        """Setup the Blockly widget UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # Toolbar — only the Detach button remains; events/blocks/python
        # auto-sync now, so manual Sync/Clear/Reload/Configure are gone.
        toolbar = QHBoxLayout()
        toolbar.setSpacing(5)
        toolbar.addStretch()

        # Detach button
        self.detach_btn = QPushButton(self.tr("⬜ Detach"))
        self.detach_btn.setToolTip(self.tr("Open Blockly editor in a separate window"))
        self.detach_btn.clicked.connect(self.request_detach)
        toolbar.addWidget(self.detach_btn)

        layout.addLayout(toolbar)

        # Web view for Blockly (with optional debug page for JS console forwarding)
        self.web_view = QWebEngineView()
        if _DebugPage is not None:
            self._debug_page = _DebugPage(self.web_view)
            self.web_view.setPage(self._debug_page)
        self.web_view.setMinimumHeight(100)

        # Hide web view until loaded to prevent visual flickering
        self.web_view.setVisible(False)

        # Configure web settings to allow external scripts
        settings = self.web_view.page().settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, True)

        # Connect load finished signal
        self.web_view.loadFinished.connect(self.on_load_finished)

        # Load the Blockly HTML
        self._load_blockly_html()

        layout.addWidget(self.web_view)

    def _load_blockly_html(self):
        """Load the Blockly HTML file with language parameter"""
        import sys
        from core.language_manager import get_language_manager

        # Get current language to pass to the HTML
        language_manager = get_language_manager()
        current_lang = language_manager.get_current_language()

        # When running from PyInstaller bundle, use _MEIPASS first
        if getattr(sys, 'frozen', False):
            blockly_dir = Path(sys._MEIPASS) / "editors" / "object_editor" / "blockly"
        else:
            blockly_dir = Path(__file__).parent / "blockly"

        blockly_html = blockly_dir / "blockly_workspace.html"

        if blockly_html.exists():
            logger.info(f"Loading Blockly from: {blockly_html}")
            if logger.isEnabledFor(10):  # DEBUG
                logger.debug(f"Blockly dir contents: {list(blockly_dir.iterdir())}")
                lib_dir = blockly_dir / 'lib'
                if lib_dir.is_dir():
                    logger.debug(f"Blockly lib contents: {list(lib_dir.iterdir())}")

            url = QUrl.fromLocalFile(str(blockly_html))
            url.setQuery(blockly_url_query(current_lang))
            logger.info(f"Blockly URL: {url.toString()}")
            self.web_view.setUrl(url)
        else:
            logger.error(f"Blockly HTML not found at {blockly_html}")
            # List what IS in the expected parent to aid debugging
            parent = blockly_html.parent
            if parent.exists():
                logger.error(f"Contents of {parent}: {list(parent.iterdir())}")
            else:
                logger.error(f"Directory does not exist: {parent}")
            self.web_view.setHtml(
                f"<h1>Blockly not found</h1>"
                f"<p>Could not load blockly_workspace.html</p>"
                f"<p>Looked at: {blockly_html}</p>"
            )

    def on_load_finished(self, ok: bool):
        """Handle page load completion"""
        # Show the web view now that it's loaded
        self.web_view.setVisible(True)

        if ok:
            self._page_ready = True

            # Set the language for Blockly blocks
            self._set_blockly_language()

            if self._compact:                      # a phone preview was on before the page loaded
                self._push_compact()

            # Register custom blocks from ActionType definitions
            self._push_category_colors()
            self._register_custom_blocks()
            self._push_extension_events()

            # Push project asset lists into Blockly so the dropdown fields
            # (object/sprite/sound/room) show real choices from this project.
            self.push_asset_lists()

            # Same for the project-wide custom-block registry (docs/
            # BLOCKLY_SCRATCH_PARITY_PLAN.md, 2026-10-22 follow-up) --
            # another object's "My Blocks" definitions, so this workspace
            # can call them too.
            self.push_shared_custom_blocks()

            # Apply saved configuration to toolbox
            self._apply_saved_configuration()

            # Load any pending events data that arrived before the page was ready
            if self._pending_events_data:
                logger.debug("Loading pending events data after page load")
                pending = self._pending_events_data
                self._pending_events_data = None
                self.load_events_data(pending)

            # Same for a pending workspace XML load (see load_workspace_xml's
            # own comment for the real bug this queue fixes).
            if self._pending_workspace_xml:
                logger.debug("Loading pending workspace XML after page load")
                pending_xml = self._pending_workspace_xml
                self._pending_workspace_xml = None
                self.load_workspace_xml(pending_xml)

            self.update_status(self.tr("Drag blocks from the toolbox on the left to create game logic!"))
        else:
            self.update_status(self.tr("Error loading Blockly"))

    _compact = False

    def set_compact(self, on: bool):
        """The phone preview's compact block editor (docs/DESKTOP_PHONE_PREVIEW_PLAN.md P4): a narrower
        category list and a smaller zoom, as the web editor has on a phone. Sent again when the page
        (re)loads."""
        self._compact = bool(on)
        if getattr(self, "_page_ready", False):
            self._push_compact()

    def is_compact(self) -> bool:
        return self._compact

    def _push_compact(self):
        try:
            self.web_view.page().runJavaScript(
                "(function(){ if (window.blocklyApi && window.blocklyApi.setCompact) {"
                f" return window.blocklyApi.setCompact({'true' if self._compact else 'false'}); }}"
                " return null; })()")
        except Exception as e:
            logger.debug(f"push compact failed: {e}")

    def _push_category_colors(self):
        """Send the extensions' block category colours to the page, before
        the generated blocks are built (their colour is fixed at creation)."""
        try:
            from config.blockly_config import BLOCK_CATEGORY_COLORS
            payload = json.dumps(BLOCK_CATEGORY_COLORS)
            self.web_view.page().runJavaScript(
                "(function(){ if (window.blocklyApi && window.blocklyApi.setCategoryColors) {"
                f" return window.blocklyApi.setCategoryColors({payload}); }} return 0; }})()")
        except Exception as e:
            logger.debug(f"push category colors failed: {e}")

    def _push_extension_events(self):
        """Send the extension-event lists to the page (generic
        event_extension block): every extension event name, so saved events
        load, and the active extensions' events for the drop-down."""
        try:
            from config.toolbox_visibility import extension_event_names, extension_event_menu
            from core.language_manager import get_language_manager
            language = get_language_manager().get_current_language() or 'en'
            payload = json.dumps([extension_event_names(),
                                  extension_event_menu(self._find_project_data(), language)])
            self.web_view.page().runJavaScript(
                "(function(){ if (window.blocklyApi && window.blocklyApi.setExtensionEvents) {"
                f" var p = {payload}; return window.blocklyApi.setExtensionEvents(p[0], p[1]); }}"
                " return 0; })()")
        except Exception as e:
            logger.debug(f"push extension events failed: {e}")

    def _push_category_names(self, action_defs, language):
        """Send the page the translated name of every action category, so
        an extension's own toolbox category ('Network', '3D View') is not
        left in English; the page's own table still wins for the core
        groups (blockly_i18n.js getCategoryMessage)."""
        try:
            from core.ui_names import category_label
            names = {}
            for definition in action_defs:
                category = definition.get('category')
                if category and category not in names:
                    label = category_label(category, lang=language)
                    if label and label != category:
                        names[category] = label
            payload = json.dumps(names)
            self.web_view.page().runJavaScript(
                "(function(){ if (window.blocklyApi && window.blocklyApi.setCategoryNames) {"
                f" return window.blocklyApi.setCategoryNames({payload}); }} return 0; }})()")
        except Exception as e:
            logger.debug(f"push category names failed: {e}")

    def _register_custom_blocks(self):
        """Send ActionType definitions to JavaScript to auto-generate Blockly blocks.

        Translates the block's label, tooltip, and every parameter's
        inline field label for the current IDE language before sending --
        blockly_workspace.html's registerCustomBlocks() treats these as
        opaque strings, so no JS changes are needed; see
        config/blockly_generated_block_i18n.py for the translation tables
        (French block entries, then -- in every language whose Blockly
        workspace is translated -- the events panel's names from
        config/ui_names).
        """
        try:
            from core.language_manager import get_language_manager
            from config.blockly_action_defs import build_action_defs

            current_lang = get_language_manager().get_current_language() or 'en'
            action_defs = build_action_defs(current_lang)

            self._push_category_names(action_defs, current_lang)
            defs_json = json.dumps(action_defs)
            escaped = defs_json.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")

            script = f"""
                (function() {{
                    if (typeof window.blocklyApi !== 'undefined' && typeof window.blocklyApi.registerCustomBlocks === 'function') {{
                        var defs = JSON.parse('{escaped}');
                        return window.blocklyApi.registerCustomBlocks(defs);
                    }}
                    return 0;
                }})()
            """

            def on_result(count):
                if count:
                    logger.debug(f"Registered {count} custom Blockly blocks")

            self.web_view.page().runJavaScript(script, on_result)
        except Exception as e:
            logger.warning(f"Failed to register custom blocks: {e}")

    def _set_blockly_language(self):
        """Set the Blockly language based on IDE language setting"""
        from core.language_manager import get_language_manager

        language_manager = get_language_manager()
        current_lang = language_manager.get_current_language()

        logger.debug(f"Setting Blockly language to: {current_lang}")

        # Blockly's own built-in blocks (Logic, Math, ...) take their labels
        # from Blockly.Msg, which the page only ever loaded in English
        # (lib/msg_en.js) -- so a French student saw "and", "true", "square
        # root". Inject the matching Blockly message file first; runJavaScript
        # calls run in order, so it is in place before any block is created.
        messages = blockly_message_file(current_lang)
        if messages is not None:
            try:
                self.web_view.page().runJavaScript(messages.read_text(encoding='utf-8'))
            except OSError as e:
                logger.debug(f"Blockly message file not loaded ({messages}): {e}")

        # Call JavaScript function to set the language, then re-apply our own Blockly.Msg wording
        # (BLOCKLY_MSG_TRANSLATIONS, blockly_i18n.js): the page applied it once at load, before the
        # message file above replaced Blockly.Msg -- without this second pass Blockly's file wins and
        # the table never takes effect.
        self.web_view.page().runJavaScript(
            f"if (typeof setBlocklyLanguage !== 'undefined') {{ setBlocklyLanguage('{current_lang}'); }}"
            f" if (typeof applyBlocklyMsgTranslations !== 'undefined') {{ applyBlocklyMsgTranslations('{current_lang}'); }}"
        )

    def setup_web_channel(self):
        """Setup Qt WebChannel for JavaScript communication"""
        self.bridge = BlocklyBridge(self)
        self.bridge.blocks_changed.connect(self.on_blocks_changed)

        self.channel = QWebChannel()
        self.channel.registerObject("pyBridge", self.bridge)
        self.web_view.page().setWebChannel(self.channel)

    @Slot(str)
    def on_blocks_changed(self, code_json: str):
        """Handle blocks changed from JavaScript"""
        if self._loading:
            logger.debug("[Blockly→Python] on_blocks_changed: skipped (loading flag set)")
            return

        try:
            parsed = json.loads(code_json)
        except json.JSONDecodeError as e:
            # Keep self.events_data at the last successful parse so a transient
            # mid-edit failure doesn't propagate broken state to the events panel.
            logger.error(f"Error parsing blocks JSON: {e}")
            logger.error(f"  Raw JSON was: {code_json[:500]}")
            return
        if self._baseline_pending:
            # The load's own echo, or an edit made before the baseline is
            # known: decide once it is (see _check_round_trip_safety).
            self._early_change = code_json
            return
        if self._baseline is not None and parsed == self._baseline:
            # The workspace is back to (or still at) what was loaded: keep
            # the object's real events, and undo any edit pushed meanwhile.
            if self.events_data is not self._loaded_events:
                self.events_data = self._loaded_events
                self.blocks_modified.emit()
                self._auto_apply_timer.start()
                self._refresh_cached_xml()
            return
        self.events_data = parsed
        event_keys = list(self.events_data.keys())
        logger.debug(f"[Blockly→Python] on_blocks_changed: received {len(self.events_data)} events: {event_keys}")
        self.blocks_modified.emit()
        self._auto_apply_timer.start()
        # Keep the saved-XML cache current with the user's edits (audit M16)
        self._refresh_cached_xml()
        # Same pattern for this workspace's own exported custom blocks
        # (docs/BLOCKLY_SCRATCH_PARITY_PLAN.md, 2026-10-22 follow-up) --
        # a renamed/added/removed "My Blocks" definition should be
        # reflected the next time this object is saved.
        self._refresh_cached_custom_blocks_export()
        self.update_status(self.tr("Blocks updated - {0} events").format(len(self.events_data)))

    def _do_auto_apply(self):
        """Push the current blocks to the events panel (debounce timer fired)"""
        if self._loading:
            logger.debug("[Blockly→Python] _do_auto_apply: skipped (loading flag set)")
            return
        event_keys = list(self.events_data.keys())
        logger.debug(f"[Blockly→Python] _do_auto_apply firing: pushing {len(self.events_data)} events to panel: {event_keys}")
        self.events_generated.emit(self.events_data)

    def flush_pending_apply(self):
        """If a debounce is pending, apply it synchronously.

        Called by the object editor before save/auto-save so that a Save
        that lands inside the debounce window still persists the latest
        Blockly state instead of the events panel's pre-edit snapshot.
        """
        if self._auto_apply_timer.isActive():
            self._auto_apply_timer.stop()
            self._do_auto_apply()

    def _refresh_cached_xml(self):
        """Asynchronously pull the current workspace XML into self._last_xml.

        runJavaScript's result callback fires on a later event-loop turn, so
        this keeps the cache one change behind the live workspace — which is
        why it's refreshed on every block change and after every load, so by
        save time the cache reflects the user's latest edit (audit M16)."""
        if not self._page_ready:
            return

        def _store(xml):
            if xml:
                self._last_xml = xml

        try:
            self.web_view.page().runJavaScript(
                "window.blocklyApi.getXml()",
                _store,
            )
        except Exception as e:
            logger.debug(f"_refresh_cached_xml failed: {e}")

    def get_workspace_xml(self) -> str:
        """Return the most recently cached workspace XML (for saving).

        Synchronous by necessity (the save path can't await): returns the
        value last fetched by _refresh_cached_xml, and kicks off another
        refresh so the next read is current. Before audit M16 this read the
        runJavaScript result inline and always returned "", so the Blockly
        layout was discarded on every save."""
        cached = self._last_xml
        self._refresh_cached_xml()
        return cached

    def _refresh_cached_custom_blocks_export(self):
        """Asynchronously pull this workspace's own exported "My Blocks"
        definitions (docs/BLOCKLY_SCRATCH_PARITY_PLAN.md, 2026-10-22
        follow-up) into self._last_custom_blocks_export.

        Exact mirror of _refresh_cached_xml's own cached-pull pattern, for
        the same reason: runJavaScript's result callback fires on a later
        event-loop turn, so a synchronous save path can't await it."""
        if not self._page_ready:
            return

        def _store(result):
            if not result:
                return
            try:
                parsed = json.loads(result)
                if isinstance(parsed, dict):
                    self._last_custom_blocks_export = parsed
            except json.JSONDecodeError as e:
                logger.debug(f"_refresh_cached_custom_blocks_export: bad JSON: {e}")

        try:
            self.web_view.page().runJavaScript(
                "window.blocklyApi.getCustomBlocksExport()",
                _store,
            )
        except Exception as e:
            logger.debug(f"_refresh_cached_custom_blocks_export failed: {e}")

    def get_custom_blocks_export(self) -> Dict[str, Any]:
        """Return this workspace's own cached custom-block export (for
        saving) -- mirrors get_workspace_xml's synchronous-by-necessity
        cached-value pattern exactly."""
        cached = self._last_custom_blocks_export
        self._refresh_cached_custom_blocks_export()
        return cached

    def push_shared_custom_blocks(self):
        """Push the project-wide custom-block registry (docs/
        BLOCKLY_SCRATCH_PARITY_PLAN.md, 2026-10-22 follow-up) into this
        workspace, so "My Blocks" (both the toolbox flyout and code
        generation) can see every OTHER object's definitions too, not just
        this object's own. Safe to call repeatedly; local definitions
        always win on a name collision (mergeSharedCustomBlockDefs in
        blockly_generators.js), so pushing this object's own
        previously-saved entries back in unfiltered is harmless."""
        if not self._page_ready:
            return
        try:
            project_data = self._find_project_data()
            registry = (project_data or {}).get('custom_blocks') or {}
            payload = json.dumps(registry)
            script = (
                "(function(){"
                "if (window.blocklyApi && typeof window.blocklyApi.setSharedCustomBlocks === 'function') {"
                f"return window.blocklyApi.setSharedCustomBlocks({payload});"
                "} return 0; })()"
            )
            self.web_view.page().runJavaScript(script)
        except Exception as e:
            logger.debug(f"push_shared_custom_blocks failed: {e}")

    def load_workspace_xml(self, xml: str):
        """Load workspace from XML"""
        if not xml:
            return

        # Queue if the page hasn't finished loading yet -- mirrors
        # load_events_data's own pending-data queue, which this lacked.
        # Real classroom report, 2026-10-11: a saved collision event's
        # "OBJECT" field (an asset-backed FieldDropdown, created via
        # createAssetField) silently reverted to empty on load, corrupting
        # the generated event key from "collision_with_obj_fruit_cherry" to
        # "collision_with_" -- traced to this exact race: object_editor_main.py
        # calls load_workspace_xml as soon as an object's saved data is
        # available, with no check that the page is ready; if that happens
        # before on_load_finished has run push_asset_lists(), the dropdown's
        # option list (window.BLOCKLY_ASSET_LISTS) is still empty when
        # Blockly.Xml.domToWorkspace restores the field, and Blockly's own
        # FieldDropdown XML loading validates the saved value against the
        # CURRENT (empty) option list and silently drops it instead of
        # keeping it. Confirmed via a real headless-browser run of this
        # exact generator against this exact saved XML: asset lists pushed
        # before loading -> correct key; pushed after -> this exact bug.
        if not self._page_ready:
            self._pending_workspace_xml = xml
            return

        # Also refresh right before loading even when the page WAS already
        # ready, matching load_events_data's own belt-and-braces re-push --
        # an object/sprite/room created or renamed after this tab first
        # became ready would otherwise leave the asset lists stale for any
        # later load on the same already-open tab. Same for the project-wide
        # custom-block registry, so a call block referencing a shared
        # definition resolves on the very next generation after load.
        self.push_asset_lists()
        self.push_shared_custom_blocks()

        self._loading = True
        # Escape the XML for JavaScript
        escaped_xml = xml.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")

        # Clear _loading inside the async callback, not synchronously: runJavaScript
        # is asynchronous, so resetting the flag right after the call let load-time
        # block-change events slip through (spurious dirty state + a sync round-trip).
        # Mirrors load_events_data's on_load_complete.
        def _on_loaded(_result):
            self._loading = False
            # The loaded workspace IS the current state; seed the cache so a
            # save before any further edit still persists it (audit M16).
            self._last_xml = xml
            self._refresh_cached_xml()
            self._refresh_cached_custom_blocks_export()

        self.web_view.page().runJavaScript(
            f"window.blocklyApi.loadXml('{escaped_xml}')",
            _on_loaded
        )

    def get_events_data(self) -> Dict[str, Any]:
        """Get the current events data"""
        return self.events_data

    def load_events_data(self, events_data: Dict[str, Any]):
        """Load events data and convert to Blockly blocks (bidirectional sync)"""
        self.events_data = events_data

        if not events_data:
            self.update_status(self.tr("No events to load"))
            self.set_locked(False)
            return

        # Queue data if the page hasn't finished loading yet
        if not self._page_ready:
            self._pending_events_data = events_data
            return

        # Refresh asset dropdowns from the current project before the blocks
        # are (re)created, so dropdown labels show real names from the start.
        self.push_asset_lists()

        # Debug: Log the events data being sent
        logger.debug(f"Loading events data: {json.dumps(events_data, indent=2)}")

        # Blockly only reads nested if/else: fold GameMaker-style flat
        # questions (a question guarding the next action, an optional Else)
        # into that form first, so the blocks show what the game really does.
        # self.events_data keeps the object's real events; the fold is
        # equivalent, so the round-trip check below compares against it.
        shown = fold_events(events_data)
        self._loaded_events = events_data
        self._baseline = None
        self._baseline_pending = True
        self._early_change = None

        # Convert events data to JSON and send to Blockly
        self._loading = True
        events_json = json.dumps(shown)
        # Escape for JavaScript string - must escape backslashes first, then quotes
        escaped_json = events_json.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "\\r")

        def on_load_complete(result):
            self._loading = False
            logger.debug(f"Blockly load complete, result: {result}")
            if result is not None:
                self.update_status(self.tr("Loaded {0} events as blocks").format(result))
            else:
                self.update_status(self.tr("Loaded {0} events - some may not have block equivalents").format(len(events_data)))
            self._check_round_trip_safety(shown)

        # Check if blocklyApi is available before calling
        check_and_load_script = f"""
            (function() {{
                if (typeof window.blocklyApi === 'undefined') {{
                    console.error('[Blockly] blocklyApi not available yet');
                    return null;
                }}
                if (typeof window.blocklyApi.loadEvents !== 'function') {{
                    console.error('[Blockly] loadEvents function not available');
                    return null;
                }}
                try {{
                    var eventsData = JSON.parse('{escaped_json}');
                    return window.blocklyApi.loadEvents(eventsData);
                }} catch (e) {{
                    console.error('[Blockly] Error loading events:', e);
                    return null;
                }}
            }})()
        """

        self.web_view.page().runJavaScript(check_and_load_script, on_load_complete)

    def set_locked(self, locked: bool, message: str = ""):
        """Lock/unlock block editing in the JS page (docs/
        BLOCKLY_BLOCK_AUDIT_2026-10-08.md, U0). The JS change-listener's own
        lock check is the actual safety net — it stops a change from ever
        reaching Python; the overlay this shows is just the explanation, so
        this is safe to call even before the page or the overlay exists."""
        self.round_trip_unsafe = locked
        if not self._page_ready:
            return
        payload = json.dumps(message or "")
        self.web_view.page().runJavaScript(
            f"window.blocklyApi && window.blocklyApi.setLocked({'true' if locked else 'false'}, {payload})"
        )

    def _set_baseline(self, after: Dict[str, Any]):
        """Record what Blockly generates for the workspace as loaded, then
        handle any change that arrived before it was known (normally the
        load's own echo, which is then dropped)."""
        self._baseline = after
        self._baseline_pending = False
        early, self._early_change = self._early_change, None
        if early is not None:
            self.on_blocks_changed(early)

    def _check_round_trip_safety(self, events_data: Dict[str, Any]):
        """After syncing real events into Blockly, ask the page to generate
        code right away and diff it against what was just loaded. If Blockly
        can't reproduce the object's events exactly, lock the workspace
        instead of leaving it editable: the *next* unrelated block edit would
        otherwise fire on_blocks_changed -> events_generated ->
        ObjectEditor.on_blockly_events_modified, which replaces ALL of the
        object's events with Blockly's current (lossy) reconstruction —
        docs/BLOCKLY_BLOCK_AUDIT_2026-10-08.md's root finding."""
        if not self._page_ready:
            return

        def on_code(result):
            try:
                after = json.loads(result) if result else {}
            except (TypeError, ValueError):
                logger.debug(f"_check_round_trip_safety: could not parse getCode() result: {result!r}")
                after = {}
            self._set_baseline(after)
            issues = diff_events(events_data, after)
            if issues:
                lost = summarize_issues(issues)
                message = self.tr(
                    "This object uses features the visual blocks can't fully "
                    "represent yet, so editing here would permanently lose: "
                    "{0}. Use the Action List or Code tab for this object "
                    "instead."
                ).format("; ".join(lost))
                self.set_locked(True, message)
            else:
                self.set_locked(False)

        self.web_view.page().runJavaScript("window.blocklyApi.getCode()", on_code)

    def update_status(self, message: str):
        """Update status (no-op - status label removed to save space)"""

    def _get_project_preset(self) -> Optional[str]:
        """Get Blockly preset from project settings"""
        try:
            # Navigate up to find the object editor which has project_path
            parent = self.parent()
            while parent and not hasattr(parent, 'project_path'):
                parent = parent.parent()

            if parent and parent.project_path:
                project_file = Path(parent.project_path) / "project.json"
                if project_file.exists():
                    with open(project_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    return data.get('settings', {}).get('blockly_preset')
        except Exception as e:
            logger.error(f"Error loading project preset: {e}")
        return None

    def _save_project_preset(self, preset_name: str):
        """Save Blockly preset to project settings"""
        try:
            # Navigate up to find the object editor which has project_path
            parent = self.parent()
            while parent and not hasattr(parent, 'project_path'):
                parent = parent.parent()

            if parent and parent.project_path:
                project_file = Path(parent.project_path) / "project.json"
                if project_file.exists():
                    with open(project_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)

                    if 'settings' not in data:
                        data['settings'] = {}
                    data['settings']['blockly_preset'] = preset_name

                    with open(project_file, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    logger.info(f"Saved Blockly preset '{preset_name}' to project")
        except Exception as e:
            logger.error(f"Error saving project preset: {e}")

    def _find_project_data(self):
        """Walk up to the parent (the IDE window) that carries the live,
        in-memory project data -- preferred over re-reading project.json
        (see _collect_project_assets above) since it reflects unsaved
        changes. Returns None outside a real IDE (e.g. a bare widget in a
        test), which callers must treat as "no project open"."""
        parent = self.parent()
        while parent:
            if hasattr(parent, 'current_project_data'):
                return parent.current_project_data
            parent = parent.parent()
        return None

    def apply_configuration(self, config):
        """Apply a new block configuration to the toolbox"""

        # The resolved, visible action set (docs/BLOCKLY_TOOLBOX_GATING_PLAN.md,
        # Unit 3) -- replaces sending config.enabled_blocks/enabled_categories
        # directly for anything that's actually an ACTION. Extension actions
        # are gated by per-project activation instead of the preset
        # (visible_actions handles that); every other action (hand-written
        # or generated) is gated by the preset exactly as before.
        #
        # config.enabled_blocks also carries non-action block types --
        # events (event_create...), read-only value blocks (value_x...),
        # and Thymio's own "thymio" preset's thymio_* entries (Thymio
        # actions were never in ACTION_TYPES at all, confirmed
        # THYMIO_EXTENSION_PLAN.md Stage G3 -- its own
        # ToolboxVisibilityFilter below governs them, untouched here) --
        # which visible_actions has no opinion on, so those pass through
        # unchanged. Only entries visible_actions DOES have an opinion on
        # (every real ACTION_TYPES action, resolved to its block type) get
        # replaced by its answer, not merely unioned in -- a plain union
        # could only ever ADD blocks, never remove one visible_actions says
        # should be hidden (e.g. an inactive extension's action that somehow
        # ended up in a preset's enabled_blocks).
        from config.toolbox_visibility import toolbox_enabled_blocks
        enabled_blocks = toolbox_enabled_blocks(config, self._find_project_data())
        self._push_extension_events()
        enabled_categories = set(config.enabled_categories)

        # Let any registered extension hide its own blocks/categories when
        # it can't do anything yet in this project (e.g. Thymio blocks with
        # no playground to run them against) -- generic, no extension named
        # here (docs/THYMIO_EXTENSION_PLAN.md (deleted), Stage G5b.1).
        from core.ide_extension_points import apply_toolbox_visibility_filters
        enabled_blocks, enabled_categories = apply_toolbox_visibility_filters(
            enabled_blocks, enabled_categories, self)

        config_dict = {
            'enabled_blocks': list(enabled_blocks),
            'enabled_categories': list(enabled_categories),
            'preset_name': config.preset_name
        }
        config_json = json.dumps(config_dict)

        # Call JavaScript to reconfigure toolbox
        self.web_view.page().runJavaScript(
            f"window.blocklyApi.reconfigureToolbox({config_json})"
        )

        # Update status — reflect what the user actually sees in the toolbox
        total_blocks = len(enabled_blocks)
        total_categories = len(enabled_categories)
        self.update_status(self.tr("Configuration applied: {0} blocks, {1} categories").format(total_blocks, total_categories))

        # Emit signal with the original (unfiltered) config so other components
        # can make their own playground-aware decisions.
        self.config_changed.emit(config)

    # project_has_playgrounds() moved to extensions/thymio (Stage G5b.1) --
    # apply_configuration() above now asks the generic
    # ToolboxVisibilityFilter registry instead.

    def _collect_project_assets(self) -> Dict[str, list]:
        """Walk up to find project assets and return name lists for each
        category that the Blockly dropdowns consume."""
        result = {'objects': [], 'sprites': [], 'sounds': [], 'rooms': [], 'scripts': []}

        # First try a parent that exposes current_project_data (the IDE window).
        assets = None
        parent = self.parent()
        while parent:
            if hasattr(parent, 'current_project_data'):
                data = parent.current_project_data
                if data and 'assets' in data:
                    assets = data['assets']
                break
            parent = parent.parent()

        # Fall back to reading project.json via the owning editor's project_path.
        if assets is None:
            parent = self.parent()
            while parent:
                if hasattr(parent, 'project_path') and getattr(parent, 'project_path', None):
                    try:
                        project_file = Path(parent.project_path) / "project.json"
                        if project_file.exists():
                            with open(project_file, 'r', encoding='utf-8') as f:
                                data = json.load(f)
                            assets = data.get('assets', {})
                    except Exception as e:
                        logger.debug(f"Could not read project.json for asset lists: {e}")
                    break
                parent = parent.parent()

        if not assets:
            return result

        for key in result.keys():
            bucket = assets.get(key, {})
            if isinstance(bucket, dict):
                result[key] = list(bucket.keys())
            elif isinstance(bucket, list):
                result[key] = list(bucket)
        return result

    def push_asset_lists(self):
        """Send current project asset names to Blockly so dropdown fields
        reflect what's actually in the project. Safe to call repeatedly."""
        if not self._page_ready:
            return
        try:
            lists = self._collect_project_assets()
            payload = json.dumps(lists)
            script = (
                "(function(){"
                "if (window.blocklyApi && typeof window.blocklyApi.setAssetLists === 'function') {"
                f"return window.blocklyApi.setAssetLists({payload});"
                "} return 0; })()"
            )
            self.web_view.page().runJavaScript(script)
        except Exception as e:
            logger.debug(f"push_asset_lists failed: {e}")

    def _apply_saved_configuration(self):
        """Apply the saved configuration on startup"""
        from config.blockly_config import load_config, PRESETS, BlocklyConfig

        # Try project preset first, fall back to global config
        project_preset = self._get_project_preset()
        if project_preset and project_preset in PRESETS:
            config = BlocklyConfig.from_dict(PRESETS[project_preset].to_dict())
        else:
            config = load_config()
        self.apply_configuration(config)

    def request_detach(self):
        """Request to detach the editor to a separate window"""
        self.detach_requested.emit()


class BlocklyVisualProgrammingTab(QWidget):
    """Complete visual programming tab with Blockly"""

    # Signals
    events_modified = Signal(dict)  # Emitted when events are modified
    config_changed = Signal(object)  # Emitted when Blockly config changes

    def __init__(self, parent=None):
        super().__init__(parent)
        self.detached_window = None
        self.is_detached = False
        self.setup_ui()

    def setup_ui(self):
        """Setup the complete visual programming tab"""
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(5, 5, 5, 5)

        # Placeholder label shown when editor is detached
        self.detached_placeholder = QLabel(self.tr("Editor is detached. Close the detached window to return it here."))
        self.detached_placeholder.setAlignment(Qt.AlignCenter)
        self.detached_placeholder.setStyleSheet("color: #888; font-size: 14px; padding: 50px;")
        self.detached_placeholder.hide()
        self.main_layout.addWidget(self.detached_placeholder)

        # Blockly widget
        self.blockly_widget = BlocklyWidget()
        self.blockly_widget.events_generated.connect(self.on_events_generated)
        self.blockly_widget.blocks_modified.connect(self.on_blocks_modified)
        self.blockly_widget.detach_requested.connect(self.detach_editor)
        self.blockly_widget.config_changed.connect(self.config_changed)  # Forward config changes
        self.main_layout.addWidget(self.blockly_widget)

    def detach_editor(self):
        """Detach the Blockly editor to a separate window"""
        if self.is_detached:
            # Already detached, bring window to front
            if self.detached_window:
                self.detached_window.raise_()
                self.detached_window.activateWindow()
            return

        # Create detached window
        self.detached_window = DetachedBlocklyWindow()
        self.detached_window.window_closed.connect(self.attach_editor)

        # Remove widget from layout and add to detached window
        self.main_layout.removeWidget(self.blockly_widget)
        self.detached_window.set_widget(self.blockly_widget)

        # Show placeholder in tab
        self.detached_placeholder.show()

        # Update button text
        self.blockly_widget.detach_btn.setText(self.tr("📥 Attach"))
        self.blockly_widget.detach_btn.setToolTip(self.tr("Return editor to the tab"))
        self.blockly_widget.detach_btn.clicked.disconnect()
        self.blockly_widget.detach_btn.clicked.connect(self.attach_editor)

        # Show detached window
        self.detached_window.show()
        self.is_detached = True

    def attach_editor(self):
        """Attach the Blockly editor back to the tab"""
        if not self.is_detached:
            return

        # Mark as attached early to prevent re-entry from Qt signals
        self.is_detached = False

        # Get widget from detached window (defensive check for None)
        if self.detached_window is not None:
            widget = self.detached_window.take_widget()
            if widget:
                # Hide placeholder
                self.detached_placeholder.hide()

                # Add widget back to layout
                self.main_layout.addWidget(widget)

                # Update button text
                self.blockly_widget.detach_btn.setText(self.tr("⬜ Detach"))
                self.blockly_widget.detach_btn.setToolTip(self.tr("Open Blockly editor in a separate window"))
                self.blockly_widget.detach_btn.clicked.disconnect()
                self.blockly_widget.detach_btn.clicked.connect(self.detach_editor)

            # Close and cleanup detached window
            self.detached_window.close()
            self.detached_window.deleteLater()
            self.detached_window = None

    def on_events_generated(self, events: dict):
        """Handle events generated from blocks"""
        self.events_modified.emit(events)

    def on_blocks_modified(self):
        """Handle blocks being modified"""
        # Could add auto-save or dirty state tracking here

    def get_events_data(self) -> Dict[str, Any]:
        """Get events data from blocks"""
        return self.blockly_widget.get_events_data()

    def load_events_data(self, events_data: Dict[str, Any]):
        """Load events data into blocks"""
        self.blockly_widget.load_events_data(events_data)

    def flush_pending_apply(self):
        """Forward to the inner widget — see BlocklyWidget.flush_pending_apply."""
        self.blockly_widget.flush_pending_apply()

    def get_workspace_xml(self) -> str:
        """Get workspace XML for saving"""
        return self.blockly_widget.get_workspace_xml()

    def load_workspace_xml(self, xml: str):
        """Load workspace from XML"""
        self.blockly_widget.load_workspace_xml(xml)

    def get_custom_blocks_export(self) -> Dict[str, Any]:
        """Get this object's exported custom-block definitions for saving
        into the project-wide registry (docs/BLOCKLY_SCRATCH_PARITY_PLAN.md,
        2026-10-22 follow-up)."""
        return self.blockly_widget.get_custom_blocks_export()

    def push_shared_custom_blocks(self):
        """Refresh this workspace's view of the project-wide custom-block
        registry. Used both at load time and for the live cross-tab
        broadcast (core/ide/_editor_lifecycle.py's
        _broadcast_shared_custom_blocks) -- safe to call any time."""
        if hasattr(self, 'blockly_widget') and self.blockly_widget:
            self.blockly_widget.push_shared_custom_blocks()

    def push_asset_lists(self):
        """Refresh the dropdown choices for object/sprite/sound/room fields
        from the current project. Safe to call any time."""
        if hasattr(self, 'blockly_widget') and self.blockly_widget:
            self.blockly_widget.push_asset_lists()
