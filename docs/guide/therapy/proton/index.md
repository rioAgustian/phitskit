# Proton therapy: overview

This part of the guide teaches you to simulate proton beams in water with phitskit and PHITS.
It starts with one Bragg peak and ends with a spread-out Bragg peak (SOBP), the basic building
block of proton therapy.

![SOBP](../../../images/sobp_10_15.png)

## One line per simulation

You never write a PHITS input or open a PHITS output file. One call does everything:

```python
import phitskit as pk

res = pk.simulate_water(pk.proton_beam(150))   # write the input, run PHITS, read the results
res.plot()                                    # depth-dose curve with its error band
res.metrics.r80                               # range: 15.6 cm
```

```text
proton_beam + water_phantom
          |
   simulate_water()   writes the PHITS input   ->  runs PHITS  ->  reads every tally
          |                                                         checks for errors
          v
     water_result:  depth dose, errors, Gy, range and peak metrics, lateral profiles, LET, plots
```

Each run is kept in its own folder under `phitskit_runs/`. Ask for the same simulation again and
phitskit loads the finished run in a fraction of a second instead of running PHITS again.
Without PHITS, the same call uses an analytical Bragg-curve model (Bortfeld 1997), so you can
learn everything first and run PHITS later.

## What you will learn

| Page | You will |
|---|---|
| [Tutorial 1: a Bragg peak](first-bragg-peak.md) | simulate a 150 MeV beam in a water cube and measure its range |
| [Beam, phantom and simulation options](options.md) | change the energy, spot, phantom, histories and scored quantities |
| [Working with results](results.md) | use the result object; read any PHITS tally file |
| [Tutorial 2: a spread-out Bragg peak](sobp.md) | make a flat dose over a target depth from many energies |
| [Troubleshooting](troubleshooting.md) | fix the common problems |

## The physics in five ideas

**1. Protons stop.** A proton loses energy continuously as it slows down in water, and stops at
a depth called its **range**. Higher energy means deeper range: 100 MeV protons reach about
7.7 cm, 150 MeV about 15.8 cm and 200 MeV about 26 cm.

**2. Most dose is at the end.** The energy loss per cm (stopping power) rises as the proton
slows down, so the dose rises with depth and peaks just before the protons stop. This peak is
the **Bragg peak**. Beyond it the dose falls to almost zero within a few millimeters.

![Bragg curve anatomy](../../../images/bragg_anatomy.png)

**3. The range is measured at the distal 80 %.** Not every proton stops at the same depth
(*range straggling*), so the peak has a sloped distal edge. The depth where the dose falls to
80 % of the maximum, **R80**, is the standard estimate of the mean range.

**4. Energy spread widens the peak.** Real accelerators deliver a small spread of energies.
More spread gives a lower, wider peak and a slower fall-off, but the range (R80) stays the same.

![Energy spread](../../../images/energy_spread.png)

**5. One peak is too narrow for a tumor.** A single Bragg peak is only a few millimeters wide.
Adding peaks of many energies, each with the right weight, gives a flat dose plateau across the
target depth: the **spread-out Bragg peak** ([Tutorial 2](sobp.md)).

## Before you start

- phitskit installed (see [Installation](../../../installation.md)).
- PHITS installed, if you want Monte Carlo results. Check that phitskit finds it:

    ```python
    pk.check_phits()        # PHITS found at C:\phits
    ```

    phitskit looks at the `PHITSPATH` environment variable and the usual locations
    (`C:/phits`, `~/phits`, ...). Without PHITS, the tutorials still work with the analytical model.

The notebook
[`04_proton_bragg_peaks_and_SOBP`](https://github.com/rioAgustian/phitskit/blob/media/notebooks/04_proton_bragg_peaks_and_SOBP.ipynb)
contains all the code from these pages.

*References: T. Bortfeld, Med. Phys. 24, 2024 (1997); ICRU Report 49 and NIST PSTAR (stopping
powers and ranges); PHITS `recommendation/ParticleTherapy`.*
