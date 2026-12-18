"""W5: web/src/blockly_sync.js (fold + round-trip diff) must behave like the desktop's Python modules. It guards
student work, so it is compared on every bundled object, on the desktop's own cases and on random inputs."""
import json
import random
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

from editors.object_editor.blockly_roundtrip import diff_events, summarize_issues
from editors.object_editor import flat_conditionals

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="needs node")

NAMES = sorted(flat_conditionals.QUESTION_ACTIONS)[:4] + sorted(flat_conditionals.FOLDABLE) + [
    "else_action", "else", "start_block", "end_block", "repeat", "next_room", "destroy_instance", "set_score"]
VALUES = [0, 1, "0", "1", "1.0", " 2 ", True, False, "true", "false", "self", "sel", "instance", "up", "left",
          ["up", "left"], "['left', 'up']", [90, 180], -270, "-90", "stop", -1, "x+1", "nan?", "", "1_000", 1000, "3", "less_equal", {"a": "1"}]
KEYS = ["directions", "operation", "value", "target", "then_actions"]


def rand_action(rng, depth=0):
    a = {rng.choice(["action"] * 9 + ["type"]): rng.choice(NAMES)}
    if rng.random() < 0.6:
        params = {}
        for k in rng.sample(KEYS, rng.randint(0, 3)):
            params[k] = [rand_action(rng, depth + 1) for _ in range(rng.randint(0, 2))] if k == "then_actions" and depth < 2 else rng.choice(VALUES)
        if depth < 2 and rng.random() < 0.15:
            params["else_actions"] = [rand_action(rng, depth + 1)]
        a["parameters"] = params
    return a


def rand_events(rng):
    events = {}
    for name in rng.sample(["create", "step", "alarm_0", "keyboard", "alarm", "collision_with_obj"], rng.randint(1, 3)):
        actions = [rand_action(rng) for _ in range(rng.randint(0, 7))]
        if name == "keyboard":
            events[name] = {"Left": {"actions": actions}, "up": {"actions": []}}
        elif name == "alarm":
            events[name] = {"alarm_1": {"actions": actions}}
        else:
            events[name] = {"actions": actions}
    return events


def sample_events():
    out = []
    for f in sorted((ROOT / "examples").glob("*/objects/*.json")):
        events = json.loads(f.read_text(encoding="utf-8")).get("events")
        if events:
            out.append(events)
    assert len(out) > 50
    return out


@needs_node
def test_fold_and_diff_match_the_python_modules(tmp_path):
    rng = random.Random(20261214)
    folds = sample_events() + [rand_events(rng) for _ in range(3000)]
    pairs = []
    for events in folds:
        pairs.append((events, flat_conditionals.fold_events(events)))
        pairs.append((events, rand_events(rng)))
        mutated = json.loads(json.dumps(events))
        for data in mutated.values():
            for a in data.get("actions", [])[:2]:
                a.setdefault("parameters", {})[rng.choice(KEYS[:4])] = rng.choice(VALUES)
        pairs.append((events, mutated))
    want_fold = [flat_conditionals.fold_events(e) for e in folds]
    want_diff = [[[w, k, a, b] for w, k, a, b in diff_events(x, y)] for x, y in pairs]

    script = tmp_path / "probe.mjs"
    script.write_text(textwrap.dedent(f"""
        import {{ readFileSync }} from 'node:fs';
        import {{ foldEvents, diffEvents, summarizeIssues }} from '{(ROOT / "web" / "src" / "blockly_sync.js").as_uri()}';
        const {{ folds, pairs }} = JSON.parse(readFileSync(0, 'utf8'));
        const diffs = pairs.map(([a, b]) => diffEvents(a, b));
        process.stdout.write(JSON.stringify({{ folds: folds.map(foldEvents), diffs, sums: diffs.map((d) => summarizeIssues(d)) }}));
    """), encoding="utf-8")
    res = subprocess.run([NODE, str(script)], input=json.dumps({"folds": folds, "pairs": pairs}), capture_output=True, text=True, timeout=120)
    assert res.returncode == 0, res.stderr
    got = json.loads(res.stdout)

    changed = 0
    for i, (want, have) in enumerate(zip(want_fold, got["folds"])):
        assert want == have, f"fold #{i}: {json.dumps(folds[i])}"
        changed += want != folds[i]
    assert changed > 100                                     # the random inputs really exercise folding
    nonempty = 0
    for i, (want, have) in enumerate(zip(want_diff, got["diffs"])):
        # param-changed carries Python reprs for people; compare everything else exactly
        strip = lambda rows: [[w, k, a, b.split(":")[0] if k == "param-changed" else b] for w, k, a, b in rows]
        assert strip(want) == strip(have), f"diff #{i}: {json.dumps(pairs[i])}"
        nonempty += bool(want)
        if want and not any(r[1] == "param-changed" for r in want):
            assert got["sums"][i] == summarize_issues([tuple(r) for r in want])
    assert nonempty > 1000


@pytest.mark.parametrize("key,value", [("operation", "equal"), ("directions", "up")])
def test_a_parameter_blockly_added_is_not_a_crash(key, value):
    """diff_events used to raise KeyError here, so the desktop never decided whether to lock the object."""
    before = {"create": {"actions": [{"action": "test_score"}]}}
    after = {"create": {"actions": [{"action": "test_score", "parameters": {key: value}}]}}
    assert diff_events(before, after) == []
