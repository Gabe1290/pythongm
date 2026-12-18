"""A fresh project has no room and new rooms are 640 x 480 (docs/CLASSROOM_PROJECTS_PLAN.md, part B)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6


def _pm():
    with patch('pygame.mixer.init'):
        from core.asset_manager import AssetManager
        from core.project_manager import ProjectManager
        pm = ProjectManager(asset_manager=AssetManager())
        pm.auto_save_timer = MagicMock()
        return pm


def test_a_new_project_has_no_room_and_a_640_by_480_window(tmp_path):
    pm = _pm()
    assert pm.create_new_project("p", tmp_path)
    data = pm.current_project_data
    assert data["assets"]["rooms"] == {}
    assert (data["settings"]["window_width"], data["settings"]["window_height"]) == (640, 480)


def test_a_new_room_is_640_by_480(tmp_path):
    pm = _pm()
    pm.create_new_project("p", tmp_path)
    room = pm.asset_manager.create_asset("room_a", "rooms")
    assert (room["width"], room["height"]) == (640, 480)


def test_the_room_editor_defaults_are_640_by_480():
    from core.room_defaults import DEFAULT_ROOM_HEIGHT, DEFAULT_ROOM_WIDTH
    assert (DEFAULT_ROOM_WIDTH, DEFAULT_ROOM_HEIGHT) == (640, 480)
    src = (Path(__file__).resolve().parent.parent / "editors/room_editor/__init__.py").read_text(encoding="utf-8")
    assert "'width': DEFAULT_ROOM_WIDTH" in src and "'height': DEFAULT_ROOM_HEIGHT" in src


def test_end_rooms_move_after_the_students_rooms():
    from core.room_defaults import end_rooms_last
    rooms = {"room_gameover": {"end_room": True}, "room_a": {}, "room_b": {}}
    assert list(end_rooms_last(rooms)) == ["room_a", "room_b", "room_gameover"]
    plain = {"x": {}, "y": {}}
    assert end_rooms_last(plain) is plain


def test_the_game_over_template_never_starts_the_game(tmp_path):
    pm = _pm()
    assert pm.create_new_project("p", tmp_path, template="gameover")
    rooms = pm.current_project_data["assets"]["rooms"]
    assert list(rooms) == ["room_gameover"] and rooms["room_gameover"]["end_room"]
    assert (rooms["room_gameover"]["width"], rooms["room_gameover"]["height"]) == (640, 480)
    # the student's first room is created after the template's...
    assert pm.asset_manager.create_asset("room_main", "rooms")
    pm.save_project()
    saved = json.loads((tmp_path / "p" / "project.json").read_text(encoding="utf-8"))
    assert list(saved["assets"]["rooms"]) == ["room_main", "room_gameover"]


def test_find_starting_room_skips_end_rooms():
    from runtime.game_runner import GameRunner
    runner = GameRunner.__new__(GameRunner)
    runner.rooms = {"room_gameover": object(), "room_main": object()}
    runner.project_data = {"assets": {"rooms": {"room_gameover": {"end_room": True}, "room_main": {}}}}
    assert runner.find_starting_room() == "room_main"
    runner.rooms = {"room_gameover": object()}
    assert runner.find_starting_room() == "room_gameover"


def test_play_and_export_ask_for_a_room_first():
    from core.ide._test_game import TestGameMixin
    no_room = SimpleNamespace(project_manager=SimpleNamespace(current_project_data={"assets": {"rooms": {}}}))
    with_room = SimpleNamespace(project_manager=SimpleNamespace(
        current_project_data={"assets": {"rooms": {"r": {}}}}))
    assert TestGameMixin._project_has_a_room(no_room) is False
    assert TestGameMixin._project_has_a_room(with_room) is True
    shown = []
    no_room.tr = lambda s: s
    with patch('core.ide._test_game.QMessageBox') as box:
        box.information.side_effect = lambda *a: shown.append(a[1])
        no_room._project_has_a_room = lambda: TestGameMixin._project_has_a_room(no_room)
        assert TestGameMixin._require_a_room(no_room) is False
    assert shown == ["Create a room first"]
