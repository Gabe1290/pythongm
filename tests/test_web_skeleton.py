"""W1 of docs/WEB_IDE_LITE_PLAN.md: the browser editor's skeleton (web/).

The JS unit tests live in web/test and run with `cd web && node --test` (CI job "web-tests").
These Python tests pin what must stay identical to the desktop build and need a `node` binary
(skipped without one): the format-version guard, and zip files going both ways between the two.
"""
import hashlib
import json
import re
import shutil
import subprocess
import textwrap
import zipfile
from pathlib import Path

import pytest

from core.project_format import SUPPORTED_FORMAT, ProjectTooNewError, check_project_format

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="needs node")


def run_node(tmp_path, source, *args):
    script = tmp_path / "probe.mjs"
    script.write_text(textwrap.dedent(source), encoding="utf-8")
    res = subprocess.run([NODE, str(script), *args], capture_output=True, text=True, timeout=120, cwd=tmp_path)
    assert res.returncode == 0, res.stderr
    return res.stdout


def test_js_supported_format_is_the_python_one():
    src = (WEB / "src" / "project_format.js").read_text(encoding="utf-8")
    m = re.search(r"SUPPORTED_FORMAT\s*=\s*\[(\d+),\s*(\d+)\]", src)
    assert m and (int(m.group(1)), int(m.group(2))) == SUPPORTED_FORMAT


@needs_node
def test_format_guard_agrees_with_the_desktop_on_every_value(tmp_path):
    values = [None, "1.0", "1", "1.9", "1.10", "2.0", "2", "3.1", " 2 ", "2x", "1.x", "abc", "", "1.2.3", "1.2.3.x",
              "-1", "+2", "1.-5", 1, 2, 1.5, 2.0, 0, True, False, [], {}, "١.٩", "٢.٠", "𝟐.𝟎", "𝟏.𝟗"]
    absent = object()
    py = []
    for v in values + [absent]:
        proj = {} if v is absent else {"format_version": v}
        try:
            py.append(list(check_project_format(proj)))
        except ProjectTooNewError as e:
            py.append(["too-new", *e.fmt])
    cases = [None if v is absent else {"v": v} for v in values] + [None]
    out = run_node(tmp_path, f"""
        import {{ checkProjectFormat }} from '{(WEB / "src" / "project_format.js").as_uri()}';
        const cases = {json.dumps([c for c in cases])};
        const res = cases.map((c) => {{
          const proj = c === null ? {{}} : {{ format_version: c.v }};
          try {{ return checkProjectFormat(proj); }} catch (e) {{ return ['too-new', ...e.fmt]; }}
        }});
        console.log(JSON.stringify(res));
    """)
    js = json.loads(out)
    # Python's int() accepts digits of any script; a too-new project must not slip through as "2.0" in Arabic-Indic digits
    for v, a, b in zip(values + [absent], py, js):
        assert a == b, f"format_version={v!r}: desktop {a} vs web {b}"


@needs_node
@pytest.mark.parametrize("sample", ["maze_1", "plateforme_3", "microbit_1"])
def test_web_reads_the_desktop_zip_and_saves_it_back_unchanged(tmp_path, sample):
    src = ROOT / "examples" / sample
    zip_in = tmp_path / "in.zip"
    with zipfile.ZipFile(zip_in, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(src).as_posix())
    zip_out = tmp_path / "out.zip"
    run_node(tmp_path, f"""
        import {{ readFileSync, writeFileSync }} from 'node:fs';
        import {{ Project }} from '{(WEB / "src" / "project.js").as_uri()}';
        const p = await Project.fromZip(readFileSync(process.argv[2]));
        writeFileSync(process.argv[3], await p.toZip());
    """, str(zip_in), str(zip_out))
    with zipfile.ZipFile(zip_out) as z:
        assert z.testzip() is None
        got = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}
    want = {f.relative_to(src).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in src.rglob("*") if f.is_file()}
    assert got == want                      # same files, same bytes: nothing lost on a web round trip


@needs_node
def test_a_zip_written_by_the_web_opens_with_the_desktop_code(tmp_path):
    from utils.project_compression import ProjectCompressor
    src = ROOT / "examples" / "maze_1"
    zip_in = tmp_path / "in.zip"
    with zipfile.ZipFile(zip_in, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(src).as_posix())
    zip_out = tmp_path / "web.zip"
    run_node(tmp_path, f"""
        import {{ readFileSync, writeFileSync }} from 'node:fs';
        import {{ Project }} from '{(WEB / "src" / "project.js").as_uri()}';
        const p = await Project.fromZip(readFileSync(process.argv[2]));
        p.data.name = 'Renamed on the web'; p.touch();
        writeFileSync(process.argv[3], await p.toZip());
    """, str(zip_in), str(zip_out))
    out_dir = tmp_path / "unzipped"
    assert ProjectCompressor.decompress_project(zip_out, out_dir)
    assert json.loads((out_dir / "project.json").read_text(encoding="utf-8"))["name"] == "Renamed on the web"
    assert (out_dir / "objects" / "obj_person.json").read_bytes() == (src / "objects" / "obj_person.json").read_bytes()


def test_ci_runs_the_node_tests_as_their_own_job():
    wf = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    assert "web-tests:" in wf
    job = wf[wf.index("web-tests:"):]
    nxt = re.search(r"\n  [a-z][\w-]*:\n", job[10:])
    job = job[: 10 + nxt.start()] if nxt else job
    assert "actions/setup-node" in job and "node --test" in job
    code = "\n".join(l for l in job.splitlines() if not l.strip().startswith("#"))
    assert "|" not in code.split("node --test", 1)[1].split("\n", 1)[0] and "tee" not in code, "a piped test run would hide a failing status (see CLAUDE.md, CI landmines)"
