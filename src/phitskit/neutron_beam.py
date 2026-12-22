"""Idealized neutron beams for BNCT benchmarks: a parallel disc of monoenergetic neutrons or of
a given spectrum, with no BSA behind it.

Published BNCT benchmarks often irradiate a head with such a beam (e.g. Hervé, Sauzet &
Santos, arXiv:2102.02698: 10 eV ... 10 keV neutrons from a 21 cm disc). A :class:`neutron_beam`
goes wherever :func:`phitskit.simulate_bnct` takes a beam::

    beam = pk.neutron_beam(energy=1e-2, radius=10.5)          # 10 keV, 21 cm disc
    res = pk.simulate_bnct(beam, pk.load_ornl("AMALE"), tumor=tumor, angle=90)
    res.per_source("brain")                                  # Gy per source neutron

Every tally is per source neutron. ``intensity`` (neutrons per second through the disc) only
sets the rates of the result tables (``res.table()`` in Gy/min); it does not change the run, so
runs that differ only in intensity are the same run.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

__all__ = ["neutron_beam"]

PROTONS_PER_MA = 6.241509074e15


@dataclass(eq=False)
class neutron_beam:
    """A parallel disc beam of neutrons, monoenergetic or with a spectrum.

    Parameters
    ----------
    energy : float, optional
        Neutron energy [MeV] of a monoenergetic beam (e.g. ``1e-2`` for 10 keV).
    spectrum : (edges, weights), optional
        Instead of ``energy``: bin edges [MeV] (n+1, increasing) and the relative number of
        neutrons in each of the n bins (flat per lethargy inside a bin, as for BSA spectra).
    radius : float
        Disc radius [cm]; the source is uniform over the disc.
    intensity : float
        Neutrons per second through the disc, only for rates in the result tables
        (default 1e9 n/s).
    photon_fraction : float
        Optional photon contamination: photons per neutron, with ``photon_energy`` [MeV].
    """

    energy: float | None = None
    spectrum: tuple | None = None
    radius: float = 5.0
    intensity: float = 1e9
    photon_fraction: float = 0.0
    photon_energy: float = 1.0
    name: str = "neutron-beam"
    bsa: str = field(init=False, default="neutron-beam")

    def __post_init__(self):
        if (self.energy is None) == (self.spectrum is None):
            raise ValueError("give either energy= (MeV) or spectrum=(edges, weights)")
        if not self.radius > 0:
            raise ValueError("radius must be > 0 cm")
        if not self.intensity > 0:
            raise ValueError("intensity must be > 0 neutrons/s")
        if self.photon_fraction < 0:
            raise ValueError("photon_fraction must be >= 0")
        if self.energy is not None:
            e = float(self.energy)
            if not e > 0:
                raise ValueError("energy must be > 0 MeV")
            self.energy = e
            edges = np.array([e * (1 - 1e-6), e * (1 + 1e-6)])
            w = np.array([1.0])
        else:
            edges, w = (np.asarray(a, float) for a in self.spectrum)
            if edges.ndim != 1 or w.ndim != 1 or len(edges) != len(w) + 1:
                raise ValueError("spectrum needs n+1 edges and n weights")
            if np.any(np.diff(edges) <= 0) or edges[0] <= 0:
                raise ValueError("spectrum edges must be positive and increasing")
            if np.any(w < 0) or w.sum() <= 0:
                raise ValueError("spectrum weights must be >= 0 and not all zero")
        self.bsa = self.name
        self.e_lo, self.e_hi = edges[:-1], edges[1:]
        area = np.pi * self.radius ** 2
        # BSA-result convention: fluence per bin per source particle; sum x area = 1 neutron
        self.neutron = w / w.sum() / area
        self.photon = None             # photon contamination is written by source_lines

    def fingerprint(self) -> str:
        """What identifies the beam for phitskit's run cache (intensity is not part of it)."""
        e = "spectrum" if self.energy is None else repr(self.energy)
        return (f"neutron_beam|{e}|{self.radius!r}|{self.photon_fraction!r}|"
                f"{self.photon_energy!r}|" + ",".join(f"{v:.9e}" for v in self.e_lo) + "|"
                + ",".join(f"{v:.9e}" for v in self.e_hi)
                # spectrum weights (monoenergetic keys are unchanged, so their cached runs stay)
                + ("" if self.energy is not None else
                   "|" + ",".join(f"{v:.9e}" for v in self.neutron)))

    # simulate_bnct reads the beam radius and the rate conversion from these
    @property
    def port_radius(self) -> float:
        return float(self.radius)

    @property
    def current_mA(self) -> float:
        """The intensity expressed as the 'current' that phitskit's rate tables use (one
        source neutron counts as one source proton)."""
        return float(self.intensity) / PROTONS_PER_MA

    def describe(self) -> str:
        if self.energy is not None:
            e = self.energy
            txt = (f"{e * 1e6:g} eV" if e < 1e-3 else f"{e * 1e3:g} keV" if e < 1 else f"{e:g} MeV")
        else:
            txt = f"spectrum {self.e_lo[0]:.3g}-{self.e_hi[-1]:.3g} MeV, {len(self.e_lo)} bins"
        return f"neutron beam {txt}, disc r = {self.radius:g} cm"

    def source_lines(self, trcl: str) -> list[str]:
        """``[Source]`` sub-sources of this beam (``trcl`` places and turns the disc)."""
        n_tot = 1.0 + self.photon_fraction
        L = [f"  totfact = {n_tot:.6e}     $ source particles per source neutron"]
        subs = [("neutron", 1.0)] + ([("photon", self.photon_fraction)]
                                     if self.photon_fraction > 0 else [])
        for part, wgt in subs:
            L += [f" <source> = {wgt:.6e}",
                  f"   s-type =   1                $ parallel disc beam ({self.describe()})",
                  f"     proj =  {part}",
                  f"       r0 =  {self.radius:.5f}",
                  "       x0 =  0.0", "       y0 =  0.0", "       z0 =  0.0", "       z1 =  0.0",
                  "      dir =   1.0",
                  f"     trcl =  {trcl}"]
            if part == "photon":
                L.append(f"       e0 =  {self.photon_energy:.6e}")
            elif self.energy is not None:
                L.append(f"       e0 =  {self.energy:.6e}")
            else:
                L += ["   e-type =   1", f"       ne =  {-len(self.e_lo)}              $ flat per lethargy in each bin"]
                w = self.neutron * np.pi * self.radius ** 2
                L += [f"        {a:.6e}  {b:.6e}" for a, b in zip(self.e_lo, w)]
                L.append(f"        {float(self.e_hi[-1]):.6e}")
        return L


# CamelCase names of phitskit < 0.16, kept as aliases
NeutronBeam = neutron_beam
