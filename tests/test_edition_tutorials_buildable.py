"""Every tutorial an edition shows must be buildable from that edition's
Blockly toolbox (2026-11-18).

Students doing Pong in the Beginner edition could not find Draw Variable to
show each player's score: Beginner shows the same tutorials as Junior, but
only Junior's block set had ever been derived from them. This test derives
what each tutorial uses from its reference project
(tools/tutorial_reference_projects.py, the same builders the tutorial truth
tests run through the real engine) and checks it against every edition.

Extension actions (raycast, file-exchange multiplayer, ...) are skipped: the
toolbox shows them whenever their extension is active, whatever the preset
(config/toolbox_visibility.visible_actions).
"""
import inspect
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest

from config.blockly_config import PRESETS, BlocklyConfig
from config.editions import EDITIONS

# Runtime action names the builders use that differ from the block name.
ACTION_ALIASES = {"end_game": "game_end", "move_grid": "grid_move"}  # action name -> block

# Tutorial folder -> reference-project builder. 01 builds nothing; 17
# (micro:bit) is extension-only.
BUILDERS = {
    "02_first_game": "build_t02", "03_pong": "build_t03",
    "04_breakout": "build_t04", "05_sokoban": "build_t05",
    "06_maze": "build_t06", "07_platformer": "build_t07",
    "08_lunar_lander": "build_t08", "09_catch_the_coins": "build_t09",
    "10_file_exchange_multiplayer": "build_t10",
    "11_raycast_first_steps": "build_t11", "12_raycast_textures": "build_t12",
    "13_raycast_goals_monsters": "build_t13", "14_raycast_hud_minimap": "build_t14",
    "15_fruit_fusion": "build_t15", "16_fruit_basket": "build_t16",
}
ALL_FOLDERS = sorted(BUILDERS) + ["01_getting_started", "17_microbit_intro"]

_cache = {}


def _core_blocks_used(folder):
    """Block types of the core (non-extension) actions the tutorial uses,
    across every phase its builder supports."""
    if folder in _cache:
        return _cache[folder]
    from tools import tutorial_reference_projects as t
    from events.action_types import ACTION_TO_BLOCKLY_MAP
    from events.plugin_loader import extension_for_action, load_all_plugins

    load_all_plugins()
    actions = set()

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("action"), str):
                actions.add(o["action"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    blocks = set()
    name = BUILDERS.get(folder)
    if name:
        fn = getattr(t, name)
        phases = range(1, 6) if "phase" in inspect.signature(fn).parameters else [None]
        for phase in phases:
            root = Path(tempfile.mkdtemp())
            try:
                fn(root, phase=phase) if phase else fn(root)
            except Exception:
                continue  # phase not offered by this tutorial
            for f in [root / "project.json", *root.glob("objects/*.json")]:
                if f.exists():
                    walk(json.loads(f.read_text(encoding="utf-8")))
        blocks = {ACTION_ALIASES.get(a, ACTION_TO_BLOCKLY_MAP.get(a, a))
                  for a in actions if not extension_for_action(a)}
    _cache[folder] = blocks
    return blocks


def _edition_folders(edition):
    folders = edition["tutorial_folders"]
    return ALL_FOLDERS if folders is None else folders


def test_every_tutorial_folder_is_mapped():
    tutorials = Path(__file__).parent.parent / "Tutorials"
    real = {p.name for p in tutorials.iterdir() if p.is_dir() and p.name[:2].isdigit()}
    assert real == set(ALL_FOLDERS), "add the new tutorial to BUILDERS / ALL_FOLDERS"


@pytest.mark.parametrize("edition_key", sorted(EDITIONS))
def test_edition_offers_every_block_its_tutorials_use(edition_key):
    edition = EDITIONS[edition_key]
    enabled = PRESETS[edition["default_blockly_preset"]].enabled_blocks
    missing = {}
    for folder in _edition_folders(edition):
        gap = _core_blocks_used(folder) - enabled
        if gap:
            missing[folder] = sorted(gap)
    assert not missing, (
        f"{edition_key} edition shows tutorials its toolbox can't build: {missing}")


def test_beginner_offers_everything_junior_does():
    """Beginner shows every tutorial Junior does (plus Sokoban and Tic-Tac-Toe);
    Junior's set also covers blocks the lesson pages name that the builders
    express another way."""
    assert set(EDITIONS["junior"]["tutorial_folders"]) <= set(EDITIONS["beginner"]["tutorial_folders"])
    missing = set(BlocklyConfig.JUNIOR_BLOCKS) - PRESETS["beginner"].enabled_blocks
    assert not missing, f"beginner lacks junior blocks: {sorted(missing)}"


def test_pong_score_display_block_is_in_beginner():
    """The reported case: Tutorial 3 phase 3 draws each player's score."""
    assert "draw_variable" in PRESETS["beginner"].enabled_blocks


def _save_old_config(tmp_path, monkeypatch, preset_name, drop):
    import config.blockly_config as bc
    path = tmp_path / "blockly_config.json"
    monkeypatch.setattr(bc, "get_config_path", lambda: path)
    old = PRESETS["beginner"].to_dict()
    old["preset_name"] = preset_name
    old["enabled_blocks"] = [b for b in old["enabled_blocks"] if b not in drop]
    path.write_text(json.dumps(old), encoding="utf-8")
    return bc, path


def test_a_saved_beginner_config_gains_the_new_blocks(tmp_path, monkeypatch):
    """A machine that saved the beginner preset before the fix must not keep
    the old toolbox (a project with no preset of its own reads it)."""
    bc, path = _save_old_config(tmp_path, monkeypatch, "beginner",
                                {"draw_variable", "room_goto"})
    loaded = bc.load_config()
    assert {"draw_variable", "room_goto"} <= loaded.enabled_blocks
    assert "draw_variable" in json.loads(path.read_text(encoding="utf-8"))["enabled_blocks"]


def test_a_teachers_custom_config_is_left_alone(tmp_path, monkeypatch):
    bc, _ = _save_old_config(tmp_path, monkeypatch, "custom", {"draw_variable"})
    assert "draw_variable" not in bc.load_config().enabled_blocks


# --- Student handouts name the blocks as the Beginner toolbox shows them ---

HANDOUTS = Path(__file__).parent.parent / "docs" / "handouts"

# Wording the Beginner handouts used for blocks that read differently in the
# editor (checked 2026-11-18 against the real Blockly page, EN + FR). In a
# French IDE "Set variable" and the If block stay English, Go to room is
# "Aller au niveau", Step is "À chaque étape", and so on.
STALE_LABELS = {
    "en": ["*Start moving in direction", "*Bounce against solid objects*", "*Show Highscore*",
           "*If held_level equals", "*Otherwise*", "*If count of*", "Create instance of",
           "**Other Events > No More Lives**", "**Create**", "**Draw**", "**Step**",
           "**Alarm 0**", "**Collision with ", "Show Highscore", "*Otherwise*",
           "*If held_level", "test expression) block"],
    "fr": ["*Définir variable*", "*Définir la variable", "*Commencer à se déplacer",
           "*Rebondir contre", "*Si held_level", "*Sinon*", "*Si le nombre de",
           "*Aller à la salle", "Redémarrer la salle", "*Dessiner le score",
           "*Dessiner du texte*", "Créer une instance de", "**Autres événements >",
           "*Afficher le tableau des meilleurs scores*", "**Création**", "**Dessin**",
           "**Pas**", "**Alarme 0**", "**En collision avec ", "Afficher un message",
           "Afficher le tableau des meilleurs scores", "événement Pas", " pas par seconde",
           "90 pas", "*Set variable*", "*Otherwise*", "*Sinon*", "branche *Si*"],
}


def _beginner_handouts():
    """Student handouts, worksheets, answer keys (what students' answers are
    marked against) and teacher guides of every tutorial the Beginner
    edition shows."""
    for folder in EDITIONS["beginner"]["tutorial_folders"]:
        for kind in ("student", "worksheet", "answer_key", "teacher"):
            for lang in ("en", "fr"):
                path = HANDOUTS / folder / f"{kind}.{lang}.md"
                if path.exists():
                    yield f"{folder}/{kind}", lang, path.read_text(encoding="utf-8")


@pytest.mark.parametrize("folder,lang,text", list(_beginner_handouts()),
                         ids=lambda v: v if isinstance(v, str) and len(v) < 40 else "")
def test_beginner_handout_uses_the_real_block_names(folder, lang, text):
    found = [s for s in STALE_LABELS[lang] if s in text]
    assert not found, f"{folder} ({lang}) names blocks the editor doesn't show: {found}"


@pytest.mark.parametrize("folder,lang,text", list(_beginner_handouts()),
                         ids=lambda v: v if isinstance(v, str) and len(v) < 40 else "")
def test_beginner_handout_needs_no_block_configuration(folder, lang, text):
    """Every block a Beginner handout uses is already on; Junior even hides
    the dialog."""
    for phrase in ("Configure Action Blocks", "Configurer les blocs"):
        assert phrase not in text, f"{folder} ({lang})"


def _event_blocks_used(folder):
    """Block types of the core events the tutorial's reference project uses
    (an "events" dict's keys), e.g. the mouse event of Tic-Tac-Toe."""
    from tools import tutorial_reference_projects as t
    from events.action_types import ACTION_TO_BLOCKLY_MAP  # noqa: F401 (loads module)
    from events.event_types import EVENT_TO_BLOCKLY_MAP

    names = set()

    def walk(o):
        if isinstance(o, dict):
            ev = o.get("events")
            if isinstance(ev, dict):
                names.update(ev)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    fn = getattr(t, BUILDERS[folder])
    phases = range(1, 6) if "phase" in inspect.signature(fn).parameters else [None]
    for phase in phases:
        root = Path(tempfile.mkdtemp())
        try:
            fn(root, phase=phase) if phase else fn(root)
        except Exception:
            continue
        for f in [root / "project.json", *root.glob("objects/*.json")]:
            if f.exists():
                walk(json.loads(f.read_text(encoding="utf-8")))
    return {EVENT_TO_BLOCKLY_MAP[n] for n in names if n in EVENT_TO_BLOCKLY_MAP}


@pytest.mark.parametrize("edition_key", sorted(EDITIONS))
def test_edition_offers_every_event_its_tutorials_use(edition_key):
    edition = EDITIONS[edition_key]
    enabled = PRESETS[edition["default_blockly_preset"]].enabled_blocks
    missing = {}
    for folder in _edition_folders(edition):
        if folder in BUILDERS:
            gap = _event_blocks_used(folder) - enabled
            if gap:
                missing[folder] = sorted(gap)
    assert not missing, f"{edition_key}: tutorial events with no toolbox block: {missing}"


@pytest.mark.parametrize("folder", ["05_sokoban", "10_file_exchange_multiplayer"])
@pytest.mark.parametrize("preset", ["beginner", "intermediate", "full"])
def test_sokoban_and_tictactoe_are_buildable_in_every_preset_above_junior(folder, preset):
    """Students building these two tutorials found Move Grid, If Can Push,
    Draw Line and the mouse event missing (2026-12-17)."""
    enabled = PRESETS[preset].enabled_blocks
    gap = (_core_blocks_used(folder) | _event_blocks_used(folder)) - enabled
    assert not gap, f"{preset} lacks {sorted(gap)} for {folder}"


def test_beginner_lists_the_sokoban_and_tictactoe_tutorials():
    folders = EDITIONS["beginner"]["tutorial_folders"]
    assert "05_sokoban" in folders and "10_file_exchange_multiplayer" in folders
    assert "05_sokoban" not in EDITIONS["junior"]["tutorial_folders"]
