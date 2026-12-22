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

:func:`read_tally` handles both and returns a :class:`tally_result`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from ._compat import renamed_kwargs

__all__ = ["tally_table", "tally_map", "tally_result", "read_tally", "read_depth_dose", "read_let_spectra",
           "dose_averaged_let"]

_NUM = r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eEdD][-+]?\d+|[-+]\d{3})?"
_NUM_RE = re.compile(_NUM)
_ROW = re.compile(r"^\s*" + _NUM)
_FORTRAN_EXP = re.compile(r"^([-+]?(?:\d+\.\d*|\.\d+|\d+))([-+]\d{3})$")


@dataclass
class tally_table:
    """A 1D result: ``columns`` (names), ``data`` (2D array), and the page header."""

    columns: list
    data: np.ndarray
    page: dict = field(default_factory=dict)
    xlabel: str = ""
    ylabel: str = ""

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

    def series(self):
        """Every data column with its error column: ``[(name, values, rel_err), ...]``.

        A table holds several curves when the tally has several ``part`` values, or when
        ``samepage`` puts other bins (for example the depth bins of a ``[T-LET]``) on one
        page; then the names are those bins (``"0.000E+00"``, ``"1.000E+00"``, ...).
        """
        out = []
        k = 2
        while k < len(self.columns):
            err = (self.data[:, k + 1] if k + 1 < len(self.columns)
                   and self.columns[k + 1].startswith("r.err") else np.full(len(self.data), np.nan))
            out.append((self.columns[k], self.data[:, k], err))
            k += 2 if not np.isnan(err).all() else 1
        return out

    def error(self, part="all"):
        """Relative errors that follow the ``part`` column."""
        i = self.columns.index(part) if part in self.columns else 2
        if i + 1 < len(self.columns) and self.columns[i + 1].startswith("r.err"):
            return self.data[:, i + 1]
        return np.full(len(self.data), np.nan)


@dataclass
class tally_map:
    """A 2D result: ``values[row, col]`` with row coordinates ``y`` and column coordinates ``x``
    (bin centers in the plot's own axes, as written in the ``hc:`` line).

    ``xlabel`` and ``ylabel`` are PHITS's axis titles (for example ``"z [cm]"`` and
    ``"x [cm]"`` for ``axis = xz``): they say which physical axis ``x`` and ``y`` are.
    ``error`` holds the relative errors from ``<file>_err.out`` when PHITS wrote one.
    """

    values: np.ndarray
    x: np.ndarray
    y: np.ndarray
    page: dict = field(default_factory=dict)
    xlabel: str = ""
    ylabel: str = ""
    error: np.ndarray | None = None

    def oriented(self, first: str, second: str):
        """``(values, a, b)`` with ``values[i, j]`` at ``a[i]`` (axis named ``first``) and
        ``b[j]`` (axis ``second``), whatever the plot orientation PHITS chose.

        >>> dose, r, z = m.oriented("r", "z")
        """
        xa = self.xlabel.strip().split(" ")[0].lower() if self.xlabel else ""
        ya = self.ylabel.strip().split(" ")[0].lower() if self.ylabel else ""
        if (ya, xa) == (first, second):
            return self.values, self.y, self.x
        if (xa, ya) == (first, second):
            return self.values.T, self.x, self.y
        raise ValueError(f"map axes are x: {self.xlabel!r}, y: {self.ylabel!r}; "
                         f"cannot orient as ({first}, {second})")


@dataclass
class tally_result:
    """A parsed PHITS tally output file."""

    header: dict
    tables: list
    maps: list
    path: Path | None = None

    @property
    def unit(self) -> str:
        return self.header.get("unit_text", "")


def _num(tok: str) -> float:
    """Float from a PHITS/Fortran number token (also ``1.2345-100`` and ``1.0D+00``)."""
    t = tok.replace("D", "E").replace("d", "E")
    if "E" not in t and "e" not in t:
        m = _FORTRAN_EXP.match(t)
        if m:
            t = m.group(1) + "E" + m.group(2)
    return float(t)


def _nums(line: str) -> list:
    return [_num(v) for v in _NUM_RE.findall(line)]


def _header(lines):
    hdr = {}
    for l in lines:
        if l.startswith("#newpage") or l.startswith("h:") or re.match(r"^h[a-z0-9]:", l):
            break
        m = re.match(r"^\s*([A-Za-z0-9\-\(\)]+)\s*=\s*([^#$]*?)\s*(?:[#$]\s*(.*))?$", l)
        if m:
            key, val, com = m.group(1).lower(), m.group(2).strip(), (m.group(3) or "").strip()
            hdr.setdefault(key, val)
            if key == "unit" and "unit is" in com:
                u = com.split("unit is", 1)[1].strip(" []")
                while u.endswith(")") and u.count(")") > u.count("("):   # PHITS writes "[MeV/source)]"
                    u = u[:-1]
                hdr["unit_text"] = u
    return hdr


_PAGE_NO = re.compile(r"^#\s+no\.\s*=\s*(\d+)(.*)$")
_PAGE_RANGE = re.compile(r"^#\s+([A-Za-z]+)\s*=\s*\(\s*(" + _NUM + r")\s+-\s+(" + _NUM + r")\s*\)")
_MAP_START = re.compile(r"^h[a-z0-9]:\s*y\s*=", re.I)   # hc:, h2:, hd: ... (2D map)
_LABEL = re.compile(r"^([xy]):\s*(.*?)\s*$")
_HC = re.compile(r"y\s*=\s*(" + _NUM + r")\s+to\s+(" + _NUM + r")\s+by\s+(" + _NUM + r")\s*;"
                 r"\s*x\s*=\s*(" + _NUM + r")\s+to\s+(" + _NUM + r")\s+by\s+(" + _NUM + ")")


def _parse_page_line(l, page):
    """Update ``page`` from a page-header comment line; return True if the line was one."""
    m = _PAGE_NO.match(l)
    if m:
        page.clear()
        page["no"] = int(m.group(1))
        rest = m.group(2)
        for k, v in re.findall(r"([A-Za-z][A-Za-z\-]*)\s*=\s*(" + _NUM + r")(?![\w.])", rest):
            x = _num(v)
            page[k.lower()] = int(x) if float(x).is_integer() else x
        pm = re.search(r"part\.?\s*=\s*(\S+)", rest)
        if pm:
            page["part"] = pm.group(1)
        return True
    m = _PAGE_RANGE.match(l)
    if m:
        k = m.group(1).lower()
        a, b = _num(m.group(2)), _num(m.group(3))
        page[k + "_range"] = (a, b)
        page[k] = 0.5 * (a + b)
        return True
    return False


def read_tally(path, errors: bool = True) -> tally_result:
    """Read any PHITS tally output (1D tables and/or 2D ``hc:`` maps, all pages).

    Parameters
    ----------
    path : str or Path
        The tally file written by PHITS (the ``file =`` of the tally).
    errors : bool
        For 2D results, also read the relative errors from ``<file>_err.<ext>`` when it
        exists (``tally_map.error``).

    Notes
    -----
    Each page's header comments are parsed into ``tally_table.page`` / ``tally_map.page``:
    ``#   no. = 3   iz = 3   part. = all`` gives ``{"no": 3, "iz": 3, "part": "all"}`` and
    ``#   z = ( 2.0E-01 - 3.0E-01 )`` adds ``"z_range": (0.2, 0.3)`` and ``"z": 0.25``.
    The axis titles (``x: z [cm]``, ``y: x [cm]``) are kept as ``xlabel`` / ``ylabel``, so
    the orientation of a 2D map is known. Fortran numbers without ``E``
    (``1.2345-100``) are read correctly.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path}: tally file not found (did PHITS run and finish?)")
    lines = path.read_text(errors="replace").splitlines()
    tally = tally_result(_header(lines), [], [], path)
    page: dict = {}
    labels = {"x": "", "y": ""}
    i, n = 0, len(lines)
    while i < n:
        l = lines[i]
        if l.startswith("#newpage"):
            page = {}
            labels = {"x": "", "y": ""}
            i += 1
            continue
        if l.startswith("#") and _parse_page_line(l, page):
            i += 1
            continue
        lm = _LABEL.match(l)
        if lm:
            labels[lm.group(1)] = lm.group(2)
            i += 1
            continue
        if l.startswith("h:") and i + 1 < n and lines[i + 1].startswith("#"):
            cols = lines[i + 1].lstrip("#").split()
            rows = []
            j = i + 2
            while j < n and _ROW.match(lines[j]):
                vals = _nums(lines[j])
                rows.append(vals[:len(cols)])
                j += 1
            if rows:
                w = min(len(r) for r in rows)
                tally.tables.append(tally_table(cols[:w], np.array([r[:w] for r in rows], float),
                                          dict(page), labels["x"], labels["y"]))
            i = j
            continue
        if _MAP_START.match(l):
            m = _HC.search(l)
            if m:
                y0, y1, dy, x0, x1, dx = (_num(v) for v in m.groups())
                ny = int(round(abs(y1 - y0) / abs(dy))) + 1 if dy else 1
                nx = int(round(abs(x1 - x0) / abs(dx))) + 1 if dx else 1
                need = nx * ny
                vals = []
                j = i + 1
                while j < n and len(vals) < need and _ROW.match(lines[j]):
                    vals += _nums(lines[j])
                    j += 1
                if len(vals) == need and not (nx == 1 and dx == 1):   # skip color-legend blocks
                    tally.maps.append(tally_map(np.array(vals, float).reshape(ny, nx),
                                          np.linspace(x0, x1, nx), np.linspace(y0, y1, ny),
                                          dict(page), labels["x"], labels["y"]))
                i = j
                continue
        i += 1
    if errors and tally.maps:
        err_path = path.with_name(path.stem + "_err" + path.suffix)
        if err_path.exists():
            et = read_tally(err_path, errors=False)
            for mp, em in zip(tally.maps, et.maps):
                if em.values.shape == mp.values.shape:
                    mp.error = em.values
    return tally


def read_depth_dose(path, part="all"):
    """Depth-dose curve from a ``[T-Deposit]`` with ``axis = z``.

    Returns ``(z_center_cm, value, relative_error)``. Use ``mesh = r-z`` with one radial bin
    (a large ``rmax`` gives the integral depth dose, a small one the central-axis dose).
    """
    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no 1D table found. The file is empty or incomplete (PHITS "
                         "stopped early?), or it is not an axis = z tally.")
    tab = t.tables[0]
    return tab.center, tab.value(part), tab.error(part)


def read_let_spectra(path, part="all"):
    """LET spectra from a ``[T-LET]`` with ``axis = let`` and a z mesh.

    Returns ``(z_lower, z_upper, let_center, spectra)``; ``spectra[k]`` is the dose per
    unit LET in depth bin ``k`` (``unit = 2``: MeV/(keV/um)/source).

    Both PHITS layouts are read:

    * the default (``samepage = part``): one page per depth bin, its depth given by the
      ``#   z = ( a - b )`` line;
    * ``samepage = z`` (as in PHITS's ``recommendation/ParticleTherapy``): one table whose
      columns are the depth bins, named by their lower edge.
    """
    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no LET tables found (empty or incomplete file?)")
    hdr = t.header
    try:
        zmin, zmax, nz = float(hdr["zmin"]), float(hdr["zmax"]), int(float(hdr["nz"]))
        edges = np.linspace(zmin, zmax, nz + 1)
    except (KeyError, ValueError):
        edges = None
    let = t.tables[0].center
    zl, zu, spec = [], [], []
    numeric_cols = all(_NUM_RE.fullmatch(name) for name, _, _ in t.tables[0].series())
    if numeric_cols and len(t.tables[0].series()) > 1:          # samepage = z
        for tab in t.tables:
            for name, v, _ in tab.series():
                lo = _num(name)
                zl.append(lo)
                spec.append(v)
        zl = np.array(zl)
        if edges is not None and len(zl) == nz:
            zu = edges[1:]
        else:
            step = np.diff(np.unique(zl)).min() if len(np.unique(zl)) > 1 else np.nan
            zu = zl + step
        return zl, np.asarray(zu, float), let, np.array(spec)
    for tab in t.tables:                                         # one page per depth bin
        rng = tab.page.get("z_range")
        zl.append(rng[0] if rng else np.nan)
        zu.append(rng[1] if rng else np.nan)
        spec.append(tab.value(part))
    if np.isnan(zl).any() and edges is not None and len(spec) == nz:
        zl, zu = list(edges[:-1]), list(edges[1:])
    return np.array(zl, float), np.array(zu, float), let, np.array(spec)


@renamed_kwargs(let_centre="let_center")
def dose_averaged_let(let_center, spectra, let_width=None):
    """Dose-averaged LET, ``LET_d = ∫ L d(L) dL / ∫ d(L) dL``, for each spectrum."""
    L = np.asarray(let_center, float)
    w = np.gradient(L) if let_width is None else np.asarray(let_width, float)
    S = np.atleast_2d(spectra)
    num = (S * L * w).sum(1)
    den = (S * w).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)


# CamelCase names of phitskit < 0.16, kept as aliases
Table = tally_table
Map = tally_map
Tally = tally_result
