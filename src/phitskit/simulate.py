"""One-call simulations: phitskit writes the PHITS input, runs PHITS and reads the results.

The user never handles ``.inp`` or ``.out`` files:

>>> import phitskit as pk
>>> res = pk.simulate_water(pk.proton_beam(150))       # write, run, read
>>> res.plot()
>>> res.metrics.r80
>>> plan = pk.simulate_sobp(10, 15)                    # library, weights and a PHITS check

Every run lives in its own folder under ``phitskit_runs/``. A second call with the same
settings finds the finished run and loads it instead of running PHITS again (use
``rerun=True`` to force a new run). Without PHITS, ``backend="model"`` (or ``"auto"``)
gives the same result object from the analytical Bortfeld model.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .beam import proton_beam, water_phantom, write_water_input
from .bragg import bragg_metrics_result, bortfeld_bragg, bragg_metrics
from .paths import find_phits_path
from .phits_io import resolve_threads, run_phits, with_threads
from .sobp import bragg_library, sobp_plan, design_sobp, sobp_energies, sobp_metrics
from .tally import dose_averaged_let, read_depth_dose, read_let_spectra, read_tally

__all__ = ["water_result", "sobp_result", "phits_run_error", "check_phits", "simulate_water",
           "run_bragg_library", "simulate_sobp", "DEFAULT_RUN_DIR"]

DEFAULT_RUN_DIR = Path("phitskit_runs")
_MEV_TO_J = 1.602176634e-13


class phits_run_error(RuntimeError):
    """PHITS did not produce the expected results. The message ends with the last lines of
    ``phits.out`` (where PHITS reports input errors)."""


# --------------------------------------------------------------------------- helpers
def check_phits(phits_path=None, verbose=True) -> dict:
    """Find PHITS and report what phitskit will use.

    Returns ``{"found": bool, "root": Path | None, "message": str}``.
    """
    try:
        root = find_phits_path(phits_path)
    except FileNotFoundError as e:
        info = {"found": False, "root": None, "message": str(e)}
    else:
        exe = [p for p in (root / "bin").glob("phits*") if p.suffix in (".bat", ".sh", "")]
        info = {"found": True, "root": root,
                "message": f"PHITS found at {root}" + ("" if exe else " (no bin/phits.* script found)")}
    if verbose:
        print(info["message"])
    return info


def _beams_list(beam):
    if isinstance(beam, proton_beam):
        return [(beam, 1.0)]
    out = []
    for b in beam:
        out.append((b, 1.0) if isinstance(b, proton_beam) else (b[0], float(b[1])))
    return out


def _default_name(beams) -> str:
    if len(beams) == 1:
        b = beams[0][0]
        return f"{b.particle}_{b.energy:g}MeV"
    return f"{beams[0][0].particle}_{len(beams)}energies"


def _tail(path: Path, n=40) -> str:
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return "(no phits.out)"
    return "\n".join(lines[-n:])


def _choose_backend(backend, phits_path):
    if backend not in ("auto", "phits", "model"):
        raise ValueError("backend must be 'auto', 'phits' or 'model'")
    if backend == "model":
        return "model"
    try:
        find_phits_path(phits_path)
        return "phits"
    except FileNotFoundError:
        if backend == "phits":
            raise
        warnings.warn("PHITS was not found, so the analytical Bortfeld model is used instead. "
                      "Set PHITSPATH or pass phits_path= to run PHITS.", stacklevel=3)
        return "model"


# --------------------------------------------------------------------------- results
@dataclass
class water_result:
    """Results of a beam in a water phantom (from PHITS or from the analytical model).

    Attributes
    ----------
    z, dose, err : depth-bin centers [cm], dose per bin per source particle [MeV] (relative
        units for the model), relative statistical errors.
    lateral_r, lateral_z, lateral_dose, lateral_err : the r-z dose map
        ``lateral_dose[i_r, i_z]`` [MeV/cm^3/source] (``lateral=True``; PHITS only).
    let_z, let_d : depth-bin centers [cm] and dose-averaged LET [keV/um] (``let=True``).
    let_L, let_spectra : LET bin centers and the dose-weighted spectrum of each depth bin.
    source : ``"phits"`` or ``"model"``; ``cached`` is True when a finished run was reused.
    folder, input_file : where the run lives.
    """

    beams: list
    phantom: water_phantom
    histories: int
    dz: float
    tally_radius: float
    z: np.ndarray
    dose: np.ndarray
    err: np.ndarray
    source: str = "phits"
    cached: bool = False
    folder: Path | None = None
    input_file: Path | None = None
    lateral_r: np.ndarray | None = None
    lateral_z: np.ndarray | None = None
    lateral_dose: np.ndarray | None = None
    lateral_err: np.ndarray | None = None
    let_z: np.ndarray | None = None
    let_d: np.ndarray | None = None
    let_L: np.ndarray | None = None
    let_spectra: np.ndarray | None = None
    _metrics: bragg_metrics_result | None = field(default=None, repr=False)

    # ---- derived quantities
    @property
    def relative_dose(self) -> np.ndarray:
        """Dose normalized to its maximum."""
        return self.dose / np.nanmax(self.dose)

    @property
    def dose_gy(self) -> np.ndarray | None:
        """Mean absorbed dose in each depth bin [Gy per source particle] (PHITS only).

        The tally bins are discs of radius ``tally_radius`` and thickness ``dz``.
        """
        if self.source != "phits":
            return None
        mass_kg = math.pi * self.tally_radius ** 2 * self.dz * self.phantom.density * 1e-3
        return self.dose * _MEV_TO_J / mass_kg

    @property
    def metrics(self) -> bragg_metrics_result:
        """Bragg-peak metrics (R80, peak depth, fall-off, ...), measured once and kept."""
        if self._metrics is None:
            self._metrics = bragg_metrics(self.z, self.dose, smooth=3 if self.source == "phits" else 0)
        return self._metrics

    @property
    def peak_error(self) -> float:
        """Relative statistical error at the dose maximum."""
        return float(self.err[int(np.nanargmax(self.dose))])

    def summary(self) -> str:
        m = self.metrics
        beams = ", ".join(f"{b.energy:g} MeV" + (f" (w={w:.3f})" if len(self.beams) > 1 else "")
                          for b, w in self.beams[:4]) + (" ..." if len(self.beams) > 4 else "")
        src = {"phits": "PHITS", "model": "analytical model (Bortfeld 1997)"}[self.source]
        lines = [f"{self.beams[0][0].particle} beam: {beams}",
                 f"phantom: water {self.phantom.shape} "
                 f"{' x '.join(f'{v:g}' for v in self.phantom.dims)} cm, "
                 f"density {self.phantom.density:g}",
                 f"source: {src}" + (f", {self.histories:,} histories" if self.source == "phits" else "")
                 + (" (loaded from a previous run)" if self.cached else ""),
                 f"peak depth {m.peak_depth:.2f} cm | R90 {m.r90:.2f} | R80 {m.r80:.2f} cm | "
                 f"fall-off 80-20 {10 * m.distal_falloff_80_20:.1f} mm | peak/entrance {m.peak_to_entrance:.2f}"]
        if self.source == "phits":
            lines.append(f"statistical error at the peak: {100 * self.peak_error:.2f} %")
        if self.folder is not None:
            lines.append(f"run folder: {self.folder}")
        return "\n".join(lines)

    def __repr__(self):
        return f"<water_result\n{self.summary()}>"

    def to_dataframe(self):
        """Depth-dose table as a pandas DataFrame (``rel_err_%``: statistical error in %)."""
        import pandas as pd

        df = pd.DataFrame({"z_cm": self.z, "dose": self.dose, "relative_dose": self.relative_dose,
                           "rel_err_%": 100 * self.err})
        if self.dose_gy is not None:
            df["dose_Gy_per_source"] = self.dose_gy
        return df

    # ---- plots
    def plot(self, ax=None, normalize=True, errors=True, model=False, label=None, title=False,
             **kw):
        """Depth-dose curve, with the statistical error band and optionally the model.

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.2))
        y = self.relative_dose if normalize else self.dose
        lab = label or ("PHITS" if self.source == "phits" else "model")
        line, = ax.plot(self.z, y, label=lab, **kw)
        if errors and self.source == "phits":
            ax.fill_between(self.z, y * (1 - self.err), y * (1 + self.err), color=line.get_color(),
                            alpha=0.25, lw=0)
        if model and self.source == "phits":
            zz = np.linspace(self.z.min(), self.z.max(), 2000)
            d = sum(w * bortfeld_bragg(zz, b.energy, b.energy_spread) for b, w in self.beams)
            d = d / d.max() if normalize else d * (np.nanmax(self.dose) / d.max())
            ax.plot(zz, d, "--", color="0.35", lw=1, label="Bortfeld model")
        ax.set_xlabel("Depth in water (cm)")
        ax.set_ylabel("Relative dose" if normalize else "Dose per bin (MeV/source)")
        ax.set_xlim(0, self.z.max())
        ax.legend(frameon=False)
        _set_title(ax, title, "Depth dose in water")
        return ax

    def plot_lateral(self, depths=None, ax=None, normalize=True, title=False):
        """Lateral dose profiles at a few depths (needs ``lateral=True``).

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        if self.lateral_dose is None:
            raise ValueError("no lateral data: run simulate_water(..., lateral=True)")
        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.2))
        if depths is None:
            r80 = self.metrics.r80
            depths = [d for d in (1.0, 0.5 * r80, 0.9 * r80, self.metrics.peak_depth) if d > 0]
        for d in depths:
            k = int(np.argmin(abs(self.lateral_z - d)))
            prof = self.lateral_dose[:, k]
            if normalize and prof.max() > 0:
                prof = prof / prof.max()
            ax.plot(self.lateral_r, prof, label=f"z = {self.lateral_z[k]:.1f} cm")
        ax.set_xlabel("Radius (cm)")
        ax.set_ylabel("Relative dose" if normalize else "Dose (MeV/cm³/source)")
        ax.legend(frameon=False)
        _set_title(ax, title, "Lateral dose profiles in water")
        return ax

    def plot_let(self, ax=None, with_dose=True, title=False):
        """Dose-averaged LET versus depth (needs ``let=True``), with the dose for reference.

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        if self.let_d is None:
            raise ValueError("no LET data: run simulate_water(..., let=True)")
        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.2))
        ok = np.isfinite(self.let_d)
        ax.plot(self.let_z[ok], self.let_d[ok], color="#c0392b", label="dose-averaged LET")
        ax.set_xlabel("Depth in water (cm)")
        ax.set_ylabel("LET_d (keV/µm)")
        ax.set_xlim(0, self.z.max())
        if with_dose:
            ax2 = ax.twinx()
            ax2.plot(self.z, self.relative_dose, color="0.6", lw=1)
            ax2.set_ylabel("Relative dose", color="0.45")
        _set_title(ax, title, "Dose-averaged LET in water")
        return ax


@dataclass
class sobp_result:
    """Result of :func:`simulate_sobp`: the plan, its library and the PHITS check run."""

    plan: sobp_plan
    library: bragg_library
    check: water_result | None = None

    @property
    def metrics(self) -> dict:
        """Flatness and depths of the delivered SOBP (from the check run when there is one)."""
        if self.check is not None:
            return sobp_metrics(self.check.z, self.check.dose, self.plan.proximal, self.plan.distal)
        return self.plan.metrics

    def table(self):
        return self.plan.table()

    def summary(self) -> str:
        m = self.metrics
        src = "PHITS check run" if self.check is not None and self.check.source == "phits" else "plan"
        return (f"SOBP {self.plan.proximal:g}-{self.plan.distal:g} cm, "
                f"{int((self.plan.weights > 0).sum())} energies, library: {self.library.source}\n"
                f"{src}: flatness {100 * m['flatness']:.2f} %, proximal 90 % {m['proximal_90']:.2f} cm, "
                f"distal 90 % {m['distal_90']:.2f} cm, distal 80 % {m['distal_80']:.2f} cm, "
                f"entrance/plateau {m['entrance_to_plateau']:.2f}")

    def __repr__(self):
        return f"<sobp_result\n{self.summary()}>"

    def plot(self, ax=None, title=True):
        """Planned SOBP with its layers and, if available, the PHITS check run. ``title``:
        automatic title, a custom title, or ``False`` for none."""
        ax = self.plan.plot(ax=ax, title=title)
        if self.check is not None:
            z, d = self.check.z, self.check.dose
            plat = (z >= self.plan.proximal) & (z <= self.plan.distal)
            ax.plot(z, d / d[plat].mean(), color="#1B1B2F", lw=1.2,
                    label="PHITS check" if self.check.source == "phits" else "check")
            ax.legend(frameon=False, loc="upper left")
        return ax


# --------------------------------------------------------------------------- water runs
def _model_result(beams, phantom, dz, tally_radius) -> water_result:
    z = np.arange(dz / 2, phantom.depth, dz)
    d = sum(w * bortfeld_bragg(z, b.energy, b.energy_spread) for b, w in beams)
    return water_result(beams, phantom, 0, dz, tally_radius, z, d, np.zeros_like(z), "model")


def _load_phits_result(beams, phantom, histories, dz, tally_radius, inp: Path, lateral, let,
                       cached) -> water_result:
    stem = inp.stem
    folder = inp.parent
    idd = folder / f"{stem}_idd.out"
    try:
        z, dose, err = read_depth_dose(idd)
    except (FileNotFoundError, ValueError) as e:
        raise phits_run_error(f"{e}\n\nLast lines of {folder / 'phits.out'}:\n{_tail(folder / 'phits.out')}") from None
    res = water_result(beams, phantom, histories, dz, tally_radius, z, dose, err, "phits", cached,
                      folder, inp)
    if lateral:
        t = read_tally(folder / f"{stem}_rz.out")
        if t.maps:
            m = t.maps[0]
            try:
                v, r, zz = m.oriented("r", "z")
                e = m.error.T if (m.error is not None and m.xlabel.lower().startswith("r")) else m.error
            except ValueError:      # no axis titles: decide from the shapes
                nr = int(float(t.header.get("nr", m.values.shape[0])))
                if m.values.shape[0] == nr:
                    v, r, zz, e = m.values, m.y, m.x, m.error
                else:
                    v, r, zz, e = m.values.T, m.x, m.y, (None if m.error is None else m.error.T)
            if r[0] > r[-1]:
                v, r = v[::-1], r[::-1]
                e = None if e is None else e[::-1]
            if zz[0] > zz[-1]:
                v, zz = v[:, ::-1], zz[::-1]
                e = None if e is None else e[:, ::-1]
            keep = r >= 0                 # a mirrored (-r..r) plot keeps one half
            res.lateral_r, res.lateral_z, res.lateral_dose = r[keep], zz, v[keep]
            res.lateral_err = None if e is None else e[keep]
    if let:
        zl, zu, L, S = read_let_spectra(folder / f"{stem}_let.out")
        tab = read_tally(folder / f"{stem}_let.out").tables[0]
        res.let_z = 0.5 * (zl + zu)
        res.let_L, res.let_spectra = L, S
        res.let_d = dose_averaged_let(L, S, let_width=tab.upper - tab.lower)
    return res


def simulate_water(beam, phantom: water_phantom | None = None, histories: int = 200_000,
                   batches: int = 10, dz: float = 0.1, tally_radius: float | None = None,
                   lateral: bool = False, let: bool = False, rz_bins=(40, 4.0),
                   folder=None, name: str | None = None, rerun: bool = False,
                   backend: str = "auto", phits_path=None, timeout=None,
                   title: str | None = None, verbose: bool = True,
                   threads: int | None = None) -> water_result:
    """Simulate a beam in a water phantom in one call: write the input, run PHITS, read results.

    Parameters
    ----------
    beam : proton_beam, or a list of ``(proton_beam, weight)`` for several energies.
    phantom : water_phantom, optional
        Default: the 30 cm water cube.
    histories : int
        Total number of source particles (split into ``batches`` batches).
    dz : float
        Depth-bin width [cm].
    tally_radius : float, optional
        Radius of the depth-dose tally [cm]. Default: the full phantom width (integral
        depth dose).
    lateral, let : bool
        Also score the r-z dose map / the LET spectra (dose-averaged LET).
    rz_bins : (int, float)
        Radial bins and maximum radius [cm] of the r-z map.
    folder : path, optional
        Run folder. Default: ``phitskit_runs/<name>_<id>``, where ``<id>`` changes with
        the settings, so different set-ups never overwrite each other.
    name : str, optional
        Readable part of the default folder name (default: e.g. ``proton_150MeV``).
    rerun : bool
        Run PHITS even if a finished run with the same settings exists.
    backend : {"auto", "phits", "model"}
        ``"auto"`` runs PHITS when it is installed and otherwise uses the analytical
        Bortfeld model (with a warning); ``"phits"`` requires PHITS; ``"model"`` never runs it.
    phits_path, timeout : passed to :func:`phitskit.run_phits`.
    threads : int or None
        OpenMP threads of PHITS (``$OMP``). None (default): all logical cores but two
        (:func:`phitskit.default_threads`; ``PHITSKIT_THREADS`` overrides it); 0 = all cores;
        1 = single thread.
        Does not change the settings id, so a finished run is reused whatever ``threads``.
    title : str, optional
        Title written in the PHITS input.
    verbose : bool
        Print what is happening.

    Returns
    -------
    water_result
        Depth dose, errors, Bragg-peak metrics, plots, and the optional lateral and LET data.

    Raises
    ------
    phits_run_error
        If PHITS finished without the expected output. The message includes the end of
        ``phits.out``.
    """
    phantom = phantom or water_phantom()
    beams = _beams_list(beam)
    rmax = tally_radius or float(min(phantom.dims[0], phantom.dims[1]) / 2)
    histories = int(histories)
    batches = max(1, int(batches))
    maxcas = int(math.ceil(histories / batches))
    which = _choose_backend(backend, phits_path)
    if which == "model":
        if lateral or let:
            warnings.warn("lateral and LET results need PHITS; the model gives the depth dose only.",
                          stacklevel=2)
        if verbose:
            print("Using the analytical Bortfeld model (no PHITS run).")
        return _model_result(beams, phantom, dz, rmax)

    # write the input to a temporary place first, to know its content (= its settings)
    stem = "run"
    arg = beams[0][0] if len(beams) == 1 else beams
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / f"{stem}.inp"
        write_water_input(tmp, arg, phantom, maxcas=maxcas, maxbch=batches, dz=dz,
                          tally_radius=tally_radius, lateral=lateral, let=let, rz_bins=rz_bins,
                          title=title)
        text = tmp.read_text()
    run_id = hashlib.sha1(text.encode()).hexdigest()[:6]
    if folder is None:
        run_dir = DEFAULT_RUN_DIR / f"{name or _default_name(beams)}_{run_id}"
    else:
        run_dir = Path(folder)
    inp = run_dir / f"{stem}.inp"
    done = run_dir / "phitskit_run.json"

    if not rerun and done.exists() and inp.exists() and with_threads(inp.read_text(), 1) == text:
        if verbose:
            print(f"Loading the finished run in {run_dir} (rerun=True to run PHITS again).")
        return _load_phits_result(beams, phantom, maxcas * batches, dz, rmax, inp, lateral, let, True)

    run_dir.mkdir(parents=True, exist_ok=True)
    if done.exists():
        done.unlink()
    inp.write_text(with_threads(text, resolve_threads(threads)))
    for old in run_dir.glob(f"{stem}_*.out"):
        old.unlink()
    if verbose:
        print(f"Running PHITS: {_default_name(beams)}, {maxcas * batches:,} histories, in {run_dir} ...",
              flush=True)
    t0 = time.time()
    proc = run_phits(inp, phits_path=phits_path, timeout=timeout)
    dt = time.time() - t0
    try:
        res = _load_phits_result(beams, phantom, maxcas * batches, dz, rmax, inp, lateral, let, False)
    except phits_run_error as e:
        out = ((getattr(proc, "stdout", "") or "") + (getattr(proc, "stderr", "") or "")).strip()
        raise phits_run_error(f"{e}\n\nPHITS console output (end):\n{out[-2000:]}") from None
    done.write_text(json.dumps({"seconds": round(dt, 1), "histories": maxcas * batches,
                                "finished": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1))
    if verbose:
        print(f"Done in {dt:.0f} s. R80 = {res.metrics.r80:.2f} cm, statistical error at the peak "
              f"{100 * res.peak_error:.2f} %.")
    return res


# --------------------------------------------------------------------------- library and SOBP
def run_bragg_library(energies, phantom: water_phantom | None = None, histories: int = 100_000,
                      folder=None, energy_spread: float = 0.01, spot_sigma: float = 0.3,
                      dz: float = 0.1, backend: str = "auto", rerun: bool = False,
                      phits_path=None, verbose: bool = True, threads: int | None = None) -> bragg_library:
    """Pristine Bragg peaks for many energies, simulated (or loaded) in one call.

    Each energy is a :func:`simulate_water` run in ``<folder>/proton_<E>MeV_<id>``
    (default folder ``phitskit_runs/library``); finished runs are reused. ``threads``: OpenMP
    threads of PHITS (default: all cores but two; 0 = all cores).
    """
    phantom = phantom or water_phantom()
    energies = np.asarray(energies, float)
    which = _choose_backend(backend, phits_path)
    if which == "model":
        if verbose:
            print(f"Bragg library from the analytical model ({len(energies)} energies).")
        z = np.arange(dz / 2, phantom.depth, dz)
        return bragg_library.from_bortfeld(energies, z=z, energy_spread=energy_spread)
    base = Path(folder) if folder is not None else DEFAULT_RUN_DIR / "library"
    doses, errs, z = [], [], None
    for k, E in enumerate(energies, 1):
        if verbose:
            print(f"[{k}/{len(energies)}] {E:g} MeV: ", end="", flush=True)
        b = proton_beam(float(E), energy_spread, spot_sigma)
        stem = f"proton_{E:g}MeV"
        # name the folder with the same settings id as simulate_water would
        r = simulate_water(b, phantom, histories=histories, dz=dz, backend="phits", rerun=rerun,
                           phits_path=phits_path, verbose=False, threads=threads,
                           folder=_library_folder(base, b, phantom, histories, dz))
        if verbose:
            print("loaded" if r.cached else "done", f"(R80 {r.metrics.r80:.2f} cm)")
        z = r.z if z is None else z
        doses.append(r.dose)
        errs.append(r.err)
    return bragg_library(z, energies, np.array(doses), np.array(errs), f"PHITS ({base})")


def _library_folder(base: Path, beam: proton_beam, phantom, histories, dz) -> Path:
    key = json.dumps([beam.energy, beam.energy_spread, beam.spot_sigma, phantom.shape,
                      list(map(float, phantom.dims)), phantom.density, int(histories), dz])
    return base / f"proton_{beam.energy:g}MeV_{hashlib.sha1(key.encode()).hexdigest()[:6]}"


def simulate_sobp(proximal: float, distal: float, phantom: water_phantom | None = None,
                  library_histories: int = 100_000, check_histories: int = 500_000,
                  check: bool = True, spacing: float | None = None, n: int | None = None,
                  distal_weight: float = 0.0, margin: float = 0.0, energy_spread: float = 0.01,
                  spot_sigma: float = 0.3, let: bool = False, folder=None, backend: str = "auto",
                  rerun: bool = False, phits_path=None, verbose: bool = True,
                  threads: int | None = None) -> sobp_result:
    """Design and verify a spread-out Bragg peak in one call.

    1. chooses the energies (:func:`sobp_energies`),
    2. simulates (or loads) one Bragg peak per energy (:func:`run_bragg_library`),
    3. finds the weights for a flat dose on ``[proximal, distal]`` (:func:`design_sobp`),
    4. if ``check``, runs PHITS once with all weighted energies together.

    Returns an :class:`sobp_result` with ``.plan``, ``.check``, ``.metrics``, ``.table()``
    and ``.plot()``. ``threads``: OpenMP threads of every PHITS run (default: all
    cores but two; 0 = all cores).
    """
    phantom = phantom or water_phantom()
    base = Path(folder) if folder is not None else DEFAULT_RUN_DIR / f"sobp_{proximal:g}-{distal:g}cm"
    E = sobp_energies(proximal, distal, spacing=spacing, n=n)
    if verbose:
        print(f"SOBP {proximal:g}-{distal:g} cm: {len(E)} energies from {E.min():.1f} to {E.max():.1f} MeV")
    lib = run_bragg_library(E, phantom, histories=library_histories, folder=base / "library",
                            energy_spread=energy_spread, spot_sigma=spot_sigma, backend=backend,
                            rerun=rerun, phits_path=phits_path, verbose=verbose, threads=threads)
    plan = design_sobp(lib, proximal, distal, distal_weight=distal_weight, margin=margin)
    if verbose:
        print(f"Weights found: flatness of the plan {100 * plan.metrics['flatness']:.2f} %")
    chk = None
    if check and not lib.source.startswith("Bortfeld"):
        if verbose:
            print("Checking the plan with one PHITS run of all energies together ...")
        chk = simulate_water(plan.beams(energy_spread, spot_sigma), phantom, histories=check_histories,
                             let=let, folder=base / "check",
                             backend="phits", rerun=rerun, phits_path=phits_path, verbose=verbose,
                             threads=threads)
    out = sobp_result(plan, lib, chk)
    if verbose:
        print(out.summary())
    return out


# CamelCase names of phitskit < 0.16, kept as aliases
PHITSRunError = phits_run_error
WaterResult = water_result
SOBPResult = sobp_result
