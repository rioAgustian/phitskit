# Tutorial 2: a spread-out Bragg peak

A single Bragg peak covers only a few millimetres. To give a uniform dose to a target from 10 to
15 cm deep, you add Bragg peaks of many energies, each with the right weight. The sum is a
**spread-out Bragg peak** (SOBP).

The workflow has five steps:

1. Choose the target depth.
2. Choose the beam energies.
3. Make a library of pristine (single-energy) Bragg peaks: with the model or with PHITS.
4. Find the weights that make the dose flat.
5. Check the plan with one PHITS run that delivers all the energies together.

## Step 1. Choose the target

```python
import phitskit as pk

proximal, distal = 10.0, 15.0     # the plateau should cover 10 to 15 cm of water
water = pk.WaterPhantom()
```

## Step 2. Choose the energies

```python
energies = pk.sobp_energies(proximal, distal)
print(len(energies), energies[:3], energies[-3:])
```

```text
20 [148.288 146.706 145.113] [119.495 117.649 115.781]
```

`sobp_energies` returns 20 energies, from the deepest to the shallowest:

- The **deepest** layer reaches slightly beyond 15 cm (by 1.5 times the range-straggling sigma,
  about 4.5 mm here). Without this margin, the distal edge of the target would sit on the falling edge
  of the last peak and receive too little dose.
- The **other** layers are spaced about one peak width apart in range (here 0.3 cm). Closer
  layers give a smoother plateau but more energies to deliver.

Change the spacing with `spacing=` (cm) or the number of layers with `n=`.

## Step 3. Make the library of Bragg peaks

### Option A: the analytical model (no PHITS)

```python
lib = pk.BraggLibrary.from_bortfeld(energies)
```

This takes less than a second. Use it to learn the method and to try different targets.

### Option B: PHITS

Write one input per energy, run them all, then read the results:

```python
pk.write_bragg_library("runs/library", energies, water, maxcas=20000, maxbch=10)
```

Run the inputs: double-click `runs/library/run_all.bat` on Windows, or run `sh run_all.sh` in
that folder on Linux or macOS. From Python:

```python
from pathlib import Path
for inp in sorted(Path("runs/library").glob("*/*.inp")):
    pk.run_phits(inp)
```

Then load the curves:

```python
lib = pk.BraggLibrary.from_phits("runs/library")
```

`from_phits` finds every `*_idd.out` file under the folder and reads each energy from the input
file next to it.

## Step 4. Find the weights

```python
plan = pk.design_sobp(lib, proximal, distal)
plan.plot()
plan.metrics
```

![SOBP](../../images/sobp_10_15.png)

`design_sobp` finds the non-negative weights that make the summed dose as flat as possible
between 10 and 15 cm (a non-negative least-squares fit). With the analytical library:

```text
{'flatness': 0.002, 'max_deviation': 0.003, 'proximal_90': 9.25, 'distal_90': 15.173,
 'distal_80': 15.273, 'modulation_90': 5.923, 'entrance_to_plateau': 0.689}
```

| Metric | Meaning | Here |
|---|---|---|
| `flatness` | (D_max - D_min) / (D_max + D_min) inside the target | 0.2 % |
| `max_deviation` | largest deviation from the plateau mean | 0.3 % |
| `proximal_90` | depth where the dose first reaches 90 % of the plateau | 9.25 cm |
| `distal_90`, `distal_80` | depths where the dose falls to 90 % and 80 % after the plateau | 15.17 and 15.27 cm |
| `modulation_90` | `distal_90 - proximal_90`: the length of the plateau | 5.9 cm |
| `entrance_to_plateau` | entrance dose divided by the plateau dose | 0.69 |

The plan as a table:

```python
plan.table()
```

```text
    energy_MeV  csda_range_cm    weight
0      148.288         15.454  0.405861
1      145.113         14.880  0.074121
2      143.507         14.593  0.076688
...
17     117.649         10.287  0.016954
18     115.781         10.000  0.019232
```

The deepest energy gets about 40 % of all protons. Every shallower peak lands on top of the
dose already given by the deeper ones, so it needs fewer protons. A layer with zero weight is
left out of the table (here 19 of the 20 energies are used).

### Fine-tuning

```python
plan = pk.design_sobp(lib, proximal, distal, margin=0.2)        # fit only 10.2 to 14.8 cm
plan = pk.design_sobp(lib, proximal, distal, distal_weight=0.5) # penalise dose beyond 15.3 cm
```

- `margin` leaves the edges of the target out of the fit.
- `distal_weight` adds a penalty on the dose beyond the target, which sharpens the distal
  fall-off at a small cost in flatness.

## Step 5. Check the plan with PHITS

The weights came from separate runs. To check them, deliver all the energies in one run:

```python
inp = pk.write_water_input("runs/sobp/sobp.inp", plan.beams(), water,
                           maxcas=50000, maxbch=20)
pk.run_phits(inp)

z, dose, err = pk.read_depth_dose("runs/sobp/sobp_idd.out")
pk.sobp_metrics(z, dose, proximal, distal)
```

`plan.beams()` returns a list of `(ProtonBeam, weight)` pairs. `write_water_input` writes them
as `<source>` subsections, so PHITS samples each energy in proportion to its weight. Pass
`plan.beams(energy_spread=..., spot_sigma=...)` if your library used other beam settings.

What to expect: with a PHITS library and the default histories, the flatness is usually about
1 to 2 %, limited by Monte Carlo noise in the library curves. Use more histories in Step 3 for a
flatter plateau.

## Exercises

1. Design SOBPs for 5 to 8 cm and for 15 to 25 cm (use a 40 cm deep phantom for the second).
   How do `entrance_to_plateau` and the number of layers change?
2. Compare `spacing=0.2` with `spacing=0.6`. When does the plateau start to ripple?
3. Make the library with `energy_spread=0.005`. Do you need more or fewer layers?
4. Add `let=True` in Step 5 and plot the dose-averaged LET across the SOBP. Where is it highest?

API: [`sobp_energies`](../../api/proton.md#phitskit.sobp.sobp_energies),
[`BraggLibrary`](../../api/proton.md#phitskit.sobp.BraggLibrary),
[`design_sobp`](../../api/proton.md#phitskit.sobp.design_sobp),
[`SOBPPlan`](../../api/proton.md#phitskit.sobp.SOBPPlan),
[`sobp_metrics`](../../api/proton.md#phitskit.sobp.sobp_metrics).
