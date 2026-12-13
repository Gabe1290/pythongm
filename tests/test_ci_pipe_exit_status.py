"""CI must see pytest's own exit status through ``| tee``.

GitHub runs a ``run:`` step with ``bash -e`` but WITHOUT ``pipefail`` unless
the step sets ``shell: bash``, so ``pytest ... | tee log || code=$?`` records
tee's status (always 0). From 2026-12-08 to 2026-12-13 the Integration job
reported green with a failing test in it this way (the widget job had the
same line). Every piped run must read ``${PIPESTATUS[0]}`` right after.
"""

from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"


def _piped_lines():
    for wf in sorted(WORKFLOWS.glob("*.yml")):
        lines = wf.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if "| tee" in line and not line.lstrip().startswith("#"):
                yield wf.name, i, line, lines


def test_there_are_piped_test_runs():
    assert any(True for _ in _piped_lines())


def test_no_status_taken_from_tee():
    bad = [(name, i + 1) for name, i, line, _ in _piped_lines()
           if "||" in line.split("| tee", 1)[1]]
    assert not bad, bad


def test_every_pipe_is_followed_by_pipestatus():
    missing = []
    for name, i, _line, lines in _piped_lines():
        following = [l for l in lines[i + 1:i + 6]
                     if l.strip() and not l.lstrip().startswith("#")]
        if not following or "${PIPESTATUS[0]}" not in following[0]:
            missing.append((name, i + 1))
    assert not missing, missing
