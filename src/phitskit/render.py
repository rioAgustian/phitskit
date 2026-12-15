"""Fast pure-numpy renderer for tetrahedral phantoms: an orthographic z-buffer
projection with Lambert shading from true surface normals.

Only the *boundary* triangles of the selected set of tetrahedra can be the first
surface a viewing ray meets, so those are extracted (one sort of 64-bit face keys)
and splatted onto the image plane on a barycentric lattice finer than a pixel.
The nearest sample along the viewing direction wins each pixel.
"""
from __future__ import annotations

import numpy as np

__all__ = ["VIEWS", "boundary_faces", "project", "shade"]

# view -> (u axis, u sign, v axis, depth axis, depth sign); v is always +z (up).
# MRCP convention: +x = phantom's left, +y = posterior, +z = superior.
# Image "right" is the viewer's right: in the front view the phantom's right
# side appears on the image left, as in an anatomical (radiological) front view.
VIEWS = {
    "front": (0, +1, 2, 1, +1),   # viewer at -y looking +y
    "back":  (0, -1, 2, 1, -1),   # viewer at +y looking -y
    "left":  (1, +1, 2, 0, -1),   # viewer on the phantom's left (+x)
    "right": (1, -1, 2, 0, +1),   # viewer on the phantom's right (-x)
}

_FACES = np.array([[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]])


def boundary_faces(tets: np.ndarray, tags: np.ndarray | None = None):
    """Faces used by exactly one tetrahedron of ``tets`` -> ``(faces[F,3], tag[F])``.

    Uses a single int64 key per face (node indices < 2**21), much faster than
    ``np.unique(axis=0)``.
    """
    t = tets.astype(np.int64)
    n = len(t)
    f = np.concatenate([t[:, c] for c in _FACES])          # (4n, 3)
    owner = np.tile(np.arange(n), 4)
    s = np.sort(f, axis=1)
    if s.max() >= 2 ** 21:
        raise ValueError("more than 2**21 nodes; boundary key would overflow")
    key = (s[:, 0] << 42) | (s[:, 1] << 21) | s[:, 2]
    order = np.argsort(key, kind="stable")
    k = key[order]
    single = np.ones(len(k), bool)
    dup = k[1:] == k[:-1]
    single[1:] &= ~dup
    single[:-1] &= ~dup
    sel = order[single]
    return f[sel], (tags[owner[sel]] if tags is not None else owner[sel])


def _tri_lattice(m: int) -> np.ndarray:
    pts = [(i, j, m - i - j) for i in range(m + 1) for j in range(m + 1 - i)]
    return np.asarray(pts, np.float32) / m


def project(nodes: np.ndarray, tets: np.ndarray, values: np.ndarray, view: str = "front",
            pixel: float = 0.25, max_level: int = 64, chunk: int = 4_000_000):
    """Orthographic nearest-surface projection of the selected tetrahedra.

    Returns
    -------
    label  : (H, W) int image of ``values`` (-1 = background)
    depth  : (H, W) float depth in cm (NaN = background)
    normal : (H, W, 3) unit surface normal in view space (u, v, towards viewer)
    extent : (umin, umax, vmin, vmax) for ``imshow`` in true coordinates
    """
    if view not in VIEWS:
        raise ValueError(f"view must be one of {list(VIEWS)}")
    ua, usgn, va, da, dsgn = VIEWS[view]
    faces, ftag = boundary_faces(tets, values)
    P = nodes.astype(np.float32)
    U, V, D = P[:, ua] * usgn, P[:, va], P[:, da] * dsgn
    used = np.unique(faces)
    umin, umax = float(U[used].min()), float(U[used].max())
    vmin, vmax = float(V[used].min()), float(V[used].max())
    W = int(np.ceil((umax - umin) / pixel)) + 1
    H = int(np.ceil((vmax - vmin) / pixel)) + 1

    # face normals in view space, oriented towards the viewer (+w = towards viewer)
    q = np.stack([U, V, -D], axis=1)[faces]                       # (F,3,3)
    nrm = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    nrm[nrm[:, 2] < 0] *= -1
    nrm = nrm.astype(np.float32)

    best = np.full(H * W, np.inf, np.float32)
    winner = np.full(H * W, -1, np.int64)

    fu, fv = U[faces], V[faces]
    ext = np.maximum(fu.max(1) - fu.min(1), fv.max(1) - fv.min(1))
    level = np.clip(np.ceil(ext / pixel * 1.2), 1, max_level).astype(np.int32)
    fd = D[faces]

    for lvl in np.unique(level):
        sel = np.nonzero(level == lvl)[0]
        bary = _tri_lattice(int(lvl))
        per = len(bary)
        step = max(1, chunk // per)
        for s in range(0, len(sel), step):
            idx = sel[s:s + step]
            u = (fu[idx] @ bary.T).ravel()
            v = (fv[idx] @ bary.T).ravel()
            d = (fd[idx] @ bary.T).ravel()
            fid = np.repeat(idx, per)
            pix = ((vmax - v) / pixel).astype(np.int64) * W + ((u - umin) / pixel).astype(np.int64)
            o = np.lexsort((d, pix))
            pix, d, fid = pix[o], d[o], fid[o]
            first = np.ones(len(pix), bool)
            first[1:] = pix[1:] != pix[:-1]
            pix, d, fid = pix[first], d[first], fid[first]
            closer = d < best[pix]
            best[pix[closer]] = d[closer]
            winner[pix[closer]] = fid[closer]

    hit = winner >= 0
    label = np.full(H * W, -1, np.int64)
    label[hit] = ftag[winner[hit]]
    normal = np.zeros((H * W, 3), np.float32)
    normal[:, 2] = 1
    normal[hit] = nrm[winner[hit]]
    depth = best
    depth[~hit] = np.nan
    extent = (umin, umax, vmin, vmax)
    return label.reshape(H, W), depth.reshape(H, W), normal.reshape(H, W, 3), extent


def shade(rgba: np.ndarray, normal: np.ndarray, mask: np.ndarray,
          light=(-0.45, 0.55, 1.0), ambient: float = 0.38, specular: float = 0.12) -> np.ndarray:
    """Lambert + weak Blinn specular shading in view space (light from upper left front)."""
    L = np.asarray(light, np.float32)
    L /= np.linalg.norm(L)
    lam = np.clip(normal @ L, 0, 1)
    Hh = L + np.array([0, 0, 1], np.float32)
    Hh /= np.linalg.norm(Hh)
    spec = np.clip(normal @ Hh, 0, 1) ** 30
    out = rgba.copy()
    f = ambient + (1 - ambient) * lam
    out[..., :3] = np.clip(out[..., :3] * f[..., None] + specular * spec[..., None], 0, 1)
    out[~mask] = rgba[~mask]
    return out
