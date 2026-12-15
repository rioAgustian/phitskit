# phitskit

**A Python toolkit coupled with [PHITS](https://phits.jaea.go.jp/).**
The first module loads the **ICRP Publication 145 mesh-type reference computational phantoms
(MRCP)** straight from your PHITS installation and visualises them with matplotlib: exact planar
cuts, shaded 3D-like views, organ surfaces, and PHITS organ-dose tallies mapped onto the anatomy.

![MRCP-AM and MRCP-AF front views](docs/images/front_views_AM_AF.png)

## Features

| | |
|---|---|
| **Readers** | TetGen `.node`/`.ele` (PHITS `LAT=3` tetrahedral geometry), MRCP `.cell` and `.material`; binary cache after the first read (≈ 1 s reloads) |
| **Organ table** | 187 organs/tissues with names, densities, volumes, masses and anatomical tissue groups |
| **Planar cuts** | exact plane–tetrahedron intersection (`plot_slice`, `plot_orthogonal`), coloured by tissue group, by organ, or by any per-organ value |
| **3D-like views** | pure-numpy z-buffer renderer of the selection's boundary triangles with surface-normal shading (`plot_projection`, front/back/left/right); a full-body view takes about 4 s |
| **Organ surfaces** | `plot_organ_3d` for single organs or groups (`Poly3DCollection`) |
| **PHITS coupling** | `write_mrcp_input` (gshow / 3dshow / dose inputs with absolute phantom paths), `run_phits`, `read_tdeposit_reg` → dose maps |

## Installation

```bash
pip install git+https://github.com/rioAgustian/phitskit
# with Jupyter
pip install "phitskit[notebook] @ git+https://github.com/rioAgustian/phitskit"
```

Requires Python ≥ 3.9, numpy, matplotlib, pandas, scipy, and **PHITS ≥ 3.02** with its
`sample/icrp/mrcp` folder.

## Quick start

```python
import phitskit as pk

pk.use_style()                                 # serif, inside ticks on all four sides
am = pk.load_mrcp("AM", phits_path="C:/phits") # or set the PHITSPATH environment variable
print(am)          # <MRCPPhantom AM: 8,233,413 tetrahedra, 1,222,593 nodes, 187 organs/tissues ...>

am.organ_table()                               # pandas DataFrame
am.plot_orthogonal(point=(0, 0, 30))           # coronal / sagittal / transverse cuts
am.plot_slice("z", 46, color_by="organ")       # exact transverse cut, one colour per organ
am.plot_projection("front", exclude_groups=["Skin", "Muscle", "Adipose / RST", "Breast"])
am.plot_organ_3d(["^Liver", "Kidney", "Spleen"])
```

![Orthogonal cuts](docs/images/orthogonal_cuts_AM.png)

### Coupling with PHITS

```python
inp = pk.write_mrcp_input("runs/MRCP-AM_dose.inp", sex="AM", mode="dose", maxcas=100000)
pk.run_phits(inp)                              # uses %PHITSPATH%; Windows: run_phits_no_pause.ps1
dose = pk.values_from_tally(pk.read_tdeposit_reg("runs/MRCP-AM_dose_reg.out"))
am.plot_slice("y", 0, color_by="value", values=dose, log=True,
              value_label="Absorbed dose (Gy/source)")
```

![Skeleton and organs](docs/images/skeleton_and_organs.png)

## Notebook

[`notebooks/01_MRCP_phantom_visualisation.ipynb`](notebooks/01_MRCP_phantom_visualisation.ipynb)
walks through loading, organ statistics (AM 73.0 kg, AF 60.0 kg), cuts, 3D views, organ surfaces,
and mapping the dose tally from the PHITS MRCP sample.

## Coordinates and conventions

MRCP coordinates in cm: **+x = phantom's left, +y = posterior, +z = superior**.
Front views put the phantom's right side on the image left (anatomical convention), and
transverse cuts are drawn with anterior up. Each tetrahedron's universe number equals the organ ID,
which is also the PHITS cell and material number. Region tallies therefore map directly onto the mesh.

## Data and citation

The MRCP data are distributed with PHITS with ICRP approval and **may not be redistributed**.
This repository contains **no phantom data**: phitskit reads the files from
`<PHITSPATH>/sample/icrp/mrcp/phantoms` on your own computer. When you publish results that use
the phantoms, cite:

> ICRP, 2020. Adult Mesh-type Reference Computational Phantoms. ICRP Publication 145. Ann. ICRP 49(3).

and the PHITS reference paper for your PHITS version.

## Tests

```bash
pip install -e ".[test]" && pytest
```
The tests use a small synthetic tetrahedral mesh, so they run without the ICRP data.

## Roadmap
- xyz-mesh tally readers (`[t-deposit]`, `[t-track]`) overlaid on the cuts
- Tetra-mesh sources (`s-type = 24`) for internal dosimetry
- Effective dose with ICRP 103 tissue weighting factors

## License
MIT. Author: Rio Agustian Gilang Fernando.
