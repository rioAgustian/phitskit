"""Images, interactive pages and executed notebooks live on the ``media`` branch.

``pip install git+https://github.com/rioAgustian/phitskit`` downloads the whole tree of
``main``. The library needs none of the figures, so ``main`` keeps only code and text:

* ``docs/images/`` and ``docs/assets/interactive/`` are on the ``media`` branch only
  (ignored on ``main``);
* ``notebooks/*.ipynb`` on ``main`` have their outputs cleared; the executed copies, with
  figures, are on ``media`` (the README and docs link to those).

Commands (run from the repository root)::

    python tools/media.py fetch     # put the media into docs/ (the docs build does this itself)
    python tools/media.py publish   # push local docs media + executed notebooks to `media`,
                                    # then clear the notebook outputs on main
    python tools/media.py strip     # only clear the notebook outputs

The module is also a MkDocs hook (``hooks:`` in mkdocs.yml): ``mkdocs build``/``serve``/
``gh-deploy`` fetch the media first when ``docs/images`` is missing.
"""
from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRANCH = "media"
REMOTE = "origin"
ZIP_URL = f"https://github.com/rioAgustian/phitskit/archive/refs/heads/{BRANCH}.zip"
MEDIA_DIRS = ("docs/images", "docs/assets/interactive")


def _git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


def _extract(zf: zipfile.ZipFile, strip_prefix: str = "") -> int:
    """Extract docs media from *zf* into ROOT; return the number of files written."""
    n = 0
    for info in zf.infolist():
        name = info.filename[len(strip_prefix):] if strip_prefix else info.filename
        if info.is_dir() or not name.startswith(MEDIA_DIRS):
            continue
        dest = ROOT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(zf.read(info))
        n += 1
    return n


def fetch(quiet: bool = False) -> None:
    """Copy docs/images and docs/assets/interactive from the ``media`` branch."""
    try:
        _git("fetch", "--quiet", REMOTE, BRANCH)
        data = subprocess.run(
            ["git", "archive", "--format=zip", "FETCH_HEAD", *MEDIA_DIRS],
            cwd=ROOT, check=True, capture_output=True,
        ).stdout
        n = _extract(zipfile.ZipFile(io.BytesIO(data)))
    except (OSError, subprocess.CalledProcessError):  # no git or no remote: download
        with urllib.request.urlopen(ZIP_URL) as r:
            zf = zipfile.ZipFile(io.BytesIO(r.read()))
        prefix = zf.namelist()[0].split("/")[0] + "/"
        n = _extract(zf, prefix)
    if not quiet:
        print(f"fetched {n} media files from the '{BRANCH}' branch")


def strip_notebook(path: Path) -> bool:
    """Clear outputs and execution counts; return True if the file changed."""
    raw = path.read_text(encoding="utf-8")
    nb = json.loads(raw)
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    new = json.dumps(nb, indent=1, ensure_ascii=False) + "\n"
    if new != raw:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def _notebooks() -> list[Path]:
    """The notebooks of the tree, with the older ones in ``notebooks/archive/``."""
    folder = ROOT / "notebooks"
    return sorted([*folder.glob("*.ipynb"), *folder.glob("archive/*.ipynb")])


def strip() -> None:
    for nb in _notebooks():
        if strip_notebook(nb):
            print(f"cleared outputs: {nb.relative_to(ROOT)}")


def publish() -> None:
    """Commit local docs media and executed notebooks to ``media`` and push it."""
    _git("fetch", "--quiet", REMOTE, BRANCH)
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "media"
        _git("worktree", "add", "--quiet", "-B", BRANCH, str(wt), "FETCH_HEAD")
        try:
            for d in MEDIA_DIRS:
                if (ROOT / d).is_dir():
                    shutil.copytree(ROOT / d, wt / d, dirs_exist_ok=True)
            for nb in _notebooks():
                cells = json.loads(nb.read_text(encoding="utf-8")).get("cells", [])
                if any(c.get("outputs") for c in cells):  # only executed copies
                    dest = wt / nb.relative_to(ROOT)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(nb, dest)
            _git("add", "-A", cwd=wt)
            if _git("status", "--porcelain", cwd=wt).strip():
                _git("commit", "--quiet", "-m", "Update media", cwd=wt)
                _git("push", "--quiet", REMOTE, f"{BRANCH}:{BRANCH}", cwd=wt)
                print(f"pushed media to '{BRANCH}'")
            else:
                print("media branch already up to date")
        finally:
            _git("worktree", "remove", "--force", str(wt))
    strip()


# --- MkDocs hook -------------------------------------------------------------------
def on_pre_build(config, **kwargs):  # noqa: ARG001
    if not any((ROOT / "docs" / "images").glob("*.png")):
        fetch()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    commands = {"fetch": fetch, "publish": publish, "strip": strip}
    if cmd not in commands:
        sys.exit(__doc__)
    commands[cmd]()
