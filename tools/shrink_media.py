"""Keep the repository small so ``pip install git+https://...`` stays fast.

``pip install git+https://github.com/rioAgustian/phitskit`` clones the whole working
tree of ``main`` (notebooks, docs images), not only ``src/``. This script shrinks the
heavy files in place and is safe to run again:

* PNG images under ``docs/images`` -> 256-colour palette PNG (visually the same for
  matplotlib figures, about 2.5x smaller);
* PNG outputs embedded in ``notebooks/*.ipynb`` -> the same palette PNG;
* Plotly JSON outputs in notebooks are removed (GitHub cannot render them anyway; run
  the notebook to see the interactive figure).

Run it before committing new figures or executed notebooks::

    python tools/shrink_media.py
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PLOTLY = "application/vnd.plotly.v1+json"
PLOTLY_NOTE = "Interactive Plotly figure: run the notebook to view it.\n"


def shrink_png(data: bytes) -> bytes:
    """Return a palette PNG of *data* if it is smaller, otherwise *data* unchanged."""
    im = Image.open(io.BytesIO(data))
    if im.mode == "P":  # already a palette image
        return data
    pal = im.convert("RGBA").quantize(
        256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE
    )
    out = io.BytesIO()
    pal.save(out, "PNG", optimize=True)
    new = out.getvalue()
    return new if len(new) < len(data) else data


def shrink_notebook(path: Path) -> tuple[int, int]:
    raw = path.read_text(encoding="utf-8")
    nb = json.loads(raw)
    for cell in nb.get("cells", []):
        for out in cell.get("outputs", []):
            data = out.get("data")
            if not data:
                continue
            if PLOTLY in data:
                del data[PLOTLY]
                data.pop("text/html", None)
                data["text/plain"] = PLOTLY_NOTE
            if "image/png" in data:
                png = data["image/png"]
                png = "".join(png) if isinstance(png, list) else png
                small = shrink_png(base64.b64decode(png))
                data["image/png"] = base64.b64encode(small).decode("ascii")
    new = json.dumps(nb, indent=1, ensure_ascii=False) + "\n"
    if new != raw:
        path.write_text(new, encoding="utf-8")
    return len(raw.encode()), len(new.encode())


def main() -> None:
    before = after = 0
    for png in sorted((ROOT / "docs" / "images").rglob("*.png")):
        data = png.read_bytes()
        small = shrink_png(data)
        if small is not data:
            png.write_bytes(small)
        before += len(data)
        after += len(small)
    for nb in sorted((ROOT / "notebooks").glob("*.ipynb")):
        b, a = shrink_notebook(nb)
        before += b
        after += a
    print(f"docs images + notebooks: {before / 1e6:.1f} MB -> {after / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
