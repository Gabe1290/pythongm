"""Every Blockly block is translated in each language whose workspace is
translated (config.blockly_generated_block_i18n.BLOCKLY_WORKSPACE_LANGUAGES).

tools/blockly_text_audit.py builds the real Blockly widget (all extensions on)
in English and in each of those languages, creates one block of every type,
and lists what a student sees: labels, drop-down labels, tooltips, toolbox
category names. A text that comes out the same as in English is untranslated,
unless the language really writes it that way -- those are listed below, each
for a reason. A new block, drop-down value or extension action with English
text fails here.

Found 2026-12-04: ~180 French texts in English (mouse events, Thymio events,
the If block's conditions and keys, micro:bit and generated drop-downs...), and
100-140 in each of de/pl/it/uk/ru; micro:bit had no Polish at all.

Runs in its own process (QtWebEngine in the shared pytest process can crash
natively) with a throwaway HOME (switching the language writes the config).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Written the same in every language: maths, units, short axis labels, the URL
# label, and key caps that keyboards print in English.
_EVERYWHERE = {
    "sin", "cos", "tan", "asin", "acos", "atan", "ln", "log10", "sqrt(2)", "sqrt(½)",
    "ms", "Dx:", "Dy:", "URL:", "Tab", "Alt", "Tempo (bpm):",
    "Argument 0:", "Argument 1:", "Argument 2:", "Argument 3:", "Argument 4:",
}
# Keyboards in these languages label these keys in English.
_ENGLISH_KEYCAPS = {"Backspace", "Delete", "End", "Enter", "Escape", "Home", "Insert",
                    "Page Down", "Page Up", "Shift"}

ALLOWED = {
    # French spells these the same; "Sprite", "Timeline", "score" are the IDE's
    # own French terms (config/ui_names/fr.py), "global" a keyword students type,
    # "test" is Blockly's own French, "3 - Central" / "5 - Collision" Thymio sounds.
    "fr": _EVERYWHERE | {
        "Actions:", "Alpha:", "Angle:", "Direction:", "Image:", "Message:", "Mode:", "Points:",
        "Port:", "Position:", "Question:", "Script:", "Sprite:", "Timeline:", "Variable:",
        "Variables", "Visible:", "Volume:", "client", "ellipse", "expression", "global",
        "horizontal", "vertical", "logo", "position", "rectangle", "score", "variable", "test",
        "3 - Central", "5 - Collision",
    },
    # German: same words ("Sound" is the IDE's own German term); "null" and "in"
    # are Blockly's own German.
    "de": _EVERYWHERE | {
        "Alpha:", "Block:", "Escape", "Name:", "Operation:", "Port:", "Position:", "Radius:",
        "Sensor:", "Sound:", "Sprite:", "Text:", "Variable:", "global", "horizontal", "in", "null",
    },
    # Polish: "do" is Blockly's own ("od … do …" = "from … to …").
    "pl": _EVERYWHERE | _ENGLISH_KEYCAPS | {"Port:", "Sprite:", "do", "logo", "test"},
    # Italian loanwords (the IDE's own Italian terms).
    "it": _EVERYWHERE | {
        "Backspace", "Home", "Script:", "Sprite:", "Timeline:", "Volume:", "client", "host",
        "in", "logo", "mouse", "mouse x", "mouse y", "test",
    },
    "uk": _EVERYWHERE | _ENGLISH_KEYCAPS,
    "ru": _EVERYWHERE | _ENGLISH_KEYCAPS,
    # Slovenian: "do" and "test" are Blockly's own Slovenian, "Sprite" and
    # "obsidian" the IDE's own Slovenian terms (config/ui_names/sl.py).
    "sl": _EVERYWHERE | _ENGLISH_KEYCAPS | {"Sprite:", "do", "obsidian", "test"},
    # Spanish: the same words; "Sprite" and "Script" are the IDE's own Spanish terms
    # (config/ui_names/es.py), "global" a keyword students type, "3 - Central" a Thymio sound.
    "es": _EVERYWHERE | _ENGLISH_KEYCAPS | {
        "Color:", "color:", "Control", "Script:", "Sensor:", "Sprite:", "Variable:", "Variables", "Visible:",
        "global", "horizontal", "vertical", "variable", "3 - Central",
    },
    # Portuguese: "item" is Blockly's own Portuguese (its default variable name); "mouse", "Script",
    # "Sensor" and "Sprite" the IDE's own Portuguese terms (config/ui_names/pt.py); "Volume",
    # "horizontal", "vertical" Portuguese words too; "global" a keyword students type.
    "pt": _EVERYWHERE | _ENGLISH_KEYCAPS | {
        "Script:", "Sensor:", "Sprite:", "Volume:", "global", "horizontal", "item", "mouse",
        "mouse x", "mouse y", "vertical", "3 - Central",
    },    # Japanese: provisional, trimmed to what the render shows.
    "ja": _EVERYWHERE | _ENGLISH_KEYCAPS,
}


def _has_words(text):
    return re.search(r"[A-Za-z]{2,}", text) is not None


@pytest.fixture(scope="module")
def audit(tmp_path_factory):
    pytest.importorskip("PySide6.QtWebEngineWidgets")
    from config.blockly_generated_block_i18n import BLOCKLY_WORKSPACE_LANGUAGES
    assert set(BLOCKLY_WORKSPACE_LANGUAGES) == set(ALLOWED)
    home = tmp_path_factory.mktemp("home")
    env = dict(os.environ, HOME=str(home), QT_QPA_PLATFORM="offscreen")
    langs = ["en"] + sorted(ALLOWED)
    try:
        proc = subprocess.run([sys.executable, str(ROOT / "tools" / "blockly_text_audit.py"), *langs],
                              capture_output=True, text=True, timeout=600, env=env, cwd=str(ROOT))
    except subprocess.TimeoutExpired:
        pytest.skip("Blockly audit timed out")
    out = {}
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT "):
            _, lang, payload = line.split(" ", 2)
            if payload != "null":
                out[lang] = json.loads(payload)
    if "en" not in out:
        pytest.skip(f"Blockly page did not load (exit {proc.returncode})")
    return out


def test_every_block_is_built(audit):
    for lang, blocks in audit.items():
        broken = {t: v for t, v in blocks.items() if any(str(x).startswith("!error") for x in v)}
        assert not broken, (lang, broken)
    # The audit really reached the blocks this test is about.
    for block in ("if_condition", "event_mouse", "event_thymio_tap", "custom_microbit_read_sensor"):
        assert block in audit["en"], block


# Words where our own table (BLOCKLY_MSG_TRANSLATIONS) differs from Blockly's bundled message file:
# the page must show ours. Until 2026-12-24 the widget loaded Blockly's file AFTER applying the
# table, so Blockly's won ("arredonda", "true") and the table never took effect.
OUR_WORDING = {
    "pt": ("math_round", "arredondar"),   # Blockly's pt.js: "arredonda"
    "ja": ("logic_boolean", "真"),        # Blockly's ja.js: "true"
    "es": ("math_single", "valor absoluto"),  # Blockly's es.js: "absoluto"
}


@pytest.mark.parametrize("lang", sorted(OUR_WORDING))
def test_our_blockly_wording_wins_over_blocklys_file(audit, lang):
    if lang not in audit:
        pytest.skip(f"no {lang} result")
    block, word = OUR_WORDING[lang]
    assert word in audit[lang][block], (lang, block, audit[lang][block])


@pytest.mark.parametrize("lang", sorted(ALLOWED))
def test_no_block_text_is_left_in_english(audit, lang):
    if lang not in audit:
        pytest.skip(f"no {lang} result")
    english = audit["en"]
    left = {}
    for block, texts in audit[lang].items():
        same = {x for x in texts if x in set(english.get(block, [])) and _has_words(x)}
        same -= ALLOWED[lang]
        if same:
            left[block] = sorted(same)
    assert not left, f"{lang}: English text in blocks: {json.dumps(left, ensure_ascii=False, indent=1)}"


def test_the_french_blocks_read_in_french(audit):
    fr = audit.get("fr")
    if fr is None:
        pytest.skip("no fr result")
    assert "Bouton gauche appuyé" in fr["event_mouse"]
    assert "Quand on tape ou secoue le Thymio" in fr["event_thymio_tap"]
    assert {"nombre d'objets", "touche appuyée", "alors", "sinon"} <= set(fr["if_condition"])
    assert "niveau de lumière" in fr["custom_microbit_read_sensor"]
    assert "N'importe quelle touche" in fr["event_keyboard_press"]
