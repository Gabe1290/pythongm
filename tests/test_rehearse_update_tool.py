"""U12: tools/rehearse_update.py lays out a local update rehearsal, and the
real update code (manifest fetch, offer rule, download, unpack, self-test)
accepts what it makes. Stub "builds" stand in for PyInstaller executables."""

import datetime
import importlib.util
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
def test_run_script_sets_the_rehearsal_environment(builds, tmp_path):
    tool = _tool()
    out = tmp_path / "it's here"                                      # a quote in the path
    r = tool.make_rehearsal(*builds, out, platform="linux-x86_64")
    env_dump = tmp_path / "env.txt"
    installed = r["installed"]
    installed.write_text(f"#!{sys.executable}\nimport os\n"
                         f"open({str(env_dump)!r}, 'w').write(os.environ['HOME'] + '|' + "
                         f"os.environ[{checker.ENV_URL!r}])\n")
    subprocess.run([str(r["script"])], check=True, timeout=30)
    home, url = env_dump.read_text().split("|")
    assert home == str(r["home"].resolve()) and url == r["latest"].resolve().as_uri()


def test_windows_layout(builds, tmp_path):
    tool = _tool()
    r = tool.make_rehearsal(*builds, tmp_path / "w", platform="windows",
                            old_version="1.6.3", new_version="1.6.4-rc.1")
    assert r["installed"].name == "PyGameMaker.exe" and r["script"].name == "run.bat"
    assert (tmp_path / "w" / "server" / "PyGameMaker.exe").read_bytes() == builds[1].read_bytes()
    bat = r["script"].read_text()
    assert "USERPROFILE=" in bat and checker.ENV_URL in bat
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
