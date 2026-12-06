"""The maze_3 course quotes the IDE exactly (docs/MAZE_3_COURSE_PLAN.md): every
event and action a lesson teaches appears in its student handout and teacher
guide under the name the IDE shows in that language (core.ui_names, the same
tables the Events panel and the action dialogs use). A renamed action, or a
handout that invents a name, fails here.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
COURSE = ROOT / "docs" / "handouts" / "courses" / "maze_3"

# lesson folder -> (events, actions) the lesson teaches
TAUGHT = {
    "01_start_room": (["create", "keyboard"],
                      ["set_score", "set_window_caption", "set_lives", "play_music", "next_room", "restart_game"]),
    "02_level1_grid_walls": (["keyboard"],
                             ["test_alignment", "start_moving_direction", "snap_to_grid"]),
    "03_level1_score_goal": (["destroy", "draw", "no_more_lives", "keyboard_press"],
                             ["destroy_instance", "set_score", "play_sound", "if_next_room_exists", "next_room",
                              "show_message", "show_highscore", "restart_game", "set_draw_font", "set_draw_color",
                              "draw_score", "draw_text", "draw_lives", "set_lives", "restart_room",
                              "if_previous_room_exists"]),
    "04_level2_doors": (["step"],
                        ["test_instance_count", "start_block", "end_block", "play_sound", "destroy_instance"]),
    "05_level3_monsters": (["create"],
                           ["start_moving_direction", "reverse_horizontal", "reverse_vertical", "set_direction_speed",
                            "check_empty", "exit_event", "play_sound", "set_lives", "restart_room"]),
    "06_level4_bombs": (["animation_end", "create"],
                        ["change_instance", "destroy_at_position", "jump_to_position", "play_sound",
                         "destroy_instance"]),
    "07_level5_blocks": ([],
                         ["check_empty", "start_block", "play_sound", "jump_to_position", "end_block",
                          "else_action", "if_collision", "destroy_instance", "comment", "snap_to_grid"]),
}

# lesson folder -> Events-panel wordings the lesson quotes, as (English source, argument):
# each must appear in the student handout as the panel shows it in that language.
PANEL = {
    "02_level1_grid_walls": [("\U0001f4a5 Collision with {0}", "wall_corner"), ("Right Arrow", None),
                             ("Left Arrow", None), ("<No Key>", None)],
    "03_level1_score_goal": [("\U0001f4a5 Collision with {0}", "obj_person")],
    "05_level3_monsters": [("\U0001f4a5 Collision with {0}", "wall_corner"),
                           ("\U0001f4a5 Collision with {0}", "monster_all")],
    "06_level4_bombs": [("\U0001f4a5 Collision with {0}", "obj_person")],
    "07_level5_blocks": [("\U0001f4a5 Collision with {0}", "obj_person"),
                         ("\U0001f4a5 Collision with {0}", "obj_block"),
                         ("\U0001f4a5 Collision with {0}", "wall_corner")],
}


@pytest.fixture(scope="module")
def names():
    from events.plugin_loader import load_all_plugins
    load_all_plugins()
    from events.action_types import ACTION_TYPES
    from events.event_types import get_event_type
    from core.ui_names import action_label, event_label

    def lookup(kind, key, lang):
        if kind == "event":
            return event_label(get_event_type(key), lang=lang)
        return action_label(ACTION_TYPES[key], lang=lang)
    return lookup


def test_every_lesson_folder_is_listed():
    folders = sorted(p.name for p in COURSE.glob("[0-9][0-9]_*") if (p / "student.en.md").is_file())
    assert folders == sorted(TAUGHT)


@pytest.mark.parametrize("lesson", sorted(TAUGHT))
@pytest.mark.parametrize("lang", ["en", "fr"])
@pytest.mark.parametrize("doc", ["student", "teacher"])
def test_the_lesson_uses_the_ides_names(names, lesson, lang, doc):
    text = (COURSE / lesson / f"{doc}.{lang}.md").read_text(encoding="utf-8")
    events, actions = TAUGHT[lesson]
    missing = [names("event", e, lang) for e in events if names("event", e, lang) not in text]
    missing += [names("action", a, lang) for a in actions if names("action", a, lang) not in text]
    assert not missing, f"{lesson}/{doc}.{lang}.md does not name: {missing}"


@pytest.fixture(scope="module")
def panel_fr():
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QCoreApplication, QTranslator
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    translator = QTranslator()
    assert translator.load(str(ROOT / "translations" / "pygm2_fr.qm"))
    app.installTranslator(translator)
    yield lambda src: QCoreApplication.translate("ObjectEventsPanel", src)
    app.removeTranslator(translator)


@pytest.mark.parametrize("lesson", sorted(PANEL))
def test_the_lesson_quotes_the_events_panel(panel_fr, lesson):
    for lang in ("en", "fr"):
        text = (COURSE / lesson / f"student.{lang}.md").read_text(encoding="utf-8")
        for source, arg in PANEL[lesson]:
            shown = source if lang == "en" else panel_fr(source)
            if lang == "fr":
                assert shown != source, f"no French for {source!r}"
            if arg is not None:
                shown = shown.format(arg)
            shown = shown.replace("\U0001f4a5 ", "")      # the icon is not written in the handouts
            assert shown in text, f"{lesson}/student.{lang}.md: {shown!r}"
