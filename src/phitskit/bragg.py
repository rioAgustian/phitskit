"""Bragg-peak analysis: depth-dose metrics and an analytical reference curve.

* :func:`bragg_metrics` measures a depth-dose curve (from PHITS or anywhere else): peak
  depth, distal R90/R80/R50/R20, distal fall-off, peak-to-entrance ratio.
* :func:`bortfeld_bragg` is the analytical Bragg curve of Bortfeld (1997) for protons in
  water: an independent reference to compare PHITS against, and a fast stand-in for
  learning and for testing SOBP methods before running PHITS.

References: T. Bortfeld, "An analytical approximation of the Bragg curve for therapeutic
proton beams", Med. Phys. 24, 2024-2033 (1997).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

__all__ = ["bragg_metrics_result", "bragg_metrics", "bortfeld_bragg", "bortfeld_sigma"]

_ALPHA = 0.0022   # cm MeV^-p (Bragg-Kleeman, water)
_P = 1.77


@dataclass
class bragg_metrics_result:
    """Characteristic depths of a Bragg curve (all in cm)."""

    peak_depth: float          # depth of maximum dose
    r90: float                 # distal depth where dose falls to 90 % of max
    r80: float                 # distal 80 % (best estimate of the mean proton range)
    r50: float
    r20: float
    distal_falloff_80_20: float
    proximal_r90: float        # proximal depth where dose first reaches 90 %
    peak_width_80: float       # width of the peak at 80 % (proximal 80 % to distal 80 %)
    peak_to_entrance: float    # D_max / D(entrance)

    def as_dict(self):
        return asdict(self)


def _crossing(z, d, level, start, step):
    """First depth from index ``start`` going in direction ``step`` where d crosses ``level``."""
    i = start
    while 0 <= i + step < len(d):
        a, b = d[i], d[i + step]
        if (a - level) * (b - level) <= 0 and a != b:
            return z[i] + (level - a) * (z[i + step] - z[i]) / (b - a)
        i += step
    return np.nan


def bragg_metrics(z, dose, smooth=0, entrance_depth=None) -> bragg_metrics_result:
    """Measure a depth-dose curve.

    Parameters
    ----------
    z : depth of the bin centers [cm]
    dose : dose per bin (any unit; normalized internally)
    smooth : int
        Optional running-mean width (bins) to suppress Monte Carlo noise before measuring.
    entrance_depth : float, optional
        Depth used for the entrance dose (default: mean of the first 2 % of the curve).
    """
    z = np.asarray(z, float)
    d = np.asarray(dose, float)
    if smooth and smooth > 1:
        k = np.ones(int(smooth)) / int(smooth)
        d = np.convolve(d, k, mode="same")
    i = int(np.nanargmax(d))
    # parabolic refinement of the peak
    if 0 < i < len(d) - 1 and (d[i - 1] - 2 * d[i] + d[i + 1]) != 0:
        off = 0.5 * (d[i - 1] - d[i + 1]) / (d[i - 1] - 2 * d[i] + d[i + 1])
        zp = z[i] + off * (z[i + 1] - z[i])
        dmax = d[i] - 0.25 * (d[i - 1] - d[i + 1]) * off
    else:
        zp, dmax = z[i], d[i]
    dn = d / dmax
    if entrance_depth is None:
        n = max(1, int(0.02 * len(d)))
        d_ent = np.mean(dn[:n])
    else:
        d_ent = np.interp(entrance_depth, z, dn)
    r = {lvl: _crossing(z, dn, lvl, i, +1) for lvl in (0.9, 0.8, 0.5, 0.2)}
    p90 = _crossing(z, dn, 0.9, i, -1)
    p80 = _crossing(z, dn, 0.8, i, -1)
    return bragg_metrics_result(zp, r[0.9], r[0.8], r[0.5], r[0.2], r[0.2] - r[0.8], p90,
                        r[0.8] - p80, 1.0 / d_ent if d_ent > 0 else np.nan)


def bortfeld_sigma(energy, energy_spread=0.01):
    """Range straggling plus energy-spread width sigma [cm] of Bortfeld's model."""
    R0 = _ALPHA * energy**_P
    s_mono = 0.012 * R0**0.935
    s_E = energy_spread * energy
    return np.sqrt(s_mono**2 + (s_E * _ALPHA * _P * energy ** (_P - 1)) ** 2)


def bortfeld_bragg(z, energy, energy_spread=0.01, epsilon=0.1, fluence=1.0):
    """Analytical depth dose of a broad proton beam in water (Bortfeld 1997, eq. 29).

    Parameters
    ----------
    z : depth [cm]
    energy : initial energy [MeV]
    energy_spread : relative 1-sigma energy spread (0.01 = 1 %)
    epsilon : fraction of primary fluence in the low-energy tail (0 to about 0.2)
    fluence : primary fluence [cm^-2]

    Returns
    -------
    dose in MeV/g per incident fluence ``fluence`` (i.e. 1.602e-10 Gy per MeV/g).
    """
    from scipy.special import pbdv

    z = np.atleast_1d(np.asarray(z, float))
    R0 = _ALPHA * energy**_P
    sig = bortfeld_sigma(energy, energy_spread)
    pre = fluence / (1 + 0.012 * R0)
    D = np.zeros_like(z)
    far = z < R0 - 10 * sig
    zz = R0 - z[far]
    D[far] = pre * (17.93 * zz**-0.435 + (0.444 + 31.7 * epsilon / R0) * zz**0.565)
    near = (~far) & (z <= R0 + 5 * sig)
    zeta = (R0 - z[near]) / sig
    d1 = pbdv(-0.565, -zeta)[0]
    d2 = pbdv(-1.565, -zeta)[0]
    D[near] = (pre * np.exp(-zeta**2 / 4) * sig**0.565
               * (11.26 / sig * d1 + (0.157 + 11.26 * epsilon / R0) * d2))
    return D if np.ndim(z) else float(D[0])


# CamelCase names of phitskit < 0.16, kept as aliases
BraggMetrics = bragg_metrics_result
