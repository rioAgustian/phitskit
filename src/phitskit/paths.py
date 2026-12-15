"""Locate a PHITS installation and the ICRP MRCP phantom files shipped with it."""
from __future__ import annotations

import os
from pathlib import Path

__all__ = ["find_phits_path", "mrcp_dir", "mrcp_files", "cache_dir"]

_DEFAULT_ROOTS = ("C:/phits", "D:/phits", "~/phits", "/opt/phits", "/usr/local/phits")


def find_phits_path(phits_path: str | os.PathLike | None = None) -> Path:
    """Return the PHITS root folder.

    Order of precedence: the explicit argument, the ``PHITSPATH`` environment
    variable, then a few common install locations.
    """
    candidates = []
    if phits_path:
        candidates.append(phits_path)
    if os.environ.get("PHITSPATH"):
        candidates.append(os.environ["PHITSPATH"])
    candidates.extend(_DEFAULT_ROOTS)
    for c in candidates:
        p = Path(c).expanduser()
        if (p / "sample").is_dir() or (p / "bin").is_dir():
            return p.resolve()
    raise FileNotFoundError(
        "PHITS root folder not found. Pass phits_path=... or set the PHITSPATH "
        "environment variable (e.g. C:/phits)."
    )


def mrcp_dir(phits_path: str | os.PathLike | None = None) -> Path:
    """Folder that holds ``MRCP-AM.*`` / ``MRCP-AF.*`` (``<PHITS>/sample/icrp/mrcp/phantoms``)."""
    d = find_phits_path(phits_path) / "sample" / "icrp" / "mrcp" / "phantoms"
    if not d.is_dir():
        raise FileNotFoundError(f"MRCP phantom folder not found: {d}")
    return d


def mrcp_files(sex: str = "AM", phantom_dir: str | os.PathLike | None = None,
               phits_path: str | os.PathLike | None = None) -> dict[str, Path]:
    """Paths of the four MRCP files for ``sex`` = ``"AM"`` (male) or ``"AF"`` (female)."""
    sex = sex.upper()
    if sex not in ("AM", "AF"):
        raise ValueError("sex must be 'AM' or 'AF'")
    d = Path(phantom_dir).expanduser() if phantom_dir else mrcp_dir(phits_path)
    files = {ext: d / f"MRCP-{sex}.{ext}" for ext in ("node", "ele", "cell", "material")}
    missing = [str(p) for p in files.values() if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing MRCP files:\n  " + "\n  ".join(missing))
    return files


def cache_dir() -> Path:
    """Per-user cache folder for the binary (.npz) copy of the phantom mesh."""
    base = os.environ.get("PHITSKIT_CACHE") or (
        os.environ.get("LOCALAPPDATA") if os.name == "nt" else None
    ) or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    d = Path(base) / "phitskit"
    d.mkdir(parents=True, exist_ok=True)
    return d
