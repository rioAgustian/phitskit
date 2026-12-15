"""Readers for PHITS mesh-tally outputs (ANGEL format).

PHITS writes every tally as an ANGEL file: header lines ``key = value``, then one or more
pages separated by ``#newpage:``. On each page, a 1D result is a table::

    h: n            x            y1(all     ),hh0l   ...
    #  z-lower      z-upper      all          r.err
       0.0000E+00   1.0000E-01   1.2345E-03   0.0123

and a 2D result is an ``hc:`` block giving the two axes, followed by the values row by
row (relative errors are then written to ``<file>_err.out``)::

    hc:  y =  37.25 to -37.25 by 1.26 ; x = -97.46 to 97.46 by 1.09 ;
     0.000E+00  0.000E+00 ...

:func:`read_tally` handles both and returns a :class:`Tally`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

__all__ = ["Table", "Map", "Tally", "read_tally", "read_depth_dose", "read_let_spectra",
           "dose_averaged_let"]

_NUM = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


@dataclass
class Table:
    """A 1D result: ``columns`` (names), ``data`` (2D array), and the page header."""

    columns: list
    data: np.ndarray
    page: dict = field(default_factory=dict)

    def __getitem__(self, name):
        return self.data[:, self.columns.index(name)]

    @property
    def lower(self):
        return self.data[:, 0]

    @property
    def upper(self):
        return self.data[:, 1]

    @property
    def center(self):
        return 0.5 * (self.data[:, 0] + self.data[:, 1])

    def value(self, part="all"):
        """Values of one particle column (``"all"`` by default, else the first data column)."""
        if part in self.columns:
            return self[part]
        return self.data[:, 2]

    def error(self, part="all"):
        """Relative errors that follow the ``part`` column."""
        i = self.columns.index(part) if part in self.columns else 2
        if i + 1 < len(self.columns) and self.columns[i + 1].startswith("r.err"):
            return self.data[:, i + 1]
        return np.full(len(self.data), np.nan)


@dataclass
class Map:
    """A 2D result: ``values[row, col]`` with row coordinates ``y`` and column coordinates ``x``
    (bin centres in the plot's own axes, as written in the ``hc:`` line)."""

    values: np.ndarray
    x: np.ndarray
    y: np.ndarray
    page: dict = field(default_factory=dict)


@dataclass
class Tally:
    """A parsed PHITS tally output file."""

    header: dict
    tables: list
    maps: list
    path: Path | None = None

    @property
    def unit(self) -> str:
        return self.header.get("unit_text", "")


def _header(lines):
    hdr = {}
    for l in lines:
        if l.startswith("#newpage") or l.startswith("h:") or l.startswith("hc:"):
            break
        m = re.match(r"^\s*([A-Za-z0-9\-\(\)]+)\s*=\s*([^#$]*?)\s*(?:[#$]\s*(.*))?$", l)
        if m:
            key, val, com = m.group(1).lower(), m.group(2).strip(), (m.group(3) or "").strip()
            hdr.setdefault(key, val)
            if key == "unit" and "unit is" in com:
                hdr["unit_text"] = com.split("unit is", 1)[1].strip(" []")
    return hdr


def read_tally(path) -> Tally:
    """Read any PHITS tally output (1D tables and/or 2D ``hc:`` maps, all pages).

    Each page's ``#   no. = k   <axis> = value`` comment line is parsed into
    ``Table.page`` / ``Map.page`` so that pages (e.g. one per depth bin) can be identified.
    """
    path = Path(path)
    lines = path.read_text(errors="replace").splitlines()
    tally = Tally(_header(lines), [], [], path)
    page = {}
    i = 0
    n = len(lines)
    while i < n:
        l = lines[i]
        if l.startswith("#newpage"):
            page = {}
        m = re.match(r"^#\s+no\.\s*=\s*(\d+)(.*)$", l)
        if m:
            page = {"no": int(m.group(1))}
            for k, v in re.findall(r"([A-Za-z\-]+)\s*=\s*(" + _NUM + ")", m.group(2)):
                page[k.lower()] = float(v)
        if l.startswith("h:") and i + 1 < n and lines[i + 1].startswith("#"):
            cols = lines[i + 1].lstrip("#").split()
            rows = []
            j = i + 2
            while j < n and re.match(r"^\s*" + _NUM, lines[j]):
                vals = re.findall(_NUM, lines[j])
                rows.append([float(v) for v in vals[:len(cols)]])
                j += 1
            if rows:
                w = min(len(r) for r in rows)
                tally.tables.append(Table(cols[:w], np.array([r[:w] for r in rows]), dict(page)))
            i = j
            continue
        if l.startswith("hc:"):
            m = re.search(r"y\s*=\s*(" + _NUM + r")\s+to\s+(" + _NUM + r")\s+by\s+(" + _NUM + r")\s*;"
                          r"\s*x\s*=\s*(" + _NUM + r")\s+to\s+(" + _NUM + r")\s+by\s+(" + _NUM + ")", l)
            if m:
                y0, y1, dy, x0, x1, dx = (float(v) for v in m.groups())
                ny = int(round(abs(y1 - y0) / abs(dy))) + 1 if dy else 1
                nx = int(round(abs(x1 - x0) / abs(dx))) + 1 if dx else 1
                need = nx * ny
                vals = []
                j = i + 1
                while j < n and len(vals) < need and re.match(r"^\s*" + _NUM, lines[j]):
                    vals += [float(v) for v in re.findall(_NUM, lines[j])]
                    j += 1
                if len(vals) == need and not (nx == 1 and dx == 1):   # skip colour legend blocks
                    y = np.linspace(y0, y1, ny)
                    x = np.linspace(x0, x1, nx)
                    tally.maps.append(Map(np.array(vals).reshape(ny, nx), x, y, dict(page)))
                i = j
                continue
        i += 1
    return tally


def read_depth_dose(path, part="all"):
    """Depth-dose curve from a ``[T-Deposit]`` with ``axis = z``.

    Returns ``(z_centre_cm, value, relative_error)``. Use ``mesh = r-z`` with one radial bin
    (a large ``rmax`` gives the integral depth dose, a small one the central-axis dose).
    """
    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no 1D table found (is axis = z?)")
    tab = t.tables[0]
    return tab.center, tab.value(part), tab.error(part)


def read_let_spectra(path):
    """LET spectra from a ``[T-LET]`` with ``axis = let`` (one page per depth bin).

    Returns ``(z_lower, z_upper, let_centre, spectra)``; ``spectra[k]`` is the dose per
    unit LET in depth bin ``k`` (``unit = 2``: MeV/(keV/um)/source).
    """
    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no LET tables found")
    zl, zu, spec = [], [], []
    for tab in t.tables:
        zl.append(tab.page.get("z", np.nan))
        zu.append(np.nan)
        spec.append(tab.value())
    hdr = t.header
    try:
        zmin, zmax, nz = float(hdr["zmin"]), float(hdr["zmax"]), int(float(hdr["nz"]))
        edges = np.linspace(zmin, zmax, nz + 1)
        if len(spec) == nz:
            zl, zu = list(edges[:-1]), list(edges[1:])
    except (KeyError, ValueError):
        pass
    let = t.tables[0].center
    return np.array(zl), np.array(zu), let, np.array(spec)


def dose_averaged_let(let_centre, spectra, let_width=None):
    """Dose-averaged LET, ``LET_d = ∫ L d(L) dL / ∫ d(L) dL``, for each spectrum."""
    L = np.asarray(let_centre, float)
    w = np.gradient(L) if let_width is None else np.asarray(let_width, float)
    S = np.atleast_2d(spectra)
    num = (S * L * w).sum(1)
    den = (S * w).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)
