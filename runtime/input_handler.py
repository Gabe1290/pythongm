#!/usr/bin/env python3
"""Input handling and the main per-frame game-loop update: keyboard/mouse
event dispatch, held-key processing, physics (gravity/friction), collision-
checked movement, room-transition-flag handling, and alarm ticking.

Extracted verbatim from ``runtime/game_runner.py`` (``docs/POST_1_0_REFACTOR.md``
File 3, cluster 4) as a MIXIN, not a standalone class -- these are
``GameRunner`` methods that read/write a large surface of ``self`` state
(``self.current_room``, ``self._objects_data``, ``self.change_room()``,
``self.check_movement_collision_with_blocker()``, ...), the same File-2
style already used for ``core/ide/``'s mixins rather than the File-3
GameSprite/GameRoom/GameInstance "move the whole class" technique. Because
it's a mixin, there is no circular-import concern at all: every
cross-reference resolves at runtime through ``self`` via the MRO, not at
import time, regardless of which mixin file a given method physically
lives in. ``update()`` calls collision methods (``check_movement_collision_with_blocker``
and friends) that stay on ``GameRunner`` itself for now -- a future
``collision.py`` cluster can move them independently with zero coordination
needed here.

``update()`` and ``_process_held_keys`` are extracted TOGETHER deliberately
(per this plan's own risk callout): ``_process_held_keys``'s
``is_grid_moving`` check depends on ``instance.intended_x/y == instance.x/y``,
an invariant only ``update()``'s post-collision re-sync maintains.

**IMPORTANT -- this file previously held a *different*, unused, DEAD
``InputMixin``** (imported only by ``runtime/__init__.py``'s ``__all__``,
never actually inherited by ``GameRunner`` anywhere -- confirmed via
``grep`` before touching anything). That old content had diverged
significantly from the real, live ``GameRunner`` methods it was seemingly
meant to mirror: no ``anykey`` support, no Thymio button integration, no
M49 snapshot-safe iteration (``list(self.current_room.instances)``, so a
key-press event that spawns/destroys instances mid-loop can't corrupt the
iteration), and different mouse button-name conventions
(``"left"``/``"right"``/``"middle"`` vs. the real ``"left_button"``/
``"right_button"``/``"middle_button"``). This is the same shape of finding
as the 2026-06-09 ``CollisionMixin`` deletion (a long-dead, never-wired-in
mixin sitting in the tree) -- except here the fix is to replace the dead
content with the real one and actually wire it in, rather than delete it,
since ``GameRunner`` genuinely needs this functionality somewhere. The old
content is gone; nothing referenced its specific (wrong) behaviour.

``GameRunner`` now actually inherits from ``InputMixin`` (previously it
did not, despite the class existing) -- this is a real, if
behaviour-invisible, structural change: before this commit, an
``InputMixin`` in ``GameRunner.__mro__`` would have been a bug (the stale
methods would have shadowed nothing, since ``GameRunner`` never listed it
as a base, but the two implementations could have silently diverged
further over time). After this commit, ``InputMixin`` in the MRO is
exactly where these methods actually live.
"""

import math
import time
from typing import Optional

from runtime import extension_hooks
from runtime._keymap import pygame_key_name

from core.logger import get_logger
logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Mouse events (rewritten 2026-12-24, GameMaker semantics)
#
# Event keys, as written by the IDE's mouse picker
# (events/mouse_events_complete.py: f"mouse_{button}_{event_type}") and by
# the GMK importer (importers/gmk_mappings.py GM_MOUSE_SUBEVENT), mapped to
# (kind, button, scope). scope "local" = only while the cursor is over the
# instance (its sprite's collision box, see point_over_instance); "global" =
# anywhere in the window. Before this rewrite every button event fired for a
# click anywhere, Mouse Enter ran on every movement, and wheel / global /
# leave / hover / double-click / drag never ran at all (TODO.md, 2026-12-24).
# ---------------------------------------------------------------------------
_MOUSE_BUTTONS = ('left', 'right', 'middle')
MOUSE_EVENT_KEYS = {}
for _b in _MOUSE_BUTTONS:
    MOUSE_EVENT_KEYS[f'mouse_{_b}_press'] = ('press', _b, 'local')
    MOUSE_EVENT_KEYS[f'mouse_{_b}_release'] = ('release', _b, 'local')
    MOUSE_EVENT_KEYS[f'mouse_{_b}_down'] = ('held', _b, 'local')
    MOUSE_EVENT_KEYS[f'mouse_{_b}_button'] = ('held', _b, 'local')   # GMK "button" = held
    MOUSE_EVENT_KEYS[f'mouse_{_b}_double_click'] = ('double', _b, 'local')
    for _k in (f'mouse_{_b}_global_press', f'mouse_global_{_b}_press'):
        MOUSE_EVENT_KEYS[_k] = ('press', _b, 'global')
    for _k in (f'mouse_{_b}_global_release', f'mouse_global_{_b}_release'):
        MOUSE_EVENT_KEYS[_k] = ('release', _b, 'global')
    for _k in (f'mouse_{_b}_global_button', f'mouse_global_{_b}_button',
               f'mouse_{_b}_global_down', f'mouse_global_{_b}_down'):
        MOUSE_EVENT_KEYS[_k] = ('held', _b, 'global')
MOUSE_EVENT_KEYS.update({
    'mouse_enter': ('enter', None, 'local'),
    'mouse_leave': ('leave', None, 'local'),
    'mouse_hover': ('hover', None, 'local'),
    'mouse_no_button': ('nobutton', None, 'local'),
    'mouse_move': ('move', None, 'global'),
    'mouse_wheel_up': ('wheel_up', None, 'global'),
    'mouse_wheel_up_wheel': ('wheel_up', None, 'global'),
    'mouse_wheel_down': ('wheel_down', None, 'global'),
    'mouse_wheel_down_wheel': ('wheel_down', None, 'global'),
    'mouse_drag_start': ('drag_start', 'left', 'local'),
    'mouse_drag': ('drag', 'left', 'local'),
    'mouse_drag_end': ('drag_end', 'left', 'local'),
})
del _b, _k

# The old nested form events['mouse'][name] (no live writer produces it, but
# old projects may hold it) -- same meanings as the flat keys.
_NESTED_MOUSE_NAMES = {
    'left_button': ('press', 'left', 'local'),
    'right_button': ('press', 'right', 'local'),
    'middle_button': ('press', 'middle', 'local'),
    'left_button_released': ('release', 'left', 'local'),
    'right_button_released': ('release', 'right', 'local'),
    'middle_button_released': ('release', 'middle', 'local'),
    'mouse_move': ('move', None, 'global'),
}

_PYGAME_BUTTONS = {1: 'left', 2: 'middle', 3: 'right'}
_PYGAME_WHEEL = {4: 'wheel_up', 5: 'wheel_down'}
DOUBLE_CLICK_SECONDS = 0.5
DOUBLE_CLICK_PIXELS = 6
# Kinds that are checked every step rather than on an input event.
_STEP_KINDS = frozenset({'held', 'enter', 'leave', 'hover', 'nobutton'})


def mouse_handlers(events):
    """[(kind, button, scope, actions)] for every mouse event in an object's
    events dict, flat keys and the old nested form alike."""
    found = []
    if not isinstance(events, dict):
        return found
    for key, sub in events.items():
        spec = MOUSE_EVENT_KEYS.get(key)
        if spec and isinstance(sub, dict) and 'actions' in sub:
            found.append(spec + (sub['actions'],))
    nested = events.get('mouse')
    if isinstance(nested, dict):
        for name, sub in nested.items():
            spec = _NESTED_MOUSE_NAMES.get(name)
            if spec and isinstance(sub, dict) and 'actions' in sub:
                found.append(spec + (sub['actions'],))
    return found


def _instance_mouse_handlers(instance):
    """mouse_handlers() for an instance, cached on it (keyed by the identity
    of its events dict, so a changed object is re-read)."""
    data = getattr(instance, 'object_data', None)
    events = data.get('events', {}) if isinstance(data, dict) else {}
    cache = getattr(instance, '_mouse_handlers_cache', None)
    if cache is not None and cache[0] is events:
        return cache[1]
    handlers = mouse_handlers(events)
    try:
        instance._mouse_handlers_cache = (events, handlers)
    except AttributeError:
        pass
    return handlers


def point_over_instance(instance, px, py) -> bool:
    """Is the room point (px, py) over the instance?

    The same box collisions use (runtime/collision.py _bbox_in_world): the
    sprite's collision bbox placed by its origin, scaled by the instance's
    scale. A precise sprite also checks its pixel mask (unrotated only, like
    collisions). An instance with no sprite has nothing to be over -- in
    GameMaker too; a click-anywhere controller uses the Global events.
    Rotation is not applied (the unrotated box is used)."""
    _missing = object()
    s = getattr(instance, 'sprite', _missing)
    if s is None:
        return False
    if s is _missing:
        # No sprite attribute at all (a bare stand-in): the cached size box.
        w = getattr(instance, '_cached_width', 32)
        h = getattr(instance, '_cached_height', 32)
        return instance.x <= px < instance.x + w and instance.y <= py < instance.y + h
    sx = getattr(instance, 'scale_x', 1) or 1
    sy = getattr(instance, 'scale_y', 1) or 1
    ox, oy = getattr(s, 'origin_x', 0), getattr(s, 'origin_y', 0)
    left, top = getattr(s, 'bbox_left', 0), getattr(s, 'bbox_top', 0)
    right, bottom = getattr(s, 'bbox_right', 0), getattr(s, 'bbox_bottom', 0)
    x1, x2 = sorted((instance.x + (left - ox) * sx, instance.x + (right - ox) * sx))
    y1, y2 = sorted((instance.y + (top - oy) * sy, instance.y + (bottom - oy) * sy))
    if not (x1 <= px < x2 and y1 <= py < y2):
        return False
    if (getattr(s, 'precise', False) and sx == 1 and sy == 1
            and not getattr(instance, 'rotation', 0)
            and not getattr(instance, 'image_angle', 0)
            and hasattr(s, 'get_mask')):
        mask = s.get_mask(getattr(instance, 'image_index', 0))
        if mask is not None:
            fx, fy = int(px - (instance.x - ox)), int(py - (instance.y - oy))
            mw, mh = mask.get_size()
            return 0 <= fx < mw and 0 <= fy < mh and bool(mask.get_at((fx, fy)))
    return True


def _find_key_in_event(event_dict: dict, key: str) -> Optional[str]:
    """Find key in event dict, checking both lowercase and uppercase.

    Args:
        event_dict: Dictionary of event handlers keyed by key name
        key: Key to search for (e.g., 'left', 'space')

    Returns:
        The matching key from event_dict, or None if not found
    """
    if key in event_dict:
        return key
    upper_key = key.upper()
    if upper_key in event_dict:
        return upper_key
    return None



def snap_to_grid(value: float, grid_size: int) -> float:
    """Snap a value to the nearest grid position.

    Folded in from the retired runtime/action_handlers/base.py
    (docs/POST_1_0_REFACTOR.md companion teardown), which this module was the
    last external importer of.
    """
    return round(value / grid_size) * grid_size


class InputMixin:
    """Mixin providing GameRunner's input handling and per-frame update.

    Not usable standalone -- every method here reads/writes attributes
    GameRunner.__init__ sets up (self.current_room, self._objects_data,
    ...) and calls
    sibling GameRunner methods (self.change_room, self.restart_game,
    self.check_movement_collision_with_blocker, ...).
    """

    def _get_key_name(self, key):
        """Map pygame key code to key name string"""
        return pygame_key_name(key)

    def handle_keyboard_press(self, key):
        """Handle keyboard press event"""
        if not self.current_room:
            return

        # Map pygame keys to sub-event keys
        sub_key = self._get_key_name(key)
        if not sub_key:
            return

        logger.debug(f"\n⌨️  Keyboard pressed: {sub_key}")

        events_found = False

        # Track which keys are pressed. Snapshot so a key-press spawner cycle
        # can't hang the frame (M49).
        for instance in list(self.current_room.instances):
            # Skip orphan instances (object_name not in the project's objects dict,
            # e.g. a renamed/deleted object), matching every other input handler.
            # Done before keys_pressed.add so they also stay out of _process_held_keys.
            if not instance.object_data:
                continue

            # keys_pressed is always initialized in __init__
            instance.keys_pressed.add(sub_key)

            events = instance.object_data.get('events', {})

            # Check for keyboard_press event
            if "keyboard_press" in events:
                keyboard_press_event = events["keyboard_press"]
                if isinstance(keyboard_press_event, dict):
                    # First try "press_<key>" variant (legacy format), then plain "<key>"
                    press_key = f"press_{sub_key}"
                    found_key = _find_key_in_event(keyboard_press_event, press_key)
                    if not found_key:
                        found_key = _find_key_in_event(keyboard_press_event, sub_key)
                    if found_key:
                        logger.debug(f"  ✅ Executing keyboard_press.{found_key} for {instance.object_name}")
                        events_found = True
                        sub_event_data = keyboard_press_event[found_key]
                        if isinstance(sub_event_data, dict) and "actions" in sub_event_data:
                            instance.action_executor.execute_action_list(instance, sub_event_data["actions"])
                    # `anykey` (press) — fires once per keydown regardless of which key
                    anykey_found = _find_key_in_event(keyboard_press_event, "anykey")
                    if anykey_found:
                        logger.debug(f"  ✅ Executing keyboard_press.anykey for {instance.object_name}")
                        events_found = True
                        anykey_data = keyboard_press_event[anykey_found]
                        if isinstance(anykey_data, dict) and "actions" in anykey_data:
                            instance.action_executor.execute_action_list(instance, anykey_data["actions"])

            # Note: keyboard (held) events are handled per-frame in _process_held_keys,
            # NOT here on KEYDOWN, to avoid double-firing with keyboard_press events

            # Extension input hooks (runtime/extension_hooks), per instance
            # (a simulated robot's key-to-button mapping lives there).
            if extension_hooks.run_key_down(instance, sub_key):
                events_found = True

        if not events_found:
            logger.debug(f"  ℹ️  No objects have keyboard events for '{sub_key}'")

    def _process_held_keys(self, instance):
        """Process keyboard (held) events for keys currently pressed — called every frame.

        For grid-based movement: only fires when instance is stationary (hspeed==0 and vspeed==0),
        preventing re-triggering while a grid move is in progress.
        For smooth movement: fires every frame since speed is continuously applied.
        """
        if not instance.keys_pressed:
            return

        if not instance.object_data:
            return

        events = instance.object_data.get('events', {})
        keyboard_event = events.get("keyboard")
        if not isinstance(keyboard_event, dict):
            return

        # Only skip if a grid move is in progress (intended position differs from current).
        # For smooth movement (set_hspeed/set_vspeed), always process held keys so the
        # player can change direction even when already moving or blocked by a wall.
        is_grid_moving = (
            getattr(instance, 'intended_x', instance.x) != instance.x or
            getattr(instance, 'intended_y', instance.y) != instance.y
        )
        if is_grid_moving:
            return

        # Snapshot before iterating: an action in the held-key's action list
        # can open a modal dialog (show_message, show_info, a splash, the
        # high-score/name-entry screens), and every one of those dialogs'
        # KEYUP handling calls _release_held_key_silent, which discards from
        # this same set. Mutating a set while iterating it raises
        # RuntimeError ("Set changed size during iteration"), which used to
        # escape all the way out of the frame and end the game. Same
        # snapshot-safe-iteration fix M49 already applied to
        # ``self.current_room.instances`` for the analogous spawn/destroy
        # case.
        for sub_key in list(instance.keys_pressed):
            if sub_key not in instance.keys_pressed:
                # Released by an earlier action in this same pass (e.g. a
                # modal dialog's KEYUP handling) -- don't fire its action.
                continue
            press_key = f"press_{sub_key}"
            found_key = _find_key_in_event(keyboard_event, press_key)
            if not found_key:
                found_key = _find_key_in_event(keyboard_event, sub_key)
            if found_key:
                sub_event_data = keyboard_event[found_key]
                if isinstance(sub_event_data, dict) and "actions" in sub_event_data:
                    instance.action_executor.execute_action_list(instance, sub_event_data["actions"])

        # `anykey` (held) — fires every frame while any key is pressed,
        # mirroring `nokey` for the empty case. The GMK importer and the
        # Blockly toolbox both emit keyboard.anykey events, so the runtime
        # has to dispatch them or pressing keys against an anykey handler
        # silently does nothing (maze_3's controller_start advances to
        # room1 on this).
        anykey_found = _find_key_in_event(keyboard_event, "anykey")
        if anykey_found:
            anykey_data = keyboard_event[anykey_found]
            if isinstance(anykey_data, dict) and "actions" in anykey_data:
                instance.action_executor.execute_action_list(instance, anykey_data["actions"])

    def _release_held_key_silent(self, key):
        """Drop a released key from every instance's keys_pressed WITHOUT firing
        keyboard_release events. Used by modal dialogs, which run their own event
        loop while the game is paused: a KEYUP consumed there would otherwise
        leave the key stuck in keys_pressed, so _process_held_keys keeps firing
        the held-key event forever after the dialog closes (M54)."""
        if not self.current_room:
            return
        sub_key = self._get_key_name(key)
        if not sub_key:
            return
        for instance in self.current_room.instances:
            keys = getattr(instance, 'keys_pressed', None)
            if keys is not None:
                keys.discard(sub_key)

    def handle_keyboard_release(self, key):
        """Handle keyboard release event - trigger user-defined keyboard_release events"""
        if not self.current_room:
            return

        # Map pygame keys to sub-event keys
        sub_key = self._get_key_name(key)
        if not sub_key:
            return

        logger.debug(f"\n⌨️  Keyboard released: {sub_key}")

        # Execute keyboard_release events for all instances (snapshot, M49)
        for instance in list(self.current_room.instances):
            if not instance.object_data:
                continue

            # Remove key from pressed set (keys_pressed is always initialized in __init__)
            instance.keys_pressed.discard(sub_key)

            events = instance.object_data.get('events', {})

            # Execute keyboard_release events from JSON (custom actions only)
            if "keyboard_release" in events:
                keyboard_release_event = events["keyboard_release"]
                if isinstance(keyboard_release_event, dict):
                    # First try "release_<key>" variant (legacy format), then plain "<key>"
                    release_key = f"release_{sub_key}"
                    found_key = _find_key_in_event(keyboard_release_event, release_key)
                    if not found_key:
                        found_key = _find_key_in_event(keyboard_release_event, sub_key)
                    if found_key:
                        sub_event_data = keyboard_release_event[found_key]
                        if isinstance(sub_event_data, dict) and "actions" in sub_event_data:
                            instance.action_executor.execute_action_list(instance, sub_event_data["actions"])
                    # `anykey` (release) — fires once per keyup regardless of which key
                    anykey_found = _find_key_in_event(keyboard_release_event, "anykey")
                    if anykey_found:
                        anykey_data = keyboard_release_event[anykey_found]
                        if isinstance(anykey_data, dict) and "actions" in anykey_data:
                            instance.action_executor.execute_action_list(instance, anykey_data["actions"])

            # Extension input hooks (runtime/extension_hooks), per instance.
            extension_hooks.run_key_up(instance, sub_key)

    # ------------------------------------------------------------------
    # Mouse (GameMaker semantics -- see MOUSE_EVENT_KEYS at the top)
    # ------------------------------------------------------------------

    def _mouse_state(self):
        """Per-runner mouse state, created on first use (a mixin cannot rely
        on GameRunner.__init__)."""
        st = getattr(self, '_mouse', None)
        if st is None:
            st = {'held': set(), 'screen': None, 'last_press': {}}
            self._mouse = st
        return st

    def _forget_mouse_buttons(self):
        """Drop held buttons and drags. Called when a modal dialog opens: its
        own event loop swallows the release, which would otherwise leave the
        button held (and a drag running) forever."""
        st = self._mouse_state()
        st['held'].clear()
        if self.current_room:
            for inst in self.current_room.instances:
                inst._mouse_drag = None

    def _run_mouse_actions(self, instance, actions, rx, ry):
        instance.mouse_x = rx
        instance.mouse_y = ry
        instance.action_executor.execute_action_list(instance, actions)

    def _dispatch_mouse(self, kinds, button, rx, ry, extra=None):
        """Run every handler whose kind is in `kinds` and whose button matches,
        on every instance: global ones always, local ones only over the
        instance. `extra(instance, over)` may run more handlers."""
        for instance in list(self.current_room.instances):
            if not getattr(instance, 'object_data', None):
                continue
            handlers = _instance_mouse_handlers(instance)
            if not handlers and extra is None:
                continue
            over = None
            for kind, b, scope, actions in handlers:
                if kind not in kinds or (b is not None and b != button):
                    continue
                if scope == 'local':
                    if over is None:
                        over = point_over_instance(instance, rx, ry)
                    if not over:
                        continue
                self._run_mouse_actions(instance, actions, rx, ry)
            if extra is not None:
                extra(instance, handlers)

    def handle_mouse_press(self, button, pos):
        """Handle mouse button press event"""
        if not self.current_room:
            return
        st = self._mouse_state()
        st['screen'] = pos
        mouse_x, mouse_y = pos
        # Screen -> room space (L6, docs/FULL_AUDIT_2026-09-07.md) -- a
        # scrolled view's offset must be undone before it reaches
        # instance.mouse_x/mouse_y, which authors compare against room
        # coordinates. Extension hooks get the raw screen position on
        # purpose: an on-screen widget (a robot's buttons) lives there.
        room_mouse_x, room_mouse_y = self.current_room.screen_to_room(mouse_x, mouse_y)

        wheel = _PYGAME_WHEEL.get(button)
        if wheel:
            self._dispatch_mouse({wheel}, None, room_mouse_x, room_mouse_y)
            return

        name = _PYGAME_BUTTONS.get(button)
        if not name:
            return
        logger.debug(f"\n🖱️  Mouse pressed: {name} at ({mouse_x}, {mouse_y})")

        # Extension input hooks (runtime/extension_hooks) take precedence
        # over generic mouse events: a handler returning True swallows the
        # click so no per-instance mouse handler sees it.
        if extension_hooks.run_mouse_down(self, button, mouse_x, mouse_y):
            return

        st['held'].add(name)
        now = time.monotonic()
        last = st['last_press'].get(name)
        double = (last is not None and now - last[0] <= DOUBLE_CLICK_SECONDS
                  and abs(last[1] - mouse_x) <= DOUBLE_CLICK_PIXELS
                  and abs(last[2] - mouse_y) <= DOUBLE_CLICK_PIXELS)
        # A third click starts a new pair rather than double-clicking again.
        st['last_press'][name] = None if double else (now, mouse_x, mouse_y)
        if st['last_press'][name] is None:
            del st['last_press'][name]

        def start_drag(instance, handlers):
            # (Not if this click's own actions opened a dialog, which forgets the button.)
            if name == 'left' and name in st['held'] and any(k in ('drag_start', 'drag', 'drag_end')
                                      for k, _b, _s, _a in handlers):
                if point_over_instance(instance, room_mouse_x, room_mouse_y):
                    instance._mouse_drag = {'started': False}

        kinds = {'press', 'double'} if double else {'press'}
        self._dispatch_mouse(kinds, name, room_mouse_x, room_mouse_y, extra=start_drag)

    def handle_mouse_release(self, button, pos):
        """Handle mouse button release event"""
        if not self.current_room:
            return
        st = self._mouse_state()
        st['screen'] = pos

        # Extension input hooks (runtime/extension_hooks), raw screen space;
        # True means the release belonged to an extension's on-screen widget.
        if extension_hooks.run_mouse_up(self, button, *pos):
            return

        name = _PYGAME_BUTTONS.get(button)
        if not name:
            return
        st['held'].discard(name)
        mouse_x, mouse_y = pos
        # Screen -> room space (L6, docs/FULL_AUDIT_2026-09-07.md).
        room_mouse_x, room_mouse_y = self.current_room.screen_to_room(mouse_x, mouse_y)

        def end_drag(instance, handlers):
            drag = getattr(instance, '_mouse_drag', None)
            if name == 'left' and drag is not None:
                instance._mouse_drag = None
                if drag.get('started'):
                    for kind, _b, _s, actions in handlers:
                        if kind == 'drag_end':
                            self._run_mouse_actions(instance, actions, room_mouse_x, room_mouse_y)

        self._dispatch_mouse({'release'}, name, room_mouse_x, room_mouse_y, extra=end_drag)

    def handle_mouse_motion(self, pos):
        """Handle mouse movement event"""
        if not self.current_room:
            return
        self._mouse_state()['screen'] = pos
        mouse_x, mouse_y = pos
        # Screen -> room space (L6, docs/FULL_AUDIT_2026-09-07.md).
        room_mouse_x, room_mouse_y = self.current_room.screen_to_room(mouse_x, mouse_y)

        def drag(instance, handlers):
            state = getattr(instance, '_mouse_drag', None)
            if state is None:
                return
            # A drag follows the cursor even after it leaves the instance.
            if not state['started']:
                state['started'] = True
                for kind, _b, _s, actions in handlers:
                    if kind == 'drag_start':
                        self._run_mouse_actions(instance, actions, room_mouse_x, room_mouse_y)
            for kind, _b, _s, actions in handlers:
                if kind == 'drag':
                    self._run_mouse_actions(instance, actions, room_mouse_x, room_mouse_y)

        self._dispatch_mouse({'move'}, None, room_mouse_x, room_mouse_y, extra=drag)

    def _process_mouse_step(self, instance):
        """Per-step mouse events for one instance: held buttons, hover / no
        button, and enter / leave (checked every step, so an instance moving
        under a still cursor enters and leaves too)."""
        st = getattr(self, '_mouse', None)
        if st is None or st['screen'] is None or not self.current_room:
            return
        handlers = _instance_mouse_handlers(instance)
        if not handlers:
            return
        if not any(k in _STEP_KINDS for k, _b, _s, _a in handlers):
            return
        rx, ry = self.current_room.screen_to_room(*st['screen'])
        over = point_over_instance(instance, rx, ry)
        was = getattr(instance, '_mouse_was_over', False)
        instance._mouse_was_over = over
        held = st['held']
        for kind, b, scope, actions in handlers:
            if kind == 'enter':
                fire = over and not was
            elif kind == 'leave':
                fire = was and not over
            elif kind == 'hover':
                fire = over
            elif kind == 'nobutton':
                fire = over and not held
            elif kind == 'held':
                fire = b in held and (scope == 'global' or over)
            else:
                continue
            if fire:
                self._run_mouse_actions(instance, actions, rx, ry)

    def _room_transition_pending(self) -> bool:
        """True if any instance has queued a room change/restart/game-restart
        this frame. Used to stop mid-frame collision processing before the room
        is rebuilt, so one death can't deduct a life per overlapping instance.
        Mirrors the flags consumed at the top of update()."""
        room = self.current_room
        if not room:
            return False
        for inst in room.instances:
            if (inst.restart_room_flag or inst.next_room_flag
                    or inst.previous_room_flag or inst.restart_game_flag
                    or inst.goto_room_target):
                return True
        return False

    def update(self):
        """Update game logic"""
        if not self.current_room:
            return

        # Get objects data for solid checks
        objects_data = self._objects_data

        # Restart Game wins over every other room change queued in the same
        # frame (GameMaker: game_restart takes precedence). Without this, the
        # per-instance order below decided: maze_3's R key on the last life
        # queued Restart Game (No More Lives) and Restart Room on the SAME
        # object, Restart Room was checked first, and the game went on in the
        # same level with 0 lives.
        if any(inst.restart_game_flag for inst in self.current_room.instances):
            for inst in self.current_room.instances:
                inst.restart_game_flag = False
            logger.debug("🔄 Restarting game...")
            self.restart_game()
            return

        # Combined pass: check room transition flags AND apply physics
        # If any transition flag is set, we return immediately (physics is skipped for that frame)
        for instance in self.current_room.instances:
            if instance.restart_room_flag:
                logger.debug("🔄 Restarting room...")
                self.restart_current_room()
                return

            if instance.next_room_flag:
                instance.next_room_flag = False
                logger.debug("➡️  Going to next room...")
                self.goto_next_room(instance.object_name)
                return

            if instance.previous_room_flag:
                instance.previous_room_flag = False
                logger.debug("⬅️  Going to previous room...")
                self.goto_previous_room(instance.object_name)
                return

            if instance.restart_game_flag:
                instance.restart_game_flag = False
                logger.debug("🔄 Restarting game...")
                self.restart_game()
                return

            # Check for goto_room_target (set by delay_action or goto_room)
            if instance.goto_room_target:
                goto_target = instance.goto_room_target
                instance.goto_room_target = None
                # Only the goto_room action's explicit `transition` param
                # sets this — direct self.goto_room_target assignment (the
                # pattern execute_code samples like match3_3 use) and
                # delay_action leave it unset, which is fine: 'none' is the
                # existing instant-switch behaviour, unchanged.
                transition = getattr(instance, 'goto_room_transition', 'none')
                logger.debug(f"🚪 Going to room: {goto_target}")
                self.change_room(goto_target, transition=transition)
                # load_game's cross-room case rides the same deferred flag —
                # restore the saved instances onto the freshly-built room
                # now that change_room has returned (synchronous).
                pending_instances = getattr(instance, '_pending_load_instances', None)
                if pending_instances is not None:
                    instance._pending_load_instances = None
                    instance.action_executor._restore_instances(pending_instances)
                return

            # Apply gravity (instance.gravity is always defined, default 0)
            if instance.gravity != 0:
                gravity_dir = instance.gravity_direction
                rad = math.radians(gravity_dir)
                instance.hspeed += instance.gravity * math.cos(rad)
                instance.vspeed -= instance.gravity * math.sin(rad)  # Negative because Y increases downward

            # Apply friction (instance.friction is always defined, default 0)
            if instance.friction != 0:
                speed = math.sqrt(instance.hspeed ** 2 + instance.vspeed ** 2)
                if speed > 0:
                    new_speed = max(0, speed - instance.friction)
                    if new_speed == 0:
                        instance.hspeed = 0
                        instance.vspeed = 0
                    else:
                        scale = new_speed / speed
                        instance.hspeed *= scale
                        instance.vspeed *= scale

        # Apply speed-based movement (hspeed, vspeed) with collision checking
        # Track blocked collisions per instance - deduplicate to avoid infinite bounce loops
        # Key: instance_id -> collision info with h_blocked/v_blocked flags
        # We key by instance only (not by blocker) so corner collisions with different walls merge
        blocked_collisions_map = {}

        for instance in self.current_room.instances:
            # hspeed and vspeed are always defined (default 0)
            if instance.hspeed != 0:
                # Store intended position
                instance.intended_x = instance.x + instance.hspeed
                instance.intended_y = instance.y

                # Check collision - returns (can_move, blocking_instance)
                can_move, blocker = self.check_movement_collision_with_blocker(instance, objects_data)
                if can_move:
                    instance.x = instance.intended_x
                else:
                    # Movement blocked — reset intended position so it doesn't
                    # look like a grid move is in progress to _process_held_keys.
                    # (Horizontal is left all-or-nothing for now: hspeed is small
                    # in practice so the gap is sub-pixel-ish, and sliding here
                    # would also change how maze/bounce movers rest against walls.
                    # _slide_axis_to_contact already handles 'x' if we wire it.)
                    instance.intended_x = instance.x
                if not can_move and blocker:
                    # Movement blocked horizontally - track in map by instance only
                    key = id(instance)
                    if key not in blocked_collisions_map:
                        blocked_collisions_map[key] = {
                            'instance': instance,
                            'other_instance': blocker,  # Use first blocker for event
                            'self_hspeed': instance.hspeed,
                            'self_vspeed': instance.vspeed,
                            'h_blocked': False,
                            'v_blocked': False,
                        }
                    blocked_collisions_map[key]['h_blocked'] = True

            if instance.vspeed != 0:
                # Store intended position
                instance.intended_x = instance.x
                instance.intended_y = instance.y + instance.vspeed

                # Check collision - returns (can_move, blocking_instance)
                can_move, blocker = self.check_movement_collision_with_blocker(instance, objects_data)
                if can_move:
                    instance.y = instance.intended_y
                else:
                    # Slide flush against the blocker instead of cancelling the
                    # whole move. All-or-nothing vertical movement left a fast
                    # faller up to |vspeed| px above the floor; at terminal
                    # velocity (e.g. Pingus' clamp of 24) that gap exceeded the
                    # 1px ground probe and 12px move_to_contact snap the object
                    # logic used, so the character hung in mid-air with its
                    # animation still cycling. Sliding lands it flush at any
                    # speed (and resets intended_y to the resting position).
                    self._slide_axis_to_contact(instance, 'y', objects_data)
                if not can_move and blocker:
                    # Movement blocked vertically - track in map by instance only
                    key = id(instance)
                    if key not in blocked_collisions_map:
                        blocked_collisions_map[key] = {
                            'instance': instance,
                            'other_instance': blocker,  # Use first blocker for event
                            'self_hspeed': instance.hspeed,
                            'self_vspeed': instance.vspeed,
                            'h_blocked': False,
                            'v_blocked': False,
                        }
                    blocked_collisions_map[key]['v_blocked'] = True

        # Fire collision events for blocked movements (deduplicated)
        for collision in blocked_collisions_map.values():
            instance = collision['instance']
            other = collision['other_instance']
            h_blocked = collision.get('h_blocked', False)
            v_blocked = collision.get('v_blocked', False)

            # Check if the mover has a collision event for the blocking object
            # (walks parent chain so e.g. collision_with_obj_brick_parent fires
            # when the actual blocker is an obj_brick_green child).
            events = instance._cached_object_data.get('events', {}) if instance._cached_object_data else {}
            event_name = self._resolve_collision_event(events, other)

            # Also check if the blocker has a collision event with the mover
            blocker_events = other._cached_object_data.get('events', {}) if other._cached_object_data else {}
            blocker_event_name = self._resolve_collision_event(blocker_events, instance)

            blocker_old_x = other.x
            blocker_old_y = other.y
            blocker_old_hspeed = other.hspeed
            blocker_old_vspeed = other.vspeed

            if event_name:
                logger.debug(f"🎯 BLOCKED COLLISION: {instance.object_name} with {other.object_name} (h:{h_blocked}, v:{v_blocked})")
                instance.action_executor.execute_collision_event(
                    instance,
                    event_name,
                    events,
                    other,
                    collision_speeds={
                        'self_hspeed': collision['self_hspeed'],
                        'self_vspeed': collision['self_vspeed'],
                        'other_hspeed': other.hspeed,
                        'other_vspeed': other.vspeed,
                        'h_blocked': h_blocked,
                        'v_blocked': v_blocked,
                    }
                )

            if blocker_event_name:
                logger.debug(f"🎯 BLOCKED COLLISION (reverse): {other.object_name} with {instance.object_name} (h:{h_blocked}, v:{v_blocked})")
                other.action_executor.execute_collision_event(
                    other,
                    blocker_event_name,
                    blocker_events,
                    instance,
                    collision_speeds={
                        'self_hspeed': other.hspeed,
                        'self_vspeed': other.vspeed,
                        'other_hspeed': collision['self_hspeed'],
                        'other_vspeed': collision['self_vspeed'],
                        'h_blocked': h_blocked,
                        'v_blocked': v_blocked,
                    }
                )

            # If the blocker gained speed from the collision event, try to move it
            # one frame WITH collision checking. If the path is blocked (e.g. by
            # another Box or a Wall), the blocker stays put and loses its speed.
            # Also skip the blocker's next step event so if_on_grid won't kill
            # the speed before it can leave its starting grid cell.
            if other.hspeed != blocker_old_hspeed or other.vspeed != blocker_old_vspeed:
                # Check if the blocker can actually move
                other.intended_x = other.x + (other.hspeed if other.hspeed != 0 else 0)
                other.intended_y = other.y + (other.vspeed if other.vspeed != 0 else 0)
                can_move, _ = self.check_movement_collision_with_blocker(other, objects_data)
                if can_move:
                    if other.hspeed != 0:
                        other.x += other.hspeed
                    if other.vspeed != 0:
                        other.y += other.vspeed
                    # Skip next step so if_on_grid doesn't kill speed at start pos
                    other._skip_next_step = True
                    logger.debug(f"  ➡️ Applied first frame of blocker movement: {other.object_name} → ({other.x}, {other.y})")
                else:
                    # Blocker can't move — stop it
                    other.hspeed = 0
                    other.vspeed = 0
                    logger.debug(f"  🚫 Blocker {other.object_name} blocked, cannot move")

            # If the blocker was pushed (position changed), allow original movement
            # and snap the pusher to the nearest grid position so it stays aligned
            if other.x != blocker_old_x or other.y != blocker_old_y:
                instance.x += collision['self_hspeed']
                instance.y += collision['self_vspeed']
                # Snap pusher to grid on both axes to prevent off-grid drift
                grid_size = self._get_step_grid_size(other)
                if not grid_size:
                    grid_size = self._get_any_grid_size(instance)
                if grid_size:
                    # snap_to_grid moved here when the
                    # action_handlers package was retired.
                    instance.x = snap_to_grid(instance.x, grid_size)
                    instance.y = snap_to_grid(instance.y, grid_size)
        # Handle intended movement (grid-based) with collision checking
        for instance in self.current_room.instances:
            if instance._has_intended_move:
                # Store movement direction so collision handlers (e.g. if_can_push) can use it
                instance._last_grid_move_dx = instance.intended_x - instance.x
                instance._last_grid_move_dy = instance.intended_y - instance.y

                # Check if movement would collide with solid objects
                can_move, blocker = self.check_movement_collision_with_blocker(instance, objects_data)

                if can_move:
                    logger.debug(f"✅ Movement allowed: {instance.object_name} → ({instance.intended_x}, {instance.intended_y})")
                    instance.x = instance.intended_x
                    instance.y = instance.intended_y
                else:
                    logger.debug(f"❌ Movement blocked: {instance.object_name} (hit solid object)")
                    # For Sokoban-style pushing: fire collision event with the blocker
                    # This allows if_can_push to move the blocker and enable movement
                    if blocker:
                        # Compute grid movement direction as pseudo-speeds for collision context
                        grid_dx = instance._last_grid_move_dx
                        grid_dy = instance._last_grid_move_dy
                        # Normalize to -1/0/1 so other.hspeed/other.vspeed give direction
                        norm_dx = (1 if grid_dx > 0 else -1) if grid_dx != 0 else 0
                        norm_dy = (1 if grid_dy > 0 else -1) if grid_dy != 0 else 0
                        collision_speeds_mover = {
                            'self_hspeed': norm_dx,
                            'self_vspeed': norm_dy,
                            'other_hspeed': 0,
                            'other_vspeed': 0,
                        }
                        collision_speeds_blocker = {
                            'self_hspeed': 0,
                            'self_vspeed': 0,
                            'other_hspeed': norm_dx,
                            'other_vspeed': norm_dy,
                        }

                        events = instance._cached_object_data.get('events', {}) if instance._cached_object_data else {}
                        event_name = self._resolve_collision_event(events, blocker)

                        blocker_events = blocker._cached_object_data.get('events', {}) if blocker._cached_object_data else {}
                        blocker_event_name = self._resolve_collision_event(blocker_events, instance)

                        blocker_old_x = blocker.x
                        blocker_old_y = blocker.y

                        if event_name:
                            logger.debug(f"🔄 Grid blocked collision: {instance.object_name} with {blocker.object_name}")
                            instance.action_executor.execute_collision_event(
                                instance, event_name, events, blocker, collision_speeds_mover
                            )

                        if blocker_event_name:
                            logger.debug(f"🔄 Grid blocked collision (reverse): {blocker.object_name} with {instance.object_name}")
                            blocker.action_executor.execute_collision_event(
                                blocker, blocker_event_name, blocker_events, instance, collision_speeds_blocker
                            )

                        # If the blocker was pushed (position changed), allow original movement
                        if blocker.x != blocker_old_x or blocker.y != blocker_old_y:
                            instance.x = instance.intended_x
                            instance.y = instance.intended_y
                            logger.debug(f"✅ Movement allowed after push: {instance.object_name} → ({instance.x}, {instance.y})")

                # Clear intended movement flag
                instance._has_intended_move = False

        # Check collision events - use global two-pass approach
        # Skip collision detection during room transition grace period
        # This prevents immediate triggers when player spawns on top of a portal
        if self._room_transition_grace_frames > 0:
            self._room_transition_grace_frames -= 1
            logger.debug(f"⏳ Room transition grace period: skipping collision detection ({self._room_transition_grace_frames} frames remaining)")
        else:
            # First pass: Detect ALL collisions for ALL instances and capture speeds
            all_collisions = []
            for instance in self.current_room.instances:
                collisions = self.detect_collisions_for_instance(instance, objects_data)
                all_collisions.extend(collisions)

            # Second pass: Process collision events with stored speeds. Stop as
            # soon as a handler queues a room change/restart (or ends the game):
            # the room is about to be rebuilt, so processing the rest of the
            # queue would let a single death keep mutating soon-to-be-discarded
            # instances — e.g. deducting one life per overlapping monster when
            # several cluster on the player (2–3 lives lost from one hit).
            for collision_data in all_collisions:
                self.process_collision_event(collision_data)
                if not self.running or self._room_transition_pending():
                    break

            # Third pass: Check for "not_collision" events (fire when NOT colliding)
            self.check_not_collision_events(objects_data)

            # Fourth pass: Separate overlapping instances that have collision events
            # This handles the case where soko pushes box into wall - soko should be pushed back
            self.separate_overlapping_instances(objects_data)

        # Update spatial grid only for instances that moved (lazy update)
        # This is much faster than rebuilding the entire grid every frame
        self.current_room.update_dirty_instances()

        # Intersect Boundary (once per crossing), then Outside Room
        self.check_intersect_boundary_events()
        self.check_outside_room_events()

        # Re-sync intended_x/y to the post-collision position. Without this,
        # if a collision event handler moved the instance (e.g. snap_to_grid
        # after pixel-perfect collision let the mover slip into a wall),
        # intended_x/y is left at the pre-snap value. _process_held_keys then
        # sees intended != current next frame, thinks a grid move is in
        # progress, and silently drops keyboard input forever. Grid-based
        # intended moves (_has_intended_move) are already cleared above so
        # this overwrite is safe for them too.
        for instance in self.current_room.instances:
            instance.intended_x = instance.x
            instance.intended_y = instance.y

        # NOTE: Step events are executed in the main game loop, not here
        # (see run_game_loop where instance.step() is called)

