"""The bundled examples: where they live, how they are listed, and how one is opened.

Examples are read-only finished games shipped in ``examples/`` (next to the lessons in
``Tutorials/``). Opening one never creates a student project: it is copied into a per-user scratch
folder, and only an explicit Save As turns it into one
(docs/CLASSROOM_PROJECTS_PLAN.md, part A). Pure Python, no Qt, so it is easy to test.
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

MANIFEST = "index.json"
MARKER = ".pygm_example"

# examples/index.json levels, in order of how much the Welcome tab shows.
LEVELS = ("hidden", "collapsed", "all")


def app_root() -> Path:
    """Folder holding ``examples/`` and ``Tutorials/`` (the PyInstaller bundle when frozen)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def examples_dir() -> Path:
    return (app_root() / "examples").resolve()


def scratch_root(home: Optional[Path] = None) -> Path:
    """Per-user scratch area for opened examples (never under Documents)."""
    return (home or Path.home()) / ".pygamemaker" / "examples_scratch"


def load_manifest(root: Optional[Path] = None) -> List[dict]:
    """The entries of ``examples/index.json`` (``[]`` when it is missing or unreadable)."""
    path = (root or examples_dir()) / MANIFEST
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    entries = data.get("examples") if isinstance(data, dict) else None
    return [e for e in entries if isinstance(e, dict) and e.get("folder") and e.get("title")] \
        if isinstance(entries, list) else []


def sample_projects(root: Optional[Path] = None) -> List[Tuple[str, str]]:
    """``[(relative path, English title)]`` in manifest order: what the Welcome tab lists."""
    return [(f"examples/{e['folder']}", e["title"]) for e in load_manifest(root)]


def themes(root: Optional[Path] = None) -> Dict[str, List[dict]]:
    """Manifest entries grouped by theme, themes and entries in manifest order."""
    grouped: Dict[str, List[dict]] = {}
    for entry in load_manifest(root):
        grouped.setdefault(entry.get("theme") or "Other", []).append(entry)
    return grouped


def level(user_choice: Optional[str] = None) -> str:
    """How much of the example list the Welcome tab shows: ``all``, ``collapsed`` or ``hidden``.

    The teacher sets it for the whole install in ``build_config/build_profile.json``
    (``"examples"``; no entry means ``all``, as when running from source). A student's own
    ``user_choice`` (the ``examples_level`` config key) may only LOWER it, and is ignored when the
    profile says ``"examples_locked": true``.
    """
    from utils import build_profile
    profile = build_profile.load_profile()
    base = profile.get("examples")
    base = base if base in LEVELS else "all"
    if profile.get("examples_locked") is True or user_choice not in LEVELS:
        return base
    return user_choice if LEVELS.index(user_choice) < LEVELS.index(base) else base


# ---------------------------------------------------------------------------
# Scratch copies
# ---------------------------------------------------------------------------

def open_example_copy(example: Path, scratch: Optional[Path] = None) -> Path:
    """Copy ``example`` to a FRESH folder under the scratch root and return it.

    Always rebuilt from the bundle (a second click never gives ``_2``/``_3``); a marker file
    records which example it came from so the IDE knows it is not the student's project yet.
    """
    example = Path(example)
    root = Path(scratch) if scratch else scratch_root()
    dest = root / example.name
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(str(example), str(dest))
    (dest / MARKER).write_text(json.dumps({"example": example.name}), encoding="utf-8")
    return dest


def marker_example(project: Path) -> Optional[str]:
    """The example name when ``project`` is an unsaved scratch copy, else None."""
    try:
        data = json.loads((Path(project) / MARKER).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    name = data.get("example") if isinstance(data, dict) else None
    return name if isinstance(name, str) and name else None


def is_scratch_path(path: Path, scratch: Optional[Path] = None) -> bool:
    root = (Path(scratch) if scratch else scratch_root())
    try:
        return Path(path).resolve().is_relative_to(root.resolve())
    except (OSError, ValueError):
        return False


def wipe_scratch(scratch: Optional[Path] = None) -> None:
    """Remove every scratch copy (called at start-up and when an example is closed)."""
    root = Path(scratch) if scratch else scratch_root()
    if root.exists():
        shutil.rmtree(root, ignore_errors=True)


def promote_scratch(project: Path, destination: Path) -> Path:
    """Move a scratch example to ``destination`` (a student project) and drop its marker."""
    project, destination = Path(project), Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(str(project), str(destination))
    marker = destination / MARKER
    if marker.exists():
        marker.unlink()
    return destination


# ---------------------------------------------------------------------------
# Finding untouched copies the old behaviour left in Documents
# ---------------------------------------------------------------------------

_IGNORED = {MARKER, ".trash", "__pycache__", "thumbnails"}


_VOLATILE_KEYS = {"modified", "created", "last_modified", "last_saved", "instance_count"}


def _normalised_json(raw: bytes) -> bytes:
    """JSON bytes with timestamps dropped, so a project that was only opened and re-saved by the
    IDE still compares equal to the bundled original."""
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return raw

    def clean(node):
        if isinstance(node, dict):
            return {k: clean(v) for k, v in node.items() if k not in _VOLATILE_KEYS}
        if isinstance(node, list):
            return [clean(v) for v in node]
        return node

    return json.dumps(clean(data), sort_keys=True, ensure_ascii=False).encode("utf-8")


def tree_digest(folder: Path) -> str:
    """A hash of every file's relative name and content (JSON compared without timestamps),
    ignoring caches and the trash."""
    h = hashlib.sha256()
    folder = Path(folder)
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        rel = path.relative_to(folder)
        if any(part in _IGNORED for part in rel.parts):
            continue
        h.update(rel.as_posix().encode("utf-8") + b"\0")
        try:
            raw = path.read_bytes()
        except OSError:
            return ""
        h.update(_normalised_json(raw) if path.suffix == ".json" else raw)
        h.update(b"\0")
    return h.hexdigest()


def strip_copy_suffix(name: str) -> str:
    """``maze_1_3`` -> ``maze_1`` (the ``_2``, ``_3`` the old promotion appended)."""
    head, _, tail = name.rpartition("_")
    return head if head and tail.isdigit() and int(tail) >= 2 else name


def untouched_example_copies(projects_dir: Path, root: Optional[Path] = None) -> List[Tuple[Path, str]]:
    """Folders of ``projects_dir`` that are byte-identical to a bundled example.

    Returns ``[(folder, example name)]``. A copy with ANY difference is the student's own work
    and is never listed.
    """
    root = Path(root) if root else examples_dir()
    projects_dir = Path(projects_dir)
    if not projects_dir.is_dir() or not root.is_dir():
        return []
    digests: Dict[str, str] = {}
    found = []
    for folder in sorted(p for p in projects_dir.iterdir() if p.is_dir()):
        if not (folder / "project.json").exists():
            continue
        base = strip_copy_suffix(folder.name)
        for candidate in dict.fromkeys((folder.name, base)):
            ex = root / candidate
            if not (ex / "project.json").exists():
                continue
            if candidate not in digests:
                digests[candidate] = tree_digest(ex)
            if digests[candidate] and tree_digest(folder) == digests[candidate]:
                found.append((folder, candidate))
                break
    return found


def untouched_example_of(folder: Path, root: Optional[Path] = None) -> Optional[str]:
    """The example ``folder`` is an untouched copy of, or None (one folder, cheap to call)."""
    root = Path(root) if root else examples_dir()
    folder = Path(folder)
    if not (folder / "project.json").exists():
        return None
    for candidate in dict.fromkeys((folder.name, strip_copy_suffix(folder.name))):
        ex = root / candidate
        if (ex / "project.json").exists():
            want = tree_digest(ex)
            if want and tree_digest(folder) == want:
                return candidate
    return None


OLD_EXAMPLES_FOLDER = "Old examples"


def move_to_old_examples(copies: List[Path], projects_dir: Path) -> List[Path]:
    """Move untouched example copies into ``<projects_dir>/Old examples`` (never delete them).

    Returns the new locations. A name already taken there gets a ``_2``, ``_3`` suffix.
    """
    dest_root = Path(projects_dir) / OLD_EXAMPLES_FOLDER
    moved = []
    for folder in copies:
        folder = Path(folder)
        if not folder.is_dir():
            continue
        dest_root.mkdir(parents=True, exist_ok=True)
        dest = dest_root / folder.name
        n = 2
        while dest.exists():
            dest = dest_root / f"{folder.name}_{n}"
            n += 1
        shutil.move(str(folder), str(dest))
        moved.append(dest)
    return moved
