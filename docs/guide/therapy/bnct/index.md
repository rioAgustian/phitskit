# BNCT: overview

phitskit includes two accelerator-based beam shaping assemblies (BSA) for boron neutron capture
therapy. Both use 30 MeV protons on a beryllium target, and both share the same tools:
`write_bsa_input`, `simulate_bsa`, `BSAResult` with its port spectrum and the five IAEA free-beam
criteria, and two-step T-WWG weight windows.

| | [Kansai BNCT Medical Center](kansai.md) | [Optimised Ardana & Sardjono](ardana-sardjono.md) |
|---|---|---|
| Load | `pk.load_bsa("kansai")` | `pk.load_bsa("ardana-sardjono")` |
| Origin | clinical NeuCure (C-BENS type) system; dimensions estimated from IAEA CRCP-BOR-002 | Bayesian-optimised design R-0223 |

<div class="grid" markdown>

![Kansai BSA](../../../images/kansai_bsa_section.png)

![Optimised Ardana & Sardjono BSA](../../../images/ardana_sardjono_bsa_section.png)

</div>

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                       # or "ardana-sardjono"
res = pk.simulate_bsa(bsa, histories=10_000_000)  # T-WWG step, then the main run
res.plot_spectrum()
res.criteria()
```

Both assemblies can also be explored in 3D: rotate, zoom and hide materials in the
[interactive 3D BSA viewer](interactive.md) (`bsa.plot_3d()`).

## Organ doses in a patient phantom

A BSA beam (a dump of its exit, or its port spectrum) can irradiate the ICRP 145 MRCP phantoms:
[organ dosimetry](dosimetry.md) gives the boron, nitrogen, hydrogen and photon dose of every
organ with RBE/CBE weighting (`pk.simulate_bnct_mrcp`, `pk.BNCTProtocol`).
