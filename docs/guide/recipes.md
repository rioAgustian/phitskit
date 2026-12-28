# Recipes and troubleshooting

Short, complete answers to common tasks and errors. The test suite runs the examples (except the
last one, which needs the output of real PHITS), so they match the present version. The recipes use a short run (`histories=200_000`)
to try things out; leave `histories` out for final numbers.

## Recipes

### Check the installation

```python
import phitskit as pk

print(pk.__version__)
pk.check_phits()                    # finds PHITS, or says what is missing
```

If PHITS is in another folder, set it before the first call:

```python
import os

os.environ.setdefault("PHITSPATH", "C:/phits")
```

### Load a phantom and find an organ

```python
ph = pk.load_ornl("AMALE")          # bundled; no ICRP files needed
print(ph)                           # size and coordinate range in cm
ph.find("brain")                    # IDs of the organs whose name matches
table = ph.organ_table()            # name, density, volume, mass and tissue group of each organ
```

`pk.load_mrcp("AM")` and `pk.load_voxel("AM")` load the ICRP phantoms from the PHITS folder. All
phantoms have the same methods. In every phantom +x is the phantom's left, +y its back and +z its
head, in cm.

### Draw a phantom

```python
ph.plot_orthogonal(point=(0, 0, 85))                # three cuts through one point
ph.plot_slice("z", 85, title=False)                 # one cut, without a title
ph.plot_projection("front", exclude_groups=["skin", "muscle", "adipose/RST"])
```

### Preview the beam before a run

No PHITS run is needed. Look at `clearance` (it must be positive) and `depth`.

```python
tumor = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
setup = pk.beam_setup("R-0223", ph, angle=60, tilt=20, tumor=tumor)
print(setup)
setup.plot()
```

### Find the beam angles that clear the body

This checks the geometry only, a few seconds per angle.

```python
free = []
for angle in range(0, 360, 60):
    s = pk.beam_setup("R-0223", ph, angle=angle, tilt=30, tumor=tumor, warn=False)
    if not s.collides:
        free.append((angle, round(s.clearance, 1), round(s.depth, 1)))
print(free)                         # (angle, clearance in cm, tumor depth in cm)
```

### Calculate the dose of a brain tumor (BNCT)

```python
beam = pk.load_dump("R-0223")       # or "kansai"; downloaded once
protocol = pk.bnct_protocol(blood_ppm=25, tumor_to_blood=3.5)
res = pk.simulate_bnct(beam, ph, angle=60, tilt=20, tumor=tumor, protocol=protocol,
                       histories=200_000)

minutes = res.prescription_time(20.0, protocol, "GTV", "D90")   # GTV D90 = 20 Gy-Eq
targets = res.target_table(protocol, minutes=minutes)           # GTV, CTV and PTV
organs = res.table(protocol, minutes=minutes)                   # mean dose of each organ
```

Running the same call again loads the finished run from `phitskit_runs/`. Use `rerun=True` to
calculate it again.

### Stop at the first organ limit instead

```python
t_max, organ = res.max_irradiation_time(protocol)               # minutes, limiting organ
check = res.tolerance_check(protocol, minutes=t_max)
print(res.tolerance_report(protocol, minutes=t_max))
```

### Draw the results

```python
res.plot_dvh(protocol, minutes=minutes)                         # GTV, CTV and PTV
res.plot_organ_dvh(protocol, minutes=minutes)                   # organs at risk
res.plot_organs(protocol, n=12, minutes=minutes)                # dose components of the organs
res.plot_map("weighted", protocol)                              # dose rate map
```

### Save tables, figures and a report

```python
ax = res.plot_dvh(protocol, minutes=minutes, title=False)
ax.figure.savefig("dvh.png", dpi=300, bbox_inches="tight")
organs.to_csv("organ_doses.csv")
res.report(protocol, path="report.md")                          # full dose report, Markdown
```

### Change the boron concentration, CBE or RBE

CBE and RBE only weight the result, so no new run is needed:

```python
other_cbe = pk.bnct_protocol(blood_ppm=25, tumor_to_blood=3.5, cbe_tumor=3.0)
res.target_table(other_cbe, minutes=minutes)
```

A new concentration changes the PHITS materials, so it needs a new run (the default,
`boron_method="explicit"`):

```python
high = pk.bnct_protocol(blood_ppm=40, tumor_to_blood=3.5)
res_high = pk.simulate_bnct(beam, ph, angle=60, tilt=20, tumor=tumor, protocol=high,
                            histories=200_000)
```

To scan many concentrations with one run, use `boron_method="scaled"`. It overestimates the boron
dose, more so at high concentrations: see [dosimetry](therapy/bnct/dosimetry.md#scaled-or-explicit-boron).

### Count the "other" dose

```python
res.include_other = True            # no new run; False leaves it out again (the default)
res.table(protocol, minutes=minutes)
res.include_other = False
```

### Compare the two beams

```python
pk.plot_dump_spectra("kansai", "R-0223")            # neutron spectra in one figure
```

### Simulate a beam shaping assembly

```python
bsa = pk.load_bsa("R-0223")         # or "kansai"
bsa.dimensions()                    # every dimension
result = pk.simulate_bsa(bsa, histories=200_000)
print(result.criteria())            # the five IAEA beam-quality criteria
result.plot_spectrum()
```

`"undetermined"` in the criteria means that the run counted nothing for that quantity: use more
histories.

### Change the design of the R-0223 BSA

```python
thinner = pk.r_0223_bsa(var_5=1.5)  # one design variable, in cm; see dimensions()
thinner.plot()
```

### Use a simple neutron beam without a BSA

```python
narrow = pk.neutron_beam(energy=1e-2, radius=5.0)   # 10 keV (energies are in MeV), 5 cm radius
simple = pk.simulate_bnct(narrow, ph, tilt=90, tumor=tumor, histories=200_000)
simple.per_source("brain", protocol)                # Gy per source neutron
```

### Run your own PHITS input and read a tally

```python
inp = pk.write_ornl_input("runs/my_run.inp", "AMALE", mode="dose",
                          source={"proj": "neutron", "e0": 1.0}, maxcas=10_000, maxbch=10)
pk.run_phits(inp)
```

Then read any tally file that PHITS wrote, for example `runs/my_run_reg.out`:

<!-- not tested: needs the output of real PHITS -->
```python
tally = pk.read_tdeposit_reg("runs/my_run_reg.out")   # {organ ID: (value, relative error)}
dose = pk.values_from_tally(tally, max_rel_err=0.2)   # drops organs with errors above 20 %
ph.plot_slice("y", 0, color_by="value", values=dose, log=True)
```

`pk.read_tally(path)` reads other tallies: `.tables` holds the 1D results and `.maps` the 2D ones.

## Troubleshooting

### PHITS root folder not found

`FileNotFoundError: PHITS root folder not found.` Pass `phits_path="C:/phits"`, or set the
`PHITSPATH` environment variable to the folder that contains `bin` and `sample`. Restart Jupyter
after changing it in Windows.

### Missing phantom files

`Missing MRCP files:` or `Missing voxel phantom files:` phitskit does not contain the ICRP phantoms.
It reads them from `sample/icrp` of your PHITS installation. Install the full PHITS package, or use
the bundled `pk.load_ornl("AMALE")`.

### Unknown phantom name

`Unknown ORNL phantom`: the names are `"NEWB"`, `"AGE01"`, `"AGE05"`, `"AGE10"`, `"AGE15"`,
`"AFEMALE"` and `"AMALE"`.

### The BSA cuts into the body

`bsa_collision_error: the BSA cuts ... cm into the body`. The assembly is wider than the beam and hits
the shoulder or the chest. Raise the beam with `tilt` (30 degrees clears the adult body for a brain tumor),
change `angle`, or increase `gap`. Preview it with `pk.beam_setup(...).plot()`.
`allow_collision=True` runs it anyway, but such a set-up is not possible in reality.

### The beam axis misses the phantom

`the beam axis misses the phantom`: the target lies outside the body. z = 0 is near the middle of
the body, not at the feet, in the ICRP phantoms, and each phantom has another range. Look at
`print(ph)`, or let `pk.tumor_sphere.at(ph, "brain", ...)` find the center.

### No organ matches the name

`no organ or tissue group matches`: names differ between phantoms. List them with
`ph.find("salivary")` or `ph.organ_table()`.

### boron_method='explicit' is not available

`boron_method='explicit' is not available for`: the ICRP 110 voxel phantoms support only
`boron_method="scaled"`. Those phantoms do not run on PHITS 3.370 yet either; use an MRCP or ORNL
phantom.

### This run has no tumor, or no organ dose mesh

`this run has no tumor`: pass `tumor=pk.tumor_sphere.at(...)` to `simulate_bnct`.
`this run has no organ dose mesh`: the run was made with `organ_mesh=None`, without the loaded phantom, or
with an old version. Repeat it with `rerun=True`.

### PHITS stopped, or a tally file is missing

`phits_run_error`, `tally file not found (did PHITS run and finish?)` or
`(PHITS stopped early?)`: the error shows the last lines of `phits.out`; the full file is in the run
folder (`res.folder`, or the folder named in the message). Check that PHITS itself runs, that the
disk is not full, and that the path is short: PHITS refuses a dump path longer than 200 characters.

### The download of a dump fails

`the download of ... is damaged (wrong checksum); try again`, or no internet: download the `.npz` file
from the [releases page](https://github.com/rioAgustian/phitskit/releases), put it in a folder and
pass `pk.load_dump("kansai", path="that/folder/file.npz")`.

### The progress bar does not move

Before the bar appears, phitskit writes the input and the beam dump, and says so. The bar then stays
at 0 % until the first batch ends. An MRCP phantom also takes a minute or more to load in PHITS. To
see the PHITS console, use `pk.run_phits(inp, quiet=False)`.

### A run is slow, or the computer is

The default uses all logical cores but two. Set `threads=4`, or the environment variable
`PHITSKIT_THREADS`, to leave more free. For a quick test use fewer `histories` or an ORNL phantom:
in the examples of the [dosimetry page](therapy/bnct/dosimetry.md) it ran about ten times faster than MRCP.

### The old result comes back

Finished runs are kept in `phitskit_runs/` and loaded again when the settings are the same. Pass
`rerun=True`, or `folder=` for another place.

### Large relative errors

Use more `histories`. Four times as many halve the error. With a dump, leave `histories` out to use
the whole dump. Tables show errors in %; arrays and `(value, rel_err)` pairs hold fractions.

### plot_3d needs plotly

`plot_3d needs plotly`: run `pip install "phitskit[interactive]"` and restart the kernel.

### UnicodeEncodeError in a script on Windows

Set `PYTHONIOENCODING=utf-8` before `python run.py > log.txt`. Jupyter is not affected.

### An old name gives a DeprecationWarning, or is not found

Names are in snake_case since 0.16 (`pk.tumor_sphere`); the older CamelCase names still work. British
spellings (`centre=`, `TumourSphere`) work with a warning. Upgrade with `pip install -U phitskit`.
