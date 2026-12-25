"""Guards against prompt injection and workflow tampering (see AGENTS.md)."""
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))
# Triggers that run with write access or secrets on text or code from outsiders.
UNSAFE_TRIGGERS = ("pull_request_target", "issue_comment", "issues", "workflow_run",
                   "pull_request_review", "pull_request_review_comment",
                   "discussion", "discussion_comment")


def _code(path):
    """The workflow without its comment lines."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return "\n".join(line for line in lines if not line.lstrip().startswith("#"))


def test_workflows_have_no_outsider_triggers():
    for wf in WORKFLOWS:
        found = [t for t in UNSAFE_TRIGGERS if re.search(rf"(?<![\w-]){t}(?![\w-])", _code(wf))]
        assert not found, f"{wf.name} runs on text or code from outsiders: {found}"


def test_workflow_actions_are_pinned_to_a_commit():
    for wf in WORKFLOWS:
        for action in re.findall(r"uses:\s*(\S+)", _code(wf)):
            assert re.search(r"@[0-9a-f]{40}$", action), (
                f"{wf.name}: pin {action} to a full commit hash")


def test_workflows_are_read_only_by_default():
    for wf in WORKFLOWS:
        assert re.search(r"^permissions:\n  contents: read$", _code(wf), re.M), (
            f"{wf.name}: set top-level `permissions: contents: read`")


def test_release_build_tools_are_locked():
    text = (ROOT / ".github" / "release-requirements.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line and not line.startswith("#"):
            assert re.fullmatch(r"[\w-]+==[\w.]+ --hash=sha256:[0-9a-f]{64}", line), line
    release = _code(ROOT / ".github" / "workflows" / "release.yml")
    assert "--require-hashes" in release and "--no-isolation" in release


def test_no_hidden_characters():
    """Invisible characters can hide instructions from a human reviewer."""
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True)
    bad = []
    for name in out.stdout.decode("utf-8").split("\0"):
        path = ROOT / name
        if not name or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # binary file
        bad += [f"{name}: U+{ord(c):04X}" for c in sorted(set(text))
                if unicodedata.category(c) == "Cf"]
    assert not bad, f"hidden characters: {bad}"
