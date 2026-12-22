# Tutorial 2: a spread-out Bragg peak

A single Bragg peak covers only a few millimeters. To give a uniform dose to a target from 10 to
15 cm deep, you add Bragg peaks of many energies, each with the right weight. The sum is a
**spread-out Bragg peak** (SOBP).

## The whole SOBP in one call

```python
import phitskit as pk

sobp = pk.simulate_sobp(proximal=10, distal=15)
sobp.plot()
sobp.table()
```

This one call does four things:

1. chooses the beam energies that cover 10 to 15 cm,
2. simulates one Bragg peak per energy with PHITS (the *library*),
3. finds the weights that make the dose flat between 10 and 15 cm,
4. runs PHITS once more with all the weighted energies together, to check the result.

```text
SOBP 10-15 cm: 20 energies from 115.8 to 148.3 MeV
[1/20] 148.288 MeV: done (R80 ... cm)
...
[20/20] 115.781 MeV: done (R80 ... cm)
Weights found: flatness of the plan ... %
Checking the plan with one PHITS run of all energies together ...
SOBP 10-15 cm, 19 energies, library: PHITS (phitskit_runs/sobp_10-15cm/library)
PHITS check run: flatness ... %, proximal 90 % ... cm, distal 90 % ... cm, ...
```

![SOBP](../../../images/sobp_10_15.png)

Everything is kept in `phitskit_runs/sobp_10-15cm/`. Calling `simulate_sobp(10, 15)` again
loads the finished runs, so you can redesign the weights (Step 4 below) without running the
library again. Without PHITS, the library comes from the analytical model and there is no
check run.

| `simulate_sobp` option | Meaning | Default |
|---|---|---|
| `proximal`, `distal` | target depth [cm] | (required) |
| `phantom` | a `water_phantom` | 30 cm cube |
| `library_histories` | histories per library energy | 100 000 |
| `check_histories` | histories of the check run | 500 000 |
| `check` | run the PHITS check | `True` |
| `spacing`, `n` | layer spacing [cm] or number of layers | automatic |
| `distal_weight`, `margin` | fine-tuning of the weights (see Step 4) | 0, 0 |
| `energy_spread`, `spot_sigma` | beam settings for every layer | 0.01, 0.3 cm |
| `let` | score LET in the check run | `False` |
| `backend`, `rerun`, `folder` | as for `simulate_water` | |

The result has `sobp.plan` (energies and weights), `sobp.library`, `sobp.check` (the PHITS check
run, a `water_result`) and `sobp.metrics` (measured on the check run when there is one).

The rest of this tutorial goes through the same steps one by one, so you can see what happens
inside.

## Step 1. Choose the target

```python
proximal, distal = 10.0, 15.0     # the plateau should cover 10 to 15 cm of water
water = pk.water_phantom()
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
  about 4.5 mm here). Without this margin, the distal edge of the target would sit on the
  falling edge of the last peak and receive too little dose.
- The **other** layers are spaced about one peak width apart in range (here 0.3 cm). Closer
  layers give a smoother plateau but more energies to deliver.

Change the spacing with `spacing=` (cm) or the number of layers with `n=`.

## Step 3. Make the library of Bragg peaks

```python
lib = pk.run_bragg_library(energies, water, histories=100_000)    # PHITS
lib = pk.bragg_library.from_bortfeld(energies)                     # or the analytical model
```

`run_bragg_library` simulates each energy (or loads it, if it has been run before) and returns
all the depth-dose curves on one depth grid.

## Step 4. Find the weights

```python
plan = pk.design_sobp(lib, proximal, distal)
plan.plot()
plan.metrics
```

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
plan = pk.design_sobp(lib, proximal, distal, distal_weight=0.5) # penalize dose beyond 15.3 cm
```

- `margin` leaves the edges of the target out of the fit.
- `distal_weight` adds a penalty on the dose beyond the target, which sharpens the distal
  fall-off at a small cost in flatness.

The same options work in `simulate_sobp(..., margin=0.2)`: the library runs are reused and only
the check run is repeated.

## Step 5. Check the plan with PHITS

The weights came from separate runs. To check them, deliver all the energies in one run:

```python
check = pk.simulate_water(plan.beams(), water, histories=500_000)
pk.sobp_metrics(check.z, check.dose, proximal, distal)
```

`plan.beams()` returns a list of `(proton_beam, weight)` pairs; PHITS samples each energy in
proportion to its weight. Pass `plan.beams(energy_spread=..., spot_sigma=...)` if your library
used other beam settings.

What to expect: with a PHITS library and the default histories, the flatness is usually about
1 to 2 %, limited by Monte Carlo noise in the library curves. Use more library histories for a
flatter plateau.

## Exercises

1. Design SOBPs for 5 to 8 cm and for 15 to 25 cm (use a 40 cm deep phantom for the second).
   How do `entrance_to_plateau` and the number of layers change?
2. Compare `spacing=0.2` with `spacing=0.6`. When does the plateau start to ripple?
3. Make the library with `energy_spread=0.005`. Do you need more or fewer layers?
4. Use `simulate_sobp(10, 15, let=True)` and plot `sobp.check.plot_let()`. Where is the LET
   highest?

API: [`simulate_sobp`](../../../api/proton.md#phitskit.simulate.simulate_sobp),
[`sobp_energies`](../../../api/proton.md#phitskit.sobp.sobp_energies),
[`run_bragg_library`](../../../api/proton.md#phitskit.simulate.run_bragg_library),
[`design_sobp`](../../../api/proton.md#phitskit.sobp.design_sobp),
[`sobp_plan`](../../../api/proton.md#phitskit.sobp.sobp_plan),
[`sobp_metrics`](../../../api/proton.md#phitskit.sobp.sobp_metrics).
