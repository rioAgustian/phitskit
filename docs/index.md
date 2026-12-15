# phitskit

**A Python toolkit coupled with [PHITS](https://phits.jaea.go.jp/).**

phitskit loads the two ICRP adult reference phantoms that ship with PHITS straight from your PHITS
installation, visualises them with matplotlib, writes PHITS inputs for them, and maps PHITS tally
results back onto the anatomy.

![MRCP-AM and MRCP-AF front views](images/front_views_AM_AF.png)

## Two phantom types, one API

| | ICRP Publication 145 **mesh-type (MRCP)** | ICRP Publication 110 **voxel** |
|---|---|---|
| PHITS folder | `sample/icrp/mrcp/phantoms` | `sample/icrp/voxel` |
| PHITS geometry | tetrahedral mesh (`LAT=3`, `tfile=`) | repeated lattice (`lat=1`, `fill=`) |
| Size (AM) | 8.2 M tetrahedra, 1.2 M nodes | 254 × 127 × 222 voxels |
| Organ IDs | 100–14000 (187 organs/tissues) | 1–141 |
| Load | [`pk.load_mrcp("AM")`](api/phantoms.md#phitskit.phantom.load_mrcp) | [`pk.load_voxel("AM")`](api/phantoms.md#phitskit.voxel.load_voxel) |
| PHITS input | [`pk.write_mrcp_input(...)`](api/phits.md#phitskit.phits_io.write_mrcp_input) | [`pk.write_voxel_input(...)`](api/phits.md#phitskit.phits_io.write_voxel_input) |

Both loaders return a phantom with the same methods: `organ_table()`, `find()`, `plot_slice()`,
`plot_orthogonal()`, `plot_projection()` and `plot_organ_3d()`. Code written for one phantom type
runs unchanged on the other.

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
  files. A binary cache brings later loads down to about a second.
- **Organ table.** Names, densities, volumes, masses and an anatomical tissue group for every
  organ. Volumes are checked against the values PHITS uses.
- **Planar cuts.** Exact plane–tetrahedron intersection for MRCP and voxel planes for ICRP 110,
  coloured by tissue group, by organ or by any per-organ value.
- **Shaded 3D-like views.** Pure-numpy renderers: a full-body MRCP view in about 4 s, a voxel view
  in under 1 s.
- **Organ surfaces.** 3D surfaces of single organs or groups.
- **PHITS coupling.** Write gshow / 3dshow / organ-dose inputs, run PHITS, read
  `[t-deposit]` region tallies and draw organ-dose maps.

## Where to go next

- [Installation](installation.md) and [Getting started](getting-started.md)
- User guide: [MRCP phantoms](guide/mrcp.md), [Voxel phantoms](guide/voxel.md),
  [Plotting](guide/plotting.md), [Coupling with PHITS](guide/phits.md),
  [Conventions](guide/conventions.md)
- [API reference](api/index.md)
- Notebooks on GitHub:
  [`01_MRCP_phantom_visualisation`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/01_MRCP_phantom_visualisation.ipynb),
  [`02_ICRP110_voxel_vs_MRCP`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/02_ICRP110_voxel_vs_MRCP.ipynb)

!!! warning "No phantom data in this package"
    The ICRP phantoms are distributed with PHITS with ICRP approval and **may not be
    redistributed**. phitskit contains no phantom data; it reads the files from your own PHITS
    installation. See [Data and citation](data.md).
