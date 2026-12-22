"""Peak doses and dose-volume histograms (DVHs) of the organs of a BNCT run.

The organ tallies of :func:`phitskit.simulate_bnct` (``[T-Deposit] mesh = reg``) give the
**mean** dose of every organ. BNCT is prescribed on the **maximum** dose of the organs at risk
(normal brain, oral mucosa, skin, lens; IAEA, *Advances in BNCT*, 2023, section 11.3), and
ICRU Report 83 asks for dose-volume statistics (near-maximum D2%, median D50%, near-minimum
D98%). For these, ``simulate_bnct`` adds an **organ dose mesh**: a ``[T-Deposit] mesh = xyz``
box (24 cm, 0.5 cm bins by default) around the tumor, or around the beam axis 5 cm under the
skin, scoring the same five dose components. Each bin is split among the organs by the volume
of the phantom elements (tetrahedra or voxels) whose center lies in it, so every organ in the box
gets its own DVH, weighted with its own boron concentration and CBE.

>>> res = pk.simulate_bnct(beam, ph, angle=90, tilt=30, tumor=tum)          # organ_mesh="auto"
>>> res.organ_dvh_table(proto, minutes=40)        # mean, max, D0.1cc, D1cc, D2, D50, D98
>>> res.plot_organ_dvh(proto, minutes=40)         # DVH of the organs with the highest doses
>>> res.plot_organ_dvh(proto, organs=["brain", "lens", "skin"], cumulative=False)

Limitations
-----------
* The peak is the highest **bin** dose (0.5 cm bins by default), not a point dose. Bins that
  straddle two tissues (skin and air, mucosa and an air cavity) hold the dose averaged over the
  bin, so thin organs (skin, mucosa) can be underestimated; ``organ_mesh_resolution=0.25`` and a
  smaller ``organ_mesh_size`` improve it at the cost of statistics.
* The single highest bin has the largest statistical error and is biased upwards by noise;
  D0.1cc and D1cc (the lowest dose in the hottest 0.1 and 1 cm3) are more robust.
* Only the part of an organ inside the box is covered (``coverage`` column); the organ mean of
  the region tally covers the whole organ.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

__all__ = ["organ_dose_mesh", "organ_mesh_grid", "organ_mesh_fractions"]

DEFAULT_SIZE = 24.0
DEFAULT_RESOLUTION = 0.5
MAX_BINS = 80


@dataclass
class organ_dose_mesh:
    """The organ dose mesh of a BNCT run.

    ``edges = (ex, ey, ez)`` bin edges [cm]; ``dose[component] = (values[ix, iy, iz], rel_err)``
    in Gy per source proton (boron per ppm of 10B); ``organ_id``, ``bin`` (flat index of
    ``values``) and ``volume`` [cm3] list, for every organ and bin they share, the organ volume in
    that bin; ``total_volume[organ_id]`` is the organ's whole volume in the phantom.
    """

    edges: tuple
    dose: dict = field(default_factory=dict)
    organ_id: np.ndarray = None
    bin: np.ndarray = None
    volume: np.ndarray = None
    total_volume: dict = field(default_factory=dict)
    _flat: dict = field(default_factory=dict, repr=False)

    def flat(self, component):
        """``(values, rel_err)`` of a component as flat arrays (index = ``bin``)."""
        if component not in self._flat:
            v, e = self.dose[component]
            self._flat[component] = (np.ravel(v), np.ravel(e))
        return self._flat[component]

    def mesh_volume(self, organ_id) -> float:
        """Volume [cm3] of an organ inside the mesh."""
        return float(self.volume[self.organ_id == organ_id].sum())

    def coverage(self, organ_id) -> float:
        """Part of an organ's volume that lies inside the mesh."""
        tot = self.total_volume.get(int(organ_id), 0.0)
        return self.mesh_volume(organ_id) / tot if tot > 0 else 0.0

    @property
    def resolution(self) -> float:
        return float(np.diff(self.edges[0])[0])

    @property
    def shape(self) -> tuple:
        return tuple(len(e) - 1 for e in self.edges)

    def organ_ids(self) -> list[int]:
        return sorted(set(int(i) for i in np.unique(self.organ_id)))


def _uniform_edges(lo, hi, resolution, max_bins=MAX_BINS):
    out = []
    for a, b in zip(lo, hi):
        n = int(math.ceil((b - a) / resolution - 1e-9))
        n = max(1, min(n, max_bins))
        res = (b - a) / n
        out.append(a + res * np.arange(n + 1))
    return tuple(out)


def organ_mesh_grid(bounds, center, size=DEFAULT_SIZE, resolution=DEFAULT_RESOLUTION,
                    max_bins=MAX_BINS):
    """Edges of the organ dose mesh: a cube of side ``size`` [cm] around ``center``, clipped to
    the phantom ``bounds`` (``[[xmin, ymin, zmin], [xmax, ymax, zmax]]``), in bins of about
    ``resolution`` cm (at most ``max_bins`` per axis; the bins grow if needed)."""
    lo_b, hi_b = (np.asarray(b, float) for b in bounds)
    c = np.asarray(center, float)
    size = np.broadcast_to(np.asarray(size, float), (3,))
    lo = np.maximum(c - size / 2, lo_b)
    hi = np.minimum(c + size / 2, hi_b)
    if np.any(hi - lo <= 0):
        raise ValueError(f"the organ mesh around {tuple(np.round(c, 2))} cm misses the phantom")
    return _uniform_edges(lo, hi, resolution, max_bins)


def _elements(phantom, chunk=1_000_000):
    """Yield ``(organ_ids, centers, volumes)`` of every body element of a phantom."""
    if hasattr(phantom, "mesh"):
        m = phantom.mesh
        for s in range(0, len(m.tets), chunk):
            p = m.nodes[m.tets[s:s + chunk]].astype(np.float64)
            a, b, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]
            vol = np.abs(np.einsum("ij,ij->i", a, np.cross(b, c))) / 6.0
            yield np.asarray(m.tags[s:s + chunk]).astype(np.int64), p.mean(axis=1), vol
        return
    lab = phantom.labels
    sp, o = np.asarray(phantom.spacing, float), np.asarray(phantom.origin, float)
    flat = lab.ravel()
    nz = np.flatnonzero(flat > 0)
    dv = float(np.prod(sp))
    for s in range(0, len(nz), chunk):
        idx = np.stack(np.unravel_index(nz[s:s + chunk], lab.shape), axis=1)
        yield flat[nz[s:s + chunk]].astype(np.int64), o + (idx + 0.5) * sp, np.full(len(idx), dv)


def organ_mesh_fractions(phantom, edges, cache=None):
    """``(organ_id, bin, volume, total_volume)`` of a phantom on the mesh ``edges`` (see
    :class:`organ_dose_mesh`). Each element (tetrahedron or voxel) counts in the bin of its center.
    ``cache``: an ``.npz`` file to reuse."""
    h = hashlib.sha1(b"".join(np.asarray(e, float).tobytes() for e in edges))
    # the phantom too, so a run folder reused for another phantom does not mix them
    h.update(f"{getattr(phantom, 'kind', '')}|{getattr(phantom, 'name', '')}|"
             f"{getattr(phantom, 'sex', '')}|{len(getattr(phantom, 'organs', {}))}".encode())
    key = h.hexdigest()
    if cache is not None and Path(cache).exists():
        z = np.load(cache)
        if str(z["key"]) == key:
            tot = dict(zip(z["tot_id"].tolist(), z["tot_vol"].tolist()))
            return z["organ_id"], z["bin"], z["volume"], tot
    ex, ey, ez = (np.asarray(e, float) for e in edges)
    shape = (len(ex) - 1, len(ey) - 1, len(ez) - 1)
    nb = int(np.prod(shape))
    keys, vols, tot = [], [], {}
    for ids, cen, vol in _elements(phantom):
        u, inv = np.unique(ids, return_inverse=True)
        for i, v in zip(u.tolist(), np.bincount(inv, weights=vol).tolist()):
            tot[i] = tot.get(i, 0.0) + v
        ix = np.searchsorted(ex, cen[:, 0], side="right") - 1
        iy = np.searchsorted(ey, cen[:, 1], side="right") - 1
        iz = np.searchsorted(ez, cen[:, 2], side="right") - 1
        ok = ((ix >= 0) & (ix < shape[0]) & (iy >= 0) & (iy < shape[1])
              & (iz >= 0) & (iz < shape[2]))
        if not ok.any():
            continue
        flat = (ix[ok] * shape[1] + iy[ok]) * shape[2] + iz[ok]
        keys.append(ids[ok] * nb + flat)
        vols.append(vol[ok])
    if keys:
        k, inv = np.unique(np.concatenate(keys), return_inverse=True)
        v = np.bincount(inv, weights=np.concatenate(vols))
        organ_id, b = k // nb, k % nb
    else:
        organ_id, b, v = (np.zeros(0, np.int64),) * 2 + (np.zeros(0),)
    if cache is not None:
        Path(cache).parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, key=key, organ_id=organ_id, bin=b, volume=v,
                            tot_id=np.array(list(tot), np.int64),
                            tot_vol=np.array(list(tot.values()), float))
    return organ_id, b, v, tot


# --------------------------------------------------------------------------- statistics
def dvh_curve(dose, volume):
    """Cumulative DVH: doses (descending) and the volume [cm3] receiving at least each dose."""
    o = np.argsort(dose)[::-1]
    return dose[o], np.cumsum(volume[o])


def dose_at_volume(dose, volume, v_cc):
    """Lowest dose in the hottest ``v_cc`` cm3 (``nan`` if the organ is smaller)."""
    d, cum = dvh_curve(dose, volume)
    if not len(d) or cum[-1] < v_cc:
        return float("nan")
    return float(d[np.searchsorted(cum, v_cc - 1e-12)])


def dose_at_fraction(dose, volume, q):
    """``D_q``: lowest dose received by the hottest fraction ``q`` (0-1) of the volume."""
    d, cum = dvh_curve(dose, volume)
    if not len(d):
        return float("nan")
    return float(np.interp(q, cum / cum[-1], d))


# CamelCase names of phitskit < 0.16, kept as aliases
OrganMesh = organ_dose_mesh
