# Tutorial 1: a Bragg peak

In this tutorial you send a 150 MeV proton beam into a 30 cm water cube, run PHITS, plot the
depth-dose curve and measure the range. Run the steps in a Jupyter notebook or a Python script.

## Step 1. Import phitskit

```python
import numpy as np
import matplotlib.pyplot as plt
import phitskit as pk
```

## Step 2. Define the beam

```python
beam = pk.ProtonBeam(energy=150)      # 150 MeV protons
print(f"spot FWHM      : {beam.fwhm:.2f} cm")
print(f"expected range : {beam.range_csda:.2f} cm")
```

```text
spot FWHM      : 0.71 cm
expected range : 15.77 cm
```

The defaults describe a typical clinical pencil beam: 1 % energy spread, a Gaussian spot with
sigma 3 mm, aimed along +z at the centre of the phantom, starting 1 cm in front of it.
`range_csda` is the continuous-slowing-down range in water. It tells you, before any simulation,
where the Bragg peak will be. All the beam options are in
[Beam, phantom and tally options](options.md#the-beam).

## Step 3. Define the water phantom

```python
water = pk.WaterPhantom()             # 30 x 30 x 30 cm water cube
water.plot(beam)
```

![Water cube](../../images/water_cube.png)

The front face of the cube is at `z = 0`, and the beam travels in +z. The red bar marks the
expected range. Always look at this picture first: the Bragg peak must lie inside the phantom.

## Step 4. Write the PHITS input

```python
inp = pk.write_water_input("runs/p150/p150.inp", beam, water)
print(inp.read_text())
```

This writes a complete PHITS input. The main parts are:

| Section | Content |
|---|---|
| `[Parameters]` | 20 000 histories x 10 batches, with PHITS's recommended particle-therapy physics |
| `[Source]` | your beam: Gaussian spot (`s-type = 13`) and Gaussian energy spectrum (`e-type = 2`) |
| `[Material]` | water (H and O by mass) and air |
| `[Surface]`, `[Cell]` | the water cube, surrounded by air |
| `[T-Deposit]` | depth dose in 1 mm bins, written to `p150_idd.out` |

The input file is plain text. Open it, read the comments, and change it by hand if you like.
[Beam, phantom and tally options](options.md#what-is-in-the-input) explains every line.

!!! tip "Start with a short run"
    For a first test, use fewer histories, for example
    `write_water_input(..., maxcas=2000, maxbch=5)`. Check that everything works, then go back
    to the default for a smooth curve.

## Step 5. Run PHITS

From Python:

```python
pk.run_phits(inp)
```

`run_phits` waits until PHITS has finished. PHITS writes its output files into the folder of the
input file (`runs/p150/`).

You can also run the input yourself: on Windows, drag `p150.inp` onto the PHITS shortcut (or use
PHITS's "Send to" menu); on Linux or macOS, run `phits.sh p150.inp` in that folder.

!!! note "No PHITS?"
    Skip this step and use the analytical model in Step 6. You will get a curve very close to
    the PHITS result.

When the run is done, the folder contains:

| File | Content |
|---|---|
| `phits.out` | the run summary: settings, timing, warnings. Read it if anything looks wrong. |
| `p150_idd.out` | the depth-dose tally |
| `p150_idd.eps` | PHITS's own picture of the tally |

## Step 6. Read and plot the depth dose

```python
z, dose, err = pk.read_depth_dose("runs/p150/p150_idd.out")
```

`z` is the centre of each 1 mm depth bin (cm), `dose` the energy deposited per bin per source
proton (MeV), and `err` the relative statistical error of each bin.

Without PHITS, make the same curve with the model:

```python
z = np.arange(0.05, 30, 0.1)
dose = pk.bortfeld_bragg(z, energy=150, energy_spread=0.01)
```

Plot it:

```python
fig, ax = plt.subplots()
ax.plot(z, dose / dose.max())
ax.set_xlabel("Depth in water (cm)")
ax.set_ylabel("Relative dose")
```

## Step 7. Measure the Bragg peak

```python
m = pk.bragg_metrics(z, dose, smooth=3)
print(f"peak depth      {m.peak_depth:.2f} cm")
print(f"range R80       {m.r80:.2f} cm")
print(f"fall-off 80-20  {10 * m.distal_falloff_80_20:.1f} mm")
print(f"peak/entrance   {m.peak_to_entrance:.2f}")
```

The analytical model gives:

```text
peak depth      15.35 cm
range R80       15.64 cm
fall-off 80-20  4.2 mm
peak/entrance   3.37
```

`smooth=3` averages over three bins before searching for the crossings. It reduces the effect
of Monte Carlo noise on PHITS curves; leave it at 0 for the smooth model curve.

## Step 8. Check your result

Your PHITS result should be close to these values. If it is not, see
[Troubleshooting](troubleshooting.md).

| Quantity | What to expect at 150 MeV | Why |
|---|---|---|
| R80 | about 15.6 to 15.8 cm | the CSDA range from NIST PSTAR is 15.77 cm; R80 is slightly shorter |
| Fall-off R80 to R20 | about 4 to 5 mm | set by range straggling plus the 1 % energy spread |
| Peak / entrance | about 3 to 3.5 | lower with more energy spread |
| Dose beyond the peak | close to zero, with a small tail | the tail comes from secondary particles (mostly neutrons and gammas) |

The model's R80 (15.64 cm) uses the Bragg-Kleeman range rule, which is about 1 % shorter than
the Bethe/PSTAR range at this energy. PHITS should come out closer to the PSTAR value.

## Exercises

1. Run 100 MeV and 200 MeV beams. Does R80 follow `pk.csda_range_water`? (For 200 MeV, use a
   deeper phantom: `pk.WaterPhantom(size=(30, 30, 40))`.)
2. Set `energy_spread=0` and then `0.02`. What happens to the peak height, the fall-off and R80?
3. Find the energy that puts the range at exactly 10 cm with `pk.energy_for_range(10)`, then
   check it with a PHITS run.
4. Add `let=True` to `write_water_input` and plot the dose-averaged LET versus depth
   ([Reading PHITS results](results.md#let)).

Next: [Tutorial 2: a spread-out Bragg peak](sobp.md).
