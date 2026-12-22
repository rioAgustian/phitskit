"""ORNL stylized (mathematical) phantoms in PHITS format.

The ORNL family (Cristy & Eckerman 1987; Eckerman, Cristy & Ryman 1996) describes the
body and organs with quadric surfaces: newborn, 1, 5, 10 and 15 years, adult female and
adult male. phitskit ships PHITS inputs of all seven, converted from the MCNP-4B input
files of Krstić & Nikezić (Comput. Phys. Commun. 176 (2007) 33), and evaluates their
surface/cell geometry directly, so every plot shows exactly the geometry PHITS will
transport through. Your own inputs can be used instead with ``ornl_dir=`` or ``file=``.

Expected layout (one folder per phantom, any letter case)::

    ORNL_phantoms/
        NEWB/NEWB_phits.inp
        Age01/Age01_phits.inp
        AGE05/AGE05_phits.inp   AGE10/...   AGE15/...
        AFEMALE/AFEMALE_phits.inp
        AMALE/AMALE_phits.inp

The geometry is voxelized once (default 0.2 cm) for 3D views and cached; planar cuts are
evaluated directly from the surfaces at their own, finer resolution.
"""
from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

import numpy as np

from .csg import parse_csg_input
from .organs import GROUP_COLORS, organ
from .paths import cache_dir
from .voxel import voxel_phantom

__all__ = ["ORNL_PHANTOMS", "bundled_ornl_dir", "ornl_file", "ornl_group", "organ_cells_of",
           "ornl_phantom", "load_ornl"]

# canonical name -> (aliases, description)
ORNL_PHANTOMS = {
    "NEWB":    (("newborn", "new", "0", "00", "age00"), "Newborn"),
    "AGE01":   (("1", "01", "age1", "1y"), "1 year"),
    "AGE05":   (("5", "05", "age5", "5y"), "5 years"),
    "AGE10":   (("10", "age10", "10y"), "10 years"),
    "AGE15":   (("15", "age15", "15y"), "15 years"),
    "AFEMALE": (("af", "female", "adult_female", "adultfemale"), "Adult female"),
    "AMALE":   (("am", "male", "adult_male", "adultmale"), "Adult male"),
}

_CACHE_VERSION = 2
_SOFT = "soft_tissue"
if _SOFT not in GROUP_COLORS:  # generic ORNL body tissue (muscle + fat lumped together)
    GROUP_COLORS[_SOFT] = "#D9A08A"
    from . import organs as _organs

    _organs.TISSUE_GROUPS.append(_SOFT)


def _canonical(name: str) -> str:
    key = str(name).strip().lower().replace("-", "").replace(" ", "")
    for canon, (aliases, _) in ORNL_PHANTOMS.items():
        if key == canon.lower() or key in aliases:
            return canon
    raise ValueError(f"Unknown ORNL phantom '{name}'. Choose from {list(ORNL_PHANTOMS)} "
                     "(aliases such as 'newborn', 5, 'AF', 'AM' also work).")


def bundled_ornl_dir() -> Path:
    """Folder of the ORNL phantom inputs shipped with phitskit (see its README for citations)."""
    return Path(__file__).resolve().parent / "data" / "ornl"


def ornl_file(name: str, ornl_dir=None) -> Path:
    """Path of ``<ornl_dir>/<NAME>/<NAME>_phits.inp`` (case-insensitive).

    ``ornl_dir`` defaults to the ``ORNL_PHANTOMS`` environment variable, then to the
    inputs bundled with phitskit (:func:`bundled_ornl_dir`).
    """
    canon = _canonical(name)
    d = ornl_dir or os.environ.get("ORNL_PHANTOMS") or bundled_ornl_dir()
    d = Path(d).expanduser()
    if not d.is_dir():
        raise FileNotFoundError(f"ORNL phantom folder not found: {d}")
    want = canon.lower().replace("age0", "age0")
    for sub in d.iterdir():
        if sub.is_dir() and sub.name.lower() == want:
            for f in sub.iterdir():
                if f.name.lower() == f"{want}_phits.inp":
                    return f
    raise FileNotFoundError(f"{canon}: expected {d}/{canon}/{canon}_phits.inp")


def ornl_group(name: str, material: str) -> str:
    """Tissue group of an ORNL cell from its comment and material comment."""
    n, m = name.lower(), material.lower()
    if "lung" in m or "lung" in n:
        return "lungs"
    if "skeleton" in m or "bone" in m:
        return "cortical_bone"
    rules = [
        ("skin", "skin"), ("breast", "breast"), ("brain", "brain/CNS"),
        ("thyroid", "glands"), ("thymus", "glands"), ("adrenal", "glands"),
        ("testes", "glands"), ("ovar", "glands"), ("uterus", "glands"),
        ("genitalia", "glands"),
        ("atrium", None), ("ventricle", None), ("heart", None),
        ("liver", "liver"), ("kidney", "kidneys"), ("spleen", "spleen"),
        ("pancreas", "pancreas"), ("bladder", None), ("esophagus", "GI_tract"),
        ("stomach", None), ("colon", None), ("intestine", None),
    ]
    for key, grp in rules:
        if key in n:
            if grp is not None:
                return grp
            contents = "content" in n
            if key in ("atrium", "ventricle", "heart"):
                return "blood" if contents else "heart"
            if key == "bladder" and "gall" not in n:
                return "urinary"
            return "GI_contents" if contents else "GI_tract"
    return _SOFT


def organ_cells_of(info) -> list:
    """Cells of a parsed input that are body tissue (not void, outer void, air or source)."""
    mats = info["materials"]
    out = []
    for c in info["model"].cells.values():
        mcom = mats.get(c.material, "").strip().lower()
        if c.material in (0, -1) or "air" in mcom or mcom == "source":
            continue
        if "source" in c.comment.lower() or "outside" in c.comment.lower():
            continue
        out.append(c)
    return out


class ornl_phantom(voxel_phantom):
    """An ORNL stylized phantom: CSG geometry plus a cached voxelization.

    Besides the :class:`~phitskit.voxel.voxel_phantom` attributes it holds ``model``
    (the evaluable :class:`~phitskit.csg.csg_model`), ``reference_volumes`` (the
    ``[Volume]`` section of the input) and ``check`` (overlap/gap statistics of the
    voxelization).
    """

    kind = "ornl"

    def __init__(self, labels, spacing, origin, organs, name, model, info, check, file):
        super().__init__(labels, spacing, origin, organs, sex=name, files={"inp": file})
        self.name = name
        self.model = model
        self.info = info
        self.check = check
        self.reference_volumes = info["volumes"]
        self.title = info["title"]

    @property
    def label(self) -> str:
        return f"ORNL-{self.name}"

    def __repr__(self):
        nx, ny, nz = self.labels.shape
        b = self.bounds
        return (f"<ornl_phantom {self.name} ({ORNL_PHANTOMS[self.name][1]}): "
                f"{len(self.organs)} organ cells, {len(self.model.surfaces)} surfaces, "
                f"voxelized {nx}x{ny}x{nz} at {self.spacing[0]:g} cm, "
                f"bbox x[{b[0,0]:.1f},{b[1,0]:.1f}] y[{b[0,1]:.1f},{b[1,1]:.1f}] "
                f"z[{b[0,2]:.1f},{b[1,2]:.1f}] cm>")

    # -------------------------------------------------------------- loading
    @classmethod
    def load(cls, name="AMALE", ornl_dir=None, resolution=0.2, cache=True, verbose=True,
             file=None):
        f = Path(file) if file else ornl_file(name, ornl_dir)
        canon = _canonical(name)
        info = parse_csg_input(f)
        model = info["model"]
        organ_cells = organ_cells_of(info)
        ids = [c.number for c in organ_cells]

        labels = origin = None
        cfile = None
        if cache:
            key = hashlib.md5(f.read_bytes() + f"{resolution}|{_CACHE_VERSION}".encode()
                              ).hexdigest()[:12]
            folder = Path(cache) if isinstance(cache, (str, os.PathLike)) else cache_dir()
            folder.mkdir(parents=True, exist_ok=True)
            cfile = folder / f"ORNL-{canon}_{key}.npz"
            if cfile.exists():
                if verbose:
                    print(f"[phitskit] loading cached voxelization {cfile}")
                d = np.load(cfile, allow_pickle=False)
                labels, origin = d["labels"], d["origin"]
                check = {k[6:]: d[k].item() for k in d.files if k.startswith("check_")}
                check = {k: (v if not isinstance(v, bytes) else v.decode()) for k, v in check.items()}
        if labels is None:
            if verbose:
                print(f"[phitskit] voxelizing {f.name} at {resolution} cm (first time only) ...")
            labels, origin, check = _voxelize(model, ids, resolution)
            if cfile is not None:
                np.savez_compressed(cfile, labels=labels, origin=origin,
                                    **{f"check_{k}": v for k, v in check.items()})
            if verbose and (check["overlap_voxels"] or check["undefined_voxels"]):
                print(f"[phitskit] geometry check: {check['overlap_voxels']} overlapping and "
                      f"{check['undefined_voxels']} undefined voxels. {check['overlap_pairs']}")

        spacing = np.full(3, float(resolution))
        dv = float(np.prod(spacing))
        counts = np.bincount(labels.ravel(), minlength=max(ids) + 1)
        organs = {}
        names_prev = ""
        for c in sorted(organ_cells, key=lambda c: c.line):
            nm = c.comment.strip() or f"cell {c.number}"
            if nm.lower() == "contents" and names_prev:
                nm = f"{names_prev} contents"
            names_prev = nm
            o = organ(id=c.number, name=nm, density=c.density, volume=float(counts[c.number]) * dv)
            o.group = ornl_group(nm, info["materials"].get(c.material, ""))
            organs[c.number] = o
        return cls(labels, spacing, origin, organs, canon, model, info, check, f)

    # -------------------------------------------------------------- exact cuts
    def slice_labels(self, axis="z", value=0.0, resolution=0.05):
        """Organ-ID image of the plane ``axis = value`` evaluated directly from the surfaces.

        Returns ``(labels2d, extent)`` with ``labels2d[row, col]`` for rows along the second
        in-plane axis (from its minimum) and ``extent`` for ``imshow(origin="lower")``.
        """
        ai = "xyz".index(axis)
        a, b = [i for i in range(3) if i != ai]
        lo, hi = self.bounds
        ua = np.arange(lo[a] + resolution / 2, hi[a], resolution)
        vb = np.arange(lo[b] + resolution / 2, hi[b], resolution)
        U, V = np.meshgrid(ua, vb)
        P = [None] * 3
        P[a], P[b] = U, V
        P[ai] = np.full_like(U, value)
        out = np.zeros(U.shape, np.uint16)
        m = self.model.evaluate(P[0], P[1], P[2], cells=list(self.organs))
        for n in self.organs:
            out[m[n] & (out == 0)] = n
        return out, (lo[a], lo[a] + len(ua) * resolution, lo[b], lo[b] + len(vb) * resolution)

    def refine_projection(self, lab, depth, view, extent, cells=None, substeps=8, span=1.5):
        """Re-evaluate the first surface along each ray of a voxel projection exactly.

        ``lab``/``depth``/``extent`` come from :func:`phitskit.render.voxel_project`. Rays
        are sampled from ``span`` voxels in front of the voxel hit to ``span`` voxels
        behind it in steps of 1/``substeps`` voxel, so organs thinner than a voxel (the
        ORNL skin, for example) are found again. Returns the refined ``(lab, depth)``.
        """
        from .render import VIEWS

        ua, usgn, va, da, dsgn = VIEWS[view]
        H, W = lab.shape
        u0, u1, v0, v1 = extent
        du, dv = (u1 - u0) / W, (v1 - v0) / H
        hit = lab >= 0
        rows, cols = np.nonzero(hit)
        if not len(rows):
            return lab, depth
        u = u0 + (cols + 0.5) * du
        v = v1 - (rows + 0.5) * dv
        d0 = depth[rows, cols]
        step = self.spacing[da] / substeps
        ids = list(cells) if cells is not None else list(self.organs)
        new_lab = np.full(len(rows), -1, np.int64)
        new_d = d0.copy()
        todo = np.ones(len(rows), bool)
        for t in np.arange(-span * substeps, span * substeps + 1) * step:
            if not todo.any():
                break
            idx = np.nonzero(todo)[0]
            P = [None] * 3
            P[ua] = u[idx] * usgn
            P[va] = v[idx]
            P[da] = (d0[idx] + t) * dsgn
            m = self.model.evaluate(P[0], P[1], P[2], cells=ids)
            for c in ids:
                got = m[c] & todo[idx]
                if got.any():
                    g = idx[got]
                    new_lab[g] = c
                    new_d[g] = d0[g] + t
                    todo[g] = False
        keep = new_lab >= 0
        lab = lab.copy()
        depth = depth.copy()
        lab[rows[keep], cols[keep]] = new_lab[keep]
        depth[rows[keep], cols[keep]] = new_d[keep]
        return lab, depth

    def volume_check(self):
        """Voxel volumes vs. the input's ``[Volume]`` section as a pandas DataFrame."""
        import pandas as pd

        rows = []
        for u, o in self.organs.items():
            ref = self.reference_volumes.get(u)
            rows.append(dict(id=u, name=o.name, voxel_cm3=o.volume, input_cm3=ref,
                             ratio=(o.volume / ref) if ref else np.nan))
        return pd.DataFrame(rows).set_index("id")


def _bbox(model, ids, step=1.0, world=((-60, 60), (-40, 40), (-110, 130))):
    xs, ys, zs = (np.arange(a + step / 2, b, step) for a, b in world)
    lo = np.full(3, np.inf)
    hi = np.full(3, -np.inf)
    for z in zs:
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        Z = np.full_like(X, z)
        m = model.evaluate(X, Y, Z, cells=ids)
        inside = np.zeros(X.shape, bool)
        for n in ids:
            inside |= m[n]
        if inside.any():
            ii = np.argwhere(inside)
            p = np.stack([xs[ii[:, 0]], ys[ii[:, 1]], np.full(len(ii), z)], 1)
            lo = np.minimum(lo, p.min(0))
            hi = np.maximum(hi, p.max(0))
    if not np.isfinite(lo).all():
        raise ValueError("no organ cells found inside the search box")
    return lo - 2 * step, hi + 2 * step


def _voxelize(model, ids, res):
    """Label grid of the organ cells; counts overlaps and undefined points."""
    lo, hi = _bbox(model, ids)
    n = np.ceil((hi - lo) / res).astype(int)
    origin = lo
    xs = origin[0] + (np.arange(n[0]) + 0.5) * res
    ys = origin[1] + (np.arange(n[1]) + 0.5) * res
    zs = origin[2] + (np.arange(n[2]) + 0.5) * res
    labels = np.zeros(tuple(n), np.uint16)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    all_cells = list(model.cells)
    overlap = undefined = 0
    pairs, where = {}, {}
    slab = max(1, int(2_000_000 // X.size))
    for k0 in range(0, n[2], slab):
        kk = zs[k0:k0 + slab]
        XX = np.repeat(X[..., None], len(kk), 2)
        YY = np.repeat(Y[..., None], len(kk), 2)
        ZZ = np.broadcast_to(kk, XX.shape)
        m = model.evaluate(XX, YY, ZZ, cells=all_cells)
        lab = np.zeros(XX.shape, np.uint16)
        hits = np.zeros(XX.shape, np.uint8)
        for c in all_cells:
            hits += m[c]
        for c in ids:
            lab[m[c] & (lab == 0)] = c
        ov = hits > 1
        if ov.any():
            overlap += int(ov.sum())
            inside = [c for c in all_cells if (m[c] & ov).any()]
            for i, c1 in enumerate(inside):
                for c2 in inside[i + 1:]:
                    k = int((m[c1] & m[c2]).sum())
                    if k:
                        pairs[(c1, c2)] = pairs.get((c1, c2), 0) + k
                        pts = np.argwhere(m[c1] & m[c2])[0]
                        where.setdefault((c1, c2), (float(XX[tuple(pts)]), float(YY[tuple(pts)]),
                                                    float(ZZ[tuple(pts)])))
        undefined += int((hits == 0).sum())
        labels[:, :, k0:k0 + slab] = lab
    check = {"overlap_voxels": overlap, "undefined_voxels": undefined,
             "total_voxels": int(np.prod(n)),
             "overlap_pairs": "; ".join(f"cells {a}&{b}: {k} voxels near "
                                        f"({where[(a, b)][0]:.1f}, {where[(a, b)][1]:.1f}, "
                                        f"{where[(a, b)][2]:.1f}) cm"
                                        for (a, b), k in sorted(pairs.items()))}
    return labels, origin, check


def load_ornl(name="AMALE", ornl_dir=None, resolution=0.2, cache=True, verbose=True, file=None):
    """Load an ORNL stylized phantom from its PHITS input.

    Parameters
    ----------
    name : str or int
        ``"NEWB"``, ``"AGE01"``, ``"AGE05"``, ``"AGE10"``, ``"AGE15"``, ``"AFEMALE"``,
        ``"AMALE"``; aliases such as ``"newborn"``, ``5``, ``"AF"`` and ``"AM"`` also work.
    ornl_dir : str or path, optional
        Folder with one sub-folder per phantom (``<NAME>/<NAME>_phits.inp``). Defaults to
        the ``ORNL_PHANTOMS`` environment variable, then to the inputs bundled with phitskit
        (converted from the MCNP files of Krstić & Nikezić 2007; cite them, see
        ``phitskit/data/ornl/README.md``).
    resolution : float
        Voxel size (cm) of the cached voxelization used for 3D views and volumes.
        Planar cuts are evaluated directly from the surfaces.
    cache : bool or str or path
        Cache the voxelization (``True``: user cache folder; a path: that folder).
    verbose : bool
        Print progress and geometry-check messages.
    file : str or path, optional
        Use this PHITS input directly instead of looking it up in ``ornl_dir``.

    Returns
    -------
    ornl_phantom
    """
    return ornl_phantom.load(name, ornl_dir=ornl_dir, resolution=resolution, cache=cache,
                            verbose=verbose, file=file)


# CamelCase names of phitskit < 0.16, kept as aliases
ORNLPhantom = ornl_phantom
