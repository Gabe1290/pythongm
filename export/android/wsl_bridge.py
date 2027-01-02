#!/usr/bin/env python3
"""
WSL Bridge for Android APK Export on Windows.

Handles detection, path conversion, dependency installation,
and buildozer execution inside Windows Subsystem for Linux.
"""

import subprocess
import re
from typing import Optional, Tuple, List, Callable

from core.logger import get_logger

logger = get_logger(__name__)


class WSLBridge:
    """Manages communication with WSL for running Buildozer on Windows.

    Responsibilities:
    - Detect whether WSL is installed and has a usable Linux distro
    - Convert Windows paths to WSL /mnt/... paths
    - Check and install Linux-side dependencies
    - Execute buildozer inside WSL and stream output back
    """

    # System packages needed inside WSL for buildozer
    APT_PACKAGES = [
        'python3', 'python3-pip', 'python3-venv',
        'openjdk-17-jdk',
        'build-essential', 'autoconf', 'automake', 'libtool',
        'pkg-config', 'cmake', 'zip', 'unzip',
        'python3-dev', 'libffi-dev', 'libssl-dev',
        'git',
    ]

    PIP_PACKAGES = [
        'buildozer',
        'cython<3.0',
    ]

    def __init__(self):
        self._distro_name: Optional[str] = None
        self._wsl_available: Optional[bool] = None

    # ------------------------------------------------------------------
    # Detection
    # ------------------------------------------------------------------

    def is_wsl_available(self) -> bool:
        """Check if WSL is installed and has at least one Linux distro.

        Caches the result for the lifetime of this object.
        """
        if self._wsl_available is not None:
            return self._wsl_available

        try:
            result = subprocess.run(
                ['wsl', '--status'],
                capture_output=True, text=True, timeout=10,
                encoding='utf-8', errors='replace'
            )
            if result.returncode != 0:
                logger.info("WSL not available: wsl --status returned %d",
                            result.returncode)
                self._wsl_available = False
                return False

            distro = self._get_default_distro()
            if distro is None:
                logger.info("WSL installed but no Linux distro found")
                self._wsl_available = False
                return False

            self._distro_name = distro
            self._wsl_available = True
            logger.info("WSL available with distro: %s", distro)
            return True

        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            logger.info("WSL not available: %s", exc)
            self._wsl_available = False
            return False

    def _get_default_distro(self) -> Optional[str]:
        """Return the name of the default WSL distro, or None."""
        try:
            result = subprocess.run(
                ['wsl', '-l', '-q'],
                capture_output=True, timeout=10
            )
            if result.returncode != 0:
                return None

            # wsl -l output is UTF-16LE on Windows
            output = result.stdout.decode('utf-16-le', errors='replace')
            lines = [line.strip().strip('\x00') for line in output.splitlines()]
            lines = [line for line in lines if line]
            return lines[0] if lines else None

        except (FileNotFoundError, subprocess.TimeoutExpired):
            return None

    def get_wsl_info(self) -> dict:
        """Return diagnostic information about the WSL installation."""
        info = {
            'available': False,
            'distro': None,
            'version': None,
            'message': '',
        }

        if not self.is_wsl_available():
            info['message'] = 'WSL is not installed or has no Linux distro.'
            return info

        info['available'] = True
        info['distro'] = self._distro_name

        try:
            result = subprocess.run(
                ['wsl', '-l', '-v'],
                capture_output=True, timeout=10
            )
            output = result.stdout.decode('utf-16-le', errors='replace')
            for line in output.splitlines():
                if self._distro_name and self._distro_name in line:
                    for part in line.split():
                        if part in ('1', '2'):
                            info['version'] = part
                            break
        except (OSError, subprocess.TimeoutExpired):
            # wsl.exe missing/not on PATH, or the listing timed out.
            # Leave info['version'] empty; we still report the distro name.
            pass

        info['message'] = 'WSL {} with {}'.format(
            info['version'] or '?', info['distro'])
        return info

    # ------------------------------------------------------------------
    # Path Conversion
    # ------------------------------------------------------------------

    def windows_to_wsl_path(self, windows_path: str) -> str:
        """Convert a Windows path to a WSL ``/mnt/...`` path.

        Uses ``wslpath`` inside WSL with a regex fallback.
        """
        # Try wslpath first (most reliable)
        try:
            result = subprocess.run(
                ['wsl', 'wslpath', '-u', windows_path],
                capture_output=True, text=True, timeout=5,
                encoding='utf-8', errors='replace'
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # Fallback: manual conversion  C:\foo -> /mnt/c/foo
        path = windows_path.replace('\\', '/')
        match = re.match(r'^([A-Za-z]):(.*)', path)
        if match:
            drive = match.group(1).lower()
            rest = match.group(2)
            return '/mnt/{}{}'.format(drive, rest)

        return path

    # ------------------------------------------------------------------
    # Dependency Checking and Installation
    # ------------------------------------------------------------------

    def check_dependencies(self) -> Tuple[bool, List[str]]:
        """Check if all required dependencies are installed in WSL.

        Returns ``(all_ok, list_of_missing_items)``.
        """
        missing: List[str] = []

        for cmd in ['python3', 'pip3', 'java', 'autoconf', 'cmake',
                    'zip', 'unzip', 'git']:
            if not self._wsl_command_exists(cmd):
                missing.append(cmd)

        for pkg in ['buildozer', 'cython']:
            if not self._wsl_pip_package_installed(pkg):
                missing.append('pip:{}'.format(pkg))

        return (len(missing) == 0, missing)

    def _wsl_command_exists(self, command: str) -> bool:
        try:
            result = subprocess.run(
                ['wsl', 'which', command],
                capture_output=True, timeout=10
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def _wsl_pip_package_installed(self, package: str) -> bool:
        try:
            result = subprocess.run(
                ['wsl', 'python3', '-c',
                 'import {}; print("ok")'.format(package)],
                capture_output=True, text=True, timeout=10,
                encoding='utf-8', errors='replace'
            )
            return result.returncode == 0 and 'ok' in result.stdout
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def install_dependencies(
        self, progress_callback: Optional[Callable[[str], None]] = None
    ) -> Tuple[bool, str]:
        """Install all required dependencies inside WSL.

        Returns ``(success, message)``.
        """
        def _report(msg: str):
            logger.info(msg)
            if progress_callback:
                progress_callback(msg)

        try:
            # Use 'wsl -u root' instead of 'wsl sudo' to avoid
            # password prompts that would block the subprocess.
            # apt update
            _report("Updating package lists in WSL...")
            result = subprocess.run(
                ['wsl', '-u', 'root', 'apt-get', 'update', '-y'],
                capture_output=True, text=True, timeout=300,
                encoding='utf-8', errors='replace'
            )
            if result.returncode != 0:
                return (False,
                        "Failed to update apt packages:\n{}".format(
                            (result.stderr or 'unknown error')[-500:]))

            # apt install — openjdk-17-jdk is large, allow plenty of time
            _report("Installing system packages in WSL "
                    "(Java JDK + build tools, this may take a while)...")
            cmd = ['wsl', '-u', 'root', 'apt-get', 'install', '-y'] + self.APT_PACKAGES
            result = subprocess.run(
                cmd,
                capture_output=True, text=True, timeout=1800,
                encoding='utf-8', errors='replace'
            )
            if result.returncode != 0:
                return (False,
                        "Failed to install system packages:\n{}".format(
                            (result.stderr or 'unknown error')[-500:]))

            # pip install — use --break-system-packages for Ubuntu 24.04+
            # which enforces PEP 668 (externally-managed-environment).
            # Run via 'bash -c' so that version specs like 'cython<3.0'
            # are not misinterpreted as shell redirections.
            _report("Installing Python packages in WSL...")
            for pkg in self.PIP_PACKAGES:
                pip_cmd = "pip3 install --user --break-system-packages '{}'".format(pkg)
                result = subprocess.run(
                    ['wsl', 'bash', '-c', pip_cmd],
                    capture_output=True, text=True, timeout=300,
                    encoding='utf-8', errors='replace'
                )
                if result.returncode != 0:
                    return (False,
                            "Failed to install pip package '{}':\n{}".format(
                                pkg, (result.stderr or 'unknown error')[-500:]))

            _report("All WSL dependencies installed successfully.")
            return (True, "Dependencies installed successfully")

        except subprocess.TimeoutExpired as exc:
            return (False,
                    "Installation timed out.\n"
                    "Step: {}\n\n"
                    "This usually means a large package (like Java JDK) is "
                    "being downloaded.\n"
                    "You can try installing manually in WSL to see "
                    "progress.".format(exc.cmd))
        except Exception as exc:
            return (False, "Installation error: {}".format(exc))

    # ------------------------------------------------------------------
    # Buildozer Execution
    # ------------------------------------------------------------------

    @staticmethod
    def _project_build_key(project_name) -> str:
        """Sanitize a project name into a WSL build-directory key."""
        import re
        key = re.sub(r'[^a-z0-9_]+', '_', str(project_name or '').lower()).strip('_')
        return key or 'project'

    @staticmethod
    def _bash_single_quote(value) -> str:
        """Safely single-quote a value for embedding in a bash script.

        Standard POSIX trick: close the quote, emit an escaped literal
        quote, reopen the quote -- '\\'' -- since a single-quoted string
        can't contain an escaped single quote itself. Used for keystore
        passwords/paths, which are untrusted-ish user input reaching a
        generated shell script (docs/EXPORT_POLISH_PLAN.md (deleted) item 3).
        """
        return "'" + str(value).replace("'", "'\\''") + "'"

    def _build_script_text(self, wsl_src: str, project_key: str,
                           build_type: str = "debug",
                           keystore_wsl_path=None,
                           keystore_password=None,
                           key_alias=None,
                           key_password=None) -> str:
        """Compose the bash script that runs buildozer inside WSL.

        The build runs in a PERSISTENT per-project directory
        (``~/pygm_builds/<key>``) rather than a fresh mktemp dir: the
        python-for-android compile inside ``.buildozer/`` takes 40+
        minutes from scratch, so a throwaway dir made every retry pay the
        full first-build cost again (and made the exporter's timeout
        unbeatable on slower machines). Only the game sources, spec, and
        previous ``bin/`` output are refreshed each run — ``.buildozer/``
        and ``.gradle/`` caches survive, so retries are incremental.

        The path must contain NO hidden (dot-prefixed) component:
        buildozer's ``_copy_application_sources`` skips any walk root
        whose ABSOLUTE path has a component starting with '.', so a build
        under e.g. ``~/.pygm/`` silently copies zero sources into the app
        dir and p4a fails with "No main.py found in your app directory".

        For a release build with keystore info, the P4A_RELEASE_* env vars
        (python-for-android's own established signing mechanism) are
        exported inside the script text itself -- a Python-side
        ``subprocess`` ``env=`` kwarg does NOT propagate across the
        ``wsl.exe`` process boundary, since WSL invocation is a separate
        process, not a child inheriting the caller's environment.
        """
        env_lines = ""
        if build_type == "release" and keystore_wsl_path:
            env_lines = (
                "export P4A_RELEASE_KEYSTORE={ks}\n"
                "export P4A_RELEASE_KEYSTORE_PASSWD={ksp}\n"
                "export P4A_RELEASE_KEYALIAS={alias}\n"
                "export P4A_RELEASE_KEYALIAS_PASSWD={aliaspw}\n"
            ).format(
                ks=self._bash_single_quote(keystore_wsl_path),
                ksp=self._bash_single_quote(keystore_password or ""),
                alias=self._bash_single_quote(key_alias or ""),
                aliaspw=self._bash_single_quote(key_password or ""),
            )
        return (
            '#!/bin/bash\n'
            'set -e\n'
            # Self-delete on ANY exit (success, failure, or `set -e` abort).
            # The old trailing `rm -f "$0"` ran only on success, so `set -e`
            # aborting on a buildozer failure leaked this run script in /tmp
            # on every failed build (KA-L3).
            'trap \'rm -f "$0"\' EXIT\n'
            'BUILD_DIR="$HOME/pygm_builds/{key}"\n'
            'mkdir -p "$BUILD_DIR"\n'
            'echo "Build directory: $BUILD_DIR"\n'
            '# Refresh game sources + spec; keep .buildozer/.gradle caches.\n'
            '# bin/ is cleared so a stale APK from an older build can never\n'
            '# be copied back as if this build produced it.\n'
            'rm -rf "$BUILD_DIR/game" "$BUILD_DIR/bin"\n'
            'cp -r "{src}"/* "$BUILD_DIR"/\n'
            'cd "$BUILD_DIR"\n'
            'export PATH="$HOME/.local/bin:$PATH"\n'
            'export PIP_BREAK_SYSTEM_PACKAGES=1\n'
            '\n'
            '# Ensure build-tools 33.0.2 is installed (has standalone aidl).\n'
            '# Newer build-tools (34+) removed aidl which breaks buildozer.\n'
            'SDK_ROOT="$HOME/.buildozer/android/platform/android-sdk"\n'
            'if [ ! -f "$SDK_ROOT/build-tools/33.0.2/aidl" ]; then\n'
            '    echo "Installing Android build-tools 33.0.2..."\n'
            '    SDKMGR=$(find "$SDK_ROOT" -name sdkmanager 2>/dev/null | head -1)\n'
            '    if [ -n "$SDKMGR" ]; then\n'
            '        yes | "$SDKMGR" --sdk_root="$SDK_ROOT" '
            '"build-tools;33.0.2" > /dev/null 2>&1 || true\n'
            '    fi\n'
            'fi\n'
            '\n'
            # Capture buildozer's exit without letting `set -e` abort first,
            # so the artifact copy-back still runs on success and the real
            # exit code propagates. (The EXIT trap deletes this script
            # regardless.)
            '{env_lines}'
            'python3 -m buildozer android {build_type} && EXIT_CODE=0 || EXIT_CODE=$?\n'
            'mkdir -p "{src}/bin"\n'
            'cp "$BUILD_DIR"/bin/*.apk "{src}/bin/" 2>/dev/null || true\n'
            'cp "$BUILD_DIR"/bin/*.aab "{src}/bin/" 2>/dev/null || true\n'
            'exit $EXIT_CODE\n'
        ).format(src=wsl_src, key=project_key, build_type=build_type,
                 env_lines=env_lines)

    def run_buildozer(self, build_dir_windows: str,
                      project_name=None,
                      build_type: str = "debug",
                      keystore_path=None,
                      keystore_password=None,
                      key_alias=None,
                      key_password=None) -> subprocess.Popen:
        """Launch buildozer inside WSL as a streaming subprocess.

        Copies the game files from the Windows temp directory into a
        persistent per-project directory on WSL's native filesystem
        (``~/pygm_builds/<project>``), runs buildozer there, and
        copies the APK back.  Building on the native Linux filesystem
        avoids ``/mnt/c/`` I/O slowness and path-resolution issues that
        can prevent SDK tools like ``aidl`` from working; keeping the
        directory persistent preserves the python-for-android and gradle
        caches so rebuilds take minutes instead of the full first-build
        compile.

        The build script is written to a file inside WSL because:
        - ``wsl bash -c`` strips ``$`` variable references
        - Piping via stdin produces Windows ``\\r\\n`` line endings

        ``build_type`` is "debug" (the default) or "release". A release
        build needs ``keystore_path`` (a Windows-side path to the .keystore
        file, translated to its WSL equivalent here the same way the build
        directory itself is), ``keystore_password``, ``key_alias`` and
        ``key_password`` -- passed through to python-for-android's own
        P4A_RELEASE_* signing mechanism. Without them a "release" build
        proceeds unsigned (buildozer's own default), matching how a caller
        that never asked for signing gets ordinary debug-shaped behavior.

        Returns a :class:`subprocess.Popen` with ``stdout`` piped.
        """
        wsl_src = self.windows_to_wsl_path(build_dir_windows)
        project_key = self._project_build_key(project_name)
        keystore_wsl_path = (
            self.windows_to_wsl_path(keystore_path) if keystore_path else None)
        build_script = self._build_script_text(
            wsl_src, project_key, build_type=build_type,
            keystore_wsl_path=keystore_wsl_path,
            keystore_password=keystore_password,
            key_alias=key_alias, key_password=key_password)

        # Write the script to a file inside WSL with Unix line endings.
        # Use binary mode (no text=True) so Python won't convert \n to \r\n.
        # Generate a unique per-build path *inside WSL* via mktemp so concurrent
        # builds don't clobber each other and tee can't follow a pre-planted
        # symlink at a predictable name. The script rm's itself when done.
        # Fail loudly if staging fails, instead of silently proceeding with
        # an empty/predictable script (KA-L5): a full or read-only WSL /tmp
        # otherwise gave buildozer "exited with code 1" and an empty log,
        # with no hint that script staging was the real problem.
        mktemp = subprocess.run(
            ['wsl', 'mktemp', '/tmp/pygm_buildozer_run.XXXXXX.sh'],
            capture_output=True,
            text=True,
            timeout=10,
        )
        script_path = mktemp.stdout.strip()
        if mktemp.returncode != 0 or not script_path:
            raise RuntimeError(
                "Could not stage the WSL build script (mktemp failed — is "
                "WSL /tmp full or read-only?).\n"
                f"{(mktemp.stderr or '').strip()}")
        tee = subprocess.run(
            ['wsl', 'tee', script_path],
            input=build_script.encode('utf-8'),
            capture_output=True,
            timeout=10,
        )
        if tee.returncode != 0:
            raise RuntimeError(
                "Could not write the WSL build script.\n"
                f"{(tee.stderr or b'').decode('utf-8', 'replace').strip()}")
        subprocess.run(
            ['wsl', 'chmod', '+x', script_path],
            capture_output=True,
            timeout=5,
        )

        logger.info("Running buildozer in WSL (native filesystem):")
        logger.info("  Windows dir: %s", build_dir_windows)
        logger.info("  WSL source:  %s", wsl_src)
        logger.info("  Build dir:   ~/pygm_builds/%s (persistent)", project_key)

        process = subprocess.Popen(
            ['wsl', 'bash', script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            encoding='utf-8',
            errors='replace',
        )
        return process
