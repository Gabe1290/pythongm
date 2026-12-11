"""The asset-type editors for sounds, backgrounds and fonts
(editors/sound_editor.py, editors/background_editor/, editors/font_editor.py) — closes the TODO.md "Generic
asset-type editor fallback" item for sounds/backgrounds/fonts, the three
asset types core/ide_window.py's on_asset_double_clicked previously fell
through to "No editor registered for asset type ..." for.

Same round-trip / no-dirty-on-load pattern as TestScriptEditor in
tests/test_widgets.py, which these editors deliberately mirror in design
(a thin form over BaseEditor, not a re-import surface).
"""
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
from conftest import skip_without_pyside6

pytestmark = skip_without_pyside6


class TestSoundEditor:
    def test_load_get_round_trip(self, qtbot):
        from editors.sound_editor import SoundEditor
        editor = SoundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "snd_swap"
        editor.load_data({
            "file_path": "sounds/snd_swap.wav",
            "volume": 0.6,
            "loop": True,
            "length": 0.42,
            "imported": True,
        })
        out = editor.get_data()
        assert out["asset_type"] == "sound"
        assert out["name"] == "snd_swap"
        assert out["volume"] == 0.6
        assert out["loop"] is True
        # Untouched fields (file_path, length, imported) round-trip verbatim.
        assert out["file_path"] == "sounds/snd_swap.wav"
        assert out["length"] == 0.42
        assert out["imported"] is True

    def test_defaults_for_minimal_template(self, qtbot):
        """A brand-new asset created via the tree's generic
        create_asset_data_template has no volume/loop keys at all —
        the editor must not crash and must save sane defaults."""
        from editors.sound_editor import SoundEditor
        editor = SoundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "snd_new"
        editor.load_data({"name": "snd_new", "asset_type": "sound", "imported": False})
        out = editor.get_data()
        assert out["volume"] == 1.0
        assert out["loop"] is False

    def test_load_does_not_mark_dirty(self, qtbot):
        from editors.sound_editor import SoundEditor
        editor = SoundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "x"
        editor.load_data({"file_path": "sounds/x.wav", "volume": 1.0, "loop": False})
        assert editor.is_modified is False

    def test_field_edit_marks_dirty(self, qtbot):
        from editors.sound_editor import SoundEditor
        editor = SoundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "x"
        editor.load_data({"file_path": "sounds/x.wav", "volume": 1.0, "loop": False})
        editor.volume_spin.setValue(0.3)
        assert editor.is_modified is True


class TestBackgroundEditor:
    """The background editor is a paint editor (docs/BACKGROUND_EDITOR_PLAN.md);
    these pin its BaseEditor contract. Drawing and saving are covered in
    tests/test_background_editor_canvas.py."""

    def test_load_get_round_trip(self, qtbot):
        from editors.background_editor import BackgroundEditor
        editor = BackgroundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "bg_main"
        editor.load_data({
            "file_path": "backgrounds/bg_main.png",
            "width": 800,
            "height": 600,
            "tile_horizontal": True,
            "tile_vertical": False,
            "use_as_tileset": True,
            "tile_width": 32, "tile_height": 24,
            "h_sep": 1, "v_sep": 2, "h_offset": 3, "v_offset": 4,
            "imported": True,
        })
        out = editor.get_data()
        assert out["asset_type"] == "background"
        assert out["name"] == "bg_main"
        assert out["tile_horizontal"] is True
        assert out["tile_vertical"] is False
        assert out["width"] == 800 and out["height"] == 600
        assert out["use_as_tileset"] is True
        assert (out["tile_width"], out["tile_height"], out["h_sep"],
                out["v_sep"], out["h_offset"], out["v_offset"]) == (
                    32, 24, 1, 2, 3, 4)
        # Fields the editor doesn't show round-trip verbatim.
        assert out["file_path"] == "backgrounds/bg_main.png"
        assert out["imported"] is True

    def test_defaults_for_minimal_template(self, qtbot):
        """No keys at all: blank 1024x768 canvas, every setting off/default."""
        from editors.background_editor import BackgroundEditor
        editor = BackgroundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "bg_new"
        editor.load_data({"name": "bg_new", "asset_type": "background"})
        out = editor.get_data()
        assert out["tile_horizontal"] is False
        assert out["tile_vertical"] is False
        assert (out["width"], out["height"]) == (1024, 768)
        assert editor.use_as_tileset_check.isChecked() is False
        assert editor.tile_w_spin.value() == 16
        assert editor.tile_h_spin.value() == 16
        assert editor.canvas.get_tile_grid_overlay() is None

    def test_missing_image_file_gives_blank_canvas(self, qtbot):
        """A missing file must not raise: the canvas starts blank and
        transparent at the stored size, ready to be drawn on."""
        from PySide6.QtGui import QColor
        from editors.background_editor import BackgroundEditor
        editor = BackgroundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "bg_missing"
        editor.load_data({"file_path": "backgrounds/does_not_exist.png",
                          "width": 64, "height": 48})
        image = editor.canvas.get_image()
        assert (image.width(), image.height()) == (64, 48)
        assert image.pixelColor(0, 0) == QColor(0, 0, 0, 0)
        assert image.pixelColor(63, 47).alpha() == 0

    def test_untouched_tileset_fields_keep_stored_values(self, qtbot):
        """An old project's tile_width 0 shows as 16 (the spin box minimum
        is 1) but is not rewritten until the user edits the grid -- the
        Tile Palette's rule."""
        from editors.background_editor import BackgroundEditor
        editor = BackgroundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "bg_old"
        editor.load_data({"width": 8, "height": 8,
                          "tile_width": 0, "tile_height": 0})
        assert editor.tile_w_spin.value() == 16
        out = editor.get_data()
        assert out["tile_width"] == 0 and out["tile_height"] == 0
        assert "use_as_tileset" not in out

        editor.h_sep_spin.setValue(1)
        out = editor.get_data()
        assert (out["tile_width"], out["h_sep"]) == (16, 1)
        assert out["use_as_tileset"] is False

    def test_load_does_not_mark_dirty(self, qtbot):
        from editors.background_editor import BackgroundEditor
        editor = BackgroundEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "x"
        editor.load_data({"file_path": "backgrounds/x.png",
                          "use_as_tileset": True, "tile_horizontal": True})
        assert editor.is_modified is False

    def test_field_edits_mark_dirty(self, qtbot):
        from editors.background_editor import BackgroundEditor
        for change in (lambda e: e.tile_v_check.setChecked(True),
                       lambda e: e.use_as_tileset_check.setChecked(True),
                       lambda e: e.v_offset_spin.setValue(5)):
            editor = BackgroundEditor()
            qtbot.addWidget(editor)
            editor.asset_name = "x"
            editor.load_data({"width": 8, "height": 8})
            change(editor)
            assert editor.is_modified is True


class TestFontEditor:
    def test_load_get_round_trip(self, qtbot):
        from editors.font_editor import FontEditor
        editor = FontEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "fnt_title"
        editor.load_data({
            "font_name": "Consolas",
            "size": 24,
            "bold": True,
            "italic": False,
            "charset": "ascii",
        })
        out = editor.get_data()
        assert out["asset_type"] == "font"
        assert out["name"] == "fnt_title"
        assert out["font_name"] == "Consolas"
        assert out["size"] == 24
        assert out["bold"] is True
        assert out["italic"] is False
        assert out["charset"] == "ascii"  # preserved verbatim, no widget for it

    def test_defaults_for_minimal_template(self, qtbot):
        from editors.font_editor import FontEditor
        editor = FontEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "fnt_new"
        editor.load_data({"name": "fnt_new", "asset_type": "font"})
        out = editor.get_data()
        assert out["font_name"] == "Arial"
        assert out["size"] == 12
        assert out["bold"] is False
        assert out["charset"] == "ascii"

    def test_load_does_not_mark_dirty(self, qtbot):
        from editors.font_editor import FontEditor
        editor = FontEditor()
        qtbot.addWidget(editor)
        editor.asset_name = "x"
        editor.load_data({"font_name": "Arial", "size": 12})
        assert editor.is_modified is False


class TestAssetEditorDispatchWiring:
    """on_asset_double_clicked / _canonical_category (now core/ide/_assets.py
    and core/ide/_editor_lifecycle.py, docs/POST_1_0_REFACTOR.md File 2) —
    that the three new asset types are actually wired into the single-source
    ASSET_TYPE_REGISTRY dispatch (see tests/test_asset_type_registry.py),
    not just that the editor classes exist in isolation."""

    def test_double_click_dispatch_covers_new_types(self):
        # on_asset_double_clicked dispatches through the single-source
        # ASSET_TYPE_REGISTRY (widgets/asset_tree/asset_utils.py) now, not a
        # hand-kept if/elif chain -- see tests/test_asset_type_registry.py
        # for the full dispatch-through-getattr behavioural proof. This test
        # keeps its original, narrower scope: sound/background/font
        # specifically are registered at all, and point at the right method.
        from widgets.asset_tree.asset_utils import ASSET_TYPE_REGISTRY
        assert ASSET_TYPE_REGISTRY["sounds"]["editor_method"] == "open_sound_editor"
        assert ASSET_TYPE_REGISTRY["backgrounds"]["editor_method"] == "open_background_editor"
        assert ASSET_TYPE_REGISTRY["fonts"]["editor_method"] == "open_font_editor"

    def test_canonical_category_maps_singular_forms(self):
        """Without this, renaming an open sound/background/font asset would
        compute a mismatched editor key ('sound:x' vs the registered
        'sounds:x') and silently fail to update the open tab.

        _canonical_category is now derived from ASSET_TYPE_REGISTRY (see
        core/ide/_editor_lifecycle.py) rather than its own hand-kept dict --
        checking the registry's singular fields is the direct, current form
        of the same assertion."""
        from widgets.asset_tree.asset_utils import ASSET_TYPE_REGISTRY
        assert ASSET_TYPE_REGISTRY["sounds"]["singular"] == "sound"
        assert ASSET_TYPE_REGISTRY["backgrounds"]["singular"] == "background"
        assert ASSET_TYPE_REGISTRY["fonts"]["singular"] == "font"
