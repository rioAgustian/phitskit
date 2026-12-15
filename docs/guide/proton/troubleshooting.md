# Troubleshooting

Common problems with proton simulations, and how to fix them.

## PHITS does not start

**`FileNotFoundError: PHITS root folder not found`**
:   phitskit cannot find PHITS. Pass the folder explicitly, `pk.run_phits(inp, phits_path="C:/phits")`,
    or set the `PHITSPATH` environment variable to the PHITS folder (the one that contains
    `bin` and `sample`).

**The run stops and waits for a key press (Windows)**
:   `pk.run_phits` uses PHITS's no-pause script when it exists. If you run inputs yourself with
    `phits.bat`, PHITS may wait for a key at the end; press a key, or use `run_all.bat`, which
    answers the prompt for you.

**Nothing happens, or no output files appear**
:   Open `phits.out` in the run folder. PHITS reports input errors there, with the line that
    caused them. `pk.run_phits(inp, quiet=False)` also prints the PHITS messages.

## The Bragg peak looks wrong

**Warning: "the Bragg peak will not fit in the phantom"**
:   The range of the beam is within 1 cm of the back face. Use a deeper phantom, for example
    `pk.WaterPhantom(size=(30, 30, 40))`.

**The curve is noisy**
:   Too few histories. Look at the relative error (`err` from `read_depth_dose`); near the peak
    it should be about 1 % or less. Increase `maxcas` or `maxbch`. For measurements, use
    `bragg_metrics(z, dose, smooth=3)`.

**The peak is much too sharp, or too high**
:   Energy straggling is off. Inputs written by phitskit set `nedisp = 1`; check it if you edited
    the input or wrote your own.

**The peak is lower and wider than expected**
:   Check `energy_spread`: 0.01 means 1 % (1 sigma), not 0.01 %. A larger spread lowers and
    widens the peak.

**R80 differs from `csda_range_water` by a few millimetres**
:   Some difference is normal. R80 estimates the mean range, which is slightly shorter than the
    CSDA range. The stopping powers also depend on the mean excitation energy of water: PHITS
    and phitskit use 75 eV, ICRU Report 90 recommends 78 eV, and the two give ranges a few tenths
    of a percent apart. A difference of a centimetre or more points to a real problem, such as
    the wrong energy or density.

**The dose in a narrow tally is much lower than in the default tally**
:   Expected. The default tally is as wide as the phantom (integral depth dose); a narrow
    `tally_radius` misses the protons scattered away from the axis. Normalise the curves before
    comparing their shapes.

## Reading results

**`ValueError: no 1D table found (is axis = z?)`**
:   The file is not a depth-dose tally. `read_depth_dose` reads `<stem>_idd.out`; use
    `read_tally` for the r-z map (`<stem>_rz.out`).

**`FileNotFoundError: no *_idd.out files under ...` from `BraggLibrary.from_phits`**
:   The runs have not finished, or the folder is wrong. Point it at the folder that contains the
    energy subfolders (the one passed to `write_bragg_library`).

**`from_phits` gives an error about shapes, or wrong energies**
:   All library runs must use the same phantom and the same `dz`, so that their curves share one
    depth grid. Keep each `.inp` next to its `_idd.out`: the energy is read from the input.

## SOBP

**The plateau is not flat with a PHITS library**
:   Monte Carlo noise in the single-energy curves passes into the weights. Use more histories in
    the library runs. `design_sobp(..., margin=0.2)` ignores the noisy target edges.

**The distal edge of the target gets too little dose**
:   Keep the default energies from `sobp_energies`: the deepest layer reaches past the target on
    purpose. If you choose energies yourself, add one whose range is about 1.5 straggling sigmas
    beyond the distal edge.

**`ValueError: no pristine peak has its range near the requested plateau`**
:   None of the library energies reach the target. Make the library with
    `pk.sobp_energies(proximal, distal)`.

**Too much dose beyond the target**
:   Use `design_sobp(..., distal_weight=0.5)` to penalise dose beyond the distal edge.

## Other particles

**Ranges or warnings are wrong for alpha or carbon beams**
:   `csda_range_water`, the range warning, the analytical model and `sobp_energies` are for
    protons. For ions, find the ranges from PHITS runs.

Still stuck? Open an issue on [GitHub](https://github.com/rioAgustian/phitskit/issues) with the
input file and `phits.out`.
