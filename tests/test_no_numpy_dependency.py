"""numpy is not a dependency (owner's decision 2026-09-06, reaffirmed 2027-01-02).

It would be a hard dependency of the IDE and of every exported desktop game, and
would speed up only the desktop renderer while HTML5 and Kivy must stay alike.
Reasoning: CLAUDE.md ("numpy is not a dependency") and
docs/BLOCK_WORLD_PERF_PLAN.md ("DECIDED"). Change these tests only with the
owner's go-ahead.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USES = re.compile(r"^\s*(?:import\s+numpy|from\s+numpy)\b|\b(?:surfarray|sndarray)\b", re.M)


def _project_python_files():
    try:
        names = subprocess.run(["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True,
                               text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        names = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*.py")
                 if "venv" not in p.parts and ".git" not in p.parts]
    return [n for n in names if not n.startswith("tests/")]


def test_no_project_code_uses_numpy():
    users = []
    for name in _project_python_files():
        path = ROOT / name
        if not path.is_file():
            continue
        code = "\n".join(line.split("#")[0] for line in
                         path.read_text(encoding="utf-8", errors="replace").splitlines())
        if USES.search(code):  # comments may explain the decision
            users.append(name)
    assert not users, f"numpy (or surfarray/sndarray) used in: {users}"


def test_numpy_is_not_a_declared_dependency():
    for path in [*ROOT.glob("requirements*.txt"), ROOT / "pyproject.toml"]:
        lines = [l.split("#")[0].strip().lower()
                 for l in path.read_text(encoding="utf-8").splitlines()]
        assert not any(re.match(r"['\"]?numpy\b", l) for l in lines), path.name


def test_the_builds_keep_numpy_out():
    spec = (ROOT / "PyGameMaker.spec").read_text(encoding="utf-8")
    excludes = spec[spec.index("excludes=["):]
    assert "'numpy'" in excludes[:excludes.index("]")]
    exporter = (ROOT / "export" / "desktop" / "pygame_desktop_exporter.py").read_text(encoding="utf-8")
    assert '"numpy"' in exporter
