#!/usr/bin/env python3
"""Generate the data files the browser editor reads (docs/WEB_IDE_LITE_PLAN.md, unit W2, decision D3).

The web editor never re-implements a schema by hand: everything it needs to know about the
desktop IDE is written here from the live code, and tests/test_web_generated_data.py fails when
the committed files are stale.

    web/data/actions.json   every action (name, labels, category, typed parameters) -- the input of
                            blocklyApi.registerCustomBlocks and of the parameter forms
    web/data/editions.json  the junior and beginner editions + their Blockly presets (visible blocks)
    web/data/samples.json   the bundled samples the web editor can open, and why it cannot open the rest
    web/data/i18n/<lang>.json  what differs from English in each interface language (action, event and
                            category names, from the desktop's own tables; W10)
    web/data/offline.json   every file of the published site, for the service worker (tools/web_offline.py)

Usage (from the repo root):
    python tools/gen_web_data.py              # rewrite web/data/*.json
    python tools/gen_web_data.py --check      # exit 1 if a committed file is stale
    python tools/gen_web_data.py --zips DIR   # also build one zip per supported sample into DIR
                                              # (deploy step; not committed)

The output is independent of the machine's settings: extensions are forced OFF while the schemas are
collected (this machine's own config may enable some of them), because the web editor ships the core
actions and the audio plugin only (plan decision D7). A sample that needs an extension is listed as
unsupported, with the extension named.
"""
import argparse
import ast
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import web_offline  # noqa: E402  (stdlib only; the offline list, docs/WEB_OFFLINE_PLAN.md OF1)
import web_install  # noqa: E402  (the app manifest and its icons, OF5)
import web_pyodide  # noqa: E402  (the description of the Python runtime, OF6)

OUT_DIR = ROOT / "web" / "data"
WEB_EDITIONS = ("junior", "beginner")           # D5
FORMAT = 1

# Sample folders that are not part of the game itself (kept out of the sample zips).
ZIP_SKIP_ROOT_PREFIXES = ("README",)
ZIP_SKIP_DIRS = (".trash/", ".trash_orphaned_files/")


def _force_extensions_off():
    """Make plugin_loader load the core + plugins/ actions only, whatever this machine's config says."""
    import events.plugin_loader as loader
    loader.is_extension_enabled = lambda folder_name, manifest_default=True: False


def _load_core():
    _force_extensions_off()
    from events.plugin_loader import load_all_plugins
    load_all_plugins()
    from events.action_types import ACTION_TYPES
    return ACTION_TYPES


def extension_owned_names():
    """{action_or_event_name: extension folder} for every extension on disk, enabled or not."""
    from events.plugin_loader import list_available_extensions
    owned = {}
    for info in list_available_extensions():
        for name in (info.get("provides_actions") or []) + (info.get("provides_events") or []):
            owned[name] = info["folder"]
    return owned


# ---------------------------------------------------------------- actions

def build_actions(action_types):
    from config.blockly_action_defs import build_action_defs
    owned = extension_owned_names()
    leaked = sorted(n for n in action_types if n in owned)
    assert not leaked, f"extension actions leaked into the web action set: {leaked}"

    defs = build_action_defs("en")             # exactly what the desktop sends to Blockly, in English
    out = []
    for d in defs:
        action = action_types[d["name"]]
        entry = dict(d)
        entry["supports_applies_to"] = bool(action.supports_applies_to)
        params = []
        for pdef, p in zip(d["parameters"], action.parameters or []):
            pe = dict(pdef)
            pe["description"] = p.description
            pe["required"] = bool(p.required)
            pe["min_value"] = p.min_value
            pe["max_value"] = p.max_value
            pe["multi_select"] = bool(p.multi_select)
            pe["aliases"] = list(p.aliases)
            params.append(pe)
        entry["parameters"] = params
        out.append(entry)
    categories = []
    for e in out:
        if e["category"] not in categories:
            categories.append(e["category"])
    return {"format": FORMAT, "actions": out, "categories": categories}


# ---------------------------------------------------------------- editions

def build_editions():
    from config.editions import DEFAULT_EDITION, EDITIONS
    from config.blockly_config import PRESETS
    from config.toolbox_visibility import toolbox_enabled_blocks

    editions, presets = {}, {}
    for key in WEB_EDITIONS:
        e = EDITIONS[key]
        editions[key] = {
            "name": e["name"],
            "description": e["description"],
            "default_blockly_preset": e["default_blockly_preset"],
            "tutorial_folders": list(e["tutorial_folders"]) if e["tutorial_folders"] is not None else None,
            "sample_folders": list(e["sample_folders"]) if e["sample_folders"] is not None else None,
            "hide_advanced_object_editor_tabs": bool(e.get("hide_advanced_object_editor_tabs", False)),
            "simplify_blockly_chrome": bool(e.get("simplify_blockly_chrome", False)),
            "hidden_asset_categories": sorted(e.get("hidden_asset_categories", ())),
        }
        name = e["default_blockly_preset"]
        config = PRESETS[name]
        # what BlocklyWidget.apply_configuration sends to the page for a project with no extension active
        presets[name] = {
            "preset_name": config.preset_name,
            "enabled_blocks": sorted(toolbox_enabled_blocks(config, None)),
            "enabled_categories": sorted(config.enabled_categories),
        }
    default = DEFAULT_EDITION if DEFAULT_EDITION in WEB_EDITIONS else WEB_EDITIONS[-1]
    return {"format": FORMAT, "default": default, "editions": editions, "blockly_presets": presets}


# ---------------------------------------------------------------- events (W6)

def build_events():
    """What the event-list editor offers: the core events with their labels and kinds, the keys and mouse
    events the desktop's selectors list, and which events/actions each web edition's preset shows."""
    from config.blockly_config import PRESETS
    from config.toolbox_visibility import visible_actions, visible_events
    from config.editions import EDITIONS
    from events.event_types import EVENT_TYPES
    from events.keyboard_events_complete import get_all_keyboard_events
    from events.mouse_events_complete import get_all_mouse_events

    kinds = {"collision": "collision", "keyboard": "keyboard", "keyboard_press": "keyboard",
             "keyboard_release": "keyboard", "keyboard_no_key": "nokey", "mouse": "mouse", "alarm": "alarm"}
    events = [{"name": n, "label": e.display_name, "icon": e.icon or "", "kind": kinds.get(n, "plain")}
              for n, e in EVENT_TYPES.items()]
    keys = [{"key": k["key"], "code": k["key_code"], "label": k["display_name"]} for k in get_all_keyboard_events()]
    mouse = {}
    for m in get_all_mouse_events():
        button, kind = m.get("button", ""), m.get("event_type", "")
        key = f"mouse_{button.lower()}_{kind}" if button else f"mouse_{kind}"   # as the desktop builds it
        mouse.setdefault(key, {"key": key, "label": m["display_name"], "data": m})
    presets = {}
    for edition in WEB_EDITIONS:
        name = EDITIONS[edition]["default_blockly_preset"]
        config = PRESETS[name]
        presets[name] = {"events": sorted(visible_events(config, None)), "actions": sorted(visible_actions(config, None))}
    return {"format": FORMAT, "events": events, "keys": keys, "mouse": list(mouse.values()), "presets": presets}


# ---------------------------------------------------------------- languages (W10)

# The interface languages of the web editor besides English (plan W10: French first, then the languages
# the lessons exist in). ja / zh have no lessons yet and wait.
WEB_LANGUAGES = ("fr", "de", "es", "it", "pl", "pt", "ru", "sl", "uk")
# Blockly's message file per language, where it is not named after the code (web/src/object_editor.js
# BLOCKLY_MESSAGE_FILE and editors/object_editor/blockly_widget.py _BLOCKLY_MESSAGE_FILES say the same).
BLOCKLY_MESSAGE_FILE = {"zh": "zh-hans"}


def build_localized(lang, actions, events, action_types):
    """What differs from English in `lang`, from the desktop's own tables, never copied by hand:
      blockly  {action: {display_name?, description?, parameters?: {param: {display_name?, default_label?,
               choice_labels?}}}} -- applied over actions.json it gives exactly build_action_defs(lang), what
               the desktop sends its Blockly page;
      names    the names the desktop's event list shows (core/ui_names): actions {name: {label?, description?,
               parameters?: {param: {label?, description?, choices?}}}}, categories {English: text},
               events {name: text}, mouse {event key: text}."""
    from config.blockly_action_defs import build_action_defs
    from core.ui_names import (action_description_label, action_label, category_label, choice_label,
                               event_label, mouse_event_label, param_label, ui_name)
    from events.event_types import EVENT_TYPES

    english = {a["name"]: a for a in actions["actions"]}
    blockly = {}
    for d in build_action_defs(lang):
        base = english.get(d["name"])
        if base is None:
            continue
        diff = {k: d[k] for k in ("display_name", "description") if d[k] != base[k]}
        params = {}
        for pd, pb in zip(d["parameters"], base["parameters"]):
            pdiff = {k: pd[k] for k in ("display_name", "default_label", "choice_labels") if k in pd and pd[k] != pb.get(k)}
            if pdiff:
                params[pd["name"]] = pdiff
        if params:
            diff["parameters"] = params
        if diff:
            blockly[d["name"]] = diff

    names = {"actions": {}, "categories": {}, "events": {}, "mouse": {}}
    # Compared with what the list shows in English (actions.json), so English needs no overlay at all.
    for name, base in english.items():
        at = action_types[name]
        entry = {}
        label = action_label(at, lang=lang)
        if label != base["display_name"]:
            entry["label"] = label
        description = action_description_label(at, lang=lang)
        if description != base["description"]:
            entry["description"] = description
        params = {}
        for p, pb in zip(at.parameters or [], base["parameters"]):
            pe = {}
            plabel = param_label(p, lang=lang)
            if plabel != pb["display_name"]:
                pe["label"] = plabel
            pdesc = ui_name("core.param_description", p.description, lang)
            if pdesc != pb["description"]:
                pe["description"] = pdesc
            if getattr(p, "choices", None):
                choices = [choice_label(c, lang=lang) for c in p.choices]
                if choices != pb.get("choice_labels"):
                    pe["choices"] = choices
            if pe:
                params[p.name] = pe
        if params:
            entry["parameters"] = params
        if entry:
            names["actions"][name] = entry
    for category in actions["categories"]:
        text = category_label(category, lang=lang)
        if text != category:
            names["categories"][category] = text
    for e in events["events"]:
        text = event_label(EVENT_TYPES[e["name"]], lang=lang)
        if text != e["label"]:
            names["events"][e["name"]] = text
    for m in events["mouse"]:
        text = mouse_event_label(m["key"], m["label"], lang=lang)
        if text != m["label"]:
            names["mouse"][m["key"]] = text
    return {"format": FORMAT, "language": lang, "blockly": blockly, "names": names}


# ---------------------------------------------------------------- samples

def _sample_labels():
    """[(folder, English label)] in the Welcome tab's order, from examples/index.json (no Qt needed)."""
    manifest = json.loads((ROOT / "examples" / "index.json").read_text(encoding="utf-8"))
    return [(e["folder"], e["title"]) for e in manifest["examples"]]


def _used_actions(node, found):
    """Collect the names of every action in an events tree (an action is a dict with an "action" key inside a list)."""
    if isinstance(node, list):
        for item in node:
            if isinstance(item, dict) and isinstance(item.get("action"), str):
                found.add(item["action"])
        for item in node:
            _used_actions(item, found)
    elif isinstance(node, dict):
        for v in node.values():
            _used_actions(v, found)


def _merged_project(folder):
    """project.json with the objects/ side files merged in, as the exporters see it."""
    from utils.project_file_merge import merge_object_file
    data = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    objects = (data.get("assets") or {}).get("objects") or {}
    for name, obj in list(objects.items()):
        if isinstance(obj, str):
            obj = objects[name] = {"name": name, "asset_type": "object"}
        side = folder / "objects" / f"{name}.json"
        if side.exists():
            merge_object_file(obj, json.loads(side.read_text(encoding="utf-8")))
    return data


def analyse_sample(folder, web_actions):
    """(reasons it cannot open in the web editor, needs_python, asset counts)."""
    from export.HTML5.html5_exporter import project_needs_python
    from runtime.action_executor import ActionExecutor
    aliases = ActionExecutor.ACTION_ALIASES      # old/GameMaker spellings the runtime resolves
    owned = extension_owned_names()
    data = _merged_project(folder)
    assets = data.get("assets") or {}
    reasons = []
    for kind in ("playgrounds",):             # fonts and scripts have web editors now (font_editor.js, script_editor.js)
        if assets.get(kind):
            reasons.append(f"uses {kind} (not in the web editor yet)")
    if data.get("requires_extensions"):
        reasons.append("needs extension(s): " + ", ".join(sorted(data["requires_extensions"])))
    used, events = set(), set()
    for obj in (assets.get("objects") or {}).values():
        if isinstance(obj, dict):
            _used_actions(obj.get("events") or {}, used)
            events.update((obj.get("events") or {}).keys())
    for name in sorted(used):
        if name in owned:
            reasons.append(f"needs the {owned[name]} extension (action {name})")
        elif name not in web_actions and aliases.get(name) not in web_actions:
            reasons.append(f"unknown action {name}")
    for name in sorted(events):
        if name in owned:
            reasons.append(f"needs the {owned[name]} extension (event {name})")
    counts = {k: len(v) for k, v in assets.items() if isinstance(v, (dict, list)) and v}
    return sorted(set(reasons)), bool(project_needs_python(data)), counts


def build_samples(web_actions):
    from config.editions import EDITIONS
    wanted = {}
    for key in WEB_EDITIONS:
        for folder in EDITIONS[key]["sample_folders"] or []:
            wanted.setdefault(folder, []).append(key)
    samples = []
    for folder, label in _sample_labels():
        if folder not in wanted or not (ROOT / "examples" / folder / "project.json").exists():
            continue
        reasons, needs_python, counts = analyse_sample(ROOT / "examples" / folder, web_actions)
        samples.append({
            "id": folder,
            "title": label,
            "editions": wanted[folder],
            "supported": not reasons,
            "unsupported_reasons": reasons,
            "needs_python": needs_python,
            "assets": counts,
            "zip": f"samples/{folder}.zip",
        })
    return {"format": FORMAT, "samples": samples}


# ---------------------------------------------------------------- output

def generate():
    action_types = _load_core()
    actions = build_actions(action_types)
    names = {a["name"] for a in actions["actions"]}
    events = build_events()
    out = {
        "actions.json": actions,
        "editions.json": build_editions(),
        "events.json": events,
        "samples.json": build_samples(names),
        "blank_project.json": build_blank_project(),
    }
    for lang in WEB_LANGUAGES:
        out[f"i18n/{lang}.json"] = build_localized(lang, actions, events, action_types)
    return out


RUNTIME_DIR = OUT_DIR / "runtime"
# Every language of the desktop IDE: the room-end notice is baked in whichever one a game is played in.
NOTICE_LANGUAGES = ("en", "fr", "de", "es", "it", "ja", "pl", "pt", "ru", "sl", "uk", "zh")


def generate_runtime():
    """The pieces Play assembles a game page from (W4): the HTML5 export's own engine, template and pako,
    copied verbatim, so a game played in the editor runs the very same engine as an exported one.
    Extensions contribute nothing (the extension marker is emptied), like the actions (decision D7)."""
    tpl = ROOT / "export" / "HTML5" / "templates"
    engine = (tpl / "engine.js").read_text(encoding="utf-8")
    marker = "// __PYGM_EXTENSION_JS__"
    assert marker in engine
    from runtime.room_notice import room_end_notices_for_export
    return {
        "engine.js": engine.replace(marker, ""),
        "template.html": (tpl / "game_template.html").read_text(encoding="utf-8"),
        "pako.min.js": (ROOT / "resources" / "vendor" / "pako.min.js").read_text(encoding="utf-8"),
        "notices.json": render({lang: room_end_notices_for_export(lang) for lang in NOTICE_LANGUAGES}),
    }


BLOCKLY_SOURCE = ROOT / "editors" / "object_editor" / "blockly"
BLOCKLY_DIR = OUT_DIR / "blockly"


def generate_blockly():
    """The desktop's own Blockly page, unchanged (W5): {relative path: bytes}. The editor drives it through
    window.blocklyApi. Of lib/msg/ (Blockly's own text, loaded by the desktop for the IDE language), only
    the web editor's languages are copied."""
    wanted = {f"lib/msg/{BLOCKLY_MESSAGE_FILE.get(lang, lang)}.js" for lang in WEB_LANGUAGES}
    out = {}
    for f in sorted(BLOCKLY_SOURCE.rglob("*")):
        rel = f.relative_to(BLOCKLY_SOURCE).as_posix()
        if not f.is_file() or (rel.startswith("lib/msg/") and rel not in wanted) or rel.endswith(".md"):
            continue
        data = f.read_bytes()
        if f.suffix in (".js", ".html"):
            data = data.replace(b"\r\n", b"\n")
        out[rel] = data
    return out


# ---------------------------------------------------------------- tutorials and the blank project (W9)

TUTORIALS_SOURCE = ROOT / "Tutorials"
# Lessons rewritten for the web editor (docs/WEB_LESSONS_PLAN.md): web/lessons/<lang>/index.json + pages.
# A lesson listed there replaces the desktop text in that language and is marked "web": true (the panel
# then hides its "written for the desktop app" note); every other lesson and language is the desktop's.
WEB_LESSONS_SOURCE = ROOT / "web" / "lessons"
TUTORIALS_DIR = OUT_DIR / "tutorials"
WEB_LESSONS = ("01_getting_started", "02_first_game", "03_pong", "04_breakout")
# The web editor cannot draw, so the lessons that ship no picture files get the reference projects' art
# (tools/tutorial_reference_projects.py). Lesson 4 ships its own in Tutorials/04_breakout/assets/.
LESSON_ART = {
    "01_getting_started": {"spr_player": ("ship", 32, 32, (70, 200, 240, 255))},
    "02_first_game": {"spr_player": ("ship", 32, 32, (70, 200, 240, 255)),
                      "spr_star": ("star", 32, 32, (250, 220, 40, 255))},
    "03_pong": {"spr_ball": ("circle", 16, 16, (255, 255, 255, 255)),
                "spr_paddle": ("rect", 16, 64, (255, 255, 255, 255)),
                "spr_wall": ("rect", 32, 32, (128, 128, 128, 255)),
                "spr_goal": ("rect", 32, 32, (200, 0, 0, 255))},
}


def lesson_pictures(folder):
    """{file name: PIL image} for one lesson."""
    from PIL import Image
    from tools.tutorial_reference_projects import _art
    shipped = TUTORIALS_SOURCE / folder / "assets"
    if shipped.is_dir():
        return {f.name: Image.open(f) for f in sorted(shipped.glob("*.png"))}
    return {f"{name}.png": _art(*spec) for name, spec in LESSON_ART.get(folder, {}).items()}


def generate_tutorials():
    """(text files {path: str}, pictures {path: PIL image}) for web/data/tutorials/."""
    text, images = {}, {}
    index = {"format": FORMAT, "languages": {}, "pictures": {}}
    dirs = [("en", TUTORIALS_SOURCE)] + [(d.name, d) for d in sorted(TUTORIALS_SOURCE.iterdir())
                                         if (d / "index.json").is_file()]
    english = {t["folder"]: t for t in
               json.loads((TUTORIALS_SOURCE / "index.json").read_text(encoding="utf-8"))["tutorials"]}
    for lang, source in dirs:
        listed = {t["folder"]: t for t in
                  json.loads((source / "index.json").read_text(encoding="utf-8"))["tutorials"]
                  if (source / t["folder"]).is_dir()}
        web_source = WEB_LESSONS_SOURCE / lang
        web_listed = {}
        if (web_source / "index.json").is_file():
            web_listed = {t["folder"]: t for t in
                          json.loads((web_source / "index.json").read_text(encoding="utf-8"))["tutorials"]}
        lessons = []
        for folder in WEB_LESSONS:
            # The web rewrite, else the language's own desktop lesson, else (a language translated
            # lesson by lesson, docs/LESSONS_JA_ZH_PLAN.md) the English one -- as the desktop panel.
            if folder in web_listed:
                entry, pages_from = web_listed[folder], web_source
            elif folder in listed:
                entry, pages_from = listed[folder], source
            else:
                entry, pages_from = english[folder], TUTORIALS_SOURCE
            lesson = {k: entry[k] for k in ("folder", "title", "description", "pages")}
            if folder in web_listed:
                lesson["web"] = True
            lessons.append(lesson)
            for page in entry["pages"]:
                text[f"{lang}/{folder}/{page}"] = (pages_from / folder / page).read_text(encoding="utf-8")
        index["languages"][lang] = lessons
    for folder in WEB_LESSONS:
        pictures = lesson_pictures(folder)
        index["pictures"][folder] = sorted(pictures)
        for name, image in pictures.items():
            images[f"pictures/{folder}/{name}"] = image
        images[f"thumbnails/{folder}.png"] = __import__("PIL.Image").Image.open(
            TUTORIALS_SOURCE / "thumbnails" / f"{folder}.png")
    text["index.json"] = render(index)
    return text, images


def stale_tutorials():
    from PIL import Image
    text, images = generate_tutorials()
    stale = [n for n, s in text.items()
             if not (TUTORIALS_DIR / n).is_file() or (TUTORIALS_DIR / n).read_bytes() != s.encode("utf-8")]
    for n, image in images.items():                  # pixels, not bytes: PNG encoders differ between versions
        f = TUTORIALS_DIR / n
        if not f.is_file() or Image.open(f).convert("RGBA").tobytes() != image.convert("RGBA").tobytes():
            stale.append(n)
    if TUTORIALS_DIR.is_dir():
        stale += [f.relative_to(TUTORIALS_DIR).as_posix() for f in TUTORIALS_DIR.rglob("*")
                  if f.is_file() and f.relative_to(TUTORIALS_DIR).as_posix() not in {**text, **images}]
    return stale


def write_tutorials():
    text, images = generate_tutorials()
    for n, s in text.items():
        (TUTORIALS_DIR / n).parent.mkdir(parents=True, exist_ok=True)
        (TUTORIALS_DIR / n).write_bytes(s.encode("utf-8"))
    for n, image in images.items():
        (TUTORIALS_DIR / n).parent.mkdir(parents=True, exist_ok=True)
        image.save(TUTORIALS_DIR / n)
    # A page dropped from a lesson leaves its old copy behind, which --check (and CI) then reports as stale:
    # remove every file this run did not produce, then the folders that leaves empty.
    wanted = {**text, **images}
    for f in sorted(TUTORIALS_DIR.rglob("*"), reverse=True):
        rel = f.relative_to(TUTORIALS_DIR).as_posix()
        if f.is_file() and rel not in wanted:
            f.unlink()
        elif f.is_dir() and not any(f.iterdir()):
            f.rmdir()


def build_blank_project():
    """The desktop's New Project, with the date and name left to the web editor (src/new_project.js)."""
    from core.project_manager import ProjectManager
    data = ProjectManager()._create_default_project_data("project")
    data["settings"]["blockly_preset"] = "beginner"          # not this machine's preference
    # The desktop's New Project has no room any more (classroom plan, part B), but the web
    # lessons still say "rename room0": the web editor keeps a starter room until they are
    # reworked (docs/CLASSROOM_PROJECTS_PLAN.md, C4).
    data["assets"]["rooms"]["room0"] = {
        "name": "room0", "asset_type": "room", "width": 640, "height": 480,
        "background_color": "#000000", "instances": [], "creation_code": "", "created": "",
        "modified": "", "imported": True}
    data["created"] = data["modified"] = ""
    for table in data["assets"].values():
        for entry in table.values():
            entry["created"] = entry["modified"] = ""
    return data


def render(data):
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def build_sample_zip(sample_id, dest):
    """A deterministic zip of one sample (fixed timestamps, sorted names)."""
    src = ROOT / "examples" / sample_id
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(p for p in src.rglob("*") if p.is_file()):
            rel = f.relative_to(src).as_posix()
            if rel.startswith(ZIP_SKIP_DIRS) or ("/" not in rel and rel.startswith(ZIP_SKIP_ROOT_PREFIXES)):
                continue
            info = zipfile.ZipInfo(rel, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes(), compresslevel=9)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if a committed file differs from what would be written")
    ap.add_argument("--zips", metavar="DIR", help="also write one zip per supported sample into DIR")
    args = ap.parse_args(argv)

    files = generate()
    if args.check:
        stale = [n for n, d in files.items()
                 if not (OUT_DIR / n).exists() or json.loads((OUT_DIR / n).read_text(encoding="utf-8")) != d]
        for n in stale:
            print(f"STALE: web/data/{n} -- run: python tools/gen_web_data.py")
        for n, text in generate_runtime().items():
            f = RUNTIME_DIR / n
            if not f.exists() or f.read_bytes() != text.encode("utf-8"):
                stale.append(n)
                print(f"STALE: web/data/runtime/{n} -- run: python tools/gen_web_data.py")
        for n, data in generate_blockly().items():
            f = BLOCKLY_DIR / n
            if not f.exists() or f.read_bytes() != data:
                stale.append(n)
                print(f"STALE: web/data/blockly/{n} -- run: python tools/gen_web_data.py")
        for n in stale_tutorials():
            stale.append(n)
            print(f"STALE: web/data/tutorials/{n} -- run: python tools/gen_web_data.py")
        if web_pyodide.stale():
            stale.append(web_pyodide.DESCRIPTION)
            print(f"STALE: web/{web_pyodide.DESCRIPTION} -- run: python tools/gen_web_data.py")
        for n in web_install.stale():
            stale.append(n)
            print(f"STALE: web/{n} -- run: python tools/gen_web_data.py")
        if not stale and web_offline.is_stale():          # only meaningful once the rest is current
            stale.append(web_offline.LIST_NAME)
            print(f"STALE: web/{web_offline.LIST_NAME} -- run: python tools/gen_web_data.py")
        return 1 if stale else 0

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (OUT_DIR / name).parent.mkdir(parents=True, exist_ok=True)
        with open(OUT_DIR / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(render(data))
        print(f"wrote web/data/{name}")
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    for name, text in generate_runtime().items():
        with open(RUNTIME_DIR / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"wrote web/data/runtime/{name}")
    for name, data in generate_blockly().items():
        (BLOCKLY_DIR / name).parent.mkdir(parents=True, exist_ok=True)
        (BLOCKLY_DIR / name).write_bytes(data)
    print("wrote web/data/blockly/")
    write_tutorials()
    print("wrote web/data/tutorials/")
    if web_pyodide.write():
        print(f"wrote web/{web_pyodide.DESCRIPTION}")
    for n in web_install.write():
        print(f"wrote web/{n}")
    web_offline.write()                                    # last: it lists every file written above
    print(f"wrote web/{web_offline.LIST_NAME}")
    if args.zips:
        dest = Path(args.zips)
        dest.mkdir(parents=True, exist_ok=True)
        for s in files["samples.json"]["samples"]:
            if s["supported"]:
                build_sample_zip(s["id"], dest / f"{s['id']}.zip")
                print(f"zipped {s['id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
