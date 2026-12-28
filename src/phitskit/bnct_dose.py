"""BNCT dosimetry in any phitskit phantom, with a spherical tumor and its target volumes.

A beam from either beam shaping assembly (BSA: Kansai or R-0223)
irradiates an MRCP (ICRP 145), ICRP 110 voxel or ORNL stylized phantom. PHITS scores the absorbed
dose of every organ and, around an optional spherical tumor, a fine dose mesh, split into the
BNCT dose components. They are weighted with RBE and CBE factors for a boron uptake protocol
afterwards, without running PHITS again.

>>> import phitskit as pk
>>> ph = pk.load_mrcp("AF")                      # or pk.load_voxel("AM"), pk.load_ornl("AMALE")
>>> tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
>>> res = pk.simulate_bnct(pk.load_bsa("R-0223"), ph, direction="-z", tumor=tum)
>>> proto = pk.bnct_protocol()                    # 25 ppm blood, tumor/blood 3.5, ...
>>> res.target_table(proto)                      # GTV/CTV/PTV mean, D90, ... (Gy-Eq/min)
>>> t = res.prescription_time(20.0, proto, "GTV", "D90")    # minutes for D90 = 20 Gy-Eq
>>> res.table(proto, minutes=t)                  # organ doses for that irradiation
>>> res.plot_dvh(proto, minutes=t); res.plot_map("weighted", proto, tumor=True)

The beam
--------
``beam`` of :func:`simulate_bnct` can be

* a **dump** (phase-space) source at the exit face of the BSA: any object with a
  ``source(path, position=, direction=)`` method that writes the PHITS dump files and returns the
  ``[Source]`` lines, such as ``phitskit.beam_dump``, or the path of a saved dump (``.npz``). This
  is the accurate option: the angular, spatial and energy distributions of every neutron and
  photon are kept, and tallies are per source proton.
* a :class:`phitskit.bsa_result` (a finished :func:`phitskit.simulate_bsa` run): its port
  neutron and photon spectra become a **parallel disc beam** of the aperture radius.
* a BSA model (:func:`phitskit.load_bsa`): :func:`phitskit.simulate_bsa` is run (or loaded)
  first, then its spectra are used as above.

The parallel-beam fallback ignores the divergence of the real beam (``J/phi`` is about 0.7 to
0.8, not 1) and the neutrons scattered back by the collimator, so it overestimates the depth
penetration; use it for set-up and relative comparisons, and a dump for numbers.

Physics
-------
``[T-Deposit]`` with the ``mother`` parameter (PHITS >= 3.35, as in the PHITS BNCT
recommendation of 2025) and the kerma approximation (``negs = -1``, no electron transport):

=============  =================================================================================
``boron``      neutron kerma of B, i.e. 10B(n,alpha)7Li, **per ppm of 10B**
``nitrogen``   neutron kerma of N, mostly 14N(n,p)14C from thermal neutrons
``hydrogen``   neutron kerma of H, mostly recoil protons from fast and epithermal neutrons
``other``      neutron kerma of every other nucleus (O, C, P, Ca ...), weighted like hydrogen
``photon``     photon kerma (beam photons and capture gamma rays, mostly 1H(n,gamma) 2.2 MeV)
=============  =================================================================================

``other`` is nearly negligible and BNCT studies usually leave it out, so the doses do not count
it unless ``include_other=True`` (:func:`simulate_bnct`, or ``res.include_other = True`` on a
finished result). PHITS scores it in every run, so changing the option needs no new run.

The organ materials of the phantom get a uniform reference 10B concentration
(``boron_ref_ppm``, 1 ppm by default, too little to perturb the neutron field); the boron dose of
each organ is then scaled to the concentration of the protocol. One transport run serves any
concentration, tumor-to-blood ratio and CBE, but the neutrons that the real boron would absorb
stay in the field. That is ``boron_method="scaled"``. The default, ``"explicit"``, puts the real
concentrations of ``protocol`` in the organs and the tumor instead (:mod:`phitskit.boron`).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import warnings
import numpy as np

from .boron import BORON_METHODS, boron_loading
from ._compat import deprecate_fields, deprecated_class, renamed_kwargs
from .naming import display_label, label_key

__all__ = ["BNCT_COMPONENTS", "bnct_protocol", "bnct_dose_result", "tumor_sphere", "TumourSphere", "aim_beam",
           "beam_direction", "beam_angles",
           "organ_centroid", "bnct_source", "spectrum_source", "write_bnct_input",
           "write_bnct_mrcp_input", "read_bnct_doses", "simulate_bnct", "simulate_bnct_mrcp"]

PROTONS_PER_MA = 6.241509074e15

# component -> (particle, mother lines or None, label)
BNCT_COMPONENTS = {
    "boron": ("neutron", ["1", "B"], "boron, 10B(n,α)7Li"),
    "nitrogen": ("neutron", ["1", "N"], "nitrogen, 14N(n,p)14C"),
    "hydrogen": ("neutron", ["1", "H"], "hydrogen, recoil protons"),
    "other": ("neutron", ["-3", "B N H"], "other nuclei (O, C, ...)"),
    "photon": ("photon", None, "photons"),
}
# fixed categorical order (validated default palette, slots 1-5)
COMPONENT_COLORS = {"boron": "#257de0", "nitrogen": "#f47230", "hydrogen": "#00b894",
                    "other": "#f2a600", "photon": "#ee7fac"}
_TITLE_TAG = "(phitskit BNCT dose)"


# --------------------------------------------------------------------------- protocol
def _match(table: dict, organ, default):
    """Value for ``organ`` from ``table`` keyed by organ ID, organ name, a part of the name, or
    tissue group (in that order of priority)."""
    if not table:
        return default
    keys = {(label_key(k) if isinstance(k, str) else k): v for k, v in table.items()}
    if organ.id in keys:
        return keys[organ.id]
    name = label_key(organ.name)
    if name in keys:
        return keys[name]
    parts = [(k, v) for k, v in keys.items() if isinstance(k, str) and k in name
             and k != label_key(organ.group)]
    if parts:
        return max(parts, key=lambda kv: len(kv[0]))[1]       # the longest (most specific) part
    return keys.get(label_key(organ.group), default)


@dataclass
class bnct_protocol:
    """Boron uptake and biological weighting of a BNCT treatment.

    The defaults are common values for **BPA** (boronophenylalanine) in head-and-neck and brain
    BNCT (Coderre and Morris, Radiat. Res. 151 (1999) 1): 25 ppm in blood, tumor-to-blood 3.5,
    CBE 1.3 for normal tissue (2.5 skin, 4.9 mucosa) and 3.8 for tumor, RBE 3.2 for the
    nitrogen and fast-neutron (hydrogen) doses and 1.0 for photons. Every value is a field you
    can change, e.g. ``bnct_protocol(blood_ppm=20, tumor_to_blood=4.0, rbe_hydrogen=2.5)``.

    Parameters
    ----------
    blood_ppm : float
        10B concentration in blood [ppm = microgram/g].
    tissue_to_blood : dict
        Tissue-to-blood concentration ratios. Keys: organ ID, organ name (``"skin_head"``), a
        part of the name (``"mucosa"``) or a tissue group (``"brain/CNS"``). Other organs use
        ``default_ratio``.
    cbe : dict
        Compound biological effectiveness of the boron dose, keyed the same way; other organs
        use ``default_cbe``.
    rbe_hydrogen, rbe_nitrogen, rbe_photon : float
        RBE of the hydrogen (and, if counted, ``other``) neutron dose, the nitrogen dose and the photon dose.
        3.2 by default; the PHITS BNCT sample uses 2.5.
    tumor_to_blood, cbe_tumor : float
        Boron ratio and CBE of the tumor (BPA: 3.5 and 3.8).
    """

    name: str = "BPA"
    blood_ppm: float = 25.0
    tissue_to_blood: dict = field(default_factory=lambda: {"skin": 1.5})
    default_ratio: float = 1.0
    cbe: dict = field(default_factory=lambda: {"skin": 2.5, "mucosa": 4.9})
    default_cbe: float = 1.3
    rbe_hydrogen: float = 3.2
    rbe_nitrogen: float = 3.2
    rbe_photon: float = 1.0
    tumor_to_blood: float = 3.5
    cbe_tumor: float = 3.8

    def __post_init__(self):
        if self.blood_ppm < 0:
            raise ValueError("blood_ppm must not be negative")

    def ppm(self, organ) -> float:
        """10B concentration [ppm] of an :class:`phitskit.organ`."""
        return self.blood_ppm * _match(self.tissue_to_blood, organ, self.default_ratio)

    def cbe_for(self, organ) -> float:
        return _match(self.cbe, organ, self.default_cbe)

    @renamed_kwargs(tumour="tumor")
    def factors(self, organ=None, tumor: bool = False) -> dict:
        """Multipliers of each component's absorbed dose (boron per ppm) for one organ, so that
        ``sum(factor * dose)`` is the weighted dose in Gy-Eq. ``organ=None`` uses the defaults."""
        if tumor:
            boron = self.cbe_tumor * self.tumor_to_blood * self.blood_ppm
        elif organ is None:
            boron = self.default_cbe * self.default_ratio * self.blood_ppm
        else:
            boron = self.cbe_for(organ) * self.ppm(organ)
        return {"boron": boron, "nitrogen": self.rbe_nitrogen, "hydrogen": self.rbe_hydrogen,
                "other": self.rbe_hydrogen, "photon": self.rbe_photon}

    def isoe_label(self, tumor: bool = False, organ=None) -> str:
        """The unit of the weighted dose with its weighting factors, as the IAEA (2023, section
        12.6.1) asks them to be reported, e.g. ``"Gy (IsoE; RBE_H = 3.2, RBE_N = 3.2,
        RBE_gamma = 1, CBE = 3.8)"``. ``tumor=True`` gives the tumor CBE, ``organ`` that
        organ's CBE, otherwise the default normal-tissue CBE."""
        cbe = (self.cbe_tumor if tumor else
               self.cbe_for(organ) if organ is not None else self.default_cbe)
        return (f"Gy (IsoE; RBE_H = {self.rbe_hydrogen:g}, RBE_N = {self.rbe_nitrogen:g}, "
                f"RBE_gamma = {self.rbe_photon:g}, CBE = {cbe:g})")

    def describe(self) -> str:
        """The boron uptake model and the weighting factors in a few lines (for reports)."""
        def items(d):
            return ", ".join(f"{k} {v:g}" for k, v in d.items()) or "none"
        return "\n".join([
            f"Boron carrier {self.name}: {self.blood_ppm:g} ppm 10B in blood; tumor-to-blood "
            f"{self.tumor_to_blood:g} ({self.tumor_to_blood * self.blood_ppm:g} ppm); "
            f"tissue-to-blood {self.default_ratio:g} (exceptions: "
            f"{items(self.tissue_to_blood)}).",
            f"CBE: tumor {self.cbe_tumor:g}, normal tissue {self.default_cbe:g} (exceptions: "
            f"{items(self.cbe)}).",
            f"RBE: hydrogen (fast neutrons) {self.rbe_hydrogen:g}, nitrogen "
            f"{self.rbe_nitrogen:g}, photons {self.rbe_photon:g}.",
            "Weighted dose = sum of the absorbed dose components times these factors (fixed "
            "RBE/CBE model), in Gy (IsoE) (also written Gy-Eq).",
        ])


deprecate_fields(bnct_protocol, tumour_to_blood="tumor_to_blood", cbe_tumour="cbe_tumor")


# --------------------------------------------------------------------------- geometry helpers
def _direction(direction) -> np.ndarray:
    if isinstance(direction, str):
        d = direction.strip().lower()
        axis = {"x": 0, "y": 1, "z": 2}
        if d.lstrip("+-") not in axis:
            raise ValueError("direction must be '+x', '-x', '+y', '-y', '+z', '-z' or a vector")
        v = np.zeros(3)
        v[axis[d.lstrip("+-")]] = -1.0 if d.startswith("-") else 1.0
        return v
    v = np.asarray(direction, float)
    if v.shape != (3,) or not np.linalg.norm(v) > 0:
        raise ValueError("direction must be a non-zero vector of three numbers")
    return v / np.linalg.norm(v)


def beam_direction(angle: float = 0.0, tilt: float = 0.0) -> np.ndarray:
    """Unit beam direction from a beam angle and a tilt, in degrees.

    All phitskit phantoms (MRCP, ICRP 110 voxel, ORNL) share the ICRP axes: +x towards the
    phantom's left, +y towards its back (posterior) and +z towards the head.

    Parameters
    ----------
    angle : where the beam comes from, around the body's long axis (z), like a gantry angle:
        0 = from the front (anterior, the beam travels along +y), 90 = from the phantom's left
        (travels along -x), 180 = from the back (travels along -y), 270 = from the phantom's
        right (travels along +x). Any value works, e.g. 30 or -45.
    tilt : how far the beam source is raised towards the head, out of the axial plane:
        0 = in the axial plane, 90 = from above the head (vertex, travels along -z), negative
        values come from below.

    Returns
    -------
    numpy.ndarray
        The unit vector ``(u, v, w)`` the beam travels along, for ``direction=`` of
        :func:`simulate_bnct` and :func:`aim_beam` (or give ``angle=``/``tilt=`` there).

    Examples
    --------
    >>> pk.beam_direction(0)        # anterior beam:  [0, 1, 0]
    >>> pk.beam_direction(90)       # left lateral:   [-1, 0, 0]
    >>> pk.beam_direction(45, 20)   # oblique, raised 20 degrees towards the head
    """
    a, t = math.radians(float(angle)), math.radians(float(tilt))
    v = np.array([-math.cos(t) * math.sin(a), math.cos(t) * math.cos(a), -math.sin(t)])
    return np.round(v, 12) + 0.0


def beam_angles(direction) -> tuple[float, float]:
    """``(angle, tilt)`` in degrees of a beam direction (``"+x"`` ... or a vector); the inverse
    of :func:`beam_direction`. The angle is in ``[0, 360)``; a beam along z has angle 0."""
    v = _direction(direction)
    tilt = round(math.degrees(math.asin(max(-1.0, min(1.0, -v[2])))), 9) + 0.0
    if math.hypot(v[0], v[1]) < 1e-12:
        return 0.0, tilt
    angle = round(math.degrees(math.atan2(-v[0], v[1])) % 360.0, 9) % 360.0
    return angle + 0.0, tilt


def _resolve_direction(direction, angle=None, tilt=None):
    """``direction``, or the vector of ``angle``/``tilt`` when either is given."""
    if angle is None and tilt is None:
        return direction
    return beam_direction(angle or 0.0, tilt or 0.0)


def _rotation(direction) -> np.ndarray:
    """Rotation matrix that turns +z into ``direction``."""
    v = _direction(direction)
    c = v[2]
    if c > 1 - 1e-14:
        return np.eye(3)
    if c < -1 + 1e-14:
        return np.diag([1.0, -1.0, -1.0])
    k = np.array([-v[1], v[0], 0.0])                                   # z cross v
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def _trcl(position, direction) -> str:
    """PHITS ``trcl`` (M = 1: x' = B x + O) moving the local +z beam to ``position``."""
    R = _rotation(direction)
    b = " ".join(f"{c:.10g}" for c in R.T.ravel() + 0.0)              # B1..B9 = columns of R
    p = np.asarray(position, float)
    return f"{p[0]:.8g} {p[1]:.8g} {p[2]:.8g} {b} 1"


def _organ_ids(phantom, target) -> list[int]:
    if isinstance(target, (int, np.integer)):
        return [int(target)]
    if isinstance(target, str):
        k = label_key(target)
        ids = [i for i, o in phantom.organs.items() if label_key(o.name) == k]
        ids = ids or [i for i, o in phantom.organs.items() if label_key(o.group) == k]
        ids = ids or [i for i, o in phantom.organs.items() if k in label_key(o.name)]
        if not ids:
            raise KeyError(f"no organ or tissue group matches {target!r}")
        return ids
    return [int(t) for t in target]


def _centers_and_points(phantom, ids=None, chunk=1_000_000):
    """Yield ``(centers, vertices)`` chunks of the body (or of organs ``ids``): tetrahedra of a
    mesh phantom (vertices ``(n, 4, 3)``) or voxels of a voxel phantom (``(n, 8, 3)`` corners)."""
    if hasattr(phantom, "mesh"):
        mesh = phantom.mesh
        sel = np.arange(len(mesh.tets)) if ids is None else np.flatnonzero(np.isin(mesh.tags, ids))
        for s in range(0, len(sel), chunk):
            p = mesh.nodes[mesh.tets[sel[s:s + chunk]]]
            yield p.mean(axis=1), p
        return
    lab = phantom.labels
    mask = lab > 0 if ids is None else np.isin(lab, ids)
    idx = np.argwhere(mask)
    sp, o = np.asarray(phantom.spacing, float), np.asarray(phantom.origin, float)
    corners = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    for s in range(0, len(idx), chunk):
        lo = o + idx[s:s + chunk] * sp
        yield lo + 0.5 * sp, lo[:, None, :] + corners[None] * sp


def organ_centroid(phantom, target) -> np.ndarray:
    """Volume-weighted centroid [cm] of an organ, tissue group or list of organ IDs, in any
    phantom (MRCP, ICRP 110 voxel or ORNL)."""
    ids = _organ_ids(phantom, target)
    tot, acc = 0.0, np.zeros(3)
    for cen, p in _centers_and_points(phantom, ids):
        if p.shape[1] == 4:
            a, b, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]
            vol = np.abs(np.einsum("ij,ij->i", a, np.cross(b, c))) / 6.0
        else:
            vol = np.ones(len(cen))
        tot += vol.sum()
        acc += (cen * vol[:, None]).sum(0)
    if tot <= 0:
        raise ValueError(f"{target!r} has no volume in this phantom")
    return acc / tot


def aim_beam(phantom, target, direction="+x", gap: float = 2.0, radius: float = 2.0,
             chunk: int = 1_000_000, angle=None, tilt=None) -> np.ndarray:
    """Beam port position so that the beam axis passes through ``target`` and the port is
    ``gap`` cm in front of the body surface.

    Parameters
    ----------
    phantom : any phitskit phantom (:func:`phitskit.load_mrcp`, :func:`phitskit.load_voxel`,
        :func:`phitskit.load_ornl`).
    target : organ name, part of a name, tissue group, organ ID(s), a point ``(x, y, z)`` or a
        :class:`tumor_sphere` (its center). An organ target is its volume-weighted centroid.
    direction : beam direction, ``"+x"`` ... ``"-z"`` or a vector.
    gap : air gap [cm] between the port and the skin, measured along the axis.
    radius : the body surface is the most upstream vertex (tetrahedron or voxel corner) of the
        elements whose center lies within ``radius`` cm of the axis.
    angle, tilt : beam angle and tilt in degrees instead of ``direction``
        (:func:`beam_direction`): angle 0 = from the front, 90 = from the phantom's left,
        180 = from the back, 270 = from its right; tilt raises the source towards the head.

    Returns
    -------
    numpy.ndarray
        ``(x, y, z)`` of the center of the beam port [cm], for :func:`simulate_bnct`.

    Raises
    ------
    ValueError
        If the beam axis misses the body. The message gives the target point and the range of
        the phantom's coordinates.
    """
    d = _direction(_resolve_direction(direction, angle, tilt))
    if isinstance(target, tumor_sphere):
        point = np.asarray(target.center, float)
    elif np.ndim(target) == 1 and len(target) == 3 and not isinstance(target, str):
        point = np.asarray(target, float)
    else:
        point = organ_centroid(phantom, target)
    return point + (_skin_t(phantom, point, d, radius, chunk) - gap) * d


def _skin_t(phantom, point, d, radius=2.0, chunk=1_000_000) -> float:
    """Distance along ``d`` from ``point`` to the body surface on the axis (the most upstream
    vertex of the elements within ``radius`` cm of the axis; negative = upstream)."""
    point = np.asarray(point, float)
    t_min = np.inf
    for cen, p in _centers_and_points(phantom, None, chunk):
        cen = cen - point
        t = cen @ d
        m = np.linalg.norm(cen - t[:, None] * d, axis=1) <= radius
        if m.any():
            t_min = min(t_min, float(((p[m] - point) @ d).min()))
    if not np.isfinite(t_min):
        raise ValueError(_miss_message(phantom, point, d))
    return t_min


def _miss_message(phantom, point, d) -> str:
    """Why a beam axis through ``point`` along ``d`` meets no part of the body."""
    def xyz(v):
        return "(" + ", ".join(f"{c:.4g}" for c in np.asarray(v, float) + 0.0) + ")"

    lo, hi = np.asarray(phantom.bounds, float)
    span = ", ".join(f"{a} {l:.1f} to {h:.1f}" for a, l, h in zip("xyz", lo, hi))
    outside = [a for a, c, l, h in zip("xyz", point, lo, hi) if not l <= c <= h]
    where = f" The point is outside this range in {' and '.join(outside)}." if outside else ""
    return (f"the beam axis misses the phantom: it passes through {xyz(point)} cm along "
            f"{xyz(d)}, and the phantom spans {span} cm.{where} To place a tumor in an organ, "
            "use pk.tumor_sphere.at(phantom, \"brain\", offset=(0, 0, 0)).")


# --------------------------------------------------------------------------- tumor
@dataclass(frozen=True)
class tumor_sphere:
    """A spherical tumor with its target volumes, for :func:`simulate_bnct`.

    Parameters
    ----------
    center : (x, y, z) [cm] in phantom coordinates (``print(phantom)`` shows their range; z = 0
        is near the middle of the body, not at the feet). :meth:`at` puts it at an organ's
        centroid.
    gtv_radius : radius of the gross tumor volume (GTV) [cm].
    ctv_margin : margin [cm] from the GTV to the clinical target volume (CTV, microscopic
        spread). The CTV is a sphere of radius ``gtv_radius + ctv_margin`` and contains the GTV.
    ptv_margin : margin [cm] from the CTV to the planning target volume (PTV, set-up and motion
        uncertainty). The PTV radius is ``gtv_radius + ctv_margin + ptv_margin``.
    name : label in tables and plots.

    Notes
    -----
    The tumor is a **scoring volume**, not a change of the phantom: the dose is computed in the
    phantom's own tissues (as a treatment planning system does on a CT), on a fine
    ``[T-Deposit] mesh = xyz`` around the PTV, with the tumor's boron concentration and CBE
    applied to the GTV, CTV and PTV (:class:`bnct_protocol`). Keep the PTV inside the body:
    mesh bins with no dose (outside the body) are left out of the target volumes.
    """

    center: tuple = (0.0, 0.0, 0.0)
    gtv_radius: float = 1.5
    ctv_margin: float = 0.5
    ptv_margin: float = 0.3
    name: str = "tumor"

    def __post_init__(self):
        c = tuple(float(v) for v in self.center)
        if len(c) != 3:
            raise ValueError("center must be (x, y, z)")
        object.__setattr__(self, "center", c)
        if not self.gtv_radius > 0:
            raise ValueError("gtv_radius must be positive")
        if self.ctv_margin < 0 or self.ptv_margin < 0:
            raise ValueError("margins must not be negative")

    @classmethod
    def at(cls, phantom, target, gtv_radius=1.5, ctv_margin=0.5, ptv_margin=0.3, offset=(0, 0, 0),
           name=None) -> "tumor_sphere":
        """A tumor centered on an organ's centroid (plus ``offset`` [cm]), e.g.
        ``tumor_sphere.at(am, "brain", 2.0)``."""
        c = organ_centroid(phantom, target) + np.asarray(offset, float)
        return cls(tuple(c), gtv_radius, ctv_margin, ptv_margin, name or f"tumor_{target}")

    @property
    def radii(self) -> dict:
        """Outer radius [cm] of each target volume."""
        g = self.gtv_radius
        return {"GTV": g, "CTV": g + self.ctv_margin, "PTV": g + self.ctv_margin + self.ptv_margin}

    @property
    def volumes(self) -> dict:
        """Nominal volume [cm3] of each target volume."""
        return {k: 4.0 / 3.0 * math.pi * r ** 3 for k, r in self.radii.items()}

    def grid(self, resolution=0.25, max_bins=80):
        """Edges ``(ex, ey, ez)`` of the scoring mesh: a cube around the PTV, one bin of padding.
        The bin size grows if more than ``max_bins`` per axis would be needed."""
        half = self.radii["PTV"] + resolution
        n = int(math.ceil(2 * half / resolution))
        if n > max_bins:
            n = max_bins
            resolution = 2 * half / n
        return tuple(c - n * resolution / 2 + resolution * np.arange(n + 1) for c in self.center)

    def fractions(self, edges, sub: int = 3) -> dict:
        """Fraction of each mesh bin inside each target volume (``sub**3`` points per bin)."""
        ex, ey, ez = (np.asarray(e, float) for e in edges)
        t = (np.arange(sub) + 0.5) / sub
        pts = [(e[:-1, None] + np.diff(e)[:, None] * t[None, :]) - c
               for e, c in zip((ex, ey, ez), self.center)]                   # (n, sub) per axis
        r2 = (pts[0][:, None, None, :, None, None] ** 2 + pts[1][None, :, None, None, :, None] ** 2
              + pts[2][None, None, :, None, None, :] ** 2)
        return {k: (r2 <= r * r).mean(axis=(3, 4, 5)) for k, r in self.radii.items()}


#: correlation length [cm] of the statistical errors of neighboring tumor-mesh bins. Fitted to
#: the GTV region tallies of 7 PHITS runs (GTV radius 0.5 and 2.2 cm, 0.25 cm bins): the error of
#: the mean agrees within a factor 1.5, where independent bins gave 2 to 7 times too little.
CORRELATION_CM = 0.3


def _correlated_error(sigma, edges) -> float:
    """Standard error of a sum over mesh bins with standard errors ``sigma[ix, iy, iz]``, for a
    correlation ``exp(-distance / CORRELATION_CM)`` between bins."""
    n = [2 * m for m in sigma.shape]
    d = np.meshgrid(*[np.minimum(np.arange(m), m - np.arange(m)) * (e[1] - e[0])
                      for m, e in zip(n, edges)], indexing="ij", sparse=True)
    kernel = np.exp(-np.sqrt(sum(x * x for x in d)) / CORRELATION_CM)
    f = np.fft.rfftn(sigma, s=n, axes=(0, 1, 2))
    conv = np.fft.irfftn(f * np.fft.rfftn(kernel), s=n, axes=(0, 1, 2))
    conv = conv[tuple(slice(m) for m in sigma.shape)]
    return math.sqrt(max(float((sigma * conv).sum()), 0.0))


def _within(sphere, plane, slab):
    """Circles ``(radius)`` of each target volume in the plane ``normal = slab``."""
    d = abs(sphere.center["xyz".index(plane)] - slab)
    return {k: math.sqrt(r * r - d * d) for k, r in sphere.radii.items() if r > d}


deprecate_fields(tumor_sphere, centre="center")
TumourSphere = deprecated_class(tumor_sphere, "TumourSphere")


# --------------------------------------------------------------------------- sources
def spectrum_source(result, position, direction="+z", radius=None) -> str:
    """``[Source]`` lines of a parallel disc beam with the port spectra of a BSA run.

    ``result`` is a :class:`phitskit.bsa_result`. The disc has the aperture radius of the BSA
    (or ``radius`` cm), its center at ``position``, and the beam travels along ``direction``.
    Neutrons and photons are two weighted sub-sources; ``totfact`` is the number of particles
    per source proton crossing the aperture (fluence x area), so every tally is per proton.
    """
    if hasattr(result, "source_lines") and callable(result.source_lines):   # neutron_beam
        if radius is not None and float(radius) != float(result.port_radius):
            raise ValueError("set the radius on the neutron_beam itself, not with radius=")
        return "\n".join(result.source_lines(_trcl(position, direction)))
    if radius is None:
        bsa = getattr(result, "bsa", None)
        if bsa is None:
            raise ValueError("give radius= (the result does not know its BSA)")
        radius = (bsa if hasattr(bsa, "port_radius") else bsa.model()).port_radius
    area = math.pi * radius * radius
    subs = [("neutron", np.asarray(result.neutron, float))]
    if getattr(result, "photon", None) is not None:
        subs.append(("photon", np.asarray(result.photon, float)))
    subs = [(p, np.clip(v, 0, None)) for p, v in subs if np.sum(v) > 0]
    if not subs:
        raise ValueError("the spectra are empty")
    n = {p: float(v.sum()) * area for p, v in subs}
    tr = _trcl(position, direction)
    L = [f"  totfact = {sum(n.values()):.6e}     $ particles per source proton through the aperture"]
    for part, v in subs:
        L += [f" <source> = {n[part]:.6e}",
              "   s-type =   1                $ parallel disc beam (from the BSA port spectrum)",
              f"     proj =  {part}",
              f"       r0 =  {radius:.5f}",
              "       x0 =  0.0", "       y0 =  0.0", "       z0 =  0.0", "       z1 =  0.0",
              "      dir =   1.0",
              f"     trcl =  {tr}",
              "   e-type =   1",
              f"       ne =  {-len(v)}              $ flat per lethargy in each bin"]
        L += [f"        {a:.6e}  {w:.6e}" for a, w in zip(result.e_lo, v)]
        L.append(f"        {float(result.e_hi[-1]):.6e}")
    return "\n".join(L)


def _kind(beam) -> str:
    if isinstance(beam, (str, Path)) or hasattr(beam, "source") and callable(beam.source):
        return "dump"
    if hasattr(beam, "neutron") and hasattr(beam, "e_lo"):
        return "spectrum"
    if hasattr(beam, "model"):
        return "bsa"
    raise TypeError("beam must be a dump (beam_dump or .npz path), a bsa_result or a BSA model")


def _load_dump(beam):
    if isinstance(beam, (str, Path)):
        import phitskit

        beam_dump = getattr(phitskit, "beam_dump", None)
        if beam_dump is None:
            raise ImportError("this phitskit has no dump support (phitskit.beam_dump); install a "
                              "version with it, or pass a bsa_result / BSA model instead")
        return beam_dump.load(beam)
    return beam


def bnct_source(beam, position, direction="+z", folder=".", radius=None, dump_file=None,
                reproducible: bool = True) -> str:
    """``[Source]`` lines for :func:`write_bnct_mrcp_input` from a dump or a BSA result.

    A dump is written as PHITS dump files ``<folder>/source.out`` and ``source_dmp.out``, or at
    ``dump_file`` (``<dump_file>.out`` and ``<dump_file>_dmp.out``), where files that already
    hold this very dump are reused. ``reproducible=False`` lets OpenMP threads read the dump in
    turn (``idmpomp = 1``, see :meth:`phitskit.beam_dump.source`).
    """
    kind = _kind(beam)
    if kind == "dump":
        beam = _load_dump(beam)
        from .dump import beam_dump

        if dump_file is not None and isinstance(beam, beam_dump):
            return beam.source(dump_file, position=tuple(position), direction=direction,
                               reuse=True, reproducible=reproducible)
        return beam.source(Path(folder) / "source", position=tuple(position), direction=direction)
    if kind == "spectrum":
        return spectrum_source(beam, position, direction, radius)
    raise TypeError("run the BSA first (phitskit.simulate_bsa) or use simulate_bnct_mrcp")


# --------------------------------------------------------------------------- input
_MAT_HEAD = re.compile(r"^\s*(mat\s*\[\s*(\d+)\s*\]|m(\d+))(?=\s|$)", re.I)


def _strip_comment(line: str) -> str:
    return re.split(r"\$|(?<!\S)#", line, maxsplit=1)[0]


def _pairs(tokens) -> list | None:
    """Fractions of ``nuclide fraction`` pairs, or None when the tokens are not such pairs."""
    if not tokens or len(tokens) % 2 or any("=" in t for t in tokens):
        return None
    try:
        return [float(v) for v in tokens[1::2]]
    except ValueError:
        return None


def _material_blocks(text: str) -> list:
    """Split a PHITS ``[Material]`` text into ``(num, head, lines, mass)``: the lines of each
    material (``MAT[n]``, ``mat[n]`` or ``mn``), the length of its header and whether it is given
    by mass fractions. Lines outside a material have ``num = None``."""
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        m = _MAT_HEAD.match(lines[i])
        if not m:
            out.append((None, 0, [lines[i]], False))
            i += 1
            continue
        block = [lines[i]]
        fr = _pairs(_strip_comment(lines[i])[m.end():].split()) or []
        j = i + 1
        while j < len(lines):
            p = _pairs(_strip_comment(lines[j]).split())
            if p is None or _MAT_HEAD.match(lines[j]):
                break
            fr += p
            block.append(lines[j])
            j += 1
        out.append((int(m.group(2) or m.group(3)), m.end(), block,
                    bool(fr) and all(f < 0 for f in fr)))
        i = j
    return out


def _add_boron(material_text: str, ppm) -> tuple[str, list]:
    """Add ``ppm`` (by mass; a number, or a function of the material number) of 10B to every
    material of a PHITS ``[Material]`` section given by mass fractions (``MAT[n]``, ``mat[n]`` or
    ``mn``). Returns ``(text, skipped)``; materials given by atom fractions (air, the source of
    the ORNL inputs) are left as they are and listed in ``skipped``."""
    out, skipped, found = [], [], 0
    for num, _, block, mass in _material_blocks(material_text):
        out += block
        if num is None:
            continue
        found += 1
        if mass:
            c = ppm(num) if callable(ppm) else ppm
            out.append(f"     5010   {-c * 1e-6:.6e}      $ 10B, {c:g} ppm (phitskit BNCT)")
        else:
            skipped.append(num)
    if not found:
        raise ValueError("no material (MAT[n], mat[n] or mn) found")
    return "\n".join(out) + "\n", skipped


def _section(text: str, name: str) -> str:
    """Body of a ``[ name ]`` section of a PHITS input (spaces inside the name allowed)."""
    pat = r"^\s*\[\s*" + r"\s*".join(name) + r"\s*\]"
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if re.match(pat, l, re.I):
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith("["):
                j += 1
            return "\n".join(lines[i + 1:j])
    raise ValueError(f"no [{name}] section")


@dataclass
class _Spec:
    """What the BNCT writer needs to know about a phantom."""

    kind: str                     # "mrcp", "voxel" or "ornl"
    name: str                     # "AM", "AF" or the ORNL name
    files: dict
    organs: dict
    bounds: np.ndarray            # [[xmin, ymin, zmin], [xmax, ymax, zmax]]
    phantom: object = None

    @property
    def label(self):
        return {"mrcp": f"MRCP-{self.name}", "voxel": f"ICRP110-{self.name}"}.get(
            self.kind, f"ORNL-{self.name}")

    def material_text(self) -> str:
        if self.kind == "mrcp":
            return self.files["material"].read_text(errors="replace")
        return _section(self.files["inp"].read_text(errors="replace"), "material")


_MRCP_BOX = np.array([[-37.8854, -24.56301, -98.00236], [37.8854, 24.56301, 98.00236]])


def _spec(phantom=None, sex="AM", phits_path=None, phantom_dir=None) -> _Spec:
    if phantom is None:                                   # MRCP from files, mesh not loaded
        from .organs import build_organ_table
        from .paths import mrcp_files

        f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
        return _Spec("mrcp", sex.upper(), f, build_organ_table(f["cell"], f["material"]),
                     _MRCP_BOX.copy())
    kind = getattr(phantom, "kind", None)
    if kind not in ("mrcp", "voxel", "ornl"):
        raise TypeError("phantom must be an MRCP, ICRP 110 voxel or ORNL phantom of phitskit")
    name = getattr(phantom, "name", None) if kind == "ornl" else phantom.sex
    return _Spec(kind, str(name), dict(phantom.files), phantom.organs,
                 np.asarray(phantom.bounds, float), phantom)


def _map_plane(direction, plane):
    if plane in (None, False):
        return None
    if plane != "auto":
        if plane not in ("xy", "xz", "yz"):
            raise ValueError("map_plane must be 'auto', 'xy', 'xz', 'yz' or None")
        return plane
    d = np.abs(_direction(direction))
    if np.count_nonzero(d > 1e-9) == 1:                       # along an axis: as before
        return {0: "xz", 1: "yz", 2: "xz"}[int(np.argmax(d))]
    # oblique: the axis plane closest to the beam axis (it holds the axis when one cosine is 0)
    return {0: "yz", 1: "xz", 2: "xy"}[int(np.argmin(d))]


def _map_mesh(plane, lo, hi, center, res, thick):
    normal = ({"x", "y", "z"} - set(plane)).pop()
    out = ["     mesh = xyz"]
    for i, a in enumerate("xyz"):
        if a == normal:
            c = float(center[i])
            out += [f"   {a}-type = 2", f"     {a}min = {c - thick / 2:.4f}",
                    f"     {a}max = {c + thick / 2:.4f}", f"       n{a} = 1"]
        else:
            n = max(1, int(round((hi[i] - lo[i]) / res)))
            out += [f"   {a}-type = 2", f"     {a}min = {lo[i]:.4f}", f"     {a}max = {hi[i]:.4f}",
                    f"       n{a} = {n}"]
    out.append(f"     axis = {plane}")
    return out


def _edges_mesh(edges):
    out = ["     mesh = xyz"]
    for a, e in zip("xyz", edges):
        out += [f"   {a}-type = 2", f"     {a}min = {e[0]:.5f}", f"     {a}max = {e[-1]:.5f}",
                f"       n{a} = {len(e) - 1}"]
    out.append("     axis = xy")
    return out


def _bnct_tallies(stem, regions, plane, lo, hi, map_center, map_resolution, map_thickness,
                  tumor_edges, organ_edges=None):
    import textwrap

    L = []
    for comp, (part, mother, label) in BNCT_COMPONENTS.items():
        ascii_label = label.replace("\u03b1", "a")       # text files are not UTF-8 on every Windows
        head = ["[ T-Deposit ]", f"    title = {ascii_label} dose"]
        tail = ([f"   mother = {mother[0]}", f"            {mother[1]}"] if mother else []) + [
            f"     part = {part}", "     unit = 0                $ Gy/source", "   output = dose"]
        if regions == "all":
            reg = ["      reg = all"]
        else:
            w = textwrap.wrap(" ".join(str(r) for r in regions), 60)
            reg = ["      reg = " + w[0]] + ["            " + x for x in w[1:]]
        L += head + ["     mesh = reg"] + reg + ["     axis = reg",
                                                   f"     file = {stem}_{comp}_reg.out"] + tail + [""]
        if plane:
            L += head + _map_mesh(plane, lo, hi, map_center, map_resolution, map_thickness) + [
                f"     file = {stem}_{comp}_map.out"] + tail + ["   epsout = 0", ""]
        if tumor_edges is not None:
            L += head + _edges_mesh(tumor_edges) + [
                f"     file = {stem}_{comp}_tumor.out"] + tail + ["   epsout = 0", ""]
        if organ_edges is not None:
            L += head + _edges_mesh(organ_edges) + [
                f"     file = {stem}_{comp}_organs.out"] + tail + ["   epsout = 0", ""]
    return L


def _mrcp_beam_cut(phantom, position, direction, max_radius=100.0):
    """(position, direction, radius) of the beam-path cut of an MRCP run (write_mrcp_input).

    The radius reaches the nearest mesh node upstream of the port plane, less 0.2 cm, so no
    tetrahedron of the body is removed. A set-up that passed the BSA collision check has no
    body within the BSA envelope there, so the cut covers every particle at the BSA face.
    """
    d = _direction(direction)
    p = np.asarray(position, float)
    q = np.asarray(phantom.mesh.nodes, float)[:, -3:] - p
    t = q @ d
    up = t < 0.02
    if up.any():
        rho = np.linalg.norm(q[up] - t[up, None] * d, axis=1)
        radius = float(min(rho.min() - 0.2, max_radius))
    else:
        radius = max_radius
    if radius < 1.0:
        warnings.warn(f"the body reaches {radius + 0.2:.1f} cm from the beam axis behind the "
                      "port; particles starting there may be lost in PHITS", stacklevel=4)
        radius = 1.0
    return p, d, radius


@renamed_kwargs(tumour="tumor", tumour_resolution="tumor_resolution")
def write_bnct_input(path, source: str, phantom, maxcas=100000, maxbch=10, boron_ref_ppm=1.0,
                     position=(0.0, 0.0, 0.0), direction="+z", map_plane="auto",
                     map_resolution=0.5, map_thickness=2.0, tumor=None, tumor_resolution=0.25,
                     title=None, organ_mesh_edges=None, _spec_obj=None, loading=None) -> Path:
    """Write a PHITS input for BNCT doses in any phitskit phantom.

    Parameters
    ----------
    path : the ``.inp`` file. A boron-loaded copy of the phantom materials is written next to it
        (``<label>_B10.material``) and every tally is named ``<stem>_<component>_...``.
    source : ``[Source]`` lines (:func:`bnct_source`).
    phantom : a loaded MRCP (:func:`phitskit.load_mrcp`), ICRP 110 voxel
        (:func:`phitskit.load_voxel`) or ORNL (:func:`phitskit.load_ornl`) phantom.
    maxcas, maxbch : histories per batch and batches (for a dump source, the dump's own).
    boron_ref_ppm : 10B added to every organ material given by mass fractions [ppm]; results
        are per ppm.
    position, direction : beam port center and direction; they place the dose map through the
        beam axis.
    map_plane : ``"auto"`` (the plane holding the beam axis and the body axis), ``"xz"``,
        ``"yz"``, ``"xy"`` or ``None`` (no map).
    map_resolution, map_thickness : map bin size and slab thickness [cm].
    tumor : :class:`tumor_sphere`, optional. Adds a fine dose mesh around its PTV.
    tumor_resolution : bin size [cm] of that mesh (at most 80 bins per axis).
    organ_mesh_edges : ``(ex, ey, ez)`` bin edges of the organ dose mesh
        (:func:`phitskit.organ_mesh_grid`), for organ peak doses and DVHs; None = no mesh.
    loading : :class:`phitskit.boron.boron_loading`, optional. Real 10B concentrations per organ
        and in the GTV, instead of ``boron_ref_ppm`` everywhere.

    Notes
    -----
    Tallies (``unit = 0``, Gy per source), for each component of :data:`BNCT_COMPONENTS`:

    * ``<stem>_<component>_reg.out``: mean absorbed dose of every organ (``mesh = reg``),
    * ``<stem>_<component>_map.out``: the dose map (``map_plane``),
    * ``<stem>_<component>_tumor.out``: the dose mesh around the tumor (``tumor``),
    * ``<stem>_<component>_organs.out``: the organ dose mesh (``organ_mesh_edges``).

    Physics: ``negs = -1`` (kerma approximation, no electron transport), ``e-mode = 0``.
    """
    from .phits_io import write_ornl_input, write_mrcp_input, write_voxel_input

    sp = _spec_obj or _spec(phantom)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stem = path.stem
    lo, hi = sp.bounds[0] - 0.1, sp.bounds[1] + 0.1
    if loading is not None:
        mat_text = loading.material_text
    else:
        mat_text, _ = _add_boron(sp.material_text(), boron_ref_ppm)
    mat_name = f"{sp.label}_B10.material"
    (path.parent / mat_name).write_text(mat_text)
    plane = _map_plane(direction, map_plane)
    edges = tumor.grid(tumor_resolution) if tumor is not None else None
    regions = "all" if sp.kind == "mrcp" else sorted(sp.organs)
    if loading is not None and regions != "all":
        regions = regions + [c for c, _, _ in loading.tumor_cells]
    tallies = _bnct_tallies(stem, regions, plane, lo, hi, position, map_resolution, map_thickness,
                            edges, organ_mesh_edges)
    params = {"negs": -1, "e-mode": 0}
    title = f"{title or f'BNCT organ doses in {sp.label}'} {_TITLE_TAG}"
    kw = dict(mode="dose", source=source, maxcas=int(maxcas), maxbch=int(maxbch), title=title,
              material=f"infl:{{{mat_name}}}", parameters=params, tallies=tallies)
    if sp.kind == "mrcp":
        mesh = sp.phantom
        if mesh is None:              # simulate_bnct_mrcp without phantom: the cut needs the mesh
            from .phantom import load_mrcp
            mesh = load_mrcp(sp.name, phantom_dir=sp.files["cell"].parent, verbose=False)
        return write_mrcp_input(path, sp.name, sp.phantom, phantom_dir=sp.files["cell"].parent,
                                beam_cut=_mrcp_beam_cut(mesh, position, direction),
                                loading=loading, **kw)
    if sp.kind == "voxel":
        return write_voxel_input(path, sp.name, voxel_dir=sp.files["inp"].parent, **kw)
    return write_ornl_input(path, file=sp.files["inp"], loading=loading, **kw)


@renamed_kwargs(tumour="tumor", tumour_resolution="tumor_resolution")
def write_bnct_mrcp_input(path, source: str, sex="AM", phantom=None, phits_path=None,
                          phantom_dir=None, maxcas=100000, maxbch=10, boron_ref_ppm=1.0,
                          position=(0.0, 0.0, 0.0), direction="+z", map_plane="auto",
                          map_resolution=0.5, map_thickness=2.0, tumor=None,
                          tumor_resolution=0.25, title=None) -> Path:
    """:func:`write_bnct_input` for an MRCP phantom given by ``sex`` (the mesh need not be
    loaded; with ``phantom`` its exact bounding box is used)."""
    sp = _spec(phantom, sex, phits_path, phantom_dir)
    return write_bnct_input(path, source, phantom, maxcas, maxbch, boron_ref_ppm, position,
                            direction, map_plane, map_resolution, map_thickness, tumor,
                            tumor_resolution, title, _spec_obj=sp)


# --------------------------------------------------------------------------- results
def _xy(m, arr):
    """``arr`` (laid out like ``m.values``) as ``[ix, iy]`` with x and y ascending."""
    if m.xlabel.strip().split(" ")[0].lower() == "x":
        v, x, y = arr.T, m.x, m.y
    else:
        v, x, y = arr, m.y, m.x
    if x[0] > x[-1]:
        v = v[::-1]
    if y[0] > y[-1]:
        v = v[:, ::-1]
    return v


def _stack_pages(tally):
    """3D array ``[ix, iy, iz]`` (and errors) from an ``axis = xy`` xyz tally, one page per z."""
    zs = [m.page.get("z", i) for i, m in enumerate(tally.maps)]
    maps = [tally.maps[i] for i in np.argsort(zs)]
    v = np.stack([_xy(m, m.values) for m in maps], axis=2)
    e = np.stack([_xy(m, m.error if m.error is not None else np.zeros_like(m.values))
                  for m in maps], axis=2)
    return v, e


def _map_edges(plane, lo, hi, center, res, thick):
    """Bin edges ``(ex, ey, ez)`` of the dose map written by :func:`_map_mesh`."""
    out = []
    for i, a in enumerate("xyz"):
        if a in plane:
            n = max(1, int(round((hi[i] - lo[i]) / res)))
            out.append(np.linspace(lo[i], hi[i], n + 1))
        else:
            out.append(np.array([center[i] - thick / 2, center[i] + thick / 2], float))
    return tuple(out)


def read_bnct_doses(folder, stem="run", ref_ppm=1.0):
    """``(organ, maps, tumor)`` from a finished run: ``organ[component] = {organ_id: (Gy,
    rel_err)}`` per source (boron per ppm of 10B), ``maps[component] = phitskit.tally_map`` and
    ``tumor[component] = (values[ix, iy, iz], rel_err)`` when present."""
    from .phits_io import read_tdeposit_reg
    from .tally import read_tally

    folder = Path(folder)
    organ, maps, tum = {}, {}, {}
    for comp in BNCT_COMPONENTS:
        f = folder / f"{stem}_{comp}_reg.out"
        if not f.exists():
            raise FileNotFoundError(f"{f}: tally file not found (did PHITS run and finish?)")
        k = 1.0 / ref_ppm if comp == "boron" else 1.0
        organ[comp] = {r: (v * k, e) for r, (v, e) in read_tdeposit_reg(f).items()}
        m = folder / f"{stem}_{comp}_map.out"
        if m.exists():
            t = read_tally(m)
            if t.maps:
                mp = t.maps[0]
                mp.values = mp.values * k
                maps[comp] = mp
        tf = folder / f"{stem}_{comp}_tumor.out"
        if not tf.exists():                  # runs made by phitskit <= 0.11.0
            tf = folder / f"{stem}_{comp}_tumour.out"
        if tf.exists():
            v, e = _stack_pages(read_tally(tf))
            tum[comp] = (v * k, e)
    return organ, maps, tum


def _read_organ_mesh(folder, stem="run", ref_ppm=1.0) -> dict:
    """``{component: (values[ix, iy, iz], rel_err)}`` of the organ dose mesh ({} if absent)."""
    from .tally import read_tally

    out = {}
    for comp in BNCT_COMPONENTS:
        f = Path(folder) / f"{stem}_{comp}_organs.out"
        if not f.exists():
            return {}
        v, e = _stack_pages(read_tally(f))
        out[comp] = (v * (1.0 / ref_ppm if comp == "boron" else 1.0), e)
    return out


@dataclass
class bnct_dose_result:
    """Organ and tumor doses of a BNCT irradiation of a phantom.

    ``organ_dose[component][organ_id] = (Gy per source proton, relative error)``; the boron
    component is **per ppm of 10B**. ``maps`` holds the dose maps (:class:`phitskit.tally_map`, same
    units). With a tumor, ``target`` is its :class:`tumor_sphere`, ``tumor_dose[component] =
    (values[ix, iy, iz], rel_err)`` the dose mesh around it and ``tumor_edges`` the mesh
    edges. ``current_mA`` converts per-proton values to rates.
    ``boron_method`` tells how the boron was treated (see :func:`simulate_bnct`); for
    ``"explicit"`` runs ``boron`` holds the concentrations in the materials and
    ``tumor_region[component] = (Gy per source, rel_err)`` the mean over the GTV region itself.
    ``phantom`` is the phantom that was irradiated, when it was loaded (it draws the region
    outlines on the maps; an MRCP phantom that was not loaded is loaded on first use).
    ``include_other`` tells whether the doses count the ``other`` component (neutron kerma of
    every nucleus except B, N and H); False by default. Set it on a finished result to switch:
    tables, target doses, DVHs, limits, maps and figures follow, without a new PHITS run.
    """

    organ_dose: dict
    organs: dict
    maps: dict = field(default_factory=dict)
    current_mA: float = 1.0
    sex: str = "AM"
    tumor_dose: dict = field(default_factory=dict)
    target: object = None
    tumor_edges: tuple | None = None
    phantom_label: str = ""
    position: tuple = (0.0, 0.0, 0.0)
    direction: object = "+z"
    source_kind: str = "dump"
    label: str = ""
    folder: Path | None = None
    cached: bool = False
    angle: float | None = None
    tilt: float | None = None
    phantom: object = field(default=None, repr=False, compare=False)
    phantom_dir: Path | None = field(default=None, repr=False, compare=False)
    organ_mesh: object = None
    meta: dict = field(default_factory=dict)
    boron: object = None          # boron_loading of a run with boron_method="explicit"
    tumor_region: dict = field(default_factory=dict)
    include_other: bool = False   # count the neutron kerma of nuclei other than B, N and H

    @property
    def counted_components(self) -> tuple:
        """The components of :data:`BNCT_COMPONENTS` that the doses count: all of them, without
        ``other`` unless ``include_other``."""
        return tuple(c for c in BNCT_COMPONENTS if c != "other" or self.include_other)

    @property
    def boron_method(self) -> str:
        """``"explicit"`` when the transport had the real 10B concentrations, else ``"scaled"``."""
        return "scaled" if self.boron is None else "explicit"

    def _check_boron(self, protocol):
        if self.boron is not None:
            self.boron.check(protocol, self.organs)

    @property
    def rate(self) -> float:
        """Source protons per minute at ``current_mA``."""
        return PROTONS_PER_MA * self.current_mA * 60.0

    def _organ(self, key):
        if key in self.organs:
            return [self.organs[key]]
        ids = _organ_ids(self, key)
        return [self.organs[i] for i in ids if i in self.organs]

    def _mean(self, organs, comp):
        """Mass-weighted mean dose and its relative error over several organs."""
        num = var = mass = 0.0
        for o in organs:
            v, e = self.organ_dose[comp].get(o.id, (0.0, 0.0))
            m = o.mass or 1.0
            num += m * v
            var += (m * v * e) ** 2
            mass += m
        val = num / mass if mass else 0.0
        return val, (math.sqrt(var) / num if num > 0 else 0.0)

    @renamed_kwargs(tumour="tumor")
    def components(self, organ, protocol=None, tumor=False) -> dict:
        """Dose rates [Gy/min] of each component in ``organ`` (name, group, part of a name or
        ID; several organs are averaged by mass). With a ``protocol`` the boron dose is for its
        concentration (else per ppm) and ``weighted`` gives the Gy-Eq/min of each component.
        ``other`` is there only with ``include_other``."""
        self._check_boron(protocol)
        orgs = self._organ(organ)
        if not orgs:
            raise KeyError(organ)
        out = {}
        for comp in self.counted_components:
            v, e = self._mean(orgs, comp)
            out[comp] = (v * self.rate, e)
        if protocol is not None:
            ppm = (protocol.tumor_to_blood * protocol.blood_ppm if tumor else
                   sum(protocol.ppm(o) * (o.mass or 1) for o in orgs) / sum(o.mass or 1 for o in orgs))
            out["boron"] = (out["boron"][0] * ppm, out["boron"][1])
            fac = protocol.factors(orgs[0] if len(orgs) == 1 else None, tumor=tumor)
            if not tumor and len(orgs) > 1:      # mass-weighted CBE x concentration
                fac["boron"] = sum(protocol.cbe_for(o) * protocol.ppm(o) * (o.mass or 1)
                                   for o in orgs) / sum(o.mass or 1 for o in orgs)
            fac["boron"] = fac["boron"] / ppm if ppm else 0.0          # CBE only
            out["weighted"] = {c: out[c][0] * fac[c] for c in self.counted_components}
        return out

    @renamed_kwargs(tumour="tumor")
    def per_source(self, organ, protocol=None, tumor=False) -> dict:
        """Like :meth:`components`, but per source particle (Gy per source proton, or per source
        neutron for a :class:`phitskit.neutron_beam`) instead of Gy/min: the unit in which
        benchmark papers tabulate doses."""
        out = self.components(organ, protocol, tumor)
        r = self.rate
        res = {c: (out[c][0] / r, out[c][1]) for c in self.counted_components}
        if "weighted" in out:
            res["weighted"] = {c: v / r for c, v in out["weighted"].items()}
        return res

    def table(self, protocol=None, minutes: float | None = None, min_dose: float = 0.0):
        """One row per organ: absorbed dose of each counted component, total, and (with a
        protocol) the RBE/CBE-weighted dose. Rates in Gy/min and Gy-Eq/min, or doses for ``minutes`` of
        irradiation. Without a protocol the boron column is per ppm of 10B and excluded from
        the total."""
        import pandas as pd

        self._check_boron(protocol)
        t = 1.0 if minutes is None else float(minutes)
        unit = "Gy_per_min" if minutes is None else "Gy"
        rows = []
        for oid, org in sorted(self.organs.items()):
            if oid not in self.organ_dose["photon"]:
                continue
            row = {"organ_id": oid, "organ": org.name, "group": org.group, "mass_g": org.mass}
            fac = protocol.factors(org) if protocol else None
            ppm = protocol.ppm(org) if protocol else 1.0
            tot = wtot = 0.0
            err2 = 0.0
            for comp in self.counted_components:
                v, e = self.organ_dose[comp].get(oid, (0.0, 0.0))
                d = v * self.rate * t * (ppm if comp == "boron" else 1.0)
                row[f"{comp}_{unit}"] = d
                if comp != "boron" or protocol:
                    tot += d
                if protocol:
                    w = v * self.rate * t * fac[comp]
                    wtot += w
                    err2 += (w * e) ** 2
            row[f"total_{unit}"] = tot
            if protocol:
                row["boron_ppm"] = ppm
                row[f"weighted_{unit.replace('Gy', 'GyEq')}"] = wtot
                row["weighted_rel_err_%"] = 100 * math.sqrt(err2) / wtot if wtot > 0 else 0.0
            rows.append(row)
        df = pd.DataFrame(rows)
        if min_dose and len(df):
            df = df[df[f"total_{unit}"] >= min_dose]
        key = [c for c in df.columns if c.startswith("weighted_Gy")] or [f"total_{unit}"]
        return df.sort_values(key[0], ascending=False).reset_index(drop=True)

    def tumour(self, host, protocol) -> dict:
        """Deprecated alias of :meth:`tumor`."""
        from ._compat import _warn
        _warn("tumour()", "tumor()", 2)
        return self.tumor(host, protocol)

    def tumor(self, host, protocol) -> dict:
        """Dose rates of a tumor inside ``host`` (organ or group): the physical components of
        the host with the tumor boron concentration and CBE of ``protocol``."""
        return self.components(host, protocol, tumor=True)

    @renamed_kwargs(tumour="tumor")
    def weighted_rate(self, organ, protocol, tumor=False) -> float:
        """Weighted dose rate [Gy-Eq/min] in ``organ``."""
        return float(sum(self.components(organ, protocol, tumor)["weighted"].values()))

    @renamed_kwargs(tumour="tumor")
    def treatment_time(self, limit: float, organ, protocol, tumor=False) -> float:
        """Irradiation time [min] at which the mean weighted dose of ``organ`` reaches
        ``limit`` Gy-Eq. Organ means are lower than the peak dose; use a small organ or the
        dose map for a peak-dose constraint."""
        r = self.weighted_rate(organ, protocol, tumor)
        if r <= 0:
            raise ValueError(f"no dose in {organ!r}")
        return limit / r

    # ---- normal-tissue tolerance
    def tolerance_check(self, protocol, minutes=None, sets=None, limits=None, margin=0.8,
                        phantom_only=True, peak="max"):
        """Organ doses against normal-tissue limits (BNCT trials, AAPM TG-101, QUANTEC, ICRP):
        which limits are exceeded after ``minutes`` of irradiation and what effect to expect.
        See :func:`phitskit.check_tolerance` and :func:`phitskit.tolerance_table`."""
        from .tolerance import check_tolerance
        return check_tolerance(self, protocol, minutes, sets, limits, margin, phantom_only, peak)

    def tolerance_report(self, protocol, minutes, sets=None, limits=None, margin=0.8,
                         peak="max") -> str:
        """Text summary of :meth:`tolerance_check`: exceeded and near limits with their effects."""
        from .tolerance import tolerance_report
        return tolerance_report(self, protocol, minutes, sets, limits, margin, peak)

    def max_irradiation_time(self, protocol, sets=("bnct", "tg101"), limits=None, peak="max"):
        """Minutes until the first normal-tissue limit of ``sets`` is reached, and that limit
        (the dose-limiting organ) as a row of :meth:`tolerance_check`."""
        from .tolerance import max_irradiation_time
        return max_irradiation_time(self, protocol, sets, limits, peak)

    # ---- tumor target volumes
    def _target_arrays(self, protocol, minutes=None):
        """Weighted dose per mesh bin (Gy-Eq/min, or Gy-Eq for ``minutes``), the absorbed
        components, and the bin weights of each target volume."""
        if not self.tumor_dose or self.target is None:
            raise ValueError("this run has no tumor (simulate_bnct(..., tumor=tumor_sphere(...)))")
        self._check_boron(protocol)
        k = self.rate * (1.0 if minutes is None else float(minutes))
        fac = protocol.factors(tumor=True)
        comp = {c: self.tumor_dose[c][0] * k * (fac["boron"] / protocol.cbe_tumor
                                                if c == "boron" else 1.0)
                for c in self.counted_components}            # boron at tumor concentration
        wd = sum(self.tumor_dose[c][0] * fac[c] for c in self.counted_components) * k
        # a bin is in the body if it got dose or holds a body element of the phantom: a bin
        # inside the body that scored nothing (few histories) must stay in the volume
        inside = sum(self.tumor_dose[c][0] for c in BNCT_COMPONENTS if c != "boron") > 0
        occ = self._target_occupancy()
        if occ is not None and occ.shape == inside.shape:
            inside = inside | occ
        frac = self.target.fractions(self.tumor_edges)
        w = {s: f * inside for s, f in frac.items()}
        return wd, comp, w, frac

    def _target_occupancy(self):
        """Bins of the tumor mesh whose center lies in the body of the phantom (in a voxel with
        an organ, or in a tetrahedron), or None without the phantom. Computed once per result."""
        if getattr(self, "_occupancy", None) is not None:
            return self._occupancy
        ph = self._phantom()
        if ph is None:
            return None
        self._occupancy = _points_in_body(ph, [np.asarray(e, float) for e in self.tumor_edges])
        return self._occupancy

    def _target_mean_error(self, volume, weight, protocol) -> float:
        """Statistical error of the mean weighted dose [Gy-Eq per source] of a target volume.

        One neutron crosses many bins, so the bins are not independent. The GTV of an explicit
        run has a region tally, whose error PHITS computes per history; otherwise the bins are
        combined with a correlation ``exp(-distance / CORRELATION_CM)``. The neutron components
        come from the same neutrons (errors added), the photons from others (in quadrature).
        """
        fac = protocol.factors(tumor=True)
        neutron = photon = 0.0
        for c in self.counted_components:
            if volume == "GTV" and self.tumor_region:
                v, e = self.tumor_region[c]
                x = v * e * fac[c]
            else:
                v, e = self.tumor_dose[c]
                x = _correlated_error(weight * v * e, self.tumor_edges) * fac[c] / weight.sum()
            if c == "photon":
                photon = x
            else:
                neutron += x
        return math.hypot(neutron, photon)

    def target_table(self, protocol, minutes=None):
        """Dose statistics of the GTV, CTV and PTV: mean, minimum, maximum, D98, D95, D90, D50
        and D2 of the weighted dose (Gy-Eq/min, or Gy-Eq after ``minutes``), the mean of each
        absorbed component (boron at the tumor concentration), the nominal volume and the part
        of it that lies in the body. ``mean_rel_err_%`` is the statistical error of the mean in %: from
        the GTV region tally of an explicit run, else estimated from the correlated mesh bins."""
        import pandas as pd

        wd, comp, w, frac = self._target_arrays(protocol, minutes)
        unit = "GyEq_per_min" if minutes is None else "GyEq"
        cunit = "Gy_per_min" if minutes is None else "Gy"
        vols = self.target.volumes
        k = self.rate * (1.0 if minutes is None else float(minutes))
        rows = []
        for s in ("GTV", "CTV", "PTV"):
            ws = w[s]
            if ws.sum() <= 0:
                rows.append({"volume": s, "nominal_cm3": vols[s], "in_body": 0.0})
                continue
            mean = float((ws * wd).sum() / ws.sum())
            e = self._target_mean_error(s, ws, protocol) * k / mean if mean > 0 else 0.0
            d, v = self._dvh(wd, ws)
            row = {"volume": s, "radius_cm": self.target.radii[s], "nominal_cm3": vols[s],
                   "in_body": float(ws.sum() / frac[s].sum()),
                   f"mean_{unit}": mean, "mean_rel_err_%": 100 * e,
                   f"min_{unit}": float(wd[ws > 0].min()), f"max_{unit}": float(wd[ws > 0].max())}
            for q in (98, 95, 90, 50, 2):
                row[f"D{q}_{unit}"] = float(np.interp(q / 100.0, v, d))
            for c in self.counted_components:
                row[f"{c}_{cunit}"] = float((ws * comp[c]).sum() / ws.sum())
            rows.append(row)
        return pd.DataFrame(rows)

    @staticmethod
    def _dvh(dose, weight):
        """Cumulative DVH: doses (descending) and the fraction of volume receiving at least
        each dose."""
        m = weight > 0
        d, w = dose[m].ravel(), weight[m].ravel()
        o = np.argsort(d)[::-1]
        d, w = d[o], w[o]
        return d, np.cumsum(w) / w.sum()

    def dvh(self, protocol, volume="GTV", minutes=None):
        """Cumulative dose-volume histogram of a target volume: ``(dose, fraction)`` arrays,
        ``fraction[i]`` = part of the volume (in the body) receiving at least ``dose[i]``."""
        wd, _, w, _ = self._target_arrays(protocol, minutes)
        return self._dvh(wd, w[volume])

    def prescription_time(self, dose: float, protocol, volume="GTV", metric="D90") -> float:
        """Irradiation time [min] for ``metric`` (``"mean"``, ``"min"``, ``"D95"``, ``"D90"``
        ...) of ``volume`` to reach ``dose`` Gy-Eq."""
        t = self.target_table(protocol).set_index("volume")
        key = f"{metric}_GyEq_per_min"
        if key not in t.columns:
            raise ValueError(f"unknown metric {metric!r}")
        r = float(t.loc[volume, key])
        if not r > 0:
            raise ValueError(f"no dose in the {volume}")
        return dose / r

    def plot_dvh(self, protocol, minutes=None, ax=None, volumes=("GTV", "CTV", "PTV"),
                 title=False):
        """Cumulative DVHs of the target volumes (weighted dose).

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(6.5, 4.2))
        colors = {"GTV": "#257de0", "CTV": "#f47230", "PTV": "#00b894"}
        for s in volumes:
            d, v = self.dvh(protocol, s, minutes)
            ax.plot(np.r_[0.0, d[::-1]], 100 * np.r_[1.0, v[::-1]], color=colors.get(s), lw=2,
                    label=f"{s} (r = {self.target.radii[s]:g} cm)")
        ax.set_xlabel("Weighted dose " + ("rate (Gy-Eq/min)" if minutes is None
                                          else f"after {minutes:.1f} min (Gy-Eq)"))
        ax.set_ylabel("Volume (%)")
        ax.set_ylim(0, 102)
        ax.set_xlim(left=0)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(color="0.9", lw=0.6)
        ax.legend(frameon=False)
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: target dose-volume histogram")
        return ax

    # ---- organ dose mesh: peak doses and organ DVHs
    def _require_mesh(self):
        om = self.organ_mesh
        if om is None or not om.dose:
            raise ValueError("this run has no organ dose mesh: run simulate_bnct with "
                             "organ_mesh='auto' (the default) and the loaded phantom")
        return om

    def _mesh_organ(self, oid, protocol, minutes=None):
        """Weighted dose (Gy-Eq/min, or Gy-Eq for ``minutes``), volume [cm3] and relative error
        of the organ dose mesh bins of one organ, with that organ's boron and CBE."""
        om = self._require_mesh()
        self._check_boron(protocol)
        sel = om.organ_id == oid
        b, vol = om.bin[sel], om.volume[sel]
        org = self.organs.get(int(oid))
        fac = protocol.factors(org) if org is not None else protocol.factors()
        k = self.rate * (1.0 if minutes is None else float(minutes))
        wd = np.zeros(len(b))
        var = np.zeros(len(b))
        for c in self.counted_components:
            v, e = om.flat(c)
            x = v[b] * fac[c]
            wd += x
            var += (x * e[b]) ** 2
        # every bin here holds part of the organ (from the phantom geometry), so a bin that
        # scored no dose stays in the organ volume with dose 0
        wd = wd * k
        rel = np.where(wd > 0, np.sqrt(var) * k / np.where(wd > 0, wd, 1.0), 0.0)
        return wd, vol, rel

    def _mesh_ids(self, organs=None) -> list[int]:
        om = self._require_mesh()
        have = set(om.organ_ids())
        if organs is None:
            return sorted(have)
        keys = [organs] if isinstance(organs, (str, int, np.integer)) else list(organs)
        ids = []
        for k in keys:
            ids += [o.id for o in self._organ(k)]
        return [i for i in dict.fromkeys(ids) if i in have]

    def organ_dvh(self, organ, protocol, minutes=None, absolute: bool = False):
        """Cumulative DVH of an organ (name, part of a name, tissue group or ID; several organs
        are combined, each with its own boron and CBE) from the organ dose mesh:
        ``(dose, volume)`` with ``volume[i]`` the part of the organ (or, ``absolute=True``, the
        cm3) receiving at least ``dose[i]`` Gy-Eq/min (Gy-Eq after ``minutes``). Only the part
        of the organ inside the mesh counts."""
        from .organ_mesh import dvh_curve

        ids = self._mesh_ids(organ)
        if not ids:
            raise KeyError(f"{organ!r} is not in the organ dose mesh")
        parts = [self._mesh_organ(i, protocol, minutes)[:2] for i in ids]
        d = np.concatenate([p[0] for p in parts])
        v = np.concatenate([p[1] for p in parts])
        d, cum = dvh_curve(d, v)
        return d, (cum if absolute else cum / cum[-1])

    def organ_dvh_table(self, protocol, minutes=None, organs=None, min_volume: float = 0.0):
        """Dose-volume statistics of every organ in the organ dose mesh (or of ``organs``):
        mean, max (highest bin), D0.1cc and D1cc (lowest dose in the hottest 0.1 and 1 cm3),
        D2, D50 and D98 (ICRU 83 near-maximum, median, near-minimum) of the weighted dose, in
        Gy-Eq/min or Gy-Eq after ``minutes``; ``max_rel_err_%`` is the statistical error in %
        of the highest bin, ``mesh_cm3`` the organ volume in the mesh and ``coverage`` its part of the
        whole organ. Sorted by max, highest first."""
        import pandas as pd
        from .organ_mesh import dose_at_fraction, dose_at_volume

        om = self._require_mesh()
        u = "GyEq_per_min" if minutes is None else "GyEq"
        rows = []
        for oid in self._mesh_ids(organs):
            d, v, e = self._mesh_organ(oid, protocol, minutes)
            if not len(d) or v.sum() < min_volume:
                continue
            org = self.organs.get(oid)
            i = int(np.argmax(d))
            row = {"organ_id": oid, "organ": org.name if org else str(oid),
                   "group": org.group if org else "", "mesh_cm3": float(v.sum()),
                   "coverage": om.coverage(oid), f"mean_{u}": float((d * v).sum() / v.sum()),
                   f"max_{u}": float(d[i]), "max_rel_err_%": 100 * float(e[i]),
                   f"D0.1cc_{u}": dose_at_volume(d, v, 0.1), f"D1cc_{u}": dose_at_volume(d, v, 1.0)}
            for q in (2, 50, 98):
                row[f"D{q}_{u}"] = dose_at_fraction(d, v, q / 100.0)
            rows.append(row)
        df = pd.DataFrame(rows)
        if len(df):
            df = df.sort_values(f"max_{u}", ascending=False).reset_index(drop=True)
        return df

    def organ_peak(self, organ, protocol, minutes=None, metric: str = "max") -> float:
        """Peak weighted dose of an organ (several organs: the highest) from the organ dose
        mesh: ``metric`` = ``"max"`` (highest bin), ``"D0.1cc"``, ``"D1cc"`` or ``"D2"``. A
        volume metric of an organ smaller than that volume falls back to ``"max"``. ``nan`` if
        the organ is not in the mesh."""
        from .organ_mesh import dose_at_fraction, dose_at_volume

        if metric not in ("max", "D0.1cc", "D1cc", "D2"):
            raise ValueError("metric must be 'max', 'D0.1cc', 'D1cc' or 'D2'")
        out = float("nan")
        for oid in self._mesh_ids(organ):
            d, v, _ = self._mesh_organ(oid, protocol, minutes)
            if not len(d):
                continue
            if metric == "D2":
                x = dose_at_fraction(d, v, 0.02)
            elif metric != "max":
                x = dose_at_volume(d, v, 0.1 if metric == "D0.1cc" else 1.0)
            else:
                x = float("nan")
            if math.isnan(x):
                x = float(d.max())
            out = x if math.isnan(out) else max(out, x)
        return out

    def plot_organ_dvh(self, protocol, organs=None, n: int = 8, minutes=None, ax=None,
                       cumulative: bool = True, bins: int = 60, min_volume: float = 0.5,
                       targets="auto", title=False):
        """DVHs of organs from the organ dose mesh. ``organs=None`` shows the ``n`` organs with
        the highest D1cc (at least ``min_volume`` cm3 in the mesh); otherwise one curve per
        name (a group or part of a name combines its organs). ``cumulative=False`` draws the
        differential DVH, i.e. the dose histogram of each organ (percent of its volume per
        bin).

        ``targets`` adds the tumor target volumes to the same plot (thick dashed lines, tumor
        boron and CBE): ``"auto"`` (default) = the GTV when the run has a tumor, a name or a
        list such as ``("GTV", "CTV", "PTV")``, or None for organs only.

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        u = "GyEq_per_min" if minutes is None else "GyEq"
        if organs is None:
            tab = self.organ_dvh_table(protocol, minutes, min_volume=min_volume)
            if not len(tab):
                raise ValueError("no organ in the organ dose mesh")
            key = f"D1cc_{u}"
            tab = tab.assign(_k=tab[key].fillna(tab[f"max_{u}"])).sort_values("_k", ascending=False)
            curves = [(int(i), display_label(name)) for i, name in zip(tab["organ_id"].head(n), tab["organ"].head(n))]
        else:
            names = [organs] if isinstance(organs, (str, int)) else list(organs)
            curves = [(k, display_label(k)) for k in names]
        if ax is None:
            _, ax = plt.subplots(figsize=(7.0, 4.4))
        colors = plt.get_cmap("tab10").colors
        data = [(self.organ_dvh(key, protocol, minutes), label, None) for key, label in curves]
        has_tumor = self.target is not None and bool(self.tumor_dose)
        if isinstance(targets, str) and targets == "auto":
            targets = ("GTV",) if has_tumor else ()
        elif targets is None:
            targets = ()
        elif isinstance(targets, str):
            targets = (targets,)
        if targets and not has_tumor:
            raise ValueError("this run has no tumor: simulate_bnct(..., tumor=tumor_sphere(...))")
        tcol = {"GTV": "#d62728", "CTV": "#7f3fbf", "PTV": "#444444"}
        for s in targets:
            s = str(s).upper()
            if s not in tcol:
                raise ValueError("targets must be among 'GTV', 'CTV', 'PTV'")
            data.append((self.dvh(protocol, s, minutes), f"{s} (tumor)", tcol[s]))
        dmax = max(float(d[0].max()) for d, _, _ in data) if data else 1.0
        edges = np.linspace(0.0, dmax * 1.02, bins + 1)
        for k, ((d, v), label, tc) in enumerate(data):
            c = tc or colors[k % len(colors)]
            style = dict(color=c, lw=2.6 if tc else 1.8, ls="--" if tc else "-", label=label)
            if cumulative:
                ax.plot(np.r_[0.0, d[::-1]], 100 * np.r_[1.0, v[::-1]], **style)
            else:
                w = np.diff(np.r_[0.0, v])                    # volume fraction of each bin
                h, _ = np.histogram(d, edges, weights=w)
                ax.stairs(100 * h, edges, **style)
        ax.set_xlabel("Weighted dose " + ("rate (Gy-Eq/min)" if minutes is None
                                          else f"after {minutes:.1f} min (Gy-Eq)"))
        ax.set_ylabel("Volume (%)" if cumulative else "Volume per dose bin (%)")
        if cumulative:
            ax.set_ylim(0, 102)
        ax.set_xlim(left=0)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(color="0.9", lw=0.6)
        ax.legend(frameon=False, fontsize=8, ncol=2 if len(data) > 5 else 1)
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: organ dose-volume histogram")
        return ax

    # ---- maps
    @renamed_kwargs(tumour="tumor")
    def map(self, quantity="weighted", protocol=None, tumor=False):
        """``(values, a, b, (alabel, blabel))``: a map in Gy/min (absorbed component, boron per
        ppm without a protocol; ``"other"`` can always be asked for), or ``"weighted"`` Gy-Eq/min for normal tissue (the protocol's
        default ratio and CBE) or, with ``tumor=True``, for tumor at every point."""
        if not self.maps:
            raise ValueError("this run has no dose maps (map_plane=None)")
        self._check_boron(protocol)
        if quantity == "weighted":
            if protocol is None:
                raise ValueError("a weighted map needs a protocol")
            fac = protocol.factors(None, tumor=tumor)
            vals = sum(self.maps[c].values * fac[c] for c in self.counted_components)
        elif quantity == "total":
            vals = sum(self.maps[c].values for c in self.counted_components if c != "boron")
            if protocol is not None:
                vals = vals + self.maps["boron"].values * protocol.blood_ppm * protocol.default_ratio
        else:
            vals = self.maps[quantity].values
            if quantity == "boron" and protocol is not None:
                vals = vals * protocol.blood_ppm * (protocol.tumor_to_blood if tumor
                                                    else protocol.default_ratio)
        m = self.maps["photon"]
        return vals * self.rate, m.x, m.y, (m.xlabel, m.ylabel)

    # ---- plots
    def plot_organs(self, protocol, n: int = 12, organs=None, ax=None, minutes=None,
                    title=False):
        """Stacked horizontal bars of the weighted dose (rate) of each component, for the ``n``
        organs with the highest weighted dose (or the listed ``organs``). With ``include_other``
        there is also ``other``, the neutron dose from every nucleus except B, N and H (mostly O
        and C). The dose (rate) is at the proton current of the run (``current_mA``).

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        df = self.table(protocol, minutes)
        if organs is not None:
            keep = {o.id for k in organs for o in self._organ(k)}
            df = df[df["organ_id"].isin(keep)]
        df = df.head(n).iloc[::-1]
        if ax is None:
            _, ax = plt.subplots(figsize=(7.5, 0.38 * len(df) + 1.4))
        left = np.zeros(len(df))
        unit = "Gy_per_min" if minutes is None else "Gy"
        names = [display_label(s) for s in df["organ"]]
        for comp in self.counted_components:
            fac = np.array([protocol.factors(self.organs[i])[comp] for i in df["organ_id"]])
            ppm = np.array([protocol.ppm(self.organs[i]) for i in df["organ_id"]])
            w = df[f"{comp}_{unit}"].to_numpy() * (fac / ppm if comp == "boron" else fac)
            ax.barh(names, w, left=left, color=COMPONENT_COLORS[comp], height=0.62,
                    edgecolor="white", linewidth=1.0, label=comp)
            left += w
        ax.set_xlabel("Weighted dose " + ("rate (Gy-Eq/min)" if minutes is None
                                          else f"after {minutes:.1f} min (Gy-Eq)"))
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", color="0.9", lw=0.6)
        ax.set_axisbelow(True)
        ax.legend(frameon=False, ncol=len(self.counted_components), loc="lower center", bbox_to_anchor=(0.5, 1.0),
                  fontsize="small")
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: organ doses", pad=28)
        return ax

    @renamed_kwargs(tumour="tumor")
    def plot_map(self, quantity="weighted", protocol=None, tumor=False, ax=None, cmap="jet",
                 log=False, targets=True, outlines="organ", phantom=None, outline_style=None,
                 title=False):
        """Dose map through the beam axis (see :meth:`map`), with the outlines of the phantom's
        regions and the GTV, CTV and PTV where they cross its plane (``targets``). The map plane
        holds the beam axis; place the tumor on the axis (:func:`aim_beam`) to see it.

        ``outlines``: ``"organ"`` (default, every organ boundary), ``"group"`` (between tissue
        groups), ``"body"`` (skin only) or ``None``/``False`` (no outlines). They are drawn in
        the middle plane of the map slab, from ``phantom`` (default: the irradiated phantom).
        ``outline_style`` overrides the line style (:data:`phitskit.plotting.OUTLINE_STYLE`),
        e.g. ``{"color": "black", "halo": False}``.

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib as mpl
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        v, x, y, (xl, yl) = self.map(quantity, protocol, tumor)
        if ax is None:
            _, ax = plt.subplots(figsize=(5.5, 7))
        pos = v[v > 0]
        norm = (mpl.colors.LogNorm(max(pos.max() * 1e-3, pos.min()), pos.max())
                if log and len(pos) else None)
        dx = (x[1] - x[0]) if len(x) > 1 else 1.0
        dy = (y[1] - y[0]) if len(y) > 1 else 1.0
        im = ax.imshow(np.ma.masked_less_equal(v, 0), origin="upper" if dy < 0 else "lower",
                       extent=(x[0] - dx / 2, x[-1] + dx / 2, min(y[0], y[-1]) - abs(dy) / 2,
                               max(y[0], y[-1]) + abs(dy) / 2), cmap=cmap, norm=norm,
                       aspect="equal")
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
        what = {"weighted": "Weighted dose rate (Gy-Eq/min)", "total": "Absorbed dose rate (Gy/min)"}
        lab = what.get(quantity, f"{quantity} dose rate (Gy/min" + (
            " per ppm)" if quantity == "boron" and protocol is None else ")"))
        plt.colorbar(im, ax=ax, label=lab + (", tumor" if tumor else ""), shrink=0.8)
        if outlines:
            self._draw_outlines(ax, xl, yl, outlines, phantom, outline_style)
        if self.target is not None and targets:
            self._draw_targets(ax, xl, yl)
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: dose map")
        return ax

    def _phantom(self, phantom=None):
        """The irradiated phantom (loading an MRCP phantom from its files if needed), or None."""
        if phantom is not None:
            return phantom
        if self.phantom is None and self.phantom_dir is not None and \
                (self.phantom_label or "MRCP").startswith("MRCP"):
            from .phantom import load_mrcp

            try:
                self.phantom = load_mrcp(self.sex, phantom_dir=self.phantom_dir, verbose=False)
            except (OSError, ValueError) as e:
                warnings.warn(f"no region outlines: could not load the MRCP phantom ({e})",
                              stacklevel=4)
                self.phantom_dir = None
        return self.phantom

    def _draw_outlines(self, ax, xl, yl, level, phantom=None, style=None):
        """Outline the phantom's regions in the middle plane of the map."""
        from .plotting import plot_outlines

        h, v = xl.strip()[:1].lower(), yl.strip()[:1].lower()
        ph = self._phantom(phantom)
        if ph is None or not {h, v} <= set("xyz") or h == v:
            return
        normal = ({"x", "y", "z"} - {h, v}).pop()
        level = "organ" if level is True else level
        plot_outlines(ph, normal, float(self.position["xyz".index(normal)]), ax, level=level,
                      swap="xyz".index(h) > "xyz".index(v), **(style or {}))

    def _draw_targets(self, ax, xl, yl):
        """Outline the GTV, CTV and PTV where they cross the plane of the map."""
        from matplotlib.patches import Circle

        h, v = xl.strip()[:1].lower(), yl.strip()[:1].lower()
        if not {h, v} <= set("xyz") or h == v:
            return
        normal = ({"x", "y", "z"} - {h, v}).pop()
        slab = float(self.position["xyz".index(normal)])
        c = self.target.center
        styles = {"GTV": "-", "CTV": "--", "PTV": ":"}
        for k, r in _within(self.target, normal, slab).items():
            ax.add_patch(Circle((c["xyz".index(h)], c["xyz".index(v)]), r, fill=False,
                                color="white", lw=1.2, ls=styles[k]))
            ax.annotate(k, (c["xyz".index(h)] + r * 0.72, c["xyz".index(v)] + r * 0.72),
                        color="white", fontsize=7)

    def plot_slice(self, phantom=None, axis="z", value=None, protocol=None, quantity="weighted",
                   **kw):
        """Color the organs of a phantom cut by their mean dose rate (weighted with a
        protocol, else total absorbed), with the region outlines (``outlines=False`` to hide
        them). ``phantom`` defaults to the irradiated one; ``value`` defaults to the beam port
        coordinate. ``title=False`` removes the title; other arguments go to
        :func:`phitskit.plotting.plot_slice`."""
        phantom = self._phantom(phantom)
        if phantom is None:
            raise ValueError("give the phantom: plot_slice(phantom, ...)")
        df = self.table(protocol)
        col = [c for c in df.columns if c.startswith("weighted_Gy")] if (
            protocol is not None and quantity == "weighted") else ["total_Gy_per_min"]
        vals = dict(zip(df["organ_id"], df[col[0]]))
        if value is None:
            value = float(self.position["xyz".index(axis)])
        lab = "Weighted dose rate (Gy-Eq/min)" if "weighted" in col[0] else "Dose rate (Gy/min)"
        return phantom.plot_slice(axis, value, color_by="value", values=vals, value_label=lab,
                                  **kw)

    def summary(self, protocol=None) -> str:
        lines = [f"BNCT in {self.phantom_label or 'MRCP-' + self.sex}: "
                 f"{self.label or self.source_kind} beam at "
                 f"{tuple(round(float(p), 2) for p in self.position)} cm, "
                 + (f"angle {self.angle:g} deg, tilt {self.tilt or 0:g} deg"
                    if self.angle is not None or self.tilt is not None
                    else f"direction {self.direction}") + f", {self.current_mA:g} mA" + (" (loaded)" if self.cached else "")]
        df = self.table(protocol).head(5)
        col = [c for c in df.columns if c.startswith("weighted_Gy")] or ["total_Gy_per_min"]
        unit = "Gy-Eq/min" if protocol else "Gy/min"
        for _, r in df.iterrows():
            lines.append(f"  {r['organ']:<28s} {r[col[0]]:.3e} {unit}")
        if self.target is not None:
            t = self.target
            lines.append(f"tumor '{t.name}' at {t.center} cm: GTV r = {t.gtv_radius:g}, CTV +"
                         f"{t.ctv_margin:g}, PTV +{t.ptv_margin:g} cm")
            if protocol is not None and self.tumor_dose:
                tt = self.target_table(protocol).set_index("volume")
                for k in ("GTV", "CTV", "PTV"):
                    if "mean_GyEq_per_min" in tt.columns and tt.loc[k, "in_body"] > 0:
                        lines.append(f"  {k}: mean {tt.loc[k, 'mean_GyEq_per_min']:.3e}, "
                                     f"D90 {tt.loc[k, 'D90_GyEq_per_min']:.3e} Gy-Eq/min")
        if self.organ_mesh is not None and self.organ_mesh.dose:
            om = self.organ_mesh
            lines.append(f"organ dose mesh: {len(om.organ_ids())} organs, {om.resolution:g} cm "
                         "bins (organ_dvh_table, plot_organ_dvh)")
        if self.folder is not None:
            lines.append(f"run folder: {self.folder}")
        return "\n".join(lines)

    def report(self, protocol, minutes=None, path=None, n_organs: int = 10,
               sets=("bnct", "tg101"), peak: str = "max", limits=None) -> str:
        """Markdown dose report with what BNCT dosimetry papers report (IAEA 2023, section
        12.6; ICRU 83): set-up and proton charge, boron and RBE/CBE factors with the
        ``Gy (IsoE; ...)`` unit, tumor D98/D90/D50/D2, organ peaks and DVH statistics,
        normal-tissue limits, absorbed dose components, Monte Carlo details and the
        uncertainty. ``minutes=None`` uses the time at which the first limit of ``sets`` is
        reached; ``limits`` replaces the bundled limits. With ``path`` the report is also
        written to that file. See
        :func:`phitskit.bnct_report.bnct_report`."""
        from .bnct_report import bnct_report

        text = bnct_report(self, protocol, minutes, n_organs, sets, peak, limits)
        if path is not None:
            Path(path).write_text(text, encoding="utf-8")
        return text

    def __repr__(self):
        return f"<bnct_dose_result\n{self.summary()}>"

    def to_dataframe(self):
        """Raw per-proton values: one row per organ, ``<component>`` and
        ``<component>_rel_err_%`` (boron per ppm). Always holds all five scored components,
        ``other`` too, whatever ``include_other``."""
        import pandas as pd

        ids = sorted(self.organ_dose["photon"])
        df = pd.DataFrame({"organ_id": ids,
                           "organ": [self.organs[i].name if i in self.organs else "" for i in ids]})
        for c in BNCT_COMPONENTS:
            unit = "Gy_per_proton_per_ppm" if c == "boron" else "Gy_per_proton"
            df[f"{c}_{unit}"] = [self.organ_dose[c].get(i, (0, 0))[0] for i in ids]
            df[f"{c}_rel_err_%"] = [100 * self.organ_dose[c].get(i, (0, 0))[1] for i in ids]
        return df


deprecate_fields(bnct_dose_result, tumour_dose="tumor_dose", tumour_edges="tumor_edges")


# --------------------------------------------------------------------------- one call
def _fingerprint(beam, kind) -> str:
    h = hashlib.sha1(kind.encode())
    if kind == "dump":
        for k in ("maxcas", "maxbch", "bsa", "port_z"):
            h.update(str(getattr(beam, k, "")).encode())
        for k in ("e", "wt", "x", "y"):
            a = getattr(beam, k, None)
            if a is not None:
                h.update(np.ascontiguousarray(a).tobytes())
    elif callable(getattr(beam, "fingerprint", None)):          # neutron_beam
        h.update(beam.fingerprint().encode())
    else:
        h.update(np.asarray(beam.neutron, float).tobytes())
        if getattr(beam, "photon", None) is not None:
            h.update(np.asarray(beam.photon, float).tobytes())
    return h.hexdigest()


def _points_in_body(ph, edges) -> np.ndarray:
    """Boolean grid: is the center of each bin of the mesh ``edges`` inside a body element
    (an organ voxel, or a tetrahedron) of the phantom ``ph``."""
    cx, cy, cz = (0.5 * (e[1:] + e[:-1]) for e in edges)
    shape = (len(cx), len(cy), len(cz))
    if not hasattr(ph, "mesh"):                                  # voxel and ORNL phantoms
        X, Y, Z = np.meshgrid(cx, cy, cz, indexing="ij")
        p = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)
        i = np.floor((p - np.asarray(ph.origin, float)) / np.asarray(ph.spacing, float))
        i = i.astype(int)
        n = np.array(ph.labels.shape)
        ok = np.all((i >= 0) & (i < n), axis=1)
        out = np.zeros(len(p), bool)
        j = i[ok]
        out[ok] = ph.labels[j[:, 0], j[:, 1], j[:, 2]] > 0
        return out.reshape(shape)
    m = ph.mesh
    lo = np.array([cx[0], cy[0], cz[0]])
    hi = np.array([cx[-1], cy[-1], cz[-1]])
    out = np.zeros(shape, bool)
    centers = (cx, cy, cz)
    for s in range(0, len(m.tets), 1_000_000):
        v = np.asarray(m.nodes, float)[m.tets[s:s + 1_000_000]][..., -3:]
        vmin, vmax = v.min(1), v.max(1)
        near = np.all((vmax >= lo) & (vmin <= hi), axis=1)
        for t, a, b in zip(v[near], vmin[near], vmax[near]):
            rng = [np.flatnonzero((c >= a[k]) & (c <= b[k])) for k, c in enumerate(centers)]
            if any(len(r) == 0 for r in rng):
                continue
            I, J, K = np.meshgrid(*rng, indexing="ij")
            I, J, K = I.ravel(), J.ravel(), K.ravel()
            p = np.stack([cx[I], cy[J], cz[K]], axis=1)
            T = np.stack([t[1] - t[0], t[2] - t[0], t[3] - t[0]], axis=1)
            if abs(np.linalg.det(T)) < 1e-12:
                continue
            lam = np.linalg.solve(T, (p - t[0]).T).T
            inside = (lam >= -1e-9).all(1) & (lam.sum(1) <= 1 + 1e-9)
            out[I[inside], J[inside], K[inside]] = True
    return out


def _inside_body(sp, p, chunk=1_000_000) -> bool:
    """True if point ``p`` lies in a body element of the phantom (tetrahedron or voxel). Without
    a loaded MRCP mesh only the box of the PHITS samples is checked."""
    if np.any(p < sp.bounds[0]) or np.any(p > sp.bounds[1]):
        return False
    ph = sp.phantom
    if ph is None:
        return True
    if hasattr(ph, "mesh"):
        m = ph.mesh
        for s in range(0, len(m.tets), chunk):
            v = m.nodes[m.tets[s:s + chunk]]
            near = np.all((v.min(1) <= p) & (v.max(1) >= p), axis=1)
            if not near.any():
                continue
            v = v[near]
            T = np.stack([v[:, 1] - v[:, 0], v[:, 2] - v[:, 0], v[:, 3] - v[:, 0]], axis=2)
            ok = np.abs(np.linalg.det(T)) > 1e-12
            lam = np.linalg.solve(T[ok], (p - v[ok, 0])[..., None])[..., 0]
            if np.any((lam >= -1e-9).all(1) & (lam.sum(1) <= 1 + 1e-9)):
                return True
        return False
    i = np.floor((p - ph.origin) / ph.spacing).astype(int)
    return bool(ph.labels[tuple(np.clip(i, 0, np.array(ph.labels.shape) - 1))] > 0)


def _organ_mesh_edges(sp, organ_mesh, position, direction, tumor, size, resolution):
    """Edges of the organ dose mesh of a run, or None."""
    from .organ_mesh import organ_mesh_grid

    if organ_mesh is None or organ_mesh is False:
        return None
    if sp.phantom is None:
        if isinstance(organ_mesh, str) and organ_mesh == "auto":
            return None                                  # MRCP not loaded: organ means only
        raise ValueError("the organ dose mesh needs the loaded phantom")
    if isinstance(organ_mesh, str):
        if organ_mesh != "auto":
            raise ValueError("organ_mesh must be 'auto', a point (x, y, z) or None")
        if tumor is not None:
            center = np.asarray(tumor.center, float)
        else:
            d = _direction(direction)
            try:
                center = np.asarray(position) + (_skin_t(sp.phantom, position, d) + 5.0) * d
            except ValueError:
                warnings.warn("the beam axis misses the body: no organ dose mesh", stacklevel=3)
                return None
    else:
        center = np.asarray(organ_mesh, float)
        if center.shape != (3,):
            raise ValueError("organ_mesh must be 'auto', a point (x, y, z) or None")
    return organ_mesh_grid(sp.bounds, center, size, resolution)


_PHANTOM_DATA = {
    "mrcp": "ICRP Publication 145 mesh-type reference computational phantom (tissue "
            "compositions of ICRP 145/89)",
    "voxel": "ICRP Publication 110 voxel reference phantom (tissue compositions of ICRP 110)",
    "ornl": "ORNL stylized (MIRD-type) phantom (tissue compositions of its PHITS input)",
}


def _bsa_object(beam):
    """The BSA description (kansai_bsa, r_0223_bsa ...) behind a beam, or None."""
    for obj in (beam, getattr(beam, "bsa", None)):
        if obj is None:
            continue
        if hasattr(obj, "proton_energy"):
            return obj
        if isinstance(obj, str) and obj:
            from .bnct import load_bsa

            name = obj[4:] if obj.lower().startswith("bsa_") else obj
            try:
                return load_bsa(name.replace("_", "-"))
            except (ValueError, KeyError):
                continue
    return None


def _run_meta(run_dir, beam_in, beam, kind, sp, current_mA, cas_bch, extra) -> dict:
    """What a BNCT dose report needs about the set-up and the calculation."""
    from .beam_setup import _bsa_model

    bsa = _bsa_object(beam_in) or _bsa_object(beam)
    try:
        model = _bsa_model(beam_in) or _bsa_model(beam)
    except Exception:                                       # pragma: no cover - defensive
        model = None
    out = {"bsa": type(bsa).__name__ if bsa is not None else None,
           "proton_energy_MeV": getattr(bsa, "proton_energy", None),
           "current_mA": current_mA,
           "aperture_diameter_cm": (2 * float(model.port_radius) if model is not None else None),
           "source_kind": kind, "phantom_kind": sp.kind,
           "phantom_data": _PHANTOM_DATA.get(sp.kind, sp.kind),
           "maxcas": cas_bch[0], "maxbch": cas_bch[1],
           "source_protons": int(getattr(beam, "histories", 0) or 0) if kind == "dump" else None,
           "physics": "PHITS [T-Deposit] with mother (component split), kerma approximation "
                      "(negs = -1), no electron transport (e-mode = 0)",
           "code": "PHITS", "phits_version": None, "nuclear_data": None, "seconds": None}
    out.update(extra)
    po = Path(run_dir) / "phits.out"
    if po.exists():
        txt = po.read_text(errors="replace")[:200_000]
        m = re.search(r"Version\s*=\s*([\d.]+)", txt)
        out["phits_version"] = m.group(1) if m else None
        m = re.search(r"(JENDL[-\w.]*|ENDF/?B?[-\w.]*)", txt)
        out["nuclear_data"] = m.group(1) if m else None
    rec = Path(run_dir) / "phitskit_run.json"
    if rec.exists():
        try:
            out["seconds"] = json.loads(rec.read_text()).get("seconds")
        except ValueError:
            pass
    return out


@renamed_kwargs(tumour="tumor", tumour_resolution="tumor_resolution")
def simulate_bnct(beam, phantom, position=None, direction="+x", tumor=None, gap: float = 2.0,
                  histories: int | None = None, batches: int | None = None, boron_ref_ppm: float = 1.0,
                  map_plane="auto", map_resolution=0.5, map_thickness=2.0,
                  tumor_resolution=0.25, radius=None, current_mA=None, folder=None, name=None,
                  rerun=False, bsa_kwargs=None, phits_path=None, timeout=None, verbose=True,
                  angle=None, tilt=None, allow_collision: bool = False, threads: int | None = None,
                  outfield_keep: float = 1.0, outfield_radius: float | None = None,
                  reproducible: bool = False, organ_mesh="auto",
                  organ_mesh_size: float = 24.0, organ_mesh_resolution: float = 0.5,
                  boron_method: str | None = None, protocol=None, include_other: bool = False,
                  _spec_obj=None) -> bnct_dose_result:
    """Irradiate a phantom with a BNCT beam and read the organ (and tumor) dose components.

    Parameters
    ----------
    beam : the beam of either BSA (``pk.load_bsa("kansai")`` or
        ``pk.load_bsa("R-0223")``) as a dump (``phitskit.beam_dump`` or a saved
        ``.npz``), a :class:`phitskit.bsa_result`, or the BSA model itself (then
        :func:`phitskit.simulate_bsa` runs first, with ``bsa_kwargs``).
    phantom : any phitskit phantom: MRCP (:func:`phitskit.load_mrcp`), ICRP 110 voxel
        (:func:`phitskit.load_voxel`) or ORNL stylized (:func:`phitskit.load_ornl`).
    position : center of the beam port in phantom coordinates [cm], outside the phantom box.
        Default: aimed at the tumor center, ``gap`` cm from the skin (:func:`aim_beam`).
    direction : beam direction, ``"+x"`` ... ``"-z"`` or a vector.
    angle, tilt : beam angle and tilt in degrees, instead of ``direction`` (either one replaces
        it; see :func:`beam_direction`). Angle 0 = from the front (anterior), 90 = from the
        phantom's left, 180 = from the back, 270 = from its right; tilt raises the source
        towards the head (90 = vertex). Handy for scanning beam angles in a loop. With tilt 0
        the dose map (``map_plane="auto"``) is the axial plane through the beam axis.
    tumor : :class:`tumor_sphere`, optional: center, GTV radius and CTV/PTV margins. Adds a
        fine dose mesh around the PTV for target doses and DVHs.
    gap : air gap [cm] used when ``position`` is aimed automatically.
    histories : source particles. Spectrum beam: default 1,000,000. Dump: default the whole
        dump (``beam.histories`` source protons); a smaller number runs only the particles of
        the first ``histories`` protons (whole batches, see :meth:`phitskit.beam_dump.first`),
        for quick tests. Doses stay correctly scaled either way; only the errors grow.
    batches : int, optional
        Batches of a spectrum beam. PHITS reports its progress at the end of a batch. Default:
        10 to 50, by ``histories``. A dump keeps its own batches, and a short run of a dump
        (``histories``) is split into at least 10 (:meth:`phitskit.beam_dump.rebatch`). Neither
        default changes the settings id, so finished runs are still loaded.
    boron_ref_ppm, map_plane, map_resolution, map_thickness, tumor_resolution : see
        :func:`write_bnct_input`.
    radius : beam radius [cm] of a spectrum beam (default: the BSA aperture).
    current_mA : proton current (default: the BSA's nominal current, else 1 mA).
    allow_collision : by default a set-up where the BSA (its envelope cylinder, behind the
        port) cuts into the body is refused with :class:`phitskit.bsa_collision_error`, as it
        cannot be done in a real treatment; ``True`` runs it anyway. The check needs the
        loaded phantom and a beam that knows its BSA (dump, BSA model or bsa_result); see
        :func:`phitskit.beam_setup` to preview it.
    outfield_keep : dump beams only: fraction of the dump particles that leave the BSA face
        outside the beam aperture which are transported (Russian roulette, their weight is
        divided by ``outfield_keep``; see :meth:`phitskit.beam_dump.roulette`). 1 (default)
        transports all. The expected doses stay the same, but the errors of doses that come
        from the out-of-field leakage grow; the dose in and near the beam barely changes. Most
        dump particles are out of field (about 96 % for ``"R-0223"``), so e.g. 0.1
        runs several times faster. Speed/accuracy trade-off: check the errors.
    outfield_radius : radius [cm] on the BSA face beyond which ``outfield_keep`` applies
        (default: the aperture radius). Much of the tumor dose comes from particles that leave
        just outside the aperture, so a larger radius (e.g. 15-20 cm) keeps the tumor and DVH
        errors close to a full run while the far leakage is still thinned out.
    threads : OpenMP threads of PHITS (``$OMP``). None (default): all logical cores but two
        (:func:`phitskit.default_threads`; ``PHITSKIT_THREADS`` overrides it); 0 = all cores;
        1 = single thread.
        Also used for the BSA run when ``beam`` is a BSA model (unless ``bsa_kwargs`` sets it).
        Does not change the settings id, so a finished run is reused whatever ``threads``.
    reproducible : dump beams on several threads only. False (default): the threads read the
        dump in turn (PHITS ``idmpomp = 1``), which scales much better; repeated runs then
        differ within their statistical errors. True: PHITS hands each thread its own
        histories from a copy of the dump in memory (``idmpomp = 0``), so the numbers are the
        same whatever the thread count, but extra threads gain little.
    organ_mesh : the organ dose mesh for organ peak doses and DVHs
        (:meth:`bnct_dose_result.organ_dvh_table`, :meth:`~bnct_dose_result.plot_organ_dvh`):
        ``"auto"`` (default) centers it on the tumor, or without one on the beam axis 5 cm
        under the skin; a point ``(x, y, z)`` [cm] centers it there; None leaves it out. Needs
        the loaded phantom (each mesh bin is split among the organs by element volume).
    organ_mesh_size, organ_mesh_resolution : side of the mesh cube and bin size [cm] (at most
        80 bins per axis; the box is clipped to the phantom). The default 24 cm covers the
        head or the irradiated part of the trunk.
    boron_method : how the 10B enters the calculation.

        * ``"explicit"``: every organ material holds the concentration of ``protocol`` and the
          GTV is a region with the tumor concentration (in the tissue it lies in), so the
          neutrons absorbed by the boron are taken out of the field. One run per set of
          concentrations; RBE and CBE can still be changed afterwards. ORNL and MRCP phantoms.
        * ``"scaled"``: ``boron_ref_ppm`` (1 ppm) everywhere; the boron dose is scaled to the
          protocol afterwards. One run serves every concentration, but the dose is
          overestimated, more so at high concentrations and in large tumors.
        * None (default): ``"explicit"``, or ``"scaled"`` with a warning where explicit is not
          possible (ICRP 110 voxel phantoms; an MRCP phantom that is not loaded, with a tumor).
          A finished scaled run in ``folder`` with the same settings is loaded, with a warning,
          not overwritten.
    protocol : :class:`bnct_protocol` with the concentrations of an ``"explicit"`` run (default
        ``bnct_protocol()``: 25 ppm in blood, 87.5 ppm in the tumor). Evaluating the result with
        other concentrations gives a warning.
    include_other : count the ``other`` component, the neutron kerma of every nucleus except B, N
        and H (O, C, P, Ca ...), weighted with ``rbe_hydrogen``. False (default): it is nearly
        negligible and left out of every dose, table and figure. PHITS scores it either way, so
        the option does not change the settings id: finished runs are reused, and
        ``res.include_other = True`` switches a result without running PHITS again.
    folder, name, rerun : run folder (default ``phitskit_runs/bnct_<bsa>_<phantom>_<id>``); a
        finished run with the same settings is loaded unless ``rerun``. A run finished by
        phitskit < 0.12 (no organ dose mesh) is loaded as it is; ``rerun=True`` adds the mesh.

    Returns
    -------
    bnct_dose_result
        Organ tables (``table``), tumor statistics (``target_table``, ``dvh``,
        ``prescription_time``) and figures (``plot_organs``, ``plot_map``, ``plot_dvh``).

    Raises
    ------
    phitskit.phits_run_error
        If PHITS finishes without the expected outputs.
    """
    from .phits_io import resolve_threads, run_phits, set_threads
    from .simulate import DEFAULT_RUN_DIR, phits_run_error, _tail

    if boron_method is not None and boron_method not in BORON_METHODS:
        raise ValueError(f"boron_method must be one of {', '.join(map(repr, BORON_METHODS))}")
    threads = resolve_threads(threads)
    sp = _spec_obj or _spec(phantom)
    default_method = boron_method is None
    if default_method:
        why = ("the ICRP 110 voxel phantoms" if sp.kind == "voxel" else
               "an MRCP phantom that is not loaded (phantom=)"
               if sp.phantom is None and tumor is not None else None)
        boron_method = "scaled" if why else "explicit"
        if why:
            warnings.warn(f"boron_method='explicit' is not available for {why}: using 'scaled', "
                          "which overestimates the boron dose at high concentrations. Pass "
                          "boron_method='scaled' to silence this warning.", stacklevel=2)
    explicit = boron_method == "explicit"
    if explicit and protocol is None:
        protocol = bnct_protocol()
    angled = angle is not None or tilt is not None
    if angled:
        angle, tilt = float(angle or 0.0), float(tilt or 0.0)
        direction = beam_direction(angle, tilt)
        if map_plane == "auto" and tilt == 0.0:
            map_plane = "xy"           # coplanar beams all lie in the axial plane: same map view
    if tumor is not None and not isinstance(tumor, tumor_sphere):
        raise TypeError("tumor must be a tumor_sphere")
    if verbose:
        print(f"Preparing the BNCT run on {sp.label}: beam position, collision check and PHITS "
              "input. The progress bar appears when PHITS starts.", flush=True)
    if position is None:
        if tumor is None:
            raise ValueError("give position=, or a tumor to aim at")
        if sp.phantom is None:
            raise ValueError("aiming needs the loaded phantom (or give position=)")
        position = aim_beam(sp.phantom, tumor, direction, gap=gap)

    def _refuse_collision():
        if allow_collision or sp.phantom is None:
            return
        from .beam_setup import bsa_collision_error, _bsa_model, beam_setup

        model = _bsa_model(beam_in) or _bsa_model(beam)
        if model is None:
            return
        chk = beam_setup(model, sp.phantom, position=position, direction=direction,
                         radius=1.0, warn=False)
        if chk.collides:
            raise bsa_collision_error(
                f"the BSA cuts {-chk.clearance:.1f} cm into the body at angle "
                f"{chk.angle:g} deg, tilt {chk.tilt:g} deg (port "
                f"{tuple(round(float(p), 1) for p in position)} cm): this set-up is not "
                "possible. Change the angle or tilt, increase gap, check it with "
                "pk.beam_setup(...).plot(), or pass allow_collision=True.")

    beam_in = beam
    kind = _kind(beam)
    checked = kind == "bsa"
    if checked:
        _refuse_collision()                    # before the (long) BSA run
        from .bnct import simulate_bsa

        if verbose:
            print("The beam is a BSA model, so PHITS simulates the BSA first.", flush=True)
        beam = simulate_bsa(beam, phits_path=phits_path, verbose=verbose,
                            **({"threads": threads} | (bsa_kwargs or {})))
        kind = "spectrum"
    if kind == "dump":
        beam = _load_dump(beam)
        if histories is not None and hasattr(beam, "first") and int(histories) < beam.histories:
            n_all = beam.histories
            beam = beam.first(histories)
            if verbose:
                print(f"Using the first {beam.histories:,} of the {n_all:,} source protons in "
                      "the dump.", flush=True)
        if float(outfield_keep) != 1.0:
            n_all = len(beam)
            beam = beam.roulette(outfield_keep, radius=outfield_radius)
            if verbose:
                print(f"Out-of-field roulette (keep {outfield_keep:g}): transporting "
                      f"{len(beam):,} of {n_all:,} dump particles.", flush=True)
    position = tuple(float(p) for p in position)
    bounds = sp.bounds
    organ_edges = _organ_mesh_edges(sp, organ_mesh, position, direction, tumor,
                                    organ_mesh_size, organ_mesh_resolution)
    if _inside_body(sp, np.array(position)):
        raise ValueError(f"the beam port {position} is inside the body; move it out "
                         "(phitskit.aim_beam)")
    if current_mA is None:
        current_mA = float(getattr(beam, "current_mA", None) or 1.0)
    bsa_name = getattr(getattr(beam, "bsa", None), "RUN_NAME", None) or (
        beam.bsa if isinstance(getattr(beam, "bsa", None), str) else None) or "bsa"

    loading = boron_loading.build(sp, protocol, tumor) if explicit else None
    tum = None if tumor is None else [list(tumor.center), tumor.gtv_radius, tumor.ctv_margin,
                                       tumor.ptv_margin, tumor_resolution]
    # the key "tumour" (British) is kept so runs made by phitskit <= 0.11.0 are still found
    settings = json.dumps({"phantom": sp.label, "position": position, "direction": str(direction)
                           if isinstance(direction, str) else list(map(float, direction)),
                           "histories": int(1_000_000 if histories is None else histories),
                           # None keeps the default of phitskit < 0.16, so its runs are found
                           "batches": 10 if batches is None else int(batches),
                           "ref": boron_ref_ppm, "map": [str(map_plane), map_resolution,
                                                         map_thickness], "tumour": tum,
                           "radius": radius, "box": np.round(bounds, 4).tolist(), "kind": kind,
                           "beam": _fingerprint(beam, kind)}, sort_keys=True)
    if default_method and explicit and folder is not None and not rerun:
        # a finished scaled run in this folder (phitskit < 0.15) is loaded, not overwritten
        rec = Path(folder) / "phitskit_run.json"
        if rec.exists():
            had = json.loads(rec.read_text()).get("settings", {})
            same = json.loads(settings)
            if "boron" not in had and all(had.get(k) == v for k, v in same.items() if k != "beam"):
                warnings.warn(f"{folder} holds a finished run with boron_method='scaled': loading "
                              "it. Use another folder, or rerun=True, for 'explicit'.",
                              stacklevel=2)
                boron_method, explicit, loading = "scaled", False, None
    if loading is not None:
        settings = json.dumps(json.loads(settings) | {"ref": None, "boron": loading.key()},
                              sort_keys=True)
    legacy_key = hashlib.sha1(settings.encode()).hexdigest()     # phitskit < 0.12: no organ mesh
    if organ_edges is not None:
        settings = json.dumps(json.loads(settings) | {"organ_mesh": [
            [round(float(e[0]), 4), round(float(e[-1]), 4), len(e) - 1] for e in organ_edges]},
            sort_keys=True)
    key = hashlib.sha1(settings.encode()).hexdigest()
    beam_fp = json.loads(settings)["beam"]
    run_dir = Path(folder) if folder is not None else (
        DEFAULT_RUN_DIR / f"bnct_{name or bsa_name}_{sp.label}_{legacy_key[:6]}")
    done = run_dir / "phitskit_run.json"
    stem = "run"
    plane = _map_plane(direction, map_plane)
    edges = tumor.grid(tumor_resolution) if tumor is not None else None

    def load(cached):
        try:
            od, maps, td = read_bnct_doses(run_dir, stem, 1.0 if explicit else boron_ref_ppm)
            if tumor is not None and len(td) != len(BNCT_COMPONENTS):
                raise FileNotFoundError(f"{run_dir}: tumor tallies missing")
        except (FileNotFoundError, ValueError, IndexError) as e:
            raise phits_run_error(f"{e}\n\nLast lines of phits.out:\n{_tail(run_dir / 'phits.out')}") from None
        region = {}
        if loading is not None:                    # boron per ppm at the local concentration
            od, region = loading.organ_doses(od)
            if "boron" in td:
                v, e = td["boron"]
                td["boron"] = (v / loading.mesh_ppm(edges), e)
            if "boron" in maps:
                lo, hi = sp.bounds[0] - 0.1, sp.bounds[1] + 0.1
                m = maps["boron"]
                m.values = m.values / loading.map_ppm(m, _map_edges(
                    plane, lo, hi, position, map_resolution, map_thickness))
        om = None
        if organ_edges is not None:
            md = _read_organ_mesh(run_dir, stem, 1.0 if explicit else boron_ref_ppm)
            if md and loading is not None:
                v, e = md["boron"]
                md["boron"] = (v / loading.mesh_ppm(organ_edges), e)
            if md:
                from .organ_mesh import organ_dose_mesh, organ_mesh_fractions

                oid, b, v, tot = organ_mesh_fractions(sp.phantom, organ_edges,
                                                      cache=run_dir / "organ_mesh_fractions.npz")
                om = organ_dose_mesh(organ_edges, md, oid, b, v, tot)
        meta = _run_meta(run_dir, beam_in, beam, kind, sp, current_mA, batches_run(),
                         dict(map_plane=plane, map_resolution=map_resolution,
                              tumor_resolution=tumor_resolution if tumor is not None else None,
                              organ_mesh_resolution=om.resolution if om is not None else None,
                              boron_method=boron_method, radius=radius,
                              boron_ref_ppm=None if explicit else boron_ref_ppm))
        from .dump import shown_name

        return bnct_dose_result(od, sp.organs, maps, current_mA, sp.name, td, tumor, edges,
                              sp.label, position=position, direction=direction, source_kind=kind,
                              label=shown_name(bsa_name), folder=run_dir, cached=cached,
                              angle=angle if angled else None, tilt=tilt if angled else None,
                              organ_mesh=om, meta=meta, boron=loading, tumor_region=region,
                              phantom=sp.phantom, include_other=bool(include_other),
                              phantom_dir=(Path(sp.files["node"]).parent
                                           if sp.kind == "mrcp" else None))

    def maxcas_maxbch():
        if kind == "dump":
            return int(getattr(beam, "maxcas", 1)), int(getattr(beam, "maxbch", 1))
        n = int(1_000_000 if histories is None else histories)
        mb = batches if batches is not None else min(50, max(10, n // 20_000), n // 100)
        mb = max(1, int(mb))
        return int(math.ceil(n / mb)), mb

    def batches_run():
        """Histories per batch and batches of the run in ``run_dir``."""
        from .phits_io import _run_plan

        cas, bch, _ = _run_plan(run_dir / f"{stem}.inp")
        return (cas, bch) if cas and bch else maxcas_maxbch()

    old_key = json.loads(done.read_text()).get("key") if done.exists() else None
    if not rerun and old_key in (key, legacy_key):
        if verbose:
            print(f"Loading the finished run in {run_dir} (rerun=True to run PHITS again).")
            if old_key != key:
                print("This run has no organ dose mesh (made by phitskit < 0.12); rerun=True "
                      "adds organ peak doses and DVHs.")
        if old_key != key:
            organ_edges = None
        return load(True)
    if not checked:
        _refuse_collision()
    run_dir.mkdir(parents=True, exist_ok=True)
    for old in [done, *run_dir.glob(f"{stem}_*.out")]:
        old.unlink(missing_ok=True)
    # a dump is written once, into _dumps/ next to the run folders, and shared by every run
    # that uses it (the whole "R-0223" dump is 1.2 GB)
    dump_file = None
    if kind == "dump":
        tag = beam_fp[:12]
        if hasattr(beam, "rebatch"):           # a short run: enough batches to see it advance
            split = beam.rebatch(min(10, max(1, beam.histories // 100)))
            if split is not beam:
                beam, tag = split, f"{tag}_{split.maxbch}"
        dump_file = run_dir.parent / "_dumps" / f"{bsa_name}_{tag}"
        if verbose and not dump_file.with_name(dump_file.name + "_dmp.out").exists():
            print(f"Writing the {len(beam):,} dump particles for PHITS (once per dump) ...",
                  flush=True)
    for old in (run_dir / "source.out", run_dir / "source_dmp.out"):
        old.unlink(missing_ok=True)            # copies left by phitskit <= 0.10.5
    src = bnct_source(beam, position, direction, run_dir, radius, dump_file=dump_file,
                      reproducible=reproducible or threads is None or int(threads) == 1)
    maxcas, maxbch = maxcas_maxbch()
    inp = write_bnct_input(run_dir / f"{stem}.inp", src, sp.phantom, maxcas, maxbch, boron_ref_ppm,
                           position, direction, plane, map_resolution, map_thickness, tumor,
                           tumor_resolution, f"BNCT {bsa_name} beam in {sp.label}",
                           organ_mesh_edges=organ_edges, _spec_obj=sp, loading=loading)
    if verbose:
        print(f"Running PHITS: {kind} beam on {sp.label} in {run_dir} ...", flush=True)
    set_threads(inp, threads)
    t0 = time.time()
    run_phits(inp, phits_path=phits_path, timeout=timeout, label=f"BNCT {sp.label}")
    res = load(False)
    done.write_text(json.dumps({"key": key, "seconds": round(time.time() - t0, 1),
                                "settings": json.loads(settings) | {"beam": "..."}}, indent=1))
    res.meta["seconds"] = round(time.time() - t0, 1)
    if verbose:
        print(f"Done in {time.time() - t0:.0f} s.")
    return res


def simulate_bnct_mrcp(beam, sex="AM", position=None, direction="+y", histories: int | None = None,
                       batches: int | None = None, phantom=None, phits_path=None, phantom_dir=None,
                       **kw) -> bnct_dose_result:
    """:func:`simulate_bnct` on an MRCP phantom given by ``sex`` (``"AM"`` or ``"AF"``). The mesh
    need not be loaded beforehand (it is then read once to cut the beam path out of the mesh
    container); with ``phantom`` its exact bounding box is used and the beam can be aimed at a
    tumor. Other keywords as :func:`simulate_bnct`, such as ``angle`` and
    ``tilt``."""
    sp = _spec(phantom, sex, phits_path, phantom_dir)
    return simulate_bnct(beam, phantom, position, direction, histories=histories, batches=batches,
                         phits_path=phits_path, _spec_obj=sp, **kw)


# CamelCase names of phitskit < 0.16, kept as aliases
BNCTProtocol = bnct_protocol
TumorSphere = tumor_sphere
BNCTDoseResult = bnct_dose_result
