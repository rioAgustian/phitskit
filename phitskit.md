# phitskit 0.19.0: complete reference for AI assistants

This file holds the documentation, the example notebooks and the source code of the Python library phitskit. It is generated from the repository on every change of the code, so do not edit it. Repository: https://github.com/rioAgustian/phitskit. Documentation: https://rioagustian.github.io/phitskit/. Generated from commit ef35fac.

Contents: 1. Public names. 2. User guide. 3. API reference (with source code). 4. Example notebooks. 5. Internal source code. 6. Changelog.

# 1. Public names

Everything here is imported with `import phitskit as pk`.

- `pk.aim_beam` (bnct_dose.py): Beam port position so that the beam axis passes through `target` and the port is `gap` cm in front of the body surface.
- `pk.beam_angles` (bnct_dose.py): `(angle, tilt)` in degrees of a beam direction (`"+x"` ... or a vector); the inverse of :func:`beam_direction`.
- `pk.beam_direction` (bnct_dose.py): Unit beam direction from a beam angle and a tilt, in degrees.
- `pk.beam_dump` (dump.py): Neutrons and photons crossing the exit face of a beam shaping assembly.
- `pk.BEAM_LIMITS` (bnct.py)
- `pk.beam_setup` (beam_setup.py): Place the beam as :func:`phitskit.simulate_bnct` will, without running PHITS.
- `pk.beam_setup_result` (beam_setup.py): Where the beam goes: made by :func:`beam_setup`.
- `pk.beam_setup_warning` (beam_setup.py): The BSA would cut into the body, or the beam port is inside it.
- `pk.BNCT_COMPONENTS` (bnct_dose.py)
- `pk.bnct_dose_result` (bnct_dose.py): Organ and tumor doses of a BNCT irradiation of a phantom.
- `pk.bnct_protocol` (bnct_dose.py): Boron uptake and biological weighting of a BNCT treatment.
- `pk.bnct_source` (bnct_dose.py): `[Source]` lines for :func:`write_bnct_mrcp_input` from a dump or a BSA result.
- `pk.boron_kerma_constant` (dump.py): `C` of the boron kerma multiplier `(C m 1 -4)` for **1 ppm** (1 microgram per gram) of 10B, with `m` a material of pure 10B: Gy per (MeV barn / cm²).
- `pk.bsa_collision_error` (beam_setup.py): :func:`phitskit.simulate_bnct` refuses a set-up where the BSA cuts into the body.
- `pk.BSA_DUMPS` (dump.py)
- `pk.bsa_material` (bnct.py): A material of the assembly.
- `pk.BSA_MATERIALS` (bnct.py)
- `pk.bsa_meshes` (interactive.py): Triangle meshes of a BSA, one per material, built by revolving the (r, z) cells.
- `pk.bsa_model` (bnct.py): A coaxial assembly: slabs that tile the cylinder `r <= radius`, `z_rear <= z <= z_front`.
- `pk.BSA_MODELS` (bnct.py)
- `pk.bsa_result` (bnct.py): Port spectra and free-beam quantities of a BSA run.
- `pk.bsa_segment` (bnct.py): Radial segment of a slab: from the previous segment's outer boundary to `r_out`.
- `pk.bsa_slab` (bnct.py): Axial slab `z_lo <= z <= z_hi` split radially into segments (inner to outer).
- `pk.bundled_ornl_dir` (ornl.py): Folder of the ORNL phantom inputs shipped with phitskit (see its README for citations).
- `pk.check_phits` (simulate.py): Find PHITS and report what phitskit will use.
- `pk.check_tolerance` (tolerance.py): Compare the weighted organ doses of a :class:`phitskit.bnct_dose_result` with the limits.
- `pk.csg_model` (csg.py): Surfaces + transforms + cells of a PHITS input, evaluable on point arrays.
- `pk.DEFAULT_RUN_DIR` (simulate.py)
- `pk.default_threads` (phits_io.py): Default OpenMP threads of every phitskit run: all logical cores but two (at least 1), so the computer stays usable.
- `pk.display_label` (naming.py): Text of an organ or tissue-group label in a figure: spaces instead of `_` and a space before a bracket.
- `pk.dose_averaged_let` (tally.py): Dose-averaged LET, `LET_d = ∫ L d(L) dL / ∫ d(L) dL`, for each spectrum.
- `pk.DUMP_CALIBRATION` (dump.py)
- `pk.dump_dose_result` (dump.py): Dose components on the beam axis of a :class:`tissue_cylinder`, from :func:`simulate_dump`.
- `pk.dump_spectrum` (dump.py): Energy spectrum of a :class:`beam_dump` at the beam port: `flux` of each bin `e_lo` to `e_hi` [MeV] in 1/cm² per source proton, and its relative error `err`.
- `pk.eqd2` (tolerance.py): Equivalent dose in 2 Gy fractions of `dose` given in `n` equal fractions.
- `pk.find_phits_path` (paths.py): Return the PHITS root folder.
- `pk.GROUP_COLORS` (organs.py)
- `pk.group_legend` (plotting.py): Add a legend of anatomical tissue groups to `ax` (only the `groups` given).
- `pk.ICRP110_ORGANS` (voxel.py)
- `pk.kansai_bsa` (bnct.py): BSA of the Kansai BNCT Medical Center (NeuCure / C-BENS type), all lengths in cm.
- `pk.kerma_constant` (bnct.py): `C` of the kerma multiplier `(C m 1 -4)` / `(C m -5 -6)`: Gy per (MeV barn / cm²).
- `pk.label_key` (naming.py): Case-insensitive lookup key of a label (old and new spellings give the same key).
- `pk.load_bsa` (bnct.py): One of the two BSA models by name; keyword arguments set its parameters.
- `pk.load_bsa_dump` (dump.py): A ready-made dump of one of phitskit's BSAs: `"kansai"` or `"R-0223"`.
- `pk.load_dump` (dump.py)
- `pk.load_mrcp` (phantom.py): Load an ICRP 145 mesh-type phantom (MRCP) shipped with PHITS.
- `pk.load_ornl` (ornl.py): Load an ORNL stylized phantom from its PHITS input.
- `pk.load_phantom` (phantom.py): Load either ICRP phantom shipped with PHITS.
- `pk.load_voxel` (voxel.py): Load an ICRP 110 adult voxel phantom shipped with PHITS.
- `pk.mrcp_dir` (paths.py): Folder that holds `MRCP-AM.*` / `MRCP-AF.*` (`<PHITS>/sample/icrp/mrcp/phantoms`).
- `pk.mrcp_files` (paths.py): Paths of the four MRCP files for `sex` = `"AM"` (male) or `"AF"` (female).
- `pk.mrcp_phantom` (phantom.py): An MRCP adult male (`"AM"`) or female (`"AF"`) phantom.
- `pk.neutron_beam` (neutron_beam.py): A parallel disc beam of neutrons, monoenergetic or with a spectrum.
- `pk.organ` (organs.py): One organ or tissue of a phantom.
- `pk.organ_centroid` (bnct_dose.py): Volume-weighted centroid [cm] of an organ, tissue group or list of organ IDs, in any phantom (MRCP, ICRP 110 voxel or ORNL).
- `pk.organ_dose_mesh` (organ_mesh.py): The organ dose mesh of a BNCT run.
- `pk.organ_mesh_grid` (organ_mesh.py): Edges of the organ dose mesh: a cube of side `size` [cm] around `center`, clipped to the phantom `bounds` (`[[xmin, ymin, zmin], [xmax, ymax, zmax]]`), in bins of about `resolution` cm (at most `max_bins` per axis; the bins grow if needed).
- `pk.organ_meshes` (interactive.py): Surface meshes of the selected tissues.
- `pk.ornl_file` (ornl.py): Path of `<ornl_dir>/<NAME>/<NAME>_phits.inp` (case-insensitive).
- `pk.ornl_phantom` (ornl.py): An ORNL stylized phantom: CSG geometry plus a cached voxelization.
- `pk.ORNL_PHANTOMS` (ornl.py)
- `pk.parse_csg_input` (csg.py): Parse the geometry of a PHITS input built from surfaces and cells.
- `pk.phantom_base` (phantom.py): Organ bookkeeping, colors and plotting shared by MRCP and voxel phantoms.
- `pk.phits_run_error` (simulate.py): PHITS did not produce the expected results.
- `pk.plot_3d` (interactive.py): Interactive 3D view of a phantom: rotate with the mouse, zoom with the wheel.
- `pk.plot_beam_setup` (beam_setup.py): :func:`beam_setup` and :meth:`beam_setup_result.plot` in one call; returns the :class:`beam_setup_result` (its axes are `setup.axes`).
- `pk.plot_beam_setup_3d` (beam_setup.py): :func:`beam_setup` and :meth:`beam_setup_result.plot_3d` in one call; returns the Plotly figure.
- `pk.plot_bsa_3d` (interactive.py): Interactive 3D view of a BNCT beam shaping assembly: rotate, zoom, hide materials.
- `pk.plot_dump_spectra` (dump.py): Neutron spectra at the beam port of one or more dumps in one figure.
- `pk.plot_organ_3d` (plotting.py): 3D surfaces of one or more organs with matplotlib's `Poly3DCollection`.
- `pk.plot_orthogonal` (plotting.py): Coronal, sagittal and transverse cuts through one point, side by side.
- `pk.plot_outlines` (plotting.py): Draw the region outlines of :func:`slice_outlines` on `ax` (for example over a dose map).
- `pk.plot_projection` (plotting.py): Shaded orthographic 3D-like view of the selected tissues.
- `pk.plot_slice` (plotting.py): Planar cut through a phantom at `axis = value` (cm).
- `pk.PROTONS_PER_MA` (bnct.py)
- `pk.r_0223_bsa` (bnct.py): R-0223, a Bayesian-optimized beam shaping assembly.
- `pk.read_beam_quantities` (bnct.py): Read the criterion tallies of a BSA run -> `{name: (value, rel_err)}` per source proton.
- `pk.read_bnct_doses` (bnct_dose.py): `(organ, maps, tumor)` from a finished run: `organ[component] = {organ_id: (Gy, rel_err)}` per source (boron per ppm of 10B), `maps[component] = phitskit.tally_map` and `tumor[component] = (values[ix, iy, iz], rel_err)` when present.
- `pk.read_depth_dose` (tally.py): Depth-dose curve from a `[T-Deposit]` with `axis = z`.
- `pk.read_ele` (tetmesh.py): Read a TetGen `.ele` file -> `(ids, connectivity[N,4], attribute or None)`.
- `pk.read_lattice` (voxel.py): Read lattice universe numbers into an (nx, ny, nz) uint16 array.
- `pk.read_let_spectra` (tally.py): LET spectra from a `[T-LET]` with `axis = let` and a z mesh.
- `pk.read_node` (tetmesh.py): Read a TetGen `.node` file -> `(ids, xyz)` with xyz in cm.
- `pk.read_port_spectrum` (bnct.py): Read `<stem>_port.out` -> `{"e_lo", "e_hi", "neutron", "neutron_err", "photon", "photon_err"}` (fluence per energy bin per source proton, 1/cm²).
- `pk.read_tally` (tally.py): Read any PHITS tally output (1D tables and/or 2D `hc:` maps, all pages).
- `pk.read_tdeposit_reg` (phits_io.py): Read a [t-deposit] `mesh = reg` output -> `{region: (value, rel_err)}`.
- `pk.read_voxel_input` (voxel.py): Parse the geometry of a PHITS voxel-phantom input (`male.inp` / `female.inp`).
- `pk.run_phits` (phits_io.py): Run PHITS on `inp` and wait for it to finish.
- `pk.simulate_bnct` (bnct_dose.py): Irradiate a phantom with a BNCT beam and read the organ (and tumor) dose components.
- `pk.simulate_bnct_mrcp` (bnct_dose.py): :func:`simulate_bnct` on an MRCP phantom given by `sex` (`"AM"` or `"AF"`).
- `pk.simulate_bsa` (bnct.py): Write the BSA input, run PHITS and read the port spectra and criteria, in one call.
- `pk.simulate_dump` (dump.py): Restart a dump, run PHITS and read the results, in one call.
- `pk.single_fraction_dose` (tolerance.py): Single dose with the same EQD2 (linear-quadratic model): the root of `D (D + a/b) = EQD2 (2 + a/b)`.
- `pk.slice_outlines` (plotting.py): Boundaries of the regions of a phantom in the plane `axis = value`.
- `pk.spectrum_source` (bnct_dose.py): `[Source]` lines of a parallel disc beam with the port spectra of a BSA run.
- `pk.tally_map` (tally.py): A 2D result: `values[row, col]` with row coordinates `y` and column coordinates `x` (bin centers in the plot's own axes, as written in the `hc:` line).
- `pk.tally_result` (tally.py): A parsed PHITS tally output file.
- `pk.tally_table` (tally.py): A 1D result: `columns` (names), `data` (2D array), and the page header.
- `pk.tet_mesh` (tetmesh.py): A tetrahedral mesh: node coordinates, connectivity and per-element universe tag.
- `pk.tissue_cylinder` (dump.py): Cylinder of ICRU four-component soft tissue on the beam axis: `radius` and `length` [cm], front face `gap` cm downstream of the beam port.
- `pk.tissue_group` (organs.py): Anatomical group of an MRCP organ name, e.g.
- `pk.TISSUE_GROUPS` (organs.py)
- `pk.to_label` (naming.py): Convert a display name to the phitskit convention (lowercase, no spaces).
- `pk.tolerance_limit` (tolerance.py): One normal-tissue dose limit.
- `pk.TOLERANCE_LIMITS` (tolerance.py)
- `pk.TOLERANCE_SETS` (tolerance.py)
- `pk.TOLERANCE_SOURCES` (tolerance.py)
- `pk.tolerance_table` (tolerance.py): The dose limits as a table: organ, metric, limit as published and as a single-session dose (Gy-Eq), alpha/beta, effect, endpoint, set and source.
- `pk.tumor_sphere` (bnct_dose.py): A spherical tumor with its target volumes, for :func:`simulate_bnct`.
- `pk.TumourSphere` (bnct_dose.py)
- `pk.use_style` (plotting.py): Publication style: serif (Times New Roman), inside ticks on all four sides, high dpi.
- `pk.values_from_tally` (phits_io.py): Organ values from :func:`read_tdeposit_reg`, optionally dropping noisy ones.
- `pk.voxel_files` (voxel.py): Paths of the PHITS input and lattice file of an ICRP 110 voxel phantom.
- `pk.voxel_phantom` (voxel.py): An ICRP 110 adult voxel phantom (`"AM"` or `"AF"`).
- `pk.write_bnct_input` (bnct_dose.py): Write a PHITS input for BNCT doses in any phitskit phantom.
- `pk.write_bnct_mrcp_input` (bnct_dose.py): :func:`write_bnct_input` for an MRCP phantom given by `sex` (the mesh need not be loaded; with `phantom` its exact bounding box is used).
- `pk.write_bsa_input` (bnct.py): Write a PHITS input of the BSA with a proton beam on its target.
- `pk.write_dump_input` (dump.py): Write a PHITS input that restarts `dump` at the exit face of its BSA.
- `pk.write_mrcp_input` (phits_io.py): Write a PHITS input that loads the MRCP phantom from your PHITS install.
- `pk.write_ornl_input` (phits_io.py): Write a PHITS input for an ORNL stylized phantom.
- `pk.write_voxel_input` (phits_io.py): Write a PHITS input for the ICRP 110 voxel phantom shipped with PHITS.

# 2. User guide

## phitskit

**A Python toolkit coupled with [PHITS](https://phits.jaea.go.jp/)** for computational
phantoms and BNCT beam shaping assemblies. Load a phantom, see it, write the
PHITS input, run PHITS, and map the results back onto the anatomy, all from Python.

Get started
[Ask NotebookLM](https://notebook.google.com/notebook/998ddb34-1147-459b-a949-6cafda36a34e)
[GitHub](https://github.com/rioAgustian/phitskit)

(figure: MRCP-AM and MRCP-AF front views)

### What phitskit can do

phitskit has two parts: **phantoms**, and **radiation therapy** beams (BNCT).

####  Phantoms

-   **Reference phantoms**

    ---

    (figure: Three generations of adult male phantoms)

    ICRP 145 mesh (MRCP), ICRP 110 voxel and the ORNL stylized family, behind one API.

     MRCP · Voxel · ORNL

-   **Anatomical cuts**

    ---

    (figure: Orthogonal cuts through MRCP-AM)

    Exact plane–tetrahedron cuts, colored by tissue group, organ or any per-organ value.

     Plotting

-   **Shaded views and organ surfaces**

    ---

    (figure: Skeleton and organs)

    Pure-numpy renderers draw a full body in seconds; single organs or groups as 3D surfaces.

     Plotting

-   **Interactive 3D**

    ---

    (figure: Organ surfaces in 3D)

    `plot_3d()` gives a rotatable, zoomable model that saves to stand-alone HTML.

     Interactive 3D

-   **Organ dose maps**

    ---

    (figure: Organ dose map)

    Read PHITS `[t-deposit]` region tallies and paint the dose back onto the phantom.

     Organ dose with PHITS

####  Radiation therapy

-   **BNCT: Kansai BSA**

    ---

    (figure: Kansai BNCT beam shaping assembly)

    The Kansai BNCT Medical Center BSA (30 MeV p on Be) as a ready PHITS model.

     Kansai BSA

-   **BNCT: optimized BSA**

    ---

    (figure: R-0223 BSA)

    The Bayesian-optimized design R-0223, checked against the five IAEA criteria.

     R-0223 BSA

### Roadmap: from phantom to dose

  PREPARE  SIMULATE  ANALYSE

  S01  Load `load_mrcp()` MRCP, voxel, ORNL or a BSA
  S02  Visualize `plot_3d()` cuts, 3D, interactive
  S03  Check `organ_table()` overlaps, gaps, volumes
  S04  Write input `write_mrcp_input()` sources, tallies, weight windows
  S05  Run PHITS `run_phits()` cached runs
  S06  Read tallies `read_tally()` any ANGEL output
  S07  Map results `read_bnct_doses()` organ doses, DVHs, spectra

### A taste of the API

**Phantoms**

```python
import phitskit as pk

pk.use_style()
am = pk.load_mrcp("AM", phits_path="C:/phits")      # or load_voxel / load_ornl
am.plot_orthogonal(point=(0, 0, 30))
am.plot_projection("front", exclude_groups=["skin", "muscle", "adipose/RST", "breast"])
am.plot_3d(exclude_groups=["skin"]).write_html("am_3d.html")  # needs [interactive]
```

(figure: Transverse series through MRCP-AM)

**BNCT**

```python
import phitskit as pk

bsa = pk.load_bsa("R-0223")                               # or "kansai"
bsa.plot()

res = pk.simulate_bsa(bsa, histories=10_000_000)          # T-WWG step, then the main run
res.plot_spectrum()                                       # port neutron spectrum
res.criteria()                                            # five IAEA free-beam criteria
```

(figure: Kansai BSA cross-section)

**Any tally**

```python
import phitskit as pk

t = pk.read_tally("some_tally.out")                       # any ANGEL-format PHITS output
t.unit                                                    # e.g. "MeV/source"
t.tables[0].series()                                      # 1D results: [(name, values, errors)]
t.maps                                                    # 2D results, one per page
```

### Try it: interactive 3D

The ORNL adult male, rendered with `plot_3d()`. Drag to rotate, scroll to zoom and click the
legend to hide tissues.

### Three phantom types, one API

| | ICRP 145 **mesh-type (MRCP)** | ICRP 110 **voxel** | **ORNL stylized** |
|---|---|---|---|
| Source | PHITS `sample/icrp/mrcp` | PHITS `sample/icrp/voxel` | bundled with phitskit (from Krstić & Nikezić, cite them) |
| PHITS geometry | tetrahedral mesh (`LAT=3`) | repeated lattice (`lat=1`) | quadric surfaces + cells (CSG) |
| Phantoms | adult male, female | adult male, female | newborn, 1, 5, 10, 15 y, adult female, male |
| Organ IDs | 100–14000 | 1–141 | cell numbers |
| Load | `load_mrcp("AM")` | `load_voxel("AM")` | `load_ornl("AMALE")` |
| PHITS input | `write_mrcp_input` | `write_voxel_input` | `write_ornl_input` |

Every loader returns a phantom with the same methods: `organ_table()`, `find()`, `plot_slice()`,
`plot_orthogonal()`, `plot_projection()`, `plot_organ_3d()` and `plot_3d()`. Code written for
one phantom type runs unchanged on the others. `pk.load_phantom("mrcp" | "voxel" | "ornl", name)`
chooses the type.

(figure: The ORNL stylized family, newborn to adult)

(figure: ICRP 110 voxel and ICRP 145 mesh, side by side)

### Gallery

-   (figure: MRCP eye region, sagittal and transverse)

    MRCP eye region, sagittal and transverse

-   (figure: Eyes: ICRP 110 voxel vs ICRP 145 mesh)

    Eyes: ICRP 110 voxel vs ICRP 145 mesh

-   (figure: ORNL phantoms: organs and skeleton)

    ORNL phantoms: organs and skeleton

-   (figure: ORNL transverse cuts)

    ORNL transverse cuts

-   (figure: ICRP 110 voxel phantoms, shaded)

    ICRP 110 voxel phantoms, shaded

-   (figure: ICRP 110 orthogonal cuts)

    ICRP 110 orthogonal cuts

### Features in full

#### Phantoms

- **Readers.** TetGen `.node`/`.ele`, MRCP `.cell`/`.material`, PHITS voxel inputs and lattice
  files, and PHITS surface/cell (CSG) geometry. A binary cache brings later loads down to about a
  second.
- **Geometry audit.** Overlapping cells, gaps, geometry volume vs. `[Volume]`, and left/right
  symmetry of a converted input, before any transport run.
- **Organ table.** Names, densities, volumes, masses and an anatomical tissue group for every
  organ. Volumes are checked against the values PHITS uses.
- **Planar cuts.** Exact plane–tetrahedron intersection for MRCP and voxel planes for ICRP 110,
  colored by tissue group, by organ or by any per-organ value.
- **Shaded 3D-like views.** Pure-numpy renderers: a full-body MRCP view in about 4 s, a voxel view
  in under 1 s.
- **Organ surfaces.** 3D surfaces of single organs or groups.
- **Interactive 3D.** `plot_3d()`: rotate with the mouse, zoom with the wheel, click the legend
  to hide tissues; saves to stand-alone HTML. Try the demo.
- **Organ dose with PHITS.** Write gshow / 3dshow / organ-dose inputs, run PHITS, read
  `[t-deposit]` region tallies and draw organ-dose maps.

#### Radiation therapy

- **BNCT beam shaping assemblies.** The Kansai BNCT Medical Center BSA (NeuCure, 30 MeV protons
  on Be) and the Bayesian-optimized R-0223 BSA as ready PHITS models, with
  two-step T-WWG weight windows and the five IAEA free-beam criteria. See Kansai
  and R-0223.

### Ask questions in NotebookLM

The [phitskit notebook in NotebookLM](https://notebook.google.com/notebook/998ddb34-1147-459b-a949-6cafda36a34e)
answers questions about the library from its documentation, notebooks and source code. It needs a
Google account. Check important answers against this site.

For other AI assistants, the same content is available as one Markdown file,
[`phitskit.md`](https://raw.githubusercontent.com/rioAgustian/phitskit/ai-docs/phitskit.md), rebuilt
on every change of the library.

### Where to go next

- Installation and Getting started
- User guide
    - **Phantoms:** MRCP (ICRP 145), Voxel (ICRP 110),
      ORNL stylized, Plotting,
      Interactive 3D, Organ dose with PHITS
    - **Radiation therapy:** BNCT (Kansai BSA,
      R-0223 BSA)
    - Conventions
- API reference
- Notebooks on GitHub:
  [`01_MRCP_phantom_visualisation`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/01_MRCP_phantom_visualisation.ipynb),
  [`02_ICRP110_voxel_vs_MRCP`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/02_ICRP110_voxel_vs_MRCP.ipynb),
  [`03_ORNL_stylised_phantoms`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/03_ORNL_stylised_phantoms.ipynb),
  [`05_interactive_3d`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/05_interactive_3d.ipynb),
  [`06_BNCT_brain_tumor`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/06_BNCT_brain_tumor.ipynb)

**Warning: No phantom data in this package**

The ICRP phantoms are distributed with PHITS with ICRP approval and **may not be
redistributed**. phitskit contains no phantom data; it reads the ICRP files from your own PHITS
installation. The bundled ORNL phantoms are free to use with citation of Krstić & Nikezić.
See Data and citation.

(Page: https://rioagustian.github.io/phitskit/)

## Installation

### Requirements

- Python ≥ 3.9
- numpy, matplotlib, pandas, scipy (installed automatically)
- **PHITS ≥ 3.02** with its `sample/icrp` folder. The phantoms are read from there.

### Install from PyPI

```bash
pip install "phitskit[interactive]"
```

This downloads a prebuilt wheel (about 160 kB) with no build step. Drop `[interactive]` if you
do not need the Plotly 3D views. Inside a Jupyter notebook, use `%pip install ...` so the
package goes into the kernel's environment. To upgrade later: `pip install -U phitskit`.

### Latest development version

To get changes on `main` that are not released yet, install the small source archive
(a few hundred kB, no `git` needed):

```bash
pip install "phitskit[interactive] @ https://github.com/rioAgustian/phitskit/archive/refs/heads/main.zip"
```

You can also install straight from GitHub:

```bash
pip install -U git+https://github.com/rioAgustian/phitskit
```

`main` holds only code and text (about 1 MB), so this downloads no images. The figures, the
interactive 3D pages and the executed notebooks live on the separate `media` branch.

#### Optional extras

| Extra | Adds | When you need it |
|---|---|---|
| `interactive` | plotly, scikit-image | rotatable 3D phantoms and BSA views |
| `notebook` | jupyter, ipykernel | only if Jupyter is **not** installed yet; it is a large download |
| `test` | pytest | running the test suite |
| `docs` | mkdocs-material, mkdocstrings | building this documentation |

If you use Anaconda, install the heavy scientific packages with conda first, so pip only
fetches phitskit itself:

```bash
conda install numpy scipy pandas matplotlib plotly scikit-image
pip install --no-deps phitskit
```

### For development

Editable install with tests:

```bash
git clone https://github.com/rioAgustian/phitskit
cd phitskit
pip install -e ".[test]"
pytest
```

The tests use a small synthetic tetrahedral mesh and voxel lattice, so they run without the ICRP data.

#### Figures and notebooks (`media` branch)

Docs images (`docs/images/`), interactive pages (`docs/assets/interactive/`) and the executed
notebooks are kept on the `media` branch, so that installing from GitHub stays small.

- `mkdocs build`, `mkdocs serve` and `mkdocs gh-deploy` fetch the media automatically (a hook in
  `mkdocs.yml`). To fetch them by hand: `python tools/media.py fetch`.
- After adding or changing a figure in `docs/images/`, or running a notebook, publish it with
  `python tools/media.py publish`. This pushes the media to the `media` branch and clears the
  notebook outputs on `main`; then commit the cleared notebooks as usual.
- A test fails if images or notebook outputs are committed to `main`.

### Tell phitskit where PHITS is

phitskit looks for the PHITS root folder in this order:

1. the `phits_path=` argument, e.g. `pk.load_mrcp("AM", phits_path="C:/phits")`
2. the `PHITSPATH` environment variable
3. common locations: `C:/phits`, `D:/phits`, `~/phits`, `/opt/phits`, `/usr/local/phits`

The PHITS installer usually sets `PHITSPATH` already. To set it for one Python session:

```python
import os
os.environ["PHITSPATH"] = "C:/phits"
```

Check what phitskit finds:

```python
import phitskit as pk
pk.find_phits_path()      # WindowsPath('C:/phits')
pk.mrcp_files("AM")       # paths of MRCP-AM.node/.ele/.cell/.material
pk.voxel_files("AM")      # paths of male.inp and male-lattice.inp
```

You can also point at a phantom folder directly with `phantom_dir=` (MRCP) or `voxel_dir=`
(voxel). This is useful if you keep a copy of the phantoms elsewhere.

#### Progress of a PHITS run

Every function that runs PHITS (`pk.run_phits`, `pk.simulate_*`) shows a progress bar while
PHITS works: histories done out of `maxcas` x `maxbch`, the batch, the elapsed time and the time
left.

```text
PHITS run.inp: [#############-----------------]  43.3% 433,000/1,000,000 histories (batch 14 of 30 running, 2m10s, ETA 2m50s)
```

PHITS reports progress only at the end of each batch. During a batch the bar moves on at the mean
speed of the batches before it, never past the end of the running batch. Until the first batch ends
it stays at 0 % while the clock runs. `pk.run_phits` on your own input needs several batches
(`maxbch`): a run of one batch jumps from 0 % to 100 %. With `tqdm` installed (`pip install tqdm`) the bar is a
tqdm bar, which looks better in Jupyter. To print the full PHITS console output as well, use
`pk.run_phits(inp, quiet=False)`. To turn the bar off, pass `progress=False` to `pk.run_phits`,
or set the environment variable `PHITSKIT_PROGRESS=0` for every run (useful for logs and batch
jobs).

On Windows, a script that prints a summary into a file (`python run.py > log.txt`, or a Task
Scheduler job) needs `PYTHONIOENCODING=utf-8` for symbols such as φ; without it, `print` stops with
a `UnicodeEncodeError`. Jupyter is not affected.

#### Stopping a PHITS run

Use **Interrupt kernel** in Jupyter (the ■ button, or `I`, `I` in command mode), or Ctrl+C in
a terminal. phitskit stops PHITS together with every process it started (the wrapper script,
the PHITS executable, MPI or OpenMP workers), so nothing keeps running in the background, and
the cell ends with `KeyboardInterrupt`. The kernel and its variables stay as they were. Tally
files keep the results PHITS wrote at the last completed batch.

### ORNL phantom folder

The ORNL stylized phantoms are bundled with phitskit, so nothing is needed. To use your own or
corrected inputs, keep them in one folder with a sub-folder per phantom
(`NEWB/NEWB_phits.inp`, …, `AMALE/AMALE_phits.inp`), then either pass `ornl_dir=` or set the
environment variable once:

```python
os.environ["ORNL_PHANTOMS"] = "D:/ORNL_phantoms"
pk.ornl_file("AMALE")     # path of AMALE/AMALE_phits.inp
```

### Cache folder

The first load parses the large text files (about 460 MB for MRCP-AM) and saves a binary copy.
Later loads take about a second.

| Platform | Default cache folder |
|---|---|
| Windows | `%LOCALAPPDATA%\phitskit` |
| Linux / macOS | `$XDG_CACHE_HOME/phitskit` or `~/.cache/phitskit` |

Set `PHITSKIT_CACHE` to use another folder, pass `cache="D:/somewhere"` to a loader, or
`cache=False` to disable caching. The cache key includes each source file's path, size and
modification time (for ORNL inputs, the file content and the voxel size), so an updated phantom
file is re-read automatically. The cache holds phantom
data: keep it on your own computer and do not share it.

(Page: https://rioagustian.github.io/phitskit/installation)

## Getting started

This page loads a phantom, looks at its organs and draws the three standard views.
For more detail see the user guide.

### 1. Load a phantom

```python
import matplotlib.pyplot as plt
import phitskit as pk

pk.use_style()                    # serif fonts, inside ticks on all four sides

am  = pk.load_mrcp("AM")          # ICRP 145 mesh-type, adult male
vaf = pk.load_voxel("AF")         # ICRP 110 voxel, adult female
ph  = pk.load_phantom("voxel", "AM")   # choose the type with a string
```

```text
>>> am
<mrcp_phantom AM: 8,233,413 tetrahedra, 1,222,593 nodes, 187 organs/tissues,
 bbox x[-28.7,27.1] y[-13.6,15.5] z[-87.9,88.1] cm>
>>> pk.load_voxel("AM")
<voxel_phantom AM (ICRP 110): 254x127x222 voxels of 0.2137x0.2137x0.8000 cm,
 141 organs/tissues, bbox x[-27.1,27.1] y[-13.6,13.6] z[-88.8,88.8] cm>
```

### 2. Explore the organs

```python
tab = am.organ_table()            # pandas DataFrame indexed by organ ID
tab.head()

am.find("liver")                  # [9500]       organ IDs whose name matches (regex)
am.find("Kidney")                 # [8900, 9000, 9100, 9200, 9300, 9400]
am.organs[9500].mass              # 2360.0 g
am.ids_in_groups("lungs")         # IDs in a tissue group

# total mass by tissue group, kg
(tab.groupby("group")["mass_g"].sum() / 1000).sort_values(ascending=False)
```

Each organ is an `organ` with `id`, `name`,
`density` (g/cm³), `volume` (cm³), `mass` (g), `group` and `color`.

### 3. Draw it

```python
am.plot_orthogonal(point=(0, 0, 30))           # coronal + sagittal + transverse
am.plot_slice("z", 46)                         # one transverse cut (thorax)
am.plot_projection("front")                    # skin surface
am.plot_projection("front",                    # organs and skeleton
                   exclude_groups=["skin", "muscle", "adipose/RST", "breast",
                                   "lymph_nodes", "air"])
am.plot_organ_3d(["^Liver", "Kidney", "spleen"])
plt.show()
```

(figure: Skeleton and organs)

Every plotting method accepts an existing matplotlib `ax=`, so figures can be combined freely:

```python
fig, axs = plt.subplots(1, 2, figsize=(10, 9))
am.plot_projection("front", ax=axs[0], legend=False)
pk.load_voxel("AM").plot_projection("front", ax=axs[1])
fig.savefig("am_mrcp_vs_voxel.png")          # 300 dpi with pk.use_style()
```

### 4. Next

- MRCP phantoms: files, organ table and mesh access
- Voxel phantoms: lattice geometry and the ICRP 110 organ list
- Plotting: every option of the four plot functions
- Organ dose with PHITS: write inputs, run PHITS, map organ doses

(Page: https://rioagustian.github.io/phitskit/getting-started)

## User guide

The guide has two parts. **Phantoms** covers the computational human phantoms: loading them,
drawing them and scoring organ doses with PHITS. **Radiation therapy** covers the beams of
boron neutron capture therapy (BNCT).

-   **Phantoms**

    ---

    (figure: Three generations of adult male phantoms)

    - Overview
    - MRCP phantoms (ICRP 145)
    - Voxel phantoms (ICRP 110)
    - ORNL stylized phantoms
    - Plotting
    - Interactive 3D
    - Organ dose with PHITS

-   **Radiation therapy**

    ---

    (figure: Kansai BNCT beam shaping assembly)

    - Overview
    - BNCT
        - Kansai BNCT Medical Center BSA
        - R-0223 BSA
        - Interactive 3D BSA
        - Dump sources and neutron spectra
        - Dosimetry in phantoms (organs, tumor)

Recipes and troubleshooting has short examples of common tasks and the fixes of common
errors. Conventions (coordinates, units and organ IDs) apply to both parts.

(Page: https://rioagustian.github.io/phitskit/guide/)

## Recipes and troubleshooting

Short, complete answers to common tasks and errors. The test suite runs the examples (except the
last one, which needs the output of real PHITS), so they match the present version. The recipes use a short run (`histories=200_000`)
to try things out; leave `histories` out for final numbers.

### Recipes

#### Check the installation

```python
import phitskit as pk

print(pk.__version__)
pk.check_phits()                    # finds PHITS, or says what is missing
```

If PHITS is in another folder, set it before the first call:

```python
import os

os.environ.setdefault("PHITSPATH", "C:/phits")
```

#### Load a phantom and find an organ

```python
ph = pk.load_ornl("AMALE")          # bundled; no ICRP files needed
print(ph)                           # size and coordinate range in cm
ph.find("brain")                    # IDs of the organs whose name matches
table = ph.organ_table()            # name, density, volume, mass and tissue group of each organ
```

`pk.load_mrcp("AM")` and `pk.load_voxel("AM")` load the ICRP phantoms from the PHITS folder. All
phantoms have the same methods. In every phantom +x is the phantom's left, +y its back and +z its
head, in cm.

#### Draw a phantom

```python
ph.plot_orthogonal(point=(0, 0, 85))                # three cuts through one point
ph.plot_slice("z", 85, title=False)                 # one cut, without a title
ph.plot_projection("front", exclude_groups=["skin", "muscle", "adipose/RST"])
```

#### Preview the beam before a run

No PHITS run is needed. Look at `clearance` (it must be positive) and `depth`.

```python
tumor = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
setup = pk.beam_setup("R-0223", ph, angle=60, tilt=20, tumor=tumor)
print(setup)
setup.plot()
```

#### Find the beam angles that clear the body

This checks the geometry only, a few seconds per angle.

```python
free = []
for angle in range(0, 360, 60):
    s = pk.beam_setup("R-0223", ph, angle=angle, tilt=30, tumor=tumor, warn=False)
    if not s.collides:
        free.append((angle, round(s.clearance, 1), round(s.depth, 1)))
print(free)                         # (angle, clearance in cm, tumor depth in cm)
```

#### Calculate the dose of a brain tumor (BNCT)

```python
beam = pk.load_dump("R-0223")       # or "kansai"; downloaded once
protocol = pk.bnct_protocol(blood_ppm=25, tumor_to_blood=3.5)
res = pk.simulate_bnct(beam, ph, angle=60, tilt=20, tumor=tumor, protocol=protocol,
                       histories=200_000)

minutes = res.prescription_time(20.0, protocol, "GTV", "D90")   # GTV D90 = 20 Gy-Eq
targets = res.target_table(protocol, minutes=minutes)           # GTV, CTV and PTV
organs = res.table(protocol, minutes=minutes)                   # mean dose of each organ
```

Running the same call again loads the finished run from `phitskit_runs/`. Use `rerun=True` to
calculate it again.

#### Stop at the first organ limit instead

```python
t_max, organ = res.max_irradiation_time(protocol)               # minutes, limiting organ
check = res.tolerance_check(protocol, minutes=t_max)
print(res.tolerance_report(protocol, minutes=t_max))
```

#### Draw the results

```python
res.plot_dvh(protocol, minutes=minutes)                         # GTV, CTV and PTV
res.plot_organ_dvh(protocol, minutes=minutes)                   # organs at risk
res.plot_organs(protocol, n=12, minutes=minutes)                # dose components of the organs
res.plot_map("weighted", protocol)                              # dose rate map
```

#### Save tables, figures and a report

```python
ax = res.plot_dvh(protocol, minutes=minutes, title=False)
ax.figure.savefig("dvh.png", dpi=300, bbox_inches="tight")
organs.to_csv("organ_doses.csv")
res.report(protocol, path="report.md")                          # full dose report, Markdown
```

#### Change the boron concentration, CBE or RBE

CBE and RBE only weight the result, so no new run is needed:

```python
other_cbe = pk.bnct_protocol(blood_ppm=25, tumor_to_blood=3.5, cbe_tumor=3.0)
res.target_table(other_cbe, minutes=minutes)
```

A new concentration changes the PHITS materials, so it needs a new run (the default,
`boron_method="explicit"`):

```python
high = pk.bnct_protocol(blood_ppm=40, tumor_to_blood=3.5)
res_high = pk.simulate_bnct(beam, ph, angle=60, tilt=20, tumor=tumor, protocol=high,
                            histories=200_000)
```

To scan many concentrations with one run, use `boron_method="scaled"`. It overestimates the boron
dose, more so at high concentrations: see dosimetry.

#### Count the "other" dose

```python
res.include_other = True            # no new run; False leaves it out again (the default)
res.table(protocol, minutes=minutes)
res.include_other = False
```

#### Compare the two beams

```python
pk.plot_dump_spectra("kansai", "R-0223")            # neutron spectra in one figure
```

#### Simulate a beam shaping assembly

```python
bsa = pk.load_bsa("R-0223")         # or "kansai"
bsa.dimensions()                    # every dimension
result = pk.simulate_bsa(bsa, histories=200_000)
print(result.criteria())            # the five IAEA beam-quality criteria
result.plot_spectrum()
```

`"undetermined"` in the criteria means that the run counted nothing for that quantity: use more
histories.

#### Change the design of the R-0223 BSA

```python
thinner = pk.r_0223_bsa(var_5=1.5)  # one design variable, in cm; see dimensions()
thinner.plot()
```

#### Use a simple neutron beam without a BSA

```python
narrow = pk.neutron_beam(energy=1e-2, radius=5.0)   # 10 keV (energies are in MeV), 5 cm radius
simple = pk.simulate_bnct(narrow, ph, tilt=90, tumor=tumor, histories=200_000)
simple.per_source("brain", protocol)                # Gy per source neutron
```

#### Run your own PHITS input and read a tally

```python
inp = pk.write_ornl_input("runs/my_run.inp", "AMALE", mode="dose",
                          source={"proj": "neutron", "e0": 1.0}, maxcas=10_000, maxbch=10)
pk.run_phits(inp)
```

Then read any tally file that PHITS wrote, for example `runs/my_run_reg.out`:

```python
tally = pk.read_tdeposit_reg("runs/my_run_reg.out")   # {organ ID: (value, relative error)}
dose = pk.values_from_tally(tally, max_rel_err=0.2)   # drops organs with errors above 20 %
ph.plot_slice("y", 0, color_by="value", values=dose, log=True)
```

`pk.read_tally(path)` reads other tallies: `.tables` holds the 1D results and `.maps` the 2D ones.

### Troubleshooting

#### PHITS root folder not found

`FileNotFoundError: PHITS root folder not found.` Pass `phits_path="C:/phits"`, or set the
`PHITSPATH` environment variable to the folder that contains `bin` and `sample`. Restart Jupyter
after changing it in Windows.

#### Missing phantom files

`Missing MRCP files:` or `Missing voxel phantom files:` phitskit does not contain the ICRP phantoms.
It reads them from `sample/icrp` of your PHITS installation. Install the full PHITS package, or use
the bundled `pk.load_ornl("AMALE")`.

#### Unknown phantom name

`Unknown ORNL phantom`: the names are `"NEWB"`, `"AGE01"`, `"AGE05"`, `"AGE10"`, `"AGE15"`,
`"AFEMALE"` and `"AMALE"`.

#### The BSA cuts into the body

`bsa_collision_error: the BSA cuts ... cm into the body`. The assembly is wider than the beam and hits
the shoulder or the chest. Raise the beam with `tilt` (30 degrees clears the adult body for a brain tumor),
change `angle`, or increase `gap`. Preview it with `pk.beam_setup(...).plot()`.
`allow_collision=True` runs it anyway, but such a set-up is not possible in reality.

#### The beam axis misses the phantom

`the beam axis misses the phantom`: the target lies outside the body. z = 0 is near the middle of
the body, not at the feet, in the ICRP phantoms, and each phantom has another range. Look at
`print(ph)`, or let `pk.tumor_sphere.at(ph, "brain", ...)` find the center.

#### No organ matches the name

`no organ or tissue group matches`: names differ between phantoms. List them with
`ph.find("salivary")` or `ph.organ_table()`.

#### boron_method='explicit' is not available

`boron_method='explicit' is not available for`: the ICRP 110 voxel phantoms support only
`boron_method="scaled"`. Those phantoms do not run on PHITS 3.370 yet either; use an MRCP or ORNL
phantom.

#### This run has no tumor, or no organ dose mesh

`this run has no tumor`: pass `tumor=pk.tumor_sphere.at(...)` to `simulate_bnct`.
`this run has no organ dose mesh`: the run was made with `organ_mesh=None`, without the loaded phantom, or
with an old version. Repeat it with `rerun=True`.

#### PHITS stopped, or a tally file is missing

`phits_run_error`, `tally file not found (did PHITS run and finish?)` or
`(PHITS stopped early?)`: the error shows the last lines of `phits.out`; the full file is in the run
folder (`res.folder`, or the folder named in the message). Check that PHITS itself runs, that the
disk is not full, and that the path is short: PHITS refuses a dump path longer than 200 characters.

#### The download of a dump fails

`the download of ... is damaged (wrong checksum); try again`, or no internet: download the `.npz` file
from the [releases page](https://github.com/rioAgustian/phitskit/releases), put it in a folder and
pass `pk.load_dump("kansai", path="that/folder/file.npz")`.

#### The progress bar does not move

Before the bar appears, phitskit writes the input and the beam dump, and says so. The bar then stays
at 0 % until the first batch ends. An MRCP phantom also takes a minute or more to load in PHITS. To
see the PHITS console, use `pk.run_phits(inp, quiet=False)`.

#### A run is slow, or the computer is

The default uses all logical cores but two. Set `threads=4`, or the environment variable
`PHITSKIT_THREADS`, to leave more free. For a quick test use fewer `histories` or an ORNL phantom:
in the examples of the dosimetry page it ran about ten times faster than MRCP.

#### The old result comes back

Finished runs are kept in `phitskit_runs/` and loaded again when the settings are the same. Pass
`rerun=True`, or `folder=` for another place.

#### Large relative errors

Use more `histories`. Four times as many halve the error. With a dump, leave `histories` out to use
the whole dump. Tables show errors in %; arrays and `(value, rel_err)` pairs hold fractions.

#### plot_3d needs plotly

`plot_3d needs plotly`: run `pip install "phitskit[interactive]"` and restart the kernel.

#### UnicodeEncodeError in a script on Windows

Set `PYTHONIOENCODING=utf-8` before `python run.py > log.txt`. Jupyter is not affected.

#### An old name gives a DeprecationWarning, or is not found

Names are in snake_case since 0.16 (`pk.tumor_sphere`); the older CamelCase names still work. British
spellings (`centre=`, `TumourSphere`) work with a warning. Upgrade with `pip install -U phitskit`.

(Page: https://rioagustian.github.io/phitskit/guide/recipes)

## Phantoms: overview

phitskit reads three families of computational human phantoms and gives them one API.

| | ICRP 145 **mesh-type (MRCP)** | ICRP 110 **voxel** | **ORNL stylized** |
|---|---|---|---|
| Guide | MRCP phantoms | Voxel phantoms | ORNL stylized phantoms |
| Source | your PHITS installation | your PHITS installation | bundled with phitskit |
| Load | `pk.load_mrcp("AM")` | `pk.load_voxel("AM")` | `pk.load_ornl("AMALE")` |

(figure: Three generations of adult male phantoms)

Every phantom has the same methods, so the pages below apply to all three:

- Plotting: planar cuts, orthogonal views, shaded projections and organ surfaces.
- Interactive 3D: a rotatable model in the browser, saved as HTML.
- Organ dose with PHITS: write the input, run PHITS, read the organ tally and
  map the dose onto the anatomy.

(Page: https://rioagustian.github.io/phitskit/guide/phantoms/)

## MRCP phantoms (ICRP 145)

The ICRP Publication 145 adult **mesh-type reference computational phantoms** (MRCP-AM, MRCP-AF)
are tetrahedral meshes. PHITS reads them as a `LAT=3` tetrahedral universe with `tfile=`.

### Files

PHITS keeps them in `<PHITSPATH>/sample/icrp/mrcp/phantoms`:

| File | Content | Read by |
|---|---|---|
| `MRCP-AM.node` | node coordinates (cm), TetGen format | `read_node` |
| `MRCP-AM.ele` | tetrahedra: 4 node IDs + organ ID | `read_ele` |
| `MRCP-AM.cell` | PHITS `[Cell]` block: cell, material, density, `u=`, `VOL=` | `read_cell_file` |
| `MRCP-AM.material` | PHITS `[Material]` block, with `$ Name density g/cm3` comments | `read_material_names` |

The adult female uses `MRCP-AF.*`. Organ IDs run from 100 to 14000. Each ID is also the cell,
material and universe number. Some organs are split into sub-regions: for example
`ET2(0-40)` … `ET2(65-Surface)` are the 40 µm-resolved airway layers (IDs 400–405).

### Loading

```python
am = pk.load_mrcp("AM")                              # from PHITSPATH
af = pk.load_mrcp("AF", phits_path="D:/phits")
am = pk.load_mrcp("AM", phantom_dir="E:/phantoms")   # folder with MRCP-AM.* directly
am = pk.load_mrcp("AM", cache=False)                 # always parse the text files
```

The first load takes about 20 s per phantom; later loads take about 1 s from the cache
(see Installation).

### The phantom object

`mrcp_phantom` holds:

| Attribute | Meaning |
|---|---|
| `mesh` | a `tet_mesh`: `nodes` (M, 3) float32 cm, `tets` (N, 4) int32 0-based, `tags` (N,) organ IDs |
| `organs` | `{organ_id: organ}` from `.cell` + `.material` |
| `sex` | `"AM"` or `"AF"` |
| `files` | paths of the four source files |
| `bounds` | `[[xmin, ymin, zmin], [xmax, ymax, zmax]]` cm |

```python
am.mesh.n_tets, am.mesh.n_nodes        # (8233413, 1222593)
vols = am.tag_volumes()                # volumes from the tetrahedra, cm³
liver = am.mask(include=am.find("^Liver"))   # boolean mask over tetrahedra
am.mesh.tets[liver].shape
```

#### Organ volumes and masses

Volumes in the organ table come from `VOL=` in the `.cell` file. They agree with the volumes
computed from the tetrahedra to better than 0.13 %. The total masses are 73.0 kg (AM) and
60.0 kg (AF), the ICRP reference values:

```python
v_mesh = am.tag_volumes()
max(abs(v_mesh[u] - o.volume) / o.volume for u, o in am.organs.items() if o.volume)
sum(o.mass for o in am.organs.values()) / 1000      # 73.0
```

**Note: Blood is included in the MRCP organ masses**

The MRCP organs include their regional blood content (ICRP 145, Chapter 4). The MRCP-AM
liver therefore weighs 2.36 kg, against the blood-free 1.80 kg of the ICRP 110 voxel phantom.
See Voxel vs. MRCP.

### Working with the mesh directly

`tet_mesh` is independent of the ICRP data and
works for any PHITS tetrahedral geometry:

```python
from phitskit import tet_mesh

mesh = tet_mesh.load("my_model.node", "my_model.ele")   # cached like the MRCP
poly, tags, idx, axes = mesh.slice("z", 10.0)          # exact cut polygons (K, 4, 2)
faces = mesh.boundary_faces(mesh.tags == 2)            # outer surface of universe 2
```

To draw a custom tetrahedral model with the phitskit plotting functions, wrap it in
`mrcp_phantom(mesh, organs)` with an `organs` dict of `organ`
objects.

(Page: https://rioagustian.github.io/phitskit/guide/phantoms/mrcp)

## Voxel phantoms (ICRP 110)

The ICRP Publication 110 adult reference computational phantoms are segmented CT voxel models.
PHITS models them as a **repeated lattice** (`lat=1`) of one unit voxel. Each lattice element
holds a universe number equal to the ICRP 110 **organ ID** (1–141).

(figure: Voxel phantoms, front views)

### Files

PHITS keeps them in `<PHITSPATH>/sample/icrp/voxel`:

| File | Content |
|---|---|
| `male.inp` / `female.inp` | complete PHITS input: `[Material]`, `[Mat Name Color]`, organ cells (`u=` 1–141), lattice cell with `fill=`, unit-voxel surfaces, `[Volume]` |
| `male-lattice.inp` / `female-lattice.inp` | the lattice: one universe number per voxel, x fastest, then y, then z |
| `organ-cell.xls` | organ ↔ cell table and cell volumes |

| | AM | AF |
|---|---|---|
| Lattice | 254 × 127 × 222 | 299 × 137 × 348 |
| Voxel size (cm) | 0.2137 × 0.2137 × 0.8 | 0.1775 × 0.1775 × 0.484 |
| Total mass | 73.15 kg | 60.03 kg |

phitskit reads the geometry from the input itself: the `lat=1` cell, its `fill=` range, and the
`px`/`py`/`pz` planes of the unit voxel and the lattice box. So it also works with modified
voxel inputs that use the same structure.

### Loading

```python
vam = pk.load_voxel("AM")                           # from PHITSPATH
vaf = pk.load_voxel("AF", voxel_dir="E:/icrp/voxel")
ph  = pk.load_phantom("voxel", "AM")                # same result
```

### The phantom object

`voxel_phantom` holds:

| Attribute | Meaning |
|---|---|
| `labels` | (nx, ny, nz) uint16 organ IDs; 0 = outside the body |
| `spacing` | voxel size (dx, dy, dz) in cm |
| `origin` | lower corner of voxel (0, 0, 0) in cm |
| `organs` | `{organ_id: organ}` (names from the ICRP 110 list, densities from the input) |
| `geometry` | everything parsed from the input (see `read_voxel_input`) |

```python
vam.labels.shape                    # (254, 127, 222)
i = vam.index_of("z", 46.0)         # lattice index of the plane containing z = 46 cm
z = vam.centers("z")                # voxel-center coordinates
liver = vam.labels == 95            # boolean volume
liver.sum() * vam.voxel_volume      # cm³
sel = vam.mask_volume(exclude_groups=["skin", "muscle"])   # selection as a volume
```

The universe used for the space around the body (555 in the PHITS files) is a void cell. It is
stored as 0.

#### Organ names

PHITS's voxel input has no organ names, only cell numbers. phitskit uses the ICRP 110 organ-ID
list, available as `pk.ICRP110_ORGANS` (for example 95 `Liver`, 61 `Brain`, 88
`Blood_in_heart_chamber`, 128 `Teeth`). The voxel-counted volumes agree with the `[Volume]`
section of the PHITS input to better than 10⁻¹⁰.

(figure: Voxel orthogonal cuts)

### Voxel vs. MRCP

The MRCP were derived from the ICRP 110 voxel phantoms. They keep the reference organ masses
while resolving thin structures that voxels cannot represent: skin, airway and gut walls, and
the eye lens.

(figure: Voxel vs MRCP, AM)

(figure: Eyes, voxel vs MRCP)

Masses by tissue group (adult male) mostly agree within a few per cent. The large differences
have clear causes:

| Group | Voxel AM (kg) | MRCP AM (kg) | Why |
|---|---|---|---|
| liver | 1.800 | 2.360 | MRCP organ masses include regional blood (ICRP 145, Ch. 4) |
| spleen | 0.150 | 0.228 | as above |
| kidneys | 0.310 | 0.422 | as above |
| blood | 0.881 | 1.854 | MRCP models the large arteries and veins explicitly |
| airways | 0.152 | 0.055 | MRCP models thin target layers; voxel airways are thick voxelized volumes |
| lungs | 1.201 | 1.199 | — |
| cortical_bone | 4.399 | 4.444 | — |

Notebook [`02_ICRP110_voxel_vs_MRCP`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/02_ICRP110_voxel_vs_MRCP.ipynb)
reproduces this table for all groups.

(Page: https://rioagustian.github.io/phitskit/guide/phantoms/voxel)

## ORNL stylized phantoms

The ORNL family (Cristy & Eckerman 1987; Eckerman, Cristy & Ryman 1996) describes the body and
its organs with **quadric surfaces**: planes, ellipsoids, elliptical cylinders, truncated cones and
tori. There are seven members:

| Name | Aliases | Phantom |
|---|---|---|
| `NEWB` | `"newborn"`, `0` | Newborn |
| `AGE01` | `1`, `"1y"` | 1 year |
| `AGE05` | `5`, `"5y"` | 5 years |
| `AGE10` | `10`, `"10y"` | 10 years |
| `AGE15` | `15`, `"15y"` | 15 years |
| `AFEMALE` | `"AF"`, `"female"` | Adult female |
| `AMALE` | `"AM"`, `"male"` | Adult male |

(figure: ORNL family)

### Files

**All seven phantoms are bundled with phitskit** as PHITS inputs (`phitskit/data/ornl`), so
`pk.load_ornl("AMALE")` works with no setup. They were converted with
[`tools/mcnp2phits.py`](https://github.com/rioAgustian/phitskit/blob/main/tools/mcnp2phits.py)
from the MCNP-4B input files of Krstić and Nikezić (2007). **Cite them** when you use these
phantoms (see How to cite).

To use your own or corrected inputs instead, point phitskit at a folder with one sub-folder per
phantom, in any letter case:

```text
ORNL_phantoms/
    NEWB/NEWB_phits.inp
    Age01/Age01_phits.inp
    AGE05/AGE05_phits.inp     AGE10/…     AGE15/…
    AFEMALE/AFEMALE_phits.inp
    AMALE/AMALE_phits.inp
```

Pass that folder with `ornl_dir=`, or set the `ORNL_PHANTOMS` environment variable once. Any
single input can also be loaded with `file=`. The order of precedence is `file=`, then
`ornl_dir=`, then `ORNL_PHANTOMS`, then the bundled inputs.

```python
am  = pk.load_ornl("AMALE")                        # bundled inputs
p5  = pk.load_ornl(5)
nb  = pk.load_phantom("ornl", "newborn")
own = pk.load_ornl("AMALE", ornl_dir="D:/ORNL_phantoms")
toy = pk.load_ornl("AMALE", file="my_variant/AMALE_phits.inp")
```

### How to cite

The phantom definitions are from ORNL; the MCNP input files are by Krstić and Nikezić, who
provide them free of charge and ask users to cite their papers. When you use the bundled ORNL
phantoms, cite:

- M. Cristy and K. F. Eckerman, ORNL/TM-8381, Oak Ridge National Laboratory (1987).
- K. F. Eckerman, M. Cristy and J. C. Ryman, *The ORNL mathematical phantom series*, ORNL (1996).
- D. Krstić and D. Nikezić, *Health Physics* 91(3), 249–257 (2006).
- D. Krstić and D. Nikezić, *Computer Physics Communications* 176, 33–37 (2007).
  doi:10.1016/j.cpc.2006.06.016
- D. Krstić and D. Nikezić, *Nucl. Instrum. Methods A* 580(1), 540–543 (2007).
- D. Krstić and D. Nikezić, *Acta Physica Polonica A* 119(3), 279 (2011), the authors'
  correction of geometry errors in these inputs. doi:10.12693/APhysPolA.119.279
- phitskit (this package).

The inputs are distributed as converted, without corrections. Known issues found with the audit
below are listed in
[`phitskit/data/ornl/README.md`](https://github.com/rioAgustian/phitskit/blob/main/src/phitskit/data/ornl/README.md).

### How the geometry is read

The input's own geometry is evaluated in numpy by `phitskit.csg`:

- **Surfaces:** `p` (4 coefficients or 3 points), `px py pz`, `s so sx sy sz`, `sq`, `gq`,
  `cx cy cz`, `c/x c/y c/z`, `kx ky kz` (with optional sheet), `tx ty tz`; continuation lines
  are joined.
- **Transforms:** `[Transform]` `TRn` cards (*M* = 1 or −1) on surfaces.
- **Cells:** intersection (blank), union (`:`), parentheses, complement `#n` and `#(...)`, with
  intersection binding tighter than union, as in PHITS and MCNP.

Tested against PHITS's own `[T-Gshow]` output for all seven phantoms, the material maps agree on
**99.0–99.9 %** of pixels. The rest are boundary pixels, where gshow draws at 0.5 cm.

Organ cells are the cells that are not void, outer void, air or the source. Names come from the
`$` comment on each cell card. A cell called only `contents` takes the name of the cell before it
(e.g. `stomach contents`).

### Voxelization, cuts and views

On first load the geometry is **voxelized** (default 0.2 cm, 4–40 s per phantom) and cached.
The voxel grid is used for volumes and for the 3D-like views. Two steps keep the figures exact:

- **Planar cuts** are evaluated directly from the surfaces at `slice_resolution` (default 0.1 cm):
  `am.plot_slice("z", 50, slice_resolution=0.05)`.
- **Projections** take the first voxel hit, then re-evaluate the exact geometry along each ray in
  1/8-voxel steps (`refine_projection`).
  Shells thinner than a voxel, such as the ORNL skin (about 0.2 cm), are therefore never lost.

(figure: ORNL adult male, orthogonal cuts)

(figure: Organs and skeleton)

The ORNL body tissue (muscle and fat together, in cells such as *legs*, *trunk*, *head and neck*) is
the tissue group **`soft_tissue`**. Hide it with `exclude_groups=["skin", "soft_tissue"]` to reveal
the organs.

### Geometry audit

Because phitskit evaluates the same surfaces as PHITS, it can check a converted input
**before** any transport run:

| Check | How |
|---|---|
| Overlapping cells and gaps | `ph.check`: counts of voxels in more than one cell / in no cell, and which cell pairs overlap where |
| Volumes vs. `[Volume]` | `ph.volume_check()`: geometry volume, `[Volume]` entry and their ratio per organ |
| Left/right symmetry | `ph.left_right_check()`: organ volume on each side of x = 0 |

```python
am.check
# {'overlap_voxels': 0, 'undefined_voxels': 0, 'total_voxels': 22499750, 'overlap_pairs': ''}
am.volume_check().sort_values("ratio").head()
am.left_right_check(min_volume=0.05).loc[[44, 45, 50]]       # thyroid, kidneys, adrenals
```

**Warning: Why the `[Volume]` check matters**

With `[t-deposit] unit = 0`, PHITS converts deposited energy to dose with the mass from the
`[Volume]` section. If an entry differs from the true cell volume, the organ dose is wrong by
the same factor.

Read a volume ratio in context. A ratio that is the same in all seven phantoms (for example
legs ≈ 0.75, trunk ≈ 0.70) means the `[Volume]` entry describes a larger region than the cell. A
ratio far off in one phantom only usually points to a typo in a surface card. Notebook
[`03_ORNL_stylised_phantoms`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/03_ORNL_stylised_phantoms.ipynb)
runs all three checks on the family and lists the outliers.

(figure: ORNL transverse cuts)

### Three generations of reference phantoms

(figure: ORNL vs ICRP 110 vs ICRP 145)

### PHITS input

`write_ornl_input` re-uses the phantom
input's own `[Source]`, `[Material]`, `[Transform]`, `[Surface]`, `[Cell]` and `[Volume]`. A
correction made in the phantom file is picked up the next time the input is written:

```python
inp = pk.write_ornl_input("runs/ORNL-AMALE_dose.inp", "AMALE", mode="dose",
                          maxcas=100000, maxbch=10)              # organ doses, Gy/source
inp = pk.write_ornl_input("runs/ORNL-AGE05_gshow.inp", "AGE05", mode="gshow")
inp = pk.write_ornl_input("runs/ORNL-AF_n.inp", "AF", mode="dose",
                          source={"s-type": 1, "proj": "neutron", "e0": 1.0, "r0": 0,
                                  "x0": 0, "y0": -100, "z0": 40, "z1": 40, "dir": "all"})
```

With `source=None` (the default) the input's own `[Source]` is used, together with its source
cell.

(Page: https://rioagustian.github.io/phitskit/guide/phantoms/ornl)

## Plotting

All four plot functions take an MRCP, voxel or ORNL phantom, and are also available as phantom
methods (`am.plot_slice(...)` is `pk.plot_slice(am, ...)`). Each one draws into a new figure or
into the matplotlib `ax=` you pass.

| Function | Shows | Returns |
|---|---|---|
| `plot_slice` | one planar cut | `Axes` |
| `plot_orthogonal` | coronal + sagittal + transverse cuts through a point | `Figure` |
| `plot_projection` | shaded 3D-like view of selected tissues | `Axes` |
| `plot_organ_3d` | 3D surfaces of organs | `Axes3D` |

### Publication style

```python
pk.use_style()
```

This sets serif fonts (Times New Roman when installed), inside tick marks on all four sides,
minor ticks, and 300 dpi with a tight bounding box for `savefig`. Call it once per session; it
changes matplotlib's global `rcParams`.

### Planar cuts

```python
am.plot_slice("z", 46)          # transverse: anterior up, phantom's right on the left
am.plot_slice("y", 0)           # coronal
am.plot_slice("x", 3.5)         # sagittal
am.plot_orthogonal((0, 0, 30))  # all three through (0, 0, 30) cm
```

For **MRCP** the cut is exact: every tetrahedron crossed by the plane becomes a filled
triangle or quadrilateral. For **voxel** phantoms the plane of voxels containing the coordinate
is drawn without interpolation. For **ORNL** phantoms the plane is evaluated directly from the
PHITS surfaces at `slice_resolution` (default 0.1 cm).

(figure: Transverse series)

Zoom with ordinary matplotlib calls. For transverse cuts, give the y-limits in reverse order to
keep anterior up:

```python
ax = am.plot_slice("z", 77.7, color_by="organ", legend=False)
ax.set_xlim(-10, 10); ax.set_ylim(4, -12)
```

`edges=True` outlines the cut tetrahedra (MRCP only), which is useful for checking the mesh.

### Coloring

`color_by` controls the colors in every plot function:

| `color_by` | Color | Typical use |
|---|---|---|
| `"group"` (default) | anatomical color of the organ's tissue group | anatomy figures; legend shown |
| `"organ"` | a distinct color per organ ID | sub-structure (eye, airways, bone regions) |
| `"value"` | a scalar per organ through `cmap` | organ doses, masses, any organ property |

(figure: Color by organ)

```python
# color by any per-organ value, e.g. density
dens = {u: o.density for u, o in am.organs.items()}
am.plot_slice("y", 0, color_by="value", values=dens, cmap="viridis",
              value_label="Density (g/cm³)")

# PHITS organ doses on a log scale (see Organ dose with PHITS)
am.plot_slice("y", 0, color_by="value", values=dose, log=True,
              value_label="Absorbed dose (Gy/source)")
```

Organs without a value are drawn gray. The tissue groups and colors
are listed under Conventions.

### Selecting tissues

Every plot function accepts the same four selectors:

| Argument | Keeps / removes |
|---|---|
| `include=[ids]` | only these organ IDs |
| `exclude=[ids]` | everything except these organ IDs |
| `include_groups=[...]` | only these tissue groups |
| `exclude_groups=[...]` | everything except these tissue groups |

Organ IDs usually come from `ph.find(regex)` or `ph.ids_in_groups(group)`:

```python
outer    = ["skin", "muscle", "adipose/RST", "breast", "lymph_nodes", "air"]
skeleton = ["cortical_bone", "spongiosa", "medullary_cavity", "cartilage", "teeth"]

am.plot_projection("front", exclude_groups=outer)               # organs + skeleton
am.plot_projection("left",  include_groups=skeleton)            # skeleton only
am.plot_projection("front", exclude_groups=outer + skeleton + ["blood"])   # soft organs
am.plot_slice("z", 30, include=am.find("Liver|Kidney|Spleen"))  # only three organs
```

### Shaded 3D-like views

```python
am.plot_projection("front")     # also "back", "left", "right"
```

`plot_projection` draws the first surface of the selection seen along the viewing direction.
The light comes from the upper left.

- **MRCP:** an orthographic z-buffer of the selection's boundary triangles, shaded with their
  true normals. `pixel=` sets the image resolution (default 0.25 cm). A full-body view takes
  about 4 s.
- **Voxel:** the first voxel hit along each grid line, shaded with normals from the smoothed
  depth map, which softens the voxel staircase. It takes under 1 s.
- **ORNL:** as voxel, then the exact surfaces are re-evaluated along each ray, so shells thinner
  than a voxel (the skin) stay visible. An adult takes 1–2 s.

`view="left"` means the viewer stands on the phantom's left side (+x). In the front view the
phantom's right side appears on the image left. `shading=False` gives flat colors.

### 3D organ surfaces

```python
am.plot_organ_3d(["^Liver", "Kidney", "spleen", "pancreas"])     # regex names
am.plot_organ_3d("lungs", alpha=0.6, azim=-60, elev=15)          # a tissue group
vam.plot_organ_3d([95, 127])                                     # organ IDs
```

These use matplotlib's `Poly3DCollection`: boundary triangles for MRCP and exposed voxel faces
for voxel and ORNL phantoms. Matplotlib's 3D renderer is slow for very large surfaces, so each organ is
randomly thinned to `max_faces` (default 300 000). Single organs and small groups work best.

(figure: Organ surfaces)

### Combining figures

```python
fig, axs = plt.subplots(1, 3, figsize=(14, 9))
am.plot_projection("front", ax=axs[0], legend=False, title=False)
am.plot_projection("front", ax=axs[1], exclude_groups=outer, legend=False, title=False)
am.plot_projection("left",  ax=axs[2], include_groups=skeleton, title=False)
for a, t in zip(axs, ["skin", "Organs", "Skeleton"]):
    a.set_title(t)
fig.savefig("mrcp_am_views.png")
```

`pk.group_legend(ax, groups)` adds a tissue-group legend to any axes.

(Page: https://rioagustian.github.io/phitskit/guide/phantoms/plotting)

## Interactive 3D

`plot_3d()` turns any phantom into 3D surfaces you can handle with the mouse, in Jupyter or
in a stand-alone HTML page.

| Action | Mouse |
|---|---|
| Rotate | drag with the left button |
| Zoom | scroll wheel |
| Pan | drag with the right button |
| Hide or show a tissue | click its name in the legend (double-click: show only that one) |
| Identify an organ | hover over the surface |

Try it on the ORNL adult male bundled with phitskit:

Open the demo in a new tab

### Usage

```python
pip install "phitskit[interactive]"
```

```python
am = pk.load_ornl("AMALE")
fig = am.plot_3d(exclude_groups=["soft_tissue"], opacity={"skin": 0.12})
fig.show()                                    # in Jupyter
fig.write_html("ornl_amale_3d.html")          # stand-alone page
```

The same call works for every phantom type:

```python
pk.load_mrcp("AM").plot_3d(exclude_groups=["muscle", "adipose/RST", "breast", "air"],
                           opacity={"skin": 0.1})
pk.load_voxel("AF").plot_3d(include_groups=["cortical_bone", "spongiosa"], view="left")
```

| Argument | Meaning |
|---|---|
| `include`, `exclude`, `include_groups`, `exclude_groups` | tissue selection, as in the other plot functions |
| `color_by` | `"group"` (one trace per tissue group), `"organ"` (one per organ) or `"value"` (with `values={id: value}`, e.g. organ doses) |
| `opacity` | one number, or `{name: opacity}` such as `{"skin": 0.12}` |
| `resolution` | simplification grid in cm (default 0.6 MRCP, 0.4 voxel/ORNL); smaller is finer and heavier |
| `view` | initial camera: `"front"`, `"back"`, `"left"`, `"right"`, `"top"` |

### How the surfaces are made

- **MRCP:** the boundary triangles of each tissue's tetrahedra.
- **Voxel and ORNL:** marching cubes (scikit-image) on a lightly smoothed mask.

Each surface is then simplified by vertex clustering on a `resolution` grid, which keeps a
full-body view responsive in the browser. Typical sizes are 0.2–0.5 million triangles, or
5–13 MB of HTML with `include_plotlyjs="cdn"`.

**Warning: ICRP phantoms**

An exported HTML file contains the phantom surfaces. For the ICRP 110 and 145 phantoms,
whose redistribution is not allowed, keep such files to yourself. The demo above uses the
ORNL phantom bundled with phitskit.

The static alternative is `plot_organ_3d`. Run it with
`%matplotlib widget` (ipympl) in Jupyter to make it rotatable too, though it is slower for
large surfaces.

(Page: https://rioagustian.github.io/phitskit/guide/phantoms/interactive)

## Organ dose with PHITS

phitskit closes the loop between Python and PHITS:

1. **Write** a PHITS input for a phantom: `write_mrcp_input`, `write_voxel_input` or `write_ornl_input`
2. **Run** PHITS: `run_phits`
3. **Read** the organ tally: `read_tdeposit_reg`
4. **Map** the result onto the anatomy: `plot_slice(..., color_by="value", values=dose)`

### 1. Writing inputs

All three writers support three modes:

| `mode` | PHITS | Tally |
|---|---|---|
| `"gshow"` | `icntl = 7` (geometry check, no transport) | `[T-Gshow]`, xz plane by default |
| `"3dshow"` | `icntl = 11` | `[T-3Dshow]` |
| `"dose"` | `icntl = 0` (transport) | `[T-Deposit] mesh = reg` organ doses |

The default source matches the PHITS ICRP samples: an isotropic 1 MeV photon point source at
y = −100 cm (100 cm in front of the phantom). Override any `[Source]` keyword with `source=`:

```python
src = {"proj": "neutron", "e0": 14.0}
inp = pk.write_mrcp_input("runs/MRCP-AM_n14.inp", "AM", mode="dose", source=src,
                          maxcas=100000, maxbch=20)
```

#### MRCP

```python
inp = pk.write_mrcp_input("runs/MRCP-AM_dose.inp", sex="AM", phantom=am,
                          mode="dose", maxcas=100000, maxbch=10, itetra=2)
```

- `[Material]` is `infl:` and the `[Cell]` block is copied from
  `MRCP-AM.cell` with `tfile=` made absolute, so the input runs from any folder.
- The bounding boxes (surfaces 10 and 20) are fitted to the mesh when `phantom=` is given.
  Without it, the box of the PHITS sample is used.
- `itetra=2` writes `Tetra.bin` on the first run. `itetra=1` reads it back. According to the PHITS
  MRCP README, loading from `.ele`/`.node` takes about 30 minutes and up to 10 GB of memory,
  while `Tetra.bin` loads in under 3 minutes.

#### Voxel

```python
inp = pk.write_voxel_input("runs/ICRP110-AM_dose.inp", sex="AM",
                           mode="dose", maxcas=100000, maxbch=10, ivoxel=2)
```

The input contains no copied ICRP data. It pulls the blocks from your PHITS sample by line
range with PHITS's `infl:{file}[n1-n2]`:

```text
[ Material ]
infl:{C:/phits/sample/icrp/voxel/male.inp}[26-710]
[ Cell ]
infl:{C:/phits/sample/icrp/voxel/male.inp}[748-889]
  901    0  -922 921 -924 923 -926 925  lat=1  u=901
        fill=0:253 0:126 0:221
  infl:{C:/phits/sample/icrp/voxel/male-lattice.inp}
  ...
[ Volume ]
infl:{C:/phits/sample/icrp/voxel/male.inp}[924-1066]
```

The line ranges are found by parsing the file, so they stay correct if PHITS updates the sample.
As in the PHITS sample, run once with `ivoxel=2` to write the binary lattice
(`ICRP110-AM-lattice.bin`), then use `ivoxel=1`. In dose mode the tally covers cells 1–141 in
Gy per source particle (`unit = 0`), using the volumes from `[Volume]`.

#### ORNL

```python
inp = pk.write_ornl_input("runs/ORNL-AMALE_dose.inp", "AMALE", mode="dose")
```

The phantom input's own `[Source]`, `[Material]`, `[Transform]`, `[Surface]`, `[Cell]` and
`[Volume]` are copied into it. The dose tally covers every organ cell. Run
the geometry audit first: PHITS uses the `[Volume]` entries for the
organ masses.

### 2. Running PHITS

```python
res = pk.run_phits(inp)              # blocks until PHITS finishes
print(res.returncode)
```

- **Windows:** uses `<PHITS>/workbench/task/win/run_phits_no_pause.ps1` when present, so the
  run does not stop at a "press any key" prompt; otherwise `bin/phits.bat`.
- **Linux / macOS:** `phits.sh` on the `PATH`, or `<PHITS>/bin/phits.sh`.
- The working folder is the input's folder (change it with `cwd=`). `PHITSPATH` is set for the
  child process. `timeout=` (seconds) limits the run time.

Long runs are better started outside Python (or in a background process). Read the results
when they finish.

### 3. Reading organ tallies

```python
tally = pk.read_tdeposit_reg("runs/MRCP-AM_dose_reg.out")  # {region: (value, rel_err)}
dose  = pk.values_from_tally(tally, max_rel_err=0.2)       # {organ_id: value}, noisy ones dropped
```

In every phantom type the region (cell) number equals the organ ID, so the result maps
straight onto the phantom.

### 4. Organ-dose maps

```python
fig, axs = plt.subplots(1, 2, figsize=(12, 9))
am.plot_slice("y", 0, ax=axs[0], color_by="value", values=dose, log=True,
              value_label="Absorbed dose (Gy/source)")
am.plot_projection("front", ax=axs[1], color_by="value", values=dose, log=True,
                   exclude_groups=["skin", "muscle", "adipose/RST"],
                   value_label="Absorbed dose (Gy/source)")
```

Dose colors use the jet color map by default; pass `cmap=` (for example `"viridis"`) to change it.

(figure: Organ dose map)

**Note: About the example figure**

The figure uses the tally that ships with the PHITS MRCP sample. That run has only 10 000
histories, so most organ doses carry relative errors above 50 %. It shows the workflow,
not converged dosimetry. To show every organ, the figure keeps all values (`max_rel_err=None`).

(Page: https://rioagustian.github.io/phitskit/guide/phantoms/organ-dose)

## Radiation therapy: overview

phitskit builds ready-to-run PHITS models of therapy beams. Each one is a single call that
writes the input, runs PHITS and reads the results.

-   **BNCT**

    ---

    (figure: R-0223 BSA)

    Accelerator-based beam shaping assemblies (BSA), the port neutron spectrum and the five
    IAEA free-beam criteria.

    `pk.simulate_bsa(pk.load_bsa("kansai"))`

(Page: https://rioagustian.github.io/phitskit/guide/therapy/)

## BNCT: overview

phitskit includes two accelerator-based beam shaping assemblies (BSA) for boron neutron capture
therapy. Both use 30 MeV protons on a beryllium target, and both share the same tools:
`write_bsa_input`, `simulate_bsa`, `bsa_result` with its port spectrum and the five IAEA free-beam
criteria, and two-step T-WWG weight windows.

| | Kansai BNCT Medical Center | R-0223 |
|---|---|---|
| Load | `pk.load_bsa("kansai")` | `pk.load_bsa("R-0223")` |
| Material names in `plot_3d` | `"Pb"`, `"Fe"`, `"Al"`, `"CaF2"`, `"polyethylene"`, ... | `"Al"`, `"LiF"`, `"PbF2"`, `"Pb"`, `"Bi"`, ... |
| Origin | clinical NeuCure (C-BENS type) system; dimensions estimated from IAEA CRCP-BOR-002 | Bayesian-optimized design; baseline layout from the literature |

(figure: Kansai BSA)

(figure: R-0223 BSA)

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                       # or "R-0223"
res = pk.simulate_bsa(bsa, histories=10_000_000)  # T-WWG step, then the main run
res.plot_spectrum()
res.criteria()
```

Both assemblies can also be explored in 3D: rotate, zoom and hide materials in the
interactive 3D BSA viewer (`bsa.plot_3d()`).

### Ready-made beams and neutron spectra

The neutrons and photons at the beam port of both BSAs are stored as dumps, downloaded on first
use, so the proton run is not needed: dump sources and neutron spectra.

```python
dump = pk.load_dump("kansai")                          # or "R-0223"
pk.plot_dump_spectra("kansai", "R-0223")      # both neutron spectra in one figure
```

### Organ doses in a patient phantom

The beam of either BSA (a dump of its exit, or its port spectrum) can irradiate any phantom
(MRCP, ICRP 110 voxel, ORNL): dosimetry in phantoms gives the boron, nitrogen,
hydrogen and photon dose of every organ and of a spherical tumor's GTV, CTV and PTV, with
RBE/CBE weighting and DVHs (`pk.simulate_bnct`, `pk.tumor_sphere`, `pk.bnct_protocol`).
Normal-tissue tolerance compares the organ doses with published limits (BNCT
trials, AAPM TG-101, QUANTEC, ICRP) and lists the organs over a limit and the effect to expect.

The whole workflow with R-0223, from the BSA to the dose report of a brain tumor, is in the notebook
[`06_BNCT_brain_tumor`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/06_BNCT_brain_tumor.ipynb).

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/)

## BNCT: Kansai BNCT Medical Center BSA

phitskit builds the beam shaping assembly (BSA) of the **Kansai BNCT Medical Center**, Osaka
Medical and Pharmaceutical University, as a ready-to-run PHITS model. The center uses the
Sumitomo Heavy Industries **NeuCure** system (C-BENS type): 30 MeV, 1 mA protons from the HM-30
cyclotron hit a beryllium target, and the fast neutrons are moderated by Pb, Fe, Al and CaF2 into
an epithermal beam with a peak near 27 keV.

(figure: Kansai BSA)

**Warning: Estimated geometry**

The manufacturer has not published the BSA drawings. phitskit uses every published number
(energy, current, target, layer order and materials, collimators, the position of the BSA
exit) and scales the remaining dimensions from the published drawing (IAEA CRCP-BOR-002,
Fig. X-1). Each dimension is labeled *published*, *inferred*, *estimated* or *assumed*:
see `bsa.dimensions()`. Compare the simulated port spectrum with the measured beam
(epithermal flux 1.2 × 10⁹ cm⁻² s⁻¹ at 1 mA) before using absolute values.

### Calibrated beam

The estimated geometry gives the measured epithermal flux (1.05 × 10⁹ cm⁻² s⁻¹ at 1 mA, measured
1.2 × 10⁹), but far more fast neutrons and photons than the real machine:

| Free beam at the port, 12 cm | Model | NeuCure | Ready-made dump (`pk.load_dump("kansai")`) |
|---|---|---|---|
| Fast-neutron kerma / epithermal flux | 4.2 × 10⁻¹² Gy cm² | 6.6 × 10⁻¹³ (IAEA 2023) | 6.6 × 10⁻¹³ |
| Gamma kerma / epithermal flux | 1.2 × 10⁻¹² Gy cm² | not published; IAEA limit 2 × 10⁻¹³ | 2.0 × 10⁻¹³ |

Thicker Fe, Al, CaF2 or Pb layers lower the fast-neutron kerma only together with the epithermal
flux (10 cm more Fe: half the fast-neutron kerma, two thirds of the flux), so the geometry is not
fitted. Instead the ready-made dump is **calibrated**: the weights of neutrons above 40 keV are
multiplied by 0.0251 and those of photons by 0.164, which brings the free beam to the values in
the last column.

The model beam also gives too many thermal neutrons in tissue. In water, with the 12 cm
collimator at 1 mA, Hu et al. (Radiat. Oncol. 16, 243, 2021, Fig. 3) measured a thermal-neutron
flux of 1.33 × 10⁹ cm⁻² s⁻¹ at 2 cm and 1.05 × 10⁹ at 4 cm; the model beam gives 2.5 × 10⁹ and
2.0 × 10⁹ (PHITS, water cylinder 30 cm across at the port). So, since 0.14.1, the weights of
neutrons below 40 keV are multiplied by 0.53, which brings the thermal flux in water to the
measurement. This matters most for absolute doses: the boron, nitrogen and photon doses in a
patient follow the thermal flux.

| Calibrated dump, 12 cm, 1 mA (PHITS 3.370) | Value | Reference |
|---|---|---|
| Thermal flux in water at 2 / 4 / 6 cm | 1.33 / 1.08 / 0.63 × 10⁹ cm⁻² s⁻¹ | 1.33 / 1.05 / 0.64 × 10⁹ (measured) |
| Epithermal flux in air | 0.56 × 10⁹ cm⁻² s⁻¹ | 1.2 × 10⁹ (published) |
| Fast-neutron kerma / epithermal flux | 7.4 × 10⁻¹³ Gy cm² | 6.6 × 10⁻¹³ (IAEA 2023) |
| Gamma kerma / epithermal flux | 3.8 × 10⁻¹³ Gy cm² | IAEA limit 2 × 10⁻¹³ |

The fast-neutron and photon factors were left as they are. Neutrons between 10 and 40 keV count
in the fast-neutron kerma and are now scaled by 0.53 too, so the fast-neutron kerma per
epithermal neutron stays close to the NeuCure figure; the gamma kerma per epithermal neutron is
now about twice the limit. The free-air epithermal flux is about half the published one. Both
say that the spectrum or angular spread of the model beam differs from the real one, which can't
be fixed without the real drawings. The calibration favors what sets the patient dose: the
thermal flux at depth.

`pk.load_dump("kansai", calibrated=False)` gives the dump of the model as it is, and
`dump.calibrate(pk.DUMP_CALIBRATION["bsa_kansai"])` applies the same factors to a dump of your
own (they were derived for the 12 cm collimator). `simulate_bsa` itself always gives the model's
beam.

### One call

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                 # or pk.kansai_bsa(collimator_diameter=12)
bsa.dimensions()                            # every dimension with its source
bsa.plot()                                  # section through the beam axis
bsa.plot_3d()                               # interactive 3D cut-away

res = pk.simulate_bsa(bsa, histories=10_000_000)   # weight windows, then the main run
print(res.summary())
res.criteria()                              # IAEA beam-quality criteria with errors and limits
res.plot_spectrum()                         # flux per lethargy at 1 mA
res.components                              # thermal / epithermal / fast / photon flux
```

`simulate_bsa` keeps each run in `phitskit_runs/bsa_kansai_<id>` and reloads it when the settings
are the same.

### Options

| Parameter | Default | Meaning |
|---|---|---|
| `collimator_diameter` | 12 | Aperture in cm. Kansai: 10, 12 or 15 |
| `collimator_extension` | 0 | Extension collimator length in cm (Kansai: 0, 5 or 10, with the 12 cm aperture). The beam port moves to `z = collimator_extension` |
| `beam_radius` | 8 | Radius of the uniform proton beam on the target (assumed) |
| `t_fe`, `t_caf2`, ... | see `dimensions()` | Any layer thickness or radius can be changed for design studies |

`write_bsa_input(path, bsa, ...)` writes the input without running it:

- `mode="gshow"` draws the geometry with `[T-Gshow]` (`icntl = 7`).
- `variance_reduction` chooses the variance reduction:
    - `"wwg"` reads a weight window from `wwg.out` (`infl:{wwg.out}` after `[Cell]`);
    - `"wwg-generate"` writes a `[T-WWG]` tally (xyz mesh over the assembly, all particles) that
      produces `wwg.out`;
    - `"importance"` uses fixed cell importances, splitting by 2 per layer from the Pb to the CaF2
      (1 to 16, not optimized);
    - `"none"` gives analog transport.
- `predefined_materials=True` uses the PHITS predefined material database (`@LEAD@`, `@CAF2@`,
  ..., PHITS 3.37 or later). `False` writes the same compositions element by element for older
  PHITS versions.

`simulate_bsa(..., variance_reduction="wwg")` (default) runs PHITS twice: a short
`"wwg-generate"` run (`wwg_histories`, default one tenth of `histories`) in
`wwg_generation/`, then the main run with the generated window. `variance_reduction="importance"`
or `"none"` makes a single run. Every input sets `negs = -1` (kerma approximation for photons and
electrons) and `igamma = 2`.

### Beam-quality criteria

`res.criteria(limits="iaea2023", k=2)` compares the free beam at the port with the five
IAEA criteria:

| Key | Quantity | IAEA 2023 (CRCP-BOR-002) | TECDOC-1223 |
|---|---|---|---|
| `phi_epi` | epithermal flux (0.5 eV–10 keV), 1/cm²/s at the nominal current | ≥ 5 × 10⁸ | ≥ 1 × 10⁹ |
| `th_epi` | thermal (< 0.5 eV) / epithermal flux | ≤ 0.05 | ≤ 0.05 |
| `J_phi` | epithermal current / flux | ≥ 0.7 | ≥ 0.7 |
| `Df_phi` | fast-neutron (> 10 keV) kerma dose / epithermal flux, Gy cm² | ≤ 7 × 10⁻¹³ | ≤ 2 × 10⁻¹³ |
| `Dg_phi` | gamma kerma dose / epithermal flux, Gy cm² | ≤ 2 × 10⁻¹³ | ≤ 2 × 10⁻¹³ |

Pass `limits="tecdoc1223"` or your own dict (same form as `pk.BEAM_LIMITS`). The relative error
of each ratio is `sqrt(rA² + rB²)`. The table gives the value, its relative error in %, the value moved
by `k` standard deviations towards failing (`adjusted`) and whether the value meets the limit
(`pass`; `"undetermined"` if the run counted nothing for it, so it needs more histories). If `adjusted` meets the limit too, statistics do not put the result in doubt. The table
and `res.summary()` show the symbols φ_epi, φ_th/φ_epi, J/φ, D_f/φ and D_γ/φ; the keys above are
those of `res.beam_quality()` and of a limits dict. `res.beam_quality()` returns the same five values as
`(value, rel_err)` pairs.

The current `J` is a `[T-Cross]` tally (`mesh = reg`, `output = current`) from the collimator
aperture into the air beyond the port, divided by the aperture area. The doses are track-length
kerma tallies in ICRU four-component soft tissue: the neutron kerma uses the multiplier
`(C m 1 -4)` and the photon kerma `(C m -5 -6)`, with
`C = 1.602177 × 10⁻¹⁰ × n × 10⁻²⁴` Gy per (MeV b) and `n` the **total** number of atoms per gram
of tissue (9.58 × 10²² /g, `C = 1.535 × 10⁻¹¹`; see `pk.kerma_constant`). Energy tallies extend to
40 MeV, so neutrons above 20 MeV from the 30 MeV p + Be reaction are counted.

### Geometry and coordinates

The beam travels along **+z**. `z = 0` is the exit face of the fixed collimator; the Be target's
front face is at `z = -68.65` cm. Every part is a coaxial cylinder or annulus, so the model is a
set of axial slabs split radially (`bsa.model().table()` lists every cell). Only `cz`, `pz` and
`so` surfaces are used and no cell uses the `#` operator. `bsa.model().csg_check()` evaluates the
written input with phitskit's own CSG engine and confirms that there are no gaps or overlaps.

| Slab | Thickness (cm) | Status |
|---|---|---|
| Be target, Ø 19 cm | 0.55 | published |
| cooling water | 0.5 | assumed |
| Pb | 13.0 | estimated |
| Fe | 11.5 | estimated |
| Al | 10.0 | estimated |
| CaF2 (Ø 48 cm, Al sleeve to Ø 52 cm) | 17.0 | estimated |
| Al | 5.0 | estimated |
| Cd | 0.1 | assumed |
| Pb gamma-ray shield | 3.0 | estimated |
| LiF-polyethylene collimator (50/50 by mass) | 8.0 | inferred |

A Pb reflector surrounds the moderator, and a polyethylene shield (outer radius 60 cm)
surrounds the reflector.

### Outputs

| File | Content |
|---|---|
| `run_port.out` | neutron and photon fluence spectra at the port, 1/cm²/source proton, averaged over the aperture in a 1 cm air disc |
| `run_groups.out` | thermal, epithermal and fast neutron fluence in the port disc |
| `run_current.out` | neutron current through the aperture in the same three groups |
| `run_dose_fast.out`, `run_dose_gamma.out` | fast-neutron and gamma kerma in tissue, Gy/source proton |
| `run_flux_xz.out` | neutron fluence map in the x-z plane (read with `pk.read_tally`) |
| `wwg.out` | weight window used by the main run (with `variance_reduction="wwg"`) |

Multiply by `pk.PROTONS_PER_MA` (6.24 × 10¹⁵ protons/s) for the flux at 1 mA; `bsa_result`
does it for you. `pk.read_beam_quantities(folder)` reads the four criterion tallies of any run
folder.

### Sources

- IAEA, *Advances in Boron Neutron Capture Therapy*, CRCP-BOR-002 (2023): Table 2, Table 27,
  Annex X (Kansai BNCT Medical Center, Table X-1 and Fig. X-1) and Annex XI (C-BENS, Fig. XI-2).
- H. Tanaka et al., Experimental verification of beam characteristics for cyclotron-based
  epithermal neutron source (C-BENS), Appl. Radiat. Isot. 69 (2011) 1642–1645.
- T. Mitsumoto et al., BNCT system using 30 MeV H⁻ cyclotron, Cyclotrons 2010, FRM2CCO04.
- N. Hu, H. Tanaka, K. Ono, Design of a filtration system to improve the dose distribution of an
  accelerator-based neutron capture therapy system, Med. Phys. 49 (2022) 6609–6621.

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/kansai)

## BNCT: R-0223 BSA

**R-0223** is a Bayesian-optimized beam shaping assembly (BSA). Its baseline layout, from Ardana &
Sardjono (2017), was optimized over nine dimensions with a
multi-fidelity Tree-structured Parzen Estimator search (Optuna, PHITS with weight windows)
against the five IAEA free-beam criteria. R-0223 is the best compromise design of that search.

(figure: R-0223 BSA)

30 MeV, 1 mA protons (uniform disc, 5 cm radius) hit a 0.5 cm Be target (6 cm radius) that sits
in the first Al moderator. Downstream are:

- a second Al moderator and a LiF fast-neutron filter, which share one cone that narrows from
  the moderator radius to the 5 cm aperture;
- a B4C thermal-neutron filter;
- a Pb gamma filter;
- a Bi aperture (10 cm diameter).

A PbF2 reflector and a Pb gamma shield surround the stack. The outside is vacuum.

### One call

```python
import phitskit as pk

bsa = pk.load_bsa("R-0223")                   # = pk.r_0223_bsa()
bsa.dimensions()                              # the nine design variables and the fixed parts
bsa.plot()
bsa.plot_3d()                                 # interactive 3D cut-away

res = pk.simulate_bsa(bsa, histories=10_000_000)   # T-WWG step, then the main run
print(res.summary())                          # includes the published R-0223 values
res.criteria()                                # the five IAEA criteria with errors and limits
```

Every tool for the Kansai BSA works the same way: `write_bsa_input`, `simulate_bsa`,
`bsa_result`, `criteria`, weight windows and `csg_check`
(see Kansai beam shaping assembly).

### Design variables

The parameters keep the names used in the optimization (`var_1` ... `var_9`, in cm):

| Variable | Part | R-0223 |
|---|---|---|
| `var_1` | moderator 1 (Al) thickness | 59.68 |
| `var_2` | moderator 2 (Al, tapered) thickness | 29.26 |
| `var_3` | fast-neutron filter (LiF, tapered) thickness | 7.478 |
| `var_4` | thermal-neutron filter (B4C) thickness | 0.1329 |
| `var_5` | gamma filter (Pb) thickness | 2.962 |
| `var_6` | moderator 1 radius | 24.15 |
| `var_7` | PbF2 reflector margin over `var_6` | 34.89 |
| `var_8` | Pb gamma shield radial thickness | 7.598 |
| `var_9` | Pb gamma shield axial thickness (aperture length) | 22.8 |

R-0223 is the only design phitskit offers. The R-0223 blueprint shows the size
of every component in dimensioned drawings, with a parts list.

`reflector_is_margin=True` (default) reads `var_7` as a radial margin, so the reflector radius
is `var_6 + var_7` (59.04 cm for R-0223). `False` uses `var_7` as the reflector radius itself.

### Geometry and coordinates

`z = 0` is the upstream face of the Be target, as in the original PHITS input. The beam port
(the exit of the Bi aperture) is at `z = var_1 + var_2 + var_3 + var_4 + var_5 + var_9`
(122.31 cm for R-0223). The proton beam line (Al pipe, 7.5 cm outer and 5 cm inner radius)
starts 35 cm upstream. The cone is a single one-sheet `kz` surface: apex
`z = (var_6 (var_1+var_2+var_3) - 5 var_1) / (var_6 - 5)` and `tan²θ = ((var_6 - 5)/(var_2 + var_3))²`.
For this, `bsa_segment` gained `r_out_hi` (a tapered outer boundary), and `bsa_model` gained
`surroundings="void"`. `csg_check()` finds no gaps or overlaps for R-0223 with
either reading of `var_7`.

| Material | Density (g/cm³) | Composition |
|---|---|---|
| Al | 2.6989 | Al |
| Be | 1.848 | Be |
| LiF | 2.635 | natural Li, F |
| B4C | 2.52 | natural B, C |
| Pb | 11.35 | Pb |
| PbF2 | 7.55 | PbF2 |
| Bi | 9.78 | Bi |

### Differences from the original optimization input

- **Exit plane.** The original input scores in a 0.1 cm void phantom behind the aperture.
  phitskit scores in its standard 1 cm port disc in the vacuum beyond the port, with the same
  aperture radius.
- **Energy range.** The tallies reach 40 MeV, not 20 MeV, so neutrons above 20 MeV are
  included.
- **Kerma constant.** The fast-neutron kerma uses `C = 1.535e-11`, from the total atoms per
  gram of tissue (`pk.kerma_constant`). The optimization used `C = 9.668e-12`, so phitskit's
  fast dose is expected to be about 1.59 times higher.
- **Proton source.** The source sits 0.5 cm inside the beam line, not on its first plane.

The published R-0223 values (10⁸ histories) are:

| φepi (cm⁻² s⁻¹) | φth/φepi | J/φ | Df/φ (Gy cm²) | Dγ/φ (Gy cm²) |
|---|---|---|---|---|
| 7.03 × 10⁸ | 0.0307 | 0.671 | 4.93 × 10⁻¹³ | 3.97 × 10⁻¹⁴ |

### Sources

- Baseline layout: I. M. Ardana, Y. Sardjono, Optimization of a neutron beam shaping assembly design for BNCT and
  its dosimetry simulation based on MCNPX, Tri Dasa Mega 19(3) (2017) 121.
- R-0223: Bayesian optimization of beam shaping assembly design for boron neutron capture therapy
  (manuscript and supplement: design variables in Table S1, results in Table S2).

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/r-0223)

## R-0223 blueprint

This page gives the size of every component of the
R-0223 BSA, so that others can
rebuild it in any Monte Carlo code or adapt it to their own beam.

Download the blueprint (PDF, A3, 5 sheets)
Download the parts list (CSV)

All sizes are in cm. All parts are concentric with the beam axis. The beam travels along +z, and
`z = 0` is the upstream face of the Be target.

**Warning: This is the simulation geometry, not a construction drawing**

Target cooling, the vacuum window, joints, gaps, supports and alloy grades are not in the
model. The sizes are the optimizer's output; no tolerance study has been made. A builder must
design these items and simulate the result again.

### Sheets

Select a sheet to enlarge it. Blue values are the design variables `var_1` to `var_9`, black
values are fixed sizes of the study's PHITS input, and gray values in parentheses are calculated
from the others.

#### Sheet 1: general assembly

(figure: General assembly of R-0223 with overall sizes, in section and seen from the beam port)

#### Sheet 2: moderators, filters and aperture

(figure: Detail of the moderator cone, the filters and the aperture of R-0223)

#### Sheet 3: target and filter stack

(figure: Details of the target and of the filter stack of R-0223)

#### Sheet 4: component drawings

(figure: Each of the 12 parts of R-0223 with its sizes)

#### Sheet 5: parts list, materials and notes

(figure: Parts list, materials and notes of the R-0223 blueprint)

### Parts list

| Part | Outer Ø | Inner Ø | Length | z | Mass (kg) |
|---|---|---|---|---|---|
| 1. Proton beam pipe, Al | 15 | 10 | 35 | -35 to 0 | 9.274 |
| 2. Target, Be | 12 | solid | 0.5 | 0 to 0.5 | 0.105 |
| 3. Moderator 1, Al | 48.3 | pocket 12 | 59.68 | 0 to 59.68 | 295 |
| 4. Moderator 2 (cone), Al | 48.3 to 17.7959 | solid | 29.26 | 59.68 to 88.94 | 72.5 |
| 5. Fast-neutron filter (cone), LiF | 17.7959 to 10 | solid | 7.478 | 88.94 to 96.418 | 3.068 |
| 6. Thermal-neutron filter, B4C | 10 | solid | 0.1329 | 96.418 to 96.5509 | 0.026 |
| 7. Gamma filter, Pb | 10 | solid | 2.962 | 96.5509 to 99.5129 | 2.640 |
| 8. Reflector, PbF2 | 118.08 | stepped (sheet 4) | 126.9149 | -27.402 to 99.5129 | 9,417 |
| 9. Gamma shield, sleeve, Pb | 133.276 | 118.08 | 126.9149 | -27.402 to 99.5129 | 4,321 |
| 10. Gamma shield, rear plate, Pb | 133.276 | 15 | 7.598 | -35 to -27.402 | 1,188 |
| 11. Gamma shield, front plate, Pb | 133.276 | 11 | 22.8 | 99.5129 to 122.3129 | 3,586 |
| 12. Beam aperture tube, Bi | 11 | 10 | 22.8 | 99.5129 to 122.3129 | 3.678 |

- Parts 4 and 5 share one straight cone: 24.15 cm radius at `z = 59.68`, 5 cm radius at
  `z = 96.418`, half angle 27.531°.
- `var_7` is a radial margin over `var_6`: the reflector radius is 24.15 + 34.89 = 59.04 cm.
- Parts 9, 10 and 11 are one lead region in the simulation. The split is a drawing choice.
- Masses are calculated from the volumes and the densities of the model.
  Li and B are natural, not enriched.

### Make it your own

Change any size and check the new geometry before the PHITS run:

```python
import phitskit as pk

bsa = pk.r_0223_bsa(var_1=55.0, var_6=22.0, target_radius=7.0)   # the rest stays R-0223
bsa.model().csg_check()                       # gaps and overlaps must be 0
bsa.model().table()                           # every cell with its sizes
pk.write_bsa_input("my_bsa.inp", bsa)         # the PHITS input
res = pk.simulate_bsa(bsa)                    # needs PHITS
res.criteria()
```

To check a rebuilt R-0223, compare its beam with the
published values, and note
the different kerma constant described there.

The sheets are drawn from the phitskit model by
[`tools/bsa_blueprint.py`](https://github.com/rioAgustian/phitskit/blob/main/tools/bsa_blueprint.py).

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/r-0223-blueprint)

## Interactive 3D BSA

`bsa.plot_3d()` turns a beam shaping assembly into a 3D model you can handle with the mouse, in
Jupyter or in a stand-alone HTML page. The assembly is coaxial, so phitskit turns every cell
boundary of the PHITS model about the beam axis and removes a wedge so that the moderator,
filters and collimator are visible inside.

| Action | Mouse |
|---|---|
| Rotate | drag with the left button |
| Zoom | scroll wheel |
| Pan | drag with the right button |
| Hide or show a material | click its name in the legend (double-click: show only that one) |
| Identify a part | hover over the surface (material, density and the parts made of it) |

The red line is the proton beam and the dashed red circle is the beam port.

**Kansai BNCT Medical Center**

Open in a new tab. The polyethylene shield is
drawn at 35 % opacity.

**R-0223**

Open in a new tab

### Usage

```python
pip install "phitskit[interactive]"
```

```python
import phitskit as pk

bsa = pk.load_bsa("kansai")                       # or "R-0223"
fig = bsa.plot_3d(opacity={"polyethylene": 0.35})
fig.show()                                        # in Jupyter
fig.write_html("kansai_bsa_3d.html", include_plotlyjs="cdn")   # stand-alone page, ~0.4 MB
```

Changed parameters are drawn as they are, so a design variant can be checked by eye before it
is simulated:

```python
pk.load_bsa("kansai", collimator_diameter=15, t_caf2=20).plot_3d(cutaway=180, view="side")
pk.load_bsa("R-0223").plot_3d(exclude=["Pb", "void", "air"])   # without the Pb shield
```

| Argument | Meaning |
|---|---|
| `cutaway` | opening in degrees of the removed wedge (default 90; 0 is the closed assembly, 180 a half section) |
| `cut_angle` | direction of the middle of the removed wedge, in degrees from +x towards +y (default 135, facing the camera) |
| `exclude` | material keys not drawn (default `("air", "void")`); the names are in the `key` column of `bsa.materials()`: `"Pb"`, `"Al"`, `"PbF2"`, `"polyethylene"`, ... |
| `opacity` | one number, or `{material: opacity}` such as `{"Pb": 0.35, "polyethylene": 0.3}` |
| `n_phi` | segments of a full turn (default 96) |
| `beam` | draw the proton beam and the beam port (default `True`) |
| `view` | initial camera: `"iso"`, `"side"`, `"top"` or `"port"` (looking into the port) |

The axes are the PHITS axes of the model, with the beam (+z) drawn horizontally. The same view is
available for any custom coaxial assembly through `bsa_model.plot_3d()` or `pk.plot_bsa_3d(model)`,
and the meshes themselves through `pk.bsa_meshes(bsa)`. The flat section from `bsa.plot()`
remains the reference drawing with exact dimensions.

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/interactive)

## Dump sources and neutron spectra

A dump (phase-space file) holds every neutron and photon that leaves the exit face of a BSA. The
slow part, 30 MeV protons through the target and the moderator, has already been run, so a dose
calculation in a phantom starts at the beam port and takes minutes.

phitskit has a ready-made dump for each BSA. The files are not in the package: `load_dump`
downloads the one you ask for the first time and keeps it, with its checksum verified.

| `pk.load_dump(...)` | Download | Source protons | Particles | Relative error at the aperture: epithermal flux / fast-neutron dose / photon dose |
|---|---|---|---|---|
| `"kansai"` | 119 MB | 7.5 million | 8.1 million | 0.34 % / 0.83 % / 0.99 % |
| `"R-0223"` | 275 MB | 9.0 million | 12.5 million | 0.33 % / 1.55 % / 3.00 % |

```python
import phitskit as pk

dump = pk.load_dump("kansai")
print(dump.summary())                   # thermal, epithermal, fast and photon flux with errors
```

The cache is `%LOCALAPPDATA%\phitskit\dumps` on Windows and `~/.cache/phitskit/dumps` elsewhere.
To use a file you already have, give its path (`pk.load_dump("kansai", path="D:/dumps")`) or set
`PHITSKIT_DUMPS` to its folder.

The Kansai dump is **calibrated** when loaded: its fast neutrons (above 40 keV) and photons are
scaled to the published NeuCure beam quality, because the estimated Kansai geometry lets through
about 6 times too many, and its slower neutrons to the thermal flux measured in water (see
Kansai: calibrated beam).
`pk.load_dump("kansai", calibrated=False)` gives the modeled beam. The R-0223 dump is
used as it is.

**Note: What the errors mean**

They are statistical errors only. The BSA models themselves carry their own assumptions: see
Kansai and R-0223. Particles that leave through
the side of the assembly are not stored.

### Neutron spectrum

```python
dump.plot_spectrum()                                   # one BSA
pk.plot_dump_spectra("kansai", "R-0223")      # both in one figure
```

(figure: Neutron spectra at the beam port of both BSAs)

The dotted lines are the limits of the thermal, epithermal and fast ranges (0.5 eV and 10 keV).
The flux is the mean over the beam aperture at the beam current of each BSA. Neutrons are blue and
photons red. The legend says only "neutron" and "photon" for one dump; with several, it names the
dump too, and each dump has its own line style and shade.

| Option | Effect |
|---|---|
| `lethargy=False` | flux per MeV instead of per unit lethargy |
| `normalize=True` | divide by the total flux, to compare shapes |
| `per_mA=False` | per source proton |
| `photon=True` | add the photon spectrum (red) |
| `title=False` | no title (or `title="your text"`) |
| `radius=2` | mean over a disc of 2 cm instead of the aperture |
| `bins_per_decade=20` | finer bins (default 10) |
| `ax=ax` | draw in your own matplotlib axes |

The numbers behind the figure, with the statistical error of each bin:

```python
sp = dump.spectrum()                    # or dump.spectrum(edges=[...]) with your own bins in MeV
sp.to_dataframe().to_csv("kansai_spectrum.csv")
sp.e_lo, sp.e_hi, sp.flux, sp.err       # flux in 1/cm² per source proton
dump.flux(0.5e-6, 10e-3)                # epithermal flux and its relative error
```

The default bins add up exactly to the thermal, epithermal and fast flux of `dump.flux`. Bins
below about 10⁻⁸ MeV hold few neutrons and are noisy.

### Dose in a tissue cylinder

```python
res = pk.simulate_dump(dump, pk.tissue_cylinder(radius=10, length=20), threads=8)
res.plot()
res.to_dataframe()
```

`threads` are OpenMP threads of PHITS (default: all logical cores but two). A dump holds a fixed
number of source protons, so the whole dump is run by default; `histories=100_000` runs only the
particles of the first 100,000 protons, for a quick test with larger errors. The doses are track-length kerma (`[T-Track]` fluence
times the kerma factor), so every particle that crosses a depth bin counts.

#### Weight windows in the phantom (optional)

Few fast neutrons reach depth, so the fast-neutron dose there is the noisiest component.
`variance_reduction="wwg"` makes PHITS `[Weight Window]` for the phantom by itself:

```python
res = pk.simulate_dump(dump, pk.tissue_cylinder(), threads=8, variance_reduction="wwg")
```

1. A short run with `[T-WWG]` on the first tenth of the dump writes the first windows.
2. A second short run uses them and writes better ones.
3. The full run reads the result as `[Weight Window]`.

You set nothing by hand. The windows split neutrons above 10 keV only.

Relative error of the dose on the axis of a 10 cm radius, 20 cm long tissue cylinder, whole dump,
median over the depth range (18 threads of a laptop, PHITS 3.370):

| | Kansai, off | Kansai, `"wwg"` | R-0223, off | R-0223, `"wwg"` |
|---|---|---|---|---|
| Fast neutrons, 10 to 15 cm | 10.1 % | 7.0 % | 34.6 % | 16.4 % |
| Fast neutrons, 15 to 20 cm | 13.1 % | 8.0 % | 38.0 % | 18.9 % |
| Boron, 0 to 5 cm | 1.1 % | 1.3 % | 0.9 % | 3.1 % |
| Photons, 0 to 5 cm | 2.2 % | 2.3 % | 1.7 % | 3.1 % |
| PHITS time, windows included | 276 s | 348 s | 548 s | 477 s |

The doses with and without windows agree within their statistics. The windows are off by default
because the boron, thermal-neutron and photon doses, most of the dose in BNCT, get noisier. Use
them when you need the fast-neutron dose at depth.

### Dose in a patient phantom

The dump is also the beam of `pk.simulate_bnct`:

```python
ph = pk.load_mrcp("AM")
pos = pk.aim_beam(ph, "brain", "-z", gap=2.0)
res = pk.simulate_bnct(dump, ph, position=pos, direction="-z")
```

For your own PHITS input, `dump.source(path, position=..., direction=...)` writes the PHITS files
and returns the lines of the `[Source]` section. The dump is restarted with `s-type = 17` and
`idmpmode = 1`, which keeps all particles of one proton in one history, so the errors reported by
PHITS are correct and tallies are per source proton. `multiply=` uses each particle several times;
this lowers the noise of the transport in the phantom, not the uncertainty of the dump.

**Note: Leakage around the port**

The dump holds everything that leaves the exit face, not only the port. The modeled Kansai
assembly leaks photons around it: 30 to 45 cm from the axis their current is about twice that
at the port, and it gives the chest a photon dose comparable to the head's when the beam is on
the brain. `dump.select(rmax=dump.port_radius)` keeps the beam through the port only, to see
how much of a dose comes from leakage.
These figures are for the modeled beam (`calibrated=False`); the calibration multiplies all
photons of the Kansai dump, leakage included, by 0.164.

### Make your own dump

```python
res = pk.simulate_bsa(pk.load_bsa("kansai", collimator_diameter=10), dump=True, threads=8)
res.read_dump().save("my_kansai_10cm.npz")
dump = pk.beam_dump.load("my_kansai_10cm.npz")
```

Runs with different `seed` can be joined with `pk.beam_dump.merge([...])`.

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/dumps)

## BNCT dosimetry in phantoms

`pk.simulate_bnct` puts the beam of either BSA (Kansai or R-0223) on
any phitskit phantom and scores the mean absorbed dose of every organ, split into the BNCT dose
components. A spherical tumor with adjustable center, GTV size and CTV and PTV margins adds
target doses and dose-volume histograms. RBE and CBE weighting is applied afterwards. By default
the transport has the real 10B concentrations of `protocol`; with `boron_method="scaled"` one
PHITS run serves any concentration, at the cost of an overestimated dose (see
scaled or explicit boron). The example tables on this page come from
scaled runs.

The beam is best given as a ready-made dump of the BSA, `pk.load_dump("kansai")` or
`pk.load_dump("R-0223")`: see dump sources and neutron spectra for the
files, their neutron spectra and their statistical errors. The example below
was run with PHITS 3.370.

**Warning: Check before clinical-style use**

The inputs follow the PHITS BNCT recommendation (2025) and have been run with PHITS in the
ORNL phantom. The BSA models carry their own assumptions, and the numbers here have not been
compared with published patient doses.

### Choices

| | Options |
|---|---|
| Phantom | MRCP (ICRP 145) `pk.load_mrcp("AM" / "AF")`, ICRP 110 voxel `pk.load_voxel("AM" / "AF")`, ORNL stylized `pk.load_ornl("NEWB" ... "AMALE")` |
| BSA | `pk.load_bsa("kansai")`, `pk.load_bsa("R-0223")`, or a dump of either |
| Tumor | `pk.tumor_sphere(center, gtv_radius, ctv_margin, ptv_margin)`, or `tumor_sphere.at(phantom, "brain", ...)` |
| Protocol | `pk.bnct_protocol(...)`: boron, ratios, CBE and RBE (all adjustable) |

### In one call

```python
import phitskit as pk

ph = pk.load_mrcp("AF")                  # or pk.load_voxel("AM"), pk.load_ornl("AFEMALE") ...
beam = pk.load_dump("R-0223")   # or "kansai"; downloaded once, then cached

tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
res = pk.simulate_bnct(beam, ph, direction="-z", tumor=tum)  # from the top of the head, 2 cm gap

proto = pk.bnct_protocol()                 # 25 ppm blood, tumor/blood 3.5, CBE/RBE defaults
res.target_table(proto)                   # GTV, CTV, PTV: mean, min, max, D98 ... D2
t = res.prescription_time(20.0, proto, "GTV", "D90")   # minutes for GTV D90 = 20 Gy-Eq
res.table(proto, minutes=t)               # organ doses for that irradiation
res.plot_dvh(proto, minutes=t)
res.plot_map("weighted", proto, tumor=True)          # GTV/CTV/PTV outlined
```

`tumor_sphere.at` works in every phantom. Add `offset=(x, y, z)` in cm to move the tumor away from
the center of the organ: +x is the phantom's left, +y its back and +z its head. To give the
`center` yourself, look up the coordinate range first with `print(ph)`: it differs between
phantoms, and z = 0 is near the middle of the body, not at the feet. If the beam axis misses the
body, the error message shows the target point and this range.

A lateral beam at the brain (`direction="+x"` or `"-x"`) is refused in the adult phantoms, because
the BSA would cut into the shoulder. Raise the beam instead, for example `angle=270, tilt=30`
(from the phantom's right) or `angle=90, tilt=30` (from its left), and
preview the set-up.

Without a tumor, give the beam port `position` (for example from `pk.aim_beam(ph, "brain",
"-z", gap=2.0)`). `pk.simulate_bnct_mrcp(beam, "AM", ...)` does the same for an MRCP phantom
without loading its mesh.

#### Run length and CPU threads

```python
res = pk.simulate_bnct(beam, ph, direction="-z", tumor=tum, histories=500_000, threads=8)
```

- `histories`: with a dump, the whole dump is run by default (`beam.histories` source protons,
  9 million for `"R-0223"`). A smaller number runs only the particles of the first
  `histories` protons, in whole batches (fewer than one batch is taken exactly), for quick
  tests. The doses stay correctly scaled, since they are per source proton; only the statistical
  errors grow. With a spectrum beam, `histories` is the number of source neutrons and photons
  (default 1,000,000). Short runs are split into at least 10 batches where possible, so the
  progress bar advances during the run.
- `threads`: OpenMP threads of PHITS (`$OMP`). The default is every logical core but two
  (`pk.default_threads()`, at least 1), so the computer stays usable during a run. 0 uses every
  core and 1 is a single thread. The `PHITSKIT_THREADS` environment variable changes the default
  for every run (e.g. `PHITSKIT_THREADS=4` on a shared office computer). It does not change the settings, so a finished run is reused whatever `threads` is.
  `pk.simulate_dump` and `pk.simulate_bsa` take
  `threads` too.
- `reproducible`: with a dump on several threads, PHITS by default hands every thread its
  histories from one copy of the dump in memory (`idmpomp = 0`), and the threads mostly wait.
  phitskit therefore sets `idmpomp = 1` (`reproducible=False`, the default) when `threads` is not
  1. Repeated runs then differ within their statistical errors. `reproducible=True` gives the
  same numbers whatever the thread count, but extra threads then gain little.

#### Speed

Measured with PHITS 3.370 on a 14-core laptop (ORNL adult male, R-0223 dump,
angle 60, tilt 20, brain tumor, 500,000 source protons):

| Settings | PHITS time | Results |
|---|---|---|
| `threads=1` | 126 s | reference |
| `threads=0, reproducible=True` | 95 s | identical to `threads=1` |
| `threads=8` | 31 s | same within statistical errors |
| `threads=0` | 22 s | same within statistical errors |
| `threads=1, outfield_keep=0.1` | 41 s | means within ~1 %, errors twice as large, tumor DVH noisy |
| `threads=1, outfield_keep=0.1, outfield_radius=20` | 69 s | tumor means within ~3 %, D98 still noisier |

- All cores but two is the default; `threads=0` takes every core.
- `outfield_keep` (with `outfield_radius`) plays Russian roulette with the dump particles that
  leave the BSA face outside the aperture: 96 % of the `"R-0223"` particles. The
  expected doses do not change, but their errors grow, and the tumor DVH (D98, D2) needs the
  particles just outside the aperture. Use it for quick scans of organ means, not for final DVHs.
- A dump is written once into `phitskit_runs/_dumps/` and shared by every run that uses it.
- The dose map and tumor tallies cost about 10 % of the run time.

### The tumor: GTV, CTV and PTV

| Volume | Radius | Meaning |
|---|---|---|
| GTV | `gtv_radius` | gross tumor volume |
| CTV | `gtv_radius + ctv_margin` | GTV plus microscopic spread |
| PTV | `gtv_radius + ctv_margin + ptv_margin` | CTV plus set-up and motion margin |

Defaults: GTV radius 1.5 cm, CTV margin 0.5 cm and PTV margin 0.3 cm. Every value can be set:

```python
tum = pk.tumor_sphere((0.0, 0.0, 78.0), gtv_radius=2.5, ctv_margin=1.0, ptv_margin=0.5)
tum = pk.tumor_sphere.at(ph, "thyroid", gtv_radius=1.5, offset=(0.0, 0.5, 0.0))
tum.radii, tum.volumes                  # cm and cm3
```

The sphere is a scoring volume, as on a planning CT: the phantom's tissues stay as they are, and
PHITS scores a fine dose mesh (0.25 cm bins by default, `tumor_resolution`) around the PTV.
Each bin counts by the part of it inside each volume. The tumor boron concentration
(`tumor_to_blood x blood_ppm`) and `cbe_tumor` apply to the GTV, CTV and PTV. Mesh bins
outside the body are left out, and `target_table` reports the part of each volume that lies in
the body (`in_body`), so keep the PTV inside the body.

### Head, neck and brain examples

```python
import phitskit as pk

ph = pk.load_mrcp("AM")                           # any phantom
bsa = pk.load_dump("kansai")                      # either BSA
proto = pk.bnct_protocol()

# Brain tumor, from the right, raised 30 degrees to clear the shoulder
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
brain = pk.simulate_bnct(bsa, ph, angle=270, tilt=30, tumor=tum)
t = brain.prescription_time(20.0, proto, "GTV", "D90")
brain.table(proto, minutes=t).head(10)              # check the skin and normal brain doses
brain.plot_organs(proto, organs=["brain", "skin", "eye", "lens", "spinal_cord"], minutes=t)

# Head and neck (salivary gland tumor), from behind and above to clear the shoulder
tum = pk.tumor_sphere.at(ph, "salivary_glands_left", gtv_radius=1.5, ctv_margin=0.5, ptv_margin=0.3)
hn = pk.simulate_bnct(bsa, ph, angle=180, tilt=60, tumor=tum)
t = min(hn.prescription_time(20.0, proto, "GTV", "D90"),
        hn.treatment_time(limit=12.0, organ="mucosa", protocol=proto))   # mucosa constraint
hn.target_table(proto, minutes=t)
hn.plot_dvh(proto, minutes=t)
```

Organ names are those of each phantom in the phitskit naming convention; `ph.find("salivary")`
lists matching organs. Mean organ doses understate peak doses, so check small organs (lens,
mucosa) and the dose map as well.

### Example: brain tumor in the ORNL adult male

Both BSAs, the whole dump of each, a brain tumor with the default protocol. The beam comes from
above the side of the head (`angle=60, tilt=20`, 0.9 cm between the BSA and the skin); a lateral
beam (`direction="+x"`) is refused because the BSA would cut into the shoulder (see
the collision check). The irradiation time is set so that 90 % of
the GTV gets 20 Gy-Eq (GTV D90), at 1 mA. The Kansai beam is the calibrated one of phitskit
0.14.1 (see Kansai: calibrated beam).

```python
import phitskit as pk

ph = pk.load_ornl("AMALE")
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
proto = pk.bnct_protocol()
for name in ("kansai", "R-0223"):
    res = pk.simulate_bnct(pk.load_dump(name), ph, angle=60, tilt=20, tumor=tum,
                           boron_method="scaled")
    t = res.prescription_time(20.0, proto, "GTV", "D90")
    print(name, t, res.target_table(proto, minutes=t))
```

| | Kansai | R-0223 |
|---|---|---|
| Time for GTV D90 = 20 Gy-Eq at 1 mA | 83.0 min | 35.0 min |
| GTV mean / D98 | 29.5 / 16.5 Gy-Eq | 27.4 / 17.8 Gy-Eq |
| PTV mean / D98 | 29.6 / 11.4 Gy-Eq | 28.2 / 13.2 Gy-Eq |
| GTV boron / hydrogen / photon dose | 7.0 / 0.09 / 2.0 Gy | 6.6 / 0.08 / 1.5 Gy |
| Normal brain, mean | 5.1 Gy-Eq | 4.8 Gy-Eq |
| Skin, mean | 0.8 Gy-Eq | 1.0 Gy-Eq |
| Facial skeleton, mean | 6.7 Gy-Eq | 6.9 Gy-Eq |
| Right lung, mean | 0.5 Gy-Eq | 0.6 Gy-Eq |
| PHITS time (18 threads) | 5 min | 8 min |

The statistical errors of these values are below 1 %. With the calibrated Kansai beam the two
BSAs give similar doses for the same tumor dose, and the R-0223 beam is more than
twice as fast. The Kansai time follows from its thermal flux, calibrated to the measurement in
water at 1 mA. (With the uncalibrated Kansai model of phitskit 0.13 and earlier, the Kansai beam
looked faster and gave the normal brain twice the dose; both came from its excess fast neutrons
and thermal flux.)

(figure: Weighted dose rate through the beam axis, as if tumor were at every point)

(figure: Dose-volume histograms of the GTV, CTV and PTV)

(figure: Weighted dose of the organs with the highest dose)

Things to know when reading these results:

- Organs outside the head (clavicles, thymus, lungs) still get up to a few Gy-Eq with the
  R-0223 beam. The dump holds everything that leaves the exit face of the BSA,
  including what leaks around the port. See
  leakage around the port.
- The facial skeleton and skull doses are less reliable: in this phantom the volumes PHITS uses
  for them differ from the geometry by up to 60 % (`ph.volume_check()`), and the organ dose is
  energy divided by that volume.
- Mean organ doses hide peaks. Use the dose map, and the DVH for the tumor.

### Example: brain tumor in the MRCP adult male

The same tumor, protocol, beam angle and prescription in the ICRP 145 mesh phantom MRCP-AM,
with the whole dump of each BSA (0.4 cm between the BSA and the skin).

```python
ph = pk.load_mrcp("AM")
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
for name in ("kansai", "R-0223"):
    res = pk.simulate_bnct(pk.load_dump(name), ph, angle=60, tilt=20, tumor=tum,
                           boron_method="scaled")
    t = res.prescription_time(20.0, proto, "GTV", "D90")
    print(name, t, res.target_table(proto, minutes=t))
```

| | Kansai | R-0223 |
|---|---|---|
| Time for GTV D90 = 20 Gy-Eq at 1 mA | 73.8 min | 35.1 min |
| GTV mean / D98 | 31.6 / 16.5 Gy-Eq | 29.6 / 17.3 Gy-Eq |
| PTV mean / D98 | 32.5 / 10.2 Gy-Eq | 31.3 / 11.9 Gy-Eq |
| GTV boron / hydrogen / photon dose | 7.5 / 0.09 / 2.1 Gy | 7.1 / 0.07 / 1.8 Gy |
| Normal brain, mean | 5.5 Gy-Eq | 5.6 Gy-Eq |
| Scalp (skin of the head), mean | 3.6 Gy-Eq | 4.8 Gy-Eq |
| Left eye lens (sensitive part), mean | 5.0 Gy-Eq | 6.2 Gy-Eq |
| Oral mucosa (mouth floor), mean | 7.3 Gy-Eq | 13.3 Gy-Eq |
| PHITS time (18 threads) | 49 min | 79 min |

The statistical errors are below 1 % for the targets and the brain, and up to 5 % for the small
eye structures. As in the ORNL phantom, the two beams give similar brain doses. The detailed
phantom shows organs the ORNL phantom does not have: the oral mucosa and the eye are among the
highest normal-tissue doses, and the oral mucosa gets about twice as much with the
R-0223 beam (its boron dose). Check these organs with `res.tolerance_check(proto)`.

(figure: Weighted dose rate in the MRCP-AM head, through the beam axis)

(figure: Dose-volume histograms of the GTV, CTV and PTV in MRCP-AM)

(figure: Weighted dose of the organs with the highest dose in MRCP-AM)

PHITS loads the MRCP mesh in about a minute (phitskit 0.10.7 and later). The ICRP 110 voxel
phantoms do not run on PHITS 3.370 yet.

### Weight windows

`pk.simulate_bnct` runs without variance reduction. The automatic `[T-WWG]` weight windows of
`pk.simulate_dump` (tissue cylinder only) halve the error of the fast-neutron dose at depth but
make the boron and photon doses noisier: see the
measured errors.

### The beam

| `beam=` | What is used | When |
|---|---|---|
| a dump (`pk.load_dump("kansai")`, any `pk.beam_dump`, or a saved `.npz`; see dump sources) | every neutron and photon leaving the BSA, restarted with `s-type = 17` | the accurate option; tallies are per source proton |
| a `bsa_result` (from `pk.simulate_bsa`) | the port neutron and photon spectra as a parallel disc beam of the aperture radius | set-up, relative comparisons |
| a BSA model (`pk.load_bsa(...)`) | `pk.simulate_bsa` first (cached), then its spectra as above | same as the row above |
| `pk.neutron_beam(energy=..., radius=...)` or `pk.neutron_beam(spectrum=(edges, weights), radius=...)` | an idealized parallel disc of monoenergetic neutrons or of a given spectrum, no BSA | benchmarks against published studies; tallies are per source neutron |

Any object with a `source(path, position=, direction=)` method that writes the PHITS dump files
and returns the `[Source]` lines works as a dump, so dumps made on another computer plug in
directly. Both BSAs work the same way. The parallel beam ignores the beam divergence (`J/phi` is about 0.7 to 0.8, not 1)
and neutrons scattered back by the collimator, so it overestimates the dose at depth.

Benchmark papers often irradiate a head with an idealized beam and tabulate doses per source
neutron. `pk.neutron_beam` reproduces such a beam, and `res.per_source(organ, protocol)` gives the
components in the same unit:

```python
beam = pk.neutron_beam(energy=1e-2, radius=10.5)        # 10 keV neutrons, 21 cm disc
res = pk.simulate_bnct(beam, pk.load_ornl("AMALE"), tumor=tumor, tilt=90)
res.per_source("brain", pk.bnct_protocol(blood_ppm=15))  # Gy per source neutron
```

`intensity=` (neutrons per second, default 1e9) only sets the rates of `res.table()`; runs that
differ only in intensity are the same cached run. The repository's
`validation/brain_bnct/campaign.py` uses it to reproduce published brain BNCT studies.

`position` is the center of the beam port in phantom coordinates and `direction` the beam
direction (`"+x"` ... `"-z"`, or a vector), or use `angle` and `tilt` (beam angle). `pk.aim_beam` finds a position so that the beam axis
passes through an organ (its volume-weighted centroid) or a point, with an air gap to the skin.
The phantom is in vacuum, as in the PHITS phantom samples.

### Beam angle

Instead of `direction`, give the beam `angle` (and, for a non-coplanar beam, `tilt`) in degrees.
Every phitskit phantom uses the ICRP axes: +x towards the phantom's left, +y towards its back
and +z towards the head.

| `angle=` | The beam comes from | It travels along |
|---|---|---|
| 0 | the front (anterior) | +y |
| 90 | the phantom's left | -x |
| 180 | the back (posterior) | -y |
| 270 | the phantom's right | +x |

Any value in between works (30, 135, -45 ...), like a gantry angle. `tilt` raises the beam
source towards the head, out of the axial plane: 0 keeps it in the axial plane, 90 is a vertex
beam from above the head (traveling along -z), negative values come from below.

```python
import phitskit as pk

ph = pk.load_mrcp("AM")
bsa = pk.load_dump("R-0223")
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
proto = pk.bnct_protocol()

res = pk.simulate_bnct(bsa, ph, angle=60, tilt=30, tumor=tum)   # front-left, raised 30 degrees
res = pk.simulate_bnct(bsa, ph, angle=90, tilt=30, tumor=tum)   # left, raised 30 degrees

# Scan the beam angle as a variable: the port is aimed at the tumor every time. At tilt=0 most
# angles are refused for a brain tumor (the BSA hits the shoulder); tilt=30 clears the body
import pandas as pd

rows = []
for angle in range(0, 360, 30):
    r = pk.simulate_bnct(bsa, ph, angle=angle, tilt=30, tumor=tum)
    t = r.prescription_time(20.0, proto, "GTV", "D90")          # minutes for GTV D90 = 20 Gy-Eq
    rows.append({"angle": angle, "minutes": t,
                 "skin_GyEq": r.weighted_rate("skin", proto) * t,
                 "brain_GyEq": r.weighted_rate("brain", proto) * t})
scan = pd.DataFrame(rows)                 # pick the angle with the lowest skin or brain dose
```

`pk.beam_direction(angle, tilt)` gives the unit vector, for `direction=` anywhere a direction is
taken (for example `pk.aim_beam` or `dump.source`), and `pk.beam_angles(direction)` turns a
direction back into `(angle, tilt)`. `res.angle` and `res.tilt` keep the angles of a run, and
each angle is a separate, cached run. For coplanar beams (`tilt=0`) the dose map
(`map_plane="auto"`) is the axial plane through the beam axis, so the maps of an angle scan can
be compared side by side; give `map_plane=` to choose another plane.

To see where a beam goes before running it, use the set-up preview.

### Preview the beam set-up

Before an irradiation, check where the beam will go. `pk.beam_setup` takes the same beam,
phantom and aiming arguments as `simulate_bnct`, places the port the same way, and runs no
PHITS:

```python
import phitskit as pk

ph = pk.load_ornl("AMALE")                     # any phantom
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)

setup = pk.beam_setup("R-0223", ph, angle=60, tilt=20, tumor=tum)
print(setup)
setup.plot()                                   # axial cut through the tumor, front and side views
setup.plot_3d().show()                         # interactive 3D

# Happy with it? Run the same set-up
res = pk.simulate_bnct(pk.load_dump("R-0223"), ph, angle=60, tilt=20, tumor=tum)
```

```text
beam_setup_result: angle 60 deg, tilt 20 deg (direction -0.814, 0.470, -0.342)
  beam port center (8.6, -4.9, 95.0) cm, beam radius 5 cm
  target (0.0, 0.0, 91.4) cm, 10.5 cm from the port, 8.5 cm below the skin
  BSA R-0223, phitskit model (envelope r = 66.638 cm): clear of the body by 0.9 cm
```

(figure: Beam set-up preview: axial cut, front and side views)

The beam (red band, dashed axis, arrow), the beam port (red ring) and the GTV, CTV and PTV
are drawn over the phantom. The BSA (gray, dash-dot outline) is drawn where the plane through
the target, parallel to each view, crosses its envelope cylinder; a set-up where it cuts into
the body gets a red "BSA cuts ... cm into the body" label. `beam` can be the BSA name,
a dump, a BSA model or a `bsa_result`; it sets the beam radius and the BSA drawn.

| Option | Meaning |
|---|---|
| `views=` | any of `"axial"`, `"coronal"`, `"sagittal"` (cuts through the target), `"front"`, `"back"`, `"left"`, `"right"` and `"side"` (the side the beam comes from); default `("axial", "front", "side")` |
| `window=` | half-width in cm of the region around the target (default 35); `None` shows the whole phantom and BSA |
| `show_bsa=` | draw the BSA envelope (default `True`) |
| `exclude_groups=` ... | tissue selection, as in `plot_slice` and `plot_projection` |

(figure: Whole phantom and BSA)

Scanning angles is quick, because nothing is simulated:

```python
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 4, figsize=(17, 4.8))
for ax, angle in zip(axes, (0, 90, 135, 270)):
    pk.beam_setup("R-0223", ph, angle=angle, tumor=tum).plot(
        views="axial", axes=[ax], legend=False)
```

(figure: Axial previews of four beam angles)

`setup.plot_3d()` shows the body see-through (`opacity=0.3`), the tumor volumes, the beam and
the real BSA layers mounted at the port, with a cut-away (`cutaway=90` degrees) to show them.
Drag to rotate, scroll to zoom, click a legend entry to hide it. It needs
`pip install "phitskit[interactive]"`.

(figure: Interactive 3D beam set-up)

What the preview reports:

| Attribute | Meaning |
|---|---|
| `setup.position`, `setup.direction` | beam port center and beam direction, as `simulate_bnct` will use them (`setup.simulate_kwargs()`) |
| `setup.angle`, `setup.tilt` | the direction in degrees |
| `setup.depth` | depth of the target below the skin along the beam axis [cm] |
| `setup.clearance` | smallest gap [cm] between the BSA envelope cylinder and the body; negative (`setup.collides`) when the BSA would cut into the body |
| `setup.port_in_body` | the port center is inside the body (`simulate_bnct` refuses this) |

The clearance uses the outer cylinder of the phitskit BSA model, with its flat front face at
the beam port. A real treatment cannot put the assembly into the patient. When the clearance
is negative (lateral head beams often hit the shoulder), change the angle or tilt, or increase
`gap`. A larger gap also changes the beam that reaches the tumor.

`beam_setup` warns (`pk.beam_setup_warning`) about such a set-up, and `simulate_bnct` refuses it
with `pk.bsa_collision_error` before PHITS starts. Pass `allow_collision=True` to run it anyway,
for example to study a beam that a collimator extension would deliver. The check works the same
in every phantom: all tetrahedron vertices of an MRCP (`pk.beam_setup(bsa, "AM", ...)` loads
it), all voxel corners of an ICRP 110 phantom and the voxelized ORNL body. It needs the loaded
phantom, so `simulate_bnct_mrcp` without `phantom=` skips it.

### Dose components

PHITS `[T-Deposit]` with the `mother` parameter and the kerma approximation (`negs = -1`):

| Component | Scored as | Default weighting |
|---|---|---|
| `boron` | neutron kerma of B: 10B(n,α)7Li, per ppm of 10B | CBE x concentration |
| `nitrogen` | neutron kerma of N: 14N(n,p)14C | `rbe_nitrogen` = 3.2 |
| `hydrogen` | neutron kerma of H: recoil protons | `rbe_hydrogen` = 3.2 |
| `photon` | photon kerma: beam photons and capture gamma rays | `rbe_photon` = 1.0 |
| `other` (optional) | neutron kerma of all other nuclei (O, C, P, Ca ...) | not counted; `rbe_hydrogen` with `include_other=True` |

In the MRCP, `skin_head_sensitive(50-100)` is the radiosensitive skin layer 50 to 100 µm below the
surface, where the basal cells are (ICRP 145); `skin_head_insensitive` is the rest of the head skin.

#### The "other" dose

`other` is the neutron dose left after boron, nitrogen and hydrogen, mostly recoils of oxygen and
carbon hit by fast neutrons. It is not photon dose and not an error term. It is nearly negligible,
so the doses, tables and figures leave it out by default. To count it:

```python
res = pk.simulate_bnct(beam, ph, direction="-z", tumor=tum, include_other=True)
res.include_other = True      # or on a finished result; False leaves it out again
```

PHITS scores it in every run, so neither way needs a new run. `res.to_dataframe()` and
`res.map("other")` show it whatever the option.

What leaving it out changes, in finished runs of the brain-tumor validation (PHITS, whole dumps,
40 to 150 ppm 10B in the tumor):

| Beam | Phantom | Mean GTV dose | Mean brain dose |
|---|---|---|---|
| Kansai (calibrated), V2 and V3 | ORNL adult male, MRCP-AM | 0.1 to 0.4 % lower | 0.9 to 2.3 % lower |
| R-0223, V3 posterior beam | ORNL adult male | 0.1 to 0.3 % lower | 1.0 to 1.4 % lower |

In the R-0223 run the skin maximum is 0.5 % lower and the brain maximum 1.2 to 2.3 % lower. The share
grows with the fast-neutron part of the beam and falls with the boron concentration, so count it
for a beam with many fast neutrons or for a comparison with a study that includes it.

#### Scaled or explicit boron

`simulate_bnct` can treat the boron in two ways:

| `boron_method` | 10B in the PHITS materials | One run serves |
|---|---|---|
| `"scaled"` | 1 ppm in every tissue (`boron_ref_ppm`); the boron dose is multiplied by the concentrations of the protocol afterwards | every concentration, ratio, CBE and RBE |
| `"explicit"` (default) | the concentration of `protocol` in every organ, and the tumor concentration in the GTV, which becomes a region of its own | one set of concentrations; CBE and RBE can still be changed |

```python
proto = pk.bnct_protocol(blood_ppm=25, tumor_to_blood=3.5)
res = pk.simulate_bnct(beam, ph, angle=60, tilt=20, tumor=tum,
                       boron_method="explicit", protocol=proto)
res.target_table(proto)
```

The boron dose is flux times concentration, so scaling is exact as long as the boron does not
change the flux. Real boron absorbs thermal neutrons, which `"scaled"` leaves in the field: it
overestimates the dose, more so at high concentrations and in large tumors. Measured with PHITS
3.370 and the whole calibrated Kansai dump (tumor-to-blood ratio 10 for V3, 3.5 for V2):

| Set-up | Phantom | GTV radius | Tumor 10B | GTV mean, scaled above explicit |
|---|---|---|---|---|
| V3, posterior beam | ORNL | 2.2 cm | 40 ppm | 4.6 % |
| V3, posterior beam | ORNL | 2.2 cm | 80 ppm | 8.6 % |
| V3, posterior beam | ORNL | 2.2 cm | 100 ppm | 11.5 % |
| V3, posterior beam | ORNL | 2.2 cm | 150 ppm | 19.7 % |
| V3, left-lateral beam | ORNL | 2.2 cm | 150 ppm | 15.5 % |
| V2, vertex beam | ORNL | 0.5 cm | 87.5 ppm | 8.5 % |
| V2, vertex beam | MRCP-AM | 0.5 cm | 87.5 ppm | 11.9 % |

The statistical uncertainty of these differences is about 1 percentage point for V3 and 3 for
V2, from the relative errors of the GTV region tally (0.8 % and 2 % per run). A control run
(explicit, 1 ppm everywhere) agrees with the scaled run within 1 % in V3 (ORNL) and is 3 % lower
in V2 (MRCP-AM), within that uncertainty
(`validation/brain_bnct/boron_method.py`).

- The tumor concentration is put in the GTV only; the CTV and PTV margins hold the
  concentration of their organs. `target_table` still weights all three volumes with the tumor
  concentration.
- In an ORNL phantom each part of the GTV keeps the tissue it lies in. In an MRCP phantom the
  GTV is one sphere of the tissue of its main organ (a warning tells when less than 95 % of it
  lies there). The ICRP 110 voxel phantoms support `"scaled"` only: without `boron_method` they
  use it and give a warning.
- Without `protocol` the concentrations are those of `pk.bnct_protocol()`.
- Evaluating an explicit run with a protocol of other concentrations gives a warning.

Materials given by atom fractions (air, the source cell of the ORNL inputs) get no boron.

### Boron uptake and weighting

`pk.bnct_protocol` holds the blood concentration, tissue-to-blood ratios, CBE and RBE factors.
The defaults are common values for BPA in head-and-neck and brain BNCT. Every value is
adjustable, so researchers can set their own protocol.

| Parameter | Default (BPA) |
|---|---|
| `blood_ppm` | 25 |
| `tissue_to_blood` | skin 1.5, others 1.0 (`default_ratio`) |
| `cbe` | normal tissue 1.3 (`default_cbe`), skin 2.5, mucosa 4.9 |
| `tumor_to_blood`, `cbe_tumor` | 3.5, 3.8 |
| `rbe_hydrogen`, `rbe_nitrogen`, `rbe_photon` | 3.2, 3.2, 1.0 (the PHITS BNCT sample uses 2.5 for neutrons) |

Keys of `tissue_to_blood` and `cbe` can be an organ ID, an organ name (`"skin_head"`), a part of
a name (`"mucosa"`) or a tissue group (`"brain/CNS"`), following the
naming convention.

```python
proto = pk.bnct_protocol(blood_ppm=20.0, tumor_to_blood=4.0, rbe_hydrogen=2.5, rbe_nitrogen=2.5,
                        cbe={"skin": 2.5, "mucosa": 4.9, "brain/CNS": 1.35})
res.components("brain", proto)        # Gy/min of each component, and the weighted ones
res.tumor("brain", proto)            # a tumor in the brain: tumor boron and CBE
```

The MRCP has no tumor, so `res.tumor(host, protocol)` uses the physical doses of the host
organ with the tumor's boron concentration and CBE, as a treatment planning system does.

### Figures

```python
res.plot_organs(proto, n=12)                  # stacked weighted dose of each component
res.plot_map("weighted", proto)               # map through the beam axis (normal tissue)
res.plot_map("weighted", proto, tumor=True)  # as if tumor were at every point
res.plot_map("boron", log=True)               # one component, per ppm
res.plot_slice(am, "z", 80.0, proto)          # organs colored by their weighted dose
```

Both maps outline the phantom's regions (organ boundaries in thin white lines with a dark
edge, readable on every color of `jet`) so you can see
which organ each part of the dose falls in. Choose the boundaries with `outlines=`:

```python
res.plot_map("weighted", proto)                      # every organ boundary (default)
res.plot_map("weighted", proto, outlines="group")    # only between tissue groups
res.plot_map("weighted", proto, outlines="body")     # skin outline only
res.plot_map("weighted", proto, outlines=None)       # no outlines
res.plot_map("weighted", proto, outline_style={"color": "black", "halo": False})
```

The outlines are drawn in the middle plane of the map slab. For an MRCP phantom they are the
exact edges of the cut tetrahedra; for voxel and ORNL phantoms they follow the voxels (or a
0.1 cm grid). The phantom comes with the result; an MRCP run made without loading the mesh
(`pk.simulate_bnct_mrcp(beam, "AM")`) loads it the first time a map is drawn. Any phantom cut
can get the same outlines: `pk.plot_outlines(ph, "z", 80.0, ax)` or
`am.plot_slice("z", 80.0, outlines=True)`.

The figures of the example were drawn with
these methods.

The dose map is a `[T-Deposit] mesh = xyz` slab (2 cm thick, 0.5 cm bins) through the beam
axis, in the plane that holds the beam and the body axis (`map_plane="auto"`); set
`map_plane=None` to skip it.

### Outputs and units

Each run folder (`phitskit_runs/bnct_<bsa>_<phantom>_<id>`) holds `run.inp`, the boron-loaded
materials `<phantom>_B10.material`, and for each component `run_<component>_reg.out` (organ
doses), `run_<component>_map.out` and, with a tumor, `run_<component>_tumor.out` (`_tumour.out` in runs
made by phitskit 0.11.0 and earlier, which still load). Raw values are Gy per source proton; `res.to_dataframe()`
returns them. Rates use the BSA's proton current (`current_mA`). A run with the same settings
is loaded again unless `rerun=True`.

The organ dose of `res.table` is a mean over the organ. Peak doses (for example the 12 Gy-Eq
limit of the mucosa) and DVHs of each organ come from the organ dose mesh
(`run_<component>_organs.out`): see Organ peaks, DVHs and dose report. To
compare organ doses with published limits and see the expected effects, use
`res.tolerance_check`; `res.report(proto)` writes a full dose report.

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/dosimetry)

## Normal-tissue tolerance

After a BNCT irradiation, `res.tolerance_check` tells you **which organs are over a dose
limit and what effect to expect**. BNCT is given in one session, so the weighted dose of each
organ (Gy-Eq, the photon isoeffective dose of Boron uptake and weighting)
is compared with single-session limits from four sets:

| Set | What it is | Use it for |
|---|---|---|
| `"bnct"` | Limits used in BNCT trials: normal brain (IAEA 2023), oral mucosa (JHN002), scalp skin (JG002) | The dose-limiting organs of head, neck and brain BNCT |
| `"tg101"` | AAPM TG-101 single-fraction limits (stereotactic radiotherapy) | Serial organs: spinal cord, oesophagus, bowel ... |
| `"conventional"` | QUANTEC, Emami, AIRO 2014 limits for 2 Gy fractions, converted to one session with the linear-quadratic (LQ) model | Organs without single-session data: parotid, thyroid, pituitary, lungs ... |
| `"icrp118"` | ICRP thresholds of tissue reactions after an acute exposure | Organs far from the beam: lens, gonads, red bone marrow |

**Warning: Research and teaching only**

These limits come from photon and BNCT clinics with their own beams, boron drugs and
weighting factors. They are a guide for comparing set-ups, not a clinical decision tool.

### Check a run

```python
import phitskit as pk

res = pk.simulate_bnct(pk.load_dump("kansai"), pk.load_mrcp("AM"), angle=90, tilt=30, tumor=tum)
proto = pk.bnct_protocol()

t = res.prescription_time(20.0, proto, "GTV", "D90")   # minutes for GTV D90 = 20 Gy-Eq
chk = res.tolerance_check(proto, minutes=t)
chk[chk.status == "exceeded"][["organ", "metric", "dose_GyEq", "limit_GyEq", "effect"]]

print(res.tolerance_report(proto, minutes=t))          # exceeded and near limits, with effects
t_max, organ = res.max_irradiation_time(proto)         # first BNCT / TG-101 limit reached
```

`tolerance_check` returns one row per limit, worst first:

| Column | Meaning |
|---|---|
| `dose_GyEq` | Weighted dose: mass-weighted mean of the matching organs (`mean` limits) or the highest organ mean (`max` limits) |
| `eqd2_Gy` | The same dose as EQD2 (2 Gy fractions) with the limit's α/β, for comparison with photon plans |
| `limit_GyEq`, `ratio` | The single-session limit and dose / limit |
| `status` | `exceeded` (ratio > 1), `near` (ratio ≥ `margin`, default 0.8), `ok`, or `ok (mean only)` |
| `time_to_limit_min` | Minutes of irradiation until this limit is reached |
| `effect`, `endpoint`, `source` | What happens above the limit, the clinical endpoint and its rate, the reference |
| `phantom_organs` | The organs of the phantom that the limit covers |

Use `sets="bnct"` (or a tuple) to keep some sets only, and `phantom_only=False` to list limits
for organs that the phantom does not have (brainstem, optic nerves, cochlea, larynx are not
separate organs in the MRCP).

**Note: Peaks are not scored**

phitskit scores the **mean** dose of each organ. A `max` limit (a point or small-volume
dose) is compared with the organ mean, a lower bound of the peak: `exceeded` is certain,
but `ok (mean only)` does not prove that the peak is below the limit. In BNCT the peak dose
of skin, mucosa and brain near the beam port is often two to three times the organ mean.
Check peaks on the dose map or with the tumor mesh.

### Your own limits

```python
mine = pk.tolerance_limit("tongue", match=r"tongue", value=8.0, metric="max",
                         effect="dysgeusia", source="my protocol", set="mine")
res.tolerance_check(proto, t, limits=pk.TOLERANCE_LIMITS + [mine])
pk.tolerance_table()                     # every bundled limit as a table
```

`match` is a regular expression on the organ names of the phantom (lower case). A fractionated
limit is given with `fractionation="eqd2"` and `alpha_beta=`; `pk.single_fraction_dose(eqd2,
alpha_beta)` and `pk.eqd2(dose, alpha_beta)` do the LQ conversion. The LQ model is uncertain
above about 8 to 10 Gy per fraction, so the measured single-session limits (`bnct`, `tg101`)
take priority where they exist.

### Effects seen after BNCT

The trials behind the `bnct` limits report these side effects (accelerator BNCT, BPA):

| Trial | Patients | Most frequent effects |
|---|---|---|
| JHN002, recurrent head and neck cancer, mucosa peak 12 Gy-Eq | 21 | Hyperamylasemia 86 % (grade 4: 71 %, transient), alopecia 95 %, nausea 81 %, dysgeusia 71 %, parotitis 67 %, oral mucositis 62 % (grade 3: 5 %), hyperprolactinaemia 57 %, dry mouth 43 %, dermatitis 43 % (grade 3: 5 %), conjunctivitis 33 %. Mucositis healed in a median 23 days, alopecia in 156 days. |
| JG002, recurrent glioblastoma, scalp peak 8.5 Gy-Eq, brain peak median 10.9 Gy-Eq | 27 | Amylase increase 82 %, alopecia 67 %, brain edema 48 % (grade 3: 11 %), nausea 26 %, optic nerve disorder 1 patient (grade 3). |

Hyperamylasemia and parotitis come from boron uptake in the salivary glands; brain edema
and radiation necrosis are the main risk of re-irradiating the brain (IAEA 2023, section 13).

### Limits

#### BNCT clinical (single session, Gy-Eq)

| Organ | Metric | Limit (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|
| brain | max | 12 | Symptomatic brain radiation necrosis and brain edema (headache, seizures, neurological deficits; treated with steroids or bevacizumab). | Normal-brain peak 10-12 Gy (IsoE) used in BNCT; brain edema in 48 % (grade 3: 11 %) of JG002 patients at median peak 10.9 Gy-Eq (re-irradiated brain). | IAEA2023 |
| brain | mean | 6 | Brain radiation necrosis, edema and late cognitive decline. | Mean normal-brain dose 2-6 Gy (W) without grade 3-4 toxicity (first-line BNCT). | IAEA2023 |
| oral_mucosa | max | 12 | Oral mucositis (pain, dysphagia, weight loss); also dysgeusia and dry mouth. Usually heals within about 3-4 weeks. | Prescribed mucosa peak 12 Gy-Eq: mucositis grade 1-2 in 57 %, grade 3 in 5 % (JHN002); 10-12 Gy (W) in other BNCT trials. | JHN002 |
| skin | max | 8.5 | Alopecia (hair loss, recovers in about 5 months), radiation dermatitis (erythema, desquamation); ulceration at much higher doses. | Scalp peak 8.5 Gy-Eq in JG002 (from the phase I trial): alopecia in 67 %, no grade 3-4 skin reactions. | JG002 |

#### AAPM TG-101, one fraction (Gy)

| Organ | Metric | Limit (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|
| spinal_cord | max | 14 | Radiation myelitis (paralysis, sensory loss); irreversible. | Grade 3+ myelitis. | TG101 |
| brainstem | max | 15 | Cranial neuropathy, brainstem necrosis. | Grade 3+ cranial neuropathy. | TG101 |
| optic_pathway | max | 10 | Optic neuritis, optic neuropathy (vision loss). | Grade 3+ neuritis. | TG101 |
| cochlea | max | 9 | Sensorineural hearing loss. | Grade 3+ hearing loss. | TG101 |
| oesophagus | max | 15.4 | Esophageal stenosis or fistula; acute esophagitis (dysphagia). | Grade 3+ stenosis / fistula. | TG101 |
| trachea | max | 20.2 | Tracheal stenosis or fistula. | Grade 3+ stenosis / fistula. | TG101 |
| bronchi | max | 13.3 | Bronchial stenosis, atelectasis. | Grade 3+ stenosis / atelectasis. | TG101 |
| heart | max | 22 | Pericarditis. | Grade 3+ pericarditis. | TG101 |
| skin | max | 26 | Skin ulceration. | Grade 3+ ulceration. | TG101 |
| stomach | max | 12.4 | Gastric ulceration. | Grade 3+ ulceration. | TG101 |
| small_intestine | max | 15.4 | Enteritis, bowel obstruction. | Grade 3+ enteritis / obstruction. | TG101 |
| colon | max | 18.4 | Colitis, fistula. | Grade 3+ colitis / fistula. | TG101 |
| rectum | max | 18.4 | Proctitis, fistula. | Grade 3+ proctitis / fistula. | TG101 |
| urinary_bladder | max | 18.4 | Cystitis, fistula. | Grade 3+ cystitis / fistula. | TG101 |

#### Conventional 2 Gy fractions (EQD2), converted with the LQ model

| Organ | Metric | EQD2 limit (Gy) | α/β (Gy) | Single session (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|---|---|
| brain | max | 60 | 2 | 14.5 | Symptomatic brain necrosis. | Dmax(1 cc) 60 Gy; TD5/5 1/3 volume 60 Gy. | AIRO2014 |
| spinal_cord | max | 50 | 2 | 13.2 | Radiation myelopathy. | Dmax 50 Gy: myelopathy 0.2 %. | QUANTEC |
| brainstem | max | 54 | 2 | 13.7 | Permanent cranial neuropathy or necrosis. | Dmax 54 Gy: < 5 %. | QUANTEC |
| optic_pathway | max | 55 | 2 | 13.9 | Optic neuropathy (blindness). | Dmax 55 Gy: < 3 %. | QUANTEC |
| cochlea | mean | 45 | 3 | 13.6 | Sensorineural hearing loss. | Mean 45 Gy: < 30 %. | QUANTEC |
| eye (retina) | max | 54 | 3 | 15.0 | Radiation retinopathy (loss of vision). | Retina Dmax(0.1 cc) 54 Gy. | AIRO2014 |
| lens | max | 10 | 1.2 | 5.1 | Cataract needing surgery. | TD5/5 10 Gy. | Emami1991 |
| parotid | mean | 25 | 3 | 9.8 | Xerostomia (dry mouth: long-term loss of saliva, dental caries, difficulty eating); acute parotitis in BNCT. | Mean 25 Gy (both glands): saliva < 25 % of baseline in < 20 %. | QUANTEC |
| submandibular | mean | 35 | 3 | 11.8 | Xerostomia, submandibular sialadenitis. | Mean < 35 Gy. | AIRO2014 |
| thyroid | mean | 40 | 3 | 12.7 | Hypothyroidism (months to years later). | Mean < 40 Gy, V50 < 50 %. | Chow2022 |
| pituitary | max | 50 | 2 | 13.2 | Hypopituitarism (growth hormone, gonadotropin, ACTH, TSH deficiency); hyperprolactinaemia. | Dmax < 50 Gy. | AIRO2014 |
| mandible | max | 70 | 3 | 17.3 | Osteoradionecrosis of the jaw. | Dmax(1 cc) 70-73.5 Gy. | AIRO2014 |
| larynx | mean | 44 | 3 | 13.4 | Laryngeal edema, dysphonia, aspiration. | Mean < 44 Gy. | QUANTEC |
| oesophagus | mean | 34 | 10 | 15.8 | Acute esophagitis (grade 3+). | Mean < 34 Gy: 5-20 %. | QUANTEC |
| lungs | mean | 20 | 3 | 8.6 | Symptomatic radiation pneumonitis. | Mean 20 Gy: ~20 %. | QUANTEC |
| heart | mean | 26 | 3 | 10.0 | Pericarditis. | Mean < 26 Gy: < 15 %. | QUANTEC |
| liver | mean | 30 | 2 | 10.0 | Radiation-induced liver disease. | Mean < 30-32 Gy: < 5 %. | QUANTEC |
| kidneys | mean | 18 | 2 | 7.5 | Renal dysfunction. | Bilateral mean < 15-18 Gy: < 5 %. | QUANTEC |
| stomach | mean | 50 | 3 | 14.4 | Ulceration, perforation. | TD5/5 whole organ 50 Gy. | Emami1991 |
| small_intestine | mean | 40 | 3 | 12.7 | Obstruction, perforation, fistula. | TD5/5 whole organ 40 Gy. | Emami1991 |
| rectum | mean | 60 | 3 | 15.9 | Severe proctitis, necrosis, stenosis. | TD5/5 whole organ 60 Gy. | Emami1991 |
| urinary_bladder | mean | 65 | 3 | 16.6 | Symptomatic bladder contracture and volume loss. | TD5/5 whole organ 65 Gy. | Emami1991 |

#### ICRP tissue-reaction thresholds (acute exposure)

| Organ | Metric | Limit (Gy-Eq) | Effect if exceeded | Endpoint | Source |
|---|---|---|---|---|---|
| lens | mean | 0.5 | Lens opacities and cataract (years later). | Threshold ~0.5 Gy (ICRP 118). | ICRP118 |
| red_bone_marrow | mean | 0.5 | Depression of blood cell production (hematopoiesis); mean over all spongiosa (red marrow). | Threshold ~0.5 Gy. | ICRP118 |
| testes | mean | 0.1 | Temporary sterility (low sperm count). | Threshold ~0.1-0.15 Gy. | ICRP118 |
| testes | mean | 3.5 | Permanent sterility. | Threshold 3.5-6 Gy. | ICRP118 |
| ovaries | mean | 2.5 | Permanent sterility, early menopause. | Threshold 2.5-6 Gy. | ICRP118 |

#### Sources

- **IAEA2023**: IAEA, Advances in Boron Neutron Capture Therapy (Vienna, 2023), sections 11.3 and 14 (normal brain max 10-12 Gy (IsoE); first-line: max 8-15, mean 2-6 Gy (W) without grade 3-4 toxicity; mucosa max 10-12 Gy (W)).
- **JHN002**: Hirose K. et al., Boron neutron capture therapy using cyclotron-based epithermal neutron source and borofalan (10B) for recurrent or locally advanced head and neck cancer (JHN002), Radiother. Oncol. 155 (2021) 182; adverse events: Hirose K. et al., J. Radiat. Res. 63 (2022) 393. Mucosa max 12 Gy-Eq prescribed.
- **JG002**: Kawabata S. et al., Accelerator-based BNCT for patients with recurrent glioblastoma: a multicenter phase II study, Neuro-Oncol. Adv. 3 (2021) vdab067. Scalp skin max 8.5 Gy-Eq (from the phase I trial); median max normal brain 10.9 Gy-Eq.
- **TG101**: Benedict S.H. et al., Stereotactic body radiation therapy: the report of AAPM Task Group 101, Med. Phys. 37 (2010) 4078, table III (1 fraction).
- **QUANTEC**: Marks L.B. et al., Use of normal tissue complication probability models in the clinic (QUANTEC), Int. J. Radiat. Oncol. Biol. Phys. 76 (2010) S10, table 1.
- **Emami1991**: Emami B. et al., Tolerance of normal tissue to therapeutic irradiation, Int. J. Radiat. Oncol. Biol. Phys. 21 (1991) 109 (TD5/5, whole organ).
- **AIRO2014**: Merlotti A. et al., Technical guidelines for head and neck cancer IMRT on behalf of the Italian Association of Radiation Oncology, Radiat. Oncol. 9 (2014) 264, table 2.
- **Chow2022**: Chow J.C.H. et al., Dose-volume predictors of post-radiation primary hypothyroidism in head and neck cancer: a systematic review, Clin. Transl. Radiat. Oncol. 33 (2022) 83 (Dmean < 40 Gy).
- **ICRP118**: ICRP Publication 118, ICRP statement on tissue reactions, Ann. ICRP 41 (2012); ICRP Publication 103, annex A, table A.3.1 (thresholds for ~1 % incidence after an acute exposure).

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/tolerance)

## Organ peak doses, DVHs and the dose report

BNCT is prescribed on the **maximum** dose of the organs at risk (normal brain, oral mucosa,
skin, lens), because the tumor dose of each cell is uncertain (IAEA, *Advances in BNCT*, 2023,
section 11.3). Dosimetry papers and the IAEA (section 12.6) also ask for dose-volume
statistics (ICRU 83: near-maximum D2%, median D50%, near-minimum D98%), the weighting factors
next to every weighted dose, and the details of the set-up and of the calculation. This page
shows how phitskit gives each of them.

### The organ dose mesh

Every `pk.simulate_bnct` run now scores, besides the organ means, an **organ dose mesh**: a
`[T-Deposit] mesh = xyz` cube (24 cm side, 0.5 cm bins) around the tumor, or, without a tumor,
around the beam axis 5 cm under the skin. Each bin is split among the organs by the volume of
the phantom's tetrahedra or voxels whose center lies in it, so every organ in the cube gets its
own DVH, weighted with its own boron concentration and CBE.

```python
import phitskit as pk

am = pk.load_mrcp("AM")
tum = pk.tumor_sphere.at(am, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
res = pk.simulate_bnct(pk.load_bsa("kansai"), am, angle=0, tilt=30, tumor=tum)
proto = pk.bnct_protocol()

t, limiting = res.max_irradiation_time(proto)      # minutes until the first organ limit
res.organ_dvh_table(proto, minutes=t)              # one row per organ in the mesh
res.plot_organ_dvh(proto, minutes=t)               # DVHs of the 8 organs with the highest D1cc
res.plot_organ_dvh(proto, organs=["brain", "lens", "skin_head", "mucosa"],
                   minutes=t, cumulative=False)    # dose histogram of each organ
res.plot_organ_dvh(proto, minutes=t, targets=("GTV", "CTV", "PTV"),
                   cumulative=False)               # tumor volumes in the same histogram
dose, volume = res.organ_dvh("brain", proto, minutes=t)
res.organ_peak("oral_mucosa", proto, minutes=t)    # highest bin; metric="D0.1cc", "D1cc", "D2"
```

`organ_dvh_table` columns (Gy-Eq/min, or Gy-Eq after `minutes`):

| Column | Meaning |
|---|---|
| `max` | highest bin dose of the organ (the peak), with its statistical error `max_rel_err_%` |
| `D0.1cc`, `D1cc` | lowest dose in the hottest 0.1 and 1 cm3 (robust near-maximum) |
| `D2`, `D50`, `D98` | dose to 2 %, 50 % and 98 % of the organ volume (ICRU 83) |
| `mean` | mean over the bins (the whole-organ mean is `res.table`) |
| `mesh_cm3`, `coverage` | organ volume inside the mesh, and its part of the whole organ |

With a tumor in the run, `plot_organ_dvh` also draws the **GTV** (thick dashed line, tumor
boron and CBE) by default, so the tumor and the organs at risk can be compared on one plot;
`targets=("GTV", "CTV", "PTV")` adds the other target volumes and `targets=None` shows the
organs only.

Options of `pk.simulate_bnct`:

| Option | Default | |
|---|---|---|
| `organ_mesh` | `"auto"` | `"auto"`, a center point `(x, y, z)` in cm, or `None` (no mesh) |
| `organ_mesh_size` | 24 | side of the cube [cm], clipped to the phantom |
| `organ_mesh_resolution` | 0.5 | bin size [cm]; at most 80 bins per axis |

The mesh needs the loaded phantom (`pk.load_mrcp`, `pk.load_voxel` or `pk.load_ornl`). A run
finished with phitskit 0.11 or older is still loaded as it is, without the mesh;
`rerun=True` adds it.

**Note: What the peak is**

The peak is the highest **0.5 cm bin**, not a point. A bin that straddles two tissues
(skin and air, mucosa and an air cavity) holds the dose averaged over the bin, so thin
organs can be underestimated: `organ_mesh_resolution=0.25` with a smaller
`organ_mesh_size` improves it at the cost of statistics. The single highest bin is the
noisiest; D0.1cc and D1cc are more stable.

### Peaks in the tolerance check

`res.tolerance_check`, `res.tolerance_report` and `res.max_irradiation_time` now compare
`max` limits (brain 12 Gy-Eq, mucosa 12 Gy-Eq, scalp 8.5 Gy-Eq, TG-101 point doses ...) with
the organ **peak** from the mesh; the `basis` column says where the dose comes from
(`mesh max`, `mesh max, part of organ` or `organ mean`). Pass `peak="D0.1cc"` (or `"D1cc"`,
`"D2"`) to use a volume metric instead of the highest bin. Organs outside the mesh still fall
back to the organ mean (status `ok (mean only)`).

### Units with their factors

The IAEA asks for every weighted dose to be reported with its model and factors:

```python
proto.isoe_label(tumor=True)
# 'Gy (IsoE; RBE_H = 3.2, RBE_N = 3.2, RBE_gamma = 1, CBE = 3.8)'
print(proto.describe())        # boron concentrations, CBE and RBE in a few lines
```

### The dose report

```python
text = res.report(proto, path="report.md")      # Markdown; minutes=None: dose-limiting time
res.report(proto, minutes=40)                    # or a fixed irradiation time
```

| Section | Contents | Asked for by |
|---|---|---|
| 1. Set-up | phantom and tissue data, BSA, proton energy, current, **charge (mA min)**, aperture, port, angle and tilt, irradiation time and the limit that sets it | IAEA 12.6.4-12.6.5 |
| 2. Boron and weighting | blood 10B, T/B and tissue ratios, CBE, RBE, dose unit with factors | IAEA 12.6.1, 12.6.3 |
| 3. Tumor | D98, D90, D50, D2, min, mean, max of GTV, CTV, PTV, and their components | ICRU 83 level 2, IAEA 12.6 |
| 4. Organs at risk | max, D0.1cc, D1cc, D2, D50, mean, coverage | IAEA 11.3, 12.6.2 |
| 5. Normal-tissue limits | limits exceeded or near, dose basis, source | JHN002, JG002, IAEA |
| 6. Dose components | D_B, D_N, D_H, D_gamma of the organs (and D_other with `include_other=True`) | IAEA 12.6.1 |
| 7. Calculation | PHITS version, nuclear data, physics, histories, mesh sizes, run time | IAEA 12.6.5 |
| 8. Uncertainty | statistical errors included; systematic ones listed | IAEA 11.2 |

The systematic uncertainties (nuclear data, beam model, boron concentration, RBE and CBE) are
listed but not computed: the IAEA quotes about 7 % (1 sigma) for the delivered dose without
boron.

(Page: https://rioagustian.github.io/phitskit/guide/therapy/bnct/organ-dvh)

## Conventions

### Coordinates

All three phantom types use the same coordinate system, in **cm**:

| Axis | Positive direction |
|---|---|
| +x | towards the phantom's **left** |
| +y | **posterior** (towards the back) |
| +z | **superior** (towards the head) |

The phantoms stand upright. The ICRP phantoms are centered near the origin; the ORNL phantoms
have z = 0 at the base of the trunk (legs below, head above). In every phantom the liver lies
at −x and the spleen at +x, posterior.

#### How the plots are oriented

| Plot | Orientation |
|---|---|
| Transverse cut (`axis="z"`) | anterior **up** (y axis inverted), phantom's right on the image left |
| Coronal cut (`axis="y"`) | head up, phantom's right on the image left |
| Sagittal cut (`axis="x"`) | head up, anterior on the left |
| Projection `"front"` | viewer in front (−y); phantom's right on the image left |
| Projection `"back"` | viewer behind (+y) |
| Projection `"left"` / `"right"` | viewer on the phantom's left (+x) / right (−x) |

Tick labels always show true coordinates, including on axes that are mirrored for display.

### Organ IDs

| Phantom | IDs | In PHITS |
|---|---|---|
| MRCP | 100–14000 (187 organs and sub-regions) | universe = cell = material number; `.ele` attribute |
| ICRP 110 voxel | 1–141 (`pk.ICRP110_ORGANS`) | universe = cell number; lattice values |
| ORNL stylized | the cell numbers of the input (e.g. 10 liver, 44 thyroid, 63 trunk) | cell number |

Because the PHITS region (cell) number equals the organ ID, `[t-deposit] mesh=reg` results map
directly onto every phantom type.

### Units

| Quantity | Unit |
|---|---|
| lengths, coordinates | cm |
| volume | cm³ |
| density | g/cm³ |
| mass | g (`organ.mass`, `mass_g` column) |
| `[t-deposit] unit = 0` doses | Gy per source particle |

### Tissue groups

Every organ is assigned to one anatomical group by matching its name, case-insensitively, against
the patterns below. The first match wins. ORNL cells are grouped by
`ornl_group`, which also uses the material
(lung, skeleton) and separates heart wall from heart contents (blood).
`tissue_group(name)` applies the rules, and
`pk.GROUP_COLORS` holds the colors.

| Color | Group | Hex | Name patterns (regex) |
|---|---|---|---|
|    | `skin` | `#E3AE8C` | `^skin` |
|    | `muscle` | `#B4554B` | `^muscle` |
|    | `adipose/RST` | `#F3E2AE` | `^rst` |
|    | `breast` | `#F2BDC1` | `breast` |
|    | `cortical_bone` | `#F4EFE1` | `cortical|cotical` |
|    | `spongiosa` | `#D8C39A` | `spongiosa|spogiosa` |
|    | `medullary_cavity` | `#C4875A` | `medullary` |
|    | `cartilage` | `#A7C7D9` | `cartilage` |
|    | `teeth` | `#FFFFFF` | `^teeth` |
|    | `blood` | `#8E1B22` | `blood` |
|    | `heart` | `#B8343F` | `heart_wall` |
|    | `lungs` | `#F1A7B5` | `^lung`, `lung` |
|    | `airways` | `#6FA7D2` | `^et[12]|^bb\(|bronchi|trachea|oral_mucosa` |
|    | `brain/CNS` | `#D6C0DA` | `brain|spinal_cord|pituitary` |
|    | `eyes` | `#4F86C6` | `eye|cornea|aqueous|vitreous` |
|    | `GI_tract` | `#D88B6C` | `stomach|intestine|colon|rectum|oesophagus|gall_bladder` |
|    | `GI_contents` | `#977552` | `content` |
|    | `liver` | `#7A3B28` | `liver` |
|    | `kidneys` | `#9C3757` | `kidney` |
|    | `spleen` | `#6B2346` | `spleen` |
|    | `pancreas` | `#E1B157` | `pancreas` |
|    | `urinary` | `#E6D166` | `bladder|ureter` |
|    | `lymph_nodes` | `#6FB96F` | `lymph` |
|    | `glands` | `#3F9C93` | `thyroid|thymus|adrenal|salivary|prostate|testis|ovar|uter|tonsil` |
|    | `other_soft_tissue` | `#C79F7C` | anything not matched above |
|    | `air` | `#E8F2FA` | `^air` |
|    | `soft_tissue` | `#D9A08A` | ORNL phantoms only: generic body tissue (legs, trunk, head and neck) |

Group names are the values accepted by `include_groups=` / `exclude_groups=`. They are listed in
`pk.TISSUE_GROUPS`. The older spellings (`"Adipose / RST"`, `"Cortical bone"`, ...)
are still accepted, see Naming.

### Naming

Every user-facing name in phitskit (organ names, tissue groups, BSA materials, slabs and parts,
legend and hover labels in the viewers) follows one convention:

- **lowercase**, with **no spaces**: words are joined with `_`, and `" / "` becomes `/`;
- **acronyms and chemical symbols keep their capitals**: `RST`, `CNS`, `GI`, `ET`, `Pb`, `Be`,
  `CaF2`, `LiF`.

| Old | Now |
|---|---|
| `"Muscle"`, `"Breast"` | `"muscle"`, `"breast"` |
| `"Adipose / RST"` | `"adipose/RST"` |
| `"Cortical bone"`, `"GI tract"`, `"Brain / CNS"` | `"cortical_bone"`, `"GI_tract"`, `"brain/CNS"` |
| `"Femora_upper_cortical"`, `"Lymphatic_nodes_ET"` | `"femora_upper_cortical"`, `"lymphatic_nodes_ET"` |
| `"Pb reflector"`, `"CaF2 moderator"` (BSA parts) | `"Pb_reflector"`, `"CaF2_moderator"` |
| `"beryllium target"`, `"void (vacuum)"` (BSA materials) | `"beryllium_target"`, `"void"` |

Wherever a name is used to look something up (`include_groups=`, `exclude_groups=`,
`opacity=`, `pk.GROUP_COLORS[...]`, `ph.find(...)`), the match ignores case and spaces, so code
written with the old names keeps working. `pk.to_label(name)` converts any name to the
convention:

```python
pk.to_label("Adipose / RST")                    # 'adipose/RST'
pk.to_label("Pb gamma shield", chemical=True)   # 'Pb_gamma_shield'
```

(Page: https://rioagustian.github.io/phitskit/guide/conventions)

## Data and citation

### The phantoms are not part of phitskit

Both ICRP phantom sets are distributed **with PHITS, with ICRP approval**. PHITS's own README for
the MRCP states that the files may not be redistributed. Therefore:

- phitskit contains **no phantom data**. It reads the files from `<PHITSPATH>/sample/icrp/` on
  your own computer.
- The inputs from `write_voxel_input` reference the PHITS sample files with `infl:` instead of
  copying them.
- `pk.ICRP110_ORGANS` contains only the published ICRP 110 organ-ID names.
- The binary cache that phitskit writes (see Installation)
  **is** phantom data. Keep it on your own computer and do not commit or share it.
  The repository's `.gitignore` excludes `*.node`, `*.ele`, `*.npz` and the MRCP `.cell`/`.material` files.

The **ORNL stylized phantoms** *are* bundled with phitskit (`phitskit/data/ornl`), converted to
PHITS from the MCNP-4B input files of D. Krstić and D. Nikezić (University of Kragujevac), which
the authors provide free of charge on condition that their papers are cited. See the citation
list below and [`phitskit/data/ornl/README.md`](https://github.com/rioAgustian/phitskit/blob/main/src/phitskit/data/ornl/README.md).

Figures rendered from the phantoms, like those in this documentation, are fine to publish
with the citation below.

### How to cite

When you publish results that use the phantoms, cite the publication of the phantom you
used, and the PHITS reference paper for your PHITS version:

> ICRP, 2009. Adult Reference Computational Phantoms. ICRP Publication 110. Ann. ICRP 39(2).

> ICRP, 2020. Adult Mesh-type Reference Computational Phantoms. ICRP Publication 145.
> Ann. ICRP 49(3).

> M. Cristy and K. F. Eckerman, 1987. Specific absorbed fractions of energy at various ages from
> internal photon sources. ORNL/TM-8381. Oak Ridge National Laboratory.

> K. F. Eckerman, M. Cristy and J. C. Ryman, 1996. The ORNL mathematical phantom series.
> Oak Ridge National Laboratory.

For the bundled ORNL inputs, also cite the MCNP input files they were converted from:

> D. Krstić and D. Nikezić, 2006. External doses in humans from 137Cs in soil.
> Health Physics 91(3), 249–257.

> D. Krstić and D. Nikezić, 2007. Input files with ORNL-mathematical phantoms of the human body
> for MCNP-4B. Computer Physics Communications 176, 33–37. doi:10.1016/j.cpc.2006.06.016

> D. Krstić and D. Nikezić, 2007. Conversion coefficients for age dependent ORNL phantoms from
> 137Cs in soil as a source of external exposure. Nucl. Instrum. Methods A 580(1), 540–543.

> D. Krstić and D. Nikezić, 2011. Debugging of ORNL series of mathematical phantoms of human body.
> Acta Physica Polonica A 119(3), 279. doi:10.12693/APhysPolA.119.279

To cite phitskit itself:

> Fernando, R. A. G. (2026). *phitskit: a Python toolkit coupled with PHITS* (version 0.4.0).
> https://github.com/rioAgustian/phitskit

(Page: https://rioagustian.github.io/phitskit/data)

# 3. API reference

## API reference

Everything listed here can be imported from the top-level package (`import phitskit as pk`).
The pages below are generated from the docstrings in the source code.

| Module | Contents |
|---|---|
| Phantoms | `load_mrcp`, `load_voxel`, `load_phantom`, `mrcp_phantom`, `voxel_phantom`, `phantom_base`, voxel readers |
| ORNL phantoms and CSG | `load_ornl`, `ornl_phantom`, `ORNL_PHANTOMS`, `bundled_ornl_dir`, `parse_csg_input`, `csg_model`, `csg_surface` |
| Plotting | `plot_slice`, `plot_orthogonal`, `plot_projection`, `plot_organ_3d`, `plot_3d` (interactive), `use_style`, `group_legend` |
| PHITS coupling | `write_mrcp_input`, `write_voxel_input`, `write_ornl_input`, `run_phits`, `read_tdeposit_reg`, `values_from_tally`, `check_phits`, `phits_run_error` |
| Tally readers | `read_tally`, `tally_result`, `read_depth_dose`, `read_let_spectra`, `dose_averaged_let` |
| Organs | `organ`, `tissue_group`, `TISSUE_GROUPS`, `GROUP_COLORS`, `.cell`/`.material` readers |
| Tetrahedral mesh | `tet_mesh`, `read_node`, `read_ele`, renderers |
| Paths | `find_phits_path`, `mrcp_dir`, `mrcp_files`, `cache_dir` |

(Page: https://rioagustian.github.io/phitskit/api/)

## Phantoms

### Loading

### phitskit.phantom.load_mrcp

```python
def load_mrcp(sex: str = "AM", phits_path=None, phantom_dir=None, cache=True, verbose=True):
    """Load an ICRP 145 mesh-type phantom (MRCP) shipped with PHITS.

    Parameters
    ----------
    sex : {"AM", "AF"}
        Adult male or adult female.
    phits_path : str or path, optional
        PHITS root folder. Defaults to ``$PHITSPATH``, then common install locations.
    phantom_dir : str or path, optional
        Folder holding ``MRCP-AM.*`` directly; overrides ``phits_path``.
    cache : bool or str or path
        ``True`` keeps a binary copy of the mesh in the user cache folder (fast reloads),
        a path uses that folder, ``False`` disables caching.
    verbose : bool
        Print progress messages.

    Returns
    -------
    mrcp_phantom
    """
    return mrcp_phantom.load(sex, phits_path=phits_path, phantom_dir=phantom_dir,
                            cache=cache, verbose=verbose)
```
### phitskit.voxel.load_voxel

```python
def load_voxel(sex="AM", phits_path=None, voxel_dir=None, cache=True, verbose=True):
    """Load an ICRP 110 adult voxel phantom shipped with PHITS.

    Parameters
    ----------
    sex : {"AM", "AF"}
        Adult male (``male.inp``) or adult female (``female.inp``).
    phits_path : str or path, optional
        PHITS root folder. Defaults to ``$PHITSPATH``, then common install locations.
    voxel_dir : str or path, optional
        Folder holding ``male.inp`` and ``male-lattice.inp`` directly; overrides ``phits_path``.
    cache : bool or str or path
        ``True`` keeps a compressed binary copy of the lattice in the user cache folder,
        a path uses that folder, ``False`` disables caching.
    verbose : bool
        Print progress messages.

    Returns
    -------
    voxel_phantom
    """
    return voxel_phantom.load(sex, phits_path=phits_path, voxel_dir=voxel_dir,
                             cache=cache, verbose=verbose)
```
### phitskit.phantom.load_phantom

```python
def load_phantom(kind: str = "mrcp", sex: str = "AM", phits_path=None, **kw):
    """Load either ICRP phantom shipped with PHITS.

    ``kind="mrcp"`` -> ICRP 145 mesh-type phantom (:class:`mrcp_phantom`);
    ``kind="voxel"`` -> ICRP 110 voxel phantom (:class:`~phitskit.voxel.voxel_phantom`);
    ``kind="ornl"`` -> ORNL stylized phantom (:class:`~phitskit.ornl.ornl_phantom`); then
    ``sex`` is the phantom name (``"NEWB"`` ... ``"AMALE"``) and ``ornl_dir=`` is needed
    unless ``ORNL_PHANTOMS`` is set.
    """
    kind = kind.lower()
    if kind in ("mrcp", "mesh", "tetra", "icrp145"):
        return load_mrcp(sex, phits_path=phits_path, **kw)
    if kind in ("voxel", "icrp110"):
        from .voxel import load_voxel

        return load_voxel(sex, phits_path=phits_path, **kw)
    if kind in ("ornl", "stylized", "stylized", "mathematical"):
        from .ornl import load_ornl

        return load_ornl(sex, **kw)
    raise ValueError("kind must be 'mrcp', 'voxel' or 'ornl'")
```
### Common interface

### phitskit.phantom.phantom_base

```python
class phantom_base:
    """Organ bookkeeping, colors and plotting shared by MRCP and voxel phantoms."""

    organs: dict[int, organ]
    sex: str
    kind = "base"

    @property
    def label(self) -> str:
        """Short name such as ``"MRCP-AM"`` or ``"ICRP110-AF"`` (used in plot titles)."""
        return f"{'MRCP' if self.kind == 'mrcp' else 'ICRP110'}-{self.sex}"

    @property
    def height(self) -> float:
        """Phantom bounding-box height in cm."""
        b = self.bounds
        return float(b[1, 2] - b[0, 2])

    # --------------------------------------------------------- organ info
    def organ_table(self):
        """Organ list as a pandas DataFrame (id, name, group, density, volume, mass)."""
        import pandas as pd

        rows = [dict(id=o.id, name=o.name, group=o.group, density_g_cm3=o.density,
                     volume_cm3=o.volume, mass_g=o.mass) for o in self.organs.values()]
        return pd.DataFrame(rows).set_index("id").sort_index()

    def find(self, pattern: str) -> list[int]:
        """Organ IDs whose name matches ``pattern`` (case-insensitive regex search)."""
        import re

        r = re.compile(pattern, re.I)
        # names use "_" for spaces; also match patterns written with spaces (old style)
        return [u for u, o in self.organs.items()
                if r.search(o.name) or r.search(o.name.replace("_", " "))]

    def ids_in_groups(self, groups) -> list[int]:
        """Organ IDs that belong to one or more tissue groups (see ``TISSUE_GROUPS``)."""
        if isinstance(groups, str):
            groups = [groups]
        bad = {g for g in groups if g not in GROUP_COLORS}
        if bad:
            raise ValueError(f"Unknown group(s) {bad}; choose from {TISSUE_GROUPS}")
        groups = {GROUP_COLORS.canonical(g) for g in groups}  # old spellings accepted
        return [u for u, o in self.organs.items() if o.group in groups]

    # ------------------------------------------------------------- colors
    def colors_for(self, tags: np.ndarray, color_by: str = "group",
                   values: dict[int, float] | None = None, cmap="jet", norm=None):
        """RGBA colors for an array of organ IDs.

        ``color_by``: ``"group"`` (anatomical colors), ``"organ"`` (distinct color
        per organ), or ``"value"`` (use ``values={organ_id: value}`` with ``cmap``/``norm``).
        """
        import matplotlib as mpl
        from matplotlib.colors import to_rgba

        uniq, inv = np.unique(tags, return_inverse=True)
        if color_by == "group":
            lut = np.array([to_rgba(self.organs[u].color) if u in self.organs
                            else to_rgba("#bbbbbb") for u in uniq.tolist()])
        elif color_by == "organ":
            base = mpl.colormaps["tab20"].colors + mpl.colormaps["tab20b"].colors \
                + mpl.colormaps["tab20c"].colors
            pos = {u: i for i, u in enumerate(sorted(self.organs))}
            lut = np.array([to_rgba(base[(pos.get(u, 0) * 7) % len(base)])
                            for u in uniq.tolist()])
        elif color_by == "value":
            if values is None:
                raise ValueError("color_by='value' needs values={organ_id: value}")
            cm = mpl.colormaps[cmap] if isinstance(cmap, str) else cmap
            v = np.array([values.get(u, np.nan) for u in uniq.tolist()], float)
            if norm is None:
                norm = mpl.colors.Normalize(np.nanmin(v), np.nanmax(v))
            lut = cm(norm(v))
            lut[np.isnan(v)] = to_rgba("#d9d9d9")
        else:
            raise ValueError("color_by must be 'group', 'organ' or 'value'")
        return lut[inv.ravel()]

    # -------------------------------------------------------------- plots
    def plot_slice(self, axis="z", value=0.0, ax=None, **kw):
        """Planar cut at ``axis = value`` cm. See :func:`phitskit.plotting.plot_slice`."""
        from .plotting import plot_slice

        return plot_slice(self, axis=axis, value=value, ax=ax, **kw)

    def plot_orthogonal(self, point=(0.0, 0.0, 0.0), **kw):
        """Coronal, sagittal and transverse cuts. See :func:`phitskit.plotting.plot_orthogonal`."""
        from .plotting import plot_orthogonal

        return plot_orthogonal(self, point=point, **kw)

    def plot_projection(self, view="front", ax=None, **kw):
        """Shaded 3D-like view. See :func:`phitskit.plotting.plot_projection`."""
        from .plotting import plot_projection

        return plot_projection(self, view=view, ax=ax, **kw)

    def plot_3d(self, **kw):
        """Interactive 3D view (Plotly). See :func:`phitskit.interactive.plot_3d`."""
        from .interactive import plot_3d

        return plot_3d(self, **kw)

    def plot_organ_3d(self, organs, ax=None, **kw):
        """3D organ surfaces. See :func:`phitskit.plotting.plot_organ_3d`."""
        from .plotting import plot_organ_3d

        return plot_organ_3d(self, organs, ax=ax, **kw)
```
### MRCP (ICRP 145)

### phitskit.phantom.mrcp_phantom

```python
class mrcp_phantom(phantom_base):
    """An MRCP adult male (``"AM"``) or female (``"AF"``) phantom.

    Examples
    --------
    >>> import phitskit as pk
    >>> am = pk.load_mrcp("AM")                    # uses %PHITSPATH%
    >>> am = pk.load_mrcp("AM", phits_path="C:/phits")
    >>> am.plot_slice("z", 20)
    """

    kind = "mrcp"

    def __init__(self, mesh: tet_mesh, organs: dict[int, organ], sex: str = "AM",
                 files: dict[str, Path] | None = None):
        self.mesh = mesh
        self.organs = organs
        self.sex = sex
        self.files = files or {}
        for u in np.unique(mesh.tags).tolist():  # tags without a .cell entry
            if u not in self.organs:
                self.organs[u] = organ(id=u, name=f"organ_{u}")

    @classmethod
    def load(cls, sex: str = "AM", phits_path: str | os.PathLike | None = None,
             phantom_dir: str | os.PathLike | None = None, cache=True, verbose=True):
        """Load from a PHITS installation; same arguments as :func:`load_mrcp`."""
        f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
        mesh = tet_mesh.load(f["node"], f["ele"], cache=cache, verbose=verbose)
        organs = build_organ_table(f["cell"], f["material"])
        return cls(mesh, organs, sex=sex.upper(), files=f)

    def __repr__(self):
        b = self.mesh.bounds
        return (f"<mrcp_phantom {self.sex}: {self.mesh.n_tets:,} tetrahedra, "
                f"{self.mesh.n_nodes:,} nodes, {len(self.organs)} organs/tissues, "
                f"bbox x[{b[0,0]:.1f},{b[1,0]:.1f}] y[{b[0,1]:.1f},{b[1,1]:.1f}] "
                f"z[{b[0,2]:.1f},{b[1,2]:.1f}] cm>")

    @property
    def bounds(self) -> np.ndarray:
        """``[[xmin, ymin, zmin], [xmax, ymax, zmax]]`` in cm."""
        return self.mesh.bounds

    def tag_volumes(self) -> dict[int, float]:
        """Volume of every organ computed from the tetrahedra, ``{organ_id: cm³}``."""
        return self.mesh.tag_volumes()

    def mask(self, include=None, exclude=None, include_groups=None, exclude_groups=None):
        """Boolean mask over tetrahedra selected by organ IDs and/or tissue groups."""
        tags = self.mesh.tags
        m = np.ones(len(tags), bool)
        inc = list(include or []) + (self.ids_in_groups(include_groups) if include_groups else [])
        exc = list(exclude or []) + (self.ids_in_groups(exclude_groups) if exclude_groups else [])
        if inc:
            m &= np.isin(tags, inc)
        if exc:
            m &= ~np.isin(tags, exc)
        return m
```
### Voxel (ICRP 110)

### phitskit.voxel.voxel_phantom

```python
class voxel_phantom(phantom_base):
    """An ICRP 110 adult voxel phantom (``"AM"`` or ``"AF"``).

    ``labels[i, j, k]`` is the organ ID of the voxel whose lower corner is
    ``origin + (i, j, k) * spacing`` (cm). Outside voxels are 0.
    """

    kind = "voxel"

    def __init__(self, labels, spacing, origin, organs, sex="AM", files=None, geometry=None):
        self.labels = labels
        self.spacing = np.asarray(spacing, float)
        self.origin = np.asarray(origin, float)
        self.organs = organs
        self.sex = sex
        self.files = files or {}
        self.geometry = geometry or {}

    @classmethod
    def load(cls, sex="AM", phits_path=None, voxel_dir=None, cache=True, verbose=True):
        """Load from a PHITS installation; same arguments as :func:`load_voxel`."""
        f = voxel_files(sex, voxel_dir=voxel_dir, phits_path=phits_path)
        geo = read_voxel_input(f["inp"])
        labels = None
        cfile = None
        if cache:
            st = f["lattice"].stat()
            key = hashlib.md5(f"{f['lattice'].resolve()}|{st.st_size}|{st.st_mtime_ns}"
                              .encode()).hexdigest()[:12]
            folder = Path(cache) if isinstance(cache, (str, os.PathLike)) else cache_dir()
            folder.mkdir(parents=True, exist_ok=True)
            cfile = folder / f"ICRP110-{sex.upper()}_{key}.npz"
            if cfile.exists():
                if verbose:
                    print(f"[phitskit] loading cached voxels {cfile}")
                labels = np.load(cfile)["labels"]
        if labels is None:
            if verbose:
                print(f"[phitskit] reading {f['lattice'].name} (first time only) ...")
            labels = read_lattice(f["lattice"], geo["shape"])
            for u in geo["outside"]:
                labels[labels == u] = 0
            if cfile is not None:
                np.savez_compressed(cfile, labels=labels)
        dv = float(np.prod(geo["spacing"]))
        counts = np.bincount(labels.ravel(), minlength=max(ICRP110_ORGANS) + 1)
        organs = {}
        for u, c in sorted(geo["cells"].items()):
            organs[u] = organ(id=u, name=ICRP110_ORGANS.get(u, f"Organ_{u}"),
                              density=c["density"], volume=float(counts[u]) * dv
                              if u < len(counts) else 0.0)
        return cls(labels, geo["spacing"], geo["origin"], organs, sex=sex.upper(),
                   files=f, geometry=geo)

    # ------------------------------------------------------------ geometry
    def __repr__(self):
        b = self.bounds
        nx, ny, nz = self.labels.shape
        return (f"<voxel_phantom {self.sex} (ICRP 110): {nx}x{ny}x{nz} voxels of "
                f"{self.spacing[0]:.4f}x{self.spacing[1]:.4f}x{self.spacing[2]:.4f} cm, "
                f"{len(self.organs)} organs/tissues, bbox x[{b[0,0]:.1f},{b[1,0]:.1f}] "
                f"y[{b[0,1]:.1f},{b[1,1]:.1f}] z[{b[0,2]:.1f},{b[1,2]:.1f}] cm>")

    @property
    def bounds(self) -> np.ndarray:
        """``[[xmin, ymin, zmin], [xmax, ymax, zmax]]`` of the lattice in cm."""
        return np.vstack([self.origin, self.origin + self.spacing * self.labels.shape])

    @property
    def voxel_volume(self) -> float:
        """Volume of one voxel in cm³."""
        return float(np.prod(self.spacing))

    def tag_volumes(self) -> dict[int, float]:
        """Volume of every organ from voxel counts, ``{organ_id: cm³}``."""
        c = np.bincount(self.labels.ravel())
        return {u: float(c[u]) * self.voxel_volume for u in np.nonzero(c)[0].tolist() if u}

    def centers(self, axis: str) -> np.ndarray:
        """Voxel-center coordinates (cm) along ``axis`` (``"x"``, ``"y"`` or ``"z"``)."""
        a = "xyz".index(axis)
        return self.origin[a] + (np.arange(self.labels.shape[a]) + 0.5) * self.spacing[a]

    def index_of(self, axis: str, value: float) -> int:
        """Lattice index of the voxel plane containing coordinate ``value`` (clipped to the grid)."""
        a = "xyz".index(axis)
        i = int(np.floor((value - self.origin[a]) / self.spacing[a]))
        return int(np.clip(i, 0, self.labels.shape[a] - 1))

    def left_right_check(self, min_volume=0.5):
        """Volume of every organ on the phantom's right (x < 0) and left (x > 0) side.

        Paired organs (lungs, kidneys, thyroid lobes, ...) and midline organs should be close
        to symmetric; a large ratio in an organ that should be symmetric points to an error
        in a surface definition. Returns a pandas DataFrame sorted by asymmetry.
        """
        import pandas as pd

        xc = self.centers("x")
        right = np.bincount(self.labels[xc < 0].ravel(), minlength=65536)
        left = np.bincount(self.labels[xc > 0].ravel(), minlength=65536)
        dv = self.voxel_volume
        rows = []
        for u, o in self.organs.items():
            r, l_ = right[u] * dv, left[u] * dv
            if r + l_ < min_volume:
                continue
            rows.append(dict(id=u, name=o.name, right_cm3=r, left_cm3=l_,
                             left_over_right=l_ / r if r else np.inf))
        df = pd.DataFrame(rows).set_index("id")
        dev = np.abs(np.log(df["left_over_right"].replace(0, 1e-9).astype(float)))
        return df.assign(_dev=dev).sort_values("_dev", ascending=False).drop(columns="_dev")

    def mask_volume(self, include=None, exclude=None, include_groups=None, exclude_groups=None):
        """Boolean (nx, ny, nz) array of selected voxels (outside always excluded)."""
        sel = np.zeros(max(max(self.organs), int(self.labels.max())) + 1, bool)
        ids = list(include or []) + (self.ids_in_groups(include_groups) if include_groups else [])
        if ids:
            sel[ids] = True
        else:
            sel[list(self.organs)] = True
        exc = list(exclude or []) + (self.ids_in_groups(exclude_groups) if exclude_groups else [])
        if exc:
            sel[exc] = False
        sel[0] = False
        return sel[self.labels]
```
ORNL stylized phantoms are documented on ORNL phantoms and CSG.

#### Voxel readers

### phitskit.voxel.voxel_files

```python
def voxel_files(sex: str = "AM", voxel_dir=None, phits_path=None) -> dict[str, Path]:
    """Paths of the PHITS input and lattice file of an ICRP 110 voxel phantom."""
    sex = sex.upper()
    if sex not in _SEX:
        raise ValueError("sex must be 'AM' or 'AF'")
    d = Path(voxel_dir).expanduser() if voxel_dir else \
        find_phits_path(phits_path) / "sample" / "icrp" / "voxel"
    f = {"inp": d / f"{_SEX[sex]}.inp", "lattice": d / f"{_SEX[sex]}-lattice.inp"}
    missing = [str(p) for p in f.values() if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing voxel phantom files:\n  " + "\n  ".join(missing))
    return f
```
### phitskit.voxel.read_voxel_input

```python
def read_voxel_input(path) -> dict:
    """Parse the geometry of a PHITS voxel-phantom input (``male.inp`` / ``female.inp``).

    Returns a dict with ``shape`` (nx, ny, nz), ``spacing`` (dx, dy, dz) cm, ``origin``
    (lower corner, cm), ``cells`` ``{universe: {"cell", "mat", "density"}}``,
    ``outside`` (universe numbers of void cells), ``mat_names`` ``{mat: name}``,
    ``lattice_file`` and ``lines`` (1-based line ranges of the [Material],
    [Mat Name Color], organ-cell and [Volume] blocks, for ``infl:`` re-use).
    """
    path = Path(path)
    lines = path.read_text(errors="replace").splitlines()
    sec = _sections(lines)

    # ---- surfaces: plane positions
    surf = {}
    s0, s1 = sec["surface"]
    for l in lines[s0 + 1:s1]:
        t = l.split("$", 1)[0].split("#", 1)[0].split()
        if len(t) >= 3 and t[0].isdigit() and t[1].lower() in ("px", "py", "pz"):
            surf[int(t[0])] = (t[1].lower(), _num(t[2]))

    # ---- cells
    c0, c1 = sec["cell"]
    cells, outside = {}, []
    lat = None
    organ_first = organ_last = None
    for i in range(c0 + 1, c1):
        raw = lines[i]
        s = raw.split("$", 1)[0]
        if re.match(r"^\s*c\s", s, re.I) or not s.strip():
            continue
        m = re.match(r"^\s*(\d+)\s+(\d+)\s+(-?[0-9.Ee+-]+)?.*?\bu\s*=\s*(\d+)", s, re.I)
        if m and "lat" not in s.lower():
            u, mat = int(m.group(4)), int(m.group(2))
            if mat == 0:
                outside.append(u)
            else:
                cells[u] = {"cell": int(m.group(1)), "mat": mat,
                            "density": abs(float(m.group(3)))}
            organ_first = organ_first or i + 1
            organ_last = i + 1
            continue
        if re.search(r"\blat\s*=\s*1", s, re.I):
            geom = re.split(r"\b[a-z]+\s*=", s, maxsplit=1, flags=re.I)[0]
            toks = geom.split()
            planes = [abs(int(t)) for t in toks[2:] if re.fullmatch(r"-?\d+", t)]
            fill = None
            for j in range(i, min(i + 4, c1)):
                f = re.search(r"fill\s*=\s*(-?\d+)\s*:\s*(-?\d+)\s+(-?\d+)\s*:\s*(-?\d+)\s+"
                              r"(-?\d+)\s*:\s*(-?\d+)", lines[j], re.I)
                if f:
                    fill = [int(v) for v in f.groups()]
                    break
            infl = None
            for j in range(i, min(i + 5, c1)):
                g = re.search(r"infl:\s*\{\s*([^}]+?)\s*\}", lines[j], re.I)
                if g:
                    infl = g.group(1)
                    break
            lat = {"planes": planes, "fill": fill, "infl": infl, "line": i + 1}
    if lat is None or lat["fill"] is None:
        raise ValueError(f"{path}: no lat=1 cell with fill=a:b c:d e:f found")

    bounds = {"px": [], "py": [], "pz": []}
    for p in lat["planes"]:
        kind, val = surf[p]
        bounds[kind].append(val)
    lo = np.array([min(bounds[k]) for k in ("px", "py", "pz")])
    hi = np.array([max(bounds[k]) for k in ("px", "py", "pz")])
    f = lat["fill"]
    shape = (f[1] - f[0] + 1, f[3] - f[2] + 1, f[5] - f[4] + 1)
    spacing = hi - lo
    origin = lo - np.array([f[0], f[2], f[4]]) * spacing  # lattice index 0 sits at lo

    # ---- [Mat Name Color]
    mat_names = {}
    if "mat name color" in sec:
        a, b = sec["mat name color"]
        for l in lines[a + 1:b]:
            t = l.split("$", 1)[0].split()
            if len(t) >= 2 and t[0].lower() != "mat":
                r = re.fullmatch(r"\{?\s*(\d+)\s*-?\s*(\d+)?\s*\}?", t[0])
                if r:
                    lo_m = int(r.group(1))
                    hi_m = int(r.group(2)) if r.group(2) else lo_m
                    for mm in range(lo_m, hi_m + 1):
                        mat_names[mm] = t[1]

    rng = lambda name: (sec[name][0] + 2, sec[name][1]) if name in sec else None
    return {
        "shape": shape, "spacing": spacing, "origin": origin, "cells": cells,
        "outside": outside, "mat_names": mat_names, "lattice_file": lat["infl"],
        "lines": {"material": rng("material"), "mat name color": rng("mat name color"),
                  "organ cells": (organ_first, organ_last), "volume": rng("volume")},
    }
```
### phitskit.voxel.read_lattice

```python
def read_lattice(path, shape) -> np.ndarray:
    """Read lattice universe numbers into an (nx, ny, nz) uint16 array.

    PHITS fills a lattice with x varying fastest, then y, then z. Repeat notation
    (``n R``) is not used by the ICRP files and is not supported.
    """
    try:
        import pandas as pd

        a = pd.read_csv(path, sep=r"\s+", header=None, engine="c", dtype=np.float32,
                        names=range(64)).to_numpy().ravel()
        a = a[~np.isnan(a)].astype(np.int64)
    except ImportError:  # pragma: no cover
        a = np.array(Path(path).read_text().split(), np.int64)
    n = int(np.prod(shape))
    if a.size != n:
        raise ValueError(f"{path}: expected {n} lattice values {tuple(shape)}, found {a.size}")
    return a.reshape(shape[2], shape[1], shape[0]).transpose(2, 1, 0).astype(np.uint16).copy()
```
### phitskit.voxel.ICRP110_ORGANS

```python
# ICRP Publication 110, Annex A: organ identification numbers of the adult phantoms.
ICRP110_ORGANS = {
    1: "adrenal_left", 2: "adrenal_right", 3: "ET1_basal_cells", 4: "ET2_basal_cells",
    5: "oral_mucosa_tongue", 6: "oral_mucosa_lips_and_cheeks", 7: "trachea",
    8: "bronchi", 9: "blood_vessels_head", 10: "blood_vessels_trunk",
    11: "blood_vessels_arms", 12: "blood_vessels_legs",
    13: "humeri_upper_cortical", 14: "humeri_upper_spongiosa",
    15: "humeri_upper_medullary_cavity", 16: "humeri_lower_cortical",
    17: "humeri_lower_spongiosa", 18: "humeri_lower_medullary_cavity",
    19: "ulnae_and_radii_cortical", 20: "ulnae_and_radii_spongiosa",
    21: "ulnae_and_radii_medullary_cavity", 22: "wrists_and_hand_bones_cortical",
    23: "wrists_and_hand_bones_spongiosa", 24: "clavicles_cortical",
    25: "clavicles_spongiosa", 26: "cranium_cortical", 27: "cranium_spongiosa",
    28: "femora_upper_cortical", 29: "femora_upper_spongiosa",
    30: "femora_upper_medullary_cavity", 31: "femora_lower_cortical",
    32: "femora_lower_spongiosa", 33: "femora_lower_medullary_cavity",
    34: "tibiae_fibulae_patellae_cortical", 35: "tibiae_fibulae_patellae_spongiosa",
    36: "tibiae_fibulae_patellae_medullary_cavity", 37: "ankles_and_foot_bones_cortical",
    38: "ankles_and_foot_bones_spongiosa", 39: "mandible_cortical",
    40: "mandible_spongiosa", 41: "pelvis_cortical", 42: "pelvis_spongiosa",
    43: "ribs_cortical", 44: "ribs_spongiosa", 45: "scapulae_cortical",
    46: "scapulae_spongiosa", 47: "cervical_spine_cortical",
    48: "cervical_spine_spongiosa", 49: "thoracic_spine_cortical",
    50: "thoracic_spine_spongiosa", 51: "lumbar_spine_cortical",
    52: "lumbar_spine_spongiosa", 53: "sacrum_cortical", 54: "sacrum_spongiosa",
    55: "sternum_cortical", 56: "sternum_spongiosa", 57: "cartilage_head",
    58: "cartilage_trunk", 59: "cartilage_arms", 60: "cartilage_legs", 61: "brain",
    62: "breast_left_adipose", 63: "breast_left_glandular", 64: "breast_right_adipose",
    65: "breast_right_glandular", 66: "eye_lens_left", 67: "eye_bulb_left",
    68: "eye_lens_right", 69: "eye_bulb_right", 70: "gall_bladder_wall",
    71: "gall_bladder_contents", 72: "stomach_wall", 73: "stomach_contents",
    74: "small_intestine_wall", 75: "small_intestine_contents",
    76: "ascending_colon_wall", 77: "ascending_colon_contents",
    78: "transverse_colon_wall_right", 79: "transverse_colon_contents_right",
    80: "transverse_colon_wall_left", 81: "transverse_colon_contents_left",
    82: "descending_colon_wall", 83: "descending_colon_contents",
    84: "sigmoid_colon_wall", 85: "sigmoid_colon_contents", 86: "rectum_wall",
    87: "heart_wall", 88: "blood_in_heart_chamber", 89: "kidney_left_cortex",
    90: "kidney_left_medulla", 91: "kidney_left_pelvis", 92: "kidney_right_cortex",
    93: "kidney_right_medulla", 94: "kidney_right_pelvis", 95: "liver",
    96: "lung_left_blood", 97: "lung_left_tissue", 98: "lung_right_blood",
    99: "lung_right_tissue", 100: "lymphatic_nodes_ET", 101: "lymphatic_nodes_thoracic",
    102: "lymphatic_nodes_head", 103: "lymphatic_nodes_trunk", 104: "lymphatic_nodes_arms",
    105: "lymphatic_nodes_legs", 106: "muscle_head", 107: "muscle_trunk",
    108: "muscle_arms", 109: "muscle_legs", 110: "oesophagus", 111: "ovary_left",
    112: "ovary_right", 113: "pancreas", 114: "pituitary_gland", 115: "prostate",
    116: "RST_head", 117: "RST_trunk", 118: "RST_arms", 119: "RST_legs",
    120: "salivary_glands_parotid", 121: "salivary_glands_submaxillary_and_sublingual",
    122: "skin_head", 123: "skin_trunk", 124: "skin_arms", 125: "skin_legs",
    126: "spinal_cord", 127: "spleen", 128: "teeth", 129: "testis_left",
    130: "testis_right", 131: "thymus", 132: "thyroid", 133: "tongue", 134: "tonsils",
    135: "ureter_left", 136: "ureter_right", 137: "urinary_bladder_wall",
    138: "urinary_bladder_contents", 139: "uterus", 140: "air_inside_body",
    141: "skin_at_top_and_bottom",
}
```

(Page: https://rioagustian.github.io/phitskit/api/phantoms)

## ORNL phantoms and CSG geometry

### ORNL stylized phantoms

### phitskit.ornl.load_ornl

```python
def load_ornl(name="AMALE", ornl_dir=None, resolution=0.2, cache=True, verbose=True, file=None):
    """Load an ORNL stylized phantom from its PHITS input.

    Parameters
    ----------
    name : str or int
        ``"NEWB"``, ``"AGE01"``, ``"AGE05"``, ``"AGE10"``, ``"AGE15"``, ``"AFEMALE"``,
        ``"AMALE"``; aliases such as ``"newborn"``, ``5``, ``"AF"`` and ``"AM"`` also work.
    ornl_dir : str or path, optional
        Folder with one sub-folder per phantom (``<NAME>/<NAME>_phits.inp``). Defaults to
        the ``ORNL_PHANTOMS`` environment variable, then to the inputs bundled with phitskit
        (converted from the MCNP files of Krstić & Nikezić 2007; cite them, see
        ``phitskit/data/ornl/README.md``).
    resolution : float
        Voxel size (cm) of the cached voxelization used for 3D views and volumes.
        Planar cuts are evaluated directly from the surfaces.
    cache : bool or str or path
        Cache the voxelization (``True``: user cache folder; a path: that folder).
    verbose : bool
        Print progress and geometry-check messages.
    file : str or path, optional
        Use this PHITS input directly instead of looking it up in ``ornl_dir``.

    Returns
    -------
    ornl_phantom
    """
    return ornl_phantom.load(name, ornl_dir=ornl_dir, resolution=resolution, cache=cache,
                            verbose=verbose, file=file)
```
### phitskit.ornl.ornl_phantom

```python
class ornl_phantom(voxel_phantom):
    """An ORNL stylized phantom: CSG geometry plus a cached voxelization.

    Besides the :class:`~phitskit.voxel.voxel_phantom` attributes it holds ``model``
    (the evaluable :class:`~phitskit.csg.csg_model`), ``reference_volumes`` (the
    ``[Volume]`` section of the input) and ``check`` (overlap/gap statistics of the
    voxelization).
    """

    kind = "ornl"

    def __init__(self, labels, spacing, origin, organs, name, model, info, check, file):
        super().__init__(labels, spacing, origin, organs, sex=name, files={"inp": file})
        self.name = name
        self.model = model
        self.info = info
        self.check = check
        self.reference_volumes = info["volumes"]
        self.title = info["title"]

    @property
    def label(self) -> str:
        return f"ORNL-{self.name}"

    def __repr__(self):
        nx, ny, nz = self.labels.shape
        b = self.bounds
        return (f"<ornl_phantom {self.name} ({ORNL_PHANTOMS[self.name][1]}): "
                f"{len(self.organs)} organ cells, {len(self.model.surfaces)} surfaces, "
                f"voxelized {nx}x{ny}x{nz} at {self.spacing[0]:g} cm, "
                f"bbox x[{b[0,0]:.1f},{b[1,0]:.1f}] y[{b[0,1]:.1f},{b[1,1]:.1f}] "
                f"z[{b[0,2]:.1f},{b[1,2]:.1f}] cm>")

    # -------------------------------------------------------------- loading
    @classmethod
    def load(cls, name="AMALE", ornl_dir=None, resolution=0.2, cache=True, verbose=True,
             file=None):
        f = Path(file) if file else ornl_file(name, ornl_dir)
        canon = _canonical(name)
        info = parse_csg_input(f)
        model = info["model"]
        organ_cells = organ_cells_of(info)
        ids = [c.number for c in organ_cells]

        labels = origin = None
        cfile = None
        if cache:
            key = hashlib.md5(f.read_bytes() + f"{resolution}|{_CACHE_VERSION}".encode()
                              ).hexdigest()[:12]
            folder = Path(cache) if isinstance(cache, (str, os.PathLike)) else cache_dir()
            folder.mkdir(parents=True, exist_ok=True)
            cfile = folder / f"ORNL-{canon}_{key}.npz"
            if cfile.exists():
                if verbose:
                    print(f"[phitskit] loading cached voxelization {cfile}")
                d = np.load(cfile, allow_pickle=False)
                labels, origin = d["labels"], d["origin"]
                check = {k[6:]: d[k].item() for k in d.files if k.startswith("check_")}
                check = {k: (v if not isinstance(v, bytes) else v.decode()) for k, v in check.items()}
        if labels is None:
            if verbose:
                print(f"[phitskit] voxelizing {f.name} at {resolution} cm (first time only) ...")
            labels, origin, check = _voxelize(model, ids, resolution)
            if cfile is not None:
                np.savez_compressed(cfile, labels=labels, origin=origin,
                                    **{f"check_{k}": v for k, v in check.items()})
            if verbose and (check["overlap_voxels"] or check["undefined_voxels"]):
                print(f"[phitskit] geometry check: {check['overlap_voxels']} overlapping and "
                      f"{check['undefined_voxels']} undefined voxels. {check['overlap_pairs']}")

        spacing = np.full(3, float(resolution))
        dv = float(np.prod(spacing))
        counts = np.bincount(labels.ravel(), minlength=max(ids) + 1)
        organs = {}
        names_prev = ""
        for c in sorted(organ_cells, key=lambda c: c.line):
            nm = c.comment.strip() or f"cell {c.number}"
            if nm.lower() == "contents" and names_prev:
                nm = f"{names_prev} contents"
            names_prev = nm
            o = organ(id=c.number, name=nm, density=c.density, volume=float(counts[c.number]) * dv)
            o.group = ornl_group(nm, info["materials"].get(c.material, ""))
            organs[c.number] = o
        return cls(labels, spacing, origin, organs, canon, model, info, check, f)

    # -------------------------------------------------------------- exact cuts
    def slice_labels(self, axis="z", value=0.0, resolution=0.05):
        """Organ-ID image of the plane ``axis = value`` evaluated directly from the surfaces.

        Returns ``(labels2d, extent)`` with ``labels2d[row, col]`` for rows along the second
        in-plane axis (from its minimum) and ``extent`` for ``imshow(origin="lower")``.
        """
        ai = "xyz".index(axis)
        a, b = [i for i in range(3) if i != ai]
        lo, hi = self.bounds
        ua = np.arange(lo[a] + resolution / 2, hi[a], resolution)
        vb = np.arange(lo[b] + resolution / 2, hi[b], resolution)
        U, V = np.meshgrid(ua, vb)
        P = [None] * 3
        P[a], P[b] = U, V
        P[ai] = np.full_like(U, value)
        out = np.zeros(U.shape, np.uint16)
        m = self.model.evaluate(P[0], P[1], P[2], cells=list(self.organs))
        for n in self.organs:
            out[m[n] & (out == 0)] = n
        return out, (lo[a], lo[a] + len(ua) * resolution, lo[b], lo[b] + len(vb) * resolution)

    def refine_projection(self, lab, depth, view, extent, cells=None, substeps=8, span=1.5):
        """Re-evaluate the first surface along each ray of a voxel projection exactly.

        ``lab``/``depth``/``extent`` come from :func:`phitskit.render.voxel_project`. Rays
        are sampled from ``span`` voxels in front of the voxel hit to ``span`` voxels
        behind it in steps of 1/``substeps`` voxel, so organs thinner than a voxel (the
        ORNL skin, for example) are found again. Returns the refined ``(lab, depth)``.
        """
        from .render import VIEWS

        ua, usgn, va, da, dsgn = VIEWS[view]
        H, W = lab.shape
        u0, u1, v0, v1 = extent
        du, dv = (u1 - u0) / W, (v1 - v0) / H
        hit = lab >= 0
        rows, cols = np.nonzero(hit)
        if not len(rows):
            return lab, depth
        u = u0 + (cols + 0.5) * du
        v = v1 - (rows + 0.5) * dv
        d0 = depth[rows, cols]
        step = self.spacing[da] / substeps
        ids = list(cells) if cells is not None else list(self.organs)
        new_lab = np.full(len(rows), -1, np.int64)
        new_d = d0.copy()
        todo = np.ones(len(rows), bool)
        for t in np.arange(-span * substeps, span * substeps + 1) * step:
            if not todo.any():
                break
            idx = np.nonzero(todo)[0]
            P = [None] * 3
            P[ua] = u[idx] * usgn
            P[va] = v[idx]
            P[da] = (d0[idx] + t) * dsgn
            m = self.model.evaluate(P[0], P[1], P[2], cells=ids)
            for c in ids:
                got = m[c] & todo[idx]
                if got.any():
                    g = idx[got]
                    new_lab[g] = c
                    new_d[g] = d0[g] + t
                    todo[g] = False
        keep = new_lab >= 0
        lab = lab.copy()
        depth = depth.copy()
        lab[rows[keep], cols[keep]] = new_lab[keep]
        depth[rows[keep], cols[keep]] = new_d[keep]
        return lab, depth

    def volume_check(self):
        """Voxel volumes vs. the input's ``[Volume]`` section as a pandas DataFrame."""
        import pandas as pd

        rows = []
        for u, o in self.organs.items():
            ref = self.reference_volumes.get(u)
            rows.append(dict(id=u, name=o.name, voxel_cm3=o.volume, input_cm3=ref,
                             ratio=(o.volume / ref) if ref else np.nan))
        return pd.DataFrame(rows).set_index("id")
```
### phitskit.ornl.bundled_ornl_dir

```python
def bundled_ornl_dir() -> Path:
    """Folder of the ORNL phantom inputs shipped with phitskit (see its README for citations)."""
    return Path(__file__).resolve().parent / "data" / "ornl"
```
### phitskit.ornl.ornl_file

```python
def ornl_file(name: str, ornl_dir=None) -> Path:
    """Path of ``<ornl_dir>/<NAME>/<NAME>_phits.inp`` (case-insensitive).

    ``ornl_dir`` defaults to the ``ORNL_PHANTOMS`` environment variable, then to the
    inputs bundled with phitskit (:func:`bundled_ornl_dir`).
    """
    canon = _canonical(name)
    d = ornl_dir or os.environ.get("ORNL_PHANTOMS") or bundled_ornl_dir()
    d = Path(d).expanduser()
    if not d.is_dir():
        raise FileNotFoundError(f"ORNL phantom folder not found: {d}")
    want = canon.lower().replace("age0", "age0")
    for sub in d.iterdir():
        if sub.is_dir() and sub.name.lower() == want:
            for f in sub.iterdir():
                if f.name.lower() == f"{want}_phits.inp":
                    return f
    raise FileNotFoundError(f"{canon}: expected {d}/{canon}/{canon}_phits.inp")
```
### phitskit.ornl.ornl_group

```python
def ornl_group(name: str, material: str) -> str:
    """Tissue group of an ORNL cell from its comment and material comment."""
    n, m = name.lower(), material.lower()
    if "lung" in m or "lung" in n:
        return "lungs"
    if "skeleton" in m or "bone" in m:
        return "cortical_bone"
    rules = [
        ("skin", "skin"), ("breast", "breast"), ("brain", "brain/CNS"),
        ("thyroid", "glands"), ("thymus", "glands"), ("adrenal", "glands"),
        ("testes", "glands"), ("ovar", "glands"), ("uterus", "glands"),
        ("genitalia", "glands"),
        ("atrium", None), ("ventricle", None), ("heart", None),
        ("liver", "liver"), ("kidney", "kidneys"), ("spleen", "spleen"),
        ("pancreas", "pancreas"), ("bladder", None), ("esophagus", "GI_tract"),
        ("stomach", None), ("colon", None), ("intestine", None),
    ]
    for key, grp in rules:
        if key in n:
            if grp is not None:
                return grp
            contents = "content" in n
            if key in ("atrium", "ventricle", "heart"):
                return "blood" if contents else "heart"
            if key == "bladder" and "gall" not in n:
                return "urinary"
            return "GI_contents" if contents else "GI_tract"
    return _SOFT
```
### phitskit.ornl.organ_cells_of

```python
def organ_cells_of(info) -> list:
    """Cells of a parsed input that are body tissue (not void, outer void, air or source)."""
    mats = info["materials"]
    out = []
    for c in info["model"].cells.values():
        mcom = mats.get(c.material, "").strip().lower()
        if c.material in (0, -1) or "air" in mcom or mcom == "source":
            continue
        if "source" in c.comment.lower() or "outside" in c.comment.lower():
            continue
        out.append(c)
    return out
```
### phitskit.ornl.ORNL_PHANTOMS

```python
# canonical name -> (aliases, description)
ORNL_PHANTOMS = {
    "NEWB":    (("newborn", "new", "0", "00", "age00"), "Newborn"),
    "AGE01":   (("1", "01", "age1", "1y"), "1 year"),
    "AGE05":   (("5", "05", "age5", "5y"), "5 years"),
    "AGE10":   (("10", "age10", "10y"), "10 years"),
    "AGE15":   (("15", "age15", "15y"), "15 years"),
    "AFEMALE": (("af", "female", "adult_female", "adultfemale"), "Adult female"),
    "AMALE":   (("am", "male", "adult_male", "adultmale"), "Adult male"),
}
```
### Combinatorial (CSG) geometry

Evaluate PHITS/MCNP combinatorial (CSG) geometry in numpy.

Supports the surface cards used by stylized phantoms (``p px py pz s so sx sy sz sq gq
cx cy cz c/x c/y c/z kx ky kz tx ty tz``), ``[Transform]`` cards (``TRn``, *M* = 1 or -1),
and cell expressions with intersection (blank), union (``:``), parentheses and
complements (``#n``, ``#(...)``).

A surface function ``f(x, y, z)`` is negative on the surface's negative side, so the cell
token ``-n`` selects ``f_n < 0`` and ``n`` selects ``f_n > 0``.
### phitskit.csg.parse_csg_input

```python
def parse_csg_input(path) -> dict:
    """Parse the geometry of a PHITS input built from surfaces and cells.

    Returns ``{"model": csg_model, "materials": {mat: comment}, "volumes": {cell: cm3},
    "sections": {...}, "lines": [...], "title": str}``.
    """
    lines = open(path, encoding="latin-1").read().replace("\r", "").split("\n")
    sec = phits_sections(lines)
    num = lambda name: [(i + 1, lines[i]) for i in range(sec[name][0] + 1, sec[name][1])]

    transforms = {}
    if "transform" in sec:
        for txt, cm, no in _cards(num("transform"), first_token=r"^\s*\*?tr\d"):
            t = txt.split()
            m = re.match(r"^\*?tr(\d+)$", t[0], re.I)
            if not m:
                continue
            v = [float(a) for a in t[1:]]
            o = np.array(v[0:3])
            B = np.array(v[3:12]).reshape(3, 3) if len(v) >= 12 else np.eye(3)
            M = int(v[12]) if len(v) >= 13 else 1
            transforms[int(m.group(1))] = (o, B, M)

    surfaces = {}
    for txt, cm, no in _cards(num("surface"), first_token=r"^\s{0,4}\d"):
        t = txt.split()
        n = int(t[0].lstrip("*+"))
        tr = None
        if re.fullmatch(r"-?\d+", t[1]):
            tr = int(t[1])
            t = [t[0]] + t[2:]
        surfaces[n] = csg_surface(n, t[1].lower(), [float(a) for a in t[2:]], tr, cm)

    cells = {}
    for txt, cm, no in _cards(num("cell"), first_token=r"^\s{0,4}\d"):
        body = txt
        params = {}
        for m in re.finditer(r"\b([a-z:]+)\s*=\s*(\S+)", body, re.I):
            params[m.group(1).lower()] = m.group(2)
        body = re.split(r"\b[a-z:]+\s*=", body, maxsplit=1, flags=re.I)[0]
        t = body.split()
        n, mat = int(t[0]), int(t[1])
        if mat in (0, -1):
            dens, expr = None, " ".join(t[2:])
        else:
            dens, expr = abs(float(t[2])), " ".join(t[3:])
        cells[n] = csg_cell(n, mat, dens, expr, cm, params, no)

    mats = {}
    if "material" in sec:
        for txt, cm, no in _cards(num("material"), first_token=r"^\s{0,4}(mat\[|m\d)"):
            m = re.match(r"^(?:mat\[\s*(\d+)\s*\]|m(\d+))", txt, re.I)
            if m:
                mats[int(m.group(1) or m.group(2))] = cm

    vols = {}
    if "volume" in sec:
        for i, l in num("volume"):
            t = _strip(l)[0].split()
            if len(t) >= 2 and t[0].isdigit():
                try:
                    vols[int(t[0])] = float(t[1])
                except ValueError:
                    pass

    title = ""
    if "title" in sec:
        tl = [lines[i].strip() for i in range(sec["title"][0] + 1, sec["title"][1]) if lines[i].strip()]
        title = tl[0] if tl else ""
    return {"model": csg_model(surfaces, transforms, cells), "materials": mats,
            "volumes": vols, "sections": sec, "lines": lines, "title": title}
```
### phitskit.csg.csg_model

```python
# --------------------------------------------------------------------------- model
class csg_model:
    """Surfaces + transforms + cells of a PHITS input, evaluable on point arrays."""

    def __init__(self, surfaces, transforms, cells):
        self.surfaces: dict[int, csg_surface] = surfaces
        self.transforms: dict[int, tuple] = transforms
        self.cells: dict[int, csg_cell] = cells
        self._trees = {n: _parse_expr(c.expr) for n, c in cells.items()}

    def surface_value(self, n, x, y, z):
        s = self.surfaces[n]
        if s.tr is not None:
            o, R, m = self.transforms[s.tr]
            if m == 1:      # O is the auxiliary origin in main coordinates
                d = np.stack([x - o[0], y - o[1], z - o[2]], -1)
                q = d @ R.T
            else:           # O is the main origin in auxiliary coordinates
                q = np.stack([x, y, z], -1) @ R.T + o
            return s(q[..., 0], q[..., 1], q[..., 2])
        return s(x, y, z)

    def evaluate(self, x, y, z, cells=None):
        """Boolean membership ``{cell: mask}`` for the requested cells at points x, y, z."""
        cache_s, cache_c = {}, {}

        def sense(n):
            if n not in cache_s:
                cache_s[n] = self.surface_value(n, x, y, z) < 0
            return cache_s[n]

        def ev(node):
            op = node[0]
            if op == "surf":
                s = sense(abs(node[1]))
                return s if node[1] < 0 else ~s
            if op == "and":
                r = ev(node[1][0]).copy()
                for t in node[1][1:]:
                    r &= ev(t)
                return r
            if op == "or":
                r = ev(node[1][0]).copy()
                for t in node[1][1:]:
                    r |= ev(t)
                return r
            if op == "not":
                return ~ev(node[1])
            if op == "cellnot":
                return ~cell(node[1])
            raise ValueError(op)

        def cell(n):
            if n not in cache_c:
                cache_c[n] = ev(self._trees[n])
            return cache_c[n]

        return {n: cell(n) for n in (cells if cells is not None else self.cells)}
```
### phitskit.csg.csg_surface

```python
# --------------------------------------------------------------------------- surfaces
@dataclass
class csg_surface:
    """One surface card: ``number [tr] type params``."""

    number: int
    kind: str
    params: list
    tr: int | None = None
    comment: str = ""

    def __call__(self, x, y, z):
        """Surface function value at points (arrays, cm); < 0 on the negative side."""
        k, p = self.kind, self.params
        if k == "p":
            if len(p) == 4:
                a, b, c, d = p
            elif len(p) == 9:   # plane through three points
                P = np.array(p, float).reshape(3, 3)
                n = np.cross(P[1] - P[0], P[2] - P[0])
                d = n @ P[0]
                # MCNP: the origin is on the negative side (if not on the plane)
                if d < 0:
                    n, d = -n, -d
                a, b, c = n
            else:
                raise ValueError(f"surface {self.number}: p needs 4 or 9 numbers")
            return a * x + b * y + c * z - d
        if k in ("px", "py", "pz"):
            return {"px": x, "py": y, "pz": z}[k] - p[0]
        if k == "so":
            return x * x + y * y + z * z - p[0] ** 2
        if k == "s":
            return (x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2 - p[3] ** 2
        if k in ("sx", "sy", "sz"):
            u = {"sx": x, "sy": y, "sz": z}[k]
            v = {"sx": y * y + z * z, "sy": x * x + z * z, "sz": x * x + y * y}[k]
            return (u - p[0]) ** 2 + v - p[1] ** 2
        if k == "cx":
            return y * y + z * z - p[0] ** 2
        if k == "cy":
            return x * x + z * z - p[0] ** 2
        if k == "cz":
            return x * x + y * y - p[0] ** 2
        if k == "c/x":
            return (y - p[0]) ** 2 + (z - p[1]) ** 2 - p[2] ** 2
        if k == "c/y":
            return (x - p[0]) ** 2 + (z - p[1]) ** 2 - p[2] ** 2
        if k == "c/z":
            return (x - p[0]) ** 2 + (y - p[1]) ** 2 - p[2] ** 2
        if k in ("kx", "ky", "kz"):
            u0, t2 = p[0], p[1]
            sheet = p[2] if len(p) > 2 else 0
            a, b, u = {"kx": (y, z, x), "ky": (x, z, y), "kz": (x, y, z)}[k]
            f = a * a + b * b - t2 * (u - u0) ** 2
            if sheet:  # one sheet only: points on the other side are 'outside' (positive)
                f = np.where(np.sign(u - u0) == np.sign(sheet), f, np.abs(f) + 1e-12)
            return f
        if k == "sq":
            A, B, C, D, E, F, G, x0, y0, z0 = p
            dx, dy, dz = x - x0, y - y0, z - z0
            return A * dx * dx + B * dy * dy + C * dz * dz + 2 * (D * dx + E * dy + F * dz) + G
        if k == "gq":
            A, B, C, D, E, F, G, H, J, K = p
            return (A * x * x + B * y * y + C * z * z + D * x * y + E * y * z + F * z * x
                    + G * x + H * y + J * z + K)
        if k in ("tx", "ty", "tz"):
            x0, y0, z0, A, B, C = p
            dx, dy, dz = x - x0, y - y0, z - z0
            axial, r2 = {"tx": (dx, dy * dy + dz * dz), "ty": (dy, dx * dx + dz * dz),
                         "tz": (dz, dx * dx + dy * dy)}[k]
            return axial ** 2 / B ** 2 + (np.sqrt(r2) - A) ** 2 / C ** 2 - 1.0
        raise NotImplementedError(f"surface type '{k}' (surface {self.number})")
```
### phitskit.csg.csg_cell

```python
@dataclass
class csg_cell:
    """One cell card."""

    number: int
    material: int
    density: float | None
    expr: str
    comment: str = ""
    params: dict = field(default_factory=dict)
    line: int = 0
```
### phitskit.csg.phits_sections

```python
# --------------------------------------------------------------------------- reading
def phits_sections(lines):
    """``{section_name_lower: (header_index, end_index_exclusive)}`` (0-based) of a PHITS input."""
    heads = [(i, re.match(r"^\s*\[\s*([^\]]+?)\s*\]", l).group(1).lower())
             for i, l in enumerate(lines) if re.match(r"^\s*\[\s*[^\]]+\]", l)]
    out = {}
    for k, (i, name) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out
```

(Page: https://rioagustian.github.io/phitskit/api/ornl)

## Plotting

### phitskit.plotting.plot_slice

```python
def plot_slice(ph, axis="z", value=0.0, ax=None, color_by="group", values=None,
               cmap="jet", log=False, value_label="value", include=None, exclude=None,
               include_groups=None, exclude_groups=None, legend=True, edges=False,
               title=True, slice_resolution=0.1, outlines=None, outline_level="organ"):
    """Planar cut through a phantom at ``axis = value`` (cm).

    For an MRCP phantom every tetrahedron crossed by the plane becomes a filled triangle or
    quadrilateral, so the cut is exact. For a voxel phantom the plane of voxels containing
    ``value`` is drawn without interpolation. For an ORNL stylized phantom the plane is
    evaluated directly from the PHITS surfaces at ``slice_resolution``. Transverse cuts (``axis="z"``) are shown with
    anterior up.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    axis : {"x", "y", "z"}
        Normal of the cutting plane: ``"x"`` sagittal, ``"y"`` coronal, ``"z"`` transverse.
    value : float
        Plane position in cm.
    ax : matplotlib.axes.Axes, optional
        Axes to draw into; a new figure is created if omitted.
    color_by : {"group", "organ", "value"}
        ``"group"``: anatomical color of the tissue group; ``"organ"``: a distinct color
        per organ ID; ``"value"``: color by ``values`` through ``cmap``.
    values : dict[int, float], optional
        Scalar per organ ID for ``color_by="value"``, e.g. organ doses from
        :func:`phitskit.values_from_tally`. Organs without a value are drawn gray.
    cmap : str or Colormap
        Color map for ``color_by="value"``.
    log : bool
        Logarithmic color scale for ``color_by="value"``.
    value_label : str
        Color-bar label for ``color_by="value"``.
    include, exclude : list of int, optional
        Organ IDs to keep / remove (e.g. from ``ph.find("Liver")``).
    include_groups, exclude_groups : list of str, optional
        Tissue groups to keep / remove (see ``phitskit.TISSUE_GROUPS``).
    legend : bool
        Show the tissue-group legend (``color_by="group"``).
    edges : bool
        Outline every tetrahedron cut (MRCP only), useful to inspect the mesh.
    title : bool or str
        Automatic title, a custom title, or ``False`` for none.
    slice_resolution : float
        Pixel size in cm for ORNL (CSG) phantoms, whose cuts are evaluated directly from
        the surfaces. Ignored for MRCP and voxel phantoms.
    outlines : bool, optional
        Draw the region outlines (:func:`plot_outlines`). Default: on for
        ``color_by="value"`` (where neighboring organs can get the same color), else off.
    outline_level : {"organ", "group", "body"}
        Which boundaries to outline (see :func:`slice_outlines`).

    Returns
    -------
    matplotlib.axes.Axes

    Examples
    --------
    >>> am.plot_slice("z", 46)                                   # transverse cut through the heart
    >>> am.plot_slice("x", 3.5, color_by="organ", legend=False)  # sagittal cut, one color per organ
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 6))
    norm = _value_norm(values, log) if color_by == "value" else None
    if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
        tags, (a, b) = _voxel_slice(ph, ax, axis, value, color_by, values, cmap, norm,
                                    include, exclude, include_groups, exclude_groups,
                                    slice_resolution)
    else:
        poly, tags, _, (a, b) = ph.mesh.slice(axis, value, mask=ph.mask(
            include, exclude, include_groups, exclude_groups))
        col = ph.colors_for(tags, color_by=color_by, values=values, cmap=cmap, norm=norm)
        pc = PolyCollection(poly, facecolors=col, edgecolors=col if not edges else "0.2",
                            linewidths=0.05 if edges else 0.15, antialiased=False)
        ax.add_collection(pc)
    if outlines or (outlines is None and color_by == "value"):
        plot_outlines(ph, axis, value, ax, level=outline_level, resolution=slice_resolution)
    bmin, bmax = ph.bounds
    ia, ib = "xyz".index(a), "xyz".index(b)
    ax.set_xlim(bmin[ia], bmax[ia])
    ax.set_ylim(bmin[ib], bmax[ib])
    if axis == "z":            # radiological convention: anterior up -> flip y
        ax.invert_yaxis()
    ax.set_aspect("equal")
    ax.set_xlabel(_AXNAME[a])
    ax.set_ylabel(_AXNAME[b])
    _set_title(ax, title, f"{_label(ph)}  {_PLANE[axis]} cut, {axis} = {value:g} cm")
    _legend_or_cbar(ph, ax, tags, color_by, legend,
                    (cmap, norm, value_label) if color_by == "value" else None)
    return ax
```
### phitskit.plotting.plot_outlines

```python
def plot_outlines(ph, axis="z", value=0.0, ax=None, level="organ", resolution=0.1,
                  swap=False, halo=True, title=False, **style):
    """Draw the region outlines of :func:`slice_outlines` on ``ax`` (for example over a dose
    map). ``swap=True`` puts the second in-plane axis horizontal. ``style`` overrides
    :data:`OUTLINE_STYLE` (``color``, ``linewidth``, ``alpha``, ...), e.g. ``color="black"``.
    ``halo`` draws a thin dark edge under each line (:data:`OUTLINE_HALO`; ``False`` for none,
    or a dict of ``Stroke`` arguments) so white lines stay visible on light colors.
    ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own text.
    Returns the ``LineCollection``."""
    from matplotlib import patheffects as pe
    from matplotlib.collections import LineCollection

    if ax is None:
        ax = plt.gca()
    seg, _ = slice_outlines(ph, axis, value, level, resolution)
    if swap:
        seg = seg[:, :, ::-1]
    lc = LineCollection(seg, **(OUTLINE_STYLE | style))
    if halo:
        h = OUTLINE_HALO | (halo if isinstance(halo, dict) else {})
        lc.set_path_effects([pe.Stroke(**h), pe.Normal()])
    ax.add_collection(lc, autolim=False)
    _set_title(ax, title, f"{_label(ph)}  {_PLANE[axis]} outlines, {axis} = {value:g} cm")
    return lc
```
### phitskit.plotting.slice_outlines

```python
def slice_outlines(ph, axis="z", value=0.0, level="organ", resolution=0.1):
    """Boundaries of the regions of a phantom in the plane ``axis = value``.

    Parameters
    ----------
    ph : mrcp_phantom, voxel_phantom or ornl_phantom
    axis, value : the cutting plane, as :func:`plot_slice`.
    level : ``"organ"`` (every region boundary), ``"group"`` (between tissue groups) or
        ``"body"`` (the skin outline only).
    resolution : pixel size [cm] for ORNL (CSG) phantoms, evaluated from the surfaces.

    Returns
    -------
    segments : (N, 2, 2) array of line segments in the in-plane coordinates ``(a, b)``.
    plane_axes : the two in-plane axis names, e.g. ``("x", "z")``.

    For an MRCP phantom the outlines are exact: the edges of the cut polygons between
    tetrahedra of different regions (or facing outside). Voxel and ORNL phantoms give the
    pixel edges of the plane.
    """
    axis = axis.lower()
    a, b = [c for c in "xyz" if c != axis]
    if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
        lo, hi = ph.bounds
        ia, ib = "xyz".index(a), "xyz".index(b)
        if hasattr(ph, "slice_labels"):
            lab2d, ext = ph.slice_labels(axis, value, resolution=resolution)
            lab = lab2d.T
        else:
            lab = np.take(ph.labels, ph.index_of(axis, value), axis="xyz".index(axis))
            ext = (lo[ia], hi[ia], lo[ib], hi[ib])
        ea = np.linspace(ext[0], ext[1], lab.shape[0] + 1)
        eb = np.linspace(ext[2], ext[3], lab.shape[1] + 1)
        return _grid_segments(_outline_keys(ph, lab, level), ea, eb), (a, b)
    poly, tags, _, (a, b) = ph.mesh.slice(axis, value)
    if not len(poly):
        return np.zeros((0, 2, 2)), (a, b)
    keys = _outline_keys(ph, tags, level)
    p0 = poly
    p1 = np.roll(poly, -1, axis=1)
    seg = np.stack([p0, p1], 2).reshape(-1, 2, 2)                   # 4 edges per polygon
    k = np.repeat(keys, 4)
    ok = np.any(np.abs(seg[:, 0] - seg[:, 1]) > 1e-9, axis=1)      # triangles: drop the 0 edge
    seg, k = seg[ok], k[ok]
    r = np.round(seg, 5)
    swap = (r[:, 0, 0] > r[:, 1, 0]) | ((r[:, 0, 0] == r[:, 1, 0]) & (r[:, 0, 1] > r[:, 1, 1]))
    r[swap] = r[swap][:, ::-1]
    _, inv, cnt = np.unique(r.reshape(-1, 4), axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    kmin = np.full(len(cnt), np.iinfo(np.int64).max)
    kmax = np.full(len(cnt), np.iinfo(np.int64).min)
    np.minimum.at(kmin, inv, k)
    np.maximum.at(kmax, inv, k)
    draw = (cnt == 1) | (kmin != kmax)
    if level == "body":
        draw = cnt == 1                       # every tetrahedron is inside the body
    first = np.unique(inv, return_index=True)[1]
    sel = first[draw]
    return seg[sel], (a, b)
```
### phitskit.plotting.plot_orthogonal

```python
def plot_orthogonal(ph, point=(0.0, 0.0, 0.0), color_by="group", figsize=(14, 7.5),
                    legend=True, title=True, **kw):
    """Coronal, sagittal and transverse cuts through one point, side by side.

    Dashed lines in the coronal and sagittal panels mark where the other cuts lie.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    point : tuple of float
        ``(x, y, z)`` in cm.
    color_by : {"group", "organ", "value"}
        See :func:`plot_slice`.
    figsize : tuple of float
        Figure size in inches.
    legend : bool
        Show the tissue-group legend next to the transverse panel.
    title : bool or str
        Automatic title on each panel, one custom title for the figure, or ``False`` for none.
    **kw
        Passed to :func:`plot_slice` (e.g. ``values``, ``exclude_groups``).

    Returns
    -------
    matplotlib.figure.Figure
    """
    x, y, z = point
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 0.75, 1.25], wspace=0.35)
    if isinstance(title, str):
        fig.suptitle(title)
        title = False
    axc, axs, axt = (fig.add_subplot(gs[i]) for i in range(3))
    plot_slice(ph, "y", y, ax=axc, color_by=color_by, legend=False, title=title, **kw)
    plot_slice(ph, "x", x, ax=axs, color_by=color_by, legend=False, title=title, **kw)
    plot_slice(ph, "z", z, ax=axt, color_by=color_by, legend=False, title=title, **kw)
    for a, v in ((axc, None),):
        a.axhline(z, color="k", lw=0.6, ls="--")
        a.axvline(x, color="k", lw=0.6, ls="--")
    axs.axhline(z, color="k", lw=0.6, ls="--")
    axs.axvline(y, color="k", lw=0.6, ls="--")
    if legend and color_by == "group":
        group_legend(axt, {o.group for o in ph.organs.values()})
    return fig
```
### phitskit.plotting.plot_projection

```python
def plot_projection(ph, view="front", ax=None, color_by="group", values=None, cmap="jet",
                    log=False, value_label="value", include=None, exclude=None,
                    include_groups=None, exclude_groups=None, pixel=0.25, shading=True,
                    legend=True, title=True, background="white"):
    """Shaded orthographic 3D-like view of the selected tissues.

    The first surface of the selection seen along the viewing direction is drawn and shaded
    with a light from the upper left. MRCP: a z-buffer of the boundary triangles of the
    selected tetrahedra, shaded with their true normals. Voxel: first voxel hit along each
    grid line, shaded with normals of the smoothed depth map. Remove outer tissues to reveal
    the anatomy, e.g.
    ``exclude_groups=["skin", "muscle", "adipose/RST", "breast", "lymph_nodes", "air"]``.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    view : {"front", "back", "left", "right"}
        Viewing side. ``"left"`` means the viewer stands on the phantom's left (+x).
        In the front view the phantom's right side is on the image left.
    ax : matplotlib.axes.Axes, optional
    color_by : {"group", "organ", "value"}
        ``"group"``: anatomical color of the tissue group; ``"organ"``: a distinct color
        per organ ID; ``"value"``: color by ``values`` through ``cmap``.
    values : dict[int, float], optional
        Scalar per organ ID for ``color_by="value"``, e.g. organ doses from
        :func:`phitskit.values_from_tally`. Organs without a value are drawn gray.
    cmap : str or Colormap
        Color map for ``color_by="value"``.
    log : bool
        Logarithmic color scale for ``color_by="value"``.
    value_label : str
        Color-bar label for ``color_by="value"``.
    include, exclude : list of int, optional
        Organ IDs to keep / remove (e.g. from ``ph.find("Liver")``).
    include_groups, exclude_groups : list of str, optional
        Tissue groups to keep / remove (see ``phitskit.TISSUE_GROUPS``).
    pixel : float
        Image pixel size in cm (MRCP only; voxel views use the voxel size).
    shading : bool
        Apply lighting; ``False`` gives flat colors.
    legend : bool
        Legend of the tissue groups shown.
    title : bool or str
        Automatic title, a custom title, or ``False`` for none.
    background : str
        Background color.

    Returns
    -------
    matplotlib.axes.Axes

    Examples
    --------
    >>> am.plot_projection("front")                                        # skin
    >>> am.plot_projection("left", include_groups=["Cortical bone", "Spongiosa"])  # skeleton
    """
    import matplotlib as mpl
    from matplotlib.colors import to_rgba

    if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
        from .render import voxel_project

        sel = ph.mask_volume(include, exclude, include_groups, exclude_groups)
        if not sel.any():
            raise ValueError("selection is empty")
        lab, depth, normal, (u0, u1, v0, v1) = voxel_project(
            np.where(sel, ph.labels, 0), ph.spacing, ph.origin, view=view)
        if hasattr(ph, "refine_projection"):   # CSG phantom: exact first surface per ray
            ids = np.unique(ph.labels[sel]).tolist()
            lab, depth = ph.refine_projection(lab, depth, view, (u0, u1, v0, v1),
                                              cells=[i for i in ids if i])
    else:
        m = ph.mask(include, exclude, include_groups, exclude_groups)
        if not m.any():
            raise ValueError("selection is empty")
        lab, depth, normal, (u0, u1, v0, v1) = project(
            ph.mesh.nodes, ph.mesh.tets[m], ph.mesh.tags[m], view=view, pixel=pixel)
    filled = lab >= 0
    uniq = np.unique(lab[filled])
    norm = _value_norm(values, log) if color_by == "value" else None
    lut = ph.colors_for(uniq, color_by=color_by, values=values, cmap=cmap, norm=norm)
    rgb = np.zeros(lab.shape + (4,))
    rgb[...] = to_rgba(background)
    rgb[filled] = lut[np.searchsorted(uniq, lab[filled])]
    if shading:
        rgb = shade(rgb, normal, filled)
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 9))
    ax.imshow(rgb, extent=(u0, u1, v0, v1), origin="upper", interpolation="antialiased",
              aspect="auto")
    ua, usgn, va, _, _ = VIEWS[view]
    ax.set_xlabel("xyz"[ua] + " (cm)")
    ax.set_ylabel("xyz"[va] + " (cm)")
    if usgn < 0:  # image axis is -coordinate: label ticks with the true coordinate
        ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda t, _: f"{0.0 - t:g}"))
    ax.set_aspect("equal")
    _set_title(ax, title, f"{_label(ph)}, {view} view")
    _legend_or_cbar(ph, ax, uniq, color_by, legend,
                    (cmap, norm, value_label) if color_by == "value" else None)
    return ax
```
### phitskit.plotting.plot_organ_3d

```python
def plot_organ_3d(ph, organs, ax=None, color_by="group", alpha=1.0, max_faces=300_000,
                  elev=10, azim=-60, seed=0, title=False):
    """3D surfaces of one or more organs with matplotlib's ``Poly3DCollection``.

    MRCP: boundary triangles of each organ's tetrahedra. Voxel: exposed voxel faces.
    Best for single organs or small groups; very large surfaces are randomly thinned to
    ``max_faces`` per organ.

    Parameters
    ----------
    ph : mrcp_phantom or voxel_phantom
    organs : int, str or list
        Organ IDs, name patterns (case-insensitive regular expressions, e.g. ``"^Liver"``,
        ``"Kidney"``) or tissue-group names (e.g. ``"Lungs"``), in any mix.
    ax : mpl_toolkits.mplot3d.axes3d.Axes3D, optional
        3D axes; created if omitted.
    color_by : {"group", "organ"}
        Color scheme.
    alpha : float
        Surface opacity.
    max_faces : int
        Maximum number of faces drawn per organ.
    elev, azim : float
        Initial camera elevation and azimuth in degrees.
    seed : int
        Random seed for face thinning.
    title : bool or str
        ``False`` (default) for no title, ``True`` for an automatic one, or your own text.

    Returns
    -------
    mpl_toolkits.mplot3d.axes3d.Axes3D

    Examples
    --------
    >>> am.plot_organ_3d(["^Liver", "Kidney", "Spleen"])
    """
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from .organs import TISSUE_GROUPS

    if isinstance(organs, (str, int)):
        organs = [organs]
    ids = []
    for o in organs:
        if isinstance(o, (int, np.integer)):
            ids.append(int(o))
        elif o in TISSUE_GROUPS:
            ids += ph.ids_in_groups(o)
        else:
            ids += ph.find(o)
    if not ids:
        raise ValueError(f"No organ matches {organs}")
    if ax is None:
        fig = plt.figure(figsize=(7, 7))
        ax = fig.add_subplot(projection="3d")
    rng = np.random.default_rng(seed)
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for u in sorted(set(ids)):
        if getattr(ph, "kind", "mrcp") in ("voxel", "ornl"):
            from .render import voxel_surface

            msk = ph.labels == u
            if not msk.any():
                continue
            ii = np.argwhere(msk)
            a0, a1 = ii.min(0), ii.max(0) + 1
            sub_origin = ph.origin + a0 * ph.spacing
            tri = voxel_surface(msk[a0[0]:a1[0], a0[1]:a1[1], a0[2]:a1[2]],
                                ph.spacing, sub_origin)
        else:
            mask = ph.mesh.tags == u
            if not mask.any():
                continue
            tri = ph.mesh.nodes[ph.mesh.boundary_faces(mask)]
        if len(tri) > max_faces:
            tri = tri[rng.choice(len(tri), max_faces, replace=False)]
        col = ph.colors_for(np.array([u]), color_by=color_by)[0]
        # simple head-light shading
        nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
        light = np.array([np.cos(np.radians(azim)), np.sin(np.radians(azim)), 0.6])
        light /= np.linalg.norm(light)
        f = 0.35 + 0.65 * np.abs(nrm @ light)
        fc = np.tile(col, (len(tri), 1))
        fc[:, :3] *= f[:, None]
        fc[:, 3] = alpha
        ax.add_collection3d(Poly3DCollection(tri, facecolors=fc, edgecolors="none"))
        lo = np.minimum(lo, tri.reshape(-1, 3).min(0))
        hi = np.maximum(hi, tri.reshape(-1, 3).max(0))
    ctr, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(ctr[0] - r, ctr[0] + r)
    ax.set_ylim(ctr[1] - r, ctr[1] + r)
    ax.set_zlim(ctr[2] - r, ctr[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("x (cm)")
    ax.set_ylabel("y (cm)")
    ax.set_zlabel("z (cm)")
    _set_title(ax, title, f"{_label(ph)}: " + ", ".join(display_label(o) for o in organs))
    return ax
```
### phitskit.interactive.plot_3d

```python
def plot_3d(ph, include=None, exclude=None, include_groups=None, exclude_groups=None,
            color_by="group", values=None, cmap="Viridis", log=False, value_label="value",
            per_organ=None, opacity=None, resolution=None, show_axes=False,
            view="front", height=750, width=None, title=True):
    """Interactive 3D view of a phantom: rotate with the mouse, zoom with the wheel.

    Each tissue group (or organ) is one Plotly ``Mesh3d`` trace, so clicking a legend
    entry hides or shows it, and hovering shows the organ name.

    Parameters
    ----------
    ph : mrcp_phantom, voxel_phantom or ornl_phantom
    include, exclude, include_groups, exclude_groups
        Tissue selection, as in :func:`phitskit.plot_projection`.
    color_by : {"group", "organ", "value"}
        Color scheme. ``"organ"`` and ``"value"`` draw one trace per organ.
    values : dict[int, float], optional
        Per-organ values for ``color_by="value"`` (e.g. organ doses).
    cmap : str
        Plotly color-scale name for ``color_by="value"``.
    log : bool
        Logarithmic color scale for ``color_by="value"``.
    value_label : str
        Color-bar title for ``color_by="value"``.
    per_organ : bool, optional
        One trace per organ instead of per tissue group (default for ``"organ"``/``"value"``).
    opacity : float or dict, optional
        Surface opacity, or ``{group_or_organ_name: opacity}``; e.g.
        ``{"Skin": 0.15}`` shows the organs through a translucent skin.
    resolution : float, optional
        Simplification grid in cm (default 0.6 for MRCP, 0.4 for voxel/ORNL). Smaller is
        more detailed but heavier in the browser.
    show_axes : bool
        Show the x/y/z axes and grid.
    view : {"front", "back", "left", "right", "top"}
        Initial camera direction.
    height, width : int
        Figure size in pixels.
    title : bool or str
        Automatic title, a custom title, or ``False``.

    Returns
    -------
    plotly.graph_objects.Figure
        Call ``.show()`` to display it, or ``.write_html(path)`` to save it.

    Examples
    --------
    >>> fig = pk.plot_3d(am, exclude_groups=["muscle", "adipose/RST", "breast"],
    ...                  opacity={"skin": 0.12})
    >>> fig.show()
    """
    try:
        import plotly.graph_objects as go
        from plotly.colors import sample_colorscale
    except ImportError as e:  # pragma: no cover
        raise ImportError("plot_3d needs plotly: pip install plotly") from e
    from matplotlib.colors import to_hex

    if per_organ is None:
        per_organ = color_by in ("organ", "value")
    meshes = organ_meshes(ph, include, exclude, include_groups, exclude_groups,
                          per_organ=per_organ, resolution=resolution)
    if not meshes:
        raise ValueError("selection is empty")

    vmin = vmax = None
    if color_by == "value":
        if values is None:
            raise ValueError("color_by='value' needs values={organ_id: value}")
        v = np.array([x for x in values.values() if x is not None and np.isfinite(x)
                      and (x > 0 or not log)], float)
        vmin, vmax = (np.log10(v.min()), np.log10(v.max())) if log else (v.min(), v.max())

    traces = []
    for k, m in enumerate(meshes):
        u = m["ids"][0]
        if color_by == "group":
            col = ph.organs[u].color
        elif color_by == "organ":
            col = to_hex(ph.colors_for(np.array([u]), color_by="organ")[0])
        else:
            val = values.get(u)
            if val is None or not np.isfinite(val) or (log and val <= 0):
                col = "#d9d9d9"
            else:
                t = ((np.log10(val) if log else val) - vmin) / ((vmax - vmin) or 1)
                col = sample_colorscale(cmap, [float(np.clip(t, 0, 1))])[0]
        op = (label_dict(opacity).get(m["name"], 1.0) if isinstance(opacity, dict)
              else (opacity or 1.0))
        names = sorted({display_label(ph.organs[i].name) for i in m["ids"]})
        shown = display_label(m["name"])
        hover = shown if per_organ else (shown + "<br>" + "<br>".join(names[:12])
                                             + ("<br>…" if len(names) > 12 else ""))
        if color_by == "value" and values.get(u) is not None:
            hover += f"<br>{value_label}: {values[u]:.3g}"
        vtx, f = m["verts"], m["faces"]
        traces.append(go.Mesh3d(
            x=vtx[:, 0], y=vtx[:, 1], z=vtx[:, 2], i=f[:, 0], j=f[:, 1], k=f[:, 2],
            color=col, opacity=op, name=shown, showlegend=True,
            hovertemplate=hover.replace("%", "%%") + "<extra></extra>",
            flatshading=False,
            lighting=dict(ambient=0.45, diffuse=0.75, specular=0.25, roughness=0.55, fresnel=0.1),
            lightposition=dict(x=-1000, y=-2000, z=3000)))
    if color_by == "value":
        ticks = dict(title=("log₁₀ " if log else "") + value_label)
        traces.append(go.Scatter3d(x=[None], y=[None], z=[None], mode="markers",
                                   marker=dict(colorscale=cmap, cmin=vmin, cmax=vmax,
                                               color=[vmin], showscale=True, colorbar=ticks),
                                   showlegend=False, hoverinfo="skip"))
    eye = {"front": (0, -2.0, 0.25), "back": (0, 2.0, 0.25), "left": (2.0, 0, 0.25),
           "right": (-2.0, 0, 0.25), "top": (0, -0.3, 2.2)}[view]
    ax = dict(visible=show_axes, showbackground=False)
    label = getattr(ph, "label", "phantom")
    fig = go.Figure(traces)
    fig.update_layout(
        title=(title if isinstance(title, str) else (f"{label}: drag to rotate, scroll to zoom,"
                                                     " click legend to hide" if title else None)),
        scene=dict(aspectmode="data", xaxis=dict(title="x (cm)", **ax),
                   yaxis=dict(title="y (cm)", **ax), zaxis=dict(title="z (cm)", **ax),
                   camera=dict(eye=dict(x=eye[0], y=eye[1], z=eye[2]), up=dict(x=0, y=0, z=1))),
        height=height, width=width, margin=dict(l=0, r=0, t=40 if title else 0, b=0),
        legend=dict(itemsizing="constant", bgcolor="rgba(255,255,255,0.7)"),
        font=dict(family="Times New Roman, serif"), paper_bgcolor="white")
    return fig
```
### phitskit.interactive.organ_meshes

```python
def organ_meshes(ph, include=None, exclude=None, include_groups=None, exclude_groups=None,
                 per_organ=False, resolution=None):
    """Surface meshes of the selected tissues.

    Returns a list of dicts ``{"ids", "name", "verts", "faces"}``, one per tissue group
    (default) or per organ (``per_organ=True``).
    """
    kind = getattr(ph, "kind", "mrcp")
    if resolution is None:
        resolution = 0.6 if kind == "mrcp" else 0.4
    sel = set(ph.organs)
    inc = list(include or []) + (ph.ids_in_groups(include_groups) if include_groups else [])
    if inc:
        sel &= set(inc)
    exc = list(exclude or []) + (ph.ids_in_groups(exclude_groups) if exclude_groups else [])
    sel -= set(exc)
    if per_organ:
        parts = [([u], ph.organs[u].name) for u in sorted(sel)]
    else:
        groups: dict[str, list[int]] = {}
        for u in sorted(sel):
            groups.setdefault(ph.organs[u].group, []).append(u)
        parts = [(v, g) for g, v in groups.items()]
    out = []
    for ids, name in parts:
        m = _mesh_tets(ph, ids, resolution) if kind == "mrcp" else _mesh_voxels(ph, ids, resolution)
        if m is None or len(m[1]) == 0:
            continue
        out.append({"ids": ids, "name": name, "verts": m[0], "faces": m[1]})
    return out
```
### phitskit.interactive.cluster_decimate

```python
def cluster_decimate(verts: np.ndarray, faces: np.ndarray, cell: float):
    """Simplify a triangle mesh by merging all vertices that fall in one ``cell``-sized cube.

    Returns ``(verts, faces)``; degenerate and duplicate triangles are removed.
    """
    if cell <= 0 or len(faces) == 0:
        return verts, faces
    key = np.floor(verts / cell).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    n = inv.max() + 1
    nv = np.zeros((n, 3))
    np.add.at(nv, inv, verts)
    nv /= np.bincount(inv, minlength=n)[:, None]
    f = inv[faces]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f = f[ok]
    _, first = np.unique(np.sort(f, axis=1), axis=0, return_index=True)
    f = f[np.sort(first)]
    used = np.unique(f)
    remap = np.full(n, -1)
    remap[used] = np.arange(len(used))
    return nv[used].astype(np.float32), remap[f].astype(np.int32)
```
### phitskit.plotting.use_style

```python
def use_style():
    """Publication style: serif (Times New Roman), inside ticks on all four sides, high dpi."""
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "Liberation Serif", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 11,
        "axes.linewidth": 1.0,
        "xtick.direction": "in", "ytick.direction": "in",
        "xtick.top": True, "ytick.right": True,
        "xtick.minor.visible": True, "ytick.minor.visible": True,
        "xtick.major.size": 5, "ytick.major.size": 5,
        "xtick.minor.size": 2.5, "ytick.minor.size": 2.5,
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
    })
```
### phitskit.plotting.group_legend

```python
def group_legend(ax, groups, loc="upper left", bbox_to_anchor=(1.02, 1.0), ncol=1, **kw):
    """Add a legend of anatomical tissue groups to ``ax`` (only the ``groups`` given)."""
    handles = [Patch(facecolor=GROUP_COLORS[g], edgecolor="0.4", linewidth=0.5,
                     label=display_label(g))
               for g in GROUP_COLORS if g in set(groups)]
    return ax.legend(handles=handles, loc=loc, bbox_to_anchor=bbox_to_anchor, ncol=ncol,
                     frameon=False, fontsize=9, handlelength=1.2, **kw)
```

(Page: https://rioagustian.github.io/phitskit/api/plotting)

## Organs

### phitskit.organs.organ

```python
@dataclass
class organ:
    """One organ or tissue of a phantom.

    Attributes
    ----------
    id : int
        Universe number in PHITS. It is also the cell and material number for the MRCP
        and the ICRP 110 organ ID for the voxel phantoms.
    name : str
        Organ name, e.g. ``"liver"`` or ``"Femora_upper_cortical"``.
    density : float or None
        Mass density in g/cm³.
    volume : float or None
        Volume in cm³.
    group : str
        Anatomical tissue group, set automatically from ``name`` (see :func:`tissue_group`).
    """

    id: int                      # universe / material / cell number in PHITS
    name: str
    density: float | None = None  # g/cm3
    volume: float | None = None   # cm3 (VOL= in .cell)
    group: str = field(init=False)

    def __post_init__(self):
        self.name = to_label(self.name)
        self.group = tissue_group(self.name)

    @property
    def mass(self) -> float | None:
        """Mass in g (density x volume)."""
        if self.density is None or self.volume is None:
            return None
        return self.density * self.volume

    @property
    def color(self) -> str:
        """Hex color of the organ's tissue group."""
        return GROUP_COLORS[self.group]
```
### phitskit.organs.tissue_group

```python
def tissue_group(name: str) -> str:
    """Anatomical group of an MRCP organ name, e.g. ``'femora_upper_cortical'`` -> ``'cortical_bone'``."""
    n = name.lower()
    for pat, grp in _RULES:
        if re.search(pat, n):
            return grp
    return "other_soft_tissue"
```
### phitskit.organs.TISSUE_GROUPS

```python
TISSUE_GROUPS = list(GROUP_COLORS)
```
### phitskit.organs.GROUP_COLORS

```python
# Tissue groups, in legend order, with an anatomical-atlas color for each.
# Labels follow the phitskit naming convention (lowercase, no spaces, acronyms kept;
# see :mod:`phitskit.naming`); old spellings such as ``"Adipose / RST"`` still work as keys.
GROUP_COLORS: dict[str, str] = label_dict({
    "skin":               "#E3AE8C",
    "muscle":             "#B4554B",
    "adipose/RST":        "#F3E2AE",
    "breast":             "#F2BDC1",
    "cortical_bone":      "#F4EFE1",
    "spongiosa":          "#D8C39A",
    "medullary_cavity":   "#C4875A",
    "cartilage":          "#A7C7D9",
    "teeth":              "#FFFFFF",
    "blood":              "#8E1B22",
    "heart":              "#B8343F",
    "lungs":              "#F1A7B5",
    "airways":            "#6FA7D2",
    "brain/CNS":          "#D6C0DA",
    "eyes":               "#4F86C6",
    "GI_tract":           "#D88B6C",
    "GI_contents":        "#977552",
    "liver":              "#7A3B28",
    "kidneys":            "#9C3757",
    "spleen":             "#6B2346",
    "pancreas":           "#E1B157",
    "urinary":            "#E6D166",
    "lymph_nodes":        "#6FB96F",
    "glands":             "#3F9C93",
    "other_soft_tissue":  "#C79F7C",
    "air":                "#E8F2FA",
})
```
### phitskit.organs.build_organ_table

```python
def build_organ_table(cell_file, material_file) -> dict[int, organ]:
    """Combine ``.cell`` and ``.material`` into ``{organ_id: organ}``."""
    names = read_material_names(material_file)
    cells = read_cell_file(cell_file)["cells"]
    table = {}
    for u, c in sorted(cells.items()):
        name, dens = names.get(c["mat"], (f"organ_{u}", None))
        table[u] = organ(id=u, name=name, density=c["density"] or dens, volume=c["volume"])
    return table
```
### phitskit.organs.read_cell_file

```python
def read_cell_file(path) -> dict:
    """Parse an MRCP ``.cell`` file.

    Returns ``{"tfile": str, "cells": {universe: {"cell", "mat", "density", "volume"}}}``.
    """
    tfile, cells = None, {}
    for line in Path(path).read_text(errors="replace").splitlines():
        s = line.split("$", 1)[0].strip()
        if not s:
            continue
        m = re.search(r"tfile\s*=\s*(\S+)", s, re.I)
        if m:
            tfile = m.group(1)
            continue
        m = re.match(r"^(\d+)\s+(\d+)\s+(-?[0-9.Ee+-]+)\s+.*?\bu\s*=\s*(\d+)", s, re.I)
        if m:
            u = int(m.group(4))
            vol = re.search(r"vol\s*=\s*([0-9.Ee+-]+)", s, re.I)
            cells[u] = {"cell": int(m.group(1)), "mat": int(m.group(2)),
                        "density": abs(float(m.group(3))),
                        "volume": float(vol.group(1)) if vol else None}
    return {"tfile": tfile, "cells": cells}
```
### phitskit.organs.read_material_names

```python
def read_material_names(path) -> dict[int, tuple[str, float | None]]:
    """``{material_id: (name, density)}`` from the ``$ Name density g/cm3`` comment above each ``MAT[n]``."""
    out: dict[int, tuple[str, float | None]] = {}
    last = None
    for line in Path(path).read_text(errors="replace").splitlines():
        s = line.strip()
        m = re.match(r"^\$\s*(\S+)\s+([0-9.]+)\s*g/cm3", s)
        if m:
            last = (m.group(1), float(m.group(2)))
            continue
        m = re.match(r"^MAT\[\s*(\d+)\s*\]", s, re.I)
        if m and last:
            out[int(m.group(1))] = last
            last = None
    return out
```
### Naming convention

### phitskit.naming.to_label

```python
def to_label(name: str, chemical: bool = False) -> str:
    """Convert a display name to the phitskit convention (lowercase, no spaces).

    >>> to_label("Adipose / RST")
    'adipose/RST'
    >>> to_label("Other soft tissue")
    'other_soft_tissue'
    >>> to_label("Lymphatic_nodes_ET")
    'lymphatic_nodes_ET'
    >>> to_label("Pb gamma-ray shield (axial)", chemical=True)
    'Pb_gamma-ray_shield_axial'

    With ``chemical=True`` (used for materials and BSA parts) element symbols such as
    ``Pb`` and ``Be`` keep their case and brackets are dropped.
    """
    s = str(name).strip()
    if chemical:
        s = re.sub(r"[()\[\]]", " ", s).strip()
    s = re.sub(r"\s*([/+])\s*", r"\1", s)
    s = re.sub(r"\s+", "_", s.strip())
    s = re.sub(r"_+", "_", s)
    parts = re.split(r"([_/+\-])", s)
    return "".join(p if _keep_case(p) or (chemical and p in ELEMENTS) else p.lower()
                   for p in parts)
```
### phitskit.naming.display_label

```python
def display_label(name) -> str:
    """Text of an organ or tissue-group label in a figure: spaces instead of ``_`` and a space
    before a bracket.

    >>> display_label("skin_head_sensitive(50-100)")
    'skin head sensitive (50-100)'
    """
    return re.sub(r"(?<=\S)\(", " (", str(name).replace("_", " "))
```
### phitskit.naming.label_key

```python
def label_key(name: str) -> str:
    """Case-insensitive lookup key of a label (old and new spellings give the same key)."""
    return to_label(name).lower()
```
### phitskit.naming.label_dict

```python
class label_dict(dict):
    """A ``dict`` keyed by labels that also finds a key from its old spelling.

    ``d["Muscle"]``, ``d["muscle"]`` and ``"Adipose / RST" in d`` all work; iteration
    yields the labels in the new convention.
    """

    def _resolve(self, key):
        if dict.__contains__(self, key):
            return key
        if isinstance(key, str):
            k = label_key(key)
            for real in self.keys():
                if isinstance(real, str) and label_key(real) == k:
                    return real
        return key

    def __getitem__(self, key):
        return dict.__getitem__(self, self._resolve(key))

    def __contains__(self, key):
        return dict.__contains__(self, self._resolve(key))

    def get(self, key, default=None):
        return dict.get(self, self._resolve(key), default)

    def canonical(self, key):
        """The stored label that ``key`` refers to (``KeyError`` if none)."""
        real = self._resolve(key)
        if not dict.__contains__(self, real):
            raise KeyError(key)
        return real
```

(Page: https://rioagustian.github.io/phitskit/api/organs)

## Tetrahedral mesh and renderers

### Mesh

### phitskit.tetmesh.tet_mesh

```python
@dataclass
class tet_mesh:
    """A tetrahedral mesh: node coordinates, connectivity and per-element universe tag.

    Attributes
    ----------
    nodes : (M, 3) float32, cm
    tets  : (N, 4) int32, 0-based row indices into ``nodes``
    tags  : (N,)  int32, universe number (organ ID for MRCP)
    """

    nodes: np.ndarray
    tets: np.ndarray
    tags: np.ndarray

    # ------------------------------------------------------------------ I/O
    @classmethod
    def from_files(cls, node_file, ele_file) -> "tet_mesh":
        """Read ``.node``/``.ele`` text files directly (no cache)."""
        nid, xyz = read_node(node_file)
        _, conn, attr = read_ele(ele_file)
        # map node IDs (0- or 1-based, possibly non-contiguous) to row indices
        if np.array_equal(nid, np.arange(nid[0], nid[0] + len(nid))):
            conn = conn - nid[0]
        else:
            lut = np.full(nid.max() + 1, -1, np.int64)
            lut[nid] = np.arange(len(nid))
            conn = lut[conn]
        if attr is None:
            attr = np.zeros(len(conn), np.int64)
        return cls(xyz.astype(np.float32), conn.astype(np.int32), attr.astype(np.int32))

    @classmethod
    def load(cls, node_file, ele_file, cache: bool | str | os.PathLike = True,
             verbose: bool = True) -> "tet_mesh":
        """Read ``.node``/``.ele``, using a binary ``.npz`` cache after the first read."""
        node_file, ele_file = Path(node_file), Path(ele_file)
        cache_file = None
        if cache:
            from .paths import cache_dir

            st = [node_file.stat(), ele_file.stat()]
            key = hashlib.md5(
                f"{node_file.resolve()}|{st[0].st_size}|{st[0].st_mtime_ns}|"
                f"{ele_file.resolve()}|{st[1].st_size}|{st[1].st_mtime_ns}".encode()
            ).hexdigest()[:12]
            folder = Path(cache) if isinstance(cache, (str, os.PathLike)) else cache_dir()
            folder.mkdir(parents=True, exist_ok=True)
            cache_file = folder / f"{node_file.stem}_{key}.npz"
            if cache_file.exists():
                if verbose:
                    print(f"[phitskit] loading cached mesh {cache_file}")
                d = np.load(cache_file)
                return cls(d["nodes"], d["tets"], d["tags"])
        if verbose:
            print(f"[phitskit] reading {node_file.name} and {ele_file.name} (first time only) ...")
        mesh = cls.from_files(node_file, ele_file)
        if cache_file is not None:
            np.savez(cache_file, nodes=mesh.nodes, tets=mesh.tets, tags=mesh.tags)
            if verbose:
                print(f"[phitskit] cache written to {cache_file}")
        return mesh

    # --------------------------------------------------------- properties
    @property
    def n_tets(self) -> int:
        """Number of tetrahedra."""
        return len(self.tets)

    @property
    def n_nodes(self) -> int:
        """Number of nodes."""
        return len(self.nodes)

    @property
    def bounds(self) -> np.ndarray:
        """``[[xmin, ymin, zmin], [xmax, ymax, zmax]]`` in cm."""
        return np.vstack([self.nodes.min(0), self.nodes.max(0)])

    def volumes(self) -> np.ndarray:
        """Volume of every tetrahedron, cm^3 (float64)."""
        p = self.nodes[self.tets].astype(np.float64)
        a, b, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]
        return np.abs(np.einsum("ij,ij->i", np.cross(a, b), c)) / 6.0

    def tag_volumes(self) -> dict[int, float]:
        """Total volume per universe tag, cm^3."""
        tags, inv = np.unique(self.tags, return_inverse=True)
        return dict(zip(tags.tolist(), np.bincount(inv, weights=self.volumes()).tolist()))

    # ------------------------------------------------------------ slicing
    def slice(self, axis: str = "z", value: float = 0.0, mask: np.ndarray | None = None):
        """Exact cross-section of the mesh with the plane ``axis = value``.

        Returns
        -------
        polys : (K, 4, 2) float array of polygon vertices in the two in-plane
                coordinates (triangles repeat their last vertex).
        tags  : (K,) universe tag of each polygon.
        idx   : (K,) index of the source tetrahedron.
        plane_axes : tuple of the two in-plane axis names, e.g. ``("x", "y")``.
        """
        ax = "xyz".index(axis.lower())
        uv = [i for i in range(3) if i != ax]
        # tetrahedra straddling the plane
        cz = self.nodes[:, ax]
        tz = cz[self.tets]
        hit = (tz.min(1) < value) & (tz.max(1) > value)
        if mask is not None:
            hit &= mask
        idx = np.nonzero(hit)[0]
        P = self.nodes[self.tets[idx]].astype(np.float64)  # (K,4,3)
        s = P[:, :, ax] - value
        s[s == 0] = 1e-12  # avoid degenerate exact hits
        edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
        pts = np.full((len(idx), 6, 2), np.nan)
        for k, (i, j) in enumerate(edges):
            si, sj = s[:, i], s[:, j]
            cut = si * sj < 0
            t = si[cut] / (si[cut] - sj[cut])
            pi, pj = P[cut, i][:, uv], P[cut, j][:, uv]
            pts[cut, k] = pi + (pj - pi) * t[:, None]
        valid = ~np.isnan(pts[:, :, 0])
        nval = valid.sum(1)
        ctr = np.nansum(pts, axis=1) / nval[:, None]
        ang = np.arctan2(pts[:, :, 1] - ctr[:, 1:2], pts[:, :, 0] - ctr[:, 0:1])
        ang[~valid] = np.inf
        order = np.argsort(ang, axis=1)[:, :4]
        poly = np.take_along_axis(pts, order[:, :, None], axis=1)
        tri = nval == 3
        poly[tri, 3] = poly[tri, 2]
        keep = nval >= 3
        return poly[keep], self.tags[idx][keep], idx[keep], tuple("xyz"[i] for i in uv)

    def boundary_faces(self, mask: np.ndarray) -> np.ndarray:
        """Triangles (node indices, (F,3)) on the outer surface of the selected tetrahedra."""
        from .render import boundary_faces

        return boundary_faces(self.tets[mask])[0]
```
### phitskit.tetmesh.read_node

```python
def read_node(path) -> tuple[np.ndarray, np.ndarray]:
    """Read a TetGen ``.node`` file -> ``(ids, xyz)`` with xyz in cm."""
    path = Path(path)
    n, dim = _header(path)[:2]
    if dim != 3:
        raise ValueError(f"{path}: dimension must be 3, got {dim}")
    a = _read_table(path, np.float64)
    if len(a) != n:
        raise ValueError(f"{path}: header says {n} nodes, found {len(a)}")
    return a[:, 0].astype(np.int64), a[:, 1:4]
```
### phitskit.tetmesh.read_ele

```python
def read_ele(path) -> tuple[np.ndarray, np.ndarray, np.ndarray | None]:
    """Read a TetGen ``.ele`` file -> ``(ids, connectivity[N,4], attribute or None)``.

    In PHITS the (first) attribute is the universe number of each tetrahedron;
    for the ICRP MRCP phantoms that is the organ/tissue ID.
    """
    path = Path(path)
    h = _header(path)
    n, npt = h[0], h[1]
    nattr = h[2] if len(h) > 2 else 0
    if npt != 4:
        raise ValueError("PHITS supports only first-order (4-node) tetrahedra")
    a = _read_table(path, np.int64)
    if len(a) != n:
        raise ValueError(f"{path}: header says {n} elements, found {len(a)}")
    attr = a[:, 5] if nattr >= 1 else None
    return a[:, 0], a[:, 1:5], attr
```
### Renderers

Low-level functions behind `plot_projection` and `plot_organ_3d`. They work on plain numpy
arrays.

### phitskit.render.project

```python
def project(nodes: np.ndarray, tets: np.ndarray, values: np.ndarray, view: str = "front",
            pixel: float = 0.25, max_level: int = 64, chunk: int = 4_000_000):
    """Orthographic nearest-surface projection of the selected tetrahedra.

    Returns
    -------
    label  : (H, W) int image of ``values`` (-1 = background)
    depth  : (H, W) float depth in cm (NaN = background)
    normal : (H, W, 3) unit surface normal in view space (u, v, towards viewer)
    extent : (umin, umax, vmin, vmax) for ``imshow`` in true coordinates
    """
    if view not in VIEWS:
        raise ValueError(f"view must be one of {list(VIEWS)}")
    ua, usgn, va, da, dsgn = VIEWS[view]
    faces, ftag = boundary_faces(tets, values)
    P = nodes.astype(np.float32)
    U, V, D = P[:, ua] * usgn, P[:, va], P[:, da] * dsgn
    used = np.unique(faces)
    umin, umax = float(U[used].min()), float(U[used].max())
    vmin, vmax = float(V[used].min()), float(V[used].max())
    W = int(np.ceil((umax - umin) / pixel)) + 1
    H = int(np.ceil((vmax - vmin) / pixel)) + 1

    # face normals in view space, oriented towards the viewer (+w = towards viewer)
    q = np.stack([U, V, -D], axis=1)[faces]                       # (F,3,3)
    nrm = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    nrm[nrm[:, 2] < 0] *= -1
    nrm = nrm.astype(np.float32)

    best = np.full(H * W, np.inf, np.float32)
    winner = np.full(H * W, -1, np.int64)

    fu, fv = U[faces], V[faces]
    ext = np.maximum(fu.max(1) - fu.min(1), fv.max(1) - fv.min(1))
    level = np.clip(np.ceil(ext / pixel * 1.2), 1, max_level).astype(np.int32)
    fd = D[faces]

    for lvl in np.unique(level):
        sel = np.nonzero(level == lvl)[0]
        bary = _tri_lattice(int(lvl))
        per = len(bary)
        step = max(1, chunk // per)
        for s in range(0, len(sel), step):
            idx = sel[s:s + step]
            u = (fu[idx] @ bary.T).ravel()
            v = (fv[idx] @ bary.T).ravel()
            d = (fd[idx] @ bary.T).ravel()
            fid = np.repeat(idx, per)
            pix = ((vmax - v) / pixel).astype(np.int64) * W + ((u - umin) / pixel).astype(np.int64)
            o = np.lexsort((d, pix))
            pix, d, fid = pix[o], d[o], fid[o]
            first = np.ones(len(pix), bool)
            first[1:] = pix[1:] != pix[:-1]
            pix, d, fid = pix[first], d[first], fid[first]
            closer = d < best[pix]
            best[pix[closer]] = d[closer]
            winner[pix[closer]] = fid[closer]

    hit = winner >= 0
    label = np.full(H * W, -1, np.int64)
    label[hit] = ftag[winner[hit]]
    normal = np.zeros((H * W, 3), np.float32)
    normal[:, 2] = 1
    normal[hit] = nrm[winner[hit]]
    depth = best
    depth[~hit] = np.nan
    extent = (umin, umax, vmin, vmax)
    return label.reshape(H, W), depth.reshape(H, W), normal.reshape(H, W, 3), extent
```
### phitskit.render.boundary_faces

```python
def boundary_faces(tets: np.ndarray, tags: np.ndarray | None = None):
    """Faces used by exactly one tetrahedron of ``tets`` -> ``(faces[F,3], tag[F])``.

    Uses a single int64 key per face (node indices < 2**21), much faster than
    ``np.unique(axis=0)``.
    """
    t = tets.astype(np.int64)
    n = len(t)
    f = np.concatenate([t[:, c] for c in _FACES])          # (4n, 3)
    owner = np.tile(np.arange(n), 4)
    s = np.sort(f, axis=1)
    if s.max() >= 2 ** 21:
        raise ValueError("more than 2**21 nodes; boundary key would overflow")
    key = (s[:, 0] << 42) | (s[:, 1] << 21) | s[:, 2]
    order = np.argsort(key, kind="stable")
    k = key[order]
    single = np.ones(len(k), bool)
    dup = k[1:] == k[:-1]
    single[1:] &= ~dup
    single[:-1] &= ~dup
    sel = order[single]
    return f[sel], (tags[owner[sel]] if tags is not None else owner[sel])
```
### phitskit.render.shade

```python
def shade(rgba: np.ndarray, normal: np.ndarray, mask: np.ndarray,
          light=(-0.45, 0.55, 1.0), ambient: float = 0.38, specular: float = 0.12) -> np.ndarray:
    """Lambert + weak Blinn specular shading in view space (light from upper left front)."""
    L = np.asarray(light, np.float32)
    L /= np.linalg.norm(L)
    lam = np.clip(normal @ L, 0, 1)
    Hh = L + np.array([0, 0, 1], np.float32)
    Hh /= np.linalg.norm(Hh)
    spec = np.clip(normal @ Hh, 0, 1) ** 30
    out = rgba.copy()
    f = ambient + (1 - ambient) * lam
    out[..., :3] = np.clip(out[..., :3] * f[..., None] + specular * spec[..., None], 0, 1)
    out[~mask] = rgba[~mask]
    return out
```
### phitskit.render.voxel_project

```python
# --------------------------------------------------------------------------- voxels
def voxel_project(labels: np.ndarray, spacing, origin, view: str = "front",
                  smooth_cm: float = 0.45):
    """First-hit projection of a labeled voxel grid along a grid axis.

    ``labels`` is (nx, ny, nz) with 0 for empty/unselected voxels. Returns the same
    ``(label, depth, normal, extent)`` tuple as :func:`project`, so both phantom types
    share the shading and display code. Normals come from the smoothed depth map,
    which hides the voxel staircase.
    """
    from scipy.ndimage import gaussian_filter

    if view not in VIEWS:
        raise ValueError(f"view must be one of {list(VIEWS)}")
    ua, usgn, va, da, dsgn = VIEWS[view]
    sp = np.asarray(spacing, float)
    org = np.asarray(origin, float)
    sel = labels > 0
    n_d = labels.shape[da]
    if dsgn > 0:            # viewer on the low-coordinate side
        first = np.argmax(sel, axis=da)
    else:                   # viewer on the high-coordinate side
        first = n_d - 1 - np.argmax(np.flip(sel, axis=da), axis=da)
    hit = sel.any(axis=da)
    lab = np.take_along_axis(labels, np.expand_dims(first, da), axis=da).squeeze(da)
    lab = np.where(hit, lab.astype(np.int64), -1)
    # depth: distance along the viewing direction (grows away from the viewer)
    coord = org[da] + (first + (0.0 if dsgn > 0 else 1.0)) * sp[da]
    depth = np.where(hit, coord * dsgn, np.nan)

    # remaining 2D axes are (ua, va) in increasing axis-index order
    rem = [a for a in range(3) if a != da]
    lab2, dep2 = lab, depth
    if rem.index(ua) == 1:  # make array order (u, v)
        lab2, dep2 = lab2.T, dep2.T
    # -> image rows = v from top, columns = u from left
    lab2, dep2 = np.flipud(lab2.T), np.flipud(dep2.T)
    if usgn < 0:
        lab2, dep2 = np.fliplr(lab2), np.fliplr(dep2)
    du, dv = sp[ua], sp[va]

    filled = lab2 >= 0
    d = np.where(filled, dep2, np.nanmax(dep2) if filled.any() else 0.0)
    d = gaussian_filter(d, sigma=(smooth_cm / dv, smooth_cm / du))
    g_row, g_col = np.gradient(d, dv, du)
    n = np.dstack([g_col, -g_row, np.ones_like(d)])          # (dD/du, dD/dv, 1)
    n /= np.linalg.norm(n, axis=2, keepdims=True)

    lo_u, hi_u = org[ua], org[ua] + labels.shape[ua] * sp[ua]
    if usgn < 0:
        lo_u, hi_u = -hi_u, -lo_u
    extent = (lo_u, hi_u, org[va], org[va] + labels.shape[va] * sp[va])
    return lab2, np.where(filled, dep2, np.nan), n.astype(np.float32), extent
```
### phitskit.render.voxel_surface

```python
def voxel_surface(mask: np.ndarray, spacing, origin):
    """Exposed voxel faces of a boolean (nx, ny, nz) mask -> quads (F, 4, 3) in cm."""
    sp = np.asarray(spacing, float)
    org = np.asarray(origin, float)
    m = np.pad(mask, 1)
    quads = []
    # unit-square corners of a face normal to each axis, at the voxel's + side
    corner = {0: [(0, 0), (1, 0), (1, 1), (0, 1)]}
    for ax in range(3):
        o1, o2 = [a for a in range(3) if a != ax]
        diff = np.diff(m.astype(np.int8), axis=ax)        # +1: entering, -1: leaving
        for sign in (1, -1):
            idx = np.argwhere(diff == sign).astype(float)  # in padded coords
            if not len(idx):
                continue
            # face plane position (padded index i means boundary at i+1-1 = i in grid units)
            base = idx.copy()
            base[:, ax] += 1
            base -= 1                                      # remove padding
            q = np.repeat(base[:, None, :], 4, axis=1)
            for k, (a, b) in enumerate(corner[0]):
                q[:, k, o1] += a
                q[:, k, o2] += b
            quads.append(org + q * sp)
    return np.concatenate(quads) if quads else np.zeros((0, 4, 3))
```

(Page: https://rioagustian.github.io/phitskit/api/tetmesh)

## BNCT beam shaping assemblies

### Kansai BNCT Medical Center

### phitskit.bnct.kansai_bsa

```python
@dataclass
class kansai_bsa:
    """BSA of the Kansai BNCT Medical Center (NeuCure / C-BENS type), all lengths in cm.

    Parameters marked *published* come from the literature (see the module docstring); the
    others were scaled from the drawing (*estimated*) or chosen (*assumed*).
    :meth:`dimensions` prints the full list with sources.

    Parameters
    ----------
    collimator_diameter : float
        Aperture of the LiF-polyethylene collimator: 10, 12 (default) or 15 cm at Kansai.
    collimator_extension : float
        Length of the extension collimator that protrudes beyond the fixed one: 0 (default),
        5 or 10 cm (5 and 10 cm only with the 12 cm aperture at Kansai). The beam port moves
        to ``z = collimator_extension``.
    proton_energy : float
        MeV (30).
    beam_radius : float
        Radius of the proton beam on the target, uniform disc (assumed 8 cm: the beam is
        spread by two scanning magnets over the 19 cm target).
    """

    collimator_diameter: float = 12.0
    collimator_extension: float = 0.0
    proton_energy: float = 30.0
    proton_current_mA: float = 1.0
    beam_radius: float = 8.0
    target_diameter: float = 19.0
    t_target: float = 0.55
    t_cooling_water: float = 0.5
    t_pb_moderator: float = 13.0
    t_fe: float = 11.5
    t_al: float = 10.0
    t_caf2: float = 17.0
    t_al_front: float = 5.0
    t_cd: float = 0.1
    t_gamma_pb: float = 3.0
    t_collimator: float = 8.0
    rear_pb_length: float = 25.0
    bore_radius: float = 16.5
    r_moderator: float = 26.0
    r_caf2: float = 24.0
    r_pb_rear: float = 42.0
    r_pb_mid: float = 45.0
    r_pb_front: float = 32.0
    r_collimator_plate: float = 35.0
    extension_wall: float = 10.0
    r_outer: float = 60.0
    lif_mass_fraction: float = 0.5

    RUN_NAME = "bsa_kansai"
    REFERENCE = ("measured at C-BENS: epithermal flux 1.2e9 /cm²/s (Tanaka et al. 2011); "
                 "fast dose/flux 6.6e-13 Gy cm² (IAEA CRCP-BOR-002 Table 27)")

    _STATUS = {
        "collimator_diameter": (_PUB, "Kansai: 100, 120, 150 mm apertures (IAEA CRCP-BOR-002 Table X-1)"),
        "collimator_extension": (_PUB, "Kansai: 0, 5, 10 cm long collimators (IAEA Table X-1)"),
        "proton_energy": (_PUB, "30 MeV, HM-30 cyclotron (IAEA Table X-1, Annex XI)"),
        "proton_current_mA": (_PUB, "1 mA nominal (IAEA Table X-1)"),
        "beam_radius": (_ASM, "beam spread by two magnets over the target; profile not published"),
        "target_diameter": (_PUB, "190 mm Be target (Mitsumoto et al., Cyclotrons 2010)"),
        "t_target": (_PUB, "5.5 mm Be, thinner than the 5.8 mm proton range (IAEA Table 2, Annex XI)"),
        "t_cooling_water": (_ASM, "protons stop in the cooling water behind Be (IAEA Annex XI); thickness not published"),
        "t_pb_moderator": (_EST, "Pb behind the target, first moderator layer"),
        "t_fe": (_EST, "Fe layer"),
        "t_al": (_EST, "Al layer"),
        "t_caf2": (_EST, "CaF2 plates"),
        "t_al_front": (_EST, "thin Al downstream of CaF2 (IAEA Fig. XI-2)"),
        "t_cd": (_ASM, "Cd thermal-neutron filter (IAEA Annex XI); 1 mm assumed"),
        "t_gamma_pb": (_EST, "Pb gamma-ray shield in front of the collimator"),
        "t_collimator": (_INF, "BSA exit (Pb surface) at z = -8 cm in Hu et al., Med. Phys. 2022"),
        "rear_pb_length": (_EST, "Pb around the target assembly, upstream of the Be plane"),
        "bore_radius": (_EST, "opening for the target assembly (vacuum, housing not modeled)"),
        "r_moderator": (_EST, "radius of the Fe / Al / CaF2 moderator column"),
        "r_caf2": (_EST, "radius of the CaF2 plates (Al sleeve around them)"),
        "r_pb_rear": (_EST, "outer radius of the Pb around target and Pb layer"),
        "r_pb_mid": (_EST, "outer radius of the Pb reflector around Fe and Al"),
        "r_pb_front": (_EST, "outer radius of the Pb reflector around CaF2"),
        "r_collimator_plate": (_EST, "radius of the Pb gamma shield and fixed collimator plate"),
        "extension_wall": (_ASM, "wall thickness of the extension collimator"),
        "r_outer": (_EST, "outer radius of the polyethylene shield"),
        "lif_mass_fraction": (_PUB, "natural LiF : polyethylene = 50/50 by mass (Hu et al. 2022)"),
    }

    def __post_init__(self):
        if self.collimator_diameter / 2 >= self.r_collimator_plate:
            raise ValueError("collimator aperture larger than the collimator plate")
        if self.r_caf2 >= self.r_moderator:
            raise ValueError("r_caf2 must be smaller than r_moderator")
        if self.target_diameter / 2 >= self.bore_radius:
            raise ValueError("target larger than the bore")
        if self.collimator_extension < 0:
            raise ValueError("collimator_extension must be >= 0")
        if self.collimator_extension > 0 and self.collimator_diameter != 12.0:
            import warnings

            warnings.warn("At Kansai the 5 cm and 10 cm extension collimators have a 12 cm aperture.",
                          stacklevel=2)

    # ---- public
    @property
    def port_z(self) -> float:
        return float(self.collimator_extension)

    @property
    def target_z(self) -> float:
        """Upstream (beam-entrance) face of the Be target [cm]."""
        return -(self.t_collimator + self.t_gamma_pb + self.t_cd + self.t_al_front + self.t_caf2
                 + self.t_al + self.t_fe + self.t_pb_moderator + self.t_cooling_water + self.t_target)

    def dimensions(self):
        """Every parameter with its value and status (published / inferred / estimated /
        assumed) and source, as a pandas DataFrame."""
        import pandas as pd

        rows = []
        for f in fields(self):
            st, src = self._STATUS.get(f.name, (_ASM, ""))
            unit = {"proton_energy": "MeV", "proton_current_mA": "mA",
                    "lif_mass_fraction": "-"}.get(f.name, "cm")
            rows.append({"parameter": f.name, "value": getattr(self, f.name), "unit": unit,
                         "status": st, "source / note": src})
        return pd.DataFrame(rows)

    def model(self) -> bsa_model:
        """The assembly as slabs and segments (see :class:`bsa_model`)."""
        z = self.target_z
        R = self.r_outer
        ra = self.collimator_diameter / 2
        rt = self.target_diameter / 2
        S = []

        def slab(name, t, segs, imp):
            nonlocal z
            S.append(bsa_slab(name, round(z, 6), round(z + t, 6), [bsa_segment(*g) for g in segs], imp))
            z = z + t

        z = self.target_z - self.rear_pb_length
        slab("target_assembly_upstream_of_Be", self.rear_pb_length,
             [(self.bore_radius, "void", "beam/target_bore"),
              (self.r_pb_rear, "Pb", "Pb_around_target"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("Be_target", self.t_target,
             [(rt, "Be", "Be_target"),
              (self.bore_radius, "void", "gap_around_target"),
              (self.r_pb_rear, "Pb", "Pb_around_target"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("cooling_water", self.t_cooling_water,
             [(rt, "water", "cooling_water"),
              (self.bore_radius, "void", "gap_around_target"),
              (self.r_pb_rear, "Pb", "Pb_around_target"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("Pb_moderator", self.t_pb_moderator,
             [(self.r_moderator, "Pb", "Pb_moderator"),
              (self.r_pb_rear, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 1)
        slab("Fe", self.t_fe,
             [(self.r_moderator, "Fe", "Fe_moderator"),
              (self.r_pb_mid, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 2)
        slab("Al", self.t_al,
             [(self.r_moderator, "Al", "Al_moderator"),
              (self.r_pb_mid, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 4)
        slab("CaF2", self.t_caf2,
             [(self.r_caf2, "CaF2", "CaF2_moderator"),
              (self.r_moderator, "Al", "Al_sleeve"),
              (self.r_pb_front, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 8)
        slab("Al_front", self.t_al_front,
             [(self.r_moderator, "Al", "Al_front"),
              (self.r_pb_front, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 16)
        slab("Cd_filter", self.t_cd,
             [(self.r_moderator, "Cd", "Cd_filter"),
              (self.r_pb_front, "Pb", "Pb_reflector"),
              (R, "polyethylene", "polyethylene_shield")], 16)
        slab("Pb_gamma_shield", self.t_gamma_pb,
             [(self.r_collimator_plate, "Pb", "Pb_gamma-ray_shield"),
              (R, "polyethylene", "polyethylene_shield")], 16)
        slab("collimator", self.t_collimator,
             [(ra, "air", "collimator_aperture"),
              (self.r_collimator_plate, "LiF-polyethylene", "LiF-polyethylene_collimator"),
              (R, "air", "air_beside_collimator")], 16)
        if self.collimator_extension > 0:
            slab("extension_collimator", self.collimator_extension,
                 [(ra, "air", "extension_aperture"),
                  (ra + self.extension_wall, "LiF-polyethylene", "LiF-polyethylene_extension"),
                  (R, "air", "air_beside_extension")], 16)
        assert abs(z - self.port_z) < 1e-6
        notes = [f"{f}: {self._STATUS[f][0]}" for f in self._STATUS if self._STATUS[f][0] != _PUB]
        m = bsa_model("Kansai BNCT Medical Center BSA (NeuCure / C-BENS type), phitskit model",
                     S, self.port_z, ra, round(self.target_z - 5.0, 6), notes)
        m.validate()
        return m

    def plot(self, ax=None, **kw):
        """Section through the beam axis colored by material (see :meth:`bsa_model.plot`)."""
        return self.model().plot(ax=ax, **kw)

    def materials(self):
        """The materials and their keys for ``plot_3d(include=..., exclude=...)``
        (see :meth:`bsa_model.materials`)."""
        return self.model().materials()

    def plot_3d(self, **kw):
        """Interactive 3D cut-away view (Plotly). See :func:`phitskit.interactive.plot_bsa_3d`."""
        return self.model().plot_3d(**kw)

    def summary(self) -> str:
        return (f"Kansai BNCT BSA: {self.proton_energy:g} MeV protons, {self.proton_current_mA:g} mA, "
                f"Be {10 * self.t_target:g} mm (d = {self.target_diameter:g} cm)\n"
                f"layers Pb {self.t_pb_moderator:g} | Fe {self.t_fe:g} | Al {self.t_al:g} | "
                f"CaF2 {self.t_caf2:g} | Al {self.t_al_front:g} | Cd {self.t_cd:g} | "
                f"Pb {self.t_gamma_pb:g} | collimator {self.t_collimator:g} cm\n"
                f"collimator {self.collimator_diameter:g} cm, extension {self.collimator_extension:g} cm; "
                f"target to port {self.port_z - self.target_z:.2f} cm")

    def __repr__(self):
        return f"<kansai_bsa\n{self.summary()}>"
```
### phitskit.bnct.load_bsa

```python
def load_bsa(name: str = "kansai", **kw):
    """One of the two BSA models by name; keyword arguments set its parameters.

    ``"kansai"`` is the :class:`kansai_bsa`; ``"R-0223"`` is the
    :class:`r_0223_bsa`, a Bayesian-optimized design. Case, spaces, ``-`` and ``_`` do not matter.
    The name of phitskit <= 0.17, ``"ardana-sardjono"``, still works for R-0223.
    """
    key = re.sub(r"[\s_&-]", "", str(name).lower())
    models = {"kansai": kansai_bsa, "ardanasardjono": r_0223_bsa, "r0223": r_0223_bsa}
    if key not in models:
        raise ValueError(f"unknown BSA '{name}'; available: 'kansai' and 'R-0223'")
    return models[key](**kw)
```
### R-0223 BSA

### phitskit.bnct.r_0223_bsa

```python
@dataclass
class r_0223_bsa:
    """R-0223, a Bayesian-optimized beam shaping assembly.

    Its baseline layout (Ardana & Sardjono, Tri Dasa Mega 19(3), 2017) was optimized with a
    multi-fidelity Tree-structured Parzen Estimator search (Optuna) over nine dimensions
    against the five IAEA free-beam criteria; R-0223 is the best compromise design.
    30 MeV protons (5 cm radius, 1 mA) on a 0.5 cm, 6 cm radius Be target embedded in an Al
    moderator. Downstream: a second Al moderator and a LiF fast-neutron filter, both tapered
    (one cone from the moderator 1 radius down to the 5 cm aperture), a B4C thermal-neutron
    filter, a Pb gamma filter and a Bi aperture, inside a PbF2 reflector and a Pb gamma shield.
    The outside and the exit plane are vacuum. All lengths in cm; ``z = 0`` is the upstream
    face of the Be target (as in the authors' PHITS input), so the beam port is at
    ``z = var_1 + var_2 + var_3 + var_4 + var_5 + var_9``.

    The nine design variables keep the authors' names (``var_1`` ... ``var_9``); the defaults
    are design R-0223 (supplement Table S1), the only design phitskit offers.
    ``reflector_is_margin=True`` (default) reads ``var_7`` as the radial margin of the PbF2
    reflector over moderator 1 (reflector radius ``var_6 + var_7``), as the manuscript
    describes; ``False`` uses ``var_7`` as the reflector radius itself.
    """

    var_1: float = 59.68      # moderator 1 thickness (Al)
    var_2: float = 29.26      # moderator 2 thickness (Al, tapered)
    var_3: float = 7.478      # fast-neutron filter thickness (LiF, tapered)
    var_4: float = 0.1329     # thermal-neutron filter thickness (B4C)
    var_5: float = 2.962      # gamma filter thickness (Pb)
    var_6: float = 24.15      # moderator 1 radius
    var_7: float = 34.89      # reflector (PbF2) margin over the moderator 1 radius
    var_8: float = 7.598      # gamma shield (Pb) radial thickness
    var_9: float = 22.8       # gamma shield axial thickness = aperture length
    reflector_is_margin: bool = True
    target_radius: float = 6.0
    target_thickness: float = 0.5
    beamline_length: float = 35.0
    beamline_radius: float = 7.5
    beamline_bore: float = 5.0
    aperture_radius: float = 5.0
    aperture_wall: float = 0.5
    proton_energy: float = 30.0
    proton_current_mA: float = 1.0
    beam_radius: float = 5.0
    design: str = "R-0223"

    # run folders and dump files keep the name of phitskit <= 0.17, so they are still found
    RUN_NAME = "bsa_ardana_sardjono"
    REFERENCE = ("optimization study, design R-0223 (PHITS, 1e8 histories): epithermal flux 7.03e8 /cm²/s, "
                 "th/epi 0.0307, J/φ 0.671, fast dose/flux 4.93e-13, gamma dose/flux "
                 "3.97e-14 Gy cm²")

    # supplement Table S1: design variables (cm) of the optimal design. Only R-0223 is offered;
    # the other candidates of the search were dropped in 0.14.4.
    DESIGNS = {
        "R-0223": (59.68, 29.26, 7.478, 0.1329, 2.962, 24.15, 34.89, 7.598, 22.8),
    }

    _STATUS = {
        "var_1": (_AS, "moderator 1 (Al) thickness"),
        "var_2": (_AS, "moderator 2 (Al) thickness, tapered from var_6 towards the aperture"),
        "var_3": (_AS, "fast-neutron filter (LiF) thickness, tapered to the aperture radius"),
        "var_4": (_AS, "thermal-neutron filter (B4C) thickness"),
        "var_5": (_AS, "gamma filter (Pb) thickness"),
        "var_6": (_AS, "moderator 1 radius"),
        "var_7": (_AS, "PbF2 reflector: radial margin over var_6 (see reflector_is_margin)"),
        "var_8": (_AS, "Pb gamma shield radial thickness, also its thickness behind the reflector"),
        "var_9": (_AS, "Pb gamma shield axial thickness (= Bi aperture length)"),
        "reflector_is_margin": (_ASM, "manuscript: var_7 is a margin; template: set:c7[var_7]"),
        "target_radius": (_AS_FIX, "Be target radius"),
        "target_thickness": (_AS_FIX, "Be target thickness"),
        "beamline_length": (_AS_FIX, "proton beam line length upstream of the target"),
        "beamline_radius": (_AS_FIX, "outer radius of the Al beam pipe"),
        "beamline_bore": (_AS_FIX, "vacuum bore of the beam pipe"),
        "aperture_radius": (_AS_FIX, "aperture radius (10 cm diameter)"),
        "aperture_wall": (_AS_FIX, "Bi aperture wall thickness"),
        "proton_energy": (_AS_FIX, "30 MeV"),
        "proton_current_mA": (_AS_FIX, "1 mA (totfact = 6.241e15)"),
        "beam_radius": (_AS_FIX, "uniform proton disc, 5 cm radius"),
        "design": (_AS, "design label"),
    }

    def __post_init__(self):
        if self.var_6 <= max(self.aperture_radius + self.aperture_wall, self.target_radius,
                             self.beamline_radius):
            raise ValueError("var_6 (moderator 1 radius) must exceed the aperture, target and "
                             "beam-pipe radii")
        if self.reflector_radius <= self.var_6:
            raise ValueError("the reflector radius must exceed var_6")
        if min(self.var_1, self.var_2 + self.var_3, self.var_4, self.var_5, self.var_8,
               self.var_9) <= 0 or min(self.var_2, self.var_3) < 0:
            raise ValueError("thicknesses must be positive")
        if self.var_1 <= self.target_thickness:
            raise ValueError("var_1 must exceed the target thickness")
        if self.var_8 >= self.beamline_length:
            raise ValueError("var_8 must be shorter than the beam line")

    @classmethod
    def from_vars(cls, values, design="custom", **kw):
        """Build a design from its nine variables ``(var_1, ..., var_9)`` (advanced use) or
        from ``"R-0223"``."""
        if isinstance(values, str):
            if values not in cls.DESIGNS:
                raise ValueError(f"unknown design '{values}'; the only design is 'R-0223'")
            design = values
            values = cls.DESIGNS[values]
        if len(values) != 9:
            raise ValueError("nine design variables are needed")
        return cls(**{f"var_{i}": float(v) for i, v in enumerate(values, 1)}, design=design, **kw)

    # ---- derived
    @property
    def reflector_radius(self) -> float:
        return self.var_6 + self.var_7 if self.reflector_is_margin else self.var_7

    @property
    def outer_radius(self) -> float:
        return self.reflector_radius + self.var_8

    @property
    def target_z(self) -> float:
        """Upstream face of the Be target [cm]."""
        return 0.0

    @property
    def port_z(self) -> float:
        return self.var_1 + self.var_2 + self.var_3 + self.var_4 + self.var_5 + self.var_9

    def dimensions(self):
        """Every parameter with its value, unit and meaning, as a pandas DataFrame.

        The design (R-0223) is in the title of :meth:`model` and :meth:`summary`, not a row.
        """
        import pandas as pd

        rows = []
        for f in fields(self):
            if f.name == "design":
                continue
            _, src = self._STATUS.get(f.name, (_ASM, ""))
            unit = {"proton_energy": "MeV", "proton_current_mA": "mA",
                    "reflector_is_margin": "-"}.get(f.name, "cm")
            rows.append({"parameter": f.name, "value": getattr(self, f.name), "unit": unit,
                         "note": src})
        return pd.DataFrame(rows)

    def model(self) -> bsa_model:
        """The assembly as slabs and segments; the tapered parts use cone (``kz``) boundaries."""
        R, Rr = self.outer_radius, self.reflector_radius
        r6, ra = self.var_6, self.aperture_radius
        z1 = self.var_1
        z2 = z1 + self.var_2
        z3 = z2 + self.var_3
        z4 = z3 + self.var_4
        z5 = z4 + self.var_5
        z6 = z5 + self.var_9
        zr = -self.beamline_length
        S = []

        def slab(name, a, b, segs, imp=1):
            if b - a > 1e-9:
                S.append(bsa_slab(name, round(a, 6), round(b, 6), [bsa_segment(*g) for g in segs], imp))

        bore = [(self.beamline_bore, "void", "beam_line_vacuum"),
                (self.beamline_radius, "Al", "Al_beam_pipe")]
        refl = [(Rr, "PbF2", "PbF2_reflector"), (R, "Pb", "Pb_gamma_shield")]
        slab("Pb_shield_behind_the_reflector", zr, zr + self.var_8,
             bore + [(R, "Pb", "Pb_gamma_shield")])
        slab("beam_line", zr + self.var_8, 0.0, bore + refl)
        slab("Be_target", 0.0, self.target_thickness,
             [(self.target_radius, "Be", "Be_target"), (r6, "Al", "Al_moderator_1")] + refl)
        slab("moderator_1", self.target_thickness, z1, [(r6, "Al", "Al_moderator_1")] + refl, 2)
        rz2 = r6 - (r6 - ra) * self.var_2 / (self.var_2 + self.var_3)    # cone radius at z2
        slab("moderator_2", z1, z2, [(r6, "Al", "Al_moderator_2_tapered", rz2)] + refl, 4)
        slab("fast-neutron_filter", z2, z3,
             [(rz2, "LiF", "LiF_fast-neutron_filter_tapered", ra)] + refl, 8)
        slab("thermal-neutron_filter", z3, z4,
             [(ra, "B4C", "B4C_thermal-neutron_filter")] + refl, 16)
        slab("gamma_filter", z4, z5, [(ra, "Pb", "Pb_gamma_filter")] + refl, 16)
        slab("aperture", z5, z6,
             [(ra, "void", "aperture_vacuum"), (ra + self.aperture_wall, "Bi", "Bi_aperture"),
              (R, "Pb", "Pb_gamma_shield_axial")], 16)
        notes = [f"design {self.design}; var_7 read as "
                 + ("a margin over var_6" if self.reflector_is_margin else "the reflector radius"),
                 "outside and exit plane are vacuum, as in the authors' input"]
        label = self.design if self.design == "R-0223" else f"R-0223 layout ({self.design})"
        # the PHITS input title keys cached runs: kept as in <= 0.11.0
        m = bsa_model(f"{label}, phitskit model", S,
                     round(z6, 6), ra, round(zr + 0.5, 6), notes, surroundings="void",
                     input_name=f"Optimised Ardana & Sardjono BSA ({self.design}), phitskit model")
        m.validate()
        return m

    def plot(self, ax=None, **kw):
        """Section through the beam axis colored by material (see :meth:`bsa_model.plot`)."""
        return self.model().plot(ax=ax, **kw)

    def materials(self):
        """The materials and their keys for ``plot_3d(include=..., exclude=...)``
        (see :meth:`bsa_model.materials`)."""
        return self.model().materials()

    def plot_3d(self, **kw):
        """Interactive 3D cut-away view (Plotly). See :func:`phitskit.interactive.plot_bsa_3d`."""
        return self.model().plot_3d(**kw)

    def summary(self) -> str:
        return (f"R-0223 BSA, design {self.design}: {self.proton_energy:g} MeV protons, "
                f"{self.proton_current_mA:g} mA, Be {self.target_thickness:g} cm "
                f"(r = {self.target_radius:g} cm)\n"
                f"Al {self.var_1:g} (r = {self.var_6:g}) | Al cone {self.var_2:g} | "
                f"LiF cone {self.var_3:g} | B4C {self.var_4:g} | Pb {self.var_5:g} | "
                f"Bi aperture {self.var_9:g} cm (d = {2 * self.aperture_radius:g} cm)\n"
                f"PbF2 reflector to r = {self.reflector_radius:g}, Pb shield to "
                f"r = {self.outer_radius:g}; target to port {self.port_z:.2f} cm")

    def __repr__(self):
        return f"<r_0223_bsa\n{self.summary()}>"
```
### Interactive 3D

### phitskit.interactive.plot_bsa_3d

```python
def plot_bsa_3d(bsa, exclude=("air", "void"), cutaway=90.0, cut_angle=135.0, opacity=None,
                n_phi=96, beam=True, show_axes=False, view="iso", height=700, width=None,
                title=True, include=None):
    """Interactive 3D view of a BNCT beam shaping assembly: rotate, zoom, hide materials.

    The assembly is coaxial, so every cell boundary of :meth:`bsa_model.table` is turned about
    the beam axis. A wedge of ``cutaway`` degrees is removed to show the layers; each
    material is one Plotly ``Mesh3d`` trace, so clicking a legend entry hides it and hovering
    shows the material, its density and the parts made of it.

    Parameters
    ----------
    bsa : kansai_bsa, r_0223_bsa or bsa_model
    exclude : iterable of str
        Material keys not drawn (default ``("air", "void")``). The keys of a BSA are in the
        ``key`` column of ``bsa.materials()``, e.g. ``"Pb"``, ``"Al"``, ``"PbF2"``,
        ``"polyethylene"``.
    include : iterable of str, optional
        Draw only these material keys (``exclude`` is then ignored).
    cutaway : float
        Opening of the removed wedge in degrees; 0 shows the closed assembly, 180 a half.
    cut_angle : float
        Direction (degrees, from +x towards +y) of the center of the removed wedge.
    opacity : float or dict, optional
        One opacity for every material, or ``{material_key: opacity}``, e.g.
        ``{"Pb": 0.35, "polyethylene": 0.2}``.
        Default: opaque (1.0). Materials missing from the dict are opaque.
    n_phi : int
        Segments of a full turn (smoothness of the round surfaces).
    beam : bool
        Draw the proton beam (red line on the axis) and the beam port (red circle).
    show_axes : bool
        Show the axes and grid.
    view : {"iso", "side", "top", "port"}
        Initial camera: oblique, side, from above, or looking into the beam port.
    height, width : int
        Figure size in pixels.
    title : bool or str
        Automatic title, a custom title, or ``False``.

    Returns
    -------
    plotly.graph_objects.Figure

    Notes
    -----
    The plot axes are the BSA axes, with the beam (+z) drawn horizontally.

    Examples
    --------
    >>> bsa = pk.load_bsa("kansai")
    >>> fig = bsa.plot_3d(opacity={"polyethylene": 0.25})
    >>> fig.write_html("kansai_bsa_3d.html", include_plotlyjs="cdn")
    """
    try:
        import plotly.graph_objects as go
    except ImportError as e:  # pragma: no cover
        raise ImportError("plot_bsa_3d needs plotly: pip install plotly") from e

    from .bnct import material_key

    model = bsa if hasattr(bsa, "slabs") else bsa.model()
    include = None if include is None else [material_key(k) for k in _names(include)]
    exclude = [material_key(k) for k in _names(exclude)]
    if isinstance(opacity, dict):
        opacity = {material_key(k): v for k, v in opacity.items()}
    keys = model.materials_used() + ["void"]
    asked = (include or []) + exclude + (
        list(opacity) if isinstance(opacity, dict) else [])
    unknown = [k for k in asked if k not in keys and k != "air"]
    if unknown:
        raise ValueError(f"unknown material key(s) {unknown}; this BSA has {keys} "
                         "(see bsa.materials())")
    if include is not None:
        exclude = [k for k in keys if k not in set(include)]
    meshes = bsa_meshes(model, exclude=exclude, cutaway=cutaway, cut_angle=cut_angle, n_phi=n_phi)
    if not meshes:
        raise ValueError("nothing to draw: every material is excluded")
    traces = []
    for m in meshes:
        v, f = m["verts"], m["faces"]
        op = opacity.get(m["material"], 1.0) if isinstance(opacity, dict) else (opacity or 1.0)
        hover = m["label"]
        if m["density"] is not None:
            hover += f"<br>{m['density']:.4g} g/cm³"
        hover += "<br>" + "<br>".join(m["parts"])
        # plot frame: horizontal = beam (z), depth = x, vertical = y
        traces.append(go.Mesh3d(
            x=v[:, 2], y=v[:, 0], z=v[:, 1], i=f[:, 0], j=f[:, 1], k=f[:, 2],
            color=m["color"], opacity=op, name=m["label"], showlegend=True,
            hovertemplate=hover.replace("%", "%%") + "<extra></extra>", flatshading=True,
            lighting=dict(ambient=0.55, diffuse=0.7, specular=0.15, roughness=0.6, fresnel=0.05),
            lightposition=dict(x=-1000, y=-2000, z=3000)))
    if beam:
        z0 = model.z_rear - 0.25 * (model.z_front - model.z_rear)
        traces.append(go.Scatter3d(
            x=[z0, model.source_z], y=[0, 0], z=[0, 0], mode="lines",
            line=dict(color="#C0392B", width=6), name="Proton beam",
            hovertemplate="proton beam<extra></extra>"))
        t = np.linspace(0, 2 * np.pi, 73)
        rp = model.port_radius
        traces.append(go.Scatter3d(
            x=np.full_like(t, model.port_z), y=rp * np.cos(t), z=rp * np.sin(t), mode="lines",
            line=dict(color="#C0392B", width=5, dash="dash"), name="Beam port",
            hovertemplate=f"beam port: z = {model.port_z:.2f} cm, r = {rp:g} cm<extra></extra>"))
    eye = {"iso": (-1.1, -1.5, 0.9), "side": (0, -2.2, 0.05), "top": (0, -0.05, 2.2),
           "port": (2.2, -0.05, 0.05)}[view]
    ax = dict(visible=show_axes, showbackground=False)
    fig = go.Figure(traces)
    fig.update_layout(
        title=(title if isinstance(title, str) else (f"{model.name}: drag to rotate, scroll to "
                                                     "zoom, click legend to hide" if title else None)),
        scene=dict(aspectmode="data", xaxis=dict(title="z (cm), beam", **ax),
                   yaxis=dict(title="x (cm)", **ax), zaxis=dict(title="y (cm)", **ax),
                   camera=dict(eye=dict(x=eye[0], y=eye[1], z=eye[2]), up=dict(x=0, y=0, z=1))),
        height=height, width=width, margin=dict(l=0, r=0, t=40 if title else 0, b=0),
        legend=dict(itemsizing="constant", bgcolor="rgba(255,255,255,0.7)"),
        font=dict(family="Times New Roman, serif"), paper_bgcolor="white")
    return fig
```
### phitskit.interactive.bsa_meshes

```python
def bsa_meshes(bsa, exclude=("air", "void"), cutaway=90.0, cut_angle=135.0, n_phi=96):
    """Triangle meshes of a BSA, one per material, built by revolving the (r, z) cells.

    Parameters
    ----------
    bsa : kansai_bsa, r_0223_bsa or bsa_model
    exclude : iterable of str
        Material keys that are not drawn (default air and vacuum).
    cutaway : float
        Angle in degrees of the wedge removed to show the inside (0 = closed assembly).
    cut_angle : float
        Direction (degrees from +x towards +y) of the middle of the removed wedge.
    n_phi : int
        Segments of a full turn.

    Returns
    -------
    list of dict
        ``{"material", "label", "parts", "verts", "faces"}``, with ``verts`` in cm in the
        BSA frame (beam along +z).
    """
    from .bnct import BSA_MATERIALS, material_key

    model = bsa if hasattr(bsa, "slabs") else bsa.model()
    exclude = {material_key(k) for k in _names(exclude)}
    cutaway = float(np.clip(cutaway, 0.0, 359.0))
    span = 2 * np.pi - np.radians(cutaway)
    start = np.radians(cut_angle + cutaway / 2.0)
    nseg = max(3, int(np.ceil(n_phi * span / (2 * np.pi))))
    phis = start + np.linspace(0.0, span, nseg + 1)
    closed = cutaway == 0
    if closed:
        phis = phis[:-1]

    pieces: dict[str, list] = {}

    def add(mat, v, f):
        if mat in ("outside",) or mat in exclude:
            return
        pieces.setdefault(mat, []).append((v, f))

    # revolved surfaces of every material boundary
    for (r0, z0), (r1, z1), ma, mb in _bsa_edges(model):
        if r0 < 1e-12 and r1 < 1e-12:
            continue
        v = _revolve(np.array([r0, r1]), np.array([z0, z1]), phis)
        n = len(phis)
        k = np.arange(n if closed else n - 1)
        a, b = 2 * k, 2 * ((k + 1) % n)
        f = np.concatenate([np.column_stack([a, a + 1, b + 1]), np.column_stack([a, b + 1, b])])
        add(ma, v, f)
        add(mb, v, f)

    # flat faces where the wedge was cut
    if not closed:
        for s in model.slabs:
            for g, (a0, a1), (b0, b1) in model.bounds(s):
                if g.material in exclude:
                    continue
                quad_r = np.array([a0, b0, b1, a1])
                quad_z = np.array([s.z_lo, s.z_lo, s.z_hi, s.z_hi])
                for ph in (phis[0], phis[-1]):
                    v = _revolve(quad_r, quad_z, np.array([ph]))
                    add(g.material, v, np.array([[0, 1, 2], [0, 2, 3]]))

    parts: dict[str, list] = {}
    for _, s, g, _ in model.cells():
        if g.name not in parts.setdefault(g.material, []):
            parts[g.material].append(g.name)
    out = []
    for mat in [m for m in model.materials_used() + ["void"] if m in pieces]:
        vs, fs, off = [], [], 0
        for v, f in pieces[mat]:
            vs.append(v)
            fs.append(f + off)
            off += len(v)
        m = BSA_MATERIALS.get(mat)
        out.append({"material": mat, "label": m.display_name if m else "Void",
                    "density": None if m is None else m.density,
                    "color": m.color if m else "#1B2631", "parts": parts.get(mat, []),
                    "verts": np.vstack(vs).astype(np.float32),
                    "faces": np.vstack(fs).astype(np.int32)})
    return out
```
### Simulation

### phitskit.bnct.simulate_bsa

```python
def simulate_bsa(bsa=None, histories: int = 10_000_000,
                 batches: int | None = None, folder=None,
                 name: str | None = None, rerun: bool = False, variance_reduction: str = "wwg",
                 wwg_histories: int | None = None, wwg_batches: int = 20,
                 predefined_materials: bool = True, phits_path=None, timeout=None,
                 verbose: bool = True, dump: bool = False, threads: int | None = None,
                 navigate: float = 0.0, seed: float | None = None) -> bsa_result:
    """Write the BSA input, run PHITS and read the port spectra and criteria, in one call.

    Parameters
    ----------
    bsa : :class:`kansai_bsa` (default) or a :class:`bsa_model`.
    histories : source protons of the production run.
    batches : int, optional
        Batches of the production run. PHITS reports its progress, and rewrites the tallies,
        only at the end of a batch. Default: 10,000 protons or more per batch, 10 to 100
        batches (100 for the default ``histories``). A finished run made with the earlier
        default of 10 batches is still loaded.
    variance_reduction : {"wwg", "importance", "none"}
        ``"wwg"`` (default) runs PHITS twice: first with ``[T-WWG]`` (``wwg_histories``
        protons in ``wwg_batches`` short batches; PHITS stops early once the windows are
        stable) to generate the ``[Weight Window]``, then the production run reads it.
        ``"importance"`` uses the fixed importances of :meth:`bsa_model.table`.
    wwg_histories : int, optional
        Protons of the weight-window generation run (default ``histories / 10``).
    dump : bool
        Also store every neutron and photon leaving the exit face; read them with
        :meth:`bsa_result.read_dump` and restart them with :func:`phitskit.simulate_dump`.
    threads : int
        OpenMP threads of PHITS. None (default): all logical cores but two
        (:func:`phitskit.default_threads`; ``PHITSKIT_THREADS`` overrides it); 0 = all cores;
        1 = single thread.
    navigate : float
        Steer the weight windows towards the aperture (``chwei`` of ``[T-WWG]``, see
        :func:`write_bsa_input`); 0 = uniform.
    seed : float, optional
        Initial random number; give each run its own to merge their dumps.
    folder, name, rerun : run folder (default ``phitskit_runs/<name>_<id>``); finished runs
        with the same input are reused unless ``rerun``.

    Returns
    -------
    bsa_result
        ``summary()``, ``beam_quality()``, ``criteria(limits, k)``, ``plot_spectrum()``.

    Raises
    ------
    phitskit.phits_run_error
        If PHITS finishes without the expected outputs (the message quotes ``phits.out``).
    """
    from .phits_io import resolve_threads, run_phits, say
    from .simulate import DEFAULT_RUN_DIR, phits_run_error, _tail
    import shutil
    import tempfile

    threads = resolve_threads(threads)
    if variance_reduction not in ("wwg", "importance", "none"):
        raise ValueError("variance_reduction must be 'wwg', 'importance' or 'none'")
    bsa = bsa if bsa is not None else kansai_bsa()
    wwg_batches = max(2, int(wwg_batches))
    wwg_hist = int(wwg_histories or max(int(histories) // 10, wwg_batches))
    wwg_cas = int(math.ceil(wwg_hist / wwg_batches))
    stem = "run"

    def plan(n):
        """``(protons per batch, input, weight-window input, run folder)`` for ``n`` batches."""
        cas = int(math.ceil(int(histories) / n))
        with tempfile.TemporaryDirectory() as td:
            text = write_bsa_input(Path(td) / f"{stem}.inp", bsa, maxcas=cas, maxbch=n,
                                   variance_reduction=variance_reduction, dump=dump,
                                   threads=threads, seed=seed,
                                   predefined_materials=predefined_materials).read_text()
            gen = None
            if variance_reduction == "wwg":
                gen = write_bsa_input(Path(td) / f"{stem}.inp", bsa, maxcas=wwg_cas,
                                      maxbch=wwg_batches, variance_reduction="wwg-generate",
                                      threads=threads, navigate=navigate, seed=seed,
                                      predefined_materials=predefined_materials).read_text()
        run_id = hashlib.sha1((text + (gen or "")).encode()).hexdigest()[:6]
        name_ = name or getattr(bsa, "RUN_NAME", "bsa")
        return cas, text, gen, (Path(folder) if folder is not None
                                else DEFAULT_RUN_DIR / f"{name_}_{run_id}")

    def finished(text, run_dir):
        inp = run_dir / f"{stem}.inp"
        return ((run_dir / "phitskit_run.json").exists() and inp.exists()
                and inp.read_text() == text
                and (variance_reduction != "wwg" or (run_dir / "wwg.out").exists()))

    auto = batches is None
    batches = min(100, max(10, int(histories) // 10_000)) if auto else max(1, int(batches))
    maxcas, text, gen_text, run_dir = plan(batches)
    if auto and batches != 10 and not rerun and not finished(text, run_dir):
        old = plan(10)                           # the default of phitskit <= 0.15.0
        if finished(old[1], old[3]):
            batches, (maxcas, text, gen_text, run_dir) = 10, old
    inp = run_dir / f"{stem}.inp"
    done = run_dir / "phitskit_run.json"
    cur = getattr(bsa, "proton_current_mA", 1.0)

    def fail(e, where, proc=None):
        msg = f"{e}\n\nLast lines of {where / 'phits.out'}:\n{_tail(where / 'phits.out')}"
        if proc is not None:
            out = ((getattr(proc, "stdout", "") or "") + (getattr(proc, "stderr", "") or "")).strip()
            msg += f"\n\nPHITS console output (end):\n{out[-2000:]}"
        return phits_run_error(msg)

    def load(cached, proc=None):
        try:
            sp = read_port_spectrum(run_dir / f"{stem}_port.out")
            q = read_beam_quantities(run_dir, stem)
        except (FileNotFoundError, ValueError) as e:
            raise fail(e, run_dir, proc) from None
        return bsa_result(sp["e_lo"], sp["e_hi"], sp["neutron"], sp["neutron_err"], sp.get("photon"),
                         sp.get("photon_err"), cur, maxcas * batches, cached, run_dir, inp, bsa, q,
                         variance_reduction)

    if not rerun and finished(text, run_dir):
        if verbose:
            print(f"Loading the finished run in {run_dir} (rerun=True to run PHITS again).")
        return load(True)
    run_dir.mkdir(parents=True, exist_ok=True)
    if done.exists():
        done.unlink()
    for old in run_dir.glob(f"{stem}_*.out"):
        old.unlink()
    t0 = time.time()
    if variance_reduction == "wwg":
        gen_dir = run_dir / "wwg_generation"
        gen_dir.mkdir(exist_ok=True)
        (gen_dir / f"{stem}.inp").write_text(gen_text)
        for old in list(gen_dir.glob("*.out")):
            old.unlink()
        if verbose:
            print(f"Step 1/2: running the WWG generator (a short PHITS run that makes the weight "
                  f"windows for the main run, {wwg_cas * wwg_batches:,} protons max) in "
                  f"{gen_dir} ...", flush=True)
        proc = run_phits(gen_dir / f"{stem}.inp", phits_path=phits_path, timeout=timeout,
                         label="BSA step 1/2, WWG generator")
        ww = gen_dir / "wwg.out"
        if not ww.exists() or "weight" not in ww.read_text(errors="replace").lower():
            raise fail("the [T-WWG] run wrote no [Weight Window] (wwg.out)", gen_dir, proc)
        shutil.copyfile(ww, run_dir / "wwg.out")
    inp.write_text(text)
    step = "step 2/2, " if variance_reduction == "wwg" else ""
    if verbose:
        print(f"{'Step 2/2: ' if step else ''}Running PHITS: BSA, {maxcas * batches:,} protons, in {run_dir} ...", flush=True)
    proc = run_phits(inp, phits_path=phits_path, timeout=timeout, label=f"BSA {step}main run")
    dt = time.time() - t0
    res = load(False, proc)
    done.write_text(json.dumps({"seconds": round(dt, 1), "histories": maxcas * batches,
                                "variance_reduction": variance_reduction,
                                "finished": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1))
    if verbose:
        say(f"Done in {dt:.0f} s.\n{res.summary()}")
    return res
```
### phitskit.bnct.bsa_result

```python
@dataclass
class bsa_result:
    """Port spectra and free-beam quantities of a BSA run.

    ``neutron`` and ``photon`` are fluences per energy bin per source proton [1/cm²], averaged
    over the collimator aperture just beyond the port. ``quantities`` holds the criterion
    tallies (:func:`read_beam_quantities`). Fluxes at the nominal current are
    ``value * PROTONS_PER_MA * current_mA`` [1/cm²/s].
    """

    e_lo: np.ndarray
    e_hi: np.ndarray
    neutron: np.ndarray
    neutron_err: np.ndarray
    photon: np.ndarray | None = None
    photon_err: np.ndarray | None = None
    current_mA: float = 1.0
    histories: int = 0
    cached: bool = False
    folder: Path | None = None
    input_file: Path | None = None
    bsa: object = None
    quantities: dict | None = None
    variance_reduction: str = "importance"

    @property
    def e_mid(self):
        return np.sqrt(self.e_lo * self.e_hi)

    def flux(self, emin=0.0, emax=np.inf, particle="neutron", per_mA=True) -> tuple:
        """Integrated flux in ``[emin, emax]`` MeV from the spectrum, and its relative error.

        Bins cut by a limit are split assuming a constant flux per unit lethargy.
        Units: 1/cm²/s at ``current_mA`` (``per_mA=True``) or 1/cm²/source proton.
        """
        v = getattr(self, particle)
        e = getattr(self, particle + "_err")
        f = _bin_fraction(self.e_lo, self.e_hi, emin, emax)
        val = float((v * f).sum())
        var = float(((v * f * e) ** 2).sum())
        rel = math.sqrt(var) / val if val > 0 else float("nan")
        scale = PROTONS_PER_MA * self.current_mA if per_mA else 1.0
        return val * scale, rel

    @property
    def components(self) -> dict:
        """Thermal (< 0.5 eV), epithermal (0.5 eV - 10 keV) and fast (> 10 keV) neutron flux
        and the photon flux [1/cm²/s] from the spectrum, with their flux ratios."""
        th = self.flux(0, THERMAL_MAX)[0]
        ep = self.flux(THERMAL_MAX, EPITHERMAL_MAX)[0]
        fa = self.flux(EPITHERMAL_MAX)[0]
        ph = self.flux(particle="photon")[0] if self.photon is not None else float("nan")
        return {"thermal": th, "epithermal": ep, "fast": fa, "photon": ph,
                "thermal/epithermal": th / ep if ep else float("nan"),
                "fast/epithermal": fa / ep if ep else float("nan")}

    def beam_quality(self) -> dict:
        """The five free-beam criteria ``{name: (value, rel_err)}``.

        ``phi_epi`` [1/cm²/s at ``current_mA``], ``th_epi`` (thermal / epithermal flux),
        ``J_phi`` (epithermal current / flux), ``Df_phi`` and ``Dg_phi`` (fast-neutron and
        photon kerma in ICRU tissue per epithermal fluence, Gy cm²). Ratio errors assume
        independent tallies.
        """
        if not self.quantities:
            raise ValueError("this run has no criterion tallies (re-run with simulate_bsa)")
        q = self.quantities
        scale = PROTONS_PER_MA * self.current_mA
        return {"phi_epi": (q["phi_epi"][0] * scale, q["phi_epi"][1]),
                "th_epi": _ratio(q["phi_th"], q["phi_epi"]),
                "J_phi": _ratio(q["J_epi"], q["phi_epi"]),
                "Df_phi": _ratio(q["D_fast"], q["phi_epi"]),
                "Dg_phi": _ratio(q["D_gamma"], q["phi_epi"])}

    def criteria(self, limits="iaea2023", k: float = 2.0):
        """Table of the five criteria against ``limits`` (``"iaea2023"``, ``"tecdoc1223"`` or a
        dict like :data:`BEAM_LIMITS` entries).

        Columns: the criterion, its ``symbol``, the ``value`` and its relative error in %, the
        ``limit``, ``adjusted`` and ``pass``. ``pass`` compares ``value`` with the limit.
        ``adjusted`` is the value moved by ``k`` standard uncertainties towards failing
        (value - k σ for a minimum, value + k σ for a maximum): if it also meets the limit,
        the statistical error of the run does not put the result in doubt.

        ``pass`` is ``"undetermined"`` when a quantity is exactly 0 or not a number: the run
        counted nothing for it, so it needs more histories.
        """
        import pandas as pd

        lim = BEAM_LIMITS[limits] if isinstance(limits, str) else limits
        rows = []
        for name, (v, r) in self.beam_quality().items():
            sense, L = lim[name]
            counted = bool(np.isfinite(v) and v != 0)
            sig = abs(v) * r if counted and np.isfinite(r) else float("nan")
            label, symbol = _CRITERIA[name]
            rows.append({"criterion": label, "symbol": symbol, "value": v, "rel_err_%": 100 * r,
                         "limit": f"{'≥' if sense == 'min' else '≤'} {L:g}",
                         "adjusted": v - k * sig if sense == "min" else v + k * sig,
                         "pass": (bool(v >= L if sense == "min" else v <= L) if counted
                                  else "undetermined")})
        return pd.DataFrame(rows)

    def summary(self) -> str:
        lines = [f"BSA port, {self.histories:,} protons, variance reduction: {self.variance_reduction}"
                 + (" (loaded)" if self.cached else "")]
        if self.quantities:
            bq = self.beam_quality()
            f = lambda k: (f"{bq[k][0]:.3e} ({100 * bq[k][1]:.1f} %)" if bq[k][0]
                           else "0 (nothing counted)")
            lines += [f"epithermal flux φ_epi {f('phi_epi')} /cm²/s at {self.current_mA:g} mA",
                      f"thermal/epithermal {f('th_epi')}   J/φ {f('J_phi')}",
                      f"fast dose/flux {f('Df_phi')} Gy cm²   gamma dose/flux {f('Dg_phi')} Gy cm²"]
            ref = getattr(self.bsa, "REFERENCE", None)
            if ref:
                lines.append(f"reference: {ref}")
            c = self.criteria()
            failed = [s for s, p in zip(c["symbol"], c["pass"]) if p is False]
            unknown = [s for s, p in zip(c["symbol"], c["pass"]) if p == "undetermined"]
            text = [f"not met: {', '.join(failed)}"] if failed else []
            if unknown:
                text.append(f"undetermined (nothing counted): {', '.join(unknown)}")
            lines.append("IAEA 2023 limits: " + ("; ".join(text) or "all met"))
        else:
            c = self.components
            lines.append(f"epithermal flux {c['epithermal']:.3e} /cm²/s at {self.current_mA:g} mA")
        if self.folder is not None:
            lines.append(f"run folder: {self.folder}")
        return "\n".join(lines)

    def __repr__(self):
        return f"<bsa_result\n{self.summary()}>"

    def to_dataframe(self):
        import pandas as pd

        df = pd.DataFrame({"e_lower_MeV": self.e_lo, "e_upper_MeV": self.e_hi,
                           "neutron_per_cm2_per_proton": self.neutron, "neutron_rel_err_%": 100 * self.neutron_err})
        if self.photon is not None:
            df["photon_per_cm2_per_proton"] = self.photon
            df["photon_rel_err_%"] = 100 * self.photon_err
        return df

    def read_dump(self):
        """The phase space stored by ``simulate_bsa(..., dump=True)`` as a
        :class:`phitskit.beam_dump`."""
        from .dump import beam_dump

        f = Path(self.folder) / "run_dump.out"
        if not f.exists():
            raise FileNotFoundError(f"{f} not found: run simulate_bsa(..., dump=True)")
        return beam_dump.read_phits(f, self.bsa)

    def plot_spectrum(self, ax=None, lethargy=True, photon=False, per_mA=True, title=False,
                      label=None):
        """Neutron spectrum (blue) at the port, per unit lethargy (E dφ/dE) by default;
        ``photon=True`` adds the photons (red). A second spectrum drawn on the same ``ax`` gets
        another line style and shade, and the legend then names the beams (``label``, default the
        BSA name). ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or
        your own text."""
        import matplotlib.pyplot as plt

        from .plotting import _spectrum_legend

        if ax is None:
            _, ax = plt.subplots(figsize=(7, 4.2))
        scale = PROTONS_PER_MA * self.current_mA if per_mA else 1.0
        parts = ["neutron"] + (["photon"] if photon and self.photon is not None else [])
        curves = []
        for part in parts:
            v = getattr(self, part) * scale
            y = v / np.log(self.e_hi / self.e_lo) if lethargy else v / (self.e_hi - self.e_lo)
            edges = np.r_[self.e_lo, self.e_hi[-1]]
            curves.append((part, ax.stairs(y, edges)))
        for e in (THERMAL_MAX, EPITHERMAL_MAX):
            ax.axvline(e, color="0.6", ls=":", lw=0.8)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("Energy (MeV)")
        unit = "/cm²/s" if per_mA else "cm⁻² per proton"
        ax.set_ylabel(("Flux per lethargy" if lethargy else "Flux per MeV") + f" ({unit})")
        from .dump import _BSA_LABEL

        run_name = getattr(self.bsa, "RUN_NAME", None)
        name = label or _BSA_LABEL.get(run_name) or getattr(self.bsa, "name", None) or "BSA"
        _spectrum_legend(ax, [(name, curves)], title, frameon=False)
        return ax
```
### phitskit.bnct.write_bsa_input

```python
def write_bsa_input(path, bsa=None, mode="spectrum", maxcas=100000, maxbch=10,
                    variance_reduction="importance", ww_file="wwg.out", wwg_mesh=(15.0, 5.0),
                    predefined_materials=True, energy_bins=130, map_resolution=1.0,
                    map_y_halfwidth=None, title=None, dump=False, threads=1, navigate=0.0,
                    seed=None, source=None, phantom=None, depth_step=0.5, tally_radius=1.0) -> Path:
    """Write a PHITS input of the BSA with a proton beam on its target.

    Parameters
    ----------
    path : output ``.inp`` path; tally files are named after its stem.
    bsa : :class:`kansai_bsa` (default) or a :class:`bsa_model`.
    mode : ``"spectrum"`` (transport: port spectra, the five free-beam criteria and an x-z
        flux map) or ``"gshow"`` (``icntl = 7``: geometry plot only).
    maxcas, maxbch : histories per batch, number of batches.
    variance_reduction : {"importance", "wwg", "wwg-generate", "none"}
        ``"importance"``: neutron importance doubling per layer from the Fe to the port (1 to
        16, not optimized). ``"wwg-generate"``: first step of the weight-window method, adds a
        ``[T-WWG]`` tally that writes ``ww_file``. ``"wwg"``: second step, reads the
        ``[Weight Window]`` section from ``ww_file`` with ``infl:``. ``"none"``: analog.
    ww_file : str
        Weight-window file, relative to the run folder.
    wwg_mesh : (float, float)
        Approximate x and z mesh sizes [cm] of ``[T-WWG]`` (one y bin). The mesh edges are
        integers, so PHITS moves them off any coinciding geometry surface.
    predefined_materials : bool
        Use the PHITS predefined material database (``@LEAD@`` ..., PHITS >= 3.37). False
        writes the same compositions element by element (any PHITS version).
    energy_bins : int
        Logarithmic energy bins of the port spectra from 1e-10 to 40 MeV.
    map_resolution : float
        Mesh size [cm] of the x-z neutron flux map.
    map_y_halfwidth : float, optional
        Half thickness in y [cm] of the x-z map. Default: the assembly radius, so the tally box
        contains the whole assembly (the map is then the flux averaged over y).
    dump : bool
        Also write the phase space of every neutron and photon that leaves the front face of
        the assembly (``<stem>_dump.out`` and ``<stem>_dump_dmp.out``), for a restart with
        ``s-type = 17`` (see :class:`phitskit.beam_dump`).
    threads : int
        OpenMP threads (``$OMP = threads`` on the first line of the input; 1 = single thread,
        0 = all cores).
    navigate : float
        ``chwei`` of ``[T-WWG]`` (with ``"wwg-generate"``): steer the particles towards the
        beam aperture with a history counter (PHITS manual: 20 to 200). 0 = uniform windows.
    seed : float, optional
        Initial random number (``rseed``).
    source : str, optional
        Lines of the ``[Source]`` section replacing the proton beam (a dump source:
        :meth:`phitskit.beam_dump.source`).
    phantom : :class:`phitskit.tissue_cylinder`, optional
        Tissue cylinder in front of the port; the port tallies are replaced by depth tallies
        with bins of ``depth_step`` cm and radius ``tally_radius`` cm. Used by
        :func:`phitskit.write_dump_input`.

    Returns
    -------
    pathlib.Path

    Notes
    -----
    All port tallies sit in a 1 cm air disc just beyond the port, with the aperture radius:

    ========================  ==================================================================
    ``<stem>_port.out``       neutron and photon fluence spectra
    ``<stem>_groups.out``     thermal (< 0.5 eV), epithermal (0.5 eV - 10 keV), fast neutron flux
    ``<stem>_current.out``    neutron current through the aperture ([T-Cross], same groups)
    ``<stem>_dose_fast.out``  fast-neutron kerma in ICRU soft tissue, ``(C m 1 -4)``, E > 10 keV
    ``<stem>_dose_gamma.out`` photon kerma in ICRU soft tissue, ``(C m -5 -6)``
    ``<stem>_flux_xz.out``    neutron fluence map
    ========================  ==================================================================

    Units: 1/cm²/source proton and Gy/source proton. ``C`` is :func:`kerma_constant`.
    Physics: ``negs = -1`` (kerma approximation, no electron transport), ``igamma = 2``
    (EBITEM photon de-excitation), ``dmax(1) = dmax(2) = 200`` MeV (JENDL-5 proton and neutron
    data where the PHITS package has them, 9Be proton data included; models elsewhere).
    """
    model, params = _as_model(bsa if bsa is not None else kansai_bsa())
    model.validate()
    if mode not in ("spectrum", "gshow"):
        raise ValueError("mode must be 'spectrum' or 'gshow'")
    if variance_reduction is None or variance_reduction is False:
        variance_reduction = "none"
    if variance_reduction is True:
        variance_reduction = "importance"
    if variance_reduction not in _VR:
        raise ValueError(f"variance_reduction must be one of {_VR}")
    path = Path(path)
    stem = path.stem
    mats = model.materials_used()
    if mode == "spectrum":
        mats = mats + ["tissue"] + (["b10"] if phantom is not None else [])
    matno = {k: i for i, k in enumerate(mats, 1)}

    # ---- surfaces: one cz per radius, one pz per plane, one kz per tapered boundary
    radii = sorted({g.r_out for s in model.slabs for g in s.segments if not g.tapered})
    cones = []                                        # (z_lo, z_hi, r_lo, r_hi)
    for s in model.slabs:
        for g in s.segments:
            if g.tapered:
                key = (s.z_lo, s.z_hi, g.r_out, g.r_hi)
                if key not in cones:
                    cones.append(key)
    def _cone(c):
        z0, z1, r0, r1 = c
        t = abs(r1 - r0) / (z1 - z0)
        apex = z0 + r0 * (z1 - z0) / (r0 - r1)
        return round(apex, 5), round(t * t, 8), (-1 if r1 < r0 else 1)

    kz = list(dict.fromkeys(_cone(c) for c in cones))   # one surface per distinct cone
    snum_k = {c: 200 + kz.index(_cone(c)) for c in cones}   # 200, 201, ...
    planes = sorted({s.z_lo for s in model.slabs} | {s.z_hi for s in model.slabs})
    snum_r = {r: 10 + i for i, r in enumerate(radii)}           # 10, 11, ...
    snum_z = {p: 50 + i for i, p in enumerate(planes)}           # 50, 51, ...
    if len(radii) > 40 or len(planes) > 40:
        raise ValueError("too many surfaces for the numbering scheme")
    R = model.radius
    S_ENV, S_REAR, S_FRONT, S_WORLD = snum_r[R], snum_z[model.z_rear], snum_z[model.z_front], 99

    icntl = 7 if mode == "gshow" else 0
    L = [f"$OMP = {int(threads)}"] if int(threads) != 1 else []
    L += [f"[ Title ]\n{title or (model.input_name or model.name) + ' (phitskit BSA)'}\n"]
    L += ["[ Parameters ]",
          f" icntl    = {icntl:>11d}",
          f" maxcas   = {int(maxcas):>11d}",
          f" maxbch   = {int(maxbch):>11d}",
          " negs     =          -1       $ kerma approximation, no electron transport",
          " igamma   =           2       $ EBITEM photon emission from de-excitation",
          " dmax(1)  =       200.0       $ proton nuclear data (JENDL-5) up to 200 MeV where available",
          " dmax(2)  =       200.0       $ neutron nuclear data up to 200 MeV where available",
          " file(6)  =  phits.out"]
    if seed is not None:
        L.append(f" rseed    = {float(seed):.6E}")
    L.append("")
    # ---- source: proton disc in the void bore, 5 cm before the target, traveling +z
    if params is not None:
        e0, rb = params.proton_energy, params.beam_radius
    else:
        e0, rb = 30.0, 5.0
    zs = model.source_z
    if source is not None:
        L += ["[ Source ]", source, ""]
    else:
        L += ["[ Source ]",
              "   s-type =   1                $ disc (cylinder of zero length)",
              "     proj =  proton",
              f"       e0 =  {e0:.4f}           $ MeV",
              f"       r0 =  {rb:.4f}            $ beam radius [cm], uniform",
              "       x0 =  0.0",
              "       y0 =  0.0",
              f"       z0 =  {zs:.4f}          $ in the vacuum bore, off every surface",
              f"       z1 =  {zs:.4f}",
              "      dir =   1.0              $ along +z, towards the Be target",
              ""]
    L.append("[ Material ]")
    for k in mats:
        p = getattr(params, "lif_mass_fraction", 0.5)
        m = BSA_MATERIALS[k]
        if k == "LiF-polyethylene" and abs(p - 0.5) > 1e-12:
            comp, dens = _lif_pe(p)
            m = bsa_material(k, f"polyethylene + natural LiF ({100*p:g}% LiF by mass)", dens, comp,
                            None, "poly.20t", m.color)
        L += m.lines(matno[k], predefined_materials)
    L.append("")

    L.append("[ Surface ]")
    for r in radii:
        L.append(f"  {snum_r[r]:<4d} cz   {r:.5f}")
    for p in planes:
        L.append(f"  {snum_z[p]:<4d} pz   {p:.5f}")
    for i, (apex, t2, sheet) in enumerate(kz):           # sheet: the nappe holding the frustum
        L.append(f"  {200 + i:<4d} kz   {apex:.5f}  {t2:.8f}  {sheet}"
                 f"   $ cone, apex at z = {apex:g}, tan^2 = {t2:g}")
    L.append(f"  {S_WORLD:<4d} so   300.0")
    if phantom is not None:
        z0 = model.port_z + phantom.gap
        L.append(f"  95   cz   {phantom.radius:.5f}")
        L.append(f"  96   pz   {z0:.5f}")
        L.append(f"  97   pz   {z0 + phantom.length:.5f}")
    L.append("")

    def bsurf(s, lo, hi):
        """Surface number of a radial boundary of slab ``s``: cz or kz."""
        if abs(lo - hi) < 1e-12:
            return snum_r[lo]
        return snum_k[(s.z_lo, s.z_hi, lo, hi)]

    L.append("[ Cell ]")
    rows = []
    aperture_cell = None
    inner = {id(g): rin for sl in model.slabs for g, rin, _ in model.bounds(sl)}
    for n, s, g, r_in in model.cells():
        expr = f"-{bsurf(s, g.r_out, g.r_hi)}"
        a0, a1 = inner[id(g)]
        if a0 > 0:
            expr += f" {bsurf(s, a0, a1)}"
        expr += f" {snum_z[s.z_lo]} -{snum_z[s.z_hi]}"
        if g.material == "void":
            head = f"  {n:<5d}  0              "
        else:
            m = BSA_MATERIALS[g.material]
            dens = m.density
            if g.material == "LiF-polyethylene" and params is not None:
                dens = _lif_pe(getattr(params, "lif_mass_fraction", 0.5))[1]
            head = f"  {n:<5d}  {matno[g.material]:<3d} {-dens:<11.6g}"
        rows.append(f"{head} {expr:<24s} $ {s.name}: {g.name}")
        if s is model.slabs[-1] and r_in == 0.0:
            aperture_cell = n
    L += rows
    if model.surroundings == "air":
        sur = f"{matno['air']:<3d} {-BSA_MATERIALS['air'].density:<11.6g}"
    else:
        sur = f"{0:<3d} {'':<11s}"
    what = model.surroundings
    if phantom is not None:
        L.append(f"  990    {matno['tissue']:<3d} {-BSA_MATERIALS['tissue'].density:<11.6g} -95 96 -97"
                 "                  $ tissue phantom")
    hole = " (95 : -96 : 97)" if phantom is not None else ""
    L.append(f"  997    {sur} -{S_WORLD} {S_FRONT}{hole}"
             f"                  $ {what} downstream of the port")
    L.append(f"  998    {sur} -{S_WORLD} -{S_FRONT} ({S_ENV} : -{S_REAR})"
             f"      $ {what} around and behind the assembly")
    L.append(f"  999    -1                  {S_WORLD}"
             "                       $ outer void")
    L.append("")

    if mode == "spectrum" and variance_reduction == "importance":
        L += ["[ Importance ]", "  part = neutron", "  reg    imp"]
        for n, s, g, r_in in model.cells():
            L.append(f"  {n:<5d}  {s.importance:g}")
        last = model.slabs[-1].importance
        L.append(f"  997    {last:g}")
        L.append("  998    1")
        L.append("")
    if mode == "spectrum" and variance_reduction == "wwg":
        L += [f"infl:{{{ww_file}}}            $ [Weight Window] from the [T-WWG] run", ""]

    zr = model.z_rear
    zf = max(model.z_front, model.port_z) + 20.0
    nx = max(1, int(round(2 * R / map_resolution)))
    nz = max(1, int(round((zf - zr) / map_resolution)))
    yh = float(map_y_halfwidth) if map_y_halfwidth else R
    if mode == "gshow":
        L += ["[ T-Gshow ]",
              "     mesh =  xyz",
              "   x-type =    2", f"     xmin =  {-R:.4f}", f"     xmax =  {R:.4f}", f"       nx =  {nx}",
              "   y-type =    2", "     ymin =  -0.5", "     ymax =   0.5", "       ny =    1",
              "   z-type =    2", f"     zmin =  {zr:.4f}", f"     zmax =  {zf:.4f}", f"       nz =  {nz}",
              "     axis =   xz",
              f"     file =  {stem}_gshow.out",
              "   output =    2            $ region boundaries and material colours",
              "   epsout =    1", ""]
    elif phantom is not None:
        from .dump import _phantom_section

        L += _phantom_section(phantom, model.port_z, stem, depth_step, tally_radius, matno)
    else:
        ne = int(energy_bins)
        zp = model.port_z
        ra = model.port_radius
        disc = ["     mesh =  r-z",
                "   r-type =    2", "     rmin =   0.0", f"     rmax =   {ra:.4f}", "       nr =    1",
                "   z-type =    2", f"     zmin =   {zp + 0.01:.4f}", f"     zmax =   {zp + 1.01:.4f}",
                "       nz =    1"]
        groups = ["   e-type =    1", "       ne =    3",
                  f"            0.0   {THERMAL_MAX:.1E}   {EPITHERMAL_MAX:.1E}   {E_MAX:.1f}"]
        L += ["[ T-Track ]",
              "    title = Neutron and photon spectra at the beam port (free in air)"] + disc + [
              "   e-type =    3", "     emin =   1.0E-10", f"     emax =   {E_MAX:.1f}", f"       ne =  {ne}",
              "     unit =    1            $ 1/cm^2/source",
              "     axis =  eng",
              f"     file =  {stem}_port.out",
              "     part =  neutron photon",
              "   epsout =    1", ""]
        L += ["[ T-Track ]",
              "    title = Thermal, epithermal and fast neutron flux at the port"] + disc + groups + [
              "     unit =    1            $ 1/cm^2/source",
              "     axis =  eng",
              f"     file =  {stem}_groups.out",
              "     part =  neutron",
              "   epsout =    0", ""]
        L += ["[ T-Cross ]",
              "    title = Neutron current through the beam port",
              "     mesh =  reg",
              "      reg =    1",
              "   r-from    r-to    area",
              f"   {aperture_cell:<8d}  997     {math.pi * ra * ra:.6f}"] + groups + [
              "     unit =    1            $ 1/cm^2/source",
              "     axis =  eng",
              "   output =  current",
              f"     file =  {stem}_current.out",
              "     part =  neutron",
              "   epsout =    0", ""]
        tis = matno["tissue"]
        L += ["[ T-Track ]",
              "    title = Fast-neutron kerma in ICRU soft tissue (E > 10 keV)"] + disc + [
              "   e-type =    1", "       ne =    1", f"            {EPITHERMAL_MAX:.1E}   {E_MAX:.1f}",
              "     unit =    1",
              "     part =  neutron",
              "   multiplier = all",
              "     part =  neutron",
              f"     emax =  {E_MAX:.1f}",
              "      mat   mset1",
              f"      all   ( {kerma_constant('tissue'):.6e} {tis} 1 -4 )    $ total xs x heating number",
              "     axis =  eng",
              f"     file =  {stem}_dose_fast.out",
              "   epsout =    0", ""]
        L += ["[ T-Track ]",
              "    title = Photon kerma in ICRU soft tissue"] + disc + [
              "   e-type =    1", "       ne =    1", f"            0.0   {E_MAX:.1f}",
              "     unit =    1",
              "     part =  photon",
              "   multiplier = all",
              "     part =  photon",
              f"     emax =  {E_MAX:.1f}",
              "      mat   mset1",
              f"      all   ( {kerma_constant('tissue'):.6e} {tis} -5 -6 )   $ total xs x photon heating",
              "     axis =  eng",
              f"     file =  {stem}_dose_gamma.out",
              "   epsout =    0", ""]
        L += ["[ T-Track ]",
              "    title = Neutron fluence in the x-z plane (all energies)",
              "     mesh =  xyz",
              "   x-type =    2", f"     xmin =  {-R:.4f}", f"     xmax =  {R:.4f}", f"       nx =  {nx}",
              "   y-type =    2", f"     ymin =  {-yh:.4f}", f"     ymax =  {yh:.4f}", "       ny =    1",
              "   z-type =    2", f"     zmin =  {zr:.4f}", f"     zmax =  {zf:.4f}", f"       nz =  {nz}",
              "   e-type =    2", "     emin =   1.0E-10", f"     emax =   {E_MAX:.1f}", "       ne =    1",
              "     unit =    1            $ 1/cm^2/source",
              "     axis =   xz",
              f"     file =  {stem}_flux_xz.out",
              "     part =  neutron",
              "     gshow =   1",
              "   epsout =    1", ""]
        if dump:
            front = [n for n, s, g, _ in model.cells() if s is model.slabs[-1]]
            L += ["[ T-Cross ]",
                  "    title = Phase space at the exit face of the BSA (dump source, s-type = 17)",
                  "     mesh =  reg",
                  f"      reg =    {len(front)}",
                  "   r-from    r-to    area"]
            L += [f"   {n:<8d}  997     1.0" for n in front]
            L += ["   e-type =    1", "       ne =    1", f"            0.0   {E_MAX:.1f}",
                  "     unit =    1",
                  "     axis =  reg",
                  "   output =  current",
                  f"     file =  {stem}_dump.out",
                  "     part =  neutron photon",
                  "   epsout =    0",
                  f"     dump =   {len(DUMP_IDS)}            $ binary; kf x y z u v w e wt nocas nobch",
                  "            " + " ".join(str(i) for i in DUMP_IDS), ""]
        if variance_reduction == "wwg-generate" and navigate > 0:
            L += ["[ Counter ]",
                  "     counter = 1            $ particles that reach the beam aperture",
                  "     reg     in",
                  f"     {aperture_cell:<6d}   1", ""]
        if variance_reduction == "wwg-generate":
            dx, dz = wwg_mesh
            xr = math.ceil(R)
            wnx = max(1, int(round(2 * xr / dx)))
            wz0 = math.floor(model.z_rear)
            step = max(1, int(round(dz)))
            wnz = int(math.ceil((zp + 5.0 - wz0) / step))
            L += ["[ T-WWG ]",
                  "     mesh =  xyz",
                  "   x-type =    2", f"     xmin =  {-xr}", f"     xmax =  {xr}", f"       nx =  {wnx}",
                  "   y-type =    2", f"     ymin =  {-xr}", f"     ymax =  {xr}", "       ny =    1",
                  "   z-type =    2", f"     zmin =  {wz0}", f"     zmax =  {wz0 + step * wnz}",
                  f"       nz =  {wnz}",
                  "     part =  all",
                  "   e-type =    1", "       ne =    1", "            0.0   1.0E5",
                  "     axis =  wwg",
                  f"     file =  {ww_file}"]
            if navigate > 0:
                L.append(f" chwei(1) =  {float(navigate):g}")
            L.append("")
    L.append("[ End ]")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path
```
### phitskit.bnct.read_port_spectrum

```python
def read_port_spectrum(path) -> dict:
    """Read ``<stem>_port.out`` -> ``{"e_lo", "e_hi", "neutron", "neutron_err", "photon",
    "photon_err"}`` (fluence per energy bin per source proton, 1/cm²)."""
    from .tally import read_tally

    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no spectrum table (PHITS stopped early?)")
    tab = t.tables[0]
    out = {"e_lo": tab.lower, "e_hi": tab.upper}
    for tb in t.tables:
        for part in ("neutron", "photon"):
            if part in out:
                continue
            if part in tb.columns:                       # samepage = part (one page, two columns)
                out[part], out[part + "_err"] = tb[part], tb.error(part)
            elif str(tb.page.get("part", "")).lower() == part:   # one page per particle
                out[part], out[part + "_err"] = tb.value(), tb.error()
    if "neutron" not in out:
        out["neutron"], out["neutron_err"] = tab.value(), tab.error()
    return out
```
### phitskit.bnct.read_beam_quantities

```python
def read_beam_quantities(folder, stem="run") -> dict:
    """Read the criterion tallies of a BSA run -> ``{name: (value, rel_err)}`` per source proton.

    Names: ``phi_th``, ``phi_epi``, ``phi_fast`` [1/cm²], ``J_th``, ``J_epi``, ``J_fast``
    [1/cm²], ``D_fast``, ``D_gamma`` [Gy].
    """
    folder = Path(folder)
    out = {}
    v, e = _read_rows(folder / f"{stem}_groups.out")
    for k, name in enumerate(("phi_th", "phi_epi", "phi_fast")):
        out[name] = (float(v[k]), float(e[k]))
    v, e = _read_rows(folder / f"{stem}_current.out")
    for k, name in enumerate(("J_th", "J_epi", "J_fast")):
        out[name] = (float(v[k]), float(e[k]))
    v, e = _read_rows(folder / f"{stem}_dose_fast.out")
    out["D_fast"] = (float(v[0]), float(e[0]))
    v, e = _read_rows(folder / f"{stem}_dose_gamma.out")
    out["D_gamma"] = (float(v[0]), float(e[0]))
    return out
```
### Beam-quality criteria

### phitskit.bnct.kerma_constant

```python
def kerma_constant(material: str = "tissue") -> float:
    """``C`` of the kerma multiplier ``(C m 1 -4)`` / ``(C m -5 -6)``: Gy per (MeV barn / cm²).

    ``C = 1.602177e-10 [Gy g/MeV] * n [atoms/g] * 1e-24 [cm²/barn]`` with ``n`` the total number
    of atoms per gram of the material, because PHITS multiplies the fluence by the
    cross section and heating number per atom of the mixture.
    """
    m = BSA_MATERIALS[material]
    n = sum(f * _NA / _ATOMIC_MASS[el] for el, f in m.composition)
    return 1.602177e-10 * n * 1e-24
```
### phitskit.bnct.BEAM_LIMITS

```python
# Free-beam (in-air) criteria: (quantity, sense, limit). "min": value must be >= limit.
BEAM_LIMITS = {
    # IAEA, Advances in BNCT, CRCP-BOR-002 (2023)
    "iaea2023": {"phi_epi": ("min", 5.0e8), "th_epi": ("max", 0.05), "J_phi": ("min", 0.7),
                 "Df_phi": ("max", 7.0e-13), "Dg_phi": ("max", 2.0e-13)},
    # IAEA-TECDOC-1223 (2001)
    "tecdoc1223": {"phi_epi": ("min", 1.0e9), "th_epi": ("max", 0.05), "J_phi": ("min", 0.7),
                   "Df_phi": ("max", 2.0e-13), "Dg_phi": ("max", 2.0e-13)},
}
```
### Generic coaxial assemblies

### phitskit.bnct.bsa_model

```python
@dataclass
class bsa_model:
    """A coaxial assembly: slabs that tile the cylinder ``r <= radius``, ``z_rear <= z <= z_front``.

    Everything outside the cylinder (inside a 300 cm sphere) is ``surroundings``: ``"air"``
    (default) or ``"void"``. The beam port is the plane ``z = port_z``; its aperture radius is
    ``port_radius``.
    """

    name: str
    slabs: list
    port_z: float
    port_radius: float
    source_z: float
    notes: list = field(default_factory=list)
    surroundings: str = "air"
    input_name: str | None = None     # name in the PHITS input title, when it is not ``name``

    @staticmethod
    def bounds(slab):
        """``[(segment, (r_in_lo, r_in_hi), (r_out_lo, r_out_hi)), ...]`` of one slab, where
        ``_lo``/``_hi`` are the radii at ``z_lo``/``z_hi``."""
        out, prev = [], (0.0, 0.0)
        for g in slab.segments:
            cur = (g.r_out, g.r_hi)
            out.append((g, prev, cur))
            prev = cur
        return out

    # ---- derived
    @property
    def radius(self) -> float:
        return self.slabs[0].segments[-1].r_out

    @property
    def z_rear(self) -> float:
        return self.slabs[0].z_lo

    @property
    def z_front(self) -> float:
        return self.slabs[-1].z_hi

    def validate(self):
        """Check that the slabs tile the envelope cylinder without gaps or overlaps."""
        R = self.radius
        for a, b in zip(self.slabs, self.slabs[1:]):
            if abs(a.z_hi - b.z_lo) > 1e-9:
                raise ValueError(f"slab '{a.name}' ends at z = {a.z_hi} but '{b.name}' starts at {b.z_lo}")
        for s in self.slabs:
            if not s.z_hi > s.z_lo:
                raise ValueError(f"slab '{s.name}' has zero or negative thickness")
            for r in ([g.r_out for g in s.segments], [g.r_hi for g in s.segments]):
                if any(b <= a for a, b in zip([0.0] + r, r)):
                    raise ValueError(f"slab '{s.name}': radii must increase, got {r}")
            if abs(s.segments[-1].r_out - R) > 1e-9 or s.segments[-1].tapered:
                raise ValueError(f"slab '{s.name}' must end with a cylinder at the envelope radius {R}")
            for g in s.segments:
                if g.material != "void" and g.material not in BSA_MATERIALS:
                    raise ValueError(f"unknown material '{g.material}' in slab '{s.name}'")
        if self.surroundings not in ("air", "void"):
            raise ValueError("surroundings must be 'air' or 'void'")
        if not self.z_rear < self.source_z < self.z_front:
            raise ValueError("the proton source must start inside the assembly's beam bore")
        return True

    def cells(self):
        """``[(cell_number, slab, segment, r_in), ...]`` in input order."""
        out = []
        for k, s in enumerate(self.slabs, 1):
            r_in = 0.0
            for j, g in enumerate(s.segments, 1):
                out.append((100 * k + j, s, g, r_in))
                r_in = g.r_out
        return out

    def materials_used(self) -> list[str]:
        used = []
        for _, _, g, _ in self.cells():
            if g.material != "void" and g.material not in used:
                used.append(g.material)
        if self.surroundings == "air" and "air" not in used:
            used.append("air")
        return used

    def materials(self):
        """The materials of the assembly as a pandas DataFrame: ``key`` (what ``include``,
        ``exclude`` and ``opacity`` of :meth:`plot_3d` take, e.g. ``"Pb"``),
        ``name``, density and the parts made of it."""
        import pandas as pd

        parts: dict[str, list] = {}
        for _, _, g, _ in self.cells():
            if g.name not in parts.setdefault(g.material, []):
                parts[g.material].append(g.name)
        rows = []
        for k in self.materials_used() + (["void"] if "void" in parts else []):
            m = BSA_MATERIALS.get(k)
            rows.append({"key": k, "name": m.display_name if m else "Void",
                         "density_g_cm3": None if m is None else round(m.density, 5),
                         "parts": ", ".join(p.replace("_", " ") for p in parts.get(k, []))
                         or "surroundings"})
        return pd.DataFrame(rows)

    def material_at(self, r, z):
        """Material key at radius ``r`` and axial position ``z`` (arrays), ``"outside"`` beyond."""
        r = np.asarray(r, float)
        z = np.asarray(z, float)
        out = np.full(np.broadcast(r, z).shape, "outside", dtype=object)
        rr, zz = np.broadcast_arrays(r, z)
        for s in self.slabs:
            inz = (zz >= s.z_lo) & (zz < s.z_hi)
            f = (zz - s.z_lo) / (s.z_hi - s.z_lo)
            for g, (a0, a1), (b0, b1) in self.bounds(s):
                m = inz & (rr >= a0 + (a1 - a0) * f) & (rr < b0 + (b1 - b0) * f)
                out[m] = g.material
        return out

    def table(self):
        """One row per cell: slab, part, material, z and r extents, density."""
        import pandas as pd

        rows = []
        for n, s, g, r_in in self.cells():
            m = BSA_MATERIALS.get(g.material)
            rows.append({"cell": n, "slab": s.name, "part": g.name, "material": g.material,
                         "density_g_cm3": None if m is None else round(m.density, 5),
                         "z_lo_cm": s.z_lo, "z_hi_cm": s.z_hi, "thickness_cm": round(s.z_hi - s.z_lo, 4),
                         "r_in_cm": r_in, "r_out_cm": g.r_out, "r_out_hi_cm": g.r_hi,
                         "importance": s.importance})
        return pd.DataFrame(rows)

    def plot(self, ax=None, half=False, legend=True, resolution=0.1, beam=True, title=True,
             **kw):
        """Section through the beam axis (x-z plane), colored by material.

        Returns the matplotlib axes. In a notebook, end the line with ``;`` or call
        ``plt.show()`` to hide the ``<Axes: ...>`` text that Jupyter prints for it.
        ``title``: the BSA name (``True``), a custom title, or ``False`` for none.
        """
        _check_bsa_kwargs("plot", kw)
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap
        from matplotlib.patches import Patch

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(9, 5.5))
        R = self.radius
        zlo, zhi = self.z_rear - 5, max(self.z_front, self.port_z) + 15
        z = np.arange(zlo, zhi, resolution)
        x = np.arange(0 if half else -R - 5, R + 5, resolution)
        Z, X = np.meshgrid(z, x)
        mat = self.material_at(np.abs(X), Z)
        mat[mat == "outside"] = self.surroundings
        keys = [k for k in self.materials_used()] + ["void"]
        idx = np.zeros(mat.shape, int)
        for i, k in enumerate(keys):
            idx[mat == k] = i
        colors = [BSA_MATERIALS[k].color if k in BSA_MATERIALS else "#1B2631" for k in keys]
        ax.imshow(idx, origin="lower", extent=(z[0], z[-1], x[0], x[-1]), cmap=ListedColormap(colors),
                  vmin=-0.5, vmax=len(keys) - 0.5, interpolation="nearest", aspect="equal")
        # outlines of every cell
        for s in self.slabs:
            for g, (a0, a1), (b0, b1) in self.bounds(s):
                for sign in ((1,) if half else (1, -1)):
                    ax.plot([s.z_lo, s.z_hi, s.z_hi, s.z_lo, s.z_lo],
                            [sign * a0, sign * a1, sign * b1, sign * b0, sign * a0],
                            color="0.25", lw=0.3)
        if beam:
            ax.annotate("", xy=(self.source_z + 4, 0), xytext=(zlo + 1, 0),
                        arrowprops=dict(arrowstyle="-|>", color="#C0392B", lw=1.6))
            ax.text(zlo + 1, 1.5, "p", color="#C0392B", fontsize=10)
            ax.axvline(self.port_z, color="#C0392B", ls="--", lw=0.8)
            # inside the plot: the text runs down from just below the top edge
            ax.text(self.port_z + 0.8, R + 3.5, "Beam port", color="#C0392B", fontsize=8,
                    rotation=90, ha="left", va="top")
        ax.set_xlabel("z (cm)  [beam direction]")
        ax.set_ylabel("x (cm)")
        _set_title(ax, title, self.name, fontsize=10)
        if legend:
            present = [k for k in keys if (mat == k).any()]
            handles = [Patch(facecolor=BSA_MATERIALS[k].color if k in BSA_MATERIALS else "#1B2631",
                             edgecolor="0.4", label=BSA_MATERIALS[k].display_name
                             if k in BSA_MATERIALS else "Void") for k in present]
            ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8,
                      frameon=False)
        return ax

    def plot_3d(self, **kw):
        """Interactive 3D cut-away view (Plotly). See :func:`phitskit.interactive.plot_bsa_3d`."""
        import inspect

        from .interactive import plot_bsa_3d

        known = inspect.signature(plot_bsa_3d).parameters
        _check_bsa_kwargs("plot_3d", {k: v for k, v in kw.items() if k not in known})
        return plot_bsa_3d(self, **kw)

    def csg_check(self, step=0.5, path=None):
        """Write the geometry, read it back with phitskit's CSG evaluator and count points that
        belong to no cell or to several cells (gaps and overlaps). Returns a dict."""
        import tempfile

        from .csg import parse_csg_input

        with tempfile.TemporaryDirectory() as td:
            p = Path(path) if path else Path(td) / "bsa_check.inp"
            write_bsa_input(p, self, mode="gshow")
            model = parse_csg_input(p)["model"]
        R = self.radius
        z = np.arange(self.z_rear - 3 + step / 2, self.port_z + 20, step)
        x = np.arange(-R - 3 + step / 2, R + 3, step)
        Z, X = np.meshgrid(z, x)
        Y = np.full_like(X, 0.013)
        cells = model.evaluate(X, Y, Z)
        count = sum(m.astype(int) for n, m in cells.items() if n != 999)
        inside = model.evaluate(X, Y, Z, cells=[999])[999] == 0
        return {"points": int(X.size), "gaps": int(((count == 0) & inside).sum()),
                "overlaps": int((count > 1).sum()), "cells": len(model.cells)}
```
### phitskit.bnct.bsa_slab

```python
@dataclass
class bsa_slab:
    """Axial slab ``z_lo <= z <= z_hi`` split radially into segments (inner to outer)."""

    name: str
    z_lo: float
    z_hi: float
    segments: list
    importance: float = 1.0
```
### phitskit.bnct.bsa_segment

```python
# --------------------------------------------------------------------------- generic geometry
@dataclass
class bsa_segment:
    """Radial segment of a slab: from the previous segment's outer boundary to ``r_out``.

    ``material`` is a key of :data:`BSA_MATERIALS` or ``"void"``. ``r_out_hi`` makes the outer
    boundary a cone (frustum): radius ``r_out`` at the slab's ``z_lo`` and ``r_out_hi`` at its
    ``z_hi`` (written as a one-sheet ``kz`` surface). ``None`` (default) is a cylinder.
    """

    r_out: float
    material: str
    name: str
    r_out_hi: float | None = None

    def __post_init__(self):
        self.material = material_key(self.material)

    @property
    def r_hi(self) -> float:
        """Outer radius at the slab's downstream face."""
        return self.r_out if self.r_out_hi is None else self.r_out_hi

    @property
    def tapered(self) -> bool:
        return self.r_out_hi is not None and abs(self.r_out_hi - self.r_out) > 1e-12
```
### phitskit.bnct.bsa_material

```python
# --------------------------------------------------------------------------- materials
@dataclass(frozen=True)
class bsa_material:
    """A material of the assembly.

    ``alias`` is the name in the PHITS predefined material database (PHITS >= 3.37,
    ``@ALIAS@``), or ``None`` when the material is not in it. ``composition`` lists
    ``(element, mass fraction)`` and is written instead of the alias with
    ``predefined_materials=False`` (any PHITS version). ``sab`` is the thermal scattering
    law (``MT`` line).
    """

    key: str
    label: str
    density: float
    composition: tuple
    alias: str | None = None
    sab: str | None = None
    color: str = "#cccccc"
    gas: bool = False
    description: str = ""     # longer text for input comments; ``label`` is the short name

    @property
    def comment(self) -> str:
        return self.description or self.label.replace("_", " ")

    @property
    def display_name(self) -> str:
        """``label`` in sentence case with spaces, for legends (``"Beryllium target"``)."""
        s = self.label.replace("_", " ")
        return s[:1].upper() + s[1:]

    def lines(self, n: int, predefined: bool = True) -> list[str]:
        if predefined and self.alias:
            return [f"mat[{n}]   @{self.alias}@   $ {self.comment}, {self.density:g} g/cm3 "
                    "(PHITS predefined material)"]
        comp = "  ".join(f"{el} {-frac:.7f}" for el, frac in self.composition)
        L = [f"mat[{n}]   {comp}" + ("  gas=1" if self.gas else "") + f"   $ {self.comment}"]
        if self.sab:
            L.append(f"mt{n}     {self.sab}")
        return L
```

(Page: https://rioagustian.github.io/phitskit/api/bnct)

## BNCT dump sources

### phitskit.dump.load_bsa_dump

```python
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
```
### phitskit.dump.beam_dump

```python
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
```
`pk.load_dump` is a short name of `pk.load_bsa_dump`.

### Neutron spectra

### phitskit.dump.plot_dump_spectra

```python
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
```
### phitskit.dump.dump_spectrum

```python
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
```
### Dose in a tissue cylinder

### phitskit.dump.simulate_dump

```python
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
```
### phitskit.dump.tissue_cylinder

```python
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
```
### phitskit.dump.dump_dose_result

```python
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
```
### phitskit.dump.write_dump_input

```python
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
```
### phitskit.dump.boron_kerma_constant

```python
def boron_kerma_constant() -> float:
    """``C`` of the boron kerma multiplier ``(C m 1 -4)`` for **1 ppm** (1 microgram per gram) of
    10B, with ``m`` a material of pure 10B: Gy per (MeV barn / cm²)."""
    return 1.602177e-10 * (1e-6 * 6.02214076e23 / 10.012937) * 1e-24
```

(Page: https://rioagustian.github.io/phitskit/api/dump)

## BNCT dosimetry

### phitskit.bnct_dose.simulate_bnct

```python
@renamed_kwargs(tumour="tumor", tumour_resolution="tumor_resolution")
def simulate_bnct(beam, phantom, position=None, direction="+x", tumor=None, gap: float = 2.0,
                  histories: int | None = None, batches: int | None = None, boron_ref_ppm: float = 1.0,
                  map_plane="auto", map_resolution=0.5, map_thickness=2.0,
                  tumor_resolution=0.25, radius=None, current_mA=None, folder=None, name=None,
                  rerun=False, bsa_kwargs=None, phits_path=None, timeout=None, verbose=True,
                  angle=None, tilt=None, allow_collision: bool = False, threads: int | None = None,
                  outfield_keep: float = 1.0, outfield_radius: float | None = None,
                  reproducible: bool = False, organ_mesh="auto",
                  organ_mesh_size: float = 24.0, organ_mesh_resolution: float = 0.5,
                  boron_method: str | None = None, protocol=None, include_other: bool = False,
                  _spec_obj=None) -> bnct_dose_result:
    """Irradiate a phantom with a BNCT beam and read the organ (and tumor) dose components.

    Parameters
    ----------
    beam : the beam of either BSA (``pk.load_bsa("kansai")`` or
        ``pk.load_bsa("R-0223")``) as a dump (``phitskit.beam_dump`` or a saved
        ``.npz``), a :class:`phitskit.bsa_result`, or the BSA model itself (then
        :func:`phitskit.simulate_bsa` runs first, with ``bsa_kwargs``).
    phantom : any phitskit phantom: MRCP (:func:`phitskit.load_mrcp`), ICRP 110 voxel
        (:func:`phitskit.load_voxel`) or ORNL stylized (:func:`phitskit.load_ornl`).
    position : center of the beam port in phantom coordinates [cm], outside the phantom box.
        Default: aimed at the tumor center, ``gap`` cm from the skin (:func:`aim_beam`).
    direction : beam direction, ``"+x"`` ... ``"-z"`` or a vector.
    angle, tilt : beam angle and tilt in degrees, instead of ``direction`` (either one replaces
        it; see :func:`beam_direction`). Angle 0 = from the front (anterior), 90 = from the
        phantom's left, 180 = from the back, 270 = from its right; tilt raises the source
        towards the head (90 = vertex). Handy for scanning beam angles in a loop. With tilt 0
        the dose map (``map_plane="auto"``) is the axial plane through the beam axis.
    tumor : :class:`tumor_sphere`, optional: center, GTV radius and CTV/PTV margins. Adds a
        fine dose mesh around the PTV for target doses and DVHs.
    gap : air gap [cm] used when ``position`` is aimed automatically.
    histories : source particles. Spectrum beam: default 1,000,000. Dump: default the whole
        dump (``beam.histories`` source protons); a smaller number runs only the particles of
        the first ``histories`` protons (whole batches, see :meth:`phitskit.beam_dump.first`),
        for quick tests. Doses stay correctly scaled either way; only the errors grow.
    batches : int, optional
        Batches of a spectrum beam. PHITS reports its progress at the end of a batch. Default:
        10 to 50, by ``histories``. A dump keeps its own batches, and a short run of a dump
        (``histories``) is split into at least 10 (:meth:`phitskit.beam_dump.rebatch`). Neither
        default changes the settings id, so finished runs are still loaded.
    boron_ref_ppm, map_plane, map_resolution, map_thickness, tumor_resolution : see
        :func:`write_bnct_input`.
    radius : beam radius [cm] of a spectrum beam (default: the BSA aperture).
    current_mA : proton current (default: the BSA's nominal current, else 1 mA).
    allow_collision : by default a set-up where the BSA (its envelope cylinder, behind the
        port) cuts into the body is refused with :class:`phitskit.bsa_collision_error`, as it
        cannot be done in a real treatment; ``True`` runs it anyway. The check needs the
        loaded phantom and a beam that knows its BSA (dump, BSA model or bsa_result); see
        :func:`phitskit.beam_setup` to preview it.
    outfield_keep : dump beams only: fraction of the dump particles that leave the BSA face
        outside the beam aperture which are transported (Russian roulette, their weight is
        divided by ``outfield_keep``; see :meth:`phitskit.beam_dump.roulette`). 1 (default)
        transports all. The expected doses stay the same, but the errors of doses that come
        from the out-of-field leakage grow; the dose in and near the beam barely changes. Most
        dump particles are out of field (about 96 % for ``"R-0223"``), so e.g. 0.1
        runs several times faster. Speed/accuracy trade-off: check the errors.
    outfield_radius : radius [cm] on the BSA face beyond which ``outfield_keep`` applies
        (default: the aperture radius). Much of the tumor dose comes from particles that leave
        just outside the aperture, so a larger radius (e.g. 15-20 cm) keeps the tumor and DVH
        errors close to a full run while the far leakage is still thinned out.
    threads : OpenMP threads of PHITS (``$OMP``). None (default): all logical cores but two
        (:func:`phitskit.default_threads`; ``PHITSKIT_THREADS`` overrides it); 0 = all cores;
        1 = single thread.
        Also used for the BSA run when ``beam`` is a BSA model (unless ``bsa_kwargs`` sets it).
        Does not change the settings id, so a finished run is reused whatever ``threads``.
    reproducible : dump beams on several threads only. False (default): the threads read the
        dump in turn (PHITS ``idmpomp = 1``), which scales much better; repeated runs then
        differ within their statistical errors. True: PHITS hands each thread its own
        histories from a copy of the dump in memory (``idmpomp = 0``), so the numbers are the
        same whatever the thread count, but extra threads gain little.
    organ_mesh : the organ dose mesh for organ peak doses and DVHs
        (:meth:`bnct_dose_result.organ_dvh_table`, :meth:`~bnct_dose_result.plot_organ_dvh`):
        ``"auto"`` (default) centers it on the tumor, or without one on the beam axis 5 cm
        under the skin; a point ``(x, y, z)`` [cm] centers it there; None leaves it out. Needs
        the loaded phantom (each mesh bin is split among the organs by element volume).
    organ_mesh_size, organ_mesh_resolution : side of the mesh cube and bin size [cm] (at most
        80 bins per axis; the box is clipped to the phantom). The default 24 cm covers the
        head or the irradiated part of the trunk.
    boron_method : how the 10B enters the calculation.

        * ``"explicit"``: every organ material holds the concentration of ``protocol`` and the
          GTV is a region with the tumor concentration (in the tissue it lies in), so the
          neutrons absorbed by the boron are taken out of the field. One run per set of
          concentrations; RBE and CBE can still be changed afterwards. ORNL and MRCP phantoms.
        * ``"scaled"``: ``boron_ref_ppm`` (1 ppm) everywhere; the boron dose is scaled to the
          protocol afterwards. One run serves every concentration, but the dose is
          overestimated, more so at high concentrations and in large tumors.
        * None (default): ``"explicit"``, or ``"scaled"`` with a warning where explicit is not
          possible (ICRP 110 voxel phantoms; an MRCP phantom that is not loaded, with a tumor).
          A finished scaled run in ``folder`` with the same settings is loaded, with a warning,
          not overwritten.
    protocol : :class:`bnct_protocol` with the concentrations of an ``"explicit"`` run (default
        ``bnct_protocol()``: 25 ppm in blood, 87.5 ppm in the tumor). Evaluating the result with
        other concentrations gives a warning.
    include_other : count the ``other`` component, the neutron kerma of every nucleus except B, N
        and H (O, C, P, Ca ...), weighted with ``rbe_hydrogen``. False (default): it is nearly
        negligible and left out of every dose, table and figure. PHITS scores it either way, so
        the option does not change the settings id: finished runs are reused, and
        ``res.include_other = True`` switches a result without running PHITS again.
    folder, name, rerun : run folder (default ``phitskit_runs/bnct_<bsa>_<phantom>_<id>``); a
        finished run with the same settings is loaded unless ``rerun``. A run finished by
        phitskit < 0.12 (no organ dose mesh) is loaded as it is; ``rerun=True`` adds the mesh.

    Returns
    -------
    bnct_dose_result
        Organ tables (``table``), tumor statistics (``target_table``, ``dvh``,
        ``prescription_time``) and figures (``plot_organs``, ``plot_map``, ``plot_dvh``).

    Raises
    ------
    phitskit.phits_run_error
        If PHITS finishes without the expected outputs.
    """
    from .phits_io import resolve_threads, run_phits, set_threads
    from .simulate import DEFAULT_RUN_DIR, phits_run_error, _tail

    if boron_method is not None and boron_method not in BORON_METHODS:
        raise ValueError(f"boron_method must be one of {', '.join(map(repr, BORON_METHODS))}")
    threads = resolve_threads(threads)
    sp = _spec_obj or _spec(phantom)
    default_method = boron_method is None
    if default_method:
        why = ("the ICRP 110 voxel phantoms" if sp.kind == "voxel" else
               "an MRCP phantom that is not loaded (phantom=)"
               if sp.phantom is None and tumor is not None else None)
        boron_method = "scaled" if why else "explicit"
        if why:
            warnings.warn(f"boron_method='explicit' is not available for {why}: using 'scaled', "
                          "which overestimates the boron dose at high concentrations. Pass "
                          "boron_method='scaled' to silence this warning.", stacklevel=2)
    explicit = boron_method == "explicit"
    if explicit and protocol is None:
        protocol = bnct_protocol()
    angled = angle is not None or tilt is not None
    if angled:
        angle, tilt = float(angle or 0.0), float(tilt or 0.0)
        direction = beam_direction(angle, tilt)
        if map_plane == "auto" and tilt == 0.0:
            map_plane = "xy"           # coplanar beams all lie in the axial plane: same map view
    if tumor is not None and not isinstance(tumor, tumor_sphere):
        raise TypeError("tumor must be a tumor_sphere")
    if verbose:
        print(f"Preparing the BNCT run on {sp.label}: beam position, collision check and PHITS "
              "input. The progress bar appears when PHITS starts.", flush=True)
    if position is None:
        if tumor is None:
            raise ValueError("give position=, or a tumor to aim at")
        if sp.phantom is None:
            raise ValueError("aiming needs the loaded phantom (or give position=)")
        position = aim_beam(sp.phantom, tumor, direction, gap=gap)

    def _refuse_collision():
        if allow_collision or sp.phantom is None:
            return
        from .beam_setup import bsa_collision_error, _bsa_model, beam_setup

        model = _bsa_model(beam_in) or _bsa_model(beam)
        if model is None:
            return
        chk = beam_setup(model, sp.phantom, position=position, direction=direction,
                         radius=1.0, warn=False)
        if chk.collides:
            raise bsa_collision_error(
                f"the BSA cuts {-chk.clearance:.1f} cm into the body at angle "
                f"{chk.angle:g} deg, tilt {chk.tilt:g} deg (port "
                f"{tuple(round(float(p), 1) for p in position)} cm): this set-up is not "
                "possible. Change the angle or tilt, increase gap, check it with "
                "pk.beam_setup(...).plot(), or pass allow_collision=True.")

    beam_in = beam
    kind = _kind(beam)
    checked = kind == "bsa"
    if checked:
        _refuse_collision()                    # before the (long) BSA run
        from .bnct import simulate_bsa

        if verbose:
            print("The beam is a BSA model, so PHITS simulates the BSA first.", flush=True)
        beam = simulate_bsa(beam, phits_path=phits_path, verbose=verbose,
                            **({"threads": threads} | (bsa_kwargs or {})))
        kind = "spectrum"
    if kind == "dump":
        beam = _load_dump(beam)
        if histories is not None and hasattr(beam, "first") and int(histories) < beam.histories:
            n_all = beam.histories
            beam = beam.first(histories)
            if verbose:
                print(f"Using the first {beam.histories:,} of the {n_all:,} source protons in "
                      "the dump.", flush=True)
        if float(outfield_keep) != 1.0:
            n_all = len(beam)
            beam = beam.roulette(outfield_keep, radius=outfield_radius)
            if verbose:
                print(f"Out-of-field roulette (keep {outfield_keep:g}): transporting "
                      f"{len(beam):,} of {n_all:,} dump particles.", flush=True)
    position = tuple(float(p) for p in position)
    bounds = sp.bounds
    organ_edges = _organ_mesh_edges(sp, organ_mesh, position, direction, tumor,
                                    organ_mesh_size, organ_mesh_resolution)
    if _inside_body(sp, np.array(position)):
        raise ValueError(f"the beam port {position} is inside the body; move it out "
                         "(phitskit.aim_beam)")
    if current_mA is None:
        current_mA = float(getattr(beam, "current_mA", None) or 1.0)
    bsa_name = getattr(getattr(beam, "bsa", None), "RUN_NAME", None) or (
        beam.bsa if isinstance(getattr(beam, "bsa", None), str) else None) or "bsa"

    loading = boron_loading.build(sp, protocol, tumor) if explicit else None
    tum = None if tumor is None else [list(tumor.center), tumor.gtv_radius, tumor.ctv_margin,
                                       tumor.ptv_margin, tumor_resolution]
    # the key "tumour" (British) is kept so runs made by phitskit <= 0.11.0 are still found
    settings = json.dumps({"phantom": sp.label, "position": position, "direction": str(direction)
                           if isinstance(direction, str) else list(map(float, direction)),
                           "histories": int(1_000_000 if histories is None else histories),
                           # None keeps the default of phitskit < 0.16, so its runs are found
                           "batches": 10 if batches is None else int(batches),
                           "ref": boron_ref_ppm, "map": [str(map_plane), map_resolution,
                                                         map_thickness], "tumour": tum,
                           "radius": radius, "box": np.round(bounds, 4).tolist(), "kind": kind,
                           "beam": _fingerprint(beam, kind)}, sort_keys=True)
    if default_method and explicit and folder is not None and not rerun:
        # a finished scaled run in this folder (phitskit < 0.15) is loaded, not overwritten
        rec = Path(folder) / "phitskit_run.json"
        if rec.exists():
            had = json.loads(rec.read_text()).get("settings", {})
            same = json.loads(settings)
            if "boron" not in had and all(had.get(k) == v for k, v in same.items() if k != "beam"):
                warnings.warn(f"{folder} holds a finished run with boron_method='scaled': loading "
                              "it. Use another folder, or rerun=True, for 'explicit'.",
                              stacklevel=2)
                boron_method, explicit, loading = "scaled", False, None
    if loading is not None:
        settings = json.dumps(json.loads(settings) | {"ref": None, "boron": loading.key()},
                              sort_keys=True)
    legacy_key = hashlib.sha1(settings.encode()).hexdigest()     # phitskit < 0.12: no organ mesh
    if organ_edges is not None:
        settings = json.dumps(json.loads(settings) | {"organ_mesh": [
            [round(float(e[0]), 4), round(float(e[-1]), 4), len(e) - 1] for e in organ_edges]},
            sort_keys=True)
    key = hashlib.sha1(settings.encode()).hexdigest()
    beam_fp = json.loads(settings)["beam"]
    run_dir = Path(folder) if folder is not None else (
        DEFAULT_RUN_DIR / f"bnct_{name or bsa_name}_{sp.label}_{legacy_key[:6]}")
    done = run_dir / "phitskit_run.json"
    stem = "run"
    plane = _map_plane(direction, map_plane)
    edges = tumor.grid(tumor_resolution) if tumor is not None else None

    def load(cached):
        try:
            od, maps, td = read_bnct_doses(run_dir, stem, 1.0 if explicit else boron_ref_ppm)
            if tumor is not None and len(td) != len(BNCT_COMPONENTS):
                raise FileNotFoundError(f"{run_dir}: tumor tallies missing")
        except (FileNotFoundError, ValueError, IndexError) as e:
            raise phits_run_error(f"{e}\n\nLast lines of phits.out:\n{_tail(run_dir / 'phits.out')}") from None
        region = {}
        if loading is not None:                    # boron per ppm at the local concentration
            od, region = loading.organ_doses(od)
            if "boron" in td:
                v, e = td["boron"]
                td["boron"] = (v / loading.mesh_ppm(edges), e)
            if "boron" in maps:
                lo, hi = sp.bounds[0] - 0.1, sp.bounds[1] + 0.1
                m = maps["boron"]
                m.values = m.values / loading.map_ppm(m, _map_edges(
                    plane, lo, hi, position, map_resolution, map_thickness))
        om = None
        if organ_edges is not None:
            md = _read_organ_mesh(run_dir, stem, 1.0 if explicit else boron_ref_ppm)
            if md and loading is not None:
                v, e = md["boron"]
                md["boron"] = (v / loading.mesh_ppm(organ_edges), e)
            if md:
                from .organ_mesh import organ_dose_mesh, organ_mesh_fractions

                oid, b, v, tot = organ_mesh_fractions(sp.phantom, organ_edges,
                                                      cache=run_dir / "organ_mesh_fractions.npz")
                om = organ_dose_mesh(organ_edges, md, oid, b, v, tot)
        meta = _run_meta(run_dir, beam_in, beam, kind, sp, current_mA, batches_run(),
                         dict(map_plane=plane, map_resolution=map_resolution,
                              tumor_resolution=tumor_resolution if tumor is not None else None,
                              organ_mesh_resolution=om.resolution if om is not None else None,
                              boron_method=boron_method, radius=radius,
                              boron_ref_ppm=None if explicit else boron_ref_ppm))
        from .dump import shown_name

        return bnct_dose_result(od, sp.organs, maps, current_mA, sp.name, td, tumor, edges,
                              sp.label, position=position, direction=direction, source_kind=kind,
                              label=shown_name(bsa_name), folder=run_dir, cached=cached,
                              angle=angle if angled else None, tilt=tilt if angled else None,
                              organ_mesh=om, meta=meta, boron=loading, tumor_region=region,
                              phantom=sp.phantom, include_other=bool(include_other),
                              phantom_dir=(Path(sp.files["node"]).parent
                                           if sp.kind == "mrcp" else None))

    def maxcas_maxbch():
        if kind == "dump":
            return int(getattr(beam, "maxcas", 1)), int(getattr(beam, "maxbch", 1))
        n = int(1_000_000 if histories is None else histories)
        mb = batches if batches is not None else min(50, max(10, n // 20_000), n // 100)
        mb = max(1, int(mb))
        return int(math.ceil(n / mb)), mb

    def batches_run():
        """Histories per batch and batches of the run in ``run_dir``."""
        from .phits_io import _run_plan

        cas, bch, _ = _run_plan(run_dir / f"{stem}.inp")
        return (cas, bch) if cas and bch else maxcas_maxbch()

    old_key = json.loads(done.read_text()).get("key") if done.exists() else None
    if not rerun and old_key in (key, legacy_key):
        if verbose:
            print(f"Loading the finished run in {run_dir} (rerun=True to run PHITS again).")
            if old_key != key:
                print("This run has no organ dose mesh (made by phitskit < 0.12); rerun=True "
                      "adds organ peak doses and DVHs.")
        if old_key != key:
            organ_edges = None
        return load(True)
    if not checked:
        _refuse_collision()
    run_dir.mkdir(parents=True, exist_ok=True)
    for old in [done, *run_dir.glob(f"{stem}_*.out")]:
        old.unlink(missing_ok=True)
    # a dump is written once, into _dumps/ next to the run folders, and shared by every run
    # that uses it (the whole "R-0223" dump is 1.2 GB)
    dump_file = None
    if kind == "dump":
        tag = beam_fp[:12]
        if hasattr(beam, "rebatch"):           # a short run: enough batches to see it advance
            split = beam.rebatch(min(10, max(1, beam.histories // 100)))
            if split is not beam:
                beam, tag = split, f"{tag}_{split.maxbch}"
        dump_file = run_dir.parent / "_dumps" / f"{bsa_name}_{tag}"
        if verbose and not dump_file.with_name(dump_file.name + "_dmp.out").exists():
            print(f"Writing the {len(beam):,} dump particles for PHITS (once per dump) ...",
                  flush=True)
    for old in (run_dir / "source.out", run_dir / "source_dmp.out"):
        old.unlink(missing_ok=True)            # copies left by phitskit <= 0.10.5
    src = bnct_source(beam, position, direction, run_dir, radius, dump_file=dump_file,
                      reproducible=reproducible or threads is None or int(threads) == 1)
    maxcas, maxbch = maxcas_maxbch()
    inp = write_bnct_input(run_dir / f"{stem}.inp", src, sp.phantom, maxcas, maxbch, boron_ref_ppm,
                           position, direction, plane, map_resolution, map_thickness, tumor,
                           tumor_resolution, f"BNCT {bsa_name} beam in {sp.label}",
                           organ_mesh_edges=organ_edges, _spec_obj=sp, loading=loading)
    if verbose:
        print(f"Running PHITS: {kind} beam on {sp.label} in {run_dir} ...", flush=True)
    set_threads(inp, threads)
    t0 = time.time()
    run_phits(inp, phits_path=phits_path, timeout=timeout, label=f"BNCT {sp.label}")
    res = load(False)
    done.write_text(json.dumps({"key": key, "seconds": round(time.time() - t0, 1),
                                "settings": json.loads(settings) | {"beam": "..."}}, indent=1))
    res.meta["seconds"] = round(time.time() - t0, 1)
    if verbose:
        print(f"Done in {time.time() - t0:.0f} s.")
    return res
```
### phitskit.bnct_dose.bnct_dose_result

```python
@dataclass
class bnct_dose_result:
    """Organ and tumor doses of a BNCT irradiation of a phantom.

    ``organ_dose[component][organ_id] = (Gy per source proton, relative error)``; the boron
    component is **per ppm of 10B**. ``maps`` holds the dose maps (:class:`phitskit.tally_map`, same
    units). With a tumor, ``target`` is its :class:`tumor_sphere`, ``tumor_dose[component] =
    (values[ix, iy, iz], rel_err)`` the dose mesh around it and ``tumor_edges`` the mesh
    edges. ``current_mA`` converts per-proton values to rates.
    ``boron_method`` tells how the boron was treated (see :func:`simulate_bnct`); for
    ``"explicit"`` runs ``boron`` holds the concentrations in the materials and
    ``tumor_region[component] = (Gy per source, rel_err)`` the mean over the GTV region itself.
    ``phantom`` is the phantom that was irradiated, when it was loaded (it draws the region
    outlines on the maps; an MRCP phantom that was not loaded is loaded on first use).
    ``include_other`` tells whether the doses count the ``other`` component (neutron kerma of
    every nucleus except B, N and H); False by default. Set it on a finished result to switch:
    tables, target doses, DVHs, limits, maps and figures follow, without a new PHITS run.
    """

    organ_dose: dict
    organs: dict
    maps: dict = field(default_factory=dict)
    current_mA: float = 1.0
    sex: str = "AM"
    tumor_dose: dict = field(default_factory=dict)
    target: object = None
    tumor_edges: tuple | None = None
    phantom_label: str = ""
    position: tuple = (0.0, 0.0, 0.0)
    direction: object = "+z"
    source_kind: str = "dump"
    label: str = ""
    folder: Path | None = None
    cached: bool = False
    angle: float | None = None
    tilt: float | None = None
    phantom: object = field(default=None, repr=False, compare=False)
    phantom_dir: Path | None = field(default=None, repr=False, compare=False)
    organ_mesh: object = None
    meta: dict = field(default_factory=dict)
    boron: object = None          # boron_loading of a run with boron_method="explicit"
    tumor_region: dict = field(default_factory=dict)
    include_other: bool = False   # count the neutron kerma of nuclei other than B, N and H

    @property
    def counted_components(self) -> tuple:
        """The components of :data:`BNCT_COMPONENTS` that the doses count: all of them, without
        ``other`` unless ``include_other``."""
        return tuple(c for c in BNCT_COMPONENTS if c != "other" or self.include_other)

    @property
    def boron_method(self) -> str:
        """``"explicit"`` when the transport had the real 10B concentrations, else ``"scaled"``."""
        return "scaled" if self.boron is None else "explicit"

    def _check_boron(self, protocol):
        if self.boron is not None:
            self.boron.check(protocol, self.organs)

    @property
    def rate(self) -> float:
        """Source protons per minute at ``current_mA``."""
        return PROTONS_PER_MA * self.current_mA * 60.0

    def _organ(self, key):
        if key in self.organs:
            return [self.organs[key]]
        ids = _organ_ids(self, key)
        return [self.organs[i] for i in ids if i in self.organs]

    def _mean(self, organs, comp):
        """Mass-weighted mean dose and its relative error over several organs."""
        num = var = mass = 0.0
        for o in organs:
            v, e = self.organ_dose[comp].get(o.id, (0.0, 0.0))
            m = o.mass or 1.0
            num += m * v
            var += (m * v * e) ** 2
            mass += m
        val = num / mass if mass else 0.0
        return val, (math.sqrt(var) / num if num > 0 else 0.0)

    @renamed_kwargs(tumour="tumor")
    def components(self, organ, protocol=None, tumor=False) -> dict:
        """Dose rates [Gy/min] of each component in ``organ`` (name, group, part of a name or
        ID; several organs are averaged by mass). With a ``protocol`` the boron dose is for its
        concentration (else per ppm) and ``weighted`` gives the Gy-Eq/min of each component.
        ``other`` is there only with ``include_other``."""
        self._check_boron(protocol)
        orgs = self._organ(organ)
        if not orgs:
            raise KeyError(organ)
        out = {}
        for comp in self.counted_components:
            v, e = self._mean(orgs, comp)
            out[comp] = (v * self.rate, e)
        if protocol is not None:
            ppm = (protocol.tumor_to_blood * protocol.blood_ppm if tumor else
                   sum(protocol.ppm(o) * (o.mass or 1) for o in orgs) / sum(o.mass or 1 for o in orgs))
            out["boron"] = (out["boron"][0] * ppm, out["boron"][1])
            fac = protocol.factors(orgs[0] if len(orgs) == 1 else None, tumor=tumor)
            if not tumor and len(orgs) > 1:      # mass-weighted CBE x concentration
                fac["boron"] = sum(protocol.cbe_for(o) * protocol.ppm(o) * (o.mass or 1)
                                   for o in orgs) / sum(o.mass or 1 for o in orgs)
            fac["boron"] = fac["boron"] / ppm if ppm else 0.0          # CBE only
            out["weighted"] = {c: out[c][0] * fac[c] for c in self.counted_components}
        return out

    @renamed_kwargs(tumour="tumor")
    def per_source(self, organ, protocol=None, tumor=False) -> dict:
        """Like :meth:`components`, but per source particle (Gy per source proton, or per source
        neutron for a :class:`phitskit.neutron_beam`) instead of Gy/min: the unit in which
        benchmark papers tabulate doses."""
        out = self.components(organ, protocol, tumor)
        r = self.rate
        res = {c: (out[c][0] / r, out[c][1]) for c in self.counted_components}
        if "weighted" in out:
            res["weighted"] = {c: v / r for c, v in out["weighted"].items()}
        return res

    def table(self, protocol=None, minutes: float | None = None, min_dose: float = 0.0):
        """One row per organ: absorbed dose of each counted component, total, and (with a
        protocol) the RBE/CBE-weighted dose. Rates in Gy/min and Gy-Eq/min, or doses for ``minutes`` of
        irradiation. Without a protocol the boron column is per ppm of 10B and excluded from
        the total."""
        import pandas as pd

        self._check_boron(protocol)
        t = 1.0 if minutes is None else float(minutes)
        unit = "Gy_per_min" if minutes is None else "Gy"
        rows = []
        for oid, org in sorted(self.organs.items()):
            if oid not in self.organ_dose["photon"]:
                continue
            row = {"organ_id": oid, "organ": org.name, "group": org.group, "mass_g": org.mass}
            fac = protocol.factors(org) if protocol else None
            ppm = protocol.ppm(org) if protocol else 1.0
            tot = wtot = 0.0
            err2 = 0.0
            for comp in self.counted_components:
                v, e = self.organ_dose[comp].get(oid, (0.0, 0.0))
                d = v * self.rate * t * (ppm if comp == "boron" else 1.0)
                row[f"{comp}_{unit}"] = d
                if comp != "boron" or protocol:
                    tot += d
                if protocol:
                    w = v * self.rate * t * fac[comp]
                    wtot += w
                    err2 += (w * e) ** 2
            row[f"total_{unit}"] = tot
            if protocol:
                row["boron_ppm"] = ppm
                row[f"weighted_{unit.replace('Gy', 'GyEq')}"] = wtot
                row["weighted_rel_err_%"] = 100 * math.sqrt(err2) / wtot if wtot > 0 else 0.0
            rows.append(row)
        df = pd.DataFrame(rows)
        if min_dose and len(df):
            df = df[df[f"total_{unit}"] >= min_dose]
        key = [c for c in df.columns if c.startswith("weighted_Gy")] or [f"total_{unit}"]
        return df.sort_values(key[0], ascending=False).reset_index(drop=True)

    def tumour(self, host, protocol) -> dict:
        """Deprecated alias of :meth:`tumor`."""
        from ._compat import _warn
        _warn("tumour()", "tumor()", 2)
        return self.tumor(host, protocol)

    def tumor(self, host, protocol) -> dict:
        """Dose rates of a tumor inside ``host`` (organ or group): the physical components of
        the host with the tumor boron concentration and CBE of ``protocol``."""
        return self.components(host, protocol, tumor=True)

    @renamed_kwargs(tumour="tumor")
    def weighted_rate(self, organ, protocol, tumor=False) -> float:
        """Weighted dose rate [Gy-Eq/min] in ``organ``."""
        return float(sum(self.components(organ, protocol, tumor)["weighted"].values()))

    @renamed_kwargs(tumour="tumor")
    def treatment_time(self, limit: float, organ, protocol, tumor=False) -> float:
        """Irradiation time [min] at which the mean weighted dose of ``organ`` reaches
        ``limit`` Gy-Eq. Organ means are lower than the peak dose; use a small organ or the
        dose map for a peak-dose constraint."""
        r = self.weighted_rate(organ, protocol, tumor)
        if r <= 0:
            raise ValueError(f"no dose in {organ!r}")
        return limit / r

    # ---- normal-tissue tolerance
    def tolerance_check(self, protocol, minutes=None, sets=None, limits=None, margin=0.8,
                        phantom_only=True, peak="max"):
        """Organ doses against normal-tissue limits (BNCT trials, AAPM TG-101, QUANTEC, ICRP):
        which limits are exceeded after ``minutes`` of irradiation and what effect to expect.
        See :func:`phitskit.check_tolerance` and :func:`phitskit.tolerance_table`."""
        from .tolerance import check_tolerance
        return check_tolerance(self, protocol, minutes, sets, limits, margin, phantom_only, peak)

    def tolerance_report(self, protocol, minutes, sets=None, limits=None, margin=0.8,
                         peak="max") -> str:
        """Text summary of :meth:`tolerance_check`: exceeded and near limits with their effects."""
        from .tolerance import tolerance_report
        return tolerance_report(self, protocol, minutes, sets, limits, margin, peak)

    def max_irradiation_time(self, protocol, sets=("bnct", "tg101"), limits=None, peak="max"):
        """Minutes until the first normal-tissue limit of ``sets`` is reached, and that limit
        (the dose-limiting organ) as a row of :meth:`tolerance_check`."""
        from .tolerance import max_irradiation_time
        return max_irradiation_time(self, protocol, sets, limits, peak)

    # ---- tumor target volumes
    def _target_arrays(self, protocol, minutes=None):
        """Weighted dose per mesh bin (Gy-Eq/min, or Gy-Eq for ``minutes``), the absorbed
        components, and the bin weights of each target volume."""
        if not self.tumor_dose or self.target is None:
            raise ValueError("this run has no tumor (simulate_bnct(..., tumor=tumor_sphere(...)))")
        self._check_boron(protocol)
        k = self.rate * (1.0 if minutes is None else float(minutes))
        fac = protocol.factors(tumor=True)
        comp = {c: self.tumor_dose[c][0] * k * (fac["boron"] / protocol.cbe_tumor
                                                if c == "boron" else 1.0)
                for c in self.counted_components}            # boron at tumor concentration
        wd = sum(self.tumor_dose[c][0] * fac[c] for c in self.counted_components) * k
        # a bin is in the body if it got dose or holds a body element of the phantom: a bin
        # inside the body that scored nothing (few histories) must stay in the volume
        inside = sum(self.tumor_dose[c][0] for c in BNCT_COMPONENTS if c != "boron") > 0
        occ = self._target_occupancy()
        if occ is not None and occ.shape == inside.shape:
            inside = inside | occ
        frac = self.target.fractions(self.tumor_edges)
        w = {s: f * inside for s, f in frac.items()}
        return wd, comp, w, frac

    def _target_occupancy(self):
        """Bins of the tumor mesh whose center lies in the body of the phantom (in a voxel with
        an organ, or in a tetrahedron), or None without the phantom. Computed once per result."""
        if getattr(self, "_occupancy", None) is not None:
            return self._occupancy
        ph = self._phantom()
        if ph is None:
            return None
        self._occupancy = _points_in_body(ph, [np.asarray(e, float) for e in self.tumor_edges])
        return self._occupancy

    def _target_mean_error(self, volume, weight, protocol) -> float:
        """Statistical error of the mean weighted dose [Gy-Eq per source] of a target volume.

        One neutron crosses many bins, so the bins are not independent. The GTV of an explicit
        run has a region tally, whose error PHITS computes per history; otherwise the bins are
        combined with a correlation ``exp(-distance / CORRELATION_CM)``. The neutron components
        come from the same neutrons (errors added), the photons from others (in quadrature).
        """
        fac = protocol.factors(tumor=True)
        neutron = photon = 0.0
        for c in self.counted_components:
            if volume == "GTV" and self.tumor_region:
                v, e = self.tumor_region[c]
                x = v * e * fac[c]
            else:
                v, e = self.tumor_dose[c]
                x = _correlated_error(weight * v * e, self.tumor_edges) * fac[c] / weight.sum()
            if c == "photon":
                photon = x
            else:
                neutron += x
        return math.hypot(neutron, photon)

    def target_table(self, protocol, minutes=None):
        """Dose statistics of the GTV, CTV and PTV: mean, minimum, maximum, D98, D95, D90, D50
        and D2 of the weighted dose (Gy-Eq/min, or Gy-Eq after ``minutes``), the mean of each
        absorbed component (boron at the tumor concentration), the nominal volume and the part
        of it that lies in the body. ``mean_rel_err_%`` is the statistical error of the mean in %: from
        the GTV region tally of an explicit run, else estimated from the correlated mesh bins."""
        import pandas as pd

        wd, comp, w, frac = self._target_arrays(protocol, minutes)
        unit = "GyEq_per_min" if minutes is None else "GyEq"
        cunit = "Gy_per_min" if minutes is None else "Gy"
        vols = self.target.volumes
        k = self.rate * (1.0 if minutes is None else float(minutes))
        rows = []
        for s in ("GTV", "CTV", "PTV"):
            ws = w[s]
            if ws.sum() <= 0:
                rows.append({"volume": s, "nominal_cm3": vols[s], "in_body": 0.0})
                continue
            mean = float((ws * wd).sum() / ws.sum())
            e = self._target_mean_error(s, ws, protocol) * k / mean if mean > 0 else 0.0
            d, v = self._dvh(wd, ws)
            row = {"volume": s, "radius_cm": self.target.radii[s], "nominal_cm3": vols[s],
                   "in_body": float(ws.sum() / frac[s].sum()),
                   f"mean_{unit}": mean, "mean_rel_err_%": 100 * e,
                   f"min_{unit}": float(wd[ws > 0].min()), f"max_{unit}": float(wd[ws > 0].max())}
            for q in (98, 95, 90, 50, 2):
                row[f"D{q}_{unit}"] = float(np.interp(q / 100.0, v, d))
            for c in self.counted_components:
                row[f"{c}_{cunit}"] = float((ws * comp[c]).sum() / ws.sum())
            rows.append(row)
        return pd.DataFrame(rows)

    @staticmethod
    def _dvh(dose, weight):
        """Cumulative DVH: doses (descending) and the fraction of volume receiving at least
        each dose."""
        m = weight > 0
        d, w = dose[m].ravel(), weight[m].ravel()
        o = np.argsort(d)[::-1]
        d, w = d[o], w[o]
        return d, np.cumsum(w) / w.sum()

    def dvh(self, protocol, volume="GTV", minutes=None):
        """Cumulative dose-volume histogram of a target volume: ``(dose, fraction)`` arrays,
        ``fraction[i]`` = part of the volume (in the body) receiving at least ``dose[i]``."""
        wd, _, w, _ = self._target_arrays(protocol, minutes)
        return self._dvh(wd, w[volume])

    def prescription_time(self, dose: float, protocol, volume="GTV", metric="D90") -> float:
        """Irradiation time [min] for ``metric`` (``"mean"``, ``"min"``, ``"D95"``, ``"D90"``
        ...) of ``volume`` to reach ``dose`` Gy-Eq."""
        t = self.target_table(protocol).set_index("volume")
        key = f"{metric}_GyEq_per_min"
        if key not in t.columns:
            raise ValueError(f"unknown metric {metric!r}")
        r = float(t.loc[volume, key])
        if not r > 0:
            raise ValueError(f"no dose in the {volume}")
        return dose / r

    def plot_dvh(self, protocol, minutes=None, ax=None, volumes=("GTV", "CTV", "PTV"),
                 title=False):
        """Cumulative DVHs of the target volumes (weighted dose).

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        if ax is None:
            _, ax = plt.subplots(figsize=(6.5, 4.2))
        colors = {"GTV": "#257de0", "CTV": "#f47230", "PTV": "#00b894"}
        for s in volumes:
            d, v = self.dvh(protocol, s, minutes)
            ax.plot(np.r_[0.0, d[::-1]], 100 * np.r_[1.0, v[::-1]], color=colors.get(s), lw=2,
                    label=f"{s} (r = {self.target.radii[s]:g} cm)")
        ax.set_xlabel("Weighted dose " + ("rate (Gy-Eq/min)" if minutes is None
                                          else f"after {minutes:.1f} min (Gy-Eq)"))
        ax.set_ylabel("Volume (%)")
        ax.set_ylim(0, 102)
        ax.set_xlim(left=0)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(color="0.9", lw=0.6)
        ax.legend(frameon=False)
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: target dose-volume histogram")
        return ax

    # ---- organ dose mesh: peak doses and organ DVHs
    def _require_mesh(self):
        om = self.organ_mesh
        if om is None or not om.dose:
            raise ValueError("this run has no organ dose mesh: run simulate_bnct with "
                             "organ_mesh='auto' (the default) and the loaded phantom")
        return om

    def _mesh_organ(self, oid, protocol, minutes=None):
        """Weighted dose (Gy-Eq/min, or Gy-Eq for ``minutes``), volume [cm3] and relative error
        of the organ dose mesh bins of one organ, with that organ's boron and CBE."""
        om = self._require_mesh()
        self._check_boron(protocol)
        sel = om.organ_id == oid
        b, vol = om.bin[sel], om.volume[sel]
        org = self.organs.get(int(oid))
        fac = protocol.factors(org) if org is not None else protocol.factors()
        k = self.rate * (1.0 if minutes is None else float(minutes))
        wd = np.zeros(len(b))
        var = np.zeros(len(b))
        for c in self.counted_components:
            v, e = om.flat(c)
            x = v[b] * fac[c]
            wd += x
            var += (x * e[b]) ** 2
        # every bin here holds part of the organ (from the phantom geometry), so a bin that
        # scored no dose stays in the organ volume with dose 0
        wd = wd * k
        rel = np.where(wd > 0, np.sqrt(var) * k / np.where(wd > 0, wd, 1.0), 0.0)
        return wd, vol, rel

    def _mesh_ids(self, organs=None) -> list[int]:
        om = self._require_mesh()
        have = set(om.organ_ids())
        if organs is None:
            return sorted(have)
        keys = [organs] if isinstance(organs, (str, int, np.integer)) else list(organs)
        ids = []
        for k in keys:
            ids += [o.id for o in self._organ(k)]
        return [i for i in dict.fromkeys(ids) if i in have]

    def organ_dvh(self, organ, protocol, minutes=None, absolute: bool = False):
        """Cumulative DVH of an organ (name, part of a name, tissue group or ID; several organs
        are combined, each with its own boron and CBE) from the organ dose mesh:
        ``(dose, volume)`` with ``volume[i]`` the part of the organ (or, ``absolute=True``, the
        cm3) receiving at least ``dose[i]`` Gy-Eq/min (Gy-Eq after ``minutes``). Only the part
        of the organ inside the mesh counts."""
        from .organ_mesh import dvh_curve

        ids = self._mesh_ids(organ)
        if not ids:
            raise KeyError(f"{organ!r} is not in the organ dose mesh")
        parts = [self._mesh_organ(i, protocol, minutes)[:2] for i in ids]
        d = np.concatenate([p[0] for p in parts])
        v = np.concatenate([p[1] for p in parts])
        d, cum = dvh_curve(d, v)
        return d, (cum if absolute else cum / cum[-1])

    def organ_dvh_table(self, protocol, minutes=None, organs=None, min_volume: float = 0.0):
        """Dose-volume statistics of every organ in the organ dose mesh (or of ``organs``):
        mean, max (highest bin), D0.1cc and D1cc (lowest dose in the hottest 0.1 and 1 cm3),
        D2, D50 and D98 (ICRU 83 near-maximum, median, near-minimum) of the weighted dose, in
        Gy-Eq/min or Gy-Eq after ``minutes``; ``max_rel_err_%`` is the statistical error in %
        of the highest bin, ``mesh_cm3`` the organ volume in the mesh and ``coverage`` its part of the
        whole organ. Sorted by max, highest first."""
        import pandas as pd
        from .organ_mesh import dose_at_fraction, dose_at_volume

        om = self._require_mesh()
        u = "GyEq_per_min" if minutes is None else "GyEq"
        rows = []
        for oid in self._mesh_ids(organs):
            d, v, e = self._mesh_organ(oid, protocol, minutes)
            if not len(d) or v.sum() < min_volume:
                continue
            org = self.organs.get(oid)
            i = int(np.argmax(d))
            row = {"organ_id": oid, "organ": org.name if org else str(oid),
                   "group": org.group if org else "", "mesh_cm3": float(v.sum()),
                   "coverage": om.coverage(oid), f"mean_{u}": float((d * v).sum() / v.sum()),
                   f"max_{u}": float(d[i]), "max_rel_err_%": 100 * float(e[i]),
                   f"D0.1cc_{u}": dose_at_volume(d, v, 0.1), f"D1cc_{u}": dose_at_volume(d, v, 1.0)}
            for q in (2, 50, 98):
                row[f"D{q}_{u}"] = dose_at_fraction(d, v, q / 100.0)
            rows.append(row)
        df = pd.DataFrame(rows)
        if len(df):
            df = df.sort_values(f"max_{u}", ascending=False).reset_index(drop=True)
        return df

    def organ_peak(self, organ, protocol, minutes=None, metric: str = "max") -> float:
        """Peak weighted dose of an organ (several organs: the highest) from the organ dose
        mesh: ``metric`` = ``"max"`` (highest bin), ``"D0.1cc"``, ``"D1cc"`` or ``"D2"``. A
        volume metric of an organ smaller than that volume falls back to ``"max"``. ``nan`` if
        the organ is not in the mesh."""
        from .organ_mesh import dose_at_fraction, dose_at_volume

        if metric not in ("max", "D0.1cc", "D1cc", "D2"):
            raise ValueError("metric must be 'max', 'D0.1cc', 'D1cc' or 'D2'")
        out = float("nan")
        for oid in self._mesh_ids(organ):
            d, v, _ = self._mesh_organ(oid, protocol, minutes)
            if not len(d):
                continue
            if metric == "D2":
                x = dose_at_fraction(d, v, 0.02)
            elif metric != "max":
                x = dose_at_volume(d, v, 0.1 if metric == "D0.1cc" else 1.0)
            else:
                x = float("nan")
            if math.isnan(x):
                x = float(d.max())
            out = x if math.isnan(out) else max(out, x)
        return out

    def plot_organ_dvh(self, protocol, organs=None, n: int = 8, minutes=None, ax=None,
                       cumulative: bool = True, bins: int = 60, min_volume: float = 0.5,
                       targets="auto", title=False):
        """DVHs of organs from the organ dose mesh. ``organs=None`` shows the ``n`` organs with
        the highest D1cc (at least ``min_volume`` cm3 in the mesh); otherwise one curve per
        name (a group or part of a name combines its organs). ``cumulative=False`` draws the
        differential DVH, i.e. the dose histogram of each organ (percent of its volume per
        bin).

        ``targets`` adds the tumor target volumes to the same plot (thick dashed lines, tumor
        boron and CBE): ``"auto"`` (default) = the GTV when the run has a tumor, a name or a
        list such as ``("GTV", "CTV", "PTV")``, or None for organs only.

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        u = "GyEq_per_min" if minutes is None else "GyEq"
        if organs is None:
            tab = self.organ_dvh_table(protocol, minutes, min_volume=min_volume)
            if not len(tab):
                raise ValueError("no organ in the organ dose mesh")
            key = f"D1cc_{u}"
            tab = tab.assign(_k=tab[key].fillna(tab[f"max_{u}"])).sort_values("_k", ascending=False)
            curves = [(int(i), display_label(name)) for i, name in zip(tab["organ_id"].head(n), tab["organ"].head(n))]
        else:
            names = [organs] if isinstance(organs, (str, int)) else list(organs)
            curves = [(k, display_label(k)) for k in names]
        if ax is None:
            _, ax = plt.subplots(figsize=(7.0, 4.4))
        colors = plt.get_cmap("tab10").colors
        data = [(self.organ_dvh(key, protocol, minutes), label, None) for key, label in curves]
        has_tumor = self.target is not None and bool(self.tumor_dose)
        if isinstance(targets, str) and targets == "auto":
            targets = ("GTV",) if has_tumor else ()
        elif targets is None:
            targets = ()
        elif isinstance(targets, str):
            targets = (targets,)
        if targets and not has_tumor:
            raise ValueError("this run has no tumor: simulate_bnct(..., tumor=tumor_sphere(...))")
        tcol = {"GTV": "#d62728", "CTV": "#7f3fbf", "PTV": "#444444"}
        for s in targets:
            s = str(s).upper()
            if s not in tcol:
                raise ValueError("targets must be among 'GTV', 'CTV', 'PTV'")
            data.append((self.dvh(protocol, s, minutes), f"{s} (tumor)", tcol[s]))
        dmax = max(float(d[0].max()) for d, _, _ in data) if data else 1.0
        edges = np.linspace(0.0, dmax * 1.02, bins + 1)
        for k, ((d, v), label, tc) in enumerate(data):
            c = tc or colors[k % len(colors)]
            style = dict(color=c, lw=2.6 if tc else 1.8, ls="--" if tc else "-", label=label)
            if cumulative:
                ax.plot(np.r_[0.0, d[::-1]], 100 * np.r_[1.0, v[::-1]], **style)
            else:
                w = np.diff(np.r_[0.0, v])                    # volume fraction of each bin
                h, _ = np.histogram(d, edges, weights=w)
                ax.stairs(100 * h, edges, **style)
        ax.set_xlabel("Weighted dose " + ("rate (Gy-Eq/min)" if minutes is None
                                          else f"after {minutes:.1f} min (Gy-Eq)"))
        ax.set_ylabel("Volume (%)" if cumulative else "Volume per dose bin (%)")
        if cumulative:
            ax.set_ylim(0, 102)
        ax.set_xlim(left=0)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(color="0.9", lw=0.6)
        ax.legend(frameon=False, fontsize=8, ncol=2 if len(data) > 5 else 1)
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: organ dose-volume histogram")
        return ax

    # ---- maps
    @renamed_kwargs(tumour="tumor")
    def map(self, quantity="weighted", protocol=None, tumor=False):
        """``(values, a, b, (alabel, blabel))``: a map in Gy/min (absorbed component, boron per
        ppm without a protocol; ``"other"`` can always be asked for), or ``"weighted"`` Gy-Eq/min for normal tissue (the protocol's
        default ratio and CBE) or, with ``tumor=True``, for tumor at every point."""
        if not self.maps:
            raise ValueError("this run has no dose maps (map_plane=None)")
        self._check_boron(protocol)
        if quantity == "weighted":
            if protocol is None:
                raise ValueError("a weighted map needs a protocol")
            fac = protocol.factors(None, tumor=tumor)
            vals = sum(self.maps[c].values * fac[c] for c in self.counted_components)
        elif quantity == "total":
            vals = sum(self.maps[c].values for c in self.counted_components if c != "boron")
            if protocol is not None:
                vals = vals + self.maps["boron"].values * protocol.blood_ppm * protocol.default_ratio
        else:
            vals = self.maps[quantity].values
            if quantity == "boron" and protocol is not None:
                vals = vals * protocol.blood_ppm * (protocol.tumor_to_blood if tumor
                                                    else protocol.default_ratio)
        m = self.maps["photon"]
        return vals * self.rate, m.x, m.y, (m.xlabel, m.ylabel)

    # ---- plots
    def plot_organs(self, protocol, n: int = 12, organs=None, ax=None, minutes=None,
                    title=False):
        """Stacked horizontal bars of the weighted dose (rate) of each component, for the ``n``
        organs with the highest weighted dose (or the listed ``organs``). With ``include_other``
        there is also ``other``, the neutron dose from every nucleus except B, N and H (mostly O
        and C). The dose (rate) is at the proton current of the run (``current_mA``).

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        df = self.table(protocol, minutes)
        if organs is not None:
            keep = {o.id for k in organs for o in self._organ(k)}
            df = df[df["organ_id"].isin(keep)]
        df = df.head(n).iloc[::-1]
        if ax is None:
            _, ax = plt.subplots(figsize=(7.5, 0.38 * len(df) + 1.4))
        left = np.zeros(len(df))
        unit = "Gy_per_min" if minutes is None else "Gy"
        names = [display_label(s) for s in df["organ"]]
        for comp in self.counted_components:
            fac = np.array([protocol.factors(self.organs[i])[comp] for i in df["organ_id"]])
            ppm = np.array([protocol.ppm(self.organs[i]) for i in df["organ_id"]])
            w = df[f"{comp}_{unit}"].to_numpy() * (fac / ppm if comp == "boron" else fac)
            ax.barh(names, w, left=left, color=COMPONENT_COLORS[comp], height=0.62,
                    edgecolor="white", linewidth=1.0, label=comp)
            left += w
        ax.set_xlabel("Weighted dose " + ("rate (Gy-Eq/min)" if minutes is None
                                          else f"after {minutes:.1f} min (Gy-Eq)"))
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", color="0.9", lw=0.6)
        ax.set_axisbelow(True)
        ax.legend(frameon=False, ncol=len(self.counted_components), loc="lower center", bbox_to_anchor=(0.5, 1.0),
                  fontsize="small")
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: organ doses", pad=28)
        return ax

    @renamed_kwargs(tumour="tumor")
    def plot_map(self, quantity="weighted", protocol=None, tumor=False, ax=None, cmap="jet",
                 log=False, targets=True, outlines="organ", phantom=None, outline_style=None,
                 title=False):
        """Dose map through the beam axis (see :meth:`map`), with the outlines of the phantom's
        regions and the GTV, CTV and PTV where they cross its plane (``targets``). The map plane
        holds the beam axis; place the tumor on the axis (:func:`aim_beam`) to see it.

        ``outlines``: ``"organ"`` (default, every organ boundary), ``"group"`` (between tissue
        groups), ``"body"`` (skin only) or ``None``/``False`` (no outlines). They are drawn in
        the middle plane of the map slab, from ``phantom`` (default: the irradiated phantom).
        ``outline_style`` overrides the line style (:data:`phitskit.plotting.OUTLINE_STYLE`),
        e.g. ``{"color": "black", "halo": False}``.

        ``title``: ``False`` (default) for no title, ``True`` for an automatic one, or your own
        text."""
        import matplotlib as mpl
        import matplotlib.pyplot as plt

        from .plotting import _set_title

        v, x, y, (xl, yl) = self.map(quantity, protocol, tumor)
        if ax is None:
            _, ax = plt.subplots(figsize=(5.5, 7))
        pos = v[v > 0]
        norm = (mpl.colors.LogNorm(max(pos.max() * 1e-3, pos.min()), pos.max())
                if log and len(pos) else None)
        dx = (x[1] - x[0]) if len(x) > 1 else 1.0
        dy = (y[1] - y[0]) if len(y) > 1 else 1.0
        im = ax.imshow(np.ma.masked_less_equal(v, 0), origin="upper" if dy < 0 else "lower",
                       extent=(x[0] - dx / 2, x[-1] + dx / 2, min(y[0], y[-1]) - abs(dy) / 2,
                               max(y[0], y[-1]) + abs(dy) / 2), cmap=cmap, norm=norm,
                       aspect="equal")
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
        what = {"weighted": "Weighted dose rate (Gy-Eq/min)", "total": "Absorbed dose rate (Gy/min)"}
        lab = what.get(quantity, f"{quantity} dose rate (Gy/min" + (
            " per ppm)" if quantity == "boron" and protocol is None else ")"))
        plt.colorbar(im, ax=ax, label=lab + (", tumor" if tumor else ""), shrink=0.8)
        if outlines:
            self._draw_outlines(ax, xl, yl, outlines, phantom, outline_style)
        if self.target is not None and targets:
            self._draw_targets(ax, xl, yl)
        _set_title(ax, title, f"{self.phantom_label or 'BNCT'}: dose map")
        return ax

    def _phantom(self, phantom=None):
        """The irradiated phantom (loading an MRCP phantom from its files if needed), or None."""
        if phantom is not None:
            return phantom
        if self.phantom is None and self.phantom_dir is not None and \
                (self.phantom_label or "MRCP").startswith("MRCP"):
            from .phantom import load_mrcp

            try:
                self.phantom = load_mrcp(self.sex, phantom_dir=self.phantom_dir, verbose=False)
            except (OSError, ValueError) as e:
                warnings.warn(f"no region outlines: could not load the MRCP phantom ({e})",
                              stacklevel=4)
                self.phantom_dir = None
        return self.phantom

    def _draw_outlines(self, ax, xl, yl, level, phantom=None, style=None):
        """Outline the phantom's regions in the middle plane of the map."""
        from .plotting import plot_outlines

        h, v = xl.strip()[:1].lower(), yl.strip()[:1].lower()
        ph = self._phantom(phantom)
        if ph is None or not {h, v} <= set("xyz") or h == v:
            return
        normal = ({"x", "y", "z"} - {h, v}).pop()
        level = "organ" if level is True else level
        plot_outlines(ph, normal, float(self.position["xyz".index(normal)]), ax, level=level,
                      swap="xyz".index(h) > "xyz".index(v), **(style or {}))

    def _draw_targets(self, ax, xl, yl):
        """Outline the GTV, CTV and PTV where they cross the plane of the map."""
        from matplotlib.patches import Circle

        h, v = xl.strip()[:1].lower(), yl.strip()[:1].lower()
        if not {h, v} <= set("xyz") or h == v:
            return
        normal = ({"x", "y", "z"} - {h, v}).pop()
        slab = float(self.position["xyz".index(normal)])
        c = self.target.center
        styles = {"GTV": "-", "CTV": "--", "PTV": ":"}
        for k, r in _within(self.target, normal, slab).items():
            ax.add_patch(Circle((c["xyz".index(h)], c["xyz".index(v)]), r, fill=False,
                                color="white", lw=1.2, ls=styles[k]))
            ax.annotate(k, (c["xyz".index(h)] + r * 0.72, c["xyz".index(v)] + r * 0.72),
                        color="white", fontsize=7)

    def plot_slice(self, phantom=None, axis="z", value=None, protocol=None, quantity="weighted",
                   **kw):
        """Color the organs of a phantom cut by their mean dose rate (weighted with a
        protocol, else total absorbed), with the region outlines (``outlines=False`` to hide
        them). ``phantom`` defaults to the irradiated one; ``value`` defaults to the beam port
        coordinate. ``title=False`` removes the title; other arguments go to
        :func:`phitskit.plotting.plot_slice`."""
        phantom = self._phantom(phantom)
        if phantom is None:
            raise ValueError("give the phantom: plot_slice(phantom, ...)")
        df = self.table(protocol)
        col = [c for c in df.columns if c.startswith("weighted_Gy")] if (
            protocol is not None and quantity == "weighted") else ["total_Gy_per_min"]
        vals = dict(zip(df["organ_id"], df[col[0]]))
        if value is None:
            value = float(self.position["xyz".index(axis)])
        lab = "Weighted dose rate (Gy-Eq/min)" if "weighted" in col[0] else "Dose rate (Gy/min)"
        return phantom.plot_slice(axis, value, color_by="value", values=vals, value_label=lab,
                                  **kw)

    def summary(self, protocol=None) -> str:
        lines = [f"BNCT in {self.phantom_label or 'MRCP-' + self.sex}: "
                 f"{self.label or self.source_kind} beam at "
                 f"{tuple(round(float(p), 2) for p in self.position)} cm, "
                 + (f"angle {self.angle:g} deg, tilt {self.tilt or 0:g} deg"
                    if self.angle is not None or self.tilt is not None
                    else f"direction {self.direction}") + f", {self.current_mA:g} mA" + (" (loaded)" if self.cached else "")]
        df = self.table(protocol).head(5)
        col = [c for c in df.columns if c.startswith("weighted_Gy")] or ["total_Gy_per_min"]
        unit = "Gy-Eq/min" if protocol else "Gy/min"
        for _, r in df.iterrows():
            lines.append(f"  {r['organ']:<28s} {r[col[0]]:.3e} {unit}")
        if self.target is not None:
            t = self.target
            lines.append(f"tumor '{t.name}' at {t.center} cm: GTV r = {t.gtv_radius:g}, CTV +"
                         f"{t.ctv_margin:g}, PTV +{t.ptv_margin:g} cm")
            if protocol is not None and self.tumor_dose:
                tt = self.target_table(protocol).set_index("volume")
                for k in ("GTV", "CTV", "PTV"):
                    if "mean_GyEq_per_min" in tt.columns and tt.loc[k, "in_body"] > 0:
                        lines.append(f"  {k}: mean {tt.loc[k, 'mean_GyEq_per_min']:.3e}, "
                                     f"D90 {tt.loc[k, 'D90_GyEq_per_min']:.3e} Gy-Eq/min")
        if self.organ_mesh is not None and self.organ_mesh.dose:
            om = self.organ_mesh
            lines.append(f"organ dose mesh: {len(om.organ_ids())} organs, {om.resolution:g} cm "
                         "bins (organ_dvh_table, plot_organ_dvh)")
        if self.folder is not None:
            lines.append(f"run folder: {self.folder}")
        return "\n".join(lines)

    def report(self, protocol, minutes=None, path=None, n_organs: int = 10,
               sets=("bnct", "tg101"), peak: str = "max", limits=None) -> str:
        """Markdown dose report with what BNCT dosimetry papers report (IAEA 2023, section
        12.6; ICRU 83): set-up and proton charge, boron and RBE/CBE factors with the
        ``Gy (IsoE; ...)`` unit, tumor D98/D90/D50/D2, organ peaks and DVH statistics,
        normal-tissue limits, absorbed dose components, Monte Carlo details and the
        uncertainty. ``minutes=None`` uses the time at which the first limit of ``sets`` is
        reached; ``limits`` replaces the bundled limits. With ``path`` the report is also
        written to that file. See
        :func:`phitskit.bnct_report.bnct_report`."""
        from .bnct_report import bnct_report

        text = bnct_report(self, protocol, minutes, n_organs, sets, peak, limits)
        if path is not None:
            Path(path).write_text(text, encoding="utf-8")
        return text

    def __repr__(self):
        return f"<bnct_dose_result\n{self.summary()}>"

    def to_dataframe(self):
        """Raw per-proton values: one row per organ, ``<component>`` and
        ``<component>_rel_err_%`` (boron per ppm). Always holds all five scored components,
        ``other`` too, whatever ``include_other``."""
        import pandas as pd

        ids = sorted(self.organ_dose["photon"])
        df = pd.DataFrame({"organ_id": ids,
                           "organ": [self.organs[i].name if i in self.organs else "" for i in ids]})
        for c in BNCT_COMPONENTS:
            unit = "Gy_per_proton_per_ppm" if c == "boron" else "Gy_per_proton"
            df[f"{c}_{unit}"] = [self.organ_dose[c].get(i, (0, 0))[0] for i in ids]
            df[f"{c}_rel_err_%"] = [100 * self.organ_dose[c].get(i, (0, 0))[1] for i in ids]
        return df
```
### phitskit.bnct_dose.tumor_sphere

```python
# --------------------------------------------------------------------------- tumor
@dataclass(frozen=True)
class tumor_sphere:
    """A spherical tumor with its target volumes, for :func:`simulate_bnct`.

    Parameters
    ----------
    center : (x, y, z) [cm] in phantom coordinates (``print(phantom)`` shows their range; z = 0
        is near the middle of the body, not at the feet). :meth:`at` puts it at an organ's
        centroid.
    gtv_radius : radius of the gross tumor volume (GTV) [cm].
    ctv_margin : margin [cm] from the GTV to the clinical target volume (CTV, microscopic
        spread). The CTV is a sphere of radius ``gtv_radius + ctv_margin`` and contains the GTV.
    ptv_margin : margin [cm] from the CTV to the planning target volume (PTV, set-up and motion
        uncertainty). The PTV radius is ``gtv_radius + ctv_margin + ptv_margin``.
    name : label in tables and plots.

    Notes
    -----
    The tumor is a **scoring volume**, not a change of the phantom: the dose is computed in the
    phantom's own tissues (as a treatment planning system does on a CT), on a fine
    ``[T-Deposit] mesh = xyz`` around the PTV, with the tumor's boron concentration and CBE
    applied to the GTV, CTV and PTV (:class:`bnct_protocol`). Keep the PTV inside the body:
    mesh bins with no dose (outside the body) are left out of the target volumes.
    """

    center: tuple = (0.0, 0.0, 0.0)
    gtv_radius: float = 1.5
    ctv_margin: float = 0.5
    ptv_margin: float = 0.3
    name: str = "tumor"

    def __post_init__(self):
        c = tuple(float(v) for v in self.center)
        if len(c) != 3:
            raise ValueError("center must be (x, y, z)")
        object.__setattr__(self, "center", c)
        if not self.gtv_radius > 0:
            raise ValueError("gtv_radius must be positive")
        if self.ctv_margin < 0 or self.ptv_margin < 0:
            raise ValueError("margins must not be negative")

    @classmethod
    def at(cls, phantom, target, gtv_radius=1.5, ctv_margin=0.5, ptv_margin=0.3, offset=(0, 0, 0),
           name=None) -> "tumor_sphere":
        """A tumor centered on an organ's centroid (plus ``offset`` [cm]), e.g.
        ``tumor_sphere.at(am, "brain", 2.0)``."""
        c = organ_centroid(phantom, target) + np.asarray(offset, float)
        return cls(tuple(c), gtv_radius, ctv_margin, ptv_margin, name or f"tumor_{target}")

    @property
    def radii(self) -> dict:
        """Outer radius [cm] of each target volume."""
        g = self.gtv_radius
        return {"GTV": g, "CTV": g + self.ctv_margin, "PTV": g + self.ctv_margin + self.ptv_margin}

    @property
    def volumes(self) -> dict:
        """Nominal volume [cm3] of each target volume."""
        return {k: 4.0 / 3.0 * math.pi * r ** 3 for k, r in self.radii.items()}

    def grid(self, resolution=0.25, max_bins=80):
        """Edges ``(ex, ey, ez)`` of the scoring mesh: a cube around the PTV, one bin of padding.
        The bin size grows if more than ``max_bins`` per axis would be needed."""
        half = self.radii["PTV"] + resolution
        n = int(math.ceil(2 * half / resolution))
        if n > max_bins:
            n = max_bins
            resolution = 2 * half / n
        return tuple(c - n * resolution / 2 + resolution * np.arange(n + 1) for c in self.center)

    def fractions(self, edges, sub: int = 3) -> dict:
        """Fraction of each mesh bin inside each target volume (``sub**3`` points per bin)."""
        ex, ey, ez = (np.asarray(e, float) for e in edges)
        t = (np.arange(sub) + 0.5) / sub
        pts = [(e[:-1, None] + np.diff(e)[:, None] * t[None, :]) - c
               for e, c in zip((ex, ey, ez), self.center)]                   # (n, sub) per axis
        r2 = (pts[0][:, None, None, :, None, None] ** 2 + pts[1][None, :, None, None, :, None] ** 2
              + pts[2][None, None, :, None, None, :] ** 2)
        return {k: (r2 <= r * r).mean(axis=(3, 4, 5)) for k, r in self.radii.items()}
```
### phitskit.neutron_beam.neutron_beam

```python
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
```
### phitskit.bnct_dose.bnct_protocol

```python
@dataclass
class bnct_protocol:
    """Boron uptake and biological weighting of a BNCT treatment.

    The defaults are common values for **BPA** (boronophenylalanine) in head-and-neck and brain
    BNCT (Coderre and Morris, Radiat. Res. 151 (1999) 1): 25 ppm in blood, tumor-to-blood 3.5,
    CBE 1.3 for normal tissue (2.5 skin, 4.9 mucosa) and 3.8 for tumor, RBE 3.2 for the
    nitrogen and fast-neutron (hydrogen) doses and 1.0 for photons. Every value is a field you
    can change, e.g. ``bnct_protocol(blood_ppm=20, tumor_to_blood=4.0, rbe_hydrogen=2.5)``.

    Parameters
    ----------
    blood_ppm : float
        10B concentration in blood [ppm = microgram/g].
    tissue_to_blood : dict
        Tissue-to-blood concentration ratios. Keys: organ ID, organ name (``"skin_head"``), a
        part of the name (``"mucosa"``) or a tissue group (``"brain/CNS"``). Other organs use
        ``default_ratio``.
    cbe : dict
        Compound biological effectiveness of the boron dose, keyed the same way; other organs
        use ``default_cbe``.
    rbe_hydrogen, rbe_nitrogen, rbe_photon : float
        RBE of the hydrogen (and, if counted, ``other``) neutron dose, the nitrogen dose and the photon dose.
        3.2 by default; the PHITS BNCT sample uses 2.5.
    tumor_to_blood, cbe_tumor : float
        Boron ratio and CBE of the tumor (BPA: 3.5 and 3.8).
    """

    name: str = "BPA"
    blood_ppm: float = 25.0
    tissue_to_blood: dict = field(default_factory=lambda: {"skin": 1.5})
    default_ratio: float = 1.0
    cbe: dict = field(default_factory=lambda: {"skin": 2.5, "mucosa": 4.9})
    default_cbe: float = 1.3
    rbe_hydrogen: float = 3.2
    rbe_nitrogen: float = 3.2
    rbe_photon: float = 1.0
    tumor_to_blood: float = 3.5
    cbe_tumor: float = 3.8

    def __post_init__(self):
        if self.blood_ppm < 0:
            raise ValueError("blood_ppm must not be negative")

    def ppm(self, organ) -> float:
        """10B concentration [ppm] of an :class:`phitskit.organ`."""
        return self.blood_ppm * _match(self.tissue_to_blood, organ, self.default_ratio)

    def cbe_for(self, organ) -> float:
        return _match(self.cbe, organ, self.default_cbe)

    @renamed_kwargs(tumour="tumor")
    def factors(self, organ=None, tumor: bool = False) -> dict:
        """Multipliers of each component's absorbed dose (boron per ppm) for one organ, so that
        ``sum(factor * dose)`` is the weighted dose in Gy-Eq. ``organ=None`` uses the defaults."""
        if tumor:
            boron = self.cbe_tumor * self.tumor_to_blood * self.blood_ppm
        elif organ is None:
            boron = self.default_cbe * self.default_ratio * self.blood_ppm
        else:
            boron = self.cbe_for(organ) * self.ppm(organ)
        return {"boron": boron, "nitrogen": self.rbe_nitrogen, "hydrogen": self.rbe_hydrogen,
                "other": self.rbe_hydrogen, "photon": self.rbe_photon}

    def isoe_label(self, tumor: bool = False, organ=None) -> str:
        """The unit of the weighted dose with its weighting factors, as the IAEA (2023, section
        12.6.1) asks them to be reported, e.g. ``"Gy (IsoE; RBE_H = 3.2, RBE_N = 3.2,
        RBE_gamma = 1, CBE = 3.8)"``. ``tumor=True`` gives the tumor CBE, ``organ`` that
        organ's CBE, otherwise the default normal-tissue CBE."""
        cbe = (self.cbe_tumor if tumor else
               self.cbe_for(organ) if organ is not None else self.default_cbe)
        return (f"Gy (IsoE; RBE_H = {self.rbe_hydrogen:g}, RBE_N = {self.rbe_nitrogen:g}, "
                f"RBE_gamma = {self.rbe_photon:g}, CBE = {cbe:g})")

    def describe(self) -> str:
        """The boron uptake model and the weighting factors in a few lines (for reports)."""
        def items(d):
            return ", ".join(f"{k} {v:g}" for k, v in d.items()) or "none"
        return "\n".join([
            f"Boron carrier {self.name}: {self.blood_ppm:g} ppm 10B in blood; tumor-to-blood "
            f"{self.tumor_to_blood:g} ({self.tumor_to_blood * self.blood_ppm:g} ppm); "
            f"tissue-to-blood {self.default_ratio:g} (exceptions: "
            f"{items(self.tissue_to_blood)}).",
            f"CBE: tumor {self.cbe_tumor:g}, normal tissue {self.default_cbe:g} (exceptions: "
            f"{items(self.cbe)}).",
            f"RBE: hydrogen (fast neutrons) {self.rbe_hydrogen:g}, nitrogen "
            f"{self.rbe_nitrogen:g}, photons {self.rbe_photon:g}.",
            "Weighted dose = sum of the absorbed dose components times these factors (fixed "
            "RBE/CBE model), in Gy (IsoE) (also written Gy-Eq).",
        ])
```
### phitskit.bnct_dose.aim_beam

```python
def aim_beam(phantom, target, direction="+x", gap: float = 2.0, radius: float = 2.0,
             chunk: int = 1_000_000, angle=None, tilt=None) -> np.ndarray:
    """Beam port position so that the beam axis passes through ``target`` and the port is
    ``gap`` cm in front of the body surface.

    Parameters
    ----------
    phantom : any phitskit phantom (:func:`phitskit.load_mrcp`, :func:`phitskit.load_voxel`,
        :func:`phitskit.load_ornl`).
    target : organ name, part of a name, tissue group, organ ID(s), a point ``(x, y, z)`` or a
        :class:`tumor_sphere` (its center). An organ target is its volume-weighted centroid.
    direction : beam direction, ``"+x"`` ... ``"-z"`` or a vector.
    gap : air gap [cm] between the port and the skin, measured along the axis.
    radius : the body surface is the most upstream vertex (tetrahedron or voxel corner) of the
        elements whose center lies within ``radius`` cm of the axis.
    angle, tilt : beam angle and tilt in degrees instead of ``direction``
        (:func:`beam_direction`): angle 0 = from the front, 90 = from the phantom's left,
        180 = from the back, 270 = from its right; tilt raises the source towards the head.

    Returns
    -------
    numpy.ndarray
        ``(x, y, z)`` of the center of the beam port [cm], for :func:`simulate_bnct`.

    Raises
    ------
    ValueError
        If the beam axis misses the body. The message gives the target point and the range of
        the phantom's coordinates.
    """
    d = _direction(_resolve_direction(direction, angle, tilt))
    if isinstance(target, tumor_sphere):
        point = np.asarray(target.center, float)
    elif np.ndim(target) == 1 and len(target) == 3 and not isinstance(target, str):
        point = np.asarray(target, float)
    else:
        point = organ_centroid(phantom, target)
    return point + (_skin_t(phantom, point, d, radius, chunk) - gap) * d
```
### phitskit.bnct_dose.beam_direction

```python
def beam_direction(angle: float = 0.0, tilt: float = 0.0) -> np.ndarray:
    """Unit beam direction from a beam angle and a tilt, in degrees.

    All phitskit phantoms (MRCP, ICRP 110 voxel, ORNL) share the ICRP axes: +x towards the
    phantom's left, +y towards its back (posterior) and +z towards the head.

    Parameters
    ----------
    angle : where the beam comes from, around the body's long axis (z), like a gantry angle:
        0 = from the front (anterior, the beam travels along +y), 90 = from the phantom's left
        (travels along -x), 180 = from the back (travels along -y), 270 = from the phantom's
        right (travels along +x). Any value works, e.g. 30 or -45.
    tilt : how far the beam source is raised towards the head, out of the axial plane:
        0 = in the axial plane, 90 = from above the head (vertex, travels along -z), negative
        values come from below.

    Returns
    -------
    numpy.ndarray
        The unit vector ``(u, v, w)`` the beam travels along, for ``direction=`` of
        :func:`simulate_bnct` and :func:`aim_beam` (or give ``angle=``/``tilt=`` there).

    Examples
    --------
    >>> pk.beam_direction(0)        # anterior beam:  [0, 1, 0]
    >>> pk.beam_direction(90)       # left lateral:   [-1, 0, 0]
    >>> pk.beam_direction(45, 20)   # oblique, raised 20 degrees towards the head
    """
    a, t = math.radians(float(angle)), math.radians(float(tilt))
    v = np.array([-math.cos(t) * math.sin(a), math.cos(t) * math.cos(a), -math.sin(t)])
    return np.round(v, 12) + 0.0
```
### phitskit.bnct_dose.beam_angles

```python
def beam_angles(direction) -> tuple[float, float]:
    """``(angle, tilt)`` in degrees of a beam direction (``"+x"`` ... or a vector); the inverse
    of :func:`beam_direction`. The angle is in ``[0, 360)``; a beam along z has angle 0."""
    v = _direction(direction)
    tilt = round(math.degrees(math.asin(max(-1.0, min(1.0, -v[2])))), 9) + 0.0
    if math.hypot(v[0], v[1]) < 1e-12:
        return 0.0, tilt
    angle = round(math.degrees(math.atan2(-v[0], v[1])) % 360.0, 9) % 360.0
    return angle + 0.0, tilt
```
### Beam set-up preview

### phitskit.beam_setup.beam_setup

```python
@renamed_kwargs(tumour="tumor")
def beam_setup(beam=None, phantom=None, position=None, direction="+x", tumor=None,
               gap: float = 2.0, angle=None, tilt=None, target=None, radius=None,
               chunk: int = 1_000_000, warn: bool = True, phits_path=None,
               phantom_dir=None) -> beam_setup_result:
    """Place the beam as :func:`phitskit.simulate_bnct` will, without running PHITS.

    Parameters
    ----------
    beam : what goes to ``simulate_bnct``: a dump (``pk.load_dump(...)``), a BSA model
        (``pk.load_bsa(...)``), a :class:`phitskit.bsa_result`, or just the BSA name
        (``"kansai"``, ``"R-0223"``). It gives the beam radius and the BSA drawn
        behind the port; None draws the beam only.
    phantom : any loaded phitskit phantom: MRCP (ICRP 145 mesh, :func:`phitskit.load_mrcp`),
        ICRP 110 voxel (:func:`phitskit.load_voxel`) or ORNL (:func:`phitskit.load_ornl`).
        ``"AM"`` or ``"AF"`` loads the MRCP phantom (with ``phits_path``/``phantom_dir``).
    position, direction, angle, tilt, tumor, gap : as in :func:`phitskit.simulate_bnct`.
        Without ``position`` the port is aimed at ``tumor`` (or ``target``), ``gap`` cm from
        the skin.
    target : what to aim at when there is no tumor: organ name, tissue group or a point.
    radius : beam radius [cm] (default: the BSA aperture).
    warn : issue a :class:`beam_setup_warning` when the BSA cuts into the body or the port is
        inside it.

    Notes
    -----
    The collision check uses every element of the phantom: all tetrahedron vertices of an
    MRCP, all voxel corners of an ICRP 110 phantom, the voxelized ORNL body. The BSA is its
    envelope cylinder (radius ``bsa.radius``, from its rear face to the beam port).

    Returns
    -------
    beam_setup_result
        ``print(setup)``, ``setup.plot()``, ``setup.plot_3d()``.
    """
    if phantom is None:
        raise ValueError("give the phantom (pk.load_mrcp, pk.load_voxel or pk.load_ornl)")
    if isinstance(phantom, str):
        from .phantom import load_mrcp

        if phantom.upper() not in ("AM", "AF"):
            raise ValueError("phantom as text must be 'AM' or 'AF' (MRCP); load others first")
        phantom = load_mrcp(phantom.upper(), phits_path=phits_path, phantom_dir=phantom_dir)
    if angle is not None or tilt is not None:
        direction = beam_direction(angle or 0.0, tilt or 0.0)
    d = _direction(direction)
    model = _bsa_model(beam)
    rad = _port_radius(beam, model, radius)
    if tumor is not None and not isinstance(tumor, tumor_sphere):
        raise TypeError("tumor must be a tumor_sphere")
    aim = tumor if tumor is not None else target
    point = None
    if aim is not None:
        if isinstance(aim, tumor_sphere):
            point = np.asarray(aim.center, float)
        elif np.ndim(aim) == 1 and len(aim) == 3 and not isinstance(aim, str):
            point = np.asarray(aim, float)
        else:
            point = organ_centroid(phantom, aim)
    if position is None:
        if aim is None:
            raise ValueError("give position=, or a tumor (or target) to aim at")
        position = aim_beam(phantom, aim, d, gap=gap)
    position = np.asarray(position, float)

    # skin entry, far side of the body, and the BSA clearance in one pass over the body
    t_entry, t_far = np.inf, 0.0
    clear = np.inf
    span = None
    if model is not None:
        span = (model.z_rear - model.port_z, max(model.z_front - model.port_z, 0.0))
    # A voxel phantom is scanned by its surface voxels only (the body's extremes and its
    # nearest approach to the BSA lie on its surface), which is many times faster; a set-up
    # within a few voxels of touching the BSA is checked again with every voxel.
    surface = not hasattr(phantom, "mesh")
    for cen, p in (_surface_points(phantom, chunk) if surface
                   else _centers_and_points(phantom, None, chunk)):
        te, tf, cl = _scan(cen, p, position, d, model, span, entry=True)
        t_entry, t_far, clear = min(t_entry, te), max(t_far, tf), min(clear, cl)
    if surface and span is not None and clear < 2.0 * float(np.linalg.norm(phantom.spacing)):
        clear = np.inf
        for cen, p in _centers_and_points(phantom, None, chunk):
            clear = min(clear, _scan(cen, p, position, d, model, span, entry=False)[2])
    depth = None
    if point is not None:
        tp = float((point - position) @ d)
        if np.isfinite(t_entry):
            depth = tp - t_entry
    notes = []
    if point is not None:
        miss = np.linalg.norm((point - position) - ((point - position) @ d) * d)
        if miss > rad:
            notes.append(f"the beam axis passes {miss:.1f} cm from the target")
    in_body = bool(_inside_body(_spec(phantom), position))
    setup = beam_setup_result(phantom, position, d, rad, point, tumor, model, gap, depth,
                      None if span is None else float(clear), in_body,
                      beam_length=max(t_far + 5.0, 20.0), notes=notes)
    if warn and setup.collides:
        warnings.warn(f"at angle {setup.angle:g} deg, tilt {setup.tilt:g} deg the BSA cuts "
                      f"{-setup.clearance:.1f} cm into the body: this set-up is not possible. "
                      "Change the angle or tilt, or increase gap.", beam_setup_warning,
                      stacklevel=3)
    if warn and in_body:
        warnings.warn("the beam port is inside the body; simulate_bnct will refuse it",
                      beam_setup_warning, stacklevel=3)
    return setup
```
### phitskit.beam_setup.beam_setup_result

```python
# --------------------------------------------------------------------------- set-up
@dataclass
class beam_setup_result:
    """Where the beam goes: made by :func:`beam_setup`.

    Attributes
    ----------
    position : center of the beam port [cm], phantom coordinates.
    direction : unit vector the beam travels along.
    angle, tilt : the same direction in degrees (:func:`phitskit.beam_angles`).
    radius : beam (aperture) radius [cm].
    target : the point the beam is aimed at (tumor center or organ centroid), or None.
    tumor : the :class:`phitskit.tumor_sphere`, or None.
    bsa : the BSA model drawn behind the port, or None.
    depth : distance [cm] from the skin to the target along the axis (None without a target).
    clearance : smallest distance [cm] from the BSA envelope cylinder to the body; negative
        when the BSA would cut into the body. None without a BSA.
    port_in_body : True if the port center lies inside the body (simulate_bnct refuses it).
    """

    phantom: object
    position: np.ndarray
    direction: np.ndarray
    radius: float
    target: np.ndarray | None = None
    tumor: tumor_sphere | None = None
    bsa: object = None
    gap: float | None = None
    depth: float | None = None
    clearance: float | None = None
    port_in_body: bool = False
    beam_length: float = 0.0
    notes: list = field(default_factory=list)

    @property
    def angle(self) -> float:
        return beam_angles(self.direction)[0]

    @property
    def tilt(self) -> float:
        return beam_angles(self.direction)[1]

    @property
    def collides(self) -> bool:
        """True if the BSA envelope cylinder cuts into the body."""
        return self.clearance is not None and self.clearance < 0

    def simulate_kwargs(self) -> dict:
        """``position`` and ``direction`` for :func:`phitskit.simulate_bnct`, so the run uses
        exactly this set-up."""
        return {"position": tuple(float(p) for p in self.position),
                "direction": tuple(float(d) for d in self.direction)}

    def __repr__(self):
        p = ", ".join(f"{v:.1f}" for v in self.position)
        d = ", ".join(f"{v:.3f}" for v in self.direction)
        lines = [f"beam_setup_result: angle {self.angle:g} deg, tilt {self.tilt:g} deg "
                 f"(direction {d})",
                 f"  beam port center ({p}) cm, beam radius {self.radius:g} cm"]
        if self.target is not None:
            t = ", ".join(f"{v:.1f}" for v in self.target)
            dist = float(np.linalg.norm(self.target - self.position))
            lines.append(f"  target ({t}) cm, {dist:.1f} cm from the port"
                         + (f", {self.depth:.1f} cm below the skin" if self.depth is not None else ""))
        if self.bsa is not None and self.clearance is not None:
            state = ("CUTS INTO THE BODY by" if self.collides else "clear of the body by")
            lines.append(f"  BSA {getattr(self.bsa, 'name', '')} (envelope r = {self.bsa.radius:g} cm): "
                         f"{state} {abs(self.clearance):.1f} cm")
        if self.port_in_body:
            lines.append("  WARNING: the port is inside the body; increase the gap or move it")
        lines += [f"  note: {n}" for n in self.notes]
        return "\n".join(lines)

    # ---- geometry in 3D
    def _frame(self):
        R = _rotation(self.direction)
        return R[:, 0], R[:, 1], R[:, 2]

    def _cylinder_points(self, t0, t1, r, n=48):
        """Points on the rims of a cylinder about the beam axis, from ``t0`` to ``t1`` cm."""
        e1, e2, d = self._frame()
        phi = np.linspace(0, 2 * np.pi, n, endpoint=False)
        ring = r * (np.outer(np.cos(phi), e1) + np.outer(np.sin(phi), e2))
        return np.vstack([self.position + t0 * d + ring, self.position + t1 * d + ring])

    def _bsa_span(self):
        m = self.bsa
        return m.z_rear - m.port_z, max(m.z_front - m.port_z, 0.0)

    # ---- static figure
    def plot(self, views=("axial", "front", "side"), window: float | None = 35.0, axes=None,
             show_bsa=True, figsize=None, legend=True, title=True, **slice_kw):
        """Static preview: the beam, port, BSA and tumor over the phantom.

        Parameters
        ----------
        views : any of ``"axial"`` (cut through the target, anterior up), ``"coronal"``,
            ``"sagittal"`` (cuts through the target), ``"front"``, ``"back"``, ``"left"``,
            ``"right"`` (outside views of the body) and ``"side"`` (the side the beam comes
            from, left or right).
        window : half-width [cm] of the region shown around the target (or the port), or None
            for the whole phantom and BSA.
        axes : matplotlib axes to draw into, one per view.
        show_bsa : draw the BSA envelope behind the port.
        title : automatic title on each view, one custom title for the figure, or ``False`` for
            none.
        slice_kw : passed to the phantom plot (e.g. ``exclude_groups=[...]``).

        Returns
        -------
        list of matplotlib.axes.Axes
        """
        import matplotlib.pyplot as plt

        from .plotting import _set_title, plot_projection, plot_slice
        from .render import VIEWS

        views = [views] if isinstance(views, str) else list(views)
        if axes is None:
            figsize = figsize or (5.2 * len(views), 6.2)
            _, axes = plt.subplots(1, len(views), figsize=figsize, squeeze=False)
            axes = list(axes[0])
        center = self.target if self.target is not None else self.position
        ph = self.phantom
        out = []
        for view, ax in zip(views, axes):
            v = view
            if v == "side":
                v = "left" if self.direction[0] < 0 else "right"
            if v in ("axial", "coronal", "sagittal"):
                normal = {"axial": "z", "coronal": "y", "sagittal": "x"}[v]
                k = "xyz".index(normal)
                plot_slice(ph, normal, float(center[k]), ax=ax, legend=False, title=False,
                           **slice_kw)
                ia, ib = [i for i in range(3) if i != k]
                proj = (lambda P, ia=ia, ib=ib: np.atleast_2d(P)[:, [ia, ib]])
                cut = (k, float(center[k]), ia, ib, 1)
                name = f"{v} cut, {normal} = {center[k]:.1f} cm"
            else:
                plot_projection(ph, v, ax=ax, legend=False, title=False, **slice_kw)
                ua, usgn, va, kn, _ = VIEWS[v]
                proj = (lambda P, ua=ua, usgn=usgn, va=va:
                        np.column_stack([usgn * np.atleast_2d(P)[:, ua], np.atleast_2d(P)[:, va]]))
                cut = (kn, float(center[kn]), ua, va, usgn)   # BSA: plane through the target
                name = f"{v} view"
            self._draw(ax, proj, show_bsa, cut)
            if window is not None:
                c = proj(center)[0]
                flip = ax.yaxis_inverted()
                ax.set_xlim(c[0] - window, c[0] + window)
                ax.set_ylim((c[1] + window, c[1] - window) if flip else (c[1] - window, c[1] + window))
            else:
                ax.autoscale()
            _set_title(ax, title is True, f"{name}\nangle {self.angle:g}°, tilt {self.tilt:g}°",
                       fontsize=10)
            if self.collides:
                ax.text(0.5, 0.02, f"BSA cuts {-self.clearance:.1f} cm into the body",
                        transform=ax.transAxes, ha="center", va="bottom", color="white",
                        fontsize=9, fontweight="bold", zorder=10,
                        bbox=dict(boxstyle="round", fc=_BEAM, ec="none"))
            out.append(ax)
        if isinstance(title, str) and out:
            out[0].figure.suptitle(title)
        if legend and out:
            hs, ls = out[0].get_legend_handles_labels()
            out[0].figure.legend(hs, ls, loc="lower center", ncol=len(hs), fontsize=9,
                                 frameon=False, bbox_to_anchor=(0.5, -0.04))
        return out

    def _draw(self, ax, proj, show_bsa, cut):
        from matplotlib.patches import Circle, Polygon
        from scipy.spatial import ConvexHull

        def hull(P):
            q = proj(P)
            try:
                return q[ConvexHull(q).vertices]
            except Exception:                                    # degenerate projection
                return q

        d = self.direction
        if show_bsa and self.bsa is not None:
            t0, t1 = self._bsa_span()
            h = hull(self._cylinder_points(t0, t1, self.bsa.radius))
            # the BSA where the plane through the target (parallel to the view) crosses it;
            # a projection of the whole assembly would cover the body and mislead
            if cut is not None:
                from matplotlib.lines import Line2D

                k, val, ia, ib, sgn = cut
                (a0, b0), (a1, b1) = h.min(0), h.max(0)
                pad = 1.0
                A, B = np.meshgrid(np.linspace(a0 - pad, a1 + pad, 600),
                                   np.linspace(b0 - pad, b1 + pad, 600))
                P = np.zeros(A.shape + (3,))
                P[..., ia], P[..., ib], P[..., k] = sgn * A, B, val
                q = P - self.position
                t = q @ d
                rho = np.linalg.norm(q - t[..., None] * d, axis=-1)
                inside = ((t >= t0) & (t <= t1) & (rho <= self.bsa.radius)).astype(float)
                if inside.any():
                    ax.contourf(A, B, inside, levels=[0.5, 1.5], colors=[_BSA], alpha=0.12,
                                zorder=2.5)
                    ax.contour(A, B, inside, levels=[0.5], colors="#2C3E50", linewidths=1.4,
                               linestyles="-.", zorder=2.6)
                ax.add_line(Line2D([], [], color="#2C3E50", lw=1.4, ls="-.",
                                   label="BSA (in the plane of the target)"))
        ax.add_patch(Polygon(hull(self._cylinder_points(0.0, self.beam_length, self.radius)),
                             closed=True, fc=_BEAM, ec="none", alpha=0.25, zorder=3,
                             label="beam"))
        port = hull(self._cylinder_points(0.0, 0.0, self.radius, n=64)[:64])
        ax.add_patch(Polygon(port, closed=True, fill=False, ec=_BEAM, lw=2.2, zorder=4,
                             label="beam port"))
        a = proj(np.vstack([self.position, self.position + self.beam_length * d]))
        ax.plot(a[:, 0], a[:, 1], color=_BEAM, lw=1.2, ls="--", zorder=4, label="beam axis")
        tip = proj(self.position + min(12.0, 0.5 * self.beam_length) * d)[0]
        base = proj(self.position)[0]
        if np.hypot(*(tip - base)) > 1.0:
            ax.annotate("", xy=tip, xytext=base,
                        arrowprops=dict(arrowstyle="-|>,head_length=0.8,head_width=0.4", color=_BEAM,
                                        lw=2.5), zorder=5)
        if self.tumor is not None:
            c = proj(np.asarray(self.tumor.center, float))[0]
            for name in ("PTV", "CTV", "GTV"):
                r = self.tumor.radii[name]
                ax.add_patch(Circle(c, r, fill=False, ec=_TUMOR[name], lw=1.6, zorder=4,
                                    label=name))
        elif self.target is not None:
            c = proj(self.target)[0]
            ax.plot(*c, marker="+", ms=14, mew=2, color=_BEAM, label="target")

    # ---- interactive figure
    def plot_3d(self, show_bsa=True, cutaway=90.0, opacity=0.3, bsa_opacity=0.6,
                include=None, exclude=None, include_groups=None, exclude_groups=None,
                resolution=None, height=750, width=None, title=True):
        """Interactive 3D preview (Plotly): the phantom with a see-through skin, the tumor,
        the beam and the real BSA layers at the beam port. Rotate with the mouse, zoom with
        the wheel, click a legend entry to hide it.

        Parameters
        ----------
        show_bsa : draw the BSA (with a ``cutaway`` wedge removed to show its layers).
        opacity : opacity of the body (default 0.3, so that the tumor shows), or
            ``{group_or_organ_name: opacity}``, e.g. ``{"skin": 0.1, "brain": 0.6}``.
        bsa_opacity : opacity of the BSA layers.
        include, exclude, include_groups, exclude_groups, resolution :
            tissue selection and detail, as in :func:`phitskit.plot_3d`.
        title : automatic title, a custom title, or ``False`` for none.

        Returns
        -------
        plotly.graph_objects.Figure
        """
        import plotly.graph_objects as go

        from .interactive import bsa_meshes, plot_3d

        fig = plot_3d(self.phantom, include=include, exclude=exclude,
                      include_groups=include_groups, exclude_groups=exclude_groups,
                      opacity=opacity, resolution=resolution, height=height, width=width,
                      title=False)
        e1, e2, d = self._frame()
        R = np.column_stack([e1, e2, d])
        if show_bsa and self.bsa is not None:
            for m in bsa_meshes(self.bsa, cutaway=cutaway):
                v = m["verts"].astype(float) - np.array([0.0, 0.0, self.bsa.port_z])
                w = self.position + v @ R.T
                f = m["faces"]
                fig.add_trace(go.Mesh3d(
                    x=w[:, 0], y=w[:, 1], z=w[:, 2], i=f[:, 0], j=f[:, 1], k=f[:, 2],
                    color=m["color"], opacity=bsa_opacity, name=f"BSA: {m['label']}",
                    showlegend=True, flatshading=True,
                    hovertemplate=f"BSA: {m['label']}<extra></extra>"))
        # beam: translucent cylinder from the port to the far side, and its axis
        n = 48
        P = self._cylinder_points(0.0, self.beam_length, self.radius, n)
        k = np.arange(n)
        f = np.vstack([np.column_stack([k, (k + 1) % n, n + k]),
                       np.column_stack([(k + 1) % n, n + (k + 1) % n, n + k])])
        fig.add_trace(go.Mesh3d(x=P[:, 0], y=P[:, 1], z=P[:, 2], i=f[:, 0], j=f[:, 1],
                                k=f[:, 2], color=_BEAM, opacity=0.25, name="beam",
                                hovertemplate="beam<extra></extra>"))
        a = np.vstack([self.position, self.position + self.beam_length * d])
        fig.add_trace(go.Scatter3d(x=a[:, 0], y=a[:, 1], z=a[:, 2], mode="lines",
                                   line=dict(color=_BEAM, width=5, dash="dash"),
                                   name="beam axis", hoverinfo="skip"))
        ring = np.vstack([P[:n], P[:1]])
        fig.add_trace(go.Scatter3d(
            x=ring[:, 0], y=ring[:, 1], z=ring[:, 2], mode="lines",
            line=dict(color=_BEAM, width=6), name="beam port",
            hovertemplate=(f"beam port ({self.position[0]:.1f}, {self.position[1]:.1f}, "
                           f"{self.position[2]:.1f}) cm, r = {self.radius:g} cm<extra></extra>")))
        tip = self.position + min(15.0, 0.5 * self.beam_length) * d
        fig.add_trace(go.Cone(x=[tip[0]], y=[tip[1]], z=[tip[2]], u=[d[0]], v=[d[1]], w=[d[2]],
                              sizemode="absolute", sizeref=4.0, anchor="tip", showscale=False,
                              colorscale=[[0, _BEAM], [1, _BEAM]], name="direction",
                              hoverinfo="skip"))
        if self.tumor is not None:
            u, v = np.mgrid[0:2 * np.pi:28j, 0:np.pi:15j]
            sph = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1)
            c = np.asarray(self.tumor.center, float)
            for name, o in (("GTV", 0.9), ("CTV", 0.35), ("PTV", 0.2)):
                r = self.tumor.radii[name]
                s = c + r * sph
                fig.add_trace(go.Surface(
                    x=s[..., 0], y=s[..., 1], z=s[..., 2], opacity=o, showscale=False,
                    colorscale=[[0, _TUMOR[name]], [1, _TUMOR[name]]], name=name,
                    showlegend=True, hovertemplate=f"{name}, r = {r:g} cm<extra></extra>"))
        elif self.target is not None:
            t = self.target
            fig.add_trace(go.Scatter3d(x=[t[0]], y=[t[1]], z=[t[2]], mode="markers",
                                       marker=dict(size=6, color=_BEAM, symbol="cross"),
                                       name="target"))
        side = np.cross(d, [0.0, 0.0, 1.0])
        side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-6 else np.array([0, -1.0, 0])
        if side[1] > 0:                                   # look from the front half
            side = -side
        eye = 1.9 * side + 0.15 * d + np.array([0.0, 0.0, 0.5])
        fig.update_layout(scene_camera=dict(eye=dict(x=eye[0], y=eye[1], z=eye[2]),
                                            up=dict(x=0, y=0, z=1)))
        if title:
            fig.update_layout(
                title=title if isinstance(title, str) else
                (f"Beam set-up: angle {self.angle:g}°, tilt {self.tilt:g}° "
                 "(drag to rotate, scroll to zoom)"),
                margin=dict(t=40))
        return fig
```
### phitskit.beam_setup.plot_beam_setup

```python
def plot_beam_setup(beam=None, phantom=None, views=("axial", "front", "side"), window=35.0,
                    **kw):
    """:func:`beam_setup` and :meth:`beam_setup_result.plot` in one call; returns the
    :class:`beam_setup_result` (its axes are ``setup.axes``)."""
    plot_kw = {k: kw.pop(k) for k in ("axes", "show_bsa", "figsize", "legend", "title") if k in kw}
    s = beam_setup(beam, phantom, **kw)
    s.axes = s.plot(views=views, window=window, **plot_kw)
    return s
```
### phitskit.beam_setup.plot_beam_setup_3d

```python
def plot_beam_setup_3d(beam=None, phantom=None, **kw):
    """:func:`beam_setup` and :meth:`beam_setup_result.plot_3d` in one call; returns the Plotly
    figure."""
    names = ("show_bsa", "cutaway", "opacity", "bsa_opacity", "include", "exclude",
             "include_groups", "exclude_groups", "resolution", "height", "width", "title")
    plot_kw = {k: kw.pop(k) for k in names if k in kw}
    return beam_setup(beam, phantom, **kw).plot_3d(**plot_kw)
```
### phitskit.bnct_dose.organ_centroid

```python
def organ_centroid(phantom, target) -> np.ndarray:
    """Volume-weighted centroid [cm] of an organ, tissue group or list of organ IDs, in any
    phantom (MRCP, ICRP 110 voxel or ORNL)."""
    ids = _organ_ids(phantom, target)
    tot, acc = 0.0, np.zeros(3)
    for cen, p in _centers_and_points(phantom, ids):
        if p.shape[1] == 4:
            a, b, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]
            vol = np.abs(np.einsum("ij,ij->i", a, np.cross(b, c))) / 6.0
        else:
            vol = np.ones(len(cen))
        tot += vol.sum()
        acc += (cen * vol[:, None]).sum(0)
    if tot <= 0:
        raise ValueError(f"{target!r} has no volume in this phantom")
    return acc / tot
```
### phitskit.bnct_dose.simulate_bnct_mrcp

```python
def simulate_bnct_mrcp(beam, sex="AM", position=None, direction="+y", histories: int | None = None,
                       batches: int | None = None, phantom=None, phits_path=None, phantom_dir=None,
                       **kw) -> bnct_dose_result:
    """:func:`simulate_bnct` on an MRCP phantom given by ``sex`` (``"AM"`` or ``"AF"``). The mesh
    need not be loaded beforehand (it is then read once to cut the beam path out of the mesh
    container); with ``phantom`` its exact bounding box is used and the beam can be aimed at a
    tumor. Other keywords as :func:`simulate_bnct`, such as ``angle`` and
    ``tilt``."""
    sp = _spec(phantom, sex, phits_path, phantom_dir)
    return simulate_bnct(beam, phantom, position, direction, histories=histories, batches=batches,
                         phits_path=phits_path, _spec_obj=sp, **kw)
```
### phitskit.bnct_dose.BNCT_COMPONENTS

```python
# component -> (particle, mother lines or None, label)
BNCT_COMPONENTS = {
    "boron": ("neutron", ["1", "B"], "boron, 10B(n,α)7Li"),
    "nitrogen": ("neutron", ["1", "N"], "nitrogen, 14N(n,p)14C"),
    "hydrogen": ("neutron", ["1", "H"], "hydrogen, recoil protons"),
    "other": ("neutron", ["-3", "B N H"], "other nuclei (O, C, ...)"),
    "photon": ("photon", None, "photons"),
}
```
### Building blocks

### phitskit.bnct_dose.write_bnct_input

```python
@renamed_kwargs(tumour="tumor", tumour_resolution="tumor_resolution")
def write_bnct_input(path, source: str, phantom, maxcas=100000, maxbch=10, boron_ref_ppm=1.0,
                     position=(0.0, 0.0, 0.0), direction="+z", map_plane="auto",
                     map_resolution=0.5, map_thickness=2.0, tumor=None, tumor_resolution=0.25,
                     title=None, organ_mesh_edges=None, _spec_obj=None, loading=None) -> Path:
    """Write a PHITS input for BNCT doses in any phitskit phantom.

    Parameters
    ----------
    path : the ``.inp`` file. A boron-loaded copy of the phantom materials is written next to it
        (``<label>_B10.material``) and every tally is named ``<stem>_<component>_...``.
    source : ``[Source]`` lines (:func:`bnct_source`).
    phantom : a loaded MRCP (:func:`phitskit.load_mrcp`), ICRP 110 voxel
        (:func:`phitskit.load_voxel`) or ORNL (:func:`phitskit.load_ornl`) phantom.
    maxcas, maxbch : histories per batch and batches (for a dump source, the dump's own).
    boron_ref_ppm : 10B added to every organ material given by mass fractions [ppm]; results
        are per ppm.
    position, direction : beam port center and direction; they place the dose map through the
        beam axis.
    map_plane : ``"auto"`` (the plane holding the beam axis and the body axis), ``"xz"``,
        ``"yz"``, ``"xy"`` or ``None`` (no map).
    map_resolution, map_thickness : map bin size and slab thickness [cm].
    tumor : :class:`tumor_sphere`, optional. Adds a fine dose mesh around its PTV.
    tumor_resolution : bin size [cm] of that mesh (at most 80 bins per axis).
    organ_mesh_edges : ``(ex, ey, ez)`` bin edges of the organ dose mesh
        (:func:`phitskit.organ_mesh_grid`), for organ peak doses and DVHs; None = no mesh.
    loading : :class:`phitskit.boron.boron_loading`, optional. Real 10B concentrations per organ
        and in the GTV, instead of ``boron_ref_ppm`` everywhere.

    Notes
    -----
    Tallies (``unit = 0``, Gy per source), for each component of :data:`BNCT_COMPONENTS`:

    * ``<stem>_<component>_reg.out``: mean absorbed dose of every organ (``mesh = reg``),
    * ``<stem>_<component>_map.out``: the dose map (``map_plane``),
    * ``<stem>_<component>_tumor.out``: the dose mesh around the tumor (``tumor``),
    * ``<stem>_<component>_organs.out``: the organ dose mesh (``organ_mesh_edges``).

    Physics: ``negs = -1`` (kerma approximation, no electron transport), ``e-mode = 0``.
    """
    from .phits_io import write_ornl_input, write_mrcp_input, write_voxel_input

    sp = _spec_obj or _spec(phantom)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stem = path.stem
    lo, hi = sp.bounds[0] - 0.1, sp.bounds[1] + 0.1
    if loading is not None:
        mat_text = loading.material_text
    else:
        mat_text, _ = _add_boron(sp.material_text(), boron_ref_ppm)
    mat_name = f"{sp.label}_B10.material"
    (path.parent / mat_name).write_text(mat_text)
    plane = _map_plane(direction, map_plane)
    edges = tumor.grid(tumor_resolution) if tumor is not None else None
    regions = "all" if sp.kind == "mrcp" else sorted(sp.organs)
    if loading is not None and regions != "all":
        regions = regions + [c for c, _, _ in loading.tumor_cells]
    tallies = _bnct_tallies(stem, regions, plane, lo, hi, position, map_resolution, map_thickness,
                            edges, organ_mesh_edges)
    params = {"negs": -1, "e-mode": 0}
    title = f"{title or f'BNCT organ doses in {sp.label}'} {_TITLE_TAG}"
    kw = dict(mode="dose", source=source, maxcas=int(maxcas), maxbch=int(maxbch), title=title,
              material=f"infl:{{{mat_name}}}", parameters=params, tallies=tallies)
    if sp.kind == "mrcp":
        mesh = sp.phantom
        if mesh is None:              # simulate_bnct_mrcp without phantom: the cut needs the mesh
            from .phantom import load_mrcp
            mesh = load_mrcp(sp.name, phantom_dir=sp.files["cell"].parent, verbose=False)
        return write_mrcp_input(path, sp.name, sp.phantom, phantom_dir=sp.files["cell"].parent,
                                beam_cut=_mrcp_beam_cut(mesh, position, direction),
                                loading=loading, **kw)
    if sp.kind == "voxel":
        return write_voxel_input(path, sp.name, voxel_dir=sp.files["inp"].parent, **kw)
    return write_ornl_input(path, file=sp.files["inp"], loading=loading, **kw)
```
### phitskit.bnct_dose.write_bnct_mrcp_input

```python
@renamed_kwargs(tumour="tumor", tumour_resolution="tumor_resolution")
def write_bnct_mrcp_input(path, source: str, sex="AM", phantom=None, phits_path=None,
                          phantom_dir=None, maxcas=100000, maxbch=10, boron_ref_ppm=1.0,
                          position=(0.0, 0.0, 0.0), direction="+z", map_plane="auto",
                          map_resolution=0.5, map_thickness=2.0, tumor=None,
                          tumor_resolution=0.25, title=None) -> Path:
    """:func:`write_bnct_input` for an MRCP phantom given by ``sex`` (the mesh need not be
    loaded; with ``phantom`` its exact bounding box is used)."""
    sp = _spec(phantom, sex, phits_path, phantom_dir)
    return write_bnct_input(path, source, phantom, maxcas, maxbch, boron_ref_ppm, position,
                            direction, map_plane, map_resolution, map_thickness, tumor,
                            tumor_resolution, title, _spec_obj=sp)
```
### phitskit.bnct_dose.bnct_source

```python
def bnct_source(beam, position, direction="+z", folder=".", radius=None, dump_file=None,
                reproducible: bool = True) -> str:
    """``[Source]`` lines for :func:`write_bnct_mrcp_input` from a dump or a BSA result.

    A dump is written as PHITS dump files ``<folder>/source.out`` and ``source_dmp.out``, or at
    ``dump_file`` (``<dump_file>.out`` and ``<dump_file>_dmp.out``), where files that already
    hold this very dump are reused. ``reproducible=False`` lets OpenMP threads read the dump in
    turn (``idmpomp = 1``, see :meth:`phitskit.beam_dump.source`).
    """
    kind = _kind(beam)
    if kind == "dump":
        beam = _load_dump(beam)
        from .dump import beam_dump

        if dump_file is not None and isinstance(beam, beam_dump):
            return beam.source(dump_file, position=tuple(position), direction=direction,
                               reuse=True, reproducible=reproducible)
        return beam.source(Path(folder) / "source", position=tuple(position), direction=direction)
    if kind == "spectrum":
        return spectrum_source(beam, position, direction, radius)
    raise TypeError("run the BSA first (phitskit.simulate_bsa) or use simulate_bnct_mrcp")
```
### phitskit.bnct_dose.spectrum_source

```python
# --------------------------------------------------------------------------- sources
def spectrum_source(result, position, direction="+z", radius=None) -> str:
    """``[Source]`` lines of a parallel disc beam with the port spectra of a BSA run.

    ``result`` is a :class:`phitskit.bsa_result`. The disc has the aperture radius of the BSA
    (or ``radius`` cm), its center at ``position``, and the beam travels along ``direction``.
    Neutrons and photons are two weighted sub-sources; ``totfact`` is the number of particles
    per source proton crossing the aperture (fluence x area), so every tally is per proton.
    """
    if hasattr(result, "source_lines") and callable(result.source_lines):   # neutron_beam
        if radius is not None and float(radius) != float(result.port_radius):
            raise ValueError("set the radius on the neutron_beam itself, not with radius=")
        return "\n".join(result.source_lines(_trcl(position, direction)))
    if radius is None:
        bsa = getattr(result, "bsa", None)
        if bsa is None:
            raise ValueError("give radius= (the result does not know its BSA)")
        radius = (bsa if hasattr(bsa, "port_radius") else bsa.model()).port_radius
    area = math.pi * radius * radius
    subs = [("neutron", np.asarray(result.neutron, float))]
    if getattr(result, "photon", None) is not None:
        subs.append(("photon", np.asarray(result.photon, float)))
    subs = [(p, np.clip(v, 0, None)) for p, v in subs if np.sum(v) > 0]
    if not subs:
        raise ValueError("the spectra are empty")
    n = {p: float(v.sum()) * area for p, v in subs}
    tr = _trcl(position, direction)
    L = [f"  totfact = {sum(n.values()):.6e}     $ particles per source proton through the aperture"]
    for part, v in subs:
        L += [f" <source> = {n[part]:.6e}",
              "   s-type =   1                $ parallel disc beam (from the BSA port spectrum)",
              f"     proj =  {part}",
              f"       r0 =  {radius:.5f}",
              "       x0 =  0.0", "       y0 =  0.0", "       z0 =  0.0", "       z1 =  0.0",
              "      dir =   1.0",
              f"     trcl =  {tr}",
              "   e-type =   1",
              f"       ne =  {-len(v)}              $ flat per lethargy in each bin"]
        L += [f"        {a:.6e}  {w:.6e}" for a, w in zip(result.e_lo, v)]
        L.append(f"        {float(result.e_hi[-1]):.6e}")
    return "\n".join(L)
```
### phitskit.bnct_dose.read_bnct_doses

```python
def read_bnct_doses(folder, stem="run", ref_ppm=1.0):
    """``(organ, maps, tumor)`` from a finished run: ``organ[component] = {organ_id: (Gy,
    rel_err)}`` per source (boron per ppm of 10B), ``maps[component] = phitskit.tally_map`` and
    ``tumor[component] = (values[ix, iy, iz], rel_err)`` when present."""
    from .phits_io import read_tdeposit_reg
    from .tally import read_tally

    folder = Path(folder)
    organ, maps, tum = {}, {}, {}
    for comp in BNCT_COMPONENTS:
        f = folder / f"{stem}_{comp}_reg.out"
        if not f.exists():
            raise FileNotFoundError(f"{f}: tally file not found (did PHITS run and finish?)")
        k = 1.0 / ref_ppm if comp == "boron" else 1.0
        organ[comp] = {r: (v * k, e) for r, (v, e) in read_tdeposit_reg(f).items()}
        m = folder / f"{stem}_{comp}_map.out"
        if m.exists():
            t = read_tally(m)
            if t.maps:
                mp = t.maps[0]
                mp.values = mp.values * k
                maps[comp] = mp
        tf = folder / f"{stem}_{comp}_tumor.out"
        if not tf.exists():                  # runs made by phitskit <= 0.11.0
            tf = folder / f"{stem}_{comp}_tumour.out"
        if tf.exists():
            v, e = _stack_pages(read_tally(tf))
            tum[comp] = (v * k, e)
    return organ, maps, tum
```
### phitskit.boron.boron_loading

```python
@dataclass
class boron_loading:
    """The 10B concentrations of a run and the geometry changes that carry them.

    ``ppm[organ_id]`` and ``tumor_ppm`` are the concentrations in the materials; ``tumor_cells``
    lists ``(cell, host organ, volume [cm3])`` of the parts of the GTV. Make it with
    :meth:`build`.
    """

    ppm: dict
    default_ppm: float
    tumor_ppm: float = 0.0
    tumor: object = None
    tumor_cells: list = field(default_factory=list)
    volumes: dict = field(default_factory=dict)          # organ volume PHITS divides by [cm3]
    material_text: str = ""
    surface_lines: list = field(default_factory=list)
    volume_lines: list = field(default_factory=list)
    phantom: object = field(default=None, repr=False)
    _cell_mat: dict = field(default_factory=dict, repr=False)
    _tumor_mat: dict = field(default_factory=dict, repr=False)
    _surface: int = 0
    _kind: str = ""

    # ---- set-up
    @classmethod
    def build(cls, sp, protocol, tumor=None) -> "boron_loading":
        """Concentrations of ``protocol`` in the phantom ``sp`` (a ``_Spec``), with the tumor
        concentration in the GTV of ``tumor``."""
        if sp.kind == "voxel":
            raise NotImplementedError(
                "boron_method='explicit' supports the ORNL and MRCP phantoms; use "
                "boron_method='scaled' for the ICRP 110 voxel phantoms")
        ppm = {i: max(float(protocol.ppm(o)), MIN_PPM) for i, o in sp.organs.items()}
        out = cls(ppm=ppm, tumor=tumor, _kind=sp.kind, phantom=sp.phantom,
                  default_ppm=max(protocol.blood_ppm * protocol.default_ratio, MIN_PPM))
        if tumor is not None:
            out.tumor_ppm = max(float(protocol.blood_ppm * protocol.tumor_to_blood), MIN_PPM)
        if sp.kind == "ornl":
            out._build_ornl(sp)
        else:
            out._build_mrcp(sp)
        return out

    def _build_ornl(self, sp):
        from .csg import parse_csg_input

        info = parse_csg_input(sp.files["inp"])
        model = info["model"]
        organ_mat = {i: model.cells[i].material for i in sp.organs}
        self.volumes = {i: float(v) for i, v in info["volumes"].items()}
        hosts = []
        if self.tumor is not None:
            self._surface = _free(set(model.surfaces), 7001)
            pts, dv = _sphere_points(self.tumor.center, self.tumor.gtv_radius)
            inside = model.evaluate(*pts.T, cells=sorted(sp.organs))
            for i in sorted(sp.organs):
                n = int(inside[i].sum())
                if n:
                    cell = 7000 + i
                    self.tumor_cells.append((cell, i, n * dv))
                    hosts.append(i)
            if not hosts:
                raise ValueError("the GTV lies outside the body: no tissue to load with boron")
            self._sphere_surface()
            self.volume_lines = [f" {c}   {v:.6g}" for c, _, v in self.tumor_cells]
        self._materials(sp.material_text(), organ_mat, hosts)
        self._model = model

    def _build_mrcp(self, sp):
        from .organs import read_cell_file

        cells = read_cell_file(sp.files["cell"])["cells"]
        organ_mat = {u: cells[u]["mat"] for u in sp.organs}
        self.volumes = {u: c["volume"] for u, c in cells.items() if c["volume"]}
        self._cell_no = {cells[u]["cell"]: u for u in sp.organs}
        hosts = []
        if self.tumor is not None:
            if sp.phantom is None:
                raise ValueError("boron_method='explicit' with a tumor needs the loaded MRCP "
                                 "phantom (phantom=pk.load_mrcp(...))")
            self._surface = 7001
            host, part = self._mrcp_host(sp.phantom)
            if part < 0.95:
                warnings.warn(f"only {100 * part:.0f} % of the GTV lies in "
                              f"{sp.organs[host].name}; in an MRCP phantom the whole GTV gets "
                              "the tissue of that organ", stacklevel=5)
            r = self.tumor.gtv_radius
            vol = 4.0 / 3.0 * math.pi * r ** 3
            self.tumor_cells = [(_MRCP_TUMOR_CELL, host, vol)]
            self._density = cells[host]["density"]
            hosts = [host]
            self._sphere_surface()
        self._materials(sp.material_text(), organ_mat, hosts)

    def _mrcp_host(self, phantom):
        """The organ with the largest part of the GTV, and that part."""
        c, r = np.asarray(self.tumor.center, float), self.tumor.gtv_radius
        edges = tuple(np.array([v - r, v + r]) for v in c)
        m = phantom.mesh
        nodes = np.asarray(m.nodes, float)[:, -3:]
        t = (np.arange(13) + 0.5) / 13 * 2 - 1
        p = np.stack([g.ravel() for g in np.meshgrid(t, t, t, indexing="ij")], axis=1)
        p = p[(p ** 2).sum(1) <= 1] * r + c
        tag = np.full(len(p), -1, np.int64)
        for s in range(0, len(m.tets), 1_000_000):
            v = nodes[m.tets[s:s + 1_000_000]]
            near = np.all((v.max(1) >= [e[0] for e in edges])
                          & (v.min(1) <= [e[1] for e in edges]), axis=1)
            for q, g in zip(v[near], np.asarray(m.tags[s:s + 1_000_000])[near]):
                T = (q[1:] - q[0]).T
                if abs(np.linalg.det(T)) < 1e-14:
                    continue
                lam = np.linalg.solve(T, (p - q[0]).T)
                tag[(lam >= -1e-9).all(0) & (lam.sum(0) <= 1 + 1e-9)] = int(g)
        ids, n = np.unique(tag[tag >= 0], return_counts=True)
        if not len(ids):
            raise ValueError("the GTV lies outside the body: no tissue to load with boron")
        k = int(np.argmax(n))
        return int(ids[k]), float(n[k] / len(p))

    def _sphere_surface(self):
        x, y, z = self.tumor.center
        self.surface_lines = [f"{self._surface}    s  {x:.6f} {y:.6f} {z:.6f} "
                              f"{self.tumor.gtv_radius:.6f}   $ GTV (phitskit)"]

    def _materials(self, text, organ_mat, hosts):
        """Give every material its concentration; organs that share a material but not the
        concentration, and the tumor tissues, get copies of it."""
        from .bnct_dose import _material_blocks

        blocks = {num: (head, block, mass) for num, head, block, mass in _material_blocks(text)
                  if num is not None}
        bad = sorted({organ_mat[i] for i in organ_mat if not blocks[organ_mat[i]][2]})
        if bad:
            raise ValueError(f"materials {bad} are not given by mass fractions: cannot add 10B")
        first, copies, new = {}, {}, max(blocks) + 1
        for i in sorted(organ_mat):
            m, c = organ_mat[i], self.ppm[i]
            if first.setdefault(m, c) == c:
                self._cell_mat[i] = m
                continue
            if (m, c) not in copies:
                copies[m, c] = new
                new += 1
            self._cell_mat[i] = copies[m, c]
        tumor = {}
        for h in hosts:
            m = organ_mat[h]
            if m not in tumor:
                tumor[m] = new
                new += 1
            self._tumor_mat[h] = tumor[m]
        from .bnct_dose import _add_boron

        out, _ = _add_boron(text, lambda n: first.get(n, self.default_ppm))
        extra = []
        for (m, c), n in [*copies.items(), *(((m, self.tumor_ppm), n) for m, n in tumor.items())]:
            head, block, _ = blocks[m]
            body = "\n".join([f"mat[{n}] " + block[0][head:], *block[1:]])
            extra.append(_add_boron(body, c)[0])
        self.material_text = out + "".join(extra)

    # ---- geometry
    def cells(self, text: str) -> str:
        """The ``[Cell]`` text of the phantom with the boron-loaded materials and the GTV."""
        return self._ornl_cells() if self._kind == "ornl" else self._mrcp_cells(text)

    def _ornl_cells(self):
        # a part of the GTV is cut out of its host cell c and becomes the cell T(c); a cell that
        # excludes c by its number (#c) must then exclude T(c) as well
        tum = {h: t for t, h, _ in self.tumor_cells}
        L = []
        for n, c in self._model.cells.items():
            expr = re.sub(r"#\s*(\d+)", lambda m: f"#{m.group(1)}" + (
                f" #{tum[int(m.group(1))]}" if int(m.group(1)) in tum else ""), c.expr)
            mat, dens = self._cell_mat.get(n, c.material), c.density
            if n == 1 and dens == 1.87:                       # see _ornl_source_cell_to_air
                mat, dens = 2, 0.00129
            head = f"{n}  {mat}" + (f" -{dens:g}" if dens is not None else "")
            if n not in tum:
                L.append(_card(head, expr, c.comment))
                continue
            L.append(_card(head, f"({expr}) {self._surface}", c.comment))
            L.append(_card(f"{tum[n]}  {self._tumor_mat[n]} -{dens:g}",
                           f"({expr}) -{self._surface}", f"GTV in cell {n}"))
        return "\n".join(L)

    def _mrcp_cells(self, text):
        out, cut = [], 0
        for l in text.splitlines():
            m = re.match(r"^(\s*)(\d+)(\s+)(\d+)(\s+-[0-9.Ee+-]+\s.*\bu\s*=.*)$", l, re.I)
            if m and int(m.group(2)) in self._cell_no:
                mat = self._cell_mat[self._cell_no[int(m.group(2))]]
                l = f"{m.group(1)}{m.group(2)}{m.group(3)}{mat}{m.group(5)}"
            elif self.tumor_cells and re.match(r"^\s*0*2\s+0\s+-10\s", l):
                l = re.sub(r"-10(?=\s)", f"-10 {self._surface}", l, count=1)
                cut += 1
            elif self.tumor_cells and re.search(r"#\s*0*2\b", l):
                l = re.sub(r"#\s*0*2\b", f"#2 #{_MRCP_TUMOR_CELL}", l, count=1)
            out.append(l)
        if self.tumor_cells:
            if cut != 1:
                raise RuntimeError("could not find the MRCP container cell (2) to cut the GTV")
            cell, host, vol = self.tumor_cells[0]
            out.append(f"{cell}  {self._tumor_mat[host]}  -{self._density:g}  -{self._surface}  "
                       f"VOL={vol:.6f}   $ GTV")
        return "\n".join(out)

    # ---- tallies: boron dose per ppm at the local concentration
    def organ_doses(self, raw: dict) -> tuple[dict, dict]:
        """``(organ, tumor)`` from the region tallies ``raw[component][cell] = (Gy, rel_err)``.
        The parts of the GTV are put back into their host organ, so an organ means the same as in
        a scaled run; ``tumor[component]`` is the mean over the GTV region itself."""
        organ, tum = {}, {}
        for comp, table in raw.items():
            boron = comp == "boron"
            val = {i: [v / (self.ppm.get(i, 1.0) if boron else 1.0)] * 2 for i, (v, e) in table.items()
                   if i not in {t for t, _, _ in self.tumor_cells}}
            var = {i: (val[i][0] * table[i][1]) ** 2 for i in val}
            num = verr = vtot = 0.0
            for cell, host, vol in self.tumor_cells:
                if cell not in table:
                    raise ValueError(f"the GTV cell {cell} is missing in the {comp} tally")
                v, e = table[cell]
                v = v / (self.tumor_ppm if boron else 1.0)
                w = vol / self.volumes[host]
                val[host][0] += v * w
                var[host] += (v * w * e) ** 2
                num, verr, vtot = num + v * vol, verr + (v * vol * e) ** 2, vtot + vol
            organ[comp] = {i: (v[0], math.sqrt(var[i]) / v[0] if v[0] > 0 else 0.0)
                           for i, v in val.items()}
            if self.tumor_cells:
                tum[comp] = (num / vtot, math.sqrt(verr) / num if num > 0 else 0.0)
        return organ, tum

    def gtv_fraction(self, edges) -> np.ndarray:
        """Part of each mesh bin inside the GTV."""
        out = np.zeros(tuple(len(e) - 1 for e in edges))
        if self.tumor is None:
            return out
        r = self.tumor.gtv_radius
        idx, pts = [], []
        for e, c in zip(edges, self.tumor.center):
            e = np.asarray(e, float)
            k = np.flatnonzero((e[1:] > c - r) & (e[:-1] < c + r))
            if not len(k):
                return out
            w = float(np.max(np.diff(e)[k]))
            t = (np.arange(int(np.clip(math.ceil(w / 0.05), 4, 40))) + 0.5)
            t /= len(t)
            idx.append(k)
            pts.append((e[k, None] + np.diff(e)[k, None] * t - c) ** 2)
        for a, i in enumerate(idx[0]):
            xy = pts[0][a][:, None, None, None, None] + pts[1][None, :, :, None, None]
            out[i, idx[1][:, None], idx[2][None, :]] = (
                xy + pts[2][None, None, None] <= r * r).mean(axis=(0, 2, 4))
        return out

    def mesh_ppm(self, edges) -> np.ndarray:
        """Mean 10B concentration [ppm] of the tissue in every bin of an xyz mesh."""
        shape = tuple(len(e) - 1 for e in edges)
        out = np.full(int(np.prod(shape)), self.default_ppm)
        if self.phantom is not None and any(v != self.default_ppm for v in self.ppm.values()):
            from .organ_mesh import organ_mesh_fractions

            oid, b, v, _ = organ_mesh_fractions(self.phantom, edges)
            c = np.array([self.ppm.get(int(i), self.default_ppm) for i in oid])
            den = np.bincount(b, weights=v, minlength=len(out))
            num = np.bincount(b, weights=v * c, minlength=len(out))
            ok = den > 0
            out[ok] = num[ok] / den[ok]
        f = self.gtv_fraction(edges)
        return f * self.tumor_ppm + (1 - f) * out.reshape(shape)

    def map_ppm(self, m, edges) -> np.ndarray:
        """:meth:`mesh_ppm` laid out like the values of the dose map ``m`` (one bin thick)."""
        p = self.mesh_ppm(edges)
        ax = ["xyz".index(s.strip()[0].lower()) for s in (m.ylabel, m.xlabel)]
        i, j = (np.clip(np.searchsorted(edges[a], v) - 1, 0, len(edges[a]) - 2)
                for a, v in zip(ax, (m.y, m.x)))
        p = np.moveaxis(p, ax, (0, 1))[..., 0]
        return p[np.ix_(i, j)]

    # ---- the protocol it is valid for
    def key(self) -> dict:
        """What identifies the loading in the run settings."""
        return {"ppm": {str(i): round(v, 6) for i, v in sorted(self.ppm.items())},
                "tumor": round(self.tumor_ppm, 6)}

    def check(self, protocol, organs) -> None:
        """Warn when ``protocol`` has other concentrations than the ones in the materials."""
        if protocol is None:
            return
        diff = [organs[i].name for i, v in self.ppm.items()
                if not math.isclose(max(protocol.ppm(organs[i]), MIN_PPM), v, rel_tol=1e-6)]
        if self.tumor is not None and not math.isclose(
                max(protocol.tumor_to_blood * protocol.blood_ppm, MIN_PPM), self.tumor_ppm,
                rel_tol=1e-6):
            diff.insert(0, "tumor")
        if diff:
            warnings.warn(
                "this run was made with explicit 10B concentrations that differ from protocol "
                f"{protocol.name!r} ({', '.join(diff[:3])}{', ...' if len(diff) > 3 else ''}); "
                "the boron dose is rescaled, but the neutron field is that of the loaded "
                "concentrations. Run simulate_bnct again with protocol= this protocol.",
                stacklevel=4)
```

(Page: https://rioagustian.github.io/phitskit/api/bnct_dose)

## Normal-tissue tolerance

Normal-tissue dose limits and a tolerance check for BNCT organ doses.

BNCT is given in one session, so the weighted (photon isoeffective) dose of an organ, in Gy-Eq
or Gy (IsoE), is compared with **single-fraction** limits. Four sets of limits are bundled:

=================  =================================================================================
``"bnct"``         Limits used in BNCT clinics and trials: normal brain (IAEA 2023), oral mucosa
                   (JHN002 trial, accelerator BNCT with borofalan) and scalp skin (JG002 trial).
``"tg101"``        Single-fraction limits for stereotactic radiotherapy (AAPM TG-101, 2010): point
                   doses for serial organs (spinal cord, oesophagus, bowel ...).
``"conventional"`` Limits for conventional 2 Gy fractions (QUANTEC 2010, Emami 1991, the Italian
                   AIRO head-and-neck guideline 2014, thyroid review 2022), given as EQD2 and
                   converted to an isoeffective single dose with the linear-quadratic model.
``"icrp118"``      Thresholds of tissue reactions after an acute exposure (ICRP 103 and 118):
                   lens, gonads and red bone marrow. Relevant for organs far from the beam.
=================  =================================================================================

>>> import phitskit as pk
>>> pk.tolerance_table()                           # every limit, its effect and source
>>> chk = res.tolerance_check(proto, minutes=45)   # res: a bnct_dose_result
>>> chk[chk.status == "exceeded"]                  # organs over a limit and the effect expected
>>> print(res.tolerance_report(proto, minutes=45))
>>> res.max_irradiation_time(proto)                # minutes until the first BNCT/TG-101 limit

Limitations
-----------
* A ``max`` limit (point or small-volume dose) is compared with the organ's **peak** dose from
  the organ dose mesh of the run (:meth:`phitskit.bnct_dose_result.organ_peak`; highest 0.5 cm
  bin by default, ``peak="D0.1cc"`` etc. for a volume metric), column ``basis``. Organs outside
  the mesh, and runs without one, fall back to the organ **mean**, a lower bound of the peak:
  ``exceeded`` is then certain, but ``ok`` does not prove that the peak is below the limit
  (status ``ok (mean only)``). In BNCT the peak of skin, mucosa and brain near the beam is
  often 2-3 times the organ mean.
* The linear-quadratic conversion of fractionated limits to one fraction is uncertain above
  about 8-10 Gy per fraction; the ``tg101`` and ``bnct`` limits are measured single-session data
  and take priority where they exist.
* Limits are for photon-isoeffective doses. The BNCT weighted dose uses fixed RBE and CBE
  factors (:class:`phitskit.bnct_protocol`), which carry their own uncertainty.
* Not for clinical decisions: the values are for research and teaching.
### phitskit.tolerance.tolerance_limit

```python
@dataclass(frozen=True)
class tolerance_limit:
    """One normal-tissue dose limit.

    Parameters
    ----------
    organ : str
        Name shown in the tables, e.g. ``"oral_mucosa"``.
    match : str
        Regular expression searched in the (lowercase) organ names of the phantom; every matching
        organ counts, e.g. ``r"parotid"`` matches both parotid glands.
    value : float
        The limit as published: single-session Gy (IsoE) when ``fractionation="single"``, EQD2 in
        Gy (2 Gy fractions) when ``"eqd2"``.
    metric : str
        ``"max"`` (point or small-volume maximum) or ``"mean"`` (mean dose of the organ).
    effect : str
        What happens when the limit is exceeded.
    endpoint : str
        The clinical endpoint and its rate at the limit, as reported by the source.
    source : str
        Key of :data:`TOLERANCE_SOURCES` (or any text).
    set : str
        ``"bnct"``, ``"tg101"``, ``"conventional"``, ``"icrp118"`` or your own label.
    fractionation : str
        ``"single"`` or ``"eqd2"``.
    alpha_beta : float
        alpha/beta ratio [Gy] for the linear-quadratic conversion (``"eqd2"`` limits) and for the
        EQD2 column of :func:`check_tolerance`.
    exclude : str
        Regular expression of organ names to leave out (e.g. contents of hollow organs).
    """

    organ: str
    match: str
    value: float
    metric: str = "max"
    effect: str = ""
    endpoint: str = ""
    source: str = ""
    set: str = "custom"
    fractionation: str = "single"
    alpha_beta: float = 3.0
    exclude: str = r"content|air"

    def __post_init__(self):
        if self.metric not in ("max", "mean"):
            raise ValueError("metric must be 'max' or 'mean'")
        if self.fractionation not in ("single", "eqd2"):
            raise ValueError("fractionation must be 'single' or 'eqd2'")
        if self.value <= 0 or self.alpha_beta <= 0:
            raise ValueError("value and alpha_beta must be positive")

    @property
    def single_dose(self) -> float:
        """The limit as a single-session photon-isoeffective dose [Gy-Eq]."""
        if self.fractionation == "single":
            return float(self.value)
        return single_fraction_dose(self.value, self.alpha_beta)

    def organs(self, organs) -> list:
        """The :class:`phitskit.organ` objects of ``organs`` (a dict or list) this limit covers."""
        vals = organs.values() if isinstance(organs, dict) else organs
        inc, exc = re.compile(self.match, re.I), re.compile(self.exclude, re.I) if self.exclude else None
        return [o for o in vals if inc.search(o.name) and not (exc and exc.search(o.name))]
```
### phitskit.tolerance.tolerance_table

```python
def tolerance_table(sets=None, limits=None):
    """The dose limits as a table: organ, metric, limit as published and as a single-session
    dose (Gy-Eq), alpha/beta, effect, endpoint, set and source. ``sets`` picks some of
    ``"bnct"``, ``"tg101"``, ``"conventional"``, ``"icrp118"``; ``limits`` replaces the bundled
    list (:data:`TOLERANCE_LIMITS`)."""
    import pandas as pd

    rows = [{"organ": lim.organ, "metric": lim.metric, "limit": lim.value,
             "fractionation": lim.fractionation, "alpha_beta": lim.alpha_beta,
             "limit_single_GyEq": lim.single_dose, "effect": lim.effect,
             "endpoint": lim.endpoint, "set": lim.set, "source": lim.source}
            for lim in _select(sets, limits)]
    return pd.DataFrame(rows)
```
### phitskit.tolerance.check_tolerance

```python
def check_tolerance(result, protocol, minutes=None, sets=None, limits=None, margin: float = 0.8,
                    phantom_only: bool = True, peak: str = "max"):
    """Compare the weighted organ doses of a :class:`phitskit.bnct_dose_result` with the limits.

    Parameters
    ----------
    result : bnct_dose_result
    protocol : bnct_protocol
        Boron concentrations and RBE/CBE factors of the weighted dose.
    minutes : float, optional
        Irradiation time. Without it only ``time_to_limit_min`` is meaningful (the doses are for
        one minute).
    sets, limits
        As in :func:`tolerance_table`; add your own :class:`tolerance_limit` objects with
        ``limits=pk.TOLERANCE_LIMITS + [...]``.
    margin : float
        Fraction of a limit from which the status is ``near`` (default 0.8).
    phantom_only : bool
        Leave out limits for organs the phantom does not have (default).
    peak : str
        Peak metric of the organ dose mesh for ``max`` limits: ``"max"`` (highest bin,
        default), ``"D0.1cc"``, ``"D1cc"`` or ``"D2"``.

    Returns
    -------
    pandas.DataFrame
        One row per limit, worst first: ``organ``, ``metric``, ``dose_GyEq`` (mass-weighted mean
        of the matching organs for ``mean``; for ``max`` the highest organ peak, see ``basis``),
        ``basis`` (``organ mean``, ``mesh <peak>`` or ``mesh <peak>, part of organ``), ``eqd2_Gy``,
        ``limit_GyEq`` (single session), ``ratio``, ``status`` (``exceeded``, ``near``, ``ok``,
        ``ok (mean only)``, or ``not in phantom``), ``time_to_limit_min``, ``effect``,
        ``endpoint``, ``set``, ``source`` and ``phantom_organs``.
    """
    import pandas as pd

    t = 1.0 if minutes is None else float(minutes)
    tab = result.table(protocol)
    rate = dict(zip(tab["organ_id"], tab["weighted_GyEq_per_min"]))
    om = getattr(result, "organ_mesh", None)
    in_mesh = set(om.organ_ids()) if om is not None and om.dose else set()
    rows = []
    for lim in _select(sets, limits):
        orgs = [o for o in lim.organs(result.organs) if o.id in rate]
        row = {"organ": lim.organ, "metric": lim.metric}
        if not orgs:
            if phantom_only:
                continue
            row.update(dose_GyEq=float("nan"), status="not in phantom")
        else:
            basis = "organ mean"
            if lim.metric == "mean":
                w = [o.mass or 1.0 for o in orgs]
                r = sum(wi * rate[o.id] for wi, o in zip(w, orgs)) / sum(w)
            else:
                r = max(rate[o.id] for o in orgs)
                meshed = [o for o in orgs if o.id in in_mesh]
                if meshed:
                    p = max(result.organ_peak(o.id, protocol, metric=peak) for o in meshed)
                    if p == p:                                   # not nan
                        r = max(r, p)
                        part = (len(meshed) < len(orgs)
                                or any(om.coverage(o.id) < 0.99 for o in meshed))
                        basis = f"mesh {peak}" + (", part of organ" if part else "")
            row["dose_GyEq"] = r * t
            row["basis"] = basis
        lim_d = lim.single_dose
        d = row["dose_GyEq"]
        row.update(eqd2_Gy=eqd2(d, lim.alpha_beta) if not math.isnan(d) else float("nan"),
                   limit_GyEq=lim_d, ratio=d / lim_d if not math.isnan(d) else float("nan"))
        if "status" not in row:
            ratio = row["ratio"]
            if ratio > 1.0:
                row["status"] = "exceeded"
            elif ratio >= margin:
                row["status"] = "near"
            else:
                row["status"] = ("ok" if lim.metric == "mean" or row["basis"] != "organ mean"
                                 else "ok (mean only)")
        r_min = d / t if not math.isnan(d) else 0.0
        row["time_to_limit_min"] = lim_d / r_min if r_min > 0 else float("inf")
        row.update(effect=lim.effect, endpoint=lim.endpoint, set=lim.set, source=lim.source,
                   phantom_organs=", ".join(o.name for o in orgs))
        rows.append(row)
    df = pd.DataFrame(rows)
    if len(df):
        df = df.sort_values("ratio", ascending=False, na_position="last").reset_index(drop=True)
    return df
```
### phitskit.tolerance.tolerance_report

```python
def tolerance_report(result, protocol, minutes, sets=None, limits=None, margin=0.8,
                     peak="max") -> str:
    """Plain-text summary of :func:`check_tolerance`: the limits that are exceeded or near, with
    the effect to expect."""
    df = check_tolerance(result, protocol, minutes, sets, limits, margin, peak=peak)
    lines = [f"Normal-tissue check for {minutes:g} min of irradiation "
             f"({protocol.name}, {protocol.blood_ppm:g} ppm blood 10B):"]
    if not len(df):
        return lines[0] + "\n  no limit matches an organ of this phantom"
    for status, title in (("exceeded", "EXCEEDED"), ("near", f"NEAR (>= {margin:.0%} of limit)")):
        sub = df[df["status"] == status]
        if not len(sub):
            continue
        lines.append(f"{title}:")
        for _, r in sub.iterrows():
            lines.append(f"  {r['organ']} ({r['metric']}, {r['basis']}): {r['dose_GyEq']:.2f} Gy-Eq vs "
                         f"{r['limit_GyEq']:.2f} [{r['set']}, {r['source']}] -> {r['effect']}")
    if not (df["status"].isin(["exceeded", "near"])).any():
        lines.append("  no limit exceeded or near")
    n = (df["status"] == "ok (mean only)").sum()
    if n:
        lines.append(f"{n} peak (max) limits are met by the organ mean only (organ outside the "
                     "organ dose mesh); check the peak on the dose map.")
    return "\n".join(lines)
```
### phitskit.tolerance.max_irradiation_time

```python
def max_irradiation_time(result, protocol, sets=("bnct", "tg101"), limits=None, peak="max"):
    """Irradiation time [min] at which the first limit of ``sets`` is reached, and that limit's
    row of :func:`check_tolerance` (the dose-limiting organ)."""
    df = check_tolerance(result, protocol, None, sets, limits, peak=peak)
    if not len(df):
        raise ValueError("no limit of these sets matches an organ of this phantom")
    i = df["time_to_limit_min"].idxmin()
    return float(df.loc[i, "time_to_limit_min"]), df.loc[i]
```
### phitskit.tolerance.eqd2

```python
def eqd2(dose: float, alpha_beta: float, n: int = 1) -> float:
    """Equivalent dose in 2 Gy fractions of ``dose`` given in ``n`` equal fractions."""
    d = dose / n
    return dose * (d + alpha_beta) / (2.0 + alpha_beta)
```
### phitskit.tolerance.single_fraction_dose

```python
def single_fraction_dose(eqd2_value: float, alpha_beta: float) -> float:
    """Single dose with the same EQD2 (linear-quadratic model): the root of
    ``D (D + a/b) = EQD2 (2 + a/b)``."""
    ab = alpha_beta
    return (-ab + math.sqrt(ab * ab + 4.0 * eqd2_value * (2.0 + ab))) / 2.0
```
### phitskit.tolerance.TOLERANCE_SOURCES

```python
TOLERANCE_SOURCES = {
    "IAEA2023": "IAEA, Advances in Boron Neutron Capture Therapy (Vienna, 2023), sections 11.3 "
                "and 14 (normal brain max 10-12 Gy (IsoE); first-line: max 8-15, mean 2-6 Gy (W) "
                "without grade 3-4 toxicity; mucosa max 10-12 Gy (W)).",
    "JHN002": "Hirose K. et al., Boron neutron capture therapy using cyclotron-based epithermal "
              "neutron source and borofalan (10B) for recurrent or locally advanced head and neck "
              "cancer (JHN002), Radiother. Oncol. 155 (2021) 182; adverse events: Hirose K. et "
              "al., J. Radiat. Res. 63 (2022) 393. Mucosa max 12 Gy-Eq prescribed.",
    "JG002": "Kawabata S. et al., Accelerator-based BNCT for patients with recurrent "
             "glioblastoma: a multicenter phase II study, Neuro-Oncol. Adv. 3 (2021) vdab067. "
             "Scalp skin max 8.5 Gy-Eq (from the phase I trial); median max normal brain "
             "10.9 Gy-Eq.",
    "TG101": "Benedict S.H. et al., Stereotactic body radiation therapy: the report of AAPM "
             "Task Group 101, Med. Phys. 37 (2010) 4078, table III (1 fraction).",
    "QUANTEC": "Marks L.B. et al., Use of normal tissue complication probability models in the "
               "clinic (QUANTEC), Int. J. Radiat. Oncol. Biol. Phys. 76 (2010) S10, table 1.",
    "Emami1991": "Emami B. et al., Tolerance of normal tissue to therapeutic irradiation, Int. J. "
                 "Radiat. Oncol. Biol. Phys. 21 (1991) 109 (TD5/5, whole organ).",
    "AIRO2014": "Merlotti A. et al., Technical guidelines for head and neck cancer IMRT on behalf "
                "of the Italian Association of Radiation Oncology, Radiat. Oncol. 9 (2014) 264, "
                "table 2.",
    "Chow2022": "Chow J.C.H. et al., Dose-volume predictors of post-radiation primary "
                "hypothyroidism in head and neck cancer: a systematic review, Clin. Transl. "
                "Radiat. Oncol. 33 (2022) 83 (Dmean < 40 Gy).",
    "ICRP118": "ICRP Publication 118, ICRP statement on tissue reactions, Ann. ICRP 41 (2012); "
               "ICRP Publication 103, annex A, table A.3.1 (thresholds for ~1 % incidence after "
               "an acute exposure).",
}
```

(Page: https://rioagustian.github.io/phitskit/api/tolerance)

## Organ dose mesh and dose report

Peak doses and dose-volume histograms (DVHs) of the organs of a BNCT run.

The organ tallies of :func:`phitskit.simulate_bnct` (``[T-Deposit] mesh = reg``) give the
**mean** dose of every organ. BNCT is prescribed on the **maximum** dose of the organs at risk
(normal brain, oral mucosa, skin, lens; IAEA, *Advances in BNCT*, 2023, section 11.3), and
ICRU Report 83 asks for dose-volume statistics (near-maximum D2%, median D50%, near-minimum
D98%). For these, ``simulate_bnct`` adds an **organ dose mesh**: a ``[T-Deposit] mesh = xyz``
box (24 cm, 0.5 cm bins by default) around the tumor, or around the beam axis 5 cm under the
skin, scoring the same five dose components. Each bin is split among the organs by the volume
of the phantom elements (tetrahedra or voxels) whose center lies in it, so every organ in the box
gets its own DVH, weighted with its own boron concentration and CBE.

>>> res = pk.simulate_bnct(beam, ph, angle=90, tilt=30, tumor=tum)          # organ_mesh="auto"
>>> res.organ_dvh_table(proto, minutes=40)        # mean, max, D0.1cc, D1cc, D2, D50, D98
>>> res.plot_organ_dvh(proto, minutes=40)         # DVH of the organs with the highest doses
>>> res.plot_organ_dvh(proto, organs=["brain", "lens", "skin"], cumulative=False)

Limitations
-----------
* The peak is the highest **bin** dose (0.5 cm bins by default), not a point dose. Bins that
  straddle two tissues (skin and air, mucosa and an air cavity) hold the dose averaged over the
  bin, so thin organs (skin, mucosa) can be underestimated; ``organ_mesh_resolution=0.25`` and a
  smaller ``organ_mesh_size`` improve it at the cost of statistics.
* The single highest bin has the largest statistical error and is biased upwards by noise;
  D0.1cc and D1cc (the lowest dose in the hottest 0.1 and 1 cm3) are more robust.
* Only the part of an organ inside the box is covered (``coverage`` column); the organ mean of
  the region tally covers the whole organ.
### phitskit.organ_mesh.organ_dose_mesh

```python
@dataclass
class organ_dose_mesh:
    """The organ dose mesh of a BNCT run.

    ``edges = (ex, ey, ez)`` bin edges [cm]; ``dose[component] = (values[ix, iy, iz], rel_err)``
    in Gy per source proton (boron per ppm of 10B); ``organ_id``, ``bin`` (flat index of
    ``values``) and ``volume`` [cm3] list, for every organ and bin they share, the organ volume in
    that bin; ``total_volume[organ_id]`` is the organ's whole volume in the phantom.
    """

    edges: tuple
    dose: dict = field(default_factory=dict)
    organ_id: np.ndarray = None
    bin: np.ndarray = None
    volume: np.ndarray = None
    total_volume: dict = field(default_factory=dict)
    _flat: dict = field(default_factory=dict, repr=False)

    def flat(self, component):
        """``(values, rel_err)`` of a component as flat arrays (index = ``bin``)."""
        if component not in self._flat:
            v, e = self.dose[component]
            self._flat[component] = (np.ravel(v), np.ravel(e))
        return self._flat[component]

    def mesh_volume(self, organ_id) -> float:
        """Volume [cm3] of an organ inside the mesh."""
        return float(self.volume[self.organ_id == organ_id].sum())

    def coverage(self, organ_id) -> float:
        """Part of an organ's volume that lies inside the mesh."""
        tot = self.total_volume.get(int(organ_id), 0.0)
        return self.mesh_volume(organ_id) / tot if tot > 0 else 0.0

    @property
    def resolution(self) -> float:
        return float(np.diff(self.edges[0])[0])

    @property
    def shape(self) -> tuple:
        return tuple(len(e) - 1 for e in self.edges)

    def organ_ids(self) -> list[int]:
        return sorted(set(int(i) for i in np.unique(self.organ_id)))
```
### phitskit.organ_mesh.organ_mesh_grid

```python
def organ_mesh_grid(bounds, center, size=DEFAULT_SIZE, resolution=DEFAULT_RESOLUTION,
                    max_bins=MAX_BINS):
    """Edges of the organ dose mesh: a cube of side ``size`` [cm] around ``center``, clipped to
    the phantom ``bounds`` (``[[xmin, ymin, zmin], [xmax, ymax, zmax]]``), in bins of about
    ``resolution`` cm (at most ``max_bins`` per axis; the bins grow if needed)."""
    lo_b, hi_b = (np.asarray(b, float) for b in bounds)
    c = np.asarray(center, float)
    size = np.broadcast_to(np.asarray(size, float), (3,))
    lo = np.maximum(c - size / 2, lo_b)
    hi = np.minimum(c + size / 2, hi_b)
    if np.any(hi - lo <= 0):
        raise ValueError(f"the organ mesh around {tuple(np.round(c, 2))} cm misses the phantom")
    return _uniform_edges(lo, hi, resolution, max_bins)
```
### phitskit.organ_mesh.organ_mesh_fractions

```python
def organ_mesh_fractions(phantom, edges, cache=None):
    """``(organ_id, bin, volume, total_volume)`` of a phantom on the mesh ``edges`` (see
    :class:`organ_dose_mesh`). Each element (tetrahedron or voxel) counts in the bin of its center.
    ``cache``: an ``.npz`` file to reuse."""
    h = hashlib.sha1(b"".join(np.asarray(e, float).tobytes() for e in edges))
    # the phantom too, so a run folder reused for another phantom does not mix them
    h.update(f"{getattr(phantom, 'kind', '')}|{getattr(phantom, 'name', '')}|"
             f"{getattr(phantom, 'sex', '')}|{len(getattr(phantom, 'organs', {}))}".encode())
    key = h.hexdigest()
    if cache is not None and Path(cache).exists():
        z = np.load(cache)
        if str(z["key"]) == key:
            tot = dict(zip(z["tot_id"].tolist(), z["tot_vol"].tolist()))
            return z["organ_id"], z["bin"], z["volume"], tot
    ex, ey, ez = (np.asarray(e, float) for e in edges)
    shape = (len(ex) - 1, len(ey) - 1, len(ez) - 1)
    nb = int(np.prod(shape))
    keys, vols, tot = [], [], {}
    for ids, cen, vol in _elements(phantom):
        u, inv = np.unique(ids, return_inverse=True)
        for i, v in zip(u.tolist(), np.bincount(inv, weights=vol).tolist()):
            tot[i] = tot.get(i, 0.0) + v
        ix = np.searchsorted(ex, cen[:, 0], side="right") - 1
        iy = np.searchsorted(ey, cen[:, 1], side="right") - 1
        iz = np.searchsorted(ez, cen[:, 2], side="right") - 1
        ok = ((ix >= 0) & (ix < shape[0]) & (iy >= 0) & (iy < shape[1])
              & (iz >= 0) & (iz < shape[2]))
        if not ok.any():
            continue
        flat = (ix[ok] * shape[1] + iy[ok]) * shape[2] + iz[ok]
        keys.append(ids[ok] * nb + flat)
        vols.append(vol[ok])
    if keys:
        k, inv = np.unique(np.concatenate(keys), return_inverse=True)
        v = np.bincount(inv, weights=np.concatenate(vols))
        organ_id, b = k // nb, k % nb
    else:
        organ_id, b, v = (np.zeros(0, np.int64),) * 2 + (np.zeros(0),)
    if cache is not None:
        Path(cache).parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, key=key, organ_id=organ_id, bin=b, volume=v,
                            tot_id=np.array(list(tot), np.int64),
                            tot_vol=np.array(list(tot.values()), float))
    return organ_id, b, v, tot
```
A dose report of a BNCT run, with the items that BNCT dosimetry papers and the IAEA ask for.

:meth:`phitskit.bnct_dose_result.report` writes, in Markdown:

1. **Set-up**: phantom and its tissue data set, beam shaping assembly, proton energy, current
   and charge (mA min), aperture, beam port, direction (angle, tilt), irradiation time.
2. **Boron and weighting**: blood 10B, tumor-to-blood and tissue ratios, CBE and RBE factors,
   and the dose unit with its factors, e.g. ``Gy (IsoE; RBE_H = 3.2, ..., CBE = 3.8)``
   (IAEA 2023, section 12.6.1).
3. **Tumor**: D98, D50, D2 (ICRU 83 level 2), D90, minimum, mean and maximum of the GTV, CTV
   and PTV, and their absorbed dose components.
4. **Organs at risk**: peak (max, D0.1cc, D1cc), D2, D50 and mean of the organs with the
   highest doses (organ dose mesh), or their mean doses.
5. **Normal-tissue limits**: the dose-limiting organ and the limits exceeded or near.
6. **Absorbed dose components** D_B, D_N, D_H and D_gamma (and D_other with
   ``include_other``) of those organs, in Gy.
7. **Calculation**: Monte Carlo code and version, nuclear data, physics, histories, mesh
   sizes, statistical errors, run time.
8. **Uncertainty**: what is included (statistics) and what is not.

Sources: IAEA, *Advances in Boron Neutron Capture Therapy* (Vienna, 2023), sections 11.3 and
12.6; ICRU Report 83 (2010).

(Page: https://rioagustian.github.io/phitskit/api/organ_mesh)

## PHITS coupling

### phitskit.phits_io.write_mrcp_input

```python
def write_mrcp_input(path, sex="AM", phantom=None, phits_path=None, phantom_dir=None,
                     mode="gshow", source=None, maxcas=10000, maxbch=10, itetra=0,
                     gshow_axis="xz", nmesh=(150, 1, 400), title=None, material=None,
                     parameters=None, tallies=None, beam_cut=None, loading=None) -> Path:
    """Write a PHITS input that loads the MRCP phantom from your PHITS install.

    Parameters
    ----------
    path : output ``.inp`` file
    mode : ``"gshow"`` (icntl=7 geometry plot, no transport), ``"3dshow"`` (icntl=11),
           or ``"dose"`` (transport + organ-dose [t-deposit] in region mesh)
    source : dict of [source] keywords overriding the default (an isotropic 1 MeV
             photon point source at y = -100 cm, as in the PHITS MRCP samples).
    itetra : 0 read .ele/.node, 2 also write Tetra.bin, 1 read Tetra.bin (fast reload)
    material : str, optional
        Body of the ``[Material]`` section replacing the phantom's materials (e.g. an
        ``infl:`` of a boron-loaded copy), used by the BNCT dosimetry.
    parameters : dict, optional
        Extra ``[Parameters]``; a ``negs`` here replaces the default of dose mode.
    tallies : list of str, optional
        Lines replacing the default ``[T-Deposit]`` of ``mode="dose"``.
    beam_cut : (position, direction, radius), optional
        Cut a cylinder of this radius out of the mesh container, from just in front of the
        beam port upstream. A source inside the container's box but outside every
        tetrahedron makes PHITS lose particles ("error in region check"); with the cut the
        beam starts in empty space and enters the mesh as from outside. The radius must
        leave the body out (see ``write_bnct_input``).
    loading : :class:`phitskit.boron.boron_loading`, optional
        Real 10B concentrations: changes the cell materials and cuts the GTV out of the mesh
        container as a cell of its own.
    """
    f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
    pdir = f["cell"].parent.as_posix()
    stem = f"{pdir}/MRCP-{sex.upper()}"
    if phantom is not None:
        bmin, bmax = phantom.mesh.bounds
    else:  # box values used in the PHITS samples
        bmin = np.array([-37.8854, -24.56301, -98.00236])
        bmax = -bmin
    lo, hi = bmin - 0.1, bmax + 0.1
    lo2, hi2 = lo - 0.2, hi + 0.2
    icntl = {"gshow": 7, "3dshow": 11, "dose": 0}[mode]

    cell_txt = f["cell"].read_text(errors="replace").splitlines()
    # PHITS 3.370 on Windows hangs for hours after reading the mesh when the tfile path is
    # long (an absolute C:/... path or a long ../../ path), while a short name loads in about a
    # minute. So the mesh files are linked into the run folder and tfile is just their name.
    tfile = _link_tetra_files(stem, Path(path).parent)
    out_cells = []
    for line in cell_txt:
        if "tfile" in line.lower():
            import re
            line = re.sub(r"tfile\s*=\s*\S+", f"tfile={tfile}", line, flags=re.I)
        out_cells.append(line)

    L = []
    L.append(f"[ Title ]\n{title or f'MRCP-{sex.upper()} generated by phitskit ({mode})'}\n")
    L.append("[ Parameters ]")
    L.append(f" icntl    = {icntl:>10d}")
    L.append(f" maxcas   = {maxcas:>10d}")
    L.append(f" maxbch   = {maxbch:>10d}")
    L.append(f" itetvol  = {0:>10d}")
    L.append(f" ntetelem = {2000:>10d}")
    L.append(f" maxbnk   = {1000000:>10d}")
    L.append(f" itetra   = {itetra:>10d}")
    L.append(" file(6)  =  phits.out")
    _params(L, parameters, mode)
    L.append("")
    L.append("[ Source ]")
    # Default = the source of the PHITS MRCP samples: isotropic 1 MeV photon point
    # source 100 cm in front of the phantom (outside every geometry boundary).
    _source(L, source, {"s-type": 1, "proj": "photon", "e0": 1.0, "r0": 0.0, "x0": 0.0,
                        "y0": -100.0, "z0": 0.0, "z1": 0.0, "dir": "all"})
    L.append("")
    L.append("[ Material ]")
    L.append(material.rstrip() if material else f"infl:{{{stem}.material}}")
    L.append("")
    L.append("[ Surface ]")
    L.append(f"  10  rpp {lo[0]:.5f} {hi[0]:.5f} {lo[1]:.5f} {hi[1]:.5f} {lo[2]:.5f} {hi[2]:.5f}")
    L.append(f"  20  rpp {lo2[0]:.5f} {hi2[0]:.5f} {lo2[1]:.5f} {hi2[1]:.5f} {lo2[2]:.5f} {hi2[2]:.5f}")
    L.append("  90  so  1000.0")
    if beam_cut is not None:
        bpos, bdir, brad = beam_cut
        bdir = np.asarray(bdir, float) / np.linalg.norm(bdir)
        base = np.asarray(bpos, float) + 0.01 * bdir          # just in front of the port
        h = -2000.0 * bdir                                    # far upstream, past the box
        L.append(f"  11  rcc {base[0]:.6f} {base[1]:.6f} {base[2]:.6f} "
                 f"{h[0]:.6f} {h[1]:.6f} {h[2]:.6f} {float(brad):.4f}"
                 "  $ beam path cut out of the mesh container")
    if loading is not None:
        L.extend(loading.surface_lines)
    L.append("")
    L.append("[ Cell ]")
    cells = [l for l in out_cells if not l.lstrip().startswith("$ CELLS")]
    if loading is not None:
        cells = loading.cells("\n".join(cells)).splitlines()
    if beam_cut is not None:
        import re
        n = 0
        for i, l in enumerate(cells):
            m = re.match(r"^(\s*0*2\s+0\s+)-10(\s)", l)
            if m:
                cells[i] = m.group(1) + "-10 11" + l[m.end(1) + 3:]
                n += 1
        if n != 1:
            raise RuntimeError("could not find the MRCP container cell (2) to cut the beam path")
    L.extend(cells)
    L.append("")
    nx, ny, nz = nmesh
    if mode == "gshow":
        L.append("[ T-Gshow ]")
        L.append("     mesh = xyz")
        L.append(f"   x-type = 2\n     xmin = {lo[0]:.4f}\n     xmax = {hi[0]:.4f}\n       nx = {nx}")
        L.append(f"   y-type = 2\n     ymin = {lo[1]:.4f}\n     ymax = {hi[1]:.4f}\n       ny = {max(ny,1)}")
        L.append(f"   z-type = 2\n     zmin = {lo[2]:.4f}\n     zmax = {hi[2]:.4f}\n       nz = {nz}")
        L.append(f"     axis = {gshow_axis}")
        L.append(f"     file = MRCP-{sex.upper()}_gshow.out")
        L.append("   output = 2")
        L.append("    width = 0.01")
        L.append("   epsout = 1")
    elif mode == "3dshow":
        L.append("[ T-3Dshow ]")
        L.append(f"     file = MRCP-{sex.upper()}_3dshow.out")
        L.append("    e-the = 80.0\n    e-phi = 225.0\n    w-wdt = 100.0\n    w-hgt = 190.0")
        L.append("    w-dst = 170.0\n    w-mnw = 200\n    w-mnh = 380\n  heaven = z")
        L.append("   output = 3\n     line = 0\n   shadow = 1\n   epsout = 1")
    elif tallies is not None:
        L.extend(tallies)
    else:
        L.append("[ T-Deposit ]")
        L.append(f"     file = MRCP-{sex.upper()}_dose_reg.out")
        L.append("     mesh = reg\n      reg = all\n     axis = reg\n     unit = 0")
    L.append("")
    L.append("[ End ]")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path
```
### phitskit.phits_io.write_voxel_input

```python
def write_voxel_input(path, sex="AM", phits_path=None, voxel_dir=None, mode="gshow",
                      source=None, maxcas=10000, maxbch=10, ivoxel=2, gshow_axis="xz",
                      nmesh=(200, 1, 400), title=None, material=None, parameters=None,
                      tallies=None) -> Path:
    """Write a PHITS input for the ICRP 110 voxel phantom shipped with PHITS.

    The organ cells, materials, colors and ``[Volume]`` are taken from
    ``<PHITS>/sample/icrp/voxel/(fe)male.inp`` with ``infl:{file}[n1-n2]`` (absolute
    path, nothing copied); the lattice is read from ``(fe)male-lattice.inp``.

    Parameters
    ----------
    mode   : ``"gshow"`` (icntl=7), ``"3dshow"`` (icntl=11) or ``"dose"`` (organ dose in
             Gy/source, ``[t-deposit] mesh=reg`` over cells 1-141)
    ivoxel : 2 = read the lattice text and write the binary ``file(18)`` (first run);
             1 = read the binary (fast). The ``infl:`` of the lattice is kept either way,
             as recommended in the PHITS manual (PHITS skips it when ivoxel=1).
    source : dict of [source] keywords overriding the default (isotropic 1 MeV photon
             point source at y = -100 cm, as in :func:`write_mrcp_input`), or the text of
             the whole section (``str``).
    material, parameters, tallies : see :func:`write_mrcp_input`.
    """
    from .voxel import read_voxel_input, voxel_files

    f = voxel_files(sex, voxel_dir=voxel_dir, phits_path=phits_path)
    geo = read_voxel_input(f["inp"])
    tmpl = f["inp"].absolute().as_posix()
    lat = f["lattice"].absolute().as_posix()
    rng = geo["lines"]
    nx, ny, nz = geo["shape"]
    dx, dy, dz = geo["spacing"]
    o = geo["origin"]
    hi = o + geo["spacing"] * geo["shape"]
    sexname = sex.upper()
    icntl = {"gshow": 7, "3dshow": 11, "dose": 0}[mode]

    L = [f"[ Title ]\n{title or f'ICRP 110 voxel {sexname} generated by phitskit ({mode})'}\n"]
    L.append("[ Parameters ]")
    L.append(f" icntl    = {icntl:>10d}")
    L.append(f" maxcas   = {maxcas:>10d}")
    L.append(f" maxbch   = {maxbch:>10d}")
    L.append(f" ivoxel   = {ivoxel:>10d}")
    L.append(" file(6)  =  phits.out")
    L.append(f" file(18) =  ICRP110-{sexname}-lattice.bin")
    _params(L, parameters, mode)
    L.append("")
    L.append("[ Source ]")
    _source(L, source, {"s-type": 1, "proj": "photon", "e0": 1.0, "r0": 0.0, "x0": 0.0,
                        "y0": -100.0, "z0": 0.0, "z1": 0.0, "dir": "all"})
    L.append("")
    L.append("[ Material ]")
    L.append(material.rstrip() if material else
             f"infl:{{{tmpl}}}[{rng['material'][0]}-{rng['material'][1]}]")
    L.append("")
    if rng.get("mat name color"):
        L.append("[ Mat Name Color ]")
        L.append(f"infl:{{{tmpl}}}[{rng['mat name color'][0]}-{rng['mat name color'][1]}]")
        L.append("")
    L.append("[ Surface ]")
    L.append(f"  911   px  {o[0]+0.001:.6f}")
    L.append(f"  912   px  {hi[0]-0.001:.6f}")
    L.append(f"  913   py  {o[1]+0.001:.6f}")
    L.append(f"  914   py  {hi[1]-0.001:.6f}")
    L.append(f"  915   pz  {o[2]+0.001:.6f}")
    L.append(f"  916   pz  {hi[2]-0.001:.6f}")
    L.append(f"  921   px  {o[0]:.6f}")
    L.append(f"  922   px  {o[0]+dx:.6f}")
    L.append(f"  923   py  {o[1]:.6f}")
    L.append(f"  924   py  {o[1]+dy:.6f}")
    L.append(f"  925   pz  {o[2]:.6f}")
    L.append(f"  926   pz  {o[2]+dz:.6f}")
    L.append("  666   so  500.0")
    L.append("")
    L.append("[ Cell ]")
    L.append(f"infl:{{{tmpl}}}[{rng['organ cells'][0]}-{rng['organ cells'][1]}]")
    L.append("  901    0  -922 921 -924 923 -926 925  lat=1  u=901")
    L.append(f"        fill=0:{nx-1} 0:{ny-1} 0:{nz-1}")
    L.append(f"  infl:{{{lat}}}")
    L.append("  990    0  -912 911 -914 913 -916 915  fill=901")
    L.append("  2500   0  -666 #990")
    L.append("  666   -1   666")
    L.append("")
    if rng.get("volume"):
        L.append("[ Volume ]")
        L.append(f"infl:{{{tmpl}}}[{rng['volume'][0]}-{rng['volume'][1]}]")
        L.append("")
    if mode == "gshow":
        L.append("[ T-Gshow ]")
        L.append("     mesh = xyz")
        L.append(f"   x-type = 2\n     xmin = {o[0]:.4f}\n     xmax = {hi[0]:.4f}\n       nx = {nmesh[0]}")
        L.append(f"   y-type = 2\n     ymin = -0.5\n     ymax = 0.5\n       ny = {max(nmesh[1], 1)}")
        L.append(f"   z-type = 2\n     zmin = {o[2]:.4f}\n     zmax = {hi[2]:.4f}\n       nz = {nmesh[2]}")
        L.append(f"     axis = {gshow_axis}")
        L.append(f"     file = ICRP110-{sexname}_gshow.out")
        L.append("   output = 2")
        L.append("    gslat = 0")
        L.append("   epsout = 1")
    elif mode == "3dshow":
        L.append("[ T-3Dshow ]")
        L.append(f"     file = ICRP110-{sexname}_3dshow.out")
        L.append("    e-the = 80.0\n    e-phi = 225.0\n    w-wdt = 100.0\n    w-hgt = 190.0")
        L.append("    w-dst = 170.0\n    w-mnw = 200\n    w-mnh = 380\n  heaven = z")
        L.append("   output = 3\n     line = 0\n   shadow = 1\n   epsout = 1")
    elif tallies is not None:
        L.extend(tallies)
    else:
        L.append("[ T-Deposit ]")
        L.append(f"     file = ICRP110-{sexname}_dose_reg.out")
        L.append("     mesh = reg\n      reg = { 1 - 141 }\n     axis = reg")
        L.append(" material = all\n   output = dose\n     unit = 0")
    L.append("")
    L.append("[ End ]")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path
```
### phitskit.phits_io.write_ornl_input

```python
def write_ornl_input(path, name="AMALE", ornl_dir=None, file=None, mode="gshow", source=None,
                     maxcas=100000, maxbch=10, gshow_axis="xz", nmesh=(200, 1, 400),
                     title=None, material=None, parameters=None, tallies=None, loading=None) -> Path:
    """Write a PHITS input for an ORNL stylized phantom.

    ``[Material]``, ``[Transform]``, ``[Surface]``, ``[Cell]`` and ``[Volume]`` are taken from
    the phantom's own PHITS input, so any correction made to that file is picked up the next
    time the input is written.

    Parameters
    ----------
    name, ornl_dir, file
        Which phantom input to use (see :func:`phitskit.load_ornl`).
    mode : {"gshow", "3dshow", "dose"}
        Geometry plot (icntl=7), 3D view (icntl=11), or organ doses in Gy/source
        (``[t-deposit] mesh=reg`` over every organ cell, ``unit = 0``).
    source : dict, str or None
        A ``str`` is the text of the whole section. ``None`` reuses the ``[Source]`` section of the phantom input (with its source
        cell). A dict replaces it, e.g. ``{"s-type": 1, "proj": "photon", "e0": 1.0,
        "r0": 0, "x0": 0, "y0": -100, "z0": 40, "z1": 40, "dir": "all"}``.

    material, parameters, tallies, loading
        See :func:`write_mrcp_input`.

    Notes
    -----
    In dose mode PHITS divides the deposited energy by the mass from the ``[Volume]``
    section. Check those volumes against the geometry first with
    :meth:`ornl_phantom.volume_check`.
    """
    from .csg import parse_csg_input
    from .ornl import ornl_file, organ_cells_of

    f = Path(file) if file else ornl_file(name, ornl_dir)
    info = parse_csg_input(f)
    sec = info["sections"]

    def rng(nm):
        if nm not in sec:
            return None
        a, b = sec[nm]
        return _file_lines(f, a + 2, b)

    icntl = {"gshow": 7, "3dshow": 11, "dose": 0}[mode]
    L = [f"[ Title ]\n{title or f'ORNL stylised phantom {f.stem} generated by phitskit ({mode})'}\n"]
    L.append("[ Parameters ]")
    L.append(f" icntl    = {icntl:>10d}")
    L.append(f" maxcas   = {maxcas:>10d}")
    L.append(f" maxbch   = {maxbch:>10d}")
    L.append(" file(6)  =  phits.out")
    for k, v in (parameters or {}).items():
        L.append(f" {k:<8s} = {v:>10}")
    L.append("")
    L.append("[ Source ]")
    if source is None and "source" in sec:
        L.append(rng("source"))
    else:
        _source(L, source, {"s-type": 1, "proj": "photon", "e0": 1.0, "r0": 0.0, "x0": 0.0,
                            "y0": -100.0, "z0": 40.0, "z1": 40.0, "dir": "all"})
    L.append("")
    for nm, head in (("material", "Material"), ("transform", "Transform"),
                     ("surface", "Surface"), ("cell", "Cell"), ("volume", "Volume")):
        if nm == "material" and material:
            L += ["[ Material ]", material.rstrip(), ""]
        elif nm in sec:
            L.append(f"[ {head} ]")
            text = rng(nm)
            if nm == "cell" and source is not None:
                text = _ornl_source_cell_to_air(text)
            if loading is not None:
                if nm == "cell":
                    text = loading.cells(text)
                elif nm == "surface":
                    text = "\n".join([text.rstrip(), *loading.surface_lines])
                elif nm == "volume":
                    text = "\n".join([text.rstrip(), *loading.volume_lines])
            L.append(text)
            L.append("")
    if mode == "gshow":
        model = info["model"]
        L.append("[ T-Gshow ]")
        L.append("     mesh = xyz")
        L.append(f"   x-type = 2\n     xmin = -25.0\n     xmax = 25.0\n       nx = {nmesh[0]}")
        L.append(f"   y-type = 2\n     ymin = -0.5\n     ymax = 0.5\n       ny = {max(nmesh[1], 1)}")
        L.append(f"   z-type = 2\n     zmin = -85.0\n     zmax = 100.0\n       nz = {nmesh[2]}")
        L.append(f"     axis = {gshow_axis}")
        L.append(f"     file = {f.stem}_gshow.out")
        L.append("   output = 2")
        L.append("   epsout = 1")
    elif mode == "3dshow":
        L.append("[ T-3Dshow ]")
        L.append(f"     file = {f.stem}_3dshow.out")
        L.append("    e-the = 80.0\n    e-phi = 225.0\n    w-wdt = 80.0\n    w-hgt = 190.0")
        L.append("    w-dst = 170.0\n    w-mnw = 200\n    w-mnh = 380\n  heaven = z")
        L.append("   output = 3\n     line = 0\n   shadow = 1\n   epsout = 1")
    elif tallies is not None:
        L.extend(tallies)
    else:
        ids = sorted(c.number for c in organ_cells_of(info))
        regs = " ".join(str(i) for i in ids)
        import textwrap
        L.append("[ T-Deposit ]")
        L.append(f"     file = {f.stem}_dose_reg.out")
        L.append("     mesh = reg")
        wrapped = textwrap.wrap(regs, 60)
        L.append("      reg = " + wrapped[0])
        L.extend("            " + w for w in wrapped[1:])
        L.append("     axis = reg\n   output = dose\n     unit = 0\n     part = all")
    L.append("")
    L.append("[ End ]")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n")
    return path
```
### phitskit.phits_io.run_phits

```python
def run_phits(inp, phits_path=None, cwd=None, timeout=None, quiet=True, progress=None,
              label=None):
    """Run PHITS on ``inp`` and wait for it to finish. Returns the CompletedProcess.

    While PHITS runs, a progress bar shows the histories done out of
    ``maxcas x maxbch`` (from the input's [Parameters]), the batch number, the elapsed
    time and an estimate of the time left. It follows the ``bat[ n] ncas = ...`` lines
    PHITS prints after each batch, and ``batch.out`` (or ``file(22)``) as a fallback when
    the console output is buffered. During a batch the bar moves on at the mean speed of the
    batches before it, so it needs several batches (``maxbch``): a run of one batch gives no
    news until it ends. Uses ``tqdm`` when installed.

    Parameters
    ----------
    inp : path
        PHITS input file.
    phits_path : path, optional
        PHITS install folder (see :func:`phitskit.find_phits_path`).
    cwd : path, optional
        Working folder; default the input's folder.
    timeout : float, optional
        Seconds before the run is stopped (``subprocess.TimeoutExpired``).
    quiet : bool
        True (default): keep PHITS's console output in the result's ``stdout`` only.
        False: also print it live.
    progress : bool, optional
        Show the progress bar. Default True, or the ``PHITSKIT_PROGRESS`` environment
        variable (``0`` turns it off everywhere, e.g. for batch jobs and logs).
    label : str, optional
        Text in front of the bar. Default ``PHITS <input name>``.

    Notes
    -----
    Stopping a run: Jupyter's "Interrupt kernel" (or Ctrl+C in a terminal) stops PHITS
    and every process it started (wrapper script, PHITS executable, MPI/OpenMP
    workers), then raises ``KeyboardInterrupt`` so the cell ends. A ``timeout`` stops the
    whole tree the same way. Tally files keep whatever PHITS wrote at the last
    completed batch (``itall = 0``, the default, rewrites them every batch).

    Windows uses ``<PHITS>/workbench/task/win/run_phits_no_pause.ps1`` when present
    (so the run does not stop at a 'press any key' prompt), else ``bin/phits.bat``;
    Linux/macOS use ``bin/phits.sh``.
    """
    root = find_phits_path(phits_path)
    inp = Path(inp).resolve()
    cwd = Path(cwd or inp.parent)
    if os.name == "nt":
        ps1 = root / "workbench" / "task" / "win" / "run_phits_no_pause.ps1"
        if ps1.exists():
            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                   str(ps1), "-InputFile", str(inp)]
        else:
            cmd = ["cmd", "/c", str(root / "bin" / "phits.bat"), str(inp)]
    else:
        exe = shutil.which("phits.sh") or str(root / "bin" / "phits.sh")
        cmd = [exe, str(inp)]
    env = dict(os.environ, PHITSPATH=str(root))
    if progress is None:
        progress = _progress_default()
    return _run_process(cmd, cwd, env, timeout, quiet, inp, progress, label)
```
### phitskit.phits_io.read_tdeposit_reg

```python
def read_tdeposit_reg(path) -> dict[int, tuple[float, float]]:
    """Read a [t-deposit] ``mesh = reg`` output -> ``{region: (value, rel_err)}``.

    For MRCP inputs the region number equals the organ ID (cell = universe number),
    so the result can be passed straight to ``plot_slice(color_by="value", values=...)``.
    """
    out = {}
    lines = Path(path).read_text(errors="replace").splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("#  num") or lines[i].lstrip().startswith("#   num"):
            i += 1
            while i < len(lines):
                p = lines[i].split()
                if len(p) < 5 or not p[0].isdigit():
                    break
                out[int(p[1])] = (float(p[3]), float(p[4]))
                i += 1
        i += 1
    return out
```
### phitskit.phits_io.values_from_tally

```python
def values_from_tally(tally: dict[int, tuple[float, float]], max_rel_err=None) -> dict[int, float]:
    """Organ values from :func:`read_tdeposit_reg`, optionally dropping noisy ones."""
    return {r: v for r, (v, e) in tally.items()
            if v > 0 and (max_rel_err is None or e <= max_rel_err)}
```
### phitskit.simulate.check_phits

```python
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
```
### phitskit.simulate.phits_run_error

```python
class phits_run_error(RuntimeError):
    """PHITS did not produce the expected results. The message ends with the last lines of
    ``phits.out`` (where PHITS reports input errors)."""
```

(Page: https://rioagustian.github.io/phitskit/api/phits)

## Tally readers

### phitskit.tally.read_tally

```python
def read_tally(path, errors: bool = True) -> tally_result:
    """Read any PHITS tally output (1D tables and/or 2D ``hc:`` maps, all pages).

    Parameters
    ----------
    path : str or Path
        The tally file written by PHITS (the ``file =`` of the tally).
    errors : bool
        For 2D results, also read the relative errors from ``<file>_err.<ext>`` when it
        exists (``tally_map.error``).

    Notes
    -----
    Each page's header comments are parsed into ``tally_table.page`` / ``tally_map.page``:
    ``#   no. = 3   iz = 3   part. = all`` gives ``{"no": 3, "iz": 3, "part": "all"}`` and
    ``#   z = ( 2.0E-01 - 3.0E-01 )`` adds ``"z_range": (0.2, 0.3)`` and ``"z": 0.25``.
    The axis titles (``x: z [cm]``, ``y: x [cm]``) are kept as ``xlabel`` / ``ylabel``, so
    the orientation of a 2D map is known. Fortran numbers without ``E``
    (``1.2345-100``) are read correctly.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path}: tally file not found (did PHITS run and finish?)")
    lines = path.read_text(errors="replace").splitlines()
    tally = tally_result(_header(lines), [], [], path)
    page: dict = {}
    labels = {"x": "", "y": ""}
    i, n = 0, len(lines)
    while i < n:
        l = lines[i]
        if l.startswith("#newpage"):
            page = {}
            labels = {"x": "", "y": ""}
            i += 1
            continue
        if l.startswith("#") and _parse_page_line(l, page):
            i += 1
            continue
        lm = _LABEL.match(l)
        if lm:
            labels[lm.group(1)] = lm.group(2)
            i += 1
            continue
        if l.startswith("h:") and i + 1 < n and lines[i + 1].startswith("#"):
            cols = lines[i + 1].lstrip("#").split()
            rows = []
            j = i + 2
            while j < n and _ROW.match(lines[j]):
                vals = _nums(lines[j])
                rows.append(vals[:len(cols)])
                j += 1
            if rows:
                w = min(len(r) for r in rows)
                tally.tables.append(tally_table(cols[:w], np.array([r[:w] for r in rows], float),
                                          dict(page), labels["x"], labels["y"]))
            i = j
            continue
        if _MAP_START.match(l):
            m = _HC.search(l)
            if m:
                y0, y1, dy, x0, x1, dx = (_num(v) for v in m.groups())
                ny = int(round(abs(y1 - y0) / abs(dy))) + 1 if dy else 1
                nx = int(round(abs(x1 - x0) / abs(dx))) + 1 if dx else 1
                need = nx * ny
                vals = []
                j = i + 1
                while j < n and len(vals) < need and _ROW.match(lines[j]):
                    vals += _nums(lines[j])
                    j += 1
                if len(vals) == need and not (nx == 1 and dx == 1):   # skip color-legend blocks
                    tally.maps.append(tally_map(np.array(vals, float).reshape(ny, nx),
                                          np.linspace(x0, x1, nx), np.linspace(y0, y1, ny),
                                          dict(page), labels["x"], labels["y"]))
                i = j
                continue
        i += 1
    if errors and tally.maps:
        err_path = path.with_name(path.stem + "_err" + path.suffix)
        if err_path.exists():
            et = read_tally(err_path, errors=False)
            for mp, em in zip(tally.maps, et.maps):
                if em.values.shape == mp.values.shape:
                    mp.error = em.values
    return tally
```
### phitskit.tally.tally_result

```python
@dataclass
class tally_result:
    """A parsed PHITS tally output file."""

    header: dict
    tables: list
    maps: list
    path: Path | None = None

    @property
    def unit(self) -> str:
        return self.header.get("unit_text", "")
```
### phitskit.tally.tally_table

```python
@dataclass
class tally_table:
    """A 1D result: ``columns`` (names), ``data`` (2D array), and the page header."""

    columns: list
    data: np.ndarray
    page: dict = field(default_factory=dict)
    xlabel: str = ""
    ylabel: str = ""

    def __getitem__(self, name):
        return self.data[:, self.columns.index(name)]

    @property
    def lower(self):
        return self.data[:, 0]

    @property
    def upper(self):
        return self.data[:, 1]

    @property
    def center(self):
        return 0.5 * (self.data[:, 0] + self.data[:, 1])

    def value(self, part="all"):
        """Values of one particle column (``"all"`` by default, else the first data column)."""
        if part in self.columns:
            return self[part]
        return self.data[:, 2]

    def series(self):
        """Every data column with its error column: ``[(name, values, rel_err), ...]``.

        A table holds several curves when the tally has several ``part`` values, or when
        ``samepage`` puts other bins (for example the depth bins of a ``[T-LET]``) on one
        page; then the names are those bins (``"0.000E+00"``, ``"1.000E+00"``, ...).
        """
        out = []
        k = 2
        while k < len(self.columns):
            err = (self.data[:, k + 1] if k + 1 < len(self.columns)
                   and self.columns[k + 1].startswith("r.err") else np.full(len(self.data), np.nan))
            out.append((self.columns[k], self.data[:, k], err))
            k += 2 if not np.isnan(err).all() else 1
        return out

    def error(self, part="all"):
        """Relative errors that follow the ``part`` column."""
        i = self.columns.index(part) if part in self.columns else 2
        if i + 1 < len(self.columns) and self.columns[i + 1].startswith("r.err"):
            return self.data[:, i + 1]
        return np.full(len(self.data), np.nan)
```
### phitskit.tally.tally_map

```python
@dataclass
class tally_map:
    """A 2D result: ``values[row, col]`` with row coordinates ``y`` and column coordinates ``x``
    (bin centers in the plot's own axes, as written in the ``hc:`` line).

    ``xlabel`` and ``ylabel`` are PHITS's axis titles (for example ``"z [cm]"`` and
    ``"x [cm]"`` for ``axis = xz``): they say which physical axis ``x`` and ``y`` are.
    ``error`` holds the relative errors from ``<file>_err.out`` when PHITS wrote one.
    """

    values: np.ndarray
    x: np.ndarray
    y: np.ndarray
    page: dict = field(default_factory=dict)
    xlabel: str = ""
    ylabel: str = ""
    error: np.ndarray | None = None

    def oriented(self, first: str, second: str):
        """``(values, a, b)`` with ``values[i, j]`` at ``a[i]`` (axis named ``first``) and
        ``b[j]`` (axis ``second``), whatever the plot orientation PHITS chose.

        >>> dose, r, z = m.oriented("r", "z")
        """
        xa = self.xlabel.strip().split(" ")[0].lower() if self.xlabel else ""
        ya = self.ylabel.strip().split(" ")[0].lower() if self.ylabel else ""
        if (ya, xa) == (first, second):
            return self.values, self.y, self.x
        if (xa, ya) == (first, second):
            return self.values.T, self.x, self.y
        raise ValueError(f"map axes are x: {self.xlabel!r}, y: {self.ylabel!r}; "
                         f"cannot orient as ({first}, {second})")
```
### phitskit.tally.read_depth_dose

```python
def read_depth_dose(path, part="all"):
    """Depth-dose curve from a ``[T-Deposit]`` with ``axis = z``.

    Returns ``(z_center_cm, value, relative_error)``. Use ``mesh = r-z`` with one radial bin
    (a large ``rmax`` gives the integral depth dose, a small one the central-axis dose).
    """
    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no 1D table found. The file is empty or incomplete (PHITS "
                         "stopped early?), or it is not an axis = z tally.")
    tab = t.tables[0]
    return tab.center, tab.value(part), tab.error(part)
```
### phitskit.tally.read_let_spectra

```python
def read_let_spectra(path, part="all"):
    """LET spectra from a ``[T-LET]`` with ``axis = let`` and a z mesh.

    Returns ``(z_lower, z_upper, let_center, spectra)``; ``spectra[k]`` is the dose per
    unit LET in depth bin ``k`` (``unit = 2``: MeV/(keV/um)/source).

    Both PHITS layouts are read:

    * the default (``samepage = part``): one page per depth bin, its depth given by the
      ``#   z = ( a - b )`` line;
    * ``samepage = z`` (as in PHITS's ``recommendation/ParticleTherapy``): one table whose
      columns are the depth bins, named by their lower edge.
    """
    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no LET tables found (empty or incomplete file?)")
    hdr = t.header
    try:
        zmin, zmax, nz = float(hdr["zmin"]), float(hdr["zmax"]), int(float(hdr["nz"]))
        edges = np.linspace(zmin, zmax, nz + 1)
    except (KeyError, ValueError):
        edges = None
    let = t.tables[0].center
    zl, zu, spec = [], [], []
    numeric_cols = all(_NUM_RE.fullmatch(name) for name, _, _ in t.tables[0].series())
    if numeric_cols and len(t.tables[0].series()) > 1:          # samepage = z
        for tab in t.tables:
            for name, v, _ in tab.series():
                lo = _num(name)
                zl.append(lo)
                spec.append(v)
        zl = np.array(zl)
        if edges is not None and len(zl) == nz:
            zu = edges[1:]
        else:
            step = np.diff(np.unique(zl)).min() if len(np.unique(zl)) > 1 else np.nan
            zu = zl + step
        return zl, np.asarray(zu, float), let, np.array(spec)
    for tab in t.tables:                                         # one page per depth bin
        rng = tab.page.get("z_range")
        zl.append(rng[0] if rng else np.nan)
        zu.append(rng[1] if rng else np.nan)
        spec.append(tab.value(part))
    if np.isnan(zl).any() and edges is not None and len(spec) == nz:
        zl, zu = list(edges[:-1]), list(edges[1:])
    return np.array(zl, float), np.array(zu, float), let, np.array(spec)
```
### phitskit.tally.dose_averaged_let

```python
@renamed_kwargs(let_centre="let_center")
def dose_averaged_let(let_center, spectra, let_width=None):
    """Dose-averaged LET, ``LET_d = ∫ L d(L) dL / ∫ d(L) dL``, for each spectrum."""
    L = np.asarray(let_center, float)
    w = np.gradient(L) if let_width is None else np.asarray(let_width, float)
    S = np.atleast_2d(spectra)
    num = (S * L * w).sum(1)
    den = (S * w).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)
```

(Page: https://rioagustian.github.io/phitskit/api/tally)

## Paths

### phitskit.paths.find_phits_path

```python
def find_phits_path(phits_path: str | os.PathLike | None = None) -> Path:
    """Return the PHITS root folder.

    Order of precedence: the explicit argument, the ``PHITSPATH`` environment
    variable, then a few common install locations.
    """
    candidates = []
    if phits_path:
        candidates.append(phits_path)
    if os.environ.get("PHITSPATH"):
        candidates.append(os.environ["PHITSPATH"])
    candidates.extend(_DEFAULT_ROOTS)
    for c in candidates:
        p = Path(c).expanduser()
        if (p / "sample").is_dir() or (p / "bin").is_dir():
            return p.resolve()
    raise FileNotFoundError(
        "PHITS root folder not found. Pass phits_path=... or set the PHITSPATH "
        "environment variable (e.g. C:/phits)."
    )
```
### phitskit.paths.mrcp_dir

```python
def mrcp_dir(phits_path: str | os.PathLike | None = None) -> Path:
    """Folder that holds ``MRCP-AM.*`` / ``MRCP-AF.*`` (``<PHITS>/sample/icrp/mrcp/phantoms``)."""
    d = find_phits_path(phits_path) / "sample" / "icrp" / "mrcp" / "phantoms"
    if not d.is_dir():
        raise FileNotFoundError(f"MRCP phantom folder not found: {d}")
    return d
```
### phitskit.paths.mrcp_files

```python
def mrcp_files(sex: str = "AM", phantom_dir: str | os.PathLike | None = None,
               phits_path: str | os.PathLike | None = None) -> dict[str, Path]:
    """Paths of the four MRCP files for ``sex`` = ``"AM"`` (male) or ``"AF"`` (female)."""
    sex = sex.upper()
    if sex not in ("AM", "AF"):
        raise ValueError("sex must be 'AM' or 'AF'")
    d = Path(phantom_dir).expanduser() if phantom_dir else mrcp_dir(phits_path)
    files = {ext: d / f"MRCP-{sex}.{ext}" for ext in ("node", "ele", "cell", "material")}
    missing = [str(p) for p in files.values() if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing MRCP files:\n  " + "\n  ".join(missing))
    return files
```
### phitskit.paths.cache_dir

```python
def cache_dir() -> Path:
    """Per-user cache folder for the binary (.npz) copy of the phantom mesh."""
    base = os.environ.get("PHITSKIT_CACHE") or (
        os.environ.get("LOCALAPPDATA") if os.name == "nt" else None
    ) or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    d = Path(base) / "phitskit"
    d.mkdir(parents=True, exist_ok=True)
    return d
```

(Page: https://rioagustian.github.io/phitskit/api/paths)

# 4. Example notebooks

## Notebook 01_MRCP_phantom_visualisation

### phitskit — ICRP MRCP phantoms with PHITS and matplotlib

This notebook shows the first module of **phitskit**, a Python library coupled with
[PHITS](https://phits.jaea.go.jp/). It loads the **ICRP Publication 145 mesh-type reference
computational phantoms (MRCP)** directly from your PHITS installation and draws them with matplotlib:

1. Load the adult male (MRCP-AM) and adult female (MRCP-AF) tetrahedral phantoms
2. Organ/tissue table read from the PHITS `.cell` and `.material` files
3. Exact planar cuts (coronal, sagittal, transverse) through the tetrahedral mesh
4. Shaded 3D-like views with selectable tissues (skin, skeleton, internal organs)
5. 3D surfaces of individual organs
6. PHITS coupling: write a PHITS input for the phantom, run PHITS, and map a
   `[t-deposit]` organ-dose tally back onto the anatomy

> **Data notice.** The MRCP files are distributed with PHITS with ICRP approval and may
> **not** be redistributed. phitskit contains no phantom data; it reads the files from
> `<PHITSPATH>/sample/icrp/mrcp/phantoms`. Cite *ICRP Publication 145* when you publish
> results obtained with these phantoms.

#### 1. Setup

```python
# pip install phitskit
import os, time
import numpy as np
import matplotlib.pyplot as plt
import phitskit as pk

os.environ.setdefault("PHITSPATH", "C:/phits")   # your PHITS root folder
pk.use_style()                                    # serif fonts, inside ticks on all sides
print("phitskit", pk.__version__, "| PHITS root:", pk.find_phits_path())
```

#### 2. Load the phantoms

The first load parses the large `.node`/`.ele` text files (≈ 460 MB for AM) and writes a
binary cache, so every later load takes about a second.

```python
t0 = time.time()
am = pk.load_mrcp("AM")
af = pk.load_mrcp("AF")
print(f"loaded in {time.time() - t0:.1f} s")
print(am)
print(af)
```

##### Organ / tissue table

Each tetrahedron carries a PHITS universe number, which equals the organ ID, the cell number,
and the material number. Names and densities come from the `.material` file, and volumes from
`VOL=` in the `.cell` file. phitskit also assigns every organ to an anatomical tissue group,
which is used for coloring.

```python
tab = am.organ_table()
tab.head(12)
```

```python
# Mass by tissue group, AM vs AF (kg)
summary = (am.organ_table().groupby("group")["mass_g"].sum().rename("AM")
           .to_frame().join(af.organ_table().groupby("group")["mass_g"].sum().rename("AF"))
           / 1000).sort_values("AM", ascending=False).round(2)
print(f"Total mass  AM = {summary.AM.sum():.1f} kg,  AF = {summary.AF.sum():.1f} kg")
summary
```

```python
# Check: mesh volumes computed from the tetrahedra vs. VOL= in the PHITS .cell file
v_mesh = am.mesh.tag_volumes()
rel = [abs(v_mesh[u] - o.volume) / o.volume for u, o in am.organs.items() if o.volume]
print(f"max relative difference over {len(rel)} organs: {max(rel):.2e}")
```

#### 3. Exact planar cuts

`plot_slice` intersects every tetrahedron with the plane and fills the resulting
triangles/quadrilaterals, so the cut is exact geometry, not a voxelized approximation.
Coordinates follow the MRCP convention: **+x = phantom's left, +y = posterior, +z = superior**.

```python
fig = am.plot_orthogonal(point=(0.0, 0.0, 30.0))
fig.suptitle("MRCP-AM: coronal, sagittal and transverse cuts through (0, 0, 30) cm", y=0.98)
plt.show()
```

```python
fig = af.plot_orthogonal(point=(-3.0, 0.0, 30.0))
fig.suptitle("MRCP-AF: cuts through (-3, 0, 30) cm", y=0.98)
plt.show()
```

##### Transverse series from head to thigh

```python
levels = [77.7, 60, 46, 30, 6, -15]
labels = ["Head (eyes)", "Neck (thyroid)", "Thorax (heart)", "Upper abdomen", "Pelvis (bladder)", "Thigh"]
fig, axs = plt.subplots(2, 3, figsize=(14, 7.5))
for ax, z, lab in zip(axs.ravel(), levels, labels):
    am.plot_slice("z", z, ax=ax, legend=False, title=False)
    ax.set_title(f"{lab}, z = {z} cm")
plt.tight_layout()
plt.show()
```

##### Color by individual organ

`color_by="organ"` gives every organ ID its own color. This shows the fine sub-structure of
the MRCP, such as the eye-lens layers, airway wall layers and the separate bone regions.

```python
fig, axs = plt.subplots(1, 2, figsize=(12, 6))
am.plot_slice("x", 3.5, ax=axs[0], color_by="organ", legend=False)
axs[0].set_xlim(-12, 12); axs[0].set_ylim(55, 89)
axs[0].set_title("Sagittal cut through the left eye, x = 3.5 cm")
am.plot_slice("z", 77.7, ax=axs[1], color_by="organ", legend=False)
axs[1].set_xlim(-10, 10); axs[1].set_ylim(4, -12)
axs[1].set_title("Transverse cut through the eyes, z = 77.7 cm")
plt.tight_layout()
plt.show()
```

#### 4. Shaded 3D-like views

`plot_projection` renders the outer surface of any selection of tissues: an orthographic
z-buffer of the selection's boundary triangles, shaded with the true surface normals.
Remove outer tissues to reveal the anatomy underneath.

```python
outer = ["skin", "muscle", "adipose/RST", "breast", "lymph_nodes", "air"]
skeleton = ["cortical_bone", "spongiosa", "medullary_cavity", "cartilage", "teeth"]

fig, axs = plt.subplots(1, 4, figsize=(16, 9.5))
am.plot_projection("front", ax=axs[0], legend=False, title=False); axs[0].set_title("AM, skin")
am.plot_projection("front", ax=axs[1], exclude_groups=outer, legend=False, title=False)
axs[1].set_title("AM, organs and skeleton")
af.plot_projection("front", ax=axs[2], legend=False, title=False); axs[2].set_title("AF, skin")
af.plot_projection("front", ax=axs[3], exclude_groups=outer, title=False)
axs[3].set_title("AF, organs and skeleton")
plt.tight_layout()
plt.show()
```

```python
fig, axs = plt.subplots(1, 3, figsize=(14, 9.5))
am.plot_projection("left", ax=axs[0], include_groups=skeleton, legend=False, title=False)
axs[0].set_title("Skeleton, left view")
am.plot_projection("back", ax=axs[1], exclude_groups=outer + ["blood"], legend=False, title=False)
axs[1].set_title("Organs, back view")
am.plot_projection("front", ax=axs[2], exclude_groups=outer + skeleton + ["blood"], title=False)
axs[2].set_title("Soft-tissue organs, front view")
plt.tight_layout()
plt.show()
```

#### 5. 3D surfaces of individual organs

`plot_organ_3d` takes organ IDs, name patterns (regular expressions) or tissue-group names, and
draws the organ boundary with matplotlib's `Poly3DCollection`.

```python
fig = plt.figure(figsize=(13, 6))
ax1 = fig.add_subplot(1, 2, 1, projection="3d")
am.plot_organ_3d(["^Liver", "Kidney", "spleen", "pancreas", "Gall_bladder"], ax=ax1, azim=-70)
ax1.set_title("Liver, kidneys, spleen, pancreas, gall bladder")
ax2 = fig.add_subplot(1, 2, 2, projection="3d")
am.plot_organ_3d(["Lung", "Heart_wall"], ax=ax2, azim=-60, alpha=0.9)
ax2.set_title("Lungs and heart wall")
plt.tight_layout()
plt.show()
```

#### 6. Coupling with PHITS

##### 6.1 Write a PHITS input for the phantom
`write_mrcp_input` builds a ready-to-run input that loads the phantom from your PHITS folder,
using absolute `infl:` and `tfile=` paths, so it can run from any working folder.
Modes: `"gshow"` (geometry plot), `"3dshow"`, or `"dose"` (organ-dose `[t-deposit]`, region mesh).

```python
work = os.path.join(os.getcwd(), "phits_runs")
inp = pk.write_mrcp_input(os.path.join(work, "MRCP-AM_dose.inp"), sex="AM", phantom=am,
                          mode="dose", maxcas=100000, maxbch=10)
print(inp)
text = open(inp).read()
head, tail = text.split("[ Cell ]")
print(head + "[ Cell ]\n   ... copied from MRCP-AM.cell, tfile= made absolute ...\n")
print(tail[tail.index("[ T-Deposit ]"):])
```

##### 6.2 Run PHITS (on your own computer)
On Windows, `run_phits` uses `workbench/task/win/run_phits_no_pause.ps1` from the PHITS folder.
Loading the phantom from `.ele`/`.node` takes roughly half an hour. Run once with `itetra=2`
to write `Tetra.bin`, then use `itetra=1` to reload in a few minutes.

```python
RUN_PHITS = False          # set True to run the calculation from this notebook
if RUN_PHITS:
    res = pk.run_phits(inp)
    tally_file = os.path.join(work, "MRCP-AM_dose_reg.out")
else:                      # use the result shipped with the PHITS MRCP sample instead
    tally_file = pk.find_phits_path() / "sample/icrp/mrcp/External/result/Dose_MRCP-AM_reg.out"
print(tally_file)
```

##### 6.3 Map the organ-dose tally onto the anatomy
`read_tdeposit_reg` returns `{region: (dose, relative error)}`. In the MRCP inputs the region
number equals the organ ID, so the doses map straight onto the mesh.

The PHITS sample tally used here comes from only 10,000 photon histories (1 MeV, isotropic point
source 1 m anterior), so most organ doses have relative errors above 50%. The map shows the
workflow, not converged dosimetry. Increase `maxcas`×`maxbch` for real results. Organs that scored no dose are drawn in gray.

```python
tally = pk.read_tdeposit_reg(tally_file)
dose = pk.values_from_tally(tally)            # organs with non-zero dose
err = np.array([tally[u][1] for u in dose])
print(f"{len(dose)} organs with dose > 0; median relative error = {np.median(err):.2f}")

fig, axs = plt.subplots(1, 2, figsize=(12, 9))
am.plot_slice("y", 0.0, ax=axs[0], color_by="value", values=dose, log=True, cmap="viridis",
              value_label="Absorbed dose (Gy per source photon)")
am.plot_projection("front", ax=axs[1], color_by="value", values=dose, log=True, cmap="viridis",
                   exclude_groups=["skin", "muscle", "adipose/RST", "breast", "air"],
                   value_label="Absorbed dose (Gy per source photon)")
axs[0].set_title("Organ dose, coronal cut y = 0")
axs[1].set_title("Organ dose, front view (outer tissues removed)")
plt.tight_layout()
plt.show()
```

#### Next steps
- Read `[t-deposit]`/`[t-track]` **xyz-mesh** outputs and overlay them on the cuts
- Tetra-mesh sources (`s-type = 24`) placed in a chosen organ for internal dosimetry
- Effective dose with the ICRP 103 tissue weighting factors

*Reference: ICRP, 2020. Adult Mesh-type Reference Computational Phantoms. ICRP Publication 145. Ann. ICRP 49(3).*

## Notebook 02_ICRP110_voxel_vs_MRCP

### phitskit — ICRP 110 voxel phantoms, and voxel vs. MRCP

PHITS ships both ICRP adult reference phantoms in `<PHITSPATH>/sample/icrp`:

| | ICRP Publication 110 **voxel** | ICRP Publication 145 **mesh (MRCP)** |
|---|---|---|
| PHITS folder | `sample/icrp/voxel` | `sample/icrp/mrcp` |
| Geometry | repeated lattice (`lat=1`) of one voxel | tetrahedral mesh (`LAT=3`, `tfile=`) |
| Files | `male.inp` + `male-lattice.inp` (AF: `female*`) | `MRCP-AM.node/.ele/.cell/.material` |
| Organ IDs | cells/universes 1–141 | universes 100–14000 |

phitskit gives both the **same API**: `pk.load_voxel(...)` and `pk.load_mrcp(...)` return phantoms with
identical `organ_table`, `plot_slice`, `plot_orthogonal`, `plot_projection` and `plot_organ_3d` methods.
`pk.load_phantom(kind, sex)` chooses between them.

> **Data notice.** Both phantom sets are distributed with PHITS with ICRP approval and may **not** be
> redistributed. phitskit reads them from your PHITS folder. Cite *ICRP Publication 110* (voxel) or
> *ICRP Publication 145* (MRCP) when you publish.

#### 1. Setup

```python
import os, re, time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import phitskit as pk

os.environ.setdefault("PHITSPATH", "C:/phits")   # your PHITS root folder
pk.use_style()
print("phitskit", pk.__version__, "| PHITS root:", pk.find_phits_path())
```

#### 2. Load the voxel phantoms
The lattice text (≈ 7–15 million numbers) is read once and cached as a compressed binary file.

```python
t0 = time.time()
vam = pk.load_voxel("AM")
vaf = pk.load_voxel("AF")
print(f"loaded in {time.time() - t0:.1f} s")
print(vam)
print(vaf)
```

```python
vam.organ_table().head(12)
```

```python
# Check: voxel-counted organ volumes vs. the [Volume] section that PHITS uses (male.inp / female.inp)
def phits_volume_section(inp):
    lines = open(inp).read().splitlines()
    i = next(k for k, l in enumerate(lines) if re.match(r"^\s*\[\s*Volume\s*\]", l, re.I))
    out = {}
    for l in lines[i + 2:]:
        t = l.split()
        if not t or l.lstrip().startswith("["):
            break
        out[int(t[0])] = float(t[1])
    return out

for ph in (vam, vaf):
    ref = phits_volume_section(ph.files["inp"])
    rel = [abs(o.volume - ref[u]) / ref[u] for u, o in ph.organs.items() if ref.get(u, 0) > 0]
    mass = sum(o.mass for o in ph.organs.values()) / 1000
    print(f"{ph.label}: max relative volume difference {max(rel):.1e} over {len(rel)} organs, "
          f"total mass {mass:.2f} kg")
```

#### 3. Planar cuts
For voxels a cut is the plane of voxels that contains the requested coordinate, drawn without
interpolation. The AM voxels are 2.137 × 2.137 × 8.0 mm, so the coronal and sagittal cuts show the
8 mm slice thickness.

```python
fig = vam.plot_orthogonal(point=(0.0, 0.0, 30.0))
fig.suptitle("ICRP 110 AM voxel phantom: cuts through (0, 0, 30) cm", y=0.98)
plt.show()
```

```python
fig = vaf.plot_orthogonal(point=(-3.0, 0.0, 30.0))
fig.suptitle("ICRP 110 AF voxel phantom: cuts through (-3, 0, 30) cm", y=0.98)
plt.show()
```

#### 4. Shaded 3D-like views
The first voxel hit along each line of sight is shaded with normals from the smoothed depth map,
which softens the voxel staircase.

```python
outer = ["skin", "muscle", "adipose/RST", "breast", "lymph_nodes", "air"]
skeleton = ["cortical_bone", "spongiosa", "medullary_cavity", "cartilage", "teeth"]

fig, axs = plt.subplots(1, 4, figsize=(16, 9.5))
vam.plot_projection("front", ax=axs[0], legend=False, title=False); axs[0].set_title("AM, skin")
vam.plot_projection("front", ax=axs[1], exclude_groups=outer + ["blood"], legend=False, title=False)
axs[1].set_title("AM, organs and skeleton")
vaf.plot_projection("front", ax=axs[2], legend=False, title=False); axs[2].set_title("AF, skin")
vaf.plot_projection("front", ax=axs[3], exclude_groups=outer + ["blood"], title=False)
axs[3].set_title("AF, organs and skeleton")
plt.tight_layout()
plt.show()
```

```python
fig = plt.figure(figsize=(13, 6))
ax1 = fig.add_subplot(1, 2, 1, projection="3d")
vam.plot_organ_3d(["^Liver", "Kidney", "spleen", "pancreas"], ax=ax1, azim=-70)
ax1.set_title("AM voxel: liver, kidneys, spleen, pancreas")
ax2 = fig.add_subplot(1, 2, 2, projection="3d")
vam.plot_organ_3d(["^Lung", "Heart_wall"], ax=ax2, azim=-60)
ax2.set_title("AM voxel: lungs and heart wall")
plt.tight_layout()
plt.show()
```

#### 5. Voxel (ICRP 110) vs. mesh (ICRP 145)
The MRCP were built by converting the voxel phantoms into high-quality meshes. They keep the same
organ masses while resolving thin structures, such as skin and the walls of the airways and gut,
that the voxels cannot represent.

```python
mam = pk.load_mrcp("AM")
fig, axs = plt.subplots(1, 4, figsize=(16, 9.5))
vam.plot_slice("y", 0.0, ax=axs[0], legend=False, title=False); axs[0].set_title("Voxel AM, y = 0")
mam.plot_slice("y", 0.0, ax=axs[1], legend=False, title=False); axs[1].set_title("MRCP AM, y = 0")
vam.plot_projection("front", ax=axs[2], exclude_groups=outer + ["blood"], legend=False, title=False)
axs[2].set_title("Voxel AM, organs")
mam.plot_projection("front", ax=axs[3], exclude_groups=outer + ["blood"], title=False)
axs[3].set_title("MRCP AM, organs")
plt.tight_layout()
plt.show()
```

```python
fig, axs = plt.subplots(1, 2, figsize=(13, 5.5))
for ax, ph in zip(axs, (vam, mam)):
    ph.plot_slice("z", 78.0, ax=ax, color_by="organ", legend=False, title=False)
    ax.set_xlim(-10, 10); ax.set_ylim(6, -12)
    ax.set_title(f"{ph.label}: eyes, z = 78 cm")
plt.tight_layout()
plt.show()
```

Colors are assigned per organ ID within each phantom, so the same organ can differ in color between the two panels. In the voxel phantom the eye lens is only a few voxels across; the MRCP resolves the lens and the thin skin layer.

```python
# Mass by tissue group (kg): voxel vs. MRCP, adult male
def group_mass(ph):
    return ph.organ_table().groupby("group")["mass_g"].sum() / 1000

cmp_tab = pd.DataFrame({"Voxel AM": group_mass(vam), "MRCP AM": group_mass(mam)}).fillna(0)
cmp_tab["MRCP/voxel"] = cmp_tab["MRCP AM"] / cmp_tab["Voxel AM"].replace(0, np.nan)
cmp_tab.sort_values("MRCP AM", ascending=False).round(3)
```

Most groups agree within a few per cent. The large differences have clear causes:
- **Liver, spleen, kidneys, pancreas, GI tract (MRCP heavier):** the MRCP organs include their
  regional blood content (ICRP 145, Chapter 4). The voxel organs carry the ICRP 89 blood-free
  masses. For example, liver 1.80 kg + about 0.56 kg of blood = 2.36 kg.
- **Blood:** the MRCP models large arteries and veins explicitly, while the voxel "blood vessels"
  hold only part of that blood.
- **Airways:** the voxel ET/bronchi regions are thick voxelized volumes. The MRCP models the thin
  target layers (e.g. BB(10-35) µm), so its airway walls are much lighter.

#### 6. Choosing the phantom type in code
`load_phantom(kind, sex)` returns either type, so the same analysis runs on both.

```python
PHANTOM_KIND = "voxel"            # "voxel" (ICRP 110) or "mrcp" (ICRP 145)
ph = pk.load_phantom(PHANTOM_KIND, "AF", verbose=False)
ax = ph.plot_projection("left", include_groups=skeleton)
plt.show()
```

#### 7. PHITS input for the voxel phantom
`write_voxel_input` builds an input that pulls the organ cells, materials, colors and `[Volume]`
straight from your `male.inp`/`female.inp` with `infl:{file}[n1-n2]`, so no ICRP data are copied,
and it reads the lattice from `male-lattice.inp`. As in the PHITS sample, run once with
`ivoxel=2` to write the binary lattice file, then use `ivoxel=1` for fast reloads.

```python
work = os.path.join(os.getcwd(), "phits_runs")
inp = pk.write_voxel_input(os.path.join(work, "ICRP110-AM_dose.inp"), sex="AM",
                           mode="dose", maxcas=100000, maxbch=10, ivoxel=2)
print(open(inp).read())
```

```python
RUN_PHITS = False                 # set True to run on your computer
if RUN_PHITS:
    pk.run_phits(inp)                                       # writes ICRP110-AM-lattice.bin
    tally = pk.read_tdeposit_reg(os.path.join(work, "ICRP110-AM_dose_reg.out"))
    dose = pk.values_from_tally(tally, max_rel_err=0.2)     # Gy per source particle
    vam.plot_slice("y", 0, color_by="value", values=dose, log=True, cmap="viridis",
                   value_label="Absorbed dose (Gy/source)")
    plt.show()
```

*References: ICRP, 2009. Adult Reference Computational Phantoms. ICRP Publication 110. Ann. ICRP 39(2).
ICRP, 2020. Adult Mesh-type Reference Computational Phantoms. ICRP Publication 145. Ann. ICRP 49(3).*

## Notebook 03_ORNL_stylised_phantoms

### phitskit — ORNL stylized (mathematical) phantoms

The ORNL phantom family (Cristy & Eckerman 1987; Eckerman, Cristy & Ryman 1996) builds the body
and its organs from quadric surfaces: planes, ellipsoids, elliptical cylinders, cones and tori.
There are seven members: **newborn, 1, 5, 10, 15 years, adult female and adult male**.

phitskit **bundles their PHITS inputs**, converted from the MCNP-4B input files of
D. Krstić and D. Nikezić (Comput. Phys. Commun. 176 (2007) 33), which are free to use with
citation (see `phitskit/data/ornl/README.md`). It evaluates the surface/cell geometry directly
(combinatorial geometry: `p, s, sq, gq, c/z, kz, tz, ...`, `[Transform]`, `:` and `#`). Every
figure therefore shows the geometry PHITS transports through. The same `plot_*` API as for the
ICRP phantoms applies.

| | |
|---|---|
| Load | `pk.load_ornl("AMALE", ornl_dir=...)` or `pk.load_phantom("ornl", "AGE05")` |
| Names | `NEWB`, `AGE01`, `AGE05`, `AGE10`, `AGE15`, `AFEMALE`, `AMALE` (aliases: `"newborn"`, `5`, `"AF"`, `"AM"`, ...) |
| Files | bundled; or your own `<ornl_dir>/<NAME>/<NAME>_phits.inp` |
| PHITS input | `pk.write_ornl_input(...)` |

#### 1. Setup

```python
import os, time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import phitskit as pk

# None = the ORNL inputs bundled with phitskit; or a folder with NEWB/, Age01/, ..., AMALE/
ORNL_DIR = os.environ.get("ORNL_PHANTOMS")
pk.use_style()
print("phitskit", pk.__version__)
```

#### 2. Load the family
The first load voxelizes each geometry at 0.2 cm (4–40 s per phantom) to support 3D views and
volumes, then caches it. The voxelization also checks the geometry: every voxel must belong to
exactly one cell.

```python
t0 = time.time()
fam = {n: pk.load_ornl(n, ornl_dir=ORNL_DIR, verbose=False) for n in pk.ORNL_PHANTOMS}
print(f"loaded in {time.time() - t0:.1f} s\n")
rows = []
for n, p in fam.items():
    b = p.bounds
    rows.append(dict(phantom=n, description=pk.ORNL_PHANTOMS[n][1],
                     height_cm=round(np.ptp(p.centers("z")[p.labels.any(axis=(0, 1))]) + p.spacing[2], 1),
                     mass_kg=round(sum(o.mass for o in p.organs.values()) / 1000, 2),
                     organ_cells=len(p.organs), surfaces=len(p.model.surfaces),
                     overlapping_voxels=p.check["overlap_voxels"],
                     undefined_voxels=p.check["undefined_voxels"]))
pd.DataFrame(rows).set_index("phantom")
```

`height_cm` is the vertical extent of the body in the 0.2 cm voxelization. The masses come from
voxel volume × cell density.

```python
print(fam["AMALE"])
fam["AMALE"].organ_table().head(10)
```

#### 3. The family

```python
fig, axs = plt.subplots(1, 7, figsize=(18, 7), sharey=True)
for ax, (n, p) in zip(axs, fam.items()):
    p.plot_projection("front", ax=ax, legend=False, title=False)
    ax.set_title(pk.ORNL_PHANTOMS[n][1])
plt.tight_layout()
plt.show()
```

```python
inner = ["skin", "soft_tissue", "breast"]
fig, axs = plt.subplots(1, 4, figsize=(16, 9))
for ax, n in zip(axs, ["AGE01", "AGE10", "AFEMALE", "AMALE"]):
    fam[n].plot_projection("front", ax=ax, exclude_groups=inner, legend=(n == "AMALE"),
                           title=False)
    ax.set_title(f"{pk.ORNL_PHANTOMS[n][1]}: organs and skeleton")
plt.tight_layout()
plt.show()
```

#### 4. Planar cuts
For ORNL phantoms each cut is evaluated **directly from the surfaces** at `slice_resolution`
(default 0.1 cm), not taken from the voxelization.

```python
fig = fam["AMALE"].plot_orthogonal(point=(0.0, 0.0, 40.0))
fig.suptitle("ORNL adult male: cuts through (0, 0, 40) cm", y=0.98)
plt.show()
```

```python
fig, axs = plt.subplots(1, 3, figsize=(15, 5.5))
fam["AMALE"].plot_slice("z", 50, ax=axs[0], legend=False, title=False); axs[0].set_title("Adult male, z = 50 cm (heart)")
fam["AFEMALE"].plot_slice("z", 50, ax=axs[1], legend=False, title=False); axs[1].set_title("Adult female, z = 50 cm (breasts)")
fam["AGE05"].plot_slice("z", 20, ax=axs[2], legend=False, title=False, slice_resolution=0.05)
axs[2].set_title("5 years, z = 20 cm")
plt.tight_layout()
plt.show()
```

```python
fig = plt.figure(figsize=(13, 6))
ax1 = fig.add_subplot(1, 2, 1, projection="3d")
fam["AMALE"].plot_organ_3d(["liver", "kidney", "spleen", "pancreas", "stomach$"], ax=ax1, azim=-70)
ax1.set_title("Adult male: liver, kidneys, spleen, pancreas, stomach")
ax2 = fig.add_subplot(1, 2, 2, projection="3d")
fam["AMALE"].plot_organ_3d(["lung", "ventricle", "atrium"], ax=ax2, azim=-60)
ax2.set_title("Adult male: lungs and heart")
plt.tight_layout()
plt.show()
```

#### 5. Geometry audit
Because phitskit evaluates the same surfaces as PHITS, it can audit a converted input before any
transport run. There are three checks:

1. **Overlaps and gaps.** Every voxel must lie in exactly one cell (reported above).
2. **Volumes.** The organ volumes of the geometry are compared with the input's `[Volume]` section.
   This matters because PHITS uses `[Volume]` to convert deposited energy into dose
   (`[t-deposit] unit = 0`).
3. **Left/right symmetry.** Paired or midline organs that are strongly lopsided point to a sign or
   transform error.

##### 5.1 Overlaps

```python
for n, p in fam.items():
    print(f"{n:8s}", p.check["overlap_pairs"] or "no overlapping cells")
```

##### 5.2 Volume of the geometry ÷ `[Volume]` of the input

```python
ratio = pd.DataFrame({n: p.volume_check()["ratio"] for n, p in fam.items()})
ratio.insert(0, "organ", pd.Series({u: o.name for u, o in fam["AMALE"].organs.items()}))
ratio.loc[65, "organ"] = "breasts"
def color(v):
    if not isinstance(v, float) or np.isnan(v):
        return ""
    return "background-color: #f4c7c3" if (v < 0.8 or v > 1.25) else ""
ratio.round(2).style.map(color).format(precision=2)
```

How to read the table:

- A ratio that is the **same in every phantom** (legs about 0.75, trunk 0.70, head and neck 0.48,
  cranium 0.50 with the facial skeleton above 1) is systematic. Here the `[Volume]` entry covers a
  larger region than the cell, or the region split is defined differently. Doses in those cells
  should use the geometry volume.
- A ratio that is **far off in one phantom only** points to a geometry error in that input, such as a
  coefficient or sign typo in a surface card. The cell below lists these.

```python
typical = ratio.drop(columns="organ").median(axis=1)
flag = []
for n in fam:
    r = ratio[n] / typical
    for u in r.index[(r < 0.6) | (r > 1.6)]:
        flag.append(dict(phantom=n, id=u, organ=fam[n].organs[u].name,
                         geometry_cm3=round(fam[n].organs[u].volume, 2),
                         volume_card_cm3=fam[n].reference_volumes.get(u),
                         ratio=round(ratio.loc[u, n], 2),
                         typical_ratio=round(typical[u], 2)))
pd.DataFrame(flag).set_index(["phantom", "id"])
```

##### 5.3 Left/right symmetry

```python
# organs that ORNL models as symmetric pairs or on the midline (IDs are the same in all seven)
symmetric = {44: "thyroid", 45: "kidneys", 50: "adrenals", 17: "brain", 41: "spine",
             29: "rib cage", 28: "pelvis", 24: "arm bones", 21: "leg bones",
             15: "testes / ovaries"}
lr = pd.concat({n: p.left_right_check(min_volume=0.05)["left_over_right"] for n, p in fam.items()},
               axis=1)
lr = lr.reindex(list(symmetric)).rename(index=symmetric)
lr.round(2).style.map(lambda v: "background-color: #f4c7c3" if isinstance(v, float)
                      and (v > 1.25 or v < 0.8) else "").format(precision=2)
```

The table gives volume(left) ÷ volume(right). All are close to 1 except the adult-male
**thyroid**, whose left lobe is about 4 × the right one. The cause
is surface **130**. In the six other phantoms it is the exact mirror of surface 129
(D = +2, same G sign as 126/128/132, same K). In `AMALE_phits.inp` it reads
`gq 1 1 -0.0590516 2 0 0 -8 8 7.34563 212.437`, so G and K have the wrong sign. With
`G = +8, K = -212.437` the two lobes come out at 6.72 and 6.74 cm³. phitskit does not change your
input. Fix it there, then reload (the cache key includes the file content):

```python
M = fam["AMALE"].model
print("as written :", M.surfaces[129].params, "\n             ", M.surfaces[130].params)
fixed = M.surfaces[130].params.copy(); fixed[6], fixed[9] = -fixed[6], -fixed[9]
M.surfaces[130].params = fixed                     # in-memory test only
xs, ys, zs = np.arange(-3, 3, 0.05), np.arange(-7, -1, 0.05), np.arange(69.9, 75.1, 0.05)
vol = {"right (x<0)": 0, "left (x>0)": 0}
for z in zs:
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    m = M.evaluate(X, Y, np.full_like(X, z), cells=[44])[44]
    vol["right (x<0)"] += (m & (X < 0)).sum() * 0.05**3
    vol["left (x>0)"] += (m & (X > 0)).sum() * 0.05**3
print("thyroid lobes with the corrected surface 130:", {k: round(v, 2) for k, v in vol.items()})
fam["AMALE"] = pk.load_ornl("AMALE", ornl_dir=ORNL_DIR, verbose=False)   # back to the file as written
```

#### 6. Three generations of adult male phantoms
The ORNL stylized phantom (1980s), the ICRP 110 voxel phantom (2009) and the ICRP 145 mesh
phantom (2020), all drawn with the same function.

```python
os.environ.setdefault("PHITSPATH", "C:/phits")
vam, mam = pk.load_voxel("AM", verbose=False), pk.load_mrcp("AM", verbose=False)
fig, axs = plt.subplots(1, 3, figsize=(15, 9.5))
fam["AMALE"].plot_projection("front", ax=axs[0], exclude_groups=["skin", "soft_tissue"],
                             legend=False, title=False)
vam.plot_projection("front", ax=axs[1], legend=False, title=False,
                    exclude_groups=["skin", "muscle", "adipose/RST", "breast", "lymph_nodes", "air", "blood"])
mam.plot_projection("front", ax=axs[2], title=False,
                    exclude_groups=["skin", "muscle", "adipose/RST", "breast", "lymph_nodes", "air", "blood"])
for ax, t in zip(axs, ["ORNL stylized (Cristy & Eckerman)", "ICRP 110 voxel", "ICRP 145 mesh (MRCP)"]):
    ax.set_title(t)
plt.tight_layout()
plt.show()
```

#### 7. PHITS input
`write_ornl_input` re-uses the phantom's own `[Source]`, `[Material]`, `[Transform]`, `[Surface]`,
`[Cell]` and `[Volume]` sections with `infl:{file}[n1-n2]`, so a correction made in the phantom
file is picked up automatically. Pass `source=` to replace the source.

```python
work = os.path.join(os.getcwd(), "phits_runs")
inp = pk.write_ornl_input(os.path.join(work, "ORNL-AMALE_dose.inp"), "AMALE",
                          ornl_dir=ORNL_DIR, mode="dose", maxcas=100000, maxbch=10)
print(open(inp).read())
```

```python
RUN_PHITS = False                 # set True to run on your computer
if RUN_PHITS:
    pk.run_phits(inp)
    dose = pk.values_from_tally(pk.read_tdeposit_reg(os.path.join(work, "AMALE_phits_dose_reg.out")),
                                max_rel_err=0.2)
    fam["AMALE"].plot_slice("y", 0, color_by="value", values=dose, log=True, cmap="viridis",
                            value_label="Absorbed dose (Gy/source)")
    plt.show()
```

*References: M. Cristy and K.F. Eckerman, ORNL/TM-8381 (1987); K.F. Eckerman, M. Cristy and
J.C. Ryman, ORNL report (1996); ICRP Publications 110 (2009) and 145 (2020).*

## Notebook 05_interactive_3d

### phitskit — interactive 3D views

`plot_3d()` draws any phantom as a set of 3D surfaces you can handle with the mouse:

| Action | Mouse |
|---|---|
| Rotate | drag with the left button |
| Zoom | scroll wheel |
| Pan | drag with the right button |
| Hide or show a tissue | click its name in the legend (double-click: show only that one) |
| Identify an organ | hover over the surface |

It works in Jupyter (Notebook, Lab, VS Code). `fig.write_html("file.html")` saves a
stand-alone page that opens in any browser. It needs `plotly` and `scikit-image`:
`pip install "phitskit[interactive]"`.

> **ICRP phantoms.** An exported HTML file contains the phantom surfaces. For the ICRP 110 and
> 145 phantoms, whose redistribution is not allowed, keep such files to yourself. This notebook
> is stored with outputs only for the ORNL phantoms bundled with phitskit.

```python
import os
import phitskit as pk
print("phitskit", pk.__version__)
```

#### 1. ORNL adult male: organs inside a translucent skin

```python
am = pk.load_ornl("AMALE", verbose=False)
fig = am.plot_3d(exclude_groups=["soft_tissue"], opacity={"skin": 0.12}, resolution=0.9,
                 height=700)
fig.show()
```

#### 2. One color per organ, side view
`color_by="organ"` gives every organ its own trace and legend entry. `view=` sets the initial
camera: `"front"`, `"back"`, `"left"`, `"right"` or `"top"`.

```python
p5 = pk.load_ornl("AGE05", verbose=False)
fig = p5.plot_3d(exclude_groups=["skin", "soft_tissue", "cortical_bone"], color_by="organ",
                 view="left", resolution=0.7, height=650)
fig.show()
```

#### 3. Color by a value (for example a PHITS organ dose)
`color_by="value"` maps a number per organ onto a color scale, which is the 3D version of the
dose maps in notebook 01. Here the value is simply each organ's volume, for illustration.

```python
vols = {u: o.volume for u, o in am.organs.items()}
fig = am.plot_3d(include_groups=["liver", "kidneys", "spleen", "pancreas", "lungs", "heart", "brain/CNS"],
                 color_by="value", values=vols, log=True, cmap="Viridis",
                 value_label="organ volume (cm³)", height=650)
fig.show()
```

#### 4. ICRP phantoms (run on your own computer)
The same call works for the MRCP and voxel phantoms read from your PHITS installation. These
cells are kept without outputs on purpose.

```python
os.environ.setdefault("PHITSPATH", "C:/phits")
mam = pk.load_mrcp("AM")
fig = mam.plot_3d(exclude_groups=["muscle", "adipose/RST", "breast", "lymph_nodes", "air"],
                  opacity={"skin": 0.1}, resolution=0.6)
fig.show()
# fig.write_html("MRCP-AM_3d.html")     # for your own use only (ICRP terms)
```

```python
vaf = pk.load_voxel("AF")
vaf.plot_3d(include_groups=["cortical_bone", "spongiosa", "cartilage", "teeth"], view="left").show()
```

#### 5. Saving
```python
fig.write_html("ornl_amale_3d.html", include_plotlyjs="cdn")   # small file, needs internet
fig.write_html("ornl_amale_3d.html")                            # self-contained, about 4 MB larger
```
`resolution=` (cm) controls the level of detail. A smaller value gives more detail and a heavier
page.

## Notebook 06_BNCT_brain_tumor

### phitskit — BNCT: from the beam shaping assembly to a brain tumor

Boron neutron capture therapy (BNCT) in one notebook, with the Bayesian-optimized beam shaping
assembly (BSA) **R-0223**. The patient is the ORNL adult male, with a brain tumor.

1. The BSA: geometry and dimensions
2. The ready-made beam (dump) and its neutron spectrum
3. Depth dose in a tissue cylinder
4. The patient, the tumor (GTV, CTV, PTV) and the boron protocol
5. Preview the beam set-up before any run (beam angle, collision check)
6. One call per irradiation: `simulate_bnct`
7. Prescription, tumor doses and DVHs
8. Dose maps and organ doses
9. Organ peak doses and organ DVHs
10. Normal-tissue tolerance
11. Change the boron protocol without a new run
12. The dose report
13. Optional: the same tumor in the ICRP 145 mesh phantom (MRCP-AM), and a beam-angle scan

**Install:** `pip install "phitskit[notebook,interactive]"`. The `interactive` extra (plotly,
scikit-image) is needed for the 3D views in sections 1 and 5.

**PHITS is needed** for sections 3 and 6 onward. Sections 1, 2, 4 and 5 run without it.
Finished PHITS runs are stored in `phitskit_runs/` and loaded again instantly, so the whole
notebook can be rerun without repeating the simulations. The dump (275 MB) is
downloaded once, on first use.

> **Research and teaching only.** The numbers here are not a treatment plan.

#### 0. Setup

```python
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import phitskit as pk
# needs: pip install "phitskit[notebook,interactive]"   (plotly for the 3D views)

os.environ.setdefault("PHITSPATH", "C:/phits")
HISTORIES = None        # None: the whole dump (final results); e.g. 500_000 for a quick test
THREADS = None          # None: every logical core but two (pk.default_threads())
RUN_MRCP = False        # section 13: MRCP-AM runs take about 1 h
RUN_ANGLE_SCAN = False  # section 13: one PHITS run per beam angle
BSA = "R-0223"

pk.use_style()
print("phitskit", pk.__version__, "| threads:", THREADS or pk.default_threads())
pk.check_phits();
```

#### 1. The beam shaping assembly
R-0223 uses 30 MeV protons on a beryllium target. The BSA slows the neutrons down to the
epithermal range (0.5 eV to 10 keV), filters fast neutrons and photons, and collimates the beam.
`pk.load_bsa` returns the model, with every dimension adjustable.

```python
bsa = pk.load_bsa(BSA)
print(bsa.summary())
```

```python
bsa.plot()
plt.show()
```

The dimensions as a table (cm):

```python
bsa.dimensions()
```

Rotate, zoom and hide materials in 3D (needs `pip install "phitskit[interactive]"`):

```python
bsa.plot_3d().show()
```

#### 2. The ready-made beam: dump and neutron spectrum
The slow part, the protons through the target and the moderator, has already been run. A **dump**
holds every neutron and photon that leaves the exit face of the BSA, so a dose calculation in a
phantom starts at the beam port. `pk.load_dump` downloads it on first use and checks it.

```python
dump = pk.load_dump(BSA)
print(dump.summary())
```

```python
pk.plot_dump_spectra(dump, photon=True, title="Neutron and photon spectra at the beam port, per mA")
plt.show()
```

The neutron flux in the three energy ranges (cm⁻² s⁻¹ at 1 mA, averaged over the aperture), with
its relative statistical error. The IAEA recommends an epithermal flux above 5 × 10⁸ cm⁻² s⁻¹ at the
patient position.

```python
ranges = {"thermal (< 0.5 eV)": (0.0, 0.5e-6), "epithermal (0.5 eV - 10 keV)": (0.5e-6, 10e-3),
          "fast (> 10 keV)": (10e-3, np.inf)}
rows = {}
for label, (lo, hi) in ranges.items():
    f, err = dump.flux(lo, hi)
    rows[label] = f"{f * pk.PROTONS_PER_MA:.3g} ± {100 * err:.2f} %"
pd.Series(rows, name="neutron flux").to_frame()
```

The spectrum with the error of each bin, ready to export:

```python
sp = dump.spectrum()
sp.to_dataframe().dropna().head()
```

#### 3. Depth dose in a tissue cylinder
The beam on a simple phantom first: a 10 cm radius, 20 cm long tissue cylinder. The doses on the
axis are track-length kerma, split into boron (here 24 ppm), thermal neutron (nitrogen), fast
neutron (hydrogen) and photon dose.

```python
cyl = pk.simulate_dump(dump, pk.tissue_cylinder(radius=10, length=20), histories=HISTORIES,
                       threads=THREADS, verbose=False)
cyl.plot()
plt.show()
```

```python
cyl.to_dataframe().head()
```

#### 4. The patient, the tumor and the boron protocol
The ORNL adult male is bundled with phitskit. `tumor_sphere.at` places a spherical tumor at the
centroid of an organ. The **GTV** is the visible tumor, the **CTV** adds microscopic spread and the
**PTV** adds a set-up margin. All three are scoring volumes on a fine dose mesh; the phantom's
tissues stay as they are.

```python
ph = pk.load_ornl("AMALE")
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
print("tumor center (cm):", np.round(tum.center, 1))
pd.DataFrame({"radius_cm": tum.radii, "volume_cm3": tum.volumes}).round(2)
```

`pk.bnct_protocol` holds the boron concentrations and the weighting factors. The defaults are
common values for BPA in head-and-neck and brain BNCT: 25 ppm ¹⁰B in blood, tumor-to-blood ratio
3.5, CBE 1.3 (normal tissue) and 3.8 (tumor), RBE 3.2 for the nitrogen and hydrogen doses, 1.0 for
photons. Every value can be changed (section 11).

```python
proto = pk.bnct_protocol()
print(proto.describe())
print("\nUnit of the tumor doses:", proto.isoe_label(tumor=True))
```

#### 5. Preview the beam set-up
`pk.beam_setup` places the beam port exactly as `simulate_bnct` will, and runs no PHITS. It
also checks that the BSA does not cut into the body. A lateral beam on the brain hits the
shoulder:

```python
import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore", pk.beam_setup_warning)
    lateral = pk.beam_setup(BSA, ph, direction="+x", tumor=tum)
print(lateral)
lateral.plot(); plt.show()
```

`simulate_bnct` refuses such a set-up (`pk.bsa_collision_error`) before PHITS starts. The beam
**angle** (0 = from the front, 90 = from the phantom's left) and **tilt** (towards the head)
choose another direction. From above the side of the head the BSA clears the body:

```python
ANGLE, TILT = 60, 20
setup = pk.beam_setup(BSA, ph, angle=ANGLE, tilt=TILT, tumor=tum)
print(setup)
setup.plot(); plt.show()
```

```python
setup.plot_3d().show()
```

Scanning angles is quick, because nothing is simulated. The clearance is the smallest gap between the BSA and the body (negative: collision).

```python
rows = []
with warnings.catch_warnings():
    warnings.simplefilter("ignore", pk.beam_setup_warning)
    for angle in range(0, 360, 30):
        for tilt in (0, 20, 40):
            s = pk.beam_setup(BSA, ph, angle=angle, tilt=tilt, tumor=tum)
            rows.append({"angle": angle, "tilt": tilt, "clearance_cm": s.clearance,
                         "depth_cm": s.depth})
scan_setup = pd.DataFrame(rows)
scan_setup.pivot(index="angle", columns="tilt", values="clearance_cm").round(1)
```

#### 6. One call per irradiation
`simulate_bnct` writes the PHITS input (the PHITS BNCT recommendation, 1 ppm ¹⁰B added to every
organ material and scaled afterwards), runs PHITS on the dump, and reads the organ doses, the
tumor mesh, the organ dose mesh and the dose map. The run takes about 10 minutes on 18 threads
of a laptop with the whole dump.

```python
res = pk.simulate_bnct(dump, ph, angle=ANGLE, tilt=TILT, tumor=tum, histories=HISTORIES,
                       threads=THREADS, boron_method="scaled")
print(res.summary(proto))
```

#### 7. Prescription, tumor doses and DVHs
The irradiation time is set so that 90 % of the GTV receives 20 Gy-Eq (GTV D90), at the beam
current of the BSA. One PHITS run serves any prescription.

```python
PRESCRIPTION = 20.0     # Gy-Eq to GTV D90
minutes = res.prescription_time(PRESCRIPTION, proto, "GTV", "D90")
print(f"irradiation time: {minutes:.1f} min")
```

```python
res.target_table(proto, minutes=minutes).round(2)
```

```python
res.plot_dvh(proto, minutes=minutes, title=f"{BSA}: {minutes:.0f} min")
plt.show()
```

#### 8. Dose maps and organ doses
The weighted dose through the beam axis. With `tumor=True` every point is weighted as tumor
(tumor boron and CBE), which shows where the beam could treat; without it, as normal tissue.
The organ boundaries are outlined.

```python
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
res.plot_map("weighted", proto, tumor=True, ax=axes[0], title="Weighted as tumor")
res.plot_map("weighted", proto, ax=axes[1], title="Weighted as normal tissue")
plt.tight_layout(); plt.show()
```

```python
res.plot_organs(proto, n=12, minutes=minutes, title="Organs with the highest dose")
plt.show()
```

The organ doses for the prescribed time, with every component (Gy, or Gy-Eq for the weighted dose):

```python
res.table(proto, minutes=minutes).head(12)
```

```python
organs = ["brain", "skin", "skull-cranium", "facial_skeleton", "thyroid", "spine", "right_lung", "thymus"]
pd.Series({o: res.weighted_rate(o, proto) * minutes for o in organs},
          name="mean Gy-Eq").round(2).rename_axis("organ").to_frame()
```

#### 9. Organ peak doses and organ DVHs
BNCT is prescribed on the **peak** dose of the organs at risk (brain, mucosa, skin), and mean
organ doses hide peaks. The run also scores an organ dose mesh (24 cm cube, 0.5 cm bins) around
the tumor, which gives every organ in it a DVH.

```python
res.organ_dvh_table(proto, minutes=minutes).head(10).round(2)
```

```python
res.plot_organ_dvh(proto, minutes=minutes)
plt.show()
```

#### 10. Normal-tissue tolerance
`tolerance_check` compares the organ doses with single-session limits used in BNCT trials
(normal brain, oral mucosa, scalp), AAPM TG-101, QUANTEC and ICRP, and says what effect to expect
above each limit. `max_irradiation_time` gives the time at which the first limit is reached.

```python
t_max, limit = res.max_irradiation_time(proto)
print(f"prescription {minutes:.1f} min; first organ limit after {t_max:.1f} min "
      f"({limit['organ']} {limit['metric']} {limit['limit_GyEq']:g} Gy-Eq, {limit['source']})")
```

```python
chk = res.tolerance_check(proto, minutes=minutes)
chk[["organ", "metric", "dose_GyEq", "limit_GyEq", "ratio", "status", "basis", "effect"]].head(10)
```

```python
print(res.tolerance_report(proto, minutes=minutes))
```

#### 11. Change the boron protocol without a new run
The boron dose is scored per ppm and every weighting factor is applied afterwards, so boron
uptake, tumor-to-blood ratio and CBE/RBE can be varied freely. Here: the irradiation time and the
normal-brain mean dose for GTV D90 = 20 Gy-Eq, as the blood boron and the tumor-to-blood ratio
change.

```python
rows = []
for ppm in (15, 20, 25, 30, 35):
    for tb in (2.5, 3.5, 4.5):
        p = pk.bnct_protocol(blood_ppm=ppm, tumor_to_blood=tb)
        t = res.prescription_time(PRESCRIPTION, p, "GTV", "D90")
        rows.append({"blood_ppm": ppm, "T/B": tb, "minutes": t,
                     "brain_mean_GyEq": res.weighted_rate("brain", p) * t})
boron = pd.DataFrame(rows)
boron.pivot(index="blood_ppm", columns="T/B", values="brain_mean_GyEq").round(2)
```

```python
fig, ax = plt.subplots(figsize=(7, 4.3))
for tb, g in boron.groupby("T/B"):
    ax.plot(g.blood_ppm, g.brain_mean_GyEq, "o-", label=f"T/B {tb}")
ax.set_xlabel(r"Blood $^{10}$B (ppm)"); ax.set_ylabel("Normal brain, mean (Gy-Eq)")
ax.set_title(f"Normal-brain dose for GTV D90 = {PRESCRIPTION:g} Gy-Eq")
ax.legend(frameon=False)
plt.show()
```

A higher tumor-to-blood ratio shortens the irradiation and spares the normal brain; the blood concentration matters less, because the brain boron rises with it.

#### 12. The dose report
`res.report` writes the set-up, boron and weighting, tumor and organ-at-risk doses, normal-tissue
limits, dose components, calculation details and uncertainties in one Markdown file, following
IAEA *Advances in BNCT* (2023) section 12.6 and ICRU 83.

```python
text = res.report(proto, minutes=minutes, path="bnct_report_r_0223.md")
print(text[:3000])
```

#### 13. Optional: MRCP-AM and a beam-angle scan
The same tumor and beam in the ICRP 145 mesh phantom MRCP-AM (needs the ICRP 145 data in your
PHITS installation; about 1 hour). The detailed phantom has the organs the ORNL phantom
lacks, such as the oral mucosa and the eye lens.

```python
if RUN_MRCP:
    am = pk.load_mrcp("AM")
    tum_am = pk.tumor_sphere.at(am, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
    mrcp = pk.simulate_bnct(dump, am, angle=ANGLE, tilt=TILT, tumor=tum_am, histories=HISTORIES,
                            threads=THREADS, boron_method="scaled")
    t_am = mrcp.prescription_time(PRESCRIPTION, proto, "GTV", "D90")
    print(f"irradiation time: {t_am:.1f} min")
    display(mrcp.target_table(proto, minutes=t_am).round(2))
    mrcp.plot_map("weighted", proto, tumor=True); plt.show()
else:
    print("Set RUN_MRCP = True in the setup cell to run MRCP-AM.")
```

A beam-angle scan: one PHITS run per angle, the port aimed at the tumor every time. Set-ups where
the BSA would cut into the body are skipped, using the preview of section 5.

```python
if RUN_ANGLE_SCAN:
    rows = []
    clear = scan_setup[(scan_setup.tilt == TILT) & (scan_setup.clearance_cm > 0)]
    for angle in clear.angle:
        r = pk.simulate_bnct(dump, ph, angle=angle, tilt=TILT, tumor=tum,
                             histories=HISTORIES or 1_000_000, threads=THREADS, verbose=False,
                             boron_method="scaled")
        t = r.prescription_time(PRESCRIPTION, proto, "GTV", "D90")
        rows.append({"angle": angle, "minutes": t,
                     "brain_mean_GyEq": r.weighted_rate("brain", proto) * t,
                     "skin_mean_GyEq": r.weighted_rate("skin", proto) * t})
    display(pd.DataFrame(rows).set_index("angle").round(2))
else:
    print("Set RUN_ANGLE_SCAN = True in the setup cell to scan the beam angle.")
```

*References: IAEA, Advances in Boron Neutron Capture Therapy, CRCP-BOR-002 (Vienna, 2023);
ICRU Report 83 (2010); PHITS BNCT recommendation (2025); Ardana & Sardjono (2017) with the
Bayesian-optimized design R-0223.*

# 5. Internal source code

The rest of each module: helpers and constants that the API reference does not show.

## src/phitskit/_compat.py

```python
"""Old names kept as aliases: CamelCase classes and deprecated British spellings.

phitskit uses snake_case for every public name from 0.16.0 (:data:`CAMEL_CASE`) and American
spelling from 0.12.0 (``tumor``, ``center``, ``color``). The British names
still work for a while and emit a :class:`DeprecationWarning`.
"""
from __future__ import annotations

import functools
import warnings

#: CamelCase class names of phitskit < 0.16 -> the snake_case names. The old names stay as plain
#: aliases (the same class, no warning), so existing notebooks keep working.
CAMEL_CASE = {
    "ProtonBeam": "proton_beam",
    "WaterPhantom": "water_phantom",
    "BeamSetupWarning": "beam_setup_warning",
    "BSACollisionError": "bsa_collision_error",
    "BeamSetup": "beam_setup_result",
    "BSAMaterial": "bsa_material",
    "Segment": "bsa_segment",
    "Slab": "bsa_slab",
    "BSAModel": "bsa_model",
    "KansaiBSA": "kansai_bsa",
    "ArdanaSardjonoBSA": "r_0223_bsa",
    "BSAResult": "bsa_result",
    "BNCTProtocol": "bnct_protocol",
    "TumorSphere": "tumor_sphere",
    "BNCTDoseResult": "bnct_dose_result",
    "BraggMetrics": "bragg_metrics_result",
    "CSGModel": "csg_model",
    "BeamDump": "beam_dump",
    "DumpSpectrum": "dump_spectrum",
    "TissueCylinder": "tissue_cylinder",
    "DumpDoseResult": "dump_dose_result",
    "NeutronBeam": "neutron_beam",
    "OrganMesh": "organ_dose_mesh",
    "Organ": "organ",
    "ORNLPhantom": "ornl_phantom",
    "PhantomBase": "phantom_base",
    "MRCPPhantom": "mrcp_phantom",
    "PHITSRunError": "phits_run_error",
    "WaterResult": "water_result",
    "SOBPResult": "sobp_result",
    "BraggLibrary": "bragg_library",
    "SOBPPlan": "sobp_plan",
    "Table": "tally_table",
    "Map": "tally_map",
    "Tally": "tally_result",
    "TetMesh": "tet_mesh",
    "ToleranceLimit": "tolerance_limit",
    "VoxelPhantom": "voxel_phantom",
}

def _warn(old, new, stacklevel=3):
    warnings.warn(f"'{old}' is deprecated, use '{new}' (phitskit uses American spelling "
                  "since 0.12.0)", DeprecationWarning, stacklevel=stacklevel)

def renamed_kwargs(**old_to_new):
    """Accept old keyword names (``tumour=``) for the new ones (``tumor=``), with a warning."""
    def deco(func):
        @functools.wraps(func)
        def wrapper(*args, **kw):
            for old, new in old_to_new.items():
                if old in kw:
                    if new in kw:
                        raise TypeError(f"{func.__name__}() got both '{old}' and '{new}'")
                    _warn(f"{old}=", f"{new}=")
                    kw[new] = kw.pop(old)
            return func(*args, **kw)
        return wrapper
    return deco

def renamed_attribute(new: str, old: str):
    """A property ``old`` that reads (and, where allowed, writes) the attribute ``new``."""
    def fget(self):
        _warn(old, new)
        return getattr(self, new)

    def fset(self, value):
        _warn(old, new)
        object.__setattr__(self, new, value)

    return property(fget, fset, doc=f"Deprecated alias of ``{new}``.")

def deprecate_fields(cls, **old_to_new):
    """Give a (data)class the old field names as constructor keywords and attributes."""
    cls.__init__ = renamed_kwargs(**old_to_new)(cls.__init__)
    for old, new in old_to_new.items():
        setattr(cls, old, renamed_attribute(new, old))
    return cls

def deprecated_class(new_cls, old_name: str):
    """A subclass under the old name that warns when it is created."""
    def __init__(self, *args, **kw):
        _warn(old_name, new_cls.__name__)
        new_cls.__init__(self, *args, **kw)

    return type(old_name, (new_cls,), {"__init__": __init__, "__doc__":
                                       f"Deprecated alias of :class:`{new_cls.__name__}`.",
                                       "__module__": new_cls.__module__})
```

## src/phitskit/beam_setup.py

```python
"""Preview a BNCT irradiation set-up before running PHITS: where the beam goes.

:func:`beam_setup` places the beam exactly as :func:`phitskit.simulate_bnct` will, from the
same arguments (``angle``/``tilt`` or ``direction``, ``tumor``, ``gap``, ``position``), and
returns a :class:`beam_setup_result`. Its figures show the phantom, the tumor (GTV, CTV, PTV), the beam
port, the beam and the beam shaping assembly (BSA) behind the port:

>>> import phitskit as pk
>>> ph = pk.load_mrcp("AM")
>>> tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
>>> setup = pk.beam_setup("R-0223", ph, angle=60, tilt=20, tumor=tum)
>>> print(setup)                 # port position, depth of the target, BSA clearance
>>> setup.plot()                 # axial cut through the tumor, front and side views
>>> setup.plot_3d().show()       # interactive 3D: rotate, zoom, hide parts
>>> res = pk.simulate_bnct(pk.load_dump("R-0223"), ph, angle=60, tilt=20, tumor=tum)

The BSA is drawn as its envelope cylinder (static views) or its real layers (3D), and
:attr:`beam_setup_result.clearance` tells whether that cylinder would cut into the body, which a real
treatment cannot do: move the angle, the gap or the target then.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np

from ._compat import deprecate_fields, renamed_kwargs
from .bnct_dose import (tumor_sphere, _centers_and_points, _direction, _inside_body, _rotation,
                        _spec, aim_beam, beam_angles, beam_direction, organ_centroid)

__all__ = ["beam_setup_result", "beam_setup_warning", "bsa_collision_error", "beam_setup", "plot_beam_setup",
           "plot_beam_setup_3d"]

class beam_setup_warning(UserWarning):
    """The BSA would cut into the body, or the beam port is inside it."""

class bsa_collision_error(ValueError):
    """:func:`phitskit.simulate_bnct` refuses a set-up where the BSA cuts into the body."""

_BEAM = "#C0392B"
_BSA = "#5D6D7E"
_TUMOR = {"GTV": "#C0392B", "CTV": "#E67E22", "PTV": "#F1C40F"}

# --------------------------------------------------------------------------- beam and BSA
def _bsa_model(beam):
    """The BSA model behind ``beam`` (a name, BSA, bsa_result or dump), or None."""
    from .bnct import load_bsa

    for obj in (beam, getattr(beam, "bsa", None)):
        if obj is None:
            continue
        if hasattr(obj, "slabs"):
            return obj
        if hasattr(obj, "model") and callable(obj.model):
            return obj.model()
        if isinstance(obj, str) and obj:
            name = obj[4:] if obj.lower().startswith("bsa_") else obj
            try:
                return load_bsa(name).model()
            except ValueError:
                continue
    return None

def _port_radius(beam, model, radius):
    if radius is not None:
        return float(radius)
    r = getattr(beam, "port_radius", None)
    if r:
        return float(r)
    if model is not None:
        return float(model.port_radius)
    return 6.0

# beam_setup_result: see the API reference above

deprecate_fields(beam_setup_result, tumour="tumor")

# beam_setup: see the API reference above

def _scan(cen, p, position, d, model, span, entry=True):
    """``(t_entry, t_far, clearance)`` of one chunk of body elements (see :func:`beam_setup`)."""
    t_entry, clear = np.inf, np.inf
    if entry:
        qc = cen - position                       # skin entry as in aim_beam: elements whose
        tc = qc @ d                               # center is within 2 cm of the axis
        near = np.linalg.norm(qc - tc[:, None] * d, axis=1) <= 2.0
        if near.any():
            t_entry = float(((p[near] - position) @ d).min())
    q = p.reshape(-1, 3) - position
    t = q @ d
    t_far = float(t.max()) if len(t) else 0.0
    if span is not None and len(t):
        rho = np.linalg.norm(q - t[:, None] * d, axis=1)
        t0, t1 = span
        dr = np.maximum(rho - model.radius, 0.0)
        dz = np.maximum(np.maximum(t0 - t, t - t1), 0.0)
        inside = (dr == 0) & (dz == 0)
        if inside.any():
            depth_in = np.minimum(model.radius - rho[inside],
                                  np.minimum(t[inside] - t0, t1 - t[inside]))
            clear = -float(depth_in.max())
        else:
            clear = float(np.hypot(dr, dz).min())
    return t_entry, t_far, clear

def _surface_points(phantom, chunk=1_000_000):
    """``(centers, corners)`` chunks of the surface voxels of a voxel phantom: body voxels with
    at least one of their 26 neighbors outside the body. Cached on the phantom."""
    idx = getattr(phantom, "_pk_surface_idx", None)
    if idx is None:
        body = np.asarray(phantom.labels) > 0
        core = np.pad(body, 1, constant_values=False)
        for ax in range(3):                       # 3x3x3 erosion, one axis at a time
            n = core.shape[ax]
            sl = lambda a, b: tuple(slice(a, b) if i == ax else slice(None) for i in range(3))
            core = np.concatenate([np.zeros_like(core[sl(0, 1)]),
                                   core[sl(0, n - 2)] & core[sl(1, n - 1)] & core[sl(2, n)],
                                   np.zeros_like(core[sl(0, 1)])], axis=ax)
        idx = np.argwhere(body & ~core[1:-1, 1:-1, 1:-1])
        try:
            phantom._pk_surface_idx = idx
        except AttributeError:
            pass
    sp, o = np.asarray(phantom.spacing, float), np.asarray(phantom.origin, float)
    corners = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    for s in range(0, len(idx), chunk):
        lo = o + idx[s:s + chunk] * sp
        yield lo + 0.5 * sp, lo[:, None, :] + corners[None] * sp

# plot_beam_setup: see the API reference above

# plot_beam_setup_3d: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
BeamSetupWarning = beam_setup_warning
BSACollisionError = bsa_collision_error
BeamSetup = beam_setup_result
```

## src/phitskit/bnct.py

```python
"""Beam shaping assemblies (BSA) for accelerator-based BNCT, written as PHITS inputs.

First model: the BSA of the **Kansai BNCT Medical Center**, Osaka Medical and Pharmaceutical
University (Sumitomo Heavy Industries NeuCure system, C-BENS type: 30 MeV, 1 mA protons from
the HM-30 cyclotron on a beryllium target).

>>> import phitskit as pk
>>> bsa = pk.load_bsa("kansai")                    # = pk.kansai_bsa()
>>> bsa.dimensions()                               # every dimension, with its source
>>> bsa.plot()                                     # x-z section of the materials
>>> inp = pk.write_bsa_input("runs/kansai.inp", bsa)
>>> res = pk.simulate_bsa(bsa, histories=2_000_000)  # write, run PHITS, read the port spectrum
>>> res.summary(); res.plot_spectrum()

Geometry
--------
The beam travels along **+z**. ``z = 0`` is the exit face of the fixed collimator; the beam port
(where the patient is placed) is at ``z = collimator_extension``. All parts are coaxial
cylinders and annuli, so the assembly is a tiling of the (r, z) plane: axial *slabs*, each split
radially into *segments*. Only ``cz``, ``pz`` and ``so`` surfaces are used, and every cell is a
plain intersection of surface senses (no ``#`` complements).

Sources of the dimensions
-------------------------
The manufacturer has not published the BSA drawings ("the neutron and gamma-ray spectra cannot
be made available ... due to commercial reasons", Hu et al. 2022). What is published:

* 30 MeV, 1 mA protons; Be target thinner than the 5.8 mm proton range, 5.5 mm; protons stop in
  the cooling water behind it (IAEA CRCP-BOR-002 (2023) Table 2 and Annex XI).
* Target diameter 190 mm, water-cooled (Mitsumoto et al., Cyclotrons 2010, FRM2CCO04).
* Layer order Be | cooling water | Pb | Fe | Al | CaF2 | Al | Cd | Pb (gamma shield) |
  collimator; Pb reflector around the moderator; polyethylene outer shield
  (IAEA CRCP-BOR-002 Fig. X-1 and Fig. XI-2).
* Collimator of polyethylene with natural LiF, mass ratio 50/50 (Hu et al., Med. Phys. 49
  (2022) 6609; Mitsumoto 2010). Kansai collimators: 0 cm long with 100, 120, 150 mm
  apertures; 5 cm and 10 cm long with a 120 mm aperture (IAEA CRCP-BOR-002 Table X-1).
* The BSA exit (Pb surface) 8 cm upstream of the collimator exit (source plane at
  z = -8 cm in Hu et al. 2022).
* Measured epithermal flux 1.2e9 /cm²/s at the port (Tanaka et al., Appl. Radiat. Isot. 69
  (2011) 1642); fast-neutron dose per epithermal fluence 6.6e-13 Gy cm² (IAEA Table 27).

Every other dimension was **estimated** by scaling IAEA Fig. X-1 (the Kansai BSA drawing),
using the 12 cm collimator aperture and the 19 cm target as rulers (about 0.11 cm per pixel of
a 200 dpi rendering, roughly +/- 1 cm), or **assumed** where the drawing does not show it.
:meth:`kansai_bsa.dimensions` lists the status of each one. Treat the model as a realistic
C-BENS-type BSA, not as the manufacturer's design; check its port spectrum against the
published beam characteristics before relying on absolute numbers.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass, field, fields
from pathlib import Path

import numpy as np

from .naming import label_dict

__all__ = ["bsa_material", "bsa_segment", "bsa_slab", "bsa_model", "kansai_bsa", "BSA_MODELS", "load_bsa",
           "write_bsa_input", "simulate_bsa", "bsa_result", "read_port_spectrum",
           "PROTONS_PER_MA", "BSA_MATERIALS", "BEAM_LIMITS", "kerma_constant",
           "r_0223_bsa", "read_beam_quantities"]

PROTONS_PER_MA = 6.241509074e15     # protons per second in 1 mA
THERMAL_MAX = 0.5e-6                # MeV, IAEA TECDOC-1223 groups
EPITHERMAL_MAX = 10.0e-3            # MeV
# dump record: kf x y z u v w e wt nocas nobch (PHITS manual, s-type = 17)
DUMP_IDS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 18, 19)
E_MAX = 40.0                        # MeV, top of every energy mesh (30 MeV p + Be gives < 29 MeV n)
_ATOMIC_MASS = {"H": 1.00794, "C": 12.0107, "N": 14.0067, "O": 15.9994}
_NA = 6.02214076e23

# BEAM_LIMITS: see the API reference above

# criterion key -> (name, symbol) shown in tables and summaries
_CRITERIA = {"phi_epi": ("epithermal flux φ_epi (1/cm²/s)", "φ_epi"),
             "th_epi": ("thermal / epithermal flux", "φ_th/φ_epi"),
             "J_phi": ("epithermal current / flux", "J/φ"),
             "Df_phi": ("fast-neutron dose / flux (Gy cm²)", "D_f/φ"),
             "Dg_phi": ("gamma dose / flux (Gy cm²)", "D_γ/φ")}

# bsa_material: see the API reference above

def _fractions(partial):
    """Mass fractions from the partial densities of the predefined material database."""
    tot = sum(v for _, v in partial)
    return tuple((el, v / tot) for el, v in partial)

def _lif_pe(lif_mass_fraction=0.5):
    """Natural-LiF-loaded polyethylene (mass ratio LiF:PE), density from additive volumes."""
    lif = _fractions((("Li", 0.705087), ("F", 1.929913)))          # LiF, 2.635 g/cm3
    pe = _fractions((("H", 0.1350955), ("C", 0.8049045)))           # PE, 0.94 g/cm3
    w = lif_mass_fraction
    comp = tuple((el, w * f) for el, f in lif) + tuple((el, (1 - w) * f) for el, f in pe)
    dens = 1.0 / (w / 2.635 + (1 - w) / 0.94)
    return comp, dens

_LIFPE_COMP, _LIFPE_DENS = _lif_pe(0.5)

class _MaterialDict(label_dict):
    """Materials by name (``"Pb"``, ``"polyethylene"``). The match ignores case, and the keys
    of phitskit <= 0.14.4 (``"pe"``, ``"lifpe"``) are still found."""

    _OLD = {"pe": "polyethylene", "lifpe": "LiF-polyethylene"}

    def _resolve(self, key):
        if isinstance(key, str):
            key = self._OLD.get(key.lower(), key)
        return super()._resolve(key)

def material_key(name: str) -> str:
    """The key of :data:`BSA_MATERIALS` that ``name`` refers to; unknown names (and ``"void"``)
    are returned unchanged."""
    return BSA_MATERIALS.canonical(name) if name in BSA_MATERIALS else name

# Compositions and densities of the PHITS predefined material database
# (predefined_material.dat, PHITS manual appendix "Predefined materials").
BSA_MATERIALS = _MaterialDict({
    "Be": bsa_material("Be", "beryllium_target", 1.848, (("Be", 1.0),), "BERYLLIUM", "be.20t",
                      "#7FB3D5"),
    "water": bsa_material("water", "cooling_water", 1.0,
                         _fractions((("H", 0.1118983), ("O", 0.8881017))), "WATER", "lwtr.20t",
                         "#5DADE2"),
    "Pb": bsa_material("Pb", "lead", 11.35, (("Pb", 1.0),), "LEAD", None, "#4D5656"),
    "Fe": bsa_material("Fe", "iron", 7.874, (("Fe", 1.0),), "IRON", None, "#A04000"),
    "Al": bsa_material("Al", "aluminum", 2.6989, (("Al", 1.0),), "ALUMINUM", None, "#D5D8DC"),
    "CaF2": bsa_material("CaF2", "calcium_fluoride", 3.18,
                        _fractions((("F", 1.547576), ("Ca", 1.632424))), "CAF2", None, "#F7DC6F"),
    "Cd": bsa_material("Cd", "cadmium", 8.65, (("Cd", 1.0),), "CADMIUM",
                      None, "#8E44AD",
                      description="cadmium (thermal neutron filter)"),
    "polyethylene": bsa_material("polyethylene", "polyethylene", 0.93,
                      _fractions((("H", 0.1336583), ("C", 0.7963417))), "PE", "poly.20t",
                      "#F2F3F4"),
    "LiF-polyethylene": bsa_material("LiF-polyethylene", "LiF-polyethylene", _LIFPE_DENS,
                         _LIFPE_COMP, None, "poly.20t", "#82E0AA",
                      description="polyethylene + natural LiF (50/50 by mass)"),
    # materials of the R-0223 BSA (densities and compositions of the authors' input)
    "LiF": bsa_material("LiF", "lithium_fluoride", 2.635,
                       _fractions((("Li", 0.267275), ("F", 0.731667))), None, None, "#58D68D",
                      description="lithium fluoride (natural Li)"),
    "B4C": bsa_material("B4C", "boron_carbide", 2.52,
                       _fractions((("B", 0.782492), ("C", 0.217329))), None, None, "#6E2C00",
                      description="boron carbide (natural B)"),
    "PbF2": bsa_material("PbF2", "lead_fluoride", 7.55,
                        _fractions((("Pb", 207.2), ("F", 2 * 18.998403))), None, None, "#F0B27A"),
    "Bi": bsa_material("Bi", "bismuth", 9.78, (("Bi", 1.0),), None, None, "#48C9B0"),
    "tissue": bsa_material("tissue", "ICRU_soft_tissue", 1.0,
                          (("H", 0.101172), ("C", 0.111), ("N", 0.026), ("O", 0.761828)),
                          "TISSUEICRU", "lwtr.20t", "#F5B7B1",
                      description="ICRU four-component soft tissue (kerma only)"),
    "b10": bsa_material("b10", "boron-10", 1.0, (("10B", 1.0),), description="pure 10B (kerma only)"),
    "air": bsa_material("air", "air", 0.00120484,
                       _fractions((("C", 1.503641e-07), ("N", 0.0009099761),
                                   ("O", 0.0002792591), ("Ar", 1.545449e-05))), "AIR", None,
                       "#FBFCFC", gas=True),
})

# bsa_segment: see the API reference above

# bsa_slab: see the API reference above

# arguments of the beam set-up plots (pk.beam_setup(...).plot / .plot_3d), not of a BSA's
_SETUP_ONLY = {"plot": {"views", "window", "axes", "show_bsa", "figsize"},
               "plot_3d": {"show_bsa", "bsa_opacity", "include_groups", "exclude_groups",
                           "resolution"}}

def _check_bsa_kwargs(method, kw):
    """Raise a TypeError that points to the beam set-up for its arguments."""
    if not kw:
        return
    bad = sorted(kw)
    hint = ""
    if set(bad) & _SETUP_ONLY[method]:
        hint = (f". {', '.join(sorted(set(bad) & _SETUP_ONLY[method]))} belong(s) to the beam "
                f"set-up: setup = pk.beam_setup(bsa, phantom, ...); setup.{method}(...)")
    raise TypeError(f"BSA {method}() got unexpected argument(s) {', '.join(bad)}{hint}")

# bsa_model: see the API reference above

# --------------------------------------------------------------------------- Kansai BSA
_PUB, _EST, _ASM, _INF = "published", "estimated from IAEA Fig. X-1", "assumed", "inferred"

# kansai_bsa: see the API reference above

# --------------------------------------------------------------------------- R-0223 BSA
_AS = "design value (optimization study, Table S1)"
_AS_FIX = "fixed in the optimization study (PHITS input)"

# r_0223_bsa: see the API reference above

BSA_MODELS = {"kansai": kansai_bsa, "R-0223": r_0223_bsa}

# load_bsa: see the API reference above

# --------------------------------------------------------------------------- PHITS input
def _as_model(bsa) -> tuple:
    if isinstance(bsa, bsa_model):
        return bsa, None
    return bsa.model(), bsa

# kerma_constant: see the API reference above

_VR = ("importance", "wwg", "wwg-generate", "none")

# write_bsa_input: see the API reference above

# --------------------------------------------------------------------------- results
def _bin_fraction(lo, hi, a, b):
    """Fraction of each log-uniform bin [lo, hi] that lies in [a, b] (lethargy weighted)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    la, lb = np.log(max(a, 1e-300)), np.log(b) if np.isfinite(b) else np.inf
    llo, lhi = np.log(lo), np.log(hi)
    ov = np.clip(np.minimum(lhi, lb) - np.maximum(llo, la), 0, None)
    return ov / (lhi - llo)

# read_port_spectrum: see the API reference above

def _read_rows(path):
    """``(values, rel_errors)`` of the first table of a 1D tally (first data column)."""
    from .tally import read_tally

    t = read_tally(path)
    if not t.tables:
        raise ValueError(f"{path}: no table (PHITS stopped early?)")
    tab = t.tables[0]
    return tab.value(), tab.error()

# read_beam_quantities: see the API reference above

def _ratio(a, b):
    """(A/B, relative error) for independent tallies (r = sqrt(rA^2 + rB^2)). The error is
    ``nan`` when A is 0: nothing was counted, so its statistical error is unknown."""
    (va, ra), (vb, rb) = a, b
    if vb == 0:
        return float("nan"), float("nan")
    if va == 0:
        return 0.0, float("nan")
    return va / vb, math.sqrt(ra ** 2 + rb ** 2)

# bsa_result: see the API reference above

# simulate_bsa: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
BSAMaterial = bsa_material
Segment = bsa_segment
Slab = bsa_slab
BSAModel = bsa_model
KansaiBSA = kansai_bsa
ardana_sardjono_bsa = r_0223_bsa      # the name of phitskit <= 0.17
ArdanaSardjonoBSA = r_0223_bsa
BSAResult = bsa_result
```

## src/phitskit/bnct_dose.py

```python
"""BNCT dosimetry in any phitskit phantom, with a spherical tumor and its target volumes.

A beam from either beam shaping assembly (BSA: Kansai or R-0223)
irradiates an MRCP (ICRP 145), ICRP 110 voxel or ORNL stylized phantom. PHITS scores the absorbed
dose of every organ and, around an optional spherical tumor, a fine dose mesh, split into the
BNCT dose components. They are weighted with RBE and CBE factors for a boron uptake protocol
afterwards, without running PHITS again.

>>> import phitskit as pk
>>> ph = pk.load_mrcp("AF")                      # or pk.load_voxel("AM"), pk.load_ornl("AMALE")
>>> tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
>>> res = pk.simulate_bnct(pk.load_bsa("R-0223"), ph, direction="-z", tumor=tum)
>>> proto = pk.bnct_protocol()                    # 25 ppm blood, tumor/blood 3.5, ...
>>> res.target_table(proto)                      # GTV/CTV/PTV mean, D90, ... (Gy-Eq/min)
>>> t = res.prescription_time(20.0, proto, "GTV", "D90")    # minutes for D90 = 20 Gy-Eq
>>> res.table(proto, minutes=t)                  # organ doses for that irradiation
>>> res.plot_dvh(proto, minutes=t); res.plot_map("weighted", proto, tumor=True)

The beam
--------
``beam`` of :func:`simulate_bnct` can be

* a **dump** (phase-space) source at the exit face of the BSA: any object with a
  ``source(path, position=, direction=)`` method that writes the PHITS dump files and returns the
  ``[Source]`` lines, such as ``phitskit.beam_dump``, or the path of a saved dump (``.npz``). This
  is the accurate option: the angular, spatial and energy distributions of every neutron and
  photon are kept, and tallies are per source proton.
* a :class:`phitskit.bsa_result` (a finished :func:`phitskit.simulate_bsa` run): its port
  neutron and photon spectra become a **parallel disc beam** of the aperture radius.
* a BSA model (:func:`phitskit.load_bsa`): :func:`phitskit.simulate_bsa` is run (or loaded)
  first, then its spectra are used as above.

The parallel-beam fallback ignores the divergence of the real beam (``J/phi`` is about 0.7 to
0.8, not 1) and the neutrons scattered back by the collimator, so it overestimates the depth
penetration; use it for set-up and relative comparisons, and a dump for numbers.

Physics
-------
``[T-Deposit]`` with the ``mother`` parameter (PHITS >= 3.35, as in the PHITS BNCT
recommendation of 2025) and the kerma approximation (``negs = -1``, no electron transport):

=============  =================================================================================
``boron``      neutron kerma of B, i.e. 10B(n,alpha)7Li, **per ppm of 10B**
``nitrogen``   neutron kerma of N, mostly 14N(n,p)14C from thermal neutrons
``hydrogen``   neutron kerma of H, mostly recoil protons from fast and epithermal neutrons
``other``      neutron kerma of every other nucleus (O, C, P, Ca ...), weighted like hydrogen
``photon``     photon kerma (beam photons and capture gamma rays, mostly 1H(n,gamma) 2.2 MeV)
=============  =================================================================================

``other`` is nearly negligible and BNCT studies usually leave it out, so the doses do not count
it unless ``include_other=True`` (:func:`simulate_bnct`, or ``res.include_other = True`` on a
finished result). PHITS scores it in every run, so changing the option needs no new run.

The organ materials of the phantom get a uniform reference 10B concentration
(``boron_ref_ppm``, 1 ppm by default, too little to perturb the neutron field); the boron dose of
each organ is then scaled to the concentration of the protocol. One transport run serves any
concentration, tumor-to-blood ratio and CBE, but the neutrons that the real boron would absorb
stay in the field. That is ``boron_method="scaled"``. The default, ``"explicit"``, puts the real
concentrations of ``protocol`` in the organs and the tumor instead (:mod:`phitskit.boron`).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import warnings
import numpy as np

from .boron import BORON_METHODS, boron_loading
from ._compat import deprecate_fields, deprecated_class, renamed_kwargs
from .naming import display_label, label_key

__all__ = ["BNCT_COMPONENTS", "bnct_protocol", "bnct_dose_result", "tumor_sphere", "TumourSphere", "aim_beam",
           "beam_direction", "beam_angles",
           "organ_centroid", "bnct_source", "spectrum_source", "write_bnct_input",
           "write_bnct_mrcp_input", "read_bnct_doses", "simulate_bnct", "simulate_bnct_mrcp"]

PROTONS_PER_MA = 6.241509074e15

# BNCT_COMPONENTS: see the API reference above
# fixed categorical order (validated default palette, slots 1-5)
COMPONENT_COLORS = {"boron": "#257de0", "nitrogen": "#f47230", "hydrogen": "#00b894",
                    "other": "#f2a600", "photon": "#ee7fac"}
_TITLE_TAG = "(phitskit BNCT dose)"

# --------------------------------------------------------------------------- protocol
def _match(table: dict, organ, default):
    """Value for ``organ`` from ``table`` keyed by organ ID, organ name, a part of the name, or
    tissue group (in that order of priority)."""
    if not table:
        return default
    keys = {(label_key(k) if isinstance(k, str) else k): v for k, v in table.items()}
    if organ.id in keys:
        return keys[organ.id]
    name = label_key(organ.name)
    if name in keys:
        return keys[name]
    parts = [(k, v) for k, v in keys.items() if isinstance(k, str) and k in name
             and k != label_key(organ.group)]
    if parts:
        return max(parts, key=lambda kv: len(kv[0]))[1]       # the longest (most specific) part
    return keys.get(label_key(organ.group), default)

# bnct_protocol: see the API reference above

deprecate_fields(bnct_protocol, tumour_to_blood="tumor_to_blood", cbe_tumour="cbe_tumor")

# --------------------------------------------------------------------------- geometry helpers
def _direction(direction) -> np.ndarray:
    if isinstance(direction, str):
        d = direction.strip().lower()
        axis = {"x": 0, "y": 1, "z": 2}
        if d.lstrip("+-") not in axis:
            raise ValueError("direction must be '+x', '-x', '+y', '-y', '+z', '-z' or a vector")
        v = np.zeros(3)
        v[axis[d.lstrip("+-")]] = -1.0 if d.startswith("-") else 1.0
        return v
    v = np.asarray(direction, float)
    if v.shape != (3,) or not np.linalg.norm(v) > 0:
        raise ValueError("direction must be a non-zero vector of three numbers")
    return v / np.linalg.norm(v)

# beam_direction: see the API reference above

# beam_angles: see the API reference above

def _resolve_direction(direction, angle=None, tilt=None):
    """``direction``, or the vector of ``angle``/``tilt`` when either is given."""
    if angle is None and tilt is None:
        return direction
    return beam_direction(angle or 0.0, tilt or 0.0)

def _rotation(direction) -> np.ndarray:
    """Rotation matrix that turns +z into ``direction``."""
    v = _direction(direction)
    c = v[2]
    if c > 1 - 1e-14:
        return np.eye(3)
    if c < -1 + 1e-14:
        return np.diag([1.0, -1.0, -1.0])
    k = np.array([-v[1], v[0], 0.0])                                   # z cross v
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)

def _trcl(position, direction) -> str:
    """PHITS ``trcl`` (M = 1: x' = B x + O) moving the local +z beam to ``position``."""
    R = _rotation(direction)
    b = " ".join(f"{c:.10g}" for c in R.T.ravel() + 0.0)              # B1..B9 = columns of R
    p = np.asarray(position, float)
    return f"{p[0]:.8g} {p[1]:.8g} {p[2]:.8g} {b} 1"

def _organ_ids(phantom, target) -> list[int]:
    if isinstance(target, (int, np.integer)):
        return [int(target)]
    if isinstance(target, str):
        k = label_key(target)
        ids = [i for i, o in phantom.organs.items() if label_key(o.name) == k]
        ids = ids or [i for i, o in phantom.organs.items() if label_key(o.group) == k]
        ids = ids or [i for i, o in phantom.organs.items() if k in label_key(o.name)]
        if not ids:
            raise KeyError(f"no organ or tissue group matches {target!r}")
        return ids
    return [int(t) for t in target]

def _centers_and_points(phantom, ids=None, chunk=1_000_000):
    """Yield ``(centers, vertices)`` chunks of the body (or of organs ``ids``): tetrahedra of a
    mesh phantom (vertices ``(n, 4, 3)``) or voxels of a voxel phantom (``(n, 8, 3)`` corners)."""
    if hasattr(phantom, "mesh"):
        mesh = phantom.mesh
        sel = np.arange(len(mesh.tets)) if ids is None else np.flatnonzero(np.isin(mesh.tags, ids))
        for s in range(0, len(sel), chunk):
            p = mesh.nodes[mesh.tets[sel[s:s + chunk]]]
            yield p.mean(axis=1), p
        return
    lab = phantom.labels
    mask = lab > 0 if ids is None else np.isin(lab, ids)
    idx = np.argwhere(mask)
    sp, o = np.asarray(phantom.spacing, float), np.asarray(phantom.origin, float)
    corners = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    for s in range(0, len(idx), chunk):
        lo = o + idx[s:s + chunk] * sp
        yield lo + 0.5 * sp, lo[:, None, :] + corners[None] * sp

# organ_centroid: see the API reference above

# aim_beam: see the API reference above

def _skin_t(phantom, point, d, radius=2.0, chunk=1_000_000) -> float:
    """Distance along ``d`` from ``point`` to the body surface on the axis (the most upstream
    vertex of the elements within ``radius`` cm of the axis; negative = upstream)."""
    point = np.asarray(point, float)
    t_min = np.inf
    for cen, p in _centers_and_points(phantom, None, chunk):
        cen = cen - point
        t = cen @ d
        m = np.linalg.norm(cen - t[:, None] * d, axis=1) <= radius
        if m.any():
            t_min = min(t_min, float(((p[m] - point) @ d).min()))
    if not np.isfinite(t_min):
        raise ValueError(_miss_message(phantom, point, d))
    return t_min

def _miss_message(phantom, point, d) -> str:
    """Why a beam axis through ``point`` along ``d`` meets no part of the body."""
    def xyz(v):
        return "(" + ", ".join(f"{c:.4g}" for c in np.asarray(v, float) + 0.0) + ")"

    lo, hi = np.asarray(phantom.bounds, float)
    span = ", ".join(f"{a} {l:.1f} to {h:.1f}" for a, l, h in zip("xyz", lo, hi))
    outside = [a for a, c, l, h in zip("xyz", point, lo, hi) if not l <= c <= h]
    where = f" The point is outside this range in {' and '.join(outside)}." if outside else ""
    return (f"the beam axis misses the phantom: it passes through {xyz(point)} cm along "
            f"{xyz(d)}, and the phantom spans {span} cm.{where} To place a tumor in an organ, "
            "use pk.tumor_sphere.at(phantom, \"brain\", offset=(0, 0, 0)).")

# tumor_sphere: see the API reference above

#: correlation length [cm] of the statistical errors of neighboring tumor-mesh bins. Fitted to
#: the GTV region tallies of 7 PHITS runs (GTV radius 0.5 and 2.2 cm, 0.25 cm bins): the error of
#: the mean agrees within a factor 1.5, where independent bins gave 2 to 7 times too little.
CORRELATION_CM = 0.3

def _correlated_error(sigma, edges) -> float:
    """Standard error of a sum over mesh bins with standard errors ``sigma[ix, iy, iz]``, for a
    correlation ``exp(-distance / CORRELATION_CM)`` between bins."""
    n = [2 * m for m in sigma.shape]
    d = np.meshgrid(*[np.minimum(np.arange(m), m - np.arange(m)) * (e[1] - e[0])
                      for m, e in zip(n, edges)], indexing="ij", sparse=True)
    kernel = np.exp(-np.sqrt(sum(x * x for x in d)) / CORRELATION_CM)
    f = np.fft.rfftn(sigma, s=n, axes=(0, 1, 2))
    conv = np.fft.irfftn(f * np.fft.rfftn(kernel), s=n, axes=(0, 1, 2))
    conv = conv[tuple(slice(m) for m in sigma.shape)]
    return math.sqrt(max(float((sigma * conv).sum()), 0.0))

def _within(sphere, plane, slab):
    """Circles ``(radius)`` of each target volume in the plane ``normal = slab``."""
    d = abs(sphere.center["xyz".index(plane)] - slab)
    return {k: math.sqrt(r * r - d * d) for k, r in sphere.radii.items() if r > d}

deprecate_fields(tumor_sphere, centre="center")
TumourSphere = deprecated_class(tumor_sphere, "TumourSphere")

# spectrum_source: see the API reference above

def _kind(beam) -> str:
    if isinstance(beam, (str, Path)) or hasattr(beam, "source") and callable(beam.source):
        return "dump"
    if hasattr(beam, "neutron") and hasattr(beam, "e_lo"):
        return "spectrum"
    if hasattr(beam, "model"):
        return "bsa"
    raise TypeError("beam must be a dump (beam_dump or .npz path), a bsa_result or a BSA model")

def _load_dump(beam):
    if isinstance(beam, (str, Path)):
        import phitskit

        beam_dump = getattr(phitskit, "beam_dump", None)
        if beam_dump is None:
            raise ImportError("this phitskit has no dump support (phitskit.beam_dump); install a "
                              "version with it, or pass a bsa_result / BSA model instead")
        return beam_dump.load(beam)
    return beam

# bnct_source: see the API reference above

# --------------------------------------------------------------------------- input
_MAT_HEAD = re.compile(r"^\s*(mat\s*\[\s*(\d+)\s*\]|m(\d+))(?=\s|$)", re.I)

def _strip_comment(line: str) -> str:
    return re.split(r"\$|(?<!\S)#", line, maxsplit=1)[0]

def _pairs(tokens) -> list | None:
    """Fractions of ``nuclide fraction`` pairs, or None when the tokens are not such pairs."""
    if not tokens or len(tokens) % 2 or any("=" in t for t in tokens):
        return None
    try:
        return [float(v) for v in tokens[1::2]]
    except ValueError:
        return None

def _material_blocks(text: str) -> list:
    """Split a PHITS ``[Material]`` text into ``(num, head, lines, mass)``: the lines of each
    material (``MAT[n]``, ``mat[n]`` or ``mn``), the length of its header and whether it is given
    by mass fractions. Lines outside a material have ``num = None``."""
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        m = _MAT_HEAD.match(lines[i])
        if not m:
            out.append((None, 0, [lines[i]], False))
            i += 1
            continue
        block = [lines[i]]
        fr = _pairs(_strip_comment(lines[i])[m.end():].split()) or []
        j = i + 1
        while j < len(lines):
            p = _pairs(_strip_comment(lines[j]).split())
            if p is None or _MAT_HEAD.match(lines[j]):
                break
            fr += p
            block.append(lines[j])
            j += 1
        out.append((int(m.group(2) or m.group(3)), m.end(), block,
                    bool(fr) and all(f < 0 for f in fr)))
        i = j
    return out

def _add_boron(material_text: str, ppm) -> tuple[str, list]:
    """Add ``ppm`` (by mass; a number, or a function of the material number) of 10B to every
    material of a PHITS ``[Material]`` section given by mass fractions (``MAT[n]``, ``mat[n]`` or
    ``mn``). Returns ``(text, skipped)``; materials given by atom fractions (air, the source of
    the ORNL inputs) are left as they are and listed in ``skipped``."""
    out, skipped, found = [], [], 0
    for num, _, block, mass in _material_blocks(material_text):
        out += block
        if num is None:
            continue
        found += 1
        if mass:
            c = ppm(num) if callable(ppm) else ppm
            out.append(f"     5010   {-c * 1e-6:.6e}      $ 10B, {c:g} ppm (phitskit BNCT)")
        else:
            skipped.append(num)
    if not found:
        raise ValueError("no material (MAT[n], mat[n] or mn) found")
    return "\n".join(out) + "\n", skipped

def _section(text: str, name: str) -> str:
    """Body of a ``[ name ]`` section of a PHITS input (spaces inside the name allowed)."""
    pat = r"^\s*\[\s*" + r"\s*".join(name) + r"\s*\]"
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if re.match(pat, l, re.I):
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith("["):
                j += 1
            return "\n".join(lines[i + 1:j])
    raise ValueError(f"no [{name}] section")

@dataclass
class _Spec:
    """What the BNCT writer needs to know about a phantom."""

    kind: str                     # "mrcp", "voxel" or "ornl"
    name: str                     # "AM", "AF" or the ORNL name
    files: dict
    organs: dict
    bounds: np.ndarray            # [[xmin, ymin, zmin], [xmax, ymax, zmax]]
    phantom: object = None

    @property
    def label(self):
        return {"mrcp": f"MRCP-{self.name}", "voxel": f"ICRP110-{self.name}"}.get(
            self.kind, f"ORNL-{self.name}")

    def material_text(self) -> str:
        if self.kind == "mrcp":
            return self.files["material"].read_text(errors="replace")
        return _section(self.files["inp"].read_text(errors="replace"), "material")

_MRCP_BOX = np.array([[-37.8854, -24.56301, -98.00236], [37.8854, 24.56301, 98.00236]])

def _spec(phantom=None, sex="AM", phits_path=None, phantom_dir=None) -> _Spec:
    if phantom is None:                                   # MRCP from files, mesh not loaded
        from .organs import build_organ_table
        from .paths import mrcp_files

        f = mrcp_files(sex, phantom_dir=phantom_dir, phits_path=phits_path)
        return _Spec("mrcp", sex.upper(), f, build_organ_table(f["cell"], f["material"]),
                     _MRCP_BOX.copy())
    kind = getattr(phantom, "kind", None)
    if kind not in ("mrcp", "voxel", "ornl"):
        raise TypeError("phantom must be an MRCP, ICRP 110 voxel or ORNL phantom of phitskit")
    name = getattr(phantom, "name", None) if kind == "ornl" else phantom.sex
    return _Spec(kind, str(name), dict(phantom.files), phantom.organs,
                 np.asarray(phantom.bounds, float), phantom)

def _map_plane(direction, plane):
    if plane in (None, False):
        return None
    if plane != "auto":
        if plane not in ("xy", "xz", "yz"):
            raise ValueError("map_plane must be 'auto', 'xy', 'xz', 'yz' or None")
        return plane
    d = np.abs(_direction(direction))
    if np.count_nonzero(d > 1e-9) == 1:                       # along an axis: as before
        return {0: "xz", 1: "yz", 2: "xz"}[int(np.argmax(d))]
    # oblique: the axis plane closest to the beam axis (it holds the axis when one cosine is 0)
    return {0: "yz", 1: "xz", 2: "xy"}[int(np.argmin(d))]

def _map_mesh(plane, lo, hi, center, res, thick):
    normal = ({"x", "y", "z"} - set(plane)).pop()
    out = ["     mesh = xyz"]
    for i, a in enumerate("xyz"):
        if a == normal:
            c = float(center[i])
            out += [f"   {a}-type = 2", f"     {a}min = {c - thick / 2:.4f}",
                    f"     {a}max = {c + thick / 2:.4f}", f"       n{a} = 1"]
        else:
            n = max(1, int(round((hi[i] - lo[i]) / res)))
            out += [f"   {a}-type = 2", f"     {a}min = {lo[i]:.4f}", f"     {a}max = {hi[i]:.4f}",
                    f"       n{a} = {n}"]
    out.append(f"     axis = {plane}")
    return out

def _edges_mesh(edges):
    out = ["     mesh = xyz"]
    for a, e in zip("xyz", edges):
        out += [f"   {a}-type = 2", f"     {a}min = {e[0]:.5f}", f"     {a}max = {e[-1]:.5f}",
                f"       n{a} = {len(e) - 1}"]
    out.append("     axis = xy")
    return out

def _bnct_tallies(stem, regions, plane, lo, hi, map_center, map_resolution, map_thickness,
                  tumor_edges, organ_edges=None):
    import textwrap

    L = []
    for comp, (part, mother, label) in BNCT_COMPONENTS.items():
        ascii_label = label.replace("\u03b1", "a")       # text files are not UTF-8 on every Windows
        head = ["[ T-Deposit ]", f"    title = {ascii_label} dose"]
        tail = ([f"   mother = {mother[0]}", f"            {mother[1]}"] if mother else []) + [
            f"     part = {part}", "     unit = 0                $ Gy/source", "   output = dose"]
        if regions == "all":
            reg = ["      reg = all"]
        else:
            w = textwrap.wrap(" ".join(str(r) for r in regions), 60)
            reg = ["      reg = " + w[0]] + ["            " + x for x in w[1:]]
        L += head + ["     mesh = reg"] + reg + ["     axis = reg",
                                                   f"     file = {stem}_{comp}_reg.out"] + tail + [""]
        if plane:
            L += head + _map_mesh(plane, lo, hi, map_center, map_resolution, map_thickness) + [
                f"     file = {stem}_{comp}_map.out"] + tail + ["   epsout = 0", ""]
        if tumor_edges is not None:
            L += head + _edges_mesh(tumor_edges) + [
                f"     file = {stem}_{comp}_tumor.out"] + tail + ["   epsout = 0", ""]
        if organ_edges is not None:
            L += head + _edges_mesh(organ_edges) + [
                f"     file = {stem}_{comp}_organs.out"] + tail + ["   epsout = 0", ""]
    return L

def _mrcp_beam_cut(phantom, position, direction, max_radius=100.0):
    """(position, direction, radius) of the beam-path cut of an MRCP run (write_mrcp_input).

    The radius reaches the nearest mesh node upstream of the port plane, less 0.2 cm, so no
    tetrahedron of the body is removed. A set-up that passed the BSA collision check has no
    body within the BSA envelope there, so the cut covers every particle at the BSA face.
    """
    d = _direction(direction)
    p = np.asarray(position, float)
    q = np.asarray(phantom.mesh.nodes, float)[:, -3:] - p
    t = q @ d
    up = t < 0.02
    if up.any():
        rho = np.linalg.norm(q[up] - t[up, None] * d, axis=1)
        radius = float(min(rho.min() - 0.2, max_radius))
    else:
        radius = max_radius
    if radius < 1.0:
        warnings.warn(f"the body reaches {radius + 0.2:.1f} cm from the beam axis behind the "
                      "port; particles starting there may be lost in PHITS", stacklevel=4)
        radius = 1.0
    return p, d, radius

# write_bnct_input: see the API reference above

# write_bnct_mrcp_input: see the API reference above

# --------------------------------------------------------------------------- results
def _xy(m, arr):
    """``arr`` (laid out like ``m.values``) as ``[ix, iy]`` with x and y ascending."""
    if m.xlabel.strip().split(" ")[0].lower() == "x":
        v, x, y = arr.T, m.x, m.y
    else:
        v, x, y = arr, m.y, m.x
    if x[0] > x[-1]:
        v = v[::-1]
    if y[0] > y[-1]:
        v = v[:, ::-1]
    return v

def _stack_pages(tally):
    """3D array ``[ix, iy, iz]`` (and errors) from an ``axis = xy`` xyz tally, one page per z."""
    zs = [m.page.get("z", i) for i, m in enumerate(tally.maps)]
    maps = [tally.maps[i] for i in np.argsort(zs)]
    v = np.stack([_xy(m, m.values) for m in maps], axis=2)
    e = np.stack([_xy(m, m.error if m.error is not None else np.zeros_like(m.values))
                  for m in maps], axis=2)
    return v, e

def _map_edges(plane, lo, hi, center, res, thick):
    """Bin edges ``(ex, ey, ez)`` of the dose map written by :func:`_map_mesh`."""
    out = []
    for i, a in enumerate("xyz"):
        if a in plane:
            n = max(1, int(round((hi[i] - lo[i]) / res)))
            out.append(np.linspace(lo[i], hi[i], n + 1))
        else:
            out.append(np.array([center[i] - thick / 2, center[i] + thick / 2], float))
    return tuple(out)

# read_bnct_doses: see the API reference above

def _read_organ_mesh(folder, stem="run", ref_ppm=1.0) -> dict:
    """``{component: (values[ix, iy, iz], rel_err)}`` of the organ dose mesh ({} if absent)."""
    from .tally import read_tally

    out = {}
    for comp in BNCT_COMPONENTS:
        f = Path(folder) / f"{stem}_{comp}_organs.out"
        if not f.exists():
            return {}
        v, e = _stack_pages(read_tally(f))
        out[comp] = (v * (1.0 / ref_ppm if comp == "boron" else 1.0), e)
    return out

# bnct_dose_result: see the API reference above

deprecate_fields(bnct_dose_result, tumour_dose="tumor_dose", tumour_edges="tumor_edges")

# --------------------------------------------------------------------------- one call
def _fingerprint(beam, kind) -> str:
    h = hashlib.sha1(kind.encode())
    if kind == "dump":
        for k in ("maxcas", "maxbch", "bsa", "port_z"):
            h.update(str(getattr(beam, k, "")).encode())
        for k in ("e", "wt", "x", "y"):
            a = getattr(beam, k, None)
            if a is not None:
                h.update(np.ascontiguousarray(a).tobytes())
    elif callable(getattr(beam, "fingerprint", None)):          # neutron_beam
        h.update(beam.fingerprint().encode())
    else:
        h.update(np.asarray(beam.neutron, float).tobytes())
        if getattr(beam, "photon", None) is not None:
            h.update(np.asarray(beam.photon, float).tobytes())
    return h.hexdigest()

def _points_in_body(ph, edges) -> np.ndarray:
    """Boolean grid: is the center of each bin of the mesh ``edges`` inside a body element
    (an organ voxel, or a tetrahedron) of the phantom ``ph``."""
    cx, cy, cz = (0.5 * (e[1:] + e[:-1]) for e in edges)
    shape = (len(cx), len(cy), len(cz))
    if not hasattr(ph, "mesh"):                                  # voxel and ORNL phantoms
        X, Y, Z = np.meshgrid(cx, cy, cz, indexing="ij")
        p = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)
        i = np.floor((p - np.asarray(ph.origin, float)) / np.asarray(ph.spacing, float))
        i = i.astype(int)
        n = np.array(ph.labels.shape)
        ok = np.all((i >= 0) & (i < n), axis=1)
        out = np.zeros(len(p), bool)
        j = i[ok]
        out[ok] = ph.labels[j[:, 0], j[:, 1], j[:, 2]] > 0
        return out.reshape(shape)
    m = ph.mesh
    lo = np.array([cx[0], cy[0], cz[0]])
    hi = np.array([cx[-1], cy[-1], cz[-1]])
    out = np.zeros(shape, bool)
    centers = (cx, cy, cz)
    for s in range(0, len(m.tets), 1_000_000):
        v = np.asarray(m.nodes, float)[m.tets[s:s + 1_000_000]][..., -3:]
        vmin, vmax = v.min(1), v.max(1)
        near = np.all((vmax >= lo) & (vmin <= hi), axis=1)
        for t, a, b in zip(v[near], vmin[near], vmax[near]):
            rng = [np.flatnonzero((c >= a[k]) & (c <= b[k])) for k, c in enumerate(centers)]
            if any(len(r) == 0 for r in rng):
                continue
            I, J, K = np.meshgrid(*rng, indexing="ij")
            I, J, K = I.ravel(), J.ravel(), K.ravel()
            p = np.stack([cx[I], cy[J], cz[K]], axis=1)
            T = np.stack([t[1] - t[0], t[2] - t[0], t[3] - t[0]], axis=1)
            if abs(np.linalg.det(T)) < 1e-12:
                continue
            lam = np.linalg.solve(T, (p - t[0]).T).T
            inside = (lam >= -1e-9).all(1) & (lam.sum(1) <= 1 + 1e-9)
            out[I[inside], J[inside], K[inside]] = True
    return out

def _inside_body(sp, p, chunk=1_000_000) -> bool:
    """True if point ``p`` lies in a body element of the phantom (tetrahedron or voxel). Without
    a loaded MRCP mesh only the box of the PHITS samples is checked."""
    if np.any(p < sp.bounds[0]) or np.any(p > sp.bounds[1]):
        return False
    ph = sp.phantom
    if ph is None:
        return True
    if hasattr(ph, "mesh"):
        m = ph.mesh
        for s in range(0, len(m.tets), chunk):
            v = m.nodes[m.tets[s:s + chunk]]
            near = np.all((v.min(1) <= p) & (v.max(1) >= p), axis=1)
            if not near.any():
                continue
            v = v[near]
            T = np.stack([v[:, 1] - v[:, 0], v[:, 2] - v[:, 0], v[:, 3] - v[:, 0]], axis=2)
            ok = np.abs(np.linalg.det(T)) > 1e-12
            lam = np.linalg.solve(T[ok], (p - v[ok, 0])[..., None])[..., 0]
            if np.any((lam >= -1e-9).all(1) & (lam.sum(1) <= 1 + 1e-9)):
                return True
        return False
    i = np.floor((p - ph.origin) / ph.spacing).astype(int)
    return bool(ph.labels[tuple(np.clip(i, 0, np.array(ph.labels.shape) - 1))] > 0)

def _organ_mesh_edges(sp, organ_mesh, position, direction, tumor, size, resolution):
    """Edges of the organ dose mesh of a run, or None."""
    from .organ_mesh import organ_mesh_grid

    if organ_mesh is None or organ_mesh is False:
        return None
    if sp.phantom is None:
        if isinstance(organ_mesh, str) and organ_mesh == "auto":
            return None                                  # MRCP not loaded: organ means only
        raise ValueError("the organ dose mesh needs the loaded phantom")
    if isinstance(organ_mesh, str):
        if organ_mesh != "auto":
            raise ValueError("organ_mesh must be 'auto', a point (x, y, z) or None")
        if tumor is not None:
            center = np.asarray(tumor.center, float)
        else:
            d = _direction(direction)
            try:
                center = np.asarray(position) + (_skin_t(sp.phantom, position, d) + 5.0) * d
            except ValueError:
                warnings.warn("the beam axis misses the body: no organ dose mesh", stacklevel=3)
                return None
    else:
        center = np.asarray(organ_mesh, float)
        if center.shape != (3,):
            raise ValueError("organ_mesh must be 'auto', a point (x, y, z) or None")
    return organ_mesh_grid(sp.bounds, center, size, resolution)

_PHANTOM_DATA = {
    "mrcp": "ICRP Publication 145 mesh-type reference computational phantom (tissue "
            "compositions of ICRP 145/89)",
    "voxel": "ICRP Publication 110 voxel reference phantom (tissue compositions of ICRP 110)",
    "ornl": "ORNL stylized (MIRD-type) phantom (tissue compositions of its PHITS input)",
}

def _bsa_object(beam):
    """The BSA description (kansai_bsa, r_0223_bsa ...) behind a beam, or None."""
    for obj in (beam, getattr(beam, "bsa", None)):
        if obj is None:
            continue
        if hasattr(obj, "proton_energy"):
            return obj
        if isinstance(obj, str) and obj:
            from .bnct import load_bsa

            name = obj[4:] if obj.lower().startswith("bsa_") else obj
            try:
                return load_bsa(name.replace("_", "-"))
            except (ValueError, KeyError):
                continue
    return None

def _run_meta(run_dir, beam_in, beam, kind, sp, current_mA, cas_bch, extra) -> dict:
    """What a BNCT dose report needs about the set-up and the calculation."""
    from .beam_setup import _bsa_model

    bsa = _bsa_object(beam_in) or _bsa_object(beam)
    try:
        model = _bsa_model(beam_in) or _bsa_model(beam)
    except Exception:                                       # pragma: no cover - defensive
        model = None
    out = {"bsa": type(bsa).__name__ if bsa is not None else None,
           "proton_energy_MeV": getattr(bsa, "proton_energy", None),
           "current_mA": current_mA,
           "aperture_diameter_cm": (2 * float(model.port_radius) if model is not None else None),
           "source_kind": kind, "phantom_kind": sp.kind,
           "phantom_data": _PHANTOM_DATA.get(sp.kind, sp.kind),
           "maxcas": cas_bch[0], "maxbch": cas_bch[1],
           "source_protons": int(getattr(beam, "histories", 0) or 0) if kind == "dump" else None,
           "physics": "PHITS [T-Deposit] with mother (component split), kerma approximation "
                      "(negs = -1), no electron transport (e-mode = 0)",
           "code": "PHITS", "phits_version": None, "nuclear_data": None, "seconds": None}
    out.update(extra)
    po = Path(run_dir) / "phits.out"
    if po.exists():
        txt = po.read_text(errors="replace")[:200_000]
        m = re.search(r"Version\s*=\s*([\d.]+)", txt)
        out["phits_version"] = m.group(1) if m else None
        m = re.search(r"(JENDL[-\w.]*|ENDF/?B?[-\w.]*)", txt)
        out["nuclear_data"] = m.group(1) if m else None
    rec = Path(run_dir) / "phitskit_run.json"
    if rec.exists():
        try:
            out["seconds"] = json.loads(rec.read_text()).get("seconds")
        except ValueError:
            pass
    return out

# simulate_bnct: see the API reference above

# simulate_bnct_mrcp: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
BNCTProtocol = bnct_protocol
TumorSphere = tumor_sphere
BNCTDoseResult = bnct_dose_result
```

## src/phitskit/bnct_report.py

```python
"""A dose report of a BNCT run, with the items that BNCT dosimetry papers and the IAEA ask for.

:meth:`phitskit.bnct_dose_result.report` writes, in Markdown:

1. **Set-up**: phantom and its tissue data set, beam shaping assembly, proton energy, current
   and charge (mA min), aperture, beam port, direction (angle, tilt), irradiation time.
2. **Boron and weighting**: blood 10B, tumor-to-blood and tissue ratios, CBE and RBE factors,
   and the dose unit with its factors, e.g. ``Gy (IsoE; RBE_H = 3.2, ..., CBE = 3.8)``
   (IAEA 2023, section 12.6.1).
3. **Tumor**: D98, D50, D2 (ICRU 83 level 2), D90, minimum, mean and maximum of the GTV, CTV
   and PTV, and their absorbed dose components.
4. **Organs at risk**: peak (max, D0.1cc, D1cc), D2, D50 and mean of the organs with the
   highest doses (organ dose mesh), or their mean doses.
5. **Normal-tissue limits**: the dose-limiting organ and the limits exceeded or near.
6. **Absorbed dose components** D_B, D_N, D_H and D_gamma (and D_other with
   ``include_other``) of those organs, in Gy.
7. **Calculation**: Monte Carlo code and version, nuclear data, physics, histories, mesh
   sizes, statistical errors, run time.
8. **Uncertainty**: what is included (statistics) and what is not.

Sources: IAEA, *Advances in Boron Neutron Capture Therapy* (Vienna, 2023), sections 11.3 and
12.6; ICRU Report 83 (2010).
"""
from __future__ import annotations

import math

__all__ = ["bnct_report"]

_COMPONENT_HEADS = {"boron": "D_B", "nitrogen": "D_N", "hydrogen": "D_H", "other": "D_other",
                    "photon": "D_gamma"}

def _fmt(v, digits=3):
    if v is None:
        return "-"
    if isinstance(v, str):
        return v
    try:
        if math.isnan(v):
            return "-"
    except TypeError:
        return str(v)
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1e4 or a < 1e-3:
        return f"{v:.{digits - 1}e}"
    return f"{v:.{digits}g}"

def _table(rows, cols, heads=None):
    heads = heads or cols
    out = ["| " + " | ".join(heads) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        out.append("| " + " | ".join(_fmt(r.get(c)) for c in cols) + " |")
    return "\n".join(out)

def bnct_report(result, protocol, minutes=None, n_organs: int = 10, sets=("bnct", "tg101"),
                peak: str = "max", limits=None) -> str:
    """Markdown dose report of a :class:`phitskit.bnct_dose_result` (see the module docs).

    ``minutes`` = irradiation time; None uses the time at which the first normal-tissue limit
    of ``sets`` is reached (the dose-limiting organ), or reports dose rates if no limit applies.
    ``limits`` replaces the bundled limits (:data:`phitskit.TOLERANCE_LIMITS`), as in
    :func:`phitskit.check_tolerance`.
    """
    res, p = result, protocol
    meta = dict(getattr(res, "meta", {}) or {})
    om = getattr(res, "organ_mesh", None)
    has_mesh = om is not None and bool(om.dose)
    limiting = None
    if minutes is None:
        try:
            minutes, limiting = res.max_irradiation_time(p, sets=sets, limits=limits, peak=peak)
            if not math.isfinite(minutes):
                minutes, limiting = None, None
        except ValueError:
            minutes = None
    per = minutes is None
    u = "GyEq_per_min" if per else "GyEq"
    unit = "Gy (IsoE)/min" if per else "Gy (IsoE)"
    L = ["# BNCT dose report", ""]
    if res.target is not None:
        L.append(f"Tumor dose unit: {p.isoe_label(tumor=True)}.  ")
    L += [f"Normal-tissue dose unit: {p.isoe_label()} (organ-specific CBE below).", ""]

    # 1. set-up
    L += ["## 1. Irradiation set-up", ""]
    cur = res.current_mA
    rows = [("Phantom", f"{res.phantom_label or res.sex}: {meta.get('phantom_data', '-')}"),
            ("Beam shaping assembly", f"{res.label} ({meta.get('bsa') or '-'})"),
            ("Proton energy", f"{_fmt(meta.get('proton_energy_MeV'))} MeV"),
            ("Proton current", f"{cur:g} mA"),
            ("Beam aperture diameter", f"{_fmt(meta.get('aperture_diameter_cm'))} cm"),
            ("Beam source", {"dump": "phase-space dump at the BSA face",
                             "spectrum": "parallel disc beam with the port spectra"}.get(
                                 res.source_kind, res.source_kind)),
            ("Beam port center", f"{tuple(round(float(x), 2) for x in res.position)} cm"),
            ("Direction", (f"angle {res.angle:g} deg, tilt {res.tilt or 0:g} deg"
                           if res.angle is not None else str(res.direction)))]
    if per:
        rows.append(("Irradiation time", "not set: doses are rates per minute"))
    else:
        why = (f" (first limit reached: {limiting['organ']} {limiting['metric']} "
               f"{limiting['limit_GyEq']:g} Gy (IsoE), {limiting['source']})"
               if limiting is not None else "")
        rows += [("Irradiation time", f"{minutes:.4g} min{why}"),
                 ("Proton charge", f"{cur * minutes:.4g} mA min")]
    L += ["| Item | Value |", "|---|---|"] + [f"| {a} | {b} |" for a, b in rows] + [""]

    heads = [_COMPONENT_HEADS[c] for c in res.counted_components]

    # 2. boron and weighting
    L += ["## 2. Boron and biological weighting", "", p.describe(), "",
          "The neutron dose to other nuclei (O, C, P, Ca ...), D_other, is "
          + (f"included with the RBE of hydrogen, {p.rbe_hydrogen:g}." if res.include_other else
             "not included (nearly negligible; `include_other=True` adds it)."), ""]

    # 3. tumor
    if res.target is not None and res.tumor_dose:
        t = res.target
        L += ["## 3. Tumor", "",
              f"Sphere '{t.name}' at {tuple(round(c, 2) for c in t.center)} cm: GTV radius "
              f"{t.gtv_radius:g} cm, CTV margin {t.ctv_margin:g} cm, PTV margin "
              f"{t.ptv_margin:g} cm. Weighted dose in {unit}, absorbed components in "
              f"Gy{'/min' if per else ''} (boron at the tumor concentration).", ""]
        tt = res.target_table(p, minutes).to_dict("records")
        cols = ["volume", f"D98_{u}", f"D90_{u}", f"D50_{u}", f"D2_{u}", f"min_{u}",
                f"mean_{u}", f"max_{u}", "mean_rel_err_%", "in_body"]
        L += [_table(tt, cols, ["Volume", "D98", "D90", "D50", "D2", "Min", "Mean", "Max",
                                "Mean rel. err (%)", "Part in body"]), ""]
        cu = "Gy_per_min" if per else "Gy"
        L += [_table(tt, ["volume"] + [f"{c}_{cu}" for c in res.counted_components],
                     ["Volume"] + heads), ""]
    else:
        L += ["## 3. Tumor", "", "No tumor in this run.", ""]

    # 4. organs at risk
    L += ["## 4. Organs at risk", ""]
    mean_tab = res.table(p, minutes)
    mean_col = "weighted_GyEq_per_min" if per else "weighted_GyEq"
    mean_of = dict(zip(mean_tab["organ_id"], mean_tab[mean_col]))
    if has_mesh:
        dv = res.organ_dvh_table(p, minutes, min_volume=0.05).head(n_organs).to_dict("records")
        for r in dv:
            r["organ_mean"] = mean_of.get(r["organ_id"])
        L += [f"Organ dose mesh: {om.resolution:g} cm bins. Max = highest bin; D0.1cc and D1cc "
              "= lowest dose in the hottest 0.1 and 1 cm³; Mean = whole organ (region tally); "
              f"Coverage = part of the organ inside the mesh. Weighted doses in {unit}.", "",
              _table(dv, ["organ", f"max_{u}", "max_rel_err_%", f"D0.1cc_{u}", f"D1cc_{u}",
                          f"D2_{u}", f"D50_{u}", "organ_mean", "coverage"],
                     ["Organ", "Max", "Max rel. err (%)", "D0.1cc", "D1cc", "D2", "D50", "Mean",
                      "Coverage"]), ""]
    else:
        L += ["This run has no organ dose mesh: organ means only (peaks are higher).", ""]
        top = mean_tab.head(n_organs).to_dict("records")
        L += [_table(top, ["organ", mean_col, "weighted_rel_err_%"],
                     ["Organ", f"Mean ({unit})", "Rel. err (%)"]), ""]

    # 5. limits
    L += ["## 5. Normal-tissue limits", ""]
    chk = res.tolerance_check(p, minutes, sets=sets, limits=limits, peak=peak)
    if len(chk):
        rows = chk.head(8).to_dict("records")
        L += [_table(rows, ["organ", "metric", "basis", "dose_GyEq", "limit_GyEq", "ratio",
                            "status", "source"],
                     ["Limit", "Metric", "Dose from", f"Dose ({unit})", "Limit (Gy (IsoE))",
                      "Ratio", "Status", "Source"]), ""]
    else:
        L += ["No limit of the chosen sets matches an organ of this phantom.", ""]

    # 6. components
    cu = "Gy_per_min" if per else "Gy"
    ids = ([r["organ_id"] for r in dv] if has_mesh else list(mean_tab["organ_id"][:n_organs]))
    comp = mean_tab[mean_tab["organ_id"].isin(ids)].to_dict("records")
    L += ["## 6. Absorbed dose components (organ means)", "",
          f"Gy{'/min' if per else ''}; boron at each organ's concentration.", "",
          _table(comp, ["organ", "boron_ppm"] + [f"{c}_{cu}" for c in res.counted_components]
                 + [f"total_{cu}"], ["Organ", "10B (ppm)"] + heads + ["Total"]), ""]

    # 7. calculation
    hist = meta.get("source_protons")
    cas = (f"{meta.get('maxcas', 0) * meta.get('maxbch', 0):,} histories "
           f"({meta.get('maxcas')} x {meta.get('maxbch')} batches)")
    if hist:
        cas += f" from a dump of {hist:,} source protons"
    rows = [("Monte Carlo code", f"PHITS {meta.get('phits_version') or '(version not found)'}"),
            ("Nuclear data", meta.get("nuclear_data") or "as configured in PHITS"),
            ("Physics", meta.get("physics", "-")),
            ("Histories", cas),
            ("Boron reference", (
                f"{_fmt(meta.get('boron_ref_ppm'))} ppm 10B in every organ "
                "material, scaled to the protocol afterwards"
                if meta.get("boron_method", "scaled") == "scaled" else
                "explicit: real 10B concentration in every organ material"
                + (f" and {_fmt(res.boron.tumor_ppm)} ppm in the GTV" if res.boron is not None
                   and res.boron.tumor is not None else ""))),
            ("Dose map", f"plane {meta.get('map_plane')}, {_fmt(meta.get('map_resolution'))} cm"),
            ("Tumor mesh", f"{_fmt(meta.get('tumor_resolution'))} cm"),
            ("Organ dose mesh", f"{_fmt(meta.get('organ_mesh_resolution'))} cm"),
            ("Run time", f"{_fmt(meta.get('seconds'))} s"),
            ("Run folder", str(res.folder) if res.folder else "-")]
    L += ["## 7. Calculation", "", "| Item | Value |", "|---|---|"]
    L += [f"| {a} | {b} |" for a, b in rows] + [""]

    # 8. uncertainty
    L += ["## 8. Uncertainty", "",
          "The relative errors above are the Monte Carlo statistical errors (1 sigma) only. Not "
          "included: nuclear data and beam model (the IAEA quotes about 7 % (1 sigma) for the "
          "total delivered dose, without boron), the 10B concentration and its tumor-to-blood "
          "ratio, the RBE and CBE factors, set-up and the phantom's anatomy versus a patient. "
          "For research and teaching, not for clinical decisions.", ""]
    return "\n".join(L)
```

## src/phitskit/boron.py

```python
"""Real 10B concentrations in the PHITS materials of a BNCT run (``boron_method="explicit"``).

The quick BNCT calculation (``"scaled"``) transports the beam through tissues with 1 ppm of
10B and multiplies the boron dose by the concentrations of the protocol afterwards. That leaves
out the thermal neutrons the boron itself absorbs. Here every organ is given its own
concentration, and the gross tumor volume (GTV) becomes a region of its own with the tumor
concentration, so the transport sees the boron.

The boron tallies are then divided by the concentration at each place, which gives the boron
dose **per ppm in the perturbed neutron field**. Everything downstream (tables, DVHs, maps,
reports) works as for a scaled run, but only for the concentrations that were loaded.
"""
from __future__ import annotations

import math
import re
import textwrap
import warnings
from dataclasses import dataclass, field

import numpy as np

__all__ = ["boron_loading", "BORON_METHODS"]

BORON_METHODS = ("scaled", "explicit")
#: lowest concentration put in a material, so that a boron-free tissue still scores a dose per ppm
MIN_PPM = 1e-3
_MRCP_TUMOR_CELL = 99000

def _free(used, start):
    n = int(start)
    while n in used:
        n += 1
    return n

def _card(head: str, expr: str, comment: str = "") -> str:
    """A cell card with its continuation lines indented."""
    lines = textwrap.wrap(f"{head} {expr}", 72, subsequent_indent="      ",
                          break_long_words=False, break_on_hyphens=False)
    if comment:
        lines[-1] += f"   $ {comment}"
    return "\n".join(lines)

def _sphere_points(center, radius, n=121):
    """Regular points in a sphere and the volume [cm3] each stands for."""
    t = (np.arange(n) + 0.5) / n * 2 - 1
    x, y, z = np.meshgrid(t, t, t, indexing="ij")
    m = x * x + y * y + z * z <= 1.0
    p = np.stack([x[m], y[m], z[m]], axis=1) * radius + np.asarray(center, float)
    return p, 4.0 / 3.0 * math.pi * radius ** 3 / len(p)

# boron_loading: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
BoronLoading = boron_loading
```

## src/phitskit/csg.py

```python
"""Evaluate PHITS/MCNP combinatorial (CSG) geometry in numpy.

Supports the surface cards used by stylized phantoms (``p px py pz s so sx sy sz sq gq
cx cy cz c/x c/y c/z kx ky kz tx ty tz``), ``[Transform]`` cards (``TRn``, *M* = 1 or -1),
and cell expressions with intersection (blank), union (``:``), parentheses and
complements (``#n``, ``#(...)``).

A surface function ``f(x, y, z)`` is negative on the surface's negative side, so the cell
token ``-n`` selects ``f_n < 0`` and ``n`` selects ``f_n > 0``.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np

__all__ = ["csg_surface", "csg_cell", "csg_model", "parse_csg_input", "phits_sections"]

# phits_sections: see the API reference above

def _strip(line):
    """Split a PHITS line into (body, comment) at the first ``$``."""
    i = line.find("$")
    return (line, "") if i < 0 else (line[:i], line[i + 1:].strip())

def _cards(lines, first_token=r"^\S"):
    """Join continuation lines (indented lines) into cards -> list of (text, comment, line_no)."""
    out = []
    for no, raw in lines:
        body, cm = _strip(raw)
        if not body.strip() and not cm:
            continue
        if re.match(r"^\s*c(\s|$)", body, re.I) and not out:
            continue
        if re.match(first_token, body) and body.strip():
            out.append([body.strip(), cm, no])
        elif out and body.strip():
            out[-1][0] += " " + body.strip()
            if cm and not out[-1][1]:
                out[-1][1] = cm
        elif out and cm and not out[-1][1]:
            out[-1][1] = cm
    return [tuple(c) for c in out]

# csg_surface: see the API reference above

# csg_cell: see the API reference above

# --------------------------------------------------------------------------- expressions
_TOK = re.compile(r"\(|\)|:|#|[+-]?\d+")

def _parse_expr(text):
    toks = _TOK.findall(text.replace("\n", " "))
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def union():
        nonlocal pos
        node = inter()
        items = [node]
        while peek() == ":":
            pos += 1
            items.append(inter())
        return items[0] if len(items) == 1 else ("or", items)

    def inter():
        items = []
        while peek() not in (None, ":", ")"):
            items.append(factor())
        if not items:
            raise ValueError(f"empty term in '{text}'")
        return items[0] if len(items) == 1 else ("and", items)

    def factor():
        nonlocal pos
        t = peek()
        if t == "#":
            pos += 1
            if peek() == "(":
                pos += 1
                node = union()
                pos += 1  # ')'
                return ("not", node)
            n = int(toks[pos])
            pos += 1
            return ("cellnot", n)
        if t == "(":
            pos += 1
            node = union()
            if peek() != ")":
                raise ValueError(f"unbalanced parentheses in '{text}'")
            pos += 1
            return node
        pos += 1
        return ("surf", int(t))

    tree = union()
    if pos != len(toks):
        raise ValueError(f"could not parse cell expression '{text}'")
    return tree

def _surfaces_in(tree, out=None):
    out = set() if out is None else out
    op = tree[0]
    if op == "surf":
        out.add(abs(tree[1]))
    elif op in ("and", "or"):
        for t in tree[1]:
            _surfaces_in(t, out)
    elif op == "not":
        _surfaces_in(tree[1], out)
    return out

# csg_model: see the API reference above

# parse_csg_input: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
Surface = csg_surface
CellDef = csg_cell
CSGModel = csg_model
```

## src/phitskit/dump.py

```python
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

# beam_dump: see the API reference above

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

# dump_spectrum: see the API reference above

_BSA_LABEL = {"bsa_kansai": "Kansai", "bsa_ardana_sardjono": "R-0223"}

def shown_name(run_name):
    """The name to show for a run name: R-0223 for the key that its runs and dumps keep."""
    return "R-0223" if run_name == "bsa_ardana_sardjono" else run_name

# plot_dump_spectra: see the API reference above

# tissue_cylinder: see the API reference above

# boron_kerma_constant: see the API reference above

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

# write_dump_input: see the API reference above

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

# dump_dose_result: see the API reference above

# simulate_dump: see the API reference above

# load_bsa_dump: see the API reference above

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
```

## src/phitskit/interactive.py

```python
"""Interactive 3D views (rotate with the mouse, zoom with the wheel) with Plotly.

>>> fig = am.plot_3d(exclude_groups=["skin", "muscle", "adipose/RST"])
>>> fig.show()                      # in Jupyter: drag to rotate, scroll to zoom
>>> fig.write_html("am_organs.html")

Surfaces: MRCP uses the boundary triangles of each tissue's tetrahedra; voxel and ORNL
phantoms use marching cubes on a lightly smoothed mask. Every surface is simplified by
vertex clustering on a ``resolution`` grid so that the browser stays responsive.

BNCT beam shaping assemblies are drawn by :func:`plot_bsa_3d` (``bsa.plot_3d()``): the exact
(r, z) cell boundaries are revolved about the beam axis, with a cut-away that shows the layers.

.. warning:: An exported HTML file contains the phantom surfaces. For the ICRP phantoms,
   whose redistribution is not allowed, keep such files to yourself.
"""
from __future__ import annotations

import numpy as np

from .naming import display_label, label_dict

__all__ = ["plot_3d", "organ_meshes", "cluster_decimate", "plot_bsa_3d", "bsa_meshes"]

# cluster_decimate: see the API reference above

def _mesh_tets(ph, ids, resolution):
    from .render import boundary_faces

    m = np.isin(ph.mesh.tags, ids)
    if not m.any():
        return None
    faces, _ = boundary_faces(ph.mesh.tets[m])
    used, f = np.unique(faces, return_inverse=True)
    v = ph.mesh.nodes[used].astype(np.float64)
    return cluster_decimate(v, f.reshape(-1, 3), resolution)

def _mesh_voxels(ph, ids, resolution, smooth=0.6):
    from scipy.ndimage import gaussian_filter
    from skimage.measure import marching_cubes

    mask = np.isin(ph.labels, ids)
    if not mask.any():
        return None
    ii = np.argwhere(mask)
    a0 = np.maximum(ii.min(0) - 2, 0)
    a1 = np.minimum(ii.max(0) + 3, mask.shape)
    sub = mask[a0[0]:a1[0], a0[1]:a1[1], a0[2]:a1[2]].astype(np.float32)
    sub = np.pad(sub, 1)
    if smooth:
        sub = gaussian_filter(sub, sigma=smooth)
    step = max(1, int(round(resolution / float(np.min(ph.spacing)))))
    try:
        v, f, _, _ = marching_cubes(sub, level=0.5, spacing=tuple(ph.spacing), step_size=step)
    except (ValueError, RuntimeError):
        return None
    v = v + ph.origin + (a0 - 1) * ph.spacing + 0.5 * ph.spacing
    return cluster_decimate(v, f, resolution * 0.5)

# organ_meshes: see the API reference above

# plot_3d: see the API reference above

# --------------------------------------------------------------------------- BNCT BSA
def _revolve(r, z, phis):
    """Vertices ``(len(phis) * len(r), 3)`` of the polyline ``(r, z)`` turned through ``phis``."""
    c, s = np.cos(phis)[:, None], np.sin(phis)[:, None]
    x = (c * r[None, :]).ravel()
    y = (s * r[None, :]).ravel()
    zz = np.broadcast_to(z[None, :], (len(phis), len(r))).ravel()
    return np.column_stack([x, y, zz])

def _bsa_edges(model, eps=1e-6):
    """Boundaries between different materials in the (r, z) half-plane.

    Returns ``[((r0, z0), (r1, z1), mat_a, mat_b), ...]`` where ``mat_a``/``mat_b`` are the
    materials on the two sides (``"outside"`` beyond the envelope).
    """
    edges = []
    R = model.radius
    # lateral (cylindrical or conical) boundaries inside each slab
    for s in model.slabs:
        for g, _, (b0, b1) in model.bounds(s):
            zm, rm = 0.5 * (s.z_lo + s.z_hi), 0.5 * (b0 + b1)
            ma = model.material_at(rm - eps * 10, zm).item()
            mb = model.material_at(rm + eps * 10, zm).item() if rm < R - 1e-9 else "outside"
            if ma != mb:
                edges.append(((b0, s.z_lo), (b1, s.z_hi), ma, mb))
    # axial planes: rear, between slabs, front
    planes = [model.slabs[0].z_lo] + [s.z_hi for s in model.slabs]
    for zp in planes:
        radii = {0.0, R}
        for s in model.slabs:
            if abs(s.z_hi - zp) < 1e-9:
                radii |= {g.r_hi for g in s.segments}
            if abs(s.z_lo - zp) < 1e-9:
                radii |= {g.r_out for g in s.segments}
        radii = sorted(radii)
        for r0, r1 in zip(radii, radii[1:]):
            if r1 - r0 < 1e-9:
                continue
            rm = 0.5 * (r0 + r1)
            ma = model.material_at(rm, zp - eps).item()
            mb = model.material_at(rm, zp + eps).item()
            if ma != mb:
                edges.append(((r0, zp), (r1, zp), ma, mb))
    return edges

def _names(names):
    """A material selection as a list; one name may be given as a plain string."""
    return [names] if isinstance(names, str) else list(names or ())

# bsa_meshes: see the API reference above

# plot_bsa_3d: see the API reference above
```

## src/phitskit/naming.py

```python
"""phitskit naming convention for user-facing labels.

Organ, tissue-group, material and BSA-part labels are lowercase with no spaces:
words are joined with ``_`` and ``" / "`` becomes ``"/"``. Acronyms and chemical
formulas keep their capitals, e.g. ``"Adipose / RST"`` -> ``"adipose/RST"``,
``"GI tract"`` -> ``"GI_tract"``, ``"CaF2 moderator"`` -> ``"CaF2_moderator"``.

Lookups by label are case- and space-insensitive, so names written in the old
style (``"Muscle"``, ``"Adipose / RST"``) are still accepted.

Figures show organ and tissue-group labels with spaces (:func:`display_label`).
"""
from __future__ import annotations

import re

__all__ = ["to_label", "label_key", "display_label", "label_dict", "ELEMENTS"]

ELEMENTS = frozenset("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co
Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr
Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa
U Np Pu Am Cm Bk Cf Es Fm Md No Lr""".split())

def _keep_case(token: str) -> bool:
    """True for acronyms (``RST``, ``ET``) and chemical formulas (``LiF``, ``CaF2``, ``B4C``)."""
    letters = [c for c in token if c.isalpha()]
    if not letters:
        return True
    if len(letters) >= 2 and all(c.isupper() for c in letters):
        return True
    if any(c.isupper() for c in token[1:]):        # LiF, PbF2, CaF2
        return True
    return any(c.isdigit() for c in token) and any(c.isupper() for c in letters)

# to_label: see the API reference above

# label_key: see the API reference above

# display_label: see the API reference above

# label_dict: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
LabelDict = label_dict
```

## src/phitskit/neutron_beam.py

```python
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

# neutron_beam: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
NeutronBeam = neutron_beam
```

## src/phitskit/organ_mesh.py

```python
"""Peak doses and dose-volume histograms (DVHs) of the organs of a BNCT run.

The organ tallies of :func:`phitskit.simulate_bnct` (``[T-Deposit] mesh = reg``) give the
**mean** dose of every organ. BNCT is prescribed on the **maximum** dose of the organs at risk
(normal brain, oral mucosa, skin, lens; IAEA, *Advances in BNCT*, 2023, section 11.3), and
ICRU Report 83 asks for dose-volume statistics (near-maximum D2%, median D50%, near-minimum
D98%). For these, ``simulate_bnct`` adds an **organ dose mesh**: a ``[T-Deposit] mesh = xyz``
box (24 cm, 0.5 cm bins by default) around the tumor, or around the beam axis 5 cm under the
skin, scoring the same five dose components. Each bin is split among the organs by the volume
of the phantom elements (tetrahedra or voxels) whose center lies in it, so every organ in the box
gets its own DVH, weighted with its own boron concentration and CBE.

>>> res = pk.simulate_bnct(beam, ph, angle=90, tilt=30, tumor=tum)          # organ_mesh="auto"
>>> res.organ_dvh_table(proto, minutes=40)        # mean, max, D0.1cc, D1cc, D2, D50, D98
>>> res.plot_organ_dvh(proto, minutes=40)         # DVH of the organs with the highest doses
>>> res.plot_organ_dvh(proto, organs=["brain", "lens", "skin"], cumulative=False)

Limitations
-----------
* The peak is the highest **bin** dose (0.5 cm bins by default), not a point dose. Bins that
  straddle two tissues (skin and air, mucosa and an air cavity) hold the dose averaged over the
  bin, so thin organs (skin, mucosa) can be underestimated; ``organ_mesh_resolution=0.25`` and a
  smaller ``organ_mesh_size`` improve it at the cost of statistics.
* The single highest bin has the largest statistical error and is biased upwards by noise;
  D0.1cc and D1cc (the lowest dose in the hottest 0.1 and 1 cm3) are more robust.
* Only the part of an organ inside the box is covered (``coverage`` column); the organ mean of
  the region tally covers the whole organ.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

__all__ = ["organ_dose_mesh", "organ_mesh_grid", "organ_mesh_fractions"]

DEFAULT_SIZE = 24.0
DEFAULT_RESOLUTION = 0.5
MAX_BINS = 80

# organ_dose_mesh: see the API reference above

def _uniform_edges(lo, hi, resolution, max_bins=MAX_BINS):
    out = []
    for a, b in zip(lo, hi):
        n = int(math.ceil((b - a) / resolution - 1e-9))
        n = max(1, min(n, max_bins))
        res = (b - a) / n
        out.append(a + res * np.arange(n + 1))
    return tuple(out)

# organ_mesh_grid: see the API reference above

def _elements(phantom, chunk=1_000_000):
    """Yield ``(organ_ids, centers, volumes)`` of every body element of a phantom."""
    if hasattr(phantom, "mesh"):
        m = phantom.mesh
        for s in range(0, len(m.tets), chunk):
            p = m.nodes[m.tets[s:s + chunk]].astype(np.float64)
            a, b, c = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]
            vol = np.abs(np.einsum("ij,ij->i", a, np.cross(b, c))) / 6.0
            yield np.asarray(m.tags[s:s + chunk]).astype(np.int64), p.mean(axis=1), vol
        return
    lab = phantom.labels
    sp, o = np.asarray(phantom.spacing, float), np.asarray(phantom.origin, float)
    flat = lab.ravel()
    nz = np.flatnonzero(flat > 0)
    dv = float(np.prod(sp))
    for s in range(0, len(nz), chunk):
        idx = np.stack(np.unravel_index(nz[s:s + chunk], lab.shape), axis=1)
        yield flat[nz[s:s + chunk]].astype(np.int64), o + (idx + 0.5) * sp, np.full(len(idx), dv)

# organ_mesh_fractions: see the API reference above

# --------------------------------------------------------------------------- statistics
def dvh_curve(dose, volume):
    """Cumulative DVH: doses (descending) and the volume [cm3] receiving at least each dose."""
    o = np.argsort(dose)[::-1]
    return dose[o], np.cumsum(volume[o])

def dose_at_volume(dose, volume, v_cc):
    """Lowest dose in the hottest ``v_cc`` cm3 (``nan`` if the organ is smaller)."""
    d, cum = dvh_curve(dose, volume)
    if not len(d) or cum[-1] < v_cc:
        return float("nan")
    return float(d[np.searchsorted(cum, v_cc - 1e-12)])

def dose_at_fraction(dose, volume, q):
    """``D_q``: lowest dose received by the hottest fraction ``q`` (0-1) of the volume."""
    d, cum = dvh_curve(dose, volume)
    if not len(d):
        return float("nan")
    return float(np.interp(q, cum / cum[-1], d))

# CamelCase names of phitskit < 0.16, kept as aliases
OrganMesh = organ_dose_mesh
```

## src/phitskit/organs.py

```python
"""Organ/tissue table of the ICRP MRCP phantoms, read from the PHITS ``.cell`` and
``.material`` files, plus an anatomical tissue grouping and color scheme."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .naming import label_dict, to_label

__all__ = ["organ", "read_material_names", "read_cell_file", "tissue_group",
           "TISSUE_GROUPS", "GROUP_COLORS", "build_organ_table"]

# GROUP_COLORS: see the API reference above
# TISSUE_GROUPS: see the API reference above

# (regex on organ name, group) - first match wins
_RULES = [
    (r"^skin", "skin"),
    (r"^muscle", "muscle"),
    (r"^rst", "adipose/RST"),
    (r"breast", "breast"),
    (r"cortical|cotical", "cortical_bone"),
    (r"spongiosa|spogiosa", "spongiosa"),
    (r"medullary", "medullary_cavity"),
    (r"cartilage", "cartilage"),
    (r"^teeth", "teeth"),
    (r"heart_wall", "heart"),
    (r"^lung", "lungs"),
    (r"blood", "blood"),
    (r"lung", "lungs"),
    (r"^et[12]|^bb\(|bronchi|trachea|oral_mucosa", "airways"),
    (r"brain|spinal_cord|pituitary", "brain/CNS"),
    (r"eye|cornea|aqueous|vitreous", "eyes"),
    (r"content", "GI_contents"),
    (r"stomach|intestine|colon|rectum|oesophagus|gall_bladder", "GI_tract"),
    (r"liver", "liver"),
    (r"kidney", "kidneys"),
    (r"spleen", "spleen"),
    (r"pancreas", "pancreas"),
    (r"bladder|ureter", "urinary"),
    (r"lymph", "lymph_nodes"),
    (r"thyroid|thymus|adrenal|salivary|prostate|testis|ovar|uter|tonsil", "glands"),
    (r"^air", "air"),
]

# tissue_group: see the API reference above

# organ: see the API reference above

# read_material_names: see the API reference above

# read_cell_file: see the API reference above

# build_organ_table: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
Organ = organ
```

## src/phitskit/ornl.py

```python
"""ORNL stylized (mathematical) phantoms in PHITS format.

The ORNL family (Cristy & Eckerman 1987; Eckerman, Cristy & Ryman 1996) describes the
body and organs with quadric surfaces: newborn, 1, 5, 10 and 15 years, adult female and
adult male. phitskit ships PHITS inputs of all seven, converted from the MCNP-4B input
files of Krstić & Nikezić (Comput. Phys. Commun. 176 (2007) 33), and evaluates their
surface/cell geometry directly, so every plot shows exactly the geometry PHITS will
transport through. Your own inputs can be used instead with ``ornl_dir=`` or ``file=``.

Expected layout (one folder per phantom, any letter case)::

    ORNL_phantoms/
        NEWB/NEWB_phits.inp
        Age01/Age01_phits.inp
        AGE05/AGE05_phits.inp   AGE10/...   AGE15/...
        AFEMALE/AFEMALE_phits.inp
        AMALE/AMALE_phits.inp

The geometry is voxelized once (default 0.2 cm) for 3D views and cached; planar cuts are
evaluated directly from the surfaces at their own, finer resolution.
"""
from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

import numpy as np

from .csg import parse_csg_input
from .organs import GROUP_COLORS, organ
from .paths import cache_dir
from .voxel import voxel_phantom

__all__ = ["ORNL_PHANTOMS", "bundled_ornl_dir", "ornl_file", "ornl_group", "organ_cells_of",
           "ornl_phantom", "load_ornl"]

# ORNL_PHANTOMS: see the API reference above

_CACHE_VERSION = 2
_SOFT = "soft_tissue"
if _SOFT not in GROUP_COLORS:  # generic ORNL body tissue (muscle + fat lumped together)
    GROUP_COLORS[_SOFT] = "#D9A08A"
    from . import organs as _organs

    _organs.TISSUE_GROUPS.append(_SOFT)

def _canonical(name: str) -> str:
    key = str(name).strip().lower().replace("-", "").replace(" ", "")
    for canon, (aliases, _) in ORNL_PHANTOMS.items():
        if key == canon.lower() or key in aliases:
            return canon
    raise ValueError(f"Unknown ORNL phantom '{name}'. Choose from {list(ORNL_PHANTOMS)} "
                     "(aliases such as 'newborn', 5, 'AF', 'AM' also work).")

# bundled_ornl_dir: see the API reference above

# ornl_file: see the API reference above

# ornl_group: see the API reference above

# organ_cells_of: see the API reference above

# ornl_phantom: see the API reference above

def _bbox(model, ids, step=1.0, world=((-60, 60), (-40, 40), (-110, 130))):
    xs, ys, zs = (np.arange(a + step / 2, b, step) for a, b in world)
    lo = np.full(3, np.inf)
    hi = np.full(3, -np.inf)
    for z in zs:
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        Z = np.full_like(X, z)
        m = model.evaluate(X, Y, Z, cells=ids)
        inside = np.zeros(X.shape, bool)
        for n in ids:
            inside |= m[n]
        if inside.any():
            ii = np.argwhere(inside)
            p = np.stack([xs[ii[:, 0]], ys[ii[:, 1]], np.full(len(ii), z)], 1)
            lo = np.minimum(lo, p.min(0))
            hi = np.maximum(hi, p.max(0))
    if not np.isfinite(lo).all():
        raise ValueError("no organ cells found inside the search box")
    return lo - 2 * step, hi + 2 * step

def _voxelize(model, ids, res):
    """Label grid of the organ cells; counts overlaps and undefined points."""
    lo, hi = _bbox(model, ids)
    n = np.ceil((hi - lo) / res).astype(int)
    origin = lo
    xs = origin[0] + (np.arange(n[0]) + 0.5) * res
    ys = origin[1] + (np.arange(n[1]) + 0.5) * res
    zs = origin[2] + (np.arange(n[2]) + 0.5) * res
    labels = np.zeros(tuple(n), np.uint16)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    all_cells = list(model.cells)
    overlap = undefined = 0
    pairs, where = {}, {}
    slab = max(1, int(2_000_000 // X.size))
    for k0 in range(0, n[2], slab):
        kk = zs[k0:k0 + slab]
        XX = np.repeat(X[..., None], len(kk), 2)
        YY = np.repeat(Y[..., None], len(kk), 2)
        ZZ = np.broadcast_to(kk, XX.shape)
        m = model.evaluate(XX, YY, ZZ, cells=all_cells)
        lab = np.zeros(XX.shape, np.uint16)
        hits = np.zeros(XX.shape, np.uint8)
        for c in all_cells:
            hits += m[c]
        for c in ids:
            lab[m[c] & (lab == 0)] = c
        ov = hits > 1
        if ov.any():
            overlap += int(ov.sum())
            inside = [c for c in all_cells if (m[c] & ov).any()]
            for i, c1 in enumerate(inside):
                for c2 in inside[i + 1:]:
                    k = int((m[c1] & m[c2]).sum())
                    if k:
                        pairs[(c1, c2)] = pairs.get((c1, c2), 0) + k
                        pts = np.argwhere(m[c1] & m[c2])[0]
                        where.setdefault((c1, c2), (float(XX[tuple(pts)]), float(YY[tuple(pts)]),
                                                    float(ZZ[tuple(pts)])))
        undefined += int((hits == 0).sum())
        labels[:, :, k0:k0 + slab] = lab
    check = {"overlap_voxels": overlap, "undefined_voxels": undefined,
             "total_voxels": int(np.prod(n)),
             "overlap_pairs": "; ".join(f"cells {a}&{b}: {k} voxels near "
                                        f"({where[(a, b)][0]:.1f}, {where[(a, b)][1]:.1f}, "
                                        f"{where[(a, b)][2]:.1f}) cm"
                                        for (a, b), k in sorted(pairs.items()))}
    return labels, origin, check

# load_ornl: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
ORNLPhantom = ornl_phantom
```

## src/phitskit/paths.py

```python
"""Locate a PHITS installation and the ICRP MRCP phantom files shipped with it."""
from __future__ import annotations

import os
from pathlib import Path

__all__ = ["find_phits_path", "mrcp_dir", "mrcp_files", "cache_dir"]

_DEFAULT_ROOTS = ("C:/phits", "D:/phits", "~/phits", "/opt/phits", "/usr/local/phits")

# find_phits_path: see the API reference above

# mrcp_dir: see the API reference above

# mrcp_files: see the API reference above

# cache_dir: see the API reference above
```

## src/phitskit/phantom.py

```python
"""High-level phantom classes.

* :class:`mrcp_phantom` - ICRP Publication 145 mesh-type phantoms (tetrahedral, PHITS ``LAT=3``)
* :class:`~phitskit.voxel.voxel_phantom` - ICRP Publication 110 voxel phantoms (PHITS ``lat=1``)

Both share :class:`phantom_base`, so the organ table and every plotting method work
the same way for either phantom type.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

from .organs import GROUP_COLORS, TISSUE_GROUPS, organ, build_organ_table
from .paths import mrcp_files
from .tetmesh import tet_mesh

__all__ = ["phantom_base", "mrcp_phantom", "load_mrcp", "load_phantom"]

# phantom_base: see the API reference above

# mrcp_phantom: see the API reference above

# load_mrcp: see the API reference above

# load_phantom: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
PhantomBase = phantom_base
MRCPPhantom = mrcp_phantom
```

## src/phitskit/phits_io.py

```python
"""Coupling to PHITS: write MRCP input files, run PHITS, read region tallies.

Input-writing rules follow the PHITS workbench AI notice: the source is kept off
geometry boundaries, ``#`` is not used as a comment in [cell]/[surface], and
[t-3dshow] is added only on request.
"""
from __future__ import annotations

import contextlib
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np

from .paths import find_phits_path, mrcp_files

__all__ = ["write_mrcp_input", "write_voxel_input", "write_ornl_input", "run_phits",
           "read_tdeposit_reg",
           "values_from_tally"]

def _params(L, parameters, mode):
    """Append the extra parameters and the dose-mode ``negs`` (unless overridden)."""
    parameters = dict(parameters or {})
    if mode == "dose" and "negs" not in parameters:
        L.append(" negs     =          1")
    for k, v in parameters.items():
        L.append(f" {k:<8s} = {v:>10}")

def _source(L, source, default):
    if isinstance(source, str):
        L.append(source.rstrip())
    else:
        src = dict(default)
        src.update(source or {})
        for k, v in src.items():
            L.append(f" {k:>8s} = {v}")

def _box(mesh_bounds, margin):
    lo, hi = mesh_bounds
    return lo - margin, hi + margin

def _link_tetra_files(stem, run_dir) -> str:
    """Put ``<stem>.ele`` and ``<stem>.node`` in ``run_dir`` and return the short ``tfile``.

    A hard link costs no disk space (same drive); otherwise the files are copied (about
    460 MB for an MRCP phantom). Files already there are kept.
    """
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    name = Path(stem).name
    for ext in (".ele", ".node"):
        src = Path(str(stem) + ext)
        dst = run_dir / (name + ext)
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            continue
        if dst.exists():
            dst.unlink()
        try:
            os.link(src, dst)
        except OSError:
            shutil.copyfile(src, dst)
    return name

# write_mrcp_input: see the API reference above

# write_voxel_input: see the API reference above

def _file_lines(path, first: int, last: int) -> str:
    """Lines ``first`` to ``last`` (from 1) of a PHITS file, to copy into an input. PHITS 3.370
    stops with "File Name is wrong in INFL" at the second ``infl:{file}[n1-n2]`` of an input."""
    return "\n".join(Path(path).read_text(errors="replace").splitlines()[first - 1:last])

_ORNL_SOURCE_CELL = re.compile(r"(?m)^(1\s+)1(\s+)-1\.87(\s+-1\b)")

def _ornl_source_cell_to_air(cells: str) -> str:
    """The ORNL samples hold their own source, a 1 cm sphere of cesium (cell 1, material 1,
    1.87 g/cm3) 100 cm in front of the body. With another source it would only scatter and
    absorb particles, so it is turned into air (material 2) like its surroundings."""
    return _ORNL_SOURCE_CELL.sub(r"\g<1>2\g<2>-0.00129\g<3>", cells, count=1)

# write_ornl_input: see the API reference above

_OMP_RE = re.compile(r"(?im)^\s*\$OMP\s*=.*\n?")

def default_threads() -> int:
    """Default OpenMP threads of every phitskit run: all logical cores but two (at least 1), so
    the computer stays usable. The ``PHITSKIT_THREADS`` environment variable overrides it
    (``0`` = all cores)."""
    env = os.environ.get("PHITSKIT_THREADS", "").strip()
    if env:
        n = int(env)
        if n < 0:
            raise ValueError("PHITSKIT_THREADS must be 0 (all cores) or a positive number")
        return n
    return max(1, (os.cpu_count() or 1) - 2)

def resolve_threads(threads: int | None) -> int:
    """``threads`` of a ``simulate_*`` call: None means :func:`default_threads`."""
    if threads is None:
        return default_threads()
    if int(threads) < 0:
        raise ValueError("threads must be 0 (all cores) or a positive number")
    return int(threads)

def with_threads(text: str, threads: int | None) -> str:
    """Input ``text`` set to run on ``threads`` OpenMP threads: ``$OMP = threads`` as the first
    line (any old ``$OMP`` line removed). ``threads=1`` or None: single thread (no line);
    ``threads=0``: PHITS uses all cores of the computer."""
    text = _OMP_RE.sub("", text)
    if threads is None or int(threads) == 1:
        return text
    if int(threads) < 0:
        raise ValueError("threads must be 0 (all cores) or a positive number")
    return f"$OMP = {int(threads)}\n" + text

def set_threads(inp, threads: int | None):
    """Rewrite the PHITS input file ``inp`` for ``threads`` OpenMP threads (see
    :func:`with_threads`). Returns the path."""
    inp = Path(inp)
    inp.write_text(with_threads(inp.read_text(), threads))
    return inp

def say(text):
    """``print`` that cannot fail on symbols (φ, ²): on a Windows console or log file with an old
    code page they are replaced by ``?``, so a finished run is never lost to a print."""
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "ascii"
        print(text.encode(enc, "replace").decode(enc), flush=True)

_BAT_RE = re.compile(r"bat\[\s*(\d+)\s*\]\s*ncas\s*=\s*([\d.Ee+-]+)")

def _param_value(text, key):
    """Numeric value of ``key = ...`` in the [Parameters] sections of an input (last wins)."""
    val = None
    for sec in re.split(r"(?im)^\s*\[\s*", text):
        if not sec.lower().replace(" ", "").startswith("parameters]"):
            continue
        for m in re.finditer(rf"(?im)^\s*{re.escape(key)}\s*=\s*([^\s$#%!]+)", sec):
            try:
                val = float(m.group(1).replace("d", "e").replace("D", "e"))
            except ValueError:
                val = None
    return val

def _run_plan(inp):
    """``(maxcas, maxbch, batch_file_name)`` read from a PHITS input, None where unknown."""
    try:
        text = Path(inp).read_text(errors="replace")
    except OSError:
        return None, None, "batch.out"
    maxcas, maxbch = _param_value(text, "maxcas"), _param_value(text, "maxbch")
    m = re.search(r"(?im)^\s*file\(22\)\s*=\s*(\S+)", text)
    return (int(maxcas) if maxcas else None, int(maxbch) if maxbch else None,
            m.group(1) if m else "batch.out")

def _is_live(stream):
    """True when a redrawn line is seen as one line: a terminal or a Jupyter cell, not a log."""
    if type(stream).__module__.split(".")[0] == "ipykernel":
        return True
    try:
        return bool(stream.isatty())
    except Exception:
        return False

class _ProgressBar:
    """Text progress bar for a PHITS run: histories done out of maxcas x maxbch.

    Uses ``tqdm`` (notebook widget or terminal) when it is installed, else draws its
    own one-line bar on stderr with carriage returns. PHITS reports only at the end of a
    batch; between two reports :meth:`tick` keeps the clock moving, moves the bar on at the
    mean speed of the finished batches (never past the end of the running batch) and says which
    batch is running.
    """

    TICK = 1.0          # seconds between two redraws without news from PHITS

    def __init__(self, total, label, batches=None):
        self.total, self.label, self.n, self.batch = total, label, 0, 0
        self.batches, self.started, self.early = batches, False, False
        self.t0 = self._drawn = self._t_start = self._t_batch = time.time()
        self._tqdm = None
        self._live = _is_live(sys.stderr)
        try:
            from tqdm.auto import tqdm
            self._tqdm = tqdm(total=total, desc=label, unit="hist", unit_scale=True,
                              dynamic_ncols=True, leave=True, postfix=self.status)
            self._tqdm.set_postfix_str(self.status)
        except Exception:
            self._tqdm = None
            self._draw()

    @property
    def status(self):
        """What PHITS is doing now, e.g. ``"batch 3 of 100 running"``."""
        of = f" of {self.batches}" if self.batches else ""
        if self.early:
            return f"finished early after batch {self.batch}{of}"
        if self.batches and self.batch >= self.batches:
            return f"{self.batch}{of} batches done"
        if self.batch or self.started:
            return f"batch {self.batch + 1}{of} running"
        return "initializing: PHITS reads the geometry and data"

    @property
    def shown(self):
        """Histories to show now: those reported, plus an estimate for the running batch."""
        if not self.batch or not self._live or (self.batches and self.batch >= self.batches):
            return self.n
        per_batch, seconds = self.n / self.batch, (self._t_batch - self._t_start) / self.batch
        if seconds <= 0:
            return self.n
        part = min((time.time() - self._t_batch) / seconds, 0.95)
        return int(self.n + part * per_batch)

    def update(self, ncas, batch):
        if ncas <= self.n:
            return
        self.n = ncas
        self.batch, self.started = max(self.batch, batch), True
        self._drawn = self._t_batch = time.time()
        if self._tqdm is not None:
            self._tqdm.set_postfix_str(self.status, refresh=False)
            self._tqdm.update(max(self.n - self._tqdm.n, 0))
        else:
            self._draw()

    def start(self):
        """PHITS has read its data and started the first batch."""
        if not self.started:
            self.started = True
            self._t_start = self._t_batch = time.time()
            if self._tqdm is not None:
                self._tqdm.last_print_t = self._t_start      # no loading time in the speed
            self._refresh()

    def tick(self):
        """Redraw with the current time; does nothing in a log file."""
        # without tqdm every redraw is kept in the notebook file, so redraw less often there
        wait = self.TICK if self._tqdm is not None or sys.stderr.isatty() else 5 * self.TICK
        if self._live and time.time() - self._drawn >= wait:
            self._refresh()

    def _refresh(self):
        self._drawn = time.time()
        if self._tqdm is not None:
            self._tqdm.set_postfix_str(self.status, refresh=False)
            self._tqdm.update(max(self.shown - self._tqdm.n, 0))
            self._tqdm.refresh()
        else:
            self._draw()

    def _draw(self, end=""):
        dt = time.time() - self.t0
        if self.total:
            n = self.shown
            f = min(n / self.total, 1.0)
            w = 30
            bar = "#" * int(round(w * f)) + "-" * (w - int(round(w * f)))
            run = time.time() - self._t_start           # without the loading time before batch 1
            eta = f", ETA {_fmt_time(run / f - run)}" if 0 < f < 1 else ""
            s = (f"\r{self.label}: [{bar}] {100 * f:5.1f}% {n:,}/{self.total:,} histories"
                 f" ({self.status}, {_fmt_time(dt)}{eta})")
        else:
            s = f"\r{self.label}: {self.n:,} histories ({self.status}, {_fmt_time(dt)})"
        sys.stderr.write(s + " " * 4 + end)
        sys.stderr.flush()

    def close(self, ok=True):
        if ok and self.total and self.n < self.total:
            if self.batch:                  # PHITS stopped early by itself (stable windows)
                self.early, self.total = True, self.n
            else:                           # no batch line was seen
                self.n = self.total
                self.batch = self.batches or self.batch
        if self._tqdm is not None:
            t = self._tqdm
            t.total = self.total
            try:
                t.container.children[1].max = self.total       # the notebook widget
            except Exception:
                pass
            t.n = self.n                            # the reported histories, not the estimate
            if ok:
                t.set_postfix_str(self.status, refresh=False)
            t.refresh()
            t.close()
            return
        self._draw(end="\n")

def _fmt_time(s):
    s = int(round(s))
    return f"{s // 3600:d}h{s % 3600 // 60:02d}m{s % 60:02d}s" if s >= 3600 else f"{s // 60:d}m{s % 60:02d}s"

def _progress_default():
    v = os.environ.get("PHITSKIT_PROGRESS", "1").strip().lower()
    return v not in ("0", "false", "no", "off")

# run_phits: see the API reference above

def _popen_tree_kwargs():
    """Start PHITS in its own process group / job so the whole tree can be stopped."""
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}

@contextlib.contextmanager
def _no_interrupt():
    """Ignore further interrupts (a second press of the stop button) while PHITS is stopped."""
    import signal

    if threading.current_thread() is not threading.main_thread():
        yield
        return
    old = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, old if old is not None else signal.default_int_handler)

def _kill_tree(proc, grace=3.0):
    """Stop ``proc`` and its children (:func:`_kill_tree_now`), undisturbed by interrupts."""
    with _no_interrupt():
        _kill_tree_now(proc, grace)

def _kill_tree_now(proc, grace):
    """Stop ``proc`` and every process it started (PHITS, MPI ranks, OpenMP workers).

    Windows: ``taskkill /T /F`` on the process tree (the PowerShell or cmd wrapper, the
    PHITS executable and any ``mpiexec`` children). Linux/macOS: SIGTERM to the run's
    process group, then SIGKILL after ``grace`` seconds. ``psutil`` is used as well when
    installed, to catch children that left the group.
    """
    kids = []
    try:
        import psutil
        try:
            kids = psutil.Process(proc.pid).children(recursive=True)
        except psutil.Error:
            pass
    except ImportError:
        pass
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        import signal

        def group_alive():
            proc.poll()                            # reap the leader so it does not linger
            try:
                os.killpg(proc.pid, 0)
                return True
            except OSError:
                return False

        try:
            os.killpg(proc.pid, signal.SIGTERM)    # start_new_session: pgid == pid
        except OSError:
            pass
        t_end = time.time() + grace
        while group_alive() and time.time() < t_end:
            time.sleep(0.05)
        if group_alive():
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except OSError:
                pass
    for k in kids:                                 # children that left the group
        try:
            k.kill()
        except Exception:
            pass
    if proc.poll() is None:
        try:
            proc.kill()
        except OSError:
            pass
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass

def _run_process(cmd, cwd, env, timeout, quiet, inp, progress, label=None):
    """Popen PHITS, read its console line by line, drive the progress bar, and stop the
    whole process tree on KeyboardInterrupt (Jupyter "Interrupt kernel", Ctrl+C) or timeout."""
    bar = None
    if progress:
        maxcas, maxbch, bfile = _run_plan(inp)
        total = maxcas * maxbch if maxcas and maxbch else None
        batch_path = Path(cwd) / bfile
        try:
            t_start = batch_path.stat().st_mtime
        except OSError:
            t_start = None
        bar = _ProgressBar(total, label or f"PHITS {inp.name}", maxbch)
    lines, lock = [], threading.Lock()
    news = queue.SimpleQueue()          # only this thread draws the bar, the reader never waits

    def seen(line):
        if bar is not None and (_BAT_RE.search(line) or "start calculation" in line):
            news.put(line)

    def show():
        while not news.empty():
            line = news.get()
            m = _BAT_RE.search(line)
            with lock:
                if m:
                    bar.update(int(float(m.group(2))), int(m.group(1)))
                else:
                    bar.start()

    proc = subprocess.Popen(cmd, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, bufsize=1,
                            errors="replace", **_popen_tree_kwargs())

    def reader():
        for line in proc.stdout:
            lines.append(line)
            if not quiet:
                with lock:
                    if bar is None:
                        sys.stdout.write(line)
                        sys.stdout.flush()
                    elif bar._tqdm is not None:
                        bar._tqdm.write(line.rstrip("\n"))
                    else:                         # clear the bar, print the line, redraw
                        sys.stderr.write("\r" + " " * 100 + "\r")
                        sys.stderr.flush()
                        sys.stdout.write(line)
                        sys.stdout.flush()
                        bar._draw()
            seen(line)

    t = threading.Thread(target=reader, daemon=True)
    t.start()
    deadline = None if timeout is None else time.time() + timeout
    ok = False
    try:
        while proc.poll() is None:
            try:
                proc.wait(timeout=0.5)            # short waits keep Ctrl+C / interrupt responsive
            except subprocess.TimeoutExpired:
                pass
            if bar is not None:
                try:                              # fallback: PHITS rewrites batch.out each batch
                    st = batch_path.stat()
                    if t_start is None or st.st_mtime > t_start:
                        t_start = st.st_mtime
                        seen(batch_path.read_text(errors="replace"))
                except OSError:
                    pass
                show()
                with lock:
                    bar.tick()
            if deadline is not None and time.time() > deadline:
                _kill_tree(proc)
                t.join(2)
                raise subprocess.TimeoutExpired(cmd, timeout, output="".join(lines))
        t.join(5)                                 # drain the rest of the console output
        if bar is not None:
            show()
        ok = proc.returncode == 0
    except KeyboardInterrupt:
        _kill_tree(proc)
        if bar is not None:
            bar.close(False)
            bar = None
        sys.stderr.write(f"\nPHITS run stopped by the user ({inp.name}); PHITS and its "
                         "child processes were terminated. Tally files hold the results up "
                         "to the last completed batch, if any.\n")
        sys.stderr.flush()
        raise
    finally:
        if proc.poll() is None:
            _kill_tree(proc)
        if bar is not None:
            bar.close(ok)
    return subprocess.CompletedProcess(cmd, proc.returncode, stdout="".join(lines), stderr="")

# read_tdeposit_reg: see the API reference above

# values_from_tally: see the API reference above
```

## src/phitskit/plotting.py

```python
"""Matplotlib views of MRCP phantoms: exact planar cuts, orthogonal triplets,
shaded 3D-like projections and 3D organ surfaces."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch

from .naming import display_label
from .organs import GROUP_COLORS
from .render import VIEWS, project, shade

__all__ = ["use_style", "plot_slice", "plot_orthogonal", "plot_projection",
           "plot_organ_3d", "group_legend", "slice_outlines", "plot_outlines"]

_AXNAME = {"x": "x (cm)  [+ = phantom left]", "y": "y (cm)  [+ = posterior]",
           "z": "z (cm)  [+ = superior]"}
_PLANE = {"x": "Sagittal", "y": "Coronal", "z": "Transverse"}

def _label(ph):
    return getattr(ph, "label", f"MRCP-{ph.sex}")

def _voxel_slice(ph, ax, axis, value, color_by, values, cmap, norm,
                 include, exclude, include_groups, exclude_groups, slice_resolution=0.1):
    """Draw one voxel plane with imshow; returns (tags present, in-plane axes)."""
    from matplotlib.colors import to_rgba

    ai = "xyz".index(axis)
    lo, hi = ph.bounds
    a, b = [c for c in "xyz" if c != axis]
    ia, ib = "xyz".index(a), "xyz".index(b)
    if hasattr(ph, "slice_labels"):      # CSG phantom: evaluate the plane from the surfaces
        lab2d, extent = ph.slice_labels(axis, value, resolution=slice_resolution)
        lab = lab2d.T
    else:
        k = ph.index_of(axis, value)
        lab = np.take(ph.labels, k, axis=ai)
        extent = (lo[ia], hi[ia], lo[ib], hi[ib])
    if include or exclude or include_groups or exclude_groups:
        sel = np.zeros(int(ph.labels.max()) + 1, bool)
        ids = list(include or []) + (ph.ids_in_groups(include_groups) if include_groups else [])
        sel[ids if ids else list(ph.organs)] = True
        exc = list(exclude or []) + (ph.ids_in_groups(exclude_groups) if exclude_groups else [])
        if exc:
            sel[exc] = False
        sel[0] = False
        lab = np.where(sel[lab], lab, 0)
    uniq = np.unique(lab[lab > 0])
    rgba = np.zeros(lab.shape + (4,))
    if len(uniq):
        lut = ph.colors_for(uniq, color_by=color_by, values=values, cmap=cmap, norm=norm)
        on = lab > 0
        rgba[on] = lut[np.searchsorted(uniq, lab[on])]
    # array is (n_a, n_b): transpose so rows = b, and draw with origin lower
    ax.imshow(rgba.transpose(1, 0, 2), origin="lower", interpolation="nearest",
              extent=extent, aspect="auto")
    return uniq, (a, b)

# use_style: see the API reference above

# group_legend: see the API reference above

def _legend_or_cbar(ph, ax, tags, color_by, legend, mappable_info):
    if color_by == "group" and legend:
        group_legend(ax, {ph.organs[u].group for u in np.unique(tags).tolist()})
    elif color_by == "value" and mappable_info is not None:
        import matplotlib as mpl

        cmap, norm, label = mappable_info
        sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
        cb = plt.colorbar(sm, ax=ax, fraction=0.046, pad=0.04, shrink=0.6)
        cb.set_label(label)

def _value_norm(values, log):
    import matplotlib as mpl

    v = np.array([x for x in values.values() if x is not None and np.isfinite(x)], float)
    if log:
        v = v[v > 0]
        return mpl.colors.LogNorm(v.min(), v.max())
    return mpl.colors.Normalize(v.min(), v.max())

# --------------------------------------------------------------------------- region outlines
OUTLINE_STYLE = {"color": "white", "linewidth": 0.8, "alpha": 0.95}
"""Default line style of :func:`plot_outlines` (keyword arguments of ``LineCollection``):
white, readable on every color of ``jet``, with a thin dark halo (``halo``) for light areas."""
OUTLINE_HALO = {"linewidth": 1.8, "foreground": "black", "alpha": 0.6}
"""Dark halo under the outlines (``matplotlib.patheffects.Stroke`` arguments)."""

def _outline_keys(ph, ids, level):
    """Integer key per organ ID: boundaries are drawn where the key changes."""
    ids = np.asarray(ids)
    if level == "organ":
        return ids
    if level == "body":
        return (ids > 0).astype(int)
    if level == "group":
        groups = sorted({o.group for o in ph.organs.values()})
        lut = {i: groups.index(o.group) + 1 for i, o in ph.organs.items()}
        return np.array([lut.get(int(i), 0) if i > 0 else 0 for i in ids.ravel()],
                        int).reshape(ids.shape)
    raise ValueError("level must be 'organ', 'group' or 'body'")

def _grid_segments(lab, ea, eb):
    """Pixel-edge segments between cells of ``lab[i, j]`` (``i`` along ``ea``) whose keys differ,
    and between body cells and the grid border."""
    pad = np.pad(lab, 1)
    ea = np.concatenate([[ea[0]], ea, [ea[-1]]])
    eb = np.concatenate([[eb[0]], eb, [eb[-1]]])
    segs = []
    # edges normal to a: between pad[i, j] and pad[i+1, j], at a = edge i of the original grid
    i, j = np.nonzero(pad[:-1, 1:-1] != pad[1:, 1:-1])
    a = ea[i + 1]
    segs.append(np.stack([np.stack([a, eb[j + 1]], 1), np.stack([a, eb[j + 2]], 1)], 1))
    i, j = np.nonzero(pad[1:-1, :-1] != pad[1:-1, 1:])
    b = eb[j + 1]
    segs.append(np.stack([np.stack([ea[i + 1], b], 1), np.stack([ea[i + 2], b], 1)], 1))
    return np.concatenate(segs)

# slice_outlines: see the API reference above

def _set_title(ax, title, auto, **kw):
    """Title of a figure: ``True`` = the automatic text ``auto``, a string = that text,
    ``False`` or None = no title (a title already on ``ax`` is left alone)."""
    if title is True:
        ax.set_title(auto, **kw)
    elif title not in (False, None):
        ax.set_title(str(title), **kw)

# spectra: neutrons are blue and photons red; every further spectrum in a figure gets the next
# shade and line style
SPECTRUM_COLORS = {"neutron": ("#1f5fd6", "#6fb1f5", "#0b2a6b", "#3fa0c8"),
                   "photon": ("#d62728", "#f58a7a", "#7a0f14", "#e0559a")}
_SPECTRUM_STYLES = ("-", "--", ":", "-.")

def _spectrum_legend(ax, runs, title=False, **legend_kw):
    """Color, legend and title of the spectra on ``ax``: ``runs`` = ``[(name, [(particle,
    artist), ...]), ...]``, added to the runs drawn on ``ax`` before. One run: the legend says
    only "neutron" / "photon"; more runs: it names the run too, and there is no automatic title."""
    runs = getattr(ax, "_phitskit_spectra", []) + list(runs)
    ax._phitskit_spectra = runs
    names = [n for n, _ in runs]
    if len(set(names)) < len(names):               # two runs with one name: number them
        names = [f"{n} ({names[:i + 1].count(n)})" if names.count(n) > 1 else n
                 for i, n in enumerate(names)]
    for i, (name, (_, curves)) in enumerate(zip(names, runs)):
        for part, art in curves:
            shades = SPECTRUM_COLORS[part]
            art.set_edgecolor(shades[i % len(shades)])
            art.set_linestyle(_SPECTRUM_STYLES[i % len(_SPECTRUM_STYLES)])
            art.set_label(part if len(runs) == 1 else f"{name}, {part}")
    ax.legend(**legend_kw)
    old = getattr(ax, "_phitskit_auto_title", None)
    if len(runs) > 1 and old and ax.get_title() == old:
        ax.set_title("")                           # it named the first run only
    if title is True and len(runs) == 1:
        parts = [p for p, _ in runs[0][1]]
        ax._phitskit_auto_title = (f"{names[0]}: {' and '.join(parts)} "
                                   f"{'spectra' if len(parts) > 1 else 'spectrum'} at the beam port")
        ax.set_title(ax._phitskit_auto_title)
    elif title is not True:
        _set_title(ax, title, "")

# plot_outlines: see the API reference above

# plot_slice: see the API reference above

# plot_orthogonal: see the API reference above

# plot_projection: see the API reference above

# plot_organ_3d: see the API reference above
```

## src/phitskit/render.py

```python
"""Fast pure-numpy renderer for tetrahedral phantoms: an orthographic z-buffer
projection with Lambert shading from true surface normals.

Only the *boundary* triangles of the selected set of tetrahedra can be the first
surface a viewing ray meets, so those are extracted (one sort of 64-bit face keys)
and splatted onto the image plane on a barycentric lattice finer than a pixel.
The nearest sample along the viewing direction wins each pixel.
"""
from __future__ import annotations

import numpy as np

__all__ = ["VIEWS", "boundary_faces", "project", "shade"]

# view -> (u axis, u sign, v axis, depth axis, depth sign); v is always +z (up).
# MRCP convention: +x = phantom's left, +y = posterior, +z = superior.
# Image "right" is the viewer's right: in the front view the phantom's right
# side appears on the image left, as in an anatomical (radiological) front view.
VIEWS = {
    "front": (0, +1, 2, 1, +1),   # viewer at -y looking +y
    "back":  (0, -1, 2, 1, -1),   # viewer at +y looking -y
    "left":  (1, +1, 2, 0, -1),   # viewer on the phantom's left (+x)
    "right": (1, -1, 2, 0, +1),   # viewer on the phantom's right (-x)
}

_FACES = np.array([[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]])

# boundary_faces: see the API reference above

def _tri_lattice(m: int) -> np.ndarray:
    pts = [(i, j, m - i - j) for i in range(m + 1) for j in range(m + 1 - i)]
    return np.asarray(pts, np.float32) / m

# project: see the API reference above

# shade: see the API reference above

# voxel_project: see the API reference above

# voxel_surface: see the API reference above
```

## src/phitskit/simulate.py

```python
DEFAULT_RUN_DIR = Path("phitskit_runs")

def _tail(path: Path, n=40) -> str:
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return "(no phits.out)"
    return "\n".join(lines[-n:])

# CamelCase names of phitskit < 0.16, kept as aliases
PHITSRunError = phits_run_error
```

## src/phitskit/tally.py

```python
"""Readers for PHITS mesh-tally outputs (ANGEL format).

PHITS writes every tally as an ANGEL file: header lines ``key = value``, then one or more
pages separated by ``#newpage:``. On each page, a 1D result is a table::

    h: n            x            y1(all     ),hh0l   ...
    #  z-lower      z-upper      all          r.err
       0.0000E+00   1.0000E-01   1.2345E-03   0.0123

and a 2D result is an ``hc:`` block giving the two axes, followed by the values row by
row (relative errors are then written to ``<file>_err.out``)::

    hc:  y =  37.25 to -37.25 by 1.26 ; x = -97.46 to 97.46 by 1.09 ;
     0.000E+00  0.000E+00 ...

:func:`read_tally` handles both and returns a :class:`tally_result`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from ._compat import renamed_kwargs

__all__ = ["tally_table", "tally_map", "tally_result", "read_tally", "read_depth_dose", "read_let_spectra",
           "dose_averaged_let"]

_NUM = r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eEdD][-+]?\d+|[-+]\d{3})?"
_NUM_RE = re.compile(_NUM)
_ROW = re.compile(r"^\s*" + _NUM)
_FORTRAN_EXP = re.compile(r"^([-+]?(?:\d+\.\d*|\.\d+|\d+))([-+]\d{3})$")

# tally_table: see the API reference above

# tally_map: see the API reference above

# tally_result: see the API reference above

def _num(tok: str) -> float:
    """Float from a PHITS/Fortran number token (also ``1.2345-100`` and ``1.0D+00``)."""
    t = tok.replace("D", "E").replace("d", "E")
    if "E" not in t and "e" not in t:
        m = _FORTRAN_EXP.match(t)
        if m:
            t = m.group(1) + "E" + m.group(2)
    return float(t)

def _nums(line: str) -> list:
    return [_num(v) for v in _NUM_RE.findall(line)]

def _header(lines):
    hdr = {}
    for l in lines:
        if l.startswith("#newpage") or l.startswith("h:") or re.match(r"^h[a-z0-9]:", l):
            break
        m = re.match(r"^\s*([A-Za-z0-9\-\(\)]+)\s*=\s*([^#$]*?)\s*(?:[#$]\s*(.*))?$", l)
        if m:
            key, val, com = m.group(1).lower(), m.group(2).strip(), (m.group(3) or "").strip()
            hdr.setdefault(key, val)
            if key == "unit" and "unit is" in com:
                u = com.split("unit is", 1)[1].strip(" []")
                while u.endswith(")") and u.count(")") > u.count("("):   # PHITS writes "[MeV/source)]"
                    u = u[:-1]
                hdr["unit_text"] = u
    return hdr

_PAGE_NO = re.compile(r"^#\s+no\.\s*=\s*(\d+)(.*)$")
_PAGE_RANGE = re.compile(r"^#\s+([A-Za-z]+)\s*=\s*\(\s*(" + _NUM + r")\s+-\s+(" + _NUM + r")\s*\)")
_MAP_START = re.compile(r"^h[a-z0-9]:\s*y\s*=", re.I)   # hc:, h2:, hd: ... (2D map)
_LABEL = re.compile(r"^([xy]):\s*(.*?)\s*$")
_HC = re.compile(r"y\s*=\s*(" + _NUM + r")\s+to\s+(" + _NUM + r")\s+by\s+(" + _NUM + r")\s*;"
                 r"\s*x\s*=\s*(" + _NUM + r")\s+to\s+(" + _NUM + r")\s+by\s+(" + _NUM + ")")

def _parse_page_line(l, page):
    """Update ``page`` from a page-header comment line; return True if the line was one."""
    m = _PAGE_NO.match(l)
    if m:
        page.clear()
        page["no"] = int(m.group(1))
        rest = m.group(2)
        for k, v in re.findall(r"([A-Za-z][A-Za-z\-]*)\s*=\s*(" + _NUM + r")(?![\w.])", rest):
            x = _num(v)
            page[k.lower()] = int(x) if float(x).is_integer() else x
        pm = re.search(r"part\.?\s*=\s*(\S+)", rest)
        if pm:
            page["part"] = pm.group(1)
        return True
    m = _PAGE_RANGE.match(l)
    if m:
        k = m.group(1).lower()
        a, b = _num(m.group(2)), _num(m.group(3))
        page[k + "_range"] = (a, b)
        page[k] = 0.5 * (a + b)
        return True
    return False

# read_tally: see the API reference above

# read_depth_dose: see the API reference above

# read_let_spectra: see the API reference above

# dose_averaged_let: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
Table = tally_table
Map = tally_map
Tally = tally_result
```

## src/phitskit/tetmesh.py

```python
"""Readers for PHITS tetrahedral geometry (TetGen ``.node`` / ``.ele`` files, ``LAT=3``)."""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np

__all__ = ["tet_mesh", "read_node", "read_ele"]

def _read_table(path: Path, dtype) -> np.ndarray:
    """Fast whitespace table reader (pandas C engine if available, numpy otherwise).

    Skips everything up to and including the header line (comment lines included).
    """
    skip = _header_line(path) + 1
    try:
        import pandas as pd

        return pd.read_csv(path, sep=r"\s+", skiprows=skip, header=None, comment="#",
                           engine="c", dtype=dtype).to_numpy()
    except ImportError:  # pragma: no cover
        return np.loadtxt(path, skiprows=skip, comments="#", dtype=dtype, ndmin=2)

def _header_line(path: Path) -> int:
    """0-based line number of the first non-comment, non-blank line."""
    with open(path, "r") as fh:
        for i, line in enumerate(fh):
            if line.split("#", 1)[0].strip():
                return i
    raise ValueError(f"Empty file: {path}")

def _header(path: Path) -> list[int]:
    with open(path, "r") as fh:
        for line in fh:
            s = line.split("#", 1)[0].strip()
            if s:
                return [int(float(t)) for t in s.split()]
    raise ValueError(f"Empty file: {path}")

# read_node: see the API reference above

# read_ele: see the API reference above

# tet_mesh: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
TetMesh = tet_mesh
```

## src/phitskit/tolerance.py

```python
"""Normal-tissue dose limits and a tolerance check for BNCT organ doses.

BNCT is given in one session, so the weighted (photon isoeffective) dose of an organ, in Gy-Eq
or Gy (IsoE), is compared with **single-fraction** limits. Four sets of limits are bundled:

=================  =================================================================================
``"bnct"``         Limits used in BNCT clinics and trials: normal brain (IAEA 2023), oral mucosa
                   (JHN002 trial, accelerator BNCT with borofalan) and scalp skin (JG002 trial).
``"tg101"``        Single-fraction limits for stereotactic radiotherapy (AAPM TG-101, 2010): point
                   doses for serial organs (spinal cord, oesophagus, bowel ...).
``"conventional"`` Limits for conventional 2 Gy fractions (QUANTEC 2010, Emami 1991, the Italian
                   AIRO head-and-neck guideline 2014, thyroid review 2022), given as EQD2 and
                   converted to an isoeffective single dose with the linear-quadratic model.
``"icrp118"``      Thresholds of tissue reactions after an acute exposure (ICRP 103 and 118):
                   lens, gonads and red bone marrow. Relevant for organs far from the beam.
=================  =================================================================================

>>> import phitskit as pk
>>> pk.tolerance_table()                           # every limit, its effect and source
>>> chk = res.tolerance_check(proto, minutes=45)   # res: a bnct_dose_result
>>> chk[chk.status == "exceeded"]                  # organs over a limit and the effect expected
>>> print(res.tolerance_report(proto, minutes=45))
>>> res.max_irradiation_time(proto)                # minutes until the first BNCT/TG-101 limit

Limitations
-----------
* A ``max`` limit (point or small-volume dose) is compared with the organ's **peak** dose from
  the organ dose mesh of the run (:meth:`phitskit.bnct_dose_result.organ_peak`; highest 0.5 cm
  bin by default, ``peak="D0.1cc"`` etc. for a volume metric), column ``basis``. Organs outside
  the mesh, and runs without one, fall back to the organ **mean**, a lower bound of the peak:
  ``exceeded`` is then certain, but ``ok`` does not prove that the peak is below the limit
  (status ``ok (mean only)``). In BNCT the peak of skin, mucosa and brain near the beam is
  often 2-3 times the organ mean.
* The linear-quadratic conversion of fractionated limits to one fraction is uncertain above
  about 8-10 Gy per fraction; the ``tg101`` and ``bnct`` limits are measured single-session data
  and take priority where they exist.
* Limits are for photon-isoeffective doses. The BNCT weighted dose uses fixed RBE and CBE
  factors (:class:`phitskit.bnct_protocol`), which carry their own uncertainty.
* Not for clinical decisions: the values are for research and teaching.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, replace

__all__ = ["tolerance_limit", "TOLERANCE_LIMITS", "TOLERANCE_SOURCES", "TOLERANCE_SETS",
           "tolerance_table", "eqd2", "single_fraction_dose", "check_tolerance",
           "tolerance_report", "max_irradiation_time"]

TOLERANCE_SETS = ("bnct", "tg101", "conventional", "icrp118")

# TOLERANCE_SOURCES: see the API reference above

# tolerance_limit: see the API reference above

# eqd2: see the API reference above

# single_fraction_dose: see the API reference above

def _L(*a, **k):
    return tolerance_limit(*a, **k)

_CONT = r"content|air|blood"
TOLERANCE_LIMITS: list[tolerance_limit] = [
    # ---- BNCT clinical (single session, Gy-Eq)
    _L("brain", r"^brain$|^brain_|_brain$", 12.0, "max",
       "Symptomatic brain radiation necrosis and brain edema (headache, seizures, neurological "
       "deficits; treated with steroids or bevacizumab).",
       "Normal-brain peak 10-12 Gy (IsoE) used in BNCT; brain edema in 48 % (grade 3: 11 %) "
       "of JG002 patients at median peak 10.9 Gy-Eq (re-irradiated brain).",
       "IAEA2023", "bnct"),
    _L("brain", r"^brain$|^brain_|_brain$", 6.0, "mean",
       "Brain radiation necrosis, edema and late cognitive decline.",
       "Mean normal-brain dose 2-6 Gy (W) without grade 3-4 toxicity (first-line BNCT).",
       "IAEA2023", "bnct"),
    _L("oral_mucosa", r"oral_mucosa|mucosa", 12.0, "max",
       "Oral mucositis (pain, dysphagia, weight loss); also dysgeusia and dry mouth. Usually heals "
       "within about 3-4 weeks.",
       "Prescribed mucosa peak 12 Gy-Eq: mucositis grade 1-2 in 57 %, grade 3 in 5 % (JHN002); "
       "10-12 Gy (W) in other BNCT trials.",
       "JHN002", "bnct"),
    _L("skin", r"^skin", 8.5, "max",
       "Alopecia (hair loss, recovers in about 5 months), radiation dermatitis (erythema, "
       "desquamation); ulceration at much higher doses.",
       "Scalp peak 8.5 Gy-Eq in JG002 (from the phase I trial): alopecia in 67 %, no grade 3-4 "
       "skin reactions.",
       "JG002", "bnct"),
    # ---- AAPM TG-101, one fraction, point maxima
    _L("spinal_cord", r"spinal_cord|spine_cord|cord", 14.0, "max",
       "Radiation myelitis (paralysis, sensory loss); irreversible.", "Grade 3+ myelitis.",
       "TG101", "tg101", exclude=_CONT),
    _L("brainstem", r"brain_?stem", 15.0, "max",
       "Cranial neuropathy, brainstem necrosis.", "Grade 3+ cranial neuropathy.", "TG101", "tg101"),
    _L("optic_pathway", r"optic|chiasm", 10.0, "max",
       "Optic neuritis, optic neuropathy (vision loss).", "Grade 3+ neuritis.", "TG101", "tg101"),
    _L("cochlea", r"cochlea|inner_ear", 9.0, "max",
       "Sensorineural hearing loss.", "Grade 3+ hearing loss.", "TG101", "tg101"),
    _L("oesophagus", r"oesophag|esophag", 15.4, "max",
       "Esophageal stenosis or fistula; acute esophagitis (dysphagia).",
       "Grade 3+ stenosis / fistula.", "TG101", "tg101"),
    _L("trachea", r"trachea", 20.2, "max", "Tracheal stenosis or fistula.",
       "Grade 3+ stenosis / fistula.", "TG101", "tg101"),
    _L("bronchi", r"bronch|^bb", 13.3, "max", "Bronchial stenosis, atelectasis.",
       "Grade 3+ stenosis / atelectasis.", "TG101", "tg101"),
    _L("heart", r"heart|ventricle|atrium", 22.0, "max", "Pericarditis.",
       "Grade 3+ pericarditis.", "TG101", "tg101", exclude=_CONT),
    _L("skin", r"^skin", 26.0, "max", "Skin ulceration.", "Grade 3+ ulceration.",
       "TG101", "tg101"),
    _L("stomach", r"stomach", 12.4, "max", "Gastric ulceration.", "Grade 3+ ulceration.",
       "TG101", "tg101"),
    _L("small_intestine", r"small_intestine|duoden|jejun|ileum", 15.4, "max",
       "Enteritis, bowel obstruction.", "Grade 3+ enteritis / obstruction.", "TG101", "tg101"),
    _L("colon", r"colon", 18.4, "max", "Colitis, fistula.", "Grade 3+ colitis / fistula.",
       "TG101", "tg101"),
    _L("rectum", r"rectum", 18.4, "max", "Proctitis, fistula.", "Grade 3+ proctitis / fistula.",
       "TG101", "tg101"),
    _L("urinary_bladder", r"bladder(?!.*gall)|urinary_bladder", 18.4, "max",
       "Cystitis, fistula.", "Grade 3+ cystitis / fistula.", "TG101", "tg101",
       exclude=r"content|gall"),
    # ---- conventional fractionation (EQD2), converted with the LQ model
    _L("brain", r"^brain$|^brain_|_brain$", 60.0, "max",
       "Symptomatic brain necrosis.", "Dmax(1 cc) 60 Gy; TD5/5 1/3 volume 60 Gy.",
       "AIRO2014", "conventional", "eqd2", 2.0),
    _L("spinal_cord", r"spinal_cord|cord", 50.0, "max",
       "Radiation myelopathy.", "Dmax 50 Gy: myelopathy 0.2 %.", "QUANTEC", "conventional",
       "eqd2", 2.0, exclude=_CONT),
    _L("brainstem", r"brain_?stem", 54.0, "max", "Permanent cranial neuropathy or necrosis.",
       "Dmax 54 Gy: < 5 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("optic_pathway", r"optic|chiasm", 55.0, "max", "Optic neuropathy (blindness).",
       "Dmax 55 Gy: < 3 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("cochlea", r"cochlea|inner_ear", 45.0, "mean", "Sensorineural hearing loss.",
       "Mean 45 Gy: < 30 %.", "QUANTEC", "conventional", "eqd2", 3.0),
    _L("eye (retina)", r"eye_bulb|eyeball|retina|^eye$|^eyes?_(left|right)$", 54.0, "max",
       "Radiation retinopathy (loss of vision).", "Retina Dmax(0.1 cc) 54 Gy.", "AIRO2014",
       "conventional", "eqd2", 3.0, exclude=r"lens|content"),
    _L("lens", r"lens", 10.0, "max", "Cataract needing surgery.", "TD5/5 10 Gy.",
       "Emami1991", "conventional", "eqd2", 1.2),
    _L("parotid", r"parotid", 25.0, "mean",
       "Xerostomia (dry mouth: long-term loss of saliva, dental caries, difficulty eating); "
       "acute parotitis in BNCT.", "Mean 25 Gy (both glands): saliva < 25 % of baseline in < 20 %.",
       "QUANTEC", "conventional", "eqd2", 3.0),
    _L("submandibular", r"submaxillary|submandibular|sublingual", 35.0, "mean",
       "Xerostomia, submandibular sialadenitis.", "Mean < 35 Gy.", "AIRO2014", "conventional",
       "eqd2", 3.0),
    _L("thyroid", r"thyroid", 40.0, "mean", "Hypothyroidism (months to years later).",
       "Mean < 40 Gy, V50 < 50 %.", "Chow2022", "conventional", "eqd2", 3.0),
    _L("pituitary", r"pituitary", 50.0, "max",
       "Hypopituitarism (growth hormone, gonadotropin, ACTH, TSH deficiency); "
       "hyperprolactinaemia.", "Dmax < 50 Gy.", "AIRO2014", "conventional", "eqd2", 2.0),
    _L("mandible", r"mandible", 70.0, "max", "Osteoradionecrosis of the jaw.",
       "Dmax(1 cc) 70-73.5 Gy.", "AIRO2014", "conventional", "eqd2", 3.0),
    _L("larynx", r"larynx", 44.0, "mean", "Laryngeal edema, dysphonia, aspiration.",
       "Mean < 44 Gy.", "QUANTEC", "conventional", "eqd2", 3.0),
    _L("oesophagus", r"oesophag|esophag", 34.0, "mean", "Acute esophagitis (grade 3+).",
       "Mean < 34 Gy: 5-20 %.", "QUANTEC", "conventional", "eqd2", 10.0),
    _L("lungs", r"lung", 20.0, "mean", "Symptomatic radiation pneumonitis.",
       "Mean 20 Gy: ~20 %.", "QUANTEC", "conventional", "eqd2", 3.0, exclude=_CONT),
    _L("heart", r"heart|ventricle|atrium", 26.0, "mean", "Pericarditis.", "Mean < 26 Gy: < 15 %.",
       "QUANTEC", "conventional", "eqd2", 3.0, exclude=_CONT),
    _L("liver", r"liver", 30.0, "mean", "Radiation-induced liver disease.",
       "Mean < 30-32 Gy: < 5 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("kidneys", r"kidney", 18.0, "mean", "Renal dysfunction.",
       "Bilateral mean < 15-18 Gy: < 5 %.", "QUANTEC", "conventional", "eqd2", 2.0),
    _L("stomach", r"stomach", 50.0, "mean", "Ulceration, perforation.", "TD5/5 whole organ 50 Gy.",
       "Emami1991", "conventional", "eqd2", 3.0),
    _L("small_intestine", r"small_intestine", 40.0, "mean", "Obstruction, perforation, fistula.",
       "TD5/5 whole organ 40 Gy.", "Emami1991", "conventional", "eqd2", 3.0),
    _L("rectum", r"rectum", 60.0, "mean", "Severe proctitis, necrosis, stenosis.",
       "TD5/5 whole organ 60 Gy.", "Emami1991", "conventional", "eqd2", 3.0),
    _L("urinary_bladder", r"urinary_bladder|^bladder", 65.0, "mean",
       "Symptomatic bladder contracture and volume loss.", "TD5/5 whole organ 65 Gy.",
       "Emami1991", "conventional", "eqd2", 3.0),
    # ---- ICRP: thresholds of tissue reactions after an acute exposure
    _L("lens", r"lens", 0.5, "mean", "Lens opacities and cataract (years later).",
       "Threshold ~0.5 Gy (ICRP 118).", "ICRP118", "icrp118"),
    _L("red_bone_marrow", r"spongiosa|spogiosa", 0.5, "mean",
       "Depression of blood cell production (hematopoiesis); mean over all spongiosa (red marrow).",
       "Threshold ~0.5 Gy.",
       "ICRP118", "icrp118"),
    _L("testes", r"testis|testes", 0.1, "mean", "Temporary sterility (low sperm count).",
       "Threshold ~0.1-0.15 Gy.", "ICRP118", "icrp118"),
    _L("testes", r"testis|testes", 3.5, "mean", "Permanent sterility.", "Threshold 3.5-6 Gy.",
       "ICRP118", "icrp118"),
    _L("ovaries", r"ovar", 2.5, "mean", "Permanent sterility, early menopause.",
       "Threshold 2.5-6 Gy.", "ICRP118", "icrp118"),
]

# alpha/beta of the single-session limits, for their EQD2 column (late effects ~2-3 Gy, acute
# mucosa and skin reactions ~10 Gy, lens ~1.2 Gy)
_AB = {"brain": 2.0, "spinal_cord": 2.0, "brainstem": 2.0, "optic_pathway": 2.0,
       "oral_mucosa": 10.0, "skin": 10.0, "lens": 1.2, "red_bone_marrow": 10.0}
TOLERANCE_LIMITS = [replace(lim, alpha_beta=_AB[lim.organ])
                    if lim.fractionation == "single" and lim.organ in _AB else lim
                    for lim in TOLERANCE_LIMITS]

def _select(sets, limits):
    if limits is None:
        limits = TOLERANCE_LIMITS
    else:
        limits = list(limits)
    if sets is not None:
        sets = (sets,) if isinstance(sets, str) else tuple(sets)
        limits = [lim for lim in limits if lim.set in sets]
    return limits

# tolerance_table: see the API reference above

# check_tolerance: see the API reference above

# tolerance_report: see the API reference above

# max_irradiation_time: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
ToleranceLimit = tolerance_limit
```

## src/phitskit/voxel.py

```python
"""ICRP Publication 110 adult reference *voxel* phantoms as distributed with PHITS
(``<PHITS>/sample/icrp/voxel``: ``male.inp`` + ``male-lattice.inp``, ``female.inp`` +
``female-lattice.inp``).

The phantom is a PHITS repeated lattice (``lat=1``) of one unit voxel; every lattice
element holds a universe number equal to the ICRP 110 organ ID (1-141). The universe
used for the space around the body (555 in the PHITS files) is treated as outside.
"""
from __future__ import annotations

import ast
import hashlib
import operator
import os
import re
from pathlib import Path

import numpy as np

from .organs import organ
from .phantom import phantom_base
from .paths import cache_dir, find_phits_path

__all__ = ["ICRP110_ORGANS", "voxel_files", "read_voxel_input", "read_lattice",
           "voxel_phantom", "load_voxel"]

# ICRP110_ORGANS: see the API reference above

_SEX = {"AM": "male", "AF": "female"}

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos}

def _num(expr: str) -> float:
    """Evaluate a simple PHITS arithmetic expression such as ``-27.1399+0.001``."""
    def ev(n):  # noqa: D401 - small recursive evaluator
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.BinOp):
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp):
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError(expr)
    return ev(ast.parse(expr.replace("**", "^").replace("^", "**"), mode="eval").body)

# voxel_files: see the API reference above

def _sections(lines):
    """``{section_name_lower: (first_line_index, end_index_exclusive)}`` of a PHITS input."""
    heads = [(i, re.match(r"^\s*\[\s*([^\]]+?)\s*\]", l).group(1).lower())
             for i, l in enumerate(lines) if re.match(r"^\s*\[\s*[^\]]+\]", l)]
    out = {}
    for k, (i, name) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        out.setdefault(name, (i, end))
    return out

# read_voxel_input: see the API reference above

# read_lattice: see the API reference above

# voxel_phantom: see the API reference above

# load_voxel: see the API reference above

# CamelCase names of phitskit < 0.16, kept as aliases
VoxelPhantom = voxel_phantom
```

# 6. Changelog

History of the library. An older entry may describe behavior that has changed since.

## Changelog

### 0.19.0 — 2026-12-28

**The "other" dose is optional, and left out by default**

- **Changed doses:** BNCT doses now count boron, nitrogen, hydrogen and photons. The `other` component
  (neutron kerma of O, C, P, Ca ...) is nearly negligible and no longer part of the organ, tumor and
  target doses, DVHs, tolerance checks, irradiation times, dose maps, figures and the dose report.
- `pk.simulate_bnct(..., include_other=True)` counts it, as phitskit < 0.19 did. On a finished
  result, `res.include_other = True` does the same.
- PHITS still scores it in every run, so finished runs are reused and the option needs no new run.
  `res.to_dataframe()` and `res.map("other")` always show it.
- Effect in finished PHITS runs of the validation (ORNL adult male and MRCP-AM, 40 to 150 ppm in
  the tumor): the mean GTV dose is 0.1 to 0.4 % lower and the mean brain dose 0.9 to 2.3 % lower
  (details).
- The validation scripts in `validation/brain_bnct` set `include_other=True`, so they still give
  the published results.

### 0.18.1 — 2026-12-27

**Organ names with spaces in figures**

- Figures show organ and tissue-group names with spaces: "skin head insensitive" instead of
  "skin_head_insensitive", and "skin head sensitive (50-100)" with a space before the bracket. This
  covers `plot_organs`, `plot_organ_dvh`, the tissue-group legends, the title of `plot_organ_3d` and
  the names in `plot_3d`. Tables, reports and lookups keep the names with `_`.
- The x axis of `plot_organs` no longer shows the proton current ("1 mA").
- The guide explains the `other` dose component and the "(50-100)" of the MRCP skin names.

### 0.18.0 — 2026-12-25

**The optimized BSA is now called R-0223**

- `pk.load_bsa("R-0223")`, `pk.load_dump("R-0223")` and the class `pk.r_0223_bsa` are the names to
  use. Plots, summaries, the dose report, the documentation and the blueprint say R-0223 too.
- The old names (`"ardana-sardjono"`, `pk.ardana_sardjono_bsa`, `pk.ArdanaSardjonoBSA`) still work,
  without a warning. The key of this design in `pk.BSA_MODELS` is now `"R-0223"`.
- Finished runs and downloaded dumps are still found: run folders, the dump file and the PHITS input
  title keep the old key `bsa_ardana_sardjono`.
- Ardana & Sardjono (2017) stays cited as the source of the baseline layout.

### 0.17.0 — 2026-12-25

**A message before the progress bar, title=False everywhere, blue neutrons and red photons**

- `pk.simulate_bnct()` says what it does before the progress bar appears: finding the beam position,
  checking for a collision and writing the PHITS input, and writing the beam dump the first time a
  dump is used. With a BSA model as the beam it also says that PHITS simulates the BSA first.
  `verbose=False` hides these messages.
- `pk.simulate_bsa()` names the WWG generator in its message and on its progress bar
  ("BSA step 1/2, WWG generator").
- Every plotting function and method takes `title=`: `False` for no title, `True` for the automatic
  one, or your own text. Figures that had a title keep it by default; the others still have none.
- **Changed colors:** in `plot_spectrum()` and `pk.plot_dump_spectra()` neutrons are blue and photons
  red. The legend says only "neutron" / "photon"; with several spectra in one figure, also when drawn
  one by one on the same `ax`, it names the beam too, and each beam has its own line style and shade.
  `bsa_result.plot_spectrum()` takes `label=` for that name.

### 0.16.0 — 2026-12-22

**snake_case names, relative errors in %, a progress bar that keeps moving**

- Every public class is now snake_case: `pk.tumor_sphere`, `pk.bnct_protocol`, `pk.kansai_bsa`,
  `pk.mrcp_phantom`, `pk.phits_run_error`, ... The CamelCase names (`pk.TumorSphere`, ...) are
  still there as aliases of the same classes, without a warning, so existing notebooks run as before.
- Names that would clash with a function, a module or a Python built-in got a longer one:
  `BeamSetup` → `beam_setup_result`, `BraggMetrics` → `bragg_metrics_result`, `OrganMesh` →
  `organ_dose_mesh`, `Tally` / `Table` / `Map` → `tally_result` / `tally_table` / `tally_map`,
  `Slab` / `Segment` → `bsa_slab` / `bsa_segment`.
- `pk.neutron_beam` is now the class (it was the module of the same name);
  `from phitskit.neutron_beam import ...` works as before.
- **Changed columns:** relative errors in tables are in %, and the columns say so: `rel_err` →
  `rel_err_%`, `mean_rel_err` → `mean_rel_err_%`, `max_rel_err` → `max_rel_err_%`,
  `weighted_rel_err` → `weighted_rel_err_%`, `<component>_rel_err` → `<component>_rel_err_%`. The
  dose report shows % too. Code that reads an old column stops with a `KeyError`. Arrays
  (`res.err`, `res.neutron_err`), `(value, rel_err)` pairs and `max_rel_err=` stay fractions.
- The progress bar moves during a batch too, at the mean speed of the finished batches. Before, it
  moved only when a batch ended. The time left no longer counts the loading of the phantom.
- `pk.simulate_bnct()` splits short runs into at least 10 batches where possible. Before, a dump run
  with `histories` of 50,000 or less had one batch, so its bar jumped from 0 % to 100 %. Spectrum
  beams use 10 to 50 batches by default (was 10). Finished runs are still loaded.

### 0.15.3 — 2026-12-22

The first release after 0.15.0; it includes the changes of 0.15.1 and 0.15.2.

**Clearer error when the beam misses the phantom**

- "the beam axis misses the phantom" now also gives the target point, the beam direction and the
  range of the phantom's coordinates, and points to `pk.TumorSphere.at`.
- The "In one call" example of the BNCT dosimetry guide placed its tumor at z = 160 cm, above
  the head of the phantoms. It now uses `pk.TumorSphere.at(ph, "brain", ...)`.
- Several examples of the BNCT guide used beam directions that `simulate_bnct` refuses because the
  BSA would cut into the shoulder, and an organ name that the MRCP phantoms do not have. They now
  use directions that clear the body (`direction="-z"`, or a tilt of 30 degrees or more).

### 0.15.2 — released with 0.15.3

- `res.criteria()` and `res.summary()` of a BSA run mark a criterion `"undetermined"` when the run
  counted nothing for it. Before, a gamma or fast-neutron dose of exactly 0 in a short run was
  marked as a pass. Its relative error is now `nan`.

### 0.15.1 — released with 0.15.3

**Progress and stopping of PHITS runs, simpler BSA tables and names**

- The progress bar of every PHITS run keeps its clock moving between batches and says what PHITS
  is doing ("initializing", "batch 3 of 100 running"). Before, it stood still until the end of a
  batch, about 5 minutes with the defaults of `pk.simulate_bsa()`. When PHITS stops early because
  the weight windows are stable, the bar says so.
- `pk.simulate_bsa()` splits the main run into up to 100 batches by default (was 10), so the bar
  moves about every 30 s. Finished runs with the old default are still loaded.
- Pressing "Interrupt kernel" several times no longer disturbs stopping PHITS.

- `res.summary()` of a BSA run, the BSA references and the dump plot labels write cm² and φ
  instead of cm2 and phi.
- `res.criteria()` drops the `margin`, `margin_2sigma` and `pass_2sigma` columns. `pass` compares
  the value with the limit; `adjusted` is the value moved by `k` standard errors towards failing.
  The `symbol` column (φ_epi, J/φ, ...) replaces `key`; `res.beam_quality()` keeps its keys.
- BSA materials go by their real names: `bsa.plot_3d(opacity={"Pb": 0.35, "polyethylene": 0.2})`,
  also in `include`, `exclude`, `bsa.materials()`, `bsa.model().table()` and `pk.BSA_MATERIALS`.
  The old lowercase keys (`"pb"`, `"pe"`, `"lifpe"`, ...) are still accepted.
- `pk.load_bsa()` takes `"kansai"` and `"ardana-sardjono"` (or `"R-0223"`) only; the other aliases
  (`"ompu"`, `"neucure"`, `"ardana"`, ...) are gone, and the documentation shows R-0223 only.
- The PHITS inputs are unchanged, so finished runs are still found.

### 0.15.0 — 2026-12-22

**Real boron concentrations in the transport**

- `pk.simulate_bnct(..., protocol=proto)` now puts the 10B concentration of the protocol in every
  organ material and makes the GTV a region of its own with the tumor concentration, so the
  neutrons absorbed by the boron are taken out of the field (`boron_method="explicit"`, the new
  default; ORNL and MRCP phantoms; one PHITS run per set of concentrations). Without `protocol`
  it uses `pk.BNCTProtocol()`.
- **Changed default:** `boron_method="scaled"` is the method of the earlier versions: 1 ppm
  everywhere, the boron dose scaled afterwards, one run for every concentration. In the ORNL
  adult male it overestimates the mean GTV dose by 5 % at 40 ppm and 20 % at 150 ppm.
  Pass it to reproduce earlier results or to scan concentrations.
- The ICRP 110 voxel phantoms support `"scaled"` only: they use it by default, with a warning.
- A finished scaled run in an explicit `folder=` is loaded with a warning, never overwritten.
- Fixed: `mean_rel_err` of `target_table` (and of the report) treated the mesh bins as
  independent and was 2 to 7 times too small. It now comes from the GTV region tally of an
  explicit run, else from the bins with their correlation. The doses do not change.
- `res.boron_method` and the dose report say which method was used. An explicit run warns when
  it is evaluated with a protocol of other concentrations.

### 0.14.4 — 2026-12-21 (released with 0.15.0)

**Clearer BSA tables and plots**

- `pk.load_bsa("ardana-sardjono")` offers one design, the optimal R-0223. The other candidates
  of the search (`"R-0231"`, `"S1-0307"`, ...) are no longer selectable; `from_vars()` still
  takes nine numbers for advanced use.
- `dimensions()` of the Ardana & Sardjono BSA drops the `status` column and the `design` row;
  the remaining columns are parameter, value, unit and note. The Kansai table keeps its
  status column, which says which dimensions are published and which are estimated.
- `bsa.plot()` and `bsa.plot_3d()`: material names in sentence case with spaces
  ("Lead fluoride", not "lead_fluoride"); the beam-port label stays inside the plot.
- `bsa.materials()`: the material keys of a BSA, for `plot_3d(include=..., exclude=...)`.
  `bsa.plot_3d()` gains `include=` and names the valid keys when it gets an unknown one.
- Arguments of the beam set-up plots (`views`, `window`, `show_bsa`, `bsa_opacity`, ...) given
  to `bsa.plot()` or `bsa.plot_3d()` raise a `TypeError` that points to
  `pk.beam_setup(...).plot()` / `.plot_3d()`.
- Notebook `06_BNCT_brain_tumor`: the BNCT workflow with both BSAs, from the dump spectra to
  the dose report of a brain tumor in the ORNL adult male.

### 0.14.3 — 2026-12-19

**Tumor and organ DVHs keep bins that scored no dose**

- The GTV, CTV and PTV statistics (`target_table`, `dvh`, `prescription_time`) used to treat a
  tumor-mesh bin as outside the body when it scored no dose. With few histories, bins inside the
  body can score nothing; they dropped out of the volume and biased the mean, the minimum and
  D90 upward. A bin now counts as in the body when its center lies in a body voxel or
  tetrahedron of the phantom (or it scored dose), so such bins stay in with dose 0. Results where
  every bin inside the body scored dose are unchanged.
- The organ DVHs of the organ dose mesh (`organ_dvh`, `organ_dvh_table`, `organ_peak`) keep
  their zero-dose bins too: those bins come from the phantom geometry, so they are in the organ.
- No PHITS rerun is needed; finished runs give the corrected values when loaded.

### 0.14.2 — 2026-12-19

**Run-cache and MRCP fixes**

- `pk.NeutronBeam(spectrum=...)`: the run cache now tells spectra with the same energy bins but
  different weights apart. Before, such a beam could load the run of another spectrum.
  Monoenergetic beams keep their cache keys.
- `pk.simulate_bnct_mrcp(beam, "AM", position=...)` without `phantom=` no longer fails with
  `AttributeError`: the mesh is read once to cut the beam path out of the mesh container.
- The organ dose mesh fractions cached in a run folder are keyed by the phantom too, so a
  `folder=` reused for another phantom does not mix their organs. Existing runs recompute the
  fractions once (no PHITS rerun).
- Cached BNCT dump runs are unchanged.

### 0.14.1 — 2026-12-19

**The Kansai beam is also calibrated to the measured thermal flux in water**

- With the 0.14.0 calibration, the Kansai dump gave 1.9 times the thermal-neutron flux in water
  measured by Hu et al. (Radiat. Oncol. 16, 243, 2021) for the 12 cm collimator at 1 mA. This
  was the cause of the common factor of about 1.6 between the brain benchmark of that paper and
  phitskit. `pk.load_dump("kansai")` now also scales neutrons below 40 keV by 0.53
  (`slow_neutron_factor` in `pk.DUMP_CALIBRATION`), which brings the thermal flux in water to
  1.33 / 1.08 × 10⁹ cm⁻² s⁻¹ at 2 / 4 cm (measured 1.33 / 1.05; checked with PHITS 3.370). The
  fast-neutron and photon factors are unchanged. Absolute Kansai doses from boron, nitrogen and photons fall by about
  half; irradiation times for a prescribed dose roughly double.
- The free-air epithermal flux of the calibrated Kansai dump is now 0.56 × 10⁹ cm⁻² s⁻¹, half
  the published 1.2 × 10⁹; per epithermal neutron the fast-neutron kerma is 7.4e-13 Gy cm² and
  the gamma kerma 3.8e-13: see Calibrated beam.

### 0.14.0 — 2026-12-18

**The Kansai beam is calibrated to the published NeuCure beam quality**

- The modeled Kansai BSA uses estimated dimensions (the drawings are not published). Its free
  beam has the measured epithermal flux, but about 6 times the fast-neutron and gamma kerma
  per epithermal neutron of the real NeuCure beam: D_f/phi_epi = 4.2e-12 Gy cm² against
  6.6e-13 (IAEA CRCP-BOR-002), D_g/phi_epi = 1.2e-12 against the IAEA limit of 2e-13. No
  change of the estimated layer thicknesses reaches both the fast-neutron figure and the flux.
  `pk.load_dump("kansai")` now scales the weights of neutrons above 40 keV (× 0.0251) and of
  photons (× 0.164) so that the free beam matches 6.6e-13 and 2.0e-13 Gy cm² (checked with
  PHITS: 6.61e-13 and 2.0e-13). The epithermal and thermal neutrons are not changed.
  `pk.load_dump("kansai", calibrated=False)` gives the dump of the modeled geometry as before.
  The factors are in `pk.DUMP_CALIBRATION`.
- Kansai results change: in the brain benchmark of Hu et al. (2021) the normal-brain dose falls
  from 19 to about 7 Gy-Eq per hour and the tumor-to-brain ratio rises from 7 to 15, as in the
  reference. Kansai examples in these docs made with earlier versions overestimate the
  normal-tissue doses.
- `BeamDump.scale(factor, particle, emin, emax)` and `BeamDump.calibrate(calibration)`.

### 0.13.0 — 2026-12-17

**Idealized neutron beams for benchmarks**

- `pk.NeutronBeam(energy=... | spectrum=(edges, weights), radius=...)`: a parallel disc of
  monoenergetic neutrons or of a given spectrum, with no BSA behind it, for reproducing
  published BNCT benchmarks (for example the 10 eV - 10 keV beams of Hervé et al.). It goes
  wherever `simulate_bnct` takes a beam. `intensity=` (neutrons/s, default 1e9) sets the rates
  of the result tables only; optional `photon_fraction`/`photon_energy` add photons.
- `res.per_source(organ, protocol=None)`: dose components (and weighted doses) per source
  particle, the unit benchmark papers tabulate.
- `validation/brain_bnct/campaign.py`: the brain BNCT validation campaign (three published
  studies), made of short cached runs that can be paused (`--pause`, or Ctrl+C) and resumed.

### 0.12.2 — 2026-12-17

- `res.plot_organ_dvh(..., targets=)` draws the tumor target volumes in the same DVH or dose
  histogram as the organs (thick dashed lines, tumor boron and CBE): `"auto"` (default) adds
  the GTV when the run has a tumor, `("GTV", "CTV", "PTV")` adds all three, `None` shows the
  organs only.

### 0.12.1 — 2026-12-17

- Region outlines on dose maps are now white with a thin dark edge, so they are visible on
  every color of `jet` (the black lines of 0.12.0 disappeared in the dark blue).
  `outline_style={"color": "black", "halo": False}` gives the old look;
  `pk.plot_outlines(..., halo=False)` drops the edge.

### 0.12.0 — 2026-12-17

**American spelling, and region outlines on dose maps**

- phitskit now uses American spelling throughout: API, messages and documentation
  (`tumor`, `center`, `color`, `optimized`, `stylized` ...). The British names of 0.11.0 keep
  working for now and raise a `DeprecationWarning`:
  `pk.TumourSphere` → `pk.TumorSphere`, `centre=` → `center=`, `tumour=` → `tumor=`,
  `tumour_resolution=` → `tumor_resolution=`, `tumour_to_blood` / `cbe_tumour` →
  `tumor_to_blood` / `cbe_tumor`, `res.tumour_dose` / `res.tumour_edges` / `res.tumour()` →
  `res.tumor_dose` / `res.tumor_edges` / `res.tumor()`, `let_centre=` → `let_center=`,
  `beam_setup(tumour=)` → `beam_setup(tumor=)`.
- Finished BNCT runs of 0.11.0 are still found and loaded without running PHITS again: the
  cache key is unchanged and the old `run_<component>_tumour.out` files are read. New runs
  write `run_<component>_tumor.out`. ICRP organ names (for example `oesophagus`) keep the
  spelling of the ICRP data files.
- `res.plot_map` outlines the phantom's regions over the dose map: `outlines="organ"`
  (default), `"group"`, `"body"` or `None`, and `outline_style=` for the lines. `res.plot_slice`
  outlines them too; its `phantom` is now optional (the irradiated phantom).
- `BNCTDoseResult.phantom` keeps the irradiated phantom; an MRCP run made without loading the
  mesh loads it the first time a map is drawn.
- New `pk.plot_outlines(ph, axis, value, ax)` and `pk.slice_outlines` (exact for MRCP, voxel
  edges for ICRP 110 and ORNL); `plot_slice(..., outlines=True)` on any phantom cut (on by
  default for `color_by="value"`).

**Organ peak doses and DVHs, IsoE labels and a BNCT dose report**

- Every `pk.simulate_bnct` run scores an **organ dose mesh** (24 cm cube, 0.5 cm bins, around
  the tumor or the beam entry; `organ_mesh=`, `organ_mesh_size=`, `organ_mesh_resolution=`).
  New: `res.organ_dvh_table(proto, minutes)` (max, D0.1cc, D1cc, D2, D50, D98, mean,
  coverage per organ), `res.organ_dvh(organ, proto)`, `res.organ_peak(organ, proto)` and
  `res.plot_organ_dvh(proto)` (cumulative DVH or, `cumulative=False`, the dose histogram of each
  organ).
- `res.tolerance_check`, `tolerance_report` and `max_irradiation_time` compare `max` limits
  with the organ peak from the mesh (column `basis`; `peak="D0.1cc"` etc.) instead of the organ
  mean.
- `proto.isoe_label()` gives the dose unit with its factors, e.g. `Gy (IsoE; RBE_H = 3.2,
  RBE_N = 3.2, RBE_gamma = 1, CBE = 3.8)`, as the IAEA asks; `proto.describe()`.
- `res.report(proto, minutes=None, path=None)`: Markdown dose report with the items asked for
  by the IAEA (2023, section 12.6) and ICRU 83: set-up and proton charge, boron and weighting,
  tumor D98/D90/D50/D2, organ peaks, limits, dose components, Monte Carlo details and
  uncertainty. `res.meta` holds the set-up and calculation details.
- Runs finished by older versions load as before (without the mesh); `rerun=True` adds it.
- New guide page: BNCT → Organ peaks, DVHs and dose report.

### 0.11.0 — 2026-12-17

**Normal-tissue tolerance check for BNCT**

- `res.tolerance_check(protocol, minutes)` compares the weighted organ doses of a
  `pk.simulate_bnct` run with 45 published limits and returns, worst first, the dose, the
  limit, the ratio, a status (`exceeded`, `near`, `ok`), the minutes until the limit is reached
  and the **effect to expect** (radiation necrosis, mucositis, alopecia, xerostomia, myelitis,
  cataract ...), with the endpoint and the reference.
- Four sets of single-session limits: `"bnct"` (normal brain, IAEA 2023; oral mucosa 12 Gy-Eq,
  JHN002; scalp skin 8.5 Gy-Eq, JG002), `"tg101"` (AAPM TG-101, one fraction), `"conventional"`
  (QUANTEC, Emami, AIRO 2014, thyroid 2022, converted from EQD2 with the linear-quadratic model)
  and `"icrp118"` (lens, gonads, red bone marrow thresholds).
- `res.tolerance_report(protocol, minutes)`: text summary of the exceeded and near limits.
- `res.max_irradiation_time(protocol)`: minutes until the first BNCT or TG-101 limit, and the
  dose-limiting organ.
- `pk.tolerance_table()`, `pk.ToleranceLimit` (your own limits), `pk.eqd2`,
  `pk.single_fraction_dose`.
- New guide page: BNCT → Normal-tissue tolerance, with the full table of limits, effects and
  sources, and the side effects reported in the JHN002 and JG002 trials.

### 0.10.7 — 2026-12-17

- Default threads of every `simulate_*` (`pk.simulate_bnct`, `pk.simulate_bnct_mrcp`,
  `pk.simulate_dump`, `pk.simulate_bsa`, `pk.simulate_water`, `pk.run_bragg_library`,
  `pk.simulate_sobp`): all logical cores but two, at least 1 (`pk.default_threads()`), instead
  of all cores, so the computer stays usable. `threads=0` still takes every core. The
  `PHITSKIT_THREADS` environment variable sets the default for every run.
- MRCP phantoms run again on Windows: PHITS 3.370 hung for hours after reading the mesh when
  `tfile` held a long path, as phitskit wrote it. The `.ele` and `.node` files are now linked
  into the run folder (a hard link, or a copy on another drive) and `tfile` is just their name.
  A short MRCP BNCT run now starts in under a minute; the PHITS MRCP sample runs in 5 minutes.
- MRCP BNCT runs no longer lose particles: the beam port usually lies inside the mesh
  container's box, where PHITS loses particles that start outside every tetrahedron. The
  beam path upstream of the port is now cut out of the container (a cylinder that stops short
  of the body), so the beam starts in empty space.

### 0.10.6 — 2026-12-17

**Faster BNCT runs in phantoms**

- Dump beams on several OpenMP threads now use PHITS's fast dump reading (`idmpomp = 1`):
  `threads=0` went from 95 s to 22 s (5.7x faster than one thread instead of 1.3x) on a 14-core
  laptop. Results agree with single-thread runs within their statistical errors but are not
  bit-reproducible; `reproducible=True` in `pk.simulate_bnct`, `pk.simulate_bnct_mrcp`,
  `pk.simulate_dump` and `BeamDump.source` restores the old behavior.
- **All cores by default:** `threads=0` is now the default of `pk.simulate_bnct`,
  `pk.simulate_bnct_mrcp`, `pk.simulate_dump`, `pk.simulate_bsa`, `pk.simulate_water`,
  `pk.run_bragg_library` and `pk.simulate_sobp` (was 1). Pass `threads=1` for a single thread.
- `outfield_radius=` sets where the roulette below starts (default: the aperture radius).
- `outfield_keep=` in `pk.simulate_bnct` and `pk.simulate_bnct_mrcp` (dump beams): Russian
  roulette on the dump particles that leave the BSA face outside the beam aperture. About 96 %
  of the `"ardana-sardjono"` dump particles (97 % of its neutron weight) leave outside the 5 cm
  aperture, so they take most of the run time. `outfield_keep=0.1` transports one in ten of
  them with ten times the weight: expected doses unchanged, larger errors for doses that come
  from the leakage. Default 1 (all particles, as before). Also `BeamDump.roulette(keep)`.
- A dump is written once into `_dumps/` next to the run folders and reused by every run with
  the same particles, instead of a fresh copy (1.2 GB for the whole `"ardana-sardjono"` dump) in
  each run folder. Copies left in old run folders are removed when that run is repeated; old
  run folders can be deleted by hand.
- The BSA collision check scans only the body's surface voxels of ORNL and ICRP 110 phantoms
  (same result, about 5 times faster: 10 s to 2 s per run for the ORNL adult male).
- ORNL phantoms: with any source other than the sample's own, its 1 cm cesium source sphere
  (cell 1, 100 cm in front of the body) is now air. Before, it stayed in the geometry.

### 0.10.5 — 2026-12-17

- `histories=` now limits a dump beam in `pk.simulate_bnct`, `pk.simulate_bnct_mrcp` and
  `pk.simulate_dump`: only the particles of the first `histories` source protons are run (whole
  batches; fewer than one batch is taken exactly), for quick tests. Doses stay per source proton,
  so they are scaled correctly. Default: the whole dump, as before. Before, `histories` was
  ignored for a dump.
- `BeamDump.first(n)` keeps exactly `n` protons when `n` is less than one batch.
- `threads=` (OpenMP, `$OMP`) in `pk.simulate_bnct`, `pk.simulate_bnct_mrcp`,
  `pk.simulate_water`, `pk.run_bragg_library` and `pk.simulate_sobp`, as in `pk.simulate_bsa`
  and `pk.simulate_dump`. `threads=0` uses all cores. Changing `threads` reuses a finished run.

**`pip install git+https://...` downloads no images**

- The library needs no figures, so they are no longer on `main`. Docs images, the interactive
  3D pages and the executed notebooks (with outputs) moved to the new `media` branch. `main`
  keeps the notebooks with outputs cleared. The tree that `pip install git+https://github.com/rioAgustian/phitskit`
  downloads went from about 30 MB (17 MB packed) to about 1 MB.
- README images and notebook links point to the `media` branch; the docs build fetches the
  media itself (MkDocs hook `tools/media.py`).
- `python tools/media.py fetch | publish | strip` manages the media; a test keeps images and
  notebook outputs off `main`.

### 0.10.4 — 2026-12-17

- Progress bar fix: the bar now shows the total, percentage and time left
  (e.g. `48%| 1.20M/2.50M [04:43<05:06, 4.25khist/s, batch 23]`). It read the number of
  batches from a misspelt key (`maxbas` instead of PHITS's `maxbch`), so it never knew the
  total and showed `1.20M/?`.

### 0.10.3 — 2026-12-17

- `pk.simulate_bnct` refuses a set-up where the BSA cuts into the body
  (`pk.BSACollisionError`), since it cannot be done in a real treatment;
  `allow_collision=True` runs it anyway. The check needs the loaded phantom (MRCP, ICRP 110
  voxel or ORNL) and a beam that knows its BSA.
- `pk.beam_setup` takes `"AM"`/`"AF"` to load the MRCP phantom, warns
  (`pk.BeamSetupWarning`) when the BSA cuts into the body or the port is inside it, and
  `setup.plot()` labels such set-ups in red.
- `setup.plot()` draws the BSA where the plane through the target crosses it, instead of its
  projection, which covered the body for tilted beams.
- Stopping a PHITS run: Jupyter's "Interrupt kernel" (or Ctrl+C) now stops `pk.run_phits` and
  every `pk.simulate_*`, ending PHITS and all processes it started (wrapper script, PHITS,
  MPI/OpenMP workers) on Windows, Linux and macOS, then ends the cell with `KeyboardInterrupt`.
  `timeout=` stops the whole process tree the same way. Before, the kernel waited for PHITS to
  finish and a stopped run could leave PHITS running in the background.

### 0.10.2 — 2026-12-17

- Beam angle as a variable: `pk.simulate_bnct(beam, ph, angle=60, tilt=0, tumor=tum)` (also
  `simulate_bnct_mrcp` and `aim_beam`). Angle 0 = from the front, 90 = from the phantom's left,
  180 = from the back, 270 = from its right; `tilt` raises the source towards the head.
  `pk.beam_direction(angle, tilt)` and `pk.beam_angles(direction)` convert between angles and
  direction vectors; `BNCTDoseResult.angle` and `.tilt` record them. Coplanar angled beams map
  the dose in the axial plane, and oblique `direction` vectors now get the axis plane closest
  to the beam instead of the plane of their largest component.
- Beam set-up preview before running PHITS: `pk.beam_setup(beam, ph, angle=, tilt=, tumor=)`
  places the beam exactly as `simulate_bnct` will and reports the port position, the depth of
  the target below the skin and whether the BSA would cut into the body (`setup.clearance`).
  `setup.plot()` (also `pk.plot_beam_setup`) draws the beam, port, BSA envelope and GTV/CTV/PTV
  on an axial cut and front and side views; `setup.plot_3d()` (`pk.plot_beam_setup_3d`) is an
  interactive 3D view with the real BSA layers at the beam port.
- Progress bar while PHITS runs (`pk.run_phits` and every `pk.simulate_*`): histories done
  out of `maxcas` x `maxbch`, batch, elapsed time and time left, from the `bat[ n] ncas = ...`
  lines PHITS prints after each batch, with `batch.out` as a fallback. Uses `tqdm` when
  installed. `run_phits(..., progress=False)` or `PHITSKIT_PROGRESS=0` turns it off;
  `quiet=False` also prints the PHITS console output live.

### 0.10.1 — 2026-12-17

- Dose maps use the jet color map by default (`BNCTDoseResult.plot_map`, organ coloring by
  value in `plot_slice`, `plot_projection` and `Phantom.plot_slice`); pass `cmap=` to change it.
- Documentation: jet dose figures; the home page sidebar lists the User guide, every sidebar
  section stays open, and headings 1 to 3 have distinct styles.

### Documentation update — 2026-12-17

- Radiation therapy > BNCT > Dosimetry in phantoms: real PHITS results of both BSA dumps on a
  brain tumor in the ORNL adult male (doses, DVHs, dose map, organ doses), replacing the
  figures with made-up numbers; the examples use `pk.load_dump`.

### 0.10.0 — 2026-12-17

**BSA dump sources and neutron spectra**

- `pk.load_dump("kansai")` or `"ardana-sardjono"` (also `pk.load_bsa_dump`): every neutron and
  photon at the beam port of either BSA, ready to use. The files (119 and 275 MB) are on the
  GitHub release `dump-data-v1`, downloaded and checked on first use only.
- `dump.plot_spectrum()`, `pk.plot_dump_spectra("kansai", "ardana-sardjono")` and
  `dump.spectrum()` (`DumpSpectrum.to_dataframe()`): neutron spectrum at the port, per lethargy
  or per MeV, absolute or normalized, with statistical errors.
- `pk.simulate_dump(dump, pk.TissueCylinder())`: dose components against depth in tissue from
  track-length kerma. `variance_reduction="wwg"` (off by default) makes weight windows in the
  phantom automatically with two short `[T-WWG]` runs: about half the error of the fast-neutron
  dose at depth for Ardana & Sardjono, but noisier boron and photon doses.
- `pk.simulate_bsa(..., dump=True, threads=, navigate=, seed=)`, `BSAResult.read_dump`,
  `BeamDump.merge`, `save`, `source`: make, join and reuse your own dumps.
- Fixed: `pk.simulate_bnct` and `pk.write_bnct_input` stopped with `UnicodeEncodeError` on
  Windows.
- Fixed: `write_ornl_input` copies the sections of the phantom file instead of using several
  `infl:{file}[n1-n2]`, which PHITS 3.370 rejects after the first one.
- Docs: Radiation therapy > BNCT > Dump sources and neutron spectra.

**BNCT dosimetry: every phantom, both BSAs, a spherical tumor**

- `pk.simulate_bnct(beam, phantom, position, direction, tumor=...)`: BNCT doses in any
  phitskit phantom: MRCP (ICRP 145), ICRP 110 voxel and ORNL stylized, with the beam of either
  BSA (Kansai, Ardana & Sardjono) as a dump, a `BSAResult` or the BSA model.
  `pk.simulate_bnct_mrcp` now calls it.
- `pk.TumorSphere(center, gtv_radius, ctv_margin, ptv_margin)` (or `TumorSphere.at(phantom,
  organ, ...)`): a spherical tumor with adjustable center, GTV radius and CTV and PTV margins,
  scored on a fine `[T-Deposit]` mesh around the PTV in the phantom's own tissues.
- `BNCTDoseResult.target_table` (mean, min, max, D98, D95, D90, D50, D2 and component means of
  the GTV, CTV and PTV), `dvh`, `plot_dvh`, `prescription_time(dose, protocol, volume, metric)`;
  `plot_map` outlines the target volumes.
- `pk.aim_beam` and the new `pk.organ_centroid` work for every phantom; the beam can be aimed
  at a tumor, and the port may sit inside the phantom's box as long as it is outside the body.
- 10B is added to every phantom material given by mass fractions (MRCP, voxel and ORNL
  formats); atom-fraction materials such as air are left as they are.
- `write_mrcp_input`, `write_voxel_input`, `write_ornl_input`: new `material`, `parameters`
  and `tallies` arguments, and `source` may be the text of the whole section.
- Docs: Radiation therapy > BNCT > Dosimetry in phantoms (organs, tumor).

### 0.9.0 — 2026-12-16

First release on PyPI: `pip install "phitskit[interactive]"`.

**BNCT: organ dosimetry in the MRCP phantoms**

- `pk.simulate_bnct_mrcp(beam, sex, position, direction)`: irradiates MRCP-AM/AF with a BNCT
  beam and reads the mean absorbed dose of every organ in five components (boron per ppm of
  10B, nitrogen, hydrogen, other nuclei, photon), using `[T-Deposit]` with `mother` and the
  kerma approximation. The beam is a dump of the BSA exit (any object with
  `source(path, position=, direction=)`, e.g. `pk.BeamDump`, or a saved `.npz`), a
  `BSAResult` or a BSA model (port spectra as a parallel disc beam).
- `pk.BNCTProtocol`: blood 10B concentration, tissue-to-blood ratios, CBE and RBE factors,
  tumor ratio and CBE, keyed by organ ID, name, part of a name or tissue group. Defaults
  (all adjustable): 25 ppm in blood, tumor/blood 3.5, CBE 1.3 normal tissue (skin 2.5, mucosa
  4.9) and 3.8 tumor, RBE 3.2 for nitrogen and fast-neutron doses, 1.0 for photons.
- `BNCTDoseResult`: `table(protocol, minutes)`, `components`, `tumor`, `weighted_rate`,
  `treatment_time`, `plot_organs`, `plot_map` (dose map through the beam axis), `plot_slice`,
  `to_dataframe`.
- `pk.aim_beam(phantom, target, direction, gap)`: beam port position aimed at an organ.
- `pk.write_bnct_mrcp_input`, `pk.bnct_source`, `pk.spectrum_source`, `pk.read_bnct_doses`.
- Docs: Radiation therapy > BNCT > Organ dosimetry in MRCP phantoms, with head-and-neck and
  brain examples on a user-chosen phantom (AM or AF). Not yet run with real PHITS.

### 0.8.0 — 2026-12-16

**Faster installation**

- Recommended install is now the source archive of `main` (a few hundred kB, no `git`) or a
  prebuilt wheel from the GitHub releases, instead of `git+https://...`, which cloned about
  30 MB of notebooks and docs images and built the package locally.
- `.gitattributes` keeps notebooks, docs, tests and tools out of GitHub's source archives.
- New GitHub Actions workflow builds the wheel and sdist on every `v*` tag, attaches them
  to the GitHub release and publishes them to PyPI (trusted publishing).
- Docs: table of optional extras; the large `notebook` extra is only for setups without Jupyter.

**Naming convention: lowercase, no spaces**

- Every user-facing name is now lowercase with no spaces; acronyms and chemical symbols keep
  their capitals. Tissue groups: `"Muscle"` -> `"muscle"`, `"Adipose / RST"` -> `"adipose/RST"`,
  `"Cortical bone"` -> `"cortical_bone"`, `"Brain / CNS"` -> `"brain/CNS"`, ORNL `"Soft tissue"` ->
  `"soft_tissue"`. Organ names (MRCP, voxel `pk.ICRP110_ORGANS`, ORNL), BSA slabs and parts
  (`"Pb_reflector"`, `"CaF2_moderator"`), BSA material labels (`"beryllium_target"`,
  `"LiF-polyethylene"`, `"void"`) and the legends of the 2D and 3D viewers follow the same rule.
- Backward compatible: `include_groups=`, `exclude_groups=`, `opacity=`,
  `pk.GROUP_COLORS[...]` and `ph.find(...)` also accept the old spellings.
- New `pk.to_label(name)` / `pk.label_key(name)` (module `phitskit.naming`) to convert names.
- `BSAMaterial.description` keeps the long material text for PHITS input comments.
- Docs: new Conventions > Naming section; examples, notebooks, BSA figures and interactive 3D
  pages use the new names.

**BNCT: interactive 3D view of the beam shaping assemblies**

- `bsa.plot_3d()` (also `BSAModel.plot_3d()` and `pk.plot_bsa_3d`): Plotly 3D model of a BSA,
  made by turning the exact (r, z) cell boundaries about the beam axis, with an adjustable
  cut-away wedge, one legend entry per material (click to hide), hover with material, density
  and parts, the proton beam and the beam port. Needs the `interactive` extra.
- `pk.bsa_meshes(bsa)`: the triangle meshes, one per material.
- Docs: new page Radiation therapy > BNCT > Interactive 3D BSA with both assemblies embedded.

**Documentation: a visual home page**

- The home page now shows what phitskit can do at a glance: a hero with quick links, eight
  feature cards with figures (phantoms, cuts, shaded views, interactive 3D, organ dose maps,
  proton beams, both BNCT BSAs), a seven-step workflow strip, tabbed code examples, the
  interactive 3D demo embedded, and a figure gallery.
- `mkdocs.yml`: adds the `pymdownx.tabbed` and `pymdownx.emoji` extensions.

**Documentation: two-part structure**

- The user guide is split into **Phantoms** (MRCP, voxel, ORNL, plotting, interactive 3D, organ
  dose with PHITS) and **Radiation therapy** (Proton therapy, BNCT), each with an overview page.
  The side navigation shows the nesting with indents and guide lines. The API reference is
  grouped the same way.
- Guide pages moved to `guide/phantoms/` and `guide/therapy/{proton,bnct}/`; "Coupling with
  PHITS" is now "Organ dose with PHITS". Old URLs redirect to the new ones (`mkdocs-redirects`,
  added to the `docs` extra).
- Home page: smaller logo; feature cards and feature list grouped by the two parts.

### 0.7.0 — 2026-12-16

**BNCT: the optimized Ardana & Sardjono beam shaping assembly**

- `ArdanaSardjonoBSA` (`pk.load_bsa("ardana-sardjono")`): the Bayesian-optimized version of the
  Ardana & Sardjono (2017) BSA, design R-0223 by default. 30 MeV protons on Be in an Al
  moderator, a tapered Al moderator and LiF filter (one `kz` cone), B4C, Pb, a Bi aperture, a
  PbF2 reflector and a Pb shield. It keeps the nine design variables `var_1` ... `var_9`, has
  `from_vars()` and the labeled designs of the search (`"R-0223"`, `"S1-0307"`, ...), and
  publishes the R-0223 reference values in `BSAResult.summary()`.
- `Segment.r_out_hi`: tapered (conical) segments, written as one-sheet `kz` surfaces and
  handled by `plot`, `material_at` and `csg_check`. `BSAModel.surroundings`: `"air"` or
  `"void"`.
- New materials: `lif`, `b4c`, `pbf2`, `bi`. Run folders are named after the BSA.

### 0.6.0 — 2026-12-16

**BNCT: the beam shaping assembly of the Kansai BNCT Medical Center**

- `KansaiBSA` (`pk.load_bsa("kansai")`): the NeuCure / C-BENS beam shaping assembly of the Kansai
  BNCT Medical Center, Osaka Medical and Pharmaceutical University. 30 MeV protons on a 5.5 mm,
  19 cm Be target; Pb, Fe, Al, CaF2, Al, Cd, Pb gamma shield and a LiF-polyethylene collimator
  (10, 12 or 15 cm; 0, 5 or 10 cm extension). Every dimension is labeled published, inferred,
  estimated (from IAEA CRCP-BOR-002 Fig. X-1) or assumed: `bsa.dimensions()`.
- `write_bsa_input` (spectrum or gshow mode, geometric splitting, PHITS predefined or explicit
  materials, JENDL-5 proton data for 9Be), `simulate_bsa` (one call, cached runs) and `BSAResult`
  (port spectra, thermal / epithermal / fast / photon flux at 1 mA, IAEA ratios, plots).
- IAEA beam-quality criteria: epithermal flux, thermal/epithermal ratio, current-to-flux ratio
  (`[T-Cross]` through the aperture), fast-neutron and gamma kerma dose per epithermal fluence
  (tissue kerma multipliers with `C` from the total atoms per gram, `pk.kerma_constant`).
  `BSAResult.criteria(limits="iaea2023" | "tecdoc1223", k=2)` reports values, propagated errors,
  k-sigma adjusted values, margins and pass flags (`pk.BEAM_LIMITS`, `pk.read_beam_quantities`).
- Weight windows: `simulate_bsa` (default `variance_reduction="wwg"`) first runs a `[T-WWG]`
  generation and then the main run with `infl:{wwg.out}`; `"importance"` and `"none"` remain.
  Inputs set `negs = -1` and `igamma = 2`; energy tallies reach 40 MeV.
- `BSAModel`, `Slab`, `Segment`: a generic coaxial assembly description for further BSAs, with
  `plot()` and `csg_check()` (no gaps or overlaps, checked with phitskit's CSG engine).

### 0.5.0 — 2026-12-15

**One-call simulations and a parser tested on real PHITS outputs**

- `simulate_water(beam, ...)` writes the PHITS input, runs PHITS, checks that it finished and
  reads every tally into a `WaterResult` (depth dose, errors, Gy, Bragg metrics, lateral map,
  LET, plots, DataFrame). Runs are kept in `phitskit_runs/<name>_<id>` and reused when the
  settings are the same (`rerun=True` to force). `backend="auto"` falls back to the analytical
  model when PHITS is not installed.
- `simulate_sobp(proximal, distal)` chooses the energies, runs the library, designs the weights
  and checks the plan with one PHITS run. `run_bragg_library(energies)` returns a
  `BraggLibrary` directly. `check_phits()` reports where PHITS is.
- `PHITSRunError` quotes the end of `phits.out` when PHITS fails.
- Tally reader fixes, found on PHITS's own sample outputs:
    - `[T-LET]` written with `samepage = z` (all depth bins as columns of one table) was read
      as a single depth bin; both page layouts are now read.
    - Bin ranges on separate page lines (`#   z = ( a - b )`) are parsed (`page["z_range"]`).
    - Axis titles (`x: z [cm]`) are kept, and `Map.oriented("r", "z")` orients 2D maps.
    - 2D maps drawn as contours (`h2:`) and other ANGEL map types are read.
    - Relative errors of 2D maps are read from `<file>_err.out` (`Map.error`).
    - Fortran numbers without `E` (`1.2345-100`) are read as one number.
    - `Table.series()` returns every curve of a table (several particles or bins).
- Documentation: the proton guide is rewritten around the one-call API.

### Documentation update — 2026-12-15

- New proton-beam user guide in six pages: overview, Tutorial 1 (a Bragg peak), beam, phantom
  and tally options, reading PHITS results, Tutorial 2 (a spread-out Bragg peak) and
  troubleshooting.
- New color palette, "night owl" navy with amber, taken from the logo.

### 0.4.0 — 2026-12-15

**Proton beams (roadmap phases 1-2), interactive 3D, bundled ORNL phantoms**

- `ProtonBeam`, `WaterPhantom` (water cube by default, or cylinder), `write_water_input`
  (PHITS recommended particle-therapy settings, Gaussian spot and energy spread,
  multi-energy `<source>` fields, optional `[T-LET]` and r-z map), `write_bragg_library`
  (with `run_all.bat`/`run_all.sh`).
- `csda_range_water` (Bethe, I = 75 eV; within 0.12 % of NIST PSTAR, 90-190 MeV),
  `energy_for_range`.
- `phitskit.tally`: readers for PHITS tally outputs (1D tables, 2D `hc:` maps, all pages);
  `read_depth_dose`, `read_let_spectra`, `dose_averaged_let`.
- `bragg_metrics` (peak, R90/R80/R50/R20, distal fall-off, peak-to-entrance) and
  `bortfeld_bragg` (Bortfeld 1997 analytical Bragg curve).
- SOBP: `sobp_energies`, `BraggLibrary` (from PHITS outputs or the analytical model),
  `design_sobp` (NNLS weights), `SOBPPlan` (plot, table, PHITS beams), `sobp_metrics`.
- `plot_3d`: interactive Plotly 3D for MRCP, voxel and ORNL phantoms (legend toggles,
  hover names, opacity per tissue, value coloring, HTML export).
- The seven ORNL phantoms are bundled (`phitskit/data/ornl`), converted from the MCNP-4B
  inputs of Krstić & Nikezić (2007), with citations and a list of known issues;
  `tools/mcnp2phits.py` added.
- Notebooks `04_proton_bragg_peaks_and_SOBP` and `05_interactive_3d`.

### 0.3.0 — 2026-12-15

**ORNL stylized (mathematical) phantoms**

- `phitskit.csg`: numpy evaluator for PHITS/MCNP combinatorial geometry: `p, px/py/pz,
  s/so/sx/sy/sz, sq, gq, cx/cy/cz, c/x c/y c/z, kx/ky/kz, tx/ty/tz` surfaces, `[Transform]`
  (*M* = ±1), cells with `:`, parentheses, `#n` and `#(...)`. Agrees with PHITS `[T-Gshow]` on
  99.0–99.9 % of pixels for all seven ORNL phantoms.
- `ORNLPhantom`, `load_ornl`: the ORNL family (newborn … adult male) from PHITS inputs;
  cached 0.2 cm voxelization; planar cuts evaluated directly from the surfaces; exact
  first-surface refinement of projections; ORNL tissue grouping (new group *Soft tissue*).
- Geometry audit: overlapping cells and gaps (`check`), geometry volume vs. `[Volume]`
  (`volume_check`), and `left_right_check` (also available for voxel phantoms).
- `write_ornl_input`: gshow / 3dshow / dose inputs reusing the phantom input via `infl:`.
- `load_phantom("ornl", name)`.
- Notebook `03_ORNL_stylised_phantoms`.

### 0.2.0 — 2026-12-15

**ICRP 110 voxel phantoms**

- `VoxelPhantom`, `load_voxel`: read PHITS voxel inputs (`male.inp`, `female.inp`: `lat=1`
  cell, `fill=` range, unit-voxel and box surfaces) and lattice files; cached as compressed
  binary.
- `ICRP110_ORGANS`: ICRP 110 organ-ID names. Voxel-counted volumes match PHITS `[Volume]`
  (relative difference < 10⁻¹⁰); masses are 73.15 kg (AM) and 60.03 kg (AF).
- `PhantomBase`: one API (`organ_table`, `find`, `plot_*`) for MRCP and voxel phantoms;
  `load_phantom(kind, sex)` chooses the type.
- Voxel renderers: first-hit projection with smoothed-depth shading; exposed-face organ
  surfaces.
- `write_voxel_input`: gshow / 3dshow / dose inputs that pull materials, organ cells and
  `[Volume]` from the PHITS sample with `infl:{file}[n1-n2]`; `ivoxel` workflow.
- Notebook `02_ICRP110_voxel_vs_MRCP`.

### 0.1.0 — 2026-12-15

**First release: ICRP 145 MRCP**

- Readers for TetGen `.node`/`.ele`, MRCP `.cell`/`.material`; binary mesh cache.
- Organ table with anatomical tissue groups; volumes checked against `VOL=`.
- Exact planar cuts, orthogonal views, z-buffer shaded projections, 3D organ surfaces.
- `write_mrcp_input`, `run_phits`, `read_tdeposit_reg`, `values_from_tally`.
- Notebook `01_MRCP_phantom_visualisation`.
