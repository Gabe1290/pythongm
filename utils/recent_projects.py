"""Which paths belong in the Recent Projects list.

Recent means "mine" (docs/CLASSROOM_PROJECTS_PLAN.md, part A): projects the student created,
saved or opened from disk. Never a bundled example, never a scratch copy of one, never a folder
that no longer exists, and a project that is still completely empty does not outlive the session
that created it. Pure functions: callers pass the paths in and store the result.
"""

import json
from pathlib import Path
from typing import Iterable, List, Optional

from utils import examples

# project.json "assets" categories whose content makes a project worth remembering.
_CONTENT_KINDS = ("objects", "rooms", "sprites", "sounds", "backgrounds", "scripts",
                  "fonts", "paths", "timelines", "playgrounds")


def is_empty_project(folder: Path) -> bool:
    """True for a project with no objects, rooms, sprites, sounds ... at all.

    A project that cannot be read is NOT called empty (it is left alone, never hidden).
    """
    try:
        data = json.loads((Path(folder) / "project.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    assets = data.get("assets") if isinstance(data, dict) else None
    if not isinstance(assets, dict):
        return False
    return not any(assets.get(kind) for kind in _CONTENT_KINDS)


def should_remember(path: str, current: Optional[str] = None,
                    scratch: Optional[Path] = None, bundle: Optional[Path] = None) -> bool:
    """Whether ``path`` may stay in (or enter) the recent list."""
    p = Path(path)
    if current and str(p) == str(current):
        return not _is_example(p, scratch, bundle)
    if _is_example(p, scratch, bundle):
        return False
    if p.suffix == ".zip":
        return p.is_file()
    if not (p / "project.json").is_file():
        return False
    return True


def _is_example(p: Path, scratch: Optional[Path], bundle: Optional[Path]) -> bool:
    try:
        resolved = p.resolve()
        if resolved.is_relative_to((bundle or examples.examples_dir()).resolve()):
            return True
    except (OSError, ValueError):
        pass
    return examples.is_scratch_path(p, scratch) or examples.marker_example(p) is not None


def prune(paths: Iterable[str], current: Optional[str] = None, drop_empty: bool = True,
          scratch: Optional[Path] = None, bundle: Optional[Path] = None) -> List[str]:
    """``paths`` without examples, scratch copies, missing folders and (optionally) projects that
    are still empty. The project open right now is never dropped for being empty."""
    kept: List[str] = []
    for path in paths:
        if path in kept or not should_remember(path, current, scratch, bundle):
            continue
        if drop_empty and path != current and Path(path).suffix != ".zip" \
                and is_empty_project(Path(path)):
            continue
        kept.append(path)
    return kept
