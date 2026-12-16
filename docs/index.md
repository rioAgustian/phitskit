<p align="center"><img src="assets/logo.svg" alt="phitskit logo: an owl perched on a python" width="140"></p>

# phitskit

**A Python toolkit coupled with [PHITS](https://phits.jaea.go.jp/).**

phitskit loads the two ICRP adult reference phantoms that ship with PHITS and the ORNL stylised
(mathematical) phantom family, which is bundled with phitskit. It visualises them with matplotlib,
in static figures or interactive 3D, writes PHITS inputs for them, checks their geometry, and
maps PHITS tally results back onto the anatomy. For proton therapy, it builds pencil beams in
water, reads PHITS tallies, measures Bragg peaks and designs spread-out Bragg peaks.

![MRCP-AM and MRCP-AF front views](images/front_views_AM_AF.png)

## Three phantom types, one API

| | ICRP 145 **mesh-type (MRCP)** | ICRP 110 **voxel** | **ORNL stylised** |
|---|---|---|---|
| Source | PHITS `sample/icrp/mrcp` | PHITS `sample/icrp/voxel` | bundled with phitskit (from Krstić & Nikezić, cite them) |
| PHITS geometry | tetrahedral mesh (`LAT=3`) | repeated lattice (`lat=1`) | quadric surfaces + cells (CSG) |
| Phantoms | adult male, female | adult male, female | newborn, 1, 5, 10, 15 y, adult female, male |
| Organ IDs | 100–14000 | 1–141 | cell numbers |
| Load | [`load_mrcp("AM")`](api/phantoms.md#phitskit.phantom.load_mrcp) | [`load_voxel("AM")`](api/phantoms.md#phitskit.voxel.load_voxel) | [`load_ornl("AMALE")`](api/ornl.md#phitskit.ornl.load_ornl) |
| PHITS input | [`write_mrcp_input`](api/phits.md#phitskit.phits_io.write_mrcp_input) | [`write_voxel_input`](api/phits.md#phitskit.phits_io.write_voxel_input) | [`write_ornl_input`](api/phits.md#phitskit.phits_io.write_ornl_input) |

Every loader returns a phantom with the same methods: `organ_table()`, `find()`, `plot_slice()`,
`plot_orthogonal()`, `plot_projection()` and `plot_organ_3d()`. Code written for one phantom type
runs unchanged on the others. `pk.load_phantom("mrcp" | "voxel" | "ornl", name)` chooses the type.

![Three generations of adult male phantoms](images/three_generations_AM.png)

## In five lines

```python
import phitskit as pk

pk.use_style()
am = pk.load_mrcp("AM", phits_path="C:/phits")
am.plot_orthogonal(point=(0, 0, 30))
am.plot_projection("front", exclude_groups=["Skin", "Muscle", "Adipose / RST", "Breast"])
```

![Orthogonal cuts](images/orthogonal_cuts_AM.png)

## Features

- **Readers.** TetGen `.node`/`.ele`, MRCP `.cell`/`.material`, PHITS voxel inputs and lattice
  files, and PHITS surface/cell (CSG) geometry. A binary cache brings later loads down to about a
  second.
- **Geometry audit.** Overlapping cells, gaps, geometry volume vs. `[Volume]`, and left/right
  symmetry of a converted input, before any transport run.
- **Organ table.** Names, densities, volumes, masses and an anatomical tissue group for every
  organ. Volumes are checked against the values PHITS uses.
- **Planar cuts.** Exact plane–tetrahedron intersection for MRCP and voxel planes for ICRP 110,
  coloured by tissue group, by organ or by any per-organ value.
- **Shaded 3D-like views.** Pure-numpy renderers: a full-body MRCP view in about 4 s, a voxel view
  in under 1 s.
- **Organ surfaces.** 3D surfaces of single organs or groups.
- **Interactive 3D.** `plot_3d()`: rotate with the mouse, zoom with the wheel, click the legend
  to hide tissues; saves to stand-alone HTML. [Try the demo](guide/interactive.md).
- **Proton beams.** One call simulates a pencil beam in a water cube: phitskit writes the PHITS
  input, runs PHITS and reads the results (depth dose, errors, Gy, lateral profiles, LET).
  Also: CSDA ranges (checked against NIST PSTAR), Bragg-peak metrics, the Bortfeld analytical
  curve, SOBP design and a reader for any PHITS tally. See [Proton beams](guide/proton/index.md).
- **BNCT beam shaping assembly.** The Kansai BNCT Medical Center BSA (NeuCure, 30 MeV protons on
  Be) as a ready PHITS model: `pk.simulate_bsa(pk.load_bsa("kansai"))` returns the port neutron
  spectrum. See [BNCT](guide/bnct.md).
- **PHITS coupling.** Write gshow / 3dshow / organ-dose inputs, run PHITS, read
  `[t-deposit]` region tallies and draw organ-dose maps.

## Where to go next

- [Installation](installation.md) and [Getting started](getting-started.md)
- User guide: [MRCP phantoms](guide/mrcp.md), [Voxel phantoms](guide/voxel.md),
  [ORNL stylised phantoms](guide/ornl.md), [Interactive 3D](guide/interactive.md),
  [Proton beams and SOBP](guide/proton/index.md), [BNCT beam shaping assembly](guide/bnct.md),
  [Plotting](guide/plotting.md), [Coupling with PHITS](guide/phits.md),
  [Conventions](guide/conventions.md)
- [API reference](api/index.md)
- Notebooks on GitHub:
  [`01_MRCP_phantom_visualisation`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/01_MRCP_phantom_visualisation.ipynb),
  [`02_ICRP110_voxel_vs_MRCP`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/02_ICRP110_voxel_vs_MRCP.ipynb),
  [`03_ORNL_stylised_phantoms`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/03_ORNL_stylised_phantoms.ipynb),
  [`04_proton_bragg_peaks_and_SOBP`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/04_proton_bragg_peaks_and_SOBP.ipynb),
  [`05_interactive_3d`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/05_interactive_3d.ipynb)

!!! warning "No phantom data in this package"
    The ICRP phantoms are distributed with PHITS with ICRP approval and **may not be
    redistributed**. phitskit contains no phantom data; it reads the ICRP files from your own PHITS
    installation. The bundled ORNL phantoms are free to use with citation of Krstić & Nikezić.
    See [Data and citation](data.md).
