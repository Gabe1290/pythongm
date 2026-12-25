#!/usr/bin/env python3
"""
Shared tutorials-path resolution for the tutorial dialog and panel.

`TutorialDialog` and `TutorialPanel` carried a byte-identical
`_get_localized_tutorials_path`. They are unrelated widgets (QDialog vs
QWidget) and the method only needs the base path, so the logic lives here as
a pure function; each widget keeps a thin `_get_localized_tutorials_path`
wrapper.

Note: the audit also listed `load_tutorial_list` as duplicated — it is not.
The two implementations diverge materially (panel reads `tutorial.json` in the
folder fallback and the dialog does not; the dialog disables placeholder list
items and resets a description label; different `folder` values), so folding
them would change behaviour, not preserve it. Left untouched by design.
"""


def localized_tutorials_path(base_tutorials_path):
    """Get the tutorials path for the current language, falling back to English"""
    if not base_tutorials_path:
        return None

    # Get current language
    try:
        from core.language_manager import get_language_manager
        language_manager = get_language_manager()
        current_lang = language_manager.get_current_language()
    except Exception:
        current_lang = 'en'

    # Check for language-specific folder
    if current_lang and current_lang != 'en':
        localized_path = base_tutorials_path / current_lang
        if localized_path.exists() and (localized_path / "index.json").exists():
            return localized_path

    # Fall back to base path (English)
    return base_tutorials_path


ROOT_KEY = '_root'   # an index entry's own lessons folder (the language's, or the English one)


def merged_tutorial_index(base_tutorials_path):
    """The lesson list for the current language, merged lesson by lesson.

    The English index (``<base>/index.json``) decides which lessons exist and their order. A lesson
    the language's folder has (an entry in ``<base>/<lang>/index.json`` whose folder exists) is shown
    from there, with its translated title; every other lesson is the English one. Each entry carries
    its folder under ``ROOT_KEY`` so the page loader opens it from the right place.

    Until 2026-12-25 the panel used ONE folder per language, so a part-translated folder (a first
    Japanese lesson) would have hidden every lesson not yet translated. Returns None when there is
    no English index at all (the callers then scan folders as before)."""
    import json
    from pathlib import Path

    if not base_tutorials_path:
        return None
    base = Path(base_tutorials_path)
    try:
        english = json.loads((base / "index.json").read_text(encoding="utf-8")).get('tutorials', [])
    except (OSError, ValueError):
        return None
    local_root = localized_tutorials_path(base)
    local = {}
    if local_root is not None and Path(local_root) != base:
        try:
            entries = json.loads((Path(local_root) / "index.json").read_text(encoding="utf-8"))
            for entry in entries.get('tutorials', []):
                folder = entry.get('folder')
                if folder and (Path(local_root) / folder).is_dir():
                    local[folder] = entry
        except (OSError, ValueError):
            local = {}
    merged = []
    for entry in english:
        own = local.get(entry.get('folder'))
        chosen = dict(own if own is not None else entry)
        chosen[ROOT_KEY] = str(local_root if own is not None else base)
        merged.append(chosen)
    return merged
