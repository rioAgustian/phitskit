"""Interactive 3D views (rotate with the mouse, zoom with the wheel) with Plotly.

>>> fig = am.plot_3d(exclude_groups=["skin", "muscle", "adipose/RST"])
>>> fig.show()                      # in Jupyter: drag to rotate, scroll to zoom
>>> fig.write_html("am_organs.html")

Surfaces: MRCP uses the boundary triangles of each tissue's tetrahedra; voxel and ORNL
phantoms use marching cubes on a lightly smoothed mask. Every surface is simplified by
vertex clustering on a ``resolution`` grid so that the browser stays responsive.

BNCT beam shaping assemblies are drawn by :func:`plot_bsa_3d` (``bsa.plot_3d()``): the exact
(r, z) cell boundaries are revolved about the beam axis, with a cut-away that shows the layers.

.. warning:: An exported HTML file contains the phantom surfaces. For the ICRP phantoms,
   whose redistribution is not allowed, keep such files to yourself.
"""
from __future__ import annotations

import numpy as np

from .naming import display_label, label_dict

__all__ = ["plot_3d", "organ_meshes", "cluster_decimate", "plot_bsa_3d", "bsa_meshes"]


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
    ph : mrcp_phantom, voxel_phantom or ornl_phantom
    include, exclude, include_groups, exclude_groups
        Tissue selection, as in :func:`phitskit.plot_projection`.
    color_by : {"group", "organ", "value"}
        Color scheme. ``"organ"`` and ``"value"`` draw one trace per organ.
    values : dict[int, float], optional
        Per-organ values for ``color_by="value"`` (e.g. organ doses).
    cmap : str
        Plotly color-scale name for ``color_by="value"``.
    log : bool
        Logarithmic color scale for ``color_by="value"``.
    value_label : str
        Color-bar title for ``color_by="value"``.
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
    >>> fig = pk.plot_3d(am, exclude_groups=["muscle", "adipose/RST", "breast"],
    ...                  opacity={"skin": 0.12})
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
        op = (label_dict(opacity).get(m["name"], 1.0) if isinstance(opacity, dict)
              else (opacity or 1.0))
        names = sorted({display_label(ph.organs[i].name) for i in m["ids"]})
        shown = display_label(m["name"])
        hover = shown if per_organ else (shown + "<br>" + "<br>".join(names[:12])
                                             + ("<br>…" if len(names) > 12 else ""))
        if color_by == "value" and values.get(u) is not None:
            hover += f"<br>{value_label}: {values[u]:.3g}"
        vtx, f = m["verts"], m["faces"]
        traces.append(go.Mesh3d(
            x=vtx[:, 0], y=vtx[:, 1], z=vtx[:, 2], i=f[:, 0], j=f[:, 1], k=f[:, 2],
            color=col, opacity=op, name=shown, showlegend=True,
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


# --------------------------------------------------------------------------- BNCT BSA
def _revolve(r, z, phis):
    """Vertices ``(len(phis) * len(r), 3)`` of the polyline ``(r, z)`` turned through ``phis``."""
    c, s = np.cos(phis)[:, None], np.sin(phis)[:, None]
    x = (c * r[None, :]).ravel()
    y = (s * r[None, :]).ravel()
    zz = np.broadcast_to(z[None, :], (len(phis), len(r))).ravel()
    return np.column_stack([x, y, zz])


def _bsa_edges(model, eps=1e-6):
    """Boundaries between different materials in the (r, z) half-plane.

    Returns ``[((r0, z0), (r1, z1), mat_a, mat_b), ...]`` where ``mat_a``/``mat_b`` are the
    materials on the two sides (``"outside"`` beyond the envelope).
    """
    edges = []
    R = model.radius
    # lateral (cylindrical or conical) boundaries inside each slab
    for s in model.slabs:
        for g, _, (b0, b1) in model.bounds(s):
            zm, rm = 0.5 * (s.z_lo + s.z_hi), 0.5 * (b0 + b1)
            ma = model.material_at(rm - eps * 10, zm).item()
            mb = model.material_at(rm + eps * 10, zm).item() if rm < R - 1e-9 else "outside"
            if ma != mb:
                edges.append(((b0, s.z_lo), (b1, s.z_hi), ma, mb))
    # axial planes: rear, between slabs, front
    planes = [model.slabs[0].z_lo] + [s.z_hi for s in model.slabs]
    for zp in planes:
        radii = {0.0, R}
        for s in model.slabs:
            if abs(s.z_hi - zp) < 1e-9:
                radii |= {g.r_hi for g in s.segments}
            if abs(s.z_lo - zp) < 1e-9:
                radii |= {g.r_out for g in s.segments}
        radii = sorted(radii)
        for r0, r1 in zip(radii, radii[1:]):
            if r1 - r0 < 1e-9:
                continue
            rm = 0.5 * (r0 + r1)
            ma = model.material_at(rm, zp - eps).item()
            mb = model.material_at(rm, zp + eps).item()
            if ma != mb:
                edges.append(((r0, zp), (r1, zp), ma, mb))
    return edges


def _names(names):
    """A material selection as a list; one name may be given as a plain string."""
    return [names] if isinstance(names, str) else list(names or ())


def bsa_meshes(bsa, exclude=("air", "void"), cutaway=90.0, cut_angle=135.0, n_phi=96):
    """Triangle meshes of a BSA, one per material, built by revolving the (r, z) cells.

    Parameters
    ----------
    bsa : kansai_bsa, r_0223_bsa or bsa_model
    exclude : iterable of str
        Material keys that are not drawn (default air and vacuum).
    cutaway : float
        Angle in degrees of the wedge removed to show the inside (0 = closed assembly).
    cut_angle : float
        Direction (degrees from +x towards +y) of the middle of the removed wedge.
    n_phi : int
        Segments of a full turn.

    Returns
    -------
    list of dict
        ``{"material", "label", "parts", "verts", "faces"}``, with ``verts`` in cm in the
        BSA frame (beam along +z).
    """
    from .bnct import BSA_MATERIALS, material_key

    model = bsa if hasattr(bsa, "slabs") else bsa.model()
    exclude = {material_key(k) for k in _names(exclude)}
    cutaway = float(np.clip(cutaway, 0.0, 359.0))
    span = 2 * np.pi - np.radians(cutaway)
    start = np.radians(cut_angle + cutaway / 2.0)
    nseg = max(3, int(np.ceil(n_phi * span / (2 * np.pi))))
    phis = start + np.linspace(0.0, span, nseg + 1)
    closed = cutaway == 0
    if closed:
        phis = phis[:-1]

    pieces: dict[str, list] = {}

    def add(mat, v, f):
        if mat in ("outside",) or mat in exclude:
            return
        pieces.setdefault(mat, []).append((v, f))

    # revolved surfaces of every material boundary
    for (r0, z0), (r1, z1), ma, mb in _bsa_edges(model):
        if r0 < 1e-12 and r1 < 1e-12:
            continue
        v = _revolve(np.array([r0, r1]), np.array([z0, z1]), phis)
        n = len(phis)
        k = np.arange(n if closed else n - 1)
        a, b = 2 * k, 2 * ((k + 1) % n)
        f = np.concatenate([np.column_stack([a, a + 1, b + 1]), np.column_stack([a, b + 1, b])])
        add(ma, v, f)
        add(mb, v, f)

    # flat faces where the wedge was cut
    if not closed:
        for s in model.slabs:
            for g, (a0, a1), (b0, b1) in model.bounds(s):
                if g.material in exclude:
                    continue
                quad_r = np.array([a0, b0, b1, a1])
                quad_z = np.array([s.z_lo, s.z_lo, s.z_hi, s.z_hi])
                for ph in (phis[0], phis[-1]):
                    v = _revolve(quad_r, quad_z, np.array([ph]))
                    add(g.material, v, np.array([[0, 1, 2], [0, 2, 3]]))

    parts: dict[str, list] = {}
    for _, s, g, _ in model.cells():
        if g.name not in parts.setdefault(g.material, []):
            parts[g.material].append(g.name)
    out = []
    for mat in [m for m in model.materials_used() + ["void"] if m in pieces]:
        vs, fs, off = [], [], 0
        for v, f in pieces[mat]:
            vs.append(v)
            fs.append(f + off)
            off += len(v)
        m = BSA_MATERIALS.get(mat)
        out.append({"material": mat, "label": m.display_name if m else "Void",
                    "density": None if m is None else m.density,
                    "color": m.color if m else "#1B2631", "parts": parts.get(mat, []),
                    "verts": np.vstack(vs).astype(np.float32),
                    "faces": np.vstack(fs).astype(np.int32)})
    return out


def plot_bsa_3d(bsa, exclude=("air", "void"), cutaway=90.0, cut_angle=135.0, opacity=None,
                n_phi=96, beam=True, show_axes=False, view="iso", height=700, width=None,
                title=True, include=None):
    """Interactive 3D view of a BNCT beam shaping assembly: rotate, zoom, hide materials.

    The assembly is coaxial, so every cell boundary of :meth:`bsa_model.table` is turned about
    the beam axis. A wedge of ``cutaway`` degrees is removed to show the layers; each
    material is one Plotly ``Mesh3d`` trace, so clicking a legend entry hides it and hovering
    shows the material, its density and the parts made of it.

    Parameters
    ----------
    bsa : kansai_bsa, r_0223_bsa or bsa_model
    exclude : iterable of str
        Material keys not drawn (default ``("air", "void")``). The keys of a BSA are in the
        ``key`` column of ``bsa.materials()``, e.g. ``"Pb"``, ``"Al"``, ``"PbF2"``,
        ``"polyethylene"``.
    include : iterable of str, optional
        Draw only these material keys (``exclude`` is then ignored).
    cutaway : float
        Opening of the removed wedge in degrees; 0 shows the closed assembly, 180 a half.
    cut_angle : float
        Direction (degrees, from +x towards +y) of the center of the removed wedge.
    opacity : float or dict, optional
        One opacity for every material, or ``{material_key: opacity}``, e.g.
        ``{"Pb": 0.35, "polyethylene": 0.2}``.
        Default: opaque (1.0). Materials missing from the dict are opaque.
    n_phi : int
        Segments of a full turn (smoothness of the round surfaces).
    beam : bool
        Draw the proton beam (red line on the axis) and the beam port (red circle).
    show_axes : bool
        Show the axes and grid.
    view : {"iso", "side", "top", "port"}
        Initial camera: oblique, side, from above, or looking into the beam port.
    height, width : int
        Figure size in pixels.
    title : bool or str
        Automatic title, a custom title, or ``False``.

    Returns
    -------
    plotly.graph_objects.Figure

    Notes
    -----
    The plot axes are the BSA axes, with the beam (+z) drawn horizontally.

    Examples
    --------
    >>> bsa = pk.load_bsa("kansai")
    >>> fig = bsa.plot_3d(opacity={"polyethylene": 0.25})
    >>> fig.write_html("kansai_bsa_3d.html", include_plotlyjs="cdn")
    """
    try:
        import plotly.graph_objects as go
    except ImportError as e:  # pragma: no cover
        raise ImportError("plot_bsa_3d needs plotly: pip install plotly") from e

    from .bnct import material_key

    model = bsa if hasattr(bsa, "slabs") else bsa.model()
    include = None if include is None else [material_key(k) for k in _names(include)]
    exclude = [material_key(k) for k in _names(exclude)]
    if isinstance(opacity, dict):
        opacity = {material_key(k): v for k, v in opacity.items()}
    keys = model.materials_used() + ["void"]
    asked = (include or []) + exclude + (
        list(opacity) if isinstance(opacity, dict) else [])
    unknown = [k for k in asked if k not in keys and k != "air"]
    if unknown:
        raise ValueError(f"unknown material key(s) {unknown}; this BSA has {keys} "
                         "(see bsa.materials())")
    if include is not None:
        exclude = [k for k in keys if k not in set(include)]
    meshes = bsa_meshes(model, exclude=exclude, cutaway=cutaway, cut_angle=cut_angle, n_phi=n_phi)
    if not meshes:
        raise ValueError("nothing to draw: every material is excluded")
    traces = []
    for m in meshes:
        v, f = m["verts"], m["faces"]
        op = opacity.get(m["material"], 1.0) if isinstance(opacity, dict) else (opacity or 1.0)
        hover = m["label"]
        if m["density"] is not None:
            hover += f"<br>{m['density']:.4g} g/cm³"
        hover += "<br>" + "<br>".join(m["parts"])
        # plot frame: horizontal = beam (z), depth = x, vertical = y
        traces.append(go.Mesh3d(
            x=v[:, 2], y=v[:, 0], z=v[:, 1], i=f[:, 0], j=f[:, 1], k=f[:, 2],
            color=m["color"], opacity=op, name=m["label"], showlegend=True,
            hovertemplate=hover.replace("%", "%%") + "<extra></extra>", flatshading=True,
            lighting=dict(ambient=0.55, diffuse=0.7, specular=0.15, roughness=0.6, fresnel=0.05),
            lightposition=dict(x=-1000, y=-2000, z=3000)))
    if beam:
        z0 = model.z_rear - 0.25 * (model.z_front - model.z_rear)
        traces.append(go.Scatter3d(
            x=[z0, model.source_z], y=[0, 0], z=[0, 0], mode="lines",
            line=dict(color="#C0392B", width=6), name="Proton beam",
            hovertemplate="proton beam<extra></extra>"))
        t = np.linspace(0, 2 * np.pi, 73)
        rp = model.port_radius
        traces.append(go.Scatter3d(
            x=np.full_like(t, model.port_z), y=rp * np.cos(t), z=rp * np.sin(t), mode="lines",
            line=dict(color="#C0392B", width=5, dash="dash"), name="Beam port",
            hovertemplate=f"beam port: z = {model.port_z:.2f} cm, r = {rp:g} cm<extra></extra>"))
    eye = {"iso": (-1.1, -1.5, 0.9), "side": (0, -2.2, 0.05), "top": (0, -0.05, 2.2),
           "port": (2.2, -0.05, 0.05)}[view]
    ax = dict(visible=show_axes, showbackground=False)
    fig = go.Figure(traces)
    fig.update_layout(
        title=(title if isinstance(title, str) else (f"{model.name}: drag to rotate, scroll to "
                                                     "zoom, click legend to hide" if title else None)),
        scene=dict(aspectmode="data", xaxis=dict(title="z (cm), beam", **ax),
                   yaxis=dict(title="x (cm)", **ax), zaxis=dict(title="y (cm)", **ax),
                   camera=dict(eye=dict(x=eye[0], y=eye[1], z=eye[2]), up=dict(x=0, y=0, z=1))),
        height=height, width=width, margin=dict(l=0, r=0, t=40 if title else 0, b=0),
        legend=dict(itemsizing="constant", bgcolor="rgba(255,255,255,0.7)"),
        font=dict(family="Times New Roman, serif"), paper_bgcolor="white")
    return fig
