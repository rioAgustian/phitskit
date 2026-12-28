# BNCT: overview

phitskit includes two accelerator-based beam shaping assemblies (BSA) for boron neutron capture
therapy. Both use 30 MeV protons on a beryllium target, and both share the same tools:
`write_bsa_input`, `simulate_bsa`, `bsa_result` with its port spectrum and the five IAEA free-beam
criteria, and two-step T-WWG weight windows.

| | [Kansai BNCT Medical Center](kansai.md) | [R-0223](r-0223.md) |
|---|---|---|
| Load | `pk.load_bsa("kansai")` | `pk.load_bsa("R-0223")` |
| Material names in `plot_3d` | `"Pb"`, `"Fe"`, `"Al"`, `"CaF2"`, `"polyethylene"`, ... | `"Al"`, `"LiF"`, `"PbF2"`, `"Pb"`, `"Bi"`, ... |
| Origin | clinical NeuCure (C-BENS type) system; dimensions estimated from IAEA CRCP-BOR-002 | Bayesian-optimized design; [baseline layout](r-0223.md#sources) from the literature |

<div class="grid" markdown>

![Kansai BSA](../../../images/kansai_bsa_section.png)

![R-0223 BSA](../../../images/r_0223_bsa_section.png)

</div>

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                       # or "R-0223"
res = pk.simulate_bsa(bsa, histories=10_000_000)  # T-WWG step, then the main run
res.plot_spectrum()
res.criteria()
```

Both assemblies can also be explored in 3D: rotate, zoom and hide materials in the
[interactive 3D BSA viewer](interactive.md) (`bsa.plot_3d()`).

## Ready-made beams and neutron spectra

The neutrons and photons at the beam port of both BSAs are stored as dumps, downloaded on first
use, so the proton run is not needed: [dump sources and neutron spectra](dumps.md).

```python
dump = pk.load_dump("kansai")                          # or "R-0223"
pk.plot_dump_spectra("kansai", "R-0223")      # both neutron spectra in one figure
```

## Organ doses in a patient phantom

The beam of either BSA (a dump of its exit, or its port spectrum) can irradiate any phantom
(MRCP, ICRP 110 voxel, ORNL): [dosimetry in phantoms](dosimetry.md) gives the boron, nitrogen,
hydrogen and photon dose of every organ and of a spherical tumor's GTV, CTV and PTV, with
RBE/CBE weighting and DVHs (`pk.simulate_bnct`, `pk.tumor_sphere`, `pk.bnct_protocol`).
[Normal-tissue tolerance](tolerance.md) compares the organ doses with published limits (BNCT
trials, AAPM TG-101, QUANTEC, ICRP) and lists the organs over a limit and the effect to expect.

The whole workflow with R-0223, from the BSA to the dose report of a brain tumor, is in the notebook
[`06_BNCT_brain_tumor`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/06_BNCT_brain_tumor.ipynb).
