# Proton beams, Bragg peaks and SOBP

The first two phases of the proton-therapy roadmap use the classic teaching set-up: a
**water cube** with a proton pencil beam entering the middle of its front face. phitskit
writes the PHITS inputs, PHITS transports the protons, and phitskit reads and analyses
the tallies.

![SOBP](../images/sobp_10_15.png)

## 1. The water phantom and the beam

```python
import phitskit as pk

water = pk.WaterPhantom()                         # 30 cm water cube, entrance face at z = 0
water = pk.WaterPhantom("cylinder", (20, 20, 40)) # or a cylinder: diameter 20, depth 40 cm
beam  = pk.ProtonBeam(energy=150)                 # MeV; 1 % energy spread, 3 mm spot (sigma)
water.plot(beam)                                  # side view with the expected range
```

![Water cube](../images/water_cube.png)

| `ProtonBeam` field | Meaning | Default |
|---|---|---|
| `energy` | kinetic energy [MeV] (per nucleon for ions) | 150 |
| `energy_spread` | relative 1-sigma energy spread | 0.01 |
| `spot_sigma` | lateral 1-sigma spot size [cm]; 0 = infinitely thin | 0.3 |
| `x`, `y` | spot position [cm] | 0, 0 |
| `z` | source plane [cm], in air before the phantom | −1 |
| `particle` | PHITS `proj`: `"proton"`, `"alpha"`, `"12C"`, … | `"proton"` |

A 30 cm cube holds Bragg peaks up to about 210 MeV. `write_water_input` warns you when a beam's
range does not fit in the phantom.

## 2. Ranges in water

```python
pk.csda_range_water(150)                          # 15.77 cm (Bethe, I = 75 eV)
pk.csda_range_water(150, method="bragg-kleeman")  # 15.64 cm (R = 0.0022 E^1.77)
pk.energy_for_range(10.0)                         # 115.8 MeV
```

The Bethe integration uses I = 75 eV, the value PHITS uses for water. It agrees with NIST PSTAR
within 0.12 % from 90 to 190 MeV (checked in the test suite and in notebook 04).

## 3. PHITS inputs

```python
inp = pk.write_water_input("runs/p150.inp", beam, water,
                           maxcas=20000, maxbch=10,   # histories per batch, batches
                           dz=0.1,                    # 1 mm depth bins
                           let=True,                  # add [T-LET] for LET_d
                           lateral=True)              # add an r-z dose map
pk.run_phits(inp)
```

The `[Parameters]` follow PHITS's recommended particle-therapy input
(`recommendation/ParticleTherapy`):

| Parameter | Value | Why |
|---|---|---|
| `e-mode` | 2 | event-generator mode, required by `[T-LET]` |
| `nedisp` | 1 | energy straggling: correct Bragg-peak shape and depth |
| `nspred` | 2 | Lynch angular straggling (`ascat1 = 13.6`, `ascat2 = 0.038`): lateral spread |
| `negs` | 1 | EGS5 electron transport |

The beam is `s-type = 13` (Gaussian spot, FWHM = 2.355 sigma) with a Gaussian energy spectrum
(`e-type = 2`). The depth-dose tally is an r-z cylinder as wide as the phantom, so it gives the
**integral depth dose** (`<stem>_idd.out`, MeV/source per bin). Set `tally_radius=` for a
narrower, central-axis tally.

For a library of pristine peaks:

```python
inputs = pk.write_bragg_library("runs/library", [70, 100, 150, 200], water)
# then run runs/library/run_all.bat (Windows) or run_all.sh, or:
for f in inputs:
    pk.run_phits(f)
```

## 4. Reading PHITS tallies

[`read_tally`](../api/proton.md#phitskit.tally.read_tally) reads any PHITS tally output: 1D
tables (`axis = z`, `eng`, `let`, `reg`, …) and 2D `hc:` maps, on every page.

```python
z, dose, rel_err = pk.read_depth_dose("runs/p150_idd.out")
t = pk.read_tally("runs/p150_rz.out")            # t.maps[0].values, .x, .y
zl, zu, L, spectra = pk.read_let_spectra("runs/p150_let.out")
letd = pk.dose_averaged_let(L, spectra)          # dose-averaged LET per depth bin, keV/um
```

## 5. Bragg-peak metrics and the analytical reference

```python
m = pk.bragg_metrics(z, dose, smooth=3)
m.r80, m.r90, m.peak_depth, m.distal_falloff_80_20, m.peak_to_entrance
```

[`bortfeld_bragg`](../api/proton.md#phitskit.bragg.bortfeld_bragg) is the analytical Bragg
curve of Bortfeld (1997). It serves as an independent reference for PHITS results, and as a fast
stand-in for learning and for testing the SOBP tools without running PHITS. In the model, R80
equals the range parameter R0 within 0.01 cm.

## 6. Spread-out Bragg peak

```python
energies = pk.sobp_energies(proximal=10, distal=15)          # 20 layers, deepest just beyond 15 cm
lib  = pk.BraggLibrary.from_phits("runs/library")            # or .from_bortfeld(energies)
plan = pk.design_sobp(lib, proximal=10, distal=15)
plan.plot(); plan.table(); plan.metrics
pk.write_water_input("runs/sobp.inp", plan.beams(), water)   # multi-energy check with PHITS
```

- `sobp_energies` places the deepest layer 1.5 straggling sigmas beyond the target. That way the
  plateau, not the distal fall-off, covers the target edge. The other layers are spaced about one
  peak width apart.
- `design_sobp` finds non-negative weights (NNLS) that make the summed dose flat on the target.
  Library peaks deeper than the target edge are ignored, so they cannot stretch the plateau.
- `plan.beams()` gives `(ProtonBeam, weight)` pairs. `write_water_input` turns them into
  `<source> =` subsections, so a single PHITS run delivers the whole SOBP.

| Metric | Meaning |
|---|---|
| `flatness` | (D_max − D_min) / (D_max + D_min) on the target |
| `proximal_90`, `distal_90`, `distal_80` | depths where the dose crosses 90 % / 80 % of the plateau mean |
| `modulation_90` | `distal_90` − `proximal_90` |
| `entrance_to_plateau` | entrance dose / plateau dose |

With the analytical library, a 10–15 cm SOBP is flat to 0.2 %. With PHITS libraries, expect
about 1–2 %, set by Monte Carlo noise. Use more histories for flatter plateaus.

Notebook [`04_proton_bragg_peaks_and_SOBP`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/04_proton_bragg_peaks_and_SOBP.ipynb)
walks through all of this. Set `RUN_PHITS = True` to run the PHITS inputs on your computer.

*References: T. Bortfeld, Med. Phys. 24, 2024 (1997); NIST PSTAR; PHITS
`recommendation/ParticleTherapy`.*
