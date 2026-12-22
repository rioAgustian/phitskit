# Working with results

`simulate_water` returns a `water_result`. This page lists what it contains. The second part
shows how to read any PHITS tally file yourself, including tallies phitskit did not write.

## The result object

```python
res = pk.simulate_water(pk.proton_beam(150), lateral=True, let=True)
```

| Attribute | Content |
|---|---|
| `res.z` | center of each depth bin [cm] |
| `res.dose` | energy deposited per bin per source proton [MeV] (relative units for the model) |
| `res.err` | relative statistical error of each bin (0.01 = 1 %); `to_dataframe()` gives it in % as `rel_err_%` |
| `res.relative_dose` | `dose` divided by its maximum |
| `res.dose_gy` | mean absorbed dose of each bin [Gy per source proton] (PHITS only) |
| `res.metrics` | Bragg-peak metrics: `r80`, `r90`, `peak_depth`, ... (see below) |
| `res.peak_error` | relative statistical error at the dose maximum |
| `res.lateral_r`, `res.lateral_z`, `res.lateral_dose`, `res.lateral_err` | r-z dose map, `lateral_dose[i_r, i_z]` [MeV/cm³ per source] (`lateral=True`) |
| `res.let_z`, `res.let_d` | depth and dose-averaged LET [keV/µm] (`let=True`) |
| `res.let_L`, `res.let_spectra` | LET bins and the dose-weighted LET spectrum of each depth bin |
| `res.source` | `"phits"` or `"model"` |
| `res.cached` | `True` when a finished run was loaded instead of run |
| `res.folder`, `res.input_file` | the run folder and its PHITS input |
| `res.histories`, `res.beams`, `res.phantom` | what was simulated |

| Method | What it does |
|---|---|
| `print(res)`, `res.summary()` | a short text summary |
| `res.plot(model=False, errors=True, normalize=True)` | depth-dose curve with its error band; `model=True` adds the analytical curve |
| `res.plot_lateral(depths=None)` | lateral profiles at a few depths |
| `res.plot_let()` | dose-averaged LET versus depth, with the dose curve |
| `res.to_dataframe()` | the depth-dose table as a pandas DataFrame |

All plot methods accept `ax=` to draw into an existing Matplotlib axis, so you can put several
results on one graph:

```python
ax = r100.plot(label="100 MeV")
r150.plot(ax=ax, label="150 MeV")
```

## Statistical errors

Check the error before you trust a curve. Near the Bragg peak it should be about 1 % or less:

```python
print(f"error at the peak: {100 * res.peak_error:.2f} %")
```

If it is too large, run again with more histories (four times more histories halve the error).

## Dose in Gy

`res.dose` is the energy deposited in each depth bin. `res.dose_gy` divides it by the mass of
the bin (a disc of radius `tally_radius` and thickness `dz`), giving the mean absorbed dose in
Gy per source proton. With the default, wide tally, this is the dose averaged over the whole
phantom width; for the dose on the beam axis, use a narrow tally, for example
`tally_radius=0.5`. For most analyses the shape is enough: `res.relative_dose`.

## Bragg-peak metrics

```python
m = res.metrics
m.as_dict()
```

| Field | Meaning |
|---|---|
| `peak_depth` | depth of the maximum dose |
| `r90`, `r80`, `r50`, `r20` | distal depths where the dose falls to 90, 80, 50 and 20 % of the maximum |
| `distal_falloff_80_20` | `r20 - r80`: the sharpness of the distal edge |
| `proximal_r90` | depth before the peak where the dose first reaches 90 % |
| `peak_width_80` | width of the peak at 80 % |
| `peak_to_entrance` | maximum dose divided by the entrance dose |

All depths are in cm. For PHITS results, phitskit averages over three bins before finding the
crossings, so that Monte Carlo noise does not shift them. To measure any other curve, use
`pk.bragg_metrics(z, dose, smooth=3)`.

## Lateral profiles

With `lateral=True`, `res.lateral_dose[i_r, i_z]` is the dose at radius `res.lateral_r[i_r]` and
depth `res.lateral_z[i_z]`, both in increasing order. phitskit reads PHITS's axis titles to
orient the map, so the order is always the same.

```python
import numpy as np
k = np.argmin(abs(res.lateral_z - 10.0))        # depth bin nearest to 10 cm
profile = res.lateral_dose[:, k]
```

`res.plot_lateral()` draws profiles at 1 cm, at half the range, at 90 % of the range and at the
peak. The profile widens with depth, because multiple Coulomb scattering spreads the beam.

## LET

With `let=True`, `res.let_d` is the dose-averaged LET of each 1 mm depth bin:
`LET_d = sum(L d(L) dL) / sum(d(L) dL)` over the dose-weighted LET spectrum. It is low
(a few keV/µm) at the entrance and rises steeply in the Bragg peak and beyond. It matters for the
biological effect of protons (RBE models). Beyond the range only a few particles remain, so
`let_d` is noisy there.

## Saving results

```python
res.to_dataframe().to_csv("p150_depth_dose.csv", index=False)
```

The run folder keeps every PHITS file, so you can also come back to a run later: calling
`simulate_water` with the same settings loads it.

## Reading any PHITS tally

`read_tally` reads any tally file that PHITS writes (the ANGEL format), not only the ones
phitskit makes: depth doses, spectra, region tables, 2D maps, in any number of pages.

```python
t = pk.read_tally("some_tally.out")
t.header        # the tally settings: {"mesh": "r-z", "nz": "100", "unit": "2", ...}
t.unit          # the unit text, e.g. "MeV/source"
t.tables        # 1D results, one per page
t.maps          # 2D results, one per page and particle
```

### 1D tables

```python
tab = t.tables[0]
tab.columns          # ['z-lower', 'z-upper', 'all', 'r.err']
tab.lower, tab.upper, tab.center
tab.value("all")     # one value column
tab.error("all")     # the relative errors that follow it
tab["r.err"]         # any column by name
tab.series()         # every curve: [(name, values, errors), ...]
tab.xlabel, tab.ylabel   # PHITS's axis titles, e.g. "z [cm]", "Dose [MeV/source]"
tab.page             # this page's bins, e.g. {"no": 1, "ir": 1, "r_range": (0.0, 1.0), "r": 0.5}
```

A table holds several curves when the tally has several particles (`part = proton neutron`),
or when `samepage` puts other bins on one page (for example all depth bins of a `[T-LET]`,
as in PHITS's `recommendation/ParticleTherapy`). `tab.series()` returns them all.

### 2D maps

```python
m = t.maps[0]
m.values             # values[row, column]
m.x, m.y             # bin centers of the columns and rows, as plotted by PHITS
m.xlabel, m.ylabel   # which physical axes they are, e.g. "z [cm]" and "x [cm]"
m.error              # relative errors, read from <file>_err.out when it exists
dose, x, z = m.oriented("x", "z")     # dose[i, j] at x[i], z[j], whatever PHITS's orientation
```

PHITS chooses the orientation of a 2D plot itself (for `axis = xz` it puts z horizontal), so use
`oriented` instead of guessing which index is which.

### Shortcuts

| Function | Returns |
|---|---|
| `pk.read_depth_dose(path)` | `z, value, rel_err` of an `axis = z` tally |
| `pk.read_let_spectra(path)` | `z_lower, z_upper, let_center, spectra` of a `[T-LET]`, in either page layout |
| `pk.dose_averaged_let(L, spectra, let_width=None)` | dose-averaged LET per spectrum |
| `pk.read_tdeposit_reg(path)` | `{region: (value, rel_err)}` of a `mesh = reg` tally |

The reader handles the details of PHITS's format: page headers and bin ranges, axis titles,
several particles, `samepage` layouts, contour and color maps, separate error files, summary
lines, and Fortran numbers written without `E` (such as `1.2345-100`). It has been tested on
PHITS's own sample outputs.

API: [`read_tally`](../../../api/proton.md#phitskit.tally.read_tally),
[`tally_table`](../../../api/proton.md#phitskit.tally.tally_table),
[`tally_map`](../../../api/proton.md#phitskit.tally.tally_map),
[`water_result`](../../../api/proton.md#phitskit.simulate.water_result).
