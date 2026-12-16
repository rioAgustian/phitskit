"""BNCT dosimetry in the ICRP 145 mesh-type phantoms (MRCP).

A beam from a beam shaping assembly (BSA) irradiates an MRCP phantom, and PHITS scores the
absorbed dose of every organ split into the BNCT dose components. They are then weighted with
RBE and CBE factors for a boron uptake protocol, without running PHITS again.

>>> import phitskit as pk
>>> am = pk.load_mrcp("AM")
>>> pos = pk.aim_beam(am, target="brain", direction="+x", gap=2.0)    # port 2 cm from the skin
>>> res = pk.simulate_bnct_mrcp(pk.load_bsa("kansai"), "AM", position=pos, direction="+x")
>>> proto = pk.BNCTProtocol(blood_ppm=25.0)                           # BPA, typical factors
>>> res.table(proto)                                                  # Gy and Gy-Eq per organ
>>> res.treatment_time(limit=12.0, organ="skin", protocol=proto)      # minutes
>>> res.plot_organs(proto); res.plot_map("weighted", proto)

The beam
--------
``beam`` of :func:`simulate_bnct_mrcp` can be

* a **dump** (phase-space) source at the exit face of the BSA: any object with a
  ``source(path, position=, direction=)`` method that writes the PHITS dump files and returns the
  ``[Source]`` lines, such as ``phitskit.BeamDump``, or the path of a saved dump (``.npz``). This
  is the accurate option: the angular, spatial and energy distributions of every neutron and
  photon are kept, and tallies are per source proton.
* a :class:`phitskit.BSAResult` (a finished :func:`phitskit.simulate_bsa` run): its port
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

The organ materials of the phantom get a uniform reference 10B concentration
(``boron_ref_ppm``, 1 ppm by default, too little to perturb the neutron field); the boron dose of
each organ is then scaled to the concentration of the protocol. This is the usual treatment
planning approach: one transport run serves any concentration, tumour-to-blood ratio and CBE.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .naming import label_key

__all__ = ["BNCT_COMPONENTS", "BNCTProtocol", "BNCTDoseResult", "aim_beam", "bnct_source",
           "spectrum_source", "write_bnct_mrcp_input", "read_bnct_doses", "simulate_bnct_mrcp"]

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
class BNCTProtocol:
    """Boron uptake and biological weighting of a BNCT treatment.

    The defaults are common values for **BPA** (boronophenylalanine) in head-and-neck and brain
    BNCT (Coderre and Morris, Radiat. Res. 151 (1999) 1): 25 ppm in blood, tumour-to-blood 3.5,
    CBE 1.3 for normal tissue (2.5 skin, 4.9 mucosa) and 3.8 for tumour, RBE 3.2 for the
    nitrogen and fast-neutron (hydrogen) doses and 1.0 for photons. Every value is a field you
    can change, e.g. ``BNCTProtocol(blood_ppm=20, tumour_to_blood=4.0, rbe_hydrogen=2.5)``.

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
        RBE of the hydrogen (and ``other``) neutron dose, the nitrogen dose and the photon dose.
        3.2 by default; the PHITS BNCT sample uses 2.5.
    tumour_to_blood, cbe_tumour : float
        Boron ratio and CBE of the tumour (BPA: 3.5 and 3.8).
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
    tumour_to_blood: float = 3.5
    cbe_tumour: float = 3.8

    def __post_init__(self):
        if self.blood_ppm < 0:
            raise ValueError("blood_ppm must not be negative")

    def ppm(self, organ) -> float:
        """10B concentration [ppm] of an :class:`phitskit.Organ`."""
        return self.blood_ppm * _match(self.tissue_to_blood, organ, self.default_ratio)

    def cbe_for(self, organ) -> float:
        return _match(self.cbe, organ, self.default_cbe)

    def factors(self, organ=None, tumour: bool = False) -> dict:
        """Multipliers of each component's absorbed dose (boron per ppm) for one organ, so that
        ``sum(factor * dose)`` is the weighted dose in Gy-Eq. ``organ=None`` uses the defaults."""
        if tumour:
            boron = self.cbe_tumour * self.tumour_to_blood * self.blood_ppm
        elif organ is None:
            boron = self.default_cbe * self.default_ratio * self.blood_ppm
        else:
            boron = self.cbe_for(organ) * self.ppm(organ)
        return {"boron": boron, "nitrogen": self.rbe_nitrogen, "hydrogen": self.rbe_hydrogen,
                "other": self.rbe_hydrogen, "photon": self.rbe_photon}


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


def aim_beam(phantom, target, direction="+x", gap: float = 2.0, radius: float = 2.0,
             chunk: int = 1_000_000) -> np.ndarray:
    """Beam port position so that the beam axis passes through ``target`` and the port is
    ``gap`` cm in front of the body surface.

    Parameters
    ----------
    phantom : :class:`phitskit.MRCPPhantom`
    target : organ name, part of a name, tissue group, organ ID(s), or a point ``(x, y, z)``.
        An organ target is its volume-weighted centroid.
    direction : beam direction, ``"+x"`` ... ``"-z"`` or a vector.
    gap : air gap [cm] between the port and the skin, measured along the axis.
    radius : the body surface is the most upstream vertex of the tetrahedra whose centre lies
        within ``radius`` cm of the axis.

    Returns
    -------
    numpy.ndarray
        ``(x, y, z)`` of the centre of the beam port [cm], for :func:`simulate_bnct_mrcp`.
    """
    d = _direction(direction)
    mesh = phantom.mesh
    nodes, tets = mesh.nodes, mesh.tets
    if np.ndim(target) == 1 and len(target) == 3 and not isinstance(target, str):
        point = np.asarray(target, float)
    else:
        ids = _organ_ids(phantom, target)
        sel = np.flatnonzero(np.isin(mesh.tags, ids))
        if not len(sel):
            raise ValueError(f"{target!r} has no tetrahedra in this phantom")
        p = nodes[tets[sel]]                                            # (n, 4, 3)
        a, b, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]
        vol = np.abs(np.einsum("ij,ij->i", a, np.cross(b, c))) / 6.0
        point = (p.mean(axis=1) * vol[:, None]).sum(0) / vol.sum()
    t_min = np.inf
    for s in range(0, len(tets), chunk):
        p = nodes[tets[s:s + chunk]] - point                            # (n, 4, 3)
        cen = p.mean(axis=1)
        t = cen @ d
        m = np.linalg.norm(cen - t[:, None] * d, axis=1) <= radius
        if m.any():                                                     # most upstream vertex
            t_min = min(t_min, float((p[m] @ d).min()))
    if not np.isfinite(t_min):
        raise ValueError("the beam axis misses the phantom")
    return point + (t_min - gap) * d


# --------------------------------------------------------------------------- sources
def spectrum_source(result, position, direction="+z", radius=None) -> str:
    """``[Source]`` lines of a parallel disc beam with the port spectra of a BSA run.

    ``result`` is a :class:`phitskit.BSAResult`. The disc has the aperture radius of the BSA
    (or ``radius`` cm), its centre at ``position``, and the beam travels along ``direction``.
    Neutrons and photons are two weighted sub-sources; ``totfact`` is the number of particles
    per source proton crossing the aperture (fluence x area), so every tally is per proton.
    """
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
    raise TypeError("beam must be a dump (BeamDump or .npz path), a BSAResult or a BSA model")


def _load_dump(beam):
    if isinstance(beam, (str, Path)):
        import phitskit

        BeamDump = getattr(phitskit, "BeamDump", None)
        if BeamDump is None:
            raise ImportError("this phitskit has no dump support (phitskit.BeamDump); install a "
                              "version with it, or pass a BSAResult / BSA model instead")
        return BeamDump.load(beam)
    return beam


def bnct_source(beam, position, direction="+z", folder=".", radius=None) -> str:
    """``[Source]`` lines for :func:`write_bnct_mrcp_input` from a dump or a BSA result.

    A dump is written as PHITS dump files ``<folder>/source.out`` and ``source_dmp.out``.
    """
    kind = _kind(beam)
    if kind == "dump":
        beam = _load_dump(beam)
        return beam.source(Path(folder) / "source", position=tuple(position), direction=direction)
    if kind == "spectrum":
        return spectrum_source(beam, position, direction, radius)
    raise TypeError("run the BSA first (phitskit.simulate_bsa) or use simulate_bnct_mrcp")


# --------------------------------------------------------------------------- input
def _add_boron(material_text: str, ppm: float) -> str:
    """Add ``ppm`` (mass) of 10B to every ``MAT[n]`` of an MRCP material file."""
    out, blocks = [], 0
    lines = material_text.splitlines()
    for i, line in enumerate(lines):
        out.append(line)
        if re.match(r"^\s*MAT\[\s*\d+\s*\]", line, re.I):
            # the composition (next lines up to the next comment/MAT/mt line) must be by mass
            j = i + 1
            while j < len(lines) and re.match(r"^\s*\d+\s+[-+0-9.Ee]+\s*$", lines[j]):
                if float(lines[j].split()[1]) > 0:
                    raise ValueError(f"line {j + 1}: atom fractions; phitskit adds 10B by mass")
                j += 1
            out.append(f"     5010   {-ppm * 1e-6:.6e}      $ 10B, {ppm:g} ppm (phitskit BNCT)")
            blocks += 1
    if not blocks:
        raise ValueError("no MAT[n] found in the material file")
    return "\n".join(out) + "\n"


def _map_plane(direction, plane):
    if plane in (None, False):
        return None
    if plane != "auto":
        if plane not in ("xy", "xz", "yz"):
            raise ValueError("map_plane must be 'auto', 'xy', 'xz', 'yz' or None")
        return plane
    d = np.abs(_direction(direction))
    return {0: "xz", 1: "yz", 2: "xz"}[int(np.argmax(d))]


def write_bnct_mrcp_input(path, source: str, sex="AM", phantom=None, phits_path=None,
                          phantom_dir=None, maxcas=100000, maxbch=10, boron_ref_ppm=1.0,
                          position=(0.0, 0.0, 0.0), direction="+z", map_plane="auto",
                          map_resolution=0.5,
                          map_thickness=2.0, itetra=0, title=None) -> Path:
    """Write a PHITS input for BNCT organ doses in an MRCP phantom.

    Parameters
    ----------
    path : the ``.inp`` file; a boron-loaded copy of the phantom materials is written next to
        it (``MRCP-<sex>_B10.material``) and every tally is named ``<stem>_<component>...``.
    source : ``[Source]`` lines (:func:`bnct_source`).
    maxcas, maxbch : histories per batch and batches (ignored by PHITS for a dump source).
    boron_ref_ppm : 10B added to every organ [ppm]; results are given per ppm.
    position, direction : beam port centre and beam direction, used to place the dose map
        through the beam axis.
    map_plane : ``"auto"`` (the plane holding the beam axis and the body axis), ``"xz"``,
        ``"yz"``, ``"xy"`` or ``None`` (no map).
    map_resolution, map_thickness : map bin size and slab thickness [cm].

    Notes
    -----
    Tallies (``unit = 0``, Gy per source):

    * ``<stem>_<component>_reg.out``: mean absorbed dose of every organ (``mesh = reg``),
    * ``<stem>_<component>_map.out``: the dose map, when ``map_plane`` is set,

    for each component of :data:`BNCT_COMPONENTS`.
    """
    from .paths import mrcp_files

    path = Path(path)
    stem = path.stem
    sex = sex.upper()
    f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
    pdir = f["cell"].parent.as_posix()
    if phantom is not None:
        bmin, bmax = np.asarray(phantom.mesh.bounds, float)
    else:                                  # box of the PHITS samples
        bmin = np.array([-37.8854, -24.56301, -98.00236])
        bmax = -bmin
    lo, hi = bmin - 0.1, bmax + 0.1
    lo2, hi2 = lo - 0.2, hi + 0.2

    mat_name = f"MRCP-{sex}_B10.material"
    path.parent.mkdir(parents=True, exist_ok=True)
    (path.parent / mat_name).write_text(
        _add_boron(f["material"].read_text(errors="replace"), boron_ref_ppm))
    cells = []
    for line in f["cell"].read_text(errors="replace").splitlines():
        if "tfile" in line.lower():
            line = re.sub(r"tfile\s*=\s*\S+", f"tfile={pdir}/MRCP-{sex}", line, flags=re.I)
        if not line.lstrip().startswith("$ CELLS"):
            cells.append(line)

    L = [f"[ Title ]\n{title or f'BNCT organ doses in MRCP-{sex}'} {_TITLE_TAG}\n",
         "[ Parameters ]",
         " icntl    =          0",
         f" maxcas   = {int(maxcas):>10d}",
         f" maxbch   = {int(maxbch):>10d}",
         " negs     =         -1       $ kerma approximation (no electron transport)",
         " e-mode   =          0",
         " itetvol  =          0",
         " ntetelem =       2000",
         " maxbnk   =    1000000",
         f" itetra   = {int(itetra):>10d}",
         " file(6)  =  phits.out",
         "",
         "[ Source ]",
         source.rstrip(),
         "",
         "[ Material ]",
         f"infl:{{{mat_name}}}",
         "",
         "[ Surface ]",
         f"  10  rpp {lo[0]:.5f} {hi[0]:.5f} {lo[1]:.5f} {hi[1]:.5f} {lo[2]:.5f} {hi[2]:.5f}",
         f"  20  rpp {lo2[0]:.5f} {hi2[0]:.5f} {lo2[1]:.5f} {hi2[1]:.5f} {lo2[2]:.5f} {hi2[2]:.5f}",
         "  90  so  1000.0",
         "",
         "[ Cell ]"] + cells + [""]

    plane = _map_plane(direction, map_plane)
    for comp, (part, mother, label) in BNCT_COMPONENTS.items():
        head = ["[ T-Deposit ]", f"    title = {label} dose"]
        tail = ([f"   mother = {mother[0]}", f"            {mother[1]}"] if mother else []) + [
            f"     part = {part}", "     unit = 0                $ Gy/source", "   output = dose"]
        L += head + ["     mesh = reg", "      reg = all", "     axis = reg",
                     f"     file = {stem}_{comp}_reg.out"] + tail + [""]
        if plane:
            L += head + _map_mesh(plane, lo, hi, position, map_resolution, map_thickness) + [
                f"     file = {stem}_{comp}_map.out"] + tail + ["   epsout = 0", ""]
    L.append("[ End ]")
    path.write_text("\n".join(L) + "\n")
    return path


def _map_mesh(plane, lo, hi, position, res, thick):
    normal = ({"x", "y", "z"} - set(plane)).pop()
    out = ["     mesh = xyz"]
    for i, a in enumerate("xyz"):
        if a == normal:
            c = float(position[i])
            out += [f"   {a}-type = 2", f"     {a}min = {c - thick / 2:.4f}",
                    f"     {a}max = {c + thick / 2:.4f}", f"       n{a} = 1"]
        else:
            n = max(1, int(round((hi[i] - lo[i]) / res)))
            out += [f"   {a}-type = 2", f"     {a}min = {lo[i]:.4f}", f"     {a}max = {hi[i]:.4f}",
                    f"       n{a} = {n}"]
    out.append(f"     axis = {plane}")
    return out


# --------------------------------------------------------------------------- results
def read_bnct_doses(folder, stem="run", ref_ppm=1.0) -> tuple[dict, dict]:
    """``(organ, maps)`` from a finished run: ``organ[component] = {organ_id: (Gy, rel_err)}``
    per source (boron per ppm of 10B) and ``maps[component] = phitskit.Map`` when present."""
    from .phits_io import read_tdeposit_reg
    from .tally import read_tally

    folder = Path(folder)
    organ, maps = {}, {}
    for comp in BNCT_COMPONENTS:
        f = folder / f"{stem}_{comp}_reg.out"
        if not f.exists():
            raise FileNotFoundError(f"{f}: tally file not found (did PHITS run and finish?)")
        d = read_tdeposit_reg(f)
        if comp == "boron":
            d = {k: (v / ref_ppm, e) for k, (v, e) in d.items()}
        organ[comp] = d
        m = folder / f"{stem}_{comp}_map.out"
        if m.exists():
            t = read_tally(m)
            if t.maps:
                mp = t.maps[0]
                if comp == "boron":
                    mp.values = mp.values / ref_ppm
                maps[comp] = mp
    return organ, maps


@dataclass
class BNCTDoseResult:
    """Organ doses of a BNCT irradiation of an MRCP phantom.

    ``organ_dose[component][organ_id] = (Gy per source proton, relative error)``; the boron
    component is **per ppm of 10B**. ``maps`` holds the dose maps (:class:`phitskit.Map`, same
    units). ``current_mA`` converts per-proton values to rates.
    """

    organ_dose: dict
    organs: dict
    maps: dict = field(default_factory=dict)
    current_mA: float = 1.0
    sex: str = "AM"
    position: tuple = (0.0, 0.0, 0.0)
    direction: object = "+z"
    source_kind: str = "dump"
    label: str = ""
    folder: Path | None = None
    cached: bool = False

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

    def components(self, organ, protocol=None, tumour=False) -> dict:
        """Dose rates [Gy/min] of each component in ``organ`` (name, group, part of a name or
        ID; several organs are averaged by mass). With a ``protocol`` the boron dose is for its
        concentration (else per ppm) and ``weighted`` gives the Gy-Eq/min of each component."""
        orgs = self._organ(organ)
        if not orgs:
            raise KeyError(organ)
        out = {}
        for comp in BNCT_COMPONENTS:
            v, e = self._mean(orgs, comp)
            out[comp] = (v * self.rate, e)
        if protocol is not None:
            ppm = (protocol.tumour_to_blood * protocol.blood_ppm if tumour else
                   sum(protocol.ppm(o) * (o.mass or 1) for o in orgs) / sum(o.mass or 1 for o in orgs))
            out["boron"] = (out["boron"][0] * ppm, out["boron"][1])
            fac = protocol.factors(orgs[0] if len(orgs) == 1 else None, tumour=tumour)
            if not tumour and len(orgs) > 1:      # mass-weighted CBE x concentration
                fac["boron"] = sum(protocol.cbe_for(o) * protocol.ppm(o) * (o.mass or 1)
                                   for o in orgs) / sum(o.mass or 1 for o in orgs)
            fac["boron"] = fac["boron"] / ppm if ppm else 0.0          # CBE only
            out["weighted"] = {c: out[c][0] * fac[c] for c in BNCT_COMPONENTS}
        return out

    def table(self, protocol=None, minutes: float | None = None, min_dose: float = 0.0):
        """One row per organ: absorbed dose of each component, total, and (with a protocol) the
        RBE/CBE-weighted dose. Rates in Gy/min and Gy-Eq/min, or doses for ``minutes`` of
        irradiation. Without a protocol the boron column is per ppm of 10B and excluded from
        the total."""
        import pandas as pd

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
            for comp in BNCT_COMPONENTS:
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
                row["weighted_rel_err"] = math.sqrt(err2) / wtot if wtot > 0 else 0.0
            rows.append(row)
        df = pd.DataFrame(rows)
        if min_dose and len(df):
            df = df[df[f"total_{unit}"] >= min_dose]
        key = [c for c in df.columns if c.startswith("weighted_Gy")] or [f"total_{unit}"]
        return df.sort_values(key[0], ascending=False).reset_index(drop=True)

    def tumour(self, host, protocol) -> dict:
        """Dose rates of a tumour inside ``host`` (organ or group): the physical components of
        the host with the tumour boron concentration and CBE of ``protocol``."""
        return self.components(host, protocol, tumour=True)

    def weighted_rate(self, organ, protocol, tumour=False) -> float:
        """Weighted dose rate [Gy-Eq/min] in ``organ``."""
        return float(sum(self.components(organ, protocol, tumour)["weighted"].values()))

    def treatment_time(self, limit: float, organ, protocol, tumour=False) -> float:
        """Irradiation time [min] at which the mean weighted dose of ``organ`` reaches
        ``limit`` Gy-Eq. Organ means are lower than the peak dose; use a small organ or the
        dose map for a peak-dose constraint."""
        r = self.weighted_rate(organ, protocol, tumour)
        if r <= 0:
            raise ValueError(f"no dose in {organ!r}")
        return limit / r

    # ---- maps
    def map(self, quantity="weighted", protocol=None, tumour=False):
        """``(values, a, b, (alabel, blabel))``: a map in Gy/min (absorbed component, boron per
        ppm without a protocol) or ``"weighted"`` Gy-Eq/min for normal tissue (the protocol's
        default ratio and CBE) or, with ``tumour=True``, for tumour at every point."""
        if not self.maps:
            raise ValueError("this run has no dose maps (map_plane=None)")
        if quantity == "weighted":
            if protocol is None:
                raise ValueError("a weighted map needs a protocol")
            fac = protocol.factors(None, tumour=tumour)
            vals = sum(self.maps[c].values * fac[c] for c in BNCT_COMPONENTS)
        elif quantity == "total":
            vals = sum(self.maps[c].values for c in BNCT_COMPONENTS if c != "boron")
            if protocol is not None:
                vals = vals + self.maps["boron"].values * protocol.blood_ppm * protocol.default_ratio
        else:
            vals = self.maps[quantity].values
            if quantity == "boron" and protocol is not None:
                vals = vals * protocol.blood_ppm * (protocol.tumour_to_blood if tumour
                                                    else protocol.default_ratio)
        m = self.maps["photon"]
        return vals * self.rate, m.x, m.y, (m.xlabel, m.ylabel)

    # ---- plots
    def plot_organs(self, protocol, n: int = 12, organs=None, ax=None, minutes=None):
        """Stacked horizontal bars of the weighted dose (rate) of each component, for the ``n``
        organs with the highest weighted dose (or the listed ``organs``)."""
        import matplotlib.pyplot as plt

        df = self.table(protocol, minutes)
        if organs is not None:
            keep = {o.id for k in organs for o in self._organ(k)}
            df = df[df["organ_id"].isin(keep)]
        df = df.head(n).iloc[::-1]
        if ax is None:
            _, ax = plt.subplots(figsize=(7.5, 0.38 * len(df) + 1.4))
        left = np.zeros(len(df))
        unit = "Gy_per_min" if minutes is None else "Gy"
        for comp in BNCT_COMPONENTS:
            fac = np.array([protocol.factors(self.organs[i])[comp] for i in df["organ_id"]])
            ppm = np.array([protocol.ppm(self.organs[i]) for i in df["organ_id"]])
            w = df[f"{comp}_{unit}"].to_numpy() * (fac / ppm if comp == "boron" else fac)
            ax.barh(df["organ"], w, left=left, color=COMPONENT_COLORS[comp], height=0.62,
                    edgecolor="white", linewidth=1.0, label=comp)
            left += w
        ax.set_xlabel("Weighted dose " + ("rate (Gy-Eq/min)" if minutes is None
                                          else f"after {minutes:g} min (Gy-Eq)")
                      + f", {self.current_mA:g} mA")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", color="0.9", lw=0.6)
        ax.set_axisbelow(True)
        ax.legend(frameon=False, ncol=5, loc="lower center", bbox_to_anchor=(0.5, 1.0),
                  fontsize="small")
        return ax

    def plot_map(self, quantity="weighted", protocol=None, tumour=False, ax=None, cmap="inferno",
                 log=False):
        """Dose map through the beam axis (see :meth:`map`)."""
        import matplotlib as mpl
        import matplotlib.pyplot as plt

        v, x, y, (xl, yl) = self.map(quantity, protocol, tumour)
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
        plt.colorbar(im, ax=ax, label=lab + (", tumour" if tumour else ""), shrink=0.8)
        return ax

    def plot_slice(self, phantom, axis="z", value=None, protocol=None, quantity="weighted",
                   **kw):
        """Colour the organs of a phantom cut by their mean dose rate (weighted with a
        protocol, else total absorbed). ``value`` defaults to the beam port coordinate."""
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
        lines = [f"BNCT in MRCP-{self.sex}: {self.label or self.source_kind} beam at "
                 f"{tuple(round(float(p), 2) for p in self.position)} cm, direction "
                 f"{self.direction}, {self.current_mA:g} mA" + (" (loaded)" if self.cached else "")]
        df = self.table(protocol).head(5)
        col = [c for c in df.columns if c.startswith("weighted_Gy")] or ["total_Gy_per_min"]
        unit = "Gy-Eq/min" if protocol else "Gy/min"
        for _, r in df.iterrows():
            lines.append(f"  {r['organ']:<28s} {r[col[0]]:.3e} {unit}")
        if self.folder is not None:
            lines.append(f"run folder: {self.folder}")
        return "\n".join(lines)

    def __repr__(self):
        return f"<BNCTDoseResult\n{self.summary()}>"

    def to_dataframe(self):
        """Raw per-proton values: one row per organ, ``<component>`` and ``<component>_rel_err``
        (boron per ppm)."""
        import pandas as pd

        ids = sorted(self.organ_dose["photon"])
        df = pd.DataFrame({"organ_id": ids,
                           "organ": [self.organs[i].name if i in self.organs else "" for i in ids]})
        for c in BNCT_COMPONENTS:
            unit = "Gy_per_proton_per_ppm" if c == "boron" else "Gy_per_proton"
            df[f"{c}_{unit}"] = [self.organ_dose[c].get(i, (0, 0))[0] for i in ids]
            df[f"{c}_rel_err"] = [self.organ_dose[c].get(i, (0, 0))[1] for i in ids]
        return df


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
    else:
        h.update(np.asarray(beam.neutron, float).tobytes())
        if getattr(beam, "photon", None) is not None:
            h.update(np.asarray(beam.photon, float).tobytes())
    return h.hexdigest()


def simulate_bnct_mrcp(beam, sex="AM", position=(0.0, -40.0, 80.0), direction="+y",
                       histories: int = 1_000_000, batches: int = 10, phantom=None,
                       boron_ref_ppm: float = 1.0, map_plane="auto", map_resolution=0.5,
                       map_thickness=2.0, radius=None, current_mA=None, folder=None,
                       name=None, rerun=False, bsa_kwargs=None, phits_path=None,
                       phantom_dir=None, timeout=None, verbose=True) -> BNCTDoseResult:
    """Irradiate an MRCP phantom with a BNCT beam and read the organ dose components.

    Parameters
    ----------
    beam : a dump (``phitskit.BeamDump`` or a saved ``.npz``), a :class:`phitskit.BSAResult`
        or a BSA model (then :func:`phitskit.simulate_bsa` runs first, with ``bsa_kwargs``).
    sex : ``"AM"`` or ``"AF"``.
    position : centre of the beam port in phantom coordinates [cm] (:func:`aim_beam` finds
        one). It must lie outside the phantom box.
    direction : beam direction, ``"+x"`` ... ``"-z"`` or a vector.
    histories, batches : source particles for a spectrum beam (a dump is run once, whole).
    phantom : the loaded :class:`phitskit.MRCPPhantom`, optional (exact box and organ table).
    boron_ref_ppm, map_plane, map_resolution, map_thickness : see
        :func:`write_bnct_mrcp_input`.
    radius : beam radius [cm] of a spectrum beam (default: the BSA aperture).
    current_mA : proton current (default: the BSA's nominal current, else 1 mA).
    folder, name, rerun : run folder (default ``phitskit_runs/bnct_<name>_<id>``); a finished
        run with the same settings is loaded unless ``rerun``.

    Returns
    -------
    BNCTDoseResult

    Raises
    ------
    phitskit.PHITSRunError
        If PHITS finishes without the expected outputs.
    """
    from .organs import build_organ_table
    from .paths import mrcp_files
    from .phits_io import run_phits
    from .simulate import DEFAULT_RUN_DIR, PHITSRunError, _tail

    kind = _kind(beam)
    if kind == "bsa":
        from .bnct import simulate_bsa

        beam = simulate_bsa(beam, phits_path=phits_path, verbose=verbose, **(bsa_kwargs or {}))
        kind = "spectrum"
    if kind == "dump":
        beam = _load_dump(beam)
    sex = sex.upper()
    position = tuple(float(p) for p in position)
    f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
    organs = phantom.organs if phantom is not None else build_organ_table(f["cell"], f["material"])
    bounds = (np.asarray(phantom.mesh.bounds) if phantom is not None else
              np.array([[-37.8854, -24.56301, -98.00236], [37.8854, 24.56301, 98.00236]]))
    if np.all((np.array(position) > bounds[0] - 0.5) & (np.array(position) < bounds[1] + 0.5)):
        raise ValueError(f"the beam port {position} is inside the phantom box; move it outside "
                         "(phitskit.aim_beam)")
    if current_mA is None:
        current_mA = float(getattr(beam, "current_mA", None) or 1.0)
    bsa_name = getattr(getattr(beam, "bsa", None), "RUN_NAME", None) or (
        beam.bsa if isinstance(getattr(beam, "bsa", None), str) else None) or "bsa"

    settings = json.dumps({"sex": sex, "position": position, "direction": str(direction)
                           if isinstance(direction, str) else list(map(float, direction)),
                           "histories": int(histories), "batches": int(batches),
                           "ref": boron_ref_ppm, "map": [str(map_plane), map_resolution,
                                                         map_thickness],
                           "radius": radius, "box": bounds.round(4).tolist(), "kind": kind,
                           "beam": _fingerprint(beam, kind)}, sort_keys=True)
    key = hashlib.sha1(settings.encode()).hexdigest()
    run_dir = Path(folder) if folder is not None else (
        DEFAULT_RUN_DIR / f"bnct_{name or bsa_name}_{sex}_{key[:6]}")
    done = run_dir / "phitskit_run.json"
    stem = "run"
    plane = _map_plane(direction, map_plane)

    def load(cached):
        try:
            od, maps = read_bnct_doses(run_dir, stem, boron_ref_ppm)
        except (FileNotFoundError, ValueError, IndexError) as e:
            raise PHITSRunError(f"{e}\n\nLast lines of phits.out:\n{_tail(run_dir / 'phits.out')}") from None
        return BNCTDoseResult(od, organs, maps, current_mA, sex, position, direction, kind,
                              bsa_name, run_dir, cached)

    if not rerun and done.exists() and json.loads(done.read_text()).get("key") == key:
        if verbose:
            print(f"Loading the finished run in {run_dir} (rerun=True to run PHITS again).")
        return load(True)
    run_dir.mkdir(parents=True, exist_ok=True)
    for old in [done, *run_dir.glob(f"{stem}_*.out")]:
        old.unlink(missing_ok=True)
    src = bnct_source(beam, position, direction, run_dir, radius)
    if kind == "dump":
        maxcas, maxbch = int(getattr(beam, "maxcas", 1)), int(getattr(beam, "maxbch", 1))
    else:
        maxbch = max(1, int(batches))
        maxcas = int(math.ceil(int(histories) / maxbch))
    inp = write_bnct_mrcp_input(run_dir / f"{stem}.inp", src, sex, phantom, phits_path, phantom_dir,
                                maxcas, maxbch, boron_ref_ppm, position, direction, plane,
                                map_resolution,
                                map_thickness, title=f"BNCT {bsa_name} beam in MRCP-{sex}")
    if verbose:
        print(f"Running PHITS: {kind} beam on MRCP-{sex} in {run_dir} ...", flush=True)
    t0 = time.time()
    run_phits(inp, phits_path=phits_path, timeout=timeout)
    res = load(False)
    done.write_text(json.dumps({"key": key, "seconds": round(time.time() - t0, 1),
                                "settings": json.loads(settings) | {"beam": "..."}}, indent=1))
    if verbose:
        print(f"Done in {time.time() - t0:.0f} s.")
    return res
