# Organ peak doses, DVHs and the dose report

BNCT is prescribed on the **maximum** dose of the organs at risk (normal brain, oral mucosa,
skin, lens), because the tumor dose of each cell is uncertain (IAEA, *Advances in BNCT*, 2023,
section 11.3). Dosimetry papers and the IAEA (section 12.6) also ask for dose-volume
statistics (ICRU 83: near-maximum D2%, median D50%, near-minimum D98%), the weighting factors
next to every weighted dose, and the details of the set-up and of the calculation. This page
shows how phitskit gives each of them.

## The organ dose mesh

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

!!! note "What the peak is"
    The peak is the highest **0.5 cm bin**, not a point. A bin that straddles two tissues
    (skin and air, mucosa and an air cavity) holds the dose averaged over the bin, so thin
    organs can be underestimated: `organ_mesh_resolution=0.25` with a smaller
    `organ_mesh_size` improves it at the cost of statistics. The single highest bin is the
    noisiest; D0.1cc and D1cc are more stable.

## Peaks in the tolerance check

`res.tolerance_check`, `res.tolerance_report` and `res.max_irradiation_time` now compare
`max` limits (brain 12 Gy-Eq, mucosa 12 Gy-Eq, scalp 8.5 Gy-Eq, TG-101 point doses ...) with
the organ **peak** from the mesh; the `basis` column says where the dose comes from
(`mesh max`, `mesh max, part of organ` or `organ mean`). Pass `peak="D0.1cc"` (or `"D1cc"`,
`"D2"`) to use a volume metric instead of the highest bin. Organs outside the mesh still fall
back to the organ mean (status `ok (mean only)`).

## Units with their factors

The IAEA asks for every weighted dose to be reported with its model and factors:

```python
proto.isoe_label(tumor=True)
# 'Gy (IsoE; RBE_H = 3.2, RBE_N = 3.2, RBE_gamma = 1, CBE = 3.8)'
print(proto.describe())        # boron concentrations, CBE and RBE in a few lines
```

## The dose report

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
