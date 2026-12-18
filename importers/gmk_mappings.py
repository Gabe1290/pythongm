#!/usr/bin/env python3
"""
Mapping tables for converting GameMaker 8.0/8.1 numeric IDs
to pygm2 string identifiers.

Covers: virtual key codes, event types, mouse sub-events,
other sub-events, step sub-events, and standard action library mappings.
"""

import logging

logger = logging.getLogger(__name__)

# ============================================================================
# VIRTUAL KEY CODE → pygm2 key name (lowercase)
# ============================================================================
# GM8 uses Windows virtual key codes for keyboard events.
# pygm2 uses lowercase key name strings in event data.

GM_VK_TO_KEY_NAME = {
    0: "nokey",
    1: "anykey",
    # Common keys
    8: "backspace",
    9: "tab",
    13: "enter",
    16: "shift",
    17: "control",
    18: "alt",
    19: "pause",
    20: "capslock",
    27: "escape",
    32: "space",
    33: "pageup",
    34: "pagedown",
    35: "end",
    36: "home",
    37: "left",
    38: "up",
    39: "right",
    40: "down",
    44: "print",
    45: "insert",
    46: "delete",
    # Digits 0-9
    **{k: str(k - 48) for k in range(48, 58)},
    # Letters A-Z → lowercase
    **{k: chr(k + 32) for k in range(65, 91)},
    # Numpad 0-9
    96: "numpad_0",
    97: "numpad_1",
    98: "numpad_2",
    99: "numpad_3",
    100: "numpad_4",
    101: "numpad_5",
    102: "numpad_6",
    103: "numpad_7",
    104: "numpad_8",
    105: "numpad_9",
    106: "numpad_multiply",
    107: "numpad_plus",
    109: "numpad_minus",
    110: "numpad_period",
    111: "numpad_divide",
    # Function keys F1-F12
    **{k: f"f{k - 111}" for k in range(112, 124)},
    # Lock keys
    144: "numlock",
    145: "scrolllock",
    # Punctuation (VK_OEM codes)
    186: "semicolon",
    187: "equals",
    188: "comma",
    189: "minus",
    190: "period",
    191: "slash",
    192: "backquote",
    219: "leftbracket",
    220: "backslash",
    221: "rightbracket",
    222: "quote",
}


# Key names the runtime keymap (runtime/_keymap.pygame_key_name) can actually
# produce, and therefore the set of keyboard sub-keys the engine can dispatch
# at runtime. A keyboard/keyboard_press/keyboard_release event resolved to a
# name OUTSIDE this set is stored in the project JSON and shown in the editor
# but can never fire, because handle_keyboard_press/release early-return when
# pygame_key_name() returns None. resolve_event() logs a warning for such
# bindings so the import is no longer silent.
#
# Keep this set in sync with runtime/_keymap.pygame_key_name. As of L25 the
# runtime keymap was extended (runtime/_keymap._extended_keys) to dispatch the
# numpad / punctuation / lock keys that GM_VK_TO_KEY_NAME emits, so those names
# are now genuinely dispatchable and belong here too.
#
# The pseudo-keys "nokey"/"anykey" (VK 0/1 — GM event markers, not physical
# keys) ARE dispatched by the runtime, via dedicated paths rather than the
# keymap: keyboard.nokey fires each frame while the instance has no key pressed
# (GameInstance.step), and keyboard[_press/_release].anykey fires for any key
# (_process_held_keys / handle_keyboard_press / handle_keyboard_release —
# maze_3's controller_start advances rooms on it). Warning that they "will
# never fire" was a false positive that fired on every treasure/maze_4 import.
# Kept as a separate set so the physical part can stay exactly synced to
# runtime/_keymap (see test_supported_set_matches_runtime_keymap_exactly).
RUNTIME_PSEUDO_KEY_NAMES = {"nokey", "anykey"}

RUNTIME_SUPPORTED_KEY_NAMES = (
    RUNTIME_PSEUDO_KEY_NAMES
    | {"left", "right", "up", "down"}
    | {str(d) for d in range(10)}                       # "0".."9"
    | {chr(c) for c in range(ord("a"), ord("z") + 1)}   # "a".."z"
    | {
        "space", "enter", "escape", "tab", "backspace",
        "delete", "insert", "home", "end", "pageup", "pagedown",
        "shift", "control", "alt",
    }
    | {f"f{n}" for n in range(1, 13)}                    # "f1".."f12"
    # Numpad keys (runtime/_keymap._extended_keys, L25)
    | {f"numpad_{d}" for d in range(10)}                 # "numpad_0".."numpad_9"
    | {
        "numpad_multiply", "numpad_plus", "numpad_minus",
        "numpad_period", "numpad_divide",
    }
    # Lock / system keys (runtime/_keymap._extended_keys, L25)
    | {"pause", "capslock", "print", "numlock", "scrolllock"}
    # Punctuation keys (runtime/_keymap._extended_keys, L25)
    | {
        "semicolon", "equals", "comma", "minus", "period", "slash",
        "backquote", "leftbracket", "backslash", "rightbracket", "quote",
    }
)


def _warn_unsupported_key(event_label: str, key: str) -> None:
    """Warn (once-ish, via logging) if a keyboard binding can never fire.

    `key` is the resolved pygm2 key name; `event_label` identifies the GM
    event kind for the message. Names the runtime cannot dispatch (numpad,
    punctuation, lock keys, etc.) are flagged so a teacher importing an old
    GM8 game that uses such keys gets a diagnostic instead of a silently dead
    event.
    """
    if key not in RUNTIME_SUPPORTED_KEY_NAMES:
        logger.warning(
            "GMK import: %s event bound to key '%s', which the runtime "
            "cannot dispatch; this event will never fire at runtime.",
            event_label, key,
        )


# ============================================================================
# EVENT TYPE MAPPING
# ============================================================================
# GM8 event type IDs (0-11) and their sub-event resolution.

GM_STEP_SUBEVENT = {
    0: "step",
    1: "begin_step",
    2: "end_step",
}

GM_MOUSE_SUBEVENT = {
    0: "mouse_left_button",
    1: "mouse_right_button",
    2: "mouse_middle_button",
    3: "mouse_no_button",
    4: "mouse_left_press",
    5: "mouse_right_press",
    6: "mouse_middle_press",
    7: "mouse_left_release",
    8: "mouse_right_release",
    9: "mouse_middle_release",
    10: "mouse_enter",
    11: "mouse_leave",
    16: "mouse_global_left_button",
    17: "mouse_global_right_button",
    18: "mouse_global_middle_button",
    19: "mouse_global_left_press",
    20: "mouse_global_right_press",
    21: "mouse_global_middle_press",
    22: "mouse_global_left_release",
    23: "mouse_global_right_release",
    24: "mouse_global_middle_release",
    60: "mouse_wheel_up",
    61: "mouse_wheel_down",
}

GM_OTHER_SUBEVENT = {
    0: "outside_room",
    1: "intersect_boundary",
    2: "game_start",
    3: "game_end",
    4: "room_start",
    5: "room_end",
    6: "no_more_lives",
    7: "animation_end",
    8: "end_of_path",
    9: "no_more_health",
    10: "close_button",
    # User events 0-15 (sub-event codes 10-25 in some GM versions,
    # or 11-26 -- we handle both with a fallback)
}
# Add user events
for _i in range(16):
    GM_OTHER_SUBEVENT[10 + _i] = f"user_event_{_i}"


def resolve_event(event_type: int, event_number: int, object_names: list):
    """
    Convert a GM event type + sub-event number to pygm2 event structure.

    Args:
        event_type: GM event type ID (0-11)
        event_number: Sub-event number (meaning depends on event_type)
        object_names: List of object names indexed by resource ID

    Returns:
        Tuple of (event_key, sub_key_or_None, extra_dict):
          - For simple events: ("create", None, {})
          - For keyboard: ("keyboard", "left", {})
          - For collision: ("collision_with_obj_wall", None, {"target_object": "obj_wall"})
          - For alarm: ("alarm_3", None, {})
    """
    if event_type == 0:  # Create
        return ("create", None, {})
    elif event_type == 1:  # Destroy
        return ("destroy", None, {})
    elif event_type == 2:  # Alarm
        return (f"alarm_{event_number}", None, {})
    elif event_type == 3:  # Step
        name = GM_STEP_SUBEVENT.get(event_number, "step")
        return (name, None, {})
    elif event_type == 4:  # Collision
        obj_name = _resolve_name(object_names, event_number, "object")
        return (f"collision_with_{obj_name}", None, {"target_object": obj_name})
    elif event_type == 5:  # Keyboard (held)
        key = GM_VK_TO_KEY_NAME.get(event_number, f"key_{event_number}")
        _warn_unsupported_key("keyboard", key)
        return ("keyboard", key, {})
    elif event_type == 6:  # Mouse
        name = GM_MOUSE_SUBEVENT.get(event_number, f"mouse_event_{event_number}")
        return (name, None, {})
    elif event_type == 7:  # Other
        name = GM_OTHER_SUBEVENT.get(event_number, f"other_event_{event_number}")
        return (name, None, {})
    elif event_type == 8:  # Draw
        return ("draw", None, {})
    elif event_type == 9:  # Key Press
        key = GM_VK_TO_KEY_NAME.get(event_number, f"key_{event_number}")
        _warn_unsupported_key("keyboard_press", key)
        return ("keyboard_press", key, {})
    elif event_type == 10:  # Key Release
        key = GM_VK_TO_KEY_NAME.get(event_number, f"key_{event_number}")
        _warn_unsupported_key("keyboard_release", key)
        return ("keyboard_release", key, {})
    elif event_type == 11:  # Trigger
        return (f"trigger_{event_number}", None, {})
    else:
        return (f"unknown_event_{event_type}_{event_number}", None, {})


def _resolve_name(names_list, index, resource_type):
    """Safely resolve a resource name by index."""
    if 0 <= index < len(names_list) and names_list[index] is not None:
        return names_list[index]
    return f"unknown_{resource_type}_{index}"


# ============================================================================
# ACTION MAPPING: (library_id, action_id) → pygm2 action name
# ============================================================================
# GM8 standard action library uses library_id = 1.
# Action IDs correspond to specific drag-and-drop actions.

GM_ACTION_MAP = {
    # ---- Move tab ----
    (1, 101): "start_moving_direction",
    (1, 102): "set_direction_speed",
    (1, 103): "move_towards_point",
    (1, 104): "set_hspeed",
    (1, 105): "set_vspeed",
    (1, 106): "set_gravity",
    (1, 107): "reverse_horizontal",
    (1, 108): "reverse_vertical",
    (1, 109): "set_friction",
    (1, 110): "jump_to_start",        # GM7 action_move_start
    (1, 111): "jump_to_position",
    (1, 112): "jump_to_start",
    (1, 113): "jump_to_random",
    (1, 114): "snap_to_grid",
    (1, 115): "wrap_around_room",
    (1, 116): "move_to_contact",
    (1, 117): "bounce",
    # ---- Main1 tab (Objects) ----
    (1, 201): "create_instance",
    (1, 202): "create_moving_instance",
    (1, 203): "create_random_instance",
    # action_kill_position: destroys ALL instances at (x, y) — no object filter.
    # Same runtime as destroy_at_position; the missing object param means "all".
    # Seen in examples/maze_3.gmk obj_explosion.create (bomb area damage).
    (1, 204): "destroy_at_position",
    (1, 206): "change_instance",
    (1, 207): "destroy_instance",
    (1, 208): "destroy_at_position",
    # ---- Main2 tab (Sprite/Sound) ----
    (1, 211): "set_sprite",
    (1, 212): "play_sound",
    (1, 213): "stop_sound",
    (1, 214): "check_sound",
    # GM7 sprite/sound actions
    (1, 541): "set_sprite",           # GM7 action_sprite_set
    (1, 542): "change_sprite",        # GM7 action_sprite_transform
    (1, 543): "set_sprite_color",     # GM7 action_sprite_color
    (1, 551): "play_sound",           # GM7 action_sound
    (1, 552): "stop_sound",           # GM7 action_sound_stop
    (1, 553): "check_sound",          # GM7 action_if_sound
    # ---- Control tab ----
    (1, 301): "if_collision",
    (1, 302): "if_object_exists",
    (1, 303): "test_instance_count",
    (1, 304): "test_chance",
    (1, 305): "test_question",
    (1, 306): "test_expression",
    (1, 309): "if_collision",  # "if collision at position" variant
    (1, 408): "test_expression",       # GM7 action_if (gates next action on GML expression)
    (1, 410): "test_alignment",        # GM7 action_if_aligned
    (1, 321): "start_block",
    (1, 322): "end_block",
    (1, 323): "else_block",
    (1, 324): "repeat",
    (1, 325): "exit_event",
    # ---- Score tab ----
    (1, 401): "set_score",
    (1, 402): "test_score",
    (1, 403): "draw_score",
    (1, 404): "show_highscore",
    (1, 405): "clear_highscore",
    (1, 411): "set_lives",
    (1, 412): "test_lives",
    (1, 413): "draw_lives",
    (1, 421): "set_health",
    (1, 422): "test_health",
    (1, 423): "draw_health_bar",
    (1, 424): "start_block",          # GM7 begin-group (kind=2)
    (1, 431): "set_window_caption",
    # GM7 score/lives/health IDs
    (1, 709): "show_highscore",        # GM7 action_highscore_show
    (1, 710): "clear_highscore",       # GM7 action_highscore_clear
    (1, 711): "set_lives",             # GM7 action_set_life
    (1, 712): "test_lives",            # GM7 action_if_life
    (1, 713): "draw_lives",            # GM7 action_draw_life
    (1, 714): "draw_lives",            # GM7 action_draw_life_images (sprite-based)
    (1, 721): "set_health",            # GM7 action_set_health
    (1, 722): "test_health",           # GM7 action_if_health
    (1, 723): "draw_health_bar",       # GM7 action_draw_health
    (1, 731): "set_window_caption",    # GM7 action_set_caption
    # ---- Extra tab ----
    (1, 501): "set_variable",
    (1, 502): "test_variable",
    (1, 503): "draw_variable",
    # GM7 variable/test actions
    (1, 611): "set_variable",          # GM7 action_variable
    (1, 612): "test_variable",         # GM7 action_if_variable
    # ---- Draw tab ----
    (1, 511): "draw_sprite",
    (1, 512): "draw_background",
    (1, 513): "draw_text",
    (1, 514): "draw_scaled_text",
    (1, 515): "draw_rectangle",
    (1, 521): "draw_ellipse",
    (1, 522): "draw_line",
    (1, 523): "draw_arrow",
    (1, 524): "set_draw_color",
    (1, 525): "set_draw_font",
    (1, 526): "fill_color",
    # ---- Code tab ----
    (1, 601): "execute_code",
    (1, 602): "execute_script",
    (1, 603): "comment",
    # GM7 action_message (id=605) is what classic GameMaker authors used as
    # inline comments — function_name is empty, the single arg holds the
    # comment text. Authors used it as a section-header annotation in their
    # action lists. Mapping it to `comment` (no-op at runtime) matches intent;
    # a real runtime popup uses action id 808 (display_message → show_message).
    (1, 605): "comment",
    # ---- Room tab ----
    (1, 222): "next_room",             # GM7 action_next_room
    (1, 223): "restart_room",          # GM7 action_current_room (restart current)
    (1, 224): "goto_room",             # GM7 action_room_goto
    (1, 225): "previous_room",         # GM7 action_room_previous
    (1, 226): "if_next_room_exists",   # GM7 action_if_next_room
    (1, 227): "if_previous_room_exists",  # GM7 action_if_previous_room
    (1, 701): "goto_room",
    (1, 702): "previous_room",
    (1, 703): "next_room",
    (1, 704): "restart_room",
    # ---- Timing tab ----
    (1, 801): "set_alarm",
    (1, 802): "set_timeline",
    (1, 803): "set_timeline_position",
    (1, 804): "set_timeline_speed",
    (1, 805): "start_timeline",
    (1, 806): "pause_timeline",
    (1, 807): "stop_timeline",
    # ---- Info tab ----
    (1, 531): "create_effect",
    (1, 808): "display_message",
    (1, 809): "show_info",
    (1, 810): "open_webpage",
    # ---- Game tab ----
    (1, 331): "restart_game",          # GM7 action_restart_game
    (1, 332): "end_game",              # GM7 action_end_game
    (1, 811): "restart_game",
    (1, 812): "end_game",
    (1, 813): "save_game",
    (1, 814): "load_game",
    # ---- Resources tab ----
    (1, 901): "replace_sprite",
    (1, 902): "replace_sound",
    (1, 903): "replace_background",
}

# Parameter name mapping for known actions.
# Maps (library_id, action_id) → list of pygm2 parameter names
# corresponding to the GM argument order.
GM_ACTION_PARAMS = {
    # Move
    (1, 101): ["directions", "speed"],
    (1, 102): ["direction", "speed"],
    (1, 103): ["x", "y", "speed"],
    (1, 104): ["hspeed"],
    (1, 105): ["vspeed"],
    (1, 106): ["direction", "gravity"],
    (1, 109): ["friction"],
    (1, 111): ["x", "y"],
    (1, 114): ["hsnap", "vsnap"],
    (1, 115): ["direction"],       # horizontal, vertical, both
    (1, 116): ["direction", "max_distance"],
    (1, 117): ["precise", "against"],
    # Main1
    (1, 201): ["object", "x", "y"],
    (1, 202): ["object", "x", "y", "speed", "direction"],
    (1, 203): ["object1", "object2", "object3", "object4", "x", "y"],
    (1, 204): ["x", "y"],           # action_kill_position (destroys all at x, y)
    (1, 206): ["object", "perform_events"],
    (1, 207): [],                   # no params (applies to self/other)
    (1, 208): ["x", "y"],
    # Main2 - Sprite/Sound
    (1, 211): ["sprite", "subimage", "speed"],
    (1, 212): ["sound", "loop"],
    (1, 213): ["sound"],
    (1, 214): ["sound"],
    # Control
    (1, 301): ["x", "y", "object"],
    (1, 302): ["object", "count"],
    (1, 303): ["object", "count", "operation"],
    (1, 304): ["sides"],
    (1, 305): ["question"],
    (1, 306): ["expression"],
    (1, 309): ["x", "y", "object"],
    (1, 321): [],  # start_block
    (1, 322): [],  # end_block
    (1, 323): [],  # else
    (1, 324): ["times"],
    (1, 325): [],  # exit
    # Score
    (1, 401): ["value"],            # set_score
    (1, 402): ["value", "operation"],
    (1, 403): ["x", "y", "caption"],
    (1, 411): ["value"],            # set_lives
    (1, 412): ["value", "operation"],
    (1, 413): ["x", "y", "image"],
    (1, 421): ["value"],            # set_health
    (1, 422): ["value", "operation"],
    (1, 423): ["x1", "y1", "x2", "y2", "back_color", "bar_color"],
    (1, 431): ["score", "lives", "health"],
    # Extra
    (1, 501): ["variable", "value"],
    (1, 502): ["variable", "value", "operation"],
    (1, 503): ["variable", "x", "y"],
    # Draw
    (1, 511): ["sprite", "x", "y", "subimage"],
    (1, 512): ["background", "x", "y", "tiled"],
    (1, 513): ["text", "x", "y"],
    (1, 514): ["text", "x", "y", "xscale", "yscale", "angle"],
    (1, 515): ["x1", "y1", "x2", "y2", "filled"],
    (1, 521): ["x1", "y1", "x2", "y2", "filled"],
    (1, 522): ["x1", "y1", "x2", "y2"],
    (1, 523): ["x1", "y1", "x2", "y2", "tip_size"],
    (1, 524): ["color"],
    (1, 525): ["font", "align"],
    (1, 526): ["color"],
    # Code
    (1, 601): ["code"],
    (1, 602): ["script"],
    (1, 603): ["text"],
    (1, 605): ["text"],             # GM7 action_message → comment
    # Rooms
    (1, 701): ["room", "transition"],
    (1, 702): ["transition"],
    (1, 703): ["transition"],
    (1, 704): ["transition"],
    # Timing
    (1, 801): ["alarm_number", "steps"],
    (1, 802): ["timeline", "position", "start", "loop"],
    (1, 803): ["position"],
    (1, 804): ["speed"],
    (1, 805): [],
    (1, 806): [],
    (1, 807): [],
    # Info
    (1, 531): ["effect_type", "x", "y", "size", "color", "where"],
    (1, 808): ["message"],
    (1, 809): [],
    (1, 810): ["url"],
    # Game
    (1, 811): [],
    (1, 812): [],
    (1, 813): ["filename"],
    (1, 814): ["filename"],
    # Resources
    (1, 901): ["sprite", "filename", "frame_count"],
    (1, 902): ["sound", "filename"],
    (1, 903): ["background", "filename"],
    # ---- GM7 action param mappings ----
    (1, 110): [],                          # jump_to_start (no params)
    (1, 222): ["transition"],              # next_room
    (1, 223): ["transition"],              # restart_room
    (1, 224): ["room", "transition"],      # goto_room
    (1, 225): ["transition"],              # previous_room
    (1, 226): [],                          # if_next_room_exists
    (1, 227): [],                          # if_previous_room_exists
    (1, 331): [],                          # restart_game
    (1, 332): [],                          # end_game
    (1, 408): ["expression"],              # action_if
    (1, 410): ["hsnap", "vsnap"],          # test_alignment
    (1, 424): [],                          # start_block (begin group)
    (1, 541): ["sprite", "subimage", "speed"],   # set_sprite
    (1, 542): ["xscale", "yscale", "angle", "mirror"],  # change_sprite
    (1, 543): ["color", "alpha"],          # set_sprite_color
    (1, 551): ["sound", "loop"],           # play_sound
    (1, 552): ["sound"],                   # stop_sound
    (1, 553): ["sound"],                   # check_sound
    (1, 611): ["variable", "value"],       # set_variable
    (1, 612): ["variable", "value", "operation"],  # test_variable
    (1, 709): [],                          # show_highscore
    (1, 710): [],                          # clear_highscore
    (1, 711): ["value"],                   # set_lives
    (1, 712): ["value", "operation"],      # test_lives
    (1, 713): ["x", "y", "image"],         # draw_lives
    (1, 714): ["x", "y", "image"],         # draw_lives (sprite-based variant)
    (1, 721): ["value"],                   # set_health
    (1, 722): ["value", "operation"],      # test_health
    (1, 723): ["x1", "y1", "x2", "y2", "back_color", "bar_color"],  # draw_health_bar
    (1, 731): ["score", "lives", "health"],  # set_window_caption
}


# ============================================================================
# FUNCTION-NAME DISPATCH (GM7/8 authoritative)
# ============================================================================
# GM6 and GM7/8 reuse the same (library_id, action_id) keys for different
# actions — e.g. (1, 107) is `reverse_horizontal` in GM6 but `action_set_gravity`
# in GM7/8. ID-based dispatch alone cannot disambiguate. The GMK file stores
# the action's standard-library function_name (e.g. "action_set_gravity") which
# IS unambiguous, so we prefer it when present and fall back to ID dispatch
# only for actions without a function_name (kind-based control flow, or older
# files).

GM_FUNCTION_NAME_MAP = {
    # ---- Move tab ----
    "action_move":                   "start_moving_direction",
    "action_set_motion":             "set_direction_speed",
    "action_move_point":             "move_towards_point",
    "action_set_hspeed":             "set_hspeed",
    "action_set_vspeed":             "set_vspeed",
    "action_set_gravity":            "set_gravity",
    "action_set_friction":           "set_friction",
    "action_reverse_xdir":           "reverse_horizontal",
    "action_reverse_ydir":           "reverse_vertical",
    "action_move_to":                "jump_to_position",
    "action_move_start":             "jump_to_start",
    "action_move_random":            "jump_to_random",
    "action_snap":                   "snap_to_grid",
    "action_wrap":                   "wrap_around_room",
    "action_move_contact":           "move_to_contact",
    "action_bounce":                 "bounce",
    # ---- Main1 (Objects) ----
    "action_create_object":          "create_instance",
    "action_create_object_motion":   "create_moving_instance",
    "action_create_object_random":   "create_random_instance",
    "action_change_object":          "change_instance",
    "action_kill_object":            "destroy_instance",
    "action_kill_position":          "destroy_at_position",
    # ---- Main2 (Sprite/Sound) ----
    "action_sprite_set":             "set_sprite",
    "action_sprite_transform":       "change_sprite",
    "action_sprite_color":           "set_sprite_color",
    "action_sound":                  "play_sound",
    "action_sound_stop":             "stop_sound",
    "action_if_sound":               "check_sound",
    # ---- Control ----
    "action_if_empty":               "check_empty",
    "action_if_collision":           "if_collision",
    "action_if_object":              "if_collision",   # variant with specific object
    "action_if_number":              "test_instance_count",
    "action_if_variable":            "test_variable",
    "action_if":                     "test_expression",
    "action_if_question":            "test_question",
    "action_if_dice":                "test_chance",
    "action_if_aligned":             "test_alignment",
    # ---- Score / Lives / Health ----
    "action_set_score":              "set_score",
    "action_if_score":               "test_score",
    "action_draw_score":             "draw_score",
    "action_highscore_show":         "show_highscore",
    "action_highscore_clear":        "clear_highscore",
    "action_set_life":               "set_lives",
    "action_if_life":                "test_lives",
    "action_draw_life":              "draw_lives",
    "action_draw_life_images":       "draw_lives",
    "action_set_health":             "set_health",
    "action_if_health":              "test_health",
    "action_draw_health":            "draw_health_bar",
    "action_set_caption":            "set_window_caption",
    # ---- Variable / Code ----
    "action_set_variable":           "set_variable",
    "action_execute_script":         "execute_script",
    # ---- Drawing ----
    "action_draw_sprite":            "draw_sprite",
    "action_draw_background":        "draw_background",
    "action_draw_text":              "draw_text",
    "action_draw_text_scaled":       "draw_scaled_text",
    "action_draw_rectangle":         "draw_rectangle",
    "action_draw_ellipse":           "draw_ellipse",
    "action_draw_line":              "draw_line",
    "action_draw_arrow":             "draw_arrow",
    "action_color":                  "set_draw_color",
    "action_font":                   "set_draw_font",
    "action_fill_color":             "fill_color",
    # ---- Rooms ----
    "action_next_room":              "next_room",
    "action_previous_room":          "previous_room",
    "action_current_room":           "restart_room",
    "action_room_goto":              "goto_room",
    "action_if_next_room":           "if_next_room_exists",
    "action_if_previous_room":       "if_previous_room_exists",
    # ---- Timing / Game ----
    "action_set_alarm":              "set_alarm",
    # GM's "Sleep" (main2 tab): pause the game for N milliseconds. Its
    # (1, 302) id collides with the Control-tab id table below, where 302 is
    # if_object_exists — function-name dispatch (authoritative for GM7/8
    # files) is what routes it correctly. Without this entry, treasure's
    # death event imported its 1500 ms pause as a bogus
    # if_object_exists("1500") conditional that swallowed the monster reset.
    "action_sleep":                  "sleep",
    "action_restart_game":           "restart_game",
    "action_end_game":               "end_game",
    "action_message":                "show_message",   # popup (id=321); inline-comment usage has empty fname
}

# Parameter name lists for function-name-keyed actions.
# Length and order must match the GMK argument_values; index N → params[name[N]].
# Only listed when different from the (library_id, action_id) entry that would
# otherwise be used; entries fall back to GM_ACTION_PARAMS otherwise.
GM_FUNCTION_NAME_PARAMS = {
    "action_move":                   ["directions", "speed"],
    "action_set_motion":             ["direction", "speed"],
    "action_move_point":             ["x", "y", "speed"],
    "action_set_hspeed":             ["hspeed"],
    "action_set_vspeed":             ["vspeed"],
    "action_set_gravity":            ["direction", "gravity"],
    "action_set_friction":           ["friction"],
    "action_move_to":                ["x", "y"],
    "action_move_contact":           ["direction", "max_distance", "against"],
    "action_bounce":                 ["precise", "against"],
    "action_snap":                   ["hsnap", "vsnap"],
    "action_wrap":                   ["direction"],
    # Objects
    "action_create_object":          ["object", "x", "y"],
    "action_create_object_motion":   ["object", "x", "y", "speed", "direction"],
    "action_create_object_random":   ["object1", "object2", "object3", "object4", "x", "y"],
    "action_change_object":          ["object", "perform_events"],
    "action_kill_position":          ["x", "y"],
    # Sprite/Sound
    "action_sprite_set":             ["sprite", "subimage", "speed"],
    "action_sound":                  ["sound", "loop"],
    "action_sound_stop":             ["sound"],
    "action_if_sound":               ["sound"],
    # Control
    "action_if_empty":               ["x", "y", "objects"],
    "action_if_collision":           ["x", "y", "object"],
    "action_if_object":              ["object", "x", "y"],
    "action_if_number":              ["object", "count", "operation"],
    "action_if_variable":            ["variable", "value", "operation"],
    "action_if":                     ["expression"],
    "action_if_question":            ["question"],
    "action_if_dice":                ["sides"],
    "action_if_aligned":             ["hsnap", "vsnap"],
    # Score / Lives / Health
    "action_set_score":              ["value"],
    "action_if_score":               ["value", "operation"],
    "action_draw_score":             ["x", "y", "caption"],
    "action_set_life":               ["value"],
    "action_if_life":                ["value", "operation"],
    "action_draw_life":              ["x", "y", "caption"],
    "action_draw_life_images":       ["x", "y", "image"],
    "action_set_health":             ["value"],
    "action_if_health":              ["value", "operation"],
    "action_draw_health":            ["x1", "y1", "x2", "y2", "back_color", "bar_color"],
    "action_set_caption":            ["score", "score_caption", "lives", "lives_caption", "health", "health_caption"],
    # Variable / Code
    "action_set_variable":           ["variable", "value"],
    "action_execute_script":         ["script"],
    # Drawing
    "action_draw_sprite":            ["sprite", "x", "y", "subimage"],
    "action_draw_text":              ["text", "x", "y"],
    "action_draw_text_scaled":       ["text", "x", "y", "xscale", "yscale", "angle"],
    "action_draw_rectangle":         ["x1", "y1", "x2", "y2", "filled"],
    "action_draw_ellipse":           ["x1", "y1", "x2", "y2", "filled"],
    "action_draw_line":              ["x1", "y1", "x2", "y2"],
    "action_color":                  ["color"],
    "action_font":                   ["font", "align"],
    # Rooms
    "action_room_goto":              ["room", "transition"],
    # Timing / Game
    "action_set_alarm":              ["steps", "alarm_number"],
    # GM sleep args are (milliseconds, redraw); the runtime ignores redraw,
    # so only the first arg is mapped.
    "action_sleep":                  ["milliseconds"],
    "action_message":                ["message"],
}

# action_if_empty / action_if_collision pack a "kind" byte as their third arg:
#   "0" = only solid instances block / count, "1" = all instances.
# pygm2's check_empty wants `objects` as "solid" / "all"; if_collision wants
# `object` as "solid" / "any". Translate here so the runtime sees the strings
# it expects.
GM_COLLISION_KIND_TO_PYGM2 = {
    "check_empty": {"0": "solid", "1": "all"},
    "if_collision": {"0": "solid", "1": "any"},
}

# action_if_variable / action_if_score / action_if_life / action_if_health pack
# the comparison operator as an integer index. The pygm2 runtime expects the
# operator name (equal/less/greater/less_equal/greater_equal/not_equal). Older
# GMK files only ship 0..2; newer GameMaker versions added 3..5.
GM_COMPARISON_OPS = {
    "0": "equal",
    "1": "less",
    "2": "greater",
    "3": "less_equal",
    "4": "greater_equal",
    "5": "not_equal",
}

# pygm2 actions that take an `operation` parameter coming from the GMK integer
# code above. Keep this list narrow so we don't accidentally translate the
# `operation` of unrelated actions that happen to share the param name.
GM_OPERATION_ACTIONS = {
    "test_variable", "test_score", "test_lives", "test_health",
    "test_instance_count",
}


# GM argument kind constants (for resource-reference resolution)
ARG_EXPRESSION = 0
ARG_STRING = 1
ARG_BOTH = 2
ARG_BOOLEAN = 3
ARG_MENU = 4
ARG_SPRITE = 5
ARG_SOUND = 6
ARG_BACKGROUND = 7
ARG_PATH = 8
ARG_SCRIPT = 9
ARG_OBJECT = 10
ARG_ROOM = 11
ARG_FONT = 12
ARG_COLOR = 13
ARG_TIMELINE = 14
ARG_FONT_STRING = 15

# Map argument kind to resource type name (for name resolution)
ARG_KIND_TO_RESOURCE = {
    ARG_SPRITE: "sprites",
    ARG_SOUND: "sounds",
    ARG_BACKGROUND: "backgrounds",
    ARG_PATH: "paths",
    ARG_SCRIPT: "scripts",
    ARG_OBJECT: "objects",
    ARG_ROOM: "rooms",
    ARG_FONT: "fonts",
    ARG_TIMELINE: "timelines",
}


# ============================================================================
# COLOR CONVERSION
# ============================================================================

def gm_color_to_hex(gm_color: int) -> str:
    """
    Convert a GameMaker color integer to a CSS hex string.

    GM stores colors as 0x00BBGGRR (BGR format).
    Returns "#RRGGBB".
    """
    r = gm_color & 0xFF
    g = (gm_color >> 8) & 0xFF
    b = (gm_color >> 16) & 0xFF
    return f"#{r:02x}{g:02x}{b:02x}"
