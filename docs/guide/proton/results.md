# Reading PHITS results

PHITS writes each tally to a text file in the ANGEL format. phitskit reads these files into NumPy
arrays. This page covers the three tallies of the water inputs, then the general reader.

## Depth dose

```python
z, dose, err = pk.read_depth_dose("runs/p150/p150_idd.out")
```

| Array | Content |
|---|---|
| `z` | centre of each depth bin [cm] |
| `dose` | energy deposited in the bin, per source proton [MeV] |
| `err` | relative statistical error of each bin (0.01 = 1 %) |

### Statistical errors

Check `err` before you trust a curve. Near the Bragg peak it should be about 1 % or less:

```python
print(f"error at the peak: {100 * err[np.argmax(dose)]:.2f} %")
```

Plot the curve with its error band:

```python
ax.plot(z, dose)
ax.fill_between(z, dose * (1 - err), dose * (1 + err), alpha=0.3)
```

If the error is too large, increase `maxcas` or `maxbch` (four times more histories halve the
error).

### From MeV per bin to Gy

The tally gives energy per bin. To get the absorbed dose in Gy per proton, divide by the mass of
the bin (a disc of radius `r` and thickness `dz`):

```python
r, dz, rho = 15.0, 0.1, 1.0                     # tally radius [cm], bin width [cm], g/cm^3
mass_kg = np.pi * r**2 * dz * rho * 1e-3
dose_gy = dose * 1.602176634e-13 / mass_kg      # Gy per source proton
```

For the integral depth dose, the relative shape is usually all you need, so most analyses
normalise the curve (`dose / dose.max()`) and skip this step.

### Bragg-peak metrics

```python
m = pk.bragg_metrics(z, dose, smooth=3)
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

All depths are in cm. Use `smooth=3` (an average over three bins) for PHITS curves, so that
Monte Carlo noise does not shift the crossings. Use `entrance_depth=` to choose where the
entrance dose is taken.

### Comparing with the model

```python
model = pk.bortfeld_bragg(z, energy=150, energy_spread=0.01)
ax.plot(z, dose / dose.max(), label="PHITS")
ax.plot(z, model / model.max(), "--", label="Bortfeld model")
```

The two curves should agree in shape. Expect a small shift of the peak (a few mm at most),
because the model uses the Bragg-Kleeman range rule and PHITS uses its own stopping powers.

## Lateral profiles

With `lateral=True`, `<stem>_rz.out` holds the dose on a grid of radius and depth.

```python
t = pk.read_tally("runs/p150/p150_rz.out")
m = t.maps[0]
print(m.values.shape, m.x.shape, m.y.shape)
```

`m.values[row, col]` is the dose, with column coordinates `m.x` and row coordinates `m.y` (bin
centres). Compare the shapes with your settings (`nr = 40` radial bins and `nz/5` depth bins by
default) to see which axis is the radius and which is the depth. The relative errors are in a
second file, `p150_rz_err.out`, which `read_tally` reads the same way.

To plot the lateral profile at one depth (here, assuming the columns are the radius):

```python
k = np.argmin(abs(m.y - 10.0))           # row nearest to 10 cm depth
ax.plot(m.x, m.values[k] / m.values[k].max())
ax.set_xlabel("Radius (cm)")
```

The profile widens with depth, because multiple Coulomb scattering spreads the beam.

## LET

With `let=True`, `<stem>_let.out` holds a dose-weighted LET spectrum for every 1 mm depth bin.

```python
zl, zu, L, spectra = pk.read_let_spectra("runs/p150/p150_let.out")
letd = pk.dose_averaged_let(L, spectra)
ax.plot(0.5 * (zl + zu), letd)
ax.set_xlabel("Depth in water (cm)")
ax.set_ylabel("Dose-averaged LET (keV/µm)")
```

| Array | Content |
|---|---|
| `zl`, `zu` | lower and upper edges of each depth bin [cm] |
| `L` | centres of the LET bins [keV/µm in water] |
| `spectra[k]` | dose per unit LET in depth bin `k` |
| `letd` | dose-averaged LET of each depth bin |

The dose-averaged LET is low (a few keV/µm) at the entrance and rises steeply in the Bragg peak
and beyond. It matters for the biological effect of protons (RBE models). Beyond the range only
a few particles remain, so `letd` is noisy there.

## Any PHITS tally

`read_tally` reads any ANGEL-format tally file, not only the ones phitskit writes:

```python
t = pk.read_tally("some_tally.out")
t.header        # dict of the tally settings (mesh, nz, zmin, unit, ...)
t.unit          # the unit text
t.tables        # 1D results, one per page
t.maps          # 2D results, one per page
```

A 1D table (`t.tables[i]`) has:

```python
tab.columns      # column names, e.g. ['z-lower', 'z-upper', 'all', 'r.err']
tab.lower, tab.upper, tab.center
tab.value("all") # values of one particle column
tab.error("all") # the relative errors that follow it
tab["r.err"]     # any column by name
tab.page         # page information (for example the region or depth of this page)
```

Several particle columns (`part = proton neutron`) give one value column and one error column
for each.

API: [`read_tally`](../../api/proton.md#phitskit.tally.read_tally),
[`read_depth_dose`](../../api/proton.md#phitskit.tally.read_depth_dose),
[`read_let_spectra`](../../api/proton.md#phitskit.tally.read_let_spectra),
[`dose_averaged_let`](../../api/proton.md#phitskit.tally.dose_averaged_let).
