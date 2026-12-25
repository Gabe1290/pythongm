#!/usr/bin/env python3
"""Mouse events on the desktop runtime (GameMaker semantics, 2026-12-24).

History: the IDE's mouse picker writes flat keys (f"mouse_{button}_{event_type}",
e.g. 'mouse_left_press') and the GMK importer its own ('mouse_left_button' = held,
'mouse_global_left_press'...). Until audit H11 none of them ran; after it, the
button events ran for a click ANYWHERE, Mouse Enter ran on every movement, and
wheel / global / leave / hover / double click / drag never ran (TODO.md
2026-12-24). Now:

- button press / release / held: only while the cursor is over the instance
  (its sprite's collision box); the Global versions anywhere;
- an instance with no sprite is never under the cursor;
- enter / leave / hover / no button are checked every step;
- wheel and move run anywhere; double click and drag start over the instance.
"""

import types
from unittest.mock import MagicMock, patch

import pytest

from conftest import skip_without_pygame

pytestmark = skip_without_pygame


def _runner():
    with patch('runtime.game_runner.pygame'):
        with patch('runtime.game_runner.load_all_plugins'):
            from runtime.game_runner import GameRunner
            r = GameRunner.__new__(GameRunner)
            r.current_room = None
            r._thymio_mouse_presses = {}
            return r


class _Inst:
    """A placed instance at (x, y) with a 32x32 sprite (origin top-left)
    unless sprite=None. Records every action list run, by name."""
    def __init__(self, events, x=100, y=100, sprite=True, origin=(0, 0)):
        self.object_data = {'events': events}
        self.x, self.y = x, y
        self.is_thymio = False
        self.mouse_x = self.mouse_y = 0
        self.sprite = types.SimpleNamespace(
            origin_x=origin[0], origin_y=origin[1], bbox_left=0, bbox_top=0,
            bbox_right=32, bbox_bottom=32, precise=False) if sprite else None
        self.ran = []
        self.action_executor = MagicMock()
        self.action_executor.execute_action_list.side_effect = (
            lambda inst, actions: self.ran.append(actions[0]['action']))


def _ev(*keys):
    return {k: {'actions': [{'action': k}]} for k in keys}


def _room(*instances):
    return MagicMock(instances=list(instances), screen_to_room=lambda x, y: (x, y))


def _setup(*instances):
    r = _runner()
    r.current_room = _room(*instances)
    return r


ON, OFF = (110, 110), (10, 10)


class TestTable:
    def test_every_key_the_picker_writes_is_known(self):
        from events.mouse_events_complete import get_all_mouse_events
        from runtime.input_handler import MOUSE_EVENT_KEYS
        for e in get_all_mouse_events():
            b = e.get('button', '')
            key = f"mouse_{b.lower()}_{e['event_type']}" if b else f"mouse_{e['event_type']}"
            assert key in MOUSE_EVENT_KEYS, (key, e['display_name'])

    def test_every_key_the_gmk_importer_writes_is_known(self):
        from importers.gmk_mappings import GM_MOUSE_SUBEVENT
        from runtime.input_handler import MOUSE_EVENT_KEYS
        for key in GM_MOUSE_SUBEVENT.values():
            assert key in MOUSE_EVENT_KEYS, key

    def test_gmk_button_means_held_and_global_spellings_agree(self):
        from runtime.input_handler import MOUSE_EVENT_KEYS as K
        assert K['mouse_left_button'] == ('held', 'left', 'local')
        assert K['mouse_left_press'] == ('press', 'left', 'local')
        assert K['mouse_global_left_press'] == K['mouse_left_global_press'] == ('press', 'left', 'global')

    def test_nested_form_still_read(self):
        from runtime.input_handler import mouse_handlers
        hs = mouse_handlers({'mouse': {'left_button': {'actions': []}}})
        assert [h[:3] for h in hs] == [('press', 'left', 'local')]


class TestButtons:
    def test_press_fires_only_over_the_instance(self):
        a = _Inst(_ev('mouse_left_press'))
        r = _setup(a)
        r.handle_mouse_press(1, OFF)
        assert a.ran == []
        r.handle_mouse_press(1, ON)
        assert a.ran == ['mouse_left_press']
        assert (a.mouse_x, a.mouse_y) == ON

    def test_global_press_fires_anywhere(self):
        a = _Inst(_ev('mouse_left_global_press', 'mouse_global_right_press'))
        r = _setup(a)
        r.handle_mouse_press(1, OFF)
        r.handle_mouse_press(3, OFF)
        assert a.ran == ['mouse_left_global_press', 'mouse_global_right_press']

    def test_an_instance_without_a_sprite_is_never_under_the_cursor(self):
        a = _Inst(_ev('mouse_left_press', 'mouse_left_global_press'), sprite=False)
        r = _setup(a)
        r.handle_mouse_press(1, (100, 100))
        assert a.ran == ['mouse_left_global_press']

    def test_the_origin_moves_the_box(self):
        a = _Inst(_ev('mouse_left_press'), x=100, y=100, origin=(16, 16))
        r = _setup(a)
        r.handle_mouse_press(1, (120, 120))   # outside the box (84..116)
        assert a.ran == []
        r.handle_mouse_press(1, (90, 90))
        assert a.ran == ['mouse_left_press']

    def test_release_over_and_global(self):
        a = _Inst(_ev('mouse_left_release', 'mouse_left_global_release', 'mouse_left_press'))
        r = _setup(a)
        r.handle_mouse_release(1, OFF)
        assert a.ran == ['mouse_left_global_release']
        r.handle_mouse_release(1, ON)
        assert a.ran[1:] == ['mouse_left_release', 'mouse_left_global_release']

    def test_right_and_middle_buttons_are_told_apart(self):
        a = _Inst(_ev('mouse_right_press', 'mouse_middle_press'))
        r = _setup(a)
        r.handle_mouse_press(3, ON)
        r.handle_mouse_press(2, ON)
        assert a.ran == ['mouse_right_press', 'mouse_middle_press']

    def test_held_runs_every_step_over_the_instance_until_release(self):
        a = _Inst(_ev('mouse_left_down', 'mouse_left_global_button'))
        r = _setup(a)
        r.handle_mouse_press(1, ON)
        assert a.ran == []                      # held is a step event
        r._process_mouse_step(a)
        r._process_mouse_step(a)
        assert a.ran == ['mouse_left_down', 'mouse_left_global_button'] * 2
        r.handle_mouse_motion(OFF)
        r._process_mouse_step(a)
        assert a.ran[4:] == ['mouse_left_global_button']
        r.handle_mouse_release(1, OFF)
        r._process_mouse_step(a)
        assert len(a.ran) == 5

    def test_a_dialog_forgets_held_buttons(self):
        a = _Inst(_ev('mouse_left_down'))
        r = _setup(a)
        r.handle_mouse_press(1, ON)
        r._forget_mouse_buttons()
        r._process_mouse_step(a)
        assert a.ran == []


class TestPosition:
    def test_enter_and_leave_once_each(self):
        a = _Inst(_ev('mouse_enter', 'mouse_leave'))
        r = _setup(a)
        r.handle_mouse_motion(OFF); r._process_mouse_step(a)
        r.handle_mouse_motion(ON); r._process_mouse_step(a); r._process_mouse_step(a)
        assert a.ran == ['mouse_enter']
        r.handle_mouse_motion((112, 112)); r._process_mouse_step(a)
        assert a.ran == ['mouse_enter']         # moving inside is not entering
        r.handle_mouse_motion(OFF); r._process_mouse_step(a); r._process_mouse_step(a)
        assert a.ran == ['mouse_enter', 'mouse_leave']

    def test_enter_when_the_instance_moves_under_a_still_cursor(self):
        a = _Inst(_ev('mouse_enter'), x=0, y=0)
        r = _setup(a)
        r.handle_mouse_motion(ON); r._process_mouse_step(a)
        assert a.ran == []
        a.x = a.y = 100
        r._process_mouse_step(a)
        assert a.ran == ['mouse_enter']

    def test_hover_every_step_and_no_button_only_without_buttons(self):
        a = _Inst(_ev('mouse_hover', 'mouse_no_button'))
        r = _setup(a)
        r.handle_mouse_motion(ON); r._process_mouse_step(a)
        assert a.ran == ['mouse_hover', 'mouse_no_button']
        r.handle_mouse_press(1, ON); r._process_mouse_step(a)
        assert a.ran[2:] == ['mouse_hover']

    def test_move_runs_anywhere(self):
        a = _Inst(_ev('mouse_move'))
        r = _setup(a)
        r.handle_mouse_motion(OFF)
        assert a.ran == ['mouse_move']

    def test_nothing_runs_before_the_mouse_is_seen(self):
        a = _Inst(_ev('mouse_hover'), x=0, y=0)
        r = _setup(a)
        r._process_mouse_step(a)
        assert a.ran == []


class TestWheelDoubleDrag:
    def test_wheel_runs_anywhere_both_spellings(self):
        a = _Inst(_ev('mouse_wheel_up_wheel', 'mouse_wheel_down'))
        r = _setup(a)
        r.handle_mouse_press(4, OFF)
        r.handle_mouse_press(5, OFF)
        assert a.ran == ['mouse_wheel_up_wheel', 'mouse_wheel_down']

    def test_double_click(self, monkeypatch):
        import runtime.input_handler as ih
        now = [10.0]
        monkeypatch.setattr(ih.time, 'monotonic', lambda: now[0])
        a = _Inst(_ev('mouse_left_double_click'))
        r = _setup(a)
        r.handle_mouse_press(1, ON); now[0] += 0.2
        r.handle_mouse_press(1, ON)
        assert a.ran == ['mouse_left_double_click']
        now[0] += 0.2
        r.handle_mouse_press(1, ON)             # a third click starts a new pair
        assert a.ran == ['mouse_left_double_click']
        now[0] += 0.9
        r.handle_mouse_press(1, ON)             # too slow
        assert a.ran == ['mouse_left_double_click']

    def test_double_click_needs_the_same_place(self, monkeypatch):
        import runtime.input_handler as ih
        monkeypatch.setattr(ih.time, 'monotonic', lambda: 1.0)
        a = _Inst(_ev('mouse_left_double_click'))
        r = _setup(a)
        r.handle_mouse_press(1, ON)
        r.handle_mouse_press(1, (125, 125))
        assert a.ran == []

    def test_drag_starts_over_the_instance_and_follows_the_cursor(self):
        a = _Inst(_ev('mouse_drag_start', 'mouse_drag', 'mouse_drag_end'))
        r = _setup(a)
        r.handle_mouse_press(1, ON)
        r.handle_mouse_motion((115, 115))
        r.handle_mouse_motion((300, 300))       # off the instance: still dragging
        r.handle_mouse_release(1, (300, 300))
        r.handle_mouse_motion((310, 310))
        assert a.ran == ['mouse_drag_start', 'mouse_drag', 'mouse_drag', 'mouse_drag_end']

    def test_no_drag_from_a_press_elsewhere_or_without_motion(self):
        a = _Inst(_ev('mouse_drag_start', 'mouse_drag_end'))
        r = _setup(a)
        r.handle_mouse_press(1, OFF); r.handle_mouse_motion(ON); r.handle_mouse_release(1, ON)
        r.handle_mouse_press(1, ON); r.handle_mouse_release(1, ON)
        assert a.ran == []


class TestOverObjectCondition:
    def test_uses_the_same_rule(self):
        from runtime.input_handler import point_over_instance
        a = _Inst({}, x=100, y=100, origin=(16, 16))
        assert point_over_instance(a, 90, 90)
        assert not point_over_instance(a, 120, 120)

    def test_scale_grows_the_box(self):
        from runtime.input_handler import point_over_instance
        a = _Inst({}, x=100, y=100)
        a.scale_x = a.scale_y = 2
        assert point_over_instance(a, 160, 160)
        a.scale_x = -1   # a mirrored sprite covers the other side of x
        assert point_over_instance(a, 80, 110) and not point_over_instance(a, 110, 110)
