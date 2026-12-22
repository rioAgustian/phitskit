# Troubleshooting

Common problems with proton simulations, and how to fix them.

## PHITS is not found

**`pk.check_phits()` says "PHITS root folder not found"**, or `simulate_water` warns that it uses
the analytical model
:   phitskit cannot find PHITS. Set the `PHITSPATH` environment variable to the PHITS folder (the
    one that contains `bin`), or pass it in each call: `pk.simulate_water(beam, phits_path="C:/phits")`.
    To set it for one Python session:

    ```python
    import os
    os.environ["PHITSPATH"] = "C:/phits"
    ```

**The results say `source: analytical model` but I wanted PHITS**
:   With the default `backend="auto"`, phitskit falls back to the model when it cannot find
    PHITS. Use `backend="phits"` to get an error instead of the fallback.

## PHITS runs, but something goes wrong

**`phits_run_error: ... tally file not found`**
:   PHITS stopped before writing its results, usually because of an input error. The error
    message ends with the last lines of `phits.out`, where PHITS explains the problem. The full
    log is in the run folder (`res.folder / "phits.out"`). If you edited the input by hand, check
    your change.

**The run takes too long**
:   Use fewer histories for tests (`histories=20_000`). `timeout=600` stops PHITS after
    10 minutes. Once a run has finished, calling it again with the same settings loads the result
    instantly.

**I changed nothing, but PHITS runs again**
:   Something in the settings changed: the run folder name ends with a code made from the
    complete input. Every option (`histories`, `dz`, `lateral`, `let`, the beam and the phantom)
    is part of it. Use exactly the same call to load a previous run.

**I want to run PHITS again with the same settings**
:   Use `rerun=True`, or delete the run folder.

**The run stops and waits for a key press (Windows)**
:   phitskit uses PHITS's no-pause script when it exists. If your PHITS version does not have
    it, PHITS may wait for a key at the end of each run; press a key in the PHITS window, or
    update PHITS.

## The Bragg peak looks wrong

**Warning: "the Bragg peak will not fit in the phantom"**
:   The range of the beam is within 1 cm of the back face. Use a deeper phantom, for example
    `pk.water_phantom(size=(30, 30, 40))`.

**The curve is noisy**
:   Too few histories. Look at `res.peak_error`: near the peak it should be about 1 % or less.
    Increase `histories`.

**The peak is lower and wider than expected**
:   Check `energy_spread`: 0.01 means 1 % (1 sigma), not 0.01 %. A larger spread lowers and
    widens the peak.

**R80 differs from `csda_range_water` by a few millimeters**
:   Some difference is normal. R80 estimates the mean range, which is slightly shorter than the
    CSDA range. The stopping powers also depend on the mean excitation energy of water: PHITS
    and phitskit use 75 eV, ICRU Report 90 recommends 78 eV, and the two give ranges a few tenths
    of a percent apart. A difference of a centimeter or more points to a real problem, such as
    the wrong energy or density.

**The dose with a narrow tally is much lower than with the default tally**
:   Expected. The default tally is as wide as the phantom (integral depth dose); a narrow
    `tally_radius` misses the protons scattered away from the axis. Compare
    `res.relative_dose` to compare shapes.

## Reading results

**`ValueError: no 1D table found`**
:   The file is empty or incomplete (PHITS stopped early), or it is not a depth-dose tally
    (`axis = z`). Use `pk.read_tally` for other tallies.

**`ValueError: cannot orient as ...` from `tally_map.oriented`**
:   The map's axes are not the ones you asked for. Check `m.xlabel` and `m.ylabel`.

**`plot_lateral` or `plot_let` says there is no data**
:   Run with `lateral=True` or `let=True`. These need PHITS; the analytical model gives the depth
    dose only.

## SOBP

**The plateau is not flat with a PHITS library**
:   Monte Carlo noise in the single-energy curves passes into the weights. Use more
    `library_histories`. `simulate_sobp(..., margin=0.2)` ignores the noisy target edges.

**The distal edge of the target gets too little dose**
:   Keep the default energies from `sobp_energies`: the deepest layer reaches past the target on
    purpose. If you choose energies yourself, add one whose range is about 1.5 straggling sigmas
    beyond the distal edge.

**`ValueError: no pristine peak has its range near the requested plateau`**
:   None of the library energies reach the target. Make the library with
    `pk.sobp_energies(proximal, distal)`.

**Too much dose beyond the target**
:   Use `distal_weight=0.5` to penalize dose beyond the distal edge.

## Other particles

**Ranges or warnings are wrong for alpha or carbon beams**
:   `csda_range_water`, the range warning, the analytical model and `sobp_energies` are for
    protons. For ions, use the ranges from PHITS (`res.metrics.r80`).

Still stuck? Open an issue on [GitHub](https://github.com/rioAgustian/phitskit/issues) with the
run folder's `run.inp` and `phits.out`.
