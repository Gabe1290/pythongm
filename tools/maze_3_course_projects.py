"""Reference projects for the modify tasks of the *Maze 3, level by level* course.

Each variant is the bundled sample ``examples/maze_3`` with one modify task of a
lesson already done (docs/handouts/courses/maze_3/<lesson>/student.*.md, Part 3,
or a challenge the teacher guide promises). They serve two purposes:

* tests/test_maze_3_course_projects.py builds every variant and checks in the
  real GameRunner that it does what the handout says;
* ``python tools/maze_3_course_projects.py`` writes the teachers' download,
  wiki/downloads/solutions/maze_3_course_reference_projects.zip.

The sample's background music alone is 5 MB, so the zip does not hold whole
projects: each variant folder holds only the files that differ from the sample
(``project.json`` and the changed ``objects/`` and ``rooms/`` files). A teacher
makes a copy of the sample (File > Save Project As...) and copies a variant's
files into it, replacing the old ones; README.txt / LISEZMOI.txt in the zip say
so in English and French.
"""
import io
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "examples" / "maze_3"
ZIP_NAME = "maze_3_course_reference_projects.zip"
STAMP = (2026, 1, 1, 0, 0, 0)          # fixed date in the zip, so a rebuild gives the same bytes


# ---------------------------------------------------------------- editing a copy

def _edit_objects(project, change):
    """``change(objects)`` edits the {name: object} dict and returns the names it touched;
    both objects/<name>.json and project.json's embedded copy are written."""
    pj_path = project / "project.json"
    pj = json.loads(pj_path.read_text(encoding="utf-8"))
    for name in change(pj["assets"]["objects"]):
        (project / "objects" / f"{name}.json").write_text(
            json.dumps(pj["assets"]["objects"][name], indent=2), encoding="utf-8")
    pj_path.write_text(json.dumps(pj, indent=2), encoding="utf-8")


def _edit_room(project, room, change):
    """``change(room_dict)`` edits rooms/<room>.json and project.json's copy of the room."""
    path = project / "rooms" / f"{room}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    pj_path = project / "project.json"
    pj = json.loads(pj_path.read_text(encoding="utf-8"))
    change(pj["assets"]["rooms"][room])
    pj_path.write_text(json.dumps(pj, indent=2), encoding="utf-8")


def _objects(change):
    return lambda project: _edit_objects(project, change)


# ---------------------------------------------------------------- the variants

def _lives_5(objs):
    objs["controller_start"]["events"]["create"]["actions"][2]["parameters"]["value"] = "5"
    return ["controller_start"]


def _title_moved(room):
    room["backgrounds"][1]["x"], room["backgrounds"][1]["y"] = 32, 32


def _bricks_hidden(room):
    room["backgrounds"][0]["visible"] = False


def _right_speed(speed):
    def change(objs):
        objs["obj_person"]["events"]["keyboard"]["right"]["actions"][1]["parameters"]["speed"] = speed
        return ["obj_person"]
    return change


def _wall_without_parent(objs):
    objs["wall_horizontal"]["parent"] = ""
    return ["wall_horizontal"]


def _sweets_worth_10(objs):
    objs["obj_diamond"]["events"]["destroy"]["actions"][0]["parameters"]["value"] = "10"
    return ["obj_diamond"]


def _n_without_question(objs):
    objs["controller_main"]["events"]["keyboard_press"]["N"]["actions"] = [{"action": "next_room",
                                                                            "parameters": {}}]
    return ["controller_main"]


def _yellow_hud(objs):
    for action in objs["controller_main"]["events"]["draw"]["actions"]:
        if action["action"] == "set_draw_color":
            action["parameters"]["color"] = "#ffff00"
        if action["action"] == "draw_lives":
            action["parameters"]["scale"] = "1"
    return ["controller_main"]


def _door_at_10(objs):
    objs["obj_door"]["events"]["step"]["actions"][0]["parameters"].update(number="10", operation="less_equal")
    return ["obj_door"]


def _door_without_block(objs):
    acts = objs["obj_door"]["events"]["step"]["actions"]
    objs["obj_door"]["events"]["step"]["actions"] = [a for a in acts
                                                     if a["action"] not in ("start_block", "end_block")]
    return ["obj_door"]


def _fast_monster_lr(objs):
    objs["monster_lr"]["events"]["create"]["actions"][0]["parameters"]["speed"] = "32/4"
    return ["monster_lr"]


MONSTERS = ("monster_lr", "monster_ud", "monster_all")


def _monster_parent(objs):
    objs["obj_monster"] = {"name": "obj_monster", "asset_type": "object", "sprite": "", "visible": True,
                           "solid": False, "persistent": False, "depth": 0, "parent": "", "events": {}}
    for m in MONSTERS:
        objs[m]["parent"] = "obj_monster"
    events = objs["obj_person"]["events"]
    actions = events["collision_with_monster_lr"]["actions"]
    for m in MONSTERS:
        del events[f"collision_with_{m}"]
    events["collision_with_obj_monster"] = {"actions": actions, "target_object": "obj_monster"}
    return ["obj_monster", *MONSTERS, "obj_person"]


def _blast_radius_32(objs):
    objs["obj_explosion"]["events"]["create"]["actions"][1]["parameters"]["radius"] = "32"
    return ["obj_explosion"]


def _explosion_without_jumps(objs):
    create = objs["obj_explosion"]["events"]["create"]["actions"]
    objs["obj_explosion"]["events"]["create"]["actions"] = [
        {"action": "destroy_at_position", "parameters": dict(create[1]["parameters"], x="16", y="16")}]
    return ["obj_explosion"]


def _cat_without_block_event(objs):
    del objs["obj_person"]["events"]["collision_with_obj_block"]
    return ["obj_person"]


def _without_near_flag(room):
    room["instances"] = [i for i in room["instances"]
                         if not (i["object_name"] == "obj_goal" and (i["x"], i["y"]) == (96, 416))]


def _rocks_16(objs):
    for action in objs["obj_block"]["events"]["collision_with_obj_person"]["actions"]:
        for key in ("x", "y"):
            if key in action["parameters"]:
                action["parameters"][key] = action["parameters"][key].replace("8*", "16*")
    return ["obj_block"]


def _rocks_left_right(objs):
    for action in objs["obj_block"]["events"]["collision_with_obj_person"]["actions"]:
        if "y" in action["parameters"]:
            action["parameters"]["y"] = "0"
    return ["obj_block"]


# (lesson folder, variant folder, English title, French title, edit(project_dir))
VARIANTS = [
    ("01_start_room", "lives_5", "Start with 5 lives", "Commencer avec 5 vies", _objects(_lives_5)),
    ("01_start_room", "title_moved", "Background 1 at X 32, Y 32", "Arrière-plan 1 en X 32, Y 32",
     lambda p: _edit_room(p, "room_start", _title_moved)),
    ("01_start_room", "bricks_hidden", "Background 0 not visible", "Arrière-plan 0 non visible",
     lambda p: _edit_room(p, "room_start", _bricks_hidden)),
    ("02_level1_grid_walls", "speed_8", "Right Arrow at speed 8", "Flèche droite à la vitesse 8",
     _objects(_right_speed("8"))),
    ("02_level1_grid_walls", "speed_5", "Right Arrow at speed 5", "Flèche droite à la vitesse 5",
     _objects(_right_speed("5"))),
    ("02_level1_grid_walls", "wall_without_parent", "wall_horizontal without its parent",
     "wall_horizontal sans son parent", _objects(_wall_without_parent)),
    ("03_level1_score_goal", "sweets_worth_10", "Each sweet worth 10", "Chaque bonbon vaut 10",
     _objects(_sweets_worth_10)),
    ("03_level1_score_goal", "n_without_question", "N without If Next Room Exists",
     "N sans Si salle suivante existe", _objects(_n_without_question)),
    ("03_level1_score_goal", "yellow_hud", "Yellow text, lives at scale 1", "Texte jaune, vies à l'échelle 1",
     _objects(_yellow_hud)),
    ("04_level2_doors", "door_at_10", "The door opens with 10 sweets or fewer left",
     "La porte s'ouvre quand il reste 10 bonbons ou moins", _objects(_door_at_10)),
    ("04_level2_doors", "door_without_block", "The door's Step event without its block",
     "L'événement Étape de la porte sans son bloc", _objects(_door_without_block)),
    ("05_level3_monsters", "fast_monster_lr", "monster_lr at speed 32/4", "monster_lr à la vitesse 32/4",
     _objects(_fast_monster_lr)),
    ("05_level3_monsters", "monster_parent", "One parent obj_monster, one collision event",
     "Un parent obj_monster, un seul événement de collision", _objects(_monster_parent)),
    ("06_level4_bombs", "radius_32", "Explosion radius 32", "Rayon de l'explosion 32", _objects(_blast_radius_32)),
    ("06_level4_bombs", "without_jumps", "Explosion without the two jumps", "Explosion sans les deux sauts",
     _objects(_explosion_without_jumps)),
    ("07_level5_blocks", "cat_without_block_event", "The cat without Collision with obj_block",
     "Le chat sans Collision avec obj_block", _objects(_cat_without_block_event)),
    ("07_level5_blocks", "without_near_flag", "Level 5 without the flag next to the start",
     "Niveau 5 sans le drapeau près du départ", lambda p: _edit_room(p, "room5", _without_near_flag)),
    ("07_level5_blocks", "rocks_16", "Rocks with 16* instead of 8*", "Rochers avec 16* au lieu de 8*",
     _objects(_rocks_16)),
    ("07_level5_blocks", "rocks_left_right", "Rocks pushed only left and right",
     "Rochers poussés seulement à gauche et à droite", _objects(_rocks_left_right)),
]


# ---------------------------------------------------------------- building

def build_variant(dest, lesson, name):
    """A whole maze_3 copy with the variant applied, at ``dest/maze_3``; returns its path."""
    edit = next(v[4] for v in VARIANTS if v[:2] == (lesson, name))
    project = Path(dest) / "maze_3"
    shutil.copytree(SAMPLE, project)
    edit(project)
    return project


def changed_files(project):
    """Paths (relative, with /) of the variant's files that differ from the sample."""
    out = []
    for path in sorted(project.rglob("*")):
        if path.is_file():
            rel = path.relative_to(project).as_posix()
            original = SAMPLE / rel
            if not original.exists() or original.read_bytes() != path.read_bytes():
                out.append(rel)
    return out


README_EN = """Maze 3, level by level -- reference projects for the modify tasks

Each folder is one modify task of one lesson, already done. It holds only the
files that differ from the sample Maze -- Level 3 (the sounds, pictures and
other files are the sample's own).

To open one:
1. In PyGameMaker, open Maze -- Level 3 (Welcome tab, Try a sample game) and
   save a copy with File > Save Project As...; close it.
2. Copy the files of the variant folder (project.json, and objects/ or rooms/)
   into the folder of your copy, replacing the files that are already there.
3. Open the copy again and press F5.

"""

README_FR = """Labyrinthe 3, niveau par niveau -- projets de référence des modifications

Chaque dossier est une modification d'une leçon, déjà faite. Il ne contient que
les fichiers qui diffèrent de l'exemple Labyrinthe -- Niveau 3 (les sons, les
images et les autres fichiers sont ceux de l'exemple).

Pour en ouvrir un :
1. Dans PyGameMaker, ouvrez Labyrinthe -- Niveau 3 (onglet d'accueil, Essayer un
   exemple de jeu) et enregistrez une copie avec
   Fichier > Enregistrer le projet sous... ; fermez-la.
2. Copiez les fichiers du dossier de la variante (project.json, et objects/ ou
   rooms/) dans le dossier de votre copie, en remplaçant ceux qui y sont déjà.
3. Rouvrez la copie et appuyez sur F5.

"""


def _readme(base, lang):
    lines = [base]
    for lesson, name, en, fr, _ in VARIANTS:
        lines.append(f"{lesson}/{name}: {en if lang == 'en' else fr}")
    return "\n".join(lines) + "\n"


def build_zip(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        def add(name, data):
            info = zipfile.ZipInfo(name, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, data)
        add("README.txt", _readme(README_EN, "en").encode("utf-8"))
        add("LISEZMOI.txt", _readme(README_FR, "fr").encode("utf-8"))
        for lesson, name, *_ in VARIANTS:
            with tempfile.TemporaryDirectory() as tmp:
                project = build_variant(tmp, lesson, name)
                for rel in changed_files(project):
                    add(f"{lesson}/{name}/{rel}", (project / rel).read_bytes())
    target = out_dir / ZIP_NAME
    target.write_bytes(buf.getvalue())
    return target


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "wiki" / "downloads" / "solutions"
    print(build_zip(out))
