# Proton beams: overview

This part of the guide teaches you to simulate proton beams in water with phitskit and PHITS.
It starts with one Bragg peak and ends with a spread-out Bragg peak (SOBP), the basic building
block of proton therapy.

![SOBP](../../images/sobp_10_15.png)

## What you will learn

| Page | You will |
|---|---|
| [Tutorial 1: a Bragg peak](first-bragg-peak.md) | set up a beam and a water cube, run PHITS, plot the depth dose and measure the range |
| [Beam, phantom and tally options](options.md) | change the energy, spot size, phantom shape, tallies and number of histories |
| [Reading PHITS results](results.md) | read depth-dose, lateral and LET tallies, units and statistical errors |
| [Tutorial 2: a spread-out Bragg peak](sobp.md) | combine many energies into a flat dose over a target depth |
| [Troubleshooting](troubleshooting.md) | fix the common problems |

## How phitskit and PHITS work together

phitskit never transports particles itself. It does three jobs around PHITS:

1. **Write** the PHITS input: geometry, materials, beam and tallies.
2. **Run** PHITS (optional; you can also run the input yourself).
3. **Read and analyse** the PHITS tally files: depth dose, range, peak shape, SOBP weights.

```text
ProtonBeam + WaterPhantom  ->  write_water_input()  ->  p150.inp
                                                          |
                                                   PHITS (run_phits)
                                                          |
             bragg_metrics(), design_sobp()  <-  read_depth_dose()  <-  p150_idd.out
```

phitskit also has an **analytical Bragg-curve model** (Bortfeld 1997). It gives a realistic
curve in a fraction of a second without PHITS, so you can learn the tools first and use PHITS
for the real answer.

## The physics in five ideas

**1. Protons stop.** A proton loses energy continuously as it slows down in water, and stops at
a depth called its **range**. Higher energy means deeper range: 100 MeV protons reach about
7.7 cm, 150 MeV about 15.8 cm and 200 MeV about 26 cm.

**2. Most dose is at the end.** The energy loss per cm (stopping power) rises as the proton
slows down, so the dose rises with depth and peaks just before the protons stop. This peak is
the **Bragg peak**. Beyond it the dose falls to almost zero within a few millimetres.

![Bragg curve anatomy](../../images/bragg_anatomy.png)

**3. The range is measured at the distal 80 %.** Not every proton stops at the same depth
(*range straggling*), so the peak has a sloped distal edge. The depth where the dose falls to
80 % of the maximum, **R80**, is the standard estimate of the mean range.

**4. Energy spread widens the peak.** Real accelerators deliver a small spread of energies.
More spread gives a lower, wider peak and a slower fall-off, but the range (R80) stays the same.

![Energy spread](../../images/energy_spread.png)

**5. One peak is too narrow for a tumour.** A single Bragg peak is only a few millimetres wide.
Adding peaks of many energies, each with the right weight, gives a flat dose plateau across the
target depth: the **spread-out Bragg peak** ([Tutorial 2](sobp.md)).

## Before you start

- phitskit installed (see [Installation](../../installation.md)).
- PHITS installed, if you want to run the simulations. phitskit finds it through the
  `PHITSPATH` environment variable or the usual locations (`C:/phits`, `~/phits`, ...).
- Without PHITS you can still follow both tutorials with the analytical model. Each tutorial
  shows where to switch.

The notebook
[`04_proton_bragg_peaks_and_SOBP`](https://github.com/rioAgustian/phitskit/blob/main/notebooks/04_proton_bragg_peaks_and_SOBP.ipynb)
contains all the code from these pages in one place.

*References: T. Bortfeld, Med. Phys. 24, 2024 (1997); ICRU Report 49 and NIST PSTAR (stopping
powers and ranges); PHITS `recommendation/ParticleTherapy`.*
