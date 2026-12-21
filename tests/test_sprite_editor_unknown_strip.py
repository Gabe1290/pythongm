"""A sprite sheet whose layout word the editor does not know must open with its frames, never blank.

raycast_4's face sprite says "strip", which SpriteEditor did not recognise: it opened as one blank frame, and
saving wrote that blank over the picture.
"""
import json
import os
import shutil
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from conftest import dispose_qt_widget, skip_without_pyside6

pytestmark = skip_without_pyside6
ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module", autouse=True)
def _app():
    from PySide6.QtWidgets import QApplication
    yield QApplication.instance() or QApplication([])


def _pixels(path):
    from PIL import Image
    image = Image.open(path).convert("RGBA")
    return image.size, image.tobytes()


def _editor(folder, name, data):
    from editors.sprite_editor import SpriteEditor
    editor = SpriteEditor(str(folder))
    editor.asset_name = name
    editor.asset_data = dict(data)
    editor.load_data(data)
    return editor


@pytest.fixture
def face(tmp_path):
    src = ROOT / "examples" / "raycast_4"
    data = json.loads((src / "sprites" / "spr_face.json").read_text(encoding="utf-8"))
    (tmp_path / "sprites").mkdir()
    shutil.copy(src / data["file_path"], tmp_path / data["file_path"])
    return tmp_path, data


def test_the_face_opens_with_its_frames_and_saving_keeps_the_picture(face):
    folder, data = face
    assert data["animation_type"] == "strip" and data["frames"] == 4
    before = _pixels(folder / data["file_path"])
    editor = _editor(folder, "spr_face", data)
    try:
        assert editor.frame_timeline.get_frame_count() == 4
        assert editor.frame_timeline.get_frame_size() == (data["frame_width"], data["frame_height"])
        saved = []
        editor.save_requested.connect(lambda _name, d: saved.append(d))
        editor.save()
        assert _pixels(folder / data["file_path"]) == before
        assert saved[0]["animation_type"] == "strip_h" and saved[0]["frames"] == 4
    finally:
        dispose_qt_widget(editor)


@pytest.mark.parametrize("kind", ["strip_h", "strip_v", "grid", "strip", "something_new"])
def test_frames_that_do_not_fit_show_the_whole_picture_not_a_blank(face, kind):
    folder, data = face
    wrong = dict(data, animation_type=kind, frame_width=5000, frame_height=5000)
    editor = _editor(folder, "spr_face", wrong)
    try:
        frame = editor.frame_timeline.get_current_frame()
        assert (frame.width(), frame.height()) == _pixels(folder / data["file_path"])[0]
        assert any(frame.pixelColor(x, y).alpha() for x in range(frame.width()) for y in range(frame.height()))
    finally:
        dispose_qt_widget(editor)
