"""Text of the notice shown when Next Room runs in the last room or Previous
Room in the first one (the action does nothing; the game says so).

One source for all three targets: the desktop runtime formats it as the game
runs (GameRunner.show_room_end_notice); the HTML5 and Kivy exporters bake
``room_end_notice_templates`` in the export language into the game, which fills
in the room and object names. Action names come from the IDE's own name
tables (core.ui_names), so they read like the Events list. No Qt, no pygame.
"""
from config.blockly_translations import get_runtime_translation

# English text (translations: RUNTIME_TRANSLATIONS in config/blockly_translations.py).
ROOM_END_ENGLISH = {
    'ROOM_END_NEXT': '{action}: "{room}" is the last room, so nothing happens',
    'ROOM_END_PREVIOUS': '{action}: "{room}" is the first room, so nothing happens',
    'ROOM_END_HINT': 'Check first with "{test}".',
}

_ACTIONS = {
    "next": ("ROOM_END_NEXT", "next_room", "Next Room", "if_next_room_exists", "If Next Room Exists"),
    "previous": ("ROOM_END_PREVIOUS", "previous_room", "Previous Room",
                 "if_previous_room_exists", "If Previous Room Exists"),
}

# How long the notice stays up: frames on desktop, seconds in the exports.
NOTICE_FRAMES = 180
NOTICE_SECONDS = 3.0


def _text(key, language):
    text = get_runtime_translation(key, language)
    return ROOM_END_ENGLISH[key] if text == key else text


def _action_name(key, english, language):
    if language == "en":
        return english
    try:
        from core.ui_names import _lookup
        return _lookup("core.action", key, language) or english
    except Exception:
        return english


def room_end_notice_templates(direction, language="en"):
    """``[first line, hint]`` with the action names filled in and ``{room}``
    left for the game to fill; the game appends `` (object)`` to the first line."""
    template, action_key, action_en, test_key, test_en = _ACTIONS[direction]
    language = language or "en"
    first = _text(template, language).format(
        action=_action_name(action_key, action_en, language), room="{room}")
    hint = _text("ROOM_END_HINT", language).format(test=_action_name(test_key, test_en, language))
    return [first, hint]


def room_end_notice_lines(direction, room, requester=None, language="en"):
    """The notice for ``room``, naming ``requester`` (the object that asked)."""
    first, hint = room_end_notice_templates(direction, language)
    first = first.replace("{room}", str(room))
    if requester:
        first += f" ({requester})"
    return [first, hint]


def room_end_notices_for_export(language="en", placeholder="%ROOM%"):
    """``{"next": [...], "previous": [...]}`` for an exported game, with the
    room written ``placeholder`` (the exports fill it in and append the object)."""
    return {direction: [line.replace("{room}", placeholder)
                        for line in room_end_notice_templates(direction, language)]
            for direction in _ACTIONS}
