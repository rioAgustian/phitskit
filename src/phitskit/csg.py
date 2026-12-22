"""Evaluate PHITS/MCNP combinatorial (CSG) geometry in numpy.

Supports the surface cards used by stylized phantoms (``p px py pz s so sx sy sz sq gq
cx cy cz c/x c/y c/z kx ky kz tx ty tz``), ``[Transform]`` cards (``TRn``, *M* = 1 or -1),
and cell expressions with intersection (blank), union (``:``), parentheses and
complements (``#n``, ``#(...)``).

A surface function ``f(x, y, z)`` is negative on the surface's negative side, so the cell
token ``-n`` selects ``f_n < 0`` and ``n`` selects ``f_n > 0``.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np

__all__ = ["csg_surface", "csg_cell", "csg_model", "parse_csg_input", "phits_sections"]


# --------------------------------------------------------------------------- reading
def phits_sections(lines):
    """``{section_name_lower: (header_index, end_index_exclusive)}`` (0-based) of a PHITS input."""
    heads = [(i, re.match(r"^\s*\[\s*([^\]]+?)\s*\]", l).group(1).lower())
             for i, l in enumerate(lines) if re.match(r"^\s*\[\s*[^\]]+\]", l)]
    out = {}
    for k, (i, name) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out


def _strip(line):
    """Split a PHITS line into (body, comment) at the first ``$``."""
    i = line.find("$")
    return (line, "") if i < 0 else (line[:i], line[i + 1:].strip())


def _cards(lines, first_token=r"^\S"):
    """Join continuation lines (indented lines) into cards -> list of (text, comment, line_no)."""
    out = []
    for no, raw in lines:
        body, cm = _strip(raw)
        if not body.strip() and not cm:
            continue
        if re.match(r"^\s*c(\s|$)", body, re.I) and not out:
            continue
        if re.match(first_token, body) and body.strip():
            out.append([body.strip(), cm, no])
        elif out and body.strip():
            out[-1][0] += " " + body.strip()
            if cm and not out[-1][1]:
                out[-1][1] = cm
        elif out and cm and not out[-1][1]:
            out[-1][1] = cm
    return [tuple(c) for c in out]


# --------------------------------------------------------------------------- surfaces
@dataclass
class csg_surface:
    """One surface card: ``number [tr] type params``."""

    number: int
    kind: str
    params: list
    tr: int | None = None
    comment: str = ""

    def __call__(self, x, y, z):
        """Surface function value at points (arrays, cm); < 0 on the negative side."""
        k, p = self.kind, self.params
        if k == "p":
            if len(p) == 4:
                a, b, c, d = p
            elif len(p) == 9:   # plane through three points
                P = np.array(p, float).reshape(3, 3)
                n = np.cross(P[1] - P[0], P[2] - P[0])
                d = n @ P[0]
                # MCNP: the origin is on the negative side (if not on the plane)
                if d < 0:
                    n, d = -n, -d
                a, b, c = n
            else:
                raise ValueError(f"surface {self.number}: p needs 4 or 9 numbers")
            return a * x + b * y + c * z - d
        if k in ("px", "py", "pz"):
            return {"px": x, "py": y, "pz": z}[k] - p[0]
        if k == "so":
            return x * x + y * y + z * z - p[0] ** 2
        if k == "s":
            return (x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2 - p[3] ** 2
        if k in ("sx", "sy", "sz"):
            u = {"sx": x, "sy": y, "sz": z}[k]
            v = {"sx": y * y + z * z, "sy": x * x + z * z, "sz": x * x + y * y}[k]
            return (u - p[0]) ** 2 + v - p[1] ** 2
        if k == "cx":
            return y * y + z * z - p[0] ** 2
        if k == "cy":
            return x * x + z * z - p[0] ** 2
        if k == "cz":
            return x * x + y * y - p[0] ** 2
        if k == "c/x":
            return (y - p[0]) ** 2 + (z - p[1]) ** 2 - p[2] ** 2
        if k == "c/y":
            return (x - p[0]) ** 2 + (z - p[1]) ** 2 - p[2] ** 2
        if k == "c/z":
            return (x - p[0]) ** 2 + (y - p[1]) ** 2 - p[2] ** 2
        if k in ("kx", "ky", "kz"):
            u0, t2 = p[0], p[1]
            sheet = p[2] if len(p) > 2 else 0
            a, b, u = {"kx": (y, z, x), "ky": (x, z, y), "kz": (x, y, z)}[k]
            f = a * a + b * b - t2 * (u - u0) ** 2
            if sheet:  # one sheet only: points on the other side are 'outside' (positive)
                f = np.where(np.sign(u - u0) == np.sign(sheet), f, np.abs(f) + 1e-12)
            return f
        if k == "sq":
            A, B, C, D, E, F, G, x0, y0, z0 = p
            dx, dy, dz = x - x0, y - y0, z - z0
            return A * dx * dx + B * dy * dy + C * dz * dz + 2 * (D * dx + E * dy + F * dz) + G
        if k == "gq":
            A, B, C, D, E, F, G, H, J, K = p
            return (A * x * x + B * y * y + C * z * z + D * x * y + E * y * z + F * z * x
                    + G * x + H * y + J * z + K)
        if k in ("tx", "ty", "tz"):
            x0, y0, z0, A, B, C = p
            dx, dy, dz = x - x0, y - y0, z - z0
            axial, r2 = {"tx": (dx, dy * dy + dz * dz), "ty": (dy, dx * dx + dz * dz),
                         "tz": (dz, dx * dx + dy * dy)}[k]
            return axial ** 2 / B ** 2 + (np.sqrt(r2) - A) ** 2 / C ** 2 - 1.0
        raise NotImplementedError(f"surface type '{k}' (surface {self.number})")


@dataclass
class csg_cell:
    """One cell card."""

    number: int
    material: int
    density: float | None
    expr: str
    comment: str = ""
    params: dict = field(default_factory=dict)
    line: int = 0


# --------------------------------------------------------------------------- expressions
_TOK = re.compile(r"\(|\)|:|#|[+-]?\d+")


def _parse_expr(text):
    toks = _TOK.findall(text.replace("\n", " "))
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def union():
        nonlocal pos
        node = inter()
        items = [node]
        while peek() == ":":
            pos += 1
            items.append(inter())
        return items[0] if len(items) == 1 else ("or", items)

    def inter():
        items = []
        while peek() not in (None, ":", ")"):
            items.append(factor())
        if not items:
            raise ValueError(f"empty term in '{text}'")
        return items[0] if len(items) == 1 else ("and", items)

    def factor():
        nonlocal pos
        t = peek()
        if t == "#":
            pos += 1
            if peek() == "(":
                pos += 1
                node = union()
                pos += 1  # ')'
                return ("not", node)
            n = int(toks[pos])
            pos += 1
            return ("cellnot", n)
        if t == "(":
            pos += 1
            node = union()
            if peek() != ")":
                raise ValueError(f"unbalanced parentheses in '{text}'")
            pos += 1
            return node
        pos += 1
        return ("surf", int(t))

    tree = union()
    if pos != len(toks):
        raise ValueError(f"could not parse cell expression '{text}'")
    return tree


def _surfaces_in(tree, out=None):
    out = set() if out is None else out
    op = tree[0]
    if op == "surf":
        out.add(abs(tree[1]))
    elif op in ("and", "or"):
        for t in tree[1]:
            _surfaces_in(t, out)
    elif op == "not":
        _surfaces_in(tree[1], out)
    return out


# --------------------------------------------------------------------------- model
class csg_model:
    """Surfaces + transforms + cells of a PHITS input, evaluable on point arrays."""

    def __init__(self, surfaces, transforms, cells):
        self.surfaces: dict[int, csg_surface] = surfaces
        self.transforms: dict[int, tuple] = transforms
        self.cells: dict[int, csg_cell] = cells
        self._trees = {n: _parse_expr(c.expr) for n, c in cells.items()}

    def surface_value(self, n, x, y, z):
        s = self.surfaces[n]
        if s.tr is not None:
            o, R, m = self.transforms[s.tr]
            if m == 1:      # O is the auxiliary origin in main coordinates
                d = np.stack([x - o[0], y - o[1], z - o[2]], -1)
                q = d @ R.T
            else:           # O is the main origin in auxiliary coordinates
                q = np.stack([x, y, z], -1) @ R.T + o
            return s(q[..., 0], q[..., 1], q[..., 2])
        return s(x, y, z)

    def evaluate(self, x, y, z, cells=None):
        """Boolean membership ``{cell: mask}`` for the requested cells at points x, y, z."""
        cache_s, cache_c = {}, {}

        def sense(n):
            if n not in cache_s:
                cache_s[n] = self.surface_value(n, x, y, z) < 0
            return cache_s[n]

        def ev(node):
            op = node[0]
            if op == "surf":
                s = sense(abs(node[1]))
                return s if node[1] < 0 else ~s
            if op == "and":
                r = ev(node[1][0]).copy()
                for t in node[1][1:]:
                    r &= ev(t)
                return r
            if op == "or":
                r = ev(node[1][0]).copy()
                for t in node[1][1:]:
                    r |= ev(t)
                return r
            if op == "not":
                return ~ev(node[1])
            if op == "cellnot":
                return ~cell(node[1])
            raise ValueError(op)

        def cell(n):
            if n not in cache_c:
                cache_c[n] = ev(self._trees[n])
            return cache_c[n]

        return {n: cell(n) for n in (cells if cells is not None else self.cells)}


def parse_csg_input(path) -> dict:
    """Parse the geometry of a PHITS input built from surfaces and cells.

    Returns ``{"model": csg_model, "materials": {mat: comment}, "volumes": {cell: cm3},
    "sections": {...}, "lines": [...], "title": str}``.
    """
    lines = open(path, encoding="latin-1").read().replace("\r", "").split("\n")
    sec = phits_sections(lines)
    num = lambda name: [(i + 1, lines[i]) for i in range(sec[name][0] + 1, sec[name][1])]

    transforms = {}
    if "transform" in sec:
        for txt, cm, no in _cards(num("transform"), first_token=r"^\s*\*?tr\d"):
            t = txt.split()
            m = re.match(r"^\*?tr(\d+)$", t[0], re.I)
            if not m:
                continue
            v = [float(a) for a in t[1:]]
            o = np.array(v[0:3])
            B = np.array(v[3:12]).reshape(3, 3) if len(v) >= 12 else np.eye(3)
            M = int(v[12]) if len(v) >= 13 else 1
            transforms[int(m.group(1))] = (o, B, M)

    surfaces = {}
    for txt, cm, no in _cards(num("surface"), first_token=r"^\s{0,4}\d"):
        t = txt.split()
        n = int(t[0].lstrip("*+"))
        tr = None
        if re.fullmatch(r"-?\d+", t[1]):
            tr = int(t[1])
            t = [t[0]] + t[2:]
        surfaces[n] = csg_surface(n, t[1].lower(), [float(a) for a in t[2:]], tr, cm)

    cells = {}
    for txt, cm, no in _cards(num("cell"), first_token=r"^\s{0,4}\d"):
        body = txt
        params = {}
        for m in re.finditer(r"\b([a-z:]+)\s*=\s*(\S+)", body, re.I):
            params[m.group(1).lower()] = m.group(2)
        body = re.split(r"\b[a-z:]+\s*=", body, maxsplit=1, flags=re.I)[0]
        t = body.split()
        n, mat = int(t[0]), int(t[1])
        if mat in (0, -1):
            dens, expr = None, " ".join(t[2:])
        else:
            dens, expr = abs(float(t[2])), " ".join(t[3:])
        cells[n] = csg_cell(n, mat, dens, expr, cm, params, no)

    mats = {}
    if "material" in sec:
        for txt, cm, no in _cards(num("material"), first_token=r"^\s{0,4}(mat\[|m\d)"):
            m = re.match(r"^(?:mat\[\s*(\d+)\s*\]|m(\d+))", txt, re.I)
            if m:
                mats[int(m.group(1) or m.group(2))] = cm

    vols = {}
    if "volume" in sec:
        for i, l in num("volume"):
            t = _strip(l)[0].split()
            if len(t) >= 2 and t[0].isdigit():
                try:
                    vols[int(t[0])] = float(t[1])
                except ValueError:
                    pass

    title = ""
    if "title" in sec:
        tl = [lines[i].strip() for i in range(sec["title"][0] + 1, sec["title"][1]) if lines[i].strip()]
        title = tl[0] if tl else ""
    return {"model": csg_model(surfaces, transforms, cells), "materials": mats,
            "volumes": vols, "sections": sec, "lines": lines, "title": title}


# CamelCase names of phitskit < 0.16, kept as aliases
Surface = csg_surface
CellDef = csg_cell
CSGModel = csg_model
