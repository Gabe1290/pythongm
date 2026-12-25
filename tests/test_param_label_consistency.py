"""A parameter label left as the English word must not contradict the language's own action names.

Found by the Blockly toolbox screenshot pass (docs/OPEN_WORK_2026-12-25.md, Q3): German blocks
read "Klang abspielen  Sound:", Italian "Imposta la linea temporale  Timeline:", French
"Définir le frottement  Friction:" -- the label was the untranslated English word although the
same language translates that word in every action that uses it. A label equal to its English key
is fine when it is a real cognate (French "Direction", German "Radius"); it is wrong when the
language's names for the actions built around that word never use it.
"""
from config.ui_names import LANGUAGES, language_table
from events.action_types import ACTION_TYPES
from events.plugin_loader import load_all_plugins


def _english_action_names():
    load_all_plugins()
    names = {}
    for key, action in ACTION_TYPES.items():
        name = getattr(action, "display_name", None)
        if name is None and isinstance(action, dict):
            name = action.get("display_name")
        if name:
            names[key] = name
    return names


def contradictions(english, table):
    """(label, [translated action names]) for every label kept in English that the language's
    action names, wherever the English names contain the word, never use."""
    actions = table.get("core.action", {})
    found = []
    for key, text in table.get("core.param", {}).items():
        if key != text or len(key) < 4:
            continue
        word = key.lower()
        ids = [a for a, name in english.items() if word in name.lower() and a in actions]
        if ids and not any(word in actions[a].lower() for a in ids):
            found.append((key, [actions[a] for a in ids]))
    return found


def test_no_english_label_contradicts_the_action_names():
    english = _english_action_names()
    bad = {lang: contradictions(english, language_table(lang)) for lang in LANGUAGES}
    bad = {lang: items for lang, items in bad.items() if items}
    assert not bad, bad


def test_the_check_catches_an_english_label():
    english = {"play_sound": "Play Sound"}
    table = {"core.action": {"play_sound": "Klang abspielen"}, "core.param": {"Sound": "Sound"}}
    assert contradictions(english, table) == [("Sound", ["Klang abspielen"])]
    table["core.param"]["Sound"] = "Klang"
    assert contradictions(english, table) == []
