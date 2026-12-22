"""ICRP Publication 110 adult reference *voxel* phantoms as distributed with PHITS
(``<PHITS>/sample/icrp/voxel``: ``male.inp`` + ``male-lattice.inp``, ``female.inp`` +
``female-lattice.inp``).

The phantom is a PHITS repeated lattice (``lat=1``) of one unit voxel; every lattice
element holds a universe number equal to the ICRP 110 organ ID (1-141). The universe
used for the space around the body (555 in the PHITS files) is treated as outside.
"""
from __future__ import annotations

import ast
import hashlib
import operator
import os
import re
from pathlib import Path

import numpy as np

from .organs import organ
from .phantom import phantom_base
from .paths import cache_dir, find_phits_path

__all__ = ["ICRP110_ORGANS", "voxel_files", "read_voxel_input", "read_lattice",
           "voxel_phantom", "load_voxel"]

# ICRP Publication 110, Annex A: organ identification numbers of the adult phantoms.
ICRP110_ORGANS = {
    1: "adrenal_left", 2: "adrenal_right", 3: "ET1_basal_cells", 4: "ET2_basal_cells",
    5: "oral_mucosa_tongue", 6: "oral_mucosa_lips_and_cheeks", 7: "trachea",
    8: "bronchi", 9: "blood_vessels_head", 10: "blood_vessels_trunk",
    11: "blood_vessels_arms", 12: "blood_vessels_legs",
    13: "humeri_upper_cortical", 14: "humeri_upper_spongiosa",
    15: "humeri_upper_medullary_cavity", 16: "humeri_lower_cortical",
    17: "humeri_lower_spongiosa", 18: "humeri_lower_medullary_cavity",
    19: "ulnae_and_radii_cortical", 20: "ulnae_and_radii_spongiosa",
    21: "ulnae_and_radii_medullary_cavity", 22: "wrists_and_hand_bones_cortical",
    23: "wrists_and_hand_bones_spongiosa", 24: "clavicles_cortical",
    25: "clavicles_spongiosa", 26: "cranium_cortical", 27: "cranium_spongiosa",
    28: "femora_upper_cortical", 29: "femora_upper_spongiosa",
    30: "femora_upper_medullary_cavity", 31: "femora_lower_cortical",
    32: "femora_lower_spongiosa", 33: "femora_lower_medullary_cavity",
    34: "tibiae_fibulae_patellae_cortical", 35: "tibiae_fibulae_patellae_spongiosa",
    36: "tibiae_fibulae_patellae_medullary_cavity", 37: "ankles_and_foot_bones_cortical",
    38: "ankles_and_foot_bones_spongiosa", 39: "mandible_cortical",
    40: "mandible_spongiosa", 41: "pelvis_cortical", 42: "pelvis_spongiosa",
    43: "ribs_cortical", 44: "ribs_spongiosa", 45: "scapulae_cortical",
    46: "scapulae_spongiosa", 47: "cervical_spine_cortical",
    48: "cervical_spine_spongiosa", 49: "thoracic_spine_cortical",
    50: "thoracic_spine_spongiosa", 51: "lumbar_spine_cortical",
    52: "lumbar_spine_spongiosa", 53: "sacrum_cortical", 54: "sacrum_spongiosa",
    55: "sternum_cortical", 56: "sternum_spongiosa", 57: "cartilage_head",
    58: "cartilage_trunk", 59: "cartilage_arms", 60: "cartilage_legs", 61: "brain",
    62: "breast_left_adipose", 63: "breast_left_glandular", 64: "breast_right_adipose",
    65: "breast_right_glandular", 66: "eye_lens_left", 67: "eye_bulb_left",
    68: "eye_lens_right", 69: "eye_bulb_right", 70: "gall_bladder_wall",
    71: "gall_bladder_contents", 72: "stomach_wall", 73: "stomach_contents",
    74: "small_intestine_wall", 75: "small_intestine_contents",
    76: "ascending_colon_wall", 77: "ascending_colon_contents",
    78: "transverse_colon_wall_right", 79: "transverse_colon_contents_right",
    80: "transverse_colon_wall_left", 81: "transverse_colon_contents_left",
    82: "descending_colon_wall", 83: "descending_colon_contents",
    84: "sigmoid_colon_wall", 85: "sigmoid_colon_contents", 86: "rectum_wall",
    87: "heart_wall", 88: "blood_in_heart_chamber", 89: "kidney_left_cortex",
    90: "kidney_left_medulla", 91: "kidney_left_pelvis", 92: "kidney_right_cortex",
    93: "kidney_right_medulla", 94: "kidney_right_pelvis", 95: "liver",
    96: "lung_left_blood", 97: "lung_left_tissue", 98: "lung_right_blood",
    99: "lung_right_tissue", 100: "lymphatic_nodes_ET", 101: "lymphatic_nodes_thoracic",
    102: "lymphatic_nodes_head", 103: "lymphatic_nodes_trunk", 104: "lymphatic_nodes_arms",
    105: "lymphatic_nodes_legs", 106: "muscle_head", 107: "muscle_trunk",
    108: "muscle_arms", 109: "muscle_legs", 110: "oesophagus", 111: "ovary_left",
    112: "ovary_right", 113: "pancreas", 114: "pituitary_gland", 115: "prostate",
    116: "RST_head", 117: "RST_trunk", 118: "RST_arms", 119: "RST_legs",
    120: "salivary_glands_parotid", 121: "salivary_glands_submaxillary_and_sublingual",
    122: "skin_head", 123: "skin_trunk", 124: "skin_arms", 125: "skin_legs",
    126: "spinal_cord", 127: "spleen", 128: "teeth", 129: "testis_left",
    130: "testis_right", 131: "thymus", 132: "thyroid", 133: "tongue", 134: "tonsils",
    135: "ureter_left", 136: "ureter_right", 137: "urinary_bladder_wall",
    138: "urinary_bladder_contents", 139: "uterus", 140: "air_inside_body",
    141: "skin_at_top_and_bottom",
}

_SEX = {"AM": "male", "AF": "female"}

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos}


def _num(expr: str) -> float:
    """Evaluate a simple PHITS arithmetic expression such as ``-27.1399+0.001``."""
    def ev(n):  # noqa: D401 - small recursive evaluator
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.BinOp):
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp):
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError(expr)
    return ev(ast.parse(expr.replace("**", "^").replace("^", "**"), mode="eval").body)


def voxel_files(sex: str = "AM", voxel_dir=None, phits_path=None) -> dict[str, Path]:
    """Paths of the PHITS input and lattice file of an ICRP 110 voxel phantom."""
    sex = sex.upper()
    if sex not in _SEX:
        raise ValueError("sex must be 'AM' or 'AF'")
    d = Path(voxel_dir).expanduser() if voxel_dir else \
        find_phits_path(phits_path) / "sample" / "icrp" / "voxel"
    f = {"inp": d / f"{_SEX[sex]}.inp", "lattice": d / f"{_SEX[sex]}-lattice.inp"}
    missing = [str(p) for p in f.values() if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing voxel phantom files:\n  " + "\n  ".join(missing))
    return f


def _sections(lines):
    """``{section_name_lower: (first_line_index, end_index_exclusive)}`` of a PHITS input."""
    heads = [(i, re.match(r"^\s*\[\s*([^\]]+?)\s*\]", l).group(1).lower())
             for i, l in enumerate(lines) if re.match(r"^\s*\[\s*[^\]]+\]", l)]
    out = {}
    for k, (i, name) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out


def read_voxel_input(path) -> dict:
    """Parse the geometry of a PHITS voxel-phantom input (``male.inp`` / ``female.inp``).

    Returns a dict with ``shape`` (nx, ny, nz), ``spacing`` (dx, dy, dz) cm, ``origin``
    (lower corner, cm), ``cells`` ``{universe: {"cell", "mat", "density"}}``,
    ``outside`` (universe numbers of void cells), ``mat_names`` ``{mat: name}``,
    ``lattice_file`` and ``lines`` (1-based line ranges of the [Material],
    [Mat Name Color], organ-cell and [Volume] blocks, for ``infl:`` re-use).
    """
    path = Path(path)
    lines = path.read_text(errors="replace").splitlines()
    sec = _sections(lines)

    # ---- surfaces: plane positions
    surf = {}
    s0, s1 = sec["surface"]
    for l in lines[s0 + 1:s1]:
        t = l.split("$", 1)[0].split("#", 1)[0].split()
        if len(t) >= 3 and t[0].isdigit() and t[1].lower() in ("px", "py", "pz"):
            surf[int(t[0])] = (t[1].lower(), _num(t[2]))

    # ---- cells
    c0, c1 = sec["cell"]
    cells, outside = {}, []
    lat = None
    organ_first = organ_last = None
    for i in range(c0 + 1, c1):
        raw = lines[i]
        s = raw.split("$", 1)[0]
        if re.match(r"^\s*c\s", s, re.I) or not s.strip():
            continue
        m = re.match(r"^\s*(\d+)\s+(\d+)\s+(-?[0-9.Ee+-]+)?.*?\bu\s*=\s*(\d+)", s, re.I)
        if m and "lat" not in s.lower():
            u, mat = int(m.group(4)), int(m.group(2))
            if mat == 0:
                outside.append(u)
            else:
                cells[u] = {"cell": int(m.group(1)), "mat": mat,
                            "density": abs(float(m.group(3)))}
            organ_first = organ_first or i + 1
            organ_last = i + 1
            continue
        if re.search(r"\blat\s*=\s*1", s, re.I):
            geom = re.split(r"\b[a-z]+\s*=", s, maxsplit=1, flags=re.I)[0]
            toks = geom.split()
            planes = [abs(int(t)) for t in toks[2:] if re.fullmatch(r"-?\d+", t)]
            fill = None
            for j in range(i, min(i + 4, c1)):
                f = re.search(r"fill\s*=\s*(-?\d+)\s*:\s*(-?\d+)\s+(-?\d+)\s*:\s*(-?\d+)\s+"
                              r"(-?\d+)\s*:\s*(-?\d+)", lines[j], re.I)
                if f:
                    fill = [int(v) for v in f.groups()]
                    break
            infl = None
            for j in range(i, min(i + 5, c1)):
                g = re.search(r"infl:\s*\{\s*([^}]+?)\s*\}", lines[j], re.I)
                if g:
                    infl = g.group(1)
                    break
            lat = {"planes": planes, "fill": fill, "infl": infl, "line": i + 1}
    if lat is None or lat["fill"] is None:
        raise ValueError(f"{path}: no lat=1 cell with fill=a:b c:d e:f found")

    bounds = {"px": [], "py": [], "pz": []}
    for p in lat["planes"]:
        kind, val = surf[p]
        bounds[kind].append(val)
    lo = np.array([min(bounds[k]) for k in ("px", "py", "pz")])
    hi = np.array([max(bounds[k]) for k in ("px", "py", "pz")])
    f = lat["fill"]
    shape = (f[1] - f[0] + 1, f[3] - f[2] + 1, f[5] - f[4] + 1)
    spacing = hi - lo
    origin = lo - np.array([f[0], f[2], f[4]]) * spacing  # lattice index 0 sits at lo

    # ---- [Mat Name Color]
    mat_names = {}
    if "mat name color" in sec:
        a, b = sec["mat name color"]
        for l in lines[a + 1:b]:
            t = l.split("$", 1)[0].split()
            if len(t) >= 2 and t[0].lower() != "mat":
                r = re.fullmatch(r"\{?\s*(\d+)\s*-?\s*(\d+)?\s*\}?", t[0])
                if r:
                    lo_m = int(r.group(1))
                    hi_m = int(r.group(2)) if r.group(2) else lo_m
                    for mm in range(lo_m, hi_m + 1):
                        mat_names[mm] = t[1]

    rng = lambda name: (sec[name][0] + 2, sec[name][1]) if name in sec else None
    return {
        "shape": shape, "spacing": spacing, "origin": origin, "cells": cells,
        "outside": outside, "mat_names": mat_names, "lattice_file": lat["infl"],
        "lines": {"material": rng("material"), "mat name color": rng("mat name color"),
                  "organ cells": (organ_first, organ_last), "volume": rng("volume")},
    }


def read_lattice(path, shape) -> np.ndarray:
    """Read lattice universe numbers into an (nx, ny, nz) uint16 array.

    PHITS fills a lattice with x varying fastest, then y, then z. Repeat notation
    (``n R``) is not used by the ICRP files and is not supported.
    """
    try:
        import pandas as pd

        a = pd.read_csv(path, sep=r"\s+", header=None, engine="c", dtype=np.float32,
                        names=range(64)).to_numpy().ravel()
        a = a[~np.isnan(a)].astype(np.int64)
    except ImportError:  # pragma: no cover
        a = np.array(Path(path).read_text().split(), np.int64)
    n = int(np.prod(shape))
    if a.size != n:
        raise ValueError(f"{path}: expected {n} lattice values {tuple(shape)}, found {a.size}")
    return a.reshape(shape[2], shape[1], shape[0]).transpose(2, 1, 0).astype(np.uint16).copy()


class voxel_phantom(phantom_base):
    """An ICRP 110 adult voxel phantom (``"AM"`` or ``"AF"``).

    ``labels[i, j, k]`` is the organ ID of the voxel whose lower corner is
    ``origin + (i, j, k) * spacing`` (cm). Outside voxels are 0.
    """

    kind = "voxel"

    def __init__(self, labels, spacing, origin, organs, sex="AM", files=None, geometry=None):
        self.labels = labels
        self.spacing = np.asarray(spacing, float)
        self.origin = np.asarray(origin, float)
        self.organs = organs
        self.sex = sex
        self.files = files or {}
        self.geometry = geometry or {}

    @classmethod
    def load(cls, sex="AM", phits_path=None, voxel_dir=None, cache=True, verbose=True):
        """Load from a PHITS installation; same arguments as :func:`load_voxel`."""
        f = voxel_files(sex, voxel_dir=voxel_dir, phits_path=phits_path)
        geo = read_voxel_input(f["inp"])
        labels = None
        cfile = None
        if cache:
            st = f["lattice"].stat()
            key = hashlib.md5(f"{f['lattice'].resolve()}|{st.st_size}|{st.st_mtime_ns}"
                              .encode()).hexdigest()[:12]
            folder = Path(cache) if isinstance(cache, (str, os.PathLike)) else cache_dir()
            folder.mkdir(parents=True, exist_ok=True)
            cfile = folder / f"ICRP110-{sex.upper()}_{key}.npz"
            if cfile.exists():
                if verbose:
                    print(f"[phitskit] loading cached voxels {cfile}")
                labels = np.load(cfile)["labels"]
        if labels is None:
            if verbose:
                print(f"[phitskit] reading {f['lattice'].name} (first time only) ...")
            labels = read_lattice(f["lattice"], geo["shape"])
            for u in geo["outside"]:
                labels[labels == u] = 0
            if cfile is not None:
                np.savez_compressed(cfile, labels=labels)
        dv = float(np.prod(geo["spacing"]))
        counts = np.bincount(labels.ravel(), minlength=max(ICRP110_ORGANS) + 1)
        organs = {}
        for u, c in sorted(geo["cells"].items()):
            organs[u] = organ(id=u, name=ICRP110_ORGANS.get(u, f"Organ_{u}"),
                              density=c["density"], volume=float(counts[u]) * dv
                              if u < len(counts) else 0.0)
        return cls(labels, geo["spacing"], geo["origin"], organs, sex=sex.upper(),
                   files=f, geometry=geo)

    # ------------------------------------------------------------ geometry
    def __repr__(self):
        b = self.bounds
        nx, ny, nz = self.labels.shape
        return (f"<voxel_phantom {self.sex} (ICRP 110): {nx}x{ny}x{nz} voxels of "
                f"{self.spacing[0]:.4f}x{self.spacing[1]:.4f}x{self.spacing[2]:.4f} cm, "
                f"{len(self.organs)} organs/tissues, bbox x[{b[0,0]:.1f},{b[1,0]:.1f}] "
                f"y[{b[0,1]:.1f},{b[1,1]:.1f}] z[{b[0,2]:.1f},{b[1,2]:.1f}] cm>")

    @property
    def bounds(self) -> np.ndarray:
        """``[[xmin, ymin, zmin], [xmax, ymax, zmax]]`` of the lattice in cm."""
        return np.vstack([self.origin, self.origin + self.spacing * self.labels.shape])

    @property
    def voxel_volume(self) -> float:
        """Volume of one voxel in cm³."""
        return float(np.prod(self.spacing))

    def tag_volumes(self) -> dict[int, float]:
        """Volume of every organ from voxel counts, ``{organ_id: cm³}``."""
        c = np.bincount(self.labels.ravel())
        return {u: float(c[u]) * self.voxel_volume for u in np.nonzero(c)[0].tolist() if u}

    def centers(self, axis: str) -> np.ndarray:
        """Voxel-center coordinates (cm) along ``axis`` (``"x"``, ``"y"`` or ``"z"``)."""
        a = "xyz".index(axis)
        return self.origin[a] + (np.arange(self.labels.shape[a]) + 0.5) * self.spacing[a]

    def index_of(self, axis: str, value: float) -> int:
        """Lattice index of the voxel plane containing coordinate ``value`` (clipped to the grid)."""
        a = "xyz".index(axis)
        i = int(np.floor((value - self.origin[a]) / self.spacing[a]))
        return int(np.clip(i, 0, self.labels.shape[a] - 1))

    def left_right_check(self, min_volume=0.5):
        """Volume of every organ on the phantom's right (x < 0) and left (x > 0) side.

        Paired organs (lungs, kidneys, thyroid lobes, ...) and midline organs should be close
        to symmetric; a large ratio in an organ that should be symmetric points to an error
        in a surface definition. Returns a pandas DataFrame sorted by asymmetry.
        """
        import pandas as pd

        xc = self.centers("x")
        right = np.bincount(self.labels[xc < 0].ravel(), minlength=65536)
        left = np.bincount(self.labels[xc > 0].ravel(), minlength=65536)
        dv = self.voxel_volume
        rows = []
        for u, o in self.organs.items():
            r, l_ = right[u] * dv, left[u] * dv
            if r + l_ < min_volume:
                continue
            rows.append(dict(id=u, name=o.name, right_cm3=r, left_cm3=l_,
                             left_over_right=l_ / r if r else np.inf))
        df = pd.DataFrame(rows).set_index("id")
        dev = np.abs(np.log(df["left_over_right"].replace(0, 1e-9).astype(float)))
        return df.assign(_dev=dev).sort_values("_dev", ascending=False).drop(columns="_dev")

    def mask_volume(self, include=None, exclude=None, include_groups=None, exclude_groups=None):
        """Boolean (nx, ny, nz) array of selected voxels (outside always excluded)."""
        sel = np.zeros(max(max(self.organs), int(self.labels.max())) + 1, bool)
        ids = list(include or []) + (self.ids_in_groups(include_groups) if include_groups else [])
        if ids:
            sel[ids] = True
        else:
            sel[list(self.organs)] = True
        exc = list(exclude or []) + (self.ids_in_groups(exclude_groups) if exclude_groups else [])
        if exc:
            sel[exc] = False
        sel[0] = False
        return sel[self.labels]


def load_voxel(sex="AM", phits_path=None, voxel_dir=None, cache=True, verbose=True):
    """Load an ICRP 110 adult voxel phantom shipped with PHITS.

    Parameters
    ----------
    sex : {"AM", "AF"}
        Adult male (``male.inp``) or adult female (``female.inp``).
    phits_path : str or path, optional
        PHITS root folder. Defaults to ``$PHITSPATH``, then common install locations.
    voxel_dir : str or path, optional
        Folder holding ``male.inp`` and ``male-lattice.inp`` directly; overrides ``phits_path``.
    cache : bool or str or path
        ``True`` keeps a compressed binary copy of the lattice in the user cache folder,
        a path uses that folder, ``False`` disables caching.
    verbose : bool
        Print progress messages.

    Returns
    -------
    voxel_phantom
    """
    return voxel_phantom.load(sex, phits_path=phits_path, voxel_dir=voxel_dir,
                             cache=cache, verbose=verbose)


# CamelCase names of phitskit < 0.16, kept as aliases
VoxelPhantom = voxel_phantom
