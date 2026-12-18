#!/usr/bin/env python3
"""Count the example copies an old IDE left in a student's projects folder.

    python3 tools/classroom_projects_audit.py [PROJECTS_DIR]

Defaults to ~/Documents/PyGameMaker Projects and the user's Recent Projects list
(docs/CLASSROOM_PROJECTS_PLAN.md, A0). Read-only: it never moves or deletes anything.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils import examples  # noqa: E402


def audit(projects_dir: Path, recent=()):
    copies = examples.untouched_example_copies(projects_dir)
    names = {str(p) for p, _ in copies}
    return {
        "projects_dir": str(projects_dir),
        "untouched_example_copies": [{"folder": str(p), "example": n} for p, n in copies],
        "recent_total": len(list(recent)),
        "recent_that_are_untouched_copies": [r for r in recent if r in names],
    }


def main(argv):
    projects = Path(argv[1]) if len(argv) > 1 else Path.home() / "Documents" / "PyGameMaker Projects"
    cfg = Path.home() / ".pygamemaker" / "config.json"
    try:
        recent = json.loads(cfg.read_text(encoding="utf-8")).get("recent_projects", [])
    except (OSError, ValueError):
        recent = []
    report = audit(projects, recent)
    print(json.dumps(report, indent=1, ensure_ascii=False))
    print(f"\n{len(report['untouched_example_copies'])} untouched example copies, "
          f"{len(report['recent_that_are_untouched_copies'])} of them in Recent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
