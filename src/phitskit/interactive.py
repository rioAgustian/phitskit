"""Interactive 3D views (rotate with the mouse, zoom with the wheel) with Plotly.

>>> fig = am.plot_3d(exclude_groups=["Skin", "Muscle", "Adipose / RST"])
>>> fig.show()                      # in Jupyter: drag to rotate, scroll to zoom
>>> fig.write_html("am_organs.html")

Surfaces: MRCP uses the boundary triangles of each tissue's tetrahedra; voxel and ORNL
phantoms use marching cubes on a lightly smoothed mask. Every surface is simplified by
vertex clustering on a ``resolution`` grid so that the browser stays responsive.

.. warning:: An exported HTML file contains the phantom surfaces. For the ICRP phantoms,
   whose redistribution is not allowed, keep such files to yourself.
"""
from __future__ import annotations

import numpy as np

__all__ = ["plot_3d", "organ_meshes", "cluster_decimate"]


def cluster_decimate(verts: np.ndarray, faces: np.ndarray, cell: float):
    """Simplify a triangle mesh by merging all vertices that fall in one ``cell``-sized cube.

    Returns ``(verts, faces)``; degenerate and duplicate triangles are removed.
    """
    if cell <= 0 or len(faces) == 0:
        return verts, faces
    key = np.floor(verts / cell).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    n = inv.max() + 1
    nv = np.zeros((n, 3))
    np.add.at(nv, inv, verts)
    nv /= np.bincount(inv, minlength=n)[:, None]
    f = inv[faces]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f = f[ok]
    _, first = np.unique(np.sort(f, axis=1), axis=0, return_index=True)
    f = f[np.sort(first)]
    used = np.unique(f)
    remap = np.full(n, -1)
    remap[used] = np.arange(len(used))
    return nv[used].astype(np.float32), remap[f].astype(np.int32)


def _mesh_tets(ph, ids, resolution):
    from .render import boundary_faces

    m = np.isin(ph.mesh.tags, ids)
    if not m.any():
        return None
    faces, _ = boundary_faces(ph.mesh.tets[m])
    used, f = np.unique(faces, return_inverse=True)
    v = ph.mesh.nodes[used].astype(np.float64)
    return cluster_decimate(v, f.reshape(-1, 3), resolution)


def _mesh_voxels(ph, ids, resolution, smooth=0.6):
    from scipy.ndimage import gaussian_filter
    from skimage.measure import marching_cubes

    mask = np.isin(ph.labels, ids)
    if not mask.any():
        return None
    ii = np.argwhere(mask)
    a0 = np.maximum(ii.min(0) - 2, 0)
    a1 = np.minimum(ii.max(0) + 3, mask.shape)
    sub = mask[a0[0]:a1[0], a0[1]:a1[1], a0[2]:a1[2]].astype(np.float32)
    sub = np.pad(sub, 1)
    if smooth:
        sub = gaussian_filter(sub, sigma=smooth)
    step = max(1, int(round(resolution / float(np.min(ph.spacing)))))
    try:
        v, f, _, _ = marching_cubes(sub, level=0.5, spacing=tuple(ph.spacing), step_size=step)
    except (ValueError, RuntimeError):
        return None
    v = v + ph.origin + (a0 - 1) * ph.spacing + 0.5 * ph.spacing
    return cluster_decimate(v, f, resolution * 0.5)


def organ_meshes(ph, include=None, exclude=None, include_groups=None, exclude_groups=None,
                 per_organ=False, resolution=None):
    """Surface meshes of the selected tissues.

    Returns a list of dicts ``{"ids", "name", "verts", "faces"}``, one per tissue group
    (default) or per organ (``per_organ=True``).
    """
    kind = getattr(ph, "kind", "mrcp")
    if resolution is None:
        resolution = 0.6 if kind == "mrcp" else 0.4
    sel = set(ph.organs)
    inc = list(include or []) + (ph.ids_in_groups(include_groups) if include_groups else [])
    if inc:
        sel &= set(inc)
    exc = list(exclude or []) + (ph.ids_in_groups(exclude_groups) if exclude_groups else [])
    sel -= set(exc)
    if per_organ:
        parts = [([u], ph.organs[u].name) for u in sorted(sel)]
    else:
        groups: dict[str, list[int]] = {}
        for u in sorted(sel):
            groups.setdefault(ph.organs[u].group, []).append(u)
        parts = [(v, g) for g, v in groups.items()]
    out = []
    for ids, name in parts:
        m = _mesh_tets(ph, ids, resolution) if kind == "mrcp" else _mesh_voxels(ph, ids, resolution)
        if m is None or len(m[1]) == 0:
            continue
        out.append({"ids": ids, "name": name, "verts": m[0], "faces": m[1]})
    return out


def plot_3d(ph, include=None, exclude=None, include_groups=None, exclude_groups=None,
            color_by="group", values=None, cmap="Viridis", log=False, value_label="value",
            per_organ=None, opacity=None, resolution=None, show_axes=False,
            view="front", height=750, width=None, title=True):
    """Interactive 3D view of a phantom: rotate with the mouse, zoom with the wheel.

    Each tissue group (or organ) is one Plotly ``Mesh3d`` trace, so clicking a legend
    entry hides or shows it, and hovering shows the organ name.

    Parameters
    ----------
    ph : MRCPPhantom, VoxelPhantom or ORNLPhantom
    include, exclude, include_groups, exclude_groups
        Tissue selection, as in :func:`phitskit.plot_projection`.
    color_by : {"group", "organ", "value"}
        Colour scheme. ``"organ"`` and ``"value"`` draw one trace per organ.
    values : dict[int, float], optional
        Per-organ values for ``color_by="value"`` (e.g. organ doses).
    cmap : str
        Plotly colour-scale name for ``color_by="value"``.
    log : bool
        Logarithmic colour scale for ``color_by="value"``.
    value_label : str
        Colour-bar title for ``color_by="value"``.
    per_organ : bool, optional
        One trace per organ instead of per tissue group (default for ``"organ"``/``"value"``).
    opacity : float or dict, optional
        Surface opacity, or ``{group_or_organ_name: opacity}``; e.g.
        ``{"Skin": 0.15}`` shows the organs through a translucent skin.
    resolution : float, optional
        Simplification grid in cm (default 0.6 for MRCP, 0.4 for voxel/ORNL). Smaller is
        more detailed but heavier in the browser.
    show_axes : bool
        Show the x/y/z axes and grid.
    view : {"front", "back", "left", "right", "top"}
        Initial camera direction.
    height, width : int
        Figure size in pixels.
    title : bool or str
        Automatic title, a custom title, or ``False``.

    Returns
    -------
    plotly.graph_objects.Figure
        Call ``.show()`` to display it, or ``.write_html(path)`` to save it.

    Examples
    --------
    >>> fig = pk.plot_3d(am, exclude_groups=["Muscle", "Adipose / RST", "Breast"],
    ...                  opacity={"Skin": 0.12})
    >>> fig.show()
    """
    try:
        import plotly.graph_objects as go
        from plotly.colors import sample_colorscale
    except ImportError as e:  # pragma: no cover
        raise ImportError("plot_3d needs plotly: pip install plotly") from e
    from matplotlib.colors import to_hex

    if per_organ is None:
        per_organ = color_by in ("organ", "value")
    meshes = organ_meshes(ph, include, exclude, include_groups, exclude_groups,
                          per_organ=per_organ, resolution=resolution)
    if not meshes:
        raise ValueError("selection is empty")

    vmin = vmax = None
    if color_by == "value":
        if values is None:
            raise ValueError("color_by='value' needs values={organ_id: value}")
        v = np.array([x for x in values.values() if x is not None and np.isfinite(x)
                      and (x > 0 or not log)], float)
        vmin, vmax = (np.log10(v.min()), np.log10(v.max())) if log else (v.min(), v.max())

    traces = []
    for k, m in enumerate(meshes):
        u = m["ids"][0]
        if color_by == "group":
            col = ph.organs[u].color
        elif color_by == "organ":
            col = to_hex(ph.colors_for(np.array([u]), color_by="organ")[0])
        else:
            val = values.get(u)
            if val is None or not np.isfinite(val) or (log and val <= 0):
                col = "#d9d9d9"
            else:
                t = ((np.log10(val) if log else val) - vmin) / ((vmax - vmin) or 1)
                col = sample_colorscale(cmap, [float(np.clip(t, 0, 1))])[0]
        op = opacity.get(m["name"], 1.0) if isinstance(opacity, dict) else (opacity or 1.0)
        names = sorted({ph.organs[i].name for i in m["ids"]})
        hover = m["name"] if per_organ else (m["name"] + "<br>" + "<br>".join(names[:12])
                                             + ("<br>…" if len(names) > 12 else ""))
        if color_by == "value" and values.get(u) is not None:
            hover += f"<br>{value_label}: {values[u]:.3g}"
        vtx, f = m["verts"], m["faces"]
        traces.append(go.Mesh3d(
            x=vtx[:, 0], y=vtx[:, 1], z=vtx[:, 2], i=f[:, 0], j=f[:, 1], k=f[:, 2],
            color=col, opacity=op, name=m["name"], showlegend=True,
            hovertemplate=hover.replace("%", "%%") + "<extra></extra>",
            flatshading=False,
            lighting=dict(ambient=0.45, diffuse=0.75, specular=0.25, roughness=0.55, fresnel=0.1),
            lightposition=dict(x=-1000, y=-2000, z=3000)))
    if color_by == "value":
        ticks = dict(title=("log₁₀ " if log else "") + value_label)
        traces.append(go.Scatter3d(x=[None], y=[None], z=[None], mode="markers",
                                   marker=dict(colorscale=cmap, cmin=vmin, cmax=vmax,
                                               color=[vmin], showscale=True, colorbar=ticks),
                                   showlegend=False, hoverinfo="skip"))
    eye = {"front": (0, -2.0, 0.25), "back": (0, 2.0, 0.25), "left": (2.0, 0, 0.25),
           "right": (-2.0, 0, 0.25), "top": (0, -0.3, 2.2)}[view]
    ax = dict(visible=show_axes, showbackground=False)
    label = getattr(ph, "label", "phantom")
    fig = go.Figure(traces)
    fig.update_layout(
        title=(title if isinstance(title, str) else (f"{label}: drag to rotate, scroll to zoom,"
                                                     " click legend to hide" if title else None)),
        scene=dict(aspectmode="data", xaxis=dict(title="x (cm)", **ax),
                   yaxis=dict(title="y (cm)", **ax), zaxis=dict(title="z (cm)", **ax),
                   camera=dict(eye=dict(x=eye[0], y=eye[1], z=eye[2]), up=dict(x=0, y=0, z=1))),
        height=height, width=width, margin=dict(l=0, r=0, t=40 if title else 0, b=0),
        legend=dict(itemsizing="constant", bgcolor="rgba(255,255,255,0.7)"),
        font=dict(family="Times New Roman, serif"), paper_bgcolor="white")
    return fig
