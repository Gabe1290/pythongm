"""Desktop: the font a draw_text uses is the one active when the action ran, not whatever Set Draw Font ran last in
the event (the same render-time bug halign had). Both targets then draw the same font per command."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")


class _Inst:
    x = 0
    y = 0
    object_name = "t"


def test_each_text_command_keeps_its_own_font():
    from runtime.action_executor import ActionExecutor
    ex, inst = ActionExecutor(game_runner=None), _Inst()
    ex.execute_set_draw_font_action(inst, {"font": "fnt_big"})
    ex.execute_draw_text_action(inst, {"text": "A", "x": 1, "y": 1})
    ex.execute_draw_scaled_text_action(inst, {"text": "B", "x": 1, "y": 1, "xscale": 2, "yscale": 2})
    ex.execute_set_draw_font_action(inst, {"font": ""})
    ex.execute_draw_text_action(inst, {"text": "C", "x": 1, "y": 1})
    assert [c["font"] for c in inst._draw_queue] == ["fnt_big", "fnt_big", None]


def test_the_renderer_uses_the_commands_font_not_the_instances():
    import pygame
    pygame.font.init()
    from runtime.instance import GameInstance
    inst = GameInstance.__new__(GameInstance)
    inst._font_cache = {}
    inst.draw_font = "fnt_small"
    inst.action_executor = type("E", (), {"game_runner": type("R", (), {"project_data": {"assets": {"fonts": {
        "fnt_small": {"font_name": "arial", "size": 10}, "fnt_big": {"font_name": "arial", "size": 40}}}}})()})()
    big = inst._resolve_draw_font({"font": "fnt_big"})
    small = inst._resolve_draw_font({"font": None})       # explicitly no font: the default, not the instance's
    own = inst._resolve_draw_font()                       # no command: the instance's
    assert big.get_height() > own.get_height()
    assert small.get_height() != own.get_height() or small is not own
