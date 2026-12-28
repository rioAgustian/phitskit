# BNCT dosimetry in phantoms

`pk.simulate_bnct` puts the beam of either BSA (Kansai or R-0223) on
any phitskit phantom and scores the mean absorbed dose of every organ, split into the BNCT dose
components. A spherical tumor with adjustable center, GTV size and CTV and PTV margins adds
target doses and dose-volume histograms. RBE and CBE weighting is applied afterwards. By default
the transport has the real 10B concentrations of `protocol`; with `boron_method="scaled"` one
PHITS run serves any concentration, at the cost of an overestimated dose (see
[scaled or explicit boron](#scaled-or-explicit-boron)). The example tables on this page come from
scaled runs.

The beam is best given as a ready-made dump of the BSA, `pk.load_dump("kansai")` or
`pk.load_dump("R-0223")`: see [dump sources and neutron spectra](dumps.md) for the
files, their neutron spectra and their statistical errors. The [example below](#example-brain-tumor-in-the-ornl-adult-male)
was run with PHITS 3.370.

!!! warning "Check before clinical-style use"
    The inputs follow the PHITS BNCT recommendation (2025) and have been run with PHITS in the
    ORNL phantom. The BSA models carry their own assumptions, and the numbers here have not been
    compared with published patient doses.

## Choices

| | Options |
|---|---|
| Phantom | MRCP (ICRP 145) `pk.load_mrcp("AM" / "AF")`, ICRP 110 voxel `pk.load_voxel("AM" / "AF")`, ORNL stylized `pk.load_ornl("NEWB" ... "AMALE")` |
| BSA | `pk.load_bsa("kansai")`, `pk.load_bsa("R-0223")`, or a dump of either |
| Tumor | `pk.tumor_sphere(center, gtv_radius, ctv_margin, ptv_margin)`, or `tumor_sphere.at(phantom, "brain", ...)` |
| Protocol | `pk.bnct_protocol(...)`: boron, ratios, CBE and RBE (all adjustable) |

## In one call

```python
import phitskit as pk

ph = pk.load_mrcp("AF")                  # or pk.load_voxel("AM"), pk.load_ornl("AFEMALE") ...
beam = pk.load_dump("R-0223")   # or "kansai"; downloaded once, then cached

tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
res = pk.simulate_bnct(beam, ph, direction="-z", tumor=tum)  # from the top of the head, 2 cm gap

proto = pk.bnct_protocol()                 # 25 ppm blood, tumor/blood 3.5, CBE/RBE defaults
res.target_table(proto)                   # GTV, CTV, PTV: mean, min, max, D98 ... D2
t = res.prescription_time(20.0, proto, "GTV", "D90")   # minutes for GTV D90 = 20 Gy-Eq
res.table(proto, minutes=t)               # organ doses for that irradiation
res.plot_dvh(proto, minutes=t)
res.plot_map("weighted", proto, tumor=True)          # GTV/CTV/PTV outlined
```

`tumor_sphere.at` works in every phantom. Add `offset=(x, y, z)` in cm to move the tumor away from
the center of the organ: +x is the phantom's left, +y its back and +z its head. To give the
`center` yourself, look up the coordinate range first with `print(ph)`: it differs between
phantoms, and z = 0 is near the middle of the body, not at the feet. If the beam axis misses the
body, the error message shows the target point and this range.

A lateral beam at the brain (`direction="+x"` or `"-x"`) is refused in the adult phantoms, because
the BSA would cut into the shoulder. Raise the beam instead, for example `angle=270, tilt=30`
(from the phantom's right) or `angle=90, tilt=30` (from its left), and
[preview the set-up](#preview-the-beam-set-up).

Without a tumor, give the beam port `position` (for example from `pk.aim_beam(ph, "brain",
"-z", gap=2.0)`). `pk.simulate_bnct_mrcp(beam, "AM", ...)` does the same for an MRCP phantom
without loading its mesh.

### Run length and CPU threads

```python
res = pk.simulate_bnct(beam, ph, direction="-z", tumor=tum, histories=500_000, threads=8)
```

- `histories`: with a dump, the whole dump is run by default (`beam.histories` source protons,
  9 million for `"R-0223"`). A smaller number runs only the particles of the first
  `histories` protons, in whole batches (fewer than one batch is taken exactly), for quick
  tests. The doses stay correctly scaled, since they are per source proton; only the statistical
  errors grow. With a spectrum beam, `histories` is the number of source neutrons and photons
  (default 1,000,000). Short runs are split into at least 10 batches where possible, so the
  progress bar advances during the run.
- `threads`: OpenMP threads of PHITS (`$OMP`). The default is every logical core but two
  (`pk.default_threads()`, at least 1), so the computer stays usable during a run. 0 uses every
  core and 1 is a single thread. The `PHITSKIT_THREADS` environment variable changes the default
  for every run (e.g. `PHITSKIT_THREADS=4` on a shared office computer). It does not change the settings, so a finished run is reused whatever `threads` is.
  `pk.simulate_dump` and `pk.simulate_bsa` take
  `threads` too.
- `reproducible`: with a dump on several threads, PHITS by default hands every thread its
  histories from one copy of the dump in memory (`idmpomp = 0`), and the threads mostly wait.
  phitskit therefore sets `idmpomp = 1` (`reproducible=False`, the default) when `threads` is not
  1. Repeated runs then differ within their statistical errors. `reproducible=True` gives the
  same numbers whatever the thread count, but extra threads then gain little.

### Speed

Measured with PHITS 3.370 on a 14-core laptop (ORNL adult male, R-0223 dump,
angle 60, tilt 20, brain tumor, 500,000 source protons):

| Settings | PHITS time | Results |
|---|---|---|
| `threads=1` | 126 s | reference |
| `threads=0, reproducible=True` | 95 s | identical to `threads=1` |
| `threads=8` | 31 s | same within statistical errors |
| `threads=0` | 22 s | same within statistical errors |
| `threads=1, outfield_keep=0.1` | 41 s | means within ~1 %, errors twice as large, tumor DVH noisy |
| `threads=1, outfield_keep=0.1, outfield_radius=20` | 69 s | tumor means within ~3 %, D98 still noisier |

- All cores but two is the default; `threads=0` takes every core.
- `outfield_keep` (with `outfield_radius`) plays Russian roulette with the dump particles that
  leave the BSA face outside the aperture: 96 % of the `"R-0223"` particles. The
  expected doses do not change, but their errors grow, and the tumor DVH (D98, D2) needs the
  particles just outside the aperture. Use it for quick scans of organ means, not for final DVHs.
- A dump is written once into `phitskit_runs/_dumps/` and shared by every run that uses it.
- The dose map and tumor tallies cost about 10 % of the run time.

## The tumor: GTV, CTV and PTV

| Volume | Radius | Meaning |
|---|---|---|
| GTV | `gtv_radius` | gross tumor volume |
| CTV | `gtv_radius + ctv_margin` | GTV plus microscopic spread |
| PTV | `gtv_radius + ctv_margin + ptv_margin` | CTV plus set-up and motion margin |

Defaults: GTV radius 1.5 cm, CTV margin 0.5 cm and PTV margin 0.3 cm. Every value can be set:

```python
tum = pk.tumor_sphere((0.0, 0.0, 78.0), gtv_radius=2.5, ctv_margin=1.0, ptv_margin=0.5)
tum = pk.tumor_sphere.at(ph, "thyroid", gtv_radius=1.5, offset=(0.0, 0.5, 0.0))
tum.radii, tum.volumes                  # cm and cm3
```

The sphere is a scoring volume, as on a planning CT: the phantom's tissues stay as they are, and
PHITS scores a fine dose mesh (0.25 cm bins by default, `tumor_resolution`) around the PTV.
Each bin counts by the part of it inside each volume. The tumor boron concentration
(`tumor_to_blood x blood_ppm`) and `cbe_tumor` apply to the GTV, CTV and PTV. Mesh bins
outside the body are left out, and `target_table` reports the part of each volume that lies in
the body (`in_body`), so keep the PTV inside the body.

## Head, neck and brain examples

```python
import phitskit as pk

ph = pk.load_mrcp("AM")                           # any phantom
bsa = pk.load_dump("kansai")                      # either BSA
proto = pk.bnct_protocol()

# Brain tumor, from the right, raised 30 degrees to clear the shoulder
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
brain = pk.simulate_bnct(bsa, ph, angle=270, tilt=30, tumor=tum)
t = brain.prescription_time(20.0, proto, "GTV", "D90")
brain.table(proto, minutes=t).head(10)              # check the skin and normal brain doses
brain.plot_organs(proto, organs=["brain", "skin", "eye", "lens", "spinal_cord"], minutes=t)

# Head and neck (salivary gland tumor), from behind and above to clear the shoulder
tum = pk.tumor_sphere.at(ph, "salivary_glands_left", gtv_radius=1.5, ctv_margin=0.5, ptv_margin=0.3)
hn = pk.simulate_bnct(bsa, ph, angle=180, tilt=60, tumor=tum)
t = min(hn.prescription_time(20.0, proto, "GTV", "D90"),
        hn.treatment_time(limit=12.0, organ="mucosa", protocol=proto))   # mucosa constraint
hn.target_table(proto, minutes=t)
hn.plot_dvh(proto, minutes=t)
```

Organ names are those of each phantom in the phitskit naming convention; `ph.find("salivary")`
lists matching organs. Mean organ doses understate peak doses, so check small organs (lens,
mucosa) and the dose map as well.

## Example: brain tumor in the ORNL adult male

Both BSAs, the whole dump of each, a brain tumor with the default protocol. The beam comes from
above the side of the head (`angle=60, tilt=20`, 0.9 cm between the BSA and the skin); a lateral
beam (`direction="+x"`) is refused because the BSA would cut into the shoulder (see
[the collision check](#preview-the-beam-set-up)). The irradiation time is set so that 90 % of
the GTV gets 20 Gy-Eq (GTV D90), at 1 mA. The Kansai beam is the calibrated one of phitskit
0.14.1 (see [Kansai: calibrated beam](kansai.md#calibrated-beam)).

```python
import phitskit as pk

ph = pk.load_ornl("AMALE")
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
proto = pk.bnct_protocol()
for name in ("kansai", "R-0223"):
    res = pk.simulate_bnct(pk.load_dump(name), ph, angle=60, tilt=20, tumor=tum,
                           boron_method="scaled")
    t = res.prescription_time(20.0, proto, "GTV", "D90")
    print(name, t, res.target_table(proto, minutes=t))
```

| | Kansai | R-0223 |
|---|---|---|
| Time for GTV D90 = 20 Gy-Eq at 1 mA | 83.0 min | 35.0 min |
| GTV mean / D98 | 29.5 / 16.5 Gy-Eq | 27.4 / 17.8 Gy-Eq |
| PTV mean / D98 | 29.6 / 11.4 Gy-Eq | 28.2 / 13.2 Gy-Eq |
| GTV boron / hydrogen / photon dose | 7.0 / 0.09 / 2.0 Gy | 6.6 / 0.08 / 1.5 Gy |
| Normal brain, mean | 5.1 Gy-Eq | 4.8 Gy-Eq |
| Skin, mean | 0.8 Gy-Eq | 1.0 Gy-Eq |
| Facial skeleton, mean | 6.7 Gy-Eq | 6.9 Gy-Eq |
| Right lung, mean | 0.5 Gy-Eq | 0.6 Gy-Eq |
| PHITS time (18 threads) | 5 min | 8 min |

The statistical errors of these values are below 1 %. With the calibrated Kansai beam the two
BSAs give similar doses for the same tumor dose, and the R-0223 beam is more than
twice as fast. The Kansai time follows from its thermal flux, calibrated to the measurement in
water at 1 mA. (With the uncalibrated Kansai model of phitskit 0.13 and earlier, the Kansai beam
looked faster and gave the normal brain twice the dose; both came from its excess fast neutrons
and thermal flux.)

![Weighted dose rate through the beam axis, as if tumor were at every point](../../../images/bnct_map_ornl_r_0223.png)

![Dose-volume histograms of the GTV, CTV and PTV](../../../images/bnct_dvh_ornl_r_0223.png)

![Weighted dose of the organs with the highest dose](../../../images/bnct_organ_doses_ornl_r_0223.png)

Things to know when reading these results:

- Organs outside the head (clavicles, thymus, lungs) still get up to a few Gy-Eq with the
  R-0223 beam. The dump holds everything that leaves the exit face of the BSA,
  including what leaks around the port. See
  [leakage around the port](dumps.md#dose-in-a-patient-phantom).
- The facial skeleton and skull doses are less reliable: in this phantom the volumes PHITS uses
  for them differ from the geometry by up to 60 % (`ph.volume_check()`), and the organ dose is
  energy divided by that volume.
- Mean organ doses hide peaks. Use the dose map, and the DVH for the tumor.

## Example: brain tumor in the MRCP adult male

The same tumor, protocol, beam angle and prescription in the ICRP 145 mesh phantom MRCP-AM,
with the whole dump of each BSA (0.4 cm between the BSA and the skin).

```python
ph = pk.load_mrcp("AM")
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
for name in ("kansai", "R-0223"):
    res = pk.simulate_bnct(pk.load_dump(name), ph, angle=60, tilt=20, tumor=tum,
                           boron_method="scaled")
    t = res.prescription_time(20.0, proto, "GTV", "D90")
    print(name, t, res.target_table(proto, minutes=t))
```

| | Kansai | R-0223 |
|---|---|---|
| Time for GTV D90 = 20 Gy-Eq at 1 mA | 73.8 min | 35.1 min |
| GTV mean / D98 | 31.6 / 16.5 Gy-Eq | 29.6 / 17.3 Gy-Eq |
| PTV mean / D98 | 32.5 / 10.2 Gy-Eq | 31.3 / 11.9 Gy-Eq |
| GTV boron / hydrogen / photon dose | 7.5 / 0.09 / 2.1 Gy | 7.1 / 0.07 / 1.8 Gy |
| Normal brain, mean | 5.5 Gy-Eq | 5.6 Gy-Eq |
| Scalp (skin of the head), mean | 3.6 Gy-Eq | 4.8 Gy-Eq |
| Left eye lens (sensitive part), mean | 5.0 Gy-Eq | 6.2 Gy-Eq |
| Oral mucosa (mouth floor), mean | 7.3 Gy-Eq | 13.3 Gy-Eq |
| PHITS time (18 threads) | 49 min | 79 min |

The statistical errors are below 1 % for the targets and the brain, and up to 5 % for the small
eye structures. As in the ORNL phantom, the two beams give similar brain doses. The detailed
phantom shows organs the ORNL phantom does not have: the oral mucosa and the eye are among the
highest normal-tissue doses, and the oral mucosa gets about twice as much with the
R-0223 beam (its boron dose). Check these organs with `res.tolerance_check(proto)`.

![Weighted dose rate in the MRCP-AM head, through the beam axis](../../../images/bnct_map_mrcp_r_0223.png)

![Dose-volume histograms of the GTV, CTV and PTV in MRCP-AM](../../../images/bnct_dvh_mrcp_r_0223.png)

![Weighted dose of the organs with the highest dose in MRCP-AM](../../../images/bnct_organ_doses_mrcp_r_0223.png)

PHITS loads the MRCP mesh in about a minute (phitskit 0.10.7 and later). The ICRP 110 voxel
phantoms do not run on PHITS 3.370 yet.

## Weight windows

`pk.simulate_bnct` runs without variance reduction. The automatic `[T-WWG]` weight windows of
`pk.simulate_dump` (tissue cylinder only) halve the error of the fast-neutron dose at depth but
make the boron and photon doses noisier: see the
[measured errors](dumps.md#weight-windows-in-the-phantom-optional).

## The beam

| `beam=` | What is used | When |
|---|---|---|
| a dump (`pk.load_dump("kansai")`, any `pk.beam_dump`, or a saved `.npz`; see [dump sources](dumps.md)) | every neutron and photon leaving the BSA, restarted with `s-type = 17` | the accurate option; tallies are per source proton |
| a `bsa_result` (from `pk.simulate_bsa`) | the port neutron and photon spectra as a parallel disc beam of the aperture radius | set-up, relative comparisons |
| a BSA model (`pk.load_bsa(...)`) | `pk.simulate_bsa` first (cached), then its spectra as above | same as the row above |
| `pk.neutron_beam(energy=..., radius=...)` or `pk.neutron_beam(spectrum=(edges, weights), radius=...)` | an idealized parallel disc of monoenergetic neutrons or of a given spectrum, no BSA | benchmarks against published studies; tallies are per source neutron |

Any object with a `source(path, position=, direction=)` method that writes the PHITS dump files
and returns the `[Source]` lines works as a dump, so dumps made on another computer plug in
directly. Both BSAs work the same way. The parallel beam ignores the beam divergence (`J/phi` is about 0.7 to 0.8, not 1)
and neutrons scattered back by the collimator, so it overestimates the dose at depth.

Benchmark papers often irradiate a head with an idealized beam and tabulate doses per source
neutron. `pk.neutron_beam` reproduces such a beam, and `res.per_source(organ, protocol)` gives the
components in the same unit:

```python
beam = pk.neutron_beam(energy=1e-2, radius=10.5)        # 10 keV neutrons, 21 cm disc
res = pk.simulate_bnct(beam, pk.load_ornl("AMALE"), tumor=tumor, tilt=90)
res.per_source("brain", pk.bnct_protocol(blood_ppm=15))  # Gy per source neutron
```

`intensity=` (neutrons per second, default 1e9) only sets the rates of `res.table()`; runs that
differ only in intensity are the same cached run. The repository's
`validation/brain_bnct/campaign.py` uses it to reproduce published brain BNCT studies.

`position` is the center of the beam port in phantom coordinates and `direction` the beam
direction (`"+x"` ... `"-z"`, or a vector), or use `angle` and `tilt` ([beam angle](#beam-angle)). `pk.aim_beam` finds a position so that the beam axis
passes through an organ (its volume-weighted centroid) or a point, with an air gap to the skin.
The phantom is in vacuum, as in the PHITS phantom samples.

## Beam angle

Instead of `direction`, give the beam `angle` (and, for a non-coplanar beam, `tilt`) in degrees.
Every phitskit phantom uses the ICRP axes: +x towards the phantom's left, +y towards its back
and +z towards the head.

| `angle=` | The beam comes from | It travels along |
|---|---|---|
| 0 | the front (anterior) | +y |
| 90 | the phantom's left | -x |
| 180 | the back (posterior) | -y |
| 270 | the phantom's right | +x |

Any value in between works (30, 135, -45 ...), like a gantry angle. `tilt` raises the beam
source towards the head, out of the axial plane: 0 keeps it in the axial plane, 90 is a vertex
beam from above the head (traveling along -z), negative values come from below.

```python
import phitskit as pk

ph = pk.load_mrcp("AM")
bsa = pk.load_dump("R-0223")
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)
proto = pk.bnct_protocol()

res = pk.simulate_bnct(bsa, ph, angle=60, tilt=30, tumor=tum)   # front-left, raised 30 degrees
res = pk.simulate_bnct(bsa, ph, angle=90, tilt=30, tumor=tum)   # left, raised 30 degrees

# Scan the beam angle as a variable: the port is aimed at the tumor every time. At tilt=0 most
# angles are refused for a brain tumor (the BSA hits the shoulder); tilt=30 clears the body
import pandas as pd

rows = []
for angle in range(0, 360, 30):
    r = pk.simulate_bnct(bsa, ph, angle=angle, tilt=30, tumor=tum)
    t = r.prescription_time(20.0, proto, "GTV", "D90")          # minutes for GTV D90 = 20 Gy-Eq
    rows.append({"angle": angle, "minutes": t,
                 "skin_GyEq": r.weighted_rate("skin", proto) * t,
                 "brain_GyEq": r.weighted_rate("brain", proto) * t})
scan = pd.DataFrame(rows)                 # pick the angle with the lowest skin or brain dose
```

`pk.beam_direction(angle, tilt)` gives the unit vector, for `direction=` anywhere a direction is
taken (for example `pk.aim_beam` or `dump.source`), and `pk.beam_angles(direction)` turns a
direction back into `(angle, tilt)`. `res.angle` and `res.tilt` keep the angles of a run, and
each angle is a separate, cached run. For coplanar beams (`tilt=0`) the dose map
(`map_plane="auto"`) is the axial plane through the beam axis, so the maps of an angle scan can
be compared side by side; give `map_plane=` to choose another plane.

To see where a beam goes before running it, use the [set-up preview](#preview-the-beam-set-up).

## Preview the beam set-up

Before an irradiation, check where the beam will go. `pk.beam_setup` takes the same beam,
phantom and aiming arguments as `simulate_bnct`, places the port the same way, and runs no
PHITS:

```python
import phitskit as pk

ph = pk.load_ornl("AMALE")                     # any phantom
tum = pk.tumor_sphere.at(ph, "brain", gtv_radius=2.0, ctv_margin=1.0, ptv_margin=0.5)

setup = pk.beam_setup("R-0223", ph, angle=60, tilt=20, tumor=tum)
print(setup)
setup.plot()                                   # axial cut through the tumor, front and side views
setup.plot_3d().show()                         # interactive 3D

# Happy with it? Run the same set-up
res = pk.simulate_bnct(pk.load_dump("R-0223"), ph, angle=60, tilt=20, tumor=tum)
```

```text
beam_setup_result: angle 60 deg, tilt 20 deg (direction -0.814, 0.470, -0.342)
  beam port center (8.6, -4.9, 95.0) cm, beam radius 5 cm
  target (0.0, 0.0, 91.4) cm, 10.5 cm from the port, 8.5 cm below the skin
  BSA R-0223, phitskit model (envelope r = 66.638 cm): clear of the body by 0.9 cm
```

![Beam set-up preview: axial cut, front and side views](../../../images/beam_setup_preview.png)

The beam (red band, dashed axis, arrow), the beam port (red ring) and the GTV, CTV and PTV
are drawn over the phantom. The BSA (gray, dash-dot outline) is drawn where the plane through
the target, parallel to each view, crosses its envelope cylinder; a set-up where it cuts into
the body gets a red "BSA cuts ... cm into the body" label. `beam` can be the BSA name,
a dump, a BSA model or a `bsa_result`; it sets the beam radius and the BSA drawn.

| Option | Meaning |
|---|---|
| `views=` | any of `"axial"`, `"coronal"`, `"sagittal"` (cuts through the target), `"front"`, `"back"`, `"left"`, `"right"` and `"side"` (the side the beam comes from); default `("axial", "front", "side")` |
| `window=` | half-width in cm of the region around the target (default 35); `None` shows the whole phantom and BSA |
| `show_bsa=` | draw the BSA envelope (default `True`) |
| `exclude_groups=` ... | tissue selection, as in `plot_slice` and `plot_projection` |

![Whole phantom and BSA](../../../images/beam_setup_whole.png)

Scanning angles is quick, because nothing is simulated:

```python
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 4, figsize=(17, 4.8))
for ax, angle in zip(axes, (0, 90, 135, 270)):
    pk.beam_setup("R-0223", ph, angle=angle, tumor=tum).plot(
        views="axial", axes=[ax], legend=False)
```

![Axial previews of four beam angles](../../../images/beam_setup_angles.png)

`setup.plot_3d()` shows the body see-through (`opacity=0.3`), the tumor volumes, the beam and
the real BSA layers mounted at the port, with a cut-away (`cutaway=90` degrees) to show them.
Drag to rotate, scroll to zoom, click a legend entry to hide it. It needs
`pip install "phitskit[interactive]"`.

![Interactive 3D beam set-up](../../../images/beam_setup_3d.png)

What the preview reports:

| Attribute | Meaning |
|---|---|
| `setup.position`, `setup.direction` | beam port center and beam direction, as `simulate_bnct` will use them (`setup.simulate_kwargs()`) |
| `setup.angle`, `setup.tilt` | the direction in degrees |
| `setup.depth` | depth of the target below the skin along the beam axis [cm] |
| `setup.clearance` | smallest gap [cm] between the BSA envelope cylinder and the body; negative (`setup.collides`) when the BSA would cut into the body |
| `setup.port_in_body` | the port center is inside the body (`simulate_bnct` refuses this) |

The clearance uses the outer cylinder of the phitskit BSA model, with its flat front face at
the beam port. A real treatment cannot put the assembly into the patient. When the clearance
is negative (lateral head beams often hit the shoulder), change the angle or tilt, or increase
`gap`. A larger gap also changes the beam that reaches the tumor.

`beam_setup` warns (`pk.beam_setup_warning`) about such a set-up, and `simulate_bnct` refuses it
with `pk.bsa_collision_error` before PHITS starts. Pass `allow_collision=True` to run it anyway,
for example to study a beam that a collimator extension would deliver. The check works the same
in every phantom: all tetrahedron vertices of an MRCP (`pk.beam_setup(bsa, "AM", ...)` loads
it), all voxel corners of an ICRP 110 phantom and the voxelized ORNL body. It needs the loaded
phantom, so `simulate_bnct_mrcp` without `phantom=` skips it.

## Dose components

PHITS `[T-Deposit]` with the `mother` parameter and the kerma approximation (`negs = -1`):

| Component | Scored as | Default weighting |
|---|---|---|
| `boron` | neutron kerma of B: 10B(n,α)7Li, per ppm of 10B | CBE x concentration |
| `nitrogen` | neutron kerma of N: 14N(n,p)14C | `rbe_nitrogen` = 3.2 |
| `hydrogen` | neutron kerma of H: recoil protons | `rbe_hydrogen` = 3.2 |
| `photon` | photon kerma: beam photons and capture gamma rays | `rbe_photon` = 1.0 |
| `other` (optional) | neutron kerma of all other nuclei (O, C, P, Ca ...) | not counted; `rbe_hydrogen` with `include_other=True` |

In the MRCP, `skin_head_sensitive(50-100)` is the radiosensitive skin layer 50 to 100 µm below the
surface, where the basal cells are (ICRP 145); `skin_head_insensitive` is the rest of the head skin.

### The "other" dose

`other` is the neutron dose left after boron, nitrogen and hydrogen, mostly recoils of oxygen and
carbon hit by fast neutrons. It is not photon dose and not an error term. It is nearly negligible,
so the doses, tables and figures leave it out by default. To count it:

```python
res = pk.simulate_bnct(beam, ph, direction="-z", tumor=tum, include_other=True)
res.include_other = True      # or on a finished result; False leaves it out again
```

PHITS scores it in every run, so neither way needs a new run. `res.to_dataframe()` and
`res.map("other")` show it whatever the option.

What leaving it out changes, in finished runs of the brain-tumor validation (PHITS, whole dumps,
40 to 150 ppm 10B in the tumor):

| Beam | Phantom | Mean GTV dose | Mean brain dose |
|---|---|---|---|
| Kansai (calibrated), V2 and V3 | ORNL adult male, MRCP-AM | 0.1 to 0.4 % lower | 0.9 to 2.3 % lower |
| R-0223, V3 posterior beam | ORNL adult male | 0.1 to 0.3 % lower | 1.0 to 1.4 % lower |

In the R-0223 run the skin maximum is 0.5 % lower and the brain maximum 1.2 to 2.3 % lower. The share
grows with the fast-neutron part of the beam and falls with the boron concentration, so count it
for a beam with many fast neutrons or for a comparison with a study that includes it.

### Scaled or explicit boron

`simulate_bnct` can treat the boron in two ways:

| `boron_method` | 10B in the PHITS materials | One run serves |
|---|---|---|
| `"scaled"` | 1 ppm in every tissue (`boron_ref_ppm`); the boron dose is multiplied by the concentrations of the protocol afterwards | every concentration, ratio, CBE and RBE |
| `"explicit"` (default) | the concentration of `protocol` in every organ, and the tumor concentration in the GTV, which becomes a region of its own | one set of concentrations; CBE and RBE can still be changed |

```python
proto = pk.bnct_protocol(blood_ppm=25, tumor_to_blood=3.5)
res = pk.simulate_bnct(beam, ph, angle=60, tilt=20, tumor=tum,
                       boron_method="explicit", protocol=proto)
res.target_table(proto)
```

The boron dose is flux times concentration, so scaling is exact as long as the boron does not
change the flux. Real boron absorbs thermal neutrons, which `"scaled"` leaves in the field: it
overestimates the dose, more so at high concentrations and in large tumors. Measured with PHITS
3.370 and the whole calibrated Kansai dump (tumor-to-blood ratio 10 for V3, 3.5 for V2):

| Set-up | Phantom | GTV radius | Tumor 10B | GTV mean, scaled above explicit |
|---|---|---|---|---|
| V3, posterior beam | ORNL | 2.2 cm | 40 ppm | 4.6 % |
| V3, posterior beam | ORNL | 2.2 cm | 80 ppm | 8.6 % |
| V3, posterior beam | ORNL | 2.2 cm | 100 ppm | 11.5 % |
| V3, posterior beam | ORNL | 2.2 cm | 150 ppm | 19.7 % |
| V3, left-lateral beam | ORNL | 2.2 cm | 150 ppm | 15.5 % |
| V2, vertex beam | ORNL | 0.5 cm | 87.5 ppm | 8.5 % |
| V2, vertex beam | MRCP-AM | 0.5 cm | 87.5 ppm | 11.9 % |

The statistical uncertainty of these differences is about 1 percentage point for V3 and 3 for
V2, from the relative errors of the GTV region tally (0.8 % and 2 % per run). A control run
(explicit, 1 ppm everywhere) agrees with the scaled run within 1 % in V3 (ORNL) and is 3 % lower
in V2 (MRCP-AM), within that uncertainty
(`validation/brain_bnct/boron_method.py`).

- The tumor concentration is put in the GTV only; the CTV and PTV margins hold the
  concentration of their organs. `target_table` still weights all three volumes with the tumor
  concentration.
- In an ORNL phantom each part of the GTV keeps the tissue it lies in. In an MRCP phantom the
  GTV is one sphere of the tissue of its main organ (a warning tells when less than 95 % of it
  lies there). The ICRP 110 voxel phantoms support `"scaled"` only: without `boron_method` they
  use it and give a warning.
- Without `protocol` the concentrations are those of `pk.bnct_protocol()`.
- Evaluating an explicit run with a protocol of other concentrations gives a warning.

Materials given by atom fractions (air, the source cell of the ORNL inputs) get no boron.

## Boron uptake and weighting

`pk.bnct_protocol` holds the blood concentration, tissue-to-blood ratios, CBE and RBE factors.
The defaults are common values for BPA in head-and-neck and brain BNCT. Every value is
adjustable, so researchers can set their own protocol.

| Parameter | Default (BPA) |
|---|---|
| `blood_ppm` | 25 |
| `tissue_to_blood` | skin 1.5, others 1.0 (`default_ratio`) |
| `cbe` | normal tissue 1.3 (`default_cbe`), skin 2.5, mucosa 4.9 |
| `tumor_to_blood`, `cbe_tumor` | 3.5, 3.8 |
| `rbe_hydrogen`, `rbe_nitrogen`, `rbe_photon` | 3.2, 3.2, 1.0 (the PHITS BNCT sample uses 2.5 for neutrons) |

Keys of `tissue_to_blood` and `cbe` can be an organ ID, an organ name (`"skin_head"`), a part of
a name (`"mucosa"`) or a tissue group (`"brain/CNS"`), following the
[naming convention](../../conventions.md).

```python
proto = pk.bnct_protocol(blood_ppm=20.0, tumor_to_blood=4.0, rbe_hydrogen=2.5, rbe_nitrogen=2.5,
                        cbe={"skin": 2.5, "mucosa": 4.9, "brain/CNS": 1.35})
res.components("brain", proto)        # Gy/min of each component, and the weighted ones
res.tumor("brain", proto)            # a tumor in the brain: tumor boron and CBE
```

The MRCP has no tumor, so `res.tumor(host, protocol)` uses the physical doses of the host
organ with the tumor's boron concentration and CBE, as a treatment planning system does.

## Figures

```python
res.plot_organs(proto, n=12)                  # stacked weighted dose of each component
res.plot_map("weighted", proto)               # map through the beam axis (normal tissue)
res.plot_map("weighted", proto, tumor=True)  # as if tumor were at every point
res.plot_map("boron", log=True)               # one component, per ppm
res.plot_slice(am, "z", 80.0, proto)          # organs colored by their weighted dose
```

Both maps outline the phantom's regions (organ boundaries in thin white lines with a dark
edge, readable on every color of `jet`) so you can see
which organ each part of the dose falls in. Choose the boundaries with `outlines=`:

```python
res.plot_map("weighted", proto)                      # every organ boundary (default)
res.plot_map("weighted", proto, outlines="group")    # only between tissue groups
res.plot_map("weighted", proto, outlines="body")     # skin outline only
res.plot_map("weighted", proto, outlines=None)       # no outlines
res.plot_map("weighted", proto, outline_style={"color": "black", "halo": False})
```

The outlines are drawn in the middle plane of the map slab. For an MRCP phantom they are the
exact edges of the cut tetrahedra; for voxel and ORNL phantoms they follow the voxels (or a
0.1 cm grid). The phantom comes with the result; an MRCP run made without loading the mesh
(`pk.simulate_bnct_mrcp(beam, "AM")`) loads it the first time a map is drawn. Any phantom cut
can get the same outlines: `pk.plot_outlines(ph, "z", 80.0, ax)` or
`am.plot_slice("z", 80.0, outlines=True)`.

The figures of the [example](#example-brain-tumor-in-the-ornl-adult-male) were drawn with
these methods.

The dose map is a `[T-Deposit] mesh = xyz` slab (2 cm thick, 0.5 cm bins) through the beam
axis, in the plane that holds the beam and the body axis (`map_plane="auto"`); set
`map_plane=None` to skip it.

## Outputs and units

Each run folder (`phitskit_runs/bnct_<bsa>_<phantom>_<id>`) holds `run.inp`, the boron-loaded
materials `<phantom>_B10.material`, and for each component `run_<component>_reg.out` (organ
doses), `run_<component>_map.out` and, with a tumor, `run_<component>_tumor.out` (`_tumour.out` in runs
made by phitskit 0.11.0 and earlier, which still load). Raw values are Gy per source proton; `res.to_dataframe()`
returns them. Rates use the BSA's proton current (`current_mA`). A run with the same settings
is loaded again unless `rerun=True`.

The organ dose of `res.table` is a mean over the organ. Peak doses (for example the 12 Gy-Eq
limit of the mucosa) and DVHs of each organ come from the organ dose mesh
(`run_<component>_organs.out`): see [Organ peaks, DVHs and dose report](organ-dvh.md). To
compare organ doses with published limits and see the expected effects, use
[`res.tolerance_check`](tolerance.md); `res.report(proto)` writes a full dose report.
