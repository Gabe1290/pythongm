#!/usr/bin/env python3
"""
PyGameMaker IDE - A GameMaker-inspired IDE for creating 2D games with Python

Gabriel Thullen, 2025-2026

Source code: MIT License (see LICENSE).
Documentation: CC BY 4.0 (see LICENSE-docs).
"""

# CRITICAL: Set QtWebEngine paths BEFORE importing Qt
# This is needed for Nuitka onefile builds where resources are extracted to temp dir
import sys
import os
import warnings
from pathlib import Path

# Refuse to launch on unsupported Python versions before any third-party import.
# pyproject.toml caps requires-python at <3.14 because pygame/kivy/watchdog/
# PySide6 (and others) ship no cp314 wheels yet; without this guard a user who
# somehow has dependencies installed on Python 3.14+ would see confusing import
# failures instead of a clear message. Revisit the upper bound when upstreams
# publish 3.14 wheels.
if sys.version_info < (3, 10) or sys.version_info >= (3, 14):
    sys.stderr.write(
        "PyGameMaker requires Python 3.10-3.13 (detected %d.%d).\n"
        "Several dependencies (pygame, kivy, watchdog, PySide6) currently\n"
        "have no pre-built wheels for Python 3.14+, so installs and runs\n"
        "fail in confusing ways. Please use Python 3.13 or earlier.\n"
        % sys.version_info[:2]
    )
    sys.exit(1)

# A packaged (PyInstaller onefile) build has no separate Python interpreter
# to launch runtime/run_game.py into as a subprocess the way a source/dev
# run does -- core/ide/_test_game.py's Test Game used to fall back to
# running the game IN-PROCESS for packaged builds instead, sharing this
# process (and its X11/GLX/EGL state) with Qt. That shared state is exactly
# what caused a real, repeated classroom crash (2026-10-11): Qt's own EGL
# probing at startup and pygame/SDL's GLX window creation on Test Game both
# touch the same exclusive GPU resource in the one process, and the X
# server fatally refuses the second one ("X Error of failed request:
# BadAccess ... X_GLXMakeCurrent") -- confirmed to still happen even with
# Mesa forced to software rendering (see the LIBGL_ALWAYS_SOFTWARE block
# below, which fixed a *different*, now-separate crash but not this one),
# so the conflict isn't about which Mesa driver loads, it's the two
# toolkits sharing one process's connection to the graphics subsystem at
# all. The only fix that's actually guaranteed to remove that sharing is
# to not share the process: a packaged build now RELAUNCHES ITSELF
# (sys.executable, for a PyInstaller onefile, is a real, directly
# re-runnable path to this same executable) with this sentinel flag, and
# that child process never touches Qt at all -- this check runs before any
# Qt-related import or setup below, so "--pygm-run-game" takes a completely
# separate code path through runtime.run_game's existing, already-isolated
# entry point instead of constructing the IDE.
if len(sys.argv) > 1 and sys.argv[1] == "--pygm-run-game":
    sys.argv = [sys.argv[0]] + sys.argv[2:]
    from runtime import run_game
    run_game.main()  # always calls sys.exit() itself (0 on success, 1 on error)

# "--pygm-self-test" (docs/AUTO_UPDATE_PLAN.md U6, D7): before an update
# replaces this executable, the NEW one is run with this flag. It imports
# everything the IDE imports, builds the main window offscreen, prints
# "PYGM_SELF_TEST_OK <version>" and exits 0 -- so a build that dies at
# import (the withdrawn 1.6.2) can never replace a working one. It runs in a
# throwaway home folder: it never reads or writes the user's config, crash
# log or projects, and never meets the single-instance lock (the real IDE is
# running while an update is tested). Configured here, before any Qt import;
# run by _run_self_test() at the bottom of this file.
_SELF_TEST = len(sys.argv) > 1 and sys.argv[1] == "--pygm-self-test"
if _SELF_TEST:
    import tempfile
    # Optional result file: the Windows build is windowed (console=False), so
    # its stdout may be None and the printed line lost; the updater (U9)
    # reads this file instead.
    _SELF_TEST_RESULT = sys.argv[2] if len(sys.argv) > 2 else None
    _SELF_TEST_HOME = tempfile.mkdtemp(prefix="pygm-self-test-")
    for _var in ("HOME", "USERPROFILE"):
        os.environ[_var] = _SELF_TEST_HOME
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    os.environ["PYGM_NO_UPDATE_CHECK"] = "1"
    sys.argv = [sys.argv[0]]

# Suppress pygame's pkg_resources deprecation warning (not our code)
warnings.filterwarnings("ignore", message="pkg_resources is deprecated", category=UserWarning)

# Fix encoding issues for console output on Windows (especially in packaged builds)
# This prevents UnicodeEncodeError with emoji characters in print statements
if sys.platform == 'win32':
    try:
        # Try to set UTF-8 encoding for stdout/stderr
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        # Fallback: wrap stdout/stderr with error handling
        import io
        if sys.stdout and hasattr(sys.stdout, 'buffer'):
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        if sys.stderr and hasattr(sys.stderr, 'buffer'):
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# On Linux, force Mesa to render everything (Qt's own GL/EGL probing *and*
# pygame/SDL's, which share this one process in a packaged build -- see
# runtime/game_runner.py's "run in-process for packaged builds" path) through
# its software rasterizer instead of a hardware DRI/GBM driver.
#
# Real classroom crash, 2026-10-10/11: a user's compiled Linux build died
# clicking the Blockly tab (fixed separately: PyGameMaker was shadowing the
# system's libstdc++, breaking Mesa's Intel driver's own dependencies) and
# then, after that fix, died again clicking "Test Game" -- this time with no
# shadowing involved, just "did not find extension DRI_Mesa version 1",
# "EGL: Failed to initialize GBM device", and a fatal X BadAccess on
# glXMakeCurrent. Test Game runs pygame's SDL window in the SAME process as
# Qt for a packaged build (there's no separate Python interpreter to launch a
# subprocess into), so SDL's own GLX probing contends with Qt's already-active
# EGL/GBM session over the same hardware DRM device -- "private resource
# denied" is exactly that kind of exclusive-access conflict. Forcing Mesa to
# llvmpipe for the whole process means neither Qt's nor SDL's GL/EGL/GLX calls
# ever touch the DRM/GBM device at all, so there's nothing left to contend
# over. This is a direct extension of two choices this app already makes for
# the same reason: QtWebEngine's Chromium flags already pass --disable-gpu,
# and runtime/game_runner.py already forces SDL_RENDER_DRIVER=software --
# both exist specifically to avoid needing a working hardware GL driver, since
# this is a lightweight 2D IDE, not something that benefits from GPU
# acceleration in the first place.
if sys.platform not in ('win32', 'darwin'):
    os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE', '1')

# On GNOME, keep Qt off its GTK3 platform theme. Newer GNOME (seen on Ubuntu
# 26.04, 2026-11-14) removed the 'antialiasing' key from the
# org.gnome.settings-daemon.plugins.xsettings schema; the GTK3 theme still
# reads it, and GLib aborts the whole process on a missing key -- the IDE dies
# with "core dumped" before its window appears. 'xdgdesktopportal' is no
# escape: on GNOME it delegates to the same GTK3 code and crashes identically.
# 'generic' was verified to start the IDE normally. Only when the user hasn't
# chosen a theme themselves.
if (sys.platform not in ('win32', 'darwin')
        and not os.environ.get('QT_QPA_PLATFORMTHEME')
        and 'GNOME' in os.environ.get('XDG_CURRENT_DESKTOP', '').upper().split(':')):
    os.environ['QT_QPA_PLATFORMTHEME'] = 'generic'

# Keep SDL from catching SIGTERM/SIGINT in the IDE process. The IDE calls
# pygame.mixer.init() (core/asset_manager.py) for sound previews, and SDL_Init
# then installs handlers that turn SIGTERM into an SDL_QUIT event -- which the
# Qt IDE never reads, so `kill <pid>` (and a session manager's polite TERM)
# was silently ignored and the process lived on, still holding the
# single-instance lock (core/single_instance.py) so every later launch exited
# at once. Real classroom incident 2026-11-18. Test Game children get the
# variable removed again (core/ide/_test_game.py): a game does read SDL_QUIT.
os.environ.setdefault('SDL_NO_SIGNAL_HANDLERS', '1')


def _find_file_in_tree(base, filename):
    """Search for *filename* under *base* directory, return first match or None."""
    for root, _dirs, files in os.walk(base):
        if filename in files:
            return os.path.join(root, filename)
    return None


def setup_qtwebengine_paths():
    """Configure QtWebEngine resource paths for both development and packaged builds."""
    # Check if running from Nuitka compiled executable
    # Nuitka sets __compiled__ at module level, or we can check if running from /tmp
    is_nuitka = "__compiled__" in globals() or "__compiled__" in dir(__builtins__) if hasattr(__builtins__, '__dict__') else False

    # Also detect by checking if __file__ is in temp directory (onefile extraction)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    temp_dir = os.environ.get('TEMP', '')
    is_onefile_extracted = current_dir.startswith('/tmp/') or (temp_dir and current_dir.startswith(temp_dir))  # nosec B108 - prefix check on the running dir, not a temp-file write

    if is_nuitka or is_onefile_extracted or hasattr(sys, 'frozen'):
        # Disable Chromium sandbox – it blocks file access from PyInstaller
        # temp directories.  Also disable GPU to avoid OpenGL probe crashes
        # on headless CI runners and some Linux desktops.
        flags = os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS', '')
        extra = '--no-sandbox --disable-gpu'
        os.environ['QTWEBENGINE_CHROMIUM_FLAGS'] = f'{flags} {extra}'.strip()

        # Get the directory where the executable's resources are extracted
        if hasattr(sys, '_MEIPASS'):  # PyInstaller
            base_path = sys._MEIPASS
        else:  # Nuitka or other
            base_path = current_dir

        # --- QtWebEngineProcess ---
        # The binary lives at different locations per platform:
        #   Windows:  <base>/QtWebEngineProcess.exe
        #   Linux:    <base>/QtWebEngineProcess
        #   macOS:    <base>/PySide6/Qt/lib/QtWebEngineCore.framework/
        #             Helpers/QtWebEngineProcess.app/Contents/MacOS/QtWebEngineProcess
        # Try well-known locations first, then fall back to a recursive search.
        process_name = 'QtWebEngineProcess.exe' if sys.platform == 'win32' else 'QtWebEngineProcess'
        candidates = [
            os.path.join(base_path, process_name),
            # macOS framework path (common with collect_data_files)
            os.path.join(base_path, 'PySide6', 'Qt', 'lib',
                         'QtWebEngineCore.framework', 'Helpers',
                         'QtWebEngineProcess.app', 'Contents', 'MacOS',
                         'QtWebEngineProcess'),
            # Linux / Nuitka
            os.path.join(base_path, 'PySide6', 'Qt', 'libexec', 'QtWebEngineProcess'),
            # Windows
            os.path.join(base_path, 'PySide6', 'Qt', 'bin', 'QtWebEngineProcess.exe'),
        ]

        process_path = None
        for candidate in candidates:
            if os.path.exists(candidate):
                process_path = candidate
                break

        # Fallback: recursive search (only inside PySide6 subtree to stay fast)
        if not process_path:
            pyside6_subtree = os.path.join(base_path, 'PySide6')
            if os.path.isdir(pyside6_subtree):
                process_path = _find_file_in_tree(pyside6_subtree, process_name)
            if not process_path:
                process_path = _find_file_in_tree(base_path, process_name)

        if process_path:
            os.environ['QTWEBENGINEPROCESS_PATH'] = process_path
        else:
            print(f"⚠️ {process_name} not found under {base_path}")

        # --- Resources ---
        resources_path = base_path
        for res_candidate in [
            os.path.join(base_path, 'PySide6', 'Qt', 'resources'),
            base_path,
        ]:
            if os.path.isdir(res_candidate) and os.path.exists(
                    os.path.join(res_candidate, 'qtwebengine_resources.pak')):
                resources_path = res_candidate
                break
        os.environ['QTWEBENGINE_RESOURCES_PATH'] = resources_path

        # --- Locales --- prefer the nested qtwebengine_locales dir, which
        # is where the .pak files actually live in newer PySide6 layouts.
        for loc_candidate in [
            os.path.join(base_path, 'PySide6', 'Qt', 'translations', 'qtwebengine_locales'),
            os.path.join(base_path, 'qtwebengine_locales'),
            os.path.join(base_path, 'PySide6', 'Qt', 'translations'),
        ]:
            if os.path.isdir(loc_candidate):
                os.environ['QTWEBENGINE_LOCALES_PATH'] = loc_candidate
                break

        print("🔧 QtWebEngine paths configured for packaged app:")
        print(f"   Resources: {resources_path}")
        if process_path:
            print(f"   Process:   {process_path}")
    else:
        # Running from source - find PySide6's QtWebEngineProcess
        try:
            import PySide6
            pyside6_dir = os.path.dirname(PySide6.__file__)

            if sys.platform == 'win32':
                libexec_path = os.path.join(pyside6_dir, 'Qt', 'bin')
                process_name = 'QtWebEngineProcess.exe'
            elif sys.platform == 'darwin':
                # macOS: process is inside a .framework bundle
                libexec_path = os.path.join(
                    pyside6_dir, 'Qt', 'lib',
                    'QtWebEngineCore.framework', 'Helpers',
                    'QtWebEngineProcess.app', 'Contents', 'MacOS')
                process_name = 'QtWebEngineProcess'
            else:
                libexec_path = os.path.join(pyside6_dir, 'Qt', 'libexec')
                process_name = 'QtWebEngineProcess'

            process_path = os.path.join(libexec_path, process_name)

            if os.path.exists(process_path):
                os.environ['QTWEBENGINEPROCESS_PATH'] = process_path

                # Set resources path to Qt directory
                qt_resources = os.path.join(pyside6_dir, 'Qt', 'resources')
                if os.path.exists(qt_resources):
                    os.environ['QTWEBENGINE_RESOURCES_PATH'] = qt_resources

                # Set locales path — must point directly at the folder
                # containing the .pak files, which is either
                # translations/qtwebengine_locales (newer PySide6) or
                # translations/ itself (older layouts).
                translations_dir = os.path.join(pyside6_dir, 'Qt', 'translations')
                nested = os.path.join(translations_dir, 'qtwebengine_locales')
                if os.path.isdir(nested):
                    os.environ['QTWEBENGINE_LOCALES_PATH'] = nested
                elif os.path.isdir(translations_dir):
                    os.environ['QTWEBENGINE_LOCALES_PATH'] = translations_dir

                print("🔧 QtWebEngine paths configured for development:")
                print(f"   Process: {process_path}")
            else:
                # Fallback: search within PySide6 directory
                found = _find_file_in_tree(pyside6_dir, process_name)
                if found:
                    os.environ['QTWEBENGINEPROCESS_PATH'] = found
                    print(f"🔧 QtWebEngine process found via search: {found}")
                else:
                    print(f"⚠️ QtWebEngineProcess not found at: {process_path}")
        except ImportError:
            print("⚠️ PySide6 not found, skipping QtWebEngine path setup")

# Call before any Qt imports
setup_qtwebengine_paths()

# CRITICAL: Import Qt patch to fix standardIcon errors
try:
    # import qt_patch
    print("✅ Qt patch loaded")
except ImportError:
    print("⚠️ qt_patch module not found, continuing without it")
    # Apply basic Qt setup inline
    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        print("✅ Basic Qt setup applied")
    except Exception:
        print("⚠️ Could not apply Qt setup")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, qInstallMessageHandler, QtMsgType
from PySide6.QtGui import QIcon

from core.ide_window import PyGameMakerIDE
from utils.config import Config, load_config

# Custom Qt message handler to filter out harmless warnings
def qt_message_handler(mode, context, message):
    """Filter out known harmless Qt warnings"""
    # Suppress known harmless messages
    suppressed_patterns = [
        "CreateFontFaceFromHDC",  # DirectWrite font warnings for legacy Windows fonts
        "MS Sans Serif",          # Legacy Windows font
        "blocklyApi not available",  # Blockly JS init message (not an error)
        "mf_video_encoder",       # Chromium video encoder (not relevant)
        "Set output type failed", # Chromium media foundation error
        "was deprecated in v",    # Blockly internal deprecation warnings (library issue)
    ]

    for pattern in suppressed_patterns:
        if pattern in message:
            return  # Silently ignore

    # Print other messages based on severity
    if mode == QtMsgType.QtWarningMsg:
        print(f"Qt Warning: {message}")
    elif mode == QtMsgType.QtCriticalMsg:
        print(f"Qt Critical: {message}")
    elif mode == QtMsgType.QtFatalMsg:
        print(f"Qt Fatal: {message}")
    # Ignore QtDebugMsg and QtInfoMsg for cleaner output

def create_application():
    """The QApplication itself, plus the user's config loaded (not applied)."""
    # Install custom message handler before creating QApplication
    qInstallMessageHandler(qt_message_handler)

    app = QApplication(sys.argv)

    app.setApplicationName("PyGameMaker")
    app.setApplicationVersion("1.10.0")
    app.setOrganizationName("PyGameMaker")
    app.setOrganizationDomain("pygamemaker.org")

    # Load config first to get preferences
    load_config()
    return app


def setup_application():
    app = create_application()
    configure_application(app)
    return app


def configure_application(app):
    """Apply the saved settings (language, theme, font, icon) to *app*.

    May raise on a damaged config.json -- main() catches that, sets the file
    aside and calls this again with defaults (_start_ide).
    """
    from PySide6.QtGui import QFont

    # A retry after a failed first attempt must not stack translators.
    for old in getattr(app, '_translators', []):
        app.removeTranslator(old)
    app._translators = []

    # Load translations based on config or system locale
    from PySide6.QtCore import QTranslator

    # Get language from config or use system default
    language_config = Config.get('language', 'en')

    print(f"🌐 Language config: {language_config}")

    if language_config and language_config != 'en':
        from core.language_manager import get_language_manager
        lang_mgr = get_language_manager()
        translation_files = lang_mgr._get_translation_files(language_config)

        if translation_files:
            print(f"📁 Found {len(translation_files)} translation file(s) for {language_config}")
            app._translators = []  # Store translators on app to prevent GC
            for tf in translation_files:
                translator = QTranslator()
                if translator.load(str(tf)):
                    app.installTranslator(translator)
                    app._translators.append(translator)
                    print(f"   ✅ Loaded {tf.name}")
                else:
                    print(f"   ⚠️ Failed to load {tf.name}")
            print(f"✅ Loaded and installed translation: {language_config}")
            # Qt's own dialog strings (Save/Discard/Cancel, Yes/No...)
            lang_mgr.install_qt_standard_translators(app, language_config)
        else:
            print(f"ℹ️ No translation files for {language_config}, using English")
    else:
        print("ℹ️ Using English (default)")

    # docs/KID_UI_SIMPLIFICATION_PLAN.md Phase 2.5: an edition can declare
    # its own visual defaults (theme, font size); resolve_startup_visual_
    # overrides returns None for either one the user has already
    # explicitly customized via Preferences, so picking "Junior" never
    # silently overrides a teacher's own choice on a shared machine.
    from config.editions import resolve_startup_visual_overrides
    visual_overrides = resolve_startup_visual_overrides(Config._config_data)

    # Apply theme from config
    from utils.theme_manager import ThemeManager
    appearance_config = Config.get_appearance_config()
    ThemeManager.apply_theme(visual_overrides['theme'] or appearance_config['theme'])

    # Set global font configuration
    font_config = Config.get_font_config()
    app_font = QFont()

    # Use configured font family, or fall back to platform defaults
    if font_config['family']:
        app_font.setFamily(font_config['family'])
    else:
        # Platform-specific defaults
        if sys.platform == "win32":
            app_font.setFamily("Segoe UI")
        elif sys.platform == "darwin":  # macOS
            app_font.setFamily("SF Pro Text")
        else:  # Linux
            app_font.setFamily("Ubuntu")

    # Set font size from config, scaled by the user's "UI Scale" preference
    # (Preferences > Appearance). Qt widget layouts generally size off the
    # application font, so this is the one global hook that makes the
    # 0.5x-2.0x spinner actually do something; it does not independently
    # rescale toolbar icons or hardcoded-pixel dialog layouts.
    from utils.config import resolve_scaled_font_size, resolve_startup_font_size, startup_layout_style
    base_font_size = resolve_startup_font_size(
        Config._config_data, visual_overrides['font_size'], startup_layout_style())
    ui_scale = appearance_config.get('ui_scale', 1.0)
    app_font.setPointSize(resolve_scaled_font_size(base_font_size, ui_scale))

    # Apply font globally
    app.setFont(app_font)

    print(f"✅ Global font configured: {app_font.family()}, {app_font.pointSize()}pt")

    icon_path = Path(__file__).parent / "resources" / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
        # Linux: an executable has no icon of its own; the release build
        # installs a desktop entry + icon for the user (see the module).
        from core.linux_desktop_integration import DESKTOP_ID, integrate
        app.setDesktopFileName(DESKTOP_ID)
        integrate(icon_path)

    return app

def setup_directories():
    """Create the per-user folders. Never fatal: a FILE squatting on one of
    these names used to stop the IDE at every launch (FileExistsError)."""
    app_dir = Path.home() / ".pygamemaker"
    projects_dir = Path.home() / "PyGameMaker Projects"
    for folder in (app_dir, projects_dir):
        try:
            folder.mkdir(exist_ok=True)
        except OSError as e:
            print(f"⚠️ Could not create {folder}: {e}")
    return app_dir, projects_dir


# Startup diagnostics live next to config.json, so a teacher can find them.
STARTUP_ERROR_LOG = Path.home() / ".pygamemaker" / "startup_error.log"
CRASH_LOG = Path.home() / ".pygamemaker" / "crash.log"


def _enable_crash_log():
    """Record native crashes (segfault/abort) to ~/.pygamemaker/crash.log.

    The release build has no console, so a native crash otherwise leaves no
    trace at all. faulthandler only writes when the process actually dies."""
    try:
        import faulthandler
        CRASH_LOG.parent.mkdir(exist_ok=True)
        handle = open(CRASH_LOG, 'a', encoding='utf-8')
        faulthandler.enable(file=handle, all_threads=True)
        globals()['_crash_log_handle'] = handle  # keep the file open
    except Exception:
        pass


def _log_startup_error(note):
    """Append the current exception's traceback to startup_error.log."""
    import traceback
    import datetime
    text = traceback.format_exc()
    print(text)
    try:
        STARTUP_ERROR_LOG.parent.mkdir(exist_ok=True)
        with open(STARTUP_ERROR_LOG, 'a', encoding='utf-8') as f:
            f.write(f"\n=== {datetime.datetime.now().isoformat(timespec='seconds')}"
                    f" -- {note}\n{text}")
    except Exception:
        pass


def _start_ide(app):
    """Apply settings and build the main window, recovering from a damaged
    config.json.

    Real classroom incident 2026-11-18 (Debian 12): after some language
    switching and restarts the IDE closed at once on EVERY launch -- through
    logout, reboot and a fresh download -- until the student's whole account
    was deleted. A wrong-typed entry in ~/.pygamemaker/config.json makes
    configure_application / PyGameMakerIDE() raise (found by starting the
    real IDE against damaged configs: font, appearance, editor,
    recent_projects ...), and nothing ever reset it. Now the first failure
    moves config.json aside (config.json.broken-<timestamp>, kept for
    diagnosis) and tries once more with default settings.
    """
    from events.plugin_loader import ensure_plugins_loaded
    for attempt in (1, 2):
        try:
            configure_application(app)
            setup_directories()
            # Load plugins/extensions BEFORE the IDE is constructed: the action
            # list editor and Blockly build their action lists from ACTION_TYPES
            # at construction time, so anything registered later is invisible.
            # No executor here — the IDE needs the schemas, not the runtime
            # handlers (GameRunner registers those in the game process). See
            # events/plugin_loader.ensure_plugins_loaded.
            ensure_plugins_loaded()
            return PyGameMakerIDE()
        except Exception:
            if attempt == 2:
                _log_startup_error("startup failed again with default settings")
                raise
            _log_startup_error("startup failed; resetting settings")
            moved = Config.quarantine_config_file()
            if moved is None:
                raise
            print(f"⚠️ Settings were damaged; moved to {moved} and "
                  "starting with defaults")


def _show_fatal_startup_error(error):
    """Last resort: never exit without telling anyone (no console in the
    release build). Bilingual because it may appear before any translation
    could be loaded."""
    try:
        from PySide6.QtWidgets import QMessageBox
        if QApplication.instance() is None:
            return
        QMessageBox.critical(
            None, "PyGameMaker",
            "PyGameMaker n'a pas pu démarrer.\n"
            "PyGameMaker could not start.\n\n"
            f"{type(error).__name__}: {error}\n\n"
            f"{STARTUP_ERROR_LOG}")
    except Exception:
        pass


def main():
    _enable_crash_log()
    try:
        app = create_application()

        # One IDE process per machine. Multiple instances of the same
        # project silently corrupt it (each instance's saves write only the
        # asset files IT knows about, so several live instances' saves
        # accumulate into the folder rather than overwriting each other —
        # a real classroom incident, 10+ instances producing a Test Game
        # that was a union of every one of them). Opt out with
        # PYGM_ALLOW_MULTIPLE_INSTANCES=1 or Preferences -> Advanced, for
        # someone who deliberately wants two IDEs open on two different
        # projects.
        guard = None
        from core.single_instance import (
            SingleInstanceGuard, multiple_instances_allowed)
        try:
            allow_multiple = multiple_instances_allowed()
        except Exception:
            allow_multiple = False  # damaged config: _start_ide resets it
        if not allow_multiple:
            guard = SingleInstanceGuard()
            if not guard.is_primary:
                # Another instance is already running and has been asked to
                # raise itself -- exit now, before touching any project.
                sys.exit(0)
            app._single_instance_guard = guard  # keep alive; would GC otherwise
            app.aboutToQuit.connect(guard.close)

        ide = _start_ide(app)
        if guard is not None:
            guard.raise_requested.connect(ide.bring_to_front)
        ide.show()

        # One-time offer to tidy old, unchanged example copies (classroom plan A8). Scheduled
        # here, not in the window's constructor, so tests and the self-test never ask.
        from PySide6.QtCore import QTimer as _QTimer
        _QTimer.singleShot(2500, ide, ide._offer_old_example_cleanup)

        # If translator was installed, trigger retranslation of all widgets
        language_config = Config.get('language', 'en')
        if language_config and language_config != 'en':
            from PySide6.QtCore import QEvent
            from PySide6.QtCore import QTimer

            def retranslate_all():
                """Retranslate all widgets after IDE is fully initialized"""
                import shiboken6
                widgets = app.allWidgets()
                print(f"🔄 Triggering retranslation for {len(widgets)} widgets...")
                for widget in widgets:
                    # Check if widget is still valid (not deleted by C++)
                    try:
                        if shiboken6.isValid(widget):
                            app.sendEvent(widget, QEvent(QEvent.Type.LanguageChange))
                    except RuntimeError:
                        # Widget was deleted during iteration, skip it
                        pass
                print("✅ Retranslation complete")

            # Use QTimer to defer retranslation until after event loop starts
            QTimer.singleShot(0, retranslate_all)

        def save_on_exit():
            """Save configuration on application exit - FIXED"""
            try:
                from utils.config import config_manager
                config_manager.save_config()
                print("💾 Configuration saved on exit")
            except Exception as e:
                print(f"❌ Error saving config on exit: {e}")

        app.aboutToQuit.connect(save_on_exit)

        sys.exit(app.exec())

    except Exception as e:
        print(f"Fatal error: {e}")
        _show_fatal_startup_error(e)
        sys.exit(1)


def _run_self_test():
    """See the _SELF_TEST block at the top. Exits with os._exit: the result is
    printed first, and tearing down QtWebEngine/pygame must not be able to
    turn a good build into a failure (or hang)."""
    code = 1
    result = "PYGM_SELF_TEST_FAILED"
    try:
        from core import __version__
        from events.plugin_loader import ensure_plugins_loaded
        app = create_application()
        configure_application(app)
        ensure_plugins_loaded()
        ide = PyGameMakerIDE()
        app.processEvents()
        ide.close()
        app.processEvents()
        result = f"PYGM_SELF_TEST_OK {__version__}"
        code = 0
    except BaseException as exc:
        import traceback
        traceback.print_exc()
        result = f"PYGM_SELF_TEST_FAILED {type(exc).__name__}: {exc}"
    finally:
        print(result, flush=True)
        if _SELF_TEST_RESULT:
            try:
                with open(_SELF_TEST_RESULT, "w", encoding="utf-8") as fh:
                    fh.write(result + "\n")
            except OSError:
                code = 1
        import shutil
        shutil.rmtree(_SELF_TEST_HOME, ignore_errors=True)
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.flush()
            except Exception:       # None in a windowed build
                pass
        os._exit(code)


if __name__ == "__main__":
    if _SELF_TEST:
        _run_self_test()
    main()
