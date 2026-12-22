"""Readers for PHITS tetrahedral geometry (TetGen ``.node`` / ``.ele`` files, ``LAT=3``)."""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np

__all__ = ["tet_mesh", "read_node", "read_ele"]


def _read_table(path: Path, dtype) -> np.ndarray:
    """Fast whitespace table reader (pandas C engine if available, numpy otherwise).

    Skips everything up to and including the header line (comment lines included).
    """
    skip = _header_line(path) + 1
    try:
        import pandas as pd

        return pd.read_csv(path, sep=r"\s+", skiprows=skip, header=None, comment="#",
                           engine="c", dtype=dtype).to_numpy()
    except ImportError:  # pragma: no cover
        return np.loadtxt(path, skiprows=skip, comments="#", dtype=dtype, ndmin=2)


def _header_line(path: Path) -> int:
    """0-based line number of the first non-comment, non-blank line."""
    with open(path, "r") as fh:
        for i, line in enumerate(fh):
            if line.split("#", 1)[0].strip():
                return i
    raise ValueError(f"Empty file: {path}")


def _header(path: Path) -> list[int]:
    with open(path, "r") as fh:
        for line in fh:
            s = line.split("#", 1)[0].strip()
            if s:
                return [int(float(t)) for t in s.split()]
    raise ValueError(f"Empty file: {path}")


def read_node(path) -> tuple[np.ndarray, np.ndarray]:
    """Read a TetGen ``.node`` file -> ``(ids, xyz)`` with xyz in cm."""
    path = Path(path)
    n, dim = _header(path)[:2]
    if dim != 3:
        raise ValueError(f"{path}: dimension must be 3, got {dim}")
    a = _read_table(path, np.float64)
    if len(a) != n:
        raise ValueError(f"{path}: header says {n} nodes, found {len(a)}")
    return a[:, 0].astype(np.int64), a[:, 1:4]


def read_ele(path) -> tuple[np.ndarray, np.ndarray, np.ndarray | None]:
    """Read a TetGen ``.ele`` file -> ``(ids, connectivity[N,4], attribute or None)``.

    In PHITS the (first) attribute is the universe number of each tetrahedron;
    for the ICRP MRCP phantoms that is the organ/tissue ID.
    """
    path = Path(path)
    h = _header(path)
    n, npt = h[0], h[1]
    nattr = h[2] if len(h) > 2 else 0
    if npt != 4:
        raise ValueError("PHITS supports only first-order (4-node) tetrahedra")
    a = _read_table(path, np.int64)
    if len(a) != n:
        raise ValueError(f"{path}: header says {n} elements, found {len(a)}")
    attr = a[:, 5] if nattr >= 1 else None
    return a[:, 0], a[:, 1:5], attr


@dataclass
class tet_mesh:
    """A tetrahedral mesh: node coordinates, connectivity and per-element universe tag.

    Attributes
    ----------
    nodes : (M, 3) float32, cm
    tets  : (N, 4) int32, 0-based row indices into ``nodes``
    tags  : (N,)  int32, universe number (organ ID for MRCP)
    """

    nodes: np.ndarray
    tets: np.ndarray
    tags: np.ndarray

    # ------------------------------------------------------------------ I/O
    @classmethod
    def from_files(cls, node_file, ele_file) -> "tet_mesh":
        """Read ``.node``/``.ele`` text files directly (no cache)."""
        nid, xyz = read_node(node_file)
        _, conn, attr = read_ele(ele_file)
        # map node IDs (0- or 1-based, possibly non-contiguous) to row indices
        if np.array_equal(nid, np.arange(nid[0], nid[0] + len(nid))):
            conn = conn - nid[0]
        else:
            lut = np.full(nid.max() + 1, -1, np.int64)
            lut[nid] = np.arange(len(nid))
            conn = lut[conn]
        if attr is None:
            attr = np.zeros(len(conn), np.int64)
        return cls(xyz.astype(np.float32), conn.astype(np.int32), attr.astype(np.int32))

    @classmethod
    def load(cls, node_file, ele_file, cache: bool | str | os.PathLike = True,
             verbose: bool = True) -> "tet_mesh":
        """Read ``.node``/``.ele``, using a binary ``.npz`` cache after the first read."""
        node_file, ele_file = Path(node_file), Path(ele_file)
        cache_file = None
        if cache:
            from .paths import cache_dir

            st = [node_file.stat(), ele_file.stat()]
            key = hashlib.md5(
                f"{node_file.resolve()}|{st[0].st_size}|{st[0].st_mtime_ns}|"
                f"{ele_file.resolve()}|{st[1].st_size}|{st[1].st_mtime_ns}".encode()
            ).hexdigest()[:12]
            folder = Path(cache) if isinstance(cache, (str, os.PathLike)) else cache_dir()
            folder.mkdir(parents=True, exist_ok=True)
            cache_file = folder / f"{node_file.stem}_{key}.npz"
            if cache_file.exists():
                if verbose:
                    print(f"[phitskit] loading cached mesh {cache_file}")
                d = np.load(cache_file)
                return cls(d["nodes"], d["tets"], d["tags"])
        if verbose:
            print(f"[phitskit] reading {node_file.name} and {ele_file.name} (first time only) ...")
        mesh = cls.from_files(node_file, ele_file)
        if cache_file is not None:
            np.savez(cache_file, nodes=mesh.nodes, tets=mesh.tets, tags=mesh.tags)
            if verbose:
                print(f"[phitskit] cache written to {cache_file}")
        return mesh

    # --------------------------------------------------------- properties
    @property
    def n_tets(self) -> int:
        """Number of tetrahedra."""
        return len(self.tets)

    @property
    def n_nodes(self) -> int:
        """Number of nodes."""
        return len(self.nodes)

    @property
    def bounds(self) -> np.ndarray:
        """``[[xmin, ymin, zmin], [xmax, ymax, zmax]]`` in cm."""
        return np.vstack([self.nodes.min(0), self.nodes.max(0)])

    def volumes(self) -> np.ndarray:
        """Volume of every tetrahedron, cm^3 (float64)."""
        p = self.nodes[self.tets].astype(np.float64)
        a, b, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]
        return np.abs(np.einsum("ij,ij->i", np.cross(a, b), c)) / 6.0

    def tag_volumes(self) -> dict[int, float]:
        """Total volume per universe tag, cm^3."""
        tags, inv = np.unique(self.tags, return_inverse=True)
        return dict(zip(tags.tolist(), np.bincount(inv, weights=self.volumes()).tolist()))

    # ------------------------------------------------------------ slicing
    def slice(self, axis: str = "z", value: float = 0.0, mask: np.ndarray | None = None):
        """Exact cross-section of the mesh with the plane ``axis = value``.

        Returns
        -------
        polys : (K, 4, 2) float array of polygon vertices in the two in-plane
                coordinates (triangles repeat their last vertex).
        tags  : (K,) universe tag of each polygon.
        idx   : (K,) index of the source tetrahedron.
        plane_axes : tuple of the two in-plane axis names, e.g. ``("x", "y")``.
        """
        ax = "xyz".index(axis.lower())
        uv = [i for i in range(3) if i != ax]
        # tetrahedra straddling the plane
        cz = self.nodes[:, ax]
        tz = cz[self.tets]
        hit = (tz.min(1) < value) & (tz.max(1) > value)
        if mask is not None:
            hit &= mask
        idx = np.nonzero(hit)[0]
        P = self.nodes[self.tets[idx]].astype(np.float64)  # (K,4,3)
        s = P[:, :, ax] - value
        s[s == 0] = 1e-12  # avoid degenerate exact hits
        edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
        pts = np.full((len(idx), 6, 2), np.nan)
        for k, (i, j) in enumerate(edges):
            si, sj = s[:, i], s[:, j]
            cut = si * sj < 0
            t = si[cut] / (si[cut] - sj[cut])
            pi, pj = P[cut, i][:, uv], P[cut, j][:, uv]
            pts[cut, k] = pi + (pj - pi) * t[:, None]
        valid = ~np.isnan(pts[:, :, 0])
        nval = valid.sum(1)
        ctr = np.nansum(pts, axis=1) / nval[:, None]
        ang = np.arctan2(pts[:, :, 1] - ctr[:, 1:2], pts[:, :, 0] - ctr[:, 0:1])
        ang[~valid] = np.inf
        order = np.argsort(ang, axis=1)[:, :4]
        poly = np.take_along_axis(pts, order[:, :, None], axis=1)
        tri = nval == 3
        poly[tri, 3] = poly[tri, 2]
        keep = nval >= 3
        return poly[keep], self.tags[idx][keep], idx[keep], tuple("xyz"[i] for i in uv)

    def boundary_faces(self, mask: np.ndarray) -> np.ndarray:
        """Triangles (node indices, (F,3)) on the outer surface of the selected tetrahedra."""
        from .render import boundary_faces

        return boundary_faces(self.tets[mask])[0]


# CamelCase names of phitskit < 0.16, kept as aliases
TetMesh = tet_mesh
