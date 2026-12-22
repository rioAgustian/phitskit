# Tutorial 1: a Bragg peak

In this tutorial you send a 150 MeV proton beam into a 30 cm water cube, run PHITS, plot the
depth-dose curve and measure the range. You will not touch a PHITS file: phitskit writes the
input, runs PHITS and reads the results for you. Run the steps in a Jupyter notebook or a
Python script.

## Step 1. Import phitskit and check PHITS

```python
import phitskit as pk

pk.check_phits()
```

```text
PHITS found at C:\phits
```

If PHITS is not found, see [Troubleshooting](troubleshooting.md#phits-is-not-found). You can
still do the whole tutorial: phitskit then uses the analytical model.

## Step 2. Define the beam

```python
beam = pk.proton_beam(energy=150)      # 150 MeV protons
print(f"spot FWHM      : {beam.fwhm:.2f} cm")
print(f"expected range : {beam.range_csda:.2f} cm")
```

```text
spot FWHM      : 0.71 cm
expected range : 15.77 cm
```

The defaults describe a typical clinical pencil beam: 1 % energy spread, a Gaussian spot with
sigma 3 mm, aimed along +z at the center of the phantom, starting 1 cm in front of it.
`range_csda` is the continuous-slowing-down range in water. It tells you, before any simulation,
where the Bragg peak will be. All the options are in
[Beam, phantom and simulation options](options.md#the-beam).

## Step 3. Define the water phantom

```python
water = pk.water_phantom()             # 30 x 30 x 30 cm water cube
water.plot(beam)
```

![Water cube](../../../images/water_cube.png)

The front face of the cube is at `z = 0`, and the beam travels in +z. The red bar marks the
expected range. Always look at this picture first: the Bragg peak must lie inside the phantom.

## Step 4. Simulate

```python
res = pk.simulate_water(beam, water)
```

```text
Running PHITS: proton_150MeV, 200,000 histories, in phitskit_runs/proton_150MeV_4701e2 ...
Done in <time> s. R80 = <range> cm, statistical error at the peak <error> %.
```

This one call:

1. writes a complete PHITS input with PHITS's recommended particle-therapy physics,
2. runs PHITS and waits for it to finish,
3. checks that PHITS produced its results, and if not, raises an error quoting `phits.out`,
4. reads the depth-dose tally and returns a result object, `res`.

!!! tip "Start with a short run"
    For a first test, use fewer histories: `pk.simulate_water(beam, water, histories=20_000)`.
    Then run the default 200 000 for a smooth curve.

**Running it again is instant.** Each run lives in its own folder under `phitskit_runs/`. Call
`simulate_water` again with the same settings, for example after restarting the notebook, and
phitskit loads the finished run instead of running PHITS:

```text
Loading the finished run in phitskit_runs/proton_150MeV_4701e2 (rerun=True to run PHITS again).
```

Change any setting (energy, histories, phantom, ...) and phitskit makes a new folder and a new
run. Use `rerun=True` to force a new PHITS run with the same settings.

## Step 5. Look at the result

```python
print(res)
res.plot(model=True)          # depth dose, error band, and the analytical model for comparison
```

Printing the result gives a summary. Here it is for the analytical model
(`backend="model"`); a PHITS result has the same lines plus the number of histories and the
statistical error at the peak:

```text
proton beam: 150 MeV
phantom: water cube 30 x 30 x 30 cm, density 1
source: analytical model (Bortfeld 1997)
peak depth 15.34 cm | R90 15.55 | R80 15.63 cm | fall-off 80-20 4.2 mm | peak/entrance 3.37
```

The numbers are also available one by one:

```python
res.metrics.r80               # range [cm]
res.metrics.peak_depth        # depth of the maximum [cm]
res.metrics.distal_falloff_80_20
res.peak_error                # relative statistical error at the peak
res.z, res.dose, res.err      # the curve itself (NumPy arrays)
res.dose_gy                   # dose in Gy per proton
res.to_dataframe()            # a table; save it with .to_csv("p150.csv")
```

[Working with results](results.md) lists everything in `res`.

## Step 6. Check your result

Your PHITS result should be close to these values. If it is not, see
[Troubleshooting](troubleshooting.md).

| Quantity | What to expect at 150 MeV | Why |
|---|---|---|
| R80 | about 15.6 to 15.8 cm | the CSDA range from NIST PSTAR is 15.77 cm; R80 is slightly shorter |
| Fall-off R80 to R20 | about 4 to 5 mm | set by range straggling plus the 1 % energy spread |
| Peak / entrance | about 3 to 3.5 | lower with more energy spread |
| Dose beyond the peak | close to zero, with a small tail | the tail comes from secondary particles (mostly neutrons and gammas) |
| Error at the peak | below 1 % | if higher, use more histories |

The model's R80 (15.63 cm) uses the Bragg-Kleeman range rule, which is about 1 % shorter than
the Bethe/PSTAR range at this energy. PHITS should come out closer to the PSTAR value.

## Step 7. Lateral profiles and LET

Ask for more quantities in the same call:

```python
res = pk.simulate_water(beam, water, lateral=True, let=True)
res.plot_lateral()            # beam profiles at several depths: the beam widens with depth
res.plot_let()                # dose-averaged LET versus depth: it rises steeply in the peak
```

These need PHITS; the analytical model gives the depth dose only.

## Without PHITS

`simulate_water` uses PHITS when it finds it, and the analytical model otherwise (with a
warning). To choose yourself:

```python
pk.simulate_water(beam, backend="model")   # never run PHITS
pk.simulate_water(beam, backend="phits")   # always PHITS; error if it is not installed
```

## Exercises

1. Simulate 100 MeV and 200 MeV beams. Does R80 follow `pk.csda_range_water`? (For 200 MeV,
   use a deeper phantom: `pk.water_phantom(size=(30, 30, 40))`.)
2. Set `energy_spread=0` and then `0.02` in `proton_beam`. What happens to the peak height, the
   fall-off and R80?
3. Find the energy that puts the range at exactly 10 cm with `pk.energy_for_range(10)`, then
   check it with `simulate_water`.
4. Plot two results on one graph:
   `ax = r1.plot(label="100 MeV"); r2.plot(ax=ax, label="150 MeV")`.

Next: [Tutorial 2: a spread-out Bragg peak](sobp.md).
