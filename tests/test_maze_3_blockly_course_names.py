"""The maze_3 Blockly course quotes the blocks exactly (docs/MAZE_3_BLOCKLY_COURSE_PLAN.md).

The block texts come from the real Object Editor Blockly page, per language
(tools/maze_3_blockly_assets.py writes them to block_labels.json beside the
pictures). Here:

* block_labels.json and the block pictures cover every maze_3 event the
  lessons show, in EN and FR;
* every block a lesson teaches appears in its student handout and teacher
  guide under its name as the page shows it in that language (emoji aside);
* block_labels.json is what the page shows today (re-rendered from the real
  page; skipped where QtWebEngine can't run).
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

spec = importlib.util.spec_from_file_location("maze_3_blockly_assets", ROOT / "tools" / "maze_3_blockly_assets.py")
assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)

COURSE = assets.COURSE
LANGS = assets.LANGS

# lesson folder -> block types the lesson teaches (the handouts name each one)
TAUGHT = {
    "01_start_room": ["event_create", "score_set", "custom_set_window_caption", "lives_set", "custom_play_music",
                      "event_keyboard_held", "room_goto_next", "custom_restart_game"],
    "02_level1_grid_walls": ["event_keyboard_held", "custom_test_alignment", "move_direction",
                             "event_keyboard_nokey", "event_collision", "move_snap_to_grid"],
    "03_level1_score_goal": ["event_collision", "instance_destroy", "event_destroy", "score_add", "custom_play_sound",
                             "room_if_next_exists", "room_goto_next", "output_message", "custom_show_highscore",
                             "custom_restart_game", "event_draw", "custom_set_draw_font", "custom_set_draw_color",
                             "draw_score", "draw_text", "draw_lives", "event_other", "event_keyboard_held",
                             "lives_add", "room_restart", "event_keyboard_press", "room_if_previous_exists",
                             "room_goto_previous"],
    "04_level2_doors": ["event_step", "custom_test_instance_count", "custom_start_block", "custom_play_sound",
                        "instance_destroy", "custom_end_block", "event_collision"],
    "05_level3_monsters": ["event_create", "move_direction", "event_collision", "reverse_horizontal",
                           "reverse_vertical", "custom_set_direction_speed", "custom_check_empty",
                           "custom_exit_event", "custom_play_sound", "lives_add", "room_restart"],
    "06_level4_bombs": ["event_collision", "custom_play_sound", "custom_change_instance", "instance_destroy",
                        "event_create", "move_jump_to", "custom_destroy_at_position", "event_other"],
    "07_level5_blocks": ["event_collision", "custom_check_empty", "custom_start_block", "custom_play_sound",
                         "move_jump_to", "custom_end_block", "custom_else_action", "custom_if_collision",
                         "instance_destroy_other", "instance_destroy", "custom_comment", "move_snap_to_grid"],
}


def _labels():
    return json.loads(assets.LABELS.read_text(encoding="utf-8"))


def block_names(lang):
    """block type -> its name in that language, emoji and trailing colon stripped."""
    out = {}
    for events in _labels()[lang].values():
        for blocks in events.values():
            for b in blocks:
                if b["name"]:
                    out[b["type"]] = plain(b["name"])
    return out


def plain(name):
    """'🔍 Check Empty' -> 'Check Empty'; 'Jump to x:' -> 'Jump to x'."""
    name = re.sub(r"^[^\w«“\"']+", "", name)        # leading emoji/symbols
    return name.rstrip(" :").strip()


def test_labels_cover_every_event_in_both_languages():
    labels = _labels()
    assert sorted(labels) == sorted(LANGS)
    for lang in LANGS:
        for obj, event, key in assets.picture_jobs():
            blocks = labels[lang][obj][assets.stem(obj, event, key).split("__", 1)[1]]
            assert blocks and blocks[0]["depth"] == 0 and blocks[0]["type"].startswith("event_"), (lang, obj, event)


def test_the_two_languages_show_the_same_blocks():
    labels = _labels()
    for obj, events in labels["en"].items():
        for event, blocks in events.items():
            fr = labels["fr"][obj][event]
            assert [(b["type"], b["depth"]) for b in blocks] == [(b["type"], b["depth"]) for b in fr], (obj, event)


def test_french_block_names_are_french():
    en, fr = block_names("en"), block_names("fr")
    same = {t for t in en if t in fr and en[t] == fr[t]}
    assert not same, same


def test_every_lesson_has_its_block_pictures_and_nothing_else():
    for lesson in assets.LESSONS:
        folder = COURSE / lesson
        wanted = {assets.picture_name(o, e, k, lang) for o, e, k in assets.picture_jobs()
                  if assets.shown_in(lesson, o, e) for lang in LANGS}
        assert wanted, lesson
        assert {p.name for p in folder.glob("blocks_*.png")} == wanted, lesson


def test_lesson_1_has_the_editor_screenshot():
    for lang in LANGS:
        assert (COURSE / assets.EDITOR_SHOT[0] / assets.editor_name(lang)).is_file()


def test_every_lesson_spec_names_real_events():
    jobs = assets.picture_jobs()
    for lesson, specs in assets.LESSONS.items():
        for spec in specs:
            obj, _, prefix = spec.partition(":")
            assert any(o == obj and e.startswith(prefix) for o, e, _ in jobs), (lesson, spec)


def test_plain_strips_emoji_and_colon():
    assert plain("❓▦ Test Grid Alignment") == "Test Grid Alignment"
    assert plain("🔍 Vérifier Vide") == "Vérifier Vide"
    assert plain("Sauter à x:") == "Sauter à x"
    assert plain("Autre événement :") == "Autre événement"


@pytest.mark.parametrize("lesson", sorted(TAUGHT))
@pytest.mark.parametrize("lang", LANGS)
def test_lessons_name_each_block_as_the_page_does(lesson, lang):
    names = block_names(lang)
    for kind in ("student", "teacher"):
        text = (COURSE / lesson / f"{kind}.{lang}.md").read_text(encoding="utf-8")
        missing = [names[t] for t in TAUGHT[lesson] if names[t] not in text]
        assert not missing, (lesson, kind, lang, missing)


def _webengine_runs():
    try:
        import PySide6.QtWebEngineWidgets  # noqa: F401
    except Exception:
        return False
    from editors.object_editor.blockly_widget import qtwebengine_missing_libraries
    return not qtwebengine_missing_libraries()


@pytest.mark.skipif(not _webengine_runs(), reason="QtWebEngine can't run here")
@pytest.mark.parametrize("lang", LANGS)
def test_block_labels_are_what_the_page_shows_today(lang):
    fresh, _ = assets.render_labels(lang)
    assert fresh == _labels()[lang], "run: python tools/maze_3_blockly_assets.py"
