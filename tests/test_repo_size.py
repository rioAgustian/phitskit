"""`pip install git+https://...` downloads the whole tree of main: keep figures off it.

Images, interactive pages and executed notebooks belong on the `media` branch
(see tools/media.py).
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _tracked():
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True)
    return [ROOT / p for p in out.stdout.split("\0") if p]


def test_no_media_tracked_on_main():
    heavy = [
        p.relative_to(ROOT).as_posix()
        for p in _tracked()
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".html"}
        and p.stat().st_size > 50_000
    ]
    assert not heavy, f"move these to the media branch (python tools/media.py publish): {heavy}"


def test_tracked_tree_is_small():
    total = sum(p.stat().st_size for p in _tracked() if p.is_file())
    assert total < 3e6, f"tracked files total {total / 1e6:.1f} MB; keep figures on `media`"


def test_notebooks_have_no_outputs():
    folder = ROOT / "notebooks"
    for nb in [*folder.glob("*.ipynb"), *folder.glob("archive/*.ipynb")]:
        for cell in json.loads(nb.read_text(encoding="utf-8")).get("cells", []):
            assert not cell.get("outputs"), (
                f"{nb.name} has outputs; run `python tools/media.py publish` (or `strip`)"
            )
