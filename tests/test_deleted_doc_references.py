"""References to deleted planning documents stay marked (docs/DELETED_DOCS.md).

Many planning docs were deleted once their work was done, while comments,
docstrings and example guides kept naming them. Every such reference must now
either be marked "deleted" (code) or link to the file's last version on GitHub
(guides), and every deleted doc still named must be in the index, which says how
to read it. A reference to a doc that was never there at all fails too.
"""

import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "docs" / "DELETED_DOCS.md"

# Paths that are not references to documents: test fixtures and a git-ignored
# local file.
NOT_REFERENCES = ("docs/handouts/01_x/", "docs/junior/student.md")
SKIP_DIRS = ("docs/", "wiki/")  # history and its own pages, kept as written
SKIP_FILES = {"CLAUDE.md", "TODO.md", "CHANGELOG.md", ".gitignore",
              "tests/test_deleted_doc_references.py"}  # names one on purpose
REF = re.compile(r"(?<![\w/:^.])(?:\.\./)*(docs/[A-Za-z0-9_./-]+?\.md)(?![\w/])")
MARK = re.compile(r"^(?:`)?(?:'s)?`?(?: \(deleted|, deleted| deleted)")


def _indexed():
    text = INDEX.read_text(encoding="utf-8")
    return dict((p, u) for u, p in re.findall(
        r"\((https://github\.com/Gabe1290/pythongm/blob/[0-9a-f]{40}/(docs/[^)]+))\)", text))


def _tracked_text_files():
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout.split("\n")
    except (OSError, subprocess.CalledProcessError):
        out = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()]
    for rel in out:
        rel = rel.replace(os.sep, "/")
        if not rel or rel.startswith(SKIP_DIRS) or rel in SKIP_FILES:
            continue
        if not rel.endswith((".py", ".js", ".md", ".json", ".html", ".txt", ".cfg", ".toml", ".yml")):
            continue
        path = ROOT / rel
        if path.is_file():
            yield rel, path.read_text(encoding="utf-8", errors="replace")


def _problems():
    indexed = _indexed()
    problems = []
    for rel, text in _tracked_text_files():
        for m in REF.finditer(text):
            name = m.group(1)
            if name.startswith(NOT_REFERENCES) or (ROOT / name).exists():
                continue
            where = f"{rel}:{text.count(chr(10), 0, m.start()) + 1} {name}"
            if name not in indexed:
                problems.append(f"{where}: not a doc, and not in docs/DELETED_DOCS.md")
            elif rel.endswith(".md"):
                if text[max(0, m.start() - 2):m.start()] == "](":
                    problems.append(f"{where}: relative link to a deleted doc")
            elif not (MARK.match(text[m.end():m.end() + 14])
                      or "deleted" in text[max(0, m.start() - 12):m.start()]):
                problems.append(f"{where}: not marked (deleted)")
    return problems


def test_every_reference_to_a_deleted_doc_is_marked():
    problems = _problems()
    assert not problems, "\n".join(problems[:40])


def test_the_index_lists_only_docs_that_are_gone():
    indexed = _indexed()
    assert len(indexed) >= 28
    for name, url in indexed.items():
        assert not (ROOT / name).exists(), f"{name} exists again: drop it from the index"
        assert url.endswith("/" + name)


def test_the_guides_link_to_the_last_version_on_github():
    """A guide shown in the IDE must not link to a file that is not there."""
    guide = (ROOT / "examples" / "treasure" / "README.md").read_text(encoding="utf-8")
    assert "](https://github.com/Gabe1290/pythongm/blob/" in guide
    assert "](../../docs/GMK_IMPORTER_HARDENING_PLAN.md)" not in guide
