"""A new script runs as it is (found 2026-12-29).

The runtime runs every script as Python: execute_script exec()s its ``code`` and ignores ``language``.
A new script used to start as ``// Script code goes here`` with language "gml", so a game stopped with a
SyntaxError the moment an unedited new script ran. Both ways the IDE makes a script are checked.
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6


def _runs_as_python(script):
    assert script["language"] == "python"
    exec(compile(script["code"], "<new script>", "exec"), {"__builtins__": {}})


def test_the_create_menu_makes_a_script_python_can_run():
    with patch('pygame.mixer.init'):
        from core.asset_manager import AssetManager
        script = AssetManager().create_asset('scr_new', 'scripts')
    _runs_as_python(script)


def test_a_script_made_through_update_asset_runs_too(tmp_path):
    with patch('pygame.mixer.init'):
        from core.asset_manager import AssetManager
        from core.project_manager import ProjectManager
        pm = ProjectManager(asset_manager=AssetManager())
        pm.auto_save_timer = MagicMock()
    assert pm.create_new_project("proj", tmp_path) is True
    assert pm.update_asset('scripts', 'scr_new', {}) is True
    _runs_as_python(pm.asset_manager.get_asset('scripts', 'scr_new'))
