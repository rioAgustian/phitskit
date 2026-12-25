"""Proton (and ion) beams in water phantoms: PHITS inputs for Bragg peaks.

The simplest set-up, good for learning: a **water cube**, a pencil beam entering the
middle of its front face along +z, and the dose scored along the beam axis.

>>> import phitskit as pk
>>> beam = pk.proton_beam(energy=150)                  # MeV, Gaussian spot, 1 % energy spread
>>> water = pk.water_phantom()                         # 30 cm water cube, front face at z = 0
>>> water.plot(beam)                                  # see the set-up before running PHITS
>>> inp = pk.write_water_input("runs/p150.inp", beam, water)
>>> pk.run_phits(inp)
>>> z, d, err = pk.read_depth_dose("runs/p150_idd.out")

PHITS settings follow PHITS's recommended input for particle therapy
(``recommendation/ParticleTherapy``): event-generator mode (``e-mode = 2``), energy
straggling (``nedisp = 1``), Lynch angular straggling (``nspred = 2`` with
``ascat1 = 13.6``, ``ascat2 = 0.038``), EGS electrons (``negs = 1``) and ``letmat = -1``
(water) for LET tallies.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

__all__ = ["proton_beam", "water_phantom", "write_water_input", "write_bragg_library",
           "csda_range_water", "energy_for_range", "WATER_I_EV"]

WATER_I_EV = 75.0   # mean excitation energy of water used by PHITS (ATIMA) [eV]
_MP = 938.272088    # proton rest energy [MeV]
_ME = 0.51099895    # electron rest energy [MeV]


# --------------------------------------------------------------------------- beam
@dataclass
class proton_beam:
    """A Gaussian pencil beam traveling along +z.

    Parameters
    ----------
    energy : float
        Kinetic energy [MeV] (per nucleon for ions).
    energy_spread : float
        Energy spread as a fraction of ``energy`` (1 sigma). 0.01 = 1 %. Use 0 for a
        mono-energetic beam.
    spot_sigma : float
        Lateral spot size, 1 sigma [cm], at the source plane (0 = infinitely thin).
    x, y : float
        Spot position [cm] in the source plane.
    z : float
        Source plane [cm]; must lie in air/vacuum before the phantom (default -1 cm).
    particle : str
        PHITS ``proj`` name: ``"proton"``, ``"alpha"``, ``"12C"``, ...
    """

    energy: float = 150.0
    energy_spread: float = 0.01
    spot_sigma: float = 0.3
    x: float = 0.0
    y: float = 0.0
    z: float = -1.0
    particle: str = "proton"

    @property
    def fwhm(self) -> float:
        """Lateral FWHM [cm] (PHITS ``r1`` of ``s-type = 13``)."""
        return 2.3548200450309493 * self.spot_sigma

    @property
    def range_csda(self) -> float:
        """CSDA range in water [cm] of a proton of this energy (Bethe formula)."""
        return float(csda_range_water(self.energy))

    def source_lines(self, weight: float | None = None) -> list[str]:
        """``[Source]`` lines for this beam (one ``<source>`` subsection if ``weight`` is set)."""
        L = []
        if weight is not None:
            L.append(f"  <source> = {weight:.6e}")
        if self.spot_sigma > 0:
            L += ["   s-type =  13                $ Gaussian spot in the x-y plane",
                  f"       x0 =  {self.x:.4f}",
                  f"       y0 =  {self.y:.4f}",
                  f"       r1 =  {self.fwhm:.5f}           $ FWHM [cm] = 2.355 sigma"]
        else:
            L += ["   s-type =   1                $ pencil beam (axial line source)",
                  "       r0 =   0.0",
                  f"       x0 =  {self.x:.4f}",
                  f"       y0 =  {self.y:.4f}"]
        L += [f"       z0 =  {self.z:.4f}",
              f"       z1 =  {self.z:.4f}",
              "      dir =   1.0               $ along +z",
              f"     proj =  {self.particle}"]
        if self.energy_spread > 0:
            fwhm_e = 2.3548200450309493 * self.energy_spread * self.energy
            L += ["   e-type =   2                $ Gaussian energy spectrum",
                  f"      eg0 =  {self.energy:.4f}          $ centre [MeV/n]",
                  f"      eg1 =  {fwhm_e:.5f}           $ FWHM [MeV/n]",
                  f"      eg2 =  {max(self.energy - 3 * fwhm_e, 0.0):.4f}",
                  f"      eg3 =  {self.energy + 3 * fwhm_e:.4f}"]
        else:
            L.append(f"       e0 =  {self.energy:.4f}          $ energy [MeV/n]")
        return L


# --------------------------------------------------------------------------- phantom
@dataclass
class water_phantom:
    """A homogeneous water phantom with its front (beam-entrance) face at ``z = 0``.

    Parameters
    ----------
    shape : {"cube", "cylinder"}
        ``"cube"`` (default, the classic teaching set-up): a box of ``size`` (x, y, z) cm,
        centered on the beam axis. ``"cylinder"``: radius ``size[0]/2`` around the z axis,
        length ``size[2]``.
    size : float or (float, float, float)
        Edge length [cm] of a cube, or (width_x, width_y, depth_z).
    density : float
        g/cm^3.
    """

    shape: str = "cube"
    size: float | tuple = 30.0
    density: float = 1.0

    def __post_init__(self):
        s = self.size
        self.dims = np.array([s, s, s], float) if np.isscalar(s) else np.array(s, float)
        if self.shape not in ("cube", "cylinder"):
            raise ValueError("shape must be 'cube' or 'cylinder'")

    @property
    def depth(self) -> float:
        return float(self.dims[2])

    def surfaces(self) -> list[str]:
        wx, wy, wz = self.dims
        if self.shape == "cube":
            return [f"  10   rpp  {-wx/2:.4f} {wx/2:.4f}  {-wy/2:.4f} {wy/2:.4f}  0.0 {wz:.4f}"
                    "   $ water cube"]
        return [f"  10   rcc  0 0 0   0 0 {wz:.4f}   {wx/2:.4f}   $ water cylinder"]

    def plot(self, beam: "proton_beam | None" = None, ax=None, tally_radius: float | None = None,
             title=False):
        """Side view (x-z) of the phantom, the beam and its expected range.

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.2))
        wx, _, wz = self.dims
        ax.add_patch(Rectangle((0, -wx / 2), wz, wx, facecolor="#cfe3f5", edgecolor="#1f5f99",
                               lw=1.2, label=f"water {self.shape}"))
        if tally_radius:
            ax.add_patch(Rectangle((0, -tally_radius), wz, 2 * tally_radius, facecolor="none",
                                   edgecolor="0.3", ls="--", lw=0.8, label="tally cylinder"))
        if beam is not None:
            beams = beam if isinstance(beam, (list, tuple)) else [beam]
            for b in beams:
                b = b[0] if isinstance(b, tuple) else b
                R = b.range_csda
                ax.annotate("", xy=(min(R, wz), b.x), xytext=(b.z - 3, b.x),
                            arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=1.6))
                ax.plot([R, R], [b.x - 2.5 * max(b.spot_sigma, .3), b.x + 2.5 * max(b.spot_sigma, .3)],
                        color="#c0392b", lw=2)
                ax.text(R, b.x + 2.8 * max(b.spot_sigma, .3) + 0.4, f"{b.energy:g} MeV\nR = {R:.1f} cm",
                        ha="center", va="bottom", fontsize=9, color="#c0392b")
        ax.set_xlim(-5, wz + 3)
        ax.set_ylim(-wx / 2 - 3, wx / 2 + 3)
        ax.set_aspect("equal")
        ax.set_xlabel("z (cm)  [beam direction]")
        ax.set_ylabel("x (cm)")
        ax.legend(loc="upper right", fontsize=8, frameon=False)
        _set_title(ax, title, "Water phantom")
        return ax


# --------------------------------------------------------------------------- input
def write_water_input(path, beam, phantom: water_phantom | None = None, maxcas=20000, maxbch=10,
                      dz=0.1, tally_radius=None, lateral=False, let=False, rz_bins=(40, 4.0),
                      title=None) -> Path:
    """Write a PHITS input for a beam (or weighted beams) in a water phantom.

    Parameters
    ----------
    path : output ``.inp`` path; tally files are named after its stem.
    beam : proton_beam, or list of (proton_beam, weight) for a multi-energy field (e.g. a
        spread-out Bragg peak). Weights become ``<source> =`` subsections.
    phantom : water_phantom, optional
        Default: the 30 cm water cube.
    maxcas, maxbch : histories per batch, number of batches.
    dz : depth-bin width [cm] of the depth-dose tally.
    tally_radius : float, optional
        Radius of the depth-dose tally cylinder [cm]. Default: the largest cylinder
        inside the phantom, so the tally gives the *integral depth dose* (IDD).
    lateral : bool
        Add an r-z dose map (``rz_bins = (nr, rmax)``) for lateral profiles.
    let : bool
        Add a ``[T-LET]`` tally (dose-weighted LET spectra per depth bin, 1 mm resolution)
        to compute the dose-averaged LET.
    rz_bins : (int, float)
        Number of radial bins and maximum radius [cm] of the r-z map (``lateral=True``).
    title : str, optional
        Title of the PHITS input.

    Returns
    -------
    pathlib.Path
        The input file.

    Notes
    -----
    PHITS writes the tallies to the run folder: ``<stem>_idd.out`` (depth dose, MeV/source
    per bin) and, optionally, ``<stem>_rz.out`` and ``<stem>_let.out``.
    """
    phantom = phantom or water_phantom()
    path = Path(path)
    stem = path.stem
    if isinstance(beam, proton_beam):
        beams = [(beam, None)]
    else:
        beams = [(b, None) if isinstance(b, proton_beam) else (b[0], float(b[1])) for b in beam]
    wx, wy, wz = phantom.dims
    for b, _ in beams:
        if b.particle == "proton" and b.range_csda > wz - 1.0:
            import warnings

            warnings.warn(f"{b.energy:g} MeV protons have a {b.range_csda:.1f} cm range: the Bragg "
                          f"peak will not fit in the {wz:g} cm deep phantom. Use a deeper phantom, "
                          "e.g. water_phantom(size=(30, 30, 40)).", stacklevel=2)
    rmax = tally_radius or float(min(wx, wy) / 2)
    nz = int(round(wz / dz))
    first = beams[0][0]
    L = [f"[ Title ]\n{title or f'{first.particle} beam in a water {phantom.shape} (phitskit)'}\n"]
    L += ["[ Parameters ]",
          f" icntl    =           0",
          f" maxcas   = {maxcas:>11d}",
          f" maxbch   = {maxbch:>11d}",
          " e-mode   =           2       $ event generator (needed for [T-LET])",
          " nedisp   =           1       $ energy straggling (Bragg-peak shape)",
          " nspred   =           2       $ Lynch angular straggling (lateral spread)",
          " ascat1   =  13.6000000",
          " ascat2   = 3.800000000E-02",
          " negs     =           1       $ EGS5 electrons",
          " epstfl   =           1",
          " file(6)  =  phits.out",
          ""]
    L.append("[ Source ]")
    if len(beams) == 1 and beams[0][1] is None:
        L += beams[0][0].source_lines()
    else:
        L.append("  totfact = 1.0")
        for b, w in beams:
            L += b.source_lines(weight=w if w is not None else 1.0)
    L += ["", "[ Material ]",
          "mat[1]   H -0.1118983441   O -0.8881016559     $ water (mass fractions)",
          "mat[2]   N -0.755   O -0.232   Ar -0.013      $ air",
          "", "[ Surface ]"]
    L += phantom.surfaces()
    L += ["  99   so   500.0", "", "[ Cell ]",
          f"  1    1  -{phantom.density:.4f}   -10            $ water",
          "  2    2  -0.001205   10 -99         $ air",
          "  3   -1              99             $ outer void", ""]
    L += ["[ T-Deposit ]",
          "    title = Depth dose (integral over the tally cylinder)",
          "     mesh =  r-z",
          "   r-type =    2",
          "     rmin =   0.0",
          f"     rmax =   {rmax:.4f}",
          "       nr =    1",
          "   z-type =    2",
          "     zmin =   0.0",
          f"     zmax =   {wz:.4f}",
          f"       nz =   {nz}",
          "     unit =    2            $ MeV/source per bin",
          "   output =  dose",
          "     axis =    z",
          f"     file =  {stem}_idd.out",
          "     part =  all",
          "   epsout =    1", ""]
    if lateral:
        nr, rmx = rz_bins
        L += ["[ T-Deposit ]",
              "    title = Dose map (r-z) for lateral profiles",
              "     mesh =  r-z",
              "   r-type =    2", "     rmin =   0.0", f"     rmax =   {rmx:.4f}", f"       nr =   {nr}",
              "   z-type =    2", "     zmin =   0.0", f"     zmax =   {wz:.4f}", f"       nz =   {max(nz // 5, 1)}",
              "     unit =    1            $ MeV/cm^3/source",
              "   output =  dose", "     axis =   rz", f"     file =  {stem}_rz.out",
              "     part =  all", "   epsout =    1", ""]
    if let:
        L += ["[ T-LET ]",
              "    title = Dose-weighted LET spectra per depth bin",
              "     mesh =  r-z",
              "   r-type =    2", "     rmin =   0.0", f"     rmax =   {rmax:.4f}", "       nr =    1",
              "   z-type =    2", "     zmin =   0.0", f"     zmax =   {wz:.4f}", f"       nz =   {int(round(wz / 0.1))}",
              "   l-type =    3", "     lmin =  1.0000000E-02", "     lmax =   1000.0", "       nl =  150",
              "     unit =    2            $ MeV/(keV/um)/source",
              "   letmat =   -1            $ LET in water",
              "     axis =  let", f"     file =  {stem}_let.out",
              "     part =  all", "   epsout =    0", ""]
    L.append("[ End ]")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path


def write_bragg_library(folder, energies, phantom: water_phantom | None = None, energy_spread=0.01,
                        spot_sigma=0.3, maxcas=20000, maxbch=10, dz=0.1, let=False,
                        particle="proton") -> list[Path]:
    """Write one water-phantom input per energy (a library of pristine Bragg peaks).

    Also writes ``run_all.bat`` (Windows) and ``run_all.sh`` (Linux/macOS) that run them
    one after another. Returns the list of input paths ``<folder>/p<E>/p<E>.inp``.
    """
    folder = Path(folder)
    phantom = phantom or water_phantom()
    out = []
    for E in energies:
        tag = f"p{E:07.3f}".replace(".", "_") if particle == "proton" else f"{particle}{E:g}"
        b = proton_beam(energy=float(E), energy_spread=energy_spread, spot_sigma=spot_sigma,
                       particle=particle)
        out.append(write_water_input(folder / tag / f"{tag}.inp", b, phantom, maxcas=maxcas,
                                     maxbch=maxbch, dz=dz, let=let))
    bat = ["@echo off", "rem Runs every Bragg-peak input in this folder with PHITS",
           "if not defined PHITSPATH set PHITSPATH=C:\\phits"]
    sh = ["#!/bin/sh", "# Runs every Bragg-peak input in this folder with PHITS",
          'PHITS_SH="${PHITSPATH:-$HOME/phits}/bin/phits.sh"']
    for p in out:
        bat += [f"cd /d \"%~dp0{p.parent.name}\"",
                f"call \"%PHITSPATH%\\bin\\phits.bat\" {p.name} < nul", "cd /d \"%~dp0\""]
        sh += [f'(cd "$(dirname "$0")/{p.parent.name}" && "$PHITS_SH" {p.name})']
    (folder / "run_all.bat").write_text("\r\n".join(bat) + "\r\n")
    (folder / "run_all.sh").write_text("\n".join(sh) + "\n")
    return out


# --------------------------------------------------------------------------- ranges
def _stopping_power_water(T, I_eV=WATER_I_EV):
    """Electronic mass stopping power of water for protons [MeV cm^2/g] (Bethe, no corrections)."""
    T = np.asarray(T, float)
    K = 0.307075                    # MeV cm^2/mol
    ZA = 10.0 / 18.0153             # electrons per nucleon mass (mol/g) for H2O
    gamma = 1 + T / _MP
    b2 = 1 - 1 / gamma**2
    bg2 = b2 * gamma**2
    Tmax = 2 * _ME * bg2 / (1 + 2 * gamma * _ME / _MP + (_ME / _MP) ** 2)
    I = I_eV * 1e-6
    return K * ZA / b2 * (0.5 * np.log(2 * _ME * bg2 * Tmax / I**2) - b2)


def csda_range_water(energy, I_eV=WATER_I_EV, method="bethe"):
    """CSDA range of protons in water [cm] (density 1 g/cm^3).

    ``method="bethe"`` integrates the Bethe stopping power (I = 75 eV, as in PHITS/ATIMA)
    from 1 MeV upward, adding the 1 MeV residual range from the Bragg-Kleeman rule;
    accurate to about 1 % above 20 MeV. ``method="bragg-kleeman"`` uses
    R = 0.0022 E^1.77 (Bortfeld 1997).
    """
    E = np.atleast_1d(np.asarray(energy, float))
    if method == "bragg-kleeman":
        R = 0.0022 * E**1.77
    else:
        R = np.empty_like(E)
        for k, e in enumerate(E):
            if e <= 1.0:
                R[k] = 0.0022 * e**1.77
                continue
            t = np.geomspace(1.0, e, 2000)
            inv = 1.0 / _stopping_power_water(t, I_eV)
            R[k] = np.trapezoid(inv, t) + 0.0022 * 1.0**1.77
    return R if np.ndim(energy) else float(R[0])


def energy_for_range(range_cm, I_eV=WATER_I_EV):
    """Proton energy [MeV] whose CSDA range in water is ``range_cm`` (inverse of the Bethe range)."""
    E = np.linspace(1.0, 400.0, 4000)
    R = csda_range_water(E, I_eV)
    return np.interp(range_cm, R, E)


# CamelCase names of phitskit < 0.16, kept as aliases
ProtonBeam = proton_beam
WaterPhantom = water_phantom
