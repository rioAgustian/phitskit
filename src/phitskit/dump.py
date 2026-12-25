"""Phase-space (dump) sources at the exit face of a BSA, for fast BNCT dosimetry.

Transporting 30 MeV protons through a target and a moderator takes hours; the neutrons and
photons that leave the assembly can be stored once and reused. A :class:`beam_dump` holds them.

>>> import phitskit as pk
>>> dump = pk.load_bsa_dump("kansai")             # or pk.beam_dump.load("kansai.npz")
>>> print(dump.summary())
>>> dump.plot_spectrum()                          # neutron spectrum at the beam port
>>> res = pk.simulate_dump(dump, phantom=pk.tissue_cylinder(10, 20))   # dose components in tissue
>>> res.plot()
>>> pk.write_mrcp_input("head.inp", mode="dose",                      # any other phantom
...                     source=dump.source("head_source", position=(0, -15, 80), direction="+y"))

The particles are restarted with PHITS ``s-type = 17`` and ``idmpmode = 1``: all particles that
came from the same proton stay in the same history, so PHITS reports correct statistical errors,
and every tally stays normalized **per source proton**. Multiply by ``PROTONS_PER_MA`` for 1 mA.

What a dump cannot do: particles that leave through the side of the assembly are not stored, and
reusing a particle (``multiply > 1``) does not reduce the uncertainty already in the dump.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .bnct import (BSA_MATERIALS, DUMP_IDS, E_MAX, EPITHERMAL_MAX, PROTONS_PER_MA, THERMAL_MAX,
                   kerma_constant, load_bsa)

__all__ = ["beam_dump", "dump_spectrum", "tissue_cylinder", "dump_dose_result", "load_bsa_dump",
           "load_dump", "plot_dump_spectra", "simulate_dump", "write_dump_input",
           "BSA_DUMPS", "DUMP_CALIBRATION", "boron_kerma_constant"]

_REC = np.dtype([("head", "<i4"), ("d", "<f8", (len(DUMP_IDS),)), ("tail", "<i4")])
_KF = {"neutron": 2112, "photon": 22}
_PLANE_SHIFT = 1.0e-6      # cm: particles restart this far downstream of the exit face

# Ready-made dumps, downloaded on first use (they are not part of the package).
_DATA = "https://github.com/rioAgustian/phitskit/releases/download/dump-data-v1/"
BSA_DUMPS: dict = {
    "bsa_kansai": {
        "url": _DATA + "bsa_kansai.npz", "MB": 119,
        "sha256": "d56f0dc1c3fcf455a8fe1e513f6e65f4ff040e49c1997393dd224918602eb8da"},
    "bsa_ardana_sardjono": {
        "url": _DATA + "bsa_ardana_sardjono.npz", "MB": 275,
        "sha256": "4109eced078d0a4ade452c397cb75baa739074252f195e8a0b7b46e7096705df"},
}


# Beam calibrations applied by load_bsa_dump (calibrated=True). The modeled Kansai BSA is built
# from estimated dimensions; its free beam has the measured epithermal flux but about 6 times the
# fast-neutron and gamma kerma per epithermal neutron of the real NeuCure beam. The weights of
# neutrons above 40 keV and of photons are scaled so that the free beam at the port matches
# D_f/φ_epi = 6.6e-13 Gy cm² (NeuCure, IAEA CRCP-BOR-002, 2023) and D_g/φ_epi = 2e-13 Gy cm²
# (IAEA limit; no reliable measured NeuCure value is published). Factors from free-beam PHITS
# runs of the split dump (phitskit 0.13.0, PHITS 3.370): D_f = 6.01e-4 Gy/s below 40 keV and
# 3.79e-3 Gy/s above at 1 mA, D_g = 1.28e-3 Gy/s, φ_epi = 1.055e9 /cm²/s.
# Since 0.14.1 the neutrons below 40 keV are also scaled, by 0.53, so that the thermal-neutron
# flux in water (12 cm collimator, 1 mA) matches the measurement of Hu et al., Radiat. Oncol. 16,
# 243 (2021), Fig. 3: 1.33e9 /cm²/s at 2 cm and 1.05e9 at 4 cm. The model beam gave 1.9 times
# that, with the measured free-air epithermal flux: its spectrum or angular distribution differs
# from the real beam. The fast-neutron and photon kerma in air keep their values above (so per
# epithermal neutron of the calibrated beam they are 1/0.53 times the targets).
DUMP_CALIBRATION: dict = {
    "bsa_kansai": {
        "neutron_split_MeV": 0.04, "slow_neutron_factor": 0.53, "fast_neutron_factor": 0.0251,
        "photon_factor": 0.164,
        "target": {"Df_phi": 6.6e-13, "Dg_phi": 2.0e-13,
                   "thermal_flux_water_2cm": 1.33e9, "thermal_flux_water_4cm": 1.05e9},
        "note": "estimated Kansai geometry; neutrons below 40 keV scaled to the measured thermal "
                "flux in water (Hu et al. 2021), fast neutrons (> 40 keV) and photons to the "
                "published NeuCure fast-neutron kerma and the IAEA gamma limit (in air, at the "
                "model's epithermal flux)"},
}

# --------------------------------------------------------------------------- PHITS dump files
def _dmp_name(path: Path) -> Path:
    """PHITS names the dump of ``a.out`` as ``a_dmp.out``."""
    return path.with_name(path.stem + "_dmp" + path.suffix)


def _read_footer(path: Path) -> dict:
    """``istdev``, ``resc2``, ``resc3`` and ``maxcas`` of the restart block of a tally file."""
    out = {}
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("#") and "=" in line:
            key, val = line[1:].split("=", 1)
            if key.strip() in ("istdev", "resc2", "resc3", "maxcas"):
                out[key.strip()] = float(val.split("#")[0])
    if not {"istdev", "resc2", "resc3", "maxcas"} <= set(out):
        raise ValueError(f"{path}: no restart information (did PHITS finish?)")
    return out


def _header(maxcas: int, maxbch: int, title: str) -> str:
    """Summary file that PHITS needs next to the dump for ``idmpmode = 1``: it reads the numbers
    of histories and batches from the restart block."""
    n = float(maxcas) * maxbch
    ids = " ".join(f"{i:3d}" for i in DUMP_IDS)
    return (f"[ T-Cross ]\n    title = {title}\n     mesh =  reg\n     unit =    1\n"
            f"     axis =  reg\n   output = current\n     part =  neutron    photon\n"
            f"     dump = {len(DUMP_IDS):4d}\n             {ids}\n\n"
            "# Information for Restart Calculation\n"
            "# This calculation was newly started\n"
            "# istdev =  2 # 1:Batch variance, 2:History variance\n"
            f"# resc2  = {n:.17E} # Total source weight or Total source weight / maxcas\n"
            f"# resc3  = {n:.17E} # Total history number or Total batch number\n"
            f"# maxcas = {maxcas:11d} # History / Batch, only used for istdev=1\n"
            "# bitrseed = 0111110100010110001100001010110110100011111100000101000000001001"
            " # bit data of rseed\n")


def _rotation(direction) -> np.ndarray:
    """Rotation matrix that turns +z into ``direction`` (``"+y"``, ``"-x"`` ... or a vector)."""
    if isinstance(direction, str):
        axis = {"x": 0, "y": 1, "z": 2}
        d = direction.strip().lower()
        sign = -1.0 if d.startswith("-") else 1.0
        if d.lstrip("+-") not in axis:
            raise ValueError("direction must be '+x', '-x', '+y', '-y', '+z', '-z' or a vector")
        v = np.zeros(3)
        v[axis[d.lstrip("+-")]] = sign
    else:
        v = np.asarray(direction, float)
        if v.shape != (3,) or not np.linalg.norm(v) > 0:
            raise ValueError("direction must be a non-zero vector of three numbers")
        v = v / np.linalg.norm(v)
    c = v[2]
    if c > 1 - 1e-14:
        return np.eye(3)
    if c < -1 + 1e-14:
        return np.diag([1.0, -1.0, -1.0])
    k = np.array([-v[1], v[0], 0.0])                                    # z cross v
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


@dataclass
class beam_dump:
    """Neutrons and photons crossing the exit face of a beam shaping assembly.

    All arrays have one entry per stored particle. ``x, y`` [cm] are on the exit plane
    ``z = port_z``, ``u, v`` the direction cosines (the z cosine is always positive), ``e`` the
    energy [MeV], ``wt`` the statistical weight, and ``batch, cas`` the batch and history number
    of the source proton. ``maxcas * maxbch`` protons were run in total.
    """

    kf: np.ndarray
    x: np.ndarray
    y: np.ndarray
    u: np.ndarray
    v: np.ndarray
    e: np.ndarray
    wt: np.ndarray
    cas: np.ndarray
    batch: np.ndarray
    maxcas: int
    maxbch: int
    port_z: float = 0.0
    port_radius: float = 0.0
    bsa: str = ""
    current_mA: float = 1.0
    meta: dict = field(default_factory=dict)

    _ARR = ("kf", "x", "y", "u", "v", "e", "wt", "cas", "batch")

    def __len__(self):
        return len(self.kf)

    @property
    def histories(self) -> int:
        """Source protons behind the dump."""
        return int(self.maxcas) * int(self.maxbch)

    @property
    def w(self) -> np.ndarray:
        """Direction cosine along the beam axis (> 0)."""
        u, v = self.u.astype(float), self.v.astype(float)
        return np.sqrt(np.clip(1.0 - u * u - v * v, 1e-12, 1.0))

    # ---- reading and writing
    @classmethod
    def read_phits(cls, summary_file, bsa=None, **info) -> "beam_dump":
        """Read the dump of a BSA run: ``run_dump.out`` (and ``run_dump_dmp.out`` next to it).

        ``bsa`` is the model of the run (:func:`phitskit.load_bsa`); it gives the port position,
        aperture radius and beam current.
        """
        f = Path(summary_file)
        foot = _read_footer(f)
        rec = np.fromfile(_dmp_name(f), dtype=_REC)
        size = 8 * len(DUMP_IDS)
        if len(rec) and not (np.all(rec["head"] == size) and np.all(rec["tail"] == size)):
            raise ValueError(f"{_dmp_name(f)}: unexpected record layout (need dump = {len(DUMP_IDS)}, "
                             f"data {DUMP_IDS})")
        d = rec["d"]
        maxcas = int(foot["maxcas"])
        hist = foot["resc3"] if foot["istdev"] == 2 else foot["resc3"] * maxcas
        if d.size and (d[:, 6] <= 0).any():
            raise ValueError("the dump holds particles that do not move along +z")
        if bsa is not None:
            m = bsa.model()
            info = {"port_z": m.port_z, "port_radius": m.port_radius,
                    "bsa": getattr(bsa, "RUN_NAME", ""),
                    "current_mA": getattr(bsa, "proton_current_mA", 1.0), **info}
        f4 = lambda i: d[:, i].astype(np.float32)
        return cls(d[:, 0].astype(np.int32), f4(1), f4(2), f4(4), f4(5), f4(7), f4(8),
                   d[:, 9].astype(np.int32), d[:, 10].astype(np.int32), maxcas,
                   int(round(hist / maxcas)), **info)._sorted()

    def _sorted(self):
        i = np.lexsort((self.cas, self.batch))
        for k in self._ARR:
            setattr(self, k, getattr(self, k)[i])
        return self

    @classmethod
    def merge(cls, dumps) -> "beam_dump":
        """Join independent runs (different ``seed``) of the same BSA with equal ``maxcas``."""
        dumps = list(dumps)
        a = dumps[0]
        if any((d.maxcas, d.port_z, d.port_radius, d.bsa) != (a.maxcas, a.port_z, a.port_radius, a.bsa)
               for d in dumps):
            raise ValueError("the dumps must come from the same BSA with the same histories per batch")
        off = np.cumsum([0] + [d.maxbch for d in dumps])
        arr = {k: np.concatenate([getattr(d, k) for d in dumps]) for k in cls._ARR if k != "batch"}
        arr["batch"] = np.concatenate([d.batch + o for d, o in zip(dumps, off)])
        return cls(**arr, maxcas=a.maxcas, maxbch=int(off[-1]), port_z=a.port_z,
                   port_radius=a.port_radius, bsa=a.bsa, current_mA=a.current_mA, meta=dict(a.meta))

    def save(self, path) -> Path:
        """Save as a compressed ``.npz`` (single precision, about a quarter of the PHITS file)."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        info = {k: getattr(self, k) for k in ("maxcas", "maxbch", "port_z", "port_radius", "bsa",
                                              "current_mA", "meta")}
        # history index as steps between consecutive particles: small numbers, compress well
        hist = (self.batch.astype(np.int64) - 1) * self.maxcas + self.cas - 1
        step = np.diff(hist, prepend=0)
        if len(step) and (step.min() < 0 or step.max() > np.iinfo(np.int32).max):
            raise ValueError("the particles must be ordered by history")
        with open(path, "wb") as fh:
            np.savez_compressed(fh, info=np.array(json.dumps(info)), photon=self.kf == _KF["photon"],
                                history_step=step.astype(np.int32),
                                **{k: getattr(self, k) for k in ("x", "y", "u", "v", "e", "wt")})
        return path

    @classmethod
    def load(cls, path) -> "beam_dump":
        """Load a dump saved with :meth:`save`."""
        with np.load(path, allow_pickle=False) as z:
            info = json.loads(str(z["info"]))
            hist = np.cumsum(z["history_step"].astype(np.int64))
            kf = np.where(z["photon"], _KF["photon"], _KF["neutron"]).astype(np.int32)
            arr = {k: z[k] for k in ("x", "y", "u", "v", "e", "wt")}
        return cls(kf=kf, cas=(hist % info["maxcas"] + 1).astype(np.int32),
                   batch=(hist // info["maxcas"] + 1).astype(np.int32), **arr, **info)

    def write_phits(self, path, reuse: bool = False) -> Path:
        """Write the PHITS dump source: ``<path>.out`` (summary) and ``<path>_dmp.out`` (binary).

        Returns the ``_dmp.out`` file, the one to name in ``[Source]``. PHITS needs both files in
        the same folder. With ``reuse``, files already there with the same header and size are
        kept: give such a path only to one dump (e.g. named by its fingerprint)."""
        path = Path(path)
        if path.suffix != ".out":
            path = path.with_name(path.name + ".out")
        path.parent.mkdir(parents=True, exist_ok=True)
        head = _header(self.maxcas, self.maxbch, f"BSA dump {self.bsa} (phitskit)")
        out = _dmp_name(path)
        size = len(self) * _REC.itemsize
        if (reuse and out.exists() and path.exists() and out.stat().st_size == size
                and path.read_text(errors="replace") == head):
            return out
        tmp = out.with_name(out.name + f".{os.getpid()}.part")
        with open(tmp, "wb") as fh:
            for a in range(0, len(self), 1_000_000):
                s = slice(a, a + 1_000_000)
                rec = np.zeros(len(self.kf[s]), dtype=_REC)
                rec["head"] = rec["tail"] = 8 * len(DUMP_IDS)
                d = rec["d"]
                u, v = self.u[s].astype(float), self.v[s].astype(float)
                w = np.sqrt(np.clip(1.0 - u * u - v * v, 1e-12, 1.0))
                cols = (self.kf[s], self.x[s], self.y[s], self.port_z + _PLANE_SHIFT, u, v, w,
                        self.e[s], self.wt[s], self.cas[s], self.batch[s])
                for i, c in enumerate(cols):
                    d[:, i] = c
                rec.tofile(fh)
        os.replace(tmp, out)
        path.write_text(head)
        return out

    # ---- subsets
    def scale(self, factor: float, particle=None, emin=None, emax=None) -> "beam_dump":
        """A copy with the weights of some particles multiplied by ``factor`` (one ``particle``,
        energy range [MeV]); the others and the normalization are unchanged. Used to calibrate a
        modeled beam to measured beam-quality figures (see :data:`DUMP_CALIBRATION`)."""
        m = np.ones(len(self), bool)
        if particle is not None:
            m &= self.kf == _KF[particle]
        if emin is not None:
            m &= self.e >= emin
        if emax is not None:
            m &= self.e <= emax
        wt = self.wt.copy()
        wt[m] = (wt[m] * float(factor)).astype(wt.dtype)
        arr = {k: getattr(self, k) for k in self._ARR if k != "wt"}
        meta = dict(self.meta)
        meta.setdefault("scaled", []).append(
            {"factor": float(factor), "particle": particle, "emin": emin, "emax": emax})
        return beam_dump(**arr, wt=wt, maxcas=self.maxcas, maxbch=self.maxbch, port_z=self.port_z,
                        port_radius=self.port_radius, bsa=self.bsa, current_mA=self.current_mA,
                        meta=meta)

    def calibrate(self, calibration: dict) -> "beam_dump":
        """Apply a calibration of the form of :data:`DUMP_CALIBRATION` entries."""
        c = calibration
        split = c["neutron_split_MeV"]
        d = self.scale(c["fast_neutron_factor"], "neutron", emin=split)
        if c.get("slow_neutron_factor", 1.0) != 1.0:
            d = d.scale(c["slow_neutron_factor"], "neutron", emax=np.nextafter(split, 0.0))
        d = d.scale(c["photon_factor"], "photon")
        d.meta["calibration"] = {k: v for k, v in c.items()}
        return d

    def select(self, particle=None, rmax=None, emin=None, emax=None) -> "beam_dump":
        """Keep only some particles (the number of source protons, and so the normalization, is
        unchanged): one ``particle``, radius up to ``rmax`` [cm], energy range [MeV]."""
        m = np.ones(len(self), bool)
        if particle is not None:
            m &= self.kf == _KF[particle]
        if rmax is not None:
            m &= np.hypot(self.x, self.y) <= rmax
        if emin is not None:
            m &= self.e >= emin
        if emax is not None:
            m &= self.e <= emax
        return self._with(m, self.maxbch)

    def roulette(self, keep: float, radius: float | None = None, seed: int = 0) -> "beam_dump":
        """Russian roulette on the particles that leave the exit face outside the beam aperture.

        Each particle farther than ``radius`` [cm] from the axis (default: the aperture radius,
        ``port_radius``) is kept with probability ``keep`` and its weight divided by ``keep``;
        particles inside the aperture are all kept. The expected dose everywhere is unchanged
        (the game is unbiased), so only the statistical error of the doses that come from the
        out-of-field leakage grows. In a BSA without a front shield most particles leave outside
        the aperture (about 96 % for ``"R-0223"``), so ``keep = 0.1`` cuts a phantom
        run several times. ``seed`` makes the choice repeatable (same particles, same run id).
        """
        keep = float(keep)
        if not 0.0 < keep <= 1.0:
            raise ValueError("keep must be in (0, 1]")
        if keep == 1.0:
            return self
        r0 = float(self.port_radius if radius is None else radius)
        if not r0 > 0:
            raise ValueError("give radius= (this dump does not know its aperture radius)")
        out = np.hypot(self.x.astype(float), self.y.astype(float)) > r0
        lucky = np.random.default_rng(seed).random(len(self)) < keep
        sub = self._with(~out | lucky, self.maxbch)
        sub.wt = np.where(out[~out | lucky], sub.wt / np.float32(keep), sub.wt).astype(self.wt.dtype)
        sub.meta = dict(sub.meta, roulette={"keep": keep, "radius": r0, "seed": int(seed)})
        return sub

    def first(self, histories: int) -> "beam_dump":
        """The part of the dump from the first ``histories`` source protons, for quick tests.

        Whole batches are kept (rounded up), except below one batch, where exactly the first
        ``histories`` protons of batch 1 are kept. The normalization stays per source proton."""
        histories = max(1, int(histories))
        if histories < self.maxcas:
            sub = self._with((self.batch == 1) & (self.cas <= histories), 1)
            sub.maxcas = histories
            return sub
        nb = min(self.maxbch, int(math.ceil(histories / self.maxcas)))
        return self._with(self.batch <= nb, nb)

    def rebatch(self, batches: int) -> "beam_dump":
        """The same dump, particle by particle, counted in at least ``batches`` batches.

        PHITS reports its progress at the end of a batch, so a short run needs small ones. The
        source protons keep their order and number: only the batch labels change. A dump that has
        enough batches, or whose number of protons cannot be split evenly, is returned as is."""
        total = self.histories
        n = next((k for k in range(int(batches), 5 * int(batches) + 1) if total % k == 0), None)
        if self.maxbch >= batches or n is None:
            return self
        hist = (self.batch.astype(np.int64) - 1) * self.maxcas + self.cas - 1
        out = self._with(slice(None), n)
        out.maxcas = total // n
        out.cas = (hist % out.maxcas + 1).astype(np.int32)
        out.batch = (hist // out.maxcas + 1).astype(np.int32)
        return out

    def _with(self, mask, maxbch):
        return beam_dump(**{k: getattr(self, k)[mask] for k in self._ARR}, maxcas=self.maxcas,
                        maxbch=int(maxbch), port_z=self.port_z, port_radius=self.port_radius,
                        bsa=self.bsa, current_mA=self.current_mA, meta=dict(self.meta))

    # ---- beam quantities
    def _mean(self, values) -> tuple:
        """Mean per source proton and relative error of a per-particle score, with all particles
        of one proton as one sample."""
        n = self.histories
        hist = (self.batch.astype(np.int64) - 1) * self.maxcas + self.cas
        if not len(hist):
            return 0.0, float("nan")
        start = np.r_[0, np.flatnonzero(np.diff(hist)) + 1]
        per = np.add.reduceat(np.asarray(values, float), start)
        mean = per.sum() / n
        var = max((per ** 2).sum() / n - mean ** 2, 0.0) / (n - 1)
        return float(mean), (float(math.sqrt(var) / mean) if mean > 0 else float("nan"))

    def flux(self, emin=0.0, emax=np.inf, particle="neutron", radius=None) -> tuple:
        """``(flux, relative error)`` [1/cm²/source proton] averaged over the beam aperture (or a
        disc of ``radius`` cm) at the exit face, from the surface-crossing estimator
        ``sum(weight / cos) / area``."""
        r = self.port_radius if radius is None else radius
        m = ((self.kf == _KF[particle]) & (np.hypot(self.x, self.y) <= r)
             & (self.e > emin) & (self.e <= emax))
        # grazing particles: usual 0.05 substitution below a cosine of 0.1
        w = self.w
        w = np.where(w < 0.1, 0.05, w)
        return self._mean(np.where(m, self.wt / w, 0.0) / (math.pi * r * r))

    def current(self, emin=0.0, emax=np.inf, particle="neutron", radius=None) -> tuple:
        """``(current, relative error)`` [1/cm²/source proton] through the aperture."""
        r = self.port_radius if radius is None else radius
        m = ((self.kf == _KF[particle]) & (np.hypot(self.x, self.y) <= r)
             & (self.e > emin) & (self.e <= emax))
        return self._mean(np.where(m, self.wt, 0.0) / (math.pi * r * r))

    def spectrum(self, particle="neutron", radius=None, bins_per_decade: int = 10,
                 edges=None) -> "dump_spectrum":
        """Energy spectrum of the flux at the beam port, as a :class:`dump_spectrum`.

        Same estimator as :meth:`flux`: averaged over the aperture, or over a disc of ``radius``
        cm. The default bins are logarithmic with edges exactly at 0.5 eV and 10 keV, so they add
        up to the thermal, epithermal and fast flux. ``edges`` [MeV] gives your own bins;
        particles outside them are left out.
        """
        r = self.port_radius if radius is None else radius
        if not r > 0:
            raise ValueError("radius must be positive")
        own = edges is not None
        edges = np.asarray(edges, float) if own else _spectrum_edges(bins_per_decade)
        if edges.ndim != 1 or len(edges) < 2 or edges[0] < 0 or (np.diff(edges) <= 0).any():
            raise ValueError("edges must be increasing energies in MeV, at least two")
        m = (self.kf == _KF[particle]) & (np.hypot(self.x, self.y) <= r)
        e = self.e[m].astype(float)
        i = np.searchsorted(edges, e, side="left") - 1                  # e_lo < e <= e_hi
        if not own:
            i = np.clip(i, 0, len(edges) - 2)         # the few neutrons below 0.1 meV
        w = self.w[m]
        score = self.wt[m] / np.where(w < 0.1, 0.05, w) / (math.pi * r * r)
        hist = (self.batch[m].astype(np.int64) - 1) * self.maxcas + self.cas[m]
        ok = (i >= 0) & (i < len(edges) - 1)
        i, score, hist = i[ok], score[ok], hist[ok]
        # particles of one proton in the same bin are one sample, as in _mean
        nb, n = len(edges) - 1, self.histories
        one, inv = np.unique(hist * nb + i, return_inverse=True)
        per = np.bincount(inv, score, minlength=len(one))
        b = one % nb
        flux = np.bincount(b, per, minlength=nb) / n
        var = np.clip(np.bincount(b, per ** 2, minlength=nb) / n - flux ** 2, 0, None) / (n - 1)
        err = np.divide(np.sqrt(var), flux, out=np.full(nb, np.nan), where=flux > 0)
        return dump_spectrum(edges[:-1], edges[1:], flux, err, particle, self.current_mA, self.bsa)

    def plot_spectrum(self, ax=None, lethargy=True, photon=False, per_mA=True, **kw):
        """Plot the neutron spectrum at the port, per unit lethargy (E dφ/dE) by default, with
        the thermal, epithermal and fast ranges marked. ``photon=True`` adds the photons,
        ``title=False`` removes the title. Other arguments go to :func:`plot_dump_spectra`, which also draws several dumps together."""
        return plot_dump_spectra(self, ax=ax, lethargy=lethargy, photon=photon, per_mA=per_mA, **kw)

    def summary(self) -> str:
        k = PROTONS_PER_MA * self.current_mA
        row = lambda name, t: f"{name} {t[0] * k:.3e} /cm²/s ({100 * t[1]:.1f} %)"
        nn = int((self.kf == _KF["neutron"]).sum())
        return "\n".join([
            f"Dump source '{shown_name(self.bsa)}': {len(self):,} particles ({nn:,} neutrons, "
            f"{len(self) - nn:,} photons) from {self.histories:,} protons",
            f"exit face z = {self.port_z:g} cm, aperture radius {self.port_radius:g} cm; at "
            f"{self.current_mA:g} mA:",
            row("  epithermal flux", self.flux(THERMAL_MAX, EPITHERMAL_MAX)),
            row("  thermal flux   ", self.flux(0, THERMAL_MAX)),
            row("  fast flux      ", self.flux(EPITHERMAL_MAX)),
            row("  photon flux    ", self.flux(particle="photon"))])

    def __repr__(self):
        return f"<beam_dump '{shown_name(self.bsa)}', {len(self):,} particles, {self.histories:,} protons>"

    # ---- [Source]
    def source(self, path, position=None, direction="+z", multiply: float = 1.0,
               reuse: bool = False, reproducible: bool = True) -> str:
        """Write the PHITS dump files at ``path`` and return the lines of the ``[Source]`` section.

        Parameters
        ----------
        path : where to write the dump (``<path>.out`` and ``<path>_dmp.out``).
        position : (x, y, z), optional
            Where the center of the beam port goes in your geometry [cm]. Default: its place in
            the BSA model, ``(0, 0, port_z)``.
        direction : ``"+x"`` ... ``"-z"`` or a vector
            Beam direction in your geometry.
        multiply : float
            ``dmpmulti``: how many times each particle is used, with its weight divided
            accordingly. Larger values reduce the noise of the transport in your phantom, not the
            uncertainty of the dump itself.
        reuse : bool
            Keep dump files already at ``path`` when they hold exactly this dump (see
            :meth:`write_phits`) instead of writing them again.
        reproducible : bool
            True (default): with OpenMP, PHITS loads the dump into memory and hands each thread
            its own histories, so a run gives the same numbers whatever the thread count
            (``idmpomp = 0``). False: threads read the dump in turn (``idmpomp = 1``), which is
            much faster on many threads; results then vary within their statistical errors
            from run to run. Single-thread runs are not affected.

        Returns
        -------
        str
            Pass it as ``source=`` of :func:`phitskit.write_mrcp_input`,
            :func:`phitskit.write_voxel_input` or :func:`phitskit.write_ornl_input`, or paste it
            into your own input. Set ``maxcas`` and ``maxbch`` of that input to the dump's
            (``dump.maxcas``, ``dump.maxbch``); use :meth:`first` for a shorter run.
        """
        if not multiply > 0:
            raise ValueError("multiply must be positive")
        f = self.write_phits(path, reuse=reuse).resolve().as_posix()
        if len(f) > 190:
            raise ValueError(f"the path of the dump file is too long for PHITS (200 characters): {f}")
        L = ["   s-type =  17              $ PHITS dump file as source",
             f"     file =  {f}",
             f"     dump =  {len(DUMP_IDS)}              $ binary; kf x y z u v w e wt nocas nobch",
             "             " + " ".join(str(i) for i in DUMP_IDS),
             " idmpmode =   1              $ particles of one proton stay in one history",
             f" dmpmulti =  {multiply:g}"]
        if not reproducible:
            L.append("  idmpomp =   1              $ OpenMP: fast dump reading (not bit-reproducible)")
        R = _rotation(direction)
        if position is not None or not np.allclose(R, np.eye(3)):
            p = np.array([0.0, 0.0, self.port_z]) if position is None else np.asarray(position, float)
            t = p - R @ np.array([0.0, 0.0, self.port_z])
            b = " ".join(f"{c:.10g}" for c in R.T.ravel() + 0.0)
            L.append(f"     trcl =  {t[0]:.8g} {t[1]:.8g} {t[2]:.8g} {b} 1")
        return "\n".join(L)


# --------------------------------------------------------------------------- spectra
def _spectrum_edges(per_decade: int) -> np.ndarray:
    """Logarithmic bin edges [MeV] from 0.1 meV, with edges exactly at the group limits."""
    if per_decade < 1:
        raise ValueError("bins_per_decade must be at least 1")
    lim = (1e-10, THERMAL_MAX, EPITHERMAL_MAX, E_MAX)
    out = [np.geomspace(a, b, max(1, round(math.log10(b / a) * per_decade)) + 1)
           for a, b in zip(lim, lim[1:])]
    out = [np.r_[a, s[1:-1], b] for s, a, b in zip(out, lim, lim[1:])]     # exact limits
    return np.concatenate([out[0], *(s[1:] for s in out[1:])])


@dataclass
class dump_spectrum:
    """Energy spectrum of a :class:`beam_dump` at the beam port: ``flux`` of each bin
    ``e_lo`` to ``e_hi`` [MeV] in 1/cm² per source proton, and its relative error ``err``."""

    e_lo: np.ndarray
    e_hi: np.ndarray
    flux: np.ndarray
    err: np.ndarray
    particle: str = "neutron"
    current_mA: float = 1.0
    bsa: str = ""

    @property
    def edges(self) -> np.ndarray:
        return np.r_[self.e_lo, self.e_hi[-1]]

    @property
    def e_mid(self) -> np.ndarray:
        """Middle of each bin on a logarithmic scale (linear if the bin starts at 0)."""
        return np.where(self.e_lo > 0, np.sqrt(self.e_lo * self.e_hi), 0.5 * (self.e_lo + self.e_hi))

    def values(self, lethargy=True, per_mA=True, normalize=False) -> np.ndarray:
        """Flux per unit lethargy (or per MeV) at the beam current of the BSA [1/cm²/s], per
        source proton (``per_mA=False``), or divided by the total flux (``normalize=True``)."""
        if lethargy and self.e_lo[0] <= 0:
            raise ValueError("a bin that starts at 0 has no lethargy width: use lethargy=False")
        width = np.log(self.e_hi / self.e_lo) if lethargy else self.e_hi - self.e_lo
        k = PROTONS_PER_MA * self.current_mA if per_mA else 1.0
        if normalize:
            k = 1.0 / self.flux.sum()
        return self.flux * k / width

    def to_dataframe(self):
        """One row per bin: energies [MeV], flux per proton and at the beam current, flux per
        unit lethargy, relative error in % (``rel_err_%``)."""
        import pandas as pd

        k = PROTONS_PER_MA * self.current_mA
        df = pd.DataFrame({"e_lo_MeV": self.e_lo, "e_hi_MeV": self.e_hi,
                           "flux_per_cm2_per_proton": self.flux, "flux_per_cm2_s": self.flux * k})
        if self.e_lo[0] > 0:
            df["flux_per_lethargy_per_cm2_s"] = self.values()
        df["rel_err_%"] = 100 * self.err
        return df


_BSA_LABEL = {"bsa_kansai": "Kansai", "bsa_ardana_sardjono": "R-0223"}


def shown_name(run_name):
    """The name to show for a run name: R-0223 for the key that its runs and dumps keep."""
    return "R-0223" if run_name == "bsa_ardana_sardjono" else run_name


def plot_dump_spectra(*dumps, labels=None, ax=None, lethargy=True, photon=False, per_mA=True,
                      normalize=False, radius=None, bins_per_decade: int = 10, decades=None,
                      title=True):
    """Neutron spectra at the beam port of one or more dumps in one figure.

    Neutrons are blue and photons red. The legend says only "neutron" / "photon" for one dump;
    with several spectra in the figure (also when drawn one by one on the same ``ax``) it names
    the dump too, and each dump has its own line style and shade.

    >>> pk.plot_dump_spectra("kansai", "R-0223")

    Parameters
    ----------
    dumps : :class:`beam_dump` or a name
        Names (``"kansai"``, ``"R-0223"``) go to :func:`load_bsa_dump`, which downloads
        the dump the first time.
    labels : list of str, optional
        Names of the dumps in the legend and title, one per dump.
    lethargy : bool
        Flux per unit lethargy (default) or per MeV.
    photon : bool
        Also draw the photon spectrum.
    per_mA : bool
        Flux at the beam current of each BSA; ``False`` = per source proton.
    normalize : bool
        Divide each spectrum by its total flux, to compare shapes.
    radius, bins_per_decade : see :meth:`beam_dump.spectrum`.
    decades : float, optional
        Height of the flux axis below the highest point (default 6, or 14 per MeV).
    title : bool or str
        Automatic title (only when the figure holds one dump), a custom title, or ``False``.
    """
    import matplotlib.pyplot as plt

    from .plotting import SPECTRUM_COLORS, _spectrum_legend

    if not dumps:
        raise ValueError("give at least one dump")
    dumps = [load_bsa_dump(d) if isinstance(d, str) else d for d in dumps]
    if labels is not None and len(labels) != len(dumps):
        raise ValueError("give one label per dump")
    labels = labels or [_BSA_LABEL.get(d.bsa, d.bsa or f"dump {i + 1}") for i, d in enumerate(dumps)]
    if len(dumps) > len(SPECTRUM_COLORS["neutron"]):
        raise ValueError(f"at most {len(SPECTRUM_COLORS['neutron'])} dumps in one figure")
    if ax is None:
        _, ax = plt.subplots(figsize=(7.5, 4.5))
    top, runs = 0.0, []
    for d, name in zip(dumps, labels):
        curves = []
        for part in ("neutron", "photon") if photon else ("neutron",):
            s = d.spectrum(part, radius, bins_per_decade)
            y = s.values(lethargy, per_mA, normalize)
            top = max(top, y.max())
            curves.append((part, ax.stairs(np.where(y > 0, y, np.nan), s.edges, baseline=None,
                                           lw=1.6)))
        runs.append((name, curves))
    ax.set_xscale("log")
    ax.set_yscale("log")
    if top > 0:
        ax.set_ylim(top * 10.0 ** -(decades or (6 if lethargy else 14)), top * (6 if lethargy else 100))
    ax.set_xlim(1e-10, E_MAX)
    for e in (THERMAL_MAX, EPITHERMAL_MAX):
        ax.axvline(e, color="0.6", ls=":", lw=0.8)
    lim = np.log10((1e-10, THERMAL_MAX, EPITHERMAL_MAX, E_MAX))
    for name, a, b in zip(("thermal", "epithermal", "fast"), lim, lim[1:]):
        ax.text((0.5 * (a + b) - lim[0]) / (lim[-1] - lim[0]), 0.97, name, transform=ax.transAxes,
                ha="center", va="top", color="0.35", fontsize="small")
    ax.set_xlabel("Energy (MeV)")
    what = "Flux per lethargy" if lethargy else "Flux per MeV"
    unit = ("fraction of total" + ("" if lethargy else " per MeV") if normalize
            else "/cm²/s" if per_mA else "cm⁻² per proton")
    ax.set_ylabel(f"{what} ({unit})")
    _spectrum_legend(ax, runs, title, frameon=False, loc="lower center")
    return ax


# --------------------------------------------------------------------------- tissue phantom
@dataclass(frozen=True)
class tissue_cylinder:
    """Cylinder of ICRU four-component soft tissue on the beam axis: ``radius`` and ``length``
    [cm], front face ``gap`` cm downstream of the beam port."""

    radius: float = 10.0
    length: float = 20.0
    gap: float = 1.0

    def __post_init__(self):
        if min(self.radius, self.length) <= 0 or self.gap < 0.01:
            raise ValueError("radius and length must be positive and gap at least 0.01 cm")


def boron_kerma_constant() -> float:
    """``C`` of the boron kerma multiplier ``(C m 1 -4)`` for **1 ppm** (1 microgram per gram) of
    10B, with ``m`` a material of pure 10B: Gy per (MeV barn / cm²)."""
    return 1.602177e-10 * (1e-6 * 6.02214076e23 / 10.012937) * 1e-24


# tally file suffix -> (key, particle, e_min, e_max, boron?)
_DOSES = (("boron", "neutron", 0.0, E_MAX, True),
          ("thermal", "neutron", 0.0, THERMAL_MAX, False),
          ("fast", "neutron", THERMAL_MAX, E_MAX, False),
          ("photon", "photon", 0.0, E_MAX, False))


# [T-WWG] / [Weight Window] files of the phantom: one for neutrons, one for photons
_WW_FILES = ("wwg_neutron.out", "wwg_photon.out")
# Neutron groups [MeV]. The groups above 10 keV, which make the fast-neutron dose, follow the
# fluence found by [T-WWG]; the first group and the photons get a constant window (see
# _fast_windows).
_WW_GROUPS = (0.0, 0.01, 0.3, E_MAX)


def _aperture_weight(dump) -> float:
    """Median statistical weight of the neutrons that leave through the beam aperture."""
    m = dump.kf == _KF["neutron"]
    inside = m & (np.hypot(dump.x, dump.y) <= dump.port_radius)
    m = inside if inside.any() else m
    if not m.any():
        raise ValueError("the dump holds no neutrons")
    return float(np.median(dump.wt[m]))


def _wwg_section(phantom, dump, split) -> list:
    """``[T-WWG]`` over the phantom on a mesh of about 2 cm.

    The particles of a dump carry the small weights of the BSA run (about 1e-4). With the default
    ``wwmax`` (0.99) nearly all of them would be below the windows and be killed by Russian
    roulette, so ``wwmax`` follows the weights of the dump: ``weight / split``.
    """
    z0 = math.floor(dump.port_z + phantom.gap)
    z1 = math.ceil(dump.port_z + phantom.gap + phantom.length)
    r = math.ceil(phantom.radius) + 1
    n, nz = max(1, r), max(1, round((z1 - z0) / 2))
    L = []
    for part, edges, f in (("neutron", _WW_GROUPS, _WW_FILES[0]),
                           ("photon", (0.0, E_MAX), _WW_FILES[1])):
        L += ["[ T-WWG ]", "     mesh =  xyz"]
        for a in "xy":
            L += [f"   {a}-type =    2", f"     {a}min =  {-r}", f"     {a}max =  {r}",
                  f"       n{a} =  {n}"]
        L += ["   z-type =    2", f"     zmin =  {z0}", f"     zmax =  {z1}", f"       nz =  {nz}",
              f"     part =  {part}",
              "   e-type =    1", f"       ne =  {len(edges) - 1}",
              "            " + "  ".join(f"{e:g}" for e in edges),
              "     axis =  wwg",
              f"     file =  {f}",
              "   normww =    0            $ each energy group has its own maximum",
              f"    wwmax =  {_aperture_weight(dump) / split:.4E}   $ from the weights in the dump",
              " updateww =  0              $ only write the windows",
              "   wwgcut =  0.0            $ a dump with idmpmode = 1 must run to its end", ""]
    return L


def _fast_windows(text: str, lower: float) -> str:
    """Windows that split fast neutrons only: the first energy group of a ``[Weight Window]``
    written by ``[T-WWG]`` gets the constant lower bound ``lower``.

    Windows that also follow the thermal neutrons make PHITS split them all through the phantom;
    for a beam with many fast neutrons that took ten times longer than it saved. Do not use 0
    (no window) as ``lower``: in a test with the full R-0223 dump the boron and photon
    doses came out 6 % too low, up to 6 standard deviations.
    """
    new, n = re.subn(r"\([^()]*\+c100\)/c101", f"{lower:.4E}", text)
    if not n:
        raise ValueError("unexpected [Weight Window] format (c100, c101 not found)")
    return new


def write_dump_input(path, dump, bsa=None, phantom=None, dump_path="source", multiply=1.0,
                     threads=1, depth_step=0.5, tally_radius=1.0,
                     predefined_materials=True, variance_reduction="none",
                     wwg_split=2.0, reproducible: bool = False) -> Path:
    """Write a PHITS input that restarts ``dump`` at the exit face of its BSA.

    The whole BSA geometry is kept, so neutrons scattered back by the phantom meet the real
    collimator and shield.

    Parameters
    ----------
    path : output ``.inp`` path.
    dump : :class:`beam_dump`
    bsa : the model the dump was made with (default: found from ``dump.bsa``).
    phantom : :class:`tissue_cylinder` or None
        ``None`` scores the free beam with the same port tallies as
        :func:`phitskit.write_bsa_input`. A phantom scores the depth profile on the axis of the
        boron (per ppm of 10B), thermal-neutron, fast-neutron and photon kerma.
    dump_path : path of the PHITS dump files, relative to the folder of ``path``.
    multiply, threads : see :meth:`beam_dump.source` and :func:`phitskit.write_bsa_input`.
    reproducible : with ``threads`` other than 1: False (default) lets the threads read the dump
        in turn (fast, ``idmpomp = 1``); True gives the same numbers whatever the thread count
        but scales badly (see :meth:`beam_dump.source`).
    depth_step, tally_radius : depth bins [cm] and radius [cm] of the on-axis tallies.
    variance_reduction : {"none", "wwg-generate", "wwg-refine", "wwg"}
        ``"wwg-generate"`` adds ``[T-WWG]`` tallies over the phantom, which write
        ``wwg_neutron.out`` and ``wwg_photon.out``; ``"wwg"`` reads these files from the run
        folder as ``[Weight Window]``; ``"wwg-refine"`` does both. Needs a ``phantom``.
        :func:`simulate_dump` does both steps and limits the splitting to fast neutrons.
    wwg_split : float
        Larger values split the particles more: less noise, longer run.
    """
    from .bnct import write_bsa_input

    if variance_reduction not in ("none", "wwg-generate", "wwg-refine", "wwg"):
        raise ValueError("variance_reduction must be 'none', 'wwg-generate', 'wwg-refine' or 'wwg'")
    if variance_reduction != "none" and phantom is None:
        raise ValueError("the weight windows cover the phantom: give a phantom")
    if not wwg_split > 0:
        raise ValueError("wwg_split must be positive")

    path = Path(path)
    bsa = bsa if bsa is not None else load_bsa(dump.bsa.replace("bsa_", "", 1))
    m = bsa.model()
    if abs(m.port_z - dump.port_z) > 1e-6:
        raise ValueError("the dump was made with another BSA (different port position)")
    src = dump.source(path.parent / dump_path, multiply=multiply,
                      reproducible=threads is None or int(threads) == 1 or reproducible)
    write_bsa_input(path, bsa, maxcas=dump.maxcas, maxbch=dump.maxbch,
                    variance_reduction="none", threads=threads, source=src,
                    phantom=phantom, depth_step=depth_step, tally_radius=tally_radius,
                    predefined_materials=predefined_materials,
                    title=f"{m.input_name or m.name}: restart from a dump (phitskit BSA)")
    extra = []
    if variance_reduction in ("wwg-refine", "wwg"):
        extra += [f"infl:{{{f}}}" for f in _WW_FILES] + [""]
    if variance_reduction in ("wwg-generate", "wwg-refine"):
        extra += _wwg_section(phantom, dump, wwg_split)
    if extra:
        head = path.read_text().rsplit("[ End ]", 1)[0]
        path.write_text(head + "\n".join(extra) + "\n[ End ]\n")
    return path


def _phantom_section(phantom, port_z, stem, depth_step, tally_radius, matno):
    """Depth tallies of :func:`write_dump_input` (called by ``write_bsa_input``)."""
    z0 = port_z + phantom.gap
    nz = max(1, int(round(phantom.length / depth_step)))
    mesh = ["     mesh =  r-z",
            "   r-type =    2", "     rmin =   0.0",
            f"     rmax =   {min(tally_radius, phantom.radius):.4f}", "       nr =    1",
            "   z-type =    2", f"     zmin =   {z0:.5f}", f"     zmax =   {z0 + phantom.length:.5f}",
            f"       nz =  {nz}"]
    L = []
    for key, part, e0, e1, boron in _DOSES:
        c = boron_kerma_constant() if boron else kerma_constant("tissue")
        mat = matno["b10"] if boron else matno["tissue"]
        mt = "-5 -6" if part == "photon" else "1 -4"
        what = {"boron": "Boron kerma per ppm 10B", "photon": "Photon kerma",
                "thermal": "Thermal-neutron kerma (< 0.5 eV, mostly 14N(n,p))",
                "fast": "Neutron kerma above 0.5 eV (mostly H recoils)"}[key]
        L += ["[ T-Track ]", f"    title = {what} on the beam axis"] + mesh + [
              "   e-type =    1", "       ne =    1", f"            {e0:.1E}   {e1:.1E}",
              "     unit =    1",
              f"     part =  {part}",
              "   multiplier = all",
              f"     part =  {part}",
              f"     emax =  {E_MAX:.1f}",
              "      mat   mset1",
              f"      all   ( {c:.6e} {mat} {mt} )",
              "     axis =  z",
              f"     file =  {stem}_depth_{key}.out",
              "   epsout =    0", ""]
    return L


@dataclass
class dump_dose_result:
    """Dose components on the beam axis of a :class:`tissue_cylinder`, from :func:`simulate_dump`.

    ``depth`` [cm] from the phantom surface. ``boron`` is Gy per source proton **per ppm of
    10B**; ``thermal``, ``fast`` and ``photon`` are Gy per source proton in ICRU soft tissue
    (kerma approximation). ``errors`` holds the relative errors as fractions (0.01 = 1 %).
    """

    depth: np.ndarray
    boron: np.ndarray
    thermal: np.ndarray
    fast: np.ndarray
    photon: np.ndarray
    errors: dict
    phantom: tissue_cylinder
    current_mA: float = 1.0
    folder: Path | None = None
    cached: bool = False

    def dose_rate(self, boron_ppm=0.0, weights=(1.0, 1.0, 1.0, 1.0)) -> np.ndarray:
        """Total dose rate [Gy/min] at ``current_mA`` for ``boron_ppm`` of 10B.

        ``weights`` are the factors (CBE or RBE) of the boron, thermal-neutron, fast-neutron and
        photon dose, e.g. ``(3.8, 2.5, 2.5, 1.0)`` for tumor with BPA, as in the PHITS BNCT
        sample. Without weights it is the absorbed dose.
        """
        wb, wt, wf, wg = weights
        d = (wb * boron_ppm * self.boron + wt * self.thermal + wf * self.fast + wg * self.photon)
        return d * PROTONS_PER_MA * self.current_mA * 60.0

    def to_dataframe(self):
        import pandas as pd

        df = pd.DataFrame({"depth_cm": self.depth})
        for k, *_ in _DOSES:
            unit = "Gy_per_proton_per_ppm" if k == "boron" else "Gy_per_proton"
            df[f"{k}_{unit}"] = getattr(self, k)
            df[f"{k}_rel_err_%"] = 100 * np.asarray(self.errors[k], float)
        return df

    def plot(self, ax=None, boron_ppm=24.0, title=False):
        """Absorbed dose rate of each component against depth [Gy/min].

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.2))
        k = PROTONS_PER_MA * self.current_mA * 60.0
        for y, name in ((self.boron * boron_ppm, f"boron ({boron_ppm:g} ppm)"),
                        (self.thermal, "thermal neutrons"), (self.fast, "fast neutrons"),
                        (self.photon, "photons")):
            ax.plot(self.depth, y * k, label=name)
        ax.plot(self.depth, self.dose_rate(boron_ppm), color="0.2", ls="--", label="total")
        ax.set_xlabel("Depth in tissue (cm)")
        ax.set_ylabel(f"Absorbed dose rate at {self.current_mA:g} mA (Gy/min)")
        ax.set_ylim(bottom=0)
        ax.legend(frameon=False)
        _set_title(ax, title, "Dose components in tissue")
        return ax


def simulate_dump(dump, phantom=None, bsa=None, multiply: float = 1.0,
                  threads: int | None = None,
                  histories=None,
                  folder=None, rerun: bool = False, depth_step=0.5, tally_radius=1.0,
                  predefined_materials=True, phits_path=None, timeout=None, verbose=True,
                  variance_reduction="none", wwg_histories=None, wwg_split=2.0,
                  reproducible: bool = False):
    """Restart a dump, run PHITS and read the results, in one call.

    ``phantom=None`` returns the free beam as a :class:`phitskit.bsa_result` (compare it with the
    run that made the dump); a :class:`tissue_cylinder` returns a :class:`dump_dose_result`.
    Finished runs with the same settings are loaded again unless ``rerun``.

    ``histories`` (optional) runs only the particles of the first ``histories`` source protons
    of the dump (see :meth:`beam_dump.first`), for quick tests; default the whole dump. Results
    stay per source proton, so only the statistical errors grow.

    ``variance_reduction="wwg"`` makes weight windows in the phantom automatically: two short runs
    with ``[T-WWG]`` on the particles of the first ``wwg_histories`` protons (default: a tenth of
    the dump, at least 5 batches), then the full run with these ``[Weight Window]``. They split
    neutrons above 10 keV on their way into the phantom, for the fast-neutron dose at depth. The
    boron, thermal-neutron and photon doses get noisier, so use them only when the fast-neutron
    dose at depth matters.

    The dose tallies are always track-length kerma (``[T-Track]`` fluence times ``(C m 1 -4)`` or
    ``(C m -5 -6)``), so every particle that crosses a bin counts. See :func:`write_dump_input`
    for the other parameters.
    """
    import tempfile

    from .bnct import bsa_result, read_beam_quantities, read_port_spectrum
    from .phits_io import run_phits
    from .simulate import DEFAULT_RUN_DIR, phits_run_error, _tail
    from .tally import read_tally

    from .phits_io import resolve_threads

    threads = resolve_threads(threads)
    if variance_reduction not in ("none", "wwg"):
        raise ValueError("variance_reduction must be 'none' or 'wwg'")
    wwg = variance_reduction == "wwg"
    if wwg and phantom is None:
        raise ValueError("the weight windows cover the phantom: give a phantom")
    if histories is not None and int(histories) < dump.histories:
        n_all = dump.histories
        dump = dump.first(histories)
        if verbose:
            print(f"Using the first {dump.histories:,} of the {n_all:,} source protons in the dump.")
    bsa = bsa if bsa is not None else load_bsa(dump.bsa.replace("bsa_", "", 1))
    short = None
    if wwg:
        short = dump.first(int(wwg_histories or max(dump.histories // 10, 5 * dump.maxcas)))
    key = hashlib.sha1()
    for k in dump._ARR:
        key.update(getattr(dump, k).tobytes())
    with tempfile.TemporaryDirectory() as td:         # the settings, without the particles
        small = dump.first(1)
        probe = write_dump_input(Path(td) / "run.inp", small, bsa, phantom, "source", multiply,
                                 threads, depth_step, tally_radius, predefined_materials)
        key.update("\n".join(l for l in probe.read_text().splitlines()
                             if not l.startswith("     file =  " + Path(td).resolve().as_posix())).encode())
    key.update(f"{dump.maxcas} {dump.maxbch}".encode())
    if wwg:
        key.update(f"wwg {short.histories} {wwg_split:g} {_WW_GROUPS}".encode())
    run_dir = Path(folder) if folder is not None else (
        DEFAULT_RUN_DIR / f"dump_{dump.bsa or 'bsa'}_{key.hexdigest()[:6]}")
    done = run_dir / "phitskit_run.json"

    def load(cached):
        if phantom is None:
            sp = read_port_spectrum(run_dir / "run_port.out")
            q = read_beam_quantities(run_dir)
            # the restart begins just beyond the exit face, so the current comes from the dump
            for name, lo, hi in (("J_th", 0.0, THERMAL_MAX), ("J_epi", THERMAL_MAX, EPITHERMAL_MAX),
                                 ("J_fast", EPITHERMAL_MAX, np.inf)):
                q[name] = dump.current(lo, hi)
            return bsa_result(sp["e_lo"], sp["e_hi"], sp["neutron"], sp["neutron_err"],
                             sp.get("photon"), sp.get("photon_err"), dump.current_mA,
                             dump.histories, cached, run_dir, run_dir / "run.inp", bsa,
                             q, "dump")
        val, err, depth = {}, {}, None
        for k, *_ in _DOSES:
            tab = read_tally(run_dir / f"run_depth_{k}.out").tables[0]
            val[k], err[k] = tab.value(), tab.error()
            depth = 0.5 * (tab.lower + tab.upper) - dump.port_z - phantom.gap
        return dump_dose_result(depth, errors=err, phantom=phantom, current_mA=dump.current_mA,
                              folder=run_dir, cached=cached, **val)

    if not rerun and done.exists() and json.loads(done.read_text()).get("key") == key.hexdigest():
        if verbose:
            print(f"Loading the finished run in {run_dir} (rerun=True to run PHITS again).")
        return load(True)
    run_dir.mkdir(parents=True, exist_ok=True)
    for old in [done, *run_dir.glob("run_*.out")]:
        old.unlink(missing_ok=True)
    t0 = time.time()
    if wwg:
        # two short runs: few fast neutrons reach depth without windows, so the windows of the
        # first run are used, and improved, in the second
        windows = None
        for step in (1, 2):
            gen = run_dir / f"wwg{step}"
            gen.mkdir(parents=True, exist_ok=True)
            for f in _WW_FILES:
                (gen / f).unlink(missing_ok=True)
            if windows:
                for f, text in windows.items():
                    (gen / f"in_{f}").write_text(text)
            g = write_dump_input(gen / "run.inp", short, bsa, phantom, "source", 1.0, threads,
                                 depth_step, tally_radius, predefined_materials,
                                 "wwg-refine" if windows else "wwg-generate", wwg_split,
                                 reproducible)
            if windows:                              # PHITS reads in_* and writes the new files
                g.write_text(g.read_text().replace("infl:{", "infl:{in_"))
            if verbose:
                print(f"Making weight windows in the phantom, step {step}/2, in {gen} ...", flush=True)
            run_phits(g, phits_path=phits_path, timeout=timeout)
            (gen / "source_dmp.out").unlink(missing_ok=True)
            if not all((gen / f).exists() for f in _WW_FILES):
                raise phits_run_error(f"PHITS wrote no weight windows in {gen}\n\nLast lines of "
                                    f"phits.out:\n{_tail(gen / 'phits.out')}")
            windows = {f: _fast_windows((gen / f).read_text(), _aperture_weight(short) / wwg_split)
                       for f in _WW_FILES}
        for f, text in windows.items():
            (run_dir / f).write_text(text)
    inp = write_dump_input(run_dir / "run.inp", dump, bsa, phantom, "source", multiply, threads,
                           depth_step, tally_radius, predefined_materials, variance_reduction,
                           wwg_split, reproducible)
    if verbose:
        print(f"Running PHITS from a dump of {len(dump):,} particles in {run_dir} ...", flush=True)
    run_phits(inp, phits_path=phits_path, timeout=timeout)
    try:
        res = load(False)
    except (FileNotFoundError, ValueError, IndexError) as e:
        raise phits_run_error(f"{e}\n\nLast lines of phits.out:\n{_tail(run_dir / 'phits.out')}") from None
    done.write_text(json.dumps({"seconds": round(time.time() - t0, 1), "key": key.hexdigest()}))
    if verbose:
        print(f"Done in {time.time() - t0:.0f} s.")
    return res


# --------------------------------------------------------------------------- ready-made dumps
def load_bsa_dump(name: str = "kansai", path=None, download: bool = True,
                  calibrated: bool = True) -> beam_dump:
    """A ready-made dump of one of phitskit's BSAs: ``"kansai"`` or ``"R-0223"``.

    Looks for ``<BSA>.npz`` (``bsa_kansai.npz``, ``bsa_ardana_sardjono.npz``) in ``path`` (a file
    or a folder), then in ``$PHITSKIT_DUMPS``, then in the phitskit cache; if it is in none of
    them it is downloaded once into the cache (``download=False`` to forbid that) and its
    checksum is verified.

    ``calibrated`` (default ``True``) applies the beam calibration of :data:`DUMP_CALIBRATION`
    when the BSA has one (the Kansai dump: fast neutrons and photons scaled to the published
    NeuCure beam quality). ``calibrated=False`` gives the dump of the modeled geometry as it is.
    """
    key = load_bsa(name).RUN_NAME
    d = _load_bsa_dump_raw(key, path, download)
    if calibrated and key in DUMP_CALIBRATION:
        d = d.calibrate(DUMP_CALIBRATION[key])
    return d


def _load_bsa_dump_raw(key, path, download) -> beam_dump:
    from .paths import cache_dir

    if path is not None and Path(path).is_file():
        return beam_dump.load(path)
    cache = cache_dir() / "dumps"
    folders = [Path(p) for p in (path, os.environ.get("PHITSKIT_DUMPS"), cache) if p]
    for d in folders:
        if (d / f"{key}.npz").is_file():
            return beam_dump.load(d / f"{key}.npz")
    entry = BSA_DUMPS.get(key)
    if entry is None or not download:
        raise FileNotFoundError(
            f"{key}.npz not found in: {', '.join(str(d) for d in folders)}. Put the file in one of "
            "these folders, or make your own dump with simulate_bsa(bsa, dump=True).")
    import urllib.request

    cache.mkdir(parents=True, exist_ok=True)
    tmp = cache / f"{key}.part"
    print(f"Downloading {entry['url']} ({entry['MB']} MB, only once) ...", flush=True)
    urllib.request.urlretrieve(entry["url"], tmp)
    h = hashlib.sha256()
    with open(tmp, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != entry["sha256"]:
        tmp.unlink()
        raise OSError(f"the download of {key}.npz is damaged (wrong checksum); try again")
    tmp.replace(cache / f"{key}.npz")
    return beam_dump.load(cache / f"{key}.npz")


load_dump = load_bsa_dump


# CamelCase names of phitskit < 0.16, kept as aliases
BeamDump = beam_dump
DumpSpectrum = dump_spectrum
TissueCylinder = tissue_cylinder
DumpDoseResult = dump_dose_result
