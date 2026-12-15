"""High-level access to the ICRP Publication 145 mesh-type reference computational
phantoms (MRCP) as distributed with PHITS."""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

from .organs import GROUP_COLORS, TISSUE_GROUPS, Organ, build_organ_table
from .paths import mrcp_files
from .tetmesh import TetMesh

__all__ = ["MRCPPhantom", "load_mrcp"]


class MRCPPhantom:
    """An MRCP adult male (``"AM"``) or female (``"AF"``) phantom.

    Examples
    --------
    >>> import phitskit as pk
    >>> am = pk.load_mrcp("AM")                    # uses %PHITSPATH%
    >>> am = pk.load_mrcp("AM", phits_path="C:/phits")
    >>> am.plot_slice("z", 20)
    """

    def __init__(self, mesh: TetMesh, organs: dict[int, Organ], sex: str = "AM",
                 files: dict[str, Path] | None = None):
        self.mesh = mesh
        self.organs = organs
        self.sex = sex
        self.files = files or {}
        ids = np.unique(mesh.tags)
        for u in ids.tolist():  # tags without a .cell entry
            if u not in self.organs:
                self.organs[u] = Organ(id=u, name=f"Organ_{u}")
        self._group_index = {g: i for i, g in enumerate(TISSUE_GROUPS)}

    # ------------------------------------------------------------ loading
    @classmethod
    def load(cls, sex: str = "AM", phits_path: str | os.PathLike | None = None,
             phantom_dir: str | os.PathLike | None = None, cache=True, verbose=True):
        f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
        mesh = TetMesh.load(f["node"], f["ele"], cache=cache, verbose=verbose)
        organs = build_organ_table(f["cell"], f["material"])
        return cls(mesh, organs, sex=sex.upper(), files=f)

    # --------------------------------------------------------- organ info
    def __repr__(self):
        b = self.mesh.bounds
        return (f"<MRCPPhantom {self.sex}: {self.mesh.n_tets:,} tetrahedra, "
                f"{self.mesh.n_nodes:,} nodes, {len(self.organs)} organs/tissues, "
                f"bbox x[{b[0,0]:.1f},{b[1,0]:.1f}] y[{b[0,1]:.1f},{b[1,1]:.1f}] "
                f"z[{b[0,2]:.1f},{b[1,2]:.1f}] cm>")

    @property
    def height(self) -> float:
        """Phantom height in cm."""
        b = self.mesh.bounds
        return float(b[1, 2] - b[0, 2])

    def organ_table(self):
        """Organ list as a pandas DataFrame (id, name, group, density, volume, mass)."""
        import pandas as pd

        rows = [dict(id=o.id, name=o.name, group=o.group, density_g_cm3=o.density,
                     volume_cm3=o.volume, mass_g=o.mass) for o in self.organs.values()]
        return pd.DataFrame(rows).set_index("id").sort_index()

    def find(self, pattern: str) -> list[int]:
        """Organ IDs whose name contains ``pattern`` (case-insensitive, regex)."""
        import re

        r = re.compile(pattern, re.I)
        return [u for u, o in self.organs.items() if r.search(o.name)]

    def ids_in_groups(self, groups) -> list[int]:
        if isinstance(groups, str):
            groups = [groups]
        bad = set(groups) - set(TISSUE_GROUPS)
        if bad:
            raise ValueError(f"Unknown group(s) {bad}; choose from {TISSUE_GROUPS}")
        return [u for u, o in self.organs.items() if o.group in groups]

    def mask(self, include=None, exclude=None, include_groups=None, exclude_groups=None):
        """Boolean mask over tetrahedra selected by organ IDs and/or tissue groups."""
        tags = self.mesh.tags
        m = np.ones(len(tags), bool)
        inc = list(include or []) + (self.ids_in_groups(include_groups) if include_groups else [])
        exc = list(exclude or []) + (self.ids_in_groups(exclude_groups) if exclude_groups else [])
        if inc:
            m &= np.isin(tags, inc)
        if exc:
            m &= ~np.isin(tags, exc)
        return m

    # ------------------------------------------------------------- colours
    def colors_for(self, tags: np.ndarray, color_by: str = "group",
                   values: dict[int, float] | None = None, cmap="inferno", norm=None):
        """RGBA colours for an array of organ IDs.

        ``color_by``: ``"group"`` (anatomical colours), ``"organ"`` (distinct colour
        per organ), or ``"value"`` (use ``values={organ_id: value}`` with ``cmap``/``norm``).
        """
        import matplotlib as mpl
        from matplotlib.colors import to_rgba

        uniq, inv = np.unique(tags, return_inverse=True)
        if color_by == "group":
            lut = np.array([to_rgba(self.organs[u].color) for u in uniq.tolist()])
        elif color_by == "organ":
            base = mpl.colormaps["tab20"].colors + mpl.colormaps["tab20b"].colors \
                + mpl.colormaps["tab20c"].colors
            all_ids = sorted(self.organs)
            pos = {u: i for i, u in enumerate(all_ids)}
            lut = np.array([to_rgba(base[(pos[u] * 7) % len(base)]) for u in uniq.tolist()])
        elif color_by == "value":
            if values is None:
                raise ValueError("color_by='value' needs values={organ_id: value}")
            cm = mpl.colormaps[cmap] if isinstance(cmap, str) else cmap
            v = np.array([values.get(u, np.nan) for u in uniq.tolist()], float)
            if norm is None:
                norm = mpl.colors.Normalize(np.nanmin(v), np.nanmax(v))
            lut = cm(norm(v))
            lut[np.isnan(v)] = to_rgba("#d9d9d9")
        else:
            raise ValueError("color_by must be 'group', 'organ' or 'value'")
        return lut[inv.ravel()]

    # -------------------------------------------------------------- plots
    def plot_slice(self, axis="z", value=0.0, ax=None, **kw):
        from .plotting import plot_slice

        return plot_slice(self, axis=axis, value=value, ax=ax, **kw)

    def plot_orthogonal(self, point=(0.0, 0.0, 0.0), **kw):
        from .plotting import plot_orthogonal

        return plot_orthogonal(self, point=point, **kw)

    def plot_projection(self, view="front", ax=None, **kw):
        from .plotting import plot_projection

        return plot_projection(self, view=view, ax=ax, **kw)

    def plot_organ_3d(self, organs, ax=None, **kw):
        from .plotting import plot_organ_3d

        return plot_organ_3d(self, organs, ax=ax, **kw)


def load_mrcp(sex: str = "AM", phits_path=None, phantom_dir=None, cache=True, verbose=True):
    """Load an ICRP MRCP phantom shipped with PHITS. See :class:`MRCPPhantom`."""
    return MRCPPhantom.load(sex, phits_path=phits_path, phantom_dir=phantom_dir,
                            cache=cache, verbose=verbose)
