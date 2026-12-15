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


# --------------------------------------------------------------------------- voxels
def voxel_project(labels: np.ndarray, spacing, origin, view: str = "front",
                  smooth_cm: float = 0.45):
    """First-hit projection of a labelled voxel grid along a grid axis.

    ``labels`` is (nx, ny, nz) with 0 for empty/unselected voxels. Returns the same
    ``(label, depth, normal, extent)`` tuple as :func:`project`, so both phantom types
    share the shading and display code. Normals come from the smoothed depth map,
    which hides the voxel staircase.
    """
    from scipy.ndimage import gaussian_filter

    if view not in VIEWS:
        raise ValueError(f"view must be one of {list(VIEWS)}")
    ua, usgn, va, da, dsgn = VIEWS[view]
    sp = np.asarray(spacing, float)
    org = np.asarray(origin, float)
    sel = labels > 0
    n_d = labels.shape[da]
    if dsgn > 0:            # viewer on the low-coordinate side
        first = np.argmax(sel, axis=da)
    else:                   # viewer on the high-coordinate side
        first = n_d - 1 - np.argmax(np.flip(sel, axis=da), axis=da)
    hit = sel.any(axis=da)
    lab = np.take_along_axis(labels, np.expand_dims(first, da), axis=da).squeeze(da)
    lab = np.where(hit, lab.astype(np.int64), -1)
    # depth: distance along the viewing direction (grows away from the viewer)
    coord = org[da] + (first + (0.0 if dsgn > 0 else 1.0)) * sp[da]
    depth = np.where(hit, coord * dsgn, np.nan)

    # remaining 2D axes are (ua, va) in increasing axis-index order
    rem = [a for a in range(3) if a != da]
    lab2, dep2 = lab, depth
    if rem.index(ua) == 1:  # make array order (u, v)
        lab2, dep2 = lab2.T, dep2.T
    # -> image rows = v from top, columns = u from left
    lab2, dep2 = np.flipud(lab2.T), np.flipud(dep2.T)
    if usgn < 0:
        lab2, dep2 = np.fliplr(lab2), np.fliplr(dep2)
    du, dv = sp[ua], sp[va]

    filled = lab2 >= 0
    d = np.where(filled, dep2, np.nanmax(dep2) if filled.any() else 0.0)
    d = gaussian_filter(d, sigma=(smooth_cm / dv, smooth_cm / du))
    g_row, g_col = np.gradient(d, dv, du)
    n = np.dstack([g_col, -g_row, np.ones_like(d)])          # (dD/du, dD/dv, 1)
    n /= np.linalg.norm(n, axis=2, keepdims=True)

    lo_u, hi_u = org[ua], org[ua] + labels.shape[ua] * sp[ua]
    if usgn < 0:
        lo_u, hi_u = -hi_u, -lo_u
    extent = (lo_u, hi_u, org[va], org[va] + labels.shape[va] * sp[va])
    return lab2, np.where(filled, dep2, np.nan), n.astype(np.float32), extent


def voxel_surface(mask: np.ndarray, spacing, origin):
    """Exposed voxel faces of a boolean (nx, ny, nz) mask -> quads (F, 4, 3) in cm."""
    sp = np.asarray(spacing, float)
    org = np.asarray(origin, float)
    m = np.pad(mask, 1)
    quads = []
    # unit-square corners of a face normal to each axis, at the voxel's + side
    corner = {0: [(0, 0), (1, 0), (1, 1), (0, 1)]}
    for ax in range(3):
        o1, o2 = [a for a in range(3) if a != ax]
        diff = np.diff(m.astype(np.int8), axis=ax)        # +1: entering, -1: leaving
        for sign in (1, -1):
            idx = np.argwhere(diff == sign).astype(float)  # in padded coords
            if not len(idx):
                continue
            # face plane position (padded index i means boundary at i+1-1 = i in grid units)
            base = idx.copy()
            base[:, ax] += 1
            base -= 1                                      # remove padding
            q = np.repeat(base[:, None, :], 4, axis=1)
            for k, (a, b) in enumerate(corner[0]):
                q[:, k, o1] += a
                q[:, k, o2] += b
            quads.append(org + q * sp)
    return np.concatenate(quads) if quads else np.zeros((0, 4, 3))
