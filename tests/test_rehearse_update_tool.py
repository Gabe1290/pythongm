"""U12: tools/rehearse_update.py lays out a local update rehearsal, and the
real update code (manifest fetch, offer rule, download, unpack, self-test)
accepts what it makes. Stub "builds" stand in for PyInstaller executables."""

import datetime
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from core.updates import checker, installer, swap, version_check

ROOT = Path(__file__).resolve().parents[1]
posix_only = pytest.mark.skipif(sys.platform == "win32", reason="shebang stub executables")


def _tool():
    spec = importlib.util.spec_from_file_location("rehearse_update", ROOT / "tools" / "rehearse_update.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _stub(path, version, ok=True):
    """A fake build: answers --pygm-self-test like main.py does."""
    line = f"PYGM_SELF_TEST_OK {version}" if ok else "PYGM_SELF_TEST_FAILED boom"
    path.write_text(f"#!{sys.executable}\nimport sys\n"
                    "if sys.argv[1:2] == ['--pygm-self-test']:\n"
                    f"    open(sys.argv[2], 'w').write({line!r})\n"
                    f"print('running {version}')\n")
    path.chmod(0o755)
    return path


@pytest.fixture
def builds(tmp_path):
    return _stub(tmp_path / "old", "1.6.3"), _stub(tmp_path / "new", "1.6.4-rc.1")


@posix_only
def test_layout_and_versions(builds, tmp_path):
    tool = _tool()
    out = tmp_path / "rehearsal"
    r = tool.make_rehearsal(*builds, out, platform="linux-x86_64")
    assert (r["old_version"], r["new_version"]) == ("1.6.3", "1.6.4-rc.1")
    assert r["installed"] == out / "install" / "PyGameMaker"
    assert r["installed"].read_bytes() == builds[0].read_bytes()
    assert sorted(p.name for p in (out / "server").iterdir()) == ["PyGameMaker-Linux.tar.gz", "latest.json"]
    assert list((out / "home").iterdir()) == []


@posix_only
def test_the_real_update_code_accepts_it(builds, tmp_path, monkeypatch):
    """Everything the IDE does up to the swap, against the generated folder."""
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "rehearsal", platform="linux-x86_64")
    url = r["latest"].as_uri()
    monkeypatch.setenv(checker.ENV_URL, url)
    manifest = checker.fetch_manifest(checker.manifest_url())
    assert manifest and manifest["version"] == "1.6.4-rc.1"
    now = datetime.datetime.now(datetime.timezone.utc)
    assert version_check.should_offer(manifest, "1.6.3", now)          # automatic: past 48 h
    downloaded = installer.download(manifest, "linux-x86_64", r["installed"].parent, frozen=True)
    assert downloaded.read_bytes() == builds[1].read_bytes()
    ok, detail = swap.self_test(downloaded, "1.6.4-rc.1")
    assert ok, detail


@posix_only
def test_run_script_works_after_the_kit_is_moved(builds, tmp_path):
    """The kit is built in one place and used in another (the Windows one comes
    from a GitHub runner): the script must find its own folder."""
    import shutil
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "built", platform="linux-x86_64")
    moved = tmp_path / "it's moved here"                         # a quote and a space
    shutil.move(str(tmp_path / "built"), str(moved))
    env_dump = tmp_path / "env.txt"
    (moved / "install" / "PyGameMaker").write_text(
        f"#!{sys.executable}\nimport os\n"
        f"open({str(env_dump)!r}, 'w').write(os.environ['HOME'] + '|' + os.environ[{checker.ENV_URL!r}])\n")
    subprocess.run([str(moved / "run.sh")], check=True, timeout=30,
                   env={k: v for k, v in os.environ.items() if k != tool.DRY_RUN})
    home, url = env_dump.read_text().split("|")
    assert home == str(moved / "home")
    assert checker.fetch_manifest(url)["version"] == r["new_version"]


@posix_only
def test_verify_kit_passes_after_a_move_and_catches_damage(builds, tmp_path):
    import shutil
    tool = _tool()
    tool.make_rehearsal(*builds, tmp_path / "built", platform="linux-x86_64")
    moved = tmp_path / "my kit"
    shutil.move(str(tmp_path / "built"), str(moved))
    info = tool.verify_kit(moved)
    assert (info["old_version"], info["new_version"]) == ("1.6.3", "1.6.4-rc.1")
    assert tool.main(["--verify-kit", str(moved)]) == 0
    with open(moved / "server" / "PyGameMaker-Linux.tar.gz", "ab") as fh:   # one byte too many
        fh.write(b"x")
    with pytest.raises(tool.RehearsalError, match="could not download"):
        tool.verify_kit(moved)
    assert tool.main(["--verify-kit", str(moved)]) == 1


@posix_only
def test_verify_kit_checks_the_scripts_home_folder(builds, tmp_path):
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "k", platform="linux-x86_64")
    script = r["script"]
    script.write_text(script.read_text().replace('HOME="$KIT/home"', 'HOME="$KIT"'))
    with pytest.raises(tool.RehearsalError, match="home folder"):
        tool.verify_kit(tmp_path / "k")


def test_readme_in_both_languages(builds, tmp_path):
    tool = _tool()
    tool.make_rehearsal(*builds, tmp_path / "k", platform="windows",
                        old_version="1.6.3", new_version="1.6.4-rc.1")
    raw = (tmp_path / "k" / "README.txt").read_bytes()
    assert b"\r\n" in raw                                        # Notepad-friendly
    text = raw.decode("utf-8")
    for needle in ("run.bat", "Install", "Restart Now", "PyGameMaker.old.exe",
                   "Installer", "Redémarrer maintenant", "Vérification de la nouvelle version",
                   "« home »", "Aide -> À propos"):
        assert needle in text, needle


def test_windows_layout(builds, tmp_path):
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "w", platform="windows",
                            old_version="1.6.3", new_version="1.6.4-rc.1")
    assert r["installed"].name == "PyGameMaker.exe" and r["script"].name == "run.bat"
    assert (tmp_path / "w" / "server" / "PyGameMaker.exe").read_bytes() == builds[1].read_bytes()
    bat = r["script"].read_bytes().decode("utf-8")
    assert "\r\n" in bat and "\n" not in bat.replace("\r\n", "")       # cmd wants CRLF
    lines = bat.split("\r\n")
    assert 'set "KIT=%~dp0"' in lines and 'set "USERPROFILE=%KIT%home"' in lines
    assert r'set "KITURL=%KIT:\=/%"' in lines                         # backslashes -> slashes
    assert f'set "{checker.ENV_URL}=file:///%KITURL%server/latest.json"' in lines
    start = r'start "" "%KIT%install\PyGameMaker.exe"'
    assert start in lines and lines.index(":run") < lines.index(start)
    assert str(tmp_path) not in bat                                   # nothing absolute
    assert json.loads((tmp_path / "w" / "kit.json").read_text())["script"] == "run.bat"
    assert version_check.parse_manifest(r["latest"].read_bytes())["assets"].keys() == {"windows"}


@pytest.mark.parametrize("kwargs, message", [
    ({"old_version": "1.6.4", "new_version": "1.6.4"}, "must be newer"),
    ({"old_version": "1.6.3", "new_version": "1.6.4", "platform": "macos-arm"}, "only for"),
])
def test_refusals(builds, tmp_path, kwargs, message):
    tool = _tool()
    kwargs.setdefault("platform", "linux-x86_64")
    with pytest.raises(tool.RehearsalError, match=message):
        tool.make_rehearsal(*builds, tmp_path / "x", **kwargs)


@posix_only
def test_a_new_build_that_fails_its_self_test_is_refused(tmp_path):
    tool = _tool()
    old = _stub(tmp_path / "old", "1.6.3")
    new = _stub(tmp_path / "new", "1.6.4", ok=False)
    with pytest.raises(tool.RehearsalError, match="failed its self-test"):
        tool.make_rehearsal(old, new, tmp_path / "x", platform="linux-x86_64")


def test_refuses_a_non_empty_folder(builds, tmp_path):
    tool = _tool()
    out = tmp_path / "busy"
    out.mkdir()
    (out / "keep.txt").write_text("mine")
    with pytest.raises(tool.RehearsalError, match="not empty"):
        tool.make_rehearsal(*builds, out, platform="linux-x86_64",
                            old_version="1.6.3", new_version="1.6.4")
    assert (out / "keep.txt").read_text() == "mine"


def test_checklist_explains_both_rehearsals():
    qa = (ROOT / "docs" / "RELEASE_QA_CHECKLIST.md").read_text(encoding="utf-8")
    section = qa.split("### 18b.", 1)[1].split("\n---", 1)[0]
    assert "tools/rehearse_update.py" in section and (ROOT / "tools" / "rehearse_update.py").is_file()
    assert checker.ENV_URL in section and "releases/download/vX.Y.Z-rc.2/latest.json" in section


def test_readme_quotes_the_real_french_labels(builds, tmp_path):
    """Every French label the README quotes is what the French IDE shows."""
    tool = _tool()
    tool.make_rehearsal(*builds, tmp_path / "k", platform="windows",
                        old_version="1.6.3", new_version="1.6.4-rc.1")
    text = (tmp_path / "k" / "README.txt").read_text(encoding="utf-8")
    ts = (ROOT / "translations" / "pygm2_fr.ts").read_text(encoding="utf-8")
    for source, label in (("PyGameMaker {0} is available.", "PyGameMaker {0} est disponible."),
                          ("Install", "Installer"), ("Restart Now", "Redémarrer maintenant"),
                          ("Checking the new version...", "Vérification de la nouvelle version...")):
        assert f"<source>{source}</source>\n        <translation>{label}</translation>" in ts, source
        assert label.replace("{0}", "1.6.4-rc.1") in text, label


def test_windows_kit_workflow_never_publishes():
    """.github/workflows/update-rehearsal.yml: manual only, read-only token,
    makes the kit with this tool and checks it on Windows before uploading."""
    wf = (ROOT / ".github" / "workflows" / "update-rehearsal.yml").read_text(encoding="utf-8")
    on = wf.split("\non:\n", 1)[1].split("\n\n", 1)[0]
    assert on.strip() == "workflow_dispatch:"
    assert "contents: read" in wf and "contents: write" not in wf
    for forbidden in ("action-gh-release", "gh release", "git push", "git tag"):
        assert forbidden not in wf, forbidden
    make = wf.index("python tools/rehearse_update.py build-old/PyGameMaker.exe build-new/PyGameMaker.exe kit --platform windows")
    verify = wf.index("python tools/rehearse_update.py --verify-kit kit")
    upload = wf.index("actions/upload-artifact")
    assert "runs-on: windows-latest" in wf and make < verify < upload


@posix_only
def test_dry_run_never_starts_the_program(builds, tmp_path):
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "k", platform="linux-x86_64")
    marker = tmp_path / "started"
    r["installed"].write_text(f"#!{sys.executable}\nopen({str(marker)!r}, 'w').write('x')\n")
    tool.verify_kit(tmp_path / "k")
    assert not marker.exists()


def test_windows_dry_run_stops_before_starting(builds, tmp_path):
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "w", platform="windows",
                            old_version="1.6.3", new_version="1.6.4-rc.1")
    lines = r["script"].read_bytes().decode("utf-8").split("\r\n")
    dry = lines.index(f"if not defined {tool.DRY_RUN} goto run")
    assert lines[dry + 3] == "exit /b 0" and lines[dry + 4] == ":run"


@posix_only
def test_verify_kit_refuses_what_the_ide_would_not_offer(builds, tmp_path):
    import datetime as dt
    tool = _tool()
    made = dt.datetime(2026, 12, 7, 12, tzinfo=dt.timezone.utc)
    tool.make_rehearsal(*builds, tmp_path / "k", platform="linux-x86_64", now=made)
    assert tool.verify_kit(tmp_path / "k", now=made)
    with pytest.raises(tool.RehearsalError, match="not be offered"):
        tool.verify_kit(tmp_path / "k", now=made - dt.timedelta(hours=30))   # inside 48 h


@posix_only
def test_verify_kit_refuses_a_manifest_for_another_version(builds, tmp_path):
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "k", platform="linux-x86_64")
    data = json.loads(r["latest"].read_text())
    data["version"] = "1.6.5"
    r["latest"].write_text(json.dumps(data))
    with pytest.raises(tool.RehearsalError, match="cannot read"):
        tool.verify_kit(tmp_path / "k")
