"""Guard the size of the working tree: ``pip install git+https://...`` clones all of it."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLOTLY = "application/vnd.plotly.v1+json"


def _size(paths):
    return sum(p.stat().st_size for p in paths if p.is_file())


def test_notebooks_and_docs_images_stay_small():
    nbs = list((ROOT / "notebooks").glob("*.ipynb"))
    imgs = list((ROOT / "docs" / "images").rglob("*.png"))
    if not nbs and not imgs:  # running from an sdist without these folders
        return
    total = _size(nbs) + _size(imgs)
    assert total < 8e6, (
        f"notebooks + docs/images = {total / 1e6:.1f} MB; run `python tools/shrink_media.py`"
    )


def test_notebooks_have_no_plotly_json_outputs():
    for nb in (ROOT / "notebooks").glob("*.ipynb"):
        cells = json.loads(nb.read_text(encoding="utf-8")).get("cells", [])
        for cell in cells:
            for out in cell.get("outputs", []):
                assert PLOTLY not in out.get("data", {}), (
                    f"{nb.name} keeps a Plotly output; run `python tools/shrink_media.py`"
                )
