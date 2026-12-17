---
hide:
  - navigation
  - toc
---

<div class="pk-hero" markdown>

<img src="assets/logo.svg" alt="phitskit logo: an owl perched on a python" class="pk-hero-logo">

<div markdown>

# phitskit

**A Python toolkit coupled with [PHITS](https://phits.jaea.go.jp/)** for computational
phantoms, proton beams and BNCT beam shaping assemblies. Load a phantom, see it, write the
PHITS input, run PHITS, and map the results back onto the anatomy, all from Python.

[Get started](getting-started.md){ .md-button .md-button--primary }
[Try the 3D viewer](guide/phantoms/interactive.md){ .md-button }
[GitHub](https://github.com/rioAgustian/phitskit){ .md-button }

</div>
</div>

![MRCP-AM and MRCP-AF front views](images/front_views_AM_AF.png){ .pk-banner }

## User guide contents

<div class="grid cards pk-toc" markdown>

-   **[Phantoms](guide/phantoms/index.md)**

    ---

    - [Overview](guide/phantoms/index.md)
    - [MRCP phantoms (ICRP 145)](guide/phantoms/mrcp.md)
    - [Voxel phantoms (ICRP 110)](guide/phantoms/voxel.md)
    - [ORNL stylised phantoms](guide/phantoms/ornl.md)
    - [Plotting](guide/phantoms/plotting.md)
    - [Interactive 3D](guide/phantoms/interactive.md)
    - [Organ dose with PHITS](guide/phantoms/organ-dose.md)

-   **[Radiation therapy](guide/therapy/index.md)**

    ---

    - [Overview](guide/therapy/index.md)
    - [Proton therapy](guide/therapy/proton/index.md)
        - [Tutorial 1: a Bragg peak](guide/therapy/proton/first-bragg-peak.md)
        - [Beam, phantom and simulation options](guide/therapy/proton/options.md)
        - [Working with results](guide/therapy/proton/results.md)
        - [Tutorial 2: a spread-out Bragg peak](guide/therapy/proton/sobp.md)
        - [Troubleshooting](guide/therapy/proton/troubleshooting.md)
    - [BNCT](guide/therapy/bnct/index.md)
        - [Kansai BNCT Medical Center BSA](guide/therapy/bnct/kansai.md)
        - [Optimised Ardana & Sardjono BSA](guide/therapy/bnct/ardana-sardjono.md)
        - [Interactive 3D BSA](guide/therapy/bnct/interactive.md)
        - [Dump sources and neutron spectra](guide/therapy/bnct/dumps.md)
        - [Dosimetry in phantoms (organs, tumour)](guide/therapy/bnct/dosimetry.md)

</div>

[Conventions](guide/conventions.md) (coordinates, units and organ IDs) apply to both parts.

## What phitskit can do

phitskit has two parts: **phantoms**, and **radiation therapy** beams (proton and BNCT).

### :material-human: Phantoms

<div class="grid cards pk-cards" markdown>

-   **Reference phantoms**

    ---

    ![Three generations of adult male phantoms](images/three_generations_AM.png)

    ICRP 145 mesh (MRCP), ICRP 110 voxel and the ORNL stylised family, behind one API.

    [:octicons-arrow-right-24: MRCP](guide/phantoms/mrcp.md) · [Voxel](guide/phantoms/voxel.md) · [ORNL](guide/phantoms/ornl.md)

-   **Anatomical cuts**

    ---

    ![Orthogonal cuts through MRCP-AM](images/orthogonal_cuts_AM.png)

    Exact plane–tetrahedron cuts, coloured by tissue group, organ or any per-organ value.

    [:octicons-arrow-right-24: Plotting](guide/phantoms/plotting.md)

-   **Shaded views and organ surfaces**

    ---

    ![Skeleton and organs](images/skeleton_and_organs.png)

    Pure-numpy renderers draw a full body in seconds; single organs or groups as 3D surfaces.

    [:octicons-arrow-right-24: Plotting](guide/phantoms/plotting.md)

-   **Interactive 3D**

    ---

    ![Organ surfaces in 3D](images/organ_surfaces_3d.png)

    `plot_3d()` gives a rotatable, zoomable model that saves to stand-alone HTML.

    [:octicons-arrow-right-24: Interactive 3D](guide/phantoms/interactive.md)

-   **Organ dose maps**

    ---

    ![Organ dose map](images/organ_dose_map_jet.png)

    Read PHITS `[t-deposit]` region tallies and paint the dose back onto the phantom.

    [:octicons-arrow-right-24: Organ dose with PHITS](guide/phantoms/organ-dose.md)

</div>

### :material-radioactive: Radiation therapy

<div class="grid cards pk-cards" markdown>

-   **Proton therapy**

    ---

    ![Spread-out Bragg peak, 10 to 15 cm](images/sobp_10_15.png)

    One call simulates a pencil beam in water; Bragg-peak metrics, Bortfeld curves and SOBP design.

    [:octicons-arrow-right-24: Proton therapy](guide/therapy/proton/index.md)

-   **BNCT: Kansai BSA**

    ---

    ![Kansai BNCT beam shaping assembly](images/kansai_bsa_section.png)

    The Kansai BNCT Medical Center BSA (30 MeV p on Be) as a ready PHITS model.

    [:octicons-arrow-right-24: Kansai BSA](guide/therapy/bnct/kansai.md)

-   **BNCT: optimised BSA**

    ---

    ![Optimised Ardana & Sardjono BSA](images/ardana_sardjono_bsa_section.png)

    The Bayesian-optimised Ardana & Sardjono design (R-0223), checked against the five IAEA criteria.

    [:octicons-arrow-right-24: Ardana & Sardjono BSA](guide/therapy/bnct/ardana-sardjono.md)

</div>

## From phantom to dose, in one workflow

<div class="pk-flow">
<div class="pk-step"><span class="pk-num">1</span><strong>Load</strong><small>MRCP, voxel, ORNL or a BSA</small></div>
<div class="pk-step"><span class="pk-num">2</span><strong>Visualise</strong><small>cuts, 3D, interactive</small></div>
<div class="pk-step"><span class="pk-num">3</span><strong>Check</strong><small>overlaps, gaps, volumes</small></div>
<div class="pk-step"><span class="pk-num">4</span><strong>Write input</strong><small>sources, tallies, weight windows</small></div>
<div class="pk-step"><span class="pk-num">5</span><strong>Run PHITS</strong><small>cached runs</small></div>
<div class="pk-step"><span class="pk-num">6</span><strong>Read tallies</strong><small>any ANGEL output</small></div>
<div class="pk-step"><span class="pk-num">7</span><strong>Map results</strong><small>organ doses, Bragg peaks, spectra</small></div>
</div>

## A taste of the API

=== "Phantoms"

    ```python
    import phitskit as pk

    pk.use_style()
    am = pk.load_mrcp("AM", phits_path="C:/phits")      # or load_voxel / load_ornl
    am.plot_orthogonal(point=(0, 0, 30))
    am.plot_projection("front", exclude_groups=["skin", "muscle", "adipose/RST", "breast"])
    am.plot_3d(exclude_groups=["skin"]).write_html("am_3d.html")  # needs [interactive]
    ```

    ![Transverse series through MRCP-AM](images/transverse_series_AM.png)

=== "Proton beams"

    ```python
    import phitskit as pk

    beam = pk.ProtonBeam(energy=150)                          # 150 MeV protons
    res = pk.simulate_water(beam, pk.WaterPhantom())          # writes, runs and reads PHITS
    print(res.summary())                                      # R80, R90, fall-off, peak/entrance
    res.plot()

    sobp = pk.simulate_sobp(proximal=10, distal=15)           # 10 to 15 cm spread-out peak
    sobp.plot()
    ```

    ![Bragg peaks at four energies](images/bragg_peaks.png)

=== "BNCT"

    ```python
    import phitskit as pk

    bsa = pk.load_bsa("ardana-sardjono")                      # or "kansai"
    bsa.plot()

    res = pk.simulate_bsa(bsa, histories=10_000_000)          # T-WWG step, then the main run
    res.plot_spectrum()                                       # port neutron spectrum
    res.criteria()                                            # five IAEA free-beam criteria
    ```

    ![Kansai BSA cross-section](images/kansai_bsa_section.png)

=== "Any tally"

    ```python
    import phitskit as pk

    t = pk.read_tally("some_tally.out")                       # any ANGEL-format PHITS output
    t.unit                                                    # e.g. "MeV/source"
    t.tables[0].series()                                      # 1D results: [(name, values, errors)]
    t.maps                                                    # 2D results, one per page
    ```

## Try it: interactive 3D

The ORNL adult male, rendered with `plot_3d()`. Drag to rotate, scroll to zoom and click the
legend to hide tissues.

<iframe src="assets/interactive/ornl_amale_3d.html" width="100%" height="620"
        class="pk-iframe" loading="lazy" title="Interactive 3D ORNL adult male"></iframe>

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
`plot_orthogonal()`, `plot_projection()`, `plot_organ_3d()` and `plot_3d()`. Code written for
one phantom type runs unchanged on the others. `pk.load_phantom("mrcp" | "voxel" | "ornl", name)`
chooses the type.

<div class="grid" markdown>

![The ORNL stylised family, newborn to adult](images/ornl_family.png)

![ICRP 110 voxel and ICRP 145 mesh, side by side](images/voxel_vs_mrcp_AM.png)

</div>

## Gallery

<div class="grid cards pk-gallery" markdown>

-   [![MRCP eye region, sagittal and transverse](images/organ_colours_eye.png)](images/organ_colours_eye.png)

    MRCP eye region, sagittal and transverse

-   [![Eyes: ICRP 110 voxel vs ICRP 145 mesh](images/eyes_voxel_vs_mrcp.png)](images/eyes_voxel_vs_mrcp.png)

    Eyes: ICRP 110 voxel vs ICRP 145 mesh

-   [![ORNL phantoms: organs and skeleton](images/ornl_organs.png)](images/ornl_organs.png)

    ORNL phantoms: organs and skeleton

-   [![ORNL transverse cuts](images/ornl_transverse.png)](images/ornl_transverse.png)

    ORNL transverse cuts

-   [![ICRP 110 voxel phantoms, shaded](images/voxel_front_views.png)](images/voxel_front_views.png)

    ICRP 110 voxel phantoms, shaded

-   [![ICRP 110 orthogonal cuts](images/voxel_orthogonal_AM.png)](images/voxel_orthogonal_AM.png)

    ICRP 110 orthogonal cuts

-   [![Anatomy of a Bragg curve](images/bragg_anatomy.png)](images/bragg_anatomy.png)

    Anatomy of a Bragg curve

-   [![Energy spread and the Bragg peak](images/energy_spread.png)](images/energy_spread.png)

    Energy spread and the Bragg peak

</div>

## Features in full

### Phantoms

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
  to hide tissues; saves to stand-alone HTML. [Try the demo](guide/phantoms/interactive.md).
- **Organ dose with PHITS.** Write gshow / 3dshow / organ-dose inputs, run PHITS, read
  `[t-deposit]` region tallies and draw organ-dose maps.

### Radiation therapy

- **Proton therapy.** One call simulates a pencil beam in a water cube: phitskit writes the PHITS
  input, runs PHITS and reads the results (depth dose, errors, Gy, lateral profiles, LET).
  Also: CSDA ranges (checked against NIST PSTAR), Bragg-peak metrics, the Bortfeld analytical
  curve, SOBP design and a reader for any PHITS tally. See [Proton beams](guide/therapy/proton/index.md).
- **BNCT beam shaping assemblies.** The Kansai BNCT Medical Center BSA (NeuCure, 30 MeV protons
  on Be) and the Bayesian-optimised Ardana & Sardjono BSA (R-0223) as ready PHITS models, with
  two-step T-WWG weight windows and the five IAEA free-beam criteria. See [Kansai](guide/therapy/bnct/kansai.md)
  and [Ardana & Sardjono](guide/therapy/bnct/ardana-sardjono.md).

## Where to go next

- [Installation](installation.md) and [Getting started](getting-started.md)
- [User guide](guide/index.md)
    - **Phantoms:** [MRCP (ICRP 145)](guide/phantoms/mrcp.md), [Voxel (ICRP 110)](guide/phantoms/voxel.md),
      [ORNL stylised](guide/phantoms/ornl.md), [Plotting](guide/phantoms/plotting.md),
      [Interactive 3D](guide/phantoms/interactive.md), [Organ dose with PHITS](guide/phantoms/organ-dose.md)
    - **Radiation therapy:** [Proton therapy](guide/therapy/proton/index.md),
      [BNCT](guide/therapy/bnct/index.md) ([Kansai BSA](guide/therapy/bnct/kansai.md),
      [Ardana & Sardjono BSA](guide/therapy/bnct/ardana-sardjono.md))
    - [Conventions](guide/conventions.md)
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
