"""Spread-out Bragg peak (SOBP) from a library of pristine Bragg peaks.

Workflow::

    energies = pk.sobp_energies(proximal=10, distal=15)          # cm of water
    pk.write_bragg_library("runs/library", energies)            # run on your PC
    lib = pk.bragg_library.from_phits("runs/library")             # or .from_bortfeld(...)
    plan = pk.design_sobp(lib, proximal=10, distal=15)
    plan.plot()
    pk.write_water_input("runs/sobp.inp", plan.beams())          # verify with PHITS

The weights solve a non-negative least-squares problem: the weighted sum of pristine
peaks should equal 1 on the plateau (and, optionally, stay low beyond it).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .beam import proton_beam, csda_range_water, energy_for_range

__all__ = ["bragg_library", "sobp_plan", "sobp_energies", "design_sobp", "sobp_metrics"]


def sobp_energies(proximal, distal, spacing=None, n=None, distal_margin=None):
    """Beam energies [MeV] whose ranges cover ``[proximal, distal]`` cm of water.

    The deepest layer's CSDA range lies ``distal_margin`` beyond ``distal`` (default:
    1.5 x the range straggling sigma, about 0.45 cm at 15 cm) so that the plateau, not the
    distal fall-off, covers the target edge. Ranges are spaced by ``spacing`` cm
    (default: about one peak width, 0.02 x distal, within 0.15-0.4 cm) or split into
    ``n`` layers.
    """
    from .bragg import bortfeld_sigma

    if distal_margin is None:
        distal_margin = 1.5 * float(bortfeld_sigma(energy_for_range(distal)))
    top = distal + distal_margin
    if n is None:
        spacing = spacing or min(0.4, max(0.15, 0.02 * distal))
        n = int(np.ceil((top - proximal) / spacing)) + 1
    ranges = np.linspace(top, proximal, n)
    return np.round(energy_for_range(ranges), 3)


@dataclass
class bragg_library:
    """Pristine Bragg peaks on a common depth grid: ``dose[k]`` for ``energies[k]``."""

    z: np.ndarray
    energies: np.ndarray
    dose: np.ndarray
    errors: np.ndarray | None = None
    source: str = ""

    @classmethod
    def from_bortfeld(cls, energies, z=None, energy_spread=0.01, epsilon=0.1):
        """Library from the analytical Bortfeld (1997) curves (no PHITS needed)."""
        from .bragg import bortfeld_bragg

        energies = np.asarray(energies, float)
        z = np.arange(0.05, csda_range_water(energies.max()) * 1.15, 0.1) if z is None else np.asarray(z)
        D = np.array([bortfeld_bragg(z, E, energy_spread, epsilon) for E in energies])
        return cls(z, energies, D, None, "Bortfeld (1997) analytical model")

    @classmethod
    def from_phits(cls, folder, pattern="*_idd.out"):
        """Library from PHITS depth-dose outputs written by :func:`write_bragg_library`.

        The energy of each run is read from its input file next to the output.
        """
        from .tally import read_depth_dose

        folder = Path(folder)
        files = sorted(folder.rglob(pattern))
        if not files:
            raise FileNotFoundError(f"no {pattern} files under {folder}")
        rows = []
        for f in files:
            inp = f.with_name(f.name.replace("_idd.out", ".inp"))
            E = None
            if inp.exists():
                import re

                t = inp.read_text()
                m = re.search(r"\beg0\s*=\s*([\d.Ee+-]+)", t) or re.search(r"\be0\s*=\s*([\d.Ee+-]+)", t)
                E = float(m.group(1)) if m else None
            z, d, e = read_depth_dose(f)
            rows.append((E, z, d, e))
        rows.sort(key=lambda r: r[0])
        z = rows[0][1]
        return cls(z, np.array([r[0] for r in rows]), np.array([r[2] for r in rows]),
                   np.array([r[3] for r in rows]), f"PHITS ({folder})")


@dataclass
class sobp_plan:
    """Result of :func:`design_sobp`."""

    library: bragg_library
    weights: np.ndarray
    proximal: float
    distal: float
    dose: np.ndarray = field(repr=False)
    metrics: dict = field(default_factory=dict)

    @property
    def z(self):
        return self.library.z

    @property
    def energies(self):
        return self.library.energies

    def table(self):
        """Energies, ranges and relative weights as a pandas DataFrame."""
        import pandas as pd

        w = self.weights / self.weights.sum()
        return pd.DataFrame({"energy_MeV": self.energies,
                             "csda_range_cm": np.round(csda_range_water(self.energies), 3),
                             "weight": w}).query("weight > 0").reset_index(drop=True)

    def beams(self, energy_spread=0.01, spot_sigma=0.3):
        """``[(proton_beam, weight), ...]`` for :func:`phitskit.write_water_input`."""
        w = self.weights / self.weights.sum()
        return [(proton_beam(float(E), energy_spread, spot_sigma), float(wi))
                for E, wi in zip(self.energies, w) if wi > 0]

    def plot(self, ax=None, show_peaks=True, title=True):
        """SOBP with its weighted pristine peaks. ``title``: automatic title, a custom title, or
        ``False`` for none."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.5))
        norm = np.mean(self.dose[(self.z >= self.proximal) & (self.z <= self.distal)])
        if show_peaks:
            for wk, dk in zip(self.weights, self.library.dose):
                if wk > 0:
                    ax.plot(self.z, wk * dk / norm, color="0.6", lw=0.7)
        ax.plot(self.z, self.dose / norm, color="#c0392b", lw=2, label="SOBP")
        ax.axvspan(self.proximal, self.distal, color="#f4c7c3", alpha=0.35, lw=0,
                   label="target depth")
        ax.set_xlabel("Depth in water (cm)")
        ax.set_ylabel("Relative dose")
        ax.set_ylim(0, 1.25)
        ax.set_xlim(0, self.z.max())
        m = self.metrics
        _set_title(ax, title, f"SOBP {self.proximal:g}-{self.distal:g} cm: flatness "
                   f"{100 * m['flatness']:.1f} %, {int((self.weights > 0).sum())} layers")
        ax.legend(frameon=False, loc="upper left")
        return ax


def sobp_metrics(z, dose, proximal, distal):
    """Flatness and characteristic depths of an SOBP.

    ``flatness`` = (D_max - D_min) / (D_max + D_min) inside ``[proximal, distal]``;
    ``modulation_90`` = distance from proximal to distal 90 % of the plateau mean;
    ``entrance_to_plateau`` = D(entrance) / plateau mean.
    """
    z = np.asarray(z)
    d = np.asarray(dose, float)
    plat = (z >= proximal) & (z <= distal)
    mean = d[plat].mean()
    dn = d / mean
    dmax, dmin = dn[plat].max(), dn[plat].min()
    above = np.nonzero(dn >= 0.9)[0]
    prox90 = z[above[0]] if len(above) else np.nan
    i = above[-1] if len(above) else 0
    dist90 = (z[i] + (0.9 - dn[i]) * (z[i + 1] - z[i]) / (dn[i + 1] - dn[i])
              if 0 <= i < len(z) - 1 and dn[i + 1] != dn[i] else np.nan)
    j = np.nonzero(dn >= 0.8)[0]
    k = j[-1] if len(j) else 0
    dist80 = (z[k] + (0.8 - dn[k]) * (z[k + 1] - z[k]) / (dn[k + 1] - dn[k])
              if 0 <= k < len(z) - 1 and dn[k + 1] != dn[k] else np.nan)
    n0 = max(1, int(0.02 * len(d)))
    return {"flatness": float((dmax - dmin) / (dmax + dmin)),
            "max_deviation": float(max(dmax - 1, 1 - dmin)),
            "proximal_90": float(prox90), "distal_90": float(dist90),
            "distal_80": float(dist80), "modulation_90": float(dist90 - prox90),
            "entrance_to_plateau": float(dn[:n0].mean())}


def design_sobp(library: bragg_library, proximal, distal, distal_weight=0.0, margin=0.0):
    """Weights of pristine peaks that give a flat dose on ``[proximal, distal]`` cm.

    Parameters
    ----------
    library : bragg_library
        Pristine peaks (PHITS or analytical). Only peaks whose R80 lies between
        ``proximal - 1`` cm and ``distal`` + 1.5 straggling sigmas + 1 mm are used, so extra
        deeper peaks in the library cannot stretch the plateau.
    proximal, distal : float
        Plateau limits [cm].
    distal_weight : float
        Optional penalty on dose beyond ``distal`` (keeps the fall-off sharp).
    margin : float
        Fit the plateau on ``[proximal + margin, distal - margin]``.
    """
    from scipy.optimize import nnls

    from .bragg import bragg_metrics

    from .bragg import bortfeld_sigma

    z, D = library.z, library.dose
    r80 = np.array([bragg_metrics(z, d).r80 for d in D])
    deepest = distal + 1.5 * float(bortfeld_sigma(energy_for_range(distal))) + 0.1
    use = (r80 >= proximal - 1.0) & (r80 <= deepest)
    if not use.any():
        raise ValueError("no pristine peak has its range near the requested plateau")
    plat = (z >= proximal + margin) & (z <= distal - margin)
    A = D[use][:, plat].T
    b = np.ones(plat.sum())
    if distal_weight > 0:
        beyond = z > distal + 0.3
        A = np.vstack([A, distal_weight * D[use][:, beyond].T])
        b = np.concatenate([b, np.zeros(beyond.sum())])
    scale = A.max()
    w_use, _ = nnls(A / scale, b)
    w = np.zeros(len(D))
    w[use] = w_use / scale
    dose = w @ D
    plan = sobp_plan(library, w, proximal, distal, dose)
    plan.metrics = sobp_metrics(z, dose, proximal, distal)
    return plan


# CamelCase names of phitskit < 0.16, kept as aliases
BraggLibrary = bragg_library
SOBPPlan = sobp_plan
