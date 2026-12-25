"""Preview a BNCT irradiation set-up before running PHITS: where the beam goes.

:func:`beam_setup` places the beam exactly as :func:`phitskit.simulate_bnct` will, from the
same arguments (``angle``/``tilt`` or ``direction``, ``tumor``, ``gap``, ``position``), and
returns a :class:`beam_setup_result`. Its figures show the phantom, the tumor (GTV, CTV, PTV), the beam
port, the beam and the beam shaping assembly (BSA) behind the port:

>>> import phitskit as pk
>>> ph = pk.load_mrcp("AM")
>>> tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
>>> setup = pk.beam_setup("ardana-sardjono", ph, angle=60, tilt=20, tumor=tum)
>>> print(setup)                 # port position, depth of the target, BSA clearance
>>> setup.plot()                 # axial cut through the tumor, front and side views
>>> setup.plot_3d().show()       # interactive 3D: rotate, zoom, hide parts
>>> res = pk.simulate_bnct(pk.load_dump("ardana-sardjono"), ph, angle=60, tilt=20, tumor=tum)

The BSA is drawn as its envelope cylinder (static views) or its real layers (3D), and
:attr:`beam_setup_result.clearance` tells whether that cylinder would cut into the body, which a real
treatment cannot do: move the angle, the gap or the target then.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np

from ._compat import deprecate_fields, renamed_kwargs
from .bnct_dose import (tumor_sphere, _centers_and_points, _direction, _inside_body, _rotation,
                        _spec, aim_beam, beam_angles, beam_direction, organ_centroid)

__all__ = ["beam_setup_result", "beam_setup_warning", "bsa_collision_error", "beam_setup", "plot_beam_setup",
           "plot_beam_setup_3d"]


class beam_setup_warning(UserWarning):
    """The BSA would cut into the body, or the beam port is inside it."""


class bsa_collision_error(ValueError):
    """:func:`phitskit.simulate_bnct` refuses a set-up where the BSA cuts into the body."""

_BEAM = "#C0392B"
_BSA = "#5D6D7E"
_TUMOR = {"GTV": "#C0392B", "CTV": "#E67E22", "PTV": "#F1C40F"}


# --------------------------------------------------------------------------- beam and BSA
def _bsa_model(beam):
    """The BSA model behind ``beam`` (a name, BSA, bsa_result or dump), or None."""
    from .bnct import load_bsa

    for obj in (beam, getattr(beam, "bsa", None)):
        if obj is None:
            continue
        if hasattr(obj, "slabs"):
            return obj
        if hasattr(obj, "model") and callable(obj.model):
            return obj.model()
        if isinstance(obj, str) and obj:
            name = obj[4:] if obj.lower().startswith("bsa_") else obj
            try:
                return load_bsa(name).model()
            except ValueError:
                continue
    return None


def _port_radius(beam, model, radius):
    if radius is not None:
        return float(radius)
    r = getattr(beam, "port_radius", None)
    if r:
        return float(r)
    if model is not None:
        return float(model.port_radius)
    return 6.0


# --------------------------------------------------------------------------- set-up
@dataclass
class beam_setup_result:
    """Where the beam goes: made by :func:`beam_setup`.

    Attributes
    ----------
    position : center of the beam port [cm], phantom coordinates.
    direction : unit vector the beam travels along.
    angle, tilt : the same direction in degrees (:func:`phitskit.beam_angles`).
    radius : beam (aperture) radius [cm].
    target : the point the beam is aimed at (tumor center or organ centroid), or None.
    tumor : the :class:`phitskit.tumor_sphere`, or None.
    bsa : the BSA model drawn behind the port, or None.
    depth : distance [cm] from the skin to the target along the axis (None without a target).
    clearance : smallest distance [cm] from the BSA envelope cylinder to the body; negative
        when the BSA would cut into the body. None without a BSA.
    port_in_body : True if the port center lies inside the body (simulate_bnct refuses it).
    """

    phantom: object
    position: np.ndarray
    direction: np.ndarray
    radius: float
    target: np.ndarray | None = None
    tumor: tumor_sphere | None = None
    bsa: object = None
    gap: float | None = None
    depth: float | None = None
    clearance: float | None = None
    port_in_body: bool = False
    beam_length: float = 0.0
    notes: list = field(default_factory=list)

    @property
    def angle(self) -> float:
        return beam_angles(self.direction)[0]

    @property
    def tilt(self) -> float:
        return beam_angles(self.direction)[1]

    @property
    def collides(self) -> bool:
        """True if the BSA envelope cylinder cuts into the body."""
        return self.clearance is not None and self.clearance < 0

    def simulate_kwargs(self) -> dict:
        """``position`` and ``direction`` for :func:`phitskit.simulate_bnct`, so the run uses
        exactly this set-up."""
        return {"position": tuple(float(p) for p in self.position),
                "direction": tuple(float(d) for d in self.direction)}

    def __repr__(self):
        p = ", ".join(f"{v:.1f}" for v in self.position)
        d = ", ".join(f"{v:.3f}" for v in self.direction)
        lines = [f"beam_setup_result: angle {self.angle:g} deg, tilt {self.tilt:g} deg "
                 f"(direction {d})",
                 f"  beam port center ({p}) cm, beam radius {self.radius:g} cm"]
        if self.target is not None:
            t = ", ".join(f"{v:.1f}" for v in self.target)
            dist = float(np.linalg.norm(self.target - self.position))
            lines.append(f"  target ({t}) cm, {dist:.1f} cm from the port"
                         + (f", {self.depth:.1f} cm below the skin" if self.depth is not None else ""))
        if self.bsa is not None and self.clearance is not None:
            state = ("CUTS INTO THE BODY by" if self.collides else "clear of the body by")
            lines.append(f"  BSA {getattr(self.bsa, 'name', '')} (envelope r = {self.bsa.radius:g} cm): "
                         f"{state} {abs(self.clearance):.1f} cm")
        if self.port_in_body:
            lines.append("  WARNING: the port is inside the body; increase the gap or move it")
        lines += [f"  note: {n}" for n in self.notes]
        return "\n".join(lines)

    # ---- geometry in 3D
    def _frame(self):
        R = _rotation(self.direction)
        return R[:, 0], R[:, 1], R[:, 2]

    def _cylinder_points(self, t0, t1, r, n=48):
        """Points on the rims of a cylinder about the beam axis, from ``t0`` to ``t1`` cm."""
        e1, e2, d = self._frame()
        phi = np.linspace(0, 2 * np.pi, n, endpoint=False)
        ring = r * (np.outer(np.cos(phi), e1) + np.outer(np.sin(phi), e2))
        return np.vstack([self.position + t0 * d + ring, self.position + t1 * d + ring])

    def _bsa_span(self):
        m = self.bsa
        return m.z_rear - m.port_z, max(m.z_front - m.port_z, 0.0)

    # ---- static figure
    def plot(self, views=("axial", "front", "side"), window: float | None = 35.0, axes=None,
             show_bsa=True, figsize=None, legend=True, title=True, **slice_kw):
        """Static preview: the beam, port, BSA and tumor over the phantom.

        Parameters
        ----------
        views : any of ``"axial"`` (cut through the target, anterior up), ``"coronal"``,
            ``"sagittal"`` (cuts through the target), ``"front"``, ``"back"``, ``"left"``,
            ``"right"`` (outside views of the body) and ``"side"`` (the side the beam comes
            from, left or right).
        window : half-width [cm] of the region shown around the target (or the port), or None
            for the whole phantom and BSA.
        axes : matplotlib axes to draw into, one per view.
        show_bsa : draw the BSA envelope behind the port.
        title : automatic title on each view, one custom title for the figure, or ``False`` for
            none.
        slice_kw : passed to the phantom plot (e.g. ``exclude_groups=[...]``).

        Returns
        -------
        list of matplotlib.axes.Axes
        """
        import matplotlib.pyplot as plt

        from .plotting import _set_title, plot_projection, plot_slice
        from .render import VIEWS

        views = [views] if isinstance(views, str) else list(views)
        if axes is None:
            figsize = figsize or (5.2 * len(views), 6.2)
            _, axes = plt.subplots(1, len(views), figsize=figsize, squeeze=False)
            axes = list(axes[0])
        center = self.target if self.target is not None else self.position
        ph = self.phantom
        out = []
        for view, ax in zip(views, axes):
            v = view
            if v == "side":
                v = "left" if self.direction[0] < 0 else "right"
            if v in ("axial", "coronal", "sagittal"):
                normal = {"axial": "z", "coronal": "y", "sagittal": "x"}[v]
                k = "xyz".index(normal)
                plot_slice(ph, normal, float(center[k]), ax=ax, legend=False, title=False,
                           **slice_kw)
                ia, ib = [i for i in range(3) if i != k]
                proj = (lambda P, ia=ia, ib=ib: np.atleast_2d(P)[:, [ia, ib]])
                cut = (k, float(center[k]), ia, ib, 1)
                name = f"{v} cut, {normal} = {center[k]:.1f} cm"
            else:
                plot_projection(ph, v, ax=ax, legend=False, title=False, **slice_kw)
                ua, usgn, va, kn, _ = VIEWS[v]
                proj = (lambda P, ua=ua, usgn=usgn, va=va:
                        np.column_stack([usgn * np.atleast_2d(P)[:, ua], np.atleast_2d(P)[:, va]]))
                cut = (kn, float(center[kn]), ua, va, usgn)   # BSA: plane through the target
                name = f"{v} view"
            self._draw(ax, proj, show_bsa, cut)
            if window is not None:
                c = proj(center)[0]
                flip = ax.yaxis_inverted()
                ax.set_xlim(c[0] - window, c[0] + window)
                ax.set_ylim((c[1] + window, c[1] - window) if flip else (c[1] - window, c[1] + window))
            else:
                ax.autoscale()
            _set_title(ax, title is True, f"{name}\nangle {self.angle:g}°, tilt {self.tilt:g}°",
                       fontsize=10)
            if self.collides:
                ax.text(0.5, 0.02, f"BSA cuts {-self.clearance:.1f} cm into the body",
                        transform=ax.transAxes, ha="center", va="bottom", color="white",
                        fontsize=9, fontweight="bold", zorder=10,
                        bbox=dict(boxstyle="round", fc=_BEAM, ec="none"))
            out.append(ax)
        if isinstance(title, str) and out:
            out[0].figure.suptitle(title)
        if legend and out:
            hs, ls = out[0].get_legend_handles_labels()
            out[0].figure.legend(hs, ls, loc="lower center", ncol=len(hs), fontsize=9,
                                 frameon=False, bbox_to_anchor=(0.5, -0.04))
        return out

    def _draw(self, ax, proj, show_bsa, cut):
        from matplotlib.patches import Circle, Polygon
        from scipy.spatial import ConvexHull

        def hull(P):
            q = proj(P)
            try:
                return q[ConvexHull(q).vertices]
            except Exception:                                    # degenerate projection
                return q

        d = self.direction
        if show_bsa and self.bsa is not None:
            t0, t1 = self._bsa_span()
            h = hull(self._cylinder_points(t0, t1, self.bsa.radius))
            # the BSA where the plane through the target (parallel to the view) crosses it;
            # a projection of the whole assembly would cover the body and mislead
            if cut is not None:
                from matplotlib.lines import Line2D

                k, val, ia, ib, sgn = cut
                (a0, b0), (a1, b1) = h.min(0), h.max(0)
                pad = 1.0
                A, B = np.meshgrid(np.linspace(a0 - pad, a1 + pad, 600),
                                   np.linspace(b0 - pad, b1 + pad, 600))
                P = np.zeros(A.shape + (3,))
                P[..., ia], P[..., ib], P[..., k] = sgn * A, B, val
                q = P - self.position
                t = q @ d
                rho = np.linalg.norm(q - t[..., None] * d, axis=-1)
                inside = ((t >= t0) & (t <= t1) & (rho <= self.bsa.radius)).astype(float)
                if inside.any():
                    ax.contourf(A, B, inside, levels=[0.5, 1.5], colors=[_BSA], alpha=0.12,
                                zorder=2.5)
                    ax.contour(A, B, inside, levels=[0.5], colors="#2C3E50", linewidths=1.4,
                               linestyles="-.", zorder=2.6)
                ax.add_line(Line2D([], [], color="#2C3E50", lw=1.4, ls="-.",
                                   label="BSA (in the plane of the target)"))
        ax.add_patch(Polygon(hull(self._cylinder_points(0.0, self.beam_length, self.radius)),
                             closed=True, fc=_BEAM, ec="none", alpha=0.25, zorder=3,
                             label="beam"))
        port = hull(self._cylinder_points(0.0, 0.0, self.radius, n=64)[:64])
        ax.add_patch(Polygon(port, closed=True, fill=False, ec=_BEAM, lw=2.2, zorder=4,
                             label="beam port"))
        a = proj(np.vstack([self.position, self.position + self.beam_length * d]))
        ax.plot(a[:, 0], a[:, 1], color=_BEAM, lw=1.2, ls="--", zorder=4, label="beam axis")
        tip = proj(self.position + min(12.0, 0.5 * self.beam_length) * d)[0]
        base = proj(self.position)[0]
        if np.hypot(*(tip - base)) > 1.0:
            ax.annotate("", xy=tip, xytext=base,
                        arrowprops=dict(arrowstyle="-|>,head_length=0.8,head_width=0.4", color=_BEAM,
                                        lw=2.5), zorder=5)
        if self.tumor is not None:
            c = proj(np.asarray(self.tumor.center, float))[0]
            for name in ("PTV", "CTV", "GTV"):
                r = self.tumor.radii[name]
                ax.add_patch(Circle(c, r, fill=False, ec=_TUMOR[name], lw=1.6, zorder=4,
                                    label=name))
        elif self.target is not None:
            c = proj(self.target)[0]
            ax.plot(*c, marker="+", ms=14, mew=2, color=_BEAM, label="target")

    # ---- interactive figure
    def plot_3d(self, show_bsa=True, cutaway=90.0, opacity=0.3, bsa_opacity=0.6,
                include=None, exclude=None, include_groups=None, exclude_groups=None,
                resolution=None, height=750, width=None, title=True):
        """Interactive 3D preview (Plotly): the phantom with a see-through skin, the tumor,
        the beam and the real BSA layers at the beam port. Rotate with the mouse, zoom with
        the wheel, click a legend entry to hide it.

        Parameters
        ----------
        show_bsa : draw the BSA (with a ``cutaway`` wedge removed to show its layers).
        opacity : opacity of the body (default 0.3, so that the tumor shows), or
            ``{group_or_organ_name: opacity}``, e.g. ``{"skin": 0.1, "brain": 0.6}``.
        bsa_opacity : opacity of the BSA layers.
        include, exclude, include_groups, exclude_groups, resolution :
            tissue selection and detail, as in :func:`phitskit.plot_3d`.
        title : automatic title, a custom title, or ``False`` for none.

        Returns
        -------
        plotly.graph_objects.Figure
        """
        import plotly.graph_objects as go

        from .interactive import bsa_meshes, plot_3d

        fig = plot_3d(self.phantom, include=include, exclude=exclude,
                      include_groups=include_groups, exclude_groups=exclude_groups,
                      opacity=opacity, resolution=resolution, height=height, width=width,
                      title=False)
        e1, e2, d = self._frame()
        R = np.column_stack([e1, e2, d])
        if show_bsa and self.bsa is not None:
            for m in bsa_meshes(self.bsa, cutaway=cutaway):
                v = m["verts"].astype(float) - np.array([0.0, 0.0, self.bsa.port_z])
                w = self.position + v @ R.T
                f = m["faces"]
                fig.add_trace(go.Mesh3d(
                    x=w[:, 0], y=w[:, 1], z=w[:, 2], i=f[:, 0], j=f[:, 1], k=f[:, 2],
                    color=m["color"], opacity=bsa_opacity, name=f"BSA: {m['label']}",
                    showlegend=True, flatshading=True,
                    hovertemplate=f"BSA: {m['label']}<extra></extra>"))
        # beam: translucent cylinder from the port to the far side, and its axis
        n = 48
        P = self._cylinder_points(0.0, self.beam_length, self.radius, n)
        k = np.arange(n)
        f = np.vstack([np.column_stack([k, (k + 1) % n, n + k]),
                       np.column_stack([(k + 1) % n, n + (k + 1) % n, n + k])])
        fig.add_trace(go.Mesh3d(x=P[:, 0], y=P[:, 1], z=P[:, 2], i=f[:, 0], j=f[:, 1],
                                k=f[:, 2], color=_BEAM, opacity=0.25, name="beam",
                                hovertemplate="beam<extra></extra>"))
        a = np.vstack([self.position, self.position + self.beam_length * d])
        fig.add_trace(go.Scatter3d(x=a[:, 0], y=a[:, 1], z=a[:, 2], mode="lines",
                                   line=dict(color=_BEAM, width=5, dash="dash"),
                                   name="beam axis", hoverinfo="skip"))
        ring = np.vstack([P[:n], P[:1]])
        fig.add_trace(go.Scatter3d(
            x=ring[:, 0], y=ring[:, 1], z=ring[:, 2], mode="lines",
            line=dict(color=_BEAM, width=6), name="beam port",
            hovertemplate=(f"beam port ({self.position[0]:.1f}, {self.position[1]:.1f}, "
                           f"{self.position[2]:.1f}) cm, r = {self.radius:g} cm<extra></extra>")))
        tip = self.position + min(15.0, 0.5 * self.beam_length) * d
        fig.add_trace(go.Cone(x=[tip[0]], y=[tip[1]], z=[tip[2]], u=[d[0]], v=[d[1]], w=[d[2]],
                              sizemode="absolute", sizeref=4.0, anchor="tip", showscale=False,
                              colorscale=[[0, _BEAM], [1, _BEAM]], name="direction",
                              hoverinfo="skip"))
        if self.tumor is not None:
            u, v = np.mgrid[0:2 * np.pi:28j, 0:np.pi:15j]
            sph = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1)
            c = np.asarray(self.tumor.center, float)
            for name, o in (("GTV", 0.9), ("CTV", 0.35), ("PTV", 0.2)):
                r = self.tumor.radii[name]
                s = c + r * sph
                fig.add_trace(go.Surface(
                    x=s[..., 0], y=s[..., 1], z=s[..., 2], opacity=o, showscale=False,
                    colorscale=[[0, _TUMOR[name]], [1, _TUMOR[name]]], name=name,
                    showlegend=True, hovertemplate=f"{name}, r = {r:g} cm<extra></extra>"))
        elif self.target is not None:
            t = self.target
            fig.add_trace(go.Scatter3d(x=[t[0]], y=[t[1]], z=[t[2]], mode="markers",
                                       marker=dict(size=6, color=_BEAM, symbol="cross"),
                                       name="target"))
        side = np.cross(d, [0.0, 0.0, 1.0])
        side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-6 else np.array([0, -1.0, 0])
        if side[1] > 0:                                   # look from the front half
            side = -side
        eye = 1.9 * side + 0.15 * d + np.array([0.0, 0.0, 0.5])
        fig.update_layout(scene_camera=dict(eye=dict(x=eye[0], y=eye[1], z=eye[2]),
                                            up=dict(x=0, y=0, z=1)))
        if title:
            fig.update_layout(
                title=title if isinstance(title, str) else
                (f"Beam set-up: angle {self.angle:g}°, tilt {self.tilt:g}° "
                 "(drag to rotate, scroll to zoom)"),
                margin=dict(t=40))
        return fig


deprecate_fields(beam_setup_result, tumour="tumor")


@renamed_kwargs(tumour="tumor")
def beam_setup(beam=None, phantom=None, position=None, direction="+x", tumor=None,
               gap: float = 2.0, angle=None, tilt=None, target=None, radius=None,
               chunk: int = 1_000_000, warn: bool = True, phits_path=None,
               phantom_dir=None) -> beam_setup_result:
    """Place the beam as :func:`phitskit.simulate_bnct` will, without running PHITS.

    Parameters
    ----------
    beam : what goes to ``simulate_bnct``: a dump (``pk.load_dump(...)``), a BSA model
        (``pk.load_bsa(...)``), a :class:`phitskit.bsa_result`, or just the BSA name
        (``"kansai"``, ``"ardana-sardjono"``). It gives the beam radius and the BSA drawn
        behind the port; None draws the beam only.
    phantom : any loaded phitskit phantom: MRCP (ICRP 145 mesh, :func:`phitskit.load_mrcp`),
        ICRP 110 voxel (:func:`phitskit.load_voxel`) or ORNL (:func:`phitskit.load_ornl`).
        ``"AM"`` or ``"AF"`` loads the MRCP phantom (with ``phits_path``/``phantom_dir``).
    position, direction, angle, tilt, tumor, gap : as in :func:`phitskit.simulate_bnct`.
        Without ``position`` the port is aimed at ``tumor`` (or ``target``), ``gap`` cm from
        the skin.
    target : what to aim at when there is no tumor: organ name, tissue group or a point.
    radius : beam radius [cm] (default: the BSA aperture).
    warn : issue a :class:`beam_setup_warning` when the BSA cuts into the body or the port is
        inside it.

    Notes
    -----
    The collision check uses every element of the phantom: all tetrahedron vertices of an
    MRCP, all voxel corners of an ICRP 110 phantom, the voxelized ORNL body. The BSA is its
    envelope cylinder (radius ``bsa.radius``, from its rear face to the beam port).

    Returns
    -------
    beam_setup_result
        ``print(setup)``, ``setup.plot()``, ``setup.plot_3d()``.
    """
    if phantom is None:
        raise ValueError("give the phantom (pk.load_mrcp, pk.load_voxel or pk.load_ornl)")
    if isinstance(phantom, str):
        from .phantom import load_mrcp

        if phantom.upper() not in ("AM", "AF"):
            raise ValueError("phantom as text must be 'AM' or 'AF' (MRCP); load others first")
        phantom = load_mrcp(phantom.upper(), phits_path=phits_path, phantom_dir=phantom_dir)
    if angle is not None or tilt is not None:
        direction = beam_direction(angle or 0.0, tilt or 0.0)
    d = _direction(direction)
    model = _bsa_model(beam)
    rad = _port_radius(beam, model, radius)
    if tumor is not None and not isinstance(tumor, tumor_sphere):
        raise TypeError("tumor must be a tumor_sphere")
    aim = tumor if tumor is not None else target
    point = None
    if aim is not None:
        if isinstance(aim, tumor_sphere):
            point = np.asarray(aim.center, float)
        elif np.ndim(aim) == 1 and len(aim) == 3 and not isinstance(aim, str):
            point = np.asarray(aim, float)
        else:
            point = organ_centroid(phantom, aim)
    if position is None:
        if aim is None:
            raise ValueError("give position=, or a tumor (or target) to aim at")
        position = aim_beam(phantom, aim, d, gap=gap)
    position = np.asarray(position, float)

    # skin entry, far side of the body, and the BSA clearance in one pass over the body
    t_entry, t_far = np.inf, 0.0
    clear = np.inf
    span = None
    if model is not None:
        span = (model.z_rear - model.port_z, max(model.z_front - model.port_z, 0.0))
    # A voxel phantom is scanned by its surface voxels only (the body's extremes and its
    # nearest approach to the BSA lie on its surface), which is many times faster; a set-up
    # within a few voxels of touching the BSA is checked again with every voxel.
    surface = not hasattr(phantom, "mesh")
    for cen, p in (_surface_points(phantom, chunk) if surface
                   else _centers_and_points(phantom, None, chunk)):
        te, tf, cl = _scan(cen, p, position, d, model, span, entry=True)
        t_entry, t_far, clear = min(t_entry, te), max(t_far, tf), min(clear, cl)
    if surface and span is not None and clear < 2.0 * float(np.linalg.norm(phantom.spacing)):
        clear = np.inf
        for cen, p in _centers_and_points(phantom, None, chunk):
            clear = min(clear, _scan(cen, p, position, d, model, span, entry=False)[2])
    depth = None
    if point is not None:
        tp = float((point - position) @ d)
        if np.isfinite(t_entry):
            depth = tp - t_entry
    notes = []
    if point is not None:
        miss = np.linalg.norm((point - position) - ((point - position) @ d) * d)
        if miss > rad:
            notes.append(f"the beam axis passes {miss:.1f} cm from the target")
    in_body = bool(_inside_body(_spec(phantom), position))
    setup = beam_setup_result(phantom, position, d, rad, point, tumor, model, gap, depth,
                      None if span is None else float(clear), in_body,
                      beam_length=max(t_far + 5.0, 20.0), notes=notes)
    if warn and setup.collides:
        warnings.warn(f"at angle {setup.angle:g} deg, tilt {setup.tilt:g} deg the BSA cuts "
                      f"{-setup.clearance:.1f} cm into the body: this set-up is not possible. "
                      "Change the angle or tilt, or increase gap.", beam_setup_warning,
                      stacklevel=3)
    if warn and in_body:
        warnings.warn("the beam port is inside the body; simulate_bnct will refuse it",
                      beam_setup_warning, stacklevel=3)
    return setup


def _scan(cen, p, position, d, model, span, entry=True):
    """``(t_entry, t_far, clearance)`` of one chunk of body elements (see :func:`beam_setup`)."""
    t_entry, clear = np.inf, np.inf
    if entry:
        qc = cen - position                       # skin entry as in aim_beam: elements whose
        tc = qc @ d                               # center is within 2 cm of the axis
        near = np.linalg.norm(qc - tc[:, None] * d, axis=1) <= 2.0
        if near.any():
            t_entry = float(((p[near] - position) @ d).min())
    q = p.reshape(-1, 3) - position
    t = q @ d
    t_far = float(t.max()) if len(t) else 0.0
    if span is not None and len(t):
        rho = np.linalg.norm(q - t[:, None] * d, axis=1)
        t0, t1 = span
        dr = np.maximum(rho - model.radius, 0.0)
        dz = np.maximum(np.maximum(t0 - t, t - t1), 0.0)
        inside = (dr == 0) & (dz == 0)
        if inside.any():
            depth_in = np.minimum(model.radius - rho[inside],
                                  np.minimum(t[inside] - t0, t1 - t[inside]))
            clear = -float(depth_in.max())
        else:
            clear = float(np.hypot(dr, dz).min())
    return t_entry, t_far, clear


def _surface_points(phantom, chunk=1_000_000):
    """``(centers, corners)`` chunks of the surface voxels of a voxel phantom: body voxels with
    at least one of their 26 neighbors outside the body. Cached on the phantom."""
    idx = getattr(phantom, "_pk_surface_idx", None)
    if idx is None:
        body = np.asarray(phantom.labels) > 0
        core = np.pad(body, 1, constant_values=False)
        for ax in range(3):                       # 3x3x3 erosion, one axis at a time
            n = core.shape[ax]
            sl = lambda a, b: tuple(slice(a, b) if i == ax else slice(None) for i in range(3))
            core = np.concatenate([np.zeros_like(core[sl(0, 1)]),
                                   core[sl(0, n - 2)] & core[sl(1, n - 1)] & core[sl(2, n)],
                                   np.zeros_like(core[sl(0, 1)])], axis=ax)
        idx = np.argwhere(body & ~core[1:-1, 1:-1, 1:-1])
        try:
            phantom._pk_surface_idx = idx
        except AttributeError:
            pass
    sp, o = np.asarray(phantom.spacing, float), np.asarray(phantom.origin, float)
    corners = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    for s in range(0, len(idx), chunk):
        lo = o + idx[s:s + chunk] * sp
        yield lo + 0.5 * sp, lo[:, None, :] + corners[None] * sp


def plot_beam_setup(beam=None, phantom=None, views=("axial", "front", "side"), window=35.0,
                    **kw):
    """:func:`beam_setup` and :meth:`beam_setup_result.plot` in one call; returns the
    :class:`beam_setup_result` (its axes are ``setup.axes``)."""
    plot_kw = {k: kw.pop(k) for k in ("axes", "show_bsa", "figsize", "legend", "title") if k in kw}
    s = beam_setup(beam, phantom, **kw)
    s.axes = s.plot(views=views, window=window, **plot_kw)
    return s


def plot_beam_setup_3d(beam=None, phantom=None, **kw):
    """:func:`beam_setup` and :meth:`beam_setup_result.plot_3d` in one call; returns the Plotly
    figure."""
    names = ("show_bsa", "cutaway", "opacity", "bsa_opacity", "include", "exclude",
             "include_groups", "exclude_groups", "resolution", "height", "width", "title")
    plot_kw = {k: kw.pop(k) for k in names if k in kw}
    return beam_setup(beam, phantom, **kw).plot_3d(**plot_kw)


# CamelCase names of phitskit < 0.16, kept as aliases
BeamSetupWarning = beam_setup_warning
BSACollisionError = bsa_collision_error
BeamSetup = beam_setup_result
