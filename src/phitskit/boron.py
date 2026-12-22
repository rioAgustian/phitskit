"""Real 10B concentrations in the PHITS materials of a BNCT run (``boron_method="explicit"``).

The quick BNCT calculation (``"scaled"``) transports the beam through tissues with 1 ppm of
10B and multiplies the boron dose by the concentrations of the protocol afterwards. That leaves
out the thermal neutrons the boron itself absorbs. Here every organ is given its own
concentration, and the gross tumor volume (GTV) becomes a region of its own with the tumor
concentration, so the transport sees the boron.

The boron tallies are then divided by the concentration at each place, which gives the boron
dose **per ppm in the perturbed neutron field**. Everything downstream (tables, DVHs, maps,
reports) works as for a scaled run, but only for the concentrations that were loaded.
"""
from __future__ import annotations

import math
import re
import textwrap
import warnings
from dataclasses import dataclass, field

import numpy as np

__all__ = ["boron_loading", "BORON_METHODS"]

BORON_METHODS = ("scaled", "explicit")
#: lowest concentration put in a material, so that a boron-free tissue still scores a dose per ppm
MIN_PPM = 1e-3
_MRCP_TUMOR_CELL = 99000


def _free(used, start):
    n = int(start)
    while n in used:
        n += 1
    return n


def _card(head: str, expr: str, comment: str = "") -> str:
    """A cell card with its continuation lines indented."""
    lines = textwrap.wrap(f"{head} {expr}", 72, subsequent_indent="      ",
                          break_long_words=False, break_on_hyphens=False)
    if comment:
        lines[-1] += f"   $ {comment}"
    return "\n".join(lines)


def _sphere_points(center, radius, n=121):
    """Regular points in a sphere and the volume [cm3] each stands for."""
    t = (np.arange(n) + 0.5) / n * 2 - 1
    x, y, z = np.meshgrid(t, t, t, indexing="ij")
    m = x * x + y * y + z * z <= 1.0
    p = np.stack([x[m], y[m], z[m]], axis=1) * radius + np.asarray(center, float)
    return p, 4.0 / 3.0 * math.pi * radius ** 3 / len(p)


@dataclass
class boron_loading:
    """The 10B concentrations of a run and the geometry changes that carry them.

    ``ppm[organ_id]`` and ``tumor_ppm`` are the concentrations in the materials; ``tumor_cells``
    lists ``(cell, host organ, volume [cm3])`` of the parts of the GTV. Make it with
    :meth:`build`.
    """

    ppm: dict
    default_ppm: float
    tumor_ppm: float = 0.0
    tumor: object = None
    tumor_cells: list = field(default_factory=list)
    volumes: dict = field(default_factory=dict)          # organ volume PHITS divides by [cm3]
    material_text: str = ""
    surface_lines: list = field(default_factory=list)
    volume_lines: list = field(default_factory=list)
    phantom: object = field(default=None, repr=False)
    _cell_mat: dict = field(default_factory=dict, repr=False)
    _tumor_mat: dict = field(default_factory=dict, repr=False)
    _surface: int = 0
    _kind: str = ""

    # ---- set-up
    @classmethod
    def build(cls, sp, protocol, tumor=None) -> "boron_loading":
        """Concentrations of ``protocol`` in the phantom ``sp`` (a ``_Spec``), with the tumor
        concentration in the GTV of ``tumor``."""
        if sp.kind == "voxel":
            raise NotImplementedError(
                "boron_method='explicit' supports the ORNL and MRCP phantoms; use "
                "boron_method='scaled' for the ICRP 110 voxel phantoms")
        ppm = {i: max(float(protocol.ppm(o)), MIN_PPM) for i, o in sp.organs.items()}
        out = cls(ppm=ppm, tumor=tumor, _kind=sp.kind, phantom=sp.phantom,
                  default_ppm=max(protocol.blood_ppm * protocol.default_ratio, MIN_PPM))
        if tumor is not None:
            out.tumor_ppm = max(float(protocol.blood_ppm * protocol.tumor_to_blood), MIN_PPM)
        if sp.kind == "ornl":
            out._build_ornl(sp)
        else:
            out._build_mrcp(sp)
        return out

    def _build_ornl(self, sp):
        from .csg import parse_csg_input

        info = parse_csg_input(sp.files["inp"])
        model = info["model"]
        organ_mat = {i: model.cells[i].material for i in sp.organs}
        self.volumes = {i: float(v) for i, v in info["volumes"].items()}
        hosts = []
        if self.tumor is not None:
            self._surface = _free(set(model.surfaces), 7001)
            pts, dv = _sphere_points(self.tumor.center, self.tumor.gtv_radius)
            inside = model.evaluate(*pts.T, cells=sorted(sp.organs))
            for i in sorted(sp.organs):
                n = int(inside[i].sum())
                if n:
                    cell = 7000 + i
                    self.tumor_cells.append((cell, i, n * dv))
                    hosts.append(i)
            if not hosts:
                raise ValueError("the GTV lies outside the body: no tissue to load with boron")
            self._sphere_surface()
            self.volume_lines = [f" {c}   {v:.6g}" for c, _, v in self.tumor_cells]
        self._materials(sp.material_text(), organ_mat, hosts)
        self._model = model

    def _build_mrcp(self, sp):
        from .organs import read_cell_file

        cells = read_cell_file(sp.files["cell"])["cells"]
        organ_mat = {u: cells[u]["mat"] for u in sp.organs}
        self.volumes = {u: c["volume"] for u, c in cells.items() if c["volume"]}
        self._cell_no = {cells[u]["cell"]: u for u in sp.organs}
        hosts = []
        if self.tumor is not None:
            if sp.phantom is None:
                raise ValueError("boron_method='explicit' with a tumor needs the loaded MRCP "
                                 "phantom (phantom=pk.load_mrcp(...))")
            self._surface = 7001
            host, part = self._mrcp_host(sp.phantom)
            if part < 0.95:
                warnings.warn(f"only {100 * part:.0f} % of the GTV lies in "
                              f"{sp.organs[host].name}; in an MRCP phantom the whole GTV gets "
                              "the tissue of that organ", stacklevel=5)
            r = self.tumor.gtv_radius
            vol = 4.0 / 3.0 * math.pi * r ** 3
            self.tumor_cells = [(_MRCP_TUMOR_CELL, host, vol)]
            self._density = cells[host]["density"]
            hosts = [host]
            self._sphere_surface()
        self._materials(sp.material_text(), organ_mat, hosts)

    def _mrcp_host(self, phantom):
        """The organ with the largest part of the GTV, and that part."""
        c, r = np.asarray(self.tumor.center, float), self.tumor.gtv_radius
        edges = tuple(np.array([v - r, v + r]) for v in c)
        m = phantom.mesh
        nodes = np.asarray(m.nodes, float)[:, -3:]
        t = (np.arange(13) + 0.5) / 13 * 2 - 1
        p = np.stack([g.ravel() for g in np.meshgrid(t, t, t, indexing="ij")], axis=1)
        p = p[(p ** 2).sum(1) <= 1] * r + c
        tag = np.full(len(p), -1, np.int64)
        for s in range(0, len(m.tets), 1_000_000):
            v = nodes[m.tets[s:s + 1_000_000]]
            near = np.all((v.max(1) >= [e[0] for e in edges])
                          & (v.min(1) <= [e[1] for e in edges]), axis=1)
            for q, g in zip(v[near], np.asarray(m.tags[s:s + 1_000_000])[near]):
                T = (q[1:] - q[0]).T
                if abs(np.linalg.det(T)) < 1e-14:
                    continue
                lam = np.linalg.solve(T, (p - q[0]).T)
                tag[(lam >= -1e-9).all(0) & (lam.sum(0) <= 1 + 1e-9)] = int(g)
        ids, n = np.unique(tag[tag >= 0], return_counts=True)
        if not len(ids):
            raise ValueError("the GTV lies outside the body: no tissue to load with boron")
        k = int(np.argmax(n))
        return int(ids[k]), float(n[k] / len(p))

    def _sphere_surface(self):
        x, y, z = self.tumor.center
        self.surface_lines = [f"{self._surface}    s  {x:.6f} {y:.6f} {z:.6f} "
                              f"{self.tumor.gtv_radius:.6f}   $ GTV (phitskit)"]

    def _materials(self, text, organ_mat, hosts):
        """Give every material its concentration; organs that share a material but not the
        concentration, and the tumor tissues, get copies of it."""
        from .bnct_dose import _material_blocks

        blocks = {num: (head, block, mass) for num, head, block, mass in _material_blocks(text)
                  if num is not None}
        bad = sorted({organ_mat[i] for i in organ_mat if not blocks[organ_mat[i]][2]})
        if bad:
            raise ValueError(f"materials {bad} are not given by mass fractions: cannot add 10B")
        first, copies, new = {}, {}, max(blocks) + 1
        for i in sorted(organ_mat):
            m, c = organ_mat[i], self.ppm[i]
            if first.setdefault(m, c) == c:
                self._cell_mat[i] = m
                continue
            if (m, c) not in copies:
                copies[m, c] = new
                new += 1
            self._cell_mat[i] = copies[m, c]
        tumor = {}
        for h in hosts:
            m = organ_mat[h]
            if m not in tumor:
                tumor[m] = new
                new += 1
            self._tumor_mat[h] = tumor[m]
        from .bnct_dose import _add_boron

        out, _ = _add_boron(text, lambda n: first.get(n, self.default_ppm))
        extra = []
        for (m, c), n in [*copies.items(), *(((m, self.tumor_ppm), n) for m, n in tumor.items())]:
            head, block, _ = blocks[m]
            body = "\n".join([f"mat[{n}] " + block[0][head:], *block[1:]])
            extra.append(_add_boron(body, c)[0])
        self.material_text = out + "".join(extra)

    # ---- geometry
    def cells(self, text: str) -> str:
        """The ``[Cell]`` text of the phantom with the boron-loaded materials and the GTV."""
        return self._ornl_cells() if self._kind == "ornl" else self._mrcp_cells(text)

    def _ornl_cells(self):
        # a part of the GTV is cut out of its host cell c and becomes the cell T(c); a cell that
        # excludes c by its number (#c) must then exclude T(c) as well
        tum = {h: t for t, h, _ in self.tumor_cells}
        L = []
        for n, c in self._model.cells.items():
            expr = re.sub(r"#\s*(\d+)", lambda m: f"#{m.group(1)}" + (
                f" #{tum[int(m.group(1))]}" if int(m.group(1)) in tum else ""), c.expr)
            mat, dens = self._cell_mat.get(n, c.material), c.density
            if n == 1 and dens == 1.87:                       # see _ornl_source_cell_to_air
                mat, dens = 2, 0.00129
            head = f"{n}  {mat}" + (f" -{dens:g}" if dens is not None else "")
            if n not in tum:
                L.append(_card(head, expr, c.comment))
                continue
            L.append(_card(head, f"({expr}) {self._surface}", c.comment))
            L.append(_card(f"{tum[n]}  {self._tumor_mat[n]} -{dens:g}",
                           f"({expr}) -{self._surface}", f"GTV in cell {n}"))
        return "\n".join(L)

    def _mrcp_cells(self, text):
        out, cut = [], 0
        for l in text.splitlines():
            m = re.match(r"^(\s*)(\d+)(\s+)(\d+)(\s+-[0-9.Ee+-]+\s.*\bu\s*=.*)$", l, re.I)
            if m and int(m.group(2)) in self._cell_no:
                mat = self._cell_mat[self._cell_no[int(m.group(2))]]
                l = f"{m.group(1)}{m.group(2)}{m.group(3)}{mat}{m.group(5)}"
            elif self.tumor_cells and re.match(r"^\s*0*2\s+0\s+-10\s", l):
                l = re.sub(r"-10(?=\s)", f"-10 {self._surface}", l, count=1)
                cut += 1
            elif self.tumor_cells and re.search(r"#\s*0*2\b", l):
                l = re.sub(r"#\s*0*2\b", f"#2 #{_MRCP_TUMOR_CELL}", l, count=1)
            out.append(l)
        if self.tumor_cells:
            if cut != 1:
                raise RuntimeError("could not find the MRCP container cell (2) to cut the GTV")
            cell, host, vol = self.tumor_cells[0]
            out.append(f"{cell}  {self._tumor_mat[host]}  -{self._density:g}  -{self._surface}  "
                       f"VOL={vol:.6f}   $ GTV")
        return "\n".join(out)

    # ---- tallies: boron dose per ppm at the local concentration
    def organ_doses(self, raw: dict) -> tuple[dict, dict]:
        """``(organ, tumor)`` from the region tallies ``raw[component][cell] = (Gy, rel_err)``.
        The parts of the GTV are put back into their host organ, so an organ means the same as in
        a scaled run; ``tumor[component]`` is the mean over the GTV region itself."""
        organ, tum = {}, {}
        for comp, table in raw.items():
            boron = comp == "boron"
            val = {i: [v / (self.ppm.get(i, 1.0) if boron else 1.0)] * 2 for i, (v, e) in table.items()
                   if i not in {t for t, _, _ in self.tumor_cells}}
            var = {i: (val[i][0] * table[i][1]) ** 2 for i in val}
            num = verr = vtot = 0.0
            for cell, host, vol in self.tumor_cells:
                if cell not in table:
                    raise ValueError(f"the GTV cell {cell} is missing in the {comp} tally")
                v, e = table[cell]
                v = v / (self.tumor_ppm if boron else 1.0)
                w = vol / self.volumes[host]
                val[host][0] += v * w
                var[host] += (v * w * e) ** 2
                num, verr, vtot = num + v * vol, verr + (v * vol * e) ** 2, vtot + vol
            organ[comp] = {i: (v[0], math.sqrt(var[i]) / v[0] if v[0] > 0 else 0.0)
                           for i, v in val.items()}
            if self.tumor_cells:
                tum[comp] = (num / vtot, math.sqrt(verr) / num if num > 0 else 0.0)
        return organ, tum

    def gtv_fraction(self, edges) -> np.ndarray:
        """Part of each mesh bin inside the GTV."""
        out = np.zeros(tuple(len(e) - 1 for e in edges))
        if self.tumor is None:
            return out
        r = self.tumor.gtv_radius
        idx, pts = [], []
        for e, c in zip(edges, self.tumor.center):
            e = np.asarray(e, float)
            k = np.flatnonzero((e[1:] > c - r) & (e[:-1] < c + r))
            if not len(k):
                return out
            w = float(np.max(np.diff(e)[k]))
            t = (np.arange(int(np.clip(math.ceil(w / 0.05), 4, 40))) + 0.5)
            t /= len(t)
            idx.append(k)
            pts.append((e[k, None] + np.diff(e)[k, None] * t - c) ** 2)
        for a, i in enumerate(idx[0]):
            xy = pts[0][a][:, None, None, None, None] + pts[1][None, :, :, None, None]
            out[i, idx[1][:, None], idx[2][None, :]] = (
                xy + pts[2][None, None, None] <= r * r).mean(axis=(0, 2, 4))
        return out

    def mesh_ppm(self, edges) -> np.ndarray:
        """Mean 10B concentration [ppm] of the tissue in every bin of an xyz mesh."""
        shape = tuple(len(e) - 1 for e in edges)
        out = np.full(int(np.prod(shape)), self.default_ppm)
        if self.phantom is not None and any(v != self.default_ppm for v in self.ppm.values()):
            from .organ_mesh import organ_mesh_fractions

            oid, b, v, _ = organ_mesh_fractions(self.phantom, edges)
            c = np.array([self.ppm.get(int(i), self.default_ppm) for i in oid])
            den = np.bincount(b, weights=v, minlength=len(out))
            num = np.bincount(b, weights=v * c, minlength=len(out))
            ok = den > 0
            out[ok] = num[ok] / den[ok]
        f = self.gtv_fraction(edges)
        return f * self.tumor_ppm + (1 - f) * out.reshape(shape)

    def map_ppm(self, m, edges) -> np.ndarray:
        """:meth:`mesh_ppm` laid out like the values of the dose map ``m`` (one bin thick)."""
        p = self.mesh_ppm(edges)
        ax = ["xyz".index(s.strip()[0].lower()) for s in (m.ylabel, m.xlabel)]
        i, j = (np.clip(np.searchsorted(edges[a], v) - 1, 0, len(edges[a]) - 2)
                for a, v in zip(ax, (m.y, m.x)))
        p = np.moveaxis(p, ax, (0, 1))[..., 0]
        return p[np.ix_(i, j)]

    # ---- the protocol it is valid for
    def key(self) -> dict:
        """What identifies the loading in the run settings."""
        return {"ppm": {str(i): round(v, 6) for i, v in sorted(self.ppm.items())},
                "tumor": round(self.tumor_ppm, 6)}

    def check(self, protocol, organs) -> None:
        """Warn when ``protocol`` has other concentrations than the ones in the materials."""
        if protocol is None:
            return
        diff = [organs[i].name for i, v in self.ppm.items()
                if not math.isclose(max(protocol.ppm(organs[i]), MIN_PPM), v, rel_tol=1e-6)]
        if self.tumor is not None and not math.isclose(
                max(protocol.tumor_to_blood * protocol.blood_ppm, MIN_PPM), self.tumor_ppm,
                rel_tol=1e-6):
            diff.insert(0, "tumor")
        if diff:
            warnings.warn(
                "this run was made with explicit 10B concentrations that differ from protocol "
                f"{protocol.name!r} ({', '.join(diff[:3])}{', ...' if len(diff) > 3 else ''}); "
                "the boron dose is rescaled, but the neutron field is that of the loaded "
                "concentrations. Run simulate_bnct again with protocol= this protocol.",
                stacklevel=4)


# CamelCase names of phitskit < 0.16, kept as aliases
BoronLoading = boron_loading
