"""tools/check.py must catch what it is there for (seeded faults in a small copy of the repository)."""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


def _load(name):
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.pop(0)


check = _load("check")


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    (r / "docs").mkdir(parents=True)
    shutil.copytree(ROOT / "src" / "phitskit", r / "src" / "phitskit", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "pyproject.toml", r)
    shutil.copy(ROOT / "docs" / "changelog.md", r / "docs")
    for a in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                                            "commit", "-qm", "x"], ["tag", "v0.0.1"]):
        subprocess.run(["git", *a], cwd=r, check=True)
    return r


def _edit(repo, name, old, new):
    f = repo / name
    text = f.read_text(encoding="utf-8")
    assert old in text
    f.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_versions(repo):
    v, bad = check.check_versions(repo, "v0.0.1")
    assert not bad
    subprocess.run(["git", "tag", f"v{v}"], cwd=repo, check=True)
    _edit(repo, "src/phitskit/bragg.py", "import", "import  ")
    assert "the version is still" in check.check_versions(repo, f"v{v}")[1][0]
    _edit(repo, "pyproject.toml", f'version = "{v}"', 'version = "9.9.9"')
    assert "versions differ" in check.check_versions(repo, "v0.0.1")[1][0]


def test_changed_inputs_need_a_real_run(repo, tmp_path):
    ev = tmp_path / "evidence"
    ev.mkdir()
    assert check.check_inputs(repo, "v0.0.1", "1.0.0", ev)[0] == []
    _edit(repo, "src/phitskit/bnct.py", "icntl    = ", "icntl    =  ")          # same meaning, other text: still examined
    _edit(repo, "src/phitskit/phits_io.py", "def write_voxel_input(", "def write_voxel_input(_extra=0, *, ")
    blocked = check.check_inputs(repo, "v0.0.1", "1.0.0", ev)[0]
    assert "bsa_kansai_wwg.inp" in blocked[0] and "write_voxel_input (code)" in blocked[0]
    good = {"inputs_sha256": check.digest(check.inputs(repo)), "passed": True, "phits_version": "3.370", "date": "2026-12-27"}
    for record, stopped in ((good, False), ({**good, "passed": False}, True), ({**good, "inputs_sha256": "0"}, True)):
        (ev / "1.0.0.json").write_text(json.dumps(record))
        assert bool(check.check_inputs(repo, "v0.0.1", "1.0.0", ev)[0]) is stopped


def test_docstrings_and_comments_do_not_count():
    a = check.function_code('def f(x):\n    """Old."""\n    return x  # one\n')
    assert a == check.function_code('def f(x):\n    """New text."""\n    return x\n')
    assert a != check.function_code("def f(x):\n    return -x\n")


def test_real_run_record(tmp_path, monkeypatch):
    real = _load("real_phits")
    monkeypatch.setenv("PHITSPATH", str(ROOT / "tests" / "fake_phits"))
    monkeypatch.setattr(real.check, "EVIDENCE", tmp_path)
    monkeypatch.setattr(real.check, "inputs", lambda source: {"a.inp": "x"})
    assert real.main() == 1                                                   # the fake PHITS reports no normal end
    monkeypatch.setattr(real, "finished", lambda folder: ("3.370", []))
    assert real.main() == 0
    rec = json.loads(next(tmp_path.glob("*.json")).read_text())
    assert rec["passed"] and rec["inputs_sha256"] == check.digest({"a.inp": "x"}) and "kansai.phi_epi" in rec["values"]
    assert real.compare({"q": (1.5, .01)}, {"q": (1.0, .01)}) and not real.compare({"q": (1.02, .01)}, {"q": (1.0, .01)})


def test_release_waits_for_the_tests():
    text = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "build:\n    needs: test\n" in text and "python tools/check.py" in text
