"""Beam shaping assemblies (BSA) for accelerator-based BNCT, written as PHITS inputs.

First model: the BSA of the **Kansai BNCT Medical Center**, Osaka Medical and Pharmaceutical
University (Sumitomo Heavy Industries NeuCure system, C-BENS type: 30 MeV, 1 mA protons from
the HM-30 cyclotron on a beryllium target).

>>> import phitskit as pk
>>> bsa = pk.load_bsa("kansai")                    # = pk.kansai_bsa()
>>> bsa.dimensions()                               # every dimension, with its source
>>> bsa.plot()                                     # x-z section of the materials
>>> inp = pk.write_bsa_input("runs/kansai.inp", bsa)
>>> res = pk.simulate_bsa(bsa, histories=2_000_000)  # write, run PHITS, read the port spectrum
>>> res.summary(); res.plot_spectrum()

Geometry
--------
The beam travels along **+z**. ``z = 0`` is the exit face of the fixed collimator; the beam port
(where the patient is placed) is at ``z = collimator_extension``. All parts are coaxial
cylinders and annuli, so the assembly is a tiling of the (r, z) plane: axial *slabs*, each split
radially into *segments*. Only ``cz``, ``pz`` and ``so`` surfaces are used, and every cell is a
plain intersection of surface senses (no ``#`` complements).

Sources of the dimensions
-------------------------
The manufacturer has not published the BSA drawings ("the neutron and gamma-ray spectra cannot
be made available ... due to commercial reasons", Hu et al. 2022). What is published:

* 30 MeV, 1 mA protons; Be target thinner than the 5.8 mm proton range, 5.5 mm; protons stop in
  the cooling water behind it (IAEA CRCP-BOR-002 (2023) Table 2 and Annex XI).
* Target diameter 190 mm, water-cooled (Mitsumoto et al., Cyclotrons 2010, FRM2CCO04).
* Layer order Be | cooling water | Pb | Fe | Al | CaF2 | Al | Cd | Pb (gamma shield) |
  collimator; Pb reflector around the moderator; polyethylene outer shield
  (IAEA CRCP-BOR-002 Fig. X-1 and Fig. XI-2).
* Collimator of polyethylene with natural LiF, mass ratio 50/50 (Hu et al., Med. Phys. 49
  (2022) 6609; Mitsumoto 2010). Kansai collimators: 0 cm long with 100, 120, 150 mm
  apertures; 5 cm and 10 cm long with a 120 mm aperture (IAEA CRCP-BOR-002 Table X-1).
* The BSA exit (Pb surface) 8 cm upstream of the collimator exit (source plane at
  z = -8 cm in Hu et al. 2022).
* Measured epithermal flux 1.2e9 /cm²/s at the port (Tanaka et al., Appl. Radiat. Isot. 69
  (2011) 1642); fast-neutron dose per epithermal fluence 6.6e-13 Gy cm² (IAEA Table 27).

Every other dimension was **estimated** by scaling IAEA Fig. X-1 (the Kansai BSA drawing),
using the 12 cm collimator aperture and the 19 cm target as rulers (about 0.11 cm per pixel of
a 200 dpi rendering, roughly +/- 1 cm), or **assumed** where the drawing does not show it.
:meth:`kansai_bsa.dimensions` lists the status of each one. Treat the model as a realistic
C-BENS-type BSA, not as the manufacturer's design; check its port spectrum against the
published beam characteristics before relying on absolute numbers.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass, field, fields
from pathlib import Path

import numpy as np

from .naming import label_dict

__all__ = ["bsa_material", "bsa_segment", "bsa_slab", "bsa_model", "kansai_bsa", "BSA_MODELS", "load_bsa",
           "write_bsa_input", "simulate_bsa", "bsa_result", "read_port_spectrum",
           "PROTONS_PER_MA", "BSA_MATERIALS", "BEAM_LIMITS", "kerma_constant",
           "r_0223_bsa", "read_beam_quantities"]

PROTONS_PER_MA = 6.241509074e15     # protons per second in 1 mA
THERMAL_MAX = 0.5e-6                # MeV, IAEA TECDOC-1223 groups
EPITHERMAL_MAX = 10.0e-3            # MeV
# dump record: kf x y z u v w e wt nocas nobch (PHITS manual, s-type = 17)
DUMP_IDS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 18, 19)
E_MAX = 40.0                        # MeV, top of every energy mesh (30 MeV p + Be gives < 29 MeV n)
_ATOMIC_MASS = {"H": 1.00794, "C": 12.0107, "N": 14.0067, "O": 15.9994}
_NA = 6.02214076e23

# Free-beam (in-air) criteria: (quantity, sense, limit). "min": value must be >= limit.
BEAM_LIMITS = {
    # IAEA, Advances in BNCT, CRCP-BOR-002 (2023)
    "iaea2023": {"phi_epi": ("min", 5.0e8), "th_epi": ("max", 0.05), "J_phi": ("min", 0.7),
                 "Df_phi": ("max", 7.0e-13), "Dg_phi": ("max", 2.0e-13)},
    # IAEA-TECDOC-1223 (2001)
    "tecdoc1223": {"phi_epi": ("min", 1.0e9), "th_epi": ("max", 0.05), "J_phi": ("min", 0.7),
                   "Df_phi": ("max", 2.0e-13), "Dg_phi": ("max", 2.0e-13)},
}


# criterion key -> (name, symbol) shown in tables and summaries
_CRITERIA = {"phi_epi": ("epithermal flux φ_epi (1/cm²/s)", "φ_epi"),
             "th_epi": ("thermal / epithermal flux", "φ_th/φ_epi"),
             "J_phi": ("epithermal current / flux", "J/φ"),
             "Df_phi": ("fast-neutron dose / flux (Gy cm²)", "D_f/φ"),
             "Dg_phi": ("gamma dose / flux (Gy cm²)", "D_γ/φ")}


# --------------------------------------------------------------------------- materials
@dataclass(frozen=True)
class bsa_material:
    """A material of the assembly.

    ``alias`` is the name in the PHITS predefined material database (PHITS >= 3.37,
    ``@ALIAS@``), or ``None`` when the material is not in it. ``composition`` lists
    ``(element, mass fraction)`` and is written instead of the alias with
    ``predefined_materials=False`` (any PHITS version). ``sab`` is the thermal scattering
    law (``MT`` line).
    """

    key: str
    label: str
    density: float
    composition: tuple
    alias: str | None = None
    sab: str | None = None
    color: str = "#cccccc"
    gas: bool = False
    description: str = ""     # longer text for input comments; ``label`` is the short name

    @property
    def comment(self) -> str:
        return self.description or self.label.replace("_", " ")

    @property
    def display_name(self) -> str:
        """``label`` in sentence case with spaces, for legends (``"Beryllium target"``)."""
        s = self.label.replace("_", " ")
        return s[:1].upper() + s[1:]

    def lines(self, n: int, predefined: bool = True) -> list[str]:
        if predefined and self.alias:
            return [f"mat[{n}]   @{self.alias}@   $ {self.comment}, {self.density:g} g/cm3 "
                    "(PHITS predefined material)"]
        comp = "  ".join(f"{el} {-frac:.7f}" for el, frac in self.composition)
        L = [f"mat[{n}]   {comp}" + ("  gas=1" if self.gas else "") + f"   $ {self.comment}"]
        if self.sab:
            L.append(f"mt{n}     {self.sab}")
        return L


def _fractions(partial):
    """Mass fractions from the partial densities of the predefined material database."""
    tot = sum(v for _, v in partial)
    return tuple((el, v / tot) for el, v in partial)


def _lif_pe(lif_mass_fraction=0.5):
    """Natural-LiF-loaded polyethylene (mass ratio LiF:PE), density from additive volumes."""
    lif = _fractions((("Li", 0.705087), ("F", 1.929913)))          # LiF, 2.635 g/cm3
    pe = _fractions((("H", 0.1350955), ("C", 0.8049045)))           # PE, 0.94 g/cm3
    w = lif_mass_fraction
    comp = tuple((el, w * f) for el, f in lif) + tuple((el, (1 - w) * f) for el, f in pe)
    dens = 1.0 / (w / 2.635 + (1 - w) / 0.94)
    return comp, dens


_LIFPE_COMP, _LIFPE_DENS = _lif_pe(0.5)


class _MaterialDict(label_dict):
    """Materials by name (``"Pb"``, ``"polyethylene"``). The match ignores case, and the keys
    of phitskit <= 0.14.4 (``"pe"``, ``"lifpe"``) are still found."""

    _OLD = {"pe": "polyethylene", "lifpe": "LiF-polyethylene"}

    def _resolve(self, key):
        if isinstance(key, str):
            key = self._OLD.get(key.lower(), key)
        return super()._resolve(key)


def material_key(name: str) -> str:
    """The key of :data:`BSA_MATERIALS` that ``name`` refers to; unknown names (and ``"void"``)
    are returned unchanged."""
    return BSA_MATERIALS.canonical(name) if name in BSA_MATERIALS else name


# Compositions and densities of the PHITS predefined material database
# (predefined_material.dat, PHITS manual appendix "Predefined materials").
BSA_MATERIALS = _MaterialDict({
    "Be": bsa_material("Be", "beryllium_target", 1.848, (("Be", 1.0),), "BERYLLIUM", "be.20t",
                      "#7FB3D5"),
    "water": bsa_material("water", "cooling_water", 1.0,
                         _fractions((("H", 0.1118983), ("O", 0.8881017))), "WATER", "lwtr.20t",
                         "#5DADE2"),
    "Pb": bsa_material("Pb", "lead", 11.35, (("Pb", 1.0),), "LEAD", None, "#4D5656"),
    "Fe": bsa_material("Fe", "iron", 7.874, (("Fe", 1.0),), "IRON", None, "#A04000"),
    "Al": bsa_material("Al", "aluminum", 2.6989, (("Al", 1.0),), "ALUMINUM", None, "#D5D8DC"),
    "CaF2": bsa_material("CaF2", "calcium_fluoride", 3.18,
                        _fractions((("F", 1.547576), ("Ca", 1.632424))), "CAF2", None, "#F7DC6F"),
    "Cd": bsa_material("Cd", "cadmium", 8.65, (("Cd", 1.0),), "CADMIUM",
                      None, "#8E44AD",
                      description="cadmium (thermal neutron filter)"),
    "polyethylene": bsa_material("polyethylene", "polyethylene", 0.93,
                      _fractions((("H", 0.1336583), ("C", 0.7963417))), "PE", "poly.20t",
                      "#F2F3F4"),
    "LiF-polyethylene": bsa_material("LiF-polyethylene", "LiF-polyethylene", _LIFPE_DENS,
                         _LIFPE_COMP, None, "poly.20t", "#82E0AA",
                      description="polyethylene + natural LiF (50/50 by mass)"),
    # materials of the R-0223 BSA (densities and compositions of the authors' input)
    "LiF": bsa_material("LiF", "lithium_fluoride", 2.635,
                       _fractions((("Li", 0.267275), ("F", 0.731667))), None, None, "#58D68D",
                      description="lithium fluoride (natural Li)"),
    "B4C": bsa_material("B4C", "boron_carbide", 2.52,
                       _fractions((("B", 0.782492), ("C", 0.217329))), None, None, "#6E2C00",
                      description="boron carbide (natural B)"),
    "PbF2": bsa_material("PbF2", "lead_fluoride", 7.55,
                        _fractions((("Pb", 207.2), ("F", 2 * 18.998403))), None, None, "#F0B27A"),
    "Bi": bsa_material("Bi", "bismuth", 9.78, (("Bi", 1.0),), None, None, "#48C9B0"),
    "tissue": bsa_material("tissue", "ICRU_soft_tissue", 1.0,
                          (("H", 0.101172), ("C", 0.111), ("N", 0.026), ("O", 0.761828)),
                          "TISSUEICRU", "lwtr.20t", "#F5B7B1",
                      description="ICRU four-component soft tissue (kerma only)"),
    "b10": bsa_material("b10", "boron-10", 1.0, (("10B", 1.0),), description="pure 10B (kerma only)"),
    "air": bsa_material("air", "air", 0.00120484,
                       _fractions((("C", 1.503641e-07), ("N", 0.0009099761),
                                   ("O", 0.0002792591), ("Ar", 1.545449e-05))), "AIR", None,
                       "#FBFCFC", gas=True),
})


# --------------------------------------------------------------------------- generic geometry
@dataclass
class bsa_segment:
    """Radial segment of a slab: from the previous segment's outer boundary to ``r_out``.

    ``material`` is a key of :data:`BSA_MATERIALS` or ``"void"``. ``r_out_hi`` makes the outer
    boundary a cone (frustum): radius ``r_out`` at the slab's ``z_lo`` and ``r_out_hi`` at its
    ``z_hi`` (written as a one-sheet ``kz`` surface). ``None`` (default) is a cylinder.
    """

    r_out: float
    material: str
    name: str
    r_out_hi: float | None = None

    def __post_init__(self):
        self.material = material_key(self.material)

    @property
    def r_hi(self) -> float:
        """Outer radius at the slab's downstream face."""
        return self.r_out if self.r_out_hi is None else self.r_out_hi

    @property
    def tapered(self) -> bool:
        return self.r_out_hi is not None and abs(self.r_out_hi - self.r_out) > 1e-12


@dataclass
class bsa_slab:
    """Axial slab ``z_lo <= z <= z_hi`` split radially into segments (inner to outer)."""

    name: str
    z_lo: float
    z_hi: float
    segments: list
    importance: float = 1.0


# arguments of the beam set-up plots (pk.beam_setup(...).plot / .plot_3d), not of a BSA's
_SETUP_ONLY = {"plot": {"views", "window", "axes", "show_bsa", "figsize"},
               "plot_3d": {"show_bsa", "bsa_opacity", "include_groups", "exclude_groups",
                           "resolution"}}


def _check_bsa_kwargs(method, kw):
    """Raise a TypeError that points to the beam set-up for its arguments."""
    if not kw:
        return
    bad = sorted(kw)
    hint = ""
    if set(bad) & _SETUP_ONLY[method]:
        hint = (f". {', '.join(sorted(set(bad) & _SETUP_ONLY[method]))} belong(s) to the beam "
                f"set-up: setup = pk.beam_setup(bsa, phantom, ...); setup.{method}(...)")
    raise TypeError(f"BSA {method}() got unexpected argument(s) {', '.join(bad)}{hint}")


@dataclass
class bsa_model:
    """A coaxial assembly: slabs that tile the cylinder ``r <= radius``, ``z_rear <= z <= z_front``.

    Everything outside the cylinder (inside a 300 cm sphere) is ``surroundings``: ``"air"``
    (default) or ``"void"``. The beam port is the plane ``z = port_z``; its aperture radius is
    ``port_radius``.
    """

    name: str
    slabs: list
    port_z: float
    port_radius: float
    source_z: float
    notes: list = field(default_factory=list)
    surroundings: str = "air"
    input_name: str | None = None     # name in the PHITS input title, when it is not ``name``

    @staticmethod
    def bounds(slab):
        """``[(segment, (r_in_lo, r_in_hi), (r_out_lo, r_out_hi)), ...]`` of one slab, where
        ``_lo``/``_hi`` are the radii at ``z_lo``/``z_hi``."""
        out, prev = [], (0.0, 0.0)
        for g in slab.segments:
            cur = (g.r_out, g.r_hi)
            out.append((g, prev, cur))
            prev = cur
        return out

    # ---- derived
    @property
    def radius(self) -> float:
        return self.slabs[0].segments[-1].r_out

    @property
    def z_rear(self) -> float:
        return self.slabs[0].z_lo

    @property
    def z_front(self) -> float:
        return self.slabs[-1].z_hi

    def validate(self):
        """Check that the slabs tile the envelope cylinder without gaps or overlaps."""
        R = self.radius
        for a, b in zip(self.slabs, self.slabs[1:]):
            if abs(a.z_hi - b.z_lo) > 1e-9:
                raise ValueError(f"slab '{a.name}' ends at z = {a.z_hi} but '{b.name}' starts at {b.z_lo}")
        for s in self.slabs:
            if not s.z_hi > s.z_lo:
                raise ValueError(f"slab '{s.name}' has zero or negative thickness")
            for r in ([g.r_out for g in s.segments], [g.r_hi for g in s.segments]):
                if any(b <= a for a, b in zip([0.0] + r, r)):
                    raise ValueError(f"slab '{s.name}': radii must increase, got {r}")
            if abs(s.segments[-1].r_out - R) > 1e-9 or s.segments[-1].tapered:
                raise ValueError(f"slab '{s.name}' must end with a cylinder at the envelope radius {R}")
            for g in s.segments:
                if g.material != "void" and g.material not in BSA_MATERIALS:
                    raise ValueError(f"unknown material '{g.material}' in slab '{s.name}'")
        if self.surroundings not in ("air", "void"):
            raise ValueError("surroundings must be 'air' or 'void'")
        if not self.z_rear < self.source_z < self.z_front:
            raise ValueError("the proton source must start inside the assembly's beam bore")
        return True

    def cells(self):
        """``[(cell_number, slab, segment, r_in), ...]`` in input order."""
        out = []
        for k, s in enumerate(self.slabs, 1):
            r_in = 0.0
            for j, g in enumerate(s.segments, 1):
                out.append((100 * k + j, s, g, r_in))
                r_in = g.r_out
        return out

    def materials_used(self) -> list[str]:
        used = []
        for _, _, g, _ in self.cells():
            if g.material != "void" and g.material not in used:
                used.append(g.material)
        if self.surroundings == "air" and "air" not in used:
            used.append("air")
        return used

    def materials(self):
        """The materials of the assembly as a pandas DataFrame: ``key`` (what ``include``,
        ``exclude`` and ``opacity`` of :meth:`plot_3d` take, e.g. ``"Pb"``),
        ``name``, density and the parts made of it."""
        import pandas as pd

        parts: dict[str, list] = {}
        for _, _, g, _ in self.cells():
            if g.name not in parts.setdefault(g.material, []):
                parts[g.material].append(g.name)
        rows = []
        for k in self.materials_used() + (["void"] if "void" in parts else []):
            m = BSA_MATERIALS.get(k)
            rows.append({"key": k, "name": m.display_name if m else "Void",
                         "density_g_cm3": None if m is None else round(m.density, 5),
                         "parts": ", ".join(p.replace("_", " ") for p in parts.get(k, []))
                         or "surroundings"})
        return pd.DataFrame(rows)

    def material_at(self, r, z):
        """Material key at radius ``r`` and axial position ``z`` (arrays), ``"outside"`` beyond."""
        r = np.asarray(r, float)
        z = np.asarray(z, float)
        out = np.full(np.broadcast(r, z).shape, "outside", dtype=object)
        rr, zz = np.broadcast_arrays(r, z)
        for s in self.slabs:
            inz = (zz >= s.z_lo) & (zz < s.z_hi)
            f = (zz - s.z_lo) / (s.z_hi - s.z_lo)
            for g, (a0, a1), (b0, b1) in self.bounds(s):
                m = inz & (rr >= a0 + (a1 - a0) * f) & (rr < b0 + (b1 - b0) * f)
                out[m] = g.material
        return out

    def table(self):
        """One row per cell: slab, part, material, z and r extents, density."""
        import pandas as pd

        rows = []
        for n, s, g, r_in in self.cells():
            m = BSA_MATERIALS.get(g.material)
            rows.append({"cell": n, "slab": s.name, "part": g.name, "material": g.material,
                         "density_g_cm3": None if m is None else round(m.density, 5),
                         "z_lo_cm": s.z_lo, "z_hi_cm": s.z_hi, "thickness_cm": round(s.z_hi - s.z_lo, 4),
                         "r_in_cm": r_in, "r_out_cm": g.r_out, "r_out_hi_cm": g.r_hi,
                         "importance": s.importance})
        return pd.DataFrame(rows)

    def plot(self, ax=None, half=False, legend=True, resolution=0.1, beam=True, title=True,
             **kw):
        """Section through the beam axis (x-z plane), colored by material.

        Returns the matplotlib axes. In a notebook, end the line with ``;`` or call
        ``plt.show()`` to hide the ``<Axes: ...>`` text that Jupyter prints for it.
        ``title``: the BSA name (``True``), a custom title, or ``False`` for none.
        """
        _check_bsa_kwargs("plot", kw)
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap
        from matplotlib.patches import Patch

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(9, 5.5))
        R = self.radius
        zlo, zhi = self.z_rear - 5, max(self.z_front, self.port_z) + 15
        z = np.arange(zlo, zhi, resolution)
        x = np.arange(0 if half else -R - 5, R + 5, resolution)
        Z, X = np.meshgrid(z, x)
        mat = self.material_at(np.abs(X), Z)
        mat[mat == "outside"] = self.surroundings
        keys = [k for k in self.materials_used()] + ["void"]
        idx = np.zeros(mat.shape, int)
        for i, k in enumerate(keys):
            idx[mat == k] = i
        colors = [BSA_MATERIALS[k].color if k in BSA_MATERIALS else "#1B2631" for k in keys]
        ax.imshow(idx, origin="lower", extent=(z[0], z[-1], x[0], x[-1]), cmap=ListedColormap(colors),
                  vmin=-0.5, vmax=len(keys) - 0.5, interpolation="nearest", aspect="equal")
        # outlines of every cell
        for s in self.slabs:
            for g, (a0, a1), (b0, b1) in self.bounds(s):
                for sign in ((1,) if half else (1, -1)):
                    ax.plot([s.z_lo, s.z_hi, s.z_hi, s.z_lo, s.z_lo],
                            [sign * a0, sign * a1, sign * b1, sign * b0, sign * a0],
                            color="0.25", lw=0.3)
        if beam:
            ax.annotate("", xy=(self.source_z + 4, 0), xytext=(zlo + 1, 0),
                        arrowprops=dict(arrowstyle="-|>", color="#C0392B", lw=1.6))
            ax.text(zlo + 1, 1.5, "p", color="#C0392B", fontsize=10)
            ax.axvline(self.port_z, color="#C0392B", ls="--", lw=0.8)
            # inside the plot: the text runs down from just below the top edge
            ax.text(self.port_z + 0.8, R + 3.5, "Beam port", color="#C0392B", fontsize=8,
                    rotation=90, ha="left", va="top")
        ax.set_xlabel("z (cm)  [beam direction]")
        ax.set_ylabel("x (cm)")
        _set_title(ax, title, self.name, fontsize=10)
        if legend:
            present = [k for k in keys if (mat == k).any()]
            handles = [Patch(facecolor=BSA_MATERIALS[k].color if k in BSA_MATERIALS else "#1B2631",
                             edgecolor="0.4", label=BSA_MATERIALS[k].display_name
                             if k in BSA_MATERIALS else "Void") for k in present]
            ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8,
                      frameon=False)
        return ax

    def plot_3d(self, **kw):
        """Interactive 3D cut-away view (Plotly). See :func:`phitskit.interactive.plot_bsa_3d`."""
        import inspect

        from .interactive import plot_bsa_3d

        known = inspect.signature(plot_bsa_3d).parameters
        _check_bsa_kwargs("plot_3d", {k: v for k, v in kw.items() if k not in known})
        return plot_bsa_3d(self, **kw)

    def csg_check(self, step=0.5, path=None):
        """Write the geometry, read it back with phitskit's CSG evaluator and count points that
        belong to no cell or to several cells (gaps and overlaps). Returns a dict."""
        import tempfile

        from .csg import parse_csg_input

        with tempfile.TemporaryDirectory() as td:
            p = Path(path) if path else Path(td) / "bsa_check.inp"
            write_bsa_input(p, self, mode="gshow")
            model = parse_csg_input(p)["model"]
        R = self.radius
        z = np.arange(self.z_rear - 3 + step / 2, self.port_z + 20, step)
        x = np.arange(-R - 3 + step / 2, R + 3, step)
        Z, X = np.meshgrid(z, x)
        Y = np.full_like(X, 0.013)
        cells = model.evaluate(X, Y, Z)
        count = sum(m.astype(int) for n, m in cells.items() if n != 999)
        inside = model.evaluate(X, Y, Z, cells=[999])[999] == 0
        return {"points": int(X.size), "gaps": int(((count == 0) & inside).sum()),
                "overlaps": int((count > 1).sum()), "cells": len(model.cells)}


# --------------------------------------------------------------------------- Kansai BSA
_PUB, _EST, _ASM, _INF = "published", "estimated from IAEA Fig. X-1", "assumed", "inferred"


@dataclass
class kansai_bsa:
    """BSA of the Kansai BNCT Medical Center (NeuCure / C-BENS type), all lengths in cm.

    Parameters marked *published* come from the literature (see the module docstring); the
    others were scaled from the drawing (*estimated*) or chosen (*assumed*).
    :meth:`dimensions` prints the full list with sources.

    Parameters
    ----------
    collimator_diameter : float
        Aperture of the LiF-polyethylene collimator: 10, 12 (default) or 15 cm at Kansai.
    collimator_extension : float
        Length of the extension collimator that protrudes beyond the fixed one: 0 (default),
        5 or 10 cm (5 and 10 cm only with the 12 cm aperture at Kansai). The beam port moves
        to ``z = collimator_extension``.
    proton_energy : float
        MeV (30).
    beam_radius : float
        Radius of the proton beam on the target, uniform disc (assumed 8 cm: the beam is
        spread by two scanning magnets over the 19 cm target).
    """

    collimator_diameter: float = 12.0
    collimator_extension: float = 0.0
    proton_energy: float = 30.0
    proton_current_mA: float = 1.0
    beam_radius: float = 8.0
    target_diameter: float = 19.0
    t_target: float = 0.55
    t_cooling_water: float = 0.5
    t_pb_moderator: float = 13.0
    t_fe: float = 11.5
    t_al: float = 10.0
    t_caf2: float = 17.0
    t_al_front: float = 5.0
    t_cd: float = 0.1
    t_gamma_pb: float = 3.0
    t_collimator: float = 8.0
    rear_pb_length: float = 25.0
    bore_radius: float = 16.5
    r_moderator: float = 26.0
    r_caf2: float = 24.0
    r_pb_rear: float = 42.0
    r_pb_mid: float = 45.0
    r_pb_front: float = 32.0
    r_collimator_plate: float = 35.0
    extension_wall: float = 10.0
    r_outer: float = 60.0
    lif_mass_fraction: float = 0.5

    RUN_NAME = "bsa_kansai"
    REFERENCE = ("measured at C-BENS: epithermal flux 1.2e9 /cm²/s (Tanaka et al. 2011); "
                 "fast dose/flux 6.6e-13 Gy cm² (IAEA CRCP-BOR-002 Table 27)")

    _STATUS = {
        "collimator_diameter": (_PUB, "Kansai: 100, 120, 150 mm apertures (IAEA CRCP-BOR-002 Table X-1)"),
        "collimator_extension": (_PUB, "Kansai: 0, 5, 10 cm long collimators (IAEA Table X-1)"),
        "proton_energy": (_PUB, "30 MeV, HM-30 cyclotron (IAEA Table X-1, Annex XI)"),
        "proton_current_mA": (_PUB, "1 mA nominal (IAEA Table X-1)"),
        "beam_radius": (_ASM, "beam spread by two magnets over the target; profile not published"),
        "target_diameter": (_PUB, "190 mm Be target (Mitsumoto et al., Cyclotrons 2010)"),
        "t_target": (_PUB, "5.5 mm Be, thinner than the 5.8 mm proton range (IAEA Table 2, Annex XI)"),
        "t_cooling_water": (_ASM, "protons stop in the cooling water behind Be (IAEA Annex XI); thickness not published"),
        "t_pb_moderator": (_EST, "Pb behind the target, first moderator layer"),
        "t_fe": (_EST, "Fe layer"),
        "t_al": (_EST, "Al layer"),
        "t_caf2": (_EST, "CaF2 plates"),
        "t_al_front": (_EST, "thin Al downstream of CaF2 (IAEA Fig. XI-2)"),
        "t_cd": (_ASM, "Cd thermal-neutron filter (IAEA Annex XI); 1 mm assumed"),
        "t_gamma_pb": (_EST, "Pb gamma-ray shield in front of the collimator"),
        "t_collimator": (_INF, "BSA exit (Pb surface) at z = -8 cm in Hu et al., Med. Phys. 2022"),
        "rear_pb_length": (_EST, "Pb around the target assembly, upstream of the Be plane"),
        "bore_radius": (_EST, "opening for the target assembly (vacuum, housing not modeled)"),
        "r_moderator": (_EST, "radius of the Fe / Al / CaF2 moderator column"),
        "r_caf2": (_EST, "radius of the CaF2 plates (Al sleeve around them)"),
        "r_pb_rear": (_EST, "outer radius of the Pb around target and Pb layer"),
        "r_pb_mid": (_EST, "outer radius of the Pb reflector around Fe and Al"),
        "r_pb_front": (_EST, "outer radius of the Pb reflector around CaF2"),
        "r_collimator_plate": (_EST, "radius of the Pb gamma shield and fixed collimator plate"),
        "extension_wall": (_ASM, "wall thickness of the extension collimator"),
        "r_outer": (_EST, "outer radius of the polyethylene shield"),
        "lif_mass_fraction": (_PUB, "natural LiF : polyethylene = 50/50 by mass (Hu et al. 2022)"),
    }

    def __post_init__(self):
        if self.collimator_diameter / 2 >= self.r_collimator_plate:
            raise ValueError("collimator aperture larger than the collimator plate")
        if self.r_caf2 >= self.r_moderator:
            raise ValueError("r_caf2 must be smaller than r_moderator")
        if self.target_diameter / 2 >= self.bore_radius:
            raise ValueError("target larger than the bore")
        if self.collimator_extension < 0:
            raise ValueError("collimator_extension must be >= 0")
        if self.collimator_extension > 0 and self.collimator_diameter != 12.0:
            import warnings

            warnings.warn("At Kansai the 5 cm and 10 cm extension collimators have a 12 cm aperture.",
                          stacklevel=2)

    # ---- public
    @property
    def port_z(self) -> float:
        return float(self.collimator_extension)

    @property
    def target_z(self) -> float:
        """Upstream (beam-entrance) face of the Be target [cm]."""
        return -(self.t_collimator + self.t_gamma_pb + self.t_cd + self.t_al_front + self.t_caf2
                 + self.t_al + self.t_fe + self.t_pb_moderator + self.t_cooling_water + self.t_target)

    def dimensions(self):
        """Every parameter with its value and status (published / inferred / estimated /
        assumed) and source, as a pandas DataFrame."""
        import pandas as pd

        rows = []
        for f in fields(self):
            st, src = self._STATUS.get(f.name, (_ASM, ""))
            unit = {"proton_energy": "MeV", "proton_current_mA": "mA",
                    "lif_mass_fraction": "-"}.get(f.name, "cm")
            rows.append({"parameter": f.name, "value": getattr(self, f.name), "unit": unit,
                         "status": st, "source / note": src})
        return pd.DataFrame(rows)

    def model(self) -> bsa_model:
        """The assembly as slabs and segments (see :class:`bsa_model`)."""
        z = self.target_z
        R = self.r_outer
        ra = self.collimator_diameter / 2
        rt = self.target_diameter / 2
        S = []

        def slab(name, t, segs, imp):
            nonlocal z
            S.append(bsa_slab(name, round(z, 6), round(z + t, 6), [bsa_segment(*g) for g in segs], imp))
            z = z + t

        z = self.target_z - self.rear_pb_length
        slab("target_assembly_upstream_of_Be", self.rear_pb_length,
             [(self.bore_radius, "void", "beam/target_bore"),
              (self.r_pb_rear, "Pb", "Pb_around_target"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("Be_target", self.t_target,
             [(rt, "Be", "Be_target"),
              (self.bore_radius, "void", "gap_around_target"),
              (self.r_pb_rear, "Pb", "Pb_around_target"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("cooling_water", self.t_cooling_water,
             [(rt, "water", "cooling_water"),
              (self.bore_radius, "void", "gap_around_target"),
              (self.r_pb_rear, "Pb", "Pb_around_target"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("Pb_moderator", self.t_pb_moderator,
             [(self.r_moderator, "Pb", "Pb_moderator"),
              (self.r_pb_rear, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("Fe", self.t_fe,
             [(self.r_moderator, "Fe", "Fe_moderator"),
              (self.r_pb_mid, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 2)
        slab("Al", self.t_al,
             [(self.r_moderator, "Al", "Al_moderator"),
              (self.r_pb_mid, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 4)
        slab("CaF2", self.t_caf2,
             [(self.r_caf2, "CaF2", "CaF2_moderator"),
              (self.r_moderator, "Al", "Al_sleeve"),
              (self.r_pb_front, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 8)
        slab("Al_front", self.t_al_front,
             [(self.r_moderator, "Al", "Al_front"),
              (self.r_pb_front, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 16)
        slab("Cd_filter", self.t_cd,
             [(self.r_moderator, "Cd", "Cd_filter"),
              (self.r_pb_front, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 16)
        slab("Pb_gamma_shield", self.t_gamma_pb,
             [(self.r_collimator_plate, "Pb", "Pb_gamma-ray_shield"),
              (R, "polyethylene", "polyethylene_shield")], 16)
        slab("collimator", self.t_collimator,
             [(ra, "air", "collimator_aperture"),
              (self.r_collimator_plate, "LiF-polyethylene", "LiF-polyethylene_collimator"),
              (R, "air", "air_beside_collimator")], 16)
        if self.collimator_extension > 0:
            slab("extension_collimator", self.collimator_extension,
                 [(ra, "air", "extension_aperture"),
                  (ra + self.extension_wall, "LiF-polyethylene", "LiF-polyethylene_extension"),
                  (R, "air", "air_beside_extension")], 16)
        assert abs(z - self.port_z) < 1e-6
        notes = [f"{f}: {self._STATUS[f][0]}" for f in self._STATUS if self._STATUS[f][0] != _PUB]
        m = bsa_model("Kansai BNCT Medical Center BSA (NeuCure / C-BENS type), phitskit model",
                     S, self.port_z, ra, round(self.target_z - 5.0, 6), notes)
        m.validate()
        return m

    def plot(self, ax=None, **kw):
        """Section through the beam axis colored by material (see :meth:`bsa_model.plot`)."""
        return self.model().plot(ax=ax, **kw)

    def materials(self):
        """The materials and their keys for ``plot_3d(include=..., exclude=...)``
        (see :meth:`bsa_model.materials`)."""
        return self.model().materials()

    def plot_3d(self, **kw):
        """Interactive 3D cut-away view (Plotly). See :func:`phitskit.interactive.plot_bsa_3d`."""
        return self.model().plot_3d(**kw)

    def summary(self) -> str:
        return (f"Kansai BNCT BSA: {self.proton_energy:g} MeV protons, {self.proton_current_mA:g} mA, "
                f"Be {10 * self.t_target:g} mm (d = {self.target_diameter:g} cm)\n"
                f"layers Pb {self.t_pb_moderator:g} | Fe {self.t_fe:g} | Al {self.t_al:g} | "
                f"CaF2 {self.t_caf2:g} | Al {self.t_al_front:g} | Cd {self.t_cd:g} | "
                f"Pb {self.t_gamma_pb:g} | collimator {self.t_collimator:g} cm\n"
                f"collimator {self.collimator_diameter:g} cm, extension {self.collimator_extension:g} cm; "
                f"target to port {self.port_z - self.target_z:.2f} cm")

    def __repr__(self):
        return f"<kansai_bsa\n{self.summary()}>"


# --------------------------------------------------------------------------- R-0223 BSA
_AS = "design value (optimization study, Table S1)"
_AS_FIX = "fixed in the optimization study (PHITS input)"


@dataclass
class r_0223_bsa:
    """R-0223, a Bayesian-optimized beam shaping assembly.

    Its baseline layout (Ardana & Sardjono, Tri Dasa Mega 19(3), 2017) was optimized with a
    multi-fidelity Tree-structured Parzen Estimator search (Optuna) over nine dimensions
    against the five IAEA free-beam criteria; R-0223 is the best compromise design.
    30 MeV protons (5 cm radius, 1 mA) on a 0.5 cm, 6 cm radius Be target embedded in an Al
    moderator. Downstream: a second Al moderator and a LiF fast-neutron filter, both tapered
    (one cone from the moderator 1 radius down to the 5 cm aperture), a B4C thermal-neutron
    filter, a Pb gamma filter and a Bi aperture, inside a PbF2 reflector and a Pb gamma shield.
    The outside and the exit plane are vacuum. All lengths in cm; ``z = 0`` is the upstream
    face of the Be target (as in the authors' PHITS input), so the beam port is at
    ``z = var_1 + var_2 + var_3 + var_4 + var_5 + var_9``.

    The nine design variables keep the authors' names (``var_1`` ... ``var_9``); the defaults
    are design R-0223 (supplement Table S1), the only design phitskit offers.
    ``reflector_is_margin=True`` (default) reads ``var_7`` as the radial margin of the PbF2
    reflector over moderator 1 (reflector radius ``var_6 + var_7``), as the manuscript
    describes; ``False`` uses ``var_7`` as the reflector radius itself.
    """

    var_1: float = 59.68      # moderator 1 thickness (Al)
    var_2: float = 29.26      # moderator 2 thickness (Al, tapered)
    var_3: float = 7.478      # fast-neutron filter thickness (LiF, tapered)
    var_4: float = 0.1329     # thermal-neutron filter thickness (B4C)
    var_5: float = 2.962      # gamma filter thickness (Pb)
    var_6: float = 24.15      # moderator 1 radius
    var_7: float = 34.89      # reflector (PbF2) margin over the moderator 1 radius
    var_8: float = 7.598      # gamma shield (Pb) radial thickness
    var_9: float = 22.8       # gamma shield axial thickness = aperture length
    reflector_is_margin: bool = True
    target_radius: float = 6.0
    target_thickness: float = 0.5
    beamline_length: float = 35.0
    beamline_radius: float = 7.5
    beamline_bore: float = 5.0
    aperture_radius: float = 5.0
    aperture_wall: float = 0.5
    proton_energy: float = 30.0
    proton_current_mA: float = 1.0
    beam_radius: float = 5.0
    design: str = "R-0223"

    # run folders and dump files keep the name of phitskit <= 0.17, so they are still found
    RUN_NAME = "bsa_ardana_sardjono"
    REFERENCE = ("optimization study, design R-0223 (PHITS, 1e8 histories): epithermal flux 7.03e8 /cm²/s, "
                 "th/epi 0.0307, J/φ 0.671, fast dose/flux 4.93e-13, gamma dose/flux "
                 "3.97e-14 Gy cm²")

    # supplement Table S1: design variables (cm) of the optimal design. Only R-0223 is offered;
    # the other candidates of the search were dropped in 0.14.4.
    DESIGNS = {
        "R-0223": (59.68, 29.26, 7.478, 0.1329, 2.962, 24.15, 34.89, 7.598, 22.8),
    }

    _STATUS = {
        "var_1": (_AS, "moderator 1 (Al) thickness"),
        "var_2": (_AS, "moderator 2 (Al) thickness, tapered from var_6 towards the aperture"),
        "var_3": (_AS, "fast-neutron filter (LiF) thickness, tapered to the aperture radius"),
        "var_4": (_AS, "thermal-neutron filter (B4C) thickness"),
        "var_5": (_AS, "gamma filter (Pb) thickness"),
        "var_6": (_AS, "moderator 1 radius"),
        "var_7": (_AS, "PbF2 reflector: radial margin over var_6 (see reflector_is_margin)"),
        "var_8": (_AS, "Pb gamma shield radial thickness, also its thickness behind the reflector"),
        "var_9": (_AS, "Pb gamma shield axial thickness (= Bi aperture length)"),
        "reflector_is_margin": (_ASM, "manuscript: var_7 is a margin; template: set:c7[var_7]"),
        "target_radius": (_AS_FIX, "Be target radius"),
        "target_thickness": (_AS_FIX, "Be target thickness"),
        "beamline_length": (_AS_FIX, "proton beam line length upstream of the target"),
        "beamline_radius": (_AS_FIX, "outer radius of the Al beam pipe"),
        "beamline_bore": (_AS_FIX, "vacuum bore of the beam pipe"),
        "aperture_radius": (_AS_FIX, "aperture radius (10 cm diameter)"),
        "aperture_wall": (_AS_FIX, "Bi aperture wall thickness"),
        "proton_energy": (_AS_FIX, "30 MeV"),
        "proton_current_mA": (_AS_FIX, "1 mA (totfact = 6.241e15)"),
        "beam_radius": (_AS_FIX, "uniform proton disc, 5 cm radius"),
        "design": (_AS, "design label"),
    }

    def __post_init__(self):
        if self.var_6 <= max(self.aperture_radius + self.aperture_wall, self.target_radius,
                             self.beamline_radius):
            raise ValueError("var_6 (moderator 1 radius) must exceed the aperture, target and "
                             "beam-pipe radii")
        if self.reflector_radius <= self.var_6:
            raise ValueError("the reflector radius must exceed var_6")
        if min(self.var_1, self.var_2 + self.var_3, self.var_4, self.var_5, self.var_8,
               self.var_9) <= 0 or min(self.var_2, self.var_3) < 0:
            raise ValueError("thicknesses must be positive")
        if self.var_1 <= self.target_thickness:
            raise ValueError("var_1 must exceed the target thickness")
        if self.var_8 >= self.beamline_length:
            raise ValueError("var_8 must be shorter than the beam line")

    @classmethod
    def from_vars(cls, values, design="custom", **kw):
        """Build a design from its nine variables ``(var_1, ..., var_9)`` (advanced use) or
        from ``"R-0223"``."""
        if isinstance(values, str):
            if values not in cls.DESIGNS:
                raise ValueError(f"unknown design '{values}'; the only design is 'R-0223'")
            design = values
            values = cls.DESIGNS[values]
        if len(values) != 9:
            raise ValueError("nine design variables are needed")
        return cls(**{f"var_{i}": float(v) for i, v in enumerate(values, 1)}, design=design, **kw)

    # ---- derived
    @property
    def reflector_radius(self) -> float:
        return self.var_6 + self.var_7 if self.reflector_is_margin else self.var_7

    @property
    def outer_radius(self) -> float:
        return self.reflector_radius + self.var_8

    @property
    def target_z(self) -> float:
        """Upstream face of the Be target [cm]."""
        return 0.0

    @property
    def port_z(self) -> float:
        return self.var_1 + self.var_2 + self.var_3 + self.var_4 + self.var_5 + self.var_9

    def dimensions(self):
        """Every parameter with its value, unit and meaning, as a pandas DataFrame.

        The design (R-0223) is in the title of :meth:`model` and :meth:`summary`, not a row.
        """
        import pandas as pd

        rows = []
        for f in fields(self):
            if f.name == "design":
                continue
            _, src = self._STATUS.get(f.name, (_ASM, ""))
            unit = {"proton_energy": "MeV", "proton_current_mA": "mA",
                    "reflector_is_margin": "-"}.get(f.name, "cm")
            rows.append({"parameter": f.name, "value": getattr(self, f.name), "unit": unit,
                         "note": src})
        return pd.DataFrame(rows)

    def model(self) -> bsa_model:
        """The assembly as slabs and segments; the tapered parts use cone (``kz``) boundaries."""
        R, Rr = self.outer_radius, self.reflector_radius
        r6, ra = self.var_6, self.aperture_radius
        z1 = self.var_1
        z2 = z1 + self.var_2
        z3 = z2 + self.var_3
        z4 = z3 + self.var_4
        z5 = z4 + self.var_5
        z6 = z5 + self.var_9
        zr = -self.beamline_length
        S = []

        def slab(name, a, b, segs, imp=1):
            if b - a > 1e-9:
                S.append(bsa_slab(name, round(a, 6), round(b, 6), [bsa_segment(*g) for g in segs], imp))

        bore = [(self.beamline_bore, "void", "beam_line_vacuum"),
                (self.beamline_radius, "Al", "Al_beam_pipe")]
        refl = [(Rr, "PbF2", "PbF2_reflector"), (R, "Pb", "Pb_gamma_shield")]
        slab("Pb_shield_behind_the_reflector", zr, zr + self.var_8,
             bore + [(R, "Pb", "Pb_gamma_shield")])
        slab("beam_line", zr + self.var_8, 0.0, bore + refl)
        slab("Be_target", 0.0, self.target_thickness,
             [(self.target_radius, "Be", "Be_target"), (r6, "Al", "Al_moderator_1")] + refl)
        slab("moderator_1", self.target_thickness, z1, [(r6, "Al", "Al_moderator_1")] + refl, 2)
        rz2 = r6 - (r6 - ra) * self.var_2 / (self.var_2 + self.var_3)    # cone radius at z2
        slab("moderator_2", z1, z2, [(r6, "Al", "Al_moderator_2_tapered", rz2)] + refl, 4)
        slab("fast-neutron_filter", z2, z3,
             [(rz2, "LiF", "LiF_fast-neutron_filter_tapered", ra)] + refl, 8)
        slab("thermal-neutron_filter", z3, z4,
             [(ra, "B4C", "B4C_thermal-neutron_filter")] + refl, 16)
        slab("gamma_filter", z4, z5, [(ra, "Pb", "Pb_gamma_filter")] + refl, 16)
        slab("aperture", z5, z6,
             [(ra, "void", "aperture_vacuum"), (ra + self.aperture_wall, "Bi", "Bi_aperture"),
              (R, "Pb", "Pb_gamma_shield_axial")], 16)
        notes = [f"design {self.design}; var_7 read as "
                 + ("a margin over var_6" if self.reflector_is_margin else "the reflector radius"),
                 "outside and exit plane are vacuum, as in the authors' input"]
        label = self.design if self.design == "R-0223" else f"R-0223 layout ({self.design})"
        # the PHITS input title keys cached runs: kept as in <= 0.11.0
        m = bsa_model(f"{label}, phitskit model", S,
                     round(z6, 6), ra, round(zr + 0.5, 6), notes, surroundings="void",
                     input_name=f"Optimised Ardana & Sardjono BSA ({self.design}), phitskit model")
        m.validate()
        return m

    def plot(self, ax=None, **kw):
        """Section through the beam axis colored by material (see :meth:`bsa_model.plot`)."""
        return self.model().plot(ax=ax, **kw)

    def materials(self):
        """The materials and their keys for ``plot_3d(include=..., exclude=...)``
        (see :meth:`bsa_model.materials`)."""
        return self.model().materials()

    def plot_3d(self, **kw):
        """Interactive 3D cut-away view (Plotly). See :func:`phitskit.interactive.plot_bsa_3d`."""
        return self.model().plot_3d(**kw)

    def summary(self) -> str:
        return (f"R-0223 BSA, design {self.design}: {self.proton_energy:g} MeV protons, "
                f"{self.proton_current_mA:g} mA, Be {self.target_thickness:g} cm "
                f"(r = {self.target_radius:g} cm)\n"
                f"Al {self.var_1:g} (r = {self.var_6:g}) | Al cone {self.var_2:g} | "
                f"LiF cone {self.var_3:g} | B4C {self.var_4:g} | Pb {self.var_5:g} | "
                f"Bi aperture {self.var_9:g} cm (d = {2 * self.aperture_radius:g} cm)\n"
                f"PbF2 reflector to r = {self.reflector_radius:g}, Pb shield to "
                f"r = {self.outer_radius:g}; target to port {self.port_z:.2f} cm")

    def __repr__(self):
        return f"<r_0223_bsa\n{self.summary()}>"


BSA_MODELS = {"kansai": kansai_bsa, "R-0223": r_0223_bsa}


def load_bsa(name: str = "kansai", **kw):
    """One of the two BSA models by name; keyword arguments set its parameters.

    ``"kansai"`` is the :class:`kansai_bsa`; ``"R-0223"`` is the
    :class:`r_0223_bsa`, a Bayesian-optimized design. Case, spaces, ``-`` and ``_`` do not matter.
    The name of phitskit <= 0.17, ``"ardana-sardjono"``, still works for R-0223.
    """
    key = re.sub(r"[\s_&-]", "", str(name).lower())
    models = {"kansai": kansai_bsa, "ardanasardjono": r_0223_bsa, "r0223": r_0223_bsa}
    if key not in models:
        raise ValueError(f"unknown BSA '{name}'; available: 'kansai' and 'R-0223'")
    return models[key](**kw)


# --------------------------------------------------------------------------- PHITS input
def _as_model(bsa) -> tuple:
    if isinstance(bsa, bsa_model):
        return bsa, None
    return bsa.model(), bsa


def kerma_constant(material: str = "tissue") -> float:
    """``C`` of the kerma multiplier ``(C m 1 -4)`` / ``(C m -5 -6)``: Gy per (MeV barn / cm²).

    ``C = 1.602177e-10 [Gy g/MeV] * n [atoms/g] * 1e-24 [cm²/barn]`` with ``n`` the total number
    of atoms per gram of the material, because PHITS multiplies the fluence by the
    cross section and heating number per atom of the mixture.
    """
    m = BSA_MATERIALS[material]
    n = sum(f * _NA / _ATOMIC_MASS[el] for el, f in m.composition)
    return 1.602177e-10 * n * 1e-24


_VR = ("importance", "wwg", "wwg-generate", "none")


def write_bsa_input(path, bsa=None, mode="spectrum", maxcas=100000, maxbch=10,
                    variance_reduction="importance", ww_file="wwg.out", wwg_mesh=(15.0, 5.0),
                    predefined_materials=True, energy_bins=130, map_resolution=1.0,
                    map_y_halfwidth=None, title=None, dump=False, threads=1, navigate=0.0,
                    seed=None, source=None, phantom=None, depth_step=0.5, tally_radius=1.0) -> Path:
    """Write a PHITS input of the BSA with a proton beam on its target.

    Parameters
    ----------
    path : output ``.inp`` path; tally files are named after its stem.
    bsa : :class:`kansai_bsa` (default) or a :class:`bsa_model`.
    mode : ``"spectrum"`` (transport: port spectra, the five free-beam criteria and an x-z
        flux map) or ``"gshow"`` (``icntl = 7``: geometry plot only).
    maxcas, maxbch : histories per batch, number of batches.
    variance_reduction : {"importance", "wwg", "wwg-generate", "none"}
        ``"importance"``: neutron importance doubling per layer from the Fe to the port (1 to
        16, not optimized). ``"wwg-generate"``: first step of the weight-window method, adds a
        ``[T-WWG]`` tally that writes ``ww_file``. ``"wwg"``: second step, reads the
        ``[Weight Window]`` section from ``ww_file`` with ``infl:``. ``"none"``: analog.
    ww_file : str
        Weight-window file, relative to the run folder.
    wwg_mesh : (float, float)
        Approximate x and z mesh sizes [cm] of ``[T-WWG]`` (one y bin). The mesh edges are
        integers, so PHITS moves them off any coinciding geometry surface.
    predefined_materials : bool
        Use the PHITS predefined material database (``@LEAD@`` ..., PHITS >= 3.37). False
        writes the same compositions element by element (any PHITS version).
    energy_bins : int
        Logarithmic energy bins of the port spectra from 1e-10 to 40 MeV.
    map_resolution : float
        Mesh size [cm] of the x-z neutron flux map.
    map_y_halfwidth : float, optional
        Half thickness in y [cm] of the x-z map. Default: the assembly radius, so the tally box
        contains the whole assembly (the map is then the flux averaged over y).
    dump : bool
        Also write the phase space of every neutron and photon that leaves the front face of
        the assembly (``<stem>_dump.out`` and ``<stem>_dump_dmp.out``), for a restart with
        ``s-type = 17`` (see :class:`phitskit.beam_dump`).
    threads : int
        OpenMP threads (``$OMP = threads`` on the first line of the input; 1 = single thread,
        0 = all cores).
    navigate : float
        ``chwei`` of ``[T-WWG]`` (with ``"wwg-generate"``): steer the particles towards the
        beam aperture with a history counter (PHITS manual: 20 to 200). 0 = uniform windows.
    seed : float, optional
        Initial random number (``rseed``).
    source : str, optional
        Lines of the ``[Source]`` section replacing the proton beam (a dump source:
        :meth:`phitskit.beam_dump.source`).
    phantom : :class:`phitskit.tissue_cylinder`, optional
        Tissue cylinder in front of the port; the port tallies are replaced by depth tallies
        with bins of ``depth_step`` cm and radius ``tally_radius`` cm. Used by
        :func:`phitskit.write_dump_input`.

    Returns
    -------
    pathlib.Path

    Notes
    -----
    All port tallies sit in a 1 cm air disc just beyond the port, with the aperture radius:

    ========================  ==================================================================
    ``<stem>_port.out``       neutron and photon fluence spectra
    ``<stem>_groups.out``     thermal (< 0.5 eV), epithermal (0.5 eV - 10 keV), fast neutron flux
    ``<stem>_current.out``    neutron current through the aperture ([T-Cross], same groups)
    ``<stem>_dose_fast.out``  fast-neutron kerma in ICRU soft tissue, ``(C m 1 -4)``, E > 10 keV
    ``<stem>_dose_gamma.out`` photon kerma in ICRU soft tissue, ``(C m -5 -6)``
    ``<stem>_flux_xz.out``    neutron fluence map
    ========================  ==================================================================

    Units: 1/cm²/source proton and Gy/source proton. ``C`` is :func:`kerma_constant`.
    Physics: ``negs = -1`` (kerma approximation, no electron transport), ``igamma = 2``
    (EBITEM photon de-excitation), ``dmax(1) = dmax(2) = 200`` MeV (JENDL-5 proton and neutron
    data where the PHITS package has them, 9Be proton data included; models elsewhere).
    """
    model, params = _as_model(bsa if bsa is not None else kansai_bsa())
    model.validate()
    if mode not in ("spectrum", "gshow"):
        raise ValueError("mode must be 'spectrum' or 'gshow'")
    if variance_reduction is None or variance_reduction is False:
        variance_reduction = "none"
    if variance_reduction is True:
        variance_reduction = "importance"
    if variance_reduction not in _VR:
        raise ValueError(f"variance_reduction must be one of {_VR}")
    path = Path(path)
    stem = path.stem
    mats = model.materials_used()
    if mode == "spectrum":
        mats = mats + ["tissue"] + (["b10"] if phantom is not None else [])
    matno = {k: i for i, k in enumerate(mats, 1)}

    # ---- surfaces: one cz per radius, one pz per plane, one kz per tapered boundary
    radii = sorted({g.r_out for s in model.slabs for g in s.segments if not g.tapered})
    cones = []                                        # (z_lo, z_hi, r_lo, r_hi)
    for s in model.slabs:
        for g in s.segments:
            if g.tapered:
                key = (s.z_lo, s.z_hi, g.r_out, g.r_hi)
                if key not in cones:
                    cones.append(key)
    def _cone(c):
        z0, z1, r0, r1 = c
        t = abs(r1 - r0) / (z1 - z0)
        apex = z0 + r0 * (z1 - z0) / (r0 - r1)
        return round(apex, 5), round(t * t, 8), (-1 if r1 < r0 else 1)

    kz = list(dict.fromkeys(_cone(c) for c in cones))   # one surface per distinct cone
    snum_k = {c: 200 + kz.index(_cone(c)) for c in cones}   # 200, 201, ...
    planes = sorted({s.z_lo for s in model.slabs} | {s.z_hi for s in model.slabs})
    snum_r = {r: 10 + i for i, r in enumerate(radii)}           # 10, 11, ...
    snum_z = {p: 50 + i for i, p in enumerate(planes)}           # 50, 51, ...
    if len(radii) > 40 or len(planes) > 40:
        raise ValueError("too many surfaces for the numbering scheme")
    R = model.radius
    S_ENV, S_REAR, S_FRONT, S_WORLD = snum_r[R], snum_z[model.z_rear], snum_z[model.z_front], 99

    icntl = 7 if mode == "gshow" else 0
    L = [f"$OMP = {int(threads)}"] if int(threads) != 1 else []
    L += [f"[ Title ]\n{title or (model.input_name or model.name) + ' (phitskit BSA)'}\n"]
    L += ["[ Parameters ]",
          f" icntl    = {icntl:>11d}",
          f" maxcas   = {int(maxcas):>11d}",
          f" maxbch   = {int(maxbch):>11d}",
          " negs     =          -1       $ kerma approximation, no electron transport",
          " igamma   =           2       $ EBITEM photon emission from de-excitation",
          " dmax(1)  =       200.0       $ proton nuclear data (JENDL-5) up to 200 MeV where available",
          " dmax(2)  =       200.0       $ neutron nuclear data up to 200 MeV where available",
          " file(6)  =  phits.out"]
    if seed is not None:
        L.append(f" rseed    = {float(seed):.6E}")
    L.append("")
    # ---- source: proton disc in the void bore, 5 cm before the target, traveling +z
    if params is not None:
        e0, rb = params.proton_energy, params.beam_radius
    else:
        e0, rb = 30.0, 5.0
    zs = model.source_z
    if source is not None:
        L += ["[ Source ]", source, ""]
    else:
        L += ["[ Source ]",
              "   s-type =   1                $ disc (cylinder of zero length)",
              "     proj =  proton",
              f"       e0 =  {e0:.4f}           $ MeV",
              f"       r0 =  {rb:.4f}            $ beam radius [cm], uniform",
              "       x0 =  0.0",
              "       y0 =  0.0",
              f"       z0 =  {zs:.4f}          $ in the vacuum bore, off every surface",
              f"       z1 =  {zs:.4f}",
              "      dir =   1.0              $ along +z, towards the Be target",
              ""]
    L.append("[ Material ]")
    for k in mats:
        p = getattr(params, "lif_mass_fraction", 0.5)
        m = BSA_MATERIALS[k]
        if k == "LiF-polyethylene" and abs(p - 0.5) > 1e-12:
            comp, dens = _lif_pe(p)
            m = bsa_material(k, f"polyethylene + natural LiF ({100*p:g}% LiF by mass)", dens, comp,
                            None, "poly.20t", m.color)
        L += m.lines(matno[k], predefined_materials)
    L.append("")

    L.append("[ Surface ]")
    for r in radii:
        L.append(f"  {snum_r[r]:<4d} cz   {r:.5f}")
    for p in planes:
        L.append(f"  {snum_z[p]:<4d} pz   {p:.5f}")
    for i, (apex, t2, sheet) in enumerate(kz):           # sheet: the nappe holding the frustum
        L.append(f"  {200 + i:<4d} kz   {apex:.5f}  {t2:.8f}  {sheet}"
                 f"   $ cone, apex at z = {apex:g}, tan^2 = {t2:g}")
    L.append(f"  {S_WORLD:<4d} so   300.0")
    if phantom is not None:
        z0 = model.port_z + phantom.gap
        L.append(f"  95   cz   {phantom.radius:.5f}")
        L.append(f"  96   pz   {z0:.5f}")
        L.append(f"  97   pz   {z0 + phantom.length:.5f}")
    L.append("")

    def bsurf(s, lo, hi):
        """Surface number of a radial boundary of slab ``s``: cz or kz."""
        if abs(lo - hi) < 1e-12:
            return snum_r[lo]
        return snum_k[(s.z_lo, s.z_hi, lo, hi)]

    L.append("[ Cell ]")
    rows = []
    aperture_cell = None
    inner = {id(g): rin for sl in model.slabs for g, rin, _ in model.bounds(sl)}
    for n, s, g, r_in in model.cells():
        expr = f"-{bsurf(s, g.r_out, g.r_hi)}"
        a0, a1 = inner[id(g)]
        if a0 > 0:
            expr += f" {bsurf(s, a0, a1)}"
        expr += f" {snum_z[s.z_lo]} -{snum_z[s.z_hi]}"
        if g.material == "void":
            head = f"  {n:<5d}  0              "
        else:
            m = BSA_MATERIALS[g.material]
            dens = m.density
            if g.material == "LiF-polyethylene" and params is not None:
                dens = _lif_pe(getattr(params, "lif_mass_fraction", 0.5))[1]
            head = f"  {n:<5d}  {matno[g.material]:<3d} {-dens:<11.6g}"
        rows.append(f"{head} {expr:<24s} $ {s.name}: {g.name}")
        if s is model.slabs[-1] and r_in == 0.0:
            aperture_cell = n
    L += rows
    if model.surroundings == "air":
        sur = f"{matno['air']:<3d} {-BSA_MATERIALS['air'].density:<11.6g}"
    else:
        sur = f"{0:<3d} {'':<11s}"
    what = model.surroundings
    if phantom is not None:
        L.append(f"  990    {matno['tissue']:<3d} {-BSA_MATERIALS['tissue'].density:<11.6g} -95 96 -97"
                 "                  $ tissue phantom")
    hole = " (95 : -96 : 97)" if phantom is not None else ""
    L.append(f"  997    {sur} -{S_WORLD} {S_FRONT}{hole}"
             f"                  $ {what} downstream of the port")
    L.append(f"  998    {sur} -{S_WORLD} -{S_FRONT} ({S_ENV} : -{S_REAR})"
             f"      $ {what} around and behind the assembly")
    L.append(f"  999    -1                  {S_WORLD}"
             "                       $ outer void")
    L.append("")

    if mode == "spectrum" and variance_reduction == "importance":
        L += ["[ Importance ]", "  part = neutron", "  reg    imp"]
        for n, s, g, r_in in model.cells():
            L.append(f"  {n:<5d}  {s.importance:g}")
        last = model.slabs[-1].importance
        L.append(f"  997    {last:g}")
        L.append("  998    1")
        L.append("")
    if mode == "spectrum" and variance_reduction == "wwg":
        L += [f"infl:{{{ww_file}}}            $ [Weight Window] from the [T-WWG] run", ""]

    zr = model.z_rear
    zf = max(model.z_front, model.port_z) + 20.0
    nx = max(1, int(round(2 * R / map_resolution)))
    nz = max(1, int(round((zf - zr) / map_resolution)))
    yh = float(map_y_halfwidth) if map_y_halfwidth else R
    if mode == "gshow":
        L += ["[ T-Gshow ]",
              "     mesh =  xyz",
              "   x-type =    2", f"     xmin =  {-R:.4f}", f"     xmax =  {R:.4f}", f"       nx =  {nx}",
              "   y-type =    2", "     ymin =  -0.5", "     ymax =   0.5", "       ny =    1",
              "   z-type =    2", f"     zmin =  {zr:.4f}", f"     zmax =  {zf:.4f}", f"       nz =  {nz}",
              "     axis =   xz",
              f"     file =  {stem}_gshow.out",
              "   output =    2            $ region boundaries and material colours",
              "   epsout =    1", ""]
    elif phantom is not None:
        from .dump import _phantom_section

        L += _phantom_section(phantom, model.port_z, stem, depth_step, tally_radius, matno)
    else:
        ne = int(energy_bins)
        zp = model.port_z
        ra = model.port_radius
        disc = ["     mesh =  r-z",
                "   r-type =    2", "     rmin =   0.0", f"     rmax =   {ra:.4f}", "       nr =    1",
                "   z-type =    2", f"     zmin =   {zp + 0.01:.4f}", f"     zmax =   {zp + 1.01:.4f}",
                "       nz =    1"]
        groups = ["   e-type =    1", "       ne =    3",
                  f"            0.0   {THERMAL_MAX:.1E}   {EPITHERMAL_MAX:.1E}   {E_MAX:.1f}"]
        L += ["[ T-Track ]",
              "    title = Neutron and photon spectra at the beam port (free in air)"] + disc + [
              "   e-type =    3", "     emin =   1.0E-10", f"     emax =   {E_MAX:.1f}", f"       ne =  {ne}",
              "     unit =    1            $ 1/cm^2/source",
              "     axis =  eng",
              f"     file =  {stem}_port.out",
              "     part =  neutron photon",
              "   epsout =    1", ""]
        L += ["[ T-Track ]",
              "    title = Thermal, epithermal and fast neutron flux at the port"] + disc + groups + [
              "     unit =    1            $ 1/cm^2/source",
              "     axis =  eng",
              f"     file =  {stem}_groups.out",
              "     part =  neutron",
              "   epsout =    0", ""]
        L += ["[ T-Cross ]",
              "    title = Neutron current through the beam port",
              "     mesh =  reg",
              "      reg =    1",
              "   r-from    r-to    area",
              f"   {aperture_cell:<8d}  997     {math.pi * ra * ra:.6f}"] + groups + [
              "     unit =    1            $ 1/cm^2/source",
              "     axis =  eng",
              "   output =  current",
              f"     file =  {stem}_current.out",
              "     part =  neutron",
              "   epsout =    0", ""]
        tis = matno["tissue"]
        L += ["[ T-Track ]",
              "    title = Fast-neutron kerma in ICRU soft tissue (E > 10 keV)"] + disc + [
              "   e-type =    1", "       ne =    1", f"            {EPITHERMAL_MAX:.1E}   {E_MAX:.1f}",
              "     unit =    1",
              "     part =  neutron",
              "   multiplier = all",
              "     part =  neutron",
              f"     emax =  {E_MAX:.1f}",
              "      mat   mset1",
              f"      all   ( {kerma_constant('tissue'):.6e} {tis} 1 -4 )    $ total xs x heating number",
              "     axis =  eng",
              f"     file =  {stem}_dose_fast.out",
              "   epsout =    0", ""]
        L += ["[ T-Track ]",
              "    title = Photon kerma in ICRU soft tissue"] + disc + [
              "   e-type =    1", "       ne =    1", f"            0.0   {E_MAX:.1f}",
              "     unit =    1",
              "     part =  photon",
              "   multiplier = all",
              "     part =  photon",
              f"     emax =  {E_MAX:.1f}",
              "      mat   mset1",
              f"      all   ( {kerma_constant('tissue'):.6e} {tis} -5 -6 )   $ total xs x photon heating",
              "     axis =  eng",
              f"     file =  {stem}_dose_gamma.out",
              "   epsout =    0", ""]
        L += ["[ T-Track ]",
              "    title = Neutron fluence in the x-z plane (all energies)",
              "     mesh =  xyz",
              "   x-type =    2", f"     xmin =  {-R:.4f}", f"     xmax =  {R:.4f}", f"       nx =  {nx}",
              "   y-type =    2", f"     ymin =  {-yh:.4f}", f"     ymax =  {yh:.4f}", "       ny =    1",
              "   z-type =    2", f"     zmin =  {zr:.4f}", f"     zmax =  {zf:.4f}", f"       nz =  {nz}",
              "   e-type =    2", "     emin =   1.0E-10", f"     emax =   {E_MAX:.1f}", "       ne =    1",
              "     unit =    1            $ 1/cm^2/source",
              "     axis =   xz",
              f"     file =  {stem}_flux_xz.out",
              "     part =  neutron",
              "     gshow =   1",
              "   epsout =    1", ""]
        if dump:
            front = [n for n, s, g, _ in model.cells() if s is model.slabs[-1]]
            L += ["[ T-Cross ]",
                  "    title = Phase space at the exit face of the BSA (dump source, s-type = 17)",
                  "     mesh =  reg",
                  f"      reg =    {len(front)}",
                  "   r-from    r-to    area"]
            L += [f"   {n:<8d}  997     1.0" for n in front]
            L += ["   e-type =    1", "       ne =    1", f"            0.0   {E_MAX:.1f}",
                  "     unit =    1",
                  "     axis =  reg",
                  "   output =  current",
                  f"     file =  {stem}_dump.out",
                  "     part =  neutron photon",
                  "   epsout =    0",
                  f"     dump =   {len(DUMP_IDS)}            $ binary; kf x y z u v w e wt nocas nobch",
                  "            " + " ".join(str(i) for i in DUMP_IDS), ""]
        if variance_reduction == "wwg-generate" and navigate > 0:
            L += ["[ Counter ]",
                  "     counter = 1            $ particles that reach the beam aperture",
                  "     reg     in",
                  f"     {aperture_cell:<6d}   1", ""]
        if variance_reduction == "wwg-generate":
            dx, dz = wwg_mesh
            xr = math.ceil(R)
            wnx = max(1, int(round(2 * xr / dx)))
            wz0 = math.floor(model.z_rear)
            step = max(1, int(round(dz)))
            wnz = int(math.ceil((zp + 5.0 - wz0) / step))
            L += ["[ T-WWG ]",
                  "     mesh =  xyz",
                  "   x-type =    2", f"     xmin =  {-xr}", f"     xmax =  {xr}", f"       nx =  {wnx}",
                  "   y-type =    2", f"     ymin =  {-xr}", f"     ymax =  {xr}", "       ny =    1",
                  "   z-type =    2", f"     zmin =  {wz0}", f"     zmax =  {wz0 + step * wnz}",
                  f"       nz =  {wnz}",
                  "     part =  all",
                  "   e-type =    1", "       ne =    1", "            0.0   1.0E5",
                  "     axis =  wwg",
                  f"     file =  {ww_file}"]
            if navigate > 0:
                L.append(f" chwei(1) =  {float(navigate):g}")
            L.append("")
    L.append("[ End ]")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path


# --------------------------------------------------------------------------- results
def _bin_fraction(lo, hi, a, b):
    """Fraction of each log-uniform bin [lo, hi] that lies in [a, b] (lethargy weighted)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    la, lb = np.log(max(a, 1e-300)), np.log(b) if np.isfinite(b) else np.inf
    llo, lhi = np.log(lo), np.log(hi)
    ov = np.clip(np.minimum(lhi, lb) - np.maximum(llo, la), 0, None)
    return ov / (lhi - llo)


def read_port_spectrum(path) -> dict:
    """Read ``<stem>_port.out`` -> ``{"e_lo", "e_hi", "neutron", "neutron_err", "photon",
    "photon_err"}`` (fluence per energy bin per source proton, 1/cm²)."""
    from .tally import read_tally

    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no spectrum table (PHITS stopped early?)")
    tab = t.tables[0]
    out = {"e_lo": tab.lower, "e_hi": tab.upper}
    for tb in t.tables:
        for part in ("neutron", "photon"):
            if part in out:
                continue
            if part in tb.columns:                       # samepage = part (one page, two columns)
                out[part], out[part + "_err"] = tb[part], tb.error(part)
            elif str(tb.page.get("part", "")).lower() == part:   # one page per particle
                out[part], out[part + "_err"] = tb.value(), tb.error()
    if "neutron" not in out:
        out["neutron"], out["neutron_err"] = tab.value(), tab.error()
    return out


def _read_rows(path):
    """``(values, rel_errors)`` of the first table of a 1D tally (first data column)."""
    from .tally import read_tally

    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no table (PHITS stopped early?)")
    tab = t.tables[0]
    return tab.value(), tab.error()


def read_beam_quantities(folder, stem="run") -> dict:
    """Read the criterion tallies of a BSA run -> ``{name: (value, rel_err)}`` per source proton.

    Names: ``phi_th``, ``phi_epi``, ``phi_fast`` [1/cm²], ``J_th``, ``J_epi``, ``J_fast``
    [1/cm²], ``D_fast``, ``D_gamma`` [Gy].
    """
    folder = Path(folder)
    out = {}
    v, e = _read_rows(folder / f"{stem}_groups.out")
    for k, name in enumerate(("phi_th", "phi_epi", "phi_fast")):
        out[name] = (float(v[k]), float(e[k]))
    v, e = _read_rows(folder / f"{stem}_current.out")
    for k, name in enumerate(("J_th", "J_epi", "J_fast")):
        out[name] = (float(v[k]), float(e[k]))
    v, e = _read_rows(folder / f"{stem}_dose_fast.out")
    out["D_fast"] = (float(v[0]), float(e[0]))
    v, e = _read_rows(folder / f"{stem}_dose_gamma.out")
    out["D_gamma"] = (float(v[0]), float(e[0]))
    return out


def _ratio(a, b):
    """(A/B, relative error) for independent tallies (r = sqrt(rA^2 + rB^2)). The error is
    ``nan`` when A is 0: nothing was counted, so its statistical error is unknown."""
    (va, ra), (vb, rb) = a, b
    if vb == 0:
        return float("nan"), float("nan")
    if va == 0:
        return 0.0, float("nan")
    return va / vb, math.sqrt(ra ** 2 + rb ** 2)


@dataclass
class bsa_result:
    """Port spectra and free-beam quantities of a BSA run.

    ``neutron`` and ``photon`` are fluences per energy bin per source proton [1/cm²], averaged
    over the collimator aperture just beyond the port. ``quantities`` holds the criterion
    tallies (:func:`read_beam_quantities`). Fluxes at the nominal current are
    ``value * PROTONS_PER_MA * current_mA`` [1/cm²/s].
    """

    e_lo: np.ndarray
    e_hi: np.ndarray
    neutron: np.ndarray
    neutron_err: np.ndarray
    photon: np.ndarray | None = None
    photon_err: np.ndarray | None = None
    current_mA: float = 1.0
    histories: int = 0
    cached: bool = False
    folder: Path | None = None
    input_file: Path | None = None
    bsa: object = None
    quantities: dict | None = None
    variance_reduction: str = "importance"

    @property
    def e_mid(self):
        return np.sqrt(self.e_lo * self.e_hi)

    def flux(self, emin=0.0, emax=np.inf, particle="neutron", per_mA=True) -> tuple:
        """Integrated flux in ``[emin, emax]`` MeV from the spectrum, and its relative error.

        Bins cut by a limit are split assuming a constant flux per unit lethargy.
        Units: 1/cm²/s at ``current_mA`` (``per_mA=True``) or 1/cm²/source proton.
        """
        v = getattr(self, particle)
        e = getattr(self, particle + "_err")
        f = _bin_fraction(self.e_lo, self.e_hi, emin, emax)
        val = float((v * f).sum())
        var = float(((v * f * e) ** 2).sum())
        rel = math.sqrt(var) / val if val > 0 else float("nan")
        scale = PROTONS_PER_MA * self.current_mA if per_mA else 1.0
        return val * scale, rel

    @property
    def components(self) -> dict:
        """Thermal (< 0.5 eV), epithermal (0.5 eV - 10 keV) and fast (> 10 keV) neutron flux
        and the photon flux [1/cm²/s] from the spectrum, with their flux ratios."""
        th = self.flux(0, THERMAL_MAX)[0]
        ep = self.flux(THERMAL_MAX, EPITHERMAL_MAX)[0]
        fa = self.flux(EPITHERMAL_MAX)[0]
        ph = self.flux(particle="photon")[0] if self.photon is not None else float("nan")
        return {"thermal": th, "epithermal": ep, "fast": fa, "photon": ph,
                "thermal/epithermal": th / ep if ep else float("nan"),
                "fast/epithermal": fa / ep if ep else float("nan")}

    def beam_quality(self) -> dict:
        """The five free-beam criteria ``{name: (value, rel_err)}``.

        ``phi_epi`` [1/cm²/s at ``current_mA``], ``th_epi`` (thermal / epithermal flux),
        ``J_phi`` (epithermal current / flux), ``Df_phi`` and ``Dg_phi`` (fast-neutron and
        photon kerma in ICRU tissue per epithermal fluence, Gy cm²). Ratio errors assume
        independent tallies.
        """
        if not self.quantities:
            raise ValueError("this run has no criterion tallies (re-run with simulate_bsa)")
        q = self.quantities
        scale = PROTONS_PER_MA * self.current_mA
        return {"phi_epi": (q["phi_epi"][0] * scale, q["phi_epi"][1]),
                "th_epi": _ratio(q["phi_th"], q["phi_epi"]),
                "J_phi": _ratio(q["J_epi"], q["phi_epi"]),
                "Df_phi": _ratio(q["D_fast"], q["phi_epi"]),
                "Dg_phi": _ratio(q["D_gamma"], q["phi_epi"])}

    def criteria(self, limits="iaea2023", k: float = 2.0):
        """Table of the five criteria against ``limits`` (``"iaea2023"``, ``"tecdoc1223"`` or a
        dict like :data:`BEAM_LIMITS` entries).

        Columns: the criterion, its ``symbol``, the ``value`` and its relative error in %, the
        ``limit``, ``adjusted`` and ``pass``. ``pass`` compares ``value`` with the limit.
        ``adjusted`` is the value moved by ``k`` standard uncertainties towards failing
        (value - k σ for a minimum, value + k σ for a maximum): if it also meets the limit,
        the statistical error of the run does not put the result in doubt.

        ``pass`` is ``"undetermined"`` when a quantity is exactly 0 or not a number: the run
        counted nothing for it, so it needs more histories.
        """
        import pandas as pd

        lim = BEAM_LIMITS[limits] if isinstance(limits, str) else limits
        rows = []
        for name, (v, r) in self.beam_quality().items():
            sense, L = lim[name]
            counted = bool(np.isfinite(v) and v != 0)
            sig = abs(v) * r if counted and np.isfinite(r) else float("nan")
            label, symbol = _CRITERIA[name]
            rows.append({"criterion": label, "symbol": symbol, "value": v, "rel_err_%": 100 * r,
                         "limit": f"{'≥' if sense == 'min' else '≤'} {L:g}",
                         "adjusted": v - k * sig if sense == "min" else v + k * sig,
                         "pass": (bool(v >= L if sense == "min" else v <= L) if counted
                                  else "undetermined")})
        return pd.DataFrame(rows)

    def summary(self) -> str:
        lines = [f"BSA port, {self.histories:,} protons, variance reduction: {self.variance_reduction}"
                 + (" (loaded)" if self.cached else "")]
        if self.quantities:
            bq = self.beam_quality()
            f = lambda k: (f"{bq[k][0]:.3e} ({100 * bq[k][1]:.1f} %)" if bq[k][0]
                           else "0 (nothing counted)")
            lines += [f"epithermal flux φ_epi {f('phi_epi')} /cm²/s at {self.current_mA:g} mA",
                      f"thermal/epithermal {f('th_epi')}   J/φ {f('J_phi')}",
                      f"fast dose/flux {f('Df_phi')} Gy cm²   gamma dose/flux {f('Dg_phi')} Gy cm²"]
            ref = getattr(self.bsa, "REFERENCE", None)
            if ref:
                lines.append(f"reference: {ref}")
            c = self.criteria()
            failed = [s for s, p in zip(c["symbol"], c["pass"]) if p is False]
            unknown = [s for s, p in zip(c["symbol"], c["pass"]) if p == "undetermined"]
            text = [f"not met: {', '.join(failed)}"] if failed else []
            if unknown:
                text.append(f"undetermined (nothing counted): {', '.join(unknown)}")
            lines.append("IAEA 2023 limits: " + ("; ".join(text) or "all met"))
        else:
            c = self.components
            lines.append(f"epithermal flux {c['epithermal']:.3e} /cm²/s at {self.current_mA:g} mA")
        if self.folder is not None:
            lines.append(f"run folder: {self.folder}")
        return "\n".join(lines)

    def __repr__(self):
        return f"<bsa_result\n{self.summary()}>"

    def to_dataframe(self):
        import pandas as pd

        df = pd.DataFrame({"e_lower_MeV": self.e_lo, "e_upper_MeV": self.e_hi,
                           "neutron_per_cm2_per_proton": self.neutron, "neutron_rel_err_%": 100 * self.neutron_err})
        if self.photon is not None:
            df["photon_per_cm2_per_proton"] = self.photon
            df["photon_rel_err_%"] = 100 * self.photon_err
        return df

    def read_dump(self):
        """The phase space stored by ``simulate_bsa(..., dump=True)`` as a
        :class:`phitskit.beam_dump`."""
        from .dump import beam_dump

        f = Path(self.folder) / "run_dump.out"
        if not f.exists():
            raise FileNotFoundError(f"{f} not found: run simulate_bsa(..., dump=True)")
        return beam_dump.read_phits(f, self.bsa)

    def plot_spectrum(self, ax=None, lethargy=True, photon=False, per_mA=True, title=False,
                      label=None):
        """Neutron spectrum (blue) at the port, per unit lethargy (E dφ/dE) by default;
        ``photon=True`` adds the photons (red). A second spectrum drawn on the same ``ax`` gets
        another line style and shade, and the legend then names the beams (``label``, default the
        BSA name). ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or
        your own text."""
        import matplotlib.pyplot as plt

        from .plotting import _spectrum_legend

        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.2))
        scale = PROTONS_PER_MA * self.current_mA if per_mA else 1.0
        parts = ["neutron"] + (["photon"] if photon and self.photon is not None else [])
        curves = []
        for part in parts:
            v = getattr(self, part) * scale
            y = v / np.log(self.e_hi / self.e_lo) if lethargy else v / (self.e_hi - self.e_lo)
            edges = np.r_[self.e_lo, self.e_hi[-1]]
            curves.append((part, ax.stairs(y, edges)))
        for e in (THERMAL_MAX, EPITHERMAL_MAX):
            ax.axvline(e, color="0.6", ls=":", lw=0.8)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("Energy (MeV)")
        unit = "/cm²/s" if per_mA else "cm⁻² per proton"
        ax.set_ylabel(("Flux per lethargy" if lethargy else "Flux per MeV") + f" ({unit})")
        from .dump import _BSA_LABEL

        run_name = getattr(self.bsa, "RUN_NAME", None)
        name = label or _BSA_LABEL.get(run_name) or getattr(self.bsa, "name", None) or "BSA"
        _spectrum_legend(ax, [(name, curves)], title, frameon=False)
        return ax


def simulate_bsa(bsa=None, histories: int = 10_000_000,
                 batches: int | None = None, folder=None,
                 name: str | None = None, rerun: bool = False, variance_reduction: str = "wwg",
                 wwg_histories: int | None = None, wwg_batches: int = 20,
                 predefined_materials: bool = True, phits_path=None, timeout=None,
                 verbose: bool = True, dump: bool = False, threads: int | None = None,
                 navigate: float = 0.0, seed: float | None = None) -> bsa_result:
    """Write the BSA input, run PHITS and read the port spectra and criteria, in one call.

    Parameters
    ----------
    bsa : :class:`kansai_bsa` (default) or a :class:`bsa_model`.
    histories : source protons of the production run.
    batches : int, optional
        Batches of the production run. PHITS reports its progress, and rewrites the tallies,
        only at the end of a batch. Default: 10,000 protons or more per batch, 10 to 100
        batches (100 for the default ``histories``). A finished run made with the earlier
        default of 10 batches is still loaded.
    variance_reduction : {"wwg", "importance", "none"}
        ``"wwg"`` (default) runs PHITS twice: first with ``[T-WWG]`` (``wwg_histories``
        protons in ``wwg_batches`` short batches; PHITS stops early once the windows are
        stable) to generate the ``[Weight Window]``, then the production run reads it.
        ``"importance"`` uses the fixed importances of :meth:`bsa_model.table`.
    wwg_histories : int, optional
        Protons of the weight-window generation run (default ``histories / 10``).
    dump : bool
        Also store every neutron and photon leaving the exit face; read them with
        :meth:`bsa_result.read_dump` and restart them with :func:`phitskit.simulate_dump`.
    threads : int
        OpenMP threads of PHITS. None (default): all logical cores but two
        (:func:`phitskit.default_threads`; ``PHITSKIT_THREADS`` overrides it); 0 = all cores;
        1 = single thread.
    navigate : float
        Steer the weight windows towards the aperture (``chwei`` of ``[T-WWG]``, see
        :func:`write_bsa_input`); 0 = uniform.
    seed : float, optional
        Initial random number; give each run its own to merge their dumps.
    folder, name, rerun : run folder (default ``phitskit_runs/<name>_<id>``); finished runs
        with the same input are reused unless ``rerun``.

    Returns
    -------
    bsa_result
        ``summary()``, ``beam_quality()``, ``criteria(limits, k)``, ``plot_spectrum()``.

    Raises
    ------
    phitskit.phits_run_error
        If PHITS finishes without the expected outputs (the message quotes ``phits.out``).
    """
    from .phits_io import resolve_threads, run_phits, say
    from .simulate import DEFAULT_RUN_DIR, phits_run_error, _tail
    import shutil
    import tempfile

    threads = resolve_threads(threads)
    if variance_reduction not in ("wwg", "importance", "none"):
        raise ValueError("variance_reduction must be 'wwg', 'importance' or 'none'")
    bsa = bsa if bsa is not None else kansai_bsa()
    wwg_batches = max(2, int(wwg_batches))
    wwg_hist = int(wwg_histories or max(int(histories) // 10, wwg_batches))
    wwg_cas = int(math.ceil(wwg_hist / wwg_batches))
    stem = "run"

    def plan(n):
        """``(protons per batch, input, weight-window input, run folder)`` for ``n`` batches."""
        cas = int(math.ceil(int(histories) / n))
        with tempfile.TemporaryDirectory() as td:
            text = write_bsa_input(Path(td) / f"{stem}.inp", bsa, maxcas=cas, maxbch=n,
                                   variance_reduction=variance_reduction, dump=dump,
                                   threads=threads, seed=seed,
                                   predefined_materials=predefined_materials).read_text()
            gen = None
            if variance_reduction == "wwg":
                gen = write_bsa_input(Path(td) / f"{stem}.inp", bsa, maxcas=wwg_cas,
                                      maxbch=wwg_batches, variance_reduction="wwg-generate",
                                      threads=threads, navigate=navigate, seed=seed,
                                      predefined_materials=predefined_materials).read_text()
        run_id = hashlib.sha1((text + (gen or "")).encode()).hexdigest()[:6]
        name_ = name or getattr(bsa, "RUN_NAME", "bsa")
        return cas, text, gen, (Path(folder) if folder is not None
                                else DEFAULT_RUN_DIR / f"{name_}_{run_id}")

    def finished(text, run_dir):
        inp = run_dir / f"{stem}.inp"
        return ((run_dir / "phitskit_run.json").exists() and inp.exists()
                and inp.read_text() == text
                and (variance_reduction != "wwg" or (run_dir / "wwg.out").exists()))

    auto = batches is None
    batches = min(100, max(10, int(histories) // 10_000)) if auto else max(1, int(batches))
    maxcas, text, gen_text, run_dir = plan(batches)
    if auto and batches != 10 and not rerun and not finished(text, run_dir):
        old = plan(10)                           # the default of phitskit <= 0.15.0
        if finished(old[1], old[3]):
            batches, (maxcas, text, gen_text, run_dir) = 10, old
    inp = run_dir / f"{stem}.inp"
    done = run_dir / "phitskit_run.json"
    cur = getattr(bsa, "proton_current_mA", 1.0)

    def fail(e, where, proc=None):
        msg = f"{e}\n\nLast lines of {where / 'phits.out'}:\n{_tail(where / 'phits.out')}"
        if proc is not None:
            out = ((getattr(proc, "stdout", "") or "") + (getattr(proc, "stderr", "") or "")).strip()
            msg += f"\n\nPHITS console output (end):\n{out[-2000:]}"
        return phits_run_error(msg)

    def load(cached, proc=None):
        try:
            sp = read_port_spectrum(run_dir / f"{stem}_port.out")
            q = read_beam_quantities(run_dir, stem)
        except (FileNotFoundError, ValueError) as e:
            raise fail(e, run_dir, proc) from None
        return bsa_result(sp["e_lo"], sp["e_hi"], sp["neutron"], sp["neutron_err"], sp.get("photon"),
                         sp.get("photon_err"), cur, maxcas * batches, cached, run_dir, inp, bsa, q,
                         variance_reduction)

    if not rerun and finished(text, run_dir):
        if verbose:
            print(f"Loading the finished run in {run_dir} (rerun=True to run PHITS again).")
        return load(True)
    run_dir.mkdir(parents=True, exist_ok=True)
    if done.exists():
        done.unlink()
    for old in run_dir.glob(f"{stem}_*.out"):
        old.unlink()
    t0 = time.time()
    if variance_reduction == "wwg":
        gen_dir = run_dir / "wwg_generation"
        gen_dir.mkdir(exist_ok=True)
        (gen_dir / f"{stem}.inp").write_text(gen_text)
        for old in list(gen_dir.glob("*.out")):
            old.unlink()
        if verbose:
            print(f"Step 1/2: running the WWG generator (a short PHITS run that makes the weight "
                  f"windows for the main run, {wwg_cas * wwg_batches:,} protons max) in "
                  f"{gen_dir} ...", flush=True)
        proc = run_phits(gen_dir / f"{stem}.inp", phits_path=phits_path, timeout=timeout,
                         label="BSA step 1/2, WWG generator")
        ww = gen_dir / "wwg.out"
        if not ww.exists() or "weight" not in ww.read_text(errors="replace").lower():
            raise fail("the [T-WWG] run wrote no [Weight Window] (wwg.out)", gen_dir, proc)
        shutil.copyfile(ww, run_dir / "wwg.out")
    inp.write_text(text)
    step = "step 2/2, " if variance_reduction == "wwg" else ""
    if verbose:
        print(f"{'Step 2/2: ' if step else ''}Running PHITS: BSA, {maxcas * batches:,} protons, in {run_dir} ...", flush=True)
    proc = run_phits(inp, phits_path=phits_path, timeout=timeout, label=f"BSA {step}main run")
    dt = time.time() - t0
    res = load(False, proc)
    done.write_text(json.dumps({"seconds": round(dt, 1), "histories": maxcas * batches,
                                "variance_reduction": variance_reduction,
                                "finished": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1))
    if verbose:
        say(f"Done in {dt:.0f} s.\n{res.summary()}")
    return res


# CamelCase names of phitskit < 0.16, kept as aliases
BSAMaterial = bsa_material
Segment = bsa_segment
Slab = bsa_slab
BSAModel = bsa_model
KansaiBSA = kansai_bsa
ardana_sardjono_bsa = r_0223_bsa      # the name of phitskit <= 0.17
ArdanaSardjonoBSA = r_0223_bsa
BSAResult = bsa_result
