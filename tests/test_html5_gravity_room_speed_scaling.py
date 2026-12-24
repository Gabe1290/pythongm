"""HTML5 gravity, friction and speed apply once per STEP, unscaled, as on the
desktop -- and the game loop steps room_speed times a second.

History: the loop used to step a fixed 60 times a second, so processMovement
rescaled the position delta AND (after a jump-height bug in the promo game's
platform level) gravity/friction accumulation by room_speed / 60. That fixed
movement but nothing else counted in steps: alarms, Step-event counters and
animation still ran 60/room_speed too fast (twice as fast in a 30-speed room).

Since 2026-12-24 the loop runs room_speed steps a second
(test_html5_fixed_step_loop.py), so each step is a desktop step and every
quantity is applied raw. A jump's peak height is then v^2 / (2 * gravity) per
step on both targets, and its duration in real time is the same too.
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

ENGINE = (REPO_ROOT / "export" / "HTML5" / "templates" / "engine.js").read_text(encoding="utf-8")


def _process_movement_body():
    m = re.search(r"processMovement\(game\) \{(.*?)\n    \}", ENGINE, re.S)
    assert m, "processMovement not found"
    return m.group(1)


def test_movement_is_not_rescaled_by_room_speed():
    body = _process_movement_body()
    assert "roomSpeed" not in body
    assert "roomSpeedFactor" not in ENGINE


def test_gravity_adds_its_full_amount_each_step():
    body = _process_movement_body()
    gravity_block = body[body.index("if (this._gravity !== 0)"):body.index("if (this._friction !== 0)")]
    assert "this._hspeed += this._gravity * Math.cos(gravRad);" in gravity_block
    assert "this._vspeed += -this._gravity * Math.sin(gravRad);" in gravity_block


def test_friction_removes_its_full_amount_each_step():
    body = _process_movement_body()
    friction_block = body[body.index("if (this._friction !== 0)"):]
    friction_block = friction_block[:friction_block.index("// Handle grid-based movement")]
    assert "const friction = this._friction;" in friction_block


def test_position_moves_by_the_full_speed_each_step():
    body = _process_movement_body()
    assert "const newX = this.x + this._hspeed;" in body
    assert "const newY = this.y + this._vspeed;" in body


def test_the_loop_steps_at_the_room_speed_instead():
    loop = ENGINE[ENGINE.index("    gameLoop(frameTime) {"):]
    loop = loop[:loop.index("this._logicStep();")]
    assert "this.currentRoom.roomSpeed" in loop
    assert "const STEP_MS = 1000 / rate;" in loop


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-q"]))
