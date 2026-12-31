"""Kivy export: a Font asset sets the size and style of the text a game draws (fonts audit follow-up).

set_draw_font resolves the asset at export time to (size, bold, italic) -- Kivy cannot load an installed family by
name -- and every text command carries the style that was active when it was queued."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from export.Kivy.code_generator import ActionCodeGenerator  # noqa: E402


def _gen(action_type, params):
    g = ActionCodeGenerator(base_indent=2)
    g.process_action({"action_type": action_type, "parameters": params}, "draw")
    src = g.get_code()
    compile("class _C:\n    def m(self, other=None):\n" + src + "\n", "<gen>", "exec")
    return src


def test_set_draw_font_resolves_the_asset(monkeypatch):
    monkeypatch.setattr(ActionCodeGenerator, "font_styles", {"fnt_big": (40, True, False)})
    assert "self.draw_font_style = (40, True, False)" in _gen("set_draw_font", {"font": "fnt_big"})
    assert "self.draw_font_style = None" in _gen("set_draw_font", {"font": ""})
    assert "self.draw_font_style = None" in _gen("set_draw_font", {"font": "nope"})


def test_every_text_command_carries_the_active_style():
    for action, params in (("draw_text", {"text": "a", "x": 1, "y": 1}), ("draw_score", {}),
                           ("draw_variable", {"variable": "score", "x": 1, "y": 1}),
                           ("draw_scaled_text", {"text": "a", "x": 1, "y": 1, "xscale": 2, "yscale": 2})):
        assert "font=getattr(self, 'draw_font_style', None)" in _gen(action, params), action


def test_the_exporter_builds_the_table_and_the_renderer_uses_it(tmp_path):
    from export.Kivy.kivy_exporter import KivyExporter
    KivyExporter({"assets": {"fonts": {"f": {"size": 30, "bold": True, "italic": False}}}}, tmp_path, tmp_path / "o")
    assert ActionCodeGenerator.font_styles == {"f": (30, True, False)}
    src = (REPO_ROOT / "export" / "Kivy" / "kivy_exporter.py").read_text(encoding="utf-8")
    assert "CoreLabel(text=str(cmd.get('text', '')), font_size=max(1, int(style[0]))," in src
