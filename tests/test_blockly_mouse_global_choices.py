"""The Blockly mouse block offers the Global (click anywhere) choices.

A button event without "(anywhere)" only runs while the cursor is over the
instance's own sprite, so an object with no sprite (Tutorial 10's obj_game,
the match3 grid managers) needs the Global choice. Both definitions of the
block (the stand-alone blocks file and the workspace page) must offer it,
the saved key must be the one the runtime dispatches, and every language
must label it.
"""
import re
from pathlib import Path

from runtime.input_handler import MOUSE_EVENT_KEYS

ROOT = Path(__file__).resolve().parent.parent
BLOCKLY = ROOT / "editors" / "object_editor" / "blockly"
GLOBAL_CHOICES = {
    "left_global_press": "Left Button Pressed (anywhere)",
    "left_global_release": "Left Button Released (anywhere)",
    "right_global_press": "Right Button Pressed (anywhere)",
    "right_global_release": "Right Button Released (anywhere)",
}
LANGUAGES = ["fr", "de", "it", "pl", "uk", "ru", "sl", "es", "pt", "ja", "zh"]


def _mouse_block(path):
    text = path.read_text(encoding="utf-8")
    start = text.index("Blockly.Blocks['event_mouse']")
    return text[start:text.index("};", start)]


def test_both_block_definitions_offer_the_global_choices():
    for name in ("blockly_blocks.js", "blockly_workspace.html"):
        block = _mouse_block(BLOCKLY / name)
        for value, label in GLOBAL_CHOICES.items():
            assert re.search(r'\[(?:blockText\()?"%s"\)?, "%s"\]'
                             % (re.escape(label), value), block), (name, value)


def test_the_saved_keys_are_global_runtime_events():
    for value in GLOBAL_CHOICES:
        kind, button, scope = MOUSE_EVENT_KEYS["mouse_" + value]
        assert scope == "global"
        assert button == value.split("_")[0]
        assert kind == value.rsplit("_", 1)[1]


def test_every_language_labels_the_global_choices():
    text = (BLOCKLY / "blockly_i18n.js").read_text(encoding="utf-8")
    # The file holds several groups of per-language tables; use the one
    # that carries the mouse block's own labels.
    heads = [(m.start(), m.group(1))
             for m in re.finditer(r"^    '([a-z]{2})': \{", text, re.M)]
    bounds = [h[0] for h in heads] + [len(text)]
    starts = {}
    for i, (start, lang) in enumerate(heads):
        if '"Left Button Pressed":' in text[start:bounds[i + 1]]:
            starts[lang] = (start, bounds[i + 1])
    assert set(LANGUAGES) <= set(starts)
    for lang in LANGUAGES:
        table = text[starts[lang][0]:starts[lang][1]]
        for label in GLOBAL_CHOICES.values():
            m = re.search(r'"%s": "([^"]+)"' % re.escape(label), table)
            assert m, (lang, label)
            assert m.group(1) != label and "anywhere" not in m.group(1), (lang, label)
    fr = text[starts["fr"][0]:starts["fr"][1]]
    assert "Bouton gauche appuyé (n'importe où)" in fr
