"""Matplotlib views of MRCP phantoms: exact planar cuts, orthogonal triplets,
shaded 3D-like projections and 3D organ surfaces."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch

from .naming import display_label
from .organs import GROUP_COLORS
from .render import VIEWS, project, shade

__all__ = ["use_style", "plot_slice", "plot_orthogonal", "plot_projection",
           "plot_organ_3d", "group_legend", "slice_outlines", "plot_outlines"]

_AXNAME = {"x": "x (cm)  [+ = phantom left]", "y": "y (cm)  [+ = posterior]",
           "z": "z (cm)  [+ = superior]"}
_PLANE = {"x": "Sagittal", "y": "Coronal", "z": "Transverse"}


def _label(ph):
    return getattr(ph, "label", f"MRCP-{ph.sex}")


def _voxel_slice(ph, ax, axis, value, color_by, values, cmap, norm,
                 include, exclude, include_groups, exclude_groups, slice_resolution=0.1):
    """Draw one voxel plane with imshow; returns (tags present, in-plane axes)."""
    from matplotlib.colors import to_rgba

    ai = "xyz".index(axis)
    lo, hi = ph.bounds
    a, b = [c for c in "xyz" if c != axis]
    ia, ib = "xyz".index(a), "xyz".index(b)
    if hasattr(ph, "slice_labels"):      # CSG phantom: evaluate the plane from the surfaces
        lab2d, extent = ph.slice_labels(axis, value, resolution=slice_resolution)
        lab = lab2d.T
    else:
        k = ph.index_of(axis, value)
        lab = np.take(ph.labels, k, axis=ai)
        extent = (lo[ia], hi[ia], lo[ib], hi[ib])
    if include or exclude or include_groups or exclude_groups:
        sel = np.zeros(int(ph.labels.max()) + 1, bool)
        ids = list(include or []) + (ph.ids_in_groups(include_groups) if include_groups else [])
        sel[ids if ids else list(ph.organs)] = True
        exc = list(exclude or []) + (ph.ids_in_groups(exclude_groups) if exclude_groups else [])
        if exc:
            sel[exc] = False
        sel[0] = False
        lab = np.where(sel[lab], lab, 0)
    uniq = np.unique(lab[lab > 0])
    rgba = np.zeros(lab.shape + (4,))
    if len(uniq):
        lut = ph.colors_for(uniq, color_by=color_by, values=values, cmap=cmap, norm=norm)
        on = lab > 0
        rgba[on] = lut[np.searchsorted(uniq, lab[on])]
    # array is (n_a, n_b): transpose so rows = b, and draw with origin lower
    ax.imshow(rgba.transpose(1, 0, 2), origin="lower", interpolation="nearest",
              extent=extent, aspect="auto")
    return uniq, (a, b)


def use_style():
    """Publication style: serif (Times New Roman), inside ticks on all four sides, high dpi."""
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "Liberation Serif", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 11,
        "axes.linewidth": 1.0,
        "xtick.direction": "in", "ytick.direction": "in",
        "xtick.top": True, "ytick.right": True,
        "xtick.minor.visible": True, "ytick.minor.visible": True,
        "xtick.major.size": 5, "ytick.major.size": 5,
        "xtick.minor.size": 2.5, "ytick.minor.size": 2.5,
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
    })


def group_legend(ax, groups, loc="upper left", bbox_to_anchor=(1.02, 1.0), ncol=1, **kw):
    """Add a legend of anatomical tissue groups to ``ax`` (only the ``groups`` given)."""
    handles = [Patch(facecolor=GROUP_COLORS[g], edgecolor="0.4", linewidth=0.5,
                     label=display_label(g))
               for g in GROUP_COLORS if g in set(groups)]
    return ax.legend(handles=handles, loc=loc, bbox_to_anchor=bbox_to_anchor, ncol=ncol,
                     frameon=False, fontsize=9, handlelength=1.2, **kw)


def _legend_or_cbar(ph, ax, tags, color_by, legend, mappable_info):
    if color_by == "group" and legend:
        group_legend(ax, {ph.organs[u].group for u in np.unique(tags).tolist()})
    elif color_by == "value" and mappable_info is not None:
        import matplotlib as mpl

        cmap, norm, label = mappable_info
        sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
        cb = plt.colorbar(sm, ax=ax, fraction=0.046, pad=0.04, shrink=0.6)
        cb.set_label(label)


def _value_norm(values, log):
    import matplotlib as mpl

    v = np.array([x for x in values.values() if x is not None and np.isfinite(x)], float)
    if log:
        v = v[v > 0]
        return mpl.colors.LogNorm(v.min(), v.max())
    return mpl.colors.Normalize(v.min(), v.max())


# --------------------------------------------------------------------------- region outlines
OUTLINE_STYLE = {"color": "white", "linewidth": 0.8, "alpha": 0.95}
"""Default line style of :func:`plot_outlines` (keyword arguments of ``LineCollection``):
white, readable on every color of ``jet``, with a thin dark halo (``halo``) for light areas."""
OUTLINE_HALO = {"linewidth": 1.8, "foreground": "black", "alpha": 0.6}
"""Dark halo under the outlines (``matplotlib.patheffects.Stroke`` arguments)."""


def _outline_keys(ph, ids, level):
    """Integer key per organ ID: boundaries are drawn where the key changes."""
    ids = np.asarray(ids)
    if level == "organ":
        return ids
    if level == "body":
        return (ids > 0).astype(int)
    if level == "group":
        groups = sorted({o.group for o in ph.organs.values()})
        lut = {i: groups.index(o.group) + 1 for i, o in ph.organs.items()}
        return np.array([lut.get(int(i), 0) if i > 0 else 0 for i in ids.ravel()],
                        int).reshape(ids.shape)
    raise ValueError("level must be 'organ', 'group' or 'body'")


def _grid_segments(lab, ea, eb):
    """Pixel-edge segments between cells of ``lab[i, j]`` (``i`` along ``ea``) whose keys differ,
    and between body cells and the grid border."""
    pad = np.pad(lab, 1)
    ea = np.concatenate([[ea[0]], ea, [ea[-1]]])
    eb = np.concatenate([[eb[0]], eb, [eb[-1]]])
    segs = []
    # edges normal to a: between pad[i, j] and pad[i+1, j], at a = edge i of the original grid
    i, j = np.nonzero(pad[:-1, 1:-1] != pad[1:, 1:-1])
    a = ea[i + 1]
    segs.append(np.stack([np.stack([a, eb[j + 1]], 1), np.stack([a, eb[j + 2]], 1)], 1))
    i, j = np.nonzero(pad[1:-1, :-1] != pad[1:-1, 1:])
    b = eb[j + 1]
    segs.append(np.stack([np.stack([ea[i + 1], b], 1), np.stack([ea[i + 2], b], 1)], 1))
    return np.concatenate(segs)


def slice_outlines(ph, axis="z", value=0.0, level="organ", resolution=0.1):
    """Boundaries of the regions of a phantom in the plane ``axis = value``.

    Parameters
    ----------
    ph : mrcp_phantom, voxel_phantom or ornl_phantom
    axis, value : the cutting plane, as :func:`plot_slice`.
    level : ``"organ"`` (every region boundary), ``"group"`` (between tissue groups) or
        ``"body"`` (the skin outline only).
    resolution : pixel size [cm] for ORNL (CSG) phantoms, evaluated from the surfaces.

    Returns
    -------
    segments : (N, 2, 2) array of line segments in the in-plane coordinates ``(a, b)``.
    plane_axes : the two in-plane axis names, e.g. ``("x", "z")``.

    For an MRCP phantom the outlines are exact: the edges of the cut polygons between
    tetrahedra of different regions (or facing outside). Voxel and ORNL phantoms give the
    pixel edges of the plane.
    """
    axis = axis.lower()
    a, b = [c for c in "xyz" if c != axis]
    if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
        lo, hi = ph.bounds
        ia, ib = "xyz".index(a), "xyz".index(b)
        if hasattr(ph, "slice_labels"):
            lab2d, ext = ph.slice_labels(axis, value, resolution=resolution)
            lab = lab2d.T
        else:
            lab = np.take(ph.labels, ph.index_of(axis, value), axis="xyz".index(axis))
            ext = (lo[ia], hi[ia], lo[ib], hi[ib])
        ea = np.linspace(ext[0], ext[1], lab.shape[0] + 1)
        eb = np.linspace(ext[2], ext[3], lab.shape[1] + 1)
        return _grid_segments(_outline_keys(ph, lab, level), ea, eb), (a, b)
    poly, tags, _, (a, b) = ph.mesh.slice(axis, value)
    if not len(poly):
        return np.zeros((0, 2, 2)), (a, b)
    keys = _outline_keys(ph, tags, level)
    p0 = poly
    p1 = np.roll(poly, -1, axis=1)
    seg = np.stack([p0, p1], 2).reshape(-1, 2, 2)                   # 4 edges per polygon
    k = np.repeat(keys, 4)
    ok = np.any(np.abs(seg[:, 0] - seg[:, 1]) > 1e-9, axis=1)      # triangles: drop the 0 edge
    seg, k = seg[ok], k[ok]
    r = np.round(seg, 5)
    swap = (r[:, 0, 0] > r[:, 1, 0]) | ((r[:, 0, 0] == r[:, 1, 0]) & (r[:, 0, 1] > r[:, 1, 1]))
    r[swap] = r[swap][:, ::-1]
    _, inv, cnt = np.unique(r.reshape(-1, 4), axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    kmin = np.full(len(cnt), np.iinfo(np.int64).max)
    kmax = np.full(len(cnt), np.iinfo(np.int64).min)
    np.minimum.at(kmin, inv, k)
    np.maximum.at(kmax, inv, k)
    draw = (cnt == 1) | (kmin != kmax)
    if level == "body":
        draw = cnt == 1                       # every tetrahedron is inside the body
    first = np.unique(inv, return_index=True)[1]
    sel = first[draw]
    return seg[sel], (a, b)


def _set_title(ax, title, auto, **kw):
    """Title of a figure: ``True`` = the automatic text ``auto``, a string = that text,
    ``False`` or None = no title (a title already on ``ax`` is left alone)."""
    if title is True:
        ax.set_title(auto, **kw)
    elif title not in (False, None):
        ax.set_title(str(title), **kw)


# spectra: neutrons are blue and photons red; every further spectrum in a figure gets the next
# shade and line style
SPECTRUM_COLORS = {"neutron": ("#1f5fd6", "#6fb1f5", "#0b2a6b", "#3fa0c8"),
                   "photon": ("#d62728", "#f58a7a", "#7a0f14", "#e0559a")}
_SPECTRUM_STYLES = ("-", "--", ":", "-.")


def _spectrum_legend(ax, runs, title=False, **legend_kw):
    """Color, legend and title of the spectra on ``ax``: ``runs`` = ``[(name, [(particle,
    artist), ...]), ...]``, added to the runs drawn on ``ax`` before. One run: the legend says
    only "neutron" / "photon"; more runs: it names the run too, and there is no automatic title."""
    runs = getattr(ax, "_phitskit_spectra", []) + list(runs)
    ax._phitskit_spectra = runs
    names = [n for n, _ in runs]
    if len(set(names)) < len(names):               # two runs with one name: number them
        names = [f"{n} ({names[:i + 1].count(n)})" if names.count(n) > 1 else n
                 for i, n in enumerate(names)]
    for i, (name, (_, curves)) in enumerate(zip(names, runs)):
        for part, art in curves:
            shades = SPECTRUM_COLORS[part]
            art.set_edgecolor(shades[i % len(shades)])
            art.set_linestyle(_SPECTRUM_STYLES[i % len(_SPECTRUM_STYLES)])
            art.set_label(part if len(runs) == 1 else f"{name}, {part}")
    ax.legend(**legend_kw)
    old = getattr(ax, "_phitskit_auto_title", None)
    if len(runs) > 1 and old and ax.get_title() == old:
        ax.set_title("")                           # it named the first run only
    if title is True and len(runs) == 1:
        parts = [p for p, _ in runs[0][1]]
        ax._phitskit_auto_title = (f"{names[0]}: {' and '.join(parts)} "
                                   f"{'spectra' if len(parts) > 1 else 'spectrum'} at the beam port")
        ax.set_title(ax._phitskit_auto_title)
    elif title is not True:
        _set_title(ax, title, "")


def plot_outlines(ph, axis="z", value=0.0, ax=None, level="organ", resolution=0.1,
                  swap=False, halo=True, title=False, **style):
    """Draw the region outlines of :func:`slice_outlines` on ``ax`` (for example over a dose
    map). ``swap=True`` puts the second in-plane axis horizontal. ``style`` overrides
    :data:`OUTLINE_STYLE` (``color``, ``linewidth``, ``alpha``, ...), e.g. ``color="black"``.
    ``halo`` draws a thin dark edge under each line (:data:`OUTLINE_HALO`; ``False`` for none,
    or a dict of ``Stroke`` arguments) so white lines stay visible on light colors.
    ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own text.
    Returns the ``LineCollection``."""
    from matplotlib import patheffects as pe
    from matplotlib.collections import LineCollection

    if ax is None:
        ax = plt.gca()
    seg, _ = slice_outlines(ph, axis, value, level, resolution)
    if swap:
        seg = seg[:, :, ::-1]
    lc = LineCollection(seg, **(OUTLINE_STYLE | style))
    if halo:
        h = OUTLINE_HALO | (halo if isinstance(halo, dict) else {})
        lc.set_path_effects([pe.Stroke(**h), pe.Normal()])
    ax.add_collection(lc, autolim=False)
    _set_title(ax, title, f"{_label(ph)}  {_PLANE[axis]} outlines, {axis} = {value:g} cm")
    return lc


def plot_slice(ph, axis="z", value=0.0, ax=None, color_by="group", values=None,
               cmap="jet", log=False, value_label="value", include=None, exclude=None,
               include_groups=None, exclude_groups=None, legend=True, edges=False,
               title=True, slice_resolution=0.1, outlines=None, outline_level="organ"):
    """Planar cut through a phantom at ``axis = value`` (cm).

    For an MRCP phantom every tetrahedron crossed by the plane becomes a filled triangle or
    quadrilateral, so the cut is exact. For a voxel phantom the plane of voxels containing
    ``value`` is drawn without interpolation. For an ORNL stylized phantom the plane is
    evaluated directly from the PHITS surfaces at ``slice_resolution``. Transverse cuts (``axis="z"``) are shown with
    anterior up.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    axis : {"x", "y", "z"}
        Normal of the cutting plane: ``"x"`` sagittal, ``"y"`` coronal, ``"z"`` transverse.
    value : float
        Plane position in cm.
    ax : matplotlib.axes.Axes, optional
        Axes to draw into; a new figure is created if omitted.
    color_by : {"group", "organ", "value"}
        ``"group"``: anatomical color of the tissue group; ``"organ"``: a distinct color
        per organ ID; ``"value"``: color by ``values`` through ``cmap``.
    values : dict[int, float], optional
        Scalar per organ ID for ``color_by="value"``, e.g. organ doses from
        :func:`phitskit.values_from_tally`. Organs without a value are drawn gray.
    cmap : str or Colormap
        Color map for ``color_by="value"``.
    log : bool
        Logarithmic color scale for ``color_by="value"``.
    value_label : str
        Color-bar label for ``color_by="value"``.
    include, exclude : list of int, optional
        Organ IDs to keep / remove (e.g. from ``ph.find("Liver")``).
    include_groups, exclude_groups : list of str, optional
        Tissue groups to keep / remove (see ``phitskit.TISSUE_GROUPS``).
    legend : bool
        Show the tissue-group legend (``color_by="group"``).
    edges : bool
        Outline every tetrahedron cut (MRCP only), useful to inspect the mesh.
    title : bool or str
        Automatic title, a custom title, or ``False`` for none.
    slice_resolution : float
        Pixel size in cm for ORNL (CSG) phantoms, whose cuts are evaluated directly from
        the surfaces. Ignored for MRCP and voxel phantoms.
    outlines : bool, optional
        Draw the region outlines (:func:`plot_outlines`). Default: on for
        ``color_by="value"`` (where neighboring organs can get the same color), else off.
    outline_level : {"organ", "group", "body"}
        Which boundaries to outline (see :func:`slice_outlines`).

    Returns
    -------
    matplotlib.axes.Axes

    Examples
    --------
    >>> am.plot_slice("z", 46)                                   # transverse cut through the heart
    >>> am.plot_slice("x", 3.5, color_by="organ", legend=False)  # sagittal cut, one color per organ
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 6))
    norm = _value_norm(values, log) if color_by == "value" else None
    if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
        tags, (a, b) = _voxel_slice(ph, ax, axis, value, color_by, values, cmap, norm,
                                    include, exclude, include_groups, exclude_groups,
                                    slice_resolution)
    else:
        poly, tags, _, (a, b) = ph.mesh.slice(axis, value, mask=ph.mask(
            include, exclude, include_groups, exclude_groups))
        col = ph.colors_for(tags, color_by=color_by, values=values, cmap=cmap, norm=norm)
        pc = PolyCollection(poly, facecolors=col, edgecolors=col if not edges else "0.2",
                            linewidths=0.05 if edges else 0.15, antialiased=False)
        ax.add_collection(pc)
    if outlines or (outlines is None and color_by == "value"):
        plot_outlines(ph, axis, value, ax, level=outline_level, resolution=slice_resolution)
    bmin, bmax = ph.bounds
    ia, ib = "xyz".index(a), "xyz".index(b)
    ax.set_xlim(bmin[ia], bmax[ia])
    ax.set_ylim(bmin[ib], bmax[ib])
    if axis == "z":            # radiological convention: anterior up -> flip y
        ax.invert_yaxis()
    ax.set_aspect("equal")
    ax.set_xlabel(_AXNAME[a])
    ax.set_ylabel(_AXNAME[b])
    _set_title(ax, title, f"{_label(ph)}  {_PLANE[axis]} cut, {axis} = {value:g} cm")
    _legend_or_cbar(ph, ax, tags, color_by, legend,
                    (cmap, norm, value_label) if color_by == "value" else None)
    return ax


def plot_orthogonal(ph, point=(0.0, 0.0, 0.0), color_by="group", figsize=(14, 7.5),
                    legend=True, title=True, **kw):
    """Coronal, sagittal and transverse cuts through one point, side by side.

    Dashed lines in the coronal and sagittal panels mark where the other cuts lie.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    point : tuple of float
        ``(x, y, z)`` in cm.
    color_by : {"group", "organ", "value"}
        See :func:`plot_slice`.
    figsize : tuple of float
        Figure size in inches.
    legend : bool
        Show the tissue-group legend next to the transverse panel.
    title : bool or str
        Automatic title on each panel, one custom title for the figure, or ``False`` for none.
    **kw
        Passed to :func:`plot_slice` (e.g. ``values``, ``exclude_groups``).

    Returns
    -------
    matplotlib.figure.Figure
    """
    x, y, z = point
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 0.75, 1.25], wspace=0.35)
    if isinstance(title, str):
        fig.suptitle(title)
        title = False
    axc, axs, axt = (fig.add_subplot(gs[i]) for i in range(3))
    plot_slice(ph, "y", y, ax=axc, color_by=color_by, legend=False, title=title, **kw)
    plot_slice(ph, "x", x, ax=axs, color_by=color_by, legend=False, title=title, **kw)
    plot_slice(ph, "z", z, ax=axt, color_by=color_by, legend=False, title=title, **kw)
    for a, v in ((axc, None),):
        a.axhline(z, color="k", lw=0.6, ls="--")
        a.axvline(x, color="k", lw=0.6, ls="--")
    axs.axhline(z, color="k", lw=0.6, ls="--")
    axs.axvline(y, color="k", lw=0.6, ls="--")
    if legend and color_by == "group":
        group_legend(axt, {o.group for o in ph.organs.values()})
    return fig


def plot_projection(ph, view="front", ax=None, color_by="group", values=None, cmap="jet",
                    log=False, value_label="value", include=None, exclude=None,
                    include_groups=None, exclude_groups=None, pixel=0.25, shading=True,
                    legend=True, title=True, background="white"):
    """Shaded orthographic 3D-like view of the selected tissues.

    The first surface of the selection seen along the viewing direction is drawn and shaded
    with a light from the upper left. MRCP: a z-buffer of the boundary triangles of the
    selected tetrahedra, shaded with their true normals. Voxel: first voxel hit along each
    grid line, shaded with normals of the smoothed depth map. Remove outer tissues to reveal
    the anatomy, e.g.
    ``exclude_groups=["skin", "muscle", "adipose/RST", "breast", "lymph_nodes", "air"]``.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    view : {"front", "back", "left", "right"}
        Viewing side. ``"left"`` means the viewer stands on the phantom's left (+x).
        In the front view the phantom's right side is on the image left.
    ax : matplotlib.axes.Axes, optional
    color_by : {"group", "organ", "value"}
        ``"group"``: anatomical color of the tissue group; ``"organ"``: a distinct color
        per organ ID; ``"value"``: color by ``values`` through ``cmap``.
    values : dict[int, float], optional
        Scalar per organ ID for ``color_by="value"``, e.g. organ doses from
        :func:`phitskit.values_from_tally`. Organs without a value are drawn gray.
    cmap : str or Colormap
        Color map for ``color_by="value"``.
    log : bool
        Logarithmic color scale for ``color_by="value"``.
    value_label : str
        Color-bar label for ``color_by="value"``.
    include, exclude : list of int, optional
        Organ IDs to keep / remove (e.g. from ``ph.find("Liver")``).
    include_groups, exclude_groups : list of str, optional
        Tissue groups to keep / remove (see ``phitskit.TISSUE_GROUPS``).
    pixel : float
        Image pixel size in cm (MRCP only; voxel views use the voxel size).
    shading : bool
        Apply lighting; ``False`` gives flat colors.
    legend : bool
        Legend of the tissue groups shown.
    title : bool or str
        Automatic title, a custom title, or ``False`` for none.
    background : str
        Background color.

    Returns
    -------
    matplotlib.axes.Axes

    Examples
    --------
    >>> am.plot_projection("front")                                        # skin
    >>> am.plot_projection("left", include_groups=["Cortical bone", "Spongiosa"])  # skeleton
    """
    import matplotlib as mpl
    from matplotlib.colors import to_rgba

    if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
        from .render import voxel_project

        sel = ph.mask_volume(include, exclude, include_groups, exclude_groups)
        if not sel.any():
            raise ValueError("selection is empty")
        lab, depth, normal, (u0, u1, v0, v1) = voxel_project(
            np.where(sel, ph.labels, 0), ph.spacing, ph.origin, view=view)
        if hasattr(ph, "refine_projection"):   # CSG phantom: exact first surface per ray
            ids = np.unique(ph.labels[sel]).tolist()
            lab, depth = ph.refine_projection(lab, depth, view, (u0, u1, v0, v1),
                                              cells=[i for i in ids if i])
    else:
        m = ph.mask(include, exclude, include_groups, exclude_groups)
        if not m.any():
            raise ValueError("selection is empty")
        lab, depth, normal, (u0, u1, v0, v1) = project(
            ph.mesh.nodes, ph.mesh.tets[m], ph.mesh.tags[m], view=view, pixel=pixel)
    filled = lab >= 0
    uniq = np.unique(lab[filled])
    norm = _value_norm(values, log) if color_by == "value" else None
    lut = ph.colors_for(uniq, color_by=color_by, values=values, cmap=cmap, norm=norm)
    rgb = np.zeros(lab.shape + (4,))
    rgb[...] = to_rgba(background)
    rgb[filled] = lut[np.searchsorted(uniq, lab[filled])]
    if shading:
        rgb = shade(rgb, normal, filled)
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 9))
    ax.imshow(rgb, extent=(u0, u1, v0, v1), origin="upper", interpolation="antialiased",
              aspect="auto")
    ua, usgn, va, _, _ = VIEWS[view]
    ax.set_xlabel("xyz"[ua] + " (cm)")
    ax.set_ylabel("xyz"[va] + " (cm)")
    if usgn < 0:  # image axis is -coordinate: label ticks with the true coordinate
        ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda t, _: f"{0.0 - t:g}"))
    ax.set_aspect("equal")
    _set_title(ax, title, f"{_label(ph)}, {view} view")
    _legend_or_cbar(ph, ax, uniq, color_by, legend,
                    (cmap, norm, value_label) if color_by == "value" else None)
    return ax


def plot_organ_3d(ph, organs, ax=None, color_by="group", alpha=1.0, max_faces=300_000,
                  elev=10, azim=-60, seed=0, title=False):
    """3D surfaces of one or more organs with matplotlib's ``Poly3DCollection``.

    MRCP: boundary triangles of each organ's tetrahedra. Voxel: exposed voxel faces.
    Best for single organs or small groups; very large surfaces are randomly thinned to
    ``max_faces`` per organ.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    organs : int, str or list
        Organ IDs, name patterns (case-insensitive regular expressions, e.g. ``"^Liver"``,
        ``"Kidney"``) or tissue-group names (e.g. ``"Lungs"``), in any mix.
    ax : mpl_toolkits.mplot3d.axes3d.Axes3D, optional
        3D axes; created if omitted.
    color_by : {"group", "organ"}
        Color scheme.
    alpha : float
        Surface opacity.
    max_faces : int
        Maximum number of faces drawn per organ.
    elev, azim : float
        Initial camera elevation and azimuth in degrees.
    seed : int
        Random seed for face thinning.
    title : bool or str
        ``False`` (default) for no title, ``True`` for an automatic one, or your own text.

    Returns
    -------
    mpl_toolkits.mplot3d.axes3d.Axes3D

    Examples
    --------
    >>> am.plot_organ_3d(["^Liver", "Kidney", "Spleen"])
    """
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from .organs import TISSUE_GROUPS

    if isinstance(organs, (str, int)):
        organs = [organs]
    ids = []
    for o in organs:
        if isinstance(o, (int, np.integer)):
            ids.append(int(o))
        elif o in TISSUE_GROUPS:
            ids += ph.ids_in_groups(o)
        else:
            ids += ph.find(o)
    if not ids:
        raise ValueError(f"No organ matches {organs}")
    if ax is None:
        fig = plt.figure(figsize=(7, 7))
        ax = fig.add_subplot(projection="3d")
    rng = np.random.default_rng(seed)
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for u in sorted(set(ids)):
        if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
            from .render import voxel_surface

            msk = ph.labels == u
            if not msk.any():
                continue
            ii = np.argwhere(msk)
            a0, a1 = ii.min(0), ii.max(0) + 1
            sub_origin = ph.origin + a0 * ph.spacing
            tri = voxel_surface(msk[a0[0]:a1[0], a0[1]:a1[1], a0[2]:a1[2]],
                                ph.spacing, sub_origin)
        else:
            mask = ph.mesh.tags == u
            if not mask.any():
                continue
            tri = ph.mesh.nodes[ph.mesh.boundary_faces(mask)]
        if len(tri) > max_faces:
            tri = tri[rng.choice(len(tri), max_faces, replace=False)]
        col = ph.colors_for(np.array([u]), color_by=color_by)[0]
        # simple head-light shading
        nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
        light = np.array([np.cos(np.radians(azim)), np.sin(np.radians(azim)), 0.6])
        light /= np.linalg.norm(light)
        f = 0.35 + 0.65 * np.abs(nrm @ light)
        fc = np.tile(col, (len(tri), 1))
        fc[:, :3] *= f[:, None]
        fc[:, 3] = alpha
        ax.add_collection3d(Poly3DCollection(tri, facecolors=fc, edgecolors="none"))
        lo = np.minimum(lo, tri.reshape(-1, 3).min(0))
        hi = np.maximum(hi, tri.reshape(-1, 3).max(0))
    ctr, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(ctr[0] - r, ctr[0] + r)
    ax.set_ylim(ctr[1] - r, ctr[1] + r)
    ax.set_zlim(ctr[2] - r, ctr[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("x (cm)")
    ax.set_ylabel("y (cm)")
    ax.set_zlabel("z (cm)")
    _set_title(ax, title, f"{_label(ph)}: " + ", ".join(display_label(o) for o in organs))
    return ax
