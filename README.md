<p align="center"><img src="https://raw.githubusercontent.com/rioAgustian/phitskit/main/docs/assets/logo.svg" alt="phitskit logo: an owl perched on a python" width="160"></p>

# phitskit

**Documentation: https://rioagustian.github.io/phitskit/**

**A Python toolkit coupled with [PHITS](https://phits.jaea.go.jp/).**
phitskit loads **both ICRP adult reference phantoms that ship with PHITS** and the
**ORNL stylized (mathematical) phantom family** (bundled) and visualizes them with matplotlib or
in interactive 3D: exact planar cuts, shaded 3D-like views, organ surfaces, a geometry audit, and
PHITS organ-dose tallies mapped onto the anatomy. For proton therapy it builds pencil beams in a
water cube, reads PHITS tallies, measures Bragg peaks and designs spread-out Bragg peaks.

| | ICRP 145 **mesh (MRCP)** | ICRP 110 **voxel** | **ORNL stylized** |
|---|---|---|---|
| Source | PHITS `sample/icrp/mrcp` | PHITS `sample/icrp/voxel` | bundled (from Krstić & Nikezić, cite them) |
| Geometry | tetrahedral mesh (`LAT=3`) | repeated lattice (`lat=1`) | quadric surfaces + cells (CSG) |
| Phantoms | adult male, female | adult male, female | newborn, 1, 5, 10, 15 y, adult female, male |
| Load | `pk.load_mrcp("AM")` | `pk.load_voxel("AM")` | `pk.load_ornl("AMALE")` |
| PHITS input | `pk.write_mrcp_input(...)` | `pk.write_voxel_input(...)` | `pk.write_ornl_input(...)` |

All return phantoms with the **same plotting API**. `pk.load_phantom("mrcp" | "voxel" | "ornl", name)` chooses the type.

![Three generations of adult male phantoms](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/three_generations_AM.png)

![MRCP-AM and MRCP-AF front views](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/front_views_AM_AF.png)

## Features

| | |
|---|---|
| **Readers** | MRCP: TetGen `.node`/`.ele`, `.cell`, `.material`. Voxel: PHITS lattice input (`lat=1`, `fill=`, unit-voxel surfaces) and lattice file. Binary cache after the first read (≈ 1 s reloads) |
| **Organ table** | MRCP: 187 organs/tissues; voxel: 141 ICRP 110 organ IDs. Names, densities, volumes, masses and anatomical tissue groups |
| **Planar cuts** | exact plane–tetrahedron intersection (`plot_slice`, `plot_orthogonal`), colored by tissue group, by organ, or by any per-organ value |
| **3D-like views** | pure-numpy z-buffer renderer of the selection's boundary triangles with surface-normal shading (`plot_projection`, front/back/left/right); a full-body view takes about 4 s |
| **Organ surfaces** | `plot_organ_3d` for single organs or groups (`Poly3DCollection`) |
| **PHITS coupling** | `write_mrcp_input` / `write_voxel_input` (gshow / 3dshow / dose inputs; the voxel input pulls the organ cells, materials and `[Volume]` from your `male.inp` with `infl:{file}[n1-n2]`), `run_phits`, `read_tdeposit_reg` → dose maps |

## Installation

```bash
pip install "phitskit[interactive]"   # [interactive] adds the Plotly 3D views
```

Prebuilt wheels are on [PyPI](https://pypi.org/project/phitskit/) and attached to each
[release](https://github.com/rioAgustian/phitskit/releases). Add the `notebook` extra only if
Jupyter is not installed yet. See [Installation](https://rioagustian.github.io/phitskit/installation/)
for conda and other options.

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
am.plot_slice("z", 46, color_by="organ")       # exact transverse cut, one color per organ
am.plot_projection("front", exclude_groups=["skin", "muscle", "adipose/RST", "breast"])
am.plot_organ_3d(["^Liver", "Kidney", "spleen"])
```

![Orthogonal cuts](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/orthogonal_cuts_AM.png)

### Voxel phantom (ICRP 110)

```python
vam = pk.load_voxel("AM")                      # <PHITSPATH>/sample/icrp/voxel/male*.inp
print(vam)         # <VoxelPhantom AM (ICRP 110): 254x127x222 voxels of 0.2137x0.2137x0.8000 cm ...>
vam.plot_orthogonal(point=(0, 0, 30))
vam.plot_projection("front", exclude_groups=["skin", "muscle", "adipose/RST", "breast"])
inp = pk.write_voxel_input("runs/ICRP110-AM_dose.inp", "AM", mode="dose", ivoxel=2)
```

![Voxel vs MRCP](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/voxel_vs_mrcp_AM.png)

### ORNL stylized phantoms

```python
am = pk.load_ornl("AMALE")                 # bundled; ornl_dir= for your own inputs
am.plot_projection("front", exclude_groups=["skin", "soft_tissue"])
am.check                 # overlapping cells / gaps found while voxelizing
am.volume_check()        # geometry volume vs the input's [Volume] section
am.left_right_check()    # lopsided paired organs point to surface typos
pk.write_ornl_input("runs/ORNL-AMALE_dose.inp", "AMALE", mode="dose")
```

phitskit evaluates the input's own surfaces and cells (`p, s, sq, gq, c/z, kz, tz, ...`,
`[Transform]`, `:`/`#`). For all seven ORNL phantoms it agrees with PHITS `[T-Gshow]` on
99.0–99.9 % of pixels.

![ORNL family](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/ornl_family.png)

The bundled ORNL inputs were converted to PHITS from the MCNP-4B input files of D. Krstić and
D. Nikezić (Comput. Phys. Commun. 176 (2007) 33-37), which are free to use with citation. See
[`src/phitskit/data/ornl/README.md`](https://github.com/rioAgustian/phitskit/blob/main/src/phitskit/data/ornl/README.md) for the full citation list
and known issues.

### Interactive 3D

```python
fig = am.plot_3d(exclude_groups=["soft_tissue"], opacity={"skin": 0.12})
fig.show()                       # drag to rotate, scroll to zoom, click the legend to hide tissues
fig.write_html("am_3d.html")
```

[Live demo on the documentation site](https://rioagustian.github.io/phitskit/guide/phantoms/interactive/).

### Proton beams and spread-out Bragg peaks

One call writes the PHITS input, runs PHITS, checks it and reads every tally. No `.inp` or
`.out` files to handle; finished runs are reused automatically.

```python
res = pk.simulate_water(pk.ProtonBeam(150), lateral=True, let=True)   # 30 cm water cube
res.plot(model=True)            # depth dose with error band, plus the analytical model
res.metrics.r80                 # range [cm]
res.plot_lateral(); res.plot_let()

sobp = pk.simulate_sobp(proximal=10, distal=15)   # energies, library, weights, PHITS check
sobp.plot(); sobp.table()
```

`pk.read_tally` reads any PHITS tally file (1D, 2D, all pages, `samepage` layouts, error files).

![SOBP](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/sobp_10_15.png)

### BNCT: Kansai beam shaping assembly

The beam shaping assembly of the Kansai BNCT Medical Center (Sumitomo NeuCure, 30 MeV protons on
Be) as a PHITS model. Published dimensions are used where they exist; the rest are scaled from
the IAEA drawing and labeled as estimated (`bsa.dimensions()`).

```python
bsa = pk.load_bsa("kansai", collimator_diameter=12)
bsa.plot()                                   # section through the beam axis
res = pk.simulate_bsa(bsa, histories=10_000_000)
res.summary(); res.plot_spectrum()           # port spectrum, epithermal flux at 1 mA
res.criteria()                               # IAEA beam-quality criteria, errors, margins
```

![Kansai BSA](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/kansai_bsa_section.png)

The Bayesian-optimized version of the Ardana & Sardjono (2017) BSA (design R-0223: Al
moderators, tapered LiF filter, B4C, Pb, Bi aperture, PbF2 reflector) loads the same way:

```python
bsa = pk.load_bsa("ardana-sardjono")         # or "S1-0307", pk.ArdanaSardjonoBSA.from_vars([...])
res = pk.simulate_bsa(bsa); res.criteria()
```

### Coupling with PHITS

```python
inp = pk.write_mrcp_input("runs/MRCP-AM_dose.inp", sex="AM", mode="dose", maxcas=100000)
pk.run_phits(inp)                              # uses %PHITSPATH%; Windows: run_phits_no_pause.ps1
dose = pk.values_from_tally(pk.read_tdeposit_reg("runs/MRCP-AM_dose_reg.out"))
am.plot_slice("y", 0, color_by="value", values=dose, log=True,
              value_label="Absorbed dose (Gy/source)")
```

![Skeleton and organs](https://raw.githubusercontent.com/rioAgustian/phitskit/media/docs/images/skeleton_and_organs.png)

## Notebooks

The links open the executed notebooks, with figures, on the `media` branch. The copies in
`notebooks/` on `main` have their outputs cleared, so installing from GitHub downloads no images.

- [`01_MRCP_phantom_visualisation.ipynb`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/01_MRCP_phantom_visualisation.ipynb): MRCP
  loading, organ statistics (AM 73.0 kg, AF 60.0 kg), cuts, 3D views, organ surfaces, and mapping the
  dose tally from the PHITS MRCP sample.
- [`02_ICRP110_voxel_vs_MRCP.ipynb`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/02_ICRP110_voxel_vs_MRCP.ipynb): ICRP 110 voxel
  phantoms (volumes checked against PHITS `[Volume]`; AM 73.15 kg, AF 60.03 kg), the same views,
  a side-by-side voxel vs. MRCP comparison, and the voxel PHITS input.
- [`03_ORNL_stylised_phantoms.ipynb`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/03_ORNL_stylised_phantoms.ipynb): the ORNL family
  (newborn to adult), exact cuts, 3D views, a geometry audit of the inputs, three generations of
  adult male phantoms, and the ORNL PHITS input.
- [`04_proton_bragg_peaks_and_SOBP.ipynb`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/04_proton_bragg_peaks_and_SOBP.ipynb): water
  cube, proton ranges vs NIST PSTAR, Bragg peaks, PHITS inputs and tally reading, SOBP design.
- [`05_interactive_3d.ipynb`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/05_interactive_3d.ipynb): rotatable 3D phantoms.
- [`06_BNCT_brain_tumor.ipynb`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/06_BNCT_brain_tumor.ipynb): BNCT
  from the two BSAs (Kansai, optimized Ardana & Sardjono) and their dump spectra to a brain tumor
  in the ORNL adult male: beam set-up preview, GTV/CTV/PTV doses and DVHs, dose maps, organ
  peaks, normal-tissue limits, boron-protocol sensitivity and the dose report.

## Coordinates and conventions

MRCP coordinates in cm: **+x = phantom's left, +y = posterior, +z = superior**.
Front views put the phantom's right side on the image left (anatomical convention), and
transverse cuts are drawn with anterior up. Each tetrahedron's universe number equals the organ ID,
which is also the PHITS cell and material number. Region tallies therefore map directly onto the mesh.

## Data and citation

Both phantom sets are distributed with PHITS with ICRP approval and **may not be redistributed**.
This repository contains **no phantom data**: phitskit reads the files from
`<PHITSPATH>/sample/icrp/mrcp/phantoms` and `<PHITSPATH>/sample/icrp/voxel` on your own computer,
and bundles only the ORNL inputs, which are free to use with citation.
The ICRP 110 organ names in `phitskit.voxel.ICRP110_ORGANS` are the published organ-ID list only.
When you publish results that use the phantoms, cite:

> ICRP, 2009. Adult Reference Computational Phantoms. ICRP Publication 110. Ann. ICRP 39(2).
>
> ICRP, 2020. Adult Mesh-type Reference Computational Phantoms. ICRP Publication 145. Ann. ICRP 49(3).

and the PHITS reference paper for your PHITS version.

## Tests

```bash
pip install -e ".[test]" && pytest
```
The tests use a small synthetic tetrahedral mesh, voxel lattice and stylized phantom, so they run
without any phantom data.

## Roadmap
- xyz-mesh tally readers (`[t-deposit]`, `[t-track]`) overlaid on the cuts
- Proton phase 3: tumor targets inside the phantoms, beam's-eye-view placement
- Proton phase 4: pencil-beam scanning plans, DVHs and gamma index
- Proton phase 5-6: LET-weighted and variable-RBE dose; out-of-field neutron dose with the phantoms
- ORNL organ-dose tables (organ masses from the geometry instead of `[Volume]`)
- Effective dose with ICRP 103 tissue weighting factors

## License
MIT. Author: Rio Agustian Gilang Fernando.
