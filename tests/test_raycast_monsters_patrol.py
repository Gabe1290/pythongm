"""The raycast samples' monsters must actually patrol.

The monster sprite is 32x32 and the thin edge-walls sit on the 32 px cell
borders, so a monster whose collision box fills its sprite rubs the next wall
segment of its own corridor and is "blocked" every frame -- found by hand in the
exported raycast_3 (monsters standing still); on desktop most of them were stuck
too. The sprite now carries a 16x16 collision box centred in the cell.

Runs the real GameRunner loop and asserts that EVERY monster travelled.
"""
import json
from pathlib import Path

import pygame
import pytest

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ("raycast_2", "raycast_3", "raycast_4", "raycast_5")
FRAMES = 150
MIN_TRAVEL = 16          # pixels, along the whole run


@pytest.mark.parametrize("sample", SAMPLES)
def test_monster_sprite_has_a_corridor_sized_collision_box(sample):
    for rel in (f"examples/{sample}/sprites/spr_monster.json", f"examples/{sample}/project.json"):
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        spr = data if "bbox_left" in data or "name" in data and rel.endswith("spr_monster.json") \
            else data["assets"]["sprites"]["spr_monster"]
        box = (spr["bbox_left"], spr["bbox_top"], spr["bbox_right"], spr["bbox_bottom"])
        assert box == (8, 8, 24, 24), (rel, box)


@pytest.mark.parametrize("sample", SAMPLES)
def test_every_monster_travels(sample):
    from runtime.game_runner import GameRunner

    runner = GameRunner(str(ROOT / "examples" / sample / "project.json"))
    runner.language = "en"
    runner.show_message_dialog = lambda *a, **k: None
    runner.process_pending_messages = lambda *a, **k: None
    state = {"f": 0, "start": None, "path": {}}

    def monsters():
        return [i for i in runner.current_room.instances if i.object_name == "obj_monster"]

    class _Clock:
        def tick(self, fps=0):
            state["f"] += 1
            for m in monsters():
                key = id(m)
                x, y = m.x, m.y
                if key not in state["path"]:
                    state["path"][key] = [x, y, x, y]
                p = state["path"][key]
                p[0], p[1] = min(p[0], x), min(p[1], y)
                p[2], p[3] = max(p[2], x), max(p[3], y)
            if state["f"] >= FRAMES:
                runner.running = False
            return 0

        def get_fps(self):
            return 30.0

    real = pygame.time.Clock
    pygame.time.Clock = _Clock
    try:
        runner.run()
    finally:
        pygame.time.Clock = real

    assert state["path"], f"{sample}: no monsters in the first room"
    for key, (x0, y0, x1, y1) in state["path"].items():
        travel = max(x1 - x0, y1 - y0)
        assert travel >= MIN_TRAVEL, f"{sample}: a monster stayed put (travel {travel}px)"
